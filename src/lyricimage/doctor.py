"""`lyricimage doctor` / `lyricimage setup`."""
import os, platform, shutil, subprocess, sys
from .common import *

def _emoji_font_ok():
    if sys.platform.startswith("win"):
        return os.path.exists(os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "seguiemj.ttf")), "Segoe UI Emoji"
    if sys.platform == "darwin": return True, "Apple Color Emoji"
    fc = shutil.which("fc-list")
    if not fc: return True, "(tak bisa dicek)"
    return "emoji" in subprocess.run([fc], capture_output=True, text=True).stdout.lower(), "Noto Color Emoji"

def check(verbose=True):
    ok = True
    def row(name, good, hint="", warn=False):
        nonlocal ok
        mark = "OK " if good else ("!! " if warn else "XX ")
        print(f"{mark} {name}" + ("" if good else f"\n     -> {hint}")); ok = ok and (good or warn)
    from . import __version__
    print(f"lyricimage {__version__} · Python {platform.python_version()} · {platform.system()} {platform.machine()}\n")
    row("Python >= 3.9", sys.version_info >= (3, 9), "pasang Python 3.9+ (Windows: winget install Python.Python.3.12)")
    for mod, pipname in (("numpy", "numpy"), ("PIL", "pillow"), ("playwright", "playwright")):
        try: __import__(mod); row(mod, True)
        except Exception: row(mod, False, f"pip install {pipname}")
    fb = ffmpeg_bin(); row(f"ffmpeg ({fb})" if fb else "ffmpeg", bool(fb), "jalankan `lyricimage setup` atau: winget install Gyan.FFmpeg")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p: b = p.chromium.launch(); b.close()
        row("Chromium (Playwright)", True)
    except Exception as e:
        row("Chromium (Playwright)", False, "jalankan `lyricimage setup`   [" + str(e).splitlines()[0][:90] + "]")
    good, name = _emoji_font_ok(); row(f"font emoji: {name}", good, "emoji akan tampil sebagai kotak — pasang font emoji berwarna", warn=True)
    fd = PKG_DIR / "fonts"; n = len(list(fd.glob("*.ttf"))) if fd.exists() else 0
    row(f"font bawaan: {n}/6 file", n >= 6, "folder fonts/ paket tidak lengkap; font cadangan sistem akan dipakai", warn=True)
    print("\nSIAP — coba: lyricimage demo" if ok else "\nBELUM SIAP — perbaiki baris XX di atas")
    return ok

def install_chromium():
    from playwright._impl._driver import compute_driver_executable, get_driver_env
    d = compute_driver_executable(); cmd = list(d) if isinstance(d, (tuple, list)) else [str(d)]
    return subprocess.run(cmd + ["install", "chromium"], env=get_driver_env()).returncode

def setup():
    info("memasang Chromium untuk Playwright (sekali saja, ±150 MB)…")
    try: rc = install_chromium()
    except Exception as e: rc = 1; print("gagal:", e)
    if rc != 0: print("Chromium gagal terpasang. Coba manual: python -m playwright install chromium"); return 1
    if not ffmpeg_bin():
        print("ffmpeg belum ada. Opsi: `pip install imageio-ffmpeg`  atau  `winget install Gyan.FFmpeg`")
    print(); return 0 if check() else 2
