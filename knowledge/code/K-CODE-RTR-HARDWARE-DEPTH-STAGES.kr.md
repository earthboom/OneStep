# 거친 HiZ 샘플 얼리 Z · 깊이 최대 최소 컬링

What work do coarse Hi-Z and per-sample early depth each avoid?

보수적인 깊이 범위로 타일을 제외하고 가능한 경우 초기 샘플 검사로 가려진 셰이딩을 생략한다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · coarse HiZ vs early depth, zmax and zmin culling, conservative depth shader output, tile depth feedback, 거친 HiZ 샘플 얼리 Z, 깊이 최대 최소 컬링, 셰이더 보수 깊이 출력, 타일 깊이 피드백

- [원리와 적용 방법](K-CODE-RTR-HARDWARE-DEPTH-STAGES.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-HARDWARE-DEPTH-STAGES.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-HARDWARE-DEPTH-STAGES.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-HARDWARE-DEPTH-STAGES.md#evidence)

원문 위치 · §23.7 · pp. 1014–1016 · Fig. 23.13

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
