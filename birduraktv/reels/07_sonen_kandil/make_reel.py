#!/usr/bin/env python3
"""Birdurak tv: Reels #07 "Sönen kandil" (Ebû Talha ve misafiri)

1080x1920, 30 fps, ~47,5 sn ve sonunda yorum çağrısı ("iyilik" sürümü).
Dış ses tek parça ve boşluksuz. Sahne geçişleri voice/words.json'a göre.
Kişiler gösterilmez: hikâye ev, kandil, sofra ve silüetlerle anlatılır.
Kullanım:  python3 make_reel.py [--preview | --final]
"""
import importlib.util
import json
import math
import random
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

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

PREVIEW = "--preview" in sys.argv
FINAL = "--final" in sys.argv
OUT = HERE / "birduraktv_07_sonen_kandil_hikaye.mp4"
OUT_FINAL = HERE / "birduraktv_07_sonen_kandil.mp4"
YORUM = HERE.parents[1] / "sablonlar" / "yorum_cagrisi" / "birduraktv_yorum_iyilik.mp4"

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
        word_t("Peygamberimizin") - 0.15,
        word_t("Evde") - 0.15,
        word_t("Sofra") - 0.12,
        word_t("Sabah") - 0.12,
        word_t("Ve", 2) - 0.1,
        word_t("Bazen") - 0.1]
TOTAL = round(VOICE_END + 2.4, 2)
STARTS = CUTS
DUR = [b - a for a, b in zip(CUTS, CUTS[1:] + [TOTAL])]

R.TEMPO = 1.0
R.VOICE_DELAY = LEAD
R.VOICES = [HERE / "voice" / "kandil.mp3"]
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, TOTAL
R.XF = 0.4
PILL = "BİR İYİLİK HİKÂYESİ"


def lt(word, scene, nth=1):
    """Kelimenin sahne içi zamanı."""
    return word_t(word, nth) - STARTS[scene]


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


F_CAP = R.font(R.F_SERIF_I, 58)


def caption(base, text, t, t_in, t_out=None, y=330, col=WHITE, f=F_CAP):
    """Anlatı yazısı: yumuşak gölgeli italik satırlar."""
    k = ease((t - t_in) / 0.45)
    if t_out is not None:
        k *= 1 - ease((t - t_out) / 0.35)
    if k <= 0:
        return
    lines = text.split("\n")
    lh = int(f.size * 1.3)
    img = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for i, ln in enumerate(lines):
        x = (W - R.text_w(f, ln)) / 2 - f.getbbox(ln)[0]
        ImageDraw.Draw(sh).text((x + 3, 14 + i * lh + 4), ln, font=f, fill=(0, 0, 0, 220))
        ImageDraw.Draw(img).text((x, 14 + i * lh), ln, font=f, fill=col)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    sh.alpha_composite(img)
    paste(base, sh, (0, y + 20 * (1 - k)), k)


# ---------------------------------------------------------------- Medine silüeti
def _palm(d, x, y, h, col):
    s = 2
    pts = [((x + math.sin(i / 10 * 1.2) * 18) * s, (y - h * i / 10) * s) for i in range(11)]
    d.line(pts, fill=col, width=14 * s // 2 * 2 // 2 + 8)
    tx, ty = pts[-1][0] / s, pts[-1][1] / s
    for a in range(8):
        ang = math.radians(-170 + a * 24)
        L = 95 + 20 * (a % 2)
        pts2 = []
        for j in range(9):
            u = j / 8
            px = tx + math.cos(ang) * L * u
            py = ty + math.sin(ang) * L * u * 0.55 + (u ** 2) * 55
            pts2.append((px * s, py * s))
        d.line(pts2, fill=col, width=16)


@lambda f: f()
def MEDINA():
    """Düz damlı kerpiç evler ve hurma ağaçları (img, pencereler)."""
    rng = random.Random(5)
    img, d = hi(W, 560)
    col = R.SIL + (255,)
    _palm(d, 120, 470, 330, col)
    _palm(d, 940, 470, 380, col)
    _palm(d, 720, 470, 260, col)
    wins = []
    x = -20
    while x < W:
        w = rng.randint(150, 240)
        h = rng.randint(150, 260)
        top = 560 - h
        d.rectangle([x * 2, top * 2, (x + w) * 2, 1120], fill=col)
        d.rectangle([(x - 6) * 2, top * 2, (x + w + 6) * 2, (top + 12) * 2], fill=col)
        for _ in range(rng.randint(1, 2)):
            wx = x + rng.randint(24, max(30, w - 50))
            wy = top + rng.randint(40, max(50, h - 90))
            wins.append((wx, wy, rng.random() < 0.6))
        x += w + rng.randint(-10, 10)
    return lo(img), wins


def draw_medina(base, t=0.0, lit=1.0, y=1360):
    img, wins = MEDINA
    paste(base, img, (0, y))
    g = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for wx, wy, on in wins:
        a = int(255 * lit) if on else 0
        col = (255, 196, 92, a) if on else (20, 28, 60, 255)
        gd.rounded_rectangle([wx, wy, wx + 22, wy + 30], radius=10, fill=col)
    base.alpha_composite(g, (0, y))
    if lit > 0:
        gl = g.filter(ImageFilter.GaussianBlur(10))
        base.alpha_composite(gl, (0, y))


def walker(base, x, t, y=1880, col=(30, 40, 82)):
    img, d = hi(120, 260)
    c = col + (255,)
    k = 1.25
    step = math.sin(t * 5) * 8
    yy, cx = 250, 60
    d.ellipse([(cx - 15 * k) * 2, (yy - 150 * k) * 2, (cx + 15 * k) * 2, (yy - 120 * k) * 2], fill=c)
    d.polygon([((cx - 26 * k) * 2, (yy - 40 * k) * 2), ((cx - 16 * k) * 2, (yy - 116 * k) * 2),
               ((cx + 16 * k) * 2, (yy - 116 * k) * 2), ((cx + 26 * k) * 2, (yy - 40 * k) * 2)], fill=c)
    d.line([(cx * 2, (yy - 44 * k) * 2), ((cx - 10 * k + step) * 2, yy * 2)], fill=c, width=int(13 * k))
    d.line([(cx * 2, (yy - 44 * k) * 2), ((cx + 10 * k - step) * 2, yy * 2)], fill=c, width=int(13 * k))
    paste(base, lo(img), (x - 60, y - 260))


# ---------------------------------------------------------------- ev içi
def interior(t, lit, window=True):
    """Kerpiç ev içi: kandil ışığı `lit` ile ısınır."""
    top = R.lerp_c((10, 16, 40), (70, 46, 34), lit)
    bot = R.lerp_c((18, 26, 60), (116, 76, 46), lit)
    base = R.gradient(top, bot).copy()
    fl = Image.new("RGBA", (W, 520), R.lerp_c((8, 12, 30), (60, 38, 26), lit) + (255,))
    base.alpha_composite(fl, (0, H - 520))
    if window:
        img, d = hi(240, 360)
        d.rounded_rectangle([0, 0, 480, 720], radius=0, fill=(0, 0, 0, 0))
        d.pieslice([0, 0, 480, 480], 180, 360, fill=(14, 22, 58, 255))
        d.rectangle([0, 240, 480, 720], fill=(14, 22, 58, 255))
        win = lo(img)
        st = R.stars_layer().crop((700, 400, 940, 760))
        mask = win.split()[3]
        win.paste(st, (0, 0), Image.composite(st.split()[3], Image.new("L", st.size, 0), mask))
        paste(base, win, (780, 520))
        R.draw_crescent(base, 905, 640, 34, 0.42, (14, 22, 58), glow=0.0)
        fr, fd = hi(260, 380)
        fd.arc([8, 8, 512, 512], 180, 360, fill=R.lerp_c((40, 48, 90), (150, 104, 70), lit) + (255,), width=18)
        fd.line([(8, 260), (8, 752)], fill=R.lerp_c((40, 48, 90), (150, 104, 70), lit) + (255,), width=18)
        fd.line([(512, 260), (512, 752)], fill=R.lerp_c((40, 48, 90), (150, 104, 70), lit) + (255,), width=18)
        fd.line([(8, 752), (512, 752)], fill=R.lerp_c((40, 48, 90), (150, 104, 70), lit) + (255,), width=18)
        paste(base, lo(fr), (770, 510))
    return base


def lamp(base, cx, cy, flame, t, scale=1.0):
    """Kil kandil. flame: 0 sönük, 1 tam yanıyor."""
    s = scale
    if flame > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r = 420 * s * (0.9 + 0.1 * math.sin(t * 9))
        ImageDraw.Draw(g).ellipse([cx - r, cy - 60 * s - r, cx + r, cy - 60 * s + r],
                                  fill=(255, 176, 80, int(80 * flame)))
        base.alpha_composite(g.filter(ImageFilter.GaussianBlur(110 * s)))
    w, h = int(300 * s), int(300 * s)
    img, d = hi(w, h)
    S = 2 * s
    # gövde
    d.ellipse([40 * S, 170 * S, 230 * S, 250 * S], fill=(112, 68, 38, 255))
    d.polygon([(200 * S, 195 * S), (285 * S, 180 * S), (290 * S, 198 * S), (210 * S, 225 * S)], fill=(112, 68, 38, 255))
    d.ellipse([90 * S, 178 * S, 170 * S, 200 * S], fill=(96, 60, 32, 255))
    d.arc([10 * S, 175 * S, 80 * S, 235 * S], 90, 270, fill=(112, 68, 38, 255), width=int(12 * S))
    d.ellipse([50 * S, 168 * S, 220 * S, 200 * S], outline=GOLD + (230,), width=int(5 * S))
    if flame > 0:
        fl = flame * (1 + 0.08 * math.sin(t * 13) + 0.05 * math.sin(t * 7.3))
        fx, fy = 282 * S, 180 * S
        fh, fw = 70 * S * fl, 20 * S * fl
        d.polygon([(fx - fw, fy), (fx + math.sin(t * 6) * 6 * S, fy - fh), (fx + fw, fy)], fill=GOLD_L + (255,))
        d.ellipse([fx - fw, fy - fw * 1.1, fx + fw, fy + fw * 0.9], fill=GOLD_L + (255,))
        d.ellipse([fx - fw * 0.45, fy - fw * 0.8, fx + fw * 0.45, fy + fw * 0.4], fill=(255, 250, 230, 255))
    paste(base, lo(img), (cx - w / 2, cy - h / 2))


def smoke(base, cx, cy, t0, t):
    """Kandil söndükten sonra yükselen ince duman."""
    dt = t - t0
    if not 0 < dt < 3.0:
        return
    img, d = hi(200, 400)
    pts = []
    for i in range(30):
        yy = 390 - i * 12 * min(1, dt / 1.2)
        xx = 100 + math.sin(i * 0.4 + t * 2.5) * (6 + i * 0.8)
        pts.append((xx * 2, yy * 2))
    d.line(pts, fill=(220, 225, 240, int(120 * (1 - dt / 3.0))), width=7, joint="curve")
    paste(base, lo(img).filter(ImageFilter.GaussianBlur(2)), (cx - 100, cy - 400))


def sofra(base, lit):
    img, d = hi(720, 220)
    cl = R.lerp_c((30, 38, 74), (176, 120, 66), lit)
    d.ellipse([0, 60, 1440, 420], fill=cl + (255,))
    d.ellipse([40, 80, 1400, 380], outline=R.lerp_c((50, 60, 100), (210, 160, 90), lit) + (255,), width=6)
    # iki kâse
    for bx in (420, 980):
        d.chord([bx - 120, 60, bx + 120, 300], 0, 180, fill=R.lerp_c((40, 50, 90), (205, 150, 80), lit) + (255,))
        d.ellipse([bx - 120, 150, bx + 120, 200], fill=R.lerp_c((30, 38, 70), (150, 96, 52), lit) + (255,))
    paste(base, lo(img), (180, 1440))


def children(base, lit):
    """Battaniye altında uyuyan iki çocuk (yalnızca örtü şekli)."""
    img, d = hi(620, 220)
    bl = R.lerp_c((36, 46, 90), (120, 82, 60), lit)
    pil = R.lerp_c((60, 70, 120), (200, 170, 130), lit)
    d.rounded_rectangle([20, 260, 1220, 420], radius=60, fill=R.lerp_c((26, 32, 66), (90, 60, 40), lit) + (255,))
    for x0 in (60, 640):
        d.ellipse([x0, 190, x0 + 160, 290], fill=pil + (255,))
        d.chord([x0 + 120, 120, x0 + 560, 420], 180, 360, fill=bl + (255,))
        d.rectangle([x0 + 120, 268, x0 + 560, 300], fill=bl + (255,))
    paste(base, lo(img), (230, 1430))


def jug(base, cx, cy, a=1.0):
    """Su testisi."""
    img, d = hi(240, 340)
    c = (180, 120, 70, 255)
    d.ellipse([40, 200, 440, 640], fill=c)
    d.rounded_rectangle([170, 60, 310, 260], radius=20, fill=c)
    d.ellipse([140, 40, 340, 100], fill=(140, 90, 50, 255))
    d.arc([300, 120, 470, 420], 270, 90, fill=c, width=26)
    d.arc([80, 260, 400, 600], 200, 260, fill=(230, 190, 130, 180), width=14)
    paste(base, lo(img), (cx - 120, cy - 170), a)


# ---------------------------------------------------------------- sahneler
def night(t, warm=0.0):
    base = R.sky([(R.NIGHT, 1.0 - warm), (R.SUNSET, warm)]) if warm else R.NIGHT.copy()
    paste(base, R.stars_layer(), a=1 - warm)
    R.draw_twinkles(base, t, 1 - warm)
    return base


def s_intro(t, d):
    k = ease(t / d)
    base = night(t, warm=lerp(0.55, 0.0, k))
    R.draw_crescent(base, 820, 700, 60, 0.42, R.NIGHT, glow=0.0, a=k)
    draw_medina(base, t, lit=k)
    draw_pill(base, ease(t / 0.4))
    R.draw_headline(base, "MEDİNE'DE", "BİR AKŞAM…", t, 0.05)
    tm = lt("misafir", 0) - 0.6
    if t > tm:
        x = lerp(-80, 420, ease((t - tm) / 2.4))
        walker(base, x, t)
    caption(base, "Aç bir misafir geldi.", t, lt("aç", 0), y=900)
    return base


def s_ask(t, d):
    base = night(t)
    R.draw_crescent(base, 880, 1180, 50, 0.42, R.NIGHT, glow=0.0)
    draw_medina(base, t)
    draw_pill(base)
    t_q = lt("Bu", 1)
    jk = ease((t - 0.3) / 0.5) * (1 - ease((t - t_q + 0.2) / 0.4))
    if jk > 0:
        jug(base, 540, 1020, jk)
    caption(base, "Evlerde sudan başka\nbir şey yoktu.", t, lt("sudan", 1), t_out=t_q - 0.2, y=330)
    caption(base, "“Bu gece onu\nkim ağırlar?”", t, t_q, y=330, f=R.font(R.F_SERIF_I, 70))
    t_b = lt("Ben", 1)
    caption(base, "“Ben ağırlarım,\nyâ Resûlallah.”", t, t_b, y=620, col=GOLD_L, f=R.font(R.F_SERIF_I, 70))
    caption(base, "Ensar'dan Ebû Talha", t, t_b + 0.4, y=860, f=R.font(R.F_INTER_SB, 40), col=(225, 228, 240))
    return base


def s_home(t, d):
    base = interior(t, 1.0)
    lamp(base, 300, 1060, 1.0, t, 0.8)
    children(base, 1.0)
    draw_pill(base)
    caption(base, "Evde yalnızca çocuklara\nyetecek kadar yemek vardı.", t, 0.1, t_out=lt("Hanımı", 2) - 0.1)
    caption(base, "Çocuklar oyalanıp\nuyutuldu…", t, lt("Hanımı", 2))
    return base


def s_dark(t, d):
    t_off = lt("söndürdü", 3)
    lit = 1 - ease((t - t_off) / 0.35)
    base = interior(t, lit)
    sofra(base, lit)
    lamp(base, 540, 1350, lit, t, 0.9)
    smoke(base, 540 + 127 * 0.9 - 4, 1350 - 7 * 0.9, t_off + 0.2, t)
    if lit < 1:
        base.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 18, int(110 * (1 - lit)))))
    draw_pill(base)
    caption(base, "Kandili düzeltiyormuş gibi\nkalktı… ve söndürdü.", t, lt("kandili", 3) - 0.2,
            t_out=lt("Karanlıkta", 3) - 0.1)
    caption(base, "Karanlıkta yiyormuş gibi yaptılar;\nmisafir doyuncaya kadar.", t, lt("Karanlıkta", 3),
            t_out=lt("O", 3) - 0.1, f=R.font(R.F_SERIF_I, 52))
    caption(base, "O gece aç yattılar.", t, lt("O", 3), y=380, col=GOLD_L, f=R.font(R.F_SERIF_I, 72))
    return base


def dawn(t, k=1.0):
    base = R.sky([(R.NIGHT, 1 - k * 0.8), (R.DAWN, k * 0.8)])
    paste(base, R.stars_layer(), a=1 - k)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([540 - 420, 1500 - 300, 540 + 420, 1500 + 300], fill=(255, 200, 120, int(120 * k)))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    draw_medina(base, t, lit=1 - k * 0.7)
    return base


def s_hadis(t, d):
    base = dawn(t, ease(t / d) * 0.6 + 0.2)
    draw_pill(base)
    R.draw_card(base, ("BUHÂRÎ, MENÂKIBÜ'L-ENSÂR 10  ·  MÜSLİM, EŞRİBE 172",
                       "ضَحِكَ اللّٰهُ اللَّيْلَةَ أَوْ عَجِبَ مِنْ فَعَالِكُمَا",
                       "“Allah, bu gece misafirinize yaptığınızdan hoşnut oldu.”"), t, 0.0)
    return base


def s_ayet(t, d):
    base = dawn(t, 0.85)
    draw_pill(base)
    R.draw_card(base, ("HAŞR SÛRESİ, 9",
                       "وَيُؤْثِرُونَ عَلَىٰ أَنْفُسِهِمْ وَلَوْ كَانَ بِهِمْ خَصَاصَةٌ",
                       "“Kendileri ihtiyaç içinde olsalar bile, onları kendilerine tercih ederler.”"), t, 0.0)
    return base


def s_end(t, d):
    k = ease((t - 0.2) / 1.0)
    base = interior(t, lerp(0.25, 1.0, k), window=False)
    lamp(base, 540, 1080, k, t, 1.5)
    R.draw_headline(base, "BAZEN BİR KANDİLİ SÖNDÜRMEK", "BİR KALBİ AYDINLATIR", t, 0.0)
    e = ease((t - (VOICE_END - STARTS[6]) - 0.1) / 0.6)
    lg = R.logo_img(120)
    paste(base, lg, ((W - 120) / 2, 1540), e)
    h = R.label("@birduraktv", 40, GOLD)
    paste(base, h, ((W - h.width) / 2, 1680), e)
    return base


R.SCENES = [s_intro, s_ask, s_home, s_dark, s_hadis, s_ayet, s_end]
R.OUT, R.HERE, R.PREVIEW = OUT, HERE, PREVIEW


def append_comment():
    xf = 0.4
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT), "-i", str(YORUM), "-filter_complex",
                    f"[0:v][1:v]xfade=transition=fade:duration={xf}:offset={TOTAL - xf},format=yuv420p[v];"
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
