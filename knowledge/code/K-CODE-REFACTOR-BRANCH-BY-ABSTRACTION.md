---
id: "K-CODE-REFACTOR-BRANCH-BY-ABSTRACTION"
title: "Replace a framework service while preserving caller behavior"
summary: "Capture observable behavior before replacing a dependency. Move callers in groups and keep only one writer for shared effects."
kind: "method"
scope: "Incremental framework replacement with UE 5.9 test examples."
keywords: ["Branch by Abstraction","characterization test","contract test","incremental migration","refactoring","리팩터링","회귀 테스트","점진적 교체","동작 보존"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-API-CONTRACTS","K-CODE-CHANGE-TESTS"]}
---

# Replace a framework service while preserving caller behavior

## Guidance

Capture observable behavior before replacing a dependency. Move callers in groups and keep only one writer for shared effects.

Branch by Abstraction introduces a contract through which implementations can coexist during migration. A characterization test records what callers currently observe. A contract test states what every replacement must guarantee. Start with one caller, compare results and timing, migrate the rest, remove old registration and reconsider whether the temporary abstraction still earns its cost.

## Applicability and exceptions

Do not freeze an accidental bug as a requirement. For irreversible effects compare pure decisions or isolated fixtures. A second live writer would change the outcome under test.

## Checks

Compare success, no-op, rejection, timeout, retry, shutdown and restart. Count writes, subscribers and callbacks. Switch back before retirement and verify no duplicated effect. Build with the previous implementation excluded.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Martin Fowler - Branch by Abstraction](https://martinfowler.com/bliki/BranchByAbstraction.html)
- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)

See also [K-CODE-API-CONTRACTS](K-CODE-API-CONTRACTS.md), [K-CODE-CHANGE-TESTS](K-CODE-CHANGE-TESTS.md).
