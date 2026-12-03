#!/usr/bin/env python3
"""Birdurak tv — Reels #01: "Allah neden bazen geciktirir?"

1080x1920, 30 fps, düz (flat) vektör animasyon. Kareler PIL ile çizilir,
ffmpeg ile MP4'e çevrilir. Dış ses: voice/<sahne>.mp3 (ElevenLabs).
Müzik: numpy ile üretilen atmosferik pad + hafif çan notaları.

Kullanım:  python3 make_reel.py [çıktı.mp4] [--preview]
"""
import math
import random
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W, H, FPS = 1080, 1920, 30
TEMPO = 1.1          # dış sesi hafifçe hızlandır (perde korunur)
VOICE_DELAY = 0.25   # sahne başladıktan sonra sesin girişi
TAIL = 0.35          # ses bittikten sonra sahnenin sürmesi
XF = 0.45            # sahneler arası geçiş
END_HOLD = 2.6       # son sahnede logo için ek süre

args = [a for a in sys.argv[1:] if not a.startswith("--")]
PREVIEW = "--preview" in sys.argv
OUT = Path(args[0]) if args else HERE / "birduraktv_01_allah_neden_geciktirir.mp4"

# ---------------------------------------------------------------- kimlik
NAVY = (14, 22, 52)
NAVY_L = (24, 38, 82)
NAVY_D = (7, 12, 32)
GOLD = (244, 196, 48)
GOLD_L = (255, 226, 130)
WHITE = (250, 248, 240)
SIL = (9, 14, 36)      # silüet
SIL2 = (16, 25, 58)    # uzak silüet

F_INTER_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
F_AR = str(HERE / "Amiri-Bold.ttf")
LOGO = ROOT / "profil" / "birduraktv-profil-sade.png"


@lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_c(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def with_alpha(img, a):
    if a >= 0.999:
        return img
    out = img.copy()
    out.putalpha(out.getchannel("A").point(lambda v: int(v * a)))
    return out


def paste(base, layer, xy=(0, 0), a=1.0):
    if a <= 0.001:
        return
    layer = with_alpha(layer, a)
    if layer.size == base.size and xy == (0, 0):
        base.alpha_composite(layer)
    else:
        base.alpha_composite(layer, dest=(int(xy[0]), int(xy[1])))


# ---------------------------------------------------------------- ses / zamanlama
def clip_len(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
    return float(out.strip()) / TEMPO


VOICES = [HERE / "voice" / f"{i}.mp3" for i in range(6)]
VLEN = [clip_len(v) for v in VOICES]
DUR = [VOICE_DELAY + l + TAIL for l in VLEN]
DUR[-1] += END_HOLD
STARTS = [0.0]
for d in DUR[:-1]:
    STARTS.append(STARTS[-1] + d)
TOTAL = STARTS[-1] + DUR[-1]


def at(word_time):
    """Ses dosyasındaki kelime zamanını sahne içi zamana çevirir."""
    return VOICE_DELAY + word_time / TEMPO


# ---------------------------------------------------------------- statik katmanlar
@lru_cache(None)
def gradient(top, bottom, h=H):
    a = np.linspace(0, 1, h)[:, None]
    arr = (np.array(top)[None, None, :] * (1 - a[..., None]) +
           np.array(bottom)[None, None, :] * a[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


def sky(t_mix_list):
    """t_mix_list: [(gradient_img, weight)] — basit karışım."""
    base = t_mix_list[0][0]
    for img, w in t_mix_list[1:]:
        base = Image.blend(base, img, clamp(w))
    return base.copy()


NIGHT = gradient(NAVY_D, NAVY_L)
SUNSET = gradient((38, 40, 92), (238, 146, 84))
DAWN = gradient((20, 32, 78), (246, 178, 96))


@lru_cache(None)
def stars_layer(seed=3):
    random.seed(seed)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(140):
        x, y = random.randint(0, W), random.randint(0, 1300)
        r = random.choice([1, 1, 1.5, 2, 2, 2.5])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 220, random.randint(80, 220)))
    return img


TWINKLES = [(160, 520), (930, 430), (720, 880), (300, 980), (880, 1150), (110, 1240)]


def draw_twinkles(base, t, a=1.0):
    d = ImageDraw.Draw(base)
    for i, (x, y) in enumerate(TWINKLES):
        k = 0.5 + 0.5 * math.sin(t * 1.7 + i * 1.3)
        r = 3 + 3 * k
        al = int(255 * a * (0.35 + 0.65 * k))
        d.polygon([(x, y - r * 2.2), (x + r * 0.5, y), (x, y + r * 2.2), (x - r * 0.5, y)],
                  fill=GOLD_L + (al,))
        d.polygon([(x - r * 2.2, y), (x, y - r * 0.5), (x + r * 2.2, y), (x, y + r * 0.5)],
                  fill=GOLD_L + (al,))


def hi(w, h):
    """2x çizim tuvali — yumuşak kenarlar için sonra küçültülür."""
    img = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def lo(img):
    return img.resize((img.width // 2, img.height // 2), Image.LANCZOS)


@lru_cache(None)
def skyline():
    """Uzakta cami ve şehir silueti (alt bölüm), birkaç sıcak pencere."""
    top = 1300
    img, d = hi(W, H - top)
    s = 2
    # uzak tepeler
    pts = [(0, 230)]
    for x in range(0, W + 40, 40):
        pts.append((x, 200 + 30 * math.sin(x / 140) + 18 * math.sin(x / 57)))
    pts += [(W, H - top), (0, H - top)]
    d.polygon([(x * s, y * s) for x, y in pts], fill=SIL2 + (255,))
    # cami: kubbe + yarım kubbeler + 2 minare
    cx, base = 790, 300
    d.rectangle([(cx - 150) * s, (base - 70) * s, (cx + 150) * s, (base + 400) * s], fill=SIL + (255,))
    d.ellipse([(cx - 95) * s, (base - 160) * s, (cx + 95) * s, (base + 30) * s], fill=SIL + (255,))
    d.rectangle([(cx - 4) * s, (base - 200) * s, (cx + 4) * s, (base - 150) * s], fill=SIL + (255,))
    for ox in (-125, 125):
        d.ellipse([(cx + ox - 45) * s, (base - 110) * s, (cx + ox + 45) * s, (base - 20) * s], fill=SIL + (255,))
    for mx in (cx - 175, cx + 175):
        d.rectangle([(mx - 12) * s, (base - 260) * s, (mx + 12) * s, (base + 400) * s], fill=SIL + (255,))
        d.polygon([((mx - 14) * s, (base - 258) * s), (mx * s, (base - 330) * s), ((mx + 14) * s, (base - 258) * s)],
                  fill=SIL + (255,))
        d.rectangle([(mx - 20) * s, (base - 170) * s, (mx + 20) * s, (base - 160) * s], fill=SIL + (255,))
    # sol tarafta küçük evler
    for x0, w0, h0 in [(20, 120, 150), (150, 150, 120), (310, 110, 170)]:
        y0 = base + 40
        d.rectangle([x0 * s, (y0 - h0 + 60) * s, (x0 + w0) * s, (base + 400) * s], fill=SIL + (255,))
        d.polygon([(x0 * s, (y0 - h0 + 60) * s), ((x0 + w0 / 2) * s, (y0 - h0) * s),
                   ((x0 + w0) * s, (y0 - h0 + 60) * s)], fill=SIL + (255,))
    # pencereler
    for (x, y) in [(60, 330), (205, 350), (350, 300), (740, 300), (820, 300), (660, 330), (900, 330)]:
        d.rounded_rectangle([x * s, y * s, (x + 26) * s, (y + 34) * s], radius=6 * s if y > 310 else 13 * s,
                            fill=GOLD + (230,))
    return lo(img), top


def draw_skyline(base, a=1.0, glow=1.0):
    img, top = skyline()
    paste(base, img, (0, top), a)


@lru_cache(None)
def moon_glow(r):
    size = int(r * 5)
    g = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([size / 2 - r * 1.3, size / 2 - r * 1.3, size / 2 + r * 1.3, size / 2 + r * 1.3],
                              fill=GOLD_L + (45,))
    return g.filter(ImageFilter.GaussianBlur(r * 0.7))


def draw_crescent(base, cx, cy, r, phase_off, sky_col, a=1.0, glow=1.0):
    """phase_off: gölge diskinin kaydırması (r cinsinden). >=2 ise dolunay."""
    gl = moon_glow(int(r))
    paste(base, gl, (cx - gl.width / 2, cy - gl.height / 2), a * glow)
    img, d = hi(int(r * 2.6), int(r * 2.6))
    c = r * 1.3 * 2
    R = r * 2
    d.ellipse([c - R, c - R, c + R, c + R], fill=GOLD_L + (255,))
    if phase_off < 2.0:
        ox = phase_off * R
        # gölgeyi alfa ile oy: kırpma maskesi
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).ellipse([c - R + ox, c - R - R * 0.18, c + R + ox, c + R - R * 0.18], fill=255)
        alpha = img.getchannel("A")
        alpha = Image.composite(Image.new("L", img.size, 0), alpha, mask)
        img.putalpha(alpha)
    small = lo(img)
    paste(base, small, (cx - small.width / 2, cy - small.height / 2), a)


# ---------------------------------------------------------------- metin
def text_w(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


@lru_cache(None)
def headline(l1, l2, size=74):
    f = font(F_INTER_XB, size)
    pad = 30
    img = Image.new("RGBA", (W, size * 3 + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    y = pad
    for line, col in ((l1, WHITE), (l2, GOLD)):
        if not line:
            continue
        fs = f
        while text_w(fs, line) > W - 120:
            fs = font(F_INTER_XB, fs.size - 4)
        x = (W - text_w(fs, line)) / 2 - fs.getbbox(line)[0]
        ds.text((x + 3, y + 5), line, font=fs, fill=(0, 0, 0, 150))
        d.text((x, y), line, font=fs, fill=col)
        y += int(size * 1.18)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    sh.alpha_composite(img)
    return sh


def draw_headline(base, l1, l2, t, t_in=0.0, t_out=None, y=250):
    k = ease((t - t_in) / 0.5)
    if t_out is not None:
        k *= 1 - ease((t - t_out) / 0.35)
    if k <= 0:
        return
    img = headline(l1, l2)
    paste(base, img, (0, y + 28 * (1 - k)), k)


@lru_cache(None)
def pill(text):
    f = font(F_INTER_B, 27)
    tw = text_w(f, text)
    w, h = tw + 64, 58
    img, d = hi(w, h)
    d.rounded_rectangle([2, 2, w * 2 - 2, h * 2 - 2], radius=h, fill=(18, 28, 66, 225),
                        outline=GOLD + (200,), width=3)
    img = lo(img)
    ImageDraw.Draw(img).text((32 - f.getbbox(text)[0], 14), text, font=f, fill=GOLD)
    return img


def draw_pill(base, a=1.0):
    p = pill("ALLAH NEDEN BAZEN GECİKTİRİR?")
    paste(base, p, ((W - p.width) / 2, 150), a)


def wrap(f, text, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if text_w(f, cand) <= maxw:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


@lru_cache(None)
def card(source, arabic, meaning):
    cw = 950
    f_src = font(F_INTER_B, 27)
    f_tr = font(F_SERIF_I, 46)
    f_ar = font(F_AR, 66)
    while f_ar.getbbox(arabic, direction="rtl", language="ar")[2] > cw - 90:
        f_ar = font(F_AR, f_ar.size - 2)
    tr_lines = wrap(f_tr, meaning, cw - 110)
    ar_h = 130
    ch = 70 + ar_h + 22 + len(tr_lines) * 58 + 50
    img, d = hi(cw, ch)
    d.rounded_rectangle([3, 3, cw * 2 - 3, ch * 2 - 3], radius=36, fill=(15, 24, 58, 238),
                        outline=GOLD + (255,), width=5)
    img = lo(img)
    d = ImageDraw.Draw(img)
    d.text(((cw - text_w(f_src, source)) / 2, 34), source, font=f_src, fill=GOLD)
    ab = f_ar.getbbox(arabic, direction="rtl", language="ar")
    d.text(((cw - (ab[2] - ab[0])) / 2 - ab[0], 78 + (ar_h - (ab[3] - ab[1])) / 2 - ab[1]),
           arabic, font=f_ar, fill=WHITE, direction="rtl", language="ar")
    y = 70 + ar_h + 22
    for ln in tr_lines:
        d.text(((cw - text_w(f_tr, ln)) / 2, y), ln, font=f_tr, fill=WHITE)
        y += 58
    return img


def draw_card(base, args, t, t_in=0.1, t_out=None, y=240):
    k = ease((t - t_in) / 0.55)
    if t_out is not None:
        k *= 1 - ease((t - t_out) / 0.4)
    if k <= 0:
        return
    c = card(*args)
    paste(base, c, ((W - c.width) / 2, y + 30 * (1 - k)), k)


@lru_cache(None)
def label(text, size=34, col=WHITE):
    f = font(F_INTER_SB, size)
    lines = text.split("\n")
    w = max(text_w(f, l) for l in lines) + 20
    img = Image.new("RGBA", (w, int(size * 1.3) * len(lines) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        d.text(((w - text_w(f, l)) / 2, i * int(size * 1.3)), l, font=f, fill=col)
    return img


# ---------------------------------------------------------------- sahneler
def scene0(t, d):
    """Gün batımı → gece. Tepede ağacın altında dua eden siluet."""
    k = ease(t / 3.2)
    base = sky([(SUNSET, 0), (NIGHT, k)])
    paste(base, stars_layer(), a=k)
    draw_twinkles(base, t, k)
    # batan güneş
    sy = lerp(1240, 1420, ease(t / 3.5))
    img, dd = hi(260, 260)
    dd.ellipse([20, 20, 500, 500], fill=(255, 205, 130, 255))
    paste(base, lo(img), (780 - 130, sy - 130), 1 - ease((t - 2.2) / 1.5))
    # ay
    draw_crescent(base, 820, 720, 62, 0.42, NIGHT, a=ease((t - 2.4) / 1.2))
    # uzak tepeler + yakın tepe
    img, dd = hi(W, 920)
    pts = [(0, 300)] + [(x, 260 + 26 * math.sin(x / 120 + 1)) for x in range(0, W + 30, 30)] + [(W, 920), (0, 920)]
    dd.polygon([(x * 2, y * 2) for x, y in pts], fill=SIL2 + (255,))
    dd.ellipse([-500 * 2, 380 * 2, 1300 * 2, 1500 * 2], fill=SIL + (255,))
    # ağaç gövdesi ve dalları
    s = 2
    dd.polygon([(180 * s, 470 * s), (250 * s, 470 * s), (238 * s, 300 * s), (300 * s, 120 * s),
                (276 * s, 110 * s), (214 * s, 260 * s), (140 * s, 140 * s), (118 * s, 154 * s), (196 * s, 310 * s)],
               fill=SIL + (255,))
    random.seed(11)
    for _ in range(80):
        x = random.gauss(220, 95)
        y = random.gauss(105, 42)
        r = random.uniform(26, 46)
        dd.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=SIL + (255,))
    # siluet: oturan, elleri dua için kalkık
    px, py = 600, 392
    dd.ellipse([(px - 20) * s, (py - 92) * s, (px + 20) * s, (py - 52) * s], fill=SIL + (255,))
    dd.polygon([((px - 26) * s, (py - 50) * s), ((px + 22) * s, (py - 50) * s), ((px + 40) * s, py * s),
                ((px - 44) * s, py * s)], fill=SIL + (255,))
    dd.line([((px + 14) * s, (py - 44) * s), ((px + 50) * s, (py - 62) * s), ((px + 58) * s, (py - 92) * s)],
            fill=SIL + (255,), width=13 * s, joint="curve")
    dd.ellipse([(px + 49) * s, (py - 106) * s, (px + 67) * s, (py - 82) * s], fill=SIL + (255,))
    layer = lo(img)
    # ağaçta ay ışığı alan altın yapraklar
    lv = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lv)
    random.seed(5)
    for _ in range(30):
        x, y = random.gauss(220, 95), random.gauss(100, 42)
        ld.ellipse([x - 7, y - 4, x + 7, y + 4], fill=GOLD + (int(200 * k),))
    layer.alpha_composite(lv)
    paste(base, layer, (0, 1000))
    draw_headline(base, "DUA ETTİN, BEKLEDİN...", "AMA CEVAP GECİKTİ", t, 0.3, at(4.6))
    draw_headline(base, "ALLAH NEDEN", "BAZEN GECİKTİRİR?", t, at(4.9))
    return base


def hourglass(base, p, t):
    cx, cy, hh, hw = 540, 1000, 250, 150
    img, d = hi(420, 640)
    s = 2
    ox, oy = 210, 320
    P = lambda x, y: ((ox + x) * s, (oy + y) * s)
    # cam (yarı saydam)
    glass = [P(-hw + 10, -hh + 25), P(hw - 10, -hh + 25), P(14, -8), P(14, 8), P(hw - 10, hh - 25),
             P(-hw + 10, hh - 25), P(-14, 8), P(-14, -8)]
    d.polygon(glass, fill=(120, 150, 230, 26), outline=(230, 236, 255, 150))
    # üst kum
    top_h = (hh - 40) * (1 - p)
    if top_h > 2:
        yt = -10 - top_h
        wt = (hw - 14) * (top_h / (hh - 35))
        d.polygon([P(-wt, yt), P(wt, yt), P(6, -10), P(-6, -10)], fill=GOLD + (255,))
    # akan kum
    if 0.01 < p < 0.995:
        d.line([P(0, -10), P(0, hh - 30 - (hh - 40) * p * 0.85)], fill=GOLD + (255,), width=6)
    # alt kum yığını
    bh = (hh - 45) * p
    if bh > 2:
        wb = (hw - 14)
        d.polygon([P(-wb, hh - 27), P(wb, hh - 27), P(wb * 0.55, hh - 27 - bh * 0.6), P(0, hh - 27 - bh),
                   P(-wb * 0.55, hh - 27 - bh * 0.6)], fill=GOLD + (255,))
    # çerçeve
    for yy in (-hh, hh - 30):
        d.rounded_rectangle([P(-hw - 20, yy)[0], P(0, yy)[1], P(hw + 20, 0)[0], P(0, yy + 30)[1]],
                            radius=16, fill=(170, 120, 40, 255))
    for xx in (-hw - 6, hw - 6):
        d.rounded_rectangle([P(xx, 0)[0], P(0, -hh + 20)[1], P(xx + 12, 0)[0], P(0, hh - 20)[1]],
                            radius=10, fill=(150, 104, 34, 255))
    small = lo(img)
    # yumuşak ışık
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - 230, cy - 230, cx + 230, cy + 230], fill=GOLD + (40,))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    paste(base, small, (cx - ox, cy - oy))


def scene1(t, d):
    """Hadis: acele etmedikçe… Kum saati sabırla akar."""
    base = NIGHT.copy()
    paste(base, stars_layer())
    draw_twinkles(base, t)
    draw_skyline(base)
    hourglass(base, ease(t / d) * 0.85 + 0.05, t)
    draw_pill(base)
    draw_card(base, ("BUHÂRÎ, DAAVÂT 22  ·  MÜSLİM, ZİKİR 90",
                     "يُسْتَجَابُ لِأَحَدِكُمْ مَا لَمْ يَعْجَلْ",
                     "“Sizden biri ‘Dua ettim de kabul olunmadı’ diye acele etmedikçe, duası kabul olunur.”"),
              t, 0.05)
    return base


@lru_cache(None)
def lantern(lit_q):
    """lit_q: 0..10 aydınlık seviyesi (önbellek için tamsayı)."""
    lit = lit_q / 10
    w, h = 200, 330
    img, d = hi(w, h)
    s = 2
    cx = w / 2
    body = lerp_c((40, 50, 90), (255, 214, 120), lit)
    # zincir halkası, kapak
    d.ellipse([(cx - 14) * s, 0, (cx + 14) * s, 28 * s], outline=(170, 130, 50, 255), width=5 * s)
    d.polygon([((cx - 22) * s, 30 * s), ((cx + 22) * s, 30 * s), ((cx + 62) * s, 80 * s), ((cx - 62) * s, 80 * s)],
              fill=(160, 118, 40, 255))
    # gövde
    d.rounded_rectangle([(cx - 58) * s, 80 * s, (cx + 58) * s, 270 * s], radius=10 * s, fill=(120, 86, 28, 255))
    d.rounded_rectangle([(cx - 46) * s, 92 * s, (cx + 46) * s, 258 * s], radius=8 * s, fill=body + (255,))
    # kemerli pencere çizgileri
    for xx in (-16, 16):
        d.line([((cx + xx) * s, 100 * s), ((cx + xx) * s, 252 * s)], fill=(120, 86, 28, 255), width=5 * s)
    d.arc([(cx - 46) * s, 92 * s, (cx + 46) * s, 180 * s], 180, 360, fill=(120, 86, 28, 255), width=5 * s)
    if lit > 0.05:
        d.ellipse([(cx - 13) * s, (165 - 26 * lit) * s, (cx + 13) * s, 210 * s], fill=(255, 250, 230, int(255 * lit)))
    # taban
    d.polygon([((cx - 66) * s, 270 * s), ((cx + 66) * s, 270 * s), ((cx + 50) * s, 300 * s), ((cx - 50) * s, 300 * s)],
              fill=(160, 118, 40, 255))
    small = lo(img)
    if lit > 0.05:
        g = Image.new("RGBA", (w + 300, h + 300), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([150 + cx - 120, 150 + 60, 150 + cx + 120, 150 + 300], fill=GOLD + (int(150 * lit),))
        g = g.filter(ImageFilter.GaussianBlur(55))
        g.alpha_composite(small, (150, 150))
        return g, 150
    return small, 0


def scene2(t, d):
    """Üç yol: hemen verilir / ahirete saklanır / kötülük uzaklaştırılır."""
    base = NIGHT.copy()
    paste(base, stars_layer())
    draw_twinkles(base, t)
    draw_skyline(base, 0.9)
    draw_pill(base)
    draw_headline(base, "HİÇBİR DUA", "BOŞA GİTMEZ", t, 0.1)
    times = [at(2.96), at(4.56), at(6.4)]
    labels = ["Hemen\nverilir", "Ahirete\nsaklanır", "Bir kötülük\nuzaklaştırılır"]
    dd = ImageDraw.Draw(base)
    for i, x in enumerate((210, 540, 870)):
        appear = ease((t - 0.3 - i * 0.15) / 0.6)
        lit = ease((t - times[i]) / 0.6)
        dd.line([(x, 0), (x, 760)], fill=(120, 100, 60, int(200 * appear)), width=3)
        img, off = lantern(int(round(lit * 10)))
        sway = 3 * math.sin(t * 1.3 + i)
        paste(base, img, (x - img.width / 2 + sway, 760 - off), appear)
        lb = label(labels[i], 36, WHITE)
        paste(base, lb, (x - lb.width / 2, 1110 + 20 * (1 - lit)), lit)
    src = label("Ahmed b. Hanbel, Müsned, III, 18", 28, (205, 200, 185))
    paste(base, src, ((W - src.width) / 2, 1250), ease((t - times[2] - 0.4) / 0.6))
    return base


def sapling(base, g, t):
    gy = 1330
    img, d = hi(W, 620)
    s = 2
    # toprak
    d.rectangle([0, 0, W * s, 620 * s], fill=(10, 14, 34, 255))
    d.line([(0, 2), (W * s, 2)], fill=(40, 54, 100, 255), width=6)
    # tohum
    d.ellipse([(540 - 20) * s, 22 * s, (540 + 20) * s, 48 * s], fill=(180, 132, 50, 255))
    # kökler
    rg = clamp(g * 1.6)
    if rg > 0:
        for ang, ln in ((-0.5, 110), (0.0, 150), (0.55, 100), (-1.0, 70), (1.1, 80)):
            ex = 540 + math.sin(ang) * ln * rg
            ey = 45 + math.cos(ang) * ln * rg
            d.line([(540 * s, 42 * s), (((540 + ex) / 2 + 8) * s, ((45 + ey) / 2) * s), (ex * s, ey * s)],
                   fill=(150, 112, 50, 230), width=5 * s, joint="curve")
    layer = lo(img)
    paste(base, layer, (0, gy))
    # gövde ve yapraklar
    sg = clamp((g - 0.12) / 0.88)
    if sg > 0:
        img, d = hi(600, 640)
        ox, oy = 300, 640
        P = lambda x, y: ((ox + x) * s, (oy + y) * s)
        hgt = 520 * sg
        pts = [P(math.sin(k / 10 * 2.2) * 18 * sg, -hgt * k / 10) for k in range(11)]
        d.line(pts, fill=(210, 170, 70, 255), width=9 * s, joint="curve")
        leaves = [(0.32, -1), (0.48, 1), (0.62, -1), (0.76, 1), (0.9, -1), (1.0, 1)]
        for pos, side in leaves:
            lk = clamp((sg - pos * 0.85) / 0.18)
            if lk <= 0:
                continue
            x0, y0 = math.sin(pos * 2.2) * 18 * sg, -hgt * pos
            L = 90 * lk
            tip = (x0 + side * L, y0 - L * 0.55)
            mid1 = (x0 + side * L * 0.5, y0 - L * 0.62 - 18 * lk)
            mid2 = (x0 + side * L * 0.55, y0 - L * 0.05 + 6 * lk)
            d.polygon([P(*p) for p in (
                (x0, y0), mid1, tip, mid2)], fill=GOLD + (255,))
        small = lo(img)
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([540 - 260, gy - 120 - hgt, 540 + 260, gy + 40], fill=GOLD + (int(40 * sg),))
        base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(70)))
        paste(base, small, (540 - ox, gy + 6 - oy))


def scene3(t, d):
    """Bakara 216 — toprağın altındaki tohum sessizce filizlenir."""
    base = NIGHT.copy()
    paste(base, stars_layer())
    draw_twinkles(base, t)
    draw_crescent(base, 860, 760, 48, 0.42, NIGHT)
    sapling(base, ease(t / (d * 0.95)), t)
    draw_pill(base)
    draw_card(base, ("BAKARA SÛRESİ, 216",
                     "وَعَسَىٰ أَن تَكْرَهُوا شَيْئًا وَهُوَ خَيْرٌ لَّكُمْ",
                     "“Hoşlanmadığınız bir şey, sizin için hayırlı olabilir. Allah bilir, siz bilmezsiniz.”"),
              t, 0.05)
    return base


def scene4(t, d):
    """Hilal yavaşça dolunaya döner — her şeyin bir vakti var."""
    base = NIGHT.copy()
    paste(base, stars_layer())
    draw_twinkles(base, t)
    ph = lerp(0.35, 2.05, ease(t / (d - 0.3)))
    draw_crescent(base, 540, 1020, 170, ph, NIGHT, glow=lerp(0.6, 1.6, ease(t / d)))
    draw_skyline(base)
    draw_pill(base)
    draw_headline(base, "GECİKME,", "RET DEĞİLDİR", t, 0.1, at(2.4))
    draw_headline(base, "EN GÜZEL VAKİT", "O'NUN TAKDİR ETTİĞİ VAKİTTİR", t, at(2.56))
    return base


@lru_cache(None)
def logo_img(size):
    im = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size * 2 - 1, size * 2 - 1], fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    return im


def scene5(t, d):
    """Şafak söker; Duhâ 5. Sonra logo."""
    k = ease(t / 4.0)
    base = sky([(NIGHT, 0), (DAWN, k)])
    paste(base, stars_layer(), a=1 - k)
    draw_twinkles(base, t, 1 - k)
    sy = lerp(1640, 1420, ease(t / 4.5))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([540 - 300, sy - 300, 540 + 300, sy + 300], fill=(255, 210, 120, int(120 * k)))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    img, dd = hi(300, 300)
    dd.ellipse([20, 20, 580, 580], fill=(255, 222, 150, 255))
    paste(base, lo(img), (540 - 150, sy - 150))
    draw_skyline(base)
    v_end = at(3.52) + 0.5
    draw_pill(base, 1 - ease((t - v_end) / 0.5))
    draw_card(base, ("DUHÂ SÛRESİ, 5",
                     "وَلَسَوْفَ يُعْطِيكَ رَبُّكَ فَتَرْضَىٰ",
                     "“Rabbin sana verecek, sen de razı olacaksın.”"),
              t, 0.05, v_end)
    # kapanış: logo
    e = ease((t - v_end) / 0.8)
    if e > 0:
        ov = Image.new("RGBA", (W, H), NAVY_D + (int(170 * e),))
        base.alpha_composite(ov)
        sz = int(lerp(440, 520, e))
        lg = logo_img(sz)
        paste(base, lg, ((W - sz) / 2, 620 - (sz - 520) / 2), e)
        h1 = label("@birduraktv", 52, GOLD)
        paste(base, h1, ((W - h1.width) / 2, 1190 + 20 * (1 - e)), e)
        h2 = label("Her gün bir durak.", 40, WHITE)
        paste(base, h2, ((W - h2.width) / 2, 1270 + 20 * (1 - e)), ease((t - v_end - 0.4) / 0.8))
    return base


SCENES = [scene0, scene1, scene2, scene3, scene4, scene5]


def frame_at(T):
    i = max(j for j in range(len(STARTS)) if STARTS[j] <= T)
    lt = T - STARTS[i]
    img = SCENES[i](lt, DUR[i])
    if i > 0 and lt < XF:
        prev = SCENES[i - 1](DUR[i - 1] + lt, DUR[i - 1])
        img = Image.blend(prev, img, ease(lt / XF))
    # hafif vinyet
    img.alpha_composite(vignette())
    return img.convert("RGB")


@lru_cache(None)
def vignette():
    y, x = np.mgrid[0:H, 0:W]
    dd = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.72)) ** 2)
    a = (np.clip(dd - 0.45, 0, 1) ** 1.6 * 260).clip(0, 140).astype(np.uint8)
    v = np.zeros((H, W, 4), np.uint8)
    v[..., 3] = a
    return Image.fromarray(v, "RGBA")


# ---------------------------------------------------------------- müzik
SR = 44100


def load_voice(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-af", f"atempo={TEMPO}",
                          "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def make_audio(path):
    n = int(TOTAL * SR) + SR
    tt = np.arange(n) / SR
    music = np.zeros(n)
    # akor yürüyüşü (Re minör): Dm - Bb - F - C - Dm - Gm
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64],
              [50, 57, 62, 65], [43, 55, 58, 62], [46, 53, 58, 62], [50, 57, 62, 69]]
    seg = 6.0
    for ci, ch in enumerate(chords):
        t0 = ci * seg - 1.0
        if t0 > TOTAL:
            break
        i0, i1 = max(0, int(t0 * SR)), min(n, int((t0 + seg + 3.0) * SR))
        if i1 <= i0:
            continue
        lt = tt[i0:i1] - t0
        env = np.clip(lt / 2.0, 0, 1) * np.clip((seg + 3.0 - lt) / 3.0, 0, 1)
        env = env ** 1.5
        for note in ch:
            f = midi(note)
            for det, amp in ((0.0, 1.0), (0.18, 0.6), (-0.21, 0.6)):
                music[i0:i1] += amp * env * np.sin(2 * np.pi * (f + det) * lt + note)
            music[i0:i1] += 0.18 * env * np.sin(2 * np.pi * f * 2 * lt)
    music *= 0.035
    # tremolo ile yavaş nefes
    music *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.12 * tt)
    # çan / celesta notaları (Re minör pentatonik)
    rng = np.random.default_rng(4)
    scale = [62, 65, 67, 69, 72, 74, 77]
    t_note = 1.2
    while t_note < TOTAL - 1:
        f = midi(rng.choice(scale) + 12)
        i0 = int(t_note * SR)
        ln = int(3.5 * SR)
        lt = np.arange(min(ln, n - i0)) / SR
        tone = (np.sin(2 * np.pi * f * lt) + 0.3 * np.sin(2 * np.pi * f * 2.01 * lt)) * np.exp(-lt * 1.6)
        tone *= np.clip(lt / 0.01, 0, 1)
        music[i0:i0 + len(lt)] += 0.022 * tone
        t_note += rng.choice([2.0, 2.5, 3.0])
    # reverb: sentetik IR ile FFT evrişimi
    ir_len = int(2.8 * SR)
    ir = rng.standard_normal(ir_len) * np.exp(-np.arange(ir_len) / SR * 2.4)
    ir[0] = 1.0
    ir /= np.sqrt((ir ** 2).sum())
    L = 1 << int(np.ceil(np.log2(n + ir_len)))
    wet = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir, L), L)[:n]
    music = 0.55 * music + 0.75 * wet
    # dış ses
    voice = np.zeros(n)
    for i, vp in enumerate(VOICES):
        v = load_voice(vp)
        i0 = int((STARTS[i] + VOICE_DELAY) * SR)
        voice[i0:i0 + len(v)] += v[: n - i0]
    voice /= max(1e-6, np.abs(voice).max())
    # müziği sesin altında kıs (ducking)
    win = int(0.25 * SR)
    env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.08, 0, 1)
    duck = np.convolve(duck, np.ones(win) / win, mode="same")
    music /= max(1e-6, np.abs(music).max())
    out = music * 0.30 * duck + voice * 0.92
    # giriş/çıkış
    fade_in = np.clip(tt / 1.2, 0, 1)
    fade_out = np.clip((TOTAL - tt) / 2.0, 0, 1)
    out *= fade_in * fade_out
    out = out[: int(TOTAL * SR)]
    out /= max(1e-6, np.abs(out).max()) / 0.95
    pcm = (out * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- çıktı
def main():
    print(f"Sahne süreleri: {[round(d, 2) for d in DUR]}  toplam: {TOTAL:.2f} sn")
    if PREVIEW:
        prev_dir = HERE / "onizleme"
        prev_dir.mkdir(exist_ok=True)
        for i in range(len(SCENES)):
            for frac in (0.3, 0.85):
                frame_at(STARTS[i] + DUR[i] * frac).save(prev_dir / f"s{i}_{int(frac * 100)}.jpg", quality=85)
        return
    wav = HERE / "_audio.wav"
    make_audio(wav)
    nframes = int(TOTAL * FPS)
    tmp = HERE / "_video.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)],
                         stdin=subprocess.PIPE)
    for f in range(nframes):
        p.stdin.write(frame_at(f / FPS).tobytes())
        if f % 150 == 0:
            print(f"  kare {f}/{nframes}", flush=True)
    p.stdin.close()
    p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
    tmp.unlink()
    wav.unlink()
    print("Hazır:", OUT)


if __name__ == "__main__":
    main()
