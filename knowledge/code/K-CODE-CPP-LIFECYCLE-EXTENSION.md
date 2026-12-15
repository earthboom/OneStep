---
id: "K-CODE-CPP-LIFECYCLE-EXTENSION"
title: "Protect common lifecycle work while allowing feature policies"
summary: "Keep indispensable sequencing in one entry point. Use a hook for a stable subtype contract and a policy object for independently varying behavior."
kind: "reference"
scope: "C++ standard library and language. Working draft, verify the target language edition."
keywords: ["virtual","override","final","Template Method","Strategy","polymorphism","SOLID","LSP","상속","다형성","확장 지점","템플릿 메서드"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-API-CONTRACTS","K-CODE-ABSTRACTION-COST"]}
---

# Protect common lifecycle work while allowing feature policies

## Guidance

Keep indispensable sequencing in one entry point. Use a hook for a stable subtype contract and a policy object for independently varying behavior.

C++ virtual enables dynamic dispatch. override makes a missing override a compile error. final prevents a further override of that function. A Template Method can reserve validation and cleanup around a small hook. A Strategy can vary selection independently of the surrounding lifecycle. Document whether the hook may fail, complete synchronously or trigger another call. Mark state consistently before handing control out.

## Applicability and exceptions

A matching signature cannot guarantee substitutability. Prefer a value or function for a single calculation without independent state. A final function does not prevent misuse through a different public entry point.

## Checks

Run the same caller against two policies. Cover rejection, cancellation during the hook, a repeated end request and reuse. Verify exactly one cleanup for every acquired resource and none for unacquired ones.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [C++ draft class.virtual - virtual functions and specifiers](https://eel.is/c++draft/class.virtual)
- [C++ draft class.abstract - abstract classes](https://eel.is/c++draft/class.abstract)
- [Microsoft C++ - object lifetime and RAII](https://learn.microsoft.com/en-us/cpp/cpp/object-lifetime-and-resource-management-modern-cpp?view=msvc-170)

See also [K-CODE-API-CONTRACTS](K-CODE-API-CONTRACTS.md), [K-CODE-ABSTRACTION-COST](K-CODE-ABSTRACTION-COST.md).
