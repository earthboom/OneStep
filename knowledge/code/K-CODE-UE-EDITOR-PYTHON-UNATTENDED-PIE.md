---
id: K-CODE-UE-EDITOR-PYTHON-UNATTENDED-PIE
title: Running a play-in-editor measurement unattended from an editor Python script, and keeping other processes out of the numbers
summary: "A full editor started with -ExecutePythonScript can start play in editor, drive console commands from a tick callback, capture and close itself. Commands that end in a server call need DEFER, settings go in as -ini overrides, and a per-process CPU log decides which timing windows to discard on a shared machine."
kind: reference
scope: Unreal Engine 5 editor on Windows, timing or screenshot runs that need real rendering (not UnrealEditor-Cmd), started and finished without a person at the keyboard
keywords: [Unreal Engine, editor Python, ExecutePythonScript, set_keep_python_script_alive, EditorPythonScripting, register_slate_post_tick_callback, LevelEditorSubsystem, editor_request_begin_play, editor_request_end_play, get_pie_worlds, EditorLevelLibrary, play in editor, PIE, unattended, automation, console command, DEFER, TickDeferredCommands, server RPC, authority, cheat command, "-ini:", LevelEditorPlaySettings, PlayNumberOfClients, bThrottleCPUWhenNotForeground, EditorPerProjectUserSettings.ini, CsvProfile, HighResShot, A/B measurement, interference, shared workstation, per-process CPU, discard window, Start-Process -Wait]
status: active
checked_at: "2026-12-09"
context:
  engine: Unreal Engine 5.8 source build, Development editor
  platform: Windows 11
---

## Guidance

**Start and stop.** Launch the full editor (not the commandlet executable, which does not render) with the project, the map and `-ExecutePythonScript=<file>`. The editor would close when the script returns, so the script calls `unreal.EditorPythonScripting.set_keep_python_script_alive(True)` at module level, registers a callback with `unreal.register_slate_post_tick_callback`, and returns. When the work is done the callback unregisters itself and sets keep-alive to False, and the editor exits.

**Drive the run from the tick callback.** Python must not block the editor, so write the run as a generator that yields a wait time or a condition with a timeout, and advance it from the callback. Start play with `LevelEditorSubsystem.editor_request_begin_play()` and end it with `editor_request_end_play()`. Find the worlds with `unreal.EditorLevelLibrary.get_pie_worlds(False)` (clients) and `get_pie_worlds(True)` (includes the dedicated server world). Wait for a concrete condition, such as every client world having a pawn, not for a fixed time: a small test map was ready in seconds and a generated dungeon map took four and a half minutes.

**Settings without touching files.** Pass play settings as command line overrides: `-ini:EditorPerProjectUserSettings:[/Script/UnrealEd.LevelEditorPlaySettings]:PlayNumberOfClients=2`, and `-ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False` so an unfocused editor is not throttled. The editor still rewrites its per-user ini on exit (window size, recent files, shutdown state). Copy that file before the first run and diff it afterwards.

**Console commands that call the server.** A command executed straight from Python with `execute_console_command` runs in the caller's context. If its handler ends in a server call (a spawn or cheat command), it runs on the client and is refused for lack of authority. Send it as `DEFER <command>` to the local player: the engine queues it and runs it on the next tick through the normal player path, and the server call goes out.

**Read state, do not trust pictures.** Query component and actor properties from the client world and write them to a file at each step. Take screenshots with `HighResShot` after the setting has had a few seconds to apply. An overlay such as a LOD visualizer may not appear in the capture.

**Keep other processes out of timing numbers.** On a workstation that other tools share:

- Before launching, wait until no build, shader compile or other editor process has been seen for several samples.
- During the run, log CPU seconds per process every few seconds (the measured process and the top few others). A watch list of process names misses what it does not name: a code search tool used 30 CPU-seconds in 5 seconds and a source-control cache service used 4, and neither was a build or an editor.
- Mark a window as disturbed when that log shows another process busy, or when the capture itself shows it: lower idle CPU than its neighbours, many frames over a long-frame threshold, and unrelated categories slower by a similar ratio.
- Discard disturbed windows instead of averaging them in, and state how many windows remain per setting. Counters that do not depend on time (drawn primitives, draw calls, LOD histograms) stay usable from a disturbed window.

## Applicability and exceptions

Editor play runs the server and client worlds in one process with editor overhead, so absolute frame times do not transfer to a packaged client; use it for same-session comparisons and counters. A second run of the same session can differ in baseline by milliseconds for reasons unrelated to the setting, so compare settings only inside one session. The viewport size is whatever the editor layout gives unless a new window size is set. `Start-Process -Wait` on the editor also waits for child processes the editor leaves behind and returned about eight minutes after the editor had gone; wait on the editor process itself when the next step should start at once.

## Checks

- The status file written by the script shows the start values of the settings under test before any command changes them.
- Each capture window has a logged state query (for example a LOD histogram) that proves the setting took effect.
- The per-user editor ini is diffed against the copy taken before the first run, and unwanted changes are restored while no editor is running.
- For each timing window used, the per-process CPU log shows no other busy process.

## Evidence

Task check on 2026-12-09 in a UE 5.8 game: repeated unattended runs of a full editor on Windows 11 (one and two clients, a test map and a generated dungeon map), each started by a launcher that waited for a quiet machine and closed by the script. A spawn command run directly from Python logged a refusal for missing authority and spawned nothing; the same command sent as `DEFER` appeared in the log as a console command and the actors appeared. Of 32 thirty-second windows in two runs of one scene, 11 were discarded: seven overlapped another checkout's compile, one overlapped a code search, and three showed hitches with no CPU log yet running, which is why the log was added. The primitive counts of the discarded windows matched the clean ones. The per-user ini lost its saved window size after the runs. `UEngine::TickDeferredCommands` read in engine source.
