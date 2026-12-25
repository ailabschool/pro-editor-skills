"""hf_filosofia_grabado — mini-documental de filosofía con grabados (referencia DffQDSRx4Z5, 16:9, 29.97 fps).

Escenas (SHOTS), todas dibujan el cuadro completo y se usan con "clean": true:
  hf_titulo    título serif de dos líneas sobre blanco con manchas de tinta que cambian por corte
  hf_lamina    grabado / hoja / busto convertido a grabado sobre papel blanco o crema (+ espiral áurea)
  hf_plano     foto o video a cuadro completo: looks (bn_duro, calido, sepia...), empuje a pasos, temblor,
               ventana sobre negro, etiqueta, sobreexposición, espiral áurea, grabado que se dibuja encima,
               inscripción de piedra mezclada
  hf_fuga      2 cuadros de fuga de luz (destello diagonal sobre humo gris) o humo oscuro
  hf_letras    letras griegas doradas sobre negro (por código)
  hf_emblema   grabado sepia + emblema circular blanco que parpadea y sube + subtítulo chico
  hf_logo      logotipo degradado por código sobre negro: entra grande, se asienta y parpadea al salir
  hf_liso      color liso (blanco de destello, negro)
Todo va en fracciones del cuadro (u = min(H, 1.15·W) es la unidad de tamaño). Los valores de composición (escala del título,
caja, ventana, zoom, y del subtítulo) cambian con el formato: build_edl.py --formato 16:9|9:16 los escribe para cada uno.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

PHI = (1 + 5 ** .5) / 2
BLANCO = "#fcf9fd"       # blanco del original (253,249,252 en BGR)
CREMA = "#fef7f2"
_C = {}                  # caché en memoria


def _u(R):
    return min(R.H, 1.15 * R.W)


def _bgr(h):
    return PE.hex2bgr(h)


def _fdir():
    return os.path.join(os.path.dirname(os.path.abspath(PE.__file__)), "fonts")


FUENTES = {
    "titulo": "hf/Cinzel-var.ttf", "sub": "hf/FiraSansCondensed-Regular.ttf", "griego": "hf/GFSNeohellenic-Bold.ttf",
    "etiqueta": "Inter-var.ttf", "montserrat": "Montserrat-Bold.ttf", "montserrat_black": "Montserrat-Black.ttf",
    "montserrat_medium": "Montserrat-Medium.ttf",
}


def _font(nombre, px, wght=None):
    key = ("font", nombre, px, wght)
    if key not in _C:
        p = FUENTES.get(nombre, nombre)
        if not os.path.isabs(p):
            p = os.path.join(_fdir(), p)
        f = ImageFont.truetype(p, max(int(px), 4))
        if wght:
            try:
                axes = f.get_variation_axes()
                vals = [wght if (a.get("name") in ("Weight", b"Weight") or i == len(axes) - 1) else a["default"] for i, a in enumerate(axes)]
                if nombre == "etiqueta":
                    vals = [14, wght]
                f.set_variation_by_axes(vals)
            except Exception:
                pass
        _C[key] = f
    return _C[key]


def _texto(txt, px, fuente="titulo", color="#000000", tracking=0.0, wght=None):
    """BGRA del texto (una línea) con tracking en em."""
    key = ("txt", txt, int(px), fuente, color, tracking, wght)
    if key in _C:
        return _C[key]
    f = _font(fuente, px, wght)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in txt:
        xs.append(x)
        x += f.getlength(ch) + tr
    asc, desc = f.getmetrics()
    pad = 4
    im = Image.new("L", (int(x - tr) + 2 * pad + 2, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(txt, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im)
    ys, xs_ = np.where(a > 8)
    if len(ys):
        a = a[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = _bgr(color)
    out[..., 3] = a
    _C[key] = out
    return out


def _pega(dst, rgba, cx, cy, alpha=1.0, escala=1.0):
    PE.blit(dst, rgba, cx, cy, alpha, escala)


# ----------------------------------------------------------------------------- fuentes de imagen
def _fuente(R, src, t=0.0, maxpx=None):
    """Cuadro de una fuente (imagen o video), reducido a ~1.6x el cuadro para no cargar de más."""
    S = R.source(src)
    if S.is_img:
        key = ("img", src, R.W, R.H)
        if key not in _C:
            im = S.img
            lim = maxpx or int(1.7 * max(R.W, R.H))
            m = max(im.shape[:2])
            if m > lim:
                k = lim / m
                im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            _C[key] = im
        return _C[key]
    return S.frame(t)


def _cubrir(img, W, H, zoom=1.0, cx=.5, cy=.5, jx=0.0, jy=0.0):
    """Recorte tipo cover con punto de foco (cx, cy en fracción de la fuente), zoom y temblor en px."""
    h, w = img.shape[:2]
    k = max(W / w, H / h) * zoom
    vw, vh = W / k, H / k                      # ventana visible en px de la fuente
    sx = min(max(cx * w, vw / 2), w - vw / 2)
    sy = min(max(cy * h, vh / 2), h - vh / 2)
    M = np.float32([[k, 0, W / 2 - sx * k + jx], [0, k, H / 2 - sy * k + jy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _encajar_alto(img, W, H, zoom=1.0, cx=.5, cy=.5, jx=0.0, jy=0.0, pluma=.2):
    """La imagen se ajusta al ALTO del cuadro (x zoom) y los lados se rellenan con la propia imagen muy desenfocada:
    sirve para fotos verticales de museo (fondo de estudio en degradado) dentro de un cuadro 16:9."""
    h, w = img.shape[:2]
    sm = cv2.resize(img, (48, 27), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 7), (W, H), interpolation=cv2.INTER_CUBIC)
    k = H / h * zoom
    vh = H / k
    sy = min(max(cy * h, vh / 2), h - vh / 2)
    M = np.float32([[k, 0, W / 2 - cx * w * k + jx], [0, k, H / 2 - sy * k + jy]])
    key = ("pluma", w, h, pluma)
    if key not in _C:
        r = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / max(pluma * w, 1), 0, 1)
        r = (r * r * (3 - 2 * r) * 255).astype(np.uint8)
        _C[key] = np.repeat(r[None, :], h, 0)
    fg = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpAffine(_C[key], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a3 = cv2.merge([a] * 3)
    return cv2.add(cv2.multiply(bg, cv2.bitwise_not(a3), scale=1 / 255), cv2.multiply(fg, a3, scale=1 / 255))


# ----------------------------------------------------------------------------- looks medidos
LOOKS = {
    # grabado/pintura en blanco y negro con negros aplastados (planos 48-64, 70-80, 214-229 del original)
    "bn_duro": {"stops": [[0, "#000000"], [.22, "#050506"], [.55, "#77777a"], [.8, "#d6d6d8"], [1, "#fbfbfb"]], "mix": 1, "gamma": 1.0},
    # película antigua gris suave dentro de la ventana (81-101)
    "bn_suave": {"stops": [[0, "#141416"], [.5, "#8b8b90"], [1, "#dcdce0"]], "mix": 1, "gamma": .95},
    # sepia apagado del grabado de ciudad (258-378): p2=22, p50=80, p98=198, tono 20°, saturación 0.19
    "sepia": {"stops": [[0, "#12100d"], [.3, "#3f3a32"], [.6, "#6b6558"], [1, "#d2cab6"]], "mix": 1, "gamma": 1.45},
    # pintura oscura con el color casi apagado (235-254)
    "oscuro": {"stops": [[0, "#030202"], [.4, "#3a2a22"], [.75, "#b09a8c"], [1, "#f2ecea"]], "mix": .78, "gamma": 1.25},
    # pintura tenebrista en B/N: sombras negras, piel clara (70-80)
    "bn_pintura": {"stops": [[0, "#000000"], [.10, "#050505"], [.38, "#8c8c8c"], [.7, "#e2e2e2"], [1, "#ffffff"]], "mix": 1, "gamma": 1.0},
    # escultura recortada sobre negro: el fondo gris del estudio se va a negro (214-229)
    "bn_negro": {"stops": [[0, "#000000"], [.40, "#010101"], [.62, "#6f6f72"], [.85, "#dcdcde"], [1, "#ffffff"]], "mix": 1, "gamma": 1.0},
    # nubes desde órbita: océano azul marino, nubes crema (199-201)
    "nube": {"stops": [[0, "#020611"], [.5, "#12294d"], [.82, "#587aa0"], [1, "#efeadb"]], "mix": .92, "gamma": 4.2},
    # cielo profundo rojizo (205)
    "cosmos": {"stops": [[0, "#03040c"], [.4, "#1c2b52"], [.7, "#a04a52"], [1, "#f6dcc0"]], "mix": 1, "gamma": 2.6},
    # marca AI Lab School: negro -> naranja -> blanco
    "ailab": {"stops": [[0, "#050505"], [.45, "#7a3306"], [.75, "#ff7a1a"], [1, "#fff3e6"]], "mix": .9, "gamma": 1.0},
}


def _look(img, look):
    if not look or look == "none":
        return img
    if look == "museo":                       # escultura filmada: sombra café, luz crema, color contenido y contraste (como sala de museo)
        key = ("lut", "museo")
        if key not in _C:
            x = np.arange(256, dtype=np.float32) / 255
            y = np.clip((x ** .92 - .5) * 1.12 + .5, 0, 1)
            _C[key] = np.stack([np.clip(255 * (y ** 1.10 * .84 + .045), 0, 255), np.clip(255 * (y * .92 + .035), 0, 255), np.clip(255 * (y ** .94 * .985 + .04), 0, 255)], 1).astype(np.uint8).reshape(256, 1, 3)
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        return cv2.LUT(cv2.addWeighted(img, .74, g, .26, 0), _C[key])
    if look == "calido":                      # bustos y esculturas (102-193): cálido, negros levantados, poca saturación
        key = ("lut", "calido")
        if key not in _C:
            x = np.arange(256, dtype=np.float32)
            y = np.clip(255 * (x / 255) ** .72 * .93 + 16, 0, 255)
            _C[key] = np.stack([np.clip(y * .92, 0, 255), np.clip(y * .97, 0, 255), np.clip(y * 1.02, 0, 255)], 1).astype(np.uint8).reshape(256, 1, 3)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=.8)
        return cv2.LUT(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), _C[key])
    return PE.grade(img, LOOKS.get(look, look) if isinstance(look, str) else look)


# ----------------------------------------------------------------------------- manchas de tinta
def manchas(W, H, seed=1, nivel="media", n=None):
    """Máscara uint8 (255 = tinta) de manchas rugosas: ruido de 4 octavas x manchones elípticos, umbral duro.
    nivel: 'leve' (motas), 'media' (1-3 manchones), 'fuerte' (zonas salpicadas amplias)."""
    key = ("manchas", W, H, seed, nivel, n)
    if key in _C:
        return _C[key]
    rng = np.random.default_rng(seed * 7919 + 13)
    h, w = max(H // 2, 8), max(W // 2, 8)
    def oct_(d, interp=cv2.INTER_CUBIC):
        a = rng.integers(0, 256, (max(h // d, 2), max(w // d, 2)), dtype=np.uint8)
        return cv2.resize(a, (w, h), interpolation=interp)
    noise = cv2.addWeighted(cv2.addWeighted(oct_(28), .30, oct_(9), .28, 0), 1, cv2.addWeighted(oct_(3), .26, oct_(1, cv2.INTER_NEAREST), .24, 0), 1, 0)
    blob = np.zeros((h, w), np.uint8)
    nb = n if n is not None else {"leve": 1, "media": int(rng.integers(2, 4)), "fuerte": int(rng.integers(3, 6))}[nivel]
    for _ in range(nb):
        # los manchones prefieren bordes y esquinas (el centro queda para el título)
        if rng.random() < .75:
            cx = rng.choice([rng.uniform(0, .28), rng.uniform(.68, 1)]); cy = rng.uniform(0, 1)
        else:
            cx = rng.uniform(.2, .8); cy = rng.choice([rng.uniform(0, .2), rng.uniform(.75, 1)])
        big = {"leve": .03, "media": .075, "fuerte": .16}[nivel]
        ax = rng.uniform(.35, 1.0) * big * w; ay = rng.uniform(.6, 3.0) * big * h
        cv2.ellipse(blob, (int(cx * w), int(cy * h)), (max(int(ax), 2), max(int(ay), 2)), float(rng.uniform(0, 180)), 0, 360, 255, -1)
    blob = cv2.GaussianBlur(blob, (0, 0), w * (.012 if nivel != "fuerte" else .045))
    # dentro del manchón el umbral baja: 'media' queda casi sólida con borde roto; 'fuerte' queda salpicada
    field = cv2.addWeighted(blob, {"leve": .5, "media": .42, "fuerte": .25}[nivel], noise, .78, 0)
    thr = {"leve": 176, "media": 170, "fuerte": 160}[nivel]
    m = cv2.threshold(field, thr, 255, cv2.THRESH_BINARY)[1]
    # motas sueltas: puntos escasos en todo el cuadro + rayita vertical ocasional
    sp = (rng.random((h, w)) > (.99996 if nivel != "fuerte" else .9997)).astype(np.uint8) * 255
    sp = cv2.dilate(sp, np.ones((2, 2), np.uint8))
    m = cv2.max(m, sp)
    if rng.random() < .6:
        x = int(rng.uniform(.05, .95) * w); y0 = int(rng.uniform(0, .6) * h)
        for yy in range(y0, min(y0 + int(rng.uniform(.1, .5) * h), h), 3):
            if rng.random() < .35:
                m[yy:yy + 2, x:x + 1 + int(rng.random() < .3)] = 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.threshold(cv2.GaussianBlur(m, (0, 0), 1.0), 120, 255, cv2.THRESH_BINARY)[1]
    m = cv2.GaussianBlur(m, (0, 0), .6)
    _C[key] = m
    return m


def _tinta(f, mask, color="#000000"):
    """Aplica la máscara de tinta (255 = tinta) sobre f."""
    col = np.full_like(f, _bgr(color))
    a = cv2.merge([mask] * 3)
    f[:] = cv2.add(cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255), cv2.multiply(col, a, scale=1 / 255))


# ----------------------------------------------------------------------------- espiral áurea
def espiral_pts(pasos=9, n=28):
    """Espiral áurea en un rectángulo [0,1]x[0,1] (ancho = φ·alto antes de normalizar).
    Devuelve (polilínea Nx2 de fuera hacia dentro, lista de cuadrados (x0,y0,x1,y1))."""
    x, y, w, h = 0.0, 0.0, PHI, 1.0
    pts, sq = [], []
    for k in range(pasos):
        m = k % 4
        if m == 0:
            s = h; c = (x + s, y + s); a0, a1 = math.pi, 1.5 * math.pi; sq.append((x, y, x + s, y + s)); x, w = x + s, w - s
        elif m == 1:
            s = w; c = (x, y + s); a0, a1 = 1.5 * math.pi, 2 * math.pi; sq.append((x, y, x + s, y + s)); y, h = y + s, h - s
        elif m == 2:
            s = h; c = (x + w - s, y); a0, a1 = 0, .5 * math.pi; sq.append((x + w - s, y, x + w, y + s)); w = w - s
        else:
            s = w; c = (x + s, y + h - s); a0, a1 = .5 * math.pi, math.pi; sq.append((x, y + h - s, x + s, y + h)); h = h - s
        for j in range(n if k else n + 1):
            a = a0 + (a1 - a0) * (j + (1 if k else 0)) / n
            pts.append((c[0] + s * math.cos(a), c[1] + s * math.sin(a)))
    P = np.array(pts, np.float32); P[:, 0] /= PHI
    Q = [(a / PHI, b, c_ / PHI, d) for (a, b, c_, d) in sq]
    return P, Q


def espiral(f, e, lf=0):
    """Dibuja la espiral áurea sobre f. e: {caja:[x0,y0,x1,y1] en fracción (o 'alto' + 'cx','cy' para un rectángulo áureo exacto),
    vertical, flipx, flipy, estilo: 'linea'|'brillo', color, grosor (fracción de u), cuadros: bool, dibujo: N cuadros para trazarse, marco: bool}."""
    H, W = f.shape[:2]
    u = min(H, 1.15 * W)
    key = ("esp", e.get("pasos", 9))
    if key not in _C:
        _C[key] = espiral_pts(e.get("pasos", 9))
    P, Q = _C[key]
    P = P.copy(); Q = [list(q) for q in Q]
    if e.get("flipx"):
        P[:, 0] = 1 - P[:, 0]; Q = [[1 - q[2], q[1], 1 - q[0], q[3]] for q in Q]
    if e.get("flipy"):
        P[:, 1] = 1 - P[:, 1]; Q = [[q[0], 1 - q[3], q[2], 1 - q[1]] for q in Q]
    if e.get("vertical"):
        P = P[:, ::-1].copy(); Q = [[q[1], q[0], q[3], q[2]] for q in Q]
    if e.get("caja"):
        x0, y0, x1, y1 = e["caja"]; x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H
    else:
        hh = e.get("alto", .9) * u
        ww = hh / PHI if e.get("vertical") else hh * PHI
        if ww > .96 * W:
            ww = .96 * W; hh = ww * PHI if e.get("vertical") else ww / PHI
        cx, cy = e.get("cx", .5) * W, e.get("cy", .5) * H
        x0, x1, y0, y1 = cx - ww / 2, cx + ww / 2, cy - hh / 2, cy + hh / 2
    pts = np.stack([x0 + P[:, 0] * (x1 - x0), y0 + P[:, 1] * (y1 - y0)], 1)
    p = 1.0
    if e.get("dibujo"):
        p = PE.EASE["inout"](PE.clamp((lf + 1) / e["dibujo"]))
    npts = max(int(len(pts) * p), 2)
    col = _bgr(e.get("color", "#111111"))
    gr = max(int(round(e.get("grosor", .0028) * u)), 1)
    poly = [np.round(pts[:npts] * 16).astype(np.int32)]
    lay = np.zeros((H, W), np.uint8)
    if e.get("cuadros", True):
        g2 = max(gr // 2, 1)
        nq = max(int(len(Q) * p + .999), 1)
        for q in Q[:nq]:
            cv2.rectangle(lay, (int(x0 + q[0] * (x1 - x0)), int(y0 + q[1] * (y1 - y0))), (int(x0 + q[2] * (x1 - x0)), int(y0 + q[3] * (y1 - y0))), 255, g2, cv2.LINE_AA)
        if e.get("marco", True):
            cv2.rectangle(lay, (int(x0), int(y0)), (int(x1), int(y1)), 255, g2, cv2.LINE_AA)
    if e.get("estilo", "linea") == "brillo":
        # línea blanca gruesa con halo (cuadros 196, 200-201, 202-203 del original); los cuadrados quedan finos y oscuros
        if e.get("cuadros", True):
            lay2 = cv2.convertScaleAbs(lay, alpha=e.get("alpha_cuadros", .8))
            _tinta(f, lay2, e.get("color_cuadros", e.get("color", "#ffffff")))
        core = np.zeros((H, W), np.uint8)
        cv2.polylines(core, poly, False, 255, gr * 2, cv2.LINE_AA, 4)
        halo = cv2.GaussianBlur(core, (0, 0), gr * 3.2)
        glow = cv2.addWeighted(halo, 1.5, cv2.GaussianBlur(core, (0, 0), gr * .8), 1.0, 0)
        gc = np.array(_bgr(e.get("color", "#ffffff")), np.float32) / 255
        f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(glow, alpha=float(gc[0])), cv2.convertScaleAbs(glow, alpha=float(gc[1])), cv2.convertScaleAbs(glow, alpha=float(gc[2]))]))
    else:
        cv2.polylines(lay, poly, False, 255, gr, cv2.LINE_AA, 4)
        _tinta(f, lay, e.get("color", "#111111"))
    return (x0, y0, x1, y1)


# ----------------------------------------------------------------------------- foto -> grabado
def _recorte(R, src):
    """Máscara del sujeto (uint8) con GrabCut desde un rectángulo; se guarda en <carpeta del EDL>/.hf_cache."""
    key = ("matte", src)
    if key in _C:
        return _C[key]
    im = R.source(src).img
    cdir = os.path.join(R.base, ".hf_cache")
    cp = os.path.join(cdir, os.path.basename(src) + ".matte.png")
    m = cv2.imread(cp, cv2.IMREAD_GRAYSCALE) if os.path.exists(cp) else None
    if m is None:
        k = 320 / max(im.shape[:2])
        sm = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        h, w = sm.shape[:2]
        mask = np.zeros((h, w), np.uint8)
        cv2.setRNGSeed(7)
        cv2.grabCut(sm, mask, (int(w * .05), int(h * .04), int(w * .9), int(h * .93)), np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_RECT)
        m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 1:
            m = np.where(lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        try:
            os.makedirs(cdir, exist_ok=True); cv2.imwrite(cp, m)
        except Exception:
            pass
    _C[key] = m
    return m


def grabado(R, src, alto_px, lineas=95, recorte=True, zona=None):
    """Convierte una foto en un grabado a buril: líneas paralelas que engordan con la sombra y se curvan con el volumen,
    trama cruzada en lo oscuro y contorno. Devuelve (tinta uint8, máscara uint8) con alto = alto_px.
    zona: [x0,y0,x1,y1] en fracción de la foto para usar solo una parte (p. ej. la cabeza)."""
    key = ("grab", src, int(alto_px), lineas, recorte, tuple(zona) if zona else None)
    if key in _C:
        return _C[key]
    im = R.source(src).img
    mt = _recorte(R, src) if recorte else np.full(im.shape[:2], 255, np.uint8)
    mt = cv2.resize(mt, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)
    if zona:
        h, w = im.shape[:2]
        x0, y0, x1, y1 = int(zona[0] * w), int(zona[1] * h), int(zona[2] * w), int(zona[3] * h)
        im, mt = im[y0:y1, x0:x1], mt[y0:y1, x0:x1]
    ys, xs = np.where(mt > 127)
    if len(ys):
        im, mt = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1], mt[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hh = int(alto_px) * 2                                     # se trabaja al doble y se reduce (antialias)
    k = hh / im.shape[0]
    im = cv2.resize(im, (max(int(im.shape[1] * k), 8), hh), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    mt = cv2.resize(mt, (im.shape[1], hh), interpolation=cv2.INTER_LINEAR)
    g = cv2.createCLAHE(2.2, (6, 6)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    # normaliza dentro del sujeto: p3 -> negro, p97 -> blanco
    vals = g[mt > 127]
    lo, hi = (np.percentile(vals, 3), np.percentile(vals, 97)) if len(vals) else (0, 255)
    d = 1 - np.clip((g.astype(np.float32) - lo) / max(hi - lo, 1), 0, 1)
    d = cv2.GaussianBlur(d, (0, 0), hh / 500)
    vol = cv2.GaussianBlur(g, (0, 0), hh * .03).astype(np.float32) / 255
    yy, xx = np.mgrid[0:hh, 0:im.shape[1]].astype(np.float32)
    per = hh / lineas
    def trama(ang, curva):
        a = math.radians(ang)
        return .5 + .5 * np.sin((xx * math.cos(a) + yy * math.sin(a)) / per * 2 * math.pi + vol * curva)
    ink = (d * .98 - .10) > trama(28, 9.0)                     # trama principal: engorda con la sombra
    ink |= (d - .50) * 1.8 > trama(-52, 6.0)                   # trama cruzada solo en sombras
    ink |= d > .96
    ed = cv2.Canny(cv2.GaussianBlur(g, (0, 0), hh / 260), 40, 110)
    ed = cv2.dilate(ed, np.ones((2, 2), np.uint8))
    cont = cv2.morphologyEx(mt, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
    tinta = np.where(ink, 255, 0).astype(np.uint8)
    tinta = cv2.max(tinta, ed)
    tinta = cv2.bitwise_and(tinta, cv2.threshold(mt, 127, 255, cv2.THRESH_BINARY)[1])
    tinta = cv2.max(tinta, cv2.threshold(cont, 60, 255, cv2.THRESH_BINARY)[1])
    w2 = im.shape[1] // 2
    out = (cv2.resize(tinta, (w2, hh // 2), interpolation=cv2.INTER_AREA), cv2.resize(mt, (w2, hh // 2), interpolation=cv2.INTER_AREA))
    _C[key] = out
    return out


def _revelado(shape, p, seed=3):
    """Máscara que 'dibuja' el grabado: manchones de ruido que crecen con p (0..1)."""
    if p >= 1:
        return None
    h, w = shape
    key = ("rev", h, w, seed)
    if key not in _C:
        rng = np.random.default_rng(seed)
        a = cv2.resize(rng.integers(0, 256, (6, 5), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
        b = cv2.resize(rng.integers(0, 256, (max(h // 6, 2), max(w // 6, 2)), dtype=np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
        _C[key] = cv2.addWeighted(a, .75, b, .25, 0)
    return cv2.threshold(_C[key], int(255 * (1 - p) * .82 + 20), 255, cv2.THRESH_BINARY)[1]


def _grabado_encima(R, f, g, i):
    """Grabado que se dibuja sobre la escultura (cuadros 177-193): parpadea 1-0-1-1-0 y queda, cada vez más completo.
    g: {src, zona, x, y, alto, desde, patron:[1,0,1,1,0], dibujo: N, papel:'#c9a25e', alpha_papel:.5, rz}."""
    li = i - g.get("desde", 0)
    if li < 0:
        return
    pat = g.get("patron", [1, 0, 1, 1, 0])
    if li < len(pat) and not pat[li]:
        return
    u = _u(R)
    tinta, mt = grabado(R, g["src"], g.get("alto", .3) * u, g.get("lineas", 60), g.get("recorte", True), g.get("zona"))
    p = PE.clamp((li + 1) / max(g.get("dibujo", 8), 1)) * .75 + .25
    rev = _revelado(tinta.shape, p, g.get("seed", 3))
    if rev is not None:
        tinta = cv2.bitwise_and(tinta, rev); mt = cv2.bitwise_and(mt, rev)
    if li < len(pat):                                   # durante el parpadeo la figura salta un poco de lugar
        jx = [0, 0, .012, -.006, 0][li % 5] * R.W
    else:
        jx = 0
    h, w = tinta.shape
    x0 = int(g.get("x", .5) * R.W - w / 2 + jx); y0 = int(g.get("y", .3) * R.H - h / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, R.W), min(y0 + h, R.H)
    if xb <= xa or yb <= ya:
        return
    roi = f[ya:yb, xa:xb]
    t = tinta[ya - y0:yb - y0, xa - x0:xb - x0]; m = mt[ya - y0:yb - y0, xa - x0:xb - x0]
    ap = g.get("alpha_papel", .5)
    if ap > 0:
        paper = np.full_like(roi, _bgr(g.get("papel", "#c9a25e")))
        a = cv2.merge([cv2.convertScaleAbs(m, alpha=ap)] * 3)
        roi[:] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(a), scale=1 / 255), cv2.multiply(paper, a, scale=1 / 255))
    _tinta(roi, t, g.get("tinta", "#0d0906"))


# ----------------------------------------------------------------------------- inscripción / letras
GRIEGO = ["ΓΝΩΘΙ ΣΑΥΤΟΝ", "ΜΑΘΗΣΙΣ ΚΑΙ ΤΕΧΝΗ", "ΛΟΓΟΣ ΣΟΦΙΑ ΝΟΥΣ", "ΠΑΙΔΕΙΑ ΕΠΙΣΤΗΜΗ", "ΖΗΤΕΙ ΚΑΙ ΕΡΩΤΑ", "ΜΝΗΜΗ ΑΡΕΤΗ ΜΕΛΕΤΗ",
          "ΑΡΧΗ ΗΜΙΣΥ ΠΑΝΤΟΣ", "ΜΗΔΕΝ ΑΓΑΝ ΧΡΟΝΟΥ ΦΕΙΔΟΥ"]


def _lineas_griegas(W, H, filas, seed, alto=.125, tracking=.06):
    """Máscara uint8 de renglones de letras griegas que llenan el cuadro."""
    key = ("lg", W, H, tuple(filas), seed, alto, tracking)
    if key in _C:
        return _C[key]
    rng = np.random.default_rng(seed)
    m = np.zeros((H, W), np.uint8)
    px = alto * H * 1.35
    y = -int(rng.uniform(.2, .8) * alto * H)
    r = 0
    while y < H:
        base = filas[(r + seed) % len(filas)]
        line = (" " + base) * 6
        t = _texto(line[int(rng.integers(0, len(base))):], px, "griego", "#ffffff", tracking)[..., 3]
        x0 = -int(rng.uniform(0, .1) * W)
        hh = min(t.shape[0], H - max(y, 0)); ww = min(t.shape[1], W - 0 + x0 if x0 < 0 else W)
        ty0 = max(-y, 0)
        if hh - 0 > 0 and ty0 < t.shape[0]:
            src = t[ty0:ty0 + min(t.shape[0] - ty0, H - max(y, 0)), -x0:-x0 + W]
            m[max(y, 0):max(y, 0) + src.shape[0], 0:src.shape[1]] = cv2.max(m[max(y, 0):max(y, 0) + src.shape[0], 0:src.shape[1]], src)
        y += int(alto * H * 1.34); r += 1
    _C[key] = m
    return m


def hf_letras(R, s, i, k):
    """Letras griegas doradas sobre negro (239, 241, 243-244). s: filas, seed, alto, oro:[oscuro, claro], fondo."""
    W, H = R.W, R.H
    seed = s.get("seed", 1)
    key = ("letras", k, W, H, seed)
    if key not in _C:
        m = _lineas_griegas(W, H, s.get("filas", GRIEGO), seed, s.get("alto", .125))
        rng = np.random.default_rng(seed + 50)
        # desgaste: ruido que come la letra; oro: degradado con ruido
        wear = cv2.resize(rng.integers(0, 256, (H // 6, W // 6), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
        fine = cv2.resize(rng.integers(0, 256, (H // 2, W // 2), dtype=np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        tex = cv2.addWeighted(wear, .6, fine, .4, 0)
        m = cv2.multiply(m, cv2.threshold(tex, 78, 255, cv2.THRESH_BINARY)[1], scale=1 / 255)
        lo, hi = [np.array(_bgr(c), np.float32) for c in s.get("oro", ["#7a5a17", "#fff1b8"])]
        tn = cv2.GaussianBlur(tex, (0, 0), 2).astype(np.float32) / 255
        tn = np.clip((tn - .3) * 2.2, 0, 1)[..., None]
        gold = (lo * (1 - tn) + hi * tn).astype(np.uint8)
        f = np.full((H, W, 3), _bgr(s.get("fondo", "#030201")), np.uint8)
        a = cv2.merge([m] * 3)
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255), cv2.multiply(gold, a, scale=1 / 255))
        glow = cv2.GaussianBlur(cv2.multiply(gold, a, scale=1 / 255), (0, 0), H * .012)
        _C[key] = cv2.addWeighted(f, 1, glow, .45, 0)
    return _C[key].copy()


def _inscripcion(R, f, ins, i):
    """Piedra con letras talladas mezclada sobre el plano (245-250): opaca a la izquierda, se desvanece a la derecha."""
    if not (ins.get("desde", 0) <= i < ins.get("hasta", 10 ** 6)):
        return
    W, H = R.W, R.H
    key = ("insc", W, H, ins.get("seed", 4))
    if key not in _C:
        rng = np.random.default_rng(ins.get("seed", 4))
        m = _lineas_griegas(W, H, ins.get("filas", GRIEGO), ins.get("seed", 4), ins.get("alto", .16), .1)
        n = cv2.resize(rng.integers(90, 200, (H // 3, W // 3), dtype=np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        n = cv2.addWeighted(n, .5, cv2.resize(rng.integers(90, 200, (H // 20, W // 20), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC), .5, 0)
        stone = cv2.merge([cv2.convertScaleAbs(n, alpha=.72), cv2.convertScaleAbs(n, alpha=.9), cv2.convertScaleAbs(n, alpha=1.08)])
        sh = cv2.GaussianBlur(m, (0, 0), 1.2)
        stone = cv2.subtract(stone, cv2.merge([cv2.convertScaleAbs(sh, alpha=.42)] * 3))           # surco oscuro
        hi = cv2.warpAffine(sh, np.float32([[1, 0, 2], [0, 1, 2]]), (W, H))
        stone = cv2.add(stone, cv2.merge([cv2.convertScaleAbs(cv2.subtract(hi, sh), alpha=.25)] * 3))  # filo claro
        ramp = np.clip((ins.get("hasta_x", .62) - np.linspace(0, 1, W)) / ins.get("pluma", .28), 0, 1)
        rampy = np.clip((np.linspace(0, 1, H) - ins.get("desde_y", .12)) / .25, 0, 1)
        a = (ramp[None, :] * rampy[:, None] * 255 * ins.get("alpha", .82)).astype(np.uint8)
        _C[key] = (stone, cv2.merge([a] * 3))
    stone, a = _C[key]
    f[:] = cv2.add(cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255), cv2.multiply(stone, a, scale=1 / 255))


# ----------------------------------------------------------------------------- escenas
def hf_liso(R, s, i, k):
    return np.full((R.H, R.W, 3), _bgr(s.get("color", BLANCO)), np.uint8)


def _bloque_titulo(R, s, color):
    """BGRA del título de dos líneas (chica arriba con tracking, grande abajo)."""
    u = _u(R)
    lineas = s.get("lineas", ["EL ARTE DE", "APRENDER"])
    tam = s.get("tam", [.036, .07])
    fuente = s.get("fuente", "titulo")
    key = ("bloque", tuple(lineas), tuple(tam), fuente, color, int(u), s.get("wght", 600), s.get("tracking", .02))
    if key in _C:
        return _C[key]
    a = _texto(lineas[0], tam[0] * u * 1.4, fuente, color, s.get("tracking_chica", .06), s.get("wght", 600)) if lineas[0] else None
    b = _texto(lineas[1], tam[1] * u * 1.4, fuente, color, s.get("tracking", .02), s.get("wght", 600))
    gap = int(s.get("interlinea", .012) * u)
    w = max(b.shape[1], a.shape[1] if a is not None else 0)
    h = b.shape[0] + (a.shape[0] + gap if a is not None else 0)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = _bgr(color)
    y = 0
    if a is not None:
        x = (w - a.shape[1]) // 2
        out[0:a.shape[0], x:x + a.shape[1], 3] = a[..., 3]; y = a.shape[0] + gap
    x = (w - b.shape[1]) // 2
    out[y:y + b.shape[0], x:x + b.shape[1], 3] = b[..., 3]
    _C[key] = out
    return out


def hf_titulo(R, s, i, k):
    """Título serif chico sobre blanco con manchas de tinta. Un estado por plano (los cambios son cortes).
    s: lineas, tam, escala (1 = ancho ~0.22 del cuadro), caja: None|'blanca'|'negra' (rectángulo 0.355W x 0.38H),
    negativo: bool (blanco sobre negro), manchas: seed o None, nivel: leve|media|fuerte, papel, tinta, cx, cy."""
    W, H = R.W, R.H
    papel, tinta = s.get("papel", BLANCO), s.get("tinta", "#0b0b0b")
    if s.get("negativo"):
        papel, tinta = s.get("tinta_fondo", "#000000"), s.get("papel_texto", "#ffffff")
    f = np.full((H, W, 3), _bgr(papel), np.uint8)
    cx, cy = s.get("cx", .5) * W, s.get("cy", .493) * H
    col = tinta
    if s.get("caja"):
        u = _u(R)
        bw, bh = s.get("caja_w", .355) * W, s.get("caja_h", .38) * H
        negra = s["caja"] == "negra"
        cv2.rectangle(f, (int(cx - bw / 2), int(cy - bh / 2)), (int(cx + bw / 2), int(cy + bh / 2)), _bgr("#000000" if negra else "#ffffff"), -1)
        col = "#ffffff" if negra else tinta
    if s.get("manchas") is not None:
        _tinta(f, manchas(W, H, s["manchas"], s.get("nivel", "media"), s.get("n")), s.get("color_manchas", tinta))
    bl, esc = _bloque_titulo(R, s, col), s.get("escala", 1.0)
    if bl.shape[1] * esc > W:                                  # el título nunca pasa del ancho del cuadro
        esc = W / bl.shape[1]
    _pega(f, bl, cx, cy, 1.0, esc)
    return f


def _marca_hoja(f, cx, cy, lado, color="#111111"):
    """Sello cuadrado chico bajo la lámina (propio: cuadro negro con rombo blanco)."""
    l = max(int(lado), 4)
    cv2.rectangle(f, (int(cx - l / 2), int(cy - l / 2)), (int(cx + l / 2), int(cy + l / 2)), _bgr(color), -1, cv2.LINE_AA)
    r = l * .28
    cv2.fillConvexPoly(f, np.int32([[cx, cy - r], [cx + r, cy], [cx, cy + r], [cx - r, cy]]), (245, 245, 245), cv2.LINE_AA)


def hf_lamina(R, s, i, k):
    """Lámina sobre papel. s: src, papel, modo: 'tinta' (multiplica: solo queda la línea, el papel de la lámina se limpia),
    'hoja' (la hoja completa con su papel), 'grabado' (foto convertida a grabado con recorte), 'lleno' (a cuadro completo),
    alto (fracción de u), cx, cy, dx (desliza), zona [x0,y0,x1,y1], asentar: N (primeros N cuadros más grande y corrida),
    espiral {...} (se dibuja relativa a la caja de la lámina con 'pegada': true), marca: bool, negativo: bool|[a,b], niveles [negro, blanco]."""
    W, H = R.W, R.H
    u = _u(R)
    modo = s.get("modo", "tinta")
    if modo == "lleno":
        f = _cubrir(_fuente(R, s["src"]), W, H, s.get("zoom", 1.0), *s.get("foco", [.5, .5]))
    else:
        f = np.full((H, W, 3), _bgr(s.get("papel", BLANCO)), np.uint8)
        esc = 1.0; ox = s.get("dx", 0) * W; oy = 0
        if s.get("asentar") and i < s["asentar"]:
            esc = 1.0; ox += .012 * W; oy = -.004 * H
        hh = s.get("alto", .68) * u * esc
        cx, cy = s.get("cx", .5) * W + ox, s.get("cy", .49) * H + oy
        if modo == "grabado":
            tinta, mt = grabado(R, s["src"], hh, s.get("lineas", 95), s.get("recorte", True), s.get("zona"))
            x0, y0 = int(cx - tinta.shape[1] / 2), int(cy - tinta.shape[0] / 2)
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + tinta.shape[1], W), min(y0 + tinta.shape[0], H)
            if xb > xa and yb > ya:
                _tinta(f[ya:yb, xa:xb], tinta[ya - y0:yb - y0, xa - x0:xb - x0], s.get("tinta", "#151515"))
            caja = (x0, y0, x0 + tinta.shape[1], y0 + tinta.shape[0])
        else:
            key = ("lam", s["src"], int(hh), modo, tuple(s.get("zona", [])), tuple(s.get("niveles", [])))
            if key not in _C:
                im = R.source(s["src"]).img
                if s.get("zona"):
                    z = s["zona"]; h_, w_ = im.shape[:2]
                    im = im[int(z[1] * h_):int(z[3] * h_), int(z[0] * w_):int(z[2] * w_)]
                kx = hh / im.shape[0]
                im = cv2.resize(im, (max(int(im.shape[1] * kx), 4), int(hh)), interpolation=cv2.INTER_AREA)
                if modo == "tinta":
                    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
                    nv = s.get("niveles", [np.percentile(g, 4), np.percentile(g, 62)])
                    g = np.clip((g.astype(np.float32) - nv[0]) * 255 / max(nv[1] - nv[0], 1), 0, 255).astype(np.uint8)
                    im = cv2.merge([g, g, g])
                _C[key] = im
            im = _C[key]
            x0, y0 = int(cx - im.shape[1] / 2), int(cy - im.shape[0] / 2)
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + im.shape[1], W), min(y0 + im.shape[0], H)
            if xb > xa and yb > ya:
                part = im[ya - y0:yb - y0, xa - x0:xb - x0]
                f[ya:yb, xa:xb] = cv2.multiply(f[ya:yb, xa:xb], part, scale=1 / 255) if modo == "tinta" else part
            caja = (x0, y0, x0 + im.shape[1], y0 + im.shape[0])
        if s.get("espiral"):
            e = dict(s["espiral"])
            if e.get("pegada", True) and not e.get("caja"):
                m_ = e.get("margen", .0)
                bw, bh = caja[2] - caja[0], caja[3] - caja[1]
                e["caja"] = [(caja[0] - m_ * bw) / W, (caja[1] - m_ * bh) / H, (caja[2] + m_ * bw) / W, (caja[3] + m_ * bh) / H]
            espiral(f, e, i)
        if s.get("marca"):
            _marca_hoja(f, cx, caja[3] + .035 * u, .016 * u)
    ng = s.get("negativo")
    if ng is True or (isinstance(ng, list) and ng[0] <= i < ng[1]):
        f = cv2.bitwise_not(f)
    return f


def hf_plano(R, s, i, k):
    """Foto o video a cuadro completo. s: src (o 'fondo': color), in, speed, rot (90|180|270), tono (look propio: bn_duro, bn_suave, calido, sepia, oscuro, ailab), zoom [a,b], foco [cx,cy] | [[..],[..]],
    encaje: 'alto' (ajusta al alto y rellena los lados con desenfoque; para fotos verticales), pasos N (el empuje avanza cada N cuadros), temblor (fracción de u), sobre [a,b] (cuadros sobreexpuestos), gain [a,b],
    desenfoque N (primeros N cuadros borrosos), ventana {w,h,cy}, etiqueta {texto,x,y,tam,color}, espiral {...},
    grabado_encima {...}, inscripcion {...}, mezcla {src, alpha, look} (segunda imagen fundida)."""
    W, H = R.W, R.H
    u = _u(R)
    dur = s["dur"]
    ip = (i // s["pasos"]) * s["pasos"] if s.get("pasos") else i
    p = PE.clamp(ip / max(dur - 1, 1))
    if s.get("src"):
        key = ("plano", k, s["src"], s.get("rot", 0), str(s.get("tono")))
        S = R.source(s["src"])
        if S.is_img:
            if key not in _C:
                im = _fuente(R, s["src"])
                if s.get("rot"):
                    im = cv2.rotate(im, {90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}[s["rot"]])
                _C[key] = _look(im, s.get("tono"))
            im = _C[key]
        else:
            im = _look(S.frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0)), s.get("tono"))
        fo = s.get("foco", [.5, .5])
        if isinstance(fo[0], (list, tuple)):
            fo = [PE.lerp(fo[0][0], fo[1][0], p), PE.lerp(fo[0][1], fo[1][1], p)]
        jx = jy = 0.0
        if s.get("temblor"):
            a = s["temblor"] * u
            jx = a * (math.sin(i * .9 + k) + .6 * math.sin(i * 2.3 + 1.7 * k)); jy = a * (math.cos(i * .7 + 2 * k) + .5 * math.sin(i * 1.9))
        vw = s.get("ventana")
        if vw:
            ww, wh = int(vw.get("w", .681) * W), int(vw.get("h", .728) * H)
            inner = _cubrir(im, ww, wh, PE.kf(s.get("zoom", 1.0), p), fo[0], fo[1], jx, jy)
            f = np.zeros((H, W, 3), np.uint8)
            x0, y0 = (W - ww) // 2, int(vw.get("cy", .5) * H - wh / 2)
            f[y0:y0 + wh, x0:x0 + ww] = inner
        else:
            f = (_encajar_alto if s.get("encaje") == "alto" else _cubrir)(im, W, H, PE.kf(s.get("zoom", 1.0), p), fo[0], fo[1], jx, jy)
    else:
        f = np.full((H, W, 3), _bgr(s.get("fondo", "#151e25")), np.uint8)
    if s.get("mezcla"):
        mz = s["mezcla"]
        b = _cubrir(_look(_fuente(R, mz["src"]), mz.get("look")), W, H, mz.get("zoom", 1.0), *mz.get("foco", [.5, .5]))
        f = cv2.addWeighted(f, 1 - mz.get("alpha", .5), b, mz.get("alpha", .5), 0)
    if s.get("desenfoque") and i < s["desenfoque"]:
        f = cv2.GaussianBlur(f, (0, 0), u * .012 * (s["desenfoque"] - i))
    if s.get("gain") is not None:
        f = cv2.convertScaleAbs(f, alpha=PE.kf(s["gain"], p))
    if s.get("inscripcion"):
        _inscripcion(R, f, s["inscripcion"], i)
    if s.get("etiqueta"):
        e = s["etiqueta"]
        t = _texto(e["texto"], e.get("tam", .034) * u * 1.4, e.get("fuente", "etiqueta"), e.get("color", "#161616"), e.get("tracking", -.01), e.get("wght", 600))
        _pega(f, t, e.get("x", .22) * W, e.get("y", .39) * H, e.get("alpha", .85))
    sb = s.get("sobre")
    if sb and sb[0] <= i < sb[1]:
        f = cv2.convertScaleAbs(f, alpha=s.get("sobre_gan", 2.6), beta=20)
    if s.get("espiral"):
        espiral(f, s["espiral"], i)
    if s.get("grabado_encima"):
        _grabado_encima(R, f, s["grabado_encima"], i)
    return f


def hf_fuga(R, s, i, k):
    """Fuga de luz de 2 cuadros entre bloques. s: tipo 'destello' (humo gris medio 49/255 + trazo blanco diagonal en
    x 0.67-0.95, y 0.50-0.70) | 'humo' (oscuro, sin trazo), tinte '#rrggbb', seed, nivel (brillo medio)."""
    W, H = R.W, R.H
    tipo = s.get("tipo", "destello")
    key = ("fuga", W, H, tipo, s.get("seed", 1), i, s.get("tinte"), s.get("nivel"))
    if key in _C:
        return _C[key].copy()
    rng = np.random.default_rng(s.get("seed", 1) * 31 + 5)
    h, w = H // 4, W // 4
    n = cv2.resize(rng.integers(0, 256, (h // 3, w // 3), dtype=np.uint8), (w + 40, h), interpolation=cv2.INTER_LINEAR)
    n = np.roll(n, i * 9, 1)[:, :w]
    n = PE.dir_blur(n, max(w // 3, 4), 14)
    n = PE.dir_blur(n, max(w // 4, 4), 14)
    n = cv2.GaussianBlur(n, (0, 0), h * .035)
    nivel = s.get("nivel", 49 if tipo == "destello" else 22)
    n = cv2.convertScaleAbs(n, alpha=2.2, beta=nivel - 128 * 2.2)
    if tipo == "humo":                                   # banda clara abajo, negro arriba
        ramp = np.clip(np.linspace(-.5, 1.6, h), 0, 1.6)[:, None]
        n = np.clip(n * ramp, 0, 255).astype(np.uint8)
    else:
        ramp = np.clip(np.linspace(1.2, .75, w), 0, 2)[None, :]
        n = np.clip(n * ramp, 0, 255).astype(np.uint8)
        st = np.zeros((h, w), np.uint8)
        d = i * .012
        x0, y0, x1, y1 = s.get("trazo", [.67, .69, .95, .51])
        cv2.line(st, (int((x0 + d) * w), int(y0 * h)), (int((x1 + d) * w), int(y1 * h)), 255, max(h // 30, 2), cv2.LINE_AA)
        # el trazo se desvanece hacia la izquierda y corta seco a la derecha
        fade = np.clip((np.arange(w) / w - x0 + .04) / max(x1 - x0, .05), 0, 1) ** 1.3
        st = (st * fade[None, :]).astype(np.uint8)
        st = cv2.addWeighted(cv2.GaussianBlur(st, (0, 0), h * .008), 1.3, cv2.GaussianBlur(st, (0, 0), h * .05), .8, 0)
        n = cv2.add(n, st)
    f = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    gr = rng.integers(0, 256, (H // 2, W // 2), dtype=np.uint8)
    f = cv2.addWeighted(f, 1, cv2.resize(gr, (W, H)), .06, -7)
    f = cv2.merge([f, f, f])
    if s.get("tinte"):
        t = np.array(_bgr(s["tinte"]), np.float32) / 255 * 1.6
        f = cv2.merge([cv2.convertScaleAbs(f[..., c], alpha=float(min(t[c], 1.6))) for c in range(3)])
    _C[key] = f
    return f.copy()


# ----------------------------------------------------------------------------- emblema y logo por código
def _libro(d, cx, cy, r, fill=255):
    """Libro abierto + destello de 4 puntas (icono propio). d: ImageDraw sobre 'L'."""
    w, h = r * 1.05, r * .62
    y0 = cy + r * .05
    for sgn in (-1, 1):
        d.polygon([(cx + sgn * r * .07, y0 - h * .30), (cx + sgn * w, y0 - h * .58), (cx + sgn * w, y0 + h * .42), (cx + sgn * r * .07, y0 + h * .72)], fill=fill)
    d.polygon([(cx - w * 1.06, y0 + h * .60), (cx - r * .07, y0 + h * .92), (cx + r * .07, y0 + h * .92), (cx + w * 1.06, y0 + h * .60), (cx + w * 1.06, y0 + h * .74), (cx + r * .1, y0 + h * 1.08), (cx - r * .1, y0 + h * 1.08), (cx - w * 1.06, y0 + h * .74)], fill=fill)
    sx, sy, sr = cx, cy - r * .74, r * .36
    d.polygon([(sx, sy - sr), (sx + sr * .2, sy - sr * .2), (sx + sr, sy), (sx + sr * .2, sy + sr * .2), (sx, sy + sr), (sx - sr * .2, sy + sr * .2), (sx - sr, sy), (sx - sr * .2, sy - sr * .2)], fill=fill)


def emblema(d_px, color="#ffffff", dientes=30, icono="libro", texto=None):
    """Emblema circular por código: aro doble con greca de almenas + icono blanco. Devuelve BGRA de d_px x d_px."""
    key = ("emb", int(d_px), color, dientes, icono, texto)
    if key in _C:
        return _C[key]
    S = int(d_px) * 3
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2
    def aro(r, t):
        d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=max(int(t), 1))
    R0 = S * .495
    aro(R0, S * .022); aro(R0 * .74, S * .018)
    # greca: onda cuadrada en polares entre los dos aros
    r_a, r_b = R0 * .80, R0 * .925
    pts = []
    for j in range(dientes):
        a0 = 2 * math.pi * j / dientes; da = 2 * math.pi / dientes
        for (rr, aa) in ((r_a, 0), (r_b, 0), (r_b, .5), (r_a, .5)):
            pts.append((c + rr * math.cos(a0 + aa * da), c + rr * math.sin(a0 + aa * da)))
    pts.append(pts[0])
    d.line(pts, fill=255, width=max(int(S * .011), 1), joint="curve")
    if icono == "libro":
        _libro(d, c, c + R0 * .06, R0 * .46)
    elif icono == "texto" and texto:
        f = _font("montserrat_black", int(R0 * .5))
        tw = d.textlength(texto, font=f)
        d.text((c - tw / 2, c - R0 * .32), texto, font=f, fill=255)
    a = np.asarray(im.resize((int(d_px), int(d_px)), Image.LANCZOS))
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = _bgr(color); out[..., 3] = a
    _C[key] = out
    return out


def hf_emblema(R, s, i, k):
    """Grabado sepia + emblema + subtítulo. s: src, tono, foco, zoom, suave, diam (fracción de u, 0.365), cy,
    parpadeo: lista por cuadro (1 = fondo visible, 0 = negro) — original: [1,0,1,0,1,1,0,1,0], alpha: [a0, a1, cuadros]
    (el emblema sube de 0.35 a 1 en ~28 cuadros), subs: [{desde, hasta, texto}], sub: {tam, y, fuente, color, entra}."""
    W, H = R.W, R.H
    u = _u(R)
    key = ("embbg", k, W, H)
    if key not in _C:
        bg = _cubrir(_look(_fuente(R, s["src"]), s.get("tono", "sepia")), W, H, s.get("zoom", 1.0), *s.get("foco", [.5, .5]))
        if s.get("suave", .0018):
            bg = cv2.GaussianBlur(bg, (0, 0), s.get("suave", .0018) * u)
        _C[key] = bg
    par = s.get("parpadeo", [1, 0, 1, 0, 1, 1, 0, 1, 0])
    on = par[i] if i < len(par) else 1
    f = _C[key].copy() if on else np.zeros((H, W, 3), np.uint8)
    a0, a1, n = s.get("alpha", [.3, 1.0, 30])
    al = PE.lerp(a0, a1, PE.EASE["out"](PE.clamp(i / max(n, 1))))
    if i >= s.get("emblema_desde", 1):
        em = emblema(s.get("diam", .365) * u, s.get("color", "#ffffff"), s.get("dientes", 30), s.get("icono", "libro"), s.get("texto_icono"))
        _pega(f, em, s.get("cx", .5) * W, s.get("cy", .497) * H, al if on else al * .45)
    st = s.get("sub", {})
    for sb in s.get("subs", []):
        if sb["desde"] <= i < sb.get("hasta", s["dur"]):
            t = _texto(sb["texto"], st.get("tam", .04) * u * 1.25, st.get("fuente", "sub"), st.get("color", "#ffffff"), st.get("tracking", 0.0), st.get("wght"))
            t = PE.fit_w(t, .88 * W)                               # en vertical la frase no se sale del ancho
            al_s = PE.clamp((i - sb["desde"] + 1) / max(sb.get("entra", st.get("entra", 4)), 1))
            sh = t.copy(); sh[..., :3] = 0
            _pega(f, cv2.GaussianBlur(sh, (0, 0), 2.5), st.get("x", .5) * W, st.get("y", .947) * H + 1, al_s * .6)
            _pega(f, t, st.get("x", .5) * W, st.get("y", .947) * H, al_s)
    return f


def logo(d_px, stops=("#2c0a4a", "#8a3fc0", "#f0d2fb"), hojas=9, rayos=7, texto=None):
    """Logotipo por código (propio): corona de hojas + abanico de rayos + libro abierto, con degradado vertical.
    Devuelve BGRA."""
    key = ("logo", int(d_px), tuple(stops), hojas, rayos, texto)
    if key in _C:
        return _C[key]
    S = int(d_px) * 3
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2
    def hoja(cx, cy, L, Wd, ang):
        pts = []
        for t in np.linspace(0, math.pi, 14):
            pts.append((math.cos(t) * L / 2, math.sin(t) * Wd / 2))
        for t in np.linspace(math.pi, 2 * math.pi, 14):
            pts.append((math.cos(t) * L / 2, math.sin(t) * Wd / 2 * .55))
        ca, sa = math.cos(ang), math.sin(ang)
        d.polygon([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts], fill=255)
    Rw = S * .40
    for sgn in (-1, 1):
        for j in range(hojas):
            t = j / (hojas - 1)
            a = math.radians(100 + 150 * t) if sgn < 0 else math.radians(80 - 150 * t)   # de abajo hacia arriba
            cx, cy = c + Rw * math.cos(a), c + Rw * math.sin(a) * .98
            tang = a + sgn * math.pi / 2 + sgn * .5
            hoja(cx, cy, S * (.15 + .07 * t), S * (.075 + .02 * t), tang)
    for j in range(rayos):                                    # abanico de rayos que sube desde el libro
        a = math.radians(-90 + (j - (rayos - 1) / 2) * 17)
        r0, r1 = S * .12, S * (.37 - .03 * abs(j - (rayos - 1) / 2))
        wv = S * .03
        p0 = (c + r0 * math.cos(a), c + S * .08 + r0 * math.sin(a)); p1 = (c + r1 * math.cos(a), c + S * .08 + r1 * math.sin(a))
        nx, ny = -math.sin(a), math.cos(a)
        d.polygon([(p0[0] - nx * wv * .5, p0[1] - ny * wv * .5), (p1[0] - nx * wv, p1[1] - ny * wv), (p1[0] + nx * wv, p1[1] + ny * wv), (p0[0] + nx * wv * .5, p0[1] + ny * wv * .5)], fill=255)
    w, h = S * .21, S * .12
    y0 = c + S * .19
    for sgn in (-1, 1):
        d.polygon([(c + sgn * S * .008, y0 - h * .3), (c + sgn * w, y0 - h * .6), (c + sgn * w, y0 + h * .4), (c + sgn * S * .008, y0 + h * .7)], fill=255)
    a = np.asarray(im.resize((int(d_px), int(d_px)), Image.LANCZOS))
    n = a.shape[0]
    pos = np.linspace(1, 0, n)                                 # arriba claro, abajo oscuro
    cols = np.array([_bgr(c_) for c_ in stops], np.float32)
    grad = np.stack([np.interp(pos, np.linspace(0, 1, len(stops)), cols[:, ch]) for ch in range(3)], 1)
    out = np.zeros((n, n, 4), np.uint8)
    out[..., :3] = grad[:, None, :].astype(np.uint8)
    out[..., 3] = a
    _C[key] = out
    return out


def hf_logo(R, s, i, k):
    """Logotipo sobre negro. s: diam (0.646 de u), escala [1.145, 1] en 'asienta' cuadros (15), entra (3 cuadros de fundido),
    parpadeo_fin: patrón de los últimos cuadros (original [0,1,0,1,0,0,0,0] desde el cuadro 48 del plano), stops, texto {…}, fondo."""
    W, H = R.W, R.H
    u = _u(R)
    f = np.full((H, W, 3), _bgr(s.get("fondo", "#000000")), np.uint8)
    pf = s.get("parpadeo_fin", [0, 1, 0, 1, 0, 0, 0, 0])
    j = i - (s["dur"] - len(pf))
    if 0 <= j < len(pf) and not pf[j]:
        return f
    e0, e1 = s.get("escala", [1.145, 1.0])
    esc = PE.lerp(e0, e1, PE.EASE["out"](PE.clamp(i / max(s.get("asienta", 15), 1)) * .8) / PE.EASE["out"](.8))
    al = PE.clamp((i + 1) / max(s.get("entra", 3), 1))
    lg = logo(s.get("diam", .646) * u, tuple(s.get("stops", ["#2c0a4a", "#8a3fc0", "#f0d2fb"])), s.get("hojas", 9), s.get("rayos", 7))
    cy = s.get("cy", .514)
    _pega(f, lg, s.get("cx", .5) * W, cy * H, al, esc)
    for tx in s.get("textos", []):                          # rótulos opcionales (marca, llamada a la acción)
        if i >= tx.get("desde", 0):
            t = _texto(tx["texto"], tx.get("tam", .05) * u * 1.3, tx.get("fuente", "montserrat"), tx.get("color", "#ffffff"), tx.get("tracking", 0.0))
            _pega(f, PE.fit_w(t, .88 * W), tx.get("x", .5) * W, tx.get("y", .9) * H, PE.clamp((i - tx.get("desde", 0) + 1) / 4))
    return f


SHOTS = {"hf_titulo": hf_titulo, "hf_lamina": hf_lamina, "hf_plano": hf_plano, "hf_fuga": hf_fuga, "hf_letras": hf_letras,
         "hf_emblema": hf_emblema, "hf_logo": hf_logo, "hf_liso": hf_liso}


def _gfx_espiral(frame, g, lf, W, H, seed, R):
    espiral(frame, g, lf)


def _gfx_manchas(frame, g, lf, W, H, seed, R):
    """Manchas de tinta como gráfico sobre cualquier plano: cambia de semilla cada 'cada' cuadros."""
    sd = g.get("seed", 1) + lf // max(g.get("cada", 4), 1)
    _tinta(frame, manchas(W, H, sd, g.get("nivel", "media")), g.get("color", "#000000"))


GFX = {"hf_espiral": _gfx_espiral, "hf_manchas": _gfx_manchas}
TRANS = {}
POST = {}
