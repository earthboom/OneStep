# Unreal 에디터 빌드가 컴파일은 깨끗이 끝났지만, 같은 프로젝트의 헤드리스 에디터 인스턴스가 모듈 DLL 을 잡고 있어 링크에 실패함

영어 원문 [R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR.md](R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR.md) 의 사람용 번역이다.

| 항목 | 내용 |
| --- | --- |
| ID | R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR |
| 종류 | 오류 |
| 요약 | 명령줄 에디터 빌드가 모든 파일을 컴파일했지만 링크에서 UBA 오류 9001 과 LNK1104 로 멈췄다. 다른 작업 흐름이 서버 모드로 띄운 에디터 프로세스가 프로젝트의 에디터 모듈 DLL 을 로드하고 있었기 때문이다. 에디터를 닫았다는 보고가 프로세스 종료를 뜻하지는 않았다. 빌드 전에 명령줄에 프로젝트 파일이 들어간 프로세스를 전부 나열하고, 하나하나 종료됐는지 확인한다. |
| 범위 | 같은 프로젝트의 다른 에디터 프로세스가 어떤 모드로든 떠 있는 동안 Windows 에서 돌리는 에디터 타깃의 명령줄 UnrealBuildTool 빌드 |
| 상태 | 해결됨 |
| 확인 날짜 | 2026-11-26 |
| 환경 | Unreal Engine 5.8 소스 빌드, Windows 11, 빌드 실행기는 원격 워커를 쓰는 Unreal Build Accelerator 와 그 뒤의 로컬 NoUba 재시도 |
| 발생 조건 | 다른 작업 흐름이 서버 모드나 그 밖의 헤드리스 모드로 띄운 같은 프로젝트의 에디터 프로세스가 살아 있는 동안 명령줄에서 에디터 타깃을 빌드함 |
| 증상 | 컴파일 작업은 모두 성공한다. 그 뒤 UbaSessionServer 가 프로젝트의 UnrealEditor-<Module>.dll 을 쓰기용으로 열지 못하고(오류 코드 9001), NoUba 재시도가 LINK fatal error LNK1104 로 실패하며, 결과는 Failed (OtherCompilationError) 다. |
| 원인 확신도 | 확인됨 |
| 예방 | 에디터 빌드 전에 명령줄에 프로젝트의 .uproject 경로가 들어간 프로세스(-server 와 헤드리스 실행을 포함한 모든 모드, 그리고 딸린 CrashReportClientEditor)를 나열하고, 에디터를 닫았다는 보고에 기대지 말고 프로세스 ID 로 각각 종료됐는지 확인한다. |
| 예방 상태 | 검증됨 |

## 기대와 관찰

코드만 바꾼 변경을 엔진의 `Build.bat` 로 에디터 타깃, Development 구성으로 빌드했다. 기대한 것은 평소와 같은 컴파일과 링크였다. 관찰한 것: 바꾼 파일을 포함해 모든 컴파일 작업이 오류 없이 끝났다. 그 뒤 프로젝트 게임 모듈 DLL 의 링크가 실패했다. `UbaSessionServer` 는 20초 동안 재시도한 뒤에도 `Binaries/Win64/UnrealEditor-<Module>.dll` 을 쓰기용으로 열지 못했다고 보고했고, 파일을 잡은 프로세스로 `UnrealEditor.exe` 와 `CrashReportClientEditor-Win64-Development.exe` 를 지목했다(UBA 종료 코드 9001). 로컬 `[NoUba]` 재시도는 `LINK : fatal error LNK1104: cannot open file` 로 실패했다.

대화형 에디터는 열려 있지 않았다. 파일을 잡은 것은 약 40분 전에 별도의 측정 작업 흐름이 같은 프로젝트 파일과 `-server -nullrhi -NoLiveCoding -NoCompile -unattended` 로 띄운 `UnrealEditor.exe` 였다. `CrashReportClientEditor` 프로세스는 같은 초에 시작됐는데, 이는 평소에 함께 뜨는 동반 프로세스이지 크래시가 아니다. 사용자가 에디터를 닫았다고 말한 뒤에도 같은 프로세스 ID 들이 메모리 변화 없이 살아 있었다.

## 원인과 해결

원인 확인됨. Windows 는 실행 중인 프로세스가 로드한 DLL 에 대한 쓰기 접근을 거부한다. 서버 모드나 그 밖의 헤드리스 모드로 띄운 에디터도 대화형 에디터와 같은 에디터 모듈 바이너리를 로드한다. `-NoLiveCoding` 은 [R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS](R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS.md) 에 적힌 Live Coding 뮤텍스만 피한다. 출력 파일을 놓아 주지는 않으므로, 이 실패는 시작할 때의 거부가 아니라 링크 시점에 나타난다.

해결: 사용자의 승인을 받아 에디터, 그 `CrashReportClientEditor`, 그 `UnrealTraceServer` 를 프로세스 ID 로 종료했다. 같은 빌드 명령을 다시 돌렸고, 남은 작업만 재링크하며 성공했다.

## 재확인과 예방

수정 확인, 2026-11-26: 프로세스가 종료된 뒤의 재실행은 `Result: Succeeded` 로 끝났다.

예방 확인, 2026-11-26: 첫 빌드 전에 프로젝트 파일 경로로 거른 프로세스 목록(`Get-CimInstance Win32_Process`, `CommandLine` 선택)이 서버 모드 에디터를 찾아냈다. 사용자가 닫았다고 보고한 뒤 목록을 다시 뽑았을 때도 같은 프로세스 ID 가 나왔다. 그 뒤 빌드 실패로 바로 이 프로세스들이 DLL 을 잡고 있었음이 확인됐고, 프로세스가 종료되자 빌드가 성공했다. 이 점검이 실제 걸림돌을 찾아냈으므로, 이 조건에서 예방 상태는 검증됨이다.

적용 범위: 이 점검은 같은 프로젝트의 모든 에디터 프로세스를 다룬다. 같은 엔진을 쓰는 다른 프로젝트의 프로세스는 이 프로젝트의 바이너리를 잠그지 않지만, 관련 기록의 Live Coding 거부는 일으킬 수 있다. 여러 체크아웃이 함께 쓰는 소스 빌드 엔진에서 빌드가 엔진 모듈을 재링크할 때는 엔진 바이너리에 같은 증상이 나타난다. 그때는 다른 프로젝트의 에디터나 헤드리스 테스트 실행을 포함해 그 엔진으로 도는 모든 프로세스가 파일을 잡고 있으므로, 프로세스 목록을 엔진 경로로도 거른다. 이는 2026-12-09 에 관찰됐고 [R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE](R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE.md) 에 기록돼 있다. 컴파일만 성공한 것은 부분적인 근거다. 바꾼 소스가 컴파일된다는 것은 보여 주지만 타깃이 링크된다는 것은 보여 주지 않는다. 링크가 성공할 때까지는 링크를 막힘으로 보고한다.

## 근거

- 세션 관찰, 2026-11-26: 위에 인용한 빌드 로그 줄(UBA 9001, LNK1104, `Result: Failed (OtherCompilationError)`), 명령줄과 시작 시각이 있는 프로세스 목록, 사용자가 승인한 프로세스 ID 종료, 성공한 재빌드.
- 로드된 이미지에 대한 Windows 파일 공유 동작: [Microsoft, LNK1104](https://learn.microsoft.com/en-us/cpp/error-messages/tool-errors/linker-tools-error-lnk1104) (다른 프로세스가 사용 중인 파일을 원인의 하나로 든다).
