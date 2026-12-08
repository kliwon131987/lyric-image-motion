@echo off
rem Jalankan dari sumber tanpa instalasi:  lyricimage.bat [perintah]
rem Butuh Python 3.9+ dan:  pip install -e .   (sekali)
setlocal
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
python -m lyricimage %*
