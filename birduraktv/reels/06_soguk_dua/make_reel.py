#!/usr/bin/env python3
"""Birdurak tv: Reels #06 "Soğukta kalanlar için dua ve hadisler"

1080x1920, 30 fps, ~43 sn. Önce dua, ardından hadis ve ayetler.
Dış ses tek parça ve boşluksuz. Sahne geçişleri voice/words.json'a göre.
Kullanım:  python3 make_reel.py [--preview]
"""
import importlib.util
import json
import math
import random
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

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

PREVIEW = "--preview" in sys.argv
OUT = HERE / "birduraktv_06_soguk_dua.mp4"

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D

# ---------------------------------------------------------------- zamanlama
LEAD = 0.15
WORDS = json.loads((HERE / "voice" / "words.json").read_text())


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
        word_t("Peygamberimiz") - 0.15,
        word_t("Ve", 2) - 0.1,
        word_t("Allah", 2) - 0.12,
        word_t("battaniye") - 0.25]
TOTAL = round(VOICE_END + 2.6, 2)
STARTS = CUTS
DUR = [b - a for a, b in zip(CUTS, CUTS[1:] + [TOTAL])]

R.TEMPO = 1.0
R.VOICE_DELAY = LEAD
R.VOICES = [HERE / "voice" / "soguk.mp3"]
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, TOTAL
R.XF = 0.35
PILL = "SOĞUKTA KALANLAR İÇİN"
COLD_NIGHT = R.gradient((6, 12, 34), (34, 52, 98))


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


# ---------------------------------------------------------------- kar
_rng = random.Random(11)
FLAKES = [(_rng.uniform(0, W), _rng.uniform(0, H), _rng.uniform(2.0, 6.5), _rng.uniform(40, 120),
           _rng.uniform(0, 6.28)) for _ in range(140)]


def snow(base, T, a=1.0):
    """Yağan kar. T: video zamanı (sahneler arası kesintisiz olsun diye)."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for x0, y0, r, sp, ph in FLAKES:
        y = (y0 + T * sp * (r / 4)) % (H + 20) - 10
        x = (x0 + math.sin(T * 0.7 + ph) * 26) % W
        al = int(200 * a * (0.5 + r / 13))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 242, 255, al))
    base.alpha_composite(g)


@lambda f: f()
def SNOW_GROUND():
    img, d = hi(W, 220)
    d.ellipse([-400, 60, W * 2 + 400, 900], fill=(205, 216, 240, 255))
    d.ellipse([-200, 110, 900, 700], fill=(225, 233, 250, 255))
    d.ellipse([1100, 90, W * 2 + 300, 700], fill=(218, 228, 248, 255))
    return lo(img)


def scene_base(t, T, moon=True):
    base = COLD_NIGHT.copy()
    paste(base, R.stars_layer(), a=0.6)
    if moon:
        R.draw_crescent(base, 880, 800, 52, 0.42, (14, 22, 52), glow=0.0)
    R.draw_skyline(base)
    paste(base, SNOW_GROUND, (0, H - 200))
    snow(base, T)
    return base


# ---------------------------------------------------------------- sahneler
DUA_LINES = [("Allah'ım…", "Allah'ım…", GOLD_L),
             ("evi olmayanı,", "evi", WHITE),
             ("yolda kalanı,", "yolda", WHITE),
             ("çadırda üşüyeni sen koru.", "çadırda", WHITE),
             ("Onlara sıcak bir yuva,", "Onlara", WHITE),
             ("sıcak bir aş…", ("sıcak", 2), WHITE),
             ("ve merhametli bir el nasip et.", "merhametli", WHITE)]
F_DUA = R.font(R.F_SERIF_I, 60)


def _wt(key):
    if isinstance(key, tuple):
        return word_t(*key)
    return word_t(key)


def s_dua(t, d):
    base = scene_base(t, t, moon=False)
    R.draw_headline(base, "SOĞUKTA KALANLAR", "İÇİN BİR DUA", t, 0.0)
    y = 560
    for text, key, col in DUA_LINES:
        ta = word_t("Allah'ım") if key == "Allah'ım…" else _wt(key)
        k = ease((t - ta + 0.15) / 0.45)
        if k > 0:
            lw = R.text_w(F_DUA, text)
            img = Image.new("RGBA", (lw + 30, 90), (0, 0, 0, 0))
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((13, 14), text, font=F_DUA, fill=(0, 0, 0, 200))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            ImageDraw.Draw(sh).text((10, 10), text, font=F_DUA, fill=col)
            paste(base, sh, ((W - img.width) / 2, y + 20 * (1 - k)), k)
        y += 86
    ka = ease((t - word_t("Âmin") + 0.1) / 0.4)
    if ka > 0:
        f = R.font(R.F_INTER_XB, 96)
        img = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
        ImageDraw.Draw(img).text(((W - R.text_w(f, "ÂMİN")) / 2 - f.getbbox("ÂMİN")[0], 10), "ÂMİN",
                                 font=f, fill=GOLD)
        paste(base, img, (0, 1185 + 20 * (1 - ka)), ka)
    return base


def body_net(base, t, t_pain):
    """Tek vücut: birbirine bağlı ışıklar; biri titreyince hepsi ona eşlik eder."""
    cx, cy = 540, 1040
    pts = []
    for i in range(9):
        ang = -math.pi / 2 + i * 2 * math.pi / 9
        rr = 210 if i % 2 == 0 else 165
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang) * 0.85))
    pts.append((cx, cy))
    k = ease((t - 0.6) / 0.6)
    g, dd = hi(W, H)
    for i, p in enumerate(pts[:-1]):
        q = pts[(i + 1) % 9]
        for a, b in ((p, q), (p, pts[-1])):
            dd.line([(a[0] * 2, a[1] * 2), (b[0] * 2, b[1] * 2)], fill=(150, 170, 220, int(110 * k)), width=4)
    for i, (x, y) in enumerate(pts):
        dist = 0 if i == 0 else (1 if i in (1, 8, 9) else 2)
        wave = t - t_pain - dist * 0.35
        hot = clamp(wave / 0.4) * (0.75 + 0.25 * math.sin(t * 5 + i))
        col = R.lerp_c((150, 170, 220), GOLD, hot)
        r = 15 + 8 * hot
        dd.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=col + (int(255 * k),))
    g = lo(g)
    glow = g.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(glow)
    base.alpha_composite(g)


def s_body(t, d):
    T = STARTS[1] + t
    base = scene_base(t, T)
    draw_pill(base)
    body_net(base, t, word_t("acırsa") - STARTS[1])
    R.draw_card(base, ("BUHÂRÎ, EDEB 27  ·  MÜSLİM, BİRR 66",
                       "مَثَلُ الْمُؤْمِنِينَ فِي تَوَادِّهِمْ وَتَرَاحُمِهِمْ وَتَعَاطُفِهِمْ مَثَلُ الْجَسَدِ",
                       "“Müminler birbirine merhamette tek bir vücut gibidir; bir organ acırsa, "
                       "bütün vücut o acıya ortak olur.”"), t, 0.0)
    return base


def heart(base, t, cx=540, cy=1010, a=1.0):
    """Merhamet: yavaşça atan, sıcak ışıklı bir kalp."""
    s = 1 + 0.05 * math.sin(t * 4.2)
    r = 70 * s
    img, d = hi(W, H)
    pts = []
    for i in range(80):
        u = i / 80 * 2 * math.pi
        x = 16 * math.sin(u) ** 3
        y = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u))
        pts.append(((cx + x * r / 16) * 2, (cy + y * r / 16) * 2))
    d.polygon(pts, fill=GOLD + (int(255 * a),))
    im = lo(img)
    glow = im.filter(ImageFilter.GaussianBlur(40))
    base.alpha_composite(glow)
    base.alpha_composite(glow)
    base.alpha_composite(im)


def s_mercy(t, d):
    T = STARTS[2] + t
    base = scene_base(t, T, moon=False)
    heart(base, t, a=ease((t - 0.4) / 0.6))
    draw_pill(base)
    R.draw_card(base, ("BUHÂRÎ, TEVHÎD 2  ·  MÜSLİM, FEZÂİL 66",
                       "لَا يَرْحَمُ اللّٰهُ مَنْ لَا يَرْحَمُ النَّاسَ",
                       "“İnsanlara merhamet etmeyene, Allah merhamet etmez.”"), t, 0.0)
    return base


def bowl(base, t, cx=540, cy=1080, a=1.0):
    """Buharı tüten sıcak çorba kâsesi."""
    img, d = hi(420, 420)
    # buhar
    for j in range(3):
        x0 = 150 + j * 60
        pts = []
        for s in range(30):
            yy = 230 - s * 7
            xx = x0 + math.sin(s * 0.35 + t * 2.2 + j) * 14
            pts.append((xx * 2, yy * 2))
        d.line(pts, fill=(255, 255, 255, 120), width=10, joint="curve")
    d.ellipse([60 * 2, 230 * 2, 360 * 2, 270 * 2], fill=(232, 150, 70, 255))
    d.chord([60 * 2, 150 * 2, 360 * 2, 370 * 2], 0, 180, fill=GOLD + (255,))
    d.ellipse([60 * 2, 230 * 2, 360 * 2, 270 * 2], outline=GOLD_L + (255,), width=6)
    d.rounded_rectangle([170 * 2, 362 * 2, 250 * 2, 378 * 2], radius=12, fill=(200, 150, 40, 255))
    im = lo(img)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 260, cy - 120, cx + 260, cy + 260], fill=(255, 190, 90, 70))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    paste(base, im, (cx - 210, cy - 210), a)


def s_feed(t, d):
    T = STARTS[3] + t
    base = scene_base(t, T, moon=False)
    draw_pill(base)
    bowl(base, t, a=ease((t - 0.5) / 0.6))
    R.draw_card(base, ("İNSÂN SÛRESİ, 8",
                       "وَيُطْعِمُونَ الطَّعَامَ عَلَىٰ حُبِّهِ مِسْكِينًا وَيَتِيمًا وَأَسِيرًا",
                       "“Kendileri sevdikleri hâlde, yemeği yoksula, yetime ve esire yedirirler.”"), t, 0.0)
    return base


def s_help(t, d):
    T = STARTS[4] + t
    base = scene_base(t, T)
    t_kul = word_t("Unutma") - STARTS[4]
    R.draw_headline(base, "BİR BATTANİYE,", "BİR SICAK ÇORBA…", t, 0.0, t_out=t_kul)
    draw_pill(base, ease((t - t_kul) / 0.4))
    R.draw_card(base, ("MÜSLİM, ZİKİR 38",
                       "وَاللّٰهُ فِي عَوْنِ الْعَبْدِ مَا كَانَ الْعَبْدُ فِي عَوْنِ أَخِيهِ",
                       "“Kul, kardeşinin yardımında oldukça, Allah da onun yardımındadır.”"), t, t_kul + 0.2)
    e = ease((t - (VOICE_END - STARTS[4]) + 0.1) / 0.6)
    if e > 0:
        m = R.label("Bu kış, birini ısıt.", 54, GOLD_L)
        paste(base, m, ((W - m.width) / 2, 1000 + 20 * (1 - e)), e)
        lg = R.logo_img(130)
        paste(base, lg, ((W - 130) / 2, 1500), e)
        h = R.label("@birduraktv", 40, GOLD)
        paste(base, h, ((W - h.width) / 2, 1645), e)
    return base


R.SCENES = [s_dua, s_body, s_mercy, s_feed, s_help]
R.OUT, R.HERE, R.PREVIEW = OUT, HERE, PREVIEW

if __name__ == "__main__":
    R.main()
