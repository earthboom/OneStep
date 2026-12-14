# 병렬 명령 버퍼 기록 · 스레드별 명령 풀

How can multiple CPU threads record graphics work safely?

스레드별 할당기나 풀에 명령을 기록하고 제출할 때 자원 수명과 의존성을 명시적으로 관리한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · parallel command buffer recording, per-thread command pool, command allocator fence, D3D11 deferred context recording, 병렬 명령 버퍼 기록, 스레드별 명령 풀, 명령 할당기 펜스, D3D11 지연 컨텍스트 기록

- [원리와 적용 방법](K-CODE-RTR-PARALLEL-COMMAND-RECORDING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-PARALLEL-COMMAND-RECORDING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-PARALLEL-COMMAND-RECORDING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-PARALLEL-COMMAND-RECORDING.md#evidence)

원문 위치 · §18.5.4 · pp. 812–814 · Fig. 18.12

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
