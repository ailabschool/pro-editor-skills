"""Plugin e_collages: escenas de collage del tramo 30.000–45.958 s (cuadros 720–1102) de la referencia.

Escenas generadas (SHOTS, "scene": nombre):
  muro_tarjetas   muro 3D de ~25 tarjetas en varias profundidades con retroceso 1 -> 0.22 (31.625 s, 25 f)
  telefono_mano   mano con teléfono y orbe de asistente de voz sobre fondo cálido desenfocado (32.667 s, 16 f)
  telefono_macro  teléfono macro inclinado con cuadrícula de fotos, reenfoque y scroll (33.333 s y 33.958 s)
  muro_duotono    muro de capturas en duotono azul petróleo que se aleja + cabezas recortadas en gris (39.417 s, 53 f; 41.625 s, 14 f)
  neg_gris_negro  negativo del saliente -> gris #CBC7C8 -> negro #03070B (42.208 s, 3 f)
  triptico        tres franjas de marca apiladas (42.333 s, 24 f)
  caballo_hud     tarjeta insertada con caballo + HUD de rastreo sobre siluetas desenfocadas (43.333 s, 16 f)
  siluetas        manada en silueta con mapa de degradado granate -> naranja -> crema (44.000 s, 19 f; el pixelado
                  tartamudo lo pone el núcleo con tout {"type":"pixel"})

Todo el material es generado por código o de dominio público (/home/claude/demo/src). Las "cabezas" son bustos
sin rostro generados (maniquíes), nunca personas reales. Las marcas son texto propio ("AI LAB", "Modelo 5.5").
"""
import math, random, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC = "/home/claude/demo/src/"
SERIF = PE.fsis("LiberationSerif-Regular.ttf")
_cache = {}


# ----------------------------------------------------------------------------- utilidades comunes
def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _clip_frame(name, t):
    """Cuadro de un clip de dominio público (cacheado)."""
    key = ("clip", name, round(t, 2))
    if key not in _cache:
        c = cv2.VideoCapture(SRC + name)
        c.set(cv2.CAP_PROP_POS_FRAMES, int(t * 24))
        ok, f = c.read()
        _cache[key] = f if ok else np.zeros((480, 640, 3), np.uint8)
    return _cache[key]


def _still(name):
    key = ("still", name)
    if key not in _cache:
        im = cv2.imread(SRC + name)
        m = max(im.shape[:2])
        if m > 1400:
            im = cv2.resize(im, None, fx=1400 / m, fy=1400 / m, interpolation=cv2.INTER_AREA)
        _cache[key] = im
    return _cache[key]


def _lut(stops):
    key = ("lut", tuple(map(tuple, stops)))
    if key not in _cache:
        xs = np.linspace(0, 1, 256)
        pos = [s[0] for s in stops]
        cols = np.array([_hex(s[1]) for s in stops], np.float32)
        lut = np.zeros((256, 1, 3), np.uint8)
        for c in range(3):
            lut[:, 0, c] = np.clip(np.interp(xs, pos, cols[:, c]), 0, 255)
        _cache[key] = lut
    return _cache[key]


def _gmap(img, stops):
    """Mapa de degradado (luma -> paleta)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.LUT(cv2.merge([g, g, g]), _lut(stops))


def _paste(dst, img, x0, y0, alpha=None):
    """Pega img (BGR) con esquina sup-izq (x0, y0), recortando a dst. alpha opcional float HxW 0..1."""
    H, W = dst.shape[:2]
    h, w = img.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    ax0, ay0 = max(0, x0), max(0, y0)
    ax1, ay1 = min(W, x0 + w), min(H, y0 + h)
    if ax1 <= ax0 or ay1 <= ay0:
        return
    s = img[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0]
    if alpha is None:
        dst[ay0:ay1, ax0:ax1] = s
    else:
        a = alpha[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0][..., None]
        roi = dst[ay0:ay1, ax0:ax1].astype(np.float32)
        dst[ay0:ay1, ax0:ax1] = (roi * (1 - a) + s.astype(np.float32) * a).astype(np.uint8)


def _cover(img, W, H):
    """Escala y recorta al centro para llenar W x H sin deformar (formatos que no son 16:9)."""
    h, w = img.shape[:2]
    k = max(W / w, H / h)
    im = cv2.resize(img, (max(W, int(round(w * k))), max(H, int(round(h * k)))))
    y0, x0 = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    return im[y0:y0 + H, x0:x0 + W]


def _pil_text(d, xy, text, size, fill, font_path=None, anchor="la"):
    f = ImageFont.truetype(font_path or os.path.join(PE.FONTS, "Montserrat-SemiBold.ttf"), size)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


# ----------------------------------------------------------------------------- 1. muro 3D de tarjetas
# Curva medida (escala de la tarjeta principal por cuadro desde 31.625 s): casi quieta 8 f (1 -> 0.72) y luego
# el retroceso fuerte a 0.22, asentado en el cuadro 18.
WALL_CURVE = [1.0, .97, .93, .9, .86, .83, .79, .75, .72, .62, .49, .43, .37, .31, .27, .245, .23, .225, .22]

_CARD_SOURCES = [("c", "clip_12_horses.mp4", 2.0), ("s", "still_02_engraving_portrait.jpg", 0), ("c", "clip_10_ocean.mp4", 3),
                 ("s", "still_06_map.jpg", 0), ("c", "clip_04_city_night.mp4", 1), ("c", "clip_11_crowd.mp4", 4),
                 ("s", "still_03_moon_earthrise.jpg", 0), ("c", "clip_06_office.mp4", 2), ("c", "clip_01_rocket.mp4", 3),
                 ("c", "clip_07_printing.mp4", 5), ("s", "still_05_newspaper.jpg", 0), ("c", "clip_03_clouds.mp4", 2),
                 ("c", "clip_05_factory.mp4", 6), ("c", "clip_08_bank.mp4", 1), ("c", "clip_02_earth.mp4", 4),
                 ("s", "still_04_blueprint.jpg", 0), ("c", "clip_09_computers.mp4", 5), ("c", "clip_12_horses.mp4", 6)]
# cada tarjeta conserva "su" color: paletas tipo pintura / foto a color / callejera
_CARD_TINTS = [
    [(0, "#120b08"), (.45, "#7a3b22"), (.8, "#d9b07a"), (1, "#f6e7c8")],      # óleo cálido
    [(0, "#05080c"), (.5, "#2f5b7a"), (.85, "#c9b38c"), (1, "#f2ead8")],      # azul/crema
    [(0, "#0a0505"), (.4, "#8c1f1f"), (.75, "#e0904a"), (1, "#fbe2b8")],      # rojo pop
    [(0, "#060a06"), (.5, "#3e6b4a"), (.85, "#d6cf9e"), (1, "#f4f1de")],      # verde viejo
    [(0, "#0b0710"), (.45, "#5b3a7a"), (.8, "#e3a3a0"), (1, "#fde9e2")],      # violeta/rosa
    [(0, "#080808"), (.5, "#6e6a62"), (1, "#efe9dc")],                        # BN cálido
]


def _card_img(n, seed):
    typ, name, t = _CARD_SOURCES[n % len(_CARD_SOURCES)]
    key = ("card", n, seed)
    if key not in _cache:
        im = _clip_frame(name, t) if typ == "c" else _still(name)
        rnd = random.Random(seed * 31 + n)
        # recorte de aspecto variado (retrato, apaisado, cuadrado)
        ar = {0: .78, 1: 1.5}.get(n, rnd.choice([.75, .8, 1.0, 1.33, 1.5, .7]))
        h, w = im.shape[:2]
        if w / h > ar:
            nw = int(h * ar); x = rnd.randint(0, w - nw); im = im[:, x:x + nw]
        else:
            nh = int(w / ar); y = rnd.randint(0, h - nh); im = im[y:y + nh]
        im = cv2.resize(im, (int(640 * min(ar, 1.5)), int(640 * min(ar, 1.5) / ar)), interpolation=cv2.INTER_AREA)
        _cache[key] = cv2.addWeighted(_gmap(im, _CARD_TINTS[(n * 7 + seed) % len(_CARD_TINTS)]), .85, im, .15, 0)
    return _cache[key]


def _card_propia(R, srcs, n, seed):
    """Tarjeta del muro con TU material: srcs = lista de rutas o de [ruta, segundo, look]; conserva el color de cada imagen."""
    c = srcs[n % len(srcs)]
    ruta, t, look = (c + [0, "none"])[:3] if isinstance(c, list) and len(c) < 3 else (c if isinstance(c, list) else [c, 0, "none"])
    vuelta = n // len(srcs)                       # si se repite, otro momento y otro recorte
    key = ("propia", ruta, t, n, seed)
    if key not in _cache:
        im = R.source(ruta).frame(t + .6 * vuelta)
        rnd = random.Random(seed * 31 + n)
        ar = {0: 1.5, 1: 1.5}.get(n, rnd.choice([.75, .8, 1.0, 1.33, 1.5, 1.78]))
        h, w = im.shape[:2]
        cw, ch = (h * ar, h) if w / h > ar else (w, w / ar)
        z = 1 + .35 * (vuelta % 3)
        cw, ch = int(cw / z), int(ch / z)
        x, y = rnd.randint(0, w - cw), rnd.randint(0, h - ch)
        im = cv2.resize(im[y:y + ch, x:x + cw], (int(640 * min(ar, 1.5)), int(640 * min(ar, 1.5) / ar)), interpolation=cv2.INTER_AREA)
        _cache[key] = PE.grade(im, look) if look != "none" else im
    return _cache[key]


def _wall_layout(seed, n, vert=False, asp=.5625):
    """Tarjetas en espacio de mundo (unidades = ancho de cuadro a escala 1). d = profundidad relativa (1 = plano principal).
    vert: rejilla más angosta y más alta (el retroceso vertical termina en 0.4, no en 0.22)."""
    rnd = random.Random(seed)
    cards = [dict(x=-.08, y=.07, w=.43, d=1.0, n=0)]          # la tarjeta principal (826 px de ancho al inicio)
    cards.append(dict(x=.36, y=-.27, w=.36, d=1.0, n=1))      # la de arriba a la derecha que se asoma desde f0
    cols, rows = 10, 8                                         # rejilla aproximada que llena el cuadro a 0.22
    if vert:
        cards = [dict(x=-.04, y=.05, w=.62, d=1.0, n=0), dict(x=.3, y=-.62, w=.5, d=1.0, n=1)]
        cols, rows = 7, int(round(2.6 * asp / .36)) + 3
    k = 2
    for r in range(rows):
        for c in range(cols):
            x = (c - (cols - 1) / 2) * .46 + rnd.uniform(-.12, .12)
            y = (r - (rows - 1) / 2) * .36 + rnd.uniform(-.08, .08)
            w = rnd.uniform(.3, 1.3) * .62
            d = rnd.uniform(.85, 1.5)
            # al inicio (cámara en 1) solo se ven la principal y la de arriba a la derecha: el resto debe caer fuera
            sc0 = 1 / d
            hw, hh = w * sc0 / 2, w * .75 * sc0 / 2
            if abs(x * sc0) - hw < .52 and abs(y * sc0) - hh < (asp / 2 + .01 if vert else .29):
                continue
            cards.append(dict(x=x, y=y, w=w, d=d, n=k)); k += 1
    # dos tarjetas muy cercanas que pasan desenfocadas por la izquierda (f763–f770)
    cards.append(dict(x=-.62, y=.12, w=.5, d=.42, n=k + 1))
    cards.append(dict(x=.75, y=.1, w=.35, d=.5, n=k + 2))
    return cards[:n] if n else cards


def muro_tarjetas(R, s, i, k):
    """Muro 3D de tarjetas con retroceso de cámara (31.625–32.667 s, 25 f).
    Medido: tarjeta principal 826 px -> ~180 px (1 -> 0.22), 8 f casi quietos y el resto en ~8 f, asentado en f18.
    Huecos #0B0A0C; ~25 tarjetas visibles al final, alineadas a los ejes, sin borde ni sombra; 3+ profundidades
    (d 0.42–1.6) con paralaje; las cercanas desenfocadas (DOF) y desenfoque radial de hasta ~40 px en el tirón.
    Parámetros: seed, curve (lista de escalas por cuadro), srcs (tus imágenes o clips; ver _card_propia)."""
    W, H = R.W, R.H
    curve = s.get("curve", WALL_CURVE)
    z = curve[min(i, len(curve) - 1)]
    zprev = curve[min(max(i - 1, 0), len(curve) - 1)]
    vert = PE.fmt(W, H) != "h"
    if vert:                                  # vertical: el retroceso termina en 0.4 para que las tarjetas se lean
        z, zprev = 1 - (1 - z) * .77, 1 - (1 - zprev) * .77
    D = 1 / z                                 # distancia de la cámara al plano principal
    f = np.full((H, W, 3), _hex("#0b0a0c"), np.uint8)
    cx0, cy0 = W * .5 - .03 * W * (1 - z), H * .5
    lay = _wall_layout(s.get("seed", 7), 0, vert, H / W)
    for c in sorted(lay, key=lambda c: -c["d"]):
        dist = D + c["d"] - 1
        if dist <= .05:
            continue
        sc = 1 / dist
        cw = int(c["w"] * W * sc)
        if cw < 6:
            continue
        im = _card_propia(R, s["srcs"], c["n"], s.get("seed", 7)) if s.get("srcs") else _card_img(c["n"], s.get("seed", 7))
        ch = int(cw * im.shape[0] / im.shape[1])
        if cw > 4 * W or ch > 4 * H:
            continue
        x = cx0 + c["x"] * W * sc - cw / 2
        y = cy0 + c["y"] * W * sc - ch / 2
        if x > W or y > H or x + cw < 0 or y + ch < 0:
            continue
        t = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA if cw < im.shape[1] else cv2.INTER_LINEAR)
        blur = abs(c["d"] - 1) * 26 * min(sc, 2.5) if c["d"] < .8 else (c["d"] - 1) * 3
        if blur > .6:
            t = cv2.GaussianBlur(t, (0, 0), blur)
        _paste(f, t, x, y)
    ratio = z / zprev
    if ratio < .97:
        f = PE.zoom_blur(f, min((1 - ratio) * 1.1, .35), cx=cx0 / W, cy=cy0 / H)
    return f


# ----------------------------------------------------------------------------- 2. teléfonos
def _rounded(mask, x0, y0, x1, y1, r, val=255):
    cv2.rectangle(mask, (x0 + r, y0), (x1 - r, y1), val, -1)
    cv2.rectangle(mask, (x0, y0 + r), (x1, y1 - r), val, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(mask, (cx, cy), r, val, -1, cv2.LINE_AA)


def _warm_bg(W, H, seed):
    """Fondo cálido desenfocado: mesa de madera clara, libro amarillo arriba, bola de estambre roja a la derecha."""
    key = ("warm", W, H, seed)
    if key not in _cache:
        f = np.zeros((H, W, 3), np.float32)
        yy = np.linspace(0, 1, H)[:, None]
        f[:] = np.array(_hex("#9c7a63"), np.float32) * (1 - yy[..., None] * .3)
        g = f.astype(np.uint8)
        cv2.rectangle(g, (int(W * .05), int(H * .02)), (int(W * .6), int(H * .2)), _hex("#4d6d73"), -1)
        cv2.rectangle(g, (int(W * .08), int(H * .2)), (int(W * .62), int(H * .27)), _hex("#c9a35a"), -1)
        cv2.circle(g, (int(W * .93), int(H * .75)), int(H * .14), _hex("#7a2e30"), -1)
        n = np.random.default_rng(seed).normal(0, 6, (H // 8, W // 8, 1)).astype(np.float32)
        g = np.clip(g + cv2.resize(n, (W, H))[..., None], 0, 255).astype(np.uint8)
        _cache[key] = cv2.GaussianBlur(g, (0, 0), 22)
    return _cache[key].copy()


def telefono_mano(R, s, i, k):
    """Mano con teléfono y orbe de asistente de voz (32.667–33.333 s, 16 f).
    Medido: teléfono vertical inclinado ~-12°, a la derecha del centro (x 0.52–0.73 W, y 0.05–0.95 H), funda clara,
    pantalla blanca con orbe azul-gris; fondo cálido desenfocado (#866450 / #A4A4A3 / #3E151F); empuje +0.28 %/f."""
    W, H = R.W, R.H
    f = _warm_bg(W, H, 3)
    ph = np.zeros((H, W, 3), np.uint8)
    m = np.zeros((H, W), np.uint8)
    pw, phh = int(W * .17), int(H * .78)
    x0, y0 = int(W * .545), int(H * .08)
    Wo, Ho = W, H
    if PE.fmt(W, H) != "h":                   # vertical: teléfono de 0.4 W con su proporción, centrado; la mano se mide con él
        pw = int(W * .4); phh = int(pw * 2.05)
        x0, y0 = int(W * .36), int(H * .46 - phh * .5)
        W, H = int(pw / .17), int(phh / .78)  # cuadro "virtual" para las medidas de la mano
    _rounded(m, x0, y0, x0 + pw, y0 + phh, int(pw * .2))
    ph[m > 0] = _hex("#d9d6d6")
    sm = np.zeros_like(m)
    _rounded(sm, x0 + 12, y0 + 12, x0 + pw - 12, y0 + phh - 12, int(pw * .17))
    ph[sm > 0] = _hex("#e9eef0")
    # orbe del asistente (degradado azul) + píldora de cámara + botones mínimos
    oc = (x0 + pw // 2, y0 + int(phh * .5))
    for r in range(int(pw * .24), 0, -2):
        t = r / (pw * .24)
        col = np.array(_hex("#3d6f9a")) * (1 - t) * .3 + np.array(_hex("#a9c4d8")) * (.7 + .3 * t) * t + np.array(_hex("#f2f6f8")) * (1 - t) * .7
        cv2.circle(ph, (oc[0] - int(r * .15), oc[1] - int(r * .15)), r, tuple(int(v) for v in np.clip(col, 0, 255)), -1, cv2.LINE_AA)
    cv2.ellipse(ph, (x0 + pw // 2, y0 + 40), (36, 12), 0, 0, 360, (20, 20, 20), -1, cv2.LINE_AA)
    cv2.circle(ph, (x0 + pw - 50, y0 + phh - 60), 14, (40, 40, 40), -1, cv2.LINE_AA)
    # mano: palma bajo el teléfono, pulgar a la izquierda y dedos curvos a la derecha (formas de piel suaves)
    skin, skin_d = _hex("#d6a58a"), _hex("#a8735c")
    hm = np.zeros((Ho, Wo, 3), np.uint8); ha = np.zeros((Ho, Wo), np.uint8)
    cv2.ellipse(ha, (x0 + int(pw * .35), y0 + int(phh * .98)), (int(pw * .55), int(H * .22)), -25, 0, 360, 255, -1)
    cv2.ellipse(ha, (x0 - int(pw * .02), y0 + int(phh * .62)), (int(pw * .1), int(H * .14)), 15, 0, 360, 255, -1)
    for j in range(4):
        cv2.ellipse(ha, (x0 + pw + 4, y0 + int(phh * (.45 + .1 * j))), (int(pw * .12), int(H * .035)), 0, 0, 360, 255, -1)
    cv2.ellipse(ha, (x0 - int(pw * 1.2), y0 + int(phh * 1.05)), (int(W * .25), int(H * .12)), -32, 0, 360, 255, -1)  # antebrazo
    W, H = Wo, Ho
    hm[:] = skin
    shade = np.linspace(1.0, .78, W)[None, :, None]
    hm = (hm * shade).astype(np.uint8)
    cv2.ellipse(hm, (x0 - int(pw * 1.0), y0 + int(phh * 1.0)), (int(pw * .5), int(H * .06)), -32, 0, 360, _hex("#3a3a3a"), -1)  # pulsera
    a_ph = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255
    f = (f * (1 - a_ph[..., None]) + ph * a_ph[..., None]).astype(np.uint8)
    a_h = cv2.GaussianBlur(ha, (0, 0), 6).astype(np.float32) / 255
    f = (f * (1 - a_h[..., None]) + cv2.GaussianBlur(hm, (0, 0), 3) * a_h[..., None]).astype(np.uint8)
    # inclinación ~-12° y empuje de 0.28 %/f
    sc = 1 + .0028 * i
    M = cv2.getRotationMatrix2D((W * .63, H * .5) if PE.fmt(W, H) == "h" else (x0 + pw / 2, y0 + phh / 2), 12, sc)
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def _photo_grid(seed, cols=4, rows=7, cell=300):
    key = ("grid", seed)
    if key not in _cache:
        rnd = random.Random(seed)
        names = [n for n in os.listdir(SRC) if n.startswith("clip_")]
        g = np.full((rows * cell, cols * cell, 3), 12, np.uint8)
        for r in range(rows):
            for c in range(cols):
                im = _clip_frame(rnd.choice(names), rnd.uniform(.5, 7))
                h, w = im.shape[:2]; q = min(h, w)
                im = im[(h - q) // 2:(h + q) // 2, (w - q) // 2:(w + q) // 2]
                im = cv2.resize(im, (cell - 8, cell - 8))
                im = _gmap(im, [(0, "#060708"), (.45, "#1f4f63"), (.75, "#c98a4a"), (1, "#f1e2c8")] if (r + c) % 3 == 0 else
                           [(0, "#040607"), (.5, "#2c6f86"), (1, "#d5e6e8")])
                g[r * cell + 4:(r + 1) * cell - 4, c * cell + 4:(c + 1) * cell - 4] = im
        _cache[key] = g
    return _cache[key]


def telefono_macro(R, s, i, k):
    """Teléfono macro inclinado con cuadrícula de fotos (33.333 s, 14 f y 33.958 s, 16 f).
    Medido: pantalla en perspectiva fuerte (arriba se aleja), franja nítida en el tercio central, resto desenfocado;
    scroll vertical y alejamiento total 0.973 en la segunda toma; dedo desenfocado arriba a la derecha;
    paleta #070406 / #728487 / #32342F con teal/naranja. Parámetros: seed, scroll (px/f), s0, s1, focus."""
    W, H = R.W, R.H
    g = _photo_grid(s.get("seed", 5))
    gh, gw = g.shape[:2]
    off = int(s.get("scroll", 6) * i) % (gh // 2)
    g2 = np.vstack([g, g])[off:off + int(gh * .8)]
    p = i / max(s["dur"] - 1, 1)
    sc = s.get("s0", 1.0) + (s.get("s1", 1.0) - s.get("s0", 1.0)) * p
    src_q = np.float32([[0, 0], [g2.shape[1], 0], [g2.shape[1], g2.shape[0]], [0, g2.shape[0]]])
    cx = W * .5
    top, bot = H * -.05, H * 1.15
    tw, bw = W * (.55 if PE.fmt(W, H) == "h" else .72) * sc, W * 1.15 * sc
    dst = np.float32([[cx - tw / 2, top], [cx + tw / 2, top], [cx + bw / 2, bot], [cx - bw / 2, bot]])
    Mx = cv2.getPerspectiveTransform(src_q, dst)
    f = cv2.warpPerspective(g2, Mx, (W, H), borderValue=_hex("#070406"))
    # bisel del teléfono: bordes oscuros laterales
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [dst.astype(np.int32)], 255)
    f[m == 0] = _hex("#120c0c")
    # barra de iconos abajo
    for j in range(5):
        cv2.circle(f, (int(cx + (j - 2) * W * .17), int(H * .965)), 16, (60, 70, 72), -1, cv2.LINE_AA)
    # foco: banda nítida que se mueve (reenfoque)
    foc = s.get("focus", [.45, .55])
    fy = foc[0] + (foc[1] - foc[0]) * p
    f = PE.tilt_dof(f, 1.6, "y", fy, .18)
    # dedo desenfocado arriba a la derecha + luz de ventana
    fa = np.zeros((H, W), np.uint8)
    cv2.ellipse(fa, (int(W * .78), int(H * .02)), (int(W * .09), int(H * .3)), -30, 0, 360, 255, -1)
    fa = cv2.GaussianBlur(fa, (0, 0), 30).astype(np.float32) / 255 * .85
    f = (f * (1 - fa[..., None]) + np.array(_hex("#5a3a2c"), np.float32) * fa[..., None]).astype(np.uint8)
    return f


# ----------------------------------------------------------------------------- 3. muro duotono con cabezas
DUO = [(0, "#010206"), (.25, "#032527"), (.55, "#296b6a"), (.78, "#4f968e"), (1, "#b1afa0")]
WORDS = ["AI LAB", "Modelo 5", "Agente", "Nube", "Datos", "Laboratorio", "Asistente", "Modelo 5.5", "Panel", "Código"]


def _fake_ui(w, h, rnd):
    """Captura de pantalla falsa (página clara con título, renglones, botones y avatares), en escala de grises."""
    im = Image.new("L", (w, h), rnd.choice([228, 236, 214, 40]))
    d = ImageDraw.Draw(im)
    dark = im.getpixel((0, 0)) < 128
    ink = 225 if dark else 40
    mid = 150 if dark else 120
    y = int(h * .08)
    if rnd.random() < .6:
        _pil_text(d, (int(w * .08), y), rnd.choice(WORDS), int(h * rnd.uniform(.09, .16)), ink,
                  SERIF if rnd.random() < .5 else None)
        y += int(h * .22)
    for _ in range(rnd.randint(3, 8)):
        if y > h * .92:
            break
        kind = rnd.random()
        if kind < .5:
            d.rectangle([int(w * .08), y, int(w * rnd.uniform(.3, .85)), y + max(int(h * .025), 3)], fill=mid)
            y += int(h * .06)
        elif kind < .75:
            r = int(h * .04)
            d.ellipse([int(w * .08), y, int(w * .08) + 2 * r, y + 2 * r], fill=ink)
            _pil_text(d, (int(w * .08) + 3 * r, y), rnd.choice(WORDS), int(r * 1.6), ink)
            y += int(h * .12)
        else:
            d.rectangle([int(w * .08), y, int(w * .6), y + int(h * .16)], outline=mid, width=2)
            d.rectangle([int(w * .1), y + int(h * .04), int(w * .25), y + int(h * .07)], fill=ink)
            y += int(h * .21)
    a = np.asarray(im)
    return cv2.merge([a, a, a])


def _screens(seed, W, H):
    """Retícula irregular de capturas (anchos ~25/35/25 % y piezas parciales en las orillas), canaletas 6–10 px #03070A.
    Lienzo 1.6x el cuadro para poder alejarse hasta 0.652."""
    key = ("screens", seed, W, H)
    if key not in _cache:
        rnd = random.Random(seed)
        CW, CH = int(W * 1.9), int(H * 1.75)
        c = np.full((CH, CW, 3), _hex("#03070a"), np.uint8)
        y = -int(H * .1)
        while y < CH:
            rh = int(H * rnd.uniform(.36, .55))
            x = -int(W * rnd.uniform(.05, .2))
            while x < CW:
                cw = int(W * rnd.choice([.3, .45, .32, .4, .28]))
                g = rnd.randint(6, 10)
                ui = _fake_ui(cw - g, rh - g, rnd)
                _paste(c, ui, x, y)
                x += cw
            y += rh
        c = _gmap(c, DUO)
        c[::5] = (c[::5] * .92).astype(np.uint8)          # líneas de barrido de 5 px (~8 %)
        _cache[key] = c
    return _cache[key]


def _bust(seed, w, h):
    """Busto sin rostro generado (maniquí) en gris con alfa duro: cabeza, pelo, cuello, hombros y cuello de camisa.
    Contraste ~1.2, halo oscuro leve. Devuelve (BGR, alfa float)."""
    key = ("bust", seed, w, h)
    if key not in _cache:
        rnd = random.Random(seed)
        a = np.zeros((h, w), np.uint8)
        hx, hy = w // 2 + rnd.randint(-w // 20, w // 20), int(h * .3)
        hr_x, hr_y = int(w * rnd.uniform(.16, .2)), int(h * rnd.uniform(.2, .24))
        cv2.ellipse(a, (hx, hy), (hr_x, hr_y), 0, 0, 360, 255, -1, cv2.LINE_AA)
        cv2.rectangle(a, (hx - int(hr_x * .5), hy), (hx + int(hr_x * .5), int(h * .72)), 255, -1)
        cv2.ellipse(a, (w // 2, h + int(h * .02)), (int(w * .48), int(h * .36)), 0, 180, 360, 255, -1, cv2.LINE_AA)
        cv2.rectangle(a, (int(w * .02), int(h * .85)), (int(w * .98), h), 255, -1)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        light = 1 - .55 * np.clip((xx - hx + hr_x) / (2.4 * hr_x), 0, 1)       # luz desde la izquierda
        base = np.full((h, w), rnd.uniform(120, 150), np.float32) * light
        # pelo: casquete más oscuro
        hair = np.zeros((h, w), np.uint8)
        cv2.ellipse(hair, (hx, hy - int(hr_y * .25)), (int(hr_x * 1.05), int(hr_y * .85)), 0, 180, 360, 255, -1)
        base[hair > 0] = 45 + 25 * light[hair > 0]
        # sombra bajo la quijada y en los hombros, solapas de camisa
        base[(yy > hy + hr_y * .8) & (yy < hy + hr_y * 1.25) & (np.abs(xx - hx) < hr_x * .55)] *= .55
        sh = np.zeros((h, w), np.uint8)
        cv2.fillPoly(sh, [np.array([[hx - int(hr_x * .6), int(h * .74)], [hx, int(h * .9)], [hx + int(hr_x * .6), int(h * .74)],
                                    [hx + int(w * .3), h], [hx - int(w * .3), h]], np.int32)], 255)
        base[sh > 0] = base[sh > 0] * .5 + rnd.uniform(20, 60)
        n = np.random.default_rng(seed).normal(0, 9, (h, w)).astype(np.float32)
        g = np.clip((base + cv2.GaussianBlur(n, (0, 0), 1.2) - 128) * 1.2 + 128, 0, 255).astype(np.uint8)
        col = cv2.merge([g, g, g])
        # halo oscuro leve: oscurece el borde interno
        er = cv2.erode(a, np.ones((9, 9), np.uint8))
        col[(a > 0) & (er == 0)] = (col[(a > 0) & (er == 0)] * .6).astype(np.uint8)
        _cache[key] = (col, a.astype(np.float32) / 255)
    return _cache[key]


# orden y cuadro de entrada de cada cabeza (cuadro local de la escena de 53 f): centro 39.79 s, derecha 40.04,
# izquierda 40.29, extremos 40.67 y 41.0. x = centro (fracción de W), w = ancho del busto (fracción de W) al final.
HEADS = [dict(t=9, x=.47, w=.42, top=.27, seed=11), dict(t=15, x=.72, w=.33, top=.36, seed=12),
         dict(t=21, x=.27, w=.33, top=.38, seed=13), dict(t=30, x=.92, w=.26, top=.52, seed=14),
         dict(t=38, x=.08, w=.26, top=.5, seed=15)]


def muro_duotono(R, s, i, k):
    """Muro de capturas en duotono azul petróleo + cabezas recortadas (39.417 s, 53 f; variante 41.625 s, 14 f).
    Medido: mapa #010206 -> #032527 -> #296B6A -> #4F968E -> #B1AFA0; barrido de 5 px; alejamiento expo-out
    s *= 1 - 0.04·0.94^n (1 -> 0.652 en 52 f), ancla arriba-izquierda del centro (0.42, 0.40).
    Cabezas en gris neutro que suben ~1/3 H por cuadro con desenfoque vertical ~15 px y barra de corte el primer
    cuadro; nítidas en ~5 f; crecen +0.7 %/f. Separación RGB 3–4 px en bordes + 3–8 bloques desplazados en
    los cuadros 'glitch'. Parámetros: seed (fondo), i0 (cuadro de cabezas al empezar), bg_s (escala fija del fondo,
    variante), dark (ganancia del fondo), glitch [[a,b],...]."""
    W, H = R.W, R.H
    c = _screens(s.get("seed", 21), W, H)
    CH, CW = c.shape[:2]
    if s.get("bg_s"):
        sc = s["bg_s"]
    else:
        sc = 1.0
        for n in range(i):
            sc *= 1 - .04 * .94 ** n
    ax, ay = .42, .40                       # ancla (fracción del cuadro)
    vw, vh = W / sc, H / sc
    # el punto del lienzo bajo el ancla queda fijo mientras la cámara se aleja
    x0 = (CW - W) / 2 + ax * W - ax * vw
    y0 = (CH - H) / 2 + ay * H - ay * vh
    M = np.float32([[sc, 0, -x0 * sc], [0, sc, -y0 * sc]])
    f = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR, borderValue=_hex("#010206"))
    if s.get("dark"):
        f = cv2.convertScaleAbs(f, alpha=s["dark"])
    ih = i + s.get("i0", 0)
    rnd = random.Random(k * 1000 + i)
    for hd in sorted(HEADS, key=lambda h_: h_["w"]):
        j = ih - hd["t"]
        if j < 0:
            continue
        grow = 1 + .007 * j
        bw = int(W * hd["w"] * grow); bh = int(bw * 1.25)
        top = H * hd["top"]
        if PE.fmt(W, H) != "h":               # vertical: bustos 1.75x, apoyados abajo con la misma parte visible
            bw = int(W * hd["w"] * 1.75 * grow); bh = int(bw * 1.25)
            top = H - (1 - hd["top"]) * .45 / hd["w"] * (bh / grow)
        col, al = _bust(hd["seed"], bw, bh)
        # sube desde abajo: expo-out, ~1/3 H el primer cuadro
        rise = (1 - .62) ** j if j < 8 else 0
        y = top - (grow - 1) * bh * .3 + rise * H * .9
        x = W * hd["x"] - bw / 2
        if j < 5:
            vb = 15 * (1 - j / 5) + 1
            col = cv2.blur(col, (1, int(vb * 2) | 1)); al = cv2.blur(al, (1, int(vb * 2) | 1))
        if j == 0:                                       # barra de corte horizontal el primer cuadro
            col = col.copy(); al = al.copy()
            b0 = int(bh * rnd.uniform(.35, .6)); bhh = int(H * .025)
            col[b0:b0 + bhh] = np.roll(col[b0:b0 + bhh], int(W * .04), 1)
            al[b0:b0 + bhh] = np.roll(al[b0:b0 + bhh], int(W * .04), 1)
        _paste(f, col, x, y, al)
    for a, b in s.get("glitch", [[38, 42]]):
        if a <= i < b:
            # separación RGB local (bordes de las cabezas) + bloques desplazados, algunos teñidos de azul
            bb, gg, rr = cv2.split(f)
            f = cv2.merge([np.roll(bb, -4, 1), gg, np.roll(rr, 4, 1)])
            for _ in range(rnd.randint(3, 8)):
                bw_, bh_ = rnd.randint(10, 60), rnd.randint(10, 40)
                bx, by = rnd.randint(int(W * .1), int(W * .9)), rnd.randint(int(H * .4), int(H * .95))
                blk = f[by:by + bh_, bx:bx + bw_].copy()
                if rnd.random() < .4:
                    blk[..., 0] = np.clip(blk[..., 0].astype(int) + 70, 0, 255)
                _paste(f, blk, bx + rnd.randint(-30, 30), by + rnd.randint(-5, 5))
    return f


def neg_gris_negro(R, s, i, k):
    """Negativo -> gris -> negro (42.208–42.333 s, 3 f). f0 = negativo del plano saliente (el teal pasa a salmón y las
    cabezas a blanco), f1 = gris plano #CBC7C8, f2 = negro #03070B con viñeta elíptica tenue.
    Parámetros: prev = dict del plano saliente (escena muro_duotono) y prev_i (su último cuadro)."""
    W, H = R.W, R.H
    if i == 0:
        p = s["prev"]
        return cv2.bitwise_not(muro_duotono(R, p, s.get("prev_i", p["dur"] - 1), k - 1))
    if i == 1:
        return np.full((H, W, 3), _hex("#cbc7c8"), np.uint8)
    f = np.full((H, W, 3), _hex("#03070b"), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / (W * .55)) ** 2 + ((yy - H / 2) / (H * .55)) ** 2
    f *= (1 + .25 * np.clip(1 - v, 0, 1))[..., None]
    return f.astype(np.uint8)


# ----------------------------------------------------------------------------- 5. tríptico de marcas
TRIP_EDGE = [57, 420, 653, 843, 981, 1097, 1193, 1271, 1335, 1384, 1420, 1448, 1464, 1472, 1475]  # borde der. medido (px de 1916)


def _band_logo(W, bh):
    """Franja superior: logotipo retro cromado 'AI LAB' con órbita azul petróleo y estrella naranja de 4 puntas."""
    key = ("blogo", W, bh)
    if key not in _cache:
        bw = int(W * .94)
        im = Image.new("RGB", (bw, bh), (14, 18, 22))
        d = ImageDraw.Draw(im)
        cx = int(bw * .5)
        d.ellipse([cx - int(bw * .2), int(bh * .2), cx + int(bw * .2), int(bh * .9)], outline=(40, 140, 160), width=int(bh * .07))
        f = ImageFont.truetype(os.path.join(PE.FONTS, "Montserrat-Black.ttf") if os.path.exists(os.path.join(PE.FONTS, "Montserrat-Black.ttf"))
                               else os.path.join(PE.FONTS, "Montserrat-Bold.ttf"), int(bh * .42))
        tx = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(tx).text((cx, int(bh * .62)), "AI LAB", font=f, fill=255, anchor="mm")
        tx = tx.transform(tx.size, Image.AFFINE, (1, .28, -bh * .17, 0, 1, 0))       # itálica
        grad = np.linspace(235, 140, bh)[:, None].repeat(bw, 1).astype(np.uint8)
        chrome = Image.merge("RGB", [Image.fromarray(grad)] * 3)
        im.paste(chrome, (0, 0), tx)
        _pil_text(d, (cx - int(bw * .17), int(bh * .22)), "MODELO-5", int(bh * .1), (200, 205, 210),
                  os.path.join(PE.FONTS, "Montserrat-Bold.ttf"))
        st = [(cx + int(bw * .02), int(bh * .03)), (cx + int(bw * .028), int(bh * .27)), (cx + int(bw * .09), int(bh * .31)),
              (cx + int(bw * .028), int(bh * .35)), (cx + int(bw * .02), int(bh * .6)), (cx + int(bw * .012), int(bh * .35)),
              (cx - int(bw * .05), int(bh * .31)), (cx + int(bw * .012), int(bh * .27))]
        d.polygon(st, fill=(232, 140, 40))
        a = np.asarray(im)[..., ::-1].copy()
        _cache[key] = a
    return _cache[key]


def _band_led(W, bh, wide=False):
    """Franja inferior: letrero LED de matriz de puntos 'ai lab' sobre muro de piedra con postes claros.
    wide: el panel ocupa 0.12–0.88 W (vertical)."""
    key = ("bled", W, bh, wide)
    if key not in _cache:
        rng = np.random.default_rng(4)
        stone = rng.normal(70, 18, (bh // 6, W // 6)).astype(np.float32)
        stone = cv2.resize(cv2.GaussianBlur(stone, (0, 0), 1.5), (W, bh))
        f = cv2.merge([stone * .9, stone * .95, stone]).clip(0, 255).astype(np.uint8)
        x0, x1 = (int(W * .3), int(W * .7)) if not wide else (int(W * .12), int(W * .88))
        f[:, x0:x1] = (12, 12, 14)
        for xx in ((int(W * .045), x0 - 40, x1 + 20, int(W * .94)) if not wide else (x0 - 40, x1 + 12)):
            f[:, xx:xx + 28] = (205, 210, 215)
        tx = Image.new("L", (x1 - x0, bh), 0)
        ImageDraw.Draw(tx).text(((x1 - x0) // 2, bh // 2), "ai lab", font=ImageFont.truetype(os.path.join(PE.FONTS, "Montserrat-Bold.ttf"), int(bh * .55)), fill=255, anchor="mm")
        t = np.asarray(tx)
        led = np.zeros_like(t)
        step = 9
        for yy in range(step // 2, t.shape[0], step):
            for xx in range(step // 2, t.shape[1], step):
                if t[yy, xx] > 128:
                    cv2.circle(led, (xx, yy), 3, 255, -1)
        lc = cv2.merge([led * .85, led * .88, led * .9]).astype(np.uint8)
        f[:, x0:x1] = np.maximum(f[:, x0:x1], cv2.GaussianBlur(lc, (0, 0), 1) + (cv2.GaussianBlur(lc, (0, 0), 6) * .5).astype(np.uint8))
        _cache[key] = f
    return _cache[key]


def triptico(R, s, i, k):
    """Tríptico de 3 franjas de ~359 px (42.333–43.333 s, 24 f), fondo #03070B.
    Arriba: logotipo que entra deslizando: borde derecho medido 57 -> 1475 px en 14 f (razón 0.74–0.78/f), con
    desenfoque de movimiento horizontal mientras va a más de 100 px/f.
    Medio: nombre en serif crema #D5D0C5, mayúscula 72 px (6.7 % H), línea base y 574, centrado; aparece en el cuadro 11
    borroso y doble (~10 px) y queda nítido en el 13; detrás, renglón fantasma desenfocado al ~10 %.
    Abajo: letrero LED, entra de golpe en el cuadro 16. Salida: barrido horizontal de 2 f (~40 px, caída 25 px).
    Parámetros: name (texto del medio)."""
    W, H = R.W, R.H
    sx = W / 1916
    bh = int(H / 3)
    f = np.full((H, W, 3), _hex("#03070b"), np.uint8)
    edge = TRIP_EDGE[min(i, len(TRIP_EDGE) - 1)] * sx
    vert = PE.fmt(W, H) != "h"
    hb = bh - 6 if not vert else int(W * .36)         # vertical: franjas de 0.36 W de alto centradas en su tercio
    logo = _band_logo(W, hb)
    lx = edge - logo.shape[1] * .82
    if vert:
        lx = edge * 1.28 - logo.shape[1]              # termina centrado (0.03–0.97 W)
    band = logo
    if i < len(TRIP_EDGE):
        v = (TRIP_EDGE[i] - TRIP_EDGE[i - 1]) * sx if i > 0 else 57
        if v > 100:
            band = PE.dir_blur(logo, min(v * .35, 140), 0)
    _paste(f, band, lx, 0 if not vert else H * .2 - hb / 2)
    if i >= 11:
        name = s.get("name", "Modelo 5.5")
        im = Image.new("L", (W, bh), 0)
        d = ImageDraw.Draw(im)
        fnt = ImageFont.truetype(SERIF, int(72 / .68 * (sx if not vert else W / 1078 * 1.1)))       # cap 72 px
        d.text((W // 2, int(574 * H / 1078) - bh), name, font=fnt, fill=255, anchor="ms")
        ghost = Image.new("L", (W, bh), 0)
        ImageDraw.Draw(ghost).text((W // 2, int(574 * H / 1078) - bh), "modelo  ·  agente  ·  " + name + "  ·  nube", font=fnt, fill=255, anchor="ms")
        a = np.asarray(im, np.float32) / 255
        g = cv2.GaussianBlur(np.asarray(ghost, np.float32) / 255, (0, 0), 8) * .1
        if i <= 12:
            sh = 10 if i == 11 else 5
            a = cv2.GaussianBlur((np.roll(a, -sh, 1) + np.roll(a, sh, 1)) * .55, (0, 0), 5 if i == 11 else 2.5)
        a = np.clip(np.maximum(a, g), 0, 1)
        mid = f[bh:2 * bh].astype(np.float32)
        f[bh:2 * bh] = (mid * (1 - a[..., None]) + np.array(_hex("#d5d0c5"), np.float32) * a[..., None]).astype(np.uint8)
    if i >= 16:
        if vert:
            led = _band_led(W, hb, True)
            y_ = int(H * .82 - hb / 2) if H > W * 1.5 else H - hb
            f[y_:y_ + hb] = led
        else:
            led = _band_led(W, H - 2 * bh - 6)
            f[2 * bh + 6:] = led
    if i >= s["dur"] - 2:
        q = i - (s["dur"] - 3)
        f = PE.dir_blur(f, 40 * q, 0)
        f = np.roll(f, 25 * q // 2, 1)
    return f


# ----------------------------------------------------------------------------- 6. tarjeta con caballo y HUD
def _horse_src(t):
    return _clip_frame("clip_12_horses.mp4", t)


def caballo_hud(R, s, i, k):
    """Tarjeta insertada con caballo y HUD de rastreo (43.333–44.000 s, 16 f).
    Medido: tarjeta x 570–1705 (59 % W), y 0.17–1.0 H, fondo de la tarjeta negro, material claro #AFBEBE;
    alrededor, capa desenfocada de siluetas sobre #1D2731. Tiembla ±20–70 px por cuadro, escala total 1.14.
    Primeros 2 f: barrido de filas (columnas estiradas, desgarro de líneas). HUD: rectángulos carmesí 1–2 px
    (#4F0D28 realzado), arcos y círculos punteados blancos (8/8 px) con chevrones, etiquetas mono "x: N  y: N"
    (mayúscula ~22 px, #9CC4C6) que cambian cada cuadro, cuadritos huecos en articulaciones."""
    W, H = R.W, R.H
    t = s.get("in", 1.0) + i / 24
    src = _horse_src(t)
    vert = PE.fmt(W, H) != "h"
    bg = cv2.resize(src, (W, H)) if not vert else _cover(src, W, H)
    bg = _gmap(cv2.GaussianBlur(bg, (0, 0), 18), [(0, "#05080c"), (.6, "#1d2731"), (1, "#56616b")])
    rnd = random.Random(k * 100 + i)
    sc = 1 + .14 * i / max(s["dur"] - 1, 1)
    jx, jy = rnd.choice([-1, 1]) * rnd.uniform(20, 70) * .5, rnd.uniform(-20, 20) * .5
    cw, ch = int((1705 - 570) / 1916 * W * sc), int(H * .83 * sc)
    cx0 = int(570 / 1916 * W + jx - (cw - (1705 - 570) / 1916 * W) / 2)
    cy0 = int(H * .17 + jy)
    if vert:                                    # vertical: tarjeta de 0.84 W, casi cuadrada, bajo el centro
        cw = int(.84 * W * sc); ch = int(cw * 1.1)
        cx0 = int(W * .5 - cw / 2 + jx * .5); cy0 = int(H * .56 - ch / 2 + jy)
    card = cv2.resize(src, (cw, ch)) if not vert else _cover(src, cw, ch)
    card = _gmap(card, [(0, "#010005"), (.45, "#203a44"), (.8, "#afbebe"), (1, "#f2f8f8")])
    if i < 2:                                   # barrido de filas: columnas estiradas
        col = card[:, ::8]
        card = cv2.resize(col, (cw, ch), interpolation=cv2.INTER_NEAREST) if i == 0 else cv2.addWeighted(card, .5, cv2.resize(col, (cw, ch)), .5, 0)
        for _ in range(6):
            y = rnd.randint(0, ch - 20)
            card[y:y + 12] = np.roll(card[y:y + 12], rnd.randint(-80, 80), 1)
    f = bg
    _paste(f, card, cx0, cy0)
    # HUD
    im = Image.fromarray(f[..., ::-1].copy())
    d = ImageDraw.Draw(im, "RGBA")
    mono = PE.mono_font(int(22 / .73 * (W / 1916 if not vert else W / 1078 * .85) * .55))
    bx0, by0 = cx0 + int(cw * rnd.uniform(.12, .2)), cy0 + int(ch * rnd.uniform(.1, .18))
    bx1, by1 = cx0 + int(cw * rnd.uniform(.72, .8)), cy0 + int(ch * rnd.uniform(.42, .5))
    crim = (168, 30, 70, 230)
    d.rectangle([bx0, by0, bx1, by1], outline=crim, width=2)
    for _ in range(3):
        x, y = rnd.randint(bx0, bx1), rnd.randint(by1, cy0 + ch - 60)
        d.rectangle([x, y, x + rnd.randint(50, 140), y + rnd.randint(40, 110)], outline=crim, width=1)
    for _ in range(rnd.randint(5, 8)):
        x, y = rnd.randint(bx0, bx1 + 60), rnd.randint(by0, cy0 + ch - 30)
        d.rectangle([x, y, x + 10, y + 10], outline=(230, 235, 235, 220), width=1)
        d.text((x + 16, y - 4), f"x: {rnd.randint(0, 900)}  y: {rnd.randint(0, 700)}", font=mono, fill=(156, 196, 198, 235))
    # arcos punteados blancos 8/8 px con chevrones
    for r_, a0, a1 in ((int(ch * .42), 200, 330), (int(ch * .3), 20, 150)):
        ccx, ccy = cx0 + int(cw * .55), cy0 + int(ch * .55)
        circ = 2 * math.pi * r_
        nseg = int(circ / 16)
        for sgm in range(nseg):
            ang = sgm * 360 / nseg
            if a0 <= ang <= a1:
                d.arc([ccx - r_, ccy - r_, ccx + r_, ccy + r_], ang, ang + 8 * 360 / circ, fill=(235, 240, 240, 170), width=2)
        ae = math.radians(a1)
        ex, ey = ccx + r_ * math.cos(ae), ccy + r_ * math.sin(ae)
        d.line([(ex - 9, ey - 9), (ex, ey), (ex - 9, ey + 9)], fill=(235, 240, 240, 200), width=2)
    return np.asarray(im)[..., ::-1].copy()


# ----------------------------------------------------------------------------- 7. siluetas de caballos
SIL = [(0, "#550c27"), (.5, "#935428"), (.8, "#d8c49a"), (1, "#efe2c0")]


def siluetas(R, s, i, k):
    """Manada en silueta posterizada con mapa de degradado (44.000–44.792 s, 19 f), fija.
    Medido: granate #550C27 (cielo) -> naranja #935428 -> crema #D8C49A (caballos), siluetas blandas con brillo,
    polvo naranja abajo. El tartamudeo pixelado (mosaico 128 -> negativo con desenfoque -> 50 % -> mosaico 16 ->
    limpio, 44.583–44.708 s) lo hace el núcleo con tout {"type": "pixel"} en los últimos 5 cuadros.
    Las siluetas salen del material invirtiendo y umbralizando suave la luma del clip de caballos."""
    W, H = R.W, R.H
    src = _horse_src(s.get("in", 3.0) + i / 24)
    g = cv2.cvtColor(cv2.resize(src, (W, H)) if PE.fmt(W, H) == "h" else _cover(src, W, H), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = cv2.GaussianBlur(g, (0, 0), 3)
    m = np.clip((g - g.mean()) * 3.2 + .5, 0, 1)
    if s.get("flip_luma", True):
        m = 1 - m
    yy = np.linspace(0, 1, H)[:, None]
    sky = .12 + .08 * yy
    dust = np.clip((yy - .72) * 2.2, 0, 1) * .55
    v = np.clip(sky * (1 - m) + m * (.78 + .15 * (1 - yy)) + dust, 0, 1)
    v = cv2.GaussianBlur(v, (0, 0), 6) * .35 + v * .65
    img = (v * 255).astype(np.uint8)
    return cv2.LUT(cv2.merge([img, img, img]), _lut(SIL))


SHOTS = {"muro_tarjetas": muro_tarjetas, "telefono_mano": telefono_mano, "telefono_macro": telefono_macro,
         "muro_duotono": muro_duotono, "neg_gris_negro": neg_gris_negro, "triptico": triptico,
         "caballo_hud": caballo_hud, "siluetas": siluetas}
GFX = {}
TRANS = {}
POST = {}
