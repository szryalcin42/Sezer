#!/usr/bin/env python3
"""Reels #02 kapak resmi (1080x1920) + profil ızgarası (3:4) önizlemesi."""
import sys
from pathlib import Path

sys.argv = [sys.argv[0], "--preview"]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_reel as M  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

R, W, H = M.R, M.W, M.H

base = R.NIGHT.copy()
R.paste(base, R.stars_layer())
R.draw_twinkles(base, 1.0)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse([540 - 300, 430 - 300, 540 + 300, 430 + 300], fill=(52, 74, 150, 110))
base.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
R.draw_crescent(base, 560, 430, 115, 0.42, R.NIGHT, glow=0.0)
st, oy = M.street(0, sacks=(0, 1, 0), lit=(0.0, 1.0, 0.0))
R.paste(base, st, (0, oy + 190))

f = R.font(R.F_INTER_XB, 116)
lines = [("HERKESİN", R.WHITE), ("BİLMEDİĞİ", R.WHITE), ("BİR İYİLİK", R.GOLD)]
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
y = 640
for s, col in lines:
    x = (W - R.text_w(f, s)) / 2 - f.getbbox(s)[0]
    ds.text((x + 4, y + 7), s, font=f, fill=(0, 0, 0, 170))
    d.text((x, y), s, font=f, fill=col)
    y += 136
base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
base.alpha_composite(txt)

d = ImageDraw.Draw(base)
d.rounded_rectangle([440, 1062, 640, 1068], radius=3, fill=R.GOLD)
lg = R.logo_img(84)
tag = R.label("@birduraktv", 36, R.WHITE)
x0 = (W - (lg.width + 16 + tag.width)) / 2
base.alpha_composite(lg, (int(x0), 1092))
base.alpha_composite(tag, (int(x0 + lg.width + 16), 1092 + (84 - tag.height) // 2 + 4))

base.alpha_composite(R.vignette())
out = base.convert("RGB")
out.save(HERE / "kapak_1080x1920.jpg", quality=95)
out.crop((0, 240, 1080, 1680)).save(HERE / "kapak_izgara_3x4.jpg", quality=95)
print("Hazır")
