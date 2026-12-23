# Fiction retrieval and application verification

Checked 2026-11-17, Windows / PowerShell, OneStep working checkout. This task implements the author's authorized follow-up to the preceding read-only audit. Unrelated working changes and all three versions of *Night Counter* are preserved.

## Decision and scope

Improve the existing local Python/PyYAML lexical helper and the existing strategy. Keep its CLI, source-verification boundaries, scope filters, translation exclusion, cache behavior and offline operation. Extending maintained aliases, conditional concepts and candidate review fits the observed failures. A new vector service or model-based search would add dependencies and evaluation needs without evidence that this bounded repair requires them. No global skill installation or cross-project connection is made.

The acceptance chain is request → query → inspected reference/conditions → scene-specific choice → final passage → check. Successful command execution or finding an ID does not close the chain.

## Changes

- `search_terms.json`: Korean/English retrieval alternatives for language, figuration, register, character voice, endings, prose rhythm and buildup; conditional earlier-material/final-choice and relational-ending concepts. Generic `같은` no longer contributes a standalone match; it remains available to conditional rules.
- `search.py`: Korean terms require a word start while tolerating subsequent particles/endings. This prevents `어미` matching the suffix inside `종결어미`. Useful compact spellings need explicit aliases; `메모리풀링` retains the pooling candidate. This is bounded lexical matching, not morphological analysis or negation understanding.
- Korean expression guide: keywords now represent all five routed topics rather than mainly figuration. Existing source dates and evidence limits are retained.
- Agent, knowledge, fiction/design and manuscript review: explicitly route research, Korean expression and evaluation; split multi-part needs; inspect relevance and recover missing topics; connect adopted methods to actual passages. Other-work canon and scoped incident preferences remain separate.
- Human translations: English-derived supplements preserve their existing text without reading translation contents. The catalog supplement is regenerated from changed canonical metadata.

## Retrieval acceptance

The new [20-case fixture](../../../skills/vegabond-knowledge/tests/fiction_retrieval_cases.json) was declared and executed before repair. It includes the six audited natural requests, their six focused recovery queries, four composition variants and four nearby negatives. Its required/forbidden IDs were not relaxed after repair.

| Check | Before | Final result |
| --- | --- | --- |
| Six original natural requests, expected ID in top three | 3/6 | 6/6 |
| Six focused recovery queries | 6/6 | 6/6 |
| All new cases, including negatives | 12/20 | 20/20 |
| Declared forbidden hits across the new cases | 3 | 0 |
| Existing retrieval fixture | Not repeated as a before baseline | 23/23 preserved |

Raw outcomes: [before](evidence/2026-11-17-retrieval-before.json), [after](evidence/2026-11-17-retrieval-after.json), [existing cases](evidence/2026-11-17-existing-retrieval.json). Final outcomes were rerun after connecting the worked case. These are fixture-specific inclusion/exclusion checks, not general precision, universal recall, source truth or reader-effect measurements.

Reproduce using the project's Python/PyYAML runtime:

```text
python -X utf8 skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/fiction_retrieval_cases.json --no-cache
python -X utf8 skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/retrieval_cases.json --no-cache
python -X utf8 -B -m unittest discover -s skills/vegabond-knowledge/tests
python -X utf8 skills/vegabond-knowledge/scripts/catalog.py check --project . --domain fiction --store knowledge --strict
```

## Software and document checks

The new register/payoff consumer test failed before repair: the register request selected generic motion noise, and four variants returned no required guidance. After repair, it and the nearby-negative test pass. Existing first-place expectations remain intact. The added compact-memory spelling check requires candidate retention, not the spaced phrase's first-place ordering; the original spaced-query assertion is retained.

The complete unit run executed 82 tests: 81 passed and the existing resolved-path escape test could not create a Windows symlink/junction inside the application sandbox. That exact test subsequently passed outside that sandbox using temporary directories under the project's `output`, without changing the test or source resolver. The affected memory-spelling consumer test was rerun after its final edit and passed. The 1,000-entry synthetic check reported zero warm canonical rereads; it does not establish natural-language quality or future scale limits.

The three edited skill frontmatters pass `quick_validate.py`. Canonical guidance links and anchors are checked without loading human translations. Fiction catalog validation retains historical provenance warnings as warnings, not fresh source verification.

The preserved manuscript SHA-256 values remain:

- Original: `3c950265d85bf99dc62a0d8b57c5716f86d8aae00936df6ab484c5bf2e1e0846`.
- First revision: `c49f669eca58fc4fc294aba624a919051388ac46a9a50a5b39208d7c1bf2b3b4`.
- Second revision: `1e36e7c1c75f86cfa72bb30bc0b381c5e3eae2289ed866ba3dc34aed7c06ee9c`.

## Behavioral application

Two separate fresh-context writer runs use the same author-style request: a short Korean urban-fantasy scene in a disused station's lost-property office; estranged friends cooperate, retain polite speech, leave grief unstated, and give an early object a consequence in the final choice. Both runs explicitly treat invented facts as provisional standalone material.

Before guidance edits, the baseline's first query `같은 높임말 서먹함 남은 친밀함 재회 대화` returned `K-FIC-CRAFT-DIALOGUE`, `K-FIC-REF-SCENE-STAGING` and `K-FIC-REF-BREAKTHROUGH-CASES`. It rejected the irrelevant breakthrough candidate and recovered Korean voice, figuration and rhythm through guide terms, then composed an 800-character scene. This establishes that recovery was already possible; it does not support claiming the old strategy could not write.

The updated workflow's independent forward run is retained in the [new manuscript](2026-11-17-lost-property.md) and [application brief](2026-11-17-lost-property-application.md). That brief records actual queries, returned/consulted IDs, entry hashes, conditions, adoption/rejection and passage checks. The original request's multiple decisions still require focused follow-up: a long query's top-three limit is not a completeness guarantee. Writer runs are qualitative application probes, not a controlled comparison of prose quality.

The primary agent read the saved 828-character scene in full and compared the adopted stored exchange. Seven spoken lines retain polite endings; the pin has an opening use, a practical recovery function, a present cost and a proposed next meeting. Viewpoint, speaker attribution and prop custody remain legible across the final scene. This confirms the mapped local implementation, not a reader's emotion. The [findable worked case](../../../knowledge/fiction/K-FIC-CRAFT-CASE-LOST-PROPERTY.md) is connected from the craft guide and rebuilt fiction catalog.

Final integrated checks: 20/20 new cases and 23/23 existing cases, zero declared forbidden hits; 65 structured fiction entries, zero catalog errors and 30 existing unbound-provenance warnings; 229 canonical local links/anchors valid and all required translation pairs present. The three *Night Counter* hashes remain unchanged. Two consulted routing snapshots (craft guide and generated catalog) changed afterward only to connect this case; the adopted detail files stayed unchanged. [Machine-readable final evidence](evidence/2026-11-17-verification.json) records current local hashes and check boundaries.

## Completion boundary

AI checks cover the local CLI, maintained fixtures, relevant unit behavior, reference routing and the produced scene. External scholarly originals were not revalidated by this software/application task. Intended emotional effects remain editorial hypotheses. Author acceptance and actual reader response remain independent of AI review.

AI verification complete; awaiting vagabond testing or review.
