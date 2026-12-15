---
id: "K-CODE-CPP-VECTOR-BORROW-INVALIDATION"
title: "Keep identity across vector growth and erase"
summary: "Resolve a stable key after structural changes. Separate element location from ownership of any pointee."
kind: "reference"
scope: "C++ standard library and language. Working draft, verify the target language edition."
keywords: ["std::vector","reserve","erase","iterator invalidation","RAII","std::unique_ptr","포인터 무효화","재할당","객체 수명"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-RESOURCE-OWNERSHIP"]}
---

# Keep identity across vector growth and erase

## Guidance

Resolve a stable key after structural changes. Separate element location from ownership of any pointee.

std::vector reallocation invalidates all element references, pointers and iterators. Without reallocation, insertion invalidates those at or after the insertion point. erase invalidates references and iterators from the erase point. reserve may itself reallocate. If callbacks mutate storage, resolve an ID again on return. Pair a reusable slot with a generation.

## Applicability and exceptions

RAII ties release to an owner's lifetime. Moving a std::unique_ptr can leave the separately allocated object in place. Destroying the owned object still ends the borrow. An index may select a different ID after erase.

## Checks

Force growth, erase an earlier element without growth and reuse a slot. Check identity or lookup failure without dereferencing a stale pointer.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [C++ draft vector.modifiers - insertion and erase](https://eel.is/c++draft/vector.modifiers)
- [C++ draft vector.capacity - reserve](https://eel.is/c++draft/vector.capacity)
- [C++ draft unique.ptr - ownership](https://eel.is/c++draft/unique.ptr)
- [Microsoft C++ - object lifetime and RAII](https://learn.microsoft.com/en-us/cpp/cpp/object-lifetime-and-resource-management-modern-cpp?view=msvc-170)

See also [K-CODE-RESOURCE-OWNERSHIP](K-CODE-RESOURCE-OWNERSHIP.md).
