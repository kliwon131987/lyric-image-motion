---
name: lyricimage
description: Membuat lyric video bergaya motion-collage (scrapbook, jendela macOS, papan tulis 3D, halftone, sinematik gelap) dari audio mp3, lirik, dan foto/referensi gambar milik user sampai render MP4 dengan audio, memakai aplikasi terminal `lyricimage`. Gunakan setiap kali user menyebut lyric video, video lirik, kinetic typography lagu, video lirik TikTok/Reels, "lyricimage", atau memberi mp3 + lirik + foto lalu minta dijadikan video; juga bila user melampirkan gambar/video referensi gaya untuk ditiru warnanya. Bekerja di agent yang punya shell + Python (Claude, Antigravity IDE/CLI, Cursor, OpenCode, Gemini CLI, Codex/ChatGPT).
---

# lyricimage — Lyric Video Motion Collage (skill + aplikasi terminal)

Skill ini memakai aplikasi terminal **`lyricimage`** (repo: https://github.com/kliwon131987/lyric-image-motion).
Agent tidak menulis ulang engine: kumpulkan asset user, jalankan CLI, periksa preview, serahkan MP4.

## 0. Pastikan aplikasinya terpasang

```bash
lyricimage doctor || python -m lyricimage doctor
```
Bila perintah tidak ada: `pip install "https://github.com/kliwon131987/lyric-image-motion/archive/refs/heads/main.zip"`
lalu `lyricimage setup` (memasang Chromium; sekali). Di sandbox Python terkelola tambahkan `--break-system-packages`.
Windows: bisa juga lewat `windows\install.ps1` atau `lyricimage.exe` dari halaman Releases.
Bila `doctor` menampilkan baris `XX`, jalankan perintah perbaikan yang tertera; ulangi sampai SIAP.

## 1. Asset dari user

| Jenis | Format | Opsi `lyricimage run` |
|---|---|---|
| **Audio** (wajib) | mp3 wav m4a flac ogg — soundtrack **dan** sumber analisis beat/jeda vokal | `--audio` |
| **Lirik** (wajib) | `.txt` / LRC (format §3) | `--lyrics` |
| **Foto/footage** | jpg png webp; mp4 mov (frame diambil otomatis) | `--photos` (boleh diulang) |
| **Referensi gaya** | gambar/video — hanya **palet warnanya** diambil | `--style-ref` |
| **Font** (opsional) | `hero.ttf chip.ttf label.ttf serif.ttf script.ttf sans.ttf` | `--fonts` |
| Metadata | footer: artis · judul · album · ©tahun | `--artist --title --album --year --blurb` atau header `# artist:` di lirik |

Cari file yang diunggah user (folder upload agent / workspace / path yang disebut), kelompokkan menurut ekstensi.
**Tanyakan hanya yang kurang** (audio atau lirik). Tanpa foto → foto abstrak sintetis + peringatan; beri tahu user.
Jangan mengarang/mengunduh foto orang atau berhak cipta; pakai yang diberikan user saja.

## 2. Perintah

```bash
# satu perintah (agent: gunakan --budget agar aman dari batas waktu per perintah)
lyricimage run --audio lagu.mp3 --lyrics lyrics.txt --photos ./foto --style-ref ./ref_gaya \
               --size 768x576 --out hasil.mp4 --budget 240
```
- **Exit code 3** = batas `--budget` habis, belum selesai → jalankan **perintah yang sama persis** lagi (melanjutkan dari chunk jadi). Ulangi sampai 0. Jangan pakai proses background.
- Berhenti lebih awal: `--stage project|build|preview|render`. Preview cepat: `lyricimage preview --work work --step 1.5` → `work/preview.png`.
- Langkah terpisah: `audio` → `ingest` → `project` → `build` → `preview` → `render` (`lyricimage -h`).
- Rasio: default 4:3 `768x576`; Reels/TikTok `1080x1920`; YouTube `1280x720`. Ukuran besar = render lebih lama.
- Uji cepat tanpa asset user: `lyricimage demo --out demo.mp4`.

## 3. Format lirik

```
# artist: Nama Artis
# title: Judul Lagu
# album: Nama Album
# year: 2026
# blurb: Sinopsis pendek (paragraf kecil di scene papan tulis)

[00:03.20] Kita terus berlari sampai *mampus*   <- timestamp LRC boleh sebagian
Dalam gelap malam yang panjang                  <- tanpa timestamp = diestimasi dari audio

@scene D                                        <- paksa template scene berikutnya (A–E)
Mulut dibungkam, suara kita
Terjebak di dalam *melankolia*
```
`*kata*` = hero raksasa · `_kata_` = accent cursive · KATA KAPITAL ≥4 huruf = hero otomatis · baris kosong = scene baru ·
emoji ditulis langsung; kata kunci (api, mata, hati, rantai, doa, uang, polisi…) otomatis diberi stiker.
Timestamp user selalu menang atas estimasi. Tanpa timestamp = **estimasi** → beri tahu user, tawarkan LRC.

## 4. Template (urutan referensi; E dikunci untuk scene terakhir)

`A` Chalkboard 3D hijau + film strip · `B` Scrapbook 3 kartu foto + label sobek · `C` Desktop macOS + chip pink ·
`D` Lingkaran halftone + cincin daun + lakban · `E` Sinematik gelap merah + jeruji + serif.
Ubah urutan: `--templates A,B,D,C,E` atau `@scene X`. Detail: `references/templates.md`.

## 5. Penyerahan

1. **Lihat `work/preview.png`** sebelum/selagi render: teks tidak terpotong, tiap scene punya hero, emoji berwarna (bukan kotak), foto tidak salah crop.
2. Verifikasi hasil: durasi ≈ durasi audio, ada stream video h264 + audio aac (`ffmpeg -i hasil.mp4`).
3. Serahkan MP4 lewat mekanisme file agent + 1–2 kalimat: durasi, rasio, jumlah scene, dan **apa yang diestimasi** (timing, foto sintetis, font).
4. Tawarkan revisi: urutan template, warna (`theme` di `work/project.json` lalu `lyricimage build` + `render`, atau `--style-ref` baru), timing (LRC), rasio.

## 6. Masalah umum

| Gejala | Solusi |
|---|---|
| `doctor` Chromium XX | `lyricimage setup` (butuh jaringan sekali) |
| Emoji jadi kotak | pasang font emoji berwarna (Linux: `fonts-noto-color-emoji`; Windows/macOS bawaan) |
| Teks tidak pas dengan vokal | beri LRC |
| Chromium/ffmpeg tak bisa dipasang (tanpa jaringan/shell) | **mode terbatas**: siapkan `lyrics.txt` + perintah `lyricimage run` lengkap untuk dijalankan user di komputernya; jangan menjanjikan MP4 |
