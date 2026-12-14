# 분리 가능 필터 · 가우시안 커널

When do two one-dimensional passes match a 2D blur?

필터 가중치를 가로·세로 가중치의 곱으로 표현할 수 있어야 하며, 적용 범위와 경계 규칙도 일치해야 한다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · separable filter, Gaussian kernel, paired bilinear taps, Gaussian blur taps, box filter, 분리 가능 필터, 가우시안 커널, 선형 보간 표본 묶기, 가우시안 필터, 상자 필터

- [원리와 적용 방법](K-CODE-RTR-SEPARABLE-FILTER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SEPARABLE-FILTER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SEPARABLE-FILTER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SEPARABLE-FILTER.md#evidence)

원문 위치 · §12.1 · pp. 515–518 · Figs. 12.2–12.3 · Eq. 12.1

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
