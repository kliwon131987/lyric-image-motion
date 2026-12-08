"""Menu & wizard interaktif (terminal). Tanpa dependensi tambahan — hanya input()."""
import os, shutil, sys
from .common import *

def _color():
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty(): return False
    if sys.platform.startswith("win"): os.system("")      # aktifkan ANSI di konsol Windows 10+
    return True
_C = _color()
def c(t, code): return f"\033[{code}m{t}\033[0m" if _C else t
def bold(t): return c(t, "1")
def cyan(t): return c(t, "36")
def dim(t): return c(t, "2")
def green(t): return c(t, "32")
def red(t): return c(t, "31")

BANNER = r"""
  _             _      _                              
 | |   _  _ _ _(_)__  (_)_ __  __ _ __ _ ___           
 | |__| || | '_| / _| | | '  \/ _` / _` / -_)          
 |____|\_, |_| |_\__| |_|_|_|_\__,_\__, \___|          
       |__/   lyric video motion-collage |___/  terminal
"""

def ask(prompt, default=None, required=False):
    while True:
        suffix = f" [{default}]" if default not in (None, "") else ""
        v = input(f"{cyan('?')} {prompt}{suffix}: ").strip().strip('"').strip("'")
        if v == "" and default is not None: return default
        if v or not required: return v
        print(red("  wajib diisi"))

def ask_path(prompt, kind="file", required=False):
    while True:
        v = ask(prompt, "" if not required else None, required)
        if not v: return ""
        v = os.path.expanduser(v)
        ok = os.path.isfile(v) if kind == "file" else os.path.exists(v)
        if ok: return v
        print(red(f"  tidak ditemukan: {v}  (tips: seret file/folder ke jendela terminal untuk mengisi path)"))

def paste_lyrics(work):
    print(dim("  Tempel lirik, akhiri dengan baris berisi satu titik (.) lalu Enter. Gunakan *kata* untuk kata hero."))
    lines = []
    while True:
        l = input()
        if l.strip() == ".": break
        lines.append(l)
    os.makedirs(work, exist_ok=True); p = os.path.join(work, "lyrics.txt")
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n"); return p

def wizard():
    from .run_all import main as run_main
    print(bold("\n== Buat lyric video baru ==\n"))
    audio = ask_path("File audio (mp3/wav/m4a)", required=True)
    work = os.path.abspath(ask("Folder kerja", "work"))
    lyr = ask_path("File lirik (.txt/.lrc) — kosongkan untuk menempel lirik sekarang")
    if not lyr: lyr = paste_lyrics(work)
    photos = ask_path("Folder foto/video footage (kosongkan = foto abstrak sintetis)", kind="any")
    ref = ask_path("Folder/gambar REFERENSI GAYA untuk ambil warna (opsional)", kind="any")
    meta = {}
    for k, label in (("artist", "Nama artis"), ("title", "Judul lagu"), ("album", "Album"), ("year", "Tahun")):
        v = ask(f"{label} (kosong = pakai header lirik)", ""); 
        if v: meta[k] = v
    print("  Rasio:  1) 4:3 768x576 (seperti referensi)   2) 16:9 1280x720   3) 9:16 1080x1920   4) ketik sendiri")
    ch = ask("Pilih rasio", "1"); size = {"1": "768x576", "2": "1280x720", "3": "1080x1920"}.get(ch) or ask("Ukuran WxH", "768x576")
    out = ask("Nama file hasil", "hasil.mp4")
    argv = ["--audio", audio, "--lyrics", lyr, "--work", work, "--size", size, "--out", out]
    if photos: argv += ["--photos", photos]
    if ref: argv += ["--style-ref", ref]
    for k, v in meta.items(): argv += ["--" + k, v]
    print(f"\n{bold('Ringkasan')}\n  audio  : {audio}\n  lirik  : {lyr}\n  foto   : {photos or '(sintetis)'}\n  gaya   : {ref or '-'}\n  ukuran : {size}\n  output : {out}")
    if ask("Mulai render? (y/n)", "y").lower() not in ("y", "ya", "yes"): print("dibatalkan."); return 0
    rc = run_main(argv)
    if rc == 0:
        print(green(f"\n✔ Selesai: {os.path.abspath(out)}")); print(dim(f"  Contact sheet pratinjau: {os.path.join(work, 'preview.png')}"))
    return rc

def menu():
    if sys.platform.startswith("win"): os.system("title lyricimage")
    print(cyan(BANNER)); 
    while True:
        print(bold("Menu"))
        print("  1) Buat lyric video baru (wizard)\n  2) Buat video contoh (demo — uji instalasi)\n  3) Cek sistem (doctor)\n  4) Setup: pasang Chromium & cek ffmpeg\n  5) Bantuan perintah\n  0) Keluar")
        ch = ask("Pilih", "1")
        try:
            if ch == "1": wizard()
            elif ch == "2":
                from . import demo; demo.main(["--out", "demo.mp4"]); print(green("\n✔ demo.mp4 dibuat di folder ini"))
            elif ch == "3":
                from . import doctor; doctor.check()
            elif ch == "4":
                from . import doctor; doctor.setup()
            elif ch == "5":
                from .cli import HELP; print(HELP)
            elif ch == "0": return 0
        except SystemExit as e:
            print(red(f"\nberhenti (kode {e.code})"))
        except KeyboardInterrupt:
            print(red("\ndibatalkan")); 
        print()
