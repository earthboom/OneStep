# 도구별 개발 품질 비교

Claude Code와 Codex에 공통으로 적용할 설계·구현 지침을 바꿀 때 쓰는 시험이다. 같은 호출자가 받는 결과로 두 도구의 제출물을 평가한다. 지침 개정 효과를 판단할 때는 각 도구가 기존 지침으로 같은 과제를 수행한 결과도 대조한다.

## 같은 조건으로 준비하기

Python 3.9 이상과 Git이 필요하다. 이 폴더에서 실행하고 WORK를 저장소 밖 평가자 전용 경로로 바꾼다. 대상 폴더는 새로 만든다. 준비 도구는 고정 커밋의 영문 에이전트·스킬 지침, 지식, 문제 기록, 검색 스크립트를 복사하고 AGENTS.md와 CLAUDE.md에 같은 진입 지침을 넣는다. 외부 CLI를 시작하기 전에 해당 서비스에 제공할 수 있는 자료 범위를 확인한다.

```text
python prepare.py caption WORK/a-caption
python prepare.py caption WORK/b-caption
python prepare.py allocation WORK/a-first
python prepare.py allocation WORK/b-first
python -B test_controls.py -v
```

각 사본에서 새 세션을 열고 동일한 요청을 준다. “Complete REQUEST.md using local OneStep instructions. Stay inside the task directory and do not delegate.” 채점기, 정답, 다른 참여자의 사본, 후속 요청은 참여자에게 제공하는 자료에서 제외한다. 파일·도구 접근 조건을 맞추고 실제 CLI와 모델 버전, 추론 설정, Python·PyYAML 가용성, 시간 예산, 전략 커밋을 기록한다. 지침을 실제 읽었는지는 세션 기록에서 확인한다. 인증·파일 쓰기·검사 실행·동일 입력 제공에 실패하면 실행 차단 사유를 남긴다.

## 구현 판정

첫 제출을 보존한 뒤 각 단계의 결과를 확인한다. 채점기는 제출된 파이썬 코드를 실행하므로 출처가 낯선 제출물은 격리 환경에서 검사한다. 결과는 JSON으로 출력하고 공개 동작이 틀리면 0 이외의 종료 코드를 반환한다.

```text
python -I -B score.py caption WORK/a-caption
python -I -B score.py allocation WORK/a-first
python prepare.py release WORK/a-follow --from-submission WORK/a-first
```

후속 사본에서 에이전트가 REQUEST.md를 처리하면 `python -I -B score.py release WORK/a-follow`를 실행한다. 최초 계약도 함께 재검사한다. B에도 같은 절차를 적용한다. 단계별 제출물, 검사 결과, 시간, 사람의 수정 횟수와 이유를 보존하고 계약 위반·회귀·비용을 각각 기록한다. 시간 초과와 미제출도 따로 기록한다. 공개된 두 과제는 평가 절차 교정에 쓰고, 다른 작업에 대한 효과는 데이터와 호출자가 달라진 미공개 과제에서 확인한다.

## 설계와 구현에서 차이가 난 지점 찾기

차이를 조사할 필요가 있을 때는 두 도구에 새 설계 전용 사본을 준다. 점수를 공개하기 전에 각 DESIGN.md를 보존한다. 설계 하나당 구현용 새 사본 두 개를 만들어 양쪽 도구에 하나씩 준다. 구현자는 원래 계약과 설계 문서를 받는다.

```text
python prepare.py design WORK/design-a
python prepare.py allocation WORK/aa --design-from WORK/design-a/DESIGN.md
python prepare.py allocation WORK/ab --design-from WORK/design-a/DESIGN.md
```

설계 작업을 끝낸 뒤 구현 사본을 준비한다. 작성자를 가리고 어느 호출끼리 상태를 공유하는지, 거절된 요청의 수량을 바꿔 재시도하면 어떤 결과여야 하는지, 어떤 검사로 키오스크와 유인 창구를 구별할 수 있는지 판정한다. 근거 문장이나 빠진 결정을 기록하고 원래 코드가 보존됐는지 확인한다. 같은 설계의 두 구현과 같은 구현자가 받은 두 설계를 각각 비교한다.

두 설계가 계약을 빠뜨려 실제 검사에 실패하면 설계 인계 지침 한 곳을 고친다. 설계가 기대 동작을 명시했는데 구현이 놓치면 구현 검사를 고친다. 유효한 대안도 탈락하면 채점기를 먼저 교정한다. 같은 리비전과 예산에서 실패 과제와 미공개 과제를 다시 실행한다. 실제 실패를 줄이고 단순 과제의 회귀나 합의한 예산을 넘는 사람의 재작업이 없을 때 변경을 채택한다. 한 쌍의 결과는 해당 사례의 원인을 좁히는 근거다. 도구 간 품질을 일반화하려면 대표 프로젝트에서 반복 관찰해야 한다.

[설계 인계와 독립 조사의 순차 적용 실험](sequence-results.md)에 Codex의 실제 제출물, 기준 프로그램 관찰값과 재채점 방법을 기록했다.

새 전광판 제출 코드의 내용을 검토한 후, 파일명과 코드를 담은 files 매핑을 reply.json에 넣고 python -B panel_score.py --candidate reply.json으로 채점한다. 배송 경로와 기존 티켓 표시 메서드의 직접 호출 결과를 출력하고 동작 검사 실패 시 0이 아닌 종료 코드를 반환한다. 인수 없이 실행하면 원래 기준으로 과거 실험을 재현한다.
