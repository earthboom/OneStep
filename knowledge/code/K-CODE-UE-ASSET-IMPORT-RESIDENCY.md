---
id: K-CODE-UE-ASSET-IMPORT-RESIDENCY
title: Trace a gameplay row from import to runtime residency
summary: Follow a stable row identifier through target export, generated asset, cooked registration and the first runtime read. Check retention separately for assets loaded on demand.
kind: method
scope: Unreal Engine projects that generate gameplay assets from tabular definitions
keywords: [FPrimaryAssetId, UPrimaryDataAsset, Asset Bundles, UAssetManager, residency, data import, 데이터 임포트, 상주, 생성 에셋]
status: active
checked_at: '2026-12-01'
---

# Trace a gameplay row from import to runtime residency

## Guidance

Choose one row whose change is distinguishable from its default. Identify which export each executable reads. Check the generated property, then resolve its FPrimaryAssetId in the target build. UAssetManager uses this identifier for a primary asset. UPrimaryDataAsset supports a primary ID and named Asset Bundles, which describe groups of referenced assets.

## Applicability and exceptions

Importers, export labels, cook rules and retention policies belong to the project. An asset present on disk or loaded in an editor can still be unavailable when first needed in a packaged process.

## Checks

Compare the same row before and after a narrow import, including an unrelated row that should stay unchanged. Check an unknown ID. In a cold packaged process, request the relevant bundle, inspect first use and verify retention and release. For a long-lived process, repeat with different assets and measure wait time and memory.

## Evidence

Epic describes primary asset identifiers, bundles and loading through the Asset Manager. The row-to-runtime comparison is a review method. Packaged behavior and latency require measurements in the consuming project. [Asset Management](https://dev.epicgames.com/documentation/unreal-engine/asset-management-in-unreal-engine)