---
id: K-CODE-UE-BP-COMPONENT-DELETE-DANGLING-CALLS
title: What deleting a Blueprint component leaves behind in its graphs, and how to clean it up
summary: Deleting a Blueprint-added component destroys only the Get nodes of its variable; the function calls those nodes fed stay in the graph with an empty Target pin, and the editor still saves the asset with compile errors. After a component deletion, compile, look for "This blueprint (self) is not a X, therefore 'Target' must have a connection", remove the dangling calls and the pure nodes that fed only them, and rejoin the exec chain.
kind: method
scope: Unreal Engine 5 Blueprint construction script (SCS) components deleted in the Blueprint editor or through SubobjectDataSubsystem; graphs that called functions on that component
keywords: [Blueprint, SimpleConstructionScript, SCS component, delete component, SubobjectDataSubsystem, DeleteSubobject, delete_subobject, FBlueprintEditorUtils::RemoveVariableNodes, K2Node_VariableGet, K2Node_CallFunction, self pin, Target pin, PinMustHaveConnection_WrongClass_ErrorFmt, compile error, exec chain, dangling node, orphan node, 컴포넌트 삭제, 끊긴 노드]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8 source and editor
---

## Guidance

Deleting an SCS component calls `FBlueprintEditorUtils::RemoveVariableNodes` for the component's variable name. That destroys every `UK2Node_Variable` node (Get and Set) for the variable in every graph of the Blueprint, and nothing else. Calls that took the component as their Target, such as `SetRelativeLocation` or `SetRelativeScale3D` on a scene component, stay where they were with an unlinked Target (self) pin. The pure nodes that computed their inputs also stay.

The compiler then reports, once per dangling call, `This blueprint (self) is not a <Class>, therefore 'Target' must have a connection.` The editor saves the package anyway, so a saved asset can carry these errors until someone compiles it again.

After deleting a component, by hand or from a script:

1. Compile and read the messages. An error of the form above, on a function call whose class is the deleted component's class, marks a dangling call.
2. Remove each dangling call. Then remove pure nodes whose outputs fed only removed nodes, repeating until none are left.
3. If the removed calls sat in an exec chain, connect the pin that drove the first removed call to the pin the last removed call drove.
4. Compile again with zero errors before saving.

To avoid the dangling state, remove the calls that use the component before deleting it: list every Get node of the component variable, the impure calls it feeds and their exec neighbors, delete those, then delete the component.

## Applicability and exceptions

This covers SCS components added in the Blueprint. Bound component events (`UK2Node_ComponentBoundEvent`) are handled separately in the same delete path; the engine marks them with their own compiler errors instead of removing them. A call whose Target was the Blueprint's own class compiles without a link, so it is not caught by this error; only calls on another class are. A dangling call that happens to accept self (for example an Actor function on an Actor Blueprint) would silently retarget to self, so check the removed variable's former consumers rather than relying on compile errors alone.

Instances already spawned in the editor world keep running the old bytecode until the Blueprint recompiles; between the delete and the recompile they log `Attempted to access TRASH_... via property <Component>`. That warning is a side effect of the edit, not a separate defect.

## Checks

- Before deleting, record the component's Get nodes and their consumers per graph; after deleting, confirm no node names the variable.
- Compile and require zero errors; count dangling-target errors before the cleanup and confirm they drop to zero.
- In each graph that held a removed call, confirm the exec link that replaced it, and confirm other graphs are unchanged (compare node titles, classes and links before and after).
- Check for orphaned pins after the cleanup.

## Evidence

- Engine source, UE 5.8: `Editor/SubobjectDataInterface/Private/SubobjectDataSubsystem.cpp`, `DeleteSubobjects` calls `FBlueprintEditorUtils::RemoveVariableNodes` for the deleted SCS node's variable and flags bound events; `Editor/UnrealEd/Private/Kismet2/BlueprintEditorUtils.cpp`, `RemoveVariableNodes` destroys only `UK2Node_Variable` nodes with that name; `Editor/KismetCompiler/Private/KismetCompilerMisc.cpp`, message `PinMustHaveConnection_WrongClass_ErrorFmt`.
- Task observation (2026-11-30): a decal component was deleted in the Blueprint editor and saved. The editor log showed two compile errors of the form above, then the package save. A later headless snapshot of the graph had no Get node for the component and two scene component calls with unlinked Target pins. A script removed those two calls and four pure nodes that fed only them, connected the preceding call to the following one, and compiled with zero errors; other graphs compared unchanged.
