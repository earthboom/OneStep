# 렌더 작업 그래프 · 작업 스케줄링 입도

When do smaller rendering jobs speed up a CPU frame?

실제 데이터 의존성이 있는 지점에서 렌더 작업을 나누고 스케줄러 비용과 부하 불균형을 비교한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · render job graph, job scheduling granularity, static dynamic work assignment, frame dependency critical path, 렌더 작업 그래프, 작업 스케줄링 입도, 정적 동적 작업 할당, 프레임 의존 임계 경로

- [원리와 적용 방법](K-CODE-RTR-RENDER-JOB-GRAPH.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-RENDER-JOB-GRAPH.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-RENDER-JOB-GRAPH.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-RENDER-JOB-GRAPH.md#evidence)

원문 위치 · §18.5.2–18.5.3 · pp. 809–812 · Fig. 18.11

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
