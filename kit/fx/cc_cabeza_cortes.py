"""cc_cabeza_cortes: montaje «cabeza parlante con cortes de apoyo» (video-ensayo, ref. DbDyLzSRqMI).

Escenas (SHOTS):
  cc_cabeza          persona a cámara: fondo desenfocado por máscara MediaPipe, tono cálido, empuje seco (s)
  cc_negativo_numero fondo = pintura en negativo azul marino; número gigante relleno con la pintura en positivo
  cc_papel           papel arrugado + capas (grabados, mapa rasgado, pila de páginas) + pines que aparecen
  cc_articulo        página web dibujada por código (artículo, imagen, desenfoque de bordes); modo "resaltado"
  cc_chat            ventanas de chat de los 2000 dibujadas por código, con texto que se va escribiendo
  cc_alambre         mano de alambre 3D tocando una mano pintada, cuadro girado sobre negro
Gráficos (GFX):
  cc_texto     subtítulo de 1–3 palabras por elemento, con posición, tamaño, color, cursiva y "detras" (máscara)
  cc_libros    libros abiertos que aparecen en montón o suben en chorro
  cc_flecha    flecha roja dibujada a mano
  cc_telefono  celular sostenido que sale por la derecha mostrando un video
Efectos por plano (POST):
  cc_etalon    etalonaje del plano (exposición, temperatura, contraste, tinte partido, caída de luz) para igualar clips
Todo en uint8 + OpenCV. PE lo inyecta el cargador.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PE = globals().get("PE")

_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(_KIT, "fonts")
_MODELS_HERE = os.path.join(os.path.dirname(_KIT), "models")
MODELS = os.environ.get("CC_MODELS") or next((p for p in (_MODELS_HERE, os.path.join(_KIT, "models"), "/home/claude/tools/models")
                                              if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), _MODELS_HERE)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

# ----------------------------------------------------------------------------- formato
# El estilo se midió en 4:3 (1440×1080); ese camino no cambia. En 16:9, 1:1 y 9:16:
def _nativo(W, H):
    return abs(W / float(H) - 4 / 3) < .01

def _vert(W, H):
    return W / float(H) < .9

def _ref(W, H, g=None):
    """Lado de referencia de los tamaños de texto y adornos: el alto; en vertical 1.15 × ancho (misma lectura).
    Los GFX solo se adaptan si el gráfico trae "adapta": true (lo ponen los EDL de otro formato de build_edl.py):
    sin esa clave todo mide fracción del alto, como siempre, para no mover EDL ya calibrados a mano."""
    if g is not None and not g.get("adapta"):
        return H
    return min(W, H) * 1.15 if _vert(W, H) else H

# ----------------------------------------------------------------------------- utilidades
_IMG = {}
def _img(R, path):
    p = PE.media(path)
    p = p if os.path.isabs(p) else os.path.join(R.base, p)
    if p not in _IMG:
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None:
            raise FileNotFoundError(p)
        _IMG[p] = im
    return _IMG[p]

def _crop(im, c):
    if not c:
        return im
    h, w = im.shape[:2]
    return im[int(c[1] * h):max(int(c[3] * h), int(c[1] * h) + 2), int(c[0] * w):max(int(c[2] * w), int(c[0] * w) + 2)]

def _cover(im, W, H, s=1.0, ox=0.0, oy=0.0, rz=0.0, border=cv2.BORDER_REFLECT_101, fit="cover"):
    """Encaja im en W×H (cover o contain) con zoom s, desplazamiento (fracción del cuadro) y giro rz (grados)."""
    h, w = im.shape[:2]
    k = (max(W / w, H / h) if fit == "cover" else min(W / w, H / h)) * s
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rz, k)
    M[0, 2] += W / 2 - w / 2 + ox * W
    M[1, 2] += H / 2 - h / 2 + oy * H
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border, borderValue=(0, 0, 0))

def _lut(stops):
    return PE.build_lut([[a, b] for a, b in stops]) if hasattr(PE, "build_lut") else None

_LUTS = {}
def _tone(gray, stops):
    key = str(stops)
    if key not in _LUTS:
        xs = np.array([a for a, _ in stops], np.float32)
        cols = np.array([PE.hex2bgr(c) for _, c in stops], np.float32)
        t = np.arange(256, dtype=np.float32) / 255
        _LUTS[key] = np.stack([np.interp(t, xs, cols[:, j]) for j in range(3)], 1).astype(np.uint8)
    L = _LUTS[key]
    return cv2.merge([cv2.LUT(gray, L[:, j].copy()) for j in range(3)])

def _ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def _alpha_paste(dst, rgba, x0, y0, mask_out=None):
    """Pega BGRA en (x0,y0) esquina sup-izq; mask_out (H×W uint8, 255 = tapa) recorta el texto detrás de la persona."""
    H, W = dst.shape[:2]
    h, w = rgba.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    xa, ya = max(0, x0), max(0, y0)
    if x1 <= xa or y1 <= ya:
        return
    src = rgba[sy:sy + y1 - ya, sx:sx + x1 - xa]
    a = src[..., 3].astype(np.uint16)
    if mask_out is not None:
        a = (a * (255 - mask_out[ya:y1, xa:x1].astype(np.uint16))) // 255
    a3 = cv2.merge([a, a, a])
    roi = dst[ya:y1, xa:x1].astype(np.uint16)
    dst[ya:y1, xa:x1] = ((roi * (255 - a3) + src[..., :3].astype(np.uint16) * a3) // 255).astype(np.uint8)

# ----------------------------------------------------------------------------- papel arrugado
_PAPER = {}
def papel(W, H, seed=7, color="#d7d4dc", arruga=1.0):
    key = (W, H, seed, color, arruga)
    if key in _PAPER:
        return _PAPER[key]
    rng = np.random.default_rng(seed)
    h = np.zeros((H // 4, W // 4), np.float32)
    for sc, amp in ((6, 1.0), (14, .55), (36, .25)):        # pliegues: ruido a varias escalas
        n = rng.normal(0, 1, (sc, int(sc * W / H) + 1)).astype(np.float32)
        h += amp * cv2.resize(n, (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
    # arrugas: crestas abs() del ruido medio
    n = rng.normal(0, 1, (22, int(22 * W / H) + 1)).astype(np.float32)
    h += .9 * np.abs(cv2.resize(n, (W // 4, H // 4), interpolation=cv2.INTER_CUBIC))
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)
    shade = (gx * .55 + gy * .8)
    shade = shade / (np.abs(shade).max() + 1e-6)
    shade = cv2.resize(shade, (W, H), interpolation=cv2.INTER_CUBIC)
    base = np.array(PE.hex2bgr(color), np.float32)
    img = base[None, None, :] + shade[..., None] * 18 * arruga
    fib = rng.normal(0, 2.2, (H, W)).astype(np.float32)
    img += cv2.GaussianBlur(fib, (0, 0), .8)[..., None]
    out = np.clip(img, 0, 255).astype(np.uint8)
    _PAPER[key] = out
    return out

def _torn_mask(w, h, seed, amp=.018):
    """Máscara de bordes rasgados (mapa antiguo)."""
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.uint8)
    n = 60
    pts = []
    for side in range(4):
        for j in range(n):
            t = j / n
            e = rng.normal(0, amp) * min(w, h)
            if side == 0: pts.append((t * w, abs(e)))
            elif side == 1: pts.append((w - abs(e), t * h))
            elif side == 2: pts.append(((1 - t) * w, h - abs(e)))
            else: pts.append((abs(e), (1 - t) * h))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    return m

# ----------------------------------------------------------------------------- máscara de persona (MediaPipe)
_SEG = {}
def _segmenter():
    if "s" not in _SEG:
        mp_ = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(mp_):
            os.makedirs(MODELS, exist_ok=True)
            import urllib.request
            urllib.request.urlretrieve(SEG_URL, mp_)
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=mp_), output_confidence_masks=True)
        _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(opt))
    return _SEG["s"]

_MASKC = {}
def persona(frame, key=None):
    """Máscara uint8 (255 = persona) del cuadro BGR."""
    if key is not None and key in _MASKC:
        return _MASKC[key]
    mp, seg = _segmenter()
    H, W = frame.shape[:2]
    sm = cv2.resize(frame, (512, int(512 * H / W)), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(sm, cv2.COLOR_BGR2RGB)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
    c = res.confidence_masks[0].numpy_view()
    c = np.squeeze(c).astype(np.float32)
    m = np.clip((c - .35) / .3, 0, 1)
    m = cv2.resize((m * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 2)
    if key is not None:
        if len(_MASKC) > 400:
            _MASKC.clear()
        _MASKC[key] = m
    return m

# ----------------------------------------------------------------------------- texto
def _font(kind, px):
    if kind == "script":
        return ImageFont.truetype(os.path.join(FONTS, "GreatVibes-Regular.ttf"), px)
    if kind.startswith("montserrat"):        # versión AI Lab School: "montserrat" (ExtraBold) o "montserrat-Black", etc.
        w_ = kind.split("-")[1] if "-" in kind else "ExtraBold"
        return ImageFont.truetype(os.path.join(FONTS, f"Montserrat-{w_}.ttf"), px)
    if kind in ("serif", "serif_bold"):
        return ImageFont.truetype(os.path.join(FONTS, "PTSerif-Bold.ttf" if kind == "serif_bold" else "PTSerif-Regular.ttf"), px)
    f = ImageFont.truetype(os.path.join(FONTS, "Inter-var.ttf"), px)
    wt = {"bold": 700, "black": 800, "semibold": 600, "medium": 500, "regular": 400}.get(kind, 700)
    f.set_variation_by_axes([32 if px >= 32 else 14, wt])
    return f

_TX = {}
def texto_rgba(t, px, kind="bold", color="#ffffff", tracking=-0.045, shadow=0.05, shadow_a=0.55):
    key = (t, px, kind, color, tracking, shadow, shadow_a)
    if key in _TX:
        return _TX[key]
    f = _font(kind, px)
    tr = tracking * px if kind not in ("script", "serif", "serif_bold") else 0
    if kind.startswith("montserrat"):
        tr = max(tr, -0.02 * px)
    xs, x = [], 0.0
    for ch in t:
        xs.append(x); x += f.getlength(ch) + tr
    asc, desc = f.getmetrics()
    pad = int(px * (shadow * 3 + .25)) + 4
    im = Image.new("L", (int(x - tr) + 2 * pad + 4, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(t, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    out = np.zeros(a.shape + (4,), np.float32)
    if shadow > 0:
        sh = np.asarray(im.filter(ImageFilter.GaussianBlur(shadow * px)), np.float32) / 255
        out[..., 3] = np.clip(sh * shadow_a * 1.6, 0, shadow_a)
    col = np.array(PE.hex2bgr(color), np.float32)
    out[..., :3] = col * a[..., None]
    out[..., 3] = out[..., 3] * (1 - a) + a
    res = np.zeros(a.shape + (4,), np.uint8)
    res[..., :3] = np.clip(out[..., :3], 0, 255).astype(np.uint8)
    res[..., 3] = np.clip(out[..., 3] * 255, 0, 255).astype(np.uint8)
    _TX[key] = res
    return res

def g_texto(frame, g, lf, W, H, seed, R):
    """items: [{t, at, until, x, y, size, kind(bold|script|black|serif), color, anchor(c|l|r), rot(0|90|-90),
    detras(bool)}]. Cada elemento aparece seco en 'at' (cuadro local) y se va en 'until'."""
    mask = None
    for it in g.get("items", []):
        if not (it.get("at", 0) <= lf < it.get("until", 10 ** 6)):
            continue
        px = max(8, int(it.get("size", g.get("size", .068)) * _ref(W, H, g)))
        rg = texto_rgba(it["t"], px, it.get("kind", g.get("kind", "bold")), it.get("color", g.get("color", "#ffffff")),
                        it.get("tracking", g.get("tracking", -0.045)), it.get("shadow", g.get("shadow", .05)),
                        it.get("shadow_a", g.get("shadow_a", .55)))
        rot = it.get("rot", 0)
        if rot == 90:
            rg = cv2.rotate(rg, cv2.ROTATE_90_CLOCKWISE)
        elif rot == -90:
            rg = cv2.rotate(rg, cv2.ROTATE_90_COUNTERCLOCKWISE)
        sc = it.get("pop")       # [escala inicial, cuadros]
        if sc and lf - it.get("at", 0) < sc[1]:
            q = _ease((lf - it.get("at", 0) + 1) / sc[1])
            k_ = sc[0] + (1 - sc[0]) * q
            rg = cv2.resize(rg, None, fx=k_, fy=k_, interpolation=cv2.INTER_LINEAR)
        adapta = g.get("adapta") and not _nativo(W, H)
        if adapta:                               # nunca más ancho ni más alto que el cuadro
            rg = PE.fit_w(rg, W * .94, H * .8)
        h, w = rg.shape[:2]
        cx, cy = it.get("x", .5) * W, it.get("y", .72) * H
        an = it.get("anchor", "c")
        x0 = cx - w / 2 if an == "c" else (cx if an == "l" else cx - w)
        if adapta and not it.get("libre"):       # y completo dentro del cuadro
            x0 = min(max(x0, W * .02), W * .98 - w)
        mo = None
        if it.get("detras"):
            if mask is None:
                mask = getattr(R, "_cc_mask", None)
                if mask is None or mask.shape[:2] != (H, W):
                    mask = persona(frame)
            mo = mask
        _alpha_paste(frame, rg, x0, cy - h / 2, mo)

# ----------------------------------------------------------------------------- libros que vuelan
_BOOK = {}
def libro_rgba(px, seed=0):
    """Libro abierto en 3/4 con páginas arqueadas en abanico (tono pergamino), dibujado por código."""
    key = (px, seed % 4)
    if key in _BOOK:
        return _BOOK[key]
    w, h = int(px * 1.3), px
    S = 4
    W_, H_ = w * S, h * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sp = W_ * (.5 + (seed % 4 - 1.5) * .03)
    def curva(x0, y0, x1, y1, bulge, n=16):
        return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - bulge * math.sin(math.pi * t)) for t in (j / n for j in range(n + 1))]
    # tapa (debajo)
    d.polygon([(W_ * .03, H_ * .55), (sp, H_ * .80), (W_ * .97, H_ * .55), (W_ * .97, H_ * .62), (sp, H_ * .97), (W_ * .03, H_ * .62)], fill=(96, 62, 34, 255))
    # canto de las hojas (bloque)
    d.polygon([(W_ * .06, H_ * .50), (sp, H_ * .74), (W_ * .94, H_ * .50), (W_ * .94, H_ * .58), (sp, H_ * .90), (W_ * .06, H_ * .58)], fill=(205, 178, 128, 255))
    for side in (-1, 1):
        xo = sp + side * W_ * .44
        for j in range(5):                      # hojas en abanico, de atrás hacia delante
            lift = (4 - j) * H_ * .045
            top = curva(sp, H_ * .40 - lift * .4, xo, H_ * .16 + lift * .2, H_ * (.10 + j * .012))
            bot = curva(xo, H_ * .50 + j * H_ * .01, sp, H_ * .74, -H_ * .02)
            col = (int(238 - j * 7), int(220 - j * 8), int(176 - j * 9), 255)
            d.polygon(top + bot, fill=col, outline=(150, 120, 80, 255))
        for j in range(4):                      # renglones
            t0 = .18 + j * .17
            y0 = H_ * (.40 + t0 * .25)
            d.line(curva(sp + side * W_ * .05, y0, xo - side * W_ * .05, y0 - H_ * .16, H_ * .06, 8), fill=(160, 130, 90, 170), width=S)
    d.line([(sp, H_ * .40), (sp, H_ * .76)], fill=(120, 88, 52, 255), width=S * 2)
    im = im.resize((w, h), Image.LANCZOS)
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGBA2BGRA)
    _BOOK[key] = out
    return out

def g_libros(frame, g, lf, W, H, seed, R):
    """modo "monton": aparecen uno a uno en una zona (x0,x1,y0,y1) y flotan; "chorro": suben desde abajo a la derecha.
    n, cada (cuadros entre libros), size (fracción del alto)."""
    rng = np.random.default_rng(g.get("seed", 11))
    n, cada = g.get("n", 12), g.get("cada", 2)
    px = int(g.get("size", .068) * _ref(W, H, g))
    x0, x1, y0, y1 = g.get("zona", [.06, .26, .78, .96])
    modo = g.get("modo", "monton")
    for j in range(n):
        t0 = j * cada
        if lf < t0:
            break
        r = rng.random(6)
        bk = libro_rgba(px, j)
        age = lf - t0
        ang = (r[2] - .5) * 30 + math.sin((lf + j * 7) * .25) * 4
        if modo == "monton":
            cx = (x0 + (x1 - x0) * r[0]) * W
            cy = (y0 + (y1 - y0) * r[1]) * H + math.sin((lf + j * 5) * .3) * H * .004
            k = min(1.0, .4 + age * .3)
        else:
            vy = g.get("vel", .028) * (0.8 + .4 * r[3])
            cx = (x0 + (x1 - x0) * r[0]) * W + math.sin(age * .2 + j) * W * .006
            cy = (y1 + .08 - age * vy) * H
            k = 1.0
        b = bk if k == 1.0 else cv2.resize(bk, None, fx=k, fy=k)
        M = cv2.getRotationMatrix2D((b.shape[1] / 2, b.shape[0] / 2), ang, 1.0)
        b = cv2.warpAffine(b, M, (b.shape[1], b.shape[0]), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        _alpha_paste(frame, b, cx - b.shape[1] / 2, cy - b.shape[0] / 2)

# ----------------------------------------------------------------------------- flecha roja a mano
def g_flecha(frame, g, lf, W, H, seed, R):
    """Arco con punta, color #f00002, grosor ~0.006 del alto. x,y = inicio (abajo), size = ancho del arco."""
    col = PE.hex2bgr(g.get("color", "#f00002"))
    x, y, sz = g.get("x", .3) * W, g.get("y", .5) * H, g.get("size", .07) * W
    th = max(2, int(g.get("grosor", .0065) * _ref(W, H, g)))
    S = 4
    pts = []
    for j in range(24):
        t = j / 23
        px_ = x + sz * t
        py_ = y - sz * .55 * math.sin(math.pi * (.15 + .7 * t)) + sz * .18 * t ** 2
        pts.append((px_ * S, py_ * S))
    rng = np.random.default_rng(g.get("seed", 3))
    pts = [(a + rng.normal(0, S * .6), b + rng.normal(0, S * .6)) for a, b in pts]
    over = np.zeros((H * S // 2, W * S // 2), np.uint8) if False else None
    p = np.array(pts, np.float32) / S
    cv2.polylines(frame, [np.round(p * 8).astype(np.int32)], False, col, th, cv2.LINE_AA, shift=3)
    ex, ey = p[-1]; dx, dy = p[-1] - p[-4]
    a = math.atan2(dy, dx)
    L = sz * .32
    for s_ in (2.5, -2.5):
        hx, hy = ex - L * math.cos(a + s_ * .2), ey - L * math.sin(a + s_ * .2)
        tip = np.array([[ex, ey], [hx, hy]], np.float32)
    head = np.array([[ex + math.cos(a) * th, ey + math.sin(a) * th],
                     [ex - L * math.cos(a - .5), ey - L * math.sin(a - .5)],
                     [ex - L * .55 * math.cos(a), ey - L * .55 * math.sin(a)],
                     [ex - L * math.cos(a + .5), ey - L * math.sin(a + .5)]], np.float32)
    cv2.fillPoly(frame, [np.round(head * 8).astype(np.int32)], col, cv2.LINE_AA, shift=3)

# ----------------------------------------------------------------------------- celular sostenido
def g_telefono(frame, g, lf, W, H, seed, R):
    """Celular inclinado que sale por la derecha. x:[ini,fin] (centro, fracción), y, h (alto del celular), rz, video."""
    dur = g.get("dur", 10)
    q = _ease(lf / max(g.get("frames", dur) - 1, 1))
    xs = g.get("x", [.70, 1.25])
    cx = (xs[0] + (xs[1] - xs[0]) * q) * W
    cy = g.get("y", .55) * H
    ph = int(g.get("h", .62) * H)
    if g.get("adapta") and _vert(W, H):
        ph = min(ph, int(.56 * W / .48))             # en vertical el celular no pasa de ~media pantalla de ancho
    pw = int(ph * .48)
    pad = int(ph * .2)
    cw, ch = pw + 2 * pad, ph + 2 * pad
    can = np.zeros((ch, cw, 4), np.uint8)
    rr = int(pw * .16)
    def rrect(img, x0, y0, x1, y1, r, col):
        cv2.rectangle(img, (x0 + r, y0), (x1 - r, y1), col, -1, cv2.LINE_AA)
        cv2.rectangle(img, (x0, y0 + r), (x1, y1 - r), col, -1, cv2.LINE_AA)
        for (a, b) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(img, (a, b), r, col, -1, cv2.LINE_AA)
    case = PE.hex2bgr(g.get("funda", "#cfdcd4")) + (255,)
    rrect(can, pad, pad, pad + pw, pad + ph, rr, (60, 70, 66, 255))
    rrect(can, pad + 3, pad + 3, pad + pw - 3, pad + ph - 3, rr - 3, case)
    # pantalla con video
    sx0, sy0, sx1, sy1 = pad + int(pw * .07), pad + int(pw * .07), pad + pw - int(pw * .07), pad + ph - int(pw * .07)
    scr = None
    if g.get("video"):
        src = R.source(g["video"]).frame(g.get("in", 0) + lf / R.fps)
        scr = _cover(src, sx1 - sx0, sy1 - sy0)
    else:
        scr = np.full((sy1 - sy0, sx1 - sx0, 3), 30, np.uint8)
    m = np.zeros((ch, cw), np.uint8)
    rrect(m, sx0, sy0, sx1, sy1, rr - 8, 255)
    sub = can[sy0:sy1, sx0:sx1]
    mm = m[sy0:sy1, sx0:sx1] > 0
    sub[mm, :3] = scr[mm]; sub[mm, 3] = 255
    # pulgar y dedos (forma simple, tono piel cálido)
    skin = (96, 132, 196, 255)
    cv2.ellipse(can, (pad + int(pw * .02), pad + int(ph * .62)), (int(pw * .16), int(ph * .09)), 70, 0, 360, skin, -1, cv2.LINE_AA)
    for j in range(3):
        cv2.ellipse(can, (pad + pw + int(pw * .02), pad + int(ph * (.45 + j * .1))), (int(pw * .12), int(ph * .045)), 0, 0, 360, skin, -1, cv2.LINE_AA)
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), g.get("rz", 12), 1.0)
    can = cv2.warpAffine(can, M, (cw, ch), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    # desenfoque de movimiento al salir
    v = abs(xs[1] - xs[0]) * W / max(g.get("frames", dur), 1) * (1 - q) * .35
    if v > 2:
        k = int(v) | 1
        can = cv2.filter2D(can, -1, np.ones((1, k), np.float32) / k)
    _alpha_paste(frame, can, cx - cw / 2, cy - ch / 2)

# ----------------------------------------------------------------------------- escenas
TONO_CALIDO = [[0, "#0d0605"], [.18, "#2a130d"], [.42, "#6b3a28"], [.66, "#b77c5c"], [.85, "#e2b796"], [1, "#f6e2cc"]]
TONO_FONDO = [[0, "#0a0403"], [.3, "#2c140a"], [.55, "#6a3c1e"], [.8, "#b9874f"], [1, "#e9c58e"]]

def s_cabeza(R, s, i, k):
    """Persona a cámara (plano medio). src, in, s (empuje seco: 1.0 normal, 1.12–1.18 empuje), ox, oy,
    blur (desenfoque del fondo, fracción del ancho), tono/tono_fondo (paletas para material en B/N; color:"natural" lo respeta)."""
    W, H = R.W, R.H
    t = s.get("in", 0) + i / R.fps * s.get("speed", 1.0)
    src = R.source(s["src"]).frame(t)
    jit = s.get("pulso", .0015)
    f = _cover(src, W, H, s.get("s", 1.0), s.get("ox", 0) + math.sin(i * .21 + k) * jit, s.get("oy", 0) + math.cos(i * .17 + k) * jit)
    m = persona(f, (s["src"], round(t * R.fps), s.get("s", 1.0), s.get("ox", 0), s.get("oy", 0), i % 2 if jit else 0, W, H))
    R._cc_mask = m
    bl = s.get("blur", .010) * W
    if s.get("color") == "natural":
        fg = f; bg = cv2.GaussianBlur(f, (0, 0), bl) if bl > 0 else f
    else:
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        gray = cv2.createCLAHE(2.0, (8, 8)).apply(gray) if s.get("clahe", True) else gray
        fg = _tone(gray, s.get("tono", TONO_CALIDO))
        gb = cv2.GaussianBlur(gray, (0, 0), bl) if bl > 0 else gray
        bg = _tone(cv2.convertScaleAbs(gb, alpha=s.get("fondo_gain", .85)), s.get("tono_fondo", TONO_FONDO))
    a = cv2.merge([m, m, m]).astype(np.uint16)
    out = ((fg.astype(np.uint16) * a + bg.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)
    return out

def s_negativo_numero(R, s, i, k):
    """Fondo: pintura en negativo virada a azul marino; número gigante relleno con la pintura en positivo.
    img, numero, at (cuadro en que aparece), size (alto de letra), y, planeta (imagen opcional arriba a la derecha)."""
    W, H = R.W, R.H
    p = _crop(_img(R, s["img"]), s.get("crop"))
    sc = s.get("cam_s", [1.0, 1.03])
    zz = sc[0] + (sc[1] - sc[0]) * i / max(s["dur"] - 1, 1)
    pos = _cover(p, W, H, zz)
    neg = 255 - pos
    gneg = cv2.cvtColor(neg, cv2.COLOR_BGR2GRAY)
    navy = _tone(gneg, s.get("tono", [[0, "#04081a"], [.4, "#0f1838"], [.7, "#33447e"], [1, "#b9c3ea"]]))
    bg = cv2.addWeighted(navy, s.get("mezcla", .82), neg, 1 - s.get("mezcla", .82), 0)
    if s.get("planeta"):
        pl = _img(R, s["planeta"])
        pc = _crop(pl, s.get("planeta_crop", [.30, .25, .80, .62]))
        ph = int((min(W, H) if _vert(W, H) else H) * s.get("planeta_h", .55))
        pc = cv2.resize(pc, (int(pc.shape[1] * ph / pc.shape[0]), ph))
        pn = 255 - pc
        x0 = int(W * s.get("planeta_x", .62)); y0 = int(-H * .05)
        roi = bg[max(0, y0):y0 + ph, x0:x0 + pc.shape[1]]
        pn = pn[max(0, -y0):max(0, -y0) + roi.shape[0], :roi.shape[1]]
        lum = cv2.cvtColor(pc[max(0, -y0):max(0, -y0) + roi.shape[0], :roi.shape[1]], cv2.COLOR_BGR2GRAY)
        a = cv2.GaussianBlur(np.clip(lum.astype(np.int16) * 3, 0, 255).astype(np.uint8), (0, 0), 3)
        a3 = cv2.merge([a, a, a]).astype(np.uint16)
        bg[max(0, y0):y0 + ph, x0:x0 + pc.shape[1]] = ((roi.astype(np.uint16) * (255 - a3) + cv2.bitwise_not(pn).astype(np.uint16) * 0 + _tone(255 - lum, [[0, "#0a1030"], [.5, "#5d7ac4"], [1, "#e8eeff"]]).astype(np.uint16) * a3) // 255).astype(np.uint8)
    if i >= s.get("at", 0):
        num = str(s.get("numero", "1956"))
        px = int(s.get("size", .62) * H)
        for _ in range(2):                          # 2.ª vuelta: si no cabe a lo ancho (vertical), se reduce
            f_ = _font(s.get("kind", "black"), px)
            tr = s.get("tracking", -0.06) * px
            xs, x = [], 0.0
            for ch in num:
                xs.append(x); x += f_.getlength(ch) + tr
            tw = x - tr
            if _nativo(W, H) or tw <= W * .96:
                break
            px = int(px * W * .96 / tw)
        asc, desc = f_.getmetrics()
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        bb = f_.getbbox(num[0])
        x0 = (W - tw) / 2
        yc = s.get("y", .52) * H
        ytop = yc - (bb[3] + bb[1]) / 2
        for ch, cx in zip(num, xs):
            d.text((x0 + cx, ytop), ch, font=f_, fill=255)
        m = np.asarray(im)
        sh = cv2.GaussianBlur(m, (0, 0), H * .012)
        sh3 = cv2.merge([sh, sh, sh]).astype(np.uint16) * 6 // 10
        bg = ((bg.astype(np.uint16) * (255 - sh3)) // 255).astype(np.uint8)
        fill = cv2.convertScaleAbs(pos, alpha=s.get("relleno_gain", 1.08), beta=s.get("relleno_beta", 18))
        m3 = cv2.merge([m, m, m]).astype(np.uint16)
        bg = ((bg.astype(np.uint16) * (255 - m3) + fill.astype(np.uint16) * m3) // 255).astype(np.uint8)
    return bg

def _caja(W, H, bw, bh, im=None):
    """Tamaño en px de una caja [w, h] (h None = proporción de la imagen). Fuera del 4:3 nativo la caja conserva la
    proporción que tenía en 4:3: el ancho sin alto se mide sobre alto × 4/3 en horizontal, y con alto se ajusta al
    alto pedido sin pasar de ~1.8 veces su ancho (tope 0.94 del cuadro)."""
    if _nativo(W, H):
        w = max(4, int(bw * W))
        return w, (max(4, int(bh * H)) if bh else max(4, int(w * im.shape[0] / im.shape[1])))
    if not bh:
        w = max(4, int(bw * (W if W < H * 4 / 3 else H * 4 / 3)))
        return w, max(4, int(w * im.shape[0] / im.shape[1]))
    if bw >= .98 and bh >= .98:
        return max(4, int(bw * W)), max(4, int(bh * H))
    asp = (bw * 4 / 3) / bh
    h = bh * H; w = h * asp
    wmax = min(.94, bw * 1.8) * W
    if w > wmax:
        w = wmax; h = w / asp
    return max(4, int(w)), max(4, int(h))

def _layer_paste(dst, im, box, rz=0.0, borde="rect", sombra=.35, mezcla="normal", seed=0):
    """Pega una imagen en caja [cx,cy,w,h] (fracción del cuadro; h=None conserva proporción)."""
    H, W = dst.shape[:2]
    cx, cy, bw, bh = box
    w, h = _caja(W, H, bw, bh, im)
    if bh and not _nativo(W, H) and bw >= .98 and bh >= .98:     # a cuadro completo: se recorta, no se estira
        im = _cover(im, w, h)
    r = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if w < im.shape[1] else cv2.INTER_LINEAR)
    m = _torn_mask(w, h, seed) if borde == "rasgado" else np.full((h, w), 255, np.uint8)
    pad = int(max(w, h) * .12)
    can = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.uint8)
    ma = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    can[pad:pad + h, pad:pad + w] = r; ma[pad:pad + h, pad:pad + w] = m
    M = cv2.getRotationMatrix2D(((w + 2 * pad) / 2, (h + 2 * pad) / 2), rz, 1.0)
    can = cv2.warpAffine(can, M, can.shape[1::-1], flags=cv2.INTER_LINEAR)
    ma = cv2.warpAffine(ma, M, ma.shape[::-1], flags=cv2.INTER_LINEAR)
    x0, y0 = int(cx * W - can.shape[1] / 2), int(cy * H - can.shape[0] / 2)
    def region(a):
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
        return X0, Y0, X1, Y1, a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    if sombra > 0:
        sh = cv2.GaussianBlur(ma, (0, 0), max(2, w * .02))
        off = int(w * .012)
        sh = np.roll(np.roll(sh, off, 0), off, 1)
        X0, Y0, X1, Y1, s_ = region(sh)
        s3 = cv2.merge([s_, s_, s_]).astype(np.uint16) * int(sombra * 255) // 255
        dst[Y0:Y1, X0:X1] = ((dst[Y0:Y1, X0:X1].astype(np.uint16) * (255 - s3)) // 255).astype(np.uint8)
    X0, Y0, X1, Y1, c_ = region(can)
    _, _, _, _, a_ = region(ma)
    if c_.size == 0:
        return
    roi = dst[Y0:Y1, X0:X1].astype(np.uint16)
    if mezcla == "multiplicar":
        c2 = (roi * c_.astype(np.uint16)) // 255
    else:
        c2 = c_.astype(np.uint16)
    a3 = cv2.merge([a_, a_, a_]).astype(np.uint16)
    dst[Y0:Y1, X0:X1] = ((roi * (255 - a3) + c2 * a3) // 255).astype(np.uint8)

def _pin(dst, x, y, sz, seed):
    """Icono de libro cerrado café visto en perspectiva (pines del mapa)."""
    rng = np.random.default_rng(seed)
    ang = rng.uniform(-30, 30)
    w, h = sz, sz * .8
    pts = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], np.float32)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    rot = pts @ np.array([[c, s_], [-s_, c]], np.float32) + [x, y]
    sh = rot + [sz * .12, sz * .14]
    ov = dst.copy()
    cv2.fillPoly(ov, [np.round(sh * 8).astype(np.int32)], (40, 45, 60), cv2.LINE_AA, shift=3)
    cv2.addWeighted(ov, .45, dst, .55, 0, dst)
    cv2.fillPoly(dst, [np.round(rot * 8).astype(np.int32)], (38, 52, 86), cv2.LINE_AA, shift=3)
    inner = (rot - [x, y]) * .72 + [x, y]
    cv2.fillPoly(dst, [np.round(inner * 8).astype(np.int32)], (52, 72, 112), cv2.LINE_AA, shift=3)

def s_papel(R, s, i, k):
    """Papel arrugado + capas. capas: [{img, crop, box:[cx,cy,w,h|null], rz, at, borde(rect|rasgado), sombra, mezcla,
    pasos:[[cuadro, box],...] (reencuadres secos)}]; pines: [{x,y,at}]; cam_s: [a,b] empuje lento de todo el cuadro."""
    W, H = R.W, R.H
    f = papel(W, H, s.get("seed_papel", 7), s.get("papel", "#d7d4dc"), s.get("arruga", 1.0)).copy()
    for j, c in enumerate(s.get("capas", [])):
        if i < c.get("at", 0):
            continue
        box = c.get("box", [.5, .5, .5, None])
        for st, bx in c.get("pasos", []):
            if i >= st:
                box = bx
        im = _crop(_img(R, c["img"]), c.get("crop"))
        _layer_paste(f, im, box, c.get("rz", 0), c.get("borde", "rect"), c.get("sombra", .35), c.get("mezcla", "normal"), j + 3)
    caps = s.get("capas", [])
    b0 = caps[0].get("box") if caps else None
    for j, p in enumerate(s.get("pines", [])):
        if i >= p.get("at", 0):
            px_, py_ = p["x"] * W, p["y"] * H
            if not _nativo(W, H) and b0 and b0[3]:   # los pines siguen a la primera capa (el mapa) cuando cambia de tamaño
                w0, h0 = _caja(W, H, b0[2], b0[3])
                px_ = b0[0] * W + (p["x"] - b0[0]) / b0[2] * w0
                py_ = b0[1] * H + (p["y"] - b0[1]) / b0[3] * h0
            _pin(f, px_, py_, s.get("pin_size", .032) * (W if W < H * 4 / 3 else H * 4 / 3), j)
    cs = s.get("cam_s")
    if cs:
        z = cs[0] + (cs[1] - cs[0]) * i / max(s["dur"] - 1, 1)
        f = _cover(f, W, H, z)
    return f

# --- artículo web ----------------------------------------------------------------
ART_TXT = ("La idea de que una máquina pudiera aprender nació mucho antes que las computadoras modernas. "
           "En los primeros talleres de investigación se discutía si bastaba con escribir reglas o si era mejor "
           "dejar que el sistema descubriera los patrones por sí mismo. Con los años, la segunda postura ganó: "
           "en lugar de programar cada paso, los investigadores propusieron aprender de los datos y medir el error "
           "para corregirlo. Esa decisión cambió la manera de enseñar, de trabajar y de crear, y abrió la puerta "
           "a herramientas que hoy usan millones de personas en su vida diaria.")

def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines

_ART = {}
def _articulo_base(R, s, W2, H2, U=None):
    """Devuelve (página BGR, resaltado | None, foco). Con U dado dibuja la versión «móvil» (una columna, para vertical):
    título en dos renglones, tarjeta con imagen a todo el ancho y texto debajo; foco = centro de lo importante (px)."""
    key = (W2, H2, s.get("modo", "imagen"), s.get("img"), s.get("titulo"), s.get("frase"))
    if key in _ART:
        return _ART[key]
    im = Image.new("RGB", (W2, H2), (251, 251, 250))
    d = ImageDraw.Draw(im)
    movil = U is not None
    foco = None
    U = U or H2 / 1000
    fb = ImageFont.truetype(os.path.join(FONTS, "PTSerif-Bold.ttf"), int(46 * U))
    fr = ImageFont.truetype(os.path.join(FONTS, "PTSerif-Regular.ttf"), int((30 if s.get("modo") == "resaltado" else 25) * U))
    fs = _font("medium", int(18 * U))
    hl_boxes = []
    if s.get("modo") == "resaltado":
        x0, y0, lh = int((40 if movil else 60) * U), int(40 * U), int(44 * U)
        frase = s.get("frase", "aprender de los datos")
        if movil:                                    # la frase a resaltar no se parte entre renglones
            lines = [ln.replace("~", " ") for ln in _wrap(d, ART_TXT.replace(frase, frase.replace(" ", "~")), fr, W2 - 2 * x0)]
        else:
            lines = _wrap(d, ART_TXT, fr, W2 * .62)
        for n_, ln in enumerate(lines):
            y = y0 + n_ * lh
            d.text((x0, y), ln, font=fr, fill=(40, 40, 40))
            if frase in ln:
                a = d.textlength(ln[:ln.index(frase)], font=fr)
                b = a + d.textlength(frase, font=fr)
                hl_boxes.append((x0 + a - 3 * U, y - 2 * U, x0 + b + 3 * U, y + lh * .86, ln, ln.index(frase), frase, x0, y))
        # tarjeta lateral con imagen
        if s.get("img") and not movil:
            pim = _crop(_img(R, s["img"]), s.get("crop"))
            pw = int(W2 * .26)
            ph_ = int(pw * .55)
            pr = cv2.resize(pim, (pw, int(pw * pim.shape[0] / pim.shape[1])))[:ph_]
            im.paste(Image.fromarray(cv2.cvtColor(pr, cv2.COLOR_BGR2RGB)), (int(W2 * .71), int(30 * U)))
            d.text((int(W2 * .71), int(30 * U) + ph_ + 10 * U), "Grabado del siglo XVI", font=_font("bold", int(17 * U)), fill=(40, 90, 170))
        d.rounded_rectangle([x0, y0 + len(lines) * lh + 20 * U, x0 + 170 * U, y0 + len(lines) * lh + 52 * U], 6, fill=(40, 140, 90))
        d.text((x0 + 14 * U, y0 + len(lines) * lh + 25 * U), "Resumen rápido", font=_font("bold", int(18 * U)), fill=(255, 255, 255))
    elif movil:
        mx = int(40 * U)
        d.text((mx, int(30 * U)), "Para un recorrido completo, ve ", font=fs, fill=(90, 90, 90))
        d.text((mx + d.textlength("Para un recorrido completo, ve ", font=fs), int(30 * U)), "historia de la computación", font=fs, fill=(40, 90, 170))
        d.text((mx, int(75 * U)), s.get("titulo", "Origen y auge del ").strip(), font=fb, fill=(30, 30, 30))
        d.text((mx, int(130 * U)), s.get("titulo_link", "aprendizaje"), font=fb, fill=(40, 90, 170))
        y = int(215 * U)
        if s.get("img"):
            pim = _crop(_img(R, s["img"]), s.get("crop"))
            bw_ = W2 - 2 * mx
            bh_ = min(int(bw_ * pim.shape[0] / pim.shape[1]), int(bw_ * 1.15))
            d.rounded_rectangle([mx - 8 * U, y - 8 * U, mx + bw_ + 8 * U, y + bh_ + 8 * U], 8, fill=(238, 238, 236))
            im.paste(Image.fromarray(cv2.cvtColor(_cover(pim, bw_, bh_), cv2.COLOR_BGR2RGB)), (mx, y))
            d.ellipse([mx + bw_ - 34 * U, y + 10 * U, mx + bw_ - 10 * U, y + 34 * U], fill=(250, 250, 250))
            d.text((mx, y + bh_ + 16 * U), "Retrato, grabado.", font=_font("medium", int(17 * U)), fill=(40, 90, 170))
            foco = (W2 / 2, y + bh_ / 2)
            y += bh_ + int((60 + s.get("hueco", 170)) * U)      # hueco en blanco bajo la tarjeta para el rótulo
        for n_, ln in enumerate(_wrap(d, ART_TXT + " " + ART_TXT, fr, W2 - 2 * mx)):
            d.text((mx, y + n_ * 38 * U), ln, font=fr, fill=(45, 45, 45))
    else:
        d.text((int(40 * U), int(30 * U)), "Para un recorrido completo, ve ", font=fs, fill=(90, 90, 90))
        d.text((int(40 * U) + d.textlength("Para un recorrido completo, ve ", font=fs), int(30 * U)), "historia de la computación", font=fs, fill=(40, 90, 170))
        t1 = s.get("titulo", "Origen y auge del ")
        d.text((int(40 * U), int(80 * U)), t1, font=fb, fill=(30, 30, 30))
        d.text((int(40 * U) + d.textlength(t1, font=fb), int(80 * U)), s.get("titulo_link", "aprendizaje"), font=fb, fill=(40, 90, 170))
        lines = _wrap(d, ART_TXT + " " + ART_TXT, fr, W2 * .52)
        for n_, ln in enumerate(lines[:22]):
            d.text((int(40 * U), int(160 * U + n_ * 38 * U)), ln, font=fr, fill=(45, 45, 45))
        if s.get("img"):
            pim = _crop(_img(R, s["img"]), s.get("crop"))
            bx0, by0, bw_ = int(W2 * .61), int(150 * U), int(W2 * .30)
            bh_ = int(bw_ * pim.shape[0] / pim.shape[1])
            d.rounded_rectangle([bx0 - 8 * U, by0 - 8 * U, bx0 + bw_ + 8 * U, by0 + bh_ + 8 * U], 8, fill=(238, 238, 236))
            im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(pim, (bw_, bh_)), cv2.COLOR_BGR2RGB)), (bx0, by0))
            d.ellipse([bx0 + bw_ - 34 * U, by0 + 10 * U, bx0 + bw_ - 10 * U, by0 + 34 * U], fill=(250, 250, 250))
            d.text((bx0, by0 + bh_ + 16 * U), "Retrato, grabado.", font=_font("medium", int(17 * U)), fill=(40, 90, 170))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    hl = None
    if hl_boxes:
        im2 = im.copy(); d2 = ImageDraw.Draw(im2)
        x0b, y0b, x1b, y1b, ln, idx, frase, xl, yl = hl_boxes[0]
        d2.rectangle([x0b, y0b, x1b, y1b], fill=(19, 88, 157))
        d2.text((xl + d2.textlength(ln[:idx], font=fr), yl), frase, font=fr, fill=(255, 255, 255))
        hl = (cv2.cvtColor(np.asarray(im2), cv2.COLOR_RGB2BGR), (x0b, x1b, y0b, y1b))
        foco = ((x0b + x1b) / 2, (y0b + y1b) / 2)
    _ART[key] = (out, hl, foco)
    return _ART[key]

def s_articulo(R, s, i, k):
    """Artículo web dibujado. modo "imagen" (texto + tarjeta con grabado) o "resaltado" (párrafo de cerca y una frase
    que se resalta en azul #13589d de 'hl_at' a 'hl_fin'). cam_s y cam_x: empuje/deriva lenta; dof: desenfoque de bordes."""
    W, H = R.W, R.H
    vert = W / float(H) < 1.2                         # vertical o cuadrado: página propia y vista centrada en lo importante
    if vert:
        U = W / 620.0
        W2, H2 = W, int(max(H * 1.2, 1500 * U))
        base, hl, foco = _articulo_base(R, s, W2, H2, U)
    else:
        W2, H2 = int(W * 1.15), int(H * 1.15)
        base, hl, foco = _articulo_base(R, s, W2, H2)
    pg = base
    if hl is not None:
        img_hl, (x0b, x1b, y0b, y1b) = hl
        a0, a1 = s.get("hl_at", 3), s.get("hl_fin", 40)
        q = min(max((i - a0) / max(a1 - a0, 1), 0), 1)
        if q > 0:
            pg = base.copy()
            xe = int(x0b + (x1b - x0b) * q)
            pg[int(y0b):int(y1b), int(x0b):xe] = img_hl[int(y0b):int(y1b), int(x0b):xe]
    cs = s.get("cam_s", [1.0, 1.04]); cx_ = s.get("cam_x", [0, -.01]); cy_ = s.get("cam_y", [0, 0])
    p = i / max(s["dur"] - 1, 1)
    if vert:
        # "vista": [x, y (px de la página), zoom]. Por defecto se centra la frase resaltada o la tarjeta con imagen,
        # a 0.8 de cam_s (la página móvil ya llena el ancho). La deriva lenta sale del cambio de cam_x.
        vx, vy = (W2 / 2, foco[1]) if foco else (W2 / 2, 400 * U)
        vx, vy, vz = s.get("vista", [vx, vy, .8 if hl is None else .62])
        z = (cs[0] + (cs[1] - cs[0]) * p) * vz
        fy_ = s.get("vista_y", .40)
        M = np.float32([[z, 0, W / 2 - z * vx + (cx_[1] - cx_[0]) * p * W], [0, z, H * fy_ - z * vy]])
        f = cv2.warpAffine(pg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(250, 251, 251))
    else:
        f = _cover(pg, W, H, cs[0] + (cs[1] - cs[0]) * p, cx_[0] + (cx_[1] - cx_[0]) * p, cy_[0] + (cy_[1] - cy_[0]) * p, fit="cover")
    dof = s.get("dof", .6)
    if dof > 0:
        fx, fy = s.get("foco", [.62, .42]) if not vert else (.5, s.get("vista_y", .40))
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        dd = np.sqrt(((xx / W - fx) / .55) ** 2 + ((yy / H - fy) / .55) ** 2)
        m = np.clip((dd - .35) / .55, 0, 1) * dof
        m = cv2.resize((m * 255).astype(np.uint8), (W, H))
        bl = cv2.GaussianBlur(f, (0, 0), W * .006)
        m3 = cv2.merge([m, m, m]).astype(np.uint16)
        f = ((f.astype(np.uint16) * (255 - m3) + bl.astype(np.uint16) * m3) // 255).astype(np.uint8)
    return f

# --- chat de los 2000 ----------------------------------------------------------
def s_chat(R, s, i, k):
    """Ventanas de mensajería (estilo escritorio de 2002) dibujadas: log a la izquierda, ventana de chat con texto que
    se escribe ('escribe', cps = letras por cuadro) y segunda ventana abajo. Sin logos reales."""
    W, H = R.W, R.H
    U = H / 1000
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):                          # cielo
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(70 + 90 * t), int(130 + 80 * t), int(225 + 20 * t)))
    d.ellipse([-W * .3, H * .78, W * 1.3, H * 1.6], fill=(70, 150, 60))
    fm = PE.mono_font(int(17 * U)); fsn = _font("medium", int(17 * U)); fbt = _font("bold", int(17 * U))
    dxl = int(250 * U) if _vert(W, H) else 0         # vertical: el registro queda como franja y el chat ocupa el ancho
    def ventana(x0, y0, x1, y1, titulo):
        d.rounded_rectangle([x0, y0, x1, y1], int(10 * U), fill=(0, 84, 227))
        for j in range(int(34 * U)):
            c = int(30 + 60 * (1 - j / (34 * U)))
            d.line([(x0 + 4, y0 + j), (x1 - 4, y0 + j)], fill=(c, 110 + c // 2, 240))
        d.text((x0 + 36 * U, y0 + 7 * U), titulo, font=fbt, fill=(255, 255, 255))
        d.ellipse([x0 + 10 * U, y0 + 8 * U, x0 + 28 * U, y0 + 26 * U], fill=(250, 160, 40))
        for j, col in enumerate(((60, 120, 230), (60, 120, 230), (220, 70, 40))):
            bx = x1 - (26 + j * 24) * U
            d.rounded_rectangle([bx - 18 * U, y0 + 6 * U, bx + 2 * U, y0 + 27 * U], 3, fill=col, outline=(255, 255, 255))
        d.rectangle([x0 + 5 * U, y0 + 34 * U, x1 - 5 * U, y1 - 5 * U], fill=(236, 242, 252))
    # log izquierdo
    ventana(int(-20 * U) - dxl, int(40 * U), int(330 * U) - dxl, int(960 * U), "Registro")
    rng = np.random.default_rng(4)
    for j in range(36):
        d.text((10 * U - dxl, (84 + j * 23) * U), f"S: MSG {rng.integers(1000, 9999)} usuario{rng.integers(1, 99)}@red.local", font=fm, fill=(20, 20, 30))
    # ventana principal
    x0, y0, x1, y1 = int(345 * U * 1.0) - dxl, int(30 * U), int(W - (60 * U if not dxl else 25 * U)), int(580 * U)
    ventana(x0, y0, x1, y1, s.get("titulo", "Ana.R"))
    for j in range(9):
        cx = x0 + (34 + j * 40) * U
        d.ellipse([cx, y0 + 46 * U, cx + 28 * U, y0 + 74 * U], fill=[(220, 70, 50), (60, 140, 220), (240, 180, 40), (80, 170, 80)][j % 4])
    d.rectangle([x0 + 20 * U, y0 + 90 * U, x1 - 20 * U, y0 + 380 * U], fill=(255, 255, 255), outline=(150, 170, 200))
    for j, (who, msg) in enumerate(s.get("mensajes", [["Ana.R", "Hola a todos."], ["Luis", "Hola Ana."]])):
        yy = y0 + (300 + j * 26) * U
        d.text((x0 + 34 * U, yy), who + ":", font=fsn, fill=(40, 110, 200))
        d.text((x0 + 34 * U + d.textlength(who + ": ", font=fsn), yy), msg, font=fsn, fill=(20, 20, 20))
    d.rectangle([x0 + 20 * U, y0 + 395 * U, x1 - 20 * U, y0 + 425 * U], fill=(210, 225, 245))
    d.rectangle([x0 + 20 * U, y0 + 430 * U, x1 - 20 * U, y0 + 515 * U], fill=(255, 255, 255), outline=(150, 170, 200))
    txt = s.get("escribe", "Hola a los dos")
    n = min(len(txt), int(max(0, i - s.get("escribe_at", 0)) * s.get("cps", .6)))
    shown = txt[:n]
    d.text((x0 + 30 * U, y0 + 440 * U), shown, font=fsn, fill=(10, 10, 10))
    cxr = x0 + 30 * U + d.textlength(shown, font=fsn) + 2
    if (i // 6) % 2 == 0:
        d.line([(cxr, y0 + 440 * U), (cxr, y0 + 462 * U)], fill=(0, 0, 0), width=2)
    d.rounded_rectangle([x1 - 90 * U, y0 + 520 * U, x1 - 25 * U, y0 + 545 * U], 10, fill=(40, 120, 220))
    d.text((x1 - 80 * U, y0 + 523 * U), "Enviar", font=_font("bold", int(15 * U)), fill=(255, 255, 255))
    # segunda ventana
    ventana(x0, int(610 * U), x1, int(1060 * U), s.get("titulo", "Ana.R"))
    for j, (who, msg) in enumerate(s.get("mensajes2", [["Ana.R", "Agrego a Luis."], ["Luis", "Va..."], ["***", "luis@red.local se unió a la conversación."]])):
        yy = (670 + j * 26) * U
        d.text((x0 + 34 * U, yy), who + ":", font=fsn, fill=(40, 110, 200) if who != "***" else (200, 40, 40))
        d.text((x0 + 34 * U + d.textlength(who + ": ", font=fsn), yy), msg, font=fsn, fill=(20, 20, 20) if who != "***" else (200, 40, 40))
    f = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    z = s.get("cam_s", [1.0, 1.02])
    return _cover(f, W, H, z[0] + (z[1] - z[0]) * i / max(s["dur"] - 1, 1))

# --- mano de alambre ----------------------------------------------------------
def _mano_mask(w, h, flip=False):
    """Silueta de mano señalando con el índice (de izquierda a derecha)."""
    m = np.zeros((h, w), np.uint8)
    S = 8
    def P(pts): return np.round(np.array(pts, np.float32) * [w, h] * S).astype(np.int32)
    cv2.fillPoly(m, [P([[0, .42], [.30, .36], [.46, .40], [.50, .62], [.30, .74], [0, .72]])], 255, cv2.LINE_AA, shift=3)     # muñeca/palma
    cv2.fillPoly(m, [P([[.44, .40], [.92, .45], [.95, .49], [.92, .53], [.48, .52]])], 255, cv2.LINE_AA, shift=3)             # índice
    for j, (yy, ln) in enumerate(((.55, .66), (.61, .62), (.67, .57))):                                                      # dedos doblados
        cv2.ellipse(m, (int(w * ln * .82), int(h * yy)), (int(w * .09), int(h * .035)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.fillPoly(m, [P([[.34, .40], [.50, .30], [.58, .31], [.52, .40]])], 255, cv2.LINE_AA, shift=3)                       # pulgar
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    return cv2.flip(m, 1) if flip else m

def s_alambre(R, s, i, k):
    """Mano de alambre verde (izq) tocando una mano pintada (der) con destello en el contacto; todo el cuadro girado
    rz grados sobre negro (encuadre girado)."""
    W, H = R.W, R.H
    cw, ch = int(W * 1.0), int(H * .95)
    esc = 1.0
    if W / float(H) < 1.2:                            # vertical o cuadrado: el cuadro girado conserva su proporción 4:3
        ch = int(cw * .7125); esc = min(1.45, H / float(W))
    can = np.full((ch, cw, 3), (14, 18, 14), np.uint8)
    hw, hh = int(cw * .55), int(ch * .9)
    mL = _mano_mask(hw, hh)
    yy, xx = np.mgrid[0:hh, 0:hw].astype(np.float32)
    grid = np.zeros((hh, hw), np.uint8)
    ph = i * .15
    for j in range(0, hw, max(6, hw // 34)):
        xw = (j + 6 * np.sin(yy[:, 0] / hh * 6 + ph)).astype(np.int32)
        for y_ in range(0, hh, 3):
            if 0 <= xw[y_] < hw: grid[y_, xw[y_]] = 255
    for j in range(0, hh, max(6, hh // 30)):
        ys = (j + 5 * np.sin(xx[0] / hw * 5 + ph)).astype(np.int32)
        for x_ in range(0, hw, 3):
            if 0 <= ys[x_] < hh: grid[ys[x_], x_] = 255
    grid = cv2.dilate(grid, np.ones((2, 2), np.uint8))
    edge = cv2.morphologyEx(mL, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    wire = cv2.bitwise_and(grid, mL) | edge
    green = np.array([90, 210, 70], np.uint16)
    ox, oy = int(cw * .02), int(ch * .02)
    roi = can[oy:oy + hh, ox:ox + hw].astype(np.uint16)
    a = wire.astype(np.uint16)[..., None]
    can[oy:oy + hh, ox:ox + hw] = ((roi * (255 - a) + green * a) // 255).astype(np.uint8)
    # mano pintada (derecha)
    mR = _mano_mask(hw, hh, flip=True)
    ox2 = cw - hw - int(cw * .0) + int(cw * .03)
    shade = (np.clip(1 - (yy / hh - .45) * 1.6, .45, 1.1)[..., None] * np.array([118, 150, 205], np.float32))
    shade = cv2.GaussianBlur(shade, (0, 0), 6)
    noise = np.random.default_rng(5).normal(0, 6, (hh, hw, 1)).astype(np.float32)
    skin = np.clip(shade + noise, 0, 255).astype(np.uint16)
    sleeve = (xx > hw * .80)
    skin[sleeve] = (70, 70, 72)
    xe = min(cw, ox2 + hw)
    roi = can[oy:oy + hh, ox2:xe].astype(np.uint16)
    a = mR[:, :xe - ox2].astype(np.uint16)[..., None]
    can[oy:oy + hh, ox2:xe] = ((roi * (255 - a) + skin[:, :xe - ox2] * a) // 255).astype(np.uint8)
    # destello en el contacto
    cxp = int(ox + hw * .95); cyp = int(oy + hh * .49)
    for j in range(10):
        ang = j * math.pi / 5 + .3 + i * .02
        L = ch * (.22 if j % 2 else .12) * (1 + .1 * math.sin(i + j))
        col = [(80, 80, 255), (255, 140, 90), (240, 240, 255)][j % 3]
        cv2.line(can, (cxp, cyp), (int(cxp + L * math.cos(ang)), int(cyp + L * math.sin(ang))), col, 1, cv2.LINE_AA)
    cv2.circle(can, (cxp, cyp), int(ch * .012), (230, 230, 255), -1, cv2.LINE_AA)
    out = np.zeros((H, W, 3), np.uint8)
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), s.get("rz", 28), s.get("s", 1.18) * esc)
    M[0, 2] += (W - cw) / 2; M[1, 2] += (H - ch) / 2
    return cv2.warpAffine(can, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))

# ----------------------------------------------------------------------------- etalonaje por plano (clips de distinto rodaje)
_ETLUT = {}
def _etalon_lut(p):
    key = str(sorted((k, str(v)) for k, v in p.items() if k not in ("type", "start", "dur", "pre")))
    if key not in _ETLUT:
        x = np.arange(256, dtype=np.float32) / 255
        c = np.stack([x, x, x], 1) * p.get("exp", 1.0)                        # exposición (1 = igual)
        tp, tn = p.get("temp", 0.0), p.get("tinte", 0.0)                      # + cálido / − frío ; + magenta / − verde
        c = c * np.array([1 - .30 * tp, 1 - .16 * tn, 1 + .22 * tp], np.float32)
        c = np.clip(c, 0, 1.6) ** p.get("gamma", 1.0)
        pv = p.get("pivote", .36)
        c = pv + (c - pv) * p.get("contraste", 1.0) - p.get("negro", 0.0)     # contraste alrededor del pivote; negro = hunde sombras
        hombro = p.get("hombro", .82)                                         # las altas luces se doblan en vez de quemarse
        c = np.where(c > hombro, hombro + (1 - hombro) * np.tanh((c - hombro) / (1 - hombro)), c)
        c = np.clip(c, 0, 1)
        l = c.mean(1, keepdims=True)
        for nom, w in (("sombras", (1 - l) ** 3 * np.clip(l * 9, 0, 1)), ("luces", l ** 2)):     # tinte partido, sin levantar el negro
            if p.get(nom):
                col = np.array(PE.hex2bgr(p[nom]), np.float32) / 255
                c = c + (col - col.mean()) * w * p.get("fuerza", .5)
        _ETLUT[key] = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8).reshape(256, 1, 3)
    return _ETLUT[key]

def p_etalon(frame, p, i, s, R):
    """Etalonaje del plano para que clips de distinto rodaje parezcan del mismo día. Va con "pre": true (antes del texto).
    exp, temp (+cálido), tinte (+magenta), gamma, contraste, pivote, negro, sat, sombras "#hex", luces "#hex", fuerza,
    cae: [x, y, r, fuerza] = caída de luz alrededor de un punto (deja negro lo que no importa); ventanas: [[x, y, rx, ry, q], ...]
    = óvalos suaves que bajan (q < 1) la luz de un objeto que distrae, en fracción del cuadro."""
    f = cv2.LUT(frame, _etalon_lut(p))
    sat = p.get("sat", 1.0)
    if sat != 1.0:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, sat, cv2.merge([g, g, g]), 1 - sat, 0)
    if p.get("cae") or p.get("ventanas"):
        H, W = f.shape[:2]
        key = ("cae", W, H, str(p.get("cae")), str(p.get("ventanas")))
        if key not in _ETLUT:
            yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
            m = np.ones(xx.shape, np.float32)
            if p.get("cae"):
                x, y, r, q = p["cae"]
                d = np.sqrt(((xx - x * W) / (r * W)) ** 2 + ((yy - y * H) / (r * max(H, W * .62))) ** 2)
                m = 1 - q * np.clip((d - .55) / .9, 0, 1) ** 1.3
            for x, y, rx, ry, q in p.get("ventanas", []):
                d = np.sqrt(((xx - x * W) / (rx * W)) ** 2 + ((yy - y * H) / (ry * H)) ** 2)
                m = m * (q + (1 - q) * np.clip((d - .7) / .5, 0, 1))
            m = cv2.resize((m * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
            _ETLUT[key] = cv2.merge([m, m, m])
        f = cv2.multiply(f, _ETLUT[key], scale=1 / 255)
    return f

SHOTS = {"cc_cabeza": s_cabeza, "cc_negativo_numero": s_negativo_numero, "cc_papel": s_papel,
         "cc_articulo": s_articulo, "cc_chat": s_chat, "cc_alambre": s_alambre}
GFX = {"cc_texto": g_texto, "cc_libros": g_libros, "cc_flecha": g_flecha, "cc_telefono": g_telefono}
TRANS = {}
POST = {"cc_etalon": p_etalon}
