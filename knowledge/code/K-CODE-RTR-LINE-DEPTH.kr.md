# 가려진 선 렌더링 · 선 교차부 헤일로

How do technical illustrations distinguish visible, hidden and haloed lines?

표면 깊이로 선의 가림을 판단하고, 교차 지점의 빈틈은 폭이 더 넓은 깊이 전용 선 지오메트리로 채운다.

《Real-Time Rendering》 4판 15장 · 비사실적 렌더링

검색어 · obscured line rendering, haloed line rendering, wireframe depth prepass, line z bias, 가려진 선 렌더링, 선 교차부 헤일로, 와이어프레임 깊이 프리패스, 선 깊이 바이어스

- [원리와 적용 방법](K-CODE-RTR-LINE-DEPTH.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-LINE-DEPTH.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-LINE-DEPTH.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-LINE-DEPTH.md#evidence)

원문 위치 · §15.4.1–15.4.3 · pp. 673–675 · Figs. 15.24–15.25

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
