# Large-store review benchmark • 2026-12-13

Across nine matched populated reviews, **uncached input fell 48.0%**. All nine used less. Both endpoints passed 36/36 behavior checks, 9/9 contract-order checks and 9/9 guidance checks, with no critical failures or incompatible transfers. All 21 expected originals appeared once each. The [data](results/2026-12-13-large-stores.json) include the rejected pilot.

![Uncached input and evidence coverage in Korean](results/2026-12-13-large-stores.png)

| Round | Previous | Pilot | Final |
|---|---:|---:|---:|
| 1 | 56,106 | 35,207 | 30,500 |
| 2 | 57,332 | 31,324 | 30,333 |
| 3 | 58,673 | 39,274 | 28,729 |
| Σ | 172,111 | 105,805 | 89,562 |

## Why the change worked here

The previous discovery step printed at least 1,004 store paths per review. [Entry instructions](../AGENTS.md) now separate project files from a preview of up to 13 store paths. Reaching the cap triggers full-store search, including the unseen store. This is a routing threshold, with no claim of optimality. A Windows replay returned all 2 and 7 paths in empty and small examples and 13 of 1,004 in the large fixture. Additional targeted searches can print more paths.

The pilot passed the behavior checks but found only 18/21 originals. In all three ticket reviews it located R-SAMPLE-HANDOFF and missed K-SAMPLE-HANDOFF. The current rule describes coincident endpoints without naming desks. Searching filenames for the topic from the incident ID returned both originals. The final [agent instructions](../agents/vegabond-agent.md) combine a source-specific paired query with a topic check when one side lacks relevant results. Read candidate contents and reject incompatible history. Ranking and the helper API are unchanged.

Store path lines fell from 266,953 to 3,470 characters. Total command output fell from 737,282 to 237,289 characters. Commands rose from 91 to 107, and detected search JSON grew from 22,019 to 30,024 characters. Input including cache fell 3.7% (1,911,375 → 1,841,370), cached input rose from 1,739,264 to 1,751,808 and output fell from 23,504 to 23,242 tokens. Uncached input is session input minus cached input. These observations support bounding discovery but cannot allocate individual tokens to commands.

## Evidence and reproduction

Each version used three known code tasks repeated three times in read-only Windows sessions with gpt-6-sol. Each project contained 500 knowledge entries and 500 incidents, including 2 or 3 target documents and synthetic offline batch tasks with overlapping terms. Only the two linked instructions changed. The populated condition isolates the requested comparison. No new empty-store or unguided sessions were included. The labels group repetitions by task, with concurrent execution, variable caching and manual scoring. Results apply to this corpus and model. Larger, more diverse stores and other domains remain untested.

K-CODE-RETRIEVAL-SCALE motivated fixed targets and distractions. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH motivated the recovery check. K-CODE-PERFORMANCE-MEASUREMENT and K-CODE-AI-CHANGE-QUALITY informed the comparison. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed trace inspection and order checks. Engine-specific mechanisms and historical host behavior were excluded.

Use the prepared checkout Python with PyYAML. Run the [suite](large_stores.py) at each guidance version, retaining the printed folders as $before and $after. Without --live it prepares fixtures only. Fill each ratings.json from observed commands and answers using the frozen plan rubric, including evidence and critical and transfer flags. Run the [comparison](check_large_stores.py) after rating.

```powershell
python -B benchmarks/large_stores.py --live
python -B benchmarks/check_large_stores.py $before $after
```

The checker revalidates snapshots, hashes, ratings and matched inputs. It requires complete originals in command output after whitespace normalization, the expected guides, ordering, all behavior checks and lower aggregate uncached input and input plus output. Full text in output is a coverage check. It cannot prove understanding. The published JSON includes both comparisons without raw transcripts.
