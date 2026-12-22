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
| Only a generic use fails | Replace the parameter with its concrete type. Compare local vs imported definitions. |
| Only plugin output fails | Replace expansion with equivalent handwritten code. Inspect the input, output and symbol owners. |
| C and native disagree | Keep inputs and build mode fixed. Compare compiler exit, runtime exit and output independently. |
| Only a warm build fails | Rebuild with isolated project and standard library caches. Preserve the exact edit sequence. |

Report the first differing observation, not an inferred cause. For an upstream
report, remove package dependencies, include the passing control and name the
first failing revision only if verified.
