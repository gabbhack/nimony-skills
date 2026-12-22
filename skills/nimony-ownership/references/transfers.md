# Transfers and probes

## Replace or initialize?

Use `var` to update an existing value. Use `out` to promise initialization,
including a normal early return. A function result is usually simpler if
there is only one output.

```nim
# split/main.nim
# expect: 4:3
import std/syncio

proc split(n: int; left, right: out int) =
  right = n div 2
  left = n - right

var a, b: int
split(7, a, b)
echo a, ":", b
```

```nim
# split/bad.nim
# reject: invalid type 'lent string' for a parameter
proc width(s: lent string): int = s.len
```

## Test a transfer without allowing copies

For ordinary strings, sequences and composed objects, use generated hooks.
For a resource the compiler cannot manage, define its moved-from state and
release rule together. Never raise from a lifetime hook.

```nim
# ticket/main.nim
# expect: 9
import std/syncio

type Ticket = object
  id: int

proc `=destroy`(t: Ticket) {.sideEffect.} =
  if t.id != 0: echo t.id
proc `=wasMoved`(t: var Ticket) = t.id = 0
proc `=copy`(dest: var Ticket; src: Ticket) {.error.}
proc `=dup`(src: Ticket): Ticket {.error.}

proc accept(t: sink Ticket): Ticket = t
proc demo() =
  let source = Ticket(id: 9)
  let owned = accept(source)
  if owned.id != 9: panic "lost ticket"

demo()
```

The output must occur exactly once. Add a failing path and inactive variants
before claiming cleanup is correct. A `sink` parameter alone does not prove
that the call moved. Test a read after the transfer separately.

## Version-sensitive behavior

These are compiler observations, **not permissions**. Reduce each case to a
standalone file and test the project's actual revision. Keep invalid lifetime
and write examples compile-only.

- [#3575](https://github.com/nim-lang/nimony/issues/3575): extracting a field may hide a borrow of a dead local.
- [#3591](https://github.com/nim-lang/nimony/issues/3591): a constructor can lose a stored view's read-only restriction.
- [#3590](https://github.com/nim-lang/nimony/issues/3590): after `9907b8d8`, returning a reader through a helper can also freeze its independent cursor. Compare a direct constructor and a helper. Check both the allowed cursor update and the rejected input write.

## Borrow a location

Prefer one accessor over parallel read and write overloads. A `var` result
can be written only through a writable source. Use `lent` to forbid writes
even for a mutable source.

```nim
# location/main.nim
# expect: 5
import std/syncio

type Counter = object
  value: int

func peek(c: Counter): lent int = c.value
proc increment(c: var Counter) = inc c.value

var c = Counter(value: 4)
c.increment()
echo peek(c)
```
