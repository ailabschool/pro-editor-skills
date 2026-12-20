"""re_retro_editorial: motion typography retro editorial (referencia Dgkd_jJS0pW).

Tarjetas de color plano con textura de escaneo (líneas horizontales finas + guías doradas), texto en sans
redondeada mayúscula que se arma palabra por palabra en esquinas opuestas, palabra clave grande con etiqueta,
línea que une dos palabras, óvalo a mano, corchetes, destellos, imagen pop con sombra desfasada, recorte
circular, foto con borde de puntos, ilustración recortada con borde blanco, columna de iconos y cierre de marca.

Escena única `re_card`: el plano trae `bg`, `tex`, `guides`, `push` y una lista `items` (cada uno con `type` y `at`).
Todo en uint8 + OpenCV. Tamaños en fracción del ALTO (cap = altura de mayúscula); x en fracción del ANCHO.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")   # lo inyecta el cargador

GOLD = "#f2cc52"
_cache = {}

def _bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def _fonts_dir():
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

def _font(px, face="Fredoka", wght=540, wdth=102):
    """Fredoka variable (OFL) por defecto; `face` también acepta 'Montserrat-ExtraBold' u otra ruta .ttf."""
    key = ("font", face, px, wght, wdth)
    if key not in _cache:
        if face == "Fredoka":
            f = ImageFont.truetype(os.path.join(_fonts_dir(), "Fredoka.ttf"), px)
            f.set_variation_by_axes([wght, wdth])
        else:
            p = face if face.lower().endswith((".ttf", ".otf")) else os.path.join(_fonts_dir(), face + ".ttf")
            f = ImageFont.truetype(p, px)
        _cache[key] = f
    return _cache[key]

def _cap_ratio(face):
    key = ("capr", face)
    if key not in _cache:
        f = _font(200, face)
        b = f.getbbox("H")
        _cache[key] = (b[3] - b[1]) / 200.0
    return _cache[key]

def re_text(text, cap_px, color="#ffffff", italic=False, face="Fredoka", tracking=0.0, grain=0.22, seed=1):
    """Texto BGRA con altura de mayúscula `cap_px`. Devuelve (img, off_x, off_y): la esquina sup-izq de la
    mayúscula queda en (off_x, off_y) dentro de img. `italic` inclina 12° (la fuente no trae cursiva).
    `grain` moja la tinta con motas (0 = liso)."""
    key = ("txt", text, round(cap_px, 1), color, italic, face, tracking, grain, seed)
    if key in _cache:
        return _cache[key]
    px = max(6, int(round(cap_px / _cap_ratio(face))))
    f = _font(px, face)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in text:
        xs.append(x); x += f.getlength(ch) + tr
    asc, desc = f.getmetrics()
    pad = int(px * 0.35) + 4
    w, h = int(x) + 2 * pad, asc + desc + 2 * pad
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im, np.uint8)
    hb = f.getbbox("H")
    top = pad + hb[1]
    if italic:
        sh = math.tan(math.radians(12))
        M = np.float32([[1, -sh, sh * (top + cap_px)], [0, 1, 0]])
        a = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = _bgr(color)
    if grain > 0 and cap_px > 30:                      # motas de tinta dentro de la letra (medido en el dorado)
        rng = np.random.default_rng(seed + len(text))
        n = rng.integers(0, 255, (h // 2 + 1, w // 2 + 1), dtype=np.uint8)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 0.8), (w, h), interpolation=cv2.INTER_LINEAR)
        k = cv2.addWeighted(n, grain, np.full_like(n, 255), 1 - grain * 0.5, 0)
        out[..., :3] = (out[..., :3].astype(np.uint16) * k[..., None] // 255).astype(np.uint8)
    out[..., 3] = a
    res = (out, pad, top)
    _cache[key] = res
    return res

def _paste(dst, rgba, x0, y0, alpha=1.0):
    """Pega BGRA con su esquina sup-izq en (x0, y0)."""
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = src[..., 3:4].astype(np.uint16)
    if alpha < 1:
        a = (a * int(alpha * 256)) >> 8
    roi = dst[ya:yb, xa:xb].astype(np.uint16)
    dst[ya:yb, xa:xb] = ((roi * (255 - a) + src[..., :3].astype(np.uint16) * a) // 255).astype(np.uint8)

# ----------------------------------------------------------------------------- fondos y textura
def re_background(W, H, color="#000000", tex="vhs", guides=None, seed=0, line_color=None, guide_color="#96875a", u=None):
    """Fondo plano + textura. tex: 'vhs' (48 líneas finas por alto, periodo H/48, 2.4 px a 1080), 'paper' (motas
    suaves, sin líneas), 'paint' (manchas de pintura), 'none'. guides: {'h':[y...], 'v':[x...]} líneas guía doradas."""
    key = ("bg", W, H, color, tex, str(guides), seed, line_color, guide_color, u)
    u = u or H                                               # unidad de las líneas (alto 4:3 de referencia)
    if key in _cache:
        return _cache[key]
    f = np.empty((H, W, 3), np.uint8); f[:] = _bgr(color)
    rng = np.random.default_rng(seed + 7)
    c = np.array(_bgr(color), np.int16)
    lum = int(c.mean())
    if tex in ("paper", "paint", "vhs") and lum > 8:         # moteado de papel/pintura
        sc = 6 if tex != "paint" else 28
        n = rng.integers(0, 255, (H // sc + 2, W // sc + 2), dtype=np.uint8)
        n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC)
        amp = {"paper": 0.10, "vhs": 0.10, "paint": 0.30}[tex]
        k = cv2.addWeighted(n, amp, np.full_like(n, 255), 1 - amp * 0.5, 0)
        f = (f.astype(np.uint16) * k[..., None] // 255).astype(np.uint8)
        if tex == "paint":
            n2 = cv2.resize(rng.integers(0, 255, (H // 90 + 2, W // 90 + 2), dtype=np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
            tint = np.zeros_like(f); tint[:] = (200, 120, 150)
            m = cv2.GaussianBlur((n2 > 150).astype(np.uint8) * 90, (0, 0), 12)
            f = (f.astype(np.uint16) * (255 - m[..., None]) // 255 + tint.astype(np.uint16) * m[..., None] // 255).astype(np.uint8)
    if tex == "vhs":
        period = u / 48.0
        th = max(1, int(round(u * 0.0022)))
        if line_color is None:
            lc = (70, 70, 70) if lum < 40 else tuple(int(v * 0.55) for v in _bgr(color))
        else:
            lc = _bgr(line_color)
        ov = f.copy()
        y = period * 0.75
        while y < H:
            cv2.line(ov, (0, int(y)), (W, int(y)), lc, th, cv2.LINE_AA)
            y += period
        f = cv2.addWeighted(ov, 0.85, f, 0.15, 0)
    g = guides or {}
    gc = _bgr(guide_color)
    th = max(1, int(round(u * 0.0028)))
    ov = f.copy()
    for yy in g.get("h", []):
        cv2.line(ov, (0, int(yy * H)), (W, int(yy * H)), gc, th, cv2.LINE_AA)
    for xx in g.get("v", []):
        cv2.line(ov, (int(xx * W), 0), (int(xx * W), H), gc, th, cv2.LINE_AA)
    f = cv2.addWeighted(ov, 0.8, f, 0.2, 0)
    _cache[key] = f
    return f

def _noise(W, H, j):
    key = ("noise", W, H, j % 3)
    if key not in _cache:
        rng = np.random.default_rng(100 + j % 3)
        n = rng.normal(0, 5.0, (H // 2, W // 2)).astype(np.float32)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
        pos = np.clip(n, 0, 255).astype(np.uint8); neg = np.clip(-n, 0, 255).astype(np.uint8)
        _cache[key] = (cv2.merge([pos] * 3), cv2.merge([neg] * 3))
    return _cache[key]

# ----------------------------------------------------------------------------- texto por bloques
def re_block(f, it, i, W, H, face):
    """Bloque de texto anclado a una esquina, palabra por palabra con corte seco.
    it: {x, y, align: l|r|c, size (cap/H), gap (0.27), color, lines: [ {words:[[txt, at, {color, italic}?],...],
    size?, color?, gap?, italic?, dx?, oval?: {dur}, brackets?: {pad}} | [[txt, at], ...] ]}.
    Cada palabra ocupa desde el inicio su lugar final (no hay reacomodo). `oval` y `brackets` se ajustan a la línea."""
    y = it["y"] * H
    boxes = []
    kf = 1.0
    if it.get("_lim"):                                       # fuera de 4:3: el renglón más ancho debe caber hasta el margen
        x0l, x1l = it["_lim"]
        al = it.get("align", "l")
        for ln in it["lines"]:
            ln = {"words": ln} if isinstance(ln, list) else ln
            cap = ln.get("size", it.get("size", 0.045)) * H
            tw = -cap * 0.42
            for wd in ln["words"]:
                st = wd[2] if len(wd) > 2 else {}
                img, ox, oy = re_text(wd[0], cap * st.get("scale", 1.0), "#ffffff", st.get("italic", ln.get("italic", it.get("italic", False))),
                                      face, tracking=it.get("tracking", 0.0), grain=0)
                tw += img.shape[1] - 2 * ox + cap * 0.42
            xa = it["x"] * W + ln.get("dx", 0) * W
            disp = (x1l - xa) if al == "l" else (xa - x0l) if al == "r" else 2 * min(x1l - xa, xa - x0l)
            if tw > disp > 0:
                kf = min(kf, disp / tw)
    for ln in it["lines"]:
        if isinstance(ln, list):
            ln = {"words": ln}
        cap = ln.get("size", it.get("size", 0.045)) * H * kf
        col = ln.get("color", it.get("color", "#ffffff"))
        gap = ln.get("gap", it.get("gap", 0.27))
        ital = ln.get("italic", it.get("italic", False))
        space = cap * 0.42
        parts, tw = [], 0.0
        for wd in ln["words"]:
            st = wd[2] if len(wd) > 2 else {}
            img, ox, oy = re_text(wd[0], cap * st.get("scale", 1.0), st.get("color", col), st.get("italic", ital), face,
                                  tracking=it.get("tracking", 0.0), grain=it.get("grain", 0.22))
            wpx = img.shape[1] - 2 * ox
            parts.append((img, ox, oy, wpx, wd[1], cap * st.get("scale", 1.0)))
            tw += wpx + space
        tw -= space
        al = it.get("align", "l")
        x = it["x"] * W + ln.get("dx", 0) * W - (tw if al == "r" else tw / 2 if al == "c" else 0)
        x0 = x
        for img, ox, oy, wpx, at, cpx in parts:
            if i >= at:
                _paste(f, img, x - ox, y + (cap - cpx) - oy)
            x += wpx + space
        boxes.append((x0, y, x0 + tw, y + cap))
        first = min(wd[1] for wd in ln["words"])
        if ln.get("oval") is not None:                       # óvalo a mano ajustado a la línea
            o = dict(ln["oval"]) if isinstance(ln["oval"], dict) else {}
            o.setdefault("at", first); o.setdefault("color", col)
            o.update({"x": (x0 + tw / 2) / W, "y": (y + cap * 0.5) / H, "rx": o.get("rx", (tw / 2 + cap * 0.55) / W), "ry": o.get("ry", cap * 0.82 / H)})
            re_oval(f, o, i, W, H, face)
        if ln.get("brackets") is not None and i >= first:    # corchetes ajustados a la línea
            b = dict(ln["brackets"]) if isinstance(ln["brackets"], dict) else {}
            m = cap * b.get("pad", 0.16)
            b.update({"at": first, "x0": (x0 - m * 1.3) / W, "x1": (x0 + tw + m * 1.3) / W, "y0": (y - m) / H, "y1": (y + cap + m) / H})
            b.setdefault("color", col); b.setdefault("w", cap * 0.125 / H); b.setdefault("arm", cap * 0.2 / H)
            re_brackets(f, b, i, W, H, face)
        y += cap * (1 + gap)
    return boxes

def re_link(f, it, i, W, H, face):
    """Línea delgada que une dos palabras: se traza de (x0,y0) a (x1,y1) en `dur` cuadros (11 medido)."""
    p = min(1.0, max(0.0, (i - it["at"] + 1) / max(1, it.get("dur", 11))))
    if p <= 0:
        return
    x0, y0, x1, y1 = it["x0"] * W, it["y0"] * H, it["x1"] * W, it.get("y1", it["y0"]) * H
    th = max(1, int(round(H * it.get("w", 0.0016))))
    cv2.line(f, (int(x0), int(y0)), (int(x0 + (x1 - x0) * p), int(y0 + (y1 - y0) * p)), _bgr(it.get("color", "#d02022")), th, cv2.LINE_AA)

def re_oval(f, it, i, W, H, face):
    """Óvalo dibujado a mano alrededor de una palabra: centro (x,y), radios rx (de W) y ry (de H), trazo en `dur`
    cuadros (6 medido), con vuelta y cuarto para que los extremos se crucen."""
    p = min(1.0, max(0.0, (i - it["at"] + 1) / max(1, it.get("dur", 6))))
    if p <= 0:
        return
    cx, cy, rx, ry = it["x"] * W, it["y"] * H, it["rx"] * W, it["ry"] * H
    n = 90
    t = np.linspace(-0.6, -0.6 + 2 * math.pi * 1.08 * p, max(3, int(n * p)))
    wob = 1 + 0.035 * np.sin(t * 2.3 + it.get("seed", 0)) + 0.02 * (t + 0.6) / 6.8
    pts = np.stack([cx + rx * wob * np.cos(t), cy + ry * wob * np.sin(t) + ry * 0.05 * np.sin(t * 0.5)], 1)
    th = max(1, int(round(H * it.get("w", 0.0017))))
    cv2.polylines(f, [np.round(pts * 8).astype(np.int32)], False, _bgr(it.get("color", GOLD)), th, cv2.LINE_AA, shift=3)

def re_brackets(f, it, i, W, H, face):
    """Corchetes [ ] alrededor de una caja: x0,x1 (de W), y0,y1 (de H); grosor `w` (de H), brazo `arm` (de H)."""
    if i < it["at"]:
        return
    col = _bgr(it.get("color", GOLD))
    th = max(2, int(round(H * it.get("w", 0.014))))
    arm = int(H * it.get("arm", 0.022))
    x0, x1, y0, y1 = int(it["x0"] * W), int(it["x1"] * W), int(it["y0"] * H), int(it["y1"] * H)
    for xx, d in ((x0, 1), (x1, -1)):
        cv2.polylines(f, [np.array([[xx + d * arm, y0], [xx, y0], [xx, y1], [xx + d * arm, y1]], np.int32)], False, col, th, cv2.LINE_AA)

def re_sparkle(f, it, i, W, H, face):
    """Destello de 4 puntas: nace, crece y se apaga en `dur` cuadros (8). size en fracción del alto."""
    lf = i - it["at"]
    n = it.get("dur", 8)
    if lf < 0 or lf >= n:
        return
    p = lf / (n - 1)
    s = math.sin(p * math.pi) ** 0.7 * it.get("size", 0.03) * H
    if s < 1:
        return
    cx, cy = it["x"] * W, it["y"] * H
    rot = p * 0.6
    pts = []
    for k in range(8):
        r = s if k % 2 == 0 else s * 0.16
        a = rot + k * math.pi / 4
        pts.append([cx + r * math.cos(a), cy + r * math.sin(a) * (1.25 if k % 4 == 2 else 1)])
    cv2.fillPoly(f, [np.round(np.array(pts) * 8).astype(np.int32)], _bgr(it.get("color", "#ffffff")), cv2.LINE_AA, shift=3)

# ----------------------------------------------------------------------------- imágenes
def _img(R, src, w, h, look=None):
    key = ("img", src, w, h, str(look))
    if key not in _cache:
        p = src if os.path.isabs(src) else os.path.join(getattr(R, "base", "."), src)
        im = cv2.imread(PE.media(p) if hasattr(PE, "media") else p)
        if im is None:
            raise SystemExit(f"re_retro_editorial: no pude leer {src}")
        ih, iw = im.shape[:2]
        sc = max(w / iw, h / ih)
        im = cv2.resize(im, (max(w, int(iw * sc + 1)), max(h, int(ih * sc + 1))), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC)
        y0, x0 = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
        im = np.ascontiguousarray(im[y0:y0 + h, x0:x0 + w])
        if look == "bw":
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); im = cv2.merge([g, g, g])
        elif isinstance(look, (list, tuple)):                # duotono pop: [oscuro, claro] o tritono
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            g = cv2.createCLAHE(2.0, (4, 4)).apply(g)
            stops = [np.array(_bgr(c), np.float32) for c in look]
            xs = np.linspace(0, 255, len(stops))
            lut = np.zeros((256, 1, 3), np.uint8)
            for ch in range(3):
                lut[:, 0, ch] = np.interp(np.arange(256), xs, [s[ch] for s in stops])
            q = (g // 52) * 52 + 26                           # posterizado en 5 niveles
            im = cv2.LUT(cv2.merge([q, q, q]), lut)
        _cache[key] = im
    return _cache[key]

def _rot_rect(cx, cy, w, h, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[cx + x * c - y * s, cy + x * s + y * c] for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], np.float32)

def _pick(it, lf):
    srcs = it.get("srcs") or [it["src"]]
    ev = it.get("every", 3)
    lf = max(0, lf - it.get("swap_from", 0))               # los cambios empiezan al terminar la subida
    j = min(len(srcs) - 1, lf // ev) if it.get("stop", True) else (lf // ev) % len(srcs)
    return srcs[j], j

def re_pop_image(f, it, i, W, H, face, R=None):
    """Imagen pop con sombra sólida desfasada. it: x,y (centro), w (de W), h (de H), rz (grados de la foto),
    shadow {color, dx, dy (de H), rz}, border (px de marco, color), rise (cuadros de subida desde abajo, 9 medido),
    srcs + every (cambia de foto cada N cuadros), look ('bw' o lista de colores para duotono)."""
    lf = i - it["at"]
    if lf < 0:
        return
    w, h = int(it["w"] * W), int(it["h"] * H)
    cx, cy = it["x"] * W, it["y"] * H
    rise = it.get("rise", 9)
    if rise and lf < rise:
        p = lf / rise
        cy += (1 - (1 - (1 - p) ** 2)) * 0 + (1 - p) ** 1.6 * H * it.get("rise_from", 0.55)
    sh = it.get("shadow")
    if sh:
        q = _rot_rect(cx + sh.get("dx", 0.012) * H, cy + sh.get("dy", 0.012) * H, w * sh.get("sx", 1.0), h * sh.get("sy", 1.0), sh.get("rz", 4))
        if sh.get("skew"):
            q[0][0] += sh["skew"] * H; q[1][0] += sh["skew"] * H
        cv2.fillPoly(f, [np.round(q * 8).astype(np.int32)], _bgr(sh.get("color", "#dda23c")), cv2.LINE_AA, shift=3)
    src, j = _pick(it, lf)
    looks = it.get("looks")
    im = _img(R, src, w, h, looks[(max(0, lf) // it.get("every", 3)) % len(looks)] if looks else it.get("look"))
    b = it.get("border", 0)
    if b:
        im = cv2.copyMakeBorder(im, b, b, b, b, cv2.BORDER_CONSTANT, value=_bgr(it.get("border_color", "#ffffff")))
    hh, ww = im.shape[:2]
    q = _rot_rect(cx, cy, ww, hh, it.get("rz", -3))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q)
    x0, y0 = max(0, int(q[:, 0].min()) - 2), max(0, int(q[:, 1].min()) - 2)
    x1, y1 = min(W, int(q[:, 0].max()) + 3), min(f.shape[0], int(q[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    T = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64)
    roi = f[y0:y1, x0:x1]
    wim = cv2.warpPerspective(im, T @ M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.full((hh, ww), 255, np.uint8), T @ M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    a = m[..., None].astype(np.uint16)
    f[y0:y1, x0:x1] = ((roi.astype(np.uint16) * (255 - a) + wim.astype(np.uint16) * a) // 255).astype(np.uint8)

def re_circle(f, it, i, W, H, face, R=None):
    """Recorte circular tipo lupa: centro x,y; r (de H); aro fino `ring`; srcs que cambian cada `every` cuadros, cada
    una girada distinto (`spin`)."""
    lf = i - it["at"]
    if lf < 0:
        return
    r = int(it["r"] * H)
    cx, cy = int(it["x"] * W), int(it["y"] * H)
    if it.get("slide"):                                   # sale de detrás de otra pieza
        p = min(1.0, (lf + 1) / it["slide"])
        cx = int(cx - (1 - p) * it.get("slide_dx", 0.1) * W)
    src, j = _pick(it, lf)
    im = _img(R, src, 2 * r, 2 * r, it.get("look"))
    if it.get("spin", True) and j:
        Mr = cv2.getRotationMatrix2D((r, r), (j * 97) % 360, 1.35)
        im = cv2.warpAffine(im, Mr, (2 * r, 2 * r), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    key = ("cm", r)
    if key not in _cache:
        m = np.zeros((2 * r, 2 * r), np.uint8); cv2.circle(m, (r, r), r - 1, 255, -1, cv2.LINE_AA); _cache[key] = m
    rgba = np.dstack([im, _cache[key]])
    _paste(f, rgba, cx - r, cy - r)
    if it.get("ring", GOLD):
        cv2.circle(f, (cx, cy), r, _bgr(it.get("ring", GOLD)), max(1, int(H * 0.0022)), cv2.LINE_AA)

def re_dots_image(f, it, i, W, H, face, R=None):
    """Foto con marco de color y puntos: x0,y0,x1,y1 (fracciones); color del marco, color de puntos; srcs/every."""
    lf = i - it["at"]
    if lf < 0:
        return
    x0, y0, x1, y1 = int(it["x0"] * W), int(it["y0"] * H), int(it["x1"] * W), int(it["y1"] * H)
    b = int(H * it.get("b", 0.012))
    cv2.rectangle(f, (x0, y0), (x1, y1), _bgr(it.get("color", "#1f3fd6")), -1)
    src, j = _pick(it, lf)
    f[y0 + b:y1 - b, x0 + b:x1 - b] = _img(R, src, x1 - x0 - 2 * b, y1 - y0 - 2 * b, it.get("look"))
    dc = _bgr(it.get("dot", "#0a1466"))
    step = b * 1.9
    rr = max(1, int(b * 0.28))
    for k in range(int((x1 - x0) / step) + 1):
        xx = int(x0 + b / 2 + k * step)
        if xx < x1:
            cv2.circle(f, (xx, y0 + b // 2), rr, dc, -1, cv2.LINE_AA); cv2.circle(f, (xx, y1 - b // 2), rr, dc, -1, cv2.LINE_AA)
    for k in range(int((y1 - y0) / step) + 1):
        yy = int(y0 + b / 2 + k * step)
        if yy < y1:
            cv2.circle(f, (x0 + b // 2, yy), rr, dc, -1, cv2.LINE_AA); cv2.circle(f, (x1 - b // 2, yy), rr, dc, -1, cv2.LINE_AA)

def re_sticker(f, it, i, W, H, face):
    """Calcomanía redonda generada por código (engrane/asterisco) al final de una línea: x,y, r (de H)."""
    if i < it["at"]:
        return
    cx, cy, r = int(it["x"] * W), int(it["y"] * H), int(it["r"] * H)
    cv2.circle(f, (cx, cy), r, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(f, (cx, cy), int(r * 0.9), _bgr(it.get("color", "#f08a1c")), -1, cv2.LINE_AA)
    for k in range(10):
        a = k * math.pi / 5 + 0.2
        cv2.line(f, (cx, cy), (int(cx + r * 0.72 * math.cos(a)), int(cy + r * 0.72 * math.sin(a))), (255, 255, 255), max(1, r // 14), cv2.LINE_AA)
    cv2.circle(f, (cx, cy), int(r * 0.2), (255, 255, 255), -1, cv2.LINE_AA)

# ----------------------------------------------------------------------------- ilustraciones por código
def _bulb(S, pose):
    """Foco plano (ilustración recortada) BGRA de lado S."""
    im = np.zeros((S, S, 4), np.uint8)
    c = (S // 2, int(S * 0.42)); r = int(S * 0.27)
    ink = (20, 20, 30, 255)
    cv2.circle(im, c, r, (60, 205, 250, 255), -1, cv2.LINE_AA)
    cv2.circle(im, (c[0] - r // 3, c[1] - r // 3), r // 4, (190, 240, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(im, c, r, ink, max(3, S // 60), cv2.LINE_AA)
    bw = int(r * 0.9)
    cv2.rectangle(im, (c[0] - bw // 2, c[1] + int(r * 0.85)), (c[0] + bw // 2, c[1] + int(r * 1.45)), (150, 150, 160, 255), -1)
    cv2.rectangle(im, (c[0] - bw // 2, c[1] + int(r * 0.85)), (c[0] + bw // 2, c[1] + int(r * 1.45)), ink, max(3, S // 60))
    for k in range(1, 3):
        yy = c[1] + int(r * (0.85 + 0.2 * k))
        cv2.line(im, (c[0] - bw // 2, yy), (c[0] + bw // 2, yy), ink, max(2, S // 90))
    fil = np.array([[c[0] - r // 3, c[1] + int(r * 0.85)], [c[0] - r // 5, c[1]], [c[0], c[1] + r // 3], [c[0] + r // 5, c[1]], [c[0] + r // 3, c[1] + int(r * 0.85)]], np.int32)
    cv2.polylines(im, [fil], False, ink, max(3, S // 70), cv2.LINE_AA)
    for k in range(7):                                   # rayos
        a = -math.pi + k * math.pi / 6 + (0.12 if pose % 2 else 0)
        p0 = (int(c[0] + r * 1.25 * math.cos(a)), int(c[1] + r * 1.25 * math.sin(a)))
        p1 = (int(c[0] + r * (1.55 + 0.1 * (pose % 2)) * math.cos(a)), int(c[1] + r * (1.55 + 0.1 * (pose % 2)) * math.sin(a)))
        cv2.line(im, p0, p1, (40, 60, 230, 255), max(4, S // 40), cv2.LINE_AA)
    return im

def re_cutout(f, it, i, W, H, face, R=None):
    """Ilustración recortada con borde blanco sobre un papel de borde dentado y estrella detrás. Usa `src` (PNG con
    alfa) o la ilustración por código `art: 'bulb'`. x,y centro; size (de H); cambia de pose cada `every` cuadros
    (giro ±`wob` grados); paper {x0, color} dibuja el papel dentado desde x0 hasta el borde derecho."""
    lf = i - it["at"]
    if lf < 0:
        return
    pp = it.get("paper")
    if pp:
        FH = f.shape[0]                                      # el papel dentado llega al pie del cuadro real
        key = ("paper", W, FH, str(pp))
        if key not in _cache:
            layer = re_background(W, FH, pp.get("color", "#c98a2b"), "paint", None, 5).copy()
            m = np.zeros((FH, W), np.uint8)
            pts = [[W, 0]]
            n = 9 if FH <= W else 15
            for k in range(n + 1):
                pts.append([int((pp["x0"] + (0.05 if k % 2 else 0) + 0.015 * math.sin(k * 2.1)) * W), int(k * FH / n)])
            pts.append([W, FH])
            cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
            _cache[key] = np.dstack([layer, m])
        _paste(f, _cache[key], 0, 0)
    S = int(it.get("size", 0.6) * H)
    cx, cy = it["x"] * W, it["y"] * H
    pose = lf // it.get("every", 3)
    st = it.get("star")
    if st:
        pts = []
        for k in range(20):
            rr = (st.get("r", 0.36) if k % 2 == 0 else st.get("r", 0.36) * 0.55) * H
            a = k * math.pi / 10 + 0.15
            pts.append([cx + rr * math.cos(a), cy + rr * math.sin(a)])
        cv2.fillPoly(f, [np.round(np.array(pts) * 8).astype(np.int32)], _bgr(st.get("color", "#d7261e")), cv2.LINE_AA, shift=3)
    key = ("cut", it.get("art", it.get("src")), S, pose % 2)
    if key not in _cache:
        if it.get("src"):
            p = it["src"] if os.path.isabs(it["src"]) else os.path.join(getattr(R, "base", "."), it["src"])
            im = cv2.resize(cv2.imread(p, cv2.IMREAD_UNCHANGED), (S, S), interpolation=cv2.INTER_AREA)
        else:
            im = _bulb(S, pose)
        bw = max(3, int(S * it.get("edge", 0.022)))
        dil = cv2.dilate(im[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * bw + 1, 2 * bw + 1)))
        out = np.zeros_like(im); out[..., :3] = 255; out[..., 3] = dil
        a = im[..., 3:4].astype(np.uint16)
        out[..., :3] = ((out[..., :3].astype(np.uint16) * (255 - a) + im[..., :3].astype(np.uint16) * a) // 255).astype(np.uint8)
        Mr = cv2.getRotationMatrix2D((S / 2, S / 2), it.get("wob", 5) * (1 if pose % 2 else -1), 1.0)
        _cache[key] = cv2.warpAffine(out, Mr, (S, S), flags=cv2.INTER_LINEAR)
    _paste(f, _cache[key], cx - S / 2, cy - S / 2)

def _walker(S, pose, color):
    """Lámpara peatonal: disco oscuro con peatón de puntos."""
    im = np.zeros((S, S, 4), np.uint8)
    c = S // 2
    cv2.circle(im, (c, c), c - 1, (18, 22, 20, 255), -1, cv2.LINE_AA)
    cv2.circle(im, (c, c), c - 1, (60, 30, 30, 255), max(1, S // 30), cv2.LINE_AA)
    fig = np.zeros((S, S), np.uint8)
    u = S / 100.0
    P = lambda x, y: (int(c + x * u), int(c + y * u))
    sw = [14, -6, 8, -12][pose % 4]
    cv2.circle(fig, P(2, -27), int(7 * u), 255, -1, cv2.LINE_AA)
    cv2.line(fig, P(0, -17), P(-2, 8), 255, int(11 * u), cv2.LINE_AA)
    cv2.line(fig, P(-2, 8), P(-2 - sw, 30), 255, int(7 * u), cv2.LINE_AA)
    cv2.line(fig, P(-2, 8), P(-2 + sw, 30), 255, int(7 * u), cv2.LINE_AA)
    cv2.line(fig, P(0, -14), P(sw * 0.9, 2), 255, int(5 * u), cv2.LINE_AA)
    cv2.line(fig, P(0, -14), P(-sw * 0.9, 2), 255, int(5 * u), cv2.LINE_AA)
    yy, xx = np.mgrid[0:S, 0:S]
    d = max(3, int(4 * u))
    dots = (((xx % d) < d * 0.7) & ((yy % d) < d * 0.7)).astype(np.uint8)
    fig = fig * dots
    glow = cv2.GaussianBlur(fig, (0, 0), 3 * u)
    a = np.maximum(fig, glow // 2)[..., None].astype(np.uint16)
    col = np.array(color, np.uint16)
    im[..., :3] = ((im[..., :3].astype(np.uint16) * (255 - a) + col * a) // 255).astype(np.uint8)
    return im

def re_icons(f, it, i, W, H, face):
    """Columna de iconos (semáforo peatonal por código): x; r (de H); pitch (de H); cada lámpara cambia de pose cada
    `every` cuadros (3) y una se pone roja; la columna sube `drift` (de H) por cuadro."""
    lf = i - it["at"]
    if lf < 0:
        return
    S = int(it.get("r", 0.047) * H) * 2
    pitch = it.get("pitch", 0.093) * H
    cx = it["x"] * W
    step = lf // it.get("every", 3)
    n = int(f.shape[0] / pitch) + 3                         # la columna cubre el alto real del cuadro
    off = (lf * it.get("drift", 0.004) * H) % pitch
    grow = min(n, 2 + lf // 2)                              # entra de abajo hacia arriba
    for k in range(n):
        if k < n - grow:
            continue
        y = (k - 0.5) * pitch - off + pitch * 0.5
        h = (k * 7 + step * 3) % 11
        red = (h == 0)
        key = ("walk", S, (k + step) % 4, red)
        if key not in _cache:
            _cache[key] = _walker(S, (k + step) % 4, (60, 70, 240) if red else (150, 240, 120))
        _paste(f, _cache[key], cx - S / 2, y - S / 2)

def _head(S, pal):
    """Tarjeta pop por código: perfil de cabeza con «cerebro» de trazos. pal = (fondo, cabeza, cerebro, tinta)."""
    im = np.empty((S, S, 3), np.uint8); im[:] = _bgr(pal[0])
    u = S / 100.0
    P = lambda x, y: [int(x * u), int(y * u)]
    head = np.array([P(30, 100), P(30, 78), P(18, 62), P(16, 40), P(26, 20), P(48, 10), P(70, 14), P(82, 30), P(84, 46), P(92, 60), P(84, 63),
                     P(85, 72), P(80, 76), P(81, 84), P(70, 88), P(62, 100)], np.int32)
    cv2.fillPoly(im, [head], _bgr(pal[1]), cv2.LINE_AA)
    cv2.ellipse(im, tuple(P(50, 36)), (int(27 * u), int(19 * u)), -8, 0, 360, _bgr(pal[2]), -1, cv2.LINE_AA)
    rng = np.random.default_rng(3)
    for k in range(9):
        t = np.linspace(0, 1, 14)
        x = 28 + 44 * t
        y = 24 + k * 3.0 + 3.5 * np.sin(t * 9 + k * 1.7) + rng.normal(0, 0.3, 14)
        pts = np.array([P(a, b) for a, b in zip(x, y)], np.int32)
        ok = [p for p in pts if ((p[0] / u - 50) / 27) ** 2 + ((p[1] / u - 36) / 19) ** 2 < 0.92]
        if len(ok) > 2:
            cv2.polylines(im, [np.array(ok, np.int32)], False, _bgr(pal[3]), max(1, int(1.3 * u)), cv2.LINE_AA)
    cv2.polylines(im, [head], False, _bgr(pal[3]), max(1, int(1.2 * u)), cv2.LINE_AA)
    return im

POP_PALETTES = [("#19c5d6", "#f4d21f", "#e8402a", "#1a1a1a"), ("#f26a1b", "#f2a9c4", "#f4d21f", "#1a1a1a"),
                ("#e8177f", "#f4d21f", "#19c5d6", "#1a1a1a"), ("#2fd16b", "#b06bd6", "#f2a9c4", "#1a1a1a"),
                ("#e8402a", "#1f3fd6", "#f4d21f", "#1a1a1a")]

def re_pop_tile(f, it, i, W, H, face):
    """Tarjeta pop cuadrada generada por código que cambia de paleta cada `every` cuadros (3): x,y centro; size (de H)."""
    lf = i - it["at"]
    if lf < 0:
        return
    S = int(it["size"] * H)
    pals = it.get("palettes", POP_PALETTES)
    j = (lf // it.get("every", 3)) % len(pals)
    key = ("head", S, j, str(pals[j]))
    if key not in _cache:
        im = _head(S, pals[j])
        b = max(1, S // 90)
        _cache[key] = cv2.copyMakeBorder(im, b, b, b, b, cv2.BORDER_CONSTANT, value=(235, 235, 235))
    im = _cache[key]
    x0, y0 = int(it["x"] * W - im.shape[1] / 2), int(it["y"] * H - im.shape[0] / 2)
    f[max(0, y0):y0 + im.shape[0], max(0, x0):x0 + im.shape[1]] = im[max(0, -y0):, max(0, -x0):][:f.shape[0] - max(0, y0), :W - max(0, x0)]

def re_parens(f, it, i, W, H, face):
    """Paréntesis finos a los lados del bloque central: x0, x1 (de W), y (de H), h (de H); se abren `open` por cuadro."""
    lf = i - it["at"]
    if lf < 0:
        return
    col = _bgr(it.get("color", "#ffffff"))
    hh = it.get("h", 0.07) * H
    d = lf * it.get("open", 0.0006)
    for xx, sgn in ((it["x0"] - d, 1), (it["x1"] + d, -1)):
        cx = xx * W + sgn * hh * 0.9
        ang = 180 if sgn == 1 else 0
        cv2.ellipse(f, (int(cx), int(it["y"] * H)), (int(hh * 0.9), int(hh)), 0, ang - 32, ang + 32, col, max(1, int(H * 0.003)), cv2.LINE_AA)

def re_disc(f, it, i, W, H, face):
    """Disco plano (para el destello de 1 cuadro del arranque): x,y,r,color."""
    if i < it["at"] or i >= it["at"] + it.get("dur", 9999):
        return
    cv2.circle(f, (int(it["x"] * W), int(it["y"] * H)), int(it["r"] * H), _bgr(it["color"]), -1, cv2.LINE_AA)

def re_brand(f, it, i, W, H, face):
    """Cierre: marca pequeña centrada (glifo por código + nombre + lema) con entrada por opacidad en `fade` cuadros (10)."""
    lf = i - it["at"]
    if lf < 0:
        return
    al = min(1.0, (lf + 1) / it.get("fade", 10))
    cx, y = it.get("x", 0.5) * W, it.get("y", 0.5) * H
    col = it.get("color", "#d8d2c0")
    g = int(H * 0.012)
    if it.get("glyph", True):
        ov = f.copy()
        for a in range(4):
            ang = a * math.pi / 2 + math.pi / 4
            cv2.circle(ov, (int(cx + g * 0.8 * math.cos(ang)), int(y - H * 0.03 + g * 0.8 * math.sin(ang))), int(g * 0.62), _bgr(col), max(1, int(H * 0.0016)), cv2.LINE_AA)
        cv2.addWeighted(ov, al, f, 1 - al, 0, f)
    img, ox, oy = re_text(it["name"], it.get("size", 0.017) * H, col, False, it.get("name_face", face), tracking=it.get("tracking", 0.12), grain=0)
    _paste(f, img, cx - img.shape[1] / 2, y - oy, al)
    if it.get("tag"):
        al2 = min(1.0, max(0.0, (lf - it.get("tag_delay", 6) + 1) / it.get("fade", 10)))
        img, ox, oy = re_text(it["tag"], it.get("tag_size", 0.0125) * H, it.get("tag_color", "#a8a8a8"), False, face, grain=0)
        _paste(f, img, cx - img.shape[1] / 2, y + H * 0.04 - oy, al2)
    for k, ln in enumerate(it.get("cta", [])):               # Versión AI Lab School: CTA debajo
        al3 = min(1.0, max(0.0, (lf - 14 - 6 * k + 1) / 8))
        img, ox, oy = re_text(ln[0], ln[1] * H, ln[2], False, face, grain=0)
        _paste(f, img, cx - img.shape[1] / 2, y + H * (0.11 + 0.075 * k) - oy, al3)

ITEMS = {"block": re_block, "link": re_link, "oval": re_oval, "brackets": re_brackets, "sparkle": re_sparkle,
         "pop_image": re_pop_image, "circle": re_circle, "dots_image": re_dots_image, "sticker": re_sticker,
         "cutout": re_cutout, "icons": re_icons, "pop_tile": re_pop_tile, "parens": re_parens, "disc": re_disc, "brand": re_brand}
_NEEDS_R = {"pop_image", "circle", "dots_image", "cutout"}

# ----------------------------------------------------------------------------- otros formatos (16:9, 9:16, 1:1)
# El estilo se midió en 4:3 (1440x1080): x = fracción del ancho, y = fracción del alto, tamaños = fracción del alto.
# Fuera de 4:3 las piezas reciben como «alto» una unidad de referencia y su y ya convertida, así ninguna se deforma:
#   16:9  misma unidad (el alto); las fotos conservan su proporción 4:3 (ancho medido sobre alto x 4/3).
#   9:16  texto sobre el lado corto (misma altura de letra en px que en 4:3); fotos, círculos e ilustraciones sobre
#         ancho x 3/4 (mismo tamaño relativo al ancho); x, y se llevan al área segura (y 0.10–0.82, x 0.035–0.965).
_TEXTO = ("block", "link", "oval", "brackets", "sparkle", "brand", "parens")

def _formato(W, H, s):
    r = W / float(H)
    if 1.25 <= r <= 1.45 or s.get("ajusta") is False:
        return None
    if r > 1.45:
        return {"ut": H, "ug": H, "wr": H * 4 / 3.0, "hr": H, "fx": lambda v: v, "fy": lambda v: v, "lim": (.03 * W, .97 * W)}
    a = PE.area_segura(W, H)
    y0, y1 = (a[1] - .03, a[3] + .06) if r < .85 else (0.0, 1.0)
    return {"ut": min(W, H), "ug": W * .75, "wr": W, "hr": W * .75, "fx": lambda v: .035 + .93 * v,
            "fy": lambda v: y0 + (y1 - y0) * v, "lim": (a[0] * W, a[2] * W)}

def _adapta(it, F, W, H):
    """Copia de la pieza con x, y convertidas y la unidad («alto») que debe recibir."""
    t = it["type"]
    Hi = int(round(F["ut"] if t in _TEXTO else F["ug"]))
    o = dict(it)
    for k in ("x", "x0", "x1"):
        if k in o:
            o[k] = F["fx"](o[k])
    for k in ("y", "y0", "y1"):
        if k in o:
            o[k] = F["fy"](o[k]) * H / Hi
    if t == "pop_image":                                     # la foto conserva su proporción
        o["w"] = it["w"] * F["wr"] / W
        o["h"] = it["h"] * F["hr"] / Hi
    elif t == "dots_image":
        cx, cy = (o["x0"] + o["x1"]) / 2, (o["y0"] + o["y1"]) / 2
        hw, hh = (it["x1"] - it["x0"]) / 2 * F["wr"] / W, (it["y1"] - it["y0"]) / 2 * F["hr"] / Hi
        o.update(x0=cx - hw, x1=cx + hw, y0=cy - hh, y1=cy + hh)
    elif t == "block":
        o["_lim"] = F["lim"]
    elif t == "oval" and "rx" in o and W < H:
        o["rx"] = it["rx"] * F["wr"] / W
    return o, int(round(Hi))

def re_card(R, s, i, k):
    """Tarjeta completa. Claves del plano: bg (hex), tex ('vhs'|'paper'|'paint'|'none'), guides {'h':[],'v':[]},
    push (zoom por segundo, 0.03 medido), grain (true), face ('Fredoka' | 'Montserrat-ExtraBold'), items [...]."""
    W, H = R.W, R.H
    face = s.get("face", "Fredoka")
    F = _formato(W, H, s)
    g = s.get("guides")
    if F and g:
        g = {"h": [F["fy"](v) for v in g.get("h", [])], "v": [F["fx"](v) for v in g.get("v", [])]}
    f = re_background(W, H, s.get("bg", "#000000"), s.get("tex", "vhs"), g, s.get("seed", k),
                      s.get("line_color"), s.get("guide_color", "#96875a"), F["ug"] if F else None).copy()
    for it in s.get("items", []):
        fn = ITEMS[it["type"]]
        Hi = H
        if F:
            it, Hi = _adapta(it, F, W, H)
        if it["type"] in _NEEDS_R:
            fn(f, it, i, W, Hi, face, R)
        else:
            fn(f, it, i, W, Hi, face)
    push = s.get("push", 0.03)
    if push:
        sc = 1.0 + push * i / R.fps
        M = np.float32([[sc, 0, (1 - sc) * W / 2], [0, sc, (1 - sc) * H / 2]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if s.get("grain", True):
        pos, neg = _noise(W, H, i + k)
        f = cv2.subtract(cv2.add(f, pos), neg)
    return f

SHOTS = {"re_card": re_card}
GFX = {}
TRANS = {}
POST = {}
