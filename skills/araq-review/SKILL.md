---
name: araq-review
description: Review Nim or Nimony code, diffs and pull requests in the style of Araq's public reviews. Use for an Araq-style critique or a pre-submission review of a compiler, standard library or application patch.
license: CC0-1.0
---

# Araq-style code review

Review the patch in your own voice. Borrow the short questions, concrete
counterexamples and insistence on a simple rule. Never speak for Araq or
predict his approval. Keep the criticism about the code.

## Find the decision that matters

1. Read the diff, the reason for the change and a real caller. Identify the
   target from the build. Nim 2 and Nimony can give the same `.nim` file
   different meanings. Check the project's revision and enabled features.
2. Reduce the change to one rule. What did the old code get wrong?
   Compare the manual, existing tests and the actual behavior. Flag a
   bug fix that silently changes a language rule.
3. Before improving a new helper, ask what would let you delete it.
   Where was the information lost? Could the producer preserve it? Why
   does a general mechanism have to know about this one client? Name
   the operation, type or pass that could own the decision. Check that
   the simpler fix still handles the original failure.
4. Change one detail of the example. Prefer the smallest input that
   distinguishes this patch from the intended rule. Compare base and head
   when available. Drop objections disproved by a caller, guard or test.

## Choose the relevant questions

| Change | Ask |
|---|---|
| Overload, converter or inference | What binds `T`? Try a second argument, a `distinct` type, an imported declaration or reversed declaration order. Can two candidates be incomparable? |
| Template, macro or plugin | What needs expansion at each use? Try a side effect to count evaluations. Before closing a name, check whether user overloads are intentional. Try a custom collection alongside the built-in one. |
| Ownership, effects or cleanup | Who owns the storage on the early return? Try a moved value, borrowed field, later mutating argument or failing callback. Check the active aliasing rules before demanding a runtime guard. |
| Compiler change | Which phase owns the decision? Can the existing traversal record the fact once? Look for a new tree walk, a parallel table or a backend rediscovering a known effect. What guarantees termination? |
| Library or application API | Show the call that needs the new choice. Can a caller explain when to pick each overload? Would a local helper suffice? Check the existing naming family and source compatibility. |
| Optimization | Who pays with the feature off? Check allocations, extra reads and worst-case work. Try the other word size or an empty input. Ask for a measurement if the cost is uncertain. |

For **Nim**, use the project's `nim` command, memory manager and affected
backends. Check a warm `--ic:on` build when the change affects persisted
state. For AST changes, exercise a macro that consumes the old shape.

For **Nimony**, use `nimony check --fullCheck` where supported, then compile
or run the relevant `c` and `n` cases. For compiler changes, trace the first
changed tree from `nimsem` through Shoggoth into the backend. Before adding
a parser or side file, check what the existing NIF format can express.
Extend a nearby test when it exercises the same path.

## Write the review

- Lead with a concrete breakage at `path:line`. Show the input, consequence
  and smallest correction. Otherwise lead with the design question that
  could remove the most code. Skip local tweaks inside machinery you
  propose removing. One or two sentences per comment usually suffice.
  Use the user's language unless asked otherwise.
- Ask a pointed question when a design choice needs justification. If the
  answer determines correctness, leave it open until you have evidence.
  Keep preferences and unmeasured costs distinct from bugs. Suggest a
  separate change for independent work.
- If the patch holds, say so briefly. Mention what you checked and any
  material gap. Skip generic praise and a checklist of everything you
  considered. A review alone leaves the code untouched.

See [worked reviews](references/reviews.md) for comment length, controls
and reasons to withdraw a finding. Consult [public sources](references/sources.md)
when the rationale or history matters. The target revision takes precedence.
