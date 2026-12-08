"""`lyricimage demo`: video contoh dari data sintetis (foto abstrak + audio 120 bpm) — uji instalasi."""
import argparse, os, tempfile
from .common import *

LYRICS = """# artist: Lyricimage
# title: Demo
# album: Uji Coba
# year: 2026
# blurb: Video contoh yang dibuat otomatis oleh lyricimage dari data sintetis.

Kita terus berlari sampai *mampus*

Api di dada, semua *TERBAKAR*

Pulang ke rumah lama _tulus_

Terjebak di dalam *melankolia*
"""

def main(argv=None):
    from .cli import invoke
    from .ingest_assets import synth_placeholders
    ap = argparse.ArgumentParser(prog="lyricimage demo")
    ap.add_argument("--out", default="demo.mp4"); ap.add_argument("--seconds", type=float, default=14); ap.add_argument("--size", default="768x576")
    ap.add_argument("--work", default=None); a = ap.parse_args(argv)
    work = a.work or tempfile.mkdtemp(prefix="lyricimage_demo_"); os.makedirs(work, exist_ok=True)
    photos = os.path.join(work, "photos"); os.makedirs(photos, exist_ok=True); synth_placeholders(6, photos)
    audio = os.path.join(work, "demo.mp3"); lyr = os.path.join(work, "lyrics.txt")
    open(lyr, "w", encoding="utf-8").write(LYRICS)
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         f"aevalsrc=0.5*sin(2*PI*110*t)*exp(-8*mod(t\\,0.5))+0.25*sin(2*PI*330*t)*exp(-5*mod(t+0.25\\,0.5)):s=44100:d={a.seconds}", "-c:a", "libmp3lame", audio])
    from .run_all import main as run_main
    return run_main(["--audio", audio, "--lyrics", lyr, "--photos", photos, "--size", a.size, "--work", os.path.join(work, "w"), "--out", a.out, "--no-preview"])
