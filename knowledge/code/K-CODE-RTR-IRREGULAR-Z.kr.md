# 불규칙 Z 버퍼 · 보수적 래스터화

How does an irregular Z-buffer retain exact receiver positions?

카메라에 보이는 점을 광원 격자에 나누어 담고 후보 삼각형이 각 점을 가리는지 비교한다.

《Real-Time Rendering》 4판 7장 · 그림자

검색어 · IZB, irregular z-buffer, conservative rasterization, frustum tracing, receiver list, 불규칙 Z 버퍼, 보수적 래스터화, 절두체 추적, 수광점 목록, 접촉부 그림자

- [원리와 적용 방법](K-CODE-RTR-IRREGULAR-Z.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-IRREGULAR-Z.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-IRREGULAR-Z.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-IRREGULAR-Z.md#evidence)

원문 위치 · §7.9 · pp. 259–262 · Figs. 7.30–7.31

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book)
