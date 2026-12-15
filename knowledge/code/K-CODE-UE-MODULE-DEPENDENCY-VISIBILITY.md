---
id: "K-CODE-UE-MODULE-DEPENDENCY-VISIBILITY"
title: "Classify Unreal module dependencies at the public header"
summary: "Check what a downstream module must compile. Separate public exposure, private implementation and runtime asset loading."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["Build.cs","PublicDependencyModuleNames","PrivateDependencyModuleNames","IWYU","forward declaration","UnrealBuildTool","모듈 의존성","전방 선언","순환 참조"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-DEPENDENCY-DIRECTION","K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW"]}
---

# Classify Unreal module dependencies at the public header

## Guidance

Check what a downstream module must compile. Separate public exposure, private implementation and runtime asset loading.

Build.cs describes compile and link dependencies. Put required public header dependencies in PublicDependencyModuleNames. Use PrivateDependencyModuleNames for implementation-only uses. With Include What You Use (IWYU), include the declaration's actual provider. Move complete-type uses into a source file when a forward declaration suffices in the header. If core and feature need each other, locate the smaller contract the core can define independently.

## Applicability and exceptions

Inline code, templates and reflected types may still need a definition. A module edge does not prove an asset is cooked or a feature activated.

## Checks

Compile a minimal consumer with the public header first. Compare isolated and unity builds, Editor and runtime targets, and a build without the optional feature. Record errors and affected translation units.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Unreal Engine Modules - public and private dependencies](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-modules)
- [C++ draft basic.def.odr - translation units](https://eel.is/c++draft/basic.def.odr)

See also [K-CODE-DEPENDENCY-DIRECTION](K-CODE-DEPENDENCY-DIRECTION.md), [K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW](K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW.md).
