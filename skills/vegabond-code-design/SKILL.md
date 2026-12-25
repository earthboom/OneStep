---
name: vegabond-code-design
description: Use when software work needs architecture, ownership, lifecycle, interface, concurrency, persistence, or migration decisions, including gameplay framework design and independently extensible game content, or when a software design is the requested deliverable.
---

# Vegabond Code Design

## Resolve the design

Inspect the [environment and callers](../vegabond-code/SKILL.md#identify-the-working-environment). Resolve ambiguity with a concrete input whose expected outcome changes. For consequential uncertainty, check the governing source or run a scoped prototype. Design-only work stops with the decision.

Identify the owner of each invariant, its lifetime, legal transitions and observers. Trace a normal use and a failure across interfaces, including partial writes, cancellation, concurrency, retries and cleanup where reachable. State what callers observe and what survives. Compare viable alternatives against the same constraints. Reuse established patterns for settled choices.

For games match [prior evidence](../../knowledge/game/K-GAME-RESEARCH-USE.md) to actual authority, platform and prerequisites. Derive the [new game foundation](references/gameplay-framework.md#plan-a-new-game-foundation) from representative play. Check [feature boundaries](references/gameplay-framework.md), [input and impact feedback](references/gameplay-framework.md#design-gameplay-feedback) and [world policy](references/world-lifecycle.md) for data evolution, streaming, frame budgets and offscreen behavior as relevant.

Define [delivery order](references/scope-and-delivery.md) for shared rules, migration and compatibility. Point to a public-path assertion that would catch a broken dependency. For a shared conversion, include an existing caller at risk and a distinguishing input with its expected result. Check the opposite boundary for overreach.

## Return the decision

Apply [design review](references/review.md) before dependent work. Explain [observable choices](../../agents/references/design-communication.md), tradeoffs and unresolved assumptions. Tie important claims to a check, environment and expected observation. Give measurable budgets where performance matters. Separate design evidence from [implementation verification](../vegabond-code/references/verification.md).
