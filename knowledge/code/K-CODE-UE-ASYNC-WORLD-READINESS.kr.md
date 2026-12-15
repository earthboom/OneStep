# 맵 이동과 재사용 뒤에 도착한 콜백 가려내기

K-CODE-UE-ASYNC-WORLD-READINESS | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

준비 완료를 알리기 전에 객체의 유효성과 현재 요청 ID를 따로 확인한다.

UPROPERTY로 추적하는 TObjectPtr는 UObject를 유지할 수 있다. TWeakObjectPtr는 수명을 늘리지 않는다. 둘 다 지금 몇 번째 사용인지는 알려 주지 않는다. 약한 참조와 세대 번호를 기록한 뒤 상태를 관리하는 스레드에서 대상, 세대 번호, World를 확인한다. EndPlay에서는 먼저 번호를 무효화하고 구독을 해제한다. 구독 직후 같은 실행 흐름에서 현재 값도 검사해 BeginPlay 전에 도착한 정보도 반영한다.

## 적용 조건과 예외

EndPlay 이후에도 객체가 남고 스트리밍으로 같은 인스턴스가 돌아올 수 있다. 번호가 초기화될 수 있으면 세션 ID도 비교한다.

## 확인 방법

A를 요청한 객체를 B에 재사용한다. B와 A 순으로 완료하면 B만 한 번 반영돼야 한다. 두 준비 조건의 순서를 바꾸고 중복 알림과 실패 뒤 재시도도 검사한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)
- [Epic Actor Lifecycle - EndPlay](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-actor-lifecycle)
- [Epic Travelling in Multiplayer - seamless travel](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine)

관련 자료는 [K-CODE-UE-LOADMAP-TEARDOWN-ORDER](K-CODE-UE-LOADMAP-TEARDOWN-ORDER.kr.md), [K-CODE-CONCURRENCY-LIFETIMES](K-CODE-CONCURRENCY-LIFETIMES.kr.md).
