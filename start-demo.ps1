$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$logDir = Join-Path $projectRoot '.local-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

function Test-LocalPort([int]$port) {
  return [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)
}

$pythonExe = (Get-Command python).Source
$npmExe = (Get-Command npm.cmd).Source

if (-not (Test-LocalPort 8000)) {
  Start-Process -WindowStyle Hidden -FilePath $pythonExe -ArgumentList @('-m', 'backend.server') -WorkingDirectory $projectRoot -RedirectStandardOutput (Join-Path $logDir 'python.log') -RedirectStandardError (Join-Path $logDir 'python-error.log') | Out-Null
}

if (-not (Test-LocalPort 3001)) {
  Start-Process -WindowStyle Hidden -FilePath $npmExe -ArgumentList @('run', 'dev') -WorkingDirectory $projectRoot -RedirectStandardOutput (Join-Path $logDir 'next.log') -RedirectStandardError (Join-Path $logDir 'next-error.log') | Out-Null
}

for ($attempt = 0; $attempt -lt 20; $attempt++) {
  if ((Test-LocalPort 3001) -and (Test-LocalPort 8000)) { break }
  Start-Sleep -Milliseconds 500
}

if ((Test-LocalPort 3001) -and (Test-LocalPort 8000)) {
  Write-Output 'Break Buddy is running at http://127.0.0.1:3001'
} else {
  Write-Output 'Startup is still in progress or failed. Check .local-logs in the Dream 11 folder.'
}
