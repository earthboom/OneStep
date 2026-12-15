---
id: R-CODE-UE-PARSER-NAME-INDEX
title: "Check serialized name indices before accepting a decoded property"
summary: "UAssetAPI 1.1.0 can return decimal text for an invalid name-map reference. A consumer must validate the name reference and distinguish opaque export data from decoded properties."
kind: error
scope: "Versioned, single-file uncooked packages read with UAssetAPI 1.1.0"
keywords: ["FName","name map","UAssetAPI","AssetBinaryReader.ReadFName","UAsset.GetNameReference","RawExport","serialization","uncooked package"]
status: resolved
checked_at: '2026-11-13'
trigger: "Treating successful library reads as sufficient proof of a valid serialized property name"
symptom: "A name outside the package name map became decimal property text and the consumer reported full decoding"
cause_status: confirmed
prevention: "Validate the serialized name index and instance number, preserve opaque data as partial and recheck valid controls"
prevention_status: verified
---

## Expected and observed

A successful read hid an invalid property name among readable properties. Classify the data before reporting success.

## Cause and resolution

`AssetBinaryReader.ReadFName` reads the name-map index and instance number. Validate both before resolving names. At this revision `UAsset.GetNameReference` can render an invalid index as decimal text. Text alone cannot establish corruption.

## Recheck and prevention

| Evidence | Consumer verdict and regression |
| --- | --- |
| Invalid reference | Reject it. Never show the fallback as a decoded name. |
| Valid references, opaque export | Partial. `RawExport` preserves bytes without decoding properties, even among decoded exports. |
| Valid references, fully decoded | Complete. Preserve legitimate numeric names. |

Recheck against valid uncooked UE4 and UE5 controls on reader upgrades. Cooked or split packages and editor comparisons need separate evidence.

## Evidence

The original consumer report covers invalid references, opaque data and controls (2026-11-13). Library references [Epic, FName](https://dev.epicgames.com/documentation/unreal-engine/fname-in-unreal-engine) · [UAsset.GetNameReference](https://github.com/atenfyr/UAssetAPI/blob/73530811a9d91ffa8959a1a4cb74cc3b9c5c6bed/UAssetAPI/UAsset.cs) · [AssetBinaryReader.ReadFName](https://github.com/atenfyr/UAssetAPI/blob/73530811a9d91ffa8959a1a4cb74cc3b9c5c6bed/UAssetAPI/AssetBinaryReader.cs)
