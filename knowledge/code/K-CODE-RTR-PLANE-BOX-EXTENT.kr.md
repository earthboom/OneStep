# 평면 상자 투영 반폭 · 평면 AABB 부호 있는 거리

How can a plane classify a box without visiting eight corners?

평면 식에 상자의 중심을 넣은 값과 평면 법선에 투영한 반크기로 상자 전체가 걸치는 구간을 구한다.

《Real-Time Rendering》 4판 22장 · 교차 검사 방법

검색어 · plane box projected extent, plane AABB signed distance, plane OBB half lengths, box plane interval classification, 평면 상자 투영 반폭, 평면 AABB 부호 있는 거리, 평면 OBB 축 반길이, 상자 평면 구간 판정

- [원리와 적용 방법](K-CODE-RTR-PLANE-BOX-EXTENT.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-PLANE-BOX-EXTENT.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-PLANE-BOX-EXTENT.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-PLANE-BOX-EXTENT.md#evidence)

원문 위치 · §22.10 · pp. 970–972 · Fig. 22.18 · Eqs. 22.18–22.19

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
