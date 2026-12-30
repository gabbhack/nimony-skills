---
name: nimony
description: Write, port or review Nim 3 code built with Nimony. Use for public APIs, sum types, generics, overloads and migration from Nim 2 or Nimony 0.6.
license: CC0-1.0
---

# Nimony

Check the build command first. Use `nimony` for Nimony projects. Match the
project's compiler revision, import paths and feature switches. These examples
target Nimony 6.0.1 (`0a9be013`) with default language settings.

## Write the contract

- Start with a value `object`. Use `ref object` for shared identity, `distinct` for noninterchangeable units and a sum for closed alternatives.
- Export each public type, field and operation with `*`. An import does not re-export its symbols. Prefer a narrow entry module.
- Use `func` for `noSideEffect` by default. A `func` can still update the caller's own `var` storage. Use `proc` for wider effects. Declare escaping exceptions separately with `.raises`.
- Initialize locals before reading them. Define what `default(T)` means; private fields alone do not enforce a constructor. A non-nil reference needs a value. Spell an optional reference `nil ref T`.
- Treat a runtime discriminator and a constructor label differently. Construct the selected branch with its payload; do not switch a live discriminator to initialize another branch.

## Match a sum

Construct with named fields. Bind payloads positionally in the pattern.
Match the value itself. `case kind: K` instead declares a field you inspect
with `case value.kind`.

```nim
# cache/main.nim
# expect: hot:8
import std/syncio

type Lookup = object
  case
  of Miss: discard
  of Hit:
    key: string
    size: int

func describe(item: Lookup): string =
  case item
  of Miss(): "absent"
  of Hit(k, n): k & ":" & $n

echo describe(Lookup.Hit(key: "hot", size: 8))
```

## Port deliberately

- Identifiers are exact. Import `std/syncio` for `echo`, `std/assertions` for `assert`. A routine name denotes the routine; `f()` calls it.
- Use `f[T](x)` for explicit specialization. Use `=` for named arguments and `:` for object fields. Sequence side effects with separate statements.
- Write explicit type parameters. Require `HasDefault` before calling `default(T)` in a checked generic. Keep overloads next to their nominal types.
- Resolve competing overloads explicitly. Reordering declarations cannot break a tie. The compiler rejects forward declarations inside routines.
- Read elements through `openArray[T]`. Request `MutOpenArray[T]` for writable slices of arrays or sequences. Keep string mutation on `var string`.
- Prefer a narrow constraint to `{.untyped.}`. Do not enable a compatibility mode just to silence an error.

Read [Generic contracts](references/generics.md) for concepts, overload
ranking, typedesc and cross-module dispatch. For views, failures, NIF or
verification, use
`nimony-ownership`, `nimony-errors`, `nimony-plugins` or `nimony-testing`.
