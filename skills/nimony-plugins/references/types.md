# Ask for declarations, defer decisions

A structural type can arrive as a full tree. A nominal type can arrive as a
single `Symbol`. An absent declaration means **unknown**, not **generic**.

1. Query `findDecl(defs, id)`. If missing, return `needTypes(missing)` as the entire response. Batch distinct IDs at one graph depth. Each request reruns the plugin with more definitions. Never request an ID already supplied.
2. Use `isTypevarDecl` before `asTypeDecl`. If the result needs a concrete argument, return `deferExpansion()` alone. If symbolic substitution suffices, emit the symbolic result now.
3. `findTypeDecl` excludes type variables. For a specialized declaration, the typevars slot can contain the generic head and actual arguments. Distinguish the definition's owner from the instantiating module.

## Unwrap one distinct layer

```nim
# units/layers.nim
template baseOf*[T](t: typedesc[T]): typedesc {.plugin: "layerplug".}
```

```nim
# units/layerplug.nim
import plugins

proc base(root, defs: NifCursor): NifBuilder =
  let arg = callArgs(root)
  if arg.kind != Symbol: return errorTree("expected a distinct type", arg)
  let decl = findDecl(defs, arg.symId)
  if not decl.hasMore: return needTypes(arg.symId)
  if isTypevarDecl(decl): return deferExpansion()
  let body = decl.asTypeDecl.body
  if body.typeKind != DistinctT: return errorTree("expected a distinct type", arg)
  result = createTree()
  result.addSubtree body.firstChild

saveTree base(loadPluginInput(), loadTypeDefinitions())
```

```nim
# units/usebase.nim
# expect: 24:abc
import std/syncio, layers

type
  Width = distinct int
  Label = distinct string

proc unwrap[T](item: T): baseOf(T) = baseOf(T)(item)
echo unwrap(Width(24)), ":", unwrap(Label("abc"))
```

```nim
# units/wrong.nim
# reject: expected a distinct type
import layers
type Box = object
  value: int
discard baseOf(Box)
```

### Diagnostic control, not a language guarantee

On `e5cbbd77` and `7d1a73fa`, changing only the call context loses the
plugin's custom message. The compiler rejects both files, but reports
`not a type` in a type position. Recheck this pair on compiler upgrades.

```nim
# units/aliascase.nim
# reject: not a type
import layers
type Box = object
  value: int
type Invalid = baseOf(Box)
```

The plugin does not chase alias chains. Test structural inputs,
aliases, nested generic instances and recursive types before extending it.
For debugging, `renderNode` omits source locations; inspect `info` separately.
