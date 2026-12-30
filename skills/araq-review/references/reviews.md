# Worked reviews

These are original review comments. The file writer example examines a
specific Nimony revision. The other scenarios are illustrative.

## A template replaces a function

The old function accepted an `int`. The patch promises the same behavior
after inlining. A constant argument hides the difference.

```nim
# evaluation/sample.nim
# expect: 9:2 9:1
when defined(nimony):
  import std/syncio

template square(x: untyped): untyped = x * x
func squared(x: int): int = x * x
proc sample(calls: var int): int =
  inc calls
  result = 3

var calls = 0
let a = square(sample(calls))
let before = calls
let b = squared(sample(calls))
echo a, ":", before, " ", b, ":", calls - before
```

> `maths.nim:12` — `square(sample(calls))` calls `sample` twice. Why does
> this need to be a template? Keep the function.

If syntax is essential, try a single hygienic binding and verify the
argument's evaluation count. Drop the objection if the count is one. Do not
promise that the compiler will inline the function without checking.

## A binary writer borrows a text helper

The API accepts a byte string of known length. The change replaces the
explicit length with a scan for a terminator.

```nim
# bytes/length.nim
# expect: 2:2 1:3
when defined(nimony):
  import std/syncio

func scanned(s: string): int =
  result = 0
  for c in s:
    if c == '\0': break
    inc result

let plain = "ab"
let binary = "a\0b"
echo scanned(plain), ":", plain.len, " ", scanned(binary), ":", binary.len
```

> `writer.nim:38` — Why scan the buffer? `"a\0b"` writes one byte here.
> Pass `s.len` to the existing writer.

Withdraw this for an API explicitly defined to write a NUL-terminated
C string. Check how that boundary handles embedded NULs before suggesting
a replacement.

## The last write is still in the buffer

On Linux, compare a device that accepts writes with one that opens but
rejects writes. Check the error flag before and after close. Then try
the same byte through the wrapper. The output records the observed bug.

```nim
# buffered/finish.nim
# expect: false->false ok=true / false->true ok=true
import std/syncio

proc probe(path: string): string =
  let f = open(path, fmWrite)
  f.write "x"
  let before = f.failed
  close(f)
  let ok = tryWriteFile(path, "x")
  result = $before & "->" & $f.failed & " ok=" & $ok

echo probe("/dev/null"), " / ", probe("/dev/full")
```

In [Nimony `0a9be013`](https://github.com/nim-lang/nimony/blob/0a9be013db2e0b2361859a3e72a39d2023447b43/lib/std/syncio.nim#L661-L670),
`tryWriteFile` returns `true` for both paths. Its internal
[`fclose`](https://github.com/nim-lang/nimony/blob/0a9be013db2e0b2361859a3e72a39d2023447b43/lib/std/syncio.nim#L423-L429)
flushes the buffer and returns the OS close status. The flush can set
the error flag even when the OS close succeeds.

> `lib/std/syncio.nim:666` — `tryWriteFile("/dev/full", "x")` returns
> `true`. Why check `failed(f)` before the flush? Check it after
> `fclose` and keep the close status check.

Retest on the target revision. Withdraw this finding once the second
call reports `ok=false` and the control still reports `ok=true`.

## A compiler pass starts answering another pass's question

Suppose a code generator now descends into every called routine to decide
whether a call can raise. Check what the call's type already records at
that point, including for an indirect call.

> `emit.nim:91` — Which body do we inspect for a proc parameter? The
> proc type already carries the effect. Use it here.

If the effect disappeared during lowering, point to the first transform
that dropped it. If you have not established whether it survives, ask
where it is lost. Never assert a field exists from a similar compiler's IR.

## A shorter objection can be enough

When a new helper repeats the loop walk that already counts reads,
check that both walks visit the same nodes under the same conditions.

> `loops.nim:76` — Why walk the loop again? Have `countUsages` return
> both reads and writes.

If writes depend on the completed read set, the walks may serve different
purposes. A second traversal alone proves no regression.

## What if the old behavior was intentional?

A code generator starts qualifying every emitted `len` with `system`
to stop an unrelated overload from capturing a built-in sequence operation.
Test both a sequence with a conflicting overload and a user-defined buffer
that supplies its own `len` and `[]`.

> `generate.nim:27` — What happens to a buffer that defines its own
> `len`? Does the generator promise to accept only built-in sequences?

If custom containers are supported and the call now fails, show the
failing instantiation and preserve open lookup for that path.

## Remove the need for a fix

A cache reader now sorts declarations into their original order. Before
suggesting a faster sort, check how the writer got them and what order
the format guarantees.

> `cache.nim:53` — Why recover declaration order in every reader?
> Can the writer emit the declarations in that order to begin with?

If existing cache files must remain readable, account for that constraint.
If the writer also lost the order, trace it one step further back.

## No finding

> No issue found. The direct and imported calls select the same overload
> in both declaration orders. I only ran the native backend.

Report only checks you actually performed.
