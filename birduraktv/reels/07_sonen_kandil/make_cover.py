#!/usr/bin/env python3
"""Reels #07 kapak resmi (1080x1920) ve profil ızgarası (3:4) önizlemesi."""
import sys
from pathlib import Path

sys.argv = [sys.argv[0], "--preview"]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_reel as M  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

R, W, H = M.R, M.W, M.H
base = M.interior(0, 0.55, window=False)
M.sofra(base, 0.55)
M.lamp(base, 540, 1430, 1.0, 0.3, 1.3)
f = R.font(R.F_INTER_XB, 120)
fb = R.font(R.F_INTER_XB, 230)
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
rows = [("SÖNEN", R.WHITE, f, 140), ("KANDİL", R.GOLD, fb, 0)]
y = 470
for s, col, ff, step in rows:
    x = (W - R.text_w(ff, s)) / 2 - ff.getbbox(s)[0]
    ds.text((x + 5, y + 8), s, font=ff, fill=(0, 0, 0, 200))
    d.text((x, y), s, font=ff, fill=col)
    y += step
base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
base.alpha_composite(txt)
sub = R.label("Bir iyilik hikâyesi", 46, R.GOLD_L)
base.alpha_composite(sub, ((W - sub.width) // 2, 880))
lg = R.logo_img(84)
tag = R.label("@birduraktv", 36, R.WHITE)
x0 = (W - (lg.width + 16 + tag.width)) / 2
base.alpha_composite(lg, (int(x0), 960))
base.alpha_composite(tag, (int(x0 + lg.width + 16), 960 + (84 - tag.height) // 2 + 4))
base.alpha_composite(R.vignette())
out = base.convert("RGB")
out.save(HERE / "kapak_1080x1920.jpg", quality=95)
out.crop((0, 240, 1080, 1680)).save(HERE / "kapak_izgara_3x4.jpg", quality=95)
print("Hazır")
