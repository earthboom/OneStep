# 통합 셰이더 · 고정 기능

How does a draw call map shader inputs to GPU work?

드로 한 번이 셰이더를 여러 번 호출할 수 있다. 공유 입력, 호출별 입력, 고정 기능의 연산과 상태를 구분해 추적한다.

《Real-Time Rendering》 4판 3장 · 그래픽스 처리 장치

검색어 · unified shader architecture, fixed-function, draw call, uniform, varying, HLSL, GLSL, Shader Model, DXIL, SPIR-V, ISA, 통합 셰이더, 고정 기능, 드로우 콜, 공통 입력, 셰이더 모델

- [원리와 적용 방법](K-CODE-RTR-SHADER-MODEL.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SHADER-MODEL.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SHADER-MODEL.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SHADER-MODEL.md#evidence)

원문 위치 · §§3.2–3.4 · pp. 34–41 · Figs. 3.2–3.6

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
