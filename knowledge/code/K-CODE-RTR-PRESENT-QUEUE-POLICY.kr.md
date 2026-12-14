# 트리플 버퍼링 지연 · 스왑체인 표시 대기열

Why can an extra back buffer improve frame cadence or increase latency?

스왑체인 이미지 개수와 표시 큐 정책을 구별하고 실제 표시된 프레임이 얼마나 오래 전에 생성됐는지 잰다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · triple buffering latency, swapchain present queue, FIFO mailbox present modes, VSync scanout frame age, 트리플 버퍼링 지연, 스왑체인 표시 대기열, FIFO 메일박스 표시 모드, 수직 동기 스캔아웃 프레임 지연

- [원리와 적용 방법](K-CODE-RTR-PRESENT-QUEUE-POLICY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-PRESENT-QUEUE-POLICY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-PRESENT-QUEUE-POLICY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-PRESENT-QUEUE-POLICY.md#evidence)

원문 위치 · §23.6.1–23.6.2 · pp. 1011–1013 · Fig. 23.12 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
