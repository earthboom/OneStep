---
id: R-CODE-GITBASH-SED-INPLACE-CRLF
title: "sed -i in Git Bash rewrote CRLF source files with LF line endings"
summary: "An in-place sed edit run from Git Bash on Windows changed the edited files from CRLF to LF line endings. Git hides it in the diff under autocrlf but warns per file; check for the warning and restore the endings, or edit with a tool that preserves them."
kind: error
scope: "Git for Windows Bash (MSYS2 GNU sed) editing CRLF text files in a checkout with core.autocrlf normalization"
keywords: ["sed -i","Git Bash","MSYS2","CRLF","LF","line endings","core.autocrlf","LF will be replaced by CRLF","in-place edit","줄 끝"]
status: resolved
checked_at: '2026-12-02'
trigger: "Running sed -i (or another MSYS text tool that rewrites files) from Git Bash on files checked out with CRLF line endings"
symptom: "git diff shows only the intended lines, but git prints 'LF will be replaced by CRLF the next time Git touches it' for exactly the files sed edited"
cause_status: suspected
prevention: "After a scripted in-place edit on Windows, run git diff --stat and look for the per-file line-ending warning; restore CRLF or use an editor or script that preserves the existing endings"
prevention_status: proposed
---

## Expected and observed

A substitution of one line per file should leave the rest of each file unchanged. Eleven C++ files edited with one `sed -i -E 's/.../.../'` call from Git Bash came back with LF line endings, while the other files in the checkout, including files edited with a line-preserving editor in the same task, kept CRLF. `git diff` showed only the intended one or two lines per file, because autocrlf normalization compares LF in both cases, so the change was visible only through Git's per-file warning.

## Cause and resolution

Suspected cause: the MSYS2 build of GNU sed bundled with Git for Windows strips the carriage return when it reads lines and writes LF on output in this configuration. The exact mode was not isolated (for example, binary versus text mode or a `-b` option was not tested).

Resolution: each file was rewritten with CRLF line endings, preserving the UTF-8 byte order mark state (none of the eleven had one). Afterwards `git diff --stat` printed no line-ending warnings and the same 15 files and line counts as before.

## Recheck and prevention

Recheck performed: the per-file warnings disappeared and the diff content was unchanged. The proposed prevention is to look for the warning after any scripted in-place edit, or to use a tool that keeps the existing endings. It has not yet been tried as a routine check, and the sed mode that would avoid the conversion was not tested.

## Evidence

- Task observation 2026-12-02, Git for Windows Bash, a checkout with autocrlf normalization: the `file` command reported no CRLF for the sed-edited files, `git diff --stat` printed the warning for exactly those eleven files, and both disappeared after the rewrite.
- Git documentation on line-ending normalization: [gitattributes, text and eol](https://git-scm.com/docs/gitattributes#_text) · [git-config core.autocrlf](https://git-scm.com/docs/git-config#Documentation/git-config.txt-coreautocrlf)
