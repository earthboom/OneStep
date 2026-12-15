---
id: R-CODE-UE-UBT-LIVECODING-ACROSS-CHECKOUTS
title: An Unreal build was refused for Live Coding although no editor had the project being built open
summary: UnrealBuildTool checks a named mutex that is derived from the editor executable path, not from the project, so an editor with Live Coding in another checkout that uses the same engine blocks builds of every project on that engine. Close that editor, or build only the project's own modules with -Module and -NoHotReloadFromIDE so the running editor's binaries are not touched.
kind: error
scope: UnrealBuildTool on Windows when several project checkouts share one engine installation or source build
keywords: [UnrealBuildTool, UBT, GetLastError=127, procedure not found, stale module binaries, Live Coding, LiveCoding, "Unable to build while Live Coding is active", named mutex, "Global\\LiveCoding_", HotReload.cs, "-NoHotReloadFromIDE", bAllowHotReloadFromIDE, "-Module", shared engine, multiple checkouts, Build.bat, OtherCompilationError, Missing import]
status: resolved
checked_at: 2026-12-08
context:
  engine: "Unreal Engine 5.8 source build"
  platform: Windows 11
trigger: Building an editor target from the command line while an editor from another project checkout on the same engine is running with Live Coding enabled
symptom: "UBT stops with \"Unable to build while Live Coding is active\" (Result: Failed (OtherCompilationError), exit code 6) although no editor has the target checkout open"
cause_status: confirmed
prevention: Before a command-line editor build, list running editor processes started from the same engine executable, not just the same project; if one runs and is not yours, do not start a full build; build with -Module for every project and project-plugin module whose source changed since the newest full build, plus -NoHotReloadFromIDE
prevention_status: verified
---

## Expected and observed

A code-only editor build was started in one checkout. No editor had that checkout open. Expected: a normal build. Observed: UBT refused with `Unable to build while Live Coding is active` and `Result: Failed (OtherCompilationError)`. An editor process from a second checkout of the same game, using the same engine build, was running.

Recurrence on 2026-11-27: the same refusal for a different checkout and task. The editor of another checkout had been started after an earlier successful build of this checkout on the same day. The proposed pre-build process check had not been run before the build (not executed), so the refusal was the first signal.

Recurrence on 2026-11-30: the same refusal (exit code 6) for a third task in a checkout that shares the engine. A process check had been run before the build, but it filtered editor processes by the building checkout's path instead of by the engine executable, so it missed the other checkout's editor. The recorded check was not executed as written; the check that ran was a narrower one.

Second recurrence on 2026-11-30, another task: the other checkout's editor had been seen earlier in the same task (during a branch-switch check), but the recorded pre-build check was not run before the build (not executed), and the build was refused with exit code 6. The module-restricted rebuild then succeeded, but the headless test run that followed could not load the game module: `Missing import: UnrealEditor-<plugin module>.dll`. The game module imports a plugin module that `-Module` did not build, and this checkout had no earlier binary of it.

Recurrence on 2026-12-08, another task in the same checkout: the pre-build check was run as written (by image name) and showed the other checkout's editor and Live Coding console, but a full target build was started anyway and was refused with exit code 6 (executed, then not acted on). A module-restricted build of the game module alone then succeeded, but the headless editor could not load that module: `Failed to load ... (GetLastError=127)`, procedure not found, followed by `Missing import` for the game module in its dependent modules. The task branch had been created from a newer base, so other project modules and project-plugin modules had changed source but stale binaries from an earlier full build, and the rebuilt game module needed exports they did not yet have.

Related failure on 2026-12-10, the reverse direction: another checkout's build had relinked binaries of the shared engine, which changed the engine's build ID. An unattended editor started in a checkout whose last full build was earlier the same day showed `Plugin '<project plugin>' failed to load because module '<module>' could not be found`, although the module DLL was present, and exited after the message box closed. No Live Coding refusal was involved.

## Cause and resolution

Confirmed in UBT source: the Live Coding check opens a mutex named `Global\LiveCoding_` followed by the editor executable path. The name contains no project path, so any Live Coding session of that engine executable matches. On 2026-11-24, closing the other checkout's editor released the mutex and the same build then succeeded.

The check runs only when hot reload from the IDE is allowed (`bAllowHotReloadFromIDE`, disabled by the command-line flag `-NoHotReloadFromIDE`). On 2026-11-27 the other editor belonged to someone else's work and could not be closed. The build was rerun with `-Module=<the project's game module> -NoHotReloadFromIDE`. UBT then compiled and linked only that module into the building checkout's own `Binaries` folder, so no file loaded by the other editor was written.

On 2026-12-08 the modules to rebuild were chosen by listing the source folders under the project's `Source` and `Plugins` that had commits after the timestamp of the oldest stale binary (`git log --since=<time> --name-only -- Plugins Source`), then mapping each folder to its module names. One build named all ten modules with repeated `-Module` and `-NoHotReloadFromIDE`; it linked those module DLLs only and the editor then loaded the game module and ran the tests.

For the 2026-12-10 failure, the `BuildId` in the engine's `Engine/Binaries/Win64/UnrealEditor.modules` (written 18 minutes before the run) differed from the `BuildId` in the checkout's `Binaries/Win64/UnrealEditor.modules` and in the project plugin's `UnrealEditor.modules`. The editor refuses modules whose manifest build ID does not match the engine's and reports them as not found. A full target build of that checkout (Editor target, no Live Coding session running) rewrote the project and plugin manifests with the engine's build ID, and the same unattended run then started and completed.

## Recheck and prevention

On 2026-11-24 the build succeeded after the other editor closed.

On 2026-11-27 the safeguard was run after the refusal:

- A process listing filtered by image name (`UnrealEditor*`, `LiveCodingConsole*`) showed one editor whose command line named the other checkout's project file, plus a Live Coding console. That located the cause.
- The module-restricted bypass build succeeded twice. Its log listed only that module's compile actions and links of that module's `.lib` and `.dll`; no engine module was linked.
- The other editor process kept the same process ID and start time after both builds.

On 2026-11-30 the module-restricted bypass build was run again, with the header includers listed first (the game module and one editor module). It succeeded with exit code 0, and its log listed only those modules' compile actions and links. The other editor had already exited before this build started, so this run does not show the bypass working while Live Coding is active; it shows only that the module-restricted build is complete for that change.

Limits:

- `-Module` builds only the named modules. Other project modules that include a changed header are not rebuilt. List the includers first; build those modules too, or wait for the other editor to close.
- If the engine itself is out of date, a full target build would relink engine binaries that the other editor has loaded. The module restriction avoids that. Do not drop it while that editor runs.
- Separate engine installations have different executable paths and do not share the mutex. Behavior on other platforms was not examined.
- Filter the pre-build process listing by the engine executable path (or by image name alone), never by the project path: a project-path filter is exactly the check that misses this case.
- `-Module` also skips plugin modules that the named module imports. In a checkout without an earlier full build, the editor then fails to load the named module (`Missing import`). Check that every imported plugin module has a binary, or add it with another `-Module`, before relying on the result; after the other editor closes, a full target build fills the gap.

- A build in one checkout can change the shared engine's build ID and so invalidate every other checkout's project and plugin binaries. Before an unattended editor run, compare the `BuildId` of the engine's `UnrealEditor.modules` with the checkout's `Binaries/Win64/UnrealEditor.modules`; if they differ, build the checkout's editor target first. A module-restricted build rewrites only the named modules' manifests, so it does not cover project plugins (not tested).

On 2026-12-08 the changed-module build succeeded (`Result: Succeeded`, links of project and project-plugin module DLLs only), and the later game-module-only rebuilds and headless automation runs that day loaded without import errors while the other checkout's editor kept running.

## Evidence

- Engine source, Unreal Engine 5.8:
  - `Engine/Source/Programs/UnrealBuildTool/System/HotReload.cs`, `CheckForLiveCodingSessionActive` and `IsLiveCodingSessionActive` (around lines 270-300): the mutex name `Global\LiveCoding_` is built from the editor executable path, and the check runs only when `bAllowHotReloadFromIDE` is true.
  - `Engine/Source/Programs/UnrealBuildTool/Configuration/BuildConfiguration.cs` line 160: `[CommandLine("-NoHotReloadFromIDE", Value = "false")]` on `bAllowHotReloadFromIDE`.
- Session observation, 2026-11-24: the refused build, the other checkout's editor process, and the successful rebuild after it closed.
- Session observation, 2026-11-27:
  - The refused build: exit code 6.
  - The process listing.
  - Two module-restricted builds with exit code 0. Their logs end with `Link [x64] UnrealEditor-<module>.lib` and `.dll` only.
  - The other editor's process ID and start time are unchanged afterwards.
- Session observation, 2026-11-30:
  - The refused build: exit code 6, with an editor of another checkout on the same engine running.
  - The module-restricted rebuild: exit code 0, `Result: Succeeded`; the other checkout's editor process was already gone when it started, and no editor process was running after it.
- Session observation, 2026-11-30 (second task):
  - The refused build: exit code 6, `Unable to build while Live Coding is active`, with the other checkout's editor and a `LiveCodingConsole` process running.
  - The module-restricted rebuild: `Result: Succeeded`. The headless test run afterwards logged `Missing import: UnrealEditor-<plugin module>.dll` for the game module.
  - After the other editor exited, a full target build with `-NoHotReloadFromIDE` succeeded and linked that plugin module.
- Session observation, 2026-12-08:
  - The process listing by image name: an editor of another checkout and a `LiveCodingConsole`, both on the shared engine.
  - The full build anyway: exit code 6, `Unable to build while Live Coding is active`.
  - Game module only: `Result: Succeeded`, then the headless editor logged `GetLastError=127` for the game module DLL and `Missing import` for it in dependent modules.
  - Ten changed modules by name: `Result: Succeeded`; the following headless runs loaded and completed their tests.
- Session observation, 2026-12-10:
  - The editor log: `Plugin '<project plugin>' failed to load because module '<module>' could not be found`, then `Engine exit requested`, 27 seconds after launch; the plugin's DLL existed.
  - `BuildId` of the engine's `UnrealEditor.modules` (modified 18 minutes earlier by another checkout's build) differed from the checkout's and the plugin's manifest `BuildId`.
  - Full editor target build of the checkout: `Result: Succeeded` in 254 seconds; the plugin manifest then carried the engine's `BuildId`, and the unattended editor run completed.
