"""Recorta el casete de la cortinilla desde la foto original y le pega su etiqueta escrita a mano.
  python3 hacer_casete.py <foto.jpg>     -> src/casete.webp (con transparencia)
La foto (licencia de Unsplash, ver CREDITS.md) se baja a 2400 px de ancho:
  https://images.unsplash.com/photo-1785373574205-d2ed0722cdf1?fm=jpg&q=85&w=2400
Con tu propio casete, cartucho o caja: cambia ORILLA (contorno) y ETIQUETA (las 4 esquinas de la zona de la etiqueta) por tus puntos."""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "..", "kit", "fonts")
OX, OY = 480, 260                                    # los puntos se tomaron sobre el recorte [260:1400, 480:1880] de la foto
ORILLA = [(53, 193), (95, 187), (500, 142), (700, 116), (800, 101), (1000, 83), (1150, 67), (1190, 59), (1215, 56), (1334, 73), (1335, 90), (1331, 150),
          (1330, 240), (1323, 250), (1322, 270), (1333, 276), (1330, 400), (1325, 790), (1316, 807), (1299, 817), (1100, 861), (900, 914), (700, 964), (500, 1011),
          (300, 1059), (215, 1078), (196, 1074), (131, 1047), (81, 1019), (73, 1000), (71, 890), (69, 830), (61, 500), (56, 258), (53, 248)]
ETIQUETA = [(566, 447), (1018, 380), (1021, 694), (568, 786)]
TEXTO = ("mar abierto", "de noche · 1")

def etiqueta(w=900, h=620):
    r = np.random.default_rng(4)
    base = np.full((h, w, 3), (206, 224, 232), np.float32)                                # papel que ya se puso amarillo
    m = cv2.resize(r.random((9, 13)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    base *= (.86 + .2 * m)[..., None]
    base += r.normal(0, 5, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(im)
    for y in (300, 392, 484):
        d.line([(60, y), (w - 60, y + 2)], fill=(150, 142, 128), width=3)
    f = ImageFont.truetype(os.path.join(FUENTES, "PermanentMarker-Regular.ttf"), 118)
    d.text((66, 150), TEXTO[0], font=f, fill=(26, 26, 34)); d.text((66, 338), TEXTO[1], font=f, fill=(26, 26, 34))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

def main(foto):
    x = cv2.imread(foto)[260:1400, 480:1880]
    h, w = x.shape[:2]
    e = etiqueta(); eh, ew = e.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ew, 0], [ew, eh], [0, eh]]), np.float32(ETIQUETA))
    t = cv2.warpPerspective(e, M, (w, h), flags=cv2.INTER_AREA)
    k = cv2.GaussianBlur(cv2.warpPerspective(np.full((eh, ew), 255, np.uint8), M, (w, h)), (0, 0), .8).astype(np.float32)[..., None] / 255
    luz = cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 25).astype(np.float32)[..., None] / 168        # la etiqueta recibe la luz del casete
    x = (x * (1 - k) + np.clip(t * luz, 0, 255) * k).astype(np.uint8)
    a = np.zeros((h * 4, w * 4), np.uint8)
    cv2.fillPoly(a, [np.int32(np.float32(ORILLA) * 4)], 255)
    a = cv2.GaussianBlur(cv2.erode(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), np.ones((3, 3), np.uint8)), (0, 0), .9)
    q = np.dstack([x, a])[40:1096, 40:1350]
    q = cv2.resize(q, (1240, round(q.shape[0] * 1240 / q.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(AQUI, "src", "casete.webp"), q, [cv2.IMWRITE_WEBP_QUALITY, 88])
    print("src/casete.webp", q.shape, os.path.getsize(os.path.join(AQUI, "src", "casete.webp")) // 1024, "KB")

if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    main(sys.argv[1])
