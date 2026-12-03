#!/usr/bin/env python3
"""Reels #01 kapak resmi (1080x1920). Başlık, profil ızgarasının 3:4 kırpmasında
(ortadaki 1080x1440) tam görünecek şekilde yerleştirilir."""
import sys
from pathlib import Path

sys.argv = [sys.argv[0], "--preview"]  # make_reel'i içe aktarırken video üretmesin
import make_reel as R  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

HERE = Path(__file__).resolve().parent
W, H = R.W, R.H

base = R.NIGHT.copy()
R.paste(base, R.stars_layer())
R.draw_twinkles(base, 1.0)
# büyük hilal ve sıcak ışık
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse([540 - 330, 640 - 330, 540 + 330, 640 + 330], fill=(52, 74, 150, 110))
base.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))
R.draw_crescent(base, 560, 640, 150, 0.42, R.NIGHT, glow=0.0)
sk, top = R.skyline()
R.paste(base, sk, (0, top + 150))

# başlık: 3 satır, son satır altın
f = R.font(R.F_INTER_XB, 112)
lines = [("ALLAH NEDEN", R.WHITE), ("BAZEN", R.WHITE), ("GECİKTİRİR?", R.GOLD)]
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
y = 880
for s, col in lines:
    fs = f
    while R.text_w(fs, s) > W - 110:
        fs = R.font(R.F_INTER_XB, fs.size - 4)
    x = (W - R.text_w(fs, s)) / 2 - fs.getbbox(s)[0]
    ds.text((x + 4, y + 7), s, font=fs, fill=(0, 0, 0, 170))
    d.text((x, y), s, font=fs, fill=col)
    y += 132
base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
base.alpha_composite(txt)

# altın çizgi + küçük logo imzası
d = ImageDraw.Draw(base)
d.rounded_rectangle([440, 1290, 640, 1296], radius=3, fill=R.GOLD)
lg = R.logo_img(96)
tag = R.label("@birduraktv", 40, R.WHITE)
total = lg.width + 18 + tag.width
x0 = (W - total) / 2
base.alpha_composite(lg, (int(x0), 1330))
base.alpha_composite(tag, (int(x0 + lg.width + 18), 1330 + (96 - tag.height) // 2 + 4))

base.alpha_composite(R.vignette())
out = base.convert("RGB")
out.save(HERE / "kapak_1080x1920.jpg", quality=95)
out.crop((0, 240, 1080, 1680)).save(HERE / "kapak_izgara_3x4.jpg", quality=95)
print("Hazır")
