# GameplayEffect 중첩과 갱신, 만료 규칙 정하기

K-CODE-UE-GAS-EFFECT-STACKS | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

Effect 정의와 실행용 Spec을 구분한다. 재적용할 때 효과량, 중첩 수, 남은 시간이 어떻게 달라지는지 정한다.

GameplayEffect는 규칙을, GameplayEffectSpec은 실행할 때의 적용 데이터를 담는다. Instant는 즉시 적용하고 Has Duration은 정한 시간 동안 유지한다. Infinite에는 제거 조건이 필요하다. 재적용 시 출처를 묶는 기준, 한도에서 거절하거나 교체하는 규칙, 시간 갱신, 함께 만료할 대상을 적는다. 연출은 적용 결과에 맞춘다.

## 적용 조건과 예외

각각 만료하는 방식과 공통 시간을 갱신하는 방식은 재적용 직후 총량이 같아 보일 수 있다. GameplayCue 횟수만으로는 구분하기 어렵다.

## 확인 방법

10초 효과를 0초와 6초에 적용하고 9초, 11초, 17초에 관찰한다. 출처가 다를 때, 한도에 도달했을 때, 직접 제거했을 때도 활성 항목과 효과량, 남은 시간을 비교한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Gameplay Effects - specs, duration and stacking](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-effects-for-the-gameplay-ability-system-in-unreal-engine)
- [Epic Ability System Component - Player State and Pawn](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine)

관련 자료는 [K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD](K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD.kr.md).
