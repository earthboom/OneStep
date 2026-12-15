# Ability 비용 확정과 취소, Prediction 점검하기

K-CODE-UE-GAS-ACTIVATION-EXIT | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

시작 조건, 비용 확정, 종료를 구분한다. Prediction이 성공해 보여도 취소와 서버 거절을 확인한다.

CanActivateAbility는 시작 조건을 검사한다. CommitAbility가 성공하면 설정한 비용과 Cooldown을 적용한다. 확정 지점을 정하고 실패하면 성공 알림을 내보내지 않는다. UAbilityTask는 비동기 작업을 맡고 Ability와 함께 종료된다. 정상 종료에는 EndAbility를 쓴다. CancelAbility는 거절될 수 있다. 정상 종료와 취소 때 외부 타이머, 구독, 임시 연출을 모두 정리한다.

## 적용 조건과 예외

Local Predicted는 서버가 결정하기 전에 로컬에서 시작한다. 되돌릴 수 있는 효과를 적는다. 취소 요청만으로 환불을 가정하거나 종료 함수를 다시 부르지 않는다.

## 확인 방법

시작 거절, 비용 확정 실패, 확정 전후 취소, 정상 완료, 서버 보정을 비교한다. 비용 변화, Cooldown, 남은 작업과 재활성화를 각각 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Using Gameplay Abilities - lifecycle and execution policies](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine)
- [Epic Ability Tasks - completion and termination](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine)

관련 자료는 [K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS](K-CODE-UE-GAS-CANACTIVATE-OPTIONAL-TAGS.kr.md).
