#!/usr/bin/env python3
"""Split the single ElevenLabs narration into 8 section clips using its word timestamps."""
import json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = [("Tavşan",0,0.441),("kanı",0.499,0.673),("çay",0.708,0.859),("nasıl",0.917,1.138),("demlenir?",1.173,1.707),("Sırrı,",1.858,2.357),("iki",2.45,2.659),("katlı",2.705,3.019),("çaydanlıkta.",3.077,3.971),
("Bir:",4.481,4.969),("Taze",5.294,5.677),("ve",5.724,5.805),("kireçsiz",5.84,6.304),("su.",6.362,6.757),("Alttaki",7.361,7.79),("çaydanlıkta",7.837,8.394),("kaynat.",8.44,8.905),
("İki:",9.021,9.601),("Kuru",10.043,10.298),("çayı",10.344,10.519),("üstteki",10.542,10.937),("demliğe",10.971,11.262),("koy.",11.32,11.784),("Buharla",12.283,12.725),("hafifçe",12.794,13.224),("ısınsın.",13.27,13.827),
("Üç:",14.002,14.489),("Kaynayan",14.919,15.36),("suyu",15.418,15.604),("demliğe",15.65,16.022),("dök",16.057,16.277),("ve",16.37,16.475),("ocağı",16.556,16.834),("kıs.",16.881,17.345),("Çay",17.543,17.786),("kaynamaz,",17.832,18.413),("alttaki",18.529,18.959),("buharla",19.005,19.307),("demlenir.",19.365,20.004),
("Dört:",20.445,21.002),("Sabır.",21.176,21.849),("Araştırmalara",22.453,23.161),("göre",23.208,23.405),("ideal",23.475,23.742),("demleme",23.8,24.102),("süresi",24.137,24.462),("on",24.555,24.671),("beş",24.717,24.868),("dakika.",24.926,25.623),
("Ve",25.948,26.087),("dikkat:",26.122,26.749),("Fazla",26.993,27.318),("bekleyen",27.364,27.701),("çayın",27.759,27.98),("rengi",28.061,28.316),("koyulaşır,",28.374,29.117),("parlaklığı",29.442,29.988),("düşer,",30.023,30.476),("tadı",30.592,30.859),("acılaşır.",30.917,31.683),("Otuz",32.124,32.484),("dakikayı",32.507,32.96),("geçirme.",32.983,33.68),
("Beş:",34.121,34.713),("Bardağa",35.096,35.561),("önce",35.654,35.979),("demi",36.095,36.327),("koy,",36.373,36.687),("üstünü",36.803,37.174),("sıcak",37.209,37.488),("suyla",37.546,37.755),("tamamla.",37.801,38.359),("Tavşan",38.51,38.916),("kanı",38.974,39.16),("rengini",39.218,39.555),("yakala.",39.578,40.019),
("Taze",40.228,40.588),("su,",40.634,40.843),("kısık",40.878,41.133),("ateş,",41.203,41.493),("on",41.551,41.679),("beş",41.726,41.877),("dakika.",41.935,42.445),("Afiyet",42.62,42.991),("olsun!",43.084,43.653)]
STARTS = ["Tavşan", "Bir:", "İki:", "Üç:", "Dört:", "Ve", "Beş:", "Taze"]
idx, k = [], 0
for s in STARTS:
    while W[k][0] != s or (idx and k <= idx[-1]):
        k += 1
    idx.append(k)
idx.append(len(W))
out = HERE / "composition/assets"; out.mkdir(parents=True, exist_ok=True)
sections = []
for i in range(8):
    ws = W[idx[i]:idx[i + 1]]
    a = max(0.0, ws[0][1] - 0.06)
    b = ws[-1][2] + 0.12
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(HERE / "assets/audio/narration_full.mp3"),
                    "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", "-c:a", "libmp3lame", "-q:a", "2", str(out / f"vo{i}.mp3")], check=True)
    sections.append({"i": i, "clip_start": round(a, 3), "words": [(w, round(s - a, 3), round(e - a, 3)) for w, s, e in ws]})
(HERE / "assets/audio/sections.json").write_text(json.dumps(sections, ensure_ascii=False, indent=1))
for s in sections:
    print(s["i"], " ".join(w for w, _, _ in s["words"]))
