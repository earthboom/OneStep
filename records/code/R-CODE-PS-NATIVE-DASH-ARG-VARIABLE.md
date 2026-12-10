---
id: R-CODE-PS-NATIVE-DASH-ARG-VARIABLE
title: "PowerShell passed -name=$var to a native program without expanding the variable"
summary: "In PowerShell 7, a bare native-command argument that starts with a dash and joins a variable with '=' (such as -abslog=$t) reaches the program as the literal text $t. Quote the whole argument (\"-abslog=$t\") when it carries a variable."
kind: error
scope: "PowerShell 7 call operator (&) or direct invocation of a native executable with dash-prefixed name=value options built from variables"
keywords: [PowerShell, native command, argument parsing, variable expansion, call operator, "&", dash argument, "-name=$var", quoting, UnrealEditor-Cmd.exe, "-abslog", log path, headless automation]
status: resolved
checked_at: '2026-12-07'
context:
  platform: Windows 11
  shell: "PowerShell 7.6.10"
trigger: "Running a native executable from PowerShell with an unquoted option such as -abslog=$LogPath inside a loop that builds the path per iteration"
symptom: "The program ran but the per-iteration log file never appeared at the expected path; reading the results from that path failed with a missing-file error"
cause_status: confirmed
prevention: "Wrap each dash-prefixed name=value argument that contains a variable in double quotes, and confirm the expanded text with a probe such as `& cmd /c echo` before a long run"
prevention_status: verified
---

## Expected and observed

A loop ran an Unreal editor automation command three times, each with `-abslog=$t` where `$t` held a different absolute log path. Expected: three log files at those paths. Observed: the editor ran each time, but none of the three files existed, so the follow-up `Select-String -Path $t` failed. The project's default log folder also held no new log for those runs. Other arguments in the same command were already quoted strings or literals and were passed correctly.

## Cause and resolution

Confirmed with a probe in the same shell: with `$t="E:/x/y.log"`, `& cmd /c echo -abslog=$t` printed `-abslog=$t`, while `& cmd /c echo "-abslog=$t"` printed `-abslog=E:/x/y.log`. PowerShell takes a bare token that begins with `-` and contains `=` as a single literal argument for a native command, so the variable inside it is not expanded. The program received the literal `$t` as its log path. Where it wrote that file was not determined.

Resolution: quote the whole argument (`"-abslog=$t"`). The rerun produced all three log files at the expected paths, and the result lines were read from them.

## Recheck and prevention

On 2026-12-07 the quoted form produced every expected log file in three consecutive runs. The `cmd /c echo` probe shows the difference before any long run and detects the original failure: the unquoted form echoes the variable name.

Applies to dash-prefixed `name=value` tokens passed to native programs. Arguments that are already quoted strings, such as `"-ExecCmds=Automation RunTests $Tests"`, expand normally. `-name:$var` forms and Windows PowerShell 5.1 were not tested. For `Start-Process -ArgumentList`, the separate quoting problem in [R-CODE-PS-STARTPROCESS-ARG-QUOTING](R-CODE-PS-STARTPROCESS-ARG-QUOTING.md) also applies.

## Evidence

- Session observation, 2026-12-07, PowerShell 7.6.10 on Windows 11: the three runs with missing log files, the `cmd /c echo` probe output quoted above, and the quoted rerun that produced the files.
- [about_Parsing, argument mode](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_parsing): documents how argument-mode tokens are expanded. The page was not re-fetched in this session; the probe output is the checked evidence.
