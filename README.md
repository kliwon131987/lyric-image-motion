# lyric-image-motion · `lyricimage`

**Aplikasi terminal (Windows-first, juga jalan di Linux/macOS) untuk membuat lyric video bergaya motion-collage**
dari file **mp3 + lirik + foto** milik Anda — kata muncul per kata mengikuti vokal, kamera 3D, stiker emoji,
label kertas sobek, jendela macOS, halftone, dan transisi blur — sampai render **MP4 (H.264 + AAC, 24 fps)**.

[![CI](https://github.com/kliwon131987/lyric-image-motion/actions/workflows/ci.yml/badge.svg)](https://github.com/kliwon131987/lyric-image-motion/actions/workflows/ci.yml)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-blue)
![Python](https://img.shields.io/badge/python-3.9%2B-green)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

![Contoh keluaran (data demo sintetis)](docs/img/preview-demo.png)
<sub>Contoh frame dari `lyricimage demo` (foto abstrak sintetis). Dengan foto Anda sendiri hasilnya jauh lebih hidup.</sub>

---

## Isi

- [Fitur](#fitur) · [Instalasi Windows](#instalasi-windows) · [Mulai cepat](#mulai-cepat) · [Perintah](#perintah)
- [Asset yang didukung](#asset-yang-didukung) · [Format lirik](#format-lirik) · [Template](#template-scene)
- [Cara kerja](#cara-kerja) · [Memakai sebagai skill AI agent](#memakai-sebagai-skill-ai-agent)
- [Dokumentasi lengkap](#dokumentasi-lengkap) · [Lisensi](#lisensi)

## Fitur

- **Satu perintah**: `lyricimage run --audio lagu.mp3 --lyrics lyrics.txt --photos foto/ --out hasil.mp4`
- **Menu interaktif**: ketik `lyricimage` saja → wizard tanya-jawab (cocok untuk pengguna non-teknis).
- **Sinkron audio**: tempo, ketukan, dan jeda vokal dianalisis dari mp3; timestamp LRC dari Anda selalu diutamakan.
- **Asset Anda**: foto/video footage, **referensi gaya** (gambar/video → palet warna tema), font sendiri.
- **5 template scene** otomatis dipilih dan diurutkan; foto ditempatkan sesuai karakternya (potret, lanskap, gelap, kontras).
- **Hasil konsisten**: setiap frame dihitung dari waktu `t` (deterministik), bisa diulang persis.
- **Tahan batas waktu**: render dipecah per chunk dan **bisa dilanjutkan** bila terputus.
- **Lintas rasio**: 4:3, 16:9, 9:16 (Reels/TikTok), atau ukuran bebas.
- **Mandiri**: font bawaan berlisensi terbuka, ffmpeg ikut terpasang lewat pip, Chromium diunduh otomatis lewat `lyricimage setup`.
- **Skill AI agent**: folder `skill/` siap pasang di Claude, Antigravity, Cursor, OpenCode, Gemini CLI, Codex/ChatGPT.

## Instalasi Windows

> Panduan rinci + pemecahan masalah: [docs/INSTALL-WINDOWS.md](docs/INSTALL-WINDOWS.md)

**Persyaratan:** Windows 10/11 64-bit, koneksi internet (sekali, untuk unduhan awal), ±1 GB ruang disk.

### Cara 1 — Installer PowerShell (disarankan)

Tanpa hak admin. Mengurus Python (via winget bila belum ada), virtualenv, aplikasi, Chromium, dan PATH.

```powershell
git clone https://github.com/kliwon131987/lyric-image-motion.git
cd lyric-image-motion
powershell -ExecutionPolicy Bypass -File windows\install.ps1 -FromLocal
```

Tanpa git: unduh ZIP repositori ini (Code → Download ZIP), ekstrak, lalu jalankan perintah `install.ps1` di atas dari foldernya.
Buka **terminal baru**, lalu:

```powershell
lyricimage doctor     # cek instalasi
lyricimage demo       # buat demo.mp4 untuk uji coba
lyricimage            # menu interaktif
```

### Cara 2 — `lyricimage.exe` (tanpa Python)

Unduh `lyricimage-windows-x64.zip` dari halaman **Releases** (dibangun otomatis oleh GitHub Actions), ekstrak, lalu:

```powershell
.\lyricimage.exe setup     # sekali: mengunduh Chromium (±150 MB)
.\lyricimage.exe           # menu interaktif
```

### Cara 3 — pip (untuk yang sudah punya Python 3.9+)

```powershell
pip install "https://github.com/kliwon131987/lyric-image-motion/archive/refs/heads/main.zip"
lyricimage setup
```

Linux/macOS: perintah pip yang sama; Linux perlu font emoji (`sudo apt install fonts-noto-color-emoji`).

## Mulai cepat

Siapkan folder:

```
lyricimage-input\
├── audio\lagu.mp3          ← wajib
├── lyrics.txt              ← wajib (lihat format di bawah)
├── photos\                 ← foto/video footage Anda (jpg, png, webp, mp4 …)
└── style_ref\              ← opsional: gambar/video referensi gaya (diambil warnanya)
```

```powershell
lyricimage run --audio lyricimage-input\audio\lagu.mp3 --lyrics lyricimage-input\lyrics.txt `
               --photos lyricimage-input\photos --style-ref lyricimage-input\style_ref --out hasil.mp4
```

Cek dulu `work\preview.png` (contact sheet) — dibuat sebelum render penuh. Untuk Reels/TikTok tambahkan `--size 1080x1920`.

## Perintah

| Perintah | Fungsi |
|---|---|
| `lyricimage` | menu interaktif |
| `lyricimage wizard` | tanya-jawab membuat video |
| `lyricimage run …` | audio + lirik + foto → MP4 (semua langkah) |
| `lyricimage demo` | video contoh dari data sintetis (uji instalasi) |
| `lyricimage doctor` | periksa Python, ffmpeg, Chromium, font |
| `lyricimage setup` | pasang Chromium, cek ffmpeg |
| `lyricimage audio` / `ingest` / `project` / `build` / `preview` / `render` | langkah terpisah (lanjutan) |

Opsi penting `run`: `--size WxH` · `--fps` · `--templates A,B,C,D,E` · `--fonts DIR` · `--work DIR` · `--stage project|build|preview|render` ·
`--workers N` · `--budget DETIK` (exit code 3 = belum selesai, jalankan lagi untuk lanjut) · `--artist --title --album --year --blurb`.
Referensi lengkap: [docs/USAGE.md](docs/USAGE.md).

## Asset yang didukung

| Asset | Format | Dipakai untuk |
|---|---|---|
| Audio | mp3, wav, m4a, flac, ogg | soundtrack + analisis beat/jeda vokal |
| Lirik | `.txt`, LRC | teks, timing, penanda kata hero |
| Foto / footage | jpg, png, webp, mp4, mov, mkv | panel foto, polaroid, latar, film strip, halftone |
| Referensi gaya | gambar / video | **palet warna** tema (hero, highlight, kertas, papan) |
| Font | ttf, otf, woff2 | ganti font: `hero.ttf`, `chip.ttf`, `label.ttf`, `serif.ttf`, `script.ttf`, `sans.ttf` |

Anda hanya perlu menyediakan foto yang Anda punya haknya. Tanpa foto, aplikasi memakai foto abstrak sintetis (dengan peringatan).

## Format lirik

```text
# artist: Nama Artis
# title: Judul Lagu
# album: Nama Album
# year: 2026
# blurb: Sinopsis pendek untuk paragraf kecil di scene papan tulis

[00:03.20] Kita terus berlari sampai *mampus*     ← timestamp LRC (boleh sebagian)
Dalam gelap malam yang panjang                    ← tanpa timestamp = diestimasi dari audio

@scene D                                          ← paksa template scene berikutnya
Mulut dibungkam, suara kita
Terjebak di dalam *melankolia*
```

`*kata*` = hero raksasa · `_kata_` = aksen cursive · KATA KAPITAL = hero · baris kosong = scene baru · emoji ditulis langsung ·
kata kunci seperti *api, mata, hati, rantai, doa, uang* otomatis mendapat stiker. Detail: [docs/LYRICS-FORMAT.md](docs/LYRICS-FORMAT.md).

## Template scene

| Kode | Gaya | Suasana |
|---|---|---|
| `A` | Chalkboard 3D hijau, film strip, polaroid, matahari | pembuka / narasi |
| `B` | Scrapbook 3 kartu foto miring, label kertas sobek, bokeh | tegang / marah |
| `C` | Desktop macOS: jendela Finder, chip highlight pink, dock | lembut / nostalgia |
| `D` | Lingkaran halftone, cincin daun, lakban hitam, baris emoji | lantang / protes |
| `E` | Sinematik gelap merah, jeruji, serif krem | klimaks (selalu scene terakhir) |

Template tidak pernah sama dua kali berturut-turut kecuali dipaksa. Spesifikasi visual: [docs/TEMPLATES.md](docs/TEMPLATES.md).

## Cara kerja

```mermaid
flowchart LR
  A[mp3] --> B[audio: bpm, beat, jeda vokal]
  F[foto / video] --> C[ingest: varian bw, halftone, blur, red]
  R[referensi gaya] --> D[palet warna tema]
  L[lirik] --> E[project: timing + storyboard]
  B --> E
  C --> E
  D --> E
  E --> G[build: HTML + font + gambar]
  G --> H[render: Chromium per frame]
  H --> I[ffmpeg: H.264 + audio]
  I --> J[hasil.mp4]
```

Setiap visual adalah fungsi dari waktu `t` (`window.seek(t)`), sehingga render identik dan bisa dipotong menjadi chunk. Lihat [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Memakai sebagai skill AI agent

Folder [`skill/lyricimage`](skill/lyricimage) memakai standar `SKILL.md` dan memanggil CLI `lyricimage`:

| Agent | Perintah (bash) | PowerShell |
|---|---|---|
| Claude (Code / app) | `skill/install-skill.sh claude [--global]` atau `--zip` lalu unggah | `windows\install-skill.ps1 -Agent claude [-Global]` |
| Antigravity IDE & CLI | `skill/install-skill.sh antigravity [--global]` | `-Agent antigravity` |
| Cursor · OpenCode · Gemini CLI · Codex/ChatGPT | `… cursor` / `opencode` / `gemini` / `codex` | `-Agent …` |

Detail dan lokasi folder tiap agent: [docs/AGENT-SKILL.md](docs/AGENT-SKILL.md).

## Dokumentasi lengkap

| Dokumen | Isi |
|---|---|
| [docs/INSTALL-WINDOWS.md](docs/INSTALL-WINDOWS.md) | instalasi Windows langkah demi langkah, update, hapus |
| [docs/USAGE.md](docs/USAGE.md) | semua perintah & opsi, resep penggunaan |
| [docs/LYRICS-FORMAT.md](docs/LYRICS-FORMAT.md) | format lirik, LRC, penanda, kamus stiker |
| [docs/TEMPLATES.md](docs/TEMPLATES.md) | spesifikasi 5 template & tema warna |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | arsitektur & format `project.json` |
| [docs/AGENT-SKILL.md](docs/AGENT-SKILL.md) | memakai skill di AI agent |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | masalah umum & solusi |
| [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | pengembangan, tes, build `.exe`, rilis |

## Lisensi

Kode: [MIT](LICENSE). Font bawaan (Anton, Archivo Black, Playfair Display, Inter: SIL OFL 1.1; Special Elite: Apache 2.0) —
lisensi di [`src/lyricimage/fonts/licenses`](src/lyricimage/fonts/licenses). Foto, audio, dan lirik yang Anda masukkan tetap
milik/tanggung jawab Anda; pastikan Anda berhak memakainya.
