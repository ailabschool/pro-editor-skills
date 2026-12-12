#!/usr/bin/env python3
"""Recorta un producto fotografiado sobre fondo liso (cartulina, mesa) y lo guarda como PNG con alfa.
Método: GrabCut de OpenCV inicializado con el color del borde; borde suavizado 2 px.
  python3 recortar.py foto.jpg salida.png [--margen 0.04]
Para fotos difíciles (fondos con textura, objetos transparentes) recorta a mano o con otra
herramienta y revisa el borde sobre un fondo de color contrastante antes de usarlo."""
import sys
import cv2, numpy as np

src, out = sys.argv[1], sys.argv[2]
mg = float(sys.argv[sys.argv.index("--margen") + 1]) if "--margen" in sys.argv else 0.04
img = cv2.imread(src)
h, w = img.shape[:2]
esc = 900 / max(h, w)
sm = cv2.resize(img, (int(w * esc), int(h * esc)))
mask = np.zeros(sm.shape[:2], np.uint8)
rect = (int(sm.shape[1] * mg), int(sm.shape[0] * mg), int(sm.shape[1] * (1 - 2 * mg)), int(sm.shape[0] * (1 - 2 * mg)))
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(sm, mask, rect, bgd, fgd, 6, cv2.GC_INIT_WITH_RECT)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
if n > 1:  # conserva la pieza más grande
    m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
m = cv2.GaussianBlur(m, (5, 5), 0)
rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
rgba[..., 3] = m
ys, xs = np.where(m > 10)
rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
cv2.imwrite(out, rgba)
print(out, rgba.shape)
