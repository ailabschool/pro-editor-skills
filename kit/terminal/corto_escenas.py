#!/usr/bin/env python3
"""Escenas de letra de los cortos neón, sobre el lienzo de cine.py. Componen en vertical (1080×1920) y en horizontal (1920×1080): V dice cuál.
recorte · bloque · contador · neon · casillas · combinaciones · ciclo · estira · pregunta · sigue · firma
Tiempos en segundos desde que empieza la escena. filas = [([(palabra, t[, {"col", "f", "sz"}])], alto 0..1, tamaño)]. Cada función devuelve un MP4 guardado en caché."""
import cv2, numpy as np, math, os, hashlib
import cine
from cine import *
from cine import _sac, _falla
from escena import cl, FILAS, TONOS
from monitor import Fuente, sm, mz
from rutas import KIT
V = H > W
if "got" not in FT and os.path.exists(f"{KIT}/fonts/hm/UnifrakturCook-Bold.ttf"): FT["got"] = f"{KIT}/fonts/hm/UnifrakturCook-Bold.ttf"
_id = hashlib.md5(open(__file__, "rb").read()).hexdigest()[:8]                # si cambia una escena, se vuelve a dibujar sola
def _r(nombre, dur, draw, par, quieta=False): draw.quieta = quieta; return cine.render("corto_" + nombre, dur, draw, [par, _id, W, NA, HU, cine.MARCA])
def caja_letra(t, f, s): a, w, bl, pad = mask(t, f, s); ys = np.where(a.max(1) > 40)[0]; return ys[0], ys[-1], bl
def fondo(z, st, clip, i, p):
    """clip de fondo: (ruta, segundo, tono, ganancia). Se oscurece en las orillas para que la letra mande"""
    if not clip: return
    if "f" not in st: st["f"] = Fuente(clip[0], clip[1], W, H, clip[2] if len(clip) > 2 else None, clip[3] if len(clip) > 3 else .5, 1.12); yy, xx = np.mgrid[0:H, 0:W]; st["v"] = np.clip(1.12 - np.hypot((xx / W - .5) * 1.25, (yy / H - .5) * 1.45) ** 2 * 1.3, .15, 1)[..., None].astype(np.float32)
    f = st["f"].get(i); k = 1 + .06 * p; f = cv2.warpAffine(f, np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]), (W, H)); z.b[:] = (f * st["v"]).astype(np.uint8)

# ── persona recortada con contorno; la palabra gigante va DETRÁS ──
_seg = None
def _persona(rgb):
    global _seg
    try: import mediapipe as mp
    except ImportError: raise SystemExit("Para recortar a la persona hace falta mediapipe (pip install mediapipe), o deja junto al clip su silueta en blanco y negro: <clip>_matte.mp4")
    if _seg is None:
        import preparar; from mediapipe.tasks import python as mpp; from mediapipe.tasks.python import vision
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=preparar._modelo("selfie_segmenter.tflite", preparar.SEG_URL)), output_confidence_masks=True))
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))); return np.squeeze(r.confidence_masks[-1].numpy_view()).astype(np.float32)
class _Lee:
    def __init__(s, src, inn): s.c = cv2.VideoCapture(src); s.f0 = s.c.get(cv2.CAP_PROP_FPS) or 24; s.c.set(cv2.CAP_PROP_POS_MSEC, inn * 1000); s.n = -1; s.im = None
    def get(s, i):
        while s.n < int(i * s.f0 / FPS):
            ok, f = s.c.read()
            if not ok: break
            s.n += 1; s.im = f
        return s.im
def recorte(dur, segs, palabras, filas=(), contorno=None, borra=None):
    """segs: [(t0, clip, segundo, escala, dx, dy)] · palabras: [(TEXTO, t0, línea base 0..1, fuente, alto 0..1, color)] · borra=t: la persona desaparece y queda el hueco"""
    contorno = contorno or NA; L = {}
    def cuadro(sg, t):
        t0, src, inn, es, dx, dy = sg; ma = os.path.splitext(src)[0] + "_matte.mp4"
        if sg not in L: L[sg] = [_Lee(src, inn), _Lee(ma, inn) if os.path.exists(ma) else None, None]
        a, b, g = L[sg]; n = int(round((t - t0) * FPS)); f = cv2.cvtColor(a.get(n), cv2.COLOR_BGR2RGB); h, w = f.shape[:2]; m = b.get(n)[..., 1].astype(np.float32) / 255 if b else _persona(f); m = cv2.resize(m, (w, h))
        if g is None: q = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)[m > .5]; g = L[sg][2] = min(1.9, max(1., 165 / max(1., float(np.percentile(q, 93))))) if len(q) > 2000 else 1.       # toma oscura: se aclara a la persona
        if g > 1.06: f = (255 * (1 - np.power(1 - f.astype(np.float32) / 255, g))).astype(np.uint8)
        k = H * es * (1 + .035 * (t - t0)) / h; M = np.float32([[k, 0, W / 2 - w * k / 2 + dx * W], [0, k, H - h * k + dy * H]]); f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 2.2), -.35, 0)
        return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    def draw(i, t):
        sg = tuple([q for q in segs if q[0] <= t + 1e-6][-1]); n = fr(t, sg[0]); z = C(i); f, m = cuadro(sg, t); g = np.clip((cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32) - 40) * .62, 0, 170).astype(np.uint8); e = expo((n + 2) / 7)
        cx, hw, ya, yb = (.5, .45, .37, .80) if V else (.5 + sg[4], .22, .10, .90); x0, x1, y0, y1 = int(W * (cx - hw * e)), int(W * min(.985, cx + hw * e)), int(H * (ya + .1 * (1 - e))), int(H * (yb - .1 * (1 - e))); z.b[y0:y1, x0:x1] = g[y0:y1, x0:x1, None]
        def letras():
            for tx, t0, y, ft, sy, col in palabras:
                k = fr(t, t0)
                if k >= 0 and not any(q[1] > t0 and t >= q[1] and q[2] == y for q in palabras): s = cabe(tx, ft, W * (.86 if V else .92)); q0, q1, _ = caja_letra(tx.replace('Ñ', 'N'), ft, s); z.txt(tx, W / 2, y * H, ft, s, col, em=.42, sy=sy * H / (q1 - q0) * (1 + .06 * max(0, 3 - k)), pix=(34, 18)[k] if k < 2 else 0)
        letras(); mb = (cv2.GaussianBlur((m > .5).astype(np.uint8) * 255, (0, 0), 5) > 127).astype(np.uint8) * 255; j = np.random.default_rng(i // 3); q = cv2.resize(cv2.dilate(mb, np.ones((23 + j.integers(0, 9),) * 2, np.uint8)), (W // 9, H // 9), interpolation=cv2.INTER_NEAREST); z.pon(cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST), 0, 0, contorno, 1, .5)
        a = cv2.GaussianBlur(mb, (0, 0), 1.6).astype(np.float32)[..., None] / 255; ff = np.clip((f.astype(np.float32) - 128) * 1.14 + 124, 0, 255); kb = -1 if borra is None else fr(t, borra)
        if kb >= 0: ff = np.where((np.arange(H)[:, None, None] // 26 + kb) % 3 < 3 - kb, ff, 0) if kb < 3 else ff * 0
        z.b[:] = (z.b * (1 - a) + ff * a).astype(np.uint8); z.e[:] = (z.e * (1 - a * .92)).astype(np.uint8)
        if kb >= 3: letras()
        if kb >= 0:
            for c in cv2.findContours(mb, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                c = c[:, 0]; [z.linea(c[(q + 2 * i) % max(1, len(c) - 26):][:24:4], HU, 3, .5, False) for q in range(0, len(c) - 24, 44)]
        [cv2.rectangle(z.b, (hx - 9, hy - 9), (hx + 9, hy + 9), HU, -1) for hx, hy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]; FILAS(z, t, filas); im = z.sale(.8)
        return 255 - im if n == 0 and i > 2 else _falla(im, i, .8) if n == 1 and i > 2 else im
    return _r("recorte", dur, draw, [segs, palabras, filas, contorno, borra])

# ── renglones de tipografías mezcladas, palabra por palabra ──
EST = {"s": ("sb", "luz", 1, "pal"), "S": ("serif", "luz", 1, "lat"), "T": ("serif", "acento", 1, "lat"), "A": ("anton", "luz", 1.5, "pix"), "N": ("anton", "acento", 1.5, "pix"), "V": ("anton", "verde", 1.5, "pix"), "X": ("anton", "rojo", 1.5, "pix"), "R": ("anton", "rosa", 1.5, "pix"), "I": ("anton", "cian", 1.5, "pix"),
       "C": ("cond", "luz", 1, "sube"), "D": ("cond", "acento", 1, "sube"), "W": ("wide", "luz", 1, "sube"), "P": ("pix", "acento", 1, "tec"), "L": ("pix", "luz", 1, "tec"), "Q": ("pix", "verde", 1, "tec"), "M": ("mono", "verde", 1, "tec"), "G": ("got", "luz", 1, "pal"), "F": ("fred", "rosa", 1, "pal")}
COL = {"luz": HU, "acento": NA, "verde": VE, "rojo": RO, "rosa": RS, "cian": CI, "gris": GR, "ambar": AM, "morado": MO}
def bloque(dur, R, y=.46, alto=None, clip=None, sep=56, golpe=None, tope=400, ancho_=None):
    """R: renglones [[(palabra, t, letra de EST), …], …]; un renglón puede mezclar letras. Cada uno se ajusta al ancho; todo el bloque cabe en `alto` pixeles. clip = (ruta, segundo, tono, ganancia)"""
    aw = W * (ancho_ or (.86 if V else .74)); alto = alto or H * (.66 if V else .78); M = []; q = 0
    for R_ in R:                                                          # cada palabra con su letra, y todas las del renglón a la misma altura
        L = [(w, t0, *EST[k]) for w, t0, k in R_]; e = [1e4 / max(1, (lambda c: c[1] - c[0])(caja_letra("H", l[2], 100)) * l[4]) for l in L]; an = sum(ancho(l[0], l[2], s) for l, s in zip(L, e)) + 46 * (len(L) - 1); m = min(aw / an, tope / max(e)); M.append((L, [s * m for s in e], 100 * m, 46 * m)); q += 100 * m
    k_ = min(1, (alto - sep * (len(M) - 1)) / q); M = [(L, [s * k_ for s in e], h * k_, g * k_) for L, e, h, g in M]; tot = sum(m[2] + sep for m in M) - sep; st = {}
    def draw(i, t):
        z = C(i); fondo(z, st, clip, i, t / dur); yy = y * H - tot / 2
        for L, S_, h, gap in M:
            an = [ancho(l[0], l[2], s) for l, s in zip(L, S_)]; x = W / 2 - (sum(an) + gap * (len(an) - 1)) / 2; base = yy + h
            for (w, t0, f, col, sy, ef), s, w_ in zip(L, S_, an):
                n = fr(t, t0); col = COL[col]
                if n >= 0:
                    al, bu, px, e, dx, tx = 1, 0, 0, 1, 0, w
                    if ef == "pal" and n < 3: al, bu = (.35, .7, .92)[n], (14, 6, 2)[n]
                    if ef == "pix" and n < 3: px = (40, 22, 11)[n]
                    if ef == "sube": e = .15 + .85 * expo((n + 1) / 6)
                    if ef == "lat" and n < 5: dx = -190 * (1 - expo((n + 1) / 5)); bu = (12, 6, 3, 0, 0)[n]; al = min(1, .4 + .2 * n)
                    if ef == "tec": tx = w[:max(1, n + 1)]
                    z.txt(tx, x + dx, base, f, s, col, al, "l", .5, sy=sy * e, blur=bu, pix=px)
                    if ef == "tec" and n < len(w) + 5 and (i // 3) % 2 == 0: z.caja(x + ancho(tx, f, s) + 10, base - s * .6, 14, s * .66, NA, 1, 1)
                x += w_ + gap
            yy += h + sep
        im = z.sale(1.1); k = 9 if golpe is None else fr(t, golpe); im = _sac(im, i, 16) if 0 <= k < 4 else im; return 255 - im if k == 1 else im
    return _r("bloque", dur, draw, [R, y, alto, clip, sep, golpe, tope, ancho_])

# ── cifra que cuenta como odómetro, con renglón gigante debajo ──
def contador(dur, a, b, t0, t1, pie="", filas=(), pre="", suf="", col=None, y=.46, clip=None, sy=1.5, ancho_=None, t_pie=None, nota=None):
    """de a a b entre t0 y t1. pie = palabra gigante debajo, entra en t_pie. nota = (texto, t) renglón de fuente o de supuesto"""
    col = col or HU; fin = f"{pre}{b:,}{suf}"; aw = W * (ancho_ or (.86 if V else .56)); s = min(cabe(fin, "anton", aw), (.32 if V else .50) * H / (sy * .86)); ya, yb, _ = caja_letra("0", "anton", s); ch = int((yb - ya) * sy) + 26; dg = {}
    for c in "0123456789": m = mask(c, "anton", s)[0]; m = cv2.resize(m, None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC); q = max(0, int(ya * sy) - 13); dg[c] = m[q:q + ch]
    am = max(m.shape[1] for m in dg.values()); dg = {c: np.pad(m, ((0, ch - m.shape[0]), ((am - m.shape[1]) // 2, am - m.shape[1] - (am - m.shape[1]) // 2))) for c, m in dg.items()}; st = {}; tp = t1 if t_pie is None else t_pie
    s2 = min(cabe(pie, "anton", aw), .16 * H) if pie else 0; p0, p1, pb = caja_letra(pie, "anton", s2) if pie else (0, 0, 0); hp = (p1 - p0) * 1.25 + 40 if pie else 0
    def draw(i, t):
        z = C(i); fondo(z, st, clip, i, t / dur); x = W / 2 - ancho(fin, "anton", s) / 2; y0 = y * H - (ch + hp) / 2; k = fr(t, t1); j = sum(c.isdigit() for c in fin); p = cl((t - t0) / max(.01, t1 - t0)); v = a + (b - a) * (1 - (1 - p) ** 3); lay = np.zeros((H, W), np.uint8)
        for c in fin:
            w = ancho(c, "anton", s)
            if c.isdigit():
                j -= 1; pot = 10 ** j; q = v / pot; d = int(q) % 10; f = 0 if p >= 1 else (cl((q % 1 - .72) / .28) if j else q % 1); vel = 0 if p >= 1 else min(60, abs(b - a) / pot * 3 * (1 - p) ** 2 / (t1 - t0) / FPS * 60)
                if v >= pot or p >= 1 or j == 0:
                    ven = np.vstack([dg[str(d)], dg[str((d + 1) % 10)]])[int(f * ch):][:ch]; ven = cv2.blur(ven, (1, int(vel) | 1)) if vel > 6 else ven; X = int(x + w / 2 - am / 2); X0 = max(0, X); m = ven[:, X0 - X:X0 - X + W - X0]; r = lay[int(y0):int(y0) + ch, X0:X0 + m.shape[1]]; r[:] = np.maximum(r, m[:r.shape[0]])
            elif v >= 1000 or c != "," or p >= 1: m, _, _, pad = mask(c, "anton", s); m = cv2.resize(m, None, fx=1, fy=sy); Y = int(y0 + 13 - ya * sy); X0 = max(0, int(x - pad)); Y0 = max(0, Y); m = m[Y0 - Y:][:H - Y0, :W - X0]; r = lay[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]; r[:] = np.maximum(r, m)
            x += w + TR["anton"] * s
        z.pon(lay, 0, 0, col, 1, .42 if k < 0 else .5 + .4 * max(0, 1 - k / 8)); n = fr(t, tp)
        if pie and n >= 0: e = .15 + .85 * expo((n + 1) / 5); z.txt(pie, W / 2, y0 + ch + 20 + (pb - p0) * 1.25, "anton", s2, HU, 1, "m", .5, sy=1.25 * e, pix=(30, 14)[n] if n < 2 else 0)
        if nota and t >= nota[1]: z.pal(nota[1], t, nota[0], W / 2, y0 + ch + hp + 74, "mono", 44, GR)
        FILAS(z, t, filas); im = z.sale(1.1); im = _sac(im, i, 18) if 0 <= k < 4 else im; return 255 - im if k == 1 else im
    return _r("contador", dur, draw, [a, b, t0, t1, pie, filas, pre, suf, col, y, clip, sy, ancho_, tp, nota])

# ── letrero de neón: el contorno se traza, parpadea y se llena ──
def neon(dur, lineas, t0, filas=(), cols=None, borde=None, y=.46, ancho_=None, sy=1.25, clip=None, traza=.45):
    """lineas: 1 a 3 renglones. Desde t0 se dibuja la orilla (traza segundos), falla dos veces y prende"""
    cols = cols or (MO, RS); borde = borde or AM; aw = W * (ancho_ or (.74 if V else .5)); G = []
    for tx in lineas: a = mask(tx, "anton", min(cabe(tx, "anton", aw), .30 * H))[0]; a = cv2.resize(a, None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC); ys = np.where(a.max(1) > 40)[0]; G.append(cv2.copyMakeBorder(a[ys[0]:ys[-1] + 1], 24, 24, 0, 0, cv2.BORDER_CONSTANT))
    q = min(1, H * (.5 if V else .66) / sum(a.shape[0] for a in G)); G = [cv2.resize(a, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) for a in G]; yy = H * y - sum(a.shape[0] for a in G) / 2; P = []; st = {}; nt = int(traza * FPS)
    for a in G: x = (W - a.shape[1]) / 2; P.append((a, x, yy, [c[:, 0].astype(np.float32) + np.float32([x, yy]) for c in cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 30])); yy += a.shape[0]
    def draw(i, t):
        z = C(i); fondo(z, st, clip, i, t / dur); n = fr(t, t0); p = ease((n + 1) / (nt + 4)); on = n >= nt and n - nt not in (1, 2, 5)
        if n >= 0:
            for a, x, y0, cs in P:
                if on: z.pon(a, x, y0, grad(a.shape[1], a.shape[0], list(cols), True), 1 if n > nt + 5 else .75, .16)
                for c in cs: m = max(2, int(len(c) * p)); z.linea(np.vstack([c[::2], c[:1]]) if p >= 1 else c[:m:2], borde if on else cols[1], 5, 1. if on else .7)
        FILAS(z, t, filas, bool(clip)); im = z.sale(1.35 if on else .9); return cv2.add(im, np.full_like(im, 60)) if n == nt else im
    return _r("neon", dur, draw, [lineas, t0, filas, cols, borde, y, ancho_, sy, clip, traza])

# ── casillas: algo que se teclea letra por letra ──
def casillas(dur, clave, t0, d, filas=(), y=.47, cols=None, tapa=None, col=None, nota=None):
    """clave se teclea entre t0 y t0+d, una letra por casilla; tapa=t: se vuelven puntos"""
    n = len(clave); cols = cols or (n if not V else 4 if n > 5 else n); rows = -(-n // cols); aw = W * (.84 if V else .72); g = 26; c = min((aw - g * (cols - 1)) / cols, H * .6 / rows - g); x0 = W / 2 - (c * cols + g * (cols - 1)) / 2; y0 = y * H - (c * rows + g * (rows - 1)) / 2; col = col or HU; s = c * .78; ya, yb, bl = caja_letra("H", "mono", s)
    def draw(i, t):
        z = C(i); r = np.random.default_rng(i // 2); act = min(n, max(0, int((t - t0) / d * n) + 1)) if t >= t0 else 0
        for j, ch in enumerate(clave):
            e = expo((i + 5 - j * .5) / 6)
            if e <= 0: continue
            x, y_ = x0 + (j % cols) * (c + g), y0 + (j // cols) * (c + g); k = c * (.7 + .3 * e); u = (c - k) / 2; ya_ = j < act; fresca = j == act - 1 and t < t0 + d + .1; z.caja(x + u, y_ + u, k, k, (18, 20, 25), .9); z.rr(x + u, y_ + u, k, k, 20, NA if fresca else HU if ya_ else (74, 78, 88), 5 if fresca else 3, 1. if fresca else .35 if ya_ else .1, fresca)
            if ya_ and tapa is not None and t >= tapa + .03 * j: cv2.circle(z.b, (int(x + c / 2), int(y_ + c / 2)), int(c * .13), HU, -1, cv2.LINE_AA)
            elif ya_: nn = fr(t, t0 + d * j / n); q = ch if nn > 2 else "abcdefghijklmnopqrstuvwxyz0123456789"[r.integers(36)]; z.txt(q, x + c / 2, y_ + c / 2 + (bl - (ya + yb) / 2), "mono", s, NA if fresca else col, 1, "m", .7)
        if nota and t >= nota[1]: z.pal(nota[1], t, nota[0], W / 2, y0 + rows * (c + g) + 70, "mono", min(50, cabe(nota[0], "mono", aw)), GR)
        FILAS(z, t, filas); return z.sale(1.15)
    return _r("casillas", dur, draw, [clave, t0, d, filas, y, cols, tapa, col, nota])

# ── muro de combinaciones que retrocede; la cifra cae encima ──
def combinaciones(dur, cifra, pie, t_c, t_p=None, filas=(), largo=8, letras="abcdefghijklmnopqrstuvwxyz", y=.47, col=None):
    """miles de claves en verde que cambian; en t_c entra la cifra gigante y en t_p su renglón"""
    col = col or VE; sz = 64; pw = ancho("m" * largo, "pix", sz) + 54; cols = int(W * 1.7 / pw) + 2; rows = int(H * 1.7 / 74) + 2; rng = np.random.default_rng(3); A = np.array(list(letras)); K = A[rng.integers(0, len(A), (rows, cols, largo))]; hit = {(int(a), int(b)) for a, b in zip(rng.integers(rows // 5, rows * 4 // 5, 9), rng.integers(1, cols - 1, 9))}
    s1 = min(cabe(cifra, "anton", W * (.85 if V else .5)), (.30 if V else .36) * H); a1, b1, l1 = caja_letra(cifra, "anton", s1); s2 = min(cabe(pie, "anton", W * (.85 if V else .62)), .19 * H); a2, b2, l2 = caja_letra(pie, "anton", s2); e1, e2 = 1.45, 1.35; tot = (b1 - a1) * e1 + 34 + (b2 - a2) * e2; tp = t_c if t_p is None else t_p
    def draw(i, t):
        z = C(i, False); z.b[:] = (3, 8, 6); k = fr(t, t_c); n2 = fr(t, tp); s = 1.7 - .7 * ease(t / max(.2, t_c + .3)); r = np.random.default_rng(i // 2); ch = r.random((rows, cols)) > .6
        for a in range(rows):
            for b in range(cols):
                x = W / 2 + (b - (cols - 1) / 2) * pw * s; yy = H / 2 + (a - (rows - 1) / 2) * 74 * s + 24
                if -pw * s < x < W + pw * s and -60 < yy < H + 60: h = (a, b) in hit; z.txt("".join(K[a, b] if not ch[a, b] else A[r.integers(0, len(A), largo)]), x, yy, "pix", int(sz * s), NA if h else col, (.9 if h else .60) * (.30 if k >= 0 else 1), "m", .8 if h else .4)
        if k >= 0: y0 = y * H - tot / 2; z.txt(cifra, W / 2, y0 + (l1 - a1) * e1, "anton", s1, HU, 1, "m", .5, sy=e1 * (1 + .25 * max(0, 1 - k / 4)), pix=(40, 20)[k] if k < 2 else 0)
        if n2 >= 0: y0 = y * H + tot / 2 - (b2 - a2) * e2; z.txt(pie, W / 2, y0 + (l2 - a2) * e2, "anton", s2, NA, 1, "m", .5, sy=e2, pix=(34, 16)[n2] if n2 < 2 else 0)
        FILAS(z, t, filas); im = z.sale(1.1); return _sac(im, i, 16) if 0 <= k < 4 or 0 <= n2 < 3 else im
    return _r("combina", dur, draw, [cifra, pie, t_c, tp, filas, largo, letras, y, col])

# ── una palabra que cambia de tipografía sin parar y se rompe ──
def ciclo(dur, ws, palabra, t0, t_rompe=None, col=None, cada=3, y=.5):
    """ws = palabras de entrada [(palabra, t)] arriba; `palabra` entra en t0 y salta de letra cada `cada` cuadros; en t_rompe se congela en rojo con tachón"""
    fs = [f for f in ("got", "pix", "wide", "serif", "anton", "mano", "cond", "fred", "mono") if f in FT or f in ("wide", "cond")]; col = col or HU; aw = W * (.80 if V else .60)
    def draw(i, t):
        z = C(i); n = fr(t, t0); z.fila(t, ws, H * (y - (.17 if V else .27)), "sb", 104, em=.8)
        if n >= 0:
            ro = t_rompe is not None and t >= t_rompe; q = (fr(t_rompe, t0) if ro else n) // cada; f = fs[q % len(fs)]; r = np.random.default_rng(q); tx = palabra if f == "anton" or r.random() > .4 else palabra.lower(); s = min(cabe(tx, f, aw), H * (.26 if V else .46)); a, b, bl = caja_letra(tx, f, s); by = H * y + (bl - (a + b) / 2) + H * .03; ang = 0 if ro else float(r.uniform(-5, 5)); m = n % cada
            for d, c in ((-14, (255, 40, 60)), (14, (0, 200, 255))): z.txt(tx, W / 2 + d * (1.6 if ro else .8), by, f, s, c, .55, "m", .3)
            z.txt(tx, W / 2, by, f, s, RO if ro else col, 1, "m", .55, pix=22 if m == 0 and n < 2 else 0)
            if ro and False: k = fr(t, t_rompe); p = expo((k + 1) / 5); L = min(aw, ancho(tx, f, s)) + 60; z.linea([(W / 2 - L / 2, H * y + H * .045), (W / 2 - L / 2 + L * p, H * y + H * .015)], HU, 16, .9)
        im = z.sale(1.15); return _falla(im, i, .5) if n >= 0 and (n % cada == 0 or (t_rompe is not None and 0 <= fr(t, t_rompe) < 3)) else im
    return _r("ciclo", dur, draw, [ws, palabra, t0, t_rompe, col, cada, y])

# ── la palabra se estira hasta llenar el cuadro (a lo alto en vertical, a lo ancho en horizontal) ──
def estira(dur, ws, palabra, t0, t1, col=None, filas=()):
    """ws entra arriba; `palabra` nace compacta en t0 y crece hasta t1 dejando ecos de neón"""
    col = col or NA; s = cabe(palabra, "anton", W * .84) if V else H * .62; a, b, bl = caja_letra(palabra, "anton", s); h0 = b - a; w0 = ancho(palabra, "anton", s); ceb = H * (.60 if V else .62)
    def med(p): return (1, mz(.55, ceb / h0, p)) if V else (mz(.55, W * .87 / w0, p), ceb / h0)
    def draw(i, t):
        z = C(i); n = fr(t, t0); yt = H * (.80 if V else .90); z.fila(t, ws, H * (.145 if V else .19), "sb", 124, em=.8)
        if n >= 0:
            for k, al in ((9, .14), (6, .22), (3, .34), (0, 1)):
                if n - k < 0: continue
                p = expo(cl((n - k + 1) / FPS / max(.05, t1 - t0))); sx, sy = med(p)
                if k and p > .985: continue
                z.txt(palabra, W / 2, yt - (b - bl) * sy, "anton", s, col, al, "m", .5 if not k else .2, sx=sx, sy=sy, pix=(30, 14)[n] if n < 2 and not k else 0)
        FILAS(z, t, filas); im = z.sale(1.1); return _sac(im, i, 14) if 0 <= fr(t, t1) < 4 else im
    return _r("estira", dur, draw, [ws, palabra, t0, t1, col, filas])

# ── cierre genérico: pregunta con campo de comentario, «sígueme» y firma ──
def pregunta(dur, etiqueta, R, t_campo, campo="mi respuesta es…", clip=None):
    """R = renglones como en bloque(); en t_campo aparece el campo de comentario y se escribe solo"""
    aw = W * (.80 if V else .44); M = []; st = {}
    for ws, k in R: f, _, sy, _ = EST[k]; tx = " ".join(w for w, _ in ws); s = min(cabe(tx, f, aw), 290); a, b, bl = caja_letra(tx, f, s); M.append([s, a, (b - a) * sy, bl])
    tot = sum(m[2] + 34 for m in M); q = min(1, H * (.40 if V else .52) / tot); M = [[v * q for v in m] for m in M]; tot *= q; x0 = W * (.10 if V else .07); xc, yc, wc = (W * .07, H * .665, W * .86) if V else (W * .56, H * .5 - 75, W * .37)
    def draw(i, t):
        z = C(i); fondo(z, st, clip, i, t / dur); y = H * (.43 if V else .54) - tot / 2; p = expo((i + 1) / 9); z.caja(x0 - 50, y - 96, 14, (tot + 90) * p, NA, 1, 1); z.txt(etiqueta.upper()[:max(1, i)], x0, y - 52, "mono", 48, NA, 1, "l", .9, tr=.12)
        for (ws, k), (s, a, h, bl) in zip(R, M):
            f, col, sy, _ = EST[k]; x = x0
            for w, t0 in ws:
                n = fr(t, t0)
                if n >= 0: e = expo((n + 1) / 6); z.txt(w, x - 80 * (1 - e), y + (bl - a) * sy, f, s, COL[col], min(1, .4 + n * .2), "l", .5, sy=sy, blur=(9, 4, 2)[n] if n < 3 else 0)
                x += ancho(w, f, s) + s * .24
            y += h + 34 * q
        n = fr(t, t_campo)
        if n >= 0:
            e = expo((n + 1) / 8); yy = yc + 60 * (1 - e); z.caja(xc, yy, wc, 150, (20, 21, 27), .97 * e); z.rr(xc, yy, wc, 150, 40, NA, 4, .9 * e); cv2.circle(z.b, (int(xc + 82), int(yy + 75)), 40, (62, 65, 74), -1, cv2.LINE_AA); cv2.circle(z.b, (int(xc + 82), int(yy + 64)), 14, (190, 190, 190), -1, cv2.LINE_AA); cv2.ellipse(z.b, (int(xc + 82), int(yy + 99)), (25, 17), 0, 180, 360, (190, 190, 190), -1, cv2.LINE_AA)
            s = min(54, cabe(campo, "m", wc - 210)); c = campo[:max(0, (n - 4) * 2)]; z.txt(c, xc + 150, yy + 93, "m", s, HU, 1, "l", .4); (i // 5) % 2 == 0 and z.caja(xc + 156 + (ancho(c, "m", s) if c else 0), yy + 46, 5, 58, NA, 1, 1)
        return z.sale(1.15)
    return _r("pregunta", dur, draw, [etiqueta, R, t_campo, campo, clip])
def sigue(dur, tx="sígueme", cuenta="@tucuenta", boton=("seguir", "siguiendo"), t_clic=None):
    """letrero de tubo que prende, botón y clic"""
    s = cabe(tx, "fred", W * (.80 if V else .46)); a, w, bl, pad = mask(tx, "fred", s); d = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5); tubo = cv2.GaussianBlur(((d > .5) & (d < 9)).astype(np.uint8) * 255, (0, 0), 1.4); nuc = cv2.GaussianBlur(((d > 3) & (d < 6)).astype(np.uint8) * 255, (0, 0), 1); kc = int((t_clic if t_clic is not None else .5) * FPS); yt = .43 if V else .42
    def draw(i, t):
        z = C(i); on = i not in (1, 3, 4, 7); x, y = W / 2 - w / 2 - pad, H * yt - bl; z.pon(tubo, x, y, NA if on else tuple(int(v * .28) for v in NA), 1, 1. if on else 0); on and z.pon(nuc, x, y, (255, 232, 206), 1, .6)
        z.txt(cuenta, W / 2, H * yt + 130, "mono", 54, HU if on else GR, 1, "m", .5); k = i - kc; bw, bh = 520, 132; bx, by = W / 2 - bw / 2, H * yt + 220; sg = k >= 0; z.caja(bx, by, bw, bh, (24, 25, 29) if sg else NA, .95 if sg else 1, 0 if sg else .7); z.txt(boton[sg], W / 2, by + 88, "sb", 64, HU if sg else (10, 10, 12), 1, "m", .3 if sg else 0); sg and z.rr(bx, by, bw, bh, 8, HU, 4, .7)
        e = ease((k + 11) / 11); mx, my = W / 2 + 160 + W * .28 * (1 - e), by + 84 + H * .16 * (1 - e); P = np.array([(0, 0), (0, 118), (28, 92), (48, 138), (70, 128), (50, 84), (88, 82)], np.float32) * (.82 if k in (0, 1) else 1) + (mx, my); cv2.fillPoly(z.b, [P.astype(np.int32)], (12, 12, 14), cv2.LINE_AA); cv2.polylines(z.b, [P.astype(np.int32)], True, HU, 5, cv2.LINE_AA); return z.sale(1.6 if on else .7)
    return _r("sigue", dur, draw, [tx, cuenta, boton, kc])
def firma(dur, tx=None, sub=""):
    tx = tx or cine.MARCA; s = min(cabe(tx, "sb", W * (.74 if V else .5)), 190); w = ancho(tx, "sb", s)
    def draw(i, t):
        z = C(i); k = min(len(tx), 1 + i * 2); x = W / 2 - w / 2 - 14; al = 1 - max(0, (t - dur + .22) / .22); z.txt(tx[:k], x, H * .49, "sb", s, HU, al, "l", .9)
        if k < len(tx) or (i // 5) % 2 == 0: z.caja(x + ancho(tx[:k], "sb", s) + 14, H * .49 - s * .74, s * .13, s * .88, NA, al, 1.)
        if sub and i > 7: z.txt(sub, W / 2, H * .49 + 104, "mono", min(44, cabe(sub, "mono", W * .86)), GR, al * min(1, (i - 7) / 4), "m", .3)
        return z.sale(1.3)
    return _r("firma", dur, draw, [tx, sub])
