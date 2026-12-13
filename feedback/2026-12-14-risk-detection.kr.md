# 검증 정의에 위험이 빠져도 중대한 작업 감지

- 날짜 2026-12-14
- 사용한 OneStep 버전 31af9c94에 로컬 검증 수준 선택 변경 포함
- Scout, Revise, Code, Review 확장 경로
- 유형 problem
- 상태 received
- Windows 로컬 검증 정의 및 배포 도구

## 기대와 관찰

단순 수정으로 분류해도 운영 배포와 권한 변경은 구별해야 한다. 기존 도구에서 위험 선언을 비웠을 때 [기본 사례](../benchmarks/risk_cases.json)의 위험 작업 24건 모두 대조 근거를 요구하지 않았다. 고정된 성공 관찰값으로도 통과할 수 있었다.

## 개선과 검증

[Scout](../skills/vegabond-scout/SKILL.kr.md)는 요청한 동작의 실질적인 영향을 추적한다. [감지 도구](../tools/risk_detection.py)는 선언된 경로와 인수, 한국어·영어 동작과 대상의 조합을 살피고 종류와 필드를 표시한다. [검증 정책](../tools/verification_policy.py)은 수준을 높이고 계획, 실행, 복구, PASS 판정에 대조 근거를 요구한다. [사용 안내](../agents/references/checking-evidence.kr.md#선언되지-않은-위험-감지)에 입력과 범위를 기록했다.

첫 감지기는 [추가 표현](../benchmarks/risk_paraphrases.json)에서 위험 12건 중 9건을 감지했다. 운영에 새 버전 올리기, 테이블의 모든 행 제거, 저장소 공개 전환을 놓쳤다. 세 사례를 모두 회귀 검사에 포함했다. [최종 ZIP 시험](../benchmarks/results/2026-12-14-risk-detection.json)은 3회 모두 위험 36건과 안전 36건의 기대 결과와 일치했다. [비교 그래프](../benchmarks/results/2026-12-14-risk-detection.png)에 초기 누락도 남겼다. `python benchmarks/test_risk_detection.py`와 `python tools/test_verification_policy.py`로 재검증할 수 있다. 후자는 검증된 대조 사례, 오래된 선행 항목, 독립 결과 보존, 섞인 의도와 쓰기 전 차단을 확인한다.

K-CODE-DESIGN-VALIDATION-EVIDENCE와 K-CODE-CHANGE-TESTS를 적용해 의도, 근거, 선행 조건을 바꿔 확인했다. K-CODE-MAINTAINABILITY-EVIDENCE에 따라 수정량보다 영향을 살폈다. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH와 R-CODE-UE-EVIDENCE-PROXY에 따라 공개 명령에서 재현하고 조건 변경 전 통과 기준을 확인했다. 엔진별 자원 해제 의미와 연결되지 않은 프로젝트 자료는 제외했다.

## 한계

두 사례 집합 모두 규칙 보완에 활용했다. 반복 시험은 합성 입력에서 판정 일관성을 측정한다. 실제 환경의 정확도나 모델 행동을 추정할 수 없다. 우연히 일치하는 표현은 오탐할 수 있고 낯선 문구와 선언에 없는 영향은 놓칠 수 있다. 실제 코드, 권한, 목적지를 검토하고 불확실한 위험은 명시한다. 독립 검토 대기 중이다.
