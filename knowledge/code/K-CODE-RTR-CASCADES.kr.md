# 캐스케이드 · 그림자 떨림

How can the same texel budget sharpen a nearby fence?

카메라 깊이를 구간으로 나누고 각 구간에 광원 맵을 맞춘 뒤 카메라가 움직여도 격자를 안정시킨다.

《Real-Time Rendering》 4판 7장 · 그림자

검색어 · CSM, PSSM, SDSM, cascaded shadow maps, perspective aliasing, projective aliasing, shimmer, 캐스케이드, 그림자 떨림, 원근 앨리어싱, 투영 앨리어싱, 분할 경계

- [원리와 적용 방법](K-CODE-RTR-CASCADES.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CASCADES.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CASCADES.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CASCADES.md#evidence)

원문 위치 · §7.4.1 · pp. 239–247 · Eq. 7.5 · Figs. 7.15–7.21 ·

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
