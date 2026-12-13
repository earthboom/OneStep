# Feedback on discovering a usable search runtime

- Date: 2026-12-12
- OneStep version used: 5ab3dac6 with local fiction and retrieval test changes
- Relevant skills/instructions: agents/vegabond-agent.md, vegabond-knowledge, tools/codex_cli.py
- Kind: problem
- Status: verifying
- Task context: AI review of the harness on Windows, in the main checkout

## Expected and observed

The first ordinary lookup should either reach the working stores or identify a usable alternative. In this shell the two documented searches with default Python 3.14.3 failed before retrieval. No prepared checkout interpreter was present. The message names PyYAML but assumes an existing catalog runtime is discoverable. The separate sandbox launch failure did not explain the missing module in the working shell.

## Evidence and suspected cause

Run `python -B skills/vegabond-knowledge/scripts/search.py search --project . --store records --query "audit agent instructions" --no-cache --limit 3`. Exit 2 reported a missing PyYAML dependency. A cached offline uv environment with PyYAML 6.0.4 loaded 295 entries and passed both published reference tests including strict catalog validation. This did not test the 6.0.3 pin. The [launcher](../tools/codex_cli.py) checks a prepared environment when present. A direct helper invocation does not go through that launcher. [Previous app results](../skills/vegabond-knowledge/tests/workflow/real-results.md) established success in a different runtime.

## Suggested improvement

On dependency failure, return the detected interpreter, minimum requirements, the setup guide and an immediately usable canonical Markdown lookup example. Reuse a successful interpreter for the task. Keep connection checks independent from optional helper readiness. Avoid automatic installation and avoid an extra probe on every successful query.

## Review and verification

The [Windows runtime replay](../skills/vegabond-knowledge/tests/workflow/2026-12-12-windows-runtime.md) verified the prepared interpreter, independent dependency copies and child environment selection. All nine original search invocations succeeded under read-only restrictions. A fresh review retrieved both stores on its first attempt. This addresses the launcher issue described below on this host. Recheck after base package changes. Maintainer acceptance remains pending.

In the [common guidance replay](../skills/vegabond-knowledge/tests/workflow/2026-12-12-common-guidance.md), the Windows uv trampoline reported permission denied before Python started in the review and all five substantive transfer cases. Direct evidence reads succeeded. Treat launcher access as an outstanding issue separate from PyYAML detection.

The helper now reports the interpreter, requirements, optional prepared candidate, setup guide when present and a canonical fallback. Missing PyYAML returns exit 2. A real empty lookup succeeds with a gap. The local pinned runtime passed. A separate Windows process launch failure can occur before this diagnostic runs. See [comparison evidence](../skills/vegabond-knowledge/tests/workflow/2026-12-12-lookup-results.md). Maintainer review pending.
