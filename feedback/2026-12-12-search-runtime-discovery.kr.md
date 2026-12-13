# 검색 도구를 실행할 수 있는 환경 찾기

- 날짜 2026-12-12
- 사용한 OneStep 버전 5ab3dac6 및 로컬 소설·검색 테스트 변경분
- 관련 지침 agents/vegabond-agent.md, vegabond-knowledge, tools/codex_cli.py
- 유형 문제
- 상태 검증 중
- 작업 맥락 Windows의 기본 체크아웃에서 AI가 하네스를 검토한 사례

## 기대와 관찰

첫 검색에서 작업 저장소를 조회하거나 사용 가능한 대체 경로를 알 수 있어야 한다. 이 셸의 기본 Python 3.14.3으로 문서의 검색 두 건을 실행했으나 조회 전에 실패했다. 체크아웃에 준비된 인터프리터가 없었다. 오류는 PyYAML 의존성을 알려 주지만 기존 카탈로그 실행 환경을 찾는 방법은 안내하지 않는다. 별도의 샌드박스 실행 오류와 작동하는 셸의 모듈 누락은 구분했다.

## 근거와 추정 원인

`python -B skills/vegabond-knowledge/scripts/search.py search --project . --store records --query "audit agent instructions" --no-cache --limit 3` 실행 시 PyYAML 누락으로 종료 코드 2가 나왔다. 캐시된 오프라인 uv 환경의 PyYAML 6.0.4에서는 295개 항목을 읽었고 엄격한 카탈로그 검사 등 공개 저장소 테스트 두 건이 통과했다. 고정 버전 6.0.3은 확인하지 않았다. [실행기](../tools/codex_cli.py)는 준비된 환경이 있으면 검사한다. 도구를 직접 호출하면 이 실행기를 거치지 않는다. [과거 앱 측정](../skills/vegabond-knowledge/tests/workflow/real-results.md)은 다른 실행 환경에서 성공한 사례다.

## 개선 제안

의존성 오류가 발생하면 감지한 인터프리터, 최소 요건, 준비 안내서와 바로 쓸 수 있는 영문 마크다운 검색 예시를 제공한다. 작업 중 성공한 실행 환경은 재사용한다. 연결 확인과 선택적 검색 기능의 준비 상태를 구분한다. 자동 설치와 정상 검색마다 추가 점검을 하는 방식은 피한다.

## 검토 및 검증

[Windows 실행 환경 재검증](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md)에서 준비한 인터프리터와 독립 복사한 의존성, 자식 실행 환경 선택을 검증했다. 원래 검색 명령 아홉 건이 모두 읽기 전용 환경에서 성공했다. 새 리뷰 세션에서도 첫 시도에 두 저장소를 조회했다. 아래 실행기 문제는 이 호스트에서 해결됐다. 기본 패키지가 바뀌면 재검증한다. 관리자의 승인을 기다린다.

[공통 지침 재검증](../skills/vegabond-knowledge/tests/workflow/2026-12-12-common-guidance.md)의 리뷰와 다섯 실질 과제 모두에서 Python 시작 전 Windows uv 실행기가 접근 거부를 보고했다. 근거 문서 직접 읽기는 성공했다. 실행기 접근 문제는 PyYAML 감지와 별개의 미해결 사항으로 남긴다.

검색 도구가 인터프리터, 요건, 준비된 후보와 안내서가 있을 때 해당 경로, 원문 검색 방법을 제공한다. PyYAML 누락 시 종료 코드 2가 나온다. 실제 빈 검색은 성공하며 근거 부족을 표시한다. 로컬 고정 버전 환경에서 검증을 통과했다. 이 진단 전에 별도의 Windows 프로세스 시작 오류가 발생할 수 있다. [비교 결과](../skills/vegabond-knowledge/tests/workflow/2026-12-12-lookup-results.md)를 확인한다. 관리자의 검토를 기다린다.
