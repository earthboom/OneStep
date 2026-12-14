# 가상 텍스처 페이지 테이블 · 가상 텍스처 타일 피드백

How does a virtual texture handle a requested tile that is not resident?

가상 타일 위치를 물리 캐시 주소로 변환하고 빠진 데이터를 요청한다. 도착할 때까지 상주 중인 더 거친 밉을 샘플한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · virtual texture page table, virtual texture tile feedback, resident mip fallback, virtual texture pool thrashing, 가상 텍스처 페이지 테이블, 가상 텍스처 타일 피드백, 상주 밉 대체, 가상 텍스처 풀 스래싱

- [원리와 적용 방법](K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VIRTUAL-TEXTURE-RESIDENCY.md#evidence)

원문 위치 · §19.10.1 · pp. 867–870 · Figs. 19.39–19.41

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
