# 화면 공간 차폐 · 지평선 각도

Why does screen-space occlusion darken a flat plane?

깊이 검사를 위한 구가 표면 아래의 점을 포함할 수 있다. 수신면 방향을 복원하고 샘플링 범위를 확인한다.

《Real-Time Rendering》 4판 11장 · 전역 조명

검색어 · SSAO, HBAO, GTAO, horizon angle, bilateral filter, 화면 공간 차폐, 지평선 각도, AO 잔상, 평면 어두워짐, 양방향 필터

- [원리와 적용 방법](K-CODE-RTR-SSAO.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SSAO.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SSAO.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SSAO.md#evidence)

원문 위치 · §11.3.6 · pp. 457–463 · Figs. 11.14–11.17 · Eqs. 11.15–11.18

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
