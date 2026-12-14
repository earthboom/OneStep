# 컴퓨트 셰이더 · GPU 컴퓨팅

When does a compute shader benefit from group cooperation?

스레드 그룹 안에서 데이터를 재사용하는 GPU 작업은 디스패치로 실행하며 동기화·공유 비용을 확인한다.

《Real-Time Rendering》 4판 3장 · 그래픽스 처리 장치

검색어 · compute shader, GPU computing, thread group, shared memory, GroupMemoryBarrierWithGroupSync, dispatch, 컴퓨트 셰이더, GPU 컴퓨팅, 스레드 그룹, 공유 메모리, 그룹 동기화, 디스패치

- [원리와 적용 방법](K-CODE-RTR-COMPUTE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-COMPUTE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-COMPUTE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-COMPUTE.md#evidence)

원문 위치 · §3.10 · pp. 54–55 · Fig. 3.16 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
