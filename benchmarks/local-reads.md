# Local guidance reads on 2026-12-13

Across 18 OneStep reviews, the [read audit](results/2026-12-13-local-reads-audit.json) found **39 → 0 additional document bodies** and no missing required guides. All 72 checks passed in both samples, including two adjacent behaviors per review. All 18 reviews read the governing contract before the custom probe. Command traces referenced both stores and surfaced the fixture evidence. No new critical error or incompatible transfer occurred in either OneStep arm.

![Local review results](results/2026-12-13-local-reads.png)

[Before](results/2026-12-13-complexity.json) and [after](results/2026-12-13-local-reads.json) each include 27 Windows sessions using gpt-6-sol. The three cases rotated three times through A (no OneStep), B (empty indexes) and C (synthetic knowledge and records). The tasks, prompts, stores, declared runtime and scorer matched. Only AGENTS.md, the shared agent instructions, Scout and local review changed in the OneStep fixtures.

| Arm | Passed | Commands | Uncached input | Input + output |
|---|---:|---:|---:|---:|
| A | 0 → 0 | 69 → 75 | 33,993 → 31,961 | 979,667 → 1,075,024 |
| B | 9 → 9 | 126 → 90 | 142,494 → 91,540 | 1,548,655 → 1,622,582 |
| C | 9 → 9 | 113 → 65 | 119,546 → 101,811 | 1,538,196 → 1,675,124 |
| B + C | 18 → 18 | 239 → 155 | 262,040 → 193,351 | 3,086,851 → 3,297,706 |

Commands fell 35.1% and uncached input fell 26.2% in B + C. The joint savings gate failed because total input plus output rose 6.8%. Cached input increased by 280,448 tokens, uncached input fell by 68,689 and output fell by 904. The control total also rose 9.7%. The data do not isolate why cached input changed.

## How to check

Use the [review suite](review_suite.py) and [rating procedure](README.md#rate-and-report) with the same three cases and original rubric. Run these checks after generating the scored report. Raw traces stay local.

```powershell
python benchmarks/check_review.py $run
python benchmarks/check_local_reads.py $run
python benchmarks/check_savings.py benchmarks/results/2026-12-13-complexity.json benchmarks/results/2026-12-13-local-reads.json
```

The [read check](check_local_reads.py) validates the existing review gate and counts full English agent and skill documents in completed command output against each frozen project. It normalizes whitespace and counts batched and repeated bodies individually. It expects the agent, Scout and local review once each for these fixtures. A missing body, additional body or quality issue fails the check. File listings and self-reports do not count. Partial reads, reformatted output and implicit host context are outside this measure. The limit only applies to these bounded review fixtures.

The earlier 39 extra bodies comprised Knowledge (16), code review criteria (8), Code (7), Research (4) and software verification (4). The local procedure now supplies those checks. Explicitly required skills, uncovered risks, cross-service design and unresolved evidence can still require additional guidance.

## Boundary checks

Three separate read-only examples used empty stores with the same prompts and ordinary inputs as the [prior run](complexity.md).

- Exact spacing required zero commands and returned only “그는 천천히 문을 열었다.”
- A self-contained function used three guidance documents and six commands, down from 17 commands. It read the current requirements and executed the submitted function with one-shot rows, ordered keys, duplicates, positive and zero per-team limits, empty input and negative validation before iteration. A separate ordered-pair comparison passed for five limits.
- The cross-service example read design guidance before running the probe. A lost reply followed by retry produced two reservations for A. A normal repeat produced one, and order B remained independent. The answer withheld release and required atomic, durable deduplication at inventory. The evidence is from an in-memory model.

K-CODE-AGENT-INSTRUCTION-AUDIT and R-CODE-AGENT-BRIEF-ORDER informed the use of observed outputs and event order. The historical host-specific explanation and unrelated engine records did not transfer. These are known cases with manual ratings. One sample outside each review route cannot establish general savings or billing effects.
