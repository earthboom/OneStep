# 타일 최대 속도 · 이웃 타일 최대 속도

Why inspect neighboring velocity tiles before gathering motion blur?

모션 블러의 노출 구간 동안 이웃 타일 안의 물체가 현재 픽셀로 들어올 수 있다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · TileMax, NeighborMax, motion blur depth test, motion blur reconstruction, 타일 최대 속도, 이웃 타일 최대 속도, 모션 블러 깊이 검사, 모션 블러 재구성

- [원리와 적용 방법](K-CODE-RTR-MOTION-TILE-MAX.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-MOTION-TILE-MAX.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-MOTION-TILE-MAX.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-MOTION-TILE-MAX.md#evidence)

원문 위치 · §12.5 · pp. 540–542 · Figs. 12.19–12.20

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
