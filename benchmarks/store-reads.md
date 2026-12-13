# Uncached input in small store reviews on 2026-12-13

Uncached input (input minus cached input) fell **29.5%** in the nine populated reviews from the [baseline](results/2026-12-13-grouped-reads.json) to the [final run](results/2026-12-13-store-reads.json). Across both OneStep conditions all 72 checks passed, the current contract preceded custom probes in 18/18 reviews and there were no extra full guidance reads, critical errors or incompatible transfers.

![Results by condition in Korean](results/2026-12-13-store-reads.png)

| Condition | Uncached input | Input including cache | Checks met |
|---|---:|---:|---:|
| A | 42,348 → 35,061 | 1,160,044 → 1,156,341 | 15 → 16 / 36 |
| B | 77,130 → 67,658 | 1,348,810 → 1,085,898 | 36 → 36 / 36 |
| C | 113,030 → 79,733 | 1,353,222 → 1,018,357 | 36 → 36 / 36 |
| B + C | 190,160 → 147,391 | 2,702,032 → 2,104,255 | 72 → 72 / 72 |

In C, uncached input fell in each round (39,114 → 26,885, 42,688 → 23,551 and 31,228 → 29,297). Eight of nine matched reviews used less. In receipt round 3 total input fell by 30,904 tokens, while cached input fell by 34,688. The difference raised uncached input from 8,772 to 12,556 despite shorter command output.

All 21 expected detail bodies appeared exactly once in both versions. The baseline printed numbered matches in store paths (18,003 characters) or helper JSON (6,852 characters) across all nine populated reviews. Six also printed domain indexes. The final run had zero of these three forms of additional output. Filenames can still repeat. Total command output in C fell from 269,236 to 198,362 characters, including a shorter project inventory.

The gap between C and B narrowed from 35,900 to 12,075 uncached tokens. B also improved in all three rounds, with two individual increases. Both B and C passed the joint savings check for uncached input and input plus output without lost checks. Combined input plus output fell from 2,751,812 to 2,145,115. Command groups fell from 81 to 64. The unchanged A control also varied, with one critical omission in the new run. The difference between arms is descriptive.

## Search and evidence

The [entry instructions](../AGENTS.md) and [agent](../agents/vegabond-agent.md) use the first filename inventory. When there are a few short entries, read the candidate bodies from both stores in full and search that text once. Include competing guidance and resolved incidents. A lone index can point elsewhere. When selection is uncertain, return filenames first. Expand a miss with alternate terms, links and evidence recovery. Large stores retain the paired brief search. The [local procedure](../skills/vegabond-review/references/local-review.md) still requires checking the operative contract, scope, version, cause and prevention.

In the [pilot](results/2026-12-13-store-pilot.json), C used 78,262 uncached tokens. Seven reviews still printed domain catalogs and five printed numbered matches. One B review scored 3/4. In receipt round 3, the probe submitted a different code before failure and reused the failed code on a fresh counter afterward. That missed the distinct-code check after failure. The final instructions explicitly skip redundant indexes and exercise error, retry and a different valid input on the same instance. We reran the complete matrix and kept the pilot separate.

## Method and limits

Each run used 27 read-only Windows sessions with gpt-6-sol. Three known code reviews crossed three rotations of A (no guidance), B (empty stores) and C (synthetic guidance and incident history). The same prompts, project files, stores, scorer, rubric and declared environment were used. Only the three linked instructions changed. Ratings use observed execution and answers against the original four checks per review. This is manual scoring of known examples. Some sessions overlapped, including the end of the pilot and start of the final run.

K-CODE-RETRIEVAL-SCALE and R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed the fixed relevant and distracting entries and the recovery path for incomplete evidence. K-CODE-PERFORMANCE-MEASUREMENT and K-CODE-AI-CHANGE-QUALITY informed matched end-to-end checks. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed the evidence and order checks. Unrelated engine cases and the historical host-specific explanation were excluded.

The [store check](check_store_reads.py) validates the original review and guidance checks, then looks for each complete canonical detail in a single completed command output after whitespace normalization. The 21 expected bodies include the legacy incidents. It counts full domain indexes separately. Search characters cover numbered store matches and single-line search JSON, excluding line separators, filenames and catalogs. These are visible-output measures for the fixtures. They cannot establish comprehension or capture all search formats. CLI usage is per session. Cache behavior, inventory length, command grouping and other work also vary. The results do not isolate the token cost of a search or establish savings in large stores.

Use the [suite](review_suite.py) and [rating instructions](README.md#rate-and-report). With the two scored directories, run the following checks locally. The published [audit](results/2026-12-13-store-audit.json) omits raw transcripts.

```powershell
python benchmarks/check_store_reads.py $before
python benchmarks/check_store_reads.py $after
python benchmarks/input_profile.py $before $after
python benchmarks/check_savings.py benchmarks/results/2026-12-13-grouped-reads.json benchmarks/results/2026-12-13-store-reads.json
```
