---
name: nimony-errors
description: Design Nimony failure contracts or migrate Result-based APIs to checked exceptions. Use for raises diagnostics, ErrorCode, typed exceptions, cleanup, callbacks and borrowed returns.
license: CC0-1.0
---

# Nimony errors

In Nimony 0.6.5 an unannotated routine cannot let an exception escape.
`func` constrains side effects, not failure. Do not import Nim 2's
`CatchableError` hierarchy or assume inferred raising contracts.

| Contract | Use |
|---|---|
| Expected absence | `Opt[T]` from `std/opt` |
| Caller needs to store or aggregate outcomes | `Result[T, E]` from `std/result` |
| Propagate a standard code | `{.raises.}` or `{.raises: ErrorCode.}` |
| Propagate context | `ref object of Exception` and `{.raises: MyError.}` |
| Caller invariant | A precondition, not a parse error |

## Carry context once

```nim
# quantity/main.nim
# expect: line 3: negative quantity
import std/syncio

type InputError = ref object of Exception
  line: int

proc quantity(n, line: int): int {.raises: InputError.} =
  if n < 0: raise InputError(line: line, msg: "negative quantity")
  result = n

try:
  discard quantity(-1, 3)
except InputError as e:
  echo "line ", e.line, ": ", e.msg
```

Catch where you can recover, add context or translate. Use bare `raise` to
rethrow the current failure. Keep the first cause and location. A streamed
prefix or completed callback cannot be undone by catching an exception.

## Check the boundary

- Give callers and callback types compatible effects. Handle a failure or propagate it; `raises: []` does not permit an escaping error.
- Use `defer` or `finally` for cleanup. Finish validation before returning a value. Do not convert malformed input to a default, `assert` or `panic`.
- Use a single typed exception channel per call chain. Translate `ErrorCode` explicitly at its boundary.
- For a borrowed result, return the view directly on success. A sum containing a view still participates in borrow checking on its error branch.

See [Failure boundaries](references/boundaries.md) for code-based failures,
borrowed text and migration checks.
