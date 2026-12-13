# 낮은 위험 판정 전에 실제 코드 변경 비교

- 날짜 2026-12-14
- 사용한 OneStep 버전 31af9c94에 로컬 선언 기반 위험 감지 변경 포함
- Scout, Revise, Code, Review 확장 경로
- 유형 problem
- 상태 received
- Windows 로컬 Git 작업 트리와 배포용 검증 도구

## 기대와 관찰

같은 오탈자 수정 요청에 무해한 변경이나 데이터베이스 삭제 동작이 포함될 수 있다. 이름과 설명을 중립적으로 유지하자 기존 도구는 위험 변경 12건을 모두 놓쳤다. 권한 검사 제거 후에도 고정된 성공 응답으로 통과할 수 있었다.

## 개선과 검증

[Scout](../skills/vegabond-scout/SKILL.kr.md)는 추가된 부수 효과와 사라진 보호 조건을 살핀다. [로컬 비교](../tools/change_evidence.py)는 선언된 소스 파일과 기준 시점의 Git 객체를 읽는다. [동작 비교](../tools/code_risk.py) 결과를 기존 계획, PASS 판정, 선행 검사, 실행과 복구에 적용한다. 스냅샷과 신뢰한 실행 입력에 기준 내용, 현재 파일, 신호를 연결한다. [사용법과 제외 범위](../agents/references/checking-evidence.kr.md#코드-변경-비교)를 문서화했다.

[고정 사례](../benchmarks/change_cases.json)는 위험 변경 12건과 안전한 변경 12건이다. [ZIP 시험](../benchmarks/results/2026-12-14-code-change-risk.json)과 [그래프](../benchmarks/results/2026-12-14-code-change-risk.png)에 기존 판정과 최종 3회 결과를 담았다. 매회 위험 12건을 감지하고 안전한 12건은 직접 비교로 유지했다. `python benchmarks/test_change_risk.py`로 재현할 수 있다. [통합 검사](../tools/test_change_evidence.py)는 대조 근거, 이전 증거 만료, 선택한 의존 관계, 읽기 전용 계획, 새 파일, 커밋된 변경, 스테이징 후 원복, 쓰기 전 차단을 확인한다. 추가 시험에서 주석 오탐과 호출 대상, 권한 이름, SQL 변수 변경 누락을 찾아 수정한 뒤 회귀 검사에 포함했다.

K-CODE-GIT-LOCAL-IGNORE-PRECEDENCE를 적용해 선언된 새 파일을 직접 확인했다. K-CODE-GIT-LFS-READ-AT-REF와 R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED에 따라 다운로드나 필터 실행 없이 포인터를 거부한다. R-CODE-GIT-INDEX-LOCK-RENAME과 R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON을 참고해 현재 파일과 스테이징 상태를 구별하고 공백이 있는 네이티브 경로를 검증했다. K-CODE-GIT-ISOLATED-MERGE의 병합 절차와 외부 프로젝트 세부 사항은 제외했다. K-CODE-DESIGN-VALIDATION-EVIDENCE와 R-CODE-UE-EVIDENCE-PROXY에 따라 안전한 대조 사례와 수정 전 기준을 측정했다.

## 한계

합성 사례에서 회귀 여부와 일관성을 확인했다. 실제 환경의 정확도를 독립 측정하지 않았다. 도구는 선언한 지원 대상의 현재 파일을 비교한다. 인덱스에만 있는 상태와 선언하지 않은 경로는 제외한다. 정적 규칙은 간접 효과를 놓치거나 실행되지 않는 코드를 감지할 수 있다. 실제 영향 검토와 명시적인 위험 선언을 유지한다. 독립 검토 대기 중이다.
