# Maintain the skills

- Use short English imperatives. Put triggers in the description, decisions in `SKILL.md` and longer investigations in `references/`.
- Keep each directory installable on its own. Link directly to local references. Do not rely on another skill being installed.
- Distinguish language guarantees, revision-specific behavior and open issues. For a compiler claim, name the revision, a failing example and a passing control.
- Use original examples. No application, third-party package or external service should be needed to run one.

## Executable Markdown

Use a `nim` fence for every Nim source block. Its first line is a comment
`# group/file.nim`. Use lowercase ASCII letters and digits, starting with a
letter. Groups share a directory within one skill only. Each file appears
once. Line two determines how the runner treats the file:

| Line two | Meaning |
|---|---|
| `# expect: text` | Check semantics; run C/native × debug/release. Expect exactly one stdout line. |
| `# reject: fragment` | Require an error in the named entry file containing `fragment` under `check`, `c` and `n`. Never execute. |
| Anything else | Supporting module or plugin, compiled through an entry file. |

Give every group an entry. Use `text` for output and `sh` for shell commands.
Avoid generic diagnostic fragments. Keep narrow compiler observations paired
with a control that isolates the difference.

Run `python3 tools/verify.py --lint` and `python3 tools/verify.py --require-pin`.
To update `nimony.rev`, test the existing pin first. Build the candidate in a
new directory with `tools/bootstrap.sh DIR`, point `NIMONY` at its
`nimony/bin/nimony`, then repeat both checks. Investigate changed diagnostics
before adjusting expectations. Update links to resolved compiler issues.

Contribute only material you can release under [CC0 1.0](LICENSE). Keep
`license: CC0-1.0` in each skill's front matter so it travels with the skill.
