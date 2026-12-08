"""project.json + web/ + gambar + font  ->  work/site/index.html  (halaman siap di-render)"""
import argparse, json, os, shutil, subprocess
from .common import *

WEB = str(PKG_DIR / "web"); BUNDLED_DIR = PKG_DIR / "fonts"
BUNDLED = {"hero": ("Anton-Regular.ttf", False), "chip": ("ArchivoBlack-Regular.ttf", False), "label": ("SpecialElite-Regular.ttf", False),
            "serif": ("PlayfairDisplay-Variable.ttf", False), "script": ("PlayfairDisplay-Italic-Variable.ttf", True), "sans": ("Inter-Variable.ttf", False)}
STACKS = {  # peran -> (kandidat font terpasang, cadangan akhir)
    "hero":   (["Anton", "Bebas Neue", "Archivo Black", "Oswald"], "Inter, 'DejaVu Sans', sans-serif;font-weight:800"),
    "chip":   (["Archivo Black", "Anton"], "Inter, 'DejaVu Sans', sans-serif"),
    "label":  (["Special Elite", "Courier Prime", "Courier New", "Liberation Mono", "DejaVu Sans Mono"], "monospace"),
    "serif":  (["Playfair Display", "Bodoni Moda", "Gloock", "Cormorant Garamond", "DejaVu Serif"], "Georgia, serif"),
    "script": (["Playfair Display", "Dancing Script", "Pacifico", "DejaVu Serif"], "Georgia, serif"),
    "sans":   (["Inter", "Nunito", "Poppins", "DejaVu Sans"], "'Helvetica Neue', Arial, sans-serif"),
}

def installed_fonts():
    try:
        if shutil.which("fc-list"): return subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout.lower()
    except Exception: pass
    names = []                                          # Windows/macOS: baca nama file font terpasang
    for d in (os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
              "/Library/Fonts", os.path.expanduser("~/Library/Fonts")):
        if d and os.path.isdir(d): names += [f.lower() for f in os.listdir(d)]
    return " ".join(names)

def main():
    ap = argparse.ArgumentParser(prog="lyricimage build")
    ap.add_argument("--work", default="work"); ap.add_argument("--out", default=None)
    ap.add_argument("--fonts", default=None, help="folder font user: hero.ttf chip.ttf label.ttf serif.ttf script.ttf sans.ttf")
    a = ap.parse_args()
    proj = read_json(os.path.join(a.work, "project.json")); out = a.out or os.path.join(a.work, "site")
    shutil.rmtree(out, ignore_errors=True); os.makedirs(os.path.join(out, "img")); os.makedirs(os.path.join(out, "fonts"))
    for f in os.listdir(os.path.join(a.work, proj["imgdir"])): shutil.copy(os.path.join(a.work, proj["imgdir"], f), os.path.join(out, "img", f))
    proj["imgdir"] = "img"
    for f in ("engine.js", "style.css"): shutil.copy(os.path.join(WEB, f), os.path.join(out, f))
    # --- font
    fonts_dir = a.fonts or os.path.join(a.work, "fonts"); faces, families, user = [], [], {}
    for f in files_in(fonts_dir, {".ttf", ".otf", ".woff", ".woff2"}):
        stem = os.path.splitext(os.path.basename(f))[0].lower(); shutil.copy(f, os.path.join(out, "fonts", os.path.basename(f)))
        fam = "LI-" + slug(stem); families.append(fam)
        faces.append(f"@font-face{{font-family:'{fam}';src:url('fonts/{os.path.basename(f)}');font-weight:100 900;font-style:normal}}")
        for role in STACKS:
            if stem == role or stem.startswith(role + "_") or stem.startswith(role + "-"): user[role] = fam
    for role, (fn, ital) in BUNDLED.items():          # font bawaan (OFL/Apache) — dipakai bila user tak memberi font
        fp = BUNDLED_DIR / fn
        if role in user or not fp.exists(): continue
        shutil.copy(fp, os.path.join(out, "fonts", fn)); fam = "LI-" + role; families.append(fam); user[role] = fam
        faces.append(f"@font-face{{font-family:'{fam}';src:url('fonts/{fn}');font-weight:100 900;font-style:{'italic' if ital else 'normal'}}}")
    inst = installed_fonts(); css = []; report = []
    for role, (cands, tail) in STACKS.items():
        if role in user: stack = f"'{user[role]}'"; src = "font user/bawaan"
        else:
            hit = next((c for c in cands if c.lower() in inst), None)
            stack = f"'{hit}'" if hit else ""; src = hit or "cadangan"
        css.append(f"--f-{role}:{(stack + ',') if stack else ''}{tail.split(';')[0]}")
        report.append(f"{role}={src}")
    info("font: " + ", ".join(report))
    proj["theme"]["fontFamilies"] = families
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>lyricimage</title>
<link rel="stylesheet" href="style.css"><style>{''.join(faces)}:root{{{';'.join(css)}}}</style></head>
<body><div id="stage"></div>
<script>window.PROJECT={json.dumps(proj, ensure_ascii=False)};</script>
<script src="engine.js"></script></body></html>"""
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
    info(f"situs render -> {out}/index.html")

if __name__ == "__main__":
    main()
