---
name: nimony-plugins
description: Build or debug Nimony compile-time plugins. Use for NIF generation, pragma arguments, template expansion, symbol capture, bindSym, genSym, needTypes, loadForeignModule and generic specialization.
license: CC0-1.0
---

# Nimony plugins

Read `src/nimony/lib/plugins.nim` in the compiler checkout that built the
active `bin/nimony`. These examples target `0a9be013`. A plugin runs in a
separate process and cannot query arbitrary compiler scopes.

## Choose the boundary

| Trigger | Input and output |
|---|---|
| Template | `callArgs(root)` starts after the name. Return an expression, statement tree or type for semantic checking. |
| Iterator | Read `forLoopCallArgs`, `forLoopVars` and `forLoopBody`. The body is typed; output is checked again. |
| Module or type | Transform a checked module. Return the **whole** module; there is no second semantic pass. Type triggers also supply definitions. |
| Import | Transform the imported module, not a call in the importer. |

Resolve `.plugin` paths relative to the pragma file. Share an executable
across related entry points with `pluginName(root)`. Treat invocations as
independent and deterministic. Declare file inputs with `dependsOn`.

Look in the supplied tree and definitions first. Request missing type
definitions with `needTypes`. For a known imported symbol, use
`loadForeignModule` to inspect its defining module, including routine bodies.
Treat a cache miss as unknown.

## Decide who owns each name

- **Generated local:** allocate one `genSym()` per lexical definition. Emit `addSymDef` once and `addSymUse` for each reference. A prefix is not hygiene.
- **Fixed helper:** `bindSym` resolves a literal name in the **plugin** module. The default is closed. It does not reconstruct the annotated type's scope.
- **Open operation:** allow client overloads only by design. `brForceOpen` keeps the choice open even with one initial candidate.
- **User expression:** preserve its subtree, symbols and `info`. Do not run a textual replacement pass over imported arguments. Untyped syntax is not bound just because its file is known.

## Traverse and emit

1. Load input once. Copy a bounded `NifCursor` for lookahead. Check `hasMore` before inspecting a child. `skip` advances over one subtree.
2. Start a move-only `NifBuilder` with `createTree()`. Use `withTree` for a known tag. `addSubtree` leaves a cursor in place; `takeTree` advances it.
3. Prefer `Replacer` for a small edit to an existing tree. Consume every child inside `keepTag` or `replaceHead`. `peek` restores the cursor, not output.
4. Return `errorTree(message, node)` for invalid input. Keep assertions for internal invariants. `saveTree` consumes the result.

Read [Hygienic expansion](references/hygiene.md) for a runnable example or
[Declaration lookup](references/types.md) for `needTypes`, `deferExpansion`
and `loadForeignModule`.
