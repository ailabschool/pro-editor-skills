"""pv_palabra_viaje: «B-roll de viaje con una palabra al centro» (referencias DdNV-5dRAqI y Df_HqhsOl46).

Registra:
  POST  pv_pelicula  etalonaje de película (sombras verde-cian, altas crema, negros levantados, blancos topados,
                     suavizado, halación, grano, viñeta, destello de luz opcional y cámara en mano opcional).
  GFX   pv_nota      gancho «nota de rescate»: bloque de palabras apretadas de tamaños, pesos y tipografías
                     distintas que se arma palabra por palabra; una palabra puede ciclar tipografías cada 2 cuadros.
  GFX   pv_palabra   una sola palabra centrada que cambia en seco al ritmo de la voz (global, cruza cortes).

Ambos GFX van con "over_finish": true (blanco/negro puro sobre el etalonaje), como en el original.
Medidas en references/DdNV-5dRAqI/analisis.md.
"""
import os, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

def _fdir():
    base = getattr(PE, "FONTS", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts"))
    return base

# ----------------------------------------------------------------------------- tipografías
# clave -> (archivo, peso variable de Inter o None, inclinación sintética)
FONTS = {
    "sans":      ("Inter-var.ttf", 700, 0.0),     # Helvetica-like bold (texto base del original)
    "sans_xb":   ("Inter-var.ttf", 800, 0.0),     # más pesada (Df_H)
    "sans_bk":   ("Inter-var.ttf", 900, 0.0),
    "sans_md":   ("Inter-var.ttf", 600, 0.0),
    "display":   ("pv/Righteous-Regular.ttf", None, 0.0),   # rótulo geométrico (estado 2 del ciclo)
    "pixel":     ("pv/VT323-Regular.ttf", None, 0.0),       # mono de píxel (estado 3)
    "mono":      ("pv/IBMPlexMono-Bold.ttf", None, 0.0),    # monoespaciada de máquina
    "dingbat":   ("pv/DejaVuSans.ttf", None, 0.0),          # símbolos (estado 4)
    "simbolos":  ("pv/DejaVuSans.ttf", None, 0.0),          # símbolos que tú escribes, sin sustituir letras
    "slab":      ("pv/AlfaSlabOne-Regular.ttf", None, 0.0), # serif de losa (estado 5)
    "italic":    ("pv/AlfaSlabOne-Regular.ttf", None, 0.28),# itálica gruesa (estado 6, inclinación sintética)
    "serif":     ("PTSerif-Bold.ttf", None, 0.0),
    # equivalentes libres más cercanos a los seis estados del ciclo de «music» (los usa sr_subtitulo por defecto)
    "fina":      ("pv/ElsieSwashCaps-Regular.ttf", None, 0.0),  # estado 2: serif de trazo finísimo con remates
    "consola":   ("pv/PressStart2P-Regular.ttf", None, 0.0),    # estado 3: píxel ancho de consola
    "blanda":    ("pv/YoungSerif-Regular.ttf", None, 0.0),      # estado 5: serif blanda
    "rotulo":    ("pv/OleoScript-Bold.ttf", None, 0.0),         # estado 6: manuscrita gruesa de rótulo
}
# orden medido del ciclo de «music» en DdNV (cuadros 30-79): 2 cuadros por estado, periodo 12
CYCLE = ["sans", "display", "pixel", "dingbat", "slab", "italic"]
DING = "≉✱∗·-✕⌋♪⁂※⊹✳"

_fc, _xr, _wc = {}, {}, {}

def _font(key, px):
    k = (key, px)
    if k not in _fc:
        fn, wt, _ = (key, None, 0.0) if str(key).lower().endswith((".ttf", ".otf")) else FONTS.get(key, FONTS["sans"])
        f = ImageFont.truetype(os.path.join(_fdir(), fn), px)
        if wt is not None:
            try:
                f.set_variation_by_axes([32 if px >= 32 else 14, wt])
            except Exception:
                pass
        _fc[k] = f
    return _fc[k]

def _xratio(key):
    """alto de x / px de la fuente (para dimensionar por alto de x, que es lo que se mide en el reel)."""
    if key not in _xr:
        f = _font(key, 200)
        ch = "x" if key not in ("dingbat", "simbolos") else "✕"
        bb = f.getbbox(ch)
        _xr[key] = max((bb[3] - bb[1]) / 200.0, 0.2)
    return _xr[key]

def _dingify(text):
    return "".join(DING[(ord(c) * 7 + i * 3) % len(DING)] for i, c in enumerate(text))

def word_rgba(text, key, xh_px, color="#ffffff", tracking=-0.05, sh_sigma=0.0, sh_op=0.0, sh_dy=0.0):
    """BGRA del texto + (x_ink0, baseline_y, x_ink1) dentro de la imagen. xh_px = alto de x deseado en px."""
    ck = (text, key, int(round(xh_px)), color, tracking, sh_sigma, sh_op, sh_dy)
    if ck in _wc:
        return _wc[ck]
    t = _dingify(text) if key == "dingbat" else text
    px = max(6, int(round(xh_px / _xratio(key))))
    f = _font(key, px)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in t:
        xs.append(x)
        x += f.getlength(ch) + tr
    w = int(x - tr) + 4
    asc, desc = f.getmetrics()
    slant = 0.0 if str(key).lower().endswith((".ttf", ".otf")) else FONTS.get(key, FONTS["sans"])[2]
    pad = int(sh_sigma * 3 + abs(sh_dy) + slant * asc) + 6
    im = Image.new("L", (w + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(t, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im, np.uint8)
    base = pad + asc
    if slant:
        M = np.float32([[1, -slant, slant * base], [0, 1, 0]])
        a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
    cols = np.nonzero(a.max(0) > 40)[0]
    x0i, x1i = (int(cols[0]), int(cols[-1])) if len(cols) else (pad, pad + w)
    af = a.astype(np.float32) / 255
    out = np.zeros(a.shape + (4,), np.float32)
    col = np.array(PE.hex2bgr(color) if PE else (255, 255, 255), np.float32)
    if sh_sigma > 0 and sh_op > 0:
        sh = cv2.GaussianBlur(af, (0, 0), sh_sigma)
        if sh_dy:
            sh = np.roll(sh, int(round(sh_dy)), 0)
        out[..., 3] = np.clip(sh * sh_op * 1.6, 0, sh_op)
    out[..., :3] = col * af[..., None]
    out[..., 3] = out[..., 3] * (1 - af) + af
    res = np.dstack([np.clip(out[..., :3], 0, 255), out[..., 3:] * 255]).astype(np.uint8)
    _wc[ck] = (res, x0i, base, x1i)
    return _wc[ck]

def _paste(dst, rgba, x0, y0):
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x1 <= max(0, x0) or y1 <= max(0, y0):
        return
    src = rgba[sy:sy + y1 - max(0, y0), sx:sx + x1 - max(0, x0)]
    a = src[..., 3:4].astype(np.float32) / 255
    roi = dst[max(0, y0):y1, max(0, x0):x1].astype(np.float32)
    dst[max(0, y0):y1, max(0, x0):x1] = (roi * (1 - a) + src[..., :3].astype(np.float32) * a).astype(np.uint8)

# ----------------------------------------------------------------------------- formato
def _cuadro(W, H, g):
    """El estilo se midió en 1:1. En 16:9 y 9:16 las medidas (x, y, xh) se leen sobre un cuadrado de lado corto
    D colocado en el cuadro: centrado a lo ancho en horizontal y, en vertical, a 0.42 del alto sobrante (dentro del
    área segura de Reels). "ancla": [ax, ay] (0-1) lo mueve. Devuelve (D, ox, oy); en 1:1 es (lado, 0, 0)."""
    D = min(W, H)
    ax, ay = g.get("ancla", [.5, .42])
    return D, (W - D) * ax, (H - D) * ay

# ----------------------------------------------------------------------------- GFX: nota de rescate
def layout_nota(words, x0=0.09, y0=0.2, maxw=0.88, base=0.055, lead=1.2, gap=0.012, key="sans", tracking=-0.05):
    """Acomodo automático (si las palabras no traen x,y): fluye en renglones apretados.
    Cada palabra: {"w", "s" (multiplica el alto de x base), "br" (salto antes), "sup" (pegada arriba, como
    superíndice), "dx" (sangría extra en fracción)}. Devuelve la lista con x (izquierda de la tinta) e y (línea base)."""
    W = 1000.0
    out, line, x, y = [], [], x0, y0
    def flush(line, y):
        if not line:
            return y
        hmax = max(w_["xh"] for w_ in line if not w_.get("sup")) if any(not w_.get("sup") for w_ in line) else line[0]["xh"]
        bl = y + hmax
        for w_ in line:
            w_["y"] = bl - (hmax - w_["xh"]) if w_.get("sup") else bl
        return bl + hmax * (lead - 1) + 0.004
    for wd in words:
        w = dict(wd)
        w["xh"] = base * w.get("s", 1.0)
        k = w.get("font", key)
        rg, a0, bl, a1 = word_rgba(w["w"], k, w["xh"] * W, tracking=w.get("tracking", tracking))
        ww = (a1 - a0) / W
        if w.get("br") or (line and x + ww > x0 + maxw):
            y = flush(line, y)
            line, x = [], x0 + w.get("dx", 0.0)
        elif not line:
            x += w.get("dx", 0.0)
        w["x"] = x
        x += ww + gap * w.get("s", 1.0)
        line.append(w)
        out.append(w)
    flush(line, y)
    for w in out:
        w.pop("xh", None)
    return out

def gfx_nota(frame, g, lf, W, H, seed, R):
    """{"type":"pv_nota","over_finish":true,"color":"#fff","tracking":-0.05,"shadow":[sigma_frac,op],
        "words":[{"w":"alguien","f":2,"x":0.094,"y":0.212,"xh":0.055,"font":"sans","cycle":false}, ...],
        "cycle_frames":2,"cycle":["sans","display","pixel","dingbat","slab","italic"]}
    x = borde izquierdo de la tinta (o "+0.01": pegada a la tinta de la palabra anterior), y = línea base,
    xh = alto de x (todo en fracción del cuadro)."""
    words = g["words"]
    if words and "x" not in words[0]:
        lay = g.get("layout", {})
        words = g["words"] = [dict(w, xh=lay.get("base", 0.055) * w.get("s", 1.0)) for w in
                              (dict(a, **b) for a, b in zip(words, layout_nota(words, **lay)))]
    col = g.get("color", "#ffffff")
    tr = g.get("tracking", -0.05)
    sh = g.get("shadow", [0.0, 0.0])
    cyc = g.get("cycle", CYCLE)
    cf = max(1, int(g.get("cycle_frames", 2)))
    D, ox, oy = _cuadro(W, H, g)
    if "_x" not in words[0]:      # resuelve x relativas: "+0.01" = donde terminó la tinta de la palabra anterior + 0.01
        prev_end = 0.0
        for w in words:
            k0 = w.get("font", g.get("font", "sans"))
            x = w.get("x", "+0.01")
            x = prev_end + float(x) if isinstance(x, str) else x
            rg, a0, bl, a1 = word_rgba(w["w"], k0, w.get("xh", 0.055) * D, col, w.get("tracking", tr))
            w["_x"] = x
            prev_end = x + (a1 - a0) / D
    for w in words:
        f0 = w.get("f", 0)
        if lf < f0:
            continue
        key = w.get("font", g.get("font", "sans"))
        if w.get("cycle"):
            key = cyc[((lf - f0) // cf) % len(cyc)]
        xh = w.get("xh", 0.055) * D
        rg, a0, bl, a1 = word_rgba(w["w"], key, xh, w.get("color", col), w.get("tracking", tr), sh[0] * D, sh[1], sh[0] * D * 0.25)
        _paste(frame, rg, ox + w["_x"] * D - a0, oy + w["y"] * D - bl)

# ----------------------------------------------------------------------------- GFX: palabra centrada
def gfx_palabra(frame, g, lf, W, H, seed, R):
    """{"type":"pv_palabra","over_finish":true,"start":80,"dur":240,
        "words":[[0,"aprender"],[5,"es"],...],   # cuadro relativo a start: cada palabra dura hasta la siguiente
        "xh":0.058,"y":0.502,"font":"sans","tracking":-0.05,"color":"#fff","shadow":[0.012,0.22],"max_w":0.86}
    y = centro vertical de la banda del alto de x. Corte seco, sin entrada ni salida (medido)."""
    cur, ccol = None, None
    for ev in g["words"]:          # [cuadro, "palabra"] o [cuadro, "palabra", "#ff7a1a"] (color propio)
        if ev[0] <= lf:
            cur, ccol = ev[1], (ev[2] if len(ev) > 2 else None)
        else:
            break
    if not cur:
        return
    sh = g.get("shadow", [0.012, 0.22])
    D = min(W, H)                  # tamaños sobre el lado corto: la palabra mide lo mismo en 1:1, 16:9 y 9:16
    xh = g.get("xh", 0.058) * D
    key = g.get("font", "sans")
    tr = g.get("tracking", -0.05)
    color = ccol or g.get("color", "#ffffff")
    rg, a0, bl, a1 = word_rgba(cur, key, xh, color, tr, sh[0] * D, sh[1], sh[0] * D * 0.25)
    mw = g.get("max_w", 0.86) * W
    if a1 - a0 > mw:     # palabra larguísima: se reduce para que quepa
        xh *= mw / (a1 - a0)
        rg, a0, bl, a1 = word_rgba(cur, key, xh, color, tr, sh[0] * D, sh[1], sh[0] * D * 0.25)
    cx = g.get("x", 0.5) * W
    _paste(frame, rg, cx - (a0 + a1) / 2, g.get("y", 0.502) * H + xh / 2 - bl)

# ----------------------------------------------------------------------------- POST: película
_lut, _vig, _grain = {}, {}, {}

def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)  # BGR

def _tone_lut(p):
    key = repr(sorted((k, str(v)) for k, v in p.items() if k in ("shadows", "mids", "highs", "mix", "blacks", "whites", "gamma")))
    if key not in _lut:
        xs = np.linspace(0, 1, 256, dtype=np.float32)
        s, m, h = _hex(p.get("shadows", "#16302a")), _hex(p.get("mids", "#7f7b4c")), _hex(p.get("highs", "#e6d69c"))
        # mapa de degradado en 3 paradas: sombras (0) -> medios (0.5) -> altas (1)
        a = np.clip(xs * 2, 0, 1)[:, None]
        b = np.clip(xs * 2 - 1, 0, 1)[:, None]
        tone = np.where(xs[:, None] < 0.5, s * (1 - a) + m * a, m * (1 - b) + h * b)
        _lut[key] = np.clip(tone, 0, 255).astype(np.uint8).reshape(256, 1, 3)
    return _lut[key]

def _giros(f, p):
    """Giros de color de película, antes de la curva y solo donde manda ese color (0 = sin cambio):
    "azules" 0–1 lleva el azul de cielo a turquesa; "verdes" 0–1 lleva el verde de follaje a oliva dorado."""
    az, ve = p.get("azules", 0), p.get("verdes", 0)
    if not az and not ve:
        return f
    b, g, r = cv2.split(f)
    if az:
        d = cv2.subtract(b, cv2.max(r, g))
        g = cv2.add(g, cv2.convertScaleAbs(d, alpha=0.8 * az))
        r = cv2.subtract(r, cv2.convertScaleAbs(d, alpha=0.3 * az))
    if ve:
        d = cv2.subtract(g, cv2.max(r, b))
        r = cv2.add(r, cv2.convertScaleAbs(d, alpha=0.9 * ve))
        b = cv2.subtract(b, cv2.convertScaleAbs(d, alpha=0.4 * ve))
    return cv2.merge([b, g, r])

def _tapa(f, p, i, s, W, H, R):
    """Difumina marcas o rótulos que trae la toma. "tapa": [[u, v, ancho, alto], ...] en fracción de la TOMA (0–1), así
    cae en su lugar en cualquier formato y encuadre. Si la marca se mueve: {"camino": [[cuadro, u, v], ...], "tam": [ancho,
    alto]} la sigue por esos puntos; "fuerza" (0.9) es el desenfoque: en marcas grandes usa 0.25–0.4 para que no se note."""
    sh, sw = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0)).shape[:2]
    q = min(1.0, i / max(1.0, s.get("dur", 1) - 1.0))
    cam = s.get("cam", {})
    e = PE.EASE[cam.get("ease", "linear")](q)
    c = PE.quad(sw, sh, W, H, PE.kf(cam.get("s", 1.0), e), PE.kf(cam.get("x", 0), e), PE.kf(cam.get("y", 0), e))
    (x0, y0), bw, bh = c[0], c[1][0] - c[0][0], c[3][1] - c[0][1]
    for t in p["tapa"]:
        fz = 0.9
        if isinstance(t, dict):
            fz = t.get("fuerza", 0.9)
            c_ = np.array(t["camino"], np.float64)
            t = [np.interp(i, c_[:, 0], c_[:, 1]), np.interp(i, c_[:, 0], c_[:, 2])] + list(t["tam"])
        u, v = t[:2]
        cx, cy, a, b = x0 + u * bw, y0 + v * bh, max(2.0, t[2] * bw / 2), max(2.0, t[3] * bh / 2)
        m = int(max(a, b) * 0.6) + 4
        X0, Y0, X1, Y1 = int(max(0, cx - a - m)), int(max(0, cy - b - m)), int(min(W, cx + a + m)), int(min(H, cy + b + m))
        if X1 - X0 < 3 or Y1 - Y0 < 3:
            continue
        roi = f[Y0:Y1, X0:X1]
        bl = cv2.GaussianBlur(roi, (0, 0), max(1.5, min(a, b) * fz))
        ma = np.zeros(roi.shape[:2], np.float32)
        cv2.ellipse(ma, (int(cx - X0), int(cy - Y0)), (int(a * 1.15), int(b * 1.25)), 0, 0, 360, 1.0, -1)
        ma = cv2.GaussianBlur(ma, (0, 0), max(1.2, min(a, b) * 0.35))[..., None]
        f[Y0:Y1, X0:X1] = (roi * (1 - ma) + bl * ma).astype(np.uint8)
    return f

def _match_lut(p, s, R):
    """LUT BGR (256,1,3): p2/p50/p98 de cada canal del plano (cuadro central de la fuente) -> sombras/medios/altas."""
    key = ("m", str(s.get("src")), s.get("in", 0), s.get("dur"), p.get("shadows"), p.get("mids"), p.get("highs"), str(p.get("pct", (2, 50, 98))),
           p.get("azules", 0), p.get("verdes", 0))
    if key not in _lut:
        src = R.source(s["src"]).frame(s.get("in", 0) + s.get("dur", 24) / 2 / R.fps * s.get("speed", 1.0))
        sm = _giros(cv2.resize(src, (256, 256), interpolation=cv2.INTER_AREA), p)
        tgt = [_hex(p.get("shadows", "#16302a")), _hex(p.get("mids", "#7f7b4c")), _hex(p.get("highs", "#e6d69c"))]
        xs = np.arange(256, dtype=np.float32)
        ch = []
        for c in range(3):
            a = np.percentile(sm[..., c], p.get("pct", (2, 50, 98))).astype(np.float32)
            a = np.maximum.accumulate(a + np.array([0, 1, 2], np.float32))
            ys = [tgt[0][c], tgt[1][c], tgt[2][c]]
            # tramos lineales entre anclas + extrapolación suave en los extremos
            y = np.interp(xs, [0, a[0], a[1], a[2], 255],
                          [max(0, ys[0] - (ys[1] - ys[0]) * a[0] / max(a[1] - a[0], 1)), ys[0], ys[1], ys[2],
                           min(255, ys[2] + (ys[2] - ys[1]) * (255 - a[2]) / max(a[2] - a[1], 1) * 0.5)])
            y = cv2.GaussianBlur(y.reshape(1, -1), (0, 0), 6).ravel()
            ch.append(np.clip(y, 0, 255))
        _lut[key] = np.stack(ch, 1).astype(np.uint8).reshape(256, 1, 3)
    return _lut[key]

def _levels(bk, wh, gamma):
    key = ("lv", round(bk, 2), round(wh, 2), gamma)
    if key not in _lut:
        xs = np.linspace(0, 1, 256)
        y = bk + np.power(xs, 1 / gamma) * (wh - bk)
        _lut[key] = np.clip(y, 0, 255).astype(np.uint8)
    return _lut[key]

def _shake(i, amp, seed):
    """deriva de cámara en mano: suma de senos (suave, sin estado)."""
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6.283, 6)
    t = i / 24.0
    dx = amp * (0.6 * np.sin(2 * np.pi * 0.7 * t + ph[0]) + 0.3 * np.sin(2 * np.pi * 1.9 * t + ph[1]) + 0.1 * np.sin(2 * np.pi * 4.3 * t + ph[2]))
    dy = amp * (0.6 * np.sin(2 * np.pi * 0.5 * t + ph[3]) + 0.3 * np.sin(2 * np.pi * 1.6 * t + ph[4]) + 0.1 * np.sin(2 * np.pi * 3.7 * t + ph[5]))
    return dx, dy

def post_pelicula(f, p, i, s, R):
    """{"type":"pv_pelicula", "shadows":"#16302a","mids":"#7f7b4c","highs":"#e6d69c" (colores medidos del
        original en p2/p50/p98), "match":true (curva por canal; false = mapa de degradado con "mix"),
        "azules":0–1 (cielo a turquesa),"verdes":0–1 (follaje a oliva),"tapa":[[u,v,ancho,alto]] (difumina marcas de la toma),
        "tono":0–0.5 (virado parcial a sombras-medios-altas: une los tonos sueltos),
        "sat":1.0,"blacks":0,"whites":1,"gamma":1.0 (niveles extra opcionales),"soft":1.1,"halation":0.18,"bloom":0.12,
        "grain":0.035,"vignette":0.28, "shake":0 (px a 1080; 6-14 = en mano), "mblur":0,
        "leak":{"start":0,"dur":20,"color":"#ff9a3c","x":0.85,"y":0.15,"amt":0.6}}"""
    H, W = f.shape[:2]
    k = H / 1080.0
    if p.get("tapa"):
        f = _tapa(np.ascontiguousarray(f), p, i, s, W, H, R)
    # cámara en mano (antes del etalonaje, como en el material original)
    amp = p.get("shake", 0) * k
    if amp > 0:
        dx, dy = _shake(i, amp, zlib.crc32(str(s.get("src")).encode()) % 997)
        dx2, dy2 = _shake(i - 1, amp, zlib.crc32(str(s.get("src")).encode()) % 997)
        sc = 1 + 2.2 * amp / W
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0.0, sc)
        M[0, 2] += dx
        M[1, 2] += dy
        f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT_101)
        mb = p.get("mblur", 0.6)
        v = np.hypot(dx - dx2, dy - dy2) * mb
        if v > 1.5:
            f = PE.dir_blur(f, int(v), float(np.degrees(np.arctan2(dy - dy2, dx - dx2))))
    if p.get("soft", 1.1) > 0:
        f = cv2.GaussianBlur(f, (0, 0), p.get("soft", 1.1) * k)
    # tono. "match" (por defecto): curva de 3 puntos por canal que lleva el p2/p50/p98 de cada canal del plano
    # a los colores medidos de sombras/medios/altas del original. Si no, mapa de degradado mezclado ("mix").
    f = _giros(f, p)
    if p.get("match", True):
        f = cv2.LUT(f, _match_lut(p, s, R))
    else:
        lut = _tone_lut(p)
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        tone = cv2.LUT(cv2.merge([gray, gray, gray]), lut)
        mix = p.get("mix", 0.42)
        f = cv2.addWeighted(f, 1 - mix, tone, mix, 0)
    tn = p.get("tono", 0)
    if tn > 0:      # virado parcial: junta los tonos sueltos de la toma en la gama sombras-medios-altas del plano
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, 1 - tn, cv2.LUT(cv2.merge([gray, gray, gray]), _tone_lut(p)), tn, 0)
    sat = p.get("sat", 1.25)
    if sat != 1:
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat)
        f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    bk, wh = p.get("blacks", 0.0) * 255, p.get("whites", 1.0) * 255
    if bk > 0 or wh < 255 or p.get("gamma", 1.0) != 1.0:
        f = cv2.LUT(f, _levels(bk, wh, p.get("gamma", 1.0)))
    # halación (rojo-naranja alrededor de las altas) + bloom, a 1/4 de resolución
    hl, bl = p.get("halation", 0.18), p.get("bloom", 0.12)
    if hl > 0 or bl > 0:
        small = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        hi = cv2.subtract(small, (int(wh * 0.78),) * 3 + (0,))
        hi = cv2.GaussianBlur(hi, (0, 0), 5 * k)
        lum = cv2.cvtColor(hi, cv2.COLOR_BGR2GRAY).astype(np.float32)
        add = (lum[..., None] * np.array([0.35, 0.6, 1.0], np.float32) * hl * 3.0 + hi.astype(np.float32) * bl * 2.0)
        add = cv2.resize(np.clip(add, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.add(f, add)
    # destello de luz (light leak) opcional
    lk = p.get("leak")
    if lk and lk.get("start", 0) <= i < lk.get("start", 0) + lk.get("dur", 24):
        q = (i - lk.get("start", 0)) / max(1, lk.get("dur", 24))
        env = np.sin(np.pi * q) * lk.get("amt", 0.6)
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        cx = (lk.get("x", 0.85) + 0.15 * (q - 0.5)) * W / 4
        cy = lk.get("y", 0.15) * H / 4
        r = lk.get("r", 0.45) * W / 4
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None] * env * _hex(lk.get("color", "#ff9a3c"))
        f = cv2.add(f, cv2.resize(np.clip(m, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
    # viñeta
    v = p.get("vignette", 0.28)
    if v > 0:
        kk = (W, H, v)
        if kk not in _vig:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
            m = 1 - v * np.clip((d - .3) / .7, 0, 1) ** 1.5
            _vig[kk] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
        f = cv2.multiply(f, _vig[kk], scale=1 / 255)
    # grano (8 placas precalculadas, grano de 2 px)
    ga = p.get("grain", 0.035)
    if ga > 0:
        kk = (W, H)
        if kk not in _grain:
            rng = np.random.default_rng(7)
            pl = []
            for _ in range(8):
                n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
                n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
                pl.append(np.clip(128 + n * 50, 0, 255).astype(np.uint8))
            _grain[kk] = pl
        n = _grain[kk][(i * 5 + 3) % 8]
        amt = ga * 255 / 50
        f = cv2.addWeighted(f, 1.0, cv2.merge([n, n, n]), amt, -128 * amt)
    return f

SHOTS = {}
GFX = {"pv_nota": gfx_nota, "pv_palabra": gfx_palabra}
TRANS = {}
POST = {"pv_pelicula": post_pelicula}
