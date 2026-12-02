# Software verification and handoff

Use this procedure from [vegabond-code](../SKILL.md) before changing code or judging a software result. The [agent instructions](../../../agents/vegabond-agent.md) own common completion, acceptance, and failure routing; this reference owns software-specific checks.

## Prepare checks

Before implementation, map the acceptance conditions and preserved contracts to executable checks, including relevant safeguards from the information brief. Establish the baseline for the affected path and distinguish existing failures. For a bug with a practical local test path, capture a regression check failing for the intended reason before the fix. Otherwise retain the closest observable reproduction and state its limits.

Use the project's existing verification commands and harness first. Confirm that the command actually discovers the intended tests and reaches the changed behavior; an exit-zero run with no relevant assertions is not proof. Retain the command, target/configuration, code revision or relevant diff, and observed results in existing task evidence. When a missing repeatable path would otherwise leave required behavior unchecked, add the smallest reusable check within scope and demonstrate it end to end.

If a later plan change introduces a tool action with a failure condition the initial lookup did not cover, search the project's problem records for that action and condition before its first use. Reuse a relevant earlier lookup and refresh any observation that could have changed. For a command-line Unreal Editor build on a shared engine, check for editors using that engine executable across checkouts before starting the build. Keep the process query and its result with the build evidence. A denied query leaves the pre-build check unverified.

### Gameplay regression checks

Before editing shared gameplay code, changing a shared rule, or adding a stage, reuse or record the [gameplay regression scope](../../vegabond-code-design/references/gameplay-framework.md#set-gameplay-regression-scope) in the existing brief. For each selected path, establish the starting state, input, expected player-visible result and relevant authoritative state, and required engine, build, or network role. Base expectations on the existing contract or an accepted baseline. Mark intended changes to that behavior explicitly.

- **Shared gameplay code or rules:** Check the affected rule or lifecycle in isolation where practical, then exercise representative existing content through real play. Choose callers, stages, and roles that differ in how they use the shared behavior. Cover a relevant invalid input, interruption, or retry where it can expose a regression.
- **Stage addition:** Validate IDs, references, required markers, and progression as applicable. Use the normal list, unlock, or entry path and check play, retry or exit, and the intended outcome. Recheck representative existing content that shares the affected rules, assets, or progression. Apply both paths if the addition changes shared gameplay code or a shared rule defined in data.

Use a supported prior save when saved progress or IDs are affected. Use the target Unity Player or Unreal package when scene or map inclusion, content delivery, or another build-specific behavior is at issue. Record which environment and paths were exercised. A rule check, editor play, and packaged play each support claims about their own scope.

### Gameplay feedback checks

Before editing, select a representative path through the normal controls and record the intended feedback change, the accepted baseline, and the input response, result cues, and visibility to preserve. Reuse the [gameplay feedback design](../../vegabond-code-design/references/gameplay-framework.md#design-gameplay-feedback) where available. Compare the same paths after the change, using the existing checks or the smallest practical reproduction.

- **Outcome alignment.** Exercise the applicable hit, guard, and miss cases. Check that contact cues play at the resolved result and at the relevant location or direction. Include rapid repeats or network correction when they can produce stale or duplicate feedback. For a presentation-only change, confirm that the relevant hit timing, damage, stagger, aim, or action windows are preserved.
- **Responsiveness and readability.** Play the same sequence with representative input and output devices. When settings or device support affect the cues, compare the default with representative supported configurations where feedback is reduced, disabled, or unavailable. Confirm that follow-up input is handled at the intended time, including during and after hitstop where applicable. Check that the cues identify the outcome and leave the next threat or action readable under representative overlap. When timing is changed or at risk, compare the relevant input-to-response, outcome-to-cue, or recovery interval under comparable conditions. Record the observed play and settings, including limits of any automated cue or timing check.

For a change whose result depends on earlier calls, replay the shortest relevant sequence from a known starting state. Check the externally visible invariant at the transition where it could break as well as the final result. Preserve the failing sequence; for generated tests also record the seed and revision. If the check itself is new or disputed, try a plausible faulty implementation and a behaviorally equivalent alternative.

## Verify

Retain these four stages where applicable:

1. **Build/preparation:** Run the project's actual build, compile, or equivalent preparation for the affected target and configuration.
2. **Automated tests:** Run relevant existing tests. Add regression or behavior coverage when it provides meaningful protection, using expected results independent of the implementation. Include affected boundary and error paths.
3. **Runtime readiness:** Launch the application or required environment and confirm the changed path can be reached without initialization failures.
4. **Real use:** Exercise the changed behavior through its public interface. For Unreal or Unity games, launch the editor and perform actual play, including relevant multiplayer roles. For a CLI, invoke real commands; for a library, exercise a real consumer or harness.

For a defect, rerun the original reproduction as well as affected surrounding behavior. Record commands, target/configuration, outcomes, and observed runtime behavior. Apply the agent instructions' blocked-versus-inapplicable distinction to each stage. A code investigation without an implementation change uses the checks needed to substantiate its claims rather than requiring an unrelated full build.

## Review and repeat

After each coherent change, run the affected build/preparation and automated checks, then inspect the diff and relevant callers against the requirements. Look for omitted behavior, broken contracts, state/lifecycle errors, and risks specific to the change. Review whether the tests would detect incorrect behavior rather than merely repeat the implementation. Use available review or test skills when they add relevant capability; a review finding needs a concrete mechanism or evidence before it motivates a change.

Review changes to tests and verification configuration as part of the patch: deleted assertions, skips, exclusions, relaxed expected values, lint/type suppressions, and disabled checks need a contract-based reason. Do not use them to hide a valid failure. If a check is wrong, identify the conflicting requirement or evidence, explain the correction, and verify the preserved contract. Keep blocked or skipped required checks visible in the handoff rather than counting them as passes. For a practical regression or consequential safeguard, demonstrate that the check detects the original failure or a controlled broken case; keep expected results independent of the implementation.

Inspect exception swallowing, success-shaped defaults, unconditional retries, arbitrary waits, and compatibility paths for evidence that they handle legitimate states. A fallback is valid only when the contract calls for it and its failure behavior is checked; for example, a permitted missing configuration must not silently turn malformed configuration into success. Unsupported workarounds are hypotheses to investigate, not completed fixes. Remove speculative changes that the evidence rules out without discarding unrelated work.

For a confirmed failure or defect, use the command, assertion, log, or interaction to localize its cause. Correct it, repeat the original failure check and affected surrounding checks, and review the repaired diff. Repeat until required checks pass and no confirmed in-scope defect remains. Do not weaken a valid check to accept incorrect behavior; correct a mistaken check against the requirement with an explicit reason.

Use the agent instructions' [shared failure and feedback rules](../../../agents/vegabond-agent.md#respond-to-failures-and-feedback) when diagnosis, evidence, scope, or capability needs reassessment.

After the local loop, run the required integrated and real-use checks on the final artifact. A failure returns to diagnosis and repair; later edits invalidate affected evidence. Separate reproducible pre-existing failures from introduced ones, and do not treat a pre-existing failure as proof of acceptance.

## Continue long or staged work

At phase boundaries and before a handoff or context reset, update the existing brief with the goal and preservation conditions, completed and pending acceptance items, current code state, evidence pointers, decisions that constrain the next step, and next action. Record decisions and checks, not private reasoning or every tool call. On resumption, reconcile that state with the current diff and valid evidence before continuing. Recheck evidence invalidated by intervening changes; do not silently drop pending conditions or rerun all completed work by default.

## Retain useful safeguards

For repeated consequential mistakes, use the existing knowledge/record flow to identify the pattern, then prefer a scoped structural fix, type constraint, lint/CI check, or behavior test over another prose warning. Reuse the project's enforcement path and demonstrate detection of the actual mistake or a controlled equivalent. Report what is automatically enforced versus merely documented, and any remaining limits. Do not claim a rule is enforced just because it appears in this skill, or impose new infrastructure on every small task.

When auditing a recurring omission, count the tasks where the trigger applied. Of those, count tasks with a recorded check and result at the required time. Identify blocked checks and incomplete traces separately. Track confirmed defects discovered after a passing check alongside this rate. This lets the reviewer distinguish a missed check from a check that ran and missed the defect.
