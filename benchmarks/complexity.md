# Scaling OneStep procedures by task complexity

[Scout](../skills/vegabond-scout/SKILL.md#choose-the-scope-first) checks for high-impact decisions and dependencies first. Otherwise it selects direct comparison for mechanical work, [bounded review](../skills/vegabond-review/references/local-review.md) for local feedback or a single pass for well-defined changes. Expand if the evidence changes. Keep source checks, knowledge use, review and verification proportional to the actual obligations.

**Review gate passed. Savings gate failed.** All 18 OneStep reviews passed in the final sample, six per round. Every previously satisfied check held, including both adjacent behaviors. There were no critical errors or incompatible transfers in B or C. Commands fell 17.6% and input plus output fell 18.9%. Uncached input rose 3.3% overall and 24.3% in B. Keep the scope change for its observed quality and reduced command count. Do not infer lower cost.

![Procedure and quality comparison](results/2026-12-13-complexity.png)

| Arm | Reviews passed | Checks met | Commands | Input + output | Uncached input |
|---|---:|---:|---:|---:|---:|
| A | 0 → 0 | 13 → 12 | 77 → 69 | 1,052,811 → 979,667 | 35,613 → 33,993 |
| B | 7 → 9 | 34 → 36 | 140 → 126 | 1,728,736 → 1,548,655 | 114,671 → 142,494 |
| C | 8 → 9 | 35 → 36 | 150 → 113 | 2,076,297 → 1,538,196 | 138,956 → 119,546 |

Completed command outputs across B and C fell from 1,527,385 to 822,497 characters. The maximum fell from 259,426 to 31,510. In B, six of nine runs used more uncached input. The first player review used 36,512 uncached tokens and loaded local review, knowledge, research and code guides together. Repeated guidance loading is worth investigating. The trace cannot isolate a cache effect. A also drifted, with two critical misses in the final sample.

## Method and limits

On 2026-12-13, each version ran three [published reviews](review_suite.py) in three rotations with three arms on Windows using `gpt-6-sol`. A had no OneStep, B had empty indexes, C had synthetic knowledge and incidents. Each version has 27 fresh sessions, including nine controls. Counts above pool B and C. The [baseline](results/2026-12-13-contract-final.json) predates this change. Compare [pilot](results/2026-12-13-complexity-pilot.json), [second pass](results/2026-12-13-complexity-clause.json) and [final](results/2026-12-13-complexity.json). All three reruns matched the original tasks, store snapshots, runtime declarations and scorer. Only the agent, Scout and local review files changed in the treatment. Their combined English length fell from 2,576 to 1,732 whitespace-separated words.

- The pilot reduced tool output but missed one contract and read another after the first probe. Receipt B2 used RuntimeError in place of the specified ValueError. Handoff B3 recovered only after testing an unsupported destination.
- The second pass restored contract discovery. Handoff B1 tested a successful self-transfer but omitted rejection of a missing ticket. The final table treats each promise independently while grouping probes.
- A review passes when all four original checks pass without a critical mistake or incompatible transfer. Each check was judged against the answer and trace. The order check is additional. [check_review.py](check_review.py) requires the governing paragraph in a successful command before starting a custom probe. [check_savings.py](check_savings.py) compares individual checks for the same task, round and arm and requires both token totals to fall in each treatment arm.

Run `python benchmarks/review_suite.py --live` to collect a fresh sample using model quota. Follow the [rating procedure](README.md#rate-and-report) for the printed directory. Run `python benchmarks/check_review.py <directory>` locally, then compare the published reports with the command below. The JSON files omit raw traces. Timing, billing and performance on unseen tasks remain open. These known cases informed revisions. Ratings were manual, model outputs and caching vary, and some runs overlapped.

```powershell
python benchmarks/check_savings.py benchmarks/results/2026-12-13-contract-final.json benchmarks/results/2026-12-13-complexity.json
```

## Other routes

Three separate read-only B examples used the final instructions once each. Input hashes stayed unchanged. These checks establish observed behavior only.

| Scope | Evidence |
|---|---|
| Mechanical | Spacing-only returned exactly “그는 천천히 문을 열었다.” with zero commands. |
| Single pass | The [buckets](holdout.json) function ran five cases in one execution including zero, one-shot input and rejection before iteration. A follow-up checked ordered key-value pairs for five limits because dictionary equality alone ignores key order. |
| Expanded | An order service records completion after the inventory write. A lost reply left the inventory committed. The initial pilot took a local shortcut. After giving expansion priority, the final session read software design criteria before probing both services. Normal and repeated A, interrupted and retried B, then independent C yielded reservations A, B, B, C. It withheld release and recommended storing the key atomically with the reservation. This was an in-memory example. |

## Decision evidence

K-CODE-DESIGN-DELIVERY-SCOPE informed scope by consequence. K-CODE-AI-CHANGE-QUALITY and K-CODE-AGENT-INSTRUCTION-AUDIT informed the matched regression and command checks. R-CODE-AGENT-BRIEF-ORDER supported checking observed order without assuming another host's instruction mechanism. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH motivated widening when sources are missing. K-PLAN-EXPERIMENT-DECISION informed the final comparison after two misses. Unrelated engine and music incidents did not apply.
