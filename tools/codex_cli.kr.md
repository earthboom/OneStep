# Windows Desktop에서 독립 Codex CLI 실행하기

Desktop 셸에서 다른 Codex 프로세스를 시작할 때 다음과 같이 실행한다.

```powershell
python C:/Projects/OneStep/tools/codex_cli.py exec -C C:/Projects/OneStep --sandbox read-only "Review the project instructions."
```

일반 Codex 인수는 그대로 전달한다. 로컬 편집은 `--sandbox workspace-write`를 쓴다. 대화형 실행도 전달하며 검증 범위는 `exec`다. Python 3.8 이상, Node.js와 npm `@openai/codex`가 PATH에 필요하다. 실행기는 설치, 로그인, 업데이트, 설정 변경을 하지 않는다. 작업 디렉터리, 표준 입출력, 종료 코드, 샌드박스와 승인 설정을 보존한다. `-C`로 프로젝트를 선택한다.

## 확인된 문제 범위

2026년 11월 30일 npm Codex 0.163.0이 Desktop의 `CODEX_WINDOWS_REGISTERED_CORE=1`을 상속하자 도구 프로세스에서 `registered Core launch requires an installed app` 오류가 났다. 패키지에 들어 있는 0.171.0-alpha.13.2 실행 파일로 바꾸자 `app runtime provisioning service is unavailable; refusing helper fallback` 오류가 났다.

[Windows 샌드박스 공식 소스](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/src/app_package.rs)에 따르면 이 플래그는 앱의 신원이 필요한 등록 패키지 실행기를 선택한다. 프로세스에 권한을 주지는 않는다. 같은 npm 실행 파일과 읽기 전용 샌드박스를 유지한 채 자식 환경에서 해당 선택자만 제외한 실험에서 셸 명령이 성공했다.

실행기는 PATH의 실행 연결 파일 옆에서 npm 패키지를 찾아 확인하고 Node로 JavaScript 진입점을 직접 실행한다. Windows에서는 자식 환경에서 `CODEX_WINDOWS_REGISTERED_CORE`를 제외한다. 부모, 샌드박스와 승인 정책을 유지한다. 의존성이 없으면 오류를 알린다. 앱 실행 파일이나 샌드박스가 없는 모드로 전환하지 않는다.

## 샌드박스 안의 Python과 PyYAML

Windows 검색 환경을 준비했거나 Python 또는 Desktop을 업데이트했다면 전체 OneStep 체크아웃에서 다음 명령을 실행한다.

```powershell
python -B tools/check_search_runtime.py
```

[검사 도구](check_search_runtime.py)는 현재 Python으로 실행기를 시작하고 읽기 전용 Codex 샌드박스를 요청한 뒤 에이전트처럼 PowerShell에서 `python`을 찾는다. 선택된 실행 파일을 확인하고 영어와 한국어 질문에 대해 `--no-cache`로 지식과 문제 기록을 확인한다. 성공하면 `"ok": true`와 결과 네 페이지가 보고된다. 이 선택 검사는 전체 저장소와 npm CLI의 Windows 샌드박스 명령이 필요하다. 모델을 호출하거나 프로그램을 설치하지 않는다.

Windows에서는 체크아웃의 `.cache/onestep/python-win`이 있으면 우선 선택한다. 없으면 다른 플랫폼과 마찬가지로 `.cache/onestep/python`을 쓴다. 준비된 환경이 없어도 일반 CLI를 쓸 수 있다. 선택된 환경이 불완전하거나 격리 모드 PyYAML 파싱이 실패하면 실행을 중단한다. 해당 환경을 고친 후 다시 실행한다. 실행기는 자식 PATH 맨 앞에만 Scripts 디렉터리(POSIX는 bin)를 추가한다. 준비된 Windows 환경을 선택한 경우 부모 uv 인터프리터가 가상환경의 기본 Python을 덮어쓰지 않도록 자식의 `PYTHONHOME`을 제거한다. `--project .`로 조회하는 저장소는 `-C`로 지정한 작업 프로젝트의 것이다.

### Windows 환경 준비

제한된 셸에서 실제로 실행할 수 있는 신뢰할 수 있는 Python 3.9 이상을 선택한다. 예를 들어 패키지 런타임의 PowerShell을 쓰는 Desktop 셸에서는 같은 패키지에 Python이 있는지 확인할 수 있다. 다른 경우에는 신뢰할 수 있는 설치본의 절대 경로를 지정한다. 체크아웃 루트에서 권한이 있는 셸로 다음 명령을 실행한다. 새 대상 폴더를 사용하며 교체 환경을 검증할 때까지 기존 환경을 보존한다.

```powershell
$dependencies = Split-Path (Split-Path (Split-Path (Get-Command pwsh).Source))
$base = Join-Path $dependencies 'python/python.exe'
if (!(Test-Path -LiteralPath $base -PathType Leaf)) { throw 'Select an installed Python executable' }
python -B tools/codex_cli.py sandbox -c 'sandbox_mode="read-only"' -- $base -I -B -c "import sys, venv; print(sys.version)"
if ($LASTEXITCODE) { throw 'Base Python unavailable inside sandbox' }
$envDir = '.cache/onestep/python-win'
if (Test-Path -LiteralPath $envDir) { throw 'Choose a fresh destination before setup' }
& $base -I -B -m venv --without-pip $envDir
if ($LASTEXITCODE) { throw 'venv creation failed' }
$exe = Join-Path $envDir 'Scripts/python.exe'
uv pip install --offline --link-mode copy --only-binary=:all: --python $exe -r tools/requirements-codex.txt
if ($LASTEXITCODE) { throw 'Check the pinned wheel is cached for this Python' }
python -B tools/check_search_runtime.py
```

오프라인 예제에는 uv와 캐시에 있는 휠이 필요하다. 패키지 접근 권한이 있다면 pip를 포함한 표준 `venv`를 만들고 그 안에서 [고정 의존성](requirements-codex.txt)을 바이너리로 설치할 수도 있다. 가상환경을 쓰는 동안 기본 Python 설치를 유지한다. 버전별 Desktop 패키지는 업데이트 중 위치가 달라질 수 있다. 기본 설치본이 사라지면 검증된 Python으로 새 가상환경을 만들고 다시 확인한다.

### 오류 구분

- 실행기가 기본 Python을 시작하지 못하면 Python과 검색 도구에서 진단할 수 없다. 샌드박스 내부에서 기본 Python을 확인한다. 부모 셸의 가져오기가 성공해도 자식에서는 실패할 수 있다.
- Python은 시작하지만 `yaml`을 읽지 못하면 접근할 수 없는 캐시와 파일이 연결됐는지 확인한다. 프로젝트 가상환경에 독립 복사본을 설치한다. 모듈 누락과 접근 거부를 구분한다.
- 실행기를 거치지 않는 셸에서는 원래 PATH를 유지한다. 그곳에서 검색하려면 준비한 인터프리터를 직접 지정한다. 예를 들어 `& ./.cache/onestep/python-win/Scripts/python.exe -B skills/vegabond-knowledge/scripts/search.py search --project . --store each --brief --query "agent instructions audit" --no-cache`를 사용한다.
- 전역 PATH, 시스템 Python, 접근 제어 목록, Codex 설정, 샌드박스, 승인 정책은 그대로 둔다. 이 실행기는 Desktop 자체의 프로세스 준비 오류를 고칠 수 없다. 필수 검색이 실패하면 알리고 허용된 원본 색인과 상세 문서를 사용한다.

## 검증

```powershell
python -B -m unittest discover -s tools -v
python -B tools/codex_cli.py --version
python -B tools/check_search_runtime.py
```

[작업 흐름 평가 절차](../skills/vegabond-knowledge/tests/workflow/README.md)는 독립된 새 에이전트 세션을 다룬다. 관찰 결과와 한계는 [기존 검색 도구 검사](../skills/vegabond-knowledge/tests/workflow/helper-results.md)와 [Windows 실행 환경 재검증](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md)에서 확인한다.
