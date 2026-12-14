# 광선 다각형 지배축 투영 · 다각형 내부 교차 횟수

How does a flat polygon ray hit become a 2D inclusion test?

다각형 평면과 교차한 다음 법선에서 절댓값이 가장 큰 성분의 축을 제거하고 일관된 정점 규약으로 2D 내부를 판정한다.

《Real-Time Rendering》 4판 22장 · 교차 검사 방법

검색어 · ray polygon dominant axis, point in polygon crossings, even odd polygon ray, half open vertex crossing, 광선 다각형 지배축 투영, 다각형 내부 교차 횟수, 홀짝 다각형 채움, 정점 통과 반열림 규칙

- [원리와 적용 방법](K-CODE-RTR-RAY-POLYGON-CROSSINGS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-RAY-POLYGON-CROSSINGS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-RAY-POLYGON-CROSSINGS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-RAY-POLYGON-CROSSINGS.md#evidence)

원문 위치 · §22.9 · pp. 966–970 · Figs. 22.15–22.17 · Eq. 22.17

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
