"""`lyricimage run`: asset + audio + lirik -> project -> build -> preview -> render (satu perintah)."""
import argparse, os
from .common import *

def main(argv=None):
    from .cli import invoke
    ap = argparse.ArgumentParser(prog="lyricimage run", description="Audio + lirik + foto -> MP4 lyric video.")
    ap.add_argument("--audio", required=True, help="mp3/wav/m4a/flac/ogg"); ap.add_argument("--lyrics", required=True, help="lyrics.txt / LRC")
    ap.add_argument("--photos", action="append", default=[], help="folder/file gambar atau video (boleh diulang)")
    ap.add_argument("--style-ref", action="append", default=[], help="gambar/video referensi gaya (diambil palet warnanya)")
    ap.add_argument("--fonts", default=None, help="folder font: hero.ttf chip.ttf label.ttf serif.ttf script.ttf sans.ttf")
    ap.add_argument("--work", default="work"); ap.add_argument("--out", default="out.mp4")
    ap.add_argument("--size", default="768x576", help="WxH, mis. 768x576 | 1280x720 | 1080x1920"); ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--templates", default=None, help="urutan template mis. A,B,C,D,E")
    ap.add_argument("--budget", type=float, default=0, help="detik per panggilan (0 = tanpa batas). Habis -> exit 3, jalankan lagi untuk lanjut")
    ap.add_argument("--workers", type=int, default=1); ap.add_argument("--no-preview", action="store_true")
    ap.add_argument("--stage", default="render", choices=["project", "build", "preview", "render"], help="berhenti setelah tahap ini")
    for k in ("artist", "title", "album", "year", "blurb"): ap.add_argument("--" + k, default=None)
    a = ap.parse_args(argv); w, h = a.size.lower().split("x"); W = a.work
    def step(sub, args):
        info(f"▶ {sub}"); rc = invoke(sub, args)
        if rc not in (0,): raise SystemExit(rc)
    step("audio", [a.audio, "-o", os.path.join(W, "audio.json")])
    ing = ["--audio", a.audio, "--out", W]
    for p in a.photos: ing += ["--photos", p]
    for p in a.style_ref: ing += ["--style-ref", p]
    step("ingest", ing)
    mp = [a.lyrics, "--work", W, "--w", w, "--h", h, "--fps", str(a.fps)]
    if a.templates: mp += ["--templates", a.templates]
    for k in ("artist", "title", "album", "year", "blurb"):
        if getattr(a, k): mp += ["--" + k, getattr(a, k)]
    step("project", mp)
    if a.stage == "project": return 0
    step("build", ["--work", W] + (["--fonts", a.fonts] if a.fonts else []))
    if a.stage == "build": return 0
    if not a.no_preview: step("preview", ["--work", W, "--step", "1.5"])
    if a.stage == "preview": return 0
    info("▶ render")
    rc = invoke("render", ["--work", W, "--out", a.out, "--audio", a.audio, "--budget", str(a.budget), "--workers", str(a.workers)])
    if rc == 3: print("\nBELUM SELESAI (batas waktu). Jalankan perintah yang sama lagi — otomatis melanjutkan.", flush=True); return 3
    return rc
