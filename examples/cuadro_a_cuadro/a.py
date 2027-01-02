"""Bloque a (cuadros 0–60). Palabra detrás de la figura en 16:9 y sobre el pecho en 9:16; la O de AMIGO se abre y deja ver el bloque b."""
from cuadro import *
import b
E = Escena(__file__); W, H, V = E.w, E.h, E.h > E.w
SFX = [(4, "golpe", .7), (30, "whoosh_corto", .5), (52, "whoosh", .7)]

def quitaron(n):                                                    # 0–30: la figura tapa la palabra
    t = (n + 2) / 24 * .9; z = zoom20(n, 0, 30); cx = .39 if V else .62
    fr = encuadra(E.clip("grita").en(t), W, H, cx, .42, z); m = encuadra(E.clip("grita_mate").en(t), W, H, cx, .42, z)[..., 0].astype(np.float32) / 255
    fr = (fr * .86).astype(np.uint8); a = letra_ancho("QUITARON", W * (.94 if V else .64)); y = H * (.215 if V else .27)
    if V:                                                           # en vertical la cara llena el cuadro: detrás no se leería
        fr = sombra(fr, H * .74, H, .7); sube(fr, letra("le", int(H * .036), "semi"), n, 2, W * .10, H * .735); return sube(fr, a, n, 4, W / 2, H * .795, NARANJA, 7)
    sube(fr, letra("le", 64, "semi"), n, 2, W * .36, H * .10)
    return sube(fr, a, n, 4, W * .645, y, NARANJA, 7, delante=m, esc=1 + .05 * rango(n, 4, 30))

def amigo(n):                                                       # 30–60: la O crece hasta ser la siguiente toma
    n_ = min(n, 59.9); fr = encuadra(E.clip("abrazo").en((n - 28) / 24), W, H, .56 if V else .47, .5, zoom20(n, 30, 60)); fr = sombra(fr, H * .66, H, .75)
    L = [letra(c, int(W * (.235 if V else .17))) for c in "AMIGO"]; aire = W * .006; an = sum(x.shape[1] for x in L) + 4 * aire; x = W / 2 - an / 2; y = H * .76 if V else H * .80
    sube(fr, letra("a su", int(H * .036) if V else 64, "semi"), n, 30, W / 2 - an / 2 + W * (.07 if V else .028), y - L[0].shape[0] * (.86 if V else .95))
    for i, c in enumerate(L):
        ox = x + c.shape[1] / 2; x += c.shape[1] + aire; k = acelera((n_ - 48) / 12)
        if i < 4: sube(fr, c, n, 32 + i, ox - k * W * .8, y, NARANJA)
        elif k <= 0: sube(fr, c, n, 36, ox, y, NARANJA)
        else:                                                       # por el hueco de la O ya corre el bloque b
            e = 1 + 46 * k; xx, yy = mezcla(ox, W / 2, sale(k * 1.4)), mezcla(y, H * .46, sale(k * 1.4)); r = c.shape[0] * .27 * e; g = np.zeros((H, W), np.float32)
            cv2.ellipse(g, ((xx, yy), (2 * r, 2 * r * .98), 0), 1., -1, cv2.LINE_AA); q = b.ojos(n); fr = (fr * (1 - g[..., None]) + q * g[..., None]).astype(np.uint8)
            fr = pega(fr, c, xx, yy, NARANJA, esc=min(e, 9)) if e < 9 else fr
    return fr

def cuadro(n):
    f = quitaron if n < 30 else amigo
    return acabado(f(n) if n < 48 else estela(f, n, 9, .5), n)
