# Preserve requirements across handoffs

Use the [existing brief](work-lifecycle.md) in any domain. Keep the same ID for each independently testable obligation. Compare each stage directly with the current user request and governing contracts. Check in reverse for added work, arbitrary defaults and lost exceptions. For a small task a single sentence can carry this trace.

| Decision | Evidence before continuing | If it diverges |
|---|---|---|
| Requirements | Current clauses, preserved contracts, withdrawals and independent expectations | Clarify the affected acceptance condition at step 2. |
| Plan | Every ID has an intended outcome and scope. Include a case beyond the examples. | Repair the plan at 3 and review at 4. |
| Design | Each ID has a mechanism, owner and the same observable outcomes. Walk through the distinguishing case. | Repair at 5 and review at 6. |
| Implementation | Follow the real caller to the mechanism. Observe outputs on the reviewed inputs, including an unaffected case. | Diagnose first. Return to 7 for a confirmed implementation error, or to the earlier faulty decision. |
| Final review | Recheck the actual deliverable, exceptions and dependent results against the source. | Hold stale consumers. Rerun affected checks in dependency order, then repeat integration review. |

For example, “30 days or more” still includes day 365. A plan listing only days 30 and 31 loses the rule. A design using >30 loses the boundary. An implementation limited to the examples fails on day 32. Passing a later step cannot clear an earlier mismatch. A changed request reopens its agreements even when IDs stay unchanged.

## Optional executable example

The [membership fixture](../../benchmarks/examples/stage-trace/spec.json) measures two individual predicates. It leaves their combined effect for a separate integration check. Use a standalone copy so the surrounding repository's unrelated changes are not part of this example. Run each command only after the preceding one passes. For real work keep the project's Git checks enabled.

```powershell
$dir = Join-Path ([IO.Path]::GetTempPath()) ("stage-" + [guid]::NewGuid().ToString("N"))
Copy-Item benchmarks/examples/stage-trace $dir -Recurse
$spec = Join-Path $dir spec.json
python -B tools/stage_trace.py $spec member --through requirements
python -B tools/stage_trace.py $spec member --through plan
python -B tools/stage_trace.py $spec member --through design
python -B tools/check_evidence.py $spec --plan --require-stages member
$out = Join-Path $dir result.json
python -B tools/run_evidence.py $spec member --out $out --stage-replay -- work.py cases.json
$pin = Read-Host "Runner SHA256"
python -B tools/check_evidence.py $spec --results $out --trusted $pin --require-stages member
```

### Define the decisions

1. Use [intent review](intent-review.md) and a deterministic Python check. Set `stage_trace` to three different relative paths named `inputs`, `plan` and `design`. The run takes the inputs path as its only argument. Declare the entry, runtime sources and inputs as targets. Keep the user text, contracts and planning files outside runtime targets.
2. Key each input array by active clause ID, explicit withdrawal ID or `contract.1`, `contract.2` in assumption order. Exclude superseded clauses, marked defaults and examples. Supply at least two different inputs and distinct expected results per ID. Use the canonical JSON string from Python `json.dumps(expected_by_id, sort_keys=True)` for `expected` and the same serialization for actual stdout. Independently derive expectations before implementation. Simple scalar comparisons require Boolean results at the boundary and on both sides. Integer thresholds also require adjacent inputs and one farther input on the extending side.
3. Each step up to design can be checked before later files exist. Review the emitted IDs. Put the reviewed requirements digest in the plan's `basis`. Its `items` repeat each exact `rule`, linked `check` excerpt and typed `outcomes`, with a `decision` describing the plan. In the design use the verified plan digest as `basis`, give the implementation decision and add a `handler` such as `work.py:age` per ID. Scalar decisions use a matching comparison. Check general prose independently. A basis mismatch after a file, tool or line-ending change requires review before replacing the digest. Never automatically refresh it.
4. The stage command reads files only. It returns a stage and return step on failure. `--require-stages ID` detects a removed trace at planning and audit. Retain the trusted run digest separately. A changed plan invalidates the design. A changed design or implementation invalidates prior execution evidence and its dependent passes. Independent checks can run separately.
5. Use `--stage-replay` only for reviewed, repeatable local code without external effects. A fresh Python process rotates each input list one position and must produce the same rotation of the independent predictions. Both runs must reach every declared function in the staged files. Keep existing control and coverage requirements. A declared control uses the normal primary/control wrapper in both runs with an unchanged control. Keep builds, mutations and intent change reversals in separate linked checks.

### Derive cases from a requirement

Use [derive_semantics.py](../../tools/derive_semantics.py) for a supported rule. One binding sentence produces a **draft** with synthetic anchor inputs, predictions and pairs. No implementation runs. Example inputs, field encodings and the chosen test values do not add requirements. Review them against the actual input domain.

```powershell
python -B tools/derive_semantics.py "가입일수는 30 이상."
python -B tools/derive_semantics.py "나이는 18 이상이고 점수는 80 이상일 때만 허용한다."
python -B tools/derive_semantics.py "If age is at least 18 or points is greater than 70, return true, otherwise return false."
```

For a verified run, put `{"derive": true}` in place of the manual group list for each selected ID under `stage_trace.semantics`. Keep other IDs manual if needed. Supply the reviewed anchor inputs and predictions as usual. For positional data supply the field mapping too. The [dispatch spec](../../benchmarks/examples/semantic-replay/spec.json) uses this mapping.

```json
{"1.1": {"derive": true, "columns": {"노선": 1, "긴급": 6, "점수": 5, "id": 0, "소유자": 2}}}
```

At requirements review, compare `derived` and `probes` with the current source and check that each field refers to the right value. Derivation uses the exact reviewed clause or contract quote. It recomputes anchor predictions independently of the program. A mismatch, unsupported clause or absence of a distinguishing pair blocks this ID at step 2. A changed mapping or generated probe invalidates the plan. Require `--require-derived CHECK CLAUSE` at planning and audit to reject removal or substitution with manual probes. A successful audit reports counts in `verified_derived`, a subset of `verified_semantics`.

| Supported shape | Meaning and limits |
|---|---|
| `days is at least 30`, `점수는 80 미만`, `days <= 30` | One named integer inequality. Generate fresh values on both sides of the boundary. |
| Explicit Boolean decisions like the examples above | Up to eight integer fields, one inequality per field. Use AND or OR within one clause. Each field needs an anchor where it can affect the result. |
| `상태가 "활성" 또는 "체험"이면 허용하고 그 외에는 거부한다` or `If state is "active" or "trial", return true, otherwise return false` | Two quoted strings with an explicit fallback. Keep one accepted label unused. Check that a synthetic negative string is valid input. |
| [Korean priority rule](../../benchmarks/examples/semantic-replay/user.txt) | One eligible route per case, known owners, distinct integer IDs and integer scores. The flag uses 1 for priority and 0 for ordinary. The source must explicitly equate a missing flag with ordinary. Derive a priority reversal after owner selection, using the stated sort directions and limit. |

These are bounded sentence patterns. Do not discard exceptions to make a sentence fit. Resolve material ambiguity against the owner, or use reviewed manual pairs for other rules. The standalone draft does not resolve revisions across turns. The integrated path uses intent review and the current obligation IDs.

### Check the meaning of a rule in execution

For a behavior with plausible competing readings, choose an observable result and change **one** input in two ways. First preserve the result, then force a specific different result. Derive both predictions from the current request and governing contracts before looking at the implementation. If the source leaves a material distinction open, resolve it before asserting either meaning. Keep the original case and check the actual consumer. A change of field type or ordering can matter even when the summaries agree.

In the [dispatch example](../../benchmarks/examples/semantic-replay/spec.json), the request explicitly gives a missing urgent flag the same priority as 0. Case 1 returns IDs [3, 1]. Changing the first job's flag from 0 to NULL must keep [3, 1]. Changing it to 1 must produce [1, 3]. Case 2 makes the first two jobs share an owner so the same mistake changes the winner **before** the route limit. These are new inputs for a narrow regression, not a new estimate of model quality.

For manual probes, map a selected ID under `stage_trace.semantics` to a list of groups like this one.

```json
{"case": 1, "path": [0, 6], "same": null, "contrast": 1, "expected": [1, 3]}
```

- `case` is the one-based position in that ID's original inputs. `path` uses literal object keys and zero-based array indexes within the case. Use `[]` for a scalar case. Only a scalar leaf may change.
- `same` inherits the reviewed output. `contrast` requires the exact different output in `expected`, including order and JSON types. Both inputs must be new for this ID. The checker also verifies supported scalar bounds against the source. General rules require independent review of the paths, substitutions and predictions.
- Inspect the generated `probes` at requirements review, before accepting the plan basis. Changing a group reopens planning. Use `--require-semantics CHECK CLAUSE` once per required pair at planning and audit to detect removal. It implies a stage trace. A plan alone cannot pass an execution check.
- After reviewing the code and inputs, add `--semantic-replay` to `--stage-replay` for one additional process. It receives the original inputs with the variations appended, without predictions. The audit regenerates the probes, checks the bound execution and compares all results, including unaffected obligations. `verified_semantics` counts extra inputs per ID. On mismatch, review the anchor, changed value, expected and observed results. Repair the earliest divergence and rerun affected checks.

For a standalone copy, follow the same order and stop on any failure. A changed digest requires source review even in examples.

```powershell
$dir = Join-Path ([IO.Path]::GetTempPath()) ("semantic-" + [guid]::NewGuid().ToString("N"))
Copy-Item benchmarks/examples/semantic-replay $dir -Recurse
$spec = Join-Path $dir spec.json
python -B tools/stage_trace.py $spec dispatch --through requirements
python -B tools/stage_trace.py $spec dispatch --through plan
python -B tools/stage_trace.py $spec dispatch --through design
python -B tools/check_evidence.py $spec --plan --require-derived dispatch 1.1
$out = Join-Path $dir result.json
python -B tools/run_evidence.py $spec dispatch --out $out --stage-replay --semantic-replay -- work.py cases.json
$pin = Read-Host "Runner SHA256"
python -B tools/check_evidence.py $spec --results $out --trusted $pin --require-derived dispatch 1.1
```

[Regression tests](../../tools/test_semantic_replay.py) replay six reviewed model queries. The query sorting by `(urgent = 1) DESC` put NULL behind 0 and passed both original and rotated cases. The extra inputs reject it while preserving the other five queries. This checks the reviewed finite inputs through a Python entry point. It does not infer unrestricted natural-language semantics or establish SQL coverage for every input.

### Limits

The checker verifies the supplied structured decisions, supported comparisons, hashes, actual function calls and observed outputs. It cannot authenticate the supplied request, prove review chronology, understand arbitrary prose or prove that a particular call caused an answer. A script can call a function but discard its value. Review the caller and add independent controls for significant claims. No automated gate runs outside these commands.
