"""hd_hud_diagramas: datos sobre la imagen (skill general `hud-y-diagramas-sobre-la-toma`).

8 técnicas para poner encima de cualquier plano (propio) una capa de «lectura»: mira, rastreo, geometría, neón dibujado,
cintillo de titular, ráfaga de titulares y recuadro testigo. Tamaños en fracción del lado corto: 16:9, 9:16 y 1:1.

GFX   hd_vigilancia  regla con cifras, cajas de detección que siguen puntos, rótulo mecanografiado, barrido y alerta
      hd_rastreo     malla de puntos con coordenadas, losetas desplazadas y golpes en negativo
      hd_diagrama    círculos, triángulos, ejes, ángulos y fórmulas que se trazan uno a uno alrededor de un punto
      hd_neon        marco, subrayado, flecha, círculo, tache, corona o palabra a mano, luminosos, que hierven y se queman a blanco
      hd_cintillo    banda translúcida con titular que corre, caja de fecha y sección
      hd_testigo     ventana chica redondeada con un segundo video, con fugas de luz que laten
SHOT  hd_titulares   10–15 titulares propios de 2 cuadros, en papel de periódico, con desfase de color y subtítulo fijo
POST  hd_umbral      pasa el plano a grabado (umbral con trama de línea) para que el neón resalte

Puntos a seguir: "puntos": [[x, y], ...] en fracción ("sigue": true para que persigan la imagen), o "auto": N (esquinas
detectadas en el primer cuadro y seguidas por flujo óptico).
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
_fd = lambda *p: os.path.join(FD, *p)
F = {"sans": "Inter-Black", "negrita": "Inter-Bold", "media": "Inter-Medium", "mono": _fd("gt", "IBMPlexMono-Medium.ttf"),
     "serif": _fd("PTSerif-Bold.ttf"), "math": _fd("fa", "EBGaramond-var.ttf"), "cursiva": _fd("InstrumentSerif-Italic.ttf"),
     "mano": _fd("CoveredByYourGrace.ttf"), "marcador": _fd("PermanentMarker-Regular.ttf"), "cabeza": _fd("pv", "AlfaSlabOne-Regular.ttf"),
     "bodoni": _fd("BodoniModa-var.ttf"), "condensada": _fd("ce", "Anton-Regular.ttf")}


class _Tope(dict):
    """Memoria con tope en MB: al pasarse, olvida lo más viejo (videos largos con muchos textos no se comen la RAM)."""

    def __init__(self, mb):
        super().__init__()
        self.tope, self.uso = mb * 2 ** 20, 0

    def _peso(self, v):
        return v.nbytes if hasattr(v, "nbytes") else sum(self._peso(x) for x in v) if isinstance(v, (tuple, list)) else 64

    def __setitem__(self, k, v):
        if k in self:
            self.uso -= self._peso(self[k])
        super().__setitem__(k, v)
        self.uso += self._peso(v)
        while self.uso > self.tope and len(self) > 1:
            self.uso -= self._peso(self.pop(next(iter(self))))


_c, _GL, _PZ = {}, _Tope(96), _Tope(320)


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _col(g, k="color", d="#ffffff"):
    return PE.hex2bgr(g.get(k, d))


def _entra(lf, n=4):
    return PE.EASE["out"](PE.clamp((lf + 1) / float(max(1, n))))


def _rebote(t, s=1.5):
    t = PE.clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def _area(W, H, texto=True):
    return [a * b for a, b in zip(PE.area_segura(W, H, texto), (W, H, W, H))]


# ----------------------------------------------------------------------------- tipografía medida por su tinta y capas
def _glifo(t, px, fuente="media", tr=-0.02):
    """(alfa recortada a la tinta, x respecto a la pluma, y respecto a la línea base, avance)."""
    px = max(6, int(round(px)))
    key = (t, px, fuente, tr)
    if key not in _GL:
        fp = F.get(fuente, fuente)
        f = PE.font(fp, px)
        av = sum(f.getlength(ch) + tr * px for ch in t)
        a = PE.text_rgba(t, px, fp, "#ffffff", tr)[..., 3] if t.strip() else np.zeros((2, 2), np.uint8)
        PE._text_cache.pop((t, px, fp, "#ffffff", tr, 0.0, 0.0, None), None)           # aquí ya queda recortado
        x, y, w, h = cv2.boundingRect(a)
        _GL[key] = (a[y:y + h, x:x + w].copy(), x - 4, y - 4 - f.getmetrics()[0], av) if w else (np.zeros((1, 1), np.uint8), 0, 0, av)
    return _GL[key]


def _cap(px, fuente="media"):
    return _glifo("H", px, fuente, 0)[0].shape[0]


def _cabe(t, px, fuente, tr, maxw):
    q = 100.0 if px > 130 else px                             # los cuerpos grandes se miden en chico: rápido y proporcional
    z = px / float(max(6, int(round(q))))
    return px * min(1.0, .997 * maxw / max(1.0, _glifo(t, q, fuente, tr)[0].shape[1] * z))


def _mete(frame, a, col, x0, y0, al=1.0):
    """Pega una alfa (y color o textura) con la esquina en (x0, y0), en px enteros."""
    H, W = frame.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    if xb <= xa or yb <= ya or al <= 0:
        return
    k = (a[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) * (al / 255.0))[..., None]
    c = col[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) if isinstance(col, np.ndarray) and col.ndim == 3 else np.array(col, np.float32)
    r = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = np.clip(r + (c - r) * k + .5, 0, 255).astype(np.uint8)


def _escribe(frame, t, px, fuente, col, x, base, tr=-0.02, al=1.0, ancla="l"):
    a, ox, oy, av = _glifo(t, px, fuente, tr)
    x = x if ancla == "l" else (x - av / 2.0 if ancla == "c" else x - av)
    if t.strip():
        _mete(frame, a, col, x + ox, base + oy, al)
    return av


def _caja(w, h, rad):
    """Alfa de un rectángulo de esquinas redondas, con borde suave."""
    w, h = max(2, int(w)), max(2, int(h))
    key = ("caja", w, h, round(rad, 1))
    if key not in _PZ:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        qx, qy = np.abs(xx + .5 - w / 2) - (w / 2 - rad), np.abs(yy + .5 - h / 2) - (h / 2 - rad)
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad
        _PZ[key] = (np.clip(.5 - d, 0, 1) * 255).astype(np.uint8)
    return _PZ[key]


class _Lienzo:
    """Capa de líneas finas: se dibujan en una sola máscara (valor = opacidad) y se pegan con una sombra común."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.m = np.zeros((H, W), np.uint8)

    def linea(self, a, b, g=2, al=1.0):
        p = lambda q: (int(round(q[0] * 8)), int(round(q[1] * 8)))
        cv2.line(self.m, p(a), p(b), int(255 * al), max(1, int(round(g))), cv2.LINE_AA, 3)

    def poli(self, pts, g=2, al=1.0, cierra=False):
        if len(pts) > 1:
            cv2.polylines(self.m, [np.int32(np.round(np.asarray(pts, np.float64) * 8))], cierra, int(255 * al), max(1, int(round(g))), cv2.LINE_AA, 3)

    def punteada(self, a, b, paso, g=2, al=1.0, lleno=.5):
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.hypot(*(b - a)))
        for q in range(int(L / paso) + 1):
            s, e = q * paso, min(L, (q + lleno) * paso)
            if e > s:
                self.linea(a + (b - a) * s / L, a + (b - a) * e / L, g, al)

    def punto(self, c, r, al=1.0, g=-1):
        cv2.circle(self.m, (int(round(c[0] * 8)), int(round(c[1] * 8))), max(8, int(round(r * 8))), int(255 * al), g if g < 0 else max(1, int(round(g))), cv2.LINE_AA, 3)

    def esquinas(self, x0, y0, x1, y1, L, g=2, al=1.0):
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            self.poli([(cx + sx * L, cy), (cx, cy), (cx, cy + sy * L)], g, al)

    def pega(self, f, col, sombra=.5, halo=0.0):
        W, H = self.W, self.H
        u = PE.corto(W, H)
        if sombra > 0 or halo > 0:
            q = cv2.GaussianBlur(cv2.resize(self.m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.8, .006 * u / 4))
            q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
            if sombra > 0:
                b = 255 - cv2.convertScaleAbs(q, alpha=sombra * 1.8)
                f[:] = cv2.multiply(f, cv2.merge([b, b, b]), scale=1 / 255.0)
            if halo > 0:
                f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(q, alpha=halo * c / 255.0) for c in col]))
        c3 = np.empty_like(f); c3[:] = col
        m3 = cv2.merge([self.m] * 3)
        f[:] = cv2.add(cv2.multiply(c3, m3, scale=1 / 255.0), cv2.multiply(f, 255 - m3, scale=1 / 255.0))


def _etiqueta(frame, t, px, x, y, col="#ffffff", fondo=(12, 14, 14), al=.62, fuente="mono", tr=-0.02, rad=None):
    """Texto sobre placa oscura translúcida; (x, y) = esquina de arriba a la izquierda. Devuelve (ancho, alto)."""
    a, ox, oy, av = _glifo(t, px, fuente, tr)
    cap = _cap(px, fuente)
    w, h = int(av + px * .62), int(cap + px * .72)
    if al > 0:
        _mete(frame, _caja(w, h, px * .14 if rad is None else rad), fondo, x, y, al)
    _escribe(frame, t, px, fuente, PE.hex2bgr(col) if isinstance(col, str) else col, x + px * .31, y + (h + cap) / 2.0, tr)
    return w, h


def _mide(t, px, fuente="mono", tr=-0.02):
    return int(_glifo(t, px, fuente, tr)[3] + px * .62), int(_cap(px, fuente) + px * .72)


def _velo(f, cx, cy, rx, ry, k=.45, tono=0):
    """Oscurece (o aclara, tono=255) suave detrás de lo que se dibuja, más cuanto más claro es el fondo."""
    if k <= 0:
        return
    H, W = f.shape[:2]
    w, h = W // 8, H // 8
    xx = (np.abs(np.arange(w, dtype=np.float32) * 8 + 4 - cx) / max(1.0, rx)) ** 2.4
    yy = (np.abs(np.arange(h, dtype=np.float32) * 8 + 4 - cy) / max(1.0, ry)) ** 2.4
    m = np.exp(-(xx[None] + yy[:, None]) * .8)
    gr = cv2.cvtColor(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lum = float((gr * m).sum() / max(1e-3, m.sum()))
    k = min(.9, k * (.55 + 1.1 * (1 - lum if tono else lum)))
    m8 = cv2.resize((m * k * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    f[:] = cv2.multiply(f, cv2.merge([255 - m8] * 3), scale=1 / 255.0)
    if tono:
        f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(m8, alpha=tono / 255.0 * c) for c in (.93, .96, .98)]))


def _apaga(f, k, tinte="#9db8ac", gris=.6):
    """Baja el plano y lo tiñe para que los datos manden. k: 0–1."""
    if k <= 0:
        return
    g3 = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    b = cv2.addWeighted(f, 1 - gris * min(1, k * 1.5), g3, gris * min(1, k * 1.5), 0)
    t = np.array(PE.hex2bgr(tinte), np.float32)
    t = t / max(1.0, t.max())
    f[:] = cv2.merge([cv2.convertScaleAbs(ch, alpha=(1 - k) + k * (.22 + .62 * float(c)), beta=k * (9 * float(c) - 5)) for ch, c in zip(cv2.split(b), t)])


# ----------------------------------------------------------------------------- puntos que siguen la imagen
def _puntos(frame, g, W, H, seed, lf=0, margen=.1):
    fijos = g.get("puntos")
    if fijos and not g.get("sigue"):
        return [(p[0] * W, p[1] * H) for p in fijos]
    key = ("pts", seed, id(g))
    gr = cv2.cvtColor(cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    st = _c.get(key)
    if st and st[0] == lf:
        return list(st[2])
    if st and st[0] == lf - 1 and st[2]:                      # flujo óptico desde el cuadro anterior
        a = np.float32([[x / 4, y / 4] for x, y in st[2]]).reshape(-1, 1, 2)
        b, ok, err = cv2.calcOpticalFlowPyrLK(st[1], gr, a, None, winSize=(25, 25), maxLevel=3)
        d = (b - a).reshape(-1, 2)
        ok = ok.reshape(-1).astype(bool) & (np.hypot(d[:, 0], d[:, 1]) < .04 * min(W, H) / 4 + 2)
        med = np.median(d[ok], 0) if ok.any() else np.zeros(2)
        pts = [(x + 4 * float(v[0]), y + 4 * float(v[1])) for (x, y), v in zip(st[2], [dd * .8 + med * .2 if o else med for dd, o in zip(d, ok)])]
    elif fijos:
        pts = [(p[0] * W, p[1] * H) for p in fijos]
    else:
        n = max(1, int(g.get("auto", 5)))
        x0, y0, x1, y1 = PE.area_segura(W, H)
        m = np.zeros_like(gr)
        m[int((y0 + margen) * H / 4):int((y1 - margen * .8) * H / 4), int((x0 + .02) * W / 4):int((x1 - .06) * W / 4)] = 255
        c = cv2.goodFeaturesToTrack(cv2.GaussianBlur(gr, (0, 0), 2), n, .01, min(W, H) / 4 * g.get("separa", .2), mask=m)
        pts = [(float(p[0][0]) * 4, float(p[0][1]) * 4) for p in c] if c is not None else []
    _c[key] = (lf, gr, pts, st[3] if st and st[0] == lf - 1 and st[2] else lf)
    return list(pts)


def _acomoda(cajas, w, h, px_, py_, sep, W, H, clave=None):
    """Sitio libre para una etiqueta alrededor de un punto (arriba, abajo, derecha, izquierda), dentro del cuadro."""
    x0, y0, x1, y1 = _area(W, H, False)
    ops = [(px_ - sep, py_ - sep - h), (px_ - sep, py_ + sep), (px_ + sep, py_ - h / 2), (px_ - sep - w, py_ - h / 2), (px_ + sep - w, py_ - sep - h), (px_ + sep - w, py_ + sep)]
    mejor, coste, cual = ops[0], 1e9, 0
    prev = _c.get(("lab",) + clave) if clave else None         # se queda en su lado salvo que de verdad estorbe
    for j, (x, y) in enumerate(ops):
        x, y = min(max(x, x0), x1 - w), min(max(y, y0), y1 - h)
        c = j * .02 * w * h - (.7 * w * h if j == prev else 0)
        for a, b, cw, ch in cajas:
            c += max(0, min(x + w, a + cw) - max(x, a)) * max(0, min(y + h, b + ch) - max(y, b)) * 4
        if c < coste:
            mejor, coste, cual = (x, y), c, j
    if clave:
        _c[("lab",) + clave] = cual
    return mejor


# ----------------------------------------------------------------------------- HUD de vigilancia
def hd_vigilancia(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    col, ac = _col(g, "color", "#eafff2"), _col(g, "acento", "#7dffb2")
    fino, grueso = max(1, round(.0016 * u)), max(2, round(.0042 * u))
    px = g.get("letra", .036 if v else .031) * u
    x0, y0, x1, y1 = _area(W, H, False)
    pts = _puntos(frame, g, W, H, seed, lf)
    k = g.get("apaga", .5)
    limpio = frame.copy()
    _apaga(frame, k * _entra(lf, 8), g.get("tinte", "#8ff0c0"), .9)
    if g.get("lineas", .1):                                   # renglones de monitor, muy tenues
        key = ("scan", W, H, g.get("lineas", .1))
        if key not in _PZ:
            p = max(3, int(round(.0037 * u)))
            s = np.full((H, 1), 255, np.uint8)
            s[(np.arange(H) % p) < p // 2 + 1] = int(255 * (1 - g.get("lineas", .1)))
            _PZ[key] = cv2.merge([np.repeat(s, W, 1)] * 3)
        frame[:] = cv2.multiply(frame, _PZ[key], scale=1 / 255.0)
    b = lf / float(g.get("barre", 26))                        # línea de barrido que «lee» el cuadro una vez
    if 0 <= b < 1.15:
        yb = y0 + (y1 - y0) * PE.EASE["inout"](PE.clamp(b))
        yy = np.clip((np.arange(H, dtype=np.float32) - yb) / (.14 * u), -8, 1)
        m = np.where(yy <= 0, np.exp(np.minimum(yy, 0) * 3), np.exp(-np.maximum(yy, 0) * 60)) * .2 * PE.clamp((1.15 - b) * 6)
        frame[:] = cv2.add(frame, cv2.merge([np.repeat((m * c).astype(np.uint8)[:, None], W, 1) for c in ac]))
    L, LA = _Lienzo(W, H), _Lienzo(W, H)
    e = _entra(lf, 8)
    ab = (1 - e) * .02 * u                                    # el marco se cierra al entrar
    L.esquinas(x0 - ab, y0 - ab, x1 + ab, y1 + ab, .055 * u, grueso, e)
    # regla de abajo: cifras grandes, rayas en tres alturas y aguja fija al centro
    pr = px * .92
    paso = .026 * u
    off = lf * .0022 * u
    xa, xb = x0 + .085 * u, x1 - .085 * u
    yb = y1 - .03 * u
    n0 = int(off // paso)
    textos = []
    for q in range(int((xb - xa) / paso) + 2):
        x = xa + (q + 1) * paso - off % paso
        if x > xb:
            break
        t = n0 + q
        borde = PE.clamp(min(x - xa, xb - x) / (.1 * u))
        alto = .026 if t % 10 == 0 else .018 if t % 5 == 0 else .01
        L.linea((x, yb), (x, yb - alto * u), fino if t % 10 else fino * 1.6, (.95 if t % 5 == 0 else .6) * borde * e)
        if t % 10 == 0:
            textos.append((x, yb - .036 * u, "%03d" % ((t * 2) % 1000), borde))
    L.linea((xa, yb), (xb, yb), fino, .55 * e)
    LA.linea(((x0 + x1) / 2.0, yb), ((x0 + x1) / 2.0, yb - .03 * u), fino * 1.6, e)
    cxr = (x0 + x1) / 2.0
    tri = np.int32(np.array([(cxr - .011 * u, yb + .026 * u), (cxr + .011 * u, yb + .026 * u), (cxr, yb + .007 * u)]) * 8)
    if not v:                                                 # altímetro a la derecha en horizontal
        for q in range(21):
            y = H * .5 + (q - 10) * .024 * u
            L.linea((x1, y), (x1 - (.024 if q % 5 == 0 else .012) * u, y), fino, .6 * e)
        yk = H * .5 + math.sin(lf * .06) * .12 * u
        LA.poli([(x1 - .05 * u, yk - .01 * u), (x1 - .032 * u, yk), (x1 - .05 * u, yk + .01 * u)], fino * 1.6, e)
    # cajas de detección
    cajas, etiq = [], []
    cada = g.get("cada", 4)
    lado = g.get("caja", .13 if v else .115) * u
    for q, (px_, py_) in enumerate(pts):
        vq = lf - q * cada - 3
        if vq < 0:
            continue
        r = _rng("vig", seed, q)
        s = lado * r.uniform(.85, 1.15) * (g["puntos"][q][2] if g.get("puntos") and len(g["puntos"][q]) > 2 else 1)
        z = 1.7 - .7 * _rebote((vq + 1) / 8.0, 1.1)
        al = PE.clamp((vq + 1) / 3.0) * (1 if vq > 7 or vq % 2 == 0 else .55)
        hw, hh = s * .46 * z, s * .58 * z
        xa_, ya_, xb_, yb_ = max(0, int(px_ - hw)), max(0, int(py_ - hh)), min(W, int(px_ + hw)), min(H, int(py_ + hh))
        if xb_ > xa_ and yb_ > ya_:                           # dentro de la caja el plano recupera su color: es lo que la máquina «ve»
            frame[ya_:yb_, xa_:xb_] = cv2.addWeighted(frame[ya_:yb_, xa_:xb_], 1 - .85 * al, limpio[ya_:yb_, xa_:xb_], .85 * al, 4)
        L.esquinas(px_ - hw, py_ - hh, px_ + hw, py_ + hh, s * .24, grueso * .8, al)
        LA.punto((px_, py_), .0042 * u, al)
        cajas.append((px_ - hw, py_ - hh, 2 * hw, 2 * hh))
        if vq >= 3:
            t = "ID%02d %d%%" % (q + 1, min(99, int(62 + 35 * PE.clamp((vq - 3) / 12.0) + r.randint(0, 3)))) if g.get("certeza", True) else "ID%02d" % (q + 1)
            etiq.append((px_, py_, hh, t, PE.clamp((vq - 2) / 3.0), (id(g), q)))
    L.pega(frame, col, .55)
    cv2.fillPoly(LA.m, [tri], int(255 * e), cv2.LINE_AA, 3)
    LA.pega(frame, ac, .4, .35)
    for x, y, t, al in textos:
        _escribe(frame, t, pr, "mono", col, x, y, -0.02, al * e, "c")
    pe = px * .94
    puestas = list(cajas)
    for px_, py_, hh, t, al, cl in etiq:
        w, h = _mide(t, pe)
        x, y = _acomoda(puestas, w, h, px_, py_, hh + .008 * u, W, H, cl)
        puestas.append((x, y, w, h))
        _etiqueta(frame, t, pe, x, y, col, al=.66 * al)
    # cabecera: punto de grabación + reloj, y el rótulo que se teclea
    xh, yh = x0 + .034 * u, y0 + .032 * u
    seg = lf / float(R.fps if R is not None else 30)
    reloj = "REC %02d:%02d:%02d" % (int(seg // 60), int(seg % 60), int((seg % 1) * 100))
    if g.get("reloj", True):
        rr = .0105 * u
        w, h = _mide(reloj, px)
        if (lf // 12) % 2 == 0:
            cv2.circle(frame, (int((xh + rr) * 8), int((yh + h / 2) * 8)), int(rr * 8), (52, 58, 245), -1, cv2.LINE_AA, 3)
        _escribe(frame, reloj, px, "mono", col, xh + rr * 3, yh + (h + _cap(px, "mono")) / 2.0, -0.02, e)
        yh += h + .006 * u
    if g.get("rotulo"):
        t = g["rotulo"]
        pt = _cabe(t + "M", px * 1.12, "mono", -0.02, (x1 - x0) * (.9 if v else .5))
        n = int(PE.clamp((lf - g.get("rotulo_en", 6) + 1) / float(max(1, len(t) * .9))) * len(t))
        if n:
            w, h = _etiqueta(frame, t[:n], pt, xh - px * .05, yh, "#0b1410", tuple(int(c) for c in ac), .95)
            if n < len(t) or (lf // 8) % 2 == 0:
                _mete(frame, _caja(pt * .5, h, 1), ac, xh + w + pt * .05, yh, .9)
        yh += _mide(t, pt)[1] + .012 * u
    en = g.get("alerta_en", 20)
    if g.get("alerta") and lf >= en:                          # alerta: placa roja que late, con triángulo
        va = lf - en
        pa = _cabe(g["alerta"], (.05 if v else .046) * u, "sans", 0, (x1 - x0) * .6)
        a, ox, oy, av = _glifo(g["alerta"], pa, "sans", 0)
        cap = _cap(pa, "sans")
        h = int(cap + pa * 1.05)
        w = int(av + h * 1.32)
        ez = _entra(va, 6)
        xe, ye = xh - px * .05, yh                            # columna de lectura: reloj, rótulo y alerta
        late = .82 + .18 * math.cos(va * .55)
        pl = _caja(int(w * max(.05, ez)), h, .012 * u)
        q = np.zeros((h // 2 + int(.06 * u), pl.shape[1] // 2 + int(.06 * u)), np.uint8)      # resplandor de la placa
        o = int(.03 * u)
        cv2.rectangle(q, (o, o), (q.shape[1] - o, q.shape[0] - o), 255, -1)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), .012 * u), None, fx=2, fy=2)
        _mete(frame, q, (30, 34, 226), xe - 2 * o, ye - 2 * o, .5 * late)
        _mete(frame, pl, tuple(int(c * late) for c in (44, 46, 232)), xe, ye, 1.0)
        if va >= 3:
            tx, ty = xe + h * .58, ye + h * .5
            T = np.array([(tx, ty - h * .25), (tx + h * .28, ty + h * .22), (tx - h * .28, ty + h * .22)])
            cv2.fillPoly(frame, [np.int32(T * 8)], (255, 255, 255), cv2.LINE_AA, 3)
            _mete(frame, _caja(max(2, h * .055), h * .19, 1), (40, 42, 215), tx - h * .0275, ty - h * .08)
            _mete(frame, _caja(max(2, h * .06), max(2, h * .06), 1), (40, 42, 215), tx - h * .03, ty + h * .135)
            _escribe(frame, g["alerta"], pa, "sans", (255, 255, 255), xe + h * 1.02, ye + (h + cap) / 2.0, 0, PE.clamp((va - 2) / 3.0))


# ----------------------------------------------------------------------------- rastreo de datos
def hd_rastreo(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    col, ac = _col(g, "color", "#ffffff"), _col(g, "acento", "#ff4631")
    fino, grueso = max(1, round(.0015 * u)), max(2, round(.0036 * u))
    pts = _puntos(frame, g, W, H, seed, lf, .04)
    limpio = frame.copy()
    _apaga(frame, g.get("apaga", .62) * _entra(lf, 6), g.get("tinte", "#8fb4ea"), .9)
    cada = max(1, g.get("cada", 4))
    L, LA = _Lienzo(W, H), _Lienzo(W, H)
    if len(pts) > 2:                                          # orden alrededor del centro: el trazo no se cruza
        mx, my = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
        orden = _c.setdefault(("ord", seed, id(g), len(pts), (_c.get(("pts", seed, id(g))) or (0, 0, 0, 0))[3]), sorted(range(len(pts)), key=lambda q: math.atan2(pts[q][1] - my, pts[q][0] - mx)))
        pts = [pts[q] for q in orden]
    n = min(len(pts), 1 + lf // cada)
    act = min(n - 1, len(pts) - 1) if lf // cada < len(pts) else ((lf // (cada * 2)) % max(1, len(pts)))
    dentro = [q for q in range(n) if 0 <= pts[q][0] <= W and 0 <= pts[q][1] <= H]
    if dentro and act not in dentro:                          # si el activo ya salió del cuadro, pasa al siguiente visible
        act = dentro[act % len(dentro)]
    if g.get("losetas", True) and pts:                        # losetas del plano sin apagar, corridas y con otro revelado
        salto = max(1, g.get("salto", 4))
        r = _rng("ras", seed, lf // salto)
        m_ = .04 * u
        for q in range(g.get("n_losetas", 4)):
            px_, py_ = pts[r.randint(len(pts))] if q < 3 else (r.uniform(0, W), r.uniform(0, H))
            w, h = int(r.randint(3, 8) * m_), int(r.randint(2, 6) * m_)
            x = int(np.clip(round((px_ + r.uniform(-.16, .16) * u) / m_) * m_ - w / 2, 0, W - w))
            y = int(np.clip(round((py_ + r.uniform(-.12, .12) * u) / m_) * m_ - h / 2, 0, H - h))
            dx, dy = int(r.uniform(-.09, .09) * u), int(r.uniform(-.03, .03) * u)
            xs, ys = int(np.clip(x + dx, 0, W - w)), int(np.clip(y + dy, 0, H - h))
            t = limpio[ys:ys + h, xs:xs + w].copy()
            tipo = r.randint(3)
            if tipo == 0:                                     # negativo quemado
                t = cv2.cvtColor(cv2.convertScaleAbs(255 - cv2.cvtColor(t, cv2.COLOR_BGR2GRAY), alpha=1.5, beta=-60), cv2.COLOR_GRAY2BGR)
            elif tipo == 1:                                   # ampliación
                t = cv2.resize(t[h // 4:h // 4 + max(2, h // 2), w // 4:w // 4 + max(2, w // 2)], (w, h), interpolation=cv2.INTER_CUBIC)
            else:                                             # canales corridos
                d = max(2, int(.006 * u))
                b_, g_, r_ = cv2.split(t)
                t = cv2.merge([np.roll(b_, d, 1), g_, np.roll(r_, -d, 1)])
            frame[y:y + h, x:x + w] = t
            L.poli([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fino, .55, True)
    if n > 2 and len(pts) > 3:                                # malla tenue entre los puntos ya vistos
        try:
            sd = cv2.Subdiv2D((0, 0, W, H))
            for p in pts[:n]:
                sd.insert((float(np.clip(p[0], 1, W - 2)), float(np.clip(p[1], 1, H - 2))))
            for t in sd.getEdgeList():
                if 0 <= t[0] < W and 0 <= t[2] < W and 0 <= t[1] < H and 0 <= t[3] < H:
                    L.linea((t[0], t[1]), (t[2], t[3]), fino, .32)
        except cv2.error:
            pass
    if pts:                                                   # mira a todo el cuadro sobre el punto activo
        a = pts[act]
        L.linea((0, a[1]), (W, a[1]), fino, .3)
        L.linea((a[0], 0), (a[0], H), fino, .3)
    for q in range(1, n):                                     # la ruta se estira hasta el punto nuevo
        e = PE.EASE["out"](PE.clamp((lf - q * cada + 1) / float(cada)))
        p0, p1 = pts[q - 1], pts[q]
        L.linea(p0, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e), grueso, 1)
    if n == len(pts) and n > 2 and g.get("cierra", True):
        e = PE.EASE["out"](PE.clamp((lf - n * cada + 1) / float(cada)))
        p0, p1 = pts[-1], pts[0]
        L.linea(p0, (p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e), grueso, 1)
    for q in range(n):
        vq = lf - q * cada
        e = _rebote((vq + 1) / 7.0, 2.0)
        L.punto(pts[q], .02 * u * max(.05, e), 1, fino * 1.4)
        (LA if q == act else L).punto(pts[q], (.0095 if q == act else .0068) * u, 1)
        o = PE.clamp(vq / 12.0)
        if o < 1:                                             # onda al fijarse
            L.punto(pts[q], (.02 + .05 * o) * u, .6 * (1 - o), fino)
    L.pega(frame, col, .6)
    LA.pega(frame, ac, .3, .5)
    px = g.get("letra", .036 if v else .03) * u
    puestas = [(p[0] - .02 * u, p[1] - .02 * u, .04 * u, .04 * u) for p in pts[:n]]
    for q in range(n):
        vq = lf - q * cada
        if vq < 1 or not (0 <= pts[q][0] <= W and 0 <= pts[q][1] <= H):
            continue
        x_, y_ = pts[q][0] / W, pts[q][1] / H
        if vq < 7:                                            # las cifras corren antes de fijarse
            r = _rng("cif", seed, q, lf)
            x_, y_ = x_ + r.uniform(-.3, .3) * (1 - vq / 7.0), y_ + r.uniform(-.3, .3) * (1 - vq / 7.0)
        t = "%.3f  %.3f" % (abs(x_), abs(y_))
        w, h = _mide(t, px)
        x, y = _acomoda(puestas, w, h, pts[q][0], pts[q][1], .03 * u, W, H, (id(g), q))
        puestas.append((x, y, w, h))
        if q == act:
            _etiqueta(frame, t, px, x, y, "#ffffff" if sum(ac) < 520 else "#101010", tuple(int(c) for c in ac), .95)
        else:
            _etiqueta(frame, t, px, x, y, col, al=.62)
    if g.get("rotulo"):
        x0, y0, x1, y1 = _area(W, H)
        pt = _cabe(g["rotulo"], px * 1.25, "mono", -0.02, (x1 - x0) * .9)
        _etiqueta(frame, "%s  %02d/%02d" % (g["rotulo"], n, len(pts)), pt, x0, y0, col, al=.6)
    nd = g.get("neg_dura", 2)
    for a in g.get("negativos", []):                          # golpes de 1–2 cuadros en negativo quemado
        if a <= lf < a + nd:
            inv = cv2.bitwise_not(frame)
            g3 = cv2.cvtColor(cv2.cvtColor(inv, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            frame[:] = cv2.convertScaleAbs(cv2.addWeighted(inv, .35, g3, .65, 0), alpha=1.45, beta=-95)


# ----------------------------------------------------------------------------- diagramas sobre la toma
def hd_diagrama(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _area(W, H)
    fondo = g.get("fondo", "oscuro")
    quem = fondo == "quemado"
    col = _col(g, "color", "#16130f" if quem else "#ffffff")
    ac = _col(g, "acento", "#e0321f" if quem else "#ffc83d")
    e0 = PE.EASE["out"](PE.clamp((lf + 1) / 8.0))
    cx, cy = g.get("x", .5) * W, g.get("y", .45) * H
    rad = g.get("radio", .22) * u
    if quem:                                                  # el plano se quema a papel claro y queda solo la forma
        gr = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (0, 0), .0012 * u)
        gr = cv2.convertScaleAbs(gr, alpha=1.5, beta=62)
        p = np.float32(PE.hex2bgr(g.get("papel", "#f6f2ea"))) / 255.0
        frame[:] = cv2.addWeighted(frame, 1 - e0, cv2.merge([cv2.convertScaleAbs(gr, alpha=float(c)) for c in p]), e0, 0)
    elif fondo != "ninguno":
        _apaga(frame, g.get("apaga", .3) * e0, "#bdbdbd", .5)
        _velo(frame, cx, cy, rad * 2.0, rad * 1.8, .4 * e0)
    gm, gf = max(2, g.get("grosor", .0034) * u), max(1, .0017 * u)
    fig = g.get("figuras", ["circulo", "ejes", "triangulo", "angulo", "circulo2", "formula"])
    cada = max(1, g.get("cada", 8))
    L, LA = _Lienzo(W, H), _Lienzo(W, H)
    textos = []
    sh = .85 if quem else 1.0

    def traza(pts, e, g_, al=1.0):
        """Línea que avanza con una punta de color delante, como un compás."""
        pts = np.asarray(pts, float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        s = d[-1] * e
        j = int(np.searchsorted(d, s, "right"))
        ult = np.array([np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])])
        L.poli(np.vstack([pts[:j], ult[None]]), g_, al * sh)
        if e < .999:
            LA.punto(ult, .0085 * u, 1)

    def letra(t, x, y, al):
        textos.append((t, x, y, al, "cursiva", (.062 if h_ else .07) * u, col))
    formula = None
    for q, f in enumerate(fig):
        t = (lf - q * cada + 1) / float(cada * 1.5)
        e = PE.EASE["inout"](PE.clamp(t))
        if e <= 0:
            continue
        s = PE.clamp((t - .7) * 2)
        a = np.linspace(0, 2 * math.pi, 160)
        if f == "circulo":
            traza(np.stack([cx + np.cos(a - math.pi / 2) * rad, cy + np.sin(a - math.pi / 2) * rad], 1), e, gm)
            L.punto((cx, cy), .006 * u, s)
            for z in range(60):                               # graduación fina alrededor
                if z / 60.0 <= e:
                    w = z * math.pi / 30 - math.pi / 2
                    r2 = 1.075 if z % 5 == 0 else 1.05
                    L.linea((cx + math.cos(w) * rad * 1.03, cy + math.sin(w) * rad * 1.03), (cx + math.cos(w) * rad * r2, cy + math.sin(w) * rad * r2), gf, .6 * sh)
        elif f == "circulo2":
            traza(np.stack([cx + rad * .62 + np.cos(a) * rad * .62, cy + np.sin(a) * rad * .62], 1), e, gf * 1.3, .85)
        elif f == "ejes":
            for (xa, ya), (xb, yb) in ((((cx - rad * 1.42 * e, cy)), (cx + rad * 1.42 * e, cy)), ((cx, cy - rad * 1.3 * e), (cx, cy + rad * 1.3 * e))):
                L.punteada((xa, ya), (xb, yb), .02 * u, gf, .8 * sh, .62)
            if s > 0:
                letra("x", cx + rad * 1.42 + .022 * u, cy + .014 * u, s); letra("y", cx + .034 * u, cy - rad * 1.27, s)
        elif f == "triangulo":
            p = [(cx, cy - rad), (cx + rad * .866, cy + rad * .5), (cx - rad * .866, cy + rad * .5), (cx, cy - rad)]
            traza(np.concatenate([np.linspace(p[j], p[j + 1], 30) for j in range(3)]), e, gm)
            for j, (n_, ox, oy) in enumerate((("A", -.034, -.018), ("B", .034, .046), ("C", -.034, .046))):
                al = PE.clamp((e - j / 3.0) * 6)
                L.punto(p[j], .0085 * u, al)
                if al > 0:
                    letra(n_, p[j][0] + ox * u, p[j][1] + oy * u, al)
        elif f == "angulo":
            am = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi / 3, 60)
            LA.poli(np.stack([cx + np.cos(am) * rad * .3, cy + np.sin(am) * rad * .3], 1)[:max(2, int(60 * e))], gm, 1)
            L.linea((cx, cy), (cx + rad * .866 * e, cy + rad * .5 * e), gf * 1.3, .9 * sh)
            if s > 0:
                textos.append((g.get("angulo", "120°"), cx + rad * .665, cy - rad * .36, s, "math", (.052 if h_ else .058) * u, ac))
        elif f == "formula":
            formula = (lf - q * cada, g.get("formulas", ["a² + b² = c²", "φ = 1.618", "r = d / 2"]))
        elif f == "espiral":                                  # espiral áurea que termina en el círculo
            th = np.linspace(-4.6 * math.pi, 0, 220)
            rr = rad * np.exp(.3063 * th * .8)
            traza(np.stack([cx + np.cos(th - math.pi / 2) * rr, cy + np.sin(th - math.pi / 2) * rr], 1), e, gm, 1)
        elif f == "rect":
            p = np.float32([[cx - rad * 1.2, cy - rad * .742], [cx + rad * 1.2, cy - rad * .742], [cx + rad * 1.2, cy + rad * .742], [cx - rad * 1.2, cy + rad * .742], [cx - rad * 1.2, cy - rad * .742]])
            traza(np.concatenate([np.linspace(p[j], p[j + 1], 30) for j in range(4)]), e, gm)
            xc = cx - rad * 1.2 + rad * 1.484
            L.punteada((xc, cy - rad * .742), (xc, cy - rad * .742 + rad * 1.484 * e), .02 * u, gf, .8 * sh)
    if formula:                                               # las fórmulas en columna: al lado en horizontal, debajo en vertical
        lo, fo = formula
        pf = g.get("letra", .07 if h_ else .08) * u
        paso = pf * 1.24
        pf = min(_cabe(t, pf, "math", 0, (x1 - x0) * (.42 if h_ else .94)) for t in fo)
        paso = min(pf * 1.24, (y1 - y0) / max(1, len(fo)))
        ancho = max(_glifo(t, pf, "math", 0)[3] for t in fo)
        if h_:
            der = x1 - (cx + rad * 1.42 + .1 * u) >= ancho + .03 * u or x1 - cx >= cx - x0
            xf = min(cx + rad * 1.42 + .1 * u, x1 - ancho) if der else max(x0 + .03 * u, cx - rad * 1.42 - .1 * u - ancho)
            yf = min(max(cy - paso * (len(fo) - 1) / 2.0, y0 + _cap(pf, "math")), y1 - paso * (len(fo) - 1))
        else:
            xf = max(x0 + .03 * u, min(cx - ancho / 2.0, x1 - ancho))
            yf = min(cy + rad * 1.5 + _cap(pf, "math"), y1 - paso * (len(fo) - 1) - .01 * u)
        cf = _cap(pf, "math")
        _velo(frame, xf + ancho / 2.0, yf + paso * (len(fo) - 1) / 2.0 - cf / 2, ancho * .85, paso * len(fo) * .72, (.8 if quem else .4) * _entra(lo, 8), 255 if quem else 0)
        el = PE.EASE["out"](PE.clamp((lo + 1) / 10.0))
        LA.linea((xf - .026 * u, yf - cf * 1.1), (xf - .026 * u, yf - cf * 1.1 + (paso * (len(fo) - 1) + cf * 1.25) * el), gm, 1)
        for j, t in enumerate(fo):
            vj = lo - 2 - j * max(3, cada // 2)
            if vj >= 0:
                textos.append((t, xf + (1 - _entra(vj, 7)) * .03 * u, yf + j * paso, PE.clamp((vj + 1) / 5.0), "math*", pf, col))
    L.pega(frame, col, 0 if quem else .6)
    LA.pega(frame, ac, 0 if quem else .4, 0 if quem else .3)
    for t, x, y, al, fu, px, c in textos:
        iz = fu.endswith("*")
        fu = fu.rstrip("*")
        base = y if iz else y + _cap(px, fu) * .5 - .012 * u
        x = min(max(x, x0 * .5), W - x0 * .5)
        a, ox, oy, av = _glifo(t, px, fu, 0)                  # halo corto (tinta o papel) para que la letra no se pierda
        b = cv2.GaussianBlur(cv2.copyMakeBorder(a, 24, 24, 24, 24, cv2.BORDER_CONSTANT), (0, 0), 6 if quem else 5)
        b = cv2.convertScaleAbs(b, alpha=2.2 if quem else 1.0)
        _mete(frame, b, PE.hex2bgr(g.get("papel", "#f6f2ea")) if quem else (0, 0, 0), (x if iz else x - av / 2.0) + ox - 24, base + oy - (24 if quem else 22), (.8 if quem else .75) * al)
        _escribe(frame, t, px, fu, c, x, base, 0, al, "l" if iz else "c")


# ----------------------------------------------------------------------------- grabado y neón dibujado a mano
def hd_umbral(frame, p, i, s, R):
    """Umbral con trama: sombras a tinta plena, luces a papel y los medios resueltos con línea de buril (o punto)."""
    H, W = frame.shape[:2]
    u = PE.corto(W, H)
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    q = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    q = cv2.createCLAHE(2.2, (6, 6)).apply(q)
    q = cv2.bilateralFilter(q, 7, 28, 5)
    l = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    um = p.get("umbral", .32)
    t = np.clip((l - um * .62) / (.98 - um * .62), 0, 1) ** p.get("gamma", .8)
    trama = p.get("trama", "lineas")
    paso = p.get("paso", .0085) * u
    key = ("rej", W, H, paso)
    if key not in _PZ:
        _PZ[key] = np.mgrid[0:H, 0:W].astype(np.float32)
    yy, xx = _PZ[key]
    if trama == "plana":
        k = np.clip((t - .3) * 14 + .5, 0, 1)
    else:
        rel = cv2.GaussianBlur(cv2.resize(q, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .014 * u / 4)
        rel = cv2.resize(rel, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        if trama == "puntos":
            a = (xx + yy) / 1.414 / paso; b = (xx - yy) / 1.414 / paso
            onda = .5 + .25 * (np.cos(a * 2 * math.pi) + np.cos(b * 2 * math.pi))
        else:                                                 # la línea se dobla con el volumen, como en un billete
            f = (yy + xx * .16) / paso + rel * 7.0
            onda = np.abs((f % 1.0) * 2 - 1)
        k = np.clip((t * 1.12 - .06 - onda * .92) * paso * .55 + .5, 0, 1)
        k = np.where(t > .9, np.maximum(k, (t - .9) * 10), k)
    bor = cv2.adaptiveThreshold(cv2.GaussianBlur(q, (0, 0), 1.0), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 25, p.get("sesgo", 6) + 3)
    bor = cv2.resize(cv2.GaussianBlur(bor, (0, 0), .7), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    k = k * np.clip(bor * 1.3 - .15, 0, 1)
    vi = p.get("vineta", .55)
    d = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2
    k = k * (1 - vi * np.clip(d - .12, 0, 1)) * p.get("luz", 1.0)
    a, b = np.array(PE.hex2bgr(p.get("tinta", "#0d0c0e")), np.float32), np.array(PE.hex2bgr(p.get("papel", "#d9d2c3")), np.float32)
    return (a + (b - a) * k[..., None]).astype(np.uint8)


def _ruido_suave(r, n, nudos):
    """n valores suaves entre −1 y 1 (interpolados entre unos pocos nudos)."""
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, nudos), r.uniform(-1, 1, nudos))


def hd_neon(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    col = np.array(_col(g, "color", "#39ff88"), np.float32)
    x0, y0, x1, y1 = _area(W, H)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    w, h = g.get("ancho", .5) * min(W, (x1 - x0)), g.get("alto", .34) * u
    forma = g.get("forma", "marco")
    paso = lf // max(1, g.get("hierve", 3))                   # la línea cambia un poco cada 3 cuadros
    r, rf = _rng("neo", seed, forma, paso), _rng("neof", seed, forma)
    e = PE.EASE["inout"](PE.clamp((lf + 1) / float(max(1, g.get("traza", 12)))))
    gro = max(3.0, g.get("grosor", .011) * u)
    lay = np.zeros((H, W), np.uint8)
    puntas = []

    def trazo(pts, t0=0.0, t1=1.0, k=1.0):
        """Pincel: presión que entra y sale, grosor vivo y punta redonda. (t0, t1): tramo del tiempo total que ocupa."""
        ee = PE.clamp((e - t0) / max(1e-3, t1 - t0))
        if ee <= 0:
            return
        pts = np.asarray(pts, float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        n = max(12, int(d[-1] / (.011 * u)))
        s = np.linspace(0, 1, n)
        q = np.stack([np.interp(s * d[-1], d, pts[:, 0]), np.interp(s * d[-1], d, pts[:, 1])], 1)
        nd = max(4, int(d[-1] / (.09 * u)))
        q += np.stack([_ruido_suave(r, n, nd), _ruido_suave(r, n, nd)], 1) * .0042 * u
        pres = (.5 + .5 * np.clip(np.minimum(s * 7, (1 - s) * 5), 0, 1) ** .7) * (1 + .2 * _ruido_suave(rf, n, nd + 3) + .1 * _ruido_suave(r, n, nd * 2))
        m = max(2, int(round(n * ee)))
        for j in range(m - 1):
            cv2.line(lay, tuple(int(v) for v in np.round(q[j] * 8)), tuple(int(v) for v in np.round(q[j + 1] * 8)), 255, max(2, int(round(gro * k * pres[j]))), cv2.LINE_AA, 3)
        if ee < 1:
            puntas.append(q[m - 1])
    lin = lambda a, b, n=30: np.linspace(a, b, n)
    if forma == "marco":                                      # cuatro lados que se pasan en las esquinas, como a mano
        o = .022 * u
        c = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        c = [(a + rf.uniform(-.4, .4) * o, b + rf.uniform(-.4, .4) * o) for a, b in c]
        for q in range(4):
            a, b = np.array(c[q]), np.array(c[(q + 1) % 4])
            d = (b - a) / max(1.0, np.hypot(*(b - a)))
            t = np.linspace(0, 1, 40)[:, None]
            arco = np.sin(t * math.pi) * np.array([d[1], -d[0]]) * rf.uniform(-.012, .012) * u
            trazo((a - d * o) + (b - a + d * o * rf.uniform(1.4, 2.6)) * t + arco, q * .25, q * .25 + .25)
    elif forma == "subrayado":
        t = np.linspace(0, 1, 60)
        trazo(np.stack([cx - w / 2 + t * w, cy - np.sin(t * math.pi) * .016 * u], 1), 0, .6, 1.15)
        trazo(np.stack([cx + w * .42 - t * w * .78, cy + .038 * u - np.sin(t * math.pi) * .01 * u], 1), .62, 1, .8)
    elif forma == "circulo":
        a = np.linspace(-2.2, 2 * math.pi - 1.55, 120)
        z = np.linspace(0, 1, 120)
        trazo(np.stack([cx + np.cos(a) * w / 2 * (1.03 - z * .07), cy + np.sin(a) * h / 2 * (1.05 - z * .1)], 1))
    elif forma == "flecha":                                   # curva con lazo de muñeca y punta de dos golpes
        t = np.linspace(0, 1, 60)
        p = np.stack([cx - w / 2 + t * w, cy + h * .3 - np.sin(t * math.pi * .78) * h * .75], 1)
        trazo(p, 0, .72)
        d = p[-1] - p[-6]
        a = math.atan2(d[1], d[0])
        for q, (da, L_) in enumerate(((2.55, .085), (-2.5, .08))):
            f = p[-1] + np.array([math.cos(a + da), math.sin(a + da)]) * L_ * u
            trazo(lin(f, p[-1] + d * .02), .74 + q * .13, .86 + q * .13)
    elif forma == "tache":
        trazo(lin((cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)), 0, .48, 1.2)
        trazo(lin((cx + w / 2, cy - h / 2), (cx - w / 2, cy + h / 2)), .52, 1, 1.2)
    elif forma == "corona":
        p = [(-.5, .5), (-.56, -.3), (-.24, .1), (0, -.55), (.24, .1), (.56, -.3), (.5, .5)]
        p = [(cx + a * w, cy + b * h) for a, b in p]
        trazo(np.concatenate([lin(p[q], p[q + 1], 14) for q in range(6)]), 0, .8)
        trazo(lin((cx - w * .5, cy + h * .52), (cx + w * .52, cy + h * .5)), .8, 1)
    else:                                                     # palabra a mano: se escribe letra por letra
        t = g.get("texto", "aquí")
        fu = g.get("fuente", "mano")
        px = _cabe(t, h * 1.35, fu, .01, w * 1.04)
        ps = [_glifo(z, px, fu, .01) for z in t.split() or ["·"]]       # espacio corto entre palabras: se lee como un solo gesto
        esp = int(px * .2)
        arr, aba = max(-z[2] for z in ps), max(z[2] + z[0].shape[0] for z in ps)
        a = np.zeros((arr + aba, sum(z[0].shape[1] for z in ps) + esp * (len(ps) - 1)), np.uint8)
        x = 0
        for z in ps:
            a[arr + z[2]:arr + z[2] + z[0].shape[0], x:x + z[0].shape[1]] = z[0]
            x += z[0].shape[1] + esp
        pad = int(.02 * u)
        a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
        gh, gw = a.shape
        sw = a.max(0)                                         # borde de avance inclinado, con la pendiente de la mano
        yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
        av_ = -.1 * gw + e * gw * 1.25
        if e < 1:
            a = (a * np.clip((av_ - (xx - yy * .25)) / (.03 * u) + .5, 0, 1)).astype(np.uint8)
            puntas.append(np.array([cx - gw / 2 + min(gw - pad, max(pad, av_)), cy + math.sin(lf * 1.9) * gh * .18]))
        dn = lambda: cv2.resize(r.uniform(-1, 1, (4, max(4, int(gw / (.08 * u))))).astype(np.float32), (gw, gh), interpolation=cv2.INTER_CUBIC) * .0032 * u
        a = cv2.remap(a, xx + dn(), yy + dn(), cv2.INTER_LINEAR)
        X, Y = int(cx - gw / 2), int(cy - gh / 2)
        xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + gw), min(H, Y + gh)
        if xb > xa and yb > ya:
            lay[ya:yb, xa:xb] = a[ya - Y:yb - Y, xa - X:xb - X]
        gro = max(gro, px * .05)
        if g.get("subraya", False):
            t_ = np.linspace(0, 1, 50)
            trazo(np.stack([cx - gw * .46 + t_ * gw * .92, cy + gh * .46 - np.sin(t_ * math.pi) * .012 * u], 1), .8, 1, .9)
    quema = g.get("quema")                                    # cuadro local en que se quema a blanco
    qk = PE.clamp((lf - quema + 1) / 5.0) if quema is not None and lf >= quema else 0.0
    fl = 1 + .05 * _rng("fl", seed, lf // 2).uniform(-1, 1)
    ini = lf - g.get("traza", 12)
    if 0 <= ini < 5:                                          # al cerrarse el trazo el tubo «prende»
        fl *= (1.5, .7, 1.35, .95, 1.15)[ini]
    q4 = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    for p in puntas:
        cv2.circle(q4, (int(p[0] / 4), int(p[1] / 4)), max(2, int(gro / 4)), 255, -1, cv2.LINE_AA)
    k = 1 + 2.2 * qk
    b1 = cv2.GaussianBlur(q4, (0, 0), .009 * u / 4 * k).astype(np.float32) / 255
    b2 = cv2.GaussianBlur(q4, (0, 0), .028 * u / 4 * k).astype(np.float32) / 255
    b3 = cv2.GaussianBlur(q4, (0, 0), .085 * u / 4 * k).astype(np.float32) / 255
    L = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    osc = L(np.clip(b2 * 1.5 + b3 * 2.0, 0, 1)) * g.get("apaga", .7) * (1 - qk)   # primero se apaga lo de alrededor: sobre papel claro el brillo no se ve
    luz = L((b1 * .55 + b2 * .95 + b3 * 1.25) * fl * (1 + 1.6 * qk))
    A = (lay.astype(np.float32) / 255)[..., None]
    nuc = np.clip(cv2.GaussianBlur(lay, (0, 0), max(1.0, gro * .2)).astype(np.float32) / 255 * 2.1 - 1.02, 0, 1)[..., None]
    tubo = col * .8 + 51
    f = frame.astype(np.float32) * (1 - osc)
    f = f + col * luz
    f = f * (1 - A) + (tubo * (1 - nuc) + 255 * nuc) * A * min(1.15, .9 + .1 * fl)
    if qk > 0:                                                # el plano se sobreexpone y termina en blanco
        f = f * (1 + 1.4 * qk) + 255 * PE.EASE["in"](PE.clamp((lf - quema - 1) / 5.0))
    frame[:] = np.clip(f, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- cintillo de titular
def hd_cintillo(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    v = PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _area(W, H)
    alto = int(g.get("alto", .125 if v else .115) * u)
    pie = int(alto * .44) if g.get("pie") else 0
    sec = g.get("seccion", "ÚLTIMA HORA")
    hs = int(alto * .46) if sec else 0
    cy = g["y"] * H if g.get("y") is not None else y1 - alto / 2.0 - pie
    ya = int(min(max(cy - alto / 2.0, hs), H - alto - pie)); yb = ya + alto
    ac, fo = _col(g, "acento", "#e5281d"), np.float32(_col(g, "fondo", "#0b0b0d"))
    e = PE.EASE["out"](PE.clamp((lf + 1) / 9.0))
    xe = int(W * e)
    blanco = PE.hex2bgr(g.get("color", "#ffffff"))
    # sombra que la banda deja sobre el plano, arriba y abajo
    d = np.abs(np.arange(H, dtype=np.float32) - (ya + yb + pie) / 2.0) - (alto + pie) / 2.0
    s = 255 - (np.exp(-np.maximum(0, d) / (.045 * u)) * 95 * e).astype(np.uint8)
    frame[:] = cv2.multiply(frame, cv2.merge([np.repeat(s[:, None], W, 1)] * 3), scale=1 / 255.0)
    band = frame[ya:yb + pie, :xe]                            # vidrio oscuro: plano desenfocado + tinte con degradado
    if band.size:
        q = cv2.resize(cv2.GaussianBlur(cv2.resize(band, (max(2, xe // 8), max(2, (alto + pie) // 8)), interpolation=cv2.INTER_AREA), (0, 0), 3), (xe, alto + pie), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        t = np.linspace(.76, .9, alto + pie, dtype=np.float32)[:, None, None]
        t[alto:] = .95
        q = q * (1 - t) + (fo * 1.5 + 10) * t
        q[:max(1, int(.0018 * u))] += 34
        frame[ya:yb + pie, :xe] = np.clip(q, 0, 255).astype(np.uint8)
    # titular en serif que corre por detrás de la caja
    px = alto * .56
    fecha = g.get("fecha", "24 DIC").split()
    dos = len(fecha) == 2 and len(fecha[0]) <= 3
    if dos:                                                   # día grande y mes chico, como hoja de calendario
        pd, pm = alto * .66, max(.036 * u, alto * .3)
        fw = int(_glifo(fecha[0], pd, "sans", -0.05)[3] + _glifo(fecha[1], pm, "negrita", .02)[3] + alto * .62)
    else:
        pd = alto * .42
        fw = int(_glifo(" ".join(fecha), pd, "sans", -0.01)[3] + alto * .6)
    ef = _entra(lf - 3, 8)
    xf = int(x0)
    fu = "serif" if g.get("serif", True) else "negrita"
    a, ox, oy, av = _glifo(g["texto"], px, fu, -0.015)
    sep = alto * .9
    per = av + sep
    vel = g.get("velocidad", .0048) * u
    off = max(0, lf - g.get("espera", 14)) * vel
    ini = xf + fw + int(alto * .36)
    cap = _cap(px, fu)
    base = int(ya + (alto + cap) / 2.0)
    capa = np.zeros((alto, max(1, W - ini)), np.uint8)
    x = -(off % per)
    et = _entra(lf - 5, 10)
    while x < capa.shape[1]:
        X, Y = int(round(x + ox + (1 - et) * .1 * u)), base + oy - ya
        xa, xb_ = max(0, X), min(capa.shape[1], X + a.shape[1])
        ya_, yb_ = max(0, Y), min(alto, Y + a.shape[0])
        if xb_ > xa and yb_ > ya_:
            capa[ya_:yb_, xa:xb_] = np.maximum(capa[ya_:yb_, xa:xb_], a[ya_ - Y:yb_ - Y, xa - X:xb_ - X])
        x += per
    fin = np.clip(np.minimum((np.arange(capa.shape[1]) + (.0 if off == 0 else .0) * u) / (.05 * u) + (1 if off <= 0 else .0), (capa.shape[1] - np.arange(capa.shape[1])) / (.09 * u)), 0, 1)
    capa = (capa * fin[None] * PE.clamp((lf - 4) / 6.0)).astype(np.uint8)
    _mete(frame, capa, blanco, ini, ya)
    x = -(off % per) - sep / 2.0                              # rombo entre vuelta y vuelta
    while x < capa.shape[1]:
        if x > .02 * u and lf > 8:
            c_ = np.array([ini + x, ya + alto / 2.0])
            rr = alto * .085
            cv2.fillPoly(frame, [np.int32((c_ + np.array([(0, -rr), (rr, 0), (0, rr), (-rr, 0)])) * 8)], ac, cv2.LINE_AA, 3)
        x += per
    # caja de fecha: baja desde la banda, con luz arriba y filo abajo
    hh = alto + int(.012 * u)
    yy0 = ya - int(.006 * u) - int((1 - ef) * alto * .5)
    if lf >= 3:
        som = cv2.GaussianBlur(cv2.copyMakeBorder(np.full((hh, fw), 255, np.uint8), 30, 30, 30, 30, cv2.BORDER_CONSTANT), (0, 0), 11)
        _mete(frame, som, (0, 0, 0), xf - 24, yy0 - 24, .5 * ef)
        t = np.linspace(1.12, .82, hh, dtype=np.float32)[:, None, None]
        tex = np.clip(np.float32(ac) * t + np.linspace(14, 0, hh, dtype=np.float32)[:, None, None], 0, 255) * np.ones((1, fw, 1), np.float32)
        _mete(frame, _caja(fw, hh, .004 * u), tex.astype(np.uint8), xf, yy0, PE.clamp((lf - 2) / 3.0))
        b = yy0 + (hh + (_cap(pd, "sans"))) / 2.0
        if dos:
            x = xf + alto * .22
            x += _escribe(frame, fecha[0], pd, "sans", (255, 255, 255), x, b, -0.05, ef) + alto * .14
            _escribe(frame, fecha[1], pm, "negrita", (255, 255, 255), x, b, .02, ef)
        else:
            _escribe(frame, " ".join(fecha), pd, "sans", (255, 255, 255), xf + fw / 2.0, b, -0.01, ef, "c")
    if sec:                                                   # pestaña de sección encima de la banda
        es = _entra(lf - 6, 8)
        ps = max(.034 * u, hs * .56)
        w = int(_glifo(sec, ps, "negrita", .06)[3] + hs * .9)
        ys = int(ya - hs * es)
        if lf >= 6 and ya > ys:
            _mete(frame, np.full((ya - ys, w), 255, np.uint8), (246, 246, 246), xf + fw, ys)
            tmp = frame[ys:ya]
            punto = .8 + .2 * math.cos(lf * .5)
            _mete(tmp, _caja(hs * .2, hs * .2, hs * .1), ac, xf + fw + hs * .34, (hs - hs * .2) / 2.0, punto)
            _escribe(tmp, sec, ps, "negrita", (20, 18, 18), xf + fw + hs * .68, (hs + _cap(ps, "negrita")) / 2.0, .04)
    if pie:
        pp = _cabe(g["pie"], max(.034 * u, pie * .56), "media", 0, x1 - x0)
        _escribe(frame, g["pie"], pp, "media", blanco, x0, yb + (pie + _cap(pp, "media")) / 2.0, 0, .8 * et)
    cv2.rectangle(frame, (0, yb + pie), (xe, yb + pie + max(2, int(.005 * u))), ac, -1)


# ----------------------------------------------------------------------------- recuadro testigo
def hd_testigo(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    v = PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _area(W, H)
    w = int(g.get("ancho", .5 if not v else .56) * u)
    h = int(w * g.get("aspecto", .68))
    esq = g.get("esquina", "abajo_der")
    cx = (x1 - w / 2.0) if "der" in esq else (x0 + w / 2.0) if "izq" in esq else W / 2.0
    cy = (y1 - h / 2.0) if "abajo" in esq else (y0 + h / 2.0) if "arriba" in esq else H / 2.0
    e = _rebote((lf + 1) / 10.0, 1.2)
    fl = math.sin(lf * .07) * .0035 * u
    src = R.source(g["src"]).frame(g.get("in", 0) + lf / float(R.fps))
    k = max(w / src.shape[1], h / src.shape[0]) * (1.14 - .06 * PE.clamp(lf / 60.0))
    M = np.float32([[k, 0, w / 2.0 - k * src.shape[1] / 2], [0, k, h / 2.0 - k * src.shape[0] / 2]])
    if k < .7:                                                # reduce por área antes de encuadrar, para que no parpadee
        z = cv2.resize(src, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        ox, oy = max(0, (z.shape[1] - w) // 2), max(0, (z.shape[0] - h) // 2)
        rec = cv2.resize(z[oy:oy + h, ox:ox + w], (w, h))
    else:
        rec = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    # fuga de luz: dos manchas que se mueven y laten, en pantalla (no lavan los negros)
    lat = .5 + .5 * math.sin(lf * g.get("late", .35))
    yy, xx = np.mgrid[0:h // 4 + 1, 0:w // 4 + 1].astype(np.float32) * 4
    xx, yy = xx / w, yy / h
    c1, c2 = np.float32(_col(g, "fuga", "#ff7a2f")), np.float32(_col(g, "fuga2", "#ffd27a"))
    m1 = np.exp(-(((xx + .04 - .1 * lat) / .3) ** 2 + ((yy - .35 - .18 * math.sin(lf * .11)) / .75) ** 2)) * (.3 + .5 * lat)
    m2 = np.exp(-(((xx - .03) / .12) ** 2 + ((yy - .55 + .2 * math.sin(lf * .09)) / .5) ** 2)) * (.15 + .6 * lat ** 2)
    m3 = np.exp(-(((xx - 1.03) / .13) ** 2 + ((yy - .2) / .5) ** 2)) * .4 * (1 - lat)
    fuga = cv2.resize(m1[..., None] * c1 + (m2 + m3)[..., None] * c2, (w, h), interpolation=cv2.INTER_LINEAR)
    rec = 255 - (255 - rec.astype(np.float32)) * (1 - np.clip(fuga, 0, 255) / 255.0)
    rad = g.get("radio", .034) * u
    m = _caja(w, h, rad)
    t = np.linspace(1, .35, h, dtype=np.float32)[:, None]     # filo claro, más vivo arriba
    fi = cv2.subtract(m, _caja_dentro(w, h, rad, max(2, .0032 * u))).astype(np.float32) / 255 * t * g.get("filo", .85)
    rec = np.clip(rec * (1 - fi[..., None]) + 255 * fi[..., None], 0, 255).astype(np.uint8)
    ap = g.get("apaga", .28) * PE.clamp((lf + 1) / 10.0)      # el plano grande cede un poco
    if ap:
        frame[:] = cv2.convertScaleAbs(frame, alpha=1 - ap)
    s = .72 + .28 * e
    ww, hh = max(2, int(w * s)), max(2, int(h * s))
    if s != 1:
        rec, m = cv2.resize(rec, (ww, hh), interpolation=cv2.INTER_LINEAR), cv2.resize(m, (ww, hh), interpolation=cv2.INTER_LINEAR)
    al = PE.clamp((lf + 1) / 4.0)
    X, Y = cx - ww / 2.0, cy - hh / 2.0 + fl
    p = int(.07 * u)
    sm = cv2.copyMakeBorder(cv2.resize(m, (ww // 4 + 1, hh // 4 + 1), interpolation=cv2.INTER_AREA), p // 4, p // 4, p // 4, p // 4, cv2.BORDER_CONSTANT)
    for sg, dy, a_ in ((.02, .022, .6), (.005, .006, .4)):
        b = cv2.resize(cv2.GaussianBlur(sm, (0, 0), sg * u / 4), None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR)
        _mete(frame, b, (0, 0, 0), X - p // 4 * 4, Y - p // 4 * 4 + dy * u, a_ * al)
    _mete(frame, m, rec, X, Y, al)
    if g.get("rotulo") and lf >= 5:                           # rótulo dentro de la ventana, con punto rojo que late
        er = _entra(lf - 5, 7)
        px = _cabe(g["rotulo"], g.get("letra", .036 if v else .032) * u, "negrita", .03, w * .72)
        cap = _cap(px, "negrita")
        hp = int(cap + px * .95)
        wp = int(_glifo(g["rotulo"], px, "negrita", .03)[3] + hp * 1.15)
        xp, yp = X + .022 * u, Y + .022 * u
        _mete(frame, _caja(max(hp, wp * er), hp, hp / 2.0), (14, 13, 12), xp, yp, .72 * er)
        cv2.circle(frame, (int((xp + hp * .5) * 8), int((yp + hp / 2.0) * 8)), int(hp * .15 * 8), tuple(int(c * (.75 + .25 * math.cos(lf * .4))) for c in (52, 58, 245)), -1, cv2.LINE_AA, 3)
        _escribe(frame, g["rotulo"], px, "negrita", (255, 255, 255), xp + hp * .82, yp + (hp + cap) / 2.0, .03, PE.clamp((lf - 7) / 5.0))


def _caja_dentro(w, h, rad, g_):
    m = np.zeros((h, w), np.uint8)
    o = int(round(g_))
    c = _caja(w - 2 * o, h - 2 * o, max(1.0, rad - o))
    m[o:o + c.shape[0], o:o + c.shape[1]] = c
    return m


# ----------------------------------------------------------------------------- ráfaga de titulares
def _hoja(s, n, k, W, H, R):
    """Una plana de periódico: papel, cabecera, titular y columnas de texto real; se dibuja una vez y se guarda."""
    tit = s["titulares"]
    key = ("hoja", k, n, W, H, tuple(tit), str(s.get("resalta")))
    if key in _PZ:
        return _PZ[key]
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    r = _rng("tit", k, n)
    x0, y0, x1, y1 = _area(W, H)
    papel = np.float32([(214, 229, 238), (205, 222, 233), (222, 233, 239), (196, 214, 226)][r.randint(4)])
    fib = _rng("fibra", n % 3)
    ru = cv2.GaussianBlur(fib.standard_normal((H // 2, W // 2)).astype(np.float32), (0, 0), .9) * 11
    ru += cv2.resize(fib.standard_normal((9, 9)).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_CUBIC) * 4.5
    ru = cv2.resize(ru, (W, H), interpolation=cv2.INTER_LINEAR)
    f = papel + ru[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dob = W * r.uniform(.3, .7) if not v else H * r.uniform(.35, .65)   # doblez de la plana
    d = ((xx if not v else yy) - dob) / (.05 * u)
    f *= (1 - .1 * np.exp(-np.maximum(0, d) * 1.2) * (d > 0) + .035 * np.exp(-np.maximum(0, -d) * 1.5) * (d <= 0))[..., None]
    tinta = np.zeros((H, W), np.uint8)                        # toda la impresión negra va en una sola plancha
    roja = np.zeros((H, W), np.uint8)

    def imp(capa, t, px, fu, x, base, tr=-0.02, al=1.0):
        a, ox, oy, av = _glifo(t, px, fu, tr)
        X, Y = int(x + ox), int(base + oy)
        xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + a.shape[1]), min(H, Y + a.shape[0])
        if xb > xa and yb > ya:
            capa[ya:yb, xa:xb] = np.maximum(capa[ya:yb, xa:xb], (a[ya - Y:yb - Y, xa - X:xb - X] * al).astype(np.uint8))
        return av
    m = (W * .1, W * .9) if not v else (W * .085, W * .915)
    ancho = m[1] - m[0]
    fuente = ["serif", "bodoni", "serif", "condensada"][r.randint(4)]
    tr = -0.02 if fuente != "condensada" else 0.0
    px = r.uniform(.15, .185) * u * (1.0 if fuente != "condensada" else 1.15)
    ws = tit[n].split()
    for _ in range(30):                                       # el titular manda: hasta 3 (h) o 5 (v) renglones a todo el ancho
        lin, cur = [], ""
        for w in ws:
            if cur and _glifo(cur + " " + w, px, fuente, tr)[3] > ancho:
                lin.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lin.append(cur)
        if len(lin) <= (5 if v else 3) and max(_glifo(l, px, fuente, tr)[3] for l in lin) <= ancho:
            break
        px *= .95
    cap = _cap(px, fuente)
    paso = px * (1.04 if fuente != "condensada" else 1.12)
    ht = cap + paso * (len(lin) - 1)
    top = (H * .4 if not v else H * .42) - ht / 2.0 + r.uniform(-.05, .05) * H
    med = s.get("medios", ["EL DIARIO", "LA GACETA", "CRÓNICA", "EL MATUTINO"])
    pc = .05 * u                                              # cabecera: medio en rojo, fecha a la derecha y filete doble
    yb = top - .075 * u
    imp(roja, med[r.randint(len(med))], pc, "sans", m[0], yb, .02)
    t = s.get("fecha", "EDICIÓN DE LA MAÑANA")
    pf = .032 * u
    imp(tinta, t, pf, "negrita", m[1] - _glifo(t, pf, "negrita", .06)[3], yb, .06, .85)
    cv2.rectangle(tinta, (int(m[0]), int(yb + .018 * u)), (int(m[1]), int(yb + .018 * u + .0055 * u)), 240, -1)
    cv2.rectangle(tinta, (int(m[0]), int(yb + .03 * u)), (int(m[1]), int(yb + .03 * u + max(1, .0015 * u))), 220, -1)
    marca = np.zeros((H, W), np.uint8)
    res = [w.lower().strip(".,") for w in (s.get("resalta") or [])] if not isinstance(s.get("resalta"), str) else [s["resalta"].lower()]
    for j, l in enumerate(lin):
        x, base = m[0], top + cap + j * paso
        for w in l.split():
            av = imp(tinta, w, px, fuente, x, base, tr)
            if w.lower().strip(".,") in res:                  # marcatextos con borde irregular
                xa, xb = x - .012 * u, x + av + .01 * u
                p = [(xa, base - cap * 1.12 + r.uniform(-4, 4)), (xb, base - cap * 1.08 + r.uniform(-4, 4)), (xb + .006 * u, base + cap * .16), (xa - .006 * u, base + cap * .2)]
                cv2.fillPoly(marca, [np.int32(p)], 255, cv2.LINE_AA)
            x += av + _glifo("a a", px, fuente, tr)[3] - 2 * _glifo("a", px, fuente, tr)[3]
    yt = top + ht + .075 * u                                  # cuerpo: columnas con palabras de los propios titulares
    ncol = 2 if v else 4
    sep = .03 * u
    cw = (ancho - sep * (ncol - 1)) / ncol
    bolsa = " ".join(tit).lower().split()
    pb = .029 * u
    foto_col = r.randint(ncol) if s.get("fotos") else -1
    for c in range(ncol):
        xc = m[0] + c * (cw + sep)
        y = yt
        if c == foto_col:                                     # foto en trama de punto
            fo = s["fotos"][(n + k) % len(s["fotos"])]
            im = R.source(fo).frame(.4 + .25 * n)
            hf, wf = int(cw * (.72 if v else .82)), int(cw)
            z = max(wf / im.shape[1], hf / im.shape[0])
            im = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
            im = im[(im.shape[0] - hf) // 2:, (im.shape[1] - wf) // 2:][:hf, :wf]
            gr = cv2.createCLAHE(2.0, (4, 4)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)).astype(np.float32) / 255
            y2, x2 = np.mgrid[0:gr.shape[0], 0:gr.shape[1]].astype(np.float32)
            pt = .0062 * u
            on = .5 + .25 * (np.cos((x2 + y2) / 1.414 / pt * 2 * math.pi) + np.cos((x2 - y2) / 1.414 / pt * 2 * math.pi))
            ho = (np.clip((on - gr * 1.05) * 3.2 + .5, 0, 1) * 235).astype(np.uint8)
            Y, X = int(y - pb * .7), int(xc)
            ya, yb_ = max(0, Y), min(H, Y + ho.shape[0])
            xb_ = min(W, X + ho.shape[1])
            if yb_ > ya:
                tinta[ya:yb_, X:xb_] = ho[ya - Y:yb_ - Y, :xb_ - X]
            y += hf + pb * .6
        while y < H + pb:
            x = xc
            while x < xc + cw - pb:
                w = bolsa[r.randint(len(bolsa))]
                av = _glifo(w, pb, "serif", 0)[3]
                if x + av > xc + cw:
                    break
                imp(tinta, w, pb, "serif", x, y, 0, .78)
                x += av + pb * .32
            y += pb * 1.36
        if c < ncol - 1:
            cv2.line(tinta, (int(xc + cw + sep / 2), int(yt - pb)), (int(xc + cw + sep / 2), H), 110, 1)
    kt = tinta.astype(np.float32) / 255 * np.clip(.93 - np.maximum(0, ru) * .012, 0, 1)      # la tinta no tapa toda la fibra
    if marca.any():
        km = (cv2.GaussianBlur(marca, (0, 0), 1.2).astype(np.float32) / 255 * .9)[..., None]
        f = f * (1 - km) + f * (np.float32(_col(s, "acento", "#ffd62e")) / 255.0) * km
    f = f * (1 - kt[..., None]) + np.float32((26, 22, 22)) * kt[..., None]
    kr = roja.astype(np.float32)[..., None] / 255 * .92
    f = f * (1 - kr) + np.float32((32, 30, 186)) * kr
    f *= (1.03 - .2 * np.clip(((xx / W - .5) ** 2 + (yy / H - .45) ** 2) * 1.7, 0, 1))[..., None]
    _PZ[key] = (np.clip(f, 0, 255).astype(np.uint8), r.uniform(-3.5, 3.5), r.uniform(1.04, 1.09), r.uniform(-.008, .008), r.uniform(-.015, .015))
    return _PZ[key]


def hd_titulares(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _area(W, H)
    cada = max(1, s.get("cada", 2))
    n = (i // cada) % len(s["titulares"])
    hoja, ang, esc, dx, dy = _hoja(s, n, k, W, H, R)
    q = (i % cada) / float(cada)
    M = cv2.getRotationMatrix2D((W / 2, H * .42), ang + q * .3, esc + .012 * q + .0012 * i)   # empuje corto dentro de cada golpe
    M[0, 2] += dx * W; M[1, 2] += dy * H
    f = cv2.warpAffine(hoja, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    d = s.get("desfase", .006) * u * (1.4 if i % cada == 0 else .7)    # desfase de color, más fuerte en el cuadro del golpe
    b, g_, r_ = cv2.split(f)
    T = lambda c, a: cv2.warpAffine(c, np.float32([[1, 0, a], [0, 1, a * .15]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    f = cv2.merge([T(b, d), g_, T(r_, -d)])
    if s.get("sub"):                                          # subtítulo quieto: lo único que no se mueve en la ráfaga
        h_ = PE.fmt(W, H) == "h"
        px = s.get("alto_sub", .078 if h_ else .082) * u
        ls = [s["sub"]]
        mx = (x1 - x0) * .92
        while max(_glifo(l, px, "negrita", -0.04)[3] for l in ls) > mx:       # largo: dos o tres renglones antes que letra chica
            ws, m_ = s["sub"].split(), len(ls) + 1
            if m_ > min(3, len(ws)):
                px *= .94
                continue
            tot, ls, cur = len(s["sub"]) / float(m_), [], ""
            for w in ws:
                if cur and len(cur) + len(w) / 2.0 > tot and len(ls) < m_ - 1:
                    ls.append(cur); cur = w
                else:
                    cur = (cur + " " + w).strip()
            ls.append(cur)
        cap = _cap(px, "negrita")
        w, h = int(max(_glifo(l, px, "negrita", -0.04)[3] for l in ls) + px * .95), int(cap + px * 1.2 * (len(ls) - 1) + px * .95)
        e = _rebote((i + 1) / 7.0, 1.3)
        cy = y1 - h / 2.0
        X, Y = W / 2.0 - w / 2.0, cy - h / 2.0 + (1 - e) * .04 * u
        p = int(.06 * u)
        sm = cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(_caja(w, h, .012 * u), (max(1, w // 4), max(1, h // 4))), p // 4, p // 4, p // 4, p // 4, cv2.BORDER_CONSTANT), (0, 0), .018 * u / 4)
        _mete(f, cv2.resize(sm, None, fx=4, fy=4), (0, 0, 0), X - p, Y - p + .014 * u, .6)
        _mete(f, _caja(w, h, .012 * u), (16, 14, 14), X, Y, PE.clamp((i + 1) / 3.0))
        for q_, l in enumerate(ls):
            _escribe(f, l, px, "negrita", (255, 255, 255), W / 2.0, Y + px * .475 + cap + q_ * px * 1.2, -0.04, 1, "c")
    return f


SHOTS = {"hd_titulares": hd_titulares}
GFX = {"hd_vigilancia": hd_vigilancia, "hd_rastreo": hd_rastreo, "hd_diagrama": hd_diagrama, "hd_neon": hd_neon, "hd_cintillo": hd_cintillo, "hd_testigo": hd_testigo}
TRANS = {}
POST = {"hd_umbral": hd_umbral}
