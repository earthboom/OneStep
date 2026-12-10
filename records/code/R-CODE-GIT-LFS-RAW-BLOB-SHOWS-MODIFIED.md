---
id: R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED
title: "Files tracked with filter=lfs but committed as raw blobs show as modified with identical bytes"
summary: "When a path has the Git LFS filter attribute but its committed blob is the raw file instead of an LFS pointer, git status reports it modified even though the working tree bytes equal the committed blob. Compare the raw bytes before treating such files as edits."
kind: error
scope: "Git repositories using Git LFS through .gitattributes, for binary files committed before the attribute applied or committed without the filter; seen on Git for Windows"
keywords: ["Git LFS","filter=lfs","clean filter","LFS pointer","raw blob","git status","git hash-object","git cat-file","stat cache","read-tree","phantom modification","uasset"]
status: resolved
checked_at: '2026-12-02'
trigger: "Running git status after the index's cached stat data was discarded (index rebuilt with read-tree, fresh clone, or touched timestamps) in a repository that has LFS-attributed files stored as raw blobs"
symptom: "A small set of binary files appears as modified although nobody edited them; git hash-object on the file differs from the committed blob, but the file bytes equal git cat-file blob HEAD:<path>"
cause_status: confirmed
prevention: "Before staging or reverting unexplained binary changes, compare git cat-file blob HEAD:<path> with the file bytes and check whether the committed blob is an LFS pointer"
prevention_status: proposed
---

## Expected and observed

An unedited file should not appear in `git status`. After the index was rebuilt, seven binary asset files appeared as modified. Their last write time was a week earlier and no task had written them. `git check-attr filter` reported `lfs` for them. The committed blob at HEAD was the full binary file (about 11 KB), not a ~130-byte LFS pointer, and the same blob appeared at every commit involved.

## Cause and resolution

Confirmed mechanism. For a path with `filter=lfs`, Git runs the LFS clean filter on the working tree file before comparing it with the index, so the comparison sees an LFS pointer. The committed blob was the raw file, so pointer and blob never match and the file is reported modified. Evidence: `git hash-object <path>` (which applies the clean filter) gave a different id from `git rev-parse HEAD:<path>`, while `git cat-file blob HEAD:<path> | cmp - <path>` reported identical bytes for all seven files.

The symptom stayed hidden before because the index's cached stat data (size and timestamps) let `git status` skip re-reading the files. Rebuilding the index discarded that cache and exposed the mismatch.

No change was made to the files. They were left out of the task's commit. Converting them to real LFS pointers is a separate cleanup for whoever owns those assets.

## Recheck and prevention

Recheck performed: the byte comparison above for each listed file, plus the filter attribute and blob size. The proposed prevention is the same comparison as a routine step before staging, reverting or reporting unexplained binary changes, and checking whether the committed blob starts with `version https://git-lfs.github.com/spec/v1`. It has not been used as a gate in a later task yet.

Related: [interrupted checkout recovery](R-CODE-GIT-INDEX-LOCK-RENAME.md), where rebuilding the index exposed this; [reading LFS content at another ref](../../knowledge/code/K-CODE-GIT-LFS-READ-AT-REF.md).

## Evidence

- Task observation 2026-12-02, Git for Windows, a large Unreal Engine repository: `git check-attr filter`, `git hash-object`, `git rev-parse <commit>:<path>` at three commits, file size and write time, and `cmp` against `git cat-file blob HEAD:<path>` for each of the seven files.
- Git LFS uses Git's clean and smudge filter mechanism: [gitattributes, filter](https://git-scm.com/docs/gitattributes#_filter) · [Git LFS specification](https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md)
