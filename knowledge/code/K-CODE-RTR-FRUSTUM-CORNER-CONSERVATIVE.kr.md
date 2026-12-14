# 절두체 모서리 거짓 양성 · 절두체 구 평면 보수 검사

Why can six frustum planes retain a disjoint bounding volume?

한 평면이 경계 전체를 제외하면 버린다. 모서리에서는 각 평면을 통과하면서도 절두체 전체와 만나지 않을 수 있다.

《Real-Time Rendering》 4판 22장 · 교차 검사 방법

검색어 · frustum corner false positive, frustum sphere plane conservative, frustum box conservative culling, reciprocal frustum box corner test, 절두체 모서리 거짓 양성, 절두체 구 평면 보수 검사, 절두체 상자 보수 컬링, 절두체 상자 역방향 꼭짓점 검사

- [원리와 적용 방법](K-CODE-RTR-FRUSTUM-CORNER-CONSERVATIVE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-FRUSTUM-CORNER-CONSERVATIVE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-FRUSTUM-CORNER-CONSERVATIVE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-FRUSTUM-CORNER-CONSERVATIVE.md#evidence)

원문 위치 · §22.14 · pp. 981–987 · Figs. 22.24–22.27

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
