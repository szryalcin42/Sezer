#!/usr/bin/env python3
"""Reels #03 kapak resmi (1080x1920) + profil ızgarası (3:4) önizlemesi."""
import sys
from pathlib import Path

sys.argv = [sys.argv[0], "--preview"]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_reel as M  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

R, W, H = M.R, M.W, M.H
base = M.night(1.0)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse([540 - 300, 430 - 300, 540 + 300, 430 + 300], fill=(52, 74, 150, 110))
base.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
R.draw_crescent(base, 560, 430, 115, 0.42, R.NIGHT, glow=0.0)
M.wheat(base, 0.4, y0=M.GROUND + 300, gold=0.85, n=38, seed=7, sway=0.4)
M.ground(base, y=M.GROUND + 290)

f = R.font(R.F_INTER_XB, 128)
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
y = 650
for s, col in (("RIZIK", R.WHITE), ("İÇİN", R.WHITE), ("DUA", R.GOLD)):
    x = (W - R.text_w(f, s)) / 2 - f.getbbox(s)[0]
    ds.text((x + 4, y + 7), s, font=f, fill=(0, 0, 0, 170))
    d.text((x, y), s, font=f, fill=col)
    y += 146
base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
base.alpha_composite(txt)
sub = R.label("Ayet ve hadislerle", 40, R.GOLD_L)
base.alpha_composite(sub, ((W - sub.width) // 2, 1110))
d = ImageDraw.Draw(base)
d.rounded_rectangle([440, 1185, 640, 1191], radius=3, fill=R.GOLD)
lg = R.logo_img(84)
tag = R.label("@birduraktv", 36, R.WHITE)
x0 = (W - (lg.width + 16 + tag.width)) / 2
base.alpha_composite(lg, (int(x0), 1215))
base.alpha_composite(tag, (int(x0 + lg.width + 16), 1215 + (84 - tag.height) // 2 + 4))
base.alpha_composite(R.vignette())
out = base.convert("RGB")
out.save(HERE / "kapak_1080x1920.jpg", quality=95)
out.crop((0, 240, 1080, 1680)).save(HERE / "kapak_izgara_3x4.jpg", quality=95)
print("Hazır")
