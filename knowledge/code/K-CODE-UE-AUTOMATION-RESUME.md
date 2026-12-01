---
id: K-CODE-UE-AUTOMATION-RESUME
title: How to stop a long headless Unreal automation run and continue it later without rerunning finished tests
summary: Start long command-line runs with -ResumeRunTest and -ReportExportPath so the engine saves index.json before each test and a rerun of the same command skips finished tests. For a run started without it, split the log's discovered list from its Test Completed lines and rerun only the remaining paths joined with +.
kind: method
scope: Unreal Engine 5 editor automation run from the command line (UnrealEditor-Cmd -ExecCmds="Automation RunTests ..."), when a long run must be paused, crashes, or is killed
keywords: [automation test, RunTests, "-ResumeRunTest", bResumeRunTest, "-ReportExportPath", index.json, "Test Completed. Result=", "Found N automation tests", LogAutomationCommandLine, FAutomationControllerManager, resume test run, rerun remaining tests, 자동화 테스트 이어 하기, 남은 테스트만 실행]
status: active
checked_at: "2026-12-01"
context:
  engine: "Unreal Engine 5.8 (AutomationController module)"
  platform: Windows 11
---

## Guidance

Unreal's automation controller can resume a command-line run, but only when the run was started for it.

**Preferred: start with `-ResumeRunTest`.** Pass `-ResumeRunTest` together with `-ReportExportPath=<dir>`. The controller then marks each test `InProcess` and writes the whole pass report to `<dir>/index.json` just before running it. Run the same command again with the same report path. The controller loads the saved results and gives each test its saved state. It picks only tests still in `NotRun`. A test that was `InProcess` when the run died is recorded as a failure with the event "Test did not run until completion. The test exited prematurely." It is not run again, so rerun that one test on its own before you count it as a real failure.

**Fallback: a run started without `-ResumeRunTest`.** No usable `index.json` exists, because the report is written only when a run finishes. Rebuild the split from the log, which `-abslog` or the default log keeps:

1. The discovered list is the `LogAutomationCommandLine: Display: Found N automation tests based on '...'` line. One `LogAutomationCommandLine: Display: \t<full test path>` line follows it for each test.
2. Each finished test logs `Test Completed. Result={<state>} Name={<name>} Path={<full path>}`.
3. The remaining tests are the listed paths with no completed line. Save the finished paths with their states, then rerun `Automation RunTests <path1>+<path2>+...` with a new report and log path.
4. Before trusting the rerun, check that it logs `Found <remaining count>`. Then merge the two result sets and compare every path, not only totals.

## Applicability and exceptions

- The resumed report keeps the earlier results in one `index.json`. The log fallback gives you two partial results, a list from the stopped run and the rerun's report, that you merge yourself.
- A plus-joined filter of full test paths makes a long command line. A batch file run by `cmd.exe` is limited to 8191 characters per command line. Measure the filter, and for a larger remainder use shorter group prefixes that match only remaining tests, or split it into several runs.
- Tests that depend on order or on state left by earlier tests in the same process can behave differently in a separate run. Compare against a baseline that ran them in the same way.
- Killing the parent shell may not kill the editor process. Confirm that the `UnrealEditor-Cmd` process for that project has exited before starting the rerun.

## Checks

- The rerun's `Found N` equals the number of remaining paths.
- Finished plus rerun paths equal the original discovered list, with no path missing or repeated.
- Any test recorded as interrupted ("did not run until completion") was rerun separately.

## Evidence

- Engine source, UE 5.8 `Engine/Source/Developer/AutomationController/Private/AutomationControllerManager.cpp`:
  - `-ResumeRunTest` is read at line 247.
  - Previous results load from `<ReportExportPath>/index.json` at lines 365-382.
  - The pass report is saved when each test starts, at lines 929-941.
  - An `InProcess` result becomes a failure with the quoted event at lines 130-137.
  - Only `NotRun` tests are scheduled, at line 890 and in `AutomationReport.cpp` lines 702-711.
  - The `Test Completed. Result={%s} Name={%s} Path={%s}` format is at line 43.
- Engine source, UE 5.8 `AutomationCommandline.cpp` lines 359-364: the `Found %d automation tests based on '%ls'` line and one tab-prefixed line per test.
- Task run, 2026-12-01, UE 5.8 editor on Windows 11, without `-ResumeRunTest`:
  - A 379-test run was stopped after 307 tests had completed lines.
  - The log split gave 72 remaining paths. The plus-joined filter was 4157 characters, and the batch command line was 5002.
  - The rerun logged `Found 72 automation tests`, and its report counted 68 succeeded, 3 failed and 1 succeeded with warnings.
  - The merged 379 results compared one by one with a baseline run.
- The `-ResumeRunTest` path was read in the engine source but not run in this task.
