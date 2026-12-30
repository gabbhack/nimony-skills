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

## Separate the cursor from its input

On `0a9be013` a reader returned by a helper can advance its own cursor
([#3590](https://github.com/nim-lang/nimony/issues/3590)). Its stored
`openArray` still yields read-only elements
([#3591](https://github.com/nim-lang/nimony/issues/3591)).

```nim
# cursor/reader.nim
type Reader* = object
  data*: openArray[char]
  pos*: int

func start*(s: openArray[char]): Reader = Reader(data: s, pos: 0)
```

```nim
# cursor/read.nim
# expect: b
import reader, std/syncio
let text = "abc"
var r = start(text)
inc r.pos
echo r.data[r.pos]
```

```nim
# cursor/write.nim
# reject: cannot pass r.data[0] to var/out T parameter
import reader
proc clear(c: var char) = c = ' '
let text = "abc"
var r = start(text)
clear(r.data[0])
```

Check lifetime independently. On `0a9be013` returning
`local.toOpenArray()` directly fails for a local string. Storing that view
in an object and returning its field still compiles
([#3575](https://github.com/nim-lang/nimony/issues/3575)). Neither path
keeps the string alive. Compile such probes without running them.

## Write into a slice

```nim
# slice/replace.nim
# expect: 1:7:3
import std/syncio
proc replaceFirst(a: var openArray[int]) =
  if a.len > 0: a[0] = 7

var counts = [1, 2, 3]
replaceFirst(toMutOpenArray(counts, 1, 2))
echo counts[0], ":", counts[1], ":", counts[2]
```

## Check argument evaluation

A later argument can invalidate an earlier one before the callee reads it.
Take an owned copy first when the call really needs both operations.

```nim
# arguments/queue.nim
proc empty*(words: var seq[string]): int =
  words.shrink(0)
  result = words.len
func format*(head: string; left: int): string = head & ":" & $left
```

```nim
# arguments/saved.nim
# expect: first:0
import queue, std/syncio
var words = @["first", "last"]
let saved = words[0]
echo format(saved, empty(words))
```

```nim
# arguments/overlap.nim
# reject: 'words' is borrowed and cannot be mutated
import queue
var words = @["first", "last"]
discard format(words[0], empty(words))
```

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
