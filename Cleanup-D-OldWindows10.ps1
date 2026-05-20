$ErrorActionPreference = "Stop"

Write-Host "Current Windows directory: $env:windir"
if ($env:windir -notlike "C:\Windows*") {
    throw "Current Windows is not running from C:\Windows. Stop to avoid deleting the active system."
}

$targets = @(
    "D:\Windows",
    "D:\hiberfil.sys",
    "D:\pagefile.sys",
    "D:\swapfile.sys",
    "D:\DumpStack.log.tmp",
    "D:\WinPEpge.sys"
)

$existing = $targets | Where-Object { Test-Path -LiteralPath $_ }
if (-not $existing) {
    Write-Host "No old Windows 10 core files found on D:."
    exit 0
}

Write-Host "The following old Windows 10 files/folders will be removed:"
$existing | ForEach-Object { Write-Host "  $_" }
Write-Host ""
$answer = Read-Host "Type DELETE to continue"
if ($answer -ne "DELETE") {
    Write-Host "Cancelled."
    exit 1
}

if (Test-Path -LiteralPath "D:\Windows") {
    Write-Host "Taking ownership of D:\Windows ..."
    & takeown.exe /F "D:\Windows" /R /D Y | Out-Null
    & icacls.exe "D:\Windows" /grant "*S-1-5-32-544:F" /T /C | Out-Null
}

foreach ($path in $existing) {
    if (Test-Path -LiteralPath $path) {
        Write-Host "Removing $path ..."
        Remove-Item -LiteralPath $path -Recurse -Force
    }
}

Write-Host ""
Write-Host "Done. Restart Windows 11 once after cleanup."
