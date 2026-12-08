# PyInstaller spec — build:  pyinstaller windows/lyricimage.spec --noconfirm   (jalankan dari root repo)
import os
from PyInstaller.utils.hooks import collect_all

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
SRC = os.path.join(ROOT, "src")
datas = [(os.path.join(SRC, "lyricimage", "web"), "lyricimage/web"),
         (os.path.join(SRC, "lyricimage", "fonts"), "lyricimage/fonts")]
binaries, hidden = [], [
    "lyricimage.analyze_audio", "lyricimage.ingest_assets", "lyricimage.make_project", "lyricimage.build",
    "lyricimage.preview", "lyricimage.render", "lyricimage.run_all", "lyricimage.demo", "lyricimage.doctor",
    "lyricimage.wizard", "lyricimage.cli", "lyricimage.common",
]
for pkg in ("playwright", "imageio_ffmpeg"):      # playwright membawa driver node; imageio_ffmpeg membawa ffmpeg.exe
    d, b, h = collect_all(pkg); datas += d; binaries += b; hidden += h

a = Analysis([os.path.join(SPECPATH, "entry.py")], pathex=[SRC], binaries=binaries, datas=datas, hiddenimports=hidden,
             excludes=["tkinter", "matplotlib", "scipy", "pandas", "IPython"], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="lyricimage", console=True, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="lyricimage", upx=False)
