# 역방향 재투영 · 순방향 재투영

Which two depths decide a reverse reprojection cache hit?

현재 표면을 이전 프레임으로 재투영해 계산한 깊이와 그 UV에서 읽은 이전 프레임 깊이를 비교한다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · reverse reprojection, forward reprojection, reprojected depth, disocclusion, shading cache, 역방향 재투영, 순방향 재투영, 이전 깊이 검사, 가림 해제, 셰이딩 캐시

- [원리와 적용 방법](K-CODE-RTR-REPROJECTION-DEPTH.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-REPROJECTION-DEPTH.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-REPROJECTION-DEPTH.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-REPROJECTION-DEPTH.md#evidence)

원문 위치 · §12.2 · pp. 522–523 · Fig. 12.6 · Eq. 12.2 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
