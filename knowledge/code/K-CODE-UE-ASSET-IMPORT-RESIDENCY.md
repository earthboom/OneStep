---
id: K-CODE-UE-ASSET-IMPORT-RESIDENCY
title: Trace a gameplay row from import to runtime residency
summary: Follow a stable row identifier through target export, generated asset, cooked registration and the first runtime read. Check retention separately for assets loaded on demand.
kind: method
scope: Unreal Engine projects that generate gameplay assets from tabular definitions
keywords: [FPrimaryAssetId, UPrimaryDataAsset, Asset Bundles, UAssetManager, residency, data import, preload, AddToRoot, TSubclassOf, hard reference closure, reference graph, 데이터 임포트, 상주, 생성 에셋]
status: active
checked_at: '2026-12-10'
---

# Trace a gameplay row from import to runtime residency

## Guidance

Choose one row whose change is distinguishable from its default. Identify which export each executable reads. Check the generated property, then resolve its FPrimaryAssetId in the target build. UAssetManager uses this identifier for a primary asset. UPrimaryDataAsset supports a primary ID and named Asset Bundles, which describe groups of referenced assets.

## Applicability and exceptions

Importers, export labels, cook rules and retention policies belong to the project. An asset present on disk or loaded in an editor can still be unavailable when first needed in a packaged process.

The opposite failure is over-retention. A row that holds a hard object or class reference (`TSubclassOf`, a hard object pointer) loads everything that reference reaches when the row loads. Preloading a whole row type and rooting it (`AddToRoot` or a held handle) keeps that whole hard-reference closure resident for the process, including actor classes, meshes and animations of content the current session never uses. Check the closure size before accepting a blanket preload, and check that per-process flags (client, dedicated server) match where each row type is actually used.

## Checks

Compare the same row before and after a narrow import, including an unrelated row that should stay unchanged. Check an unknown ID. In a cold packaged process, request the relevant bundle, inspect first use and verify retention and release. For a long-lived process, repeat with different assets and measure wait time and memory.

For a row type that is preloaded as a whole, count the packages its hard references reach (for example from the asset registry dependency graph or a text dump of the assets) and compare the resident object counts by class before and after excluding it in a packaged build.

## Evidence

Epic describes primary asset identifiers, bundles and loading through the Asset Manager. The row-to-runtime comparison is a review method. Packaged behavior and latency require measurements in the consuming project. [Asset Management](https://dev.epicgames.com/documentation/unreal-engine/asset-management-in-unreal-engine)

Task check 2026-12-10 (read-only survey of an Unreal Engine 5.8 game project): client processes preloaded and rooted every row of several gameplay row types whose rows hold hard actor class references; counting the hard-reference closure from a text dump of the assets gave thousands of packages per type, mostly animations and skeletal meshes. Bytes and load time were not measured.