# 점유율 레지스터 예산 · 정수 상주 워프 수

How do register limits change the number of resident waves?

자원마다 허용하는 상주 그룹 수를 정수 단위로 내림하고, 점유율은 실행 준비 웨이브 수 및 지연 정체와 함께 본다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · occupancy register budget, whole resident warp count, VGPR allocation granularity, occupancy ILP register spilling, 점유율 레지스터 예산, 정수 상주 워프 수, VGPR 할당 단위, 점유율 명령 병렬성 스필

- [원리와 적용 방법](K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-OCCUPANCY-REGISTER-BUDGET.md#evidence)

원문 위치 · §23.2–23.3 · pp. 1002–1006 · Fig. 23.8 · Eqs. 23.12–23.13 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
