# 렌더링 데이터 지역성 · AoS SoA 자료 배치

When can changing data layout lower a render-thread cost?

핫 루프의 접근 순서에 메모리 배치를 맞추고 실행 시간, 캐시 동작, 할당을 함께 측정한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · render data locality, AoS SoA AoSoA, pointer chasing rendering, frame scratch allocation, 렌더링 데이터 지역성, AoS SoA 자료 배치, 렌더 포인터 추적 비용, 프레임 임시 메모리 할당

- [원리와 적용 방법](K-CODE-RTR-RENDER-CPU-LOCALITY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-RENDER-CPU-LOCALITY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-RENDER-CPU-LOCALITY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-RENDER-CPU-LOCALITY.md#evidence)

원문 위치 · §18.4.1 · pp. 790–793 · Fig. 18.1

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
