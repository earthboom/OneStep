---
id: K-CODE-UE-SKELETAL-LOD
title: 언리얼이 스켈레탈 메시 LOD를 고르는 방식과, 틱을 끈 메시가 오래된 LOD를 유지하는 이유
summary: "렌더 스레드가 원하는 스켈레탈 메시 LOD를 계산하고 컴포넌트 틱이 그것을 적용한다. 팔로워와 붙은 스킨드 메시는 리더나 부모의 LOD를 따른다. 중단된 틱, bNoSkeletonUpdate, 씬에 한 번도 들어가지 않는 리더 메시는 각각 적용된 LOD를 고정시킨다. 멈춘 메시를 그 자리에서 갱신하려면 렌더 전송 사유, 팔로워 렌더 갱신, 부모 우선 순서도 필요하다. 전역 음수 바이어스는 이 문제를 가리고 LOD에 묶인 설정을 끈다. 그 설정의 프레임 건너뛰기는 기본값에서 3프레임 이상 건너뛰면 보간되지 않는다. 이런 바이어스를 하나 제거해 측정했더니 스킨드 삼각형 수와 애니메이션 워커 시간은 줄었지만 GPU 시간은 줄지 않았다."
kind: reference
scope: Unreal Engine 5 skeletal mesh components (USkinnedMeshComponent, USkeletalMeshComponent), non-Nanite skeletal meshes
keywords: [Unreal Engine, skeletal mesh, LOD, level of detail, MinDesiredLODLevel, UpdateMinDesiredLODLevel, FSkeletalMeshObject, UpdateLODStatus, TickComponent, SetForcedLOD, ForcedLodModel, r.SkeletalMeshLODBias, LOD bias, r.SkeletalMeshLODRadiusScale, ScreenSize, LODHysteresis, ComputeBoundsScreenRadiusSquared, MaxDistanceFactor, EngineShowFlags.LOD, bThumbnailRendering, GetIsInFocus, FSceneView, FSceneViewFamily, view relevance, double buffering, one-frame latency, render thread, game thread, mutex, race condition, clamp, hysteresis, LOD popping, scalability, "FSkeletalMeshObject::UpdateMinDesiredLODLevel", "USkinnedMeshComponent::TickComponent", "USkinnedMeshComponent::SetForcedLOD", "SetComponentTickEnabled", bNoSkeletonUpdate, ShouldUpdateTransform, RefreshBoneTransforms, leader pose, SetLeaderPoseComponent, follower, MeshObject, PredictedLODLevel, ULODSyncComponent, device profile, DefaultDeviceProfiles.ini, LODToFrameSkipMap, AnimUpdateRateParams, update rate optimization, URO, r.SkeletalMeshForceLOD, ShowFlag.SkeletalMeshes, PrimitivesDrawn, skeletal share, class default override, measured saving, bSyncAttachParentLOD, bIgnoreLeaderPoseComponentLOD, ComputeRequiredBones, GetRequiredBones, BonesToRemove, transparent leader mesh, masked material, scene capture, frozen corpse, bRecentlyRendered, GIsEditor, UpdateFollowerComponent, GetLastRenderTimeOnScreen, ClearMotionVector, bForceMeshObjectUpdate, MarkRenderDynamicDataDirty, post-process anim instance, frozen mesh LOD refresh, MaxEvalRateForInterpolation, a.URO.ForceInterpolation, bInterpolateSkippedFrames, EvaluationRate, bShouldUseLodMap, frame skip interpolation, animation stutter]
status: active
checked_at: "2026-12-14"
context:
  engine: Unreal Engine 5.8 source
---

## 지침

**흐름 (누가 계산하고 누가 적용하는가).**

1. **렌더 스레드가 계산한다.** 씬 프록시가 뷰 관련성을 모으는 동안 `FSkeletalMeshObject::UpdateMinDesiredLODLevel` (`SkeletalRender.cpp`)이 뷰마다 프레임당 한 번 실행된다.
   - 썸네일 뷰(`View->Family->bThumbnailRendering`)와 포커스가 없는 뷰 패밀리(`GetIsInFocus()`, 에디터 뷰포트만 이 값을 false로 둔다. 기본값은 포커스 있음)는 건너뛴다.
   - 바운드 구의 화면 반지름 제곱(`ComputeBoundsScreenRadiusSquared`)을 계산하고 `LODScale` 제곱을 곱한다. `LODScale`은 `r.SkeletalMeshLODRadiusScale`을 0.25에서 1.0 사이로 제한한 값이므로, 이 cvar는 디테일을 낮추기만 할 수 있다.
   - `EngineShowFlags.LOD`가 켜져 있으면 가장 나쁜 LOD부터 LOD1까지 훑어서 `(ScreenSize * 0.5)^2`가 화면 반지름 제곱보다 큰 첫 LOD를 고른다. 없으면 LOD0이다. `ScreenSize`는 투영된 화면 크기 임계값이다.
   - 히스테리시스: 현재 LOD와 같거나 더 좋은 LOD에는 `ScreenSize`에 `LODHysteresis`를 더한다. 그래서 더 좋은 LOD로 돌아가려면 그 LOD를 떠날 때보다 화면에서 더 커야 한다. 경계에서 LOD가 튀는 것을 막는다.
2. **뷰 사이의 이중 버퍼링.** 새 프레임 번호의 첫 호출에서 이전 프레임의 작업 값이 게임 스레드가 읽는 값(`MinDesiredLODLevel`, `MaxDistanceFactor`)으로 복사되고, 작업 값은 다시 시작한다. 같은 프레임의 이후 호출(분할 화면, 스테레오)은 최소 LOD와 최대 화면 크기를 유지한다. 관련성 계산이 병렬로 돌기 때문에 뮤텍스는 패밀리에 뷰가 둘 이상일 때만 이 구간을 보호한다.
3. **게임 스레드가 적용한다.** `USkinnedMeshComponent::TickComponent`가 `UpdateLODStatus` (`SkinnedMeshComponent.cpp`)를 호출하고, 강제 LOD가 없으면 LOD를 `Clamp(MinDesiredLODLevel + LODBias, 0, MaxLOD)`로 정한다. 결과는 렌더 스레드 계산보다 한 프레임 늦다.

**함정.** 무엇인가가 메시 컴포넌트 틱을 끄면(사용자 정의 슬립이나 유휴 최적화, `SetComponentTickEnabled(false)`) 3단계는 멈추지만 보이는 메시에 대해 1단계는 계속 돈다. 적용된 LOD는 마지막 값에 고정되므로, 멀리서 본 멈춘 캐릭터는 카메라가 다가와도 거친 LOD에 머문다. 충분히 작은 음수 전역 바이어스는 오래된 선택을 가릴 수 있지만, 다른 메시의 디테일이 줄어드는 대가를 치른다. `USkinnedMeshComponent::SetForcedLOD`는 1부터 시작하는 선택값을 받으며(0은 오버라이드 해제) Epic 문서는 다음 틱에 적용된다고 적는다. 고정 LOD가 적절하다면 틱이 아직 도는 동안 요청하고, 적용된 것을 확인한 뒤 틱을 중단한다. 재개한 뒤에는 해제하고 자동 선택이 되는지 확인한다.

**틱이 도는데도 적용된 LOD가 오래된 채 남는 두 가지 경우.**

- **`bNoSkeletonUpdate`.** `bNoSkeletonUpdate`가 켜져 있으면 `USkeletalMeshComponent::ShouldUpdateTransform`이 false를 반환하므로, 새 LOD 인덱스를 렌더 스레드에 전달하는 본 갱신이 일어나지 않는다. GPU 스킨 경로는 마지막으로 받은 동적 데이터의 LOD 인덱스로 그린다. 컴포넌트 틱을 다시 켜는 것만으로는 부족하다. `UpdateLODStatus`가 변경을 보고한 뒤 플래그를 해제하거나 본을 한 번 갱신해야 한다.
- **씬에 한 번도 들어가지 않는 리더.** 보이지 않고, 게임에서 숨겨져 있고, 그림자도 드리우지 않는(그림자 드리우기와 숨김 그림자 모두 끔) 리더 포즈 메시는 렌더 상태가 없어서 `MeshObject`도 없다. 그러면 `UpdateLODStatus_Internal`이 예전 예측 LOD를 재사용하고, 리더는 그 LOD를 모든 팔로워에 밀어 넣는다. 바이어스가 없어도 팔로워는 그 LOD에 머문다. 강제 LOD는 설정된 동안 여전히 적용되고, 해제한 뒤에는 숨겨진 리더가 강제값을 유지한다. 재사용되는 값이 이제 그 값이기 때문이다. 리더에게 LOD 출처를 주어야 한다. 엔진의 `ULODSyncComponent`(보이는 부품의 원하는 LOD를 읽음)나, 보이는 팔로워로부터 리더의 강제 LOD를 설정하는 구동 코드가 있다. 더 값싸고 알려진 출처는 리더를 씬에 두되 그림자 드리우기를 끄고 완전 투명한 마스크드 머티리얼로 그리는 것이다.

**멈춘 메시를 깨우지 않고 LOD만 갱신하기 (소스 추적).** 주기적인 `UpdateLODStatus`에 리더의 `RefreshBoneTransforms` 한 번을 더하는 것만으로는 부족하다.

- **렌더 전송에는 사유가 필요하다.** 스킨드 컴포넌트는 강제 갱신이 대기 중이거나, `bRecentlyRendered`가 true이거나, 가시성 기반 애님 틱 옵션이 "항상 포즈 틱과 본 갱신"이거나, `GIsEditor`가 true이거나, 메시 오브젝트가 한 번도 갱신되지 않았을 때만 새 동적 데이터를 렌더 스레드로 보낸다. `bRecentlyRendered`는 컴포넌트 틱에서만 기록되므로 멈춘 메시에서는 오래된 값이다. 갱신 전에 화면 표시 여부를 직접 확인하고(`GetLastRenderTimeOnScreen`을 월드 시간과 비교) 참일 때만 플래그를 설정하거나, 갱신을 강제한다(`ClearMotionVector`는 강제 플래그를 설정하고 동적 데이터를 더티로 표시한다).
- **에디터는 렌더 전송 게이트를 가린다.** 에디터 플레이에서는 `GIsEditor`가 true이므로, 그려지는 LOD를 확인하는 에디터 테스트는 패키지 클라이언트가 전송하지 않는 경우에도 통과한다. 에디터 테스트는 예측 LOD, 필요한 본 목록, 포즈를 판정할 수 있다. 그려지는 LOD는 독립 실행 게임 클라이언트에서 확인한다.
- **팔로워는 자신의 렌더 갱신이 필요하다.** 리더는 자신의 `UpdateLODStatus` 안에서 예측 LOD를 팔로워에 밀어 넣지만, 팔로워가 렌더 데이터를 더티로 표시하는 경로는 보통 자신의 틱이 호출하는 `UpdateFollowerComponent`뿐이다. 팔로워마다 호출한다. 팔로워에서 본을 갱신할 필요는 없다. 리더의 호출은 `bIgnoreLeaderPoseComponentLOD`를 가진 팔로워의 LOD도 고르고, 리더나 어느 팔로워가 바뀌면 true를 반환한다. 그래서 리더에서 한 번 호출하면 그룹 전체를 다루고, 그 결과가 갱신 트리거가 된다.
- **`bNoSkeletonUpdate`는 직접 갱신을 막지 않는다.** `RefreshBoneTransforms`는 이 플래그를 읽지 않는다. 틱 경로(`ShouldUpdateTransform`, `ShouldTickPose`)만 읽는다. 갱신하는 동안 메시는 플래그가 켜지고 틱이 꺼진 채로 둘 수 있다. `RefreshBoneTransforms`는 애니메이션 인스턴스가 한 번도 갱신되지 않았을 때만 그것을 틱하므로, 이미 갱신된 인스턴스는 같은 애니메이션 시간으로 다시 평가된다.
- **붙은 자식은 끌어오고, 부모는 밀지 않는다.** `bSyncAttachParentLOD`를 가진 자식은 자신의 `UpdateLODStatus`에서 부모의 예측 LOD를 읽으므로, 부모를 자식보다 먼저(어태치 깊이 순서) 갱신한다.
- **업데이트 레이트 최적화가 평가를 건너뛸 수 있다.** 현재 프레임이 최적화 건너뛰기 프레임이면 `RefreshBoneTransforms`가 평가하지 않을 수 있고, 틱 함수가 없으면 보간도 없다. 그 호출에서는 최적화를 끄거나 건너뛰기 판정을 확인한다.
- **물리 포즈는 다시 평가할 수 없다.** 물리를 시뮬레이션하는 중에 멈췄고 저장된 포즈 스냅샷이 없는 메시는 다시 평가하면 애니메이션 그래프 포즈로 튄다. 그런 메시는 제외하거나 LOD를 유지한다. 제외 기준은 메시가 멈출 때 측정한 물리 상태로 한다. 이후 시뮬레이트 요청이 덮어쓰는 캐시는 본체가 아직 시뮬레이션 중인데도 "시뮬레이션 안 함"이라고 말할 수 있다.
- **LOD에 묶인 평가가 바뀐다.** 포스트 프로세스 애님 인스턴스는 LOD 임계값까지만 실행되므로 LOD가 바뀌면 켜지거나 꺼질 수 있다. LOD 인덱스만이 아니라 변경 뒤의 포즈를 확인한다.

**누가 누구를 따르는가.** `SetLeaderPoseComponent`로 설정된 팔로워는 리더의 예측 LOD를 쓰고 자신의 갱신을 건너뛴다. 리더 없이 스킨드 부모에 붙은 스킨드 메시도 `bSyncAttachParentLOD`의 기본값이 true이므로 부모의 예측 LOD를 따른다. 그래서 몸체에 붙은 캐릭터 부품, 꼬리, 든 아이템은 이 플래그들을 끄지 않는 한 자기 LOD를 고르지 않는다. 본 평가도 리더가 맡는다. `ComputeRequiredBones`는 리더의 LOD에서 시작해 가상 본, 피직스 에셋 본, 팔로워가 요청하는 본, 소켓 본을 더한다.

**전역 음수 바이어스는 LOD에 의존하는 것도 끈다.** `r.SkeletalMeshLODBias`는 스케일러빌리티 cvar이고, 디바이스 프로파일에 설정된 값은 스케일러빌리티 그룹보다 우선하므로 낮은 품질 단계도 자기 바이어스를 잃는다. 모든 메시가 LOD0이면 `r.SkeletalMeshLODRadiusScale`, LOD별 업데이트 레이트 최적화 프레임 건너뛰기(`LODToFrameSkipMap`, `AnimUpdateRateParams`), 애니메이션 그래프의 노드별 LOD 임계값이 효과가 없다. 그런 줄이 있으면 그것을 추가한 커밋을 읽는다. 위의 멈춘 LOD 우회책이 기록되어 있을 수 있다.

**바이어스를 제거하면 LOD별 프레임 건너뛰기가 켜지고, 긴 건너뛰기는 보간되지 않는다.** `bShouldUseLodMap`이 설정되어 있으면 보이는 메시의 평가 간격은 그 LOD의 맵 프레임 건너뛰기에 1을 더한 값이다(`LODToFrameSkipMap`, 필드 `EvaluationRate`). 건너뛴 프레임은 그 간격이 `MaxEvalRateForInterpolation`(기본 4)보다 작을 때나 `a.URO.ForceInterpolation`이 1일 때(기본 0)만 보간된다. 그래서 건너뛰기 2는 간격 3이고 보간되며, 건너뛰기 3 이상은 4프레임 이상마다 한 번만 바뀌는 매끄럽지 않은 포즈를 낸다. 업데이트가 평가와 함께 건너뛰어지므로 그 메시의 애니메이션 노티파이도 묶음으로 늦게 도착한다. 간격은 시간이 아니라 프레임 수를 세므로 프레임 레이트가 낮으면 초 단위로 더 길어진다. 따라서 바이어스 아래에서 작동하지 않던 맵이 바이어스가 사라지는 순간 먼 캐릭터에서 눈에 띄는 끊김을 만들 수 있다. 소유자가 업데이트 레이트 최적화를 끄는 메시(예: 로컬로 조종하는 캐릭터, 일부 게임의 권한 액터)는 LOD 변경은 받지만 프레임 건너뛰기는 없다. 바이어스를 제거하기 전에 각 LOD의 프레임 건너뛰기, 보간 임계값, `a.URO.ForceInterpolation`을 읽고 어느 LOD가 건너뛰어도 되는지 정한다.

**바이어스 변경으로 얻는 것 측정하기 (콘솔, 코드 변경 없음).**

- `r.SkeletalMeshLODBias`는 실행 중에 바이어스를 바꾸므로, 한 세션에서 두 값을 번갈아 쓸 수 있다.
- `r.SkeletalMeshForceLOD N`은 LOD를 아직 갱신하는 모든 스킨드 컴포넌트에 LOD 인덱스 N을 강제한다(-1은 끔). 상한선으로 쓴다. 바이어스를 무시하는 메시가 LOD를 따르게 되면 얼마나 더해지는지 보여 준다. 멈춘 컴포넌트(틱 꺼짐, `bNoSkeletonUpdate`)는 이 cvar 아래에서도 옛 LOD를 유지하므로, 멈춘 집합을 식별할 수 있다.
- `ShowFlag.SkeletalMeshes 0`은 뷰에서 스킨드 메시를 제거한다. 플래그를 켠 상태의 그려진 프리미티브에서 끈 상태를 뺀 값이 스켈레탈 몫이고, "바이어스가 스켈레탈 비용을 얼마나 줄였나"의 분모가 된다.
- 게임에서 컴포넌트별로 적용된 LOD(예측 LOD, 강제 LOD, 리더, 틱 상태, 최근 렌더 여부)를 읽어 메시별로 묶는다. `a.VisualizeLODs` 스크린샷은 믿을 만한 기록이 아니다.
- 절감은 일이 이루어지는 곳에서 나타난다고 예상한다. 스킨드 정점이 줄면 정점 작업이 프레임의 눈에 띄는 부분일 때만 GPU 시간이 줄고, LOD별 업데이트 레이트 건너뛰기와 본 감소는 애니메이션 워커 시간을 먼저 줄인다.

**"씬에 없는" 리더는 실행 중에 확인한다.** 생성자가 리더 메시를 숨기는 것이 실행 중인 게임에서 숨겨져 있다는 증거는 아니다. 서브클래스나 블루프린트 클래스 기본값이 다시 보이게 만들 수 있다. 팔로워용 LOD 출처를 설계하기 전에, 게임에서 두세 거리에서 리더의 가시성과 예측 LOD를 조회한다. 클래스 기본값의 이력도 읽는다. 투명 머티리얼이 있는 보이는 리더는 대개 바로 이 문제에 대한 이전 수정이다. 숨겨진 채로 남는 리더는 보통 렌더 타깃에 가깝게 그려지는 씬 캡처 대상이고, 거기서는 LOD0이 의도된 것이다.

## 적용 범위와 예외

`FSkeletalMeshObject`를 통해 렌더링되는 스켈레탈 메시에 적용된다. Nanite 스켈레탈 메시도 자체 프록시 경로에서 같은 함수를 호출하지만 지오메트리 디테일은 Nanite가 정하므로 따로 확인한다. 씬 캡처는 일반 뷰처럼 투표한다. 애니메이션 업데이트 레이트 최적화와 가시성 기반 애님 틱은 별도의 시스템이다. 컴포넌트 틱이 꺼져 있지 않아도 포즈 갱신 빈도를 바꿀 수 있다.

## 점검

- 게임에서 실제 LOD를 보려면 `a.VisualizeLODs 1`을 쓰고 바이어스 cvar를 임시로 0으로 설정한다.
- 프로젝트에서 `SetComponentTickEnabled(false)`, `PrimaryComponentTick.bCanEverTick`, 스켈레탈 메시가 있는 액터의 사용자 정의 멈춤이나 슬립 상태를 검색한다. 각각에 대해 강제 LOD가 설정되는지 확인한다.
- LOD를 다시 켜기 전에 각 에셋의 LOD 설정(`ScreenSize`, `LODHysteresis`)을 확인한다. 전역 바이어스를 제거했다면 유효 바이어스, 최소 LOD, 부모와 리더 동기화, 강제 오버라이드도 확인한다.
- 전후로 GPU와 CPU를 측정한다. 캡처로 절감이 확인되기 전까지 LOD 변경은 가설이다.
- 디바이스 프로파일과 스케일러빌리티 파일에서 `r.SkeletalMeshLODBias`를 검색하고, 음수 값의 이력을 읽는다.
- `bNoSkeletonUpdate`로 멈춘 각 메시와 숨겨진 각 리더 포즈 메시에 대해, 무엇이 그 LOD를 갱신하는지 적는다. 없으면 그 LOD는 고정이다.
- 소스로 추적한 LOD 고정에 따라 움직이기 전에, 바이어스 0일 때와 `r.SkeletalMeshForceLOD 1`일 때 실행 중인 게임에서 의심되는 컴포넌트의 예측 LOD를 덤프한다. 바이어스에 따라 바뀌는 컴포넌트는 고정이 아니고, 강제할 때만 바뀌는 컴포넌트는 쓸 수 있는 더 낮은 LOD가 가깝거나 없으며, 전혀 바뀌지 않는 컴포넌트는 멈춘 것이다.
- 각 에셋의 LOD별 정점 수를 확인한다. LOD들의 정점 수가 거의 같은 메시는 LOD 선택으로 얻는 것이 없다.
- 전역 음수 바이어스를 제거하기 전에, 이후 각 스케일러빌리티 단계가 어떤 바이어스를 적용하는지 나열하고, 그중 가장 높은 값에서 로컬 1인칭 캐릭터를 확인한다.
- 죽거나 유휴 상태로 멈춘 메시는, 관찰자가 멀리 있을 때 멈추게 한 다음 관찰자를 걸어서 다가가게 하며 정지 지점마다 예측 LOD를 덤프한다. 갱신이 없으면 멈춘 메시는 먼 LOD를 유지하고 `r.SkeletalMeshForceLOD`를 무시한다.
- 멈춘 LOD 갱신을 시험하려면 두 시나리오를 쓴다. 멈춘 메시에 강제 LOD를 주는 경우와, 멀리서 멈춘 메시에 관찰자가 걸어서 다가가는 경우다. 예측 LOD, `bRequiredBonesUpToDate`, 틱이 꺼진 채 유지되는지, 스켈레톤 플래그가 설정된 채 유지되는지, 두 LOD가 모두 평가하는 본의 컴포넌트 공간 위치를 판정한다. 갱신을 한 번 끄고 두 시나리오가 모두 실패하는지 확인한다. 거리 기반 시나리오는 실패 메시지에 렌더러가 원하는 LOD(메시 오브젝트의 `MinDesiredLODLevel`)도 넣어야 한다. 그래야 기대한 LOD 단계를 없애는 에셋 변경이 제품 결함으로 읽히지 않는다.
- 멈춘 메시의 LOD를 그 자리에서 갱신하는 설계라면, 메시 역할(리더, 팔로워, 어태치 동기화 자식)마다 무엇이 새 LOD를 렌더 스레드에 보내는지 적고, 에디터 플레이만이 아니라 독립 실행 게임 클라이언트에서 그려지는 LOD를 확인한다.
- 전역 음수 바이어스를 제거하기 전에 프레임 건너뛰기 맵으로 각 LOD의 평가 간격을 계산하고, 보간 임계값 이상인 LOD를 표시한다. 클라이언트 쪽 게임플레이가 그 LOD에서 포즈를 읽는지 확인한다. 예를 들어 다른 플레이어 캐릭터의 바디에 대한 클라이언트 히트 트레이스를 서버가 다시 검증하는 경우가 그렇다.
- 에디터 파이썬은 LOD별 제거할 본을 읽지 못했고(`get_editor_property("lod_info")`에서 `FSkeletalMeshLODInfo`가 돌아오지 않았다), 기준 포즈와 본 트랜스폼을 비교해도 LOD 사이에 차이가 없었다. 필요한 본 수는 C++(리더의 `GetRequiredBones()`)나 메시 에디터에서 읽는다.

## 근거

UE 5.8 소스 점검(2026-11-19)은 `SkeletalRender.cpp`(뷰 필터링과 누적), `SkinnedMeshComponent.cpp`(컴포넌트 갱신과 clamp), `SceneView.h`와 `EditorViewportClient.cpp`(포커스)를 다뤘다. 오래된 선택은 코드에서 추론했다. 증상도 제안한 순서도 실행 중인 게임에서 시험하지 않았고 성능 절감도 측정하지 않았다. [Epic, FSkeletalMeshObject::UpdateMinDesiredLODLevel](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/FSkeletalMeshObject/UpdateMinDesiredLODLevel?application_version=5.8), [USkinnedMeshComponent](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/USkinnedMeshComponent?application_version=5.8), [Set Forced LOD](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Components/SkinnedMesh/SetForcedLOD?application_version=5.8)

UE 5.8 소스 점검(2026-12-08): `SkinnedMeshComponent.cpp` 4765-4776행(`MeshObject`가 없으면 예전 예측 LOD를 재사용)과 `SkeletalMeshComponent.cpp` 1876-1880행(`bNoSkeletonUpdate`가 설정된 동안 `ShouldUpdateTransform`은 false). 같은 날 UE 5.8 게임을 읽기 전용으로 조사한 작업 점검: Windows 디바이스 프로파일에 `r.SkeletalMeshLODBias=-10`이 있었고, 그것을 추가한 커밋은 보이지 않는 애니메이션 틱을 제거한 뒤 LOD 전환이 멈췄다고 적었다. 그 게임의 유휴 멈춤은 보이는 메시에 `bNoSkeletonUpdate`를 설정했고 플레이어 리더 메시는 보이지 않으며 두 그림자 플래그가 모두 꺼져 있었다. 아무것도 실행하거나 측정하지 않았다. 팔로워 고정은 소스에서 추적한 것이고 관찰한 것이 아니다.

2026-12-09 UE 5.8 게임(Development 에디터, 클라이언트 하나로 에디터 플레이, 1478x667 뷰포트에 화면 백분율 50%, 고성능 GPU가 있는 데스크톱 CPU)에서 측정했다. 디바이스 프로파일 바이어스 -10과 0을 한 세션에서 30초 창으로 번갈아 가며, 카메라에서 4~19 m 떨어진 스킨드 몬스터 30마리를 두었다. 바이어스 0은 5 m의 몬스터를 LOD1에, 8 m부터는 LOD2에 두었고, 그려진 프리미티브의 스켈레탈 몫을 78% 줄였다(222만에서 60만). 애니메이션 워커 시간은 45% 줄었고(프레임당 4.67에서 2.57 ms, 노이즈 폭 0.17), 게임 스레드 애니메이션 줄은 27% 줄었고, 프레임당 추출된 애니메이션은 61에서 38로 줄었다. 조용한 머신에서 한 세 번째 실행도 둘 다 0.1 ms 안에서 반복되었다. GPU 시간 차이는 노이즈 안에 머물렀다(0.0과 -1.3 ms, 같은 설정 내 폭은 약 2 ms). 게임 스레드 총합은 1.2~1.6 ms 낮았지만 노이즈 폭의 두 배 안이었는데, 창마다 0.5에서 4 ms 사이로 뛰는 관련 없는 게임 스레드 줄이 폭을 넓게 유지했다. 어떤 메시도 LOD가 바뀌지 않는 장면의 대조 실행은 어느 줄에서도 차이가 없었다. 실제 던전 방에서는 몬스터 세 마리만 LOD가 바뀌었고, 렌더된 스킨드 정점의 60%는 LOD가 하나뿐인 소품 메시의 것이었다. 프로파일 줄이 사라지면 엔진 기본 스케일러빌리티가 가장 낮은 시야 거리 단계에 주는 바이어스 2는 로컬 1인칭 캐릭터를 LOD2에 두었고, 거기서 주먹이 펼쳐진 납작한 손으로 렌더되었다. 두 번째 클라이언트의 리더 메시와 부품은 소스 점검에서는 LOD0에 머물 것으로 예상했지만 실행 중인 게임에서 보였고 6 m에서 LOD1, 10 m부터 LOD2로 내려갔다. LOD가 셋인 멈춘 소품 메시 셋은 `r.SkeletalMeshForceLOD 1` 아래에서 LOD0에 머물렀다. 플레이어 바디 메시 하나는 세 LOD의 정점이 1,707, 1,706, 1,706개였다. 패키지 클라이언트가 아니라 에디터 플레이이며, 세 번의 실행이 프리미티브 수를 재현했다.

같은 UE 5.8 게임에서 2026-12-10에 확인했다(같은 에디터 플레이 설정, 클라이언트 둘). 생성자가 숨긴 플레이어 리더는 블루프린트 클래스 기본값으로 완전 투명한 마스크드 언릿 머티리얼, 그림자 드리우기 끔, 숨김 그림자 켬으로 보이게 되어 있었다. 2023년에 그렇게 한 커밋은 플레이어 LOD가 바뀌지 않는 문제의 수정으로 제목이 붙어 있었다. 두 번째 클라이언트의 리더와 부품 다섯 개는 바이어스 0에서 3.7 m에 LOD0, 10.2 m에 LOD2였다. 같은 캐릭터가 15 m 밖에서 죽어 틱이 꺼지고 `bNoSkeletonUpdate`가 설정되어 멈추면, 리더와 부품은 15, 10, 6, 3.5 m에서 모두 LOD2에 머물렀고 LOD0, 1, 2를 강제해도 아무것도 바뀌지 않았다. 전날의 실행에서 리더가 숨겨지고 컴포넌트가 틱하던 씬 캡처 대상은 17 m와 536 m에서 LOD0에 머물렀고, 강제하면 LOD1을 택했으며, 강제를 해제한 뒤의 모든 덤프에서 LOD1을 유지했다. 리더 틱이 꺼진 캡처 대상은 강제해도 LOD0에 머물렀다. 리더 없이 붙은 부품과 든 아이템은 소스에서만 추적했고(`bSyncAttachParentLOD` 기본값과 `UpdateLODStatus_Internal`에서의 사용), 시험 캐릭터는 아이템을 들고 있지 않았다.

UE 5.8 소스 점검(2026-12-10), 멈춘 메시를 그 자리에서 갱신하는 설계용: `SkinnedMeshComponent.cpp` 1514행(렌더 전송 조건), 1590-1597행(`ClearMotionVector`), 1863-1867행(틱에서 기록되는 `bRecentlyRendered`), 1880-1887행과 1927-1930행(`UpdateFollowerComponent`를 통한 팔로워 렌더 갱신), 4703-4706행과 4845-4852행(리더가 밀고 팔로워는 건너뜀), 4762-4766행과 507행(어태치 동기화 자식이 부모를 읽음, 기본 켜짐). `SkeletalMeshComponent.cpp` 2892-2911행과 2942-2949행(최적화 건너뛰기와 틱 함수 없는 평가), 5193-5199행(포스트 프로세스 인스턴스의 LOD 임계값). 독립 설계 리뷰가 렌더 전송, 에디터가 가린다는 점, 물리 포즈 항목을 찾아냈다. 그 날짜에는 갱신 단계 중 어느 것도 실행하지 않았다.

2026-12-11에 같은 UE 5.8 게임에서 구현하고 실행했다(에디터 플레이, 전용 서버 월드와 클라이언트 하나 또는 둘로 한 네트워크 플레이, 오프스크린 렌더링). 클라이언트 쪽 0.5초 타이머가 지난 1초 안에 화면에 그려진 멈춘 리더의 LOD를 다시 골랐고, 팔로워와 기록된 물리 상태가 시뮬레이션 중이던 메시를 건너뛰었고, 어태치 부모를 먼저 정렬했고, 변경이 있으면 `bRecentlyRendered`를 설정하고 `RefreshBoneTransforms` 호출 한 번 동안 업데이트 레이트 최적화를 끄고 팔로워에 `UpdateFollowerComponent`를 호출했다. 같은 날 소스를 읽어 지침의 두 가지 단순화를 확인했다. `RefreshBoneTransforms`는 `bNoSkeletonUpdate`를 무시하고(`SkeletalMeshComponent.cpp`, 틱 경로 검사만), 리더의 `UpdateLODStatus_Internal`은 무시 플래그가 있는 팔로워를 설정하고 그 변경을 반환한다(`SkinnedMeshComponent.cpp` 4842-4852행). 15 m 밖에서 래그돌 없이 멈춘 몬스터 시체는 이제 바이어스 0에서 15 m와 10 m에 LOD2, 5.5 m와 3 m에 LOD1을 보였다. 이전 실행은 모든 지점에서 LOD2였다. `r.SkeletalMeshForceLOD 1`이 이제 적용되었고, 바이어스 -10은 모든 지점에서 LOD0을 주었으며, 틱 꺼짐과 `bNoSkeletonUpdate`는 내내 유지되었다. 물리를 끈 뒤 멈춘 래그돌 시체는 모든 바이어스에서 멈춘 LOD에 머물렀고, 이는 물리 제외와 일치한다(직접 관찰하지는 않았다). 자동화된 네트워크 플레이 테스트 둘이 통과했다. 멀리서 멈춘 플레이어 시체는 관찰자가 다가가자 더 좋은 LOD를 택했고, 멈춘 몬스터 시체에 준 강제 LOD는 적용되었다. 둘 다 본이 갱신되었고 공유 본은 멈춘 포즈와 2 cm 안이었다. 타이머 시작을 끄면 둘 다 LOD 검사에서 실패했다. `GIsEditor`가 렌더 전송을 강제하지 않는 패키지 클라이언트에서 그려지는 LOD는 확인하지 않았고, 프레임 비용도 측정하지 않았다.

UE 5.8 소스 점검(2026-12-14), 전역 음수 바이어스를 제거하는 설계용: `SkinnedMeshComponent.cpp` 273-276행(`a.URO.ForceInterpolation` 기본 0), 323-348행(`bShouldUseLodMap`인 보이는 메시는 LOD의 프레임 건너뛰기를 택하고, 평가 간격은 건너뛰기에 1을 더한 값), 367행(업데이트 간격은 평가 간격과 같음), 6066-6077행(`MaxEvalRateForInterpolation` 미만에서만 보간, `EngineTypes.h` 기본 4). `SkeletalRender.cpp` 138-142행(썸네일과 포커스 없는 뷰만 원하는 LOD에서 제외되므로 씬 캡처 뷰도 투표함). 독립 설계 리뷰가 이 읽기를 확인했다. 아무것도 실행하지 않았다. 끊김은 간격과 임계값에서 추론한 것이고 관찰한 것이 아니다.
