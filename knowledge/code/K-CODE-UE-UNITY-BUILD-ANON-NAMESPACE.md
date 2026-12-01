---
id: K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE
title: Why same-named helpers in anonymous namespaces of different .cpp files can fail to compile in an Unreal module
summary: Unreal Build Tool compiles a module as unity files by default, joining several .cpp files into one translation unit; anonymous namespaces are per translation unit, so two files that each define the same helper collide (MSVC C2084). Share the helper in a support file instead of copying it.
kind: reference
scope: Unreal Engine 5 C++ modules built with Unreal Build Tool, especially automation test files that define local helpers
keywords: [unity build, bUseUnity, bUseUnityBuild, DisableUnityBuildForModules, anonymous namespace, unnamed namespace, translation unit, C2084, function already has a body, redefinition, test helper, adaptive unity, 유니티 빌드, 익명 네임스페이스]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
  compiler: MSVC
---

## Guidance

An unnamed (anonymous) namespace is unique per translation unit, so it is the usual way to keep a file-local helper. Unreal Build Tool, however, builds a module as unity files by default: it joins several `.cpp` files into one generated file and compiles that as one translation unit. Two source files that each define the same helper with the same signature inside `namespace { ... }` then define the same function twice in one translation unit, and MSVC reports C2084 ("function already has a body"). Whether it happens depends on which files the build tool groups together, so it can appear only after an unrelated file is added, and adaptive unity (which compiles files you are editing on their own) can hide it locally.

Prevent it by putting a helper that more than one file needs in a shared support header and source instead of copying it into each file. A genuinely unique file-local helper remains fine.

## Applicability and exceptions

- A module or target can turn unity builds off (`bUseUnity` in module rules, `DisableUnityBuildForModules` or `bUseUnityBuild` in target rules); then this collision cannot occur in that configuration, but another configuration may still use unity.
- Different signatures overload rather than collide; same-named variables or types in anonymous namespaces collide as well.
- File-scope `static` functions have the same per-translation-unit behavior and the same collision risk.

## Checks

- Before adding a file-local helper, search the module for the same name in other files.
- When consolidating repeated helpers, confirm the module still builds with unity enabled and adaptive unity not isolating the touched files.

## Evidence

- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/ModuleRules.cs` lines 1069-1073: `bUseUnity` is true unless a per-module override sets it or the target lists the module in `DisableUnityBuildForModules`.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/TargetRules.cs` lines 1838-1841: `bUseUnityBuild` defaults from the intermediate environment.
- C++ draft [namespace.unnamed], https://eel.is/c++draft/namespace.unnamed: an unnamed namespace has a name unique to its translation unit.
- Microsoft C++ compiler error C2084, https://learn.microsoft.com/en-us/cpp/error-messages/compiler-errors-1/compiler-error-c2084: function already has a body.
- Task check 2026-11-30 (read-only): a game project's test-authoring rules record this collision as the reason repeated helpers belong in a shared support folder; a survey there found one helper copied into 29 test files and another into 5. No build was run for this entry.
