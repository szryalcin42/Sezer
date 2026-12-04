#!/usr/bin/env python3
"""Birdurak tv: Reels #05 "Üç aylar geliyor, Regaib Kandili"

1080x1920, 30 fps, 30 sn. Dış ses tek parça ve boşluksuz. Sahne geçişleri
voice/words.json içindeki kelime zamanlarına göre ayarlanır.
Sonuna yorum çağrısı animasyonu (sablonlar/yorum_cagrisi) eklenmiş sürüm
için: python3 make_reel.py --final
Kullanım:  python3 make_reel.py [--preview | --final]
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_argv = sys.argv[:]
sys.argv = [sys.argv[0], "--preview"]
_spec = importlib.util.spec_from_file_location(
    "reel01", HERE.parent / "01_allah_neden_geciktirir" / "make_reel.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
sys.argv = _argv

from PIL import Image, ImageDraw  # noqa: E402

PREVIEW = "--preview" in sys.argv
FINAL = "--final" in sys.argv
OUT = HERE / "birduraktv_05_uc_aylar_30sn.mp4"
OUT_FINAL = HERE / "birduraktv_05_uc_aylar_regaib.mp4"
YORUM = HERE.parents[1] / "sablonlar" / "yorum_cagrisi" / "birduraktv_yorum_amin.mp4"

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D

# ---------------------------------------------------------------- zamanlama
LEAD = 0.15
WORDS = [w for w in json.loads((HERE / "voice" / "words.json").read_text()) if not w["text"].startswith("[")]


def word_t(word, nth=1):
    c = 0
    for w in WORDS:
        if w["text"].strip("“”‘’\"'.,:;…").lower() == word.lower():
            c += 1
            if c == nth:
                return w["start"] + LEAD
    raise KeyError(word)


VOICE_END = WORDS[-1]["end"] + LEAD
CUTS = [0.0,
        word_t("Allah") - 0.15,
        word_t("Recep", 2) - 0.12,
        word_t("Rivayet") - 0.12,
        word_t("Regaib") - 0.12]
TOTAL = 30.0
STARTS = CUTS
DUR = [b - a for a, b in zip(CUTS, CUTS[1:] + [TOTAL])]

R.TEMPO = 1.0
R.VOICE_DELAY = LEAD
R.VOICES = [HERE / "voice" / "regaib.mp3"]
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, TOTAL
R.XF = 0.35
PILL = "ÜÇ AYLAR · REGAİB KANDİLİ"


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


def night(t, moon=(840, 700, 62)):
    base = R.NIGHT.copy()
    paste(base, R.stars_layer())
    R.draw_twinkles(base, t)
    if moon:
        R.draw_crescent(base, *moon, 0.42, R.NIGHT, glow=0.0)
    return base


def lanterns(base, t, times, y=780, labels=None, xs=(250, 540, 830)):
    for i, x in enumerate(xs):
        lit = ease((t - times[i]) / 0.5)
        img, off = R.lantern(int(round(lit * 10)))
        paste(base, img, (x - img.width / 2, y - off))
        if labels:
            lb = R.label(labels[i], 40, GOLD if lit > 0.5 else (150, 160, 200))
            paste(base, lb, (x - lb.width / 2, y - off + img.height + 18), 0.35 + 0.65 * lit)


_chip_cache = {}


def chip(text, on):
    key = (text, on)
    if key not in _chip_cache:
        f = R.font(R.F_INTER_B, 38)
        w, h = R.text_w(f, text) + 64, 76
        img, d = hi(w, h)
        d.rounded_rectangle([2, 2, w * 2 - 2, h * 2 - 2], radius=h,
                            fill=(244, 196, 48, 255) if on else (18, 28, 66, 225),
                            outline=GOLD + (220,), width=4)
        img = lo(img)
        ImageDraw.Draw(img).text((32 - f.getbbox(text)[0], 17), text, font=f, fill=NAVY_D if on else WHITE)
        _chip_cache[key] = img
    return _chip_cache[key]


# ---------------------------------------------------------------- sahneler
def s_intro(t, d):
    base = night(t, moon=None)
    R.draw_skyline(base)
    draw_pill(base, ease(t / 0.4))
    R.draw_headline(base, "ÜÇ AYLAR", "GELİYOR", t, 0.05)
    lanterns(base, t, [word_t("Recep") - 0.1, word_t("Şaban") - 0.1, word_t("Ramazan") - 0.1],
             labels=["RECEP", "ŞABAN", "RAMAZAN"])
    return base


def month_ring(base, t):
    """On iki ay: dördü (Zilkade, Zilhicce, Muharrem, Recep) altınla yanar."""
    import math
    cx, cy, r = 540, 1020, 190
    k_all = ease((t - 0.8) / 0.6)
    t_four = word_t("dördü") - STARTS[1]
    g, d = hi(W, 700)
    top = cy - 350
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        x, y = cx + r * math.cos(ang), 350 + r * math.sin(ang)
        holy = i in (0, 6, 10, 11)        # Muharrem, Recep, Zilkade, Zilhicce
        on = holy and t > t_four + (0, 6, 10, 11).index(i) * 0.15
        rr = 22 if on else 15
        col = GOLD + (255,) if on else (120, 135, 190, 255)
        a = clamp((t - 0.8 - i * 0.08) / 0.3)
        if a <= 0:
            continue
        d.ellipse([(x - rr) * 2, (y - rr) * 2, (x + rr) * 2, (y + rr) * 2], fill=col[:3] + (int(255 * a),))
    paste(base, lo(g), (0, top), k_all)
    n = R.label("12", 90, WHITE)
    paste(base, n, ((W - n.width) / 2, cy - 75), k_all)
    m = R.label("ay", 34, (200, 205, 225))
    paste(base, m, ((W - m.width) / 2, cy + 30), k_all)


def s_ayet(t, d):
    base = night(t, moon=None)
    R.draw_skyline(base)
    month_ring(base, t)
    draw_pill(base)
    R.draw_card(base, ("TEVBE SÛRESİ, 36",
                       "مِنْهَا أَرْبَعَةٌ حُرُمٌ فَلَا تَظْلِمُوا فِيهِنَّ أَنْفُسَكُمْ",
                       "“Allah katında ayların sayısı on ikidir; onlardan dördü haram aylardır… "
                       "O aylarda kendinize zulmetmeyin.”"), t, 0.0)
    return base


def s_months(t, d):
    base = night(t)
    R.draw_skyline(base)
    draw_pill(base)
    R.draw_headline(base, "RECEP DE", "HARAM AYLARDAN BİRİ", t, 0.0)
    names = ["ZİLKADE", "ZİLHİCCE", "MUHARREM", "RECEP"]
    y0 = 620
    for i, n in enumerate(names):
        k = ease((t - 0.15 - i * 0.18) / 0.35)
        on = n == "RECEP" and t > 0.15 + 3 * 0.18 + 0.3
        c = chip(n, on)
        paste(base, c, ((W - c.width) / 2, y0 + i * 100 + 20 * (1 - k)), k)
    src = R.label("Buhârî, Bedü'l-halk 2", 32, (225, 225, 235))
    paste(base, src, ((W - src.width) / 2, 1040), ease((t - 0.6) / 0.4))
    return base


def s_dua(t, d):
    base = night(t, moon=(820, 1180, 50))
    R.draw_skyline(base)
    draw_pill(base)
    R.draw_card(base, ("AHMED B. HANBEL, MÜSNED  ·  BEYHAKÎ",
                       "اللّٰهُمَّ بَارِكْ لَنَا فِي رَجَبٍ وَشَعْبَانَ وَبَلِّغْنَا رَمَضَانَ",
                       "“Allah'ım! Recep ve Şaban'ı bize mübarek kıl, bizi Ramazan'a ulaştır.”"), t, 0.0)
    tr = R.label("Allâhümme bârik lenâ fî Recebe ve Şa'bân\nve belliğnâ Ramazân", 46, GOLD_L)
    paste(base, tr, ((W - tr.width) / 2, 850), ease((t - (word_t("Allâhümme") - STARTS[3]) + 0.3) / 0.5))
    note = R.label("Zayıf senedle rivayet edilmiştir.", 28, (190, 196, 220))
    paste(base, note, ((W - note.width) / 2, 990), ease((t - 0.8) / 0.5) * 0.9)
    return base


def s_end(t, d):
    base = night(t, moon=(540, 640, 90))
    R.draw_skyline(base)
    R.draw_headline(base, "REGAİB KANDİLİNİZ", "MÜBAREK OLSUN", t, 0.0)
    lanterns(base, t, [0.3, 0.55, 0.8], y=880, xs=(270, 540, 810))
    dt = R.label("10 Aralık 2026 · Üç aylar başlıyor", 36, WHITE)
    paste(base, dt, ((W - dt.width) / 2, 1255), ease((t - 0.9) / 0.5))
    e = ease((t - (VOICE_END - STARTS[4]) - 0.2) / 0.6)
    lg = R.logo_img(120)
    paste(base, lg, ((W - 120) / 2, 1540), e)
    h = R.label("@birduraktv", 40, GOLD)
    paste(base, h, ((W - h.width) / 2, 1680), e)
    return base


R.SCENES = [s_intro, s_ayet, s_months, s_dua, s_end]
R.OUT, R.HERE, R.PREVIEW = OUT, HERE, PREVIEW


def append_comment():
    """30 sn'lik Reels'in sonuna yorum çağrısını yumuşak geçişle ekler."""
    xf = 0.4
    off = TOTAL - xf
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT), "-i", str(YORUM), "-filter_complex",
                    f"[0:v][1:v]xfade=transition=fade:duration={xf}:offset={off},format=yuv420p[v];"
                    f"[0:a][1:a]acrossfade=d={xf}[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(OUT_FINAL)],
                   check=True)
    print("Hazır:", OUT_FINAL)


if __name__ == "__main__":
    if FINAL:
        if not OUT.exists():
            R.main()
        append_comment()
    else:
        R.main()
