# 숨은 영역 메시 · XR 렌즈 왜곡 메시

Why are the hidden-area mask and lens-distortion mesh separate passes?

장면 셰이딩 전에 가려진 픽셀을 마스킹한다. 렌더링 뒤에는 표시 픽셀을 장면 텍스처에 역매핑하고 채널별 왜곡을 보정한다.

《Real-Time Rendering》 4판 21장 · 가상 현실과 증강 현실

검색어 · hidden area mesh, XR lens distortion mesh, barrel pincushion correction, chromatic aberration RGB UV, 숨은 영역 메시, XR 렌즈 왜곡 메시, 배럴 핀쿠션 보정, RGB UV 색수차

- [원리와 적용 방법](K-CODE-RTR-XR-LENS-MASK-WARP.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-XR-LENS-MASK-WARP.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-XR-LENS-MASK-WARP.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-XR-LENS-MASK-WARP.md#evidence)

원문 위치 · §21.2.2, pp. 921–922 · §21.3, pp. 924–927 · Figs. 21.3, 21.5–21.6

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
