# 커밋하지 않은 머지 상태의 Unreal 에디터 빌드가 머지로 들어온 파일의 include 오류로 실패했고, adaptive unity 를 끄자 공용 엔진 DLL 이 재링크됨

영어 원문 [R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE.md](R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE.md) 의 사람용 번역이다.

| 항목 | 내용 |
| --- | --- |
| ID | R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE |
| 종류 | 오류 |
| 요약 | 큰 머지를 스테이징만 하고 커밋하지 않은 동안에는 git status 가 머지로 들어온 파일을 전부 나열한다. 그래서 Unreal Build Tool 의 adaptive unity 빌드가 그 파일들을 유니티 파일 밖에서 따로 컴파일하고, 브랜치의 변경과 상관없는 include 누락이 드러난다. 그 빌드에서 adaptive unity 를 끄면 로컬 수정이 있는 엔진 모듈의 묶음도 바뀌어 공용 엔진 DLL 이 재링크된다. 머지를 먼저 로컬 커밋한 뒤 평소 옵션으로 빌드한다. |
| 범위 | adaptive unity 가 켜진(기본값) Git 체크아웃에서, 큰 머지를 스테이징만 하고 커밋하지 않은 채 돌리는 명령줄 UnrealBuildTool 빌드. 두 번째 실패는 로컬 수정이 있고 다른 체크아웃이나 프로세스도 함께 쓰는 소스 빌드 엔진이 있어야 일어난다. |
| 상태 | 해결됨 |
| 확인 날짜 | 2026-12-09 |
| 환경 | Unreal Engine 5.8 소스 빌드(엔진 체크아웃 하나를 여러 프로젝트 체크아웃이 함께 씀), Windows 11, Git |
| 발생 조건 | 큰 머지를 스테이징만 하고 커밋하지 않은 채 에디터 타깃 확인 빌드를 돌리고, 거기서 난 오류를 넘기려고 -DisableAdaptiveUnity 를 붙임 |
| 증상 | 머지로 들어왔고 브랜치가 손대지 않은 파일에서만 선언되지 않은 로그 카테고리 같은 컴파일 오류가 나고, 로그의 '[Adaptive Build] Excluded from <Module> unity file' 줄에 파일 이름이 수천 개 나온다. -DisableAdaptiveUnity 를 붙이면 엔진 모듈의 유니티 파일 하나가 다시 컴파일되고, 다른 프로세스가 UnrealEditor-Engine.dll 을 로드하고 있어 링크가 LNK1104 로 실패한다. |
| 원인 확신도 | 확인됨 |
| 예방 | 확인 빌드 전에 머지 커밋을 로컬에 만들고(푸시하지 않음) 평소 옵션으로 빌드한다. 엔진 체크아웃에 로컬 수정이 있고 다른 프로세스가 그 엔진을 쓰고 있으면 -DisableAdaptiveUnity 를 붙이지 않는다. |
| 예방 상태 | 검증됨 |

## 기대와 관찰

기능 브랜치에 메인 브랜치를 머지했고, 약 1,400개 커밋이 들어왔다. 충돌을 모두 해소해 스테이징했고, 커밋을 만들기 전에 빌드로 확인하려고 머지를 커밋하지 않은 채로 두었다. 기대한 것은 에디터 타깃이 빌드되거나, 실패하더라도 양쪽이 겹친 파일에서만 실패하는 것이었다.

첫 번째 빌드(평소 옵션)에서 관찰한 것: 세 파일에서 오류 45개가 나며 실패했다. 세 파일 모두 메인 브랜치에서 온 것이고, 기능 브랜치가 손대지 않았으며, 충돌 파일도 아니었다. 오류는 선언이 없다는 종류였다. 예를 들면 선언되지 않은 로그 카테고리와 없는 오버로드다. 로그에는 엔진 체크아웃과 프로젝트 체크아웃 각각에 대해 `Using 'git status' to determine working set for adaptive non-unity build` 줄이 있었고, 게임 모듈의 소스 파일 1,893개를 나열한 `[Adaptive Build] Excluded from <Module> unity file:` 줄이 하나 있었다. 기능 브랜치가 바꾼 파일은 모두 오류 없이 컴파일됐다.

두 번째 빌드(같은 명령에 `-DisableAdaptiveUnity` 추가)에서 관찰한 것: 로그에 `[Adaptive Build]` 줄이 없었고 게임 모듈은 오류 없이 컴파일됐다. 엔진 모듈의 유니티 파일 하나도 다시 컴파일됐고, 이어서 `UnrealEditor-Engine.dll` 링크가 시도됐다. 이 링크는 UBA 종료 코드 9001 로, 그다음 `LINK : fatal error LNK1104: cannot open file` 로 실패했다. 같은 엔진을 쓰는 다른 프로젝트 체크아웃의 헤드리스 자동화 실행이 그 DLL 을 로드하고 있었기 때문이다.

## 원인과 해결

두 실패 모두 원인이 확인됐다.

용어. Unreal Build Tool 은 보통 한 모듈의 `.cpp` 파일들을 유니티 파일로 합친다. adaptive unity 빌드(`bUseAdaptiveUnityBuild`, 기본으로 켜져 있고 `-DisableAdaptiveUnity` 로 끈다)는 작업 중인 파일을 유니티 파일에서 빼내 하나씩 따로 컴파일하는 휴리스틱이다. 증분 빌드를 빠르게 하려는 것이다. 작업 중인 파일의 집합을 working set 이라고 한다. Git 체크아웃에서는 빌드에 쓰이는 저장소 루트마다 `git --no-optional-locks status --porcelain` 을 실행해 이 집합을 구한다.

첫 번째 실패. 커밋하지 않은 머지 상태에서는 머지로 들어온 파일이 모두 `HEAD` 와 다르다. 그래서 `git status` 가 그 파일을 전부 보고하고, working set 이 들어온 변경의 거의 전체가 된다. 그 파일들은 따로 컴파일된다. 자기가 include 하지 않은 선언에 기대고 있고, 평소에는 같은 유니티 파일의 앞쪽 파일이 그 선언을 include 해 주어서 컴파일되던 파일은 이때 실패한다. 이것은 들어온 파일에 실제로 있는 include 누락이다. 그러나 머지나 브랜치가 만든 것이 아니며, 같은 소스는 평소 상태에서 빌드된다.

두 번째 실패. `-DisableAdaptiveUnity` 는 엔진을 포함해 빌드에 들어가는 모든 저장소에 적용된다. 엔진 체크아웃에는 로컬에서 수정한 소스 파일이 하나 있었고, 첫 번째 빌드 로그에 Engine 유니티 파일에서 제외된 파일로 나와 있었다. 옵션을 붙이자 그 파일이 유니티 파일로 돌아갔고, 그 유니티 파일의 구성이 바뀌어 엔진 모듈이 다시 컴파일됐으며 그 DLL 을 재링크해야 했다. 여러 체크아웃이 함께 쓰는 소스 빌드 엔진에는 그 DLL 이 하나뿐이고, 그 엔진으로 도는 프로세스는 모두 그 파일을 잡고 있다. 이 부분은 [R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR](R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR.md) 에 적혀 있다.

해결: 스테이징한 머지를 푸시하지 않고 로컬에 커밋했다. 다른 체크아웃의 실행과 빌드가 끝난 뒤 에디터 타깃을 평소 옵션으로 빌드했고 성공했다. 푸시는 그 빌드와 충돌 영역의 테스트가 통과한 뒤에 했다.

확인하지 못한 것: 이 include 누락이 그 파일들을 유니티 파일 밖에서 컴파일하는 다른 구성도 깨뜨리는지. 머지 커밋은 통합만 담으므로 그 파일들은 고치지 않았고, 대신 작업 인계 보고에 적었다.

## 재확인과 예방

수정 확인, 2026-12-09: 로컬 커밋 뒤의 빌드는 `Result: Succeeded` 로 끝났다. 그 로그에서 게임 모듈 유니티 파일에서 제외된 파일은 1,893개가 아니라 하나(실제로 로컬 수정이 있는 파일)였고, 엔진 쪽은 로컬 수정 파일 하나였다. 첫 작업은 `UnrealEditor-Engine.dll` 링크였고, 그 엔진을 쓰는 프로세스가 없어서 성공했다. 그 뒤 충돌 영역을 덮는 테스트가 통과했다.

예방, 이 조건에서 2026-12-09 에 검증됨: 같은 소스 트리에서, 실패한 첫 번째 빌드와 통과한 세 번째 빌드 사이에 working set 에 영향을 주는 변화는 커밋을 만든 것뿐이다. 제외 목록이 1,893개에서 실제 로컬 수정이 있는 파일들로 줄었고, 들어온 파일을 따로 컴파일하는 작업은 잡히지 않았다. 이 시연의 한계: 두 번째 빌드가 이미 게임 모듈을 유니티 파일로 컴파일해 두었기 때문에 세 번째 빌드는 유니티 파일 하나만 다시 컴파일했다. 즉 working set 에 들어온 파일이 더는 없다는 것을 보인 것이지, 깨끗한 상태에서 전체를 다시 빌드한 것은 아니다.

적용 방법:

- 빌드 확인이 필요한 머지의 순서: 해소하고 스테이징, 결과를 양쪽 부모와 대조, 머지 커밋을 로컬에 생성, 평소 옵션으로 빌드, 필요한 테스트 실행, 푸시. 푸시 전에 빌드가 찾아낸 문제는 후속 커밋으로 고치거나 푸시하지 않은 커밋을 amend 해서 고친다.
- 첫 로그의 `[Adaptive Build] Excluded from` 줄을 읽는다. 머지나 브랜치 전환 직후에 목록이 길면, 변경 밖 파일에서 난 오류는 코드가 아니라 working set 때문이다. 엔진 모듈에 대한 줄이 있으면 엔진 체크아웃에 로컬 수정이 있다는 뜻이고, 유니티 묶음을 바꾸는 옵션은 모두 엔진 바이너리에 닿는다.
- 빌드가 엔진 DLL 을 재링크할 예정이면, 그 엔진으로 도는 에디터, 헤드리스 실행, 빌드가 하나도 없을 때만 돌린다. 프로세스 목록은 프로젝트 파일뿐 아니라 엔진 경로로도 거른다.
- 유니티 묶음이 다른 빌드가 엔진 모듈을 다시 컴파일한 뒤에는, 그 엔진을 쓰는 어느 체크아웃이든 다음 빌드가 엔진 DLL 을 한 번 재링크한다.

예외: 작은 머지나, 들어온 파일에 include 누락이 없는 머지는 커밋하지 않은 상태에서도 잘 빌드된다. Git 메타데이터가 없는 체크아웃에서는 working set 이 비어 있어 이 실패가 일어날 수 없다.

## 근거

- 세션 관찰, 2026-12-09: 같은 에디터 타깃의 빌드 로그 세 개. 첫 번째: `Using 'git status' to determine working set` 줄 두 개, 이름 1,893개가 있는 제외 줄, 들어온 파일 세 개의 오류 45개, `Result: Failed`. 두 번째(`-DisableAdaptiveUnity`): `[Adaptive Build]` 줄 없음, 엔진 유니티 파일 하나 컴파일, `UnrealEditor-Engine.dll` 에서 UBA 9001 과 LNK1104, 같은 엔진으로 도는 다른 체크아웃의 헤드리스 자동화 실행을 보여 주는 프로세스 목록. 세 번째(로컬 커밋 뒤, 평소 옵션): 파일이 하나씩인 제외 줄 두 개, 첫 작업이 엔진 DLL 링크, `Result: Succeeded`.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/TargetRules.cs` 1869-1877행: `bUseAdaptiveUnityBuild` 는 기본값이 true 이고 `-DisableAdaptiveUnity` 로 꺼지며, 주석에 Git 저장소는 git status 명령으로 working set 을 찾는다고 적혀 있다.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/System/SourceFileWorkingSet.cs` 92-120행: `GitSourceFileWorkingSet` 이 working set 줄을 로그에 남기고 `--no-optional-locks status --porcelain` 을 실행한다.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/UEBuildModuleCPP.cs` 2084행: `[Adaptive Build] Excluded from {Name} unity file` 진단 문구.
- 유니티 파일과 번역 단위별 효과에 관한 관련 참고 항목: [K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE](../../knowledge/code/K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE.md).
