---
id: K-CODE-DEAD-FUNCTION-REMOVAL
title: What to check before deleting a C++ function that has no callers
summary: Before deleting an apparently unreferenced function, search every tracked file by name including paths you are told not to read, rule out reflection and cross-module export, read why the callers disappeared, and judge whether the body is worth keeping; a path excluded from reading is still compiled, sometimes only under build flags a local build does not set.
kind: method
scope: Removing unreferenced free functions, class members or whole native classes in large C++ projects, especially Unreal Engine; does not cover reflected functions that scripts or data may call by name
keywords: [dead code, unreferenced function, unused function, remove function, dead class, remove class, ClassRedirects, Abstract, git grep, "git grep -w", "git log -S", pickaxe, UFUNCTION, BlueprintCallable, FindFunction, module export, "_API", conditional compilation, build flag, out-of-scope path, 죽은 코드, 미사용 함수, 함수 삭제]
status: active
checked_at: "2026-12-01"
context:
  engine: Unreal Engine 5.8
  language: C++20
---

# What to check before deleting a C++ function that has no callers

## Guidance

A function with no callers in the files you normally read is a candidate, not a proven dead function. Before deleting it, establish four things.

1. **No name match anywhere tracked.** Run a whole-word search over every tracked file at the base revision, for example `git grep -w -l <name> <rev> --`. Include text assets and paths you are not allowed to read or edit: list only the matching file names there, without opening them. A path excluded from your reading is still part of the build. Code behind a build flag that your local build does not set (code protection, platform or shipping-only paths) compiles only in another pipeline, so a passing local build does not prove that path has no caller. If an excluded path matches, stop and leave that function out of the change.
2. **No call by name.** A function that is not reflected (in Unreal, no `UFUNCTION`) and is not exported from its module (no `<MODULE>_API` on a free function or its class) cannot be called by visual scripts, by `FindFunction`, or from other modules. A reflected or exported function needs a search of script assets or of the other modules too; otherwise report it as unverified.
3. **Why the callers went away.** `git log -S <name> --oneline -- <paths>` lists the commits that added or removed the name. A caller removed together with a feature means the function is a leftover. A caller removed by an unfinished migration may mean someone plans to call it again; ask its owner.
4. **Whether the body deserves to survive.** Read the implementation. If it would be wrong when reused (for example, a version-string converter that deletes the dots makes `1.10` and `1.1.0` the same number and orders `1.9.1` after `1.10`), keeping it "for later" invites a defect. If its logic is valuable, version control keeps it; the commit that deletes it is the pointer.

After deleting, check that no include, member, constant or helper was used only by the deleted bodies, and build every target whose configuration changes which code compiles (editor, client, server). Do not delete the orphans you find outside the change scope; list them as later candidates.

## Applicability and exceptions

A name match inside an excluded path does not prove a call either, because the match may be a comment, a string or a same-named symbol. Since you may not read the file, the safe action is to keep the function out of scope rather than to guess. Functions with very common names (`Init`, `Reset`) need a qualified search (`Class::Name`, `->Name(`, `.Name(`) to keep the hit list small; drop the qualification before concluding there are no references. Virtual overrides, functions bound through delegates by address, and functions referenced from configuration or data by name are not found by a caller search and need their own check. Removing a declaration from a widely included header rebuilds every includer; when only some modules can be built, list the includers first.

The same four checks apply to removing a whole native class, with three additions for Unreal. First, look for a `ClassRedirects` entry whose old name is the class's script path: it makes serialized references resolve to the redirect target, so no asset can instantiate the native class. Keep that redirect when you delete the class, so old packages still load. An abstract class that its module does not export cannot be spawned or linked from another module either. Second, a test registry that lists class names and fails on a name that no longer resolves (for example a list of classes whose replicated members must all be push based) needs that entry removed in the same change. Removing the name of a deleted class does not weaken an add-only rule meant for classes that still exist. Third, a cast to the dead class in shared code is a dead branch. Remove it rather than retargeting it to a live class: if the branch filled a value, filling it from a live class changes output and belongs in a separate step.

## Checks

- State the revision and command for the name search, and how many files matched outside the definition.
- Name the out-of-scope paths included in the search and the result for each function.
- For each function, record whether it is reflected or exported.
- Quote the `git log -S` commit that removed the last caller, or say none was found.
- List the build targets run and their result, or mark a target blocked.

## Evidence

- Task check 2026-11-30, a roughly 1M-line Unreal Engine 5 game: four functions with zero callers in the readable source were proposed for deletion. A whole-word name search over every tracked file found one function's name in a file under an anti-cheat code-protection path that the task was not allowed to read and that compiles only when a code-protection build flag is set. That function was left out. The other three (two private non-reflected widget members and one non-exported namespace function) had no match outside their own definitions. Their deletion built for the client and dedicated server targets with no new errors; an independent review found no orphaned include or member.
- The version-converter behavior in step 4 is the deleted function's body, read during that task (remove the separators, then parse an integer).
- `git log -S` (pickaxe): Git documentation, `git-log` option `-S<string>`, https://git-scm.com/docs/git-log.
- Unreal reflection boundary: functions without `UFUNCTION` are not registered in the class's reflection data and are not found by `UObject::FindFunction`; Unreal Engine 5.8 `Engine/Source/Runtime/CoreUObject/Public/UObject/Object.h` line 1258 (`UObject::FindFunction`, which looks up the class reflection data by name).
- Task check 2026-12-01, same project: an abstract, non-exported native actor class had been redirected by script path to a Blueprint class since 2025-06. It was deleted along with its casts at five call sites, rows in two test tables and one class-name registry entry. A whole-word search over tracked files found only the redirect; out-of-scope paths were checked by exit code only. The editor target built, and 379 related automation tests compared one by one with a baseline showed no new failure. Client and dedicated server targets were not built. That no asset loads differently is inferred from the redirect, not tested.
- Related survey method that produces these candidates: [K-CODE-REFACTOR-CANDIDATE-SURVEY](K-CODE-REFACTOR-CANDIDATE-SURVEY.md).
