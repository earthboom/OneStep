# 영향과 의존 관계에 따른 검증 수준 선택

- 날짜 2026-12-13
- 사용한 OneStep 버전 31af9c94에 로컬 체크포인트 복구 변경 포함
- Scout, Revise, Code, Review 확장 경로
- 유형 problem
- 상태 received
- Windows 로컬 검증, 저장된 근거 및 신뢰한 실행 기록

## 기대와 관찰

작은 변경도 출시에 영향을 주면 실패를 구별할 검사가 필요하다. 기존 검사기는 철자 수정 범위와 출시 위험을 함께 명시해도 고정된 성공 문자열의 최신 스냅샷만으로 문제없이 완료했다고 판정했다. 기존 작업 분류 지침은 이런 조건을 검증 근거 요건으로 연결하지 않았다.

## 개선과 검증

[Scout](../skills/vegabond-scout/SKILL.kr.md)는 경로를 정할 때 직접 비교, 집중 검증, 확장 검증 중 하나를 선택한다. [검증 정책](../tools/verification_policy.py)은 선언된 조건과 검증 결과에 따라 ID별로 수준을 정한다. [사용 안내](../agents/references/checking-evidence.kr.md#검증-수준-자동-선택)는 사람이 판단할 시나리오와 도구가 강제하는 비교를 구분한다. 중대한 위험이나 시스템 간 작업을 선언하면 PASS에 자체 대조 사례 또는 대조 근거를 갖춘 지정 선행 항목이 필요하다. 실행과 복구 전에도 이 조건을 확인한다.

[공개 명령 테스트](../tools/test_verification_policy.py)는 정상 통과하는 국소 비교에서 시작한다. 위험, 대조, 의존 관계, 유효성, 복구 조건을 바꿔 결과를 확인하고 대상 변경 시 독립 항목을 보존하는지도 검사한다. [배포본 결과](../benchmarks/results/2026-12-13-verification-levels.json)와 [그래프](../benchmarks/results/2026-12-13-verification-levels.png)는 새 임시 폴더에서 아홉 조건을 세 번씩 반복한 기록이다. 27회 모두 기대와 일치했다.

K-CODE-DESIGN-DELIVERY-SCOPE와 K-CODE-MAINTAINABILITY-EVIDENCE를 적용해 단순 규모보다 실제 영향과 의존 관계를 우선했다. K-CODE-DESIGN-VALIDATION-EVIDENCE, K-CODE-CHANGE-TESTS, R-CODE-UE-EVIDENCE-PROXY를 기준으로 정상 사례와 조건 반전, 보존 검사를 설계했다. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH에 따라 지침과 실제 명령 동작을 함께 확인한 뒤 누락을 판단했다. 엔진별 세부 근거와 연결되지 않은 프로젝트 자료는 제외했다.

## 한계

도구는 누락된 업무 위험을 발견하거나 대조 사례의 의미와 AI의 지침 준수 여부를 보장할 수 없다. 이번 반복 시험은 도구의 동작을 측정했다. 모델 정확도와 토큰 절감량은 별도 측정이 필요하다. 독립 검토 대기 중이다.
