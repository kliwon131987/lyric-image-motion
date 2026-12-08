# Hapus lyricimage: powershell -ExecutionPolicy Bypass -File uninstall.ps1
param([string]$Dir = "$env:LOCALAPPDATA\LyricImage", [switch]$RemoveChromium)
$ErrorActionPreference = "Stop"
$bin = Join-Path $Dir "bin"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$new = (($userPath -split ";") | Where-Object { $_ -and $_ -ne $bin }) -join ";"
[Environment]::SetEnvironmentVariable("Path", $new, "User")
if (Test-Path $Dir) { Remove-Item -Recurse -Force $Dir }
if ($RemoveChromium) { $pw = "$env:LOCALAPPDATA\ms-playwright"; if (Test-Path $pw) { Remove-Item -Recurse -Force $pw } }
Write-Host "lyricimage dihapus."
