"""mu_mundos: etalonaje de cine por «mundos» (cada lugar vive en un solo tono) y saltos entre mundos por forma.

Escena `mu_toma`: encuadre por formato, medición del clip, exposición y negros llevados a la referencia del mundo, tono por
sombras/medios/luces, piel protegida, halación roja en las luces y (opcional) lluvia de polvo. El grano y la viñeta los
pone "finish". Transición `mu_empate`: la forma de la toma A se vuelve la forma de la toma B.
La misma cuenta se usa en `kit/igualar_color.py` para medir antes y después.
"""
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador

# Cada mundo: luz = L (0–255) al que van el percentil 2, 50 y 98 del clip; tono = (a, b) de Lab (128 = neutro) en sombras,
# medios y luces; croma = cuánto sobrevive de los colores propios del clip; halo = fuerza de la halación.
MUNDOS = {
    "desierto": {"luz": [6, 94, 222],   "tono": [(144, 146), (161, 175), (149, 175)], "croma": .55, "halo": .34},
    "ciudad":   {"luz": [9, 68, 238],   "tono": [(126, 127), (106, 118), (101, 115)], "croma": .30, "halo": .30},
    "montana":  {"luz": [10, 92, 222],  "tono": [(125, 128), (124, 120), (121, 113)], "croma": .66, "halo": .12},
    "camino":   {"luz": [22, 122, 230], "tono": [(125, 127), (129, 141), (129, 140)], "croma": .92, "halo": .36},
}
_CENTROS = (40, 125, 210)                      # L en el que manda cada zona
_medidas = {}


def medir(cuadros):
    """Estadística de una serie de cuadros BGR: percentiles 2/50/98 de L y media (a, b) en sombras, medios y luces."""
    L, A, B = [], [], []
    for f in cuadros:
        sm = cv2.resize(f, (240, int(round(240 * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_AREA)
        l, a, b = cv2.split(cv2.cvtColor(sm, cv2.COLOR_BGR2LAB))
        L.append(l.ravel()); A.append(a.ravel()); B.append(b.ravel())
    L, A, B = [np.concatenate(x).astype(np.float32) for x in (L, A, B)]
    zonas = []
    for c in _CENTROS:
        w = np.exp(-((L - c) / 48.0) ** 2) + 1e-4
        zonas.append((float((A * w).sum() / w.sum()), float((B * w).sum() / w.sum())))
    return {"luz": [float(v) for v in np.percentile(L, [2, 50, 98])], "tono": zonas}


def tablas(m, meta, fuerza=1.0):
    """LUT de luz y desplazamientos de a/b (por valor de L de entrada) que llevan la medida `m` a la referencia `meta`."""
    x = np.arange(256, dtype=np.float32)
    p2, p50, p98 = m["luz"]
    t2, t50, t98 = meta["luz"]
    xs = [0, p2, max(p50, p2 + 8), max(p98, max(p50, p2 + 8) + 8), 255]
    ys = [max(t2 - 8, 0), t2, t50, t98, min(t98 + 14, 255)]
    xs[-1] = max(xs[-1], xs[-2] + 1)
    lut = np.interp(x, xs, ys)
    lut = np.convolve(np.pad(lut, 12, mode="edge"), np.ones(25) / 25, mode="valid")        # sin quiebres en la curva
    lut = x + (lut - x) * fuerza
    k = meta["croma"]
    off = []
    for j in range(2):
        propio = np.interp(x, _CENTROS, [z[j] for z in m["tono"]])                          # tinte que trae el clip
        quiere = np.interp(lut, _CENTROS, [z[j] for z in meta["tono"]])
        off.append(np.round(quiere - k * propio).astype(np.int16))
    return np.clip(lut + .5, 0, 255).astype(np.uint8), off[0], off[1], k


def etalonar(bgr, m, meta, fuerza=1.0, piel=0.0, halo=None):
    lut, oa, ob, k = tablas(m, meta, fuerza)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l2 = cv2.LUT(l, lut)
    a2 = cv2.add(cv2.multiply(a, k, dtype=cv2.CV_16S), cv2.LUT(l, oa), dtype=cv2.CV_8U)
    b2 = cv2.add(cv2.multiply(b, k, dtype=cv2.CV_16S), cv2.LUT(l, ob), dtype=cv2.CV_8U)
    if piel > 0:                                                  # la piel conserva su calidez en mundos fríos
        sm = cv2.resize(lab, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        s = cv2.inRange(sm, (45, 135, 134), (215, 165, 172))
        s = cv2.GaussianBlur(cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), (0, 0), 3)
        s = cv2.convertScaleAbs(cv2.resize(s, (l.shape[1], l.shape[0])), alpha=piel)
        a2 = PE.mezcla(cv2.merge([a2, a2, a2]), cv2.merge([a, a, a]), s)[..., 0]
        b2 = PE.mezcla(cv2.merge([b2, b2, b2]), cv2.merge([b, b, b]), s)[..., 0]
    out = cv2.cvtColor(cv2.merge([l2, a2, b2]), cv2.COLOR_LAB2BGR)
    h = meta["halo"] if halo is None else halo
    if h > 0:                                                     # halación: las luces altas sangran rojo naranja
        H, W = l2.shape
        q = cv2.resize(l2, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        q = cv2.LUT(q, np.clip((np.arange(256) - 188) * (255 / 60.0), 0, 255).astype(np.uint8))
        r = min(W, H) / 1080.0
        g = cv2.addWeighted(cv2.GaussianBlur(q, (0, 0), max(1, 3 * r)), .5, cv2.GaussianBlur(q, (0, 0), max(2, 11 * r)), .5, 0)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        rojo = cv2.merge([cv2.convertScaleAbs(g, alpha=h * v) for v in (.14, .34, 1.0)])
        out = cv2.subtract(255, cv2.multiply(cv2.subtract(255, out), cv2.subtract(255, rojo), scale=1 / 255))   # pantalla
    return out


def meta_de(s):
    meta = dict(MUNDOS[s.get("mundo", "desierto")])
    meta.update(s.get("grado", {}))
    return meta


def medida_clip(R, s):
    key = (s["src"], s.get("in", 0), s["dur"], s.get("speed", 1))
    if key not in _medidas:
        src = R.source(s["src"])
        t0, d = float(s.get("in", 0)), s["dur"] / R.fps * float(s.get("speed", 1))
        _medidas[key] = medir([src.frame(t0 + d * q).copy() for q in (.1, .5, .9)])
    return _medidas[key]


def _borra(f, B, t):
    """Funde una marca con lo que tiene alrededor: B = [[segundo de la fuente, x, y, ancho, alto], ...] en fracción de la toma."""
    h, w = f.shape[:2]
    ts = [b[0] for b in B]
    x, y, a, b = [float(np.interp(t, ts, [q[j] for q in B])) for j in (1, 2, 3, 4)]
    x0, y0, x1, y1 = max(0, int((x - a) * w)), max(0, int((y - b) * h)), min(w, int((x + a) * w)), min(h, int((y + b) * h))
    if x1 - x0 < 6 or y1 - y0 < 6:
        return f
    f = f.copy()
    q = f[y0:y1, x0:x1]
    m = np.zeros(q.shape[:2], np.uint8)
    cv2.ellipse(m, ((x1 - x0) // 2, (y1 - y0) // 2), (int((x1 - x0) * .33), int((y1 - y0) * .33)), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), max(1.5, (y1 - y0) * .07))
    f[y0:y1, x0:x1] = PE.mezcla(q, cv2.GaussianBlur(q, (0, 0), (y1 - y0) * .16), m)
    return f


def _alisa(f, n):
    """Quita los cuadritos de compresión de cielos y arena sin tocar bordes ni textura (n = diferencia que se considera cuadrito, 0–255)."""
    b = cv2.blur(cv2.blur(f, (13, 13)), (13, 13))
    d = cv2.cvtColor(cv2.absdiff(f, b), cv2.COLOR_BGR2GRAY)
    d = cv2.dilate(cv2.blur(d, (5, 5)), np.ones((9, 9), np.uint8))
    m = cv2.blur(cv2.LUT(d, np.clip((n * 1.6 - np.arange(256)) / (n * .8) * 255, 0, 255).astype(np.uint8)), (15, 15))
    r = cv2.randn(np.zeros(f.shape[:2], np.int16), 0, 1.3)                    # tramado: el degradado no hace escalones al abrir la curva
    b = cv2.add(b, cv2.merge([r, r, r]), dtype=cv2.CV_8U)
    return PE.mezcla(f, b, m)


def mu_toma(R, s, i, k):
    W, H = R.W, R.H
    m = medida_clip(R, s)
    t = float(s.get("in", 0)) + i * float(s.get("speed", 1)) / R.fps
    src = R.source(s["src"]).frame(t)
    if s.get("borra"):
        src = _borra(src, s["borra"], t)
    if s.get("alisa"):
        cv2.setRNGSeed(100 + i)
        src = _alisa(src, float(s["alisa"]))
    sh, sw = src.shape[:2]
    p = i / max(s["dur"] - 1, 1)
    z0, z1 = s.get("zoom", [1.0, 1.06])
    f0 = s.get("foco", [.5, .5])
    f1 = s.get("foco_fin", f0)
    z = max(W / sw, H / sh) * (z0 + (z1 - z0) * p)
    cx = min(max((f0[0] + (f1[0] - f0[0]) * p) * sw, W / 2 / z), sw - W / 2 / z)
    cy = min(max((f0[1] + (f1[1] - f0[1]) * p) * sh, H / 2 / z), sh - H / 2 / z)
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    if s.get("espejo"):                                             # para que el movimiento vaya hacia el mismo lado
        src = cv2.flip(src, 1)
    f = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = etalonar(f, m, meta_de(s), s.get("fuerza", 1.0), s.get("piel", 0.0), s.get("halo"))
    return f


def _acerca(img, p, hacia, z):
    """Amplía z veces dejando el punto p (fracción) sobre `hacia`."""
    H, W = img.shape[:2]
    M = np.float32([[z, 0, hacia[0] * W - z * p[0] * W], [0, z, hacia[1] * H - z * p[1] * H]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def mu_empate(A, B, i, n, p, seed):
    """Match cut con movimiento: se entra en la forma de A (punto "a") y se sale de la forma de B (punto "b")."""
    q = (i + 1) / (n + 1)
    a, b, z = p.get("a", [.5, .5]), p.get("b", [.5, .5]), p.get("z", 2.4)

    def cuadro(q_):
        q_ = min(max(q_, 0.0), 1.0)
        e = q_ * q_ * q_ * (q_ * (q_ * 6 - 15) + 10)
        c = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e]
        return (_acerca(A, a, c, z ** e) if q_ < .62 else None), (_acerca(B, b, c, z ** (1 - e)) if q_ > .38 else None)

    w = min(max((q - .38) / .24, 0.0), 1.0)
    paso = .9 / (n + 1)
    capas = []
    for d in (-.5, -.3, -.1, .1, .3, .5):                            # desenfoque de movimiento con seis instantes
        fa, fb = cuadro(q + d * paso)
        fa = fa if fa is not None else fb
        fb = fb if fb is not None else fa
        capas.append(cv2.addWeighted(fa, 1 - w, fb, w, 0))
    return PE.promedio(capas)


SHOTS = {"mu_toma": mu_toma}
GFX = {}
TRANS = {"mu_empate": mu_empate}
POST = {}
