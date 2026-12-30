# Nimony skills

Five [Agent Skills](https://agentskills.io/specification) for **Nimony 6**.
Each works alone. Short instructions cover decisions. Linked examples show
what compiles, what runs and what must fail.

| Skill | Reach for it when… |
|---|---|
| [nimony](skills/nimony/SKILL.md) | Designing an API, matching a sum, constraining a generic or porting Nim 2 code |
| [nimony-plugins](skills/nimony-plugins/SKILL.md) | Generating NIF, preventing capture or inspecting generic and imported declarations |
| [nimony-ownership](skills/nimony-ownership/SKILL.md) | Choosing parameter modes, returning views or tracing moves and destruction |
| [nimony-errors](skills/nimony-errors/SKILL.md) | Choosing a failure channel, declaring effects or migrating a `Result` API |
| [nimony-testing](skills/nimony-testing/SKILL.md) | Comparing backends, isolating compiler behavior or measuring a regression |

## Install only what you use

For Codex on Linux or macOS, clone once and link individual skill directories.
The following installs two for your user. Run in Bash. Existing paths are
never overwritten.

```bash
src="$HOME/.local/share/nimony-skills"
gh repo clone gabbhack/nimony-skills "$src"
dest="$HOME/.agents/skills"
mkdir -p "$dest"
for name in nimony nimony-plugins; do
  if [[ ! -e "$dest/$name" && ! -L "$dest/$name" ]]; then
    ln -s "$src/skills/$name" "$dest/$name"
  fi
done
```

Start a new session. Example: **`$nimony-plugins` Check whether a generated
local can shadow a user expression. Show a failing case and a control.**

Update with `git -C "$src" pull --ff-only`. Remove a link with
`unlink "$dest/nimony-plugins"`. For a project-only install, copy the selected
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
python3 tools/verify.py --skill nimony-plugins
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
fresh `.tools/` directory. Only Nimony checks the examples. The runner extracts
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
