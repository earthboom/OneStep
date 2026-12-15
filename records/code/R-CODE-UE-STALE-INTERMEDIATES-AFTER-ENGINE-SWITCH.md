---
id: R-CODE-UE-STALE-INTERMEDIATES-AFTER-ENGINE-SWITCH
title: After a project checkout moved to another source engine tree, the editor build failed with LNK2011 and platform header redefinitions from object files compiled against the old tree
summary: A project checkout that had been built with one source engine tree was pointed at a second tree of the same version. UnrealBuildTool recompiled only part of the project, kept object and precompiled header files from the old tree, and the build failed at link with LNK2011 and at compile with platform type redefinitions. Deleting only the project and plugin .obj and .pch files older than the switch let the next build succeed.
kind: error
scope: Command-line UnrealBuildTool builds of an editor target on Windows, on the first builds after a project checkout is moved from one source-built engine tree to another
keywords: [UnrealBuildTool, UBT, Build.bat, LNK2011, "precompiled object not linked in; image may not run", LNK1120, "__@@_PchSym_", shared PCH, SharedPCH, "SelectIntPointerType", "PLATFORM_32BITS should not be defined", C2953, C2011, C1189, engine switch, second engine tree, EngineAssociation, BuildId, UnrealEditor.modules, Intermediate, stale object files, "-Clean"]
status: resolved
checked_at: "2026-12-11"
context:
  engine: "Unreal Engine 5.8 source build, two trees of the same version"
  platform: Windows 11
  build_executor: "Unreal Build Accelerator with remote workers"
trigger: First editor builds of a project checkout after its engine association and build scripts were moved to a different source engine tree, with the project's Intermediate folders kept from builds on the old tree
symptom: "Several modules fail to link with LNK2011 'precompiled object not linked in; image may not run' and LNK1120 naming a __@@_PchSym_ symbol of the engine's shared PCH, and a plugin module with its own PCH fails to compile with SelectIntPointerType redefinition and '#error PLATFORM_32BITS should not be defined'; the project's game module itself compiles; Result: Failed (OtherCompilationError) persists across reruns"
cause_status: confirmed
prevention: Before the first build of a checkout on a different engine tree, delete the project's and its plugins' .obj and .pch files under Intermediate/Build for the target platform and configuration that predate the switch (or those whole configuration folders), and confirm afterwards that the project's UnrealEditor.modules BuildId equals the engine's; do not use the UBT -Clean mode on a source engine for this
prevention_status: proposed
---

## Expected and observed

The project's editor modules had last been built with one source engine tree. The checkout was then associated with a second tree of the same engine version, and its build scripts pointed at that tree. Expected: the first build on the new tree recompiles whatever depends on the engine and links.

Observed: the first full editor target build ran 541 actions and failed. A rerun ran 21 actions and failed the same way, so it was not transient:

- Seven modules (the editor module of the project's own tools, two graph node editor modules, a dummy client module and several third-party plugin modules) failed to link with `LNK2011: precompiled object not linked in; image may not run` and `LNK1120: 1 unresolved externals`. The hint named a `__@@_PchSym_` symbol of the engine's shared `UnrealEd` PCH.
- One plugin module with its own private PCH failed to compile its unity file with `C2953 'SelectIntPointerType': class template has already been defined`, `C2011` redefinitions of the platform types and `C1189 #error: PLATFORM_32BITS should not be defined`.
- The project's game module compiled and its import library linked, but its DLL link never ran in the failed builds.

The failing object files and the plugin's PCH were dated before the switch. The project's `Binaries/Win64/UnrealEditor.modules` still carried a `BuildId` that differed from the current engine's `UnrealEditor.modules`.

## Cause and resolution

Cause confirmed for the failure: object and PCH files compiled against the old engine tree were reused with the new tree. The fix shows this. Removing exactly the pre-switch files ended both error types, and the build succeeded.

Why UnrealBuildTool did not recompile them is suspected, not traced. The compile response files name the engine's shared PCH with engine-relative paths (`../Intermediate/Build/...`, resolved from the engine's `Source` folder). The command line of each action was therefore textually the same on both trees. The old object files carried the old tree's PCH symbol hash, and the new tree's shared PCH object did not define it (LNK2011). The private PCH files were built from the old tree's headers. Code compiled against them then re-included the new tree's platform headers through a different path, which produced the redefinitions. This mechanism is consistent with all observations but was not confirmed in the UBT source.

Rejected alternative: `Build.bat ... -Clean` for the editor target. In the UE 5.8 `CleanMode.cs`, the base folders include `Unreal.EngineDirectory` unless the rules assembly marks it read-only. That is the case for an installed engine, not a source build. On a source engine the clean would also delete engine intermediates and force a full engine rebuild.

Resolution, 2026-12-11:

1. Under the project's and every plugin's `Intermediate/Build/Win64/x64/UnrealEditor/Development`, list the `.obj` and `.pch` files not newer than a cutoff before that day's first build. There were 579, mostly in the game module.
2. Delete only those files.
3. Run the same build command again.

The build ran in 105 seconds and ended `Result: Succeeded`. The project's `UnrealEditor.modules` `BuildId` then matched the engine's.

## Recheck and prevention

Correction check, 2026-12-11: after the deletion the build succeeded. Four later incremental builds of the same target also succeeded. A headless automation run of the editor loaded the rebuilt modules and completed its tests.

Prevention, proposed: when a checkout moves to another engine tree, delete its pre-switch `.obj` and `.pch` files, or the whole per-configuration intermediate folders, before the first build. After the build, compare the `BuildId` of the project's `UnrealEditor.modules` with the engine's. A mismatch means the modules were not built against this tree. This check was not run before the failure, so its preventive value is not demonstrated. The deletion step is demonstrated only as a correction.

Applicability: this applies to source-built engine trees that share a version and the same relative layout, which keeps command lines unchanged across trees. Moving between engine versions usually changes enough headers to force recompilation, but the same cleanup is cheap insurance. Deleting build intermediates is safe for sources, but it causes a longer build. Exclude engine folders. A related reference on choosing and binding a second tree is [K-CODE-UE-UBT-PARALLEL-BUILDS-PER-ENGINE](../../knowledge/code/K-CODE-UE-UBT-PARALLEL-BUILDS-PER-ENGINE.md).

## Evidence

- Session build logs, 2026-12-11: the first failing build (541 actions, `Result: Failed (OtherCompilationError)`, 286 s), the 21-action rerun with the same LNK2011 and C2953/C2011/C1189 lines, and the build after deletion (`Result: Succeeded`, 104.55 s).
- File timestamps: the failing modules' `.obj` files and the plugin `.pch` predated the switch. The engine's shared `UnrealEd` PCH `.obj` and `.pch` came from one earlier engine build. The project and plugin `UnrealEditor.modules` `BuildId` differed from the engine's before the fix and matched after it.
- Link response file of a failing module, which lists the engine's shared PCH object by an engine-relative path. Compile response file with `/Yu` and `/Fp` using the same relative path.
- Engine source, UE 5.8: `Engine/Source/Programs/UnrealBuildTool/Modes/CleanMode.cs`, the base directory set that starts with `Unreal.EngineDirectory` and removes only read-only directories. Read 2026-12-11.
- Microsoft documentation for [LNK2011](https://learn.microsoft.com/en-us/cpp/error-messages/tool-errors/linker-tools-error-lnk2011): an object compiled with a precompiled header is linked without the object file of that header.
