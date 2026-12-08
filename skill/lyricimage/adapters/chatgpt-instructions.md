# Memakai lyricimage di ChatGPT

Dukungan skill di ChatGPT berbeda per paket/aplikasi — cek menu **Skills** di aplikasi Anda.

**A. Skill (disarankan, bila tersedia)** — zip folder `skill/lyricimage` (atau unduh dari Releases), unggah zip di pengaturan skill ChatGPT
(aplikasi desktop / Codex), lalu panggil dengan `@lyricimage` di chat. Untuk Codex CLI / ekstensi IDE: `./skill/install-skill.sh codex [--global]` (Windows: `windows\install-skill.ps1 -Agent codex`)
dan panggil `$lyricimage` atau `/skills`.

**B. Tanpa fitur skill** — tempel blok di bawah ke *Custom Instructions* / instruksi proyek / Custom GPT, dan unggah
folder `lyricimage` (zip) sebagai file pengetahuan, dan pasang aplikasinya (lihat README repo). Perhatian: sandbox ChatGPT biasa umumnya **tidak punya Chromium dan jaringan**,
jadi render penuh mungkin tidak bisa dijalankan di sana; minta ia menyiapkan `lyrics.txt` + perintah `run_all.py`, lalu jalankan di komputer Anda.

```
Saat user meminta lyric video / video lirik atau mengunggah mp3 + lirik + foto: baca lyricimage/SKILL.md dan ikuti.
Jalankan `lyricimage doctor`; bila Python+Playwright+ffmpeg tersedia jalankan `lyricimage run ...`, preview dulu
(work/preview.png) lalu render. Jika lingkungan tidak bisa render, buat lyrics.txt (format di SKILL.md §3) dan berikan
perintah `lyricimage run` lengkap agar user menjalankannya sendiri. Jangan menjanjikan MP4 yang tidak bisa dibuat.
```
