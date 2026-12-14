# 조명 Z 비닝 · 깊이 정렬 광원 ID

How can z-binning reduce three-dimensional light-list storage?

화면 타일의 광원 목록에서 프래그먼트 깊이 구간과 겹칠 수 있는 광원 ID 범위만 고른다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · light z-binning, depth sorted light IDs, tile list z-bin intersection, tiled light trees, 조명 Z 비닝, 깊이 정렬 광원 ID, 타일 목록 깊이 빈 교집합, 타일 조명 트리

- [원리와 적용 방법](K-CODE-RTR-LIGHT-Z-BINNING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-LIGHT-Z-BINNING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-LIGHT-Z-BINNING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-LIGHT-Z-BINNING.md#evidence)

원문 위치 · §20.4 · pp. 902–903 · Fig. 20.11

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
