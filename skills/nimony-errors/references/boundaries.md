# Failure boundaries

## Standard codes

`IOError` is a value of `ErrorCode` here. Catch the type and inspect the
value. Do not read `.msg` from an enum.

```nim
# codes/main.nim
# expect: io
import std/syncio

proc flush(ok: bool) {.raises.} =
  if not ok: raise IOError

try:
  flush(false)
except ErrorCode as code:
  if code == IOError: echo "io"
```

```nim
# codes/undeclared.nim
# reject: only allowed within a routine with `raises` pragma
proc flush() = raise IOError
```

## Check the current read

After 6.0.0, [#3773](https://github.com/nim-lang/nimony/pull/3773) added
`.raises` to `std/syncio.readBuffer` and both `std/ropes.equalsFile`
overloads. On `0a9be013` catch the error or propagate it. A short count
means EOF. A failed read raises `IOError` even if it already filled part
of the buffer. `failed(f)` remembers earlier failures too.

```nim
# input/read.nim
# expect: eof
import std/syncio

proc readOne(f: File; ch: var char): int {.raises.} =
  result = f.readBuffer(addr ch, 1)

let f = open("/dev/null")
try:
  var ch = ' '
  if readOne(f, ch) == 0: echo "eof"
except ErrorCode as code:
  if code == IOError: echo "io error"
  else: panic "unexpected read error"
finally:
  close(f)
```

In this Linux probe, removing `.raises` from `readOne` compiles on 6.0.0
and fails on `0a9be013`.

## Borrow data, own diagnostics

```nim
# token/main.nim
# expect: a:empty token
import std/syncio

type TokenError = ref object of Exception

proc token(s: openArray[char]): openArray[char] {.raises: TokenError.} =
  if s.len == 0: raise TokenError(msg: "empty token")
  result = s

proc demo() =
  let input = "abc"
  try:
    let first = token(input)[0]
    try:
      discard token("")
    except TokenError as e:
      echo first, ":", e.msg
  except TokenError as e:
    echo e.msg

demo()
```

The first input owns the characters. An error need not borrow them.
Nimony does not exempt `Err` from the first-argument rule for view-bearing
results ([#3578](https://github.com/nim-lang/nimony/issues/3578)).
On `0a9be013` a literal error string works where the temporary below fails.
Use a raising routine like `token` for a borrowed success and an owned error.

```nim
# token/literal.nim
# expect: empty token
import std/[result, syncio]

proc parse(s: openArray[char]): Result[openArray[char], string] =
  if s.len == 0: return err("empty token")
  result = ok(s)

let input = ""
case parse(input)
of Err(reason): echo reason
else: echo "ok"
```

Keep the `else` for this probe. Replacing it with `of Ok(_): echo "ok"`
passes even `check --fullCheck` on `0a9be013` but breaks both Linux amd64
builds. C reports an invalid initializer and native fails an aggregate
store assertion. Recheck that variant when upgrading.

```nim
# token/temporary.nim
# reject: borrow of a temporary escapes the proc
import std/result

func reason(): string = "empty token"
proc parse(s: openArray[char]): Result[openArray[char], string] =
  if s.len == 0: return err(reason())
  result = ok(s)
```

## Replace a result-returning interface

1. Inventory callers, re-exports, generic callbacks and test adapters. A change to return type or escaping effects is a source break.
2. Propagate through intermediate layers. Keep conversion to an owned outcome at the boundary that actually stores it.
3. Exercise success, a nested error, finalization failure and an early exit. Compare paths, messages, effects, copies and allocations, not just output values.

## Keep a failure as data

Use an explicit outcome when the caller must keep one result per item.
A typed target can supply the missing type argument of `ok` or `err`.
Spell both out when the context leaves one unknown. In a routine returning
`Result`, `?` evaluates its operand once. It moves the success payload out
or immediately returns the error. The caller's success type may differ.

```nim
# outcomes/main.nim
# expect: 4:negative
import std/[result, syncio]

func checked(n: int): Result[int, string] =
  if n < 0: return err("negative")
  result = ok(n)

proc display(n: int): Result[string, string] =
  let value = ?checked(n)
  result = ok($value)

echo display(4).get("?"), ":", display(-2).error("?")
```

Use `case` with `of Ok(value)` and `of Err(reason)` to recover locally or
translate to another error type. Avoid `?` on a stored result whose payload
you still need.
