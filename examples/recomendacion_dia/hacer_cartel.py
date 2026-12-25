#!/usr/bin/env python3
"""Dibuja por código el «cartel» 2:3 de la tarjeta (nada de carteles reales con copyright).
Uso: python3 hacer_cartel.py            -> src/cartel.png (cuadro de la película + serif)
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
CIELO = [(20, 20, 20), (10, 10, 10)]; BANDA = SOL = (255, 122, 26); TINTA = ORBITA = (255, 255, 255); COL_T = COL_B = (0, 0, 0)

def cartel_pelicula():
    """Cartel de la película: un cuadro suyo (el gigante de luz, dominio público) a sangre, con título en serif crema."""
    import cv2, numpy as np
    k = cv2.VideoCapture(os.path.join(HERE, "src", "gigante.mp4")); k.set(1, 20); ok, f = k.read()
    f = f[10:950, 47:674]                                         # 2:3 con la figura al centro
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 2.2), -0.35, 0)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    piso = np.clip((y - 0.64) / 0.15, 0, 1)                       # el suelo se funde a tinta para que el título respire
    f = f * (1 - piso) + np.array([26, 14, 10], np.float32) * piso
    r = np.random.default_rng(4)                                  # grano de impresión y desgaste leve
    f = f * 1.06 + cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None] * 9
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)[:, :, ::-1])
    d = ImageDraw.Draw(im)
    F = lambda n, t: ImageFont.truetype(os.path.join(FONTS, n), t)
    d.text((W / 2, 1012), "A de Átomo", font=F("InstrumentSerif-Regular.ttf", 158), fill=(244, 226, 188), anchor="mm")
    d.text((W / 2, 1118), "una clase animada, 1953", font=F("InstrumentSerif-Italic.ttf", 46), fill=(226, 116, 72), anchor="mm")
    im.save(os.path.join(HERE, "src", "cartel.png"), optimize=True)

if not ailab:
    cartel_pelicula(); print("cartel: src/cartel.png"); sys.exit()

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
out = os.path.join(HERE, "src", "cartel_ailab.png")
im.save(out, optimize=True)
print("cartel:", out)
