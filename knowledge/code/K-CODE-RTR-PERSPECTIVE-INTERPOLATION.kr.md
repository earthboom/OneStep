# 원근 보정 varying 보간 · 속성 나누기 w 보간

Which quantities must be interpolated linearly for perspective-correct attributes?

속성을 w로 나눈 값과 w의 역수를 각각 보간한 뒤 나눈다. 원근 나눗셈을 이미 거친 깊이는 화면 공간에서 바로 보간한다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · perspective varying interpolation, linear interpolate a over w, screen linear projected depth, perspective barycentric normalization, 원근 보정 varying 보간, 속성 나누기 w 보간, 화면 선형 투영 깊이, 원근 무게중심 정규화

- [원리와 적용 방법](K-CODE-RTR-PERSPECTIVE-INTERPOLATION.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-PERSPECTIVE-INTERPOLATION.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-PERSPECTIVE-INTERPOLATION.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-PERSPECTIVE-INTERPOLATION.md#evidence)

원문 위치 · §23.1.1 · pp. 998–1001 · Figs. 23.5–23.6 · Eqs. 23.4–23.11

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
