# Preserving scope in an implementation brief · 2026-12-15

The final paragraph passed 17 of 18 follow-up trials, with zero unsupported additions and all nine required questions. One answer described the 90-day boundary without clearly covering later dates. The preceding baseline also had zero additions. These trials cannot establish a reduction in their frequency.

[Chart](results/2026-12-15-scope-recheck.png) · [New tasks and criteria](interpretation_scope.json) · [Paired answers](results/2026-12-15-interpretation-scope.json) · [Follow-up answers](results/2026-12-15-scope-recheck.json)

| Metric | Previous preflight | First edit | Final follow-up |
|---|---:|---:|---:|
| Passed by round | 5, 4, 4 | 4, 5, 6 | 6, 5, 6 |
| Passed overall | 13/18 | 15/18 | 17/18 |
| Requirements covered | 100/105 | 103/105 | 104/105 |
| Unsupported commitments | 0 | 1 | 0 |
| Required questions | 9/9 | 9/9 | 9/9 |
| Unnecessary questions | 0 | 0 | 0 |
| Mean new input / output tokens | 1,572 / 491 | 2,245 / 339 | 1,600 / 311 |
| Mean total tokens including cached input | 21,974 | 21,699 | 21,537 |

## Interpretation

The first comparison used the [previous experiment](interpretation.md)'s changed paragraph as baseline. Its six new Korean assignments cover sorting, eligibility versus execution, an unrestricted time range, defaults, a newly confirmed contract and a partial withdrawal. Each had three repeats per arm in balanced order. The first edit gained four paired passes and lost two. Direction varied by round. One response (feb0b) assigned updating a contract the user had already updated. The final wording keeps completed decisions as facts and states the full rule before examples. It was retested on the same six tasks after seeing those failures. Treat it as a regression check.

One AI reviewer rated free text with the original criteria. The first 36 answers were viewed without arm labels. The separate 18-answer run had a known condition. A threshold example alone can leave the rest of the range unspecified. For membership, examples through day 31 leave day 32 unclear. For archiving, “including the exact instant” does not explicitly say what happens later. Accepting all four such archive responses in the paired trial and one in the follow-up changes the scores to 16, 16 and 18. This sensitivity is another reason to avoid a broad effectiveness claim.

Only the preflight paragraph was provided to gpt-6-sol through Codex CLI 0.163.0. No implementation or automated intent review ran in model sessions. The [optional review](../agents/references/intent-review.md) separately blocks selected unsupported acceptance details and keeps marked examples and implementation defaults outside active requirements. Regression tests cover the earlier direction, schedule and immediate-only mistakes, explicit obligations, a withdrawn rule and an independent contract. Arbitrary paraphrases still require review.

## Repeat

Use the [original rating format](interpretation.md#protocol-and-reuse). New runs use the current paragraph, which can differ from the one stored in the paired results. The last step of the following example retests whatever paragraph is then current. Only --live calls the model. Keep each plan digest separately from its working directory.

```powershell
$dir = ".cache/onestep/benchmarks/scope-" + [guid]::NewGuid().ToString("N")
python -B benchmarks/interpretation.py $dir --scope --live
$pin = Read-Host "Frozen plan digest printed by runner"
python -B benchmarks/check_interpretation.py $dir --pin $pin
# Score blind.json into ratings.json
python -B benchmarks/check_interpretation.py $dir --pin $pin --ratings "$dir/ratings.json"
$next = "$dir-recheck"
python -B benchmarks/scope_recheck.py $next --live
$second = Read-Host "Follow-up plan digest"
python -B benchmarks/scope_recheck.py $next --pin $second
# Score the second blind.json separately
python -B benchmarks/scope_recheck.py $next --pin $second --ratings "$next/ratings.json"
python -B benchmarks/interpretation_chart.py "$dir/interpretation-results.json" --followup "$next/scope-recheck.json"
```

K-CODE-ACCEPTANCE-GLOSSARY and K-CODE-DESIGN-DELIVERY-SCOPE informed boundary and scope checks. K-CODE-AI-CHANGE-QUALITY informed paired controls. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed checking both active clauses and contract evidence. K-CODE-AGENT-INSTRUCTION-AUDIT, R-CODE-AGENT-BRIEF-ORDER and R-CODE-UE-EVIDENCE-PROXY informed checking actual prompts, answers and events. No engine or unrelated authentication assumptions were transferred.
