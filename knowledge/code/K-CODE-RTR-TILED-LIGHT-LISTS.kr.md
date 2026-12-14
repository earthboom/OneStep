# 타일드 셰이딩 조명 목록 · 포워드 플러스 조명 컬링

How does a tile share light work between pixels?

화면 타일마다 광원 후보를 빠뜨리지 않는 목록을 만들고 셰이딩 호출에서 한 번 조회한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · tiled shading light list, Forward+ light culling, tile frustum overlap, tile depth reduction, 타일드 셰이딩 조명 목록, 포워드 플러스 조명 컬링, 타일 절두체 교차, 타일 깊이 리덕션

- [원리와 적용 방법](K-CODE-RTR-TILED-LIGHT-LISTS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TILED-LIGHT-LISTS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TILED-LIGHT-LISTS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TILED-LIGHT-LISTS.md#evidence)

원문 위치 · §20.3 · pp. 892–898 · Figs. 20.6–20.8

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
