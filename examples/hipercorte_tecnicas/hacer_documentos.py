#!/usr/bin/env python3
"""Convierte un texto (aquí, los renglones de la boya 46006 de NOAA) en una hoja impresa para la cámara virtual.
  python3 hacer_documentos.py                      -> src/boya.jpg
  python3 hacer_documentos.py mi_texto.txt hoja.jpg  -> tu propio texto, con la misma hoja
Imprime también en qué fracción de la hoja quedó cada renglón: con eso se arma "resalta" en ht_documento."""
import os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
MONO = os.path.join(AQUI, "..", "..", "kit", "fonts", "kt", "IBMPlexMono-Medium.ttf")
if not os.path.exists(MONO):
    MONO = os.path.join(AQUI, "..", "..", "kit", "fonts", "sis", "DejaVuSansMono.ttf")


def hoja(texto, sal, W=2600, H=1760, px=33, margen=150, arriba=150):
    r = np.random.default_rng(46006)
    base = np.full((H, W), 232, np.float32)                    # papel: dos escalas de fibra y una mancha amplia de luz
    base += cv2.resize(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) * 2.2
    base += cv2.resize(r.normal(0, 1, (H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 2.0
    fn = ImageFont.truetype(MONO, px)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    L = [x.rstrip("\n") for x in open(texto, encoding="utf-8")]
    paso = (H - arriba * 1.5) / max(len(L), 1)
    paso = min(paso, px * 1.62)
    an = max(fn.getlength(x) for x in L)
    k = min(1.0, (W - 2 * margen) / an)
    if k < 1:
        fn = ImageFont.truetype(MONO, int(px * k))
    for n, x in enumerate(L):
        d.text((margen, arriba + n * paso), x, font=fn, fill=255)
    t = np.asarray(im, np.float32) / 255
    t = cv2.GaussianBlur(t, (0, 0), .7)                         # la tinta se corre un poco y no cubre parejo
    t *= .80 + .20 * cv2.resize(r.random((H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    g = base * (1 - t) + 34 * t
    bgr = np.stack([g * .935, g * .985, g], -1)
    cv2.imwrite(sal, np.clip(bgr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
    return L, [((arriba + n * paso - paso * .18) / H, (arriba + n * paso + paso * .92) / H) for n in range(len(L))], (margen / W, (margen + an * k) / W)


if __name__ == "__main__":
    a = sys.argv[1:]
    L, Y, X = hoja(*(a if len(a) == 2 else (os.path.join(AQUI, "src", "boya_46006.txt"), os.path.join(AQUI, "src", "boya.jpg"))))
    print("x", [round(v, 4) for v in X])
    for x, (y0, y1) in zip(L, Y):
        print(f"{y0:.4f} {y1:.4f}  {x[:70]}")
