#!/usr/bin/env python3
"""HAKLI KİM? logo konseptleri. Çıktılar: konsept_*.png (1080x1080) ve sunum.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops

HERE = Path(__file__).resolve().parent
OUT = HERE
RED, BLUE, YEL, INK, WHITE = (255, 59, 47), (39, 71, 255), (255, 212, 0), (18, 18, 18), (255, 255, 255)
ARCHIVO = str(HERE / "fonts/ArchivoBlack-Regular.ttf")
ANTON = str(HERE / "fonts/Anton-Regular.ttf")
SS = 4          # süper örnekleme
N = 1080 * SS


def font(p, s):
    return ImageFont.truetype(p, int(s * SS))


def mask():
    return Image.new("L", (N, N), 0)


def k(*v):
    return [x * SS for x in v]


def text_mask(txt, f, cx, cy):
    m = mask()
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=f)
    d.text((cx * SS - (x0 + x1) / 2, cy * SS - (y0 + y1) / 2), txt, font=f, fill=255)
    return m


def fill(img, m, col):
    img.paste(Image.new(img.mode, img.size, col + ((255,) if img.mode == "RGBA" else ())), (0, 0), m)


def fit(layer, bg, size=780, cy=540):
    """Şeffaf katmanı kırp, daire içine sığacak boyuta getirip ortala."""
    bb = layer.getbbox()
    layer = layer.crop(bb)
    sc = size * SS / max(layer.size)
    layer = layer.resize((int(layer.width * sc), int(layer.height * sc)), Image.LANCZOS)
    img = Image.new("RGB", (N, N), bg)
    img.paste(layer, ((N - layer.width) // 2, cy * SS - layer.height // 2), layer)
    return img


def finish(img, name):
    img = img.resize((1080, 1080), Image.LANCZOS)
    img.save(OUT / name)
    return img


# 1 · Karşı karşıya iki konuşma balonu, kesişimleri sarı
def konsept_balon(bg=INK):
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    a, b = mask(), mask()
    da, db = ImageDraw.Draw(a), ImageDraw.Draw(b)
    da.ellipse(k(110, 250, 650, 730), fill=255)
    da.polygon(k(200, 640, 140, 880, 360, 700), fill=255)
    db.ellipse(k(430, 350, 970, 830), fill=255)
    db.polygon(k(880, 740, 940, 980, 720, 800), fill=255)
    both = ImageChops.multiply(a, b)
    fill(img, a, RED)
    fill(img, b, BLUE)
    fill(img, both, YEL)
    f = font(ARCHIVO, 230)
    fill(img, text_mask("A", f, 285, 470), WHITE)
    fill(img, text_mask("B", f, 800, 610), WHITE)
    fill(img, text_mask("?", font(ARCHIVO, 200), 540, 545), INK)
    return fit(img, bg, 800, 545)


# 2 · Çaprazlama bölünmüş daire ve H?
def konsept_bolunmus():
    img = Image.new("RGB", (N, N), WHITE)
    d = ImageDraw.Draw(img)
    d.polygon(k(0, 0, 1080, 0, 0, 1080), fill=RED)
    d.polygon(k(1080, 0, 1080, 1080, 0, 1080), fill=BLUE)
    d.line(k(1080, 0, 0, 1080), fill=WHITE, width=18 * SS)
    f = font(ARCHIVO, 470)
    m = text_mask("H?", f, 540, 560)
    # gölge
    sh = Image.new("L", (N, N), 0)
    sh.paste(m, (14 * SS, 14 * SS))
    fill(img, sh, INK)
    fill(img, m, WHITE)
    return img


# 3 · Yazı logo: HAKLI / KİM? — soru işareti yarı kırmızı yarı mavi
def konsept_yazi(bg=INK, ink=WHITE):
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    f = font(ANTON, 330)
    fill(img, text_mask("HAKLI", f, 540, 330), ink)
    km = text_mask("KİM", f, 450, 720)
    fill(img, km, ink)
    q = text_mask("?", f, 540, 540)
    bb = q.getbbox()
    qw, qh = bb[2] - bb[0], bb[3] - bb[1]
    qm = mask()
    kb = km.getbbox()
    ox, oy = kb[2] + 30 * SS, kb[3] - qh
    qm.paste(q.crop(bb), (ox, oy))
    left, right = mask(), mask()
    ImageDraw.Draw(left).rectangle((0, 0, ox + qw // 2, N), fill=255)
    ImageDraw.Draw(right).rectangle((ox + qw // 2, 0, N, N), fill=255)
    fill(img, ImageChops.multiply(qm, left), RED)
    fill(img, ImageChops.multiply(qm, right), BLUE)
    return fit(img, bg, 640)


def circle(im, s):
    im = im.resize((s, s), Image.LANCZOS)
    m = Image.new("L", (s * 4, s * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s * 4, s * 4), fill=255)
    return im, m.resize((s, s), Image.LANCZOS)


def sheet(items):
    cw, pad = 620, 40
    W = len(items) * cw + pad
    H = 1060
    sh = Image.new("RGB", (W, H), (244, 244, 246))
    d = ImageDraw.Draw(sh)
    tf = ImageFont.truetype(ARCHIVO, 34)
    sf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    for i, (title, desc, im) in enumerate(items):
        x = pad + i * cw
        sh.paste(im.resize((cw - pad, cw - pad), Image.LANCZOS), (x, pad))
        d.text((x, cw + 10), title, font=tf, fill=INK)
        d.text((x, cw + 60), desc, font=sf, fill=(90, 90, 98))
        y = cw + 120
        # Instagram profil önizlemeleri: açık ve koyu zemin
        for j, (bgc, s) in enumerate([((255, 255, 255), 170), ((0, 0, 0), 170)]):
            bx = x + j * 290
            d.rounded_rectangle((bx, y, bx + 270, y + 250), 20, fill=bgc)
            c, m = circle(im, s)
            sh.paste(c, (bx + 50, y + 20), m)
            c2, m2 = circle(im, 44)
            sh.paste(c2, (bx + 20, y + 196), m2)
            d.text((bx + 76, y + 206), "haklikim", font=sf, fill=(140, 140, 140) if j else INK)
    sh.save(OUT / "sunum.png")


if __name__ == "__main__":
    a = finish(konsept_balon(), "konsept_1_balonlar.png")
    b = finish(konsept_bolunmus(), "konsept_2_bolunmus.png")
    c = finish(konsept_yazi(), "konsept_3_yazi.png")
    sheet([("1 · Karşı karşıya", "İki taraf konuşuyor, kesiştikleri yer soru.", a),
           ("2 · İkiye bölünmüş", "Kırmızı ve mavi köşe, ortada H?", b),
           ("3 · Yazı logo", "Soru işareti iki tarafın rengini taşıyor.", c)])
    print("tamam")
