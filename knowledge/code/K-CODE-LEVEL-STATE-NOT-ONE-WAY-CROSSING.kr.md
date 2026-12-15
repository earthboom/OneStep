---
id: K-CODE-LEVEL-STATE-NOT-ONE-WAY-CROSSING
title: 복제본에서 경계값에 따라 바뀌는 연출은 매 프레임 갱신이 본 한 방향 넘김이 아니라 상태 값으로 정한다
summary: 복제된 값이 경계를 건너뛸 수 있으면(늦은 상태나 보정 상태가 도착), 매 프레임 갱신이 값이 위로 넘는 것을 볼 때만 바꾸는 연출은 값이 다시 아래로 뛰거나 활성화 때 판단한 뒤에 틀린 채 남는다. 값의 소유자에 캐시한 불 상태 하나를 두고, 매 프레임 갱신과 복제 적용 경로 둘 다에서 다시 계산하며, 바뀔 때마다 양쪽 방향 모두 알린다.
kind: lesson
scope: 클라이언트 복제본이 복제된 상태에서 값(진행도, 충전량, 채움)을 계산하고 클라이언트 쪽 연출(애니메이션, 소리, UI)이 그 값이 경계를 넘었는지에 따라 바뀌는 네트워크 게임. Unreal Engine 5에서 확인했고, 원리는 엔진과 무관하다
keywords: [edge-triggered, level-triggered, threshold crossing, late replication, replica, RepNotify, ReplicatedUsing, OnRep, state apply, per-frame update, Tick, montage switch, UAbilitySystemComponent::OnRep_ReplicatedAnimMontage, IsLocallyControlled, autonomous proxy, presentation state, 경계 넘김, 상태 값, 늦은 복제]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 소스)
---

## Guidance

넘김 감지(`Tick` 안의 `if (!Was && Now) Switch();`)는 "내가 시뮬레이션한 한 프레임 안에서 값이 위로 넘었나"에만 답한다. 복제본에서는 시뮬레이션한 프레임 없이도 값이 바뀔 수 있다. 복제된 일정이 늦게 도착하거나, 보정이 값을 되돌리거나, 상태가 도착한 바로 그 프레임에 능력이 활성화될 수 있다. 그러면 한 방향 감지기는 다음 넘김까지 연출을 어긋난 채 두고, 그 넘김은 영영 오지 않을 수도 있다.

대신 상태 값을 쓴다.

1. 값을 가진 액터가 캐시한 불 하나(예: `bAtFull`)와 경계를 정의하는 판정 함수 하나를 둔다. 그 액터의 모든 경계 판정은 이 판정 함수를 불러, 경계의 정의를 한 곳에 둔다.
2. 갱신 함수는 지금 값에서 불을 다시 계산하고, 캐시한 값과 다를 때만 "바뀜" 이벤트를 알린다. 방향은 가리지 않는다.
3. 갱신 함수를 매 프레임 갱신과 복제 적용 경로(RepNotify 처리 함수, Unreal의 `ReplicatedUsing=`, 또는 받은 스냅숏을 적용하는 곳)에서 부른다. 일반적인 "상태 적용됨" 알림보다 먼저 부른다. 그래야 연출을 조정하는 리스너(예: 재생 속도)가 이미 바뀐 연출에 작용한다.
4. 공개 getter는 새로 계산하지 않고 캐시한 불을 돌려준다. 그러면 활성화 때 판단하는 소비자와 바뀜 이벤트가 같은 값을 보므로, getter는 "넘었다"고 하는데 이벤트는 아직 안 온 틈이 생기지 않는다.
5. 소비자는 자기가 맡은 연출만 바꾼다. 다른 것(피격 반응, 기절)이 재생 중이면 덮어쓰지 않고 바뀜을 무시한다.

Unreal Gameplay Abilities에서는 특히 소유 클라이언트에 중요하다. `UAbilitySystemComponent::OnRep_ReplicatedAnimMontage`는 `!AbilityActorInfo->IsLocallyControlled()`일 때만 복제된 몽타주를 적용한다. 그래서 소유 클라이언트는 자기 상태로 자기 몽타주를 바꿔야 하고, 다른 클라이언트는 서버의 몽타주를 따른다.

## Applicability and exceptions

- Unreal 5.8 프로젝트 하나에서 확인했다. 복제된 진행도가 끝에 닿으면 반복 애니메이션이 바뀌어야 하는 잡기 상호작용이다. 원리(넘김 감지기가 놓치는 건너뜀)는 일반적이지만, 다른 엔진과 다른 값 종류는 시험하지 않았다.
- 넘는 순간 한 번만 나야 하는 일회성 효과(효과음, 다른 액터로 가는 연결 메시지)는 상태가 아니라 이벤트다. 그런 것은 서버 쪽 넘김 감지를 유지한다. 두 판정은 판정 함수는 함께 쓸 수 있지만 계기는 함께 쓰지 않는다.
- 클라이언트에 복제 상태 적용 지점이 없으면(값을 시간만으로 계산), 바뀜 이벤트가 양쪽으로 나가는 한 매 프레임 갱신만으로 충분하다.
- 끝 상태에서 돌아갈 때 연출이 처음부터 다시 시작될 수 있다(시작 구간, 시작음). 반복 구간부터 시작할지 정한다. 구간 이름을 데이터에서 받으면 코드에 고정하지 않아도 된다.

## Checks

- 경계로 판단하는 곳(활성화, 매 프레임 갱신, 복제 적용, 서버 경계 이벤트)을 모두 적는다. 모두 같은 판정 함수를 써야 하고, 클라이언트 쪽 판단은 모두 캐시한 상태를 읽어야 한다.
- 바뀜 이벤트의 소비자마다 양쪽 방향에서 무엇을 하는지, 관계없는 연출이 재생 중일 때 무엇을 하는지 적는다.
- 자동 네트워크 테스트에서 클라이언트 복제본이 실제 RepNotify 경로로 경계를 양쪽으로 넘는 상태를 받게 하고, 그때마다 연출이 따라가는지 단언한 뒤, 서버 상태를 다시 적용해 이후 단계가 갈라진 복제본에서 돌지 않게 한다.
- 아래 방향 알림을 한 번 막아 테스트가 실패하는지 확인하고, 다시 되돌린다.

## Evidence

- 엔진 소스, Unreal Engine 5.8 (release/5.8.0p5): `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Private/AbilitySystemComponent_Abilities.cpp`의 `UAbilitySystemComponent::OnRep_ReplicatedAnimMontage`(3279행). 몽타주 적용은 3303행 `if (!AbilityActorInfo->IsLocallyControlled())` 안에 있다. `Engine/Source/Runtime/CoreUObject/Public/UObject/ObjectMacros.h` 1130행은 `ReplicatedUsing=FunctionName`을 프로퍼티가 복제될 때 알리는 지정자로 설명한다.
- 로컬 통제 시연, 2026-12-14, 프로젝트 자동화 테스트 하나(프로젝트 세부는 원래 프로젝트에 둔다): 코드 리뷰어가 늦게 온 복제 일정이 끝을 넘나들면 소유 클라이언트의 애니메이션이 틀린 채 남는 것을 찾았다. 위의 상태 값 방식으로 바꾼 뒤, 네트워크 테스트가 소유 클라이언트 복제본에 끝 아래 일정과 끝 일정을 차례로 넣고 서버 일정으로 되돌렸다. 아래 방향 알림을 막으면 넣은 단계가 실패했고(미는 애니메이션을 "재생하지 않음"), 고친 상태에서는 관련 테스트 49개가 한 환경에서 모두 통과했다.
- 시험하지 않은 것: 활성화와 같은 프레임의 건너뜀(프레임 안의 순서), 다른 엔진, 애니메이션이 아닌 연출.
