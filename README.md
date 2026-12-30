# Nimony skills

Six independent [Agent Skills](https://agentskills.io/specification) for
**Nimony 6** and code review in **Nim**. Linked examples show what compiles,
what runs and what must fail.

| Skill | Reach for it when… |
|---|---|
| [nimony](skills/nimony/SKILL.md) | Designing an API, matching a sum, constraining a generic or porting Nim 2 code |
| [nimony-plugins](skills/nimony-plugins/SKILL.md) | Generating NIF, preventing capture or inspecting generic and imported declarations |
| [nimony-ownership](skills/nimony-ownership/SKILL.md) | Choosing parameter modes, returning views or tracing moves and destruction |
| [nimony-errors](skills/nimony-errors/SKILL.md) | Choosing a failure channel, declaring effects or migrating a `Result` API |
| [nimony-testing](skills/nimony-testing/SKILL.md) | Comparing backends, isolating compiler behavior or measuring a regression |
| [araq-review](skills/araq-review/SKILL.md) | Reviewing a Nim or Nimony patch for correctness, unnecessary complexity and hidden costs |

`araq-review` draws on [public reviews, issues, forum posts, chat logs and essays](skills/araq-review/references/sources.md).
Its [worked reviews](skills/araq-review/references/reviews.md) are original
examples. The skill is independent of Araq.

## Install only what you use

For Codex on Linux or macOS, clone once and link individual skill directories.
The following installs three for your user. Run in Bash. Existing paths are
never overwritten.

```bash
src="$HOME/.local/share/nimony-skills"
gh repo clone gabbhack/nimony-skills "$src"
dest="$HOME/.agents/skills"
mkdir -p "$dest"
for name in nimony nimony-plugins araq-review; do
  if [[ ! -e "$dest/$name" && ! -L "$dest/$name" ]]; then
    ln -s "$src/skills/$name" "$dest/$name"
  fi
done
```

Start a new session and try **`$araq-review` Review the diff against main.
Give the smallest counterexample for each bug. Keep design questions separate.**

Update with `git -C "$src" pull --ff-only`. Remove a link with
`unlink "$dest/araq-review"`. For a project-only install, copy the selected
folders, including `references/`, into the project's `.agents/skills/`.
The agent needs no access to this repository after copying.

## Verify

The examples target Nimony 6.0.1 development on Linux amd64 with default
language settings. They also run on [v6.0.0](https://github.com/nim-lang/nimony/tree/v6.0.0).
[**nimony.rev**](nimony.rev) pins the compiler source. A version string alone
does not identify a build. The target project's revision takes precedence.

From this checkout, using Python 3.10+ and a full Nimony build with `validator`:

```sh
python3 tools/verify.py --lint
python3 tools/verify.py --skill araq-review
python3 tools/verify.py
```

Set `NIMONY` to an executable to override `PATH`. `--check-only` skips backend
builds. `--require-pin` checks the compiler checkout's HEAD and tracked changes
under `src` and `lib`.

To reproduce [CI](.github/workflows/verify.yml) on Linux x86-64 with Bash,
Git, curl, tar, xz, coreutils, GCC and Python:

```sh
tools/bootstrap.sh
NIMONY="$PWD/.tools/nimony/bin/nimony" python3 tools/verify.py --require-pin
```

`bootstrap.sh` verifies the Nim 2 bootstrap archive and builds Nimony in a
fresh `.tools/` directory. The runner uses Nimony for all six skills. It extracts
Nim blocks into temporary, isolated groups. It checks every entry, runs valid
programs on C and native in debug and release, and requires specific compiler
diagnostics for negative cases. It never runs a negative case.

[Writing examples and updating the pin](CONTRIBUTING.md) ·
[Language](https://nimony.org/language.html) ·
[Compiler source](https://github.com/nim-lang/nimony)

## License

[CC0 1.0 Universal](LICENSE) covers the original skills, documentation,
examples and tooling. Use, modify and redistribute them for any purpose,
including commercial use. No attribution or share-alike required.
Third-party projects retain their own licenses.
