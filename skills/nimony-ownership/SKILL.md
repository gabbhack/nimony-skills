---
name: nimony-ownership
description: Choose Nimony parameter modes and lifetimes. Use for borrow errors, openArray views, readonlyView, zero-copy reads, non-nil references, move-only types or unexpected copies.
license: CC0-1.0
---

# Nimony ownership

Start with the owner, the last use and the storage that may escape. Target
Nimony 0.6.5; check the project's revision before relying on a borrow diagnostic.

| Intent | Signature | Obligation |
|---|---|---|
| Read input | `x: T` | No `in` modifier. A shared reference is not a deep snapshot. |
| Mutate caller storage | `x: var T` | Pass a writable location; avoid overlapping borrows. |
| Initialize caller storage | `x: out T` | Assign before reading and on every normal return. |
| Accept ownership | `x: sink T` | Last use can move. A later use may force a copy. |
| Inspect contiguous data | `x: openArray[T]` | No ownership or resizing. Use `var openArray[T]` for writable elements. |
| Return a location | `: lent T` or `: var T` | Borrow from the first parameter. `lent` is read-only, not an input mode. |

## Return a view

```nim
# prefix/api.nim
func prefix*(data: openArray[char]; n: int): openArray[char] {.readonlyView.} =
  let count = min(max(n, 0), data.len)
  result = data.toOpenArray(0, count - 1)
```

```nim
# prefix/read.nim
# expect: b:0
import api, std/syncio
let input = "abcd"
let short = prefix(input, 2)
echo short[1], ":", prefix(input, 0).len
```

```nim
# prefix/write.nim
# reject: cannot mutate
import api
proc overwrite(s: string) =
  var part = prefix(s, 1)
  if part.len > 0: part[0] = 'x'
```

- `toOpenArray` uses an inclusive last index. Bind the backing storage before taking the view. End the view's scope before mutating or resizing its source.
- `.readonlyView` restricts writes; it does not extend lifetime. `.establishesBorrow` describes a hidden alias, not permission to escape a local.
- Return owned data for temporary buffers. For many slices of one input, consider checked offsets and a single document borrow. Offsets alone do not identify their source.
- Measure copies and allocations separately. Do not trade type checks for a pointer cast.

See [Transfers and probes](references/transfers.md) for `out`, moves, hooks
and known compiler limits.
