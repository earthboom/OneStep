# 데칼 UV 미분 · 화면 공간 데칼 밉맵

Why can screen-space decals blur at a depth edge?

이웃 화면 픽셀이 서로 다른 표면을 복원하면 데칼 UV 차가 커져 지나치게 거친 밉을 고를 수 있다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · decal UV derivatives, screen space decal mipmap, decal depth edge fringe, explicit decal gradients, 데칼 UV 미분, 화면 공간 데칼 밉맵, 데칼 깊이 경계 띠, 데칼 명시적 기울기

- [원리와 적용 방법](K-CODE-RTR-DECAL-UV-DERIVATIVES.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DECAL-UV-DERIVATIVES.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DECAL-UV-DERIVATIVES.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DECAL-UV-DERIVATIVES.md#evidence)

원문 위치 · §20.2 · p. 890

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
