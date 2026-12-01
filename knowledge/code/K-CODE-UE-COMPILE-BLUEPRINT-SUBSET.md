---
id: K-CODE-UE-COMPILE-BLUEPRINT-SUBSET
title: How to compile only a chosen set of Blueprints headless and confirm the set actually ran
summary: Run the CompileAllBlueprints commandlet with -AllowListFile, a file under the project directory that lists exact object paths. A list that fails to load only logs an error and the commandlet then compiles every Blueprint, so reconcile the compiled count with the list.
kind: method
scope: Unreal Engine 5 editor commandlet UCompileAllBlueprintsCommandlet, run headless for a baseline or regression compile of a Blueprint subset such as one class tree
keywords: [CompileAllBlueprints, UCompileAllBlueprintsCommandlet, "-run=CompileAllBlueprints", "-AllowListFile", "-BlueprintBaseClass", FPaths::ProjectDir, GetObjectPathString, allow list, Blueprint compile baseline, headless Blueprint compile, Blueprint 일괄 컴파일, 블루프린트 컴파일 기준선]
status: active
checked_at: "2026-12-01"
context:
  engine: "Unreal Engine 5.8 (UnrealEd CompileAllBlueprintsCommandlet.cpp)"
  platform: Windows 11
---

## Guidance

`UCompileAllBlueprintsCommandlet` (`-run=CompileAllBlueprints`) loads each selected Blueprint without compile-on-load and compiles it, then prints `Compiling Completed with N errors and M warnings and K blueprints that failed to load.` Its result code is the error count.

To compile one subset, such as a Blueprint base class and all its descendants:

1. Build the list from the asset registry: one exact object path per line, as `Asset.GetObjectPathString()` returns it (`/Game/Dir/BP_Name.BP_Name`, no `_C` suffix). Matching is exact string equality.
2. Put the file under the project directory, for example in `Saved/`. The commandlet prepends `FPaths::ProjectDir()` to the `-AllowListFile` value, so pass a project-relative path. An absolute path or a file on another drive does not load.
3. Run `UnrealEditor-Cmd <project> -run=CompileAllBlueprints -AllowListFile=Saved/<file>.txt -unattended -nopause` and keep the log.
4. Reconcile before reading the result: count the `Loading and Compiling:` lines, compare them with the list, and name every list entry that did not compile. An entry for a deleted or renamed asset is skipped without a message.

`-BlueprintBaseClass=` does not select a class tree. It selects the Blueprint *asset* class (with subclasses), such as `AnimBlueprint` or `WidgetBlueprint`, through the asset registry. It cannot limit the run to children of one generated class; use the allow list for that.

## Applicability and exceptions

Use this for a compile baseline before and after a reparent or a member move, when a full project compile is too slow or its unrelated errors would hide the subset's result.

The per-asset result lines follow the editor language, so a localized editor writes success and failure text in that language. The `Loading and Compiling:` and `Compiling Completed` lines stayed in English on the checked run; count those.

A compile pass is not a data validation, cook or runtime check. It only shows that each Blueprint loads and its graphs compile against the current native classes.

## Checks

- The log has no `Failed to Load AllowList File!` error. If it has one, the run compiled every Blueprint and the subset result is invalid.
- The number of `Loading and Compiling:` lines equals the number of list entries that still exist, and every missing entry is explained.
- Compare the `Compiling Completed` totals and the names of failing Blueprints with the baseline run, not only the totals.

## Evidence

- Engine source, UE 5.8 `Engine/Source/Editor/UnrealEd/Private/Commandlets/CompileAllBlueprintsCommandlet.cpp`: `-AllowListFile` read at 80-85 and loaded as `FPaths::ProjectDir() + ListFilePath` at 133-140; the filter applies only when the list is nonempty at 228; exact comparison with `GetObjectPathString()` at 284-289; `-BlueprintBaseClass` converted to a class path at 87-91 and used with `GetAssetsByClass(..., true)` at 187.
- Task run, 2026-11-30 and 2026-12-01, UE 5.8 editor on Windows 11: a list written outside the project directory produced `Failed to Load AllowList File!` and the run compiled 11245 Blueprints (`result 24`, matching 24 errors). With the list under `Saved/`, 801 of 802 entries compiled; the missing entry was a Blueprint deleted after the list was made. The editor was Korean-localized: per-asset result lines were Korean, while `Loading and Compiling:` and `Compiling Completed` stayed English.
