# 루프 블린 렌더링 · 해석적 베지어 커버리지

How does a pixel shader fill a quadratic Bézier boundary?

제어 삼각형을 래스터화하고 보간한 표준 좌표에서 u의 제곱에 v를 뺀 값으로 경계를 판정한다.

《Real-Time Rendering》 4판 17장 · 곡선과 곡면

검색어 · Loop-Blinn rendering, analytic Bézier coverage, canonical parabola test, control triangle glyph, 루프 블린 렌더링, 해석적 베지어 커버리지, 표준 포물선 부호 판정, 글리프 제어 삼각형

- [원리와 적용 방법](K-CODE-RTR-LOOP-BLINN.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-LOOP-BLINN.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-LOOP-BLINN.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-LOOP-BLINN.md#evidence)

원문 위치 · §17.1.2 · pp. 725–726 · Figs. 17.8–17.9 · Eq. 17.13

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
