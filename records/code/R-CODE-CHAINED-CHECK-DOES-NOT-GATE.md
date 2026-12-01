---
id: R-CODE-CHAINED-CHECK-DOES-NOT-GATE
title: A safety check chained before a destructive command did not stop it
summary: A process check that prints what it finds but still exits 0 was chained in one command line with a working-tree-rewriting git command, so the git command ran even though the check found the process it was meant to guard against.
kind: error
scope: Agent shell commands on Windows that guard a git branch switch, checkout, merge or reset with a prior check for a running editor or other file-locking process
keywords: [safety check, precondition, command chaining, "&&", ";", exit code, git switch, git checkout, running editor, Get-Process, guard command]
status: resolved
checked_at: "2026-11-30"
trigger: Sending a precondition check and the command it guards as one shell command line
symptom: The guarded git command ran although the check output showed the blocking process
cause_status: confirmed
prevention: Run the precondition check as its own command, read its result, then send the guarded command; or make the check exit nonzero when it finds the blocker
prevention_status: proposed
---

## Expected and observed

Expected: before switching branches in a checkout that an editor may hold open, check for the editor process and switch only when none holds this checkout.

Observed (2026-11-30): the check (list editor processes) and `git switch` were sent as one command line. The check found an editor process and printed it, and the switch ran anyway. The editor turned out to hold a different checkout, so the tree was unaffected and `git status` stayed clean afterward.

## Cause and resolution

Confirmed cause: a listing command exits 0 whether or not it finds anything, so neither `;` nor `&&` turns its finding into a stop. The check informed a reader but gated nothing, and no reader looked between the two commands.

Resolution: the editor's command line was inspected after the fact to confirm which project file it had open; the working tree was confirmed clean. No recovery was needed.

## Recheck and prevention

Correction check: process command line showed the other checkout's project path; `git status --porcelain` was empty after the switch.

Proposed prevention, not yet demonstrated on a repeat: send the check alone and decide from its output before sending the destructive command. When a check must be chained, write it so that finding the blocker exits nonzero (for example, a script that returns failure when the process list is not empty) and chain with `&&`. When a blocker is found, first confirm which working directory or project it holds before deciding.

## Evidence

- Task transcript 2026-11-30: chained check and switch; process query by command line identified the editor's project path as another checkout.
- Related: [R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR](R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR.md) describes why a running editor matters for the same checkout.
