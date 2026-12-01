---
id: K-CODE-UE-BP-BASE-NATIVE-MIGRATION
title: How to move a widely inherited Blueprint base class's logic into C++ without breaking children or placed actors
summary: Insert one native class between the Blueprint base's current native parent and the Blueprint, reparent only that Blueprint, then move logic in small feature slices while the Blueprint stays as a component and default-value shell. Creating a parallel native class and reparenting the children breaks every reference typed to the old native ancestor.
kind: method
scope: Unreal Engine 5 projects with a Blueprint actor base class that has many Blueprint descendants, placed level instances and data references typed to a native ancestor
keywords: [Blueprint nativization, reparent Blueprint, native intermediate class, TSubclassOf, CoreRedirects, ClassRedirects, PropertyRedirects, SimpleConstructionScript, SCS component, default subobject, CreateDefaultSubobject, tagged property serialization, package name table, placed actor, level instance, Blueprint 코드화, 부모 클래스 변경]
status: active
checked_at: "2026-11-27"
context:
  engine: Unreal Engine 5 (package file version ue5=1018 inspected)
---

## Guidance

Treat the move as many small changes ordered by how much serialized content each one touches, not as one conversion.

1. **Measure the blast radius before planning.** Build the descendant tree from each Blueprint's `ParentClass` asset registry tag, and for each Blueprint member (variable, function, SCS component) count the descendant packages and level packages whose name table contains that name. A Blueprint variable or function name that never appears in any level package has no per-instance override there; SCS component names appear in every level that places a descendant, because component instances are serialized with the placed actor.
2. **Keep the class identity of every existing asset.** Add one native class `B` deriving from the Blueprint's current native parent `A`, and reparent only the Blueprint base from `A` to `B`. Children, placed actors and data fields typed `TSubclassOf<A>` stay valid because every class still derives from `A`. Do not create a sibling native class and reparent the children to it: any field, validator or cast that requires `A` then rejects them.
3. **Move logic into `B`, one feature slice per change.** In the same change, implement the slice natively and delete the matching Blueprint graph nodes, then fix the descendants that call or override the moved members. Start with slices that no descendant overrides or calls and that existing tests cover; leave data variables with many child overrides for a dedicated migration step.
4. **Keep SCS components and class defaults in the Blueprint shell** unless there is a concrete reason to make them native. Converting an SCS component into a native default subobject changes how every placed instance's component data is matched and touches every level that places a descendant. Native code can reach the components through typed lookups.
5. **Stop when the Blueprint graph is empty.** A Blueprint that only holds components and defaults is a valid end state. Deleting it additionally requires native components and reparenting every direct child.

Use `ClassRedirects` only for a class that no longer exists. A redirect whose old name is still a compiled native class leaves that class unreachable from assets while code can still cast to it.

## Applicability and exceptions

Applies when the Blueprint base has a native parent that other native or Blueprint classes also derive from. If moving logic into that shared native parent would change siblings that never had the Blueprint behavior, the intermediate class is required; if the Blueprint base is the only user of its native parent, adding the logic to the parent is an alternative.

Not verified here: whether a native property added with exactly the same name and type as a removed Blueprint variable picks up the descendants' serialized overrides on load, and whether a `PropertyRedirects` entry can map a Blueprint variable to a native property. Treat both as hypotheses and test one descendant before relying on them; the safe fallback is a native property with a new name plus an editor script that copies each descendant's value before the Blueprint variable is deleted.

The name-table count is an upper bound for "uses this member": a name also appears for unrelated members with the same spelling and for nodes that only read the value.

## Checks

- Before the reparent and after each slice: compile the Blueprint base and every descendant with zero errors, run data validation, and re-import any data asset whose rows reference the descendant classes.
- After each slice: run the automation tests that cover the moved behavior on authority, owning client and a late-joining client; record manual QA cases for behavior without a harness.
- Recount descendants and level packages that reference each deleted Blueprint member; the count of unresolved references must reach zero before the change lands.
- For a moved replicated variable, check initial state for a late client and change delivery for an already relevant client, including dormancy wake paths.

## Evidence

- Task analysis (2026-11-27), a production UE5 project: one Blueprint actor base with 801 Blueprint descendants (149 direct, depth up to 6) referenced by 946 level packages. Byte scan of package name tables found every SCS component name in all 946 levels and none of the Blueprint's 16 variables or 13 function names in any level; two data variables appeared in 124 and 140 descendants. Static Blueprint text render showed the base's members and class-default overrides (net dormancy, a gameplay cue relation group).
- Prior incident in the same project (2025): a parallel native class was created and descendants were reparented to it. Data import then failed because the data rows' actor class field was typed to the old native ancestor, and a class-default setting on the Blueprint base had to be re-authored. The change was rolled back with a `ClassRedirects` entry from the parallel class to the Blueprint, which left the parallel class compiled but unreachable from assets (zero package references found in this task).
- Engine reference for redirects: [Core Redirects, Epic documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/core-redirects-in-unreal-engine).
- Not executed: the intermediate-class reparent itself and the same-name property hypothesis.
