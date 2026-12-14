# 결합 양방향 필터 · 교차 양방향 필터

Why does an AO blur cross a corner with similar depth?

깊이가 같아도 법선이 다른 두 표면은 경계를 이룰 수 있으므로 결합 양방향 필터의 가이드에 법선을 고려한다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · joint bilateral filter, cross bilateral filter, edge-aware upsampling, nearest-depth upsampling, filter renormalization, 결합 양방향 필터, 교차 양방향 필터, 경계 보존 업샘플링, 가까운 깊이 업샘플링, 가중치 재정규화

- [원리와 적용 방법](K-CODE-RTR-JOINT-BILATERAL.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-JOINT-BILATERAL.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-JOINT-BILATERAL.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-JOINT-BILATERAL.md#evidence)

원문 위치 · §12.1.1 · pp. 518–521 · Fig. 12.4

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
