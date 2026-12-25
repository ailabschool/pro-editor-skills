"""sx_ · Siluetas + tipografía experimental (referencias Instagram Dfph8HIJt_d y DXB-_QLCAEs).

Escenas (SHOTS):
  sx_palabra    fondo (foto o video con cámara) + palabra GIGANTE (color, negativo del fondo `fg_neg`, video/textura dentro de
                las letras, contorno, diferencia) + silueta delante/detrás (`eco`, `rayos`) + decoración (tinta, estrellas, sol,
                figuras o mates propios, líneas punteadas) + etiqueta pequeña tecleada.
  sx_figuras    personas dibujadas por código: luminosas sobre negro o de tinta sobre blanco con viñeta.
  sx_boceto     boceto técnico por código (péndulo, calculadora, dispositivo, regla) a lápiz, plano luminoso o rosa.
  sx_cuadricula escalera de losetas con hueco central y luz de farol.
  sx_cono       cono de luz con figura y palabra tecleada letra por letra.
Gráficos (GFX): sx_hud (etiquetas de esquina constantes), sx_frase (frase amarilla abajo), sx_fade («[fade to black]»), sx_bokeh.
POST: sx_rgb (falla RGB con rebanadas).
Todo en uint8 + OpenCV. Las texturas se calculan a 320x180 y se amplían.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "fonts")
FONTS = {
    "black": ("sx/Inter-var.ttf", 900), "bold": ("sx/Inter-var.ttf", 700), "ital": ("sx/Inter-Italic-var.ttf", 700),
    "mont": ("Montserrat-Black.ttf", None), "montb": ("Montserrat-Bold.ttf", None),
    "slab": ("sx/AlfaSlabOne-Regular.ttf", None), "round": ("sx/Righteous-Regular.ttf", None),
    "script": ("sx/GreatVibes-Regular.ttf", None), "hud": ("sx/BarlowSemiCondensed-ExtraBold.ttf", None),
    "mono": ("sx/IBMPlexMono-Medium.ttf", None), "mano": ("sx/ShadowsIntoLight.ttf", None),
}
_C = {}
_AHORA = {"R": None, "n": 30}                  # render y duración del plano en curso (los fija cada escena)


def _font(name, px):
    k = ("f", name, px)
    if k not in _C:
        p, wt = FONTS.get(name, (name, None))
        f = ImageFont.truetype(os.path.join(FD, p) if not os.path.isabs(p) else p, px)
        if wt:
            try:
                ax = f.get_variation_axes()
                f.set_variation_by_axes([wt if (a.get("name") in (b"Weight", "Weight")) else a["default"] if a.get("name") not in (b"Optical Size", "Optical Size") else 32 for a in ax])
            except Exception:
                pass
        _C[k] = f
    return _C[k]


def _tmask(text, name, px, tr=-0.03):
    """Máscara uint8 ajustada de un texto en una línea."""
    k = ("t", text, name, px, tr)
    if k not in _C:
        f = _font(name, px)
        xs, x = [], 0.0
        for ch in text:
            xs.append(x); x += f.getlength(ch) + tr * px
        asc, desc = f.getmetrics()
        im = Image.new("L", (int(x) + px, asc + desc + px // 2), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(text, xs):
            d.text((px // 4 + cx, px // 8), ch, font=f, fill=255)
        a = np.asarray(im)
        ys, xx = np.where(a > 8)
        _C[k] = a[ys.min():ys.max() + 1, xx.min():xx.max() + 1].copy() if len(ys) else np.zeros((2, 2), np.uint8)
    return _C[k]


def _nat(W, H):
    return PE.fmt(W, H) == "h"


def _S(W, H):
    """Unidad de los OBJETOS (silueta, figuras, tinta, discos). El estilo se midió en 16:9 (fracción del alto); en vertical
    es la media geométrica de ancho y alto (1440 en 1080×1920): ni diminutos ni fuera de cuadro."""
    return H if _nat(W, H) else int(math.sqrt(W * H))


def _T(W, H):
    """Unidad del TEXTO chico (HUD, etiquetas, frase): alto en 16:9; 1.3 × lado corto en vertical (se lee en celular)."""
    return H if _nat(W, H) else PE.corto(W, H) * (1.3 if PE.fmt(W, H) == "v" else 1.0)


def _cabe(m, maxw):
    """Reduce una máscara de texto si pasa de maxw px de ancho."""
    if m.shape[1] <= maxw:
        return m
    k = maxw / float(m.shape[1])
    return cv2.resize(m, (int(maxw), max(1, int(m.shape[0] * k))), interpolation=cv2.INTER_AREA)


def _renglones(text, name, px, tr, maxw):
    """Parte un texto en renglones que caben en maxw px (por palabras). -> lista de textos."""
    out, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if cur and _tmask(t, name, px, tr).shape[1] > maxw:
            out.append(cur); cur = w
        else:
            cur = t
    return out + [cur]


def _fit_px(lines, name, W, H, fit, maxh, tr):
    """Tamaño en px para que la línea más ancha mida fit*W sin pasar de maxh*H de alto por línea."""
    k = ("p", tuple(lines), name, W, H, fit, maxh, tr)
    if k not in _C:
        ws = [_tmask(l, name, 200, tr).shape[1] for l in lines]
        hs = [_tmask(l, name, 200, tr).shape[0] for l in lines]
        _C[k] = max(8, int(min(200 * fit * W / max(ws), 200 * maxh * H / max(hs))))
    return _C[k]


def _paste(dst, m, cx, cy):
    """Pega máscara m (uint8) centrada en cx, cy con máximo."""
    h, w = m.shape; H, W = dst.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    a0, b0 = max(0, x0), max(0, y0); a1, b1 = min(W, x0 + w), min(H, y0 + h)
    if a1 > a0 and b1 > b0:
        r = dst[b0:b1, a0:a1]
        np.maximum(r, m[b0 - y0:b1 - y0, a0 - x0:a1 - x0], out=r)


def _over(dst, src, m):
    """dst = dst*(1-m) + src*m; src puede ser color BGR o imagen."""
    if isinstance(src, (tuple, list)):
        src = np.full_like(dst, src)
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(dst, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(src, m3, scale=1 / 255))


def _glow(dst, m, color, r=18, k=1.0):
    """Suma un resplandor del color alrededor de la máscara."""
    H, W = m.shape
    s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), max(r / 4, 1))
    s = cv2.resize(s, (W, H))
    col = np.full_like(dst, color)
    return cv2.add(dst, cv2.multiply(col, cv2.merge([s, s, s]), scale=k / 255))


def _rng(seed):
    return np.random.default_rng(int(seed) & 0x7fffffff)


def _ease(p):
    return 1 - (1 - min(max(p, 0), 1)) ** 3


# ----------------------------------------------------------------------------- fondos y texturas
def _grad(W, H, stops, horiz=False):
    k = ("g", W, H, str(stops), horiz)
    if k not in _C:
        n = W if horiz else H
        xs = np.linspace(0, 1, n)
        ps = [s[0] for s in stops]
        cs = np.array([PE.hex2bgr(s[1]) for s in stops], np.float32)
        col = np.stack([np.interp(xs, ps, cs[:, c]) for c in range(3)], 1).astype(np.uint8)
        g = np.repeat(col[None, :, :], H, 0) if horiz else np.repeat(col[:, None, :], W, 1)
        _C[k] = np.ascontiguousarray(g)
    return _C[k]


def _radial(W, H, c0, c1, cx=.5, cy=.5, r=.6, gamma=1.0):
    k = ("r", W, H, c0, c1, cx, cy, r, gamma)
    if k not in _C:
        w, h = W // 4, H // 4
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xx / w - cx) ** 2 + ((yy / h - cy) * H / W) ** 2) / r
        t = np.clip(d, 0, 1) ** gamma
        a, b = np.array(PE.hex2bgr(c0), np.float32), np.array(PE.hex2bgr(c1), np.float32)
        im = (a[None, None] * (1 - t[..., None]) + b[None, None] * t[..., None]).astype(np.uint8)
        _C[k] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return _C[k]


def _noise(seed, w=320, h=180, oct=5):
    k = ("n", seed, w, h, oct)
    if k not in _C:
        r = _rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
        for o in range(oct):
            c = 3 * 2 ** (o + 1)
            n = r.random((max(2, c * h // w + 1), c + 1)).astype(np.float32)
            out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tot += amp; amp *= .55
        _C[k] = out / tot
    return _C[k]


TEX = {
    "sol": [[0, "#1a0200"], [.35, "#a11400"], [.6, "#ff6a00"], [.82, "#ffc21a"], [1, "#fff6c8"]],
    "fuego": [[0, "#120000"], [.4, "#c41c00"], [.7, "#ff8a00"], [1, "#ffe9a0"]],
    "nebula": [[0, "#05030f"], [.35, "#2a1466"], [.6, "#b02a9a"], [.8, "#ff7ab0"], [1, "#ffffff"]],
    "nebula2": [[0, "#02040c"], [.4, "#0b2c6e"], [.65, "#1f8fd0"], [.85, "#9fe8ff"], [1, "#ffffff"]],
    "agua": [[0, "#010814"], [.4, "#06305c"], [.7, "#1a7fc0"], [.9, "#8fe0ff"], [1, "#ffffff"]],
    "hielo": [[0, "#0a2a8c"], [.3, "#1f6fe0"], [.55, "#39c0ff"], [.8, "#d8f6ff"], [1, "#ffffff"]],
    "solar": [[0, "#c41400"], [.3, "#ff5a00"], [.6, "#ffd400"], [.85, "#fff36a"], [1, "#ffffff"]],
    "gris": [[0, "#0a0a0a"], [.5, "#7a7a7a"], [1, "#f4f4f4"]],
    "madera": [[0, "#120805"], [.5, "#3a1c10"], [1, "#6a3a22"]],
}


def _tex(kind, W, H, i, seed=1, stretch=1.0, speed=1.0):
    """Textura animada barata: ruido deformado + mapa de color."""
    w, h = 320, 180
    a, b = _noise(seed, w, h), _noise(seed + 7, w, h, 3)
    ph = i * .11 * speed
    if stretch != 1.0:      # barrido horizontal (rayas de velocidad)
        a = cv2.resize(cv2.resize(a, (max(3, int(w / stretch)), h), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC)
        b = cv2.resize(cv2.resize(b, (max(3, int(w / stretch)), h), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC)
    v = .5 + .5 * np.sin(a * 9 + b * 5 + ph) * np.cos(b * 7 - ph * .7)
    v = np.clip(v * .75 + a * .45 - .1, 0, 1)
    k = ("lut", kind)
    if k not in _C:
        st = TEX[kind]; xs = np.linspace(0, 1, 256)
        cs = np.array([PE.hex2bgr(s[1]) for s in st], np.float32)
        _C[k] = np.stack([np.interp(xs, [s[0] for s in st], cs[:, c]) for c in range(3)], 1).astype(np.uint8)
    im = _C[k][(v * 255).astype(np.uint8)]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)


def _paper(W, H, color="#e6e2da", seed=3):
    k = ("pp", W, H, color, seed)
    if k not in _C:
        f = np.full((H, W, 3), PE.hex2bgr(color), np.uint8)
        r = _rng(seed)
        n = cv2.resize(r.normal(0, 5, (H // 2, W // 2)).astype(np.float32), (W, H))
        f = np.clip(f.astype(np.int16) + n[..., None].astype(np.int16), 0, 255).astype(np.uint8)
        c = tuple(int(x * .86) for x in PE.hex2bgr(color))
        for gy in range(1, 4):                       # crucecitas de registro
            for gx in range(1, 6):
                x, y = int(W * gx / 6), int(H * gy / 4)
                cv2.line(f, (x - 14, y), (x + 14, y), c, 1); cv2.line(f, (x, y - 14), (x, y + 14), c, 1)
        _C[k] = f
    return _C[k]


def _val(v, p):
    return v[0] + (v[1] - v[0]) * p if isinstance(v, (list, tuple)) else v


def _toma(R, b, i, W, H):
    """Foto o video con cámara: s (escala, número o [a, b]), x, y (corrimiento en fracción del cuadro), rz (grados), flip,
    contraste (con `pivote` 0–255), sat, look (el del motor), curva 'sale' (frena) o 'lineal'."""
    im = R.source(b["src"]).frame(b.get("in", 0) + i / R.fps * b.get("speed", 1.0))
    p = min(i / max(b.get("dur", _AHORA["n"]) - 1.0, 1), 1.3)
    if b.get("curva") == "sale":
        p = 1 - (1 - min(p, 1)) ** 2.4
    sh, sw = im.shape[:2]
    s = max(W / sw, H / sh) * _val(b.get("s", [1.04, 1.12]), p)
    M = cv2.getRotationMatrix2D((sw / 2, sh / 2), _val(b.get("rz", 0), p), s)
    if b.get("flip"):
        M = M @ np.array([[-1, 0, sw], [0, 1, 0], [0, 0, 1]], np.float64)
    M[0, 2] += W / 2 - sw / 2 + _val(b.get("x", 0), p) * W
    M[1, 2] += H / 2 - sh / 2 + _val(b.get("y", 0), p) * H
    f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if b.get("contraste"):
        f = cv2.convertScaleAbs(f, alpha=b["contraste"], beta=0) if not b.get("pivote") else \
            cv2.add(cv2.convertScaleAbs(cv2.subtract(f, (b["pivote"],) * 3 + (0,)), alpha=b["contraste"]), (b.get("base", 0),) * 3 + (0,))
    if b.get("sat") is not None:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, b["sat"], cv2.merge([g, g, g]), 1 - b["sat"], 0)
    if b.get("look"):
        f = PE.grade(f, b["look"])
    return f


def _negativo(f, k, sat=1.0, piso=0.0):
    """Relleno de letra: el negativo del fondo, con contraste y color subidos para que la palabra se lea de lejos.
    k = 1 (negativo simple) a 2.2 (muy marcado). sat < 1 apaga el color: úsalo cuando el fondo tiene muchos tonos.
    piso (0-1): lo más oscura que puede quedar la letra cuando detrás hay una luz fuerte."""
    g = cv2.bitwise_not(f).astype(np.float32) / 255
    l = g.max(2, keepdims=True)
    c = np.clip(g * (1 / np.clip(l, .25, 1)) ** (.55 * k), 0, 1)          # luz hacia arriba sin perder el tono
    m = c.mean(2, keepdims=True)
    return ((piso + (1 - piso) * np.clip(m + (c - m) * (1 + .35 * k) * sat, 0, 1)) * 255).astype(np.uint8)


def _bg(R, b, i, W, H):
    """Fondo: '#hex' o dict {type: grad|radial|paper|vin|stripes|tex|video|grid, ...}."""
    if b is None:
        b = "#000000"
    if isinstance(b, str):
        return np.full((H, W, 3), PE.hex2bgr(b), np.uint8)
    t = b.get("type", "grad")
    if t == "grad":
        return _grad(W, H, b["stops"], b.get("horiz", False)).copy()
    if t == "radial":
        return _radial(W, H, b["c0"], b["c1"], b.get("cx", .5), b.get("cy", .5), b.get("r", .6), b.get("gamma", 1.0)).copy()
    if t == "paper":
        return _paper(W, H, b.get("color", "#e6e2da")).copy()
    if t == "vin":            # blanco con viñeta gris (figuras de tinta)
        return _radial(W, H, b.get("c0", "#ffffff"), b.get("c1", "#b9b9b9"), b.get("cx", .5), b.get("cy", .5), b.get("r", .75), 2.2).copy()
    if t == "stripes":        # bandas horizontales desenfocadas
        k = ("st", W, H, str(b))
        if k not in _C:
            r = _rng(b.get("seed", 5)); c0 = np.array(PE.hex2bgr(b.get("c0", "#0a1466")), np.float32); c1 = np.array(PE.hex2bgr(b.get("c1", "#1f5fd0")), np.float32)
            col = r.random((24, 1)).astype(np.float32)
            col = cv2.GaussianBlur(cv2.resize(col, (1, H), interpolation=cv2.INTER_NEAREST), (0, 0), 6)
            _C[k] = np.ascontiguousarray(np.repeat((c0[None, None] * (1 - col[..., None]) + c1[None, None] * col[..., None]).astype(np.uint8), W, 1))
        return _C[k].copy()
    if t == "tex":
        f = _tex(b.get("kind", "sol"), W, H, i + b.get("off", 0), b.get("seed", 1), b.get("stretch", 1.0), b.get("speed", 1.0))
        if b.get("zoom"):
            f = PE.zoom_blur(f, b["zoom"])
        return f
    if t == "video" and (isinstance(b.get("s"), list) or "x" in b or "y" in b or "rz" in b or "contraste" in b or "flip" in b):
        return _toma(R, b, i, W, H)
    if t == "foto":
        return _toma(R, b, i, W, H)
    if t == "video":
        src = R.source(b["src"]).frame(b.get("in", 0) + i / R.fps * b.get("speed", 1.0))
        sh, sw = src.shape[:2]; s = max(W / sw, H / sh) * b.get("s", 1.0)
        f = cv2.resize(src, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        y0, x0 = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2
        f = np.ascontiguousarray(f[y0:y0 + H, x0:x0 + W])
        if b.get("look"):
            f = PE.grade(f, b["look"])
        return f
    if t == "grid":
        f = np.full((H, W, 3), PE.hex2bgr(b.get("color", "#d8d8d0")), np.uint8)
        st = int(H * b.get("cell", .09)); c = PE.hex2bgr(b.get("line", "#ffffff"))
        for x in range(0, W, st):
            cv2.line(f, (x, 0), (x, H), c, 2)
        for y in range(0, H, st):
            cv2.line(f, (0, y), (W, y), c, 2)
        return f
    return np.zeros((H, W, 3), np.uint8)


def _fill(R, spec, i, W, H):
    """Relleno de letras o silueta: '#hex', o un fondo (_bg)."""
    if isinstance(spec, str):
        return PE.hex2bgr(spec)
    return _bg(R, spec, i, W, H)


# ----------------------------------------------------------------------------- silueta (mate de video)
def _clave(src, c):
    """Mate sacado de la propia toma, sin recortar nada antes: sirve cuando la persona se filmó a contraluz.
    c: canal ('y' luz, 'r', 'g', 'b'), corte (0-255: por debajo es persona), gana (dureza del borde),
    llena (tapa huecos: destellos del lente sobre la cabeza), quita [[x0, y0, x1, y1], …] zonas que no son la persona."""
    ch = {"b": 0, "g": 1, "r": 2}.get(c.get("canal", "y"))
    g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY) if ch is None else src[..., ch]
    if c.get("suave", 1.6):
        g = cv2.GaussianBlur(g, (0, 0), c.get("suave", 1.6))
    m = cv2.LUT(g, np.clip((c.get("corte", 60) - np.arange(256)) * float(c.get("gana", 8)), 0, 255).astype(np.uint8))
    h, w = m.shape
    for x0, y0, x1, y1 in c.get("quita", []):
        m[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 0
    if c.get("llena"):
        cs = cv2.findContours(cv2.threshold(m, 128, 255, cv2.THRESH_BINARY)[1], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[-2]
        if cs:                                 # solo la mancha más grande, rellena
            dentro = np.zeros_like(m); cv2.drawContours(dentro, [max(cs, key=cv2.contourArea)], -1, 255, -1)
            cerca = cv2.dilate(dentro, np.ones((7, 7), np.uint8))
            m = cv2.bitwise_and(cv2.max(m, cv2.erode(dentro, np.ones((5, 5), np.uint8))), cerca)
    return m


def _sigue(m, lado, ancho=.35):
    """La persona llega cortada a la orilla de su toma: su espalda sigue bajando con la misma pendiente, para poder recorrerla
    hacia el centro sin que se vea el corte recto. Devuelve el mate ensanchado por `lado` ('der' o 'izq')."""
    if lado == "izq":
        return cv2.flip(_sigue(cv2.flip(m, 1), "der", ancho), 1)
    h, w = m.shape
    ys = [int(np.argmax(m[:, c] > 128)) if (m[:, c] > 128).any() else h for c in (w - 90, w - 45, w - 3)]
    ex = int(w * ancho); out = np.zeros((h, w + ex), np.uint8); out[:, :w] = m
    if ys[-1] >= h:
        return out
    pend = min(max((ys[2] - ys[0]) / 87.0, .3), 1.6)
    j = np.arange(0, ex, 6, np.float32); y = ys[2] + pend * j + .0011 * j * j
    pts = np.int32([[w - 14, h], [w - 14, ys[2] - pend * 11 + 3]] + [[w - 3 + a, min(b, h)] for a, b in zip(j, y)] + [[w + ex, h]])
    capa = np.zeros_like(out); cv2.fillPoly(capa, [pts], 255, cv2.LINE_AA)
    out = cv2.max(out, capa)
    a = slice(w - 90, w + 90)                  # la junta se cierra para que no quede una muesca
    out[:, a] = cv2.morphologyEx(out[:, a], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (75, 75)))
    return out


def _sil(R, sp, i, W, H):
    """Máscara de la silueta a partir de un mate gris (video). sp: {matte, in, speed, h (alto de la fuente en fracción), x, y_bottom, flip, rise:[a,b]}."""
    src = R.source(sp["matte"]).frame(sp.get("in", 0) + i / R.fps * sp.get("speed", 1.0))
    g = _clave(src, sp["clave"]) if sp.get("clave") else src[..., 1] if src.ndim == 3 else src
    gw, antes = g.shape[1], 0                  # ancho de la toma original: el ancla se mide ahí
    if sp.get("sigue"):
        g = _sigue(g, sp["sigue"]); antes = g.shape[1] - gw if sp["sigue"] == "izq" else 0
    if sp.get("flip"):
        g = cv2.flip(g, 1)
    if sp.get("fino"):                         # mate ya limpio (PNG con pelo): cámara propia, sin endurecer el borde
        p = i / max(sp.get("dur", _AHORA["n"]) - 1.0, 1)
        s = _val(sp.get("h", .8), p) * _S(W, H) / g.shape[0]
        ax, ay = sp.get("ancla", [.5, 1.0])    # punto del mate que se queda quieto en (x, y_bottom)
        px = gw * ax + antes                   # (con flip, el ancla se da sobre la toma ya volteada)
        if sp.get("flip") and sp.get("sigue"):
            px = gw * ax + (g.shape[1] - gw - antes)
        M = cv2.getRotationMatrix2D((px, g.shape[0] * ay), _val(sp.get("rz", 0), p) + sp.get("vaiven", .4) * math.sin(i * .17), s)
        M[0, 2] += _val(sp.get("x", .5), p) * W - px
        M[1, 2] += _val(sp.get("y_bottom", 1.0), p) * H - g.shape[0] * ay
        return cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR)
    hh = sp.get("h", .8) * _S(W, H); s = hh / g.shape[0]
    g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    g = cv2.GaussianBlur(g, (0, 0), 2.2)
    g = cv2.convertScaleAbs(cv2.subtract(g, 108), alpha=6.0)      # borde duro de recorte
    m = np.zeros((H, W), np.uint8)
    rise = sp.get("rise")
    dy = 0
    if rise:
        p = _ease(i / max(sp.get("rise_frames", 8), 1)); dy = (rise[0] + (rise[1] - rise[0]) * p) * H
    cx = sp.get("x", .5) * W + sp.get("dx", 0) * i * W
    cy = (sp.get("y_bottom", 1.0)) * H - g.shape[0] / 2 + dy
    _paste(m, g, cx, cy)
    return m


def _sil_draw(R, f, m, sp, i, W, H):
    fl = sp.get("fill", "#000000")
    if isinstance(fl, list):                   # lista de rellenos que se relevan cada `cada` cuadros
        fl = fl[min(i // sp.get("cada", 4), len(fl) - 1)]
    ec = sp.get("eco")                         # copias que se alejan detrás: {"n": 4, "dx": .05, "s": .06, "fill": "#fff", "alpha": .8}
    if ec:
        for n in range(ec.get("n", 4), 0, -1):
            k = 1 + ec.get("s", .05) * n
            cx, cy = sp.get("x", .5) if not isinstance(sp.get("x"), list) else sp["x"][0], 1.0
            Me = np.float32([[k, 0, cx * W * (1 - k) + ec.get("dx", .04) * n * W], [0, k, cy * H * (1 - k) + ec.get("dy", 0) * n * H]])
            me = cv2.warpAffine(m, Me, (W, H))
            if ec.get("linea"):
                me = cv2.subtract(cv2.dilate(me, np.ones((3, 3), np.uint8)), cv2.erode(me, np.ones((3, 3), np.uint8)))
            f = _over(f, _fill(R, ec.get("fill", "#ffffff"), i, W, H), cv2.convertScaleAbs(me, alpha=ec.get("alpha", .8) * (1 - (n - 1) / (ec.get("n", 4) + 1.0))))
    if sp.get("glow"):
        f = _glow(f, m, PE.hex2bgr(sp["glow"]), sp.get("glow_r", 40), sp.get("glow_k", 1.0))
    if isinstance(fl, dict) and fl.get("type") == "poster":      # cabeza de un color, camisa de otro (corte por altura)
        ys = np.where(m.max(1) > 128)[0]
        y0 = ys.min() if len(ys) else 0
        cut = int(y0 + (H - y0) * fl.get("cut", .62))
        src = np.full((H, W, 3), PE.hex2bgr(fl["hi"]), np.uint8); src[cut:] = PE.hex2bgr(fl["lo"])
        if fl.get("soft"):
            src = cv2.blur(src, (1, int(H * fl["soft"]) | 1))
        return _over(f, src, m)
    if isinstance(fl, dict) and fl.get("type") == "grad_sil":    # degradado ajustado a la altura de la silueta
        ys = np.where(m.max(1) > 128)[0]
        y0 = ys.min() if len(ys) else 0
        g = _grad(8, max(H - y0, 2), fl["stops"])
        src = np.zeros((H, W, 3), np.uint8); src[y0:] = cv2.resize(g, (W, H - y0))
        return _over(f, src, m)
    return _over(f, _fill(R, fl, i, W, H), m)


# ----------------------------------------------------------------------------- figuras por código
POSES = {   # ángulos en grados desde la vertical hacia abajo: brazo, antebrazo (izq, der), muslo, pierna (izq, der)
    "flota": [(-28, -18), (30, 22), (-8, -4), (10, 6)],
    "pie": [(-8, -4), (8, 4), (-4, -2), (4, 2)],
    "cae": [(-150, -170), (140, 165), (-35, 20), (40, -30)],
    "abre": [(-75, -60), (80, 62), (-16, -10), (18, 12)],
    "corre": [(-60, -140), (50, 120), (-50, 20), (40, 95)],
    "corre2": [(40, 110), (-50, -130), (35, 90), (-45, 15)],
    "baila": [(-110, -60), (95, 150), (-30, 10), (25, -25)],
    "tumbado": [(-40, -80), (60, 30), (-20, 30), (30, -10)],
}


def _fig(pose, hpx, rot=0.0):
    """Máscara de una persona de cuerpo entero dibujada con cápsulas. hpx = alto en px."""
    k = ("fig", pose, int(hpx), int(rot))
    if k not in _C:
        S = 400; c = S // 2
        m = np.zeros((S, S), np.uint8)
        u = S * .42                                  # unidad: medio cuerpo
        def P(x, y): return (int(c + x * u), int(c + y * u))
        def seg(p, ang, L):
            a = math.radians(ang); return (p[0] + math.sin(a) * L, p[1] + math.cos(a) * L)
        (al, afl), (ar, afr), (tl, sl), (tr_, sr) = POSES[pose]
        cv2.circle(m, P(0, -.84), int(u * .145), 255, -1, cv2.LINE_AA)
        cv2.line(m, P(0, -.66), P(0, -.05), 255, int(u * .26), cv2.LINE_AA)
        cv2.line(m, P(-.09, -.62), P(.09, -.62), 255, int(u * .2), cv2.LINE_AA)
        for sx, a1, a2 in ((-.15, al, afl), (.15, ar, afr)):
            p0 = (sx, -.62); p1 = seg(p0, a1, .34); p2 = seg(p1, a2, .32)
            cv2.line(m, P(*p0), P(*p1), 255, int(u * .1), cv2.LINE_AA); cv2.line(m, P(*p1), P(*p2), 255, int(u * .085), cv2.LINE_AA)
        for sx, a1, a2 in ((-.07, tl, sl), (.07, tr_, sr)):
            p0 = (sx, -.06); p1 = seg(p0, a1, .46); p2 = seg(p1, a2, .46)
            cv2.line(m, P(*p0), P(*p1), 255, int(u * .13), cv2.LINE_AA); cv2.line(m, P(*p1), P(*p2), 255, int(u * .105), cv2.LINE_AA)
        if rot:
            m = cv2.warpAffine(m, cv2.getRotationMatrix2D((c, c), rot, 1), (S, S))
        s = hpx / (S * .84)
        _C[k] = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return _C[k]


def _mate_fig(g, i, W, H):
    """Mate propio girado y a tamaño: h (alto en fracción), rot, spin (grados por cuadro), flip, crece (por cuadro)."""
    R = _AHORA["R"]
    src = R.source(g["mate"]).frame(g.get("in", 0) + (i / R.fps * g.get("speed", 1.0) if "in" in g else 0))
    if g.get("caja"):                          # [x0, y0, x1, y1]: solo esa parte de la toma
        x0, y0, x1, y1 = g["caja"]; sh, sw = src.shape[:2]
        src = src[int(y0 * sh):int(y1 * sh), int(x0 * sw):int(x1 * sw)]
    a = _clave(src, g["clave"]) if g.get("clave") else src[..., 1] if src.ndim == 3 else src
    k = g.get("h", .3) * _S(W, H) / a.shape[0] * (1 + g.get("crece", 0) * i)
    if g.get("flip"):
        a = cv2.flip(a, 1)
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    ang = g.get("rot", 0) + g.get("spin", 0) * i
    if ang:
        h, w = a.shape
        c, s_ = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
        W2, H2 = int(w * c + h * s_) + 2, int(w * s_ + h * c) + 2
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1)
        M[0, 2] += (W2 - w) / 2; M[1, 2] += (H2 - h) / 2
        a = cv2.warpAffine(a, M, (W2, H2))
    return a


def _figs_mask(figs, i, W, H, smear=0):
    m = np.zeros((H, W), np.uint8)
    for n, g in enumerate(figs):
        if g.get("mate"):                      # silueta propia (PNG blanco sobre negro) en lugar de la persona por código
            fm = _mate_fig(g, i, W, H)
            _paste(m, fm, (g["x"] + g.get("dx", 0) * i + .002 * math.sin(i * .21 + n)) * W, (g["y"] + g.get("dy", 0) * i + .004 * math.sin(i * .13 + n * 2)) * H)
            continue
        fm = _fig(g.get("pose", "flota"), g.get("h", .2) * _S(W, H), g.get("rot", 0) + g.get("spin", 0) * i)
        x = g["x"] + g.get("dx", 0) * i + .002 * math.sin(i * .21 + n)
        y = g["y"] + g.get("dy", 0) * i + .004 * math.sin(i * .13 + n * 2)
        _paste(m, fm, x * W, y * H)
    if smear:        # corrido vertical hacia arriba (figura que cae)
        k = np.zeros((smear, 1), np.float32); k[smear // 2:] = 2.0 / smear
        m = cv2.max(m, cv2.filter2D(m, -1, k))
    return m


def sx_figuras(R, s, i, k):
    """Personas por código. mode: 'glow' (luminosas sobre negro con luz cálida) | 'tinta' (negras sobre blanco con viñeta) |
    'blanca' (resplandor blanco sobre negro). figs: [{x,y,h,pose,rot,dx,dy,spin}]. smear: px de corrido. inv: [cuadros]."""
    W, H = R.W, R.H
    _AHORA.update(R=R, n=s["dur"])
    mode = s.get("mode", "glow")
    m = _figs_mask(s.get("figs", []), i, W, H, s.get("smear", 0))
    if mode == "tinta":
        f = _bg(R, s.get("bg", {"type": "vin"}), i, W, H)
        if s.get("spot"):                           # mancha gris suave detrás de la figura central
            sp = s["spot"]; g = np.zeros((H // 4, W // 4), np.uint8)
            cv2.circle(g, (int(sp[0] * W / 4), int(sp[1] * H / 4)), int(sp[2] * _S(W, H) / 4), 255, -1)
            g = cv2.GaussianBlur(g, (0, 0), sp[2] * _S(W, H) / 8)
            f = _over(f, (60, 60, 60), cv2.resize(cv2.convertScaleAbs(g, alpha=sp[3] if len(sp) > 3 else .6), (W, H)))
        soft = cv2.GaussianBlur(m, (0, 0), s.get("blur", 3))
        f = _over(f, (8, 8, 8), cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), 14), alpha=.5))
        f = _over(f, (4, 4, 4), soft)
    else:
        f = _bg(R, s.get("bg", "#000000"), i, W, H)
        if s.get("light"):                          # luz cálida central
            L = s["light"]
            f = cv2.add(f, _radial(W, H, L.get("c0", "#ff5a10"), "#000000", L.get("x", .5), L.get("y", .3), L.get("r", .45), .8))
            cv2.circle(f, (int(L.get("x", .5) * W), int(L.get("y", .3) * H)), int(_S(W, H) * .012), (220, 245, 255), -1, cv2.LINE_AA)
        col = PE.hex2bgr(s.get("color", "#ffe9a0") if mode == "glow" else "#ffffff")
        gc = PE.hex2bgr(s.get("glow", "#ffb030") if mode == "glow" else "#ffffff")
        f = _glow(f, m, gc, s.get("glow_r", 26), 1.3)
        f = _glow(f, m, gc, 8, .9)
        f = _over(f, col, cv2.GaussianBlur(m, (0, 0), 1.5 if mode == "glow" else 4))
    for d in s.get("deco", []):
        f = _deco(R, f, d, i, W, H)
    if i in s.get("inv", []):
        f = cv2.bitwise_not(f)
    return f


# ----------------------------------------------------------------------------- decoración
def _blob(seed, r, spiky=0.5, n=26):
    k = ("blob", seed, int(r), spiky, n)
    if k not in _C:
        g = _rng(seed); S = int(r * 3.2) | 1; c = S // 2
        m = np.zeros((S, S), np.uint8)
        cv2.circle(m, (c, c), int(r * .55), 255, -1, cv2.LINE_AA)
        for _ in range(n):
            a = g.uniform(0, 6.283); d = g.uniform(.3, 1.0) ** (1 - spiky * .5) * r * 1.25; rr = max(1, int(r * g.uniform(.03, .28) * (1.2 - d / (r * 1.4))))
            cv2.circle(m, (int(c + math.cos(a) * d), int(c + math.sin(a) * d)), rr, 255, -1, cv2.LINE_AA)
            if g.random() < spiky:
                cv2.line(m, (c, c), (int(c + math.cos(a) * d), int(c + math.sin(a) * d)), 255, max(1, rr // 2), cv2.LINE_AA)
        _C[k] = m
    return _C[k]


def _deco_mask(d, i, W, H):
    """Máscara de una decoración: tinta, estrellas, puntos, trazo, pétalos, líneas punteadas."""
    t = d["type"]; m = np.zeros((H, W), np.uint8); seed = d.get("seed", 1)
    S = _S(W, H)                # tamaños de las manchas: alto en 16:9, media geométrica en vertical
    if t == "tinta":            # salpicadura grande con gotas
        _paste(m, _blob(seed, d.get("r", .2) * S, d.get("spiky", .6), d.get("n", 40)), d.get("x", .5) * W, d.get("y", .5) * H)
    elif t == "estrellas":      # manchas-estrella pequeñas repartidas; cambian cada 'hold' cuadros
        g = _rng(seed + (i // d.get("hold", 3)) * 0)
        for n in range(d.get("n", 6)):
            x, y = g.uniform(.03, .97), g.uniform(.05, .95)
            if abs(x - .5) < d.get("clear", .0) and abs(y - .5) < .25:
                x = .04 + .92 * (n % 2)
            rot = int(g.uniform(0, 360) + i * d.get("spin", 6))
            b = _blob(seed + n * 13, g.uniform(.018, .04) * S, .9, 9)
            b = cv2.warpAffine(b, cv2.getRotationMatrix2D((b.shape[1] / 2, b.shape[0] / 2), rot, 1), b.shape[::-1])
            _paste(m, b, (x + d.get("dx", 0) * i) * W, y * H)
    elif t == "puntos":         # puntos luminosos redondos
        g = _rng(seed)
        for n in range(d.get("n", 8)):
            x, y = g.uniform(.1, .9), g.uniform(.1, .9)
            cv2.circle(m, (int((x + .0015 * i * (n % 3 - 1)) * W), int((y - .002 * i) * H)), int(S * d.get("r", .011)), 255, -1, cv2.LINE_AA)
    elif t == "trazo":          # pincelada de tinta que avanza
        p = _ease(i / max(d.get("frames", 10), 1))
        x0, y0, x1, y1 = d["p"]; pts = []
        for q in np.linspace(0, p, 24):
            pts.append((int((x0 + (x1 - x0) * q) * W), int((y0 + (y1 - y0) * q + .04 * math.sin(q * 5 + seed)) * H)))
        for a, b in zip(pts[:-1], pts[1:]):
            cv2.line(m, a, b, 255, int(S * d.get("w", .018)), cv2.LINE_AA)
        if pts:
            _paste(m, _blob(seed, .03 * S, .9, 12), pts[-1][0], pts[-1][1])
    elif t == "petalos":        # manchas alargadas que irradian del centro y crecen
        g = _rng(seed); p = d.get("grow", [.3, 1.0]); q = p[0] + (p[1] - p[0]) * _ease(i / max(d.get("frames", 10), 1))
        nn = d.get("n", 12)
        for n in range(nn):
            a = 6.283 * n / nn + g.uniform(-.12, .12) + i * .01
            r0, r1 = .16 * S, (.25 + .55 * q + g.uniform(-.05, .05)) * (W if _nat(W, H) else S * 1.25)
            for u in np.linspace(0, 1, 14):
                rr = r0 + (r1 - r0) * u
                cv2.circle(m, (int(W / 2 + math.cos(a) * rr), int(H / 2 + math.sin(a) * rr * .8)), int(S * (.03 + .075 * math.sin(u * 3.14))) + 1, 255, -1, cv2.LINE_AA)
    elif t == "disco":          # disco liso (eclipse, pupila)
        cv2.circle(m, (int(d.get("x", .5) * W), int(d.get("y", .5) * H)), int(d.get("r", .1) * S), 255, -1, cv2.LINE_AA)
    elif t == "sol":            # arco de sol abajo
        r = d.get("r", .75) * W
        cy = H * d.get("y", 1.55) if _nat(W, H) else H + (d.get("y", 1.55) - 1) * W * 9 / 16.      # asoma lo mismo por abajo
        cv2.circle(m, (W // 2, int(cy)), int(r * .62), 255, -1, cv2.LINE_AA)
    elif t == "punteadas":      # líneas punteadas arriba y abajo (y=0.099 y 0.899), se dibujan de izquierda a derecha
        p = _ease(i / max(d.get("frames", 8), 1)); x0 = int(W * d.get("x0", .0)); x1 = int(x0 + (W * d.get("x1", 1.0) - x0) * p)
        for y in d.get("ys", [.099, .899]):
            for x in range(x0, x1, 9):
                cv2.circle(m, (x, int(y * H)), 1, 255, -1)
    elif t == "marco":          # marco fino de HUD con muescas
        cv2.rectangle(m, (int(.008 * W), int(.014 * H)), (int(.992 * W), int(.986 * H)), 255, 2)
        cv2.rectangle(m, (int(.012 * W), int(.02 * H)), (int(.988 * W), int(.98 * H)), 120, 1)
    elif t == "mira":           # recuadros y cruz de registro
        for (x, y, w, h) in d.get("boxes", [[.5, .5, .3, .55]]):
            cv2.rectangle(m, (int((x - w / 2) * W), int((y - h / 2) * H)), (int((x + w / 2) * W), int((y + h / 2) * H)), 255, 1)
        c = (W // 2, H // 2)
        cv2.rectangle(m, (c[0] - 12, c[1] - 12), (c[0] + 12, c[1] + 12), 255, 1); cv2.line(m, (c[0] - 12, c[1]), (c[0] + 12, c[1]), 255, 1); cv2.line(m, (c[0], c[1] - 12), (c[0], c[1] + 12), 255, 1)
    elif t == "codigo":         # columna de texto de código (HUD)
        g = _rng(seed); px = int(S * .011)
        for n in range(d.get("n", 14)):
            if n > i * 2 + 2:
                break
            w = int(g.uniform(.03, .12) * W); x = int(d.get("x", .8) * W + g.integers(0, 3) * px * 2); y = int((d.get("y", .16) + n * .017) * H)
            for xx in range(x, x + w, px):
                if g.random() > .25:
                    cv2.rectangle(m, (xx, y), (xx + px - 3, y + px // 2), 200, -1)
    elif t == "figs":
        m = _figs_mask(d["figs"], i, W, H, d.get("smear", 0))
    return m


def _deco(R, f, d, i, W, H):
    if d["type"] == "bokeh":
        return _bokeh(f, d, i, W, H)
    if d["type"] == "luz":                     # otra toma sobre negro que se suma: chispas, brasas, polvo
        return cv2.add(f, cv2.convertScaleAbs(_toma(R, d, i, W, H), alpha=d.get("alpha", 1.0)))
    m = _deco_mask(d, i, W, H)
    if d.get("blur"):
        m = cv2.GaussianBlur(m, (0, 0), d["blur"])
    if d.get("glow"):
        f = _glow(f, m, PE.hex2bgr(d["glow"]), d.get("glow_r", 20), 1.2)
    if d.get("alpha", 1.0) < 1:
        m = cv2.convertScaleAbs(m, alpha=d["alpha"])
    if d.get("diff"):
        return cv2.absdiff(f, cv2.merge([m, m, m]))
    return _over(f, _fill(R, d.get("fill", "#ffffff"), i, W, H), m)


def _bokeh(f, d, i, W, H):
    g = _rng(d.get("seed", 4)); lay = np.zeros((H // 2, W // 2), np.uint8)
    for n in range(d.get("n", 7)):
        x, y, r = g.uniform(0, 1), g.uniform(0, 1), g.uniform(.03, .07)
        y = (y - i * .004 * (1 + n % 3)) % 1.2 - .1
        cv2.circle(lay, (int(x * W / 2), int(y * H / 2)), int(r * _S(W, H) / 2), int(255 * d.get("alpha", .28)), -1, cv2.LINE_AA)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 3), (W, H))
    if d.get("dark"):
        return cv2.subtract(f, cv2.merge([lay, lay, lay]))
    return cv2.add(f, cv2.merge([lay, lay, lay]))


# ----------------------------------------------------------------------------- palabra gigante
def _word_mask(s, i, W, H):
    """Máscara de la palabra (una o varias líneas), con deslizamiento por línea y contorno opcional."""
    t = s.get("text")
    if not t:
        return None
    lines = t if isinstance(t, list) else [t]
    name = s.get("font", "black"); tr = s.get("tracking", -0.045)
    fonts = s.get("fonts")                     # lista de tipografías que rotan cada font_hold cuadros
    if fonts:
        name = fonts[min(i // s.get("font_hold", 2), len(fonts) - 1)]
    px = _fit_px(lines, name, W, H, s.get("fit", .74), s.get("maxh", .42), tr)
    if s.get("pulso"):
        px = int(px * np.interp(i, [q[0] for q in s["pulso"]], [q[1] for q in s["pulso"]]))
    lg = s.get("gap", .06) * px
    ms = [_tmask(l, name, px, tr) for l in lines]
    tot = sum(m.shape[0] for m in ms) + lg * (len(ms) - 1)
    y = s.get("y", .5) * H - tot / 2
    out = np.zeros((H, W), np.uint8)
    sl = s.get("slide")                        # {"from": [dx por línea en fracción de W], "frames": n} ease-out
    for n, m in enumerate(ms):
        dx = 0
        if sl:
            fr = sl["from"] if isinstance(sl["from"], list) else [sl["from"]]
            p = _ease((i - sl.get("lag", 0) * n) / max(sl.get("frames", 10), 1))
            dx = fr[min(n, len(fr) - 1)] * W * (1 - p) + sl.get("drift", 0) * W * i
        al = s.get("align", "c")
        cx = s.get("x", .5) * W + dx if al == "c" else s.get("x", .05) * W + m.shape[1] / 2 + dx
        _paste(out, m, cx, y + m.shape[0] / 2)
        y += m.shape[0] + lg
    ow = s.get("outline")
    if ow:                                     # solo contorno
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(ow * _S(W, H)) | 1,) * 2)
        out = cv2.subtract(out, cv2.erode(out, k))
    if s.get("text_blur"):
        out = cv2.GaussianBlur(out, (0, 0), s["text_blur"])
    fa = s.get("fg_alpha")                     # [a0, a1]: la palabra se desvanece a lo largo del plano
    if fa:
        out = cv2.convertScaleAbs(out, alpha=fa[0] + (fa[1] - fa[0]) * i / max(s["dur"] - 1, 1))
    return out


def _label(f, lb, i, W, H):
    """Etiqueta pequeña en minúsculas, tecleada letra por letra, con caja de selección opcional."""
    t = lb["text"]; n = len(t)
    if lb.get("type_frames"):
        n = max(1, min(len(t), int((i + 1) * len(t) / lb["type_frames"]) + 0))
    if lb.get("words"):                        # aparece palabra por palabra
        ws = t.split(" "); n = len(" ".join(ws[:max(1, min(len(ws), 1 + i // lb["words"]))]))
    px = int(lb.get("size", .05) * _T(W, H))
    full = _tmask(t, lb.get("font", "bold"), px, lb.get("tracking", -0.05))
    if not _nat(W, H) and full.shape[1] > .88 * W:      # la etiqueta completa cabe en el ancho
        px = int(px * .88 * W / full.shape[1])
        full = _tmask(t, lb.get("font", "bold"), px, lb.get("tracking", -0.05))
    m = _tmask(t[:n], lb.get("font", "bold"), px, lb.get("tracking", -0.05))
    lay = np.zeros((H, W), np.uint8)
    x0 = lb.get("x", .5) * W - full.shape[1] / 2; cy = lb.get("y", .5) * H
    if not _nat(W, H):
        x0 = min(max(x0, .04 * W), .96 * W - full.shape[1])
    _paste(lay, m, x0 + m.shape[1] / 2, cy + (full.shape[0] - m.shape[0]) / 2 * 0)
    if lb.get("blur"):
        lay = cv2.GaussianBlur(lay, (0, 0), lb["blur"])
    if lb.get("alpha", 1) < 1:
        lay = cv2.convertScaleAbs(lay, alpha=lb["alpha"])
    col = PE.hex2bgr(lb.get("color", "#ffffff"))
    if lb.get("hl"):                           # resalte de la última palabra
        ws = t[:n].split(" "); last = _tmask(ws[-1], lb.get("font", "bold"), px, lb.get("tracking", -0.05))
        xr = int(x0 + m.shape[1]); xl = xr - last.shape[1]
        cv2.rectangle(f, (xl - 4, int(cy - px * .42)), (xr + 4, int(cy + px * .42)), PE.hex2bgr(lb["hl"]), -1)
    f = _over(f, col, lay)
    if lb.get("box"):
        c = PE.hex2bgr(lb.get("box_color", lb.get("color", "#000000")))
        a, b = (int(x0 - px * .25), int(cy - px * .55)), (int(x0 + full.shape[1] + px * .25), int(cy + px * .55))
        for x in range(a[0], b[0], 7):
            cv2.circle(f, (x, a[1]), 1, c, -1); cv2.circle(f, (x, b[1]), 1, c, -1)
        for y in range(a[1], b[1], 7):
            cv2.circle(f, (a[0], y), 1, c, -1); cv2.circle(f, (b[0], y), 1, c, -1)
        for p in (a, b, (a[0], b[1]), (b[0], a[1])):
            cv2.rectangle(f, (p[0] - 3, p[1] - 3), (p[0] + 3, p[1] + 3), c, -1)
    return f


def sx_palabra(R, s, i, k):
    """Cuadro compuesto por capas: bg → deco_back → [palabra si la silueta va delante] → silueta → [palabra] → deco → inv.
    text (str | lista de líneas), font | fonts+font_hold, fit, maxh, y, tracking, gap, slide, outline,
    fg ('#hex' | fondo _bg para video/textura/degradado dentro de las letras), fg_neg (1–2.2: negativo reforzado del fondo) con neg_sat,
    fg_diff (palabra por diferencia), pulso [[cuadro, escala], ...] (la palabra late), bg lista + bg_hold (fondos que se relevan),
    sil {matte, h, x, fill, glow, front (true = delante de la palabra)}, label {...}, deco_back [...], deco [...],
    inv [cuadros locales en negativo], inv_all."""
    W, H = R.W, R.H
    _AHORA.update(R=R, n=s["dur"])
    fondo = s.get("bg")
    if isinstance(fondo, list):                # fondos que se relevan cada `bg_hold` cuadros debajo de la misma palabra
        fondo = fondo[min(i // s.get("bg_hold", 5), len(fondo) - 1)]
    f = _bg(R, fondo, i, W, H)
    for d in s.get("deco_back", []):
        f = _deco(R, f, d, i, W, H)
    wm = _word_mask(s, i, W, H)
    if wm is not None and s.get("contraluz"):  # lo oscuro de la toma (persona a contraluz, postes) queda DELANTE de la letra
        g = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), max(H, W) / 1500.0)
        c = float(s["contraluz"]) if not isinstance(s["contraluz"], bool) else 46.0
        wm = cv2.multiply(wm, cv2.LUT(g, np.clip((np.arange(256) - c * .55) * 255 / (c * .45), 0, 255).astype(np.uint8)), scale=1 / 255)
    lb = s.get("label")

    def put_word(f):
        if wm is None:
            return f
        if s.get("fg_glow"):
            f = _glow(f, wm, PE.hex2bgr(s["fg_glow"]), 30, .8)
        if s.get("fg_neg"):                    # letras = negativo del fondo, reforzado
            neg = _negativo(cv2.GaussianBlur(f, (0, 0), s.get("neg_blur", 1.2)), float(s["fg_neg"]), s.get("neg_sat", 1.0), s.get("neg_piso", 0.0))
            if s.get("neg_tono"):              # con neg_sat 0: letra hueso que se oscurece donde el fondo brilla
                neg = cv2.multiply(neg, np.full_like(neg, PE.hex2bgr(s["neg_tono"])), scale=1 / 255)
            return _over(f, neg, wm)
        if s.get("fg_diff"):
            return cv2.absdiff(f, cv2.merge([wm, wm, wm]))
        src = _fill(R, s.get("fg", "#ffffff"), i, W, H)
        if s.get("fg_deco"):                   # cosas que viven DENTRO de las letras (figuras, tinta) sobre el relleno
            if isinstance(src, tuple):
                src = np.full((H, W, 3), src, np.uint8)
            for d in s["fg_deco"]:
                src = _deco(R, src, d, i, W, H)
        return _over(f, src, wm)

    sp = s.get("sil")
    front = sp.get("front", True) if sp else True
    if lb and lb.get("behind"):
        f = _label(f, lb, i, W, H)
    if front:
        f = put_word(f)
    if sp:
        f = _sil_draw(R, f, _sil(R, sp, i, W, H), sp, i, W, H)
    if not front:
        f = put_word(f)
    if lb and not lb.get("behind"):
        f = _label(f, lb, i, W, H)
    for d in s.get("deco", []):
        f = _deco(R, f, d, i, W, H)
    if s.get("bars"):                          # ventana 4:3 con barras negras
        if PE.fmt(W, H) == "v":                # en vertical la ventana se cierra arriba y abajo (queda 4:5), no a los lados
            b = int(H * min(s["bars"] * 1.2, .3)); f[:b] = 0; f[H - b:] = 0
        else:
            b = int(W * s["bars"]); f[:, :b] = 0; f[:, W - b:] = 0
    if s.get("inv_all") or i in s.get("inv", []):
        f = cv2.bitwise_not(f)
        if s.get("inv_sat") is not None:       # 0 = destello en negativo sin color (tinta sobre hueso)
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            f = cv2.addWeighted(f, s["inv_sat"], cv2.merge([cv2.convertScaleAbs(g, alpha=.95), g, g]), 1 - s["inv_sat"], 0)
    return f


# ----------------------------------------------------------------------------- bocetos técnicos
def _jline(m, a, b, r, w=2, jit=1.6, v=255):
    """Línea a lápiz: dos pasadas con temblor."""
    for _ in range(2 if jit else 1):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 40))
        pts = [(a[0] + (b[0] - a[0]) * q + r.normal(0, jit), a[1] + (b[1] - a[1]) * q + r.normal(0, jit)) for q in np.linspace(0, 1, n + 1)]
        cv2.polylines(m, [np.int32(pts)], False, v, w, cv2.LINE_AA)


def _txt(m, text, x, y, px, name="mano", anchor="l", v=255):
    t = _tmask(text, name, px, 0.02 if name != "mano" else 0.04)
    if v != 255:
        t = cv2.convertScaleAbs(t, alpha=v / 255)
    _paste(m, t, x + (t.shape[1] / 2 if anchor == "l" else -t.shape[1] / 2 if anchor == "r" else 0), y)


def _lineart(kind, W, H, labels=None, seed=2):
    """Dibujo de líneas (máscara blanca sobre negro) de un boceto técnico. labels sobrescribe los textos."""
    k = ("la", kind, W, H, str(labels), seed)
    if k in _C:
        return _C[k]
    m = np.zeros((H, W), np.uint8); r = _rng(seed)
    L = labels or {}
    u = H / 1080
    if kind == "pendulo":
        hand = True; px = int(34 * u)
        piv = (int(W * .50), int(H * .13)); Ln = H * .62
        _txt(m, L.get("titulo", "BOCETO: PÉNDULO"), W * .08, H * .09, int(44 * u)); _jline(m, (W * .08, H * .125), (W * .30, H * .125), r, 2)
        # viga
        for a, b in (((W * .50, H * .10), (W * .86, H * .03)), ((W * .52, H * .15), (W * .88, H * .08)), ((W * .86, H * .03), (W * .88, H * .08)), ((W * .50, H * .10), (W * .52, H * .15)),
                     ((W * .88, H * .08), (W * .88, H * .55)), ((W * .86, H * .03), (W * .97, H * .01)), ((W * .93, H * .06), (W * .93, H * .5))):
            _jline(m, a, b, r, 3)
        for q in np.linspace(0, 1, 16):
            _jline(m, (W * (.53 + .33 * q), H * (.148 - .068 * q)), (W * (.545 + .33 * q), H * (.10 - .068 * q)), r, 1, 1.0, 150)
        cv2.circle(m, piv, int(9 * u), 255, -1, cv2.LINE_AA)
        for ang, fillv in ((-34, 0), (0, 1), (34, 0)):
            a = math.radians(ang); b = (piv[0] + math.sin(a) * Ln, piv[1] + math.cos(a) * Ln)
            _jline(m, piv, b, r, 2 if fillv else 1, 1.2, 255 if fillv else 170)
            cv2.circle(m, (int(b[0]), int(b[1])), int(46 * u), 255, 3 if not fillv else -1, cv2.LINE_AA)
            if fillv:
                cv2.circle(m, (int(b[0] - 12 * u), int(b[1] - 14 * u)), int(26 * u), 90, -1, cv2.LINE_AA)
                for q in range(-40, 41, 8):
                    _jline(m, (b[0] + q * u, b[1] + 52 * u), (b[0] + q * u + 20 * u, b[1] + 70 * u), r, 1, .8, 140)
        for q in np.linspace(-44, 44, 40)[::2]:                      # arco punteado
            a0, a1 = math.radians(q), math.radians(q + 1.4)
            cv2.line(m, (int(piv[0] + math.sin(a0) * (Ln + 70 * u)), int(piv[1] + math.cos(a0) * (Ln + 70 * u))),
                     (int(piv[0] + math.sin(a1) * (Ln + 70 * u)), int(piv[1] + math.cos(a1) * (Ln + 70 * u))), 255, 2, cv2.LINE_AA)
        labs = [(L.get("pivote", "PUNTO DE GIRO"), .30, .16, piv), (L.get("viga", "VIGA DE APOYO"), .70, .2, (W * .74, H * .08)),
                (L.get("arco", "ARCO DE MOVIMIENTO"), .13, .36, (W * .34, H * .52)), (L.get("cuerda", "CUERDA (L)"), .56, .42, (W * .505, H * .45)),
                (L.get("masa", "MASA (m)"), .60, .62, (W * .53, H * .74)), (L.get("equilibrio", "EQUILIBRIO"), .40, .93, (W * .5, H * .83)),
                (L.get("oscila", "OSCILACIÓN"), .68, .86, (W * .64, H * .78))]
        for t, x, y, to in labs:
            _txt(m, t, W * x, H * y, px)
            _jline(m, (W * x + 20 * u, H * y + (22 * u if to[1] > H * y else -22 * u)), to, r, 1, 1.0, 200)
    else:
        # esquema técnico: cuerpo redondeado + pantalla + teclas + líneas guía con etiquetas mono
        title = L.get("titulo", {"calculadora": "ESQUEMA TÉCNICO: CALCULADORA MODELO AL-100", "dispositivo": "ESQUEMA TÉCNICO: GRABADORA MODELO GR-01",
                                 "regla": "ESQUEMA TÉCNICO: ESCALA 0–5"}.get(kind, "ESQUEMA TÉCNICO"))
        _txt(m, title, W * .5, H * .075, int(30 * u), "hud", "c")
        cx, cy = W * .47, H * .52
        if kind == "calculadora":
            bw, bh = W * .21, H * .30
            cv2.rectangle(m, (int(cx - bw / 2), int(cy - bh / 2)), (int(cx + bw / 2), int(cy + bh / 2)), 255, 3, cv2.LINE_AA)
            cv2.rectangle(m, (int(cx - bw / 2 + 12 * u), int(cy - bh / 2 + 12 * u)), (int(cx - bw / 2 + bw * .2), int(cy + bh / 2 - 12 * u)), 255, 2)
            cv2.circle(m, (int(cx - bw * .2), int(cy + bh * .05)), int(22 * u), 255, 2, cv2.LINE_AA); cv2.circle(m, (int(cx - bw * .2), int(cy + bh * .05)), int(9 * u), 255, 2, cv2.LINE_AA)
            for gx in range(8):
                for gy in range(5):
                    x, y = cx - bw * .08 + gx * bw * .068, cy - bh * .36 + gy * bh * .165
                    cv2.rectangle(m, (int(x), int(y)), (int(x + bw * .05), int(y + bh * .1)), 255, 1 if (gx + gy) % 3 else -1)
            labs = [("PANTALLA LCD", -1, -.22, (cx - bw * .42, cy - bh * .3)), ("RESULTADO", -1, .0, (cx - bw * .4, cy)), ("TECLAS DE FUNCIÓN", -1, .1, (cx - bw * .2, cy + bh * .1)),
                    ("TECLADO NUMÉRICO", -1, .22, (cx - bw * .1, cy + bh * .3)), ("ENCENDIDO / MODO", 1, -.2, (cx + bw * .1, cy - bh * .36)), ("BORRAR", 1, -.08, (cx + bw * .42, cy - bh * .2)),
                    ("OPERADORES (+ − × ÷)", 1, .02, (cx + bw * .42, cy)), ("CARCASA MATE", 1, .25, (cx + bw * .3, cy + bh * .46))]
        elif kind == "regla":
            cv2.circle(m, (int(cx), int(cy)), int(H * .3), 255, 3, cv2.LINE_AA); cv2.circle(m, (int(cx), int(cy)), int(H * .27), 255, 1, cv2.LINE_AA)
            for n in range(6):
                a = math.radians(-150 + n * 24)
                _txt(m, str(n), cx + math.cos(a) * H * .2, cy + math.sin(a) * H * .2, int(46 * u), "hud", "c")
                cv2.circle(m, (int(cx + math.cos(a + .21) * H * .2), int(cy + math.sin(a + .21) * H * .2)), int(4 * u), 255, -1)
            cv2.line(m, (int(cx), int(cy + H * .12)), (int(cx + H * .05), int(cy - H * .2)), 255, 3, cv2.LINE_AA)
            cv2.circle(m, (int(cx), int(cy + H * .12)), int(H * .05), 255, 2, cv2.LINE_AA)
            labs = [("AGUJA INDICADORA", -1, -.3, (cx + H * .03, cy - H * .1)), ("ESCALA ANALÓGICA", 1, -.3, (cx + H * .12, cy - H * .17)), ("MARCAS INTERMEDIAS", 1, -.18, (cx + H * .2, cy - H * .05)),
                    ("CARCASA DE ALUMINIO", 1, .08, (cx + H * .28, cy + H * .08)), ("PIVOTE", -1, .2, (cx, cy + H * .12)), ("LECTURA DIGITAL", 1, .3, (cx + H * .1, cy + H * .26))]
        else:
            bw, bh = W * .22, H * .3
            pts = np.int32([[cx - bw / 2, cy - bh * .2], [cx - bw * .3, cy - bh / 2], [cx + bw * .4, cy - bh / 2], [cx + bw / 2, cy - bh * .25], [cx + bw / 2, cy + bh * .3], [cx + bw * .35, cy + bh / 2], [cx - bw * .4, cy + bh / 2], [cx - bw / 2, cy + bh * .3]])
            cv2.polylines(m, [pts], True, 255, 3, cv2.LINE_AA)
            cv2.rectangle(m, (int(cx - bw * .28), int(cy - bh * .18)), (int(cx + bw * .08), int(cy + bh * .3)), 255, 2)
            cv2.rectangle(m, (int(cx - bw * .22), int(cy - bh * .1)), (int(cx + bw * .02), int(cy + bh * .2)), 160, 1)
            cv2.circle(m, (int(cx + bw * .3), int(cy - bh * .05)), int(bh * .2), 255, 2, cv2.LINE_AA); cv2.circle(m, (int(cx + bw * .3), int(cy - bh * .05)), int(bh * .11), 255, 2, cv2.LINE_AA)
            for q in range(5):
                cv2.line(m, (int(cx - bw * .25 + q * bw * .08), int(cy - bh * .38)), (int(cx - bw * .2 + q * bw * .08), int(cy - bh * .28)), 255, 2, cv2.LINE_AA)
            labs = [("TAPA DE CINTA", -1, -.24, (cx - bw * .3, cy - bh * .4)), ("VISOR", -1, -.1, (cx - bw * .25, cy - bh * .1)), ("MOTOR", -1, .06, (cx - bw * .2, cy + bh * .1)),
                    ("CONTROL DE VOLUMEN", -1, .22, (cx - bw * .3, cy + bh * .4)), ("LENTE PRINCIPAL", 1, -.24, (cx + bw * .3, cy - bh * .2)), ("ANILLO DE ENFOQUE", 1, -.12, (cx + bw * .42, cy - bh * .05)),
                    ("BATERÍA", 1, .04, (cx + bw * .45, cy + bh * .15)), ("SALIDA DE AUDIO", 1, .2, (cx + bw * .3, cy + bh * .45))]
        for t, side, dy, to in labs:
            t = L.get(t, t)
            lx = cx + side * W * .2; ly = cy + dy * H
            _txt(m, t, lx + side * 12 * u, ly, int(19 * u), "hud", "l" if side > 0 else "r", 220)
            cv2.line(m, (int(lx), int(ly)), (int(lx - side * W * .03), int(ly)), 200, 1, cv2.LINE_AA)
            cv2.line(m, (int(lx - side * W * .03), int(ly)), (int(to[0]), int(to[1])), 200, 1, cv2.LINE_AA)
            cv2.circle(m, (int(to[0]), int(to[1])), int(3 * u), 255, -1)
        _txt(m, L.get("escala", "ESCALA 1:1 (aprox.)"), W * .93, H * .91, int(22 * u), "hud", "r")
        for q in range(4):
            cv2.rectangle(m, (int(W * (.80 + q * .033)), int(H * .935)), (int(W * (.833 + q * .033)), int(H * .943)), 255, -1 if q % 2 == 0 else 1)
    _C[k] = m
    return m


def sx_boceto(R, s, i, k):
    """Boceto técnico por código. kind: pendulo | calculadora | dispositivo | regla. style: lapiz (papel crema, grafito) |
    papel (blanco con cuadrícula, tinta negra) | plano (líneas blancas luminosas sobre negro) | rosa (líneas rosas sobre blanco).
    zoom: [s0, s1] escala del dibujo en el plano. labels: dict para cambiar textos."""
    W, H = R.W, R.H
    if PE.fmt(W, H) == "v":      # vertical: el boceto se dibuja en un cuadrado del ancho del cuadro (nada se estira ni se corta)
        m = np.zeros((H, W), np.uint8)
        y0 = int(s.get("y_v", .45) * H - W / 2)
        m[y0:y0 + W] = _lineart(s.get("kind", "pendulo"), W, W, s.get("labels"), s.get("seed", 2))
    else:
        m = _lineart(s.get("kind", "pendulo"), W, H, s.get("labels"), s.get("seed", 2))
    z = s.get("zoom")
    if z:
        sc = z[0] + (z[1] - z[0]) * (i / max(s["dur"] - 1, 1))
        m = cv2.warpAffine(m, cv2.getRotationMatrix2D((W / 2, H / 2), s.get("rz", 0), sc), (W, H))
    st = s.get("style", "lapiz")
    if st == "lapiz":
        f = _paper(W, H, s.get("paper", "#f1ecdf"), 9).copy()
        sm = cv2.GaussianBlur(m, (0, 0), 6)                         # sombreado de grafito alrededor
        f = _over(f, (150, 150, 150), cv2.convertScaleAbs(sm, alpha=.35))
        f = _over(f, (38, 36, 36), cv2.GaussianBlur(m, (0, 0), .8))
    elif st == "papel":
        f = _bg(R, {"type": "grid", "color": "#f4f4f2", "line": "#e2e2de", "cell": .035}, i, W, H)
        f = _over(f, (30, 30, 30), m)
    elif st == "rosa":
        f = np.full((H, W, 3), (246, 244, 246), np.uint8)
        f = _over(f, PE.hex2bgr(s.get("ink", "#e0708a")), m)
        f = cv2.multiply(f, _radial(W, H, "#ffffff", "#8a8a8a", .5, .5, .8, 2.5), scale=1 / 255)
    else:
        f = np.full((H, W, 3), PE.hex2bgr(s.get("bg", "#070308")), np.uint8)
        f = _glow(f, m, PE.hex2bgr(s.get("glow", "#bfd0ff")), 14, 1.1)
        f = _over(f, (255, 255, 255), m)
    if i in s.get("inv", []):
        f = cv2.bitwise_not(f)
    return f


# ----------------------------------------------------------------------------- cuadrícula con luz y cono
def sx_cuadricula(R, s, i, k):
    """Escalera de losetas a los lados con hueco central y farol. mode: 'noche' (losetas azules, borde claro, luz cálida) |
    'dia' (losetas grises sobre blanco) | 'lineas' (solo retícula verde-gris con destello)."""
    W, H = R.W, R.H
    mode = s.get("mode", "noche")
    cols = s.get("cols", 14)
    if not _nat(W, H):           # losetas del mismo tamaño relativo: menos columnas en vertical (14 -> 6)
        cols = max(4, int(round(cols * W / (_S(W, H) * 16 / 9.) / 2)) * 2)
    c = W / cols; rows = int(H / c) + 2
    if mode == "lineas":
        f = np.full((H, W, 3), PE.hex2bgr(s.get("bg", "#0c1f1c")), np.uint8)
        lm = np.zeros((H, W), np.uint8)
        for x in range(cols + 1):
            cv2.line(lm, (int(x * c), 0), (int(x * c), H), 255, 3)
        for y in range(rows):
            cv2.line(lm, (0, int(y * c)), (W, int(y * c)), 255, 3)
        cv2.rectangle(lm, (int(W * .45), int(H * .0)), (int(W * .75), int(H * .55)), 0, -1)       # hueco
        f = _glow(f, lm, (200, 230, 215), 10, .8); f = _over(f, (225, 240, 232), lm)
        fl = np.zeros((H, W), np.uint8); cv2.ellipse(fl, (int(W * .47), int(H * .55)), (int(W * .03), int(H * .12)), 0, 0, 360, 255, -1)
        return _glow(f, fl, (255, 255, 255), 50, 1.5)
    dark = mode == "noche"
    f = np.full((H, W, 3), PE.hex2bgr(s.get("bg", "#050308" if dark else "#f6f6f6")), np.uint8)
    if dark:
        f = cv2.add(f, _radial(W, H, s.get("light", "#ff8a20"), "#000000", .5, .12, .38, .7))
    tile = PE.hex2bgr(s.get("tile", "#1a2350" if dark else "#9a9aa0")); edge = PE.hex2bgr(s.get("edge", "#a9a0c8" if dark else "#3a3a40"))
    gapc = s.get("gap", 2)
    for x in range(cols):
        d = abs(x + .5 - cols / 2)
        hgt = int(max(0, d - gapc / 2 + 1) * s.get("step", 1.15))        # más alto hacia los lados
        for y in range(min(hgt, rows)):
            x0, y0 = int(x * c), int(H - (y + 1) * c)
            cv2.rectangle(f, (x0 + 3, y0 + 3), (int(x0 + c) - 3, int(y0 + c) - 3), tile, -1)
            cv2.rectangle(f, (x0 + 3, y0 + 3), (int(x0 + c) - 3, int(y0 + c) - 3), edge, 2)
    lx, ly = W // 2, int(H * s.get("lamp_y", .16))
    cv2.line(f, (lx, ly), (lx, H), (20, 20, 20) if dark else (40, 40, 40), 6)
    lm = np.zeros((H, W), np.uint8); cv2.circle(lm, (lx, ly), int(_S(W, H) * .028), 255, -1, cv2.LINE_AA)
    if dark:
        f = _glow(f, lm, (120, 190, 255), 60, 1.6); f = _over(f, (235, 250, 255), lm)
    else:
        f = _over(f, (30, 30, 30), lm)
    return f


def sx_cono(R, s, i, k):
    """Cono de luz crema sobre negro con una figura (por código, o `mate` propio con `h`, `rot`, `spin`) y una palabra tecleada
    letra por letra; bokeh encima."""
    W, H = R.W, R.H
    _AHORA.update(R=R, n=s["dur"])
    f = np.full((H, W, 3), (6, 6, 6), np.uint8)
    cx = s.get("x", .52) * W
    S = _S(W, H); WS = W if _nat(W, H) else min(S * 16 / 9., W * 2.3)      # anchos del cono: en vertical se abre casi a todo el ancho
    pts = np.int32([[cx - WS * .045, H * .28], [cx + WS * .045, H * .28], [cx + WS * .19, H * 1.02], [cx - WS * .19, H * 1.02]])
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
    f = _glow(f, m, (150, 200, 220), 40, .5)
    f = _over(f, PE.hex2bgr(s.get("color", "#efe6c8")), cv2.GaussianBlur(m, (0, 0), 3))
    fm = np.zeros((H, W), np.uint8)
    pose = ["baila", "abre", "corre", "baila"][(i // 5) % 4]
    if s.get("mate"):
        _paste(fm, _mate_fig({"mate": s["mate"], "h": s.get("h", .4), "rot": s.get("rot", 0), "spin": s.get("spin", 0)}, i, W, H), cx, H * (.77 + .008 * math.sin(i * .12)))
    else:
        _paste(fm, _fig(pose, S * .36, 6 * math.sin(i * .5)), cx + W * .004 * math.sin(i * .7), H * .76)
    for dx in () if s.get("mate") else (-.035, .0, .04):                                   # hilos
        cv2.line(f, (int(cx + dx * WS * .5), int(H * .3)), (int(cx + dx * WS), int(H * .6)), (120, 120, 110), 1, cv2.LINE_AA)
    hand = np.zeros((H, W), np.uint8); cv2.ellipse(hand, (int(cx), int(H * .25)), (int(WS * .06), int(S * .07)), 0, 0, 360, 255, -1)
    f = _over(f, (10, 10, 10), cv2.GaussianBlur(hand, (0, 0), 6))
    f = _over(f, (12, 10, 14), fm)
    f = _label(f, {"text": s.get("text", "aprende"), "type_frames": s.get("type_frames", 9), "size": .042, "color": "#141414", "x": cx / W, "y": .50}, i, W, H)
    f = _bokeh(f, {"n": 8, "alpha": .3, "seed": 6}, i, W, H)
    if i in s.get("inv", []):
        f = cv2.bitwise_not(f)
    return f


# ----------------------------------------------------------------------------- gráficos globales
def _logo(px, color=(255, 255, 255)):
    """Marca geométrica propia: cuadrado girado con disco de anillos."""
    k = ("logo", px, color)
    if k not in _C:
        S = px * 2; im = np.zeros((S, S, 4), np.uint8); c = S // 2
        box = cv2.boxPoints(((c, c), (px * .82, px * .82), 18)).astype(np.int32)
        cv2.fillPoly(im, [box], (0, 0, 0, 255), cv2.LINE_AA)
        cv2.circle(im, (c, c), int(px * .36), color + (255,), -1, cv2.LINE_AA)
        for a in range(0, 360, 90):
            cv2.ellipse(im, (c, c), (int(px * .36), int(px * .36)), 0, a + 20, a + 65, (0, 0, 0, 255), -1, cv2.LINE_AA)
        cv2.circle(im, (c, c), int(px * .11), (0, 0, 0, 255), -1, cv2.LINE_AA)
        cv2.circle(im, (c, c), int(px * .05), color + (255,), -1, cv2.LINE_AA)
        _C[k] = im
    return _C[k]


def _hud_v(frame, g, W, H):
    """HUD fuera de 16:9: misma letra medida contra 1.3 × lado corto, esquinas dentro del área que no tapa la interfaz
    (6 %–90 % del alto), pie ajustado al 90 % del ancho y logo bajo la etiqueta derecha."""
    T = _T(W, H); font = g.get("font", "hud"); px = int(g.get("size", .0215) * T)
    x0, y0, x1, y1 = PE.area_segura(W, H, texto=False)
    lay = np.zeros((H, W), np.uint8)
    paso = px * 1.05
    for key, izq in (("tl", True), ("tr", False)):
        for n, t in enumerate(g.get(key, [])):
            m = _cabe(_tmask(t, font, px, .01), .44 * W)
            _paste(lay, m, x0 * W + m.shape[1] / 2 if izq else x1 * W - m.shape[1] / 2, y0 * H + px * .5 + n * paso)
    bc = g.get("bc", [])
    bpx = int(max(g.get("bc_size", .0245 if len(bc) == 1 else .0105), .0135) * T)
    bc = [r for t in bc for r in _renglones(t, font, bpx, .01, .88 * W)]      # el pie se parte en renglones que caben
    by = min(g.get("bc_y", .93), y1 - .015) * H
    for n, t in enumerate(bc):
        m = _cabe(_tmask(t, font, bpx, .01), .9 * W)
        _paste(lay, m, .5 * W, by - (len(bc) - 1 - n) * bpx * 1.2)
    if g.get("opacity", 1.0) < 1:
        lay = cv2.convertScaleAbs(lay, alpha=g["opacity"])
    c = PE.hex2bgr(g.get("color", "#ffffff"))
    if g.get("auto", True):
        if frame[int(y0 * H):int(y0 * H + 2 * paso), int(x0 * W):int(.3 * W)].mean() > 150:
            c = tuple(255 - x for x in c)
    frame[:] = _over(frame, c, lay)
    if g.get("logo", True):
        lp = int(.074 * T)
        PE.blit(frame, _logo(lp), x1 * W - lp * .5, y0 * H + len(g.get("tr", [])) * paso + lp * .75)


def sx_hud(frame, g, lf, W, H, seed, R):
    """HUD constante: tl (2 líneas arriba-izquierda), tr (2 líneas arriba-derecha), logo bajo tr, bc (líneas abajo-centro).
    Medidas del reel: mayúsculas tipo DIN de 0.017 H; tl en x=0.017, y=0.030 y 0.052; tr a la derecha en x=0.985;
    logo de 0.074 H en (0.955, 0.105); pie centrado en y≈0.93 (1 línea de 0.020 H) o 3 líneas de 0.009 H."""
    col = g.get("color", "#ffffff"); size = g.get("size", .0215); px = int(size * H * 1.0)
    font = g.get("font", "hud")
    if not _nat(W, H):
        return _hud_v(frame, g, W, H)
    lay = np.zeros((H, W), np.uint8)
    for n, t in enumerate(g.get("tl", [])):
        m = _tmask(t, font, px, .01); _paste(lay, m, .017 * W + m.shape[1] / 2, (.030 + n * .0225) * H + m.shape[0] / 2 - .008 * H)
    for n, t in enumerate(g.get("tr", [])):
        m = _tmask(t, font, px, .01); _paste(lay, m, .985 * W - m.shape[1] / 2, (.030 + n * .0225) * H + m.shape[0] / 2 - .008 * H)
    bc = g.get("bc", [])
    bpx = int(g.get("bc_size", .0245 if len(bc) == 1 else .0105) * H)
    for n, t in enumerate(bc):
        m = _tmask(t, font, bpx, .01); _paste(lay, m, .5 * W, (g.get("bc_y", .93) + (n - (len(bc) - 1) / 2) * bpx * 1.15 / H) * H)
    a = g.get("opacity", 1.0)
    if a < 1:
        lay = cv2.convertScaleAbs(lay, alpha=a)
    c = PE.hex2bgr(col)
    if g.get("auto", True):        # sobre fondo claro el HUD pasa a negro
        if frame[int(.03 * H):int(.07 * H), int(.02 * W):int(.15 * W)].mean() > 150:
            c = tuple(255 - x for x in c)
    frame[:] = _over(frame, c, lay)
    if g.get("logo", True):
        PE.blit(frame, _logo(int(.074 * H)), .962 * W, .108 * H)


def sx_frase(frame, g, lf, W, H, seed, R):
    """Frase pequeña en minúsculas, cursiva negrita amarilla (#f0c81e), abajo (y=0.865, alto 0.04 H, ~0.52 del ancho).
    Entra con un barrido de izquierda a derecha en 'wipe' cuadros."""
    px = int(g.get("size", .044) * _T(W, H))
    m = _tmask(g["text"], g.get("font", "ital"), px, -0.02)
    lay = np.zeros((H, W), np.uint8)
    if _nat(W, H):
        _paste(lay, m, g.get("x", .5) * W, g.get("y", .865) * H)
    else:                        # vertical: hasta el 88 % del ancho, en renglones si hace falta, y dentro del área segura
        ls = _renglones(g["text"], g.get("font", "ital"), px, -0.02, .88 * W)
        yb = min(g.get("y", .865), PE.area_segura(W, H)[3] - .02) * H
        for n, t in enumerate(ls):
            mm = _cabe(_tmask(t, g.get("font", "ital"), px, -0.02), .88 * W)
            _paste(lay, mm, .5 * W, yb - (len(ls) - 1 - n) * px * 1.25)
            m = mm if mm.shape[1] > m.shape[1] or n == 0 else m
    wp = g.get("wipe", 4)
    if wp and lf < wp:
        x = int(W * (g.get("x", .5) if _nat(W, H) else .5) - m.shape[1] / 2 + m.shape[1] * (lf + 1) / wp); lay[:, x:] = 0
    sh = cv2.GaussianBlur(lay, (0, 0), g.get("sombra_r", 3))        # sombra: la frase se separa de un fondo con detalle
    frame[:] = _over(frame, (0, 0, 0), cv2.convertScaleAbs(sh, alpha=g.get("sombra", .5)))
    frame[:] = _over(frame, PE.hex2bgr(g.get("color", "#f0c81e")), lay)


def sx_fade(frame, g, lf, W, H, seed, R):
    """Texto de cierre: mode 'mono' = «[fade to black]» en monoespaciada pequeña (0.022 H) gris al centro;
    mode 'grande' = frase en negrita apretada blanca (0.06 H) con resplandor, tecleada."""
    if g.get("mode", "mono") == "mono":
        m = _tmask(g.get("text", "[fundido a negro]"), "mono", int(g.get("size", .024) * _T(W, H)), 0.0)
        if not _nat(W, H):
            m = _cabe(m, .88 * W)
        lay = np.zeros((H, W), np.uint8); _paste(lay, m, g.get("x", .5) * W, g.get("y", .56) * H)
        frame[:] = _over(frame, PE.hex2bgr(g.get("color", "#b8b8b8")), cv2.convertScaleAbs(lay, alpha=min(1, (lf + 1) / 6)))
    else:
        t = g.get("text", "Fundido a negro"); n = max(1, min(len(t), int((lf + 1) * len(t) / g.get("type_frames", 8))))
        px = int(g.get("size", .062) * _T(W, H))
        full = _tmask(t, g.get("font", "bold"), px, -0.07)
        if not _nat(W, H) and full.shape[1] > .88 * W:
            px = int(px * .88 * W / full.shape[1]); full = _tmask(t, g.get("font", "bold"), px, -0.07)
        m = _tmask(t[:n], g.get("font", "bold"), px, -0.07)
        lay = np.zeros((H, W), np.uint8); _paste(lay, m, g.get("x", .5) * W - full.shape[1] / 2 + m.shape[1] / 2, g.get("y", .5) * H)
        frame[:] = _glow(frame, lay, (255, 255, 255), 16, .7)
        frame[:] = _over(frame, (255, 255, 255), lay)


def sx_bokeh_g(frame, g, lf, W, H, seed, R):
    frame[:] = _bokeh(frame, g, lf, W, H)


# ----------------------------------------------------------------------------- post
def sx_rgb(f, p, i, s, R):
    """Falla RGB: separa canales 'px' píxeles y desplaza rebanadas horizontales al azar. bars: n rebanadas."""
    H, W = f.shape[:2]; px = int(p.get("px", 14))
    b, g, r = cv2.split(f)
    f = cv2.merge([np.roll(b, px, 1), g, np.roll(r, -px, 1)])
    rg = _rng(p.get("seed", 1) + i)
    for _ in range(p.get("bars", 4)):
        y = int(rg.uniform(0, .95) * H); h = int(rg.uniform(.01, .06) * H); d = int(rg.uniform(-.08, .08) * W)
        f[y:y + h] = np.roll(f[y:y + h], d, 1)
    return f


def sx_smear(f, p, i, s, R):
    """Barrido horizontal: estira una franja vertical de la imagen hacia un lado (rayas de velocidad)."""
    H, W = f.shape[:2]; x = int(p.get("x", .55) * W)
    if p.get("side", "r") == "r":
        f[:, x:] = f[:, x:x + 1]
    else:
        f[:, :x] = f[:, x:x + 1]
    return f


SHOTS = {"sx_palabra": sx_palabra, "sx_silueta": sx_palabra, "sx_figuras": sx_figuras, "sx_boceto": sx_boceto,
         "sx_cuadricula": sx_cuadricula, "sx_cono": sx_cono}
GFX = {"sx_hud": sx_hud, "sx_frase": sx_frase, "sx_fade": sx_fade, "sx_bokeh": sx_bokeh_g}
TRANS = {}
POST = {"sx_rgb": sx_rgb, "sx_smear": sx_smear}
