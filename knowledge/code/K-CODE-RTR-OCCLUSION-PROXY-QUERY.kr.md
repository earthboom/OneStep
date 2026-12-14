# 경계 프록시 가림 쿼리 · 근평면 가림 쿼리

When does a zero-sample occlusion query safely hide an object?

현재 가림 물체를 기준으로 보수적으로 투영한 대리 도형을 질의하고, 제출 경로를 막지 않도록 결과를 소비한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · bounding proxy occlusion query, near plane occlusion query, conditional draw predicate, asynchronous occlusion results, 경계 프록시 가림 쿼리, 근평면 가림 쿼리, 조건부 드로우 술어, 비동기 가림 결과

- [원리와 적용 방법](K-CODE-RTR-OCCLUSION-PROXY-QUERY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-OCCLUSION-PROXY-QUERY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-OCCLUSION-PROXY-QUERY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-OCCLUSION-PROXY-QUERY.md#evidence)

원문 위치 · §19.7.1 · pp. 844–846

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
