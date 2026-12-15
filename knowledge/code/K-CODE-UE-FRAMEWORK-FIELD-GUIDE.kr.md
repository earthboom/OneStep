# 언리얼 게임 프레임워크 설계와 개선 길잡이

K-CODE-UE-FRAMEWORK-FIELD-GUIDE | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 검토 방법 | 사용 중

## 적용 방법

입력부터 정리까지 기능 하나를 추적한다. 아래 주제별 링크를 따라 수명, Authority, 실패 처리와 비용을 함께 검토한다.

거절과 갱신이 가능한 이동 속도 보너스를 예제로 삼는다. Pawn 교체 때 어떤 조건에서 유지할지 정한다. 객체 수명, 요청과 알림 순서, 컴파일 의존성을 각각 그린다. 값마다 변경을 맡는 곳, 읽는 곳, 항상 지킬 조건, 초기화 계기를 적는다. 비동기 작업을 넘기는 지점과 취소 가능한 시점도 표시한다.

### 설계와 C++

- [공통 생명주기 처리를 유지하며 기능별 규칙 확장하기](K-CODE-CPP-LIFECYCLE-EXTENSION.kr.md)
- [vector 확장과 삭제 뒤에 같은 대상 찾기](K-CODE-CPP-VECTOR-BORROW-INVALIDATION.kr.md)
- [공개 헤더를 기준으로 UE 모듈 의존성 나누기](K-CODE-UE-MODULE-DEPENDENCY-VISIBILITY.kr.md)
- [기존 호출 동작을 유지하며 공통 서비스 교체하기](K-CODE-REFACTOR-BRANCH-BY-ABSTRACTION.kr.md)

함께 볼 자료는 [API-CONTRACTS](K-CODE-API-CONTRACTS.kr.md), [DEPENDENCY-DIRECTION](K-CODE-DEPENDENCY-DIRECTION.kr.md), [CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.kr.md).

### World와 수명

- [게임 상태를 담당할 클래스 고르기](K-CODE-UE-FRAMEWORK-STATE-SCOPE.kr.md)
- [기존 인스턴스에 새 기본값이 반영되지 않는 이유 찾기](K-CODE-UE-CDO-DEFAULT-PROPAGATION.kr.md)
- [맵 이동과 재사용 뒤에 도착한 콜백 가려내기](K-CODE-UE-ASYNC-WORLD-READINESS.kr.md)
- [상태 전환 재진입과 이전 타이머 처리](K-CODE-STATE-MACHINE-REENTRANCY.kr.md)
- [Delegate 등록과 해제 시점 정하기](K-CODE-UE-DELEGATE-REUSE.kr.md)
- [World 종료 중 비동기 작업 결과 처리하기](K-CODE-UE-TASK-RESULT-LIFETIME.kr.md)

함께 볼 자료는 [UE-LOADMAP-TEARDOWN-ORDER](K-CODE-UE-LOADMAP-TEARDOWN-ORDER.kr.md), [UE-TIMER-MANAGER](K-CODE-UE-TIMER-MANAGER.kr.md), [RESOURCE-OWNERSHIP](K-CODE-RESOURCE-OWNERSHIP.kr.md).

### 네트워크와 서비스

- [RPC 도착 경로와 게임 규칙 판정 구분하기](K-CODE-UE-RPC-OWNING-CONNECTION.kr.md)
- [RepNotify와 RPC 순서가 바뀌어도 현재 상태 복원하기](K-CODE-UE-REPNOTIFY-ORDER.kr.md)
- [시간 초과 뒤 중복 처리 없이 다시 요청하기](K-CODE-SERVICE-RETRY-INTENT.kr.md)

함께 볼 자료는 [MATCH-RESULT-SETTLEMENT](K-CODE-MATCH-RESULT-SETTLEMENT.kr.md).

### Gameplay와 데이터

- [리스폰과 Possession 변경에 맞춰 ASC 수명 정하기](K-CODE-UE-GAS-OWNER-AVATAR.kr.md)
- [Ability 비용 확정과 취소, Prediction 점검하기](K-CODE-UE-GAS-ACTIVATION-EXIT.kr.md)
- [GameplayEffect 중첩과 갱신, 만료 규칙 정하기](K-CODE-UE-GAS-EFFECT-STACKS.kr.md)
- [필요한 Asset Bundle만 요청하고 이전 결과 걸러내기](K-CODE-UE-ASSET-BUNDLE-REQUEST.kr.md)

함께 볼 자료는 [UE-TAGQUERY-EMPTY-MATCH](K-CODE-UE-TAGQUERY-EMPTY-MATCH.kr.md), [UE-GAS-CUE-EXECUTE-VS-ADD](K-CODE-UE-GAS-CUE-EXECUTE-VS-ADD.kr.md), [UE-ASSET-IMPORT-RESIDENCY](K-CODE-UE-ASSET-IMPORT-RESIDENCY.kr.md).

### 성능과 회귀 검증

- [Tick 선행 조건과 이벤트 갱신 비교하기](K-CODE-UE-TICK-ORDER-MEASUREMENT.kr.md)
- [ECS 도입 전에 구조 변경 비용 측정하기](K-CODE-ECS-STRUCTURAL-CHANGE-BUDGET.kr.md)
- [네트워크 회귀 테스트에서 확인할 조건 고르기](K-CODE-UE-NETWORK-REGRESSION-MATRIX.kr.md)

함께 볼 자료는 [PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.kr.md), [UE-PIE-VERIFICATION](K-CODE-UE-PIE-VERIFICATION.kr.md), [CHANGE-TESTS](K-CODE-CHANGE-TESTS.kr.md).

## 적용 조건과 예외

질문에 답할 수 있는 가장 작은 사례를 택한다. 단독 실행으로 계산을 확인할 수 있지만 소유 연결, Replication, 되돌리기는 따로 관찰한다. 제품에 맞는 주제만 선택한다.

## 확인 방법

두 번째 보너스 정책을 추가하고 UI를 뺀다. 승인, 거절, 중복 전달, 맵 이동 후 지연 콜백, 늦은 접속을 재현한다. 서버 값, 화면, 정리 횟수, 바뀐 파일, 프레임 비용을 비교한다. 차이의 원인을 확인한 뒤 변경 범위를 넓힌다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Gameplay Framework - core classes](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine)
- [Epic Using Gameplay Abilities - lifecycle and execution policies](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine)
- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)
- [Martin Fowler - Branch by Abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)

관련 자료는 [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.kr.md), [K-CODE-PRINCIPLE-REUSE](K-CODE-PRINCIPLE-REUSE.kr.md).
