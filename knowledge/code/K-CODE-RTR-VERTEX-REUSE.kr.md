# 평균 캐시 미스 비율 · 정점 캐시 최적화

How can triangle order improve GPU vertex reuse without changing geometry?

공유 정점을 참조하는 삼각형을 가까이 배치하고 정점 레코드를 처음 사용되는 순서에 맞춘다.

《Real-Time Rendering》 4판 16장 · 폴리곤 기법

검색어 · ACMR, vertex cache optimization, vertex fetch remap, triangle order locality, 평균 캐시 미스 비율, 정점 캐시 최적화, 정점 읽기 재매핑, 삼각형 순서 지역성

- [원리와 적용 방법](K-CODE-RTR-VERTEX-REUSE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VERTEX-REUSE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VERTEX-REUSE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VERTEX-REUSE.md#evidence)

원문 위치 · §16.4.3–16.4.5 · pp. 699–705

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
