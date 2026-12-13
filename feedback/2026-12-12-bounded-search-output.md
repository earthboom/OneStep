# Feedback on retaining evidence within tool output limits

- Date: 2026-12-12
- OneStep version used: 5ab3dac6 with local fiction and retrieval test changes
- Relevant skills/instructions: vegabond-scout, vegabond-knowledge, tests/workflow
- Kind: suggestion
- Status: verifying
- Task context: AI review of first reads and lookup output in a Windows checkout

## Expected and observed

A batched read in this review combined unbounded Git status with required instructions, clipped the instructions and required another read. That batching choice was the reviewer's. The [earlier design trial](../skills/vegabond-knowledge/tests/workflow/real-results.md) independently records a repeated pair of searches after combined output clipping. Its implementation evidence also shows successful JSON responses inside a command whose trailing file search returned exit 1.

## Evidence and suspected cause

The English agent and Scout files together have 5,020 whitespace-separated words. Replaying the first design query pair from [the trial](../skills/vegabond-knowledge/tests/workflow/real-observations.json) against 295 entries with code, limit three and no cache produced 16,836 characters of CLI JSON after LF normalization. Compact UTF-8 JSON preserved parsed values in 13,331 characters. Selecting ID, path, summary, scope, status, caveats, cause and prevention states plus query status, truncation, source verification and relation information used 5,757 characters. This lossy projection is only a routing experiment. These counts do not measure model tokens or prove a speedup.

## Suggested improvement

Keep unbounded inventories separate. Trial an optional small search view with separate outcomes per store, accessible original details, source and conflict warnings and visible truncation. Preserve full JSON for existing consumers. Use the existing workflow evaluation to compare repeated calls, successful detail reads before decisions, rejected inapplicable guidance and final task outcomes under the same output budget. Keep full evidence accessible for review.

## Review and verification

[Common guidance replay](../skills/vegabond-knowledge/tests/workflow/2026-12-12-common-guidance.md) reduced the two entry documents from 5,041 to 1,853 words. The same review took 22 shell commands after the change versus 13 before it. One run per condition with different helper recovery paths leaves whole-session efficiency open.

The new paired brief search reduced output by 59.8% over five fixed questions and preserved measured routing evidence. C used it in a fresh review. Its total input exceeded B. There is no demonstrated whole-session saving. The spacing control used zero commands. See [comparison evidence](../skills/vegabond-knowledge/tests/workflow/2026-12-12-lookup-results.md). Maintainer review pending.

## 2026-12-13 recheck

In the [complexity comparison](../benchmarks/complexity.md), one baseline checkout-wide search returned 259,426 characters. Start with filenames, including current contracts, callers and tests. A code/test-only listing missed the specified exception. Final guidance checks rejection separately from successful no-op within one probe. Evaluate output volume, command count and uncached input separately. Generalization beyond the three known cases and independent review remain open.

## 2026-12-13 local guidance reads

Under guidance d7b22d56b291, 16 of 18 bounded reviews printed full specialist documents alongside the local procedure, with 39 extra bodies. Select the route before following specialist links. Keep project evidence and both store searches. The [follow-up](../benchmarks/local-reads.md) records the review, read and token checks separately. The [new check](../benchmarks/check_local_reads.py) targets these fixtures only. Expanded work may need additional documents.

## 2026-12-13 cumulative input

Guidance fa2c00d1cdba eliminated extra bodies while command groups rose from 96 to 108 and input including cache rose by 211,759 tokens. Combine independent reads but give contract reads and searches separate exit statuses. Under 4e3dbe1fec54 a search with no matches after the contract text caused the entire command to exit 1. That example failed the existing order check. See the [trace analysis and final comparison](../benchmarks/grouped-reads.md). Cache policy effects and generalization to other tasks remain open.

## 2026-12-13 small store searches

All nine populated reviews in the previous comparison printed numbered matches or search JSON as well as the full details. Search the short originals once when the inventory is clear. Keep alternate searches for gaps and inspect a lone index. The first trial also exposed ambiguous guidance about independent success after failure. Keep the same instance for a retry and a different valid input. The [comparison](../benchmarks/store-reads.md) records the failed trial separately. The [output check](../benchmarks/check_store_reads.py) covers these fixtures. Independent review and generalization to larger stores remain open.

## 2026-12-13 large store discovery

With 1,000 synthetic entries, unbounded discovery printed over 1,000 paths per review. Limiting the preview alone left an evidence gap. All three handoff reviews in the first treatment retrieved a historical incident but missed the current entry despite passing the behavior checklist. When only one store yields a relevant result, search the other by its topic and inspect the candidate before deciding applicability. See the [large-store comparison](../benchmarks/large-stores.md). Independent review and results on heterogeneous project stores remain open.
