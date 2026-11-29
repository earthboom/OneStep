---
id: K-FIC-RESEARCH-PLAUSIBILITY
title: Select evidence for narrative plausibility and the limits of AI judgment
summary: Plan credible turning points, track changing facts and character knowledge, and test what a first reader can infer. Compares fiction research, craft practice and AI generation with task-specific evidence on automated review.
kind: reference
scope: Cross-genre Korean fiction design and review; selected poetics, reader cognition, author and editor practice, and AI studies through 2026
keywords: [plausibility, verisimilitude, believability, consistency, rationality, contradiction, 핍진성, 개연성, 논리, 합리성, 모순, 판단논문, AI평가연구]
status: active
checked_at: '2026-11-29'
relations:
  derived_from: [K-FIC-RESEARCH-CAUSALITY, K-FIC-RESEARCH-CHARACTER]
context:
  evidence: November 17 research ledger V01-V10 and November 29 cross-genre supplement with source-specific access notes
  application: Editorial review procedure and constructed probes; no human validation or universal AI accuracy claim
---

# Select evidence for narrative plausibility and the limits of AI judgment

## From a plausible outline to a believable scene

Supplement checked 2026-11-29. The November 17 ledger below covers ten academic sources. This extension also draws on poetics, reading experiments, Korean web-fiction criticism, lectures, practitioner accounts and public code. Sources were selected for decisions about planning, drafting or reading. Study findings, a writer's practice and an individual reader's reaction carry different evidential weight. The workflow and examples below are editorial proposals for Korean fiction.

### What the reader needs

1. **A world in which this event can happen.** Aristotle's *Poetics* IX and XXIV distinguish what happened from what would follow, and explain the appeal of an impossible but convincing event. Busselle and Bilandzic distinguish external from narrative realism. Decide which everyday expectations the premise changes and which material or social constraints still operate. Ask who gets to use an exception, who pays, and whether the same condition holds the next time. [Poetics IX](https://classics.mit.edu/Aristotle/poetics.1.1.html) · [XXIV](https://classics.mit.edu/Aristotle/poetics.3.3.html) · [Perceived realism](https://onlinelibrary.wiley.com/doi/10.1111/j.1468-2885.2008.00322.x)
2. **A choice intelligible to someone with this person's information.** Zwaan, Langston and Graesser tested how simple narrative events are linked in memory along time, space, protagonist, causality and intention. Gernsbacher and colleagues found that readers inferred emotions from short situations and processed mismatching emotion words more slowly. Those experiments support testing what readers infer. They give no quota for explanations. In a novel, a costly mistake can make sense if the scene shows what the character fears, owes or mistakenly believes. [Event-indexing experiment](https://doi.org/10.1111/j.1467-9280.1995.tb00513.x) · [Emotion experiments](https://pubmed.ncbi.nlm.nih.gov/25309018/) · [Intention in narrative planning](https://faculty.cc.gatech.edu/~riedl/pubs/jair.pdf)
3. **A world people already live in.** On *Writing Excuses*, working authors describe building credibility through familiarity, concrete details and selective depth. Choose a detail that changes what somebody does. A shopkeeper who weighs out change because yesterday's coins have been clipped gives the economy a presence in the transaction. Le Guin's carrier-bag essay offers an important boundary: gathering, keeping, losing and recurring everyday work can organize a story. A conflict or reversal in every scene would erase some of the very life one is trying to portray. [Writing Excuses discussion and transcript](https://writingexcuses.com/16-47-believable-worlds-part-1-the-illusion-of-real/) · [Le Guin on the carrier bag](https://www.ursulakleguin.com/the-carrier-bag-theory-of-fiction)
4. **Enough to reinterpret a surprise when it comes.** Tobin examines the pleasure of recognizing how a story licensed one's mistaken assumption. Sanderson's first law ties the reader's understanding of magic specifically to its use in solving a conflict. His plot lecture treats a resolution as the fulfillment of expectations developed during the story. Distinguish what the reader can observe before a reveal from what it means afterward. A cause can remain mysterious in a folktale. Its observable consequences may still let the reader choose between interpretations. [Tobin's book](https://veratobin.org/publications/elements-of-surprise/) · [Sanderson's essay](https://www.brandonsanderson.com/blogs/blog/sandersons-first-law) · [Lecture notes](https://www.brandonsanderson.com/blogs/blog/brandon-sandersons-2025-guide-to-plot-lecture-2) · [Official YouTube lecture](https://www.youtube.com/watch?v=ihd76ijy9LU)

### Which evidence belongs to which genre?

| Case | What a writer or editor can check |
| --- | --- |
| Historical fiction and alternate history | Separate attested public events, inferred private motives and the chosen divergence. Following a divergence, trace who could receive the news, give an order and supply the means to carry it out. Mantel describes reconstructing public acts from the record while treating inner life as uncertain. [BBC Reith lecture 1, pp. 4–5](https://downloads.bbc.co.uk/radio4/reith2017/reith_2017_hilary_mantel_lecture1.pdf) |
| Romance fantasy and book transmigration | Ahn Sang-won's Korean case study examines readers entering a familiar story and changing it. As a drafting inference, after a heroine changes the original succession, check which of her predictions still have a basis and why she risks acting on one. [Ahn, 2020, original article](https://journal.kci.go.kr/djnar/archive/articlePdf?artiId=ART002623646) |
| Wuxia, fantasy and SF | A disciple's damaged wrist, a spell's price or a ship's turnaround time matters when it limits the next decision. Check a real-world dependency if the story retains it. For an invented rule, check an earlier instance, its boundary and its later cost. |
| Romance, workplace and family fiction | For an abrupt reconciliation, resignation or betrayal, ask what pressure changed **today**, what the safe option costs and what the other person actually witnessed. A repeated courtesy or a missed shift may give the answer. |
| Mystery, folklore and their mixtures | Re-read at two points. Record the rival explanations live before the ending and the prior observation whose meaning changes afterward. A ritual rule may establish what usually happens without explaining the origin of the ritual. Preserve an intentionally undecidable ending by specifying which alternatives remain viable. |
| Surreal, comic or episodic fiction | Determine what the reader is invited to follow across disruptions, such as a ritual, rhythm, relationship or consequence of embarrassment. A dream may violate geography and still betray the story's emotional logic if a fresh loss is immediately forgotten. |

Consider the mountain-loaf folktale. If a gift must steam on *both* halves, steam on the companion's half fits either explanation. Only the observed lack of steam on the narrator's half can rule out the gift, and only while the rule applies and steam could have been seen. The child's hope that the loaf was free makes waiting emotionally legible. A blind reader may explain that hope perfectly while missing the inference about debt. Ask what observation settled the matter and why the other half wouldn't settle it. Separately ask what the gift or debt means for the household next spring.

### What AI can contribute

Re3 uses a plan and the current story state to generate, select and revise continuations. DOC refines outline control. Against Re3 it reports a 22.5 percentage-point absolute gain on plot coherence in its human comparison. The public DOC README shows an actual handoff: one command saves an outline and a later one loads it for prose generation. This supports trying a short scene-specific handoff. It does not estimate its effect on a Korean serial or justify enforcing every outline detail after the draft changes. The code was inspected through its documentation and was not run. [Re3](https://aclanthology.org/2022.emnlp-main.296/) · [DOC](https://aclanthology.org/2023.acl-long.190/) · [Authors' GitHub repository](https://github.com/yangkevin2/doc-story-generation)

FactTrack assigns validity intervals to facts in structured story outlines. This helps distinguish “she had the seal before the vote” from “she still has it now.” FANToM probes who saw or heard a conversation. Together they motivate retrieving the last consequential change **and its witness**. FABLES shows how hard tested systems found it to verify book-summary claims even with access to the text. HANNA evaluated 72 automatic metrics using 1,056 generated stories and six human criteria. These are good reasons to use AI to locate competing passages, to keep criteria separate, and to reserve decisions about reader experience for readers. [FactTrack](https://aclanthology.org/2025.naacl-long.144/) · [FANToM](https://aclanthology.org/2023.emnlp-main.890/) · [FABLES](https://arxiv.org/abs/2404.01261) · [HANNA](https://aclanthology.org/2022.coling-1.509/)

Fiction copyeditor Amy J. Schneider describes a cumulative series style sheet covering people, places and chronology. This is practitioner evidence for a compact, maintained record. In a first-person Reddit post a writer reports that one beta reader could not understand the protagonist's motivation a quarter of the way through, while other readers understood and the author could point to the pages. That single account suggests recording **where and why** understanding diverged before explaining the author's intention. It provides no estimate of how often readers miss cues. [Schneider's book](https://www.featherschneider.com/about-the-book) · [Schneider interview](https://www.quickanddirtytips.com/transcripts/grammar-girl/e932-2/) · [r/writing account](https://www.reddit.com/r/writing/comments/1ijum24)

### Proposed OneStep use

| Stage | Smallest useful action | Check |
| --- | --- | --- |
| Design a decisive turn | In the existing outline, jot down the condition enabling the event, the information available to the chooser, why they act now, and what must become inferable by which point. Mark deliberate unknowns. | If the enabling condition is removed, does the payoff still happen as written? If so, identify its actual cause or reconsider the setup. |
| Draft | Supply the relevant prior passage and the latest change of state. Select one observable action, constraint or consequence that carries the inference in this viewpoint. | After removing explanatory narration, can a first reader still give a supported reason? Keep narration if it belongs to the voice or rhythm. |
| Edit | Compare world truth, character belief and what a first reader has seen **up to this line**. For a suspected impossibility, locate conflicting passages and test the strongest supported alternative. | Fix a proven contradiction and check dependent scenes. For a reader's missing bridge, try moving an existing cue, changing an action or showing a cost. Reserve judgment on an intentional gap and check its eventual treatment. |
| Read blind | Give the reader only the manuscript. Ask what happened, why the choice made sense to the character, where belief wavered and which words prompted that response. For suspense, ask separately before and after the reveal. | Accept more than one grounded inference. Record a confident wrong inference, an unsupported guess and productive uncertainty separately. Reveal genre/author notes only after the response. |

**Constructed example.** A night station clerk has remained silent about a defect, then signs a report bearing her own name. The outline already says she fears losing her job. A weak bridge is “She found her courage and signed.” Try the same outcome with a detail that changes the cost of silence: “The fault box was blank. In the next box, beside ‘Inspector,’ the apprentice had already written his name. She crossed it out and signed her own. There was room for only one.” Readers can infer a motive and locate what triggered it. They need not agree whether she felt affection, shame or professional duty. If the original scene deliberately leaves responsibility ambiguous, the single-signature detail might close too much. This example illustrates an editorial choice and has not been reader-tested.

**A test worth running before changing the skill.** Compare the current process with the extra turning-point note and reader pass. Use the same Korean brief, genre contract, ending, length range, model and revision budget. As a small pilot, use four genres with three challenge types each: established contradiction, missing but inferable or weakly supported bridge, and deliberate exception or ambiguity. Include natural manuscript excerpts in addition to constructed probes. Hide variant and intent, counterbalance exposure, and assign each reader only one version of a scene on first reading. Have at least two independent Korean readers per version where available. Score verified contradictions detected, protected passages wrongly flagged, and readers able to reconstruct a text-supported cause with numerators and denominators. Ask separately about immersion, overexplanation and loss of mystery or voice. Inspect disagreements and genre-specific regressions before rollout. Small samples inform revision priorities. Model-only reads should be reported as simulations. The earlier OneStep eight-probe comparison matched all eight expectations in both conditions; a retrieval improvement from one to six of six measured search alone. There is no local measured gain for this new proposal. [Prior OneStep evaluation](../../docs/examples/fiction/2026-11-17-plausibility-evaluation.md)

**Source access.** For this supplement, the checked material includes the indicated classical passages, published research abstracts and selected sections, the Korean journal article, the BBC transcript, author book descriptions, official lecture notes, practitioner transcripts, a first-person forum post, and the authors' repository README. The YouTube link identifies the lecture whose content was checked against the author's notes. This selection does not measure how common a response is in the Korean reading public.

## Guidance

Use [the plausibility review method](K-FIC-PLAUSIBILITY-REVIEW.md) within existing manuscript/design review. These are working distinctions for this project, not interchangeable dictionary definitions or a claim of scholarly consensus about Korean terminology:

| Question | Working distinction | Evidence route |
| --- | --- | --- |
| Could the presented statements jointly hold? | Logical/internal consistency requires the same entity, time, world and assertion level. | V03, V06 |
| What makes the event possible and connected? | Causal plausibility concerns enabling conditions and consequences, beyond mere temporal succession. | Existing [P01](K-FIC-RESEARCH-GUIDE.md#p01), V02-V03 |
| Why would this person choose it? | Motivation and instrumental fit concern the actor's goals, beliefs, information, pressure and cost; they are distinct from morality, success or omniscient optimization. | V02, V04; editorial extension |
| Why accept the impossible premise? | Perceived realism separates fictionality, external reality and coherence within the narrative. Fantasy need not reproduce everyday physics. | V01 |
| Can the critic establish its judgment? | Evaluation reliability concerns evidence and error detection in a specified task, not fluent confidence. | V05-V10 |

### Consequential use

Inspect the work's rules, viewpoint and disclosure first. Extract the disputed state or action with its source; test a relevant precondition or conflicting claim; consider a text-supported alternative; report a demonstrated error, uncertainty, or no demonstrated error. Missing narration alone does not prove an impossible transition. A genre label alone does not authorize arbitrary exceptions to established rules.

The source studies support different pieces, not a single verified novel critic. V06 offers promising evidence-grounded contradiction detection; V05 exposes unreliable book-summary raters. Their outcomes concern different tasks, models and diagnostic material, so neither cancels the other. V07-V08's agreement measures do not establish contradiction detection in fiction. V09 concerns intrinsic reasoning correction, not every possible benefit of revision. V10 motivates checking distant passages rather than assuming that placing a whole book in context guarantees inspection.

## Applicability and exceptions

The following scope and search notes apply to the November 17 selection.

Preserve motivated error, deception, deliberate uncertainty, irrationality, evolving traits and unusual form. A law can be broken without immediate punishment; a trait is a tendency rather than an exceptionless proposition; an unresolved object in an excerpt is not automatically an abandoned plot. These are safeguards against over-literal transfer of benchmark categories, not excuses to invent unseen support.

No paper here validates the proposed review for Korean literary fiction or proves a particular novel's appeal. The ten sources are a purposive selection; models, languages, prompts and targets vary. Existing P01 is reused at its previously recorded access depth and is not counted as a newly checked paper. Simon's 1955 rational-choice article was located, but its informative full text was unavailable in this lookup; it is not counted or used as inspected support. Korean-language searches did not yield an additional primary item inspected deeply enough for this ledger.

## Checks

- Is the claim about world consistency, causality, character choice, external fact or reader response?
- Does the evidence concern that question, rather than a neighboring benchmark?
- Are direct text, defeasible inference, character belief and author choice distinguished?
- Are benchmark language, model/date, controlled errors and access depth attached to transferred claims?
- Is an AI finding independently checkable in the actual text without accepting the AI's authority?

## Evidence

Checked 2026-11-17 through primary publication pages, author-hosted material and author preprints. V labels are local to this ledger. Source-derived observations below are distinguished from the review procedure's editorial synthesis. No datasets, model weights, published novels or papers were downloaded into the store.

### V01

[Busselle & Bilandzic (2008), Fictionality and Perceived Realism in Experiencing Stories](https://onlinelibrary.wiley.com/doi/10.1111/j.1468-2885.2008.00322.x). DOI: 10.1111/j.1468-2885.2008.00322.x. Publisher author abstract inspected. This theoretical mental-model account separates fictionality, external realism and narrative realism. It informs the premise-versus-coherence distinction. Repository PDF timed out; full argument and cited experiments were not audited. It does not supply an automatic score or a universal fantasy exemption.

### V02

[Riedl & Young (2010), Narrative Planning: Balancing Plot and Character](https://faculty.cc.gatech.edu/~riedl/pubs/jair.pdf). JAIR 39:217-267; DOI: 10.1613/jair.2989. Author-hosted PDF inspected: abstract, §2.2.2, §4 and plan-completeness definitions. IPOCL represents action preconditions and recognizable character intentions. The paper reports better intention comprehension than conventional planning in its evaluation; that evaluation was not independently reproduced here. Formal generation with supplied operators/goals does not prove arbitrary prose can be parsed or judged correctly.

### V03

[Storks et al. (2021), Tiered Reasoning for Intuitive Physics](https://aclanthology.org/2021.findings-emnlp.422/). DOI: 10.18653/v1/2021.findings-emnlp.422. ACL abstract and PDF §2.2, §4.1 inspected. TRIP separates choosing a plausible story, identifying conflicting sentences and verifying relevant physical preconditions/effects. A correct label can lack supporting state evidence. Its short English everyday physical narratives are not a complete model of emotion, social norms, fantasy or novel quality.

### V04

[Kim et al. (2023), FANToM](https://aclanthology.org/2023.emnlp-main.890/). DOI: 10.18653/v1/2023.emnlp-main.890. ACL abstract and PDF introduction/Figure 1 inspected. Information-asymmetric conversations distinguish full facts from what a participant can access. Multiple related question types expose brittle apparent success. This motivates a character-information check; the benchmark does not establish a real mind, reader empathy or accuracy on every fictional perspective.

### V05

[Kim et al. (2024), FABLES: Evaluating faithfulness and content selection in book-length summarization](https://arxiv.org/abs/2404.01261). COLM 2024; author version v2, 2024-09-30. Abstract and HTML §4/conclusion inspected. Human annotations cover 3,158 summary claims from 26 books; automatic-verifier experiments use a smaller subset. Tested raters struggled with unfaithful claims, even with book text. Summary faithfulness differs from an author's deliberate invention; use this as a critic-reliability caution, not a ban on AI review.

### V06

[Li et al. (2026), Lost in Stories: Consistency Bugs in Long Story Generation by LLMs](https://aclanthology.org/2026.findings-acl.410/). DOI: 10.18653/v1/2026.findings-acl.410. ACL PDF abstract, §2.2-2.3, §6 and Appendix A.2 inspected. ConStory-Checker extracts spans, pairs contradictions and reports quoted evidence/locations. Its diagnostic validation uses planted inconsistencies. §6 explicitly limits transfer beyond English/Western conventions and acknowledges intentional ambiguity/delayed disclosure are not distinguished from errors. Human comparisons use two writers under the reported workload; no universal superiority claim is adopted.

### V07

[Liu et al. (2023), G-Eval](https://aclanthology.org/2023.emnlp-main.153/). DOI: 10.18653/v1/2023.emnlp-main.153. ACL author abstract inspected. Criterion-driven structured evaluation is tested on summarization/dialogue; GPT-4's reported summarization Spearman correlation is 0.514. The authors flag possible preference for LLM text. Correlation is not 51.4% accuracy and does not validate this project's literary rubric, current models or whole-novel judgments.

### V08

[Zheng et al. (2023), Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://papers.nips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html). NeurIPS 2023 Datasets and Benchmarks. Proceedings author abstract inspected. Reports useful human-preference agreement alongside position, verbosity, self-enhancement and reasoning limitations. For consequential variant comparisons, blind labels/order and demand evidence rather than trusting eloquence. Chat preference agreement is not calibrated probability that a narrative inconsistency finding is true.

### V09

[Huang et al. (ICLR 2024), Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798). Author version v2, 2024-03-14; abstract inspected. Intrinsic self-correction without external feedback can struggle or degrade reasoning in the studied settings. The title is not adopted as a timeless impossibility claim. A second AI pass is not independent ground truth; a useful correction adds checkable textual evidence or other appropriate feedback. OpenReview's current page required browser verification.

### V10

[Liu et al. (2024), Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/). DOI: 10.1162/tacl_a_00638. TACL author abstract inspected. Multi-document QA and key-value retrieval reveal sensitivity to relevant information's position. For long-manuscript review, retain locators and check separated dependencies. This is a workflow inference, not a tested fiction-review intervention or a claim that every later long-context model has identical limitations.
