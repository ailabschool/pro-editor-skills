"""Ejemplo «tipografía tecleada con matriz de puntos» (referencia x2135465401618223314: 1920×1080, 60 fps, 20.0 s).

Genera:
  edl.json / edl_169.json   reconstrucción en 16:9 (los mismos cortes en cuadros que el original; texto propio)
  edl_916.json              la misma pieza en 9:16
  edl_ailab*.json           versión AI Lab School (Montserrat, naranja) en los dos formatos
  src/sitios/NN.jpg, NN_v.jpg   16 «capturas» de sitios inventados, de escritorio y de celular, dibujadas por código
                                (no hay material de terceros)
Uso:  python3 build_edl.py [--formato 16:9|9:16]  &&  python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "kit", "fonts")
FPS = 60


# ----------------------------------------------------------------------------- capturas inventadas
def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[q:q + 2], 16) for q in (0, 2, 4)], np.float32)


def _malla(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x / w, y / h, x, y


def _degr(t, *cs):
    """Degradado de varios colores según t (0..1)."""
    t = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.clip(np.floor(t).astype(int), 0, len(cs) - 2)
    f = (t - i)[..., None]
    P = np.stack([_hex(c) for c in cs])
    return P[i] * (1 - f) + P[i + 1] * f


def _plano(w, h, c):
    return np.broadcast_to(_hex(c), (h, w, 3)).copy()


def _esfera(a, w, h, cx, cy, r, claro, oscuro, brillo=.9):
    """Esfera con luz de arriba a la izquierda y su sombra."""
    _, _, x, y = _malla(w, h)
    dx, dy = (x - cx) / r, (y - cy) / r
    d2 = dx * dx + dy * dy
    so = np.exp(-(((x - cx - r * .25) / (r * 1.15)) ** 2 + ((y - cy - r * .95) / (r * .35)) ** 2))[..., None] * .35
    a = a * (1 - so * (d2 > 1)[..., None])
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    l = np.clip(-.5 * dx - .6 * dy + .62 * z, 0, 1)
    c = _hex(oscuro) * (1 - l[..., None]) + _hex(claro) * l[..., None] + 255 * (np.clip(l, 0, 1) ** 26 * brillo)[..., None]
    m = np.clip((1 - np.sqrt(d2)) * r / 1.2, 0, 1)[..., None]
    return a * (1 - m) + c * m


def _disco(a, w, h, cx, cy, r, c):
    _, _, x, y = _malla(w, h)
    d = np.hypot(x - cx, y - cy)
    a = a + (255 - a) * (np.exp(-(d / (r * 2.2)) ** 2) * .35)[..., None]
    m = np.clip(r - d, 0, 1)[..., None]
    return a * (1 - m) + _hex(c) * m


def _ondas(w, h, seed, n=5):
    r = np.random.RandomState(seed)
    X, Y, _, _ = _malla(w, h)
    s = np.zeros((h, w), np.float32)
    for q in range(n):
        s += np.sin(X * r.uniform(2, 6) + Y * r.uniform(-4, 4) + r.uniform(0, 6) + 1.2 * np.sin(Y * r.uniform(2, 6) + r.uniform(0, 6))) / (q + 1.4)
    return (s - s.min()) / (s.max() - s.min())


def _seda(w, h):                                        # telas azules plegadas
    t = _ondas(w, h, 4)
    b = np.abs(np.sin(t * 13)) ** 5
    a = _degr(t, "#05060f", "#0b1240", "#1c2fb8", "#0a0c26", "#050611")
    return a + _hex("#8aa4ff") * (b * .55 * (t > .35))[..., None]


def _dunas(w, h):
    X, Y, _, _ = _malla(w, h)
    a = _degr(Y * 1.5, "#f7d9a8", "#f3a86a", "#d9713f")
    a = _disco(a, w, h, w * .74, h * .30, min(w, h) * .12, "#ffe9b8")
    for q, (y0, am, c1, c2) in enumerate(((.55, .06, "#d0683c", "#8f3a2a"), (.68, .08, "#b4492e", "#6a2420"), (.82, .06, "#6e2420", "#341013"))):
        l = y0 + am * np.sin(X * (3.1 + q) + q * 2.1) + am * .4 * np.sin(X * 7.3 + q)
        luz = np.clip(.5 + .5 * np.cos(X * (3.1 + q) + q * 2.1), 0, 1)[..., None]
        m = np.clip((Y - l) * h / 1.5, 0, 1)[..., None]
        a = a * (1 - m) + (_hex(c1) * luz + _hex(c2) * (1 - luz)) * m
    return a


def _esferas(w, h):
    a = _degr(_malla(w, h)[1], "#fbf6ec", "#f1e4d0")
    u = min(w, h)
    for cx, cy, r, c, o in ((.80, .40, .25, "#ff9a4a", "#b63a12"), (.62, .72, .13, "#ffd27a", "#c4711c"), (.95, .82, .17, "#ff6a4a", "#8f1f1a")):
        a = _esfera(a, w, h, cx * w, cy * h, r * u, c, o)
    return a


def _vidrio(w, h):                                      # cristal acanalado rojo
    X, Y, _, _ = _malla(w, h)
    f = (X * 22) % 1
    t = _ondas(w, h, 9, 3)
    t2 = np.clip(t + (f - .5) * .34, 0, 1)
    return _degr(t2 * .8 + Y * .2, "#14060a", "#7e1212", "#f0441e", "#ff9a5a", "#2a0a10") * (.72 + .4 * f)[..., None]


def _menta(w, h):
    X, Y, _, _ = _malla(w, h)
    return _degr(np.clip(Y * 1.25 + .12 * np.sin(X * 3), 0, 1), "#0d6b4d", "#2e9a72", "#bfe6d4", "#f8fbf9")


def _montes(w, h):
    X, Y, _, _ = _malla(w, h)
    a = _degr(Y * 1.4, "#0f1b45", "#3a3a86", "#c76a8a", "#f5b58a")
    r = np.random.RandomState(3)
    for q in range(5):
        l = .44 + q * .11 + sum(.05 / (e + 1) * np.sin(X * (4 + 5 * e) + r.uniform(0, 6)) for e in range(4))
        m = np.clip((Y - l) * h / 1.5, 0, 1)[..., None]
        a = a * (1 - m) + _degr(np.full((h, w), q / 4.0), "#7d6aa8", "#3f3a78", "#171a3c") * m
    return a


def _malva(w, h):
    X, Y, _, _ = _malla(w, h)
    g = lambda cx, cy, s: np.exp(-(((X - cx) / s) ** 2 + ((Y - cy) / s) ** 2))[..., None]
    a = _plano(w, h, "#3c1d8f")
    for cx, cy, s, c in ((.15, .9, .55, "#ff7a3d"), (.85, .15, .5, "#7a3df0"), (.7, .95, .45, "#ff4f8b"), (.2, .1, .4, "#2a1470")):
        a = a * (1 - g(cx, cy, s)) + _hex(c) * g(cx, cy, s)
    return a


def _petalos(w, h):
    X, Y, x, y = _malla(w, h)
    a = _degr(Y, "#a9d4f5", "#e6f2fb")
    cx, cy, u = w * .72, h * .74, min(w, h)
    for q in range(26):
        g = q * 2.399
        d = (26 - q) / 26.0 * .36 * u
        px, py = cx + math.cos(g) * d, cy + math.sin(g) * d * .8
        rx, ry = .20 * u, .085 * u
        dx, dy = (x - px), (y - py)
        e = (dx * math.cos(g) + dy * math.sin(g)) / rx, (-dx * math.sin(g) + dy * math.cos(g)) / ry
        r = np.sqrt(e[0] ** 2 + e[1] ** 2)
        m = np.clip((1 - r) * ry / 1.5, 0, 1)[..., None]
        l = np.clip(.5 + .5 * e[0], 0, 1)[..., None]
        a = a * (1 - m) + (_hex("#ff5f9e") * (1 - l) + _hex("#ffd3e2") * l) * m
    return _esfera(a, w, h, cx, cy, .07 * u, "#ffe07a", "#c98a10", .3)


def _arcos(w, h):
    X, Y, x, y = _malla(w, h)
    u = min(w, h)
    d = np.hypot(x - w * (.86 if w > h else .78), y - h * .95) / u
    a = _plano(w, h, "#f4f5f7")
    b = (np.sin(d * 46) > 0) * (d < .82)
    m = np.clip((np.sin(d * 46)) * 4, 0, 1)[..., None] * (d < .82)[..., None]
    return a * (1 - m) + _degr(d / .82, "#5b8cff", "#1b3fe0", "#0a1c7a") * m


def _noche(w, h):
    X, Y, x, y = _malla(w, h)
    u = min(w, h)
    a = _degr(Y, "#070b1d", "#0f1c40", "#1b3a63")
    d = np.hypot(x - w * .74, y - h * .34) / u
    a = a + _hex("#c9dcff") * (np.exp(-(d / .26) ** 2) * .5)[..., None]
    a = _esfera(a, w, h, w * .74, h * .34, u * .13, "#f6f8ff", "#8c9cc4", .1)
    m = np.clip((Y - .72) * h / 2, 0, 1)[..., None]
    br = np.exp(-((X - .74) / (.05 + (Y - .72).clip(0) * .5)) ** 2) * (np.sin(y * .55 + np.sin(x * .02) * 2) > .1)
    return a * (1 - m) + (_hex("#0a1430") + _hex("#bcd0ff") * (br * .8)[..., None]) * m


def _geo(w, h):                                         # bloques de color
    im = Image.new("RGB", (w, h), "#f6f1e7")
    d = ImageDraw.Draw(im)
    c = int(min(w, h) * .2)
    cs = ["#d2552f", "#2a2d33", "#cfc6b6", "#8d8a83", "#e3a06a", "#141414"]
    r = np.random.RandomState(12)
    x0 = w - c * 3 if w > h else 0
    y0 = 0 if w > h else h - c * 3
    for q in range(20):
        a, b = x0 + (q % (3 if w > h else 5)) * c, y0 + (q // (3 if w > h else 5)) * c
        k = cs[r.randint(6)]
        t = r.randint(4)
        if t == 0:
            d.ellipse((a, b, a + c, b + c), fill=k)
        elif t == 1:
            d.pieslice((a, b, a + 2 * c, b + 2 * c), 180, 270, fill=k)
        elif t == 2:
            d.rectangle((a, b, a + c, b + c), fill=k); d.ellipse((a + c * .25, b + c * .25, a + c * .75, b + c * .75), fill=cs[r.randint(6)])
        else:
            d.polygon((a, b + c, a + c, b + c, a + c, b), fill=k)
    return np.asarray(im).astype(np.float32)


def _tablero(w, h):                                     # tablero con gráfica
    a = _degr(_malla(w, h)[1], "#0b1020", "#0d1530")
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    x0, y0 = (int(w * .07), int(h * .63))
    gx, gy = int(w * .86), int(h * .34)
    d.rounded_rectangle((x0, y0, x0 + gx, y0 + gy), 18, fill="#131c3c", outline="#26335f", width=2)
    r = np.random.RandomState(5)
    v = np.cumsum(r.uniform(-.8, 1.15, 40)); v = (v - v.min()) / (v.max() - v.min())
    pts = [(x0 + 30 + q * (gx - 60) / 39.0, y0 + gy - 40 - v[q] * (gy - 90)) for q in range(40)]
    d.polygon(pts + [(pts[-1][0], y0 + gy - 30), (pts[0][0], y0 + gy - 30)], fill="#17306e")
    d.line(pts, fill="#5b9dff", width=5, joint="curve")
    d.text((x0 + 30, y0 + 22), "Ingresos del mes", font=_f("Montserrat-Medium.ttf", 20), fill="#a9b8e8")
    return np.asarray(im).astype(np.float32)


def _onda_v(w, h):                                      # forma de onda
    X, Y, x, y = _malla(w, h)
    a = _degr(X, "#07130f", "#0b2a20")
    n = 64
    k = np.floor(X * n)
    r = np.random.RandomState(8).uniform(.15, 1, n + 1)
    al = r[k.astype(int)] * np.exp(-((X - .5) / .36) ** 2) * .20
    m = (np.abs(Y - .72) < al) & ((X * n) % 1 < .55)
    return a * (1 - m[..., None]) + _degr(X, "#1fe0a0", "#c6ff3d") * m[..., None]


def _trama(w, h):                                       # medio tono azul sobre blanco
    X, Y, x, y = _malla(w, h)
    c = min(w, h) / 46.0
    t = _ondas(w, h, 21)
    r = np.clip(t * 1.25 - .35, 0, 1) * c * .78 * np.clip(X * 1.6 - .2, 0, 1)
    d = np.hypot(x % c - c / 2, y % c - c / 2)
    m = np.clip(r - d + .5, 0, 1)[..., None]
    return _hex("#fcfcfa") * (1 - m) + _hex("#2a2fe0") * m


def _f(nombre, px):
    return ImageFont.truetype(os.path.join(FONTS, nombre), max(8, int(px)))


SANS, SERIF, ITAL, GORDA, ANGOSTA = "Montserrat-SemiBold.ttf", "InstrumentSerif-Regular.ttf", "InstrumentSerif-Italic.ttf", "Montserrat-Black.ttf", "fa/BarlowCondensed-Medium.ttf"
SITIOS = [  # (fondo, marca, titular, bajada, botón, tinta, acento, fuente, tamaño, centrado)
    (_seda, "satín", "Color que\nse mueve", "Fondos vivos para tu marca", "Ver más", "#ffffff", "#ffffff", SANS, .125, False),
    (_esferas, "taller norte", "Objetos con\nun solo gesto", "Mesas, lámparas y otras rarezas", "Ver catálogo", "#1c120b", "#1c120b", GORDA, .105, False),
    (_tablero, "cuenta clara", "Tus números,\nsin rodeos", "Todo tu mes en una pantalla", "Entrar", "#f2f5ff", "#5b9dff", SANS, .105, False),
    (_trama, "marea", "FESTIVAL\nDE MAREA", "12–14 de junio, en el muelle", "Boletos", "#0b0b0d", "#2a2fe0", ANGOSTA, .19, False),
    (_onda_v, "murmullo", "La voz que\nsigue tu ritmo", "Locución en treinta idiomas", "Escuchar", "#ecfff6", "#c6ff3d", SANS, .10, False),
    (_dunas, "horizonte", "Donde el calor\ntiene forma", "Viajes lentos por el desierto", "Reservar", "#3a120c", "#3a120c", SERIF, .14, True),
    (_vidrio, "brasa", "Decide con\ntodo a la vista", "Datos que se entienden solos", "Probar", "#fff4ec", "#ffffff", SANS, .112, True),
    (_menta, "costura", "Pagos que\nembonan", "Cobra sin salir de tu tienda", "Empezar", "#ffffff", "#ffffff", SANS, .13, False),
    (_montes, "altura", "Sobre\nlas nubes", "Refugios a tres mil metros", "Ver rutas", "#fff6ee", "#ffffff", SERIF, .165, True),
    (_geo, "bloque", "Juega en\nserio", "Mobiliario para salones", "Cotizar", "#141414", "#ef4e3a", "fa/AbrilFatface-Regular.ttf", .15, False),
    (_malva, "orbe", "Ingeniería\ncreativa", "Equipos chicos, ideas enormes", "Hablemos", "#ffffff", "#ffffff", SANS, .118, False),
    (_noche, "vigilia", "Descansa.\nYa quedó.", "Tareas que se hacen de noche", "Activar", "#eef4ff", "#ffffff", SERIF, .15, False),
    (_petalos, "jardín", "Abre poco\na poco", "Meditación en cinco minutos", "Comenzar", "#17324d", "#17324d", SERIF, .15, False),
    (_arcos, "pauta", "Un mes en\ndiez minutos", "Planea, asigna y olvídate", "Crear plan", "#0b1020", "#1b3fe0", "sis/InterDisplay-SemiBold.otf", .108, False),
    (lambda w, h: _plano(w, h, "#d9d3c6"), "sobremesa", "Buen trabajo,\nbuena mesa", "Cocina de barrio desde 1998", "Reservar", "#1a1206", "#1a1206", ITAL, .17, True),
    (lambda w, h: _degr(_malla(w, h)[1], "#fbf7ef", "#f3e6d2"), "papel", "Menos trámite,\nmás oficio", "Expedientes que se llenan solos", "Ver demo", "#2b2018", "#8a4b1f", SERIF, .155, True),
]


def _sitio(n, w, h):
    arte, marca, tit, baj, btn, ink, ac, fnt, tam, cen = SITIOS[n]
    im = Image.fromarray(np.clip(arte(w, h), 0, 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    u, v = min(w, h), h > w
    mx = .055 * w if not v else .075 * w
    lum = lambda c: float(_hex(c).mean())
    d.text((mx, .058 * u), marca, font=_f("Montserrat-ExtraBold.ttf", .036 * u), fill=ink, anchor="lm")
    if v:
        for q in range(3):
            d.line((w - mx - .06 * w, .042 * u + q * .016 * u, w - mx, .042 * u + q * .016 * u), fill=ink, width=3)
    else:
        x = w - mx
        fb = _f("Montserrat-SemiBold.ttf", .024 * u)
        tw = d.textlength(btn, font=fb)
        d.rounded_rectangle((x - tw - 40, .058 * u - 21, x, .058 * u + 21), 21, fill=ac)
        d.text((x - tw / 2 - 20, .058 * u), btn, font=fb, fill="#ffffff" if lum(ac) < 140 else "#111111", anchor="mm")
        x -= tw + 74
        for item in ("Precios", "Historias", "Producto"):
            d.text((x, .058 * u), item, font=_f("Montserrat-Medium.ttf", .024 * u), fill=ink, anchor="rm")
            x -= d.textlength(item, font=_f("Montserrat-Medium.ttf", .024 * u)) + 34
    px = tam * u * (1.06 if v else 1.0)
    f = _f(fnt, px)
    while max(d.textlength(l, font=f) for l in tit.split("\n")) > w - 2 * mx:
        px *= .95
        f = _f(fnt, px)
    y = (.27 if not v else .16) * h
    for l in tit.split("\n"):
        d.text((w / 2 if cen else mx, y), l, font=f, fill=ink, anchor="mm" if cen else "lm")
        y += px * (1.0 if fnt in (SERIF, ITAL) else 1.06 if fnt != ANGOSTA else .9)
    y -= px * .16
    d.text((w / 2 if cen else mx, y + .03 * u), baj, font=_f("Montserrat-Medium.ttf", .032 * u), fill=ink, anchor="mm" if cen else "lm")
    fb = _f("Montserrat-SemiBold.ttf", .029 * u)
    tw, bh = d.textlength(btn, font=fb) + .075 * u, .078 * u
    bx, by = (w / 2 - tw / 2 if cen else mx), y + .085 * u
    d.rounded_rectangle((bx, by, bx + tw, by + bh), bh / 2, fill=ac)
    d.text((bx + tw / 2, by + bh / 2), btn, font=fb, fill="#ffffff" if lum(ac) < 140 else "#111111", anchor="mm")
    if n in (15, 14, 5):                                # tres fichas bajo la bajada
        g = .02 * w
        cw = (w - 2 * mx - 2 * g) / 3.0
        for q, t in enumerate(("Entradas", "Reservas", "Pendientes")):
            a = (mx + q * (cw + g), h * (.765 if not v else .72), mx + q * (cw + g) + cw, h * .93)
            d.rounded_rectangle(a, 14, fill="#ffffff" if n != 14 else "#1a1206")
            d.text((a[0] + 20, a[1] + 18), t, font=_f("Montserrat-Medium.ttf", .022 * u), fill="#6a5a4a" if n != 14 else "#cfc6b6")
            d.text((a[0] + 20, a[1] + 18 + .034 * u), ("128", "46", "9")[q], font=_f(SERIF, .075 * u), fill="#2b2018" if n != 14 else "#fff3c4")
    return im


# Paleta de las capturas: la misma del video (papel gris, hueso, tinta, noche) y una sola familia de acento, la brasa de la
# llama. Cada sitio dice cuánta saturación conserva y hacia qué tinta se inclinan sus sombras y sus luces.
HUMO, BRASA, NOCHE = (.16, "#0c0d10", "#eceae5"), (.62, "#120b08", "#f1e9de"), (.40, "#080b14", "#e6e9ee")
PALETA = {0: NOCHE, 1: BRASA, 2: NOCHE, 3: HUMO, 4: HUMO, 5: BRASA, 6: BRASA, 7: HUMO, 8: NOCHE, 9: BRASA, 10: HUMO, 11: NOCHE, 12: HUMO,
          13: HUMO, 14: HUMO, 15: HUMO}


def _etalona(im, n):
    sat, tinta, papel = PALETA[n]
    a = np.asarray(im).astype(np.float32)
    y = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    a = y + (a - y) * sat
    t = y / 255.0
    base = _hex(tinta) * (1 - t) + _hex(papel) * t           # tinta en las sombras, papel en las luces: nunca blanco ni negro puros
    return Image.fromarray(np.clip(base + (a - y) * .92, 0, 255).astype(np.uint8))


def sitios():
    out = []
    os.makedirs(os.path.join(HERE, "src", "sitios"), exist_ok=True)
    for n in range(len(SITIOS)):
        par = []
        for suf, (w, h) in (("", (1280, 800)), ("_v", (800, 1280))):
            rel = "src/sitios/%02d%s.jpg" % (n, suf)
            par.append(rel)
            if not os.path.exists(os.path.join(HERE, rel)):
                _etalona(_sitio(n, w, h), n).save(os.path.join(HERE, rel), quality=90)
        out.append(par)
    return out


# ----------------------------------------------------------------------------- la pieza
def edl(formato="16:9", ailab=False):
    H_ = formato == "16:9"
    W, H = (1920, 1080) if H_ else (1080, 1920)
    S = sitios()
    esc, cel = [a for a, _ in S], [b for _, b in S]
    f = {"fuente": "montserrat"} if ailab else {}
    ac = {"acento": [26, 122, 255]} if ailab else {}          # naranja #ff7a1a en BGR
    papel = {"papel": "#f3eee6"} if ailab else {}
    estelas = ["#ff7a1a", "#ffb020", "#ff4d2e", "#ffd166"] if ailab else ["#1f3fe0", "#5a2be0", "#c427c8", "#ff2f86"]
    anillo = {"colores_a": ["#ff7a1a", "#ff4d1f", "#ff8f3a"], "colores_b": ["#ff7a1a", "#ff3a1f", "#ff8a24", "#ff5a1a"]} if ailab else {
        "colores_a": ["#5163da", "#9753d7", "#c746c6", "#bc48cd", "#6c59e4", "#5163da"], "colores_b": ["#f28a4d", "#e9527c", "#f28750", "#de4c80"]}   # un 24 % menos saturados que los del plugin
    campo = {"cuantas": 38}
    if ailab:                                                  # sin la llama rosada: todo en la gama de la marca
        campo["paletas"] = [["#ea6218", "#f4ac5c", "#eedec6", "#e0cce6"], ["#f03c14", "#f4884e", "#eed0b4", "#ecc4ba"]]
    T = lambda **k: dict(k, **f)
    k = .82 if ailab else 1.0                                  # Montserrat es más ancha que Arimo
    frase = "Y te entrega treinta."
    tf = .125 * k
    # tarjetas: en vertical se alternan capturas de escritorio y de celular
    tar = [esc[n] for n in (7, 11, 0, 14, 8, 15, 9, 6, 10, 12, 3, 1, 5, 2, 13, 4)]
    if not H_:
        tar = [(cel if q % 3 == 1 else esc)[int(p.split("/")[-1][:2])] for q, p in enumerate(tar)]
    fondos = [(esc if H_ else cel)[n] for n in (0, 1, 2, 3, 4, 6, 11, 9, 8, 13, 10, 15)]
    shots = [
        # 0–47    cuenta tecleada sobre papel; los dígitos ruedan
        T(scene="tm_tecleo", dur=48, texto="Idea 199", cada=3, cursor="_", tam=.30 * k if H_ else .205 * k, deriva=.045, renglones=1,
          rueda={"en": 27, "a": "Idea 200", "paso": 3, "dur": 13}, **papel),
        # 48–95   golpe: letras en cajas sobre un arco
        T(scene="tm_golpe", dur=48, texto="IDEA 200", alto=.42 if H_ else .44, curva=.13, giro=18, sale=8, **ac),
        # 96–239  caja de texto sobre 12 capturas (una cada 12 cuadros)
        T(scene="tm_caja", dur=144, texto="Hazme una página web.", cada=4, inicio=0, tam=.092 * k if H_ else .112 * k, fondos=fondos, cada_fondo=12),
        # 240–315 segunda frase sobre papel, con dos destellos de matriz
        T(scene="tm_tecleo", dur=76, texto=frase, cada=2.6, cursor="|", tam=tf, destellos=[[6, 5], [72, 4]], **papel),
        # 316–431 las tarjetas entierran la frase y todo se rompe en mosaico
        T(scene="tm_pila", dur=116, texto=frase, tam=tf, tarjetas=tar, cuantas=32, rompe=16, **papel),
        # 432–527 palabra enorme en matriz
        T(scene="tm_palabra", dur=96, texto="RUIDO", alto=.52, desde=4.6, entra=12, destello=3, sale=18),
        # 528–677 ráfaga radial con frase tecleada; la última palabra se desprende
        T(scene="tm_rafaga", dur=150, texto="Lo que falta es criterio.", cada=3.2, pausas=[[16, 14]], tam=.112 * k, colores=estelas, sube=13, baja=[68, 78],
          cae={"desde": 120, "dur": 24, "palabra": "criterio.", "alto": .34, "separa": .10}),
        # 678–719 la palabra, ya enorme, con una caja por letra
        T(scene="tm_palabra", dur=42, texto="criterio.", alto=.34, separa=.10, desde=1.0, entra=1, destello=5, cajas=True, sale=12, celda=.0102, deriva=.01, **ac),
        # 720–815 una sola llama
        T(scene="tm_llama", dur=96, texto="Una idea", cada=2.4, inicio=4, tam=.15 * k, pos=[.33, .5] if H_ else [.5, .2],
          llamas=[{"x": .73 if H_ else .5, "y": .765 if H_ else .80, "alto": .66 if H_ else .80, "ancho": .150, "en": 3}]),
        # 816–865 un campo de llamas alrededor del texto
        T(scene="tm_llama", dur=50, texto="bien cuidada", listo=True, tam=.15 * k, destello=2, destello_fin=2, campo=campo),
        # 866–959 tubo de luces que cambia de color
        T(scene="tm_anillo", dur=94, texto="dale vueltas", tam=.15 * k, puntos=15, traza=30, cambia=46, **anillo),
        # 960–1103 cohete, fuego y nubes
        T(scene="tm_cohete", dur=144, texto="Luego", texto2="Luego, lánzala.", tam=.135 * k if H_ else .14 * k, despega=48, lleno=132, destello=2),
        # 1104–1199 palabra final sobre papel, saliendo de las nubes
        T(scene="tm_tecleo", dur=96, texto="Hoy mismo.", listo=True, negrita=True, golpe=True, tam=.235 * k, con_cursor=False, deriva=.012, nubes={"dur": 26}, **papel),
    ]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": [], "gfx": []}


if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None

    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
        print(nombre, sum(s["dur"] for s in e["shots"]), "cuadros")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_ailab.json", edl("16:9", True))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_ailab_916.json", edl("9:16", True))
