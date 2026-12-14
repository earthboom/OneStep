# 각도 가중 정점 법선 · 스무딩 그룹

How do you smooth vertex normals without changing them when a planar face is split?

같은 스무딩 영역에서 면의 단위 법선에 해당 꼭짓점의 각도를 곱해 평균한다.

《Real-Time Rendering》 4판 16장 · 폴리곤 기법

검색어 · angle-weighted vertex normal, smoothing groups, crease angle normals, corner angle weighting, 각도 가중 정점 법선, 스무딩 그룹, 이면각 법선 경계, 코너 각도 가중

- [원리와 적용 방법](K-CODE-RTR-ANGLE-NORMALS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-ANGLE-NORMALS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-ANGLE-NORMALS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-ANGLE-NORMALS.md#evidence)

원문 위치 · §16.3.4 · pp. 694–696 · Figs. 16.11–16.12 · Eq. 16.1

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
