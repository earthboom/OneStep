# 절두체 평면 마스킹 · 계층적 절두체 컬링

When can a frustum test be inherited by a BVH child?

부모 경계 안의 자식은 부모와 교차로 판정된 평면만 다시 검사하면 된다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · frustum plane masking, hierarchical frustum culling, sphere plane classification, BVH plane rejection, 절두체 평면 마스킹, 계층적 절두체 컬링, 구 평면 안팎 판정, BVH 평면 가지치기

- [원리와 적용 방법](K-CODE-RTR-FRUSTUM-PLANE-MASK.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-FRUSTUM-PLANE-MASK.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-FRUSTUM-PLANE-MASK.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-FRUSTUM-PLANE-MASK.md#evidence)

원문 위치 · §19.4 · pp. 835–837 · Fig. 19.14

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
