# Reconcile Git paths omitted from verification targets

- Date 2026-12-14
- OneStep version 31af9c94 with local source comparison
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Local Git working trees and portable verification tools on Windows

## Expected and observed

A check on a single file could pass while a different changed file remained unlisted. Seven omission scenarios, each run three times in fresh repositories, all returned successful plans. The earlier code scanner only examined declared targets.

## Correction and verification

[Path reconciliation](../tools/change_coverage.py) compares working, staged, nonignored new paths and changes from pinned commits with all declared targets. Rename endpoints are separate. A declared removal requires a baseline file and current absence. Unrelated exclusions require exact paths, reasons and matching digests. Full plans and audits stay open for omitted paths, conflicts and inventory warnings. Scope-limited queries remain independent. See [usage and limits](../agents/references/checking-evidence.md#account-for-changed-files).

The [replay](../benchmarks/test_change_coverage.py) and [integration tests](../tools/test_change_coverage.py) exercise missing paths, index-only changes, rename coverage, stale exclusions, evidence files, output truncation and rechecking. The [ZIP results](../benchmarks/results/2026-12-14-change-coverage.json) and [chart](../benchmarks/results/2026-12-14-change-coverage.png) show all 21 omission trials and three covered controls matched the expected path sets and exit codes. Local inventory also encountered an inaccessible mount. The tool retains visible findings and reports incomplete coverage on warnings.

K-CODE-GIT-LOCAL-IGNORE-PRECEDENCE informed the use of Git's untracked inventory. R-CODE-GIT-INDEX-LOCK-RENAME informed separate staging and worktree checks. R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON informed native path handling and space and Unicode tests. K-CODE-GIT-LFS-READ-AT-REF and R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED informed disabling filters and reporting limits. Merge, engine and external asset procedures were outside scope. K-CODE-DESIGN-VALIDATION-EVIDENCE and R-CODE-UE-EVIDENCE-PROXY informed pre-change measurements and covered controls.

## Limits

Only the listed synthetic cases were measured. Path ownership does not establish content equivalence between index and disk, authorship or adequacy of tests. Ignored untracked files, human translations and changes inside submodules are outside the inventory. Full coverage is checked at planning and final audit. Awaiting independent review.
