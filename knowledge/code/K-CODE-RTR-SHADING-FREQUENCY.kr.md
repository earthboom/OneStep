# 정점별 셰이딩 · 픽셀별 셰이딩

Why can a highlight disappear inside a large triangle?

어두운 정점 색의 보간으로 밝은 내부 하이라이트를 복원하기는 어렵다. 표면 데이터를 보간해 픽셀별로 하이라이트를 평가한다.

《Real-Time Rendering》 4판 5장 · 셰이딩 기초

검색어 · per-vertex shading, per-pixel shading, Gouraud shading, Phong shading, flat shading, normal interpolation, renormalization, 정점별 셰이딩, 픽셀별 셰이딩, 구로 셰이딩, 퐁 셰이딩, 법선 보간, 재정규화

- [원리와 적용 방법](K-CODE-RTR-SHADING-FREQUENCY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SHADING-FREQUENCY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SHADING-FREQUENCY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SHADING-FREQUENCY.md#evidence)

원문 위치 · §§5.3.1–5.3.2 · pp. 117–125 · Figs. 5.9–5.12

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
