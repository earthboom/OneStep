# 광선 상자 슬랩 방식 · AABB 평행 슬랩 검사

Why can a ray cross every slab yet miss the box?

상자 교차가 성립하려면 광선의 유효한 매개변수 범위 안에서 모든 슬랩을 동시에 만족하는 구간이 있어야 한다.

《Real-Time Rendering》 4판 22장 · 교차 검사 방법

검색어 · ray box slab method, ray AABB parallel slab, ray box entry exit interval, ray OBB local space, 광선 상자 슬랩 방식, AABB 평행 슬랩 검사, 광선 상자 진입 이탈 구간, 광선 OBB 로컬 공간

- [원리와 적용 방법](K-CODE-RTR-RAY-BOX-SLABS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-RAY-BOX-SLABS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-RAY-BOX-SLABS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-RAY-BOX-SLABS.md#evidence)

원문 위치 · §22.7 · pp. 959–962 · Fig. 22.12 · Eq. 22.10 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
