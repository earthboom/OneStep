---
id: K-CODE-CEF-STARTUP-TPM-PROBE
title: Why a host that embeds CEF crashes inside the Windows TPM key provider about three minutes after browser start
summary: Chromium's browser process probes the TPM for startup metrics (feature TpmLatencyMetrics, enabled by default). The probe is a BEST_EFFORT task held until browser startup completes, with a three-minute failsafe, so in an embedding host that never produces the page-load startup signal it runs about 180 seconds after browser start, inside the host process. Where the Microsoft Platform Crypto Provider faults on that call, the host dies. Disabling the feature should remove the call; that was not tested.
kind: reference
scope: Windows applications that load libcef.dll in their own process as the Chromium browser process (for example a game engine web widget), Chromium 128; crash triage of native minidumps whose top frames are in PCPKsp.dll or ncrypt.dll
keywords: [CEF, Chromium Embedded Framework, libcef.dll, PCPKsp.dll, ncrypt.dll, NCryptIsAlgSupported, "TpmProvider20::IsKeyAlgorithmSupported", MS_PLATFORM_CRYPTO_PROVIDER, Microsoft Platform Crypto Provider, TPM, fTPM, TpmLatencyMetrics, MaybeMeasureTpmOperations, UnexportableKeyProvider, BEST_EFFORT, ScopedBestEffortExecutionFence, PostAfterStartupTask, AfterStartupTaskUtils, StartMonitoringStartup, startup complete, three minute failsafe, disable-features, OnBeforeCommandLineProcessing, EXCEPTION_ACCESS_VIOLATION_READ, crash 180 seconds after start, deferred startup task, embedded browser]
status: active
checked_at: "2026-12-04"
context:
  chromium: "128.0.6613.138 (source read at that tag)"
  cef: "128.4.13, loaded in the host process, off-screen rendering"
  platform: Windows 10 and 11
  verification: source reading plus crash event timing; the mitigation was not built or run
---

## Guidance

**What runs.** In Chromium 128 on Windows, `ChromeBrowserMainExtraPartsMetrics::PostBrowserStart` posts `RecordStartupMetrics` to the thread pool with `BEST_EFFORT` priority. That function calls `crypto::MaybeMeasureTpmOperations`. When the feature `TpmLatencyMetrics` is enabled, which is its default, this posts `MeasureTpmOperationsInternal`, again `BEST_EFFORT`. The posted function creates the unexportable key provider and calls `SelectAlgorithm`. On Windows that opens `MS_PLATFORM_CRYPTO_PROVIDER` (the TPM-backed key storage provider, `PCPKsp.dll`) and calls `NCryptIsAlgSupported`. That is the only `NCryptIsAlgSupported` call in `crypto/unexportable_key_win.cc`. Key generation, signing and verification follow in the same function.

**When it runs.** `BrowserMainLoop` holds a `base::ThreadPoolInstance::ScopedBestEffortExecutionFence`. Its declaration says that BEST_EFFORT tasks are not allowed to run between content initialization and startup completion. The fence is released in a callback posted through `ContentBrowserClient::PostAfterStartupTask`. Chrome implements that with `AfterStartupTaskUtils::PostTask`, which queues the task until startup is complete. Startup is complete when a visible page reaches the loaded-idle or loading-timed-out state, or when a failsafe posted by `StartMonitoringStartup` with `base::Minutes(3)` fires. Neither post of the TPM work carries a delay of its own, so the fence decides the time.

**What an embedding host sees.** When the page-load signal does not arrive, the TPM probe runs about 180 seconds after browser start. The browser process is the host process, so a fault inside the provider is a fatal crash of the host with frames `libcef.dll` (no symbols), `ncrypt.dll!NCryptIsAlgSupported`, `PCPKsp.dll!PCPKspIsAlgSupported`, `ProviderIsKeyAlgorithmSupported`, `TpmProvider20::IsKeyAlgorithmSupported`, and an access violation reading address 0. It repeats on every launch of an affected machine, each time about three minutes in, whatever the user is doing in the host at that moment.

**The lever.** `TpmLatencyMetrics` is an ordinary `base::Feature`, so the browser process switch `--disable-features=TpmLatencyMetrics` turns the probe off. A CEF host that disables process command line arguments sets it in `CefApp::OnBeforeCommandLineProcessing` for the browser process. An existing `disable-features` value must be extended, not replaced. This follows from the source; no build with the switch was run.

**Triage method.** For a crash in third-party code without symbols, subtract a recorded subsystem start time from the crash time for every event that has both. A constant difference across machines identifies a timer or a deferred startup task before any frame is symbolized, and tells which constant to look for in the source.

## Applicability and exceptions

- Read for Chromium 128.0.6613.138 only. The fence, the failsafe value and the feature name need a fresh source check for another version.
- That CEF's Chrome-based startup path reaches `StartMonitoringStartup` and `PostBrowserStart` was not read in CEF source. It is inferred from the timing below.
- A host whose page produces the startup signal sooner releases the fence sooner; the probe then runs earlier than 180 seconds.
- The three-minute mark releases every queued BEST_EFFORT task, not just the TPM probe. Other startup metrics that fault would show the same timing with different frames.
- Why the provider faults on some machines is unknown. In the checked crash group every event with a CPU tag came from desktop AMD Ryzen 7000 and 9000 series processors, which points at firmware TPM state, but nothing inside the provider was examined.
- Disabling the feature removes this caller only. Other Chromium features that use the unexportable key provider would reach the same provider if enabled.

## Checks

- Compute crash time minus browser start time over all events that carry both. Values clustered at about 180 seconds match this mechanism.
- Compare the hardware and region distribution of the crash group with all fatal events of the same period before calling an axis specific to the group.
- Before and after adding the switch, list the modules of the host process a little after the three-minute mark. `PCPKsp.dll` loaded before and absent after would demonstrate the lever on a machine that does not crash. This prediction was not run.
- After shipping the switch, the crash group should receive no events from builds that carry it.

## Evidence

- Chromium source at tag 128.0.6613.138, read 2026-12-04:
  - `crypto/unexportable_key_metrics.cc`: `BASE_FEATURE(kTpmLatencyMetrics, "TpmLatencyMetrics", base::FEATURE_ENABLED_BY_DEFAULT)`, the `base::ThreadPool::PostTask` with `base::TaskPriority::BEST_EFFORT`, and `MeasureTpmOperationsInternal`.
  - `crypto/unexportable_key_win.cc`: `GetBestSupported` with the single `NCryptIsAlgSupported` call; `NCryptOpenStorageProvider` with `MS_PLATFORM_CRYPTO_PROVIDER` in `UnexportableKeyProviderWin::SelectAlgorithm`. The file has no feature, switch or blocklist.
  - `chrome/browser/metrics/chrome_browser_main_extra_parts_metrics.cc`: `RecordStartupMetrics` calling `crypto::MaybeMeasureTpmOperations` under `BUILDFLAG(IS_WIN) || BUILDFLAG(IS_MAC)`, posted from `PostBrowserStart` with BEST_EFFORT traits.
  - `content/browser/browser_main_loop.h` and `.cc`: `scoped_best_effort_execution_fence_`, its comment, and its reset inside the `PostAfterStartupTask` callback.
  - `chrome/browser/chrome_content_browser_client.cc`: `ChromeContentBrowserClient::PostAfterStartupTask` forwarding to `AfterStartupTaskUtils::PostTask`.
  - `chrome/browser/after_startup_task_utils.cc`: `PostTask` queueing while `IsBrowserStartupComplete()` is false, the page-state condition in `StartupObserver::OnLoadingStateChanged`, and the `base::Minutes(3)` failsafe.
  - `chrome/browser/chrome_browser_main.cc`: the `AfterStartupTaskUtils::StartMonitoringStartup()` call.
- Task check (2026-12-04), one live crash group of 97 events over 78 days: the six events that recorded browser process timing crashed 179.6 to 179.9 seconds after the first GPU process launch, which itself came 2 to 8 seconds after browser start. One machine produced four events 3.3 to 4 minutes apart. All 95 events with a CPU tag were AMD Ryzen 7000 or 9000 series, while Intel processors made up roughly a third of all fatal events of the same 90 days among the 40 most frequent CPU values.
- Not checked: `libcef.dll` frames were not symbolized, so the caller of `NCryptIsAlgSupported` is identified by the single call site and the timing, not by a symbol.
