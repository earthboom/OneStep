---
id: K-CODE-UE-VALIDATOR-HEADLESS-CHECK
title: How to check an editor asset validator result from a headless editor Python script
summary: In UE 5.8 a save made by a headless -ExecutePythonScript run does not show validate-on-save messages, because UEditorValidatorSubsystem queues saved packages for the next editor tick. Call EditorValidatorSubsystem.validate_assets_with_settings with the Manual usecase before and after the change instead, and read the result counts and AssetCheck log lines.
kind: method
scope: Unreal Engine 5 editor Python changing assets that project validators (native UEditorValidatorBase or Editor Utility Blueprint validators) check on save, run headless without an interactive editor session
keywords: [UEditorValidatorSubsystem, EditorValidatorSubsystem, validate_assets_with_settings, ValidateAssetsWithSettings, ValidateAssetsSettings, ValidateAssetsResults, DataValidationUsecase, EDataValidationUsecase, Manual, Save, bValidateOnSave, ValidateSavedPackage, ValidateAllSavedPackages, ShouldValidateOnSave, IsProceduralSave, UEditorValidatorBase, K2_ValidateLoadedAsset, Editor Utility Blueprint validator, AssetCheck, ExecutePythonScript, headless editor, 저장 검사기, 에셋 검증, 검증기]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8 source and editor Python (UnrealEditor-Cmd -ExecutePythonScript, -nullrhi, -unattended)
---

## Guidance

Validate-on-save does not run inside the save call. `FDataValidationModule::OnPackageSaved` passes the package to `UEditorValidatorSubsystem::ValidateSavedPackage`, which returns early when `ShouldValidateOnSave` is false (validate-on-save disabled or suppressed, a procedural save, or an autosave). Otherwise it adds the package to a list and schedules `ValidateAllSavedPackages` with `SetTimerForNextTick`. A headless script that saves and then exits never reaches that tick, so the absence of a validator error after a scripted save is not evidence that the asset passes.

Run the validators explicitly instead:

```python
subsystem = unreal.get_editor_subsystem(unreal.EditorValidatorSubsystem)
settings = unreal.ValidateAssetsSettings()
settings.set_editor_property("validation_usecase", unreal.DataValidationUsecase.MANUAL)
count, results = subsystem.validate_assets_with_settings([asset_data], settings)
# results.num_valid, results.num_invalid, results.num_warnings, ...
```

Run it once before the change to reproduce the reported failure (the validator message appears in the log as an AssetCheck error, and `num_invalid` is nonzero), then again after the change in the same run. Validate every asset whose validator outcome can change: the asset that was edited, and any validator asset that was edited.

## Applicability and exceptions

Manual is the usecase to use when the validator in question accepts it. A validator that limits itself to the Save usecase (through `CanValidate` or its Blueprint override) does not run under Manual; check that validator's usecase filter, and pass that usecase instead. Calling with a usecase does not reproduce the interactive save path's own gating (procedural save, autosave, the validate-on-save setting).

A validator Blueprint that spawns a transient instance of the asset checks components created by the construction script as well as those in the component tree, so a component-class check can fail for a component the Blueprint editor's component list does not show as an added component.

When the change edits a validator Blueprint, compile it before the after-change validation. The checked run did so; validating an edited but uncompiled validator was not tested.

## Checks

- Before-change validation reproduces the reported message and a nonzero `num_invalid`; if it does not, the reproduction or the usecase is wrong.
- After-change validation reports `num_invalid` 0 for each affected asset, and no new AssetCheck error lines appear in the log for that asset.
- Save only when both results are recorded; still ask for one interactive editor save when the original report came from the editor save path.

## Evidence

- Engine source, UE 5.8: `Engine/Plugins/Editor/DataValidation/Source/DataValidation/Private/EditorValidatorSubsystem.cpp`, `ShouldValidateOnSave` and `ValidateSavedPackage` (timer for next tick); `DataValidationModule.cpp`, `OnPackageSaved`.
- Task check (2026-11-30): a scripted headless save of a Blueprint showed no validator error, while the same Blueprint saved in the interactive editor logged a component-class AssetCheck error. `validate_assets_with_settings` with the Manual usecase reproduced that exact message and `num_invalid` 1 before the validator Blueprint change, and `num_valid` 1 after it, in one `-ExecutePythonScript -nullrhi` run. After the change, the user saved the Blueprint in the interactive editor and reported that the error no longer appeared.
