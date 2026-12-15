---
id: "K-CODE-ECS-STRUCTURAL-CHANGE-BUDGET"
title: "Measure structural churn before moving a hot loop to ECS"
summary: "Measure iteration and structural changes separately. Keep identities independent of physical positions."
kind: "reference"
scope: "ECS tradeoffs. Unity Entities 1.0.16 storage example."
keywords: ["ECS","archetype","chunk","data locality","structural change","entity","데이터 지향 설계","구조 변경","캐시 지역성"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-CPP-GAMEPLAY-FRAMEWORK","K-CODE-PERFORMANCE-MEASUREMENT"]}
---

# Measure structural churn before moving a hot loop to ECS

## Guidance

Measure iteration and structural changes separately. Keep identities independent of physical positions.

In Unity Entities 1.0.16 an archetype groups entities by component type set. Chunks hold entities of the same archetype. Changing that set can move an entity. Removal can fill a gap with another entity. For a proposed data-oriented loop, list fields touched together, separate rarely read payloads, and decide when structural edits become visible to readers. Compare against a compact array before adopting a new framework.

## Applicability and exceptions

The concrete storage rules belong to Unity Entities. Other engines may differ. Deferring changes affects semantics if subsequent queries require immediate visibility.

## Checks

Hold entity count and inputs fixed. Compare steady traversal, frequent value updates and component add/remove bursts. Measure time distribution, bytes moved and identity correctness after deletion. Reverse the recommendation if churn dominates.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Unity Entities 1.0.16 - archetypes and chunks](https://docs.unity3d.com/Packages/com.unity.entities@1.0/manual/concepts-archetypes.html)
- [Unity Entities 1.0.16 - structural changes](https://docs.unity3d.com/Packages/com.unity.entities@1.0/manual/concepts-structural-changes.html)

See also [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.md), [K-CODE-PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.md).
