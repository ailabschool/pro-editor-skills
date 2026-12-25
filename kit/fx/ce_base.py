"""comic-edit · base: papel, trama de puntos, rayado a pluma, contornos, cajas de texto, estallido de rayos,
emblema, periódico inventado, letras con video dentro y líneas láser. No registra escenas: lo usan
ce_comic.py (montaje 16:9) y ce_cenital.py (loop vertical). Todo en uint8 + OpenCV.

Diseños propios (no copies personajes ni marcas): emblema = hexágono con rayo, periódico = «LA GACETA IA».
"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
_C = {}

# ----------------------------------------------------------------------------- utilidades
def hexc(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def unidad(W, H):
    """Unidad de los tamaños «fracción del alto» del montaje (nativo 16:9): el alto en apaisado; en vertical y cuadrado
    0.95 x ancho, para que cajas, títulos, periódicos y viñetas quepan a lo ancho (las alturas siguen en fracción del alto)."""
    return H if PE is None or PE.fmt(W, H) == "h" else int(min(H, W * .95))

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(t, kind="out"):
    t = clamp(t)
    if kind == "out":
        return 1 - (1 - t) ** 3
    if kind == "in":
        return t ** 3
    if kind == "inout":
        return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
    if kind == "back":                      # rebote corto al llegar (cajas de texto, etiquetas)
        c = 1.70158
        return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
    return t

def fuente(nombre, px):
    """Anton (títulos condensados), Bangers (rótulo de cómic), o cualquier peso de Montserrat / ruta .ttf."""
    key = ("f", nombre, int(px))
    if key not in _C:
        p = {"Anton": os.path.join(FONTS, "ce", "Anton-Regular.ttf"),
             "Bangers": os.path.join(FONTS, "ce", "Bangers-Regular.ttf")}.get(nombre)
        if p is None:
            p = nombre if nombre.lower().endswith((".ttf", ".otf")) else os.path.join(FONTS, f"Montserrat-{nombre}.ttf")
        _C[key] = ImageFont.truetype(p, int(px))
    return _C[key]

def texto_mask(txt, px, fnt="Anton", tracking=0.0):
    """Máscara uint8 del texto, recortada a su caja de tinta."""
    key = ("tm", txt, int(px), fnt, tracking)
    if key not in _C:
        f = fuente(fnt, px)
        tr = tracking * px
        xs, x = [], 0.0
        for ch in txt:
            xs.append(x); x += f.getlength(ch) + tr
        asc, desc = f.getmetrics()
        im = Image.new("L", (int(x) + int(px), asc + desc + int(px * .4)), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(txt, xs):
            d.text((px * .25 + cx, px * .1), ch, font=f, fill=255)
        a = np.asarray(im)
        ys, xs_ = np.where(a > 8)
        if len(ys) == 0:
            a = np.zeros((4, 4), np.uint8)
        else:
            a = a[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]
        _C[key] = np.ascontiguousarray(a)
    return _C[key]

def over(dst, src, a):
    """dst = src sobre dst con alfa uint8 (1 canal). In place."""
    a3 = cv2.merge([a, a, a])
    cv2.add(cv2.multiply(src, a3, scale=1 / 255.0), cv2.multiply(dst, cv2.bitwise_not(a3), scale=1 / 255.0), dst=dst)
    return dst

def over_color(dst, color, a):
    return over(dst, np.full_like(dst, color), a)

def pega(dst, bgr, a, x0, y0):
    """Pega un parche (bgr + alfa) con su esquina en (x0, y0), recortando a los bordes."""
    H, W = dst.shape[:2]
    h, w = a.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xb <= xa or yb <= ya:
        return
    sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    roi = dst[ya:yb, xa:xb]
    over(roi, bgr[sl] if not isinstance(bgr, tuple) else np.full(roi.shape, bgr, np.uint8), np.ascontiguousarray(a[sl]))

def warp_capa(bgr, a, q, W, H):
    """Proyecta un parche (bgr, alfa) al cuadrilátero q (4 esquinas destino). Devuelve (bgr, alfa) del tamaño del cuadro."""
    h, w = a.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q))
    return (cv2.warpPerspective(bgr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE),
            cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT))

def quad3d(w, h, W, H, cx, cy, s=1.0, rz=0.0, rx=0.0, ry=0.0, foco=1.6):
    """Esquinas en pantalla de un rectángulo w×h (px) centrado en (cx, cy) fracción, con giro 3D en grados."""
    pts = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], np.float64) * s
    a, b, c = math.radians(rx), math.radians(ry), math.radians(rz)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    p = pts @ (Ry @ Rx @ Rz).T
    f = foco * max(W, H)
    k = f / (f + p[:, 2])
    return np.stack([p[:, 0] * k + cx * W, p[:, 1] * k + cy * H], 1).astype(np.float32)

def brillo(f, capa, sigma=18, gain=1.0):
    """Suma un resplandor de `capa` (BGR o 1 canal) calculado a 1/4 de resolución."""
    H, W = f.shape[:2]
    sm = cv2.resize(capa, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(sigma / 4, .6))
    g = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    if g.ndim == 2:
        g = cv2.merge([g, g, g])
    cv2.addWeighted(f, 1, g, gain, 0, dst=f)
    return f

def cuadro_src(R, src, t, W, H, flip=False, zoom=1.0, cx=.5, cy=.5):
    """Cuadro de una fuente (video o imagen) en `t` s, recortado a W×H (cover) alrededor de (cx, cy)."""
    im = R.source(src).frame(t)
    if flip:
        im = cv2.flip(im, 1)
    h, w = im.shape[:2]
    sc = max(W / w, H / h) * zoom
    nw, nh = int(math.ceil(w * sc)), int(math.ceil(h * sc))
    im = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_LINEAR if sc > 1 else cv2.INTER_AREA)
    x0 = int(clamp(cx * nw - W / 2, 0, nw - W)); y0 = int(clamp(cy * nh - H / 2, 0, nh - H))
    return np.ascontiguousarray(im[y0:y0 + H, x0:x0 + W])

# ----------------------------------------------------------------------------- papel
def ruido(W, H, celda, seed, oct=3):
    """Ruido suave uint8 (suma de octavas de ruido interpolado)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32); amp, tot = 1.0, 0.0
    for o in range(oct):
        c = max(int(celda / 2 ** o), 2)
        n = rng.random((H // c + 2, W // c + 2), dtype=np.float32)
        acc += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= .5
    return np.clip(acc / tot * 255, 0, 255).astype(np.uint8)

def papel(W, H, color="#fdf6c7", seed=1, fibra=.10, arrugas=0.0):
    """Papel con fibra fina y, si arrugas > 0, pliegues facetados (papel arrugado). Cacheado."""
    key = ("papel", W, H, color, seed, fibra, arrugas)
    if key in _C:
        return _C[key]
    rng = np.random.default_rng(seed)
    base = np.full((H, W, 3), hexc(color), np.uint8)
    n = rng.normal(128, 46, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), .8), (W, H))
    m = cv2.addWeighted(n, fibra, ruido(W, H, 90, seed + 1), fibra * .8, 255 * (1 - fibra * .9))
    if arrugas > 0:
        # pliegues: mosaico de Voronoi con una pendiente de luz distinta por faceta + aristas claras/oscuras
        sw, sh = W // 4, H // 4
        npts = 46
        pts = np.stack([rng.uniform(0, sw, npts), rng.uniform(0, sh, npts)], 1).astype(np.float32)
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
        d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
        idx = np.argmin(d, -1)
        gx, gy = rng.uniform(-1, 1, npts).astype(np.float32), rng.uniform(-1, 1, npts).astype(np.float32)
        sh_ = (xx - pts[idx, 0]) * gx[idx] + (yy - pts[idx, 1]) * gy[idx]
        sh_ = sh_ / (np.abs(sh_).max() + 1e-6)
        fac = np.clip(128 + sh_ * 150, 0, 255).astype(np.uint8)
        fac = cv2.GaussianBlur(fac, (0, 0), 1.2)
        ed = cv2.Laplacian(idx.astype(np.float32), cv2.CV_32F)
        ed = cv2.GaussianBlur((np.abs(ed) > 0).astype(np.float32), (0, 0), .9)
        fac = np.clip(fac.astype(np.float32) + ed * 60, 0, 255).astype(np.uint8)
        fac = cv2.resize(fac, (W, H), interpolation=cv2.INTER_CUBIC)
        m = cv2.addWeighted(m, 1.0, fac, arrugas * .55, -128 * arrugas * .55)
    out = cv2.multiply(base, cv2.merge([m, m, m]), scale=1 / 255.0)
    _C[key] = out
    return out

def tinta_textura(W, H, seed=3, fuerza=.5):
    """Máscara 0–255 de «tinta gastada»: casi todo 255 con motas y raspones finos donde la tinta no agarró.
    Multiplica el alfa de texto/emblema para que se vea impreso."""
    key = ("tinta", W, H, seed, fuerza)
    if key not in _C:
        rng = np.random.default_rng(seed)
        sp = rng.random((H // 3, W // 3), dtype=np.float32)
        sp = cv2.GaussianBlur(sp, (0, 0), 1.1)
        lo = ruido(W // 3, H // 3, 60, seed, 3).astype(np.float32) / 255       # zonas donde se concentra el desgaste
        m = (sp + (lo - .5) * .22 < .47 - .02 / max(fuerza, .05)).astype(np.uint8) * 255
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), .6), (W, H), interpolation=cv2.INTER_LINEAR)
        _C[key] = cv2.subtract(np.full((H, W), 255, np.uint8), cv2.multiply(m, min(fuerza * 2.2, 1.0)))
    return _C[key]

# ----------------------------------------------------------------------------- trama de puntos y rayado
def pantalla_puntos(W, H, celda=12, ang=45.0):
    """Pantalla de semitono (umbral uint8). Compara: puntos = oscuridad > pantalla."""
    key = ("pp", W, H, round(celda, 2), ang)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = math.radians(ang)
        u = (xx * math.cos(a) + yy * math.sin(a)) * (2 * math.pi / celda)
        v = (-xx * math.sin(a) + yy * math.cos(a)) * (2 * math.pi / celda)
        _C[key] = ((np.cos(u) * np.cos(v) * .5 + .5) * 253 + 1).astype(np.uint8)
    return _C[key]

def trama(gris, celda=12, ang=45.0, suave=True):
    """Semitono: devuelve máscara 0–255 de puntos (255 = tinta) a partir de un gris (0 negro … 255 blanco)."""
    H, W = gris.shape[:2]
    osc = cv2.bitwise_not(gris)
    m = cv2.compare(osc, pantalla_puntos(W, H, celda, ang), cv2.CMP_GT)
    if suave:
        m = cv2.GaussianBlur(m, (0, 0), max(celda / 14, .6))
    return m

def pantalla_rayas(W, H, paso=9, ang=-45.0, fase=0.0):
    key = ("pr", W, H, round(paso, 2), ang, round(fase, 2))
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a = math.radians(ang)
        u = (xx * math.cos(a) + yy * math.sin(a) + fase) / paso
        _C[key] = (np.abs((u - np.floor(u)) - .5) * 2 * 253 + 1).astype(np.uint8)      # triángulo 0..1
    return _C[key]

def rayado(tono, paso=9, ang=-45.0, fase=0.0):
    """Rayado a pluma (hatching): líneas más gruesas donde `tono` (0–255) es mayor. Máscara 0–255."""
    H, W = tono.shape[:2]
    return cv2.compare(tono, pantalla_rayas(W, H, paso, ang, fase), cv2.CMP_GT)

def comic_bn(img, celda=10, color_tinta=(20, 16, 22), color_papel=(238, 236, 232), ang=45.0, gamma=1.0):
    """Foto → semitono a dos tintas (tinta sobre papel)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    if gamma != 1.0:
        lut = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)], np.uint8)
        g = cv2.LUT(g, lut)
    m = trama(g, celda, ang)
    out = np.full(g.shape + (3,), color_papel, np.uint8)
    return over_color(out, color_tinta, m)

def tinte_plano(img, color, celda=9, fondo_osc=.28, ang=45.0):
    """Retrato/fondo con tinte de color plano: sombras = color oscurecido, luces = color, unidas por trama de puntos."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    g = cv2.equalizeHist(g)
    m = trama(g, celda, ang)
    c = np.array(color, np.float32)
    out = np.full(g.shape + (3,), tuple(int(v) for v in c), np.uint8)
    return over_color(out, tuple(int(v * fondo_osc) for v in c), m)

# ----------------------------------------------------------------------------- recortes
def contorno(mask, px):
    """Máscara engordada `px` (contorno grueso alrededor de un recorte)."""
    k = max(int(px), 1)
    sm = cv2.resize(mask, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 1, k + 1))
    d = cv2.dilate(sm, ker)
    d = cv2.GaussianBlur(d, (0, 0), 1.0)
    d = cv2.threshold(d, 110, 255, cv2.THRESH_BINARY)[1]
    d = cv2.GaussianBlur(d, (0, 0), .8)
    return cv2.resize(d, (mask.shape[1], mask.shape[0]), interpolation=cv2.INTER_LINEAR)

def limpia_matte(m, suave=2.0, mayor=True):
    """Matte limpio: umbral, se queda con la mancha más grande (quita cabezas de terceros) y suaviza el borde."""
    m = cv2.GaussianBlur(m, (0, 0), suave)
    m = cv2.threshold(m, 120, 255, cv2.THRESH_BINARY)[1]
    if mayor:
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        if n > 2:
            m = np.where(lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
    return cv2.GaussianBlur(m, (0, 0), 1.0)

def desplaza(mask, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(mask, M, (mask.shape[1], mask.shape[0]))

# ----------------------------------------------------------------------------- cajas de texto de cómic
def caja_texto(lineas, px, fill="#f6a31c", tinta="#2a1416", fnt="Bangers", pad=.45, borde=.09, sombra=.14,
               tracking=.04, irregular=3):
    """Caja de texto tipo caption: relleno plano, contorno negro grueso, sombra dura desplazada y letra de rótulo.
    Devuelve (bgr, alfa). `irregular` = px de temblor en las esquinas (trazo a mano)."""
    if isinstance(lineas, str):
        lineas = [lineas]
    key = ("caja", tuple(lineas), int(px), fill, tinta, fnt, pad, borde, sombra, tracking, irregular)
    if key in _C:
        return _C[key]
    ms = [texto_mask(t, px, fnt, tracking) for t in lineas]
    tw = max(m.shape[1] for m in ms)
    lh = int(px * 1.02)
    th = lh * len(ms)
    p, b, s = int(px * pad), max(int(px * borde), 2), int(px * sombra)
    w, h = tw + 2 * p + 2 * b, th + int(1.3 * p) + 2 * b
    bgr = np.zeros((h + s + 8, w + s + 8, 3), np.uint8)
    a = np.zeros((h + s + 8, w + s + 8), np.uint8)
    rnd = random.Random(PE.hash_estable(tuple(lineas)) & 0xffff)
    j = lambda: rnd.uniform(-irregular, irregular)
    box = np.array([[4 + j(), 4 + j()], [4 + w + j(), 4 + j()], [4 + w + j(), 4 + h + j()], [4 + j(), 4 + h + j()]], np.int32)
    tc, fc = hexc(tinta), hexc(fill)
    cv2.fillPoly(a, [box + s], 255, cv2.LINE_AA); cv2.fillPoly(bgr, [box + s], tc, cv2.LINE_AA)      # sombra dura
    cv2.fillPoly(a, [box], 255, cv2.LINE_AA); cv2.fillPoly(bgr, [box], fc, cv2.LINE_AA)
    cv2.polylines(bgr, [box], True, tc, b, cv2.LINE_AA); cv2.polylines(a, [box], True, 255, b, cv2.LINE_AA)
    for n, m in enumerate(ms):
        x0 = 4 + b + p + (tw - m.shape[1]) // 2
        y0 = 4 + b + int(.65 * p) + n * lh + (lh - m.shape[0]) // 2
        roi = bgr[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
        over(roi, np.full_like(roi, tc), m)
    _C[key] = (bgr, a)
    return _C[key]

def pon_caja(f, caja, cx, cy, rz=0.0, s=1.0, rx=0.0, ry=0.0):
    """Dibuja una caja (bgr, alfa) centrada en (cx, cy) fracción del cuadro, con giro."""
    H, W = f.shape[:2]
    bgr, a = caja
    q = quad3d(a.shape[1], a.shape[0], W, H, cx, cy, s, rz, rx, ry)
    wb, wa = warp_capa(bgr, a, q, W, H)
    over(f, wb, wa)

# ----------------------------------------------------------------------------- fondo rojo de estallido y líneas de luz
def fondo_plano(W, H, color="#e62b22", esquinas=.30, seed=0):
    """Fondo plano con viñeta de «pantalla redondeada» (esquinas oscurecidas) y un grano leve."""
    key = ("fp", W, H, color, esquinas, seed)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = np.abs(xx - W / 2) / (W / 2), np.abs(yy - H / 2) / (H / 2)
        d = (dx ** 4 + dy ** 4) ** .25
        m = 1 - esquinas * np.clip((d - .86) / .22, 0, 1) ** 1.5
        m = m * (1.10 - .10 * np.clip(d, 0, 1))                    # centro algo más luminoso (bruma de pantalla)
        c = np.array(hexc(color), np.float32)
        _C[key] = np.clip(m[..., None] * c + (1 - np.clip(d, 0, 1))[..., None] * 10, 0, 255).astype(np.uint8)
    return _C[key]

def rayos_estallido(W, H, cx=.5, cy=.5, n=13, anillos=2, seed=5, grosor=3, giro=0.0, escala=1.0):
    """Estallido de cómic: rayos de velocidad sueltos desde un centro (tramos de largo desigual) y uno o dos
    contornos de estrella dentada (globo de impacto). Devuelve máscara uint8.
    Sustituye la telaraña del original por un signo genérico de impacto: NO dibujes anillos concéntricos unidos a los rayos."""
    m = np.zeros((H, W), np.uint8)
    rnd = random.Random(seed)
    X, Y = cx * W, cy * H
    Rm = math.hypot(W, H) * escala
    for _ in range(n * 2):
        a = rnd.uniform(0, 2 * math.pi) + giro
        r0 = rnd.uniform(.16, .45) * Rm; r1 = r0 + rnd.uniform(.12, .9) * Rm
        cv2.line(m, (int(X + r0 * math.cos(a)), int(Y + r0 * math.sin(a))),
                 (int(X + r1 * math.cos(a)), int(Y + r1 * math.sin(a))), 255, rnd.choice([grosor - 1, grosor, grosor + 1]), cv2.LINE_AA)
    for k in range(anillos):
        puntas = rnd.randint(11, 15)
        rr = Rm * (.085 + .06 * k)
        pts = []
        for j in range(puntas * 2):
            a = math.pi * j / puntas + giro * (1 + k)
            r = rr * (rnd.uniform(1.25, 1.7) if j % 2 == 0 else rnd.uniform(.8, 1.0))
            pts.append((int(X + r * math.cos(a)), int(Y + r * math.sin(a) * .8)))
        cv2.polylines(m, [np.array(pts, np.int32)], True, 255, grosor, cv2.LINE_AA)
    return m

def linea_laser(m, p0, p1, seed=0, quiebre=6.0, grosor=3, segs=40):
    """Dibuja en la máscara una línea eléctrica (quebrada) de p0 a p1 en px."""
    rnd = random.Random(seed)
    x0, y0 = p0; x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0) + 1e-6
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts = []
    for k in range(segs + 1):
        t = k / segs
        o = rnd.gauss(0, quiebre) if 0 < k < segs else 0
        pts.append((int(x0 + (x1 - x0) * t + nx * o), int(y0 + (y1 - y0) * t + ny * o)))
    cv2.polylines(m, [np.array(pts, np.int32)], False, 255, grosor, cv2.LINE_AA)
    return m

def luz_lineas(f, m, color=(170, 200, 255), sigma=14, gain=1.3):
    """Compone una máscara de líneas como luz: núcleo blanco + resplandor de color."""
    g = cv2.merge([cv2.multiply(m, c / 255.0) for c in color])
    brillo(f, g, sigma, gain)
    brillo(f, g, sigma * 3, gain * .5)
    over_color(f, (255, 255, 255), m)
    return f

# ----------------------------------------------------------------------------- emblema propio (hexágono + rayo)
def emblema_pts(r=1.0):
    """Polígonos del emblema en coordenadas unitarias: (hexágono exterior, hexágono interior, rayo)."""
    hx = [(r * math.cos(math.radians(60 * k - 90)), r * math.sin(math.radians(60 * k - 90))) for k in range(6)]
    hi = [(x * .80, y * .80) for x, y in hx]
    rayo = [(.14, -.66), (-.34, .06), (-.04, .06), (-.18, .66), (.36, -.12), (.05, -.12), (.26, -.66)]
    return hx, hi, [(x * r, y * r) for x, y in rayo]

def emblema_mask(size, picos=True):
    """Emblema como máscara uint8 (size×size): anillo hexagonal + rayo + 6 picos."""
    key = ("emb", size, picos)
    if key not in _C:
        m = np.zeros((size, size), np.uint8)
        c, R = size / 2, size * (.36 if picos else .47)
        hx, hi, ry = emblema_pts()
        P = lambda pts, k=1.0: np.array([[c + x * R * k, c + y * R * k] for x, y in pts], np.int32)
        cv2.fillPoly(m, [P(hx)], 255, cv2.LINE_AA)
        cv2.fillPoly(m, [P(hi)], 0, cv2.LINE_AA)
        cv2.fillPoly(m, [P(ry, .92)], 255, cv2.LINE_AA)
        if picos:
            for k in range(6):
                a = math.radians(60 * k - 60)
                b0, b1 = a - .16, a + .16
                tri = [(1.02 * math.cos(b0), 1.02 * math.sin(b0)), (1.34 * math.cos(a), 1.34 * math.sin(a)), (1.02 * math.cos(b1), 1.02 * math.sin(b1))]
                cv2.fillPoly(m, [P(tri)], 255, cv2.LINE_AA)
        _C[key] = m
    return _C[key]

# ----------------------------------------------------------------------------- periódico inventado
_LOREM = ("la inteligencia artificial llega a las aulas y a los talleres de la ciudad mientras miles de personas aprenden a "
          "trabajar con ella sin escribir código los maestros preparan clases en minutos los equipos automatizan reportes y "
          "los negocios pequeños atienden a sus clientes de día y de noche el reto ya no es la herramienta sino saber qué "
          "pedirle y cómo revisar lo que entrega dicen quienes ya la usan todos los días en su trabajo").split()

_NOCHE = ("en la cabina de la esquina suena un teléfono a las tres de la mañana y nadie sabe quién contesta los vecinos dicen que no da consejos "
          "que no pregunta el nombre y que tampoco cuelga primero hay quien llama porque no duerme quien se acaba de mudar y quien solo quería "
          "oír que alguien estaba del otro lado la compañía asegura que esa línea se dio de baja hace años pero el aparato sigue tibio")

def periodico(w=900, h=1240, cabecera="LA GACETA IA", titular="LA IA YA ESTÁ AQUÍ", foto=None, seed=1,
              color_cab="#1c1b1a", papel_color="#efe9da", sub="EDICIÓN DEL FUTURO · TIJUANA, B. C.", columnas=None, texto=None):
    """Página de periódico inventada (cabecera propia, titular, foto y columnas de texto). BGR uint8, cacheada.
    `foto`: imagen BGR opcional para el recuadro (se imprime en semitono)."""
    key = ("per", w, h, cabecera, titular, seed, color_cab, papel_color, sub, tuple(columnas or ()), texto, None if foto is None else foto.tobytes()[:64])
    if key in _C:
        return _C[key]
    pg = papel(w, h, papel_color, seed + 20, fibra=.12).copy()
    tinta = (34, 30, 30)
    mg = int(w * .055)
    cv2.rectangle(pg, (mg, int(h * .045)), (w - mg, int(h * .048) + 2), tinta, -1)
    # cabecera: barra con el nombre calado en blanco
    y0, y1 = int(h * .06), int(h * .165)
    cv2.rectangle(pg, (mg, y0), (w - mg, y1), hexc(color_cab), -1)
    tm = texto_mask(cabecera, int((y1 - y0) * .74), "Anton", .02)
    sc = min(1.0, (w - 2 * mg - 40) / tm.shape[1])
    if sc < 1:
        tm = cv2.resize(tm, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    pega(pg, (240, 236, 228), tm, w / 2 - tm.shape[1] / 2, (y0 + y1) / 2 - tm.shape[0] / 2)
    sm = texto_mask(sub, int(h * .013), "SemiBold", .12)
    pega(pg, tinta, sm, mg, y1 + int(h * .008))
    cv2.rectangle(pg, (mg, y1 + int(h * .03)), (w - mg, y1 + int(h * .03) + 1), tinta, -1)
    # titular
    ty = y1 + int(h * .045)
    hm = texto_mask(titular, int(h * .058), "Anton", .01)
    sc = min(1.0, (w - 2 * mg) / hm.shape[1])
    if sc < 1:
        hm = cv2.resize(hm, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    pega(pg, tinta, hm, mg, ty)
    # foto
    fy0 = ty + hm.shape[0] + int(h * .025); fy1 = fy0 + int(h * .30)
    fw = w - 2 * mg
    if foto is not None:
        ph = cv2.resize(foto, (fw, fy1 - fy0), interpolation=cv2.INTER_AREA)
        pg[fy0:fy1, mg:mg + fw] = comic_bn(ph, 5, (40, 36, 38), (214, 208, 196))
    else:
        cv2.rectangle(pg, (mg, fy0), (w - mg, fy1), (70, 66, 66), -1)
    cv2.rectangle(pg, (mg, fy0), (w - mg, fy1), tinta, 2)
    # columnas de texto
    rnd = random.Random(seed)
    cols = 4; gap = int(w * .022)
    cw = (fw - gap * (cols - 1)) // cols
    fpx = max(int(h * .0125), 9)
    f = fuente("Medium", fpx)
    im = Image.fromarray(pg); d = ImageDraw.Draw(im)
    for c in range(cols):
        x = mg + c * (cw + gap); y = fy1 + int(h * .03)
        if columnas:
            d.text((x, y), columnas[c % len(columnas)], font=fuente("ExtraBold", int(fpx * 1.25)), fill=tinta[::-1]); y += int(fpx * 2.1)
        elif c in (0, 2):
            d.text((x, y), rnd.choice(["APRENDER", "TRABAJO", "FUTURO", "AULA"]) + " " + rnd.choice(["HOY", "CON IA", "NUEVO"]),
                   font=fuente("ExtraBold", int(fpx * 1.25)), fill=tinta[::-1]); y += int(fpx * 2.1)
        pal = (texto or _NOCHE).split() if columnas else _LOREM
        k = rnd.randrange(len(pal))
        while y < h - int(h * .05):
            line = ""
            while True:
                wd = pal[k % len(pal)]
                if d.textlength(line + " " + wd, font=f) > cw:
                    break
                line = (line + " " + wd).strip(); k += 1
            d.text((x, y), line, font=f, fill=(52, 48, 48)); y += int(fpx * 1.42)
    pg = np.asarray(im).copy()
    _C[key] = pg
    return pg

# ----------------------------------------------------------------------------- letras apiladas con video dentro
def bloque_tipo(lineas, ancho, fnt="Anton", gap=.04, tracking=0.0):
    """Líneas apiladas y JUSTIFICADAS al mismo ancho (cada línea se escala para llenar `ancho` px).
    Devuelve máscara uint8 del bloque."""
    key = ("bt", tuple(lineas), int(ancho), fnt, gap, tracking)
    if key not in _C:
        filas = []
        for t in lineas:
            m = texto_mask(t, 300, fnt, tracking)
            sc = ancho / m.shape[1]
            filas.append(cv2.resize(m, (int(ancho), max(int(m.shape[0] * sc), 2)), interpolation=cv2.INTER_AREA))
        g = int(ancho * gap)
        H = sum(f.shape[0] for f in filas) + g * (len(filas) - 1)
        out = np.zeros((H, int(ancho)), np.uint8); y = 0
        for f in filas:
            out[y:y + f.shape[0]] = f; y += f.shape[0] + g
        _C[key] = out
    return _C[key]

SHOTS, GFX, TRANS, POST = {}, {}, {}, {}
