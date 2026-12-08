"""Util bersama lyricimage (lintas platform: Windows, macOS, Linux). Hanya stdlib + numpy + Pillow."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

PKG_DIR = Path(__file__).resolve().parent            # juga benar saat dibekukan PyInstaller (_MEIPASS/lyricimage)
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi"}

def _utf8():                                         # konsol Windows (cp1252) tidak boleh membuat crash
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(encoding="utf-8", errors="replace")
        except Exception: pass
_utf8()

def die(msg, code=1):
    print(f"[lyricimage] ERROR: {msg}", file=sys.stderr); sys.exit(code)

def info(msg):
    print(f"[lyricimage] {msg}", flush=True)

def read_json(p):
    with open(p, encoding="utf-8") as f: return json.load(f)

def write_json(p, obj):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=1)

def file_uri(p):
    """file:///C:/... di Windows, file:///home/... di Linux/macOS."""
    return Path(p).resolve().as_uri()

def ffmpeg_bin():
    """Urutan: env LYRICIMAGE_FFMPEG -> PATH -> paket imageio-ffmpeg (ikut terpasang). None bila tak ada."""
    env = os.environ.get("LYRICIMAGE_FFMPEG")
    if env and os.path.exists(env): return env
    p = shutil.which("ffmpeg")
    if p: return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None

def _need_ffmpeg():
    b = ffmpeg_bin()
    if not b: die("ffmpeg tidak ditemukan. Jalankan `lyricimage setup` atau pasang ffmpeg (Windows: winget install Gyan.FFmpeg).")
    return b

def run(cmd, **kw):
    cmd = list(cmd)
    if cmd[0] == "ffmpeg": cmd[0] = _need_ffmpeg()
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        die(f"perintah gagal ({os.path.basename(str(cmd[0]))}): " + (r.stderr.decode(errors='ignore')[-600:] if r.stderr else ''))
    return r

def probe_duration(path):
    """Durasi media (detik) — memakai ffmpeg saja, tanpa ffprobe (ffprobe tidak ikut paket imageio-ffmpeg)."""
    r = subprocess.run([_need_ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", r.stderr.decode(errors="ignore"))
    if not m: die(f"tidak bisa membaca durasi: {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))

def files_in(path, exts):
    """Daftar file (rekursif) dengan ekstensi tertentu; path boleh file tunggal."""
    if not path: return []
    path = str(path)
    if os.path.isfile(path):
        return [path] if os.path.splitext(path)[1].lower() in exts else []
    out = []
    for root, _, fs in os.walk(path):
        for f in sorted(fs):
            if os.path.splitext(f)[1].lower() in exts and not f.startswith("."):
                out.append(os.path.join(root, f))
    return sorted(out)

def slug(s):
    return re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").lower() or "x"
