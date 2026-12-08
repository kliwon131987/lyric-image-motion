# Pengembangan

```bash
git clone https://github.com/kliwon131987/lyric-image-motion.git && cd lyric-image-motion
python -m venv .venv && . .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m playwright install chromium
pytest -q                                              # tes cepat (tanpa browser)
lyricimage demo --out demo.mp4 --seconds 6             # tes menyeluruh
```

Tanpa instalasi (Windows): `lyricimage.bat <perintah>` dari root repo.

## Struktur

```
src/lyricimage/     paket Python (+ web/ engine.js, fonts/)
windows/            install.ps1 · uninstall.ps1 · install-skill.ps1 · lyricimage.spec · build_exe.ps1 · entry.py
skill/lyricimage/   skill agent (SKILL.md, adapters, references)
docs/               dokumentasi
tests/              pytest
.github/workflows/  ci.yml · release-windows.yml
```

## Mengubah tampilan template
Semua visual ada di `src/lyricimage/web/engine.js` (`sceneA` … `sceneE`). Aturan: tidak memakai timer/animasi CSS; semua dihitung dari `t`.
Iterasi cepat: `lyricimage preview --work work --at 3,7,12` setelah `lyricimage build --work work`.

## Menambah template
1. Tulis `sceneX(S)` di `engine.js` dan daftarkan di objek `BUILD`.
2. Tambahkan jumlah foto di `TEMPLATE_PHOTOS` dan skor foto di `score()` (`make_project.py`).
3. Perbarui `docs/TEMPLATES.md`.

## Membangun `.exe`
```powershell
powershell -ExecutionPolicy Bypass -File windows\build_exe.ps1     # → dist\lyricimage-windows-x64.zip
```
Rilis otomatis: beri tag `vX.Y.Z` dan push → workflow *Release Windows* membangun & melampirkan zip ke GitHub Release.
```bash
git tag v1.0.0 && git push origin v1.0.0
```

## Gaya kode
Python 3.9+, stdlib + numpy + Pillow + playwright. Pesan pengguna berbahasa Indonesia. Hindari ketergantungan baru kecuali perlu.
