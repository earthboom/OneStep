# 마이크로 삼각형 쿼드 과잉 셰이딩 · 프리미티브별 쿼드 수

Why can the same number of output pixels require different quad work?

프리미티브마다 처리한 쿼드 수를 센다. 삼각형이 쿼드 내 샘플 몇 개만 덮으면 경계의 보조 레인 작업 비중이 커진다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · microtriangle quad overshading, per primitive quad count, one pixel triangle helper lanes, same coverage different shader work, 마이크로 삼각형 쿼드 과잉 셰이딩, 프리미티브별 쿼드 수, 한 픽셀 삼각형 헬퍼 레인, 같은 커버리지 다른 셰이딩 비용

- [원리와 적용 방법](K-CODE-RTR-MICROTRIANGLE-QUAD-WORK.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-MICROTRIANGLE-QUAD-WORK.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-MICROTRIANGLE-QUAD-WORK.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-MICROTRIANGLE-QUAD-WORK.md#evidence)

원문 위치 · §23.1 · pp. 993–998 · Fig. 23.1 · §23.2, p. 1004 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
