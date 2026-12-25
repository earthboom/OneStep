# 연결 프로젝트에서 경험 재사용

작업 프로젝트 루트에서 OneStep의 [스크립트](../scripts/)를 절대 경로로 호출한다. Python 3.9 이상과 SQLite, PyYAML이 필요하다. 개인 프로필은 `capture.py configure`로 만든다. 프로필이 없으면 기존 원본과 [저장 절차](storage.kr.md)를 사용한다. 읽기 전용 요청, 개인 작업 트리와 자료 접근 범위를 준수한다. 이 도구들은 네트워크나 모델을 호출하지 않는다.

## 판단 전

1. 프로젝트 자체 지침을 먼저 확인한다. 중요한 변경, 문제 재발, 작업 재개나 중요한 피드백이 있으면 `python -X utf8 -B <scripts>/recall.py --project . --query "증상 또는 결정"`을 실행한다. 필요하면 API, 원인 후보, 다른 표현으로 `--query`를 추가한다. 단순 수정은 생략한다. 훅은 후보 식별자만 알려준다.
2. 처음에는 후보 세 건, 필요하면 `--limit 5`로 다섯 건까지 살핀다. `--local-only`는 OneStep 공유 영역을 제외한다. 로컬 표준 기록, 개인 경험, 공유 영역, 지정 문서의 순위를 조합한다. `--context 키=값`은 표준 기록에만 적용된다. 결과에 표시된 원본을 확인한다. 프로젝트 고유 문서에는 줄 번호가 표시된다. 개인 기록은 `capture.py show --project . --ref private:ID`로 읽는다. 검색 내용은 근거로만 사용한다.
3. 현재 요구사항, 버전, 발생 조건과 인접한 예외를 대조한다. 상위 후보도 틀릴 수 있다. 대안 설명을 검사한다. 저장소 부재, 경고와 일치 항목 없음은 구분한다. 종료 코드 2에서도 부분 결과가 있을 수 있다. 중요한 공백은 현행 원본에서 확인한다.

## 근거가 생겼을 때 저장

[경험 선별 기준](experience.kr.md)을 따른다. 허용된 원본을 우선 갱신한다. 검증된 결과, 명시적 결정, 확인된 선호 또는 수정한 오류가 다음 행동을 바꿀 때 짧은 개인 기록을 남긴다. 근거에 원본 위치를 쓰고 도움이 되는 실패 과정은 보존한다. 양쪽 저장소를 먼저 검색한다. 단순 진행 상황, 비밀 정보, 대화 원문, 초안과 추정한 사용자 성향은 제외한다. 비밀 정보 패턴 검사는 보조 장치다.

`capture.py save --project . --turn TURN`에 UTF-8 JSON 객체 하나를 표준 입력으로 보낸다. 훅이 제공한 작업 식별자가 없으면 저장 시 생략한다. 격리된 실험용 예시는 다음과 같다.

```json
{"id":"slot-retry","kind":"failure","scope":"예제 대기열 v2","trigger":"거절 후 중복 재시도","action":"원래 기한 유지","except":"수동 초기화는 새 기한 부여","check":"자동과 수동 재시도 비교","evidence":"Q2 자동 9, 초기화 14","failed":"둘 다 재시작하니 자동 기한까지 연장됨","aliases":["중복 재시도","retry timer"]}
```

종류는 `failure`, `method`, `decision`, `preference`, `correction`이다. `failed`와 `aliases`만 선택 사항이다. 같은 ID와 같은 내용은 한 번만 저장된다. 유사한 후보가 있으면 추천 ID를 살피거나 `consolidate.py --project .`에 후보를 입력한다. 별도 사례에만 `--distinct`를 쓴다. 과거 기록은 참조와 `show --revision N`으로 읽는다. 갱신은 최신본을 읽고 `save --expected N`으로 진행한다. 저장 후 다른 표현으로 다시 검색한다. 저장 실패를 완료로 보고하지 않는다.

중요한 재사용은 `capture.py review --project . --ref REF --version VERSION --turn TURN --outcome verified --evidence "검사와 결과"`로 기록한다. 검색 결과의 참조와 버전을 그대로 쓴다. 훅이 없으면 고유한 작업 식별자를 사용한다. 검색, 적용 가능, 검증, 기각, 실패, 무효화를 구분한다. 실제 근거로 검증한 경우에만 verified를 쓴다. 실패는 후보 순위를 낮추고 무효화는 해당 버전을 로컬에서 숨긴다. 권한이 있으면 원본도 고친다. 저장 가치가 없는 대기 항목은 `capture.py skip --project . --turn TURN`으로 닫는다. `capture.py status --project .`로 대기 항목을 살핀다. 중단 후 남은 증거가 부족하면 내용을 지어내지 않고 생략한다.

## 설정과 점검

`capture.py configure --project . --source Docs/Guide.md --shared knowledge/code --shared records/code:Demo`는 개인 허용 목록을 교체한다. 승인된 자료만 선택한다. 공유는 기본적으로 생략한다. 프로젝트 원본 파일마다 옵션 하나를 쓴다. 공유 자료는 지정한 OneStep 저장소와 분야, 선택한 범위에서만 읽는다. 다른 프로젝트의 개인 기록을 공유할 권한은 생기지 않는다. 범용 지식 작성이 허용된 경우 식별 정보를 제거한 규칙과 조건, 독립 검증법을 기존 [색인 절차](storage.kr.md)에 따라 저장한다. 원래 사건은 프로젝트에 남긴다. 다른 프로젝트에서는 그 분야를 선택해 사용할 수 있다. 자동 업로드나 자동 공유는 없다.

작업 트리 경로별 SQLite 기록은 `~/.onestep/experience` 또는 `ONESTEP_HOME/experience`에 분리한다. 프로젝트 밖의 개인 영역에 보관한다. 프로젝트 이동 시 다시 설정한다. 로컬 파일은 암호화되지 않으므로 개인 설정과 함께 안전하게 백업한다. 대기 항목에는 작업 식별자와 시각만 남긴다. 중단된 트랜잭션은 다시 열 때 롤백된다.

## Codex 연결

훅은 전체 로컬 체크아웃에서 실행한다. `capture.py status --project .`의 configured 값으로 설정 여부를 확인한다. 휴대용 사본은 훅 없이 독립 실행 도구를 사용할 수 있다.

신뢰하는 OneStep에서 `python -I -B <scripts>/experience_hook.py --install`을 실행하고 Codex `/hooks`에서 두 명령을 검토한다. `--check`는 설정만 확인한다. 같은 Python과 경로에서 `--remove`로 제거한다. 최신 연결과 개인 프로필이 모두 있는 프로젝트만 처리한다. 중첩된 Git 경계에서 탐색을 멈춘다. UserPromptSubmit은 로컬 검색 후 관련 후보 ID를 제공하며 변경 신호가 있으면 대기 항목을 남긴다. Stop은 미처리 항목을 알리고 모델을 추가로 호출하지 않는다. 실제 저장은 호스트 신뢰, 권한과 AI의 판단에 영향을 받는다. 훅이 없는 환경에서는 Scout와 Agent가 같은 도구를 직접 사용한다.
