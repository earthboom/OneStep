# 비동기 컴퓨트 겹침 · GPU 큐 자원 경쟁

When does overlapping compute with graphics shorten the GPU frame?

서로 독립적이고 자원 사용이 보완되는 작업을 골라 GPU 전체 타임라인을 비교한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · async compute overlap, GPU queue contention, graphics compute fence wait, cross-queue GPU timing, 비동기 컴퓨트 겹침, GPU 큐 자원 경쟁, 그래픽스 컴퓨트 펜스 대기, 큐 간 GPU 타이밍

- [원리와 적용 방법](K-CODE-RTR-ASYNC-COMPUTE-OVERLAP.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-ASYNC-COMPUTE-OVERLAP.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-ASYNC-COMPUTE-OVERLAP.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-ASYNC-COMPUTE-OVERLAP.md#evidence)

원문 위치 · Chapter 18 introduction and §18.5.3 · pp. 784, 811–812

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
