# Feedback: ordinary Korean questions miss relevant entries and return weak-match noise

- Date: 2026-11-30
- OneStep version used: current working tree; exact search/config hashes retained in the linked measurements
- Relevant skills/instructions: vegabond-knowledge; references/retrieval.md; scripts/search.py; scripts/search_terms.json
- Kind: problem
- Status: verifying
- Task context: read-only retrieval audit on a frozen copy of 232 actual accumulated entries, with ordinary new Korean formulations across code incidents/design, fiction, planning and presentations

## Expected and observed

Expected: find relevant accumulated knowledge and problems quickly, with few unrelated results and reliable handling of ordinary Korean questions. Observed: 64 existing regression cases pass, but only 4/11 new positive questions return their required entry in the top three. Domain/store selection raises this to 6/11; manually focused queries reach 11/11. Of 32 raw primary hits, assistant judgment finds 4 direct, 4 supporting and 24 unrelated. This is a small purposive sample, not corpus-wide human-labeled precision.

## Evidence and suspected cause

[Audit](../skills/vegabond-knowledge/tests/benchmarks/2026-11-30-retrieval-audit.md), [fixed probes](../skills/vegabond-knowledge/tests/benchmarks/2026-11-30-probes.json), [rankings and match evidence](../skills/vegabond-knowledge/tests/benchmarks/2026-11-30-retrieval-measurements.json), and [relevance judgments](../skills/vegabond-knowledge/tests/benchmarks/2026-11-30-relevance-judgments.json).

The outputs show general Korean words such as 안, 한 and 어떤 matching unrelated metadata/body text with coverage as low as 1/12. Some inflected/paraphrased questions have no lexical candidate for the known relevant entry; other targets rank 49th, 10th or fourth. A different audio symptom still retrieves the repeated-stop incident. Scope filtering alone cannot repair absent term matches or distinguish causes.

Latency is not the main observed weakness at this size: warm fresh-process median/P95 0.228/0.746 s; persistent-session medians 0.039-0.045 s. No-cache calls reread all 232 entries and take median 0.784 s across three samples. Warm modes reread zero; a copied-entry edit and restoration each reread one file and update results correctly.

## Suggested improvement

Investigate Korean common-word/particle handling, concept-specific ranking and weak-match rejection without losing identifiers or legitimate short terms. Keep domain/store routing and scope/cause inspection. Validate on these preserved failures, nearby negative controls and additional untuned questions; do not equate exact-query alias additions with general understanding. Prefer normal cache/session use when disposable writes are allowed, reserving no-cache for strict read-only constraints.

## Review and verification

The initial audit changed no retrieval implementation or live knowledge/problem record. Its frozen corpus was restored and live hashes remained identical at audit completion. This is a separate retrieval-quality issue from the earlier missing OneStep-entry/lookup feedback.

## Applied improvement and remaining issue

The authorized repair adds bounded Korean token normalization, bilingual aliases, conjunction-based concept hints, specific-concept ranking and weak-match rejection, preserving technical literals and consistent scan/SQLite behavior. No live knowledge/problem content was rewritten for evaluation. [Repair evidence](../skills/vegabond-knowledge/tests/benchmarks/2026-11-30-retrieval-repair.md) retains current hashes, raw-question rankings, subsequent probes, judgments and timing samples.

Original positive targets now rank first for 11/11 questions without manual keyword/domain/store selection; the two controls also pass. Existing regressions remain 64/64. The first additional set initially passed 15/16, exposed a weak-match defect and became tuning evidence; after correction it passes 16/16. A final additional set passes 16/16 on its first run without further tuning. These are assistant-authored cases, not independent human validation.

Residual primary-hit noise remains: the original positive questions return 11 direct, 7 supporting and 9 unrelated hits, improving the relevant fraction from 25% to 67%. Incidental uses of isolated, bottleneck and presentation still appear below the correct first hit. Do not describe this as exclusively relevant retrieval. Keep this concern open for residual noise and maintainer acceptance.

Same-corpus persistent-session median/P95: 56/116 → 57/110 ms; new-question subset: 60/99 → 62/120 ms. Warm separate-process median/P95: 270/2291 → 282/1776 ms. All warm canonical rereads are zero. Outliers and the bounded 232-entry workload limit speed claims. AI verification covers the report's stated checks; user review/acceptance is pending.
