---
name: nimony-ownership
description: Choose Nimony parameter modes and lifetimes. Use for borrow errors, openArray and MutOpenArray, migrating readonlyView, zero-copy reads, move-only types or unexpected copies.
license: CC0-1.0
---

# Nimony ownership

Start with the owner, the last use and the storage that may escape. Check
the project's revision. These examples target Nimony 6.0.1 (`0a9be013`).

| Intent | Signature | Obligation |
|---|---|---|
| Read input | `x: T` | No `in` modifier. A shared reference is not a deep snapshot. |
| Mutate caller storage | `x: var T` | Pass a writable location; avoid overlapping borrows. |
| Initialize caller storage | `x: out T` | Assign before reading and on every normal return. |
| Accept ownership | `x: sink T` | Last use can move. A later use may force a copy. |
| Inspect contiguous data | `x: openArray[T]` | Elements stay read-only even in a mutable field. |
| Write elements | `x: MutOpenArray[T]` | Borrow a mutable array or sequence. Keep its length fixed. |
| Return a location | `: lent T` or `: var T` | Borrow from the first parameter. `lent` is read-only, not an input mode. |

## Return a view

```nim
# prefix/api.nim
func prefix*(data: openArray[char]; n: int): openArray[char] =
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
# reject: cannot pass part[0] to var/out T parameter
import api
proc resetChar(c: var char) = c = 'x'
proc overwrite(s: string) =
  var part = prefix(s, 1)
  if part.len > 0: resetChar(part[0])
```

- Remove the old `.readonlyView` pragma. In Nimony 6 the view type determines access. A literal `var openArray[T]` means `MutOpenArray[T]`. Substituting `openArray[int]` for `T` in `var T` does not trigger that rewrite.
- Slice with `toOpenArray` or `toMutOpenArray`. Use the source array's own indices and an inclusive last index. A writable view converts to a read-only one. A string only supplies the latter. Mutate a `var string` through its own operations to preserve copy-on-write.
- Bind the backing storage before taking the view. End the borrow before resizing its source. Use `.establishesBorrow` for a hidden alias to the first argument. It cannot extend a local's lifetime.
- Return owned data for temporary buffers. For many slices of one input, consider checked offsets and a single document borrow. Offsets alone do not identify their source.
- Measure copies and allocations separately. Do not trade type checks for a pointer cast.

See [Transfers and probes](references/transfers.md) for writable slices,
argument order, `out`, moves, hooks and lifetime checks.
