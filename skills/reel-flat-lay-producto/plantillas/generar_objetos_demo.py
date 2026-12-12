#!/usr/bin/env python3
"""Genera por código objetos cenitales de demostración (PNG con alfa) para probar la plantilla
sin fotos: taza, rodaja de limón, galleta, hoja, lata, frasco de miel, bolsita de té, cuchara
y un logotipo de marca inventada. Todo es material propio (CC0).

Uso: python3 generar_objetos_demo.py carpeta_salida "NOMBRE MARCA"
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
F_OSW = os.path.join(AQUI, "..", "assets", "fuentes", "Oswald.ttf")
F_SER = os.path.join(AQUI, "..", "assets", "fuentes", "InstrumentSerif-Regular.ttf")
S = 1000  # lienzo de trabajo (se reduce con antialias)


def lienzo(w=S, h=S):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def radial(size, c_in, c_out, cx=0.45, cy=0.4, pot=1.2):
    """Degradado radial RGBA para sombrear superficies redondas (luz arriba-izquierda)."""
    w, h = (size, size) if isinstance(size, int) else size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) / max(w, h)
    r = np.clip(np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / 0.75, 0, 1) ** pot
    a, b = np.array(c_in, np.float32), np.array(c_out, np.float32)
    img = a * (1 - r[..., None]) + b * r[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def ruido(im, k=6, seed=1):
    a = np.array(im).astype(np.int16)
    r = np.random.default_rng(seed).integers(-k, k + 1, a.shape[:2])
    a[..., :3] = np.clip(a[..., :3] + r[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8))


def final(im, px):
    return im.resize((px, round(px * im.height / im.width)), Image.LANCZOS)


def taza():
    im = lienzo(1300, 1000)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([830, 420, 1180, 580], 80, fill=(236, 232, 226, 255))  # asa
    d.rounded_rectangle([900, 465, 1130, 535], 40, fill=(0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([60, 60, 940, 940], fill=255)
    im.paste(radial((1300, 1000), (250, 248, 244), (205, 200, 192), 0.33, 0.33), (0, 0), m)
    m2 = Image.new("L", im.size, 0)
    ImageDraw.Draw(m2).ellipse([150, 150, 850, 850], fill=255)
    im.paste(radial((1300, 1000), (196, 128, 52), (120, 64, 22), 0.3, 0.3), (0, 0), m2)  # té
    hl = lienzo(1300, 1000)
    ImageDraw.Draw(hl).ellipse([260, 230, 470, 330], fill=(255, 240, 210, 70))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(18)))
    return ruido(im, 3)


def limon():
    im = lienzo()
    d = ImageDraw.Draw(im)
    d.ellipse([40, 40, 960, 960], fill=(236, 196, 40, 255))
    d.ellipse([80, 80, 920, 920], fill=(250, 240, 200, 255))
    for k in range(10):
        a0, a1 = k * 36 + 3, (k + 1) * 36 - 3
        d.pieslice([120, 120, 880, 880], a0, a1, fill=(246, 222, 90, 255))
    d.ellipse([465, 465, 535, 535], fill=(250, 240, 200, 255))
    for k in range(60):
        a = random.Random(k).uniform(0, 2 * math.pi)
        rr = random.Random(k + 99).uniform(120, 360)
        x, y = 500 + rr * math.cos(a), 500 + rr * math.sin(a)
        d.ellipse([x - 9, y - 4, x + 9, y + 4], fill=(255, 246, 170, 200))
    return ruido(im, 4)


def galleta():
    im = lienzo()
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(80):
        a = k / 80 * 2 * math.pi
        r = 440 + 18 * math.sin(a * 7) + random.Random(k).uniform(-10, 10)
        pts.append((500 + r * math.cos(a), 500 + r * math.sin(a)))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    im.paste(radial(S, (222, 168, 98), (176, 116, 56)), (0, 0), m)
    d = ImageDraw.Draw(im)
    for k in range(14):
        r = random.Random(k * 7)
        x, y = r.uniform(250, 750), r.uniform(250, 750)
        s = r.uniform(25, 45)
        d.ellipse([x - s, y - s * 0.8, x + s, y + s * 0.8], fill=(84, 48, 28, 255))
    return ruido(im, 10)


def hoja():
    im = lienzo(600, 1200)
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(60):
        t = k / 59
        y = 80 + t * 900
        w = 230 * math.sin(math.pi * t) ** 0.8
        pts.append((300 + w, y))
    pts += [(600 - x, y) for x, y in reversed(pts)]
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    g = Image.new("RGBA", im.size, (78, 128, 62, 255))
    im.paste(g, (0, 0), m)
    d.line([(300, 70), (300, 1160)], fill=(150, 190, 120, 255), width=12)
    for k in range(7):
        y = 200 + k * 110
        d.line([(300, y), (300 + 170 * math.sin(math.pi * (y - 80) / 900), y - 70)], fill=(120, 170, 96, 255), width=6)
        d.line([(300, y), (300 - 170 * math.sin(math.pi * (y - 80) / 900), y - 70)], fill=(120, 170, 96, 255), width=6)
    return ruido(im, 5)


def lata(marca):
    im = lienzo()
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([30, 30, 970, 970], fill=255)
    im.paste(radial(S, (60, 92, 74), (28, 50, 40)), (0, 0), m)
    d = ImageDraw.Draw(im)
    for r_, a in [(470, 120), (440, 70), (405, 60)]:
        d.ellipse([500 - r_, 500 - r_, 500 + r_, 500 + r_], outline=(220, 200, 150, a), width=6)
    f = ImageFont.truetype(F_OSW, 120)
    for i, ln in enumerate(marca.split()[:2]):
        w = d.textlength(ln, font=f)
        d.text((500 - w / 2, 330 + i * 150), ln, font=f, fill=(236, 220, 176, 255))
    f2 = ImageFont.truetype(F_SER, 60)
    w = d.textlength("té de hojas", font=f2)
    d.text((500 - w / 2, 640), "té de hojas", font=f2, fill=(236, 220, 176, 255))
    return ruido(im, 4)


def miel():
    im = lienzo()
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([60, 60, 940, 940], fill=255)
    im.paste(radial(S, (214, 160, 52), (150, 96, 20)), (0, 0), m)
    d = ImageDraw.Draw(im)
    for k in range(72):
        a = k / 72 * 2 * math.pi
        d.line([(500 + 400 * math.cos(a), 500 + 400 * math.sin(a)), (500 + 440 * math.cos(a), 500 + 440 * math.sin(a))],
               fill=(120, 76, 14, 160), width=7)
    d.ellipse([230, 230, 770, 770], fill=(244, 236, 220, 255))
    f = ImageFont.truetype(F_SER, 110)
    w = d.textlength("miel", font=f)
    d.text((500 - w / 2, 430), "miel", font=f, fill=(120, 76, 14, 255))
    return ruido(im, 4)


def bolsita(marca):
    im = lienzo(800, 1400)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([100, 500, 700, 1340], 40, fill=(240, 232, 214, 255))
    for k in range(40):
        y = 520 + k * 20
        d.line([(110, y), (690, y)], fill=(226, 214, 190, 255), width=2)
    d.ellipse([300, 800, 500, 1000], fill=(150, 110, 60, 120))
    d.line([(400, 500), (420, 330), (400, 210)], fill=(230, 226, 214, 255), width=6)
    d.rectangle([270, 40, 530, 220], fill=(60, 92, 74, 255))
    f = ImageFont.truetype(F_OSW, 52)
    ln = marca.split()[0]
    w = d.textlength(ln, font=f)
    d.text((400 - w / 2, 95), ln, font=f, fill=(236, 220, 176, 255))
    return ruido(im, 4)


def cuchara():
    im = lienzo(400, 1400)
    d = ImageDraw.Draw(im)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([60, 40, 340, 440], fill=255)
    ImageDraw.Draw(m).rounded_rectangle([170, 380, 230, 1360], 30, fill=255)
    im.paste(radial((400, 1400), (238, 238, 240), (150, 152, 158), 0.1, 0.05), (0, 0), m)
    return im


def logo(marca, color=(255, 255, 255)):
    f = ImageFont.truetype(F_OSW, 140)
    tmp = ImageDraw.Draw(lienzo())
    tr = 30
    w = int(sum(tmp.textlength(c, font=f) for c in marca) + tr * (len(marca) - 1)) + 40
    im = lienzo(w, 360)
    d = ImageDraw.Draw(im)
    x = 20
    for c in marca:
        d.text((x, 150), c, font=f, fill=color + (255,))
        x += d.textlength(c, font=f) + tr
    cx = w // 2  # hoja-marca arriba (forma de hoja apuntada, inclinada)
    pts = []
    for k in range(41):
        t = k / 40
        pts.append((cx + 48 * math.sin(math.pi * t) ** 0.9, 10 + t * 120))
    pts += [(2 * cx - x, y) for x, y in reversed(pts)]
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.rotate(-25, center=(cx, 70), resample=Image.BICUBIC)
    im.paste(Image.new("RGBA", im.size, color + (255,)), (0, 0), m)
    d.line([(cx - 20, 118), (cx + 22, 24)], fill=(0, 0, 0, 0), width=7)
    return im


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "objetos"
    marca = sys.argv[2] if len(sys.argv) > 2 else "HOJA LENTA"
    os.makedirs(out, exist_ok=True)
    piezas = {"taza": (taza(), 900), "limon": (limon(), 600), "galleta": (galleta(), 600), "hoja": (hoja(), 450),
              "lata": (lata(marca), 900), "miel": (miel(), 800), "bolsita": (bolsita(marca), 560), "cuchara": (cuchara(), 300),
              "logo": (logo(marca), 900)}
    for k, (im, px) in piezas.items():
        final(im, px).save(os.path.join(out, k + ".png"))
        print("ok", k)
