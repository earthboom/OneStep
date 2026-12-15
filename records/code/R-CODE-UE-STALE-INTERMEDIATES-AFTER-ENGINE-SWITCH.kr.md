---
id: R-CODE-UE-STALE-INTERMEDIATES-AFTER-ENGINE-SWITCH
title: 프로젝트 체크아웃을 다른 소스 엔진 트리로 옮긴 뒤, 예전 트리로 컴파일한 오브젝트 파일 때문에 에디터 빌드가 LNK2011과 플랫폼 헤더 재정의로 실패했다
summary: 한 소스 엔진 트리로 빌드하던 프로젝트 체크아웃을 같은 버전의 두 번째 트리로 바꿨다. UnrealBuildTool은 프로젝트의 일부만 다시 컴파일하고, 예전 트리에서 만든 오브젝트와 미리 컴파일된 헤더(PCH) 파일을 그대로 썼다. 그래서 링크에서 LNK2011로, 컴파일에서 플랫폼 타입 재정의로 실패했다. 전환 이전에 만든 프로젝트와 플러그인의 .obj, .pch 파일만 지우자 다음 빌드가 성공했다.
kind: error
scope: Windows에서 프로젝트 체크아웃을 한 소스 빌드 엔진 트리에서 다른 트리로 옮긴 뒤 처음 하는 에디터 타깃 커맨드라인 UnrealBuildTool 빌드
keywords: [UnrealBuildTool, UBT, Build.bat, LNK2011, "precompiled object not linked in; image may not run", LNK1120, "__@@_PchSym_", shared PCH, SharedPCH, "SelectIntPointerType", "PLATFORM_32BITS should not be defined", C2953, C2011, C1189, engine switch, second engine tree, EngineAssociation, BuildId, UnrealEditor.modules, Intermediate, stale object files, "-Clean"]
status: resolved
checked_at: "2026-12-11"
context:
  engine: "Unreal Engine 5.8 소스 빌드, 같은 버전의 트리 두 개"
  platform: Windows 11
  build_executor: "원격 워커를 쓰는 Unreal Build Accelerator"
trigger: 엔진 연결과 빌드 스크립트를 다른 소스 엔진 트리로 옮긴 뒤 프로젝트 체크아웃의 첫 에디터 빌드. 프로젝트의 Intermediate 폴더는 예전 트리에서 빌드한 그대로다
symptom: "여러 모듈이 LNK2011 'precompiled object not linked in; image may not run'과 엔진 공유 PCH의 __@@_PchSym_ 심볼을 가리키는 LNK1120으로 링크에 실패한다. 자체 PCH를 쓰는 플러그인 모듈은 SelectIntPointerType 재정의와 '#error PLATFORM_32BITS should not be defined'로 컴파일에 실패한다. 프로젝트 게임 모듈 자체는 컴파일된다. 다시 돌려도 Result: Failed (OtherCompilationError)가 그대로다"
cause_status: confirmed
prevention: 체크아웃을 다른 엔진 트리에서 처음 빌드하기 전에, 대상 플랫폼과 구성의 Intermediate/Build 아래에서 전환 이전에 만든 프로젝트와 플러그인의 .obj, .pch 파일(또는 그 구성 폴더 전체)을 지운다. 빌드 뒤에는 프로젝트 UnrealEditor.modules의 BuildId가 엔진의 것과 같은지 확인한다. 이 용도로 소스 엔진에서 UBT -Clean 모드를 쓰지 않는다
prevention_status: proposed
---

## 기대와 관찰

프로젝트 에디터 모듈은 마지막으로 한 소스 엔진 트리로 빌드되어 있었다. 그 뒤 체크아웃을 같은 엔진 버전의 두 번째 트리에 연결하고 빌드 스크립트도 그 트리를 가리키게 했다. 기대: 새 트리의 첫 빌드가 엔진에 의존하는 것을 다시 컴파일하고 링크한다.

관찰: 첫 에디터 타깃 전체 빌드는 541개 동작을 돌고 실패했다. 다시 돌린 빌드는 21개 동작을 돌고 같은 방식으로 실패했으므로 일시적인 문제가 아니었다.

- 모듈 일곱 개가 `LNK2011: precompiled object not linked in; image may not run`과 `LNK1120: 1 unresolved externals`로 링크에 실패했다. 프로젝트 자체 도구의 에디터 모듈, 그래프 노드 에디터 모듈 두 개, 더미 클라이언트 모듈, 서드파티 플러그인 모듈 여러 개다. 힌트는 엔진 공유 `UnrealEd` PCH의 `__@@_PchSym_` 심볼을 가리켰다.
- 자체 private PCH를 쓰는 플러그인 모듈 하나는 unity 파일 컴파일에서 실패했다. 오류는 `C2953 'SelectIntPointerType': class template has already been defined`, 플랫폼 타입의 `C2011` 재정의, `C1189 #error: PLATFORM_32BITS should not be defined`였다.
- 프로젝트 게임 모듈은 컴파일되고 import 라이브러리도 링크되었다. 하지만 실패한 빌드에서는 그 DLL 링크가 실행되지 않았다.

실패한 오브젝트 파일과 플러그인 PCH는 전환 이전 날짜였다. 프로젝트의 `Binaries/Win64/UnrealEditor.modules`에는 현재 엔진 `UnrealEditor.modules`와 다른 `BuildId`가 남아 있었다.

## 원인과 해결

실패 원인은 확인되었다. 예전 엔진 트리로 컴파일한 오브젝트와 PCH 파일을 새 트리에서 그대로 재사용했다. 해결 결과가 이를 보여 준다. 전환 이전 파일만 정확히 지우자 두 종류의 오류가 모두 사라지고 빌드가 성공했다.

UnrealBuildTool이 이 파일을 다시 컴파일하지 않은 이유는 추정이며 추적하지 않았다. 컴파일 응답 파일은 엔진 공유 PCH를 엔진 기준 상대 경로(`../Intermediate/Build/...`, 엔진 `Source` 폴더 기준)로 적는다. 그래서 각 동작의 명령줄은 두 트리에서 글자 그대로 같았다. 예전 오브젝트 파일에는 예전 트리 PCH의 심볼 해시가 들어 있었고, 새 트리의 공유 PCH 오브젝트는 그 심볼을 정의하지 않았다(LNK2011). private PCH 파일은 예전 트리의 헤더로 만들어졌다. 그 PCH로 컴파일한 코드는 다른 경로로 새 트리의 플랫폼 헤더를 다시 포함했고, 이것이 재정의를 일으켰다. 이 메커니즘은 모든 관찰과 맞지만 UBT 소스에서 확인하지는 않았다.

버린 대안은 에디터 타깃에 `Build.bat ... -Clean`을 쓰는 것이다. UE 5.8 `CleanMode.cs`에서 기준 폴더에는 `Unreal.EngineDirectory`가 들어간다. 규칙 어셈블리가 그 폴더를 읽기 전용으로 표시할 때만 빠지는데, 그것은 설치형 엔진이고 소스 빌드는 아니다. 소스 엔진에서는 이 clean이 엔진 중간 산출물까지 지워 엔진 전체를 다시 빌드하게 만든다.

2026-12-11의 해결 절차:

1. 프로젝트와 모든 플러그인의 `Intermediate/Build/Win64/x64/UnrealEditor/Development` 아래에서, 그날 첫 빌드 전 기준 시각보다 새롭지 않은 `.obj`, `.pch` 파일 목록을 만든다. 579개였고 대부분 게임 모듈의 것이었다.
2. 그 파일만 지운다.
3. 같은 빌드 명령을 다시 돌린다.

빌드는 105초 만에 `Result: Succeeded`로 끝났다. 그 뒤 프로젝트 `UnrealEditor.modules`의 `BuildId`가 엔진의 것과 같아졌다.

## 재확인과 예방

수정 확인, 2026-12-11: 삭제 뒤 빌드가 성공했다. 같은 타깃의 이후 증분 빌드 네 번도 성공했다. 헤드리스 자동화 실행에서 에디터가 다시 빌드한 모듈을 불러와 테스트를 마쳤다.

예방, 제안 상태: 체크아웃을 다른 엔진 트리로 옮기면 첫 빌드 전에 전환 이전의 `.obj`, `.pch` 파일이나 구성별 중간 산출물 폴더 전체를 지운다. 빌드 뒤에는 프로젝트 `UnrealEditor.modules`의 `BuildId`를 엔진의 것과 비교한다. 다르면 모듈이 이 트리로 빌드되지 않은 것이다. 이 확인은 실패 전에 돌리지 않았으므로 예방 효과는 입증되지 않았다. 삭제 단계는 수정으로만 입증되었다.

적용 범위: 버전이 같고 상대 배치도 같아 명령줄이 트리 사이에서 바뀌지 않는 소스 빌드 엔진 트리에 해당한다. 엔진 버전이 다르면 대개 바뀐 헤더가 많아 다시 컴파일되지만, 같은 정리는 비용이 낮은 보험이다. 빌드 중간 산출물을 지워도 소스는 안전하지만 빌드가 더 오래 걸린다. 엔진 폴더는 대상에서 뺀다. 두 번째 트리를 고르고 연결하는 일에 관한 참고 항목은 [K-CODE-UE-UBT-PARALLEL-BUILDS-PER-ENGINE](../../knowledge/code/K-CODE-UE-UBT-PARALLEL-BUILDS-PER-ENGINE.md)이다.

## 근거

- 세션 빌드 로그, 2026-12-11: 처음 실패한 빌드(541개 동작, `Result: Failed (OtherCompilationError)`, 286초), 같은 LNK2011과 C2953/C2011/C1189 줄이 나온 21개 동작 재실행, 삭제 뒤 빌드(`Result: Succeeded`, 104.55초).
- 파일 시각: 실패한 모듈의 `.obj`와 플러그인 `.pch`는 전환 이전 것이었다. 엔진 공유 `UnrealEd` PCH의 `.obj`와 `.pch`는 더 이른 한 번의 엔진 빌드에서 나왔다. 프로젝트와 플러그인 `UnrealEditor.modules`의 `BuildId`는 수정 전에는 엔진과 달랐고 수정 뒤에는 같았다.
- 실패한 모듈의 링크 응답 파일은 엔진 공유 PCH 오브젝트를 엔진 기준 상대 경로로 적는다. 컴파일 응답 파일의 `/Yu`, `/Fp`도 같은 상대 경로를 쓴다.
- 엔진 소스, UE 5.8: `Engine/Source/Programs/UnrealBuildTool/Modes/CleanMode.cs`. 기준 디렉터리 집합은 `Unreal.EngineDirectory`에서 시작하고 읽기 전용 디렉터리만 뺀다. 2026-12-11에 읽었다.
- Microsoft 문서 [LNK2011](https://learn.microsoft.com/en-us/cpp/error-messages/tool-errors/linker-tools-error-lnk2011): PCH로 컴파일한 오브젝트를 그 헤더의 오브젝트 파일 없이 링크하면 나는 오류다.
