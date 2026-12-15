# 리스폰과 Possession 변경에 맞춰 ASC 수명 정하기

K-CODE-UE-GAS-OWNER-AVATAR | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

몸이 바뀌어도 남길 상태를 기준으로 Ability System Component를 둘 곳을 정한다. 몸이 바뀌면 ActorInfo를 갱신한다.

UAbilitySystemComponent::InitAbilityActorInfo는 논리적 OwnerActor와 실제 동작하는 AvatarActor를 연결한다. 둘 다 같은 Pawn일 수 있다. PlayerState에 둔 ASC는 Pawn 교체 후에도 남을 수 있다. 부여한 Ability, Attribute, Effect, 입력 구독마다 유지 여부를 정한다. 실행 역할별로 두 객체를 확인한 뒤 이전 구독을 끊고 새 쌍을 초기화해 한 번만 준비를 알린다.

## 적용 조건과 예외

ASC가 유지돼도 어떤 Effect를 남길지는 따로 정한다. 같은 Avatar라도 Controller가 달라지면 입력을 다시 연결해야 할 수 있다. 적용할 프로젝트의 초기화 지점을 확인한다.

## 확인 방법

A를 조종하다 B로 교체한 뒤 A의 콜백을 늦게 보낸다. 서버와 클라이언트에서 현재 쌍, 입력 한 번당 반응 횟수, 부여 수, 유지한 Effect를 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic UAbilitySystemComponent - InitAbilityActorInfo](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UAbilitySystemComponent/InitAbilityActorInfo)
- [Epic Ability System Component - Player State and Pawn](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine)

관련 자료는 [K-CODE-UE-FRAMEWORK-STATE-SCOPE](K-CODE-UE-FRAMEWORK-STATE-SCOPE.kr.md).
