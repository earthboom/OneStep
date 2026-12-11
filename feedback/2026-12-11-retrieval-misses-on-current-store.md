# Required entries missing from current search results

- Date: 2026-12-11
- OneStep version used: 854d93f with local changes, 285 canonical entries
- Relevant skill: vegabond-knowledge
- Kind: problem
- Status: verifying
- Task context: Local regression review using Python 3.12.3 on Windows.

## Expected and observed

The search helper missed required IDs under the limits in the checked-in cases. The [common suite](../skills/vegabond-knowledge/tests/retrieval_cases.json) passed 58/59, the [extended game suite](../skills/vegabond-knowledge/tests/game-application/extended-retrieval-cases.json) passed 20/25 and the [native suite](../skills/vegabond-knowledge/tests/game-application/native-retrieval-cases.json) passed 140/150. The suites overlap. A caller can receive an empty list even though the requested topic is present.

## Evidence and suspected cause

Run `python -B skills/vegabond-knowledge/scripts/search.py evaluate --project . --no-cache --cases` followed by each case path. In the game domain, the smoke-visibility question returned zero hits with a two-group minimum. The single term `연막` ranked K-GAME-TECH-VOLUME first. Inspect the [match threshold](../skills/vegabond-knowledge/scripts/search.py) and coverage of the other terms. For `UObject GC` in code, K-CODE-RESOURCE-OWNERSHIP ranked fourth with a three-result limit. These examples demonstrate different failure modes. No one cause was established for all misses.

## Suggested improvement

Replay the failed questions alongside negative controls when changing ranking or matching. Compare the full question with focused recovery and report the two outcomes separately. Keep these cases alongside the [earlier noise investigation](2026-11-30-natural-language-retrieval-noise.md).

## Review and verification

The repair updated bilingual search terms, compound topic recognition and filler-word handling. Case inputs, expected IDs and result limits are unchanged. The full smoke question now returns K-GAME-TECH-VOLUME first. The UObject GC query returns K-CODE-RESOURCE-OWNERSHIP third.

The [published-store regression](../skills/vegabond-knowledge/tests/test_published_references.py) replays eight existing suites. All 296 case executions passed on the 285-entry working store, including the previously missed cases and the negative controls. Suites overlap. These results do not estimate accuracy on new questions. A separate 1,050-entry SQLite test passed all 14 declared cases and the single-file update check. Independent maintainer acceptance is pending.
