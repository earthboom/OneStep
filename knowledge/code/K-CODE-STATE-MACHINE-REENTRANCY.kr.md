# 상태 전환 재진입과 이전 타이머 처리

K-CODE-STATE-MACHINE-REENTRANCY | 이벤트 기반 상태 머신. SCXML과 UE 5.9 Delegate 예시. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

전환 순서를 정하고 진입마다 ID를 붙여 중복 알림과 같은 상태로 다시 들어온 경우를 구별한다.

Run-to-completion은 외부 이벤트 하나와 그에 따른 내부 전환을 마친 뒤 다음 외부 이벤트를 처리한다. 단계와 회차를 검사한 뒤 새 상태를 확정하고 알린다. 알림 중 들어온 외부 요청은 대기시킨다. 지연 콜백에 회차를 기록하고 시간 초과와 성공이 겹칠 때의 우선순위를 정한다.

## 적용 조건과 예외

SCXML 의미를 응용한 설계안이다. 조건 없는 내부 전환이 순환하면 다음 요청을 받지 못한다.

## 확인 방법

A, B, A 순으로 진입한 뒤 첫 A의 타이머를 실행해도 상태가 유지돼야 한다. B 알림 도중 C를 요청해도 모든 구독자가 먼저 확정된 B를 봐야 한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [W3C SCXML - interpretation algorithm and macrosteps](https://www.w3.org/TR/scxml/)
- [Epic Multicast Delegates - binding and broadcasting](https://dev.epicgames.com/documentation/en-us/unreal-engine/multicast-delegates-in-unreal-engine)

관련 자료는 [K-CODE-DATA-INVARIANTS](K-CODE-DATA-INVARIANTS.kr.md).
