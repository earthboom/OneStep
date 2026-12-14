# 경계 볼륨 계층 순회 · BVH 리핏과 재구성

When can a bounding volume hierarchy skip a whole subtree?

경계가 질의를 놓치거나 현재 최근접 교차를 갱신할 수 없을 때 노드를 제외한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · bounding volume hierarchy traversal, BVH refit versus rebuild, nearest hit pruning, temporal bounding volume, 경계 볼륨 계층 순회, BVH 리핏과 재구성, 최근접 교차 가지치기, 시간적 경계 볼륨

- [원리와 적용 방법](K-CODE-RTR-BVH-TRAVERSAL.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-BVH-TRAVERSAL.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-BVH-TRAVERSAL.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-BVH-TRAVERSAL.md#evidence)

원문 위치 · §19.1.1, §19.1.4–19.1.5 · pp. 819–821, 827–830 · Figs. 19.2, 19.7–19.8

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
