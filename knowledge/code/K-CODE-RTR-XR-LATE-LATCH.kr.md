# XR 레이트 래칭 포즈 · XR 컴포지터 펜스

How can an XR renderer use newer pose data without stalling the GPU?

지원되는 소비 지점에 최대한 가깝게 자세를 갱신하고 합성기의 마감 시간에 맞춰 제출 속도를 조절한다.

《Real-Time Rendering》 4판 21장 · 가상 현실과 증강 현실

검색어 · late latching XR pose, XR compositor fence, adaptive queue ahead VR, running start frame pacing, XR 레이트 래칭 포즈, XR 컴포지터 펜스, VR 적응형 사전 제출, 런닝 스타트 프레임 주기

- [원리와 적용 방법](K-CODE-RTR-XR-LATE-LATCH.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-XR-LATE-LATCH.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-XR-LATE-LATCH.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-XR-LATE-LATCH.md#evidence)

원문 위치 · §21.4.2 · pp. 938–939 · Fig. 21.13

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
