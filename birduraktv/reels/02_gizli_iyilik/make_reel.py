#!/usr/bin/env python3
"""Birdurak tv — Reels #02: "Herkesin bilmediği bir iyilik" (Zeynelâbidîn'in gizli sadakası)

1080x1920, 30 fps, ~60 sn. #01'in çizim araçlarını (../01_.../make_reel.py) kullanır.
Kullanım:  python3 make_reel.py [çıktı.mp4] [--preview]
"""
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
_argv = sys.argv[:]
sys.argv = [sys.argv[0], "--preview"]
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location(
    "reel01", HERE.parent / "01_allah_neden_geciktirir" / "make_reel.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
sys.argv = _argv

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PREVIEW = "--preview" in sys.argv
OUT = Path(args[0]) if args else HERE / "birduraktv_02_gizli_iyilik.mp4"

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D

# ---------------------------------------------------------------- zamanlama
R.TEMPO = 1.0
R.VOICES = [HERE / "voice" / f"{i}.mp3" for i in range(7)]
VLEN = [R.clip_len(v) for v in R.VOICES]
DUR = [R.VOICE_DELAY + l + 0.45 for l in VLEN]
DUR[-1] += R.END_HOLD
STARTS = [0.0]
for d_ in DUR[:-1]:
    STARTS.append(STARTS[-1] + d_)
R.DUR, R.STARTS, R.TOTAL = DUR, STARTS, STARTS[-1] + DUR[-1]
at = R.at

PILL = "HERKESİN BİLMEDİĞİ BİR İYİLİK"


def draw_pill(base, a=1.0):
    p = R.pill(PILL)
    paste(base, p, ((W - p.width) / 2, 150), a)


# ---------------------------------------------------------------- çizimler
GROUND = 1430
WALL = (30, 42, 86)
WALL_D = (22, 32, 70)
WOOD = (104, 70, 40)
SACK = (200, 162, 102)
SACK_D = (150, 115, 66)
HOUSES = [(40, 330, 380), (390, 300, 300), (710, 330, 430)]  # x, genişlik, yükseklik


def sack(d, cx, by, s, k=1.0):
    """Ayakta duran un çuvalı. by: taban y, k: ölçek."""
    w, h = 70 * k, 92 * k
    d.rounded_rectangle([(cx - w / 2) * s, (by - h) * s, (cx + w / 2) * s, by * s], radius=int(24 * k * s),
                        fill=SACK + (255,))
    d.polygon([((cx - 16 * k) * s, (by - h + 4) * s), ((cx + 16 * k) * s, (by - h + 4) * s),
               ((cx + 24 * k) * s, (by - h - 22 * k) * s), ((cx - 24 * k) * s, (by - h - 22 * k) * s)],
              fill=SACK + (255,))
    d.rectangle([(cx - 18 * k) * s, (by - h - 2 * k) * s, (cx + 18 * k) * s, (by - h + 8 * k) * s], fill=SACK_D + (255,))
    d.line([((cx - 22 * k) * s, (by - h * 0.45) * s), ((cx + 22 * k) * s, (by - h * 0.45) * s)],
           fill=SACK_D + (200,), width=int(4 * k * s))


def street(t, sacks=(1, 1, 1), door_open=(0, 0, 0), lit=(1, 1, 1), day=0.0):
    """Medine sokağı: düz damlı kerpiç evler, kemerli kapılar."""
    img, d = hi(W, H - 900)
    s = 2
    oy = 900
    P = lambda x, y: (x * s, (y - oy) * s)
    # zemin
    d.rectangle([*P(0, GROUND), *P(W, H)], fill=R.SIL + (255,))
    d.rectangle([*P(0, GROUND), *P(W, GROUND + 70)], fill=(24, 34, 72, 255))
    rs = random.Random(9)
    for _ in range(60):
        sx, sy = rs.uniform(0, W), rs.uniform(GROUND + 8, GROUND + 64)
        rw = rs.uniform(14, 34)
        d.ellipse([*P(sx - rw, sy - 5), *P(sx + rw, sy + 5)], fill=(32, 44, 88, 255))
    for i, (x, w, h) in enumerate(HOUSES):
        top = GROUND - h
        wall = R.lerp_c(WALL, (120, 100, 110), day * 0.5)
        d.rectangle([*P(x, top), *P(x + w, GROUND)], fill=wall + (255,))
        d.rectangle([*P(x - 8, top - 18), *P(x + w + 8, top)], fill=R.lerp_c(WALL_D, (90, 76, 90), day * 0.5) + (255,))
        # kapı
        dc, dw, dh = x + w / 2, 96, 180
        d.rounded_rectangle([*P(dc - dw / 2 - 10, GROUND - dh - 10), *P(dc + dw / 2 + 10, GROUND)], radius=48 * s,
                            fill=R.lerp_c(WALL_D, (90, 76, 90), day * 0.5) + (255,))
        d.rounded_rectangle([*P(dc - dw / 2, GROUND - dh), *P(dc + dw / 2, GROUND)], radius=46 * s,
                            fill=(255, 214, 140, 255))  # içerideki ışık
        op = door_open[i]
        if op < 0.98:
            pw = dw * (1 - op)
            d.rounded_rectangle([*P(dc - dw / 2, GROUND - dh), *P(dc - dw / 2 + pw, GROUND)],
                                radius=int(min(46, pw / 2) * s), fill=WOOD + (255,))
            if pw > 30:
                d.ellipse([*P(dc - dw / 2 + pw - 22, GROUND - 92), *P(dc - dw / 2 + pw - 12, GROUND - 82)],
                          fill=GOLD + (255,))
        # pencereler
        L = lit[i]
        wc = R.lerp_c((40, 50, 92), GOLD, L)
        for wx in (x + 50, x + w - 50 - 56):
            d.rounded_rectangle([*P(wx, top + 70), *P(wx + 56, top + 140)], radius=10 * s, fill=wc + (255,))
            d.line([P(wx + 28, top + 70), P(wx + 28, top + 140)], fill=wall + (255,), width=5 * s)
            d.line([P(wx, top + 105), P(wx + 56, top + 105)], fill=wall + (255,), width=5 * s)
        # çuval
        if sacks[i] > 0.01:
            sl = Image.new("RGBA", img.size, (0, 0, 0, 0))
            sack(ImageDraw.Draw(sl), dc + dw / 2 + 52, GROUND - oy + 4 + 20 * (1 - sacks[i]), s, 0.9)
            img.alpha_composite(R.with_alpha(sl, sacks[i]))
    out = lo(img)
    return out, oy


def scene_bg(t, star_a=1.0):
    base = R.NIGHT.copy()
    paste(base, R.stars_layer(), a=star_a)
    R.draw_twinkles(base, t, star_a)
    return base


def scene0(t, d):
    """Gece, Medine sokağı. Kapıların önünde tek tek çuvallar belirir."""
    base = scene_bg(t)
    R.draw_crescent(base, 840, 760, 56, 0.42, R.NIGHT)
    tt = [at(3.0), at(3.9), at(4.6)]
    sk = [ease((t - x) / 0.6) for x in tt]
    st, oy = street(t, sacks=sk, lit=(0.25, 0.25, 0.25))
    paste(base, st, (0, oy))
    draw_pill(base, ease((t - 0.2) / 0.6))
    R.draw_headline(base, "MEDİNE'DE, HER GECE...", "", t, 0.3, at(2.3))
    R.draw_headline(base, "KAPILARIN ÖNÜNE", "SESSİZCE BİR ÇUVAL", t, at(2.4))
    return base


def scene1(t, d):
    """Sabah: kapılar açılır, çuval bulunur."""
    k = ease(t / 3.0)
    base = R.sky([(R.NIGHT, 0), (R.DAWN, k * 0.85)])
    paste(base, R.stars_layer(), a=1 - k)
    sun_y = lerp(1500, 1180, ease(t / 5))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([700 - 240, sun_y - 240, 700 + 240, sun_y + 240], fill=(255, 210, 120, int(110 * k)))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    op = [ease((t - at(3.4) - i * 0.35) / 0.8) for i in range(3)]
    st, oy = street(t, sacks=(1, 1, 1), door_open=op, lit=(0.6, 0.6, 0.6), day=k)
    paste(base, st, (0, oy))
    draw_pill(base)
    R.draw_headline(base, "KİMİN GETİRDİĞİNİ", "KİMSE BİLMEZDİ", t, 0.1, at(2.4))
    R.draw_headline(base, "SABAH KAPIYI AÇAN", "ALLAH'A ŞÜKREDERDİ", t, at(2.56))
    return base


def scene2(t, d):
    """Yıllar geçer… ve bir gün çuvallar gelmez olur."""
    base = scene_bg(t)
    R.draw_crescent(base, 840, 760, 56, lerp(0.42, 0.25, ease(t / d)), R.NIGHT)
    gone = ease((t - at(3.9)) / 0.9)
    dim = [1 - ease((t - at(4.3) - i * 0.3) / 0.8) * 0.75 for i in range(3)]
    st, oy = street(t, sacks=(1 - gone,) * 3, lit=[0.25 * x for x in dim])
    paste(base, st, (0, oy))
    draw_pill(base)
    R.draw_headline(base, "YILLAR", "BÖYLE GEÇTİ", t, 0.1, at(2.2))
    R.draw_headline(base, "SONRA BİR GÜN...", "ÇUVALLAR GELMEZ OLDU", t, at(2.5))
    return base


def footprint(d, x, y, sc, s, a, left):
    r1, r2 = 9 * sc, 15 * sc
    ox = -12 * sc if left else 12 * sc
    d.ellipse([(x + ox - r1) * s, (y - r2) * s, (x + ox + r1) * s, (y + r2) * s], fill=GOLD + (int(220 * a),))
    d.ellipse([(x + ox - r1 * 0.8) * s, (y - r2 - 18 * sc) * s, (x + ox + r1 * 0.8) * s, (y - r2 - 4 * sc) * s],
              fill=GOLD + (int(220 * a),))


def scene3(t, d):
    """Gece yolunda ufka uzanan altın ayak izleri; yolun sonunda bir çuval."""
    base = scene_bg(t)
    R.draw_crescent(base, 820, 720, 60, 0.42, R.NIGHT)
    R.draw_skyline(base, 0.7)
    img, dd = hi(W, 700)
    s = 2
    oy = 1220
    # yol (perspektif)
    dd.polygon([(0, 700 * s), (W * s, 700 * s), (600 * s, 120 * s), (480 * s, 120 * s)], fill=(20, 30, 66, 255))
    n = 18
    prog = ease(t / (d * 0.9))
    for i in range(n):
        f = i / (n - 1)               # 0 yakın, 1 uzak
        a = clamp((prog * (n + 2) - i) / 2)
        if a <= 0:
            continue
        y = lerp(660, 160, f ** 0.8)
        sc = lerp(2.3, 0.45, f ** 0.8)
        x = 540 + math.sin(f * 4) * lerp(90, 15, f)
        footprint(dd, x, y, sc, s, a * lerp(1, 0.6, f), i % 2 == 0)
    sack(dd, 560, 130, s, 0.55 * clamp(prog * 2))
    paste(base, lo(img), (0, oy))
    draw_pill(base)
    R.draw_headline(base, "HZ. HÜSEYİN'İN OĞLU", "ZEYNELÂBİDÎN", t, 0.2, at(4.4))
    R.draw_headline(base, "SIRTINDAKİ İZLER...", "YILLARCA TAŞINAN ÇUVALLAR", t, at(4.6))
    return base


@lru_cache(None)
def counter_img(n):
    f = R.font(R.F_INTER_XB, 220)
    s = str(n)
    img = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
    ImageDraw.Draw(img).text(((W - R.text_w(f, s)) / 2 - f.getbbox(s)[0], 10), s, font=f, fill=GOLD)
    return img


def scene4(t, d):
    """Yaklaşık 100 aile: 100 pencere tek tek yanar."""
    base = scene_bg(t, 0.7)
    p = ease((t - at(1.4)) / 2.2)
    n = int(round(100 * p))
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse([540 - 300, 640 - 200, 540 + 300, 640 + 200], fill=GOLD + (int(45 * p),))
    base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(90)))
    paste(base, counter_img(n), (0, 500), ease(t / 0.5))
    lb = R.label("AİLENİN GEÇİMİ", 48, WHITE)
    paste(base, lb, ((W - lb.width) / 2, 790), ease((t - 0.3) / 0.6))
    img, dd = hi(W, 560)
    s = 2
    cell, gap = 62, 22
    x0 = (W - (10 * cell + 9 * gap)) / 2
    order = list(range(100))
    random.Random(2).shuffle(order)
    rank = {c: i for i, c in enumerate(order)}
    for c in range(100):
        r_, q = divmod(c, 10)
        x, y = x0 + q * (cell + gap), 20 + r_ * (cell * 0.62 + 14)
        on = rank[c] < n
        col = GOLD if on else (36, 48, 92)
        dd.rounded_rectangle([x * s, y * s, (x + cell) * s, (y + cell * 0.62) * s], radius=8 * s, fill=col + (255,))
    paste(base, lo(img), (0, 900), ease((t - 0.2) / 0.6))
    q = R.label("kimseye söylemeden...", 44, GOLD_L)
    paste(base, q, ((W - q.width) / 2, 1470), ease((t - at(3.2)) / 0.6))
    draw_pill(base)
    R.draw_headline(base, "YAKLAŞIK", "", t, 0.1)
    return base


def scene5(t, d):
    """Hadis kartı; altta tek bir kapı ve önünde çuval."""
    base = scene_bg(t)
    R.draw_crescent(base, 540, 900, 90, 0.42, R.NIGHT, glow=0.3)
    st, oy = street(t, sacks=(0, 1, 0), lit=(0.15, 0.9, 0.15))
    paste(base, st, (0, oy))
    draw_pill(base)
    R.draw_card(base, ("BUHÂRÎ, ZEKÂT 16  ·  MÜSLİM, ZEKÂT 91",
                       "أَخْفَى حَتَّى لَا تَعْلَمَ شِمَالُهُ مَا تُنْفِقُ يَمِينُهُ",
                       "“…Sağ elinin verdiğini sol eli bilmeyecek kadar gizli sadaka veren kişi.”"),
                t, 0.05)
    return base


def scene6(t, d):
    """Kapanış: Allah görür. Sonra logo."""
    base = scene_bg(t)
    R.draw_crescent(base, 540, 820, 120, 0.42, R.NIGHT, glow=0.3)
    st, oy = street(t, sacks=(0, 0, 0), lit=(0.5, 0.5, 0.5))
    paste(base, st, (0, oy))
    v_end = at(7.84) + 0.5
    draw_pill(base, 1 - ease((t - v_end) / 0.5))
    R.draw_headline(base, "BAZI İYİLİKLER DUYULMAZ", "AMA ALLAH GÖRÜR", t, 0.1, at(4.3))
    R.draw_headline(base, "BU GECE, SADECE O'NUN", "BİLECEĞİ BİR İYİLİK YAP", t, at(4.5), v_end)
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


R.SCENES = [scene0, scene1, scene2, scene3, scene4, scene5, scene6]
R.OUT = OUT
R.HERE = HERE
R.PREVIEW = PREVIEW

if __name__ == "__main__":
    R.main()
