# Feedback: The records search at task start misses tool steps that come later in the task

- Date: 2026-11-30
- OneStep version used: f23e4b6 (checkout state at handoff; the session started earlier the same day, exact commit at start unknown)
- Relevant skills/instructions: skills/vegabond-scout/SKILL.md (information step), skills/vegabond-knowledge/SKILL.md (find before acting), the linked project's local instruction "run the search helper once more with --store records and the planned action terms"
- Kind: problem
- Status: verifying
- Task context: a small C++ bug fix in a game repository (one shared conversion function, three call sites, one automation test), followed by a command-line editor build and a headless test run in a checkout that shares an engine with another checkout

## Expected and observed

Expected: before an action that has a recorded failure with a verified prevention, the agent finds that record and runs its check. Observed: the records search ran once at the start of the task, with queries derived from the design decision (the unit-conversion fix). No query named the later tool steps (command-line build, branch switch, headless test run). The build then failed exactly as an existing record with `prevention_status: verified` describes (an editor from another checkout on the same engine holding the Live Coding lock). The record's pre-build check was not run. The agent had even seen that editor process earlier in the same task.

Impact: one refused build (about two minutes), then a module-restricted rebuild whose output could not be loaded by the headless test run (a plugin module was not built), then a full rebuild. Roughly ten extra minutes and a third recurrence of a verified record in one day across tasks.

## Evidence and suspected cause

- The task's records queries: "fix widget init and update handler unit mismatch" (0 results) and design-related knowledge queries. None contained "build", "Live Coding", "UBT" or "editor process".
- The record found afterwards by its own keywords: records/code/R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS.md, which already lists two earlier recurrences classified as "not executed".
- Suspected cause: "planned action terms" is read as the task's main change, not as every tool action the task will take. The plan's tool steps (build, test, branch operations) are decided after the information step and are never searched. Not confirmed by comparison.
- Instructions were partly followed: the records search ran, but with too narrow a query set.

## Suggested improvement

Make the records search per planned tool action: when the plan includes a build, test run, branch operation, merge, external tool launch or data import, run one records query for that action (for example "editor build command line", "git switch branch") before the first time the task performs it, not only at task start. Alternatively, let scout's work brief list the planned tool actions so the records query terms come from that list. Check: in a task whose plan includes a command-line build, the transcript shows a records query naming the build before the first build command, and the report lists the consulted record IDs.

## Review and verification

2026-12-02: The [software verification procedure](../skills/vegabond-code/references/verification.md#prepare-checks) now calls for a condition-specific lookup before a newly planned tool action when the original lookup missed its risk. The shared-engine example requires the process query and its result before the build. The regression query `command-line editor build shared engine checkout` returned R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS first. This verifies retrieval and distribution of the instruction. Execution before a real shared-engine build and its effect on repeat failures still need a new applicable session.
