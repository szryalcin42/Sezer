#!/usr/bin/env python3
"""Birdurak tv — Reels #04: "Cumanın önemi ve cuma vakti duası"

1080x1920, 30 fps, ~40 sn. Dış ses TEK PARÇA (boşluksuz); sahne geçişleri
voice/words.json içindeki kelime zamanlarına göre ayarlanır.
Kullanım:  python3 make_reel.py [çıktı.mp4] [--preview]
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

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PREVIEW = "--preview" in sys.argv
OUT = Path(args[0]) if args else HERE / "birduraktv_04_cuma.mp4"

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D, SIL, SIL2 = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D, R.SIL, R.SIL2

# ---------------------------------------------------------------- zamanlama
LEAD = 0.15                     # ses videonun 0.15. saniyesinde başlar
WORDS = [w for w in json.loads((HERE / "voice" / "words.json").read_text()) if not w["text"].startswith("[")]


def word_t(prefix, nth=1):
    """Metni `prefix` ile başlayan nth kelimenin başlangıç zamanı (video zamanı)."""
    c = 0
    for w in WORDS:
        if w["text"].strip("“”‘’\"'.,:;…").lower() == prefix.lower():
            c += 1
            if c == nth:
                return w["start"] + LEAD
    raise KeyError(prefix)


VOICE_END = WORDS[-1]["end"] + LEAD
# sahne başlangıçları: ilgili cümlenin ilk kelimesinden biraz önce
CUTS = [0.0,
        word_t("Peygamberimiz") - 0.15,
        word_t("Allah") - 0.15,
        word_t("Bu") - 0.15,
        word_t("Peygamberimiz", 2) - 0.15,
        word_t("vakitte") - 0.25,
        word_t("ve", 1) - 0.1,
        word_t("Hayırlı", 2) - 0.1]
TOTAL = VOICE_END + 2.2
STARTS = CUTS
DUR = [b - a for a, b in zip(CUTS, CUTS[1:] + [TOTAL])]

R.TEMPO = 1.0
R.VOICE_DELAY = LEAD
R.VOICES = [HERE / "voice" / "cuma.mp3"]
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, TOTAL
R.XF = 0.35
PILL = "CUMA GÜNÜ"


def lt(g):           # video zamanından sahne içi zamana
    return g


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


def night(t, a=1.0):
    base = R.NIGHT.copy()
    paste(base, R.stars_layer(), a=a)
    R.draw_twinkles(base, t, a)
    return base


def sun_sky(t, k, sun_y, warm=(255, 210, 120), base_grad=None):
    base = R.sky([(R.NIGHT, 0), (base_grad or R.DAWN, k)])
    paste(base, R.stars_layer(), a=1 - k)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([540 - 320, sun_y - 320, 540 + 320, sun_y + 320], fill=warm + (int(120 * k),))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    img, dd = hi(300, 300)
    dd.ellipse([20, 20, 580, 580], fill=(255, 222, 150, 255))
    paste(base, lo(img), (540 - 150, sun_y - 150), clamp(k * 1.5))
    return base


SUNSET = R.gradient((40, 40, 92), (238, 146, 84))
DAY = R.gradient((44, 70, 140), (250, 200, 120))


def walkers(base, t, y=1720):
    """Camiye doğru yürüyen küçük siluetler."""
    img, d = hi(W, 220)
    for i in range(7):
        x = (i * 150 + t * 45) % (W + 120) - 60
        k = 0.9 + 0.15 * (i % 3)
        step = math.sin(t * 6 + i) * 6
        yy = 200
        d.ellipse([(x - 13 * k) * 2, (yy - 118 * k) * 2, (x + 13 * k) * 2, (yy - 92 * k) * 2], fill=(46, 60, 110, 255))
        d.rounded_rectangle([(x - 20 * k) * 2, (yy - 90 * k) * 2, (x + 20 * k) * 2, (yy - 30 * k) * 2],
                            radius=int(14 * k * 2), fill=(46, 60, 110, 255))
        d.line([(x * 2, (yy - 34 * k) * 2), ((x - 10 * k + step) * 2, yy * 2)], fill=(46, 60, 110, 255), width=int(12 * k))
        d.line([(x * 2, (yy - 34 * k) * 2), ((x + 10 * k - step) * 2, yy * 2)], fill=(46, 60, 110, 255), width=int(12 * k))
    paste(base, lo(img), (0, y - 200))


# ---------------------------------------------------------------- sahneler
def s_intro(t, d):
    k = ease(t / max(d, 0.1))
    base = sun_sky(t, k * 0.6, lerp(1700, 1520, k))
    R.draw_skyline(base)
    draw_pill(base, ease(t / 0.4))
    R.draw_headline(base, "HAFTANIN EN KIYMETLİ GÜNÜ", "", t, 0.05)
    e = ease((t - (word_t("Cuma") - 0.1)) / 0.5)
    if e > 0:
        f = R.font(R.F_INTER_XB, 230)
        tx = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        ImageDraw.Draw(tx).text(((W - R.text_w(f, "CUMA")) / 2 - f.getbbox("CUMA")[0], 10), "CUMA", font=f, fill=GOLD)
        sh = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text(((W - R.text_w(f, "CUMA")) / 2 - f.getbbox("CUMA")[0] + 5, 18), "CUMA", font=f,
                                fill=(0, 0, 0, 160))
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        sh.alpha_composite(tx)
        paste(base, sh, (0, 400 + 30 * (1 - e)), e)
    return base


def s_best(t, d):
    k = ease(t / d)
    base = sun_sky(t, lerp(0.6, 1.0, k), lerp(1520, 1300, k), base_grad=DAY)
    R.draw_skyline(base)
    draw_pill(base)
    R.draw_card(base, ("MÜSLİM, CUMA 18", "خَيْرُ يَوْمٍ طَلَعَتْ عَلَيْهِ الشَّمْسُ يَوْمُ الْجُمُعَةِ",
                       "“Güneşin doğduğu en hayırlı gün, Cuma günüdür.”"), t, 0.0)
    return base


def s_call(t, d):
    base = sun_sky(t, 1.0, 1300, base_grad=DAY)
    R.draw_skyline(base)
    walkers(base, t)
    draw_pill(base)
    R.draw_card(base, ("CUMA SÛRESİ, 9", "إِذَا نُودِيَ لِلصَّلَاةِ مِنْ يَوْمِ الْجُمُعَةِ فَاسْعَوْا إِلَىٰ ذِكْرِ اللّٰهِ",
                       "“Cuma günü namaza çağrıldığınızda, Allah'ı anmaya koşun.”"), t, 0.0)
    return base


def s_hour(t, d):
    k = ease(t / d)
    base = sun_sky(t, 1.0, lerp(1300, 1360, k), base_grad=DAY)
    R.draw_skyline(base)
    # parlayan "an": altın halka
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = 150 + 25 * math.sin(t * 3)
    ImageDraw.Draw(g).ellipse([540 - r, 1000 - r, 540 + r, 1000 + r], outline=GOLD + (230,), width=8)
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    lb = R.label("o ana denk gelen\nistediğini alır", 48, WHITE)
    paste(base, lb, ((W - lb.width) / 2, 950), ease((t - 1.0) / 0.6))
    draw_pill(base)
    R.draw_card(base, ("BUHÂRÎ, CUMA 37  ·  MÜSLİM, CUMA 13", "فِيهِ سَاعَةٌ لَا يُوَافِقُهَا عَبْدٌ مُسْلِمٌ",
                       "“Cuma gününde bir an vardır; o ana denk gelen Müslüman Allah'tan ne isterse, "
                       "Allah ona verir.”"), t, 0.0)
    return base


def s_asr(t, d):
    k = ease(t / d)
    base = sun_sky(t, 1.0, lerp(1360, 1460, k), warm=(255, 170, 90), base_grad=SUNSET)
    R.draw_skyline(base)
    draw_pill(base)
    R.draw_headline(base, "İKİNDİDEN SONRA", "AKŞAMA KADAR", t, 0.0)
    src = R.label("Ebû Dâvûd, Salât 207", 34, (240, 236, 225))
    paste(base, src, ((W - src.width) / 2, 520), ease((t - 0.3) / 0.5))
    # güneş saati gibi yay
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    gd.arc([140, 700, 940, 1500], 200, 340, fill=(255, 235, 200, 120), width=6)
    ang = math.radians(lerp(250, 320, k))
    sx, sy = 540 + 400 * math.cos(ang), 1100 + 400 * math.sin(ang)
    gd.ellipse([sx - 22, sy - 22, sx + 22, sy + 22], fill=GOLD + (255,))
    base.alpha_composite(g)
    return base


def s_salavat(t, d):
    base = sun_sky(t, 0.7, 1500, warm=(255, 170, 90), base_grad=SUNSET)
    R.draw_skyline(base)
    for i, x in enumerate((240, 540, 840)):
        lit = ease((t - 0.3 - i * 0.35) / 0.5)
        img, off = R.lantern(int(round(lit * 10)))
        paste(base, img, (x - img.width / 2, 900 - off))
    draw_pill(base)
    R.draw_card(base, ("EBÛ DÂVÛD, SALÂT 201", "فَأَكْثِرُوا عَلَيَّ مِنَ الصَّلَاةِ فِيهِ",
                       "“Cuma günü bana çokça salavat getirin.”"), t, 0.0)
    return base


def s_dua(t, d):
    base = night(t)
    R.draw_crescent(base, 820, 820, 60, 0.42, R.NIGHT)
    R.draw_skyline(base)
    draw_pill(base)
    R.draw_card(base, ("BAKARA SÛRESİ, 201",
                       "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ",
                       "“Rabbimiz! Bize dünyada da iyilik ver, ahirette de iyilik ver ve bizi ateş "
                       "azabından koru.”"), t, 0.0)
    tr = R.label("Rabbenâ âtinâ fi'd-dünyâ haseneten\nve fi'l-âhirati haseneten\nve kınâ azâbe'n-nâr",
                 40, GOLD_L)
    paste(base, tr, ((W - tr.width) / 2, 980), ease((t - 0.2) / 0.6))
    return base


def s_end(t, d):
    base = night(t)
    R.draw_crescent(base, 540, 760, 110, 0.42, R.NIGHT, glow=0.3)
    R.draw_skyline(base)
    R.draw_headline(base, "HAYIRLI", "CUMALAR", t, 0.0)
    e = ease((t - 1.0) / 0.7)
    if e > 0:
        base.alpha_composite(Image.new("RGBA", (W, H), NAVY_D + (int(170 * e),)))
        sz = int(lerp(440, 500, e))
        paste(base, R.logo_img(sz), ((W - sz) / 2, 640 - (sz - 500) / 2), e)
        h1 = R.label("@birduraktv", 52, GOLD)
        paste(base, h1, ((W - h1.width) / 2, 1190 + 20 * (1 - e)), e)
        h2 = R.label("Hayırlı Cumalar.", 40, WHITE)
        paste(base, h2, ((W - h2.width) / 2, 1270 + 20 * (1 - e)), e)
    return base


R.SCENES = [s_intro, s_best, s_call, s_hour, s_asr, s_salavat, s_dua, s_end]
R.OUT, R.HERE, R.PREVIEW = OUT, HERE, PREVIEW

if __name__ == "__main__":
    R.main()
