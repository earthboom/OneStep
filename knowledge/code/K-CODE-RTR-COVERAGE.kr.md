# 래스터화 · 삼각형 순회

Which samples does a triangle cover and how do they get texture coordinates?

래스터화는 지정한 샘플 위치의 커버리지를 검사한다. 보간은 덮인 프래그먼트의 픽셀 셰이딩에 필요한 속성을 전달한다.

《Real-Time Rendering》 4판 2장 · 그래픽스 렌더링 파이프라인

검색어 · rasterization, triangle setup, triangle traversal, coverage, fragment, perspective-correct interpolation, texture coordinates, multisampling, conservative rasterization, 래스터화, 삼각형 순회, 커버리지, 프래그먼트, 원근 보정 보간, 텍스처 좌표, 멀티샘플링

- [원리와 적용 방법](K-CODE-RTR-COVERAGE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-COVERAGE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-COVERAGE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-COVERAGE.md#evidence)

원문 위치 · §§2.4–2.5.1, 2.6 · pp. 21–23, 25–26 · Figs. 2.8–2.9.

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
