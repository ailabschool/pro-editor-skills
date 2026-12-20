"""Collage sobre papel (referencia: reel DfsWa0dpXb5).

Una sola escena SHOTS ("cp_collage") que dibuja TODO el plano por capas, en orden:
fondo de papel crema (o fieltro azul pizarra) -> marcos con foto/video -> dibujos -> textos.
Medido en el original (1080x1080, 23.976 fps):
  - papel #f0eeeb con grano finísimo (desv. 1.6) y motas grises que se reacomodan cada 5 cuadros (~4.8 Hz),
    el resto del papel NO se mueve.
  - marcos rectangulares sin borde ni sombra, casi siempre centrados; tamaños típicos (fracción del cuadro):
    horizontal 0.90x0.72, cuadrado 0.71x0.79, vertical 0.40-0.45 x 0.71-0.79, a sangre 1x1.
  - los marcos entran con CORTE SECO; dentro del plano algunos se encogen o crecen en línea recta y suave
    (24 fps, no a pasos): 1.0 -> 0.65 en 22 cuadros, 0.46 -> 0.81 en 31, 1.0 -> 0.76 en 38.
  - lo dibujado a mano (garabatos, manchas, personajes, letra a mano) "hierve" a 12 fps (cambia cada 2 cuadros).
  - subtítulo sans negrita apretada (Inter Bold, tracking -0.045): blanco con sombra suave sobre foto,
    negro sin sombra sobre papel; palabras sueltas en distintas posiciones.

Capas (clave "capas" del plano, cada una con "f0"/"f1" opcionales en cuadros locales):
  {"tipo":"marco", "src"|"srcs", "cada":2, "in":0, "speed":1, "x":.5,"y":.5,"w":.9,"h":.72, "s":[1,1], "ease":"linear",
   "bw":false, "glitch":false, "ruido":false, "celdas":[{"f0":0,"r":[x0,y0,x1,y1]}...], "hueco":6,
   "rasgado":{"f0":N, "tiras":[x,y,w,h]}, "extras":[ ...dibujos en coordenadas del marco 0-1... ]}
  {"tipo":"texto", "t":"palabra", "x","y", "size":.06, "color":"#fff", "font":"sans|marcador|fino", "shadow":.05,
   "anchor":"c|l", "lh":1.0, "boil":true}
  {"tipo":"apilado", "t", "x","y","size","n":3,"dx":.008,"dy":.045,"cada":3,"color"}
  {"tipo":"personaje", "cual":"claqueta|sudadera", "x","y","s":[a,b]}
  {"tipo":"arbustos", "y":1.0}
  {"tipo":"vaso", "x","y","h", "nivel":[[f,v],...]}
  {"tipo":"recorte", "x","y","r","color","mov":[dx,dy]}  (papel kraft rasgado suelto)
Dibujos ("extras" del marco o capa suelta con "tipo":"dibujo"):
  {"d":"mancha","x","y","r","color"} {"d":"puntos","x","y","r","color","n":9} {"d":"espiral","x","y","r","color"}
  {"d":"tapar","caras":[[x,y,r],...],"crece":[f0,f1],"cuerpos":[[x0,y0,x1,y1],...],"f_cuerpos":N,"bandas_desde":N}
"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
PAPEL = (235, 238, 240)          # BGR de #f0eeeb (medido: mediana 236,240,242 con grano)
FIELTRO = (112, 100, 83)         # BGR de #536470
KRAFT = (111, 140, 184)          # BGR de #b88c6f
SANS = "Inter-Bold"
FUENTE = {"marcador": os.path.join(FONTS, "CoveredByYourGrace.ttf"),
          "fino": os.path.join(FONTS, "ShadowsIntoLight.ttf")}

def _hex(h):
    return PE.hex2bgr(h) if isinstance(h, str) else tuple(h)

def _ease(name, p):
    return PE.EASE.get(name or "linear", PE.EASE["linear"])(min(1, max(0, p)))

def _kf(v, p):
    if isinstance(v, (list, tuple)):
        return v[0] + (v[1] - v[0]) * p
    return v

# ----------------------------------------------------------------------------- lienzo (formato)
# El collage se midió en 1:1. En 16:9 y 9:16 las capas se componen sobre un «lienzo» centrado que conserva la
# proporción de marcos y distancias: 1.5 x alto en horizontal, 1.35 x ancho en vertical (anclado abajo si el plano
# tiene personaje o arbustos, que brotan del borde). Los textos miden fracción del lado corto.
# _G = (ox, oy, Lw, Lh, corto): X = ox + x * Lw, Y = oy + y * Lh. En 1:1 es (0, 0, W, H, H): nada cambia.
_G = (0, 0, 1080, 1080, 1080)
def _lienzo(W, H, s):
    f = PE.fmt(W, H)
    if f == "c":
        return (0, 0, W, H, H)
    c = min(W, H)
    if f == "h":
        Lw = min(W, int(c * s.get("lienzo", 1.5)))
        return ((W - Lw) // 2, 0, Lw, H, c)
    Lh = min(H, int(c * s.get("lienzo", 1.35)))
    abajo = s.get("ancla") == "abajo" or (s.get("ancla") is None and
                                          any(L.get("tipo") in ("personaje", "arbustos") for L in s.get("capas", [])))
    return (0, H - Lh if abajo else int(H * s.get("centro_y", .48) - Lh / 2), W, Lh, c)
def _X(v): return _G[0] + v * _G[2]
def _Y(v): return _G[1] + v * _G[3]

# ----------------------------------------------------------------------------- fondos
_cache = {}
def _ruido(H, W, seed, escala, amp):
    r = np.random.RandomState(seed)
    small = r.randn(max(2, H // escala), max(2, W // escala)).astype(np.float32)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC) * amp

def papel(W, H, g, color=PAPEL, motas=True):
    key = ("papel", W, H, color)
    if key not in _cache:
        b = np.zeros((H, W, 3), np.float32) + np.array(color, np.float32)
        tex = _ruido(H, W, 3, 40, 1.4) + _ruido(H, W, 4, 3, 1.1) + np.random.RandomState(5).randn(H, W).astype(np.float32) * 0.9
        _cache[key] = np.clip(b + tex[..., None], 0, 255).astype(np.uint8)
    f = _cache[key].copy()
    if motas:
        r = random.Random(1000 + g // 5)            # medido: las motas se reacomodan cada 5 cuadros
        for _ in range(26):
            x, y = r.random() * W, r.random() * H
            c = int(r.uniform(120, 200))
            if r.random() < .6:
                cv2.circle(f, (int(x), int(y)), r.choice([1, 1, 2, 3]), (c, c, c + 4), -1, cv2.LINE_AA)
            else:
                a = r.random() * math.pi; L = r.uniform(3, 9)
                cv2.line(f, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), (c, c, c + 4), 1, cv2.LINE_AA)
    return f

def fieltro(W, H, x0=.03, y0=.05, x1=.955, y1=.95):
    key = ("fieltro", W, H, x0, y0, x1, y1)
    if key not in _cache:
        f = papel(W, H, 0, motas=False)
        hh, ww = int((y1 - y0) * H), int((x1 - x0) * W)
        t = _ruido(hh, ww, 7, 60, 5) + _ruido(hh, ww, 8, 8, 4) + np.random.RandomState(9).randn(hh, ww).astype(np.float32) * 4
        pan = np.clip(np.array(FIELTRO, np.float32) + t[..., None], 0, 255).astype(np.uint8)
        f[int(y0 * H):int(y0 * H) + hh, int(x0 * W):int(x0 * W) + ww] = pan
        _cache[key] = f
    return _cache[key].copy()

# ----------------------------------------------------------------------------- fuentes
def _fuente_frame(R, src, t):
    p = src if os.path.isabs(src) else os.path.join(R.base, src)
    if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        key = ("img", p)
        if key not in _cache:
            im = cv2.imread(p, cv2.IMREAD_COLOR)
            _cache[key] = im
        return _cache[key]
    return R.source(src).frame(t)

def _cover(img, w, h, zoom=1.0, cx=.5, cy=.5):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * zoom
    nw, nh = max(w, int(iw * s + .5)), max(h, int(ih * s + .5))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    x0 = int(min(max(0, cx * nw - w / 2), nw - w)); y0 = int(min(max(0, cy * nh - h / 2), nh - h))
    return r[y0:y0 + h, x0:x0 + w].copy()

def _glitch(img, seed):
    r = np.random.RandomState(seed)
    out = img.copy()
    h, w = img.shape[:2]
    out[..., 2] = np.roll(img[..., 2], r.randint(4, 14), 1)
    out[..., 0] = np.roll(img[..., 0], -r.randint(3, 10), 1)
    for _ in range(6):                               # bandas horizontales corridas (VHS)
        y = r.randint(0, h - 10); hh = r.randint(4, 30)
        out[y:y + hh] = np.roll(out[y:y + hh], r.randint(-30, 30), 1)
    lines = np.broadcast_to(((np.arange(h) % 4 < 2) * 10).astype(np.uint8)[:, None, None], out.shape).copy()
    n = cv2.resize(r.randint(0, 40, (h // 2, w // 2)).astype(np.uint8), (w, h))
    out = cv2.add(cv2.subtract(out, lines), cv2.merge([n, n, n]))
    return cv2.convertScaleAbs(out, alpha=1.05, beta=10)

def _estatica(w, h, seed):
    """Estática pastel de cinta (medida: verde-azul-lila, líneas horizontales)."""
    r = np.random.RandomState(seed)
    n = r.rand(h // 3, w // 2).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_NEAREST)
    base = np.zeros((h, w, 3), np.float32)
    grad = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    base[..., 0] = 170 + 60 * n + 20 * grad
    base[..., 1] = 160 + 55 * n - 10 * grad
    base[..., 2] = 150 + 70 * n * (0.6 + 0.4 * np.sin(grad * 9))
    band = (np.sin(np.arange(h)[:, None] * 0.07 + seed) > 0.85) * -45
    base += band[..., None]
    return np.clip(base, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- dibujo a mano
def _wob(pts, seed, amp):
    r = np.random.RandomState(seed)
    return (np.asarray(pts, np.float32) + r.randn(len(pts), 2).astype(np.float32) * amp).astype(np.int32)

def _blob(cx, cy, rx, ry, seed, n=22, rough=.18):
    r = np.random.RandomState(seed)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + r.uniform(-rough, rough, n)
    k = np.convolve(np.r_[k[-2:], k, k[:2]], np.ones(3) / 3, "valid")[1:-1] if n > 4 else k
    return np.stack([cx + np.cos(a) * rx * k, cy + np.sin(a) * ry * k], 1).astype(np.int32)

def _torn_rect(x0, y0, x1, y1, seed, step=14, amp=7):
    """Polígono de rectángulo con borde de papel rasgado."""
    r = np.random.RandomState(seed)
    pts = []
    def edge(ax, ay, bx, by):
        L = math.hypot(bx - ax, by - ay); n = max(2, int(L / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            nx, ny = -(by - ay) / L, (bx - ax) / L
            o = r.uniform(-amp, amp) + (r.rand() < .08) * r.uniform(-amp * 3, amp)
            pts.append((ax + (bx - ax) * t + nx * o, ay + (by - ay) * t + ny * o))
    edge(x0, y0, x1, y0); edge(x1, y0, x1, y1); edge(x1, y1, x0, y1); edge(x0, y1, x0, y0)
    return np.array(pts, np.int32)

def _fill_papel(img, mask, color, seed, amp=2.5):
    """Relleno plano con textura de papel recortado (fibras)."""
    h, w = img.shape[:2]
    key = ("fib", h, w, seed % 4)
    if key not in _cache:
        _cache[key] = _ruido(h, w, 20 + seed % 4, 14, 1) + _ruido(h, w, 30 + seed % 4, 50, .8)
    t = _cache[key]
    m = mask > 0
    col = np.array(color, np.float32)[None, :] * (1 + t[m][:, None] * amp / 255 * 3)
    img[m] = np.clip(col, 0, 255).astype(np.uint8)

def dibujo(img, d, i, ox=0, oy=0, w=None, h=None):
    """Dibuja un garabato en img. Coordenadas d['x'],d['y'] en fracción de (w,h) desplazadas (ox,oy)."""
    H, W = img.shape[:2]
    w = w or W; h = h or H
    b = i // 2                                      # hierve a 12 fps
    X = lambda v: int(ox + v * w); Y = lambda v: int(oy + v * h)
    t = d.get("d")
    col = _hex(d.get("color", "#000000"))
    if t == "mancha":                               # mancha de color plano que tapa la cara
        p = _blob(X(d["x"]), Y(d["y"]), d["r"] * w * d.get("ax", .8), d["r"] * w, 77 + b, rough=.12)
        cv2.fillPoly(img, [p], col, cv2.LINE_AA)
    elif t == "puntos":                             # halo de puntos alrededor de la cabeza
        r = np.random.RandomState(b)
        n = d.get("n", 9)
        for k in range(n):
            a = -math.pi * .95 + k * math.pi * 1.25 / n + r.uniform(-.15, .15)
            rr = d["r"] * w * r.uniform(.85, 1.15)
            cv2.ellipse(img, (X(d["x"]) + int(rr * math.cos(a)), Y(d["y"]) + int(rr * math.sin(a) * 1.05)),
                        (int(w * .012 * r.uniform(.7, 1.3)), int(w * .015 * r.uniform(.7, 1.3))), r.uniform(0, 180), 0, 360, col, -1, cv2.LINE_AA)
    elif t == "espiral":                            # anillos amarillos alrededor de la cabeza
        r = np.random.RandomState(b)
        for k in range(4):
            cyk = Y(d["y"]) + int((k - 1.5) * d["r"] * h * .38)
            ax = int(d["r"] * w * (1 - abs(k - 1.5) * .12)); ay = int(d["r"] * h * .16)
            pts = cv2.ellipse2Poly((X(d["x"]) + r.randint(-4, 5), cyk), (ax, ay), int(r.uniform(-12, 12)), 10, 330, 12)
            cv2.polylines(img, [_wob(pts, b * 10 + k, 1.5)], False, col, max(2, int(w * .004)), cv2.LINE_AA)
    elif t == "tapar":                              # manchas blancas que crecen sobre caras y cuerpos
        f0, f1 = d.get("crece", [0, 12])
        p = min(1, max(0, (b * 2 - f0) / max(1, f1 - f0)))
        if i >= f0:
            for k, (cx, cy, r_) in enumerate(d["caras"]):
                sc = .35 + .65 * p
                if d.get("bandas_desde") is not None and i >= d["bandas_desde"]:
                    pts = _blob(X(cx), Y(cy), r_ * w * 1.15, r_ * w * .38, 300 + k + b, rough=.25)
                else:
                    pts = _blob(X(cx), Y(cy + r_ * .1), r_ * w * .82 * sc, r_ * w * sc, 200 + k + b * 3, rough=.2)
                cv2.fillPoly(img, [pts], (250, 250, 252), cv2.LINE_AA)
        fc = d.get("f_cuerpos")
        if fc is not None and fc <= i < d.get("bandas_desde", 10 ** 6):
            r = np.random.RandomState(b)
            for (x0, y0, x1, y1) in d.get("cuerpos", []):   # trazos de rotulador blanco que rellenan cuerpos
                for yy in np.linspace(Y(y0), Y(y1), 9):
                    pts = [(X(x0) + r.randint(-8, 8), int(yy) + r.randint(-6, 6)), (X(x1) + r.randint(-8, 8), int(yy) + r.randint(-6, 6))]
                    cv2.line(img, pts[0], pts[1], (250, 250, 252), int(h * .055), cv2.LINE_AA)

# ----------------------------------------------------------------------------- texto
_tcache = {}
def _texto_mano(t, px, fuente, color, seed, grosor=0):
    key = (t, px, fuente, color, seed, grosor)
    if key in _tcache:
        return _tcache[key]
    f = ImageFont.truetype(FUENTE.get(fuente, fuente), px)
    lines = t.split("\n")
    pad = px // 2
    ws = [f.getlength(l) for l in lines]
    W_, H_ = int(max(ws)) + 2 * pad, int(px * 1.05 * len(lines)) + 2 * pad
    im = Image.new("L", (W_, H_), 0); d = ImageDraw.Draw(im)
    r = random.Random(seed)
    for k, l in enumerate(lines):
        x = pad + (max(ws) - ws[k]) / 2
        for ch in l:                                 # cada letra con su temblor (letra a mano que hierve)
            d.text((x + r.uniform(-1.5, 1.5), pad + k * px * 1.05 + r.uniform(-2, 2)), ch, font=f, fill=255,
                   stroke_width=grosor, stroke_fill=255)
            x += f.getlength(ch)
    a = np.asarray(im)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = _hex(color); out[..., 3] = a
    _tcache[key] = out
    return out

def texto(f, L, i, W, H):
    font = L.get("font", "sans")
    px = int(L.get("size", .06) * _G[4])
    col = L.get("color", "#000000")
    nat = PE.fmt(W, H) == "c"
    X, Y = _X(L["x"]), _Y(L["y"])
    if font == "sans":
        lines = L["t"].split("\n")
        for k, ln in enumerate(lines):
            rgba = PE.text_rgba(ln, px, SANS, col, L.get("tracking", -0.045), L.get("shadow", 0.0))
            cy = Y + (k - (len(lines) - 1) / 2) * px * L.get("lh", 1.0)
            if L.get("anchor") == "l":
                if not nat:
                    rgba = PE.fit_w(rgba, W - X - W * .02)
                PE.blit(f, rgba, X, cy, anchor="l")
            else:
                if not nat:
                    rgba = PE.fit_w(rgba, W * .96)
                PE.blit(f, rgba, X, cy)
    else:
        seed = (i // 2) if L.get("boil", True) else 0
        rgba = _texto_mano(L["t"], px, font, col, seed, L.get("grosor", 1 if font == "marcador" else 0))
        if not nat:
            rgba = PE.fit_w(rgba, W * .98)
        if L.get("sombra_mano"):
            sh = rgba.copy(); sh[..., :3] = 0; sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), px * .05) // 2
            PE.blit(f, sh, X + 3, Y + 3)
        PE.blit(f, rgba, X, Y)

# ----------------------------------------------------------------------------- marcos
def marco(R, f, L, i, W, H):
    li = i - L.get("f0", 0)
    durL = L.get("f1", R._cp_dur) - L.get("f0", 0)
    p = _ease(L.get("ease"), li / max(1, durL - 1))
    sc = _kf(L.get("s", 1.0), p)
    w = max(4, int(L["w"] * _G[2] * sc)); h = max(4, int(L["h"] * _G[3] * sc))
    cx, cy = _X(_kf(L.get("x", .5), p)), _Y(_kf(L.get("y", .5), p))
    t = L.get("in", 0) + li / R.fps * L.get("speed", 1.0)
    srcs = L.get("srcs")
    if srcs:                                         # una foto distinta cada N cuadros (12 fps = 2)
        it = srcs[min(len(srcs) - 1, li // L.get("cada", 2))]
        src, t = (it, t) if isinstance(it, str) else (it[0], it[1])
    else:
        src = L.get("src")
    if L.get("ruido"):
        img = _estatica(w, h, li // 2)
    else:
        img = _cover(_fuente_frame(R, src, t), w, h, L.get("zoom", 1.0) * _kf(L.get("push", 1.0), p), L.get("cx", .5), L.get("cy", .5))
    if L.get("bw"):
        g_ = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img = cv2.merge([g_, g_, g_])
        img = cv2.convertScaleAbs(img, alpha=L.get("bw_contraste", .85), beta=18)
    if L.get("glitch"):
        img = _glitch(img, li // 2)
    if L.get("grade"):
        a, b = L["grade"]
        img = cv2.convertScaleAbs(img, alpha=a, beta=b)
    for d in L.get("extras", []):
        if d.get("f0", 0) <= li < d.get("f1", 10 ** 6):
            dibujo(img, d, li - d.get("f0", 0) if d.get("d") != "tapar" else li)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    alpha = np.full((h, w), 255, np.uint8)
    cel = [c for c in L.get("celdas", []) if c.get("f0", 0) <= li < c.get("f1", 10 ** 6)]
    if cel:                                          # la foto se rompe en paneles; donde no hay panel queda el papel
        alpha[:] = 0
        hg = L.get("hueco", 6) / 2
        for c in cel:
            a0, b0, a1, b1 = c["r"]
            alpha[int(b0 * h + hg):int(b1 * h - hg), int(a0 * w + hg):int(a1 * w - hg)] = 255
    rz = L.get("rasgado")
    if rz and li >= rz["f0"]:                        # la foto se vuelve recorte de papel rasgado
        k = li - rz["f0"]
        alpha[:] = 0
        poly = _torn_rect(w * .04, h * .06, w * .96, h * .97, 50 + k // 2, step=max(8, w // 40), amp=w * .02)
        poly2 = _torn_rect(w * .25, -h * .05, w * .75, h * .3, 60 + k // 2, step=max(8, w // 40), amp=w * .03)
        cv2.fillPoly(alpha, [poly, poly2], 255)
        ts = rz.get("tiras")
        if ts:                                       # tiras de la misma foto repetidas y escalonadas a la izquierda
            tx, ty, tw, th = ts
            strip = img[int(ty * h):int((ty + th) * h), int(tx * w):int((tx + tw) * w)].copy()
            n = min(4, 1 + k // 2)
            for j in range(n):
                ox = int(-j * w * .06 - w * .05); oy = int(j * h * .05 - h * .08)
                yy, xx = int(ty * h) + oy, int(tx * w) + ox
                pa = np.full(strip.shape[:2], 255, np.uint8)
                _paste(f, strip, pa, x0 + xx, y0 + yy)
    _paste(f, img, alpha, x0, y0)
    return (x0, y0, w, h)

def _paste(dst, img, alpha, x0, y0):
    H, W = dst.shape[:2]; h, w = img.shape[:2]
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(w, W - x0), min(h, H - y0)
    if ex <= sx or ey <= sy:
        return
    roi = dst[y0 + sy:y0 + ey, x0 + sx:x0 + ex]
    a = alpha[sy:ey, sx:ex]
    src = img[sy:ey, sx:ex]
    if a.min() == 255:
        roi[:] = src
    else:
        m = cv2.merge([a, a, a])
        roi[:] = cv2.add(cv2.multiply(src, m, scale=1 / 255), cv2.multiply(roi, 255 - m, scale=1 / 255))

# ----------------------------------------------------------------------------- personajes (originales, por código)
def _linea(img, pts, b, k, grosor, col=(20, 20, 22), cerrada=False, amp=1.6):
    cv2.polylines(img, [_wob(pts, b * 31 + k, amp)], cerrada, col, grosor, cv2.LINE_AA)

def personaje(f, L, i, W, H):
    b = i // 2
    li = i - L.get("f0", 0)
    p = _ease(L.get("ease", "linear"), li / max(1, L.get("f1", 60) - L.get("f0", 0) - 1))
    s = _kf(L.get("s", 1.0), p) * _G[3]
    cx, by = _X(_kf(L.get("x", .5), p)), _Y(_kf(L.get("y", 1.0), p))
    P = lambda x, y: (cx + x * s, by + y * s)
    g = max(2, int(s * .006))
    if L["cual"] == "claqueta":
        # persona con suéter a rayas que sostiene una claqueta frente a la cara; manos entran por la derecha
        tor = np.array([P(-.30, 0), P(-.29, -.40), P(-.20, -.52), P(.20, -.52), P(.29, -.40), P(.30, 0)], np.int32)
        m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [tor], 255)
        _fill_papel(f, m, (205, 200, 196), 1)
        r = np.random.RandomState(b)
        base = f.copy()
        for k in range(7):                            # rayas pintadas a brocha (naranja quemado), recortadas al suéter
            yy = -.46 + k * .065
            pts = np.array([P(-.29 + r.uniform(0, .02), yy + r.uniform(-.006, .006)), P(.29 - r.uniform(0, .02), yy + r.uniform(-.006, .006))], np.int32)
            cv2.polylines(f, [pts], False, (60, 110, 215), int(s * .03), cv2.LINE_AA)
            cv2.polylines(f, [_wob(pts, k + b, 2)], False, (25, 25, 28), max(1, g // 2), cv2.LINE_AA)
        f[:] = np.where(m[..., None] > 0, f, base)
        _linea(f, tor, b, 1, g)
        # cabeza: pelo de garabato negro
        hp = _blob(*map(int, P(0, -.66)), int(s * .13), int(s * .12), 900 + b, rough=.12)
        cv2.fillPoly(f, [hp], (150, 178, 214), cv2.LINE_AA)
        for k in range(14):
            a = math.pi * (1.05 + k / 14 * .9)
            x1, y1 = P(math.cos(a) * .13, -.66 + math.sin(a) * .12)
            cv2.ellipse(f, (int(x1), int(y1)), (int(s * .03), int(s * .02)), r.uniform(0, 180), 0, 300, (20, 20, 22), g + 1, cv2.LINE_AA)
        # claqueta (pizarra blanca + barra a rayas), ligeramente girada
        cl = np.array([P(-.23, -.62), P(.20, -.60), P(.21, -.34), P(-.22, -.35)], np.int32)
        cv2.fillPoly(f, [cl], (246, 246, 244), cv2.LINE_AA)
        _linea(f, cl, b, 2, g, cerrada=True)
        for k in range(3):
            _linea(f, np.array([P(-.19, -.53 + k * .055), P(.17, -.52 + k * .055)], np.int32), b, 10 + k, max(1, g // 2))
        top = np.array([P(-.24, -.69), P(.20, -.71), P(.21, -.64), P(-.23, -.62)], np.int32)
        cv2.fillPoly(f, [top], (30, 30, 32), cv2.LINE_AA)
        for k in range(5):
            x = -.20 + k * .085
            st = np.array([P(x, -.69), P(x + .04, -.70), P(x + .02, -.63), P(x - .02, -.62)], np.int32)
            cv2.fillPoly(f, [st], [(240, 240, 240), (90, 170, 90), (240, 240, 240), (80, 80, 210), (240, 240, 240)][k], cv2.LINE_AA)
        txt = PE.text_rgba("TOMA 1", int(s * .045), FUENTE["marcador"], "#222222", 0, 0)
        PE.blit(f, txt, P(-.02, -.555)[0], P(0, -.555)[1])
        # brazos azules desde la derecha con manos
        for k, (ya, yb) in enumerate([(-.66, -.25), (-.38, -.05)]):
            far = max(.62, (W - cx) / s + .05)        # en 16:9 los brazos se alargan hasta salir del cuadro
            dy = (far - .62) * (yb - ya + .02) / .32
            arm = np.array([P(.18, ya), P(.30, ya - .02), P(far, yb + dy), P(far, yb + .10 + dy), P(.30, ya + .07), P(.17, ya + .06)], np.int32)
            m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [arm], 255)
            _fill_papel(f, m, (205, 160, 110), 2 + k)
            _linea(f, arm, b, 20 + k, g, cerrada=True)
            hand = _blob(*map(int, P(.17, ya + .03)), int(s * .05), int(s * .035), 950 + k + b, rough=.15)
            cv2.fillPoly(f, [hand], (150, 175, 220), cv2.LINE_AA); _linea(f, hand, b, 30 + k, max(1, g - 1), cerrada=True)
    elif L["cual"] == "sudadera":
        # persona de pie con sudadera turquesa, gorra rosa y pantalón café; colores planos con fibra de papel
        parts = [
            ([P(-.17, -.20), P(-.15, -.47), P(-.08, -.52), P(.08, -.52), P(.15, -.47), P(.17, -.20)], (200, 190, 120)),
            ([P(-.12, -.21), P(.12, -.21), P(.11, 0), P(.02, 0), P(0, -.12), P(-.02, 0), P(-.11, 0)], (70, 110, 150)),
        ]
        for k, (pts, col) in enumerate(parts):
            pts = np.array(pts, np.int32)
            m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [pts], 255)
            _fill_papel(f, m, col, 5 + k)
            _linea(f, pts, b, 40 + k, g, cerrada=True)
        hp = _blob(*map(int, P(0, -.60)), int(s * .065), int(s * .08), 970 + b, rough=.06)
        cv2.fillPoly(f, [hp], (95, 125, 165), cv2.LINE_AA); _linea(f, hp, b, 50, g, cerrada=True)
        cap = np.array([P(-.065, -.64), P(-.06, -.71), P(0, -.73), P(.06, -.71), P(.065, -.64)], np.int32)
        cv2.fillPoly(f, [cap], (120, 80, 220), cv2.LINE_AA); _linea(f, cap, b, 51, g, cerrada=True)
        for e in (-.025, .025):
            cv2.circle(f, tuple(map(int, P(e, -.61))), max(2, int(s * .008)), (245, 245, 245), -1, cv2.LINE_AA)
            cv2.circle(f, tuple(map(int, P(e, -.61))), max(1, int(s * .004)), (20, 20, 20), -1, cv2.LINE_AA)
        _linea(f, np.array([P(-.03, -.565), P(.03, -.565)], np.int32), b, 52, max(1, g - 1))
        _linea(f, np.array([P(-.06, -.40), P(.06, -.40), P(.05, -.30), P(-.05, -.30)], np.int32), b, 53, max(1, g - 1), cerrada=True)

def arbustos(f, L, i, W, H):
    """Arbustos de papel recortado (verde, rosa, azul) que brotan del borde de abajo, a 12 fps."""
    b = i // 2
    li = i - L.get("f0", 0)
    cols = [(110, 190, 140), (150, 140, 225), (190, 170, 120), (120, 200, 170), (160, 150, 230), (110, 190, 140)]
    c = _G[4]
    n = max(9, int(round(9 * W / c)))               # en 16:9 hacen falta más arbustos para cubrir el ancho
    for k in range(n):
        t0 = k * 1.2 * (9 / n)
        p = min(1, max(0, (li - t0) / 6))
        if p <= 0:
            continue
        x = (k + .5) / n * W + (k % 2) * 20
        rr = c * (.07 + .02 * (k % 3)) * (.4 + .6 * p)
        cy = _Y(L.get("y", 1.0)) + rr * .35
        pts = _blob(int(x), int(cy), int(rr), int(rr * .7), 400 + k + b, n=14, rough=.22)
        m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [pts], 255)
        _fill_papel(f, m, cols[k % len(cols)], 7 + k)
        cv2.polylines(f, [_wob(pts, b + k, 1.5)], True, (25, 25, 28), 3, cv2.LINE_AA)

def vaso(f, L, i, W, H):
    """Vaso dibujado a mano (contorno negro que hierve) con líquido de papel kraft que sube o baja."""
    b = i // 2
    cx, cy, h = _X(L["x"]), _Y(L["y"]), L["h"] * _G[4] * _kf(L.get("s", 1.0), i / max(1, L.get("dur", 60) - 1))
    w_top, w_bot = h * .62, h * .48
    nv = np.array(L.get("nivel", [[0, .6]]), np.float32)
    lv = float(np.interp(i, nv[:, 0], nv[:, 1]))
    yt, yb = cy - h / 2, cy + h / 2
    ys = yb - lv * h * .92
    wl = w_bot + (w_top - w_bot) * (yb - ys) / h
    r = np.random.RandomState(b)
    surf = [(cx - wl / 2 + k * wl / 8, ys + math.sin(k * 1.7 + b) * h * .015) for k in range(9)]
    liq = np.array(surf + [(cx + w_bot / 2, yb), (cx - w_bot / 2, yb)], np.int32)
    m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [liq], 255)
    _fill_papel(f, m, KRAFT, 11, amp=4)
    burb = (int(cx + h * .08), int(ys - h * .05))
    cv2.circle(f, burb, int(h * .03), (25, 25, 28), 2, cv2.LINE_AA)
    out = np.array([(cx - w_top / 2, yt), (cx - w_bot / 2, yb), (cx + w_bot / 2, yb), (cx + w_top / 2, yt)], np.float32)
    dense = []
    for a, c in zip(out[:-1], out[1:]):
        for t in np.linspace(0, 1, 8, endpoint=False):
            dense.append(a + (c - a) * t)
    dense.append(out[-1])
    top = [out[-1] + (out[0] - out[-1]) * t for t in np.linspace(0, 1, 8)]
    cv2.polylines(f, [_wob(dense, b, 2.2)], False, (18, 18, 20), max(3, int(h * .018)), cv2.LINE_AA)
    cv2.polylines(f, [_wob(top, b + 7, 2.2)], False, (18, 18, 20), max(3, int(h * .016)), cv2.LINE_AA)

def recorte(f, L, i, W, H):
    li = i - L.get("f0", 0)
    dx, dy = L.get("mov", [0, 0])
    cx, cy = _X(L["x"] + dx * li), _Y(L["y"] + dy * li)
    pts = _blob(int(cx), int(cy), int(L["r"] * _G[4]), int(L["r"] * _G[4] * .55), 500 + L.get("seed", 0), n=16, rough=.35)
    m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [pts], 255)
    _fill_papel(f, m, _hex(L.get("color", "#b4998c")), 13)

def apilado(f, L, i, W, H):
    """La misma frase repetida y apilada (medido: 3 copias, una cada 3 cuadros, corrida +0.008 en x)."""
    li = i - L.get("f0", 0)
    n = min(L.get("n", 3), 1 + li // L.get("cada", 3))
    for k in range(n):
        texto(f, dict(L, x=L["x"] + k * L.get("dx", .008), y=L["y"] + k * L.get("dy", .045), font="sans"), i, W, H)

# ----------------------------------------------------------------------------- escena
def cp_collage(R, s, i, k):
    global _G
    W, H = R.W, R.H
    _G = _lienzo(W, H, s)
    R._cp_dur = s["dur"]
    g = s["_start"] + i
    fondo = s.get("fondo", "papel")
    if fondo == "papel":
        f = papel(W, H, g)
    elif fondo == "fieltro":
        pn = s.get("panel", [.03, .05, .955, .95])
        if _G[2] != W or _G[3] != H:                 # el panel va dentro del lienzo
            pn = [_X(pn[0]) / W, _Y(pn[1]) / H, _X(pn[2]) / W, _Y(pn[3]) / H]
        f = fieltro(W, H, *pn)
    else:
        f = _cover(_fuente_frame(R, fondo, s.get("in", 0) + i / R.fps), W, H)
    for L in s.get("capas", []):
        if not (L.get("f0", 0) <= i < L.get("f1", 10 ** 6)):
            continue
        ty = L["tipo"]
        if ty == "marco":
            marco(R, f, L, i, W, H)
        elif ty == "texto":
            texto(f, L, i, W, H)
        elif ty == "apilado":
            apilado(f, L, i, W, H)
        elif ty == "personaje":
            personaje(f, L, i, W, H)
        elif ty == "arbustos":
            arbustos(f, L, i, W, H)
        elif ty == "vaso":
            vaso(f, dict(L, dur=s["dur"]), i, W, H)
        elif ty == "recorte":
            recorte(f, L, i, W, H)
        elif ty == "dibujo":
            dibujo(f, L, i - L.get("f0", 0), _G[0], _G[1], _G[2], _G[3])
    return f

SHOTS = {"cp_collage": cp_collage}
GFX = {}
TRANS = {}
POST = {}
