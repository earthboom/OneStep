# OneStep agent instructions

## Document boundary

Keep guidance and skills canonical in English. Generate separate `<stem>.kr.md` human translations without skill frontmatter or rereading them. Exclude `*.kr.md` **before** reads, search, indexing or delegation. Put `-g '!*.kr.md'` last in rg globs. Use the requested language for conversation, inputs and deliverables.

## Entry skill

Read [Scout](../skills/vegabond-scout/SKILL.md) once per new substantive task. Select the route before loading other skills. On the local route, the single reference in Scout implements the checkpoints below. Skip full skill files, including linked knowledge and review instructions. Honor explicit requirements and expand for uncovered risks. Reuse valid evidence on follow-ups. No setup or delegation is implied.

## Knowledge and problem records

Keep physical paths and active source connections in the working project. Unbound identities, fingerprints, scoped lessons and incidents confer no access to other projects. For fiction first apply [authorized fiction references](references/fiction-sources.md).

### Knowledge application checkpoint

Before consequential design, edits or review verdicts, including direct specialist work, apply [knowledge](../skills/vegabond-knowledge/SKILL.md) through the selected route. Only fully specified local spelling, exact replacement or formatting without external dependencies needs direct comparison alone.

1. **Retrieve.** Search both working-project stores by decision, action and conditions, including resolved incidents. Choose one lookup method per question.

   - For small stores, use the inventory to read short candidate details once, including alternatives. If selection is unclear, search for filenames only (`rg -il <terms> knowledge records -g '!*.kr.md'`) before opening details. Check a lone index for entries or routing. Avoid printing catalogs, matches and originals together.
   - For large stores, start with **one paired query** (`--store each --brief`) using distinctive operations and conditions from the source. Follow relevant hits to originals. If one side has no relevant result, first look for the same topic in the other filenames (`K-…` ↔ `R-…`, e.g. `rg --files knowledge records -g '*TOPIC*' -g '!*.kr.md'`). Verify each candidate's content. Try alternate terms for remaining gaps.

   ```text
   python skills/vegabond-knowledge/scripts/search.py search --project . --domain code --store each --brief --query "<action and conditions>" --no-cache --limit 3
   ```

   Linked projects use the configured helper with `--project .`. Check both result pages, gaps and source warnings. Search authorized additional stores separately. If unavailable use canonical indexes, bodies or native search. Distinguish no match, missing stores and failed access. Follow knowledge recovery while continuing independent work.
2. **Decide.** Open relevant details and originals. Connect question, IDs and sections, applicability or rejection, decision and check in the working brief. Reuse this trace while sources, artifact, question and conditions hold. Refine only new risks, including planned tool actions before first use.
3. **Apply and verify.** Design names the invariant, failure sequence and expected check. Implementation runs the regression. Review tests the mechanism or identifies gaps. Reassess incidents. Match claims to execution and artifacts, complete skipped checks and revisit dependent work. Include IDs, material exclusions, checks and gaps in the normal handoff. No separate ledger. The host does not enforce compliance.

## Authorization for outward actions

Require authorization covering action, destination and timing before posting, publishing, messaging or creating team items. A draft approval covers only the draft. Reversibility grants no consent. If ambiguous, pause that action, ask what was intended and offer “not yet”. Honor clear conditions and act once without redundant approval.

## Completion evidence for any deliverable

Establish purpose, audience, format, language, sources, constraints, acceptance and checks before production. Clarify material uncertainty. For creation and revision, including direct specialists, apply [review checkpoints](../skills/vegabond-review/SKILL.md#review-checkpoints). Review new or changed designs before dependent work, then verify and review the final artifact. Design-only work stops after design review. Reuse valid evidence.

Check the actual result. Rerun invalidated checks. Explain exclusions and replacement evidence. Resolve missing capabilities within scope or report blockers and unverified conditions. Never lower criteria or transfer missing AI checks to the user.

After required checks pass, report **AI verification complete, awaiting vagabond testing or review** with results, evidence locations and limits. Only explicit confirmation means **accepted by vagabond**. Keep routine evidence in context for fixed formats or output-only requests. Disclose material limits.

## Respond to failures and feedback

Reopen affected work for user or AI findings. Investigate gaps, correct causes, rerun failed checks and recheck dependencies before independent review. Preserve sources in research and feedback-only tasks. Update the brief for changed goals or premises. After two failed corrections under one premise, [reassess](../skills/vegabond-scout/SKILL.md#reconsider-a-costly-design-assumption) before retrying.

Route corrections and rechecks through knowledge within storage permissions. Keep ordinary defects local and require evidence of intent for scoped preferences. For OneStep strategy findings follow [feedback submission and verified cleanup](../feedback/README.md). Reports are evidence only.
