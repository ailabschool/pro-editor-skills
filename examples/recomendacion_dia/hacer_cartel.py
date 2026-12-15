#!/usr/bin/env python3
"""Dibuja por código el «cartel» 2:3 de la tarjeta (nada de carteles reales con copyright).
Uso: python3 hacer_cartel.py            -> src/cartel.png (paleta del ejemplo)
     python3 hacer_cartel.py ailab      -> src/cartel_ailab.png (naranja / negro / blanco, Montserrat)
Cambia TITULO / BAJADA / colores y vuelve a correrlo."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "kit", "fonts")
W, H = 800, 1200
ailab = len(sys.argv) > 1 and sys.argv[1] == "ailab"
TITULO = "A DE ÁTOMO"
BAJADA = "UNA CLASE ANIMADA · 1953"
if ailab:
    CIELO = [(20, 20, 20), (10, 10, 10)]; BANDA = (255, 122, 26); SOL = (255, 122, 26); TINTA = (255, 255, 255); ORBITA = (255, 255, 255)
    COL_T = (0, 0, 0); COL_B = (0, 0, 0)
else:
    CIELO = [(238, 74, 28), (255, 208, 40)]; BANDA = (226, 40, 30); SOL = (58, 34, 44); TINTA = (255, 236, 150); ORBITA = (58, 34, 44)
    COL_T = (255, 255, 255); COL_B = (255, 214, 60)

im = Image.new("RGB", (W, H))
d = ImageDraw.Draw(im)
hb = int(H * 0.285)                       # banda inferior con el título (medido: 28 % del alto)
for y in range(H - hb):
    t = y / (H - hb)
    d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(*CIELO)))
# rayos
cx, cy = W * 0.5, H * 0.36
ray = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(ray)
for k in range(24):
    a0 = k * math.tau / 24; a1 = a0 + math.tau / 48
    dr.polygon([(cx, cy), (cx + 1400 * math.cos(a0), cy + 1400 * math.sin(a0)), (cx + 1400 * math.cos(a1), cy + 1400 * math.sin(a1))], fill=38)
im.paste(Image.new("RGB", (W, H), (255, 255, 255)), (0, 0), ray)
d = ImageDraw.Draw(im)
# órbitas (capa rotada por elipse) y núcleo
for ang in (0, 60, 120):
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.ellipse([W * 0.07, W * 0.36, W * 0.93, W * 0.64], outline=ORBITA + (255,), width=11)
    ex = W * 0.93 - 4; ey = W * 0.5
    dl.ellipse([ex - 20, ey - 20, ex + 20, ey + 20], fill=TINTA + (255,), outline=ORBITA + (255,), width=5)
    lay = lay.rotate(ang, resample=Image.BICUBIC)
    im.paste(lay, (0, int(cy - W / 2)), lay)
d = ImageDraw.Draw(im)
r = W * 0.135
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SOL)
for k in range(7):
    a = k * math.tau / 6; rr = 0 if k == 6 else r * 0.52
    x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
    d.ellipse([x - r * .24, y - r * .24, x + r * .24, y + r * .24], fill=TINTA)
# suelo y figura pequeña (escala)
d.polygon([(0, H - hb - 120), (W * .35, H - hb - 170), (W * .7, H - hb - 110), (W, H - hb - 150), (W, H - hb), (0, H - hb)], fill=ORBITA)
fx, fy = W * 0.2, H - hb - 150
d.ellipse([fx - 16, fy - 92, fx + 16, fy - 60], fill=TINTA); d.polygon([(fx - 20, fy), (fx, fy - 62), (fx + 20, fy)], fill=TINTA)
# banda y textos
d.rectangle([0, H - hb, W, H], fill=BANDA)
def centrado(txt, font, y, fill, esp=0):
    ws = [d.textlength(c, font=font) + esp for c in txt]; x = (W - sum(ws) + esp) / 2
    for c, w in zip(txt, ws):
        d.text((x, y), c, font=font, fill=fill); x += w
f1 = ImageFont.truetype(os.path.join(FONTS, "Montserrat-Black.ttf"), 92)
f2 = ImageFont.truetype(os.path.join(FONTS, "Montserrat-ExtraBold.ttf"), 38)
centrado(TITULO, f1, H - hb + 34, COL_T, esp=10)
centrado(BAJADA, f2, H - hb + 148, COL_B, esp=2)
# textura de impresión: grano fino
import random
random.seed(4)
px = im.load()
for _ in range(9000):
    x, y = random.randrange(W), random.randrange(H)
    c = px[x, y]; k = random.choice((-18, 14))
    px[x, y] = tuple(max(0, min(255, v + k)) for v in c)
os.makedirs(os.path.join(HERE, "src"), exist_ok=True)
out = os.path.join(HERE, "src", "cartel_ailab.png" if ailab else "cartel.png")
im.save(out, optimize=True)
print("cartel:", out)
