# Delegate 등록과 해제 시점 정하기

K-CODE-UE-DELEGATE-REUSE | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

독립적인 구독자에게 알릴 때 멀티캐스트를 쓴다. 양쪽 객체가 살아 있어도 연결 관계가 끝나면 구독을 해제한다.

Broadcast의 구독자 실행 순서는 정해져 있지 않다. 변경을 확정한 뒤 알린다. AddUObject는 대상 UObject를 약하게 참조한다. AddWeakLambda는 연결한 객체의 유효성을 검사하므로 추가 캡처도 따로 확인한다. 구독 ID와 발송 객체를 함께 보관한다. 연결을 바꿀 때 기존 구독을 해제하고 새 구독을 등록한 뒤 현재 값을 표시한다.

## 적용 조건과 예외

RemoveAll은 그 객체에 연결된 구독만 찾는다. 연결되지 않은 람다는 남고 같은 객체의 다른 구독은 지워질 수 있다. 반환값이나 순서가 필요하면 직접 호출한다.

## 확인 방법

A를 두 번 표시하고 B로 바꾼다. 양쪽을 갱신한 뒤 닫았다 다시 연다. 현재 알림은 한 번, 이전 알림은 0번이어야 한다. 화면이 없어도 게임 결과가 같은지 본다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Multicast Delegates - binding and broadcasting](https://dev.epicgames.com/documentation/en-us/unreal-engine/multicast-delegates-in-unreal-engine)
- [Epic Actor Lifecycle - EndPlay](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-actor-lifecycle)

관련 자료는 [K-CODE-UE-UMG-BINDING-FRAME-COST](K-CODE-UE-UMG-BINDING-FRAME-COST.kr.md).
