"""Tes cepat tanpa browser: parsing lirik, penjadwalan, token, gambar. Jalankan: pytest -q"""
import os, tempfile
from lyricimage import make_project as mp

LY = """# artist: A
# title: T
Kita terus berlari sampai *mampus*
Dalam gelap

[00:09.00] Api di dada _tulus_
@scene D
Mulut dibungkam KERAS
"""

def _write(s):
    p = os.path.join(tempfile.mkdtemp(), "l.txt"); open(p, "w", encoding="utf-8").write(s); return p

def test_header_and_lines():
    meta, lines = mp.parse_lyrics(_write(LY))
    assert meta["artist"] == "A" and meta["title"] == "T"
    assert len(lines) == 4 and lines[2]["ts"] == 9.0 and lines[3]["hint"] == "D"

def test_tokens_roles():
    t = mp.tokenise("Kita *mampus* _tulus_ KERAS 🔥")
    roles = {x["text"]: x["role"] for x in t}
    assert roles["mampus"] == "hero" and roles["tulus"] == "accent" and roles["KERAS"] == "hero" and roles["🔥"] == "emoji"

def test_timing_monotonic_and_anchor():
    _, lines = mp.parse_lyrics(_write(LY))
    starts = mp.time_lines(lines, {"vocal_start": 1.0, "vocal_end": 20.0, "onsets": []}, 22.0)
    assert all(b > a for a, b in zip(starts, starts[1:]))
    assert abs(starts[2] - 9.0) < 1e-6

def test_stickers():
    s = mp.stickers_for([{"t": 1.0, "text": "api"}, {"t": 2.0, "text": "hati"}])
    assert {x["emoji"] for x in s} == {"🔥", "❤️"}

def test_file_uri_and_duration_helpers():
    from lyricimage.common import file_uri, slug
    assert file_uri(__file__).startswith("file:///") and slug("Halo Dunia!") == "halo_dunia"
