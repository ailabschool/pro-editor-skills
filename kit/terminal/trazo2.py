#!/usr/bin/env python3
"""Nueve láminas listas (lienzo y marco de trazo.py): rayos · elo · pista · margen · candados · medida · llavero · dos_caminos · expendedora"""
import math, numpy as np
import trazo
from trazo import *
from trazo import W, H, HU, NA, GR, G2, P, S, mz, cl, ancho, lamina
V3 = 6
def _spl(K, n=40):
    """curva cerrada suave por los puntos K"""
    K = np.array(K, float); m = len(K); out = []
    for i in range(m):
        a, b, c, d = K[i - 1], K[i], K[(i + 1) % m], K[(i + 2) % m]
        for u in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)
def rayos(dur, filas=(), t0=.1, d=1.5, tit="rayos de luz · trayectoria calculada", alto=560):
    """rayos paralelos que pasan junto al agujero: unos se doblan, otros caen (naranja). Son geodésicas reales, no curvas dibujadas"""
    import hoyo; bs = [b * s for b in np.linspace(.5, 7.6, 14) for s in (-1, 1)]; R = hoyo.rayos(bs, x0=9.); esc = 64; cx, cy = W / 2 + 20, 900; cae = [np.hypot(*r[-1]) < 1.3 for r in R]
    def dib(z, t):
        z.pt(cx, cy, esc * 1.0, (0, 0, 0)); [z.l([(cx - 456, cy + k * esc * 1.6), (cx + 440, cy + k * esc * 1.6)], P(t, 0, .4), G2, 1.2, .6, cab=False) for k in range(-4, 5)]
        for r, c, b in zip(R, cae, bs): z.l([(cx + x * esc, cy - y * esc) for x, y in r if abs(x * esc) < 480 and abs(y * esc) < alto], P(t, t0 + .03 * abs(b), d), NA if c else HU, 3.2 if c else 2.2, .95 if c else .72)
        z.pt(cx, cy, esc * 1.0, (0, 0, 0)); z.arc(cx, cy, esc, p=P(t, 0, .5), col=NA, th=5); z.arc(cx, cy, esc * 1.5, p=1, col=NA, th=1.5, a=.6 * P(t, .5, .4), cab=False); z.llama(cx - 30, cy + esc * 1.0, cx - 190, cy + 372, "horizonte", t0 + d * .7, HU, 38)
    return lamina("rayos", dur, tit, dib, [t0, d, V3] + ([alto] if alto != 560 else []), filas)
def elo(dur, filas=(), t_base=.2, t_f=1., t_d=2.2, tit="sistema elo · k = 32"):
    """dos partidas: ganarle al fuerte da +29, ganarle al débil da +3 (cuentas exactas de la fórmula con 400 puntos de diferencia)"""
    def dib(z, t):
        for k, (y, rv, pts, t0) in enumerate(((760, 1900, 29, t_f), (1130, 1100, 3, t_d))):
            on = P(t, t0, .3); ap = P(t, t_base + .15 * k, .35); g = cl((t - t0 - .35) / .5); xa, xb = 250, 830; ra, rb = 92, 60 + (rv - 1100) / 800 * 74
            z.arc(xa, y, ra, p=ap, th=4, col=NA if on > .5 else HU); z.tx(f"{1500 + int(pts * g):,}".replace(",", ""), xa, y + 20, "mono", 62, HU, ap); z.et("tú", xa, y + ra + 46, ap, GR, 32)
            z.arc(xb, y, rb * (1 - .06 * g), p=on, th=4, col=HU, a=.95); z.tx(str(rv - int(pts * g)), xb, y + 18, "mono", 50 if rv > 1500 else 40, HU, on); z.et("más fuerte" if rv > 1500 else "más débil", xb, y + rb + 46, on, GR, 32)
            z.l([(xb - rb - 14, y), (xa + ra + 14, y)], on, G2, 2.5, cab=False)
            if 0 < g < 1: [z.pt(mz(xb - rb - 14, xa + ra + 14, (g * 1.3 + j * .09) % 1), y, 9 if pts > 10 else 6, NA) for j in range(6 if pts > 10 else 1)]
            q = P(t, t0 + .7, .25); z.tx(f"+{pts}", (xa + xb) / 2 + 6, y - 26, "anton", (170 if pts > 10 else 84) * (1.25 - .25 * q), NA, q)
    return lamina("elo", dur, tit, dib, [t_base, t_f, t_d, V3], filas)
def pista(dur, filas=(), t_dos=.6, et=(), tit="mismo coche · misma pista"):
    """circuito cerrado con dos puntos del mismo equipo; et: [(texto, t)] que se van sumando"""
    K = [(230, 690), (430, 560), (700, 590), (860, 700), (800, 850), (610, 830), (560, 960), (760, 1040), (840, 1180), (640, 1270), (400, 1220), (330, 1040), (380, 900), (240, 830)]; C = _spl(K); n = len(C); T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.hypot(*T.T)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
    def dib(z, t):
        p = P(t, 0, .9); z.l(C + N * 27, p, HU, 3, cerr=True); z.l(C - N * 27, p, HU, 3, cerr=True, cab=False); z.seg([(*(C[i]), *(C[(i + 6) % n])) for i in range(0, n, 16)], G2, 2, p); a = C[8]; z.seg([(*(C[8] - N[8] * 27 + (N[8] * 9 * k)), *(C[8] - N[8] * 27 + N[8] * 9 * k + T[8] * (9 if k % 2 else -9))) for k in range(7)], HU, 5, p)
        for q, (col, v, o) in enumerate(((NA, 1.0, 0), (HU, .955, 0))):
            u = (8 + max(0, t - .3 - .0 * q) * v * n * .34 + o) % n
            if q and t < t_dos: continue
            for j in range(26): i = int(u - j * 2.2) % n; z.pt(*(C[i] + N[i] * (9 if q else -9)), 15 * (1 - j / 26) ** 1.2 + 1.5, col, (1 - j / 26) * (.95 if j == 0 else .5))
            i = int(u) % n; z.pt(*(C[i] + N[i] * (9 if q else -9)), 15, col); z.arc(*(C[i] + N[i] * (9 if q else -9)), 24 + 14 * ((t * 1.6) % 1), th=2.5, col=col, a=1 - (t * 1.6) % 1, cab=False)
        for j, (tx, t0) in enumerate(et): z.et(tx, W / 2, 1390 + j * 62, P(t, t0, .2), NA if j == len(et) - 1 else HU, 44)
    return lamina("pista", dur, tit, dib, [t_dos, et, V3], filas)
def margen(dur, precio, pasos, filas=(), t_fin=None, tit="margen unitario · ejemplo", queda="te queda"):
    """barra del precio a la que se le van cayendo rebanadas: pasos = [(etiqueta, monto, t)]; lo que sobra se pinta de naranja en t_fin"""
    def dib(z, t):
        x, w, y0, h = 250, 300, 560, 860; e = P(t, 0, .5); z.tx(f"${precio:,}", x + w / 2, y0 - 34, "sb", 74, HU, P(t, .15, .2)); ac = 0; k = h / precio
        for tx, m, t0 in pasos:
            a = y0 + ac * k; hh = m * k; ac += m; q = S(t, t0, .45); dx = q * 150; dy = q * q * 40; z.rr(x + dx, a + 4 + dy, w - dx * .5, hh - 8, 10, e, th=3, col=HU if q < .5 else GR, a=1 - .45 * q, cab=False); z.seg([(x + dx + 14 + s * 26, a + hh - 10 + dy, x + dx + 14 + s * 26 + 18, a + hh - 34 + dy) for s in range(int((w - dx * .5 - 30) / 26))], G2, 2, e * (1 - .3 * q)); u = P(t, t0 + .1, .25); z.tx(f"− ${m:,}", W - 90, a + hh / 2 + 6 + dy, "mono", 58, HU, u, "r"); z.et(tx, W - 90, a + hh / 2 + 52 + dy, u, GR, 32, "r")
        a = y0 + ac * k; hh = h - ac * k; f = P(t, t_fin, .35) if t_fin is not None else 0; z.rr(x, a + 4, w, hh - 8, 10, e, th=3 + 2 * f, col=NA if f > .3 else HU, fill=(NA, .42 * f) if f > .05 else None, cab=False)
        if f > 0: z.tx(f"${precio - ac:,}", W - 90, a + hh / 2 + 104, "anton", 150, (235, 104, 14), f, "r"); z.et(queda, x + w / 2, a + hh + 52, f, NA, 36)
    return lamina("margen", dur, tit, dib, [precio, pasos, t_fin, queda, V3], filas)
def candados(dur, items, filas=(), tit="tres candados", y0=560, y1=1430):
    """candados de alambre que cierran uno por uno: items = [(línea grande, línea chica, t)]"""
    def dib(z, t):
        n = len(items); hh = (y1 - y0) / n
        for i, (a_, b_, t0) in enumerate(items):
            y = y0 + hh * (i + .5); e = P(t, .08 * i, .4); q = S(t, t0, .18); on = t >= t0 + .12; c = NA if on else HU; x = 218; w, h = 158, 128; up = 34 * (1 - q); z.l([(x - 46, y - 6), (x - 46, y - 62 - up)] + [(x + 46 * math.cos(v), y - 62 - up - 46 * math.sin(v)) for v in np.linspace(math.pi, 0, 18)] + [(x + 46, y - (6 if on else 40) - (0 if on else up * .4))], e, c, 11, cab=False); z.rr(x - w / 2, y - 8, w, h, 20, e, th=4.5, col=c, fill=((0, 0, 0), 1), cab=False); z.pt(x, y + 44, 12, c, e); z.l([(x, y + 46), (x, y + 78)], e, c, 8, cab=False)
            k = max(0, 1 - (t - t0) / .5) if on else 0; z.arc(x, y + 40, 120 + 90 * (1 - k), th=4, col=NA, a=k, cab=False); u = P(t, t0, .25); s = min(64, trazo.cabe(a_, "sb", 640)); z.tx(a_, 350, y + 28, "sb", s, HU, .25 * e + .75 * u, "l"); z.et(b_, 350, y + 84, u, NA, min(34, trazo.cabe(b_.upper(), "mono", 610, .10)), "l")
    return lamina("candados", dur, tit, dib, [items, y0, y1, V3], filas)
def medida(dur, filas=(), t_meta=1.2, et=("la medida", "lo que querías"), marca="se vuelve la meta", tit="ley de goodhart"):
    """dos curvas que van juntas hasta que la medida se vuelve la meta: una se dispara y la otra se cae"""
    x0, x1, yb, yt = 130, 950, 1400, 600; xm = .46; f = lambda u: .16 + .55 * u + .02 * math.sin(u * 17); A = [(u, f(u) if u < xm else f(xm) + (u - xm) * .72 + (u - xm) ** 2 * .55) for u in np.linspace(0, 1, 90)]; B = [(u, f(u) - .035 if u < xm else f(xm) - .035 - (u - xm) ** 1.4 * .62) for u in np.linspace(0, 1, 90)]
    def dib(z, t):
        X = lambda u: x0 + u * (x1 - x0); Y = lambda v: yb - v * (yb - yt); z.l([(x0, yt), (x0, yb), (x1, yb)], P(t, 0, .4), GR, 2.5, cab=False); z.seg([(x0, Y(k / 4), x1, Y(k / 4)) for k in range(1, 5)], G2, 1.2, .6 * P(t, .1, .3)); p = xm * P(t, .1, max(.2, t_meta - .15)) if t < t_meta else mz(xm, 1, P(t, t_meta, .9)); i = max(2, int(90 * p)); z.l([(X(u), Y(v)) for u, v in B[:i]], 1, HU, 5); z.l([(X(u), Y(v)) for u, v in A[:i]], 1, NA, 7)
        if p < 1: z.pt(X(A[i - 1][0]), Y(A[i - 1][1]), 11, NA); z.pt(X(B[i - 1][0]), Y(B[i - 1][1]), 9, HU)
        m = P(t, t_meta - .1, .3); z.l([(X(xm), yb), (X(xm), yt - 10)], m, HU, 2, .7, dash=[10, 12]); z.et(marca, X(xm), yt - 34, m, HU, 34); z.et(et[0], X(.80), Y(A[-1][1]) + 30, P(t, t_meta + .5, .25), NA, 40, "r"); z.et(et[1], X(.99), Y(B[-1][1]) - 34 + 90, P(t, t_meta + .7, .25), HU, 36, "r")
    return lamina("medida", dur, tit, dib, [t_meta, et, marca, V3], filas)
def _llave(z, x, y, a, s, col, al=1., p=1.):
    """llave de trazo que cuelga; (x, y) = donde se agarra, a = ángulo"""
    z.c.save(); z.c.translate(x, y); z.c.rotate(a); z.arc(0, 62 * s, 46 * s, p=p, th=5 * s ** .5, col=col, a=al, cab=False); z.arc(0, 62 * s, 18 * s, p=p, th=3, col=col, a=al, cab=False); z.l([(-9 * s, 107 * s), (-9 * s, 300 * s), (0, 312 * s), (9 * s, 300 * s), (9 * s, 107 * s)], p, col, 4 * s ** .5, al, cab=False); D = (0, 34, 60, 92); [z.l([(9 * s, (200 + d) * s), ((44 if k % 2 else 34) * s, (200 + d) * s), ((44 if k % 2 else 34) * s, (218 + d) * s), (9 * s, (218 + d) * s)], p, col, 4 * s ** .5, al, cab=False) for k, d in enumerate(D[:3])]; z.c.restore()
def llavero(dur, t_quita, filas=(), n=7, queda=True, tit="mínimo privilegio", et="solo esta"):
    """aro con llaves; en t_quita se caen todas menos una (o también esa, si queda=False)"""
    r = np.random.default_rng(5); vx = r.uniform(-260, 260, n); w = r.uniform(-5, 5, n); re_ = r.uniform(0, .22, n)
    def dib(z, t):
        cx, cy, R = W / 2, 640, 120; z.arc(cx, cy, R, p=P(t, 0, .4), th=7, col=HU); m = n // 2 if n > 1 else 0
        for k in range(n):
            q = (k - (n - 1) / 2) * .36 if n > 1 else 0; bx, by = cx + R * math.sin(q * .8), cy + R * math.cos(q * .8) * .98; e = P(t, .05 + .05 * k, .35); sw = .06 * math.sin(t * 3.2 + k); yo = k == m; f = max(0, t - t_quita - re_[k] * (0 if n == 1 else 1)); s = 1.12 if n > 1 else 1.55
            if yo and queda: g = S(t, t_quita + .25, .35); _llave(z, mz(bx, cx, g), by, mz(-q + sw, sw * .5, g), mz(s, 1.5, g), NA if g > .3 else HU, 1, e); z.et(et, cx, 1390, P(t, t_quita + .5, .25), NA, 48)
            else: _llave(z, bx + vx[k] * f, by + 2100 * f * f, -q + sw + w[k] * f, s, NA if n == 1 else HU, cl(1.2 - f * 1.0), e)
    return lamina("llavero", dur, tit, dib, [t_quita, n, queda, et, V3], filas)
def dos_caminos(dur, a, b, filas=(), t_a=.4, t_b=1.2, tit="mismo premio, dos caminos", meta="premio"):
    """un punto que se bifurca: camino largo (blanco) y atajo (naranja) hacia la misma meta; a, b = textos"""
    A = _spl([(540, 1390), (250, 1250), (330, 1060), (190, 900), (360, 760), (540, 640)], 26); A = A[:26 * 5]; Bp = [(540, 1390), (820, 1160), (820, 860), (540, 640)]; B = np.array([((1 - u) ** 3 * np.array(Bp[0]) + 3 * (1 - u) ** 2 * u * np.array(Bp[1]) + 3 * (1 - u) * u * u * np.array(Bp[2]) + u ** 3 * np.array(Bp[3])) for u in np.linspace(0, 1, 60)])
    def dib(z, t):
        z.pt(540, 1390, 16, HU, P(t, 0, .2)); z.arc(540, 640, 54, p=P(t, .1, .4), th=5, col=NA); z.arc(540, 640, 20, p=P(t, .2, .4), th=5, col=NA); z.et(meta, 540, 556, P(t, .2, .2), NA, 40); z.l(A, S(t, t_a, 1.7), HU, 5, dash=None); z.l(B, S(t, t_b, .55), NA, 7); z.et(a, 120, 1455, P(t, t_a + .1, .25), HU, 40, "l"); z.et(b, W - 96, 1330 - 270, P(t, t_b + .1, .25), NA, 40, "r")
    return lamina("caminos", dur, tit, dib, [a, b, t_a, t_b, meta, V3], filas)

def expendedora(dur, filas=(), caen=(), t_num=None, num=37, et="productos al día", tit="máquina expendedora · simulada"):
    """máquina de frente con charolas; en cada tiempo de `caen` se suelta un producto naranja; la pantallita cuenta hasta num"""
    x0, y0, w, h = 200, 520, 680, 880; gx, gy = 5, 5; r = np.random.default_rng(3); T_ = r.integers(0, 3, (gy, gx)); sel = [(int(r.integers(0, gx)), int(r.integers(0, gy - 1))) for _ in range(12)]
    def item(z, cx, yb, k, col, a): 
        if k == 0: z.rr(cx - 26, yb - 82, 52, 82, 9, 1, col=col, th=3, a=a, cab=False); z.l([(cx - 26, yb - 58), (cx + 26, yb - 58)], 1, col, 2, a, cab=False)
        elif k == 1: z.l([(cx - 32, yb), (cx - 26, yb - 72), (cx + 26, yb - 72), (cx + 32, yb)], 1, col, 3, a, cab=False, cerr=True); z.l([(cx - 26, yb - 60), (cx + 26, yb - 60)], 1, col, 2, a, cab=False)
        else: z.l([(cx - 20, yb), (cx - 20, yb - 56), (cx - 8, yb - 76), (cx - 8, yb - 92), (cx + 8, yb - 92), (cx + 8, yb - 76), (cx + 20, yb - 56), (cx + 20, yb)], 1, col, 3, a, cab=False, cerr=True)
    def dib(z, t):
        p = P(t, 0, .5); z.rr(x0, y0, w, h, 26, p, col=HU, th=5); vw = w * .72; z.rr(x0 + 26, y0 + 30, vw, h - 200, 12, P(t, .1, .5), col=GR, th=2.5); z.rr(x0 + 60, y0 + h - 140, vw - 70, 92, 12, P(t, .2, .4), col=HU, th=3); px = x0 + 26 + vw + 22; pw = w - vw - 26 - 48; z.rr(px, y0 + 40, pw, 96, 8, P(t, .2, .4), col=NA, th=3); hh = (h - 230) / gy
        for j in range(gy):
            yb = y0 + 44 + hh * (j + 1) - 12; z.l([(x0 + 26, yb + 4), (x0 + 26 + vw, yb + 4)], P(t, .1 + .05 * j, .4), G2, 2.5, cab=False)
            for i in range(gx):
                cx = x0 + 26 + vw * (i + .5) / gx; a = P(t, .2 + .02 * (i + j * 2), .25); k = [q for q, tq in enumerate(caen) if sel[q % 12] == (i, j) and t >= tq]
                if not k: item(z, cx, yb, T_[j, i], HU, a * .85)
                for q in k: f = t - caen[q]; y = min(yb + 2600 * f * f, y0 + h - 58); item(z, cx, y, T_[j, i], NA, 1 if f < 1.2 else max(0, 1 - (f - 1.2) * 3))
        [z.arc(px + pw * (.25 + .25 * (k % 3)), y0 + 190 + 52 * (k // 3), 15, p=P(t, .3 + .02 * k, .3), col=GR, th=2.5) for k in range(12)]; z.l([(px + pw / 2, y0 + 440), (px + pw / 2, y0 + 500)], P(t, .4, .3), NA, 8, cab=False)
        c = int(num * P(t, t_num, 1.)) if t_num is not None else sum(t >= q for q in caen); z.tx(f"{c:02d}", px + pw / 2, y0 + 108, "mono", 62, NA, P(t, .3, .2))
        if t_num is not None: z.et(et, W / 2, y0 + h + 66, P(t, t_num, .25), NA, 40)
    return lamina("expende", dur, tit, dib, [list(caen), t_num, num, et, V3], filas)
