# 전체 프레임 처리량 · FPS 역수 평균

Why should frame timing analysis start from milliseconds?

완료 프레임 수를 경과 시간으로 나눠 전체 FPS를 구하고 느린 프레임의 분포를 따로 살핀다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · aggregate frame rate, reciprocal FPS averaging, frame deadline miss count, render frame-time percentiles, 전체 프레임 처리량, FPS 역수 평균, 프레임 마감 초과 건수, 렌더 프레임 시간 백분위

- [원리와 적용 방법](K-CODE-RTR-FRAME-TIME-AGGREGATION.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-FRAME-TIME-AGGREGATION.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-FRAME-TIME-AGGREGATION.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-FRAME-TIME-AGGREGATION.md#evidence)

원문 위치 · §18.3 · pp. 788–790

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
