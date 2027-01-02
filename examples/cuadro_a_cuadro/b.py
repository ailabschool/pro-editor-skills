"""Bloque b (cuadros 60–120). Entra con la misma toma que se vio por la O; las letras de SOLA pierden el piso."""
from cuadro import *
E = Escena(__file__); W, H, V = E.w, E.h, E.h > E.w
SFX = [(66, "golpe", .6), (90, "whoosh_corto", .4)]

def ojos(n): return encuadra(E.clip("ojosfuria").en((n - 44) / 24), W, H, .50 if V else .62, .5, zoom20(n, 46, 90))

def fue(n):                                                         # 60–90: la letra va donde no hay cara
    chica, p = letra("y fue", int(H * .036) if V else 64, "semi"), letra_ancho("POR ÉL", W * (.80 if V else .40))
    if V: fr = sombra(ojos(n), 0, H * .18, .75); sube(fr, chica, n, 62, W * .20, H * .062); return sube(fr, p, n, 66, W / 2, H * .125, CREMA, 7)
    fr = ojos(n); sube(fr, chica, n, 62, W * .605, H * .22, (30, 24, 40)); return sube(fr, p, n, 66, W * .76, H * .34, (30, 24, 40), 7)

def sola(n):                                                        # 90–120: respiro; el acento es una sola letra a la vez
    fr = encuadra(E.clip("sola").en((n - 86) / 24), W, H, .70, .5, zoom20(n, 90, 120, dentro=False)); px = int(W * (.27 if V else .15)); L = [letra(c, px) for c in "SOLA"]; x = W * (.10 if V else .30); y = H * .19 if V else H * .26
    for i, c in enumerate(L):
        q = acelera((n - 104 - i * 2) / 12); r = [(-1, 9), (1, 7), (-1, 11), (1, 8)][i]; ox = x + c.shape[1] / 2; x += c.shape[1] + W * .006
        if q <= 0: sube(fr, c, n, 92 + i, ox, y, (40, 30, 70))
        else: pega(fr, c, ox, y + q * H, (40, 30, 70), rot=r[0] * r[1] * q * 2)
    return fr

def cuadro(n): return acabado(fue(n) if n < 90 else sola(n) if n < 104 else estela(sola, n, 9, .5), n)
