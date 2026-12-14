# 서브픽셀 삼각형 컬링 · 샘플 격자 커버리지 검사

When can a small triangle be culled without changing coverage?

보수적으로 투영한 삼각형 경계가 활성 샘플을 하나도 덮을 수 없음을 확인했을 때 컬링한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · subpixel triangle culling, sample grid coverage test, small triangle AABB rounding, detail culling threshold, 서브픽셀 삼각형 컬링, 샘플 격자 커버리지 검사, 작은 삼각형 AABB 반올림, 세부 컬링 임계값

- [원리와 적용 방법](K-CODE-RTR-SAMPLE-TRIANGLE-CULL.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SAMPLE-TRIANGLE-CULL.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SAMPLE-TRIANGLE-CULL.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SAMPLE-TRIANGLE-CULL.md#evidence)

원문 위치 · §19.6 · pp. 839–840 · Fig. 19.17 · Eq. 19.4

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
