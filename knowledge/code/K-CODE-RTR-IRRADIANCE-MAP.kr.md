# 방사조도 맵 · 확산 IBL

Should diffuse IBL use the normal or reflection direction?

램버시안 조도 맵은 표면 법선으로 조회하며 입사광에 입사각의 코사인을 곱한 적분을 담는다.

《Real-Time Rendering》 4판 10장 · 국소 조명

검색어 · irradiance environment map, diffuse IBL, cosine convolution, diffuse probe, irradiance normalization, 방사조도 맵, 확산 IBL, 코사인 합성곱, 확산 프로브, 환경광 정규화

- [원리와 적용 방법](K-CODE-RTR-IRRADIANCE-MAP.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-IRRADIANCE-MAP.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-IRRADIANCE-MAP.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-IRRADIANCE-MAP.md#evidence)

원문 위치 · §10.6 · pp. 424–427 · Figs. 10.39–10.42 · Eqs. 10.2–10.3, 10.14

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
