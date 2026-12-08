<#
.SYNOPSIS  Pasang SKILL lyricimage ke agent AI (Claude, Antigravity, Cursor, OpenCode, Gemini CLI, Codex).
.EXAMPLE   .\install-skill.ps1 -Agent antigravity -Global
.EXAMPLE   .\install-skill.ps1 -Agent all -ProjectDir C:\proyek\saya
#>
param(
  [ValidateSet("claude","antigravity","cursor","opencode","gemini","codex","all")][string]$Agent = "all",
  [switch]$Global,
  [string]$ProjectDir = (Get-Location).Path
)
$src = Join-Path (Split-Path -Parent $PSScriptRoot) "skill\lyricimage"
if (-not (Test-Path $src)) { throw "folder skill tidak ditemukan: $src" }
$h = $env:USERPROFILE
$map = @{
  claude      = @{ g = "$h\.claude\skills";            p = "$ProjectDir\.claude\skills" }
  antigravity = @{ g = "$h\.gemini\config\skills";     p = "$ProjectDir\.agents\skills" }
  cursor      = @{ g = "$h\.cursor\skills";            p = "$ProjectDir\.cursor\skills" }
  opencode    = @{ g = "$h\.config\opencode\skills";   p = "$ProjectDir\.opencode\skills" }
  gemini      = @{ g = "$h\.gemini\skills";            p = "$ProjectDir\.gemini\skills" }
  codex       = @{ g = "$h\.codex\skills";             p = "$ProjectDir\.codex\skills" }
}
$targets = if ($Agent -eq "all") { $map.Keys } else { @($Agent) }
foreach ($a in $targets) {
  $base = if ($Global) { $map[$a].g } else { $map[$a].p }
  $dest = Join-Path $base "lyricimage"
  New-Item -ItemType Directory -Force -Path $base | Out-Null
  if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
  Copy-Item -Recurse -Force $src $dest
  Write-Host "OK  $a -> $dest"
}
Write-Host "`nPastikan aplikasinya juga terpasang:  lyricimage doctor"
