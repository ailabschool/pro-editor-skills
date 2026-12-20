"""pr_papel_rojo: animación «papel rojo y negro» (referencia Dgfh5SEx-fc).
Explicativo dibujado sobre papel arrugado gris-azulado con luz que se mueve, en solo dos tintas (rojo y negro):
trazos que se dibujan solos por longitud de arco con borde de pincel, letra a mano que aparece en stop-motion a 12 fps,
columna de texto sans apilado, etiquetas chicas, recortes negros animados por pasos, tiza sobre negro, palabra sobre cinta.

Escena: {"scene": "pr_escena", "dur": N, "look": "none", "fondo": "papel|rojo|blanco|negro", "capas": [...]}
Todo se pinta en el «albedo» (papel + tintas) y al final se multiplica por la luz, así la sombra cae también sobre la tinta.
Unidades: x = fracción del ancho, y = fracción del alto, tamaños = fracción del alto, tiempos = cuadros del plano.
No hay numpy float en cuadros completos: máscaras uint8 + OpenCV; la luz se calcula a 1/4 de resolución.
"""
import math, os
import numpy as np, cv2
PE = globals().get("PE")

ROJO, NEGRO, PAPEL = "#8f0d14", "#0e1112", "#9eafac"
_C = {}
PASO = 2.5                      # cuadros por paso de stop-motion a 30 fps (12 fps medidos)
# Lienzo de diseño: las capas se maquetan en un lienzo 4:3 (W x H que reciben) colocado dentro del cuadro real FW x FH
# con origen (ox, oy). En 4:3 lienzo = cuadro (ox = oy = 0). El papel, la luz, el grano y el borde usan el cuadro entero,
# y lo que se sale del lienzo (macros, retículas a sangre) se sigue dibujando hasta el borde del cuadro.
_O = {"ox": 0, "oy": 0, "FW": 0, "FH": 0}

def _lienzo(FW, FH, s):
    """(W, H, ox, oy) del lienzo 4:3. 16:9: alto completo, centrado. 9:16 y 1:1: ancho completo, centrado en el área
    segura. "lienzo": {"s": 1.2, "x": .5, "y": .44} lo agranda o lo mueve (centro en fracción del cuadro)."""
    r = FW / float(FH)
    L = s.get("lienzo") or {}
    if 1.25 <= r <= 1.45 and not L:
        return FW, FH, 0, 0
    a = PE.area_segura(FW, FH)
    k = L.get("s", 1.0)
    if r > 4 / 3.0:
        H = int(round(FH * k)); W = int(round(H * 4 / 3.0))
    else:
        W = int(round(FW * k)); H = int(round(W * 3 / 4.0))
    cx = L.get("x", .5) * FW
    cy = L.get("y", .5 if r > 1.2 else (a[1] + a[3]) / 2) * FH
    return W, H, int(round(cx - W / 2.0)), int(round(cy - H / 2.0))

def _bgr(h):
    return tuple(int(v) for v in PE.hex2bgr(h))

def _noise(h, w, cell, seed):
    r = np.random.RandomState(seed)
    sm = r.rand(max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)).astype(np.float32)
    return cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC)

def _noise8(h, w, cell, seed):
    return np.clip(_noise(h, w, cell, seed) * 255, 0, 255).astype(np.uint8)

def _fontpath(name):
    """'marcador' (Permanent Marker), 'mano' (Gochi Hand) o un peso de Montserrat / ruta .ttf."""
    d = getattr(PE, "FONTS", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts"))
    m = {"marcador": "PermanentMarker-Regular.ttf", "mano": "GochiHand-Regular.ttf"}
    return os.path.join(d, m[name]) if name in m else name

def _tmask(text, px, font="Bold", tracking=-0.03):
    a = PE.text_rgba(text, max(6, int(px)), weight=_fontpath(font), color="#ffffff", tracking=tracking)[..., 3]
    ys, xs = np.where(a > 8)
    if len(xs) == 0:
        return a[:2, :2].copy()
    return np.ascontiguousarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

def _ink(f, a, color, x0, y0, op=1.0):
    """Mezcla la tinta `color` con máscara uint8 `a` puesta en (x0, y0). Solo uint8."""
    H, W = f.shape[:2]
    h, w = a.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    xa, ya = max(0, x0), max(0, y0)
    if x1 <= xa or y1 <= ya:
        return
    m = a[sy:sy + y1 - ya, sx:sx + x1 - xa]
    if op != 1.0:
        m = cv2.convertScaleAbs(m, alpha=op)
    m3 = cv2.merge([m, m, m])
    roi = f[ya:y1, xa:x1]
    col = np.empty_like(roi)
    col[:] = color
    f[ya:y1, xa:x1] = cv2.add(cv2.multiply(roi, 255 - m3, scale=1 / 255.0), cv2.multiply(col, m3, scale=1 / 255.0))

def _kf(v, lf):
    """Número o lista de claves [[cuadro, valor], ...] con interpolación lineal."""
    if not isinstance(v, (list, tuple)):
        return v
    if lf <= v[0][0]:
        return v[0][1]
    for (a, va), (b, vb) in zip(v, v[1:]):
        if lf <= b:
            return va + (vb - va) * (lf - a) / max(1e-6, b - a)
    return v[-1][1]

# ----------------------------------------------------------------------------- fondos
def _papel(W, H, color, seed, fibra=1.0):
    key = ("papel", W, H, color, seed, fibra)
    if key not in _C:
        q = 4
        w, h = W // q, H // q
        mot = .5 * _noise(h, w, 28, seed) + .3 * _noise(h, w, 9, seed + 1) + .2 * _noise(h, w, 3, seed + 2)
        mot = cv2.resize(((.94 + .12 * fibra * mot) * 128).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        g = np.random.RandomState(seed + 3).randint(0, 256, (H, W), np.uint8)
        g = cv2.GaussianBlur(g, (0, 0), .8)
        m8 = cv2.addWeighted(np.clip(mot, 0, 255).astype(np.uint8), 1.0, g, .10 * fibra, -12.8 * fibra)
        base = np.empty((H, W, 3), np.uint8)
        base[:] = _bgr(color)
        _C[key] = cv2.multiply(base, cv2.merge([m8, m8, m8]), scale=1 / 128.0)
    return _C[key]

def _arrugas(W, H, seed):
    """Gradientes (gx, gy) de un papel arrugado, a 1/4 de resolución (float32 pequeño)."""
    key = ("arr", W, H, seed)
    if key not in _C:
        w, h = W // 4, H // 4
        r = np.random.RandomState(seed)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        hm = np.zeros((h, w), np.float32)
        for _ in range(9):                                   # pliegues: |distancia a una recta| = facetas
            cx, cy, a = r.rand() * w, r.rand() * h, r.rand() * math.pi
            d = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a)
            hm += (r.rand() * .8 + .3) * np.abs(d) * (1 if r.rand() > .5 else -1)
        hm += 60 * _noise(h, w, 60, seed + 9) + 3 * _noise(h, w, 5, seed + 10)
        hm = cv2.GaussianBlur(hm, (0, 0), 2.2)
        gx = cv2.Sobel(hm, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(hm, cv2.CV_32F, 0, 1, ksize=3)
        n = max(1e-6, float(np.percentile(np.abs(gx), 98)))
        _C[key] = (np.clip(gx / n, -1.5, 1.5), np.clip(gy / n, -1.5, 1.5), xx / w - .5, yy / h - .5)
    return _C[key]

def _luz(W, H, s, lf, seed):
    """Mapa de luz uint8 (128 = 1.0): sombra suave que entra por una esquina y deriva + relieve de arrugas."""
    L = {"ang": 38, "fuerza": .40, "u0": .30, "suave": .16, "deriva": .035, "periodo": 110, "arruga": .05, "nivel": 1.0}
    L.update(s.get("luz", {}))
    gx, gy, X, Y = _arrugas(W, H, seed)
    ph = 2 * math.pi * lf / L["periodo"]
    a = math.radians(L["ang"] + 4 * math.sin(ph * .7))
    u = X * (W / H) * math.cos(a) + Y * math.sin(a)
    u0 = L["u0"] + L["deriva"] * math.sin(ph)
    sh = L["nivel"] - L["fuerza"] / (1 + np.exp(-(u - u0) / L["suave"]))
    la = a + math.pi + .5 * math.sin(ph * .5)
    sh = sh + L["arruga"] * (gx * math.cos(la) + gy * math.sin(la))
    m = np.clip(sh * 128, 0, 255).astype(np.uint8)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)

def _grano(W, H, n):
    key = ("grano", W, H)
    if key not in _C:
        r = np.random.RandomState(7)
        _C[key] = [cv2.GaussianBlur((r.randn(H, W) * 9 + 128).clip(0, 255).astype(np.uint8), (0, 0), .7) for _ in range(4)]
    return _C[key][n % 4]

FONDOS = {"papel": (PAPEL, 1.0), "rojo": ("#9e1513", .55), "blanco": ("#dcdbdc", .7), "negro": ("#111111", .5)}

# ----------------------------------------------------------------------------- formas (coordenadas locales, 1 = alto s)
def _arc(cx, cy, r, a0, a1, n=28):
    return [[cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))]
            for i in range(n + 1)]

def _forma(c):
    f = c.get("forma", "poli")
    if f == "poli":                                   # puntos locales dados por el usuario
        return [list(map(list, p)) for p in c["pts"]]
    if f == "tabla":                                  # retícula cols x rows de ancho `ar` y alto 1
        co, ro, ar = c.get("cols", 3), c.get("rows", 3), c.get("ar", 1.7)
        L = [[[-ar / 2, -.5], [ar / 2, -.5]]]
        L += [[[-ar / 2 + ar * i / co, -.5], [-ar / 2 + ar * i / co, .5]] for i in range(1, co)]
        L += [[[ar / 2, -.5], [ar / 2, .5]]]
        L += [[[-ar / 2, -.5 + j / ro], [ar / 2, -.5 + j / ro]] for j in range(1, ro)]
        L += [[[ar / 2, .5], [-ar / 2, .5]], [[-ar / 2, .5], [-ar / 2, -.5]]]
        return L
    if f == "aurea":                                  # rectángulo áureo con subdivisiones y espiral
        P = 1.618
        x0, y0, w, h = -P / 2, -.5, P, 1.0
        L = [[[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h], [x0, y0]]]
        ax, ay, aw, ah = x0, y0, w, h
        arcs = []
        for k in range(5):
            m = k % 4
            if m == 0:      # cuadrado a la derecha
                sq = ah; L.append([[ax + aw - sq, ay], [ax + aw - sq, ay + ah]])
                arcs.append(_arc(ax + aw - sq, ay + ah, sq, 0, -90)); aw -= sq
            elif m == 1:    # arriba
                sq = aw; L.append([[ax, ay + sq], [ax + aw, ay + sq]])
                arcs.append(_arc(ax + aw, ay + sq, sq, -90, -180)); ay += sq; ah -= sq
            elif m == 2:    # izquierda
                sq = ah; L.append([[ax + sq, ay], [ax + sq, ay + ah]])
                arcs.append(_arc(ax + sq, ay, sq, 180, 90)); ax += sq; aw -= sq
            else:           # abajo
                sq = aw; L.append([[ax, ay + ah - sq], [ax + aw, ay + ah - sq]])
                arcs.append(_arc(ax, ay + ah - sq, sq, 90, 0)); ah -= sq
        return L + arcs
    if f == "rueda":                                  # anillo con gajos y triángulo inscrito
        n = c.get("gajos", 12)
        L = [_arc(0, 0, .5, 0, 360, 72), _arc(0, 0, .3, 0, 360, 48)]
        L += [[[.3 * math.cos(2 * math.pi * i / n + .2), .3 * math.sin(2 * math.pi * i / n + .2)],
               [.5 * math.cos(2 * math.pi * i / n + .2), .5 * math.sin(2 * math.pi * i / n + .2)]] for i in range(n)]
        V = [[.4 * math.cos(math.radians(a)), .4 * math.sin(math.radians(a))] for a in (0, 125, 235)]
        L += [V + [V[0]]] + [_arc(v[0], v[1], .035, 0, 360, 14) for v in V]
        return L
    if f == "reticula":                               # subdivisión tipo sección áurea que llena el cuadro
        return [[[-.64, -.5], [-.64, .5]], [[.02, -.5], [.02, .5]], [[-.64, .07], [.02, .07]], [[-.26, .07], [-.26, .5]],
                [[-.26, .26], [.02, .26]], [[-.64, .47], [.70, .47]], [[-.14, .07], [-.14, .26]], [[-.26, .17], [-.14, .17]]]
    if f == "red":                                    # red neuronal 3-4-2
        cols = [(-.55, 3), (0, 4), (.55, 2)]
        nod = [[(x, (j - (n - 1) / 2) * .28) for j in range(n)] for x, n in cols]
        L = [[list(a), list(b)] for A, B in zip(nod, nod[1:]) for a in A for b in B]
        return L + [_arc(x, y, .07, 0, 360, 18) for col in nod for x, y in col]
    if f == "robot":                                  # cabeza de robot con líneas de construcción (diseño propio)
        L = [[[-.42, -.36], [.42, -.36], [.42, .36], [-.42, .36], [-.42, -.36]],
             [[0, -.62], [0, .62]], [[-.6, -.02], [.6, -.02]], [[-.6, -.62], [-.6, .62]], [[.6, -.62], [.6, .62]],
             [[-.3, -.2], [-.08, -.2], [-.08, -.02], [-.3, -.02], [-.3, -.2]], [[.08, -.2], [.3, -.2], [.3, -.02], [.08, -.02], [.08, -.2]],
             [[-.2, .16], [.2, .16], [.2, .26], [-.2, .26], [-.2, .16]], [[-.07, .16], [-.07, .26]], [[.07, .16], [.07, .26]],
             [[0, -.36], [0, -.5]], _arc(0, -.54, .04, 0, 360, 14),
             [[-.42, -.1], [-.52, -.1], [-.52, .1], [-.42, .1]], [[.42, -.1], [.52, -.1], [.52, .1], [.42, .1]]]
        return L
    raise ValueError("forma desconocida: " + f)

def _trazo_prep(c, W, H, seed):
    """Mapa uint16 con el cuadro×16 en que cada píxel queda entintado (65535 = nunca) + trayectoria de la punta."""
    L = _forma(c)
    s = c.get("s", .6) * H
    cx, cy, rot = c.get("x", .5) * W + _O["ox"], c.get("y", .5) * H + _O["oy"], math.radians(c.get("rot", 0))
    g = c.get("grosor", .009) * H
    wob = c.get("temblor", .0035) * H
    r = np.random.RandomState(seed)
    strokes = []
    for P in L:
        P = np.array(P, np.float32) * s
        if rot:
            P = P @ np.array([[math.cos(rot), math.sin(rot)], [-math.sin(rot), math.cos(rot)]], np.float32)
        P = P + (cx, cy)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        n = max(2, int(d[-1] / 2))
        t = np.linspace(0, d[-1], n)
        x, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])
        k = max(4, n // 30 + 3)                               # temblor de pulso: desplazamiento de baja frecuencia
        x += np.interp(np.linspace(0, 1, n), np.linspace(0, 1, k), r.randn(k)) * wob
        y += np.interp(np.linspace(0, 1, n), np.linspace(0, 1, k), r.randn(k)) * wob
        k2 = max(4, n // 32 + 3)                              # borde de pincel: el grosor respira a lo largo del arco
        rad = g / 2 * (1 + .30 * np.interp(np.linspace(0, 1, n), np.linspace(0, 1, k2), r.randn(k2)).clip(-1.6, 1.8)
                       + .045 * r.randn(n))
        strokes.append((x, y, np.maximum(1.0, rad), float(d[-1])))
    # tiempos de cada trazo
    f0, f1 = c.get("f0", 0), c.get("f1", c.get("f0", 0))
    prev = c.get("previos", 0)
    T = c.get("tiempos")
    if T is None:
        act = strokes[prev:]
        if c.get("modo") == "paralelo":
            T = [[f0, f1]] * len(act)
        else:
            tot = sum(st[3] for st in act) or 1
            T, acc = [], 0.0
            for st in act:
                T.append([f0 + (f1 - f0) * acc / tot, f0 + (f1 - f0) * (acc + st[3]) / tot]); acc += st[3]
    T = [[-1, -1]] * prev + list(T)
    T += [[-1, -1]] * (len(strokes) - len(T))
    mp = np.full((_O["FH"], _O["FW"]), 65535, np.uint16)
    order = sorted(range(len(strokes)), key=lambda i: -T[i][1])
    for i in order:
        x, y, rad, _ = strokes[i]
        t0, t1 = T[i]
        n = len(x)
        for j in range(n - 1, -1, -1):
            v = int(max(0, (t0 + (t1 - t0) * j / max(1, n - 1)) * 16 + 16))
            cv2.circle(mp, (int(x[j] * 16), int(y[j] * 16)), int(rad[j] * 16), v, -1, cv2.LINE_8, 4)
    ys, xs = np.where(mp < 65535)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, 1, 1)
    return {"mp": mp, "box": box, "strokes": strokes, "T": T, "g": g, "fin": max([t[1] for t in T] + [0])}

def _trazo(f, c, lf, W, H, key, seed, R):
    if key not in _C:
        _C[key] = _trazo_prep(c, W, H, seed)
    d = _C[key]
    x0, y0, x1, y1 = d["box"]
    if lf > d["fin"] + 1 and "full" in d:
        a = d["full"]
    else:
        a = cv2.compare(d["mp"][y0:y1, x0:x1], int((lf + 1) * 16), cv2.CMP_LE)
        a = cv2.GaussianBlur(a, (0, 0), max(.8, d["g"] * .09))
        if lf > d["fin"] + 1:
            d["full"] = a
    if c.get("tiza"):                                           # tiza blanca sobre negro: textura rayada + línea doble
        tx = d.get("tx")
        if tx is None:
            n = cv2.resize(_noise8((y1 - y0) // 2, (x1 - x0) // 5, 1.2, seed + 5), (x1 - x0, y1 - y0))
            tx = d["tx"] = cv2.threshold(n, 105, 255, cv2.THRESH_BINARY)[1]
        st = int(lf / PASO)
        b = cv2.bitwise_and(cv2.dilate(a, np.ones((5, 5), np.uint8)), tx)
        M = np.float32([[1, 0, 5 + 2 * (st % 3)], [0, 1, 3 - (st % 2) * 5]])
        b = cv2.addWeighted(b, 1.0, cv2.warpAffine(b, M, (b.shape[1], b.shape[0])), .55, 0)
        ramp = c.get("brillo", [.3, .42, .55, .8, 1.0])
        _ink(f, b, _bgr(c.get("tiza_color", "#eef4f2") if st >= 3 else "#8fd6cf"), x0, y0, ramp[min(st, len(ramp) - 1)])
        return
    col = _bgr(c.get("color", ROJO))
    if c.get("desenfoque"):
        a = cv2.GaussianBlur(a, (0, 0), c["desenfoque"] * H)
    _ink(f, a, col, x0, y0, c.get("op", .93))
    if c.get("punta", True):                                    # punta húmeda + sombra del plumón mientras dibuja
        for (x, y, rad, _), (t0, t1) in zip(d["strokes"], d["T"]):
            if t0 <= lf < t1 and t1 > t0:
                j = int((lf - t0) / (t1 - t0) * (len(x) - 1))
                r = int(d["g"] * 3.2)
                sh = np.zeros((r * 4, r * 4), np.uint8)
                cv2.ellipse(sh, (int(r * 2.3), int(r * 2.4)), (int(r * 1.1), int(r * .6)), 50, 0, 360, 150, -1)
                sh = cv2.GaussianBlur(sh, (0, 0), r * .35)
                _ink(f, sh, (38, 44, 46), x[j] - r * 1.6, y[j] - r * 1.6)
                cv2.circle(f, (int(x[j] * 16), int(y[j] * 16)), int(d["g"] * .62 * 16), tuple(int(v * .45) for v in col), -1, cv2.LINE_AA, 4)

# ----------------------------------------------------------------------------- textos
def _fit(c, H, W, text, font, tracking):
    px = c.get("size", .1) * H
    m = _tmask(text, px, font, tracking)
    if c.get("ancho") and m.shape[1] > 0:                        # ajusta al ancho pedido (fracción del ancho)
        px *= c["ancho"] * W / m.shape[1]
        m = _tmask(text, px, font, tracking)
    return m

def _place(m, c, W, H, lf=0):
    x, y = _kf(c.get("x", .5), lf) * W, _kf(c.get("y", .5), lf) * H
    an = c.get("anchor", "c")
    x0 = x - m.shape[1] / 2 if an == "c" else (x if an == "l" else x - m.shape[1])
    return x0 + _O["ox"], y - m.shape[0] / 2 + _O["oy"]

def _etiqueta(f, c, lf, W, H, key, seed, R):
    """Texto sans de imprenta (etiquetas chicas, títulos a todo lo ancho). Entra desenfocado 2 cuadros."""
    if key not in _C:
        m = _fit(c, H, W, c["t"], c.get("font", "Bold"), c.get("tracking", -.03))
        if c.get("muestra"):                                         # solo las primeras N letras (título palabra por palabra)
            px = c.get("size", .1) * H * (m.shape[1] / max(1, _tmask(c["t"], c.get("size", .1) * H, c.get("font", "Bold"), c.get("tracking", -.03)).shape[1]))
            m = np.ascontiguousarray(m[:, :_tmask(c["t"][:c["muestra"]], px, c.get("font", "Bold"), c.get("tracking", -.03)).shape[1] + 2])
            c = dict(c, anchor="l")
        n = _noise8(m.shape[0], m.shape[1], 2.0, seed)
        _C[key] = cv2.multiply(m, cv2.addWeighted(n, .25, n, 0, 205), scale=1 / 255.0)   # tinta impresa: 80-100 %
    m = _C[key]
    e = lf - c.get("f0", 0)
    op = c.get("op", .92)
    if e < c.get("entra", 2):
        m = cv2.GaussianBlur(m, (0, 0), max(.6, m.shape[0] * .05 * (c.get("entra", 2) - e)))
        op *= .55 + .2 * e
    x0, y0 = _place(m, c, W, H, lf)
    _ink(f, m, _bgr(c.get("color", ROJO)), x0, y0, op)

def _columna(f, c, lf, W, H, key, seed, R):
    """Columna apilada: cada renglón aparece en su cuadro `f` y se queda. `lines`: [{"t": "LA IA", "f": 29}, ...]."""
    for n, ln in enumerate(c["lines"]):
        if lf >= ln["f"]:
            cc = dict(c, t=ln["t"], f0=ln["f"], x=c.get("x", .565), anchor="l",
                      y=c.get("y", .12) + n * c.get("pitch", .145), size=c.get("size", .157))
            _etiqueta(f, cc, lf, W, H, key + (n,), seed + n, R)

def _mano(f, c, lf, W, H, key, seed, R):
    """Letra a mano en stop-motion: paso 0 = fragmentos, luego entera, último paso = fragmentos que se borran.
    Opciones: font marcador|mano, ca (aberración cromática, fracción del alto), vblur, x/y con claves, pasos_in/out."""
    if key not in _C:
        m = _fit(c, H, W, c["t"], c.get("font", "marcador"), c.get("tracking", 0.0))
        e = int(c.get("engrosa", .045 if c.get("font", "marcador") == "marcador" else 0) * m.shape[0])
        if e > 0:                                                    # marcador grueso: engorda el trazo de la fuente
            m = cv2.dilate(cv2.copyMakeBorder(m, e, e, e, e, cv2.BORDER_CONSTANT, value=0),
                           cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1)))
        n = _noise8(m.shape[0], m.shape[1], max(2.0, min(7.0, m.shape[0] * .05)), seed)
        m = cv2.multiply(m, cv2.addWeighted(n, .3, n, 0, 190), scale=1 / 255.0)          # marcador seco
        _C[key] = m
    m = _C[key]
    f0, f1 = c.get("f0", 0), c.get("f1", 10 ** 6)
    st = int((lf - f0) / PASO)
    last = int((f1 - 1 - f0) / PASO)
    pin, pout = c.get("pasos_in", 1), c.get("pasos_out", 1)
    frag = None
    if st < pin:
        frag = (st + 1) / (pin + 1.0)
    elif pout and st > last - pout and f1 < 10 ** 6:
        frag = (last - st + 1) / (pout + 1.0)
    if frag is not None:                                         # pedazos de letra: máscara de ruido distinta en cada paso
        fk = key + ("fr", st)
        if fk not in _C:
            cell = max(6.0, m.shape[0] * c.get("pedazo", .30))
            n = _noise8(m.shape[0], m.shape[1], cell, seed + 31 * st + 7)
            thr = cv2.threshold(n, int(255 * (1 - .42 - .3 * frag)), 255, cv2.THRESH_BINARY)[1]
            _C[fk] = cv2.GaussianBlur(cv2.bitwise_and(m, thr), (0, 0), 1.2)
        m = _C[fk]
    vb = _kf(c.get("vblur", 0), lf) * H
    if vb > 1:
        m = cv2.blur(cv2.copyMakeBorder(m, int(vb), int(vb), 0, 0, cv2.BORDER_CONSTANT, value=0), (1, int(vb) | 1))
    if c.get("desenfoque"):
        m = cv2.GaussianBlur(m, (0, 0), c["desenfoque"] * H)
    x0, y0 = _place(m, c, W, H, lf)
    col = _bgr(c.get("color", NEGRO))
    ca = c.get("ca", 0) * H
    if ca >= 1:                                                  # aberración: cada canal recibe la tinta corrida en x
        for ch, dx in ((0, ca), (1, 0), (2, -ca)):
            tmp = np.ascontiguousarray(f[..., ch])
            _ink1(tmp, m, col[ch], x0 + dx, y0, c.get("op", .96))
            f[..., ch] = tmp
    else:
        _ink(f, m, col, x0, y0, c.get("op", .96))

def _ink1(ch, a, v, x0, y0, op):
    H, W = ch.shape
    h, w = a.shape
    x0, y0 = int(round(x0)), int(round(y0))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    xa, ya = max(0, x0), max(0, y0)
    if x1 <= xa or y1 <= ya:
        return
    m = cv2.convertScaleAbs(a[sy:sy + y1 - ya, sx:sx + x1 - xa], alpha=op)
    roi = ch[ya:y1, xa:x1]
    ch[ya:y1, xa:x1] = cv2.add(cv2.multiply(roi, 255 - m, scale=1 / 255.0), cv2.multiply(np.full_like(roi, v), m, scale=1 / 255.0))

def _cinta(f, c, lf, W, H, key, seed, R):
    """Palabra sobre una tira de papel pegada (sombra corta, texto algo desenfocado). Entra en 2 pasos de stop-motion."""
    if key not in _C:
        m = _fit(c, H, W, c["t"], c.get("font", "marcador"), 0.0)
        pad = int(m.shape[0] * .28)
        h, w = m.shape[0] + 2 * pad, m.shape[1] + 2 * pad
        tira = np.full((h, w), 255, np.uint8)
        som = cv2.GaussianBlur(cv2.copyMakeBorder(tira, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=0), (0, 0), 5)
        _C[key] = (cv2.GaussianBlur(m, (0, 0), c.get("blur", .0035) * H), pad, tira, som)
    m, pad, tira, som = _C[key]
    st = int((lf - c.get("f0", 0)) / PASO)
    x0, y0 = _place(tira, c, W, H, lf)
    if st == 0:                                                  # primer paso: solo asoma el borde de la tira
        _ink(f, tira[: tira.shape[0] // 4], _bgr(c.get("papel", "#b9b4ac")), x0, y0 + tira.shape[0] * .6)
        return
    _ink(f, som, (30, 32, 34), x0 - 12 + 5, y0 - 12 + 7, .45)
    _ink(f, tira, _bgr(c.get("papel", "#b9b4ac")), x0, y0)
    _ink(f, m, _bgr(c.get("color", "#2a2422")), x0 + pad, y0 + pad, .8 if st > 1 else .5)

# ----------------------------------------------------------------------------- recortes y sombras
def _blob(shape_pts, W, H, blur):
    FW, FH = _O["FW"], _O["FH"]
    a = np.zeros((FH // 4, FW // 4), np.uint8)
    for P in shape_pts:
        cv2.fillPoly(a, [np.int32(np.array(P) * (W / 4, H / 4) + (_O["ox"] / 4, _O["oy"] / 4))], 255, cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(a, (0, 0), blur * H / 4), (FW, FH), interpolation=cv2.INTER_LINEAR)

def _sombra_mano(f, c, lf, W, H, key, seed, R):
    """Sombra de una mano abierta detrás del papel (silueta genérica generada: palma + 5 dedos, muy desenfocada)."""
    if key not in _C:
        x, y, s = c.get("x", .5), c.get("y", .62), c.get("s", .9)
        ar = H / W
        P = [[[x + s * ar * .23 * math.cos(t), y + .14 * s + s * .2 * math.sin(t)] for t in np.linspace(0, 6.283, 30)]]
        for dx, ln, an in ((-.2, .34, -24), (-.085, .47, -7), (.02, .5, 0), (.12, .46, 8), (.27, .26, 42)):
            a = math.radians(an)
            bx, by = x + s * ar * dx, y + s * .02
            tx, ty = bx + s * ar * ln * math.sin(a), by - s * ln * math.cos(a)
            wv = s * ar * .042
            P.append([[bx - wv, by], [tx - wv, ty], [tx, ty - .02 * s], [tx + wv, ty], [bx + wv, by]])
        _C[key] = (_blob(P, W, H, c.get("blur", .022)), _blob(P[1:], W, H, c.get("blur", .022) * 1.6))
    a, dedos = _C[key]
    op = min(1.0, (lf - c.get("f0", 0) + 1) / c.get("entra", 4.0)) * c.get("op", .8)
    if lf >= c.get("f0", 0):
        _ink(f, dedos, (58, 52, 104), 0, 0, op * .5)                 # halo rojizo de la piel al trasluz
        _ink(f, a, (40, 36, 44), 0, 0, op)

OJOS = ("abiertos", "linea", "enojo", "feliz", "guino", "sorpresa")

def _personaje(f, c, lf, W, H, key, seed, R):
    """Recorte negro original «Bit» (gota redondeada con antena, ojos blancos y dos manos sueltas), animado por pasos.
    poses: lista de dicts {dx, dy, s, rot, ojos, manos:[[x,y,rot],[x,y,rot]], estira} — una pose por paso de 12 fps."""
    poses = c["poses"]
    st = int((lf - c.get("f0", 0)) / c.get("paso", PASO))
    if st < 0:
        return
    p = poses[min(st, len(poses) - 1)]
    S = c.get("s", .42) * H * p.get("s", 1.0)
    cx, cy = (c.get("x", .5) + p.get("dx", 0)) * W + _O["ox"], (c.get("y", .5) + p.get("dy", 0)) * H + _O["oy"]
    rot = math.radians(p.get("rot", 0))
    est = p.get("estira", 1.0)
    r = np.random.RandomState(seed + st * 13)
    cr, sr = math.cos(rot), math.sin(rot)
    def tf(pts):
        pts = np.array(pts, np.float32) * (S, S * est)
        return np.int32((pts @ np.array([[cr, sr], [-sr, cr]], np.float32) + (cx, cy)) * 16)
    negro = _bgr(c.get("color", "#111111"))
    th = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    # cuerpo: gota (superelipse más ancha abajo) con borde de tijera que cambia en cada paso
    rad = (np.abs(np.cos(th)) ** 2.6 + np.abs(np.sin(th)) ** 2.6) ** (-1 / 2.6) * .5
    body = np.c_[np.cos(th) * rad * (1.0 + .16 * np.sin(th)), np.sin(th) * rad * .86] * (1 + .012 * r.randn(72, 1))
    sombra = np.zeros((_O["FH"] // 4, _O["FW"] // 4), np.uint8)
    cv2.fillPoly(sombra, [tf(body) // 4 + 40], 255, cv2.LINE_AA, 4)
    _ink(f, cv2.resize(cv2.GaussianBlur(sombra, (0, 0), 3), (_O["FW"], _O["FH"])), (10, 10, 20), 0, 0, .35)
    cv2.fillPoly(f, [tf(body)], negro, cv2.LINE_AA, 4)
    # antena con bolita de acento
    an = [[.0, -.42], [.03, -.56], [.10, -.64]]
    cv2.polylines(f, [tf(an)], False, negro, max(2, int(S * .035)), cv2.LINE_AA, 4)
    q = tf([[.10, -.64]])[0]
    cv2.circle(f, (int(q[0]), int(q[1])), int(S * .05 * 16), _bgr(c.get("acento", "#f2a21b")), -1, cv2.LINE_AA, 4)
    # manos sueltas
    for hx, hy, hr in p.get("manos", [[-.72, .2, 20], [.72, .2, -20]]):
        t2 = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        e = np.c_[np.cos(t2) * .12, np.sin(t2) * .07] * (1 + .03 * r.randn(20, 1))
        a = math.radians(hr)
        e = e @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + (hx, hy)
        cv2.fillPoly(f, [tf(e)], negro, cv2.LINE_AA, 4)
    # ojos
    oj = p.get("ojos", "abiertos")
    bl = _bgr(c.get("blanco", "#ebe9e6"))
    for sx in (-1, 1):
        ex, ey = sx * .15, -.03
        if oj in ("abiertos", "sorpresa"):
            k = 1.25 if oj == "sorpresa" else 1.0
            t2 = np.linspace(0, 2 * math.pi, 24, endpoint=False)
            e = np.c_[np.cos(t2) * .07 * k, np.sin(t2) * .12 * k] + (ex, ey)
            cv2.fillPoly(f, [tf(e)], bl, cv2.LINE_AA, 4)
        elif oj == "linea" or (oj == "guino" and sx == 1):
            cv2.polylines(f, [tf([[ex - .09, ey], [ex + .09, ey]])], False, bl, max(2, int(S * .035)), cv2.LINE_AA, 4)
        elif oj == "guino":
            t2 = np.linspace(0, 2 * math.pi, 24, endpoint=False)
            cv2.fillPoly(f, [tf(np.c_[np.cos(t2) * .07, np.sin(t2) * .12] + (ex, ey))], bl, cv2.LINE_AA, 4)
        elif oj == "enojo":
            cv2.fillPoly(f, [tf([[ex - .1, ey - .02 - sx * .05], [ex + .1, ey - .02 + sx * .05], [ex + .08, ey + .09], [ex - .08, ey + .09]])],
                         bl, cv2.LINE_AA, 4)
        elif oj == "feliz":
            cv2.polylines(f, [tf([[ex - .09, ey + .04], [ex, ey - .06], [ex + .09, ey + .04]])], False, bl,
                          max(2, int(S * .035)), cv2.LINE_AA, 4)
    if p.get("boca"):
        t2 = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        cv2.fillPoly(f, [tf(np.c_[np.cos(t2) * .05, np.sin(t2) * .06] + (0, .2))], bl, cv2.LINE_AA, 4)

def _patron(f, c, lf, W, H, key, seed, R):
    """Patrón repetido de un icono chico a línea (aquí: un chip) sobre fondo claro."""
    if key not in _C:
        FW, FH, oy = _O["FW"], _O["FH"], _O["oy"]
        a = np.zeros((FH, FW), np.uint8)
        co, ro, s = c.get("cols", 8), c.get("rows", 8), c.get("s", .018) * H
        if (FW, FH) != (W, H):                                   # el patrón llena el cuadro real con celdas del mismo tamaño
            co, ro = max(1, int(round(co * FW / float(W)))), max(1, int(round(ro * FH / float(H))))
        for j in range(ro):
            for i in range(co):
                x, y = FW * (i + .5) / co, FH * (j + .5) / ro
                if abs((y - oy) / H - c.get("hueco", .5)) < c.get("hueco_alto", .06):
                    continue
                cv2.rectangle(a, (int(x - s), int(y - s * .6)), (int(x + s), int(y + s * .6)), 255, 2, cv2.LINE_AA)
                for k in (-.5, 0, .5):
                    cv2.line(a, (int(x + k * s), int(y - s * .6)), (int(x + k * s), int(y - s)), 255, 2, cv2.LINE_AA)
                    cv2.line(a, (int(x + k * s), int(y + s * .6)), (int(x + k * s), int(y + s)), 255, 2, cv2.LINE_AA)
        _C[key] = a
    _ink(f, _C[key], _bgr(c.get("color", "#6f6a6a")), 0, 0, c.get("op", .7))

def _plumon(f, c, lf, W, H, key, seed, R):
    """Sustituto generado del plano macro de la mano con plumón: cuerpo gris, punta roja, dedos oscuros arriba; todo desenfocado."""
    if key not in _C:
        x, y = c.get("x", .5), c.get("y", .76)
        cu = _blob([[[x + .0, y - .16], [x + .09, y - .9], [x + .2, y - .9], [x + .075, y - .13]]], W, H, .006)
        pu = _blob([[[x + .0, y - .16], [x + .075, y - .13], [x + .05, y - .05], [x + .012, y]]], W, H, .004)
        de = _blob([[[x + .1, -.1], [x + .75, -.1], [x + .75, .34], [x + .42, .30], [x + .2, .12]]], W, H, .05)
        so = _blob([[[x, y], [x + .3, y + .04], [x + .5, y - .1], [x + .1, y - .1]]], W, H, .03)
        _C[key] = (cu, pu, de, so)
    cu, pu, de, so = _C[key]
    dx, dy = int(3 * math.sin(lf * .5)), int(2 * math.cos(lf * .37))
    _ink(f, so, (40, 44, 46), dx, dy, .5)
    _ink(f, cu, (150, 156, 158), dx, dy)
    _ink(f, pu, _bgr(c.get("color", "#7a1420")), dx, dy)
    _ink(f, de, (28, 26, 34), 0, 0, .96)

CAPAS = {"trazo": _trazo, "etiqueta": _etiqueta, "columna": _columna, "mano": _mano, "cinta": _cinta,
         "sombra_mano": _sombra_mano, "personaje": _personaje, "patron": _patron, "plumon": _plumon}

def _borde(f, W, H, color):
    key = ("borde", W, H)
    if key not in _C:
        m = np.full((H, W), 255, np.uint8)
        r = int(.012 * H)
        cv2.rectangle(m, (r, 0), (W - r, H), 0, -1); cv2.rectangle(m, (0, r), (W, H - r), 0, -1)
        for cx, cy in ((r, r), (W - r, r), (r, H - r), (W - r, H - r)):
            cv2.circle(m, (cx, cy), r, 0, -1, cv2.LINE_AA)
        ln = np.zeros((H, W), np.uint8)
        t = max(2, int(.003 * H))
        cv2.rectangle(ln, (t // 2, r), (W - t // 2, H - r), 255, t); cv2.rectangle(ln, (r, t // 2), (W - r, H - t // 2), 255, t)
        ln = cv2.bitwise_and(ln, cv2.bitwise_not(cv2.dilate(m, np.ones((3, 3), np.uint8))))
        _C[key] = (m, ln)
    m, ln = _C[key]
    _ink(f, ln, _bgr(color), 0, 0, .9)
    _ink(f, m, (214, 230, 240), 0, 0)

def pr_escena(R, s, i, k):
    W, H = R.W, R.H
    LW, LH, ox, oy = _lienzo(W, H, s)
    _O.update(ox=ox, oy=oy, FW=W, FH=H)
    seed = s.get("seed", 11 + k * 7)
    fondo = s.get("fondo", "papel")
    col, fib = FONDOS.get(fondo, (fondo, 1.0))
    f = _papel(W, H, s.get("color", col), seed if s.get("papel_propio") else 11, fib).copy()
    for n, c in enumerate(s.get("capas", [])):
        if i < c.get("f0", 0) and c["tipo"] not in ("trazo", "columna"):
            continue
        if i >= c.get("f1", 10 ** 6) and c["tipo"] != "trazo":
            continue
        CAPAS[c["tipo"]](f, c, i, LW, LH, ("L", k, n), seed + 101 * n, R)
    # zoom macro de la escena (escala alrededor de un punto), antes de la luz para que la luz no se mueva con el dibujo
    z = s.get("zoom")
    if z:
        zs, zx, zy = _kf(z.get("s", 1), i), _kf(z.get("x", .5), i), _kf(z.get("y", .5), i)
        M = np.float32([[zs, 0, W / 2 - zs * (ox + zx * LW)], [0, zs, H / 2 - zs * (oy + zy * LH)]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        if z.get("blur"):
            f = cv2.GaussianBlur(f, (0, 0), z["blur"] * LH)
    L = {"negro": {"fuerza": .0, "arruga": .02}, "rojo": {"fuerza": .16, "arruga": .025, "u0": .42},
         "blanco": {"fuerza": .10, "arruga": .03}}.get(fondo, {})
    s2 = dict(s, luz=dict(L, **s.get("luz", {})))
    lm = _luz(W, H, s2, i + s.get("luz_fase", k * 37), s.get("seed_arruga", 3))
    f = cv2.multiply(f, cv2.merge([lm, lm, lm]), scale=1 / 128.0)
    g = s.get("grano", .5)
    if g:
        f = cv2.addWeighted(f, 1.0, cv2.merge([_grano(W, H, i)] * 3), g, -128.0 * g)
    if i in s.get("negativo", []):
        f = cv2.bitwise_not(f)
    if s.get("borde", False):
        _borde(f, W, H, s.get("borde_color", "#c97a2c"))
    return f

SHOTS = {"pr_escena": pr_escena}
GFX = {}
TRANS = {}
POST = {}
