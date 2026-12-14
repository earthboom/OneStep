# 밉맵 · 밉 체인

Why does a distant texture shimmer or darken?

UV 그래디언트로 화면 픽셀당 텍셀 수를 추정하고 각 밉 레벨을 생성할 때 적용한 필터를 확인한다.

《Real-Time Rendering》 4판 6장 · 텍스처링

검색어 · mipmap, mip chain, texture LOD, LOD bias, trilinear filtering, texture gradient, minification, 밉맵, 밉 체인, 삼중선형 보간, 트라이리니어, LOD 바이어스, 텍스처 축소

- [원리와 적용 방법](K-CODE-RTR-MIPMAP.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-MIPMAP.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-MIPMAP.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-MIPMAP.md#evidence)

원문 위치 · §6.2.2 · pp. 182–186 · Figs. 6.13–6.16

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
