"""cm_ · Cuaderno + mapa mental dibujado (referencia Instagram DeRmDLWoYI6, 1916x1078 a 30 fps, 11.4 s).

Escenas (SHOTS):
  cm_gancho    placa de escritorio (video/imagen) + frase serif en MAYÚSCULAS muy espaciada, UNA palabra a la vez por corte seco,
               metida ENTRE capas: detrás del lápiz/objetos cercanos (máscara) y delante del resto. Lápiz por código opcional.
  cm_hoja      hoja de papel con grano en relieve y luz rasante; mapa mental manuscrito (palabras + líneas curvas a mano).
               Cada plano es una "foto" fija del mapa en otro encuadre (x, y, ancho, giro) con una palabra más; tachados y
               garabatos encima. Opción `traza` para que la última línea y palabra se dibujen solas por longitud de arco.
  cm_dibujo    hoja en perspectiva rasante con garabato que crece en cámara rápida + lápiz y mano en silueta.
  cm_ojo       macro de un ojo (imagen) con párpado por código que se abre en 2-3 cuadros.
  cm_arrugado  cuaderno cenital con un dibujo; la hoja del mapa se arruga hasta hacerse bola, sale lanzada y lo revela.
Gráfico (GFX):
  cm_palabra   palabra serif espaciada (misma función del gancho) para la palabra final de color.

El mapa se define UNA vez en la raíz del EDL (`"cm_mapa": {...}`) y cada plano dice cuánto se ve (`hasta`, `tachadas`).
Todo en uint8 + OpenCV; lo pesado (papel, tinta de cada estado) se cachea.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
_C = {}                                   # caché general


def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _ref(W, H):
    """Tamaño de referencia de las medidas «fracción del ancho/alto» que NO deben cambiar con el formato (alto de letra,
    lápiz, pestañas): el propio cuadro en apaisado (nativo 16:9); en vertical y cuadrado, un 16:9 con el mismo lado corto."""
    if PE is None or PE.fmt(W, H) == "h":
        return W, H
    c = min(W, H)
    return c * 16 / 9.0, c


def _placa_xy(R, placa, W, H):
    """Vertical/cuadrado: la placa se recorta distinto (cubre el alto). Devuelve (fx, k): fx(x, y) lleva un punto dado en
    fracciones del cuadro 16:9 al cuadro actual, y k es cuánto más grande se ve la placa. En apaisado: identidad."""
    if PE is None or PE.fmt(W, H) == "h":
        return (lambda x, y: (x, y)), 1.0
    key = ("placa_wh", placa.get("src"))
    if key not in _C:
        try:
            sh, sw = R.source(placa["src"]).frame(0).shape[:2]
        except Exception:
            sh, sw = 9, 16
        _C[key] = (sw, sh)
    sw, sh = _C[key]
    Wn, Hn = _ref(W, H)
    sn, sv = max(Wn / sw, Hn / sh), max(W / float(sw), H / float(sh))
    k = sv / sn
    return (lambda x, y: (.5 + (x - .5) * Wn * k / W, .5 + (y - .5) * Hn * k / H)), k


def _fpath(name):
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for p in (os.path.join(FONTS, name), os.path.join(FONTS, "cm", name)):
        if os.path.exists(p):
            return p
    return os.path.join(FONTS, f"Montserrat-{name}.ttf")


def _font(name, px, wght=None):
    key = ("font", name, px, wght)
    if key not in _C:
        f = ImageFont.truetype(_fpath(name), px)
        if wght:
            try:
                axes = f.get_variation_axes()
                vals = [a.get("default", a["minimum"]) for a in axes]
                for n, a in enumerate(axes):
                    nm = a.get("name", b"")
                    nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                    if "eight" in nm or nm.lower() == "wght":
                        vals[n] = wght
                f.set_variation_by_axes(vals)
            except Exception:
                pass
        _C[key] = f
    return _C[key]


def _mezcla(a, b, m):
    """a donde m=255, b donde m=0 (m uint8 de 1 canal)."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, m3, scale=1 / 255), cv2.multiply(b, cv2.bitwise_not(m3), scale=1 / 255))


def _luz(W, H, ang=-135.0, lo=.5, hi=1.15, vig=.0):
    """Mapa de luz rasante (128 = neutro). ang: de dónde viene la luz (-135 = arriba a la izquierda)."""
    key = ("luz", W, H, ang, lo, hi, vig)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = math.radians(ang)
        d = ((xx / W - .5) * math.cos(a) + (yy / H - .5) * math.sin(a)) / .707      # +1 hacia la luz
        g = lo + (hi - lo) * np.clip(d * .5 + .5, 0, 1) ** 1.25
        if vig:
            r = np.sqrt((xx / W - .5) ** 2 + (yy / H - .5) ** 2) / .707
            g *= 1 - vig * np.clip((r - .4) / .6, 0, 1) ** 1.5
        m = np.clip(g * 128, 0, 255).astype(np.uint8)
        _C[key] = cv2.merge([m, m, m])
    return _C[key]


def _papel(w, h, color="#d6ae96", seed=7, relieve=1.0):
    """Papel de acuarela: color base + grano en relieve (luz arriba-izquierda) + fibras finas."""
    key = ("papel", w, h, color, seed, relieve)
    if key not in _C:
        rng = np.random.default_rng(seed)
        n1 = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 2.2)
        n2 = cv2.GaussianBlur(rng.normal(0, 1, (h // 4, w // 4)).astype(np.float32), (0, 0), 3)
        n2 = cv2.resize(n2, (w, h), interpolation=cv2.INTER_CUBIC)
        hgt = n1 / (n1.std() + 1e-6) + .6 * n2 / (n2.std() + 1e-6)
        emb = (np.roll(hgt, -2, 1) - np.roll(hgt, 2, 1)) + (np.roll(hgt, -2, 0) - np.roll(hgt, 2, 0))   # relieve iluminado
        emb = emb / (emb.std() + 1e-6)
        fine = rng.normal(0, 1, (h, w)).astype(np.float32)
        v = 1 + relieve * (.085 * emb + .02 * fine)
        base = np.array(_hex(color), np.float32)
        _C[key] = np.clip(v[..., None] * base, 0, 255).astype(np.uint8)
    return _C[key]


# ----------------------------------------------------------------------------- palabra serif espaciada
def palabra_rgba(text, cap_px, tracking=.42, fuente="PlayfairDisplay-var.ttf", color="#ffffff", max_w=None, wght=None):
    """BGRA de una palabra en mayúsculas con ALTO DE MAYÚSCULA = cap_px y tracking en em. Si no cabe en max_w se encoge entera."""
    key = ("pal", text, int(cap_px), tracking, fuente, color, max_w, wght)
    if key in _C:
        return _C[key]
    f100 = _font(fuente, 200, wght)
    bb = f100.getbbox("H")
    px = max(8, int(round(cap_px * 200 / max(1, bb[3] - bb[1]))))
    f = _font(fuente, px, wght)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += f.getlength(ch) + (tr if ch != " " else tr * .35)
    w = int(x - tr) + 8
    asc, desc = f.getmetrics()
    im = Image.new("L", (w + 40, asc + desc + 40), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((20 + cx, 20), ch, font=f, fill=255)
    a = np.asarray(im)
    ys, xs_ = np.nonzero(a > 8)
    a = a[max(0, ys.min() - 3):ys.max() + 4, max(0, xs_.min() - 3):xs_.max() + 4]
    if max_w and a.shape[1] > max_w:
        k = max_w / a.shape[1]
        a = cv2.resize(a, (int(a.shape[1] * k), int(a.shape[0] * k)), interpolation=cv2.INTER_AREA)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = _hex(color)
    out[..., 3] = a
    _C[key] = out
    return out


def _pega(dst, rgba, cx, cy, mask_no=None, alpha=1.0):
    """Pega BGRA centrado; mask_no (uint8, tamaño del cuadro) = zonas donde el texto NO se ve (objetos por delante)."""
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    x0, y0 = max(0, x0), max(0, y0)
    if x1 <= x0 or y1 <= y0:
        return
    src = rgba[sy:sy + y1 - y0, sx:sx + x1 - x0]
    a = src[..., 3]
    if alpha < 1:
        a = cv2.convertScaleAbs(a, alpha=alpha)
    if mask_no is not None:
        a = cv2.multiply(a, cv2.bitwise_not(mask_no[y0:y1, x0:x1]), scale=1 / 255)
    dst[y0:y1, x0:x1] = _mezcla(np.ascontiguousarray(src[..., :3]), dst[y0:y1, x0:x1], a)


def _palabra_en(frame, t, W, H, p, mask_no=None):
    rgba = palabra_rgba(t, p.get("alto", .186) * _ref(W, H)[1], p.get("tracking", .42), p.get("fuente", "PlayfairDisplay-var.ttf"),
                        p.get("color", "#ffffff"), int(p.get("ancho_max", .847) * W), p.get("wght"))
    _pega(frame, rgba, p.get("x", .497) * W, p.get("y", .473) * H, mask_no, p.get("opacity", 1.0))


def cm_palabra(frame, g, lf, W, H, seed, R):
    _palabra_en(frame, g["t"], W, H, g)


# ----------------------------------------------------------------------------- lápiz por código
def _lapiz(W, H, cx, cy, ang, largo, grosor, color="#8f5fe8", punta="#f1d9b5", desenfoque=0.0):
    """Capa BGRA de un lápiz/portaminas visto de lado, girado ang grados alrededor de (cx, cy)."""
    lay = np.zeros((H, W, 4), np.uint8)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def P(u, v):                                   # u a lo largo (-.5..+.5), v a lo ancho
        return [cx + (u * largo) * c - (v * grosor) * s, cy + (u * largo) * s + (v * grosor) * c]
    col = _hex(color)
    osc = tuple(int(v * .62) for v in col)
    body = np.array([P(-.42, -.5), P(.36, -.5), P(.36, .5), P(-.42, .5)], np.int32)
    cv2.fillPoly(lay, [body], col + (255,), cv2.LINE_AA)
    cv2.fillPoly(lay, [np.array([P(-.42, .12), P(.36, .12), P(.36, .5), P(-.42, .5)], np.int32)], osc + (255,), cv2.LINE_AA)
    cv2.fillPoly(lay, [np.array([P(.36, -.5), P(.5, 0), P(.36, .5)], np.int32)], _hex(punta) + (255,), cv2.LINE_AA)
    cv2.fillPoly(lay, [np.array([P(.46, -.14), P(.5, 0), P(.46, .14)], np.int32)], (30, 30, 34, 255), cv2.LINE_AA)
    cv2.fillPoly(lay, [np.array([P(-.5, -.42), P(-.42, -.5), P(-.42, .5), P(-.5, .42)], np.int32)], (235, 232, 240, 255), cv2.LINE_AA)
    for u in (-.1, -.06, -.02, .02):                                             # estrías de la empuñadura
        cv2.line(lay, tuple(int(v) for v in P(u, -.5)), tuple(int(v) for v in P(u, .5)), osc + (255,), max(1, int(grosor * .08)), cv2.LINE_AA)
    if desenfoque > 0:
        lay = cv2.GaussianBlur(lay, (0, 0), desenfoque)
    return lay


def _sobre(dst, lay):
    a = lay[..., 3]
    ys, xs = np.nonzero(a)
    if len(xs) == 0:
        return
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    dst[y0:y1, x0:x1] = _mezcla(np.ascontiguousarray(lay[y0:y1, x0:x1, :3]), dst[y0:y1, x0:x1], np.ascontiguousarray(a[y0:y1, x0:x1]))


# ----------------------------------------------------------------------------- 1 · gancho
def _mascara_frente(gray, p, W, H, fx=None):
    """Máscara de lo que queda DELANTE del texto. tipo 'luma': banda de brillo [lo, hi] dentro de `zona` (x0,y0,x1,y1)."""
    m = cv2.inRange(gray, int(p.get("lo", 0) * 255), int(p.get("hi", 1) * 255))
    z = p.get("zona")
    if z:
        zz = np.zeros_like(m)
        if isinstance(z[0], (list, tuple)):
            zp = [fx(q[0], q[1]) for q in z] if fx else z
            cv2.fillPoly(zz, [np.array([[q[0] * W, q[1] * H] for q in zp], np.int32)], 255)
        else:
            if fx:
                z = list(fx(z[0], z[1])) + list(fx(z[2], z[3]))
            zz[max(0, int(z[1] * H)):max(0, int(z[3] * H)), max(0, int(z[0] * W)):max(0, int(z[2] * W))] = 255
        m = cv2.bitwise_and(m, zz)
    H = _ref(W, H)[1]
    k = max(3, int(p.get("limpia", .008) * H) | 1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    if p.get("mayor", True):                                    # solo la mancha más grande (la mano)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 1:
            j = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            m = np.where(lab == j, 255, 0).astype(np.uint8)
    return cv2.GaussianBlur(m, (0, 0), p.get("suave", .003) * H)


def _mascara_mano(bgr, p, W, H):
    """Mano y pluma FILMADAS por delante del texto: piel (Cr y Cb del plano sin etalonar) + color de la pluma (`tono` [h0, h1] de OpenCV)
    y sus sombras propias. Se queda con las manchas grandes dentro de `zona` [x0, y0, x1, y1]."""
    q = 480 / float(max(W, H)); s = cv2.GaussianBlur(cv2.resize(bgr, None, fx=q, fy=q, interpolation=cv2.INTER_AREA), (0, 0), 1.2)
    y, cr, cb = cv2.split(cv2.cvtColor(s, cv2.COLOR_BGR2YCrCb)); h, sa, v = cv2.split(cv2.cvtColor(s, cv2.COLOR_BGR2HSV))
    lo = p.get("piel", [146, 25, 215])                                       # Cr mínimo, brillo mínimo y máximo
    m = np.zeros_like(y) if not lo else ((cr > lo[0]) & (y > lo[1]) & (y < lo[2]) & (sa > p.get("sat", 60))).astype(np.uint8) * 255
    t = p.get("tono")
    if t:
        m = cv2.bitwise_or(m, ((h >= t[0]) & (h <= t[1]) & (sa > 90)).astype(np.uint8) * 255)
    hh, ww = m.shape; z = p.get("zona")
    if z:
        zz = np.zeros_like(m); zz[int(z[1] * hh):int(z[3] * hh), int(z[0] * ww):int(z[2] * ww)] = 255; m = cv2.bitwise_and(m, zz)
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), cv2.MORPH_CLOSE, el, iterations=2)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for j in range(1, n):
        if st[j, cv2.CC_STAT_AREA] < p.get("min", .012) * hh * ww:
            m[lab == j] = 0
    inv = cv2.bitwise_not(m); n, lab, st, _ = cv2.connectedComponentsWithStats(inv)      # tapa huecos (uñas, brillos)
    for j in range(1, n):
        if st[j, cv2.CC_STAT_AREA] < .006 * hh * ww:
            m[lab == j] = 255
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
    return cv2.convertScaleAbs(cv2.subtract(m, 70), alpha=255 / 115.0)


def cm_gancho(R, s, i, k):
    W, H = R.W, R.H
    ii = i // s.get("cadencia", 1) * s.get("cadencia", 1)
    f = R.plate(s["placa"], ii, s["dur"])
    gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    mano = _mascara_mano(f, s["frente"], W, H) if (s.get("frente") or {}).get("tipo") == "mano" else None
    if s.get("tinte"):
        f = PE.grade(f, s["tinte"])
    if s.get("luz"):
        l = s["luz"]
        f = cv2.multiply(f, _luz(W, H, l.get("ang", -160), l.get("lo", .35), l.get("hi", 1.1), l.get("vig", .5)), scale=1 / 128)
    fx, _k = _placa_xy(R, s["placa"], W, H)
    mask = mano if mano is not None else (_mascara_frente(gray, s["frente"], W, H, None if _k == 1.0 else fx) if s.get("frente") else None)
    t, tx = None, dict(s.get("texto", {}))
    for pw in s.get("palabras", []):              # [cuadro, "PALABRA"] o [cuadro, "PALABRA", tracking_em] (el original varía 0-0.54)
        if i >= pw[0]:
            t = pw[1]
            if len(pw) > 2:
                tx["tracking"] = pw[2]
    if t:
        _palabra_en(f, t, W, H, tx, mask)
    lz = s.get("lapiz")
    if lz:                                         # lápiz por código que gira DELANTE del texto
        ang = lz.get("ang0", 15) + lz.get("vel", 10.6) * i + lz.get("vaiven", 22) * math.sin(i * .37)
        cx = (lz.get("x", .5) + .012 * math.sin(i * .21)) * W
        cy = (lz.get("y", .34) + .02 * math.sin(i * .29 + 1)) * H
        Wr, Hr = _ref(W, H)
        _sobre(f, _lapiz(W, H, cx, cy, ang, lz.get("largo", .33) * min(Wr, W * 1.2), lz.get("grosor", .024) * Hr, lz.get("color", "#8f5fe8"),
                         desenfoque=lz.get("desenfoque", 2.2)))
    return f


# ----------------------------------------------------------------------------- 2 · hoja con mapa mental
CW, CH = 3200, 2260                      # lienzo de la hoja (px); el papel va dentro con márgenes de escritorio
PX0, PY0, PX1, PY1 = 250, 150, 3060, 2110


def _lienzo(R):
    """Escritorio + papel + espiral a la izquierda (estático, cacheado)."""
    mp = R.e.get("cm_mapa", {})
    key = ("lienzo", mp.get("papel", "#d6ae96"), mp.get("mesa", "#2b1c18"), mp.get("espiral", True))
    if key in _C:
        return _C[key]
    rng = np.random.default_rng(11)
    c = np.empty((CH, CW, 3), np.uint8)
    c[:] = _hex(mp.get("mesa", "#2b1c18"))
    n = cv2.GaussianBlur(rng.normal(128, 30, (CH // 4, CW // 4)).astype(np.float32), (0, 0), 6)
    n = cv2.resize(np.clip(n, 0, 255).astype(np.uint8), (CW, CH))
    c = cv2.addWeighted(c, 1, cv2.merge([n, n, n]), .25, -32)
    sh = np.zeros((CH, CW), np.uint8)                                   # sombra del bloc (abajo-derecha)
    cv2.rectangle(sh, (PX0 + 30, PY0 + 34), (PX1 + 34, PY1 + 40), 255, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 16)
    c = cv2.multiply(c, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(sh, alpha=.75))] * 3), scale=1 / 255)
    for d, v in ((22, .78), (12, .9)):                                   # canto de hojas apiladas
        c[PY0 + d:PY1 + d, PX0 + d:PX1 + d] = np.clip(np.array(_hex(mp.get("papel", "#d6ae96"))) * v, 0, 255)
    c[PY0:PY1, PX0:PX1] = _papel(PX1 - PX0, PY1 - PY0, mp.get("papel", "#d6ae96"))
    if mp.get("espiral", True):
        for y in range(PY0 + 70, PY1 - 40, 118):
            cv2.rectangle(c, (PX0 + 34, y), (PX0 + 78, y + 44), (14, 12, 12), -1)                 # perforación
            for dy in (8, 30):
                cv2.ellipse(c, (PX0 + 6, y + dy), (70, 9), 0, 0, 360, (16, 14, 14), 7, cv2.LINE_AA)   # alambre doble
                cv2.ellipse(c, (PX0 + 2, y + dy - 3), (58, 4), 0, 200, 330, (120, 120, 126), 2, cv2.LINE_AA)
        for y in range(PY0 + 20, PY1 - 10, 22):                                                     # línea de corte punteada
            cv2.circle(c, (PX0 + 150, y), 2, (96, 110, 138), -1, cv2.LINE_AA)
    _C[key] = c
    return c


def _curva(p0, p1, curva, rng, n=48, temblor=3.0):
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32)
    d = p1 - p0
    L = float(np.hypot(*d)) + 1e-6
    nrm = np.array([-d[1], d[0]]) / L
    c1 = p0 + d * .3 + nrm * curva * L
    c2 = p0 + d * .72 + nrm * curva * L * .55
    t = np.linspace(0, 1, n, dtype=np.float32)[:, None]
    pts = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1
    w = cv2.GaussianBlur(rng.normal(0, 1, (n, 1)).astype(np.float32), (1, 9), 2.5)[:, 0] * temblor
    return pts + nrm[None] * w[:, None]


def _nodo_xy(nd):
    return PX0 + nd["x"] * (PX1 - PX0), PY0 + nd["y"] * (PY1 - PY0)


def _txt_caja(mp, nd):
    f = _font(mp.get("fuente", "ShadowsIntoLight.ttf"), int(nd.get("size", mp.get("size", .028)) * (PX1 - PX0)))
    lines = nd["t"].split("\n")
    w = max(f.getlength(l) for l in lines)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * .82)
    return f, lines, w, lh


def _tinta(R, hasta, tach, garab, parcial=None):
    """Máscara de tinta (uint8) del mapa con los nodos [0, hasta) y sus líneas. parcial=(q_linea, q_texto) dibuja a medias
    lo que llega con el último nodo (para `traza`)."""
    mp = R.e["cm_mapa"]
    key = ("tinta", hasta, tuple(tach), tuple(garab), parcial, id(mp))
    if key in _C:
        return _C[key]
    nodos = mp["nodos"][:hasta]
    im = Image.new("L", (CW, CH), 0)
    d = ImageDraw.Draw(im)
    lw = max(2, int(mp.get("grosor", .0016) * (PX1 - PX0)))
    for j, ln in enumerate(mp.get("lineas", [])):
        a, b = ln["de"], ln["a"]
        desde = ln.get("desde", max(a, b))
        if desde >= hasta:
            continue
        rng = np.random.default_rng(100 + j)
        pa, pb = np.array(_nodo_xy(mp["nodos"][a])), np.array(_nodo_xy(mp["nodos"][b]))
        v = pb - pa
        L = np.hypot(*v) + 1e-6
        g0, g1 = ln.get("g0", .16), ln.get("g1", .16)             # huecos: la línea no toca las palabras
        g0, g1 = min(.4, g0 * (PX1 - PX0) * .35 / L), min(.4, g1 * (PX1 - PX0) * .35 / L)
        pts = _curva(pa + v * g0, pb - v * g1, ln.get("curva", .22), rng)
        if parcial is not None and desde == hasta - 1:
            n = max(2, int(len(pts) * parcial[0]))
            if parcial[0] <= 0:
                continue
            pts = pts[:n]
        d.line([tuple(p) for p in pts], fill=255, width=lw, joint="curve")
    for j, nd in enumerate(nodos):
        f, lines, w, lh = _txt_caja(mp, nd)
        x, y = _nodo_xy(nd)
        ult = parcial is not None and j == hasta - 1
        tot = sum(len(l) for l in lines)
        quedan = int(round(tot * parcial[1])) if ult else tot
        for li, l in enumerate(lines):
            l2 = l[:max(0, quedan)]
            quedan -= len(l)
            yy = y - lh * len(lines) / 2 + li * lh
            xx = x - f.getlength(l) / 2 + (li * .12 * f.size if len(lines) > 1 else 0)
            d.text((xx, yy), l2, font=f, fill=255, stroke_width=mp.get("negrita", 0))
        rng = np.random.default_rng(500 + j)
        if j in tach or j in garab:                                # tachado: 1-2 rayas horizontales a mano
            for r in range(2 if j in garab else int(rng.integers(1, 3))):
                yy = y + rng.normal(0, lh * .07) + lh * .08
                x0, x1 = x - w * .62 + rng.normal(0, 8), x + w * .62 + rng.normal(0, 8)
                pts = [(x0 + (x1 - x0) * t, yy + rng.normal(0, 2.2) + (t - .5) * rng.normal(0, 10)) for t in np.linspace(0, 1, 9)]
                d.line(pts, fill=255, width=lw, joint="curve")
        if j in garab:                                             # garabato: rizo apretado encima
            n = 90
            t = np.linspace(0, 1, n)
            xs = x - w * .5 + w * t + np.sin(t * 46) * w * .035 + rng.normal(0, 3, n)
            ys = y + lh * .08 + np.cos(t * 46 + rng.uniform(0, 3)) * lh * .26 + rng.normal(0, 3, n)
            d.line(list(zip(xs, ys)), fill=255, width=lw, joint="curve")
    m = np.asarray(im)
    if len(_C) > 400:
        for kk in [q for q in _C if q[0] == "tinta"][:20]:
            _C.pop(kk)
    _C[key] = m
    return m


def _vista(R, s, tinta, W, H, cam=None):
    """Encuadra el lienzo: vista {x, y (fracción del papel), ancho (fracción del papel que cabe a lo ancho), rz}."""
    cam = cam or s.get("vista", {})
    cx = PX0 + cam.get("x", .5) * (PX1 - PX0)
    cy = PY0 + cam.get("y", .5) * (PY1 - PY0)
    sc = W / (cam.get("ancho", .4) * (PX1 - PX0))
    M = cv2.getRotationMatrix2D((cx, cy), cam.get("rz", 0), sc)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    inter = cv2.INTER_AREA if sc < .75 else cv2.INTER_LINEAR
    f = cv2.warpAffine(_lienzo(R), M, (W, H), flags=inter, borderMode=cv2.BORDER_CONSTANT,
                       borderValue=_hex(R.e.get("cm_mapa", {}).get("mesa", "#2b1c18")))
    if tinta is not None:
        t = cv2.warpAffine(tinta, M, (W, H), flags=inter)
        mp = R.e.get("cm_mapa", {})
        op = mp.get("op", .93)
        hl = cv2.subtract(np.roll(np.roll(t, 2, 0), 2, 1), t)                       # filo claro: la tinta hunde el papel
        f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(t, alpha=op))] * 3), scale=1 / 255)
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(hl, alpha=.10)] * 3))
    return f


def cm_hoja(R, s, i, k):
    W, H = R.W, R.H
    hasta = s.get("hasta", len(R.e["cm_mapa"]["nodos"]))
    tach, garab = sorted(s.get("tachadas", [])), sorted(s.get("garabatos", []))
    parcial = None
    tr = s.get("traza")                                  # [f0, f1]: la línea se traza en la 1.ª mitad y la palabra en la 2.ª
    if tr:
        p = min(1.0, max(0.0, (i - tr[0]) / max(1, tr[1] - tr[0])))
        q = round(p * 24) / 24
        parcial = (min(1.0, q / .55), max(0.0, (q - .5) / .5))
        if q >= 1:
            parcial = None
    tinta = _tinta(R, hasta, tach, garab, parcial)
    cam = dict(s.get("vista", {}))
    mv = s.get("vista_a")                                  # recorrido opcional: vista -> vista_a durante el plano (no uses "cam": esa clave es del motor)
    if mv:
        p = PE.EASE[s.get("ease", "inout")](i / max(1, s["dur"] - 1))
        for q in ("x", "y", "ancho", "rz"):
            if q in mv:
                cam[q] = cam.get(q, .5 if q in "xy" else (.4 if q == "ancho" else 0)) * (1 - p) + mv[q] * p
    f = _vista(R, s, tinta, W, H, cam)
    l = s.get("luz", {})
    return cv2.multiply(f, _luz(W, H, l.get("ang", -140), l.get("lo", .5), l.get("hi", 1.16), l.get("vig", .25)), scale=1 / 128)


# ----------------------------------------------------------------------------- 3 · dibujo en cámara rápida
def _garabato(seed, n_rizos=46):
    """Puntos (x, y en 0-1 de la hoja) de un garabato largo de rizos y nudos, en orden de dibujo."""
    key = ("garab", seed, n_rizos)
    if key not in _C:
        rng = np.random.default_rng(seed)
        pts = []
        x, y = .5, .5
        for r in range(n_rizos):
            tx, ty = rng.uniform(.08, .92), rng.uniform(.1, .9)
            rad = rng.uniform(.035, .12)
            vueltas = rng.uniform(1.2, 3.2)
            n = int(60 * vueltas)
            a0 = rng.uniform(0, 6.28)
            for q in range(n):
                t = q / n
                cx, cy = x + (tx - x) * t, y + (ty - y) * t
                a = a0 + t * vueltas * 6.283
                rr = rad * (.35 + .65 * math.sin(t * 3.1416))
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * .8))
            x, y = tx, ty
        _C[key] = np.array(pts, np.float32)
    return _C[key]


def cm_dibujo(R, s, i, k):
    W, H = R.W, R.H
    if s.get("placa"):                                        # la buena: una mano de verdad dibujando, en cámara rápida
        f = R.plate(s["placa"], i, s["dur"])
        if s.get("tinte"):
            f = PE.grade(f, s["tinte"])
        l = s.get("luz", {})
        return cv2.multiply(f, _luz(W, H, l.get("ang", 150), l.get("lo", .62), l.get("hi", 1.12), l.get("vig", .45)), scale=1 / 128)
    pts = _garabato(s.get("seed", 3))
    hw, hh = 1500, 1060
    p0, p1 = s.get("avance", [.55, .78])
    n = int(len(pts) * (p0 + (p1 - p0) * i / max(1, s["dur"] - 1)))
    st = _C.get(("dib", k))
    if st is None or st[0] > n:
        ink = np.zeros((hh, hw), np.uint8)
        st = [0, ink]
    P = (pts[st[0]:n + 1] * [hw, hh]).astype(np.int32)
    if len(P) > 1:
        cv2.polylines(st[1], [P], False, 255, 3, cv2.LINE_AA)
    st[0] = n
    _C[("dib", k)] = st
    paper = _papel(hw, hh, s.get("papel", "#d9b4a2"), 21, .7)
    sheet = cv2.multiply(paper, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(st[1], alpha=.9))] * 3), scale=1 / 255)
    key = ("dibfondo", W, H, s.get("fondo", "#120b0c"))
    if key not in _C:                                          # fondo oscuro con bultos desenfocados (juguetes del escritorio)
        bg = np.empty((H, W, 3), np.uint8)
        bg[:] = _hex(s.get("fondo", "#120b0c"))
        for (x, y, r, c) in ((.12, .12, .085, "#b5231c"), (.105, .25, .05, "#e8dccb"), (.31, .2, .04, "#d8d2c6"), (.45, .18, .03, "#3b3a40"),
                             (.6, .16, .045, "#4a403c")):
            cv2.circle(bg, (int(x * W), int(y * H)), int(r * W), _hex(c), -1, cv2.LINE_AA)
        _C[key] = cv2.GaussianBlur(bg, (0, 0), W * .008)
    f = _C[key].copy()
    q = s.get("quad", [[.02, .36], [.98, .30], [.74, 1.12], [-.42, 1.02]])          # hoja vista rasante (lejos arriba)
    dst = np.float32([[x * W, y * H] for x, y in q])
    Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [hw, 0], [hw, hh], [0, hh]]), dst)
    wp = cv2.warpPerspective(sheet, Mp, (W, H), flags=cv2.INTER_LINEAR)
    wm = cv2.warpPerspective(np.full((hh, hw), 255, np.uint8), Mp, (W, H))
    f = _mezcla(wp, f, wm)
    key = ("dibdof", W, H)
    if key not in _C:
        g = np.clip((np.linspace(0, 1, H, dtype=np.float32) - .34) / .3, 0, 1)                 # nítido abajo, suave lejos
        _C[key] = np.repeat((g * 255).astype(np.uint8)[:, None], W, 1)
    f = _mezcla(f, cv2.GaussianBlur(f, (0, 0), W * .004), _C[key])
    # en cámara rápida la mano casi no se desplaza (dif. entre cuadros 0.2-0.9): se queda en la zona y solo tiembla
    zona = pts[int(len(pts) * p0):int(len(pts) * p1) + 1].mean(axis=0)
    pt = zona * (1 - s.get("sigue", .15)) + pts[min(n, len(pts) - 1)] * s.get("sigue", .15)
    tip = cv2.perspectiveTransform(np.float32([[pt * [hw, hh]]]), Mp)[0, 0]
    rng = np.random.default_rng(1000 + i)
    Wr, Hr = _ref(W, H)
    tip = tip + rng.normal(0, Hr * s.get("temblor", .002), 2)
    ang = -52 + rng.normal(0, .7)                                                              # lápiz: punta abajo-izquierda
    L = .46 * min(Wr, W * 1.25)
    c = (tip[0] + math.cos(math.radians(ang)) * L * .5, tip[1] + math.sin(math.radians(ang)) * L * .5)
    lap = _lapiz(W, H, c[0], c[1], ang + 180, L, .03 * Hr, s.get("lapiz", "#2a2422"), punta="#c9763a", desenfoque=1.6)
    mano = np.zeros((H, W, 4), np.uint8)                                                         # mano y brazo en silueta (sombra cálida)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def Q(u, v):
        return [int(tip[0] + ca * L * u - sa * L * v), int(tip[1] + sa * L * u + ca * L * v)]
    cv2.fillPoly(mano, [np.array([Q(.2, -.1), Q(.3, -.2), Q(.62, -.26), Q(1.6, -.3), Q(1.6, .5), Q(.7, .34), Q(.34, .2), Q(.22, .08)], np.int32)],
                 _hex(s.get("piel", "#3a1c12")) + (255,), cv2.LINE_AA)
    cv2.fillPoly(mano, [np.array([Q(.17, -.05), Q(.3, -.11), Q(.42, -.06), Q(.4, .05), Q(.26, .09), Q(.18, .04)], np.int32)],
                 _hex(s.get("piel2", "#7a3f20")) + (255,), cv2.LINE_AA)
    _sobre(f, lap)
    _sobre(f, cv2.GaussianBlur(mano, (0, 0), W * .006))
    l = s.get("luz", {})
    return cv2.multiply(f, _luz(W, H, l.get("ang", 150), l.get("lo", .62), l.get("hi", 1.12), l.get("vig", .45)), scale=1 / 128)


# ----------------------------------------------------------------------------- 4 · ojo que se abre
def cm_ojo(R, s, i, k):
    W, H = R.W, R.H
    f = R.plate(s["placa"], i, s["dur"])
    if s.get("tinte"):
        f = PE.grade(f, s["tinte"])
    o = s.get("ojo", {})
    cx, cy, rx, ry = o.get("cx", .5) * W, o.get("cy", .55) * H, o.get("rx", .2) * W, o.get("ry", .12) * H
    fx, kp = _placa_xy(R, s["placa"], W, H)
    Hn = H
    if kp != 1.0:                                          # otro formato: el ojo está donde lo deja el recorte de la placa
        Wr, Hr = _ref(W, H)
        cx, cy = fx(o.get("cx", .5), o.get("cy", .55))
        cx, cy, rx, ry = cx * W, cy * H, o.get("rx", .2) * Wr * kp, o.get("ry", .12) * Hr * kp
        H = int(Hr * kp)                                   # grosores de pestaña y desenfoques, a la escala de la placa
    a0, n = s.get("abre", 9), s.get("abre_n", 3)
    p = min(1.0, max(0.0, (i - a0 + 1) / n))                   # 0 cerrado, 1 abierto
    if p < 1:
        c = -1 + 2 * p                                         # borde del párpado: de arco inferior (-1) a superior (+1)
        t = np.linspace(-1, 1, 60)
        up = [(cx + rx * 1.12 * u, cy - ry * 1.18 * math.sqrt(max(0, 1 - u * u)) - ry * .1) for u in t]
        lo = [(cx + rx * 1.12 * u, cy - c * ry * 1.05 * math.sqrt(max(0, 1 - u * u))) for u in t]
        piel = o.get("piel")
        if not piel:
            y = int(max(0, cy - ry * 1.7))
            piel = tuple(int(v) for v in np.median(f[y:y + 12, int(cx - rx * .6):int(cx + rx * .6)].reshape(-1, 3), axis=0))
        else:
            piel = _hex(piel)
        lay = np.zeros((Hn, W, 4), np.uint8)
        cv2.fillPoly(lay, [np.array(up + lo[::-1], np.int32)], piel + (255,), cv2.LINE_AA)
        tex = cv2.GaussianBlur(np.roll(f, int(ry * o.get("corre", 2.3)), 0), (0, 0), H * .004)   # piel de arriba corrida hacia abajo
        lay[..., :3] = cv2.addWeighted(tex, o.get("textura", .75), lay[..., :3], 1 - o.get("textura", .75), 0)
        sh = np.zeros((Hn, W, 4), np.uint8)                                     # pliegue y pestañas
        cv2.polylines(sh, [np.array(lo, np.int32)], False, _hex(o.get("pestana", "#1a0e0b")) + (255,), max(3, int(H * .012)), cv2.LINE_AA)
        rng = np.random.default_rng(5)
        for u in np.linspace(-.9, .9, 46):
            x0, y0 = cx + rx * 1.12 * u, cy - c * ry * 1.05 * math.sqrt(max(0, 1 - u * u))
            ln = H * (.03 + .012 * rng.random()) * (1 if c < 0 else .6)
            cv2.line(sh, (int(x0), int(y0)), (int(x0 + u * ln * .5 + rng.normal(0, 2)), int(y0 + ln * (1 if c < .2 else -1))),
                     _hex(o.get("pestana", "#1a0e0b")) + (255,), max(1, int(H * .003)), cv2.LINE_AA)
        _sobre(f, cv2.GaussianBlur(lay, (0, 0), H * .006))
        _sobre(f, cv2.GaussianBlur(sh, (0, 0), H * .0025))
    if s.get("sombra_izq"):
        H = Hn
        key = ("ojosombra", W, H, s["sombra_izq"])
        if key not in _C:
            g = np.clip((np.linspace(0, 1, W, dtype=np.float32) - s["sombra_izq"] + .12) / .2, 0.04, 1)
            if kp != 1.0:                                  # la sombra sigue pegada al mismo punto de la placa
                x0 = fx(s["sombra_izq"], .5)[0]
                g = np.clip((np.linspace(0, 1, W, dtype=np.float32) - x0) / (.2 * kp * _ref(W, H)[0] / W) + .6, 0.04, 1)
            _C[key] = cv2.merge([np.repeat((g * 255).astype(np.uint8)[None], H, 0)] * 3)
        f = cv2.multiply(f, _C[key], scale=1 / 255)
    H = Hn
    l = s.get("luz")
    if l:
        f = cv2.multiply(f, _luz(W, H, l.get("ang", 0), l.get("lo", .6), l.get("hi", 1.1), l.get("vig", .4)), scale=1 / 128)
    return f


# ----------------------------------------------------------------------------- 5 · hoja que se arruga y revela el dibujo
def _boceto(path, w, h, fuerza=.85, limpio=False):
    """Convierte una imagen en 'dibujo a lápiz' (dodge + niveles) para multiplicarla sobre el papel."""
    im = cv2.imread(path)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    k = max(w / g.shape[1], h / g.shape[0])
    g = cv2.resize(g, (int(g.shape[1] * k + .5), int(g.shape[0] * k + .5)), interpolation=cv2.INTER_AREA)
    y0, x0 = (g.shape[0] - h) // 2, (g.shape[1] - w) // 2
    g = g[y0:y0 + h, x0:x0 + w]
    inv = cv2.GaussianBlur(255 - g, (0, 0), max(2, w * .012))
    if limpio:                                               # ya es un dibujo limpio sobre blanco: solo se baja la fuerza
        return cv2.bitwise_not(cv2.convertScaleAbs(cv2.bitwise_not(g), alpha=fuerza))
    dodge = cv2.divide(g, 255 - inv, scale=256)
    tono = cv2.addWeighted(dodge, .5, cv2.createCLAHE(2.5, (8, 8)).apply(g), .5, 0)
    tono = cv2.convertScaleAbs(tono, alpha=1.7, beta=-150)
    return cv2.bitwise_not(cv2.convertScaleAbs(cv2.bitwise_not(tono), alpha=fuerza))


def _cuaderno(R, s, W, H):
    key = ("cuaderno", W, H, s.get("dibujo"), s.get("mesa", "#c98f62"), s.get("papel", "#c79a8c"))
    if key in _C:
        return _C[key]
    rng = np.random.default_rng(4)
    f = np.empty((H, W, 3), np.uint8)
    f[:] = _hex(s.get("mesa", "#c98f62"))
    n = cv2.GaussianBlur(rng.normal(128, 40, (H // 3, W // 3)).astype(np.float32), (0, 0), 5)
    n = cv2.resize(np.clip(n, 0, 255).astype(np.uint8), (W, H))
    f = cv2.addWeighted(f, 1, cv2.merge([n, n, n]), .22, -28)
    x0, y0, x1, y1 = [int(v) for v in (s.get("caja", [.105, .02, .865, .945])[0] * W, s.get("caja", [.105, .02, .865, .945])[1] * H,
                                       s.get("caja", [.105, .02, .865, .945])[2] * W, s.get("caja", [.105, .02, .865, .945])[3] * H)]
    sh = np.zeros((H, W), np.uint8)
    cv2.rectangle(sh, (x0 + 14, y0 + 18), (x1 + 26, y1 + 30), 255, -1)
    f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(cv2.GaussianBlur(sh, (0, 0), 14), alpha=.8))] * 3), scale=1 / 255)
    pap = _papel(x1 - x0, y1 - y0, s.get("papel", "#c79a8c"), 31, .32).copy()
    if s.get("dibujo"):
        p = s["dibujo"] if os.path.isabs(s["dibujo"]) else os.path.join(R.base, s["dibujo"])
        dw, dh = int((x1 - x0) * s.get("dib_w", .62)), int((y1 - y0) * s.get("dib_h", .9))
        bz = _boceto(p, dw, dh, s.get("dib_fuerza", .88), s.get("dib_limpio", False))
        m = np.zeros((dh, dw), np.uint8)                                   # viñeta ovalada: el dibujo se pierde en el papel
        cv2.ellipse(m, (dw // 2, dh // 2), (int(dw * .44), int(dh * .46)), 0, 0, 360, 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), dw * .05)
        bz = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(bz), m, scale=1 / 255))
        ox, oy = (x1 - x0 - dw) // 2 + int(.02 * (x1 - x0)), (y1 - y0 - dh) // 2
        pap[oy:oy + dh, ox:ox + dw] = cv2.multiply(pap[oy:oy + dh, ox:ox + dw], cv2.merge([bz] * 3), scale=1 / 255)
    f[y0:y1, x0:x1] = pap
    for y in range(y0 + 26, y1 - 20, int(H * .046)):                                      # espiral
        cv2.rectangle(f, (x0 + 16, y), (x0 + 30, y + 12), (18, 14, 14), -1)
        cv2.ellipse(f, (x0 + 2, y + 6), (26, 5), 0, 0, 360, (22, 18, 18), 4, cv2.LINE_AA)
        cv2.ellipse(f, (x0, y + 4), (20, 2), 0, 200, 330, (120, 118, 122), 1, cv2.LINE_AA)
    _C[key] = f
    return f


def _campo(W, H, seed):
    key = ("campo", W, H, seed)
    if key not in _C:
        rng = np.random.default_rng(seed)
        def ruido(sig):
            a = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), sig)
            return cv2.resize(a / (np.abs(a).max() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
        dx, dy = ruido(14) + .5 * ruido(5), ruido(14) + .5 * ruido(5)
        cres = np.abs(ruido(6)) + .6 * np.abs(ruido(2.5))                                    # crestas = pliegues
        cres = cres / cres.max()
        sh = cv2.Sobel(cres, cv2.CV_32F, 1, 1, ksize=3)
        sh = sh / (np.abs(sh).max() + 1e-6)
        _C[key] = (dx, dy, cres, sh)
    return _C[key]


def cm_arrugado(R, s, i, k):
    W, H = R.W, R.H
    f = _cuaderno(R, s, W, H).copy()
    a0, a1 = s.get("arruga", [0, 22])                    # la hoja se hace bola entre estos cuadros
    e0, e1 = s.get("sale", [24, 46])                     # y sale lanzada entre estos
    if i < e1:
        c = min(1.0, max(0.0, (i - a0) / max(1, a1 - a0)))
        c = s.get("arruga0", .22) + (1 - s.get("arruga0", .22)) * c * c * (3 - 2 * c)
        q = min(1.0, max(0.0, (i - e0) / max(1, e1 - e0)))
        hoja_w, hoja_h = int(W * .84), int(H * 1.0)
        key = ("arr_hoja", W, H, s.get("hasta"), tuple(s.get("tachadas", [])), tuple(s.get("garabatos", [])))
        if key not in _C:                                # la hoja del mapa completa, vista de frente
            if "cm_mapa" in R.e:
                n = s.get("hasta", len(R.e["cm_mapa"]["nodos"]))
                t = _tinta(R, n, sorted(s.get("tachadas", [])), sorted(s.get("garabatos", [])))
                anc = min(1.0, hoja_w * (PY1 - PY0) / float(hoja_h * (PX1 - PX0)))    # vertical: el papel llena el alto de la hoja
                hoja = _vista(R, s, t, hoja_w, hoja_h, {"x": .5, "y": .5, "ancho": anc})
            else:
                hoja = cv2.resize(_papel(900, 640), (hoja_w, hoja_h))
            _C[key] = hoja
        hoja = _C[key]
        dx, dy, cres, sh = _campo(hoja_w, hoja_h, 9)
        amp = c * W * .05
        yy, xx = np.mgrid[0:hoja_h, 0:hoja_w].astype(np.float32)
        arr = cv2.remap(hoja, xx + dx * amp, yy + dy * amp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        luz = np.clip(128 + c * (sh * 190 - cres * 95 - 6), 0, 255).astype(np.uint8)           # pliegues: luces y sombras
        arr = cv2.multiply(arr, cv2.merge([luz] * 3), scale=1 / 128)
        m = np.zeros((hoja_h, hoja_w), np.uint8)
        esc = 1 - max(0.0, c - .2) * .95                                 # la bola mide ~26 % de la hoja
        cv2.ellipse(m, (hoja_w // 2, hoja_h // 2), (int(hoja_w * .5 * (1 + (1 - c) * .5)), int(hoja_h * .5 * (1 + (1 - c) * .5))), 0, 0, 360, 255, -1)
        m = cv2.remap(m, xx + dx * amp * 2.2, yy + dy * amp * 2.2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        tw, th = max(8, int(hoja_w * esc * (1 - .25 * c))), max(8, int(hoja_h * esc))
        arr = cv2.resize(arr, (tw, th), interpolation=cv2.INTER_AREA)
        m = cv2.resize(m, (tw, th), interpolation=cv2.INTER_AREA)
        qe = q * q
        cx = W * (s.get("x", .47) + qe * .75) + math.sin(i * 1.3) * W * .004 * c
        cy = H * (s.get("y", .5) - .1 * c + qe * -.28)
        rot = c * 24 + qe * 160
        Mr = cv2.getRotationMatrix2D((tw / 2, th / 2), rot, 1.0)
        arr = cv2.warpAffine(arr, Mr, (tw, th), borderMode=cv2.BORDER_REFLECT_101)
        m = cv2.warpAffine(m, Mr, (tw, th))
        lay = np.zeros((H, W, 4), np.uint8)
        x0, y0 = int(cx - tw / 2), int(cy - th / 2)
        sx, sy = max(0, -x0), max(0, -y0)
        x1, y1 = min(W, x0 + tw), min(H, y0 + th)
        x0, y0 = max(0, x0), max(0, y0)
        if x1 > x0 and y1 > y0:
            lay[y0:y1, x0:x1, :3] = arr[sy:sy + y1 - y0, sx:sx + x1 - x0]
            lay[y0:y1, x0:x1, 3] = m[sy:sy + y1 - y0, sx:sx + x1 - x0]
            somb = cv2.GaussianBlur(np.roll(np.roll(lay[..., 3], int(H * .02 * (1 + c)), 0), int(W * .012 * (1 + c)), 1), (0, 0), H * .02)
            f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(somb, alpha=.55))] * 3), scale=1 / 255)
            if q > 0:
                bl = int(W * .05 * q) * 2 + 1                                                   # barrido de movimiento al salir
                lay = cv2.blur(lay, (bl, max(1, bl // 3)))
            _sobre(f, lay)
    l = s.get("luz", {})
    return cv2.multiply(f, _luz(W, H, l.get("ang", 180), l.get("lo", .5), l.get("hi", 1.1), l.get("vig", .6)), scale=1 / 128)


SHOTS = {"cm_gancho": cm_gancho, "cm_hoja": cm_hoja, "cm_dibujo": cm_dibujo, "cm_ojo": cm_ojo, "cm_arrugado": cm_arrugado}
GFX = {"cm_palabra": cm_palabra}
TRANS = {}
POST = {}
