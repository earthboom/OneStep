# 작은 배치 문제 · 드로우 제출 고정비

Why can fewer draw calls increase GPU work?

같은 상태와 메시를 묶되 장면에서 필요한 가시성 검사 단위를 유지한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · small batch problem, draw submission overhead, static mesh consolidation, instancing cull granularity, 작은 배치 문제, 드로우 제출 고정비, 정적 메시 통합, 인스턴싱 컬링 단위

- [원리와 적용 방법](K-CODE-RTR-DRAW-BATCH-COST.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DRAW-BATCH-COST.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DRAW-BATCH-COST.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DRAW-BATCH-COST.md#evidence)

원문 위치 · §18.4.2 · pp. 793–798 · Figs. 18.2–18.4 (pp. 797, 799–800)

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
