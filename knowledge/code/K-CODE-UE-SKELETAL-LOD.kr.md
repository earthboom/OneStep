# 언리얼이 스켈레탈 메시 LOD를 고르는 방법과, tick이 꺼진 메시가 낡은 LOD에 머무는 이유

- ID: K-CODE-UE-SKELETAL-LOD
- 종류: reference
- 상태: active
- 확인일: 2026-12-09
- 범위: 언리얼 엔진 5 스켈레탈 메시 컴포넌트(USkinnedMeshComponent, USkeletalMeshComponent), Nanite가 아닌 스켈레탈 메시
- 조건: 엔진은 Unreal Engine 5.8 소스

요약: 렌더 스레드가 원하는 스켈레탈 메시 LOD를 계산하고 컴포넌트 tick이 그 값을 적용한다. tick 중단, bNoSkeletonUpdate, 씬에 한 번도 들어가지 않는 리더 메시는 각각 적용된 LOD를 얼린다. 전역 음수 bias는 이 문제를 가리면서 LOD에 묶인 설정을 무력화한다. 그런 bias를 걷어 낸 측정 한 건에서는 스킨 삼각형과 애니메이션 워커 시간이 줄었고 GPU 시간은 줄지 않았다.

## 지침

**흐름(누가 계산하고 누가 적용하나).**

1. **렌더 스레드가 계산한다.** 씬 프록시가 뷰 관련성을 모으는 동안 `FSkeletalMeshObject::UpdateMinDesiredLODLevel`(`SkeletalRender.cpp`)이 프레임마다 뷰당 한 번 실행된다.
   - 썸네일 뷰(`View->Family->bThumbnailRendering`)와 포커스가 없는 뷰 패밀리(`GetIsInFocus()`, 에디터 뷰포트만 false로 두고 기본은 포커스 있음)는 건너뛴다.
   - 바운드 구의 화면 반지름 제곱(`ComputeBoundsScreenRadiusSquared`)을 구해 `LODScale` 제곱을 곱한다. `LODScale`은 `r.SkeletalMeshLODRadiusScale`을 0.25에서 1.0으로 clamp한 값이라, 이 cvar는 디테일을 낮추기만 한다.
   - `EngineShowFlags.LOD`가 켜져 있으면 가장 낮은 LOD부터 LOD1까지 훑어 `(ScreenSize * 0.5)^2`이 화면 반지름 제곱보다 큰 첫 LOD를 고른다. 없으면 LOD0이다. `ScreenSize`는 투영된 화면 크기 임계값이다.
   - 히스테리시스: 현재 LOD와 같거나 더 좋은 LOD에는 `ScreenSize`에 `LODHysteresis`를 더한다. 그래서 더 좋은 LOD로 돌아가려면 떠날 때보다 화면에서 더 커야 한다. 경계에서 LOD가 튀는 것을 막는다.
2. **뷰 사이의 이중 버퍼.** 새 프레임 번호의 첫 호출에서 지난 프레임의 작업 값을 게임 스레드가 읽는 값(`MinDesiredLODLevel`, `MaxDistanceFactor`)으로 복사하고 작업 값을 새로 시작한다. 같은 프레임의 뒤 호출(화면 분할, 스테레오)은 최소 LOD와 최대 화면 크기를 유지한다. 관련성 계산이 병렬이라, 패밀리에 뷰가 둘 이상일 때만 뮤텍스가 이를 보호한다.
3. **게임 스레드가 적용한다.** `USkinnedMeshComponent::TickComponent`가 `UpdateLODStatus`(`SkinnedMeshComponent.cpp`)를 부르고, 강제 LOD가 없으면 LOD를 `Clamp(MinDesiredLODLevel + LODBias, 0, MaxLOD)`로 정한다. 결과는 렌더 스레드 계산보다 한 프레임 늦다.

**함정.** 무언가 메시 컴포넌트 tick을 끄면(자체 sleep이나 idle 최적화, `SetComponentTickEnabled(false)`) 보이는 메시에서 1단계는 계속 돌지만 3단계가 멈춘다. 적용된 LOD가 마지막 값에 얼어붙어, 멀리서 얼린 캐릭터는 카메라가 다가와도 거친 LOD에 머문다. 충분히 큰 전역 음수 bias는 낡은 선택을 가릴 수 있지만 다른 메시의 디테일 감소를 포기하는 값을 치른다. `USkinnedMeshComponent::SetForcedLOD`는 1부터 세는 선택을 받고(0은 해제) Epic 문서는 다음 tick에 적용된다고 적는다. 고정 LOD가 맞다면 tick이 도는 동안 요청하고, 적용된 것을 확인한 뒤 tick을 멈춘다. 재개한 뒤에는 해제하고 자동 선택을 확인한다.

**tick이 도는데도 적용된 LOD가 낡은 채 남는 두 가지 경우.**

- **`bNoSkeletonUpdate`.** `bNoSkeletonUpdate`가 켜져 있으면 `USkeletalMeshComponent::ShouldUpdateTransform`이 false를 돌려주어, 새 LOD 인덱스를 렌더 스레드로 보내는 본 갱신이 일어나지 않는다. GPU 스킨 경로는 마지막으로 받은 동적 데이터의 LOD 인덱스를 그린다. 컴포넌트 tick을 다시 켜는 것으로는 부족하다. `UpdateLODStatus`가 변화를 알린 뒤 플래그를 풀거나 본을 한 번 갱신한다.
- **씬에 한 번도 들어가지 않는 리더.** 보이지 않고, 게임에서 숨겨졌고, 그림자도 드리우지 않는(그림자와 숨김 그림자 둘 다 끔) 리더 포즈 메시는 렌더 상태가 없어서 `MeshObject`가 없다. 그러면 `UpdateLODStatus_Internal`이 옛 예측 LOD를 다시 쓰고, 리더가 그 LOD를 모든 follower에게 민다. follower는 bias가 없어도 그 LOD에 머문다. 리더에게 LOD 출처를 준다. 보이는 파츠의 원하는 LOD를 읽는 엔진의 `ULODSyncComponent`나, 보이는 follower에서 리더의 강제 LOD를 정하는 드라이버가 그 출처다.

**전역 음수 bias는 LOD에 기대는 것도 끈다.** `r.SkeletalMeshLODBias`는 스케일러빌리티 cvar다. 디바이스 프로필에 넣은 값은 스케일러빌리티 그룹보다 우선이라, 낮은 품질 단계도 자기 bias를 잃는다. 모든 메시가 LOD0이면 `r.SkeletalMeshLODRadiusScale`, LOD로 고르는 업데이트 레이트 최적화의 프레임 스킵(`LODToFrameSkipMap`, `AnimUpdateRateParams`), 애니메이션 그래프의 노드별 LOD 임계값이 효과를 내지 못한다. 그런 줄이 있으면 그 줄을 넣은 커밋을 읽는다. 위의 얼어붙은 LOD를 피하려던 기록일 수 있다.

**bias를 바꾸면 무엇을 얻는지 재기(콘솔만, 코드 변경 없음).**

- `r.SkeletalMeshLODBias`는 실행 중에 bias를 바꾸므로, 한 세션에서 두 값을 번갈아 잴 수 있다.
- `r.SkeletalMeshForceLOD N`은 아직 LOD를 갱신하는 모든 스킨 컴포넌트에 LOD 인덱스 N을 강제한다(-1이면 끔). 상한으로 쓴다. bias를 따르지 않는 메시가 LOD를 따르게 되면 얼마가 더해질지 보여 준다. 얼린 컴포넌트(tick 꺼짐, `bNoSkeletonUpdate`)는 이 cvar에서도 옛 LOD를 지키므로, 얼린 집합을 가려낼 수 있다.
- `ShowFlag.SkeletalMeshes 0`은 스킨 메시를 뷰에서 뺀다. 플래그를 켰을 때와 껐을 때 그려진 프리미티브의 차가 스켈레탈 몫이고, "bias가 스켈레탈 비용의 얼마를 덜었나"의 분모다.
- 적용된 LOD는 게임에서 컴포넌트별로 읽어(예측 LOD, 강제 LOD, 리더, tick 상태, 최근 그려짐) 메시별로 묶는다. `a.VisualizeLODs` 스크린샷은 믿을 만한 기록이 아니다.
- 이득은 일이 실제로 이루어지는 곳에 나타난다. 스킨 버텍스가 줄어도 버텍스 작업이 프레임에서 눈에 띄는 몫일 때만 GPU 시간이 준다. LOD로 고르는 업데이트 레이트 스킵과 본 감소는 애니메이션 워커 시간을 먼저 줄인다.

**"씬에 한 번도 들어가지 않는" 리더는 실행 중에 확인한다.** 생성자가 리더 메시를 숨긴다고 해서 실행 중인 게임에서 숨겨져 있다는 증거는 아니다. 하위 클래스나 Blueprint 클래스 기본값이 다시 보이게 할 수 있다. follower용 LOD 출처를 설계하기 전에, 게임에서 리더의 가시성과 예측 LOD를 두세 거리에서 조회한다.

## 적용 범위와 예외

`FSkeletalMeshObject`로 그리는 스켈레탈 메시에 해당한다. Nanite 스켈레탈 메시는 자기 프록시 경로에서 같은 함수를 부르지만 지오메트리 디테일은 Nanite가 정하므로 따로 확인한다. 씬 캡처는 일반 뷰처럼 투표한다. 애니메이션 업데이트 레이트 최적화와 가시성 기반 애님 tick은 별개 시스템이다. 컴포넌트 tick이 꺼지지 않아도 포즈 갱신 빈도를 바꿀 수 있다.

## 점검

- 게임에서 실제 LOD를 보려면 `a.VisualizeLODs 1`을 쓰고 bias cvar를 잠시 0으로 둔다.
- 프로젝트에서 `SetComponentTickEnabled(false)`, `PrimaryComponentTick.bCanEverTick`, 스켈레탈 메시가 있는 액터의 자체 freeze나 sleep 상태를 찾고, 각각 강제 LOD가 설정되는지 확인한다.
- LOD를 다시 켜기 전에 각 에셋의 LOD 설정(`ScreenSize`, `LODHysteresis`)을 확인한다. 전역 bias를 걷은 뒤에는 실제 bias, 최소 LOD, 부모와 리더 동기화, 강제 오버라이드도 확인한다.
- 앞뒤로 GPU와 CPU를 잰다. LOD 변경은 캡처가 절감을 보여 주기 전까지 가설이다.
- 디바이스 프로필과 스케일러빌리티 파일에서 `r.SkeletalMeshLODBias`를 찾고, 음수 값이 있으면 그 이력을 읽는다.
- `bNoSkeletonUpdate`로 얼린 메시마다, 숨긴 리더 포즈 메시마다 무엇이 그 LOD를 갱신하는지 적는다. 없으면 그 LOD는 고정이다.
- 소스에서 추적한 LOD 잠김을 근거로 움직이기 전에, 실행 중인 게임에서 bias 0일 때와 `r.SkeletalMeshForceLOD 1`일 때 의심 컴포넌트의 예측 LOD를 덤프한다. bias에 따라 바뀌는 컴포넌트는 잠기지 않았다. 강제할 때만 바뀌는 컴포넌트는 가깝거나 쓰이는 하위 LOD가 없다. 전혀 바뀌지 않는 컴포넌트는 얼어 있다.
- 에셋마다 LOD별 버텍스 수를 확인한다. LOD끼리 버텍스 수가 거의 같은 메시는 LOD 선택으로 얻는 것이 없다.
- 전역 음수 bias를 걷기 전에, 그 뒤 스케일러빌리티 단계마다 어떤 bias가 적용될지 적고, 그중 가장 큰 값에서 로컬 1인칭 캐릭터를 본다.

## 근거

2026-11-19의 UE 5.8 소스 점검은 `SkeletalRender.cpp`(뷰 필터링과 누적), `SkinnedMeshComponent.cpp`(컴포넌트 갱신과 clamp), `SceneView.h`와 `EditorViewportClient.cpp`(포커스)를 다뤘다. 낡은 선택은 코드에서 추론했다. 증상도 제안한 순서도 실행 중인 게임에서 시험하지 않았고, 성능 절감은 재지 않았다. [Epic, FSkeletalMeshObject::UpdateMinDesiredLODLevel](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FSkeletalMeshObject/UpdateMinDesiredLODLevel?application_version=5.8) · [USkinnedMeshComponent](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/USkinnedMeshComponent?application_version=5.8) · [Set Forced LOD](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Components/SkinnedMesh/SetForcedLOD?application_version=5.8)

2026-12-08의 UE 5.8 소스 점검: `SkinnedMeshComponent.cpp` 4765-4776행(`MeshObject`가 없으면 옛 예측 LOD를 다시 씀)과 `SkeletalMeshComponent.cpp` 1876-1880행(`bNoSkeletonUpdate`가 켜져 있으면 `ShouldUpdateTransform`이 false). 같은 날 작업 점검으로 UE 5.8 게임을 읽기 전용으로 조사했다. Windows 디바이스 프로필에 `r.SkeletalMeshLODBias=-10`이 있었고, 그 줄을 넣은 커밋은 보이지 않는 애니메이션 tick을 없앤 뒤 LOD 전환이 멈췄다고 적었다. 그 게임의 idle freeze는 보이는 메시에 `bNoSkeletonUpdate`를 걸었고, 플레이어 리더 메시는 보이지 않으며 그림자 플래그가 둘 다 꺼져 있었다. 아무것도 실행하거나 재지 않았다. follower 잠김은 소스에서 추적한 것이고 관찰한 것이 아니다.

2026-12-09에 UE 5.8 게임에서 측정했다(Development 에디터, 클라이언트 하나의 에디터 내 플레이, 1478x667 뷰포트에 화면 비율 50%, 데스크톱 CPU와 고급 GPU). 디바이스 프로필 bias -10과 0을 한 세션에서 30초 창으로 번갈아 쟀고, 스킨 몬스터 30마리가 카메라에서 4~19 m에 있었다. bias 0은 5 m 몬스터를 LOD1로, 8 m부터는 LOD2로 내렸고 그려진 프리미티브의 스켈레탈 몫 중 78%를 덜었다(222만에서 60만). 애니메이션 워커 시간은 45% 줄었고(프레임당 4.67에서 2.57 ms, 잡음 폭 0.17), 게임 스레드 애니메이션 줄은 27% 줄었으며, 프레임당 추출된 애니메이션 수는 61에서 38로 줄었다. 조용한 기계에서 잰 세 번째 실행에서 둘 다 0.1 ms 안으로 되풀이됐다. GPU 시간 차이는 잡음 안에 머물렀고(같은 설정 폭이 2 ms 가까운데 0.0과 -1.3 ms), 게임 스레드 합계는 1.2~1.6 ms 낮았지만 잡음 폭의 2배 안이었다. 창마다 0.5와 4 ms 사이를 오간 무관한 게임 스레드 줄이 그 폭을 넓혔다. LOD가 바뀌는 메시가 없는 장면의 대조 실행에서는 어느 줄에도 차이가 없었다. 실제 던전 방에서는 몬스터 세 마리만 LOD가 바뀌었고, 그려진 스킨 버텍스의 60%가 LOD가 하나뿐인 프롭 메시였다. 프로필 줄이 사라지면 엔진 기본 스케일러빌리티가 가장 낮은 시야 거리 단계에 주는 bias 2에서는 로컬 1인칭 캐릭터가 LOD2가 됐고, 주먹이 펴진 납작한 손으로 그려졌다. 소스 점검에서는 LOD0에 남을 것으로 봤던 두 번째 클라이언트의 리더 메시와 파츠는 실행 중인 게임에서 보이는 상태였고 6 m에서 LOD1, 10 m부터 LOD2로 내려갔다. LOD가 3단계인 얼린 프롭 메시 3개는 `r.SkeletalMeshForceLOD 1`에서도 LOD0에 머물렀다. 한 플레이어 몸 메시는 세 LOD의 버텍스가 1,707, 1,706, 1,706개였다. 패키지 클라이언트가 아닌 에디터 플레이다. 세 번의 실행에서 프리미티브 수가 재현됐다.
