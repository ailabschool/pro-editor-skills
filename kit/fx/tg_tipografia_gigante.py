"""Montaje cinematográfico con tipografía gigante (referencia DcGS94iz3xD).
Prefijo tg_. Todo lo nuevo vive aquí (no toca proedit.py).

GFX   tg_palabra        palabra roja que llena el alto del cuadro (Inter Bold estirada 2.85x a lo alto)
POST  tg_pop            destello de 1 cuadro "quemado": rojo -> amarillo -> blanco (ganancia por canal x4-5)
POST  tg_hicon          negativo de alto contraste: negro, medios azules, bordes amarillo/azul desfasados, lente redondeada
POST  tg_latigo         barrido (whip) con desenfoque de movimiento y aberración cromática
POST  tg_velo           velo claro de 1 cuadro (lavado rosado ~60 %)
POST  tg_lente          viñeta circular fuerte de lente macro sobre pantallas
POST  tg_dobleexp       doble exposición de tipografía clara sobre el plano (tinte naranja)
SHOTS tg_ojo            ojo macro generado con el reflejo de una pantalla en el iris
SHOTS tg_ui             interfaces de editor originales (timeline, nodos, dock, ruedas, scopes, vectorscopio, curva, herramientas, celular)
SHOTS tg_reloj          reloj despertador sobre una mesa con plantas
SHOTS tg_noche          exterior nocturno casi negro con luces desenfocadas
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(os.path.dirname(_HERE), "fonts")
_cache = {}

def _inter(px, wt=700):
    key = ("inter", px, wt)
    if key not in _cache:
        f = ImageFont.truetype(os.path.join(_FONTS, "Inter-var.ttf"), px)
        f.set_variation_by_axes([32 if px >= 32 else 14, wt])
        _cache[key] = f
    return _cache[key]

def _lin(c, a, b=0.0):
    """a*c + b con saturación 0..255 (cv2.convertScaleAbs devolvería |valor| y voltea los negativos)."""
    return cv2.addWeighted(c, a, c, 0, b)

def _hex(h):
    h = h.lstrip("#"); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

# ============================================================== GFX: palabra gigante
def palabra_mascara(word, W, H, g):
    """Máscara uint8 (H, W) de la palabra: alto = top..bottom del cuadro, ancho natural x xscale, tope maxw."""
    key = ("pal", word, W, H, g.get("top", 0.0), g.get("bottom", .992), g.get("xscale", .37), g.get("maxw", .985),
           g.get("x", .5), g.get("wt", 700), g.get("tracking", -0.05), g.get("xscale_min", .22), g.get("ancla_y", .5))
    if key in _cache:
        return _cache[key]
    px = 600
    f = _inter(px, g.get("wt", 700))
    tr = g.get("tracking", -0.05) * px
    widths = [f.getlength(c) for c in word]
    tw = int(sum(widths) + tr * (len(word) - 1)) + px
    im = Image.new("L", (tw, int(px * 2.2)), 0)
    d = ImageDraw.Draw(im)
    x = px * .3
    for c, w_ in zip(word, widths):
        d.text((x, px * .6), c, font=f, fill=255); x += w_ + tr
    a = np.asarray(im)
    # alto de referencia = altura de mayúscula (H), no la del acento: se mide con "H"
    hb = f.getbbox("H"); cap = hb[3] - hb[1]
    cols = np.nonzero(a.max(0) > 0)[0]; rows = np.nonzero(a.max(1) > 0)[0]
    a = a[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    base_top = int(px * .6 + hb[1]) - rows[0]           # fila de la línea de mayúsculas dentro del recorte
    th = (g.get("bottom", .992) - g.get("top", 0.0)) * H  # alto de mayúscula en pantalla
    sy = th / cap
    y_off = base_top * sy
    if g.get("acentos", True) and a.shape[0] > cap * 1.02:   # tilde, ¿ o Ñ: se encoge todo para que quepa en el alto
        sy = th / a.shape[0]; y_off = 0
    nw = a.shape[1] * sy * g.get("xscale", .37)
    nw = min(nw, g.get("maxw", .985) * W)
    nh = a.shape[0] * sy
    y_top = g.get("top", 0.0) * H
    if W / float(H) < 1.3:      # vertical o cuadrado: la palabra llena el ANCHO; si para caber a todo el alto habría que
        xs_min = g.get("xscale_min", .22)          # aplastarla más que xscale_min, se baja el alto y se centra
        if nw / (a.shape[1] * sy) < xs_min:
            k = nw / (a.shape[1] * sy * xs_min)
            sy *= k; nh = a.shape[0] * sy
            y_top += th * (1 - k) * g.get("ancla_y", .5); y_off *= k
    r = cv2.resize(a, (max(int(nw), 1), max(int(nh), 1)), interpolation=cv2.INTER_AREA)
    m = np.zeros((H, W), np.uint8)
    y0 = int(y_top - y_off)
    x0 = int(g.get("x", .5) * W - nw / 2)
    ys0, xs0 = max(y0, 0), max(x0, 0)
    ys1, xs1 = min(y0 + r.shape[0], H), min(x0 + r.shape[1], W)
    if ys1 > ys0 and xs1 > xs0:
        m[ys0:ys1, xs0:xs1] = r[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    if g.get("melt", .8):        # bordes ligeramente "derretidos" como en el original (compresión + suavizado)
        m = cv2.GaussianBlur(m, (0, 0), g.get("melt", .8))
    _cache[key] = m
    return m

def g_palabra(frame, g, lf, W, H, seed, R):
    m = palabra_mascara(g["w"], W, H, g)
    a = cv2.merge([m, m, m])
    col = np.full_like(frame, _hex(g.get("color", "#fe0300")))
    op = g.get("opacity", 1.0)
    if op < 1:
        a = cv2.convertScaleAbs(a, alpha=op)
    frame[:] = (frame.astype(np.uint16) * (255 - a) // 255 + col.astype(np.uint16) * a // 255).astype(np.uint8)

# ============================================================== POST
def p_pop(f, p, i, s, R):
    """Quemado de 1 cuadro: ganancia por canal (R satura primero -> rojo, luego amarillo, luego blanco)."""
    g = p.get("gain", [4.5, 6.5, 8.0])            # B, G, R
    off = p.get("off", 22)
    ch = cv2.split(f)
    out = [_lin(c, a, -off * a) for c, a in zip(ch, g)]
    f = cv2.merge(out)
    if p.get("post", 0):          # posterizado opcional: bandas planas de color
        q = p["post"]
        f = (f // (256 // q) * (256 // q) + (128 // q)).astype(np.uint8)
        f = cv2.medianBlur(f, 5)
    return f

def _shift(c, dx, dy=0):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(c, M, (c.shape[1], c.shape[0]), borderMode=cv2.BORDER_REPLICATE)

def p_hicon(f, p, i, s, R):
    """Alto contraste tipo negativo: negro, medios azules, luces blancas, bordes de color desfasados."""
    H, W = f.shape[:2]
    gy = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    lo, hi = p.get("lo", 110), p.get("hi", 225)
    g = _lin(gy, 255 / (hi - lo), -lo * 255 / (hi - lo))
    dx = int(p.get("px", .006) * W)
    b = cv2.max(g, _lin(gy, p.get("blue", .9), -50))
    gch = _shift(g, dx)
    rch = _shift(g, 2 * dx)
    out = cv2.merge([b, gch, rch])
    if p.get("lente"):            # borde redondeado de lente (cuadros 0-1 del original)
        m = np.zeros((H, W), np.uint8)
        r = int(.08 * H)
        cv2.rectangle(m, (int(.04 * W), int(.0 * H) - r), (int(.97 * W), int(.98 * H)), 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), r * .5)
        edge = cv2.Canny(m, 20, 60)
        edge = cv2.GaussianBlur(edge, (0, 0), 3)
        out = cv2.multiply(out, cv2.merge([m] * 3), scale=1 / 255)
        out = cv2.add(out, cv2.merge([edge, cv2.convertScaleAbs(edge, alpha=.6), _shift(edge, 6)]))
        out[:, :int(.035 * W)] = (40, 200, 230)
        out[:int(.012 * H)] = (220, 40, 0)
    return out

def p_latigo(f, p, i, s, R):
    """Barrido con desenfoque direccional (fracción del ancho) y separación de canales."""
    H, W = f.shape[:2]
    amt = p.get("amt", .12)
    if isinstance(amt, list):
        n = max(p.get("dur", 2) - 1, 1); q = min((i - p.get("start", 0)) / n, 1)
        amt = amt[0] + (amt[1] - amt[0]) * q
    out = PE.dir_blur(f, amt * W, p.get("ang", 20))
    ca = int(p.get("ca", 0) * W)
    if ca:
        b, g, r = cv2.split(out)
        out = cv2.merge([_shift(b, -ca, ca // 3), g, _shift(r, ca, -ca // 3)])
    return out

def p_velo(f, p, i, s, R):
    col = np.full_like(f, _hex(p.get("color", "#f3d7cf")))
    return cv2.addWeighted(f, 1 - p.get("a", .6), col, p.get("a", .6), 0)

def p_lente(f, p, i, s, R):
    H, W = f.shape[:2]
    key = ("lente", W, H, p.get("r", .62), p.get("soft", .22), p.get("cx", .5), p.get("cy", .5))
    if key not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rn = W / 2 if W / float(H) >= 1.3 else .75 * min(W, H)     # vertical: el círculo casi toca los lados
        d = np.sqrt(((xx - p.get("cx", .5) * W) / rn) ** 2 + ((yy - p.get("cy", .5) * H) / rn) ** 2)
        m = np.clip(1 - (d - p.get("r", .62) + p.get("soft", .22)) / p.get("soft", .22), 0, 1) ** 1.5
        _cache[key] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
    return cv2.multiply(f, _cache[key], scale=1 / 255)

def p_dobleexp(f, p, i, s, R):
    """Tipografía clara en doble exposición (pantalla/aclarar) y tinte naranja."""
    H, W = f.shape[:2]
    key = ("dexp", tuple(p.get("lines", ["APRENDE", "A VER", "DE NUEVO"])), W, H)
    if key not in _cache:
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        lines = p.get("lines", ["APRENDE", "A VER", "DE NUEVO"])
        y = int(.08 * H)
        px, xl, ps, ys = int(.24 * H), .33, int(.03 * H), .88
        if W / float(H) < 1.3:                       # vertical: bloque a todo el ancho, centrado en alto
            xl = .07
            px = int(min(.2 * H, px * .88 * W / max(_inter(px, 800).getlength(ln) for ln in lines)))
            y = int(.45 * H - px * .95 * len(lines) / 2); ps = int(.032 * W); ys = (y + px * .95 * len(lines) + px * .3) / H
        for k, ln in enumerate(lines):
            fnt = _inter(px, 800)
            d.text((int(xl * W), y), ln, font=fnt, fill=255); y += int(px * .95)
        fnt = _inter(ps, 500)
        d.text((int((xl + .01) * W), int(ys * H)), p.get("small", "un manual para principiantes"), font=fnt, fill=200)
        t = np.asarray(im)
        t = cv2.GaussianBlur(t, (0, 0), 1.2)
        _cache[key] = cv2.merge([t, t, t])
    t = _cache[key]
    tint = np.full_like(f, _hex(p.get("tint", "#c4561e")))
    base = cv2.multiply(f, tint, scale=1 / 255 * 1.6)
    return cv2.add(cv2.convertScaleAbs(base, alpha=.85), cv2.multiply(t, np.full_like(f, _hex(p.get("ink", "#b65a2a"))), scale=1 / 255 * p.get("a", .7)))

# ============================================================== SHOTS: ojo macro con reflejo de pantalla
def _ruido(H, W, s, seed, amp=1.0):
    rng = np.random.RandomState(seed)
    n = rng.normal(0, 1, (max(H // s, 2), max(W // s, 2))).astype(np.float32)
    return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp

def _ojo_base(W, H, p):
    """Ojo macro (piel, esclerótica, iris, párpados, pestañas) en BGR float; adaptado de relleno_fractal.ojo_generado."""
    cx, cy, ri = p.get("cx", .5) * W, p.get("cy", .52) * H, p.get("r_iris", .085) * W
    x0, x1 = p.get("x0", .3) * W, p.get("x1", .74) * W
    Hk = H * p.get("_hk", 1.0)                       # alto de referencia de párpados y pestañas (ver s_ojo)
    hu, hl = p.get("hu", .16) * Hk, p.get("hl", .11) * Hk
    a = p.get("apertura", .85)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    xn, yn = x / W, y / H
    lum = np.clip(1.0 - .9 * np.clip((xn - .62) / .3, 0, 1) ** 1.2 - .5 * np.clip((.25 - xn) / .25, 0, 1), 0, 1.2)
    lum *= 1 - .45 * np.exp(-((yn - .14) / .1) ** 2)
    lum *= .8 + .35 * np.exp(-((xn - .55) ** 2 / .1 + (yn - .78) ** 2 / .06))
    lum = np.clip(lum + .03 * _ruido(H, W, 60, 1), 0, 1.2)
    dark, mid, light = np.array([4, 10, 40], np.float32), np.array([40, 70, 160], np.float32), np.array([110, 150, 225], np.float32)
    l3 = lum[..., None]
    skin = np.where(l3 < .55, dark + (mid - dark) * (l3 / .55), mid + (light - mid) * np.clip((l3 - .55) / .55, 0, 1))
    skin += ((_ruido(H, W, 2, 2) * 3 + _ruido(H, W, 6, 3) * 3)[..., None]) * l3
    rnd = np.random.RandomState(5)
    br = np.zeros((H, W), np.float32)
    for _ in range(1100):
        bx = rnd.uniform(.1, .85) * W; by = (rnd.triangular(-.05, .02, .2) + .03 * math.sin(bx / W * 3)) * H
        L = rnd.uniform(.03, .07) * W; ang = rnd.uniform(-.3, .1)
        cv2.line(br, (int(bx), int(by)), (int(bx + L * math.cos(ang)), int(by + L * math.sin(ang))), rnd.uniform(.3, 1), 2, cv2.LINE_AA)
    br = cv2.GaussianBlur(br, (0, 0), 1.4)[..., None]
    skin = skin * (1 - .6 * np.clip(br, 0, 1))
    scl = np.full((H, W, 3), (150, 165, 195), np.float32) * (1 - .5 * np.clip(np.abs(xn - cx / W) / .2, 0, 1) ** 1.4)[..., None]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    ang = np.arctan2(y - cy, x - cx)
    ic = np.array(p.get("iris_bgr", [40, 75, 110]), np.float32)
    irisc = ic * (1 + .25 * np.sin(ang * 47) + .15 * np.sin(ang * 13 + 1))[..., None] * (1.15 - .6 * (d / ri) ** 2)[..., None]
    eye = np.where((d < ri)[..., None], irisc, scl)
    limb = np.exp(-((d - ri) / (ri * .06)) ** 2)[..., None]
    eye = eye * (1 - .7 * limb)
    eye = np.where((d < ri * p.get("pupila", .38))[..., None], np.array([5, 5, 7], np.float32), eye)
    xs = np.arange(W, dtype=np.float32)
    u = np.clip((xs - x0) / (x1 - x0), 0, 1)
    sh = np.clip(np.sin(np.pi * u ** .9), 0, 1)
    yl = cy + hl * sh ** 1.1
    yu = yl - (hu + hl) * sh ** .75 * a
    yy = np.arange(H, dtype=np.float32)[:, None]
    inside = ((yy > yu[None]) & (yy < yl[None]) & (u[None] > 0) & (u[None] < 1)).astype(np.float32)
    inside = cv2.GaussianBlur(inside, (0, 0), 2.0)
    sh_lid = np.clip((yy - yu[None]) / (.07 * Hk), 0, 1) ** .7
    out = skin * (1 - inside[..., None]) + eye * (sh_lid * inside)[..., None]
    crease = np.zeros((H, W), np.float32)
    cv2.polylines(crease, [np.int32([(xx, yu[xx] - .08 * Hk * sh[xx] - .02 * Hk) for xx in range(int(x0), int(x1), 6)])], False, 1.0, int(.014 * Hk), cv2.LINE_AA)
    out *= 1 - .5 * cv2.GaussianBlur(crease, (0, 0), .014 * Hk)[..., None]
    lash = np.zeros((H, W), np.float32)
    for k in range(170):
        uu = rnd.uniform(.03, .98); xx = int(x0 + uu * (x1 - x0))
        L = (.02 + .03 * math.sin(math.pi * uu)) * Hk * rnd.uniform(.7, 1.2)
        an = -math.pi / 2 + (uu - .5) * 1.7 + rnd.uniform(-.2, .2)
        pts = [(xx + L * t * math.cos(an) + (L * .3 * t * t) * (1 if uu > .5 else -1), yu[xx] + L * t * math.sin(an)) for t in np.linspace(0, 1, 5)]
        cv2.polylines(lash, [np.int32(pts)], False, rnd.uniform(.4, .9), 2, cv2.LINE_AA)
    for k in range(70):
        uu = rnd.uniform(.1, .95); xx = int(x0 + uu * (x1 - x0)); L = .018 * Hk * rnd.uniform(.6, 1.3)
        an = math.pi / 2 + (uu - .5) * 1.0
        cv2.line(lash, (xx, int(yl[xx] + 4)), (int(xx + L * math.cos(an)), int(yl[xx] + 4 + L * math.sin(an))), .5, 1, cv2.LINE_AA)
    lash = cv2.GaussianBlur(lash, (0, 0), .7)[..., None]
    out = out * (1 - .85 * lash) + np.array([8, 10, 16], np.float32) * .85 * lash
    # reflejo de la pantalla del editor en el iris/pupila
    if p.get("reflejo", True):
        rw, rh = ri * 1.25, ri * .5
        rx0, ry0 = int(cx - rw * .45), int(cy - rh * .75)
        ref = np.zeros((H, W, 3), np.float32)
        cv2.rectangle(ref, (rx0, ry0), (int(rx0 + rw), int(ry0 + rh)), (120, 120, 125), -1)
        cv2.rectangle(ref, (rx0, ry0), (int(rx0 + rw), int(ry0 + rh * .12)), (235, 235, 240), -1)
        cv2.rectangle(ref, (int(rx0 + rw * .55), int(ry0 + rh * .2)), (int(rx0 + rw * .95), int(ry0 + rh * .7)), (240, 240, 245), -1)
        for k in range(5):
            cv2.rectangle(ref, (int(rx0 + rw * .05), int(ry0 + rh * (.25 + k * .13))), (int(rx0 + rw * .45), int(ry0 + rh * (.3 + k * .13))), (200, 170, 140), -1)
        cv2.rectangle(ref, (int(rx0 + rw * .62), int(ry0 + rh * .78)), (int(rx0 + rw * .72), int(ry0 + rh * .95)), (60, 140, 230), -1)
        cv2.rectangle(ref, (int(rx0 + rw * .75), int(ry0 + rh * .78)), (int(rx0 + rw * .85), int(ry0 + rh * .95)), (90, 200, 90), -1)
        # curvatura de la córnea: se deforma con un barril
        ref = cv2.GaussianBlur(ref, (0, 0), 1.2)
        msk = ((d < ri * 1.02).astype(np.float32) * inside)[..., None]
        out = out + ref * msk * .85
    spec = np.zeros((H, W), np.float32)
    cv2.ellipse(spec, (int(cx + ri * .45), int(cy - ri * .4)), (int(ri * .07), int(ri * .1)), -20, 0, 360, 1.0, -1, cv2.LINE_AA)
    spec = cv2.GaussianBlur(spec, (0, 0), 2)[..., None] * inside[..., None]
    out = out * (1 - spec) + 250 * spec
    return np.clip(out, 0, 255).astype(np.uint8)

def s_ojo(R, s, i, k):
    p = s.get("ojo", {})
    key = ("ojo", R.W, R.H, repr(sorted(p.items())))
    if key not in _cache:
        W, H = R.W, R.H
        if W / float(H) >= 1.3:
            _cache[key] = _ojo_base(W, H, p)
        else:   # vertical o cuadrado: lienzo virtual más ancho con el ojo a escala del ancho, recortado centrado en el ojo
            x0, x1 = p.get("x0", .3), p.get("x1", .74)
            Wv = int(min(1.5 * H, .94 * W / (x1 - x0))) // 2 * 2
            f = _ojo_base(Wv, H, dict(p, _hk=(Wv / 1.5) / H))
            xo = int(min(max((x0 + x1) / 2 * Wv - W / 2, 0), Wv - W))
            _cache[key] = np.ascontiguousarray(f[:, xo:xo + W])
    return _cache[key].copy()

# ============================================================== SHOTS: interfaces de editor (originales, sin marcas)
def _txt(img, s, xy, px, col=(200, 200, 200), wt=500):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.text(xy, s, font=_inter(max(int(px), 8), wt), fill=col[::-1])
    img[:] = np.asarray(im)

def _wheel(f, c, r, sat=1.0, thick=None, val=0.0):
    H, W = f.shape[:2]
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.sqrt(xx ** 2 + yy ** 2)
    hue = ((np.arctan2(yy, xx) / (2 * np.pi)) * 180 + 180).astype(np.uint8) % 180
    ring = (np.abs(d - r * .92) < (thick or r * .04)).astype(np.uint8)
    disc = (d < r * .86).astype(np.float32)
    hsv = np.dstack([hue, (np.clip(d / r, 0, 1) * 255 * sat).astype(np.uint8), np.full_like(hue, 255)])
    col = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR).astype(np.float32)
    x0, y0 = c[0] - r, c[1] - r
    sub = f[max(y0, 0):y0 + 2 * r + 1, max(x0, 0):x0 + 2 * r + 1]
    if sub.size == 0: return
    hh, ww = sub.shape[:2]
    oy, ox = max(-y0, 0), max(-x0, 0)
    cc = col[oy:oy + hh, ox:ox + ww]; rr = ring[oy:oy + hh, ox:ox + ww, None]; dd = disc[oy:oy + hh, ox:ox + ww, None]
    sub[:] = np.clip(sub * (1 - rr) + cc * rr * .95 + cc * dd * .10 * sat + 8 * dd, 0, 255).astype(np.uint8)
    cv2.circle(f, c, max(int(r * .04), 2), (230, 230, 230), -1, cv2.LINE_AA)
    cv2.line(f, (c[0] - int(r * .86), c[1]), (c[0] + int(r * .86), c[1]), (70, 70, 70), 1)
    cv2.line(f, (c[0], c[1] - int(r * .86)), (c[0], c[1] + int(r * .86)), (70, 70, 70), 1)

def s_ui(R, s, i, k):
    W, H = R.W, R.H
    m = s.get("modo", "timeline")
    bg = _hex(s.get("bg", "#121417"))
    f = np.full((H, W, 3), bg, np.uint8)
    t = i / R.fps
    rnd = np.random.RandomState(s.get("seed", 3))
    if m == "timeline":
        y0 = int(.38 * H)
        for tr in range(4):
            x = -int(t * W * .05) - 40
            cols = [(150, 130, 40), (150, 130, 40), (90, 140, 70), (90, 140, 70)][tr]
            while x < W:
                w = int(rnd.uniform(.08, .25) * W)
                yy = y0 + tr * int(.075 * H)
                cv2.rectangle(f, (x + 3, yy), (x + w - 3, yy + int(.065 * H)), cols, -1)
                cv2.rectangle(f, (x + 3, yy), (x + w - 3, yy + int(.018 * H)), tuple(min(c + 40, 255) for c in cols), -1)
                if tr < 2:
                    _txt(f, "clip_%02d.mov" % rnd.randint(1, 99), (x + 12, yy + int(.022 * H)), .022 * H, (235, 235, 235))
                else:
                    pts = [(x + 6 + j * 6, yy + int(.04 * H) + int(rnd.uniform(-1, 1) * .018 * H)) for j in range(max((w - 12) // 6, 2))]
                    cv2.polylines(f, [np.int32(pts)], False, (190, 230, 170), 1, cv2.LINE_AA)
                x += w
        px = int(s.get("cabezal", .62) * W + t * W * .02)
        cv2.line(f, (px, int(.2 * H)), (px, int(.8 * H)), (40, 40, 230), 2, cv2.LINE_AA)
        for j in range(30):
            xx = j * W // 30
            cv2.line(f, (xx, int(.31 * H)), (xx, int(.33 * H)), (90, 90, 90), 1)
            if s.get("tc"):
                pass
        if s.get("tc"):
            cv2.rectangle(f, (px - int(.06 * W), int(.62 * H)), (px + int(.06 * W), int(.67 * H)), (25, 25, 25), -1)
            _txt(f, "01:45:%02d:%02d" % (33 + i // 25, i % 25), (px - int(.05 * W), int(.625 * H)), .028 * H, (230, 230, 230))
    elif m == "nodos":
        f[:] = (18, 20, 22)
        cv2.rectangle(f, (int(.02 * W), int(.05 * H)), (int(.2 * W), int(.3 * H)), (60, 110, 160), -1)
        cv2.rectangle(f, (int(.03 * W), int(.07 * H)), (int(.19 * W), int(.28 * H)), (90, 160, 210), -1)
        pts = []
        for n in range(7):
            x = int((.25 + n * .1) * W); y = int((.35 + .12 * math.sin(n * 1.3)) * H)
            pts.append((x, y))
        for a_, b_ in zip(pts[:-1], pts[1:]):
            cv2.line(f, a_, b_, (120, 120, 120), 2, cv2.LINE_AA)
        for x, y in pts:
            cv2.rectangle(f, (x - 35, y - 22), (x + 35, y + 22), (70, 72, 75), -1)
            cv2.rectangle(f, (x - 30, y - 16), (x - 4, y + 16), (60, 120, 170), -1)
            cv2.circle(f, (x + 35, y), 5, (60, 200, 230), -1)
        for j in range(8):
            _txt(f, "Ajuste %d" % (j + 1), (int(.72 * W), int((.3 + j * .055) * H)), .022 * H, (150, 150, 150))
    elif m == "dock":
        f[:] = (32, 30, 34)
        cv2.rectangle(f, (0, 0), (W, int(.45 * H)), (200, 200, 205), -1)
        cv2.rectangle(f, (0, int(.45 * H)), (W, int(.62 * H)), (215, 212, 215), -1)
        cols = [(60, 150, 240), (80, 200, 90), (200, 120, 40), (180, 60, 200), (40, 40, 220), (220, 200, 60), (90, 90, 90), (40, 170, 250)]
        for j in range(9):
            x = int((.06 + j * .105) * W); y = int(.535 * H); r_ = int(.035 * W)
            cv2.rectangle(f, (x - r_, y - r_), (x + r_, y + r_), cols[j % len(cols)], -1, cv2.LINE_AA)
            cv2.circle(f, (x, y), int(r_ * .5), (240, 240, 240), int(r_ * .18), cv2.LINE_AA)
        cv2.rectangle(f, (0, int(.66 * H)), (W, H), (25, 22, 28), -1)
        _txt(f, "monitor", (int(.06 * W), int(.72 * H)), .09 * H, (60, 55, 120), 700)
    elif m == "vectorscopio":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        f[:] = np.dstack([(140 + 80 * xx / W), (60 + 60 * yy / H + 40 * xx / W), (200 - 140 * xx / W)]).astype(np.uint8)
        c = (int(.45 * W), int(.5 * H)); R_ = int(.42 * H)
        for ring in range(1, 7):
            rr = R_ * ring / 6
            pts = [(int(c[0] + rr * math.cos(math.pi / 3 * j + math.pi / 6) * 1.25), int(c[1] + rr * math.sin(math.pi / 3 * j + math.pi / 6))) for j in range(6)]
            cv2.polylines(f, [np.int32(pts)], True, (235, 235, 235), 1, cv2.LINE_AA)
        for j in range(6):
            cv2.line(f, c, (int(c[0] + R_ * math.cos(math.pi / 3 * j + math.pi / 6) * 1.25), int(c[1] + R_ * math.sin(math.pi / 3 * j + math.pi / 6))), (235, 235, 235), 1, cv2.LINE_AA)
        cv2.line(f, (c[0] - int(R_ * 1.5), c[1]), (c[0] + int(R_ * 1.5), c[1]), (240, 240, 240), 1, cv2.LINE_AA)
        blob = np.zeros((H, W), np.uint8)
        for j in range(400):
            a_ = rnd.normal(-.6, .25); r_ = abs(rnd.normal(.25, .12)) * R_
            cv2.circle(blob, (int(c[0] + r_ * math.cos(a_) * 1.25), int(c[1] + r_ * math.sin(a_))), 3, 255, -1)
        blob = cv2.GaussianBlur(blob, (0, 0), 3)
        f[:] = np.maximum(f, cv2.merge([blob] * 3))
    elif m in ("rueda", "ruedas"):
        if m == "rueda":
            c = (int(.5 * W), int(.1 * H)); r_ = int(.42 * H)
            _wheel(f, c, r_, s.get("sat", .55))
            vals = s.get("vals", [0, 0, 0])
            for j, v in enumerate(vals):
                x = int((.4 + j * .1) * W)
                _txt(f, "%.2f" % (v + i * .01), (x - 30, int(.48 * H)), .04 * H, (235, 235, 235), 600)
                cv2.line(f, (x - 35, int(.55 * H)), (x + 35, int(.55 * H)), [(60, 60, 230), (230, 230, 230), (230, 160, 60)][j], 3)
            _txt(f, "Altas luces", (int(.34 * W), int(.66 * H)), .032 * H, (170, 170, 170))
            _txt(f, "%.2f" % 0, (int(.5 * W), int(.66 * H)), .032 * H, (230, 230, 230), 600)
        else:
            for j in range(3):
                _wheel(f, (int((.27 + j * .25) * W), int(.5 * H)), int(.17 * W * (1 - .12 * j)), s.get("sat", .55))
            _txt(f, "Ruedas", (int(.06 * W), int(.12 * H)), .03 * H, (180, 180, 180))
            for j, lab in enumerate(["Sombras", "Medios", "Luces"]):
                _txt(f, lab, (int((.22 + j * .25) * W), int(.16 * H)), .03 * H, (160, 160, 160))
    elif m == "scopes":
        x0, x1 = int(.08 * W), int(.92 * W)
        for j in range(6):
            yy = int((.25 + j * .1) * H); cv2.line(f, (x0, yy), (x1, yy), (60, 60, 60), 1)
        for ch, col in enumerate([(230, 120, 40), (60, 200, 80), (50, 60, 230)]):
            pts = []
            for xx in range(x0, x1, 4):
                u = (xx - x0) / (x1 - x0)
                v = .55 + .12 * math.sin(u * 18 + ch) * (1 if .45 < u < .7 else .5) - .1 * u + .03 * ch + .04 * math.sin(u * 70 + i)
                pts.append((xx, int(v * H)))
            cv2.polylines(f, [np.int32(pts)], False, col, 3, cv2.LINE_AA)
        cv2.polylines(f, [np.int32([(xx, int((.62 + .05 * math.sin(xx / W * 30)) * H)) for xx in range(int(.45 * W), int(.62 * W), 3)])], False, (230, 230, 230), 2, cv2.LINE_AA)
        _txt(f, "Forma de onda", (int(.7 * W), int(.12 * H)), .028 * H, (170, 170, 170))
    elif m == "curva":
        cv2.rectangle(f, (int(.1 * W), int(.15 * H)), (int(.9 * W), int(.85 * H)), (30, 32, 34), -1)
        for j in range(1, 4):
            cv2.line(f, (int((.1 + .2 * j) * W), int(.15 * H)), (int((.1 + .2 * j) * W), int(.85 * H)), (55, 55, 55), 1)
            cv2.line(f, (int(.1 * W), int((.15 + .175 * j) * H)), (int(.9 * W), int((.15 + .175 * j) * H)), (55, 55, 55), 1)
        pts = [(int((.1 + .8 * u) * W), int((.85 - .7 * (u + .12 * math.sin(2 * math.pi * u))) * H)) for u in np.linspace(0, 1, 60)]
        cv2.polylines(f, [np.int32(pts)], False, (225, 225, 225), 3, cv2.LINE_AA)
        for u in (.25, .5, .75):
            x, y = pts[int(u * 59)]; cv2.circle(f, (x, y), 9, (230, 230, 230), 2, cv2.LINE_AA)
        for j, col in enumerate([(50, 50, 230), (60, 200, 80), (230, 120, 40)]):
            cv2.circle(f, (int((.78 + j * .04) * W), int(.1 * H)), 10, col, -1, cv2.LINE_AA)
    elif m == "herramientas":
        f[:] = (14, 14, 16)
        cv2.line(f, (int(.42 * W), 0), (int(.42 * W), H), (150, 150, 60), 2)
        cv2.line(f, (int(.18 * W), 0), (int(.18 * W), H), (70, 70, 70), 1)
        icons = ["flecha", "pista", "corte", "lapiz", "rango", "pluma"]
        for j, ic in enumerate(icons):
            y = int((.12 + j * .14) * H); x = int(.3 * W)
            col = (230, 160, 40) if j == 0 else (200, 200, 200)
            if j == 0: cv2.rectangle(f, (x - 30, y - 30), (x + 30, y + 30), (90, 60, 20), -1)
            cv2.polylines(f, [np.int32([(x - 14, y - 18), (x + 14, y + 4), (x, y + 6), (x - 4, y + 20)])], False, col, 3, cv2.LINE_AA)
        for j in range(3):
            y = int((.25 + j * .17) * H)
            _txt(f, "V%d" % (5 - j), (int(.62 * W), y), .04 * H, (190, 190, 190), 600)
            cv2.rectangle(f, (int(.55 * W), y + 5), (int(.58 * W), y + 35), (190, 190, 190), 2)
            cv2.rectangle(f, (int(.72 * W), y + 5), (int(.76 * W), y + 35), (190, 190, 190), 2)
        _txt(f, "00:00:00:%02d" % (i % 25), (int(.55 * W), int(.06 * H)), .045 * H, (230, 170, 60), 600)
        cv2.rectangle(f, (int(.08 * W), int(.5 * H)), (int(.11 * W), int(.68 * H)), (220, 220, 220), -1)
        cx_ = int((.5 + .01 * i) * W); cy_ = int((.52 + .006 * i) * H)
        cv2.fillPoly(f, [np.int32([(cx_, cy_), (cx_, cy_ + 34), (cx_ + 9, cy_ + 26), (cx_ + 22, cy_ + 26)])], (240, 240, 240), cv2.LINE_AA)
    elif m in ("celular", "celular_lista"):
        f[:] = _hex(s.get("bg", "#2a1206"))
        for j in range(3):
            cv2.circle(f, (int((.15 + .7 * j / 2) * W), int(.25 * H)), int(.12 * H), (40, 80, 150), -1)
        f[:] = cv2.GaussianBlur(f, (0, 0), 25)
        pw, ph = int(.3 * W), int(1.15 * H)
        px0 = int(s.get("px", .36) * W); py0 = int(.02 * H - (t * .25 * H if m == "celular_lista" else 0))
        cv2.rectangle(f, (px0 - 10, py0 - 10), (px0 + pw + 10, py0 + ph + 10), (25, 25, 28), -1, cv2.LINE_AA)
        scr = np.full((ph, pw, 3), (40, 34, 30) if m == "celular_lista" else (215, 200, 205), np.uint8)
        if m == "celular":
            for j in range(3):
                cv2.rectangle(scr, (int(.06 * pw), int((.12 + j * .08) * ph)), (int(.94 * pw), int((.18 + j * .08) * ph)), (190, 175, 185), -1)
            cols = [(60, 60, 230), (60, 160, 240), (200, 120, 60), (90, 200, 90)]
            for r_ in range(2):
                for j in range(4):
                    cv2.circle(scr, (int((.15 + j * .23) * pw), int((.5 + r_ * .12) * ph)), int(.075 * pw), cols[(j + r_) % 4], -1, cv2.LINE_AA)
            if s.get("abrir"):           # una app se abre desde su icono y llena la pantalla
                q = min(i / max(s["dur"] - 1, 1) * 1.6, 1)
                ax, ay = int(.61 * pw), int(.62 * ph)
                rr = int((.075 + q * 1.2) * pw)
                cv2.circle(scr, (ax, ay), rr, (20, 22, 20), -1, cv2.LINE_AA)
                cv2.circle(scr, (ax, ay), int(.075 * pw), (60, 200, 200), -1, cv2.LINE_AA)
        else:
            for j in range(14):
                y = int((.08 + j * .065) * ph)
                cv2.rectangle(scr, (int(.05 * pw), y), (int(.2 * pw), y + int(.05 * ph)), tuple(int(c) for c in rnd.randint(60, 200, 3)), -1)
                _txt(scr, ["Lección %d: prompts" % (j + 1), "Agentes en 10 min", "Automatiza tu correo", "Datos sin código"][j % 4], (int(.25 * pw), y + 4), .026 * H, (225, 225, 225), 600)
                _txt(scr, "AI Lab · 12 min", (int(.25 * pw), y + int(.03 * ph)), .019 * H, (150, 150, 150))
        y0c, y1c = max(py0, 0), min(py0 + ph, H)
        f[y0c:y1c, px0:px0 + pw] = scr[y0c - py0:y1c - py0]
        # mano que sostiene (silueta oscura abajo)
        cv2.ellipse(f, (px0 + int(.2 * pw), int(1.0 * H)), (int(.45 * pw), int(.3 * H)), -20, 0, 360, (12, 14, 20), -1, cv2.LINE_AA)
    if s.get("desenfoque"):
        f = cv2.GaussianBlur(f, (0, 0), s["desenfoque"])
    return f

# ============================================================== SHOTS: reloj sobre la mesa
def s_reloj(R, s, i, k):
    W, H = R.W, R.H
    key = ("reloj", W, H)
    if key not in _cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        wall = (120 - 40 * yy / H - 30 * np.abs(xx / W - .5))[..., None] * np.array([.55, .75, 1.0], np.float32)
        f = np.clip(wall, 0, 255)
        ty = int(.72 * H)
        f[ty:] = np.clip((70 + 50 * ((yy[ty:] - ty) / (H - ty)))[..., None] * np.array([.5, .72, 1.0]), 0, 255)
        cv2.line(f, (0, ty), (W, ty), (90, 130, 170), 2)
        # reflejo del reloj en la mesa
        cx, cy, r = int(.42 * W), int(.48 * H), int(.21 * H)
        cv2.rectangle(f, (cx - int(r * 1.15), ty), (cx + int(r * 1.15), ty + int(.12 * H)), (120, 160, 200), -1)
        cv2.rectangle(f, (cx - int(r * 1.2), cy - int(r * 1.15)), (cx + int(r * 1.2), ty), (170, 205, 230), -1, cv2.LINE_AA)
        cv2.circle(f, (cx, cy), r, (215, 235, 245), -1, cv2.LINE_AA)
        cv2.circle(f, (cx, cy), r, (130, 160, 190), 3, cv2.LINE_AA)
        for j in range(12):
            a_ = j * math.pi / 6
            cv2.line(f, (int(cx + r * .82 * math.cos(a_)), int(cy + r * .82 * math.sin(a_))), (int(cx + r * .92 * math.cos(a_)), int(cy + r * .92 * math.sin(a_))), (60, 60, 70), 4, cv2.LINE_AA)
        cv2.circle(f, (cx + int(r * 1.0), cy - int(r * 1.0)), int(r * .12), (60, 70, 220), -1, cv2.LINE_AA)
        for j in range(30):
            cv2.circle(f, (cx - int(r * .4) + (j % 6) * int(r * .14), ty - int(r * .45) + (j // 6) * int(r * .07)), 3, (110, 140, 170), -1)
        for px_ in (.68, .86):
            x = int(px_ * W)
            cv2.rectangle(f, (x - int(.06 * W), ty - int(.2 * H)), (x + int(.06 * W), ty), (205, 225, 240), -1, cv2.LINE_AA)
            rnd = np.random.RandomState(int(px_ * 100))
            for j in range(18):
                a_ = -math.pi / 2 + rnd.uniform(-1, 1)
                L = rnd.uniform(.12, .25) * H
                x2, y2 = int(x + L * math.cos(a_)), int(ty - .2 * H + L * math.sin(a_))
                cv2.line(f, (x, int(ty - .2 * H)), (x2, y2), (40, 75, 60), int(.012 * W), cv2.LINE_AA)
        f = cv2.GaussianBlur(f.astype(np.uint8), (0, 0), 1.5)
        _cache[key] = (f, cx, cy, r)
    f, cx, cy, r = _cache[key]
    f = f.copy()
    a_m = -math.pi / 2 + (s.get("min", 38) + i * .02) / 60 * 2 * math.pi
    a_h = -math.pi / 2 + (s.get("hora", 4) + s.get("min", 38) / 60) / 12 * 2 * math.pi
    cv2.line(f, (cx, cy), (int(cx + r * .55 * math.cos(a_h)), int(cy + r * .55 * math.sin(a_h))), (40, 40, 50), 8, cv2.LINE_AA)
    cv2.line(f, (cx, cy), (int(cx + r * .78 * math.cos(a_m)), int(cy + r * .78 * math.sin(a_m))), (40, 40, 50), 5, cv2.LINE_AA)
    a_s = -math.pi / 2 + (i % 25) / 25 * 2 * math.pi * .2 + 1.2
    cv2.line(f, (cx, cy), (int(cx + r * .85 * math.cos(a_s)), int(cy + r * .85 * math.sin(a_s))), (40, 40, 210), 2, cv2.LINE_AA)
    cv2.circle(f, (cx, cy), 7, (40, 40, 210), -1, cv2.LINE_AA)
    return f

# ============================================================== SHOTS: noche
def s_noche(R, s, i, k):
    W, H = R.W, R.H
    f = np.full((H, W, 3), (4, 4, 5), np.uint8)
    rnd = np.random.RandomState(s.get("seed", 7))
    ox = int(math.sin(i * .35) * .006 * W); oy = int(math.cos(i * .27) * .005 * H)
    lay = np.zeros((H, W, 3), np.uint8)
    for j in range(s.get("n", 9)):
        x = int(rnd.uniform(.05, .95) * W) + ox; y = int(rnd.uniform(.25, .7) * H) + oy
        r_ = int(rnd.uniform(.004, .012) * W)
        col = [(200, 230, 255), (120, 200, 255), (255, 240, 220)][j % 3]
        cv2.circle(lay, (x, y), r_, col, -1, cv2.LINE_AA)
    lay = cv2.add(cv2.GaussianBlur(lay, (0, 0), 6), cv2.convertScaleAbs(lay, alpha=.7))
    f = cv2.add(f, lay)
    if s.get("silueta", True):           # cabeza en contraluz (sin rasgos)
        cv2.ellipse(f, (int(.5 * W) + ox * 2, int(.62 * H)), (int(.17 * W), int(.3 * H)), 0, 0, 360, (12, 12, 14), -1, cv2.LINE_AA)
        cv2.ellipse(f, (int(.5 * W) + ox * 2, int(1.1 * H)), (int(.4 * W), int(.3 * H)), 0, 0, 360, (12, 12, 14), -1, cv2.LINE_AA)
    return f

# Las escenas generadas se midieron en 3:2. En vertical (o cuadrado) se dibujan sobre un lienzo virtual 3:2 del alto
# del cuadro y se recorta la franja centrada en lo importante ("foco_x", 0-1): un detalle macro, sin deformar.
class _RV:
    def __init__(self, R, W):
        self.W, self.H, self.fps = W, R.H, R.fps

_FOCO = {"timeline": None, "vectorscopio": .45, "ruedas": .52, "scopes": .56, "celular": .51, "celular_lista": .51, "herramientas": .52}
def _virtual(fn, foco_fn):
    def w(R, s, i, k):
        W, H = R.W, R.H
        if W / float(H) >= 1.3:
            return fn(R, s, i, k)
        Wv = int(1.5 * H) // 2 * 2
        f = fn(_RV(R, Wv), s, i, k)
        xo = int(min(max(s.get("foco_x", foco_fn(s)) * Wv - W / 2, 0), Wv - W))
        return np.ascontiguousarray(f[:, xo:xo + W])
    return w

def _foco_ui(s):
    m = s.get("modo", "timeline")
    if m == "timeline":
        return s.get("cabezal", .62) - .06
    if m in ("celular", "celular_lista"):
        return s.get("px", .36) + .15
    return _FOCO.get(m, .5)

SHOTS = {"tg_ojo": s_ojo, "tg_ui": _virtual(s_ui, _foco_ui), "tg_reloj": _virtual(s_reloj, lambda s: .46),
         "tg_noche": _virtual(s_noche, lambda s: .5)}
GFX = {"tg_palabra": g_palabra}
TRANS = {}
def p_portada(f, p, i, s, R):
    """Portada de libro (tipografía serif grande + el plano como foto de portada) sostenida frente a una camisa a cuadros."""
    H, W = f.shape[:2]
    key = ("portada", W, H, tuple(p.get("lines", ["APRENDE", "A VER", "DE NUEVO"])))
    if key not in _cache:
        shirt = np.full((H, W, 3), (40, 60, 120), np.uint8)
        for k in range(0, W, int(.05 * W)):
            cv2.line(shirt, (k, 0), (k, H), (25, 40, 90), int(.012 * W))
        for k in range(0, H, int(.05 * W)):
            cv2.line(shirt, (0, k), (W, k), (25, 40, 90), int(.012 * W))
        shirt = cv2.GaussianBlur(shirt, (0, 0), 3)
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        y = int(.27 * H)
        lines = p.get("lines", ["APRENDE", "A VER", "DE NUEVO"])
        px, xl, ps, xs_, ys = int(.16 * H), .21, int(.035 * H), .36, .93
        if W / float(H) < 1.3:                       # vertical: la portada ocupa casi todo el ancho y el título se ajusta a ella
            xl, xs_, ys = .12, .14, .8
            px = int(px * .76 * W / max(_inter(px, 300).getlength(ln) for ln in lines)); ps = int(.03 * W)
        for ln in lines:
            d.text((int(xl * W), y), ln, font=_inter(px, 300), fill=255); y += int(px * 1.06)
        d.text((int(xs_ * W), int(ys * H)), p.get("small", "UN MANUAL PARA EMPEZAR CON IA"), font=_inter(ps, 500), fill=230)
        _cache[key] = (shirt, np.asarray(im))
    shirt, t = _cache[key]
    x0, y0, x1, y1 = int(.19 * W), int(.22 * H), int(.75 * W), int(1.02 * H)
    if W / float(H) < 1.3:
        x0, x1 = int(.07 * W), int(.93 * W)
    out = shirt.copy()
    cover = cv2.resize(f, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    out[y0:min(y1, H), x0:x1] = cover[:min(y1, H) - y0]
    ink = np.array(_hex(p.get("ink", "#d8b59a")), np.float32)
    a = (t.astype(np.float32) / 255 * p.get("a", .85))[..., None]
    out = (out * (1 - a) + ink * a).astype(np.uint8)
    return out

POST = {"tg_portada": p_portada, "tg_pop": p_pop, "tg_hicon": p_hicon, "tg_latigo": p_latigo, "tg_velo": p_velo, "tg_lente": p_lente, "tg_dobleexp": p_dobleexp}
