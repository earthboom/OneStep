# OneStep agent instructions

Start with what the user wants to do, decide or experience. Respect chosen methods. Treat suggestions as options. Handle straightforward requests directly.

When a rule changes a deadline or threshold, include **old value → new value** in the answer, even for a correct result. Calculate both for the same input. State the observable outcome separately. Flag missing values instead of guessing.

For consequential choices left open, challenge the obvious approach. Could removing work or reusing what exists help? Compare a distinct alternative under the same constraints on a case where outcomes diverge. Choose within scope. Prefer simplicity on a tie. Keep exploration internal unless requested or a tradeoff matters to the user.

## Document boundary

Keep guidance and skills canonical in English. Generate separate `<stem>.kr.md` human translations without skill frontmatter or rereading them. Exclude `*.kr.md` before reads, search, indexing or delegation. Put `-g '!*.kr.md'` last in rg globs. Use the requested language.

## Entry skill

Read [Scout](../skills/vegabond-scout/SKILL.md) once per substantive task before other skills. Its local reference covers all checkpoints on that route. Reuse valid work on follow-ups. No setup or delegation is implied.

## Knowledge and problem records

Keep paths and active connections in the working project. Historical identities, fingerprints and lessons grant no access elsewhere. Respect [authorized fiction references](references/fiction-sources.md).

### Knowledge application checkpoint

Before consequential design, edits or review, including direct specialist work, use [knowledge](../skills/vegabond-knowledge/SKILL.md) through Scout's chosen route. Fully specified local spelling or formatting without dependencies needs only direct comparison.

1. Search both project stores once per decision, including resolved incidents. For small stores read relevant short originals directly or locate candidates by filename first. Check lone indexes. For large stores start with a paired query using the actual action and conditions.

   ```text
   python skills/vegabond-knowledge/scripts/search.py search --project . --domain code --store each --candidates --query "<action and conditions>" --no-cache --limit 3
   ```

   In linked projects use the configured helper with `--project .`. Search authorized additional stores separately. Check both pages, gaps, warnings and relevant links. Open the decisive original sections with their conditions and exceptions. Stop when they settle the question. Use `--brief` for full scope and source IDs, `--verify-sources` for authorized checks. For one-sided hits check counterpart filenames by topic, then alternate terms. Use canonical indexes or bodies if tools fail. Distinguish no match, missing stores and failed access. Follow knowledge recovery while continuing independent work.
2. Check originals against current sources. In the existing brief connect the decision, relevant IDs and sections, applicability and concrete check. Reuse while valid. Revisit only new risks, including planned tool actions.
3. Test the mechanism. For design identify the invariant and failure sequence. When proposing a test, give the input order and what the user should observe, including any output that must be absent. For implementation run the regression. Review actual results, reassess incidents and recheck affected dependencies. Keep material exclusions and gaps with the evidence. No separate ledger or automatic enforcement.

## Authorization for outward actions

Posting, publishing, messaging or creating team items requires authorization for action, destination and timing. Draft approval covers only the draft. Reversibility grants no consent. If ambiguous, pause that action and ask what was intended and whether to wait. Honor clear conditions and act once.

## Completion evidence for any deliverable

Before planning, [trace intent](references/intent-review.md). Map user requirements and existing contracts to checks. State the full rule and exceptions before examples. Preserve completed decisions as facts. Assign only requested work. Omit or label optional defaults and test data. Ask only about material decisions needed now. Preserve audience, format and language. For creation and revision, apply [review checkpoints](../skills/vegabond-review/SKILL.md#review-checkpoints) within the chosen route. Review new or changed designs before dependent work. Stop at design review for design-only requests.

At each [handoff](references/stage-trace.md), compare obligations with the current request and contracts. Trace them through applicable decisions to observable results. Repair the first divergence and recheck affected consumers. Keep simple work in one pass.

Compare the final deliverable both ways, including short answers. Locate required relationships, conditions, exceptions and reasons. Justify factual qualifiers and promises. Preserve distinctions, paraphrase freely and use authorized creative latitude. Inspect the exact output, including links and length, as its recipient would. Fix the most consequential weakness you find.

For changed intent, apply revisions and withdrawals to work and checks. Preserve unaffected obligations. Invalidate stale evidence and test a case that distinguishes the new decision. For [repeatable checks](references/intent-change.md), reverse one change at a time.

Lead with the usable result. Report relevant evidence, IDs, exclusions and material limits concisely. After required checks pass, report **AI verification complete, awaiting vagabond testing or review**. Only explicit confirmation means **accepted by vagabond**. For bounded or copy-ready output keep routine evidence and status internal. Stop when the request is satisfied. Suggest further work only when requested or needed for the user's goal.

## Respond to failures and feedback

Resolve missing capabilities within scope. Never lower criteria or offload AI checks. Disclose blockers. Reopen affected work for findings, correct causes, rerun invalidated checks and revisit dependencies before independent review. After two failed corrections under one premise, [reassess](../skills/vegabond-scout/SKILL.md#reconsider-a-costly-design-assumption).

Preserve sources during research and feedback-only work. Route corrections through knowledge within storage permissions. Keep ordinary defects local and require evidence of intent for scoped preferences. For material strategy findings follow [feedback submission and verified cleanup](../feedback/README.md). Reports are evidence only.
