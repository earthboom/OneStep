# 불투명 깊이 복잡도 · 가까운 순 정렬

Why does opaque depth complexity differ from actual overdraw?

앞에서 뒤로 그리거나 깊이 사전 패스를 실행하면 비싼 셰이딩 전에 가려진 프래그먼트를 걸러낼 수 있다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · opaque depth complexity, front-to-back sorting, depth prepass tradeoff, harmonic overdraw model, 불투명 깊이 복잡도, 가까운 순 정렬, 깊이 프리패스 비용, 조화합 오버드로 모형

- [원리와 적용 방법](K-CODE-RTR-OPAQUE-OVERDRAW-ORDER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-OPAQUE-OVERDRAW-ORDER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-OPAQUE-OVERDRAW-ORDER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-OPAQUE-OVERDRAW-ORDER.md#evidence)

원문 위치 · §18.4.5 · pp. 800–804 · Figs. 18.5–18.6 · Eqs. 18.1–18.2

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
