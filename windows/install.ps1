<#
.SYNOPSIS  Pasang lyricimage (aplikasi terminal) di Windows 10/11 — tanpa hak admin.
.DESCRIPTION
  1. Mencari Python 3.9+ (memasangnya via winget bila belum ada)
  2. Membuat virtualenv di %LOCALAPPDATA%\LyricImage\venv
  3. Memasang lyricimage dari GitHub (atau dari folder lokal dengan -FromLocal)
  4. Mengunduh Chromium untuk Playwright
  5. Menambahkan perintah `lyricimage` ke PATH pengguna
.EXAMPLE   powershell -ExecutionPolicy Bypass -File install.ps1
.EXAMPLE   powershell -ExecutionPolicy Bypass -File install.ps1 -FromLocal
#>
param(
  [string]$Dir = "$env:LOCALAPPDATA\LyricImage",
  [string]$Source = "https://github.com/kliwon131987/lyric-image-motion/archive/refs/heads/main.zip",
  [switch]$FromLocal,
  [switch]$NoChromium
)
$ErrorActionPreference = "Stop"
function Step($m) { Write-Host "`n==> $m" -ForegroundColor Cyan }

function Find-Python {
  $cands = @(
    @{ Exe = "py";      Extra = @("-3") },
    @{ Exe = "python";  Extra = @() },
    @{ Exe = "python3"; Extra = @() }
  )
  foreach ($c in $cands) {
    if (-not (Get-Command $c.Exe -ErrorAction SilentlyContinue)) { continue }
    try {
      $v = & $c.Exe @($c.Extra) -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
      if ($LASTEXITCODE -eq 0 -and $v) {
        $p = $v.Trim().Split('.')
        if ([int]$p[0] -eq 3 -and [int]$p[1] -ge 9) { return $c }
      }
    } catch { }
  }
  return $null
}

Step "Mencari Python 3.9+"
$py = Find-Python
if (-not $py) {
  Write-Host "Python belum ada — memasang via winget…"
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    throw "winget tidak tersedia. Pasang Python 3.12 dari https://www.python.org/downloads/ (centang 'Add python.exe to PATH'), lalu jalankan skrip ini lagi."
  }
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  Write-Host "Python terpasang. Tutup & buka ulang terminal, lalu jalankan skrip ini sekali lagi." -ForegroundColor Yellow
  exit 0
}
Write-Host ("Python: " + $py.Exe + " " + ($py.Extra -join " "))

Step "Membuat virtualenv di $Dir"
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
$venv = Join-Path $Dir "venv"
& $py.Exe @($py.Extra) -m venv $venv
$vpy = Join-Path $venv "Scripts\python.exe"
& $vpy -m pip install --upgrade pip

Step "Memasang lyricimage"
if ($FromLocal) {
  $root = Split-Path -Parent $PSScriptRoot
  & $vpy -m pip install --upgrade $root
} else {
  & $vpy -m pip install --upgrade $Source
}

if (-not $NoChromium) {
  Step "Mengunduh Chromium (sekali saja, ±150 MB)"
  & (Join-Path $venv "Scripts\lyricimage.exe") setup
}

Step "Menambahkan ke PATH"
$bin = Join-Path $Dir "bin"; New-Item -ItemType Directory -Force -Path $bin | Out-Null
Set-Content -Path (Join-Path $bin "lyricimage.cmd") -Encoding ASCII -Value "@echo off`r`n`"$venv\Scripts\lyricimage.exe`" %*"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (($userPath -split ";") -notcontains $bin) {
  [Environment]::SetEnvironmentVariable("Path", ($userPath.TrimEnd(";") + ";" + $bin), "User")
  Write-Host "PATH diperbarui (berlaku di terminal baru)."
}
Write-Host "`nSelesai! Buka terminal BARU lalu ketik:  lyricimage" -ForegroundColor Green
Write-Host "Uji instalasi:  lyricimage doctor   |   lyricimage demo"
