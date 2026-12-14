# 경쟁 상태 · 원자 연산

Does a shared shader write need atomicity or a specific order?

원자적 덧셈은 동시 증가분을 보존한다. 결과가 순서에 따라 달라지는 합성에는 접근 순서도 정해야 한다.

《Real-Time Rendering》 4판 3장 · 그래픽스 처리 장치

검색어 · UAV, unordered access view, data race, atomic operation, InterlockedAdd, ROV, rasterizer-ordered view, 경쟁 상태, 원자 연산, 래스터화 순서

- [원리와 적용 방법](K-CODE-RTR-WRITE-ORDER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-WRITE-ORDER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-WRITE-ORDER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-WRITE-ORDER.md#evidence)

원문 위치 · §§3.8–3.9 · pp. 51–53 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
