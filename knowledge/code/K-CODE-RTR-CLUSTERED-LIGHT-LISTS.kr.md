# 클러스터드 셰이딩 조명 목록 · 뷰 깊이 슬라이스

Why do near and far surfaces in one tile read different clustered light lists?

화면 타일과 뷰 깊이로 3차원 셀을 찾고 셀과 겹칠 가능성이 있는 조명을 저장한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · clustered shading light lists, view depth slices, exponential cluster slicing, clustered forward lighting, 클러스터드 셰이딩 조명 목록, 뷰 깊이 슬라이스, 지수 깊이 클러스터 분할, 클러스터드 포워드 조명

- [원리와 적용 방법](K-CODE-RTR-CLUSTERED-LIGHT-LISTS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CLUSTERED-LIGHT-LISTS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CLUSTERED-LIGHT-LISTS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CLUSTERED-LIGHT-LISTS.md#evidence)

원문 위치 · §20.4 · pp. 898–905 · Fig. 20.10; Table 20.1

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
