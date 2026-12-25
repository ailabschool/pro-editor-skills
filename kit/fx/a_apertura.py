"""Plugin a_apertura — apertura de la referencia DgseSddIpQy (0.000–4.167 s, cuadros 0–99).

Escenas (SHOTS, todas generadas por código, sin material de personas reales):
  ap_tarjeta  (48 f, 0.000 s)  tarjeta CRT luminosa con retrato grabado anónimo que crece 2.3x en 1 s sobre un
                               CAMPO 3D de fórmulas y números que vienen hacia cámara (proyección en perspectiva real,
                               desenfoque por profundidad), título de 3 piezas, subtítulo apilado y glitch de parche de cara.
  ap_zambullida (24 f, 2.000 s) punch-in 1.14 + empuje exponencial al ojo con giro acelerado (+1°/f hasta 8°/f),
                               desenfoque radial y rotacional, zoom infinito en bucle, partículas y contador gigante en relieve
                               dibujado en perspectiva (sigue contando a través del corte).
  ap_reticula (27 f, 3.000 s)  retícula conformal (imagen de la rejilla cartesiana bajo w = 1/z) + círculos polares,
                               números serif en los ejes, nebulosa azul con acentos naranjas, vetas de partículas que salen
                               hacia afuera, empuje 1.005/f y contador plano 93→167 + "años".
El cuadro 99 (blanco puro) va en el EDL como plano de 1 f.

Todas las medidas vienen de references/DgseSddIpQy/segmentos/seg1.md y de cuadros del original medidos a mano
(tamaños en px sobre 1916x1078, aquí escalados a 1920x1080).
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# PE (módulo proedit) lo inyecta el cargador de plugins antes de ejecutar este archivo

# ----------------------------------------------------------------------------- fuentes
_INTER = PE.FONTS_SIS + os.sep
_SERIF_IT = PE.fsis("DejaVuSerifCondensed-Italic.ttf")
_SERIF = PE.fsis("DejaVuSerif.ttf")
_fc = {}


def _font(name, px):
    k = (name, px)
    if k not in _fc:
        cands = {"title": [_INTER + "InterDisplay-SemiBold.otf", _INTER + "Inter-SemiBold.otf"],
                 "small": [_INTER + "InterDisplay-Medium.otf", _INTER + "Inter-Medium.otf"],
                 "num": [_INTER + "InterDisplay-SemiBold.otf", _INTER + "Inter-SemiBold.otf"],
                 "math": [_SERIF_IT], "serif": [_SERIF]}[name]
        for c in cands:
            if os.path.exists(c):
                _fc[k] = ImageFont.truetype(c, px)
                break
        else:
            _fc[k] = PE.font("SemiBold", px)
    return _fc[k]


def _text_mask(text, fnt, tracking=0.0, pad=8):
    """Máscara L (np.float32 0..1) del texto con interletrado en em. Devuelve (mask, ascent_px)."""
    px = fnt.size
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += fnt.getlength(ch) + tracking * px
    asc, desc = fnt.getmetrics()
    im = Image.new("L", (int(x) + 2 * pad + 4, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((pad + cx, pad), ch, font=fnt, fill=255)
    return np.asarray(im, np.float32) / 255, asc


def _rgba(mask, color_bgr, glow=0, glow_a=0.0):
    out = np.zeros(mask.shape + (4,), np.float32)
    out[..., :3] = color_bgr
    a = mask.copy()
    if glow:
        g = cv2.GaussianBlur(mask, (0, 0), glow) * glow_a
        a = np.maximum(a, g)
    out[..., 3] = a * 255
    return out.clip(0, 255).astype(np.uint8)


def _over(dst, rgba, x0, y0, alpha=1.0, add=False):
    """Pega BGRA con esquina superior izquierda en (x0, y0)."""
    H, W = dst.shape[:2]
    h, w = rgba.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya or alpha <= 0:
        return
    s = rgba[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    a = s[..., 3:4] / 255 * alpha
    roi = dst[ya:yb, xa:xb].astype(np.float32)
    roi = roi + s[..., :3] * a if add else roi * (1 - a) + s[..., :3] * a
    dst[ya:yb, xa:xb] = roi.clip(0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- retrato grabado anónimo (generado)
CW, CH = 2400, 1600            # resolución de la tarjeta (3:2, como la del original: 1264x844 en f47)
EYE0 = (1000.0, 600.0)         # ojo de destino en el lienzo de dibujo
# encuadre: el lienzo se recorta 1412x941 desde (374, 270) y se amplía 1.7x para que la cabeza ocupe lo mismo que
# en el original (separación de ojos = 0.14 del ancho de la tarjeta)
CROP = (374, 270, 1.7)
EYE = ((EYE0[0] - CROP[0]) * CROP[2], (EYE0[1] - CROP[1]) * CROP[2])
_cache = {}


def _noise(h, w, scale, seed):
    r = np.random.default_rng(seed)
    n = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def _fbm(h, w, seed, octaves=(256, 96, 32, 10)):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for j, sc in enumerate(octaves):
        acc += _noise(h, w, sc, seed + j) * amp
        tot += amp
        amp *= .55
    return acc / tot


def portrait_dibujado():
    """Retrato tipo daguerrotipo coloreado s. XIX, persona inventada (no existe): calva alta, patillas y barba
    tupida, lentes redondos, levita oscura y moño. Fondo rosa-durazno/lavanda con apuntes matemáticos a mano
    (como la tarjeta del original: #C9A8A0 con rayas azul frío). Sale en BGR uint8 CW x CH."""
    if "dib" in _cache:
        return _cache["dib"]
    h, w = CH, CW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # fondo: degradado durazno -> lavanda + manchas
    t = (xx / w)[..., None]
    peach, lav = np.array([158, 160, 184], np.float32), np.array([196, 166, 166], np.float32)
    img = peach * (1 - t) + lav * t
    img *= (0.8 + 0.3 * _fbm(h, w, 5))[..., None]
    # apuntes matemáticos a mano (blanco translúcido, finos)
    pil = Image.fromarray(np.zeros((h, w), np.uint8))
    d = ImageDraw.Draw(pil)
    rng = np.random.default_rng(11)
    bits = ["ζ(s)=Σ n⁻ˢ", "∫₀^∞ x^(s-1)/(eˣ-1) dx", "π(x)≈Li(x)", "∏(1-p⁻ˢ)⁻¹", "s=½+it", "Γ(s/2)",
            "ξ(s)=ξ(1-s)", "lim x→∞", "Σ μ(n)/n", "θ(x)", "log x", "dx/ln x", "2,3,5,7,11,13", "a²+b²", "∂/∂s"]
    for _ in range(420):
        f = _font("math", int(rng.uniform(16, 32)))
        d.text((rng.uniform(-100, w), rng.uniform(-30, h)), bits[rng.integers(len(bits))], font=f,
               fill=int(rng.uniform(120, 235)))
    for _ in range(26):  # ejes y curvas dibujadas
        x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
        L = rng.uniform(120, 380)
        d.line([(x0, y0), (x0 + L, y0)], fill=120, width=2)
        d.line([(x0, y0), (x0, y0 - L * .7)], fill=120, width=2)
        pts = [(x0 + u, y0 - L * .6 * math.sin(u / L * rng.uniform(3, 9)) * math.exp(-u / L)) for u in np.linspace(0, L, 40)]
        d.line(pts, fill=150, width=2)
    notes = np.asarray(pil.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255
    img = img * (1 - .8 * notes[..., None]) + 235 * .8 * notes[..., None]
    # rayas azul frío
    for _ in range(60):
        x0 = rng.uniform(0, w); y0 = rng.uniform(0, h); ang = rng.uniform(-.3, .3); L = rng.uniform(80, 400)
        cv2.line(img, (int(x0), int(y0)), (int(x0 + L * math.cos(ang)), int(y0 + L * math.sin(ang))),
                 (235, 205, 185), 1, cv2.LINE_AA)

    def ell(cx, cy, ax, ay, ang=0.0):
        c, s = math.cos(ang), math.sin(ang)
        u = ((xx - cx) * c + (yy - cy) * s) / ax
        v = (-(xx - cx) * s + (yy - cy) * c) / ay
        return np.sqrt(u * u + v * v)

    def soft(dist, edge=.04):
        return np.clip((1 - dist) / edge, 0, 1)

    hx, hy = 1080.0, 640.0                  # centro de la cabeza
    # levita (hombros) y camisa
    coat = soft(ell(1100, 1600, 860, 560), .03)
    shirt = soft(ell(1100, 1450, 170, 430), .05) * (yy > 1050)
    head = soft(ell(hx, hy, 255, 330), .03)
    fur = 0.6 + 0.4 * _fbm(h, w, 13, (40, 12, 3))
    beard = np.maximum(soft(ell(hx + 10, hy + 360, 250, 300), .12), soft(ell(hx, hy + 170, 240, 150), .25)) * np.clip((yy - hy - 70) / 60, 0, 1)
    beard = np.maximum(beard, soft(ell(hx, hy + 125, 105, 30), .3)) * (fur > .45)
    hair_l = soft(ell(hx - 240, hy + 10, 55, 120, .15), .3) * (fur > .4)
    hair_r = soft(ell(hx + 240, hy + 10, 55, 120, -.15), .3) * (fur > .4)
    shade = np.clip(0.55 + 0.45 * (-(xx - hx) / 300 - (yy - hy) / 600), 0.25, 1.15)   # luz de arriba a la izquierda
    hatch = 0.5 + 0.5 * np.sin((xx * .7 + yy * .7) / 2.6)
    hatch2 = 0.5 + 0.5 * np.sin((xx * .7 - yy * .7) / 2.9)
    grain = _fbm(h, w, 7, (64, 16, 4))

    def paint(base, mask, dark):
        nonlocal img
        col = np.array(base, np.float32) * (shade * (1 - dark * (1 - hatch)) * (1 - dark * .6 * (1 - hatch2) * (shade < .8)))[..., None]
        col *= (0.85 + 0.3 * grain)[..., None]
        img = img * (1 - mask[..., None]) + col * mask[..., None]

    paint((40, 34, 32), coat, .5)
    paint((215, 222, 228), shirt, .15)
    paint((125, 150, 200), head, .15)                        # piel cálida
    # sombras de cara
    img *= (1 - .25 * soft(ell(hx + 160, hy + 60, 120, 260), .6) * head)[..., None]
    paint((35, 45, 70), np.maximum(hair_l, hair_r), .7)
    paint((40, 55, 85), beard, .65)                        # barba con naranja tostado (#C88A50 en altas)
    img += (np.array([40, 90, 150], np.float32) * (beard * np.clip(shade - .75, 0, 1))[..., None])
    # moño
    bow = soft(ell(1100, 1170, 95, 38), .1) * (1 - beard)
    paint((25, 25, 28), bow, .3)
    # ojos, cejas, lentes
    for ex in (EYE0[0], 2 * hx - EYE0[0]):
        ey = EYE0[1]
        white = soft(ell(ex, ey, 46, 20), .25)
        img = img * (1 - white[..., None]) + np.array([200, 210, 220], np.float32) * white[..., None]
        iris = soft(ell(ex + 3, ey + 1, 17, 17), .2)
        img = img * (1 - iris[..., None]) + np.array([40, 75, 110], np.float32) * iris[..., None]
        pup = soft(ell(ex + 3, ey + 1, 7, 7), .3)
        img *= (1 - .9 * pup)[..., None]
        cv2.ellipse(img, (int(ex), int(ey - 2)), (50, 22), 0, 190, 350, (30, 40, 60), 4, cv2.LINE_AA)    # párpado
        cv2.ellipse(img, (int(ex), int(ey - 48)), (62, 16), 0, 190, 350, (35, 45, 70), 9, cv2.LINE_AA)   # ceja
        cv2.ellipse(img, (int(ex), int(ey + 4)), (66, 52), 0, 0, 360, (150, 160, 170), 3, cv2.LINE_AA)   # lente
        img[int(ey - 10):int(ey - 6), int(ex + 18):int(ex + 24)] = 245                                    # brillo
    cv2.line(img, (int(EYE0[0] + 66), int(EYE0[1])), (int(2 * hx - EYE0[0] - 66), int(EYE0[1])), (150, 160, 170), 3, cv2.LINE_AA)
    # nariz y boca
    cv2.ellipse(img, (int(hx + 6), int(hy + 75)), (30, 14), 0, 0, 180, (60, 85, 130), 4, cv2.LINE_AA)
    cv2.line(img, (int(hx - 40), int(hy + 160)), (int(hx + 45), int(hy + 158)), (30, 35, 55), 5, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 1.3)
    # look de foto vieja: altas lavadas, contraste bajo en sombras
    img = np.clip(img * 0.98 + 4, 0, 255).astype(np.uint8)
    x0c, y0c, z = CROP
    img = cv2.resize(img[y0c:y0c + int(CH / z), x0c:x0c + int(CW / z)], (CW, CH), interpolation=cv2.INTER_CUBIC)
    _cache["dib"] = img
    return img


# Retrato real de dominio público (Met Open Access vía archive.org, persona anónima ~1800):
FOTO = "/home/claude/demo/src/extra/mma_437664_portrait_of_a_man.jpg"
FOTO_Z, FOTO_X0, FOTO_Y0 = 6.2, 51, 200      # ampliación y origen del recorte en la foto (separación de ojos 0.14 W tarjeta)
EYE = ((218 - FOTO_X0) * FOTO_Z, (310 - FOTO_Y0) * FOTO_Z)


def portrait():
    """Tarjeta del original: retrato s. XIX coloreado a mano sobre apuntes matemáticos. Usa la miniatura anónima
    (FOTO) ampliada 6.2x, coloreada con mapa de degradado (sombras azul-negro, medios #AA9D88, piel cálida,
    altas crema) y fundida con óvalo suave sobre el fondo de apuntes (rosa-durazno/lavanda con escritura blanca).
    Si falta la foto, cae al retrato dibujado por código."""
    if "portrait" in _cache:
        return _cache["portrait"]
    if not os.path.exists(FOTO):
        _cache["portrait"] = portrait_dibujado()
        return _cache["portrait"]
    bg = portrait_dibujado()                      # se usa solo su fondo de apuntes (la figura queda tapada)
    src = cv2.imread(FOTO)
    M = np.float32([[FOTO_Z, 0, -FOTO_X0 * FOTO_Z], [0, FOTO_Z, -FOTO_Y0 * FOTO_Z]])
    fig = cv2.warpAffine(src, M, (CW, CH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    gray = cv2.cvtColor(fig, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    gray = np.clip((gray - .08) / .85, 0, 1)
    stops = [(0, (14, 10, 10)), (.35, (60, 70, 95)), (.6, (120, 150, 195)), (.8, (170, 190, 220)), (1, (225, 232, 240))]
    xs = [a for a, _ in stops]
    col = np.stack([np.interp(gray, xs, [c[i] for _, c in stops]) for i in range(3)], -1).astype(np.float32)
    # textura de foto vieja + nitidez (la miniatura es chica)
    blur = cv2.GaussianBlur(col, (0, 0), 3)
    col = np.clip(col * 1.6 - blur * .6, 0, 255)
    col *= (0.9 + 0.2 * _fbm(CH, CW, 17, (64, 16, 4)))[..., None]
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    d = np.sqrt(((xx - 1250) / 1000) ** 2 + ((yy - 900) / 1150) ** 2)
    m = np.clip((1 - d) / .35, 0, 1)[..., None]
    # el fondo oscuro de la miniatura se aclara hacia los apuntes (lighten suave)
    lum = gray[..., None]
    keep = np.clip(m * (0.55 + 0.9 * np.clip(lum - .12, 0, 1)) + m * (d < .62)[..., None] * .6, 0, 1)
    img = bg.astype(np.float32) * (1 - keep) + col * keep
    _cache["portrait"] = np.clip(img, 0, 255).astype(np.uint8)
    return _cache["portrait"]


def eye_macro():
    """Macro del ojo (1200x1200) que representa 220x220 px de tarjeta centrados en EYE: iris con fibras radiales,
    pupila, párpado, piel, pestañas. Sirve para que la zambullida no se pixele y para el zoom infinito en bucle."""
    if "eye" in _cache:
        return _cache["eye"]
    n = 1200
    p = portrait()
    half = 187
    crop = p[int(EYE[1] - half):int(EYE[1] + half), int(EYE[0] - half):int(EYE[0] + half)]
    img = cv2.resize(crop, (n, n), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    c = n / 2 + 5 * n / (2 * half)
    r = np.sqrt((xx - c) ** 2 + (yy - n / 2 - n / (2 * half)) ** 2)
    a = np.arctan2(yy - n / 2, xx - c)
    k = n / (2 * half)
    fib = 0.6 + 0.4 * np.sin(a * 90 + 6 * _fbm(n, n, 3, (60, 20))) * (0.7 + 0.3 * np.sin(r / 9))
    iris = np.clip((29 * k - r) / 6, 0, 1) * np.clip((r - 12 * k) / 4, 0, 1)
    col = np.stack([60 * fib, 110 * fib, 150 * fib], -1)
    img = img * (1 - iris[..., None]) + col * iris[..., None]
    ring = np.exp(-((r - 29 * k) / 10) ** 2)
    img *= (1 - .5 * ring)[..., None]
    skin_tex = _fbm(n, n, 9, (40, 12, 4))
    img *= (0.88 + 0.24 * skin_tex)[..., None]
    out = np.clip(img, 0, 255).astype(np.uint8)
    _cache["eye"] = out
    return out


# ----------------------------------------------------------------------------- campo 3D de fórmulas y números
FORMULAS = ["ζ(s) = 0", "s = σ + it", "Re(s) = ½", "2, 3, 5, 7, 11, 13, 17, 19…", "f(x) =", "= 6a²", "∫ sen x dx",
            "Σ 1/nˢ", "π(x) ~ x / ln x", "ζ(s) = 1 + 1/2ˢ + 1/3ˢ + …", "Γ(s)", "∏ (1 − p⁻ˢ)⁻¹", "14.134725", "21.022039",
            "e^(iπ) + 1 = 0", "lím n→∞", "√2", "dx", "x² − 1", "0.5", "1729", "3.14159", "tg θ", "ξ(s) = ξ(1 − s)",
            "25.010857", "ln x", "Σ μ(n)", "∂ζ/∂s"]
_FIELD = None


def _sprite(text, seed):
    k = ("spr", text)
    if k not in _cache:
        m, _ = _text_mask(text, _font("math", 96), 0.0, pad=24)
        _cache[k] = m
    return _cache[k]


def field_items(textos=None):
    """Ítems del campo en coordenadas de mundo (X, Y, Z0). Z en unidades de distancia focal; la cámara avanza.
    textos: lista propia de fórmulas, cifras o palabras (sin ella, las del ejemplo medido)."""
    global _FIELD
    if textos:
        kc = ("campo", tuple(textos))
        if kc not in _cache:
            guardado, _FIELD = _FIELD, None
            items, dust = field_items()
            _cache[kc] = ([dict(it, t=textos[j % len(textos)]) for j, it in enumerate(items)], dust)
            _FIELD = guardado
        return _cache[kc]
    if _FIELD is None:
        rng = np.random.default_rng(7)
        items = []
        for j in range(64):
            z = rng.uniform(1.2, 10.0)
            # dejar libre el centro (ahí está la tarjeta): empuja X/Y fuera de una elipse central
            while True:
                X, Y = rng.uniform(-1.9, 1.9), rng.uniform(-1.1, 1.1)
                if (X / 0.75) ** 2 + (Y / 0.55) ** 2 > 1 or z > 6:
                    break
            items.append(dict(t=FORMULAS[j % len(FORMULAS)], X=X, Y=Y, Z=z, s=rng.uniform(.7, 1.3),
                              b=rng.uniform(.55, 1.0)))
        dust = np.column_stack([rng.uniform(-2.2, 2.2, 260), rng.uniform(-1.3, 1.3, 260), rng.uniform(.6, 11, 260)])
        _FIELD = (items, dust)
    return _FIELD


ZF, VZ, ZMAX, ZNEAR = 2.6, 0.055, 10.0, 0.42   # foco, avance por cuadro, lejanía, plano cercano
FOC = 980.0                                     # distancia focal en px


def draw_field(f, g, W, H, textos=None, brillo=1.0):
    """Fórmulas y polvo en 3D que vienen hacia la cámara (avance VZ por cuadro, reaparecen al fondo).
    Escala = FOC/Z; desenfoque gaussiano ∝ |1/Z − 1/ZF| (profundidad de campo); brillo y opacidad por distancia:
    lejos #3A5A6A al 30 %, cerca cian #9CCFE0 con halo. Así se ven 2–3 capas con paralaje como en el original."""
    items, dust = field_items(textos)
    cx, cy = W / 2, H / 2
    # polvo / bokeh
    zd = (dust[:, 2] - VZ * g - ZNEAR) % (ZMAX - ZNEAR) + ZNEAR
    vert = PE.fmt(W, H) != "h"                  # vertical: el campo se reparte a lo alto (X e Y intercambiadas)
    sx = cx + dust[:, 1 if vert else 0] * FOC / zd
    sy = cy + dust[:, 0 if vert else 1] * FOC / zd
    lay = np.zeros_like(f, np.float32)
    for x, y, z in zip(sx, sy, zd):
        if -40 < x < W + 40 and -40 < y < H + 40:
            r = max(1, int(5 / z))
            a = min(1, 2.2 / z) * np.clip((ZMAX - z) / 3, 0, 1)
            cv2.circle(lay, (int(x), int(y)), r, (150 * a, 140 * a, 90 * a), -1, cv2.LINE_AA)
    order = []
    for it in items:
        z = (it["Z"] - VZ * g - ZNEAR) % (ZMAX - ZNEAR) + ZNEAR
        order.append((z, it))
    order.sort(key=lambda o: -o[0])
    for z, it in order:
        sc = it["s"] * 1.15 / z
        spr = _sprite(it["t"], 0)
        hh, ww = spr.shape
        tw, th = int(ww * sc), int(hh * sc)
        if tw < 6 or th < 4 or tw > 5000:
            continue
        x = cx + it["Y" if vert else "X"] * FOC / z - tw / 2
        y = cy + it["X" if vert else "Y"] * FOC / z - th / 2
        if x > W or y > H or x + tw < 0 or y + th < 0:
            continue
        # recortar sprites gigantes al área visible antes de escalar (barato)
        m = cv2.resize(spr, (tw, th), interpolation=cv2.INTER_LINEAR if sc > 1 else cv2.INTER_AREA)
        blur = (abs(1 / z - 1 / ZF) * 7.0 + 0.6) * max(1, sc ** .8)
        if blur > .6:
            m = cv2.GaussianBlur(m, (0, 0), blur)
        near = np.clip((ZF * 1.6 - z) / (ZF * 1.2), 0, 1)
        fade = np.clip((ZMAX - z) / 2.5, 0, 1) * np.clip((z - ZNEAR) / .25, 0, 1)
        a = (0.3 + 0.7 * near) * it["b"] * fade
        col = np.array([150, 125, 80], np.float32) * (1 - near) + np.array([235, 215, 160], np.float32) * near
        x0, y0 = int(x), int(y)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + tw), min(H, y0 + th)
        if xb <= xa or yb <= ya:
            continue
        mm = m[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * a
        lay[ya:yb, xa:xb] += col * mm
    glow = cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4)), (0, 0), 4)
    lay += cv2.resize(glow, (W, H)) * .8
    if brillo != 1.0:
        lay *= brillo
    np.add(f, lay, out=lay)
    f[:] = lay.clip(0, 255).astype(np.uint8)


def dark_bg(W, H, g):
    """Fondo #000002 → #11171B (medios azul petróleo muy oscuros) con brillo suave al centro y un destello naranja
    arriba a la derecha (en el original, punto cálido en x≈0.75 W, y≈0.04 H)."""
    k = ("bg", W, H)
    if k not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
        b = np.clip(1 - d * 1.6, 0, 1)
        bg = np.stack([2 + 25 * b, 1 + 21 * b, 0 + 15 * b], -1)
        _cache[k] = bg.astype(np.float32)
    bg = _cache[k].copy()
    fx, fy = W * (.72 + .0015 * g), H * (.05 + .002 * g)
    cv2.circle(bg, (int(fx), int(fy)), 10, (120, 170, 250), -1, cv2.LINE_AA)
    return bg


# ----------------------------------------------------------------------------- tarjeta CRT
# Ancho medido de la tarjeta (px sobre 1916) por cuadro: crece 2.3x entre f0 y f24 (ease-in-out), se frena y
# acelera al final hacia el punch-in de f48.
_CARD_W = [(0, 383), (4, 407), (8, 527), (12, 663), (16, 774), (20, 866), (24, 958), (28, 1010), (32, 1046),
           (36, 1062), (40, 1070), (44, 1141), (47, 1264)]
_CARD_CX = [(0, 963), (20, 953), (40, 920), (47, 884)]
_CARD_CY = [(0, 543), (47, 604)]


def _interp(tab, f):
    xs = [a for a, _ in tab]
    ys = [b for _, b in tab]
    return float(np.interp(f, xs, ys))


def card_M(g, W, H=None):
    """Matriz afín tarjeta(px) → pantalla para el cuadro g de la escena 1 (0..47).
    En vertical/cuadrado la tarjeta va arriba, centrada y 1.4x más ancha (termina en 0.92 W); el título queda debajo."""
    if H and PE.fmt(W, H) != "h":
        s = _interp(_CARD_W, g) / 1916 * W / CW * 1.4
        return np.float32([[s, 0, W / 2 - s * CW / 2], [0, s, H * .36 - s * CH / 2]]), s
    s = _interp(_CARD_W, g) / 1916 * W / CW
    cx = _interp(_CARD_CX, g) / 1916 * W
    cy = _interp(_CARD_CY, g) / 1078 * (W * 9 / 16)
    return np.float32([[s, 0, cx - s * CW / 2], [0, s, cy - s * CH / 2]]), s


def crt_content(g):
    """Contenido de la tarjeta: retrato + líneas de barrido suaves + glitch de parche de cara en los cuadros medidos
    (0.333, 0.75, 1.083, 1.25–1.333 s = f8, f18, f26, f30–32): una franja de ojos/frente se levanta, se desplaza
    10–30 px y se quema a blanco 1–2 cuadros."""
    img = portrait()
    glitch = {8: ("frente", 22), 9: ("frente", 14), 18: ("ojos", -26), 26: ("ojos", 18), 30: ("frente", -12),
              31: ("ojos", 24), 32: ("ojos", 30)}
    if g in glitch:
        img = img.copy()
        kind, dx = glitch[g]
        y0, y1 = (int(EYE[1] - 110), int(EYE[1] + 110)) if kind == "ojos" else (180, 420)
        x0, x1 = 700, 1700
        band = img[y0:y1, x0:x1].astype(np.float32)
        band = np.clip((band - 60) * 1.9 + 60, 0, 255)          # quemado a blanco
        yy, xx = np.mgrid[y0:y1, x0:x1]
        m = (((xx - 1200) / 480.0) ** 2 + ((yy - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2 < 1)[..., None]
        dst = img[y0 + dx // 3:y1 + dx // 3, x0 + dx:x1 + dx]
        dst[:] = np.where(m, band, dst).astype(np.uint8)
    return img


def draw_card(f, M, s, g, rot_extra=None, content=None):
    """Compone la tarjeta (esquinas redondeadas ~6 px, sin borde) con halo blanco suave de 30–50 px alrededor,
    altas casi blancas (#F6F6F5) y separación R/B de 2–3 px."""
    H, W = f.shape[:2]
    content = crt_content(g) if content is None else content
    card = cv2.warpAffine(content, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpAffine(np.full((CH, CW), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    m = mask.astype(np.float32)[..., None] / 255
    # brillo de pantalla: lavar altas, levantar
    cf = card.astype(np.float32) * 1.05 + 6
    # halo
    small = cv2.resize(mask, (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32)
    halo = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.2), (W, H))[..., None] / 255
    out = f.astype(np.float32) + np.array([235, 232, 225], np.float32) * halo * .55 * (1 - m)
    out = out * (1 - m) + cf * m
    # separación R/B
    b, gch, r = cv2.split(out)
    r = np.roll(r, 2, 1); b = np.roll(b, -2, 1)
    f[:] = cv2.merge([b, gch, r]).clip(0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- tipografía
def title_layers(W, H, titulo=("El", "Teorema", "Imposible"), escala=1.0):
    """Título de 3 piezas alineado a la izquierda (borde x≈100/1916): pieza chica arriba ("El", altura de mayúscula
    ~45 px), palabra grande (altura de mayúscula ~104–110 px = 9.6 % H, línea base y≈662–684, interletrado −3 %),
    pieza chica abajo alineada al borde derecho de la grande y montada sobre ella. Blanco puro."""
    k = ("title", W, H, tuple(titulo), escala)
    if k in _cache:
        return _cache[k]
    sc = H / 1078
    vert = PE.fmt(W, H) != "h"
    if vert:                                    # vertical: mismo bloque 1.25x, bajo la tarjeta y dentro del área segura
        sc = W / 1078 * 1.25
    big_f = _font("title", int(152 * sc * escala))
    sm_f = _font("small", int(62 * sc * (1 + (escala - 1) * .6)))
    big, basc = _text_mask(titulo[1], big_f, -0.035, pad=12)
    t1, a1 = _text_mask(titulo[0], sm_f, -0.02, pad=8)
    t3, a3 = _text_mask(titulo[2], sm_f, -0.02, pad=8)
    x_big = 92 * sc
    base_big = 680 * sc
    if vert:
        x_big = (W - big.shape[1]) / 2
        base_big = min(H * .36 + W * .307 + 215 * sc, PE.area_segura(W, H)[3] * H - 70 * sc)
    lay = []
    y_big = base_big - basc - 12
    lay.append((_rgba(big, (255, 255, 255)), x_big, y_big, 4))
    # "El": arriba, a ~1/3 del ancho de la grande (como "The" sobre la palabra grande del original)
    lay.append((_rgba(t1, (255, 255, 255)), x_big + 140 * sc, y_big - a1 * .78 + 14 * sc, 2))
    # "Imposible": bajo el extremo derecho de la grande, montada ~8 px
    right = x_big + big.shape[1] - 24 * sc
    lay.append((_rgba(t3, (255, 255, 255)), right - t3.shape[1] + 16, base_big - 2 * sc - 8, 14))
    _cache[k] = lay
    return lay


def draw_title(f, g):
    """Aparición seca: pieza chica f2, grande f4, chica de abajo f14; se quita en un cuadro en f36 (1.5 s)."""
    if g >= 36:
        return
    H, W = f.shape[:2]
    for rgba, x, y, on in title_layers(W, H):
        if g >= on:
            _over(f, rgba, x, y)


STACK = [("resistió", 36), ("por", 44), ("casi", 48)]


def draw_stack(f, g):
    """Subtítulo apilado vertical junto a la cara: x=1297/1916, primera línea con tope y≈430, interlineado 60 px,
    ascendente ~42 px (0.85x el subtítulo normal). Fijo a pantalla (no sigue el empuje). Se va en f52 (2.167 s)."""
    if g < 36 or g >= 52:
        return
    H, W = f.shape[:2]
    sc = H / 1078
    if PE.fmt(W, H) != "h":                     # vertical: la pila va bajo la tarjeta, donde estuvo el título
        sc = W / 1078 * 1.25
        fnt = _font("small", int(58 * sc))
        y0 = min(H * .36 + W * .307 + 60 * sc, PE.area_segura(W, H)[3] * H - 200 * sc)
        for n, (w, on) in enumerate(STACK):
            if g >= on:
                m, asc = _text_mask(w, fnt, -0.02, pad=6)
                _over(f, _rgba(m, (250, 245, 236)), W * .12, y0 + 60 * n * sc)
        return
    fnt = _font("small", int(58 * sc))
    for n, (w, on) in enumerate(STACK):
        if g >= on:
            m, asc = _text_mask(w, fnt, -0.02, pad=6)
            _over(f, _rgba(m, (250, 245, 236)), 1297 / 1916 * W - 6, (430 + 60 * n) * sc - 6 - (asc - 42 * sc))


# ----------------------------------------------------------------------------- contador en relieve
_COUNT = {58: 23, 59: 37, 60: 42, 61: 46, 62: 51, 63: 56, 64: 60, 65: 65, 66: 70, 67: 74, 68: 79, 69: 83, 70: 86, 71: 90}


def counter_value(g):
    """Valores medidos: 23→83 en f58–69 (sobre la zambullida), 93→167 lineal (+4.625/f) en f72–88, quieto hasta f98."""
    if g < 58:
        return None
    if g in _COUNT:
        return _COUNT[g]
    return int(round(min(167, 93 + (g - 72) * 4.625)))


def emboss_number(txt, digit_h):
    """Cifras gris claro #D0D0D4 con bisel y sombra interna (relieve), peso semibold tabular. BGRA."""
    k = ("num", txt, digit_h)
    if k in _cache:
        return _cache[k]
    fnt = _font("num", int(digit_h / .727))
    m, asc = _text_mask(txt, fnt, -0.04, pad=40)
    hgt = cv2.GaussianBlur(m, (0, 0), digit_h * .025)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=5)
    lam = (-gx - gy) / (np.abs(gx).max() + 1e-6)          # luz desde arriba-izquierda
    base = np.array([206, 200, 200], np.float32)
    shade = np.clip(0.9 + 0.45 * lam, 0.6, 1.12)
    inner = cv2.GaussianBlur(m, (0, 0), digit_h * .06)
    shade *= 0.82 + 0.18 * np.clip(inner * 1.3, 0, 1)
    col = base * shade[..., None]
    sh = cv2.GaussianBlur(np.roll(np.roll(m, int(digit_h * .03), 0), int(digit_h * .02), 1), (0, 0), digit_h * .04)
    a = np.maximum(m, sh * .55)
    col = col * m[..., None]          # sombra negra
    out = np.dstack([col, a * 255]).clip(0, 255).astype(np.uint8)
    _cache[k] = (out, asc)
    return out, asc


def draw_counter(f, g, persp=None):
    """Contador gigante: altura de cifra 294/1078 H, bloque centrado en x≈895/1916, y≈515/1078.
    persp = (rz, rx, ry, escala) lo dibuja en perspectiva (escena 2, gira con la cámara)."""
    v = counter_value(g)
    if v is None:
        return None
    H, W = f.shape[:2]
    dh = int(294 / 1078 * H)
    cx, cy = 895 / 1916 * W, 515 / 1078 * H
    if PE.fmt(W, H) != "h":                     # vertical: cifra medida sobre el ancho, corrida a la izquierda para "años"
        dh = int(294 / 1078 * W * 1.1)
        cx = .41 * W
    rgba, asc = emboss_number(str(v), dh)
    hh, ww = rgba.shape[:2]
    if persp:
        rz, rx, ry, s = persp
        q = PE.quad(ww, hh, W, H, s, (cx - W / 2) / W, (cy - H / 2) / H + .02, rz, rx, ry, "contain", box=(ww, hh))
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q)
        lay = cv2.warpPerspective(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        _over(f, lay, 0, 0)
        return None
    x0, y0 = cx - ww / 2, cy - hh / 2
    _over(f, rgba, x0, y0)
    # glifos reales: borde derecho de la última cifra
    return x0 + ww - 40, y0 + 40 + asc


def draw_anos(f, g, right, base):
    """Sufijo "años" en la letra del subtítulo (altura x ~37 px), 10 px a la derecha de la última cifra, línea base
    y≈540; aparece en f86 (3.583 s)."""
    if g < 86 or right is None:
        return
    H, W = f.shape[:2]
    fnt = _font("title", int(64 / 1078 * PE.corto(W, H) * (1.1 if PE.fmt(W, H) != "h" else 1)))
    m, asc = _text_mask("años", fnt, -0.02, pad=6)
    _over(f, _rgba(m, (250, 245, 236)), min(right + 10, W * .95 - m.shape[1]), 540 / 1078 * H - asc - 6)


# ----------------------------------------------------------------------------- escenas
def _cap(f, c=.86):
    """Topa las altas del material (en el original solo el texto y los destellos llegan a blanco)."""
    return cv2.convertScaleAbs(f, alpha=c)


def ap_tarjeta(R, s, i, k):
    """Escena 1 (0.000–1.958 s, 48 f). Tarjeta CRT con retrato que crece 383→1264 px de ancho (tabla _CARD_W)
    sobre el campo 3D de fórmulas; título f2/f4/f14 → fuera en f36; subtítulo apilado f36/f44; glitch de cara."""
    W, H = R.W, R.H
    if s.get("src"):
        return _tarjeta_propia(R, s, i)
    g = s["_start"] + i
    f = dark_bg(W, H, g).clip(0, 255).astype(np.uint8)
    draw_field(f, g, W, H)
    M, sc = card_M(g, W, H)
    draw_card(f, M, sc, g)
    f = _cap(f)
    draw_title(f, g)
    draw_stack(f, g)
    return f


def _cum_scale(j):
    """Escala acumulada de la zambullida j cuadros después de f47. Razones medidas por cuadro: 1.14 (punch-in en
    f48), 1.07, 1.09, 1.10, 1.10, 1.12, 1.13, 1.14, 1.15, 1.19, 1.24, 1.34, 1.39 y luego 1.39 saturado."""
    rs = [1.14, 1.07, 1.09, 1.10, 1.10, 1.12, 1.13, 1.14, 1.15, 1.19, 1.24, 1.34, 1.39]
    c = 1.0
    for n in range(j + 1):
        c *= rs[n] if n < len(rs) else 1.39
    return c


def _ang(j):
    """Ángulo acumulado (grados, antihorario): la velocidad crece +1°/f desde f49 hasta 8°/f (f57) y sigue +0.4°/f."""
    a = 0.0
    for n in range(j + 1):
        a += min(max(n - 1, 0), 8) + max(n - 9, 0) * .4
    return a


def ap_zambullida(R, s, i, k):
    """Escena 2 (2.000–2.958 s, 24 f). Continúa la composición de la escena 1 (la tarjeta aún se ve con bordes en
    f48–49) y se zambulle en el ojo: escala por cuadro de la tabla _cum_scale, giro antihorario acelerado, ojo que
    migra al centro (ease-out 8 f), desenfoque radial ∝ (razón−1) y rotacional ∝ °/f, macro del ojo cuando la
    ampliación pasa de 2.5x y zoom infinito en bucle (factor 3.2) desde f61. Partículas teal-amarillas desde f60.
    Contador en perspectiva desde f58 (2.42 s). Subtítulo apilado visible hasta f52."""
    W, H = R.W, R.H
    if s.get("src"):
        return _zambullida_propia(R, s, i)
    g = s["_start"] + i
    j = i
    M47, s47 = card_M(47, W, H)
    e47 = M47[:, :2] @ np.float32(EYE) + M47[:, 2]
    cum = _cum_scale(j)
    sc = s47 * cum
    u = min(1.0, (j + 1) / 8.0)
    u = 1 - (1 - u) ** 3
    e_start = np.float32([W / 2, H / 2]) + 1.14 * (e47 - np.float32([W / 2, H / 2]))
    es = e_start * (1 - u) + np.float32([W * .5, H * .48]) * u
    th = math.radians(_ang(j))
    c, sn = math.cos(th), math.sin(th)
    Rm = np.float32([[c, sn], [-sn, c]])       # antihorario en pantalla (y hacia abajo)

    def M_for(scale, center_src, size_src=None):
        A = Rm * scale
        t = es - A @ np.float32(center_src)
        return np.hstack([A, t[:, None]]).astype(np.float32)

    f = dark_bg(W, H, g).clip(0, 255).astype(np.uint8)
    if sc * CW < 4 * W:
        draw_field(f, g, W, H)
    M = M_for(sc, EYE)
    draw_card(f, M, sc, 47 if j < 2 else 0)
    # macro del ojo (más detalle) y zoom infinito
    mag = sc                         # px de pantalla por px de tarjeta
    eye = eye_macro()
    n = eye.shape[0]
    k_px = 374.0 / n                 # px de tarjeta por px de macro
    if mag > 2.5:
        a_in = min(1.0, (mag - 2.5) / 2.5)
        layers = []
        if j >= 13:                  # bucle: dos copias separadas por un factor 3.2, la grande se desvanece al crecer
            F = 2.2
            uu = math.log(mag / 1.8) / math.log(F)
            fr = uu - math.floor(uu)
            m_small = 1.8 * F ** fr
            por = portrait()
            f[:] = cv2.warpAffine(por, M_for(m_small, EYE), (W, H), borderMode=cv2.BORDER_REFLECT_101)
            top = cv2.warpAffine(por, M_for(m_small * F, EYE), (W, H), borderMode=cv2.BORDER_REFLECT_101)
            f[:] = cv2.addWeighted(f, fr, top, 1 - fr, 0)
            layers = []
        else:
            layers = [(mag, a_in)]
        for mm, al in layers:
            Me = M_for(mm * k_px, (n / 2, n / 2))
            lay = cv2.warpAffine(eye, Me, (W, H), borderMode=cv2.BORDER_CONSTANT)
            msk = cv2.warpAffine(np.full((n, n), 255, np.uint8), Me, (W, H))
            yy0 = cv2.GaussianBlur(msk, (0, 0), 25).astype(np.float32)[..., None] / 255 * al
            f[:] = (f * (1 - yy0) + lay * yy0).astype(np.uint8)
        if j >= 13:
            f[:] = cv2.convertScaleAbs(f, alpha=1.1, beta=6)
    # desenfoques
    ratio = _cum_scale(j) / _cum_scale(j - 1) if j > 0 else 1.0   # f48: punch-in seco, sin desenfoque
    if mag > 1.2:   # piel y barba cálidas y lavadas como en el original (#AA9D88, barba #C88A50)
        f = cv2.convertScaleAbs(f.astype(np.float32) * np.float32([1.06, 1.08, 1.16]), alpha=1.0, beta=12)
    f = PE.zoom_blur(f, min((ratio - 1) * 0.45, .2), n=9, cx=es[0] / W, cy=es[1] / H)
    w_deg = min(max(j - 1, 0), 8) + max(j - 9, 0) * .4
    if w_deg > 1:
        f = PE.rot_blur(f, -w_deg * .45, n=8)
    # partículas desde f60 (j>=12): motas teal/amarillas que salen del centro
    if j >= 11:
        rng = np.random.default_rng(5)
        lay = np.zeros_like(f)
        for p in range(260):
            a0 = rng.uniform(0, 2 * math.pi)
            born = rng.uniform(11, 23)
            age = j - born
            if age < 0:
                continue
            r0 = rng.uniform(30, 300) * 1.35 ** age
            r1 = r0 * 1.04
            col = (170, 200, 120) if p % 3 else (60, 150, 235)
            x0, y0 = es[0] + r0 * math.cos(a0), es[1] + r0 * math.sin(a0)
            x1, y1 = es[0] + r1 * math.cos(a0), es[1] + r1 * math.sin(a0)
            cv2.line(lay, (int(x0), int(y0)), (int(x1), int(y1)), col, 2, cv2.LINE_AA)
        f = cv2.add(f, lay)
    f = _cap(f, .9)
    if j < 4:
        draw_stack(f, g)
    if g >= 58:
        rz = -16 * max(0.0, 1 - (j - 10) / 13)          # se endereza al acercarse al corte
        draw_counter(f, g, (rz, 12, -18, .92))
    return f


def polar_grid(W, H):
    """Retícula conformal cian-blanca: rejilla cartesiana bajo w = 1/z (círculos tangentes al origen en las dos
    familias, densos al centro = polo), círculos polares grandes, eje horizontal brillante (#E0F0E0) en y≈539,
    números serif en los ejes (−4…5, 2i, −2i), espiral a la derecha. Origen en x≈830/1916 (medido)."""
    k = ("grid", W, H)
    if k in _cache:
        return _cache[k]
    S = 1.12
    GW, GH = int(W * S), int(H * S)
    ox, oy = 880 / 1916 * GW + (GW - W * S) / 2, GH / 2
    unit = 190 / 1916 * GW
    if PE.fmt(W, H) != "h":                     # vertical: origen al centro y unidad sobre el alto, para que llene el cuadro
        ox, unit = GW / 2, 190 / 1916 * GH * .8
    lay = np.zeros((GH, GW), np.float32)
    def circ(cx, cy, r, val, th=1):
        cv2.circle(lay, (int(round(ox + cx * unit)), int(round(oy + cy * unit))), int(round(abs(r) * unit)), val, th, cv2.LINE_AA)
    for c in np.concatenate([np.linspace(-6, -0.1, 40), np.linspace(0.1, 6, 40)]):
        r = 1 / (2 * abs(c)) * 1.6
        circ(np.sign(c) * r, 0, r, .75)
        circ(0, np.sign(c) * r, r, .75)
    for r in [1, 1.5, 2, 2.5, 3, 3.5, 4.5, 5.5]:
        circ(0, 0, r, .35)
    for a in np.linspace(0, math.pi, 13)[:-1]:
        L = 7 * unit
        cv2.line(lay, (int(ox - L * math.cos(a)), int(oy - L * math.sin(a))), (int(ox + L * math.cos(a)), int(oy + L * math.sin(a))), .18, 1, cv2.LINE_AA)
    cv2.line(lay, (0, int(oy)), (GW, int(oy)), .95, 2, cv2.LINE_AA)
    cv2.line(lay, (int(ox), 0), (int(ox), GH), .5, 1, cv2.LINE_AA)
    # espiral a la derecha
    sx, sy = ox + 4.3 * unit, oy - .45 * unit       # nudo de círculos a la derecha (x≈0.88 W, y≈0.37 H)
    for q in range(9):
        r = (.12 + .05 * q) * unit
        cv2.circle(lay, (int(sx + r * .8), int(sy + r * .3 * math.sin(q))), int(r), .7, 1, cv2.LINE_AA)
    pil = Image.fromarray((lay * 255).clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    fnt = _font("serif", int(34 / 1078 * PE.corto(W, H)))
    for n_ in range(-4, 6):
        if n_ == 0:
            continue
        lab = ("−" if n_ < 0 else "") + str(abs(n_))
        d.text((ox + n_ * unit - 10, oy + 8), lab, font=fnt, fill=235)
    for n_, lab in ((-2, "2i"), (2, "−2i"), (-3, "3i"), (3, "−3i")):
        d.text((ox + 8, oy + n_ * unit - 18), lab, font=fnt, fill=200)
    lay = np.asarray(pil, np.float32) / 255
    _cache[k] = lay
    return lay


def nebula(W, H):
    """Nebulosa azul (#00080F sombras, #061926 medios) con acentos naranjas (#C8783A) y motas."""
    k = ("neb", W, H)
    if k in _cache:
        return _cache[k]
    S = 1.12
    GW, GH = int(W * S), int(H * S)
    n1 = _fbm(GH, GW, 21, (420, 160, 60, 20))
    n2 = _fbm(GH, GW, 33, (300, 90, 30))
    yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
    d = np.sqrt(((xx - GW * .45) / GW) ** 2 + ((yy - GH / 2) / GH) ** 2)
    core = np.clip(1 - d * 1.5, 0, 1)
    b = np.clip(n1 * 1.6 - .45, 0, 1) * (.5 + .8 * core)
    img = np.stack([15 + 85 * b, 8 + 62 * b, 0 + 14 * b], -1)
    orange = np.clip(n2 * 3 - 2.05, 0, 1) * core
    img += np.stack([58 * orange, 120 * orange, 200 * orange], -1)
    rng = np.random.default_rng(4)
    for _ in range(500):
        x, y = rng.uniform(0, GW), rng.uniform(0, GH)
        v = rng.uniform(40, 160)
        cv2.circle(img, (int(x), int(y)), 1, (v, v * .95, v * .8), -1)
    _cache[k] = img
    return img


def ap_reticula(R, s, i, k):
    """Escena 3 (3.000–4.083 s, 27 f, f72–98). Retícula + nebulosa con empuje 1.005/f hacia el centro, la retícula
    "converge" (escala propia algo mayor: 1.008/f), vetas de partículas que salen hacia afuera en f72–80 y se apagan,
    contador plano 93→167 y sufijo "años" en f86. Corte seco desde la zambullida en un cuadro del contador."""
    W, H = R.W, R.H
    g = s["_start"] + i
    neb = nebula(W, H)
    grid = polar_grid(W, H)
    GW, GH = neb.shape[1], neb.shape[0]

    def place(img, sc):
        z = sc / 1.12
        M = np.float32([[z * 1.12 / 1.12, 0, W / 2 - z * GW / 2], [0, z, H / 2 - z * GH / 2]])
        M[0, 0] = z
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    bg = place(neb, 1.0 * 1.005 ** i)
    gl = place(grid, 1.0 * 1.008 ** i)
    glow = cv2.GaussianBlur(gl, (0, 0), 3)
    gcol = np.array([200, 228, 232], np.float32)
    f = bg + (gl * 1.1 + glow * .7)[..., None] * gcol
    # vetas de partículas hacia afuera
    rng = np.random.default_rng(9)
    lay = np.zeros((H, W, 3), np.float32)
    cx, cy = (880 / 1916 * W if PE.fmt(W, H) == "h" else W / 2), H / 2
    for p in range(260):
        a0 = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(20, 700) * rng.uniform(.3, 1)
        spd = rng.uniform(14, 40)
        life = rng.uniform(.4, 1.0)
        r = r0 + spd * i
        L = spd * .7
        al = max(0.0, 1 - i / (9 + 30 * (1 - life)))
        if al <= 0:
            continue
        col = np.array([60, 140, 240] if p % 3 == 0 else [200, 225, 170], np.float32) * al * 1.2
        cv2.line(lay, (int(cx + r * math.cos(a0)), int(cy + r * math.sin(a0))),
                 (int(cx + (r - L) * math.cos(a0)), int(cy + (r - L) * math.sin(a0))), col.tolist(), 2, cv2.LINE_AA)
    f = f + lay
    f = _cap(f.clip(0, 255).astype(np.uint8), .92)
    pos = draw_counter(f, g)
    if pos:
        draw_anos(f, g, pos[0], pos[1])
    return f


# ----------------------------------------------------------------------------- las mismas escenas con TU material
def _contenido(R, s, i):
    """Tu clip o foto recortado a la tarjeta 3:2 (2400x1600), con luz de pantalla. "foco" [x, y] centra el recorte."""
    im = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))
    h, w = im.shape[:2]
    z = s.get("zoom", 1.0)
    cw = min(w, h * CW / CH) / z
    ch = cw * CH / CW
    fx, fy = s.get("foco", [.5, .5])
    x0, y0 = float(np.clip(fx * w - cw / 2, 0, w - cw)), float(np.clip(fy * h - ch / 2, 0, h - ch))
    k = CW / cw
    im = cv2.warpAffine(im, np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]]), (CW, CH), flags=cv2.INTER_LINEAR)
    return PE.grade(im, s.get("dentro", "none")) if s.get("dentro") else im


def _fondo_campo(R, s, g, W, H):
    f = dark_bg(W, H, g).clip(0, 255).astype(np.uint8)
    if s.get("detras"):                          # tu imagen, desenfocada y oscura, detrás del campo de fórmulas
        kc = ("detras", s["detras"], W, H)
        if kc not in _cache:
            d = R.source(s["detras"]).frame(0)
            q = PE.quad(d.shape[1], d.shape[0], W, H, 1.15)
            d = cv2.GaussianBlur(cv2.resize(PE.warp(d, q, W, H), (W // 4, H // 4)), (0, 0), 7)
            _cache[kc] = cv2.convertScaleAbs(cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC), alpha=s.get("detras_luz", .42))
        z = 1 + .0016 * g
        f = cv2.add(f, cv2.warpAffine(_cache[kc], np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H)))
    libre = s.get("campo_libre")                 # [x0, y0, x1, y1]: zona sin cifras (ahí va el título)
    base = f.copy() if libre else None
    draw_field(f, g, W, H, s.get("campo"), s.get("campo_luz", 1.0))
    if libre:
        km = ("campo_libre", tuple(libre), W, H)
        if km not in _cache:
            m = np.zeros((H // 4, W // 4), np.uint8)
            cv2.rectangle(m, (int(libre[0] * W / 4), int(libre[1] * H / 4)), (int(libre[2] * W / 4), int(libre[3] * H / 4)), 255, -1)
            m = cv2.resize(cv2.GaussianBlur(m, (0, 0), PE.corto(W, H) / 4 * .035), (W, H))
            _cache[km] = cv2.merge([m, m, m]).astype(np.float32) / 255
        f = (f * (1 - _cache[km]) + base * _cache[km]).astype(np.uint8)
    return f


def _tarjeta_propia(R, s, i):
    """ap_tarjeta con "src": misma curva de ancho, campo y título; el contenido es tu clip.
    "desde": cuadro de la curva en que arranca (12 = la tarjeta ya se lee en el primer cuadro)."""
    W, H = R.W, R.H
    g = min(i + s.get("desde", 0), 47)
    f = _fondo_campo(R, s, i + s.get("desde", 0), W, H)
    M, sc = card_M(g, W, H)
    M[0, 2] += s.get("corre", 0) * W              # tarjeta más a la derecha, para que el título no caiga sobre lo claro
    draw_card(f, M, sc, g, content=_contenido(R, s, i))
    f = _cap(f, s.get("tope", .94))
    if s.get("titulo") and i < s.get("titulo_hasta", s["dur"]):
        ent = s.get("titulo_en", [0, 0, 8])
        for n, (rgba, x, y, _) in enumerate(sorted(title_layers(W, H, s["titulo"], s.get("titulo_escala", 1.0)), key=lambda c: c[3])):
            if i >= ent[[1, 0, 2][n] if ent[0] == ent[1] else n]:
                _over(f, rgba, x, y)
    return f


def _zambullida_propia(R, s, i):
    """ap_zambullida con "src": sigue donde quedó ap_tarjeta (usa el mismo src/foco y un "in" que continúe) y cae hacia
    "punto" [x, y] de la tarjeta con la escala y el giro medidos; el clip se vuelve a mostrar en bucle x2.2 para que
    nunca se vea pixelado. Encima salen partículas; el contador va aparte (gfx contador_relieve)."""
    W, H = R.W, R.H
    j = i
    M47, s47 = card_M(47, W, H)
    M47[0, 2] += s.get("corre", 0) * W
    pt = np.float32(s.get("punto", [.5, .5])) * [CW, CH]
    e47 = M47[:, :2] @ pt + M47[:, 2]
    cum = _cum_scale(j)
    sc = s47 * cum
    u = 1 - (1 - min(1.0, (j + 1) / 8.0)) ** 3
    es = (np.float32([W / 2, H / 2]) + 1.14 * (e47 - np.float32([W / 2, H / 2]))) * (1 - u) + np.float32([W * .5, H * .48]) * u
    th = math.radians(_ang(j) * s.get("giro", 1.0))
    Rm = np.float32([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])

    def M_for(scale):
        A = Rm * scale
        return np.hstack([A, (es - A @ pt)[:, None]]).astype(np.float32)

    con = _contenido(R, s, i)
    if sc * CW < 2.6 * W and sc * CH < 2.6 * H:
        f = _fondo_campo(R, s, 47 + i, W, H)
        draw_card(f, M_for(sc), sc, 0, content=con)
    else:
        F = 2.2
        base = 1.02 * max(W / CW, H / CH) * 1.5
        fr = math.log(max(sc / base, 1.0)) / math.log(F)
        fr -= math.floor(fr)
        a = cv2.warpAffine(con, M_for(base * F ** fr), (W, H), borderMode=cv2.BORDER_REFLECT_101)
        b = cv2.warpAffine(con, M_for(base * F ** (fr + 1)), (W, H), borderMode=cv2.BORDER_REFLECT_101)
        f = cv2.addWeighted(a, fr, b, 1 - fr, 6)
    ratio = _cum_scale(j) / _cum_scale(j - 1) if j > 0 else 1.0
    f = PE.zoom_blur(f, min((ratio - 1) * .45, .2), n=9, cx=es[0] / W, cy=es[1] / H)
    w_deg = (min(max(j - 1, 0), 8) + max(j - 9, 0) * .4) * abs(s.get("giro", 1.0))
    if w_deg > 1:
        f = PE.rot_blur(f, -w_deg * .45, n=8)
    if j >= 5:                                    # vetas radiales de luz y túnel oscuro: la caída se siente, no solo se desenfoca
        kv = ("vetas", W, H)
        if kv not in _cache:
            yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
            dx, dy = xx - W / 8, yy - H * .48 / 4
            r = np.sqrt(dx * dx + dy * dy) / (min(W, H) / 8) + 1e-3
            n = np.random.default_rng(2).random((1, 720)).astype(np.float32)
            n = cv2.GaussianBlur(np.concatenate([n, n], 1), (0, 0), 1.6)[:, 360:1080]
            n = np.clip((n - n.mean()) * 5 + .5, 0, 1)
            v = cv2.remap(n, ((np.arctan2(dy, dx) / (2 * np.pi) + .5) * 719).astype(np.float32), np.zeros_like(r), cv2.INTER_LINEAR)
            _cache[kv] = (v, r)
        v, r = _cache[kv]
        q = min((j - 4) / 8, 1)
        luz = (.55 + .75 * v) * (1 - .55 * np.clip((r - .5) / 1.5, 0, 1)) + 1.1 * np.exp(-(r / .38) ** 2)
        m = cv2.resize(1 + (luz - 1) * q, (W, H), interpolation=cv2.INTER_LINEAR)
        f = np.clip(f * m[..., None] + (np.exp(-(cv2.resize(r, (W, H)) / .42) ** 2) * 46 * q)[..., None] * np.float32([.75, .9, 1]), 0, 255).astype(np.uint8)
    if j >= 6:
        rng = np.random.default_rng(5)
        lay = np.zeros_like(f)
        cols = [PE.hex2bgr(c) for c in s.get("chispas", ["#78c8aa", "#eb963c"])]
        for p in range(260):
            a0, born, r0 = rng.uniform(0, 2 * math.pi), rng.uniform(5, 23), rng.uniform(30, 300)
            if j < born:
                continue
            r0 *= 1.35 ** (j - born)
            c_, s_ = math.cos(a0), math.sin(a0)
            cv2.line(lay, (int(es[0] + r0 * c_), int(es[1] + r0 * s_)), (int(es[0] + r0 * 1.05 * c_), int(es[1] + r0 * 1.05 * s_)),
                     cols[p % len(cols)], 2, cv2.LINE_AA)
        f = cv2.add(f, lay)
    return _cap(f, s.get("tope", .94))


def contador_relieve(frame, g, lf, W, H, seed, R):
    """GFX global: contador gigante en relieve que cruza cortes. de, a, cuadros (lo que tarda en llegar), sufijo, sufijo_en,
    persp: N = los primeros N cuadros va girado con la zambullida y se endereza. alto: fracción del lado corto."""
    n = max(g.get("cuadros", 20), 1)
    q = PE.clamp(lf / n)
    v = g.get("de", 0) + (g["a"] - g.get("de", 0)) * (q if g.get("lineal") else 1 - (1 - q) ** 2)
    txt = g.get("formato", "{:.0f}").format(v)
    U = PE.corto(W, H)
    rgba, asc = emboss_number(txt, int(g.get("alto", .3) * U))
    if rgba.shape[1] > W * .98:
        rgba = PE.fit_w(rgba, W * .98)
    cx, cy = g.get("x", .47 if PE.fmt(W, H) == "h" else .44) * W, g.get("y", .48) * H
    hh, ww = rgba.shape[:2]
    pn = g.get("persp", 0)
    if lf < pn:
        z = 1 - lf / pn
        q_ = PE.quad(ww, hh, W, H, .92 + .08 * (1 - z), (cx - W / 2) / W, (cy - H / 2) / H, -16 * z, 12 * z, -18 * z, "contain", box=(ww, hh))
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q_)
        _over(frame, cv2.warpPerspective(rgba, M, (W, H), flags=cv2.INTER_LINEAR), 0, 0)
    else:
        _over(frame, rgba, cx - ww / 2, cy - hh / 2)
    if g.get("sufijo") and lf >= g.get("sufijo_en", n):
        m, a_ = _text_mask(g["sufijo"], _font("title", int(.062 * U * (1 if PE.fmt(W, H) == "h" else 1.1))), -0.02, pad=6)
        x = min(cx + ww / 2 - 34, W * .95 - m.shape[1])
        som = cv2.GaussianBlur(cv2.copyMakeBorder(m, 14, 14, 14, 14, cv2.BORDER_CONSTANT), (0, 0), 7)
        _over(frame, _rgba(np.clip(som * 1.1, 0, 1), (6, 4, 2)), x - 14, cy - a_ * .6 - 14)
        _over(frame, _rgba(m, (250, 245, 236)), x, cy - a_ * .6)


def titulo_apertura(frame, g, lf, W, H, seed, R):
    """GFX: el título de tres piezas de ap_tarjeta como gráfico. Con "over_finish": true queda en blanco puro, sin que la viñeta
    ni el tope de luces lo agrisen (en el reel el título es blanco 255). titulo [chica, GRANDE, chica], escala, en [f, f, f]."""
    en = g.get("en", [0, 0, 8])
    capas = title_layers(W, H, g["titulo"], g.get("escala", 1.0))        # grande, chica de arriba, chica de abajo
    for n, ((rgba, x, y, _), f0) in enumerate(zip(capas, en)):
        if lf >= f0:                                                     # "separa": baja la tercera pieza si toca una j, g, p o y de la grande
            _over(frame, rgba, x + g.get("dx", 0) * W, y + (g.get("dy", 0) + (g.get("separa", 0) if n == 2 else 0)) * H)


def sombra_texto(frame, g, lf, W, H, seed, R):
    """GFX: baja la luz de la toma solo detrás del renglón (mancha ovalada sin orilla), para que el subtítulo blanco se lea sobre
    dorado, piel o cielo claro sin ponerle caja ni sombra a la letra. x, y centro; w, h tamaño del óvalo (.42 y .12 del cuadro);
    fuerza .3–.5 (cuánta luz quita al centro)."""
    kc = ("sombra_texto", W, H, g.get("x", .5), g.get("y", .505), g.get("w", .42), g.get("h", .12), g.get("fuerza", .4))
    if kc not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx / W - kc[3]) / (kc[5] * .62)) ** 2 + ((yy / H - kc[4]) / (kc[6] * .72)) ** 2
        m = (255 * (1 - kc[7] * np.exp(-d ** 1.3))).astype(np.uint8)
        _cache[kc] = cv2.merge([m, m, m])
    frame[:] = cv2.multiply(frame, _cache[kc], scale=1 / 255)


SHOTS = {"ap_tarjeta": ap_tarjeta, "ap_zambullida": ap_zambullida, "ap_reticula": ap_reticula}
GFX, TRANS, POST = {"contador_relieve": contador_relieve, "titulo_apertura": titulo_apertura, "sombra_texto": sombra_texto}, {}, {}
