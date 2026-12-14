# 슈퍼샘플링 · MSAA 리졸브

Why does MSAA smooth a silhouette but miss a tiny reflection?

MSAA의 샘플 커버리지·깊이와 셰이딩 빈도를 구별한다. 일반 MSAA는 같은 프리미티브가 덮는 샘플에 셰이딩 결과 하나를 공유할 수 있다.

《Real-Time Rendering》 4판 5장 · 셰이딩 기초

검색어 · SSAA, MSAA, sample frequency, centroid interpolation, resolve, RGSS, EQAA, 슈퍼샘플링, MSAA 리졸브, 표본 위치, 샘플별 셰이딩, 센트로이드 보간

- [원리와 적용 방법](K-CODE-RTR-MSAA.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-MSAA.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-MSAA.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-MSAA.md#evidence)

원문 위치 · §5.4.2 · pp. 137–146 · Figs. 5.24–5.29 · Eq. 5.23

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
