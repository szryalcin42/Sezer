import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = "/home/user/Sezer/profil"
S = 2160  # 2x supersample, final 1080
C = S // 2
NAVY_IN = (24, 38, 82)
NAVY_OUT = (7, 12, 32)
GOLD = (244, 196, 48)
GOLD_LIGHT = (255, 226, 130)
WHITE = (250, 248, 240)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def radial_bg(size, inner, outer, center=None):
    img = Image.new("RGB", (size, size), outer)
    px = img.load()
    cx, cy = center or (size / 2, size / 2)
    maxd = size * 0.72
    for y in range(size):
        for x in range(size):
            t = min(1.0, math.hypot(x - cx, y - cy) / maxd)
            t = t ** 1.3
            px[x, y] = tuple(int(inner[i] * (1 - t) + outer[i] * t) for i in range(3))
    return img


def glow(base, layer, radius, strength=1):
    g = layer.filter(ImageFilter.GaussianBlur(radius))
    for _ in range(strength):
        base.alpha_composite(g)


def make_simple():
    small = radial_bg(540, NAVY_IN, NAVY_OUT, (270, 230)).resize((S, S), Image.BICUBIC)
    img = small.convert("RGBA")

    # stars
    random.seed(7)
    stars = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(stars)
    for _ in range(90):
        x, y = random.randint(0, S), random.randint(0, S)
        if math.hypot(x - C, y - C) > 0.9 * C:
            continue
        r = random.choice([2, 2, 3, 3, 4, 5])
        a = random.randint(90, 230)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 245, 220, a))
    img.alpha_composite(stars)

    # crescent (top centre)
    moon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    mx, my, mr = C + 30, 520, 175
    md.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=GOLD_LIGHT + (255,))
    md.ellipse([mx - mr + 70, my - mr - 35, mx + mr + 70, my + mr - 35], fill=(0, 0, 0, 0))
    glow(img, moon, 40, 2)
    img.alpha_composite(moon)
    # small star beside crescent
    sd = ImageDraw.Draw(img)
    sx, sy = mx + 185, my + 40
    pts = []
    for k in range(10):
        ang = -math.pi / 2 + k * math.pi / 5
        rr = 34 if k % 2 == 0 else 13
        pts.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
    sd.polygon(pts, fill=GOLD_LIGHT)

    # wordmark "Birdurak"
    font = ImageFont.truetype(SERIF, 400)
    text = "Birdurak"
    bbox = font.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = C - tw // 2 - bbox[0], 830 - bbox[1]
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((tx + 10, ty + 14), text, font=font, fill=(0, 0, 0, 170))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(img).text((tx, ty), text, font=font, fill=WHITE)

    # gold swoosh under the word
    sw = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    swd = ImageDraw.Draw(sw)
    y0 = ty + bbox[3] + 95
    left, right = C - 560, C + 560
    top_pts, bot_pts = [], []
    for i in range(101):
        t = i / 100
        x = left + (right - left) * t
        curve = -60 * math.sin(math.pi * t) * 0.6 - 40 * t
        thick = 22 * math.sin(math.pi * t) ** 0.8
        top_pts.append((x, y0 + curve - thick / 2))
        bot_pts.append((x, y0 + curve + thick / 2))
    swd.polygon(top_pts + bot_pts[::-1], fill=GOLD + (255,))
    glow(img, sw, 12)
    img.alpha_composite(sw)

    # yellow play badge with "tv"
    badge = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bcx, bcy, bs = C, 1560, 260
    tri = [(bcx - bs * 0.85, bcy - bs), (bcx - bs * 0.85, bcy + bs), (bcx + bs * 1.05, bcy)]
    # rounded triangle: draw polygon then thick outline joint
    bd.polygon(tri, fill=GOLD + (255,))
    bd.line(tri + [tri[0]], fill=GOLD + (255,), width=90, joint="curve")
    for p in tri:
        bd.ellipse([p[0] - 45, p[1] - 45, p[0] + 45, p[1] + 45], fill=GOLD + (255,))
    glow(img, badge, 30)
    img.alpha_composite(badge)
    tvf = ImageFont.truetype(SANS, 250)
    tb = tvf.getbbox("tv")
    ImageDraw.Draw(img).text(
        (bcx - 60 - (tb[2] - tb[0]) // 2 - tb[0], bcy - (tb[3] - tb[1]) // 2 - tb[1] - 10),
        "tv", font=tvf, fill=(14, 22, 52))

    # gold ring, inset so Instagram's circle crop keeps it whole
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    R = int(C * 0.90)
    ImageDraw.Draw(ring).ellipse([C - R, C - R, C + R, C + R], outline=GOLD + (255,), width=22)
    glow(img, ring, 25, 2)
    img.alpha_composite(ring)

    return img.convert("RGB").resize((1080, 1080), Image.LANCZOS)


def make_padded(src_path):
    src = Image.open(src_path).convert("RGB")
    size = 1080
    bg = radial_bg(size // 2, (14, 22, 52), NAVY_OUT).resize((size, size), Image.BICUBIC)
    inner = int(size * 0.88)
    s = src.resize((inner, inner), Image.LANCZOS)
    # keep only the round part of the original so its corners don't show
    mask = Image.new("L", (inner * 4, inner * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, inner * 4 - 1, inner * 4 - 1], fill=255)
    mask = mask.resize((inner, inner), Image.LANCZOS)
    off = (size - inner) // 2
    bg.paste(s, (off, off), mask)
    return bg


def preview(images, labels):
    W = 1500
    sheet = Image.new("RGB", (W, 420 * len(images) + 40), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    lf = ImageFont.truetype(SANS, 34)
    for row, (im, lab) in enumerate(zip(images, labels)):
        y = 40 + row * 420
        d.text((40, y), lab, font=lf, fill=(30, 30, 30))
        x = 40
        for sz in (300, 150, 110, 56, 32):
            m = Image.new("L", (sz * 4, sz * 4), 0)
            ImageDraw.Draw(m).ellipse([0, 0, sz * 4 - 1, sz * 4 - 1], fill=255)
            m = m.resize((sz, sz), Image.LANCZOS)
            sheet.paste(im.resize((sz, sz), Image.LANCZOS), (x, y + 50), m)
            d.text((x, y + 50 + sz + 6), f"{sz}px", font=ImageFont.truetype(SANS, 22), fill=(110, 110, 110))
            x += sz + 60
    return sheet


if __name__ == "__main__":
    import os, sys
    os.makedirs(OUT, exist_ok=True)
    simple = make_simple()
    simple.save(f"{OUT}/birduraktv-profil-sade.png")
    padded = make_padded(sys.argv[1])
    padded.save(f"{OUT}/birduraktv-profil-mevcut-duzeltilmis.png")
    preview([simple, padded, Image.open(sys.argv[1]).convert("RGB")],
            ["A) Sade profil önerisi", "B) Mevcut logo, kenar boşluklu", "Şu anki hâli"]).save(
        f"{OUT}/onizleme-boyutlar.png")
