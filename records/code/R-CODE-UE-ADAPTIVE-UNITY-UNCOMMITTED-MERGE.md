---
id: R-CODE-UE-ADAPTIVE-UNITY-UNCOMMITTED-MERGE
title: An Unreal editor build of an uncommitted merge failed with include errors in files the merge brought in, and turning adaptive unity off relinked a shared engine DLL
summary: While a large merge is staged but not committed, git status lists every file the merge brought in, so Unreal Build Tool's adaptive unity build compiles them outside unity files and exposes missing includes that are not part of the branch's change. Turning adaptive unity off for that build also regroups any engine module that has a local edit and relinks a shared engine DLL. Commit the merge locally first, then build with the usual options.
kind: error
scope: Command-line UnrealBuildTool builds from a Git checkout with adaptive unity enabled (the default), run while a large merge is staged but not committed; the second failure needs a source-built engine with a local edit that other checkouts or processes also use
keywords: [UnrealBuildTool, UBT, Build.bat, adaptive unity, adaptive non-unity, bUseAdaptiveUnityBuild, "-DisableAdaptiveUnity", working set, GitSourceFileWorkingSet, "git status", "Excluded from", unity file, unity build, uncommitted merge, MERGE_HEAD, merge verification build, missing include, standalone compile, C2065, undeclared identifier, LNK1104, UnrealEditor-Engine.dll, shared engine, source-built engine, 머지 중 빌드, 유니티 빌드]
status: resolved
checked_at: '2026-12-09'
context:
  engine: "Unreal Engine 5.8 source build, one engine checkout used by several project checkouts"
  platform: Windows 11
  version_control: Git
trigger: Running a verification build of an editor target while a large merge is staged but not yet committed, then adding -DisableAdaptiveUnity to get past the resulting errors
symptom: "Compile errors such as an undeclared log category only in files the merge brought in and the branch never touched, with '[Adaptive Build] Excluded from <Module> unity file' listing thousands of names; with -DisableAdaptiveUnity one engine module unity file recompiles and the link of UnrealEditor-Engine.dll fails with LNK1104 because another process has it loaded"
cause_status: confirmed
prevention: Create the merge commit locally, without pushing, before the verification build and build with the usual options; do not add -DisableAdaptiveUnity when the engine checkout has local edits and other processes use that engine
prevention_status: verified
---

## Expected and observed

A feature branch received a merge of the main branch that brought in about 1,400 commits. All conflicts were resolved and staged, and the merge was left uncommitted so that a build could confirm it before the commit was created. Expected: the editor target builds, or fails only in files where the two sides overlap.

Observed, first build (usual options): the build failed with 45 errors in three files. All three came from the main branch, none was touched by the feature branch, and none was a conflict file. The errors were of the missing-declaration kind, for example an undeclared log category and a missing overload. The log contained `Using 'git status' to determine working set for adaptive non-unity build` for both the engine checkout and the project checkout, and one `[Adaptive Build] Excluded from <Module> unity file:` line that listed 1,893 source files of the game module. Every file the feature branch had changed compiled without errors.

Observed, second build (same command plus `-DisableAdaptiveUnity`): the log had no `[Adaptive Build]` lines and the game module compiled without errors. One engine module unity file was also recompiled, and the build then tried to link `UnrealEditor-Engine.dll`. That link failed with UBA exit code 9001 and then `LINK : fatal error LNK1104: cannot open file`, because a headless automation run from another project checkout on the same engine had the DLL loaded.

## Cause and resolution

Cause confirmed for both failures.

Terms. Unreal Build Tool normally joins the `.cpp` files of a module into unity files. The adaptive unity build (`bUseAdaptiveUnityBuild`, on by default, turned off by `-DisableAdaptiveUnity`) is a heuristic that takes the files being worked on out of the unity files and compiles each one on its own, to make incremental builds faster. The set of files being worked on is the working set. In a Git checkout the tool computes it by running `git --no-optional-locks status --porcelain` in each repository root it builds from.

First failure. During an uncommitted merge every file the merge brought in differs from `HEAD`, so `git status` reports all of them and the working set becomes almost the whole incoming change. Those files are then compiled on their own. A file that relies on a declaration it does not include, and that normally compiles only because an earlier file in the same unity file includes it, now fails. These are real include gaps in the incoming files, but they are not caused by the merge or by the branch, and the same sources build in the normal state.

Second failure. `-DisableAdaptiveUnity` applies to every repository in the build, including the engine. The engine checkout had one locally modified source file, which the first build had listed as excluded from the Engine unity file. With the option that file went back into a unity file, the composition of that unity file changed, the engine module was recompiled and its DLL had to be relinked. A source-built engine shared by several checkouts has one copy of that DLL, and any process running on that engine holds it, as described in [R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR](R-CODE-UE-LINK-LOCKED-BY-RUNNING-EDITOR.md).

Resolution: the staged merge was committed locally without pushing. After the other checkout's run and build had finished, the editor target was built with the usual options and succeeded. The push followed only after that build and the tests for the conflict area had passed.

Not established: whether the include gaps also break other configurations that compile those files outside unity files. They were left untouched, because a merge commit carries only the integration, and were named in the task handoff instead.

## Recheck and prevention

Correction check, 2026-12-09: the build after the local commit ended with `Result: Succeeded`. Its log listed one file as excluded from the game module unity file (a file with a real local edit) and the one locally modified engine file, instead of 1,893. Its first action was the link of `UnrealEditor-Engine.dll`, which succeeded because no process on that engine was running. The tests covering the conflict area then passed.

Prevention, verified for this condition on 2026-12-09: with the same source tree, the only change between the failing first build and the passing third build that affects the working set was creating the commit. The exclusion list shrank from 1,893 files to the files with real local edits, and no standalone compile of the incoming files was scheduled. Limit of this demonstration: the second build had already compiled the game module as unity files, so the third build recompiled one unity file; it shows that the working set no longer contained the incoming files, not a full rebuild from a clean state.

How to apply:

- Order for a merge that needs a build check: resolve and stage, compare the result against both parents, create the merge commit locally, build with the usual options, run the needed tests, push. A problem the build finds before the push is fixed with a follow-up commit or by amending the unpushed commit.
- Read the `[Adaptive Build] Excluded from` lines of the first log. A long list right after a merge or a branch switch means the working set, not the code, explains errors in files outside the change. A line for an engine module means the engine checkout has local edits, so any option that changes unity grouping reaches the engine binaries.
- When a build is going to relink an engine DLL, run it only when no editor, headless run or build on that engine is alive. Filter the process listing on the engine path, not only on the project file.
- After a build with a different unity grouping has recompiled an engine module, the next build of any checkout on that engine relinks the engine DLL once.

Exceptions: a small merge, or one whose incoming files have no include gaps, builds fine while uncommitted. In a checkout without Git metadata the working set is empty and this failure cannot occur.

## Evidence

- Session observation, 2026-12-09: three build logs of the same editor target. First: the two `Using 'git status' to determine working set` lines, the exclusion line with 1,893 names, 45 errors in three incoming files, `Result: Failed`. Second (`-DisableAdaptiveUnity`): no `[Adaptive Build]` lines, one engine unity file compiled, UBA 9001 and LNK1104 on `UnrealEditor-Engine.dll`, a process listing showing another checkout's headless automation run on the same engine. Third (after the local commit, usual options): two exclusion lines with one file each, engine DLL link as the first action, `Result: Succeeded`.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/TargetRules.cs` lines 1869-1877: `bUseAdaptiveUnityBuild` defaults to true, is cleared by `-DisableAdaptiveUnity`, and its comment states that Git repositories use the git status command to find the working set.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/System/SourceFileWorkingSet.cs` lines 92-120: `GitSourceFileWorkingSet` logs the working-set line and runs `--no-optional-locks status --porcelain`.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/UEBuildModuleCPP.cs` line 2084: the `[Adaptive Build] Excluded from {Name} unity file` diagnostic.
- Related reference on unity files and per-translation-unit effects: [K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE](../../knowledge/code/K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE.md).
