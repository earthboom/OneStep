# 전체 화면 삼각형 · 전체 화면 패스

Why use a large triangle for post-processing?

뷰포트를 감싸는 삼각형은 입력 텍스처와 화면의 좌표 관계를 보존하면서 출력 픽셀을 덮는다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · fullscreen triangle, fullscreen pass, post-processing, ping-pong buffers, transient render target, 전체 화면 삼각형, 전체 화면 패스, 후처리, 핑퐁 버퍼, 임시 렌더 타깃

- [원리와 적용 방법](K-CODE-RTR-FULLSCREEN-PASS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-FULLSCREEN-PASS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-FULLSCREEN-PASS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-FULLSCREEN-PASS.md#evidence)

원문 위치 · §12.1 · pp. 513–521 · Figs. 12.1, 12.5

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
