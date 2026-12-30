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

### Diagnostic control

On `0a9be013`, changing only the call context still loses the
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

## Inspect an imported declaration

`loadForeignModule` reads one semchecked `.s.nif` in the project's build
cache. It records that file with `dependsOn`. It does not follow imports.
Check `found` before drawing conclusions about the module and `hasMore`
before inspecting the declaration. Routine locals have no module suffix.
The standard library normally lives in a separate cache.

```nim
# foreign/schema.nim
type UserId* = distinct int
```

```nim
# foreign/describe.nim
import plugins

proc classify(arg: NifCursor): string =
  if arg.kind != Symbol: return "unknown"
  let owner = loadForeignModule(arg.symId)
  if not owner.found: return "unknown"
  let decl = owner.findDecl(arg.symId)
  if not decl.hasMore or decl.stmtKind != TypeS: return "unknown"
  if decl.asTypeDecl.body.typeKind == DistinctT: "distinct" else: "other"

var tree = createTree()
tree.addStrLit classify(callArgs(loadPluginInput()))
saveTree move(tree)
```

```nim
# foreign/client.nim
# expect: distinct:unknown
import schema, std/syncio
template shapeOf[T](t: typedesc[T]): string {.plugin: "describe".}
echo shapeOf(UserId), ":", shapeOf(int)
```

In a scratch copy replace `distinct int` with `object` and rebuild in the
same cache. Expect `other:unknown`. Compare with a clean build if the
plugin sees an older declaration.
