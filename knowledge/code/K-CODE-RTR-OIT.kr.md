# 순서 독립 투명도 · 깊이 박리

How can intersecting transparent surfaces be composited?

픽셀당 깊이 층 수, 사용 가능한 메모리, 허용 색 오차를 비교해 실제 레이어 복원이나 순서 독립 근사를 고른다.

《Real-Time Rendering》 4판 5장 · 셰이딩 기초

검색어 · OIT, order independent transparency, depth peeling, A-buffer, k-buffer, weighted blended OIT, 순서 독립 투명도, 깊이 박리, 다층 알파 혼합, 픽셀별 연결 리스트, 가중 혼합

- [원리와 적용 방법](K-CODE-RTR-OIT.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-OIT.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-OIT.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-OIT.md#evidence)

원문 위치 · §5.5.2 · pp. 154–159 · Figs. 5.35–5.38 · Eqs. 5.27–5.28

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
