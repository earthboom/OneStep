---
id: K-CODE-UE-TIMELINE-DIRECTION-PROPERTY
title: 네이티브 FTimeline의 방향 프로퍼티가 Forward로 남는 이유와 재생 방향을 확실하게 읽는 방법
summary: FTimeline은 SetPropertySetObject로 프로퍼티 대상 객체를 받았을 때만 SetDirectionPropertyName이 가리키는 멤버에 값을 쓴다. 대상 객체가 없으면 멤버는 0(Forward)으로 남고, Backward로 분기하는 종료 처리기는 실행되지 않는다. 타임라인에 IsReversing으로 직접 묻거나 프로퍼티 대상 객체를 유지한다.
kind: reference
scope: FTimeline을 직접 가진(또는 C++에서 UTimelineComponent를 구동하는) Unreal Engine 5 네이티브 코드가 업데이트나 종료 콜백에서 재생 방향을 읽는 경우
keywords: [FTimeline, UTimelineComponent, SetDirectionPropertyName, SetPropertySetObject, ETimelineDirection, Forward, Backward, IsReversing, SetPlaybackPosition, SetTimelineFinishedFunc, AddInterpFloat, PropertyName, reverse finished, cleanup never runs]
status: active
checked_at: "2026-12-09"
context:
  engine: Unreal Engine 5.8 source
---

## 지침

`FTimeline`에는 선택 기능인 리플렉션 쓰기 두 가지가 있고, 둘은 스위치 하나를 같이 쓴다.

- `AddInterpFloat(Curve, Func, PropertyName, TrackName)`(벡터와 색 변형 포함)은 트랙 값을 객체의 프로퍼티에 쓸 수 있다.
- `SetDirectionPropertyName(Name)`은 현재 `ETimelineDirection`을 객체의 byte 또는 enum 프로퍼티에 쓸 수 있다.

둘 다 `SetPropertySetObject(Object)`로 객체를 받았을 때만 쓴다. `FTimeline::SetPlaybackPosition`에서 방향 블록은 `if (DirectionPropertyName != NAME_None) { if (PropSetObject) { ... } }`다. 프로퍼티 대상 객체가 없으면 아무것도 쓰지 않고 로그도 남기지 않는다.

`TEnumAsByte<ETimelineDirection::Type>` 멤버를 두고 콜백에 넘기는 네이티브 코드에서 생기는 결과:

- 멤버는 초기값으로 남는다. `UObject` 멤버는 0으로 초기화되고 `Forward`가 첫 열거 값이므로, 역재생의 종료 콜백을 포함해 모든 콜백이 `Forward`를 알린다.
- "역재생이 끝나면 자원을 해제한다" 같은 로직은 `Backward`와 비교하므로 아무 표시 없이 실행되지 않는다. float 콜백은 계속 불리므로 재생 자체는 정상으로 보인다.

방향을 확실하게 아는 방법:

- 콜백 안에서 `FTimeline::IsReversing()`(또는 `UTimelineComponent::IsReversing()`)을 부른다. 타임라인 자신의 상태를 읽고 리플렉션이 필요 없다.
- 또는 `SetDirectionPropertyName`과 함께 `SetPropertySetObject(this)`를 유지하고, 이름으로 가리킨 프로퍼티가 그 객체의 리플렉션된 `UPROPERTY`인지 확인한다.

## 적용 범위와 예외

- Blueprint 타임라인 노드는 영향을 받지 않는다. Blueprint 컴파일러가 프로퍼티 대상 객체와 방향 변수를 연결한다.
- 프로퍼티 대상 객체가 있으면, `None`이 아닌 프로퍼티 이름을 가진 각 트랙은 그 객체의 실제 float(또는 벡터, 색) 프로퍼티를 가리켜야 한다. 아니면 엔진이 처음 쓸 때 `SetPlaybackPosition: No float property '<name>' in '<object>'`를 로그로 남긴다. 프로퍼티 대상 객체를 없애면 이 메시지가 사라지지만 방향 쓰기도 함께 꺼진다. 메시지만 없애려면 트랙의 프로퍼티 이름으로 `NAME_None`을 넘긴다.
- 방향 프로퍼티는 `SetPlaybackPosition` 중에 쓰이므로 가장 최근 틱의 방향을 반영한다. `IsReversing()`은 마지막 `Play` 또는 `Reverse` 호출을 반영한다.
- 그런 처리기가 해제하려던 자원(예: 카메라 포스트 프로세스 blendable)이 등록된 채 남았을 때 실제 비용이 드는지는 별개의 질문이고 측정이 필요하다.

## 점검

- 타임라인을 가진 클래스에서 `SetDirectionPropertyName`을 검색한다. 같은 타임라인에 `SetPropertySetObject` 호출이 없으면, 멤버에서 읽는 방향 값은 모두 `Forward`로 본다.
- `ETimelineDirection::Backward`로 분기하는 종료 또는 업데이트 처리기마다 그 분기가 해제하거나 되돌리는 것을 적고, 역재생이 끝까지 간 뒤 해제가 일어나는지 테스트한다. 재생 값이 움직였는지만 보지 말고 해제된 상태 자체를 단언한다.
- `SetPropertySetObject`를 지우는 변경을 리뷰할 때는 받아들이기 전에 방향을 읽는 곳을 적는다.

## 근거

- UE 5.8 소스, 2026-12-09에 읽음: `Engine/Source/Runtime/Engine/Private/Timeline.cpp`의 `FTimeline::SetPlaybackPosition`(프로퍼티 대상 객체를 한 번 가져옴. float 트랙의 프로퍼티 쓰기와 `No float property` 로그는 `if (PropSetObject)` 안. 방향 쓰기는 `if (DirectionPropertyName != NAME_None)` 다음 `if (PropSetObject)` 안), `FTimeline::SetPropertySetObject`, `FTimeline::SetDirectionPropertyName`. `Engine/Source/Runtime/Engine/Classes/Components/TimelineComponent.h`: `ETimelineDirection::Type`은 `Forward`를 첫 값으로 선언한다. `SetPropertySetObject`는 선택 사항으로 문서화되어 있다. `IsReversing`은 `FTimeline`과 `UTimelineComponent` 모두에서 public이다.
- 한 스튜디오 프로젝트, 2026-12-09 네트워크 PIE 클라이언트 월드에서 돌린 자동화 테스트: `FTimeline`을 가진 네이티브 객체가 `SetPropertySetObject` 없이 `SetDirectionPropertyName`을 불렀다. 0.3초 커브를 역재생한 뒤, `Backward`로 지키는 정리 코드는 그 단계의 대기 약 1분이 끝날 때까지 실행되지 않았고, 두 번째 테스트는 역재생이 커브 값을 실제로 구동하는 것을 확인했다. 프로젝트 이력에는 타임라인 메시지를 없애는 변경에서 `SetPropertySetObject` 호출이 지워진 것이 남아 있다. 콜백 시점의 멤버 값이 `Forward`였다는 것은 소스에서 도출한 것이고 직접 관찰하지는 않았다.
