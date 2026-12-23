---
name: vegabond-knowledge
description: Retrieve relevant decisions or incidents and maintain project knowledge when warranted.
---

# Knowledge

Start with [project originals](references/project-sources.md). For self-contained tasks stop there. Use only authorized stores. Search knowledge for conventions and methods, records for recurrence, both when a decision depends on both. Consider resolved failures too.

## Find and synthesize

From the working project, use the checkout's script with a concrete phrase, ID, action or symptom. For example, with Python 3.9+ and no packages:

```sh
python skills/vegabond-knowledge/scripts/search.py find --project . --store records --query "duplicate stop"
```

This returns candidate paths only. Open relevant originals. Check version, scope, current contracts and demonstrated prevention. A matching symptom alone cannot establish cause. Skip unrelated results. For conflicting evidence, Korean aliases, source checks or structured filters see [full retrieval](references/retrieval.md) with PyYAML. Distinguish failed access from no match. Exclude `*.kr.md` before reads.

## Close a knowledge gap

If the answer matters, try a different term, inspect primary sources or run a focused check. State unresolved limits. Reuse valid results.

## Save and maintain

Follow [storage](references/storage.md) within write scope. Prefer user decisions, repeatable experiments and failures with triggers, corrections and rechecks. Distinguish hypotheses from verified prevention. Keep project facts local. Avoid routine logs, generic summaries and global rules derived from a single example.
