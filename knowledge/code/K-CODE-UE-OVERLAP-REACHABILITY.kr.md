# 어떤 상태의 액터가 Unreal 트리거와 겹치기 시작할 수 있는가, 그리고 이를 판단하려면 무엇을 읽어야 하는가

- ID: K-CODE-UE-OVERLAP-REACHABILITY
- 종류: method
- 상태: active
- 확인일: 2026-12-09
- 범위: 게임플레이 트리거로 쓰는 Unreal Engine 5 primitive component overlap 이벤트(OnComponentBeginOverlap, ReceiveActorBeginOverlap)에서, overlap 핸들러에 빠진 상태 검사가 실제로 도달 가능한지 판단할 때. Unreal Engine 5.8 소스로 확인했다.
- 요약: Unreal은 두 컴포넌트가 모두 overlap 이벤트를 만들고, 쿼리 콜리전이 켜져 있고, 서로의 object type에 대한 두 응답 중 작은 값이 Overlap일 때만 컴포넌트 overlap을 만든다. 죽었거나 숨겨졌거나 은퇴한 액터가 트리거 핸들러에 닿을 수 있는지 판단하려면, 클래스 기본값이 아니라 런타임에 걸려 있는 프로파일을 두 액터의 모든 primitive에서 읽는다.

## 지침

트리거 핸들러는 자격이 있는 액터만 들어온다고 믿는 경우가 많다. 예를 들어 죽은 캐릭터는 출구로 걸어 들어오지 않는다고 본다. 빠진 자격 검사를 실제 버그로 볼지 일관성 정리로 볼지 정하기 전에, 자격 없는 액터가 overlap을 시작할 수 있는지부터 판단한다.

Unreal은 두 컴포넌트 사이의 응답을 두 값의 최솟값으로 계산한다. 컴포넌트 A가 B의 object type에 보이는 응답과, B가 A의 object type에 보이는 응답이다(Ignore < Overlap < Block). overlap 이벤트가 나려면 그 최솟값이 정확히 Overlap이어야 하고, 두 컴포넌트 모두 `GetGenerateOverlapEvents()`가 true이고 쿼리 콜리전이 켜져 있어야 한다. 프로파일이 나열하지 않은 채널은 그 채널의 프로젝트 기본값(엔진 설정의 `DefaultChannelResponses`)을 따르고, 커스텀 채널의 기본값은 Ignore인 경우가 많다.

다음 값들을 문제가 되는 상태에서 읽는다.

1. **트리거의 런타임 프로파일.** 많은 트리거가 `NoCollision`으로 만들어지고 열릴 때 프로파일을 바꾼다(`SetCollisionProfileName`에 `bUpdateOverlaps`를 true로 주면 이미 안에 있는 것들과 overlap을 다시 평가한다). 이때 클래스 기본 object type은 의미가 없다. 그래프나 코드가 설정하는 프로파일 이름과, 그 프로파일의 object type과 응답을 읽는다.
2. **자격 없는 상태에 있는 액터의 모든 primitive.** 캡슐만 몸체가 아니다. 메시, 붙은 아이템 메시, 히트 볼륨도 `OtherActor` overlap을 만든다. 각각에 대해, 액터가 그 상태(사망, 은퇴, 관전)에 들어갈 때 설정되는 프로파일을 핸들러가 도는 머신 기준으로 읽는다. 서버 전용 핸들러라면 클라이언트 전용 래그돌 프로파일은 상관없다.
3. **상태 변경과 프로파일 변경의 순서.** 자격 플래그가 한 호출에서 바뀌고 콜리전 프로파일은 나중 프레임에 바뀌면, 그 사이에 overlap이 시작될 수 있다. 두 변경이 같은 동기 호출 경로에서 일어나는지 확인한다.
4. **같은 함수로 들어가는 다른 길.** overlap으로는 닿을 수 없어도 콘솔 명령, 디버그 명령, 스크립트 호출이 같은 핸들러나 그 핸들러가 부르는 함수에 닿을 수 있다.

모든 길이 막혀 있으면 빠진 검사는 일관성 정리다. 그래도 되돌릴 수 없는 상태 변경이 일어나는 곳에 검사를 두는 편을 고른다. 그래야 나중에 생기는 호출처나 콜리전 수정이 그 길을 다시 열지 않는다.

## 적용 조건과 예외

- `GetCollisionResponseToComponent`의 엔진 코드 주석은 static object type의 특별 처리를 설명하지만, Unreal Engine 5.8의 함수 본문은 단순 최솟값을 돌려준다. 주석을 믿지 않는다.
- 어느 한쪽 컴포넌트가 `NoCollision`이면 `GetCollisionResponseToComponent`는 Ignore를 돌려준다.
- sweep과 trace는 overlap 이벤트와 별개다. 프로파일이 트리거의 object type을 무시해도 채널이나 object type으로 하는 쿼리는 그 액터를 찾을 수 있다.
- 프로파일과 채널 기본 응답은 프로젝트 설정이다. `EditProfiles` 줄로 고친 프로파일은 기본 정의와 합쳐진다. 둘 다 읽는다.
- Unreal Engine 5.8 소스와 한 프로젝트의 설정 파일, Blueprint 텍스트를 읽어 확인했다. 실행 중인 월드에서의 런타임 동작은 그 확인에서 시험하지 않았다.

## 확인 방법

- 작은 표를 만든다. 트리거의 런타임 object type과 액터 type에 대한 응답, 그리고 자격 없는 상태에서 액터의 primitive마다 object type과 트리거 type에 대한 응답을 적는다. 짝의 최솟값이 결론을 정한다.
- 트리거 그래프의 overlap 경로(authority 분기, 캐스트, 태그 쿼리)와 핸들러 반환값이 바꾸는 것(예: 출구 인원 카운트)을 확인한다.
- 상태 플래그와 콜리전 변경이 한 호출 안에서 일어나는지 확인하거나, 그 사이의 프레임 틈을 찾는다.
- 잘못된 입력이 닿지 않는다고 결론 내리기 전에, 디버그 명령과 GM 명령 핸들러를 포함해 검사 대상 함수의 모든 호출처를 찾는다.
- 설계가 이 사실에 기대고 있다면, 프로파일 짝이 계속 겹치지 않음을 확인하는 정적 자동화 테스트가 싼 보호책이다. 자격 검사가 함수 안으로 들어가면 이 테스트는 필요 없다.

## 근거

- Unreal Engine 5.8 소스 `Engine/Source/Runtime/Engine/Private/Components/SceneComponent.cpp` 3070-3096행: `USceneComponent::GetCollisionResponseToComponent`는 어느 한쪽에 콜리전이 없으면 Ignore를, 아니면 서로의 object type에 대한 두 응답의 `FMath::Min(MyResponse, OtherResponse)`를 돌려준다. 2026-12-09에 읽었다.
- 같은 엔진 `Engine/Source/Runtime/Engine/Private/Components/PrimitiveComponent.cpp` 223-231행: `CanComponentsGenerateOverlap`은 두 컴포넌트의 `GetGenerateOverlapEvents()`와, 컴포넌트 사이 응답이 `ECR_Overlap`인 것을 요구한다. 2026-12-09에 읽었다.
- 같은 엔진 `Engine/Source/Runtime/Engine/Classes/Engine/EngineTypes.h` 1348-1350행: 열거 순서는 `ECR_Ignore`, `ECR_Overlap`, `ECR_Block`이다. 2026-12-09에 읽었다.
- 작업 확인 2026-12-09(한 게임 프로젝트의 읽기 전용 조사이며 프로젝트 이름은 그 프로젝트에 둔다): 출구 트리거 핸들러에 자격 검사가 없었다. 트리거의 클래스 기본값은 static object type의 `NoCollision`이었고, 그래프가 열릴 때 object type이 캐릭터 전용 채널인 프로파일로 바꿨다. 죽은 플레이어의 서버 캡슐 프로파일은 그 채널을 무시했고 서버 메시는 `NoCollision`이었으며, 사망 상태와 프로파일 변경이 한 호출 안에서 일어나서 시체는 핸들러에 닿을 수 없었다. 디버그 명령은 검사 없이 상태를 확정하는 함수에 닿았으므로, 핸들러가 아니라 그 함수 안에 검사를 두도록 권했다.
