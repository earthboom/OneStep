---
id: K-CODE-UE-SCS-TO-NATIVE-SUBOBJECT
title: How to turn a Blueprint base class's SCS components into native default subobjects without losing descendant or level data
summary: Create same-name native default subobjects, reset their CreationMethod to Native in PostLoad so placed level instances keep their saved values without a resave, capture descendant ICH overrides and attached SCS nodes before removing the base SCS nodes, then apply each descendant's effective values (ancestors first, own last) to its class default subobjects and propagate them to loaded child actor templates. Verify in a fresh process.
kind: method
scope: Unreal Engine 5 editor scripting that converts components declared in a Blueprint base class's SimpleConstructionScript into native default subobjects of its native parent, when descendants override or attach to those components and levels place descendant instances
keywords: [SimpleConstructionScript, SCS component, USCS_Node, SetParent, RemoveNode, InheritableComponentHandler, ICH, FComponentOverrideRecord, ComponentTemplate, default subobject, CreateDefaultSubobject, RF_DefaultSubObject, CreationMethod, EComponentCreationMethod, BlueprintCreatedComponents, PostLoad, archetype, GetArchetypeInstances, delta serialization, class default object, CDO, ChildActorComponent, ChildActorTemplate, CAT, compile on load, Internal Compiler Error, ClassRedirects, OverrideClassName, ObjectRedirects, Niagara OverrideParameters, Blueprint 컴포넌트 네이티브화, 기본 서브오브젝트]
status: active
checked_at: "2026-12-03"
context:
  engine: Unreal Engine 5.8 source and headless editor (UnrealEditor-Cmd -run=pythonscript with a small C++ editor function library)
---

## Guidance

Treat the conversion as data migration for four kinds of saved data: the base SCS nodes, descendant overrides of the inherited components, descendant SCS nodes attached to them, and placed level instances (including child actor templates).

1. **Native side.** In the native parent's constructor, create each component with `CreateDefaultSubobject` under the same name and class as the SCS variable, rebuild the same attachment, and copy the base SCS template's non-default values (for example a Niagara component's `bAutoActivate`). A property and an SCS variable with the same name in one class cause an Internal Compiler Error on Blueprint compile until the SCS node is removed, so ship the native change and the Blueprint changes together.
2. **Placed level instances need a load-time fix-up, not a resave.** A placed actor saved its SCS component as its own subobject with `CreationMethod = SimpleConstructionScript` and listed it in `BlueprintCreatedComponents`. On load, the linker reuses the native default subobject of the same name and the saved `CreationMethod` overwrites Native, so a later construction script rerun destroys the component. In the native class's `PostLoad` (before `Super::PostLoad`), for each converted component that has `RF_DefaultSubObject`, set `CreationMethod` to `Native` and remove it from `BlueprintCreatedComponents`. Per-instance values such as a relative location stay intact. A level resaved after the conversion stores the native form and no longer needs the fix-up.
3. **Capture before removing.** In one editor process, load the base Blueprint and every descendant. Before touching the base SCS, record for each descendant the inheritable component handler records owned by the base class (the edited properties of each `ComponentTemplate` that differ from its archetype) and its SCS nodes whose parent is a converted component. Keep each captured template object alive (root it); duplicating it can crash in deferred object initialization. Compiling a child after the base node is gone discards its records for that node.
4. **Re-point attached nodes** with `USCS_Node::SetParent(const USceneComponent*)` to the native component found by name on the native class default object; this marks the parent as native. Without it, orphaned nodes are fixed up to the scene root at load.
5. **Remove the base SCS nodes and compile the base.** Then compile descendants parents first and copy the captured values onto each descendant's class default subobjects.
   - Apply the *effective* values: the captures of every Blueprint ancestor, base-most first, then the descendant's own. A descendant that only inherited an override from an intermediate Blueprint keeps its old class default (the native default) across recompile, so the value set on the parent does not flow down; the descendant then saves the native default as an explicit override. Values equal to the parent's subobject are not written by delta serialization, so applying effective values creates no redundant overrides.
6. **Propagate to child actor templates.** A `ChildActorComponent` template actor loaded in the same process was constructed with the native defaults and does not receive later class default changes; when its owner Blueprint is saved, those defaults are written as explicit overrides. After the last compile, for each archetype instance of each converted class default subobject whose outer is an archetype actor that is not a class default object, copy the effective values. Before the conversion such templates had no such component (construction scripts do not run on templates), so they cannot hold per-template edits. Count and save the owner Blueprints and levels that use the converted classes as child actor classes together.
7. **Verify in a fresh process before trusting the result.** In-process checks pass even when the saved data is wrong. Reload and compare: each converted Blueprint's class default subobject values against the effective values, spawned instances of each class, and representative level instances (components, attachment, relative and world transforms). Exclude editor-only billboard components, whose generated names vary.
8. **Before deleting or redirecting the base Blueprint,** resave every descendant so no inheritable component handler record still names the base class. A stale record whose owner class resolves through a redirect hits a `CastChecked` in the handler. A class redirect from a Blueprint generated class to a native class needs `OverrideClassName="/Script/CoreUObject.Class"`; soft object references need an `ObjectRedirects` entry.

## Applicability and exceptions

Applies to scene and actor components declared in a Blueprint base's SCS when the native parent can own them. A placeholder default scene root that the Blueprint never instantiates needs no native counterpart; descendant overrides of it are editor-only.

Headless level loads in a commandlet do not rerun construction scripts of placed actors, so a capture shows the saved component state. A level saved before its Blueprint gained components shows those components only after a resave; separate that content drift from conversion effects by checking the original level package.

Not verified: the class redirect and soft reference handling in item 8 (engine source reading only), and child actor templates stored in levels that are loaded in the conversion process.

## Checks

- Before: list per converted component the descendants with overrides, attached nodes, and levels storing instances; pick pilot descendants that cover each kind plus their ancestor chains, sorted parents first.
- After the conversion run: captured values reapplied with zero mismatches, zero remaining handler records owned by the base class, every attached node re-pointed.
- In a fresh process: effective class default values match, spawned instances match, placed instances match with zero components left in `BlueprintCreatedComponents` or with a non-native `CreationMethod`.
- Resave the pilot levels and reload: still equal, and the `PostLoad` fix-up no longer fires for them.
- Expect the conversion process's first base load to log the duplicate-name Internal Compiler Errors and the commandlet to exit non-zero; the conversion and saves still succeed.

## Evidence

- Pilot (2026-12-03), a production UE 5.8 project: five components converted on a Blueprint base with 919 descendants; 38 pilot descendants and four levels (62 placed instances, 31 spawned classes). After fixes: 54 own and 70 effective values (Niagara `OverrideParameters` and `Asset`, audio component relative location and rotation, root component scale, mobility and replication) matched in a fresh process; 66 attached nodes re-pointed; placed and spawned component values equal before and after; 310 placed components reset by the `PostLoad` fix-up on load and 0 after the levels were resaved.
- The first run lost an inherited relative location on 17 placed instances of 8 classes (the effective-value rule, item 5); a text render of a saved grandchild showed an explicit zero override. The second run still lost it on 6 child actors spawned from child actor templates (item 6); text renders of the owner Blueprints showed explicit zero overrides on the template components.
- Engine source (UE 5.8): linker reuse of native default subobjects (`LinkerLoad.cpp`), construction script component destruction on rerun (`ActorConstruction.cpp`), duplicate-name compile error (`KismetCompilerMisc.cpp`), handler records discarded on child compile (`InheritableComponentHandler.cpp`), orphaned SCS node fix-up (`SimpleConstructionScript.cpp`), `USCS_Node::SetParent` (`SCS_Node.cpp`), handler `CastChecked` on owner class (`InheritableComponentHandler.cpp`), class redirect precedent with `OverrideClassName` (`BaseEngine.ini`).
- Related: [base class migration plan](K-CODE-UE-BP-BASE-NATIVE-MIGRATION.md), [moving SCS components headless](K-CODE-UE-SCS-REPARENT-HEADLESS.md), [CDO dump comparison](K-CODE-UE-CDO-DUMP-COMPARE.md).
