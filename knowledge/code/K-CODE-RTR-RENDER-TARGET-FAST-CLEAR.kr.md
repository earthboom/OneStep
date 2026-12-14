# GPU 패스트 클리어 타일 메타데이터 · 렌더 타깃 무손실 압축

How can a render target clear avoid writing every pixel?

조건을 충족하는 타일은 메타데이터에 클리어 상태만 표시하고 하드웨어가 필요로 할 때 실제 값을 채운다.

《Real-Time Rendering》 4판 23장 · 그래픽스 하드웨어

검색어 · GPU fast clear tile metadata, lossless render target compression, pre-cache post-cache compression, depth delta compression, GPU 패스트 클리어 타일 메타데이터, 렌더 타깃 무손실 압축, 캐시 전후 압축, 깊이 델타 압축

- [원리와 적용 방법](K-CODE-RTR-RENDER-TARGET-FAST-CLEAR.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-RENDER-TARGET-FAST-CLEAR.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-RENDER-TARGET-FAST-CLEAR.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-RENDER-TARGET-FAST-CLEAR.md#evidence)

원문 위치 · §23.5 · pp. 1007–1009 · Fig. 23.10 · §23.7, p. 1016

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
