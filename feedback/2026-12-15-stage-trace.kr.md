# 같은 인수 사례로 단계별 결정 확인

- 날짜 2026-12-15
- 사용한 버전 1d217a81과 작업 중인 단계 및 실행 추적 변경
- 관련 지침 vegabond-scout, vegabond-revise, vegabond-code, vegabond-review, agents/references/work-lifecycle.md
- 종류 제안
- 상태 접수
- 작업 맥락 기획부터 실행까지 회원 자격 조건의 포함 경계 보존

## 기대와 관찰

기존 작업 요약에서도 ID를 요구했다. ID 일치만으로 기획의 누락, 설계의 경계 변경, 예시에만 맞춘 구현을 구분하기 어렵다. 선택 단계 검사에서는 전체 항목과 결정, 기대값을 대조하고 선행 파일을 연결한 뒤 입력을 회전해 재검사한다. 배포 예제의 두 조건 모두 두 번의 실행을 통과했다. 주변 작업 저장소에는 별도 변경이 있으므로 예제로 전체 저장소의 검증을 대신할 수 없다.

## 근거와 추정 원인

tools/test_stage_trace.py와 agents/references/stage-trace.md를 참고한다. 32일째 누락, 고정 출력, 지정 함수 우회, 오래된 의존 결정을 대조 사례로 사용했다. 확대 검사에서 Python 3.14의 분기 정보와 첫 호출 관찰 문제가 드러났다. 수정 후 관련 검사 164개와 배포판 검사 9개가 통과했다.

K-CODE-ACTIVE-DESIGN-REVIEW, K-CODE-DESIGN-DELIVERY-SCOPE, K-CODE-DESIGN-VALIDATION-EVIDENCE를 경계와 소비자 검사에 적용했다. R-CODE-UE-EVIDENCE-PROXY, R-CODE-ABSENCE-CLAIM-NARROW-SEARCH를 독립 재실행과 원본 확인에 활용했다. 엔진이나 관련 없는 인증 동작은 전제하지 않았다.

## 개선 제안

구현 담당자가 기획과 설계만으로 전체 범위를 복원할 수 있는지 독립적으로 평가한다. 함수 진입과 출력이 정확해도 반환값을 사용했는지까지 입증하지는 못한다.

## 검토와 검증

일반 서술형 결과물과 복합 규칙에 적용할 수 있는지 독립 검토를 기다린다.
