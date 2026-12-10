---
id: R-CODE-GIT-INDEX-LOCK-RENAME
title: "Verify index and refs after an interrupted Windows checkout"
summary: "An interrupted Git for Windows switch can leave updated files and a pending or old index while HEAD still names the old branch. Inspect the actual state, and pin the commit the working tree actually holds, before deciding how to recover."
kind: error
scope: "Git for Windows, interrupted checkout (git switch, git restore) in a worktree with Git LFS filters while other Git clients may hold or poll the index"
keywords: ["Git for Windows","index.lock","unable to write new index file","could not write index","stash failed","GIT_INDEX_FILE","reflog","symbolic-ref","read-tree --reset","HEAD","git worktree","Git LFS","auto-fetch","remote-tracking ref","인덱스"]
status: resolved
checked_at: '2026-12-08'
trigger: "Switching branches in a large Windows worktree while Git GUI clients, IDE Git integrations or a status cache process run, or while an index retry prompt cannot receive input"
symptom: "The switch updated the working tree files but HEAD still named the old branch and the index did not match; later occurrences printed 'fatal: unable to write new index file', 'could not write index' or 'fatal: stash failed' on switch, merge or add, and cleared on retry or after a Git GUI client was closed"
cause_status: suspected
prevention: "Close or pause other Git clients, Git GUI clients first, before a large switch or merge and as the first recovery step; take the target commit hash from the fetch output instead of re-reading the remote-tracking ref; after a failure, inspect HEAD, index and working tree separately before repairing"
prevention_status: proposed
---

## Expected and observed

A branch switch should update the working tree, the index and HEAD together. In the first two occurrences the working tree reached the target commit while the index and HEAD did not; in the third the switch completed and a later index write failed.

- 2026-11-18: the checkout reached its index replacement step, but the retry prompt could not receive input. The worktree, index, branch ref and symbolic HEAD reached different stages.
- 2026-12-02: a non-interactive `git switch --no-track -c <new> <remote>/<base>` printed `fatal: unable to write new index file`. The working tree files were already at the base commit, HEAD still named the previous branch, and the index still described the previous branch, so several hundred files showed as modified. Single index writes (`git update-index`, `git restore`) failed and succeeded intermittently in the same minute. Several Git GUI clients, IDE Git integrations and a Git status cache process were running.
- 2026-12-07: the switch itself succeeded, but every later single index write failed: `git update-index --skip-worktree <file>` printed `fatal: Unable to write new index file` on more than seven attempts over several minutes, including after a `git status` refresh and outside the command sandbox. No `index.lock` was left behind, and the disk had ample free space. A Git GUI client and a Git status cache process were running.
- 2026-12-08: on a branch with local tracked edits, `git checkout`, `git merge` and `git add` failed repeatedly with `could not write index` or `fatal: unable to write new index file`; a merge that tried to set aside local edits printed `fatal: stash failed`. A Git GUI client, a Git status cache process and two IDEs with Git integration were running. After only the Git GUI client was closed, the next `git add` succeeded on the first attempt and the merge and later commits completed without another failure.

## Cause and resolution

Suspected cause in the first two: another process held the index file open at the moment Git renamed `index.lock` over `index`, which Windows refuses while a handle without delete sharing is open. The owning process was never identified. The 2026-12-07 occurrence weakens this explanation: between two failing attempts, opening `.git/index` for read and write with no sharing succeeded, so no handle was open on it at that moment. Git's trace showed no error other than the final write failure. The cause of that occurrence is unknown; the flag change was dropped and the edited file was left visible in `git status` instead.

The 2026-12-08 occurrence points at the Git GUI client: closing it, and nothing else, ended a run of failures that had lasted through several commands, while the status cache process and the IDEs kept running. This is one observation without a handle trace, so the cause stays suspected; a client that refreshes or rewrites the index in the background fits both the held-handle explanation and the 2026-12-07 result, where no handle was open at the instant it was probed.

Git's index stages paths and objects. `index.lock` may hold its pending replacement. `GIT_INDEX_FILE` selects an alternate index and permits read-only comparison on a **copy**. The reflog records local ref movements, so it can disambiguate the commit intended before a remote-tracking ref moved. `HEAD` normally refers to the checked-out branch. Identify the owning worktree, any live writer, local changes and intended commit before interpreting any lock as stale.

2026-12-02 recovery, with no local changes to carry except unrelated tracked edits that had to stay:

1. Created the branch ref without touching files (`git branch --no-track <new> <commit>`) and pointed HEAD at it (`git symbolic-ref HEAD refs/heads/<new>`).
2. Loaded the index from that commit without updating the working tree (`git read-tree --reset <commit>`, no `-u`), retrying the write a few times because of the intermittent lock.
3. A background auto-fetch had moved the remote-tracking ref between the fetch and step 1, so the first `<commit>` was taken from the moved ref and did not match the working tree: about a hundred files showed as modified. The fix was to move the branch ref to the commit the switch had actually written (the hash printed by the earlier fetch) and run `git read-tree --reset` again with that hash.
4. Files protected by `skip-worktree` lose that flag when the index is rebuilt; the flag had to be set again.

## Recheck and prevention

2026-11-18: both index files were backed up, the copy of the pending index matched the intended commit, the writer was stopped and the checked index and branch/HEAD were finalized. The resulting status, branch, materialized LFS content and lock state were verified.

2026-12-02: after step 3, `git status --short` listed only the intended source edits, the unrelated pre-existing edits, and a set of binary files explained separately in [R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED](R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED.md). The branch had no upstream, as intended. A plain `git read-tree <commit>` discards the cached file stat data, so the next `git status` rehashed every file through the LFS filter and took over ten minutes in a large asset repository; `git read-tree --reset` with a single tree is the recovery to prefer.

When the retry prompt is usable, allow the original operation to finish. A manual completion can omit checkout hooks, and matching a commit tree is insufficient when local changes must be carried.

2026-12-07: the index write failure was not resolved. Staging by explicit path kept the visible local edit out of commits.

2026-12-08: closing the Git GUI client was the recovery. The merge was then done as a plain merge commit; no stash, reset or branch switch was needed.

Prevention steps (closing other Git clients, pinning the fetched hash, separate state inspection) remain proposed: closing the GUI client cleared one ongoing failure, but it was not tried before a failure and no repeat run was made to show it avoids one.

## Evidence

- One historical Windows worktree observation, 2026-11-18.
- Task observation 2026-12-02, Git for Windows, a large Unreal Engine repository with Git LFS: the failing switch, the intermittent `update-index` and `restore` results, the moved remote-tracking ref (`git rev-parse` before and after), and the post-recovery status listed above.
- Task observation 2026-12-07, git 2.45.1.windows.1, the same kind of repository: the repeated `update-index` failures with and without a prior `git status`, `GIT_TRACE2_EVENT` output naming only the final write error, the successful exclusive open of `.git/index` between failures, and the free-space check.
- Task observation 2026-12-08, the same kind of repository: the failing `checkout`, `merge` (`fatal: stash failed`) and `add` commands, the running client processes, and the first-attempt `git add` success right after the Git GUI client was closed.
- Public references establish Git terminology, not the transient handle's identity. [Git glossary](https://git-scm.com/docs/gitglossary) · [git-reflog](https://git-scm.com/docs/git-reflog) · [git-read-tree](https://git-scm.com/docs/git-read-tree) · [Worktree isolation](../../knowledge/code/K-CODE-GIT-ISOLATED-MERGE.md)
