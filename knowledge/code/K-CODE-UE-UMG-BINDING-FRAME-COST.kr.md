---
id: K-CODE-UE-UMG-BINDING-FRAME-COST
title: Unreal UMG 속성 바인딩은 언제 실행되며, Invalidation Box와 Hidden 가시성은 왜 이를 막지 못하는가?
summary: UMG 속성 바인딩은 Slate 속성이 되어, 직접 또는 부모를 통해 Collapsed가 아닌 모든 위젯에서 매 프레임 다시 평가된다. Invalidation Box 안에서도 속성 갱신은 돌고, Hidden 위젯도 그 비용을 낸다. 자주 보이거나 비싼 바인딩은 변경 이벤트가 부르는 setter로 바꾸고, 보이지 않는 동안 비용이 없어야 하는 위젯은 Collapsed로 둔다.
kind: reference
scope: 게임 스레드의 Unreal Engine 5 UMG, Slate 런타임 위젯. 엔진 소스 읽기이며 측정한 비용이 아니다
keywords: [UMG property binding, function binding, Slate attribute, TSlateAttribute, FSlateAttributeMetaData, UpdateExceptVisibilityAttributes, UpdateOnlyVisibilityAttributes, SWidget::Prepass_ChildLoop, Invalidation Box, UInvalidationBox, SInvalidationPanel, FSlateInvalidationRoot, ESlateVisibility, Hidden, Collapsed, world widget screen layer, Slate.WorldWidgetIgnoreNotVisibleWidgets, per-frame binding, 바인딩, 매 프레임, 인밸리데이션]
status: active
checked_at: "2026-12-10"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 source)
---

## 지침

UMG 위젯의 속성 바인딩(Text, Visibility, Color 등에 묶은 Blueprint 함수나 속성)은 밑에 있는 `SWidget`의 Slate 속성으로 저장된다. Slate는 매 프레임 레이아웃 중에 이 속성들을 갱신한다.

- 빠른 경로 인밸리데이션이 없으면 `SWidget::Prepass_ChildLoop`가 먼저 각 자식의 가시성 속성을 갱신하고, 자식이 `Collapsed`가 아니면 나머지 속성도 모두 갱신한다. `Hidden`은 `Collapsed`가 아니므로, Hidden 위젯도 모든 바인딩을 평가하고 prepass에 참여한다.
- Invalidation Box(`FSlateInvalidationRoot`) 안에서도 속성 순회는 매 프레임 돈다. 직접 또는 부모를 통해 접힌(collapsed) 위젯만 가시성 외 속성을 건너뛴다. 따라서 Invalidation Box는 그리기와 레이아웃을 캐시하지만, 바인딩을 이벤트 구동으로 만들지는 않는다.

그래서 바인딩은 함수 내용과 관계없이, 보이거나 Hidden인 인스턴스마다 프레임당 한 번 평가된다. 동기 에셋 조회, 텍스트 서식, 문자열 결합, 컨테이너 순회를 하는 바인딩은 그 작업이 프레임 레이트와 인스턴스 수(목록 항목, 툴팁, 이름표)만큼 곱해진다.

값은 데이터를 바꾸는 이벤트(아이템, 단계, 속성 변경)에서 위젯에 설정하는 쪽을 택한다. 보이지 않는 위젯의 비용을 없애려면, 레이아웃이 그 자리를 유지해야 하는 경우가 아니라면 `Hidden` 대신 `Collapsed`로 둔다.

화면 레이어에 그리는 월드 공간 위젯은 매 프레임 따로 배치 단계를 거친다. 확인한 엔진에서는 `Slate.WorldWidgetIgnoreNotVisibleWidgets`(기본값 false)를 켜지 않으면 보이지 않는 위젯도 이 단계를 처리한다.

## 적용 범위와 예외

- 부모를 통해 이미 접힌 위젯은 가시성 외 바인딩을 건너뛰므로, 닫힌 패널 안의 바인딩은 싸다. 보여질 때만 존재하는 툴팁 위젯은 그때만 바인딩을 실행한다.
- 영구 위젯 하나에 있는 싼 바인딩(캐시된 멤버 하나 읽기)은 보통 바꿀 가치가 없다. 평가 비용 x 인스턴스 수 x 보이는 시간으로 변환 순위를 매긴다.
- 바인딩을 이벤트 구동 setter로 바꾸면 값이 갱신되는 시점이 달라진다. 바인딩이 읽던 입력을 모두 나열하고 입력마다 계기를 주고, 갱신을 테스트한다. 빠진 입력은 낡은 값이 된다.
- 엔진 버전마다 빠른 경로 세부가 다르다. 엔진이 바뀌면 인용한 함수를 다시 확인한다.

## 점검

- 위젯 클래스마다 바인딩 수를 세고(Blueprint 에셋에서는 delegate 바인딩 목록), 가볍지 않은 함수를 부르는 바인딩을 찾는다.
- Slate 채널을 켠 Unreal Insights나 `stat slate`로 위젯이 보일 때, Hidden일 때, Collapsed일 때의 프레임 비용을 비교한다.
- 변환한 뒤 입력 변경이 모두 위젯에 닿는지 테스트한다. 처음 생성할 때와 목록 풀에서 재사용할 때도 포함한다.

## 근거

- Unreal Engine 5.8 소스(release/5.8.0p5), 2026-12-10 읽음: `Engine/Source/Runtime/SlateCore/Private/Widgets/SWidget.cpp` 1840-1864줄. `SWidget::Prepass_ChildLoop`가 가시성 속성을 갱신한 뒤, 가시성이 `Collapsed`가 아닌 자식의 다른 속성을 갱신한다.
- 같은 소스: `Engine/Source/Runtime/SlateCore/Private/FastUpdate/SlateInvalidationRoot.cpp` 1103-1126줄. 인밸리데이션 루트의 속성 순회가 간접적으로 접힌 경우가 아니면 가시성을, 접힌 경우가 아니면 다른 속성을 갱신한다.
- 같은 소스: `Engine/Source/Runtime/UMG/Private/Slate/SWorldWidgetScreenLayer.cpp` 23줄. `Slate.WorldWidgetIgnoreNotVisibleWidgets` 기본값은 false다.
- 작업 확인 2026-12-10(Unreal Engine 5.8 게임 프로젝트의 읽기 전용 조사): 런타임 위젯 Blueprint 수백 개가 바인딩을 가지고 있었다. 매 프레임 동기 데이터 조회를 하는 툴팁 하위 위젯 바인딩과, Hidden 상태로 매 프레임 배치되는 이름표가 있었다. 위젯은 바꾸지 않았고 측정하지 않았다.
- 속성 바인딩과 인밸리데이션에 관한 Epic 문서: https://dev.epicgames.com/documentation/unreal-engine/property-binding-for-umg-in-unreal-engine , https://dev.epicgames.com/documentation/unreal-engine/invalidation-in-slate-and-umg-for-unreal-engine
