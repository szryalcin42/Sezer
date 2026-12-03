#!/usr/bin/env python3
"""Video 1 Reels kapağı (1080x1920). Önemli içerik profil ızgarasında görünen orta 1080x1440 alanda."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import make_video as mv

HERE = Path(__file__).resolve().parent
LOGO = HERE.parent / "logo/final/haklikim_profil_sade.png"
AB = str(HERE.parent / "logo/fonts/ArchivoBlack-Regular.ttf")
W, H = 1080, 1920
YEL, INK, RED, WHITE = (253, 208, 4), (18, 18, 18), (214, 30, 30), (255, 255, 255)


def fit_font(d, text, maxw, start):
    s = start
    while d.textlength(text, font=ImageFont.truetype(AB, s)) > maxw:
        s -= 2
    return ImageFont.truetype(AB, s)


img = Image.new("RGB", (W, H), YEL)
d = ImageDraw.Draw(img)
# hafif ışın deseni
for i in range(24):
    import math
    a0, a1 = i * 15, i * 15 + 7
    d.pieslice((-900, -600, W + 900, H + 600), a0, a1, fill=(255, 216, 40))

# logo
logo = Image.open(LOGO).convert("RGB").resize((230, 230), Image.LANCZOS)
m = Image.new("L", (920, 920), 0)
ImageDraw.Draw(m).ellipse((0, 0, 920, 920), fill=255)
img.paste(logo, ((W - 230) // 2, 240), m.resize((230, 230), Image.LANCZOS))

# başlık
y = 505
for txt, mx, st in [("EŞİNİN TELEFONUNU", 940, 90), ("KARIŞTIRMAK", 940, 120)]:
    f = fit_font(d, txt, mx, st)
    d.text((W / 2 + 5, y + 5), txt, font=f, fill=(150, 110, 0), anchor="ma")
    d.text((W / 2, y), txt, font=f, fill=INK, anchor="ma")
    y += f.size + 14
# SUÇ MU? konuşma balonu
f = ImageFont.truetype(AB, 150)
tw = d.textlength("SUÇ MU?", font=f)
bx0, by0, bx1, by1 = (W - tw) / 2 - 50, y + 10, (W + tw) / 2 + 50, y + 230
d.rounded_rectangle((bx0 + 10, by0 + 12, bx1 + 10, by1 + 12), 36, fill=RED)
d.rounded_rectangle((bx0, by0, bx1, by1), 36, fill=WHITE, outline=INK, width=8)
d.polygon([(bx1 - 190, by1 - 4), (bx1 - 120, by1 + 70), (bx1 - 110, by1 - 4)], fill=WHITE)
d.line([(bx1 - 190, by1 - 2), (bx1 - 120, by1 + 70), (bx1 - 110, by1 - 2)], fill=INK, width=8)
d.text((W / 2, (by0 + by1) / 2 + 6), "SUÇ MU?", font=f, fill=RED, anchor="mm")

# videodan gece sahnesi karesi
fr = mv.render_frame(int((mv.STARTS[1] + 5.2) * mv.FPS))
scene = fr.crop((60, 690, 1020, 1400)).resize((880, 651), Image.LANCZOS)
px, py = (W - 880) // 2, 1060
sh = Image.new("L", (W, H), 0)
ImageDraw.Draw(sh).rounded_rectangle((px + 14, py + 18, px + 894, py + 669), 48, fill=120)
img.paste(INK, (0, 0, W, H), sh.filter(ImageFilter.GaussianBlur(10)))
mk = Image.new("L", (880, 651), 0)
ImageDraw.Draw(mk).rounded_rectangle((0, 0, 879, 650), 44, fill=255)
d = ImageDraw.Draw(img)
d.rounded_rectangle((px - 10, py - 10, px + 890, py + 661), 54, fill=INK)
img.paste(scene, (px, py), mk)

# alt şerit (tam ekranda görünür)
f = ImageFont.truetype(AB, 46)
d.rounded_rectangle((150, 1760, W - 150, 1850), 45, fill=INK)
d.text((W / 2, 1805), "SEN KARAR VER!", font=f, fill=YEL, anchor="mm")

img.save(HERE / "kapak_01_telefon.png")
# ızgara (3:4) önizlemesi
img.crop((0, 240, W, 1680)).resize((540, 720), Image.LANCZOS).save(HERE / "kapak_01_izgara_onizleme.png")
print("tamam")
