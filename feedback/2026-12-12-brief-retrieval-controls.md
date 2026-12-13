# Feedback on Korean incident retrieval and false positives

- Date: 2026-12-12
- OneStep version used: 5ab3dac6 with local fiction and retrieval test changes, 295 entries
- Relevant skills/instructions: vegabond-knowledge, scripts/search.py, scripts/search_terms.json
- Kind: problem
- Status: verifying
- Task context: AI-authored probes for a known instruction-order incident

## Expected and observed

Under code and records with limit three, the following queries returned zero hits for an [existing incident](../records/code/R-CODE-AGENT-BRIEF-ORDER.md).

- 에이전트가 작업 전에 브리프를 생략했다
- 도구 호출 전 브리프
- 작업 브리프를 완료 처리했지만 도구 호출 전에 설명이 없었어

Both `브리프` and `agent brief before tool call` ranked it first. Its Claude Code setting limits how the result can be applied.

## Evidence and suspected cause

With no cache, the second query produces four ordinary groups. Only one matches the record and [search](../skills/vegabond-knowledge/scripts/search.py#L527) requires two. Adding 에이전트, 도구 호출, 작업 브리프 and 생략 to that record's keywords in memory moved all three positives to first. It also ranked that incident first for 도구 호출 시간 초과, 작업 중 호출 횟수가 많음 and 도구 호출 오류. All 321 existing executions still passed with identical returned lists. This combines the eight [published suites](../skills/vegabond-knowledge/tests/test_published_references.py) with the fiction and relation map suites. Cases overlap.

An in-memory concept using 브리프 together with one of 생략, 건너뛰, 완료 처리, 도구 호출 전, 마지막 보고 or 도구부터 expanded to a new single-term group `work brief`. It recovered all three and avoided those three false positives. It still returned the incident first for 도구 호출 전에 이미지 브리프를 검토해 줘 and missed 도구 호출 전에 작업 요약을 건너뛰었어. The 321 executions passed. These are exploratory probes on the current corpus.

## Suggested improvement

Add positive, neighboring negative and fresh paraphrase cases together before tuning. Track raw and focused recovery separately. Test the scope of the brief and the omitted action before expanding. Preserve the normal threshold for unrelated queries.

## Review and verification

A scoped work-brief concept with exclusions passed all 14 development probes. All 321 prior executions retained their returned order. A separate paraphrase without an explicit omission verb still missed. Keep the feedback open for that gap. See [comparison evidence](../skills/vegabond-knowledge/tests/workflow/2026-12-12-lookup-results.md). Maintainer review pending.
