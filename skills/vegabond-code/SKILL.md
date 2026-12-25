---
name: vegabond-code
description: Use when implementing software or gameplay content, repairing defects, refactoring, or investigating code and runtime behavior in any language or engine, coordinating design when needed.
---

# Vegabond Code

## Identify the working environment

Trace the public entry point, callers, tests, build settings and runtime. Identify the actual component and language from that evidence. Use a project glossary only when two readings would reverse the verdict for a concrete case. Check its contract and caller. For a settled local change use [local implementation](references/local-implementation.md).

For C++ read [project guidelines](references/cpp-project-guidelines.md) before implementation. Preserve Unreal asset ownership and editor settings. Consult the relevant [C++ details](references/cpp-implementation.md) for language features, public APIs, ownership, patterns or optimization. Check [game evidence](../../knowledge/game/K-GAME-RESEARCH-USE.md) against the actual engine, platform, state authority and symptom.

## Choose the design depth

Use [design](../vegabond-code-design/SKILL.md) for unresolved ownership, lifecycle, concurrency, persistence, integration, migration or public behavior. For staged changes define [compatible delivery boundaries](../vegabond-code-design/references/scope-and-delivery.md) across consumers.

Before new game scaffolding settle [foundation decisions](../vegabond-code-design/references/gameplay-framework.md#plan-a-new-game-foundation). For existing games reuse extension points and check [feature dependencies](../vegabond-code-design/references/gameplay-framework.md#make-feature-dependencies-explicit). Revisit design when a shared contract changes.

## Implement or investigate

Reproduce the defect or establish an independent expected result. For competing explanations choose a distinguishing observation. Follow [verification](references/verification.md) for the affected build, tests and runtime. Trace each changed decision through a real caller, including any existing caller at risk from a shared conversion. Reuse assertions that catch the plausible regression. Where coverage is missing, test both sides of the boundary and check preserved behavior, error state and retry.

For games run the relevant [regressions](references/verification.md#gameplay-regression-checks), [feedback checks](references/verification.md#gameplay-feedback-checks) for input, impact and asset changes, and [runtime checks](references/world-lifecycle-verification.md) for data, streaming, pooling, rendering budgets and NPC lifetimes.

## Hand back

Report the observed public behavior, evidence and remaining gaps. Distinguish static findings from executed checks.
