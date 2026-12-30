# Generic contracts

A checked generic needs enough information to type-check its body before
specialization. Constrain the operation, not a list of concrete implementors.
`Self` is the candidate type. A `func` requirement excludes effectful procs.

## Type-only imports

The caller imports `Page`, not `weight`. The exported operation lives next
to the nominal type. Test that boundary outside the defining module.

```nim
# weigh/domain.nim
type Page* = object
  bytes*: int

func weight*(p: Page): int = p.bytes
```

```nim
# weigh/cost.nim
type Measured* = concept
  func weight(x: Self): int

func twice*[T: Measured](x: T): int = 2 * weight(x)
```

```nim
# weigh/client.nim
# expect: 26
import std/syncio, cost
from domain import Page

echo twice(Page(bytes: 13))
```

Do not infer the lookup rules for built-ins from this example. If two
modules export equally suitable overloads, qualify the intended operation.
A local helper in the owner can pin a policy before a consumer specializes it.

## Break a tie deliberately

On `0a9be013` the number of exact matches matters before generic specificity.
For specificity, a signature must do at least as well on every parameter and
better on one. Here each candidate wins on a different argument. Add a
concrete overload only if the intersection has a defined meaning.

```nim
# ranking/labels.nim
func label*[T](x: int; y: T): string = "left"
func label*[T](x: T; y: int): string = "right"
```

```nim
# ranking/mixed.nim
# expect: left:right
import labels, std/syncio
echo label(1, "b"), ":", label("a", 2)
```

```nim
# ranking/tied.nim
# reject: ambiguous call: 'label'
import labels
discard label(1, 2)
```

## Type arguments

```nim
# reset/main.nim
# expect: 0
import std/syncio

func blank[T: HasDefault](t: typedesc[T]): T = default(T)
echo blank(int)
```

```nim
# reset/bare.nim
# reject: a bare 'typedesc' parameter
proc inspect(t: typedesc) = discard
inspect(int)
```

A bare `typedesc` is valid for templates and macros, not ordinary routines.
If a generic genuinely needs per-instantiation syntax, defer just that
operation with `{.untyped.}`. Test at least two concrete substitutions;
a generic declaration alone is not evidence that either body works.

## Optional references

`ref` and `ptr` are non-nil by default. Write `nil Node` when `Node` already
names a reference type. Bind once and narrow before reading fields.

```nim
# link/main.nim
# expect: 4:0
import std/syncio

type Node = ref object
  value: int

func valueOrZero(n: nil Node): int =
  if n != nil: n.value else: 0

echo valueOrZero(Node(value: 4)), ":", valueOrZero(nil)
```
