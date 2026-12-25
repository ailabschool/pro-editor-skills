#!/usr/bin/env python3
"""Le pone a una foto la luz de este estilo: negros hondos y un solo resplandor, como si el sol estuviera detrás de la niebla.
    python3 preparar_foto.py entrada.jpg src/salida.jpg [x y]        x, y = dónde está la luz (0 a 1); sin ellos busca lo más claro
Imprime el brillo medio: ponlo en MEDIAS de build_edl.py para que cada destello quede con la exposición medida en el reel."""
import sys
import cv2, numpy as np


def luz(gris, x=None, y=None):
    a = gris.astype(np.float32) / 255
    H, W = a.shape
    if x is None:
        b = cv2.GaussianBlur(cv2.resize(a, (96, 70)), (0, 0), 7)[8:48, 12:84]      # lo más claro, lejos de las orillas
        j = int(b.argmax()); x, y = (j % 72 + 12) / 96, (j // 72 + 8) / 70
    v, u = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((u / W - x), (v / H - y) * H / W)
    a = a ** 1.45 * (0.22 + 1.25 * np.exp(-(d / 0.36) ** 2))                       # la foto se apaga lejos de la luz
    s = 0.55 * np.exp(-(d / 0.10) ** 2) + 0.22 * np.exp(-(d / 0.26) ** 2)          # sol velado + bruma
    return np.clip(255 * (1 - (1 - np.clip(a, 0, 1)) * (1 - s)), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    g = cv2.imread(sys.argv[1], 0)
    o = luz(g, *map(float, sys.argv[3:5]))
    cv2.imwrite(sys.argv[2], o, [1, 86])
    print(sys.argv[2], "brillo medio", round(float(o.mean())))
