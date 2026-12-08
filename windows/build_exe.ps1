# Membuat dist\lyricimage\lyricimage.exe + zip (butuh Python 3.9+). Jalankan dari root repo:
#   powershell -ExecutionPolicy Bypass -File windows\build_exe.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
python -m venv .build-venv
& .\.build-venv\Scripts\python.exe -m pip install --upgrade pip
& .\.build-venv\Scripts\python.exe -m pip install . pyinstaller
& .\.build-venv\Scripts\python.exe -m PyInstaller windows\lyricimage.spec --noconfirm
$zip = "dist\lyricimage-windows-x64.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path "dist\lyricimage\*" -DestinationPath $zip
Write-Host "Selesai: $zip"
Write-Host "Pengguna: ekstrak zip -> jalankan  lyricimage.exe setup  (sekali, unduh Chromium) -> lyricimage.exe"
