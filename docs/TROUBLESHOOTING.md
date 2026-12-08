# Pemecahan masalah

Mulai selalu dengan: `lyricimage doctor` — baris `XX` berisi perintah perbaikannya.

| Gejala | Penyebab | Solusi |
|---|---|---|
| `lyricimage` tidak dikenali (Windows) | PATH belum diperbarui | buka terminal **baru**; atau panggil `%LOCALAPPDATA%\LyricImage\bin\lyricimage.cmd` |
| `running scripts is disabled` | kebijakan eksekusi PowerShell | jalankan lewat `powershell -ExecutionPolicy Bypass -File …` |
| Chromium XX di `doctor` | belum diunduh | `lyricimage setup` (butuh internet; proxy: set `HTTPS_PROXY`) |
| `ffmpeg tidak ditemukan` | tak ada di PATH & `imageio-ffmpeg` gagal | `pip install imageio-ffmpeg` atau `winget install Gyan.FFmpeg` atau set `LYRICIMAGE_FFMPEG` |
| Emoji jadi kotak | font emoji tak ada | Windows/macOS: bawaan. Linux: `sudo apt install fonts-noto-color-emoji` |
| Teks tidak sinkron dengan vokal | timing hasil estimasi | beri LRC; atau edit waktu di `work\project.json` → `build` → `render` |
| Render berhenti, exit code 3 | batas `--budget` | jalankan perintah yang sama lagi (otomatis lanjut) |
| Render lambat | resolusi tinggi / 1 inti | pratinjau dulu, turunkan `--size`, naikkan `--workers` |
| `PermissionError` pada `work\chunks` | antivirus/Explorer mengunci file | tutup Explorer di folder itu; jalankan dengan `--fresh`; kecualikan folder kerja dari pemindaian |
| Foto tidak tampil / salah crop | file rusak, atau foto sintetis dipakai | lihat pesan `lewati …` saat `ingest`; pastikan `--photos` menunjuk folder yang benar |
| Path berspasi gagal | tanda kutip | apit path dengan `"…"` |
| Warna tidak sesuai referensi | `--style-ref` hanya mengambil palet | edit `theme` di `work\project.json`, jalankan `lyricimage build` lalu `render` |
| SmartScreen memblokir `.exe` | `.exe` tidak bertanda tangan | *More info → Run anyway*, atau bangun sendiri / pakai Cara 1 |
| Jalan di sandbox/agent tanpa internet | Chromium/pip tak bisa diunduh | siapkan di mesin lain; atau jalankan di komputer Anda |

Melaporkan bug: sertakan keluaran `lyricimage doctor`, perintah yang dipakai, dan 20 baris terakhir pesan galat di <https://github.com/kliwon131987/lyric-image-motion/issues>.
