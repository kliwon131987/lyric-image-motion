# Instalasi di Windows

Berlaku untuk Windows 10/11 64-bit. Pilih **satu** cara.

| Cara | Perlu Python? | Cocok untuk |
|---|---|---|
| 1. `install.ps1` | otomatis (via winget bila belum ada) | kebanyakan pengguna |
| 2. `lyricimage.exe` (Releases) | tidak | yang tidak mau memasang Python |
| 3. `pip install` | ya (3.9+) | pengguna Python / pengembang |

> Catatan jujur: skrip PowerShell dan spesifikasi `.exe` ditulis tanpa akses ke mesin Windows. Keduanya dijalankan otomatis di runner Windows GitHub Actions
> (job *windows-installer* di workflow CI dan workflow *Release Windows*) — cek badge CI di README untuk status terbaru.
> Bila ada langkah yang gagal di PC Anda, buka *Issue* dengan keluaran `lyricimage doctor`.

## Cara 1 — Installer PowerShell

1. Buka **PowerShell** (tidak perlu "Run as administrator").
2. Ambil kode:
   ```powershell
   git clone https://github.com/kliwon131987/lyric-image-motion.git
   cd lyric-image-motion
   ```
   (Tanpa git: *Code → Download ZIP*, ekstrak, buka PowerShell di folder hasil ekstrak.)
3. Jalankan installer:
   ```powershell
   powershell -ExecutionPolicy Bypass -File windows\install.ps1 -FromLocal
   ```
   Skrip akan: mencari Python ≥ 3.9 (memasang Python 3.12 lewat `winget` bila belum ada — setelah itu **tutup & buka ulang PowerShell**, jalankan skrip lagi),
   membuat virtualenv di `%LOCALAPPDATA%\LyricImage\venv`, memasang aplikasi, mengunduh Chromium, dan menambahkan `%LOCALAPPDATA%\LyricImage\bin` ke PATH pengguna.
4. Buka **terminal baru**, lalu uji:
   ```powershell
   lyricimage doctor
   lyricimage demo
   ```
   `demo.mp4` muncul di folder aktif.

Opsi installer: `-Dir D:\Apps\LyricImage` (lokasi lain) · `-NoChromium` (lewati unduhan Chromium; jalankan `lyricimage setup` nanti) ·
tanpa `-FromLocal` memasang langsung dari GitHub (`-Source <url zip>` untuk mengganti sumber).

## Cara 2 — `lyricimage.exe`

1. Buka halaman **Releases** repo ini, unduh `lyricimage-windows-x64.zip`.
2. Ekstrak ke folder mana pun (mis. `C:\Tools\lyricimage`).
3. Di PowerShell pada folder itu:
   ```powershell
   .\lyricimage.exe setup      # sekali: unduh Chromium ke %LOCALAPPDATA%\ms-playwright
   .\lyricimage.exe doctor
   .\lyricimage.exe            # menu interaktif
   ```
4. (Opsional) tambahkan folder itu ke PATH agar bisa memanggil `lyricimage` dari mana saja.

Windows SmartScreen dapat memperingatkan karena `.exe` belum ditandatangani — pilih *More info → Run anyway*, atau bangun sendiri (lihat DEVELOPMENT.md).

## Cara 3 — pip

```powershell
python -m venv venv ; .\venv\Scripts\Activate.ps1
pip install "https://github.com/kliwon131987/lyric-image-motion/archive/refs/heads/main.zip"
lyricimage setup
```

## ffmpeg

Tidak perlu dipasang manual: paket `imageio-ffmpeg` membawa `ffmpeg.exe`. Bila Anda sudah punya ffmpeg di PATH, itu yang dipakai.
Paksa lokasi tertentu: `set LYRICIMAGE_FFMPEG=C:\ffmpeg\bin\ffmpeg.exe`.

## Font & emoji

Font bawaan (Anton, Archivo Black, Playfair Display, Special Elite, Inter) ikut terpasang di dalam aplikasi — tidak perlu memasang apa pun.
Emoji memakai *Segoe UI Emoji* bawaan Windows 10/11 (berwarna).

## Memperbarui

```powershell
powershell -ExecutionPolicy Bypass -File windows\install.ps1 -FromLocal   # setelah git pull
# atau
%LOCALAPPDATA%\LyricImage\venv\Scripts\pip install --upgrade "https://github.com/kliwon131987/lyric-image-motion/archive/refs/heads/main.zip"
```

## Menghapus

```powershell
powershell -ExecutionPolicy Bypass -File windows\uninstall.ps1             # tambahkan -RemoveChromium untuk menghapus Chromium juga
```

## Tips terminal Windows

- **Windows Terminal** menampilkan warna dan karakter menu paling baik. Konsol lama tetap berfungsi (warna dimatikan otomatis bila tidak didukung; set `NO_COLOR=1` untuk mematikan manual).
- Path berspasi: apit dengan tanda kutip `"C:\Folder Saya\lagu.mp3"`. Di wizard, Anda bisa **menyeret file/folder** ke jendela terminal untuk mengisi path.
- Folder kerja (`work\`) memuat file perantara; aman dihapus setelah selesai.
