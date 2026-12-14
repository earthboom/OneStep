# 물체 공간 셰이딩 · 텍스처 공간 셰이딩 빈도

When can shaded texels be shared across visibility samples or frames?

표면 또는 UV 공간에서 셰이딩하고 영향을 받는 영역과 입력이 유효한 동안 계산 결과를 재사용한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · object space shading, texture space shading rate, decoupled shading samples, temporal texel shading reuse, 물체 공간 셰이딩, 텍스처 공간 셰이딩 빈도, 가시성과 셰이딩 샘플 분리, 텍셀 셰이딩 시간 재사용

- [원리와 적용 방법](K-CODE-RTR-TEXTURE-SPACE-SHADING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TEXTURE-SPACE-SHADING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TEXTURE-SPACE-SHADING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TEXTURE-SPACE-SHADING.md#evidence)

원문 위치 · §20.6 · pp. 908–913 · Figs. 20.13–20.15

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
