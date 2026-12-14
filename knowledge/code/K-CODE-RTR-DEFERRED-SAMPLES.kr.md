# 디퍼드 MSAA 경계 분류 · 지버퍼 샘플 빈도

When must a deferred pass shade more than one MSAA sample?

같은 표면을 가리키는 샘플끼리 셰이딩을 공유하고 한 픽셀의 서로 다른 표면은 따로 평가한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · deferred MSAA edge classification, G-buffer sample frequency, per sample deferred shading, deferred transparency layers, 디퍼드 MSAA 경계 분류, 지버퍼 샘플 빈도, 샘플별 디퍼드 셰이딩, 디퍼드 투명 레이어

- [원리와 적용 방법](K-CODE-RTR-DEFERRED-SAMPLES.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DEFERRED-SAMPLES.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DEFERRED-SAMPLES.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DEFERRED-SAMPLES.md#evidence)

원문 위치 · §20.1 · pp. 887–888 · Table 20.1, p. 904

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
