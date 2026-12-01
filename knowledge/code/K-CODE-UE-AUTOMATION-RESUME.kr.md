# 오래 걸리는 headless Unreal 자동화 실행을 멈췄다가, 끝난 테스트를 다시 돌리지 않고 이어 가는 방법

- ID: K-CODE-UE-AUTOMATION-RESUME
- 종류: method
- 범위: 명령줄로 실행하는 Unreal Engine 5 에디터 자동화(UnrealEditor-Cmd -ExecCmds="Automation RunTests ..."). 오래 걸리는 실행을 멈춰야 하거나, 실행이 크래시나 강제 종료로 끝났을 때
- 상태: active, 확인일 2026-12-01
- 조건: Unreal Engine 5.8 (AutomationController 모듈), Windows 11

요약: 오래 걸리는 명령줄 실행은 처음부터 `-ResumeRunTest`와 `-ReportExportPath`를 함께 주고 시작한다. 그러면 엔진이 테스트마다 시작 전에 index.json을 저장하고, 같은 명령을 다시 돌릴 때 끝난 테스트를 건너뛴다. 이 옵션 없이 시작한 실행은 로그에서 발견 목록과 Test Completed 줄을 나누고, 남은 경로만 +로 이어 다시 돌린다.

## 지침

Unreal 자동화 컨트롤러는 명령줄 실행을 이어 할 수 있다. 단, 실행을 처음 시작할 때 그렇게 설정했어야 한다.

**권장: `-ResumeRunTest`로 시작한다.** `-ResumeRunTest`를 `-ReportExportPath=<dir>`와 함께 준다. 그러면 컨트롤러가 테스트마다 실행 직전에 그 테스트를 `InProcess`로 표시하고, 실행 전체 보고서를 `<dir>/index.json`에 쓴다. 같은 보고서 경로로 같은 명령을 다시 돌리면 컨트롤러가 저장된 결과를 읽어 각 테스트에 저장된 상태를 넣는다. 그리고 아직 `NotRun`인 테스트만 고른다. 실행이 죽을 때 `InProcess`였던 테스트는 "Test did not run until completion. The test exited prematurely." 이벤트와 함께 실패로 기록되고, 다시 실행되지 않는다. 그러니 진짜 실패로 세기 전에 그 테스트만 따로 다시 돌린다.

**대안: `-ResumeRunTest` 없이 시작한 실행.** 보고서는 실행이 끝날 때만 쓰이므로 쓸 만한 `index.json`이 없다. `-abslog`나 기본 로그에 남은 내용으로 나눈다.

1. 발견 목록은 `LogAutomationCommandLine: Display: Found N automation tests based on '...'` 줄이다. 그 뒤에 테스트마다 `LogAutomationCommandLine: Display: \t<테스트 전체 경로>` 줄이 하나씩 온다.
2. 끝난 테스트는 각각 `Test Completed. Result={<상태>} Name={<이름>} Path={<전체 경로>}`를 남긴다.
3. 남은 테스트는 목록에 있지만 완료 줄이 없는 경로다. 끝난 경로를 상태와 함께 저장한 뒤, 새 보고서 경로와 새 로그 경로로 `Automation RunTests <경로1>+<경로2>+...`를 다시 돌린다.
4. 다시 돌린 결과를 믿기 전에 로그에 `Found <남은 수>`가 찍혔는지 본다. 그다음 두 결과를 합쳐 합계가 아니라 경로마다 비교한다.

## 적용 조건과 예외

- 이어 하기 기능으로 돌린 보고서는 앞선 결과까지 한 `index.json`에 담는다. 로그 대안으로는 멈춘 실행의 목록과 다시 돌린 실행의 보고서, 두 부분 결과가 생기고 이를 직접 합쳐야 한다.
- 전체 테스트 경로를 +로 이은 필터는 명령줄이 길다. `cmd.exe`로 실행하는 배치 파일은 명령줄 하나가 8191자로 제한된다. 필터 길이를 재고, 남은 테스트가 더 많으면 남은 테스트만 맞는 짧은 그룹 접두어를 쓰거나 여러 번으로 나눠 돌린다.
- 같은 프로세스에서 앞선 테스트가 남긴 상태나 실행 순서에 기대는 테스트는 따로 돌리면 다르게 동작할 수 있다. 같은 방식으로 돌린 기준선과 비교한다.
- 상위 셸을 끝내도 에디터 프로세스는 남을 수 있다. 다시 돌리기 전에 그 프로젝트의 `UnrealEditor-Cmd` 프로세스가 끝났는지 확인한다.

## 점검

- 다시 돌린 실행의 `Found N`이 남은 경로 수와 같다.
- 끝난 경로와 다시 돌린 경로를 합치면 원래 발견 목록과 같고, 빠지거나 겹친 경로가 없다.
- 중단으로 기록된 테스트("did not run until completion")는 따로 다시 돌렸다.

## 근거

- 엔진 소스, UE 5.8 `Engine/Source/Developer/AutomationController/Private/AutomationControllerManager.cpp`:
  - `-ResumeRunTest`를 247행에서 읽는다.
  - 이전 결과를 365-382행에서 `<ReportExportPath>/index.json`에서 읽는다.
  - 실행 보고서를 929-941행에서 테스트가 시작될 때마다 저장한다.
  - 130-137행에서 `InProcess` 결과를 위의 이벤트와 함께 실패로 바꾼다.
  - `NotRun` 테스트만 890행과 `AutomationReport.cpp` 702-711행에서 실행 대상으로 고른다.
  - `Test Completed. Result={%s} Name={%s} Path={%s}` 형식이 43행에 있다.
- 엔진 소스, UE 5.8 `AutomationCommandline.cpp` 359-364행: `Found %d automation tests based on '%ls'` 줄과 테스트마다 탭으로 시작하는 줄 하나를 남긴다.
- 작업 실행, 2026-12-01, Windows 11의 UE 5.8 에디터, `-ResumeRunTest` 없이 실행:
  - 379개 테스트 실행을 307개에 완료 줄이 찍힌 뒤 멈췄다.
  - 로그로 나누자 남은 경로가 72개였다. +로 이은 필터는 4157자, 배치 명령줄은 5002자였다.
  - 다시 돌린 실행은 `Found 72 automation tests`를 남겼고, 보고서는 성공 68, 실패 3, 경고 있는 성공 1이었다.
  - 합친 379개 결과를 기준선 실행과 하나씩 비교했다.
- `-ResumeRunTest` 경로는 엔진 소스로 읽었고, 이번 작업에서 실행하지는 않았다.
