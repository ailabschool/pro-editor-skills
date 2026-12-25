"""Plugin b_tarjetas_marca — tramo 4.167–9.667 s del original (cuadros 100–230, 131 cuadros).

Cinco escenas generadas por código (todas SHOTS, sin material de personas reconocibles):
  bt_tarjetas     4.167 s, 40 f  tres tarjetas inclinadas sobre un túnel radial giratorio + empuje a la de código
  bt_codigo       5.833 s, 17 f  captura de código a pantalla completa, deriva y bordes desenfocados
  bt_flap         6.542 s, 20 f  tablero de fechas split-flap gigante (el negativo de 1 f va con accent)
  bt_marca_puntos 7.375 s, 17 f  palabra de marca "AI LAB": puntos naranjas -> contornos -> relleno -> barrido
  bt_simbolo      8.083 s, 21 f  símbolo propio con textura de mármol que gira con desenfoque rotacional sobre olas
  bt_fluido       8.958 s, 16 f  ventana de simulación de fluidos (doble giro), último cuadro en negativo

Todas las medidas están en px de un cuadro 1920x1080 y se escalan a R.W/R.H.
PE = módulo proedit (lo inyecta el cargador de plugins).
"""
import math, random, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

_C = {}            # caché de texturas y estados (por proceso)
MONO = PE.fsis("DejaVuSansMono.ttf")
SERIF_IT = PE.fsis("DejaVuSerif-Italic.ttf")


def _hx(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)


def _noise(w, h, seed, scales=(8, 16, 32, 64), weights=(.5, .25, .15, .1)):
    """Ruido de valor multi-octava en [0,1] (determinista)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    for sc, wt in zip(scales, weights):
        n = rng.random((max(h // sc, 2), max(w // sc, 2))).astype(np.float32)
        acc += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * wt
    acc -= acc.min(); acc /= max(acc.max(), 1e-6)
    return acc


def _interp(x, xs, ys):
    return float(np.interp(x, xs, ys))


# ============================================================================ material generado
def _doc_image(w=1800, h=1000, big=False):
    """Página de repositorio falsa (fondo menta, canal verde con números de línea, texto mono).
    Se usa en la tarjeta de código y, ampliada, en la captura a pantalla completa (corte por coincidencia)."""
    key = ("doc", w, h, big)
    if key in _C:
        return _C[key]
    im = Image.new("RGB", (w, h), (196, 224, 204) if not big else (200, 216, 206))
    d = ImageDraw.Draw(im)
    fs = 27 if not big else 38
    f = ImageFont.truetype(MONO, fs)
    fb = ImageFont.truetype(MONO, fs + 2)
    gut = 70 if not big else 0
    if gut:
        d.rectangle([0, 0, gut, h], fill=(150, 205, 165))
        d.rectangle([0, 0, w, 34], fill=(236, 240, 238))
        d.text((12, 6), "README.md  ·  conjetura-lean", font=ImageFont.truetype(MONO, 16), fill=(90, 100, 96))
    lines = [
        ("h", "# Prueba de la conjetura en Lean — equipo AI LAB (con agentes)"),
        ("", ""),
        ("t", "> Esta prueba es trabajo del [equipo AI LAB](https://ailab.mx/)**, que anunció el 2026-11-20"),
        ("t", "que encontró una demostración completa y la formalizó en Lean sin supuestos."),
        ("", ""),
        ("t", "> Todo el crédito es del equipo y de sus agentes. Este repositorio es solo un espejo"),
        ("t", "sin cambios del original, para que se pueda revisar y clonar en línea."),
        ("", ""),
        ("t", "espejo: la prueba es del equipo AI LAB · derechos y firma de sus autores."),
        ("", ""),
        ("h", "## Fuentes"),
        ("", ""),
        ("l", "- anuncio: https://ailab.mx/nota.pdf"),
        ("l", "- descarga (14 partes): https://ailab.mx/lean.tar.gz.part01 … part14"),
        ("t", "- las partes concatenadas dan un archivo de 239,276,604 bytes con SHA-256:"),
        ("t", "  9f1c0b2e7a55d4c03e9b1f88a2d6c4e1b7a0f3d29c8e6b5a4f1e0d9c8b7a6f5e4"),
        ("t", "- el archivo unido está adjunto en Releases: el árbol `src/` es el original."),
    ]
    y = 50 if gut else 30
    for n, (kind, tx) in enumerate(lines):
        if gut:
            d.text((14, y), f"{n + 1:>3}", font=f, fill=(70, 120, 85))
        col = (43, 95, 168) if kind == "h" else (40, 80, 160) if kind == "l" else (52, 66, 60)
        d.text((gut + 22, y), tx, font=fb if kind == "h" else f, fill=col)
        if kind == "l":
            tw = d.textlength(tx, font=f)
            d.line([gut + 22 + 40, y + fs + 2, gut + 22 + tw, y + fs + 2], fill=col, width=1)
        y += int(fs * 1.75)
    arr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    _C[key] = arr
    return arr


def _notes_image(w=1200, h=820):
    """Hoja de notas a mano: papel crema con fórmulas en tinta azul/naranja, una senoide y un círculo."""
    if ("notes",) in _C:
        return _C[("notes",)]
    rnd = random.Random(7)
    im = Image.new("RGB", (w, h), (226, 214, 190))
    d = ImageDraw.Draw(im)
    for yy in range(40, h, 38):                      # renglones tenues
        d.line([0, yy, w, yy], fill=(205, 196, 176), width=1)
    f = ImageFont.truetype(SERIF_IT, 34)
    fs = ImageFont.truetype(SERIF_IT, 26)
    forms = ["ζ(s) = Σ 1/nˢ", "∫₀^∞ e^{-x²} dx = √π/2", "Re(s) = ½ ?", "π(x) ~ x / ln x", "a² + b² = c²",
             "lim_{n→∞} (1+1/n)ⁿ = e", "Γ(½) = √π", "f'(x) = 2x·cos(x²)", "Σ μ(n)/n = 0", "x = r cos θ"]
    for k, tx in enumerate(forms):
        x = 30 + (k % 2) * 560 + rnd.randint(-20, 20)
        y = 30 + (k // 2) * 120 + rnd.randint(-10, 10)
        col = (40, 60, 150) if k % 3 else (200, 100, 30)
        d.text((x, y), tx, font=f if k % 2 == 0 else fs, fill=col)
    pts = [(600 + t * 5, 640 + 70 * math.sin(t / 14)) for t in range(110)]
    d.line(pts, fill=(200, 100, 30), width=3)
    d.ellipse([140, 560, 380, 800], outline=(40, 60, 150), width=3)
    d.line([260, 560, 260, 800], fill=(40, 60, 150), width=2); d.line([140, 680, 380, 680], fill=(40, 60, 150), width=2)
    arr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    arr = cv2.GaussianBlur(arr, (0, 0), .8)
    _C[("notes",)] = arr
    return arr


def _interview_image(R, i):
    """Tarjeta 'entrevista': archivo de oficina (dominio público, figuras diminutas, no reconocibles)
    teñido cálido con un gráfico de círculos concéntricos dorados detrás, como el original."""
    src = R.source("/home/claude/demo/src/clip_06_office.mp4").frame(2.0 + i / 24.0)
    h, w = src.shape[:2]
    crop = src[int(h * .12):int(h * .88), int(w * .02):int(w * .02) + int(h * .76 * 4 / 3)]
    crop = cv2.resize(crop, (960, 720))
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lo, mid, hi = _hx("#1c1418"), _hx("#b07a48"), _hx("#f0d8b0")
    t = g[..., None]
    out = np.where(t < .5, lo + (mid - lo) * (t / .5), mid + (hi - mid) * ((t - .5) / .5))
    ov = np.zeros((720, 960), np.float32)
    for r in range(60, 700, 70):
        cv2.circle(ov, (700, 300), r, 1.0, 3, cv2.LINE_AA)
    out = out + ov[..., None] * np.array([40, 140, 210], np.float32) * .45
    return np.clip(out, 0, 255).astype(np.uint8)


# ============================================================================ túnel radial
def _tunnel(W, H, t):
    """Fondo de túnel radial que gira (~2.2°/f) y avanza, con destello cálido.
    Colores medidos: sombras #100C0F, medios #7A6F69, borde salpicado gris-azul, destello naranja."""
    w, h = W // 2, H // 2
    key = ("tun", w, h)
    if key not in _C:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nr = h * .5 if PE.fmt(W, H) == "h" else w * .8      # vertical: radio sobre el ancho (el túnel no se encoge)
        dx, dy = (xx - w * .5) / nr, (yy - h * .53) / nr
        r = np.sqrt(dx * dx + dy * dy) + 1e-4
        ang = (np.arctan2(dy, dx) / (2 * np.pi) + .5)
        tex = _noise(1024, 256, 11, (4, 8, 16, 64), (.2, .3, .3, .2))
        tex = cv2.resize(cv2.resize(tex, (1024, 32)), (1024, 256), interpolation=cv2.INTER_CUBIC)   # vetas radiales alargadas
        tex = np.clip((tex - .4) * 2.4, 0, 1) ** 2
        _C[key] = (r, ang, tex)
    r, ang, tex = _C[key]
    th = 1024
    mx = ((ang * th + t * 2.2 / 360 * th) % th).astype(np.float32)
    my = ((np.log(r) * 90 - t * 6) % 256).astype(np.float32)
    s = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    prof_dark = np.clip(1 - np.exp(-((r - .05) / .35) ** 2), 0, 1)
    warm = np.exp(-((r - .32) / .14) ** 2)
    outer = np.clip((r - .95) / .5, 0, 1)
    base = _hx("#100c0f")
    col = (base[None, None] + (s * prof_dark)[..., None] * _hx("#7a6f69") * .38
           + (s * warm)[..., None] * _hx("#c0502a") * .8
           + (s * outer)[..., None] * _hx("#9aa6b4") * .55)
    fl = np.exp(-(((np.mgrid[0:h, 0:w][1] - w * .52) / (w * .06)) ** 2 + ((np.mgrid[0:h, 0:w][0] - h * .62) / (h * .08)) ** 2))
    col += fl[..., None] * _hx("#ffb070") * .35
    col = cv2.resize(np.clip(col, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return col


def _card(f, img, cx, cy, wpx, rot, blur=0.0, mblur=0.0, border="#d6d2ca", shadow=.55):
    """Pega una tarjeta (img BGR) centrada en (cx,cy), ancho wpx, girada rot grados (positivo = antihorario),
    con borde claro de 4 px, sombra suave, desenfoque de foco y de movimiento."""
    H, W = f.shape[:2]
    ih, iw = img.shape[:2]
    sc = wpx / iw
    if wpx < 8:
        return
    c = img.copy()
    cv2.rectangle(c, (0, 0), (iw - 1, ih - 1), tuple(int(v) for v in _hx(border)), max(int(4 / sc), 2))
    M = cv2.getRotationMatrix2D((iw / 2, ih / 2), rot, sc)
    M[0, 2] += cx - iw / 2; M[1, 2] += cy - ih / 2
    warped = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpAffine(np.full((ih, iw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    if blur > .5:
        warped = cv2.GaussianBlur(warped, (0, 0), blur); m = cv2.GaussianBlur(m, (0, 0), blur * .6)
    if mblur > 2:
        warped = PE.dir_blur(warped, mblur, rot); m = PE.dir_blur(m, mblur, rot)
    sh = cv2.GaussianBlur(m, (0, 0), 18)
    sh = np.roll(sh, (14, 10), (0, 1)).astype(np.float32)[..., None] / 255 * shadow
    a = m.astype(np.float32)[..., None] / 255
    out = f.astype(np.float32) * (1 - sh)
    out = out * (1 - a) + warped.astype(np.float32) * a
    f[:] = np.clip(out, 0, 255).astype(np.uint8)


# ============================================================================ escena 1
def bt_tarjetas(R, s, i, k):
    """Tres tarjetas inclinadas sobre túnel radial (orig. 4.167–5.792 s, f100–139, 40 f).
    Medido: entran a −14° y escala 1.12 y asientan a −6° / 1.0 en 8 f (out_expo); posiciones asentadas
    (px 1920x1080): entrevista c=(420,330) w=960; código c=(1395,315) w=760; notas c=(1160,930) w=760.
    Desde f16 empuje hacia la de código: su ancho 690→1125 (f26)→1515 (f34) = ~1.05/f→1.038/f, centro
    → (960,560), giro → 0°; las otras salen por el empuje. Cadencia ~18 fps: "step": 4 en el plano."""
    W, H = R.W, R.H
    u = W / 1920
    vert = PE.fmt(W, H) != "h"
    # lienzo de diseño: 1920x1080; en vertical 1080x1920 (o 1080x1080) con las tarjetas apiladas en zigzag
    DW, DH = (1920, 1080) if not vert else (1080, int(round(1080 * H / W)))
    if vert:
        u = W / 1080
    C0 = np.array([DW / 2, DH / 2], np.float32)
    i = i * 4 / 3 if s.get("step") == 4 else i          # el motor pasa i escalonado; las medidas van en cuadros reales
    f = _tunnel(W, H, i)
    p0 = PE.EASE["out_expo"](min(i / 8, 1))
    cs = 1.4 + (1 - 1.4) * p0                         # cámara que se aleja al entrar
    rot = -14 + 8 * p0
    # empuje: escala de cámara alrededor del centro de la tarjeta de código
    ws = [(0, 1.0), (16, 1.0), (26, 1000 / 760), (34, 1525 / 760), (39, 1800 / 760), (44, 2100 / 760)]
    push = _interp(i, [a for a, _ in ws], [b for _, b in ws]) if i >= 16 else 1.0
    pp = min(max((i - 16) / 18, 0), 1)
    pe = _interp(i, [16, 26, 34, 40], [0, .37, 1, 1.02])   # centro medido: (1410,320) f16 -> (1237,452) f26 -> (932,545) f34
    code0 = np.array([1395, 315], np.float32)
    target = np.array([932, 545], np.float32)
    cards = [("entrevista", _interview_image(R, i), (420, 330), 960),
             ("notas", _notes_image(), (1160, 930), 760),
             ("codigo", _doc_image(), (1395, 315), 760)]
    if vert:
        code0 = np.array([640, DH * .47], np.float32)
        target = np.array([DW * .49, DH * .5], np.float32)
        cards = [("entrevista", cards[0][1], (420, DH * .22), 720),
                 ("notas", cards[1][1], (450, DH * .77), 660),
                 ("codigo", cards[2][1], (640, DH * .47), 680)]
        ws = [(a_, 1 + (b_ - 1) * .75) for a_, b_ in ws]
        push = _interp(i, [a for a, _ in ws], [b for _, b in ws]) if i >= 16 else 1.0
    anchor = code0 + (target - code0) * pe                # dónde queda la tarjeta de código
    for name, img, (x, y), w in cards:
        # posición tras cámara de entrada (escala+giro de todo el arreglo alrededor del centro)
        v = np.array([x - C0[0], y - C0[1]], np.float32) * cs
        a = math.radians(-(rot + 6))
        v = np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])
        pos = C0 + v
        # empuje alrededor de la tarjeta de código
        pos = anchor + (pos - code0) * push
        if name != "codigo" and i > 17:                  # las otras salen volando (ya no están en f26)
            dv = pos - anchor; dv = dv / (np.linalg.norm(dv) + 1e-6)
            pos = pos + dv * 1500 * min((i - 17) / 8, 1) ** 2
        ww = w * cs * push
        r_ = rot * (1 - pe) if name == "codigo" else rot
        edge = max(0, (np.hypot(pos[0] - C0[0], pos[1] - C0[1]) - 500) / 500)
        bl = (2.5 * edge + (3 if i < 6 else 0)) if name != "codigo" else (2.0 * math.sin(math.pi * pp) * (1 if 18 < i < 32 else 0))
        mb = 30 * (1 - min(i / 6, 1)) if i < 6 else (18 * math.sin(math.pi * pp) if i >= 16 else 0)
        _card(f, img, pos[0] * u, pos[1] * u, ww * u, r_, bl * u, mb * u)
    if i >= 16:                                           # el túnel también empuja (ligero)
        f = PE.zoom_blur(f, .02 * math.sin(math.pi * pp))
    return f


# ============================================================================ escena 2
def bt_codigo(R, s, i, k):
    """Captura de código a pantalla completa (orig. 5.833–6.500 s, f140–156, 17 f).
    Medido: deriva der→izq y hacia abajo ~2 px/f, escala 1.003/f, página menta de bajo contraste
    (#616A6C / #A8B5AD / #C9D4D0), centro nítido y 15 % exterior desenfocado. Cadencia step 4."""
    W, H = R.W, R.H
    doc = _doc_image(2300, 1300, big=True)
    sc = 1.0 * (1.003 ** i)
    cw, ch = W / sc, H / sc
    x0 = 60 + 2.2 * i
    y0 = 30 - 1.6 * i
    ku = W / 1920 if PE.fmt(W, H) == "h" else H / 1240      # vertical: la página cubre el alto (texto más grande)
    M = np.float32([[sc * ku, 0, -x0 * sc * ku], [0, sc * ku, -max(y0, -20) * sc * ku]])
    f = cv2.warpAffine(doc, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if "_edge" not in _C or _C["_edge"].shape[:2] != (H, W):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.maximum(np.abs(xx / W - .5) / .5, np.abs(yy / H - .5) / .5)
        _C["_edge"] = np.clip((d - .7) / .3, 0, 1)[..., None]
    bl = cv2.GaussianBlur(f, (0, 0), 6 * W / 1920)
    f = (f * (1 - _C["_edge"]) + bl * _C["_edge"]).astype(np.uint8)
    # negros levantados / bajo contraste
    f = cv2.convertScaleAbs(f, alpha=.78, beta=40)
    return f


# ============================================================================ escena 3
FLAP_VALUES = ["ENE 03", "ENE 03", "FEB 04", "FEB 06", "MAR 09", "MAR 09", "MAR 09", "ABR 19", "ABR 13", "ABR 13",
               "MAY 14", "MAY 14", "JUN 16", "JUL 19", "AGO 19", "SEP 29", "OCT 21", "NOV 22", "DIC 25", "DIC 25"]


def _flap_glyphs(text, W, H, cond=.5):
    key = ("flap", text, W, H, cond)
    if key in _C:
        return _C[key]
    if PE.fmt(W, H) != "h":                 # vertical: mes arriba y día abajo; la letra se mide sobre el ancho
        H = int(W * 1.0)
    px = int(880 * H / 1080)
    fnt = ImageFont.truetype(os.path.join(os.path.dirname(PE.__file__), "fonts", "Montserrat-ExtraBold.ttf"), px)
    im = Image.new("L", (int(px * 2.2), int(px * 1.2)), 0)
    ImageDraw.Draw(im).text((0, 0), text, font=fnt, fill=255)
    a = np.asarray(im)
    ys, xs = np.where(a > 0)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    capH = int(620 * H / 1080)
    a = cv2.resize(a, (int(a.shape[1] * capH / a.shape[0] * cond), capH), interpolation=cv2.INTER_AREA)  # condensada
    _C[key] = a
    return a


def bt_flap(R, s, i, k):
    """Tablero split-flap gigante (orig. 6.542–7.333 s, f157–176, 20 f).
    Medido: mes 3 letras a la izquierda (x 0–860, cortado en el borde), día 2 cifras a la derecha
    (x 1000–1916), altura de mayúscula ≈ 600–640 px, gris pizarra #666D6E sobre paneles #0A0E12,
    costura vertical x≈960 y horizontal a media letra; el valor cambia cada 1–2 f con desenfoque
    vertical de rodillo y fantasma del valor anterior; acelera al final. Negativo de 1 f: accent.
    Para tu fecha: valores ["ENE 03", …] (uno por cuadro; el último se queda), condensa .5 (ancho de la letra: .4 si el mes se
    corta en la orilla) y hueco [790, 1090]: orilla derecha del mes e izquierda del día sobre 1920; ahí cae el subtítulo."""
    W, H = R.W, R.H
    u = W / 1920
    valores, cond, (xm, xd) = s.get("valores", FLAP_VALUES), s.get("condensa", .5), s.get("hueco", [790, 1090])
    if PE.fmt(W, H) != "h":
        return _flap_vertical(R, s, i, k)
    f = np.full((H, W, 3), _hx("#010407"), np.uint8)
    cv2.rectangle(f, (0, int(90 * u)), (int(930 * u), int(1000 * u)), tuple(int(v) for v in _hx("#0b1014")), -1)
    cv2.rectangle(f, (int(990 * u), int(90 * u)), (W, int(1000 * u)), tuple(int(v) for v in _hx("#0b1014")), -1)
    cv2.rectangle(f, (int(955 * u), int(20 * u)), (int(963 * u), int(60 * u)), (120, 124, 126), -1)   # marca de bisagra
    ii = min(i, len(valores) - 1)
    val = valores[ii]
    prev = valores[ii - 1] if ii > 0 and i == ii else val
    lay = np.zeros((H, W), np.float32)

    def put(text, x_right=None, x_left=None, alpha=1.0, dy=0):
        g = _flap_glyphs(text, W, H, cond).astype(np.float32) / 255 * alpha
        gh, gw = g.shape
        y0 = int(540 * u - gh / 2) + dy
        x0 = int(x_right - gw) if x_right is not None else int(x_left)
        xa, xb = max(x0, 0), min(x0 + gw, W)
        ya, yb = max(y0, 0), min(y0 + gh, H)
        lay[ya:yb, xa:xb] = np.maximum(lay[ya:yb, xa:xb], g[ya - y0:yb - y0, xa - x0:xb - x0])

    mon, day = val.split(); pmon, pday = prev.split()
    ch_m, ch_d = mon != pmon, day != pday
    if ch_m: put(pmon, x_right=xm * u, alpha=.35, dy=int(-60 * u))
    if ch_d: put(pday, x_left=xd * u, alpha=.35, dy=int(-60 * u))
    put(mon, x_right=xm * u); put(day, x_left=xd * u)
    # desenfoque vertical (rodillo) solo en la mitad que cambia
    if ch_m:
        lay[:, :int(940 * u)] = PE.dir_blur(lay[:, :int(940 * u)], int(46 * u), 90)
    if ch_d:
        lay[:, int(980 * u):] = PE.dir_blur(lay[:, int(980 * u):], int(46 * u), 90)
    grad = np.linspace(1.15, .8, H, dtype=np.float32)[:, None]
    col = _hx("#666d6e") * .8
    f = np.clip(f.astype(np.float32) * (1 - lay[..., None]) + (lay * grad)[..., None] * col, 0, 255).astype(np.uint8)
    cv2.line(f, (0, int(535 * u)), (W, int(535 * u)), (3, 6, 8), max(int(7 * u), 2))      # costura horizontal
    cv2.line(f, (int(960 * u), 0), (int(960 * u), H), (1, 3, 5), max(int(50 * u), 2))      # costura vertical
    return cv2.GaussianBlur(f, (0, 0), 3.5 * u)


def _flap_vertical(R, s, i, k):
    """bt_flap en vertical/cuadrado: dos paneles apilados (mes arriba, día abajo), letra de ~0.57 W de alto
    centrada en cada panel, costura horizontal a media letra y bisagra entre paneles. Mismo ritmo y rodillo."""
    W, H = R.W, R.H
    u = W / 1080
    f = np.full((H, W, 3), _hx("#010407"), np.uint8)
    gap = int(30 * u)
    pan = [(int(H * .03), H // 2 - gap), (H // 2 + gap, int(H * .97))]
    for a, b in pan:
        cv2.rectangle(f, (int(50 * u), a), (W - int(50 * u), b), tuple(int(v) for v in _hx("#0b1014")), -1)
    valores = s.get("valores", FLAP_VALUES)
    ii = min(i, len(valores) - 1)
    val = valores[ii]
    prev = valores[ii - 1] if ii > 0 and i == ii else val
    lay = np.zeros((H, W), np.float32)

    def put(text, n, alpha=1.0, dy=0):
        g = _flap_glyphs(text, W, H)
        g = PE.fit_w(g, W * .9, (pan[n][1] - pan[n][0]) * .86).astype(np.float32) / 255 * alpha
        gh, gw = g.shape
        y0 = int((pan[n][0] + pan[n][1]) / 2 - gh / 2) + dy
        x0 = int(W / 2 - gw / 2)
        ya, yb = max(y0, 0), min(y0 + gh, H)
        lay[ya:yb, x0:x0 + gw] = np.maximum(lay[ya:yb, x0:x0 + gw], g[ya - y0:yb - y0])

    for n, (cur, old) in enumerate(zip(val.split(), prev.split())):
        if cur != old:
            put(old, n, .35, int(-60 * u))
        put(cur, n)
        if cur != old:                       # rodillo solo en el panel que cambia
            a, b = (0, H // 2) if n == 0 else (H // 2, H)
            lay[a:b] = PE.dir_blur(lay[a:b], int(46 * u), 90)
    grad = np.linspace(1.15, .8, H, dtype=np.float32)[:, None]
    col = _hx("#666d6e") * .8
    f = np.clip(f.astype(np.float32) * (1 - lay[..., None]) + (lay * grad)[..., None] * col, 0, 255).astype(np.uint8)
    for a, b in pan:                         # costura a media letra de cada panel
        cv2.line(f, (0, (a + b) // 2), (W, (a + b) // 2), (3, 6, 8), max(int(7 * u), 2))
    cv2.line(f, (0, H // 2), (W, H // 2), (1, 3, 5), max(gap, 2))
    return cv2.GaussianBlur(f, (0, 0), 3.5 * u)


# ============================================================================ escena 4
def _brand(W, H, text="AI LAB"):
    key = ("brand", W, H, text)
    if key in _C:
        return _C[key]
    u = W / 1920 * (1 if PE.fmt(W, H) == "h" else 1.12)     # vertical: la palabra ocupa ~0.85 W
    px = int(440 * u)
    fnt = ImageFont.truetype(os.path.join(os.path.dirname(PE.__file__), "fonts", "Montserrat-Medium.ttf"), px)
    tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=fnt)
    im = Image.new("L", (W, H), 0)
    bb = fnt.getbbox(text)
    ImageDraw.Draw(im).text((W / 2 - tw / 2 - bb[0] + 20 * u, H * 520 / 1080 - (bb[1] + bb[3]) / 2), text, font=fnt, fill=255)
    mask = np.asarray(im).copy()
    n, lab, stats, _ = cv2.connectedComponentsWithStats((mask > 127).astype(np.uint8))
    letters = sorted(range(1, n), key=lambda j: stats[j, 0])
    cnts = []
    for j in letters:
        m = (lab == j).astype(np.uint8) * 255
        c, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cnts.append((stats[j, 0], m, c))
    rnd = random.Random(5)
    dots = []
    for li, (x0, m, cs) in enumerate(cnts):
        for c in cs:
            c = c[:, 0, :]
            step = int(185 * u * (1 if PE.fmt(W, H) == "h" else .8))
            for q in range(rnd.randint(0, step), len(c), step):
                x, y = c[q]
                dvec = c[(q + 7) % len(c)] - c[q]
                nv = dvec / (np.linalg.norm(dvec) + 1e-6)
                appear = min(int(x / W * 7 + rnd.random() * 2.5) - 1, 6)
                dots.append((float(x), float(y), nv, appear, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random() < .7))
    _C[key] = (mask, cnts, dots)
    return _C[key]


def bt_marca_puntos(R, s, i, k):
    """Palabra de marca construida con puntos (orig. 7.375–8.042 s, f177–193, 17 f). Marca: "AI LAB".
    Medido: negro puro; f0–4 puntos naranjas #B05506 (Ø≈14 px, muchos en pares) sueltos en la zona de las
    letras, de izq. a der.; f5 contorno fino doble (1.5 px #9A9AA8) de la primera letra; f6–10 el resto
    izq.→der.; f11–14 relleno #C3C2C1 izq.→der.; puntos encima; f15–16 barrido horizontal ~150 px con
    estelas naranjas y ampliación ~1.25. Ancho de la palabra ≈ 1450 px, centro y≈520."""
    W, H = R.W, R.H
    u = W / 1920 * (1 if PE.fmt(W, H) == "h" else 1.6)      # vertical: puntos y trazos legibles
    mask, cnts, dots = _brand(W, H)
    f = np.zeros((H, W, 3), np.uint8)
    nL = len(cnts)
    for li, (x0, m, cs) in enumerate(cnts):
        if i >= 11 + li * 3.5 / max(nL - 1, 1):
            f[m > 127] = _hx("#c3c2c1").astype(np.uint8)
        if i >= 5 + li * 5 / max(nL - 1, 1):
            cv2.drawContours(f, cs, -1, tuple(int(v) for v in _hx("#9a9aa8")), max(int(2 * u), 1), cv2.LINE_AA)
    dl = np.zeros_like(f)
    rad = max(int((17 if i < 11 else 11) * u), 2)   # los puntos se achican cuando entra el relleno
    for (x, y, nv, ap, jx, jy, pair) in dots:
        if i < ap:
            continue
        sett = max(0.0, 1 - (i - ap) / 3)
        px_, py_ = x + jx * 30 * u * sett, y + jy * 30 * u * sett
        cv2.circle(dl, (int(px_), int(py_)), rad, tuple(int(v) for v in _hx("#b05506")), -1, cv2.LINE_AA)
        if pair:
            cv2.circle(dl, (int(px_ + nv[0] * 34 * u), int(py_ + nv[1] * 34 * u)), rad, tuple(int(v) for v in _hx("#b05506")), -1, cv2.LINE_AA)
    a = (dl.max(2) > 0)[..., None]
    f = np.where(a, dl, f)
    if i >= 15:                                           # salida: barrido horizontal 2 f
        q = i - 14
        sc = (1.09, 1.35)[q - 1]
        M = np.float32([[sc, 0, (1 - sc) * W / 2], [0, sc, (1 - sc) * H / 2]])
        f = cv2.warpAffine(f, M, (W, H))
        f = PE.dir_blur(f, int((45, 120)[q - 1] * u), 0)
        tr = PE.dir_blur(cv2.warpAffine(dl, M, (W, H)), int(150 * u * q), 0)
        f = cv2.add(f, cv2.convertScaleAbs(tr, alpha=.8))
    return f


# ============================================================================ escena 5
def _marble(n, seed=3):
    nz = _noise(n, n, seed, (16, 32, 64, 128), (.4, .3, .2, .1))
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    v = np.abs(np.sin((xx * 6 + yy * 3 + nz * 5.5) * math.pi))
    veins = np.clip(1 - v / .12, 0, 1) ** 1.5
    base = _hx("#c49080")[None, None] * (0.85 + .3 * nz[..., None])
    out = base * (1 - veins[..., None] * .85) + veins[..., None] * _hx("#2a1c1c") * .85
    return np.clip(out, 0, 255).astype(np.uint8)


def _symbol(D):
    """Símbolo propio de AI LAB: tres anillos entrelazados (tipo Venn) + triángulo central,
    con textura de mármol y canto oscuro (extrusión falsa). Devuelve BGRA de D×D."""
    key = ("sym", D)
    if key in _C:
        return _C[key]
    m = np.zeros((D, D), np.uint8)
    c = D / 2
    R0, d0, th = D * .26, D * .19, int(D * .07)
    for a in (90, 210, 330):
        x, y = c + d0 * math.cos(math.radians(a)), c - d0 * math.sin(math.radians(a))
        cv2.circle(m, (int(x), int(y)), int(R0), 255, th, cv2.LINE_AA)
    tri = np.array([[c + D * .085 * math.cos(math.radians(a)), c - D * .085 * math.sin(math.radians(a))] for a in (90, 210, 330)], np.int32)
    cv2.polylines(m, [tri], True, 255, int(th * .55), cv2.LINE_AA)
    mar = _marble(D)
    off = int(D * .03)
    edge = np.roll(m, (off, off), (0, 1))
    rgba = np.zeros((D, D, 4), np.uint8)
    rgba[..., :3] = np.where((m > 0)[..., None], mar, _hx("#141418").astype(np.uint8))
    # sombreado interno (bisel)
    inner = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8), iterations=int(D * .006) + 1), (0, 0), D * .004)
    rgba[..., :3] = (rgba[..., :3].astype(np.float32) * (0.55 + .45 * inner[..., None] / 255)).astype(np.uint8)
    rgba[..., 3] = np.maximum(m, edge)
    _C[key] = rgba
    return rgba


def _waves(n=2400):
    """Olas vistas desde el aire: azul petróleo con espuma blanca filamentosa (#001723 / #657274 / #C2C5C4)."""
    if ("waves", n) in _C:
        return _C[("waves", n)]
    a = _noise(n, n, 21, (24, 60, 150, 400), (.15, .25, .3, .3))
    b = _noise(n, n, 22, (6, 12, 30), (.4, .35, .25))
    foam = np.clip((np.abs(np.sin(a * 14)) < .22) * (b > .4) * 1.0 + np.clip((a - .5) * 2.5, 0, 1) * (.5 + b), 0, 1).astype(np.float32)
    foam = cv2.GaussianBlur(foam, (0, 0), 1.5)
    deep = _hx("#001723")[None, None] + a[..., None] * (_hx("#0c5868") - _hx("#001723"))
    out = deep * (1 - foam[..., None]) + foam[..., None] * _hx("#c2c5c4")
    out = np.clip(out, 0, 255).astype(np.uint8)
    _C[("waves", n)] = out
    return out


SYM_F = [0, 1, 5, 10, 14, 20, 26]
SYM_D = [1230, 1050, 870, 840, 795, 720, 700]   # diámetro medido (px) por cuadro local


def _sym_angle(i):
    """Velocidad angular en campana (pico ~74°/f en el cuadro 10). Devuelve (ángulo acumulado, giro de este cuadro)."""
    v = lambda j: 4 + 70 * math.sin(math.pi * min(max(j, 0), 20) / 20) ** 2
    ang = sum(v(j) for j in range(int(i)))
    return ang, v(i)


def bt_simbolo(R, s, i, k):
    """Símbolo con textura de piedra que GIRA (orig. 8.083–8.917 s, f194–214, 21 f).
    Medido: diámetro 1230 (f0) → 1050 (f1) → 870 (f5) → 840 (f10, anillos concéntricos por el
    desenfoque) → 795 (f14) → 720 (f20); giro con velocidad en campana >8°/f (pico ~74°/f) y
    desenfoque rotacional igual al giro del cuadro; las olas giran con él. Sombras #001723,
    medios #657274, altas #C2C5C4, relleno #C49080."""
    W, H = R.W, R.H
    u = W / 1920
    if PE.fmt(W, H) != "h":                  # vertical: el símbolo se mide sobre el ancho (asienta en 0.65 W)
        u = W / 1080
    ang, dang = _sym_angle(i)
    D = _interp(i, SYM_F, SYM_D) * u
    wv = _waves()
    n = wv.shape[0]
    bs = 1.35 * (D / (1230 * u)) ** .5 * max(W, H * 16 / 9) / n * 1.6
    M = cv2.getRotationMatrix2D((n / 2 + i * 6, n / 2), ang, bs)
    M[0, 2] += W / 2 - n / 2; M[1, 2] += H / 2 - n / 2
    f = cv2.warpAffine(wv, M, (W, H), borderMode=cv2.BORDER_REFLECT_101)
    sym = _symbol(1400)
    Ms = cv2.getRotationMatrix2D((700, 700), ang * 1.0, D / 1400 * 1.25)
    Ms[0, 2] += W / 2 - 700; Ms[1, 2] += H / 2 - 700
    sw = cv2.warpAffine(sym, Ms, (W, H), flags=cv2.INTER_LINEAR)
    a = sw[..., 3:4].astype(np.float32) / 255
    f = (f.astype(np.float32) * (1 - a) + sw[..., :3].astype(np.float32) * a).astype(np.uint8)
    nb = int(min(max(dang / 2.5, 8), 32))
    f = PE.rot_blur(f, dang * .9, nb)
    if s.get("xfade_out") and i == s["dur"] - 1:        # disolvencia de 2 f: 1.er cuadro (60 % simulación)
        f = cv2.addWeighted(f, .4, bt_fluido(R, {"dur": 16}, -1, k), .6, 0)
    return f


# ============================================================================ escena 6
def _gyre_vel(w, h, t):
    """Velocidad de la doble giro dependiente del tiempo (dominio [0,2]x[0,1]) + remolinos pequeños."""
    key = ("grid", w, h)
    if key not in _C:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _C[key] = (xx, yy)
    xx, yy = _C[key]
    X, Y = xx / w * 2, 1 - yy / h
    A, eps, om = .25, .25, 2 * math.pi / 10
    a_, b_ = eps * math.sin(om * t), 1 - 2 * eps * math.sin(om * t)
    fx = a_ * X * X + b_ * X
    dfx = 2 * a_ * X + b_
    u = -math.pi * A * np.sin(math.pi * fx) * np.cos(math.pi * Y)
    v = math.pi * A * np.cos(math.pi * fx) * np.sin(math.pi * Y) * dfx
    u = u + .10 * np.sin(3 * math.pi * Y + .7 * t) * np.cos(4 * math.pi * X - .4 * t) + .04 * np.sin(9 * math.pi * Y + 1.3 * t)
    v = v + .10 * np.sin(4 * math.pi * X + .5 * t) * np.cos(3 * math.pi * Y) + .04 * np.cos(8 * math.pi * X - 1.1 * t)
    return xx, yy, u, v


def _fluid_map(step):
    """Mapa de flujo (de dónde viene cada píxel) tras `step` pasos. Se componen MAPAS de coordenadas
    (funciones suaves) en vez de advectar el tinte: así los filamentos quedan nítidos sin difusión.
    Caché incremental: el render secuencial avanza 1 paso por cuadro."""
    w, h = 480, 240
    cands = [kk for kk in _C if isinstance(kk, tuple) and kk[0] == "fm" and kk[1] <= step]
    if cands:
        best = max(cands, key=lambda kk: kk[1]); (mx, my), s0 = _C[best], best[1]
    else:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); mx, my, s0 = xx, yy, 0
    dt = .3
    for st in range(s0, step):
        xx, yy, u, v = _gyre_vel(w, h, st * dt)
        dx = (xx - u * dt * w / 2).astype(np.float32); dy = (yy + v * dt * h).astype(np.float32)
        mx = cv2.remap(mx, dx, dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        my = cv2.remap(my, dx, dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    _C[("fm", step)] = (mx, my)
    for kk in [kk for kk in _C if isinstance(kk, tuple) and kk[0] == "fm" and kk[1] < step - 2]:
        _C.pop(kk)
    return mx / w, my / h


def _fluid_dye(step, ow, oh):
    """Tinte en la resolución de salida: rayas finas evaluadas en el origen de cada píxel."""
    mx, my = _fluid_map(step)
    mx = cv2.resize(mx, (ow, oh), interpolation=cv2.INTER_CUBIC); my = cv2.resize(my, (ow, oh), interpolation=cv2.INTER_CUBIC)
    a = np.sin(my * 2 * math.pi * 16 + 2.0 * np.sin(mx * 2 * math.pi * 3))
    b = np.sin(mx * 2 * math.pi * 22 + 2.5 * np.sin(my * 9))
    blob = (np.cos(2 * math.pi * 1.5 * mx + 1) * np.cos(2 * math.pi * my) + .25 * np.sin(2 * math.pi * 4 * mx)) > -.15
    d = (np.clip((a + .1) * 2.5, 0, 1) * .9 + np.clip((b - .6) * 3, 0, 1) * .5) * blob
    jet = (np.abs(my - .5) < .035) & (mx < .03)          # chorro de entrada a la izquierda
    d = np.where(jet, (np.sin(my * 2 * math.pi * 90) > 0) * 1.0, d)
    return np.clip(d, 0, 1).astype(np.float32)


def bt_fluido(R, s, i, k):
    """Ventana de simulación de fluidos (orig. 8.958–9.625 s, f215–230, 16 f).
    Medido: gris claro #CACFD1, remolinos cian (#1F86B0 con bordes #095874), área de trazado
    x 150–1890, y 45–975 con ejes y números diminutos, encabezado "FPS / Frame / Particles"
    centrado en y≈36. Entra con disolvencia de 2 f (tin fade) y su último cuadro va en negativo
    solo del material (s["inv_tail"]=1; el subtítulo queda blanco)."""
    W, H = R.W, R.H
    u = W / 1920
    x0, y0, x1, y1 = int(150 * u), int(45 * u), int(1890 * u), int(975 * u)
    vert = PE.fmt(W, H) != "h"
    if vert:                                 # vertical: la ventana llena el cuadro y la simulación va girada 90°
        u = W / 1080 * 1.5
        x0, y0, x1, y1 = int(.1 * W), int(.07 * H), int(.95 * W), int(.9 * H)
    f = np.full((H, W, 3), _hx("#cacfd1"), np.uint8)
    d = np.rot90(_fluid_dye(28 + max(i, 0), y1 - y0, x1 - x0)).copy() if vert else _fluid_dye(28 + max(i, 0), x1 - x0, y1 - y0)
    d = cv2.GaussianBlur(d, (0, 0), 1.3 * u)
    edge = np.clip(cv2.Laplacian(d, cv2.CV_32F, ksize=3) * -1.5, 0, 1)
    bg = _hx("#d3d7d9")[None, None]
    mid = _hx("#2a8cb4")[None, None]
    dk = _hx("#095874")[None, None]
    roi = bg * (1 - d[..., None] * .92) + mid * d[..., None] * .92
    roi = roi * (1 - edge[..., None]) + dk * edge[..., None]
    f[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)
    cv2.rectangle(f, (x0, y0), (x1, y1), (110, 112, 114), 1)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); dr = ImageDraw.Draw(im)
    fn = ImageFont.truetype(MONO, max(int(13 * u), 8))
    for q in range(0, 6):
        yy = y0 + (y1 - y0) * q / 5
        dr.text((x0 - 34 * u, yy - 6 * u), f"{100 - q * 20}", font=fn, fill=(110, 114, 118))
    for q in range(0, 8):
        xx = x0 + (x1 - x0) * q / 7
        dr.text((xx - 8 * u, y1 + 8 * u), f"{q * 50}", font=fn, fill=(110, 114, 118))
    hdr = f"FPS: {2.1 + .03 * (i % 5):.3f}   Frame: {27790 + i * 5}   Particles: 1505332"
    tw = dr.textlength(hdr, font=fn)
    dr.text((W / 2 - tw / 2, 30 * u if not vert else y0 - 30 * u), hdr, font=fn, fill=(80, 84, 88))
    f = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if s.get("xfade_in") and i == 0:                       # disolvencia de 2 f: 2.º cuadro (85 % simulación)
        f = cv2.addWeighted(f, .85, bt_simbolo(R, {"dur": 21}, 21, k), .15, 0)
    if s.get("inv_tail") and i >= s["dur"] - s["inv_tail"]:
        f = cv2.bitwise_not(cv2.convertScaleAbs(f, alpha=1.0))
        # el original invierte DESPUÉS del grado teal: el cian queda naranja #C87A30 sobre casi negro
    return f


SHOTS = {"bt_tarjetas": bt_tarjetas, "bt_codigo": bt_codigo, "bt_flap": bt_flap,
         "bt_marca_puntos": bt_marca_puntos, "bt_simbolo": bt_simbolo, "bt_fluido": bt_fluido}
GFX, TRANS, POST = {}, {}, {}
