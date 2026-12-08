# Arsitektur

## Pipeline

```text
audio.mp3 ──► analyze_audio ──► work/audio.json        (durasi, bpm, beats[], onsets[], active[], energy10[])
foto/video ─► ingest_assets ──► work/assets.json + work/img/pNN_{card,bw,halftone,blur,red}.jpg
ref gaya ───► ingest_assets ──► assets.json → style.theme   (palet → warna tema)
lyrics.txt ─► make_project  ──► work/project.json            (timing kata, scene, template, foto per scene)
project.json ► build        ──► work/site/index.html + engine.js + style.css + img/ + fonts/
site ───────► preview       ──► work/preview.png             (beberapa frame saja)
site ───────► render        ──► work/chunks/*.mp4 ──► ffmpeg concat + audio ──► hasil.mp4
```

Semua modul ada di `src/lyricimage/`:

| Modul | Tugas |
|---|---|
| `cli.py` | dispatcher perintah; tanpa argumen → `wizard.menu()` |
| `wizard.py` | menu & tanya-jawab interaktif |
| `run_all.py` | menjalankan seluruh langkah berurutan (in-process) |
| `analyze_audio.py` | decode via ffmpeg → numpy; flux spektral → onset; autokorelasi → bpm & fase beat; ambang RMS → segmen aktif |
| `ingest_assets.py` | foto/video → varian gambar (halftone 45° dibuat dengan numpy+Pillow); palet via median-cut → tema |
| `make_project.py` | parser lirik, penjadwalan waktu, pembagian scene, pemilihan template & foto, stiker |
| `build.py` | menyusun situs statis; menyiapkan font (user > bawaan > terpasang > cadangan) |
| `preview.py` / `render.py` | Playwright memanggil `seek(t)` per frame; render per chunk, resume, concat, mux audio |
| `doctor.py` | pemeriksaan dependensi & pemasangan Chromium |
| `demo.py` | data sintetis untuk uji |
| `web/engine.js` | 5 template + overlay; semua visual = fungsi dari `t` |

## Determinisme

`engine.js` tidak memakai `setTimeout`, animasi CSS, atau `requestAnimationFrame`. `window.seek(t)` mengatur ulang seluruh DOM untuk waktu `t`,
acak memakai PRNG ber-seed. Karena itu setiap frame identik di setiap render dan render dapat dipotong menjadi chunk.
`window.ready` menunggu semua gambar & font termuat sebelum frame pertama.

## Format `project.json`

```jsonc
{
  "meta":  { "artist": "", "title": "", "album": "", "year": "", "blurb": "" },
  "video": { "w": 768, "h": 576, "fps": 24, "duration": 21.2 },
  "audio": { "file": "…/lagu.mp3", "bpm": 120.2, "beats": [0.5, 1.0], "energy10": [0.1] },
  "theme": { "hero": "#E0301E", "highlight": "#FF8FB1", "cream": "#F1E4CF", "paper": "#D9C3A2",
             "board": "#1F6B4A", "label": "#F5EFE3", "dark": "#120807", "ink": "#1a0f0b" },
  "imgdir": "img",
  "photoLib": { "p01": { "card": "p01_card.jpg", "bw": "…", "halftone": "…", "blur": "…", "red": "…", "w": 900, "h": 1200, "orient": "portrait" } },
  "windowTitles": ["Foto — selepas hujan", "arsip_demo", "rekaman_29-08.mp4"],   // opsional (template C)
  "sidebar": ["Perpustakaan", "Kenangan"],                                         // opsional (template C)
  "scenes": [
    { "template": "B", "start": 4.0, "end": 8.5, "photos": ["p01", "p02", "p03"],
      "words": [ { "t": 4.2, "text": "Bahkan", "role": "body" }, { "t": 6.4, "text": "TERPUTUS", "role": "hero" } ],
      "stickers": [ { "t": 5.9, "emoji": "🚨" } ] }
  ]
}
```
`role`: `body` · `hero` · `accent` · `emoji`. Edit file ini lalu jalankan `lyricimage build` + `render` untuk menerapkan perubahan.

## Anti-timeout & resume

`render.py` membagi frame menjadi chunk (default 96 frame) ke `work/chunks/cNNNN.mp4`. Chunk yang sudah ada dilewati pada pemanggilan berikutnya.
Bila `--budget` habis, proses keluar dengan kode 3. Gabungan akhir memakai `ffmpeg concat` (tanpa re-encode) + audio AAC dengan fade-out 0,6 dtk.

## Lintas platform

`file_uri()` (URI `file:///C:/…` di Windows), jalur ffmpeg via `LYRICIMAGE_FFMPEG` → PATH → `imageio-ffmpeg`, durasi media dibaca dari `ffmpeg -i`
(tanpa ffprobe), konsol UTF-8, `multiprocessing.freeze_support()` untuk `.exe`, deteksi font Windows lewat folder `Fonts`.
