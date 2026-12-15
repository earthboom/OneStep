# OneStep 이동 후 개인 연결 복구

PowerShell에서 첫 블록을 통째로 실행하세요(Python 3.8+). 팀 지침과 수정 사항은 유지됩니다.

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

두 곳 모두 `Personal connection verified`가 뜨면 각 폴더에서 새 AI 세션을 여세요. 공유 경로나 ZIP 설정과 충돌하면 팀과 조율 후 재시도하세요.

## 나중에 Game Fix만 해제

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

`False`면 해제됐습니다. Game Main은 유지됩니다.
