---
id: R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS
title: 빌드하는 프로젝트를 연 에디터가 없는데도 Live Coding 때문에 Unreal 빌드가 거부됐다
summary: UnrealBuildTool 은 프로젝트가 아니라 에디터 실행 파일 경로로 만든 이름 있는 뮤텍스를 확인한다. 그래서 같은 엔진을 쓰는 다른 체크아웃에서 Live Coding 이 켜진 에디터가 있으면 그 엔진의 모든 프로젝트 빌드가 막힌다. 그 에디터를 닫거나, 실행 중인 에디터의 바이너리를 건드리지 않도록 -Module 과 -NoHotReloadFromIDE 로 프로젝트 자신의 모듈만 빌드한다.
kind: error
scope: 여러 프로젝트 체크아웃이 엔진 설치본 하나나 소스 빌드 하나를 함께 쓰는 Windows 의 UnrealBuildTool
keywords: [UnrealBuildTool, UBT, Live Coding, LiveCoding, "Unable to build while Live Coding is active", named mutex, "Global\\LiveCoding_", HotReload.cs, "-NoHotReloadFromIDE", bAllowHotReloadFromIDE, "-Module", shared engine, multiple checkouts, Build.bat, OtherCompilationError, Missing import]
status: resolved
checked_at: 2026-11-30
context:
  engine: "Unreal Engine 5.8 source build"
  platform: Windows 11
trigger: 같은 엔진을 쓰는 다른 프로젝트 체크아웃의 에디터가 Live Coding 을 켠 채 실행 중일 때 명령줄에서 에디터 타깃을 빌드함
symptom: "대상 체크아웃을 연 에디터가 없는데도 UBT 가 \"Unable to build while Live Coding is active\" (Result: Failed (OtherCompilationError), 종료 코드 6) 로 멈춤"
cause_status: confirmed
prevention: 명령줄 에디터 빌드 전에 같은 프로젝트가 아니라 같은 엔진 실행 파일로 시작된 에디터 프로세스를 나열한다. 내 것일 때만 닫고, 아니면 -Module=<모듈> -NoHotReloadFromIDE 로 프로젝트 자신의 모듈만 빌드하고 그 모듈이 가져오는 플러그인 모듈마다 이미 바이너리가 있는지 확인한다
prevention_status: verified
---

## 기대와 관찰

한 체크아웃에서 코드만 바꾼 에디터 빌드를 시작했다. 그 체크아웃을 연 에디터는 없었다. 기대: 보통 빌드. 관찰: UBT 가 `Unable to build while Live Coding is active` 와 `Result: Failed (OtherCompilationError)` 로 거부했다. 같은 게임의 두 번째 체크아웃에서 같은 엔진 빌드를 쓰는 에디터 프로세스가 실행 중이었다.

2026-11-27 재발: 다른 체크아웃, 다른 작업에서 같은 거부가 났다. 같은 날 이 체크아웃의 앞선 빌드가 성공한 뒤에 다른 체크아웃의 에디터가 시작됐다. 제안한 빌드 전 프로세스 확인을 빌드 전에 하지 않았고(실행하지 않음), 거부가 첫 신호였다.

2026-11-30 재발: 엔진을 함께 쓰는 체크아웃의 세 번째 작업에서 같은 거부(종료 코드 6)가 났다. 빌드 전에 프로세스 확인을 했지만 엔진 실행 파일이 아니라 빌드하는 체크아웃의 경로로 에디터 프로세스를 걸러서 다른 체크아웃의 에디터를 놓쳤다. 기록된 확인을 적힌 대로 실행하지 않았고, 실제로 돈 확인은 그보다 좁았다.

2026-11-30 두 번째 재발, 다른 작업: 같은 작업 앞부분(브랜치 전환 확인)에서 다른 체크아웃의 에디터를 이미 봤지만, 기록된 빌드 전 확인을 빌드 전에 하지 않았고(실행하지 않음) 빌드가 종료 코드 6으로 거부됐다. 이어서 모듈 한정 재빌드는 성공했지만, 그 뒤 헤드리스 테스트 실행이 게임 모듈을 불러오지 못했다: `Missing import: UnrealEditor-<plugin module>.dll`. 게임 모듈이 가져오는 플러그인 모듈을 `-Module` 이 빌드하지 않았고, 이 체크아웃에는 그 모듈의 이전 바이너리도 없었다.

## 원인과 해결

UBT 소스에서 확인했다: Live Coding 확인은 `Global\LiveCoding_` 뒤에 에디터 실행 파일 경로를 붙인 이름의 뮤텍스를 연다. 이름에 프로젝트 경로가 없으므로 그 엔진 실행 파일의 Live Coding 세션이면 어느 것이든 걸린다. 2026-11-24 에 다른 체크아웃의 에디터를 닫자 뮤텍스가 풀렸고 같은 빌드가 성공했다.

이 확인은 IDE 에서의 핫 리로드가 허용될 때만 돈다(`bAllowHotReloadFromIDE`, 명령줄 플래그 `-NoHotReloadFromIDE` 로 끔). 2026-11-27 에는 다른 에디터가 다른 사람의 작업이라 닫을 수 없었다. `-Module=<프로젝트의 게임 모듈> -NoHotReloadFromIDE` 로 다시 빌드했다. UBT 는 그 모듈만 컴파일해 빌드하는 체크아웃 자신의 `Binaries` 폴더에 링크했고, 다른 에디터가 불러온 파일은 하나도 쓰지 않았다.

## 재확인과 예방

2026-11-24 에는 다른 에디터를 닫은 뒤 빌드가 성공했다.

2026-11-27 에는 거부 뒤에 예방책을 실행했다:

- 이미지 이름(`UnrealEditor*`, `LiveCodingConsole*`)으로 거른 프로세스 목록에 다른 체크아웃의 프로젝트 파일을 명령줄에 둔 에디터 하나와 Live Coding 콘솔이 보였다. 이것으로 원인을 찾았다.
- 모듈 한정 우회 빌드가 두 번 성공했다. 로그에는 그 모듈의 컴파일 작업과 그 모듈 `.lib`, `.dll` 링크만 있었고 엔진 모듈은 링크되지 않았다.
- 다른 에디터 프로세스는 두 빌드 뒤에도 같은 프로세스 ID 와 시작 시각을 유지했다.

2026-11-30 에는 헤더를 포함하는 모듈(게임 모듈과 에디터 모듈 하나)을 먼저 나열한 뒤 모듈 한정 우회 빌드를 다시 했다. 종료 코드 0으로 성공했고, 로그에는 그 모듈들의 컴파일과 링크만 있었다. 이 빌드가 시작되기 전에 다른 에디터는 이미 끝나 있었으므로, 이 실행은 Live Coding 이 켜진 동안 우회가 통함을 보이지 않는다. 그 변경에 대해 모듈 한정 빌드가 빠짐없음만 보인다.

한계:

- `-Module` 은 지정한 모듈만 빌드한다. 바뀐 헤더를 포함하는 다른 프로젝트 모듈은 다시 빌드되지 않는다. 포함하는 모듈을 먼저 나열해 함께 빌드하거나, 다른 에디터가 닫히기를 기다린다.
- 엔진 자체가 낡았으면 타깃 전체 빌드가 다른 에디터가 불러온 엔진 바이너리를 다시 링크한다. 모듈 한정이 이를 막는다. 그 에디터가 실행 중인 동안에는 모듈 한정을 빼지 않는다.
- 별개의 엔진 설치본은 실행 파일 경로가 달라 뮤텍스를 함께 쓰지 않는다. 다른 플랫폼에서의 동작은 살펴보지 않았다.
- 빌드 전 프로세스 목록은 엔진 실행 파일 경로로(또는 이미지 이름만으로) 거르고, 프로젝트 경로로는 절대 거르지 않는다. 프로젝트 경로로 거르는 것이 바로 이 경우를 놓치는 확인이다.
- `-Module` 은 지정한 모듈이 가져오는 플러그인 모듈도 건너뛴다. 이전에 전체 빌드를 한 적 없는 체크아웃에서는 에디터가 지정한 모듈을 불러오지 못한다(`Missing import`). 결과에 기대기 전에 가져오는 플러그인 모듈마다 바이너리가 있는지 보거나 `-Module` 을 하나 더 붙여 넣는다. 다른 에디터가 닫힌 뒤에는 타깃 전체 빌드로 빈 곳을 채운다.

## 근거

- 엔진 소스, Unreal Engine 5.8:
  - `Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs`, `CheckForLiveCodingSessionActive` 와 `IsLiveCodingSessionActive`(270-300행 부근): 뮤텍스 이름 `Global\LiveCoding_` 을 에디터 실행 파일 경로로 만들고, `bAllowHotReloadFromIDE` 가 참일 때만 확인한다.
  - `Engine/Source/Programs/UnrealBuildTool/Configuration/BuildConfiguration.cs` 160행: `bAllowHotReloadFromIDE` 에 붙은 `[CommandLine("-NoHotReloadFromIDE", Value = "false")]`.
- 세션 관찰, 2026-11-24: 거부된 빌드, 다른 체크아웃의 에디터 프로세스, 그것을 닫은 뒤 성공한 재빌드.
- 세션 관찰, 2026-11-27:
  - 거부된 빌드: 종료 코드 6.
  - 프로세스 목록.
  - 종료 코드 0인 모듈 한정 빌드 두 번. 로그는 `Link [x64] UnrealEditor-<module>.lib` 와 `.dll` 로만 끝난다.
  - 그 뒤에도 다른 에디터의 프로세스 ID 와 시작 시각이 그대로다.
- 세션 관찰, 2026-11-30:
  - 거부된 빌드: 종료 코드 6, 같은 엔진을 쓰는 다른 체크아웃의 에디터가 실행 중.
  - 모듈 한정 재빌드: 종료 코드 0, `Result: Succeeded`. 시작할 때 다른 체크아웃의 에디터 프로세스는 이미 없었고, 끝난 뒤에도 에디터 프로세스는 없었다.
- 세션 관찰, 2026-11-30(두 번째 작업):
  - 거부된 빌드: 종료 코드 6, `Unable to build while Live Coding is active`, 다른 체크아웃의 에디터와 `LiveCodingConsole` 프로세스가 실행 중.
  - 모듈 한정 재빌드: `Result: Succeeded`. 그 뒤 헤드리스 테스트 실행이 게임 모듈에 대해 `Missing import: UnrealEditor-<plugin module>.dll` 을 남겼다.
  - 다른 에디터가 끝난 뒤 `-NoHotReloadFromIDE` 를 붙인 타깃 전체 빌드가 성공했고 그 플러그인 모듈을 링크했다.
