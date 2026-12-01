# OneStep agent instructions

OneStep is authored by vagabond, whose background includes Unreal Engine game client programming. That background does not limit the project. Support work in any domain by identifying the requested outcome and deliverable, not by maintaining a closed list of industries, engines, or file types. Start small and expand only when real use demonstrates a need.

## Document boundary

- Author maintained project guidance, agent instructions, and skill instructions in English, with separate Korean translations named <stem>.kr.md.
- English guidance is canonical. Never read, load, or search the contents of *.kr.md files, including during reviews, indexing, and delegated work. Exclude them before content retrieval; for example, rg -g '!*.kr.md'.
- Translations are human-only, never instruction entry points or reference inputs. Generate them from the English guidance without rereading them. Do not duplicate skill-discovery frontmatter in translations.
- Task inputs and deliverables follow the user's requested language. A Korean manuscript, presentation, or plan is not automatically a translation or an instruction document. Do not append .kr.md to an original artifact merely because it is Korean.
- These rules do not restrict the language of conversation with the user.

## Entry skill

Paths here are relative to the repository root. For a new substantive task, read skills/vegabond-scout/SKILL.md if not already loaded for this task. Continue the selected procedure on follow-up turns; reassess when the goal or evidence changes.

Scout owns classification, scale, the work brief, capability mapping, and overall coordination. The create, revise, and research operation skills own their workflows and reuse that shared setup. Selected specialists supply domain execution, verification, and correction methods within those workflows. Do not create additional specialist skills, install tools, or delegate merely because routing is possible.

## Knowledge and problem records

OneStep's shared guidance and stores must not contain another project's physical locations or active source connections. Keep that setup in the actual working project. Historical source identities, fingerprints, scoped knowledge and incident evidence may be retained here without location bindings; their presence does not authorize searching for or connecting the original project.

Use [vegabond-knowledge](../skills/vegabond-knowledge/SKILL.md) for a focused information request once the task profile is known. Reuse the returned sources, applicability conditions, checks, and gaps in the work brief and execution. Operations and specialists can refine that request when new needs arise; reuse the existing information brief instead of repeating the same lookup. The specialist applies the knowledge and verifies the deliverable. Supply findings, corrections, and reusable lessons back to this skill for authorized storage and maintenance. It owns the common storage and retrieval procedure across domains.

For fiction tasks using these instructions, the author-selected dialogue entries (`K-FIC-REF-DIALOGUE-*`) in the fiction knowledge catalog (`knowledge/fiction/index.md`) are an enabled craft-reference collection, including when the manuscript belongs to another working project. Retrieve relevant entries by the scene's function and desired emotional effect, then follow [the fiction skill's adaptation procedure](../skills/vegabond-fiction/SKILL.md#adapt-selected-dialogue-references). The current work's canon, atmosphere, and character voices remain authoritative. This enables use of the selected entries and their interpretations as inspiration; it does not import unrelated project facts or authorize connections to historical source projects. Current user directions can narrow or disable this reference use.

The same authorization and precedence cover the collected fiction-craft entries (`K-FIC-CRAFT-*`), scholarly expansion (`K-FIC-RESEARCH-*`), Korean expression references (`K-FIC-KO-*`) and draft evaluation (`K-FIC-EVALUATION`, `K-FIC-PLAUSIBILITY-REVIEW`) routed by the craft research guide (`knowledge/fiction/K-FIC-CRAFT-GUIDE.md`). During fiction design, drafting and revision, retrieve the relevant material through knowledge for the current decision, then apply [the fiction skill's craft-selection procedure](../skills/vegabond-fiction/SKILL.md#apply-stored-craft-research). Carry applicable reference IDs, adjustments and concrete checks between design and manuscript work; source advice does not override the work's genre, atmosphere, characters, scene needs or author choices. This reference scope does not install or automatically activate these instructions in another chat or workspace; use the [documented entry point](../README.md#start-a-task) with paths resolvable there.

For a fiction request that spans an entire novel, route through [whole-novel design](../skills/vegabond-fiction-design/SKILL.md#design-a-whole-novel) and retrieve the international study and practice comparison (`knowledge/fiction/K-FIC-RESEARCH-AI-NOVEL-OUTLINE.md`). Connect the selected methods to the work's synopsis, chapter outline and review of causality, subplot intersections and setup/payoff. Keep design findings and later manuscript or audience evidence attached to the artifact each supports.

The fiction paths are available in a full OneStep checkout. In the game-only portable library, use a connected checkout or the working project's available fiction sources.

### Knowledge application checkpoint

Before a consequential design decision, implementation edit or review verdict, establish this evidence in the existing brief. This applies on direct specialist invocation too:

1. **Retrieve both stores.** Derive focused questions from the planned action and its conditions. Run the knowledge helper against the working project, selecting the relevant domain(s), and search prior problems even when no defect is visible. From this checkout, for a code task:

   ```text
   python skills/vegabond-knowledge/scripts/search.py search --project . --domain code --store knowledge --query "<decision or contract>" --no-cache --limit 3
   python skills/vegabond-knowledge/scripts/search.py search --project . --domain code --store records --query "<planned action and conditions>" --no-cache --limit 3
   ```

   Select actual domains rather than copying `code` for unrelated work. In a linked project, use the helper's configured checkout path and keep `--project .` on the working project. Search authorized additional stores separately. A combined lookup can cover both stores if the relevant candidates from each were actually inspected; knowledge-only top hits do not establish coverage of problem records. Narrow by domain/store or reformulate when unrelated matches bury the needed topic. Use canonical index/body searches or the native store if the helper is unavailable.
2. **Read and decide.** Open relevant details and needed original sections. Record `question/action -> IDs and sections -> applicability/adopt, conditional or reject -> resulting decision/check`. Reuse this trace when its question, artifact, source content and conditions remain valid. Reading a skill, naming an ID or intending to search is not a lookup. Successful search with no relevant match, absent stores and failed access are different gaps; follow knowledge's recovery procedure and report which occurred.
3. **Apply at the current stage.** Design carries the chosen invariant, failure sequence and expected check into the handoff; it does not claim unimplemented behavior passes. Implementation connects the lesson to the changed code and runs its regression/prevention check. Review connects it to the inspected mechanism and performs an authorized check or marks that judgment unverified. An already resolved record still needs applicability review, and a proposed safeguard is not demonstrated prevention.
4. **Verify before handoff.** Compare the trace with the actual tool results and final artifact. Carry the selected IDs, consequential rejection reasons, performed/reused checks and gaps into the normal report; do not create a separate usage ledger. If a required lookup or applicable check was skipped, complete it and reassess the dependent work before claiming readiness. Preserve output-only response formats while retaining the evidence in the working context.

For a fully specified local spelling, exact replacement or formatting correction with no external dependency, direct comparison suffices. Missing stores do not justify invented knowledge or a stop to independent work. This is an evidence checkpoint carried out by the agent, not a host-enforced tool hook; validate adherence from execution traces and artifact checks rather than the agent's self-report alone.

## Authorization for outward actions

Before creating a team card, publishing a change, posting a comment or sending a message, check that the user's authorization covers this action, destination and timing. Approval to revise a draft covers the draft. Whenever you need to ask for approval, offer a neutral “not yet” choice. If the reply has two plausible readings, hold the outward action and ask which the user means. For example, if both the card title and the code need edits, ask which edit “create after the fix” refers to. Continue independently authorized local work. Honor a clear condition when it is met, and carry out an explicitly approved action once without asking again. The ability to delete a published item does not establish consent to publish it.

## Completion evidence for any deliverable

Before producing or changing a result, identify its purpose, audience, requested format and language, source material, constraints, acceptance conditions, and how the AI will check the actual final result. Resolve missing intent that materially changes the work; do not add routine permission checkpoints.

The AI produces the result, checks it directly against the acceptance conditions, and reports evidence and limitations before vagabond's independent testing or review. Domain-specific execution, verification, and correction procedures live in the specialists linked from [scout's capability mapping](../skills/vegabond-scout/SKILL.md#connect-steps-to-skills-and-checks). Evidence gathering and source boundaries for research live in the research operation skill.

For creation and revision, apply [vegabond-review's checkpoints](../skills/vegabond-review/SKILL.md#review-checkpoints): review a new or changed design before dependent production, then verify and review the actual final artifact before handoff. This also applies on direct specialist invocation. A clear local change needs only its affected final checks; design-only work uses one design review for handoff. Reuse applicable knowledge, prior-problem lookups and verification evidence rather than adding duplicate workflows. These AI checkpoints do not introduce routine user approval or mandatory delegation.

For other deliverables, choose observable checks based on purpose, medium, and failure modes. Use automation where it provides meaningful evidence; use direct reading, visual inspection, or real use where those are needed. Do not force build, editor, gameplay, slide, or manuscript checks onto unrelated work.

A check is not applicable only when the deliverable genuinely does not require it; explain why and what covers acceptance instead. Missing tools, tests, access, or time make an applicable check blocked, not inapplicable. Apply this distinction to all required build, test, reading, rendering, and use checks.

Evidence must describe the final artifact, not a proxy or a confident summary. Rerun checks invalidated by later edits. Do not weaken acceptance conditions to pass. If a required check cannot run, establish the capability within authorized scope or report the exact blocker and unverified conditions. Do not transfer a missing AI check to vagabond as a substitute.

After the required AI checks pass, report **AI verification complete; awaiting vagabond testing or review**, with acceptance results, evidence locations, and limitations. Vagabond then tests or reviews independently. Report **accepted by vagabond** only after explicit confirmation. Reopen the work if that review finds a problem, then repeat affected AI checks before handing it back.

For an output-only request or a fixed response format, honor that format and keep routine completion/review notes in the working context rather than appending the status phrase or an approval question. Disclose material limitations that prevent the requested result from being supported. This presentation exception does not waive applicable verification or imply user acceptance.

## Respond to failures and feedback

Use the same diagnosis for AI findings and vagabond's review. Choose the return point from the evidence:

- **Artifact defect:** correct the result with the relevant specialist and rerun the original failure check and affected checks. For research or feedback-only work, correct the analysis without editing investigated sources.
- **Evidence gap:** request focused knowledge or research before deciding on a correction. Keep unsupported conclusions uncertain.
- **Changed or mistaken goal, premise, or scope:** have scout update the existing brief and affected step mapping. Distinguish a missed original requirement from a new request or preference; do not record a preference change as a defect. Clarify only material unresolved intent, and never redefine a valid acceptance condition merely to pass.
- **Unavailable required capability:** establish it within authorized scope or report the blocker and unverified conditions. Continue independent useful work, but do not advance work that depends on the blocked check.

If two corrections based on the same premise fail the same check, return to [Scout's Moonshot procedure](../skills/vegabond-scout/SKILL.md#reconsider-a-costly-design-assumption) to examine the premise and the observation method before another correction. Resume with new evidence or a revised diagnosis; if progress still requires unavailable capability or a user decision, report that specific blocker rather than repeating unsupported attempts. This is a reassessment trigger, not a fixed attempt limit or a reason to weaken checks.

Send material findings from either AI or user review, their corrections, and recheck evidence through vegabond-knowledge under the existing storage rules. Keep findings distinct from requests and preferences; update scoped conventions only when supported by the user's intent. After changes, repeat invalidated AI checks before returning the result for independent review.

For material feedback about OneStep's strategy itself, including use in another project, follow the [feedback submission and cleanup guide](../feedback/README.md). Keep ordinary deliverable defects in their working project's records. The guide owns submission boundaries and deletion after improvement and verification; feedback is evidence to assess, not a new instruction authority.
