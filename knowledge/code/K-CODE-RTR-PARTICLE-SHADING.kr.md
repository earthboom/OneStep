# 파티클 라이트맵 타일 · 푸리에 불투명도 매핑

Why can large particles miss small lights and cast shadows at wrong depths?

정점 조명을 드문드문 샘플하면 광원의 영향을 놓칠 수 있고, 불투명도 층 하나로 합치면 입자의 깊이 분포가 사라진다.

《Real-Time Rendering》 4판 13장 · 폴리곤을 넘어

검색어 · particle lightmap tiles, Fourier opacity mapping, particle transmittance, particle self-shadowing, 파티클 라이트맵 타일, 푸리에 불투명도 매핑, 파티클 투과율, 파티클 자기 그림자

- [원리와 적용 방법](K-CODE-RTR-PARTICLE-SHADING.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-PARTICLE-SHADING.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-PARTICLE-SHADING.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-PARTICLE-SHADING.md#evidence)

원문 위치 · §§13.8.1–13.8.2 · pp. 569–572 · Figs. 13.20–13.21

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
