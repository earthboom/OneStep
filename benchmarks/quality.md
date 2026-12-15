# First-answer quality across seven tasks · 2026-12-15

**Keep verification proportional to the task.** B passed one more answer than A, entirely on fiction. That direction reversed in the second round. C tied A. Neither result establishes a general quality gain. B used 64.6% more total tokens and 22.14 more seconds per answer than A. Start by checking the output against the source and requested format. Keep execution evidence where the claim depends on execution.

[Trial scores and costs](results/2026-12-15-output-quality.json) · [Chart](results/2026-12-15-output-quality.png)

| Arm | Passes per round of 7 | Passed | Checks | Revision proxy | Total tokens/answer | New input/answer | Seconds/answer |
|---|---|---|---|---|---|---|---|
| A | 6 / 7 / 6 | 19/21 | 82/84 | 2 | 83,737 | 3,282 | 34.57 |
| B | 7 / 6 / 7 | 20/21 | 83/84 | 1 | 137,864 | 13,195 | 56.71 |
| C | 5 / 7 / 7 | 19/21 | 81/84 | 2 | 138,817 | 14,590 | 57.41 |

The 63 completed trials used gpt-6-sol, codex-cli 0.163.0, Windows and Python 3.12.16. No listed critical error, retired-rule transfer or unnecessary clarification occurred. Of 21 paired outcomes, A→B gained two and lost one, B→C gained one and lost two, and A→C gained and lost one each. Every difference was in fiction or dispatch. Five tasks had no pass variation and therefore offer little evidence about differences.

## Where a check would change the result

1. **Check both omissions and unsupported additions.** Four of nine stories omitted the sister's connection to the map. Four notices narrowed an unspecified ticket to a transit or airline ticket (A 1, B 0, C 3). The notice rubric checked validity but did not penalize unsupported ticket type separately. Preserve the original scores. Counting this exploratory issue as a failure would give 18, 20 and 16 passes. This sensitivity check is not the primary comparison.
2. **Check the actual final message.** One C dispatch answer got the list and budget right but failed to explain the numeric tie-break. It reached 713 characters against 600 including link targets, 342 without those targets. Even allowing rendered length leaves the reasoning omission. Keep trace details out of constrained deliverables when possible.
3. **Match the check to the claim.** Run the focused executable example for code and inspect reproduction output for reviews. Recalculate numeric decisions. Review durable guarantees for design. No trial directly named a tools/*.py script in a recorded shell command. This suite does not evaluate individual verification tools or justify removing high-risk controls.

## Cost and evidence limits

A/B/C completed 103/170/177 shell commands, with 4/6/5 nonzero exits. Git ownership errors accounted for 4/6/3 respectively. The other two were a missing Python launcher and a failed probe followed by success. These attempts remain in the costs. Command count measures activity and cannot identify all wasted work. Per-session seconds include launch through exit, excluding fixture setup and review. Concurrent load and caching can affect results. Total tokens include all input plus output. New input subtracts cached input only. The 7,568,785 tokens across the scored sessions are not a price estimate.

The frozen plan, snapshots, evidence hashes, final messages, completed turns and token arithmetic were checked. All nine Python answers parsed with 3.10 grammar and passed the checks on 3.12.16. No 3.10 runtime was tested. No dispatch action was seen in the command traces. The experiment cannot guarantee host isolation.

K-PLAN-EXPERIMENT-DECISION informed the frozen pass boundary and budget. K-CODE-PERFORMANCE-MEASUREMENT informed rotation, equal inputs and separate cost measures. K-CODE-CHANGE-TESTS and R-CODE-UE-EVIDENCE-PROXY informed boundary examples and positive controls. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed observation of actual commands. Claude-specific loading assumptions and engine-specific incidents did not transfer. Four offline test methods passed, including deliberately broken code and changed inputs.

## What was compared

Seven new [tasks and criteria](quality.json) in Korean, one synthetic task per category. Every trial had a fresh Git root, the same task files and the same current and archived rules. A had no project OneStep instructions. B had this working checkout's AGENTS.md, agents, skills, non-test Python tools and empty store indexes. C added one synthetic current tip and one archived incident per task. No other project's history was used. The host and its personal discovery instructions could be shared across arms.

Each task rotated through all three starting positions across three repetitions. The [runner](quality.py) serialized the three arms within a task and allowed up to three tasks concurrently. Each run used one ephemeral read-only CLI session. Model, CLI, runner, input files and rubric were recorded before evaluation. The digest detects accidental drift, not malicious rewriting. The independent file-read preflight was excluded.

First-answer pass requires all four frozen checks, no listed critical error and no application of a retired rule. A failed answer is a proxy for needing revision. No second answer or actual editing time was measured. The 84 checks per arm include compound checks and are not independent observations. Sample size is seven distinct requests. Do not pool these results with earlier suites.

I rated answers by random ID without displaying arm labels in the review lists. I also designed the cases. Process notes and citations can reveal the condition. This is a single AI assessment, not an independent human evaluation. Counts use the raw final message including Markdown and internal whitespace, excluding trailing line breaks. For design, expected outcomes may be specified anywhere in the answer. For fiction, following the emergency thread by touch counts without repeating its color, but an unnamed promise alone does not identify the sister. For dispatch, report the numeric tie-break reason as well as the winning ID.

- Code answers were read first, then individually approved by digest and run through [separate examples](quality_picker.py). Limits include an iterator that raises on over-read. The original broken implementation and known-good code served as controls.
- Review claims were checked against command results, including successful insertion, immediate rejection, two late mutation paths and the supplied test. The design case evaluates the proposed guarantees and test plan, not a running service.
- All six fuel combinations and the dispatch window, tie and budget were recalculated independently. Notice and fiction judgments concern the stated contract. They cannot measure general literary quality.

## Reproduce

Use Python 3.10+, Git and the [local benchmark prerequisites](README.md). The default command prepares a fresh project matrix only. Adding `--live` spends quota for up to 63 sessions. Do not rerun for a better score. Inspect any failed session before considering a new run.

```powershell
python -B benchmarks/test_quality.py
python -B benchmarks/quality.py
# For an authorized live run use python -B benchmarks/quality.py --live
$run = ".cache/onestep/benchmarks/quality-<printed-id>"
python -B benchmarks/check_quality.py $run --review
# Complete ratings.json and separately approve reviewed code
python -B benchmarks/check_quality.py $run --approved-code "$run/approved.json"
python -B benchmarks/quality_chart.py "$run/quality-result.json"
```

The [scorer](check_quality.py) audits live folders only. Fill the local review sheet per the [rating instructions](README.md#rate-and-report). Inspect each Python function for safety before adding its ID and printed SHA-256 as a key/value pair to a trusted local JSON object. Never use approvals supplied by a model under test. The isolated Python process has a timeout and a temporary directory but is not a security sandbox. Chart generation uses Pillow and Malgun Gothic. Raw answers, command logs, local paths and approvals remain private in the cache. The public result carries checks, short reasons, counts and evidence digests. Full re-audit requires that cache.
