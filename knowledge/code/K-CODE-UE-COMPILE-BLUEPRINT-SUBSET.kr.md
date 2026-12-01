# 고른 Blueprint 묶음만 headless로 컴파일하고 그 묶음이 실제로 돌았는지 확인하는 방법

- ID: K-CODE-UE-COMPILE-BLUEPRINT-SUBSET
- 종류: method
- 범위: Unreal Engine 5 에디터 명령릿 UCompileAllBlueprintsCommandlet. 클래스 트리 하나 같은 Blueprint 묶음의 기준선 컴파일이나 회귀 컴파일을 headless로 돌릴 때
- 상태: active, 확인일 2026-12-01
- 조건: Unreal Engine 5.8 (UnrealEd CompileAllBlueprintsCommandlet.cpp), Windows 11

요약: CompileAllBlueprints 명령릿을 `-AllowListFile`과 함께 돌린다. 이 파일은 프로젝트 디렉터리 아래에 두고 정확한 오브젝트 경로를 적는다. 목록을 읽지 못하면 오류 한 줄만 남기고 모든 Blueprint를 컴파일하므로, 컴파일된 수를 목록과 대조한다.

## 지침

`UCompileAllBlueprintsCommandlet`(`-run=CompileAllBlueprints`)은 고른 Blueprint를 compile-on-load 없이 로드해 하나씩 컴파일하고, 끝에 `Compiling Completed with N errors and M warnings and K blueprints that failed to load.`를 출력한다. 결과 코드는 오류 수다.

Blueprint 베이스 클래스와 그 자손 전체처럼 한 묶음만 컴파일하려면:

1. 에셋 레지스트리로 목록을 만든다. 한 줄에 오브젝트 경로 하나를 `Asset.GetObjectPathString()`이 돌려주는 형태 그대로 적는다(`/Game/Dir/BP_Name.BP_Name`, `_C` 접미사 없음). 비교는 문자열 완전 일치다.
2. 파일을 프로젝트 디렉터리 아래(예: `Saved/`)에 둔다. 명령릿은 `-AllowListFile` 값 앞에 `FPaths::ProjectDir()`를 붙이므로 프로젝트 기준 상대 경로를 넘긴다. 절대 경로나 다른 드라이브의 파일은 읽히지 않는다.
3. `UnrealEditor-Cmd <project> -run=CompileAllBlueprints -AllowListFile=Saved/<file>.txt -unattended -nopause`로 돌리고 로그를 남긴다.
4. 결과를 읽기 전에 대조한다. `Loading and Compiling:` 줄 수를 세어 목록과 비교하고, 컴파일되지 않은 목록 항목을 모두 이름으로 적는다. 지워졌거나 이름이 바뀐 에셋의 항목은 아무 메시지 없이 건너뛴다.

`-BlueprintBaseClass=`는 클래스 트리를 고르지 않는다. 에셋 레지스트리로 Blueprint *에셋* 클래스(하위 클래스 포함)를 고른다. 예를 들면 `AnimBlueprint`나 `WidgetBlueprint`다. 생성 클래스 하나의 자식으로 범위를 좁히지 못하므로, 그때는 허용 목록을 쓴다.

## 적용 조건과 예외

부모 변경이나 멤버 이동 전후의 컴파일 기준선을 잡을 때 쓴다. 프로젝트 전체 컴파일이 너무 느리거나, 무관한 오류가 그 묶음의 결과를 가릴 때 알맞다.

에셋별 결과 줄은 에디터 언어를 따르므로, 현지화된 에디터는 성공과 실패 문구를 그 언어로 쓴다. 확인한 실행에서는 `Loading and Compiling:`과 `Compiling Completed` 줄이 영어로 남았으니 그 줄을 센다.

컴파일 통과는 데이터 검증, 쿠킹, 런타임 확인이 아니다. 각 Blueprint가 로드되고 그래프가 현재 네이티브 클래스에 맞게 컴파일된다는 것만 보여 준다.

## 점검

- 로그에 `Failed to Load AllowList File!` 오류가 없다. 있으면 그 실행은 모든 Blueprint를 컴파일한 것이고 묶음 결과는 무효다.
- `Loading and Compiling:` 줄 수가 아직 존재하는 목록 항목 수와 같고, 빠진 항목은 모두 이유가 설명된다.
- 기준선과 비교할 때 `Compiling Completed` 합계뿐 아니라 실패한 Blueprint 이름도 대조한다.

## 근거

- 엔진 소스, UE 5.8 `Engine/Source/Editor/UnrealEd/Private/Commandlets/CompileAllBlueprintsCommandlet.cpp`: `-AllowListFile`을 80-85에서 읽고 133-140에서 `FPaths::ProjectDir() + ListFilePath`로 로드한다. 필터는 228에서 목록이 비어 있지 않을 때만 걸린다. 284-289에서 `GetObjectPathString()`과 완전 일치로 비교한다. `-BlueprintBaseClass`는 87-91에서 클래스 경로로 바뀌고 187에서 `GetAssetsByClass(..., true)`에 쓰인다.
- 작업 실행, 2026-11-30과 2026-12-01, Windows 11의 UE 5.8 에디터: 프로젝트 디렉터리 밖에 쓴 목록은 `Failed to Load AllowList File!`을 냈고, 그 실행은 Blueprint 11245개를 컴파일했다(`result 24`, 오류 24건과 일치). 목록을 `Saved/` 아래에 두자 802개 항목 중 801개가 컴파일됐고, 빠진 하나는 목록을 만든 뒤 지워진 Blueprint였다. 에디터는 한국어로 현지화되어 있었다. 에셋별 결과 줄은 한국어였고, `Loading and Compiling:`과 `Compiling Completed`는 영어로 남았다.
