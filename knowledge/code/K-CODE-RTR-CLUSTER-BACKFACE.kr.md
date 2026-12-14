# 노멀 콘 컬링 · 클러스터 뒷면 컬링

When does a normal cone let you cull a triangle cluster?

클러스터가 차지한 전체 위치 범위에서 노멀 콘 전체가 뒷면일 때만 컬링한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · normal cone culling, cluster backface culling, cone angle sphere radius, backface cone quantization, 노멀 콘 컬링, 클러스터 뒷면 컬링, 콘 반각 경계 구, 뒷면 콘 양자화

- [원리와 적용 방법](K-CODE-RTR-CLUSTER-BACKFACE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CLUSTER-BACKFACE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CLUSTER-BACKFACE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CLUSTER-BACKFACE.md#evidence)

원문 위치 · §19.3 · pp. 831–835 · Figs. 19.10–19.13 · Eqs. 19.2–19.3

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
