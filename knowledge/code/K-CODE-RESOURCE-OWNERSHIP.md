---
id: K-CODE-RESOURCE-OWNERSHIP
title: Make resource ownership and borrowing explicit at module boundaries
summary: Give each resource an identifiable cleanup owner, express transfers and borrowing in interfaces, and introduce shared ownership only when independent lifetimes require it. C++ RAII, Rust ownership, and Unreal UObject management impose different contracts.
kind: reference
scope: Resource and interface design in C++, Rust, and Unreal Engine; source-based comparison rather than a universal language guarantee
keywords: [ownership, borrowing, RAII, unique_ptr, shared_ptr, weak_ptr, Rust, Drop, Unreal Engine, UObject, 소유권, 빌림, 자원 수명, 순환 참조, "std::unique_ptr", "std::shared_ptr", "std::weak_ptr", "std::weak_ptr::lock", "TSharedPtr", "TUniquePtr"]
status: active
checked_at: '2026-11-07'
context:
  evidence_check: 'Primary documentation inspected on 2026-11-07; mutable online editions, including Unreal Engine 5.8 documentation'
  application_status: 'Reference synthesis; proposed review checks, with no local implementation or runtime verification'
---

# Make resource ownership and borrowing explicit at module boundaries

## Guidance

Start an interface review by asking who releases each resource, who may temporarily use it, and what event ends that permission. Include files, sockets, locks, and native handles alongside heap memory. Prefer a lifetime contract that a maintainer can understand without tracing every caller.

In C++, the Core Guidelines recommend RAII wrappers for paired acquisition/release and unique ownership unless sharing is needed. Ordinary scope exit and exception unwinding release correctly constructed automatic wrappers; this does not establish asynchronous completion. `std::unique_ptr` transfers exclusive ownership by moving. `std::shared_ptr` shares ownership, so cycles of strong owners can prevent reclamation. A `std::weak_ptr` observes a shared object without keeping it alive; `lock()` obtains temporary shared ownership if it is still available.

Rust makes ownership moves and borrowing visible in types. The Book's `String` example releases its allocation through `drop` at the owner's scope boundary. References borrow rather than own; safe reference rules constrain validity and simultaneous mutable access. These mechanisms help local reasoning, but do not make every resource protocol automatic.

Unreal's `TSharedPtr`/`TUniquePtr` family manages ordinary C++ objects: `TSharedPtr` shares ownership and `TUniquePtr` assigns it to a single owner. Epic explicitly separates this library from `UObject` management. Select the engine's object-reference mechanism for `UObject` lifetimes instead of transferring deletion to an ordinary smart pointer.

## Applicability and exceptions

Use this comparison when reviewing ownership-heavy APIs or moving between these ecosystems. A borrowed view can still become invalid if its contract is violated. Legacy raw pointers may encode ownership despite a recommended convention; inspect their actual contract. Custom allocators, arenas, foreign interfaces, and framework-managed lifetimes need their own release rules. RAII does not promise cleanup after abrupt termination, or prove thread safety.

## Checks

Proposed review checks:

- Trace one acquisition through success, early return, failure, and transfer; identify exactly one cleanup responsibility for each owning path.
- Inspect returned views, callbacks, and stored references against their backing owner's lifetime. Explain each shared owner and inspect strong cycles.
- When a teardown hook is the release point for a borrowed resource, list every callback that can trigger acquisition (data-change subscriptions, timers, retry bindings) and find where each is unregistered. A hook that releases but leaves such a callback registered has no releaser for what the callback acquires afterwards. Either unregister in the same hook, or make acquisition refuse once teardown has run and reacquire from the matching setup hook.
- Confirm whether each Unreal target is a `UObject` before selecting its pointer family. Test cleanup behavior in the actual project before claiming prevention.

## Evidence

Source observations checked on 2026-11-07:

- [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines): R.1, R.21, R.24; recommendations, not a compiler-enforced ownership system.
- [C++ working draft, smart pointers](https://eel.is/c++draft/smartptr), unique, shared and weak ownership semantics.
- [Rust Book: ownership](https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html): Ownership Rules and Memory and Allocation; live Book edition.
- [Rust Book: references](https://doc.rust-lang.org/book/ch04-02-references-and-borrowing.html): Mutable References and Dangling References; safe-reference examples.
- [Epic: smart pointers](https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-pointers-in-unreal-engine): introduction and Tips and Limitations; served as UE 5.8.

Pages were readable. No project cleanup scenario or sanitizer run was executed; checks above remain proposed.

Review observation on 2026-12-01, separate from the source check above: a design draft for an Unreal Engine UI widget released a lent render-capture actor in the widget's destruct hook. An independent review against the source found that the widget's data-change subscriptions were removed only when its bound identity changed, not in the destruct hook, and that its construct hook did not rerun the update. Reading the bind and unbind sites confirmed both facts, and the draft was corrected before any code was written. Nothing was executed, so whether such a callback actually arrives after destruct in that widget's lifecycle is untested; the teardown-hook check above rests on this one static case.
