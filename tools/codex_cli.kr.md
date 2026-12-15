# Windows Desktop에서 별도 Codex CLI 실행

Desktop 셸에서 Codex를 추가 실행할 때 다음 명령을 사용한다.

```powershell
python C:/Projects/OneStep/tools/codex_cli.py exec -C C:/Projects/OneStep --sandbox read-only "Review the project instructions."
```

일반 Codex 인수는 그대로 전달된다. 로컬 편집에는 `--sandbox workspace-write`를 사용한다. 대화형 실행도 전달하며 검증 범위는 `exec`이다. Python 3.8 이상, Node.js, PATH에 등록된 npm `@openai/codex`가 필요하다. 실행기는 설치, 로그인, 업데이트나 설정 변경을 하지 않는다. 작업 폴더와 표준 입출력, 종료 코드, 샌드박스, 승인 설정을 유지하며 `-C`로 프로젝트를 지정한다.

## 확인한 원인과 범위

2026-11-30에 npm Codex 0.163.0이 Desktop의 `CODEX_WINDOWS_REGISTERED_CORE=1`을 상속했다. 도구 실행에 등록된 앱이 필요하다는 오류가 발생했다. 패키지의 0.171.0-alpha.13.2 바이너리로 대체하자 앱 런타임 프로비저닝 서비스를 쓸 수 없어 대체 실행이 거부됐다.

[공식 Windows 샌드박스 소스](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/src/app_package.rs)에 따르면 이 플래그는 앱 식별이 필요한 실행기를 선택한다. 권한 부여에는 관여하지 않는다. 같은 npm 바이너리와 읽기 전용 샌드박스에서 자식 환경의 선택 플래그만 빼고 셸 명령 실행에 성공했다.

실행기는 PATH의 진입점 옆 npm 패키지를 확인하고 Node로 자바스크립트 진입점을 직접 실행한다. Windows 자식 환경에서만 `CODEX_WINDOWS_REGISTERED_CORE`를 제외한다. 부모와 샌드박스 및 승인 정책은 유지한다. 의존성이 없으면 오류를 보고하며 앱 바이너리나 샌드박스 밖으로 전환하지 않는다.

## 샌드박스에서 Python과 PyYAML 확인

Windows에서 설치 후 또는 Python이나 Desktop 업데이트 후 전체 OneStep 저장소 루트에서 실행한다.

```powershell
python -B tools/check_search_runtime.py
```

[확인 도구](check_search_runtime.py)는 현재 Python으로 실행기를 호출하고 읽기 전용 Codex 샌드박스의 PowerShell에서 에이전트와 같은 방식으로 `python`을 찾는다. 선택한 실행 파일과 한영 질의의 지식·기록 검색을 `--no-cache`로 확인한다. 성공하면 `"ok": true`와 네 페이지를 보고한다. 전체 저장소와 npm CLI의 Windows 샌드박스 명령이 필요하다. 기본 확인은 모델을 실행하거나 설치하지 않는다.

Windows에서는 `.cache/onestep/python-win`이 있으면 우선 사용한다. 없거나 다른 플랫폼이면 `.cache/onestep/python`을 사용한다. 환경이 없으면 일반 CLI를 사용할 수 있다. 선택한 환경이 불완전하거나 격리된 PyYAML 검사가 실패하면 실행을 중단한다. 자식 PATH 앞에 Scripts 디렉터리(POSIX에서는 bin)를 추가한다. Windows에서 준비된 환경을 쓰면 부모의 `PYTHONHOME`과 `PYTHONPATH`가 인터프리터나 모듈을 덮어쓰지 않도록 자식에서 제외한다. 검색 시 `--project .`의 저장소는 `-C`로 선택한 프로젝트에 속한다.

### Windows 환경 준비 및 복구

업데이트 후 `Scripts/python.exe`가 남아 있어도 `pyvenv.cfg`가 가리키는 기반 Python이 사라질 수 있다. 별도 Python으로 먼저 위 검사를 실행한다. 환경이 없거나 손상된 경우 이 가상환경을 사용하는 작업을 종료하고 다음 명령을 저장소 루트에서 실행한다. 신뢰하는 Desktop PowerShell과 함께 제공되는 Python, uv, 미리 캐시한 [고정 버전 휠](requirements-codex.txt)이 필요하다. PowerShell 설치 위치가 다르면 신뢰하는 Python 3.9 이상 실행 파일의 절대 경로를 직접 지정한다.

```powershell
$dependencies = Split-Path (Split-Path (Split-Path (Get-Command pwsh -ErrorAction Stop).Source))
$base = Join-Path $dependencies 'python/python.exe'
if (!(Test-Path -LiteralPath $base -PathType Leaf)) { throw 'Select a trusted base Python executable' }
python -B tools/check_search_runtime.py --repair $base
if ($LASTEXITCODE) { throw 'Search runtime repair failed' }
```

`--repair`를 지정할 때만 환경을 준비한다. 기존 가상환경에 의존하지 않고 읽기 전용 샌드박스로 기반 Python을 확인한다. 이전 환경은 `.cache/onestep`의 `python-win.backup-<id>`에 보존한다. 최종 위치에 표준 가상환경을 만들고 캐시된 휠을 오프라인 복사 방식으로 설치한 뒤 실행기를 통해 양쪽 저장소를 확인한다. 실패하면 미완성 환경을 `python-win.failed-<id>`에 보존하고 가능하면 이전 디렉터리를 복원한다. 기존 환경의 결함은 그대로 남을 수 있다. `pyvenv.cfg`가 없는 다른 디렉터리를 교체하지 않는다.

강제 종료나 파일 잠금이 있었다면 복구 작업이 끝났는지 확인하고 `python-win.repair.lock`의 작업 ID를 확인한다. 미완성 디렉터리를 보존하고 같은 ID의 백업을 원래 위치에 복원한 뒤 남은 잠금을 해제한다. 다시 검사한다. 환경을 쓰는 동안 기반 Python을 유지한다.

### 오류 구분

- 기반 인터프리터를 시작할 수 없으면 샌드박스 안에서 확인한다. 부모 환경에서 모듈을 가져올 수 있어도 자식에서는 실패할 수 있다.
- Python 실행 후 `yaml`을 읽지 못하면 접근할 수 없는 캐시로 연결된 파일인지 확인한다. 모듈 누락과 권한 문제를 구분하고 독립 복사본으로 설치한다.
- 실행기 외부 셸의 PATH는 유지된다. 직접 검색할 때는 `& ./.cache/onestep/python-win/Scripts/python.exe -B skills/vegabond-knowledge/scripts/search.py search --project . --store each --brief --query "agent instructions audit" --no-cache`처럼 준비한 실행 파일을 지정한다.
- 전역 PATH, 시스템 Python, 접근 제어, Codex 설정, 샌드박스, 승인을 바꾸지 않는다. Desktop 자체의 프로세스 생성 문제는 별도로 다뤄야 한다. 검색 실패를 알리고 허용된 영문 색인과 원문으로 대체한다.

## 검증

```powershell
python -B -m unittest discover -s tools -p test_codex_cli.py -v
python -B tools/codex_cli.py --version
python -B tools/check_search_runtime.py
```

새 에이전트 세션은 [실험 절차](../skills/vegabond-knowledge/tests/workflow/README.md)를 참고한다. 관측 결과와 한계는 [최초 검사](../skills/vegabond-knowledge/tests/workflow/helper-results.md)와 [Windows에서 재실행한 기록](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md)에 있다.
