# 지연 숨기기 · 웨이브

Why can a GPU stay busy during a texture fetch?

실행 준비된 다른 웨이브가 메모리 지연을 숨길 수 있다. 레지스터 압력과 분기 발산은 유효 작업을 줄일 수 있다.

《Real-Time Rendering》 4판 3장 · 그래픽스 처리 장치

검색어 · latency hiding, SIMD, wave, warp, wavefront, lane, occupancy, thread divergence, register pressure, 지연 숨기기, 웨이브, 워프, 웨이브프런트, 레인, 점유율, 분기 발산, 레지스터 압력

- [원리와 적용 방법](K-CODE-RTR-WAVES.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-WAVES.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-WAVES.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-WAVES.md#evidence)

원문 위치 · §3.1 · pp. 29–33 · Fig. 3.1 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
