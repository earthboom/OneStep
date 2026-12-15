# Work lifecycle

Use this on Scout's expanded route. The stages are decisions in the existing brief. Combine them when the same evidence settles several questions. No extra reports, meetings, agents or routine user approvals are required. Reuse the [knowledge checkpoint](../vegabond-agent.md#knowledge-application-checkpoint) and [review checkpoints](../../skills/vegabond-review/SKILL.md#review-checkpoints).

## Establish the target

1. **Classify.** Identify the requested deliverable, audience, authority, dependencies and cost of a mistake. Stop at the requested scope. For advice or review, preserve the source.
2. **Define acceptance.** Before choosing a solution, identify each required outcome and preservation constraint from the request and governing sources. Separate preferences. Resolve consequential ambiguity. Give independently failing checks stable IDs (R1, R2a, R2b) and define their expected results up front. Never weaken a criterion to fit the result.

Carry one line per check in the existing brief. Fill it as the work progresses. A simple task can use a sentence. Preserve the user's output format.

`ID · source and requirement → expected result and check → plan / design decision → delivered part and revision → observed result and evidence location → verdict or gap`

At each review, follow the IDs forward to find omissions and back to detect unsupported changes. Require a decision for each applicable ID before relying on it. Keep checks for later stages open. For saved evidence across revisions, see the optional [file checker](checking-evidence.md).

Select verification per obligation. Expand for material consequences (release, access, data loss), uncertain impact or integration. On failure revisit the affected decision and consumers, preserving independent evidence. For saved checks, [review automatic signals](checking-evidence.md#detect-undeclared-risks) against the request and [actual code changes](checking-evidence.md#compare-code-changes). [Reconcile changed paths](checking-evidence.md#account-for-changed-files) before execution and at handoff. Record uncovered risks before execution.

### Resolve requirement defects before implementation

For multiple sources, inventory the documents that govern the same decision and map corresponding inputs, units and consumers. [Compare linked documents and trace changes](checking-evidence.md#compare-requirement-documents-and-trace-changes) against the last reviewed revision. Check old and new dependency paths, including removed obligations. Resolve disagreements before implementation. Revisit affected designs and rerun affected tests even when all documents now agree.

Before relying on declared links, [discover missing requirements and dependencies](checking-evidence.md#discover-undeclared-requirements-and-dependencies) in the project scope. Review unassigned obligations, source references, candidate cycles and coverage gaps. Confirm or explain each candidate against the original. Update accepted links and repeat the check before saving a baseline. Keep inferred links separate from evidence of execution.

For a reviewed static dependency with an authorized repeatable test, [confirm its effect with live execution](checking-evidence.md#confirm-a-dependency-with-live-execution). Require a passing original, repeated detection of a provider change and a passing restored control. Trace the confirmed consumers in the impact review. Keep ambiguous paths pending and rerun after changes.

For trusted deterministic local suites, [plan selective rechecks](checking-evidence.md#selectively-recheck-verified-dependencies) from the last independently pinned successful evidence. Inspect the selected checks, proposed mutations and retired paths before execution. Recheck both old and new consumers, retain independent passing observations only while their inputs hold, and expand or stop on uncertainty. Keep specialized and external verification obligations in their own workflows. Use [risk and cost scheduling](checking-evidence.md#schedule-checks-by-risk-and-cost) to order ready checks. Review estimates and resource conflicts. Preserve high-risk controls and prerequisites even over budget. For repeated local runs, [learn from prior checks](checking-evidence.md#learn-from-prior-checks) with separately pinned observations. Keep learning separate from pass evidence. Inspect [new risks and deferred checks](checking-evidence.md#explore-new-risks) without reducing coverage or mandatory controls. [Assess changed behavior and downstream impact](checking-evidence.md#assess-changed-behavior-and-downstream-impact) when a comparison is available. Matching syntax never waives verification.

Before committing to a design or writing dependent code, compare obligations on the same input. Identify the actor, inputs, units, valid range, boundary inclusivity, expected result, exceptions and precedence. Look for contradictory answers, allowed inputs with no answer and terms with two plausible tests. Try one ordinary case and one that separates interpretations. For supported text, run the [requirements-only check](checking-evidence.md#check-requirements-before-implementation) before building the decision table. For other prose, do the same review against the source and record the limits.

Hold only the affected requirement and its dependents. Quote the conflicting sentences and show a distinguishing input if possible. Resolve from the controlling source or an established decision. If a consequential choice remains, ask its owner a focused question with the alternatives and their effects. Never infer policy from current output. Preserve the original, decision basis and corrected wording. Recheck all affected cases, prior obligations and dependents before proceeding. Reopen the review when the source or applicable decision changes.

### Before dependent work

For an execution claim, identify the delivered revision and the artifact actually loaded. Connect [Python execution points](checking-evidence.md#verify-changed-python-execution) and [compiled source lines](checking-evidence.md#verify-changed-compiled-lines) to the tests that reached them. For [changed decisions](checking-evidence.md#verify-changed-decisions-and-integer-boundaries), exercise both outcomes and values immediately below, at and above each supported integer threshold. Check outcomes independently. When a passing test could ignore a wrong result, use [mutation testing](checking-evidence.md#test-whether-the-tests-detect-defects) on repeatable local checks. When converting prose into rules, [check every decision clause against the original](checking-evidence.md#verify-a-decision-table-against-natural-language) before generating cases. Preserve exceptions, exclusions and exact boundaries. For requirements with explicit conditions and constraints, [preview missing input combinations](checking-evidence.md#generate-missing-combinations-from-requirements) and verify their expected outcomes. For survivors, [generate and replay regression cases](checking-evidence.md#strengthen-tests-for-surviving-mutations) when an independent rule covers the inputs. Investigate unresolved trials before relying on the tests. Keep unmeasured paths explicit. Check the command, inputs, build or runtime identity, exit status and observed output against this revision. Inspect paths for stale builds, alternate checkouts and cached results. A fresh timestamp or a new hash on old output does not establish execution. If provenance is uncertain, rerun the authorized check on the current artifact in a clean context or keep it unverified. For compiled work, connect the source and build recipe to the linked artifact, then check the actual process image against that artifact. A successful compile, launch command or matching output alone leaves that chain open. For required DLLs or plugins, match each build to the module loaded by the verified process and observe the required function during that run. For managed DLLs, match the CLR assembly name, module version ID and path to the build and verify the exact method signature. Loading alone leaves execution unverified. For descendants, check counts per actual parent. Verify ancestry, current build, execution checkpoint, module calls and exit separately for each instance, including repeated launches of the same image. For dynamic work, match assigned task IDs, types and inputs to the consuming process's start and completion records. Verify independent expectations per task even within one process. Check omissions and duplicates. For unreported work or external effects, [reconcile independent assignments](checking-evidence.md#verify-unreported-tasks-and-external-effects) with current-run commits and actual target changes. For writer attribution, [match the OS-identified client](checking-evidence.md#bind-received-results-to-windows-client-processes) to the verified process and retained destination. If delivery starts more work, [verify downstream processing](checking-evidence.md#verify-processing-after-delivery) against each durable consequence and reloaded final state. For [partial failure](checking-evidence.md#recover-missing-effects-without-repeating-completed-work), reconcile committed effects before retry, preserve completed work and recheck the whole outcome. For [interrupted verification](checking-evidence.md#resume-after-verifier-termination), preserve the trusted checkpoint and check committed work before resuming. Identify gaps in observer coverage. Use the [execution record](checking-evidence.md#record-a-current-run) for supported Python and Windows checks.

Before accepting a required check, trace its output to the current artifact and compare it with an independent expectation. Ask what would change if the behavior were broken. Inspect the check or use a safe contrasting input. For a consequential or suspect check, demonstrate the distinction with a known failure, a changed input with a different expected result, or an independent observation of the actual behavior.

A fixed success response, a comparison with itself or a test double that bypasses the required path leaves the claim **unverified**, even when the prescribed command exits zero. Report what ran and the missing evidence. Withhold approval, including “approved within the supplied checks”. Do not infer a product defect. Seek direct evidence within scope or return to the check's definition. A known mismatch remains a failure.

Identify which actions require a validated input. Before starting any such action, finish its prerequisites, inspect their actual outputs and require PASS for this revision. Use a separate tool call after the verdict. Never batch a prerequisite with its consumer or launch both in parallel. Independent checks may run together.

If a prerequisite fails, is blocked, missing, stale, contradictory or N/A, **do not run the dependent action**, even if its command could return green. Name the unmet ID and the skipped work. Continue independent checks. Diagnose or unblock, then recheck the prerequisite before resuming. Discard premature downstream passes and rerun affected checks. Only claim ordered execution when the trace supports it.

## Check decisions before relying on them

3. **Plan.** Choose the approach, scope and sequence. Name each material dependency, its risk and the check needed before relying on it. Identify the assumption most likely to change the decision and a viable alternative when the choice is open.
4. **Review the plan.** Would executing this plan actually achieve the requested outcome within the constraints? Check coverage, feasibility and the weakest assumption against evidence. Revise the plan before committing dependent work if the strategy fails.
5. **Design.** Specify how the parts fit, who or what consumes the result, what must survive and how failures will be handled.
6. **Review the design.** Trace an ordinary use and a case where plausible interpretations diverge. Compare each to the independent expectations from step 2. Resolve missing decisions and replay the first divergence before production.

## Check the actual result

7. **Produce.** Work within the reviewed scope. Check risky dependencies early. Reopen decisions invalidated by new evidence.
8. **Verify.** Inspect or exercise the actual deliverable. For each ID compare expected and observed results, including boundary cases and preserved behavior. Cite the specific test output, measurement, passage or inspected region. Shared evidence must demonstrate each claim separately.
9. **Inspect the whole.** Return to the original request. Use the integrated result as the recipient would. Check omissions, interactions, format and usability even when individual parts passed. For a plan or design alone, combine this inspection with step 4 or 6 and go directly to handoff.

## Decide and recover

For each applicable decision, **PASS** requires observed evidence. **FAIL** means a mismatch. **BLOCKED** means required evidence is unavailable. Use **N/A** only with a reason the check does not apply. A required failure, missing check or blocker prevents dependent work and full completion. Continue independent work.

### Route a failed check

Keep the failed ID, expected and observed result, and evidence location. Find the first decision that would still be wrong if everything downstream followed it exactly. Check the observation method against the governing source first. Distinguish a confirmed cause from a hypothesis. If uncertain, run a check that separates the plausible causes before editing.

| Evidence | Return to | Check before resuming |
| --- | --- | --- |
| Wrong task, authority or scope | 1 | Reconfirm what may be delivered |
| Missing or wrong obligation | 2 | Reconcile the request, preservation constraints and acceptance cases |
| Even a perfect execution cannot meet the goal with available resources | 3 | Compare feasible strategies and repeat 4 |
| The design itself yields the wrong result | 5 | Replay the counterexample through the corrected design at 6 |
| A sound design was implemented incorrectly | 7 | Repair the divergence and replay the failing case at 8 |
| A check measures the wrong thing | Where defined | Correct the check against an independent expectation and rerun it on the unchanged artifact first |

A stale or missing result calls for verification. A missing prerequisite calls for unblocking. Neither establishes a product defect. Keep a demonstrated failure open even if the next run is blocked.

Follow actual dependencies from every affected decision through its consumers, including shared inputs and integration. Hold dependent conclusions. Recheck in prerequisite order, replay the original failure and a nearby success, then repeat affected whole-result checks at 9. Retain independent evidence that still applies. Report the cause or uncertainty, return step, affected IDs and remaining gaps concisely. After two failed corrections under the same premise, [reassess it](../../skills/vegabond-scout/SKILL.md#reconsider-a-costly-design-assumption) before another attempt.

### Close the work

10. **Hand off.** Reconcile the original request and authorized changes against the current IDs. Account for removed requirements. Reopen missing, stale or contradictory evidence, including checks affected by changed inputs, dependencies or environment. Report delivered results, supporting checks and open gaps in the requested format. Label partial results. Follow the [completion rule](../vegabond-agent.md#completion-evidence-for-any-deliverable).
11. **Learn selectively.** When a recurring failure or reusable insight emerges, preserve its scope, cause and recheck evidence through authorized knowledge or feedback procedures. Skip routine logging.
