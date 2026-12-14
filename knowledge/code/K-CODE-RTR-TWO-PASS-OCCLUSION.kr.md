# 2패스 가림 컬링 · 이전 프레임 깊이 재사용

How can previous-frame occlusion guide rendering without losing disocclusions?

이전 프레임 깊이로 먼저 그릴 물체를 선택하고 제외한 후보는 현재 프레임 깊이로 다시 검사한다.

《Real-Time Rendering》 4판 19장 · 가속 알고리즘

검색어 · two-pass occlusion culling, previous frame depth reuse, disocclusion recovery cull, current frame Hi-Z retest, 2패스 가림 컬링, 이전 프레임 깊이 재사용, 가림 해제 복구, 현재 프레임 Hi-Z 재검사

- [원리와 적용 방법](K-CODE-RTR-TWO-PASS-OCCLUSION.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-TWO-PASS-OCCLUSION.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-TWO-PASS-OCCLUSION.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-TWO-PASS-OCCLUSION.md#evidence)

원문 위치 · §19.7.2 · pp. 848–850

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
