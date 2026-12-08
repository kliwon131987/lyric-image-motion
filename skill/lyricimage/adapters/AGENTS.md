## lyricimage (lyric video dari mp3 + lirik + foto)

Skill terpasang di folder `lyricimage/` (lihat `lyricimage/SKILL.md` — baca penuh sebelum mengerjakan).
Gunakan bila user minta lyric video / video lirik / kinetic typography, atau memberi mp3 + lirik + foto.
Ringkas: kumpulkan asset → `lyricimage doctor` →
`lyricimage run --audio A.mp3 --lyrics L.txt --photos DIR [--style-ref DIR] --out hasil.mp4`.
Lihat `work/preview.png` sebelum render penuh. Bila `lyricimage run`/`render` exit code 3, jalankan perintah yang sama lagi sampai 0.
Jangan menulis ulang engine; ubah perilaku lewat lirik, `work/project.json`, atau opsi CLI.
