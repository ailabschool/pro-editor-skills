#!/usr/bin/env python3
"""Apoyos que comparten las escenas: renglones con la voz, banda que oscurece detrás del texto y tonos para clips."""
import math, numpy as np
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

