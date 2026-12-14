# 디퍼드 텍스처링 재질 조회 · 가상 디퍼드 텍스처 아틀라스

What can an opaque geometry pass save before sampling material textures?

가시성 이후 텍스처를 읽을 수 있도록 재질 조회 정보를 남긴다. 가시성 패스에는 알파 커버리지가 필요하다.

《Real-Time Rendering》 4판 20장 · 효율적인 셰이딩

검색어 · deferred texturing material lookup, virtual deferred texturing atlas, deferred+ gradients, deferred alpha cutout visibility, 디퍼드 텍스처링 재질 조회, 가상 디퍼드 텍스처 아틀라스, 디퍼드 플러스 기울기, 지연 알파 컷아웃 가시성

- [원리와 적용 방법](K-CODE-RTR-DEFERRED-TEXTURING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-DEFERRED-TEXTURING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-DEFERRED-TEXTURING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-DEFERRED-TEXTURING.md#evidence)

원문 위치 · §20.5 · pp. 905–908 · Fig. 20.12

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
