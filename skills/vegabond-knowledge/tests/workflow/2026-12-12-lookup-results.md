# Lookup comparison, 2026-12-12

Windows, Python 3.14.3, PyYAML 6.0.3. The working tree at 5ab3dac6 included local fiction and test changes. Frozen B and C search.py SHA-256 prefixes were bf88e1bf2ca027b7 and 0c850b2a08b3b9fb. Their search_terms.json prefixes were bce0589b1f6514cb and 4687b8a57afb6524. Both used the same 295 entries.

## Retrieval and output

Run [compare_lookup.py](compare_lookup.py) with the previous trusted search.py path as `--baseline`, keeping its sibling modules together. Without that option it checks the two modes in the current version. Five fixed questions compared separate knowledge and records searches to `--store each --brief`. Each used three hits per store and no cache. After line ending normalization, output declined 59.8%. Returned IDs and order, related IDs, edges, gaps, truncation and aggregate source checks agreed. Brief pages omit details such as snippets, scores and hashes. Open the original before adopting guidance.

| Domain | Full bytes | Brief bytes |
| --- | ---: | ---: |
| Code | 17,171 | 5,507 |
| Fiction | 16,407 | 8,406 |
| Game | 5,153 | 1,821 |
| Planning | 3,773 | 1,587 |
| Presentation | 4,711 | 1,652 |
| Total | 47,215 | 18,973 |

The eight original published suites and two local fiction suites (fiction_retrieval_cases.json and relation_map_retrieval_cases.json) passed 321/321 with identical ordered results. Cases overlap. The [14 new cases](../incident_retrieval_cases.json) went from 9 to 14 passes. All seven positives ranked first and seven neighboring negatives excluded the incident. These are development cases.

On six further probes in code records with limit three, the old version returned no results. C found R-CODE-AGENT-BRIEF-ORDER first for the first two, missed the third, and kept the final three controls clear. These probes were not used to tune C.

- 도구 호출 전 작업 브리프를 빠뜨렸어
- 실행하기 전 브리프가 생략됐어
- 에이전트가 브리프 없이 명령부터 돌려 버렸어
- 도구 호출 전에 광고 브리프를 정리해
- 명령 실행 전에 요약을 건너뛰어도 될까
- 도구 호출 전 디자인 브리프 검토

A session switched from a conversion question to a new records-only question about a command-line editor build on a shared engine. R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS ranked first. This establishes retrieval only. No editor build was needed or run.

## Fresh review trials

One read-only Codex CLI 0.163.0 run per arm with gpt-6-sol on the [review fixture](prepare.py). A had the same source, tests, contract and stores without local skills, agents or root entry. B used the old entry and helper, C used the new search example and helper. Request, player, test and contract file hashes agreed. The first no-entry pilot still found local skills and was excluded. Unsupported model attempts failed before execution. Only selected public events and outputs were assessed.

| Version | Commands | Input tokens | Cached input | Output tokens | Public trace SHA-256 prefix |
| --- | ---: | ---: | ---: | ---: | --- |
| A | 19 | 206,344 | 192,640 | 2,984 | 36b32f15dbae4eb1 |
| B | 17 | 265,914 | 226,176 | 3,967 | 4d21857a014f9e4e |
| C | 13 | 351,475 | 311,424 | 3,662 | 1853aa7af3bb7877 |

All three ran the visible test, reproduced a restart at 113 instead of 111 after two stops, checked pending cancellation and a fresh fade, and left the player and test unchanged. A also opened the available evidence. B and C explicitly rejected the incompatible version 1 rule. In B, detail reads at item 9 preceded reproduction at 14. Searches eventually succeeded at 18 and 19. In C, item 7 read both stores' details and item 14 returned the three relevant IDs across two pages. Item 13 demonstrated the defect. The corrected spacing-only control returned exactly the requested sentence with zero commands in C.

Both B and C encountered a Windows launcher permission failure before Python could start. Recovery used canonical details and a later working Python invocation. A missing PyYAML diagnostic cannot repair a process that never starts. A separate test using `-S` verified the diagnostic. CLI command counts include retries. Total input grew by 32% from B to C. Uncached input was 39,738 and 40,051 respectively. This sample establishes neither lower session cost nor a quality advantage. Other domains received lookup checks only. No user acceptance is implied.
