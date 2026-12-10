---
id: K-CODE-UE-TIMER-MANAGER
title: 실행 중인 핸들을 다시 설정할 때 Unreal FTimerManager가 하는 일, SetTimerForNextTick의 차이, 소유자보다 오래 남는 타이머
summary: 아직 살아 있는 타이머를 가리키는 핸들로 SetTimer를 부르면 그 타이머를 지우고 새 핸들 값으로 새 타이머를 만들며, 주기가 0 이하면 지우기만 한다. SetTimerForNextTick은 핸들을 받지 않고 다음 타이머 매니저 tick에 도는데, 같은 프레임 뒤쪽일 수 있다. 엔진은 EndPlay나 파괴 때 액터의 타이머를 지우지 않으므로, 정리는 델리게이트 종류에 달렸다.
kind: reference
scope: 게임 스레드에서 UWorld::GetTimerManager 또는 AActor::GetWorldTimerManager로 쓰는 Unreal Engine 5 FTimerManager. 네이티브 C++ 타이머와 Blueprint의 이벤트 또는 함수 타이머 노드
keywords: [FTimerManager, deferred show, deferred reveal, reverse path cancel, per-frame reconcile, FTimerHandle, SetTimer, SetTimerForNextTick, ClearTimer, ClearAllTimersForObject, FTimerDelegate, CreateUObject, CreateWeakLambda, CreateLambda, TFunction, bRequiresDelegate, ETimerStatus, ActivePendingRemoval, TimerManager.GuaranteeEngineTickDelay, UGameInstance::GetTimerManager, AbilitySystem.ClearAbilityTimers, UUserWidget::CancelLatentActions, timer restart, debounce, dangling capture]
status: active
checked_at: "2026-12-08"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 source)
---

## 지침

**이미 실행 중인 핸들을 다시 설정할 때.** `SetTimer(Handle, ...)`는 먼저 핸들을 찾는다. 아직 살아 있는 타이머를 가리키면 그 타이머를 지우고, 새 타이머를 더한 뒤 핸들을 새 인덱스와 일련번호로 덮어쓴다. 남는 것은 없다. 카운트다운은 새 주기로 처음부터 다시 시작하고, 옛 델리게이트와 그 페이로드는 버려지며, 옛 핸들 값을 복사해 둔 것은 더 이상 아무것과도 맞지 않는다. 그래서 "같은 멤버 핸들로 SetTimer를 다시 부르기"가 재시작이나 디바운스의 표준 방식이다. 주기가 0 이하면 지우고 핸들을 무효로 만들기만 하며 델리게이트는 부르지 않는다. 다른 핸들 변수로 설정한 타이머는 서로 독립이므로, 버린 지역 `FTimerHandle`은 취소할 수 없고 반복 호출이 쌓인다.

타이머 자신의 콜백 안에서 다시 거는 것은 안전하다. 실행 중인 타이머가 제거되고 그 타이머의 반복이 멈추며, 새 타이머는 정상으로 예약된다.

**지운 타이머.** 활성 타이머에 `ClearTimer`를 부르면 `ActivePendingRemoval`로 표시만 하고, 항목은 tick 뒤쪽에서 제거한다. 조회 함수는 이미 없는 것으로 다루므로 `IsTimerActive`는 곧바로 false다.

**SetTimerForNextTick.** 부를 때마다 새 핸들을 돌려주고 핸들 인자가 없으므로 앞선 요청을 대신하지 않는다. 호출자가 저장해 둔 이전 핸들을 지우지 않으면 두 번 부르면 두 번 돈다. 기본값 `TimerManager.GuaranteeEngineTickDelay=0`에서는 타이머가 현재 타이머 시계로 활성화되고, 시간을 진행시키는 다음 `FTimerManager::Tick`에서 발동한다. `UWorld::Tick`은 타이머 tick을 `TG_PostPhysics` 뒤, `TG_PostUpdateWork` 앞에서 돌린다. 그래서 한 프레임에서 그 지점 전(네트워크 수신, post physics까지의 tick group)에 한 요청은 같은 프레임 뒤쪽에서 돌고, 타이머 콜백 안이나 타이머 tick 뒤에 한 요청은 다음 프레임에 돈다. CVar를 1로 두면 타이머 tick 전에 한 요청도 엔진 프레임 경계를 넘는 것이 보장된다. 타이머 tick 전에 한 일반 `SetTimer`는 대기로 잡혀 설정한 프레임에는 절대 발동하지 않는다.

**소유자 파괴.** 이 엔진 버전에서 `AActor::EndPlay`와 액터 파괴는 `ClearAllTimersForObject`를 부르지 않는다. 일어나는 일은 델리게이트에 달렸다:

| 델리게이트 | 실행 전 약한 검사 | `ClearAllTimersForObject(Object)`의 키 |
| --- | --- | --- |
| UObject의 메서드(`SetTimer(Handle, this, &Method)`, `CreateUObject`, `BindUObject`) | 한다. 파괴됐거나 가비지인 객체면 아무 일도 하지 않고, 반복 타이머는 다음 발동 때 제거된다. | 그 객체로 잡힌다 |
| 동적 델리게이트(Blueprint 타이머, `CreateUFunction`) | 한다 | 그 객체로 잡힌다 |
| `CreateWeakLambda(Context, ...)` | 컨텍스트 객체에만 한다 | 설정한 클래스가 아니라 컨텍스트 객체로 잡힌다 |
| `CreateLambda`, 날 `TFunction` 람다, `CreateRaw` | 하지 않는다. 만료되면 언제든 돈다. | 잡히지 않는다. `ClearAllTimersForObject`가 보지 못한다. |

엔진에서 타이머를 지우는 소유자는 둘이다. `UGameplayAbility::EndAbility`는 `AbilitySystem.ClearAbilityTimers`가 1(기본값)인 동안 `ClearAllTimersForObject(this)`를 부르고, `UUserWidget::CancelLatentActions`는 불렸을 때 그렇게 한다. `UWorld::GetTimerManager`는 게임 인스턴스가 있으면 게임 인스턴스의 타이머 매니저를 돌려주므로, 지우지 않은 타이머는 그것을 설정한 월드보다 오래 살아 레벨 전환 뒤에 발동할 수 있다.

## 적용 범위와 예외

- 기본 타이머 경로에서 확인했다. AutoRTFM 트랜잭션 타이머가 활성이면 닫힌 트랜잭션 안의 설정과 지우기 호출은 커밋이나 중단까지 미뤄진다.
- 약한 검사는 바인딩된 객체만 검증한다. 페이로드나 람다 캡처로 복사한 다른 UObject는 보호되지 않으며, `this`에 바인딩된 약한 람다 안에서 `[this]`나 지역 변수를 참조로 캡처하는 것은 캡처한 모든 객체가 `this`만큼 살 때만 안전하다.
- 소유자가 죽은 비반복 약한 바인딩 타이머는 일찍 제거되지 않는다. 만료될 때까지 남아 있다가 아무 일도 하지 않고 돈다.
- `SetTimerForNextTick`은 네트워크 전송 경계가 아니다. 같은 프레임에 요청한 RPC와 파괴는 여전히 같은 전송에 나갈 수 있다.
- 엔진 자체의 대기 지연 어빌리티 태스크는 지속 시간이 0 이하면 `SetTimerForNextTick`으로 바꾼다. 그런 지속 시간을 그대로 `SetTimer`에 넘기는 래퍼는 끝나지 않는다.

## 점검

- `SetTimer`마다 두 번째 호출이 재시작해야 하는지, 무시해야 하는지(`IsTimerActive`로 막음), 나란히 돌아야 하는지(핸들 분리) 정한다. 두 목적에 같은 멤버 핸들을 넘기면 두 번째 호출이 첫 번째를 조용히 취소한다.
- 데이터나 콘솔 변수에서 올 수 있는 주기마다, 0 이하인 경우에도 콜백을 부르거나 명시적으로 건너뛰는지 확인한다.
- `SetTimerForNextTick`마다 호출자에게 필요한 것이 "이 프레임의 tick group 뒤"(타이머 tick 전이면 맞음)인지 "프레임 경계 뒤"(CVar, 타이머 tick 뒤에 만든 타이머, 또는 다른 방법이 필요)인지 확인한다. 요청이 반복될 수 있으면 돌려받은 핸들을 저장하고 지운다.
- 상태를 적용하는(보이기, 켜기, 붙이기) 지연 타이머마다 그것을 되돌리는 동작(숨기기, 끄기, 초기화)을 찾아 그 동작이 저장한 핸들을 지우는지 확인한다. 그렇지 않으면 타이머가 발동하기 전에 한 되돌리기가 발동할 때 무너지고, 객체는 되돌린 데이터를 가진 채 적용된 상태로 남는다(예: 내용 없이 보임). 매 프레임 되돌리기를 반복하는 주기적 보정이 이 경쟁을 가리고, 그런 보정을 없애면 경쟁이 드러난다. 그러니 보정을 없애기 전에 같은 프레임에 적용한 뒤 되돌리는 순서를 시험한다.
- 람다나 날 델리게이트마다 캡처한 포인터를 나열하고, 모든 종료 경로에서 그것을 지우는 코드를 찾는다. `ClearAllTimersForObject`와 어빌리티 종료는 지우지 않는다.
- 핸들을 버린 반복 타이머마다 소유자가 파괴될 때까지 도는 것이 의도인지 확인한다.

## 근거

2026-11-20에 UE 5.8 릴리스 소스에서 읽었다:

- `Engine/Source/Runtime/Engine/Private/TimerManager.cpp`: `InternalSetTimer`(조회, 지우기, 주기 검사, `HasBeenTickedThisFrame`에 따른 대기 대 활성), `InternalSetTimerForNextTick`(`GuaranteeEngineTickDelay`, `ExpireTime = InternalTime`), `InternalClearTimer`(`Executing`을 포함한 상태별 처리), `InternalClearAllTimers`(`ObjectToTimers` 사용), `AddTimer`(`GetBoundObject`로 만든 키), `Tick`(엄격한 `InternalTime > ExpireTime`, `!bRequiresDelegate || IsBound()`인 동안만 반복 재예약, 끝에서 대기 승격), `FTimerUnifiedDelegate::IsBound`, `GetBoundObject`, `Execute`.
- `Engine/Source/Runtime/Engine/Public/TimerManager.h`: `ClearTimer`, `ClearAllTimersForObject`, `FTimerData::bRequiresDelegate`.
- `Engine/Source/Runtime/Core/Public/Delegates/DelegateInstancesImpl.h`: `GetObjectForTimerManager`는 펑터(람다) 인스턴스에서 null을, 약한 펑터 인스턴스에서 컨텍스트 객체를 돌려준다. UObject, 약한 람다, 날 인스턴스의 `IsSafeToExecute`.
- `Engine/Source/Runtime/Engine/Private/LevelTick.cpp`: `GetTimerManager().Tick` 주변의 tick group 순서.
- `Engine/Source/Runtime/Engine/Private/Actor.cpp`: `AActor::EndPlay`에 타이머 정리가 없다. `Engine/Source/Runtime/Engine/Private/World.cpp`: `UWorld::GetTimerManager`.
- `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Private/Abilities/GameplayAbility.cpp`: `FAbilitySystemTweaks::ClearAbilityTimers`와 `EndAbility` 호출. `Private/Abilities/Tasks/AbilityTask_WaitDelay.cpp`: 지속 시간 0 분기. `Engine/Source/Runtime/UMG/Private/UserWidget.cpp`: `CancelLatentActions`.

위 동작은 소스 읽기로만 확인했다. 한 스튜디오 프로젝트의 읽기 전용 리뷰에 적용했고, 거기서 공유 핸들 취소와 0 분기가 없는 대기 지연 래퍼를 설명했다. 프로젝트의 발견 사항은 그 프로젝트에 남긴다.

지연 적용 경쟁의 런타임 확인, 2026-12-08, UE 5.8 에디터, 한 스튜디오 프로젝트의 스탠드얼론 PIE 자동화(세부는 그 프로젝트에 남김): 한 액터가 자신을 보이도록 `SetTimerForNextTick`을 예약하고 핸들을 버렸으며, 되돌리는 경로는 타이머를 지우지 않고 액터를 숨겼다. 같은 프레임의 타이머 tick 전에 적용하고 되돌리자 그 월드 tick 끝에서 액터가 데이터가 지워진 채 보였다(`FWorldDelegates::OnWorldPostActorTick`으로 관찰). 저장한 핸들을 되돌리는 경로에서 지우자 테스트가 통과했고, 그 지우기만 빼자 다시 실패했다. UI tick 안의 매 프레임 보정이 렌더 전에 액터를 다시 숨기고 있었다.
