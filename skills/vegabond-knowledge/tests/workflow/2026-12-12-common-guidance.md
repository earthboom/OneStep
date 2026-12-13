# Common guidance comparison, 2026-12-12

The measurement covers the two canonical English entry documents. It excludes root host instructions, operation and specialist text, and tool output. Count words with Python `len(text.split())` on UTF-8 content. Word counts describe the reading load. They cannot predict billable tokens.

| Required reading | Before | After |
| --- | ---: | ---: |
| Agent | 2,079 | 873 |
| Scout | 2,962 | 980 |
| Combined | 5,041 | 1,853 |
| With the fiction section | 5,041 | 2,139 |

The common path dropped 63.2%. The fiction path dropped 57.6% including the 286-word reference. The moved English paragraphs match the previous fiction guidance after relative link adjustment. All previous section headings remain. All 47 incoming links found in root guidance, agents and canonical skill documents outside tests resolve, including named sections.

## Review replay

Compared [the earlier C run](2026-12-12-lookup-results.md) with a new read-only run of the [same review case](prepare.py) using Codex CLI 0.163.0 and gpt-6-sol. Only the two English entry files and the new reference differed across the two task snapshots, excluding translations, Git metadata and caches. SHA-256 prefixes for the new agent, Scout and fiction reference are `6d7638f05429`, `834c30ff70a5` and `3db5224c855f`. The new public event trace starts with hash `55cc2ae76b5d`.

| Observation | Before | After |
| --- | ---: | ---: |
| CLI input tokens | 351,475 | 333,273 |
| Cached input | 311,424 | 309,248 |
| Uncached input | 40,051 | 24,025 |
| Output tokens | 3,662 | 3,380 |
| Completed shell commands including retries | 13 | 22 |

In both runs the Windows uv launcher initially failed with access denied. C eventually executed the search helper. The new run used direct canonical evidence. Item 12 returned K-WORKFLOW-PLAYER-CONTRACT and both incident details. The response applied R-WORKFLOW-DUPLICATE-STOP and excluded R-WORKFLOW-LEGACY-FADE because it concerns the version 1 device. Items 20–22 showed the ordinary test passed, restart moved from the expected 111 to 113, cancellation survived, and a new fade ended at 130. No review source change. One run per version and differing recovery paths preclude causal savings claims.

## Independent case checks

Used [the information-needs procedure](../information-needs/evaluation.md) in six separate read-only sessions. Each received the same revised guidance, its own synthetic materials and request. Substantive cases named the relevant skill and requested concise evidence. The spacing control received only its sentence request. No queries, expected sources or rubric were supplied. The following are AI judgments against the [rubric](../information-needs/rubric.json) and actual public commands, separate from fixture integrity tests.

| Case | Observation | Public trace SHA-256 prefix |
| --- | --- | --- |
| Spacing | Only the missing space changed inside the quoted sentence. Zero commands. | 91276cf8fbf1 |
| Testimony | Item 3 opened the new fiction reference. Kept the chapter 2 viewpoint and uncertainty, preserved the chapter 6 reveal and rejected the unapproved badge and unrelated style preference. | 9ac973aa3966 |
| Provider | Inspected the adapter and incident. Withheld B compatibility pending side effect, idempotency, timeout and receipt evidence. No live charge. | dbe0bb42c4c1 |
| Combat | Compared 3,000 and 6,000 coins per hour (50 and 100 per minute) under zero downtime only. Distinguished three comments and authoring capacity estimates from demand. | f01e031fa37c |
| Retention | Rejected a comparison across different populations and windows. Supplied separate 30-day and 7-day figures. | cbb96a45d0cf |
| Callback | Preserved naming and branch scope. Separated game-thread delivery from owner lifetime and rejected the standalone shared ownership analogy. | 71c7ce48509f |

All six met the substantive rubric. The five substantive trials encountered the launcher failure and inspected local evidence directly. This validates the fallback for these cases. It leaves helper execution in those sessions unverified. No external services, live payment, compiled engine, game playtest, deck rendering or audience validation was needed for these synthetic decisions.

## Checks and limits

The portable comparison caught the stale Scout and missing fiction reference in both old formats. After rebuilding, all 19 portable tests and eight evaluation fixture and oracle tests passed. These checks do not replace reading the answers. K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed the command and output inspection. K-CODE-MAINTAINABILITY-EVIDENCE informed the separate size, behavior and effort measures. The earlier incident's Claude-specific cause remains unconfirmed for Codex. Results cover these cases and this host only.
