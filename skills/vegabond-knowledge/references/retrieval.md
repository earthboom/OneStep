# Retrieval and synthesis

Use this reference for search options, related records, multi-source briefs and retrieval evaluation. Markdown details remain authoritative; catalogs and the disposable search cache are projections. Use the catalog's existing Python/PyYAML runtime; no external service is needed.

## Search a concrete question

Invoke the helper by its installed path; `--project` names the working store:

```text
python skills/vegabond-knowledge/scripts/search.py search --project . --query "메모리 풀링" --domain code --limit 3
python skills/vegabond-knowledge/scripts/search.py search --project . --query "callback shutdown" --store records
python skills/vegabond-knowledge/scripts/search.py search --project . --query "ownership" --context "engine=UE 5.8"
```

The default searches both stores, including resolved incidents, while excluding superseded primary hits. Repeat `--domain` or `--status` for alternatives. Explicit `--status superseded` includes that state. `--scope` selects a scope substring. A `--context key=value` filter uses exact case-insensitive text equality on an existing key; it is not a compatibility solver. An absent key remains with an unknown-applicability caveat. Select actual metadata values: unequal descriptions alone do not establish semantic incompatibility.

The helper expands maintained Korean/English aliases from [search_terms.json](../scripts/search_terms.json), then searches metadata and full canonical bodies. Identifiers, titles/keywords, triggers/symptoms and query coverage contribute to ranking. Repetition and recent dates do not create authority. Scores are lexical heuristics, not truth or applicability. Korean matches start at a word boundary and tolerate following particles/endings; a suffix inside another compound is not a match (`어미` does not match `종결어미`). Add useful unspaced compounds as explicit aliases rather than matching arbitrary internal substrings. General translation and semantic retrieval are not provided. Add aliases after observed misses, rather than collecting an exhaustive vocabulary.

Compact hits show ID, summary, scope/state, path/hash, matched fields/terms, coverage and a bounded snippet with a one-based line locator. Metadata-only matches identify the header. Read useful sections and original evidence before applying consequential advice. `total_matches` and `truncated` expose omitted candidates; vary the query, filters or limit when needed. Empty results mean no lexical match under the filters, not proof of absence.

Use `--offset N` to page primary search or `related` results beyond a result limit; limits range from 1 to 100. Continue until the relevant candidates are examined. Search's automatically attached relationship page starts at zero independently of the primary offset; page a specific ID with `related` for further edges.

Relationship pages retain traversed edges touching a returned candidate, even when the other endpoint ID is on another page. This preserves conflict and prerequisite types across page boundaries; retrieve an off-page endpoint by ID when necessary.

## Recover a natural-language lookup

Keep the user's request as the acceptance question. For a request with several consequential decisions, derive short queries for each decision instead of relying on one long query's top three hits to cover everything. The raw request can be tried first; compare the returned summaries, matched terms and useful sections with what the writer actually needs.

For fiction, use the craft guide (`knowledge/fiction/K-FIC-CRAFT-GUIDE.md`) to route general methods, the Korean expression guide (`knowledge/fiction/K-FIC-KO-EXPRESSION-GUIDE.md`) for language choices and evaluation (`knowledge/fiction/K-FIC-EVALUATION.md`) for passage-grounded critique, within the enabled reference scope. Example translations from intent to query:

| Actual decision | Focused query and route |
| --- | --- |
| Keep polite speech while changing intimacy or distance | `종결어미 높임법 말투 거리감` → Korean voice |
| Restrain grief through imagery and sentence movement | `한국어 비유 은유 환유` and `한국어 생략 문장호흡` → figuration and rhythm |
| Let an early object affect the final choice | `빌드업 복선 회수 진전` → buildup; compare setup and consequence |
| Judge enjoyment and meaning without inventing reader data | `원고평가 평가기준 독자반응` → evaluation |

If the needed topic is absent, or matches concern only a generic word, reformulate with the relevant guide's terms or open its named detail. Inspect scope and source limits before adoption; a returned work-specific record is not shared canon. Page or refine truncated results when an unresolved question or conflict requires it. If focused lookup and the guide still leave a gap, report that gap and continue only independent work. A missing match is not evidence that no material exists, and `retrieval_ok` measures command/source-check outcome, not answer quality.

In the existing task brief, retain the material query, consulted IDs/sections, applicability or rejection, and any recovery that changed the answer. The consuming specialist connects adopted principles to concrete artifact passages and checks them. Do not attach every reference to every scene, require a separate lookup report, or infer emotional success from retrieval counts.

## Original-source state

Every returned primary or related hit includes an `evidence_notice`: its `checked_at` is a recorded evidence date and its `sha256` identifies the local entry, not a fresh original-source check. For actual links to the internal source registry, `source_checks` lists each source ID with separate `access_status` and `identity_status`. Ordinary search reports `unbound` for location-free provenance or `not_checked` for a binding that has not been checked, and adds a caveat; it reads registry metadata without opening external originals or machine root settings. Other evidence links still require appropriate review.

When original identity matters and access is authorized, explicitly check the registered IDs linked by the returned page:

```text
python <search-helper-path> search --project <working-project> --query "bandaging occupied hands" --domain fiction --verify-sources --source-root <project-ID>=<authorized-absolute-path> --no-cache
```

The placeholders above are not default locations. In the actual consuming project, reuse an authorized task path or known project metadata before asking for a needed root. Do not establish external project connections in OneStep; `unbound` provenance does not ask for a root. Repeat `--source-root project=absolute-path` for distinct projects; it requires `--verify-sources` and applies only to this call. It overrides that project's persistent mapping without writing settings. Checks cover only source IDs linked by returned primary and related hits, deduplicated within the call; retrieve omitted candidates or resolve additional needed IDs explicitly with the [source helper](storage.md#portable-source-references). This is not full-evidence or automatic web verification.

The summary `source_verification` gives requested mode, source IDs, completed outcomes, successfully read files and status counts. Reconcile IDs against the evidence needed for the decision. `retrieval_ok` can be true while original verification is incomplete. Exit 0 means retrieval succeeded and any requested registered checks matched; exit 1 means a requested check is incomplete (`unbound`, `unconfigured`, `missing`, `unavailable`, `unversioned` or `mismatch`); exit 2 reports invalid input/registry/settings/ID. With no registered IDs, verification `ok` is null, never proof that all evidence was checked. Default retrieval with unchecked or unbound provenance can exit 0; preserve its caveats.

Access `available` means the bytes were read; identity `unversioned` means no expected digest exists. A current reading can support a current claim within scope, but cannot establish a historical snapshot. A hash match proves content identity only; inspect the source for meaning, authority and applicability. Neither search mode updates historical dates, expected hashes, entries or settings. Original-source outcomes are never cached and are recomputed on each explicit verification, even when the canonical search cache stays warm.

## Follow meaningful relationships

Entries may declare optional `relations` in canonical YAML, mapping these types to nonempty lists of real entry IDs:

| Type | Meaning |
| --- | --- |
| `requires` | Target supplies an essential prerequisite or contract. |
| `derived_from` | Target provides originating evidence, not independent corroboration. |
| `prevention` | Problem record points to preventive knowledge; its prevention state is unchanged. |
| `supersedes` | Source replaces target in the stated scope; retain the old detail and set its status appropriately. |
| `conflicts_with` | Reconcile the claims under their conditions; neither automatically wins. |

```yaml
relations:
  requires: [K-EXAMPLE-PREREQUISITE]
  derived_from: [R-EXAMPLE-EVIDENCE]
```

The catalog helper validates shape and target identity, including explicit cross-store targets in filtered runs. Search follows incoming and outgoing declared edges across stores/domains, including superseded candidates. Visited-ID tracking terminates cycles. These are editorial assertions, not inferred associations; follow existing prose links when the question needs them.

```text
python skills/vegabond-knowledge/scripts/search.py related --project . --id K-CODE-CONCURRENCY-LIFETIMES --depth 2 --limit 10
```

Search adds a separate one-hop relationship result by default; `--depth 0` disables it. Maximum depth is three per call. Bounded output reports truncation. Related candidates do not inherit primary-query filters or applicability: inspect their scope/state. Retrieve omitted conflicts or replacements before a dependent decision; limits do not justify omitting contradictory evidence. Continue necessary chains with individual IDs.

## Assemble and check the information brief

Use the shared [information-needs judgment](../../vegabond-scout/references/information-needs.md) before fixing the question set and before applying consequential results. It owns question completeness and adoption decisions; this reference owns finding and assembling evidence for those questions.

1. Split broad requests into answerable questions, recording required context/evidence in the existing brief.
2. Search each question across relevant stores. Begin with a few details; expand for unanswered questions, prerequisites, conflicts, replacements or failures. The initial three-detail allowance is not a completion limit.
3. Connect each material **claim/action → entry ID and useful section/line → original evidence → applicability → check**. Preserve cause/compatibility uncertainty, author choices and research limits. Separate proposed checks from demonstrated safeguards.
4. Reconcile overlap without counting a derived summary as independent evidence. Record conflicting claims and the conditions that could resolve them. Replacements govern only their documented scope.
5. Close every question as answered, conditional, conflicting or missing. Explain further lookup needs; reading the top hits alone is not completion.

Use the existing brief, not a global usage ledger. For multiple questions, `Question | Answer/action | IDs/evidence | Conditions/conflicts | Check/gap` is sufficient. Local entry hashes identify consulted bytes, not external-source truth or identity; use the existing source registry where needed.

Before storage, search the proposed question, synonyms and underlying cause across both stores. Review likely existing entries and relationships. Update an existing answer when it gains evidence/exceptions; keep incidents separate when conditions or causes differ. Never auto-merge by similarity. Validate, build affected catalogs and regenerate translations under the [storage procedure](storage.md).

## Disposable index and freshness

`.cache/onestep/search-v1.json` under the working project is Git-ignored here. It contains canonical text/hashes, never translations, generated rows or external originals. Do not commit it. Changed paths, sizes or modification times trigger rereading/revalidation; removed files disappear. Unchanged canonicals are reused without reopening them. Implementation/schema changes invalidate the cache. Atomic replacement avoids partial JSON; concurrent searches may replace each other's disposable snapshots and refresh on the next call.

Use `--refresh` after operations preserving file size and modification time, or when the snapshot is suspect: it rereads/hashes all canonicals, without checking external originals. Corrupt cache JSON is rebuilt. Invalid canonical metadata, duplicate IDs or unresolved declared relations produce explicit errors rather than successful partial results. Unavailable cache storage permits canonical results with a warning. `--no-cache` writes nothing and reads canonicals directly, for strictly read-only tasks.

Each query scans indexed text in memory; this is not an inverted or vector index. Measure representative growth before adding another engine. Timings and fixture results do not establish arbitrary future recall.

## Evaluate retrieval usefulness

```text
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/retrieval_cases.json
python -m unittest discover -s skills/vegabond-knowledge/tests
```

Versioned cases declare realistic questions, filters, required/forbidden IDs and result limits. Evaluation reports required-ID recall within limits, forbidden hits, returned IDs, snippet characters and query time; failures exit nonzero. Judgments are incomplete: forbidden-hit checks are not general precision. Extend cases after meaningful misses, bad matches, language failures, incompatible contexts or omitted conflicts. Do not alter expectations merely to fit ranking.

Unit/CLI checks cover body-only matches, resolved/superseded states, known/unknown context, incoming/cross-store relations, cycles/truncation, invalid data, cache refresh/deletion, translation exclusion and read-only use. The synthetic scale test records 1,000-entry cold/warm runs and checks retrieval, bounded output and zero warm rereads. Retain environment and limits in task evidence. Storage validation and retrieval evaluation are separate acceptance checks.

## Korean question expansion and candidate diversity

The maintained `concepts` in [search_terms.json](../scripts/search_terms.json) require combinations of observed fragments, including earlier material plus a final decision, or a speaker, addressee and sentence-ending action. Fragments start at a word boundary and allow Korean suffixes. Generic words such as number, reader, `어미`, `호흡`, `회수` or `거리` alone do not imply a specialized concept. For example, source text must not be inferred from the substring inside resource, nor literary payoff from collecting a stored item. Explicit aliases such as `높임말`/`존댓말`/`honorific` are retrieval alternatives, not a claim that their linguistic meanings are identical. `inferred_concepts` reports matched conditions; it is a query aid, not a confirmed interpretation of intent. Preserve the original question and check the returned evidence. This is bounded lexical expansion, not general Korean understanding. Extend positive variants and nearby negative cases together after an observed miss or misleading expansion.

Default search gives different exact bodies a turn before repeated copies, including distinct answers matching fewer query terms. It retains each candidate, its lexical score and coverage; scores and coverage need not decrease monotonically after this ordering. This trades some raw ranking priority for answer diversity, not semantic certainty. Only identical canonical bodies qualify after the parser's existing line-ending normalization, without additional case/whitespace/code normalization. Store, domain, kind, state, evidence date, cause/prevention dimensions, declared relations and context-caveat classes separate groups. Both endpoints of declared conflicts and replacements remain separate, including incoming edges outside the query filter.

This ordering does not merge records or certify interchangeable evidence. Scope and context may differ even with identical bodies. Hits expose their context and a bounded `similar_content` notice with other-match count, sample IDs and truncation. Inspect relevant variants before a version-, project- or authority-dependent decision. Resolve a sampled ID with an exact-ID query and open its canonical sections. `total_matches` still counts every matched entry; `--offset` reaches all candidates. The summary `diversity` reports eligible groups and variant matches, not semantic uniqueness or completeness.

Use `search --all-variants` to retain raw lexical order when examining individual variants or auditing the ordering. It applies only to search; relationships continue to traverse every declared ID without grouping. Differences elsewhere in a body are not grouped, even if they are near duplicates. No duplicate file, historical date or source fingerprint is rewritten. Snippets are produced only for the returned page, preserving literal locators and their 300-character bound.

For capacity decisions, use the [scale budgets, measurements and migration gates](search-scale.md). A passing 1,000-entry sentinel test is not evidence that natural-language retrieval, mixed-source judgment or tens of thousands of files will stay fast.

## Separate questions in one call

Repeat `--query` when the questions share a working project and filters. The helper loads the canonical or cached documents once. It ranks, pages, traverses relations and reports source status for each question independently, in input order. Use separate calls when different domains, stores or context filters are needed.

```text
python skills/vegabond-knowledge/scripts/search.py search --project . --store records --no-cache --query "reverse camera framing" --query "duplicate stop fade"
```

A single query keeps the usual top-level `results`. A multi-query response has one `index` and a `queries` list. Inspect each item's `results`, `gap`, `relations` and `source_verification`; process exit status covers the full request. In a web-only session, look up each question in the matching index and open the details by ID.

For a known entry, supply its complete ID. A literal ID takes precedence over topic words inside its name. For technical terms embedded in Korean, common attached particles such as `을`, `에서` and `으로` can follow ASCII names and IDs. Punctuation in names such as `UAsset.GetNameReference`, `Widget::Flush` and `C++` carries meaning. Other Korean morphology, project-specific synonyms and undocumented identifiers may still require reformulation.

For evaluation, `first_required_rank` gives the first declared relevant ID's position within the case's limit. `mean_reciprocal_rank` averages its reciprocal over cases with required IDs, counting a miss as zero. Check `required_recall` alongside it for multi-answer questions. Use `expect_empty: true` for a deliberately absent term in a controlled corpus. A forbidden-ID check alone allows other results. Keep tuning examples, subsequent independent probes and whole-process latency distinct when reporting changes.

At 1,000 canonical entries the normal CLI switches to a project-local SQLite candidate index. A warm lookup checks file metadata, reads matching candidates and traverses related IDs. File updates and deletions take effect on the next lookup. See [indexed search and recovery](search-scale.md#indexed-search-and-recovery) for cache behavior, fallback and measurement.

## Interactive search session

For follow-up questions that arrive during the task, keep one local helper running in the working project:

```text
python -B -X utf8 skills/vegabond-knowledge/scripts/search.py session --project .
```

Enter a question and press Enter to receive its complete JSON result immediately. Send the next question when needed. A caller can keep the child's stdin and stdout pipes open and exchange one UTF-8 line per request and one JSON line per response. A line starting with `[` is a JSON array of ordinary search options. Use that form for filters, an exact query starting with `[`, or an embedded newline. For example, these are two independent requests:

```text
뒤로 달리면 시점이 주인공을 앞질러요
["--query","음악 정지를 두 번 누르면 다시 재생되는 시점이 밀려요","--store","records","--limit","3"]
```

The project is fixed when the session starts. Startup lookup options provide defaults for every request. Each request checks current canonical files and closes its own index snapshot after ranking and evidence lookup. Inspect the response's `ok` and `error` for request failures. The session continues after an invalid request. Close stdin to exit (Windows terminal: Ctrl+Z then Enter; Unix terminal: Ctrl+D on an empty line). The first request also pays interpreter startup and, for a new corpus, initial index construction.

## Ordinary Korean questions

Pass the user's question directly to `--query` or the interactive session. Do not require a person to rewrite it into keywords first. The helper removes configured common words, strips bounded postpositions from otherwise unrecognized Korean tokens, expands bilingual aliases and applies conjunction-based concept hints. For example, a question about measuring a slow function before changing it can retrieve profiling guidance without containing its English title. Exact IDs and punctuated technical names retain their literal lookup behavior.

Specific recognized aliases receive more ranking weight than broad words such as dialogue, music or memory. An inferred concept requires at least one of its anchor groups to match a candidate; multiple inferred concepts use an OR condition. A long query with at least four groups and no specifically weighted alias requires two matching groups, except when a matched explicit technical literal provides a specific lookup. `expanded_terms`, `inferred_concepts`, `matched_terms` and `relevance_policy` expose the evidence. These rules apply consistently to scans and SQLite pages. Filtering can reduce the candidate count; pagination covers qualifying candidates.

This is bounded lexical retrieval, without an external model, exhaustive Korean morphology or automatic proof of relevance. An anchor can still occur incidentally in a different topic. Read scope, cause and Evidence before applying a result, especially lower-ranked hits. An empty response is a retrieval gap, not proof that a topic is absent. Do not confuse finding a required ID with precision of all returned hits.

Keep the preserved natural-question failures in regular validation:

```text
python skills/vegabond-knowledge/scripts/search.py evaluate --project . --cases skills/vegabond-knowledge/tests/natural_language_cases.json
```

See the [controlled repair evaluation](../tests/benchmarks/2026-11-30-retrieval-repair.md) for existing and subsequent questions, residual noise and same-corpus caller latency. Its frozen test inputs must remain separate from vocabulary tuning, and subsequent measurements must identify any probes used to revise the implementation.
