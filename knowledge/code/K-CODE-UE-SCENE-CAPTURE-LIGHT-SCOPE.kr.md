---
id: K-CODE-UE-SCENE-CAPTURE-LIGHT-SCOPE
title: 같은 조명 채널을 쓰는 다른 캡처에, 한 Unreal 씬 캡처 전용 조명이 들어가지 않게 하는 방법
summary: 표시 전용 목록은 프리미티브만 거르고 조명은 거르지 않는다. 그래서 한 캡처를 위해 둔 조명이 범위 안에서 같은 조명 채널을 쓰는 다른 캡처의 피사체까지 비춘다. CaptureScene 을 직접 불러 그리는 캡처라면 호출 직전에 조명을 켜고 직후에 끈다. 이 호출은 그리기 전에 밀린 렌더 상태를 먼저 반영하므로 조명은 정확히 그 한 번의 그리기에만 들어간다.
kind: method
scope: Unreal Engine 5 에서 게임 스레드가 CaptureScene 으로 필요할 때만 그리는 USceneCaptureComponent2D, USceneCaptureComponentCube 와 그 캡처만을 위한 로컬 조명. 직접광 기준
keywords: [USceneCaptureComponent2D, USceneCaptureComponentCube, CaptureScene, CaptureSceneDeferred, SendAllEndOfFrameUpdates, ShowOnlyActors, ShowOnlyComponents, PRM_UseShowOnlyList, ESceneCapturePrimitiveRenderMode, ULocalLightComponent, SetVisibility, lighting channel, bCaptureEveryFrame, scene capture, portrait capture, preview studio, light leak, light isolation]
status: active
checked_at: "2026-12-07"
context:
  engine: Unreal Engine 5.8 소스
---

## Guidance

**왜 조명이 새는가.** `PRM_UseShowOnlyList` 와 `ShowOnlyActors`, `ShowOnlyComponents` 는 캡처가 어떤 프리미티브를 그릴지를 정한다. 그 프리미티브에 어떤 조명이 닿을지는 정하지 않는다. 조명은 평소대로 씬이 고른다. 기준은 범위, 표시 여부, 조명 채널이다. 캡처 장치 여러 개가 가까이 서 있고 같은 조명 채널을 쓰면, 각 장치의 조명이 다른 장치의 피사체에도 닿는다. 그 결과 어느 이웃이 켜져 있느냐에 따라 그림이 더 밝거나 색이 달라진다.

**조명을 한 번의 그리기로 한정한다.** 캡처를 `CaptureScene` 직접 호출로 그린다면, 장치의 조명을 평소에 숨겨 두고 호출을 감싼다.

1. 장치의 조명에 `SetVisibility(true)`.
2. `CaptureScene()`.
3. 같은 조명에 `SetVisibility(false)`.

`CaptureScene` 은 렌더를 만들고 실행하기 전에 `UWorld::SendAllEndOfFrameUpdates` 를 부른다. 그래서 1번의 표시 변경이 이 그리기 전에 씬에 반영된다. 3번의 변경은 다음에 그려지는 것보다 먼저 반영된다. 다음 직접 캡처는 밀린 상태를 스스로 반영하고, 메인 뷰는 프레임 끝 갱신 뒤에 그려지기 때문이다. 따라서 같은 프레임에 두 장치가 찍어도 서로의 조명을 보지 않는다.

시작할 때도 조명을 한 번 숨긴다. 첫 캡처 전의 상태가 캡처 사이의 상태와 같아진다.

**조명은 이름이 아니라 구조로 모은다.** "캡처 컴포넌트 바로 아래에 붙은 조명"(또는 다른 명시적 부착 규칙)을 켜고 끄는 대상으로 삼고, 캡처별로 조명을 조정하는 다른 코드도 같은 목록을 쓴다. 이 규칙은 콘텐츠 제작자가 읽는 곳에 적는다. 다른 곳에 붙인 조명은 숨겨지지 않아 샌다.

## Applicability and exceptions

- `CaptureScene` 에 대해 성립한다. `CaptureSceneDeferred` 와 `bCaptureEveryFrame` 은 조명을 다시 끄는 코드보다 늦게, 프레임 뒤쪽에서 그린다. 그래서 이렇게 감싸도 조명이 한정되지 않는다. 그런 경우에는 조명 채널을 나누거나 거리를 둔다.
- 로컬 조명의 직접광에 대해 확인했다. 여러 프레임에 걸쳐 쌓이는 효과(시간 누적 이력, 캐시되거나 가상화된 섀도 맵, Lumen 간접광과 반사)는 한 번만 존재하는 조명에 다르게 반응할 수 있다. 기대기 전에 항상 켜 둔 결과와 눈으로 비교한다.
- 조명 채널은 독립된 묶음을 몇 개만 준다. 수가 정해진 소수의 장치는 나눌 수 있지만, 수를 모르는 장치 풀에는 맞지 않는다. 그럴 때 그리기 단위의 표시 전환이 더 낫다.
- 표시를 바꾸면 캡처마다 조명의 렌더 상태가 다시 만들어진다. 가끔 필요할 때 찍는 캡처에는 괜찮고, 매 프레임 그리는 캡처에는 맞지 않는다.
- 보이지 않거나 디테일 모드로 걸러진 캡처는 `CaptureScene` 이 상태 반영도 렌더도 하지 않고 돌아온다. 그래도 3번에서 조명을 다시 숨기므로 남는 상태는 없다.

## Checks

- 장치 두 개를 가까이 두고, 한쪽에 피사체가 대기하는 동안 다른 쪽을 찍는다. 대기 중인 피사체와 찍힌 그림의 밝기가 이웃의 상태에 따라 달라지면 안 된다.
- 고정값이 아니라 효과의 방향을 자동화한다. 조명이 숨겨져 있어야 할 때 장치의 렌더 타깃에 한 번 그리고, 정상 캡처 경로로 한 번 그린 뒤, 두 그림의 평균 픽셀 밝기를 읽어 정상 그림이 뚜렷하게 더 밝은지 본다. 초상의 대부분은 배경이므로 문턱값은 느슨하게 둔다.
- 캡처가 끝난 뒤, 켜고 끄는 대상 조명이 모두 표시되지 않는 상태인지 단언한다.
- 그림이 항상 켜 둔 버전보다 어두워 보이면, 조명 세기를 바꾸기 전에 위에 적은 누적 효과부터 의심한다.

## Evidence

- Unreal Engine 5.8 소스, `Engine/Source/Runtime/Engine/Private/Components/SceneCaptureComponent.cpp`: `USceneCaptureComponent2D::CaptureScene` 과 `USceneCaptureComponentCube::CaptureScene` 은 둘 다 `World->SendAllEndOfFrameUpdates()` 를 부른 다음 씬 렌더 빌더를 만들고 실행한다. `CaptureSceneDeferred` 는 컴포넌트를 대기열에 넣기만 한다. 2026-12-07 에 읽음.
- 같은 엔진, `Engine/Source/Runtime/Engine/Classes/Components/SceneCaptureComponent.h`: `ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList` 의 설명은 표시 전용 목록의 프리미티브만 그린다는 것이다.
- 2026-12-07 에 그 엔진을 쓰는 한 프로젝트의 필요할 때만 찍는 초상 캡처 장치로 시험했다. 네트워크 에디터 플레이 자동화 실행에서, 장치의 조명이 숨겨진 동안 그린 그림의 평균 밝기는 0.49 였고 감싼 자체 캡처의 평균 밝기는 6.41 이었다. 감싼 조명이 자기 그리기에는 들어가고 그 밖에서는 빠진다는 것을 보여 준다. 장치 두 개가 함께 켜진 상태의 이웃 격리와, 항상 켜 둔 조명과의 눈 비교는 그 실행에서 재지 않았다.
