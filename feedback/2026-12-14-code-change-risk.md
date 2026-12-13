# Compare code changes before trusting a low-risk label

- Date 2026-12-14
- OneStep version 31af9c94 with local declaration-based risk detection
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Git worktrees and portable verification tools on Windows

## Expected and observed

The same spelling request can cover a harmless edit or a new database deletion. The original planner identified none of 12 consequential edits with neutral names and descriptions. A constant success response could suffice even after an authorization check disappeared.

## Change and verification

[Scout](../skills/vegabond-scout/SKILL.md) now checks added effects and removed protections. [Local comparison](../tools/change_evidence.py) reads declared source files and pinned Git blobs. [Operation comparison](../tools/code_risk.py) feeds the existing plan, PASS, prerequisite, execution and recovery gates. Snapshots and trusted inputs bind the baseline content, current files and signals. See [usage and exclusions](../agents/references/checking-evidence.md#compare-code-changes).

The [fixed corpus](../benchmarks/change_cases.json) uses 12 consequential and 12 safe changes. The [ZIP trials](../benchmarks/results/2026-12-14-code-change-risk.json) and [chart](../benchmarks/results/2026-12-14-code-change-risk.png) show the baseline and three final runs. Each final run recognized all 12 risks and left all 12 safe checks direct. Reproduce with `python benchmarks/test_change_risk.py`. [Integration tests](../tools/test_change_evidence.py) cover controls, stale evidence, selected dependencies, read-only plans, new files, committed changes, stage reversal and blocking before writes. Additional probes caught comment-only signals and missed receiver, role and SQL assignment changes. The regression tests cover those corrections.

K-CODE-GIT-LOCAL-IGNORE-PRECEDENCE informed direct checks of declared new files. K-CODE-GIT-LFS-READ-AT-REF and R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED informed pointer rejection without downloads or filters. R-CODE-GIT-INDEX-LOCK-RENAME and R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON informed separate worktree checks and native paths with spaces. Merge procedures in K-CODE-GIT-ISOLATED-MERGE and external project details do not apply. K-CODE-DESIGN-VALIDATION-EVIDENCE and R-CODE-UE-EVIDENCE-PROXY informed matched safe controls and the pre-change measurement.

## Limits

This is deterministic regression coverage on constructed cases. No independent production accuracy estimate was made. The helper compares declared supported targets to current files, excluding staged-only alternatives and unlisted paths. Static patterns can miss indirect effects or flag inert code. Review actual impact and retain explicit risks. Awaiting independent review.
