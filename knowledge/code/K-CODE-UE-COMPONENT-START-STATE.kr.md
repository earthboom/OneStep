# 생성자에서 끈 Unreal 컴포넌트가 스폰 뒤에도 tick하거나 캡처하는 이유

- **ID:** K-CODE-UE-COMPONENT-START-STATE
- **요약:** 스폰 시점의 컴포넌트 tick과 활성 상태는 생성자의 `SetComponentTickEnabled` 호출이 아니라 `bStartWithTickEnabled`와 `bAutoActivate`가 정한다. 씬 캡처 컴포넌트는 여기에 더해 기본값이 매 프레임 캡처, 이동 시 캡처다.
- **종류:** reference
- **범위:** 기본 서브오브젝트로 만든 Unreal Engine 5 액터 컴포넌트(`USceneCaptureComponent2D` 포함), 네이티브 C++ 생성자와 Blueprint 기본값
- **상태:** active, 확인일 2026-12-08
- **맥락:** Unreal Engine 5.8 소스

## 지침

**스폰 시점의 tick.** 컴포넌트가 tick 함수를 등록할 때 엔진은 `SetTickFunctionEnable(bStartWithTickEnabled || IsTickFunctionEnabled())`로 켠다. 그래서 `PrimaryComponentTick.bStartWithTickEnabled`가 true인 채로 생성자에서 `SetComponentTickEnabled(false)`를 부르면 등록 때 되돌려지고, 컴포넌트는 매 프레임 tick한다. tick을 끈 채로 시작하려면 생성자에서 `PrimaryComponentTick.bStartWithTickEnabled = false`로 둔다(나중에 코드가 tick을 켠다면 `bCanEverTick`은 true로 둔다). 등록 뒤의 런타임 `SetComponentTickEnabled`(예: `BeginPlay`)는 효과가 있다.

**활성화.** 등록 뒤 컴포넌트가 활성인지는 `bAutoActivate`가 정한다. `UActorComponent::Deactivate`는 컴포넌트가 활성일 때만 tick을 끄고 활성 플래그를 지운다. 비활성 컴포넌트에 부르면 아무 일도 하지 않는다.

**씬 캡처 기본값.** `USceneCaptureComponent`는 `bCaptureEveryFrame = true`, `bCaptureOnMovement = true`, `bAutoActivate = true`로 시작하고 tick할 수 있다. 활성인 동안 `bCaptureEveryFrame`이 켜져 있으면 `USceneCaptureComponent2D::TickComponent`가 매 프레임 `CaptureSceneDeferred()`를 예약한다. `bCaptureEveryFrame`이 꺼지고 `bCaptureOnMovement`가 켜져 있으면 컴포넌트의 렌더 트랜스폼이 갱신될 때마다(예: 애니메이션하는 본에 붙었을 때) 캡처를 예약한다. 코드가 요청할 때만 그리는 캡처라면 생성자에서 셋 다 false로 두고 `CaptureScene`(또는 `CaptureSceneDeferred`)을 명시적으로 부른다. 형제 캡처 클래스를 함께 읽는다. 한 프로젝트 안에서도 한 클래스는 이렇게 하고 다른 클래스는 기본값에 조용히 기대는 경우가 흔하다.

## 적용 범위와 예외

- Blueprint 하위 클래스나 배치된 인스턴스가 이 기본값을 덮을 수 있다. 런타임 동작에 대한 결론은 C++ 생성자뿐 아니라 Blueprint나 인스턴스 값도 필요하다.
- 기본 클래스 생성자도 `PrimaryComponentTick`을 쓴다. 어느 값이 이기는지 정하기 전에 생성자 사슬 전체를 읽는다.
- 데디케이티드 서버: 씬 캡처 컴포넌트는 `bAllowTickOnDedicatedServer = false`라 시작 상태와 관계없이 데디케이티드 서버에서 tick하지 않는다.
- begin play를 다르게 디스패치하는 테스트 월드(예: 임시 자동화 월드)는 tick을 다른 시점에 등록할 수 있다. 생성 직후가 아니라 begin play 뒤에 tick 상태를 확인한다.

## 확인

- 생성자에서 `SetComponentTickEnabled(false)`를 찾고 같은 생성자 사슬의 `bStartWithTickEnabled`를 확인한다. 시작 플래그가 true인 채의 생성자 호출은 죽은 코드다.
- 씬 캡처 owner마다 `bCaptureEveryFrame`, `bCaptureOnMovement`, `bAutoActivate`(C++와 Blueprint)와 `CaptureScene`을 부르는 코드를 나열한다. 명시적 호출자가 없고 기본 플래그인 캡처는 활성인 동안 매 프레임 그린다.
- "begin play 뒤 컴포넌트가 tick하지 않는다"를 단언하는 테스트는 생성자 실수를 잡는다. 생성자 호출만 단언하는 테스트는 잡지 못한다.

## 근거

2026-12-08 UE 5.8 소스 확인: `ActorComponent.cpp` 1742-1750행(tick 등록이 `bStartWithTickEnabled || IsTickFunctionEnabled()`를 씀), 2824-2833행(`Deactivate`는 `ShouldActivate()`가 false일 때만 동작), `SceneCaptureComponent.cpp` 168-176행과 645-653행(생성자 기본값), 722-748행(`SendRenderTransform_Concurrent`는 매 프레임 캡처가 아닐 때 이동 시 캡처, `TickComponent`는 매 프레임 캡처). 같은 날 UE 5.8 게임의 읽기 전용 조사 작업에서 확인: 생성자 세 곳이 시작 플래그가 true인 채로 `SetComponentTickEnabled(false)`를 불렀고, 그 게임의 기존 자동화 테스트가 새 메시가 begin play 뒤 tick한다고 단언하고 있었다. 캡처 클래스 다섯 중 둘은 `bAutoActivate = false`, 하나는 세 플래그를 모두 설정, 둘은 기본값에 기댔다. 실행이나 측정은 하지 않았다.
