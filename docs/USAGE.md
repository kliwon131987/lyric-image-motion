# Panduan pemakaian

## Dua cara memakai

1. **Interaktif:** ketik `lyricimage` → pilih *Buat lyric video baru* → jawab pertanyaan.
2. **Perintah:** `lyricimage run …` (cocok untuk skrip/otomasi/AI agent).

## `lyricimage run`

```text
lyricimage run --audio A --lyrics L [--photos DIR]… [--style-ref DIR]… [opsi]
```

| Opsi | Default | Keterangan |
|---|---|---|
| `--audio` | wajib | mp3/wav/m4a/flac/ogg |
| `--lyrics` | wajib | `.txt` atau LRC ([format](LYRICS-FORMAT.md)) |
| `--photos` | — | folder/file gambar atau video; boleh diulang |
| `--style-ref` | — | gambar/video referensi gaya → palet warna |
| `--fonts` | — | folder font user (`hero.ttf`, `serif.ttf`, …) |
| `--size WxH` | `768x576` | `1280x720` (16:9), `1080x1920` (9:16) |
| `--fps` | `24` | |
| `--templates` | `A,B,C,D,E` | urutan template, mis. `A,B,D,C,E` |
| `--work` | `work` | folder kerja (perantara + `preview.png`) |
| `--out` | `out.mp4` | file hasil |
| `--stage` | `render` | berhenti setelah `project`, `build`, `preview`, atau `render` |
| `--no-preview` | — | lewati contact sheet |
| `--workers` | `1` | proses render paralel (naikkan bila CPU banyak inti) |
| `--budget` | `0` | batas detik per panggilan; habis → **exit code 3**, jalankan lagi untuk lanjut |
| `--artist --title --album --year --blurb` | dari header lirik | isi footer |

## Resep

**Reels/TikTok 9:16**
```powershell
lyricimage run --audio lagu.mp3 --lyrics lyrics.txt --photos foto --size 1080x1920 --out reels.mp4
```

**Hanya cek storyboard & tampilan (cepat)**
```powershell
lyricimage run --audio lagu.mp3 --lyrics lyrics.txt --photos foto --stage preview
# lihat work\preview.png dan work\project.json
```

**Ubah lalu render ulang tanpa mengulang analisis**
```powershell
# edit work\project.json (mis. theme.hero = "#00C2FF", atau waktu kata)
lyricimage build --work work
lyricimage render --work work --out hasil.mp4 --audio lagu.mp3
```

**Meniru gaya dari video referensi**
```powershell
lyricimage run … --style-ref referensi.mp4      # palet warna diambil dari frame video
```
Referensi gaya hanya mengambil **warna** (hero, highlight, kertas, papan). Tata letak tetap dari 5 template.

**Render panjang di lingkungan ber-timeout**
```powershell
lyricimage render --work work --out hasil.mp4 --audio lagu.mp3 --budget 240   # ulangi bila exit code 3
```

**Memakai bagian lagu saja** — `lyricimage render … --audio-start 30` memotong audio mulai detik ke-30; sesuaikan timestamp lirik.

## Langkah terpisah

| Perintah | Masukan → Keluaran |
|---|---|
| `lyricimage audio lagu.mp3 -o work\audio.json` | durasi, bpm, beat, onset, segmen aktif |
| `lyricimage ingest --photos DIR [--style-ref DIR] [--audio A] --out work` | `work\assets.json` + `work\img\*` (varian `card/bw/halftone/blur/red`) · opsi `--max-photos 30` `--video-frames 8` `--no-placeholder` |
| `lyricimage project lyrics.txt --work work --w 768 --h 576 --fps 24` | `work\project.json` · opsi `--duration` `--templates` `--artist …` |
| `lyricimage build --work work [--fonts DIR]` | `work\site\index.html` |
| `lyricimage preview --work work [--step 1.5 \| --at 2.5,7,15] [--cols 5] [--thumb 360]` | `work\preview.png` (cepat, tanpa render penuh) |
| `lyricimage render --work work --out hasil.mp4 [--audio A] [--audio-start S] [--chunk 96] [--workers N] [--budget S] [--crf 18] [--quality 94] [--fresh]` | MP4 |

## Kecepatan & kualitas

Sekitar 15 frame/detik pada 768×576 di satu inti CPU; 1080×1920 jauh lebih lambat. Tips: pratinjau dulu (`--stage preview`), naikkan `--workers`,
turunkan `--crf` (mis. 16) untuk kualitas lebih tinggi atau naikkan (mis. 24) untuk file lebih kecil. `--fresh` membuang chunk lama.

## Keluaran & kode keluar

`0` sukses · `1` galat · `2` dependensi belum siap (`doctor`) · `3` render belum selesai (batas `--budget`) — ulangi perintah yang sama.
