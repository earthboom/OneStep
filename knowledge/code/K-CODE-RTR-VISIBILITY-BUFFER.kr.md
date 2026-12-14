# 가시성 버퍼 삼각형 ID · 가시성 버퍼 무게중심 좌표

What does a visibility buffer need to reconstruct a shaded surface?

저장된 ID로 프리미티브와 인스턴스 데이터를 찾고 무게중심 보간으로 표면 속성을 복원한다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · visibility buffer primitive ID, visibility buffer barycentrics, visibility material reconstruction, visibility buffer texture gradients, 가시성 버퍼 삼각형 ID, 가시성 버퍼 무게중심 좌표, 가시성 버퍼 재질 복원, 가시성 버퍼 텍스처 기울기

- [원리와 적용 방법](K-CODE-RTR-VISIBILITY-BUFFER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-VISIBILITY-BUFFER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-VISIBILITY-BUFFER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-VISIBILITY-BUFFER.md#evidence)

원문 위치 · §20.5 · pp. 906–908 · Fig. 20.12

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
