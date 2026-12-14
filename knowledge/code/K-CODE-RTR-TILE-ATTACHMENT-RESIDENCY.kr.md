# 타일 기반 렌더러 타깃 상주 · 타일 메모리 렌더 패스 저장

When can a tile-based GPU keep render attachments off the external bus?

호환되는 색, 깊이, 중간 결과를 출력이나 리졸브가 필요할 때까지 타일 메모리에 둔다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · tile-based renderer attachment residency, tile memory render pass store, pixel local storage deferred, Mali transaction elimination, 타일 기반 렌더러 타깃 상주, 타일 메모리 렌더 패스 저장, 픽셀 로컬 저장소 디퍼드, 말리 트랜잭션 제거

- [원리와 적용 방법](K-CODE-RTR-TILE-ATTACHMENT-RESIDENCY.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TILE-ATTACHMENT-RESIDENCY.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TILE-ATTACHMENT-RESIDENCY.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TILE-ATTACHMENT-RESIDENCY.md#evidence)

원문 위치 · §23.10.1 · pp. 1024–1029 · Figs. 23.20–23.23 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
