#!/usr/bin/env python3
"""Agujero negro propio, trazado rayo por rayo (Schwarzschild), en C. mapa(incl) se calcula una vez y se guarda; cuadro(...) pinta 1080×1920 en menos de 0.2 s."""
import ctypes, numpy as np, cv2, os
from concurrent.futures import ThreadPoolExecutor
from rutas import ROOT, lib
D = f"{ROOT}/cine/hoyo/"; _l = ctypes.CDLL(lib("hoyo")); F = ctypes.c_float; I = ctypes.c_int; _c = {}
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def mapa(incl=9., dist=30., fov=.95, w=1350, h=2400):
    k = f"m_{incl:g}_{dist:g}_{fov:g}_{w}x{h}"
    if k not in _c:
        f = D + k + ".npy"
        if not os.path.exists(f):
            os.makedirs(D, exist_ok=True); M = np.zeros((h, w, 12), np.float32); n = 16; b = np.linspace(0, h, n + 1).astype(int)
            with ThreadPoolExecutor(2) as ex: list(ex.map(lambda q: _l.mapa(I(w), I(h), F(dist), F(np.radians(incl)), F(fov), F(0), F(0), I(int(b[q])), I(int(b[q + 1])), _p(M)), range(n)))
            np.save(f + f".{os.getpid()}.npy", M); os.replace(f + f".{os.getpid()}.npy", f)
        _c[k] = np.load(f)
    return _c[k]
def _ruido():
    if "T" not in _c:
        r = np.random.default_rng(8); TW, TH = 2048, 512; T = np.zeros((TH, TW), np.float32)
        for gx, gy, a in ((10, 14, .30), (26, 46, .30), (60, 120, .24), (150, 260, .16)):
            g = r.random((gy, gx)).astype(np.float32); g = np.hstack([g[:, -3:], g, g[:, :3]]); q = cv2.resize(g, (int(TW * (gx + 6) / gx), TH), interpolation=cv2.INTER_CUBIC); x0 = int(3 * TW / gx); T += a * q[:, x0:x0 + TW]
        T = (T - T.min()) / (T.max() - T.min()); _c["T"] = np.ascontiguousarray(np.clip(T * 1.12 - .06, 0, 1))
        E = np.zeros((1024, 2048), np.float32)
        for _ in range(5200): E[r.integers(1024), r.integers(2048)] += r.random() ** 5 * 3.2 + .10
        E = cv2.GaussianBlur(E, (0, 0), .7) * 1.9; n = cv2.resize(r.random((8, 16)).astype(np.float32), (2048, 1024), interpolation=cv2.INTER_CUBIC); _c["E"] = np.ascontiguousarray(E + np.clip(n - .55, 0, 1) * .035)
    return _c["T"], _c["E"]
def cuadro(t, incl=9., zoom=1., cx=.5, cy=.5, giro=0., sel=0., expo=1., col=(1.15, .46, .10), W=1080, H=1920, dist=30., fov=.95):
    M = mapa(incl, dist, fov); T, E = _ruido(); O = np.zeros((H, W, 3), np.uint8); q = np.array(col, np.float32)
    _l.pinta(I(W), I(H), _p(M), I(M.shape[1]), I(M.shape[0]), _p(T), I(T.shape[1]), I(T.shape[0]), _p(E), I(E.shape[1]), I(E.shape[0]), F(t), F(zoom), F(cx), F(cy), F(np.radians(giro)), F(sel), F(expo), _p(q), _p(O))
    g = cv2.resize(O, (W // 6, H // 6), interpolation=cv2.INTER_AREA); g = cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 3), .5, cv2.GaussianBlur(g, (0, 0), 14), .5, 0); return cv2.add(O, cv2.convertScaleAbs(cv2.resize(g, (W, H)), alpha=.75))
def rayos(bs, x0=9., pasos=2600, dl=.012):
    """trayectorias planas de la luz (rs = 1) para dibujarlas: lista de arreglos (n, 2)"""
    out = []
    for b in bs:
        p = np.array([-x0, b], float); v = np.array([1., 0.]); h2 = 1.5 * (p[0] * v[1] - p[1] * v[0]) ** 2; L = [p.copy()]
        for _ in range(pasos):
            r = np.hypot(*p)
            if r < 1.0 or r > x0 * 1.6: break
            a = -h2 * p / r ** 5; p = p + v * dl + .5 * a * dl * dl; r = np.hypot(*p); v = v + .5 * (a - h2 * p / r ** 5) * dl; L.append(p.copy())
        out.append(np.array(L)[::6])
    return out
