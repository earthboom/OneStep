# 여러 프로젝트에서 OneStep 원본 공유하기

## 다른 세션에서 OneStep 요청하기

OneStep 폴더에서 PC마다 한 번 Python 3.8 이상으로 `python3 link_project.py --register`를 실행한다. Windows에서는 `py -3`도 가능하다. `--register --check`로 확인한다. Codex, Claude Code와 Gemini CLI의 사용자 지침이 갱신된다. 폴더를 옮겼다면 등록을 반복한다. 새 세션에서 연결, 개인용 연결, 이번 작업에서만 사용 중 하나를 요청한다. 이번 작업 전용 사용은 설정을 변경하지 않는다. 기존 세션에서는 전체 경로를 알려 준다.

## Git 작업 트리의 개인 연결

팀 지침이 보호된 경우 개인 연결을 사용한다. 범위를 지정하지 않은 자연어 연결 요청도 팀 지침이 Git에서 관리된다면 개인용이 기본이다. 새 프로젝트에서 CLI를 직접 실행하면 공유 방식이 기본이다.

```sh
python3 link_project.py "/path/to/team-project" --local
python3 link_project.py "/path/to/team-project" --local --check
```

각 작업 트리의 `git rev-parse --absolute-git-dir`이 가리키는 비공개 폴더에 `onestep-local.json`을 둔다. 팀 파일과 기존 편집, Git 인덱스는 유지한다. 검사 시 등록된 호스트가 표시되며 `--check`만으로도 기존 개인 연결을 인식한다. OneStep 이동 후에는 다시 연결한다. 개인 사용을 중단할 때는 비공개 표시 파일만 제거한다. 팀 규칙은 유지된다. 동일한 공유 연결은 공존할 수 있으나 다른 원본과 휴대용 설치는 충돌한다.

## 공유 연결

상위 디렉터리에서 아래 명령을 실행한다. 다른 드라이브의 절대 경로도 가능하다.

```sh
git clone https://github.com/earthboom/OneStep.git OneStep
python3 OneStep/link_project.py "My Game"
python3 OneStep/link_project.py "My Game" --check
```

연결 도구는 `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`와 내용이 있는 `AGENTS.override.md`의 관리 구역을 갱신한다. 수정하지 않은 초기 ZIP 지침도 인식한다. 수정한 ZIP 지침과 비표준 진입 파일은 별도 검토한다. 팀 지침과 `.onestep/.gitignore`를 공유한다. Git에서 제외하는 `.onestep/checkout.local.json`은 프로젝트 기준 상대 경로나 절대 경로로 원본을 가리킨다. 파일이 없을 때만 `../OneStep`을 사용한다. 다른 PC의 폴더 배치가 다르면 다시 연결한다.

원본을 읽을 수 있는 새 작업을 연다. 두 방식 모두 로컬 수정까지 포함한 디스크의 Agent와 Scout를 참조한다. 다른 PC에서 공개된 변경을 받으려면 상위 폴더에서 `git -C OneStep pull --ff-only`를 실행한다. 다른 프로젝트에 복사된 구역은 별도 갱신한다.

## 프로젝트 점검과 갱신

새 연결은 `~/.onestep/projects.json` 또는 `ONESTEP_HOME` 아래의 개인 목록에 기록한다. 기기별 파일은 비공개로 둔다. 기존 연결은 루트마다 `--track`을 한 번 적용한다. 대상에 설치하지 않고 현재 연결을 검증한다. 명시적으로 등록한 목록만 사용하며 드라이브를 탐색하지 않는다. 폐기한 루트는 로컬 JSON 객체에서 해당 항목을 제거한다.

```sh
python3 link_project.py --track "/path/to/existing-project"
python3 link_project.py --list
python3 link_project.py --doctor
python3 link_project.py --check-all
python3 link_project.py --update-all
python3 link_project.py --check-all
```

진단 명령은 호스트 등록과 로컬 Python 지원을 표시한다. 두 검사는 오래되거나 충돌한 연결을 0이 아닌 종료 코드로 알린다. 일괄 갱신은 공유 연결의 이전 배포본과 정확히 일치하는 구역만 교체한다. 개인 연결, 직접 참조, 정션, 사용자 문구나 사라진 파일은 다시 쓰지 않는다. 한 프로젝트의 오류가 다른 곳의 검사를 막지 않는다. 파일 단위로 교체하며 재설정 전에 예외를 검토한다.

## 호스트별 동작

Gemini CLI의 `onestep-personal` 확장은 세션 시작 때 등록된 Python과 연결 도구를 쓴다. 가장 가까운 Git 경계까지 상위 폴더를 확인하며 Git 밖의 공유 구역도 인식한다. 개인 표시가 우선한다. Agent와 Scout를 불러오고 `GEMINI.md`가 루트 `AGENTS.md`를 직접 가리키면 그 파일도 포함한다. 다른 링크는 필요할 때 따라간다. 연결되지 않은 곳에서는 맥락을 제공하지 않는다. 확장이나 훅을 꺼 두면 이 기능이 작동하지 않는다.

웹 세션은 허용된 GitHub 연결을 쓰거나 [휴대용 사본](../portable/README.md)을 갱신한다. 호스트별 호출 계약 확인은 [개발 비교](examples/development/agent-parity/README.md)를 참조한다.
