#!/usr/bin/env python3
"""Láminas técnicas sobre negro: retícula de puntos casi invisible con una onda de luz, trazo blanco fino que se dibuja con una cabeza luminosa,
objetos 3D de alambre, cotas y llamadas en mono, rótulo (marca con cursor · FIG. nn) y naranja SOLO para lo que importa.
Una lámina nueva: def mia(dur, filas=()): def dib(z, t): …dibuja con z.l, z.arc, z.cota, z.llama…; return lamina("mia", dur, "título", dib, [parámetros], filas)"""
import math, numpy as np, cv2, cairocffi as cairo
import cine
from cine import W, H, FPS, mask, ancho, cabe, ease, expo, fr
HU = (246, 245, 240); NA = (255, 122, 26); GR = (150, 152, 158); G2 = (74, 76, 82); RO = (255, 70, 60)
V = 3; FIG = {"n": 0}
cl = lambda v, a=0., b=1.: min(b, max(a, v))
def P(t, a, d=.4): return ease((t - a) / max(d, 1e-3))
def S(t, a, d=.4): x = cl((t - a) / max(d, 1e-3)); return x * x * (3 - 2 * x)
mz = lambda a, b, k: a + (b - a) * k
_gr = {}
def _reticula():
    if not _gr:
        a = np.zeros((H, W, 4), np.uint8)
        for y in range(60, H, 60):
            for x in range(60, W, 60): cv2.circle(a, (x, y), 1, (120, 116, 112, 255), -1, cv2.LINE_AA)
        _gr["base"] = (a * .42).astype(np.uint8); _gr["luz"] = a
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); _gr["r"] = np.hypot(xx - W / 16, yy - H * .45 / 8) * 8
    return _gr
class Z:
    """lienzo de línea (cairo) sobre un arreglo BGRA; el brillo se suma al final"""
    def __init__(s, t):
        g = _reticula(); s.im = g["base"].copy(); s.t = t; r = (t * 520) % 1700; m = np.exp(-((g["r"] - r) / 150) ** 2); m = cv2.resize(m, (W, H))
        s.im = cv2.add(s.im, cv2.convertScaleAbs(cv2.multiply(g["luz"].astype(np.float32), cv2.merge([m] * 4)))); s.im[..., 3] = 255
        s.su = cairo.ImageSurface.create_for_data(memoryview(s.im.reshape(-1)), cairo.FORMAT_ARGB32, W, H); s.c = cairo.Context(s.su); s.c.set_line_cap(cairo.LINE_CAP_ROUND); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.cab = []
    def col(s, c, a): s.c.set_source_rgba(c[0] / 255, c[1] / 255, c[2] / 255, cl(a))
    def l(s, pts, p=1., col=HU, th=3., a=1., cab=True, dash=None, cerr=False, fill=None):
        """polilínea que se dibuja hasta la fracción p, con cabeza de luz; fill = (color, alfa)"""
        if p <= 0 or a <= .01 or len(pts) < 2: return
        q = np.asarray(pts, float)
        if cerr: q = np.vstack([q, q[:1]])
        if fill: s.c.new_path(); [s.c.line_to(*u) for u in q]; s.col(*fill); s.c.fill()
        if p < 1:
            seg = np.hypot(*np.diff(q, axis=0).T); ac = np.concatenate([[0], np.cumsum(seg)]); o = ac[-1] * p; k = int(np.searchsorted(ac, o)); k = max(1, min(k, len(q) - 1)); u = (o - ac[k - 1]) / max(seg[k - 1], 1e-6); fin = q[k - 1] + (q[k] - q[k - 1]) * u; q = np.vstack([q[:k], fin[None]])
            if cab: s.cab.append((fin[0], fin[1], col, a))
        s.c.new_path(); s.c.move_to(*q[0]); [s.c.line_to(*u) for u in q[1:]]; s.col(col, a); s.c.set_line_width(th); s.c.set_dash(dash or []); s.c.stroke(); s.c.set_dash([])
    def seg(s, L, col=HU, th=2., a=1.):
        """muchos segmentos sueltos con el mismo trazo: [(x0,y0,x1,y1)]"""
        if a <= .01 or not len(L): return
        s.c.new_path()
        for x0, y0, x1, y1 in L: s.c.move_to(x0, y0); s.c.line_to(x1, y1)
        s.col(col, a); s.c.set_line_width(th); s.c.stroke()
    def arc(s, x, y, r, a0=0, a1=360, p=1., n=72, **k): s.l([(x + r * math.cos(math.radians(q)), y + r * math.sin(math.radians(q))) for q in np.linspace(a0, a1, n)], p, **k)
    def eli(s, x, y, rx, ry, p=1., rot=0, a0=0, n=96, **k):
        c, d = math.cos(rot), math.sin(rot); s.l([(x + rx * math.cos(q) * c - ry * math.sin(q) * d, y + rx * math.cos(q) * d + ry * math.sin(q) * c) for q in np.linspace(a0, a0 + 2 * math.pi, n)], p, **k)
    def pt(s, x, y, r, col=HU, a=1.):
        if a <= .01 or r <= 0: return
        s.c.new_path(); s.c.arc(x, y, r, 0, 7); s.col(col, a); s.c.fill()
    def pts(s, L, r, col=HU, a=1.):
        if a <= .01: return
        s.c.new_path(); [(s.c.move_to(x + r, y), s.c.arc(x, y, r, 0, 6.2832)) for x, y in L]; s.col(col, a); s.c.fill()
    def rr(s, x, y, w, h, r=20, p=1., fill=None, **k):
        q = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)): q += [(cx + r * math.cos(math.radians(v)), cy + r * math.sin(math.radians(v))) for v in np.linspace(a0, a0 + 90, 9)]
        s.l(q, p, cerr=True, fill=fill, **k)
    def tx(s, t, x, y, f="mono", sz=28, col=GR, a=1., anc="m", tr=None, blur=0, sy=1.):
        """texto con máscara de cine.py; y = línea base"""
        if a <= .01 or not t: return
        m, w, bl, pad = mask(t, f, sz, tr)
        if sy != 1: m = cv2.resize(m, None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC); bl *= sy
        X = x - pad - (0 if anc == "l" else w / 2 if anc == "m" else w); Y = y - bl
        if blur: m = cv2.GaussianBlur(cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), blur); X -= 40; Y -= 40
        X, Y = int(round(X)), int(round(Y)); h, w_ = m.shape; x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w_), min(H, Y + h)
        if x1 <= x0 or y1 <= y0: return
        s.su.flush(); q = m[y0 - Y:y1 - Y, x0 - X:x1 - X].astype(np.float32)[..., None] * (a / 255); r = s.im[y0:y1, x0:x1, :3]; r[:] = (r * (1 - q) + np.array(col[::-1], np.float32) * q).astype(np.uint8); s.su.mark_dirty()
    def et(s, t, x, y, a=1., col=GR, sz=28, anc="m"): s.tx(t.upper(), x, y, "mono", sz, col, a, anc, .10)
    def tec(s, tx, x, y, t0, sz=28, col=GR, anc="l", cps=34):
        """rótulo que se teclea"""
        n = int((s.t - t0) * cps)
        if n > 0: s.et(tx[:n], x if anc == "l" else x - ancho(tx.upper(), "mono", sz, .10) * (.5 if anc == "m" else 1), y, 1, col, sz, "l")
    def filas(s, F):
        for ws, y, tam in F:
            f = ws[0][2].get("f", "sb") if len(ws[0]) > 2 else "sb"; an = [ancho(w[0], (w[2].get("f", "sb") if len(w) > 2 else "sb"), tam) for w in ws]; x = W / 2 - (sum(an) + .30 * tam * (len(ws) - 1)) / 2
            for w, aw in zip(ws, an):
                n = fr(s.t, w[1]); o = w[2] if len(w) > 2 else {}
                if n >= 0: s.tx(w[0], x, y * H + (14, 6, 2)[n] if n < 3 else x and y * H, o.get("f", "sb"), tam, o.get("col", HU), (.35, .7, .92)[n] if n < 3 else 1, "l", blur=(12, 6, 2)[n] if n < 3 else 0)
                x += aw + .30 * tam
    def cota(s, x0, y0, x1, y1, tx, t0, col=NA, lado=1, sz=44, d=.5):
        """línea de medida con topes y cifra"""
        p = P(s.t, t0, d)
        if p <= 0: return
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = (x1 - x0) / 2 * p, (y1 - y0) / 2 * p; s.l([(cx - hx, cy - hy), (cx + hx, cy + hy)], 1, col, 3)
        for g in (-1, 1): s.l([(cx + g * hx - uy * 16, cy + g * hy + ux * 16), (cx + g * hx + uy * 16, cy + g * hy - ux * 16)], 1, col, 3)
        s.et(tx, cx - uy * 40 * lado, cy + ux * 40 * lado + sz * .36 + (16 * lado if abs(ux) > .7 else 0), P(s.t, t0 + .15, .25), col, sz)
    def llama(s, x, y, x2, y2, tx, t0, col=HU, sz=38, r=8, sub=None):
        """llamada: punto → codo → rótulo"""
        p = P(s.t, t0, .35)
        if p <= 0: return
        s.pt(x, y, r * p, col); s.arc(x, y, r + 14 * p, a=.6 * p, col=col, th=2); g = 1 if x2 >= x else -1; an = ancho(tx.upper(), "mono", sz, .06); s.l([(x, y), (x2, y2), (x2 + g * an, y2)], p, col, 2.5); s.tx(tx.upper(), x2, y2 - 16, "mono", sz, col, P(s.t, t0 + .15, .2), "l" if g > 0 else "r", .06)
        if sub: s.et(sub, x2, y2 + 40, P(s.t, t0 + .3, .2), GR, 26, "l" if g > 0 else "r")
    def sale(s, glow=1.):
        for x, y, c, a in s.cab: s.pt(x, y, 7, HU, a); s.pt(x, y, 16, c, .35 * a)
        s.su.flush(); im = s.im[..., :3]; q = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = cv2.resize(q, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        g = cv2.add(cv2.resize(cv2.GaussianBlur(q, (0, 0), 3.2), (W, H)), cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(o, (0, 0), 6), (W, H)), alpha=.95)); return cv2.cvtColor(cv2.addWeighted(im, 1, g, .78 * glow, 0), cv2.COLOR_BGR2RGB)

def rotulo(z, t, dur, fig, tit):
    """marco de lámina: marca con cursor, número de figura, filetes y reloj"""
    p = P(t, 0, .5); z.l([(84, 268), (84 + 912 * p, 268)], 1, G2, 1.5, cab=False); z.tec(cine.MARCA, 84, 246, .05, 25, GR);
    if int(t * 2.4) % 2 == 0: z.c.rectangle(84 + ancho(cine.MARCA.upper(), "mono", 25, .10) + 12, 226, 13, 23); z.col(NA, 1); z.c.fill()
    z.et(f"fig. {fig:02d}", W - 84, 246, p, HU, 25, "r"); z.l([(W - 84, 1590), (W - 84 - 912 * p, 1590)], 1, G2, 1.5, cab=False); z.et(tit, 84, 1628, P(t, .2, .3), GR, 25, "l"); z.et(f"t+{t:05.2f}", W - 84, 1628, p, G2, 25, "r")
    for i in range(25): x = 84 + 912 * i / 24; z.l([(x, 1590), (x, 1590 - (14 if i % 6 == 0 else 7))], 1, G2 if i / 24 > t / dur else GR, 1.5, P(t, .1 + .012 * i, .15), cab=False)
def lamina(nombre, dur, tit, dib, par, filas=(), marco=True, glow=1.):
    FIG["n"] += 1; fig = FIG["n"]
    def draw(i, t):
        z = Z(t)
        if marco: rotulo(z, t, dur, fig, tit)
        z.c.save(); q = 1 + .035 * t / max(.1, dur); z.c.translate(W / 2 * (1 - q), H * .47 * (1 - q)); z.c.scale(q, q); dib(z, t); z.c.restore(); z.filas(filas); return z.sale(glow)
    draw.quieta = True; return cine.render("trazo_" + nombre, dur, draw, [par, filas, tit, fig, marco, V, cine.MARCA])
def cam3(pts, yaw=0., pit=.35, cx=W / 2, cy=H * .47, esc=300., f=4.5, roll=0.):
    """puntos 3D (x derecha, y arriba, z hacia el fondo) → pantalla; devuelve (N×2, profundidad 0 cerca … 1 lejos)"""
    q = np.asarray(pts, float); c, d = math.cos(yaw), math.sin(yaw); x = q[:, 0] * c + q[:, 2] * d; z = -q[:, 0] * d + q[:, 2] * c; c, d = math.cos(pit), math.sin(pit); y = q[:, 1] * c - z * d * -1; z2 = q[:, 1] * -d + z * c; k = f / (f + z2)
    X = x * k * esc; Y = -y * k * esc
    if roll: c, d = math.cos(roll), math.sin(roll); X, Y = X * c - Y * d, X * d + Y * c
    return np.stack([cx + X, cy + Y], 1), np.clip((z2 + 1.6) / 3.2, 0, 1)
def nube(n, semilla=3): i = np.arange(n) + .5; f = np.arccos(1 - 2 * i / n); g = math.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(g) * np.sin(f), np.cos(f), np.sin(g) * np.sin(f)], 1)
