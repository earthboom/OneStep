---
id: K-CODE-UE-CDO-DUMP-COMPARE
title: How to prove a Blueprint edit left every class default value unchanged, headless
summary: Dump each class default object, each of its native default subobjects and the SCS component templates with the "obj dump" console command between log markers, before and after the edit, and diff the parsed property lines. Python attribute listing misses properties that are editable but not Blueprint-visible, and the subobject data API returns the native archetype for an inherited native component instead of the Blueprint's override.
kind: method
scope: Unreal Engine 5 editor Python run headless (UnrealEditor-Cmd -run=pythonscript) to compare Blueprint class defaults before and after a reparent, member move or other structural edit
keywords: ["obj dump", ObjDump, class default object, CDO, default subobject, CreateDefaultSubobject, SimpleConstructionScript, SCS template, get_editor_property, dir, CPF_BlueprintVisible, CPF_Edit, IsScriptExposedProperty, ShouldExportEditorOnlyProperty, SubobjectDataSubsystem, k2_gather_subobject_data_for_blueprint, SubobjectDataBlueprintFunctionLibrary.get_object, get_components_by_class, execute_console_command, reparent_blueprint, CDO 비교, 클래스 기본값 비교, 부모 변경 검증]
status: active
checked_at: "2026-12-02"
context:
  engine: "Unreal Engine 5.8 (PythonScriptPlugin PyGenUtil.cpp)"
  platform: Windows 11
---

## Guidance

To show that an edit kept every class default value, compare a full property dump of the same objects taken before and after the edit.

1. **Choose the objects.** For each Blueprint: its class default object (CDO); every component the CDO owns (`cdo.get_components_by_class(unreal.ActorComponent)`), which are the native default subobjects whose values the Blueprint overrides; and the SCS templates from `SubobjectDataSubsystem.k2_gather_subobject_data_for_blueprint(bp)` with `SubobjectDataBlueprintFunctionLibrary.get_object(data)`.
2. **Dump with `obj dump`.** Log a begin marker with a stable key, call `unreal.SystemLibrary.execute_console_command(None, "obj dump " + obj.get_path_name())`, then log an end marker. The command writes every reflected property as `  Name=Value`, grouped under `=== <Class> properties ===` headers per declaring class, with object references as paths.
3. **Parse the log** into `{key: {property: value}}`. Drop the class header lines so that a new, empty class level in the hierarchy (for example after inserting an intermediate parent) does not count as a change.
4. **Compare two ways.** In the editing process, dump immediately before and after the edit. In separate fresh processes, dump the unedited assets and the saved result. The fresh comparison also covers what serialization kept, and it can include every descendant of an edited base class.
5. **Gate the save** on a few named values read directly (`get_editor_property` on the CDO or the subobject) when the full comparison is only available after the run; revert the asset from version control if the after-run comparison finds a difference.

Two shortcuts give an incomplete or wrong picture:

- **Python attributes list only Blueprint-visible properties.** `dir(obj)` and attribute access cover properties with `CPF_BlueprintVisible` or `CPF_BlueprintAssignable` (`IsScriptExposedProperty`). In the editor, `get_editor_property(name)` also reaches properties with `CPF_Edit` (`ShouldExportEditorOnlyProperty`), but you must already know the name. A dump built from `dir()` silently omits `EditDefaultsOnly` properties that are not `BlueprintReadOnly` or `BlueprintReadWrite`.
- **The subobject data API returns the native archetype for an inherited native component.** For a component created by `CreateDefaultSubobject` in a native parent, `get_object` on its subobject data in the Blueprint context returned an object whose overridden value was empty. The Blueprint's override is on the CDO's own subobject (`<Package>.Default__<BP>_C:<ComponentName>`). Read native components from the CDO. Use the SCS path for components the Blueprint adds.

## Applicability and exceptions

Checked on Actor Blueprints whose native parents create default subobjects, comparing one base Blueprint in process and about 800 Blueprints across fresh processes. Not checked on Widget or Animation Blueprints, on component templates inherited from a parent Blueprint (the inheritable component handler), or on per-instance values of placed actors in levels. For those, choose the matching template objects or level actors and apply the same dump and compare.

`obj dump` prints the current object state, so transient values set at load time are included. Compare dumps taken under the same conditions (same editor build, same load order). Treat a difference in a transient property as a lead, not as proof of a defect.

The dump is large (about 30 MB of log for about 6,000 objects). Keep the parsing outside the editor process and store only the comparison result with the task.

`SubobjectDataBlueprintFunctionLibrary` logged a deprecation warning in UE 5.8 Python; it still worked.

## Checks

- Before relying on the dump, confirm that a property you know is overridden only in data (an `EditDefaultsOnly` reference on a native subobject) appears in the dump with its expected value.
- Both comparisons report zero differences, and their object and value counts are of the expected size (each Blueprint contributes its CDO plus its native subobjects).
- The asset list used before and after is the same; list assets that no longer exist instead of letting them drop out.
- Version-control status shows only the intended asset as modified after the save.

## Evidence

- Engine source, UE 5.8 `Engine/Plugins/Experimental/PythonScriptPlugin/Source/PythonScriptPlugin/Private/PyGenUtil.cpp`: `IsScriptExposedProperty` (line 1609) requires `CPF_BlueprintVisible | CPF_BlueprintAssignable`; `ShouldExportEditorOnlyProperty` (line 1811) allows `CPF_Edit` properties in the editor.
- Task run, 2026-12-02, UE 5.8 editor on Windows 11, headless `-run=pythonscript`. An `EditDefaultsOnly` asset reference on a native ability system component subobject was absent from the `dir()`-based dump. `get_editor_property` returned it from the CDO subobject. The SCS `get_object` path returned an empty value for the same component. `obj dump` showed the value.
- Same run, a reparent of an Actor Blueprint base to a new native intermediate class: in process, 19 objects and 981 values with 0 differences; in fresh processes, 797 Blueprints (5,913 objects, 286,880 values) with 0 differences.
