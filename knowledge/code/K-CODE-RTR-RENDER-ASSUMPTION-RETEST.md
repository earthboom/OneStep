---
id: K-CODE-RTR-RENDER-ASSUMPTION-RETEST
title: "When should an old rendering benchmark be revisited?"
summary: "Recheck an algorithm when hardware, scene, tools or quality constraints change the balance of costs."
kind: reference
scope: "Revisiting rendering decisions under changed conditions"
keywords: ["render benchmark assumption drift","GPU generation optimization retest","rendering technique adoption cost","historical Z-buffer tradeoff","렌더 벤치마크 전제 변화","GPU 세대별 최적화 재측정","렌더러 기술 도입 전환 비용","Z 버퍼 역사적 비용 균형"]
status: active
checked_at: "2026-12-13"
relations:
  requires: [K-CODE-RTR-PIPELINE-BOTTLENECK-TEST, K-CODE-RTR-FRAME-TIME-AGGREGATION]
---

# When should an old rendering benchmark be revisited?

## Guidance

Record the hardware, settings, scene and visual target behind a performance judgment. Repeat matched tests on the new workload or target before reusing the performance conclusion.

## Applicability and exceptions

Changing the API, content workflow or supported hardware can affect feasibility independently of shader time. A newer maximum arithmetic rate gives limited information about bandwidth or latency.

## Checks

Compare matched scenes, frame and pass times, memory traffic, and artifacts on both conditions. Document where the tradeoff changes.

## Evidence

[Real-Time Rendering, 4th ed.](../sources.md#src-rtr4-book) · §24.1 · pp. 1042–1043 · §24.2 · pp. 1048–1049 · [Sutherland et al.](https://doi.org/10.1145/356625.356626)
