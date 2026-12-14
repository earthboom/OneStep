# 픽셀 셰이더 · 프래그먼트 셰이더

Why can a pixel shader run outside the covered part of a triangle?

2×2 쿼드는 프리미티브 경계에서 보조 레인으로 미분을 구할 수 있다. 출력 조건을 만족하는 레인만 타깃을 갱신한다.

《Real-Time Rendering》 4판 3장 · 그래픽스 처리 장치

검색어 · pixel shader, fragment shader, quad, helper lane, derivatives, gradient, discard, multiple render targets, MRT, deferred shading, 픽셀 셰이더, 프래그먼트 셰이더, 쿼드, 보조 레인, 화면 미분, 다중 렌더 타깃, 디퍼드 셰이딩

- [원리와 적용 방법](K-CODE-RTR-QUADS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-QUADS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-QUADS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-QUADS.md#evidence)

원문 위치 · §3.8 · pp. 49–52 · Figs. 3.14–3.15 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
