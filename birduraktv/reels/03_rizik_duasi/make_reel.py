#!/usr/bin/env python3
"""Birdurak tv — Reels #03: "Rızık için dua" (ayet ve hadislerle)

1080x1920, 30 fps, ~58 sn. #01'in çizim araçlarını kullanır.
Kullanım:  python3 make_reel.py [çıktı.mp4] [--preview]
"""
import importlib.util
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
OUT = Path(args[0]) if args else HERE / "birduraktv_03_rizik_duasi.mp4"

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D, SIL, SIL2 = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D, R.SIL, R.SIL2

R.TEMPO = 1.0
R.VOICES = [HERE / "voice" / f"{i}.mp3" for i in range(6)]
VLEN = [R.clip_len(v) for v in R.VOICES]
DUR = [R.VOICE_DELAY + l + 0.45 for l in VLEN]
DUR[-1] += R.END_HOLD + 0.6
STARTS = [0.0]
for d_ in DUR[:-1]:
    STARTS.append(STARTS[-1] + d_)
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, STARTS[-1] + DUR[-1]
at = R.at
PILL = "RIZIK İÇİN DUA"


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


def night(t, a=1.0):
    base = R.NIGHT.copy()
    paste(base, R.stars_layer(), a=a)
    R.draw_twinkles(base, t, a)
    return base


GROUND = 1480


def ground(base, col=SIL, y=GROUND):
    img, d = hi(W, H - y + 40)
    pts = [(0, 40)] + [(x, 30 + 14 * math.sin(x / 90)) for x in range(0, W + 30, 30)] + [(W, H), (0, H)]
    d.polygon([(x * 2, yy * 2) for x, yy in pts], fill=col + (255,))
    paste(base, lo(img), (0, y - 40))


def wheat(base, t, y0=GROUND + 10, n=34, gold=0.6, seed=1, sway=1.0):
    """Başak tarlası: sap + altın başaklar, rüzgârda salınır."""
    img, d = hi(W, 560)
    oy = y0 - 520
    rnd = random.Random(seed)
    col_head = R.lerp_c((120, 100, 60), GOLD, gold)
    col_stem = R.lerp_c((40, 50, 80), (170, 140, 70), gold)
    for i in range(n):
        x = rnd.uniform(-20, W + 20)
        h = rnd.uniform(220, 440)
        ph = rnd.uniform(0, 6.28)
        bend = math.sin(t * 1.1 + ph + x / 200) * 18 * sway
        bx, by = x, y0 - oy
        tx, ty = x + bend, by - h
        d.line([(bx * 2, by * 2), ((bx + bend * 0.4) * 2, (by - h * 0.55) * 2), (tx * 2, ty * 2)],
               fill=col_stem + (255,), width=5, joint="curve")
        for k in range(7):
            gx = tx + bend * 0.03 * k
            gy = ty + k * 13
            for side in (-1, 1):
                d.ellipse([(gx + side * 7 - 6) * 2, (gy - 9) * 2, (gx + side * 7 + 6) * 2, (gy + 9) * 2],
                          fill=col_head + (255,))
        d.ellipse([(tx - 5) * 2, (ty - 22) * 2, (tx + 5) * 2, (ty - 2) * 2], fill=col_head + (255,))
    paste(base, lo(img), (0, oy))


def bird(d, x, y, sc, flap, col):
    wy = -18 * sc * flap
    d.line([((x - 30 * sc) * 2, (y + wy) * 2), ((x - 12 * sc) * 2, (y - 4 * sc) * 2), (x * 2, y * 2),
            ((x + 12 * sc) * 2, (y - 4 * sc) * 2), ((x + 30 * sc) * 2, (y + wy) * 2)],
           fill=col, width=int(7 * sc), joint="curve")


# ---------------------------------------------------------------- sahneler
def scene0(t, d):
    base = night(t)
    R.draw_crescent(base, 800, 820, 70, 0.42, R.NIGHT)
    wheat(base, t, gold=0.35)
    ground(base)
    draw_pill(base, ease((t - 0.2) / 0.6))
    R.draw_headline(base, "RIZIK KAYGISI", "KALBİNİ DARALTIYORSA...", t, 0.3, at(3.1))
    R.draw_headline(base, "BU DURAK,", "SENİN İÇİN", t, at(3.3))
    return base


def scene1(t, d):
    """Hûd 6 — tane taşıyan karıncalar."""
    base = night(t)
    R.draw_crescent(base, 860, 800, 50, 0.42, R.NIGHT)
    ground(base, SIL, 1300)
    img, dd = hi(W, 220)
    for i in range(9):
        x = (i * 140 + t * 70) % (W + 200) - 100
        y = 110 + 6 * math.sin(i)
        leg = math.sin(t * 12 + i) * 5
        col = (88, 100, 150, 255)
        for bx, r in ((x - 26, 11), (x - 6, 8), (x + 14, 10)):
            dd.ellipse([(bx - r) * 2, (y - r * 0.8) * 2, (bx + r) * 2, (y + r * 0.8) * 2], fill=col)
        for lx in (x - 12, x - 2, x + 8):
            dd.line([(lx * 2, y * 2), ((lx - 5 + leg) * 2, (y + 16) * 2)], fill=col, width=4)
        dd.ellipse([(x + 14) * 2, (y - 38) * 2, (x + 36) * 2, (y - 20) * 2], fill=GOLD + (255,))
        dd.line([((x + 18) * 2, (y - 6) * 2), ((x + 24) * 2, (y - 24) * 2)], fill=col, width=4)
    paste(base, lo(img), (0, 1175))
    hint = R.label("en küçüğünden en büyüğüne...", 40, GOLD_L)
    paste(base, hint, ((W - hint.width) / 2, 1100), ease((t - at(4.7)) / 0.7))
    draw_pill(base)
    R.draw_card(base, ("HÛD SÛRESİ, 6", "وَمَا مِنْ دَابَّةٍ فِي الْأَرْضِ إِلَّا عَلَى اللّٰهِ رِزْقُهَا",
                       "“Yeryüzünde yürüyen hiçbir canlı yoktur ki rızkı Allah'a ait olmasın.”"), t, 0.05)
    return base


def scene2(t, d):
    """Tirmizî — kuşlar sabah aç çıkar, akşam tok döner."""
    k = ease((t - at(7.9)) / 1.4)
    base = R.sky([(R.NIGHT, 0), (R.DAWN, k * 0.7)])
    paste(base, R.stars_layer(), a=1 - k)
    R.draw_twinkles(base, t, 1 - k)
    # ağaç ve yuva (sağda)
    img, dd = hi(W, 900)
    oy = 1000
    dd.polygon([(880 * 2, 900 * 2), (960 * 2, 900 * 2), (930 * 2, 300 * 2), (905 * 2, 300 * 2)], fill=SIL + (255,))
    dd.line([(915 * 2, 420 * 2), (760 * 2, 330 * 2)], fill=SIL + (255,), width=22)
    dd.ellipse([(730 * 2), (300 * 2), (820 * 2), (345 * 2)], fill=(120, 86, 40, 255))
    rnd = random.Random(4)
    for _ in range(40):
        x, y, r = rnd.gauss(910, 90), rnd.gauss(260, 60), rnd.uniform(30, 55)
        dd.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=SIL + (255,))
    paste(base, lo(img), (0, oy))
    ground(base)
    # kuş sürüsü: yuvadan çıkıp ufka uçar, sonra döner
    col = R.lerp_c((235, 230, 215), (40, 40, 60), k) + (255,)
    img, dd = hi(W, 900)
    oy2 = 700
    for i in range(7):
        p = clamp((t - 0.4 - i * 0.25) / 6.0)
        if p <= 0:
            continue
        x = lerp(780, -80, p) + (i % 3) * 40
        y = lerp(620, 200 + (i % 4) * 60, p) + math.sin(t * 2 + i) * 10
        bird(dd, x, y, 1.7 - 0.2 * (i % 3), math.sin(t * 9 + i * 1.7), col)
    paste(base, lo(img), (0, oy2))
    draw_pill(base)
    R.draw_card(base, ("TİRMİZÎ, ZÜHD 33  ·  İBN MÂCE, ZÜHD 14", "تَغْدُو خِمَاصًا وَتَرُوحُ بِطَانًا",
                       "“Allah'a gereği gibi tevekkül etseydiniz, kuşları rızıklandırdığı gibi sizi de "
                       "rızıklandırırdı. Sabah aç çıkar, akşam tok dönerler.”"), t, 0.05)
    return base


def scene3(t, d):
    """Talâk 2–3 — duvarda bir kapı açılır, ummadık yerden ışık ve taneler."""
    base = night(t)
    op = ease((t - at(5.1)) / 1.4)
    img, dd = hi(W, 900)
    oy = 900
    dd.rectangle([0, 160 * 2, W * 2, 900 * 2], fill=(26, 36, 76, 255))
    for row in range(8):
        for c in range(9):
            x = c * 130 + (65 if row % 2 else 0) - 40
            y = 170 + row * 70
            dd.rectangle([x * 2, y * 2, (x + 122) * 2, (y + 62) * 2], fill=(30, 42, 86, 255))
    cx, top, bot, dw = 540, 330, 640, 220
    dd.rounded_rectangle([(cx - dw / 2) * 2, top * 2, (cx + dw / 2) * 2, bot * 2], radius=110 * 2,
                         fill=(255, 220, 150, 255))
    pw = dw / 2 * (1 - op)
    dd.rectangle([(cx - dw / 2) * 2, (top + 60) * 2, (cx - dw / 2 + pw) * 2, bot * 2], fill=(104, 70, 40, 255))
    dd.rectangle([(cx + dw / 2 - pw) * 2, (top + 60) * 2, (cx + dw / 2) * 2, bot * 2], fill=(104, 70, 40, 255))
    if op < 0.95:
        dd.pieslice([(cx - dw / 2) * 2, top * 2, (cx + dw / 2) * 2, (top + 220) * 2], 180, 360,
                    fill=(104, 70, 40, int(255 * (1 - op))))
    base.alpha_composite(lo(img), (0, oy))
    if op > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        gd.polygon([(cx - 100, oy + 640), (cx + 100, oy + 640), (cx + 420, H), (cx - 420, H)],
                   fill=(255, 220, 150, int(90 * op)))
        gd.ellipse([cx - 260, oy + 280, cx + 260, oy + 760], fill=GOLD + (int(70 * op),))
        base.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    # ummadık yerden: yukarıdan süzülen altın taneler
    q = clamp((t - at(7.2)) / 2.0)
    if q > 0:
        dd2 = ImageDraw.Draw(base)
        rnd = random.Random(8)
        for i in range(40):
            x = rnd.uniform(80, W - 80)
            sp = rnd.uniform(160, 300)
            y = 700 + ((t - at(7.2)) * sp + rnd.uniform(0, 600)) % 800
            r = rnd.uniform(4, 8)
            dd2.ellipse([x - r, y - r * 1.5, x + r, y + r * 1.5], fill=GOLD_L + (int(220 * q),))
    draw_pill(base)
    R.draw_card(base, ("TALÂK SÛRESİ, 2–3", "وَيَرْزُقْهُ مِنْ حَيْثُ لَا يَحْتَسِبُ",
                       "“Kim Allah'tan sakınırsa, Allah ona bir çıkış yolu açar ve onu hiç ummadığı "
                       "yerden rızıklandırır.”"), t, 0.05)
    return base


def scene4(t, d):
    """İbn Mâce — sabah duası; şafakta altın başak tarlası."""
    k = ease(t / 4.0)
    base = R.sky([(R.NIGHT, 0), (R.DAWN, k)])
    paste(base, R.stars_layer(), a=1 - k)
    sy = lerp(1600, 1380, ease(t / 5))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([540 - 320, sy - 320, 540 + 320, sy + 320], fill=(255, 210, 120, int(120 * k)))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    img, dd = hi(300, 300)
    dd.ellipse([20, 20, 580, 580], fill=(255, 222, 150, 255))
    paste(base, lo(img), (540 - 150, sy - 150))
    wheat(base, t, gold=lerp(0.4, 1.0, k), n=40, seed=3)
    ground(base, R.lerp_c(SIL, (60, 44, 40), k))
    labels = [("Faydalı ilim", at(5.5)), ("Temiz rızık", at(6.8)), ("Kabul olunmuş amel", at(8.4))]
    for i, (txt, t0) in enumerate(labels):
        lb = R.label(txt, 46, WHITE)
        e = ease((t - t0) / 0.6)
        paste(base, lb, ((W - lb.width) / 2, 760 + i * 80 + 20 * (1 - e)), e)
    draw_pill(base)
    R.draw_card(base, ("İBN MÂCE, İKÂMETÜ'S-SALÂT 32",
                       "اللّٰهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا وَرِزْقًا طَيِّبًا وَعَمَلًا مُتَقَبَّلًا",
                       "Peygamberimizin sabah namazından sonra okuduğu dua"), t, 0.05)
    return base


def scene5(t, d):
    """Mâide 114 — kapanış duası; sonra logo."""
    base = night(t)
    R.draw_crescent(base, 540, 900, 120, 0.42, R.NIGHT, glow=0.3)
    wheat(base, t, gold=0.5, seed=5)
    ground(base)
    v_end = at(8.64) + 0.6
    draw_pill(base, 1 - ease((t - v_end) / 0.5))
    R.draw_headline(base, "SEN DE BU GECE,", "GÖNÜLDEN SÖYLE", t, 0.1, at(2.9))
    R.draw_card(base, ("MÂİDE SÛRESİ, 114", "وَارْزُقْنَا وَأَنْتَ خَيْرُ الرَّازِقِينَ",
                       "“Bizi rızıklandır; Sen rızık verenlerin en hayırlısısın.”"), t, at(3.1), v_end)
    e = ease((t - v_end) / 0.8)
    if e > 0:
        base.alpha_composite(Image.new("RGBA", (W, H), NAVY_D + (int(170 * e),)))
        sz = int(lerp(440, 520, e))
        paste(base, R.logo_img(sz), ((W - sz) / 2, 620 - (sz - 520) / 2), e)
        h1 = R.label("@birduraktv", 52, GOLD)
        paste(base, h1, ((W - h1.width) / 2, 1190 + 20 * (1 - e)), e)
        h2 = R.label("Her gün bir durak.", 40, WHITE)
        paste(base, h2, ((W - h2.width) / 2, 1270 + 20 * (1 - e)), ease((t - v_end - 0.4) / 0.8))
    return base


R.SCENES = [scene0, scene1, scene2, scene3, scene4, scene5]
R.OUT, R.HERE, R.PREVIEW = OUT, HERE, PREVIEW

if __name__ == "__main__":
    R.main()
