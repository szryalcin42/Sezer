#!/usr/bin/env python3
"""Video 1 için alternatif Reels kapakları (1080x1920).

B: Gece telefonu · C: Anket kartı · D: Yüzleşme (ikiye bölünmüş)
Önemli içerik profil ızgarasında görünen orta alanda (y 240–1680).
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import make_video as mv

HERE = Path(__file__).resolve().parent
AB = str(HERE.parent / "logo/fonts/ArchivoBlack-Regular.ttf")
DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LOGO = Image.open(HERE.parent / "logo/final/haklikim_profil_sade.png").convert("RGB")
W, H, S = 1080, 1920, mv.S
YEL, INK, RED, WHITE = (253, 208, 4), (18, 18, 18), (214, 30, 30), (255, 255, 255)


def F(size, path=AB):
    return ImageFont.truetype(path, int(size * S))


class C:
    def __init__(self, bg):
        self.img = Image.new("RGB", (W * S, H * S), bg)
        self.p = mv.Pen(self.img)
        self.d = self.p.d

    def text(self, x, y, s, size, fill, anchor="ma", path=AB, stroke=0, sc=INK):
        self.d.text((x * S, y * S), s, font=F(size, path), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * S), stroke_fill=sc)

    def fit(self, s, maxw, start, path=AB):
        size = start
        while self.d.textlength(s, font=F(size, path)) / S > maxw:
            size -= 2
        return size

    def logo(self, cx, y, size=210, ring=WHITE):
        lg = LOGO.resize((size * S, size * S), Image.LANCZOS)
        m = Image.new("L", (size * S * 2, size * S * 2), 0)
        ImageDraw.Draw(m).ellipse((0, 0, size * S * 2, size * S * 2), fill=255)
        self.p.ell(cx, y + size / 2, size / 2 + 8, fill=ring)
        self.img.paste(lg, (int((cx - size / 2) * S), int(y * S)), m.resize(lg.size, Image.LANCZOS))

    def shadow(self, box, r, off=(14, 18), blur=14, alpha=110):
        m = Image.new("L", self.img.size, 0)
        x0, y0, x1, y1 = box
        ImageDraw.Draw(m).rounded_rectangle([(x0 + off[0]) * S, (y0 + off[1]) * S, (x1 + off[0]) * S,
                                             (y1 + off[1]) * S], int(r * S), fill=alpha)
        self.img.paste(INK, (0, 0, *self.img.size), m.filter(ImageFilter.GaussianBlur(blur * S)))

    def stamp(self, cx, cy, s, size, fg, bg, angle):
        f = F(size)
        tw = self.d.textlength(s, font=f)
        pad = 34 * S
        lay = Image.new("RGBA", (int(tw + pad * 2), int(size * S * 1.5)), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((0, 0, lay.width - 1, lay.height - 1), 26 * S, fill=bg + (255,),
                             outline=INK + (255,), width=8 * S)
        dl.text((lay.width / 2, lay.height / 2 + 4 * S), s, font=f, fill=fg, anchor="mm")
        lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.paste(lay, (int(cx * S - lay.width / 2), int(cy * S - lay.height / 2)), lay)

    def save(self, name):
        out = self.img.resize((W, H), Image.LANCZOS)
        out.save(HERE / name)
        return out


# ---------------------------------------------------------------- B · Gece telefonu
def cover_night():
    c = C(INK)
    p = c.p
    for k in range(9, 0, -1):
        p.ell(540, 1130, 140 + k * 55, fill=mv.mix(INK, (60, 80, 200), 0.05 * (10 - k)))
    rng = random.Random(5)
    for _ in range(40):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        p.ell(x, y, rng.uniform(1.5, 3.5), fill=mv.mix(INK, WHITE, rng.uniform(0.2, 0.7)))
    c.logo(540, 220, 190)
    c.text(540, 445, "EŞİNİN TELEFONUNU", c.fit("EŞİNİN TELEFONUNU", 920, 84), WHITE)
    c.text(540, 545, "KARIŞTIRMAK", c.fit("KARIŞTIRMAK", 920, 120), YEL)
    # telefon
    cx, cy, w, h = 540, 1150, 430, 800
    c.shadow((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 70, (0, 30), 30, 160)
    scr = mv.phone(p, cx, cy, w, h, screen=(22, 30, 72))
    x0, y0, x1, y1 = scr
    for k in range(6):
        p.rect((x0, y0 + k * 90, x1, y0 + (k + 1) * 90 + 40), 0, fill=mv.mix((22, 30, 72), (70, 60, 140), k / 6))
    p.rect((x0, y0, x1, y1), 40, outline=None)
    c.text(cx, y0 + 70, "Salı, 3 Aralık", 26, (200, 205, 235), path=DJ)
    c.text(cx, y0 + 105, "02:47", 104, WHITE)
    notes = [("Bilinmeyen", "Uyudun mu?"), ("Bilinmeyen", "Görüşelim mi?"), ("Bilinmeyen", "Kimseye söyleme")]
    ny = y0 + 290
    for who, msg in notes:
        p.rect((x0 + 16, ny, x1 - 16, ny + 104), 26, fill=(236, 238, 245))
        p.rect((x0 + 34, ny + 24, x0 + 90, ny + 80), 14, fill=(52, 199, 89))
        c.text(x0 + 108, ny + 22, who, 22, (110, 110, 120), "la", DJB)
        c.text(x0 + 108, ny + 54, msg, 26, INK, "la", DJ)
        ny += 122
    # titreşim çizgileri
    for side in (-1, 1):
        for r in (60, 100):
            p.arc(cx + side * (w / 2 + 30), cy - 220, r, 300 if side > 0 else 120, 60 if side > 0 else 240, YEL, 9)
    c.stamp(700, 1500, "SUÇ MU?", 120, RED, WHITE, 8)
    p.rect((240, 1755, 840, 1845), 45, fill=YEL)
    c.text(540, 1800, "SEN KARAR VER!", 44, INK, "mm")
    return c.save("kapak_01_B_gece.png")


# ---------------------------------------------------------------- C · Anket kartı
def cover_poll():
    c = C(YEL)
    p = c.p
    for yy in range(0, H, 34):
        for xx in range(0, W, 34):
            off = 17 if (yy // 34) % 2 else 0
            p.ell(xx + off, yy, 4, fill=(240, 192, 0))
    c.logo(540, 200, 190, INK)
    box = (80, 470, 1000, 1470)
    c.shadow(box, 56, (16, 22), 4, 255)
    p.rect(box, 56, fill=WHITE, outline=INK, width=8)
    # kart başlığı
    p.ell(150, 545, 34, fill=YEL, outline=INK, width=4)
    c.text(150, 545, "H?", 24, INK, "mm")
    c.text(200, 528, "haklikim", 30, INK, "la", DJB)
    p.rect(760, 515, 930, 575) if False else p.rect((760, 515, 930, 575), 30, fill=RED)
    c.text(845, 545, "ANKET", 28, WHITE, "mm")
    p.line([(120, 615), (960, 615)], (230, 230, 230), 4)
    lines = ["Eşinin telefonunu", "karıştırmak", "SUÇ MU?"]
    y = 660
    for i, ln in enumerate(lines):
        size = c.fit(ln, 820, 92 if i < 2 else 150)
        c.text(540, y, ln, size, RED if i == 2 else INK)
        y += size + (18 if i < 1 else 26)
    # seçenekler
    opts = [("A", "Evet, suç", RED, WHITE), ("B", "Hayır, hakkı", INK, WHITE)]
    oy = 1140
    for lab, txt, col, fg in opts:
        p.rect((130, oy, 950, oy + 120), 60, fill=WHITE, outline=col, width=8)
        p.ell(205, oy + 60, 42, fill=col)
        c.text(205, oy + 60, lab, 46, fg, "mm")
        c.text(275, oy + 60, txt, 50, INK, "lm")
        oy += 150
    # dokunan el (basit işaret parmağı)
    hx, hy = 870, 1290
    p.rect((hx - 34, hy, hx + 34, hy + 150), 30, fill=mv.SKIN, outline=INK, width=5)
    p.rect((hx - 70, hy + 90, hx + 60, hy + 230), 46, fill=mv.SKIN, outline=INK, width=5)
    for k in range(3):
        p.arc(hx, hy - 10, 30 + k * 24, 210, 330, INK, 5)
    # kadın karakter kartın altından bakıyor
    mv.woman(p, 230, 1640, 0.3, "nervous", shirt=RED)
    mv.phone(p, 360, 1660, 90, 170, screen=(170, 200, 255))
    p.line([(300, 1700), (350, 1700)], mv.SKIN, 34)
    p.rect((520, 1745, 980, 1835), 45, fill=INK)
    c.text(750, 1790, "SEN KARAR VER!", 40, YEL, "mm")
    return c.save("kapak_01_C_anket.png")


# ---------------------------------------------------------------- D · Yüzleşme
def cover_split():
    c = C(RED)
    p = c.p
    zig = [(560, 0)]
    for i in range(1, 13):
        zig.append((560 + (40 if i % 2 else -40), i * 160))
    p.poly([(W, 0)] + [(x + 14, y) for x, y in zig] + [(W, H)], fill=INK)
    p.line(zig, YEL, 22)
    c.logo(540, 210, 190, YEL)
    # karakterler
    mv.woman(p, 280, 1300, 0.4, "nervous", shirt=WHITE)
    mv.man_up(p, 810, 1300, 0.4)
    # kadının elinde telefon
    p.line([(230, 1420), (170, 1380)], mv.SKIN, 38)
    for k in range(4, 0, -1):
        p.ell(150, 1320, 40 + k * 22, fill=mv.mix(RED, (255, 230, 120), 0.12 * (5 - k)))
    mv.phone(p, 150, 1320, 88, 160, screen=(255, 240, 170))
    # kızgın çizgiler
    for i in range(3):
        ang = -2.2 + i * 0.45
        p.line([(810 + 150 * math.cos(ang), 1180 + 150 * math.sin(ang)),
                (810 + 205 * math.cos(ang), 1180 + 205 * math.sin(ang))], YEL, 10)
    # başlık
    c.text(540, 440, "EŞİNİN TELEFONUNU", c.fit("EŞİNİN TELEFONUNU", 940, 84), WHITE, stroke=5)
    c.text(540, 540, "KARIŞTIRMAK", c.fit("KARIŞTIRMAK", 940, 122), WHITE, stroke=6)
    c.stamp(540, 790, "SUÇ MU?", 140, RED, YEL, -4)
    # taraf etiketleri
    p.rect((50, 1640, 500, 1740), 50, fill=WHITE, outline=INK, width=6)
    c.text(275, 1690, "A · HAKKI", 48, RED, "mm")
    p.rect((600, 1640, 1030, 1740), 50, fill=YEL, outline=INK, width=6)
    c.text(815, 1690, "B · SUÇ", 48, INK, "mm")
    c.text(540, 1810, "SEN KARAR VER!", 44, WHITE, "mm", stroke=5)
    return c.save("kapak_01_D_yuzlesme.png")


if __name__ == "__main__":
    outs = [cover_night(), cover_poll(), cover_split()]
    names = ["B · Gece telefonu", "C · Anket kartı", "D · Yüzleşme"]
    sh = Image.new("RGB", (3 * 520 + 40, 960 + 90), (244, 244, 246))
    d = ImageDraw.Draw(sh)
    for i, (im, n) in enumerate(zip(outs, names)):
        x = 20 + i * 520
        sh.paste(im.resize((480, 853), Image.LANCZOS), (x, 20))
        # ızgarada görünen alan
        d.rectangle((x, 20 + int(240 * 853 / 1920), x + 479, 20 + int(1680 * 853 / 1920)), outline=(0, 160, 255), width=3)
        d.text((x, 895), n, font=ImageFont.truetype(AB, 30), fill=INK)
    d.text((20, 945), "Mavi çerçeve: profil ızgarasında görünen alan", font=ImageFont.truetype(DJ, 24), fill=(90, 90, 98))
    sh.save(HERE / "kapak_secenekler.png")
    print("tamam")
