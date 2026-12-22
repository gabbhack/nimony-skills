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

## Borrow data, own diagnostics

```nim
# token/main.nim
# expect: a:empty token
import std/syncio

type TokenError = ref object of Exception

proc token(s: openArray[char]): openArray[char] {.readonlyView, raises: TokenError.} =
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
results ([#3578](https://github.com/nim-lang/nimony/issues/3578)). Do not
allocate an input owner just to satisfy an error wrapper.

## Replace a result-returning interface

1. Inventory callers, re-exports, generic callbacks and test adapters. A change to return type or escaping effects is a source break.
2. Propagate through intermediate layers. Keep conversion to an owned outcome at the boundary that actually stores it.
3. Exercise success, a nested error, finalization failure and an early exit. Compare paths, messages, effects, copies and allocations, not just output values.

## Keep a failure as data

Use an explicit outcome when the caller must keep one result per item.
Parameterize both constructors; do not assume return-type inference fills
the missing alternative.

```nim
# outcomes/main.nim
# expect: negative
import std/[result, syncio]

func checked(n: int): Result[int, string] =
  if n < 0: err[int, string]("negative")
  else: ok[int, string](n)

case checked(-2)
of Ok(value): echo value
of Err(reason): echo reason
```
