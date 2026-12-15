---
id: R-CODE-UE-MUSIC-STOP
title: Duplicate stop prolonged an audio fade and delayed restart
summary: A duplicate stop reinitialized a ten-millisecond fade,so restart waited for
  an unnecessarily later endpoint. Keep already-stopped handling idempotent while
  still allowing cancellation of a pending restart.
kind: error
scope: OneStep UE5.8.3 bounded sample-owned adaptive music prototype;fixed calibration
  fixtures
keywords:
- music
- audio
- duplicate stop
- idempotent
- fade
- restart
- deadline
- 중복 중단
- 페이드
- 재시작
status: resolved
checked_at: '2026-11-14'
trigger: Repeated stop while a stop fade is unfinished,followed by restart
symptom: Native314policy checks had2failures:duplicate stop shifted fade completion
  and delayed restart
cause_status: confirmed
prevention: Verify a passing baseline;duplicate stopped-state requests preserve original
  fade endpoint and do not add a new stop transition
prevention_status: verified
---

# Duplicate stop prolonged an audio fade and delayed restart

## Expected and observed

Stop at 2000 plus 480 samples meant silence at 2480. Repeating Stop at 2100 added a transition and delayed restart at 2500 until 2580. Two of 314 native checks failed. The earlier 50-input pilot did not establish this behavior.

## Cause and resolution

Unconditional `Apply(stop)` reset `gain.From/Begin`. Start a fade only when leaving playback. While stopped, cancel pending changes and queued starts. Preserve the ramp and deadline without another transition.

## Recheck and prevention

**Check the current contract first.** Compare first Stop + duration with last Stop + duration. If each Stop renews the deadline, use the latter. Use distinct tracks. Until the active deadline, only the incoming track must be silent. The outgoing fade can still sound. Check incoming onset at both boundaries and actual restart. Measure outgoing gain across the repeat separately. Timing alone cannot prove continuity.

If Stop cancels starts, queue a distinct track during the fade, then stop again. Listen through both deadlines for any leak. These transfer checks are outside the historical counts.

## Evidence

All 314 native checks passed after repair. The final 51 inputs included Stop 249600, repeat 249624, restart 249648, commit 250080 instead of 250104. All 11 players matched the independent 20-second mixed PCM reference. This covers only the bounded prototype.

The local lab archive (2026-11-14) retains recordings, implementation and measurements.

- Before repair `Results/Music/model-stop-red/model.json`
- After repair `Results/Music/model-final-v2/model.json`
