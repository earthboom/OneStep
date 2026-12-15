# Requirement retention across handoffs · 2026-12-15

**The comparison is inconclusive.** The added paragraph preserved one more requirement across three stages. The final queries tied on the frozen checks. One query under the added paragraph failed an exploratory test. Keep the stage comparison and add harder, unseen cases before expanding the instructions.

[Chart](results/2026-12-15-retention.png) · [Requests, rules and probes](retention.json) · [All 54 outputs, decisions and usage](results/2026-12-15-retention.json) · [Separate diagnostic](results/2026-12-15-retention-diagnostic.json)

| Endpoint | Base | With handoff paragraph |
|---|---:|---:|
| Plan | 71/72 | 72/72 |
| Design | 71/72 | 72/72 |
| SQLite behavior | 72/72 | 72/72 |
| Same rule passed all three stages | 71/72 (98.6%) | 72/72 (100%) |
| Uninterrupted by round | 24, 23, 24 | 24, 24, 24 |
| Workflows with no miss in any stage | 8/9 | 9/9 |
| Final queries passing all frozen tests | 9/9 | 9/9 |
| Additional dispatch diagnostic, excluded above | 3/3 | 2/3 |

**What changed.** In round two of renewal under the base instructions, the plan turned a fixed day-100 cutoff into a window ending 100 days after each application. The design repeated that reading. The SQL used `day <= 100` before ranking and measured elapsed days from 100. This is one first loss and one recovery. The eight other paired workflows tied on uninterrupted coverage. The model could reread the original request at each stage. We cannot isolate the cause of recovery.

**What the frozen tests missed.** We added a diagnostic after reading the SQL and before inspecting arm totals. Treat only `urgent=1` as urgent and let NULL compete with 0 by score. One added-guidance query in round three sorted by `(urgent = 1) DESC`. In SQLite this puts NULL behind 0. It returned IDs 2, 3, 5 instead of 1, 2, 4, affecting route selection and owner deduplication. The interpretation of NULL is an assumption. We ran the same fixture against all six dispatch queries. This finding motivates a fresh test and cannot establish harm from the paragraph.

| Mean per three-stage workflow | Base | With handoff paragraph |
|---|---:|---:|
| Input including cache | 65,308 | 65,096 |
| Uncached input, mean / median | 11,064 / 6,026 | 7,453 / 6,184 |
| Output | 1,683 | 1,635 |
| All input plus output | 66,991 | 66,731 |
| Sum of CLI durations | 50.19 s | 49.29 s |

Total tokens decreased 0.39%. Mean uncached input fell 32.6% while the median rose and the third round reversed direction. Cache reuse, CLI startup and concurrent lanes were uncontrolled. The comparison does not demonstrate reliable savings. Some optional MCP clients logged startup warnings. No tools were required or called.

## Method and limits

We used gpt-6-sol via codex-cli 0.163.0 with Python 3.14.3 and SQLite 3.50.4. The base uses the current preflight and final comparison paragraphs. Only the handoff paragraph from [shared instructions](../agents/vegabond-agent.md) varies. This isolates a prompt change. Full project routing, linked references, automatic gates and repair loops are outside this test.

We froze the protocol, three Korean requests, eight numbered rules per request and probes before running. Each case had one lane, with arm order alternating by case and round. Each of 18 workflows used three fresh read-only sessions, without retries or corrective grading messages. Each saw the request and schema. The next session received the preceding answer as JSON. Even imperfect work continued for measurement. Session IDs, input reconstruction, public event streams, output hashes and unchanged project files were checked locally. The hashes detect mismatches within this run and do not certify the provider.

One AI reviewer scored 36 texts in random-ID order in two batches with arm and repeat labels hidden. Each rule needed explicit or necessarily implied support from the current text. Repeating the user's no-fallback wording counted for renewal rule 3. After SQL review, 18 queries ran against eight in-memory fixtures each. Scores count ordered row matches. Each rule contributes once per workflow to uninterrupted coverage. Missing the same rule twice counts once for first loss. An implementation pass after any loss counts as recovery. The [offline tests](test_retention.py) replay all outputs and summaries, check 24 faulty query variants against independent references and reject altered handoffs.

These 72 observations per arm repeat 24 rules. They are correlated and near the maximum. There is no second independent text rating. The stock prompt mentions warehouses but gives no warehouse key. All six designs flagged this. We scored the eight predeclared item-level rules only. No claim covers warehouse partitioning, general software development or complete SQL equivalence.

## Reproduction

Use Python 3.10+, PyYAML, Git, an authenticated npm Codex CLI and a fresh local directory. Only the live command spends model quota. Keep raw events private. The chart needs Pillow and Malgun Gothic.

```powershell
python -B benchmarks/test_retention.py
$dir = ".cache/onestep/benchmarks/retention-new"
python -B benchmarks/retention.py $dir --live
$pin = Read-Host "Frozen plan digest printed by runner"
python -B benchmarks/check_retention.py $dir $pin "$dir/blind.json"
# Save a rated copy as ratings.json before inspecting arm labels
python -B benchmarks/check_retention.py $dir $pin "$dir/result.json" --ratings "$dir/ratings.json"
python -B benchmarks/retention_diagnostic.py "$dir/result.json" "$dir/diagnostic.json"
python -B benchmarks/retention_chart.py "$dir/result.json" "$dir/diagnostic.json" "$dir/card.png"
```

Leave IDs, answers and fingerprints intact. Fill in one-based missed rule indexes in `missed` (empty for full credit) and a reason for each failure. Set `reviewed` to true only after inspecting the SQL. Use trusted local results for the diagnostic. For a dry preparation omit `--live` and use a different directory.

K-PLAN-EXPERIMENT-DECISION and K-PLAN-OUTCOME-INDICATOR informed the fixed budget, endpoints and decision rule. K-CODE-AI-CHANGE-QUALITY and K-CODE-DESIGN-VALIDATION-EVIDENCE informed paired inputs and executable consumer checks. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed inspection of actual answers and turns. R-CODE-UE-EVIDENCE-PROXY motivated independent expected rows and fault controls. Its game-specific checks do not apply.
