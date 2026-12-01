---
id: R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON
title: A Git Bash drive path given to native Windows Python wrote the file under another drive
summary: Native Windows Python does not translate MSYS paths such as /e/dir, so it treated /e/dir as a folder named e at the root of the current drive and wrote the file to C:\e\dir. Give Windows programs drive paths and confirm the file exists where the consumer reads it.
kind: error
scope: Git Bash (MSYS) on Windows starting native Windows programs, here CPython, that receive a POSIX-style drive path inside a script or argument the shell does not rewrite
keywords: [Git Bash, MSYS, MSYS2, POSIX path, drive path, "/e/", cygpath, cygpath -m, native Windows Python, heredoc, os.makedirs, path conversion, git check-ignore, 경로 변환, 드라이브 경로]
status: resolved
checked_at: "2026-12-01"
context:
  platform: Windows 11
  shell: Git Bash
  runtime: native Windows CPython 3
trigger: Writing a file from Python code passed through a Git Bash heredoc, with a path written as /<drive>/... while the current directory is on another drive
symptom: The script reports success, but the file is missing at E:\dir; it exists at C:\e\dir, and the program that reads it reports that it cannot load the file
cause_status: confirmed
prevention: Write Windows drive paths (E:/dir) or convert with cygpath -m in code that a native Windows program reads, then list the file at the path its consumer uses
prevention_status: proposed
---

## Expected and observed

Expected: a Python script started from Git Bash creates `E:/project/Saved/list.txt` from the path `/e/project/Saved/list.txt`, and a Windows program reads it there.

Observed: the script finished without error. The Windows program logged that it could not load the file, and the file was found at `C:\e\project\Saved\list.txt`. The current directory of the Python process was on drive C.

## Cause and resolution

Cause, confirmed: MSYS rewrites POSIX paths only in command-line arguments it passes to a native program. A path inside script text, here a heredoc, reaches native CPython unchanged. Windows reads `/e/project/...` as a path from the root of the current drive, so `os.makedirs` and `open` created `C:\e\project\...`.

A follow-up check did not catch it: `git check-ignore -v` on the intended path printed the matching ignore rule, but that command matches path patterns and does not require the file to exist.

Resolution: the file was moved to the intended drive path, and later scripts wrote `E:/...` paths directly. The consumer then loaded the file.

## Recheck and prevention

Correction recheck, 2026-12-01: the consumer loaded the moved file and processed every entry it listed.

Proposed safeguard: in code a native Windows program reads, use drive paths (`E:/dir`) or `cygpath -m`. After writing, list the file at the exact path the consumer uses (`ls E:/dir/file` or `Test-Path`). Do not use a pattern-matching command such as `git check-ignore` as an existence check. The safeguard is not yet demonstrated against a repeat of the failure.

Related: a file written by Windows Python in text mode ends lines with CRLF. `tr '\n' '+'` on such a file keeps each `\r`, which split a later Windows batch command line. Strip `\r` or build the joined string in Python.

## Evidence

- Session observation, 2026-11-30 and 2026-12-01, Windows 11, Git Bash, native CPython 3: the consumer's `Failed to Load` log line, the directory listing at `C:\e\...`, and the successful run after the file moved to the intended drive.
