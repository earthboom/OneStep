# 이중선형 보간 · 바이리니어

Which four texels contribute to a bilinear lookup?

텍셀 중심을 기준으로 두 축의 분수 위치를 구하고 각 축의 가중치를 곱한다.

《Real-Time Rendering》 4판 6장 · 텍스처링

검색어 · bilinear interpolation, nearest neighbor, bicubic filtering, texel center, magnification, 이중선형 보간, 바이리니어, 최근접 필터, 바이큐빅, 텍셀 중심, 확대 필터

- [원리와 적용 방법](K-CODE-RTR-BILINEAR.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-BILINEAR.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-BILINEAR.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-BILINEAR.md#evidence)

원문 위치 · §§6.1–6.2.1 · pp. 170, 176–181 · Figs. 6.8–6.12 · Eqs. 6.1–6.2

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
