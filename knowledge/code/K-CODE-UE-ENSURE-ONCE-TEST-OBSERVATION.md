---
id: K-CODE-UE-ENSURE-ONCE-TEST-OBSERVATION
title: Do not use an ensure firing as the failure signal of an Unreal automation test
summary: An Unreal ensure reports only the first failure at each call site per process, so a later test in the same
  run that reaches the same ensure sees no report. Assert on a trace the guarded path always leaves, such as a log line
  counted through a scoped log capture, or on the resulting state.
kind: method
scope: Unreal Engine 5.8 C++ automation and PIE tests run several per editor process; ensureAlways and builds without
  DO_ENSURE behave differently
keywords: ["ensure","ensureMsgf","ensureAlways","DO_ENSURE","AssertionMacros.h","automation test","test discrimination","log capture","once per call site","RED run","regression test","ensure 한 번"]
status: active
checked_at: '2026-12-10'
context:
  engine: "UE 5.8 source build, Win64 Editor, network PIE automation"
  verification: "Engine header reading plus one RED run of two tests in one process; other engine versions unchecked"
---

## Guidance

`ensure` and `ensureMsgf` evaluate their condition every time. On failure they print the callstack and submit the report only the first time that call site fails in the process; later failures at the same site are silent. `ensureAlways` reports every failure. A failed ensure does not stop execution.

An automation run usually executes many tests in one editor process. When two tests reach the same failing ensure, only the first one sees an ensure report. A test that relies on "an ensure fired" to fail therefore passes or fails depending on the order and selection of tests, and a RED run can look green for every test but the first.

Make the test observe something the guarded path always leaves:

1. Prefer the resulting state: the side effect the bad path commits (an escape, an item loss, a counter).
2. Or count a log line that the guarded code path writes each time it runs, through a scoped log capture that the test opens before the action and reads after it.
3. Keep the ensure in production code if the state is truly impossible; do not switch it to `ensureAlways` only to make a test see it.

## Applicability and exceptions

- Builds with `DO_ENSURE` 0 (typically Shipping and Test) evaluate the expression only, so no report exists at all.
- A test that runs alone in a fresh process does see the first ensure, which is why a single-test RED run can disagree with a batch RED run.
- An ensure that was hit earlier in the process by unrelated work (another test, editor startup) also hides the report from the first test.

## Checks

- For each test that expects a failure on the unfixed code, run the RED batch with at least two tests that reach the same guarded site, and confirm each fails on its own assertion rather than on an ensure report.
- Search the test for assertions on "ensure" or on error counts that only an ensure produces; replace them with a state or log trace.

## Evidence

- Engine comment on ensure reporting once per call site per session, with `ensureAlways` as the every-failure variant: `Engine/Source/Runtime/Core/Public/Misc/AssertionMacros.h`, UE 5.8, lines 364-366; the per-site `std::atomic<uint8>& bExecuted` flag appears in `CheckEnsureFailed` and `EnsureFailed` at lines 397-399.
- Observed on 2026-12-10 in a project RED run: two network PIE tests in one process reached the same failing ensure. The first test logged the ensure; the second logged none and failed only on its own count of the guarded path's log line.
