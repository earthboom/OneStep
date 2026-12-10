---
id: R-CODE-PS-NATIVE-DASH-ARG-VARIABLE
title: "PowerShell 이 -name=$var 를 변수를 풀지 않고 네이티브 프로그램에 넘겼다"
summary: "PowerShell 7 에서 대시로 시작하고 '=' 로 변수를 붙인 따옴표 없는 네이티브 명령 인자(-abslog=$t 같은)는 프로그램에 $t 글자 그대로 도착한다. 변수를 담은 인자는 통째로 따옴표로 감싼다(\"-abslog=$t\")."
kind: error
scope: "PowerShell 7 호출 연산자(&)나 직접 호출로 네이티브 실행 파일에 변수로 만든 대시 접두 name=value 옵션을 넘길 때"
keywords: [PowerShell, native command, argument parsing, variable expansion, call operator, "&", dash argument, "-name=$var", quoting, UnrealEditor-Cmd.exe, "-abslog", log path, headless automation]
status: resolved
checked_at: '2026-12-07'
context:
  platform: Windows 11
  shell: "PowerShell 7.6.10"
trigger: "반복마다 경로를 만드는 루프 안에서 -abslog=$LogPath 처럼 따옴표 없는 옵션으로 네이티브 실행 파일을 PowerShell 에서 실행할 때"
symptom: "프로그램은 실행됐지만 반복마다 생겨야 할 로그 파일이 예상 경로에 없었고, 그 경로에서 결과를 읽는 단계가 파일 없음 오류로 실패했다"
cause_status: confirmed
prevention: "변수를 담은 대시 접두 name=value 인자는 큰따옴표로 감싸고, 긴 실행 전에 `& cmd /c echo` 같은 탐침으로 풀린 글자를 확인한다"
prevention_status: verified
---

## 기대와 관찰

루프가 Unreal 에디터 자동화 명령을 세 번 실행했다. 매번 `-abslog=$t` 를 주었고 `$t` 에는 서로 다른 절대 로그 경로가 들어 있었다. 기대: 그 경로들에 로그 파일 세 개. 관찰: 에디터는 매번 실행됐지만 세 파일 모두 없었고, 뒤따른 `Select-String -Path $t` 가 실패했다. 프로젝트 기본 로그 폴더에도 그 실행들의 새 로그가 없었다. 같은 명령의 다른 인자는 이미 따옴표 문자열이거나 고정 글자여서 제대로 넘어갔다.

## 원인과 해결

같은 셸에서 탐침으로 확인했다. `$t="E:/x/y.log"` 일 때 `& cmd /c echo -abslog=$t` 는 `-abslog=$t` 를 찍었고, `& cmd /c echo "-abslog=$t"` 는 `-abslog=E:/x/y.log` 를 찍었다. PowerShell 은 `-` 로 시작하고 `=` 를 담은 따옴표 없는 토큰을 네이티브 명령에 하나의 글자 그대로 인자로 넘기므로, 그 안의 변수를 풀지 않는다. 프로그램은 로그 경로로 글자 `$t` 를 받았다. 그 파일을 어디에 썼는지는 확인하지 못했다.

해결: 인자 전체를 따옴표로 감쌌다(`"-abslog=$t"`). 다시 돌린 실행은 세 로그 파일을 모두 예상 경로에 만들었고, 결과 줄을 그 파일에서 읽었다.

## 재확인과 예방

2026-12-07 에 따옴표 형태로 세 번 연속 실행해 예상 로그 파일이 모두 생겼다. `cmd /c echo` 탐침은 긴 실행 전에 차이를 보여 주고 원래 실패를 잡는다. 따옴표 없는 형태는 변수 이름을 그대로 찍는다.

네이티브 프로그램에 넘기는 대시 접두 `name=value` 토큰에 해당한다. `"-ExecCmds=Automation RunTests $Tests"` 처럼 이미 따옴표 문자열인 인자는 정상적으로 풀린다. `-name:$var` 형태와 Windows PowerShell 5.1 은 시험하지 않았다. `Start-Process -ArgumentList` 에는 [R-CODE-PS-STARTPROCESS-ARG-QUOTING](R-CODE-PS-STARTPROCESS-ARG-QUOTING.md) 의 별도 따옴표 문제도 함께 해당한다.

## 근거

- 세션 관찰, 2026-12-07, Windows 11 의 PowerShell 7.6.10: 로그 파일이 없던 세 실행, 위에 인용한 `cmd /c echo` 탐침 출력, 파일을 만든 따옴표 재실행.
- [about_Parsing, argument mode](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_parsing): 인자 모드 토큰이 어떻게 풀리는지 설명한다. 이 세션에서 페이지를 다시 가져오지 않았다. 확인한 근거는 탐침 출력이다.
