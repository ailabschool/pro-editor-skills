#!/usr/bin/env python3
"""Apoyos que comparten las escenas: renglones con la voz, banda que oscurece detrás del texto y tonos para clips."""
import math, cv2, numpy as np, cine
from cine import *
cl = lambda v, a=0., b=1.: min(b, max(a, v))
def FILAS(z, t, filas, banda=False):
    for ws, y, tam in filas:
        if banda and any(t >= w[1] for w in ws): BANDA(z, y, tam)
        z.fila(t, ws, y * H, "sb", tam, em=.8)
def BANDA(z, y, tam, k=.22):
    """oscurece con bordes suaves la franja donde va un renglón, para que siempre se lea"""
    a, b = max(0, int(y * H - tam * 1.6)), min(H, int(y * H + tam * .95)); g = 1 - (1 - k) * np.sin(np.linspace(0, math.pi, b - a)) ** .5
    for c in (z.b, z.e): c[a:b] = (c[a:b] * g[:, None, None]).astype(np.uint8)
TONOS = {"teal": [(2, 7, 10), (12, 84, 104), (190, 240, 245)], "ambar": [(8, 3, 1), (150, 62, 8), (255, 220, 160)], "rojo": [(8, 1, 2), (140, 12, 18), (255, 170, 150)], "verde": [(1, 8, 4), (14, 100, 52), (190, 255, 205)],
         "violeta": [(5, 2, 12), (82, 34, 150), (235, 205, 255)], "gris": [(4, 5, 7), (92, 96, 104), (240, 240, 238)], "azul": [(2, 4, 12), (22, 60, 150), (190, 215, 255)], "rosa": [(10, 2, 8), (150, 30, 96), (255, 200, 226)]}


def toma(dur, src, filas=(), inn=0., zoom=(1.02, 1.16), gan=1.):
    """una toma o un plano propio a cuadro completo con la frase en neón encima; gan baja la luz para que se lea"""
    st = {}
    def draw(i, t):
        if not st: st.update(c=cv2.VideoCapture(src), n=-1); st["f0"] = st["c"].get(cv2.CAP_PROP_FPS) or 24; st["c"].set(cv2.CAP_PROP_POS_MSEC, inn * 1000)
        while st["n"] < int(i * st["f0"] / FPS):
            ok, f = st["c"].read()
            if not ok: break
            st["n"] += 1; st["im"] = f
        f = st["im"]; h, w = f.shape[:2]; k = max(W / w, H / h) * mz_(zoom[0], zoom[1], t / dur); z = C(i, False); z.b[:] = cv2.convertScaleAbs(cv2.warpAffine(f, np.float32([[k, 0, W / 2 - w * k / 2], [0, k, H / 2 - h * k / 2]]), (W, H), borderMode=cv2.BORDER_REPLICATE)[:, :, ::-1], alpha=gan); FILAS(z, t, filas, True); return z.sale(1.1)
    draw.quieta = True; return cine.render("toma", dur, draw, [src, filas, inn, zoom, gan])
mz_ = lambda a, b, k: a + (b - a) * k
def lamina_rotulada(E, sale, cols=6, w=300, fila=None):
    """hoja con varias escenas y su nombre encima. E: [(nombre, avance de 0 a 1, función que llama a la escena)] o (nombre, imagen RGB)"""
    from PIL import Image, ImageDraw
    c0 = 56; h = w * H // W; F = -(-len(E) // cols); L = Image.new("RGB", (cols * (w + 14) + 14, F * (h + c0 + 14) + 14), (18, 19, 23)); d = ImageDraw.Draw(L)
    for k, q in enumerate(E):
        if len(q) == 3: cine.MUESTRA = (q[1],); cine.IMS.clear(); q[2](); im = cine.IMS[-1][1]
        else: im = q[1]
        x, y = 14 + (k % cols) * (w + 14), 14 + (k // cols) * (h + c0 + 14); s = 34
        while d.textlength(q[0], font=font("mono", s)) > w - 6: s -= 1
        d.text((x + 3, y + 26), q[0], font=font("mono", s), fill=NA, anchor="lm"); L.paste(Image.fromarray(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)), (x, y + c0))
    L.save(sale, quality=88); print(sale, L.size)
