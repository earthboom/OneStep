---
id: "K-CODE-UE-ASSET-BUNDLE-REQUEST"
title: "Load only the needed asset bundle and reject outdated results"
summary: "Separate definition identity, runtime state and presentation requests. Validate both request identity and loaded content before showing it."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UAssetManager","FPrimaryAssetId","Asset Bundle","TSoftObjectPtr","FStreamableManager","RequestAsyncLoad","residency","비동기 로딩","에셋 번들","데이터 설계"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-ASSET-IMPORT-RESIDENCY","K-CODE-UE-ASYNC-WORLD-READINESS"]}
---

# Load only the needed asset bundle and reject outdated results

## Guidance

Separate definition identity, runtime state and presentation requests. Validate both request identity and loaded content before showing it.

A Primary Asset ID combines type and name. UAssetManager can address a primary asset by FPrimaryAssetId. Asset Bundles group associated assets by name. Keep a shared definition immutable by policy and store instance changes separately. TSoftObjectPtr identifies an asset that may be unloaded. For FStreamableManager requests such as RequestAsyncLoad, capture selection and request generation and explicitly decide what keeps a result resident after completion.

## Applicability and exceptions

A valid ID does not prove cooked availability. Hard references can pull in unrelated presentation assets. Two views may need the same asset for different lifetimes.

## Checks

Compare cold and warm loads. Select A then B and finish A last. Close one of two views, simulate a missing asset and inspect actual loaded packages for each target build.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Asset Management - primary assets and bundles](https://dev.epicgames.com/documentation/en-us/unreal-engine/asset-management-in-unreal-engine)
- [Epic Asynchronous Asset Loading - StreamableManager](https://dev.epicgames.com/documentation/en-us/unreal-engine/asynchronous-asset-loading-in-unreal-engine)
- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)

See also [K-CODE-UE-ASSET-IMPORT-RESIDENCY](K-CODE-UE-ASSET-IMPORT-RESIDENCY.md), [K-CODE-UE-ASYNC-WORLD-READINESS](K-CODE-UE-ASYNC-WORLD-READINESS.md).
