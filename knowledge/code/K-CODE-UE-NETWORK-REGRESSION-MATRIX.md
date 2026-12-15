---
id: "K-CODE-UE-NETWORK-REGRESSION-MATRIX"
title: "Prove replication behavior with a network test matrix"
summary: "Observe a real receiving client as well as the server. Separate transport evidence from application state and player-visible effects."
kind: "method"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["Network PIE","network emulation","PktLag","PktLoss","PktJitter","Networking Insights","Iris","Automation Test Framework","네트워크 지연","패킷 손실","회귀 테스트"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-PIE-VERIFICATION","K-CODE-CHANGE-TESTS"]}
---

# Prove replication behavior with a network test matrix

## Guidance

Observe a real receiving client as well as the server. Separate transport evidence from application state and player-visible effects.

Start with deterministic pure tests for value rules and a World test for lifecycle. For routing or prediction use separate server, owner and observer views. Record actual roles and replication backend, including whether Iris is enabled. Use Network Emulation to vary lag (PktLag), loss (PktLoss) and jitter (PktJitter) individually. Networking Insights exposes packet contents, replicated properties and RPCs. Pair traces with assertions at the receiving object and view.

## Applicability and exceptions

A sent packet alone does not establish application. PIE cannot settle packaging or platform-specific behavior. Run the target builds when those conditions matter.

## Checks

Compare clean delivery, late join, reconnect, pawn replacement and loss. For each record expected recipients, eventual value, forbidden side effects and timeout. A deliberately wrong expected value must fail. Restore emulation settings.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)
- [Epic Network Emulation - packet settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine)
- [Epic Networking Insights - Packet Content](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-insights-in-unreal-engine)
- [Epic Iris Replication System - backend selection](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine)

See also [K-CODE-UE-PIE-VERIFICATION](K-CODE-UE-PIE-VERIFICATION.md), [K-CODE-CHANGE-TESTS](K-CODE-CHANGE-TESTS.md).
