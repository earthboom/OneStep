# 카메라 상대 렌더링 · 대규모 월드 좌표 정밀도

How can camera-relative coordinates reduce large-world vertex jitter?

float32로 바꾸기 전에 근처의 기준점을 뺀다.

《Real-Time Rendering》 4판 16장 · 폴리곤 기법

검색어 · camera-relative rendering, large world coordinate precision, floating origin jitter, float32 translation cancellation, 카메라 상대 렌더링, 대규모 월드 좌표 정밀도, 플로팅 오리진 떨림, float32 평행이동 상쇄

- [원리와 적용 방법](K-CODE-RTR-CAMERA-RELATIVE.md#guidance)
- [적용 범위와 예외](K-CODE-RTR-CAMERA-RELATIVE.md#applicability-and-exceptions)
- [확인 절차](K-CODE-RTR-CAMERA-RELATIVE.md#checks)
- [원문 위치와 검증 근거](K-CODE-RTR-CAMERA-RELATIVE.md#evidence)

원문 위치 · §16.6 · p. 715

출처 · [책의 판본과 출처](../sources.kr.md#src-rtr4-book) · [장별 실습 근거](../sources.kr.md#src-rtr4-study-evidence)
