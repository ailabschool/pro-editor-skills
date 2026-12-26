"""Arma los papeles que se ven detrás de la cámara (src/papel_*.jpg): volante de «se busca», papel de envolver con precios y
hoja con el aviso de la cinta. Relieve de papel arrugado CC0; letra y tinta por código.   python3 arma_papeles.py"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, "..", "..", "kit", "fonts")
W, H = 1920, 1440
rel = cv2.cvtColor(cv2.imread(os.path.join(AQUI, "src/papel_arrugado.jpg")), cv2.COLOR_BGR2GRAY)
AZ, N, R = (28, 44, 168), (22, 22, 26), (190, 24, 28)


def arruga(sem, giro):
    r = cv2.resize(np.rot90(rel, giro), (int(W * 1.25), int(H * 1.25)), interpolation=cv2.INTER_CUBIC)
    y, x = sem * 53 % 200, sem * 91 % 300
    r = r[y:y + H, x:x + W].astype(np.float32)
    r = (r - cv2.GaussianBlur(r, (0, 0), 120)) / max(r.std(), 1)
    return r


def t(d, xy, s, f, px, c, anc="mm"):
    d.text(xy, s, font=ImageFont.truetype(os.path.join(F, f), px), fill=c, anchor=anc)


def hoja(nombre, dibuja, giro, sem, color=(226, 226, 222)):
    im = Image.new("RGB", (W, H), color)
    d = ImageDraw.Draw(im)
    dibuja(d)
    a = np.asarray(im)[:, :, ::-1].astype(np.float32)
    r = arruga(sem, sem % 4)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), giro, 1.14)
    a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = cv2.GaussianBlur(r, (0, 0), 2)
    a = cv2.remap(a, xx + s * 3.0, yy + np.roll(s, 40, 1) * 3.0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = a * np.clip(.86 + r * .15, .3, 1.25)[:, :, None] + np.random.default_rng(sem).normal(0, 5, (H, W, 1))
    cv2.imwrite(os.path.join(AQUI, "src", nombre), np.clip(a, 0, 255).astype(np.uint8), [1, 82])


def gato(d, x, y, k, c):
    """gato de marcador: cabeza rellena a rayones"""
    d.polygon([(x - 150 * k, y - 60 * k), (x - 165 * k, y - 220 * k), (x - 60 * k, y - 140 * k), (x + 60 * k, y - 140 * k), (x + 165 * k, y - 220 * k), (x + 150 * k, y - 60 * k),
               (x + 140 * k, y + 60 * k), (x + 70 * k, y + 130 * k), (x - 70 * k, y + 130 * k), (x - 140 * k, y + 60 * k)], fill=c)
    for s in (-1, 1):
        d.ellipse([x + s * 65 * k - 36 * k, y - 42 * k, x + s * 65 * k + 36 * k, y + 22 * k], fill=(226, 226, 222))
        d.ellipse([x + s * 65 * k - 7 * k, y - 38 * k, x + s * 65 * k + 7 * k, y + 18 * k], fill=c)
        for q in (-1, 0, 1):
            d.line([x + s * 60 * k, y + 60 * k, x + s * 250 * k, y + (60 + q * 45) * k], fill=c, width=int(7 * k))


def volante(d):
    d.rectangle([60, 40, 1860, 330], fill=AZ)
    t(d, (960, 188), "SE BUSCA", "rd/Anton-Regular.ttf", 250, (232, 232, 228))
    gato(d, 560, 800, 1.5, N)
    t(d, (1360, 560), "NEGRO", "ct/BarlowSemiCondensed-ExtraBold.ttf", 210, N)
    t(d, (1360, 740), "ojos amarillos", "PermanentMarker-Regular.ttf", 92, AZ)
    t(d, (1360, 860), "no muerde", "PermanentMarker-Regular.ttf", 92, AZ)
    t(d, (1360, 1060), "$500", "ct/BarlowSemiCondensed-ExtraBold.ttf", 250, R)
    t(d, (960, 1330), "SE BUSCA · SE BUSCA · SE BUSCA", "ct/BarlowSemiCondensed-ExtraBold.ttf", 90, AZ)


def precios(d):
    for k in range(4):
        y = 170 + k * 370
        t(d, (90 + (k % 2) * 330, y), "$150", "ct/BarlowSemiCondensed-ExtraBold.ttf", 190, AZ, "lm")
        t(d, (720 + (k % 2) * 330, y - 40), "no hay cambios", "ct/BarlowSemiCondensed-ExtraBold.ttf", 74, AZ, "lm")
        t(d, (720 + (k % 2) * 330, y + 45), "NI DEVOLUCIONES", "ct/BarlowSemiCondensed-ExtraBold.ttf", 74, AZ, "lm")
        if k % 2 == 0:
            gato(d, 1560, y + 20, .75, AZ)


def cinta(d):
    d.rounded_rectangle([210, 330, 1330, 1010], 40, fill=(34, 34, 38))
    d.rounded_rectangle([270, 390, 1270, 720], 22, fill=(236, 234, 224))
    d.rectangle([270, 390, 1270, 440], fill=R)
    t(d, (770, 585), "NO BORRAR", "PermanentMarker-Regular.ttf", 165, N)
    d.rounded_rectangle([480, 770, 1060, 940], 80, fill=(70, 70, 76))
    for x in (580, 960):
        d.ellipse([x - 62, 793, x + 62, 917], fill=(225, 225, 220))
        d.ellipse([x - 30, 825, x + 30, 885], fill=(34, 34, 38))
    t(d, (1600, 300), "MD", "ct/BarlowSemiCondensed-ExtraBold.ttf", 240, AZ)
    t(d, (1600, 470), "60 min", "ct/BarlowSemiCondensed-ExtraBold.ttf", 110, AZ)
    t(d, (520, 1220), "¿de quién es?", "PermanentMarker-Regular.ttf", 120, AZ)


hoja("papel_volante.jpg", volante, -9, 3)
hoja("papel_precios.jpg", precios, 14, 6)
hoja("papel_cinta.jpg", cinta, 7, 9)
