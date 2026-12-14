# 외부 보수 래스터화 · 내부 보수 래스터화

When should rasterization include every touched pixel or only fully covered pixels?

가능한 교차를 보존하려면 외부 보수 커버리지를, 완전한 가림을 증명하려면 내부 보수 커버리지를 적용한다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · outer conservative rasterization, inner conservative rasterization, overestimated pixel coverage, underestimated pixel coverage, 외부 보수 래스터화, 내부 보수 래스터화, 과대 픽셀 커버리지, 과소 픽셀 커버리지

- [원리와 적용 방법](K-CODE-RTR-CONSERVATIVE-RASTER-COVERAGE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CONSERVATIVE-RASTER-COVERAGE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CONSERVATIVE-RASTER-COVERAGE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CONSERVATIVE-RASTER-COVERAGE.md#evidence)

원문 위치 · §23.1.2 · pp. 1001–1002 · Fig. 23.7 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
