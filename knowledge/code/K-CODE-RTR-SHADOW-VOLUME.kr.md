# 그림자 볼륨 · 스텐실 그림자

When does stencil shadow counting fail?

볼륨 바깥으로 알려진 지점부터 그림자 볼륨을 드나드는 횟수를 부호를 붙여 센다. Z-fail 방식에는 닫힌 볼륨이 필요하다.

《Real-Time Rendering》 4판 7장 · 그림자

검색어 · shadow volume, z-pass, z-fail, stencil shadow, volume cap, 그림자 볼륨, 스텐실 그림자, 볼륨 닫기, 진입 횟수, 깊이 실패

- [원리와 적용 방법](K-CODE-RTR-SHADOW-VOLUME.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SHADOW-VOLUME.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SHADOW-VOLUME.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SHADOW-VOLUME.md#evidence)

원문 위치 · §7.3 · pp. 230–233 · Figs. 7.7–7.9

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
