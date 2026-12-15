# Check changed intent against work and verification

On a follow-up, compare the current request with the previous decision. For each addition, replacement or withdrawal, trace the exact condition to the calculation or behavior, the verification input, the expectation and any dependent decision. Preserve unaffected constraints. Stop using a result as soon as one of its premises changes. A successful rerun with the old inputs still answers the old question.

For small or output-only tasks keep this in the working brief. Calculate an independent observable from the latest request before inspecting the answer. Check a nearby unchanged case too. For a notice inspect both the new deadline and who still has the old deadline. For a capacity change reconcile the sum of selected loads with the newly available units. If only the total agrees, check the actual selections and reasons. For an unresolved conflict, return to the [affected decision](work-lifecycle.md) and hold its consumers.

## Optional executable check

Use this for **trusted deterministic Python** checks whose meaningful inputs can be expressed as a JSON object. It extends the [existing evidence runner](checking-evidence.md#record-a-current-run). The [reduced dispatch fixture](../../benchmarks/examples/revised-dispatch/spec.json) includes a separate verifier that enumerates feasible load selections. The runner only executes explicitly approved scripts. Temporary directories do not provide a sandbox. Never replay a real external effect.

1. Save the latest instruction verbatim in a UTF-8 text file and mirror it in `request`. Store reviewed previous and current JSON objects. Include all three, the production entry point, its dependencies and the independent oracle in `targets`. Declare `run` as the entry point followed by the current JSON path.
2. Set `intent_change` to the paths `latest`, `previous`, `current`, `oracle` and a `changes` object. Each changed top-level key needs a literal `quote` from the request, typed `before` and `after` values, and a separately derived exact stdout string `reverted` for reversing only that change. Omit `before` on addition and `after` on removal. JSON null is a value. Group inseparable changes under one key. Use a distinguishing fixture when the output would otherwise stay the same. Preserve the ordinary exact `expected` for the current case.
3. For the latest input and each reversal, the production entry and verifier must independently reach the reviewed output. Each runs in its own clean directory. Production receives no verifier, previous JSON or request file. The self-contained verifier sees only its own script and the tested JSON. If an ordinary `control` is also required, keep the existing production JSON format and print just the expected primary string in the oracle. All existing risk obligations remain. Put builds, mutations and external processing in separate linked checks.

From the checkout root, choose a new local output path and use the digest printed by the runner, retained outside the record.

```powershell
$spec = "benchmarks/examples/revised-dispatch/spec.json"
python -B tools/check_evidence.py $spec --plan --require-intent dispatch
python -B tools/run_evidence.py $spec dispatch --intent-oracle verify.py --out run.json -- dispatch.py current.json
python -B tools/check_evidence.py $spec --require-intent dispatch --results run.json --trusted SHA256
```

Repeat `--require-intent ID` for each required check to prevent dropping its declaration. A plan validates inputs without executing. Only a complete trusted audit can support handoff. `verified_changes` lists passing fields. A failed receipt identifies work or oracle and the current case or reversed field. Inspect the request, mapping and actual input before fixing either side. Keep the failure and use a new output for the rerun. Dependent runs must be refreshed.

The checker detects drift in recorded sources, declared inputs, scripts, controls and execution bindings. It cannot discover a user message never supplied to the review, establish that a quote means the mapped value, prove algorithmic independence or attest to an untrusted environment. Review these boundaries directly. For other runtimes use the same comparison with native evidence.
