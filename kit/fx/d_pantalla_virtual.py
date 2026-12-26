"""Plugin d_pantalla_virtual: tramo 16.125-30.000 s del original (cuadros 387-719).

Escenas replicadas (medidas en references/DgseSddIpQy/segmentos/seg2.md y SINTESIS.md):
  POST  pintura            estallido de pintura/tinta rosa-crema a caballo de un corte (1 f antes + 3 f después)
  SHOTS tarjeta_marca      tarjeta crema con marca que se decodifica, empuje, golpe a 0.656x y glifo-paralelogramo
  TRANS glifo_mascara      el paralelogramo del glifo se vuelve máscara que revela el plano siguiente en 2 cuadros
  SHOTS pantalla_virtual   cámara virtual sobre una página web falsa en un plano 3D (86 f, 6 cortes internos, látigo, HUD 16mm)
  SHOTS ventana_losetas    1 ventana 4:3 que se llena por losetas 4x3 en orden de lectura mientras se desliza
  POST  deslizar           entrada deslizada del bloque 4:3 (-170 px en 8 f, primer cuadro fantasma)
  SHOTS ajedrez            tablero/piezas de ajedrez generados (peones, macro con bokeh, rey en silueta)
  GFX   hud_ajedrez        arcos punteados con flechas, coordenadas mono con cuadritos, línea de barrido cian
  GFX   marca_fondo        rótulo gigante de marca recortado arriba (telón de escenario)
  GFX   nombre_pantalla    nombre en pantalla de escenario con separación RGB y brillo azul-violeta
  GFX   rotulo_43          rótulo documental (nombre itálico dorado serif + cargo en versalitas)
  POST  ovalo              viñeta ovalada fuerte (entrevistas con piel cálida)
Todo el material es generado o de dominio público; sin marcas ni personas reconocibles.
"""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PE = globals().get("PE")   # el cargador del motor inyecta PE antes de ejecutar el módulo


def _pe():
    global PE
    if PE is None:
        import sys
        PE = sys.modules.get("__main__")
        if not hasattr(PE, "grade"):
            import proedit as P
            PE = P
    return PE


SERIF = PE.fsis("DejaVuSerif.ttf")
SERIF_B = PE.fsis("DejaVuSerif-Bold.ttf")
SERIF_I = PE.fsis("DejaVuSerif-BoldItalic.ttf")
MONO = PE.fsis("DejaVuSansMono.ttf")
_fc = {}


def F(path, px):
    k = (path, px)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, px)
    return _fc[k]


def hexc(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def oval_vig(W, H, edge=0.47, rx=.62, ry=.72):
    """Máscara de viñeta ovalada (1 en el centro, `edge` en las esquinas)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * rx)) ** 2 + ((yy - H / 2) / (H * ry)) ** 2)
    m = 1 - (1 - edge) * np.clip((d - .55) / .75, 0, 1) ** 1.3
    return m[..., None]


_vig = {}


def apply_vig(f, edge=.47, rx=.62, ry=.72):
    H, W = f.shape[:2]
    k = (W, H, edge, rx, ry)
    if k not in _vig:
        _vig[k] = oval_vig(W, H, edge, rx, ry)
    return np.clip(f.astype(np.float32) * _vig[k], 0, 255).astype(np.uint8)


def noise(H, W, seed, scale=8):
    """Ruido suave multi-octava 0..1 (para nubes de pintura)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0
    for o in range(4):
        s = max(2, int(scale * 2 ** o))
        n = rng.random((s, int(s * W / H) + 1)).astype(np.float32)
        acc += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp
        amp *= .5
    return np.clip(acc / tot, 0, 1)


# ============================================================================ 1. pintura (POST)
def post_pintura(frame, p, i, s, R):
    """Estallido de pintura/tinta orgánica (T2, 16.833-16.958). Parámetros: `phase` del primer cuadro
    del POST (0 = último cuadro del saliente). Fase 0: nube rosa #c86a8a y crema entra por los dos bordes,
    tiñe al sujeto de rojo (luma +14). Fase 1: tercio izquierdo + esquina inferior derecha. Fase 2: solo
    borde izquierdo. Fase 3: limpio. Mezcla screen al ~70 %."""
    ph = p.get("phase", 0) + i - p.get("start", 0)
    if ph > 2:
        return frame
    H, W = frame.shape[:2]
    h2, w2 = H // 4, W // 4
    n = noise(h2, w2, 11 + ph, 5)
    xx = np.linspace(0, 1, w2)[None, :]
    yy = np.linspace(0, 1, h2)[:, None]
    if ph == 0:
        reach = np.maximum(np.clip((.38 - xx) / .38, 0, 1), np.clip((xx - .62) / .38, 0, 1))
        tint = .22
    elif ph == 1:
        reach = np.maximum(np.clip((.36 - xx) / .36, 0, 1), np.clip((xx - .72) / .28, 0, 1) * np.clip((yy - .45) / .55, 0, 1))
        tint = .08
    else:
        reach = np.clip((.16 - xx) / .16, 0, 1)
        tint = 0
    m = np.clip((n * 1.5 + reach * 1.3 - 1.25) * 3, 0, 1).astype(np.float32)
    det = noise(h2, w2, 31 + ph, 22)
    cream = (det > .55).astype(np.float32) * m
    m = cv2.resize(m, (W, H))[..., None]
    cream = cv2.resize(cv2.GaussianBlur(cream, (0, 0), 1.2), (W, H))[..., None]
    f = frame.astype(np.float32)
    if tint:
        red = f.copy(); red[..., 2] = np.clip(red[..., 2] * 1.35 + 30, 0, 255); red[..., 0] *= .8
        f = f * (1 - tint) + red * tint
    pink = np.array(hexc("#c86a8a"), np.float32)
    cr = np.array(hexc("#e8d8c0"), np.float32)
    layer = pink * (1 - cream) + cr * cream
    scr = 255 - (255 - f) * (255 - layer) / 255
    f = f * (1 - m * .72) + scr * (m * .72)
    return np.clip(f, 0, 255).astype(np.uint8)


# ============================================================================ 2. tarjeta de marca (SHOT)
GLYPHS = "ABCDEFGHJKLMNOPRSTUVWXYZ"


def _wordmark(text, px, scramble=None, visible=None, slash_mode=0, slash_stretch=1.0):
    """Dibuja la palabra de marca (Montserrat Bold, tinta azul marino) en L. scramble = {idx: char}.
    slash_mode 1: el glifo '\\' se rellena como paralelogramo sesgado; 2: además se estira."""
    f = _pe().font("Bold", px)
    tr = .06 * px
    xs, x = [], 0
    for ch in text:
        xs.append(x); x += f.getlength(ch) + tr
    w = int(x) + px
    im = Image.new("L", (w + 2 * px, int(px * 1.5)), 0)
    d = ImageDraw.Draw(im)
    asc = f.getmetrics()[0]
    boxes = []
    for j, (ch, cx) in enumerate(zip(text, xs)):
        if visible is not None and j not in visible and ch != "\\":
            continue
        c = scramble.get(j, ch) if scramble else ch
        X = px + cx
        if ch == "\\" and slash_mode:
            cw = f.getlength("\\")
            top, bot = px * .5 - asc * .72 + asc * .26, px * .5 + asc * .26 + asc * .02
            top = int(px * .23); bot = int(px * .23 + asc * .73)
            sk = (bot - top) * math.tan(math.radians(15))
            ww = cw * 1.7 * slash_stretch
            x0 = X - cw * .2
            d.polygon([(x0, top), (x0 + ww, top), (x0 + ww + sk, bot), (x0 + sk, bot)], fill=255)
            boxes.append((x0, top, x0 + ww + sk, bot))
            continue
        d.text((X, 0), c, font=f, fill=255)
    return np.asarray(im, np.float32) / 255, boxes


def _wm_k(W, H):
    """Vertical/cuadrado: la marca ocupa 1.4x más ancho (0.84-0.95 W en el empuje, 0.63 W asentada)."""
    return 1.0 if _pe().fmt(W, H) == "h" else 1.4


def shot_tarjeta_marca(R, s, i, k):
    """Tarjeta crema con marca que se DECODIFICA (T3, 17.458-17.917, 12 f).
    Medido: fondo #b3afa5 con viñeta ovalada (esquinas ~74 %); tinta #0a141b con franja cian/azul de 6-8 px
    a la izquierda; f0-f2 glifos al azar + fantasmas horizontales (-30/-15 px, alfa .3/.5); f3 palabra entera
    al ~63 % del ancho; empuje 1.108, 1.048, 1.033, 1.027; f6 golpe a 0.656x (ancho final ~47 % W, centro
    y ~0.49 H); deriva 1.005/f; f9 la barra se rellena como paralelogramo de 15°; f11 se estira x1.31."""
    W, H = R.W, R.H
    text = s.get("text", "AI LAB\\SCHOOL")
    i = min(i, 13)
    widths = [.60, .61, .62, .63, .66, .68, .446, .448, .450, .452, .454, .456, .458, .46]
    widths = [w_ * _wm_k(W, H) for w_ in widths]
    rng = random.Random(7 + i)
    n = len(text)
    vis = {0: {0}, 1: {0, 1, 2}, 2: set(range(6))}.get(i)
    scr = {}
    if i == 1:
        scr = {1: rng.choice(GLYPHS)}
    elif i == 2:
        scr = {4: rng.choice(GLYPHS)}
    sm = 1 if i >= 9 else 0
    st = 1.31 if i >= 11 else 1.0
    a, _ = _wordmark(text, 200, scr, vis, sm, st)
    full, _ = _wordmark(text, 200)
    cols = np.where(full.max(0) > .1)[0]
    tw = cols[-1] - cols[0]
    sc = widths[i] * W / tw
    a = cv2.resize(a, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    cxa = (cols[0] + cols[-1]) / 2 * sc
    rows = np.where(full.max(1) > .1)[0]
    cya = (rows[0] + rows[-1]) / 2 * sc
    bg = np.empty((H, W, 3), np.float32); bg[:] = hexc("#b3afa5")
    ink = np.zeros((H, W), np.float32)

    def put(m, dx, al):
        h, w = m.shape
        x0 = int(W / 2 - cxa + dx); y0 = int(H * .49 - cya)
        xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(W, x0 + w), min(H, y0 + h)
        if xb > xa and yb > ya:
            ink[ya:yb, xa:xb] = np.maximum(ink[ya:yb, xa:xb], m[ya - y0:yb - y0, xa - x0:xb - x0] * al)
    if i <= 2:
        put(a, -30 * W / 1916, .3); put(a, -15 * W / 1916, .5)
    elif i == 3:
        put(a, -12 * W / 1916, .35)
    put(a, 0, 1)
    ink = cv2.GaussianBlur(ink, (0, 0), 1.1)
    # franja cromática: copia cian corrida a la izquierda (6-8 px), luego tinta encima
    sh = int(7 * W / 1916)
    cyan = np.roll(ink, -sh, 1)
    blue = np.roll(ink, -sh // 2, 1)
    out = bg * (1 - cyan[..., None] * .8) + np.array(hexc("#5fafc1"), np.float32) * (cyan[..., None] * .8)
    out = out * (1 - blue[..., None] * .8) + np.array(hexc("#105281"), np.float32) * (blue[..., None] * .8)
    out = out * (1 - ink[..., None]) + np.array(hexc("#0a141b"), np.float32) * ink[..., None]
    out = np.clip(out, 0, 255).astype(np.uint8)
    out = cv2.GaussianBlur(out, (0, 0), .8)
    out = apply_vig(out, .70, .55, .62)
    return out


def _slash_center(R, s):
    """Centro (px) del glifo barra en el último cuadro de la tarjeta (para la máscara)."""
    W, H = R.W, R.H
    text = s.get("text", "AI LAB\\SCHOOL")
    full, _ = _wordmark(text, 200)
    _, boxes = _wordmark(text, 200, None, None, 1, 1.31)
    cols = np.where(full.max(0) > .1)[0]
    sc = .458 * _wm_k(W, H) * W / (cols[-1] - cols[0])
    bx = (boxes[0][0] + boxes[0][2]) / 2
    return W / 2 + (bx - (cols[0] + cols[-1]) / 2) * sc, H * .49


# ============================================================================ 3. máscara de glifo (TRANS)
def tr_glifo_mascara(A, B, i, n, p, k):
    """El paralelogramo del glifo se vuelve la MÁSCARA que revela el plano entrante (T4, 17.958-18.042).
    Medido: f0 banda sesgada y 270-745 px (25-69 % H) y ~75 % del ancho, borde superior inclinado, inferior
    cóncavo; f1 cubre ~90 %; f2 completo. Borde suavizado 20-40 px con desenfoque de movimiento.
    Parámetros: cx, cy (centro del glifo en fracción), skew 15°."""
    H, W = B.shape[:2]
    if i >= 2:
        return B
    cx, cy = p.get("cx", .6) * W, p.get("cy", .49) * H
    hh = [.22, .58][i] * H
    hw = [.40, .80][i] * W
    sk = math.tan(math.radians(p.get("skew", 15))) * hh
    m = np.zeros((H, W), np.uint8)
    y0, y1 = int(cy - hh * 1.0), int(cy + hh * 1.0)
    pts = np.array([[cx - hw + sk, y0 - 30], [cx + hw + sk, y0 + 25], [cx + hw - sk, y1], [cx - hw - sk, y1]], np.int32)
    cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
    # borde inferior cóncavo
    cv2.ellipse(m, (int(cx), int(y1)), (int(hw * 1.1), int(hh * .25)), 0, 0, 180, 255, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 14)
    m = _pe().dir_blur(m, 40, 90)
    a = (m.astype(np.float32) / 255)[..., None]
    return (A * (1 - a) + B * a).astype(np.uint8)


# ============================================================================ 4. pantalla virtual (SHOT)
_page_cache = {}
PW, PH = 1600, 1000           # textura de la página web falsa
PLAYER = (40, 60, 1180, 701)  # x0, y0, x1, y1 del reproductor dentro de la página


def _paper(kind):
    """Contenido de 'artículo escaneado' en gris (luego se tiñe teal). kind: p1 p2 plot title name."""
    w, h = 1600, 900
    im = Image.new("L", (w, h), 222)
    d = ImageDraw.Draw(im)
    if kind == "p1":
        d.text((60, 30), "rápido. Un aprendizaje más veloz tiene un gran", font=F(SERIF, 52), fill=40)
        d.text((60, 95), "efecto en modelos grandes entrenados con", font=F(SERIF, 52), fill=40)
        d.text((60, 230), "3.2   Entrenamiento en varias GPU", font=F(SERIF_B, 62), fill=30)
        for j, t in enumerate(["Una sola GPU de 3 GB solo admite redes", "que caben en su memoria. Resulta que",
                               "los ejemplos son muy grandes para una", "sola tarjeta, así que repartimos la red"]):
            d.text((60, 360 + j * 76), t, font=F(SERIF, 54), fill=40)
    elif kind == "p2":
        d.text((60, 60), "5   Detalles del aprendizaje", font=F(SERIF_B, 78), fill=30)
        for j, t in enumerate(["Entrenamos los modelos con descenso", "en lotes de 128 ejemplos, inercia de",
                               "0.9 y un decaimiento de 0.0005. Vimos", "que este pequeño ajuste importa mucho"]):
            d.text((60, 220 + j * 84), t, font=F(SERIF, 60), fill=40)
    elif kind == "plot":
        d.line((150, 60, 150, 760), fill=40, width=3); d.line((150, 760, 1500, 760), fill=40, width=3)
        for v, y in ((0, 760), (25, 420), (50, 80)):
            d.text((60, y - 30), str(v), font=F(MONO, 60), fill=40)
        for v, x in ((0, 150), (50, 600), (100, 1050), (150, 1450)):
            d.text((x - 30, 780), str(v), font=F(MONO, 60), fill=40)
        d.text((900, 845), "# Celdas marcadas", font=F(MONO, 50), fill=40)
        rng = np.random.default_rng(4)
        xs = rng.normal(0, 1, 2600); ys = rng.normal(0, 1, 2600)
        for x_, y_ in zip(xs, ys):
            X = 560 + x_ * 140 + y_ * 60; Y = 330 - x_ * 150 + y_ * 40
            if 150 < X < 1500 and 60 < Y < 760:
                d.ellipse((X - 6, Y - 6, X + 6, Y + 6), fill=10)
    elif kind == "title":
        for j, t in enumerate(["ESCALA DE RED EN LA ELECTRÓNICA: MIDIENDO Y",
                               "ENTENDIENDO EL COMPORTAMIENTO COLECTIVO DE",
                               "CIRCUITOS"]):
            tw = d.textlength(t, font=F(SERIF, 34))
            d.text(((w - tw) / 2, 90 + j * 52), t, font=F(SERIF, 34), fill=60)
        d.text((720, 300), "Autor Anónimo", font=F(SERIF, 26), fill=80)
        for j in range(5):
            t = ["Una disertación", "presentada a la facultad", "como requisito parcial", "para el grado de", "Doctor en Filosofía"][j]
            tw = d.textlength(t, font=F(SERIF, 24))
            d.text(((w - tw) / 2, 470 + j * 40), t, font=F(SERIF, 24), fill=80)
    elif kind == "name":
        t = "AI LAB SCHOOL"
        tw = d.textlength(t, font=F(SERIF, 96))
        d.text(((w - tw) / 2, 380), t, font=F(SERIF, 96), fill=55)
    return np.asarray(im)


def _thumbs(R):
    """Columna de miniaturas (fotogramas de clips de dominio público, coloridos)."""
    srcs = ["/home/claude/demo/src/clip_01_rocket.mp4", "/home/claude/demo/src/clip_04_city_night.mp4",
            "/home/claude/demo/src/clip_10_ocean.mp4", "/home/claude/demo/src/clip_12_horses.mp4",
            "/home/claude/demo/src/clip_02_earth.mp4"]
    out = []
    for j, sp in enumerate(srcs):
        f = R.source(sp).frame(2.0 + j)
        f = cv2.resize(f, (300, 170))
        out.append(f)
    return out


def _page(R, kind, i_content):
    """Compone la página web falsa (BGR, PWxPH): reproductor con contenido, barra de progreso
    '0:00 / 14:40', fila de título + canal + botón, y columna derecha de 5 miniaturas desenfocadas."""
    key = kind if kind != "interview" else None
    if key and key in _page_cache:
        return _page_cache[key]
    pg = np.full((PH, PW, 3), (14, 12, 12), np.uint8)
    x0, y0, x1, y1 = PLAYER
    pw, ph = x1 - x0, y1 - y0
    if kind == "interview":
        f = R.source("/home/claude/demo/src/clip_06_office.mp4").frame(3.0 + i_content / 24)
        f = cv2.resize(f[40:440, 60:620], (pw, ph))
        f = _pe().grade(f, {"stops": [[0, "#030304"], [.4, "#1c1714"], [.75, "#6b5240"], [1, "#d0b8a0"]], "mix": 1})
        f = cv2.convertScaleAbs(f, alpha=.8)
    else:
        paper = _paper(kind)
        crop = {"p1": (0, 120, 1150, 820), "p2": (0, 20, 1100, 640), "plot": (0, 0, 1250, 900)}.get(kind)
        if crop:
            paper = paper[crop[1]:crop[3], crop[0]:crop[2]]
        g = cv2.resize(paper, (pw, ph), interpolation=cv2.INTER_AREA)
        g = cv2.merge([g, g, g])
        f = _pe().grade(g, {"stops": [[0, "#06171b"], [.25, "#163e45"], [.6, "#3f6a6e"], [1, "#6e8a8b"]], "mix": 1})
    pg[y0:y1, x0:x1] = f
    # barra de controles del reproductor
    im = Image.fromarray(pg); d = ImageDraw.Draw(im)
    d.text((x0 + 18, y1 - 40), "0:00 / 14:40", font=F(MONO, 18), fill=(225, 225, 225))
    d.rectangle((x0, y1 - 6, x0 + 6, y1 - 3), fill=(200, 200, 200))
    for j in range(6):
        d.rectangle((x1 - 220 + j * 34, y1 - 36, x1 - 200 + j * 34, y1 - 18), outline=(200, 200, 200))
    d.text((x0, y1 + 22), "Así se hizo AI LAB", font=_pe().font("SemiBold", 26), fill=(235, 235, 235))
    d.ellipse((x0, y1 + 68, x0 + 34, y1 + 102), fill=(110, 110, 110))
    d.text((x0 + 46, y1 + 70), "AI LAB School  ·  12 k", font=_pe().font("Medium", 18), fill=(200, 200, 200))
    d.rounded_rectangle((x0 + 290, y1 + 66, x0 + 390, y1 + 100), 16, fill=(235, 235, 235))
    d.text((x0 + 304, y1 + 72), "Suscribirse", font=_pe().font("SemiBold", 15), fill=(20, 20, 20))
    for j in range(5):
        d.rounded_rectangle((x1 - 360 + j * 70, y1 + 66, x1 - 300 + j * 70, y1 + 100), 16, fill=(50, 50, 50))
    pg = np.asarray(im).copy()
    side = np.zeros((PH, PW - x1 - 20, 3), np.uint8); side[:] = (14, 12, 12)
    for j, t in enumerate(_thumbs(R)):
        ty = 60 + j * 185
        side[ty:ty + 170, 20:320] = t
        cv2.rectangle(side, (330, ty + 10), (390, ty + 22), (120, 120, 120), -1)
    side = cv2.GaussianBlur(side, (0, 0), 3.5)          # DOF: miniaturas 4-8 px fuera de foco
    pg[:, x1 + 20:] = side[:, :PW - x1 - 20]
    if key:
        _page_cache[key] = pg
    return pg


def _phase_curve():
    """Curva de cámara medida (86 f). Cada fase: (cuadros, contenido, escala inicial = ancho del REPRODUCTOR en
    fracción de W, factores por cuadro, objetivo u,v inicial->final sobre la página, guiñada inicial->final)."""
    A = [1.089, 1.063, 1.043, 1.021, 1.020, 1.015, 1.008, 1.006, 1.0015] + list(np.linspace(1.001, 1.009, 9))
    B = [1.012, 1.013, 1.018, 1.023, 1.028, 1.084, 1.066, 1.080, 1.074, 1.057, 1.042, 1.031, 1.024, 1.02]
    C = list(np.linspace(1.015, 1.0, 16))
    D = [.998, .997, .997, .996, .994, .992, .989, .983, .977, .968, .947, .94]
    Wh = [.93, .92, .95, .97]
    E = [.978, .985, .986, .990, .993, .996, .996, .994, .997, .999, 1.0, 1.0, 1.002, 1.007, 1.010, 1.015, 1.024, 1.034]
    Fz = [1.043, 1.066, 1.091, 1.116]
    return [
        (18, "interview", .36, A, (.40, .42), (.39, .40), 0, 0),
        (14, "p1", .55, B, (.42, .40), (.36, .34), 0, 0),
        (16, "p2", .95, C, (.40, .36), (.39, .35), 0, 0),
        (12, "plot", 1.05, D, (.38, .36), (.42, .40), 0, 0),
        (4, "plot", .80, Wh, (.45, .40), (.48, .40), -4, -20),
        (18, "title", .40, E, (.50, .40), (.50, .40), -17, -16),
        (4, "name", .44, Fz, (.40, .42), (.37, .43), -16, -16),
    ]


def shot_pantalla_virtual(R, s, i, k):
    """CÁMARA VIRTUAL sobre una captura web en un plano 3D (T5+T6, 19.000-22.583, 86 f).
    Medido: fondo #000106 con viñeta ovalada; página teñida teal (papel #587b7e-#6e8788); miniaturas con
    desenfoque 4-8 px; empuje expo-out 1.089->1.0015/f (9 f) + deriva; corte interno a página escaneada con
    empuje acelerado (pico 1.084/f); página 2 con empuje 1.015->1.0 y sobreexposición de 1 f (+30 de luma);
    gráfica con alejamiento acelerado 0.998->0.947/f; látigo de 4 f con guiñada a -20° y desenfoque
    direccional 60-100 px (luma 56->28); tarjeta girada ~-17° con alejamiento 0.978->1.0, 2 f quieta y choque
    1.002->1.116/f; HUD de frustum: dos líneas (1-2 px, blanco 70 %) de las esquinas derechas del reproductor
    a un ícono de cámara (60x45 px) en x ~0.79 W, etiqueta '16mm'. El contenido cambia por corte mientras la
    cámara sigue."""
    P = _pe()
    W, H = R.W, R.H
    ph = _phase_curve()
    j, li = 0, i
    while j < len(ph) - 1 and li >= ph[j][0]:
        li -= ph[j][0]; j += 1
    n, kind, s0, fac, t0, t1, yaw0, yaw1 = ph[j]
    li = min(li, n - 1)
    cum = float(np.prod(fac[:li])) if li else 1.0
    if j == 0:
        cum /= 1.089 if li == 0 else 1.0
    tt = li / max(n - 1, 1)
    u = t0[0] + (t1[0] - t0[0]) * tt
    v = t0[1] + (t1[1] - t0[1]) * tt
    if j == 4:
        yaw = yaw0 + (yaw1 - yaw0) * P.EASE["out"]((li + 1) / n)
    else:
        yaw = yaw0 + (yaw1 - yaw0) * tt
    pg = _page(R, kind, i)
    pwid = (PLAYER[2] - PLAYER[0]) / PW
    vert = P.fmt(W, H) != "h"
    if vert:                              # vertical: el reproductor ocupa más ancho (0.61 W al abrir, 1.15 W en las páginas)
        s0 = min(s0 * 1.7, max(s0, 1.15))
    scale = s0 * cum / pwid * W / PW      # px de pantalla por px de página
    # quad 3D: página centrada en (u,v) -> centro de pantalla, girada en Y (guiñada)
    pts = np.array([[0, 0], [PW, 0], [PW, PH], [0, PH]], np.float64)
    pts = (pts - [u * PW, v * PH]) * scale
    b = math.radians(yaw)
    X = pts[:, 0] * math.cos(b); Z = -pts[:, 0] * math.sin(b)
    foc = 1.6 * W
    kk = foc / (foc + Z)
    sx = .38 if j == 0 else (.5 if j < 5 else .34)
    if vert:                              # centrado; con HUD se corre a la izquierda para que quepa la cámara
        sx = .5 if j < 5 else .4
    q = np.stack([X * kk + W * sx, pts[:, 1] * kk + H / 2], 1).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), q)
    f = cv2.warpPerspective(pg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(6, 1, 0))
    # profundidad de campo: con guiñada, el lado lejano se desenfoca
    if abs(yaw) > 2:
        f = P.tilt_dof(f, 1.2, "x", .35, .45)
    else:
        f = P.tilt_dof(f, .5, "y", .5, .7)
    # desenfoque de movimiento por velocidad de escala
    ratio = fac[li] if li < len(fac) else 1
    if abs(ratio - 1) > .025:
        f = P.zoom_blur(f, min(abs(ratio - 1) * 1.3, .3))
    if j == 4:
        f = P.dir_blur(f, [45, 70, 55, 35][li] * W / 1916, 0)
        f = cv2.convertScaleAbs(f, alpha=[.8, .6, .55, .7][li])
    if j == 2 and li < 3:      # sobreexposición de 1 f que cae en 3
        f = cv2.convertScaleAbs(f, alpha=1.0 + [.55, .3, .12][li], beta=[22, 10, 4][li])
    # HUD de frustum (T6): pegado a las esquinas derechas del reproductor
    if j >= 5:
        Mp = M
        def pp(x, y):
            v_ = Mp @ np.array([x, y, 1.0]); return (v_[0] / v_[2], v_[1] / v_[2])
        a_ = pp(PLAYER[2], PLAYER[1]); b_ = pp(PLAYER[2], PLAYER[3])
        apex = (a_[0] + (.30 if not vert else .2) * W * cum, (a_[1] + b_[1]) / 2)
        ku = W / 1916 if not vert else W / 1078 * .85
        ov = f.copy()
        cv2.line(ov, (int(a_[0]), int(a_[1])), (int(apex[0]), int(apex[1])), (235, 235, 235), 2, cv2.LINE_AA)
        cv2.line(ov, (int(b_[0]), int(b_[1])), (int(apex[0]), int(apex[1])), (235, 235, 235), 2, cv2.LINE_AA)
        cam_icon(ov, apex[0] + 6, apex[1], 70 * ku * min(cum, 1.3))
        im = Image.fromarray(ov); d = ImageDraw.Draw(im)
        d.text((apex[0] - 95 * ku, apex[1] - 26 * (H / 1078 if not vert else ku)), "16mm", font=F(PE.fsis("DejaVuSans.ttf"), int(17 * ku)), fill=(230, 230, 230))
        ov = np.asarray(im)
        f = cv2.addWeighted(ov, .72, f, .28, 0)
    f = apply_vig(f, .25, .55, .62)
    return f


def cam_icon(img, x, y, w):
    """Ícono de cámara de cine en línea (cuerpo, dos bobinas, lente cónico hacia la izquierda)."""
    x, y, w = int(x), int(y), max(int(w), 12)
    h = int(w * .45)
    c = (215, 215, 215)
    cv2.polylines(img, [np.array([[x, y - h // 4], [x + w // 4, y - h // 2], [x + w // 4, y + h // 2], [x, y + h // 4]], np.int32)], True, c, 1, cv2.LINE_AA)
    cv2.rectangle(img, (x + w // 4, y - h // 2), (x + w, y + h // 2), c, 1, cv2.LINE_AA)
    r = w // 6
    cv2.circle(img, (x + w // 2, y - h // 2 - r), r, c, 1, cv2.LINE_AA)
    cv2.circle(img, (x + w * 3 // 4 + 2, y - h // 2 - r), r, c, 1, cv2.LINE_AA)


# ============================================================================ 5. ventana 4:3 por losetas (SHOT)
WIN_DX = [-182, -112, -75, -53, -40, -28, -17, -8, -2, 2, 0]
WIN_DY = [-80, -79, -50, -32, -18, -15, -7, -5, -7, -7, -1, 0]
TILES_AT = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12]


def shot_ventana_losetas(R, s, i, k):
    """1 ventana 4:3 que se llena por losetas cuadradas 4x3 en orden de lectura (T8, 22.625-23.667, 25 f).
    Medido: ventana final 1212x909 (x 352-1564, y 80-990) sobre #09060a; losetas de 303 px; nº de losetas
    visibles por cuadro 1,2,3,4,5,6,7,8,9,11,12; desplazamiento de toda la ventana desde (-182,-80) px con
    salida exponencial (tablas WIN_DX/WIN_DY medidas); retícula de 1 px blanca al 45 % todo el plano."""
    P = _pe()
    W, H = R.W, R.H
    sx, sy = W / 1916, H / 1078
    ww, hh = int(1212 * sx), int(909 * sy)
    x0 = (W - ww) // 2 + int(WIN_DX[min(i, 10)] * sx)
    y0 = int(80 * sy) + int(WIN_DY[min(i, 11)] * sy)
    tc, tr = 4, 3
    if P.fmt(W, H) != "h":                # vertical: ventana 3:4 de 0.86 W con losetas 3x4 (cuadrado: 4:3 de 0.86 W)
        vv = P.fmt(W, H) == "v"
        tc, tr = (3, 4) if vv else (4, 3)
        ww = int(.86 * W); hh = ww * tr // tc
        x0 = (W - ww) // 2 + int(WIN_DX[min(i, 10)] * W / 1078 * .6)
        y0 = (H - hh) // 2 + int(WIN_DY[min(i, 11)] * W / 1078)
    out = np.full((H, W, 3), hexc("#09060a"), np.uint8)
    img = P.Source(s["src"] if s["src"].startswith("/") else R.base + "/" + s["src"], R.fps) if False else R.source(s["src"])
    fr = img.frame(s.get("in", 0) + i / R.fps)
    cam = s.get("crop", [0, 0, 1, 1])
    hh0, ww0 = fr.shape[:2]
    fr = fr[int(cam[1] * hh0):int(cam[3] * hh0), int(cam[0] * ww0):int(cam[2] * ww0)]
    if tc != 4:                           # recorte centrado a 3:4 en lugar de deformar
        cw_ = min(fr.shape[1], int(fr.shape[0] * ww / hh))
        fr = fr[:, (fr.shape[1] - cw_) // 2:(fr.shape[1] - cw_) // 2 + cw_]
    fr = cv2.resize(fr, (ww, hh))
    fr = P.grade(fr, s.get("inner_look", "amber"))
    if s.get("inner_gain", 1) != 1: fr = cv2.convertScaleAbs(fr, alpha=float(s["inner_gain"]))      # clip oscuro: súbele la luz
    cnt = TILES_AT[min(i, 10)]
    m = np.zeros((hh, ww), np.uint8)
    for t in range(cnt):
        r_, c_ = divmod(t, tc)
        m[r_ * hh // tr:(r_ + 1) * hh // tr, c_ * ww // tc:(c_ + 1) * ww // tc] = 1
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W, x0 + ww), min(H, y0 + hh)
    reg = out[ya:yb, xa:xb]
    sub = fr[ya - y0:yb - y0, xa - x0:xb - x0]
    mm = m[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    out[ya:yb, xa:xb] = np.where(mm > 0, sub, reg)
    ov = out.copy()
    for t in range(cnt):
        r_, c_ = divmod(t, tc)
        cv2.rectangle(ov, (x0 + c_ * ww // tc, y0 + r_ * hh // tr), (x0 + (c_ + 1) * ww // tc, y0 + (r_ + 1) * hh // tr), (255, 255, 255), 1, cv2.LINE_AA)
    cv2.addWeighted(ov, .45, out, .55, 0, out)
    return out


# ============================================================================ 6. deslizar (POST)
SLIDE = [-46, -33, -26, -21, -12, -12, -17, -2]


def post_deslizar(frame, p, i, s, R):
    """Entrada deslizada de derecha a izquierda del bloque 4:3 (T9): -170 px en 8 f con pasos medidos
    (-46,-33,-26,-21,-12,-12,-17,-2 px/f); el primer cuadro es fantasma (mezcla con copia corrida + desenfoque)."""
    if i >= len(SLIDE):
        return frame
    W = frame.shape[1]
    rest = -sum(SLIDE[i + 1:]) * W / 1916     # lo que falta recorrer (positivo = aún a la derecha)
    off = int(round(rest))
    f = np.zeros_like(frame)
    if off > 0:
        f[:, off:] = frame[:, :W - off]
    else:
        f = frame.copy()
    if i == 0:
        g = np.zeros_like(frame); o2 = off + int(46 * W / 1916); g[:, o2:] = frame[:, :W - o2]
        f = cv2.addWeighted(_pe().dir_blur(f, 30), .55, g, .45, 0)
    return f


def post_ovalo(frame, p, i, s, R):
    """Viñeta ovalada fuerte (esquinas al `edge` del centro; entrevistas 45-75 %)."""
    return apply_vig(frame, p.get("edge", .45), p.get("rx", .6), p.get("ry", .7))


# ============================================================================ 7. ajedrez (SHOT + GFX)
def _pawn(d, cx, by, h, fill, king=False):
    """Silueta de pieza: base, fuste, collar y cabeza (o cruz de rey)."""
    w = h * .42
    d.ellipse((cx - w / 2, by - h * .12, cx + w / 2, by + h * .02), fill=fill)
    d.polygon([(cx - w * .38, by - h * .06), (cx + w * .38, by - h * .06), (cx + w * .14, by - h * .6), (cx - w * .14, by - h * .6)], fill=fill)
    d.ellipse((cx - w * .3, by - h * .66, cx + w * .3, by - h * .56), fill=fill)
    if king:
        d.polygon([(cx - w * .2, by - h * .62), (cx + w * .2, by - h * .62), (cx + w * .28, by - h * .86), (cx - w * .28, by - h * .86)], fill=fill)
        d.rectangle((cx - w * .04, by - h * 1.0, cx + w * .04, by - h * .86), fill=fill)
        d.rectangle((cx - w * .12, by - h * .96, cx + w * .12, by - h * .92), fill=fill)
    else:
        d.ellipse((cx - w * .26, by - h * .92, cx + w * .26, by - h * .6), fill=fill)


def shot_ajedrez(R, s, i, k):
    """Tablero de ajedrez generado (planos 56-58, 26.708-28.292). mode:
    'peones' (5 f): tablero amarillo #c9b24a / azul en perspectiva baja, fila de peones a la izquierda, un peón
    al frente, bloom; 'macro' (17 f): piezas muy desenfocadas azul-teal con brillos amarillos (#01040b/#032138/
    #7e826e); 'rey' (16 f): silueta de rey casi negra sobre teal #053b55, empuje 1.0015/f."""
    W, H = R.W, R.H
    mode = s.get("mode", "peones")
    sc = 2
    w2, h2 = W // sc, H // sc
    im = Image.new("RGB", (w2, h2), (8, 3, 1))
    d = ImageDraw.Draw(im)
    kv = 1.0 if _pe().fmt(W, H) == "h" else min(1.0, w2 * 1.3 / h2)     # vertical: piezas medidas sobre el ancho
    _pw0 = globals()["_pawn"]
    _pawn = lambda d_, cx, by, h, fill, king=False: _pw0(d_, cx, by, h * kv, fill, king)
    if mode == "peones":
        hz = h2 * .52
        for y in range(int(hz), h2):
            t = (y - hz) / (h2 - hz)
            d.line((0, y, w2, y), fill=(int(30 + 20 * t), int(48 + 20 * t), int(66 + 10 * t)))
        # casillas en perspectiva
        for r in range(12):
            za, zb = 1 + r * .55, 1 + (r + 1) * .55
            ya, yb = hz + (h2 - hz) * (1 / za) ** 1.0 * 0 + (h2 - hz) / za ** 1.4, hz + (h2 - hz) / zb ** 1.4
            for c in range(-14, 15):
                if (r + c) % 2:
                    continue
                xa0, xa1 = w2 / 2 + c * w2 * .16 / za, w2 / 2 + (c + 1) * w2 * .16 / za
                xb0, xb1 = w2 / 2 + c * w2 * .16 / zb, w2 / 2 + (c + 1) * w2 * .16 / zb
                d.polygon([(xa0, ya), (xa1, ya), (xb1, yb), (xb0, yb)], fill=(201, 178, 74))
        for j in range(8):
            _pawn(d, w2 * (.05 + j * .045), h2 * (.95 - j * .055), h2 * (.5 - j * .035), (40, 52, 60))
        _pawn(d, w2 * .42, h2 * .82, h2 * .38, (30, 40, 48))
        f = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        f = cv2.GaussianBlur(f, (0, 0), 1.5)
        top = f[: int(h2 * .5)]
        f[: int(h2 * .5)] = cv2.GaussianBlur(top, (0, 0), 6)
    elif mode == "macro":
        f = np.zeros((h2, w2, 3), np.uint8); f[:] = hexc("#01040b")
        rng = random.Random(5)
        for _ in range(26):
            x, y, r = rng.uniform(0, w2), rng.uniform(.2, .95) * h2, rng.uniform(12, 50)
            col = hexc("#c9a640") if rng.random() < .35 else hexc("#1d6f96")
            cv2.circle(f, (int(x), int(y)), int(r), col, -1, cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 14)
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        for j, (x, y, h, c) in enumerate([(.17, .8, .55, (10, 40, 70)), (.3, .95, .75, (6, 30, 54)), (.52, 1.05, .9, (4, 20, 38)), (.75, .9, .6, (14, 60, 90))]):
            _pawn(d, w2 * x, h2 * y, h2 * h, c)
        f = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        f = cv2.GaussianBlur(f, (0, 0), 7)
        hl = np.zeros_like(f)
        for x, y in ((.33, .3), (.56, .45), (.8, .62)):
            cv2.circle(hl, (int(w2 * x), int(h2 * y)), 18, hexc("#e0c050"), -1)
        f = cv2.add(f, cv2.GaussianBlur(hl, (0, 0), 12))
    else:
        f = np.zeros((h2, w2, 3), np.uint8)
        yy = np.linspace(0, 1, h2)[:, None, None]
        f[:] = (np.array(hexc("#010309"), np.float32) * (1 - yy * .3) + np.array(hexc("#053b55"), np.float32) * np.exp(-((np.linspace(0, 1, w2)[None, :, None] - .4) ** 2) / .05) * (1 - yy) * .9).astype(np.uint8)
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        _pawn(d, w2 * .38, h2 * 1.02, h2 * .9, (8, 20, 28), king=True)
        _pawn(d, w2 * .52, h2 * 1.0, h2 * .35, (3, 10, 16))
        _pawn(d, w2 * .12, h2 * 1.05, h2 * .7, (2, 6, 10))
        f = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
        f = cv2.GaussianBlur(f, (0, 0), 1.2)
        s_ = 1.0015 ** i
        M = np.float32([[s_, 0, (1 - s_) * w2 / 2], [0, s_, (1 - s_) * h2 / 2]])
        f = cv2.warpAffine(f, M, (w2, h2), borderMode=cv2.BORDER_REFLECT)
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR)
    return f


def gfx_hud_ajedrez(frame, g, lf, W, H, seed, R):
    """HUD de datos (T10): arcos curvos punteados (blanco ~60 %, 1.5 px, raya 6/5) con flechas en V,
    etiquetas mono 'x: ### y: ###' (~11 px) con cuadrito de 8 px en los extremos, línea cian horizontal
    en y ~0.61 H. Se redibuja cada `every` cuadros (2-4) con coordenadas nuevas."""
    every = g.get("every", 3)
    rng = random.Random(seed * 31 + lf // every + g.get("seed", 0))
    ov = frame.copy()
    for a in range(g.get("arcs", 2)):
        cx, cy = rng.uniform(.3, .7) * W, rng.uniform(.45, .65) * H
        rx, ry = rng.uniform(.18, .38) * W, rng.uniform(.08, .2) * H
        a0 = rng.uniform(150, 220); a1 = a0 + rng.uniform(120, 200)
        pts = []
        for t in np.linspace(a0, a1, 140):
            pts.append((cx + rx * math.cos(math.radians(t)), cy + ry * math.sin(math.radians(t))))
        dash = int(6 * W / 1916) + 1
        for j in range(0, len(pts) - 1):
            if (j // 2) % 2 == 0:
                cv2.line(ov, tuple(map(int, pts[j])), tuple(map(int, pts[j + 1])), (240, 240, 240), 1, cv2.LINE_AA)
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        for sgn in (-1, 1):
            cv2.line(ov, (int(x2), int(y2)), (int(x2 - 12 * math.cos(ang + sgn * .5)), int(y2 - 12 * math.sin(ang + sgn * .5))), (240, 240, 240), 1, cv2.LINE_AA)
        im = Image.fromarray(ov); d = ImageDraw.Draw(im)
        for (x, y) in (pts[0], pts[-1]):
            d.rectangle((x - 4, y + 10, x + 4, y + 18), outline=(210, 210, 210))
            fn_ = F(MONO, max(int(11 * (H if _pe().fmt(W, H) == "h" else _pe().corto(W, H) * 1.4) / 1078), 9))
            tx_ = f"x: {int(x * 1916 / W)}  y: {int(y * 1078 / H)}"
            d.text((max(4, min(x - 4, W - 4 - d.textlength(tx_, font=fn_))) if _pe().fmt(W, H) != "h" else x - 4, y - 8), tx_, font=fn_, fill=(210, 215, 220))
        ov = np.asarray(im).copy()
    cv2.line(ov, (0, int(g.get("scan_y", .61) * H)), (W, int(g.get("scan_y", .61) * H)), (230, 220, 90), 1, cv2.LINE_AA)
    cv2.addWeighted(ov, .62, frame, .38, 0, frame)


# ============================================================================ GFX auxiliares
def gfx_marca_fondo(frame, g, lf, W, H, seed, R):
    """Rótulo gigante del telón (Montserrat Black, azul marino casi negro) que puede quedar recortado
    arriba. Parámetros: text, size (fracción de H), y (centro), x, opacity."""
    rg = _pe().text_rgba(g.get("text", "AI LAB SCHOOL"), int(g.get("size", .2) * _pe().corto(W, H)), "Black", g.get("color", "#0d1a24"), .04)
    _pe().blit(frame, rg, g.get("x", .5) * W, g.get("y", .06) * H, g.get("opacity", .92))


def gfx_nombre_pantalla(frame, g, lf, W, H, seed, R):
    """Nombre en una pantalla de escenario con separación RGB fuerte y brillo azul-violeta."""
    P = _pe()
    px = int(g.get("size", .07) * P.corto(W, H))
    rg = P.text_rgba(g.get("text", "Equipo AI LAB"), px, "Medium", g.get("color", "#9fb2ff"), -0.01, 0, .25, "#5a50ff")
    x, y = g.get("x", .58) * W, g.get("y", .2) * H
    if P.fmt(W, H) != "h":                # vertical: cabe en 0.86 W y no se sale por la derecha
        rg = P.fit_w(rg, W * .86)
        x = max(rg.shape[1] / 2 + W * .04, min(x, W * .96 - rg.shape[1] / 2))
    r = rg.copy(); r[..., :2] = 0
    b = rg.copy(); b[..., 1:] = 0
    P.blit(frame, r, x + 6, y, .6, add=True)
    P.blit(frame, b, x - 6, y, .6, add=True)
    P.blit(frame, rg, x, y, .9)


def gfx_rotulo_43(frame, g, lf, W, H, seed, R):
    """Rótulo documental del material (abajo a la izquierda de la ventana 4:3): nombre en serif itálica
    dorada ~22 px + cargo en versalitas espaciadas diminutas."""
    im = Image.fromarray(frame); d = ImageDraw.Draw(im)
    x, y = g.get("x", .27) * W, g.get("y", .83) * H
    U = H if _pe().fmt(W, H) == "h" else _pe().corto(W, H) * 1.5     # vertical: letra 1.5x sobre el lado corto
    fr_ = F(MONO, int(.0095 * U))
    if U != H:
        x = max(W * .05, min(x, W * .95 - d.textlength(g.get("role", "C O F U N D A D O R A ,  A I  L A B"), font=fr_)))
    d.text((x, y), g.get("name", "Ana Ruiz"), font=F(SERIF_I, int(.03 * U)), fill=(70, 170, 215))
    d.text((x, y + .042 * U), g.get("role", "C O F U N D A D O R A ,  A I  L A B"), font=fr_, fill=(70, 170, 215))
    frame[:] = np.asarray(im)


SHOTS = {"tarjeta_marca": shot_tarjeta_marca, "pantalla_virtual": shot_pantalla_virtual,
         "ventana_losetas": shot_ventana_losetas, "ajedrez": shot_ajedrez}
GFX = {"hud_ajedrez": gfx_hud_ajedrez, "marca_fondo": gfx_marca_fondo, "nombre_pantalla": gfx_nombre_pantalla,
       "rotulo_43": gfx_rotulo_43}
TRANS = {"glifo_mascara": tr_glifo_mascara}
POST = {"pintura": post_pintura, "deslizar": post_deslizar, "ovalo": post_ovalo}
