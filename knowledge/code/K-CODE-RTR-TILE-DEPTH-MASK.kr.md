# 2.5D 조명 컬링 · 타일 깊이 점유 비트마스크

Why does a 2.5D depth mask remove lights from a tile's empty gap?

타일 깊이 범위를 나누어 표면이 있는 구간을 비트로 표시하고 공통 비트가 없는 광원을 제거한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · 2.5D light culling, tile depth occupancy mask, HalfZ light culling, depth discontinuity light list, 2.5D 조명 컬링, 타일 깊이 점유 비트마스크, HalfZ 조명 컬링, 깊이 불연속 조명 목록

- [원리와 적용 방법](K-CODE-RTR-TILE-DEPTH-MASK.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TILE-DEPTH-MASK.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TILE-DEPTH-MASK.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TILE-DEPTH-MASK.md#evidence)

원문 위치 · §20.3 · pp. 896–898 · Figs. 20.8–20.9

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
