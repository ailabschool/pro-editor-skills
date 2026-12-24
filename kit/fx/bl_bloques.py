"""Bloques de apoyo: piezas que embonan con cualquier skill de estilo. Prefijo bl_.

Cada pieza es una ESCENA ("scene": "bl_...") que se viste con una PIEL de kit/pieles.json (una por skill de estilo:
fondo, tinta, acento, tipografía, forma de entrar, énfasis, adorno). Así una cifra, una cita o una lista se ven como si
fueran del mismo video que el montaje al que apoyan.

  Piezas de datos : bl_dato · bl_comparacion · bl_linea · bl_barras
  Piezas de voz   : bl_cita · bl_pregunta · bl_lista · bl_definicion · bl_capitulo
  Piezas de unión : bl_puente · bl_tarjeta · bl_cierre · bl_anidado (mete el EDL de otra skill como un solo plano)
  Sobre la toma   : gfx bl_rotulo (nombre y cargo) · bl_ficha (dato en la esquina)

Parámetros comunes de las escenas:
  "piel": "nombre en pieles.json" | {...}      obligatorio (o "piel_edl" global en el EDL)
  "toma": {"src", "in", "cam", "look", "oscurece"}   pone tu propio video o foto de fondo, con el etalonaje de la piel
  "golpes": [cuadros]                          en qué cuadro entra cada elemento (sácalos de la voz); si no, se reparte solo
  "respira": 0.02                              empuje lento de cámara
  "acabado": true (con "clean": true)          usa el acabado de la piel en vez del acabado global del EDL
En los textos: *palabra* = énfasis de la piel · «|» = salto de renglón.
Todo se mide sobre el lado corto y se recoloca según el formato (16:9, 9:16, 1:1, 4:5).
"""
import json, math, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")
_AQUI = os.path.dirname(os.path.abspath(__file__))
_KIT = os.path.dirname(_AQUI)
_FONTS = os.path.join(_KIT, "fonts")

# ============================================================================= pieles
_PIELES = None
_BASE = {
    "fondo": {"tipo": "liso", "color": "#0a0a0b"}, "tinta": "#ffffff", "acento": "#ff7a1a", "apagado": "#8b8d92",
    "titular": {"fuente": "Montserrat-ExtraBold", "tracking": -.04, "caja": None, "interlinea": .98},
    "apoyo": {"fuente": "Inter@600", "tracking": -.015, "caja": None, "interlinea": 1.22},
    "cifra": None, "etiqueta": {"fuente": "kt/IBMPlexMono-Medium", "tracking": .02, "caja": None, "interlinea": 1.2},
    "entra": "sube", "enfasis": {"tipo": "color"}, "adorno": None, "alinea": "l", "paso": 1, "marco": "linea",
    "puente": "barras", "toma": {"look": "none", "oscurece": .5}, "finish": {"grain": .03, "vignette": .25, "bloom": .15, "soft": .3, "ca": .0012, "cap": .96},
}


def pieles():
    global _PIELES
    if _PIELES is None:
        with open(os.path.join(_KIT, "pieles.json"), encoding="utf-8") as fh:
            _PIELES = json.load(fh)
    return _PIELES


def piel(p):
    """Nombre o dict -> piel completa (hereda de "como" y de la base)."""
    if isinstance(p, str):
        t = pieles()
        if p not in t:
            raise SystemExit(f"No conozco la piel «{p}». Las que hay: " + ", ".join(sorted(k for k in t if not k.startswith("_"))))
        p = t[p]
    if p.get("_lista"):
        return p
    base = piel(p["como"]) if p.get("como") else _BASE
    out = {k: v for k, v in base.items() if k != "_lista"}
    for k, v in p.items():
        out[k] = dict(out[k], **v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    if not out.get("cifra"):
        out["cifra"] = dict(out["titular"])
    out["_lista"] = True
    return out


_PC = {}


def _piel_de(s, R):
    p = s.get("piel") or (R.e.get("piel_edl") if R is not None else None)
    if p is None:
        raise SystemExit("Esta pieza necesita \"piel\": el nombre de una piel de kit/pieles.json (por ejemplo \"cinematographic-text\").")
    k = p if isinstance(p, str) else json.dumps(p, sort_keys=True)
    if k not in _PC:
        _PC[k] = piel(p)
    return _PC[k]


# ============================================================================= tipografía
_FC = {}


def _fuente(spec, px):
    """«Montserrat-Black», «Inter@800», «kt/Archivo-var@wght=800,wdth=70»."""
    px = max(4, int(round(px)))
    k = (spec, px)
    if k in _FC:
        return _FC[k]
    nom, _, ejes = spec.partition("@")
    corto = {"Inter": "Inter-var", "Fraunces": "ct/Fraunces-var", "Fraunces-Italic": "ct/Fraunces-Italic-var", "Archivo": "kt/Archivo-var",
             "Playfair": "PlayfairDisplay-var", "Bodoni": "BodoniModa-var", "Garamond": "fa/EBGaramond-var", "Arimo": "fa/Arimo-var",
             "InterTight": "vo/InterTight-var", "Caslon": "LibreCaslonText-var", "Caslon-Italic": "LibreCaslonText-Italic-var",
             "Overused": "pd/OverusedGrotesk-VF", "Cinzel": "hf/Cinzel-var", "Pixelify": "bf/PixelifySans-var"}
    nom = corto.get(nom, nom)
    p = os.path.join(_FONTS, nom if nom.lower().endswith((".ttf", ".otf")) else nom + ".ttf")
    if not os.path.exists(p):
        raise SystemExit(f"Falta la fuente {os.path.relpath(p, _KIT)} que pide la piel. Copia la carpeta kit/fonts completa.")
    f = ImageFont.truetype(p, px, layout_engine=ImageFont.Layout.BASIC)
    try:
        axs = f.get_variation_axes()
    except Exception:
        axs = None
    if axs:
        pide = {}
        for e in (ejes.split(",") if ejes else []):
            a, _, b = e.partition("=")
            pide[a if b else "wght"] = float(b or a)
        vals = []
        for a in axs:
            n = a.get("name", b"")
            n = (n.decode("latin1") if isinstance(n, bytes) else str(n)).lower()
            tag = "wght" if "weight" in n else "wdth" if "width" in n else "opsz" if "optical" in n else n[:4]
            v = pide.get(tag, px if tag == "opsz" else a["default"])
            vals.append(max(a["minimum"], min(a["maximum"], v)))
        f.set_variation_by_axes(vals)
    _FC[k] = f
    return f


_GC, _KC = {}, {}


def _glifo(spec, px, ch):
    """(máscara recortada en x, x de la tinta, avance, tiene tinta)."""
    k = (spec, px, ch)
    if k not in _GC:
        f = _fuente(spec, px)
        x0, y0, x1, y1 = f.getbbox(ch, anchor="ls")
        _GC[k] = (x0, y0, x1, y1, f.getlength(ch))
    return _GC[k]


def _perfil(spec, ch):
    k = (spec, ch)
    if k not in _KC:
        px = 64
        f = _fuente(spec, px)
        im = Image.new("L", (int(f.getlength(ch)) + 96, 128), 0)
        ImageDraw.Draw(im).text((48, 90), ch, font=f, fill=255, anchor="ls")
        a = np.asarray(im) > 110
        a = cv2.dilate(a.astype(np.uint8), np.ones((9, 1), np.uint8)) > 0
        filas = np.arange(30, 112)
        a = a[filas]
        hay = a.any(1)
        izq = np.where(hay, a.argmax(1), 999).astype(np.float32) - 48
        der = np.where(hay, a.shape[1] - 1 - a[:, ::-1].argmax(1), -999).astype(np.float32) - 48
        _KC[k] = (izq, f.getlength(ch) - der)
    return _KC[k]


def _kern(spec, a, b):
    """Ajuste óptico entre dos letras (en em): junta los pares que dejan hueco (AV, To, LT) sin tocar los demás."""
    k = (spec, a, b)
    if k not in _KC:
        v = 0.0
        if a.isalnum() and b.isalnum():
            ra, lb = _perfil(spec, a)[1], _perfil(spec, b)[0]
            h = ra + lb
            h = h[(h < 400)]
            if len(h):
                ref = (_perfil(spec, "n")[1] + _perfil(spec, "n")[0])
                ref = ref[ref < 400]
                ref = float(ref.min()) if len(ref) else 6.0
                hueco = float(h.min())
                if hueco > ref * 1.15 + 1:
                    v = -min((hueco - ref) * .62, 9.0) / 64
                elif hueco < ref * .25 - 1:
                    v = min((ref * .25 - hueco) * .8, 3.0) / 64
        _KC[k] = v
    return _KC[k]


_CH = {}


def _tiene(spec, ch):
    """¿La fuente dibuja este carácter? (compara con el cuadro de «no existe»)."""
    k = (spec, ch)
    if k not in _CH:
        f = _fuente(spec, 40)
        if ch.isspace():
            _CH[k] = True
        else:
            m, n = f.getmask(ch), f.getmask("\U0010FFFD")
            _CH[k] = m.size[0] > 0 and not (m.size == n.size and bytes(m) == bytes(n))
    return _CH[k]


_REEMPLAZO = {"—": "-", "–": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "…": "...", "→": ">", "×": "x"}
_SP = {}


def _palabra(txt, spec, px, tr=0.0):
    """Máscara de una palabra con interletrado óptico. -> {m, bl (línea base desde arriba), x0 (tinta), adv, cx (cortes por letra)}"""
    px = max(4, int(round(px)))
    k = (txt, spec, px, round(tr, 4))
    if k in _SP:
        return _SP[k]
    alt = "Inter@800" if not spec.startswith("Inter@") else "Montserrat-ExtraBold"
    chs = []
    for c in txt:
        if not _tiene(spec, c):
            c2 = _REEMPLAZO.get(c, c)
            if all(_tiene(spec, x) for x in c2):
                chs += [(x, spec) for x in c2]
                continue
            chs.append((c, alt))
            continue
        chs.append((c, spec))
    x, xs = 0.0, []
    for j, (c, sp) in enumerate(chs):
        if j and chs[j - 1][1] == sp:
            x += (_kern(sp, chs[j - 1][0], c) + tr) * px
        elif j:
            x += tr * px
        xs.append(x)
        x += _glifo(sp, px, c)[4]
    adv = x
    bb = [(xs[j] + g[0], g[1], xs[j] + g[2], g[3]) for j, (c, sp) in enumerate(chs) for g in [_glifo(sp, px, c)] if g[2] > g[0]]
    if not bb:
        r = dict(m=np.zeros((2, 2), np.uint8), bl=1, x0=0, adv=max(adv, px * .25), cx=[0], h=0, y0=0)
        _SP[k] = r
        return r
    X0, Y0 = min(b[0] for b in bb), min(b[1] for b in bb)
    X1, Y1 = max(b[2] for b in bb), max(b[3] for b in bb)
    pad = 3
    im = Image.new("L", (int(math.ceil(X1 - X0)) + 2 * pad, int(Y1 - Y0) + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for (c, sp), cx in zip(chs, xs):
        d.text((cx - X0 + pad, -Y0 + pad), c, font=_fuente(sp, px), fill=255, anchor="ls")
    cortes = [int(c - X0 + pad) for c in xs[1:]] + [im.width]
    if len(_SP) > 1400:
        _SP.clear()
    r = dict(m=np.asarray(im).copy(), bl=-Y0 + pad, x0=X0 - pad, adv=adv, cx=cortes, h=int(Y1 - Y0), y0=Y0)
    _SP[k] = r
    return r


def _alto_caja(spec, px):
    """Alto de mayúscula en px."""
    g = _glifo(spec, max(4, int(round(px))), "H")
    return -g[1]


# ============================================================================= pintar
def _col(c):
    return PE.hex2bgr(c) if isinstance(c, str) else tuple(int(v) for v in c)


def _mezcla(a, b, t):
    a, b = _col(a), _col(b)
    return tuple(int(round(a[j] + (b[j] - a[j]) * t)) for j in range(3))


def _luz(c):
    b, g, r = _col(c)
    return (.114 * b + .587 * g + .299 * r) / 255


def pinta(dst, m, x, y, col, a=1.0, esc=1.0, rot=0.0, clip=None):
    """Pinta una máscara con color en (x, y) = esquina superior izquierda, con posición de subpíxel."""
    if a <= .004 or m.size == 0:
        return
    H, W = dst.shape[:2]
    h, w = m.shape[:2]
    if esc != 1.0 or rot:
        c, s_ = math.cos(math.radians(rot)) * esc, math.sin(math.radians(rot)) * esc
        bw, bh = abs(w * c) + abs(h * s_) + 4, abs(w * s_) + abs(h * c) + 4
        cx, cy = x + w / 2, y + h / 2
        X0, Y0 = math.floor(cx - bw / 2), math.floor(cy - bh / 2)
        # solo la parte visible
        vx0, vy0, vx1, vy1 = max(0, X0), max(0, Y0), min(W, int(X0 + bw + 1)), min(H, int(Y0 + bh + 1))
        if vx1 <= vx0 or vy1 <= vy0:
            return
        M = np.float32([[c, -s_, cx - vx0 - c * w / 2 + s_ * h / 2], [s_, c, cy - vy0 - s_ * w / 2 - c * h / 2]])
        if esc < .6:
            k = max(esc, .02)
            m2 = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            M[:, :2] /= k
            m = m2
        mm = cv2.warpAffine(m, M, (vx1 - vx0, vy1 - vy0), flags=cv2.INTER_LINEAR)
        x0, y0 = vx0, vy0
    else:
        x0, y0 = math.floor(x), math.floor(y)
        fx, fy = x - x0, y - y0
        if fx > .03 or fy > .03:
            mm = cv2.warpAffine(m, np.float32([[1, 0, fx], [0, 1, fy]]), (w + 1, h + 1), flags=cv2.INTER_LINEAR)
        else:
            mm = m
        a0, b0 = max(0, -x0), max(0, -y0)
        a1, b1 = min(mm.shape[1], W - x0), min(mm.shape[0], H - y0)
        if a1 <= a0 or b1 <= b0:
            return
        mm = mm[b0:b1, a0:a1]
        x0, y0 = x0 + a0, y0 + b0
    if clip:
        cx0, cy0, cx1, cy1 = [int(round(v)) for v in clip]
        mm = np.ascontiguousarray(mm).copy()
        if cy0 > y0: mm[:min(cy0 - y0, mm.shape[0])] = 0
        if cy1 < y0 + mm.shape[0]: mm[max(cy1 - y0, 0):] = 0
        if cx0 > x0: mm[:, :min(cx0 - x0, mm.shape[1])] = 0
        if cx1 < x0 + mm.shape[1]: mm[:, max(cx1 - x0, 0):] = 0
    if a < .999:
        mm = cv2.convertScaleAbs(mm, alpha=a)
    roi = dst[y0:y0 + mm.shape[0], x0:x0 + mm.shape[1]]
    m3 = cv2.merge([mm, mm, mm])
    if isinstance(col, np.ndarray):                       # textura del tamaño del cuadro
        c3 = col[y0:y0 + mm.shape[0], x0:x0 + mm.shape[1]]
    else:
        c3 = np.empty_like(roi); c3[:] = _col(col)
    roi[:] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(c3, m3, scale=1 / 255))


def suma_luz(dst, m, x, y, col, sig, a=1.0):
    """Resplandor aditivo de una máscara (a cuarto de tamaño)."""
    if a <= .01:
        return
    H, W = dst.shape[:2]
    pad = int(sig * 3)
    x0, y0 = int(x) - pad, int(y) - pad
    w, h = m.shape[1] + 2 * pad, m.shape[0] + 2 * pad
    q = 4 if sig > 6 else 2 if sig > 2 else 1
    p = np.zeros((h // q + 1, w // q + 1), np.uint8)
    mm = cv2.resize(m, (max(1, m.shape[1] // q), max(1, m.shape[0] // q)), interpolation=cv2.INTER_AREA)
    o = pad // q
    p[o:o + mm.shape[0], o:o + mm.shape[1]] = mm[:p.shape[0] - o, :p.shape[1] - o]
    p = cv2.GaussianBlur(p, (0, 0), sig / q)
    p = cv2.resize(p, (w, h), interpolation=cv2.INTER_LINEAR)
    a0, b0, a1, b1 = max(0, -x0), max(0, -y0), min(w, W - x0), min(h, H - y0)
    if a1 <= a0 or b1 <= b0:
        return
    p = cv2.convertScaleAbs(p[b0:b1, a0:a1], alpha=a)
    c = _col(col)
    luz = cv2.merge([cv2.convertScaleAbs(p, alpha=c[j] / 255) for j in range(3)])
    r = dst[y0 + b0:y0 + b1, x0 + a0:x0 + a1]
    r[:] = cv2.add(r, luz)


def rect(dst, x0, y0, x1, y1, col, a=1.0, radio=0):
    """Rectángulo con orillas de subpíxel (y esquinas redondas si radio > 0)."""
    if x1 <= x0 or y1 <= y0 or a <= .004:
        return
    X0, Y0, X1, Y1 = math.floor(x0), math.floor(y0), math.ceil(x1), math.ceil(y1)
    H, W = dst.shape[:2]
    if X1 <= 0 or Y1 <= 0 or X0 >= W or Y0 >= H:
        return
    if radio > 0:
        w, h = X1 - X0, Y1 - Y0
        m = np.zeros((h * 2, w * 2), np.uint8)
        r = int(min(radio, w / 2, h / 2) * 2)
        cv2.rectangle(m, (r, 0), (2 * w - r - 1, 2 * h - 1), 255, -1); cv2.rectangle(m, (0, r), (2 * w - 1, 2 * h - r - 1), 255, -1)
        for cx, cy in ((r, r), (2 * w - r - 1, r), (r, 2 * h - r - 1), (2 * w - r - 1, 2 * h - r - 1)):
            cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
        pinta(dst, m, X0, Y0, col, a)
        return
    cx0, cy0, cx1, cy1 = max(X0, 0), max(Y0, 0), min(X1, W), min(Y1, H)
    mx = np.minimum(np.minimum(np.arange(cx0, cx1) + 1 - x0, x1 - np.arange(cx0, cx1)), 1).clip(0, 1)
    my = np.minimum(np.minimum(np.arange(cy0, cy1) + 1 - y0, y1 - np.arange(cy0, cy1)), 1).clip(0, 1)
    m = (np.outer(my, mx) * 255).astype(np.uint8)
    pinta(dst, m, cx0, cy0, col, a)


def linea(dst, x0, y0, x1, y1, col, g=2.0, a=1.0):
    if a <= .01:
        return
    if a > .995:
        cv2.line(dst, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), _col(col), max(1, int(round(g))), cv2.LINE_AA, 4)
        return
    H, W = dst.shape[:2]
    p = int(g + 3)
    X0, Y0 = max(0, int(min(x0, x1)) - p), max(0, int(min(y0, y1)) - p)
    X1, Y1 = min(W, int(max(x0, x1)) + p), min(H, int(max(y0, y1)) + p)
    if X1 <= X0 or Y1 <= Y0:
        return
    r = dst[Y0:Y1, X0:X1]; c = np.ascontiguousarray(r).copy()
    cv2.line(c, (int((x0 - X0) * 16), int((y0 - Y0) * 16)), (int((x1 - X0) * 16), int((y1 - Y0) * 16)), _col(col), max(1, int(round(g))), cv2.LINE_AA, 4)
    r[:] = cv2.addWeighted(c, a, r, 1 - a, 0)


def trazo(dst, pts, col, g, p=1.0, seed=0, a=1.0, seco=0.0):
    """Trazo a mano: grosor que respira, temblor y avance p (0..1)."""
    if p <= 0:
        return
    pts = np.asarray(pts, np.float32)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    L = max(seg[-1], 1)
    n = max(8, int(L / max(g * .35, 1.5)))
    u = np.linspace(0, L * min(p, 1), max(2, int(n * min(p, 1))))
    xs, ys = np.interp(u, seg, pts[:, 0]), np.interp(u, seg, pts[:, 1])
    rng = np.random.default_rng(seed)
    f = rng.uniform(0, 6.28, 6)
    t = u / L
    gr = g * (.78 + .22 * np.sin(t * 7 + f[0]) + .12 * np.sin(t * 23 + f[1]))
    gr *= np.clip(t * 14 + .35, 0, 1) * np.clip((1 - t) * 10 + .3, 0, 1) if p >= 1 else np.clip(t * 14 + .35, 0, 1)
    xs = xs + g * .16 * np.sin(t * 31 + f[2]) + g * .1 * np.sin(t * 67 + f[3])
    ys = ys + g * .16 * np.sin(t * 27 + f[4]) + g * .1 * np.sin(t * 71 + f[5])
    x0, y0 = int(max(xs.min() - g * 2, 0)), int(max(ys.min() - g * 2, 0))
    x1, y1 = int(min(xs.max() + g * 2 + 1, dst.shape[1])), int(min(ys.max() + g * 2 + 1, dst.shape[0]))
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    for j in range(1, len(xs)):
        cv2.line(m, (int((xs[j - 1] - x0) * 16), int((ys[j - 1] - y0) * 16)), (int((xs[j] - x0) * 16), int((ys[j] - y0) * 16)), 255,
                 max(1, int(round(gr[j]))), cv2.LINE_AA, 4)
    if seco > 0:
        nz = _ruido(m.shape[1], m.shape[0], 2.0, seed + 5)
        m = cv2.multiply(m, cv2.convertScaleAbs(np.clip((nz - seco * .55) * 6, 0, 1), alpha=255), scale=1 / 255)
    pinta(dst, m, x0, y0, col, a)


# ============================================================================= ruido y texturas
_RC = {}


def _ruido(w, h, esc, seed):
    """Ruido suave 0..1 (float32) con detalle de tamaño esc px, en caché."""
    k = (w, h, round(esc, 2), seed)
    if k not in _RC:
        if len(_RC) > 60:
            _RC.clear()
        rng = np.random.default_rng(seed)
        a = rng.random((max(2, int(h / esc) + 3), max(2, int(w / esc) + 3)), np.float32)
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
        _RC[k] = np.clip(a, 0, 1)
    return _RC[k]


def _fbm(w, h, esc, seed, oct=4):
    k = ("f", w, h, round(esc, 2), seed, oct)
    if k not in _RC:
        a, s, t = np.zeros((h, w), np.float32), 1.0, 0.0
        for o in range(oct):
            a += _ruido(w, h, max(esc / 2 ** o, 1), seed + 31 * o) * s
            t += s; s *= .5
        _RC[k] = a / t
    return _RC[k]


def _nivel(m, c0, c1):
    """Mapa 0..1 -> degradado entre dos colores (BGR uint8)."""
    c0, c1 = np.array(_col(c0), np.float32), np.array(_col(c1), np.float32)
    m = np.clip(m, 0, 1)
    return cv2.merge([(c0[j] + (c1[j] - c0[j]) * m).astype(np.uint8) for j in range(3)])


def _radial(W, H, cx, cy, rx, ry):
    k = ("r", W, H, round(cx, 3), round(cy, 3), round(rx, 3), round(ry, 3))
    if k not in _RC:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _RC[k] = np.exp(-(((xx - cx * W) / (rx * W)) ** 2 + ((yy - cy * H) / (ry * H)) ** 2))
    return _RC[k]


_FO = {}


def _guarda(k, fn):
    if k not in _FO:
        if len(_FO) > 40:
            _FO.clear()
        _FO[k] = fn()
    return _FO[k]


def _papel(W, H, c, seed=3, arrugas=0.0):
    u = min(W, H)
    m = .5 + (_fbm(W, H, u * .6, seed) - .5) * .5 + (_ruido(W, H, 1.6, seed + 9) - .5) * .30 + (_fbm(W, H, u * .02, seed + 4, 3) - .5) * .28
    if arrugas > 0:                                            # hoja arrugada: muchos dobleces rectos = facetas con distinta luz
        rng = np.random.default_rng(seed + 77)
        q = 2
        w, h = W // q, H // q
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) * q / u
        wx, wy = (_fbm(w, h, u * .5 / q, seed + 1, 3) - .5) * .16, (_fbm(w, h, u * .5 / q, seed + 2, 3) - .5) * .16
        xx, yy = xx + wx, yy + wy
        z = np.zeros((h, w), np.float32)
        for j in range(46):
            an = rng.uniform(0, math.pi)
            d = math.cos(an) * xx + math.sin(an) * yy
            d0 = rng.uniform(float(d.min()), float(d.max()))
            cx, cy = rng.uniform(0, W / u), rng.uniform(0, H / u)
            al = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rng.uniform(.22, .7) ** 2))
            z += np.abs(d - d0) * al * rng.choice([-1, 1]) * rng.uniform(.5, 1.2)
        z = cv2.GaussianBlur(z, (0, 0), .8)
        rel = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) * .8 + cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) * .6
        rel = np.clip((rel - rel.mean()) / (rel.std() * 2.4 + 1e-6), -1, 1)
        m = m + cv2.resize(rel, (W, H), interpolation=cv2.INTER_LINEAR) * .5 * arrugas
    base = np.array(_col(c), np.float32)
    f = np.clip(1 + (m - .5) * .22, .5, 1.25)
    return cv2.merge([np.clip(base[j] * f, 0, 255).astype(np.uint8) for j in range(3)])


def fondo(P, W, H, i, dur, R, s, solo=False):
    """Fondo de la piel (o tu toma, etalonada como la piel)."""
    F = P["fondo"]
    t = i / max(getattr(R, "fps", 24), 1)
    u = min(W, H)
    tm = s.get("toma") if not solo else None
    if tm:
        tp = P["toma"]
        sp = dict(tm); sp.setdefault("cam", {"s": [1.04, 1.12]})
        f = R.plate(sp, i, dur)
        f = PE.grade(f, tm.get("look", tp.get("look", "none")))
        osc = tm.get("oscurece", tp.get("oscurece", .5))
        if osc > 0:
            c = np.empty_like(f); c[:] = _col(tp.get("velo", F.get("color", "#000000")))
            f = cv2.addWeighted(f, 1 - osc, c, osc, 0)
        return np.ascontiguousarray(f)
    ty, c, c2 = F.get("tipo", "liso"), F.get("color", "#0a0a0b"), F.get("color2", None)
    paso = max(1, P.get("paso", 1))
    if ty == "liso":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            if c2:
                f = _nivel(_radial(W, H, F.get("x", .5), F.get("y", .42), F.get("rx", .62), F.get("ry", .7)), c, c2)
            return f
        return _guarda(("liso", c, c2, W, H, F.get("x"), F.get("y"), F.get("rx"), F.get("ry")), mk).copy()
    if ty == "papel":
        n = 3 if paso > 1 else 1
        v = (i // (paso * 3)) % n
        def mk():
            f = _papel(W, H, c, 3 + v * 0, F.get("arrugas", 0))
            if F.get("luz", .0):
                m = _radial(W, H, .3, .25, .9, 1.0)
                f = cv2.multiply(f, cv2.merge([np.clip(255 * (1 - F["luz"] + F["luz"] * m), 0, 255).astype(np.uint8)] * 3), scale=1 / 255)
            return f
        f = _guarda(("papel", c, W, H, F.get("arrugas"), F.get("luz")), mk)
        if v:                                             # el papel «hierve» en stop-motion: se voltea la misma hoja
            f = cv2.flip(f, 1 if v == 1 else -1)
        return f.copy()
    if ty in ("pelicula", "estudio", "humo"):
        q = 8
        w, h = W // q + 1, H // q + 1
        cols = [np.array(_col(x), np.float32) for x in F.get("luces", [c2 or c])]
        a = np.empty((h, w, 3), np.float32); a[:] = _col(c)
        if ty == "humo":
            d = int(t * F.get("vel", 6))
            n = _fbm(w * 2, h * 2, min(w, h) * .55, 21)[d % h:d % h + h, (d // 2) % w:(d // 2) % w + w]
            n2 = _fbm(w * 2, h * 2, min(w, h) * .4, 57)[(h - d) % h:(h - d) % h + h, d % w:d % w + w]
            m = np.clip((n * .6 + n2 * .6 - .42) * 2.6, 0, 1) * (.35 + .65 * _radial(w, h, .5, F.get("y", .4), .7, .7))
            a += (cols[0] - a) * (m * F.get("fuerza", .8))[..., None]
        else:
            for j, cl in enumerate(cols):
                if ty == "estudio":
                    x, y, rx, ry = [(F.get("x", .16), .2, .42, .62), (.9, .95, .6, .4), (.6, .1, .3, .3)][j % 3]
                else:
                    x = .5 + .46 * math.sin(j * 2.1 + .6 + t * .16 * (1 + j * .3)); y = .5 + .42 * math.cos(j * 1.7 + .3 - t * .13)
                    rx, ry = .34 + .1 * j % 3, .42
                ff = 1.0 + (.05 * math.sin(t * 9 + j * 2) if ty == "pelicula" else 0)
                a += (cl - a) * (_radial(w, h, round(x, 3), round(y, 3), rx, ry) * F.get("fuerza", .8) * ff)[..., None]
        f = cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
        if ty == "pelicula" and F.get("bokeh", 0):
            _bokeh(f, F, t, u)
        # tramado contra las bandas del degradado
        nz = _guarda(("nz", W, H), lambda: (np.random.default_rng(4).integers(0, 5, (H, W, 3))).astype(np.uint8))
        return cv2.add(f, nz)
    if ty == "lineas":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            pz = max(4, int(u * F.get("cada", .05)))
            for y in range(pz // 2, H, pz):
                cv2.line(f, (0, y), (W, y), _col(c2 or "#222222"), max(1, int(u * F.get("grosor", .0018))))
            return f
        return _guarda(("lineas", c, c2, W, H), mk).copy()
    if ty == "cuadricula":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            pz = max(6, int(u * F.get("cada", .075)))
            ox, oy = (W % pz) // 2, (H % pz) // 2
            for y in range(oy, H, pz): cv2.line(f, (0, y), (W, y), _col(c2 or "#2a2929"), max(1, int(u * .0012)))
            for x in range(ox, W, pz): cv2.line(f, (x, 0), (x, H), _col(c2 or "#2a2929"), max(1, int(u * .0012)))
            m = (.55 + .45 * _radial(W, H, .5, .45, .6, .65))
            return cv2.multiply(f, cv2.merge([(m * 255).astype(np.uint8)] * 3), scale=1 / 255)
        return _guarda(("cuad", c, c2, W, H), mk).copy()
    if ty == "trama":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            pz = u * F.get("cada", .022)
            m = np.zeros((H, W), np.uint8)
            for r_ in range(int(H / pz * 1.42) + 3):
                for c_ in range(int(W / pz) + 3):
                    x, y = (c_ + (r_ % 2) * .5) * pz, r_ * pz * .7
                    g = PE.clamp(((x / W - .5) * F.get("gx", .8) + (y / H - .5) * F.get("gy", 1.4)) + .15)
                    if g > .02:
                        cv2.circle(m, (int(x * 16), int(y * 16)), int(pz * .52 * g ** .5 * 16), 255, -1, cv2.LINE_AA, 4)
            pinta(f, m, 0, 0, c2 or "#e62b22")
            return f
        f = _guarda(("trama", c, c2, W, H), mk).copy()
        if F.get("rayos"):
            _rayos(f, F["rayos"], i // 3, u)
        return f
    if ty == "umbral":
        v = (i // max(1, F.get("cada", 3))) % 4
        def mk():
            n = _fbm(W, H, u * .16, 100 + v * 0, 5) * .75 + _ruido(W, H, 2.2, 7 + v) * .25
            d = 1 - _radial(W, H, .5, .5, .55, .42)
            m = np.clip(((n * .72 + d * .42) - F.get("corte", .66)) * 60, 0, 1)
            return _nivel(m, c, c2 or "#ffffff")
        return _guarda(("umbral", c, c2, v, W, H), mk).copy()
    if ty == "iris":
        def mk():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            dx, dy = xx - W / 2, yy - H * F.get("y", .5)
            r = np.hypot(dx, dy) / (max(W, H) * .5); an = (np.arctan2(dy, dx) / (2 * math.pi) + .5)
            fr = _ruido(2048, 64, 1.7, 5); fr = np.concatenate([fr, fr[:, :8]], 1)
            v1 = cv2.remap(fr, (an * 2047).astype(np.float32), np.clip(r * 40, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
            v2 = cv2.remap(_ruido(512, 64, 2.0, 6), (an * 511).astype(np.float32), np.clip(r * 22, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
            m = (v1 * .55 + v2 * .45) * np.clip((r - F.get("r", .5)) * 5, 0, 1) * np.clip(1.5 - r, .15, 1)
            return _nivel(np.clip(m * 1.35, 0, 1), c, c2 or "#d98a2b")
        return _guarda(("iris", c, c2, W, H, F.get("r")), mk).copy()
    if ty == "haz":
        def mk():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = (xx / W * .9 - yy / H * .55) + .05
            m = np.exp(-((d - F.get("x", .42)) / .16) ** 2) * (.4 + .6 * (1 - yy / H)) + .35 * np.exp(-((d - F.get("x", .42) - .26) / .05) ** 2)
            return cv2.GaussianBlur(_nivel(m * F.get("fuerza", .55), c, c2 or "#ffffff"), (0, 0), u * .02)
        return _guarda(("haz", c, c2, W, H, F.get("x")), mk).copy()
    if ty == "grabado":
        def mk():
            n = _fbm(W, H, u * .55, 12, 4)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            fase = (yy + (n - .5) * u * .42) / (u * .0085)
            tono = np.clip(_fbm(W, H, u * .4, 44, 3) * 1.5 - .35, 0, 1) * (1 - .75 * _radial(W, H, .5, .5, .45, .4))
            m = np.clip((np.sin(fase * math.pi) * .5 + .5 - (1 - tono)) * 7, 0, 1)
            return _nivel(m * F.get("fuerza", .5), c, c2 or "#8d7b52")
        return _guarda(("grabado", c, c2, W, H), mk).copy()
    if ty == "fractal":
        return _psico(W, H, i, F.get("luces")) if F.get("lleno") else _guarda(("fr", c, W, H), lambda: np.full((H, W, 3), _col(c), np.uint8)).copy()
    raise SystemExit(f"fondo desconocido en la piel: {ty}")


def _bokeh(f, F, t, u):
    H, W = f.shape[:2]
    rng = np.random.default_rng(9)
    n = F["bokeh"]
    q = 2
    cap = np.zeros((H // q, W // q, 3), np.uint8)
    for j in range(n):
        x, y, r = rng.random(), rng.random() ** .8, rng.uniform(.014, .05)
        x = (x + t * .006 * rng.uniform(-1, 1)) % 1
        if abs(y - .5) < .22 and .18 < x < .82:
            y = .08 if rng.random() < .5 else .93
        c = np.array(_col(F["luces"][j % len(F["luces"])]), np.float32) * rng.uniform(.25, .6) * (1 + .2 * math.sin(t * 3 + j))
        p = (int(x * W / q * 16), int(y * H / q * 16))
        k = np.zeros_like(cap)
        cv2.circle(k, p, int(r * u / q * 16), tuple(float(v) for v in np.clip(c, 0, 255)), -1, cv2.LINE_AA, 4)
        cv2.circle(k, p, int(r * u / q * 16), tuple(float(v) for v in np.clip(c * 1.35, 0, 255)), max(1, int(u * .0015)), cv2.LINE_AA, 4)
        cap = cv2.add(cap, k)
    cap = cv2.GaussianBlur(cap, (0, 0), u * .0016)
    f[:] = cv2.add(f, cv2.resize(cap, (W, H), interpolation=cv2.INTER_LINEAR))


def _rayos(f, col, v, u):
    H, W = f.shape[:2]
    rng = np.random.default_rng(40 + v % 3)
    m = np.zeros((H, W), np.uint8)
    cx, cy, L = W / 2, H / 2, math.hypot(W, H)
    for j in range(46):
        a = j / 46 * 2 * math.pi + rng.uniform(-.05, .05); da = rng.uniform(.004, .02)
        ex, ey = math.cos(a), math.sin(a)
        k = 1 / max(abs(ex) / (W * .5), abs(ey) / (H * .5)) * rng.uniform(.78, .96)
        p = np.array([[cx + ex * k, cy + ey * k], [cx + math.cos(a - da) * L, cy + math.sin(a - da) * L], [cx + math.cos(a + da) * L, cy + math.sin(a + da) * L]])
        cv2.fillPoly(m, [(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    pinta(f, m, 0, 0, col)


def _psico(W, H, i, luces=None):
    """Relleno fractal: interferencia de ondas con deformación de dominio; el estilo cambia cada 4 cuadros."""
    q = 3
    w, h = W // q + 1, H // q + 1
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / min(w, h)
    e = (i // 4) % 5
    t = i * .11
    x = xx + .22 * np.sin(yy * (6 + e) + t); y = yy + .22 * np.cos(xx * (7 - e * .6) - t * .8)
    x2 = x + .12 * np.sin(y * 14 + e * 2); y2 = y + .12 * np.sin(x * 13 - t)
    r = np.hypot(x2 - .9, y2 - .5)
    fr = [9, 16, 7, 21, 12][e]
    v = np.sin(r * fr * 4 + np.sin(x2 * fr) * 3 + t * 2) * .5 + .5
    b = ((np.sin(x2 * fr * 2.6) + np.sin(y2 * fr * 2.2 + t)) > 0).astype(np.float32)
    v = v * .7 + b * .3
    pal = [_col(c) for c in (luces or ["#0b0410", "#e8409a", "#ffd23f", "#25c7d9", "#fff6e0"])]
    xs = np.linspace(0, 1, len(pal))
    lut = np.stack([np.interp(np.linspace(0, 1, 256), xs, [p[c] for p in pal]) for c in range(3)], 1).astype(np.uint8).reshape(256, 1, 3)
    g = (np.clip(v, 0, 1) * 255).astype(np.uint8)
    return cv2.resize(cv2.LUT(cv2.merge([g, g, g]), lut), (W, H), interpolation=cv2.INTER_LINEAR)


# ============================================================================= texto: maquetar
class Bloque:
    """Texto ya maquetado: palabras con su posición relativa a la esquina del bloque."""
    def __init__(self, ps, w, h, est, px, lineas):
        self.ps, self.w, self.h, self.est, self.px, self.lineas = ps, w, h, est, px, lineas
        self.n = len(ps)


def _tokens(texto):
    """«a *b c* d | e» -> [(palabra, énfasis, salto)]"""
    out, enf, salto = [], False, False
    for w in str(texto).replace("\n", " | ").split():
        if w == "|":
            salto = True
            continue
        a = w.startswith("*") or (w[:1] in "¿¡\"“«(" and w[1:2] == "*")
        ini = enf or a
        if a:
            enf = True
        fin = False
        if enf:
            q = w.rstrip(".,;:!?…\"”»)")
            fin = q.endswith("*") and (len(q) > 1 or not a)
            if a and q.count("*") >= 2:
                fin = True
        out.append((w.replace("*", ""), ini, salto))
        if fin:
            enf = False
        salto = False
    return out


def _caja(t, est):
    c = est.get("caja")
    return t.upper() if c == "alta" else t.lower() if c == "baja" else t


def _est_enf(P, est):
    """Estilo tipográfico de la palabra con énfasis (puede cambiar de familia y de tamaño)."""
    E = P["enfasis"]
    if est.get("sin_enfasis"):
        return est, 1.0
    if E.get("fuente") and est.get("rol") != "etiqueta":
        e2 = dict(est, fuente=E["fuente"], tracking=E.get("tracking", est.get("tracking", 0)))
        if "caja" in E:
            e2["caja"] = E["caja"]
        return e2, E.get("escala", 1.0) if est.get("rol") == "titular" else min(E.get("escala", 1.0), 1.15)
    return est, E.get("escala", 1.0) if est.get("rol") == "titular" else 1.0


def _mide(tk, P, est, px):
    ps = []
    e2, k2 = _est_enf(P, est)
    for w, enf, salto in tk:
        e, k = (e2, k2) if enf else (est, 1.0)
        sp = _palabra(_caja(w, e), e["fuente"], px * k, e.get("tracking", 0))
        ps.append(dict(sp=sp, enf=enf, salto=salto, k=k, est=e, txt=_caja(w, e), px=px * k, izq=0.0, adv=sp["adv"]))
    mg = {"caja": .17, "marcador": .08}.get(P["enfasis"]["tipo"], 0) * px if not est.get("sin_enfasis") else 0
    if mg:                                                     # aire para que la caja no pise a las palabras vecinas
        for j, p in enumerate(ps):
            if p["enf"]:
                if j == 0 or not ps[j - 1]["enf"]:
                    p["izq"] = mg; p["adv"] += mg
                if j == len(ps) - 1 or not ps[j + 1]["enf"]:
                    p["adv"] += mg
    return ps


def _espacio(est, px):
    return max(_glifo(est["fuente"], max(4, int(round(px))), " ")[4], px * .2) + est.get("tracking", 0) * px * 1.2


def _parte(ps, esp, maxw, nmax, alinea="l"):
    """Reparto parejo de renglones (mínimo desperdicio cuadrático), respetando «|» y sin partir una frase con énfasis."""
    n = len(ps)
    ws = [p["adv"] for p in ps]
    INF, MAL = 1e30, 1e15
    forzado = any(ps[q]["salto"] for q in range(1, n))
    mejor = None
    for obj in range(1, nmax + 1):
        c = [[INF] * (obj + 1) for _ in range(n + 1)]
        pr = [[0] * (obj + 1) for _ in range(n + 1)]
        c[0][0] = 0
        for j in range(1, n + 1):
            w = 0
            for k in range(j - 1, -1, -1):
                w += ws[k] + (esp if k < j - 1 else 0)
                if any(ps[q]["salto"] for q in range(k + 1, j)):
                    break
                cost = 0.0 if w <= maxw * 1.001 else MAL * (1 + (w - maxw) / maxw)
                if w > maxw * 1.001 and k < j - 1:
                    break
                if not forzado:
                    if j - k == 1 and n > 2 and len(ps[k]["txt"]) <= 3:
                        cost += (maxw * .6) ** 2                  # una palabrita sola en su renglón
                    elif j == n and j - k == 1 and k and len(ps[k]["txt"]) <= 4:
                        cost += (maxw * .5) ** 2                  # viuda corta al final
                    if j < n and ps[j - 1]["enf"] and ps[j]["enf"]:
                        cost += MAL * .01                         # no partir una frase con énfasis
                    if j < n and len(ps[j - 1]["txt"]) <= 2 and j - k > 1:
                        cost += (maxw * .22) ** 2                 # no dejar «a», «de», «y» colgando al final
                cost += (maxw - w) ** 2 * (1 if j < n or alinea == "c" else .8)
                for o in range(1, obj + 1):
                    if c[k][o - 1] + cost < c[j][o]:
                        c[j][o] = c[k][o - 1] + cost; pr[j][o] = k
        if c[n][obj] < INF:
            ls, j, o = [], n, obj
            while j > 0:
                k = pr[j][o]; ls.append((k, j)); j, o = k, o - 1
            ls = ls[::-1]
            anc = [sum(ws[a:b]) + esp * (b - a - 1) for a, b in ls]
            if c[n][obj] < MAL * .005:
                return ls, anc
            if mejor is None or c[n][obj] < mejor[2]:
                mejor = (ls, anc, c[n][obj])
    return (mejor[0], mejor[1]) if mejor else ([(0, n)], [sum(ws) + esp * (n - 1)])


_MQ = {}


def maqueta(texto, P, est, maxw, maxh, pxmax, pxmin=10, nmax=6, alinea="l", fijo=None):
    """Busca el cuerpo más grande con el que el texto cabe en maxw × maxh y lo reparte en renglones parejos."""
    k = (str(texto), json.dumps(est, sort_keys=True), json.dumps(P["enfasis"], sort_keys=True), int(maxw), int(maxh), int(pxmax), nmax, alinea, fijo)
    if k in _MQ:
        return _MQ[k]
    tk = _tokens(texto)
    if not tk:
        b = Bloque([], 0, 0, est, pxmin, [])
        _MQ[k] = b
        return b
    il = est.get("interlinea", 1.05)
    pxmax = pxmax * est.get("escala", 1.0)                     # compensa las letras de cuerpo chico (caligráficas)

    def prueba(px):
        ps = _mide(tk, P, est, px)
        esp = _espacio(est, px)
        ls, anc = _parte(ps, esp, maxw, nmax, alinea)
        an = max(anc)
        # cada renglón baja lo que pide la interlínea; si dos letras se fueran a tocar (acentos, colas), baja un poco más
        ys, y, arriba = [], 0.0, []
        for r, (a, b) in enumerate(ls):
            x = 0 if alinea == "l" else (an - anc[r]) / 2 if alinea == "c" else an - anc[r]
            caj = []
            for q in range(a, b):
                sp = ps[q]["sp"]
                caj.append((x + ps[q]["izq"], x + ps[q]["izq"] + sp["adv"], -sp["y0"], sp["h"] + sp["y0"]))
                x += ps[q]["adv"] + esp
            asc = max([c[2] for c in caj] + [_alto_caja(est["fuente"], px)])
            if r == 0:
                y = asc
            else:
                kk = max(max(ps[q]["k"] for q in range(a, b)), 1)
                ant = y
                y = ant + px * il * (1 + (kk - 1) * .62)
                for c in caj:
                    for d in arriba:
                        if c[0] < d[1] + px * .04 and c[1] > d[0] - px * .04:
                            y = max(y, ant + d[3] + c[2] + px * .045)
            ys.append(y); arriba = caj
        h = ys[-1] + (0 if _solo_mayus(ps[ls[-1][0]:ls[-1][1]]) else max(max(c[3] for c in arriba), 0) * .6)
        return ps, esp, ls, anc, ys, h

    if fijo:
        px = fijo
        r = prueba(px)
    else:
        lo, hi = float(pxmin), float(max(pxmax, pxmin))

        def cabe(q):
            return max(q[3]) <= maxw * 1.001 and q[5] <= maxh and len(q[2]) <= nmax
        r = prueba(hi); px = hi
        if not cabe(r):
            for _ in range(9):
                md = (lo + hi) / 2
                q = prueba(md)
                if cabe(q):
                    lo = md
                else:
                    hi = md
            px = lo; r = prueba(lo)

        def nota(q, p):                                        # tamaño × qué tan parejos quedan los renglones
            an = q[3]
            par = sum(an) / (len(an) * max(an))
            solos = sum((1 if len(q[0][a]["txt"]) > 3 else 3) for (a, b) in q[2] if b - a == 1) / len(q[2]) if len(q[0]) > 2 else 0
            return p * (.62 + .38 * par) * max(.4, 1 - .16 * solos)
        if len(tk) > 2 and not any(t[2] for t in tk):
            mej = nota(r, px)
            for j in range(1, 11):
                p2 = px * (1 - .036 * j)
                if p2 < pxmin:
                    break
                q = prueba(p2)
                if cabe(q) and nota(q, p2) > mej * 1.01:
                    mej, r, pm = nota(q, p2), q, p2
                    px_ = p2
            if "px_" in locals():
                px = px_
    ps, esp, ls, anc, ys, h = r
    w = max(anc)
    for li, ((a, b), an, y) in enumerate(zip(ls, anc, ys)):
        x = 0 if alinea == "l" else (w - an) / 2 if alinea == "c" else w - an
        for q in range(a, b):
            ps[q].update(x=x + ps[q]["izq"], y=y, li=li)
            x += ps[q]["adv"] + esp
    b = Bloque(ps, w, h, est, px, ls)
    if len(_MQ) > 400:
        _MQ.clear()
    _MQ[k] = b
    return b


def _solo_mayus(ps):
    return all(p["txt"].upper() == p["txt"] for p in ps)


# ============================================================================= texto: dibujar con la entrada de la piel
def _rng(*a):
    return np.random.default_rng([abs(int(x)) % (2 ** 31) for x in a])


def _e(x, n):
    """progreso 0..1 en n cuadros a partir del cuadro x (x = 0 es el primer cuadro visible)."""
    return PE.clamp((x + 1) / float(max(n, 1)))


def _entra(f, p, X, Y, col, lf, tipo, seed, u, P, a=1.0):
    """Dibuja la palabra p (dict de maqueta) con su línea base en (X, Y). lf = cuadros desde que le toca entrar."""
    if lf < 0:
        return False
    sp = p["sp"]; m = sp["m"]; x, y = X + sp["x0"], Y - sp["bl"]
    h = max(sp["h"], 4)
    if tipo == "corte":
        pinta(f, m, x, y, col, a)
    elif tipo == "sube":
        e = PE.EASE["out_expo"](_e(lf, 13))
        if e < .999:
            pinta(f, m, x, y + (1 - e) * (h * 1.08 + 4), col, a, clip=(0, y - 2, f.shape[1], Y + max(h * .26, 3)))
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "desenfoque":
        e = PE.EASE["out"](_e(lf, 9))
        if e < .995:
            sg = (1 - e) * h * .22 + .3
            pd = int(sg * 3) + 1
            mm = cv2.GaussianBlur(cv2.copyMakeBorder(m, pd, pd, pd, pd, cv2.BORDER_CONSTANT), (0, 0), sg)
            pinta(f, mm, x - pd, y - pd + (1 - e) * h * .12, col, a * min(1, e * 1.25))
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "maquina":
        n = min(len(sp["cx"]), int(lf / .9) + 1)
        pinta(f, m[:, :sp["cx"][n - 1]], x, y, col, a)
        if n < len(sp["cx"]):
            cx = x + sp["cx"][n - 1] + h * .08
            rect(f, cx, Y - h * .95, cx + max(2, h * .07), Y + h * .1, P["acento"])
    elif tipo == "sello":
        e = PE.EASE["out"](_e(lf, 4))
        r = _rng(seed, 3).uniform(-3, 3)
        pinta(f, m, x, y, col, a * min(1, .35 + e), esc=PE.lerp(1.55, 1, e), rot=r * (1 - e))
    elif tipo == "escala":
        e = PE.EASE["out_expo"](_e(lf, 12))
        pinta(f, m, x, y, col, a * min(1, e * 1.4), esc=PE.lerp(.72, 1, e))
    elif tipo == "zoom":
        e = PE.EASE["out_expo"](_e(lf, 14))
        pinta(f, m, x, y, col, a * min(1, e * 1.2), esc=PE.lerp(.12, 1, e))
    elif tipo == "parpadeo":
        pat = [1, 0, 2, 0, 2, 1, 0]
        if lf < len(pat):
            if pat[lf]:
                pinta(f, m, x, y, "#ffffff" if pat[lf] == 2 else col, a)
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "tinta":
        e = _e(lf, 14)
        if e < 1:
            n = _fbm(m.shape[1], m.shape[0], max(h * .3, 4), seed % 997, 4)
            g = np.clip((e * 1.35 - n) * 9, 0, 1)
            pinta(f, cv2.multiply(m, (g * 255).astype(np.uint8), scale=1 / 255), x, y, col, a)
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "trazo":
        e = PE.EASE["inout"](_e(lf, 6 + len(sp["cx"]) * 1.3))
        if e < 1:
            w = m.shape[1]
            g = np.clip((e * (w + h * .5) - np.arange(w)) / max(h * .22, 1), 0, 1)
            pinta(f, (m * g[None]).astype(np.uint8), x, y, col, a)
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "falla":
        if lf < 6:
            r = _rng(seed, lf)
            nb = 7; hh = m.shape[0]
            mm = np.zeros_like(m)
            for b in range(nb):
                y0, y1 = hh * b // nb, hh * (b + 1) // nb
                d = int(r.normal(0, h * .3 * (1 - lf / 6)))
                if r.random() > .12:
                    mm[y0:y1] = np.roll(m[y0:y1], d, 1)
            pinta(f, mm, x + r.normal(0, h * .04), y, col, a)
            if lf < 3:
                pinta(f, mm, x + h * .05, y, P["acento"], a * .5)
        else:
            pinta(f, m, x, y, col, a)
    elif tipo == "ventanas":
        if lf < 9:
            r = _rng(seed, 11)
            mm = np.zeros_like(m); hh, ww = m.shape
            for b in range(int((lf + 1) * 1.6)):
                a0, b0 = r.random() * .9, r.random() * .7
                a1, b1 = a0 + r.uniform(.12, .5), b0 + r.uniform(.25, .7)
                mm[int(b0 * hh):int(b1 * hh), int(a0 * ww):int(a1 * ww)] = m[int(b0 * hh):int(b1 * hh), int(a0 * ww):int(a1 * ww)]
            pinta(f, mm, x, y, col, a)
        else:
            pinta(f, m, x, y, col, a)
    else:
        raise SystemExit(f"entrada desconocida en la piel: {tipo}")
    return True


_CICLO = ["Inter@800", "PermanentMarker-Regular", "bf/PixelifySans-var@wght=700", "pv/AlfaSlabOne-Regular", "InstrumentSerif-Italic", "CoveredByYourGrace",
          "pv/Righteous-Regular", "Bodoni@wght=900", "vo/VT323-Regular", "fa/Chango-Regular", "ce/Anton-Regular", "mg/unifrakturcook_UnifrakturCook-Bold"]


def texto(f, B, x, y, lf, P, golpes=None, cada=2.0, col=None, col_enf=None, a=1.0, entra=None, seed=0, i=0, sin_enf=False):
    """Dibuja un Bloque con su esquina superior izquierda en (x, y). lf = cuadros desde que empieza el bloque.
    golpes: cuadro de entrada de cada palabra (relativo); si no, una cada `cada` cuadros. Devuelve el cuadro en que termina de entrar."""
    if B.n == 0:
        return 0
    H, W = f.shape[:2]
    u = min(W, H)
    E = {} if sin_enf else P["enfasis"]
    te = E.get("tipo", "color") if not sin_enf else None
    col = col or (P.get("tinta_apoyo", P["tinta"]) if B.est.get("rol") == "apoyo" else P["tinta"]); ce = col_enf or E.get("color", P["acento"])
    tipo = entra or P["entra"]
    G = [golpes[min(j, len(golpes) - 1)] if golpes else j * cada for j in range(B.n)]
    # grupos de énfasis seguidos en el mismo renglón (para subrayar o encerrar de corrido)
    grupos = []
    for j, p in enumerate(B.ps):
        if p["enf"] and te:
            if grupos and grupos[-1][-1] == j - 1 and B.ps[j - 1]["li"] == p["li"]:
                grupos[-1].append(j)
            else:
                grupos.append([j])

    def zona(g):
        a0, b0 = B.ps[g[0]], B.ps[g[-1]]
        mx = max(q["sp"]["h"] + q["sp"]["y0"] for q in (B.ps[k] for k in g))
        alt = max(-B.ps[k]["sp"]["y0"] for k in g)
        return x + a0["x"] + a0["sp"]["x0"] + 3, y + a0["y"] - alt, x + b0["x"] + b0["sp"]["x0"] + b0["sp"]["m"].shape[1] - 3, y + a0["y"] + max(mx, 0)

    for n, g in enumerate(grupos):                                   # lo que va debajo de la palabra
        l2 = lf - G[g[0]]
        if l2 < 0:
            continue
        x0, y0, x1, y1 = zona(g)
        h = y1 - y0
        if te in ("marcador", "caja"):
            e = PE.EASE["out"](_e(l2, 7 if te == "marcador" else 5))
            mx_ = h * (.12 if te == "marcador" else .24); my = h * (.02 if te == "marcador" else .2)
            if te == "marcador":
                m = np.zeros((int(h * 1.02) + 4, int((x1 - x0) + 2 * mx_) + 4), np.uint8)
                nz = _ruido(m.shape[1], m.shape[0], max(h * .09, 2), 5 + n)
                yy = np.arange(m.shape[0])[:, None] / m.shape[0]
                m[:] = (np.clip(np.minimum(yy - .06 - nz * .05, .97 - nz * .06 - yy) * 40, 0, 1) * 255).astype(np.uint8)
                m[:, int(m.shape[1] * e):] = 0
                pinta(f, m, x0 - mx_, y0 - my, ce, a * .95)
            else:
                rect(f, x0 - mx_, y0 - my, x0 - mx_ + (x1 - x0 + 2 * mx_) * e, y1 + my, ce, a, radio=E.get("radio", 0) * h)
        elif te == "resplandor":
            fl = 1 + .06 * math.sin(i * .9 + n)
            for k in g:
                p = B.ps[k]
                e = min(1, _e(lf - G[k], 5)) if lf >= G[k] else 0
                suma_luz(f, p["sp"]["m"], x + p["x"] + p["sp"]["x0"], y + p["y"] - p["sp"]["bl"], ce, max(h * .36, 3), a * .5 * e * fl)
                suma_luz(f, p["sp"]["m"], x + p["x"] + p["sp"]["x0"], y + p["y"] - p["sp"]["bl"], ce, max(h * .10, 1.2), a * .24 * e * fl)
    for j, p in enumerate(B.ps):
        l2 = int(lf - G[j])
        c = col
        q = p
        if p["enf"] and te:
            if te in ("caja",):
                c = E.get("tinta") or ("#0a0a0b" if _luz(ce) > .55 else "#ffffff")
            elif te == "marcador":
                c = E.get("tinta") or col
            elif te == "fractal":
                c = _psico(W, H, i + j * 7, E.get("luces")) if l2 >= 0 else col
            elif te == "ciclo" and l2 >= 0:
                v = l2 // 2
                if v < E.get("vueltas", 14):
                    ff = _CICLO[(v * 5 + j) % len(_CICLO)]
                    sp = _palabra(p["txt"], ff, p["px"], 0)
                    k = min(1.15, p["sp"]["adv"] / max(sp["adv"], 1))
                    if abs(k - 1) > .03:
                        sp = _palabra(p["txt"], ff, p["px"] * k, 0)
                    q = dict(p, sp=sp)
                c = E.get("color", col)
            elif te in ("subrayado", "circulo", "tachado", "tamano"):
                c = E.get("color", col)
            elif te == "resplandor":
                c = _mezcla(ce, "#ffffff", .16)
            else:
                c = ce
        tj = "corte" if q is not p else (E.get("entra") if p["enf"] and E.get("entra") else tipo)
        if P.get("halo"):
            e = min(1, _e(l2, 6)) if l2 >= 0 else 0
            suma_luz(f, q["sp"]["m"], x + p["x"] + q["sp"]["x0"], y + p["y"] - q["sp"]["bl"], c if not isinstance(c, np.ndarray) else col, max(p["sp"]["h"] * .2, 2), a * P["halo"] * e)
        if P.get("sombra"):
            if l2 >= 0:
                sm = max(p["sp"]["h"] * .10, 1.5); pd = int(sm * 3)
                ms = _guarda_m(q["sp"], sm, pd)
                pinta(f, ms, x + p["x"] + q["sp"]["x0"] - pd, y + p["y"] - q["sp"]["bl"] - pd + sm * .5, "#000000", a * P["sombra"] * min(1, _e(l2, 6)))
        if P.get("contorno") and p["est"].get("rol") == "titular" and l2 >= 0:
            g_ = max(2, int(p["sp"]["h"] * .10))
            mo = cv2.dilate(cv2.copyMakeBorder(q["sp"]["m"], g_, g_, g_, g_, cv2.BORDER_CONSTANT), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g_ + 1, 2 * g_ + 1)))
            pc = dict(q, sp=dict(q["sp"], m=mo, bl=q["sp"]["bl"] + g_, x0=q["sp"]["x0"] - g_, cx=[cx + g_ for cx in q["sp"]["cx"]]))
            _entra(f, pc, x + p["x"] + g_ * .55, y + p["y"] + g_ * .7, P["contorno"], l2, tj, seed + j * 13, u, P, a)
            _entra(f, pc, x + p["x"], y + p["y"], P["contorno"], l2, tj, seed + j * 13, u, P, a)
        _entra(f, q, x + p["x"], y + p["y"], c, l2, tj, seed + j * 13, u, P, a)
    for n, g in enumerate(grupos):                                   # lo que va encima
        l2 = lf - G[g[-1]] - 4
        if l2 < 0 or te not in ("subrayado", "circulo", "tachado"):
            continue
        x0, y0, x1, y1 = zona(g); h = y1 - y0; w = x1 - x0
        gr = max(2.0, h * E.get("grosor", .07))
        sd = 70 + n + (i // (P["paso"] * 2) % 3 if P["paso"] > 1 else 0)
        cs = E.get("trazo", P["acento"])
        if te == "subrayado":
            e = PE.EASE["out"](_e(l2, 8))
            yb = y1 + h * .14
            trazo(f, [(x0 - h * .05, yb + h * .03), (x0 + w * .35, yb - h * .03), (x0 + w * .7, yb + h * .02), (x1 + h * .08, yb - h * .05)], cs, gr, e, sd, a, E.get("seco", 0))
        elif te == "circulo":
            e = PE.EASE["inout"](_e(l2, 12))
            an = np.linspace(-2.5, 2 * math.pi - 2.2, 60)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            rr = 1 + .05 * np.sin(an * 1.5 + 1) + np.linspace(0, .07, 60)
            trazo(f, np.stack([cx + np.cos(an) * (w * .5 + h * .42) * rr, cy + np.sin(an) * h * .82 * rr], 1), cs, gr, e, sd, a, E.get("seco", 0))
        else:
            e = PE.EASE["out"](_e(l2, 6))
            trazo(f, [(x0 - h * .1, (y0 + y1) / 2 + h * .06), (x1 + h * .1, (y0 + y1) / 2 - h * .06)], cs, gr * 1.2, e, sd, a, E.get("seco", 0))
    return G[-1] + 12


_SM = {}


def _guarda_m(sp, sm, pd):
    k = (id(sp), round(sm, 1))
    if k not in _SM:
        if len(_SM) > 300:
            _SM.clear()
        _SM[k] = (cv2.GaussianBlur(cv2.copyMakeBorder(sp["m"], pd, pd, pd, pd, cv2.BORDER_CONSTANT), (0, 0), sm), sp)
    return _SM[k][0]


# ============================================================================= adorno y contexto
class _Esc:
    """Contexto de una escena: medidas, piel y ayudas de tiempo."""
    def __init__(self, R, s, i, k):
        self.R, self.s, self.k = R, s, k
        self.W, self.H, self.dur = R.W, R.H, s["dur"]
        self.P = _piel_de(s, R)
        self.i0 = i
        ps = max(1, self.P["paso"])
        self.i = i // ps * ps if ps > 1 else i
        self.u = min(self.W, self.H); self.fmt = PE.fmt(self.W, self.H); self.v = self.fmt == "v"
        a = PE.area_segura(self.W, self.H)
        self.x0, self.y0, self.x1, self.y1 = a[0] * self.W, a[1] * self.H, a[2] * self.W, a[3] * self.H
        self.cx, self.cy = self.W / 2, self.H * .465 if self.v else self.H / 2
        self.seg = R.fps / 24.0                                # los tiempos se escriben a 24 cuadros/s
        self.al = s.get("alinea", self.P["alinea"])
        self.f = fondo(self.P, self.W, self.H, self.i, self.dur, R, s)
        self.G = s.get("golpes")
        _adorno(self)
        self.seed = PE.hash_estable(json.dumps(s.get("texto") or s.get("titulo") or s["scene"])) % 9973

    def est(self, rol, **k):
        return dict(self.P[rol], rol=rol, **k)

    def lf(self, t):
        """cuadros (a 24) desde el instante t (en cuadros a 24)."""
        return self.i / self.seg - t

    @property
    def D(self):
        return self.dur / self.seg

    def fin(self):
        """Adorno, respiración y salida."""
        f = self.f
        r = self.s.get("respira", self.P.get("respira", .018))
        if r and self.P["paso"] == 1:
            z = 1 + r * self.i0 / max(self.dur, 1)
            M = np.float32([[z, 0, (1 - z) * self.W / 2], [0, z, (1 - z) * self.H / 2]])
            f = cv2.warpAffine(f, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        if self.s.get("acabado"):                              # la pieza se acaba sola (el plano lleva "clean": true)
            f = _acaba(self.R, self.P, f, self.i0)
        return f


def _acaba(R, P, f, g):
    if not hasattr(R, "_acab"):
        R._acab = {}
    k = json.dumps(P["finish"], sort_keys=True)
    if k not in R._acab:
        while len(R._acab) >= 3:
            R._acab.pop(next(iter(R._acab)))
        R._acab[k] = PE.Finish(R.W, R.H, P["finish"])
    return R._acab[k].apply(np.ascontiguousarray(f), g)


def _adorno(E):
    f, P, W, H, u, i = E.f, E.P, E.W, E.H, E.u, E.i
    A = E.s.get("adorno", P.get("adorno"))
    if not A or A == "ninguno":
        return f
    A = A if isinstance(A, dict) else {"tipo": A}
    ty, c = A["tipo"], A.get("color", P["apagado"])
    m = u * .045
    y_ab = H - m if not E.v else H * .9
    y_ar = m if not E.v else H * .065
    if ty == "hud":
        L, g = u * .04, max(1, u * .0022)
        for sx, sy, x, y in ((1, 1, m, y_ar), (-1, 1, W - m, y_ar), (1, -1, m, y_ab), (-1, -1, W - m, y_ab)):
            linea(f, x, y, x + sx * L, y, c, g); linea(f, x, y, x, y + sy * L, c, g)
        t = i / E.R.fps
        et = _palabra(f"{int(t // 60):02d}:{int(t % 60):02d}:{int(t * 24 % 24):02d}", P["etiqueta"]["fuente"], u * .02, .04)
        pinta(f, et["m"], W - m - L * .35 - et["adv"], y_ar + L * .45, c)
        if (i // 12) % 2 == 0:
            cv2.circle(f, (int(m + L * .55), int(y_ar + L * .62)), max(2, int(u * .006)), _col(P["acento"]), -1, cv2.LINE_AA)
        et = _palabra(A.get("texto", "REC"), P["etiqueta"]["fuente"], u * .02, .04)
        pinta(f, et["m"], m + L * .85, y_ar + L * .45, c)
    elif ty == "marco":
        g = max(1, u * A.get("grosor", .002))
        rx0, ry0, rx1, ry1 = m * .8, (m * .8 if not E.v else H * .04), W - m * .8, (H - m * .8 if not E.v else H * .93)
        for a, b, c_, d in ((rx0, ry0, rx1, ry0), (rx1, ry0, rx1, ry1), (rx1, ry1, rx0, ry1), (rx0, ry1, rx0, ry0)):
            linea(f, a, b, c_, d, c, g)
    elif ty == "esquinas":
        ts = A.get("textos", ["", "", "", ""])
        for j, t in enumerate(ts[:4]):
            if t:
                et = _palabra(t, P["etiqueta"]["fuente"], u * .021, .02)
                pinta(f, et["m"], m if j % 2 == 0 else W - m - et["adv"], y_ar if j < 2 else y_ab - u * .02, c)
    elif ty == "columnas":
        g = max(1, u * .0016)
        for x in (W * .5,) if E.v else (W / 3, W * 2 / 3):
            linea(f, x, 0, x, H, c, g, .6)
    elif ty == "franjas":                                    # barras de cine
        h = int(H * A.get("alto", .09)) if not E.v else 0
        if h:
            f[:h] = 0; f[H - h:] = 0
    elif ty == "registro":                                   # cruces de registro de imprenta
        for x, y in ((m, y_ar), (W - m, y_ar), (m, y_ab), (W - m, y_ab)):
            q = u * .013
            linea(f, x - q, y, x + q, y, c, 1.6); linea(f, x, y - q, x, y + q, c, 1.6)
            cv2.circle(f, (int(x), int(y)), int(q * .62), _col(c), max(1, int(u * .0014)), cv2.LINE_AA)
    return f


def _etiqueta(E, t, x, y, lf, al="l", col=None, px=None, a=1.0):
    """Renglón chico (fuente, categoría). Devuelve su alto."""
    if not t:
        return 0
    px = px or max(E.u * (.030 if not E.v else .038), 15)
    B = maqueta(t, E.P, E.est("etiqueta"), (E.x1 - E.x0), px * 3, px, 8, 2, al)
    if lf >= 0:
        xx = x if al == "l" else x - B.w / 2 if al == "c" else x - B.w
        texto(E.f, B, xx, y, 99, E.P, col=col or E.P["apagado"], a=a * PE.clamp((lf + 1) / 6), entra="corte", sin_enf=True, i=E.i)
    return B.h


def _num(v, dec=0, miles=True):
    s = f"{abs(v):,.{dec}f}" if miles else f"{abs(v):.{dec}f}"
    return ("-" if v < 0 else "") + s


def _cifra(E, s, px, lf, n, col, maxw=None):
    """Número que cuenta sin bailar: cada dígito ocupa la casilla que tendrá en el número final.
    -> ([(máscara, x, dy)], ancho, alto de mayúscula, px)."""
    est = E.P["cifra"]
    v, v0, dec = float(s.get("valor", 0)), float(s.get("desde", 0)), int(s.get("decimales", 0))
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / max(n, 1)))
    txt = _num(PE.lerp(v0, v, e) if e < .9995 else v, dec, s.get("miles", True))
    fin = _num(v, dec, s.get("miles", True))
    f_, tr = est["fuente"], est.get("tracking", 0)
    suf, pre = str(s.get("sufijo") or ""), str(s.get("prefijo") or "")
    k = s.get("sufijo_escala", .46 if len(suf.strip()) > 1 else .6)
    while True:
        gs = px * (.13 if suf.startswith(" ") else .04)
        qs, qp = _palabra(suf.strip(), f_, px * k) if suf.strip() else None, _palabra(pre.strip(), f_, px * k) if pre.strip() else None
        pos, x = [], 0.0
        for j, c in enumerate(fin):
            if j:
                x += (_kern(f_, fin[j - 1], c) * (0 if fin[j - 1].isdigit() and c.isdigit() else 1) + tr) * px
            an = _palabra(c, f_, px)["adv"]
            pos.append((x, an)); x += an
        wn = x
        tot = wn + (qs["adv"] + gs if qs else 0) + (qp["adv"] + px * .04 if qp else 0)
        if not maxw or tot <= maxw or px < 20:
            break
        px *= maxw / tot * .995
    cap = _alto_caja(f_, px)
    out, x = [], 0.0
    if qp:
        out.append((qp, x, -cap + _alto_caja(f_, px * k))); x += qp["adv"] + px * .04
    extra = 0.0
    for j in range(len(txt)):                                  # de derecha a izquierda: el sufijo no se mueve
        c = txt[len(txt) - 1 - j]
        q = _palabra(c, f_, px)
        if j < len(pos):
            px0, an = pos[len(pos) - 1 - j]
        else:
            extra += q["adv"] + tr * px; px0, an = -extra, q["adv"]
        out.append((q, x + px0 + (an - q["adv"]) / 2, 0.0))
    ini = 1 if qp else 0
    out[ini:] = out[ini:][::-1]
    if qs:
        out.append((qs, x + wn + gs, (-cap + _alto_caja(f_, px * k)) if s.get("sufijo_arriba", True) else 0.0))
    return out, tot, cap, px


def _pinta_cifra(E, out, x, yb, col, lf, a=1.0, col_suf=None, n_suf=0):
    """yb = línea base."""
    P = E.P
    tipo = P["entra"]
    n = len(out)
    for j, (q, dx, dy) in enumerate(out):
        c = col_suf if (col_suf and j >= n - n_suf) else col
        X, Y = x + dx + q["x0"], yb + dy - q["bl"]
        h = max(q["h"], 4)
        if P.get("halo") or P["enfasis"]["tipo"] == "resplandor":
            suma_luz(E.f, q["m"], X, Y, c, max(h * .16, 3), a * (P.get("halo") or .4) * PE.clamp((lf + 1) / 8))
        if P.get("contorno"):
            g_ = max(2, int(h * .05))
            mo = cv2.dilate(cv2.copyMakeBorder(q["m"], g_, g_, g_, g_, cv2.BORDER_CONSTANT), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g_ + 1, 2 * g_ + 1)))
            pinta(E.f, mo, X - g_ + g_ * .7, Y - g_ + g_ * .8, P["contorno"], a); pinta(E.f, mo, X - g_, Y - g_, P["contorno"], a)
        if P.get("sombra"):
            sm = max(h * .05, 1.5); pd = int(sm * 3)
            pinta(E.f, _guarda_m(q, sm, pd), X - pd, Y - pd + sm * .5, "#000000", a * P["sombra"] * PE.clamp((lf + 1) / 6))
        if tipo in ("sube",):
            e = PE.EASE["out_expo"](PE.clamp((lf + 1 - min(j, 5) * .8) / 13))
            if e > 0:
                pinta(E.f, q["m"], X, Y + (1 - e) * (h * 1.08), c, a, clip=(0, Y - 2, E.W, yb + h * .12))
        elif tipo in ("corte", "maquina", "ventanas", "falla", "parpadeo"):
            _entra(E.f, dict(sp=q), x + dx, yb + dy, c, int(lf), tipo if tipo != "maquina" else "corte", E.seed + j, E.u, P, a)
        else:
            e = PE.EASE["out"](PE.clamp((lf + 1) / 8))
            pinta(E.f, q["m"], X, Y, c, a * e)


def _acento_texto(P):
    """El acento si se lee sobre el fondo de la piel; si no (amarillo sobre crema), la tinta."""
    a, b = _luz(P["acento"]) ** 2.2 + .05, _luz(P["fondo"].get("color", "#000000")) ** 2.2 + .05
    return P["acento"] if max(a, b) / min(a, b) >= 2.1 or P.get("contorno") else P["tinta"]


def _tinta_sobre(col):
    return "#0b0b0c" if _luz(col) > .5 else "#ffffff"


# ============================================================================= piezas de datos
def bl_dato(R, s, i, k):
    """Una cifra que manda. valor, desde, decimales, prefijo, sufijo, texto (*énfasis*), etiqueta, fuente,
    grafica: "barra" | "puntos" | "anillo" | null, de: 100 (total de la gráfica)."""
    E = _Esc(R, s, i, k); f, P, u = E.f, E.P, E.u
    g = s.get("grafica")
    n = min(E.D * .42, 30)
    frac = PE.clamp((float(s.get("valor", 0)) if "parte" not in s else float(s["parte"])) / float(s.get("de", 100)))
    cc = s.get("color", P.get("color_cifra", P["acento"]))
    lf = E.lf(1)
    if E.v:
        px = u * s.get("tam", {"puntos": .44, "anillo": .5}.get(g, .62))
        out, w, cap, px = _cifra(E, s, px, lf, n, cc, (E.x1 - E.x0) * (.98 if g != "anillo" else .56))
        th = u * (.42 if g != "puntos" else .26)
        Bt = maqueta(s.get("texto", ""), P, E.est("apoyo" if s.get("texto_chico") else "titular"), (E.x1 - E.x0) * .97, th, u * (.128 if g != "puntos" else .1), 20, 5, E.al)
        ra = max(cap * .5 + u * .15, w * .5 + u * .085) if g == "anillo" else 0
        lado = u * .64                                          # cien puntos
        he = u * .088 if s.get("etiqueta") else 0
        hf = u * .09 if s.get("fuente") else 0
        alto = 2 * ra + u * .09 if g == "anillo" else cap + u * .075
        tot = he + alto + (u * .11 if g == "barra" else 0) + Bt.h + hf + (lado + u * .07 if g == "puntos" else 0)
        y = max(E.y0 * (.9 if g != "puntos" else .8), min(E.cy - tot / 2, E.y1 - tot))
        ax = E.x0 if E.al == "l" else E.cx
        if he:
            _etiqueta(E, s["etiqueta"], ax, y, lf, E.al); y += he
        if g == "anillo":
            _anillo(E, E.cx, y + ra, ra, frac, lf, n)
            _pinta_cifra(E, out, E.cx - w / 2, y + ra + cap / 2, cc, lf)
        else:
            _pinta_cifra(E, out, (E.x0 - out[0][0]["x0"] - 3) if E.al == "l" else E.cx - w / 2, y + cap, cc, lf)
        y += alto
        if g == "barra":
            _barra(E, E.x0, y, E.x1, u * .028, frac, lf, n); y += u * .11
        texto(f, Bt, E.x0 if E.al == "l" else E.cx - Bt.w / 2, y, E.lf(6), P, _g(E, 0), 1.6, seed=E.seed, i=E.i)
        y += Bt.h
        if hf:                                                  # con los puntos va pegada al texto: abajo la taparía la app
            _etiqueta(E, s["fuente"], ax, y + u * .05 if g == "puntos" else max(E.y1 - u * .035, y + u * .05), E.lf(10), E.al)
        if g == "puntos":
            _puntos(E, E.x0 if E.al == "l" else E.cx - lado / 2, y + hf + u * .07, lado, lado, frac, lf, n)
        return E.fin()
    # horizontal y cuadrado
    centro = E.al == "c" and g not in ("puntos", "anillo")
    hay = E.x1 - E.x0
    if centro:
        out, w, cap, px = _cifra(E, s, u * s.get("tam", .56), lf, n, cc, hay * .9)
        Bt = maqueta(s.get("texto", ""), P, E.est("titular"), hay * .74, u * .2, u * .078, 18, 2, "c")
        hg = u * .07 if g == "barra" else 0
        tot = cap + u * .085 + Bt.h + hg
        y = (E.y0 + E.y1 - (u * .07 if s.get("fuente") else 0)) / 2 - tot / 2
        if g == "anillo":
            _anillo(E, E.cx, y + cap / 2, max(cap * .5 + u * .1, w * .5 + u * .07), frac, lf, n)
        if s.get("etiqueta"):
            _etiqueta(E, s["etiqueta"], E.cx, max(E.y0, y - u * .075), lf, "c")
        _pinta_cifra(E, out, E.cx - w / 2, y + cap, cc, lf)
        y += cap + u * .085
        if g == "barra":
            _barra(E, E.cx - hay * .3, y - u * .02, E.cx + hay * .3, u * .016, frac, lf, n); y += hg
        texto(f, Bt, E.cx - Bt.w / 2, y, E.lf(6), P, _g(E, 0), 1.6, seed=E.seed, i=E.i)
    else:
        wn = hay * (.55 if s.get("texto") else 1) if g != "puntos" else hay * .5
        out, w, cap, px = _cifra(E, s, u * s.get("tam", .66), lf, n, cc, wn)
        xt = E.x0 + w + u * .09
        apila = g == "puntos" or w < hay * .3 and False
        if g == "puntos":
            lado = min(E.y1 - E.y0, hay * .4)
            _puntos(E, E.x1 - lado, E.cy - lado / 2, lado, lado, frac, lf, n)
            Bt = maqueta(s.get("texto", ""), P, E.est("titular"), hay * .5, u * .3, u * .085, 18, 4, "l")
            tot = cap + u * .075 + Bt.h
            y = E.cy - tot / 2
            _pinta_cifra(E, out, E.x0 - out[0][0]["x0"] - 3, y + cap, cc, lf)
            texto(f, Bt, E.x0, y + cap + u * .075, E.lf(6), P, _g(E, 0), 1.6, seed=E.seed, i=E.i)
        elif g == "anillo":
            ra = u * .33
            out, w, cap, px = _cifra(E, s, u * .4, lf, n, cc, ra * 1.45)
            ax = E.x0 + ra + u * .03
            _anillo(E, ax, E.cy, ra, frac, lf, n)
            _pinta_cifra(E, out, ax - w / 2, E.cy + cap / 2, cc, lf)
            xt = ax + ra + u * .13
            Bt = maqueta(s.get("texto", ""), P, E.est("titular"), E.x1 - xt, u * .6, u * .13, 18, 4, "l")
            texto(f, Bt, xt, E.cy - Bt.h / 2, E.lf(6), P, _g(E, 0), 1.6, seed=E.seed, i=E.i)
        else:
            Bt = maqueta(s.get("texto", ""), P, E.est("titular"), E.x1 - xt, max(cap, u * .3), u * .092, 18, 5, "l")
            yb = E.cy + cap / 2 - (u * .03 if g else 0)
            _pinta_cifra(E, out, E.x0 - out[0][0]["x0"] - 3, yb, cc, lf)
            ult = Bt.ps[-1]["y"] if Bt.ps else 0
            texto(f, Bt, xt, yb - ult, E.lf(6), P, _g(E, 0), 1.6, seed=E.seed, i=E.i)      # la última línea comparte base con la cifra
            if g == "barra":
                _barra(E, E.x0, yb + u * .085, E.x1, u * .016, frac, lf, n)
        if s.get("etiqueta"):
            _etiqueta(E, s["etiqueta"], E.x0, E.y0 + u * .02, lf)
    _etiqueta(E, s.get("fuente"), E.x0 if not centro else E.cx, E.y1 - u * .03, E.lf(10), "l" if not centro else "c")
    return E.fin()


def _g(E, j):
    """golpes por palabra de la sección j, si los dieron: "golpes": [[...], [...]] o [...] para la primera."""
    G = E.G
    if not G:
        return None
    if isinstance(G[0], (list, tuple)):
        return G[j] if j < len(G) else None
    return G if j == 0 else None


def _pista(P):
    if P.get("pista"):
        return P["pista"]
    return _mezcla(P["fondo"].get("color", "#000000"), P["tinta"], .16)


def _barra(E, x0, y, x1, h, frac, lf, n):
    P = E.P
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / n))
    a = PE.EASE["out"](PE.clamp((lf + 1) / 10))
    mano = P["paso"] > 1
    if mano:
        sd = E.i // (P["paso"] * 2) % 3
        trazo(E.f, [(x0, y + h / 2), (x1, y + h / 2)], _pista(P), max(3, h * .35), a, 4 + sd)
        trazo(E.f, [(x0, y + h / 2), (x0 + (x1 - x0) * frac, y + h / 2)], P["acento"], h * 1.1, e, 9 + sd, 1, P["enfasis"].get("seco", 0))
        return
    rect(E.f, x0, y, x0 + (x1 - x0) * a, y + h, _pista(P), radio=h / 2 if P["marco"] == "redondo" else 0)
    rect(E.f, x0, y, x0 + (x1 - x0) * frac * e, y + h, P["acento"], radio=h / 2 if P["marco"] == "redondo" else 0)


def _anillo(E, cx, cy, r, frac, lf, n):
    P = E.P; g = max(3, E.u * .022)
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / n))
    lay = np.zeros((int(2 * (r + g) + 6),) * 2, np.uint8); c = lay.shape[0] / 2
    cv2.ellipse(lay, (int(c * 16), int(c * 16)), (int(r * 16), int(r * 16)), 0, -90, 270, 255, int(g), cv2.LINE_AA, 4)
    pinta(E.f, lay, cx - c, cy - c, _pista(P), PE.clamp((lf + 1) / 8))
    lay[:] = 0
    if frac * e > .003:
        cv2.ellipse(lay, (int(c * 16), int(c * 16)), (int(r * 16), int(r * 16)), 0, -90, -90 + 360 * frac * e, 255, int(g), cv2.LINE_AA, 4)
        pinta(E.f, lay, cx - c, cy - c, P["acento"])


def _puntos(E, x, y, w, h, frac, lf, n):
    """100 marcas (10 × 10): cuántas de cada cien. En vertical se ajusta a lo que quepa."""
    P = E.P
    cols, rows = (10, 10) if h > w * .75 else (20, 5)
    pz = min(w / cols, h / rows); r = pz * .34
    enc = int(round(frac * 100))
    f = E.f
    for j in range(100):
        c_, r_ = j % cols, j // cols
        X, Y = x + (c_ + .5) * pz, y + (r_ + .5) * pz
        t0 = (c_ + r_) * .45
        a = PE.EASE["out"](PE.clamp((lf - t0 + 1) / 6))
        if a <= 0:
            continue
        on = j < enc
        t1 = 8 + j * (n / 100.0)
        b = PE.clamp((lf - t1 + 1) / 4) if on else 0
        rr = r * a * (1 + .5 * math.sin(math.pi * b) if on else 1)
        col = _mezcla(_pista(P), P["acento"], b)
        if P["marco"] in ("linea", "bisel"):
            rect(f, X - rr, Y - rr, X + rr, Y + rr, col)
        else:
            cv2.circle(f, (int(X * 16), int(Y * 16)), int(rr * 16), _col(col), -1, cv2.LINE_AA, 4)


def bl_comparacion(R, s, i, k):
    """Dos cosas frente a frente. a, b: {"valor", "prefijo", "sufijo", "decimales", "texto"}; modo "mitades" | "barras"; titulo; fuente."""
    E = _Esc(R, s, i, k); P, u, W, H = E.P, E.u, E.W, E.H
    A, B = s["a"], s["b"]
    n = min(E.D * .4, 26)
    if s.get("modo", "mitades") == "barras":
        return _barras_h(E, [dict(A), dict(B, clave=True)], s.get("titulo"), s.get("fuente"), n)
    f = E.f
    ca = P["acento"]; ti = _tinta_sobre(ca)
    corte = E.D * s.get("cuando", .38)
    e = PE.EASE["inout"](PE.clamp((E.lf(corte) + 1) / 11))
    base = f.copy()
    # lado B: el color de acento barre su mitad
    if e > 0:
        if E.v:
            yb = H - (H / 2) * e
            f[int(yb):] = _col(ca)
        else:
            xb = W - (W / 2) * e
            f[:, int(xb):] = _col(ca)
        if P["fondo"]["tipo"] == "papel":
            g = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY); g = cv2.convertScaleAbs(g, alpha=255 / max(float(g.mean()), 1) * .97)
            z = np.s_[int(yb):] if E.v else np.s_[:, int(xb):]
            f[z] = cv2.multiply(np.ascontiguousarray(f[z]), cv2.merge([np.ascontiguousarray(g[z])] * 3), scale=1 / 250)

    def lado(d, j, x0, y0, x1, y1, lf, col, cola):
        if lf < 0:
            return
        w, h = x1 - x0, y1 - y0
        est = E.est("titular")
        if "valor" in d:
            out, cw, cap, px = _cifra(E, d, min(u * .46, h * .52), lf, n, col, w)
        else:
            out, cw, cap = [], 0, 0
            est = E.est("titular")
        Bt = maqueta(d.get("texto", ""), P, dict(est, sin_enfasis=True), w, h * (.36 if out else .8), u * (.07 if out else .13), 16, 3 if out else 4, "c" if E.al == "c" else "l")
        gap = u * .065 if out else 0
        tot = cap + gap + Bt.h
        y = y0 + (h - tot) / 2
        c_ = E.al == "c"
        if out:
            _pinta_cifra(E, out, (x0 + x1) / 2 - cw / 2 if c_ else x0 - out[0][0]["x0"] - 3, y + cap, cola, lf)
        texto(E.f, Bt, (x0 + x1) / 2 - Bt.w / 2 if c_ else x0, y + cap + gap, lf - 4, P, None, 1.6, col=col, sin_enf=True, seed=E.seed + j, i=E.i)
    m = u * .075
    c_a = P["tinta"]
    if E.v:
        lado(A, 0, E.x0, E.y0 * .8, E.x1, H / 2 - m * .5, E.lf(1), c_a, c_a)
        lado(B, 1, E.x0, H / 2 + m * .5, E.x1, E.y1 + H * .06, E.lf(corte + 5), ti, ti)
    else:
        t = u * .1 if s.get("titulo") else 0
        lado(A, 0, E.x0, E.y0 + t, W / 2 - m, E.y1, E.lf(1), c_a, c_a)
        lado(B, 1, W / 2 + m, E.y0 + t, E.x1, E.y1, E.lf(corte + 5), ti, ti)
    if s.get("titulo") and not E.v:
        _etiqueta(E, s["titulo"], E.x0, E.y0, E.lf(1), "l", P["apagado"])
    if s.get("fuente"):
        _etiqueta(E, s["fuente"], E.x0, (E.y1 - u * .03) if not E.v else H / 2 - m * .75, E.lf(10))
    return E.fin()


def _barras_h(E, items, titulo, fuente, n):
    P, u, f = E.P, E.u, E.f
    mx = max(abs(float(d.get("valor", 0))) for d in items) or 1
    y0 = E.y0
    if titulo:
        Bt = maqueta(titulo, P, E.est("titular"), (E.x1 - E.x0) * (.96 if E.v else .8), u * (.3 if E.v else .2), u * (.13 if E.v else .085), 16, 3 if E.v else 2, "l")
        texto(f, Bt, E.x0, y0 + (u * .02), E.lf(1), P, _g(E, 0), 1.4, seed=E.seed, i=E.i)
        y0 += Bt.h + u * (.12 if E.v else .1)
    y1 = E.y1 - (u * .08 if fuente else 0)
    fila = min((y1 - y0) / len(items), u * (.4 if E.v else .27))
    if not E.v or not titulo:
        y0 += max(0, ((y1 - y0) - fila * len(items)) * (.35 if titulo else .5))
    clave = next((j for j, d in enumerate(items) if d.get("clave")), max(range(len(items)), key=lambda q: float(items[q].get("valor", 0))))
    for j, d in enumerate(items):
        t0 = (E.G[j] if E.G and not isinstance(E.G[0], (list, tuple)) and j < len(E.G) else 7 + j * 5)
        lf = E.lf(t0)
        if lf < 0:
            continue
        es = j == clave
        col = P["acento"] if es else (P.get("pista") or _mezcla(P["fondo"].get("color", "#000"), P["tinta"], .42))
        Y = y0 + j * fila
        px = u * (.056 if E.v else .042)
        Bl = maqueta(d.get("texto", ""), P, dict(E.est("apoyo"), sin_enfasis=True), (E.x1 - E.x0) * .72, px * 1.6, px, 12, 1, "l")
        texto(f, Bl, E.x0, Y, lf, P, None, 1.2, col=P.get("tinta_apoyo", P["tinta"]) if es else P["apagado"], sin_enf=True, seed=j, i=E.i)
        hb = fila * .36
        yb = Y + Bl.h + u * .028
        out, w, cap, _ = _cifra(E, d, hb * 1.15, lf, n, col)
        L = (E.x1 - E.x0 - w - u * .04) * abs(float(d.get("valor", 0))) / mx
        e = PE.EASE["out_expo"](PE.clamp((lf + 1) / n))
        if P["paso"] > 1:
            sd = E.i // (P["paso"] * 2) % 3
            m = np.zeros((int(hb) + 2, max(2, int(L * e) + 2)), np.uint8)
            nz = _ruido(m.shape[1], m.shape[0], max(hb * .12, 2), 5 + j * 3 + sd)
            yy = np.arange(m.shape[0])[:, None] / m.shape[0]; xx = np.arange(m.shape[1])[None] / max(m.shape[1], 1)
            m[:] = (np.clip(np.minimum(np.minimum(yy - nz * .09, .99 - nz * .1 - yy) * 30, (1 - xx) * m.shape[1] / (hb * .06) - nz * 2), 0, 1) * 255).astype(np.uint8)
            pinta(f, m, E.x0, yb, col)
        else:
            rect(f, E.x0, yb, E.x0 + max(L * e, 2), yb + hb, col, radio=hb * .22 if P["marco"] == "redondo" else 0)
        _pinta_cifra(E, out, E.x0 + L * e + u * .03, yb + hb / 2 + cap / 2, _acento_texto(P) if es else P["tinta"], lf)
    if fuente:
        _etiqueta(E, fuente, E.x0, E.y1 - u * .03, E.lf(10))
    return E.fin()


def bl_barras(R, s, i, k):
    """Barras horizontales. titulo, items: [{"texto", "valor", "sufijo", "clave": true}], fuente."""
    E = _Esc(R, s, i, k)
    return _barras_h(E, s["items"], s.get("titulo"), s.get("fuente"), min(E.D * .35, 26))


def bl_linea(R, s, i, k):
    """Línea de tiempo que la cámara recorre. hitos: [{"cuando": "1997", "texto": "..."}]; golpes: cuadro en que llega cada hito."""
    E = _Esc(R, s, i, k); P, u, f, W, H = E.P, E.u, E.f, E.W, E.H
    hs = s["hitos"]; n = len(hs)
    if E.G and not isinstance(E.G[0], (list, tuple)):
        T = [g / E.seg for g in E.G[:n]]
    else:
        T = [3 + j * (E.D * .86 / n) for j in range(n)]
    t = E.i / E.seg
    pos = 0.0
    for j in range(1, n):
        pos += PE.EASE["inout"](PE.clamp((t - T[j] + 9) / 14))
    if len(T) < n:
        T += [T[-1]] * (n - len(T))
    col_l = P.get("pista") or _mezcla(P["fondo"].get("color", "#000"), P["tinta"], .3)
    acti = max([j for j in range(n) if t >= T[j] - 2] or [0])
    paso = W * .5
    if E.v:
        q = [(maqueta(h["cuando"], P, dict(P["cifra"], rol="cifra", sin_enfasis=True), u * .78, u * .3, u * .25, 14, 1, "l").h,
              maqueta(h["texto"], P, E.est("apoyo"), E.x1 - E.x0 - u * .12, H * .14, u * .07, 14, 3, "l").h) for h in hs]
        paso = max([H * .24] + [a * .5 + u * .045 + b + u * .09 + c * .5 for (a, b), c in zip(q, [x[0] for x in q[1:]] + [q[-1][0]])])
    g = max(2, u * .004)
    if E.v:
        xl, y_ = E.x0 + u * .03, H * PE.lerp(.3, .46, pos / max(n - 1, 1))
        org = lambda j: y_ + (j - pos) * paso
        trazo_ = PE.clamp((t + 1) / 14)
        linea(f, xl, 0, xl, H * trazo_, col_l, g)
        linea(f, xl, 0, xl, org(min(pos, n - 1)), P["acento"], g * 1.6)
    else:
        yl, x_ = H * .60, W * PE.lerp(.12, .46, pos / max(n - 1, 1))
        org = lambda j: x_ + (j - pos) * paso
        linea(f, 0, yl, W * PE.EASE["out"](PE.clamp((t + 1) / 12)), yl, col_l, g)
        linea(f, 0, yl, org(min(pos, n - 1)), yl, P["acento"], g * 1.6)
        for q in range(-2, n * 6 + 6):                         # graduación
            x = org(q / 6)
            if 0 < x < W and q % 6:
                linea(f, x, yl, x, yl + u * .018, col_l, max(1, g * .5))
    for j, h in enumerate(hs):
        lf = E.lf(T[j] - 2)
        c = org(j)
        if (c < -W * .5 or c > W * 1.3) if not E.v else (c < -H * .25 or c > H * 1.1):
            continue
        viva = PE.clamp(1 - abs(j - pos) * 1.35)
        a = (.28 + .72 * viva) if lf >= 0 else 0
        r = u * .013 * (1 + .55 * viva)
        X, Y = (xl, c) if E.v else (c, yl)
        if lf >= 0:
            pu = PE.clamp((lf + 1) / 12)
            if pu < 1:
                cv2.circle(f, (int(X * 16), int(Y * 16)), int((r + u * .05 * PE.EASE["out"](pu)) * 16), _mezcla(P["fondo"].get("color", "#000"), P["acento"], 1 - pu), max(1, int(u * .003)), cv2.LINE_AA, 4)
            cv2.circle(f, (int(X * 16), int(Y * 16)), int(r * 16), _col(P["acento"]), -1, cv2.LINE_AA, 4)
        else:
            cv2.circle(f, (int(X * 16), int(Y * 16)), int(r * .8 * 16), _col(col_l), -1, cv2.LINE_AA, 4)
        if lf < 0:
            continue
        est = dict(P["cifra"], rol="cifra", sin_enfasis=True)
        if E.v:
            Ba = maqueta(h["cuando"], P, est, u * .78, u * .3, u * .25, 14, 1, "l")
            Bt = maqueta(h["texto"], P, E.est("apoyo"), E.x1 - E.x0 - u * .12, H * .14, u * .07, 14, 3, "l")
            X = xl + u * .085
            texto(f, Ba, X, Y - Ba.h * .5, lf, P, None, 1, col=P["tinta"] if viva < .5 else P.get("color_cifra", P["acento"]), a=a, sin_enf=True, seed=j, i=E.i)
            texto(f, Bt, X, Y + Ba.h * .5 + u * .045, lf - 3, P, None, 1.3, a=a, seed=j + 40, i=E.i)
        else:
            Ba = maqueta(h["cuando"], P, est, paso * .86, u * .34, u * .3, 14, 1, "l")
            Bt = maqueta(h["texto"], P, E.est("apoyo"), paso * .82, u * .2, u * .056, 14, 3, "l")
            texto(f, Ba, X, Y - u * .06 - Ba.h, lf, P, None, 1, col=P["tinta"] if viva < .5 else P.get("color_cifra", P["acento"]), a=a, sin_enf=True, seed=j, i=E.i)
            texto(f, Bt, X, Y + u * .065, lf - 3, P, None, 1.3, a=a, seed=j + 40, i=E.i)
    if s.get("titulo"):
        _etiqueta(E, s["titulo"], E.x0, E.y0 if not E.v else E.y0 * .72, E.lf(0))
    return E.fin()


# ============================================================================= piezas de voz
def bl_cita(R, s, i, k):
    """Frase con autor. texto (*énfasis*), autor, cargo, retrato: {"src", ...} opcional, comillas: true."""
    E = _Esc(R, s, i, k); P, u, f, W, H = E.P, E.u, E.f, E.W, E.H
    x0, x1, y0, y1 = E.x0, E.x1, E.y0, E.y1
    r = s.get("retrato")
    al = E.al
    if r:
        al = "l"
        e = PE.EASE["out_expo"](PE.clamp((E.lf(0) + 1) / 16))
        if E.v:
            hh = int(H * .46)
            im = R.plate(dict(r, cam=r.get("cam", {"s": [1.06, 1.12]})), E.i, E.dur, W=W, H=hh)
            im = PE.grade(im, r.get("look", P["toma"].get("look", "none")))
            m = np.clip((np.arange(hh)[::-1] / (hh * .38)), 0, 1)[:, None] * 255 * e
            _pega_im(f, im, 0, 0, np.repeat(m, W, 1).astype(np.uint8)); y0 = H * .47
        else:
            ww = int(W * .42)
            im = R.plate(dict(r, cam=r.get("cam", {"s": [1.06, 1.12]})), E.i, E.dur, W=ww, H=H)
            im = PE.grade(im, r.get("look", P["toma"].get("look", "none")))
            m = np.clip((np.arange(ww) / (ww * .34)), 0, 1)[None] * 255 * e
            _pega_im(f, im, W - ww, 0, np.repeat(m, H, 0).astype(np.uint8)); x1 = W * .62
    ha = u * .13 if s.get("autor") else 0
    com = s.get("comillas", True)
    hq = u * (.15 if E.v else .125) if com else 0
    nn = len(_tokens(s.get("texto", "")))
    pxm = u * (.15 if E.v else .125) * (1 if nn < 14 else .86)
    B = maqueta(s.get("texto", ""), P, E.est("titular"), (x1 - x0) * (1 if al == "l" else .92), y1 - y0 - ha - hq, pxm, 18, 9 if E.v else 5, al)
    tot = hq + B.h + ha
    y = (max(y0, E.cy - tot / 2) if E.v and not r else y0 + (y1 - y0 - tot) * .48)
    cx = (x0 + x1) / 2
    if com:
        q = _palabra("“", P.get("comilla", "PTSerif-Bold"), u * (.36 if E.v else .3))
        e = PE.EASE["out_expo"](PE.clamp((E.lf(0) + 1) / 12))
        pinta(f, q["m"], (x0 if al == "l" else cx - q["m"].shape[1] / 2) - (q["x0"] if al == "l" else 0) * 0, y + (1 - e) * u * .05, P["acento"], e)
        y += hq + (u * .02 if P["titular"].get("caja") == "alta" else 0)
    cada = PE.clamp(E.D * .5 / max(B.n, 1), 1.2, 5)
    xb = x0 if al == "l" else cx - B.w / 2
    fin = texto(f, B, xb, y, E.lf(4), P, _g(E, 0), cada, seed=E.seed, i=E.i)
    if s.get("autor"):
        la = E.lf(4 + min(fin, E.D * .6))
        ya = y + B.h + u * .075
        g = max(2, u * .004)
        e = PE.EASE["out_expo"](PE.clamp((la + 1) / 12))
        Ba = maqueta(s["autor"], P, dict(E.est("apoyo"), sin_enfasis=True), (x1 - x0) * .8, u * .06, u * (.048 if E.v else .04), 12, 1, "l")
        wl = u * .07
        tw = wl + u * .025 + Ba.w
        xa = x0 if al == "l" else cx - tw / 2
        if la >= 0:
            linea(f, xa, ya + Ba.h * .55, xa + wl * e, ya + Ba.h * .55, P["acento"], g)
            texto(f, Ba, xa + wl + u * .025, ya, la, P, None, 1.2, sin_enf=True, seed=3, i=E.i)
            _etiqueta(E, s.get("cargo"), xa + wl + u * .025, ya + Ba.h + u * .022, la - 4)
    return E.fin()


def _pega_im(f, im, x, y, m):
    h, w = im.shape[:2]
    r = f[y:y + h, x:x + w]
    m3 = cv2.merge([m, m, m])
    r[:] = cv2.add(cv2.multiply(r, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(im, m3, scale=1 / 255))


def bl_pregunta(R, s, i, k):
    """Pregunta a cuadro lleno. texto (*énfasis*); respuesta (opcional): cae de golpe con el color invertido en el cuadro `cuando`."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    res = s.get("respuesta")
    tr = (s["cuando"] / E.seg if "cuando" in s else E.D * .66) if res else 1e9
    mw, mh = (E.x1 - E.x0) * (.98 if E.al == "l" else .92), (E.y1 - E.y0) * (.8 if E.v else .86)
    if res and E.lf(tr) >= 0:
        ca = P["acento"]
        f[:] = _col(ca)
        ti = _tinta_sobre(ca)
        B = maqueta(res, P, dict(E.est("titular"), sin_enfasis=True), mw, mh * .7, u * .42, 20, 3, "c")
        lf = E.lf(tr)
        z = 1 + .12 * (1 - PE.EASE["out_expo"](PE.clamp((lf + 1) / 8)))
        texto(f, B, E.cx - B.w / 2, E.cy - B.h / 2, 99, P, col=ti, entra="corte", sin_enf=True, i=E.i)
        if z > 1.002:
            M = np.float32([[z, 0, (1 - z) * E.cx], [0, z, (1 - z) * E.cy]])
            E.f = cv2.warpAffine(f, M, (E.W, E.H), borderMode=cv2.BORDER_REPLICATE)
        return E.fin()
    B = maqueta(s.get("texto", ""), P, E.est("titular"), mw, mh, u * (.24 if E.v else .215), 20, 7 if E.v else 4, E.al)
    x = E.x0 if E.al == "l" else E.cx - B.w / 2
    cada = PE.clamp(min(tr, E.D) * .42 / max(B.n, 1), 1.2, 5)
    if s.get("etiqueta"):
        _etiqueta(E, s["etiqueta"], E.x0 if E.al == "l" else E.cx, E.cy - B.h / 2 - u * .09, E.lf(0), E.al)
    texto(f, B, x, E.cy - B.h / 2, E.lf(1), P, _g(E, 0), cada, seed=E.seed, i=E.i)
    return E.fin()


def bl_definicion(R, s, i, k):
    """Entrada de diccionario. palabra, clase ("sustantivo"), texto (*énfasis*), nota."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    w = E.x1 - E.x0
    B1 = maqueta(s["palabra"], P, dict(E.est("titular"), sin_enfasis=True), w * (1 if E.v else .9), u * .34, u * (.3 if E.v else .27), 20, 1, "l")
    B2 = maqueta(s["texto"], P, E.est("apoyo"), w * (.98 if E.v else .68), u * (.6 if E.v else .32), u * (.072 if E.v else .062), 16, 7 if E.v else 4, "l")
    tot = B1.h + u * .1 + u * .05 + B2.h
    y = E.cy - tot / 2
    texto(f, B1, E.x0, y, E.lf(1), P, _g(E, 1), 2, col=P["tinta"], sin_enf=True, seed=E.seed, i=E.i)
    y += B1.h + u * .055
    e = PE.EASE["out_expo"](PE.clamp((E.lf(6) + 1) / 16))
    linea(f, E.x0, y, E.x0 + w * e, y, P["acento"], max(2, u * .004))
    y += u * .035
    _etiqueta(E, s.get("clase"), E.x0, y, E.lf(9)); y += u * .065 if s.get("clase") else 0
    texto(f, B2, E.x0, y, E.lf(11), P, _g(E, 0), PE.clamp(E.D * .4 / max(B2.n, 1), 1, 4), seed=E.seed + 5, i=E.i)
    if s.get("nota"):
        _etiqueta(E, s["nota"], E.x0, E.y1 - u * .03, E.lf(20))
    return E.fin()


def bl_capitulo(R, s, i, k):
    """Separador de capítulo. numero, de (total), titulo (*énfasis*), etiqueta ("Parte")."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    num = s.get("numero", 1)
    tx = num if isinstance(num, str) else f"{num:02d}"
    est = dict(P["cifra"], rol="cifra", sin_enfasis=True)
    B0 = maqueta(tx, P, est, (E.x1 - E.x0) * (.9 if E.v else .4), u * (.5 if E.v else .62), u * (.66 if E.v else .82), 20, 1, "l")
    cc = P.get("color_cifra", P["acento"])
    if E.v:
        B1 = maqueta(s.get("titulo", ""), P, E.est("titular"), (E.x1 - E.x0) * .98, u * .56, u * .17, 18, 4, E.al)
        tot = B0.h + u * .1 + B1.h
        y = max(E.y0, E.cy - tot / 2)
        x = E.x0 if E.al == "l" else E.cx - B0.w / 2
        texto(f, B0, x, y, E.lf(0), P, None, 1, col=cc, sin_enf=True, seed=E.seed, i=E.i)
        y += B0.h + u * .1
        texto(f, B1, E.x0 if E.al == "l" else E.cx - B1.w / 2, y, E.lf(6), P, _g(E, 0), 2, seed=E.seed + 1, i=E.i)
        yp = y + B1.h + u * .09
    else:
        xt = E.x0 + B0.w + u * .1
        B1 = maqueta(s.get("titulo", ""), P, E.est("titular"), E.x1 - xt, B0.h * 1.02, u * .15, 18, 4, "l")
        y = E.cy - B0.h / 2
        texto(f, B0, E.x0, y, E.lf(0), P, None, 1, col=cc, sin_enf=True, seed=E.seed, i=E.i)
        yb = y + B0.ps[0]["y"] - (B1.ps[-1]["y"] if B1.ps else 0)
        texto(f, B1, xt, yb, E.lf(6), P, _g(E, 0), 2, seed=E.seed + 1, i=E.i)
        if s.get("etiqueta"):
            _etiqueta(E, s["etiqueta"], xt, y + u * .005, E.lf(4))
        yp = E.cy + B0.h / 2 + u * .1
    tot = s.get("de", 0)
    if tot and not isinstance(num, str):
        g, w = max(3, u * .006), (E.x1 - E.x0)
        sep = u * .014; an = (w - sep * (tot - 1)) / tot
        for j in range(tot):
            x = E.x0 + j * (an + sep)
            e = PE.EASE["out_expo"](PE.clamp((E.lf(4 + j) + 1) / 12))
            rect(f, x, yp, x + an * e, yp + g, _pista(P))
            if j < num - 1:
                rect(f, x, yp, x + an * e, yp + g, P["tinta"])
            elif j == num - 1:
                e = PE.EASE["inout"](PE.clamp((E.lf(10) + 1) / 18))
                rect(f, x, yp, x + an * e, yp + g, P["acento"])
    return E.fin()


def bl_lista(R, s, i, k):
    """Puntos que llegan de uno en uno; el actual manda y los anteriores se apagan. titulo, puntos: [...], numerada: true, golpes: cuadro de cada punto."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    pts = s["puntos"]; n = len(pts)
    w = E.x1 - E.x0
    T = [g / E.seg for g in E.G[:n]] if E.G and not isinstance(E.G[0], (list, tuple)) else [8 + j * (E.D * .72 / n) for j in range(n)]
    act = max([j for j in range(n) if E.i / E.seg >= T[j]] or [-1])
    if E.v:
        Bt = maqueta(s.get("titulo", ""), P, E.est("titular"), w, u * .46, u * .155, 18, 3, "l")
        ht = Bt.h + (u * .12 if Bt.n else 0)
        fl = min((E.y1 - E.y0 - ht) / n, u * .33)
        yt = max(E.y0, E.cy - (ht + fl * n) / 2)
        x0, ya, yb = E.x0, yt + ht, yt + ht + fl * n
        texto(f, Bt, E.x0, yt, E.lf(0), P, None, 1.6, seed=E.seed, i=E.i)
        x1 = E.x1
    else:
        Bt = maqueta(s.get("titulo", ""), P, E.est("titular"), w * .36, u * .6, u * .125, 18, 5, "l")
        x0, x1, ya, yb = E.x0 + w * .44, E.x1, E.y0, E.y1
        if not s.get("titulo"):
            x0 = E.x0
    pn = u * (.052 if E.v else .042) if s.get("numerada", True) else 0
    xi = x0 + (u * (.13 if E.v else .11) if pn else 0)
    fila = min((yb - ya) / n, u * (.33 if E.v else .28))
    px = min(u * (.08 if E.v else .078), fila * .42)
    Bs = [maqueta(t, P, E.est("apoyo"), x1 - xi, fila * .8, px, 14, 2, "l") for t in pts]
    alto = fila * n
    y0 = ya + max(0, (yb - ya - alto) * (.2 if E.v else .5))
    if not E.v:
        texto(f, Bt, E.x0, y0 + fila * .5 - (Bt.ps[0]["sp"]["h"] * .5 if Bt.ps else 0), E.lf(0), P, None, 1.6, seed=E.seed, i=E.i)
    g = max(1, u * .0022)
    for j in range(n):
        lf = E.lf(T[j])
        Y = y0 + j * fila
        e = PE.EASE["out_expo"](PE.clamp((E.lf(2 + j * 2) + 1) / 16))
        linea(f, x0, Y, x0 + (x1 - x0) * e, Y, _pista(P), g)
        if lf < 0:
            continue
        ap = PE.clamp((E.i / E.seg - T[j + 1] + 1) / 6) if j + 1 < n and act > j else 0.0
        a = 1 - .58 * ap
        if s.get("cierra_junto") and act == n - 1 and E.lf(T[-1]) > 14:
            a = 1
        if ap < 1:
            linea(f, x0, Y, x0 + (x1 - x0) * PE.EASE["out_expo"](PE.clamp((lf + 1) / 12)), Y, P["acento"], g * 1.8, 1 - ap)
        B = Bs[j]
        yb_ = Y + fila / 2 - B.h / 2
        if pn:
            q = _palabra(f"{j + 1}", P["cifra"]["fuente"], pn * 1.3)
            pinta(f, q["m"], x0 + q["x0"] + 3, yb_ + B.ps[0]["y"] - q["bl"], _mezcla(_acento_texto(P), P["apagado"], ap), PE.clamp((lf + 1) / 4))
        texto(f, B, xi, yb_, lf, P, None, PE.clamp(10 / max(B.n, 1), .8, 2), a=a, seed=E.seed + j, i=E.i, sin_enf=ap >= 1)
    return E.fin()


# ============================================================================= piezas de unión
def bl_tarjeta(R, s, i, k):
    """Tu foto o clip dentro del marco de la piel, con pie. toma2: {"src", "in"} (la imagen), titulo, pie, proporcion: 1.5, lado: "izq" | "der"."""
    E = _Esc(R, s, i, k); P, u, f, W, H = E.P, E.u, E.f, E.W, E.H
    im = s["imagen"] if isinstance(s["imagen"], dict) else {"src": s["imagen"]}
    prop = s.get("proporcion", 1.45 if not E.v else 1.05)
    hay = bool(s.get("titulo") or s.get("pie"))
    if E.v:
        w = (E.x1 - E.x0) * .94; h = min(w / prop, H * .42); w = h * prop
        cx, cy = E.cx, max(E.y0, E.cy - (h + (u * .42 if hay else 0)) / 2) + h / 2
    else:
        h = H * .7; w = min(h * prop, W * (.5 if hay else .8)); h = w / prop
        cx, cy = ((E.x1 - w / 2) if s.get("lado", "der") == "der" else (E.x0 + w / 2)) if hay else W / 2, H / 2
    e = PE.EASE["out_expo"](PE.clamp((E.lf(0) + 1) / 14))
    foto = R.plate(dict(im, cam=im.get("cam", {"s": [1.04, 1.12]})), E.i, E.dur, W=int(w), H=int(h))
    foto = PE.grade(foto, im.get("look", P["toma"].get("look", "none")))
    mk = P["marco"]
    rot = {"cinta": -2.4, "polaroid": 2.0}.get(mk, 0) * (1 if k % 2 else -1)
    mg = {"cinta": u * .018, "polaroid": u * .03, "bisel": u * .012}.get(mk, 0)
    ab = u * .075 if mk == "polaroid" else mg
    hh, ww = int(h + mg + ab), int(w + 2 * mg)
    car = np.empty((hh, ww, 3), np.uint8); car[:] = _col({"cinta": "#f7f5f0", "polaroid": "#f4f1ea", "bisel": P["tinta"]}.get(mk, "#000000"))
    car[int(mg):int(mg) + foto.shape[0], int(mg):int(mg) + foto.shape[1]] = foto
    m = np.full((hh, ww), 255, np.uint8)
    if mk == "redondo":
        m[:] = 0; rr = int(u * .028)
        cv2.rectangle(m, (rr, 0), (ww - rr - 1, hh), 255, -1); cv2.rectangle(m, (0, rr), (ww, hh - rr - 1), 255, -1)
        for a, b in ((rr, rr), (ww - rr - 1, rr), (rr, hh - rr - 1), (ww - rr - 1, hh - rr - 1)): cv2.circle(m, (a, b), rr, 255, -1, cv2.LINE_AA)
    yy = cy + (1 - e) * u * (.12 if not P["paso"] > 1 else 0)
    X, Y = cx - ww / 2, yy - hh / 2
    if mk != "ninguno":
        so = np.zeros((hh // 4 + 40, ww // 4 + 40), np.uint8); so[20:20 + hh // 4, 20:20 + ww // 4] = 255
        so = cv2.resize(cv2.GaussianBlur(so, (0, 0), 7), None, fx=4, fy=4)
        pinta(f, so, X - 80, Y - 80 + u * .018, "#000000", .42 * e * (1 if _luz(P["fondo"].get("color", "#000")) > .3 else .8), rot=rot)
    pad = 6
    c2 = cv2.copyMakeBorder(car, pad, pad, pad, pad, cv2.BORDER_REPLICATE); m2 = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    M = cv2.getRotationMatrix2D((c2.shape[1] / 2, c2.shape[0] / 2), rot, 1); M[:, 2] += [cx - c2.shape[1] / 2, yy - c2.shape[0] / 2]
    ca = cv2.warpAffine(c2, M, (W, H), flags=cv2.INTER_LINEAR); ma = cv2.warpAffine(m2, M, (W, H), flags=cv2.INTER_LINEAR)
    ma = cv2.convertScaleAbs(ma, alpha=min(1, e * 1.3))
    _pega_im(f, ca, 0, 0, ma)
    if mk == "cinta":
        for sx in (-1, 1):
            q = np.full((int(u * .036), int(u * .13)), 255, np.uint8)
            q[:, ::max(4, int(u * .006))] = 225
            pinta(f, q, cx + sx * ww * .42 - q.shape[1] / 2, yy - hh / 2 - q.shape[0] * .45, P.get("cinta", "#e9dfae"), .78 * e, rot=rot + sx * 24)
    elif mk == "linea":
        g = max(1, u * .0022); o = u * .018
        L = u * .05
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            xx, y_ = cx + sx * (ww / 2 + o), yy + sy * (hh / 2 + o)
            linea(f, xx, y_, xx - sx * L * e, y_, P["acento"], g * 1.6); linea(f, xx, y_, xx, y_ - sy * L * e, P["acento"], g * 1.6)
    if hay:
        if E.v:
            tx, ty, tw, th = E.x0, cy + hh / 2 + u * .1, E.x1 - E.x0, E.y1 - (cy + hh / 2 + u * .1)
        else:
            tx = E.x0 if s.get("lado", "der") == "der" else E.x0 + ww + u * .09
            tw = (E.x1 - E.x0) - ww - u * .09; ty, th = E.y0, E.y1 - E.y0
        B1 = maqueta(s.get("titulo", ""), P, E.est("titular"), tw, th * .62, u * (.13 if E.v else .115), 16, 4, "l")
        B2 = maqueta(s.get("pie", ""), P, E.est("apoyo"), tw, th * .34, u * (.052 if E.v else .042), 14, 4, "l")
        gp = u * .05 if B1.n and B2.n else 0
        y = ty if E.v else E.cy - (B1.h + gp + B2.h) / 2
        fin = texto(f, B1, tx, y, E.lf(5), P, _g(E, 0), 2, seed=E.seed, i=E.i)
        texto(f, B2, tx, y + B1.h + gp, E.lf(9), P, _g(E, 1), 1.1, col=P["apagado"], seed=E.seed + 2, i=E.i)
    return E.fin()


def bl_cierre(R, s, i, k):
    """Cierre con llamado. texto ("Comenta *IA*"), marca, cuenta, logo: ruta PNG con transparencia (opcional)."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    w = (E.x1 - E.x0)
    B = maqueta(s.get("texto", ""), P, E.est("titular"), w * (.98 if E.v else .9), u * (.7 if E.v else .5), u * (.27 if E.v else .27), 20, 4 if E.v else 2, E.al)
    hm = u * .15
    tot = B.h + u * .12 + hm
    y = E.cy - tot / 2
    ax = E.x0 if E.al == "l" else E.cx
    fin = texto(f, B, ax if E.al == "l" else ax - B.w / 2, y, E.lf(1), P, _g(E, 0), 2.4, seed=E.seed, i=E.i)
    y += B.h + u * .12
    lf = E.lf(10)
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / 14))
    if lf >= 0:
        g = max(2, u * .004)
        x = ax if E.al == "l" else ax - w * .5 * e
        linea(f, x, y - u * .045, x + w * e, y - u * .045, _pista(P), g)
    xm = ax
    if s.get("logo"):
        L = cv2.imread(s["logo"] if os.path.isabs(s["logo"]) else os.path.join(R.base, s["logo"]), cv2.IMREAD_UNCHANGED)
        if L is not None and L.ndim == 3 and L.shape[2] == 4 and lf >= 0:
            kk = u * .085 / L.shape[0]
            L = cv2.resize(L, None, fx=kk, fy=kk, interpolation=cv2.INTER_AREA)
            PE.blit(f, L, xm + (L.shape[1] / 2 if E.al == "l" else 0), y + u * .04, e)
            if E.al == "l":
                xm += L.shape[1] + u * .03
            else:
                y += u * .1
    B1 = maqueta(s.get("marca", ""), P, dict(E.est("apoyo"), sin_enfasis=True), w * .6, u * .07, u * (.056 if E.v else .046), 12, 1, "l")
    B2 = maqueta(s.get("cuenta", ""), P, E.est("etiqueta"), w * .6, u * .06, u * (.046 if E.v else .036), 12, 1, "l")
    if E.al == "l":
        texto(f, B1, xm, y, lf, P, None, 1.4, sin_enf=True, seed=2, i=E.i)
        if E.v:
            texto(f, B2, xm, y + B1.h + u * .035, lf - 4, P, None, 1, col=_acento_texto(P), sin_enf=True, entra="corte", i=E.i)
        else:
            texto(f, B2, E.x1 - B2.w, y + (B1.h - B2.h) / 2, lf - 4, P, None, 1, col=_acento_texto(P), sin_enf=True, entra="corte", i=E.i)
    else:
        texto(f, B1, ax - B1.w / 2, y, lf, P, None, 1.4, sin_enf=True, seed=2, i=E.i)
        texto(f, B2, ax - B2.w / 2, y + B1.h + u * .035, lf - 4, P, None, 1, col=_acento_texto(P), sin_enf=True, entra="corte", i=E.i)
    return E.fin()


def bl_anidado(R, s, i, k):
    """Mete el EDL de otra skill como un solo plano, con sus propios cuadros por segundo, subtítulos, gráficos y acabado.
    edl: ruta; de, a: cuadros del EDL de origen; velocidad. El plano debe llevar "clean": true para no acabarlo dos veces."""
    r = _hijo(R, s["edl"])
    d0 = s.get("de", 0)
    g = d0 + int((i + .001) / R.fps * r.fps * s.get("velocidad", 1.0))
    tope = min(s.get("a", r.total), r.total) - 1
    f = r.frame(int(PE.clamp(g, 0, max(tope, 0))))
    if f.shape[:2] != (R.H, R.W):
        f = _encaja(f, R.W, R.H)
    return np.ascontiguousarray(f)


def _hijo(R, ruta):
    """Render del EDL anidado (uno por ruta; cierra los videos de los que ya no se usan)."""
    p = ruta if os.path.isabs(ruta) else os.path.normpath(os.path.join(R.base, ruta))
    if not hasattr(R, "_hijos"):
        R._hijos = {}
    if p not in R._hijos:
        if not os.path.exists(p):
            raise SystemExit(f"No encuentro el EDL del bloque: {ruta}\n  (se busca desde {R.base})")
        while len(R._hijos) >= 3:
            v = R._hijos.pop(next(iter(R._hijos)))
            for x in v.src.values():
                if hasattr(x, "cap"):
                    x.cap.release()
        with open(p, encoding="utf-8") as fh:
            R._hijos[p] = PE.Render(json.load(fh), os.path.dirname(p))
    r = R._hijos.pop(p); R._hijos[p] = r                       # el más reciente, al final
    return r


def _encaja(f, W, H):
    """Otro formato: cuadro completo al centro sobre su propia versión desenfocada y oscura."""
    h, w = f.shape[:2]
    k = max(W / w, H / h)
    bg = cv2.resize(f, (W // 8 + 1, H // 8 + 1), interpolation=cv2.INTER_AREA) if abs(W / H - w / h) < .02 else None
    if bg is not None:
        return cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA if W < w else cv2.INTER_CUBIC)
    s = cv2.resize(f, (max(int(w * k / 8), 2), max(int(h * k / 8), 2)), interpolation=cv2.INTER_AREA)
    y, x = (s.shape[0] - H // 8) // 2, (s.shape[1] - W // 8) // 2
    s = cv2.GaussianBlur(s[max(y, 0):max(y, 0) + H // 8, max(x, 0):max(x, 0) + W // 8], (0, 0), 9)
    out = cv2.convertScaleAbs(cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC), alpha=.45)
    k = min(W / w, H / h)
    q = cv2.resize(f, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
    y, x = (H - q.shape[0]) // 2, (W - q.shape[1]) // 2
    out[y:y + q.shape[0], x:x + q.shape[1]] = q
    return out


def _vecino(R, k, lado):
    """Último cuadro del plano anterior o primero del siguiente, ya acabados, para que el puente salga de uno y llegue al otro."""
    key = (k, lado)
    if not hasattr(R, "_vec"):
        R._vec = {}
    if key not in R._vec:
        q = k - 1 if lado < 0 else k + 1
        if q < 0 or q >= len(R.shots):
            R._vec[key] = None
        else:
            sh = R.shots[q]
            if sh.get("scene") == "bl_puente":
                R._vec[key] = None
            else:
                g = sh["_start"] + (sh["dur"] - 1 if lado < 0 else 0)
                tin = sh.pop("tin", None) if lado > 0 else None
                try:
                    R._vec[key] = R.frame(g).copy()
                finally:
                    if tin is not None:
                        sh["tin"] = tin
    return R._vec[key]


def bl_puente(R, s, i, k):
    """Une dos bloques distintos: tapa el anterior con la forma y el color de la piel, dice una palabra (opcional) y destapa el siguiente.
    texto, forma: "barras" | "circulo" | "rasgado" | "tinta" | "ventanas" | "palabra" | "disolver". Usa "clean": true."""
    W, H, dur = R.W, R.H, s["dur"]
    P = _piel_de(s, R); u = min(W, H)
    A, B = _vecino(R, k, -1), _vecino(R, k, 1)
    c = s.get("color", P.get("color_puente", P["acento"]))
    neg = np.empty((H, W, 3), np.uint8); neg[:] = _col(c)
    if P["fondo"]["tipo"] == "papel":
        neg = _guarda(("pp", str(c), W, H), lambda: _papel(W, H, c if isinstance(c, str) else P["acento"], 8, .0)).copy()
    A = neg if A is None else A
    B = neg if B is None else B
    forma = s.get("forma", P.get("puente", "barras"))
    tx = s.get("texto")
    ps = max(1, P["paso"])
    ii = i // ps * ps if ps > 1 else i
    n = max(3, int(dur * (.36 if tx else .5)))
    e1 = PE.EASE["inout"](PE.clamp((ii + 1) / n)); e2 = PE.EASE["inout"](PE.clamp((ii + 1 - (dur - n)) / n))
    sd = PE.hash_estable(str(tx) + forma) % 991
    m1 = _forma(forma, W, H, e1, u, sd, False)
    f = A.copy()
    if e1 > 0:
        _pega_im(f, neg, 0, 0, m1)
        if forma == "rasgado" and 0 < e1 < 1:
            _canto(f, m1, u)
    at = (PE.clamp(1 - 3.2 * e2) if forma == "disolver" else 1.0) if e1 > (.8 if forma == "disolver" else .55) else 0.0
    if tx and at > 0:
        al = "c"
        P2 = dict(P, sombra=0, halo=0, contorno=None)
        B_ = maqueta(tx, P, dict(P["titular"], rol="titular", sin_enfasis=True), W * (.86 if W < H else .7), H * .5, u * .3, 20, 3, al)
        texto(f, B_, W / 2 - B_.w / 2, H / 2 - B_.h / 2, 99, P2, col=_tinta_sobre(c), entra="corte", sin_enf=True, a=at, i=i)
    if e2 > 0:
        m2 = _forma(forma, W, H, e2, u, sd + 5, True)
        if forma == "rasgado" and e2 < 1:
            _pega_im(f, B, 0, 0, m2); _canto(f, m2, u)
        else:
            _pega_im(f, B, 0, 0, m2)
    return f


def _canto(f, m, u):
    k = max(3, int(u * .006)) | 1
    b = cv2.subtract(cv2.dilate(m, np.ones((k, k), np.uint8)), m)
    pinta(f, b, 0, 0, "#f6f2ea")


def _forma(forma, W, H, e, u, sd, sale):
    """Máscara 0..255 de lo tapado cuando el avance es e (0..1)."""
    m = np.zeros((H, W), np.uint8)
    if e <= 0:
        return m
    if e >= 1:
        m[:] = 255
        return m
    ver = H > W
    if forma == "barras":
        n = 5
        for j in range(n):
            q = PE.EASE["inout"](PE.clamp(e * 1.55 - (j if not sale else n - 1 - j) / n * .55))
            if ver:
                x0, x1 = W * j // n, W * (j + 1) // n
                h = int(round(H * q))
                if j % 2: m[H - h:, x0:x1] = 255
                else: m[:h, x0:x1] = 255
            else:
                y0, y1 = H * j // n, H * (j + 1) // n
                w = int(round(W * q))
                if j % 2: m[y0:y1, W - w:] = 255
                else: m[y0:y1, :w] = 255
    elif forma == "circulo":
        cv2.circle(m, (W // 2, H // 2), int(math.hypot(W, H) / 2 * e * 1.02), 255, -1, cv2.LINE_AA)
    elif forma in ("rasgado", "tinta"):
        nz = _fbm(W, H, u * (.3 if forma == "tinta" else .5), sd, 6)
        ax = (np.arange(H, dtype=np.float32) / H)[:, None] if ver else (np.arange(W, dtype=np.float32) / W)[None]
        if forma == "tinta":
            d = np.broadcast_to(ax, (H, W)) * .45 + nz * .9
            lo, hi = float(d.min()), float(d.max())
            m = (np.clip((lo + (hi - lo) * e * 1.04 - d) * 26, 0, 1) * 255).astype(np.uint8)
        else:
            fino = _ruido(W, H, u * .008, sd + 3)
            d = ax + (nz - .5) * .3 + (fino - .5) * .012
            m = (np.clip((e * 1.34 - .17 - d) * u, 0, 1) * 255).astype(np.uint8)
    elif forma == "ventanas":
        r = _rng(sd, 2)
        nn = int(e * 22) + 1
        for j in range(24):
            a, b = r.random() * .95 - .1, r.random() * .95 - .1
            c, d = a + r.uniform(.15, .5), b + r.uniform(.12, .42)
            if j < nn:
                m[max(0, int(b * H)):int(d * H), max(0, int(a * W)):int(c * W)] = 255
        if e > .82:
            m[:] = 255
    elif forma == "disolver":
        m[:] = int(255 * e)
    else:
        raise SystemExit(f"forma de puente desconocida: {forma}")
    return m


# ============================================================================= sobre la toma
def bl_rotulo(f, g, lf, W, H, seed, R):
    """Nombre y cargo sobre la toma. nombre, cargo, piel, lado: "izq" | "der"; se guarda solo al final."""
    P = _piel_de(g, R); u = min(W, H); v = PE.fmt(W, H) == "v"
    a = PE.area_segura(W, H)
    x0, x1, yb = a[0] * W, a[2] * W, (a[3] - .02) * H if v else (a[3] - .03) * H
    dur = g.get("dur", 72)
    sal = PE.EASE["in"](PE.clamp((lf - (dur - 9)) / 9))
    P2 = dict(P, paso=max(1, P["paso"]))
    i = lf // P2["paso"] * P2["paso"]
    et = maqueta(g["nombre"], P, dict(P["titular"], rol="titular", sin_enfasis=True), (x1 - x0) * (.8 if v else .5), u * .1, u * (.078 if v else .066), 14, 1, "l")
    ec = maqueta(g.get("cargo", ""), P, dict(P["apoyo"], rol="apoyo", sin_enfasis=True), (x1 - x0) * (.85 if v else .5), u * .09, u * (.048 if v else .038), 12, 2, "l")
    pad = u * .028
    w = max(et.w, ec.w) + 2 * pad + u * .012
    h = et.h + (u * .022 + ec.h if ec.n else 0) + 2 * pad
    x = x0 if g.get("lado", "izq") == "izq" else x1 - w
    y = yb - h
    e = PE.EASE["out_expo"](PE.clamp((i + 1) / 12)) * (1 - sal)
    if e <= .002:
        return
    placa = g.get("placa", P.get("placa", True))
    cf = P["fondo"].get("color", "#000000")
    if placa:
        rect(f, x, y, x + w * e, y + h, cf, .92, radio=u * .012 if P["marco"] == "redondo" else 0)
    rect(f, x, y + h * (1 - e) * .5, x + u * .009, y + h - h * (1 - e) * .5, P["acento"])
    if sal < .5:
        q = dict(P, contorno=None) if placa else P
        texto(f, et, x + pad + u * .009, y + pad, i - 3, q, None, 1.5, sin_enf=True, a=1 - 2 * sal, seed=seed, i=i)
        texto(f, ec, x + pad + u * .009, y + pad + et.h + u * .022, i - 7, q, None, 1, col=P["apagado"], sin_enf=True, a=1 - 2 * sal, seed=seed + 1, i=i)


def bl_ficha(f, g, lf, W, H, seed, R):
    """Dato chico en una esquina, sin tapar la toma. valor, sufijo, prefijo, texto, piel, esquina: "ad" | "ai" | "bd" | "bi"."""
    P = _piel_de(g, R); u = min(W, H); v = PE.fmt(W, H) == "v"
    a = PE.area_segura(W, H)
    dur = g.get("dur", 72)
    sal = PE.EASE["in"](PE.clamp((lf - (dur - 9)) / 9))
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / 12)) * (1 - sal)
    if e <= .002:
        return

    class _X: pass
    E = _Esc.__new__(_Esc); E.P, E.f, E.W, E.H, E.u, E.i, E.seed = P, f, W, H, u, lf, seed
    out, w, cap, px = _cifra(E, g, u * (.21 if v else .17), lf, 22, P["acento"], u * .5)
    Bt = maqueta(g.get("texto", ""), P, dict(P["apoyo"], rol="apoyo", sin_enfasis=True), max(w, u * .34), u * .14, u * (.044 if v else .036), 12, 3, "l")
    pad = u * .028
    bw, bh = max(w, Bt.w) + 2 * pad, cap + u * .035 + Bt.h + 2 * pad
    es = g.get("esquina", "ad")
    x = a[0] * W if es[1] == "i" else a[2] * W - bw
    y = a[1] * H if es[0] == "a" else a[3] * H - bh
    if g.get("placa", P.get("placa", True)):
        rect(f, x, y + (1 - e) * bh, x + bw, y + bh, P["fondo"].get("color", "#000000"), .92, radio=u * .012 if P["marco"] == "redondo" else 0)
    rect(f, x, y + bh - u * .006, x + bw * e, y + bh, P["acento"])
    if sal < .5:
        _pinta_cifra(E, out, x + pad - out[0][0]["x0"] - 3, y + pad + cap, P["acento"], lf - 3, 1 - 2 * sal)
        texto(f, Bt, x + pad, y + pad + cap + u * .035, lf - 6, dict(P, contorno=None), None, 1, sin_enf=True, a=1 - 2 * sal, seed=seed, i=lf)


SHOTS = {"bl_dato": bl_dato, "bl_comparacion": bl_comparacion, "bl_barras": bl_barras, "bl_linea": bl_linea, "bl_cita": bl_cita,
         "bl_pregunta": bl_pregunta, "bl_definicion": bl_definicion, "bl_capitulo": bl_capitulo, "bl_lista": bl_lista,
         "bl_tarjeta": bl_tarjeta, "bl_cierre": bl_cierre, "bl_anidado": bl_anidado, "bl_puente": bl_puente}
GFX = {"bl_rotulo": bl_rotulo, "bl_ficha": bl_ficha}
