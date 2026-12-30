# Diagnostic controls

Change one property. Both consumers import the same type. One constructs it
through the public API; the other tries to read a private field.

```nim
# client/catalog.nim
type Entry* = object
  raw: int

func entry*(n: int): Entry = Entry(raw: n)
func count*(e: Entry): int = e.raw
```

```nim
# client/positive.nim
# expect: 7
import std/syncio, catalog
echo entry(7).count
```

```nim
# client/negative.nim
# reject: undeclared field: 'raw'
import catalog
discard entry(7).raw
```

Match the shortest stable diagnostic that distinguishes the intended failure.
Inspect the source location. If an upgrade changes the wording, confirm the
same path still fails before updating the matcher.

| Observation | Next control |
|---|---|
| `check` fails | Remove imports one at a time; reduce to the smallest declaration and call. |
| Only `check --fullCheck` and builds fail | Inspect the semchecked `.s.nif` and the lowering diagnostic. For a disabled copy hook, look for a later read of the source. |
| Only a generic use fails | Replace the parameter with its concrete type. Compare local vs imported definitions. |
| Only plugin output fails | Replace expansion with equivalent handwritten code. Inspect the input, output and symbol owners. |
| C and native disagree | Keep inputs and build mode fixed. Compare compiler exit, runtime exit and output independently. |
| Only a warm build fails | Rebuild with isolated project and standard library caches. Preserve the exact edit sequence. |

Report the first differing observation, not an inferred cause. For an upstream
report, remove package dependencies, include the passing control and name the
first failing revision only if verified.

## Reproduce the build inputs

On `0a9be013` inspect the first matching file of each name from the entry
file's directory up through its parents. A scratch directory can lose those
settings. `nimony.paths` has one search path per line. The `.args` files
use line-based NIF. For example, put the following in `nimony.args`.

```text
define batchSize 7
define title "two words"
```

The command-line equivalent of the first line is `-d:batchSize=7`.
Keep the key and value separate in the file. Compiler and linker files
such as `clang.args` and `clang.linker.args` use lines like `args "-Wall"`.
Record `--cpuPreset` and `--cpuExtension` when comparing native builds.
