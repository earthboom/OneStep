---
id: K-CODE-UE-PYTHON-MONTAGE-EDIT
title: 에디터 Python으로 Unreal 애니메이션 몽타주 에셋에서 바꿀 수 있는 것과 없는 것
summary: 에디터 Python은 시퀀스로 몽타주를 만들고 슬롯, 블렌드 설정, 자동 블렌드 아웃을 정할 수 있다. 하지만 섹션을 다음 섹션에 잇는 것(루프)은 할 수 없다. CompositeSections와 섹션 편집 함수가 스크립트에 노출되지 않기 때문이다. get_editor_property로 읽은 구조체 배열의 원소는 복사본이라 다시 넣어야 한다.
kind: reference
scope: Unreal Engine 5 에디터 Python(unreal 모듈)으로 UAnimMontage 에셋을 만들거나 고치는 작업. 헤드리스 UnrealEditor-Cmd pythonscript 실행 포함
keywords: [UAnimMontage, AnimMontage, AnimMontageFactory, CompositeSections, composite_sections, FCompositeSection, NextSectionName, SetNextSectionName, AddAnimCompositeSection, SlotAnimTracks, slot_anim_tracks, FSlotAnimationTrack, slot_name, get_editor_property, set_editor_property, struct copy, array element copy, montage section loop, looping montage, AnimationBlueprintLibrary, GetMontageSlotNames, editor Python, headless editor, pythonscript commandlet]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 소스 빌드, UnrealEditor-Cmd -run=pythonscript
---

## 지침

몽타주는 트랙을 슬롯 하나에서 재생하고, 시간을 섹션으로 나눈다. 섹션의 다음 섹션이 자기 자신이면 그 섹션이 반복된다.

한 번의 실행에서 확인한, 스크립트로 할 수 있는 일:

- `unreal.AnimMontageFactory`의 `source_animation`에 시퀀스를 넣어 에셋을 만든다. 결과는 세그먼트 하나와 `Default`라는 섹션 하나를 갖는다.
- `set_editor_property`로 `slot_anim_tracks`, `blend_in`, `blend_out`, `blend_out_trigger_time`, `enable_auto_blend_out`을 정한다.
- `get_num_sections()`와 `get_section_name(i)`로 섹션을 읽는다.

스크립트로 할 수 없는 일: 섹션을 다음 섹션에 잇는 것. `CompositeSections`는 에디터나 Blueprint 지정자 없이 `UPROPERTY()`로만 선언되어 에디터 Python에 노출되지 않는다. `UAnimMontage::AddAnimCompositeSection`은 `UFUNCTION`이 아니다. `SetNextSectionName`은 에셋이 아니라 런타임 재생 인스턴스인 `FAnimMontageInstance`에만 있다. `UAnimationBlueprintLibrary`의 몽타주 함수는 `GetMontageSlotNames`뿐이고 섹션 함수는 없다. 그래서 반복할 섹션은 사람이 Montage 에디터의 Sections 패널에서 잇거나, 에디터 C++로 이어야 한다.

구조체 배열에 `get_editor_property`를 쓰면 복사본이 돌아온다. `tracks[0]`을 그 자리에서 고쳐도 에셋은 바뀌지 않는다. 배열을 읽고, 원소를 고치고, 배열에 다시 넣은 뒤(`tracks[0] = track`), 배열 전체를 `set_editor_property`로 넣는다.

## 적용 범위와 예외

UE 5.8에서 시퀀스 하나와 슬롯 트랙 하나로 만든 몽타주로 확인했다. 세그먼트나 슬롯이 여럿인 몽타주는 시험하지 않았다. C++ 에디터 유틸리티나 이후 엔진 버전이 섹션 잇기를 노출하는지는 확인하지 않았다.

구조체 복사 동작은 `slot_anim_tracks`에서 관찰했다. 에디터 Python이 구조체 값을 돌려주는 방식에서 나오는 동작이지만, 다른 구조체 배열은 시험하지 않았다.

## 점검

- 저장한 뒤 몽타주를 다시 읽어 슬롯 이름, 세그먼트 수, 길이, 섹션 수, 섹션 이름, 블렌드 값을 로그로 남긴다. 슬롯이 `DefaultSlot`으로 남았으면 원소를 다시 넣지 않은 것이다.
- 섹션 루프는 스크립트로 확인할 수 없다. Montage 에디터에서 보거나, 루프가 없으면 실패하는 동작 점검(예: 몽타주 길이가 지난 뒤에도 재생 중인지 보는 런타임 테스트)으로 확인한다.
- 반복해야 하는 몽타주를 스크립트로 만들면, 실행 전에 에디터 수동 단계가 필요하다고 미리 밝힌다.

## 근거

- 엔진 소스, UE 5.8: `Engine/Source/Runtime/Engine/Classes/Animation/AnimMontage.h`의 `UPROPERTY() TArray<FCompositeSection> CompositeSections;`, `UPROPERTY(BlueprintReadOnly, Category = "Montage") TArray<struct FSlotAnimationTrack> SlotAnimTracks;`, `FCompositeSection::NextSectionName`(`VisibleAnywhere`), `FAnimMontageInstance::SetNextSectionName`, `UFUNCTION` 없는 `UAnimMontage::AddAnimCompositeSection`.
- 엔진 소스, UE 5.8: `Engine/Source/Editor/AnimationBlueprintLibrary/Public/AnimationBlueprintLibrary.h`. 몽타주 함수는 `GetMontageSlotNames` 하나다.
- 작업 확인(2026-12-14): 헤드리스 pythonscript 실행이 팩토리로 몽타주를 만들고 슬롯, 블렌드, 자동 블렌드 아웃을 정한 뒤 다시 읽어 확인했다. 첫 실행은 원소를 배열에 다시 넣기 전까지 슬롯이 `DefaultSlot`으로 남았다. 섹션에는 다음 섹션이 없었다. 런타임 루프 테스트는 사람이 에디터에서 섹션을 자기 자신에 이을 때까지 실패했고, 이은 뒤 통과했다.
