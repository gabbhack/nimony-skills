# Evaluate once, bind explicitly

`twicePlus(value, extra)` evaluates `value` once and adds `extra` using the
plugin's arithmetic. Put the three files together. Run `nimony c -r client.nim`
and `nimony n -r client.nim` with the compiler's validator installed.

```nim
# hygienic/weights.nim
template twicePlus*(value, extra: untyped): untyped {.plugin: "expandweight".}
```

```nim
# hygienic/expandweight.nim
import plugins

proc expand(root: NifCursor): NifBuilder =
  var arg = callArgs(root)
  let loc = arg.info
  let saved = genSym()
  result = createTree()
  result.withTree ExprX, loc:
    result.withTree StmtsS, loc:
      result.withTree LetS, loc:
        result.addSymDef saved, loc
        result.addEmptyNode3(loc)
        result.takeTree arg
    result.withTree CallX, loc:
      result.bindSym "+"
      result.withTree CallX, loc:
        result.bindSym "+"
        result.addSymUse saved, loc
        result.addSymUse saved, loc
      result.addSubtree arg

saveTree expand(loadPluginInput())
```

```nim
# hygienic/client.nim
# expect: 37:1
import std/syncio, weights

proc sample(calls: var int): int =
  inc calls
  result = 15

func `+`(a, b: int): int = 91
let saved = 7
var calls = 0
let total = twicePlus(sample(calls), saved)
echo total, ":", calls
```

Three independent checks: `calls` stays at one; the second argument still
reads the caller's `saved`; the caller's `+` cannot replace the bound helper.

## Annotation probes

- Compare expansion next to the declaration with expansion in a client importing only the type. Try a bare constant, a call and a compound expression.
- Give an owner constant the spelling of a generated key table. If `len(table)` silently returns the field count instead of the owner's constant length, check local capture before debugging overload resolution.
- Keep generated bindings scoped. A flat spelling-to-symbol map fails when sibling branches declare separate locals with the same spelling.
- A closed `CchoiceX` restricts the candidate set; it does not recreate lexical precedence. An `OchoiceX` permits more candidates. Test colliding overloads with the same signature separately from accidental local capture.
- If using `parseStmt`, substitute only marked holes in the generated skeleton. Never serialize user expressions to text and reparse them.
