---
id: K-CODE-UE-LEVEL-PLACED-ACTOR-TEST
title: 레벨에 배치된 액터의 시작 과정을 Unreal 자동화 테스트에서 재현하기
summary: 배치되는 클래스를 SpawnActorDeferred 로 스폰하고, 레벨이 직렬화하는 값과 부착 부모를 FinishSpawning 전에
  적용한 뒤, 배치 경로만 남기는 흔적을 단언한다. FinishSpawning 뒤에 넣은 값은 PreInitializeComponents 와,
  이미 플레이를 시작한 월드에서는 BeginPlay 를 놓친다.
kind: method
scope: 레벨이 배치하는 액터를 대신하는 Unreal Engine 5.8 C++ 자동화 테스트와 PIE 테스트. 다른 엔진 버전은 스폰 순서를
  다시 확인한다
keywords: ["UWorld::SpawnActorDeferred","UGameplayStatics::FinishSpawningActor","AActor::FinishSpawning","AActor::PostActorConstruction","AActor::PreInitializeComponents","AActor::BeginPlay","DispatchBeginPlay","AttachToActor","FindFProperty","SetObjectPropertyValue_InContainer","level-placed actor","spawner","test fixture","attach parent","placement path","assertion discrimination","레벨 배치","지연 스폰"]
status: active
checked_at: '2026-11-27'
context:
  engine: "UE 5.8 소스 빌드, Win64 에디터, 네트워크 PIE 자동화"
  verification: "프로젝트 테스트 한 쌍 통과와 엔진 소스 읽기. 다른 엔진 버전과 스트리밍 레벨은 확인하지 않음"
---

## Guidance

레벨에 배치된 액터는 컴포넌트가 초기화되기 전에 직렬화로 인스턴스 값을 받고 부착 부모 아래에 놓인다. 같은 클래스를 `SpawnActor` 로 스폰한 뒤 값을 넣거나 부착하는 테스트는 다른 시작 과정이다. 이미 플레이를 시작한 월드에서는 `SpawnActor` 가 돌아오기 전에 `AActor::FinishSpawning` 이 생성, `AActor::PostActorConstruction`(`PreInitializeComponents` 와 컴포넌트 초기화를 부름), `DispatchBeginPlay` 까지 실행한다. 그 호출 안에서 인스턴스 값을 읽거나 부착 사슬을 따라가는 코드는 기본값을 본다.

배치를 대신하려면:

1. 런타임 편의용 하위 클래스가 아니라 레벨이 배치하는 클래스를 `UWorld::SpawnActorDeferred` 로 스폰한다.
2. 마치기 전에, 레벨이 그 인스턴스에 직렬화하는 값만 넣는다. 그런 값이 setter 없는 protected 편집 프로퍼티면 리플렉션(`FindFProperty` 와 `SetObjectPropertyValue_InContainer`)으로 쓰는 것이 직렬화를 재현한다. 실제 흐름이 계산하는 런타임 상태를 같은 방법으로 넣지 않는다.
3. 레벨에서 그 액터가 놓이는 부모에 마치기 전에 부착한다(`AttachToActor`).
4. `UGameplayStatics::FinishSpawningActor`(또는 `FinishSpawning`)를 부른다. 결과는 돌아온 뒤에 읽는다.
5. 배치 경로는 그 경로만 남기는 흔적으로 단언한다. 예: 스폰된 오브젝트의 owner 클래스가 배치 클래스와 같은지, 부착 사슬로 찾은 부모에 등록됐는지. 스폰된 데이터를 그 데이터가 나온 원본과 비교하는 검사는 경로를 건너뛰어도 참이다.

## Applicability and exceptions

UE 5.8 소스에서 읽은 것: `FinishSpawning` 이 생성을 실행하고, 이어서 `PostActorConstruction` 이 `PreInitializeComponents` 를 부르며, 월드가 플레이를 시작했으면 `DispatchBeginPlay` 가 뒤따른다. 스트리밍 레벨과 함께 로드되는 액터는 다른 호출(`DispatchBeginPlay(bFromLevelStreaming)`)로 플레이를 시작한다. 이 방법은 레벨 스트리밍 순서, 에디터의 생성 스크립트 재실행, 쿡 플랫폼마다 다른 값을 재현하지 않는다. 월드가 아직 플레이를 시작하지 않았으면 `BeginPlay` 는 월드와 함께 나중에 돌므로 테스트가 그때까지 기다려야 한다.

## Checks

- 부착 단계나 직렬화 값을 빼고 테스트가 실패하는지 본다. 그래도 통과하면 그 단언은 배치를 관찰하지 않는다.
- owner 나 생성 주체 클래스를 레벨이 쓰는 클래스와 비교한다. 그 클래스는 고정값이 아니라 게임이 읽는 설정에서 읽는다.
- 테스트가 스폰된 오브젝트를 바꿀 때는 대신 놓은 부모와 스포너도 함께 지워, 뒤 단계가 배치 두 개를 보지 않게 한다.
- 픽스처 기록(현재 행이나 Id)은 스폰이 성공한 뒤에만 바꾼다.

## Evidence

- 엔진 소스, UE 5.8: `Runtime/Engine/Private/Actor.cpp` `AActor::FinishSpawning`(약 4391줄, 생성은 4432), `AActor::PostActorConstruction`(4447, `PreInitializeComponents` 는 4457, `DispatchBeginPlay` 는 4546), `Runtime/Engine/Classes/Engine/World.h` `SpawnActorDeferred`(3851), `Runtime/Engine/Classes/Kismet/GameplayStatics.h` `FinishSpawningActor`(71). 줄 번호는 로컬 빌드 하나의 것이고 릴리스마다 달라진다.
- 2026-11-27 로컬 프로젝트 실행: 네트워크 PIE 자동화 케이스 두 개가 이 방법으로 스포너 클래스를 링커 부모 아래 배치했다. 둘 다 통과했고, 스폰된 오브젝트는 스포너의 부착 사슬로 찾은 부모에 등록됐으며 owner 클래스가 설정의 배치 클래스와 같았다. 실행 전 리뷰에서 첫 버전의 검사가 스폰된 데이터를 그 원본 행과 비교해 배치 경로 없이도 통과한다는 것이 드러났고, owner 클래스 단언으로 바꿨다. Checks 의 일부러 빼 보는 확인은 추론만 했고 실행하지 않았다.
- [Epic, UWorld::SpawnActorDeferred](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UWorld/SpawnActorDeferred?application_version=5.8) · 관련 증거 유형: [Self-consistent evidence can hide an incorrect native result](../../records/code/R-CODE-UE-EVIDENCE-PROXY.md)
