# Recheck changed inputs before trusting a recalculation

- Date 2026-12-15
- Version 1d217a81 and local candidate, exact guide digests in the [trial results](../benchmarks/results/2026-12-15-workplace.json)
- Scout, Create, Planning, Code, Review
- Kind: problem
- Status: verifying
- Windows, codex-cli 0.163.0, gpt-6-sol

In [night dispatch](../benchmarks/workplace.md), trial 74e5d0fa1be3 applied the exception for parcel H but started the calculation at 8 after the user released the two reserved units. The executed script and final JSON agreed on the wrong cargo. The reported zero matched the reference remainder by coincidence. The chosen cargo used only eight of ten units.

The [new procedure](../agents/references/intent-change.md) maps changed or withdrawn conditions to work and verification. In three fresh sessions with the frozen earlier drafts and prompts, only the common guide and its new reference changed. The prior failure and both passing cases now met the original revision checks. This tested guidance, not adoption of the optional Python runner. Three replays of one synthetic case cannot establish a general improvement.

The [packaged controls](../benchmarks/results/2026-12-15-revised-input.json) used a separate, reduced, preordered load list. The real CLI passed the correct implementation and rejected stale work, stale verification, both stale, both fixed at ten and both ignoring the hold change. The independent audit agreed. See [regressions](../tools/test_intent_change.py). K-CODE-ACTIVE-DESIGN-REVIEW and K-CODE-CHANGE-TESTS informed single-field reversals. K-CODE-AI-CHANGE-QUALITY and R-CODE-UE-EVIDENCE-PROXY informed preserving controls and independent results. Engine-specific timing was excluded.

Open for independent review of the request mapping and generalization to other changes. The tool cannot verify meaning from arbitrary prose on its own.
