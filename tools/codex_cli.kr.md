# Windows Desktop에서 별도 Codex CLI 실행

Desktop의 셸에서 별도 Codex 프로세스를 시작할 때 사용한다.

```powershell
python C:/Projects/OneStep/tools/codex_cli.py exec -C C:/Projects/OneStep --sandbox read-only "프로젝트 지침을 검토해줘."
```

일반 Codex 인수는 그대로 전달한다. 로컬 수정에는 `--sandbox workspace-write`를 사용한다. 대화형 실행도 전달하지만 확인된 실행 범위는 `exec`다. Python 3.8 이상, Node.js, PATH의 npm `@openai/codex`가 필요하다. 설치·로그인·업데이트·설정 변경은 하지 않으며 현재 디렉터리, 표준 입출력, 종료 코드, 샌드박스·승인 설정을 보존한다. `-C`는 작업 프로젝트를 선택한다.

## 실행 경계

PATH shim 옆의 npm 패키지 신원을 확인한 뒤 Node로 JavaScript 진입점을 직접 시작한다. Windows에서는 자식 환경의 `CODEX_WINDOWS_REGISTERED_CORE`만 제외한다. 부모 환경과 샌드박스·승인 정책은 유지한다. 의존성이 없으면 오류를 내며 앱 바이너리나 샌드박스 없는 실행으로 대체하지 않는다.

## 샌드박스의 Python과 PyYAML

샌드박스에서 실행 가능한 Python으로 `.cache/onestep/python` 환경을 준비하고 `tools/requirements-codex.txt`의 고정 의존성을 설치한다. 이 로컬 런타임은 저장소와 함께 배포하지 않는다. 허가된 설정 셸에서 실행한다.

```powershell
$pythonForSandbox = '<확인한 Python 3.9 이상 실행 파일의 절대 경로>'
& $pythonForSandbox -m venv .cache/onestep/python
& ./.cache/onestep/python/Scripts/python.exe -m pip install --only-binary=:all: -r tools/requirements-codex.txt
```

도우미는 기존 환경에서 격리된 Python/PyYAML 파싱을 확인한 뒤 `Scripts` 디렉터리(POSIX는 `bin`)를 자식 PATH 앞에 붙인다. 기존 경로와 권한은 유지한다. 환경이 불완전하거나 import에 실패하면 오류를 내며 다른 Python으로 조용히 바꾸지 않는다. 환경이 없으면 일반 Codex 실행은 가능하지만 검색 도우미의 준비를 보장하지 않는다. 실행 시 설치하거나 전역 PATH·Python·ACL·Codex 설정을 바꾸지 않는다.

환경의 기준은 도우미 체크아웃이며 작업의 `-C` 디렉터리가 아니다. 연결된 프로젝트도 같은 런타임을 사용할 수 있지만 검색의 `--project .`는 작업 프로젝트의 저장소를 선택한다. Windows 가상환경은 기반 Python에 의존하므로 기반 설치를 옮기면 다시 만든다. 설정 후 실제 샌드박스에서 Python 경로와 검색 도우미 실행을 확인한다. 부모 프로세스의 import 확인만으로 준비를 판단할 수 없다.

원래 `codex` shim과 Desktop 설치는 바꾸지 않는다. 이 도우미는 해당 중첩 실행 경계를 위한 우회이며 앱 provisioning 서비스 자체의 수정은 아니다. 선택자를 상속하지 않는 터미널은 필요하지 않을 수 있고 다른 실행 파일·별칭 오류는 별도로 처리한다.
