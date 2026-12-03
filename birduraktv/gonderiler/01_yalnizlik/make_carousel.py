#!/usr/bin/env python3
"""Birdurak tv — Karusel #01: "İnsan en çok ne zaman yalnızlaşır?"
8 görsel, 1080x1350 (Instagram 4:5). Reels #01'in çizim araçlarını kullanır.
Kullanım: python3 make_carousel.py
"""
import importlib.util
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
REELS = HERE.parents[1] / "reels"
sys.argv = [sys.argv[0], "--preview"]
_spec = importlib.util.spec_from_file_location("reel01", REELS / "01_allah_neden_geciktirir" / "make_reel.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

W, H = 1080, 1350
GOLD, GOLD_L, WHITE, SIL, SIL2 = R.GOLD, R.GOLD_L, R.WHITE, R.SIL, R.SIL2
TOTAL = 8
PILL = "İNSAN EN ÇOK NE ZAMAN YALNIZLAŞIR?"
BG = R.gradient(R.NAVY_D, R.NAVY_L, h=H)


def background():
    base = BG.copy()
    base.alpha_composite(R.stars_layer().crop((0, 0, W, H)))
    R.draw_twinkles(base, 1.3)
    return base


def pill(base):
    p = R.pill(PILL)
    base.alpha_composite(p, ((W - p.width) // 2, 56))


def footer(base, n):
    lg = R.logo_img(64)
    base.alpha_composite(lg, (56, H - 100))
    tag = R.label("@birduraktv", 30, WHITE)
    base.alpha_composite(tag, (56 + 76, H - 100 + (64 - tag.height) // 2 + 3))
    pg = R.label(f"{n}/{TOTAL}", 30, GOLD)
    base.alpha_composite(pg, (W - 56 - pg.width, H - 100 + (64 - pg.height) // 2 + 3))


def heading(base, num, l1, l2, y=150):
    if num:
        f = R.font(R.F_INTER_XB, 40)
        d = ImageDraw.Draw(base)
        d.ellipse([W / 2 - 34, y, W / 2 + 34, y + 68], outline=GOLD, width=4)
        d.text((W / 2 - R.text_w(f, num) / 2 - f.getbbox(num)[0], y + 11), num, font=f, fill=GOLD)
        y += 80
    img = R.headline(l1, l2, 64)
    base.alpha_composite(img, (0, y))
    return y + img.height - 30


def note(base, text, y, col=(225, 222, 210)):
    f = R.font(R.F_SERIF_I, 40)
    d = ImageDraw.Draw(base)
    for ln in R.wrap(f, text, W - 180):
        d.text(((W - R.text_w(f, ln)) / 2, y), ln, font=f, fill=col)
        y += 52
    return y


def card(base, src, ar, tr, y):
    c = R.card(src, ar, tr)
    base.alpha_composite(c, ((W - c.width) // 2, y))
    return y + c.height


def glow(base, cx, cy, r, col=(52, 74, 150), a=110):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.4)))


def hill_with_figure(base, top, fx=560, raised=True, tree=True, scale=1.0):
    img, d = hi_canvas(H - top)
    s = 2
    P = lambda x, y: (x * s, (y - top) * s)
    pts = [P(0, top + 70)] + [P(x, top + 40 + 22 * math.sin(x / 120 + 1)) for x in range(0, W + 30, 30)] + [P(W, H), P(0, H)]
    d.polygon(pts, fill=SIL2 + (255,))
    d.ellipse([*P(-500, top + 150), *P(1600, top + 1100)], fill=SIL + (255,))
    gy = top + 160
    if tree:
        d.polygon([P(170, gy + 40), P(235, gy + 40), P(222, gy - 120), P(275, gy - 260), P(252, gy - 268),
                   P(200, gy - 150), P(140, gy - 240), P(120, gy - 228), P(186, gy - 110)], fill=SIL + (255,))
        rnd = random.Random(11)
        for _ in range(70):
            x, y, r = rnd.gauss(210, 90), rnd.gauss(gy - 290, 40), rnd.uniform(24, 44)
            d.ellipse([*P(x - r, y - r), *P(x + r, y + r)], fill=SIL + (255,))
        rnd = random.Random(5)
        for _ in range(26):
            x, y = rnd.gauss(210, 90), rnd.gauss(gy - 290, 40)
            d.ellipse([*P(x - 7, y - 4), *P(x + 7, y + 4)], fill=GOLD + (210,))
    k = scale
    py = gy - 6
    d.ellipse([*P(fx - 20 * k, py - 92 * k), *P(fx + 20 * k, py - 52 * k)], fill=SIL + (255,))
    d.polygon([P(fx - 26 * k, py - 50 * k), P(fx + 22 * k, py - 50 * k), P(fx + 40 * k, py), P(fx - 44 * k, py)],
              fill=SIL + (255,))
    if raised:
        d.line([P(fx + 14 * k, py - 44 * k), P(fx + 50 * k, py - 62 * k), P(fx + 58 * k, py - 92 * k)],
               fill=SIL + (255,), width=int(13 * k * s), joint="curve")
        d.ellipse([*P(fx + 49 * k, py - 106 * k), *P(fx + 67 * k, py - 82 * k)], fill=SIL + (255,))
    base.alpha_composite(R.lo(img), (0, top))


def hi_canvas(h):
    img = Image.new("RGBA", (W * 2, h * 2), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def person(d, x, y, k, col, s=2):
    d.ellipse([(x - 16 * k) * s, (y - 120 * k) * s, (x + 16 * k) * s, (y - 88 * k) * s], fill=col)
    d.rounded_rectangle([(x - 24 * k) * s, (y - 84 * k) * s, (x + 24 * k) * s, y * s], radius=int(18 * k * s), fill=col)


# ---------------------------------------------------------------- slaytlar
def s1():
    b = background()
    glow(b, 560, 330, 300)
    R.draw_crescent(b, 560, 330, 110, 0.42, R.NIGHT, glow=0.0)
    f = R.font(R.F_INTER_XB, 100)
    d = ImageDraw.Draw(b)
    y = 520
    for s, col in (("İNSAN EN ÇOK", WHITE), ("NE ZAMAN", WHITE), ("YALNIZLAŞIR?", GOLD)):
        d.text(((W - R.text_w(f, s)) / 2 - f.getbbox(s)[0], y), s, font=f, fill=col)
        y += 118
    hill_with_figure(b, 1010, fx=560, raised=False, tree=False, scale=1.3)
    sw = R.label("Ayet ve hadislerle bir durak  →", 32, GOLD_L)
    b.alpha_composite(sw, ((W - sw.width) // 2, 900))
    footer(b, 1)
    return b


def s2():
    b = background()
    pill(b)
    y = heading(b, "1", "ALLAH'I ANMAKTAN", "UZAKLAŞTIĞINDA")
    y = card(b, "TÂHÂ SÛRESİ, 124", "وَمَنْ أَعْرَضَ عَنْ ذِكْرِي فَإِنَّ لَهُ مَعِيشَةً ضَنْكًا",
             "“Kim de beni anmaktan yüz çevirirse, onun için dar ve sıkıntılı bir hayat vardır.”", y + 10)
    note(b, "Her şey yerinde olsa bile kalp daralır. İlk yalnızlık, insanın Rabbinden uzaklaşmasıdır.", y + 40)
    # kararmış pencereler
    img, d = hi_canvas(260)
    for i, x in enumerate(range(150, 950, 160)):
        d.rounded_rectangle([x * 2, 40 * 2, (x + 90) * 2, 150 * 2], radius=16, fill=(30, 40, 80, 255))
        d.line([((x + 45) * 2, 80), ((x + 45) * 2, 300)], fill=(18, 26, 60, 255), width=10)
        d.line([(x * 2, 190), ((x + 90) * 2, 190)], fill=(18, 26, 60, 255), width=10)
    b.alpha_composite(R.lo(img), (0, 1060))
    footer(b, 2)
    return b


def s3():
    b = background()
    pill(b)
    y = heading(b, "2", "KALABALIĞIN İÇİNDE,", "KALBİ BOŞKEN")
    y = card(b, "RA'D SÛRESİ, 28", "أَلَا بِذِكْرِ اللّٰهِ تَطْمَئِنُّ الْقُلُوبُ",
             "“Bilesiniz ki kalpler ancak Allah'ı anmakla huzur bulur.”", y + 10)
    note(b, "Yalnızlık, etrafımızdaki insanların azlığı değil; kalbimizdeki boşluktur.", y + 40)
    img, d = hi_canvas(300)
    rnd = random.Random(3)
    xs = [110, 200, 290, 380, 700, 790, 880, 970, 160, 250, 830, 920]
    for i, x in enumerate(xs):
        k = rnd.uniform(0.85, 1.05) * (0.8 if i >= 8 else 1)
        person(d, x, 240 - (36 if i >= 8 else 0), k * 1.3, (44, 58, 108, 255))
    person(d, 540, 240, 1.45, (12, 18, 44, 255))
    b.alpha_composite(R.lo(img), (0, 980))
    footer(b, 3)
    return b


def s4():
    b = background()
    pill(b)
    y = heading(b, "3", "HERKES GERİ", "DÖNDÜĞÜNDE")
    y = card(b, "BUHÂRÎ, RİKÂK 42  ·  MÜSLİM, ZÜHD 5", "يَتْبَعُ الْمَيِّتَ ثَلَاثَةٌ فَيَرْجِعُ اثْنَانِ وَيَبْقَى وَاحِدٌ",
             "“Ölüyü üç şey takip eder: ailesi, malı ve ameli. İkisi döner, biri kalır: ameli.”", y + 10)
    note(b, "Kabirde insanın yanında kalan tek dost, yaptığı salih amellerdir.", y + 40)
    img, d = hi_canvas(300)
    for i in range(9):
        f = i / 8
        x, yy, sc = 540 + math.sin(f * 3) * 30, 280 - f * 230, 1.4 - f
        a = int(220 * (1 - f * 0.6))
        ox = -9 * sc if i % 2 else 9 * sc
        d.ellipse([(x + ox - 7 * sc) * 2, (yy - 12 * sc) * 2, (x + ox + 7 * sc) * 2, (yy + 12 * sc) * 2], fill=GOLD + (a,))
    d.rounded_rectangle([470 * 2, 0, 610 * 2, 30 * 2], radius=14, fill=(40, 52, 96, 255))
    b.alpha_composite(R.lo(img), (0, 990))
    footer(b, 4)
    return b


def s5():
    b = background()
    pill(b)
    y = heading(b, "4", "HESAP GÜNÜ,", "TEK BAŞINA")
    y = card(b, "MERYEM SÛRESİ, 95", "وَكُلُّهُمْ آتِيهِ يَوْمَ الْقِيَامَةِ فَرْدًا",
             "“Onların her biri kıyamet günü O'na tek başına gelecektir.”", y + 10)
    note(b, "O gün ne aile ne dost yardım edebilir. Yanımızda yalnızca kalbimiz ve amelimiz olacak.", y + 40)
    img, d = hi_canvas(300)
    d.rectangle([0, 200 * 2, W * 2, 300 * 2], fill=SIL + (255,))
    d.line([(0, 400), (W * 2, 400)], fill=(60, 74, 130, 255), width=4)
    person(d, 540, 200, 0.7, SIL + (255,))
    b.alpha_composite(R.lo(img), (0, 1000))
    footer(b, 5)
    return b


def s6():
    b = background()
    pill(b)
    glow(b, 540, 1050, 260, GOLD, 60)
    y = heading(b, "", "AMA MÜMİN", "ASLA YALNIZ DEĞİLDİR", y=150)
    y = card(b, "BAKARA SÛRESİ, 186", "وَإِذَا سَأَلَكَ عِبَادِي عَنِّي فَإِنِّي قَرِيبٌ",
             "“Kullarım sana beni sorarlarsa, bilsinler ki ben onlara çok yakınım.”", y + 10)
    note(b, "“Biz ona şah damarından daha yakınız.” (Kâf, 16)", y + 40, GOLD_L)
    R.draw_crescent(b, 820, 980, 60, 0.42, R.NIGHT, glow=0.0)
    hill_with_figure(b, 1040, fx=560, raised=True, tree=False)
    footer(b, 6)
    return b


def s7():
    b = background()
    pill(b)
    y = heading(b, "", "YALNIZ KALDIĞINDA", "YAKUP (A.S.) GİBİ SÖYLE", y=150)
    y = card(b, "YÛSUF SÛRESİ, 86", "إِنَّمَا أَشْكُو بَثِّي وَحُزْنِي إِلَى اللّٰهِ",
             "“Ben derdimi ve hüznümü yalnız Allah'a açarım.”", y + 10)
    note(b, "Yunus (a.s.) da karanlıklar içinde Rabbine seslendi ve Allah onu kurtardı. (Enbiyâ, 87–88)", y + 40)
    lt, off = R.lantern(10)
    b.alpha_composite(lt, (W // 2 - lt.width // 2, 950 - off))
    footer(b, 7)
    return b


def s8():
    b = background()
    glow(b, 540, 360, 280)
    R.draw_crescent(b, 560, 330, 90, 0.42, R.NIGHT, glow=0.0)
    y = heading(b, "", "YALNIZ HİSSETTİĞİNDE", "BİR DURAK VER", y=500)
    items = ["Allah'ı an, kalbin sükûn bulsun.", "Secdeye kapan; en yakın olduğun an.",
             "Derdini insanlardan önce O'na aç.", "Bir dostunu ara, hâlini sor."]
    f = R.font(R.F_INTER_SB, 40)
    d = ImageDraw.Draw(b)
    yy = y + 40
    for it in items:
        d.ellipse([150, yy + 14, 166, yy + 30], fill=GOLD)
        d.text((190, yy), it, font=f, fill=WHITE)
        yy += 70
    cta = R.label("Kaydet  ·  Yalnız hisseden birine gönder", 32, GOLD_L)
    b.alpha_composite(cta, ((W - cta.width) // 2, yy + 40))
    footer(b, 8)
    return b


if __name__ == "__main__":
    slides = [s1, s2, s3, s4, s5, s6, s7, s8]
    ims = []
    for i, fn in enumerate(slides, 1):
        im = fn()
        im.alpha_composite(R.vignette().resize((W, H)))
        im = im.convert("RGB")
        im.save(HERE / f"{i:02d}.jpg", quality=95)
        ims.append(im)
    sheet = Image.new("RGB", (4 * 270, 2 * 338))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((270, 338)), ((i % 4) * 270, (i // 4) * 338))
    sheet.save(HERE / "onizleme.jpg", quality=85)
    print("Hazır")
