"""Titik masuk `lyricimage` (terminal). Tanpa argumen -> menu interaktif."""
import importlib, multiprocessing, sys
from . import __version__

SUBS = {  # perintah -> modul (setiap modul punya main() berbasis sys.argv)
    "audio": "analyze_audio", "ingest": "ingest_assets", "project": "make_project",
    "build": "build", "preview": "preview", "render": "render",
}
HELP = f"""lyricimage {__version__} — pembuat lyric video motion-collage (terminal)

Pemakaian:  lyricimage <perintah> [opsi]        (tanpa perintah = menu interaktif)

Alur cepat
  wizard      Tanya-jawab interaktif: audio, lirik, foto -> video
  run         Satu perintah: audio+lirik+foto -> MP4   (lyricimage run -h)
  demo        Buat video contoh dengan data sintetis (uji instalasi)

Langkah terpisah
  audio       Analisis mp3/wav: durasi, bpm, beat, jeda vokal
  ingest      Proses foto + referensi gaya -> varian gambar & palet
  project     lirik + hasil di atas -> storyboard project.json
  build       Susun halaman render (HTML + font + gambar)
  preview     Contact sheet cepat untuk cek visual
  render      Render MP4 (bisa dilanjutkan bila terputus)

Sistem
  doctor      Periksa dependensi (Python, ffmpeg, Chromium, font)
  setup       Pasang Chromium (Playwright) & cek ffmpeg
  version     Tampilkan versi
"""

def invoke(sub, args):
    """Jalankan satu langkah di dalam proses; kembalikan exit code."""
    mod = importlib.import_module(f"lyricimage.{SUBS[sub]}")
    old = sys.argv; sys.argv = [f"lyricimage {sub}"] + list(args)
    try:
        mod.main(); return 0
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old

def main(argv=None):
    multiprocessing.freeze_support()              # wajib untuk .exe Windows (PyInstaller)
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        from . import wizard; return sys.exit(wizard.menu())
    sub, rest = argv[0], argv[1:]
    if sub in ("-h", "--help", "help"): print(HELP); return
    if sub in ("-V", "--version", "version"): print(__version__); return
    if sub in SUBS:
        sys.argv = [f"lyricimage {sub}"] + rest; importlib.import_module(f"lyricimage.{SUBS[sub]}").main(); return
    if sub == "run":
        from . import run_all; return sys.exit(run_all.main(rest))
    if sub == "wizard":
        from . import wizard; return sys.exit(wizard.wizard())
    if sub == "demo":
        from . import demo; return sys.exit(demo.main(rest))
    if sub == "doctor":
        from . import doctor; return sys.exit(0 if doctor.check() else 2)
    if sub == "setup":
        from . import doctor; return sys.exit(doctor.setup())
    print(f"perintah tidak dikenal: {sub}\n"); print(HELP); sys.exit(1)

if __name__ == "__main__":
    main()
