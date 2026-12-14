# 비동기 GPU 읽기 되돌림 · 읽기 버퍼 펜스

How can a renderer read GPU results without waiting in the hot path?

복사를 먼저 요청한 뒤 펜스가 완료를 알렸을 때만 읽기 슬롯을 소비한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · asynchronous GPU readback, readback heap fence, delayed query consumption, framebuffer readback stall, 비동기 GPU 읽기 되돌림, 읽기 버퍼 펜스, 지연 쿼리 소비, 프레임버퍼 읽기 스톨

- [원리와 적용 방법](K-CODE-RTR-DELAYED-READBACK.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DELAYED-READBACK.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DELAYED-READBACK.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DELAYED-READBACK.md#evidence)

원문 위치 · §18.4.2 and §18.4.7 · pp. 794, 805

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
