---
id: "K-CODE-UE-CDO-DEFAULT-PROPAGATION"
title: "Diagnose a changed default on an existing instance"
summary: "Compare the native default, derived class default, serialized instance and runtime result at distinct times."
kind: "reference"
scope: "Unreal Engine gameplay development. Epic UE 5.9 documentation. Check target branch and build."
keywords: ["UClass","UObject","CDO","Class Default Object","UPROPERTY","serialization","Blueprint","기본값","직렬화","인스턴스"]
status: "active"
checked_at: "2026-12-15"
relations: {"requires":["K-CODE-UE-CDO-DUMP-COMPARE","K-CODE-UE-DERIVED-STATE-AT-LOAD"]}
---

# Diagnose a changed default on an existing instance

## Guidance

Compare the native default, derived class default, serialized instance and runtime result at distinct times.

A UClass has a Class Default Object (CDO) that represents its defaults. UPROPERTY exposes fields to reflection. Epic describes a load-time comparison against the previous default. A value matching it can follow the new default while a differing saved value can remain. Record the actual derived class, property flags, value just after loading and later gameplay writes.

## Applicability and exceptions

Equality to the old value cannot recover author intent. Custom serialization, construction scripts and a derived cache can change the result. Test migrations with real prior assets.

## Checks

Compare fresh, untouched saved and deliberately overridden instances across a cold reload. If the CDO is right but a derived value is stale, locate its first computation and last input write.

## Evidence

Sources inspected. Design examples and checks are proposed applications. No runtime test is claimed.

- [Epic Objects - class default object and reflection](https://dev.epicgames.com/documentation/en-us/unreal-engine/objects-in-unreal-engine)
- [Epic Unreal Object Handling - default property changes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-object-handling-in-unreal-engine)

See also [K-CODE-UE-CDO-DUMP-COMPARE](K-CODE-UE-CDO-DUMP-COMPARE.md), [K-CODE-UE-DERIVED-STATE-AT-LOAD](K-CODE-UE-DERIVED-STATE-AT-LOAD.md).
