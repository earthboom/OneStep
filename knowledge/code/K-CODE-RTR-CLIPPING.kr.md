# 모델 공간 · 월드 공간

Locate a primitive relative to the camera and clip it at the view boundary

원근 나눗셈 전에 동차 클립 좌표에서 기하를 자른다. 경계를 가로지르는 삼각형에는 새 꼭짓점이 생길 수 있다.

《Real-Time Rendering》 4판 2장 · 그래픽스 렌더링 파이프라인

검색어 · model space, world space, view space, perspective projection, orthographic projection, view frustum, clip coordinates, clipping, perspective division, NDC, screen mapping, 모델 공간, 월드 공간, 뷰 공간, 원근 투영, 직교 투영, 시야 절두체, 클리핑, 원근 나눗셈, 화면 매핑

- [원리와 적용 방법](K-CODE-RTR-CLIPPING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CLIPPING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CLIPPING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CLIPPING.md#evidence)

원문 위치 · §2.3 · pp. 14–21 · Figs. 2.3–2.7.

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
