# Ordinary Korean retrieval repair — 2026-11-30

The actual helper now finds the required entry first for all eleven previously failing or noisy positive questions, without caller-selected domains, stores or rewritten keywords. The old helper found four within its first three results. This improves known-item retrieval; lower-ranked irrelevant hits remain.

## Implementation and applied prior knowledge

`search.py`, `search_index.py` and `search_terms.json` now apply bounded Korean postposition/common-word normalization, bilingual topic aliases, conjunction-based concept hints, higher weight for specific concepts, concept-anchor eligibility and rejection of a single weak match in long unrecognized questions. Explicit technical literals keep their lookup exception. Responses expose the policy and matched evidence. No model, new dependency, expected-ID mapping, whole-question lookup table or knowledge-record edit was used to improve scores.

Applied [K-CODE-RETRIEVAL-SCALE](../../../../knowledge/code/K-CODE-RETRIEVAL-SCALE.md): freeze real data and questions, compare old/new helpers on identical data, measure caller latency including decoding, preserve tails and distinguish tuning from subsequent probes. Applied [K-SHARED-INCIDENT-RETRIEVAL](../../../../knowledge/shared/K-SHARED-INCIDENT-RETRIEVAL.md): distinguish repeated audio stopping from overlapping-playback loudness and inspect primary-hit relevance independently of required-ID recall. These are reused task lookup evidence, not claims of new external-source verification.

## Accuracy evidence

The corpus has 232 actual accumulated knowledge/problem entries, with 248 canonical files including indexes and the source registry. Both isolated timing copies have identical canonical SHA-256 values. Translation bodies were never read; disposable test copies contain existence stubs. Live records were not rewritten for these tests.

| Question set | Before | After | Interpretation |
|---|---:|---:|---|
| Preserved ordinary questions: 11 positive + 2 controls | 5/13 | 13/13 | Positive target top-three 4/11 → 11/11; all updated positive targets rank first |
| Existing retrieval and plausibility regressions | 64/64 | 64/64 | Previously working cases retained |
| First additional set: 12 positive + 4 controls | 10/16 | Initially 15/16, then 16/16 | A missing orbital topic exposed weak single-word noise; this set became tuning evidence |
| Final additional set: 12 positive + 4 controls | Not a separate baseline acceptance run | 16/16 on its first run | Written after the correction; no implementation tuning afterward; all positive targets rank first |

The additional sets are assistant-authored variants and controls, not an external blind benchmark or unseen subject domains. Controls include absent technical names/topics and a forbidden incident with a different audio cause. The different-cause control permits other hits; it does not prove every alternative is relevant.

The same assistant relevance rubric on all displayed primary hits for the original eleven positive questions improves from **8/32 (25%)** direct/supporting hits to **18/27 (67%)**: 11 direct, 7 supporting and **9 unrelated**. Remaining noise includes isolated Git/word studies for isolated Python, industrial bottlenecks for code profiling, and other meanings of presentation. Therefore the claim is improved first-answer accuracy and less noise, not exclusively relevant results or general Korean semantic understanding. See [per-hit judgments](2026-11-30-repair-relevance.json).

## Caller latency on the same corpus

Old/new invocations alternated for each question. The workload contains 50 existing questions plus the final 16 new questions. Each helper ran 66 warm fresh-process calls and three 66-question sessions. Timers include process startup where applicable, request I/O and JSON decoding. No heavy test/build ran concurrently. Desktop load was not controlled; occasional scheduler/filesystem outliers remain.

| Mode | Before median / P95 | After median / P95 |
|---|---:|---:|
| Warm separate process, 66 calls each | 270 / 2,291 ms | 282 / 1,776 ms |
| Persistent sessions, 198 calls each including first requests | 56 / 116 ms | 57 / 110 ms |
| New questions in sessions, 48 calls each | 60 / 99 ms | 62 / 120 ms |

Updated maxima were 2,681 ms for fresh processes, 413 ms across sessions and 143 ms for new session questions. Old maxima were 19,076 / 741 / 117 ms. Cold index creation had one sample per version: 10,339 → 4,120 ms; this is insufficient to claim a startup speedup. Every warm call reread zero canonical bodies. Each version's session ordering exactly matched its own fresh-process results across all three rounds. Old/new ranking equality was intentionally not required.

Typical session latency remains close; the new-question tail increases about 21 ms. Fresh-process outliers prevent a blanket subsecond guarantee. This run validates the current 232-entry corpus, not new large-scale production performance.

## Verification and reproduction

The complete knowledge suite passed **110 tests**, covering identifiers, source safety, cache freshness, relations, fallback, session behavior and retrieval. A subsequently added 140-document SQLite paging test also passed, comparing weighted aliases, concept filtering and weak-match rejection against uncached scans: **111 tests verified in total**. The three initial behavior tests include a recorded pre-fix failure for ordinary-question noise. Synthetic fixtures are implementation tests; the accuracy/timing conclusions above use the actual frozen corpus.

Rebuilt `portable/OneStep-Project.zip` and `portable/OneStep-Web.txt`. All **18 portable/linking tests** pass. Extracted all seven helper files from the actual ZIP, confirmed their contents match the canonical versions after the builder's documented newline normalization, and ran the packaged helper against the real frozen corpus: **13/13 ordinary-question cases pass**. An initial byte-equality assertion correctly exposed CRLF/LF differences; the subsequent check compares normalized source text and the packaged execution, not an assumed raw-byte identity.

```text
python -B -m unittest discover -s skills/vegabond-knowledge/tests -v
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/natural_language_cases.json
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/retrieval_cases.json
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/plausibility_retrieval_cases.json
```

For controlled replay, use the preserved corpus rather than the evolving live stores. [The comparison runner](compare_retrieval_repair.py) accepts frozen-corpus, old-script-directory and a new output-directory argument. Raw local runs and old scripts remain under `.cache/onestep/retrieval-repair-20261130/`; the durable [measurements](2026-11-30-repair-measurements.json) retain hashes, all acceptance outcomes, ordinary-query rankings/match evidence and latency samples. The manifest collection was corrected after timing to use paths relative to the frozen root, then all 248 files in both copies were actually rehashed and compared; no timing values changed.

Inputs: [preserved questions](../natural_language_cases.json), [first additional questions](2026-11-30-unseen-questions.json), [final additional questions](2026-11-30-final-probes.json). Earlier [audit](2026-11-30-retrieval-audit.md) remains unchanged. This task tests the helper directly; it does not claim a new Codex-app conversation or external project workflow was executed in this repair run.

AI verification is complete for the stated checks. Maintainer acceptance remains pending. The [feedback report](../../../../feedback/2026-11-30-natural-language-retrieval-noise.md) remains open for residual noise and review.
