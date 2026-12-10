# Windows Desktop에서 독립 Codex CLI 실행

Desktop 셸에서 새 Codex 프로세스를 시작할 때 다음을 사용한다.

```powershell
python C:/Projects/OneStep/tools/codex_cli.py exec -C C:/Projects/OneStep --sandbox read-only "프로젝트 지침을 리뷰해줘."
```

일반 Codex 인수는 그대로 전달된다. 로컬 수정에는 `--sandbox workspace-write`를 사용한다. 대화형 실행도 전달하지만 검증 범위는 `exec`다. Python 3.8 이상, Node.js, PATH에 등록된 npm `@openai/codex`가 필요하다. 도구는 설치·로그인·업데이트·설정 변경을 하지 않는다. 작업 디렉터리, 표준 입출력, 종료 코드, 샌드박스와 승인 설정을 보존하며 `-C`로 프로젝트를 선택한다.

## 확인된 실행 경계

2026-11-30에 npm Codex 0.163.0이 Desktop의 `CODEX_WINDOWS_REGISTERED_CORE=1`을 상속했다. 도구 프로세스는 `registered Core launch requires an installed app`으로 실패했다. 앱의 0.171.0-alpha.13.2 바이너리로 바꾸기만 하면 `app runtime provisioning service is unavailable; refusing helper fallback`으로 실패했다.

[공식 Windows 샌드박스 소스](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/src/app_package.rs)에서 이 플래그가 앱 식별자를 요구하는 등록 패키지 실행기를 선택함을 확인했다. 프로세스 권한 부여 플래그는 아니다. 동일 npm 바이너리와 읽기 전용 샌드박스를 유지하면서 자식 환경의 선택값만 제외한 통제 실험에서는 셸 명령이 실행됐다.

도구는 PATH shim 옆의 npm 패키지를 찾아 식별 정보를 확인하고 Node로 JavaScript 진입점을 직접 실행한다. Windows에서는 자식 환경의 `CODEX_WINDOWS_REGISTERED_CORE`만 제외한다. 부모 환경과 샌드박스·승인 정책은 보존한다. 의존성이 없으면 오류를 보고하며 앱 바이너리나 샌드박스 없는 실행으로 전환하지 않는다.

원래 `codex` shim과 Desktop 설치는 변경하지 않았다. 문제가 발생하는 중첩 실행에는 이 도구를 사용한다. 이 수정은 관찰된 경계에 한정된 우회 방법이며 앱 프로비저닝 서비스 자체를 복구한 것은 아니다. 선택값을 상속하지 않는 터미널에서는 필요하지 않을 수 있다. 다른 실행 파일·별칭 오류는 별도로 다뤄야 한다.

## 검증

```powershell
python -m unittest discover -s tools -v
python tools/codex_cli.py --version
```

테스트는 탐색, 의존성 누락, 자식 환경만의 변경을 확인한다. 실제 자식 프로세스가 리터럴 인수·한글 표준 입력·작업 디렉터리·정책을 받고 표준 출력·오류 및 0이 아닌 종료 코드를 보존하는지도 확인한다. 실제 OneStep 진입과 지식 적용을 새 세션에서 확인하는 방법은 [워크플로 절차](../skills/vegabond-knowledge/tests/workflow/README.kr.md)를 참고한다.

## 샌드박스 안의 Python과 PyYAML

이 호스트의 상속 PATH에는 사용자 Local Programs 폴더의 Python 3.12가 있었지만 읽기 전용 Codex 샌드박스에서는 절대 경로로도 실행할 수 없었다. 별도로 설치된 Python 3.11.16은 실행 가능했으나 PyYAML이 없었다. 부모 셸에서 Python을 찾는 것만으로는 도우미 준비 상태를 입증할 수 없다.

샌드박스에서 실행 가능한 인터프리터와 `tools/requirements-codex.txt`의 고정 의존성으로 `.cache/onestep/python` 전용 가상환경을 준비했다. 이 로컬 디렉터리는 Git에서 제외된다. 다른 체크아웃에서는 실제 Codex 샌드박스 안에서 인터프리터를 먼저 검증하고, 설치가 허용된 셸에서 다음을 실행한다.

```powershell
$pythonForSandbox = '<샌드박스에서 검증한 Python 3.9 이상 실행 파일의 절대 경로>'
& $pythonForSandbox -m venv .cache/onestep/python
& ./.cache/onestep/python/Scripts/python.exe -m pip install --only-binary=:all: -r tools/requirements-codex.txt
```

실행 도구는 기존 환경에서 격리된 Python/PyYAML 파싱 검사를 수행하고, 자식 PATH 앞에 해당 `Scripts` 디렉터리(POSIX는 `bin`)를 추가한다. 기존 PATH 항목과 권한 설정은 보존한다. 불완전한 환경이나 import 실패는 다른 Python을 조용히 선택하지 않고 오류로 보고한다. 환경이 없으면 일반 Codex 실행은 유지되지만 검색 도우미 준비 상태를 보장하지 않는다. 시작 시 설치하지 않으며 전역 PATH, Python, ACL, Codex 설정을 변경하지 않는다.

이 환경의 위치는 작업의 `-C` 디렉터리가 아닌 실행 도구의 체크아웃을 기준으로 한다. 연결·합성 프로젝트도 같은 의존성 환경을 사용하면서 도우미의 `--project .`로 자신의 저장소를 선택한다. Windows 가상환경은 기반 인터프리터에 계속 의존하므로 설치 위치가 바뀌면 다시 만들어야 한다. 설치 후 샌드박스 안에서 `python` 탐색과 실제 도우미 호출을 검증한다. 부모 측 import 검사만으로는 충분하지 않다.

[도우미 런타임 후속 검증](../skills/vegabond-knowledge/tests/workflow/helper-results.kr.md)은 원문 검색 대체 없이 실제 도우미를 사용한 새 세션을 기록한다.
