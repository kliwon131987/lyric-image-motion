# Memakai lyricimage sebagai skill AI agent

Folder [`skill/lyricimage`](../skill/lyricimage) berisi `SKILL.md` (standar terbuka Agent Skills), referensi template, dan adaptor.
Skill **tidak membawa kode**; ia memerintahkan agent memakai aplikasi `lyricimage`, jadi aplikasinya harus terpasang di mesin tempat agent bekerja
(`pip install …` + `lyricimage setup`, atau `windows\install.ps1`).

## Lokasi pemasangan (sesuai dokumentasi masing-masing agent saat repo ini ditulis)

| Agent | Proyek | Global |
|---|---|---|
| Claude (Code) | `.claude/skills/lyricimage/` | `~/.claude/skills/lyricimage/` |
| Claude (claude.ai / app) | unggah zip di Customize → Skills | — |
| Antigravity (IDE & CLI) | `.agents/skills/lyricimage/` (lama: `.agent/skills/`) | `~/.gemini/config/skills/` (lama: `~/.gemini/antigravity/skills/`) |
| Cursor | `.cursor/skills/lyricimage/` | `~/.cursor/skills/lyricimage/` |
| OpenCode | `.opencode/skills/lyricimage/` | `~/.config/opencode/skills/lyricimage/` (juga membaca `.claude/skills`, `.agents/skills`) |
| Gemini CLI | `.gemini/skills/lyricimage/` | `~/.gemini/skills/lyricimage/` |
| Codex / ChatGPT | `.codex/skills/lyricimage/` | `~/.codex/skills/lyricimage/` |

Lokasi dapat berubah antar versi; bila skill tidak muncul, cek dokumentasi/menu *Skills* agent dan salin foldernya ke lokasi yang disebut.

## Pasang

```bash
skill/install-skill.sh antigravity --global      # bash: claude | antigravity | cursor | opencode | gemini | codex | all
skill/install-skill.sh --zip                      # membuat lyricimage-skill.zip untuk diunggah
```
```powershell
windows\install-skill.ps1 -Agent claude -Global   # PowerShell
```

## Agent tanpa dukungan skill

Salin isi `skill/lyricimage/adapters/`: `AGENTS.md` (OpenCode, Codex, Cursor, dll.), `GEMINI.md` (Gemini/Antigravity),
`cursor/lyricimage.mdc` (→ `.cursor/rules/`), `chatgpt-instructions.md` (Custom Instructions / Custom GPT).

## Cara agent bekerja dengan asset Anda

1. Anda mengunggah/menyebut **mp3, lirik, foto, (opsional) referensi gaya**.
2. Agent menjalankan `lyricimage doctor`, lalu `lyricimage run … --budget 240` (ulang bila exit code 3).
3. Agent memeriksa `work/preview.png`, menyerahkan MP4, dan melaporkan apa yang diestimasi.

Catatan ChatGPT/Gemini versi web: sandbox umumnya tanpa Chromium & jaringan sehingga render penuh mungkin tidak bisa; agent akan menyiapkan lirik + perintah untuk Anda jalankan sendiri.
