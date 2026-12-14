# 불투명도 · 알파 투 커버리지

Why does reversing transparent layers change RGB but leave alpha unchanged?

Over 합성은 앞 레이어의 색을 먼저 반영한다. 각 레이어를 통과해 남는 배경 비율은 순서와 무관하게 곱한다.

《Real-Time Rendering》 4판 5장 · 셰이딩 기초

검색어 · opacity, alpha to coverage, over operator, under operator, blend order, stochastic transparency, 불투명도, 알파 투 커버리지, 알파 합성, 투명 정렬, 합성 순서, 확률적 투명도

- [원리와 적용 방법](K-CODE-RTR-ALPHA-ORDER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-ALPHA-ORDER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-ALPHA-ORDER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-ALPHA-ORDER.md#evidence)

원문 위치 · §§5.5–5.5.1 · pp. 148–154 · Figs. 5.31–5.34 · Eqs. 5.24–5.26 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
