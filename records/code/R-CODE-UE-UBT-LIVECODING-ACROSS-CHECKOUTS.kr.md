---
id: R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS
title: 빌드하려는 프로젝트를 연 에디터가 없는데도 Unreal 빌드가 Live Coding 때문에 거부되었다
summary: UnrealBuildTool은 프로젝트가 아니라 에디터 실행 파일 경로에서 만든 이름 있는 뮤텍스를 검사한다. 그래서 같은 엔진을 쓰는 다른 체크아웃에서 Live Coding을 켠 에디터가 있으면 그 엔진을 쓰는 모든 프로젝트의 빌드가 막힌다. 그 에디터를 닫거나, 실행 중인 에디터의 바이너리를 건드리지 않도록 -Module과 -NoHotReloadFromIDE로 프로젝트 자체 모듈만 빌드한다.
kind: error
scope: 여러 프로젝트 체크아웃이 하나의 엔진 설치본이나 소스 빌드를 공유하는 Windows의 UnrealBuildTool
keywords: [UnrealBuildTool, UBT, GetLastError=127, procedure not found, stale module binaries, Live Coding, LiveCoding, "Unable to build while Live Coding is active", named mutex, "Global\\LiveCoding_", HotReload.cs, "-NoHotReloadFromIDE", bAllowHotReloadFromIDE, "-Module", shared engine, multiple checkouts, Build.bat, OtherCompilationError, Missing import]
status: resolved
checked_at: 2026-12-08
context:
  engine: "Unreal Engine 5.8 source build"
  platform: Windows 11
trigger: 같은 엔진을 쓰는 다른 프로젝트 체크아웃의 에디터가 Live Coding을 켠 채 실행 중일 때 명령줄에서 에디터 타깃을 빌드함
symptom: "빌드 대상 체크아웃을 연 에디터가 없는데도 UBT가 \"Unable to build while Live Coding is active\"로 멈춘다 (Result: Failed (OtherCompilationError), 종료 코드 6)"
cause_status: confirmed
prevention: 명령줄 에디터 빌드 전에 같은 프로젝트가 아니라 같은 엔진 실행 파일에서 시작된 에디터 프로세스를 나열한다. 내 것이 아닌 에디터가 돌고 있으면 전체 빌드를 시작하지 않는다. 가장 최근 전체 빌드 이후 소스가 바뀐 프로젝트 모듈과 프로젝트 플러그인 모듈을 모두 -Module로 지정하고 -NoHotReloadFromIDE를 함께 쓴다.
prevention_status: verified
---

## 예상과 관찰

한 체크아웃에서 코드만 바뀐 에디터 빌드를 시작했다. 그 체크아웃을 연 에디터는 없었다. 예상은 정상 빌드였다. 관찰된 것은 UBT가 `Unable to build while Live Coding is active`와 `Result: Failed (OtherCompilationError)`로 거부한 것이다. 같은 엔진 빌드를 쓰는, 같은 게임의 두 번째 체크아웃에서 에디터 프로세스가 실행 중이었다.

2026-11-27 재발: 다른 체크아웃과 다른 작업에서 같은 거부가 났다. 같은 날 이 체크아웃의 앞선 빌드가 성공한 뒤에 다른 체크아웃의 에디터가 시작되어 있었다. 제안되었던 빌드 전 프로세스 점검은 빌드 전에 실행하지 않았으므로(미실행), 거부가 첫 신호였다.

2026-11-30 재발: 엔진을 공유하는 체크아웃에서 세 번째 작업이 같은 거부(종료 코드 6)를 받았다. 빌드 전에 프로세스 점검을 했지만, 엔진 실행 파일이 아니라 빌드하는 체크아웃의 경로로 에디터 프로세스를 걸러서 다른 체크아웃의 에디터를 놓쳤다. 기록된 점검이 적힌 대로 실행되지 않았고, 실제로 실행된 것은 더 좁은 점검이었다.

2026-11-30 두 번째 재발, 다른 작업: 같은 작업 앞부분(브랜치 전환 확인 중)에 다른 체크아웃의 에디터가 보였는데도, 기록된 빌드 전 점검을 빌드 전에 실행하지 않았고(미실행) 빌드는 종료 코드 6으로 거부되었다. 이어서 모듈로 한정한 재빌드는 성공했지만, 그 뒤의 헤드리스 테스트 실행에서 게임 모듈을 로드하지 못했다: `Missing import: UnrealEditor-<plugin module>.dll`. 게임 모듈이 가져다 쓰는 플러그인 모듈을 `-Module`이 빌드하지 않았고, 이 체크아웃에는 그 모듈의 이전 바이너리도 없었다.

2026-12-08 재발, 같은 체크아웃의 다른 작업: 빌드 전 점검을 적힌 대로(이미지 이름으로) 실행해 다른 체크아웃의 에디터와 Live Coding 콘솔이 보였는데도 전체 타깃 빌드를 시작했고 종료 코드 6으로 거부되었다(실행했으나 따르지 않음). 이어서 게임 모듈만 모듈 한정으로 빌드한 것은 성공했지만, 헤드리스 에디터가 그 모듈을 로드하지 못했다: `Failed to load ... (GetLastError=127)`, procedure not found, 그 뒤 의존 모듈에서 게임 모듈에 대한 `Missing import`. 작업 브랜치가 더 새로운 기준에서 만들어져서, 다른 프로젝트 모듈과 프로젝트 플러그인 모듈의 소스는 바뀌었는데 바이너리는 이전 전체 빌드의 것이었다. 다시 빌드한 게임 모듈이 필요로 하는 export가 그 바이너리에 아직 없었다.

2026-12-10에 반대 방향의 관련 실패가 있었다. 다른 체크아웃의 빌드가 공유 엔진의 바이너리를 다시 링크해서 엔진의 빌드 ID가 바뀌었다. 같은 날 앞서 마지막 전체 빌드를 한 체크아웃에서 사람 없이 시작한 에디터가 `Plugin '<project plugin>' failed to load because module '<module>' could not be found`를 표시했다. 모듈 DLL은 있었는데도 그랬고, 메시지 상자가 닫히자 에디터가 종료되었다. Live Coding 거부는 관련이 없었다.

## 원인과 해결

UBT 소스에서 확인했다. Live Coding 검사는 `Global\LiveCoding_` 뒤에 에디터 실행 파일 경로를 붙인 이름의 뮤텍스를 연다. 이름에 프로젝트 경로가 없으므로, 그 엔진 실행 파일의 어떤 Live Coding 세션이든 일치한다. 2026-11-24에 다른 체크아웃의 에디터를 닫자 뮤텍스가 풀렸고 같은 빌드가 성공했다.

이 검사는 IDE에서의 핫 리로드가 허용될 때만 실행된다(`bAllowHotReloadFromIDE`, 명령줄 플래그 `-NoHotReloadFromIDE`로 끈다). 2026-11-27에는 다른 에디터가 다른 사람의 작업이어서 닫을 수 없었다. 빌드를 `-Module=<the project's game module> -NoHotReloadFromIDE`로 다시 실행했다. 그러자 UBT가 그 모듈만 컴파일해 빌드하는 체크아웃 자신의 `Binaries` 폴더에 링크했고, 다른 에디터가 로드한 파일은 하나도 쓰이지 않았다.

2026-12-08에는 다시 빌드할 모듈을, 가장 오래된 낡은 바이너리의 시각 이후에 커밋이 있는 프로젝트 `Source`와 `Plugins` 아래 소스 폴더를 나열하고(`git log --since=<time> --name-only -- Plugins Source`) 각 폴더를 모듈 이름에 대응시키는 방식으로 골랐다. 한 번의 빌드에서 `-Module`을 반복해 열 개 모듈을 모두 지정하고 `-NoHotReloadFromIDE`를 붙였다. 그 모듈 DLL만 링크되었고, 이어서 에디터가 게임 모듈을 로드해 테스트를 실행했다.

2026-12-10 실패의 경우, 엔진의 `Engine/Binaries/Win64/UnrealEditor.modules`에 있는 `BuildId`(실행 18분 전에 기록됨)가 체크아웃의 `Binaries/Win64/UnrealEditor.modules`와 프로젝트 플러그인의 `UnrealEditor.modules`에 있는 `BuildId`와 달랐다. 에디터는 매니페스트의 빌드 ID가 엔진의 것과 맞지 않는 모듈을 거부하고 찾을 수 없다고 보고한다. 그 체크아웃의 전체 타깃 빌드(에디터 타깃, 실행 중인 Live Coding 세션 없음)가 프로젝트와 플러그인 매니페스트를 엔진의 빌드 ID로 다시 썼고, 같은 사람 없는 실행이 시작되어 끝까지 완료되었다.

## 재확인과 예방

2026-11-24에는 다른 에디터가 닫힌 뒤 빌드가 성공했다.

2026-11-27에는 거부된 뒤 안전장치를 실행했다.

- 이미지 이름(`UnrealEditor*`, `LiveCodingConsole*`)으로 거른 프로세스 목록에 명령줄이 다른 체크아웃의 프로젝트 파일을 가리키는 에디터 하나와 Live Coding 콘솔이 나왔다. 그것으로 원인을 찾았다.
- 모듈 한정 우회 빌드는 두 번 성공했다. 로그에는 그 모듈의 컴파일 작업과 그 모듈의 `.lib`, `.dll` 링크만 있었고, 엔진 모듈은 링크되지 않았다.
- 두 번의 빌드 뒤에도 다른 에디터 프로세스의 프로세스 ID와 시작 시각은 그대로였다.

2026-11-30에는 모듈 한정 우회 빌드를 다시 실행했다. 헤더를 포함하는 모듈(게임 모듈과 에디터 모듈 하나)을 먼저 나열했다. 종료 코드 0으로 성공했고 로그에는 그 모듈들의 컴파일 작업과 링크만 있었다. 다른 에디터는 이 빌드를 시작하기 전에 이미 종료되어 있었으므로, 이 실행은 Live Coding이 켜진 동안 우회가 통한다는 것을 보여 주지 않는다. 그 변경에 대해 모듈 한정 빌드가 완전하다는 것만 보여 준다.

한계:

- `-Module`은 지정한 모듈만 빌드한다. 바뀐 헤더를 포함하는 다른 프로젝트 모듈은 다시 빌드되지 않는다. 그 모듈들을 먼저 나열해 함께 빌드하거나, 다른 에디터가 닫히기를 기다린다.
- 엔진 자체가 최신이 아니면 전체 타깃 빌드가 다른 에디터가 로드한 엔진 바이너리를 다시 링크한다. 모듈 한정은 이를 피한다. 그 에디터가 실행 중인 동안에는 이 한정을 빼지 않는다.
- 엔진 설치본이 서로 다르면 실행 파일 경로가 달라서 뮤텍스를 공유하지 않는다. 다른 플랫폼에서의 동작은 살펴보지 않았다.
- 빌드 전 프로세스 목록은 프로젝트 경로가 아니라 엔진 실행 파일 경로(또는 이미지 이름만)로 거른다. 프로젝트 경로로 거르는 것이 바로 이 경우를 놓치는 점검이다.
- `-Module`은 지정한 모듈이 가져다 쓰는 플러그인 모듈도 건너뛴다. 이전 전체 빌드가 없는 체크아웃에서는 그러면 에디터가 지정한 모듈을 로드하지 못한다(`Missing import`). 결과를 믿기 전에 가져다 쓰는 플러그인 모듈마다 바이너리가 있는지 확인하거나 `-Module`을 더 붙여 추가한다. 다른 에디터가 닫힌 뒤에는 전체 타깃 빌드로 빈틈을 채운다.

- 한 체크아웃의 빌드가 공유 엔진의 빌드 ID를 바꿔서 다른 모든 체크아웃의 프로젝트와 플러그인 바이너리를 무효로 만들 수 있다. 사람 없는 에디터 실행 전에 엔진의 `UnrealEditor.modules`에 있는 `BuildId`와 체크아웃의 `Binaries/Win64/UnrealEditor.modules`를 비교한다. 다르면 먼저 그 체크아웃의 에디터 타깃을 빌드한다. 모듈 한정 빌드는 지정한 모듈의 매니페스트만 다시 쓰므로 프로젝트 플러그인은 포함하지 못한다(시험하지 않음).

2026-12-08에 바뀐 모듈 빌드는 성공했고(`Result: Succeeded`, 프로젝트와 프로젝트 플러그인 모듈 DLL만 링크), 그날 이후의 게임 모듈 단독 재빌드와 헤드리스 자동화 실행은 다른 체크아웃의 에디터가 계속 실행 중인 상태에서도 import 오류 없이 로드되었다.

## 근거

- 엔진 소스, Unreal Engine 5.8:
  - `Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs`, `CheckForLiveCodingSessionActive`와 `IsLiveCodingSessionActive`(270-300줄 부근): 뮤텍스 이름 `Global\LiveCoding_`는 에디터 실행 파일 경로로 만들어지고, 검사는 `bAllowHotReloadFromIDE`가 참일 때만 실행된다.
  - `Engine/Source/Programs/UnrealBuildTool/Configuration/BuildConfiguration.cs` 160줄: `bAllowHotReloadFromIDE`에 붙은 `[CommandLine("-NoHotReloadFromIDE", Value = "false")]`.
- 세션 관찰, 2026-11-24: 거부된 빌드, 다른 체크아웃의 에디터 프로세스, 그것이 닫힌 뒤의 성공한 재빌드.
- 세션 관찰, 2026-11-27:
  - 거부된 빌드: 종료 코드 6.
  - 프로세스 목록.
  - 종료 코드 0인 모듈 한정 빌드 두 번. 로그는 `Link [x64] UnrealEditor-<module>.lib`와 `.dll`만 남기고 끝난다.
  - 이후에도 다른 에디터의 프로세스 ID와 시작 시각은 그대로다.
- 세션 관찰, 2026-11-30:
  - 거부된 빌드: 종료 코드 6, 같은 엔진의 다른 체크아웃 에디터가 실행 중.
  - 모듈 한정 재빌드: 종료 코드 0, `Result: Succeeded`. 시작할 때 다른 체크아웃의 에디터 프로세스는 이미 없었고, 빌드 뒤에도 실행 중인 에디터 프로세스는 없었다.
- 세션 관찰, 2026-11-30(두 번째 작업):
  - 거부된 빌드: 종료 코드 6, `Unable to build while Live Coding is active`, 다른 체크아웃의 에디터와 `LiveCodingConsole` 프로세스가 실행 중.
  - 모듈 한정 재빌드: `Result: Succeeded`. 이어진 헤드리스 테스트 실행이 게임 모듈에 대해 `Missing import: UnrealEditor-<plugin module>.dll`을 기록했다.
  - 다른 에디터가 종료된 뒤 `-NoHotReloadFromIDE`를 붙인 전체 타깃 빌드가 성공해 그 플러그인 모듈을 링크했다.
- 세션 관찰, 2026-12-08:
  - 이미지 이름으로 거른 프로세스 목록: 다른 체크아웃의 에디터와 `LiveCodingConsole`, 둘 다 공유 엔진 위에서 실행 중.
  - 그래도 시작한 전체 빌드: 종료 코드 6, `Unable to build while Live Coding is active`.
  - 게임 모듈만: `Result: Succeeded`. 이어서 헤드리스 에디터가 게임 모듈 DLL에 대해 `GetLastError=127`을, 의존 모듈에서 그 모듈에 대한 `Missing import`를 기록했다.
  - 바뀐 모듈 열 개를 이름으로 지정: `Result: Succeeded`. 이어진 헤드리스 실행들이 로드되어 테스트를 끝냈다.
- 세션 관찰, 2026-12-10:
  - 에디터 로그: 실행 27초 뒤 `Plugin '<project plugin>' failed to load because module '<module>' could not be found`, 이어서 `Engine exit requested`. 플러그인 DLL은 존재했다.
  - 엔진의 `UnrealEditor.modules`의 `BuildId`(다른 체크아웃의 빌드가 18분 전에 수정함)가 체크아웃과 플러그인 매니페스트의 `BuildId`와 달랐다.
  - 그 체크아웃의 전체 에디터 타깃 빌드: 254초에 `Result: Succeeded`. 그 뒤 플러그인 매니페스트가 엔진의 `BuildId`를 가졌고 사람 없는 에디터 실행이 완료되었다.
