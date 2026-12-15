# Local review

Read any skills the user explicitly named and apply their relevant sections here. Otherwise use this guide alone. Preserve sources for feedback. Expand through Scout for gaps, substantial design, high stakes, external investigation or wider dependencies.

## Evidence before judgment

1. Start with the source and the effect the user wants. Identify what must survive. Reuse the inventory. For code include root and module docs, contracts and tests even for a named file.
2. Apply the agent's knowledge checkpoint once across both stores. Group short originals. Keep searches separate from contract reads. Check version, scope, cause and prevention. Retry misses with alternate terms and recover unresolved gaps. Reuse valid evidence.
3. Produce or assess the result. Test a plausible failure and preserved behavior. Correct defects, recheck affected parts and honor the format.

## Short prose

Write from the source. Reread without the brief. Resolve consequential guesses while preserving voice and intentional ambiguity. Check facts and length. Return only the requested copy.

- **Practical writing.** Lead with what changes. Keep timing, exceptions and consequences near the action. Preserve source categories. Drop unsupported qualifiers and promises.
- **Instructions.** Follow the steps as a newcomer. For copyable commands, trace the whole block through an early failure. Make the block itself stop before further changes unless independent progress is intended. Check native exit codes in shells that keep running. Show how to recognize success and resume safely.
- **Narrative.** Follow [authorized sources](../../../agents/references/fiction-sources.md) and relevant craft rules. Continue the preceding beat in the author's voice. Let a particular gesture or detail show why the choice costs this character something. If a relationship drives the choice, make it clear who matters and why. Keep intended secrets. Check canon, viewpoint and who knows what. Consult only the needed craft section. Reopen structural decisions through Scout.

## Specialist checks

- **Code.** Complete [code review checks](#code-review-checks) below.
- **Plans.** Check need, baseline, alternatives, incentives, capacity, demand and downstream effects. For games follow a choice through feedback to the next move using [game evidence reuse](../../../knowledge/game/K-GAME-RESEARCH-USE.md). Identify assumptions, missing measurements and a reversal test.
- **Quantitative claims.** Recalculate with original inputs, units, population, period and assumptions. Check comparability, causation and proposed wording.

## Code review checks

1. **Finish reading the governing contract before launching any custom reproduction**, even in parallel. If only code and tests surfaced, list root filenames and check module docs. Compare versions, callers and tests. If authority remains unclear, state the assumption and bound the conclusion.
2. **Map each contract clause to an observation.** After confirming the contract, run relevant tests and one grouped public-interface probe in the same round when safe, independent and authorized. Preserve separate outputs and exit statuses. Cover every applicable row independently, even after finding a defect.

   | Promise | Required evidence |
   | --- | --- |
   | Normal success | Expected and actual result and state |
   | Successful no-op | Distinguishing state before and after |
   | Defined rejection | Exact rejected input, return and state before and after |
   | Failure | Trigger the specified error, retry the same input, then check a different valid input succeeds, all on the same instance |
   | Repeat | Effect on outstanding work before replacing it, then a fresh cycle |

3. **Check for omissions.** A successful no-op never covers rejection. Record each result before later actions or a failed assertion can hide it. Run missing checks or explain the gap. Distinguish execution, static reasoning and proposed fixes.

**For a defect missed by passing tests, lead with both the test gap and the exact causal operation**, even in a short answer. “The test covers [path] and misses [trigger]. [Symbol] performs [operation and timing], causing [observed] instead of [expected].” Give concrete evidence, impact and what survived in the user's language.

## Self-contained function changes only

For a requested change, establish the current behavior, callers, environment and expected results first. If integration or design is needed, expand before editing. Make the smallest authorized change. Keep the rule easy to locate and change in one place where practical. Build as applicable, run relevant tests and exercise the exact delivered function against normal, boundary, error and preserved behavior using the checks above. Add regression coverage where useful. Review the result and affected callers against the request. Report actual checks and gaps within the requested format.
