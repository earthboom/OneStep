# 부호 거리장 글꼴 · MSDF 글리프 아틀라스

How do SDF and MSDF textures keep scaled glyph outlines sharp?

부호 있는 거리를 보간하고 화면 크기에 맞춰 커버리지를 복원한다. 표준 MSDF는 RGB 중앙값으로 복호화한다.

《Real-Time Rendering》 4판 15장 · 비사실적 렌더링

검색어 · signed distance field font, MSDF glyph atlas, MTSDF alpha channel, glyph distance coverage, 부호 거리장 글꼴, MSDF 글리프 아틀라스, MTSDF 알파 채널, 글리프 거리 커버리지

- [원리와 적용 방법](K-CODE-RTR-SDF-GLYPHS.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-SDF-GLYPHS.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-SDF-GLYPHS.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-SDF-GLYPHS.md#evidence)

원문 위치 · §15.5 · pp. 676–678 · Figs. 15.27–15.28

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
