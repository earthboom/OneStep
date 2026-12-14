# 지오메트리 클립맵 · 청크 지형 LOD

How can terrain keep its boundary closed while changing LOD?

인접 지형 타일의 경계 샘플을 맞추거나 이음을 추가하고 세밀한 자식 타일이 로딩되는 동안 거친 부모 타일을 유지한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · geometry clipmap, chunked terrain LOD, terrain edge stitching, symmetric Hausdorff mesh error, 지오메트리 클립맵, 청크 지형 LOD, 지형 타일 경계 접합, 대칭 하우스도르프 메시 오차

- [원리와 적용 방법](K-CODE-RTR-TERRAIN-TILE-LOD.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TERRAIN-TILE-LOD.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TERRAIN-TILE-LOD.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TERRAIN-TILE-LOD.md#evidence)

원문 위치 · §19.10.4 · pp. 872–879 · Figs. 19.44–19.52 · Eq. 19.10

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
