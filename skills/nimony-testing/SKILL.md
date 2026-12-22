---
name: nimony-testing
description: Verify Nimony libraries, compiler fixes and examples. Use for nimony check, C versus native differences, negative diagnostics, clean builds and compile-time or allocation regressions.
license: CC0-1.0
---

# Test Nimony, not the bootstrap compiler

Record the project SHA, `nimony --version`, compiler source SHA, flags and
import paths. Different revisions can report the same version. Use the
project's test driver first. For an isolated consumer on Linux x86-64:

```sh
set -eu
cc=${NIMONY:-nimony}
cache=$(mktemp -d)
trap 'rm -rf "$cache"' EXIT
"$cc" check --path:src --nimcache:"$cache/check" tests/client.nim
for b in c n; do
  "$cc" "$b" -r --path:src --nimcache:"$cache/$b" tests/client.nim
  "$cc" "$b" -r -d:release --path:src --nimcache:"$cache/$b-release" tests/client.nim
done
```

`check` covers semantics, not code generation or execution. `c` uses the C
backend; `n` uses the native backend. Test both. A backend failure is not
proof of a frontend error.

## Pair evidence with a control

- Reproduce on the old revision first. Change one variable. Keep the failing input and an adjacent passing case.
- Import the library from a separate file. Instantiate each generic path. Test local and external declarations, competing overloads and user names resembling generated locals.
- For a rejection, require **both** a failing compiler exit and the intended diagnostic at the intended expression. Do not run rejected programs. A missing import or a crash is not a pass.
- Verify exact output or fail explicitly. Never place the operation under test only inside a removable assertion.

```nim
# wire/main.nim
# expect: 255
import std/syncio

func octet(n: int): int = n and 255
let value = octet(511)
if value != 255: panic "unexpected low byte"
echo value
```

## Measure the right cost

Separate compiler bootstrap, first plugin build, clean client, cached edit
and no-op. Alternate revisions with identical flags and independent caches.
Report medians and dispersion, not the fastest run. For runtime, validate
outputs, warm up, count allocations per operation and time success and
failure separately. Do not add overlapping compiler phase times.

See [Diagnostic controls](references/diagnostics.md) for a runnable pair and
failure classification.
