# 픽셀 셰이딩 · 병합

Which color survives when opaque and transparent surfaces overlap?

불투명 표면에서는 깊이 검사와 쓰기를 확인한다. 반투명 표면은 블렌딩과 그리는 순서도 살핀다.

《Real-Time Rendering》 4판 2장 · 그래픽스 렌더링 파이프라인

검색어 · pixel shading, merging, color buffer, depth test, depth writes, depth buffer, z-buffer, stencil buffer, alpha blending, 픽셀 셰이딩, 병합, 색 버퍼, 깊이 검사, 깊이 쓰기, 깊이 버퍼, 스텐실 버퍼, 알파 블렌딩

- [원리와 적용 방법](K-CODE-RTR-VISIBILITY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VISIBILITY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VISIBILITY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VISIBILITY.md#evidence)

원문 위치 · §§2.5–2.6 · pp. 22–26 · Fig. 2.8.

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
