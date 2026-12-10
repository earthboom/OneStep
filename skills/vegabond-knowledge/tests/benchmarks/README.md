# Replaying the retrieval measurements

The four dated top-level JSON files are the original 2026-11-23 measurements. The [fixed case list](session-cases.json) retains the original 50 questions, filters and judgments. To compare implementations, hold corpus path/hash pairs, question order, filters, displayed result limit and timing boundary constant. A newly generated corpus incorporates the current knowledge store. Exact historical ranking comparisons require the original corpus and case files from the measured revision.

## Small-store controls

The comparison used 172 real entries on Windows 11 and Python 3.12.3. The previous helper came from `ca13c55`. The final document hash list had SHA-256 `a825aa20ba5320fbef86d3be103bb31546a9e8a2cf8fffffceeb13a72bd90d42`. The seven original suites had 23 common, 11 game application, 25 game extension, 150 native game, and three each for Dynamic, Traffic and Stream. Five regression cases and three held-out controls were counted separately.

| Outcome | Previous | With search and entry changes |
| --- | ---: | ---: |
| Original cases passed | 217/218 | 218/218 |
| Required IDs found | 208/209 | 209/209 |
| First required ID, mean reciprocal rank | 0.9326 | 0.9379 |
| New cases passed | 1/5 | 5/5 |
| Held-out controls passed | 1/3 | 3/3 |

Rank the expected documents first for `R-FIC-N2-DIALOGUE-20261106의` and `K-GAME-TECH-WATER로`. Require an empty result for `RenderDocPluginExtended를`. Regressions tested exact-ID priority, technical-name boundaries with Korean particles and reporting the source line. A longer method name must not become its shorter neighbor, and an unsupported suffix must retain its literal meaning. Compare the original ranker against the revised pathfinding entry to isolate the effect of adding checks for the packed key's final tie-breaker and field limits.

```powershell
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/retrieval_cases.json --no-cache
python skills/vegabond-knowledge/scripts/search.py search --project . --store records --query "UAsset.GetNameReference에서" --query "R-FIC-N2-DIALOGUE-20261106의" --limit 1 --no-cache
```

With the expanded entries already in memory, four alternating warmed batch evaluations of 218 queries had medians of 16.25 s and 1.98 s. The helper checked for literal matches before boundary regexes and reused bounded patterns. Neither timing included startup, disk load or external-source checks. For actual commands, run `reverse camera framing`, `duplicate stop fade` and `work brief` with `--store records --limit 3 --no-cache`. Rotate modes three times and compare IDs. Medians (ranges) were 9.17 s (5.69–10.18) for three old invocations, 5.33 s (5.04–6.47) for three new invocations and 2.43 s (2.04–2.92) for one batched new invocation. OS caches were retained. Three observations do not estimate tails. Historical verification covered 92 helper and five distribution tests.

## Build and exercise 30,000 records

The original fixture added 14,914 knowledge and 14,914 incident files to those 172 entries across 12 repeated topics. The harness validates real Markdown and metadata in an isolated tree, using empty translation-existence stubs. The nine top-three paraphrases spanned reverse-camera position, repeated audio stops and module representation. Five controls covered exact identifiers, neighbors with different causes, and an empty result. Three more formulations and three concept controls supplemented those 14. The remaining 30 distinct queries were sampled with seed `20261123`. Later regression suites grew, so the seed alone no longer reproduces the original sequence. The replay fixes all 50 cases and filters from revision `8b98bd2`. The 223 regression cases across the original seven suites plus additions include some overlapping cases. [Fixed cases](../scale_korean_cases.json) · [Frozen session workload](session-cases.json) · [Workload generator and timers](../benchmark_scale.py)

From the repository root, choose a **nonexistent** directory under `.cache/onestep/` and fresh output filenames. Use `--script PATH` to point at a saved version of the helper for a comparison. Preserve its full script directory. Use the same input files and separate index state when measuring cold builds.

```powershell
$bench = 'skills/vegabond-knowledge/tests/benchmark_scale.py'
$dir = '.cache/onestep/scale-replay'
python -B -X utf8 $bench build $dir --size 30000
python -B -X utf8 $bench measure $dir "$dir/measure.json"
python -B -X utf8 $bench sample $dir "$dir/sample.json"
python -B -X utf8 $bench update $dir "$dir/update.json"
```

For the historical session replay, use the preserved corpus, a prebuilt compatible index, frozen case order and a new output filename. A schema change requires a normal indexing search first. The reference carries the expected per-question IDs and order. The session command fails for a ranking/judgment mismatch, canonical rereads, unexpected corpus/backend, or any single overrun.

```powershell
$reference = 'skills/vegabond-knowledge/tests/benchmarks/2026-11-23-cold-index-measurements.json'
python -B -X utf8 $bench sample-sessions .cache/onestep/korean-30k/corpus .cache/onestep/korean-30k/session-replay.json --reference $reference --rounds 5
```

| Measurement | What to check before using the result |
| --- | --- |
| Relevance and first JSON optimization | Windows build 26300, Python 3.12.3, PyYAML 6.0.3. Paraphrase top-three increased 3/9 → 9/9, first rank 1/9 → 8/9, all judgments 8/14 → 14/14 and MRR on the 13 designated answers 0.4487 → 0.9615. The three extra formulations all placed their targets first. A play-twice control avoided the stop expansion but still returned the stop incident second. A passing control does not certify all results. |
| Before/after one-shot JSON timings | First index + ID 383.93 → 212.49 s, warm ID 47.33 → 3.30 s, common Korean term (2,518 matches) 28.46 → 3.75 s, paraphrase 49.42 → 4.13 s, single edit 61.74 → 3.50 s. Calls were measured once, sometimes during regression tests. Across 50 individual runs, median 3.97 s, P95 5.64 s, range 2.22–8.44 s. A three-question batch took 3.95 s versus 11.17 s individually. |
| [Persistent index](2026-11-23-indexed-search-measurements.json) | Use the same-environment JSON control P95 of 3.213 s (earlier 5.641 s). SQLite P95 was 0.527/0.448 s, both 50/50 within two seconds. All 30,000 canonical path/hash pairs and all 50 result orders agreed. Median index preparation dropped 1.816 → 0.211 s. A single edit took 0.626 s with one reread. An addition and deletion changed then restored the count. A schema rebuild during a preliminary sample inflated P95 to 2.287 s. |
| [Cold build and fresh-process timings](2026-11-23-cold-index-measurements.json) | Empty-index runs must report SQLite, 30,000 reads and zero cached files. Separate index preparation from full wall time. Previous builds took 70.29/364.05 s, path/YAML changes 52.64 s, first parallel runs 28.84/25.01 s, final build 41.15 s or 42.22 s through first lookup. Bounded batches of 32 on eight workers retained ordered inserts, relation and duplicate validation. Validate hash pairs, stored rows, per-document term sets and relations. Compound ID lookup narrowed 2,494 candidates to two. Later process P95 was 1.997/2.405 s, inside-helper P95 0.462/0.608 s. Empty interpreter launches took 0.95–1.16 s. Machine load and OS file caching were uncontrolled. |
| [Five sequential sessions](2026-11-23-search-session-measurements.json) | Prebuild the index, start a new process each round. Start before launch for its first request, before encoding for later requests, end after decoding. P95 is the 48th ordered time out of 50. All five round P95 values passed, 243/250 individual responses passed, and all displayed rankings matched. A separately timed single-shot control also passed P95 (1.391 s). Between requests, check an edit, deletion, invalid request and filter independence. |
| [Tail diagnoses and final replay](2026-11-23-search-tail-measurements.json) | The five overruns on one broad music query and two other overruns had different diagnostic evidence. In a separate broad-query trace, 29,846 result summaries were constructed for three displayed results. Ranking using field postings before loading the displayed bodies cut that phase 747 → 130 ms. The two narrower original overruns lacked phase traces. In reproduction, freshness checks took 399/323 ms and later 160/158 ms. Rebuild took 31.943 s. Comparing the same 250 caller responses yielded all rankings preserved and 250/250 within two seconds, round P95 0.459–0.557 s, maximum 1.282 s. All 223 regressions passed. |

These runs exercised file volume, repeated-topic competition, incremental freshness and the caller contract. They did not measure 30,000 distinct real incidents, concurrent user load, cold operating-system caches or retrieval of external originals. The initial scale change passed 94 helper and five distribution tests; two Windows junction tests ran separately after the sandbox blocked junction creation.

## Replay after migrating the evidence

The previous sampler drew extra questions from live regression suites. With added cases the deterministic seed selected different questions. The current input list restores the original order and filters from commit `8b98bd2`. The CLI compared the returned IDs and order for all 50 questions in five rounds on the preserved 30,000-entry corpus. All 750 replies across three invocations passed the relevance and ranking checks.

| Run | Responses at or below 2 s | P95 by round (s) | Maximum (s) |
| --- | ---: | --- | ---: |
| [1](2026-11-25-migration-replay/run-1.json) | 248/250 | 1.536, 0.636, 1.026, 0.532, 0.718 | 6.301 |
| [2](2026-11-25-migration-replay/run-2.json) | 243/250 | 1.526, 0.996, 2.480, 0.962, 0.739 | 3.942 |
| [3](2026-11-25-migration-replay/run-3.json) | 250/250 | 0.812, 0.615, 0.833, 0.535, 0.520 | 1.159 |

Only the third invocation passed the every-response latency gate. These runs did not isolate the cause of the timing variation.
