# 속도 버퍼 · 화면 공간 속도

Why is a moving character sharp with camera-only blur?

카메라 행렬만 사용하는 깊이 재투영은 같은 월드 위치에 표면점이 정지해 있다고 가정한다.

《Real-Time Rendering》 4판 12장 · 영상 공간 효과

검색어 · velocity buffer, screen-space velocity, previous model transform, camera-only motion vectors, 속도 버퍼, 화면 공간 속도, 이전 모델 변환, 카메라 모션 벡터

- [원리와 적용 방법](K-CODE-RTR-VELOCITY-BUFFER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VELOCITY-BUFFER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VELOCITY-BUFFER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VELOCITY-BUFFER.md#evidence)

원문 위치 · §12.5 · pp. 538–542 · Fig. 12.20

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
