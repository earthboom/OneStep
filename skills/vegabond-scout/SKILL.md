---
name: vegabond-scout
description: Use when starting substantive creation, revision, multi-step work, or research in any domain, including software, fiction, presentations, and planning, or when the user explicitly requests vegabond-scout.
---

# Vegabond Scout

Choose an operation and scale for vagabond's intended outcome, then coordinate execution through the linked operation skill. Scout owns the work brief, capability mapping, and overall progress.

## Frame and classify

Read the [English agent instructions](../../agents/vegabond-agent.md) if not already loaded. Start with the request and context already provided. Check whether plausible interpretations would change the deliverable, what must be preserved, or how success would be judged.

- **Material ambiguity:** Before investigating or doing work that depends on an interpretation, tell the user in one or two sentences what you intend to deliver, what you will preserve, and how you will check completion. For a reversible choice supported by the context, state your assumption and proceed. If the choice belongs to the user, ask one focused question in the same message and wait before doing the dependent work. For example, if a draft could be for either customers or staff: “I'll prepare a release note that preserves the confirmed changes and dates. I'll check that the reader can tell what changes for them. Is this for customers or support staff?”
- **Clear, simple request:** Do the work, check the requested change, and return the result directly. Skip a kickoff summary and confirmation. For clear, multi-step work, keep the goal, constraints and checks in the working brief and report progress at meaningful checkpoints.

Apply the same judgment when a follow-up or new evidence changes the interpretation. Reuse decisions the user has already settled. When reporting results, give the evidence or remaining gap for each material completion criterion.

For an approval reply about an outward action, apply the [shared authorization rule](../../agents/vegabond-agent.md#authorization-for-outward-actions). If the target or timing is ambiguous, offer “not yet” and resolve that point before calling the outward tool.

Identify the operation separately from domain, medium, and tools. The author's background and the examples here do not limit eligibility. Original inputs and outputs follow the requested language. Never read, search, or load *.kr.md human-only translations; exclude them from retrieval and any authorized delegated work.

Build one lightweight task profile by answering four questions:

1. **Target:** What material, artifact, behavior, or question is involved, and what result is requested? Include relevant domain, medium/format, and execution context.
2. **Intended change:** What should be added, corrected, transformed, improved, or established? Describe the specific gap between the current state and the requested outcome.
3. **Preservation conditions:** What must remain intact, such as meaning, behavior, voice, facts, format, or source material? Use the request and context; clarify material conflicts or uncertainty.
4. **Method:** What way of working can close that gap while preserving those conditions, and what capabilities and checks does it require? Choose from the actual problem and acceptance conditions rather than a domain label or file extension.

Use open descriptions; a task can involve several domains and methods. A novel-based pitch deck can need narrative analysis, slide production, and visual inspection together. Search can support any operation. Keep the profile in the brief and step mapping, without a separate file or a fixed catalog of task subtypes. Reuse it in the operation skills and refine only missing details or assumptions changed by evidence.

Apply the shared [information-needs judgment](references/information-needs.md) to derive questions from decisions, preservation conditions and actual inputs. Before drafting or editing, use [knowledge](../vegabond-knowledge/SKILL.md) to locate and read the working project's governing sources for those questions, including ordinary documents whose paths the user did not give. Carry the consulted sections, their effect on the work, checks and gaps in the existing brief. The executing specialist checks for missing questions after inspecting the actual inputs and reuses valid answers. Revisit affected judgments before consequential reliance and at handoff.

Start with the source that owns the disputed fact. Once the live caller establishes the contract, or a current governing document covers the item, revision and exception in question, **close that premise**. Give the executing specialist the source, its conclusion and the observable check. Use the confirmed fact to derive the expected output and exercise the normal entry point, including the case that could expose a wrong implementation.

At the knowledge and records checkpoint, turn the remaining uncertainty into a question a search result could answer. For example: could every test pass while an implementation treats a valid zero as missing? Search for fixtures that omit distinguishing boundary inputs. Before submitting the query, consider a hit on **each alternative term by itself**. Drop any alternative whose only contribution would be to reproduce the diagnosed symptom. If a symptom word is necessary context, require it alongside the unresolved risk; leaving it as an independent alternative lets the old question back in. Keep the confirmed values in the executable test.

Once a focused lookup has covered the relevant knowledge and records, ask what the next search could turn up that would change the choice, the direct test, or the receiving site's adoption condition. If a hit and a miss would lead to the same next action, stop searching that risk. Reuse the result (including a scoped miss) and run the comparison on project evidence. A synonym, a wider directory or another site with the same unanswered measurement is not itself a new lead. Follow a located governing source, an uninspected relevant store, conflicting evidence or a newly exposed condition when it could change the action. Keep the receiving site's missing measurement explicit and test the alternative and the case that could reverse the choice.

When carrying a pilot decision to another site, identify the difference that could reverse it and the observation that would reveal that difference. Build each shared-store query around that condition. A pending purchase explains the stakes; a supplier substituting an unqualified lot is a searchable risk. Keep words such as “procurement” or “rollout” only as qualifiers if a match must also address the specific risk. Apply this test to every independent search branch, including on retries. Compare the alternatives and the reversal case against the project evidence, then say what the receiving site must check before adopting the choice.

For a prior failure that could affect an open decision, search by the planned action and its conditions. For example, from the OneStep checkout:

```text
python skills/vegabond-knowledge/scripts/search.py search --project . --store records --query "repeated stop during audio fade" --no-cache
```

In a linked project, run from the working project, use the helper's path in the configured checkout, and keep `--project .` pointed at the working project. With a native store or a web upload, look up the action in the available records index and open the matching detail. Read its scope and recheck evidence. Carry one line into the existing brief, for example: “Can a second stop postpone restart? → R-CODE-UE-MUSIC-STOP → for a player with the same fade contract, test that a second stop preserves the original fade endpoint and restart time.” If the conditions differ, state which check or decision remains open. Run the selected check when verifying the result.

If the input settles the whole decision, work directly from it. For a one-space correction in a supplied sentence, compare the result with the original for exactly that change.

| Operation skill | Choose when |
| --- | --- |
| [vegabond-create](../vegabond-create/SKILL.md) | Producing a new artifact or capability, including one derived from existing sources. |
| [vegabond-revise](../vegabond-revise/SKILL.md) | Improving or correcting an existing artifact or behavior. |
| [vegabond-research](../vegabond-research/SKILL.md) | Answering a question or comparing options while leaving investigated sources unchanged. |

Select the primary operation from the requested outcome. Supporting research does not make a chapter or deck request research-only. A software feature uses create; a software defect uses revise with reproduction and root-cause investigation. Mixed work may combine operations in its steps.

Choose scale independently:

- **single:** a compact task that fits one execution-and-verification cycle; use this by default.
- **staged:** a named intermediate result must be checked before dependent work because of dependencies, costly unresolved assumptions, or scope that makes final-only verification inadequate. Use an appropriate operation at each milestone, then check the integrated result.

Several tools, files, ordinary steps, or long waiting times alone do not require staged work. Risk can require stronger checks without changing scale. If no concrete checkpoint is needed, start single; reassess and update the brief when new dependencies or uncertainty emerge. A full novel can be create + staged; editing one chapter can be revise + single.

For game planning or development in this store's authorized scope, apply the [game evidence reuse convention](../../knowledge/game/K-GAME-RESEARCH-USE.md). Derive retrieval from the concrete decision or symptom; carry selected knowledge IDs, applicability, adoption decisions and actual checks into this same brief. Use the technique guide when a symptom query misses, and refine with the executing specialist. Unrelated work does not require game references.

Keep the chosen operation, scale and acceptance checks in the existing working brief. For staged work, identify the intermediate result to check, what depends on it, and what would need rework if it were wrong. Use that check in the step mapping below.

### Reconsider a costly design assumption

When a choice depends on an assumption, ask what decision would change if it were false and which completed or dependent work would have to be redone. Choose the least costly action that settles that decision:

- **Proceed directly** with a specified, reversible local fix whose effects are understood. Make the change and check the affected result.
- **Check the premise first** when a caller, governing source or small example can settle it. Inspect that evidence before committing to the design or edit. Reopen a settled premise only if new evidence conflicts with it, its scope leaves a material case uncovered, or the result fails verification. A rule for the current system or a pilot at one site can settle that case while leaving a proposed rollout open.
- **Use Moonshot exploration before expanding the work** when the premise remains open, different answers would change the design, and a wrong choice would force substantial rework or be hard to reverse. Name the affected work (for example, migrated callers or later chapters). Task size alone does not trigger exploration.

Also reopen the premise and the observation method if two corrections under the same premise fail the same check. For the full method consult [Moonshot exploration](../../knowledge/planning/K-PLAN-MOONSHOT.md) and [experiment selection](../../knowledge/planning/K-PLAN-EXPERIMENT-DECISION.md) when available. In a limited kit, use the procedure here with the working project's evidence.

In the existing brief, name the outcome to preserve, the assumption in doubt and an observation that would distinguish the current approach from a structurally different alternative. The specialist checks the smallest representative case within scope, including an exception that could reverse the choice. When the goal concerns a reader's or user's overall judgment, elicit that judgment in their own words before prompting them about individual details. Score the overall judgment separately from recall or understanding of a detail. Use the existing design or final review to decide whether to adopt, narrow or drop the alternative, or report which evidence is still missing. Stop exploring once further evidence would leave the decision unchanged. A single agent can compare alternatives; use independent reviewers only when authorized and their different observations could affect the decision.

For a coding investigation, first ask whether one caller inspection or one execution of a reference behavior settles the decision. When independent evidence remains in different sources and could change a costly choice, an authorized investigator can examine the outstanding source without seeing the preferred solution. Verify the returned observation and record the decision it changed; stop if the direct observation already settles it.

## Connect steps to skills and checks

For each planned step, identify the needed capability, an available skill or direct tool, and the expected result with its check. For single work, keep the mapping inline; for staged work, use a short list or this table:

| Step | Available skill or direct tool | Expected result and check |
| --- | --- | --- |
| Describe the step. | Use an advertised name, or name the direct tool. | State what it produces and the evidence that checks it. |

Use these local specialists when their methods are needed:

| Specialist | Relevant work |
| --- | --- |
| [vegabond-code](../vegabond-code/SKILL.md) | Software implementation, defects, system design, refactoring, and code investigation. |
| [vegabond-fiction](../vegabond-fiction/SKILL.md) | Fiction development, drafting, critique, and continuity. |
| [vegabond-document](../vegabond-document/SKILL.md) | Job application writing and review, including résumés, career and experience statements, application forms, self-introductions, cover letters, and motivation. |
| [vegabond-legal](../vegabond-legal/SKILL.md) | Questions and document reviews involving Republic of Korea law, including civil, labor, tax, property, criminal, traffic, administrative, and mixed matters. |
| [vegabond-presentation](../vegabond-presentation/SKILL.md) | Slide narrative, deck production, and content or visual revision. |
| [vegabond-image](../vegabond-image/SKILL.md) | Raster image generation, editing, and visual fidelity checks. |
| [vegabond-sound](../vegabond-sound/SKILL.md) | Audio asset production, editing, and review for effects, BGM, spoken voice, and songs. |
| [vegabond-planning](../vegabond-planning/SKILL.md) | Planning/proposal content, feasibility, and success measures; not task scheduling alone. |

The operation owns the workflow; a selected specialist supplies its domain execution, verification, and correction methods. Apply those methods within the operation's steps rather than running a second independent workflow. For research or feedback-only work, use checks that substantiate the findings and correct the analysis without changing investigated sources; production checks apply when producing or changing the corresponding artifact. Combine specialists only where needed, such as planning content and presentation production for a proposal deck. This is an initial set, not a closed list of supported work. Load only the relevant specialists; they can use available environment- or format-specific skills and tools through the same mapping.

Inspect the current skill catalog and use actual names and paths. Read each selected skill when its step needs it. Do not assume a plugin is installed. If no specialist fits, use capable direct tools and briefly note the fallback. Do not create or install skills or delegate merely to satisfy the mapping. Missing required capability is a blocker, not a passed check.

Before substantial production or dependent work, confirm that the essential sources, access, tools, and execution or inspection environment for the planned checks are usable. Use a small relevant probe when availability is uncertain; do not run the entire final check suite at setup. A tool listing alone does not prove readiness. Carry any gap into the brief and follow the agent instructions' blocker handling. This readiness check does not replace verification of the final artifact.

Read the linked operation skill needed for each step; do not load all three by default. Pass the existing brief, four-part profile, source material, and acceptance conditions. The operation skill turns the chosen method into its execution procedure and selects specialists through this shared capability mapping. Update the profile and mapping when evidence changes instead of repeating classification. Reading a skill does not spawn another agent.

For direct invocation of an operation skill, use these shared framing, brief, and mapping sections to fill missing context, then continue in that skill without routing back through scout. It follows the linked agent instructions for common verification and acceptance. Scout consumes the returned result, evidence, and open issues to coordinate dependent steps and the final handoff.

## Execute and hand back

Follow the agent instructions' completion-evidence contract for the actual medium. Execute each step and inspect its result; for staged work, pass the milestone's checks before dependent work. Route failures and feedback using the [shared return-point rules](../../agents/vegabond-agent.md#respond-to-failures-and-feedback), updating only the affected brief, steps, and checks.

At each staged checkpoint, give a one-line update: intermediate result; check and evidence; passed, failed, or blocked; next action. Advance dependent work only after the required checks pass; an update does not request routine user approval.

Continue with the next step's mapped operation and specialist, which may differ from the previous step. Reuse valid context rather than restarting classification. Before final handoff, confirm that each acceptance condition has current evidence or an explicit unresolved status, and check the integrated result.

Report the result, acceptance evidence, and uncertainty. Distinguish drafts, completed AI verification, and vagabond's explicit acceptance. AI checks precede vagabond's independent testing or review.

When the work exposes material feedback about OneStep itself, follow the [feedback delivery check](../../feedback/README.md#confirm-delivery-at-handoff) before sending the final answer. Include the delivery status and links to the verified files, or the specific blocker if the pair is incomplete.

## Route review requests

Use [vegabond-review](../vegabond-review/SKILL.md) for explicit review requests and the default [review checkpoints](../vegabond-review/SKILL.md#review-checkpoints) in creation or revision. Include review of a new or changed design before dependent production, and verification/review of the actual artifact before handoff. It owns the common procedure and loads only relevant criteria for code, code-design, document, fiction, fiction-design, image, planning, refine-prompt, or sound. Select by the requested judgment, including multiple dimensions when needed.

Keep research as the operation for feedback-only work; leave the reviewed sources unchanged. When fixes are also requested, use revise with the review findings and recheck affected results. During create or revise, keep the active operation and integrate existing domain checks into the shared review pass. Reuse valid design reviews, knowledge lookups and final evidence; a small local change needs only affected checks, and a design-only request needs one design review before handoff. Reviewing a prompt or plan does not execute it. Checkpoints do not add routine user approval, mandatory subagents, or recursive review of the review report.

## Route learning requests

Use [vegabond-learn](../vegabond-learn/SKILL.md) when the user wants to understand or practice a topic. Keep the operation tied to the requested outcome. Use research when explaining existing facts or sources and create when producing new learning materials. Requests to do work for the user or to investigate teaching methods keep their ordinary routing.
