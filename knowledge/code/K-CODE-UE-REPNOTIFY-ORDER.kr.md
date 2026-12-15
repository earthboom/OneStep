# RepNotify와 RPC 순서가 바뀌어도 현재 상태 복원하기

K-CODE-UE-REPNOTIFY-ORDER | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

늦게 접속해도 필요한 현재 값을 Replication한다. 중간 전환까지 필요하면 처리한 버전과 이력을 따로 관리한다.

ReplicatedUsing으로 RepNotify 함수를 지정한다. 서로 다른 속성의 OnRep 순서는 정해져 있지 않다. 한 Actor의 Reliable RPC 순서도 다른 Actor에까지 적용되지 않는다. 함께 맞아야 하는 값은 가능하면 하나의 구조체로 묶는다. 값이 도착할 때마다 필요한 조건을 다시 확인한다. 일관된 값만 마지막 적용 성공 기록과 비교하며 같은 값이 반복되면 세션이나 순번도 비교한다.

## 적용 조건과 예외

현재 값만으로 모든 중간 사건을 복원할 수 없다. 재생이 필요하면 이력 보관량, 처리 위치, 누락 복구 방식을 정한다. 과거 연출은 재생할 이유가 있을 때만 보여 준다.

## 확인 방법

A와 B의 순서를 바꾸고 중복 알림을 넣는다. 세 번 갱신한 뒤 접속하고 새 세션에서 이전 값을 다시 쓴다. 최종값, 알림 횟수, 준비 전 표시 여부를 따로 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Replicated Object Execution Order - RepNotify and RPCs](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicated-object-execution-order-in-unreal-engine)
- [Epic Replicate Actor Properties - ReplicatedUsing](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine)
- [Epic Network Emulation - packet settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine)

관련 자료는 [K-CODE-DATA-INVARIANTS](K-CODE-DATA-INVARIANTS.kr.md).
