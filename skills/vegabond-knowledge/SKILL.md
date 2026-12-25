---
name: vegabond-knowledge
description: Retrieve relevant decisions or incidents and maintain project knowledge when warranted.
---

# Knowledge

Start with [project originals](references/project-sources.md). Stop when they settle the task. Use only authorized stores. Search knowledge for methods and decisions, records for recurrence, both when needed. Include resolved cases.

## Find and synthesize

For a configured project use [automatic experience](references/automatic-experience.md). Run `recall.py --project . --query "symptom or decision"` from the same scripts directory as the lookup helper below, using the absolute script path. Check relevant originals. If needed retry with the component and technical terms. Hooks can suggest candidates. Follow this path even without a hook.

From the working project use the checkout's script with Python 3.9+. Use its absolute path when linked.

```sh
python skills/vegabond-knowledge/scripts/search.py lookup --project . --store records --query "duplicate stop" --no-cache
```

`lookup` checks an ID's filename or a distinctive API symbol first. Prose and filtered queries use [ranked retrieval](references/retrieval.md) with PyYAML. Without PyYAML, simple queries fall back to literal candidates with a warning. Filters require ranked search. Use `find` for literal matches only, `search` to force ranking, and `--store each --brief` for separate pages.

Read useful originals. Check scope, status, version, authority and mechanism against the current contract. A matching symptom suggests a check. Test a competing explanation before transferring a fix. Exclude `*.kr.md` before retrieval.

## Close a knowledge gap

Distinguish access failure, absent stores and empty results. Try a focused alternative or independent check for consequential gaps.

## Save and maintain

Keep private facts local. Within authorized scope use [experience criteria](references/experience.md) and [storage](references/storage.md) for confirmed choices, reusable experiments or failures with reproducible checks. Skip routine logs and speculative user profiles.

Close pending assessments and record meaningful reuse outcomes through [capture](references/automatic-experience.md). Keep canonical sources authoritative.
