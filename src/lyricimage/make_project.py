"""lyrics.txt + work/assets.json + work/audio.json  ->  work/project.json  (storyboard otomatis)

Format lyrics.txt (semua opsional kecuali baris lirik):
  # artist: Nama Artis          <- header metadata (artist, title, album, year, blurb)
  [00:12.40] baris lirik        <- timestamp LRC per baris (boleh sebagian saja)
  Baris tanpa timestamp         <- waktu diestimasi dari audio
  kita *TERPUTUS* _tulus_       <- *x* = kata HERO (raksasa), _x_ = kata ACCENT (cursive/serif kecil)
  (baris kosong)                <- batas bait: scene baru
  @scene D                      <- paksa template scene berikutnya (A/B/C/D/E)
Emoji boleh ditulis langsung di lirik; kata kunci juga otomatis diberi stiker emoji.
"""
import argparse, bisect, math, os, re, sys
from .common import *

HEADER = re.compile(r"^#\s*(artist|title|album|year|blurb)\s*:\s*(.+)$", re.I)
LRC = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)$")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2764\u26D3]\uFE0F?")
STICKERS = {  # kata kunci -> emoji (Indonesia + Inggris)
    "api": "🔥", "bakar": "🔥", "fire": "🔥", "panas": "🔥", "mata": "👀", "lihat": "👀", "eyes": "👀",
    "mati": "💀", "mampus": "💀", "maut": "💀", "dead": "💀", "lari": "🏃", "berlari": "🏃", "run": "🏃",
    "hati": "❤️", "cinta": "❤️", "sayang": "❤️", "love": "❤️", "patah": "💔", "luka": "🩹", "pecah": "💔",
    "rantai": "⛓️", "terjebak": "⛓️", "penjara": "⛓️", "chain": "⛓️", "doa": "🙏", "tuhan": "🙏", "pray": "🙏",
    "uang": "💵", "duit": "💵", "money": "💵", "polisi": "🚓", "aparat": "🚓", "diam": "🤐", "bungkam": "🤐",
    "mulut": "🤐", "hujan": "🌧️", "rain": "🌧️", "malam": "🌙", "night": "🌙", "bulan": "🌙", "bintang": "⭐",
    "bunga": "🥀", "layu": "🥀", "teriak": "📢", "suara": "📢", "voice": "📢", "darurat": "🚨", "bahaya": "🚨",
    "senyum": "🙂", "tangis": "😢", "air": "💧", "mimpi": "💭", "dream": "💭", "waktu": "⏳", "time": "⏳",
    "pulang": "🏠", "rumah": "🏠", "musik": "🎵", "lagu": "🎵", "song": "🎵", "tangan": "✊", "kepal": "✊",
}
ORDER_DEFAULT = ["A", "B", "C", "D", "E"]
TEMPLATE_PHOTOS = {"A": 5, "B": 3, "C": 3, "D": 3, "E": 2}

def syllables(w):
    n = len(re.findall(r"[aeiouyAEIOUY]+", w)); return max(1, n)

def parse_lyrics(path):
    meta, lines, scene_hint, stanza_break = {}, [], None, True
    for raw in open(path, encoding="utf-8").read().splitlines():
        s = raw.strip()
        m = HEADER.match(s)
        if m: meta[m.group(1).lower()] = m.group(2).strip(); continue
        if s.startswith("#"): continue
        if not s: stanza_break = True; continue
        m = re.match(r"^@scene\s+([A-Ea-e])$", s)
        if m: scene_hint = m.group(1).upper(); stanza_break = True; continue
        ts = None; m = LRC.match(s)
        if m: ts = int(m.group(1)) * 60 + float(m.group(2)); s = m.group(3).strip()
        if not s: continue
        lines.append(dict(text=s, ts=ts, brk=stanza_break, hint=scene_hint)); stanza_break = False; scene_hint = None
    return meta, lines

def tokenise(text):
    toks = []
    for raw in text.split():
        hero = raw.startswith("*") and raw.rstrip(",.!?").endswith("*") and len(raw) > 2
        accent = raw.startswith("_") and raw.rstrip(",.!?").endswith("_") and len(raw) > 2
        clean = re.sub(r"^[*_]+|(?<=[^*_])[*_]+(?=[,.!?]*$)", "", raw)
        clean = clean.replace("*", "").replace("_", "")
        role = "hero" if hero else "accent" if accent else ("emoji" if EMOJI.fullmatch(clean) else "body")
        if role == "body" and len(re.sub(r"[^A-Za-z]", "", clean)) >= 4 and clean.upper() == clean and any(c.isalpha() for c in clean):
            role = "hero"
        toks.append(dict(text=clean, role=role))
    return toks

def time_lines(lines, audio, duration):
    n = len(lines)
    v0 = audio.get("vocal_start", 0.0) if audio else 0.0
    v1 = audio.get("vocal_end", duration) if audio else duration
    v0 = min(v0, max(0.0, duration * 0.15)) if v0 > duration * 0.25 else v0
    if v1 - v0 < 2: v0, v1 = 0.0, duration
    anchors = {i: l["ts"] for i, l in enumerate(lines) if l["ts"] is not None}
    anchors.setdefault(0, v0 + 0.2); anchors.setdefault(n, v1)
    w = [sum(syllables(t["text"]) for t in tokenise(l["text"])) + (1.5 if l["brk"] and i > 0 else 0) for i, l in enumerate(lines)]
    w.append(0)
    keys = sorted(anchors); starts = [0.0] * (n + 1)
    for a, b in zip(keys, keys[1:]):
        tot = sum(w[a:b]) or 1; acc = 0
        for i in range(a, b):
            starts[i] = anchors[a] + (anchors[b] - anchors[a]) * acc / tot; acc += w[i]
    starts[n] = anchors[n]
    # snap ke onset terdekat (hanya untuk baris tanpa timestamp)
    ons = audio.get("onsets", []) if audio else []
    if ons:
        for i in range(n):
            if lines[i]["ts"] is None and i > 0:
                j = bisect.bisect_left(ons, starts[i]); c = [ons[k] for k in (j - 1, j) if 0 <= k < len(ons)]
                if c:
                    best = min(c, key=lambda x: abs(x - starts[i]))
                    if abs(best - starts[i]) <= 0.25: starts[i] = best
    for i in range(1, n):                       # pastikan urut naik
        starts[i] = max(starts[i], starts[i - 1] + 0.35)
    return starts

def word_times(toks, t0, t1):
    wts = [len(t["text"]) + 2 for t in toks]; tot = sum(wts); acc = 0; out = []
    for t, wgt in zip(toks, wts):
        out.append(round(max(0.0, t0 + (t1 - t0) * acc / tot - 0.08), 3)); acc += wgt
    return out

def stickers_for(words):
    seen, out = set(), []
    for w in words:
        key = re.sub(r"[^a-z]", "", w["text"].lower())
        for k, em in STICKERS.items():
            if (key == k or (len(k) >= 4 and key.startswith(k))) and em not in seen:
                seen.add(em); out.append(dict(t=round(w["t"] + 0.15, 3), emoji=em)); break
    return out[:6]

def score(ph, tpl):
    o, lum, con, red = ph["orient"], ph["lum"], ph["contrast"], ph["redness"]
    if tpl == "B": return (2 if o == "portrait" else 0) + ph["warm"]
    if tpl == "C": return (2 if o == "landscape" else 0) + (1 - abs(lum - 0.4)) 
    if tpl == "D": return con * 4 + (0.5 if o != "portrait" else 0)
    if tpl == "E": return (1 - lum) * 2 + red * 3 + (1 if o == "landscape" else 0)
    return con * 2

def assign_photos(scenes, photos):
    if not photos: return
    pool = []
    for s in scenes:
        need = TEMPLATE_PHOTOS[s["template"]]; picked = []
        while len(picked) < need:
            if not pool: pool = [p["id"] for p in photos]
            by = {p["id"]: p for p in photos}
            best = max(pool, key=lambda pid: score(by[pid], s["template"]))
            pool.remove(best); picked.append(best)
        s["photos"] = picked

def main():
    ap = argparse.ArgumentParser(prog="lyricimage project")
    ap.add_argument("lyrics"); ap.add_argument("--work", default="work"); ap.add_argument("--out", default=None)
    ap.add_argument("--w", type=int, default=768); ap.add_argument("--h", type=int, default=576)
    ap.add_argument("--fps", type=int, default=24); ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--templates", default=None, help="urutan template mis. A,B,C,D,E")
    for k in ("artist", "title", "album", "year", "blurb"): ap.add_argument("--" + k, default=None)
    a = ap.parse_args()
    meta, lines = parse_lyrics(a.lyrics)
    if not lines: die("tidak ada baris lirik di " + a.lyrics)
    for k in ("artist", "title", "album", "year", "blurb"):
        if getattr(a, k): meta[k] = getattr(a, k)
    assets = read_json(os.path.join(a.work, "assets.json")) if os.path.exists(os.path.join(a.work, "assets.json")) else {"photos": [], "style": {}}
    audio = read_json(os.path.join(a.work, "audio.json")) if os.path.exists(os.path.join(a.work, "audio.json")) else None
    duration = a.duration or (audio["duration"] if audio else max(12.0, len(lines) * 3.2))
    starts = time_lines(lines, audio, duration)
    # kata per baris
    allw = []
    for i, l in enumerate(lines):
        toks = tokenise(l["text"])
        nxt = starts[i + 1] if i + 1 < len(lines) else min(duration, starts[i] + 3.5)
        span = min(max(nxt - starts[i], 0.8), 4.5) * 0.9
        for t, tm in zip(toks, word_times(toks, starts[i], starts[i] + span)):
            allw.append(dict(t=tm, text=t["text"], role=t["role"], line=i))
    # kelompok scene: per bait, <=10 kata & <=5.5 dtk
    groups, cur = [], []
    for i, l in enumerate(lines):
        lw = [w for w in allw if w["line"] == i]
        newbrk = bool(cur) and (l["brk"] or len(cur) + len(lw) > 10 or (lw[0]["t"] - cur[0]["t"]) > 5.5)
        if newbrk: groups.append(cur); cur = []
        cur += lw
    if cur: groups.append(cur)
    hints = {}
    gi = 0
    for i, l in enumerate(lines):
        if l["hint"]:
            for g, gw in enumerate(groups):
                if any(w["line"] == i for w in gw): hints[g] = l["hint"]; break
    # gabung grup yang terlalu pendek (<2.2 dtk) dengan tetangganya
    merged = []
    for g in groups:
        if merged and (g[-1]["t"] - g[0]["t"]) < 1.0 and len(g) < 3 and len(merged[-1]) + len(g) <= 12: merged[-1] += g
        else: merged.append(g)
    groups = merged
    n = len(groups)
    order = [t.strip().upper() for t in a.templates.split(",")] if a.templates else ORDER_DEFAULT
    order = [t for t in order if t in TEMPLATE_PHOTOS] or ORDER_DEFAULT
    scenes, prev = [], None
    for g, gw in enumerate(groups):
        start = max(0.0, gw[0]["t"] - 0.12)
        tpl = hints.get(g)
        if not tpl:
            main = [t for t in order if t != "E"] or order
            if g == n - 1 and n > 1 and "E" in order: tpl = "E"          # E dicadangkan untuk klimaks
            else:
                tpl = main[g % len(main)]
                if tpl == prev and len(main) > 1: tpl = main[(g + 1) % len(main)]
        prev = tpl
        scenes.append(dict(template=tpl, start=round(start, 3), words=[dict(t=w["t"], text=w["text"], role=w["role"]) for w in gw]))
    for i, s in enumerate(scenes):
        s["end"] = round(scenes[i + 1]["start"], 3) if i + 1 < n else round(min(duration, max(duration, s["words"][-1]["t"] + 2.2)), 3)
        ws = s["words"]
        if not any(w["role"] == "hero" for w in ws) and s["template"] in ("B", "D", "E"):
            cand = [w for w in ws if w["role"] == "body" and len(w["text"]) >= 5]
            if cand: max(cand[len(cand) // 2:] or cand, key=lambda w: len(w["text"]))["role"] = "hero"
        s["stickers"] = stickers_for(ws)
    scenes[0]["start"] = 0.0
    assign_photos(scenes, assets.get("photos", []))
    theme = dict(hero="#E0301E", highlight="#FF8FB1", cream="#F1E4CF", paper="#D9C3A2", board="#1F6B4A",
                 label="#F5EFE3", dark="#120807", ink="#1a0f0b")
    theme.update({k: v for k, v in assets.get("style", {}).get("theme", {}).items() if k in theme})
    photolib = {p["id"]: {k: p[k] for k in ("card", "bw", "halftone", "blur", "red", "w", "h", "orient")} for p in assets.get("photos", [])}
    proj = dict(
        meta=dict(artist=meta.get("artist", ""), title=meta.get("title", ""), album=meta.get("album", ""),
                  year=meta.get("year", ""), blurb=meta.get("blurb", "")),
        video=dict(w=a.w, h=a.h, fps=a.fps, duration=round(duration, 3)),
        audio=dict(file=(audio or {}).get("file") or assets.get("audio"), bpm=(audio or {}).get("bpm"),
                   beats=(audio or {}).get("beats", []), energy10=(audio or {}).get("energy10", [])),
        theme=theme, imgdir=assets.get("imgdir", "img"), photoLib=photolib, scenes=scenes)
    out = a.out or os.path.join(a.work, "project.json"); write_json(out, proj)
    info(f"storyboard: {len(scenes)} scene [{' '.join(s['template'] for s in scenes)}], durasi {duration:.1f}s -> {out}")
    for i, s in enumerate(scenes, 1):
        print(f"  scene {i} {s['template']} {s['start']:.1f}-{s['end']:.1f}s : " + " ".join(w['text'] for w in s['words'])[:70])

if __name__ == "__main__":
    main()
