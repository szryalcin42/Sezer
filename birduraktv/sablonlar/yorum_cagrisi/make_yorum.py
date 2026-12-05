#!/usr/bin/env python3
"""Birdurak tv: yorum yapmaya davet eden kısa animasyon (≈10 sn).

İki sürüm vardır:
  amin  "Bu duaya sen de ortak ol… Yorumlara bir 'Âmin' bırak."
  soru  "Senin dilinden hiç düşmeyen dua hangisi? Yorumlara yaz…"
  iyilik "Senin hayatında da sessizce iyilik yapan biri oldu mu? Yorumlara yaz…"

Tek başına paylaşılabilir ya da bir Reels'in sonuna eklenebilir.
Kullanım:  python3 make_yorum.py amin|soru|iyilik [--preview]
"""
import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_argv = sys.argv[:]
sys.argv = [sys.argv[0], "--preview"]
_spec = importlib.util.spec_from_file_location(
    "reel01", HERE.parents[1] / "reels" / "01_allah_neden_geciktirir" / "make_reel.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
sys.argv = _argv

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
VARIANT = args[0] if args else "amin"
PREVIEW = "--preview" in sys.argv

W, H = R.W, R.H
ease, lerp, clamp, paste, hi, lo = R.ease, R.lerp, R.clamp, R.paste, R.hi, R.lo
GOLD, GOLD_L, WHITE, NAVY_D = R.GOLD, R.GOLD_L, R.WHITE, R.NAVY_D

LEAD = 0.3   # ses bu saniyede başlar

# Kelime zamanları: ElevenLabs çıktısındaki zaman damgaları (ses başına göre).
V = {
    "amin": dict(
        voice="amin.mp3", end=7.36,
        pill="YORUMLARA YAZ",
        h1=("BU DUAYA", "SEN DE ORTAK OL"), h1_in=0.16,
        h2=("BELKİ DE KABUL OLAN", "SENİN ÂMİNİNDİR"), h2_in=4.75,
        type_at=2.08, send_at=3.25,
        typed="Âmin",
        others=["Âmin", "Âmin, Allah kabul etsin", "Âmin yâ Rabbî", "Âmin, cümlemize"],
        others_at=[3.9, 4.5, 5.15, 5.8],
    ),
    "soru": dict(
        voice="soru.mp3", end=6.56,
        pill="YORUMLARA YAZ",
        h1=("SENİN DİLİNDEN HİÇ", "DÜŞMEYEN DUA HANGİSİ?"), h1_in=0.2,
        h2=("BELKİ BİR KARDEŞİNİN", "KALBİNE İLAÇ OLUR"), h2_in=4.25,
        type_at=3.1, send_at=4.3,
        typed="Rabbenâ âtinâ…",
        others=["Hasbünallâh ve ni'me'l-vekîl", "Rabbi zidnî ilmâ",
                "Yâ Mukallibe'l-kulûb, sebbit kalbî", "Lâ havle ve lâ kuvvete illâ billâh"],
        others_at=[4.9, 5.45, 6.0, 6.55],
    ),
    "iyilik": dict(
        voice="iyilik.mp3", end=7.04,
        pill="YORUMLARA YAZ",
        h1=("SENİN HAYATINDA DA SESSİZCE", "İYİLİK YAPAN BİRİ OLDU MU?"), h1_in=0.24,
        h2=("BELKİ BİR KARDEŞİNE", "İLHAM OLUR"), h2_in=5.2,
        type_at=4.15, send_at=5.3,
        typed="Annem…",
        others=["Babam, kendi lokmasını bize verirdi", "Bir komşumuz, her kış odun getirirdi",
                "Okulda bir öğretmenim", "Adını bile bilmediğim biri"],
        others_at=[5.9, 6.45, 7.0, 7.55],
    ),
}[VARIANT]

TOTAL = LEAD + V["end"] + 2.6
R.TEMPO = 1.0
R.VOICE_DELAY = LEAD
R.VOICES = [HERE / "voice" / V["voice"]]
R.DUR, R.STARTS, R.TOTAL = [TOTAL], [0.0], TOTAL
R.OUT = HERE / f"birduraktv_yorum_{VARIANT}.mp4"
R.HERE, R.PREVIEW = HERE, PREVIEW


def vt(x):   # ses zamanı -> video zamanı
    return x + LEAD


# ---------------------------------------------------------------- parçalar
F_BUB = R.font(R.F_INTER_SB, 42)
F_IN = R.font(R.F_INTER_SB, 42)
LIST_BOTTOM = 1150   # en yeni yorumun alt kenarı
LIST_TOP = 560       # bunun üstüne çıkan yorumlar söner
BUB_H, GAP = 90, 18


def avatar(d, cx, cy, r, s=2):
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=(28, 44, 96, 255),
              outline=GOLD + (230,), width=3 * s)
    # küçük hilal
    rr = r * 0.48
    d.ellipse([(cx - rr) * s, (cy - rr) * s, (cx + rr) * s, (cy + rr) * s], fill=GOLD_L + (255,))
    o = rr * 0.42
    d.ellipse([(cx - rr + o) * s, (cy - rr - o * 0.4) * s, (cx + rr + o) * s, (cy + rr - o * 0.4) * s],
              fill=(28, 44, 96, 255))


_bub_cache = {}


def bubble(text, mine=False):
    key = (text, mine)
    if key in _bub_cache:
        return _bub_cache[key]
    tw = R.text_w(F_BUB, text)
    w = min(W - 120, 92 + tw + 48)
    img, d = hi(w, BUB_H)
    avatar(d, 46, BUB_H / 2, 30)
    fill = (244, 196, 48, 60) if mine else (255, 255, 255, 34)
    out = GOLD + (235,) if mine else (255, 255, 255, 70)
    d.rounded_rectangle([92 * 2, 6 * 2, w * 2 - 2, (BUB_H - 6) * 2], radius=40 * 2, fill=fill, outline=out, width=4)
    img = lo(img)
    ImageDraw.Draw(img).text((118 - F_BUB.getbbox(text)[0], (BUB_H - 48) / 2 - 2), text, font=F_BUB,
                             fill=GOLD_L if mine else WHITE)
    _bub_cache[key] = img
    return img


def comment_icon(size=70, a=1.0, pulse=0.0):
    img, d = hi(size, size)
    s = 2
    pad = 8
    d.rounded_rectangle([pad * s, pad * s, (size - pad) * s, (size - pad - 12) * s], radius=18 * s,
                        outline=GOLD + (255,), width=5 * s)
    d.polygon([(22 * s, (size - pad - 15) * s), (22 * s, (size - 4) * s), (40 * s, (size - pad - 13) * s)],
              fill=GOLD + (255,))
    for i in range(3):
        cx = size / 2 - 14 + i * 14
        cy = (size - 12) / 2 + 1
        rr = 4 + 1.5 * pulse
        d.ellipse([(cx - rr) * s, (cy - rr) * s, (cx + rr) * s, (cy + rr) * s], fill=GOLD + (255,))
    return lo(img)


def input_bar(base, t, y=1205):
    """Alttaki 'yorum ekle' alanı: yazı yazılır, gönder tuşu parlar."""
    k = ease((t - 0.5) / 0.5)
    if k <= 0:
        return
    bw, bh = 960, 118
    img, d = hi(bw, bh)
    d.rounded_rectangle([2, 2, bw * 2 - 2, bh * 2 - 2], radius=bh, fill=(12, 20, 52, 235),
                        outline=GOLD + (210,), width=4)
    # gönder tuşu
    send_k = ease((t - vt(V["send_at"]) + 0.45) / 0.3)
    glow = 0.5 + 0.5 * math.sin(t * 7) if V["type_at"] < t - LEAD < V["send_at"] + 0.2 else 0
    cx, cy, r = bw - 66, bh / 2, 42 + 4 * glow * send_k
    d.ellipse([(cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2],
              fill=(GOLD if send_k > 0 else (60, 72, 120)) + (255,))
    d.polygon([((cx - 14) * 2, (cy - 18) * 2), ((cx + 20) * 2, cy * 2), ((cx - 14) * 2, (cy + 18) * 2),
               ((cx - 6) * 2, cy * 2)], fill=NAVY_D + (255,))
    img = lo(img)
    ic = comment_icon(70, pulse=0.5 + 0.5 * math.sin(t * 4))
    img.alpha_composite(ic, (26, (bh - 70) // 2))
    dd = ImageDraw.Draw(img)
    # yazılan metin
    tt = t - vt(V["type_at"])
    sent = t >= vt(V["send_at"])
    txt = V["typed"]
    if tt < 0 or sent:
        dd.text((118, (bh - 50) / 2), "Yorum ekle…", font=F_IN, fill=(170, 178, 205))
        shown = ""
    else:
        n = min(len(txt), int(tt / 0.75 * len(txt)) + 1)
        shown = txt[:n]
        dd.text((118 - F_IN.getbbox(shown)[0], (bh - 50) / 2), shown, font=F_IN, fill=WHITE)
    if not sent and (int(t * 2.2) % 2 == 0 or 0 <= tt):
        cx0 = 118 + (R.text_w(F_IN, shown) + 6 if shown else 0)
        if tt < 0 or tt > 0:
            dd.rectangle([cx0, bh / 2 - 26, cx0 + 4, bh / 2 + 26], fill=GOLD + (255,))
    paste(base, img, ((W - bw) / 2, y + 40 * (1 - k)), k)


def comments(base, t):
    items = [(vt(V["send_at"]), V["typed"], True)] + \
            [(vt(a), s, False) for a, s in zip(V["others_at"], V["others"])]
    for i, (ta, text, mine) in enumerate(items):
        if t < ta:
            continue
        # sonra gelen her yorum bunu yukarı iter
        push = sum(ease((t - tb) / 0.4) for tb, _, _ in items[i + 1:] if t > tb)
        k = ease((t - ta) / 0.4)
        y = LIST_BOTTOM - BUB_H - push * (BUB_H + GAP) + (1 - k) * 70
        a = k * clamp((y - LIST_TOP + 60) / 120)
        if a <= 0:
            continue
        b = bubble(text, mine)
        x = 60 if not mine else 60
        if mine and k < 1:   # gönderilen yorum alttan yükselir, hafif büyür
            sc = lerp(0.85, 1.0, k)
            b = b.resize((int(b.width * sc), int(b.height * sc)), Image.LANCZOS)
        paste(base, b, (x, y), a)


def sparkles(base, t):
    """Gönder anında altın kıvılcımlar."""
    tt = t - vt(V["send_at"])
    if not 0 <= tt < 1.0:
        return
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for i in range(14):
        ang = i / 14 * 2 * math.pi
        rr = 40 + tt * 260
        x, y = 210 + math.cos(ang) * rr, LIST_BOTTOM - 46 + math.sin(ang) * rr * 0.6
        s = 7 * (1 - tt)
        d.ellipse([x - s, y - s, x + s, y + s], fill=GOLD_L + (int(230 * (1 - tt)),))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5)))


# ---------------------------------------------------------------- sahne
def scene(t, d):
    base = R.NIGHT.copy()
    paste(base, R.stars_layer())
    R.draw_twinkles(base, t)
    R.draw_crescent(base, 860, 560, 56, 0.42, R.NIGHT, glow=0.0)
    R.draw_skyline(base)
    p = R.pill(V["pill"])
    paste(base, p, ((W - p.width) / 2, 150), ease(t / 0.4))
    R.draw_headline(base, *V["h1"], t, vt(V["h1_in"]) - 0.1, t_out=vt(V["h2_in"]) - 0.35)
    R.draw_headline(base, *V["h2"], t, vt(V["h2_in"]))
    comments(base, t)
    sparkles(base, t)
    input_bar(base, t)
    # imza
    e = ease((t - (TOTAL - 2.2)) / 0.6)
    lg = R.logo_img(120)
    paste(base, lg, ((W - 120) / 2, 1540), 0.35 + 0.65 * e)
    h = R.label("@birduraktv", 40, GOLD)
    paste(base, h, ((W - h.width) / 2, 1680), 0.35 + 0.65 * e)
    return base


R.SCENES = [scene]

if __name__ == "__main__":
    if PREVIEW:
        d = HERE / "onizleme"
        d.mkdir(exist_ok=True)
        for tt in (1.5, vt(V["type_at"]) + 0.5, vt(V["send_at"]) + 0.3, vt(V["h2_in"]) + 1.2, TOTAL - 0.3):
            R.frame_at(tt).save(d / f"{VARIANT}_{tt:.1f}.jpg", quality=85)
        print("toplam", round(TOTAL, 2))
    else:
        R.main()
