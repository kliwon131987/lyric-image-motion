"""Analisis audio (mp3/wav/m4a/...) -> audio.json: durasi, bpm, beat, onset, segmen aktif, energi.
Pemakaian: analyze_audio.py lagu.mp3 -o work/audio.json
"""
import argparse, numpy as np
from .common import run, write_json, info, die, probe_duration

def load(path, sr=22050):
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]).stdout
    return np.frombuffer(raw, dtype=np.float32), sr

def analyze(path):
    y, sr = load(path)
    if len(y) < 4096: die("audio terlalu pendek / gagal didekode")
    dur = probe_duration(path)
    n_fft, hop = 1024, 512
    nfr = 1 + (len(y) - n_fft) // hop
    win = np.hanning(n_fft).astype(np.float32)
    rms = np.zeros(nfr, np.float32); flux = np.zeros(nfr, np.float32)
    prev = None
    for a in range(0, nfr, 1500):                      # chunk agar hemat memori
        b = min(nfr, a + 1500)
        idx = np.arange(n_fft)[None, :] + hop * np.arange(a, b)[:, None]
        fr = y[idx]
        rms[a:b] = np.sqrt((fr ** 2).mean(1))
        mag = np.log1p(10 * np.abs(np.fft.rfft(fr * win, axis=1)))
        d = np.diff(mag, axis=0, prepend=(prev if prev is not None else mag[:1]))
        flux[a:b] = np.maximum(0, d).sum(1)
        prev = mag[-1:]
    fps = sr / hop
    # normalisasi flux: kurangi rata-rata bergerak 0.5 s
    k = max(3, int(0.5 * fps)); ma = np.convolve(flux, np.ones(k) / k, mode="same")
    f = np.maximum(0, flux - ma); f = f / (f.max() + 1e-9)
    # onset = puncak lokal
    onsets, last = [], -1.0
    for i in range(1, nfr - 1):
        if f[i] > 0.28 and f[i] >= f[i - 1] and f[i] > f[i + 1]:
            t = i / fps
            if t - last >= 0.12: onsets.append(round(t, 3)); last = t
    # tempo: autokorelasi 60-180 bpm
    lag_min, lag_max = int(fps * 60 / 180), int(fps * 60 / 60)
    ac = np.array([np.dot(f[:-l], f[l:]) for l in range(lag_min, lag_max + 1)]) if nfr > lag_max * 2 else np.array([0])
    bpm = 120.0; beats = []
    if ac.max() > 0:
        lag = lag_min + int(ac.argmax()); bpm = 60 * fps / lag
        while bpm < 80: bpm *= 2
        while bpm > 160: bpm /= 2
        lag = fps * 60 / bpm
        best, bp = -1, 0
        for ph in np.arange(0, lag, 1.0):
            pts = np.arange(ph, nfr - 1, lag).astype(int)
            s = f[pts].sum()
            if s > best: best, bp = s, ph
        beats = [round(float(x) / fps, 3) for x in np.arange(bp, nfr - 1, lag)]
    # segmen aktif (heuristik jeda vokal/instrumen)
    k2 = max(3, int(0.12 * fps)); sm = np.convolve(rms, np.ones(k2) / k2, mode="same")
    db = 20 * np.log10(sm + 1e-6)
    thr = max(-55.0, float(np.percentile(db, 95)) - 26)
    act = db > thr
    segs, s0 = [], None
    for i, a in enumerate(act):
        if a and s0 is None: s0 = i
        if (not a) and s0 is not None:
            segs.append([s0 / fps, i / fps]); s0 = None
    if s0 is not None: segs.append([s0 / fps, nfr / fps])
    merged = []
    for s in segs:                                      # gabung jeda < 0.35 s
        if merged and s[0] - merged[-1][1] < 0.35: merged[-1][1] = s[1]
        else: merged.append(s)
    merged = [[round(a, 3), round(b, 3)] for a, b in merged if b - a > 0.25]
    e10 = []
    step = int(fps / 10)
    for i in range(0, nfr, step):
        e10.append(float(sm[i:i + step].mean()))
    mx = max(e10) or 1; e10 = [round(v / mx, 3) for v in e10]
    start = merged[0][0] if merged else 0.0
    end = merged[-1][1] if merged else dur
    return {"file": path, "duration": round(dur, 3), "bpm": round(bpm, 1), "beats": beats, "onsets": onsets,
            "active": merged, "vocal_start": round(start, 3), "vocal_end": round(end, 3), "energy10": e10}

def main():
    ap = argparse.ArgumentParser(prog="lyricimage audio"); ap.add_argument("audio"); ap.add_argument("-o", "--out", default="work/audio.json")
    a = ap.parse_args()
    r = analyze(a.audio); write_json(a.out, r)
    info(f"audio: {r['duration']}s, ~{r['bpm']} bpm, {len(r['beats'])} beat, {len(r['onsets'])} onset, "
         f"{len(r['active'])} segmen aktif, mulai di {r['vocal_start']}s -> {a.out}")

if __name__ == "__main__":
    main()
