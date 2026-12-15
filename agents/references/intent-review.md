# Review user intent before planning

Start from the user's words. In the existing brief, pair each outcome, preservation request, prohibition and limit with an observable check. Keep preservation inferred from an existing contract separate. Test the interpretation in both directions. Which phrase did the plan drop? Which promise did the plan add? Update only the affected obligations when the user revises the request.

For “improve speed without increasing memory”, compare the same workload on the same baseline and check speed and memory separately. An extra 20% target needs a source. If two plausible readings would accept different results, find one distinguishing case and consult the owning contract or run a local check. Ask only for an unresolved choice that changes the result, scope or authorization. Keep routine decisions local.

## Keep implementation choices out of acceptance

Use the existing brief. For each qualifier, try another value that still satisfies the request and the applicable contract. If it works, leave that qualifier open or label its purpose. Do this again for the check and the handoff. Keep the general rule even when the examples are correct.

| Source | What belongs in the brief | Distinguishing check |
|---|---|---|
| User request | Preserve the full population, limits, exceptions and prohibitions. | “Before the cutoff” includes earlier eligible rows as well as the last one. Test both and exclude equality. |
| Existing contract | Verify the governing text and keep established obligations. Record a decision already made as a fact. | An eligibility cutoff does not schedule a job. Run at another permitted time. A contract already updated needs no new update task. |
| Implementation default | Omit an optional choice or name it as local and adjustable. | A sort key alone leaves direction unspecified. Preserve an explicit tie-break direction when one is supplied. |
| Test example | Give the rule first. Keep sample values in the test. | For age ≥30 days include day 30 and a later day beyond the examples. A three-row fixture sets no maximum unless a later instruction says so. |

Never turn a reversible choice into a user decision just to fill a blank. Resolve any material conflict with the governing source first. Ask when the unresolved decision changes what can be delivered now.

### Optional mechanical checks

Inside `intent_review`, the sentence prefixes `Example:`, `Test example:`, `예시:`, `테스트 예시:` and `검증 예시:` introduce sample context. Use `Implementation default:` or `구현 기본값:` for an adjustable default. Keep each on its own sentence. Copy the extracted `claim` and `kind` (`example` or `default`) only. They remain visible but never supply an active requirement, field change or check. An explicit later requirement gets its own active clause. For contract obligations use an exact quote in `assumptions`. A fragment of labelled context cannot serve as that quote.

The reviewer checks acceptance text and linked excerpts for selected Korean and English sort directions, percentages, immediate-only boundaries and execution times. Keep illustrative values in test inputs outside the acceptance text. A match is lexical. Implicit examples, negation, time zones, subject identity and general scope still need review against the original. Do not infer a user's intent from the absence of a warning.

## Optional check for a bounded request

Use one check ID for related short turns in Korean or English. No tool or additional file is required for ordinary work. Use local, authorized request excerpts only. Save each turn as a distinct UTF-8 text file next to the specification. Keep earlier turns and inferred sources outside runtime targets unless another check explicitly needs them.

For example, save the exact text of `request` below as `request.txt` and this object as `spec.json`. The review checks the plan before any proof exists.

```json
{
  "speed": {
    "source": "request.txt",
    "request": "기존 기능은 유지하면서 처리 속도를 개선해 줘. 단, 메모리 사용량은 늘어나면 안 돼.",
    "check": "same outputs / lower elapsed time / no increase in peak memory",
    "expected": "pass",
    "targets": ["work.py"],
    "proof": "observed.txt",
    "intent_review": {
      "turns": ["request.txt"],
      "items": {
        "1.1": {"kind": "preserve", "claim": "기존 기능은 유지하면서", "check": "same outputs"},
        "1.2": {"kind": "goal", "claim": "처리 속도를 개선해 줘", "check": "lower elapsed time"},
        "1.3": {"kind": "prohibit", "claim": "단, 메모리 사용량은 늘어나면 안 돼", "check": "no increase in peak memory"}
      }
    }
  }
}
```

```text
python tools/intent_review.py spec.json speed --extract
python tools/intent_review.py spec.json speed
python tools/check_evidence.py spec.json --plan --require-review speed
```

1. Start with `intent_review.turns` in order. Extraction ignores the proposed items. Inspect each turn.clause ID, path, line, literal claim and category. Use the last turn for `request`. The splitter reuses the requirement sentence reader and recognizes selected connectors. Check compound sentences manually.
2. Map every ID exactly once. Copy the extracted claim and category. For `review`, choose goal, preserve, prohibit or constraint. Link each active item and each withdrawal to a literal excerpt of the check. Verify separately that it tests the right behavior. A bound such as `capacity == 10` can also be compared with a scalar check and the same named changed field.
3. On revision add a turn, retain old items and link the new item with `"replaces": "1.2"` or, for an explicit withdrawal, `"kind": "withdraw", "withdraws": "1.3"`. Reference a related active clause in an earlier turn with a shared topic word. Retired items can omit their old check. Check that unrelated obligations stay active. With [intent_change](intent-change.md), list each changed key once under `fields` on the latest clause and use its full claim as the change quote. Keep the independent replay checks.
4. For inferred preservation, add an optional `assumptions` array beside `items`. Each entry needs a separate contract `path`, literal `quote` and linked `check`. It cannot substitute for a user clause.
5. Resolve issues before dependent work. Inspect advisories locally. The review CLI exits 0 for a draft or match, 1 for mismatches and 2 for invalid inputs. Use `--require-review ID` at planning and audit to catch removal. Turn and contract digests participate in evidence reuse.

## Limits

This is a trace check. It cannot authenticate a transcript, recover missing turns, prove an arbitrary paraphrase, decide whether two topic words identify the same obligation, or prove check adequacy. Only simple bare scalar limits on the same metric are intersected. Selected approximate thresholds need precision. For unsupported wording, quoted examples, multiple independent changes within one clause or complex logic, review against the original manually and use [the decision table tool](../../tools/requirement_text.py) where applicable. A match alone proves no runtime behavior.
