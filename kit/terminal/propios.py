#!/usr/bin/env python3
"""PLANOS PROPIOS: tomas de fondo hechas con código, sin licencia de nadie. Se guardan como clips normales en $PROPIOS/mk/<id>.mp4 (900001…), 1080×1920, 24 fps, 6 s.
propios.py            hace los que falten    ·  propios.py hoja   una hoja con tres momentos de cada uno
Sirven donde el banco solo tiene clips de uso personal: servidores, código, datos, circuitos, redes, túneles, planetas y espacio."""
import sys, os, ctypes, math, json, subprocess, numpy as np, cv2
cv2.setNumThreads(1); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rutas import ROOT, fuente, lib
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
R_ = ROOT + "/"; W, H, FPS, DUR = 1080, 1920, 24, 6.0
_l = ctypes.CDLL(lib("clips")); F = ctypes.c_float; I = ctypes.c_int; P = lambda a: a.ctypes.data_as(ctypes.c_void_p); V = lambda *a: np.array(a, np.float32); _c = {}
def ruido(N=1024, semilla=4, oct=((6, .5), (13, .25), (27, .13), (55, .07), (111, .04), (223, .02))):
    k = ("r", N, semilla, oct)
    if k not in _c:
        r = np.random.default_rng(semilla); T = np.zeros((N, N), np.float32)
        for g, a in oct: q = r.random((g, g)).astype(np.float32); q = np.pad(q, 3, mode="wrap"); e = N / g; b = cv2.resize(q, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC); o = int(3 * e); T += a * b[o:o + N, o:o + N]
        T = (T - T.min()) / (T.max() - T.min()); _c[k] = np.ascontiguousarray(T.astype(np.float32))
    return _c[k]
def _O(): return np.zeros((H, W, 3), np.uint8)
def brilla(f, a=.7, s=12): g = cv2.resize(f, (W // 6, H // 6), interpolation=cv2.INTER_AREA); g = cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), s / 4), .5, cv2.GaussianBlur(g, (0, 0), s), .5, 0); return cv2.add(f, cv2.convertScaleAbs(cv2.resize(g, (W, H)), alpha=a))
AZUL, CIAN, VERDE, NARANJA, ROJO, BLANCO, MORADO, ROSA = V(.15, .45, 1.), V(.15, .85, 1.), V(.2, 1., .45), V(1., .42, .08), V(1., .10, .10), V(.8, .9, 1.), V(.5, .2, 1.), V(1., .2, .7)
def pasillo(vel=1.3, x0=0., yaw=0., pit=0., roll=0., seed=0, c=AZUL, c2=NARANJA, techo=1.6, falla=False):
    def f(i, t):
        o = _O(); te = techo * (.25 if falla and (i // 3) % 5 in (0, 3) else 1); _l.pasillo(I(W), I(H), F(t), F(vel), F(x0 + .06 * math.sin(t * .8)), F(yaw + .02 * math.sin(t * .6)), F(pit), F(roll + .015 * math.sin(t * .7)), I(seed), P(c), P(c2), F(te), P(o)); return brilla(o, .85)
    return f
def matriz(vel=1.2, roll=0., yaw=0., c=VERDE):
    import monitor; A = monitor.ea._atlas(18, 30).astype(np.float32) / 255; A = np.ascontiguousarray(A)
    def f(i, t): o = _O(); _l.matriz(I(W), I(H), F(t), F(vel), F(roll + .05 * math.sin(t * .5)), F(yaw), P(A), I(len(A)), I(18), I(30), P(c), P(o)); return brilla(o, .9, 9)
    return f
def tunel(lados=3, vel=2.2, giro=.12, c=MORADO, c2=CIAN): return lambda i, t: (lambda o: (_l.tunel(I(W), I(H), F(t), F(vel), I(lados), F(giro), P(c), P(c2), P(o)), brilla(o, .8, 14))[1])(_O())
def terreno(vel=1.3, alt=2.7, pit=-.13, semilla=9, c=V(.62, .30, .18), cs=V(1., .62, .34), solx=.2, oct=((7, .5), (15, .27), (31, .15), (63, .08), (127, .04), (255, .02))): return lambda i, t: (lambda o: (_l.terreno(I(W), I(H), F(t + 3), F(vel), F(alt), F(pit), P(ruido(1024, semilla, oct)), I(1024), P(c), P(cs), F(solx), P(o)), brilla(o, .5, 16))[1])(_O())
def nebulosa(vel=.055, giro=.03, c1=V(.10, .16, .55), c2=V(.95, .30, .55), c3=V(1., .75, .5), den=1.5, semilla=5): return lambda i, t: (lambda o: (_l.nebulosa(I(W), I(H), F(t + 2), F(vel), F(giro), P(ruido(1024, semilla)), I(1024), P(c1), P(c2), P(c3), F(den), P(o)), brilla(o, .55, 14))[1])(_O())
def _tex(tipo):
    if ("t", tipo) not in _c:
        MW, MH = 2048, 1024; r = np.random.default_rng(3); lo = np.linspace(0, 2 * np.pi, MW, endpoint=False); la = np.linspace(np.pi / 2, -np.pi / 2, MH); X = np.cos(la)[:, None] * np.cos(lo)[None]; Y = np.sin(la)[:, None] * np.ones(MW)[None]; Z = np.cos(la)[:, None] * np.sin(lo)[None]; n = np.zeros((MH, MW), np.float32)
        def ru(fr_, s): q = np.random.default_rng(s).random((34, 34, 34)).astype(np.float32); from scipy.ndimage import map_coordinates; return map_coordinates(q, [((v * fr_ + 40.3) % 32) for v in (X, Y, Z)], order=1)
        for k, (f_, a) in enumerate(((1.7, .5), (3.6, .26), (7.7, .14), (15, .08), (31, .05), (62, .03))): n += a * ru(f_, k + (3 if tipo == "luna" else 40))
        n = (n - n.min()) / (n.max() - n.min())
        if tipo == "luna":
            h = n * .5; r = np.random.default_rng(6)
            for _ in range(900):
                a = r.integers(0, MW); b = int(MH * (np.arccos(1 - 2 * r.random()) / np.pi)); R = 3 + 60 * r.random() ** 7; co = max(.12, math.cos(la[min(b, MH - 1)])); x0, x1 = int(a - R * 1.6 / co), int(a + R * 1.6 / co); y0, y1 = max(0, int(b - R * 1.6)), min(MH, int(b + R * 1.6)); yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.hypot((xx - a) * co, yy - b) / R; q = np.where(d < 1, -.22 * (1 - d ** 4), 0) + .12 * np.exp(-((d - 1.05) / .13) ** 2); np.add.at(h, (yy, xx % MW), (q * min(1, R / 14)).astype(np.float32))
            gx = np.roll(h, -1, 1) - np.roll(h, 1, 1); al = np.clip(.42 + .42 * (n - .5) * 1.6 + gx * 2.6, .05, 1); mar = np.clip((.47 - ru(1.5, 77)) * 5, 0, 1); al = al * (1 - .42 * mar); T = np.stack([al * 1.0, al * .97, al * .93], -1)
        else:                                              # planeta helado con océanos: no es la Tierra ni pretende serlo
            ti = np.clip((n - .52) * 9, 0, 1); hi = np.clip((np.abs(Y) - .80 + .25 * (n - .5)) * 9, 0, 1); nu = np.clip((ru(3.1, 90) * .5 + ru(6.8, 91) * .3 + ru(14, 92) * .2 - .53) * 7, 0, 1); mar = np.stack([.012 + 0 * n, .055 + .05 * n, .13 + .09 * n], -1); tie = np.stack([.20 + .24 * n, .19 + .17 * n, .11 + .1 * n], -1); T = mar * (1 - ti[..., None]) + tie * ti[..., None]; T = T * (1 - hi[..., None]) + .85 * hi[..., None]; T = T * (1 - .85 * nu[..., None]) + .85 * nu[..., None]
        _c[("t", tipo)] = np.ascontiguousarray(np.clip(T, 0, 1).astype(np.float32))
    return _c[("t", tipo)]
def planeta(tipo="mundo", cx=.5, cy=.5, rad=.62, vel=.012, incl=.3, l=(-.8, .35, .5), at=V(.25, .5, 1.), zoom=.05): T = _tex(tipo); return lambda i, t: (lambda o: (_l.planeta(I(W), I(H), F(t), F(cx), F(cy), F(rad * (1 + zoom * t)), F(vel), F(incl), F(l[0]), F(l[1]), F(l[2]), P(T), I(T.shape[1]), I(T.shape[0]), P(at), P(o)), brilla(o, .5, 14))[1])(_O())
def enano(col=(.75, .62, .55), **k): T = _tex("luna"); q = np.ascontiguousarray((T * np.array(col, np.float32) * 1.25).astype(np.float32)); _c[("t", "enano" + str(col))] = q; return planeta("enano" + str(col), **k)
# ── lo que se dibuja plano y se inclina: código, tableros, circuitos ──
def _inclina(T, t, rx=.55, ry=-.32, rz=.10, z=1.0, sx=0., sy=0., foco=.5, prof=1.):
    """lámina grande en perspectiva con profundidad de campo"""
    h, w = T.shape[:2]; cx, sx_, cy_, sy_, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz); Q = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]]) @ np.array([[1, 0, 0], [0, cx, -sx_], [0, sx_, cx]]); f = 1.5 * W; D = f / z; S = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); E = []
    for x, y in S: p = Q @ np.array([x - w / 2 + sx, y - h / 2 + sy, 0]); E.append([W / 2 + f * p[0] / (p[2] + D), H / 2 + f * p[1] / (p[2] + D)])
    M = cv2.getPerspectiveTransform(S, np.float32(E)); im = cv2.warpPerspective(T, M, (W, H), flags=cv2.INTER_AREA)
    if prof:
        b1 = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (0, 0), 4.5 * prof), (W, H)); y = np.linspace(0, 1, H); m = np.clip(np.abs(y - foco) * 3.4 - .28, 0, 1); m = cv2.merge([np.repeat((m * 255).astype(np.uint8)[:, None], W, 1)] * 3); im = cv2.add(cv2.multiply(im, 255 - m, scale=1 / 255), cv2.multiply(b1, m, scale=1 / 255))
    return im
_FM = lambda s: _c.setdefault(("f", s), ImageFont.truetype(fuente("IBMPlexMono-Medium.ttf"), s))
def _codigo(col, w=2100, n=150, s=40, semilla=2):
    """hoja larga de código real, propio, con colores por tipo de palabra"""
    k = ("co", str(col), w, n, s, semilla)
    if k not in _c:
        L = [l.rstrip()[:78] for l in open(os.path.dirname(os.path.abspath(__file__)) + "/" + ["cine.py", "monitor.py", "trazo.py", "propios.py"][semilla % 4]) if 12 < len(l.strip())]; r = np.random.default_rng(semilla); i0 = int(r.integers(0, max(1, len(L) - n))); im = Image.new("RGB", (w, int(n * s * 1.5))); d = ImageDraw.Draw(im); a, b, c = [tuple(int(v * 255) for v in q) for q in col]
        import re
        for j, l in enumerate(L[i0:i0 + n]):
            x = 120; y = int(j * s * 1.5); d.text((20, y), f"{j + i0:>4}", font=_FM(s), fill=tuple(int(v * .35) for v in a)); x += 40
            for tk in re.findall(r"\s+|\w+|[^\w\s]", l): cc = b if tk in ("def", "for", "if", "return", "in", "lambda", "import", "else", "class", "from", "and", "not") else c if tk[:1].isdigit() or tk in "\"'" else a; d.text((x, y), tk, font=_FM(s), fill=cc); x += _FM(s).getlength(tk)
        _c[k] = np.array(im)
    return _c[k]
def codigo(col=(VERDE, VERDE * 1., V(.8, 1, .85)), rx=.5, ry=-.35, rz=.12, z=1.25, vel=170, semilla=2, foco=.5, cursor=None):
    def f(i, t):
        T = _codigo(col, semilla=semilla); a = int(200 + vel * t) % (len(T) - 2700); q = T[a:a + 2600]; o = _inclina(q, t, rx, ry + .02 * math.sin(t * .5), rz, z, -60, 0, foco); return brilla(cv2.convertScaleAbs(o, alpha=1.1), .8, 10)
    return f
def _cr(w, h): a = np.zeros((h, w, 4), np.uint8); s = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, w, h); return a, s, cairo.Context(s)
def tablero(c=CIAN, c2=NARANJA, semilla=3, rx=.42, ry=.38, rz=-.08, z=1.02, foco=.5):
    """pantalla de datos inventados: curvas, barras, anillo, dispersión y cifras que se mueven"""
    r = np.random.default_rng(semilla); K = [np.cumsum(r.normal(.004, .03, 400)) for _ in range(3)]; Bz = r.uniform(.15, 1, (24, 2)); Pq = r.random((90, 3)); TX = ["entradas", "salidas", "pedidos", "costo", "error", "tiempo"]; vals = r.uniform(100, 9000, 6)
    def f(i, t):
        w, h = 1900, 2700; a, s, x = _cr(w, h); x.set_source_rgb(.008, .012, .018); x.paint(); C = lambda q, al=1: x.set_source_rgba(float(q[0]), float(q[1]), float(q[2]), al)
        def caja(X, Y, WW, HH): x.rectangle(X, Y, WW, HH); C(c, .05); x.fill_preserve(); C(c, .28); x.set_line_width(2.5); x.stroke()
        x.select_font_face("IBM Plex Mono"); caja(60, 60, 1780, 800)
        for g in range(1, 6): x.move_to(100, 60 + g * 133); x.line_to(1800, 60 + g * 133); C(c, .10); x.set_line_width(2); x.stroke()
        o = int(t * 26)
        for k, y in enumerate(K):
            q = y[o:o + 170]; q = (q - y.min()) / (y.max() - y.min()); cc = c2 if k == 0 else c; [x.line_to(100 + j * 10, 800 - v * 660) for j, v in enumerate(q)]; C(cc, 1 if k == 0 else .55); x.set_line_width(8 if k == 0 else 4); x.stroke(); x.arc(100 + 169 * 10, 800 - q[-1] * 660, 14, 0, 7); C(cc); x.fill()
        caja(60, 910, 860, 640); [(x.rectangle(100 + j * 33, 1500 - 520 * (b[0] * (.7 + .3 * math.sin(t * 2.2 + j * .7 + b[1] * 6))), 22, 520 * (b[0] * (.7 + .3 * math.sin(t * 2.2 + j * .7 + b[1] * 6)))), C(c2 if j == 17 else c, .95 if j == 17 else .6), x.fill()) for j, b in enumerate(Bz)]
        caja(980, 910, 860, 640); p = .62 + .06 * math.sin(t); x.arc(1410, 1230, 220, 0, 7); C(c, .16); x.set_line_width(56); x.stroke(); x.arc(1410, 1230, 220, -1.57, -1.57 + 6.283 * p); C(c2); x.stroke(); x.set_font_size(120); tx = f"{p * 100:.0f}%"; x.move_to(1410 - x.text_extents(tx)[4] / 2, 1272); C(BLANCO); x.show_text(tx)
        for j in range(6): X, Y = 60 + (j % 3) * 600, 1600 + (j // 3) * 300; caja(X, Y, 560, 250); x.set_font_size(44); x.move_to(X + 36, Y + 74); C(c, .7); x.show_text(TX[j]); x.set_font_size(104); x.move_to(X + 36, Y + 196); C(c2 if j == 3 else BLANCO, .95); x.show_text(f"{int(vals[j] * (1 + .05 * math.sin(t * 3 + j)) + i * 3):,}")
        caja(60, 2220, 1780, 420); [(x.arc(120 + (u + t * .02 * (1 + s_)) % 1 * 1660, 2600 - v * 340, 6 + 12 * s_, 0, 7), C(c2 if s_ > .86 else c, .85 if s_ > .86 else .45), x.fill()) for u, v, s_ in Pq]
        s.flush(); return brilla(_inclina(a[:, :, 2::-1].copy(), t, rx, ry + .05 * math.sin(t * .5), rz, z * (1 + .02 * t), 0, 60 * t - 160, foco), .75, 10)
    return f
def circuito(c=CIAN, c2=NARANJA, semilla=5, z=1.35, rx=.62, ry=.25, rz=.3):
    """placa de circuito: pistas a 45°, chips y pulsos de luz que corren"""
    r = np.random.default_rng(semilla); w, h = 2000, 2800; a, s, x = _cr(w, h); x.set_source_rgb(.006, .014, .016); x.paint(); Pt = []; x.set_line_cap(cairo.LINE_CAP_ROUND); x.set_line_join(cairo.LINE_JOIN_ROUND)
    chips = [(600, 1000, 800, 800)] + [(int(r.integers(0, 16)) * 120, int(r.integers(0, 22)) * 120, int(r.integers(1, 4)) * 90, int(r.integers(1, 3)) * 90) for _ in range(24)]; D_ = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    for k in range(150):
        lado = k % 4; u = r.random(); X, Y = (600 + 800 * u, 1000) if lado == 0 else (1400, 1000 + 800 * u) if lado == 1 else (600 + 800 * u, 1800) if lado == 2 else (600, 1000 + 800 * u); d = {0: 6, 1: 0, 2: 2, 3: 4}[lado]; q = [(X, Y)]
        for _ in range(int(r.integers(3, 7))): L = float(r.integers(2, 9)) * 40; X += D_[d][0] * L; Y += D_[d][1] * L; q.append((X, Y)); d = (d + int(r.choice([-1, 1]))) % 8
        Pt.append(np.array(q)); [x.line_to(*p) for p in q]; x.set_source_rgba(*[float(v) * .55 for v in c], .9); x.set_line_width(float(r.choice([5, 7, 10]))); x.stroke(); x.arc(X, Y, 15, 0, 7); x.set_source_rgba(.75, .62, .3, 1); x.set_line_width(7); x.stroke()
    for X, Y, WW, HH in chips[::-1]:
        [(x.rectangle(X + 14 + j * 22, Y - 12, 10, HH + 24), x.set_source_rgba(.62, .60, .5, .9), x.fill()) for j in range(int((WW - 20) / 22))]; x.rectangle(X, Y, WW, HH); x.set_source_rgb(.030, .034, .038); x.fill_preserve(); x.set_source_rgba(.4, .5, .55, .5); x.set_line_width(4); x.stroke()
    for gx in range(8):
        for gy in range(8): x.rectangle(696 + gx * 77, 1096 + gy * 77, 66, 66); q_ = r.random(); x.set_source_rgba(*[float(v) * (.10 + .5 * q_ ** 3) for v in (c2 if q_ > .5 else c)], 1); x.fill()
    [(x.move_to(690, 1168 + k * 77), x.line_to(1310, 1168 + k * 77), x.set_source_rgba(0, 0, 0, .8), x.set_line_width(3), x.stroke()) for k in range(7)]
    x.rectangle(680, 1080, 640, 640); x.set_source_rgba(*[float(v) for v in c2], .9); x.set_line_width(6); x.stroke(); s.flush(); base = a[:, :, 2::-1].copy(); Lg = [np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]) for q in Pt]
    def f(i, t):
        T = base.copy(); q = .5 + .5 * math.sin(t * 3); T[1090:1710, 690:1310] = cv2.convertScaleAbs(T[1090:1710, 690:1310], alpha=.75 + .75 * q)
        for k, (p, L) in enumerate(zip(Pt, Lg)):
            u = ((t * (.5 + .5 * ((k * 37) % 10) / 10) + k * .137) % 1.4) * L[-1]
            for g in range(12):
                v = u - g * 9
                if 0 < v < L[-1]: j = int(np.searchsorted(L, v)) - 1; e = (v - L[j]) / (L[j + 1] - L[j]); y = p[j] + (p[j + 1] - p[j]) * e; cv2.circle(T, (int(y[0]), int(y[1])), max(2, 9 - g // 2), tuple(int(m * 255 * (1 - g / 12)) for m in (c2 if k % 5 == 0 else BLANCO)), -1, cv2.LINE_AA)
        return brilla(_inclina(T, t, rx, ry, rz + .03 * t, z * (1 + .05 * t), 0, 0, .52), .9, 11)
    return f
def red(c=CIAN, c2=NARANJA, n=220, rad=430, semilla=2, vel=.35, plana=False):
    """nube de nodos que gira, unidos por cercanía; algunos pulsan"""
    r = np.random.default_rng(semilla); k = np.arange(n) + .5; fi = np.arccos(1 - 2 * k / n); g = math.pi * (1 + 5 ** .5) * k; Q = np.stack([np.cos(g) * np.sin(fi), np.cos(fi), np.sin(g) * np.sin(fi)], 1) * r.uniform(.72 if not plana else .2, 1.08, n)[:, None]; dd = np.linalg.norm(Q[:, None] - Q[None], axis=2); E = [(a, b) for a in range(n) for b in np.argsort(dd[a])[1:4] if a < b]; hot = r.random(n) > .93
    def f(i, t):
        a_, s, x = _cr(W, H); x.set_source_rgb(.004, .006, .010); x.paint(); y = t * vel; Rr = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]) @ np.array([[1, 0, 0], [0, math.cos(.35), -math.sin(.35)], [0, math.sin(.35), math.cos(.35)]]); q = Q @ Rr.T; e = 3.2 / (3.2 + q[:, 2]); zo = 1 + .06 * t; X = W / 2 + q[:, 0] * rad * e * zo; Y = H * .5 + q[:, 1] * rad * e * 1.25 * zo; al = np.clip((e - .72) * 2.1, .06, 1)
        for a, b in E: x.move_to(X[a], Y[a]); x.line_to(X[b], Y[b]); x.set_source_rgba(*[float(v) for v in c], float(al[a] * .42)); x.set_line_width(2.2 * e[a]); x.stroke()
        for j in range(n): p = .6 + .4 * math.sin(t * 5 + j) if hot[j] else 1; x.arc(X[j], Y[j], (11 * p if hot[j] else 4.6) * e[j], 0, 7); x.set_source_rgba(*[float(v) for v in (c2 if hot[j] else BLANCO)], float(al[j])); x.fill()
        s.flush(); return brilla(a_[:, :, 2::-1].copy(), .95, 12)
    return f
def agujero(**k):
    import hoyo; z0, z1 = k.pop("z", (1.5, 1.9)); return lambda i, t: hoyo.cuadro(t + k.get("t0", 0), zoom=z0 + (z1 - z0) * t / DUR, **{a: b for a, b in k.items() if a != "t0"})
GRIS2 = V(.55, .6, .66)
L = {900001: ("pasillo de servidores, avance", ["server"], pasillo()), 900002: ("servidores de cerca, lateral", ["server"], pasillo(.5, -.45, -.72, 0, 0, 3, CIAN, NARANJA, 1.2)), 900003: ("servidores en rojo, ataque", ["server"], pasillo(2.4, .1, .05, 0, .10, 7, ROJO, NARANJA, 1.3, True)), 900004: ("servidores de noche, casi sin luz", ["server"], pasillo(.8, .3, .22, .05, 0, 12, V(.12, .3, .8), CIAN, .12)),
     900005: ("servidores ámbar, marcha atrás", ["server"], pasillo(-1.1, -.2, .12, -.05, -.06, 19, NARANJA, BLANCO, 1.0)), 900006: ("luces de servidor muy de cerca", ["server"], pasillo(.22, .62, .95, .05, .05, 25, VERDE, NARANJA, .2)), 900007: ("servidores azules, giro", ["server"], pasillo(1.0, .25, -.30, .10, .16, 31, AZUL, ROSA, 1.7)),
     900011: ("pasillo de código verde", ["code"], matriz()), 900012: ("pasillo de código naranja", ["code"], matriz(1.7, .35, .15, NARANJA)), 900013: ("pasillo de código azul", ["code"], matriz(.8, -.25, -.2, CIAN)),
     900021: ("código verde que corre", ["code"], codigo()), 900022: ("código de color, inclinado", ["code"], codigo((BLANCO * .85, NARANJA, CIAN), .35, .42, -.12, 1.5, 120, 1, .45)), 900023: ("código azul muy de cerca", ["code"], codigo((CIAN, BLANCO, ROSA), .7, -.2, .25, 1.9, 210, 0, .55)), 900024: ("código naranja", ["code"], codigo((NARANJA, BLANCO, V(1, .8, .5)), -.45, .3, .10, 1.35, -150, 2, .5)), 900025: ("código blanco, cenital", ["code"], codigo((BLANCO * .8, CIAN, NARANJA), .12, -.12, -.05, 1.05, 260, 1, .5)),
     900031: ("tablero de datos cian", ["data"], tablero()), 900032: ("tablero de datos verde", ["data"], tablero(VERDE, NARANJA, 8, -.35, -.42, .10, 1.15, .45)), 900033: ("tablero de datos morado", ["data"], tablero(MORADO * 1.3, CIAN, 14, .6, .1, .22, 1.3, .55)), 900034: ("tablero de datos ámbar", ["data"], tablero(NARANJA, BLANCO, 21, .3, -.5, -.12, 1.1, .5)),
     900041: ("placa de circuito cian", ["chip"], circuito()), 900042: ("placa de circuito verde", ["chip"], circuito(VERDE, NARANJA, 9, 1.8, .5, -.3, -.4)), 900051: ("red de nodos", ["network"], red()), 900052: ("red de nodos naranja", ["network"], red(NARANJA, BLANCO, 150, 520, 7, .6)), 900053: ("red de nodos verde densa", ["network"], red(VERDE, NARANJA, 340, 460, 5, -.3)),
     900061: ("túnel triangular", ["tunnel"], tunel()), 900062: ("túnel hexagonal", ["tunnel"], tunel(6, 1.8, -.10, CIAN, NARANJA)), 900063: ("túnel cuadrado rojo", ["tunnel"], tunel(4, 3., .22, ROJO, V(1, .5, .1))),
     900071: ("vuelo sobre planeta rojo", ["planet"], terreno()), 900072: ("vuelo sobre planeta helado", ["planet"], terreno(1.6, 2.6, -.10, 15, V(.32, .42, .56), V(.55, .78, 1.), -.22)), 900073: ("vuelo sobre planeta oscuro", ["planet"], terreno(.9, 2.9, -.18, 21, V(.34, .30, .30), V(1., .45, .15), .05)),
     900081: ("nebulosa rosa y azul", ["galaxy"], nebulosa()), 900082: ("nebulosa ámbar", ["galaxy"], nebulosa(.07, -.04, V(.35, .10, .04), V(1., .5, .16), V(1., .85, .6), 1.6, 11)), 900083: ("vuelo entre estrellas", ["galaxy"], nebulosa(.11, .05, V(.05, .10, .24), V(.12, .3, .5), V(.5, .7, 1.), .5, 17)), 900084: ("nebulosa verde azulada", ["galaxy"], nebulosa(.05, .02, V(.03, .20, .26), V(.20, .85, .70), V(.9, 1., .8), 1.4, 23)),
     900091: ("planeta con océanos que gira", ["planet"], planeta()), 900092: ("luna", ["planet"], planeta("luna", .5, .5, .56, .006, .2, (-.7, .3, .45), V(0, 0, 0))), 900093: ("mundo enano rojizo", ["planet"], enano((.95, .62, .45), cx=.62, cy=.52, rad=.40, vel=.02, incl=.5, l=(-.9, .25, .25), at=V(.10, .04, .02), zoom=.08)), 900094: ("luna en cuarto, enorme", ["planet"], planeta("luna", .9, .62, 1.05, .004, -.3, (-.95, .3, .10), V(0, 0, 0), .02)), 900095: ("planeta al amanecer", ["planet"], planeta("mundo", .5, 1.02, 1.15, .006, .1, (.2, .75, -.25), V(.3, .55, 1.2), .01)),
     900101: ("agujero negro propio", ["black hole"], agujero(incl=8.)), 900102: ("agujero negro propio, de cerca", ["black hole"], agujero(incl=8., z=(3.2, 4.6), cy=.46, giro=14, t0=9)), 900103: ("agujero negro propio, alto", ["black hole"], agujero(incl=25., z=(1.7, 2.4), giro=-10, t0=20))}
def haz(k, f, dur=DUR):
    out = f"{R_}mk/{k}.mp4"; n = int(dur * FPS); tmp = out + ".tmp.mp4"; p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-threads", "1", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(f(i, i / FPS).tobytes())
    p.stdin.close(); p.wait(); os.rename(tmp, out)
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "hoja":
        import time; q = [int(x) for x in a[2:]] or list(L); M = []
        for k in q:
            t0 = time.time(); fr = [L[k][2](int(t * 24), t) for t in (1., 4.)]; print(k, L[k][0], round((time.time() - t0) / 2, 2)); M.append(np.hstack([cv2.resize(x, (180, 320), interpolation=cv2.INTER_AREA) for x in fr]))
        while len(M) % 7: M.append(np.zeros_like(M[0]))
        cv2.imwrite(a[1], np.vstack([np.hstack(M[j:j + 7]) for j in range(0, len(M), 7)])[:, :, ::-1])
    else:
        f = [k for k in L if not os.path.exists(f"{R_}mk/{k}.mp4") and (not a or str(k) in a)]; hij = []
        for w in range(2):
            pid = os.fork()
            if pid == 0:
                for k in f[w::2]: haz(k, L[k][2]); print(k, L[k][0], flush=True)
                os._exit(0)
            hij.append(pid)
        [os.waitpid(p, 0) for p in hij]
