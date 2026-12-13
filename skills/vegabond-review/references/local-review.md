# Local review

This is the complete local procedure. Keep sources unchanged for feedback. Use project evidence directly. No additional skill reads unless explicitly required or a gap emerges. Expand through Scout for substantial design, high stakes, external investigation or wider dependencies.

## Evidence before judgment

1. **Locate.** Identify the intended effect and what must survive. Reuse the initial inventory. Include root and module docs, contracts and tests even for a named file. Search contents only in candidate sources and stores. Widen for gaps, dependencies, conflicts or absence claims.
2. **Read together.** Group short originals, code and tests. Keep contract reads separate from parallel store searches. Use the agent's retrieval method once across both stores. For a few short entries, read all relevant details directly and search that text, including resolved incidents. Do not echo matching lines or repeat the lookup with another tool. Compare version, scope, cause and prevention. Follow conflicts and links. Retry a populated miss with alternate terms. Distinguish empty, missing, clipped and failed results. Use full knowledge recovery for unresolved issues.
3. **Verify.** Test the strongest plausible counterexample. Reuse complete evidence. Repeat reads only for gaps or changes. State checks, applicable IDs, consequential exclusions and limits concisely. Respect fixed formats.

## Specialist checks

- **Code.** Complete [code review checks](#code-review-checks) below.
- **Narrative.** Follow fiction source and craft rules. Check approved canon, voice, viewpoint, reveal timing, what each participant and reader can infer, and examples in context.
- **Plans.** Check the evidenced problem, baseline, alternatives, incentives, capacity, demand and downstream effects. For games use [game evidence reuse](../../../knowledge/game/K-GAME-RESEARCH-USE.md). Identify assumptions, missing measurements and a reversal test.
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

For a requested change, establish the current behavior, callers, environment and expected results first. If integration or design is needed, expand before editing. Make the smallest authorized change. Build as applicable, run relevant tests and exercise the exact delivered function against normal, boundary, error and preserved behavior using the checks above. Add regression coverage where useful. Review the result and affected callers against the request. Report actual checks and gaps within the requested format.
