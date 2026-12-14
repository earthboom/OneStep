# 구 상자 최근접점 · 구 AABB 클램프 검사

Why does clamping the sphere center to the box yield a solid overlap test?

구 중심을 상자 범위로 클램프해 상자 내부에서 가장 가까운 점을 찾고 제곱 거리와 제곱 반지름을 비교한다.

《Real-Time Rendering》 4판 22장 · 교차 검사 방법

검색어 · sphere box closest point, sphere AABB clamp test, sphere OBB local test, sphere box SIMD distance, 구 상자 최근접점, 구 AABB 클램프 검사, 구 OBB 로컬 검사, 구 상자 SIMD 거리

- [원리와 적용 방법](K-CODE-RTR-SPHERE-BOX-CLOSEST.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SPHERE-BOX-CLOSEST.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SPHERE-BOX-CLOSEST.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SPHERE-BOX-CLOSEST.md#evidence)

원문 위치 · §22.13.2 · pp. 977–978 · Eq. 22.25

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
