---
id: K-CODE-UE-PYTHON-MONTAGE-EDIT
title: What editor Python can and cannot change on an Unreal animation montage asset
summary: Editor Python can create a montage from a sequence, set its slot, blend settings and auto blend out, but cannot link a section to a next section (loop), because CompositeSections and the section editing functions are not exposed to scripting. Struct array elements read through get_editor_property are copies and must be written back.
kind: reference
scope: Unreal Engine 5 editor Python (unreal module) creating or editing UAnimMontage assets, including headless UnrealEditor-Cmd pythonscript runs
keywords: [UAnimMontage, AnimMontage, AnimMontageFactory, CompositeSections, composite_sections, FCompositeSection, NextSectionName, SetNextSectionName, AddAnimCompositeSection, SlotAnimTracks, slot_anim_tracks, FSlotAnimationTrack, slot_name, get_editor_property, set_editor_property, struct copy, array element copy, montage section loop, looping montage, AnimationBlueprintLibrary, GetMontageSlotNames, editor Python, headless editor, pythonscript commandlet]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 source build, UnrealEditor-Cmd -run=pythonscript
---

## Guidance

A montage plays its tracks under one slot and splits time into sections. A section loops when its next section is itself.

What a script can do, checked in one run:

- Create the asset with `unreal.AnimMontageFactory`, setting `source_animation` to the sequence. The result has one segment and one section named `Default`.
- Set `slot_anim_tracks`, `blend_in`, `blend_out`, `blend_out_trigger_time` and `enable_auto_blend_out` with `set_editor_property`.
- Read sections with `get_num_sections()` and `get_section_name(i)`.

What a script cannot do: link a section to a next section. `CompositeSections` is declared as `UPROPERTY()` with no editor or Blueprint specifier, so editor Python does not expose it. `UAnimMontage::AddAnimCompositeSection` is not a `UFUNCTION`. `SetNextSectionName` exists only on `FAnimMontageInstance`, the runtime playing instance, not on the asset. `UAnimationBlueprintLibrary` offers `GetMontageSlotNames` for montages and nothing for sections. A looping section therefore has to be linked by a person in the Montage editor's Sections panel, or by editor C++.

`get_editor_property` on an array of structs returns copies. Changing `tracks[0]` in place changes nothing on the asset. Read the array, change the element, assign it back into the array (`tracks[0] = track`), then call `set_editor_property` with the whole array.

## Applicability and exceptions

Checked on UE 5.8 for a montage made from one sequence with one slot track. Montages with several segments or slots were not tested. Whether a C++ editor utility or a later engine version exposes section linking was not checked.

The struct copy behavior was observed for `slot_anim_tracks`. It follows from how editor Python returns struct values, but other struct arrays were not tested.

## Checks

- After saving, read the montage back and log slot name, segment count, length, section count, section names and blend values. A slot left at `DefaultSlot` means the element was not written back.
- A script cannot confirm the section loop. Check it in the Montage editor, or with a behavior check that fails without it, such as a runtime test that the montage is still playing after its length.
- If a montage must loop and the change is scripted, plan a manual editor step and say so before the run.

## Evidence

- Engine source, UE 5.8: `Engine/Source/Runtime/Engine/Classes/Animation/AnimMontage.h`, `UPROPERTY() TArray<FCompositeSection> CompositeSections;`, `UPROPERTY(BlueprintReadOnly, Category = "Montage") TArray<struct FSlotAnimationTrack> SlotAnimTracks;`, `FCompositeSection::NextSectionName` (`VisibleAnywhere`), `FAnimMontageInstance::SetNextSectionName`, and `UAnimMontage::AddAnimCompositeSection` without `UFUNCTION`.
- Engine source, UE 5.8: `Engine/Source/Editor/AnimationBlueprintLibrary/Public/AnimationBlueprintLibrary.h`, `GetMontageSlotNames` is the only montage function.
- Task check (2026-12-14): a headless pythonscript run created a montage with the factory, set slot, blend and auto blend out, and read them back. The first run left the slot at `DefaultSlot` until the element was assigned back into the array. The section had no next section; a runtime looping test failed until a person linked the section to itself in the editor, then passed.
