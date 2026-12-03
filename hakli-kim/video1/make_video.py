#!/usr/bin/env python3
"""HAKLI KİM? — Video 1: "Eşinin telefonunu karıştırmak suç mu?"

9:16 dikey reel. Sahneler PIL ile 2x çözünürlükte çizilip küçültülür
(yumuşak kenarlar), ffmpeg ile MP4'e çevrilir. voice/<n>.mp3 varsa
sahne süreleri dış sese göre uzar.

Kullanım:  python3 make_video.py [çıktı.mp4]      (tam video)
           python3 make_video.py --preview DIR    (sahne başına önizleme)
"""
import math
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
HERE = Path(__file__).resolve().parent
OUT = HERE / "hakli_kim_01_telefon.mp4"

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

RED = (255, 59, 47)
BLUE = (39, 71, 255)
YEL = (255, 212, 0)
INK = (18, 18, 18)
WHITE = (255, 255, 255)
NIGHT = (17, 22, 58)
NIGHT2 = (30, 38, 92)
SKIN = (241, 194, 160)
SKIN_LIT = (255, 226, 200)
SKIN_SH = (214, 160, 125)
HAIR_W = (92, 50, 34)
HAIR_M = (38, 30, 30)

_fc = {}


def F(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, size * S)
    return _fc[k]


# ---------------------------------------------------------------- senaryo
# (varsayılan süre, tür, dış ses metni)
SCENES = [
    (3.6, "hook", "Eşinin telefonunu karıştırmak... suç mu?"),
    (8.0, "night", "Ayşe, kocasının telefonuna gece yarısı gelen mesajları merak etti. "
                   "O uyurken şifreyi girdi ve mesajları okudu."),
    (4.5, "morning", "Sabah kocası fark etti. Ve ortalık karıştı."),
    (8.0, "red", "Bir taraf diyor ki: Evlilikte gizli saklı olmaz. "
                 "Saklayacak bir şeyin yoksa, neden kızıyorsun?"),
    (8.0, "blue", "Öbür taraf diyor ki: Evlenmek, özel alanı ortadan kaldırmaz. "
                  "Güvenmiyorsan konuşursun, gizlice bakmazsın."),
    (6.0, "fact", "Üstelik izinsiz telefon karıştırmak, eşin bile olsa suç sayılabiliyor."),
    (6.5, "cta", "Sen hangi taraftasın? Yorumlara yaz. Bunu konuşman gereken kişiye de gönder."),
]
VOICE_DIR = HERE / "voice"
VOICE_DELAY = 0.3


def clip_len(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(r.stdout.strip())


VOICES = {}
for i in range(len(SCENES)):
    vp = VOICE_DIR / f"{i}.mp3"
    if vp.exists():
        VOICES[i] = vp
        need = VOICE_DELAY + clip_len(vp) + (1.6 if i == len(SCENES) - 1 else 0.45)
        if need > SCENES[i][0]:
            SCENES[i] = (round(need, 2),) + SCENES[i][1:]

STARTS, _t = [], 0.0
for s in SCENES:
    STARTS.append(_t)
    _t += s[0]
TOTAL = _t
NFRAMES = int(TOTAL * FPS)


# ---------------------------------------------------------------- yardımcılar
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    """0→1 hafif taşmalı (overshoot) giriş."""
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def mix(c1, c2, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))


class Pen:
    """1080x1920 koordinatlarıyla çizer, S katı çözünürlükte uygular."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    @staticmethod
    def _b(box):
        return [v * S for v in box]

    def ell(self, cx, cy, rx, ry=None, fill=None, outline=None, width=0):
        ry = rx if ry is None else ry
        self.d.ellipse(self._b((cx - rx, cy - ry, cx + rx, cy + ry)), fill=fill,
                       outline=outline, width=int(width * S))

    def rect(self, box, r=0, fill=None, outline=None, width=0):
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0:
            return
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        self.d.rounded_rectangle(self._b(box), int(r * S), fill=fill, outline=outline,
                                 width=int(width * S))

    def poly(self, pts, fill=None, outline=None, width=0):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline,
                       width=int(width * S))

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(width * S),
                    joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.ell(x, y, width / 2, fill=fill)

    def arc(self, cx, cy, r, a0, a1, fill, width):
        self.d.arc(self._b((cx - r, cy - r, cx + r, cy + r)), a0, a1, fill=fill,
                   width=int(width * S))

    def chord(self, cx, cy, rx, ry, a0, a1, fill):
        self.d.chord(self._b((cx - rx, cy - ry, cx + rx, cy + ry)), a0, a1, fill=fill)

    def tlen(self, s, f):
        return self.d.textlength(s, font=f) / S

    def text(self, x, y, s, f, fill, anchor="la"):
        self.d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)


def wrap(p, text, f, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        cand = (cur + " " + w_).strip()
        if p.tlen(cand, f) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = cand
    lines.append(cur)
    return lines


def text_lines(p, lines, f, x, y, col, bg, st, delay=0.0, step=0.12, lh=None, center=False):
    """Satır satır yukarı kayarak beliren metin. Son y'yi döndürür."""
    lh = lh or int(f.size / S * 1.28)
    for i, ln in enumerate(lines):
        a = ease((st - delay - i * step) / 0.45)
        if a > 0:
            xx = W / 2 if center else x
            p.text(xx, y + (1 - a) * 36, ln, f, mix(bg, col, a), anchor="ma" if center else "la")
        y += lh
    return y


def caption(p, st, title, body, bg, col=WHITE, sub=None):
    y = 250
    if sub:
        a = ease(st / 0.35)
        f = F(34)
        tw = p.tlen(sub, f)
        p.rect((80, y, 80 + tw + 48, y + 62), 31, fill=mix(bg, col, a))
        p.text(104, y + 12, sub, f, mix(col, bg, a))
        y += 92
    y = text_lines(p, wrap(p, title, F(72), W - 160), F(72), 80, y, col, bg, st, 0.1)
    if body:
        y += 18
        y = text_lines(p, wrap(p, body, F(42, False), W - 160), F(42, False), 80, y,
                       col, bg, st, 0.5, 0.14)
    return y


def logo(p, x, y, scale=1.0):
    f = F(int(30 * scale))
    s = "HAKLI KİM?"
    tw = p.tlen(s, f)
    w, h = tw + 44 * scale, 54 * scale
    p.rect((x - w / 2 - 6, y - 6, x + w / 2 + 6, y + h + 6), h / 2 + 6, fill=WHITE)
    p.rect((x - w / 2, y, x + w / 2, y + h), h / 2, fill=RED)
    p.rect((x, y, x + w / 2, y + h), h / 2, fill=BLUE)
    p.d.rectangle([x * S, y * S, (x + h / 2) * S, (y + h) * S], fill=BLUE)
    p.text(x, y + h / 2, s, f, WHITE, anchor="mm")


# ---------------------------------------------------------------- nesneler
def phone(p, cx, cy, w, h, screen=(40, 48, 70), glow=None):
    if glow:
        for k in range(4, 0, -1):
            p.rect((cx - w / 2 - k * 22, cy - h / 2 - k * 22, cx + w / 2 + k * 22, cy + h / 2 + k * 22),
                   w * 0.2 + k * 22, fill=mix(glow[0], glow[1], 0.12 * (5 - k)))
    p.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), w * 0.16, fill=INK)
    p.rect((cx - w / 2 + 4, cy - h / 2 + 4, cx + w / 2 - 4, cy + h / 2 - 4), w * 0.15,
           outline=(70, 70, 78), width=3)
    m = w * 0.06
    p.rect((cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m), w * 0.11, fill=screen)
    p.rect((cx - w * 0.14, cy - h / 2 + m + 8, cx + w * 0.14, cy - h / 2 + m + 8 + w * 0.06),
           w * 0.03, fill=INK)
    return (cx - w / 2 + m, cy - h / 2 + m, cx + w / 2 - m, cy + h / 2 - m)


def bubbles(p, scr, msgs, st, t0=0.0, gap=0.5, scale=1.0):
    x0, y0, x1, y1 = scr
    y = y0 + 70 * scale
    for i, (txt, me) in enumerate(msgs):
        a = pop((st - t0 - i * gap) / 0.35)
        if a <= 0.01:
            continue
        f = F(int(26 * scale), False)
        tw = p.tlen(txt, f) + 36 * scale
        hh = 56 * scale
        if me:
            bx1 = x1 - 16 * scale
            bx0 = bx1 - tw * a
            col = (52, 199, 89)
        else:
            bx0 = x0 + 16 * scale
            bx1 = bx0 + tw * a
            col = (235, 235, 240)
        p.rect((bx0, y, bx1, y + hh * a), hh / 2.4, fill=col)
        if a > 0.85:
            p.text(bx0 + 18 * scale, y + hh / 2, txt, f, WHITE if me else INK, anchor="lm")
        y += hh + 16 * scale


def zzz(p, x, y, t, col):
    for i in range(3):
        ph = (t * 0.45 + i / 3) % 1.0
        a = math.sin(ph * math.pi)
        p.text(x + ph * 90 + 10 * math.sin(t * 3 + i), y - ph * 170, "z", F(int(34 + 26 * ph)),
               mix(NIGHT2, col, a))


def woman(p, x, y, t, mood="focus", lit=False, shirt=(236, 112, 150)):
    """x,y: boyun dibi. mood: focus | nervous."""
    sk = SKIN_LIT if lit else SKIN
    # arka saç
    p.ell(x, y - 80, 84, 96, fill=HAIR_W)
    p.rect((x - 84, y - 90, x + 84, y + 40), 40, fill=HAIR_W)
    # gövde
    p.rect((x - 105, y + 6, x + 105, y + 290), 70, fill=shirt)
    p.ell(x, y + 18, 34, 18, fill=mix(shirt, INK, 0.15))
    # boyun ve kafa
    p.rect((x - 22, y - 30, x + 22, y + 20), 10, fill=SKIN_SH)
    p.ell(x, y - 88, 70, 76, fill=sk)
    p.ell(x - 70, y - 82, 13, 18, fill=sk)
    # kâkül
    p.chord(x + 6, y - 128, 78, 54, 180, 360, fill=HAIR_W)
    p.poly([(x - 72, y - 128), (x - 40, y - 128), (x - 70, y - 70)], fill=HAIR_W)
    # yüz
    ey = y - 86
    if mood == "focus":
        for dx in (-28, 6):
            p.ell(x + dx, ey + 6, 7, 6, fill=INK)
            p.line([(x + dx - 12, ey - 14), (x + dx + 10, ey - 18)], INK, 4)
        p.line([(x - 16, y - 40), (x - 2, y - 42)], (170, 90, 80), 4)
    else:
        for dx in (-28, 6):
            p.ell(x + dx, ey, 11, 12, fill=WHITE)
            p.ell(x + dx - 3, ey + 2, 6, fill=INK)
            p.line([(x + dx - 12, ey - 26), (x + dx + 10, ey - 22)], INK, 4)
        p.arc(x - 10, y - 30, 16, 200, 340, (170, 90, 80), 4)
        # ter damlası
        dy = (t * 40) % 30
        p.poly([(x + 70, y - 150 + dy), (x + 60, y - 120 + dy), (x + 80, y - 120 + dy)], fill=(120, 200, 255))
        p.ell(x + 70, y - 118 + dy, 10, fill=(120, 200, 255))
    # yanaklar
    p.ell(x - 40, y - 56, 12, 7, fill=(244, 160, 150))
    p.ell(x + 24, y - 56, 12, 7, fill=(244, 160, 150))


def man_lying(p, x, y, t):
    p.ell(x, y, 64, fill=SKIN)
    p.chord(x, y - 8, 66, 58, 180, 360, fill=HAIR_M)
    p.ell(x + 64, y + 4, 12, 16, fill=SKIN)
    for dx in (-26, 16):
        p.arc(x + dx, y + 2, 12, 20, 160, INK, 4)
    p.arc(x - 4, y + 30, 10, 20, 160, (150, 80, 70), 4)


def man_up(p, x, y, t):
    shirt = (70, 110, 160)
    p.rect((x - 110, y + 6, x + 110, y + 300), 70, fill=shirt)
    p.rect((x - 24, y - 30, x + 24, y + 20), 10, fill=SKIN_SH)
    p.ell(x, y - 88, 70, 76, fill=SKIN)
    p.ell(x + 70, y - 82, 13, 18, fill=SKIN)
    p.chord(x, y - 112, 74, 60, 180, 360, fill=HAIR_M)
    p.rect((x - 74, y - 120, x - 52, y - 80), 8, fill=HAIR_M)
    ey = y - 86
    for dx in (-8, 28):
        p.ell(x + dx, ey, 14, 15, fill=WHITE)
        p.ell(x + dx + 2, ey + 2, 7, fill=INK)
    p.line([(x - 24, ey - 30), (x + 6, ey - 20)], INK, 6)
    p.line([(x + 14, ey - 20), (x + 44, ey - 30)], INK, 6)
    p.ell(x + 10, y - 36, 14, 16, fill=(130, 50, 50))


def bedroom(p, t, st, morning):
    wall = (255, 222, 170) if morning else NIGHT
    wall2 = (255, 204, 140) if morning else NIGHT2
    p.rect((0, 0, W, 1560), 0, fill=wall)
    p.rect((0, 1560, W, H), 0, fill=(205, 160, 120) if morning else (12, 15, 40))
    # pencere
    wx0, wy0, wx1, wy1 = 810, 690, 1000, 880
    p.rect((wx0 - 12, wy0 - 12, wx1 + 12, wy1 + 12), 10, fill=(240, 240, 240) if morning else (55, 64, 120))
    p.rect((wx0, wy0, wx1, wy1), 6, fill=(150, 210, 255) if morning else (8, 10, 30))
    if morning:
        p.ell(950, 740, 40, fill=YEL)
    else:
        p.ell(950, 740, 34, fill=(245, 240, 210))
        p.ell(936, 732, 30, fill=(8, 10, 30))
        rng = random.Random(3)
        for _ in range(6):
            sx, sy = rng.uniform(wx0 + 10, wx1 - 10), rng.uniform(wy0 + 10, wy1 - 10)
            tw = 0.5 + 0.5 * math.sin(t * 4 + sx)
            p.ell(sx, sy, 2 + 2 * tw, fill=mix((8, 10, 30), WHITE, tw))
    p.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], (240, 240, 240) if morning else (55, 64, 120), 8)
    # yatak başlığı ve şilte
    head = (150, 95, 70) if morning else (52, 46, 100)
    p.rect((90, 1020, 990, 1330), 40, fill=head)
    p.rect((120, 1050, 960, 1300), 30, fill=mix(head, WHITE, 0.08))
    return wall, wall2


def blanket(p, t, morning, breath=True):
    col = (255, 255, 255) if morning else (110, 124, 200)
    sh = (225, 228, 240) if morning else (88, 100, 175)
    b = 6 * math.sin(t * 2.2) if breath else 0
    p.rect((70, 1330, 1010, 1520), 30, fill=sh)
    pts = [(340, 1330), (380, 1235 - b), (520, 1215 - b), (640, 1235), (1010, 1250), (1010, 1500), (340, 1500)]
    p.poly(pts, fill=col)
    p.rect((340, 1250, 1010, 1500), 30, fill=col)
    p.line([(360, 1400), (1000, 1400)], sh, 6)


def pillow(p, morning):
    p.rect((150, 1200, 420, 1320), 50, fill=(240, 242, 250) if morning else (150, 160, 215))


# ---------------------------------------------------------------- sahneler
def sc_hook(img, p, t, st, dur):
    p.rect((0, 0, W, H), 0, fill=INK)
    a = ease(st / 0.4)
    y = 300
    for i, ln in enumerate(["EŞİNİN TELEFONUNU", "KARIŞTIRMAK"]):
        k = ease((st - i * 0.15) / 0.4)
        p.text(W / 2, y + (1 - k) * 40, ln, F(78), mix(INK, WHITE, k), anchor="ma")
        y += 100
    k = pop((st - 0.6) / 0.4)
    if k > 0:
        f = F(int(150 * max(0.2, k)))
        p.text(W / 2, y + 100, "SUÇ MU?", f, YEL, anchor="mm")
    # titreyen telefon
    sh = 9 * math.sin(t * 70) if (st % 1.2) < 0.5 else 0
    cx, cy = 540 + sh, 1230
    scr = phone(p, cx, cy, 340, 620, screen=(30, 36, 60), glow=(INK, (90, 110, 255)))
    if (st % 1.2) < 0.5:
        for side in (-1, 1):
            for r in (40, 75):
                p.arc(cx + side * 230, cy - 200, r, 300 if side > 0 else 120, 60 if side > 0 else 240, WHITE, 6)
    p.text(cx, scr[1] + 90, "02:47", F(56), WHITE, anchor="ma")
    msgs = [("Yeni mesaj", False), ("Uyudun mu?", False), ("Görüşelim mi?", False)]
    for i, (m, _) in enumerate(msgs):
        k = pop((st - 0.9 - i * 0.45) / 0.3)
        if k <= 0.01:
            continue
        y0 = scr[1] + 200 + i * 108
        p.rect((scr[0] + 14, y0, scr[0] + 14 + (scr[2] - scr[0] - 28) * k, y0 + 90), 20, fill=(235, 235, 240))
        if k > 0.8:
            p.rect((scr[0] + 30, y0 + 22, scr[0] + 76, y0 + 68), 12, fill=(52, 199, 89))
            p.text(scr[0] + 92, y0 + 45, m, F(24), INK, anchor="lm")
    logo(p, 540, 1680)


def sc_night(img, p, t, st, dur):
    wall, _ = bedroom(p, t, st, False)
    pillow(p, False)
    man_lying(p, 290, 1240, t)
    zzz(p, 330, 1160, t, (200, 210, 255))
    # telefon ışığı halesi
    px, py = 640, 1070
    for k in range(5, 0, -1):
        p.ell(px + 40, py - 40, 60 + k * 34, fill=mix(NIGHT, (120, 150, 255), 0.07 * (6 - k)))
    woman(p, 760, 1010, t, "focus", lit=True)
    blanket(p, t, False)
    # kollar + telefon
    p.line([(690, 1110), (650, 1140)], SKIN_LIT, 34)
    p.line([(830, 1110), (690, 1150)], SKIN_LIT, 34)
    phone(p, px, py, 76, 140, screen=(170, 200, 255))
    # yakın çekim balonu
    a = pop((st - 0.8) / 0.4)
    if a > 0.02:
        cx, cy, r = 280, 860, 160 * a
        p.ell(cx, cy, r + 8, fill=WHITE)
        p.ell(cx, cy, r, fill=(28, 34, 70))
        p.poly([(cx + r * 0.6, cy + r * 0.7), (cx + r * 1.1, cy + r * 1.15), (cx + r * 0.85, cy + r * 0.5)], fill=WHITE)
        if a > 0.9:
            n = min(4, int((st - 1.2) / 0.35))
            if st < 3.2:
                p.text(cx, cy - 60, "Şifre", F(30), WHITE, anchor="mm")
                for i in range(4):
                    p.ell(cx - 63 + i * 42, cy + 10, 13, fill=WHITE if i < n else None,
                          outline=WHITE, width=3)
            else:
                bubbles(p, (cx - 140, cy - 150, cx + 140, cy + 150),
                        [("Uyudun mu?", False), ("Yarın görüşelim", False)], st, 3.3, 0.6, 0.85)
    caption(p, st, "Gece yarısı...",
            "Ayşe, kocasının telefonuna gelen mesajları merak etti. O uyurken şifreyi girdi ve okudu.",
            wall, sub="Olay")


def sc_morning(img, p, t, st, dur):
    shake = 10 * math.sin(t * 60) * (1 - ease((st - 0.6) / 0.6)) if st > 0.3 else 0
    wall, _ = bedroom(p, t, st, True)
    pillow(p, True)
    woman(p, 760, 1010, t, "nervous")
    man_up(p, 330 + shake, 1000, t)
    blanket(p, t, True, breath=False)
    # !? işareti
    k = pop((st - 0.3) / 0.35)
    if k > 0.02:
        p.text(470 + shake, 800, "!?", F(int(130 * k)), RED, anchor="mm")
        for i in range(3):
            ang = -1.9 + i * 0.5
            p.line([(330 + 150 * math.cos(ang), 880 + 150 * math.sin(ang)),
                    (330 + 200 * math.cos(ang), 880 + 200 * math.sin(ang))], RED, 8)
    caption(p, st, "Sabah kocası fark etti.", "Ve ortalık karıştı.", wall, col=INK, sub="Ertesi gün")


def side_title(p, st, bg, label, word, quote):
    y = 250
    a = ease(st / 0.35)
    f = F(34)
    tw = p.tlen(label, f)
    p.rect((80, y, 80 + tw + 48, y + 62), 31, fill=mix(bg, WHITE, a))
    p.text(104, y + 12, label, f, mix(WHITE, bg, a))
    k = pop((st - 0.2) / 0.4)
    if k > 0:
        p.text(80, 350 + (1 - k) * 30, word, F(92), WHITE)
    text_lines(p, wrap(p, quote, F(42, False), W - 160), F(42, False), 80, 490, WHITE, bg, st, 0.6, 0.14)


def sc_red(img, p, t, st, dur):
    p.rect((0, 0, W, H), 0, fill=RED)
    side_title(p, st, RED, "Bir taraf", "KARIŞTIRABİLİR",
               "\"Evlilikte gizli saklı olmaz. Saklayacak bir şeyin yoksa neden kızıyorsun?\"")
    scr = phone(p, 540, 1240, 380, 640, screen=(250, 250, 252))
    bubbles(p, scr, [("Uyudun mu?", False), ("Yarın görüşelim", False), ("Tamam :)", True),
                     ("Kimseye söyleme", False)], st, 0.4, 0.45)
    # dönen büyüteç
    ang = st * 1.6
    gx, gy = 540 + 110 * math.cos(ang), 1220 + 150 * math.sin(ang)
    p.line([(gx + 60, gy + 60), (gx + 150, gy + 150)], INK, 30)
    p.ell(gx, gy, 92, fill=INK)
    p.ell(gx, gy, 74, fill=(200, 225, 255))
    p.arc(gx, gy, 52, 200, 260, WHITE, 10)
    for i in range(3):
        ph = (st * 0.7 + i / 3) % 1.0
        qx = [230, 860, 820][i]
        qy = 1500 - ph * 420 - i * 60
        p.text(qx, qy, "?", F(int(70 + 40 * ph)), mix(RED, WHITE, math.sin(ph * math.pi)), anchor="mm")


def sc_blue(img, p, t, st, dur):
    p.rect((0, 0, W, H), 0, fill=BLUE)
    side_title(p, st, BLUE, "Öbür taraf", "KARIŞTIRAMAZ",
               "\"Evlenmek özel alanı ortadan kaldırmaz. Güvenmiyorsan konuşursun, gizlice bakmazsın.\"")
    dim = ease((st - 1.0) / 0.6)
    scr = phone(p, 540, 1240, 380, 640, screen=mix((250, 250, 252), (30, 36, 70), dim))
    cx, cy = 540, 1250
    # kalkan halkaları
    if st > 1.6:
        for i in range(3):
            ph = ((st - 1.6) * 0.6 + i / 3) % 1.0
            p.arc(cx, cy, 150 + ph * 260, 0, 360, mix(BLUE, WHITE, 1 - ph), 6)
    # kilit iner, halka kapanır
    k = ease((st - 0.4) / 0.6)
    ly = cy - 500 * (1 - k)
    close = ease((st - 1.0) / 0.3)
    sh_y = ly - 90 - 40 * (1 - close)
    p.arc(cx, sh_y, 62, 180, 360, WHITE, 26)
    p.line([(cx - 62, sh_y), (cx - 62, ly - 40)], WHITE, 26)
    p.line([(cx + 62, sh_y), (cx + 62, ly - 40 + 40 * (1 - close))], WHITE, 26)
    p.rect((cx - 110, ly - 50, cx + 110, ly + 120), 26, fill=YEL)
    p.ell(cx, ly + 20, 20, fill=INK)
    p.rect((cx - 8, ly + 20, cx + 8, ly + 75), 6, fill=INK)


def sc_fact(img, p, t, st, dur):
    p.rect((0, 0, W, H), 0, fill=YEL)
    y = 250
    a = ease(st / 0.35)
    p.rect((80, y, 80 + p.tlen("Biliyor muydun?", F(34)) + 48, y + 62), 31, fill=mix(YEL, INK, a))
    p.text(104, y + 12, "Biliyor muydun?", F(34), mix(INK, YEL, a))
    text_lines(p, wrap(p, "İzinsiz telefon karıştırmak, eşin bile olsa suç sayılabiliyor.", F(66), W - 160),
               F(66), 80, 350, INK, YEL, st, 0.2, 0.16)
    k = pop((st - 0.6) / 0.45)
    s = (1 + 0.04 * math.sin(t * 5)) * max(0.01, k)
    cx, cy = 540, 1260
    R = 300 * s
    pts = [(cx, cy - R), (cx + R * 0.95, cy + R * 0.7), (cx - R * 0.95, cy + R * 0.7)]
    p.poly(pts, fill=INK)
    R2 = R * 0.78
    p.poly([(cx, cy - R2 + 10 * s), (cx + R2 * 0.95, cy + R2 * 0.7 + 18 * s), (cx - R2 * 0.95, cy + R2 * 0.7 + 18 * s)],
           fill=YEL)
    if k > 0.5:
        p.rect((cx - 22 * s, cy - 120 * s, cx + 22 * s, cy + 60 * s), 20 * s, fill=INK)
        p.ell(cx, cy + 115 * s, 26 * s, fill=INK)


def sc_cta(img, p, t, st, dur):
    k = ease(st / 0.6)
    split = W / 2
    p.rect((0, 0, W, H), 0, fill=BLUE)
    p.poly([(0, 0), (split * k + 60 * k, 0), (split * k - 60 * k, H), (0, H)], fill=RED)
    logo(p, 540, 240, 1.7)
    for i, (lab, word, x) in enumerate([("A", "KARIŞTIRABİLİR", 270), ("B", "KARIŞTIRAMAZ", 810)]):
        a = pop((st - 0.4 - i * 0.2) / 0.4)
        if a <= 0.02:
            continue
        p.ell(x, 470, 62 * a, fill=WHITE)
        p.text(x, 470, lab, F(int(66 * a)), RED if i == 0 else BLUE, anchor="mm")
        p.text(x, 570, word, F(40), WHITE, anchor="ma")
    # yükselen yorumlar
    coms = [("A: Şüphe varsa bakarım", 0), ("B: Güven her şeydir", 1), ("A: Saklayan suçludur", 0),
            ("B: Önce konuşulur", 1)]
    for i, (c, side) in enumerate(coms):
        ph = (st - 0.9 - i * 0.55)
        if ph < 0:
            continue
        ph = ph % 3.0 / 3.0
        y = 1150 - ph * 420
        f = F(28, False)
        tw = p.tlen(c, f) + 40
        x0 = 50 if side == 0 else W - 50 - tw
        al = min(1, ph * 5) * min(1, (1 - ph) * 3)
        bg = RED if side == 0 else BLUE
        p.rect((x0, y, x0 + tw, y + 64), 32, fill=mix(bg, WHITE, al))
        p.text(x0 + 20, y + 32, c, f, mix(bg, INK, al), anchor="lm")
    # soru kartı
    a = pop((st - 0.8) / 0.4)
    if a > 0.02:
        cw, ch = 860 * a, 300 * a
        cy = 1360
        p.rect((540 - cw / 2, cy - ch / 2, 540 + cw / 2, cy + ch / 2), 40 * a, fill=WHITE)
        if a > 0.9:
            p.text(540, cy - 60, "Sen hangi taraftasın?", F(54), INK, anchor="mm")
            p.text(540, cy + 30, "Yorumlara yaz, A ya da B ile başla.", F(32, False), INK, anchor="mm")
            p.text(540, cy + 85, "Konuşman gereken kişiye gönder.", F(32, False), INK, anchor="mm")
    # kâğıt uçak
    ph = ((st - 1.5) % 2.5) / 2.5 if st > 1.5 else -1
    if ph >= 0:
        x = -80 + ph * (W + 160)
        y = 1700 - math.sin(ph * math.pi) * 100
        p.poly([(x, y), (x - 90, y - 40), (x - 60, y), (x - 90, y + 30)], fill=WHITE)
        p.poly([(x - 60, y), (x - 90, y - 40), (x - 75, y + 10)], fill=(220, 220, 230))


DRAW = {"hook": sc_hook, "night": sc_night, "morning": sc_morning, "red": sc_red,
        "blue": sc_blue, "fact": sc_fact, "cta": sc_cta}


def scene_at(t):
    for i in range(len(SCENES)):
        if t < STARTS[i] + SCENES[i][0] or i == len(SCENES) - 1:
            return i, t - STARTS[i]


def render_frame(n):
    t = n / FPS
    i, st = scene_at(t)
    dur, kind, _ = SCENES[i]
    img = Image.new("RGB", (W * S, H * S), INK)
    p = Pen(img)
    DRAW[kind](img, p, t, st, dur)
    # ilerleme çubuğu
    p.rect((80, 150, W - 80, 160), 5, fill=(0, 0, 0) if kind in ("fact", "morning") else (255, 255, 255))
    p.rect((80, 150, 80 + (W - 160) * t / TOTAL, 160), 5, fill=YEL if kind != "fact" else INK)
    img = img.resize((W, H), Image.LANCZOS)
    # geçiş: sahne sonunda beyaz flaş yerine kısa kararma
    if i < len(SCENES) - 1 and st > dur - 0.18:
        img = Image.blend(img, Image.new("RGB", (W, H), INK), ease((st - (dur - 0.18)) / 0.18) * 0.7)
    if st < 0.15 and i > 0:
        img = Image.blend(Image.new("RGB", (W, H), INK), img, 0.3 + 0.7 * ease(st / 0.15))
    return img


# ---------------------------------------------------------------- ses
def make_audio(path, sr=44100):
    n = int(TOTAL * sr)
    tt = np.arange(n) / sr
    out = np.zeros(n)
    # gergin ama hafif pad: Dm - Bb - F - C
    chords = [[146.8, 174.6, 220], [116.5, 146.8, 174.6], [174.6, 220, 261.6], [130.8, 164.8, 196]]
    seg = 3.0
    for k in range(int(TOTAL / seg) + 1):
        a, b = int(k * seg * sr), min(n, int((k + 1) * seg * sr))
        if a >= n:
            break
        loc = tt[a:b] - k * seg
        env = np.minimum(1, loc / 0.4) * np.minimum(1, (seg - loc) / 0.4)
        for f in chords[k % 4]:
            out[a:b] += 0.045 * env * (np.sin(2 * np.pi * f * loc) + 0.25 * np.sin(4 * np.pi * f * loc))
    # ritim: hafif tık (her 0.5 sn)
    for k in range(int(TOTAL / 0.5)):
        i0 = int(k * 0.5 * sr)
        L = int(0.03 * sr)
        if i0 + L < n:
            lt = np.arange(L) / sr
            out[i0:i0 + L] += 0.05 * np.exp(-lt * 160) * np.sin(2 * np.pi * (1800 if k % 2 else 900) * lt)

    def add(t0, sig, g=1.0):
        i0 = int(t0 * sr)
        if 0 <= i0 < n:
            seg_ = sig[: n - i0]
            out[i0:i0 + len(seg_)] += g * seg_

    def buzz(d=0.45):
        lt = np.arange(int(d * sr)) / sr
        return 0.25 * np.sign(np.sin(2 * np.pi * 150 * lt)) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * lt)) * np.exp(-lt * 2)

    def blip(f=1200):
        lt = np.arange(int(0.12 * sr)) / sr
        return 0.18 * np.sin(2 * np.pi * f * lt * (1 + lt * 4)) * np.exp(-lt * 30)

    def whoosh():
        lt = np.arange(int(0.35 * sr)) / sr
        noise = np.random.default_rng(1).normal(0, 1, len(lt))
        sm = np.convolve(noise, np.ones(30) / 30, mode="same")
        return 0.5 * sm * np.sin(np.pi * lt / 0.35)

    def click():
        lt = np.arange(int(0.08 * sr)) / sr
        return 0.4 * np.random.default_rng(2).normal(0, 1, len(lt)) * np.exp(-lt * 90)

    h0 = STARTS[0]
    for k in range(3):
        add(h0 + k * 1.2, buzz())
        add(h0 + 0.9 + k * 0.45, blip(1000 + 200 * k))
    n1 = STARTS[1]
    for k in range(4):
        add(n1 + 1.2 + 0.35 * (k + 1), blip(1500), 0.6)
    add(STARTS[2] + 0.3, blip(500), 1.5)
    add(STARTS[4] + 1.0, click(), 1.0)
    for i in range(1, len(SCENES)):
        add(STARTS[i] - 0.15, whoosh(), 0.6)
    fade = np.minimum(1, tt / 0.3) * np.minimum(1, (TOTAL - tt) / 1.2)
    out = out * fade / max(1e-6, np.abs(out).max()) * 0.8
    if VOICES:
        voice = np.zeros(n)
        for i, vp in VOICES.items():
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(vp), "-ac", "1", "-ar", str(sr),
                                  "-f", "f32le", "-"], capture_output=True, check=True).stdout
            v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
            i0 = int((STARTS[i] + VOICE_DELAY) * sr)
            v = v[: max(0, n - i0)]
            voice[i0:i0 + len(v)] += v
        voice /= max(1e-6, np.abs(voice).max())
        env = np.convolve(np.abs(voice), np.ones(int(0.3 * sr)) / int(0.3 * sr), mode="same")
        duck = 1 - 0.7 * np.clip(env * 12, 0, 1)
        out = out * 0.4 * duck + voice * 0.95
    out = np.clip(out, -1, 1)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.stack([pcm, pcm], axis=1).tobytes())


def main(out):
    wav = out.with_suffix(".wav")
    make_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(NFRAMES):
        pr.stdin.write(render_frame(k).tobytes())
        if k % 150 == 0:
            print(f"kare {k}/{NFRAMES}", flush=True)
    pr.stdin.close()
    pr.wait()
    wav.unlink(missing_ok=True)
    print("hazır:", out, f"({TOTAL:.1f} sn)")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--preview") + 1])
        d.mkdir(parents=True, exist_ok=True)
        for i, (dur, kind, _) in enumerate(SCENES):
            render_frame(int((STARTS[i] + dur * 0.8) * FPS)).resize((540, 960)).save(d / f"{i}_{kind}.png")
        print("önizleme:", d)
    else:
        main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
