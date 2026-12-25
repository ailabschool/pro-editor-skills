#!/usr/bin/env python3
"""Recorta un objeto fotografiado sobre fondo liso (cartulina, estudio gris) y lo guarda con alfa, sin su sombra original.

  python3 recortar.py foto.jpg objetos/reloj.webp [--alto 1100] [--fuerza 1.0] [--ver revision.jpg]

Ajusta una superficie suave al fondo (así aguanta degradados de estudio), marca como objeto lo que se aparta de ella, deja
fuera la sombra (oscura, sin color y lisa), afina con GrabCut, abre los huecos (asas, aros) y limpia el gris de la orilla.
--fuerza menor a 1 recoge más objeto; mayor a 1, menos. Revisa siempre --ver: el recorte sobre un verde oscuro.
Le cuestan: lentes de alambre, vidrio, plata muy clara sobre gris claro. Ahí recorta a mano.
"""
import sys
import cv2, numpy as np


def superficie(L, ok):
    h, w = L.shape[:2]; y, x = np.mgrid[0:h:6, 0:w:6]; y = y / h; x = x / w; m = ok[::6, ::6]
    b = lambda x, y: np.stack([x * 0 + 1, x, y, x * x, x * y, y * y, x ** 3, y ** 3, x * x * y, x * y * y], -1)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); A, B, out = b(x, y), b(X / w, Y / h), np.zeros_like(L)
    for c in range(3):
        k, *_ = np.linalg.lstsq(A[m], L[::6, ::6, c][m], rcond=None); out[..., c] = B @ k.astype(np.float32)
    return out


def recortar(im, alto=1100, fuerza=1.0):
    r = alto / max(im.shape[:2]); im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA) if r < 1 else im
    L = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab); h, w = L.shape[:2]; ok = np.zeros((h, w), bool); q = int(min(h, w) * .07)
    ok[:q] = ok[-q:] = True; ok[:, :q] = ok[:, -q:] = True
    for _ in range(5):
        d = L - superficie(L, ok); n = np.sqrt(d[..., 0] ** 2 + 4 * (d[..., 1] ** 2 + d[..., 2] ** 2))
        ok = cv2.erode((n < max(3.5, 3 * np.median(n[ok]))).astype(np.uint8), np.ones((9, 9))) > 0
    color = np.hypot(d[..., 1], d[..., 2]); g = cv2.GaussianBlur(L[..., 0], (0, 0), 1.2)
    textura = cv2.GaussianBlur(np.hypot(cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1)), (0, 0), 4)
    sombra = (d[..., 0] < 0) & (color < 6) & (textura < 5)
    fg = cv2.morphologyEx(((n > 9 * fuerza) & ~sombra).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))
    gc = np.where(fg > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8); gc[cv2.dilate(fg, np.ones((25, 25))) == 0] = cv2.GC_BGD
    gc[(cv2.erode(fg, np.ones((9, 9))) > 0) & (n > 16)] = cv2.GC_FGD
    cv2.grabCut(im, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); m = np.isin(gc, (1, 3)).astype(np.uint8)
    c, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, c) if st[i, 4] > h * w * .0024]).astype(np.uint8)
    c, lab, st, _ = cv2.connectedComponentsWithStats(1 - m)
    for i in range(1, c):                                  # tapa huecos falsos; deja los que de verdad enseñan el fondo
        if st[i, 4] < h * w * .0006 or np.median(n[lab == i]) > 9 * fuerza:
            m[lab == i] = 1
    a = np.clip((cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))).astype(np.float32), (0, 0), 1.0) - .15) / .7, 0, 1)
    dentro = cv2.erode(m, np.ones((7, 7))); B = im.astype(np.float32); peso = cv2.GaussianBlur(dentro.astype(np.float32), (0, 0), 4)[..., None]
    k = np.clip(peso * 6, 0, 1) * (dentro == 0)[..., None] * .7; B = B * (1 - k) + cv2.GaussianBlur(B * dentro[..., None], (0, 0), 4) / np.maximum(peso, 1e-4) * k
    ys, xs = np.where(a > .05)
    return np.dstack([np.clip(B, 0, 255), a * 255]).astype(np.uint8)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


if __name__ == "__main__":
    a = sys.argv[1:]; op = lambda k, d: a[a.index(k) + 1] if k in a else d
    im = cv2.imread(a[0])
    if im is None:
        raise SystemExit(f"No pude leer {a[0]}")
    z = recortar(im, int(op("--alto", 1100)), float(op("--fuerza", 1.0)))
    cv2.imwrite(a[1], z, [cv2.IMWRITE_WEBP_QUALITY, 90] if a[1].endswith(".webp") else []); print(a[1], z.shape)
    if "--ver" in a:
        A = z[..., 3:] / 255; cv2.imwrite(op("--ver", "ver.jpg"), z[..., :3] * A + np.array([42, 58, 30]) * (1 - A))
