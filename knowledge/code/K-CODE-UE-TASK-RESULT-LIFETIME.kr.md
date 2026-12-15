# World 종료 중 비동기 작업 결과 처리하기

K-CODE-UE-TASK-RESULT-LIFETIME | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

실행 순서, 객체 수명, 데이터 동기화를 구분한다. 아직 유효한 요청의 결과만 반영한다.

UE::Tasks의 Launch는 작업을 예약하고 prerequisites는 선행 작업의 완료 조건을 정한다. 게임 상태를 관리하는 스레드에서 필요한 값을 복사한다. 작업은 그 값만 계산하고 결과를 원래 스레드로 보낸 뒤 요청 세대를 다시 검사한다. 종료 때 새 요청을 막고 이전 결과를 무효화한다. 작업이 쓰는 자원은 작업 완료 후 해제한다.

## 적용 조건과 예외

참조를 유지해도 동시 쓰기가 안전해지지는 않는다. 취소 표시와 실제 작업 완료를 구분한다. 완료 처리에 필요한 스레드에서 그 작업의 종료를 기다리면 진행이 막힐 수 있다.

## 확인 방법

값을 복사한 직후 멈추고 World를 바꾼 뒤 작업을 재개한다. 이전 결과가 반영되지 않고 정리는 한 번만 되며 새 요청이 성공해야 한다. 시작 전과 계산 직후 취소도 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Tasks System - launching and prerequisites](https://dev.epicgames.com/documentation/en-us/unreal-engine/tasks-systems-in-unreal-engine)
- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)
- [C++ draft intro.races - synchronization](https://eel.is/c++draft/intro.races)
- [C++ Core Guidelines - CP.2](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)

관련 자료는 [K-CODE-CONCURRENCY-LIFETIMES](K-CODE-CONCURRENCY-LIFETIMES.kr.md).
