"""tp_ · tinta, partículas y tipografía (referencia: reel DdwyJtRKnIk, 18 fps, blanco y negro + un rojo).

Escenas (SHOTS):
  tp_enjambre     foto B/N de grano duro + enjambre de partículas en vórtice + garabato fino + texto que se escribe
  tp_tinta        blanco: fantasma punteado, brochazos de tinta seca que crecen y revelan una segunda foto + texto a máquina
  tp_disolucion   foto oscura que se derrite (desplazamiento líquido) hacia otra + texto blanco ondulado
  tp_collage      bloque editorial sobre blanco: sans negrita + serif/cursiva + fotos incrustadas, por golpes
  tp_papel        fotos sobre papel arrugado en negro o blanco + rejilla de palabra roja
  tp_garabato     garabato de tiza que se dibuja solo (fondo liso o foto)
  tp_cruz         forma roja recortada (cruz) que tiembla sobre foto oscura + texto serif a máquina
  tp_texto_curvo  frase serif gigante con tira de miniaturas: entra recta, se dobla, cierra en anillo, gira y se deshace
Gráficos (GFX): tp_garabato, tp_maquina.   Transición (TRANS): tp_liquido.
Todo en uint8 + OpenCV. Las rutas de imagen son relativas al EDL.
"""
import os, math
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador

ROJO = "#ae1935"           # carmesí medido en el garabato de tiza; palabra roja pura: #f80007; cruz: #c36c60
BLANCO = "#fdf9fc"         # blanco del original (253,249,252): apenas rosado
_cache = {}

FUENTES = {"sans": "Inter-Regular", "sans_m": "Inter-Medium", "sans_b": "Inter-Bold",
           "serif": "LibreCaslonText-var.ttf", "serif_i": "LibreCaslonText-Italic-var.ttf",
           "script": "GreatVibes-Regular.ttf", "mano": "CoveredByYourGrace.ttf"}

def _fuente(nombre):
    f = FUENTES.get(nombre, nombre)
    if str(f).lower().endswith((".ttf", ".otf")) and not os.path.isabs(f):
        f = os.path.join(PE.FONTS, f)
    return f

def _txt(texto, px, fuente="sans", color="#000000", tracking=-0.01):
    return PE.text_rgba(texto, int(px), weight=_fuente(fuente), color=color, tracking=tracking)

# ----------------------------------------------------------------------------- vista (9:16 y 1:1)
# Las escenas se midieron en 16:9. En otro formato cada escena se dibuja en su lienzo 16:9 virtual (mismas coordenadas
# del EDL) y el cuadro real es una «vista» de ese lienzo:
#   foto   (enjambre, tinta, disolución, cruz, garabato con src): el lienzo cubre el cuadro (como la foto en cover) y se
#          ve su franja central; lo anclado a la foto sigue en su sitio. Los textos a máquina NO van en el lienzo:
#          x, y son fracción del cuadro real y el tamaño fracción del lado corto (y se reducen si no caben).
#   banda  (collage, papel, texto curvo, garabato sin src): se ve un ancho `a` del lienzo (más abierto) y, si no llena
#          el alto, queda como banda centrada en el área segura sobre el color de fondo.
# "vista": {"a": ancho visible (0–1), "cx": centro x en el lienzo, "cy": centro y (foto), "y": centro de la banda en el cuadro}
_V = {}
_VISTA_A = {"tp_collage": .78, "tp_papel": .5625, "tp_texto_curvo": .5625, "tp_garabato": .5625}

class _RV(object):
    """El render visto con el tamaño del lienzo virtual."""
    def __init__(self, R, W, H):
        self._R, self.W, self.H = R, W, H
    def __getattr__(self, n):
        return getattr(self._R, n)

def _con_vista(nombre, fn, foto):
    def esc(R, s, i, k):
        W, H = R.W, R.H
        if PE.fmt(W, H) == "h":
            return fn(R, s, i, k)
        v = s.get("vista") or {}
        cubre = (W / float(H)) / (16 / 9.0)                      # ancho visible si el lienzo cubre el cuadro
        es_foto = foto if nombre != "tp_garabato" else bool(s.get("src"))
        a = v.get("a", cubre if es_foto else max(cubre, _VISTA_A.get(nombre, .5625)))
        Wd = int(round(W / a)) // 2 * 2
        Hd = int(round(Wd * 9 / 16.0)) // 2 * 2
        if a <= cubre + 1e-6:
            Hd = max(Hd, H)
        x0 = int(min(max(v.get("cx", .5) * Wd - W / 2.0, 0), Wd - W))
        y0 = int(min(max(v.get("cy", .5) * Hd - H / 2.0, 0), max(Hd - H, 0)))
        _V.update(x0=x0, y0=y0, W=W, H=H, U=PE.corto(W, H), foto=es_foto and Hd >= H)
        try:
            c = fn(_RV(R, Wd, Hd), s, i, k)
        finally:
            _V.clear()
        if Hd >= H:
            return np.ascontiguousarray(c[y0:y0 + H, x0:x0 + W])
        f = np.empty((H, W, 3), np.uint8)
        f[:] = c[0, 0]                                           # la banda flota sobre el color de fondo de la escena
        seg = PE.area_segura(W, H)
        yb = int(min(max(v.get("y", (seg[1] + seg[3]) / 2) * H - Hd / 2.0, 0), H - Hd))
        f[yb:yb + Hd] = c[:, x0:x0 + W]
        return f
    return esc

def _texto_en_cuadro(t, W, H, defecto=.045):
    """(px, x, y, límite derecho) de un texto. En 16:9: fracciones del cuadro. Con vista de foto: fracciones del cuadro REAL
    (no del lienzo) y tamaño sobre el lado corto. GFX fuera de 16:9: tamaño sobre el lado corto."""
    if _V.get("foto"):
        return (t.get("size", defecto) * _V["U"], _V["x0"] + t.get("x", .5) * _V["W"], _V["y0"] + t.get("y", .5) * _V["H"],
                _V["x0"] + PE.area_segura(_V["W"], _V["H"])[2] * _V["W"])
    if not _V and PE.fmt(W, H) != "h":
        return t.get("size", defecto) * PE.corto(W, H), t.get("x", .5) * W, t.get("y", .5) * H, PE.area_segura(W, H)[2] * W
    return t.get("size", defecto) * H, t.get("x", .5) * W, t.get("y", .5) * H, None

def _kf(v, p):
    return v[0] + (v[1] - v[0]) * p if isinstance(v, (list, tuple)) else v

def _ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def _img(R, ruta, W, H, gris=False):
    """Imagen recortada a W×H (cover), en caché."""
    key = ("img", ruta, W, H, gris)
    if key not in _cache:
        p = ruta if os.path.isabs(ruta) else os.path.join(R.base, ruta)
        im = cv2.imread(p)
        if im is None:
            raise SystemExit("tp_: no encuentro " + p)
        h, w = im.shape[:2]
        sc = max(W / w, H / h)
        im = cv2.resize(im, (int(math.ceil(w * sc)), int(math.ceil(h * sc))), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
        im = im[y0:y0 + H, x0:x0 + W]
        _cache[key] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) if gris else im
    return _cache[key]

def _ruido(H, W, j, fino=1):
    """Ruido blanco uint8 (8 variantes en caché; fino=2 → grano de 2 px)."""
    key = ("ruido", H, W, fino)
    if key not in _cache:
        rng = np.random.default_rng(11)
        l = []
        for _ in range(8):
            n = rng.integers(0, 256, (H // fino + 1, W // fino + 1), dtype=np.uint8)
            if fino > 1:
                n = cv2.resize(n, None, fx=fino, fy=fino, interpolation=cv2.INTER_LINEAR)
            l.append(np.ascontiguousarray(n[:H, :W]))
        _cache[key] = l
    return _cache[key][j % 8]

def _fbm(H, W, seed, cx, cy=None):
    """Ruido suave uint8 con celdas de cx×cy px (en caché)."""
    cy = cy or cx
    key = ("fbm", H, W, seed, cx, cy)
    if key not in _cache:
        rng = np.random.default_rng(seed)
        n = rng.integers(0, 256, (max(H // cy, 2) + 2, max(W // cx, 2) + 2), dtype=np.uint8)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
        _cache[key] = cv2.normalize(n, None, 0, 255, cv2.NORM_MINMAX)
    return _cache[key]

def _rejilla(H, W):
    key = ("grid", H, W)
    if key not in _cache:
        xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        _cache[key] = (xx, yy)
    return _cache[key]

def _desplaza(img, ax, ay, seed, celda=(40, 40), borde=cv2.BORDER_REFLECT_101, bval=0):
    """Desplazamiento líquido: mueve cada pixel según dos campos de ruido suave (ax, ay en px)."""
    if abs(ax) < .5 and abs(ay) < .5:
        return img
    H, W = img.shape[:2]
    xx, yy = _rejilla(H, W)
    key = ("dmap", H, W, seed, celda)
    if key not in _cache:
        nx = (_fbm(H, W, seed, celda[0], celda[1]).astype(np.float32) - 128) / 128
        ny = (_fbm(H, W, seed + 1, celda[0], celda[1]).astype(np.float32) - 128) / 128
        _cache[key] = (nx, ny)
    nx, ny = _cache[key]
    return cv2.remap(img, xx + nx * ax, yy + ny * ay, cv2.INTER_LINEAR, borderMode=borde, borderValue=bval)

def _pega(dst, rgba, x, y, ancla="lt", rot=0.0, alpha=1.0, escala=1.0):
    """Pega BGRA en (x, y) px. ancla: lt (esquina sup. izq.), c (centro), lb (izq. sobre línea base aprox.)."""
    if escala != 1.0:
        rgba = cv2.resize(rgba, None, fx=escala, fy=escala, interpolation=cv2.INTER_AREA if escala < 1 else cv2.INTER_LINEAR)
    if rot:
        h, w = rgba.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, 1)
        c, s_ = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(h * s_ + w * c) + 2, int(h * c + w * s_) + 2
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        rgba = cv2.warpAffine(rgba, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    h, w = rgba.shape[:2]
    if ancla == "c":
        x, y = x - w / 2, y - h / 2
    x0, y0 = int(round(x)), int(round(y))
    H, W = dst.shape[:2]
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xb <= xa or yb <= ya:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = src[..., 3:4].astype(np.uint16)
    if alpha != 1.0:
        a = (a * alpha).astype(np.uint16)
    roi = dst[ya:yb, xa:xb].astype(np.uint16)
    dst[ya:yb, xa:xb] = ((roi * (255 - a) + src[..., :3].astype(np.uint16) * a + 127) // 255).astype(np.uint8)

def _grano(g, cant, j, fino=2):
    """Grano duro: suma ruido (cant 1.0 ≈ ±128)."""
    n = _ruido(g.shape[0], g.shape[1], j, fino)
    if g.ndim == 3:
        n = cv2.merge([n, n, n])
    return cv2.addWeighted(g, 1, n, cant, -128 * cant)

def _maquina(f, t, i, W, H):
    """Texto a máquina: t = {text, x, y, size, font, color, start, cps, cursor, alpha, blur, ancla, rot}."""
    li = i - t.get("start", 0)
    if li < 0:
        return
    texto = t["text"]
    n = min(len(texto), int(li * t.get("cps", 1.0)) + 1)
    px, x, y, lim = _texto_en_cuadro(t, W, H)
    if lim is not None:                                          # fuera de 16:9: el renglón completo debe caber
        an = _txt(texto, px, t.get("font", "sans"), "#000000", t.get("tracking", -0.01)).shape[1]
        disp = (lim - x) if t.get("ancla", "l") != "c" else 2 * min(lim - x, x - (lim - .86 * (_V.get("W") or W)))
        if an > disp > 0:
            px *= disp / float(an)
    s = texto[:n]
    if t.get("cursor") and (n < len(texto) or (li // 3) % 2 == 0):
        s += " |"
    im = _txt(s, px, t.get("font", "sans"), t.get("color", "#000000"), t.get("tracking", -0.01))
    if t.get("blur"):
        im = cv2.GaussianBlur(im, (0, 0), t["blur"] * (H if lim is None else px / t.get("size", .045)))
    if t.get("ancla", "l") == "c":
        full = _txt(texto, px, t.get("font", "sans"), t.get("color", "#000000"), t.get("tracking", -0.01))
        x -= full.shape[1] / 2
    _pega(f, im, x, y - im.shape[0] / 2, rot=t.get("rot", 0), alpha=t.get("alpha", 1.0))

# ----------------------------------------------------------------------------- garabatos
def _ruta(g, W, H):
    """Trayectoria del garabato en px. g: tipo (espiral | lazo | seis | puntos), cx, cy, r (fracción del ancho), vueltas, rot."""
    tipo = g.get("tipo", "espiral")
    cx, cy, r = g.get("cx", .5) * W, g.get("cy", .5) * H, g.get("r", .2) * W
    n = g.get("n", 420)
    q = np.linspace(0, 1, n)
    if tipo == "puntos":
        pts = np.float32(g["pts"]) * [W, H]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        t = q * d[-1]
        return np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1)
    if tipo == "lazo":        # sube desde abajo a la izquierda y cierra dos óvalos (cuadros 181–197 del original)
        n1 = n // 4
        t = np.linspace(0, 1, n1)[:, None]
        p0, p1, p2 = np.float32([0, .98 * H]), np.float32([cx - 1.25 * r, cy - .9 * r]), np.float32([cx, cy - .78 * r])
        a = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2
        qq = np.linspace(0, 1, n - n1)
        ang = -math.pi / 2 + qq * 2 * math.pi * g.get("vueltas", 2.0)
        rr = r * (1 - .32 * qq)
        b = np.stack([cx + rr * 1.15 * np.cos(ang), cy + rr * .78 * np.sin(ang) + .1 * r * qq], 1)
        return np.vstack([a, b]).astype(np.float32)
    v = g.get("vueltas", 2.5 if tipo == "espiral" else 1.25)
    a0 = math.radians(g.get("rot", -100 if tipo == "seis" else 200))
    ang = a0 - q * 2 * math.pi * v * g.get("sentido", 1)
    rr = r * (1 - g.get("cierre", .72 if tipo == "espiral" else .38) * q)
    return np.stack([cx + rr * np.cos(ang), cy + rr * g.get("achate", .8) * np.sin(ang)], 1).astype(np.float32)

def _tiza(f, pts, color, grosor, seed, dens=3, punta=None):
    """Garabato de tiza: rayitas en zigzag alrededor de la trayectoria (banda de `grosor` px)."""
    if len(pts) < 2:
        return
    rng = np.random.default_rng(seed)
    base = np.float32(PE.hex2bgr(color))
    d = np.diff(pts, axis=0)
    L = np.hypot(d[:, 0], d[:, 1]) + 1e-6
    nx, ny = -d[:, 1] / L, d[:, 0] / L
    for j in range(len(d)):
        gro = grosor * (0.55 + 0.45 * math.sin(j * .09 + seed)) * (min(1, (len(d) - j) / 6) if punta else 1)
        for _ in range(dens):
            u1, u2 = rng.uniform(-1, 1, 2)
            t1, t2 = rng.uniform(-1.2, 1.2, 2)
            a = (pts[j, 0] + nx[j] * u1 * gro + d[j, 0] * t1, pts[j, 1] + ny[j] * u1 * gro + d[j, 1] * t1)
            b = (pts[j + 1, 0] + nx[j] * u2 * gro + d[j, 0] * t2, pts[j + 1, 1] + ny[j] * u2 * gro + d[j, 1] * t2)
            k = rng.uniform(.55, 1.3)
            col = base * k + (np.float32([70, 60, 60]) if rng.random() < .1 else 0)
            cv2.line(f, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), tuple(float(min(c, 255)) for c in col),
                     int(rng.integers(1, 4)), cv2.LINE_AA)

def _garabato(f, g, lf, W, H, seed=0):
    """Dibuja un garabato que crece. g: tipo…, estilo (tiza | linea), color, grosor (fracción del alto),
    start, frames (cuadros que tarda en dibujarse), tiembla_desde (cuadro local en que se deshace)."""
    li = lf - g.get("start", 0)
    if li < 0:
        return
    pts = _ruta(g, W, H)
    p = min(1.0, (li + 1) / max(g.get("frames", 17), 1))
    n = max(2, int(len(pts) * p))
    pts = pts[:n]
    col = g.get("color", ROJO)
    gro = g.get("grosor", .016) * H
    if g.get("estilo", "tiza") == "tiza":
        _tiza(f, pts, col, gro, g.get("seed", seed) + 7, g.get("dens", 6), punta=p < 1)
    else:
        td = g.get("tiembla_desde")
        th = max(1, int(gro))
        if td is not None and li >= td:                       # el trazo se arruga y adelgaza antes de irse
            rng = np.random.default_rng(li + 5)
            k = (li - td + 1)
            pts = pts + cv2.GaussianBlur(rng.normal(0, 1, pts.shape).astype(np.float32), (1, 9), 0) * 14 * k
            th = max(1, th - 2 * k)
        cv2.polylines(f, [pts.astype(np.int32).reshape(-1, 1, 2)], False, PE.hex2bgr(col), th, cv2.LINE_AA)

def gfx_garabato(frame, g, lf, W, H, seed, R):
    _garabato(frame, g, lf, W, H, seed)

def gfx_maquina(frame, g, lf, W, H, seed, R):
    _maquina(frame, dict(g, start=0), lf, W, H)

def tp_garabato(R, s, i, k):
    W, H = R.W, R.H
    if s.get("src"):
        f = _img(R, s["src"], W, H).copy()
        if s.get("bn", True):
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            c = s.get("contraste", 1.25)
            g = _grano(cv2.convertScaleAbs(g, alpha=c, beta=-(c - 1) * 110), s.get("grano", .25), i + k)
            f = cv2.merge([g, g, g])
    else:
        f = np.full((H, W, 3), PE.hex2bgr(s.get("color", "#000000")), np.uint8)
    for g in s.get("garabatos", [s.get("garabato", {})]):
        _garabato(f, g, i, W, H, k)
    return f

# ----------------------------------------------------------------------------- 1 · enjambre de partículas
def _enjambre(f, e, i, dur, W, H, M=None):
    """Partículas negras alargadas: nacen en el emisor (la cabeza) y se ordenan en anillos de un vórtice que se cierra.
    e: n, emisor [x,y], centro [[x0,y0],[x1,y1]], r (fracción del ancho), giro (rad/cuadro), color, seed."""
    n = e.get("n", 1800)
    key = ("enj", n, e.get("seed", 1), dur)
    if key not in _cache:
        rng = np.random.default_rng(e.get("seed", 1))
        _cache[key] = dict(a0=rng.uniform(0, 2 * math.pi, n), banda=rng.choice([.42, .68, 1.0], n, p=[.3, .37, .33]) + rng.normal(0, .09, n),
                           nace=rng.uniform(-30, dur * .6, n), jit=rng.normal(0, 1, (n, 2)), tam=rng.uniform(.6, 1.5, n),
                           vida=rng.uniform(30, 70, n), fase=rng.uniform(0, 6.28, n))
    c = _cache[key]
    p = i / max(dur - 1, 1)
    em = np.float32(e.get("emisor", [.6, .42])) * [W, H]
    if M is not None:
        em = M[:, :2] @ em + M[:, 2]
    cen = e.get("centro", [[.45, .30], [.33, .38]])
    C = (np.float32(cen[0]) * (1 - p) + np.float32(cen[1]) * p) * [W, H]
    r = e.get("r", .2) * W * (1 - e.get("cierra", .28) * p)
    w = e.get("giro", .085)
    col = PE.hex2bgr(e.get("color", "#050505"))
    def pos(edad):
        q = np.clip(edad / e.get("viaje", 22.0), 0, 1)
        q = q * q * (3 - 2 * q)
        th = c["a0"] + w * edad / np.maximum(c["banda"], .3)
        rb = r * c["banda"] * (1 + .06 * np.sin(c["fase"] + edad * .2))
        ring = np.stack([C[0] + rb * np.cos(th), C[1] + rb * .8 * np.sin(th)], 1)
        ini = em + c["jit"] * [.018 * W, .02 * H]
        ring = ring + c["jit"][:, ::-1] * .012 * W
        return ini * (1 - q[:, None]) + ring * q[:, None]
    edad = i - c["nace"]
    viva = (edad > 0) & (edad < c["vida"])
    P1, P0 = pos(edad), pos(edad - 1)
    ang = np.degrees(np.arctan2(P1[:, 1] - P0[:, 1], P1[:, 0] - P0[:, 0]))
    esc = H / 1080
    for j in np.nonzero(viva)[0]:
        t = c["tam"][j]
        fin = min(1.0, (c["vida"][j] - edad[j]) / 8)
        cv2.ellipse(f, (int(P1[j, 0]), int(P1[j, 1])), (max(1, int(6.5 * t * esc * fin)), max(1, int(2.6 * t * esc * fin))),
                    float(ang[j]), 0, 360, col, -1, cv2.LINE_AA)
    return C

def tp_enjambre(R, s, i, k):
    W, H = R.W, R.H
    dur = s["dur"]
    p = i / max(dur - 1, 1)
    g = _img(R, s["src"], W, H, gris=True)
    cam = s.get("camara", {})
    z = _kf(cam.get("s", [1.0, 1.15]), p)
    M = np.float32([[z, 0, W / 2 * (1 - z) + _kf(cam.get("x", [0, 0]), p) * W], [0, z, H / 2 * (1 - z) + _kf(cam.get("y", [0, 0]), p) * H]])
    g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    c = s.get("contraste", 1.5)
    g = cv2.convertScaleAbs(g, alpha=c, beta=-(c - 1) * s.get("pivote", 120))
    g = _grano(g, s.get("grano", .75), i)                        # grano duro de 2 px, distinto en cada cuadro
    g = cv2.convertScaleAbs(g, alpha=1.3, beta=-34)
    f = cv2.merge([g, g, g])
    f = cv2.multiply(f, np.full_like(f, PE.hex2bgr(s.get("tinte", "#fff6fb"))), scale=1 / 255)
    for t in s.get("textos", []):
        _maquina(f, t, i, W, H)
    C = _enjambre(f, s.get("enjambre", {}), i, dur, W, H, M)
    gb = s.get("garabato")
    if gb:
        gb = dict(gb, cx=C[0] / W, cy=C[1] / H)                 # el garabato viaja con el centro del vórtice
        _garabato(f, gb, i, W, H, k)
    return f

# ----------------------------------------------------------------------------- 2 · tinta
def _mascara_trazos(trazos, i, W, H, seed):
    """Máscara uint8 (media resolución) de brochazos que crecen. trazo: pts [[x,y]…], w (fracción del ancho), start, frames."""
    h2, w2 = H // 2, W // 2
    m = np.zeros((h2, w2), np.uint8)
    frente = np.zeros((h2, w2), np.uint8)
    for t in trazos:
        li = i - t.get("start", 0)
        if li < 0:
            continue
        p = min(1.0, (li + 1) / max(t.get("frames", 16), 1))
        pts = _ruta({"tipo": "puntos", "pts": t["pts"], "n": 80}, w2, h2)
        pts = cv2.GaussianBlur(pts.reshape(-1, 1, 2), (1, 21), 0).reshape(-1, 2)      # suaviza la polilínea
        n = max(2, int(len(pts) * p))
        th = max(2, int(t.get("w", .07) * w2))
        cv2.polylines(m, [pts[:n].astype(np.int32).reshape(-1, 1, 2)], False, 255, th, cv2.LINE_8)
        if p < 1:
            cv2.circle(frente, tuple(pts[n - 1].astype(int)), int(th * 1.1), 255, -1)
    return m, frente

def tp_tinta(R, s, i, k):
    W, H = R.W, R.H
    v = np.full((H, W), 255, np.uint8)                           # valor: 255 = papel, 0 = tinta
    rn = _ruido(H, W, i, 1)
    # fantasma punteado de la foto anterior (silueta que se deshace en puntos)
    if s.get("fantasma"):
        key = ("fant", s["fantasma"], W, H)
        if key not in _cache:
            a = _img(R, s["fantasma"], W, H, gris=True)
            d = cv2.convertScaleAbs(cv2.subtract(np.full_like(a, s.get("fantasma_umbral", 95)), a), alpha=3.0)
            _cache[key] = cv2.GaussianBlur(d, (0, 0), 14)
        dens = _kf(s.get("fantasma_dens", [.62, .30]), min(1, i / max(s["dur"] - 1, 1)))
        d = cv2.convertScaleAbs(_cache[key], alpha=dens)
        v[rn < d] = 40
    # brochazos
    m, frente = _mascara_trazos(s.get("trazos", []), i, W, H, k)
    mb = cv2.GaussianBlur(m, (0, 0), 5)
    borde = _fbm(H // 2, W // 2, 5, 5)                            # ruido de 5 px (media res.) = filo dentado
    tinta = (mb.astype(np.int16) + (borde.astype(np.int16) - 128) * .75) > 128
    seco = _fbm(H // 2, W // 2, 9, 3, 12)                         # vetas de pincel seco
    fr = cv2.GaussianBlur(frente, (0, 0), 12)
    tinta &= ~((seco.astype(np.int16) + fr.astype(np.int16) * .45) > 236)
    tinta = cv2.resize(tinta.astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR) > 110
    # la tinta revela una segunda foto: lo más oscuro en mancha sólida, lo demás en punteado
    if s.get("revela"):
        key = ("rev", s["revela"], W, H)
        if key not in _cache:
            b = _img(R, s["revela"], W, H, gris=True)
            loc = cv2.GaussianBlur(b, (0, 0), .035 * W)          # rasgos = lo que es más oscuro que su entorno
            d = cv2.convertScaleAbs(cv2.subtract(loc, b), alpha=s.get("revela_ganancia", 5.0), beta=55)
            _cache[key] = cv2.GaussianBlur(d, (0, 0), 2.5)
        osc = _cache[key]
        zona = cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 22), alpha=4.0), (W, H))
        rv = cv2.multiply(osc, zona, scale=1 / 255)
        if s.get("revela_mascara"):                               # limita la foto a un óvalo [cx, cy, rx, ry]
            key2 = ("revm", tuple(s["revela_mascara"]), W, H)
            if key2 not in _cache:
                e = np.zeros((H, W), np.uint8)
                cx_, cy_, rx_, ry_ = s["revela_mascara"]
                cv2.ellipse(e, (int(cx_ * W), int(cy_ * H)), (int(rx_ * W), int(ry_ * H)), 0, 0, 360, 255, -1)
                _cache[key2] = cv2.GaussianBlur(e, (0, 0), .05 * W)
            rv = cv2.multiply(rv, _cache[key2], scale=1 / 255)
        v[rn < cv2.convertScaleAbs(rv, alpha=s.get("punteado", .8))] = 25
        b2 = cv2.resize(borde, (W, H), interpolation=cv2.INTER_LINEAR)
        v[(rv.astype(np.int16) + (b2.astype(np.int16) - 128) * .5) > s.get("umbral_mancha", 125)] = 0
    v[tinta] = 0
    if s.get("grano_total"):                                      # variante con grano en todo el cuadro (cuadros 443–467)
        v[rn < int(255 * s["grano_total"])] = 30
    f = cv2.merge([v, v, v])
    f = cv2.multiply(f, np.full_like(f, PE.hex2bgr(s.get("papel", BLANCO))), scale=1 / 255)
    for t in s.get("textos", []):
        _maquina(f, t, i, W, H)
    return f

# ----------------------------------------------------------------------------- 3 · disolución líquida
def tr_liquido(A, B, i, n, p, seed):
    """Transición: A se derrite (desplazamiento que crece) mientras entra B."""
    q = (i + 1) / (n + 1)
    amp = p.get("px", 90) * q
    A2 = _desplaza(A, amp * .6, amp, 31, (22, 70))
    return cv2.addWeighted(A2, 1 - q, B, q, 0)

def tp_disolucion(R, s, i, k):
    W, H = R.W, R.H
    n = s.get("frames", 22)                                      # cuadros que tarda en asentarse
    p = _ss(i / max(n, 1))
    amp = s.get("px", 150) * H / 1080
    a = _img(R, s["a"], W, H, gris=True)
    key = ("disB", s["b"], s.get("relleno"), W, H)
    if key not in _cache:
        b = _img(R, s["b"], W, H, gris=True)
        if s.get("relleno"):                                     # silueta de b rellena con otra foto (nubes), fondo oscurecido
            m = cv2.GaussianBlur((b < s.get("silueta_umbral", 70)).astype(np.uint8) * 255, (0, 0), 3)
            r_ = cv2.convertScaleAbs(_img(R, s["relleno"], W, H, gris=True), alpha=1.5, beta=-40)
            inv = cv2.bitwise_not(m)
            b = cv2.add(cv2.multiply(r_, m, scale=1 / 255), cv2.multiply(cv2.convertScaleAbs(b, alpha=s.get("fondo_b", .5)), inv, scale=1 / 255))
        _cache[key] = b
    b = _cache[key]
    fa = _desplaza(a, amp * .25 * (0.3 + p), amp * (0.3 + p), 21, (14, 80))
    fb = _desplaza(b, amp * .25 * (1 - p), amp * (1 - p), 23, (14, 80))
    g = cv2.addWeighted(fa, 1 - p, fb, p, 0)
    c = s.get("contraste", 1.15)
    g = cv2.convertScaleAbs(g, alpha=c * s.get("ganancia", .62), beta=s.get("nivel", -6))
    g = _grano(g, s.get("grano", .07), i)
    f = cv2.merge([g, g, g])
    for t in s.get("textos", []):
        key = ("distx", t["text"], W, H, t.get("size"))
        if key not in _cache:
            lay = np.zeros((H, W, 4), np.uint8)
            px, tx, ty, lim = _texto_en_cuadro(t, W, H, .05)
            im = _txt(t["text"], px, t.get("font", "sans_m"), t.get("color", "#ffffff"))
            if lim is not None:
                im = PE.fit_w(im, int(.86 * (_V.get("W") or W)))
            x0, y0 = int(tx - im.shape[1] / 2), int(ty - im.shape[0] / 2)
            lay[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = im
            _cache[key] = lay
        q = 1 - _ss((i - t.get("start", 0)) / max(t.get("frames", 22), 1))      # ondulación que decae
        if i >= t.get("start", 0):
            lay = _desplaza(_cache[key], 26 * q, 34 * q, 40 + i // 2, (60, 18), cv2.BORDER_CONSTANT) if q > .02 else _cache[key]
            _pega(f, lay, 0, 0)
    return f

# ----------------------------------------------------------------------------- 4 · bloque collage
def _foto_item(R, it, W, H):
    key = ("citem", it["src"], it.get("w"), it.get("h"), W, H, it.get("bn"))
    if key not in _cache:
        w, h = int(it["w"] * W), int(it.get("h", it["w"] * W / H * .62) * H)
        im = _img(R, it["src"], w, h).copy()
        if it.get("bn"):
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            im = cv2.merge([g, g, g])
        _cache[key] = np.dstack([im, np.full((h, w), 255, np.uint8)])
    return _cache[key]

def tp_collage(R, s, i, k):
    """items: {t: txt|img|linea, start, …}. txt: text, font, size, x, y (esquina sup. izq. del texto), color, rot.
    img: src, x, y, w, h, sesgo (cuadros que entra inclinada). linea: de [x,y], a [x,y], frames, largo.
    bloque: s [a,b] escala, rot (grados), cx, cy. tinta_out: true = penúltimo cuadro teñido, último en blanco."""
    W, H = R.W, R.H
    dur = s["dur"]
    papel = PE.hex2bgr(s.get("papel", BLANCO))
    acento = s.get("acento", "#f80007")
    f = np.full((H, W, 3), papel, np.uint8)
    out = s.get("tinta_out") and i >= dur - 2
    if out and i == dur - 1:
        return f
    for it in s["items"]:
        li = i - it.get("start", 0)
        if li < 0 or (it.get("dur") and li >= it["dur"]):
            continue
        t = it.get("t", "txt")
        if t == "txt":
            col = it.get("color", "#000000")
            if out:
                col = "#e6e0d4" if it.get("font", "sans_b") == "sans_b" else "#d9d2cc"
            im = _txt(it["text"], it.get("size", .08) * H, it.get("font", "sans_b"), acento if col == "acento" else col,
                      it.get("tracking", -0.035 if it.get("font", "sans_b") == "sans_b" else 0))
            if out:                                              # mancha roja que se come parte de las letras
                im = im.copy()
                nz = _fbm(im.shape[0], im.shape[1], 3 + len(it["text"]), 46) > 150
                im[..., :3][nz] = PE.hex2bgr(s.get("tinta_color", ROJO))
            _pega(f, im, it["x"] * W, it["y"] * H, rot=it.get("rot", 0))
        elif t == "img":
            im = _foto_item(R, it, W, H)
            if out:
                g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY)
                lut = PE.build_lut([[0, s.get("tinta_color", ROJO)], [1, "#fde9ea"]])
                im = np.dstack([cv2.LUT(cv2.merge([g, g, g]), lut) if lut.ndim == 3 else lut[g], im[..., 3]])
            sg = it.get("sesgo", 0)
            if sg and li < sg:                                   # entra como paralelogramo y se endereza
                h, w = im.shape[:2]
                sh = .55 * (1 - li / sg)
                Ms = np.float32([[1, -sh, sh * h], [0, .7 + .3 * li / sg, 0]])
                im = cv2.warpAffine(im, Ms, (int(w + sh * h), h), borderValue=(0, 0, 0, 0))
            _pega(f, im, it["x"] * W, it["y"] * H, rot=it.get("rot", 0))
        elif t == "linea":                                       # rayita negra que cruza el cuadro
            q = li / max(it.get("frames", 6) - 1, 1)
            if q <= 1:
                a, b = np.float32(it["de"]), np.float32(it["a"])
                c = (a + (b - a) * q) * [W, H]
                d = (b - a) * [W, H]
                d = d / (np.hypot(*d) + 1e-6) * it.get("largo", .022) * W
                cv2.line(f, tuple((c - d).astype(int)), tuple((c + d).astype(int)), PE.hex2bgr(s.get("tinta_color", ROJO) if out else it.get("color", "#000000")),
                         max(1, int(.002 * H)), cv2.LINE_AA)
    bl = s.get("bloque", {})
    p = i / max(dur - 1, 1)
    z, rot = _kf(bl.get("s", [1.0, 1.05]), p), _kf(bl.get("rot", 0), p)
    if z != 1 or rot or bl.get("x"):
        M = cv2.getRotationMatrix2D((bl.get("cx", .5) * W, bl.get("cy", .55) * H), -rot, z)
        M[0, 2] += _kf(bl.get("x", 0), p) * W
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=papel)
    for it in s.get("encima", []):                               # texto fuera del bloque (palabra roja grande)
        if i >= it.get("start", 0) and not out:
            im = _txt(it["text"], it.get("size", .1) * H, it.get("font", "sans"), acento if it.get("color", "acento") == "acento" else it["color"],
                      it.get("tracking", -0.02))
            _pega(f, im, it["x"] * W, it["y"] * H, rot=it.get("rot", 0))
    return f

# ----------------------------------------------------------------------------- 5 · papel arrugado
def _papel(R, it, W, H, seed):
    """Foto montada en una hoja y arrugada: pliegues facetados + sombra + borde ondulado. Devuelve BGRA."""
    key = ("papel", it["src"], it.get("w"), seed, W, H)
    if key in _cache:
        return _cache[key]
    rng = np.random.default_rng(seed)
    w = int(it.get("w", .2) * W)
    h = int(w * it.get("ar", 1.05))
    hoja = np.full((h, w, 3), 232, np.uint8)
    m = int(w * it.get("margen", .14))
    g = _img(R, it["src"], w - 2 * m, h - 2 * m, gris=True)
    g = cv2.convertScaleAbs(g, alpha=1.2, beta=-10)
    hoja[m:h - m, m:w - m] = cv2.merge([g, g, g])
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    alt = np.zeros((h, w), np.float32)
    for _ in range(it.get("pliegues", 7)):                      # pliegues rectos al azar → relieve facetado
        a = rng.uniform(0, math.pi)
        per = rng.uniform(.28, .8) * w
        t = (xx * math.cos(a) + yy * math.sin(a)) / per + rng.uniform(0, 1)
        alt += rng.uniform(.5, 1.0) * np.abs((t % 1) * 2 - 1) * per
    gx, gy = cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3)
    luz = np.clip(1 + (gx * .7 + gy * .7) * it.get("relieve", .013), .45, 1.25)
    hoja = np.clip(hoja.astype(np.float32) * luz[..., None], 0, 255).astype(np.uint8)
    pad = int(w * .08)
    hoja = cv2.copyMakeBorder(np.dstack([hoja, np.full((h, w), 255, np.uint8)]), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    hh, ww = hoja.shape[:2]
    x2, y2 = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))
    ox = (cv2.resize(rng.normal(0, 1, (5, 5)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC)) * pad * .28
    oy = (cv2.resize(rng.normal(0, 1, (5, 5)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC)) * pad * .28
    hoja = cv2.remap(hoja, x2 + ox, y2 + oy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    _cache[key] = hoja
    return hoja

def tp_papel(R, s, i, k):
    """hojas: [{src, x, y (centro), w, rot, ar, margen}], fondo, rejilla {text, x, y, cols, rows, size, color}, seed."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#000000")), np.uint8)
    rj = s.get("rejilla")
    if rj:
        im = _txt(rj["text"], rj.get("size", .075) * H, rj.get("font", "sans"), rj.get("color", "#f80007"), 0.01)
        for c in range(rj.get("cols", 2)):
            for r in range(rj.get("rows", 5)):
                al = (0.35 + 0.65 * c / max(rj.get("cols", 2) - 1, 1)) * (1 - .12 * r)
                _pega(f, im, rj.get("x", .65) * W + c * im.shape[1] * 1.04, rj.get("y", .04) * H + r * im.shape[0] * .8,
                      alpha=al, rot=rj.get("rot", 0))
    for j, it in enumerate(s.get("hojas", [])):
        _pega(f, _papel(R, it, W, H, s.get("seed", 1) * 10 + j), it.get("x", .5) * W, it.get("y", .5) * H, ancla="c", rot=it.get("rot", 0))
    return f

# ----------------------------------------------------------------------------- 6 · forma roja recortada
def tp_cruz(R, s, i, k):
    """Forma roja (cruz de dos rectángulos) con filo blanco rasgado, que salta cada `cada` cuadros, detrás del sujeto.
    cruz: cx, cy, w, h (fracciones), barra (grosor), color. frente: [cx, cy, rx, ry] óvalo del sujeto que tapa la forma."""
    W, H = R.W, R.H
    dur = s["dur"]
    p = i / max(dur - 1, 1)
    bg = _img(R, s["src"], W, H)
    z = _kf(s.get("zoom", [1.0, 1.04]), p)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    bg = cv2.warpAffine(bg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    g = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
    lut = PE.build_lut(s.get("stops", [[0, "#050305"], [.5, "#3c4446"], [1, "#b9c2c2"]]))
    f = cv2.LUT(cv2.merge([g, g, g]), lut) if lut.ndim == 3 else lut[g]
    f = np.ascontiguousarray(f)
    base = f.copy()
    c = s.get("cruz", {})
    paso = i // s.get("cada", 2)
    rng = np.random.default_rng(100 + paso)
    cx, cy = c.get("cx", .5) * W, c.get("cy", .2) * H
    bw, bh, t = c.get("w", .2) * W, c.get("h", .34) * H, c.get("barra", .055) * W
    col = PE.hex2bgr(c.get("color", "#c36c60"))
    capa = np.zeros((H, W), np.uint8)
    filo = np.zeros((H, W), np.uint8)
    jx, jy = rng.normal(0, .004 * W, 2)
    rects = [(cx - t / 2 + jx, cy - bh / 2 + jy, t, bh), (cx - bw / 2 + rng.normal(0, .006 * W), cy - bh * .18 + rng.normal(0, .004 * H), bw, t * .62)]
    for (x, y, w_, h_) in rects:
        cv2.rectangle(capa, (int(x), int(y)), (int(x + w_), int(y + h_)), 255, -1)
        cv2.rectangle(filo, (int(x + w_ - .012 * W), int(y)), (int(x + w_ + .006 * W), int(y + h_)), 255, -1)   # filo blanco a la derecha
        cv2.rectangle(filo, (int(x), int(y - .006 * H)), (int(x + w_), int(y + .006 * H)), 255, -1)
    nz = _ruido(H, W, paso, 2)
    filo = (filo > 0) & (nz > 120)
    tex = _fbm(H, W, 77, 3)                                       # textura de papel en la forma
    forma = cv2.merge([np.full((H, W), col[j], np.uint8) for j in range(3)])
    forma = cv2.addWeighted(forma, 1, cv2.merge([tex, tex, tex]), .12, -15)
    f[capa > 0] = forma[capa > 0]
    f[filo] = (245, 245, 245)
    fr = s.get("frente")
    if fr:
        key = ("frente", tuple(fr), W, H)
        if key not in _cache:
            e = np.zeros((H, W), np.uint8)
            cv2.ellipse(e, (int(fr[0] * W), int(fr[1] * H)), (int(fr[2] * W), int(fr[3] * H)), 0, 0, 360, 255, -1)
            _cache[key] = cv2.merge([cv2.GaussianBlur(e, (0, 0), 3)] * 3)
        e = cv2.warpAffine(_cache[key], M, (W, H))
        f = cv2.add(cv2.multiply(base, e, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(e), scale=1 / 255))
    f = _grano(f, s.get("grano", .06), i)
    for t_ in s.get("textos", []):
        _maquina(f, t_, i, W, H)
    return f

# ----------------------------------------------------------------------------- 7 · texto sobre curva → anillo
def _tira(R, s, W, H):
    """Tira plana: miniaturas arriba + frase serif gigante. Devuelve (img BGR, xs de cada letra, v de la línea base)."""
    key = ("tira", s["text"], s.get("size"), W, H, tuple(s.get("minis", [])))
    if key in _cache:
        return _cache[key]
    px = int(s.get("size", .33) * H)
    fnt = PE.font(_fuente(s.get("font", "serif")), px)
    asc, desc = fnt.getmetrics()
    xs, x = [], 0.0
    tr = s.get("tracking", -0.01) * px
    for ch in s["text"]:
        xs.append(x)
        x += fnt.getlength(ch) + tr
    xs.append(x)
    mh = int(s.get("mini_h", .075) * H)
    mw = int(s.get("mini_w", .125) * W)
    top = int(mh * .9)
    Ht = top + asc + desc + 8
    Wt = int(x) + 40
    tira = np.full((Ht, Wt, 3), 255, np.uint8)
    im = _txt(s["text"], px, s.get("font", "serif"), s.get("color", "#000000"), s.get("tracking", -0.01))
    _pega(tira, im, 0, top - 4)
    y_xh = top + asc - int(px * .47)                              # altura de la x: las miniaturas pisan el borde alto de las minúsculas
    minis = s.get("minis", [])
    nm = int(Wt / (mw + 4)) + 1
    for j in range(nm if minis else 0):
        g = _img(R, minis[j % len(minis)], mw, mh, gris=True)
        g = cv2.convertScaleAbs(g, alpha=1.35, beta=-25)
        if (j // len(minis)) % 2:                                 # la segunda pasada: en alto contraste (como las tomas de tinta)
            g = cv2.threshold(cv2.GaussianBlur(g, (0, 0), 2), 105, 255, cv2.THRESH_BINARY)[1]
        x0 = j * (mw + 4)
        if x0 + mw < Wt:
            tira[y_xh - mh:y_xh, x0:x0 + mw] = cv2.merge([g, g, g])
    _cache[key] = (tira, xs, top + asc, mw)
    return _cache[key]

def tp_texto_curvo(R, s, i, k):
    """La frase entra recta escribiéndose, se dobla (curvatura 0 → 1/radio), cierra en anillo, gira y se deshace.
    Tiempos (cuadros locales): escribe (cps), dobla [a, b], gira_desde, onda_desde, fin [jirones, puntos]."""
    W, H = R.W, R.H
    dur = s["dur"]
    tira, xs, vbase, mw = _tira(R, s, W, H)
    Ht, Wt = tira.shape[:2]
    cps = s.get("cps", .5)
    n = min(len(s["text"]), int(i * cps) + 1)
    u_head = xs[n]                                               # borde derecho de lo ya escrito
    t = tira.copy()
    t[:, int(u_head):] = 255
    nm = int(u_head / (mw + 4) + .6)                              # miniaturas: aparecen con el texto
    t[:vbase - 1 - int(s.get("size", .33) * H * .47) + 1, nm * (mw + 4):] = 255
    da, db = s.get("dobla", [18, 56])
    q = _ss((i - da) / max(db - da, 1))
    Rf = s.get("radio", .37) * H
    kappa = q ** 2.2 / Rf                                         # curvatura: 0 = recta
    Rr = 1.0 / max(kappa, 1e-5)
    x_head = min(s.get("x0", .30) * W + u_head, s.get("x_tope", .93) * W)
    # centro de lo visible sobre la tira: recta → la cabeza queda en x_head; anillo → sigue avanzando
    u_c = u_head - (x_head - W / 2) * (1 - q) - q * (math.pi * Rf * .9)
    yc = s.get("y", [.64, .5])
    yb = yc[0] * H * (1 - q) + (yc[1] * H + Rf) * q               # línea base: recta en y0 → fondo del anillo centrado en y1
    cx, cyc = W / 2, yb - Rr
    gd = s.get("gira_desde", 50)
    giro = math.radians(s.get("giro", 14)) * max(0, i - gd)       # el anillo gira
    inc = math.radians(s.get("inclina", -9)) * math.sin(math.pi * min(1, max(0, (i - da + 6) / (db - da + 6))))
    xx, yy = _rejilla(H, W)
    ci, si = math.cos(inc), math.sin(inc)
    ex, ey = xx - cx, yy - yb
    dx, dy = ci * ex - si * ey, si * ex + ci * ey + (yb - cyc)
    r = cv2.magnitude(dx, dy)
    phi = cv2.phase(dy, dx)                                       # atan2(dx, dy): 0 abajo, crece hacia la derecha
    phi = np.where(phi > math.pi, phi - 2 * math.pi, phi)
    phi = phi + giro
    if giro:
        phi = np.where(phi > math.pi, phi - 2 * math.pi, phi)
    mu = (u_c + Rr * phi).astype(np.float32)
    mv = (r - Rr + vbase).astype(np.float32)
    f = cv2.remap(t, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    if q < .35:
        f = PE.dir_blur(f, int(s.get("barrido", 16) * (1 - q)), 0)   # entra con barrido horizontal
    elif i >= gd:
        f = PE.rot_blur(f, s.get("giro", 14) * .7, 6) if abs(cyc - H / 2) < 2 else f
    od = s.get("onda_desde", dur - 13)
    limpio = f
    if i >= od:                                                  # se ondula y se rompe
        a = min(1.0, (i - od + 1) / 8.0)
        f = _desplaza(f, 60 * a, 80 * a, 51 + i, (90, 26), cv2.BORDER_CONSTANT, (255, 255, 255))
    fin = s.get("fin", [dur - 4, dur - 2])
    if i >= fin[0]:
        g = cv2.cvtColor(_desplaza(limpio, 14, 14, 55, (30, 30), cv2.BORDER_CONSTANT, (255, 255, 255)), cv2.COLOR_BGR2GRAY)
        osc = cv2.GaussianBlur(cv2.bitwise_not(g), (0, 0), 9)
        if i >= fin[1]:                                          # anillo de puntos finos
            v = np.full((H, W), 255, np.uint8)
            osc = cv2.GaussianBlur(cv2.bitwise_not(cv2.cvtColor(limpio, cv2.COLOR_BGR2GRAY)), (0, 0), 14)
            v[_ruido(H, W, i, 1) < cv2.convertScaleAbs(osc, alpha=.45)] = 70
        else:                                                    # jirones: umbral contra ruido dentado
            nz = _fbm(H, W, 61, 7)
            v = np.where((osc.astype(np.int16) + (nz.astype(np.int16) - 128)) > 120, g // 2 + 40, 255).astype(np.uint8)
        f = cv2.merge([v, v, v])
    return cv2.multiply(f, np.full_like(f, PE.hex2bgr(s.get("papel", BLANCO))), scale=1 / 255)

_FOTO = ("tp_enjambre", "tp_tinta", "tp_disolucion", "tp_cruz", "tp_garabato")
SHOTS = {"tp_enjambre": tp_enjambre, "tp_tinta": tp_tinta, "tp_disolucion": tp_disolucion, "tp_collage": tp_collage,
         "tp_papel": tp_papel, "tp_garabato": tp_garabato, "tp_cruz": tp_cruz, "tp_texto_curvo": tp_texto_curvo}
SHOTS = {n: _con_vista(n, fn, n in _FOTO) for n, fn in SHOTS.items()}
GFX = {"tp_garabato": gfx_garabato, "tp_maquina": gfx_maquina}
TRANS = {"tp_liquido": tr_liquido}
POST = {}
