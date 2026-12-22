#!/usr/bin/env python3
"""Validate skill metadata and run the actual Nim fences, not copies."""

import argparse
import os
import re
import shutil
import subprocess as sp
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
PIN = (ROOT / 'nimony.rev').read_text().strip()
HEADER = re.compile(r'---\nname: ([a-z0-9]+(?:-[a-z0-9]+)*)\ndescription: ([^\n]+)\nlicense: CC0-1\.0\n---\n')
FILE = re.compile(r'# ([a-z][a-z0-9]*)/([a-z][a-z0-9]*\.nim)')


def require(test, message):
    if not test:
        raise ValueError(message)


def fences(doc):
    text = doc.read_text(encoding='utf-8')
    label = doc.relative_to(ROOT)
    if doc.name == 'SKILL.md':
        match = HEADER.match(text)
        require(match, f'{label}: expected name, description and CC0-1.0 license in front matter')
        name, desc = match.groups()
        require(name == doc.parent.name and len(name) <= 64, f'{label}: invalid name')
        require(0 < len(desc.strip()) <= 1024 and ': ' not in desc and ' #' not in desc,
                f'{label}: expected a plain, one-line description')
    prose = re.sub(r'```.*?```|`[^`]*`', '', text, flags=re.S)
    for link in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)', prose):
        if link.startswith(('https://', '#')):
            continue
        target = (doc.parent / link.split('#')[0]).resolve()
        require(target.is_file() and target.is_relative_to(SKILLS / label.parts[1]),
                f'{label}: missing or nonlocal reference: {link}')
    lang = None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith('```'):
            continue
        if lang is None:
            lang, start = line[3:], i + 1
            require(lang in ('nim', 'sh', 'text'), f'{label}:{start}: unknown fence {lang}')
        else:
            require(line == '```', f'{label}:{i+1}: missing closing fence')
            if lang == 'nim':
                yield f'{label}:{start}', lines[start:i]
            lang = None
    require(lang is None, f'{label}: unclosed fence')


def collect(skill):
    require((skill / 'SKILL.md').is_file(), f'{skill.name}: missing SKILL.md')
    files = defaultdict(dict)
    cases = []
    for doc in sorted(skill.rglob('*.md')):
        for origin, block in fences(doc):
            match = block and FILE.fullmatch(block[0])
            require(match, f'{origin}: first line must be # group/file.nim')
            group, name = match.groups()
            require(name not in files[group], f'{origin}: duplicate {group}/{name}')
            files[group][name] = '\n'.join(block) + '\n'
            entry = re.fullmatch(r'# (expect|reject): (.+)', block[1]) if len(block) > 1 else None
            if entry:
                cases.append((group, name, *entry.groups(), origin))
            else:
                require(not any(x.startswith(('# expect', '# reject')) for x in block),
                        f'{origin}: invalid expectation on line two')
    require(files and set(files) == {case[0] for case in cases},
            f'{skill.name}: every group needs a test entry')
    return files, cases


def compiler_path(strict):
    path = shutil.which(os.environ.get('NIMONY', 'nimony'))
    require(path, 'Set NIMONY to the compiler executable or add nimony to PATH')
    exe = Path(path).resolve()
    if strict:
        git = ['git', '-C', exe.parent.parent]
        actual = sp.check_output([*git, 'rev-parse', 'HEAD'], text=True).strip()
        require(PIN == actual, f'Expected {PIN}, found {actual}')
        sp.run([*git, 'diff', '--quiet', 'HEAD', '--', 'lib', 'src'], check=True)
    version = sp.check_output([exe, '--version'], text=True, stderr=sp.STDOUT).strip()
    print(f'{exe}: {version}' + (f' ({PIN})' if strict else ''), flush=True)
    return exe


def run(cmd, cwd, kind, expected, origin, phase, env):
    try:
        proc = sp.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=180)
    except sp.TimeoutExpired:
        print(f'FAIL {origin} {phase}: timeout', file=sys.stderr)
        return False
    output = proc.stdout + proc.stderr
    if kind == 'reject':
        location = f'{cmd[-1]}('
        ok = proc.returncode > 0 and any(
            location in line and 'Error:' in line and expected in line.partition('Error:')[2]
            for line in output.splitlines()
        )
    elif phase == 'check':
        ok = proc.returncode == 0
    else:
        ok = proc.returncode == 0 and proc.stdout.removesuffix('\n') == expected
    if not ok:
        print(f'FAIL {origin} {phase}: {kind} {expected!r}, exit {proc.returncode}\n'
              f'{output[:2500]}', file=sys.stderr, flush=True)
    return ok


def verify(exe, suites, check_only):
    total = passed = 0
    with tempfile.TemporaryDirectory(prefix='nimony-skills-') as tmp:
        root = Path(tmp)
        env = dict(os.environ, XDG_CACHE_HOME=str(root / 'xdg'), LC_ALL='C')
        common = [exe, '--silentMake', '--parallelBuild:4', f'--stdcache:{root / "std"}']
        for skill, (groups, cases) in suites.items():
            for group, files in groups.items():
                folder = root / skill / group
                folder.mkdir(parents=True)
                for name, code in files.items():
                    (folder / name).write_text(code, encoding='utf-8')
            for group, name, kind, expected, origin in cases:
                folder = root / skill / group
                cmd = [*common, f'--nimcache:{folder / "cache"}']
                phases = [('check', ['check'])]
                if not check_only:
                    for backend in ('c', 'n'):
                        if kind == 'reject':
                            phases.append((backend, [backend]))  # never execute a rejected example
                        else:
                            phases.append((backend, [backend, '-r']))
                            phases.append((backend + '/release', [backend, '-r', '-d:release']))
                count = sum(run([*cmd, *args, name], folder, kind, expected, origin, phase, env)
                            for phase, args in phases)
                total += len(phases)
                passed += count
                print(f'{count}/{len(phases)} {skill}/{group}/{name} ({kind})', flush=True)
    print(f'{passed}/{total} checks passed')
    return passed == total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--lint', action='store_true', help='validate files without Nimony')
    mode.add_argument('--check-only', action='store_true', help='semantic checks only')
    parser.add_argument('--require-pin', action='store_true', help='verify the compiler source checkout')
    parser.add_argument('--skill', help='test one skill by name')
    args = parser.parse_args()
    require(re.fullmatch(r'[0-9a-f]{40}', PIN), 'Expected a full SHA in nimony.rev')
    suites = {p.name: collect(p) for p in sorted(SKILLS.iterdir())
              if p.is_dir() and (not args.skill or args.skill == p.name)}
    require(suites, 'No matching skills')
    entries = [item for _, cases in suites.values() for item in cases]
    failures = sum(case[2] == 'reject' for case in entries)
    print(f'{len(suites)} skills, {len(entries) - failures} runnable, {failures} negative')
    return args.lint or verify(compiler_path(args.require_pin), suites, args.check_only)


if __name__ == '__main__':
    try:
        sys.exit(0 if main() else 1)
    except (ValueError, OSError, sp.CalledProcessError) as error:
        sys.exit(str(error))
