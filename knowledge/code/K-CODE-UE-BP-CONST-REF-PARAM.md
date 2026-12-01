---
id: K-CODE-UE-BP-CONST-REF-PARAM
title: Changing a Blueprint-callable struct parameter from by-value to const reference without breaking Blueprint call sites
summary: A const reference input on a BlueprintCallable or BlueprintPure function must be connected in every Blueprint graph unless the function lists it in meta AutoCreateRefTerm; add that metadata when narrowing a by-value struct parameter, and recompile the Blueprints that call the function.
kind: reference
scope: Unreal Engine 5 reflected C++ functions called from Blueprint graphs; parameter passing changes made for performance
keywords: [AutoCreateRefTerm, UFUNCTION, BlueprintCallable, BlueprintPure, const reference, pass by value, by ref param, FGameplayEventData, FGameplayTagContainer, FGameplayTagQuery, Blueprint compile error, unconnected pin, 참조 파라미터]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
---

## Guidance

Passing a large struct by value to a reflected function copies it on every call, and a struct such as `FGameplayEventData` that holds tag containers allocates on each copy. Changing the parameter to `const FStruct&` removes the copy, but in a Blueprint graph a `const&` input of a struct type becomes a by-reference pin. The Blueprint compiler rejects a by-reference input pin that has no link ("must have an input wired into it") unless the function lists that parameter in the `AutoCreateRefTerm` function metadata. With the metadata, the node expansion creates a temporary default value for an unconnected pin, and the pin also accepts an inline default.

So when narrowing the parameter:

1. Change the C++ signature to `const FStruct&` (tag container and query types the same way).
2. Add `meta=(AutoCreateRefTerm="ParamA,ParamB")` for every changed parameter that a Blueprint call site might leave unconnected. When in doubt, add it; it is harmless for a connected pin.
3. Keep the parameter names: Blueprint pins are matched by name, so existing links survive the signature change.
4. Recompile and save the Blueprints that call the function, and look for compile errors.

## Applicability and exceptions

- Container parameters (`TArray`, `TSet`, `TMap`) passed by const reference report their own "must have an input wired into them" message and are usually fed by a make node; check them separately.
- Native C++ callers are unaffected apart from no longer copying.
- An unconnected pin keeps a default value through the auto-created term, so behavior does not change for those call sites. This was read from the engine expansion code, not tested.
- This does not cover output parameters (non-const reference), which become output pins.

## Checks

- Search all Blueprint assets for call nodes of the function and note which input pins are unconnected before the change.
- After the change, compile every calling Blueprint and confirm no "by ref params expect a valid input" error.
- Cite a project precedent that uses the same metadata, or the engine declaration below, in the change review.

## Evidence

- Unreal Engine 5.8 `Engine/Source/Runtime/CoreUObject/Public/UObject/ObjectMacros.h` lines 1668-1671: `AutoCreateRefTerm` function metadata, for reference parameters a value is created for the input if none is linked; only valid for inputs.
- Unreal Engine 5.8 `Engine/Source/Editor/BlueprintGraph/Private/EdGraphSchema_K2.cpp` lines 2957-2995: an unconnected by-reference input pin that is not an auto-create reference term produces the "by ref params expect a valid input" compile message.
- Unreal Engine 5.8 `Engine/Source/Editor/BlueprintGraph/Private/K2Node_CallFunction.cpp` lines 2746-2770: during expansion, listed pins without a connection get a created default value term.
- Task check 2026-11-30 (read-only planning): in a game project, by-value `FGameplayEventData` predicates were called from 30 Blueprint nodes. Their struct pins were connected, while two nodes of a by-value event trigger function left the payload pin unconnected and would fail to compile after narrowing without the metadata. The change itself was not made or compiled.
