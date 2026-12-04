#!/usr/bin/env python3
"""Peşinatsız taksit kampanyası — 9:16 dikey Reels animasyonu (1080x1920).

- Dış ses: voice_raw.mp3 (ElevenLabs, "Aras" sesi). Cümle aralarındaki
  sessizlikler ~0.08 sn'ye sıkıştırılır → konuşmada boşluk kalmaz.
- Görseller kelime zamanlarına göre senkronlanır (rakamlar söylendiği an sayar).
- Altta kesintisiz enerjik müzik + geçiş "whoosh" efektleri.

Kullanım:  python3 make_kampanya.py [çıktı.mp4]   |   --preview
"""
import math
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = Path(__file__).resolve().parent
OUT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), HERE / "kampanya_reels.mp4"))
VOICE = HERE / "voice_raw.mp3"

FD = "/usr/share/fonts/opentype/inter/"
def F(w, s): return ImageFont.truetype(FD + f"InterDisplay-{w}.otf", s)

NAVY = (10, 18, 48)
NAVY2 = (36, 16, 84)
WHITE = (255, 255, 255)
GREEN = (46, 229, 157)
GOLD = (255, 200, 61)
CORAL = (255, 77, 109)
CYAN = (80, 200, 255)

# ------------------------------------------------------------------ ses / zaman
def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VOICE), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def compress_gaps(v, min_gap=0.11, keep=0.04, thr_db=-38):
    """Sessiz aralıkları kısaltır. (yeni_ses, [(orijinal_t, kaldırılan_toplam)]) döner."""
    hop = int(0.01 * SR)
    n = len(v) // hop
    rms = np.sqrt(np.mean(v[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < thr_db
    cuts, i = [], 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            a, b = i * hop / SR, j * hop / SR
            if b - a > min_gap:
                lead = keep if a > 0 else 0.0
                cuts.append((a + lead, b - keep))
            i = j
        else:
            i += 1
    parts, last, removed, table = [], 0, 0.0, []
    for a, b in cuts:
        ia, ib = int(a * SR), int(b * SR)
        parts.append(v[last:ia])
        # tıklamayı önlemek için mini çapraz geçiş
        removed += (ib - ia) / SR
        table.append((b, removed))
        last = ib
    parts.append(v[last:])
    out = np.concatenate(parts)
    return out, table


VOICE_RAW = load_voice()
VOICE_C, CUT_TABLE = compress_gaps(VOICE_RAW)
LEAD = 0.08  # ses neredeyse anında başlar


def T(orig):
    """Orijinal ses zamanını sıkıştırılmış video zamanına çevirir."""
    rem = 0.0
    for b, r in CUT_TABLE:
        if orig >= b - 1e-6:
            rem = r
    return orig - rem + LEAD


VOICE_END = LEAD + len(VOICE_C) / SR
TOTAL = VOICE_END + 0.9
NFRAMES = int(TOTAL * FPS)

# Kelime zamanları (ElevenLabs çıktısından, orijinal saniye)
K = dict(
    pes=0.08, yok=0.72, ama=0.96, taksit=1.28, ode=1.64, diy=2.28, bu=3.04, tam=3.84, gore=4.44,
    kura_ust=29.24, kura_ilk=29.76, kura_on=30.8, kura_end=31.84,
    cta=31.867, cta_basla=32.6, cta_sen=33.32, cta_end=34.4,
)
# (başlangıç, en düşük başlar, en yüksek başlar, bitiş) + içerik
OFFERS = [
    dict(t=(5.12, 7.6, 8.8, 11.44), amount="1 MİLYON TL", kind="car", label="ARABA",
         lo=10000, hi=41667, lo_t=8.16, hi_t=9.44, col=CYAN),
    dict(t=(11.52, 13.04, 14.96, 17.44), amount="2 MİLYON TL", kind="house", label="EV",
         lo=8333, hi=83333, lo_t=13.52, hi_t=15.52, col=GREEN),
    dict(t=(17.52, 18.96, 20.64, 22.72), amount="3 MİLYON TL", kind="house", label="EV",
         lo=12500, hi=125000, lo_t=19.44, hi_t=21.28, col=GOLD),
    dict(t=(22.8, 24.32, 26.48, 29.2), amount="5 MİLYON TL", kind="villa", label="EV",
         lo=20833, hi=208333, lo_t=24.8, hi_t=27.12, col=CORAL),
]
# Sahne sınırları (video zamanı)
SCENE_STARTS = [0.0] + [T(o["t"][0]) - 0.12 for o in OFFERS] + [T(K["kura_ust"]) - 0.08, T(K["cta"]) - 0.06]
SCENE_KINDS = ["hook", "offer0", "offer1", "offer2", "offer3", "kura", "cta"]


def scene_at(t):
    i = 0
    for k, s in enumerate(SCENE_STARTS):
        if t >= s:
            i = k
    return i, t - SCENE_STARTS[i]


# ------------------------------------------------------------------ yardımcılar
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))
def tl(n): return f"{int(round(n)):,}".replace(",", ".") + " TL"


def text_img(txt, font, fill, stroke=0, stroke_fill=(0, 0, 0), shadow=True):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t_, r, b = d0.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    pad = 30
    im = Image.new("RGBA", (r - l + pad * 2, b - t_ + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + 6, pad - t_ + 10), txt, font=font, fill=(0, 0, 0, 150),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((pad - l, pad - t_), txt, font=font, fill=fill,
                            stroke_width=stroke, stroke_fill=stroke_fill)
    return im


_cache = {}
def TXT(txt, w, size, fill=WHITE, stroke=0, stroke_fill=(0, 0, 0)):
    key = (txt, w, size, fill, stroke, stroke_fill)
    if key not in _cache:
        _cache[key] = text_img(txt, F(w, size), fill, stroke, stroke_fill)
    return _cache[key]


def paste(base, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda p: int(p * alpha))
        im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def pop(t, start, dur=0.35):
    """Ölçek animasyonu (taşmalı) ve alfa."""
    k = (t - start) / dur
    return back(k), ease(k * 2)


# ------------------------------------------------------------------ arka plan
def make_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    x = np.linspace(0, 1, W)[None, :, None]
    a = np.array(NAVY)[None, None, :]
    b = np.array(NAVY2)[None, None, :]
    k = np.clip(0.65 * y + 0.35 * x, 0, 1)
    arr = (a * (1 - k) + b * k).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


BG = make_bg()
rng = random.Random(7)
PARTICLES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 9), rng.uniform(20, 70),
              rng.choice([GOLD, GREEN, WHITE, CYAN])) for _ in range(55)]


def glow_layer(color, cx, cy, r, strength):
    g = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse(((cx - r) / 4, (cy - r) / 4, (cx + r) / 4, (cy + r) / 4),
                              fill=color + (int(255 * strength),))
    return g.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR)


GLOWS = {c: None for c in (CYAN, GREEN, GOLD, CORAL)}


def draw_background(t, accent, beat):
    img = BG.copy()
    key = accent
    if GLOWS.get(key) is None:
        GLOWS[key] = glow_layer(accent, W / 2, H * 0.42, 520, 0.55)
    g = GLOWS[key]
    a = 0.55 + 0.45 * beat
    gl = g.copy(); gl.putalpha(g.getchannel("A").point(lambda p: int(p * a)))
    img.alpha_composite(gl)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # kayan çapraz şeritler
    off = (t * 120) % 160
    for i in range(-14, 16):
        x0 = i * 160 + off
        d.polygon([(x0, 0), (x0 + 40, 0), (x0 + 40 - 700, H), (x0 - 700, H)], fill=(255, 255, 255, 7))
    # süzülen parçacıklar
    for px, py, s, sp, c in PARTICLES:
        y = (py - t * sp) % (H + 40) - 20
        x = px + 20 * math.sin(t * 1.3 + py)
        d.ellipse((x - s, y - s, x + s, y + s), fill=c + (90,))
    img.alpha_composite(ov)
    return img


# ------------------------------------------------------------------ ikonlar (2x çizip küçült)
def icon_car(col):
    S = 2
    im = Image.new("RGBA", (520 * S, 280 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda *v: [x * S for x in v]
    d.rounded_rectangle(s(20, 110, 500, 220), 40 * S, fill=col)
    d.polygon(s(120, 115, 175, 35, 355, 35, 420, 115), fill=col)
    d.polygon(s(150, 110, 192, 55, 255, 55, 255, 110), fill=NAVY)
    d.polygon(s(272, 110, 272, 55, 345, 55, 390, 110), fill=NAVY)
    d.rounded_rectangle(s(455, 135, 495, 160), 8 * S, fill=GOLD)
    d.rounded_rectangle(s(25, 135, 60, 160), 8 * S, fill=CORAL)
    for cx in (130, 390):
        d.ellipse(s(cx - 52, 170, cx + 52, 274), fill=(20, 20, 30))
        d.ellipse(s(cx - 24, 198, cx + 24, 246), fill=(200, 200, 215))
    return im.resize((520, 280), Image.LANCZOS)


def icon_house(col, big=False):
    S = 2
    w = 520 if big else 420
    im = Image.new("RGBA", (w * S, 400 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda *v: [x * S for x in v]
    if big:
        d.rectangle(s(30, 200, 490, 390), fill=col)
        d.polygon(s(10, 205, 260, 40, 510, 205), fill=WHITE)
        d.rectangle(s(370, 70, 410, 150), fill=WHITE)
        for wx in (70, 170, 350, 430):
            d.rounded_rectangle(s(wx - 30, 240, wx + 30, 300), 8 * S, fill=NAVY)
        d.rounded_rectangle(s(225, 270, 295, 390), 10 * S, fill=NAVY)
        d.ellipse(s(278, 325, 288, 335), fill=GOLD)
    else:
        d.rectangle(s(50, 190, 370, 390), fill=col)
        d.polygon(s(20, 200, 210, 40, 400, 200), fill=WHITE)
        d.rectangle(s(300, 70, 340, 140), fill=WHITE)
        d.rounded_rectangle(s(90, 240, 170, 310), 10 * S, fill=NAVY)
        d.line(s(130, 240, 130, 310), fill=col, width=6 * S)
        d.line(s(90, 275, 170, 275), fill=col, width=6 * S)
        d.rounded_rectangle(s(220, 260, 300, 390), 10 * S, fill=NAVY)
        d.ellipse(s(282, 320, 292, 330), fill=GOLD)
    return im.resize((w, 400), Image.LANCZOS)


ICONS = {}
for i, o in enumerate(OFFERS):
    ICONS[i] = icon_car(o["col"]) if o["kind"] == "car" else icon_house(o["col"], o["kind"] == "villa")


def card(w, h, col, alpha=235):
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), 44 * S, fill=(255, 255, 255, 22),
                        outline=col + (alpha,), width=5 * S)
    d.rounded_rectangle((26 * S, 30 * S, 38 * S, h * S - 30 * S), 6 * S, fill=col)
    return im.resize((w, h), Image.LANCZOS)


def pill(txt, size, bg, fg=NAVY, padx=40, pady=18):
    f = F("Black", size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t_, r, b = d0.textbbox((0, 0), txt, font=f)
    w, h = r - l + padx * 2, b - t_ + pady * 2
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), h * S // 2, fill=bg)
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((padx - l, pady - t_), txt, font=f, fill=fg)
    return im


CARD_LO = {i: card(900, 250, GREEN) for i in range(4)}
CARD_HI = {i: card(900, 250, GOLD) for i in range(4)}
_pills = {}
def PILL(txt, size, bg, fg=NAVY):
    k = (txt, size, bg, fg)
    if k not in _pills:
        _pills[k] = pill(txt, size, bg, fg)
    return _pills[k]


# ------------------------------------------------------------------ sahneler
def burst(img, cx, cy, t, start, col, n=16, R=420):
    k = (t - start) / 0.7
    if not 0 < k < 1:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    e = ease(k)
    for i in range(n):
        ang = i / n * 6.283 + 0.2
        r0, r1 = R * 0.35 + R * 0.5 * e, R * 0.5 + R * 0.6 * e
        a = int(255 * (1 - k))
        d.line([(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)),
                (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))], fill=col + (a,), width=12)
    img.alpha_composite(ov)


def scene_hook(img, t):
    # "Peşinatım yok" — üstü çizilir
    s, a = pop(t, T(K["pes"]) - 0.05)
    paste(img, TXT("PEŞİNATIM", "Black", 128, WHITE), W / 2, 440, s, a)
    s2, a2 = pop(t, T(K["yok"]) - 0.05)
    paste(img, TXT("YOK", "Black", 150, CORAL), W / 2, 600, s2, a2)
    k = ease((t - T(K["yok"]) - 0.15) / 0.25)
    if k > 0:
        d = ImageDraw.Draw(img)
        d.line([(350, 625), (350 + 380 * k, 585)], fill=CORAL, width=16)
    s3, a3 = pop(t, T(K["ama"]) - 0.05)
    paste(img, TXT("ama", "Bold", 84, (200, 210, 255)), W / 2, 745, s3, a3)
    s4, a4 = pop(t, T(K["taksit"]) - 0.05)
    paste(img, TXT("TAKSİT", "Black", 170, GREEN), W / 2, 920, s4, a4, rot=3 * (1 - ease((t - T(K["taksit"])) / 0.4)))
    s5, a5 = pop(t, T(K["ode"]) - 0.05)
    paste(img, TXT("ÖDEYEBİLİRİM", "Black", 104, WHITE), W / 2, 1090, s5, a5)
    s6, a6 = pop(t, T(K["diy"]) - 0.05)
    paste(img, TXT("diyorsan...", "Bold", 76, (200, 210, 255)), W / 2, 1215, s6, a6)
    # Bu fırsatlar tam sana göre!
    tb = T(K["bu"]) - 0.05
    if t >= tb:
        burst(img, W / 2, 1480, t, tb, GOLD, R=520)
        s7, a7 = pop(t, tb, 0.4)
        wob = 1 + 0.04 * math.sin((t - tb) * 12) * (1 - ease((t - tb) / 1.2))
        paste(img, PILL("BU FIRSATLAR", 72, GOLD), W / 2, 1420, s7 * wob, a7)
        s8, a8 = pop(t, T(K["tam"]) - 0.05, 0.4)
        paste(img, TXT("TAM SANA GÖRE!", "Black", 112, GOLD, 4, NAVY), W / 2, 1565, s8 * wob, a8)


def scene_offer(img, t, i):
    o = OFFERS[i]
    t0, tlo, thi, tend = (T(x) for x in o["t"])
    col = o["col"]
    # üst rozet
    s, a = pop(t, t0 - 0.1, 0.3)
    paste(img, PILL(f"{i + 1}/4  •  PEŞİNATSIZ FIRSAT", 40, WHITE, NAVY), W / 2, 230, s, a)
    # ikon (zıplama + yüzme)
    s, a = pop(t, t0 - 0.05, 0.45)
    bob = 10 * math.sin(t * 3.2)
    drive = -(1 - ease((t - t0) / 0.5)) * 500 if o["kind"] == "car" else 0
    paste(img, ICONS[i], W / 2 + drive, 520 + bob, s * (1.05 if o["kind"] != "car" else 1.15), a)
    # tutar
    s, a = pop(t, t0 + 0.05, 0.4)
    paste(img, TXT(o["amount"], "Black", 132, WHITE, 0), W / 2, 800, s, a)
    s, a = pop(t, t0 + 0.35, 0.35)
    paste(img, PILL(f"{o['label']} İÇİN  •  AYLIK TAKSİT", 42, col, NAVY), W / 2, 935, s, a)

    # en düşük kartı
    for (cimg, ts, tnum, val, lab, cc, y) in (
        (CARD_LO[i], tlo, T(o["lo_t"]), o["lo"], "EN DÜŞÜK", GREEN, 1170),
        (CARD_HI[i], thi, T(o["hi_t"]), o["hi"], "EN YÜKSEK", GOLD, 1460),
    ):
        k = ease((t - ts + 0.12) / 0.35)
        if k <= 0:
            continue
        x = W / 2 + (1 - k) * (W if lab == "EN DÜŞÜK" else -W)
        paste(img, cimg, x, y, 1.0, k)
        paste(img, TXT(lab, "ExtraBold", 46, cc), x - 450 + 70 + TXT(lab, "ExtraBold", 46, cc).width / 2 - 30, y - 62, 1, k)
        cnt = ease((t - tnum + 0.05) / 0.7)
        num = tl(val * cnt) if cnt < 1 else tl(val)
        nimg = TXT(num, "Black", 112, WHITE)
        pulse = 1 + 0.08 * math.exp(-max(0, t - tnum - 0.65) * 6) if t > tnum + 0.65 else 1
        paste(img, nimg, x - 450 + 70 + nimg.width / 2 - 30, y + 38, pulse, k)
        if cnt >= 1:
            burst(img, x + 330, y + 30, t, tnum + 0.65, cc, n=10, R=150)
    # alt şerit
    k = ease((t - thi - 0.6) / 0.4)
    if k > 0:
        paste(img, TXT("Peşinat yok, sadece taksit!", "Bold", 52, (210, 220, 255)), W / 2, 1700 + 40 * (1 - k), 1, k)


def draw_calendar(img, cx, cy, s, a, t, t_num):
    S = 2
    w, h = 560, 600
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40 * S, w * S, h * S), 50 * S, fill=WHITE)
    d.rounded_rectangle((0, 40 * S, w * S, 210 * S), 50 * S, fill=CORAL)
    d.rectangle((0, 150 * S, w * S, 210 * S), fill=CORAL)
    for rx in (150, 410):
        d.rounded_rectangle(((rx - 18) * S, 0, (rx + 18) * S, 90 * S), 18 * S, fill=(60, 60, 80))
    im = im.resize((w, h), Image.LANCZOS)
    dd = ImageDraw.Draw(im)
    f = F("Black", 92)
    l, tp, r, b = dd.textbbox((0, 0), "OCAK", font=f)
    dd.text(((w - (r - l)) / 2 - l, 125 - (b - tp) / 2 - tp), "OCAK", font=f, fill=WHITE)
    k = ease((t - t_num) / 0.3)
    if k > 0:
        f2 = F("Black", int(300 * (0.6 + 0.4 * back((t - t_num) / 0.35))))
        l, tp, r, b = dd.textbbox((0, 0), "17", font=f2)
        dd.text(((w - (r - l)) / 2 - l, 405 - (b - tp) / 2 - tp), "17", font=f2, fill=NAVY)
    paste(img, im, cx, cy, s, a, rot=-4 * math.sin(t * 2) * 0.5)


CONFETTI = [(rng.uniform(0, W), rng.uniform(-900, 0), rng.uniform(140, 320), rng.uniform(-3, 3),
             rng.choice([GOLD, GREEN, CORAL, CYAN, WHITE]), rng.uniform(0, 6.28)) for _ in range(90)]


def confetti(img, t, start):
    if t < start:
        return
    d = ImageDraw.Draw(img)
    dt = t - start
    for x, y, sp, sw, c, ph in CONFETTI:
        yy = y + dt * sp * 2.4
        if yy > H + 20:
            continue
        xx = x + 40 * math.sin(dt * sw + ph)
        w_ = 14 * abs(math.cos(dt * 5 + ph)) + 3
        d.rectangle((xx - w_, yy - 9, xx + w_, yy + 9), fill=c)


def scene_kura(img, t):
    t0 = T(K["kura_ust"])
    s, a = pop(t, t0 - 0.05, 0.3)
    paste(img, PILL("ÜSTELİK", 54, GOLD), W / 2, 300, s, a)
    s, a = pop(t, T(K["kura_ilk"]) - 0.05, 0.35)
    paste(img, TXT("İLK KURA TARİHİ", "Black", 104, WHITE), W / 2, 450, s, a)
    s, a = pop(t, t0 + 0.05, 0.45)
    draw_calendar(img, W / 2, 900, s, a, t, T(K["kura_on"]) - 0.05)
    tn = T(K["kura_on"])
    burst(img, W / 2, 950, t, tn, GOLD, n=20, R=560)
    confetti(img, t, tn)
    s, a = pop(t, tn + 0.15, 0.35)
    paste(img, TXT("17 OCAK!", "Black", 150, GOLD, 5, NAVY), W / 2, 1390, s, a)


def coin_stack(img, cx, base_y, n, t):
    d = ImageDraw.Draw(img)
    for i in range(n):
        y = base_y - i * 34
        d.ellipse((cx - 95, y - 26, cx + 95, y + 26), fill=(196, 140, 20))
        d.rectangle((cx - 95, y - 34, cx + 95, y), fill=(220, 165, 30))
        d.ellipse((cx - 95, y - 60, cx + 95, y - 8), fill=GOLD, outline=(196, 140, 20), width=4)
        d.text((cx - 18, y - 56), "₺", font=F("Black", 40), fill=(196, 140, 20))


def scene_cta(img, t):
    t0 = T(K["cta"])
    s, a = pop(t, t0 - 0.05, 0.35)
    paste(img, TXT("BİRİKİM", "Black", 150, GREEN), W / 2, 380, s, a)
    s, a = pop(t, t0 + 0.2, 0.35)
    paste(img, TXT("yapmaya başla,", "ExtraBold", 92, WHITE), W / 2, 530, s, a)
    # büyüyen jeton kuleleri
    dt = t - t0
    for j, (cx, mx) in enumerate(((330, 5), (540, 8), (750, 11))):
        n = int(clamp((dt - 0.1 - j * 0.15) / 1.4) * mx) + (1 if dt > 0 else 0)
        coin_stack(img, cx, 1130, min(n, mx), t)
    ts = T(K["cta_sen"]) - 0.05
    burst(img, W / 2, 1420, t, ts, GOLD, n=18, R=500)
    s, a = pop(t, ts, 0.4)
    wob = 1 + 0.03 * math.sin(max(0, t - ts) * 8)
    paste(img, PILL("SEN DE", 80, GOLD), W / 2, 1330, s * wob, a)
    paste(img, TXT("BİR ADIM AT!", "Black", 140, WHITE, 5, NAVY), W / 2, 1490, s * wob, a)
    # kaydırma oku
    k = ease((t - ts - 0.5) / 0.4)
    if k > 0:
        paste(img, TXT("Hemen başla!", "Bold", 54, GREEN), W / 2, 1700 + 15 * math.sin(t * 6), 1, k)


ACCENTS = [CORAL, CYAN, GREEN, GOLD, CORAL, GOLD, GREEN]


def beat_at(t):
    ph = (t * BPM / 60) % 1.0
    return math.exp(-ph * 6)


def render_frame(n):
    t = n / FPS
    i, st = scene_at(t)
    img = draw_background(t, ACCENTS[i], beat_at(t))
    kind = SCENE_KINDS[i]
    if kind == "hook":
        scene_hook(img, t)
    elif kind.startswith("offer"):
        scene_offer(img, t, int(kind[-1]))
    elif kind == "kura":
        scene_kura(img, t)
    else:
        scene_cta(img, t)
    # ilerleme çubuğu
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 80, W - 60, 92), 6, fill=(70, 70, 120))
    d.rounded_rectangle((60, 80, 60 + (W - 120) * min(1, t / TOTAL), 92), 6, fill=GOLD)
    # sahne geçişi: beyaz flaş + hafif zoom
    if i > 0 and st < 0.12:
        k = 1 - st / 0.12
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.45 * k)
    if t > TOTAL - 0.35:
        img = Image.blend(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), clamp((t - (TOTAL - 0.35)) / 0.35))
    return img.convert("RGB")


# ------------------------------------------------------------------ müzik + mix
BPM = 124


def make_audio(path):
    n = int(TOTAL * SR)
    tt = np.arange(n) / SR
    music = np.zeros(n)
    beat = 60 / BPM
    r = np.random.default_rng(3)
    # kick (her vuruş)
    kl = int(0.25 * SR); kt = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * (45 + 110 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 14)
    # hi-hat (ara vuruşlar)
    hl = int(0.05 * SR)
    hat = r.standard_normal(hl) * np.exp(-np.arange(hl) / SR * 90)
    hat = np.diff(np.concatenate([[0], hat]))
    # clap (2 ve 4)
    cl = int(0.18 * SR)
    clap = r.standard_normal(cl) * np.exp(-np.arange(cl) / SR * 22)
    # bas + akor: Am F C G
    roots = [110.0, 87.31, 130.81, 98.0]
    triads = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]
    nb = int(TOTAL / beat) + 1
    for b in range(nb):
        t0 = b * beat
        i0 = int(t0 * SR)
        if i0 >= n:
            break
        def add(sig, at, g):
            a = int(at * SR)
            if a < 0 or a >= n: return
            m = min(len(sig), n - a); music[a:a + m] += g * sig[:m]
        add(kick, t0, 0.9)
        add(hat, t0 + beat / 2, 0.25)
        if b % 2 == 1:
            add(clap, t0, 0.22)
        bar = (b // 4) % 4
        # bas: sekizlik
        for h in (0, 0.5):
            bl = int(beat / 2 * SR); bt = np.arange(bl) / SR
            f = roots[bar]
            saw = 2 * ((bt * f) % 1) - 1
            add(saw * np.exp(-bt * 6) * 0.9, t0 + h * beat, 0.16)
        # stab akor (off-beat)
        sl = int(0.18 * SR); stt = np.arange(sl) / SR
        stab = sum(np.sin(2 * np.pi * f * stt) + 0.4 * np.sin(4 * np.pi * f * stt) for f in triads[bar])
        add(stab * np.exp(-stt * 14), t0 + beat / 2, 0.05)
    # whoosh + riser
    def whoosh(at, dur=0.45, g=0.35):
        L = int(dur * SR); x = r.standard_normal(L)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        # basit alçak geçiren (kayan)
        y = np.zeros(L); acc = 0.0
        for k in range(L):
            a = 0.02 + 0.25 * k / L
            acc += a * (x[k] - acc); y[k] = acc
        a0 = int((at - dur * 0.6) * SR)
        if a0 < 0: y = y[-a0:]; env = env[-a0:]; a0 = 0
        m = min(len(y), n - a0); music[a0:a0 + m] += g * (y * env)[:m] * 3
    for s in SCENE_STARTS[1:]:
        whoosh(s)
    # 17 Ocak ve CTA'da parlama sesi
    def sparkle(at, g=0.12):
        for j, f in enumerate([1318.5, 1568, 2093, 2637]):
            L = int(0.5 * SR); lt = np.arange(L) / SR
            a = int((at + j * 0.05) * SR)
            if a >= n: continue
            m = min(L, n - a); music[a:a + m] += g * (np.sin(2 * np.pi * f * lt) * np.exp(-lt * 7))[:m]
    sparkle(T(K["kura_on"]))
    sparkle(T(K["cta_sen"]))
    for o in OFFERS:
        sparkle(T(o["hi_t"]) + 0.65, 0.06)
    music /= max(1e-6, np.abs(music).max())
    fade = np.minimum(1, tt / 0.02) * np.minimum(1, (TOTAL - tt) / 0.6)
    music *= fade

    voice = np.zeros(n)
    i0 = int(LEAD * SR)
    v = VOICE_C[: n - i0]
    voice[i0:i0 + len(v)] = v
    voice /= max(1e-6, np.abs(voice).max())
    env = np.convolve(np.abs(voice), np.ones(int(0.2 * SR)) / int(0.2 * SR), mode="same")
    duck = 1 - 0.55 * np.clip(env * 10, 0, 1)
    out = music * 0.42 * duck + voice * 0.95
    out = np.tanh(out * 1.1) / np.tanh(1.1)
    pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.stack([pcm, pcm], 1).tobytes())


def main():
    print(f"süre {TOTAL:.2f} sn, ses {VOICE_END - LEAD:.2f} sn (ham {len(VOICE_RAW) / SR:.2f})")
    wav = OUT.with_suffix(".wav")
    make_audio(wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(NFRAMES):
        p.stdin.write(render_frame(k).tobytes())
        if k % 150 == 0:
            print(f"kare {k}/{NFRAMES}", flush=True)
    p.stdin.close(); p.wait()
    wav.unlink(missing_ok=True)
    print("hazır:", OUT)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        outdir = Path(sys.argv[sys.argv.index("--preview") + 1])
        print("sahneler:", [round(s, 2) for s in SCENE_STARTS], "toplam", round(TOTAL, 2))
        for name, tt in [("hook", T(4.6)), ("car0", T(5.5)), ("car", T(10.9)), ("ev2", T(16.9)), ("ev3", T(22.3)),
                         ("ev5", T(28.7)), ("kura", T(31.4)), ("cta", T(34.3))]:
            render_frame(int(tt * FPS)).resize((540, 960)).save(outdir / f"p_{name}.png")
    else:
        main()
