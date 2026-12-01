---
id: K-CODE-UE-ROTATING-ATTACH-PARENT
title: 언리얼에서 본으로 움직이던 부품이 컴포넌트째 돌게 될 때 확인할 것
summary: "도는 부품을 본 애니메이션 스켈레탈 메시에서 코드가 상대 회전을 정하는 컴포넌트로 바꾸면, 그 컴포넌트에 붙은 모든 것(이펙트, 사운드, 자식 컴포넌트)이 함께 돈다. 붙어 있는 소비자를 나열하고 돌면 안 되는 것은 이동만 하는 부모로 옮긴다."
kind: method
scope: 언리얼 엔진 5 씬 컴포넌트 부착. 컴포넌트에 붙여 스폰하는 이펙트(UNiagaraFunctionLibrary::SpawnSystemAttached, 게임플레이 큐 부착 대상)
keywords: [Unreal Engine, USceneComponent, AttachToComponent, attach parent, relative rotation, SetRelativeRotation, SpawnSystemAttached, EAttachLocation, KeepRelativeOffset, FGameplayCueParameters, TargetAttachComponent, skeletal mesh, static mesh, bone animation, procedural rotation, art swap, consumer audit]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
---

## Guidance

`USceneComponent`에 붙은 자식의 월드 트랜스폼은 부모의 월드 트랜스폼에 자기 상대 트랜스폼을 합친 것이다. 스켈레탈 메시 안의 본 애니메이션은 본만 움직이고 컴포넌트 트랜스폼은 그대로라서, 본 소켓이 아니라 컴포넌트에 붙은 것은 돌지 않았다. 같은 모습을 코드가 `SetRelativeRotation`을 정하는 스태틱 메시로 다시 만들면 컴포넌트 자체가 돌고, 거기 붙은 자식도 모두 돈다.

본 애니메이션 부품을 컴포넌트 회전으로 바꾸기 전에 다음을 한다.

1. 그 컴포넌트에 붙는 소비자를 나열한다. 액터 안의 자식 컴포넌트, 그 컴포넌트를 부착 대상으로 넘기는 이펙트 스폰(`SpawnSystemAttached`, 게임플레이 큐의 `TargetAttachComponent`), 거기 붙은 사운드 컴포넌트.
2. 각각이 회전을 따라가야 하는지 정한다. 접촉 지점의 스파크, 경고 이펙트, 사운드는 보통 따라가면 안 된다.
3. 따라가면 안 되는 것은 위치 이동은 같이 하지만 돌지는 않는 부모(부품을 옮기는 컴포넌트)에 붙이거나, 월드 위치에 스폰한다.
4. `EAttachLocation::KeepRelativeOffset`에 오프셋이 없으면 이펙트는 새 부모의 피벗에 새 부모의 방향으로 놓인다. 예전 부모에 기본 회전이 있었다면 이펙트 방향이 바뀌므로 화면에서 확인한다.

게임플레이 기하(스윕 원점, 충돌)를 정하는 컴포넌트에는 회전을 걸지 않는다. 표현 전용 자식을 따로 돌린다.

## Applicability and exceptions

컴포넌트를 통한 부착에 해당하고 본 소켓에는 해당하지 않는다. 본 소켓에 붙은 이펙트는 원래 본 애니메이션을 따라갔고, 새 회전은 소켓이 같은 식으로 움직일 때만 따라간다. 부품과 함께 굴러야 하는 소비자(테두리에 붙은 데칼이나 메시)는 도는 컴포넌트에 그대로 둔다.

## Checks

- 액터 그래프와 스폰 코드에서 도는 컴포넌트를 부착 대상으로 쓰는 곳을 모두 찾아 바꾸기 전후 수를 센다.
- 자동 점검은 스폰된 이펙트의 부착 대상이 무엇인지 단정할 수 있다. 모습은 여전히 눈으로 확인해야 한다.

## Evidence

2026-11-30, 기어를 애니메이션 블루프린트가 붙은 스켈레탈 메시에서 이동 거리로 도는 스태틱 메시로 바꾼 게임 트랩에 적용했다. 리뷰에서 기어 컴포넌트에 붙은 게임플레이 큐 두 개가 이제 함께 돈다는 것을 찾았다. 큐를 이동만 하는 부모로 옮겼고, 자동화 테스트가 새 부착 대상을 단정한다. 바꾸기 전후의 화면 모습은 보지 않았다. 엔진 동작: UE 5.8에서 `FFXSystemSpawnParameters`로 `KeepRelativeOffset`과 0 위치를 주어 붙여 스폰하면 시스템이 부착 부모의 피벗에 놓인다(프로젝트 큐 스폰 경로 소스 확인, 따로 시험하지 않음). [Epic, USceneComponent::AttachToComponent](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Components/USceneComponent/AttachToComponent?application_version=5.8) · [Epic, Actor and component transforms](https://dev.epicgames.com/documentation/unreal-engine/transforming-actors-in-unreal-engine?application_version=5.8)
