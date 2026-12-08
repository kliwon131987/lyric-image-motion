"""Render beberapa frame saja (cepat) -> contact sheet / PNG. Cek visual sebelum render penuh.
  preview.py --work work                  # 1 frame tiap 1 dtk -> work/preview.png
  preview.py --work work --at 2.5,7,15    # frame tertentu -> work/preview_<t>.png + sheet
"""
import argparse, os, math
from PIL import Image
from playwright.sync_api import sync_playwright
from .common import *

def main():
    ap = argparse.ArgumentParser(prog="lyricimage preview"); ap.add_argument("--work", default="work"); ap.add_argument("--at", default=None)
    ap.add_argument("--step", type=float, default=1.0); ap.add_argument("--cols", type=int, default=5); ap.add_argument("--thumb", type=int, default=360)
    a = ap.parse_args(); proj = read_json(os.path.join(a.work, "project.json")); V = proj["video"]
    ts = [float(x) for x in a.at.split(",")] if a.at else [i * a.step for i in range(int(V["duration"] / a.step) + 1)]
    site = os.path.abspath(os.path.join(a.work, "site", "index.html")); shots = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-device-scale-factor=1", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": V["w"], "height": V["h"]}); msgs = []
        pg.on("console", lambda m: msgs.append(m.text) if m.type in ("error", "warning") else None); pg.on("pageerror", lambda e: msgs.append(str(e)))
        pg.goto(file_uri(site)); pg.evaluate("window.ready")
        for t in ts:
            pg.evaluate(f"seek({t})"); path = os.path.join(a.work, f"preview_{t:g}.png"); pg.screenshot(path=path); shots.append((t, path))
        b.close()
    if msgs: info("pesan browser: " + " | ".join(sorted(set(msgs))[:5]))
    th = a.thumb; tw = th; ims = [Image.open(p).convert("RGB") for _, p in shots]
    h = int(th * V["h"] / V["w"]); cols = min(a.cols, len(ims)); rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * h), (20, 20, 20))
    for i, im in enumerate(ims): sheet.paste(im.resize((tw, h)), ((i % cols) * tw, (i // cols) * h))
    out = os.path.join(a.work, "preview.png"); sheet.save(out)
    if not a.at:
        for _, p in shots: os.remove(p)
    info(f"{len(ims)} frame -> {out}")

if __name__ == "__main__":
    main()
