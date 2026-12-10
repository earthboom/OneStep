---
id: K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW
title: What compile success does not cover when reviewing a bulk include-to-forward-declaration change
summary: A change that only removes includes and adds forward declarations is mostly proven by compiling, because a use that needs a complete type fails to build. Review what compiling leaves open; in order, the non-include lines, declaration mismatches, constructs that compile with an incomplete type but mean something else, which translation units and which tree the compile evidence covers, and reordering that rides along.
kind: method
scope: C++ and Unreal Engine 5 code review of a change that removes header includes or replaces them with forward declarations across many files
keywords: [include cleanup, header hygiene, forward declaration, incomplete type, opaque enum declaration, include what you use, IWYU, unity build, standalone compile, C-style cast, reinterpret_cast, UE_STATIC_ASSERT_COMPLETE_TYPE, TPointerIsConvertibleFromTo, TIsUEnumClass, Cast, class-key mismatch, C4099, include closure, stale branch, merge result, git merge-tree, include order, 헤더 정리, 전방 선언, 불완전 타입, 컴파일 시간 단축]
status: active
checked_at: "2026-12-02"
context:
  engine: Unreal Engine 5.8
  compiler: MSVC
---

## Guidance

A bulk change that removes `#include` lines and adds forward declarations is usually defended with "it still compiles". That covers most of the risk: a member access, a `sizeof`, a base-class conversion or a by-value use of a type that is no longer complete stops the build. Spend the review on what compiling does not show, in this order.

1. **Check the "mechanical only" claim from the diff.** Classify every changed line as include, forward declaration, blank or other. The "other" lines are the part that needs ordinary code review, for example a type moved to another header so that a heavy include can go.
2. **Compare each added forward declaration with the definition.** The class-key (`class` or `struct`) should match; MSVC warns with C4099 and encodes the class-key in decorated names, so a mismatch can also surface as an unresolved external. For an opaque enum declaration (`enum class E : T;`) the underlying type must be the one in the definition.
3. **Look for constructs that compile with a complete and with an incomplete type but do not mean the same thing.**
   - A C-style cast between pointers to class types where one side is incomplete. The standard leaves it unspecified whether it acts as `static_cast` or `reinterpret_cast`, so a pointer adjustment can disappear without a diagnostic.
   - Overload selection or `if constexpr` driven by a convertibility or base-class trait. With standard library traits an incomplete type that would change the answer is undefined behavior. Check whether the library in use rejects incomplete types instead. In Unreal Engine 5.8 `TPointerIsConvertibleFromTo` and `TIsUEnumClass` apply `UE_STATIC_ASSERT_COMPLETE_TYPE` (a `static_assert` that the type is complete), and `Cast` asserts that both types have a size, so these stop the build and cannot change meaning silently.
   - An opaque enum declaration is a complete type, so a completeness assertion passes. A translation unit that sees only the opaque declaration and not the header generated for the reflected enum uses the primary `TIsUEnumClass` template, whose value is false. Check generic code that branches on that trait in such files.
4. **Ask which translation units the compile evidence covers.** A unity build joins several source files, so an include that one file dropped can be supplied by a neighbor in the same generated file. Only compiling each source file on its own shows that every file is self-sufficient. Check every target, platform and configuration that ships, and conditional blocks that are active only in a configuration that was not built.
5. **Ask which tree the compile evidence was produced on.** A change of this size falls behind its target branch quickly. Files added or edited on the target after the branch point were never compiled against the slimmed headers, and a clean textual merge does not prove they still build. Simulate the merge without touching the working tree (`git merge-tree --write-tree <target> <head>`) and ask for the per-file compile to be repeated on the merge result shortly before merging.
6. **Reproduce the claimed effect with a cheap model.** Count, per source file, the project headers reachable through its includes before and after. The totals should be of the claimed order, and any file whose count went up deserves a look.
7. **Check whether surviving includes were reordered.** Bulk tools tend to re-sort an include block when they insert into it. Compare the relative order of the includes present on both sides with the project's convention; a reorder is a formatting change riding along with a build change.

Unity builds also cause the opposite problem, a collision that appears only when files are joined: see [same-named helpers in anonymous namespaces](K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE.md).

## Applicability and exceptions

- Regular-expression scans and include-closure models are heuristics. They ignore macros, conditional blocks and templates instantiated in headers, and they produce false hits on common identifiers. They direct reading; they do not replace a compile.
- The statement that the engine traits reject incomplete types was read from Unreal Engine 5.8 declarations. Recheck it for another engine version or library before relying on it.
- A change that also moves inline bodies, splits headers or changes precompiled headers needs more than this list.

## Checks

- Every changed line is classified, and each line outside include, forward declaration and blank has been reviewed as code.
- Added forward declarations have zero class-key or underlying-type mismatches against the definitions.
- The scan for C-style casts to types that lost completeness is reported with its count, including zero, and labeled as a heuristic.
- The report names the targets, configurations and the commit the compile evidence covers, and what remains uncovered.
- The merge simulation result against the current target is stated, with conflicting files.

## Evidence

- C++ draft [expr.cast], https://eel.is/c++draft/expr.cast: when the operand or destination of a cast notation is a pointer to an incomplete class type, it is unspecified whether the `static_cast` or the `reinterpret_cast` interpretation is used.
- C++ draft [dcl.enum], https://eel.is/c++draft/dcl.enum: an enumeration whose underlying type is fixed is a complete type immediately after its enum-base.
- C++ draft [meta.rqmts], https://eel.is/c++draft/meta.rqmts: behavior is undefined when a type trait depends on an incompletely defined type and could yield a different result were the type completed.
- Microsoft C++ compiler warning C4099, https://learn.microsoft.com/en-us/cpp/error-messages/compiler-warnings/compiler-warning-level-2-c4099: type name first seen using one class-key now seen using the other.
- Unreal Engine 5.8 `Engine/Source/Runtime/Core/Public/Templates/PointerIsConvertibleFromTo.h`: the implementation template applies `UE_STATIC_ASSERT_COMPLETE_TYPE` to both types. `Engine/Source/Runtime/Core/Public/Misc/StaticAssertCompleteType.h` line 62 defines that macro as a `static_assert`. `Engine/Source/Runtime/CoreUObject/Public/Templates/IsUEnumClass.h` lines 10-15: the primary template asserts completeness and has value false. `Engine/Source/Runtime/CoreUObject/Public/Templates/Casts.h` lines 91, 201, 220, 248 and 318: `static_assert` with the message "Attempting to cast between incomplete types".
- Task check 2026-12-02 (read-only review of a game project change touching about 1,400 files): line classification showed every non-include line belonged to one moved struct; 899 added forward declarations had no mismatch; an include-closure model reproduced the claimed reduction of about 53 percent within one point and found one file whose count rose; a merge simulation against the target, which had moved 267 commits, found conflicts in 8 files including one deleted on the target; 87 headers had surviving includes reordered. The scans for casts and trait-driven logging to types that lost completeness found none. No compile was run for this entry.
