# 여러 프로젝트에서 OneStep 폴더 하나 참조하기

## 다른 프로젝트 세션에서 말로 연결하기

OneStep을 clone한 뒤 해당 폴더에서 PC마다 한 번 `py -3 link_project.py --register`를 실행합니다. macOS·Linux에서는 `python3 link_project.py --register`를 씁니다. Codex·Claude Code·Gemini CLI의 개인 지침에 이 PC의 체크아웃 위치와 요청 처리 방법이 등록됩니다. 이후 원하는 프로젝트에서 **새 로컬 세션**을 열고 평소처럼 요청하세요.

- **“이 프로젝트를 OneStep에 연결하고 전투 시스템을 검토해줘.”** 에이전트가 현재 프로젝트를 연결하고 `--check`로 확인한 뒤 같은 세션에서 검토를 시작합니다. 다음 세션도 연결을 이어받습니다.
- **“이번 검토에만 OneStep 써줘.”** 에이전트가 공유 지침과 Scout를 읽어 현재 작업에 적용합니다. 프로젝트 설정은 바뀌지 않습니다.

`--register --check`로 개인 지침 등록을 확인할 수 있습니다. 체크아웃을 옮기면 새 위치에서 등록 명령을 다시 실행합니다. 이미 열려 있던 세션에서는 OneStep의 전체 경로와 원하는 작업을 함께 알려주면 바로 시작할 수 있습니다. 웹 채팅은 아래의 자료 연결 방식을 사용합니다.

PC마다 편한 폴더에 OneStep을 한 번 복제합니다. 게임·소설·문서 프로젝트마다 연결 명령을 한 번 실행합니다. 다음은 두 폴더의 상위 폴더에서 실행하는 Windows 예시입니다.

```powershell
git clone https://github.com/earthboom/OneStep.git OneStep
py -3 OneStep/link_project.py "내 게임"
py -3 OneStep/link_project.py "내 소설"
py -3 OneStep/link_project.py "내 게임" --check
```

macOS·Linux에서는 `py -3` 대신 `python3`를 씁니다. 대상 프로젝트는 이미 존재하는 폴더여야 하며, 다른 드라이브의 절대 경로도 지정할 수 있습니다. 연결 도구는 Python 3.8 이상과 표준 라이브러리를 사용합니다. 연결한 뒤 작업 프로젝트에서 새 AI 세션을 열고, OneStep 폴더를 읽을 수 있는지 확인합니다.

**자동 참조가 시작되는 지점**은 대상 프로젝트의 `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`입니다. 연결 명령이 기존 지침을 보존하면서 OneStep 블록을 추가하고, 내용이 있는 `AGENTS.override.md`에도 반영합니다. 도구의 지침 파일명을 직접 바꾼 경우에는 같은 블록을 그 파일에 추가합니다. 이전 ZIP의 기본 지침은 자동 전환합니다. 직접 수정해 둔 ZIP 지침은 새 블록과 충돌하는 경로를 편집기로 정리합니다.

새 작업을 받으면 AI는 공유 폴더에서 공통 지침과 Scout를 읽고 필요한 스킬을 선택합니다. 게임 작업에서는 현재 프로젝트 자료를 먼저 보고, 공유 폴더의 게임·코드 지식과 문제 기록을 조회합니다. 예를 들어 “보간이 끝났는데 컴포넌트 위치가 목표와 조금 달라. TVector::Equals 관련 문제 기록 ID와 이유를 찾아줘”라고 요청해 보세요. 읽은 파일과 답변에 `R-CODE-UE-TRANSFORM-TOLERANCE`가 있는지 확인할 수 있습니다. 작업 결과물과 프로젝트 고유 데이터는 해당 프로젝트에서 관리합니다.

**다른 PC**에서는 작업 프로젝트의 시작 지침 파일과 `.onestep/.gitignore`를 Git으로 공유합니다. PC별 경로인 `.onestep/checkout.local.json`은 Git에서 제외합니다. 작업 프로젝트 바로 옆에 `OneStep`이라는 이름으로 복제하면 시작 지침이 `../OneStep`을 찾습니다. 다른 위치에 받거나 OneStep 폴더를 옮겼다면 그 체크아웃에서 연결 명령을 다시 실행합니다. `--check`는 파일을 수정하지 않고 연결 상태를 검사합니다.

**갱신**할 때는 상위 폴더에서 `git -C OneStep pull --ff-only`를 한 번 실행합니다. 연결된 프로젝트들은 다음 새 세션에서 같은 폴더의 갱신본을 읽습니다. 현재 PC에서는 커밋 전 로컬 수정도 보이며, 다른 PC는 원격 저장소에 올라간 커밋을 받습니다.

**웹 채팅**에는 서비스가 읽을 수 있는 자료를 연결합니다. GitHub 접근을 지원하는 ChatGPT 환경에서는 저장소를 허용하고 프로젝트 지침에 이 저장소의 `agents/vegabond-agent.md`와 `skills/vegabond-scout/SKILL.md`를 읽도록 지정할 수 있습니다. ChatGPT 프로젝트나 Gemini Gem에 `portable/OneStep-Web.txt`를 올리는 경우에는 업데이트할 때 파일을 교체합니다. [웹 설정](../portable/README.kr.md) · [ChatGPT의 GitHub 접근 안내](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt)

## Git 작업 트리에 개인용으로 연결하기

OneStep 체크아웃에서 다음을 실행한다. 첫 줄은 최초 설정이나 기존 사용자 등록을 갱신할 때 사용한다.

```sh
python3 link_project.py --register
python3 link_project.py "/path/to/team-project" --local
python3 link_project.py "/path/to/team-project" --local --check
```

등록 명령은 Codex·Claude Code·Gemini CLI의 사용자 지침을 갱신한다. 개인 연결은 `git rev-parse --absolute-git-dir`가 반환하는 해당 작업 트리의 비공개 Git 디렉터리에 `onestep-local.json`을 저장한다. 팀 지침 및 기존 편집과 Git 인덱스는 보존된다. 새 세션은 사용자 지침을 통해 이 파일에서 체크아웃을 찾고 프로젝트 지침과 함께 에이전트·Scout를 읽는다. 별도 작업 트리와 새 복제본은 각각 연결한다.

“이 프로젝트에 개인용으로 연결해줘”라고 요청하면 에이전트가 `--local`을 쓴다. 프로젝트가 팀 지침 수정을 제한하거나, 범위를 지정하지 않은 연결 요청이 Git 추적 중인 팀 지침을 바꾸게 될 때도 개인용을 택한다. 새 프로젝트에서 CLI를 직접 호출하면 `--local`을 붙여 개인용을 선택한다. 일반 `--check`는 기존 개인 연결을 감지한다. `--local --check`는 개인 연결을 명시적으로 검사하고 시작 규칙이 있는 사용자 지침 파일을 표시한다. 체크아웃을 옮기면 새 위치의 연결 도구로 `--local`을 다시 실행한다. 개인 연결을 해제하려면 해당 Git 디렉터리의 `onestep-local.json`만 제거한다. 기존 팀 설정이 있으면 이후 그 설정이 적용된다.
연결 및 검사 결과는 준비된 호스트와 시작 규칙이 빠진 호스트를 이름으로 표시한다. 세 제품의 사용자 등록을 모두 확인하려면 `--register --check`를 사용한다. 같은 체크아웃을 가리키는 팀 연결은 개인 연결과 함께 사용할 수 있다. 관리 중인 팀 지침이 다른 체크아웃이나 휴대용 키트를 가리키면 도구가 충돌을 보고하고 개인 설정을 쓰기 전에 멈춘다.

## Gemini CLI 새 세션과 개인 연결

OneStep 체크아웃에서 `python link_project.py --register`를 실행하면 Gemini 사용자 확장 `onestep-personal`도 설치된다. 이전 버전으로 등록한 PC는 한 번 갱신한다. 기존 작업 트리의 개인 연결은 갱신 후 그대로 사용한다.

개인 연결된 프로젝트에서 평소처럼 `gemini`를 실행한다. 세션 시작 훅이 작업 트리의 비공개 연결을 확인하고, 연결된 체크아웃의 최신 `agents/vegabond-agent.md`와 `skills/vegabond-scout/SKILL.md`를 읽어 팀 지침과 함께 첫 모델 입력에 담는다. 두 문서에는 Git 제외 예외나 `--include-directories` 옵션이 필요하지 않다. 미연결 작업 트리에는 개인 지침이 추가되지 않는다. 이 기능은 등록 시의 Python 3.8 이상 인터프리터와 연결 도구를 사용하며, Gemini에서 훅이나 확장을 비활성화하면 실행되지 않는다.

**Gemini CLI에서 기존 공유 연결 사용하기.** PC에 등록된 OneStep 체크아웃의 링커를 갱신한 뒤 새 Gemini 세션을 열면 된다. 시작 훅은 프로젝트의 `GEMINI.md`에 있는 OneStep 블록을 확인하고 `.onestep/checkout.local.json`이 가리키는 체크아웃에서 에이전트와 Scout 지침을 읽는다. 경로 파일이 없으면 프로젝트 옆의 `../OneStep`을 사용한다. Git이 없는 프로젝트에서도 팀의 Gemini 지침과 함께 로드되며, 프로젝트를 다시 연결할 필요가 없다. 하위 폴더에서 시작하면 상위 폴더를 탐색하되 가장 가까운 Git 루트에서 멈춘다. 같은 프로젝트 루트에 개인 연결 표식도 있으면 개인 연결을 우선한다.

공유 연결과 개인 연결 모두 프로젝트의 `GEMINI.md`가 루트의 `AGENTS.md`를 `[팀 지침](AGENTS.md)` 또는 `[팀 지침](./AGENTS.md)`처럼 직접 링크하면 시작 훅이 첫 모델 요청에 `AGENTS.md` 본문 전체를 포함한다. 그 안에서 참조하는 다른 문서는 작업에 필요할 때 읽는다.

Claude Code와 Codex가 같은 호출자의 요구를 충족하는 변경을 내는지 평가하려면 [개발 품질 비교 절차](examples/development/agent-parity/README.kr.md)를 참고한다. 국소 수정, 상태 소유권을 결정하는 과제, 첫 제출에 이어지는 후속 변경을 제공한다.
