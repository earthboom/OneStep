# 노출 복셀 면 · 그리디 메시 병합

When should voxel rendering cull faces or extract an isosurface?

블록 메시 생성은 노출된 격자 면을 남기고 등위면 추출은 샘플 사이에서 스칼라가 기준값을 지나는 곳을 따라간다.

《Real-Time Rendering》 4판 13장 · 폴리곤을 넘어

검색어 · exposed voxel faces, greedy meshing, marching cubes, isovalue crossing, voxel surface extraction, 노출 복셀 면, 그리디 메시 병합, 마칭 큐브, 등가값 교차, 복셀 표면 추출

- [원리와 적용 방법](K-CODE-RTR-VOXEL-SURFACE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VOXEL-SURFACE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VOXEL-SURFACE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VOXEL-SURFACE.md#evidence)

원문 위치 · §§13.10.4–13.10.5 · pp. 582–587 · Figs. 13.31–13.33

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
