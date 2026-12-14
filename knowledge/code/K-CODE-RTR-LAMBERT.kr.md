# 램버트 BRDF · 확산 정규화

Why is the diffuse term off by a factor of pi?

조명 입력이 표면에 도달한 조도인지, 광원을 정면으로 받는 흰색 램버시안 표면의 복사휘도인지 확인한다.

《Real-Time Rendering》 4판 9장 · 물리 기반 셰이딩

검색어 · Lambert BRDF, diffuse normalization, incident cosine, light units, pi factor, 램버트 BRDF, 확산 정규화, 입사 코사인, 광원 단위, 파이 계수

- [원리와 적용 방법](K-CODE-RTR-LAMBERT.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-LAMBERT.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-LAMBERT.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-LAMBERT.md#evidence)

원문 위치 · §§9.3–9.4 · pp. 313–316 · Eqs. 9.10–9.14

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
