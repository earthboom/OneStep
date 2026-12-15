# 기존 호출 동작을 유지하며 공통 서비스 교체하기

K-CODE-REFACTOR-BRANCH-BY-ABSTRACTION | 공통 기능의 점진적 교체와 UE 5.9 테스트 예시. | 2026-12-15 | 검토 방법 | 사용 중

## 적용 방법

의존 대상을 교체하기 전에 밖에서 보이는 동작을 기록한다. 호출부를 묶음별로 전환하고 같은 결과를 두 곳에서 쓰지 않도록 한다.

Branch by Abstraction은 교체 기간에 두 구현이 공존할 수 있도록 공통 계약을 둔다. 특성 테스트는 현재 호출 결과를 기록하고 계약 테스트는 교체 후에도 보장할 동작을 정한다. 한 사용처에서 먼저 결과와 시점을 비교한다. 나머지를 옮긴 뒤 이전 등록을 제거하고 임시 계층이 계속 필요한지 판단한다.

## 적용 조건과 예외

기존 버그를 요구사항으로 고정하지 않는다. 되돌릴 수 없는 결과는 순수 판정만 비교하거나 격리된 환경에서 확인한다. 실제 저장을 두 번 하면 비교 대상부터 달라진다.

## 확인 방법

성공, 변화 없음, 거절, 시간 초과, 재시도, 종료와 재시작을 비교한다. 저장, 구독, 콜백 횟수를 센다. 기존 구현을 없애기 전에 되돌려도 결과가 중복되지 않는지 본다. 이전 구현을 제외한 빌드도 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Martin Fowler - Branch by Abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)
- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)

관련 자료는 [K-CODE-API-CONTRACTS](K-CODE-API-CONTRACTS.kr.md), [K-CODE-CHANGE-TESTS](K-CODE-CHANGE-TESTS.kr.md).
