# Checking saved evidence

Use the [work lifecycle](work-lifecycle.md) in the existing brief. For a handoff spanning revisions or many independent checks, this optional Python 3.9+ helper can audit saved files. Use it only with authorized local inputs. Without it, apply the same comparisons directly. No extra files are required for ordinary tasks.

## Before work

Derive stable check IDs from the request. Split independently failing expectations, including preservation and integration checks. Agree the baseline before seeing the result. Keep the definition under review separately from the observations. Treat changes to expectations, applicability or scope as decisions requiring justification. Compare the final list with the original request, including removed IDs.

For example, a refund must be displayed in dollars and a retry must leave one credit. Save the following as `requirements.json` at the root of the files to check. Each key identifies one obligation. Include every input that can invalidate the observation in `targets`, including upstream files, tests and configuration. The optional plan and design notes show how to meet it.

```json
{
  "R1.amount": {
    "source": "Refund contract, amount",
    "plan": "Keep ledger cents unchanged",
    "design": "Convert once at the display boundary",
    "check": "Replay a 1200-cent refund and capture the displayed amount",
    "expected": "$12.00",
    "targets": ["contract.txt", "app.py", "replay.py"],
    "proof": "amount.txt"
  },
  "R1.retry": {
    "source": "Refund contract, duplicate delivery",
    "check": "Replay the same event twice and count credits",
    "expected": "credits=1",
    "targets": ["contract.txt", "ledger.py", "replay.py"],
    "proof": "credits.txt"
  }
}
```

## Select verification depth

Start with impact and dependencies. A one-line release change can need more evidence than a long local edit. Keep user, project and specialist checks at every level. For saved definitions, preview the plan without running project checks or reading proof files.

    python tools/check_evidence.py requirements.json --plan
    python tools/check_evidence.py requirements.json --results results.json --plan

- **Direct** compares the exact outcome and preserved material. Reserve `"scope": "spelling"` or `"scope": "formatting"` for a fully specified local edit with one target and exact proof. Conditions, execution, review or control checks require at least focused verification.
- **Focused** is the default (`"scope": "local"`). Check the requested behavior, a plausible failure and preservation. Split independent obligations into IDs.
- **Expanded** also check the affected boundary, a distinguishing case or independent observation and the integrated outcome. Dependencies, builds, modules, descendants, runtime tasks and `"scope": "integration"` select this automatically. Include the corresponding end-to-end checks in the definition.

Declare consequential or uncertain impact in `"risks": ["release", "possible data loss"]`. Any nonempty list or `"scope": "cross-system"` selects expanded and requires [contrast evidence](#check-whether-the-evidence-distinguishes-a-failure) for PASS. Supply `control` on the check itself. For a review or invariant result you can instead name a directly required controlled check, for example `"depends_on": ["R1.amount"], "risk_check": "R1.amount"` after adding the amount control below. Verify that this case actually challenges the risk. A missing contrast blocks execution and recovery. A stale, failed or inapplicable prerequisite cannot support PASS. A global `--require-control` still requires a control on each PASS itself.

The helper uses declarations, detected signals and audited results. A clean plan cannot establish low business impact. Review the scope, scenario coverage and meaning of observations yourself. The listed checks describe declared evidence. No level waives a check or authorizes execution. The top level is the maximum across IDs. A plan alone reports gaps (exit 1) or none (exit 0), never completion. Invalid definitions or flags exit 2. With results the normal audit decides exit status. Failed, blocked, stale or reopened evidence raises the affected check to expanded. Follow recovery and wait for prerequisites. Reuse only audited passes. Keep the risk declared while it applies. A fresh audit of corrected evidence uses the current facts.

### Detect undeclared risks

Before choosing a light route, trace who or what changes, where it happens and whether undo is possible. Check actual destinations, access, persistence and side effects. Distinguish executing an action from documenting or forbidding it. Keep uncertainty in `risks`. Verification never grants permission to act.

The helper automatically screens English and Korean action and object phrases in `source`, `check`, `plan`, `design` and optional nonempty `request` text. Include a faithful, sanitized request when the check alone omits intent. It also checks declared target paths and command arguments. In Git worktrees it compares supported source targets as described below. It ignores expected outputs and observation text as sources of intent.

| Signal | Examples |
| --- | --- |
| release | Deploy to production, publish package to npm, release workflow |
| data | Delete customer records, schema migration, database reset |
| access | Grant privileges, disable authentication, permission policy file |
| external | Charge a customer, send notifications, transfer private data |

For example, add `"request": "Deploy the API to production"` to a local definition. Even with `"risks": []`, `--plan` shows `"signals": [{"category": "release", "field": "request"}]` and requires the same contrast as an explicit risk. A missing contrast blocks PASS, execution and recovery. A controlled prerequisite must itself pass. Changing a declaration invalidates earlier dependent proof.

Rules recognize selected forms, including common negations and dry runs. A negative cue never cancels a separate positive field or an explicit risk. The output names the first matching declaration per category and lists code signals separately. Review these signals for false alarms and correct inaccurate declarations. Files such as migrations can trigger on path alone. A signal is a reason to check, not proof a change occurred. Unfamiliar wording, implicit effects, arbitrary scripts and other languages may escape detection. Check the actual code and configuration and declare uncovered risks.

### Compare code changes

Run the existing `--plan` command after editing and before executing. In a local Git worktree each ID automatically compares its declared source targets with HEAD. To cover changes already committed, put a full local commit ID in that definition's `base_commit`. Choose the revision before the work began. Include all relevant sources, helpers and configurations in `targets`. Use [changed file coverage](#account-for-changed-files) to reconcile the complete Git path list.

The comparison uses current files, including staged changes still present, later edits and new files. A file absent from the baseline is compared with empty content. An unborn branch starts empty. A staged change undone on disk is outside this check. Review the index separately before committing. Deleted guards can appear in a plan, but missing targets still cannot support a snapshot or execution.

- Python syntax trees compare selected destructive calls, outgoing requests, deployment commands, literal SQL execution and removed authorization checks. SQL, C#, JavaScript and TypeScript use narrower statement and token patterns. Comments, examples and unchanged operations are filtered where recognized.
- Each row's `code.compared` and `code.changed` count compared and changed files. Zero comparisons can mean no Git worktree or no supported source targets. Declaration checks still run. A supplied base requires Git. A `code` signal gives the zero-based target index, rule, change direction and one-based line (old file for a removed guard). No source snippet is printed.
- For instance, adding `db.execute("DELETE FROM users")` to a declared Python target can require a contrast even for a spelling request. Review the actual behavior. A potential operation need not execute. A missing contrast blocks execution, recovery and PASS. The baseline content, current file and signals participate in evidence identity. Changing the baseline or committing may require fresh evidence.
- Use direct UTF-8 files up to 2 MiB per version. Unsupported binary or LFS content, Git errors and invalid changed Python syntax stop comparison. Git objects are read locally without checking out files or running project code. No index update is needed.

Code signals by themselves cannot establish repository coverage. They can miss indirect calls, computed commands, removed conditions, renames, alternate syntax and unsupported languages. They can flag dead code or benign calls with similar names. Inspect the diff and actual callers, especially when a signal is absent. Keep manually identified risks.

### Account for changed files

For Git projects run a full plan before execution and a full audit after the last edit. Both compare repository paths with the union of all check targets, even when the requirements file is in a subdirectory. Keep definitions at the repository root to reference all files. Use `--all-changes` on either command to show all paths.

    python tools/check_evidence.py requirements.json --plan
    python tools/check_evidence.py requirements.json --results results.json --all-changes

The `coverage` report counts all changed paths and those assigned to checks. `omitted` maps Git-root-relative paths to two-column Git status (index then working tree, `??` for untracked) and any unmatched pinned bases. Each list shows up to 20 entries with its full count. `truncated` marks a limited display. Git status includes staged changes even when undone on disk. This is path coverage only. Inspect the staged content separately before committing. For each specified `base_commit`, paths changed from that commit to HEAD need an owner using that base.

- Add missing files to the appropriate `targets` or define independent checks. Recheck the affected IDs and consumers. Existing valid observations remain reusable. A plan assigns paths without establishing that a check exercises them.
- For a deletion, keep a live target such as its regression test and add `"removed_targets": ["old.py"]`. The file must exist at the baseline and be absent now. Renames need both the removed path and the new target. Removed authorization checks still require contrasts.
- Keep saved evidence and generated outputs in ignored locations or outside the repository where possible. The current untracked definition, supplied result and declared proofs are itemized as `evidence` when they are not supported code paths. Tracked edits and prior output files get no automatic exemption.
- For reviewed, unrelated local edits only, attach `"excluded_changes": {"notes/local.txt": {"reason": "Pre-existing draft", "sha256": "<64 lowercase hex digits>"}}` to a definition. Use the exact Git-root-relative path with forward slashes and SHA-256 of the reviewed file bytes. Never exclude material work. Only a matching untracked or unstaged modified file can be excluded. Editing or staging it reopens coverage. The exclusion itself changes the definition fingerprint.

Omissions, conflicts or Git inventory warnings set `coverage.status` to `incomplete`, raise verification to expanded and return exit 1 even when the individual checks passed. A full audit sets `complete` to false. A failed Git query or malformed definition exits 2. Without Git, `not-git` leaves existing checks in place and requires manual inventory. Snapshots, prerequisite queries, execution and recovery stay scoped. They do not certify overall coverage.

The inventory excludes human translations, ignored untracked files and changes inside submodules. Check each relevant submodule separately. Clean filters and optional index writes are disabled. Filter-managed files may need manual reconciliation. Coverage does not prove that a test is adequate or identify who edited a file.

## After checking

Run the real checks and inspect the results. Save concise UTF-8 proof from each observation. Keep paths relative to the requirements file, inside its directory tree. At the time of verification, fingerprint the checked revision, including its proof. Store the returned values in the corresponding rows in `results.json`.

```text
python tools/check_evidence.py requirements.json --snapshot
```

```json
{
  "R1.amount": {"status": "PASS", "observed": "$12.00", "snapshot": "<returned R1.amount value>"},
  "R1.retry": {"status": "BLOCKED", "reason": "The replay service is unavailable"}
}
```

If proof is unavailable for some checks, use `--snapshot R1.amount` for the completed check alone. The example must stay open until the retry is verified. Run the audit from the checkout or use the script's actual path in the extracted strategy.

```text
python tools/check_evidence.py requirements.json --results results.json
```

- **PASS** defaults to exact equality between the expected text, the observed text and the whole proof with outer whitespace stripped. Use a dedicated output for each exact check.
- For qualitative judgment set `"mode": "review"` in the definition before work. Quote a complete proof line or the whole proof as `observed` and explain in `reason` why the evidence satisfies the criterion. A reviewer must assess that argument.
- **FAIL** and **BLOCKED** require a reason and prevent completion. Include the actual mismatch or unavailable prerequisite and the next check.
- **N/A** requires an explicit `when` condition in the definition, a reason, a matching snapshot and an observed line showing why the condition does not hold. Review applicability manually.

Exit 0 means all declared rows passed the structural and content checks. Exit 1 reports open rows by ID. Exit 2 indicates invalid input or a failed snapshot. Fix the cause and rerun affected checks before updating their fingerprints. A change only to `app.py` invalidates the amount check in this example. Changing the shared contract invalidates both.

The helper reads local files and never runs the check descriptions. Fingerprints detect changes after capture. They cannot establish whether a test ran, whether dependencies or requirements were omitted, whether someone replaced the baseline, or whether a judgment is sound. Inspect original evidence and compare against the approved scope before reporting completion.

## Record a current run

Use this for trusted checks with exact UTF-8 stdout. The checker can query local Git metadata and blobs. It never runs the declared project commands. The separate runner requires explicit arguments and supports self-contained Python scripts and [compiled Windows executables](#verify-a-compiled-windows-executable). A temporary copy is not a security sandbox. Do not run untrusted code or include secrets. For other runtimes, inspect the actual build and execution trace directly.

For example, save the following object as `run-spec.json` next to the current `app.py` and `replay.py`. The script must exercise that app and print only the amount. Include every local runtime input and test in `targets`. Use `run` instead of a saved `proof` path.

    {"amount":{"source":"Refund contract","check":"Display cents as dollars","expected":"$12.00","targets":["app.py","replay.py"],"run":["replay.py","1200"]}}

```text
python tools/run_evidence.py run-spec.json amount --out first.json -- replay.py 1200
python tools/check_evidence.py run-spec.json --results first.json --trusted SHA256
```

Replace SHA256 with the digest printed by the runner, retained separately in the original tool trace or trusted CI output. Never derive this trust value from the submitted file. Use the latest attempt, including failures. Require a fresh run if that trace is missing. The output path must be new. Treat records as sensitive because they include arguments and console output.

For another check, pass the preceding record and digest to the runner before `--`, with a new output path. It checks prerequisites first. Use the **new** digest with the combined record for subsequent runs, `--before` and final audit. Repeating a prerequisite invalidates dependent runs. A declared control still requires both actual observations in stdout. Add `--require-control` to the audit when needed.

Use direct files without symlinks or cached bytecode. Runner exit 0 means the selected check passed. Exit 1 records a failed check. Exit 2 indicates a setup, timeout or integrity error. Treat it as unverified. None of these exits replaces the final audit.

The runner checks the explicit arguments against the declaration, stages the declared files in a clean directory, runs the staged script and compares inputs before and after. The record binds the check, workspace, definition, prerequisite versions, file hashes, interpreter, arguments, run ID, time, exit and output. Normal snapshots cannot create run evidence. Trusted audits require execution evidence for every PASS. Legacy file checks without `run` remain available separately.

A matching digest protects the captured record against subsequent edits only if its source is trusted. Inspect what the script loads. External dependencies, absolute paths, services, cached answers, an untrusted runner or a check that invents output remain outside this guarantee. Record material environmental changes in `revision` and rerun.

## Test whether the tests detect defects

Use mutation testing for reviewed, repeatable local checks when reaching a changed line may still leave an incorrect result undetected. A test can call the right function with every boundary value and still print a constant answer. First establish the expected behavior independently. Keep the test entry and assertions outside the selected production files.

Add `mutations` to an exact run in Git. For example, change only `if n < 8:` to `if n < 10:` in price.py. Have price(n) return 1 below the threshold and 0 otherwise. In test.py print the three results for 9, 10 and 11 without separators.

```json
{"prices":{"source":"Price rule","check":"Compare prices","expected":"100",
 "targets":["price.py","test.py"],"run":["test.py"],"mutations":["price.py"]}}
```

    python tools/check_evidence.py prices.json --plan --require-mutations
    python tools/run_evidence.py prices.json prices --out ../prices-run.json --mutate price.py -- test.py
    python tools/check_evidence.py prices.json --results ../prices-run.json --trusted SHA256 --require-mutations --require-execution-coverage

Inspect the plan before capture. Supply the matching ordered list after `--mutate`. Substitute the separately retained runner digest for SHA256. A declared plan is enforced during audit and prerequisite checks even without `--require-mutations`. That flag also rejects executable checks in scope that lack a plan. Checks without a declaration run once as usual.

For MSVC C++, Framework C# and SDK C#, keep the normal explicit build and module arguments and add `--mutate price.cpp` or `--mutate Price.cs` before `--`. Select production translation units in the build or module recipes. Keep the caller separate. Use fresh products. Reuse of a previous build, task workflows and declared child processes are excluded. Each replay runs code with the user's privileges. Temporary copies do not isolate network, absolute paths or external state. Use only self-contained tests safe to repeat.

The runner first verifies the ordinary test, then runs unmodified controls before and after testing one edit per fresh copy. The controls and mutants use the same caller, arguments, compiler or interpreter and expected output, without the line or boundary probes. A probe disagreement cannot kill a mutant. Review the full audit's `mutation_testing` field even when the ordinary test passes.

- **killed** means a nonempty output mismatched the expectation twice with the same observed output, or a Python assertion in the unchanged entry script failed reproducibly.
- **survived** means the mutant still passed. Add a distinguishing assertion or investigate equivalent behavior. Complementary passing checks may kill the same mutation on identical file versions.
- **inconclusive** includes build errors, timeouts, crashes, invalid evidence and inconsistent repeats. Fix the setup or review the mutation. Survivors and unresolved trials block completion and dependent work.
- The score is the percentage killed among killed and surviving mutations. It is null without a measured trial. Always inspect the inconclusive count.

The planner uses changed lines relative to HEAD or a pinned base_commit. It selects comparisons, logical operators, returns, simple standalone calls and exception changes. Python uses syntax and token positions. Compiled selection uses a limited lexical scanner. Inspect generated sites for equivalent changes, macros, templates, test code and unsupported syntax. Split work above 32 mutations per check. An empty selection cannot pass. The result measures the selected mutations only.

## Strengthen tests for surviving mutations

Use this option for reviewed, repeatable, side-effect-free functions. For a single integer input and integer result, use ranges. For other signatures use [typed cases](#use-several-arguments-or-different-data-types). Add this field to the price check above, using the actual requirement and callable. Each inclusive triple gives the lowest input, highest input and expected return value.

```json
"strengthen": {
  "source": "Price schedule section 2",
  "caller": "test.py",
  "function": "price.price",
  "ranges": [[0, 9, 1], [10, 20, 0]]
}
```

    python tools/check_evidence.py prices.json --plan --require-mutations
    python tools/run_evidence.py prices.json prices --out ../checked.json --mutate price.py --strengthen ../regression.py -- test.py
    python tools/check_evidence.py prices.json --results ../checked.json --trusted SHA256 --require-mutations --require-execution-coverage

Pair the declaration with an unused output path of the same extension, preferably outside the change inventory. Keep the runner digest separately. The source label identifies the reviewed rule. The tool cannot establish its authority. Never derive the expectations from the implementation. Use one to eight sorted, disjoint ranges of signed 32-bit integers. Gaps stay unspecified.

- Python uses a sibling production module and a separate .py entry script. Use module.function.
- Windows MSVC uses a separate .cpp caller and a global function. Framework or SDK C# uses a separate .cs caller and a static Class.Method. Include both files in the normal build. Modules, child processes and task workflows are excluded.
- After the ordinary mutation pass, only survivors receive extra trials. For each range the generator samples endpoints, adjacent values, midpoint, zero and recognized integer thresholds on surviving lines with their neighbors, where covered by the rule. It substitutes a new caller in fresh copies. The function must produce no extra stdout and must be safe across repeated calls.
- Both unmodified controls must pass. A generated test kills a survivor only when both repetitions on that edit identify the same failing inputs. The test prints M: followed by one bit per case in order and exits 1 on any zero. Unexpected output, timeouts, crashes or inconsistent controls keep the affected result inconclusive. The original caller runs again after replay. Original execution coverage remains a separate gate.
- Read original, reason and witnesses under mutation_testing.mutants[].checks. For example, changing < to <= above should fail at 10. Inspect execution.mutation_testing.repair for ordered cases, controls, repeated outcomes and the generated source digest. Audit reconstructs the tested caller from the pinned definition. It does not track later edits to the exported file.
- Only confirmed detections produce a file. Review the exported test and its digest before integrating it alongside the production module or compiling it in place of the old entry point. Existing tests remain intact. Investigate remaining survivors and incomplete rules before rerunning. No generated file is needed if the original caller already killed every mutation.

### Use several arguments or different data types

For a function such as `price.price(n, member, fee, tag)`, replace the range rule with the following field. Use the same CLI commands with the matching test and production sources. This example expects eligibility only below 10 for a VIP member paying 1.5.

```json
"strengthen": {
  "source": "Member prices",
  "caller": "test.py",
  "function": "price.price",
  "parameters": ["int", "bool", "double", "string"],
  "returns": "bool",
  "cases": [
    [[9, true, 1.5, "VIP"], true],
    [[10, true, 1.5, "VIP"], false],
    [[10, true, 1.5, "guest"], false]
  ]
}
```

Supply 1–8 positional parameters and 1–64 distinct input rows of the form `[arguments, expected]`. The generator uses every reviewed row in order for the survivors. It never infers missing combinations. A guest at 10 cannot establish the VIP outcome at 10. The witness for changing < to <= is the entire ordered argument list `[10, true, 1.5, "VIP"]`. Legacy range witnesses remain single integers.

| Rule type | JSON values | Python | MSVC C++ | C# |
| --- | --- | --- | --- | --- |
| int | signed 32-bit integer | int | int | int |
| bool | true or false | bool | bool | bool |
| double | finite number with decimal point or exponent | float | double | double |
| string | Unicode text up to 1024 code points | str | UTF-8 std::string | string |
| T[] | up to 64 values of one scalar type | list | std::vector<T> | T[] |

Use these types for both parameters and return values. Pass C++ arguments by value. For example, a string array uses `"string[]"` and a JSON value such as `["VIP", "guest"]`. Empty arrays are valid. Use exact numeric equality with no tolerance and compare array elements in order. Supply 1.0 for a double, 1 for an integer and true for a boolean. Reject null, nested arrays, repeated input rows and cases exceeding 64 KiB as ASCII JSON. Keep sensitive inputs out of the rule, exported source and evidence. Rerun capture when the rule or generator changes.

### Generate missing combinations from requirements

Use a reviewed decision table when a requirement defines the result across many combinations. Translate the requirement into explicit domains, conditions, exceptions and expected values. Check the translation against the source. Never fill a missing answer with the observed output. The tool reads structured JSON, so any ambiguity in the original prose needs resolution first.

For the member example above, use this field. The three existing rows omit a VIP at 10. The first argument ranges from 0 to 20. A VIP must be a member.

```json
"strengthen": {
  "source": "Member prices",
  "caller": "test.py",
  "function": "price.price",
  "parameters": ["int", "bool", "double", "string"],
  "returns": "bool",
  "cases": [
    [[9, true, 1.5, "VIP"], true],
    [[10, true, 1.5, "guest"], false],
    [[11, true, 1.5, "VIP"], false]
  ],
  "decision": {
    "domains": [{"min": 0, "max": 20}, [false, true], [1.5], ["guest", "VIP"]],
    "exclude": [[[1, "==", false], [3, "==", "VIP"]]],
    "rules": [
      {"when": [[0, "<", 10], [1, "==", true], [2, "==", 1.5], [3, "==", "VIP"]], "expected": true}
    ],
    "otherwise": false
  }
}
```

    python tools/requirement_cases.py prices.json prices

This read-only preview needs only the named check's strengthen field. It runs no project code and needs no Git changes. Inspect axes, existing, excluded, rule_hits and missing. Missing means absent from the declared cases. The preview cannot infer which calls in a test actually checked their answers. Omitting cases starts with zero known examples. The same preview appears under mutation_testing.case_generation in the regular --plan output.

- Give one domain per argument. A list enumerates exact choices, including whole arrays. Numeric min and max are inclusive. Sample endpoints, literal thresholds from rules and exclusions and the nearest value on either side within bounds. Integers use one step and doubles use adjacent representable values. Keep existing input values within the interval.
- A comparison uses a zero-based index, operator and literal. Use == or != for all types and <, <=, > or >= for numbers. Compare two arguments of the same type with a reference such as `[0, "<=", {"arg": 1}]`. Numeric references also sample the other argument's fixed boundaries or choices. Values outside the sampled grid remain unverified.
- All comparisons in a group must hold. Any matching exclude group removes an impossible combination. For an invalid input that should produce a particular result, keep it in scope and define a rule. Matching rules must agree. Only an explicit otherwise supplies a fallback. Planning rejects missing or contradictory answers, unreachable rules and excluded or inconsistent examples.
- Use 1–32 rules, up to 32 exclusions and 1–16 comparisons per group. Split the table above 4096 candidate combinations or 64 allowed cases. No partial grid is accepted. In the example, 7 × 2 × 1 × 2 gives 28 candidates. Seven are excluded, three were supplied and 18 are generated, including the missing VIP case.
- Use the same --mutate and --strengthen commands as above for trusted replay. With a decision table, both original controls run the full allowed grid even if the original caller already killed all mutants. A failed control blocks completion. Only surviving edits receive extra mutation attempts. The full audit summarizes generation and controls. Inspect execution.mutation_testing.repair.cases for the exact rows. As before, only confirmed new detections export a separate test.

### Learn from prior checks

Use this optional mode with the [local scheduler](#schedule-checks-by-risk-and-cost). A fresh history can start from any reviewed execution. Keep the printed learning_sha256 independently. For example, after planning and reviewing a local suite, replace PLAN with its ID.

    python tools/selective_recheck.py review.json --execute PLAN --out pass1.json --learning-out history1.json
    python tools/selective_recheck.py review.json --learning history1.json --learning-sha256 PIN
    python tools/selective_recheck.py review.json --learning history1.json --learning-sha256 PIN --execute NEXT_PLAN --out pass2.json --learning-out history2.json

Keep all other planning options identical for execution. Each output needs a fresh path. A stable failed execution exits 1 and can still publish history. A pass file and sha256 are available only on success. Never use learning files as pass evidence. Continue a single lineage by carrying forward the latest history and its own pin even after a failure. Add --baseline and --trusted separately for selective reuse. A stale plan or changed inputs stop publication. Replan without learning to reset or compare. The general read-only audit keeps its own policy.

- Inspect schedule.tasks for base_weight, adjusted weight, recoveries, revisions, pending, cost_samples and predicted ms. A passing original check provides a timing even when an independent check fails. The median of the last five successful timings takes precedence over baseline and default estimates. An explicit estimate_ms still wins. A reused check or blocked descendant adds no observation. With --learning-out, cost_mae_ms gives the mean absolute prediction error across successful fresh checks, or null if none passed.
- The runner marks an original output mismatch or test assertion as a candidate. A successful run of the same test on changed staged code resolves it as an observed recovery. Only the latest pending revision is retained per check. A retry passing on identical code clears the candidate. Mutant kills, missing coverage, timeouts and runtime errors cannot create recoveries. A recovery describes observed behavior. Review the underlying defect separately before attributing cause.
- History is local to the current execution context. An incompatible context, invalid history or mismatched digest stops planning. A changed test script, declared test file, expected value, requirement contract, file list or linked prerequisite contract starts a fresh series for affected checks. Keep tests separate from implementation. For standalone compiled checks identify test sources in review_targets.tests, otherwise all build sources are treated as fixed when no consumer is known.
- For --strategy history, each check retains at most 20 distinct revisions in observation order. Give them weights 1 through n, newest highest. Multiply the policy weight by 1 + 2 × (sum of recovery weights) / (sum of all weights + 2n). With no samples keep the original weight. This bounds the increase below threefold and leaves mandatory controls, coverage, budget and gating rules intact. Compare first_failure_ms on recurring and unfamiliar faults. Reordering can delay a new failure.

### Assess changed behavior and downstream impact

For Git targets, `python tools/check_evidence.py review.json --plan` reports semantic changes against HEAD or the pinned base_commit. Detected decision, boundary and exception changes raise the review level even under a spelling label. Other structural signals inform priority without independently escalating review. Inspect plan entries for semantic and impact alongside existing signals, coverage and gaps. Resolve gaps first. A read-only plan cannot establish correctness.

For local replay, use --strategy auto with a [pinned successful baseline](#selectively-recheck-verified-dependencies) or [learning history](#learn-from-prior-checks). A comparable baseline takes precedence over the latest compatible original observation. Without a reference the current risk policy still applies. A tool revision requires new learning. Compare --strategy explore with the same pins to isolate the previous input and deferral heuristic.

- Inspect schedule.tasks[ID].semantic. Python AST fingerprints distinguish a changed comparison on the same operand, added or removed comparisons, conditions, exception handling, interfaces, calls, calculations and results. Layout means the parsed structure matched. Other edits can be unresolved. Token signals for C++, C#, JavaScript, TypeScript and SQL are approximate and file-wide. Neither matching syntax nor a refactor proves equal behavior. Existing test selection, execution requirements, access checks, controls and dependency gates remain in force.
- The plan counts unique downstream checks through declared and discovered paths and marks links to reviewed requirement policies. These indicate potential impact. They cannot identify all business-critical behavior. Declare known risks explicitly. Historical similarity requires a recovered original failure at a matching Python file, scope and change category. Comparison matches additionally require the same left operand. The history keeps structural hashes, up to 128 site identifiers per candidate and the existing bounded observation window. No raw source text is required for future comparison. Overlap alone cannot diagnose a cause.
- In automatic mode the strongest structural signal replaces generic input credit for comparable changes. Relative to base weight, a changed comparison adds 95%, an added comparison 70% and a removed one 85%. Up to three distinct downstream checks add 10% each and a linked requirement adds 15% for non-layout changes. A matching recovery adds 40%. Retain the bounded recovery contribution and at most 25% wait credit. The total cap remains 2.75 times base. Review these assumptions with simultaneous edits and reverse which module fails before inferring a benefit.

### Explore new risks

With [pinned learning](#learn-from-prior-checks), the local runner uses --strategy auto by default. It adds [structural change analysis](#assess-changed-behavior-and-downstream-impact) to the exploration policy below. It balances observed recoveries against new inputs and repeated deferral. Use --strategy history with the same pin for the previous recovery-only ranking or omit learning for the static policy. The strategy and pin are bound to the reviewed plan. Carry forward the learning output even after a failed run. Start a new history when the runner version changes.

Read `schedule.tasks[ID].exploration` for the input signal, consecutive deferrals and separate contributions to the weight. The following defaults are policy choices. They only order selected checks.

- The recovery bonus uses the history-only increase times n/(n+3) for n distinct observed revisions, capped at 50% of the base weight.
- A missing compatible record (cold), different staged inputs including prerequisite paths (changed), or a previously unobserved revision (unseen) earns an input bonus of 75% + 25%/(1+n) of the base. An unchanged pending failure gets no novelty bonus. An observed input needs no new credit.
- A check earns at most one deferral per execution if it was ready with its resources free when other checks filled the worker slots. A check started at its first opportunity resets its counter. Blocked and reused checks supply no sample. After three consecutive deferrals the longest-deferred selected check per base risk tier receives up to 75% extra, breaking ties by descending ID. Total weight cannot exceed 2.75 times base. Priority still depends on cost and prerequisites. There is no fixed bound on wait time.
- Inspect first_failure_ms on individual and simultaneous changes. An unrelated edit can bring a healthy check forward. Compare the same complete workload and verify failed, waiting, trials and mutations before interpreting timing. No predicted risk can authorize reuse or remove a control.

### Schedule checks by risk and cost

Use `python tools/check_evidence.py review.json --plan` for a read-only serial recommendation. Inspect schedule.priority and the existing actions. Correct gaps and incomplete change coverage before scheduling. Resolve held recovery steps separately. Reused and inapplicable checks stay out of the queue. Set a positive integer estimate_ms on a check for an end-to-end estimate up to one day. Advisory defaults of 5 ms for snapshots, 80 ms for runs and 300 ms for builds are rough starting points. Supply measured costs for expensive workflows. Planning never satisfies a check.

The [selective runner](#selectively-recheck-verified-dependencies) schedules and executes eligible local checks automatically after review. For example, review these options and repeat them with the returned plan ID.

    python tools/selective_recheck.py review.json --jobs 2 --budget-ms 1500
    python tools/selective_recheck.py review.json --jobs 2 --budget-ms 1500 --execute PLAN --out first.json

- The planner uses scope, risks, request, source, check, paths, commands and recognized operations in staged code. It also compares access guards with pinned evidence. Review unrecognized operations and declare missing risks. Source risks propagate to the first executable consumers. High-risk consumers and required controls run fresh even on a cache hit. Their dependents follow. A missing distinguishing control stops planning. Provide a control with case and a distinct expected value and return exact JSON such as `{"primary":"allow","control":"deny"}` from the test. For consumers undergoing dependency mutations, use risk_check naming a directly declared controlled prerequisite. Review that the test actually exercises both cases.
- A declared estimate overrides the median of up to five pinned successful durations for compatible commands, context and edge count. Otherwise the runner budgets 80 ms per Python trial or 300 ms per build trial, allowing four trials per dependency and any extra consumer run. Inspect tasks, source, reasons, work_ms (serial total), timeline and estimate_ms (elapsed). The soft budget minimizes predicted overrun first. It never removes checks. Compare over_budget_ms with actual execution_ms, timings_ms and first_failure_ms. Execution timing excludes the initial scan and publication.
- The weights express priority. They do not estimate failure probabilities. High risk uses 12, expanded checks 3 and other checks 1. With --jobs 1 and up to 12 selected checks, the planner minimizes the sum of weight times predicted completion over valid serial orders. Otherwise it compares risk per time, critical path, risk first, shortest first and declared priority using weighted completion plus elapsed time times total weight. This is a heuristic. Use --strategy declared --jobs 1 for comparison.
- --jobs accepts 1 through 8 and defaults to 2. Only independent ready checks may overlap. List shared exclusive resources by identical name, for example `"resources":["fixture-db"]`. Builds share the compiler resource automatically. Use one worker when isolation is uncertain. A worker finishes before dependents start, independent checks continue after failure and all workers finish before the input recheck. Actual starts can differ from forecasts. Changed plans require fresh review.

### Selectively recheck verified dependencies

Use tools/selective_recheck.py for deterministic, trusted local checks with no external effects. It reviews all requirements and scans for new references on every invocation. It supports the source-only definitions and standalone exact tests in the [confirmation example](#confirm-a-dependency-with-live-execution), with optional declared dependencies. Use direct relative paths with forward slashes. Every executable check needs run and expected. List any extra input files in targets. Review-only tests, conditional checks, mutation plans, specialized coverage, task processing and external evidence require their original workflows. A selective report covers this local suite only.

Start with a plan. Inspect its commands, files, proposed confirmations, removals and reasons. No project code runs during planning. A plan ID authorizes nothing by itself. After reviewing the scope and execution permission, repeat the same options with --execute and a new output path. Keep the SHA-256 returned on success separately from the evidence. For example, in PowerShell with the confirmation example beside review.json, run these commands in separate steps. Replace the uppercase values with the prior outputs.

    python tools/selective_recheck.py review.json
    python tools/selective_recheck.py review.json --execute PLAN --out first.json
    python tools/selective_recheck.py review.json --baseline first.json --trusted SHA256
    python tools/selective_recheck.py review.json --baseline first.json --trusted SHA256 --execute NEXT_PLAN --out second.json

- A cold run confirms supported dependency candidates with live mutations. The runner checks originals and only counts a restored control as the consumer test when its staged inputs match exactly. Otherwise the full consumer runs separately. Temporary directories protect source files from mutation edits. They are not security sandboxes.
- Reuse requires a successful selective result, an independently retained digest, matching checks, input bytes, declared and verified paths, and compatible runtime and tooling. The report labels reuse separately and preserves original trials. A changed check invalidates descendants along previous and current paths. Run prerequisites first. Failures block their descendants, leave independent results visible and prevent publication. Confirmed edges are only saved after successful verification.
- Supply --context with a stable revision of external fixtures, packages and configuration that the file scan cannot see. For direct Windows builds also supply --compiler with the absolute cl.exe or csc.exe path, repeating the option for both if needed. A context identifying the SDK and libraries is required for builds. The environment fingerprint ignores CODEX_TOOL_CALL_ID. Never rely on reuse for tests depending on this ID, time, networks or untracked state.
- --full forces a fresh run. A missing pin, an old source-only baseline, changed environment, unowned scanned file or revised dismissal policy expands to the full suite. A wrong pin, stale plan, unsupported check, unresolved discovery or inconsistent source stops the run. Resolve the cause before proceeding. Inspect retired_links and removed checks against the governing policy.
- Exit 0 for planning indicates a plan only. For execution require passed true, a new evidence file and its digest. Exit 1 indicates failed verification. Exit 2 indicates an invalid request or unmet condition. Compare executed, reused, trials, mutations, builds and elapsed_ms against --full on the same revision. The builds field counts completed image checks. Measure process wall time separately when including startup.

### Confirm a dependency with live execution

Start with --discover alone. This never runs project code. For a pending dependency, inspect its provider, consumer, whole file path, source and test command. Use only authorized, trusted, repeatable checks with no external effects. Temporary copies isolate edits but cannot contain a program's side effects. Confirm only the exact ID you reviewed. The ID covers the definitions, reviewed sources and cited files. A changed ID needs fresh review.

For a minimal example use these two files. In limits.py put

```python
def allowed(count):
    return count < 10
```

In checks.py put

```python
from limits import allowed
assert allowed(9)
assert not allowed(10)
print("ok")
```

Use policy.txt from the cross-document example below and save this review.json beside it.

```json
{
  "limit": {
    "requirement_text": {"path": "policy.txt", "arguments": ["수량"]},
    "strengthen": {"parameters": ["int"], "returns": "bool"},
    "targets": ["limits.py"]
  },
  "checkout": {"run": ["checks.py"], "expected": "ok"}
}
```

    python tools/requirement_impact.py review.json --discover
    python tools/requirement_impact.py review.json --discover --confirm CANDIDATE_ID --save checked.json

Replace CANDIDATE_ID with the full dependency ID from the first report. The second command runs the consumer. Repeat --confirm for up to eight reviewed edges. Inputs are limited to the cited path. Use a standalone, unconditional test with exact nonempty stdout. Do not supply a build for Python. Use --compiler with the absolute cl.exe or csc.exe path for a direct quoted header or C# type dependency on Windows. Declare the consumer's targets, build and run. For example use build ["cl.exe", "caller.cpp"] for a header included in caller.cpp, or ["csc.exe", "Limit.cs", "Caller.cs"] for two managed sources, with run ["check.exe"]. Each build and observed process image is checked. Compiled evidence establishes a source effect in this isolated program. It cannot locate a particular runtime call within it.

- Start from a matching original. Try single comparison, logical or return edits in the provider, up to the mutation planner's 32-site limit. Require repeated identical output mismatches or a repeated Python caller assertion, then a matching restored control. Each trial has a ten-second process timeout. Python must reach that line through the cited file chain without mixed paths. A crash, missed path, unstable control or undetected change cannot confirm the link.
- Inspect discovery.confirmations for the chain, hashes, tested sites, trial outcomes and receipt. Confirmed edges enter dependencies and impact analysis for this invocation. Only matching intermediate file hints are cleared. Other candidates and unresolved scope still prevent saving a baseline. The source manifest remains unchanged.
- A saved baseline retains the reviewed graph and successful trials. Use --baseline checked.json with fresh --discover --confirm IDs to recheck. Old observations are historical, never credentials for a new run. The checksum detects accidental changes, not malicious forgery. Promote enduring links to the project manifest after reviewing intent. The test demonstrates one observed dependency, without proving business intent or replacing the normal execution audit.

### Discover undeclared requirements and dependencies

Run discovery before accepting the review scope, after changes and before saving a new baseline. Use a bounded project directory with the manifest at its root. Keep other projects outside this directory. In the access example below, place a copy of policy.txt named amendment.txt beside it, changing only 10 to 11 in the copy.

    python tools/requirement_impact.py access.json --discover

The check should report a possible disagreement at 10. The example design and test names are placeholders. Provide the actual files when testing inventory coverage. Run with --baseline accepted.json to see the change report alongside the discovery report. The ordinary impact lists describe declared dependencies only. Also inspect discovery.review_checks and any unassigned material before concluding that work is unaffected.

- Inspect candidates by ID, path, line, rule, witness or chain of references. A requirement can agree, disagree or match only part of a supported document. Verify the argument mapping and scope. An unassigned rule or obligation needs source review. An implementation hint matches a Python parameter, comparison operator and typed literal. Verify the containing function and its callers.
- Trace an input or consumer to its owner. For a dependency proposal, check reads from depends_on through the cited files. A cycle flag considers pending proposals together with declared edges. Resolve the direction before adding an edge. A static reference cannot establish runtime use. Confirmed links belong in requirement_text.references, targets, review_targets or depends_on. Correct discrepancies at their source. Recheck the resulting graph and run the relevant tests.
- For a false positive, record a nonempty explanation under its full candidate ID in a separate JSON object. Pass the file with --dismissals decisions.json. Inspect dismissed entries and remove obsolete decisions. Changing the declaration, reviewed policy or cited file invalidates a decision. The tool cannot authenticate its rationale. Dismissal does not clear source errors, inventory gaps or actual conflicts between registered documents.
- Exit 1 and ready false hold the discovery review for candidates, stale dismissals, reported gaps or blocked checks. No baseline is saved in that state. Exit 2 indicates invalid input. Exit 0 is limited to the checks performed. Discovery alone never edits declarations or runs scanned files. See [live confirmation](#confirm-a-dependency-with-live-execution) for explicit execution.

Scope includes UTF-8 .md and .txt rules and selected Korean and English obligation phrases, relative Markdown links, Python imports rooted at the manifest or package relative imports, quoted C/C++ includes and simple unique C# type names. It skips hidden entries, human translations, knowledge and record stores, and common dependency and build directories. It reports links it cannot safely traverse, decoding and Python syntax errors and bounded scan failures. Limits include 1,000 files, 256 KiB per file, a 16 MiB inventory budget, 512 policy comparisons and 512 candidates. Split excessive inventories while checking references across the split separately. Dynamic calls, aliases outside supported import forms, unresolved external references, generated files and implicit business relationships need separate review. A clean scan cannot prove absence of a hidden dependency.

### Compare requirement documents and trace changes

Link complete specifications of the same decision under one check ID. Each document must stand on its own using the [supported sentences](#verify-a-decision-table-against-natural-language). Match argument positions, types, units and meaning before comparison. The first document supplies the table for implementation. Each of up to seven references has its own path, names and optional local resolution. Documents can use different languages. No file wins a conflict by being first or newer.

For example, place these files beside access.json. In policy.txt use

```text
수량은 0부터 20까지다.
수량이 10 미만이면 허용한다.
그 외에는 거부한다.
```

In design.txt use

```text
Count ranges from 0 to 20.
If Count is at least 10, return false.
Otherwise, return true.
```

In access.json use

```json
{
  "access": {
    "requirement_text": {
      "path": "policy.txt", "arguments": ["수량"],
      "references": [{"path": "design.txt", "arguments": ["Count"]}]
    },
    "strengthen": {"parameters": ["int"], "returns": "bool"}
  },
  "design": {"depends_on": ["access"], "review_targets": {"designs": ["access-flow.md"]}},
  "regression": {"depends_on": ["design"], "review_targets": {"tests": ["test_access.py"]}}
}
```

    python tools/requirement_impact.py access.json --save accepted.json
    python tools/requirement_impact.py access.json --baseline accepted.json

Run the first command on the reviewed revision before editing. Keep the new file in trusted storage outside the change set. It contains decisions and paths. The checksum detects accidental damage. It does not authenticate an author. Run the second command after each change. Without either option the tool checks current agreement only. It does not execute project code.

- Each valid document is compared to a common valid document using their combined boundaries and ordering relations. Check both input spaces including exclusions, exceptions and defaults. Stop above 65,536 distinct representative inputs per comparison. One witness per disagreeing clause pair identifies both sources and outcomes. For example, changing only "at least 10" to "at least 11" causes a conflict at 10. Resolve against governing policy, record the basis in the authoritative revision and review both documents again. A single-document resolution cannot waive disagreement.
- Exit 1 holds a faulty check and its dependents. Other checks can still be inspected. Exit 2 signals an invalid graph, baseline or invocation. Exit 0 establishes agreement within the declared scope. It does not complete a recheck. Changing both thresholds to 11 restores agreement but still changes the result at 10.
- Inspect impact.direct for added, changed or removed checks and documents, including edits with unchanged decisions. Inspect impact.affected for dependency paths and artifact names in each revision. Review removed obligations too. Follow impact.recheck in prerequisite order, compare the table and rerun affected tests. An unknown policy difference requires review. Do not replace the accepted baseline until review is complete.
- Declare consumers with depends_on. Optional review_targets lists design and test identifiers. Existing targets, run and proof fields are also reported. These are planning links. They do not attest to execution or discover undeclared dependencies. For actual evidence, bind the same requirement_text to the executable check. Planning, capture and audit check document agreement and bind every source digest.
- Inventory other specifications, partial amendments, units and implicit assumptions separately. The tool cannot infer which unrelated files express the same policy. Use the original documents to review unsupported prose and confirm the scope manually.

### Check requirements before implementation

Use this check before creating a decision table, Git change or executable. In a JSON file keyed by check ID, give each entry a `requirement_text` with a relative UTF-8 path and positional argument names, and a `strengthen` with parameters and returns. Use the [supported sentences](#verify-a-decision-table-against-natural-language). No test, compiler or project code runs in this step.

For example, put the following three sentences on separate lines in quantity.txt.

```text
Quantity ranges from 0 to 20.
If Quantity is at most 10, return true.
If Quantity is at least 10, return false.
```

Save the following as review.json beside that text.

```json
{"quantity":{
  "requirement_text":{"path":"quantity.txt","arguments":["Quantity"]},
  "strengthen":{"parameters":["int"],"returns":"bool"}
}}
```

    python tools/requirement_readiness.py review.json quantity

Both rules apply at 10. Inspect the issue ID, question, locations, inputs and outcomes. Exit 1 blocks the affected check and its dependents. Exit 2 signals an invalid declaration, inaccessible source or stale resolution. Inspect prerequisites with depends_on. Select one or more IDs or omit them to review the full file.

- Resolve contradictions at the same priority. Exclusions define impossible inputs. Exceptions take precedence over ordinary rules. An allowed input with no answer is incomplete. Check missing domains, unreachable clauses, imprecise language and unsupported wording separately. Findings marked provisional use only the readable portion of the source.
- Confirm the intended result from an authoritative source or ask the responsible person, for example whether quantity 10 qualifies. Record the basis. If the original must remain unchanged, put a resolution object under requirement_text. Copy the current review_id and the issue id from the original diagnosis. For example, if the policy establishes a strict upper limit, use the following shape.

```json
{"review_id":"<review_id>","changes":[
  {"issue":"<id>","replace":[2,1],"basis":"Example policy section 2 excludes quantity 10",
   "text":"If Quantity is less than 10, return true."}
]}
```

- Replace only a cited sentence, using its one-based line and column. Omit replace to append a missing requirement for an incomplete issue. Use one change per location. The tool requires a basis but cannot authenticate it. Keep each change tied to the original review. To inspect the original again use --original. Keep earlier decisions when adding further edits. If a new issue needs a different revision, update the authoritative specification and review that revision.
- Rerun without --original. It applies changes in memory and repeats the full check. Only exit 0 and ready true clear the source check for the selected scope. Inspect the effective decision and source references. A different source digest, argument mapping or type signature invalidates old resolutions. Use the same binding for table comparison and capture. Evidence binds the source, effective text, resolution, tool and reviewed check. Changing the basis also requires a fresh run.
- For supported scalar comparisons the checker uses every listed choice and numeric boundary. Between boundaries it keeps enough distinct ordered representatives for all linked arguments, including ties. It stops above 65,536 representative combinations. Split large requirements without losing cross-argument constraints. The later 64-case execution limit is separate. Readiness establishes consistency within the declared inputs. It cannot find an omitted real-world policy, verify the owner's intent or replace execution checks.

### Verify a decision table against natural language

Read the original requirement before drafting the table. Keep a dedicated UTF-8 .txt or .md file beside the check. Preserve the wording, including negative conditions, exceptions and defaults. For a supported passage, add the following field to the check alongside `strengthen`. Bind the names to the real positional parameters in order. Keep the typed signature in `strengthen`. A source label alone does not enable this comparison.

```json
"requirement_text": {"path": "member-policy.txt", "arguments": ["Quantity", "Member", "Fee", "Tier"]}
```

For example, use this text with the member check above.

```text
Quantity ranges from 0 to 20.
Member is true or false.
Fee is 1.5.
Tier is "guest" or "VIP".
Exclude when Member is false and Tier is "VIP".
If Quantity is less than 10 and Member is true and Fee is 1.5 and Tier is "VIP", return true.
Except when Quantity is 5, return false.
Otherwise, return false.
```

    python tools/requirement_text.py prices.json prices --extract
    python tools/requirement_text.py prices.json prices
    python tools/requirement_cases.py prices.json prices
    python tools/check_evidence.py prices.json --plan --require-source

1. The first command drafts a decision from the text and typed argument mapping. It ignores any candidate table or examples and writes nothing. Inspect each source sentence, line and column. Resolve ambiguity with the requirement owner before using a draft. Preserve the original and record any authorized clarification.
2. Compare the reviewed table with the original using the second command. In this example the earlier table lacks `"exceptions": [{"when": [[0, "==", 5]], "expected": false}]`. A VIP member at 5 distinguishes the results. Add this section to decision if the source establishes it. A matched comparison exits 0. A blocked comparison exits 1 with issues, source excerpts and a distinguishing input when available. Invalid files or bindings can exit 2.
3. Only a matched table can proceed to case generation and trusted replay when requirement_text is present. All allowed rows run through the ordinary decision checks. Inspect source_review in case_generation for the path, digest and sentence line associated with each table row. The audit recomputes the comparison and checks the original file and tool hashes. Recapture after edits. An untracked source used as evidence is itemized. Include tracked requirement changes in targets.
4. Use --require-source on --plan and the final --results audit to reject executable checks without this binding. A --before check applies it to the prerequisites. Existing checks without this field retain their prior behavior by default.

**Meaning.** Exclude removes impossible inputs. A matching exception overrides ordinary rules and still requires an observed result. Conflicting results at the winning level block the plan. Otherwise applies only when neither level matches. Compare complete clauses including domains, operators, argument positions, expected values and multiplicity. Reordering clauses, choices or conjuncts is fine. A dropped predicate still blocks when the samples happen to agree. An equivalent rewrite with a different structure needs review.

**Language limits.** The deterministic reader accepts short Korean or English declarative sentences with explicit subjects and typed scalar values. Use exact argument names, double-quoted strings, integers, decimal doubles and true/false. Use ranges from ... to ... or is ... or ... for domains. Start rules with If, Except when, Exclude when or Otherwise. Comparisons include is, is not, is less than, is at most, is greater than and is at least. Use a conjunction or separate alternatives, splitting mixed AND/OR into complete sentences. Separate sentences by newlines or periods followed by whitespace. Unsupported wording, absent domains, ambiguous clauses or missing answers block verification. Never drop a sentence to make the comparison pass. Formatting, units, arbitrary prose, arrays and implicit context may require a separate reviewed specification. The tool cannot verify the authority of a source, its completeness outside the provided file, or the intended argument mapping.

## Verify changed decisions and integer boundaries

For supported Git changes the existing plan and final audit automatically require both outcomes of the changed decision. With a direct comparison to an integer constant T, they also require T−1, T and T+1 at that comparison. For example, 1 and 20 exercise both sides of `n < 10` but leave 9, 10 and 11 untested. A nearby value in the command line, a printout or an unrelated comparison earns no credit. These coverage checks are separate from the expected business output.

Use `--plan --require-execution-coverage` before capture. Inspect `execution_coverage.files[].conditions` for the scope, site, operator and derived outcomes. Test the original requirement independently. For example, this check uses a staged caller that prints the three prices for 9, 10 and 11. The requirement makes the threshold exclusive on line 2 of price.py.

```json
{"prices":{"source":"Discount starts at 10","check":"Below, at and above 10",
 "targets":["price.py","test.py"],"run":["test.py"],"expected":"100 90 90",
 "boundary_cases":[{"file":"price.py","line":2,"value":9,"outcome":true},
                   {"file":"price.py","line":2,"value":10,"outcome":false},
                   {"file":"price.py","line":2,"value":11,"outcome":false}]}}
```

Here the tested predicate is `if n < 10`. The optional `boundary_cases` array requires the specified condition results in **that check alone**. Copy `scope` and `site` from the plan to resolve ambiguity. A wrong comparison such as `<=` can fail this contract even when the output happens to match. Without the array the audit verifies reach and consistency with the implemented comparison. It cannot infer the intended business rule. Check trusted expected outputs or assertions for each case.

Run the existing explicit capture and trusted audit commands. Separate passing check IDs can supply complementary evidence for the same file versions and scopes. Use all contributing IDs as prerequisites. An example missing point `boundary:2:10:10:false` means line 2, site offset 10, input 10 and expected false. Offsets are bytecode offsets in Python and source columns in compiled checks. The `observed` list identifies contributors. Missing points keep completion and downstream checks open. Correct the test or implementation, then recapture affected results. Old traces need fresh capture.

- Python uses actual conditional jumps and plain integer bindings at supported direct comparisons. Booleans and floats cannot substitute for integer neighbors. Other locals and unrelated argument values are not saved.
- Windows MSVC C++ and C# use **instrumented verification builds**. The runner changes only staged copies. It redirects simple single-line conditions to generated comparisons with distinct return lines for each outcome and neighbor. The coverage collector observes those lines in the verified image. Original and instrumented digests are bound separately. Keep this build separate from shipping binaries. Use fresh output names when the source or probes change.
- The compiled subset includes plain signed `int` comparisons against decimal literals of up to nine digits, in either order, and simple Boolean flags. Use ordinary `if` or `while` statements or simple assignment and return ternaries. The scanner is lexical. Complex expressions, overloaded types, headers, macros, multiple statements, floating or dynamic thresholds and compiler transformations may be unsupported or ambiguous. Inspect `unmeasured` and `unmapped`. Strict mode blocks reported gaps. Review other conditions manually, including changes that the scanner cannot identify. This does not establish exhaustive path coverage or independent business correctness.

## Verify changed Python execution

An output match can hide a test that never called the changed function. For a Python `run` in Git, list both the test entry and its dependencies in `targets`. The existing plan derives execution points from the current Python sources against HEAD or the declared `base_commit`. Pin the pre-change commit to keep measuring after commit. Use the same Python interpreter and helper version for planning, capture and audit.

    python tools/check_evidence.py run-spec.json --plan
    python tools/run_evidence.py run-spec.json amount --out first.json -- replay.py 1200
    python tools/check_evidence.py run-spec.json --results first.json --trusted SHA256 --require-execution-coverage

The runner automatically traces supported changed Python targets in the staged interpreter. It compares observed code objects with compilation of the staged files, records function entries, executable lines and selected conditional jumps, and binds the trace to the run ID, arguments, input hashes, definitions, interpreter and probe. Keep each output and its runner digest separately. Store intermediate records outside Git or in ignored locations. A missing trace after successful process exit is an integrity error.

Read `execution_coverage` separately from Git path `coverage`. For example, `["price@1", "call"]` requires entering the function defined at line 1. `["price@1", "line:3"]` requires reaching its third source line. Branch points identify the source line, bytecode offset and jump or fall-through edge. Importing a function does not count as calling it. A runner PASS describes its own execution and output. Check the full audit for completion.

- Use separate check IDs and chain trusted records to exercise complementary paths. For each file the audit combines only validated passes with matching path, baseline content and current digest. The report lists the check IDs behind observed points and shows what is missing. An uncovered point blocks completion and dependent work. Exercise the missing path, then rerun affected consumers. For a dependent gate, list all necessary contributing checks among its prerequisites.
- Unmeasured changes are reported separately. Use `--require-execution-coverage` on the plan, readiness query and final audit to reject them too. Saved proof alone cannot provide a runtime trace. See [compiled line coverage](#verify-changed-compiled-lines) for MSVC and C# support. Without Git, source comparisons are unavailable. Deletions can have no surviving executable point. Verify those behaviors through independent regression cases.
- The Python probe runs inside the trusted test process. It does not instrument child processes. It observes main-thread code and supported new Python threads. Dynamic dispatch, generated code, other tracers, optimized-away instructions, ambiguous same-line constructs and interpreter differences limit coverage. The comparison uses syntax and line differences, not exhaustive control flow. Comments or formatting alone do not create Python execution obligations. Reaching an instruction cannot establish the correctness of an assertion or prove the absence of unreported behavior. Keep the normal outcome, contrast and side-effect checks.

## Verify changed compiled lines

For Git changes to C++ or C# targets, use the [Windows build recipe](#verify-a-compiled-windows-executable) below. Use an MSVC developer shell for `cl.exe`, .NET Framework `csc.exe`, or `dotnet.exe` with an installed target framework. A standalone SDK host can specify `"build":["dotnet.exe","main.cs"],"framework":"net11.0"` without declaring plugins. Use a trusted Visual Studio installation with Microsoft.CodeCoverage.Console.exe. For a custom installation set `ONESTEP_COVERAGE_CONSOLE` to its reviewed absolute path. The collector only runs during explicit capture. Do not run untrusted projects.

1. List source files in both the appropriate build recipe and `targets`. Pin `base_commit` when comparing committed changes. Reserve clean, distinct output names including adjacent PDBs. Keep generated products in an ignored output directory and keep the trusted receipts outside Git. Never exclude changed sources to obtain a passing inventory.
2. Run `python tools/check_evidence.py native.json --plan --require-execution-coverage` to inspect the candidate lines and owning images. Run the explicit build command below. The runner collects one execution of the normal image verifier and its process tree. It retains the symbol hashes, module identifiers, collector and report digests, mapped points and hits. Keep binaries and symbols for audit. Use `--reuse-build` for a fresh observation of the same inputs.
3. Run `python tools/check_evidence.py native.json --results build.json --trusted SHA256 --require-execution-coverage` with the runner digest. In `execution_coverage.files`, `["math.dll","line:4"]` means source line 4 in that DLL. A passing output can still leave missing lines. A line needs full coverage of all its reported ranges in a passing run. Partial lines stay open. Unmapped candidates also stay open. Inspect the symbols, source shape and compiler settings before adding tests for these. Match a line only within the same source versions and image scopes.

This measures changed lines in the collected process tree. It does not assign each line to a particular PID or prove every branch, assertion or production build. Repeated instances may contribute to the same line. Keep existing per-process and method checks. The line comparison skips simple comments, braces and some declarations. Macros, generated files, conditional compilation, multiline statements and same-line operations can give incomplete or conservative results. Changed headers are checked against each declared native image. Separate checks may be needed for different inclusion sets. Deletions and unsupported compilers require independent regression evidence. Use strict mode to block unmeasured changes. Missing tools, changed symbols or mismatched report identities prevent a successful measured run.

## Verify a compiled Windows executable

Use Windows CPython and a trusted direct compiler. This path targets standalone console EXEs. For C or C++ use `cl.exe` from a configured developer shell, or a GCC or Clang driver (`gcc.exe`, `g++.exe`, `clang.exe`, `clang++.exe`). For a standalone .NET Framework program use `csc.exe`. The example assumes a trusted `main.cs` that prints the dollar amount for the supplied cents.

    {"amount":{"source":"Refund contract","check":"Run current candidate","expected":"$12.00","targets":["main.cs"],"build":["csc.exe","main.cs"],"run":["refund.exe","1200"]}}

Save as `native.json` in the project root. Include every project source, header and relevant configuration file in `targets`. List only translation units after the compiler in `build`. Keep the output separate. With the existing checkout's tools on their shown paths, run the following commands in PowerShell.

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py native.json amount --out build.json --build $compiler main.cs -- refund.exe 1200
python tools/check_evidence.py native.json --results build.json --trusted SHA256
```

Keep the printed digest separately as above. For C++, use `["cl.exe","main.cpp"]`, change the target and source argument to `main.cpp`, and set `$compiler = (Get-Command cl.exe).Source`. Use only reviewed code and compiler paths. The compiler runs in a clean copy. The EXE **runs in the project directory with your privileges** and can change files. Use non-sensitive inputs.

- A fresh build must link successfully. If absent, the runner creates the requested EXE under the project root in an existing directory. It never overwrites an existing EXE. An existing file must match the fresh build byte for byte. Different compiler timestamps or paths can also cause a mismatch. Keep the old file and choose a new output name in both the definition and command when rebuilding.
- The runner locks the EXE against writes and deletion, starts the absolute path suspended and asks Windows for the process image path. It checks the path and SHA-256 against the build before allowing execution. The record includes compiler identity, arguments, build output, image path, PID, exit and console output. The auditor rechecks current inputs, the retained file and the recorded connection. Execution evidence is local and may contain absolute paths.
- To repeat a verified build without recompilation, supply its original trusted digest and unchanged inputs. This starts a new process. Use the new record and digest afterward.

```text
python tools/run_evidence.py native.json amount --out again.json --results build.json --trusted SHA256 --reuse-build -- refund.exe 1200
```

The guarantee covers the directly launched EXE and declared inputs. Inspect compiler trust, SDKs, undeclared includes, linked libraries, undeclared runtime DLLs and plugins, undeclared child processes and external data separately. For project build systems or other platforms, preserve the actual build log, source manifest, linked output digest and OS-resolved runtime image. Withhold unsupported claims.

## Verify native DLLs and plugins

For a trusted Windows MSVC host that dynamically loads native C/C++ DLLs, declare the required modules and functions before building. Use matching host, compiler and Python architecture. This is cooperative instrumentation. Inspect the code where it reports execution. Uninstrumented modules cannot establish function coverage with this helper.

For example, save this definition as `plugins.json`. Create the empty `plugins` output directory first.

    {"double":{"source":"Double 21","check":"Call Compute from the plugin","expected":"42","targets":["host.cpp","double.cpp"],"build":["cl.exe","host.cpp"],"modules":{"plugins/double.dll":{"sources":["double.cpp"],"functions":["Compute"]}},"run":["host.exe","plugins/double.dll"]}}

In `double.cpp`, place the checkpoint inside the function after the relevant work. The runner supplies and hashes the header. Keep `onestep_module.h` reserved.

```cpp
#include <onestep_module.h>
extern "C" __declspec(dllexport) int Compute(int n) {
    int result = n * 2;
    ONESTEP_EXECUTED();
    return result;
}
```

In `host.cpp`, the optional load checkpoint distinguishes a loaded but unused DLL from a missing observation.

```cpp
#include <onestep_module.h>
int main(int argc, char **argv) {
    HMODULE m = LoadLibraryA(argv[1]);
    if (!m) return 1;
    ONESTEP_LOADED(m);
    auto compute = (int (*)(int))GetProcAddress(m, "Compute");
    if (!compute) return 2;
    int answer = compute(21);
    FreeLibrary(m);
    printf("%d", answer);
}
```

```powershell
$compiler = (Get-Command cl.exe).Source
python tools/run_evidence.py plugins.json double --out first.json --build $compiler host.cpp --module plugins/double.dll double.cpp -- host.exe plugins/double.dll
python tools/check_evidence.py plugins.json --results first.json --trusted SHA256
```

- Include all project inputs in `targets`. Repeat `--module OUTPUT.dll SOURCE...` once per module. All builds must succeed and match any existing files. For `--reuse-build`, omit the build and module arguments. The helper rechecks every retained file and requires fresh observations.
- The host and modules stay locked during execution. Each checkpoint signals a run-specific channel and waits while the runner queries the live module path in the host process. The audit checks path, file digest, PID, trace ID and every required function per module. The original trusted digest and expected behavior are still required.
- Use plain, distinct ASCII function names. The marker records `__func__`. Overloads and duplicate names within a DLL are indistinguishable. Keep checkpoints out of `DllMain` and loader callbacks. A checkpoint confirms reaching that site. Verify outputs and effects separately.
- Missing load or call evidence blocks a passing result, including downstream checks. A path mismatch aborts capture. Inspect undeclared libraries, engine-specific packages and undeclared child processes separately. The helper does not defend against a dishonest host or a fabricated marker.

## Verify managed .NET DLLs

Use trusted Windows C# console sources and file-backed assemblies. Declare the host, each DLL and the exact methods that must run. For a local .NET SDK with matching target pack and runtime, save this as `managed.json` and use an installed framework such as `net10.0`. Start with fresh output names. Replace `SHA256` with the first runner digest.

    {"double":{"source":"Double 21","check":"Call the integer overload","expected":"42","targets":["host.cs","math.cs"],"build":["dotnet.exe","host.cs"],"modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},"run":["host.exe"],"framework":"net10.0"}}

`math.cs`

```csharp
namespace Demo {
    public static class Maths {
        public static int Double(int n) {
            int result = n * 2;
            OneStepEvidence.Executed();
            return result;
        }
    }
}
```

`host.cs`

```csharp
class Host {
    static void Main() {
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        System.Console.WriteLine(Demo.Maths.Double(21));
    }
}
```

```powershell
$compiler = (Get-Command dotnet.exe).Source
python tools/run_evidence.py managed.json double --out first.json --build $compiler host.cs --module math.dll math.cs -- host.exe
python tools/check_evidence.py managed.json --results first.json --trusted SHA256
python tools/run_evidence.py managed.json double --out again.json --results first.json --trusted SHA256 --reuse-build -- host.exe
```

For .NET Framework, remove `framework`, set `build` to `["csc.exe","host.cs"]` and use the Framework compiler path above. Both modes compile the hashed `OneStepEvidence.cs` probe into the host and each DLL. Reserve that filename. Include all sources in `targets` and repeat `--module` for each DLL. The SDK path generates isolated projects with local references and installed packs. It also checks the apphost's managed entry DLL at startup and retains and checks its `.deps.json` and `.runtimeconfig.json`. These builds cover the declared source set, without reproducing arbitrary project settings, NuGet packages or release optimizations.

- The inspector reads the fresh assembly name and module version ID (MVID) from metadata. During the run each checkpoint reports the CLR location, assembly name, MVID and PID through a fresh channel. The runner checks these against the verified process and locked build outputs, including the file SHA-256. A copied path, missing file location or identity mismatch stops capture.
- The optional `Loaded` checkpoint records loading only. Put `Executed()` directly in the required method after the relevant work. The probe reads the caller from the stack. Specify the fully qualified declaring type and method with CLR parameter names in order, separated by commas without spaces. Use `()` for zero parameters. Limit checks to ordinary synchronous non-generic methods with unambiguous signatures.
- A matching output with missing observations or the wrong overload leaves the check blocked. Reuse rechecks the inputs and binaries and requires new observations. Review the probe sites and verify effects independently. This cooperative check trusts the host and instrumented code. It cannot establish execution of uninstrumented assemblies, in-memory copies or undeclared child processes.

## Verify direct child processes

For a trusted Windows host, declare each required direct child under `children`, keyed by its EXE path. Give it its own sources, required execution checkpoint (`entry`) and optional `modules`. The root `modules` belong to the parent. Each process must reach its own sites even when several use the same DLL.

Save this as `family.json`. Use `math.cs` from the managed example above. The parent deliberately prints 42 and exits without waiting. The worker checks the actual result with its exit code. Removing the launch or returning zero without calling Double must block this check.

    {"family":{"source":"Calculation contract","check":"Run Double in worker","expected":"42","targets":["parent.cs","worker.cs","math.cs"],"build":["csc.exe","parent.cs"],"run":["parent.exe"],"children":{"worker.exe":{"sources":["worker.cs"],"entry":"Worker.Main()","modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}}}}}}

`parent.cs`

```csharp
class Parent {
    static void Main() {
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        System.Console.WriteLine(42);
    }
}
```

`worker.cs`

```csharp
class Worker {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py family.json family --out first.json --build $compiler parent.cs --child worker.exe worker.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py family.json --results first.json --trusted SHA256
python tools/run_evidence.py family.json family --out again.json --results first.json --trusted SHA256 --reuse-build -- parent.exe
```

- Use one compiler for the family. For the SDK use `["dotnet.exe","parent.cs"]`, add `"framework":"net10.0"` and select the installed dotnet executable. For MSVC use `cl.exe`, C/C++ sources, `"entry":"main"` and `ONESTEP_EXECUTED();` inside the worker's main. Use the native DLL checkpoints above. Include every source in `targets`. Supply one `--child` per EXE and one `--module` per distinct DLL, with identical source lists for shared DLLs.
- The runner rebuilds and locks the declared outputs. It assigns the suspended parent to a private Windows job. Keep the inherited environment. At a checkpoint the runner checks job membership, direct parent, live EXE path and hash. It records the worker PID, entry and DLL observations under the current trace. SDK workers also require their managed entry DLL and matching runtime files.
- The runner waits for the whole job, even after the parent exits. Nonzero child exit fails. Missing execution evidence blocks completion and dependent checks. Timeout or a wrong image aborts capture. Reuse needs the original trusted digest, unchanged files and fresh observations from each process.
- By default each child must run exactly once. See [repeated and nested processes](#verify-repeated-and-nested-processes) for other layouts. External launchers, mixed toolchains and uninstrumented code need separate verification. Check inputs and effects independently.

## Verify repeated and nested processes

Set a positive integer `count` per executable **per actual parent**. Omit it for one instance. Put grandchildren inside the spawning executable's `children` and repeat this structure for deeper branches. Supply `--child` and `--module` once per distinct output across the whole tree. Reused paths must have the same source list. Each process needs its own entry checkpoint and every DLL call declared for its role.

In a fresh directory save the definition as `tree.json` and use `math.cs` from the managed example. Two workers each launch two leaves. All six descendants must call Double. The parent prints the same 42 even if a worker is missing.

    {"family":{
      "source":"Calculation contract", "check":"Run Double in every worker and leaf", "expected":"42",
      "targets":["parent.cs","worker.cs","leaf.cs","math.cs"],
      "build":["csc.exe","parent.cs"], "run":["parent.exe"],
      "children":{
        "worker.exe":{
          "sources":["worker.cs"], "entry":"Worker.Main()", "count":2,
          "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},
          "children":{
            "leaf.exe":{
              "sources":["leaf.cs"], "entry":"Leaf.Main()", "count":2,
              "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}}
            }
          }
        }
      }
    }}

`parent.cs`

```csharp
class Parent {
    static void Main() {
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("worker.exe", i.ToString());
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        System.Console.WriteLine(42);
    }
}
```

`worker.cs`

```csharp
class Worker {
    static int Main() {
        string id = System.Environment.GetCommandLineArgs()[1];
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("leaf.exe", id + " " + i);
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        OneStepEvidence.Executed();
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

`leaf.cs`

```csharp
class Leaf {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py tree.json family --out tree-run.json --build $compiler parent.cs --child worker.exe worker.cs --child leaf.exe leaf.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py tree.json --results tree-run.json --trusted SHA256
python tools/run_evidence.py tree.json family --out tree-again.json --results tree-run.json --trusted SHA256 --reuse-build -- parent.exe
```

- With a count, work or tasks contract, or nested declaration, `execution.children` is keyed by PID within the current trace. Each record names the EXE, real parent PID, image, entry and module observations and exit. Single-level declarations without counts, work or tasks contracts retain EXE keys. Builds remain keyed by output path.
- The audit follows actual parent links from the verified root after the entire job exits. Arrival order does not matter. Three leaves under one worker and one under the other fail the two-per-parent rule. Undeclared branches, missing checkpoints and inconsistent or disconnected observations prevent completion.
- Counts apply to sequential and concurrent runs. A DLL call in one process cannot satisfy another. For runtime selection and per-task outcomes use [dynamic work](#verify-dynamic-work).

## Verify dynamic work

Use `work` in place of `count` on any child, including grandchildren. Define independent expected cases before running. Each actual parent may select a different subset. Each dispatched ID identifies one invocation of that EXE under that parent. Use distinct IDs for repeated inputs. Omit both bounds to require all cases. To allow a subset set `min` and optionally `max` (default case count). Use `required` for mandatory IDs. A zero-work run requires explicit `min: 0` and no required IDs.

Save the definition as `jobs.json` in a fresh directory with the managed example's `math.cs`. Here A and B are mandatory. The scheduler also starts C when the environment variable `EXTRA_JOB` equals 1. Run once with that variable unset and again with it set to 1 using `--reuse-build` and the first digest. Audit each run with its own digest.

    {"family":{
      "source":"Calculation contract", "check":"Double each scheduled value", "expected":"OK",
      "targets":["parent.cs","worker.cs","math.cs"],
      "build":["csc.exe","parent.cs"], "run":["parent.exe"],
      "children":{"worker.exe":{
        "sources":["worker.cs"], "entry":"Worker.Main()",
        "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},
        "work":{"min":2,"required":["A","B"],"cases":{
          "A":{"args":["21","north lane",""],"expected":"42"},
          "B":{"args":["32","south"],"expected":"64"},
          "C":{"args":["9"],"expected":"18"}
        }}
      }}
    }}

`parent.cs`

```csharp
class Parent {
    static void Start(string id, string args) {
        OneStepEvidence.Dispatch("worker.exe", id);
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe", id + " " + args);
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
    }
    static void Main() {
        Start("A", "21 \"north lane\" \"\"");
        Start("B", "32 south");
        if (System.Environment.GetEnvironmentVariable("EXTRA_JOB") == "1")
            Start("C", "9");
        System.Console.WriteLine("OK");
    }
}
```

`worker.cs`

```csharp
class Worker {
    static void Main() {
        OneStepEvidence.Begin();
        OneStepEvidence.Executed();
        string[] argv = System.Environment.GetCommandLineArgs();
        int answer = Demo.Maths.Double(int.Parse(argv[2]));
        OneStepEvidence.Result(answer.ToString(System.Globalization.CultureInfo.InvariantCulture));
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py jobs.json family --out jobs-run.json --build $compiler parent.cs --child worker.exe worker.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py jobs.json --results jobs-run.json --trusted SHA256 --show-work
```

1. Register the dispatch immediately before launching the process. Put its ID first on the command line after the executable. In the worker call `Begin()` at entry to capture the runtime argument vector. The remaining arguments must match `args` exactly, including order, spaces, case and empty strings.
2. Keep the EXE and DLL checkpoints. Call `Result(text)` once as the final checkpoint with the actual computed value or a digest of the produced artifact. The runner compares exact text to the case's `expected`. For MSVC use `ONESTEP_DISPATCH(L"worker.exe", id)`, `ONESTEP_BEGIN()` in `wmain`, and `ONESTEP_RESULT(value)` with wide strings.
3. The runner records ordered `work_events` under the current trace. The audit joins the dispatch to the actual parent PID and executable, then the arguments to the result by worker PID. Completion order is irrelevant. Missing, repeated, late or unrelated evidence prevents completion. A concrete argument or result mismatch fails the check. Use `--show-work` to list verified tasks with parent and worker PIDs, arguments and results.

Review the scheduler and result site. This mode assumes trusted instrumentation, one task per process and a known set of possible cases. It does not decide which optional cases should have been selected or prove unrelated side effects. Records and reports can contain sensitive arguments and outputs. Use non-sensitive test data.

## Verify runtime task types and multiple tasks per process

Add `tasks` to the top-level compiled check. Use this when the scheduler creates new task IDs or types, or a worker processes multiple messages. This works within a single EXE or across the declared Windows process tree. Child declarations still govern process counts and DLL checks. The earlier `work` contract can independently check one launch per selected case.

Each task gets a unique ID across the run. Record the assignment with its target EXE, type and input before processing. The worker reports the actual received type and input at start, then its computed value at completion. Tasks may overlap and finish in any order. A process can enqueue its own work or assign it to a direct child. The same worker PID must start and finish each task. Use plain text or consistently serialized JSON, without embedded NUL characters.

In a clean directory, save this definition as `tasks.json`. The input 21 generates types `scale/3` and `scale/4`. The second task finishes first. The separate reference implementation computes 63 and 88 by addition.

    {"batch":{
      "source":"Scale positive integers", "check":"Check every generated scale operation",
      "expected":"OK", "targets":["batch.cs","reference.py"],
      "build":["csc.exe","batch.cs"], "run":["batch.exe","21"],
      "tasks":{"oracle":"reference.py","min":2,"required":["first","second"]}
    }}

`batch.cs`

```csharp
class Batch {
    static void Main(string[] args) {
        int n = int.Parse(args[0]);
        int factor = n % 5 + 2;
        string type = "scale/" + factor;
        OneStepEvidence.QueueTask("batch.exe", "first", type, args[0]);
        OneStepEvidence.BeginTask("first", type, args[0]);
        int a = n * factor;

        string next = "scale/" + (factor + 1);
        string input = (n + 1).ToString();
        OneStepEvidence.QueueTask("batch.exe", "second", next, input);
        OneStepEvidence.BeginTask("second", next, input);
        int b = (n + 1) * (factor + 1);
        OneStepEvidence.FinishTask("second", b.ToString());
        OneStepEvidence.FinishTask("first", a.ToString());
        System.Console.WriteLine("OK");
    }
}
```

`reference.py`

```python
import json, re, sys

def expected(task):
    match = re.fullmatch(r"scale/([1-9][0-9]?)", task["type"])
    if not match or not re.fullmatch(r"[1-9][0-9]*", task["input"]):
        return None
    return str(sum([int(task["input"])] * int(match[1])))

requests = json.load(sys.stdin)
print(json.dumps({key: expected(task) for key, task in requests.items()}))
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py tasks.json batch --out batch.json --oracle reference.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results batch.json --trusted SHA256 --show-work
python tools/run_evidence.py tasks.json batch --out repeat.json --results batch.json --trusted SHA256 --oracle reference.py --reuse-build -- batch.exe 21
```

- Include the reviewed standalone Python oracle in `targets`. Explicitly supply `--oracle` on each run. It runs with your privileges in a fresh directory. Only a JSON object keyed by task ID with type and input is passed on stdin. Return one expected string per ID as a JSON object on stdout. Return JSON null for unsupported types. Never copy worker answers or execute received input as code.
- The minimum task count defaults to one. Set optional `min`, `max` and `required` IDs to constrain coverage. Missing, duplicate, unassigned or unsupported tasks block completion. A received input or result mismatch fails. Use a fresh trusted digest per run. The read-only audit checks recorded expectations, input fingerprints, oracle source and run identity without invoking the oracle.
- Use the same C# methods with the SDK. For MSVC use wide strings and `ONESTEP_QUEUE_TASK(exe, id, type, input)`, `ONESTEP_BEGIN_TASK(id, type, input)` in a `wmain` process and `ONESTEP_FINISH_TASK(id, value)`. Keep the existing entry and module checkpoints. If also using `work`, finish all tasks before the final process result.
- Review the scheduler, probes and oracle independently. Without an observer, coverage is limited to reported work. Use non-sensitive test data.

## Verify unreported tasks and external effects

For this example, copy `tools/observe_files.py` beside `tasks.json`. Add `"observer":"observe_files.py"` to `tasks` and append both `"observe_files.py"` and `"queue.json"` to `targets`. Save this independent assignment list in `queue.json`.

    {"first":{"exe":"batch.exe","type":"scale/3","input":"21","effects":{"out:first":{"result":true}}},
     "second":{"exe":"batch.exe","type":"scale/4","input":"22","effects":{"out:second":{"result":true}}}}

Insert these writes before the OK line in the previous example. To exercise a silent task, omit all three OneStep calls for `second` while keeping its computation and write.

```csharp
        string dir = System.IO.Path.Combine("outbox", System.Environment.GetEnvironmentVariable("ONESTEP_TRACE"));
        System.IO.Directory.CreateDirectory(dir);
        string suffix = "." + System.Diagnostics.Process.GetCurrentProcess().Id + ".txt";
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "first" + suffix), type + "\n" + args[0] + "\n" + a);
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "second" + suffix), next + "\n" + input + "\n" + b);
```

```powershell
python tools/run_evidence.py tasks.json batch --out files.json --oracle reference.py --observer observe_files.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results files.json --trusted SHA256 --show-work
```

Pass the reviewed observer explicitly on every run, including `--reuse-build`. It runs with your privileges from a fingerprinted copy before launch and after the process tree exits. The read-only audit verifies the captured snapshots and binding without running either script or querying live state again. Keep the runner digest separately.

- Use a trusted read-only adapter for the real queue and destination. It receives only `root`, `phase` (before or after) and `trace_id` on JSON stdin. Return a JSON object with that phase and trace, `tasks` as above, `state` mapping scoped target IDs to actual strings (absent keys mean absent targets), and `commits` listing only this run's committed operations. For example, one item could be `{"id":"second","pid":123,"trace_id":"…","type":"scale/4","input":"22","result":"88","targets":["out:second"]}`. The program gets the trace via `ONESTEP_TRACE`. Read durable commits, never attempted sends. For asynchronous systems wait for a consistent observation within the timeout.
- Preserve pre-run assignments. Include new tasks from an independent scheduler even when no worker reports them. Every task needs one commit linked to its verified process and oracle result. Incomplete probes, missing or extra work and stale receipts prevent completion. The report distinguishes `observer-only` from `probe+observer` and shows each change. An unreported task has no inferred producer or start checkpoint.
- Each effect target has one owner per run. Require a changed final value equal to a literal string or `{"result":true}` for the checked answer. Use null for deletion. Unassigned changes and unchanged values do not pass. Use distinct durable event IDs for repeated writes. Use an empty effects map only for tasks with a separate completion receipt and no state changes.
- Scope the observer to an isolated test destination. The example reads actual output files under `outbox/<trace_id>` and trusts the PID in the filename. For stronger attribution use receiver-authenticated writer identities. This does not discover work invisible to all sources, transient changes between samples, individual DLL calls per task or effects outside the observed system.

## Bind received results to Windows client processes

Use this when the application can deliver its actual output to a local test receiver. Start from the original `batch.cs` and `tasks.json` above. Add `queue.json` from the file example to `targets`, set `tasks.receiver` to `"queue.json"` and omit `tasks.observer`. Keep the task probes. Before printing OK, deliver each computed result once.

```csharp
if (!OneStepEvidence.CommitTask("first", type, args[0], a.ToString()) ||
    !OneStepEvidence.CommitTask("second", next, input, b.ToString()))
    throw new System.IO.IOException("Delivery rejected");
```

```powershell
python tools/run_evidence.py tasks.json batch --out delivery.json --oracle reference.py --receiver queue.json --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results delivery.json --trusted SHA256 --show-work
```

- Specify `--receiver queue.json` on fresh runs and `--reuse-build`. For native code check the return value of `ONESTEP_COMMIT_TASK(L"first", type, argv[1], a)` and likewise for the second result. Child processes must reach the existing entry checkpoint first. The receiver supports a fixed queue with one `out:<id>` result per task. Keep requests under 64 KiB of UTF-16 data.
- The runner opens a local named pipe per trace. Each connection carries four fields without a PID. The receiver queries [GetNamedPipeClientProcessId](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid), checks the live process handle and private job, then matches the executable, ID, type and input. It appends the result and OS client PID to `received-<trace_id>.jsonl` and flushes it to disk before acknowledging. Unknown clients stop the run. Rejected or duplicate sends prevent completion even if the application ignores the response.
- Keep the JSONL output beside the requirements. The audit rechecks the pinned queue, exact stored bytes and trusted result digest. Each verified task shows `writer.client_pid`, the receiving runner's `receiver_pid`, the method, file and digest. Even instances of the same EXE must match any reported task PID. Acknowledgment confirms storage only. The oracle and final audit determine correctness.
- The OS identifies the process opening the connection. The receiver writes the file. This does not authenticate arbitrary direct file writes, a user account, delegated pipe handles or downstream systems. Use isolated trusted test programs and data. Changing the bundled probes requires rebuilding older binaries.

## Verify processing after delivery

A successful delivery does not establish that a later operation completed. To check both, start from the Windows receiver example. Add `"processing":{"handler":"settle.py","contract":"effects.json"}` inside `tasks` and include both files in `targets`. Supply `--handler settle.py` explicitly on fresh and reused builds. Receiver-only checks retain their previous scope.

Save this independent state contract as `effects.json`. Each task must own at least one distinct key. Values are exact strings. Null means the row is absent. Each change must happen once.

    {"first":{"balance:first":{"before":"10","after":"73"},"pending:first":{"before":"21","after":null},"posted:first":{"before":null,"after":"63"}},
     "second":{"balance:second":{"before":"20","after":"108"},"pending:second":{"before":"22","after":null},"posted:second":{"before":null,"after":"88"}}}

Save this reviewed example handler as `settle.py`. It credits the account, clears the pending item and records the amount.

```python
def apply(db, receipt):
    key = receipt["id"]
    amount = int(receipt["result"])
    db.execute("UPDATE state SET value = value + ? WHERE name = ?", (amount, "balance:" + key))
    db.execute("DELETE FROM state WHERE name = ?", ("pending:" + key,))
    db.execute("INSERT INTO state VALUES (?, ?)", ("posted:" + key, str(amount)))
    return True
```

```powershell
python tools/run_evidence.py tasks.json batch --out settled.json --oracle reference.py --receiver queue.json --handler settle.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results settled.json --trusted SHA256 --show-work
```

- Only verified deliveries with matching independent answers reach the handler. Each call gets a new Python process, a SQLite connection and one receiver row in delivery order. The row includes the OS client PID, trace ID, task ID, type, input, result and targets. Use standalone, trusted code and non-sensitive data. The handler runs with your privileges using the base interpreter and standard library.
- The runner seeds a fresh `processed-<trace_id>.sqlite3` with the declared initial values. In `apply(db, receipt)`, change only `state(name, value)` and return Python `True` to accept. Leave transaction control to the host. An exception or negative response rolls back the task. The host commits the business rows and a processing receipt together. The receipt binds the execution, delivered data, handler, processing PID and observed changes.
- After every call the runner reloads the database separately. Missing, duplicate, extra or incorrect writes fail even if the handler returned success. The first failure stops later work. A committed but incomplete change or lost success response can leave durable rows. Inspect the failed attempt and database before recovery. There is no automatic retry or batch-wide rollback.
- Retain both the received JSONL and SQLite file. Read-only audit checks the pinned inputs, file digests, ledger and final state without replay. Use `--show-work` for verified per-task changes. This adapter checks the isolated SQLite destination. It does not establish delivery to another service or long-term durability after the last observation.

## Recover missing effects without repeating completed work

For a failed or timed-out SQLite processing attempt, keep the trusted results, JSONL, database and original inputs. Do not rerun the executable or use `--reuse-build` for recovery. Both start a different delivery. A failed result from an older host without a pinned failure database is ineligible.

For partial commits, define `resume(db, receipt, pending)` in the reviewed handler **before the initial run**. The tuple contains just the outstanding target names. Compute actual changes from the receipt and account state. This example supplements the preceding `apply` function.

```python
def resume(db, receipt, pending):
    key = receipt["id"]
    amount = int(receipt["result"])
    if "balance:" + key in pending:
        db.execute("UPDATE state SET value=value+? WHERE name=?", (amount, "balance:" + key))
    if "pending:" + key in pending:
        db.execute("DELETE FROM state WHERE name=?", ("pending:" + key,))
    if "posted:" + key in pending:
        db.execute("INSERT INTO state VALUES (?,?)", ("posted:" + key, str(amount)))
    return True
```

After a processing failure with a trusted runner digest, request one recovery explicitly.

```powershell
python tools/recover_evidence.py tasks.json batch --results settled.json --trusted ORIGINAL_SHA256 --handler settle.py --out recovered.json
python tools/check_evidence.py tasks.json --results recovered.json --trusted RECOVERED_SHA256 --show-work
```

- Recovery rechecks prerequisites, current sources, binary, receiver output, oracle evidence, database fingerprint and ledger. It retains the original trace and attempts. The handler, inputs and contract must match. Unexpected, conflicting or repeated writes require investigation.
- Each verified task shows a recovery action. `skip` preserves a completed task. `confirm` accepts a lost reply only after validating all committed changes. `resume` runs the recovery callback for a partial commit. `retry` uses that callback for a rolled-back task or uses `apply` if no callback exists. `start` uses `apply` for a task not yet attempted.
- All remaining work shares one SQLite write transaction. The host rechecks the failed database under the write lock. Missing, additional or repeated changes roll back the entire recovery, preserving prior commits. Completion requires reloaded final state and both ledgers. The latest successful result can be checked again without writes. An older digest cannot authorize new writes on a changed database.
- Keep each result and its digest. Failed recovery attempts can be retried explicitly with the latest trusted failure after diagnosis. If the database changed without a matching trusted outcome, stop and reconcile it independently. Only SQLite changes on the supplied connection are protected. Do not use handlers with other side effects.

## Resume after verifier termination

For Windows receiver checks with SQLite processing, the runner and recovery command automatically save a checkpoint before releasing each business processor. Each checkpoint covers verified delivery, completed attempts and the PID of the one processor that might still commit. It is a blocked execution record. A restart never counts it as a pass.

Add `--checkpoint-log PATH` to either command for a fresh, separately protected JSONL log. Each notice is flushed to disk before dispatch. Without that option retain stderr separately across restarts. Each JSON notice includes the checkpoint path, step and SHA-256. Keep that digest independently of the workspace. Two rotating files under `<output>.checkpoints` preserve the current and preceding snapshot. Use the latest complete notice for this run. Never calculate a replacement pin from a file found after the interruption.

For example, if the original result or its digest was lost, use the exact path and digest reported before the interrupted step. Select a fresh output name.

```powershell
python tools/recover_evidence.py tasks.json batch --results settled.json.checkpoints/slot-1.json --trusted CHECKPOINT_SHA256 --handler settle.py --out resumed.json
python tools/check_evidence.py tasks.json --results resumed.json --trusted RESUMED_SHA256 --show-work
```

- Keep the original requirements, sources, executables, receiver JSONL and database together, including any SQLite journal. Keep the same handler and trace. Do not replay the sender. If recovery itself stops, use its latest checkpoint and a new output.
- A live verifier holds a process lock. On restart, SQLite resolves interrupted transactions and the verifier checks the database, ledger, processor PID and task binding. An unknown exit stays unknown. Committed changes are confirmed, only missing work can run, and delayed processors must still match their database base under the write lock.
- Inspect `execution.processing.interruptions` in the new result and the per-task recovery actions in the audit. Audit the whole result before proceeding. A busy database, mismatched state or stale evidence requires investigation. Keep the last trusted snapshot.
- Scope starts after delivery verification and database initialization. There is no resume point for unfinished compilation, partial reception or a lost trusted log. The mechanism protects changes on the supplied SQLite connection. Use isolated trusted programs. Test power-loss durability separately on the target storage.

## Check whether the evidence distinguishes a failure

Before relying on a result, inspect how the observation was produced. A fixed response may have the right value by coincidence. A comparison against the same computation can pass even when both sides are wrong. Keep a missing demonstration open. Record a demonstrated mismatch as FAIL.

For exact checks susceptible to a constant result, define a contrasting case **before** collecting evidence. For example, add this member to the amount definition above.

    "control": {"case": "Replay a 1250-cent refund", "expected": "$12.50"}

Run the same path on both inputs against the same revision. Capture both actual outputs in the existing proof file, here `amount.txt`, as one UTF-8 JSON object.

    {"primary": "$12.00", "control": "$12.50"}

Keep the primary value in the PASS row's `observed`. Capture a new snapshot as usual. A declared control is always checked on PASS. Both strings must exactly match their independently specified expectations. Missing, repeated or extra keys, equal expectations and a constant response cannot satisfy the comparison. Changes to the definition or either observation invalidate dependent snapshots.

For a set of exact checks that all require contrasts, add `--require-control` to **both** the readiness query and the final audit.

```text
python tools/check_evidence.py requirements.json --results results.json --before I --require-control
python tools/check_evidence.py requirements.json --results results.json --require-control
```

This requires a control for every PASS evaluated, including prerequisites. Readiness still checks only ancestors. Review-mode PASS cannot meet this option. N/A still needs its applicability proof. Without the option, checks without declared consequential risks or cross-system scope keep their original comparisons. For qualitative work or invariant outputs, assess a suitable counterexample or independent observation directly.

The helper compares submitted values. It cannot authenticate them, verify that inputs actually changed or establish that a real system ran. Inspect the source and execution trace before approval.

## Before running a dependent check

Declare hard prerequisites with `depends_on` as below. For example, if I requires A and A requires D, check readiness immediately before starting I.

```text
python tools/check_evidence.py requirements.json --results results.json --before I
```

- Exit 0 and `"ready": true` mean all declared prerequisites have current passing evidence. Inspect the evidence and any review judgments before starting I. This is also true for a check with no prerequisites. It says nothing about I's own outcome or overall completion.
- Exit 1 and `"ready": false` identify unmet prerequisites in `issues`. Do not start I. Resolve the earliest unmet check, rerun it and repeat the readiness query. Exit 2 signals invalid input. Stop this action and correct the input.
- Use one target per call, before executing an applicable check. The helper reads proof only for its ancestors. A failure elsewhere that explicitly reopens one of those ancestors still blocks it. Unrelated missing results do not block I. Start with an empty results object `{}` when nothing has run.

Keep independent checks parallel. Never use a snapshot, planned order or earlier green I as permission to proceed. After a premature run, keep its output for diagnosis, mark the result open and rerun it after the prerequisites pass. Repeat the full audit without `--before` for completion. The query checks saved evidence at that moment. It cannot schedule commands, lock inputs or enforce execution order.

## Recover from a failed check

Follow the [failure routes](work-lifecycle.md#route-a-failed-check). In the definitions, list direct required checks in `depends_on`. For example, if implementation A requires design D and integration I requires A, put `"depends_on": ["D"]` on A and `"depends_on": ["A"]` on I. Declare each ID once. Unknown, duplicate or cyclic prerequisites are errors. An applicable check needs applicable prerequisites. Partial snapshots read the selected checks and their prerequisites.

Record the mismatch in the failing result. Add `origin` only when evidence locates the cause in a direct or indirect prerequisite. Omit it for a local defect. For example, I might report

    {"status":"FAIL","reason":"I shows $1200 instead of $12. A follows D's raw cents rule.","cause":"design","origin":"D"}

Use `scope` (1), `requirements` (2), `plan` (3), `design` (5), `implementation` (7) or `verification` (the faulty check's `defined_at` step, 1–9, default 2). Omit `cause` or use `unknown` pending diagnosis. Count unsuccessful fixes under the same assumption in `failed_corrections`. At two, reassess before retrying. Keep a known failure as FAIL if a rerun is blocked and include the blocker in its reason.

Inspect `recovery` for the action, `return_to` step and `waiting_for` IDs. Conflicting diagnoses require investigation. In this example D reopens along with **all** consumers of D, including other clients. Follow `recheck_order` and retain still-valid `unaffected` results. Preserve the failure record. For incremental repair, transfer the diagnosis to D as FAIL and leave I as FAIL without the upstream attribution pending replay. Update each result only after its check. Repeat affected whole-result checks at step 9.

A prerequisite's fingerprint contributes to every consumer's snapshot. If a correction or environment change can leave identical files, set a fresh nonempty `revision` string on the affected definition before rechecking. The helper compares current content only. It cannot infer the cause, count attempts, or prove replay order.
