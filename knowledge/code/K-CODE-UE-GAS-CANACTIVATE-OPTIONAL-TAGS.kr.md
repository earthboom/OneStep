# CanActivateAbility override 는 null OptionalRelevantTags 를 처리해야 하는가, override 는 어떻게 점검하는가

- ID: K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS
- 종류: reference
- 상태: active, 확인일 2026-12-02
- 범위: Unreal Engine gameplay ability 의 CanActivateAbility override 와 같은 선택적 출력을 받는 hook(CheckCost, CheckCooldown, DoesAbilitySatisfyTagRequirements)의 override. Unreal Engine 5.8 소스로만 확인했다.
- 맥락: Unreal Engine 5.8, C++20
- 관계: K-CODE-REFACTOR-CANDIDATE-SURVEY 에서 이어짐
- 요약: Unreal GAS 에서 `UGameplayAbility::CanActivateAbility`의 실패 태그 출력은 선택 인자이고 엔진 호출처 가운데 null 을 넘기는 곳이 있다. 그래서 모든 override 는 태그를 더하거나 읽기 전에 포인터를 검사한다. override 점검은 같은 함수 안의 명시적인 null 비교로 판정한다. 포인터를 부모 호출에 넘기는 것은 검사가 아니다.

## 지침

`UGameplayAbility::CanActivateAbility(Handle, ActorInfo, SourceTags = nullptr, TargetTags = nullptr, OptionalRelevantTags = nullptr)`는 능력을 지금 시작할 수 있는지 답한다. 마지막 인자는 선택적 출력이다. 거절 이유를 보여 주려는 호출처는 태그 컨테이너를 넘기고, 능력은 거절을 설명하는 태그(막는 태그, 빠진 필수 태그, 프로젝트의 사유 태그)를 그 컨테이너에 더한다. 예 아니오만 필요한 호출처는 아무것도 넘기지 않아도 되고, 그때 이 인자는 null 이다.

Unreal Engine 5.8 에는 두 종류의 호출처가 다 있다. 기동 경로(`UAbilitySystemComponent::InternalTryActivateAbility`), 원격 기동 경로, 디버그 표시는 지역 컨테이너를 넘긴다. `UAbilitySystemComponent::HasActivatableTriggeredAbility`는 핸들과 actor info 만 넘겨 부르므로 컨테이너가 null 이다. 그래서 프로젝트의 모든 호출처가 우연히 컨테이너를 넘기던 때 쓴 override 는, 입력 사전 검사, AI decorator, 그 엔진 함수 같은 예 아니오 호출처가 생기는 순간 깨진다.

모든 override 에서 포인터에 쓰기(`AddTag`, `AppendTags`) 전과 부모 호출이 채운 태그를 읽기(`HasAny`, `HasAnyExact`) 전에 포인터를 검사한다. 컨테이너가 있을 때만 태그를 더하는 작은 헬퍼를 두면 쓰기 검사가 한 곳에 모인다. 읽기는 따로 검사해야 한다. 같은 선택적 출력을 받는 다른 hook(`CheckCost`, `CheckCooldown`, `DoesAbilitySatisfyTagRequirements`)과 이 인자를 그대로 넘기는 프로젝트 헬퍼에도 같은 규칙이 적용된다.

## 적용 범위와 예외

- 규칙은 상속 사슬 전체에 적용된다. 검사가 있는 override 도 검사 없이 역참조하는 부모 override 를 부르면 크래시가 난다.
- 호출처가 지역 컨테이너를 넘기면 크래시를 피할 수 있지만 그 호출처 하나만 지킨다. 엔진 선언이 이 인자를 선택 인자로 정했으므로 null 을 받아들여야 하는 곳은 override 다.
- null 을 넘기는 호출처가 검사 없는 override 에 실제로 닿는지는 호출처 자신의 거르기와 역참조 전에 도는 부모 검사에 달려 있다. 도달 여부는 따로 확인한다. 지금 닿지 않는 경로라는 것이 역참조를 검사 없이 둘 이유는 아니다.
- Unreal Engine 5.8 소스를 읽어 확인했다. 다른 엔진 버전은 확인하지 않았다.

## 점검

- 모든 override 와 이 인자를 받는 모든 함수를 나열하고 역참조마다 분류한다. 같은 함수 안에서 명시적인 null 비교(`!= nullptr`, `== nullptr`일 때 일찍 반환, `if (Ptr)`, `&& Ptr`)가 앞에 있을 때만 검사된 것으로 센다. 포인터를 인자로 넘기는 것은 검사가 아니다. `Ptr)`를 검사로 받아들이는 텍스트 패턴은 모든 `Super::CanActivateAbility(..., OptionalRelevantTags)` 줄을 잘못 분류한다.
- 부모가 채운 태그를 읽는 곳은 쓰는 곳과 따로 분류한다. 쓰기 헬퍼는 읽기를 다루지 않는다.
- 모든 호출처를 나열하고 null 을 넘기는 곳을 표시한다. 엔진 함수, AI decorator, 테스트도 포함한다. 검색어를 목록 옆에 적고, 여러 줄로 나뉜 호출도 찾는다. 한 줄 검색은 그것을 놓친다.
- 고친 뒤에는 컨테이너를 넘기는 호출처에서 사유 태그가 계속 동작하게 지킨다. 컨테이너를 넘기는 정상 기동 경로로 거절을 일으키고, 실패 콜백(`UAbilitySystemComponent::AbilityFailedCallbacks`)에 사유 태그가 실리는지 단언한다. 헬퍼가 잠시 태그를 버리게 바꿔서 테스트가 실패하는 것을 보여 이 점검의 판별력을 확인한다. 네트워크 지연 0 과 지연을 더한 조건에서 돌린다.
- null 을 넘기는 쪽(거절하는 상태에서 null 을 넘기는 호출처로 override 를 부르고 false 를 반환하는지 단언)은 고치기 전에는 크래시다. 프로세스가 죽는 실패 양상을 수동으로 남기는 프로젝트 규칙이 있으면, 그것은 수동 체크리스트에 두고 그 직전 상태를 대신 자동화한다. 예를 들어 그 입력을 일으키는 행동 동안 호출처의 전제(입력 사전 검사가 돌 때마다 상태 태그가 있는가)가 지켜지는지 본다.

## 근거

- Unreal Engine 5.8 `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Public/Abilities/GameplayAbility.h` 263줄: `OptionalRelevantTags = nullptr`인 선언. 2026-12-02 에 읽었다.
- 같은 플러그인 `Private/AbilitySystemComponent_Abilities.cpp`: 1817줄(`InternalTryActivateAbility`가 `&InternalTryActivateAbilityFailureTags`를 넘긴다), 1665줄(원격 기동이 `&FailureTags`를 넘긴다), 2473-2491줄(`HasActivatableTriggeredAbility`가 `CanActivateAbility(Spec.Handle, ActorInfo)`로 부른다). `Private/AbilitySystemComponent.cpp` 3019줄(디버그 표시가 `&FailureTags`를 넘긴다). 2026-12-02 에 읽었다.
- 작업 점검 2026-12-02(한 게임 프로젝트의 읽기 전용 점검, 프로젝트 세부는 그 프로젝트에 둔다): ability override 에 이 인자의 역참조가 46줄 있었다. 처음 쓴 텍스트 패턴은 부모 호출에 넘긴 포인터를 검사로 받아들여 37줄을 검사된 것으로 셌다. 함수 범위로 직접 분류하니 검사된 줄이 31, 검사 없는 줄이 11개 override 에 15였고, 검사 없는 줄 가운데 둘은 부모가 채운 태그를 읽는 줄이었다. 사흘 전 같은 트리로 만든 후보 조사는 검사가 있는 override 하나를 검사 없는 것으로 적었고 검사 없는 override 넷을 놓쳤다. null 을 넘기는 새 입력 호출처는 부르기 전에 asset tag 로 능력 한 범주를 걸러 내서, 닿을 수 있는 override 가 달라졌다. 코드를 바꾸거나 실행하지 않았고, 실행 중 도달 여부는 확인하지 않았다.
- 구현 점검 2026-12-02, 같은 프로젝트, Unreal Engine 5.8, 패킷 지연 0 ms 와 150 ms 의 네트워크 PIE 자동화: 프로젝트 ability 기반 클래스의 protected static 헬퍼가 검사 없던 쓰기 13곳을 대신했고, 읽기 2곳에는 인라인 null 검사를 넣었다. 새 시나리오는 정상 입력 경로로 장전이 가득 찬 상태의 재장전을 거절시키고 실패 콜백의 사유 태그를 단언했다. 두 지연 모두 통과했고, 헬퍼가 모든 태그를 버리게 잠시 바꾸자 두 지연 모두 실패했다(거절은 일어났고 태그 컨테이너가 비어 있었다). 원거리 공격 동안 프레임마다 확인한 임시 탐침에서는 입력 사전 검사 자신의 비활성 태그가 있을 때마다 소유 클라이언트가 늘 행동 상태 태그도 갖고 있었다(0 ms 와 150 ms 에서 24, 29 프레임). 그래서 그 시나리오는 null 경로에 닿지 않았고, 다른 행동은 확인하지 않았다. null 경로 자체는 수동 체크리스트로 남겼다.
