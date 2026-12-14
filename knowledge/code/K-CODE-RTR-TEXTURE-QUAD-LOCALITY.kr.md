# 텍스처 거친 미분 세밀 미분 · 모턴 스위즐 텍스처 배치

Why can mip selection and neighboring texture accesses improve cache reuse?

실제 셰이더 텍스처 좌표의 범위로 밉을 선택하고 인접한 텍스처 읽기에 공간 지역성을 확보한다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · coarse fine texture derivatives, Morton swizzled texture layout, texture mip cache locality, render target sampling decompression, 텍스처 거친 미분 세밀 미분, 모턴 스위즐 텍스처 배치, 텍스처 밉 캐시 지역성, 렌더 타깃 샘플링 압축 해제

- [원리와 적용 방법](K-CODE-RTR-TEXTURE-QUAD-LOCALITY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TEXTURE-QUAD-LOCALITY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TEXTURE-QUAD-LOCALITY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TEXTURE-QUAD-LOCALITY.md#evidence)

원문 위치 · §23.8 · pp. 1017–1019 · Figs. 23.14–23.15 · Eq. 23.14

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
