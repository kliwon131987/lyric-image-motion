"""Baca asset user -> work/assets.json + varian gambar siap pakai.

  --photos   folder/file gambar (atau video: frame diambil otomatis) yang jadi ISI video
  --style-ref gambar/video REFERENSI GAYA: hanya diambil palet warnanya (opsional)
  --audio    file mp3/wav/... (hanya dicatat; analisis oleh analyze_audio.py)

Varian per foto (dipakai template):  card (warna) | bw (hitam-putih kontras) | halftone (titik)
                                      blur (latar gelap buram) | red (tint merah sinematik)
"""
import argparse, colorsys, math, os, shutil, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from .common import *

def open_img(p):
    im = Image.open(p); im = ImageOps.exif_transpose(im)
    if getattr(im, "is_animated", False): im.seek(0)
    return im.convert("RGB")

def video_frames(path, n, tmp):
    dur = probe_duration(path)
    fps = max(0.05, min(2.0, n / max(dur, 1)))
    base = os.path.join(tmp, slug(os.path.basename(path)))
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", f"fps={fps}", "-frames:v", str(n), base + "_%03d.jpg"])
    return sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith(slug(os.path.basename(path))))

def fit_long(im, longest):
    w, h = im.size; s = longest / max(w, h)
    return im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS) if s < 1 else im.copy()

def halftone(im, size=900, cell=7):
    g = ImageOps.autocontrast(ImageOps.fit(im.convert("L"), (size, size), Image.LANCZOS), cutoff=2)
    arr = np.asarray(g, dtype=np.float32) / 255
    big = Image.new("L", (size, size), 255); d = ImageDraw.Draw(big)
    c = s = math.sqrt(0.5); n = int(size * 1.5 / cell)
    for i in range(-n, n):
        for j in range(-n, n):
            x = (i * c - j * s) * cell + size / 2; y = (i * s + j * c) * cell + size / 2
            if 0 <= x < size and 0 <= y < size:
                v = 1 - arr[int(y), int(x)]; r = cell * 0.74 * math.sqrt(v)
                if r > 0.5: d.ellipse((x - r, y - r, x + r, y + r), fill=0)
    return big.convert("RGB")

def stats(im):
    a = np.asarray(fit_long(im, 160), dtype=np.float32) / 255
    lum = float((0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).mean())
    con = float((0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).std())
    r, g, b = a[..., 0].mean(), a[..., 1].mean(), a[..., 2].mean()
    return dict(lum=round(lum, 3), contrast=round(con, 3), warm=round(float(r - b), 3), redness=round(float(r - (g + b) / 2), 3))

def palette(im, k=8):
    q = fit_long(im, 200).quantize(colors=k, method=Image.MEDIANCUT)
    pal = q.getpalette()[: k * 3]; counts = sorted(q.getcolors(), reverse=True)
    out = []
    for cnt, idx in counts:
        r, g, b = pal[idx * 3: idx * 3 + 3]
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        out.append(dict(hex="#%02x%02x%02x" % (r, g, b), share=cnt, h=h * 360, l=l, s=s))
    return out

def hue_dist(a, b): d = abs(a - b) % 360; return min(d, 360 - d)

def theme_from_palette(pal):
    """Turunkan warna tema dari palet referensi. Kosong bila tidak meyakinkan."""
    t = {}
    cands = [c for c in pal if 0.25 < c["l"] < 0.7 and c["s"] > 0.45]
    if cands:
        hero = max(cands, key=lambda c: c["s"] * (1 - abs(c["l"] - 0.5)))
        t["hero"] = hero["hex"]
        others = [c for c in pal if c["s"] > 0.35 and c["l"] > 0.4 and hue_dist(c["h"], hero["h"]) > 40]
        if others: t["highlight"] = max(others, key=lambda c: c["s"])["hex"]
        dk = [c for c in pal if c["l"] < 0.4 and c["s"] > 0.3 and hue_dist(c["h"], hero["h"]) > 40]
        if dk: t["board"] = max(dk, key=lambda c: c["s"])["hex"]
    lt = [c for c in pal if c["l"] > 0.7 and 0.12 < c["s"] < 0.6]
    if lt: t["paper"] = max(lt, key=lambda c: c["share"])["hex"]
    dkc = min(pal, key=lambda c: c["l"]); t["dark"] = dkc["hex"]
    return t

def synth_placeholders(n, outdir):
    """Foto sintetis abstrak bila user tidak memberi foto (supaya pipeline tetap jalan)."""
    rs = np.random.RandomState(7); paths = []
    for i in range(n):
        W, H = (900, 1200) if i % 2 == 0 else (1280, 800)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        hue = (0.02 + 0.09 * i) % 1
        base = np.zeros((H, W, 3), np.float32)
        for c in range(3):
            base[..., c] = 0.25 + 0.35 * np.sin((x / W) * (2 + c) + i) * np.cos((y / H) * 3 + c)
        im = Image.fromarray((np.clip(base + rs.rand(H, W, 1) * 0.08, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for _ in range(26):
            cx, cy, r = rs.randint(0, W), rs.randint(H // 3, H), rs.randint(10, 60)
            d.ellipse((cx - r * .6, cy - r * 1.8, cx + r * .6, cy), fill=(15 + i * 3, 12, 14))
            d.ellipse((cx - r * .5, cy - r * 2.5, cx + r * .5, cy - r * 1.7), fill=(20, 14, 16))
        im = im.filter(ImageFilter.GaussianBlur(1.2)); p = os.path.join(outdir, f"placeholder_{i + 1:02d}.jpg")
        im.save(p, quality=90); paths.append(p)
    return paths

def make_variants(src, pid, outdir):
    im = open_img(src); w, h = im.size
    card = fit_long(im, 1200); card.save(os.path.join(outdir, f"{pid}_card.jpg"), quality=90)
    bw = ImageOps.autocontrast(ImageOps.grayscale(card), cutoff=1).point(lambda v: min(255, int(v * 1.05))).convert("RGB")
    bw.save(os.path.join(outdir, f"{pid}_bw.jpg"), quality=88)
    halftone(im).save(os.path.join(outdir, f"{pid}_halftone.jpg"), quality=90)
    bl = fit_long(im, 640).filter(ImageFilter.GaussianBlur(14)); bl = Image.eval(bl, lambda v: int(v * 0.55))
    bl.resize(fit_long(im, 1280).size, Image.BILINEAR).save(os.path.join(outdir, f"{pid}_blur.jpg"), quality=85)
    s = fit_long(im, 1280); a = np.asarray(ImageOps.grayscale(s), dtype=np.float32) / 255
    a = np.clip((a - 0.1) * 1.3, 0, 1)
    red = np.stack([a * 1.0, a * 0.18, a * 0.08], -1)
    mix = np.clip(red * 0.85 + np.asarray(s, dtype=np.float32) / 255 * np.array([0.35, 0.05, 0.02]), 0, 1)
    Image.fromarray((mix * 255).astype(np.uint8)).save(os.path.join(outdir, f"{pid}_red.jpg"), quality=88)
    st = stats(im)
    orient = "portrait" if h > w * 1.1 else "landscape" if w > h * 1.1 else "square"
    return dict(id=pid, src=os.path.abspath(src), w=w, h=h, orient=orient, **st,
                card=f"{pid}_card.jpg", bw=f"{pid}_bw.jpg", halftone=f"{pid}_halftone.jpg",
                blur=f"{pid}_blur.jpg", red=f"{pid}_red.jpg")

def main():
    ap = argparse.ArgumentParser(prog="lyricimage ingest")
    ap.add_argument("--photos", action="append", default=[], help="folder/file gambar atau video (boleh diulang)")
    ap.add_argument("--style-ref", action="append", default=[], help="gambar/video referensi gaya (palet warna)")
    ap.add_argument("--audio", default=None); ap.add_argument("--out", default="work")
    ap.add_argument("--max-photos", type=int, default=30); ap.add_argument("--video-frames", type=int, default=8)
    ap.add_argument("--no-placeholder", action="store_true")
    a = ap.parse_args()
    out = os.path.join(a.out, "img"); os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="lyricimage_")
    srcs = []
    for p in a.photos:
        srcs += files_in(p, IMG_EXT)
        for v in files_in(p, VIDEO_EXT): srcs += video_frames(v, a.video_frames, tmp)
    srcs = srcs[: a.max_photos]
    placeholder = False
    if not srcs:
        if a.no_placeholder: die("tidak ada foto ditemukan di --photos")
        info("PERINGATAN: tidak ada foto dari user -> memakai foto sintetis abstrak (ganti dengan foto asli untuk hasil terbaik)")
        srcs = synth_placeholders(8, tmp); placeholder = True
    photos = []
    for i, s in enumerate(srcs, 1):
        try: photos.append(make_variants(s, f"p{i:02d}", out))
        except Exception as e: info(f"lewati {os.path.basename(s)}: {e}")
    if not photos: die("semua foto gagal dibaca")
    style = {"palette": [], "theme": {}}
    refs = []
    for p in a.style_ref:
        refs += files_in(p, IMG_EXT)
        for v in files_in(p, VIDEO_EXT): refs += video_frames(v, 12, tmp)
    if refs:
        merged = []
        for r in refs[:24]:
            try: merged += palette(open_img(r), 6)
            except Exception as e: info(f"referensi dilewati {r}: {e}")
        # gabungkan warna mirip
        buckets = {}
        for c in merged:
            key = (round(c["h"] / 20), round(c["l"] * 4), round(c["s"] * 3)); b = buckets.setdefault(key, dict(c, share=0))
            b["share"] += c["share"]
        pal = sorted(buckets.values(), key=lambda c: -c["share"])[:12]
        style = {"palette": [c["hex"] for c in pal], "theme": theme_from_palette(pal)}
        info(f"palet referensi: {style['palette'][:6]} -> tema {style['theme']}")
    write_json(os.path.join(a.out, "assets.json"), dict(
        photos=photos, style=style, audio=os.path.abspath(a.audio) if a.audio else None,
        placeholder=placeholder, imgdir="img"))
    shutil.rmtree(tmp, ignore_errors=True)
    info(f"{len(photos)} foto diproses ({'sintetis' if placeholder else 'dari user'}) -> {a.out}/assets.json")

if __name__ == "__main__":
    main()
