# 피사계 심도 합성 · 전경 흐림

Why is a blurred foreground still outlined sharply?

초점면 픽셀은 적은 이웃만 모으지만, 흐려진 전경 샘플은 그 위까지 퍼질 수 있다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · depth of field compositing, near-field blur, blurred foreground coverage, scatter as you gather, 피사계 심도 합성, 전경 흐림, 전경 커버리지, 심도 윤곽 끊김

- [원리와 적용 방법](K-CODE-RTR-DOF-FOREGROUND.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DOF-FOREGROUND.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DOF-FOREGROUND.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DOF-FOREGROUND.md#evidence)

원문 위치 · §12.4 · pp. 532–536 · Figs. 12.13–12.16

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
