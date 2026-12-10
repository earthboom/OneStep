# Real-corpus retrieval audit - 2026-11-30

**Finding: retrieval is fast at the measured size, but ordinary Korean questions do not reliably return only relevant material.** Fixed regressions pass while new formulations expose misses and weak-match noise. Search implementation and live knowledge/problem entries were not changed for this audit.

## Inputs and measurement

The snapshot contains 232 actual entries and 248 canonical Markdown files including indexes/registry. Canonical bytes were copied to an isolated local corpus; human translations were never read, and existence-only stubs preserve validation. No invented knowledge or incident entries were added. All live snapshot files and the restored frozen corpus retained their original hashes at completion.

The existing [retrieval-scale knowledge](../../../../knowledge/code/K-CODE-RETRIEVAL-SCALE.md) informed separate caller/process and helper timings, frozen questions, cache-state separation, ranking comparison and freshness checks. The caller uses a monotonic clock through complete JSON decoding. The environment was Windows with CPython 3.12.3; code hashes and exact platform metadata are in [measurements](2026-11-30-retrieval-measurements.json). This does not measure model deliberation, tool transport, network sources, concurrent users or a physically cold OS cache.

## Speed on actual stored entries

| Mode | Samples | Caller median | Caller P95 | Observed range |
| --- | ---: | ---: | ---: | ---: |
| First request, no search cache yet | 1 | 0.801 s | Not estimated | 0.801 s |
| Fresh process with `--no-cache` | 3 | 0.784 s | Not estimated | 0.726-0.818 s |
| Fresh process, warm cache | 50 | 0.228 s | 0.746 s | 0.184-1.234 s |
| Persistent session, round 1 | 50 | 0.040 s | 0.059 s | 0.025-0.207 s |
| Persistent session, round 2 | 50 | 0.039 s | 0.065 s | 0.024-0.230 s |
| Persistent session, round 3 | 50 | 0.045 s | 0.083 s | 0.029-0.221 s |

Each session's first response includes interpreter startup. The 50-question workload is the existing frozen [session workload](session-cases.json), run sequentially; returned primary IDs and order agree across all three sessions and the warm fresh-process run. P95 uses nearest rank. These are observations, not a user-agreed SLA or a guarantee at larger corpus sizes.

Warm searches reread **zero canonical files**. `--no-cache` rereads **all 232 entries per call**, even when displaying only three hits. The normal instruction examples currently use this mode; the 0.04 s session figure must not be attributed to those independent no-cache invocations. The small-corpus path uses the JSON cache; the separate 1,000-entry SQLite threshold and historical 30,000-entry measurements were not rebenchmarked here.

Freshness was checked by adding a unique body token to one isolated-copy entry, then restoring the exact bytes. Each next search reread only that entry; the token appeared and disappeared correctly. Live stores were never edited.

## Accuracy and relevance

Existing suites pass **58/58** and **6/6**. Those cases specify required/forbidden IDs; passing them is not a precision estimate for arbitrary questions.

[Eleven new positive questions and two controls](2026-11-30-probes.json) were fixed before this audit's search runs. They cover real stored Python/Unreal incidents, software design and profiling, fiction, planning and presentations. No ranker/alias tuning followed the outcomes. Focused terms were also declared in advance and are reported as manual recovery, not automatic interpretation.

| Input strategy | Required entry in top 3 | Required entry at rank 1 |
| --- | ---: | ---: |
| Ordinary Korean question, all stores/domains | 4/11 (36.4%) | 4/11 |
| Same question, appropriate domain and store | 6/11 (54.5%) | 6/11 |
| Focused terms with domain/store | 11/11 (100%) | 11/11 |

None of the missed raw targets was rescued by the automatically attached relationship page. This is a deliberately small, purposive question sample, not an unbiased corpus-wide recall estimate. Some recovery terms come from established guides, so the recovery score is not a held-out natural-language score.

Individual judgment of the **32 primary hits** displayed for the eleven raw positive questions found **4 direct answers, 4 useful conditional references/routing guides and 24 unrelated hits**. Thus 8/32 were relevant or supporting on this task-level judgment. [Per-hit grades and reasons](2026-11-30-relevance-judgments.json) make this assessment reviewable; it is an assistant assessment, not independent human ground truth. Attached relationship pages are excluded from that denominator.

Examples:

- A Korean Python isolated-output question returns retrieval benchmarking and Korean literary-expression material. The actual incident ranks **49th** among 49 matches; selecting `code` and `records` places it first.
- A repeated-stop question returns concurrency and fog material based on the ordinary word `안`. The required audio incident is absent from the full candidate list; `repeated stop fade restart` recovers it.
- A profiling question returns design-review guidance and fictional dialogue based on words such as `전에` and `보이는`. Its required performance reference is absent until reformulation.
- Honorific speech with changing intimacy retrieves dialogue quotations. The actual speech-level reference ranks **10th**, despite an honorific alias being recognized.
- Participant-outcome evaluation returns survival dialogue and mountain geography based on `어떤`; domain filtering removes the false positives but yields an empty result until the question is reformulated.
- An executive approval-slide question returns literary and image references based on `한`; the right presentation entry is fourth and is recovered by domain/store selection.

The longer-identifier negative control remains empty in all modes. A different audio symptom (duplicated playback/louder volume) still returns the repeated-stop/fade-delay incident in every mode. This is a related subsystem with a different cause; retrieval must not be mistaken for authorization to transfer its remedy.

## Diagnosis and practical consequence

The helper performs bounded lexical/alias matching, not general Korean semantic retrieval. The observed failure mechanisms are:

1. Inflected or paraphrased words do not consistently connect to the entry's English/Korean terms.
2. Generic short Korean words can match word prefixes in unrelated metadata or text. A single weak match is sufficient for a result; query coverage as low as 1/12 is visible in the returned evidence.
3. Generic multiword overlap can outrank the task-defining concept, even when a useful alias was activated.
4. Domain/store filtering removes cross-domain noise but cannot recover an entry with no lexical match, nor distinguish same-subsystem incidents by cause on its own.

For current use, derive domain/store and a focused decision query, inspect scope/cause/prevention details, and reformulate an unresolved question. Cache/session use reduces repeated I/O where writing a disposable cache is permitted. These are workarounds, not evidence that the first ordinary request is already handled accurately.

Future correction should target Korean common-word/particle handling, concept specificity and weak-match rejection, then rerun these preserved failures plus adjacent negative controls and new untuned questions. Simply adding these eleven exact strings to an alias table would not establish general improvement. No search-engine replacement is justified by the current latency alone.

## Reproduction and evidence

The runner is [audit_real_retrieval.py](audit_real_retrieval.py). Supply a new, frozen real corpus under `.cache/onestep/` and an output directory. For a first-index measurement that corpus must have no pre-existing search cache. Preserve source hashes and translation exclusion when preparing it.

```text
python -B skills/vegabond-knowledge/tests/benchmarks/audit_real_retrieval.py <frozen-corpus> <output-directory>
```

Complete replies, timings and the corpus hash map remain in `.cache/onestep/retrieval-audit-20261130/`. The shared compact measurement artifact retains queries, rankings, match reasons, misses, code hashes and summary timing; its raw-measurement digest identifies the larger local file. AI verification of this audit is complete; maintainer review remains pending.
