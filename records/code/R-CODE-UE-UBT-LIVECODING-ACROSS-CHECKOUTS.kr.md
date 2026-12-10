---
id: R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS
title: 빌드하는 프로젝트를 연 에디터가 없는데도 Unreal 빌드가 Live Coding 때문에 거부됐다
summary: UnrealBuildTool은 프로젝트가 아니라 에디터 실행 파일 경로로 만든 이름 있는 뮤텍스를 검사한다. 그래서 같은 엔진을 쓰는 다른 체크아웃의 에디터가 Live Coding을 켜고 있으면 그 엔진의 모든 프로젝트 빌드가 막힌다. 그 에디터를 닫거나, -Module과 -NoHotReloadFromIDE로 프로젝트 자체 모듈만 빌드해 실행 중인 에디터의 바이너리를 건드리지 않는다.
kind: error
scope: 여러 프로젝트 체크아웃이 엔진 설치본 또는 소스 빌드 하나를 함께 쓰는 Windows의 UnrealBuildTool
keywords: [UnrealBuildTool, UBT, GetLastError=127, procedure not found, stale module binaries, Live Coding, LiveCoding, "Unable to build while Live Coding is active", named mutex, "Global\LiveCoding_", HotReload.cs, "-NoHotReloadFromIDE", bAllowHotReloadFromIDE, "-Module", shared engine, multiple checkouts, Build.bat, OtherCompilationError, Missing import]
status: resolved
checked_at: 2026-12-08
context:
  engine: "Unreal Engine 5.8 source build"
  platform: Windows 11
trigger: 같은 엔진을 쓰는 다른 프로젝트 체크아웃의 에디터가 Live Coding을 켠 채 실행 중일 때 명령줄에서 에디터 타깃을 빌드한다
symptom: "대상 체크아웃을 연 에디터가 없는데도 UBT가 \"Unable to build while Live Coding is active\"(Result: Failed (OtherCompilationError), 종료 코드 6)로 멈춘다"
cause_status: confirmed
prevention: 명령줄 에디터 빌드 전에 같은 프로젝트가 아니라 같은 엔진 실행 파일로 시작한 에디터 프로세스를 나열한다. 내 것이 아닌 에디터가 실행 중이면 전체 빌드를 시작하지 않는다. 가장 최근 전체 빌드 이후 소스가 바뀐 모든 프로젝트 모듈과 프로젝트 플러그인 모듈을 -Module로 지정하고 -NoHotReloadFromIDE를 붙여 빌드한다
prevention_status: verified
---

## 기대와 관찰

한 체크아웃에서 코드만 바꾼 에디터 빌드를 시작했다. 그 체크아웃을 연 에디터는 없었다. 기대: 정상 빌드. 관찰: UBT가 `Unable to build while Live Coding is active`와 `Result: Failed (OtherCompilationError)`로 거부했다. 같은 엔진 빌드를 쓰는 같은 게임의 두 번째 체크아웃에서 에디터 프로세스가 실행 중이었다.

2026-11-27 재발: 다른 체크아웃과 작업에서 같은 거부가 났다. 같은 날 이 체크아웃의 빌드가 한 번 성공한 뒤 다른 체크아웃의 에디터가 시작됐다. 제안된 빌드 전 프로세스 점검을 빌드 전에 하지 않았고(실행하지 않음), 그래서 거부가 첫 신호였다.

2026-11-30 재발: 엔진을 함께 쓰는 체크아웃의 세 번째 작업에서 같은 거부(종료 코드 6)가 났다. 빌드 전에 프로세스 점검을 했지만, 엔진 실행 파일이 아니라 빌드하는 체크아웃의 경로로 에디터 프로세스를 걸러서 다른 체크아웃의 에디터를 놓쳤다. 기록된 점검을 적힌 대로 하지 않았고, 실제로 돈 것은 더 좁은 점검이었다.

2026-11-30 두 번째 재발, 다른 작업: 같은 작업 안에서(브랜치 전환 점검 중) 다른 체크아웃의 에디터를 이미 봤지만, 기록된 빌드 전 점검을 빌드 전에 하지 않았고(실행하지 않음) 빌드가 종료 코드 6으로 거부됐다. 이어 모듈을 제한한 재빌드는 성공했지만, 뒤이은 헤드리스 테스트 실행이 게임 모듈을 불러오지 못했다: `Missing import: UnrealEditor-<plugin module>.dll`. 게임 모듈이 `-Module`이 빌드하지 않은 플러그인 모듈을 가져다 쓰는데, 이 체크아웃에는 그 모듈의 이전 바이너리가 없었다.

2026-12-08 재발, 같은 체크아웃의 다른 작업: 빌드 전 점검을 적힌 대로(이미지 이름으로) 했고 다른 체크아웃의 에디터와 Live Coding 콘솔이 보였지만, 그래도 전체 타깃 빌드를 시작해 종료 코드 6으로 거부됐다(실행했지만 결과대로 행동하지 않음). 이어 게임 모듈만 제한한 빌드는 성공했지만 헤드리스 에디터가 그 모듈을 불러오지 못했다: `Failed to load ... (GetLastError=127)`(프로시저를 찾을 수 없음), 이어서 그 모듈에 기대는 모듈들에서 게임 모듈의 `Missing import`. 작업 브랜치를 더 새로운 기준에서 만들었기 때문에 다른 프로젝트 모듈과 프로젝트 플러그인 모듈은 소스가 바뀌었는데 바이너리는 이전 전체 빌드의 오래된 것이었다. 다시 빌드한 게임 모듈은 그 모듈들에 아직 없는 내보내기 심볼이 필요했다.

## 원인과 해결

UBT 소스로 확인: Live Coding 점검은 `Global\LiveCoding_` 뒤에 에디터 실행 파일 경로를 붙인 이름의 뮤텍스를 연다. 이름에 프로젝트 경로가 없으므로 그 엔진 실행 파일의 Live Coding 세션이면 무엇이든 맞는다. 2026-11-24에는 다른 체크아웃의 에디터를 닫자 뮤텍스가 풀리고 같은 빌드가 성공했다.

이 점검은 IDE에서 핫 리로드를 허용할 때(`bAllowHotReloadFromIDE`, 명령줄 플래그 `-NoHotReloadFromIDE`로 끔)만 돈다. 2026-11-27에는 다른 에디터가 다른 사람의 작업이라 닫을 수 없었다. `-Module=<the project's game module> -NoHotReloadFromIDE`로 다시 빌드했다. 그러자 UBT는 그 모듈만 컴파일해 빌드하는 체크아웃 자체의 `Binaries` 폴더에 링크했고, 다른 에디터가 불러온 파일은 하나도 쓰지 않았다.

2026-12-08에는 다시 빌드할 모듈을 이렇게 골랐다: 가장 오래된 낡은 바이너리의 시각 이후 커밋이 있는 프로젝트 `Source`와 `Plugins` 아래 소스 폴더를 나열하고(`git log --since=<time> --name-only -- Plugins Source`), 폴더마다 모듈 이름으로 옮겼다. 빌드 한 번에 열 개 모듈을 `-Module`을 반복해 지정하고 `-NoHotReloadFromIDE`를 붙였다. 그 모듈 DLL만 링크했고, 그 뒤 에디터가 게임 모듈을 불러와 테스트를 돌렸다.

## 재확인과 예방

2026-11-24에는 다른 에디터가 닫힌 뒤 빌드가 성공했다.

2026-11-27에는 거부 뒤에 안전장치를 돌렸다:

- 이미지 이름(`UnrealEditor*`, `LiveCodingConsole*`)으로 거른 프로세스 목록에 명령줄이 다른 체크아웃의 프로젝트 파일을 가리키는 에디터 하나와 Live Coding 콘솔이 보였다. 이것으로 원인을 찾았다.
- 모듈을 제한한 우회 빌드가 두 번 성공했다. 로그에는 그 모듈의 컴파일 작업과 그 모듈 `.lib`, `.dll`의 링크만 있었고, 엔진 모듈은 링크되지 않았다.
- 다른 에디터 프로세스는 두 빌드 뒤에도 같은 프로세스 ID와 시작 시각을 유지했다.

2026-11-30에는 헤더를 include 하는 모듈(게임 모듈과 에디터 모듈 하나)을 먼저 나열한 뒤 모듈을 제한한 우회 빌드를 다시 돌렸다. 종료 코드 0으로 성공했고, 로그에는 그 모듈들의 컴파일 작업과 링크만 있었다. 이 빌드가 시작되기 전에 다른 에디터는 이미 종료돼 있었으므로, 이 실행은 Live Coding이 켜진 동안 우회가 동작함을 보여 주지 않는다. 그 변경에 대해 모듈을 제한한 빌드가 빠짐없다는 것만 보여 준다.

한계:

- `-Module`은 지정한 모듈만 빌드한다. 바뀐 헤더를 include 하는 다른 프로젝트 모듈은 다시 빌드되지 않는다. include 하는 모듈을 먼저 나열하고 그 모듈도 빌드하거나, 다른 에디터가 닫히기를 기다린다.
- 엔진 자체가 오래됐으면 전체 타깃 빌드는 다른 에디터가 불러온 엔진 바이너리를 다시 링크한다. 모듈 제한이 이를 피한다. 그 에디터가 실행 중인 동안에는 모듈 제한을 빼지 않는다.
- 엔진 설치본이 다르면 실행 파일 경로가 달라 뮤텍스를 공유하지 않는다. 다른 플랫폼의 동작은 살피지 않았다.
- 빌드 전 프로세스 목록은 엔진 실행 파일 경로(또는 이미지 이름만)로 거르고, 프로젝트 경로로는 절대 거르지 않는다. 프로젝트 경로 필터가 바로 이 경우를 놓치는 점검이다.
- `-Module`은 지정한 모듈이 가져다 쓰는 플러그인 모듈도 건너뛴다. 이전 전체 빌드가 없는 체크아웃에서는 그러면 에디터가 지정한 모듈을 불러오지 못한다(`Missing import`). 결과에 기대기 전에 가져다 쓰는 플러그인 모듈마다 바이너리가 있는지 확인하거나 다른 `-Module`로 더한다. 다른 에디터가 닫힌 뒤에는 전체 타깃 빌드가 빈자리를 채운다.

2026-12-08에는 바뀐 모듈 빌드가 성공했고(`Result: Succeeded`, 프로젝트와 프로젝트 플러그인 모듈 DLL만 링크), 다른 체크아웃의 에디터가 계속 실행되는 동안 그날 이어진 게임 모듈만의 재빌드와 헤드리스 자동화 실행이 import 오류 없이 모듈을 불러왔다.

## 근거

- 엔진 소스, Unreal Engine 5.8:
  - `Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs`, `CheckForLiveCodingSessionActive`와 `IsLiveCodingSessionActive`(270-300행 부근): 뮤텍스 이름 `Global\LiveCoding_`를 에디터 실행 파일 경로로 만들고, 점검은 `bAllowHotReloadFromIDE`가 참일 때만 돈다.
  - `Engine/Source/Programs/UnrealBuildTool/Configuration/BuildConfiguration.cs` 160행: `bAllowHotReloadFromIDE`에 붙은 `[CommandLine("-NoHotReloadFromIDE", Value = "false")]`.
- 세션 관찰, 2026-11-24: 거부된 빌드, 다른 체크아웃의 에디터 프로세스, 그 에디터가 닫힌 뒤 성공한 재빌드.
- 세션 관찰, 2026-11-27:
  - 거부된 빌드: 종료 코드 6.
  - 프로세스 목록.
  - 종료 코드 0인 모듈 제한 빌드 두 번. 로그가 `Link [x64] UnrealEditor-<module>.lib`와 `.dll`만으로 끝난다.
  - 그 뒤 다른 에디터의 프로세스 ID와 시작 시각이 그대로다.
- 세션 관찰, 2026-11-30:
  - 거부된 빌드: 종료 코드 6, 같은 엔진의 다른 체크아웃 에디터가 실행 중.
  - 모듈 제한 재빌드: 종료 코드 0, `Result: Succeeded`. 시작할 때 다른 체크아웃의 에디터 프로세스는 이미 없었고, 끝난 뒤에도 실행 중인 에디터 프로세스가 없었다.
- 세션 관찰, 2026-11-30(두 번째 작업):
  - 거부된 빌드: 종료 코드 6, `Unable to build while Live Coding is active`, 다른 체크아웃의 에디터와 `LiveCodingConsole` 프로세스가 실행 중.
  - 모듈 제한 재빌드: `Result: Succeeded`. 이어진 헤드리스 테스트 실행이 게임 모듈에 대해 `Missing import: UnrealEditor-<plugin module>.dll`을 기록했다.
  - 다른 에디터가 종료된 뒤 `-NoHotReloadFromIDE`를 붙인 전체 타깃 빌드가 성공했고 그 플러그인 모듈을 링크했다.
- 세션 관찰, 2026-12-08:
  - 이미지 이름으로 거른 프로세스 목록: 공유 엔진을 쓰는 다른 체크아웃의 에디터와 `LiveCodingConsole`.
  - 그래도 시작한 전체 빌드: 종료 코드 6, `Unable to build while Live Coding is active`.
  - 게임 모듈만: `Result: Succeeded`, 그 뒤 헤드리스 에디터가 게임 모듈 DLL에 대해 `GetLastError=127`을, 그 모듈에 기대는 모듈들에서 `Missing import`를 기록했다.
  - 바뀐 모듈 열 개를 이름으로: `Result: Succeeded`. 이어진 헤드리스 실행들이 모듈을 불러와 테스트를 마쳤다.
