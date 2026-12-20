"""rd_ · «Recomendación del día N» (referencia DPr3iaLjNdA, 1080×1920, 24 fps).

Piezas (todas medidas sobre el original; ver references/DPr3iaLjNdA/analisis.md):
  GFX   rd_titulo         título del gancho: palabras que aparecen EN SU LUGAR (una por corte de 3 cuadros),
                          línea serif con palabra clave en negrita cursiva, línea GRANDE sans en mayúsculas, línea chica.
  GFX   rd_subtitulos     subtítulo por bloques (frase corta completa, serif, amarillo, y = 0.74), corte seco.
  SHOT  rd_tarjeta_dia    tarjeta «DÍA N / SERIE»: retícula gris sobre casi negro + texto condensado morado que crece
                          ×1.9 en 41 cuadros (a doses) + etiqueta blanca encima + fuga de luz de entrada.
  SHOT  rd_tarjeta_cartel tarjeta con el cartel 2:3 sobre la misma retícula; crece ×1.13 en 96 cuadros (a doses).
  POST  rd_fuga           la fuga de luz sola, para ponerla sobre cualquier plano.

Los planos de película son planos normales del motor (src + cam.x para el reencuadre 16:9 → 9:16, look "none").
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(os.path.dirname(_HERE), "fonts")

# fuente -> (archivo, ejes variables o None)
FUENTES = {
    "serif":      ("rd/RobotoSerif-Condensed75-460.ttf", None),          # subtítulo y línea normal del título (Roboto Serif, ancho 75, peso 460)
    "enfasis":    ("rd/Fraunces-Italic-var.ttf", [72, 800, 100, 0]),      # negrita cursiva blanda (opsz, wght, SOFT, WONK)
    "grande":     ("Montserrat-Black.ttf", None),                         # línea grande en mayúsculas
    "condensada": ("rd/Anton-Regular.ttf", None),                         # «DÍA N»
    "etiqueta":   ("Montserrat-ExtraBold.ttf", None),                     # etiqueta blanca sobre «DÍA N»
    # versión AI Lab School: todo Montserrat
    "m-medium":   ("Montserrat-Medium.ttf", None),
    "m-semibold": ("Montserrat-SemiBold.ttf", None),
    "m-bolditalic": ("Montserrat-ExtraBoldItalic.ttf", None),
    "m-black":    ("Montserrat-Black.ttf", None),
}
_fc, _tc = {}, {}


def _font(nombre, px):
    key = (nombre, px)
    if key not in _fc:
        arch, ejes = FUENTES.get(nombre, (nombre, None))
        p = arch if os.path.isabs(arch) else os.path.join(_FONTS, arch)
        f = ImageFont.truetype(p, px)
        if ejes:
            try:
                f.set_variation_by_axes(ejes)
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]


def _bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _texto(txt, px, fuente, color, tracking=0.0, glow=0.0, glow_color=None, glow_a=0.7, sombra=0.0, sombra_color="#000000", sombra_a=0.6):
    """BGRA del texto. glow y sombra en fracción del tamaño. Devuelve (img, pad, ancho_tipografico)."""
    key = (txt, px, fuente, color, tracking, glow, glow_color, glow_a, sombra, sombra_color, sombra_a)
    if key in _tc:
        return _tc[key]
    f = _font(fuente, px)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in txt:
        xs.append(x)
        x += f.getlength(ch) + tr
    w = int(math.ceil(x - tr))
    asc, desc = f.getmetrics()
    pad = int(max(glow, sombra) * px * 3) + 6
    im = Image.new("L", (w + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    if tr == 0:
        d.text((pad, pad), txt, font=f, fill=255)
    else:
        for ch, cx in zip(txt, xs):
            d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    out = np.zeros(a.shape + (4,), np.float32)
    if sombra > 0:
        sh = np.asarray(im.filter(ImageFilter.GaussianBlur(sombra * px)), np.float32) / 255
        out[..., :3] = _bgr(sombra_color)
        out[..., 3] = np.clip(sh * 1.6, 0, 1) * sombra_a
    if glow > 0:
        g = np.asarray(im.filter(ImageFilter.GaussianBlur(glow * px)), np.float32) / 255
        ga = np.clip(g * 1.5, 0, 1) * glow_a
        gc = np.array(_bgr(glow_color or color), np.float32)
        out[..., :3] = out[..., :3] * (1 - ga[..., None]) + gc * ga[..., None]
        out[..., 3] = out[..., 3] * (1 - ga) + ga
    col = np.array(_bgr(color), np.float32)
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + col * a[..., None]
    out[..., 3] = out[..., 3] * (1 - a) + a
    out[..., 3] *= 255
    res = (np.clip(out, 0, 255).astype(np.uint8), pad, w)
    _tc[key] = res
    return res


def _pega(dst, img, x0, y0, alpha=1.0):
    """Pega BGRA con la esquina superior izquierda en (x0, y0)."""
    h, w = img.shape[:2]
    PE.blit(dst, img, x0 + w / 2, y0 + h / 2, alpha)


def _unidad(W, H):
    """Unidad de los tamaños de texto: el alto en vertical (medidas del original); en 16:9 o 1:1, lado corto × 16/9,
    para que título y subtítulo midan lo mismo respecto al lado corto."""
    return H if PE.fmt(W, H) == "v" else min(W, H) * 16.0 / 9.0


# ----------------------------------------------------------------------------- título del gancho
# tamaños en fracción del ALTO, medidos: serif 0.031, grande 0.0625 (alto de mayúscula 0.044), chica 0.023
ESTILOS_TITULO = {
    "serif":  {"fuente": "serif",  "tam": 0.0272, "color": "#fbfa4e", "tracking": 0.0},
    "serif2": {"fuente": "serif",  "tam": 0.036, "color": "#fbfa4e", "tracking": 0.0},   # segunda frase del gancho (2 líneas iguales)
    "grande": {"fuente": "grande", "tam": 0.0625, "color": "#fbfa87", "tracking": -0.07},
    "chica":  {"fuente": "serif",  "tam": 0.0232, "color": "#fbf7ba", "tracking": 0.0},
}


def rd_titulo(frame, g, lf, W, H, seed, R):
    """lineas: [{"estilo": "serif|serif2|grande|chica", "palabras": [["texto", cuadro, "enfasis"?], ...]}]
    Cada palabra aparece por corte en su cuadro (relativo al start del gráfico) y ya en su posición final."""
    est = dict((k, dict(v)) for k, v in ESTILOS_TITULO.items())
    for k, v in g.get("estilos", {}).items():
        est.setdefault(k, {}).update(v)
    glow_c = g.get("glow_color", "#f2e500")
    glow = g.get("glow", 0.16)
    glow_a = g.get("glow_a", 0.55)
    enf_f = g.get("fuente_enfasis", "enfasis")
    enf_k = g.get("escala_enfasis", 1.04)
    interl = g.get("interlinea", 0.93)
    lineas = g["lineas"]
    U = _unidad(W, H)
    alturas = [est[l.get("estilo", "serif")]["tam"] * U * interl for l in lineas]
    y = g.get("y", 0.5) * H - sum(alturas) / 2
    for l, alto in zip(lineas, alturas):
        e = est[l.get("estilo", "serif")]
        px = int(round(e["tam"] * U))
        piezas, x = [], 0.0
        esp = _font(e["fuente"], px).getlength(" ")
        for w_ in l["palabras"]:
            enf = len(w_) > 2 and w_[2]
            fu = enf_f if enf else e["fuente"]
            ppx = int(round(px * enf_k)) if enf else px
            col = l.get("color", e["color"])
            img, pad, tw = _texto(w_[0], ppx, fu, col, e.get("tracking", 0), glow, glow_c, glow_a)
            piezas.append((img, pad, x, w_[1], ppx, fu))
            x += tw + esp * (1 + e.get("tracking", 0))
        ancho = x - esp * (1 + e.get("tracking", 0))
        x0 = g.get("x", 0.5) * W - ancho / 2
        cy = y + alto / 2
        for img, pad, px_, f0, ppx, fu in piezas:
            if lf >= f0:
                asc, desc = _font(fu, ppx).getmetrics()
                asc0, _ = _font(e["fuente"], px).getmetrics()
                # misma línea base para normal y énfasis
                base = cy + (asc0 - (asc0 + _font(e["fuente"], px).getmetrics()[1]) / 2)
                _pega(frame, img, int(round(x0 + px_ - pad)), int(round(base - asc - pad)))
        y += alto


# ----------------------------------------------------------------------------- subtítulo por bloques
def rd_subtitulos(frame, g, lf, W, H, seed, R):
    """bloques: [{"f": cuadro, "t": "frase"}, ...] (f relativo al start del gráfico). Un bloque dura hasta el siguiente;
    {"f": N, "t": ""} lo borra. Corte seco, una sola línea centrada en y = 0.74."""
    actual = None
    for b in g["bloques"]:
        if b["f"] <= lf:
            actual = b
    if not actual or not actual.get("t"):
        return
    px = int(round(g.get("tam", 0.0221) * _unidad(W, H)))
    img, pad, tw = _texto(actual["t"], px, g.get("fuente", "serif"), g.get("color", "#f6d310"), g.get("tracking", 0.0),
                          sombra=g.get("sombra", 0.05), sombra_color=g.get("sombra_color", "#5a3200"), sombra_a=g.get("sombra_a", 0.6))
    f = _font(g.get("fuente", "serif"), px)
    asc, desc = f.getmetrics()
    cy = actual.get("y", g.get("y", 0.74 if PE.fmt(W, H) == "v" else 0.84)) * H    # en 16:9 baja al tercio inferior
    _pega(frame, img, int(round(g.get("x", 0.5) * W - tw / 2 - pad)), int(round(cy - (asc + desc) / 2 - pad)))


# ----------------------------------------------------------------------------- fondo de retícula
_polvo = {}


def _reticula(W, H, paso, fondo="#1a1919", linea="#444343", grosor=2, polvo=0.5, semilla=0, i=0):
    """Retícula cuadrada centrada: paso en píxeles. Polvo: motas claras que cambian cada 2 cuadros."""
    f = np.full((H, W, 3), _bgr(fondo), np.uint8)
    col = _bgr(linea)
    cx, cy = W / 2, H / 2
    k = int(W / paso) + 2
    for n in range(-k, k + 1):
        x = int(round(cx + (n + 0.5) * paso))
        if 0 <= x < W:
            cv2.line(f, (x, 0), (x, H - 1), col, grosor)
    k = int(H / paso) + 2
    for n in range(-k, k + 1):
        y = int(round(cy + (n + 0.5) * paso))
        if 0 <= y < H:
            cv2.line(f, (0, y), (W - 1, y), col, grosor)
    f = cv2.GaussianBlur(f, (0, 0), 0.6)
    if polvo > 0:
        rng = np.random.default_rng(semilla * 977 + (i // 2) % 6)
        for _ in range(int(46 * polvo)):
            x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
            r = int(rng.integers(1, 3))
            v = int(rng.integers(70, 150))
            cv2.circle(f, (x, y), r, (v, v, v), -1, cv2.LINE_AA)
        for _ in range(int(5 * polvo)):
            x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
            a = rng.uniform(0, 6.28); L = int(rng.integers(6, 18))
            cv2.line(f, (x, y), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), (95, 95, 95), 1, cv2.LINE_AA)
    return f


# ----------------------------------------------------------------------------- fuga de luz
# Envolventes medidas (brillo medio del cuadro): suave = tarjeta del día (10 cuadros), fuerte = tarjeta del cartel (8 + cola).
FUGA_ENV = {
    "suave":  [0.75, 0.9, 1.0, 0.95, 0.62, 0.5, 0.6, 0.45, 0.36, 0.16, 0.06],
    "fuerte": [0.5, 0.8, 0.95, 1.1, 0.97, 0.92, 0.85, 0.88, 0.28, 0.2, 0.16, 0.16, 0.25, 0.45],
}
FUGA_COLOR = {   # (mancha, velo) por tramo, BGR
    "suave":  [((235, 215, 255), (70, 95, 70))],
    "fuerte": [((255, 190, 235), (200, 120, 150)), ((255, 225, 250), (235, 200, 235)), ((190, 235, 240), (150, 190, 185))],
}


def _fuga(f, i, modo="fuerte", fuerza=1.0, semilla=0):
    env = FUGA_ENV[modo]
    if i >= len(env):
        return f
    e = env[i] * fuerza
    H, W = f.shape[:2]
    w, h = W // 8, H // 8
    p = i / (len(env) - 1)
    cols = FUGA_COLOR[modo]
    mancha, velo = cols[0]
    if len(cols) > 1:
        mancha, velo = cols[0] if i < 2 else (cols[1] if i < 4 else cols[2])
    rng = np.random.default_rng(semilla + 5)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # mancha grande que entra por la izquierda y cae hacia abajo
    cx = (0.08 + 0.22 * p + rng.uniform(-.03, .03)) * w
    cy = (0.55 + 0.38 * p) * h
    rx, ry = (0.85 if modo == "suave" else 0.8) * w, (0.30 if modo == "suave" else 0.4) * h
    m = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 1.6)
    if modo == "suave":       # borde en diagonal como en el original (haz que sube hacia la derecha)
        m *= np.clip(1.25 - (xx / w) * 1.1, 0, 1)
    lay = np.zeros((h, w, 3), np.float32)
    for c in range(3):
        lay[..., c] = m * mancha[c] * min(e, 1.0) * 0.92 + velo[c] * min(e, 1.2) * (0.7 if modo == "suave" else 0.6)
    if e > 1.0:               # lavado casi blanco del cuadro más fuerte
        lay += 255 * (e - 1.0) * 1.3
    lay = cv2.resize(np.clip(lay, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    # mezcla «pantalla»: a + b·(255 − a)/255
    return cv2.add(f, cv2.multiply(lay, cv2.bitwise_not(f), scale=1 / 255))


def rd_fuga(frame, p, i, s, R):
    return _fuga(frame, i - p.get("start", 0), p.get("modo", "fuerte"), p.get("fuerza", 1.0), p.get("semilla", 0))


def _avance(i, dur, curva=1.0, doses=True):
    if doses:
        i = i // 2 * 2
    p = min(max(i / max(dur - 1, 1), 0), 1)
    return 1 - (1 - p) ** curva if curva != 1 else p


# ----------------------------------------------------------------------------- tarjeta «DÍA N»
def rd_tarjeta_dia(R, s, i, k):
    """texto: "DÍA 3"; etiqueta: "CLASES ANIMADAS". Medido: ancho del texto 0.37 W → 0.77 W en 41 cuadros (curva 1.25),
    retícula 54 → 86 px (la retícula crece menos que el texto: paralaje), todo a doses (12 fps)."""
    W, H = R.W, R.H
    dur = s["dur"]
    p = _avance(i, dur, s.get("curva", 1.25), s.get("doses", True))
    a0, a1 = s.get("ancho", [0.37, 0.77])
    g0, g1 = s.get("paso", [0.050, 0.080])
    fm = PE.fmt(W, H)
    Wr = W if fm == "v" else min(W, H)    # ancho de referencia: el texto no llena un cuadro apaisado
    cy0 = 0.4995 if fm == "v" else 0.45   # y sube un poco para no pisar el subtítulo (y 0.84)
    f = _reticula(W, H, (g0 + (g1 - g0) * p) * Wr, s.get("fondo", "#1a1919"), s.get("linea", "#444343"),
                  polvo=s.get("polvo", 0.5), semilla=k, i=i)
    ancho = (a0 + (a1 - a0) * p) * Wr
    color = s.get("color", "#ae74f8")
    fu = s.get("fuente", "condensada")
    base_px = 600
    img, pad, tw = _texto(s.get("texto", "DÍA 3"), base_px, fu, color, s.get("tracking", 0.0),
                          glow=0.05, glow_color=s.get("glow_color", color), glow_a=0.6)
    esc = ancho / tw
    # recorte vertical al alto real de las letras para centrar por la caja de tinta
    al = img[..., 3]
    ys = np.where(al.max(1) > 40)[0]
    img = img[max(ys.min() - pad // 2, 0):ys.max() + pad // 2]
    est = s.get("estira", 1.45)           # la fuente del original es más alta que Anton: se estira en vertical (alto/ancho medido 0.82)
    img = cv2.resize(img, None, fx=esc, fy=esc * est, interpolation=cv2.INTER_AREA if esc * est < 1 else cv2.INTER_LINEAR)
    PE.blit(f, img, s.get("x", 0.5) * W, s.get("y", cy0) * H, 1.0)
    et = s.get("etiqueta")
    if et:
        ew = ancho * s.get("ancho_etiqueta", 0.545)
        img2, pad2, tw2 = _texto(et, 160, s.get("fuente_etiqueta", "etiqueta"), s.get("color_etiqueta", "#ffffff"), -0.03,
                                 glow=0.12, glow_color=s.get("glow_etiqueta", "#cfd6ff"), glow_a=0.55)
        PE.blit(f, img2, s.get("x", 0.5) * W, s.get("y", cy0) * H, 1.0, ew / tw2)
    if s.get("fuga", "suave"):
        f = _fuga(f, i, s.get("fuga", "suave"), s.get("fuga_fuerza", 1.0), k)
    return f


# ----------------------------------------------------------------------------- tarjeta con cartel
_cart = {}


def rd_tarjeta_cartel(R, s, i, k):
    """src: imagen del cartel (2:3). Medido: ancho 0.616 W → 0.70 W en 96 cuadros (lineal), centro (0.5, 0.499),
    retícula 57 → 60 px, a doses; sombra suave, sin borde; entra con fuga de luz fuerte de 8 cuadros y sale por corte."""
    W, H = R.W, R.H
    dur = s["dur"]
    p = _avance(i, dur, s.get("curva", 1.0), s.get("doses", True))
    g0, g1 = s.get("paso", [0.0528, 0.0556])
    a0, a1 = s.get("ancho", [0.616, 0.70])
    path = s["src"] if os.path.isabs(s["src"]) else os.path.join(R.base, s["src"])
    if path not in _cart:
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(f"no pude abrir el cartel {path}")
        _cart[path] = im
    im = _cart[path]
    Wr, Wg, cy0 = W, W, 0.499
    if PE.fmt(W, H) != "v":               # fuera de vertical el cartel se ajusta al ALTO: llega al 70 % al final del
        Wg = min(W, H)                    # empuje y sube un poco, para dejar el subtítulo (y 0.84) libre debajo
        Wr = min(W, s.get("alto", 0.70) * H / (max(a0, a1) * im.shape[0] / im.shape[1]))
        cy0 = 0.41
    f = _reticula(W, H, (g0 + (g1 - g0) * p) * Wg, s.get("fondo", "#1a1919"), s.get("linea", "#444343"),
                  polvo=s.get("polvo", 0.5), semilla=k, i=i)
    pw = int(round((a0 + (a1 - a0) * p) * Wr))
    ph = int(round(pw * im.shape[0] / im.shape[1]))
    car = cv2.resize(im, (pw, ph), interpolation=cv2.INTER_AREA if pw < im.shape[1] else cv2.INTER_CUBIC)
    cx, cy = s.get("x", 0.5) * W, s.get("y", cy0) * H
    x0, y0 = int(round(cx - pw / 2)), int(round(cy - ph / 2))
    # sombra
    sa = s.get("sombra", 0.6)
    if sa > 0:
        blur = s.get("sombra_blur", 0.028) * Wg
        m = np.zeros((H, W), np.uint8)
        off = int(s.get("sombra_y", 0.006) * H)
        cv2.rectangle(m, (x0 - 6, y0 - 6 + off), (x0 + pw + 6, y0 + ph + 6 + off), 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), blur)
        m = cv2.convertScaleAbs(m, alpha=sa)
        f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(m)] * 3), scale=1 / 255)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + pw, W), min(y0 + ph, H)
    f[Y0:Y1, X0:X1] = car[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    b = s.get("borde", 0)
    if b:
        cv2.rectangle(f, (x0, y0), (x0 + pw - 1, y0 + ph - 1), _bgr(s.get("borde_color", "#ffffff")), int(b))
    if s.get("fuga", "fuerte"):
        f = _fuga(f, i, s.get("fuga", "fuerte"), s.get("fuga_fuerza", 1.0), k)
    return f


SHOTS = {"rd_tarjeta_dia": rd_tarjeta_dia, "rd_tarjeta_cartel": rd_tarjeta_cartel}
GFX = {"rd_titulo": rd_titulo, "rd_subtitulos": rd_subtitulos}
TRANS = {}
POST = {"rd_fuga": rd_fuga}
