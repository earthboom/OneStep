# Restore personal links after moving OneStep

Run the first block in full in PowerShell with Python 3.8 or later. Team instructions and pending edits stay intact.

```powershell
& {
  $ErrorActionPreference = 'Stop'
  function Invoke-OneStepLink {
    py -3 'C:\AI Tools\OneStep\link_project.py' @args
    if ($LASTEXITCODE) { throw 'OneStep failed' }
  }
  Invoke-OneStepLink --register
  Invoke-OneStepLink --register --check
  foreach ($p in 'D:\Game Main','D:\Game Fix') {
    Invoke-OneStepLink $p --local
    Invoke-OneStepLink $p --local --check
  }
}
```

Once both worktrees report `Personal connection verified`, open a new AI session in each. If a shared checkout or ZIP configuration conflicts, coordinate with the team before retrying.

## Later, disconnect Game Fix only

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $gitDir = git --git-dir 'D:\Game Fix\.git' rev-parse --absolute-git-dir
  if ($LASTEXITCODE -or !$gitDir) { throw 'Check Game Fix' }
  $m = Join-Path $gitDir 'onestep-local.json'
  Remove-Item -LiteralPath $m
  Test-Path -LiteralPath $m
}
```

A result of `False` confirms removal. Game Main stays connected.
