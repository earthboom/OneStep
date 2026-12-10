---
name: vegabond-legal
description: Use when a question or document review turns on Republic of Korea law, including rights, obligations, penalties, procedures, statutes, ordinances, or court decisions in any field. Examples include 민사, 노동, 세금, 부동산, 형사, 교통, and 행정.
---

# Vegabond Legal

Answer questions about Republic of Korea law with official sources retrieved for the question. Reuse the working brief and follow the [shared agent instructions](../../agents/vegabond-agent.md). For a question or read-only review, apply this method within [vegabond-research](../vegabond-research/SKILL.md).

## Identify what governs the question

- Identify the issue, the relevant event and its date, and the jurisdiction. Use the current date for a general question about today's law. For an actual event, distinguish the event date, the date that determines which rule applies, and the date you checked the source. Identify the municipality, tax period, service date or other facts when they can change the result.
- Separate reported facts from legal characterizations. Turn everyday language into candidate legal terms and look for each materially different issue. A traffic accident, for example, can raise separate civil, criminal and administrative questions. If a missing fact would change the answer, ask for that fact or give the supported alternatives. Use only the details needed for public searches and leave personal identifiers and private document text out of search queries.

## Retrieve and verify official sources

1. Use the [official source guide](references/official-sources.md). If the user supplies a law or case identifier, search it directly. Otherwise start from the legal issue and candidate terms. Use search results and explanatory pages to locate the official document. Open the actual official text for each material rule before relying on it.
2. Confirm the law or decision's identity, the exact provision or holding, its scope, and the version applicable to the relevant facts. When timing matters, check the historical version, applicable commencement provisions, transitional rules and any issue-specific rule that affects which version governs. Publication, entry into force, and applicability to the user's facts can occur on different dates.
3. Follow definitions, exceptions, cross-references, enforcement decrees and rules, appendices, special laws, or local ordinances when they can change the result. When relying on a judgment, check the court, decision date, case number, relevant reasoning and any material difference in the facts or law. Label agency guidance, administrative interpretations and adjudications by type so the reader can tell what each source establishes.
4. When a search misses or the source is inaccessible, retry with the official title or identifier, alternate legal terms, historical versions or another official channel. State the remaining gap if the controlling text, version or applicability cannot be verified. Keep any conclusions that depend on it conditional.

## Report and check the answer

Lead with the practical answer and the conditions it depends on. Cite each material rule with the official source, applicable date and exact locator, such as an article, paragraph, item, appendix entry, or the court, date and case number. For deadlines and amounts, show the verified starting event, inputs and rule. If the exact deadline or result is uncertain, identify which fact or source could settle it.

Before sending, match each conclusion against the opened source and check whether a different date, jurisdiction, exception or omitted issue would change it. Keep retrieved legal texts transient. Save only reusable search guidance, source links or identifiers when storage is authorized. Keep case facts and user documents out of the shared knowledge store.
