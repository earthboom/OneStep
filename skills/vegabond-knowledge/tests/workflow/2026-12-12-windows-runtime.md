# Windows search runtime replay, 2026-12-12

The [previous review](2026-12-12-common-guidance.md) and five substantive information-needs cases all encountered the same launch failure. This follow-up used the [launcher](../../../../tools/codex_cli.py) and the Windows read-only sandbox in npm Codex CLI 0.163.0. All runtime setup stayed inside the ignored checkout cache. The launcher performs no installation.

## Controlled checks

1. The prepared uv environment with CPython 3.14.3 passed a parent import. In the sandbox, both bare python and its absolute venv path failed in the uv trampoline with error 5. Its user-local base was inaccessible. The packaged 3.12.16 interpreter ran there.
2. A standard venv from that interpreter still failed reading yaml/__init__.py. A hard link to the uv user cache was present. Reinstalling the same cached PyYAML 6.0.3 wheel with copy mode removed the link and the isolated parse succeeded.
3. Launching through the old uv parent exposed a second dependency on the inaccessible base through PYTHONHOME. The new interpreter worked with environment settings ignored. The launcher now drops that override from a Windows child with a selected runtime. The parent and sandbox policy stay unchanged.
4. The [read-only check](../../../../tools/check_search_runtime.py) passed from the default interpreter, the old uv venv and the new standard venv. Each selected python-win and returned four valid pages from 295 entries. A separate -S call without PyYAML returned exit 2 and pointed to the prepared candidate. See the [setup and recovery guide](../../../../tools/codex_cli.md).

## Replays

Nine previously failed CLI lookups ran successfully from their original synthetic project directories, with their frozen search helpers and queries. Callback and testimony contributed two commands each, combat contributed two across game and planning, provider and retention one each, and review one with two queries. Each command returned success for both stores. An empty records page was valid in fixtures with no matching records. These were command replays, not nine new model runs.

One fresh read-only gpt-6-sol review received the ordinary [fixture request](prepare.py). Public event trace SHA-256 prefix was dab2962aefaf6ee6. Item 6 returned the v2 contract and both incident IDs on the first search. Item 9 opened the original material. Items 11 and 12 checked the passing ordinary test and reproduced the 111 to 113 restart delay. The answer excluded the version 1 rule. The previous trace 55cc2ae76b5d5de3 failed before Python at item 13.

All 17 tools, 19 portable and 119 knowledge tests passed on Python 3.12.16. K-CODE-AI-CHANGE-QUALITY informed the CLI boundary check. R-CODE-PY-ISOLATED-STDOUT-ENCODING informed explicit UTF-8 and Unicode checks, without attributing the earlier launch failure to encoding. K-CODE-AGENT-INSTRUCTION-AUDIT informed inspection of actual outputs.

The result covers this installed Windows package and checkout. The venv needs its base interpreter after updates. Raw shells outside the launcher retain their own PATH. The separate Desktop process creation error is outside this fix.
