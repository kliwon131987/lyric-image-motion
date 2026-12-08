# Format lirik

File teks UTF-8. Semua penanda opsional.

## Header metadata
```text
# artist: Nama Artis
# title: Judul Lagu
# album: Nama Album
# year: 2026
# blurb: Sinopsis pendek untuk paragraf kecil di scene papan tulis (template A)
```
Dapat ditimpa opsi CLI `--artist --title --album --year --blurb`. Baris lain berawalan `#` dianggap komentar.

## Baris lirik & waktu
- **Dengan timestamp LRC:** `[mm:ss.xx] teks` — dipakai apa adanya.
- **Tanpa timestamp:** waktu diestimasi dari audio (jeda vokal + onset), dibobot jumlah suku kata. Boleh **campuran**: baris ber-timestamp menjadi jangkar, yang lain diinterpolasi.
- Estimasi itu heuristik. Untuk hasil presisi, beri LRC (bisa dibuat dari editor lirik/aplikasi karaoke).
- Kata dalam satu baris disebar sesuai panjang huruf; muncul sedikit (≈0,08 dtk) **mendahului** vokal.

## Penanda kata
| Tulisan | Peran | Tampilan |
|---|---|---|
| `*kata*` | hero | raksasa, berwarna kontras (maks. 1 per scene) |
| `_kata_` | accent | tulisan cursive/serif kecil |
| `KATA` (kapital ≥4 huruf) | hero otomatis | |
| 🔥 (emoji langsung) | emoji | ukuran besar, bagian alur teks |
| kata lain | body | gaya mengikuti template |

Bila scene bertemplate B/D/E tidak punya hero, aplikasi memilih kata panjang dari paruh akhir scene.

## Scene
- **Baris kosong** = batas bait → scene baru.
- Scene juga dipecah bila >10 kata atau >5,5 detik. Scene yang terlalu pendek digabung.
- `@scene X` (A–E) sebelum sekelompok baris memaksa template scene itu.

## Stiker emoji otomatis
Kata kunci (Indonesia + Inggris) → stiker, maks. 6 per scene, muncul ±0,15 dtk setelah kata:
api/bakar/fire/panas 🔥 · mata/lihat 👀 · mati/mampus/maut 💀 · lari/berlari 🏃 · hati/cinta/sayang ❤️ · patah/pecah 💔 · luka 🩹 ·
rantai/terjebak/penjara ⛓️ · doa/tuhan 🙏 · uang/duit 💵 · polisi/aparat 🚓 · diam/bungkam/mulut 🤐 · hujan 🌧️ · malam/bulan 🌙 · bintang ⭐ ·
bunga/layu 🥀 · teriak/suara 📢 · darurat/bahaya 🚨 · senyum 🙂 · tangis 😢 · mimpi 💭 · waktu ⏳ · pulang/rumah 🏠 · musik/lagu 🎵 · tangan/kepal ✊.
Tambah kata kunci: edit `STICKERS` di `src/lyricimage/make_project.py`.

## Contoh
Lihat [`examples/lyrics.example.txt`](../examples/lyrics.example.txt).
