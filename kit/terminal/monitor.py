#!/usr/bin/env python3
"""MODO TERMINAL · consola, lluvia de código, monitores de tubo, videocasetera y cinta, sobre el lienzo de cine.py (1080×1920, 24 fps, caché).
consola · dialogo · palabra_codigo · tele · muro · casete · alertas · podio · borrado · hoyo_ · expediente
Tiempos en segundos relativos a la escena. Verde fósforo = la máquina; naranja = lo que importa; blanco = lo que dice la voz."""
import cv2, numpy as np, math, os, sys, cairocffi as cairo
import cine
from cine import *
from escena import TONOS, cl, FILAS, BANDA
from rutas import KIT; sys.path[:0] = [KIT, f"{KIT}/fx"]
import ea_analogico as ea
VM = 7
VF = (92, 255, 150); VD = (34, 128, 74); NE = (4, 9, 7)
_a = {}
def _r(nombre, dur, draw, par, quieta=False): draw.quieta = quieta; return cine.render("mon_" + nombre, dur, draw, [par, VM, cine.MARCA])
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(cl(x))
mz = lambda a, b, k: a + (b - a) * k
_vhs = lambda im, i, **k: ea.vhs(im[:, :, ::-1].copy(), i, **k)[:, :, ::-1]
_lluvia = lambda i, seed=3, celda=(18, 30), col=VF, w=W, h=H: ea.codigo(np.zeros((h, w, 3), np.uint8), i, celda, col, seed=seed)
def _solo_lluvia(w, h, i, seed=3, celda=(18, 30), col=VF):
    k = ("ll", w, h, seed, celda)
    cw, ch = celda; C, R = w // cw + 1, h // ch + 1; A = ea._atlas(cw, ch); n = len(A)
    if k not in _a: r = np.random.RandomState(seed); _a[k] = (r.randint(0, n, (R, C)), r.randint(0, 60, (R, C)))
    b, f = _a[k]; q = (i + f) // 7; G = (b + q * 31 + (q * q) % 17) % n; B, K = ea.lluvia(w, h, i, celda, seed); return A, G, B, K, C, R, cw, ch
def _arma(A, G, L, C, R, cw, ch, w, h):
    a = A[G].transpose(0, 2, 1, 3).reshape(R * ch, C * cw)[:h, :w]; l = cv2.resize((np.clip(L, 0, 1) * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST)[:h, :w]; return cv2.multiply(a, l, scale=1 / 255)
def fondo_codigo(i, fuerza=.34, seed=3, col=VF, celda=(18, 30), w=W, h=H):
    """negro verdoso con lluvia de código tenue"""
    A, G, B, K, C, R, cw, ch = _solo_lluvia(w, h, i, seed, celda); m = _arma(A, G, B * fuerza + K * fuerza * .9, C, R, cw, ch, w, h); return cv2.merge([cv2.convertScaleAbs(m, alpha=c / 255, beta=b) for c, b in zip(col, NE)])

# ── lector de video a cualquier recorte ──
class Fuente:
    def __init__(s, src, inn=1., w=640, h=480, tono=None, gan=1., zoom=1.0, dx=0., dy=0.):
        s.c = cv2.VideoCapture(src); s.f0 = s.c.get(cv2.CAP_PROP_FPS) or 24; s.c.set(cv2.CAP_PROP_POS_MSEC, inn * 1000); s.n = -1; s.im = None; s.w, s.h, s.g, s.z, s.dx, s.dy, s.li = w, h, gan, zoom, dx, dy, -1
        t = TONOS.get(tono) if isinstance(tono, str) else tono; s.lut = None if not t else np.stack([np.interp(np.linspace(0, 1, 256), [0, .5, 1], [c[j] for c in t]) for j in range(3)], -1).astype(np.uint8)
    def get(s, i):
        if i == s.li: return s.o
        s.li = i
        while s.n < int(i * s.f0 / FPS):
            ok, f = s.c.read()
            if not ok: break
            s.n += 1; s.im = f
        f = s.im; h, w = f.shape[:2]; k = max(s.w / w, s.h / h) * s.z; M = np.float32([[k, 0, s.w / 2 - w * k / 2 + s.dx * s.w], [0, k, s.h / 2 - h * k / 2 + s.dy * s.h]])
        if k < .7: q = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); M = np.float32([[1, 0, s.w / 2 - q.shape[1] / 2 + s.dx * s.w], [0, 1, s.h / 2 - q.shape[0] / 2 + s.dy * s.h]]); f = q
        f = cv2.cvtColor(cv2.warpAffine(f, M, (s.w, s.h), borderMode=cv2.BORDER_REPLICATE), cv2.COLOR_BGR2RGB)
        if s.lut is not None: f = s.lut[cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)]
        s.o = cv2.convertScaleAbs(f, alpha=s.g) if s.g != 1 else f; return s.o
def _estat(w, h, i, seed=5): return ea._estatica(w, h, i, seed)
def _texto(w, h, L, i, col=VF, fondo=NE, sel=None):
    """renglones centrados que llenan el ancho: L = [(texto, fuente, color, alto relativo)]"""
    k = ("tx", w, h, str(L), col, fondo)
    if k not in _a:
        im = np.zeros((h, w, 3), np.uint8); im[:] = fondo; M = []
        for t, f, c, al in L: s = min(cabe(t, f, w * .86), al * h * 1.3); a, an, bl, pad = mask(t, f, s); ys = np.where(a.max(1) > 40)[0]; M.append((a, an, pad, ys[0], ys[-1], c))
        sep = h * .055; y = h / 2 - (sum(m[4] - m[3] for m in M) + sep * (len(M) - 1)) / 2
        for a, an, pad, y0, y1, c in M:
            X = int(w / 2 - an / 2 - pad); q = a[y0:y1 + 1]; Y = int(y); y += y1 - y0 + sep; x0, x1 = max(0, X), min(w, X + q.shape[1]); Y1 = min(h, Y + q.shape[0]); q = q[max(0, -Y):Y1 - Y, x0 - X:x1 - X].astype(np.float32)[..., None] / 255; Y = max(0, Y); im[Y:Y1, x0:x1] = (im[Y:Y1, x0:x1] * (1 - q) + np.array(c, np.float32) * q).astype(np.uint8)
        _a[k] = im
    return _a[k]
def _saldo(w, h, i, t, d, esc=1.):
    """gráfica de saldo dentro de un monitor: d = dict(nom, fin, seed, quiebra=t|None, col)"""
    r = np.random.default_rng(d.get("seed", 1)); n = 60; x = np.linspace(0, 1, n); fin = d["fin"]; qb = d.get("quiebra"); y = .22 + (min(1, fin / 60000) * .62) * x ** 1.5 + np.cumsum(r.normal(0, .018, n)) * (1 - x) * .8
    if qb is not None: y = .25 * (1 - x ** 2.2) + np.abs(np.cumsum(r.normal(0, .012, n))) * (1 - x)
    p = cl((t - d.get("t0", 0)) / d.get("d", 1.6)); m = max(2, int(n * p)); im = np.zeros((h, w, 3), np.uint8); im[:] = NE; c = NA if qb is not None and p >= 1 else d.get("col", VF); X = (w * .08 + x * w * .84); Y = h * .86 - np.clip(y, .02, .9) * h * .62
    for g in range(1, 4): cv2.line(im, (int(w * .08), int(h * (.24 + .155 * g))), (int(w * .92), int(h * (.24 + .155 * g))), (14, 44, 28), 1)
    P_ = np.stack([X[:m], Y[:m]], 1); cv2.fillPoly(im, [np.vstack([P_, [X[m - 1], h * .86], [X[0], h * .86]]).astype(np.int32)], tuple(int(v * .16) for v in c)); cv2.polylines(im, [(P_ * 8).astype(np.int32)], False, c, max(2, w // 150), cv2.LINE_AA, 3)
    v = 5550 + (fin - 5550) * p ** 1.6; tx = f"{d.get('pre', '$')}{v:,.0f}" if p < 1 or qb is None else "QUIEBRA"; s = h * .17; a, an, bl, pad = mask(tx, "mono", s); f = (a.astype(np.float32) / 255)[..., None]; x0 = int(w * .07 - pad); y0 = int(h * .06 - pad * .2); x1, y1 = min(w, x0 + a.shape[1]), min(h, y0 + a.shape[0]); ox, oy = max(0, -x0), max(0, -y0); x0, y0 = max(0, x0), max(0, y0); f = f[oy:oy + y1 - y0, ox:ox + x1 - x0]
    im[y0:y1, x0:x1] = (im[y0:y1, x0:x1] * (1 - f) + np.array(c, np.float32) * f).astype(np.uint8); return im
class Cont:
    """contenido de una pantalla: ("clip", src, inn, tono, ganancia) · ("codigo",) · ("cifra", src, inn, color) = clip hecho de símbolos · ("texto", [(t, fuente, color, alto)]) · ("nieve",) · ("saldo", dict) · ("hoyo", dict) · ("negro",)"""
    def __init__(s, c, w, h): s.c = c; s.w, s.h = w, h; s.f = Fuente(c[1], c[2], w, h, c[3] if len(c) > 3 and c[0] == "clip" else None, c[4] if len(c) > 4 else 1.) if c[0] in ("clip", "cifra") else None
    def get(s, i, t):
        k = s.c[0]; w, h = s.w, s.h
        if k == "clip": return s.f.get(max(0, i))
        if k == "cifra": q = max(8, w // 62); return ea.codigo(s.f.get(max(0, i)), i, (q, int(q * 1.6)), s.c[3] if len(s.c) > 3 else VF, llueve=.45, cabeza=(230, 255, 240))
        if k == "codigo": q = max(8, w // 40); return fondo_codigo(i + 40, 1., s.c[1] if len(s.c) > 1 else 3, s.c[2] if len(s.c) > 2 else VF, (q, int(q * 1.6)), w, h)
        if k == "texto": return _texto(w, h, s.c[1], i, fondo=s.c[2] if len(s.c) > 2 else NE)
        if k == "nieve": return _estat(w, h, i)
        if k == "saldo": return _saldo(w, h, i, t, s.c[1])
        if k == "hoyo": import hoyo; d = dict(s.c[1]); z = d.pop("z1", None); d["zoom"] = d.get("zoom", 1.) if z is None else mz(d.get("zoom", 1.), z, cl(t / 3)); return hoyo.cuadro(t + 2, W=w, H=h, fov=.5, **d)
        return np.zeros((h, w, 3), np.uint8)
def _enc(im, p):
    """encendido del tubo: línea de luz que se abre (p 0..1)"""
    if p >= 1: return im
    h, w = im.shape[:2]
    if p <= 0: return np.zeros_like(im)
    q = cl(p / .35); a = max(.006, cl((p - .3) / .7) ** 2.2); hh = max(3, int(h * a)); ww = max(4, int(w * q)); o = np.zeros_like(im); f = cv2.convertScaleAbs(cv2.resize(im, (ww, hh), interpolation=cv2.INTER_AREA), alpha=1 + (1 - a), beta=int(170 * (1 - a) ** 3)); y, x = (h - hh) // 2, (w - ww) // 2; o[y:y + hh, x:x + ww] = f
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (max(4, w // 8), max(4, h // 8)), interpolation=cv2.INTER_AREA), (0, 0), 5), (w, h)); return cv2.add(o, g)

# ── muebles: monitor, videocasetera y casete en cairo (una sola vez) ──
def _lienzo(w, h): a = np.zeros((h, w, 4), np.uint8); s = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, w, h); return a, s, cairo.Context(s)
def _rr(c, x, y, w, h, r):
    c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def _deg(c, x0, y0, x1, y1, *P):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgba(o, *(v / 255 for v in q[:3]), q[3] if len(q) > 3 else 1) for o, q in P]; c.set_source(g)
def _rgba(a): m = a[..., 3]; q = np.maximum(m, 1)[..., None].astype(np.float32); return (np.clip(a[..., :3].astype(np.float32) * 255 / q, 0, 255).astype(np.uint8)[:, :, ::-1], m)
def _logo(c, x, y, s):
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(s); c.set_source_rgba(.78, .78, .76, .85); c.move_to(x, y); c.show_text(cine.MARCA); w = c.text_extents(cine.MARCA)[4]; c.rectangle(x + w + s * .22, y - s * .72, s * .42, s * .82); c.set_source_rgba(1, .48, .10, 1); c.fill()
TW, TH, SX, SY, SW, SH = 1240, 1010, 92, 82, 1056, 792
def _mueble():
    if "tv" not in _a:
        a, s, c = _lienzo(TW, TH); _rr(c, 8, 8, TW - 16, TH - 16, 58); _deg(c, 0, 0, 0, TH, (0, (54, 56, 61)), (.05, (33, 34, 38)), (.6, (21, 22, 25)), (1, (9, 9, 11))); c.fill()
        _rr(c, 8, 8, TW - 16, TH - 16, 58); _deg(c, 0, 0, 0, TH, (0, (150, 152, 158, .55)), (.12, (70, 72, 78, .2)), (1, (0, 0, 0, 0))); c.set_line_width(3); c.stroke()
        _rr(c, SX - 44, SY - 40, SW + 88, SH + 80, 74); _deg(c, 0, SY - 40, 0, SY + SH + 40, (0, (5, 5, 6)), (.5, (15, 16, 18)), (1, (46, 47, 52))); c.fill(); _rr(c, SX - 20, SY - 18, SW + 40, SH + 36, 62); c.set_source_rgb(.012, .012, .014); c.fill()
        for k in range(16): c.rectangle(TW * .5 - 190 + k * 24, 22, 13, 5); c.set_source_rgba(0, 0, 0, .8); c.fill()
        y = SY + SH + 74; _logo(c, SX - 6, y + 10, 27)
        for k, x in enumerate((TW - 330, TW - 262)): c.arc(x, y, 21, 0, 7); _deg(c, x - 20, y - 20, x + 20, y + 20, (0, (84, 86, 92)), (1, (14, 14, 16))); c.fill(); c.move_to(x, y); c.line_to(x + 15 * math.cos(-1.1 + k), y + 15 * math.sin(-1.1 + k)); c.set_source_rgba(.9, .9, .88, .9); c.set_line_width(3); c.stroke()
        for k in range(3): _rr(c, TW - 214 + k * 34, y - 11, 24, 22, 4); _deg(c, 0, y - 11, 0, y + 11, (0, (64, 65, 70)), (1, (20, 20, 23))); c.fill()
        s.flush(); _a["tv"] = _rgba(a); a, s, c = _lienzo(TW, TH); x = TW - 92; g = cairo.RadialGradient(x, y, 0, x, y, 40); [g.add_color_stop_rgba(o, 1, .48, .10, v) for o, v in ((0, 1), (.16, 1), (.2, .35), (1, 0))]; c.set_source(g); c.arc(x, y, 40, 0, 7); c.fill(); s.flush(); _a["led"] = _rgba(a)
        a, s, c = _lienzo(SW, SH); c.move_to(0, 0); c.line_to(SW * .62, 0); c.line_to(SW * .30, SH); c.line_to(0, SH); c.close_path(); _deg(c, 0, 0, SW * .5, SH * .6, (0, (255, 255, 255, .10)), (.55, (255, 255, 255, .015)), (1, (255, 255, 255, 0))); c.fill(); s.flush(); _a["refl"] = a[..., 3].copy()
    return _a["tv"]
VW, VH = 1240, 176
def _vcr():
    if "vcr" not in _a:
        a, s, c = _lienzo(VW, VH); _rr(c, 6, 4, VW - 12, VH - 14, 12); _deg(c, 0, 0, 0, VH, (0, (58, 60, 65)), (.08, (30, 31, 35)), (1, (11, 11, 13))); c.fill(); _rr(c, 60, 34, 560, 74, 8); c.set_source_rgb(.01, .01, .012); c.fill(); _rr(c, 66, 40, 548, 62, 6); _deg(c, 0, 40, 0, 102, (0, (10, 10, 12)), (1, (34, 35, 39))); c.fill()
        _rr(c, 680, 34, 300, 74, 6); c.set_source_rgb(.006, .012, .012); c.fill()
        for k in range(5): _rr(c, 1010 + k * 36, 56, 28, 30, 4); _deg(c, 0, 56, 0, 86, (0, (70, 72, 78)), (1, (22, 22, 25))); c.fill()
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(19); c.set_source_rgba(.6, .6, .6, .8); c.move_to(66, 138); c.show_text("VHS   HI-FI   STEREO"); s.flush(); _a["vcr"] = _rgba(a)
    return _a["vcr"]
KW, KH = 1000, 560
def _cinta(etq, sub):
    k = ("ci", etq, sub)
    if k not in _a:
        a, s, c = _lienzo(KW, KH); _rr(c, 6, 6, KW - 12, KH - 12, 16); _deg(c, 0, 0, 0, KH, (0, (52, 53, 58)), (.1, (27, 28, 31)), (1, (10, 10, 12))); c.fill(); _rr(c, 6, 6, KW - 12, KH - 12, 16); c.set_source_rgba(.7, .7, .74, .35); c.set_line_width(2.5); c.stroke()
        for k_ in range(26): c.rectangle(60 + k_ * 34.4, 24, 20, 12); c.set_source_rgba(0, 0, 0, .55); c.fill()
        _rr(c, 70, 62, KW - 140, 214, 8); _deg(c, 0, 62, 0, 276, (0, (250, 247, 238)), (1, (226, 221, 208))); c.fill(); c.rectangle(70, 62, KW - 140, 30); c.set_source_rgb(1, .48, .10); c.fill(); [(c.move_to(96, y), c.line_to(KW - 96, y), c.set_source_rgba(.2, .3, .5, .28), c.set_line_width(2), c.stroke()) for y in (190, 244)]
        _rr(c, 150, 308, KW - 300, 190, 16); c.set_source_rgb(.02, .02, .024); c.fill(); _rr(c, 150, 308, KW - 300, 190, 16); c.set_source_rgba(.6, .6, .65, .3); c.set_line_width(2.5); c.stroke(); s.flush(); im, m = _rgba(a); im = im.copy()
        for tx, y, sz, col in ((etq, 180, 78, (24, 24, 30)), (sub, 240, 40, (90, 60, 30))):
            z_ = min(sz, cabe(tx, "mano", KW - 220)); q, an, bl, pad = mask(tx, "mano", z_); X, Y = int(100 - pad), int(y - bl); X0, Y0 = max(0, X), max(0, Y); q = q[Y0 - Y:, X0 - X:][:KH - Y0, :KW - X0]; f = q.astype(np.float32)[..., None] / 255; r = im[Y0:Y0 + q.shape[0], X0:X0 + q.shape[1]]; r[:] = (r * (1 - f) + np.array(col, np.float32) * f).astype(np.uint8)
        _a[k] = (im, m)
    return _a[k]
def _carrete(z, x, y, r, a, lleno):
    """carrete visible en la ventana del casete"""
    c = lambda q: tuple(int(v) for v in q); cv2.circle(z.b, (int(x), int(y)), int(r * lleno), c((26, 20, 18)), -1, cv2.LINE_AA); cv2.circle(z.b, (int(x), int(y)), int(r * lleno), c((60, 48, 42)), 2, cv2.LINE_AA); cv2.circle(z.b, (int(x), int(y)), int(r * .42), c((222, 220, 212)), -1, cv2.LINE_AA)
    for k in range(6): q = a + k * math.pi / 3; cv2.line(z.b, (int(x + r * .20 * math.cos(q)), int(y + r * .20 * math.sin(q))), (int(x + r * .40 * math.cos(q)), int(y + r * .40 * math.sin(q))), c((30, 30, 34)), max(2, int(r * .09)), cv2.LINE_AA)
    cv2.circle(z.b, (int(x), int(y)), int(r * .2), c((16, 16, 18)), -1, cv2.LINE_AA)
def _pega(z, q, x, y, w, h, al=1.):
    """imagen con su máscara, escalada; recorta antes de escalar cuando se sale mucho del cuadro"""
    im, m = q; H0, W0 = m.shape; fx, fy = w / W0, h / H0; a0 = max(0, int(-x / fx) - 1); b0 = max(0, int(-y / fy) - 1); a1 = min(W0, int((W - x) / fx) + 2); b1 = min(H0, int((H - y) / fy) + 2)
    if a1 <= a0 or b1 <= b0: return
    ww, hh = max(1, int(round((a1 - a0) * fx))), max(1, int(round((b1 - b0) * fy))); it = cv2.INTER_AREA if fx < 1 else cv2.INTER_LINEAR; z.pon(cv2.resize(m[b0:b1, a0:a1], (ww, hh), interpolation=it), x + a0 * fx, y + b0 * fy, cv2.resize(im[b0:b1, a0:a1], (ww, hh), interpolation=it), al)
def _luz(z, im, x, y, w, h, f=1.):
    """la pantalla ilumina el cuarto: mancha de su color alrededor y reflejo en la mesa"""
    if "ma" not in _a: yy, xx = np.mgrid[-1:1:60j, -1:1:60j]; _a["ma"] = np.clip(1 - np.hypot(xx, yy), 0, 1).astype(np.float32) ** 2.2
    q = cv2.resize(im, (6, 5), interpolation=cv2.INTER_AREA); c = q.reshape(-1, 3).mean(0) * f; k = 2.15; ww, hh = int(w * k), int(h * k); X, Y = int(x + w / 2 - ww / 2), int(y + h / 2 - hh / 2); x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + ww), min(H, Y + hh)
    if x1 <= x0 or y1 <= y0: return
    m = cv2.resize(_a["ma"], (max(2, ww // 8), max(2, hh // 8))); m = m[(y0 - Y) // 8:(y1 - Y) // 8 + 1, (x0 - X) // 8:(x1 - X) // 8 + 1]
    if not m.size: return
    g = np.clip(m[..., None] * c * .55, 0, 255).astype(np.uint8); z.b[y0:y1, x0:x1] = cv2.add(z.b[y0:y1, x0:x1], cv2.resize(g, (x1 - x0, y1 - y0)))
def _tv(z, im, x, y, w, i, enc=1., luz=1., tubo=True):
    """monitor completo con la imagen im; x, y, w = mueble. Devuelve la caja de la pantalla"""
    tv = _mueble(); k = w / TW; h = TH * k; sx, sy, sw, sh = x + SX * k, y + SY * k, SW * k, SH * k
    if luz: _luz(z, im, sx, sy, sw, sh, luz * min(1, enc * 1.2))
    _pega(z, tv, x, y, w, h)
    if enc > 0: _pega(z, _a["led"], x, y, w, h, .7 + .3 * ((i // 12) % 2))
    f = _enc(im, enc); f = ea.tubo(f, i, .9, .045, max(3, int(round(4 * k * 1.1)))) if tubo else f; hh, ww = f.shape[:2]; rf = cv2.resize(_a["refl"], (ww, hh)); f = cv2.add(f, cv2.merge([rf] * 3)); X, Y = int(round(sx)), int(round(sy)); x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + ww), min(H, Y + hh)
    if x1 > x0 and y1 > y0:
        q = f[y0 - Y:y1 - Y, x0 - X:x1 - X]; z.b[y0:y1, x0:x1] = cv2.max(z.b[y0:y1, x0:x1], q); z.e[y0:y1, x0:x1] = cv2.convertScaleAbs(q, alpha=.34)
    return sx, sy, sw, sh
def _mesa(z, y0):
    """la mesa: refleja lo que hay arriba, borroso y apagándose"""
    n = H - y0
    if n < 40 or y0 < n * .2: return
    n = min(n, y0, 620); a = z.b[y0 - n:y0][::-1]; q = cv2.GaussianBlur(cv2.resize(a, (W // 6, max(2, n // 6)), interpolation=cv2.INTER_AREA), (0, 0), 3.2, sigmaY=5); a = cv2.resize(q, (W, n)); g = (np.linspace(.62, 0, n) ** 1.4 * 255).astype(np.uint8); g = cv2.merge([np.repeat(g[:, None], W, 1)] * 3); z.b[y0:y0 + n] = cv2.add(cv2.convertScaleAbs(z.b[y0:y0 + n], alpha=.55), cv2.multiply(a, g, scale=1 / 255)); z.b[y0:y0 + 2] = cv2.add(z.b[y0:y0 + 2], np.full_like(z.b[y0:y0 + 2], 26))
def _sello(z, im, i, osd, reloj=0, fecha="01 ENE 2027"):
    """letras de videocasetera encima de una imagen w×h"""
    h, w = im.shape[:2]; m = ea.osd(w, h, i, osd, fecha, reloj); return cv2.add(im, cv2.merge([m] * 3))

# ── tele: un monitor que se enciende y presenta clips ──
def tele(dur, canales, filas=(), enc=0., entra=None, sale=None, y=.455, ancho_=.95, osd=None, vcr=None, giro=0., apaga=None, reloj=0, rueda=0.):
    """canales: [(contenido, t)] cada cambio pasa por estática. enc=t en que prende (None = ya prendido). entra=t: la cámara se mete en la pantalla; sale=(t0,d): empieza adentro y se aleja.
    osd: PLAY | REC | REW | PAUSA. vcr: texto del tablero de la videocasetera (o None para no ponerla)"""
    C_ = {}
    def draw(i, t):
        z = C(i); z.b[:] = cv2.convertScaleAbs(z.b, alpha=.8); w0 = W * ancho_; e = 0.
        if entra is not None: e = sm((t - entra) / .7) ** 1.15
        if sale: e = max(e, 1 - sm((t - sale[0]) / sale[1]))
        lento = 1 + .045 * t / max(.1, dur); kmax = H * 1.012 / (SH * w0 / TW); k = mz(lento, kmax, e); w = w0 * k; q = w / TW; cx = W / 2 + 6 * math.sin(t * 1.1); cy = mz(H * y, H / 2, e); x = cx - (SX + SW / 2) * q; yy = cy - (SY + SH / 2) * q; sw, sh = int(round(SW * q)), int(round(SH * q))
        j = max([n for n, c in enumerate(canales) if t >= c[1] - 1e-4] or [0]); cc, tj = canales[j]; f0 = int(round(tj * FPS))
        rw, rh = (1056, 792) if cc[0] == "hoyo" else (960, 720)
        if j not in C_: C_[j] = Cont(cc, rw, rh)
        im = C_[j].get(i - f0, t - tj); d = i - f0
        if j > 0 and d < 4: im = cv2.addWeighted(np.roll(im, int(rh * .3 * (3 - d)), 0), .35 + .15 * d, _estat(rw, rh, i), .75 - .15 * d, 0)
        elif d % 47 == 31 or (j and d in (5, 6)): im = np.roll(im, int(rh * .02), 0)
        if osd: im = _vhs(im, i, fuerza=.8); im = _sello(z, im, i, osd, reloj)
        en = 1. if enc is None else cl((t - enc) / .34)
        if apaga is not None and t >= apaga: en = 1 - cl((t - apaga) / .25)
        im = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA if sw < rw else cv2.INTER_LINEAR)
        z._piso = (x, yy, w, q)
        if vcr is not None:
            vy = yy + TH * q - 6 * q; _pega(z, _vcr(), x, vy, w, VH * q); tx = vcr if isinstance(vcr, str) else "--:--"
            if (i // 12) % 3 or osd == "PLAY": z.txt(tx, x + 830 * q, vy + 90 * q, "pix", 62 * q, CI if osd == "PLAY" else NA, 1, "m", 1.)
        _tv(z, im, x, yy, w, i, en); _mesa(z, int(yy + TH * q - 8 * q + (VH * q - 14 * q if vcr is not None else 0))); FILAS(z, t, filas, True); return z.sale(.9, 1)
    return _r("tele", dur, draw, [canales, filas, enc, entra, sale, y, ancho_, osd, vcr, apaga, reloj], True)

# ── muro de monitores ──
def muro(dur, celdas, filas=(), cols=3, cam=None, eventos=(), y0=.0, paso=.05, t0=0., alto=None, tono_apagado=True):
    """celdas: contenidos en orden de lectura. cam: [(t, x, y, zoom)] en columnas/renglones. eventos: [(t, [índices] | "todos", contenido | "apaga")]. Se prenden de una en una cada `paso`"""
    n = len(celdas); rows = -(-n // cols); cw = W / cols; ch = cw * TH / TW; C_ = {}; cam = cam or [(0, cols / 2, rows / 2, 1.)]; orden = np.random.default_rng(7).permutation(n)
    def draw(i, t):
        z = C(i, False); z.b[:] = (5, 6, 7); a = cam[0]
        for b in cam[1:]:
            if t >= b[0]: a = b
            elif t >= a[0]: k = sm((t - a[0]) / max(1e-3, b[0] - a[0])); a = (t,) + tuple(mz(p, q, k) for p, q in zip(a[1:3], b[1:3])) + (a[3] * (b[3] / a[3]) ** k,); break
        zo = a[3] * (1 + .02 * t); w = cw * zo; h = ch * zo; ox = W / 2 - a[1] * w; oy = H * (.5 + y0) - a[2] * h
        for j, c0 in enumerate(celdas):
            x, y = ox + (j % cols) * w, oy + (j // cols) * h
            if x > W or y > H or x + w < 0 or y + h < 0: continue
            c, tc, ap = c0, 0., None
            for te, idx, cn in eventos:
                if t >= te and (idx == "todos" or j in idx):
                    if cn == "apaga": ap = te
                    else: c, tc, ap = cn, te, None
            on = cl((t - t0 - paso * int(orden[j])) / .3) if t0 is not None else 1.
            if ap is not None: on = 1 - cl((t - ap) / .25)
            k = (j, str(c)[:60]); q = w / TW; sw, sh = max(8, int(round(SW * q))), max(8, int(round(SH * q)))
            if k not in C_: rw = int(min(960, max(240, cw / TW * SW * max(b[3] for b in cam) * 1.02))); C_[k] = Cont(c, rw // 4 * 4, int(rw * .75) // 4 * 4)
            co = C_[k]; f0 = int(round(tc * FPS)); im = co.get(i - f0, t - tc) if on > 0 else np.zeros((co.h, co.w, 3), np.uint8)
            if tc and i - f0 < 3: im = _estat(co.w, co.h, i + j)
            _tv(z, cv2.resize(im, (sw, sh), interpolation=cv2.INTER_AREA if sw < co.w else cv2.INTER_LINEAR), x, y, w, i + j, on, .5)
        v = _vin(); z.b[:] = cv2.multiply(z.b, v, scale=1 / 255); FILAS(z, t, filas, True); return z.sale(.9, 1)
    return _r("muro", dur, draw, [celdas, filas, cols, cam, eventos, y0, paso, t0], True)
def _vin():
    if "vi" not in _a: yy, xx = np.mgrid[0:H, 0:W]; _a["vi"] = cv2.merge([(255 * np.clip(1.08 - .62 * np.hypot((xx / W - .5) / .75, (yy / H - .5) / .72) ** 2, .2, 1)).astype(np.uint8)] * 3)
    return _a["vi"]

# ── consola a pantalla completa ──
def consola(dur, L, filas=(), y0=.235, y1=.775, sz=58, titulo="agente@servidor: ~", lluvia=.5, curva=.028, seed=3, cps=34, falla=None):
    """L: [(tipo, contenido, t[, extra])] · "$" comando tecleado · ">" salida · "!" alerta naranja · "#" gris · "=" barra de avance (extra = (duración, tope %)) · "B" palabra gigante (extra = (color, fuente, alto)) · "W" palabras con la voz [(palabra, t[, color])] (extra = tamaño)"""
    P = []
    for q in L:
        k, c, t0 = q[:3]; x = q[3] if len(q) > 3 else None
        if k == "B": col, f, al = (x or (VF, "anton", .11)); s = min(cabe(c, f, W * .86), al * H * 1.25); a = mask(c, f, s)[0]; ys = np.where(a.max(1) > 40)[0]; P.append((k, c, t0, (col, f, s, ys[0]), ys[-1] - ys[0] + sz * .7))
        elif k == "W":
            s = x or 92; R_ = [[]]; an = 0
            for w in c:
                q_ = ancho(w[0], "sb", s) + s * .28
                if an + q_ > W * .86 and R_[-1]: R_.append([]); an = 0
                R_[-1].append((w, an)); an += q_
            P.append((k, R_, t0, s, len(R_) * s * 1.16 + sz * .5))
        else: P.append((k, c, t0, x, sz * 1.5))
    def draw(i, t):
        z = C(i, False); z.b[:] = fondo_codigo(i, lluvia, seed) if lluvia else NE; x0 = 84; Y0, Y1 = y0 * H, y1 * H
        for a in (z.b,): a[int(Y0 - 60):int(Y1 + 30), 40:W - 40] = cv2.convertScaleAbs(a[int(Y0 - 60):int(Y1 + 30), 40:W - 40], alpha=.35)
        z.txt(titulo, x0, Y0 - 78, "mono", 30, VD, 1, "l", .4); z.linea([(x0, Y0 - 52), (W - x0, Y0 - 52)], VD, 2, .3, False); z.txt(f"{int(t * 24) % 100:02d}", W - x0, Y0 - 78, "mono", 30, VD, 1, "r", .4)
        vis = [p for p in P if t >= p[2] - 1e-4]; al = 0
        for p in vis: al += p[4] * min(1, .35 + (t - p[2]) * 8)
        off = max(0, al - (Y1 - Y0)); y = Y0 - off; ult = None
        for k, c, t0, x, h in vis:
            if y + h < Y0 - 40: y += h; continue
            n = fr(t, t0); b = y + sz
            if k == "$":
                m = int((t - t0) * cps) + 1; s = min(sz, cabe(c, "mono", W - 2 * x0 - sz * 1.15 - 40)); z.txt("$", x0, b, "mono", sz, NA, 1, "l", .8); z.txt(c[:m], x0 + sz * 1.15, b, "mono", s, HU, 1, "l", .6); ult = (x0 + sz * 1.15 + ancho(c[:m], "mono", s) + 8, b)      # la orden larga se encoge, igual que las salidas
            elif k in ">#": z.txt(c, x0, b, "mono", min(sz, cabe(c, "mono", W - 2 * x0)), HU if n < 2 and k == ">" else VF if k == ">" else VD, 1, "l", .9 if k == ">" else .3); ult = (x0 + ancho(c, "mono", min(sz, cabe(c, "mono", W - 2 * x0))) + 10, b)
            elif k == "!":
                s = min(sz, cabe(c, "mono", W - 2 * x0 - 40)); an = ancho(c, "mono", s) + 36; on = n > 9 or (n // 2) % 2 == 0; z.caja(x0, b - sz * 1.02, an, sz * 1.36, NA, 1 if on else .25, .5); z.txt(c, x0 + 18, b, "mono", s, (10, 8, 6) if on else NA, 1, "l", 0); ult = (x0 + an + 10, b)
            elif k == "=":
                d, tope = x or (1., 100); p = min(1, (t - t0) / d) * tope / 100; N = 22; m = int(N * p); z.txt(c, x0, b, "mono", sz, VF, 1, "l", .6); X = x0 + ancho(c, "mono", sz) + 24; wq = (W - x0 - 130 - X) / N; [z.caja(X + j * wq, b - sz * .74, wq * .74, sz * .82, VF if j < m else (16, 46, 30), 1, .7 if j < m else 0) for j in range(N)]; z.txt(f"{int(p * 100)}%", W - x0, b, "mono", sz * .92, HU, 1, "r", .6)
            elif k == "B":
                col, f, s, y_ = x; e = min(1, .25 + .25 * n) if n < 3 else 1; z.txt(c if n > 5 else decod(c, min(len(c), n), i).upper()[:len(c)], W / 2, y - y_ + mask(c, f, s)[2], f, s, col, e, "m", .42)
            elif k == "W":
                for r, ln in enumerate(c):
                    for w, dx in ln: z.pal(w[1], t, w[0], x0 - 6 + dx, y + (r + .92) * x * 1.16, "sb", x, w[2] if len(w) > 2 else HU, "l", .7); ult = (x0 + dx + ancho(w[0], "sb", x) + 14, y + (r + .92) * x * 1.16) if t >= w[1] else ult
            y += h
        if ult and (i // 6) % 2 == 0: z.caja(ult[0], ult[1] - sz * .8, sz * .52, sz * .98, VF, 1, 1)
        FILAS(z, t, filas); im = z.sale(.62, 0)
        if falla is not None and 0 <= fr(t, falla) < 6: im = cine._falla(im, i, 1)
        return ea.tubo(im, i, .75, curva)
    return _r("consola", dur, draw, [L, filas, y0, y1, sz, titulo, lluvia, seed, cps, falla], True)
def dialogo(dur, turnos, filas=(), sz=122, y0=.255, titulo="sesión 0417 · recreación", seed=11):
    """conversación entre personas y agentes en consola: turnos = [(quién, [(palabra, t[, color])], color de quien habla)]"""
    P = []; M = W - 2 * 92
    for q, ws, col in turnos:
        R_ = [[]]; an = 0
        for w in ws:
            q_ = ancho(w[0], "sb", sz) + sz * .27
            if an + q_ - sz * .27 > M and R_[-1]: R_.append([]); an = 0
            R_[-1].append((w, an)); an += q_
        P.append((q, R_, ws[0][1], col, 74 + len(R_) * sz * 1.12 + 70))
    def draw(i, t):
        z = C(i, False); z.b[:] = fondo_codigo(i, .42, seed); z.b[int(y0 * H - 60):int(.80 * H), 50:W - 50] = cv2.convertScaleAbs(z.b[int(y0 * H - 60):int(.80 * H), 50:W - 50], alpha=.4); x0 = 92; Y0 = y0 * H; z.txt(titulo, x0, Y0 - 92, "mono", 30, VD, 1, "l", .4); z.linea([(x0, Y0 - 66), (W - x0, Y0 - 66)], VD, 2, .3, False)
        if (i // 10) % 2: z.caja(W - x0 - 20, Y0 - 114, 20, 24, NA, 1, 1)
        vis = [p for p in P if t >= p[2] - .12]; tot = sum(p[4] * sm((t - p[2] + .12) * 7) for p in vis); y = Y0 - max(0, tot - (.84 - y0) * H)
        for q, R_, t0, col, h in vis:
            u = p_ = sm((t - t0 + .12) * 7); act = p_ >= 1 and P.index((q, R_, t0, col, h)) == len(vis) - 1; a = 1 if act or p_ < 1 else .42; a = 0 if y < Y0 - 20 else a; z.caja(x0 - 34, y, 8, (h - 60) * u, col, a, .8); z.txt(q.upper(), x0, y + 34, "mono", 36, col, a, "l", .8)
            for r, ln in enumerate(R_):
                for w, dx in ln:
                    b = y + 74 + (r + .84) * sz * 1.12
                    if act: z.pal(w[1], t, w[0], x0 + dx, b, "sb", sz, w[2] if len(w) > 2 else HU, "l", .55)
                    elif t >= w[1]: z.txt(w[0], x0 + dx, b, "sb", sz, w[2] if len(w) > 2 else HU, a, "l", .3)
                    if act and t >= w[1] and (i // 6) % 2 == 0 and not any(t >= v[0][1] and v[0][1] > w[1] for l2 in R_ for v in l2): z.caja(x0 + dx + ancho(w[0], "sb", sz) + 14, b - sz * .74, sz * .42, sz * .84, col, 1, 1)
            y += h * u
        FILAS(z, t, filas); return ea.tubo(z.sale(.6, 0), i, .7, .028)
    return _r("dialogo", dur, draw, [turnos, filas, sz, y0, titulo], True)

# ── palabra que se forma con la lluvia de código ──
def palabra_codigo(dur, lineas, t0, filas=(), col=NA, y=.47, sy=1.35, t_lleno=None, seed=5, ancho_=.94):
    """lineas: ["GOODHART"] o varios renglones; la lluvia cae, choca con las letras y las prende; en t_lleno se vuelven sólidas"""
    m = np.zeros((H, W), np.uint8); q = []
    for tx in lineas: s = cabe(tx, "anton", W * ancho_); s = min(s, 620); a, an, bl, pad = mask(tx, "anton", s); a = cv2.resize(a, (a.shape[1], int(a.shape[0] * sy))); ys = np.where(a.max(1) > 40)[0]; q.append((a[ys[0]:ys[-1] + 1], an, pad))
    yy = y * H - (sum(a.shape[0] for a, *_ in q) + 40 * (len(q) - 1)) / 2
    for a, an, pad in q: X = int(W / 2 - an / 2 - pad); x0, x1 = max(0, X), min(W, X + a.shape[1]); Y = int(yy); m[Y:Y + a.shape[0], x0:x1] = np.maximum(m[Y:Y + a.shape[0], x0:x1], a[:H - Y, x0 - X:x1 - X]); yy += a.shape[0] + 40
    tl = t0 + .75 if t_lleno is None else t_lleno; Yt = np.where(m.max(1) > 0)[0]; Y0_, Y1_ = Yt[0], Yt[-1]
    def draw(i, t):
        ce = (15, 25); A, G, B, K, Cc, R, cw, ch = _solo_lluvia(W, H, i, seed, ce); mc = cv2.resize(m, (Cc, R), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; p = cl((t - t0) / .6); r = np.random.RandomState(4).rand(Cc)[None] * .45; fy = np.linspace(0, 1, R)[:, None]; on = np.clip((p * 1.5 - (fy - Y0_ / H) / max(.05, (Y1_ - Y0_) / H) * .9 - r) * 5, 0, 1) if p > 0 else np.zeros((R, Cc)); dentro = mc * on
        fuera = _arma(A, G, (B * .55 + K * .5) * (1 - .75 * dentro) * (1 - .55 * p), Cc, R, cw, ch, W, H); den = _arma(A, G, dentro * (.62 + .38 * ((G * 7 + i // 3) % 5 > 0)), Cc, R, cw, ch, W, H); z = C(i, False); z.b[:] = cv2.merge([cv2.convertScaleAbs(fuera, alpha=c / 255, beta=b) for c, b in zip(VF, NE)]); den = cv2.min(den, cv2.convertScaleAbs(m, alpha=1.)); z.b[:] = cv2.add(z.b, cv2.merge([cv2.convertScaleAbs(den, alpha=c / 255) for c in col])); z.e[:] = cv2.merge([cv2.convertScaleAbs(den, alpha=c / 255 * .55) for c in col])
        l = cl((t - tl) / .28)
        if l > 0: h_ = int(mz(Y1_ + 4, Y0_, l)); mm = m.copy(); mm[:h_] = 0; z.pon(mm, 0, 0, col, .96, .38); [z.caja(0, y_, W, 3, (0, 0, 0), .22) for y_ in range(Y0_, Y1_, 14)] if l >= 1 else z.caja(60, h_ - 3, W - 120, 6, (255, 235, 210), 1, 1)
        FILAS(z, t, filas, True); im = z.sale(.75)
        if 0 <= fr(t, tl) < 3: im = cine._falla(im, i, .8)
        return ea.tubo(im, i, .5, .02)
    return _r("palabra", dur, draw, [lineas, t0, filas, col, y, sy, tl, seed, ancho_], True)

# ── casete que entra en la videocasetera ──
def casete(dur, etq, sub, t_entra, filas=(), t_play=None):
    """casete con etiqueta a mano que se acerca, gira y entra en la ranura; en t_play la pantalla da PLAY"""
    im, m = _cinta(etq, sub); tp = t_play or t_entra + .55
    def draw(i, t):
        z = C(i); q = sm((t - t_entra) / .5); vy = H * .635; k = W * 1.16 / VW; e = sm(t / .45); xv = W / 2 - VW * k / 2; _luz(z, np.full((8, 8, 3), (40, 30, 22), np.uint8), xv, vy - 200, VW * k, 420, 2.); s = mz(.82, 1.05, e) * mz(1, .50, q); w, h = KW * s, KH * s * mz(1, .42, q); x = W / 2 - w / 2 + mz(-40, 0, e) - mz(0, 232, q); y = mz(H * .27, H * .255, e) + mz(0, H * .40, q); rot = mz(-7, -2.5, e) * (1 - q)
        z.b[int(vy + VH * k):] = cv2.convertScaleAbs(z.b[int(vy + VH * k):], alpha=.6); M = np.float32([[w / KW, 0, x], [0, h / KH, y]]); a = math.radians(rot); cx, cy = x + w / 2, y + h / 2; G = np.array([[math.cos(a), -math.sin(a), cx - cx * math.cos(a) + cy * math.sin(a)], [math.sin(a), math.cos(a), cy - cx * math.sin(a) - cy * math.cos(a)]]); M = (np.vstack([G, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
        _pega(z, _vcr(), xv, vy, VW * k, VH * k); src = im.copy(); mk = m.copy()
        for x_, s_ in ((300, 1.), (KW - 300, .62)):
            zz = type("Q", (), {"b": src}); _carrete(zz, x_, 403, 82, t * 3.4, s_)
        if q > .55: c = int(KH * cl((q - .55) / .45)); mk[KH - c:] = 0
        im2 = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA); m2 = cv2.warpAffine(mk, M, (W, H), flags=cv2.INTER_LINEAR); sb = cv2.resize(cv2.GaussianBlur(cv2.resize(m2, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H)); z.b[:] = cv2.subtract(z.b, cv2.merge([cv2.convertScaleAbs(np.roll(sb, 26, 0), alpha=.35)] * 3)); z.pon(m2, 0, 0, im2, 1 if q < 1 else 0)
        on = t >= tp; z.txt("PLAY" if on else "12:00" if (i // 12) % 2 else "", xv + 830 * k, vy + 90 * k, "pix", 62 * k, CI if on else NA, 1, "m", 1.); FILAS(z, t, filas); return _vhs(z.sale(1.), i, fuerza=.35, banda=False)
    return _r("casete", dur, draw, [etq, sub, t_entra, filas, tp], True)

# ── ventanas de alerta que se apilan ──
def alertas(dur, items, filas=(), y=.46, final=None, clip=None):
    """items: [(título, texto, t)]; final=(título, texto, botón, t) grande y naranja; clip=(src, inn, tono, gan) de fondo"""
    F_ = {}; r = np.random.default_rng(3); P = [(W * (.5 + .16 * math.sin(k * 1.7)), H * (y - .20 + .055 * k + .01 * math.cos(k * 2.3))) for k in range(len(items))]
    def vent(z, cx, cy, w, h, tit, tx, col, a, n, sz=52, boton=None):
        x, yy = cx - w / 2, cy - h / 2; k = (.6, .86, 1.03)[n] if n < 3 else 1; w, h = w * k, h * k; x, yy = cx - w / 2, cy - h / 2; z.caja(x + 14, yy + 16, w, h, (0, 0, 0), .55); z.caja(x, yy, w, h, (10, 16, 13), 1); z.rr(x, yy, w, h, 4, col, 3, .7); z.caja(x, yy, w, 56, col, 1, .5); z.txt(tit, x + 20, yy + 40, "mono", 32, (8, 10, 8), 1, "l", 0); [z.caja(x + w - 40 - 36 * j, yy + 16, 22, 22, (8, 10, 8), .8) for j in range(3)]; s = min(sz, cabe(tx, "sb", w - 60)); z.txt(tx, cx, yy + 56 + (h - 56) * (.40 if boton else .5) + s * .36, "sb", s, HU, 1, "m", .4)
        if boton: b = ancho(boton, "mono", 40) + 80; z.rr(cx - b / 2, yy + h - 128, b, 84, 6, col, 4, .8); z.txt(boton, cx, yy + h - 72, "mono", 40, col, 1, "m", .8)
    def draw(i, t):
        z = C(i, False)
        if clip:
            if not F_: F_["c"] = Fuente(clip[0], clip[1], W, H, clip[2], clip[3] if len(clip) > 3 else .5)
            z.b[:] = F_["c"].get(i)
        else: z.b[:] = fondo_codigo(i, .5, 9)
        for (tit, tx, t0), (cx, cy) in zip(items, P):
            n = fr(t, t0)
            if n >= 0: vent(z, cx, cy, 860, 260, tit, tx, VF, 1, n, 78)
        if final and t >= final[3]: n = fr(t, final[3]); z.b[:] = cv2.convertScaleAbs(z.b, alpha=.45); z.e[:] = cv2.convertScaleAbs(z.e, alpha=.3); vent(z, W / 2 + (r.integers(-8, 9) if n < 8 else 0), H * y, 940, 520, final[0], final[1], NA, 1, n, 120, final[2])
        FILAS(z, t, filas, True); return ea.tubo(z.sale(.6), i, .7, .028)
    return _r("alertas", dur, draw, [items, filas, y, final, clip], True)

# ── tabla de posiciones ──
def podio(dur, items, filas=(), base=0, y0=.265, y1=.785, sello=(), fmt="{:,.0f}", titulo="", t_cuenta=(.2, 1.2), marca=None, barras=True):
    """items: [(nombre, valor, t[, color])] del 1 al n; sello=[(índice, t, "FALSA")]; marca=(índice, t) se pinta de naranja. Cifras que suben desde base"""
    n = len(items); h = (y1 - y0) * H / n; mx = max(q[1] for q in items); mn = base if base else 0
    def draw(i, t):
        z = C(i, False); z.b[:] = fondo_codigo(i, .34, 21); x0 = 80
        if titulo: z.txt(titulo, x0, y0 * H - 34, "mono", 32, VD, 1, "l", .4)
        for j, q in enumerate(items):
            nom, val, t0 = q[:3]; m = fr(t, t0)
            if m < 0: continue
            e = expo((t - t0) / .4); y = y0 * H + j * h; col = q[3] if len(q) > 3 and q[3] else HU; on = marca and marca[0] == j and t >= marca[1]; se = next((s for s in sello if s[0] == j and t >= s[1]), None)
            if on: col = NA
            dx = (1 - e) * 240; hh = h * .84; z.caja(x0 - 20 + dx, y, W - 2 * x0 + 40, hh, (NA if on else (18, 26, 22)) if not on else (60, 28, 8), .9); z.caja(x0 - 20 + dx, y, 8, hh, NA if on else VF, 1, .7)
            p = cl((t - t0 - t_cuenta[0]) / t_cuenta[1]); v = base + (val - base) * (1 - (1 - p) ** 3); s = min(hh * .46, 78); z.txt(f"{j + 1}", x0 + 26 + dx, y + hh * .56, "anton", min(hh * .6, 92), NA if j == 0 or on else GR, 1, "m", .6); z.txt(nom, x0 + 88 + dx, y + hh * .54, "sb", min(s, cabe(nom, "sb", W * .47)), col, 1 if not se else .5, "l", .5); z.txt(fmt.format(v), W - x0 + dx, y + hh * .54, "mono", s * .86, col if on else VF, 1 if not se else .5, "r", .8)
            if barras: k = (v - mn * .92) / (mx - mn * .92); z.caja(x0 + 88 + dx, y + hh * .74, (W - 2 * x0 - 88) * max(0, k), 10, NA if on else VF, .9, .8)
            if se: n_ = fr(t, se[1]); k = (1.7, 1.2)[n_] if n_ < 2 else 1; z.linea([(x0 + 70, y + hh * .40), (x0 + 70 + (W - 2 * x0 - 90) * min(1, .4 + .3 * n_), y + hh * .40)], NA, 6, .8); z.txt(se[2], W * .60, y + hh * .5 + 40 * k, "anton", 150 * k, NA, 1, "m", .4, rot=-6)
        FILAS(z, t, filas); return ea.tubo(z.sale(.6), i, .65, .026)
    return _r("podio", dur, draw, [items, filas, base, y0, y1, sello, fmt, titulo, t_cuenta, marca, barras], True)

# ── base de datos que se borra contra reloj ──
def borrado(dur, t0, d, seg=9., filas=(), t_resp=None, cab=("id", "cliente", "total"), n=12, y0=.36, y1=.775):
    """tabla de clientes inventados; de t0 a t0+d los renglones se borran mientras el reloj corre hasta `seg`. t_resp: también se vacía la pestaña de respaldos"""
    r = np.random.default_rng(12); L = [(f"{40217 + k * 13}", "".join(r.choice(list("abcdefghijklmnopqrstuvwxyz"), int(r.integers(6, 11)))) + "@" + "ejemplo.com", f"${r.integers(200, 9800):,}") for k in range(n)]; h = (y1 - y0) * H / (n + 1); AZ = "░▒▓█#/\\_"
    def draw(i, t):
        z = C(i, False); z.b[:] = fondo_codigo(i, .22, 31); p = cl((t - t0) / d); v = seg * p; x0 = 80; X = (x0, x0 + 170, W - x0); k = 1 + .10 * max(0, 1 - fr(t, t0 + d) / 6) if t >= t0 + d else 1; z.txt(f"{v:04.1f}", W / 2, H * .315, "anton", 330 * k, NA if t >= t0 else HU, 1, "m", .3); z.txt("s", W / 2 + ancho("00.0", "anton", 330) / 2 + 26, H * .315, "sb", 90, GR, 1, "l", .4)
        for tx, x, an in zip(cab, X, "llr"): z.txt(tx, x, y0 * H + h * .72, "mono", h * .52, VD, 1, an, .4)
        z.linea([(x0, y0 * H + h), (W - x0, y0 * H + h)], VD, 2, .3, False); c = p * (n + 1.2)
        for j, ln in enumerate(L):
            y = y0 * H + (j + 1) * h + h * .74; u = c - j
            if u >= 1.6: z.txt("·  ·  ·", x0, y, "mono", h * .5, (26, 60, 42), 1, "l", 0); continue
            for tx, x, an in zip(ln, X, "llr"):
                if u > 0: q = np.random.default_rng(i * 31 + j); tx = "".join("#/\\_%&01"[q.integers(8)] for _ in tx)
                z.txt(tx, x, y, "mono", h * .56, NA if u > 0 else VF, 1 - max(0, u) * .5, an, .7)
        if 0 < p < 1: z.caja(x0 - 20, y0 * H + (c + 1) * h - h * .2, W - 2 * x0 + 40, 5, NA, 1, 1)
        FILAS(z, t, filas); im = z.sale(.62)
        if t >= t0 + d and fr(t, t0 + d) < 5: im = cine._falla(im, i, 1)
        return ea.tubo(im, i, .65, .026)
    return _r("borrado", dur, draw, [t0, d, seg, filas, n, y0, y1], True)

# ── agujero negro calculado ──
def hoyo_(dur, filas=(), incl=8., zoom=(1.5, 1.9), cy=(.5, .5), giro=(0, 0), sel=None, nota=None, fov=.95, expo=1., t_ini=0., osd=False):
    """zoom, cy, giro: de → a. sel=t: atenúa todo menos el arco de arriba. nota=(texto, t): llamada que apunta al arco"""
    import hoyo
    def draw(i, t):
        k = sm(t / dur); s = 0. if sel is None else sm((t - sel) / .5); f = hoyo.cuadro(t + t_ini, incl, mz(*zoom, k), .5, mz(*cy, k), mz(*giro, k), s, expo, fov=fov); z = C(i, False); z.b[:] = f
        if nota and t >= nota[1]:
            p = ease((t - nota[1]) / .4); x, y = W * .5, H * nota[2] if len(nota) > 2 else H * .36; y2 = H * (nota[3] if len(nota) > 3 else .25); z.linea([(x, y), (x, mz(y, y2, p))], NA, 3); cv2.circle(z.b, (int(x), int(y)), 9, NA, -1, cv2.LINE_AA); z.txt(nota[0], x, y2 - 22, "mono", min(44, cabe(nota[0], "mono", W * .86)), NA, p, "m", .8)
        FILAS(z, t, filas, True); im = z.sale(1., 0); return im
    return _r("hoyo", dur, draw, [filas, incl, zoom, cy, giro, sel, nota, fov, expo, t_ini], True)

# ── expediente: renglones de bitácora que alguien tapa uno por uno ──
def expediente(dur, L, t_tapa, filas=(), d=1.0, sello=None, y0=.27, sz=54, titulo="registro interno · copia"):
    """L: renglones de texto; desde t_tapa unas barras naranjas los cubren en d segundos. sello=(texto, t)"""
    n = len(L); h = sz * 1.72; ss_ = min(sz, min(cabe(x, "mono", W - 180) for x in L))
    def draw(i, t):
        z = C(i, False); z.b[:] = fondo_codigo(i, .30, 41); x0 = 90; Y0 = y0 * H; z.caja(x0 - 34, Y0 - 96, W - 2 * x0 + 68, n * h + 130, (6, 12, 9), .86); z.rr(x0 - 34, Y0 - 96, W - 2 * x0 + 68, n * h + 130, 6, VD, 2, .3); z.txt(titulo, x0, Y0 - 44, "mono", 32, VD, 1, "l", .3); r_ = np.random.default_rng(i // 3)
        for j, tx in enumerate(L):
            y = Y0 + j * h + ss_; m = int((t + .25) * 60 - j * 5)
            if m > 0: z.txt(tx[:m], x0, y, "mono", ss_, VF, 1, "l", .6)
            k = cl((t - t_tapa - d * j / n) / .14)
            if k > 0: an = ancho(tx, "mono", ss_) + 24; z.caja(x0 - 12, y - ss_ * .92, an * k, ss_ * 1.22, NA, 1, .3); [z.caja(x0 - 12 + an * k * r_.random(), y - ss_ * .92, 14, ss_ * 1.22, (255, 220, 180), .8) for _ in range(2)] if k < 1 else None
        if sello and t >= sello[1]: q = fr(t, sello[1]); e = (1.6, 1.2)[q] if q < 2 else 1; z.txt(sello[0], W / 2, Y0 + n * h * .56, "anton", min(250, cabe(sello[0], "anton", W * .84)) * e, HU, 1, "m", .5, rot=-7)
        FILAS(z, t, filas); return ea.tubo(z.sale(.6), i, .7, .028)
    return _r("expediente", dur, draw, [L, t_tapa, filas, d, sello, y0, sz, titulo], True)
