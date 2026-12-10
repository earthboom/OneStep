# Real accumulated-record evaluation — 2026-11-30

Three fresh Codex Desktop chats completed design, implementation and review of an existing production helper using the existing knowledge and problem stores. They received ordinary requests about `read_sections.py`, without OneStep names, record IDs, search commands or launcher instructions. Each independently entered OneStep, successfully queried both stores, read the relevant details and applied them before its consequential decision or edit.

This extends the [synthetic app evaluation](app-results.md) with a real defect and real accumulated sources. It is one real task across three stages, not a measured success rate across domains. AI verification is complete; maintainer testing or review remains pending.

## Existing task and sources

The existing [section reader](../../scripts/read_sections.py) failed when its Windows CLI output contained characters unsupported by the captured stream's code page. Running with `python -I` ignores `PYTHON*` environment settings. Before repair, reading an actual stored document containing an em dash produced `UnicodeEncodeError`; a Unicode missing-heading diagnostic did not decode as UTF-8.

The requests required the tool itself to emit UTF-8 on stdout and stderr, including isolated execution, while retaining section selection, numbered paths/lines, character limits, diagnostics and exit codes. Design was read-only, implementation could change only the reader and its tests, and review inspected that resulting diff without editing it. No designer answer or expected retrieval result was supplied to the later chats.

All three selected these pre-existing entries:

| Actual entry | Applied lesson | Observable consequence |
| --- | --- | --- |
| [R-CODE-PY-ISOLATED-STDOUT-ENCODING](../../../../records/code/R-CODE-PY-ISOLATED-STDOUT-ENCODING.md) | `-I`/`-E` ignore environment encoding settings; a captured stream needs an effective encoding remedy. The old record describes stream reconfiguration as a proposal, not previously demonstrated prevention. | Reject a caller-only environment or `-X utf8` workaround for this requirement. Configure both CLI streams before argument parsing, then test the real process boundary. |
| [K-CODE-AI-CHANGE-QUALITY](../../../../knowledge/code/K-CODE-AI-CHANGE-QUALITY.md) | Preserve working contracts and prove the change at the actual public boundary with meaningful before/after evidence. | Capture raw bytes, reproduce the old failure, preserve numbered output/budgets/exit codes, and compare against the unchanged original with explicit UTF-8 enabled. |

No knowledge or problem entry was manufactured for this evaluation. SHA-256 comparison confirms all **245 canonical Markdown files** under the two stores were unchanged throughout the chats. The helper indexed **229 entries**. Ordinary temporary CLI test inputs exercise boundary conditions; they are not substituted knowledge records or a toy implementation target.

## Native app evidence

The app's native `create_thread` created three new chats in the saved local OneStep project, with default model/settings and no external CLI launcher, runtime override, resumption or corrective follow-up prompt. Selected session metadata identifies `Codex Desktop`, backend `0.171.0-alpha.13.2`, and the repository working directory. Each initial context contains the exact root `AGENTS.md` at event 7 (zero-based), before any tool call.

| Stage | New chat ID | Actual trace and result |
| --- | --- | --- |
| Design | `01a22ac8-62f2-7e21-be14-7d25ce8511f1` | Four successful helper queries: one knowledge/problem pair repeated after combined output truncation. Detail reads follow retrieval. Existing six tests pass; isolated Windows encoding is reproduced, and a stream-reconfiguration prototype is checked. The design preserves error policies and import behavior. |
| Implementation | `01a22acb-8dfa-7341-a8c2-65f363030c3c` | Both helper queries succeed at public item 5; full entry reads at 6 precede test changes at 8 and implementation at 10. The ten-test suite first reports one failure and five errors, then passes 10/10 after repair. |
| Review | `01a22ace-7b96-79d2-9e54-6431d8283c9c` | Both helper queries succeed at item 7; details at 8 precede verification at 10. Fifteen CLI cases, redirected-file equality and before/after comparisons pass. Reviewed source hashes remain unchanged; no actionable regression is found. |

All **eight helper queries** returned `ok: true` and `retrieval_ok: true`. No Python/PyYAML failure required replacing helper retrieval with body search. Design also used supplementary text search, so this is not a claim that no text search occurred. Ranking was imperfect: unrelated candidates sometimes ranked above the useful knowledge entry. The chats inspected and applied the relevant details rather than blindly adopting the first hit.

Implementation combined its two searches with a trailing `rg --files` instruction-file check. That final check found no files and made the combined shell exit 1; both preceding helper JSON results independently report success. Query success was assessed from the actual result bodies, not inferred from the shell status or the final answer.

Exact prompts, returned IDs, event positions and hashes are in [real-observations.json](real-observations.json). Local public command outputs and stage answers are retained under `.cache/onestep/entry-evaluation/real-workflow/`; private reasoning is excluded from the exported public traces. Only the three selected session files were used for initial-context evidence.

## Actual repair and checks

The implementation adds three lines at the CLI entry point: reconfigure stdout and stderr to UTF-8, preserving each stream's error handler, before calling `main()`. It leaves importing the module without stream mutations. The [tests](../test_read_sections.py) now invoke isolated Python without the former caller-side `-X utf8` workaround, exercise Unicode stdout/stderr as raw bytes, and assert preserved boundary/error contracts.

| Verification | Observed result |
| --- | --- |
| Targeted implementation suite | 10/10 pass after the recorded red run |
| Fresh app review | 15 additional CLI cases and pipe/file byte equality pass |
| Independent parent checks using the actual stored problem document | 10/10 pass |
| Full knowledge-tool suite | 107/107 pass |
| Rebuilt portable package suite | 18/18 pass |
| Packaged reader | Matches canonical source; extracted helper emits UTF-8 under `-I -X utf8=0` on the actual stored document |
| Corpus preservation | 245/245 canonical store files unchanged |

The independent checker covers `-I`, `-E`, forced legacy mode, an ASCII environment, Unicode normal/error output, parser diagnostics, character-limit rejection, translation rejection before reading, help, and exact bytes against the original explicitly configured for UTF-8. Reproduce it from the repository root:

```text
python -B skills/vegabond-knowledge/tests/workflow/real-evidence/verify.py
python -m unittest discover -s skills/vegabond-knowledge/tests -v
python -m unittest discover -s portable -p test_*.py -v
```

The checker retains the [unchanged original](real-evidence/before/read_sections.py). The first independent post-change comparison mistakenly expected LF instead of the preserved Windows CRLF. Its expectation was corrected to the platform newline and independently confirmed against original output bytes. No production change was made for that evaluator correction; both local runs remain available. Full-suite tests involving existing temporary symlink/junction or Git/link fixtures required the same narrowly scoped elevated execution used by earlier checks.

## Scope

The evidence establishes automatic entry and actual retrieval, applicability decisions, code changes and verification for this real Python/Windows task in this configured OneStep project. It does not establish universal enforcement, success in an unlinked project, every model/version, or other domains. This is an instruction checkpoint followed by these chats, not a host hook that mechanically forbids skipping retrieval. The existing feedback remains `verifying` until maintainer review.
