---
id: K-CODE-GIT-LFS-READ-AT-REF
title: Search the content of a Git LFS-tracked binary file at another ref without checking that ref out
summary: Pipe the pointer blob from the ref into git lfs smudge (git show <ref>:<path> | git lfs smudge) and search the output; first confirm the output is the real object, not the unchanged pointer, because a zero-match search over a pointer looks like a clean negative result.
kind: method
scope: Git repositories that track binary assets (for example Unreal .uasset and .umap packages) with Git LFS, when a reference or string search must cover a ref other than the checked-out one, or the working tree cannot be switched
keywords: [git, git-lfs, "git lfs smudge", "git show <ref>:<path>", LFS pointer, lfs.fetchinclude, lfs.fetchexclude, binary asset search, "rg -a", uasset, umap, asset reference grep, another ref, without checkout]
status: active
checked_at: "2026-11-30"
context:
  git-lfs: "3.5.1"
  platform: Windows
---

## Guidance

A search over the working tree (`rg -a <string> Content/`) only covers the checked-out commit. `git grep` at another ref sees only the LFS pointer text (version, oid and size lines), never the asset bytes. When the question is "does any asset at ref X reference this class or string" and switching the working tree is not allowed or not wanted, read each file at that ref through the LFS smudge filter:

```text
git show <ref>:<path> | git lfs smudge | grep -a -c "<string>"
```

`git lfs smudge` reads a pointer from standard input and writes the object's contents, downloading it from the LFS endpoint when it is not in the local object store.

1. Search the checked-out tree normally and record which commit it is.
2. List the files that differ toward the target ref (`git diff --name-only HEAD <ref> -- '*.uasset' '*.umap'`).
3. Smudge and search only those files at the target ref. Validate each output before trusting a zero count (see Checks).

## Applicability and exceptions

When `lfs.fetchinclude` or `lfs.fetchexclude` excludes a path, smudge copies the pointer to standard output unchanged and still exits successfully, so the search silently runs over about 130 bytes of pointer text. A network or authentication failure while downloading has the same risk if the error is discarded. Large files (maps) download in full; budget time and use a timeout. This reads a ref's content only; it does not prove which commit a running editor or build used.

## Checks

- The smudged output size is much larger than a pointer (a pointer is about 130 bytes and starts with `version https://git-lfs.github.com/spec/v1`).
- The output contains strings any such asset must contain, for example the script classes of an Unreal package (`grep -a -o "/Script/[A-Za-z]*\.[A-Za-z_]*"`). A positive control proves the search could have matched.
- Report the commit for the working-tree search and the ref for the smudged files separately, and name any changed files that were not smudged as unchecked.

## Evidence

- Git LFS manual, `git lfs help smudge` (git-lfs 3.5.1): reads a pointer from standard input, writes the large file's contents to standard output, downloads if needed, and copies pointers excluded by `lfs.fetchinclude`/`lfs.fetchexclude` to output unchanged. Online copy: https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-smudge.adoc
- Task check, 2026-11-30, Windows, git-lfs 3.5.1: in an Unreal project, a class-name search over the checked-out Content tree returned 0 files; 148 binary assets differed toward the remote main branch. Two changed Blueprint packages were smudged at that ref. One produced 44,680 bytes (not a pointer) and listed `/Script/Engine.Actor` and `/Script/Engine.Blueprint` as its script classes, so the zero match for the class name was a valid negative for that file. The remaining changed files, including a map, were not smudged in that check.
