# 프레임 간 파이프라이닝 · 프레임 내부 병렬 처리

How can two designs complete frames equally often with different latency?

완료된 프레임 사이의 간격과 한 프레임이 시작부터 끝까지 걸린 시간을 따로 비교한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · inter-frame pipelining, intra-frame parallelism, frame pipeline latency, APP CULL DRAW pipeline, 프레임 간 파이프라이닝, 프레임 내부 병렬 처리, 프레임 파이프라인 지연, APP CULL DRAW 파이프라인

- [원리와 적용 방법](K-CODE-RTR-FRAME-PIPELINE-LATENCY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-FRAME-PIPELINE-LATENCY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-FRAME-PIPELINE-LATENCY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-FRAME-PIPELINE-LATENCY.md#evidence)

원문 위치 · §18.5.1–18.5.2 · pp. 806–810 · Figs. 18.8–18.10

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
