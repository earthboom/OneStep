# YCoCg 프레임버퍼 · 체커보드 색차 서브샘플링

How can chroma subsampling lower render target bandwidth?

휘도는 모든 픽셀에, 색차는 번갈아 저장하고 비슷한 휘도의 이웃으로 색차를 복원한다.

《Real-Time Rendering》 4판 18장 · 파이프라인 최적화

검색어 · YCoCg framebuffer, checkerboard chroma subsampling, edge-directed chroma reconstruction, render target byte footprint, YCoCg 프레임버퍼, 체커보드 색차 서브샘플링, 경계 인식 색차 복원, 렌더 타깃 원시 바이트

- [원리와 적용 방법](K-CODE-RTR-COMPACT-FRAMEBUFFER.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-COMPACT-FRAMEBUFFER.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-COMPACT-FRAMEBUFFER.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-COMPACT-FRAMEBUFFER.md#evidence)

원문 위치 · §18.4.6 · pp. 804–805 · Fig. 18.7 · Eq. 18.3

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
