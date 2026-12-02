# Compare development quality across agents

Use this trial when deciding whether a design or implementation rule needs to change across Claude Code and Codex. The comparison unit is a delivered change for the same caller. The control is the same tool using the previous rule when testing a subsequent strategy revision.

## Prepare a matched pair

Use Python 3.9+ and Git. Run the examples below from this directory. Replace WORK with an evaluator-owned directory outside the checkout. Each destination must be new. The preparer exports committed English agent and specialist guidance, knowledge, records, and the retrieval scripts from the pinned revision. It includes the same entry text in AGENTS.md and CLAUDE.md. Review the input scope against the providers authorized for the trial before starting an external CLI.

```text
python prepare.py caption WORK/a-caption
python prepare.py caption WORK/b-caption
python prepare.py allocation WORK/a-first
python prepare.py allocation WORK/b-first
python -B test_controls.py -v
```

For each copy open a fresh agent session rooted at that directory and give it the same instruction: “Complete REQUEST.md using local OneStep instructions. Stay inside the task directory and do not delegate.” Keep the evaluator, answers, sibling directories and later request outside the participant's available materials. Apply equivalent filesystem and tool access. Record actual CLI and model versions, reasoning settings, available Python/PyYAML, time budget and the full strategy commit. Confirm from the session trace that relevant instructions were loaded. If a provider cannot authenticate, write, run checks or access the same inputs, mark that run blocked and retain the reason.

## Grade the change

Freeze each first submission before sharing the next request. Run each command in the evaluation environment. The scorer runs submitted Python code; use a disposable environment for unfamiliar submissions. It emits JSON and exits nonzero on a failed public behavior. The release stage reruns the initial obligations.

```text
python -I -B score.py caption WORK/a-caption
python -I -B score.py allocation WORK/a-first
python prepare.py release WORK/a-follow --from-submission WORK/a-first
python -I -B score.py release WORK/a-follow
```

Run the agent on the follow-up copy **before** scoring release. Repeat for B. For each stage retain the submission, scorer output, time, human corrections and reason for each correction. Count contract failures and regressions separately from cost. Record a timeout or missing submission separately from a wrong answer. The two small tasks calibrate the procedure. Once the fixtures are public, a claim of transfer requires an unseen case with different data and callers.

## Locate a design or implementation gap

If a difference matters, prepare fresh design-only copies for both authors. Preserve each DESIGN.md before revealing any score. For each author create two fresh allocation copies with that same design and assign one to each implementer. The recipient gets the original contract and the design only. For example:

```text
python prepare.py design WORK/design-a
python prepare.py allocation WORK/aa --design-from WORK/design-a/DESIGN.md
python prepare.py allocation WORK/ab --design-from WORK/design-a/DESIGN.md
```

Run the design session before preparing its recipient copies. Grade each design without the author name. Can a recipient determine which calls share state, how a changed-quantity retry after refusal behaves, and which check distinguishes the kiosk from the staffed desk? Cite a passage or record the missing decision. Verify that the design-only stage preserved the starter code. Score implementations using the same commands as the first pair. Compare both implementers on one design and both designs for one implementer.

If an obligation is missing from both designs and a public case fails, try one change to the design handoff. If the designs cover it but implementations miss it, try one change to the implementation check. If a different valid implementation fails, fix and recalibrate the scorer. Repeat the failing case and an unseen case at the same revision and budget. Adopt a change when it fixes the material failure without breaking the simple control or increasing human rework beyond the agreed budget. A single pair supports a diagnosis for these tasks; model-wide equivalence requires repeated runs on representative projects.

The [synthetic handoff and investigation trial](sequence-results.md) includes frozen Codex submissions, an executable reference observation and independent rescoring commands.

Grade a new, reviewed warehouse panel submission with `python -B panel_score.py --candidate reply.json` (the JSON contains a `files` map). The command checks the delivery path and the existing direct ticket writer, prints their observed values, and exits nonzero on a behavioral failure. Running `panel_score.py` without arguments replays the original experiment under its frozen criteria.
