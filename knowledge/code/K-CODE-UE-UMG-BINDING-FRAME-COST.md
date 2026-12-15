---
id: K-CODE-UE-UMG-BINDING-FRAME-COST
title: When does an Unreal UMG property binding run, and why do Invalidation Box and Hidden visibility not stop it?
summary: A UMG property binding becomes a Slate attribute that is re-evaluated every frame for each widget that is not Collapsed, directly or through a parent; an Invalidation Box still runs the attribute pass, and Hidden widgets still pay it. Replace hot or expensive bindings with setters driven by the change event, and use Collapsed for widgets that should cost nothing while invisible.
kind: reference
scope: Unreal Engine 5 UMG and Slate runtime widgets on the game thread; reading engine source, not a measured cost
keywords: [UMG property binding, function binding, Slate attribute, TSlateAttribute, FSlateAttributeMetaData, UpdateExceptVisibilityAttributes, UpdateOnlyVisibilityAttributes, SWidget::Prepass_ChildLoop, Invalidation Box, UInvalidationBox, SInvalidationPanel, FSlateInvalidationRoot, ESlateVisibility, Hidden, Collapsed, world widget screen layer, Slate.WorldWidgetIgnoreNotVisibleWidgets, per-frame binding, 바인딩, 매 프레임, 인밸리데이션]
status: active
checked_at: "2026-12-10"
context:
  engine: Unreal Engine 5.8 (release/5.8.0p5 source)
---

## Guidance

A property binding on a UMG widget (a Blueprint function or property bound to Text, Visibility, Color and similar) is stored as a Slate attribute on the underlying `SWidget`. Slate updates those attributes during layout each frame:

- Without fast-path invalidation, `SWidget::Prepass_ChildLoop` first updates each child's visibility attribute, then, when the child is not `Collapsed`, updates all its other attributes. `Hidden` is not `Collapsed`, so a Hidden widget still evaluates every binding and still takes part in prepass.
- Inside an Invalidation Box (`FSlateInvalidationRoot`), the attribute iterator runs every frame as well. It skips the non-visibility attributes only for widgets that are collapsed directly or through a parent. An Invalidation Box therefore caches painting and layout but does not make bindings event-driven.

So a binding costs one function evaluation per frame per visible-or-Hidden instance, whatever the function does. A binding that calls a synchronous asset lookup, formats text, joins strings or walks a container multiplies that work by frame rate and instance count (list entries, tooltips, name tags).

Prefer setting the widget value from the event that changes the data (an item, stage or attribute change). To make an invisible widget cost nothing, set it to `Collapsed` instead of `Hidden`, unless the layout must keep its space.

World-space widgets drawn on the screen layer have a separate per-frame placement pass. In the checked engine it still processes widgets that are not visible unless `Slate.WorldWidgetIgnoreNotVisibleWidgets` is enabled (default false).

## Applicability and exceptions

- A widget that is already collapsed through a parent skips its non-visibility bindings, so a binding inside a closed panel is cheap. A tooltip widget that exists only while shown runs its bindings only then.
- A cheap binding (reading one cached member) on a single persistent widget is usually not worth converting. Rank conversions by evaluation cost times instance count times visible time.
- Converting a binding to an event-driven setter changes when the value refreshes. Enumerate every input the binding read, give each one a trigger, and test the refresh; a missed input becomes a stale value.
- Engine versions differ in fast-path details. Recheck the cited functions when the engine changes.

## Checks

- Count bindings per widget class (in Blueprint assets, the delegate bindings list) and find the ones that call non-trivial functions.
- In Unreal Insights with the Slate channel, or with `stat slate`, compare frame cost with the widget shown, Hidden and Collapsed.
- After converting, test that each input change still reaches the widget, including initial construction and reuse from a list pool.

## Evidence

- Unreal Engine 5.8 source (release/5.8.0p5), read 2026-12-10: `Engine/Source/Runtime/SlateCore/Private/Widgets/SWidget.cpp` lines 1840-1864, `SWidget::Prepass_ChildLoop` updates visibility attributes, then other attributes for children whose visibility is not `Collapsed`.
- Same source: `Engine/Source/Runtime/SlateCore/Private/FastUpdate/SlateInvalidationRoot.cpp` lines 1103-1126, the invalidation root's attribute iterator updates visibility unless collapsed indirectly and other attributes unless collapsed.
- Same source: `Engine/Source/Runtime/UMG/Private/Slate/SWorldWidgetScreenLayer.cpp` line 23, `Slate.WorldWidgetIgnoreNotVisibleWidgets` defaults to false.
- Task check 2026-12-10 (read-only survey of an Unreal Engine 5.8 game project): hundreds of runtime widget Blueprints carried bindings, including tooltip sub-widgets whose bindings performed synchronous data lookups each frame and name tags kept Hidden with per-frame placement. No widget was changed or measured.
- Epic documentation on property binding and invalidation: https://dev.epicgames.com/documentation/unreal-engine/property-binding-for-umg-in-unreal-engine and https://dev.epicgames.com/documentation/unreal-engine/invalidation-in-slate-and-umg-for-unreal-engine
