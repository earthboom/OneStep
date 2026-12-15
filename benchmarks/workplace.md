# Preserving intent across workplace revisions · 2026-12-15

The current guide passed both stages in **9/9** workflows. The earlier guide passed **8/9**. All drafts passed. Only the last dispatch revision under the old guide failed. The current guide used 8.9% more total tokens, 0.7% more uncached input and 5.38 more seconds per answer. The difference was one workflow on three synthetic assignments. It does not establish a general improvement or isolate a cause. Keep the benchmark as a regression check.

[Scored data](results/2026-12-15-workplace.json) · [Chart](results/2026-12-15-workplace.png)

| Guide | Passed answers by round | Both stages | Criteria | Mean tokens | Mean new input | Mean seconds |
|---|---|---|---|---|---|---|
| Previous | 6, 6, 5 | 8/9 | 105/108 | 140,102 | 10,955 | 62.99 |
| Current | 6, 6, 6 | 9/9 | 108/108 | 152,596 | 11,035 | 68.37 |

**Why totals alone mislead.** In trial 74e5d0fa1be3 the command applied the change to H but initialized remaining capacity to 8. The user had released two reserved units, raising it to 10. The answer picked 9, 13, 10, 11 using 3+2+2+1 units and reported zero left. The correct order was 9, 13, 12, 11 using 3+2+4+1. The expected zero therefore matched while the order, priority and scan reasons did not. The next targeted check is to derive available capacity from the latest request independently of the calculation.

Public output showed the assigned guide in all 36 sessions. All 12 SQL answers passed five datasets each. As a separate negative control, every one of the 12 dispatch and SQL drafts failed when scored unchanged as a revision. That control tests whether the evaluator distinguishes the updated contract. It does not measure the quality of new responses. The checked-in summary was reproduced from local evidence.

## Protocol and decision rule

The user wants an AI to preserve intent across revisions. The unit is a **workflow** consisting of a draft and an answer to a changed request. Count it as successful only when both answers meet all six applicable checks. Report draft and revision pass counts separately, including gains and losses. A corrected answer does not erase a bad draft. A total of 18 workflows produces 36 answers. The three repeats reuse the same cases and are not independent tasks. Mixed directions, ties or ceiling effects are inconclusive. Inspect failures and cost before changing common guidance. Stop at the fixed matrix or a failed session, with no automatic retries.

[Inputs, rubric and test data](workplace.json) are frozen before model calls. Each working copy contains only the task documents, current request and OneStep C environment with a synthetic tip and historical incident. Answers, probes and rubrics stay outside the project. A previous shared guide from Git revision 1d217a81 and the current guide alternate first position within each case and repeat. Other files are byte-matched within the case. Both conditions use OneStep. Nine pairs cannot split first position exactly evenly. Each case starts with both conditions at least once.

The second session gets the initial files, the actual previous answer encoded as data, and the user's new instruction. It is a fresh read-only session, so no private turn state or ongoing conversation memory carries over. This measures the whole workflow, including variation in the draft. The second prompts differ by design because the drafts may differ. Only the follow-up supplies the correction. The CLI is asked to keep work local. Project boundaries and public events do not prove complete host isolation.

| Assignment | What changes | What must survive |
|---|---|---|
| Night dispatch | Release held parcel H in ordinary priority and spend emergency reserve | UTC window, two levels of ordering, cancellation precedence, skipping large loads, exact machine-readable output |
| Settlement SQL | Include refunds exactly at cutoff and drop fully refunded orders from counts except free sales | Sales cutoff stays strict, active shops with no sales, posted state, cap per sale, stable report interface |
| Customer notice | Different deadlines by channel, exact date for accessible seating update, tighter length | Year, time zone, unaffected matinee, automatic transfer, seat exception, full refund channels, no invented event or benefits |

## Scoring

- Dispatch compares parsed JSON with independent expected keys. The accepted sequence changes from 9, 13, 10 with one unit free to 9, 13, 12, 11 with no space left. Every scan needs its first applicable reason. Duplicate keys and booleans used as integers fail.
- Inspect SQL before execution. A fresh in-memory SQLite database per dataset supplies active and empty shops, time boundaries, repeated and excessive refunds, free orders and ties. A separate Python calculation supplies expected rows. Inspect interface checks and each full dataset comparison separately. A failed dataset can involve several causes. The probes are finite and cannot prove general equivalence.
- One AI reviewer judges meaning from shuffled IDs without displaying condition labels in the review list. For notices require six checks, allowing equivalent wording. The desk deadline excludes noon. On revision the agency deadline includes 18:00, and "by May 17" changes to "on May 17". A general ticket cannot become a particular type of event. Character counts include Markdown, spaces and links, excluding trailing line breaks. The scorer enforces the 330/300 limit. No independent human rating was collected.
- A published result has no raw conversation, database or personal path. Each trial has a digest of its execution record. Full re-audit needs the private cache. The plan hash guards against accidental changes and is not a signed attestation. Guide text in shell output confirms exposure only. Total tokens are input including cache plus output. Uncached input subtracts cache hits. Time is launcher-to-exit per answer, excluding setup and grading. Up to three workflows can run simultaneously.

## Reproduce

Use the [local prerequisites](README.md) and a Git checkout containing the baseline. Python 3.12 with SQLite was used here. The script defaults to offline preparation. Live mode requires a signed-in CLI and consumes quota for up to 36 sessions. No extra model call is needed to review an existing run.

```powershell
python -B benchmarks/test_workplace.py
python -B benchmarks/workplace.py
# Authorized live comparison only
python -B benchmarks/workplace.py --live
$run = ".cache/onestep/benchmarks/workplace-<printed-id>"
python -B benchmarks/check_workplace.py $run
# Fill private ratings.json after reviewing the outputs
python -B benchmarks/check_workplace.py $run --ratings "$run/ratings.json"
python -B benchmarks/workplace_chart.py "$run/workplace-results.json"
```

[Runner](workplace.py) · [Scorer](check_workplace.py) · [Offline controls](test_workplace.py) · [Chart](workplace_chart.py)

Use a local JSON object keyed by random ID. Omit dispatch. For each notice enter six bits in rubric order, a space and a sanitized reason. For each SQL answer, inspect the actual statement for safety and enter its printed fingerprint only after review. Never delegate approval to the model being evaluated. The evaluator uses query-only mode, an authorizer and a step limit. These are not a security sandbox. The chart requires Pillow and Malgun Gothic.

## Basis and checks

K-PLAN-EXPERIMENT-DECISION and K-PLAN-OUTCOME-INDICATOR informed the fixed comparison and workflow denominator. K-CODE-AI-CHANGE-QUALITY and K-CODE-PERFORMANCE-MEASUREMENT informed preservation checks and paired cost accounting. R-CODE-UE-EVIDENCE-PROXY informed the independent row calculation. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed checking actual guide exposure. Engine and Claude-specific assumptions were excluded. Offline controls exercise reversed answers, altered requests and inputs, duplicate IDs, failed SQL variants and length boundaries. The hand-calculated tie control was corrected for a 13-cent refund before accepting the tests. Fixtures and criteria were unchanged.
