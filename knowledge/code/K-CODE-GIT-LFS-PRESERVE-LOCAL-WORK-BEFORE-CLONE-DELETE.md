---
id: K-CODE-GIT-LFS-PRESERVE-LOCAL-WORK-BEFORE-CLONE-DELETE
title: Preserve stashes, unpushed commits and their LFS files before deleting a duplicate clone
summary: Before deleting a clone that shares a remote with another clone, list the work no remote holds (stashes, commits not reachable from any remote ref, ignored personal files), fetch those commits into the surviving repository under backup refs, and copy the LFS objects they point to separately, because fetching refs moves Git objects but not LFS content.
kind: method
scope: Git repositories with Git LFS where two or more clones of the same remote exist on one machine and one is being removed
keywords: [git stash, unpushed commits, "rev-list --not --remotes", backup refs, refs/backup, git fetch local path, Git LFS, .git/lfs/objects, LFS pointer, git worktree, delete clone, consolidate checkouts]
status: active
checked_at: 2026-12-14
context:
  platform: Windows 11, Git for Windows with Git LFS
---

## Guidance

- **Find what only this clone holds.** Remote branches are safe; these are not:
  - commits reachable from local branches but from no remote ref: `git rev-list --count <branch> --not --remotes` per local branch;
  - every stash (`git stash list`); a stash is a commit whose first parent is the base, second parent the index and optional third parent the untracked files;
  - ignored or untracked personal files the repository never tracks (local agent settings, editor `Saved` configuration, personal notes folders);
  - linked worktrees of this clone (`git worktree list`), which disappear with it.
- **Move the commits with refs, not patches.** In the clone being removed, point temporary refs at each stash and unpushed commit (`git update-ref refs/<export>/<name> <sha>`), then in the surviving repository run `git fetch --no-tags <old-clone-path> "+refs/<export>/*:refs/backup/<name>/*"`. This copies all parents, including a stash's index and untracked commits, without touching either repository's index or working tree. Afterwards `git stash show` and `git stash apply` accept the backup ref directly.
- **Copy the LFS content separately.** A fetch transfers only pointer files. For each backed-up commit, diff it against its parent (and a stash's index commit against the base), read each changed blob, and when it is an LFS pointer copy `.git/lfs/objects/<o[0:2]>/<o[2:4]>/<oid>` from the old clone into the surviving store. Also keep a copy outside the repository, because `git lfs prune` decides retention by recent and unpushed refs, and backup refs outside branches may not keep the objects.
- **Order deletion after use ends.** Processes started from files inside the clone (for example tool servers launched from a plugin directory) and sessions whose working directory is the clone hold files open on Windows. Repoint configuration that references the clone, end those processes, then delete.

## Applicability and exceptions

- Ref names must be valid; derive them from stash messages by replacing characters outside `[A-Za-z0-9_.-]`.
- An LFS pointer whose object is absent from the old clone's store was never available locally; record it rather than treating it as lost by the deletion. A stash that only converts raw blobs to pointers carries no content change.
- Commits already reachable from a remote ref need no backup, even if their local branch is gone upstream.

## Checks

- Each backup ref resolves to the original SHA (`git rev-parse refs/backup/...` equals the source stash or branch SHA).
- `git stash show --stat <backup-ref>` in the surviving repository shows the expected file count.
- Every copied LFS file's SHA-256 equals its file name, in both the surviving store and the outside copy.
- Before deleting, no running process command line or executable path names the clone.

## Evidence

- Task check, 2026-12-14: a duplicate Unreal project clone with 48 stashes and one unpushed commit was backed up this way before deletion. All 49 backup refs matched their source SHAs; 196 LFS objects (about 4 MB) were copied and hash-checked with zero mismatches; two pointers in one stash had no local object and that stash only converted raw blobs to pointers (see `R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED`). Twenty tool-server processes started from the clone's plugin directory had to be ended after their configuration was repointed.
- Git documentation: `git stash` (stash commit structure, applying a commit), `git fetch` (refspecs), Git LFS specification (pointer format `version`/`oid sha256:`/`size`, local object layout). The `git lfs prune` retention behavior for non-branch refs was not tested.
