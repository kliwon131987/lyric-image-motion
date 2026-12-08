"""Render work/site -> MP4 (H.264 + audio). Anti-timeout: dipotong per chunk, bisa dilanjutkan.

  render.py --work work --out out.mp4 [--audio lagu.mp3] [--budget 240] [--workers 1] [--crf 18]

Bila --budget (detik) habis sebelum selesai, skrip keluar dengan kode 3 -> jalankan PERINTAH YANG SAMA lagi,
chunk yang sudah jadi dilewati (resume). Aman untuk agent dengan batas waktu per perintah (mis. 300 dtk).
"""
import argparse, os, subprocess, sys, time, glob, shutil
from multiprocessing import Pool
from .common import *

def render_chunk(args):
    site, W, H, fps, f0, f1, outp, crf, quality = args
    from playwright.sync_api import sync_playwright
    tmp = outp + ".part"
    ff = subprocess.Popen([ffmpeg_bin(), "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf), "-preset", "medium", "-r", str(fps), "-f", "mp4", tmp],
                          stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-device-scale-factor=1", "--disable-lcd-text", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": H}); pg.goto(file_uri(site)); pg.evaluate("window.ready")
        for i in range(f0, f1):
            pg.evaluate(f"seek({i / fps})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=quality))
        b.close()
    ff.stdin.close(); ff.wait()
    if ff.returncode != 0: raise RuntimeError("ffmpeg gagal pada chunk")
    os.replace(tmp, outp); return outp

def main():
    ap = argparse.ArgumentParser(prog="lyricimage render")
    ap.add_argument("--work", default="work"); ap.add_argument("--out", default="out.mp4"); ap.add_argument("--audio", default=None)
    ap.add_argument("--audio-start", type=float, default=0.0); ap.add_argument("--chunk", type=int, default=96, help="frame per chunk")
    ap.add_argument("--workers", type=int, default=1); ap.add_argument("--budget", type=float, default=0, help="detik; 0 = tanpa batas")
    ap.add_argument("--crf", type=int, default=18); ap.add_argument("--quality", type=int, default=94); ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    proj = read_json(os.path.join(a.work, "project.json")); V = proj["video"]; W, H, fps = V["w"], V["h"], V["fps"]
    site = os.path.abspath(os.path.join(a.work, "site", "index.html"))
    if not os.path.exists(site): die("situs belum dibuild: jalankan build.py dulu")
    total = int(round(V["duration"] * fps)); cdir = os.path.join(a.work, "chunks")
    if a.fresh: shutil.rmtree(cdir, ignore_errors=True)
    os.makedirs(cdir, exist_ok=True)
    jobs = []
    for k, f0 in enumerate(range(0, total, a.chunk)):
        outp = os.path.join(cdir, f"c{k:04d}.mp4")
        if not os.path.exists(outp): jobs.append((site, W, H, fps, f0, min(total, f0 + a.chunk), outp, a.crf, a.quality))
    t0 = time.time(); done = 0
    info(f"{total} frame @ {fps}fps ({W}x{H}); {len(jobs)} chunk tersisa")
    pending = list(jobs)
    while pending:
        if a.budget and time.time() - t0 > a.budget - 20:           # sisakan waktu aman
            info(f"budget waktu habis; sisa {len(pending)} chunk -> jalankan perintah yang sama lagi"); sys.exit(3)
        batch, pending = pending[:max(1, a.workers)], pending[max(1, a.workers):]
        if a.workers > 1:
            with Pool(len(batch)) as pool: pool.map(render_chunk, batch)
        else: render_chunk(batch[0])
        done += len(batch); info(f"chunk selesai {done}/{len(jobs)}  ({time.time() - t0:.0f}s)")
    chunks = sorted(glob.glob(os.path.join(cdir, "c*.mp4")))
    lst = os.path.join(cdir, "list.txt"); open(lst, "w", encoding="utf-8").write("".join("file '" + os.path.abspath(c).replace("\\", "/").replace("'", "'\\''") + "'\n" for c in chunks))
    audio = a.audio or (proj.get("audio") or {}).get("file")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    cmd = [ffmpeg_bin(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
    if audio and os.path.exists(audio):
        if a.audio_start: cmd += ["-ss", str(a.audio_start)]
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(V["duration"]), "-af", f"afade=t=out:st={max(0, V['duration'] - 0.6):.3f}:d=0.600"]
    else:
        info("tidak ada audio -> video tanpa suara"); cmd += ["-c", "copy"]
    cmd += ["-movflags", "+faststart", a.out]; run(cmd)
    info(f"SELESAI -> {a.out}")

if __name__ == "__main__":
    main()
