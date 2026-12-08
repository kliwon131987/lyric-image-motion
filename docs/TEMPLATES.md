# Spesifikasi template lyricimage (DNA dari video referensi)

Referensi dianalisis: 21 dtk, 768×576, 24 fps, 5 scene. Ukuran px untuk 768×576; runtime menskalakan dengan `U = min(W/768, H/576)`.
Implementasi: `src/lyricimage/web/engine.js` (fungsi `sceneA`…`sceneE`). Edit di sana bila ingin mengubah gaya.

## DNA bersama
| Aspek | Aturan |
|---|---|
| Ritme | kata muncul per kata (`reveal`: naik 16px + blur 5px → tajam, 0.28 dtk, easeOutBack) |
| Hero | 1 kata raksasa berwarna per scene |
| Lapisan | latar foto → panel foto/polaroid → teks → stiker emoji → overlay (bokeh, api, jeruji) |
| Foto | tidak pernah polos: miring, border putih, grayscale/halftone, blur, atau tint |
| Emoji | stiker pop dengan spring (`outElastic`) + melayang ±3px |
| Kamera | selalu bergerak: tilt 3D, drift paralaks, zoom lambat |
| Beat | `pulse(t)` dari beat mp3 → skala hero/sun/circle naik ±3% di tiap beat |
| Transisi | blur 14px + fade 0.5 dtk, scene bertumpang 0.25 dtk |
| Overlay | footer 3 bagian (artis · judul·album · ©tahun), titik REC berdenyut, grain film, fade-out 0.5 dtk di akhir |

## Palet tema (`project.json → theme`)
| Kunci | Default | Dipakai |
|---|---|---|
| `hero` | `#E0301E` | kata hero, chip hero |
| `highlight` | `#FF8FB1` | chip pink scene C |
| `cream` | `#F1E4CF` | teks utama A/C/E |
| `paper` | `#D9C3A2` | latar scene D |
| `board` | `#1F6B4A` | papan scene A |
| `label` | `#F5EFE3` | kertas label sobek |
| `dark` / `ink` | `#120807` / `#1a0f0b` | latar B / outline teks |

`--style-ref` menimpa `hero`, `highlight`, `paper`, `board` bila palet referensi meyakinkan.

## Peran font (`build.py`)
Urutan prioritas: **font user** (`--fonts`) → **font bawaan** (`src/lyricimage/fonts`) → font terpasang → cadangan sistem.
Bawaan: `hero` Anton · `chip` Archivo Black · `label` Special Elite · `serif` Playfair Display · `script` Playfair Display Italic · `sans` Inter.
Font user: beri nama file `hero.ttf`, `label.otf`, `serif.woff2`, dst di folder `--fonts`.

## A — Chalkboard 3D (referensi 0–4 dtk)
Papan hijau + grid 48px, doodle kapur. Tilt `rotateX 30°, rotateY −12°, scale 1.18 → datar` dalam 2.4 dtk.
Teks 44px krem 800; hero 1.5× merah miring −3° + garis bawah menggambar (SVG dashoffset). Paragraf `blurb` 9.5px justify.
Film strip hitam di dasar (lubang sprocket 10×8px, foto bw, bergeser −14px/dtk). Polaroid kanan atas masuk dari luar.
Matahari/bunga bintang 24 titik menyapu dari kiri lalu berputar.

## B — Scrapbook Triptych (4–8.5 dtk)
Latar `#120807` + radial merah + vignette; 36 bokeh oranye naik pelan. 3 kartu potret border putih 6px (rotasi −3.5/1.5/3.2°), drift paralaks,
masuk stagger 0.14 dtk. Label kertas sobek (`clip-path` bergerigi, font mesin tik 24px) menampung 1–3 kata, posisi bergilir, tumbuh saat kata muncul.
Hero 104px merah menembus kartu, glitch ±3px di 0.6 dtk pertama.

## C — Desktop macOS (8.5–12 dtk)
Latar foto blur + zoom lambat. 3 jendela `#f4f2f5` radius 10px (titlebar + 3 titik, sidebar: Perpustakaan, Kenangan, Orang, Tempat, Favorit, Terbaru, Album, Proyekku;
judul jendela dapat diganti lewat `windowTitles`/`sidebar` di project.json). Chip pink per kata (28px, hitam), hero = chip merah 40px.
Accent cursive menulis lewat `clip-path` 0.6 dtk. Dock kaca 9 ikon emoji naik dari bawah. Kursor panah bergerak 1.1 dtk.

## D — Halftone Circle (12–16 dtk)
Latar beige + vignette kertas. Lingkaran foto Ø58% sisi pendek dengan **halftone titik 45°** (dibuat `ingest_assets.py`), cincin 36 daun berputar 6°/dtk, cincin titik berlawanan arah.
Teks merah Anton 56px uppercase, hero 1.3× di atas **lakban hitam** miring; kata terakhir/accent jadi label kertas "sekarang". 12 emoji di atas & bawah,
2 polaroid sudut, api 🔥 naik dari bawah-kiri.

## E — Cinematic Dark (16–21 dtk)
Latar foto **tint merah** (varian `red`) zoom 1.02→1.14, vignette gelap. 9 jeruji vertikal gelap di depan. Teks kecil serif krem kiri atas (glow merah);
hero serif ≤124px di bawah: reveal `blur 24px + scale .85 → tajam` 1.2 dtk. Rantai ⛓️ berkedip, garis cyan berkedip, polaroid jatuh dari atas.

## Varian foto yang dibuat `ingest_assets.py` (per foto `pNN_*`)
`card` warna ≤1200px · `bw` hitam-putih kontras · `halftone` titik 900² · `blur` gelap buram 1280px · `red` tint merah sinematik.
