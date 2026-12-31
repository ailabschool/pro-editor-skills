"""Bloques de apoyo: piezas que embonan con cualquier skill de estilo. Prefijo bl_.

Cada pieza es una ESCENA ("scene": "bl_...") que se viste con una PIEL de kit/pieles.json (una por skill de estilo:
fondo, tinta, acento, tipografía, forma de entrar, énfasis, lugar y medidas). Así una cifra, una cita o una lista se ven
como si fueran del mismo video que el montaje al que apoyan.

  Piezas de datos : bl_dato · bl_comparacion · bl_linea · bl_barras
  Piezas de voz   : bl_cita · bl_pregunta · bl_lista · bl_definicion · bl_capitulo
  Piezas de unión : bl_puente · bl_tarjeta · bl_cierre · bl_anidado (mete el EDL de otra skill como un solo plano)
  Sobre la toma   : gfx bl_rotulo (nombre y cargo) · bl_ficha (dato en la esquina)

Van mejor ENCIMA DE UNA TOMA que solas. Parámetros comunes de las escenas:
  "piel": "nombre en pieles.json" | {...}      obligatorio (o "piel_edl" global en el EDL)
  "toma": {"src", "in", "cam", "look", "luz", "desenfoque", "desde", "en"}   tu video o foto de fondo, con el color de la piel:
          empieza nítida y, cuando entra el texto, sale de foco y baja la luz ("luz" 0..1; "desenfoque" en fracción del lado corto)
  "lugar": "centro" | "izq" | "der" | "abajo" | "abajo-izq" | "abajo-der" | "arriba-izq" | ...   pon el texto donde la toma tiene aire
  "tam": 1.0                                   escala de todo el texto (las medidas base salen de los reels; casi nunca hace falta)
  "golpes": [cuadros]                          en qué cuadro entra cada elemento (sácalos de la voz); si no, se reparte solo
  "respira": 0.012                             empuje lento de cámara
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
    "fondo": {"tipo": "estudio", "color": "#0a0a0b", "luces": ["#1d1c1b"]}, "tinta": "#f6f4f0", "acento": "#ff7a1a", "apagado": "#9a9a9c",
    "titular": {"fuente": "Inter@700", "tracking": -.045, "caja": None, "interlinea": 1.02},
    "apoyo": {"fuente": "Inter@500", "tracking": -.015, "caja": None, "interlinea": 1.26},
    "cifra": None, "etiqueta": {"fuente": "Inter@500", "tracking": .01, "caja": None, "interlinea": 1.3},
    "entra": "desenfoque", "enfasis": {"tipo": "color"}, "adorno": None, "alinea": "l", "paso": 1, "marco": "linea", "dato": "pila", "medidas": {},
    "puente": "negro", "toma": {"look": "none", "luz": .58, "desenfoque": .0045, "sat": .9},
    "finish": {"grain": .03, "vignette": .25, "bloom": .15, "soft": .3, "ca": .0012, "cap": .96},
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
             "Overused": "pd/OverusedGrotesk-VF", "Cinzel": "hf/Cinzel-var", "Pixelify": "bf/PixelifySans-var",
             "Sora": "re/Sora-var", "Inter-Italic": "Inter-Italic-var"}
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


# Alto de mayúscula en fracción del lado corto: (horizontal, vertical). Salen de medir los reels con una regla: la cifra que manda
# ocupa de 0.11 a 0.28 del alto, la frase de 0.03 a 0.06 y el renglón de apoyo de 0.02 a 0.04; el resto del cuadro es toma y aire.
_MED = {"cifra": (.215, .255), "titular": (.068, .074), "frase": (.049, .057), "apoyo": (.0305, .0375), "etiqueta": (.0190, .0240)}
_RL = {}


def _rel(spec, modo="mixto"):
    """Alto óptico por px de cuerpo. «mixto» promedia mayúscula y minúscula (así una serif, una sans y una caligráfica se ven
    del mismo tamaño), «alta» mide la mayúscula y «cifra» el dígito."""
    k = (spec, modo)
    if k not in _RL:
        f = _fuente(spec, 200)
        al = lambda c: -f.getbbox(c, anchor="ls")[1] / 200.0
        _RL[k] = max(al("8") if modo == "cifra" else al("H") if modo == "alta" else .5 * al("H") + .69 * al("x"), .16)
    return _RL[k]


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


def _papel(W, H, c, seed=3, arrugas=0.0, motas=1.0):
    """Hoja: grano fino, fibras y motas sueltas; sin nubes. Con arrugas > 0, dobleces rectos que hacen facetas de luz."""
    u = min(W, H)
    gr = min(1.0, u / 1080) ** .8                              # en vistas previas chicas el grano se atenúa: a tamaño real casi no se ve
    m = (_fbm(W, H, u * .9, seed, 3) - .5) * .10 + (_ruido(W, H, 1.25, seed + 9) - .5) * .085 * gr + (_fbm(W, H, max(u * .006, 1.5), seed + 4, 2) - .5) * .085 * gr
    if arrugas > 0:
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
        m = m + cv2.resize(rel, (W, H), interpolation=cv2.INTER_LINEAR) * .11 * arrugas
    base = np.array(_col(c), np.float32)
    f = np.clip(1 + m, .5, 1.2)
    out = cv2.merge([np.clip(base[j] * f, 0, 255).astype(np.uint8) for j in range(3)])
    if motas > 0:                                              # fibras cortas y curvas, unas más oscuras y otras más claras que la hoja
        rng = np.random.default_rng(seed + 5)
        osc, cla = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        for j in range(int(230 * motas)):
            x, y, an, L = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 6.28), u * rng.uniform(.003, .015)
            q = np.array([[x + math.cos(an + k * rng.uniform(-.5, .5)) * L * k / 3, y + math.sin(an + k * .16) * L * k / 3] for k in range(4)], np.float32)
            cv2.polylines(osc if rng.random() < .6 else cla, [(q * 16).astype(np.int32)], False, int(rng.uniform(40, 120) * gr), 1, cv2.LINE_AA, 4)
        for j in range(int(60 * motas)):
            cv2.circle(osc, (int(rng.uniform(0, W)), int(rng.uniform(0, H))), max(1, int(u * rng.uniform(.0006, .0016))), int(rng.uniform(45, 125) * gr), -1, cv2.LINE_AA)
        pinta(out, osc, 0, 0, _mezcla(c, "#2b2018", .62)); pinta(out, cla, 0, 0, _mezcla(c, "#ffffff", .6))
    return out


def _tramado(W, H):
    """Ruido de ±2 niveles contra las bandas de los degradados."""
    return _guarda(("nz", W, H), lambda: np.random.default_rng(4).integers(0, 4, (H, W, 3)).astype(np.uint8))


def _viva(P, tm, i, dur, R):
    """Tu toma con el color de la piel, tal como se filmó: nítida y con su luz. apaga: {"tono": "azul", "cuanto": .35} baja solo ese color."""
    sp = dict(tm); sp.setdefault("cam", {"s": [1.03, 1.09]})
    f = PE.grade(R.plate(sp, i, dur), tm.get("look", P["toma"].get("look", "none")))
    return np.ascontiguousarray(_apaga(f, tm["apaga"]) if tm.get("apaga") else f)


_TONOS = {"rojo": 0, "naranja": 28, "amarillo": 50, "verde": 120, "cian": 185, "azul": 218, "morado": 275, "rosa": 330}


def _apaga(f, p):
    """Baja la saturación de un solo color, el que distrae, y deja los demás. tono: nombre o grados; cuanto: 0..1; ancho: grados a cada lado."""
    t, q, w = p.get("tono", "azul"), p.get("cuanto", .35), p.get("ancho", 42)
    def mk():
        d = np.abs((np.arange(256) * 2 - _TONOS.get(t, t) + 180) % 360 - 180)
        return (255 * (1 - q * np.clip((w * 1.35 - d) / (w * .5), 0, 1))).astype(np.uint8)
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h[..., 1] = cv2.multiply(h[..., 1], cv2.LUT(h[..., 0], _guarda(("apaga", t, q, w), mk)), scale=1 / 255)
    return cv2.cvtColor(h, cv2.COLOR_HSV2BGR)


def _suave(f, sg):
    """Desenfoque barato: a un cuarto de tamaño cuando es amplio."""
    if sg < .5:
        return f
    q = 4 if sg > 7 else 2 if sg > 2.5 else 1
    H, W = f.shape[:2]
    if q == 1:
        return cv2.GaussianBlur(f, (0, 0), sg)
    s = cv2.GaussianBlur(cv2.resize(f, (max(2, W // q), max(2, H // q)), interpolation=cv2.INTER_AREA), (0, 0), sg / q)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC if q > 2 else cv2.INTER_LINEAR)


def _asienta(P, tm, f, t, W, H, papel=None):
    """La toma le cede el cuadro al texto: los primeros cuadros se ve nítida; luego sale de foco, baja la luz y pierde algo de color."""
    tp, u = P["toma"], min(W, H)
    a = PE.EASE["inout"](PE.clamp((t - tm.get("desde", 0)) / max(tm.get("en", 12), 1)))
    luz = 1 - tm["oscurece"] if "oscurece" in tm else tm.get("luz", tp.get("luz", .58))
    f = _suave(f, tm.get("desenfoque", tp.get("desenfoque", .0045)) * u * a)
    im = tm.get("impreso", tp.get("impreso"))
    if im and papel is not None:                               # pieles de papel: la toma queda impresa en la hoja con tinta de la piel
        im = im if isinstance(im, dict) else {}
        k = PE.lerp(im.get("inicio", .92), im.get("fuerza", .45), a)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        g = cv2.convertScaleAbs(g, alpha=k, beta=255 * (1 - k))
        m = cv2.merge([g, g, g])
        ti = np.empty_like(f); ti[:] = _col(im.get("tinta", P["tinta"]))
        return cv2.add(cv2.multiply(papel, m, scale=1 / 255), cv2.multiply(ti, cv2.bitwise_not(m), scale=1 / 255))
    sat = PE.lerp(1.0, tm.get("sat", tp.get("sat", .9)), a)
    if sat < .985:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, sat, cv2.merge([g, g, g]), 1 - sat, 0)
    k0 = tm.get("luz_inicio", min(1.0, luz + .30))
    k = PE.lerp(min(1.0, luz + .12) if k0 is None else k0, luz, a)
    if k < .995:
        f = cv2.convertScaleAbs(f, alpha=k)
    v = tm.get("velo", tp.get("velo"))                         # un poco del color de la piel en las sombras, como si la luz fuera la misma
    if v:
        c = np.empty_like(f); c[:] = _col(v)
        f = cv2.addWeighted(f, 1.0, c, .5 * a, 0)
    return np.ascontiguousarray(f)


def fondo(P, W, H, i, dur, R, s, solo=False):
    """Fondo de la piel cuando la pieza va sin toma: una superficie con luz, no un color plano."""
    F = P["fondo"]
    t = i / max(getattr(R, "fps", 24), 1)
    u = min(W, H)
    ty, c, c2 = F.get("tipo", "liso"), F.get("color", "#0a0a0b"), F.get("color2", None)
    paso = max(1, P.get("paso", 1))
    if ty == "liso":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            if c2:
                f = _nivel(_radial(W, H, F.get("x", .5), F.get("y", .42), F.get("rx", .62), F.get("ry", .7)), c, c2)
            return cv2.add(f, _tramado(W, H)) if c2 else f
        return _guarda(("liso", c, c2, W, H, F.get("x"), F.get("y"), F.get("rx"), F.get("ry")), mk).copy()
    if ty == "papel":
        n = 3 if paso > 1 else 1
        v = (i // (paso * 3)) % n
        def mk():
            f = _papel(W, H, c, 3, F.get("arrugas", 0), F.get("motas", 1.0))
            if F.get("luz", .0):                               # luz que entra por un lado y se cae hacia el otro
                m = _radial(W, H, F.get("x", .28), F.get("y", .3), .95, 1.05)
                f = cv2.multiply(f, cv2.merge([np.clip(255 * (1 - F["luz"] + F["luz"] * m), 0, 255).astype(np.uint8)] * 3), scale=1 / 255)
            return f
        f = _guarda(("papel", c, W, H, F.get("arrugas"), F.get("luz"), F.get("motas"), F.get("x")), mk)
        if v:                                                  # la hoja «hierve» en stop-motion: se corre unos píxeles, no se voltea la luz
            f = cv2.warpAffine(f, np.float32([[1, 0, (v * 2 - 3) * u * .0016], [0, 1, (1 - v % 2 * 2) * u * .0013]]), (W, H), borderMode=cv2.BORDER_REFLECT_101)
        return f.copy()
    if ty == "luz":                                            # pared con la luz de una ventana y la sombra de unas hojas, que se mueven apenas
        q = 4
        w, h = W // q + 1, H // q + 1
        def mk():
            a = min(w, h); m = np.zeros((h, w), np.float32)
            cx, cy = F.get("x", .64) * w, F.get("y", .40) * h
            pw, ph, g = a * F.get("vano", .30), a * F.get("vano", .30) * 1.25, a * .03
            for r_ in range(2):
                for c_ in range(2):
                    x0, y0 = (c_ - 1) * (pw + g) + g / 2, (r_ - 1) * (ph + g) + g / 2
                    p = np.array([[x0, y0], [x0 + pw, y0], [x0 + pw, y0 + ph], [x0, y0 + ph]], np.float32)
                    p = np.stack([cx + p[:, 0] - p[:, 1] * .46, cy + p[:, 1] + p[:, 0] * .12], 1)
                    cv2.fillPoly(m, [(p * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
            m = cv2.GaussianBlur(m, (0, 0), a * .016)
            m *= np.clip((_fbm(w, h, a * .15, 31, 3) - .34) * 5, .18, 1)
            return cv2.GaussianBlur(m, (0, 0), a * .007)
        m = _guarda(("luz", W, H, F.get("x"), F.get("y"), F.get("vano")), mk)
        d = min(w, h)
        m = cv2.warpAffine(m, np.float32([[1, 0, math.sin(t * .9) * d * .008], [0, 1, math.cos(t * .7) * d * .005]]), (w, h), borderMode=cv2.BORDER_REPLICATE)
        amb = _radial(w, h, round(F.get("x", .64), 3), round(F.get("y", .40), 3), .75, .85)
        f = _nivel(amb * F.get("ambiente", .16) + m * F.get("fuerza", .5), c, c2 or "#8a6a48")
        return cv2.add(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC), _tramado(W, H))
    if ty == "terciopelo":                                     # tela oscura con pelo: manchas y vetas, sin brillo
        def mk():
            rng = np.random.default_rng(61)
            pelo = cv2.resize(rng.random((H // 5 + 2, W // 2 + 2), np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
            m = (_fbm(W, H, u * .30, 61, 5) - .5) * 1.15 + (pelo - .5) * .55 + (_ruido(W, H, 1.3, 7) - .5) * .35
            m = np.clip(1 + m * F.get("fuerza", .7), .25, 1.9) * (.62 + .38 * _radial(W, H, .5, .45, .7, .75))
            b = np.array(_col(c), np.float32)
            return cv2.merge([np.clip(b[j] * m, 0, 255).astype(np.uint8) for j in range(3)])
        return _guarda(("tercio", c, W, H, F.get("fuerza")), mk).copy()
    if ty == "punteado":                                       # halo de un bit: puntos blancos sueltos sobre negro
        v = (i // max(1, F.get("cada", 3))) % 4
        def mk():
            q = max(1, int(round(u / 540)))
            w, h = W // q + 1, H // q + 1
            m = _radial(w, h, F.get("x", .5), F.get("y", .5), .62, .6) ** 1.5 * F.get("fuerza", .16)
            d = (np.random.default_rng(70 + v).random((h, w), np.float32) < m).astype(np.float32)
            return cv2.resize(_nivel(d * F.get("brillo", .5), c, c2 or "#ffffff"), (w * q, h * q), interpolation=cv2.INTER_NEAREST)[:H, :W]
        return _guarda(("punto", c, c2, v, W, H, F.get("fuerza"), F.get("x"), F.get("y")), mk).copy()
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
            a += (cols[0] - a) * (cv2.GaussianBlur(m, (0, 0), 1.5) * F.get("fuerza", .8))[..., None]
        else:
            for j, cl in enumerate(cols):
                if ty == "estudio":                            # una lámpara fuera de cuadro que respira
                    x, y, rx, ry = [(F.get("x", .16), F.get("y", .2), F.get("rx", .46), F.get("ry", .66)), (.9, .95, .6, .4), (.6, .1, .3, .3)][j % 3]
                    x += .008 * math.sin(t * .6 + j)
                else:
                    x = .5 + .46 * math.sin(j * 2.1 + .6 + t * .16 * (1 + j * .3)); y = .5 + .42 * math.cos(j * 1.7 + .3 - t * .13)
                    rx, ry = .34 + .1 * j % 3, .42
                ff = 1.0 + (.035 * math.sin(t * 9 + j * 2) if ty == "pelicula" else 0)
                a += (cl - a) * (_radial(w, h, round(x, 3), round(y, 3), rx, ry) * F.get("fuerza", .8) * ff)[..., None]
        f = cv2.resize(np.clip(a, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
        if F.get("bokeh", 0):
            _bokeh(f, F, t, u)
        return cv2.add(f, _tramado(W, H))
    if ty == "lineas":
        def mk():
            f = np.empty((H, W, 3), np.uint8); f[:] = _col(c)
            pz = max(4, int(u * F.get("cada", .05)))
            for y in range(pz // 2, H, pz):
                cv2.line(f, (0, y), (W, y), _col(c2 or "#222222"), max(1, int(u * F.get("grosor", .0018))))
            m = .62 + .38 * _radial(W, H, .45, .45, .8, .8)
            return cv2.multiply(f, cv2.merge([(m * 255).astype(np.uint8)] * 3), scale=1 / 255)
        return _guarda(("lineas", c, c2, W, H, F.get("cada")), mk).copy()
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
    if ty == "trama":                                          # impresión de cómic: tinta apagada, trama hacia las orillas y papel que se nota
        def mk():
            f = _papel(W, H, c, 11, 0, .5)
            pz = u * F.get("cada", .012)
            m = np.zeros((H, W), np.uint8)
            for r_ in range(int(H / pz * 1.42) + 3):
                for c_ in range(int(W / pz) + 3):
                    x, y = (c_ + (r_ % 2) * .5) * pz, r_ * pz * .7
                    g = PE.clamp(math.hypot((x / W - .42) * F.get("gx", 1.1), (y / H - .46) * F.get("gy", 1.1)) * 1.5 - .42)
                    if g > .004:
                        rr = pz * .50 * min(g * 1.4, 1) ** .8      # un punto menor a un pixel se aclara en vez de cortarse
                        cv2.circle(m, (int(x * 16), int(y * 16)), int(max(rr, .8) * 16), int(255 * min(1, (rr / .8) ** 2)), -1, cv2.LINE_AA, 4)
            pinta(f, m, 0, 0, c2 or "#6d120f", .8)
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
    if ty == "iris":                                           # dentro de la pupila: el iris queda alrededor, fuera de foco
        def mk():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            dx, dy = xx - W / 2, yy - H * F.get("y", .5)
            r = np.hypot(dx, dy) / (max(W, H) * .5); an = (np.arctan2(dy, dx) / (2 * math.pi) + .5)
            fr = _ruido(2048, 64, 1.7, 5); fr = np.concatenate([fr, fr[:, :8]], 1)
            v1 = cv2.remap(fr, (an * 2047).astype(np.float32), np.clip(r * 40, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
            v2 = cv2.remap(_ruido(512, 64, 2.0, 6), (an * 511).astype(np.float32), np.clip(r * 22, 0, 62).astype(np.float32), cv2.INTER_LINEAR)
            m = (v1 * .45 + v2 * .55) * np.clip((r - F.get("r", .5)) * 6, 0, 1) * np.clip(1.45 - r, .1, 1)
            f = _nivel(np.clip(m * F.get("fuerza", 1.0), 0, 1), c, c2 or "#d98a2b")
            return cv2.GaussianBlur(f, (0, 0), max(u * F.get("desenfoca", .003), .4))
        return _guarda(("iris", c, c2, W, H, F.get("r"), F.get("fuerza")), mk).copy()
    if ty == "haz":
        def mk():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = (xx / W * .9 - yy / H * .55) + .05
            m = np.exp(-((d - F.get("x", .42)) / .16) ** 2) * (.4 + .6 * (1 - yy / H)) + .35 * np.exp(-((d - F.get("x", .42) - .26) / .05) ** 2)
            return cv2.add(_suave(_nivel(m * F.get("fuerza", .55), c, c2 or "#ffffff"), u * .02), _tramado(W, H))
        return _guarda(("haz", c, c2, W, H, F.get("x"), F.get("fuerza")), mk).copy()
    if ty == "grabado":                                        # rayado de buril: líneas que engordan con la sombra, casi del tono del fondo
        def mk():
            n = _fbm(W, H, u * .7, 12, 3)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            fase = (yy * .94 + xx * .34 + (n - .5) * u * .16) / max(u * .0062, 2.2)
            tono = np.clip(1 - _radial(W, H, .5, .48, .62, .58) * 1.15 + (_fbm(W, H, u * .3, 44, 4) - .5) * .5, 0, 1)
            m = np.clip((np.sin(fase * math.pi) * .5 + .5 - (1 - tono)) * 4, 0, 1)
            return cv2.add(_nivel(m * F.get("fuerza", .3), c, c2 or "#8d7b52"), _tramado(W, H))
        return _guarda(("grabado", c, c2, W, H, F.get("fuerza")), mk).copy()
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
    for w in str(texto).replace("\n", "|").replace("|", " | ").split():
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
    if E.get("solo_titular") and est.get("rol") != "titular":      # letras muy decoradas: en renglones chicos no se leen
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
            return p * (.55 + .45 * par) * max(.4, 1 - .16 * solos)
        if len(tk) > 2 and not any(t[2] for t in tk):
            mej = nota(r, px)
            for j in range(1, 5):
                p2 = px * (1 - .03 * j)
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
            elif te == "fractal" and B.est.get("rol") != "titular":
                c = P["acento"]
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
                c = ce if B.est.get("rol") == "titular" else E.get("color_chico", ce)
        tj = "corte" if q is not p else (E.get("entra") if p["enf"] and E.get("entra") else tipo)
        if P.get("halo"):
            e = min(1, _e(l2, 6)) if l2 >= 0 else 0
            suma_luz(f, q["sp"]["m"], x + p["x"] + q["sp"]["x0"], y + p["y"] - q["sp"]["bl"], c if not isinstance(c, np.ndarray) else col, max(p["sp"]["h"] * .2, 2), a * P["halo"] * e)
        if P.get("sombra"):
            if l2 >= 0:
                sm = max(p["sp"]["h"] * .16, 1.6); pd = int(sm * 3)
                ms = _guarda_m(q["sp"], sm, pd)
                pinta(f, ms, x + p["x"] + q["sp"]["x0"] - pd, y + p["y"] - q["sp"]["bl"] - pd + sm * .25, "#000000", a * P["sombra"] * min(1, _e(l2, 6)))
        if P.get("contorno") and p["est"].get("rol") == "titular" and l2 >= 0:
            g_ = max(2, int(p["sp"]["h"] * .10))
            mo = cv2.dilate(cv2.copyMakeBorder(q["sp"]["m"], g_, g_, g_, g_, cv2.BORDER_CONSTANT), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g_ + 1, 2 * g_ + 1)))
            pc = dict(q, sp=dict(q["sp"], m=mo, bl=q["sp"]["bl"] + g_, x0=q["sp"]["x0"] - g_, cx=[cx + g_ for cx in q["sp"]["cx"]]))
            _entra(f, pc, x + p["x"] + g_ * .55, y + p["y"] + g_ * .7, P["contorno"], l2, tj, seed + j * 13, u, P, a)
            _entra(f, pc, x + p["x"], y + p["y"], P["contorno"], l2, tj, seed + j * 13, u, P, a)
        _entra(f, q, x + p["x"], y + p["y"], c, l2, tj, seed + j * 13, u, P, a)
    for n, g in enumerate(grupos):                                   # lo que va encima
        l2 = lf - G[g[-1]] - 4
        continue                                                     # prohibido marcar con rayas: el énfasis va en color, peso o tamaño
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


# ============================================================================= contexto y composición
class _Esc:
    """Contexto de una escena: medidas, piel, toma y ayudas de tiempo."""
    def __init__(self, R, s, i, k, toma=None, i_toma=None, dur_toma=None):
        self.R, self.s, self.k = R, s, k
        self.W, self.H, self.dur = R.W, R.H, s["dur"]
        self.P = _piel_de(s, R)
        self.i0 = i
        ps = max(1, self.P["paso"])
        self.i = i // ps * ps if ps > 1 else i
        self.u = min(self.W, self.H); self.fmt = PE.fmt(self.W, self.H); self.v = self.fmt == "v"
        a = PE.area_segura(self.W, self.H)
        self.x0, self.y0, self.x1, self.y1 = a[0] * self.W, a[1] * self.H, a[2] * self.W, a[3] * self.H
        self.ancho = self.x1 - self.x0
        self.cx, self.cy = self.W / 2, self.H * .455 if self.v else self.H * .495
        self.seg = R.fps / 24.0                                # los tiempos se escriben a 24 cuadros/s
        self.G = s.get("golpes")
        self.al = s.get("alinea", self.P["alinea"])
        self.tm = toma or s.get("toma")
        self.clara = _luz(self.P["fondo"].get("color", "#000000")) > .45
        self.viva = None
        if self.tm:
            it, dt = (i if i_toma is None else i_toma), (dur_toma or self.dur)
            self.viva = _viva(self.P, self.tm, it, dt, R)
            papel = fondo(self.P, self.W, self.H, self.i, self.dur, R, s) if self.P["toma"].get("impreso") or self.tm.get("impreso") else None
            self.f = _asienta(self.P, self.tm, self.viva, it / self.seg, self.W, self.H, papel)
            if not self.clara and self.P.get("sombra", 0) < .4:
                self.P = dict(self.P, sombra=.4)               # sobre una toma la letra lleva una sombra ancha y tenue
        else:
            self.f = fondo(self.P, self.W, self.H, self.i, self.dur, R, s)
        A = s.get("adorno", self.P.get("adorno"))
        if (A.get("tipo") if isinstance(A, dict) else A) == "hud":   # el texto vive dentro del visor
            m = self.u * .06
            self.x0, self.x1 = max(self.x0, self.W * _HUD[self.v][0] + m), min(self.x1, self.W * _HUD[self.v][2] - m)
            self.y0, self.y1 = max(self.y0, self.H * _HUD[self.v][1] + m), min(self.y1, self.H * _HUD[self.v][3] - m)
            self.ancho = self.x1 - self.x0
        _adorno(self)
        self.seed = PE.hash_estable(json.dumps(s.get("texto") or s.get("titulo") or s["scene"])) % 9973
        self.ini = s.get("espera", 5 if self.tm else 1)        # con toma, el texto espera a que se vea la imagen; en un gancho, "espera": 0

    def est(self, rol, **k):
        return dict(self.P["titular" if rol == "frase" else rol], rol="titular" if rol == "frase" else rol, **k)

    def cap(self, rol):
        """Alto de mayúscula en px de ese papel, con lo que diga la piel ("medidas") y el plano ("tam")."""
        h, v = _MED[rol]
        m = (self.P.get("medidas") or {}).get(rol)
        if m is not None:
            h, v = m if isinstance(m, (list, tuple)) else (m, m * v / h)
        return self.u * (v if self.v else h if self.fmt == "h" else (h + v) / 2) * self.s.get("tam", 1.0)

    def bloque(self, t, rol="apoyo", cap=None, ancho=None, nmax=3, al=None, **k):
        """Texto maquetado a su medida; solo encoge si no cabe en nmax renglones."""
        est = self.est(rol, **k); est.pop("escala", None)
        px = (cap or self.cap(rol)) / _rel(est["fuente"], "alta" if est.get("caja") == "alta" else "mixto")
        return maqueta(t or "", self.P, est, ancho or self.ancho, self.H * 2, px, px * .5, nmax, al or self.al)

    def columna(self, rol, letras):
        """Ancho cómodo de lectura para ese papel, en unas `letras` por renglón."""
        return min(self.cap(rol) * letras * .72, self.ancho)

    def lugar(self, defecto=None):
        l = self.s.get("lugar") or defecto or self.P.get("lugar") or ("centro" if self.al == "c" else "izq")
        al = self.s.get("alinea") or ("l" if "izq" in l or "der" in l else "c")
        return l, al

    def lf(self, t):
        """cuadros (a 24) desde el instante t (en cuadros a 24)."""
        return self.i / self.seg - t

    @property
    def D(self):
        return self.dur / self.seg

    def velo(self, x, y, w, h, a=None):
        """Mancha amplia y sin borde detrás del texto: sombra en pieles oscuras, luz en las claras. Solo hace falta sobre una toma."""
        a = self.P["toma"].get("mancha", .46) if a is None else a
        if a <= .01 or self.viva is None:
            return
        W, H, u, q = self.W, self.H, self.u, 24
        x, y, w, h = [int(round(v / q)) * q for v in (x, y, w, h)]
        def mk():
            m = np.zeros((H // q + 1, W // q + 1), np.float32); g = u * .045
            m[max(0, int((y - g) / q)):int((y + h + g) / q) + 1, max(0, int((x - g) / q)):int((x + w + g) / q) + 1] = 1
            m = cv2.GaussianBlur(m, (0, 0), u * .15 / q)
            m = cv2.resize(m / max(float(m.max()), 1e-3), (W, H), interpolation=cv2.INTER_CUBIC)
            return (np.clip(m, 0, 1) * 255).astype(np.uint8)
        m = cv2.convertScaleAbs(_guarda(("velo", W, H, x, y, w, h), mk), alpha=a)
        n = cv2.merge([cv2.bitwise_not(m)] * 3)
        self.f[:] = cv2.multiply(self.f, n, scale=1 / 255)
        if self.clara:
            c = np.empty_like(self.f); c[:] = _col(self.P["fondo"]["color"])
            self.f[:] = cv2.add(self.f, cv2.multiply(c, cv2.merge([m] * 3), scale=1 / 255))

    def fuente(self, t, al="l", lf=10):
        """La procedencia del dato, chica y en su esquina."""
        if not t:
            return
        B = self.bloque(t, "etiqueta", self.cap("etiqueta") * .92, self.ancho * .8, 1, "l", sin_enfasis=True)
        a = PE.clamp((self.lf(lf) + 1) / 10)
        x = self.x0 if al != "c" else self.cx - B.w / 2
        texto(self.f, B, x, self.y1 - B.h, 99, self.P, col=self.P["apagado"], a=a, entra="corte", sin_enf=True, i=self.i)

    def fin(self):
        """Respiración y acabado."""
        f = self.f
        r = self.s.get("respira", self.P.get("respira", .012))
        if r and self.P["paso"] == 1:
            z = 1 + r * self.i0 / max(self.dur, 1)
            f = cv2.warpAffine(f, np.float32([[z, 0, (1 - z) * self.W / 2], [0, z, (1 - z) * self.H / 2]]), (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        if self.s.get("acabado"):                              # la pieza se acaba sola (el plano lleva "clean": true)
            f = _acaba(self.R, self.P, f, self.i0)
        return f


def _por_paso(R, s, i, k, T, tomas):
    """La escena de una pieza que avanza por pasos (lista, barras, línea): si el paso trae su "toma", al llegar a él el fondo corta a ella.
    -> (escena, paso actual). La primera toma se ve nítida antes de bajar la luz; las siguientes ya entran bajitas, porque hay texto encima."""
    seg = R.fps / 24.0; t = i / seg; n = len(T)
    act = max([j for j in range(n) if t >= T[j] - 1] or [-1])
    q = next((j for j in range(act, -1, -1) if tomas[j]), None)
    if q is None and not s.get("toma"):                        # antes del primer paso, su toma ya está de fondo
        q = next((j for j in range(n) if tomas[j]), None)
    if q is None:
        return _Esc(R, s, i, k), act
    primera = not s.get("toma") and not any(tomas[:q])
    t0 = 0 if primera else max(0, int((T[q] - 1) * seg))
    fin = next((int((T[j] - 1) * seg) for j in range(q + 1, n) if tomas[j]), s["dur"])
    tm = tomas[q] if primera else dict({"en": 7, "luz_inicio": None}, **tomas[q])
    return _Esc(R, s, i, k, toma=tm, i_toma=max(0, i - t0), dur_toma=max(2, fin - t0)), act


class _Pila:
    """Elementos uno debajo de otro. Se miden todos antes de pintar: nada se encima por accidente y el conjunto cae en su lugar."""
    def __init__(self, E, al):
        self.E, self.al, self.it = E, al, []

    def mas(self, w, h, fn, aire=0.0):
        self.it.append((float(w), float(h), fn, float(aire) if self.it else 0.0))
        return self

    def txt(self, B, lf, aire=0.0, **k):
        E = self.E
        return self.mas(B.w, B.h, lambda x, y: texto(E.f, B, x, y, lf, E.P, i=E.i, **k), aire) if B.n else self

    @property
    def w(self): return max([a[0] for a in self.it] or [0])

    @property
    def h(self): return sum(a[1] + a[3] for a in self.it)

    def pon(self, lugar, velo=None, zona=None):
        E = self.E
        x0, y0, x1, y1 = zona or (E.x0, E.y0, E.x1, E.y1 - (E.u * .062 if E.s.get("fuente") or E.s.get("nota") else 0))   # el pie de la fuente tiene su renglón
        w, h = self.w, self.h
        x = x0 if "izq" in lugar else x1 - w if "der" in lugar else (x0 + x1) / 2 - w / 2
        cy = E.cy if zona is None else (y0 + y1) / 2
        y = y0 if "arriba" in lugar else y1 - h if "abajo" in lugar else max(y0, min(cy - h / 2, y1 - h))
        E.velo(x, y, w, h, velo)
        yy = y
        for a, b, fn, g in self.it:
            yy += g
            fn(x + (w - a) / 2 if self.al == "c" else x + w - a if self.al == "r" else x, yy)
            yy += b
        return x, y, w, h


def _acaba(R, P, f, g):
    if not hasattr(R, "_acab"):
        R._acab = {}
    k = json.dumps(P["finish"], sort_keys=True)
    if k not in R._acab:
        while len(R._acab) >= 3:
            R._acab.pop(next(iter(R._acab)))
        R._acab[k] = PE.Finish(R.W, R.H, P["finish"])
    return R._acab[k].apply(np.ascontiguousarray(f), g)


_HUD = {False: (.14, .15, .86, .84), True: (.07, .15, .93, .74)}   # el visor de cámara, en fracción del cuadro (apaisado, vertical)


def _adorno(E):
    """Marca fija del estilo, y solo si el reel la trae o tú la pides ("adorno" en el plano)."""
    f, P, W, H, u, i = E.f, E.P, E.W, E.H, E.u, E.i
    A = E.s.get("adorno", P.get("adorno"))
    if not A or A == "ninguno":
        return f
    A = A if isinstance(A, dict) else {"tipo": A}
    ty, c = A["tipo"], A.get("color", P["apagado"])
    m = u * .05
    y_ab = H - m if not E.v else H * .9
    y_ar = m if not E.v else H * .065
    if ty == "hud":                                            # visor de cámara: marco fino y dos datos
        g = max(1, u * .0018)
        x0, y0, x1, y1 = (q * L for q, L in zip(_HUD[E.v], (W, H, W, H)))
        cm = A.get("marco", P["acento"])
        for a, b, c_, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            linea(f, a, b, c_, d, cm, g, .75)
        t = i / E.R.fps
        px = u * .0215
        et = _palabra(f"{int(t // 60):02d}:{int(t % 60):02d}:{int(t * 24 % 24):02d}", P["etiqueta"]["fuente"], px, .02)
        pinta(f, et["m"], x0 + px * 1.1, y0 - px * 1.75, c)
        if (i // 12) % 2 == 0:
            cv2.circle(f, (int(x0 + px * .35), int(y0 - px * 1.2)), max(2, int(px * .26)), _col(P["acento"]), -1, cv2.LINE_AA)
        if A.get("texto"):
            et = _palabra(A["texto"], P["etiqueta"]["fuente"], px, .02)
            pinta(f, et["m"], x0, y1 + px * .8, c)
    elif ty == "marco":
        g = max(1, u * A.get("grosor", .0016))
        rx0, ry0, rx1, ry1 = m * .8, (m * .8 if not E.v else H * .04), W - m * .8, (H - m * .8 if not E.v else H * .93)
        for a, b, c_, d in ((rx0, ry0, rx1, ry0), (rx1, ry0, rx1, ry1), (rx1, ry1, rx0, ry1), (rx0, ry1, rx0, ry0)):
            linea(f, a, b, c_, d, c, g, A.get("a", .6))
    elif ty == "esquinas":
        for j, t in enumerate(A.get("textos", ["", "", "", ""])[:4]):
            if t:
                et = _palabra(t, P["etiqueta"]["fuente"], u * .0185, .02)
                pinta(f, et["m"], m if j % 2 == 0 else W - m - et["adv"], y_ar if j < 2 else y_ab - u * .02, c)
    elif ty == "franjas":                                      # barras de cine
        h = int(H * A.get("alto", .09)) if not E.v else 0
        if h:
            f[:h] = 0; f[H - h:] = 0
    return f


# ============================================================================= cifras
def _num(v, dec=0, miles=True):
    s = f"{abs(v):,.{dec}f}" if miles else f"{abs(v):.{dec}f}"
    return ("-" if v < 0 else "") + s


def _cifra(E, s, cap, lf, n, maxw=None):
    """Número que cuenta sin bailar: cada dígito ocupa la casilla que tendrá en el número final; unidad y número comparten base.
    -> ([(máscara, x)], ancho de tinta, alto del dígito)."""
    est = E.P["cifra"]
    v, v0, dec = float(s.get("valor", 0)), float(s.get("desde", 0)), int(s.get("decimales", 0))
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / max(n, 1)))
    txt = _num(PE.lerp(v0, v, e) if e < .9995 else v, dec, s.get("miles", True))
    fin = _num(v, dec, s.get("miles", True))
    f_, tr = est["fuente"], est.get("tracking", 0)
    suf, pre = str(s.get("sufijo") or ""), str(s.get("prefijo") or "")
    k = s.get("sufijo_escala", E.P.get("sufijo_escala", .40 if len(suf.strip()) > 1 else .62))
    px = cap / _rel(f_, "cifra")
    while True:
        gs = px * (.15 if suf.startswith(" ") else .05)
        qs, qp = _palabra(suf.strip(), f_, px * k, tr * .5) if suf.strip() else None, _palabra(pre.strip(), f_, px * k) if pre.strip() else None
        pos, x = [], 0.0
        for j, c in enumerate(fin):
            if j:
                x += (_kern(f_, fin[j - 1], c) * (0 if fin[j - 1].isdigit() and c.isdigit() else 1) + tr) * px
            an = _palabra(c, f_, px)["adv"]
            pos.append((x, an)); x += an
        wn = x
        tot = wn + (qs["adv"] + gs if qs else 0) + (qp["adv"] + px * .05 if qp else 0)
        if not maxw or tot <= maxw or px < 20:
            break
        px *= maxw / tot * .995
    out, x = [], 0.0
    if qp:
        out.append((qp, x)); x += qp["adv"] + px * .05
    extra = 0.0
    for j in range(len(txt)):                                  # de derecha a izquierda: la unidad no se mueve
        c = txt[len(txt) - 1 - j]
        q = _palabra(c, f_, px)
        if j < len(pos):
            px0, an = pos[len(pos) - 1 - j]
        else:
            extra += q["adv"] + tr * px; px0, an = -extra, q["adv"]
        out.append((q, x + px0 + (an - q["adv"]) / 2))
    ini = 1 if qp else 0
    out[ini:] = out[ini:][::-1]
    if qs:
        out.append((qs, x + wn + gs))
    izq = _palabra(fin[0] if not qp else pre.strip(), f_, px if not qp else px * k)["x0"] + 3
    return [(q, dx - izq) for q, dx in out], tot - izq, px * _rel(f_, "cifra")


_DG = {}


def _degradado(W, H, y0, y1, c0, c1):
    """Cuadro con un degradado vertical entre y0 y y1 (para dar cuerpo a una cifra)."""
    k = (W, H, int(y0), int(y1), str(c0), str(c1))
    if k not in _DG:
        if len(_DG) > 12:
            _DG.clear()
        m = np.clip((np.arange(H, dtype=np.float32) - y0) / max(y1 - y0, 1), 0, 1)[:, None]
        _DG[k] = cv2.resize(_nivel(m, c0, c1), (W, H), interpolation=cv2.INTER_NEAREST)
    return _DG[k]


def _pinta_cifra(E, out, x, yb, cap, lf, a=1.0, col=None, relleno=None):
    """yb = línea base. relleno: "relieve" (cae en sombra hacia abajo), "toma" (se ve la toma dentro) o nada (tinta lisa)."""
    P, u = E.P, E.u
    relleno = relleno or E.s.get("relleno", P.get("cifra_relleno"))
    c = col or E.s.get("color") or P.get("color_cifra") or P["tinta"]
    pl = c
    if relleno == "toma" and E.viva is not None:
        pl = cv2.convertScaleAbs(E.viva, alpha=1.25, beta=34)
    elif relleno in ("relieve", "toma"):
        pl = _degradado(E.W, E.H, yb - cap, yb, c, _mezcla(c, P["fondo"].get("color", "#000000"), .40))
    tipo = P["entra"]
    al = P.get("cifra_alfa", 1.0) * a
    e = PE.EASE["out"](PE.clamp((lf + 1) / 9))
    if e <= 0:
        return
    for j, (q, dx) in enumerate(out):
        X, Y = x + dx + q["x0"], yb - q["bl"]
        h = max(q["h"], 4)
        if P.get("sombra"):
            sm = max(cap * .10, 1.6); pd = int(sm * 3)
            pinta(E.f, _guarda_m(q, sm, pd), X - pd, Y - pd + sm * .25, "#000000", al * P["sombra"] * .9 * e)
        if P.get("halo"):
            suma_luz(E.f, q["m"], X, Y, P.get("color_halo", c), max(cap * .15, 3), al * P["halo"] * e)
        if P.get("contorno"):
            g_ = max(2, int(cap * .045))
            mo = cv2.dilate(cv2.copyMakeBorder(q["m"], g_, g_, g_, g_, cv2.BORDER_CONSTANT), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g_ + 1, 2 * g_ + 1)))
            pinta(E.f, mo, X - g_, Y - g_, P["contorno"], al * e)
        if tipo in ("sube", "ventanas", "falla", "tinta", "trazo", "parpadeo"):
            _entra(E.f, dict(sp=q), x + dx, yb, pl, int(lf), tipo, E.seed + j, u, P, al)
        elif tipo in ("corte", "maquina", "sello"):
            pinta(E.f, q["m"], X, Y, pl, al)
        else:                                                  # sale de foco a foco mientras cuenta
            sg = (1 - e) * cap * .10
            if sg > .7:
                pd = int(sg * 3) + 1
                pinta(E.f, cv2.GaussianBlur(cv2.copyMakeBorder(q["m"], pd, pd, pd, pd, cv2.BORDER_CONSTANT), (0, 0), sg), X - pd, Y - pd, pl, al * min(1, e * 1.2))
            else:
                pinta(E.f, q["m"], X, Y, pl, al)


def _acento_texto(P):
    """El acento si se lee sobre el fondo de la piel; si no (amarillo sobre crema), la tinta."""
    a, b = _luz(P["acento"]) ** 2.2 + .05, _luz(P["fondo"].get("color", "#000000")) ** 2.2 + .05
    return P["acento"] if max(a, b) / min(a, b) >= 2.1 else P["tinta"]


def _tinta_sobre(col):
    return "#0b0b0c" if _luz(col) > .5 else "#ffffff"


def _g(E, j):
    """golpes por palabra de la sección j, si los dieron: "golpes": [[...], [...]] o [...] para la primera."""
    G = E.G
    if not G:
        return None
    if isinstance(G[0], (list, tuple)):
        return G[j] if j < len(G) else None
    return G if j == 0 else None


def _pista(E, k=.24):
    """Tono de lo que acompaña (riel de una barra, puntos apagados): la tinta, muy bajita."""
    P = E.P
    return P["pista"] if P.get("pista") else _mezcla(P["fondo"].get("color", "#000000"), P["tinta"], k + (.10 if E.viva is not None else 0))


def _riel(E, x, y, w, frac, lf, n, g=None):
    """Medidor de una línea: riel de un pelo y la parte llena apenas más gruesa, con su tope."""
    P, u = E.P, E.u
    g = g or max(2.0, u * .0042)
    a = PE.EASE["out_expo"](PE.clamp((lf + 1) / 14)); e = PE.EASE["out_expo"](PE.clamp((lf + 1) / max(n, 1)))
    if a <= 0:
        return
    col = P.get("color_dato", P["acento"])
    if P["paso"] > 1:                                          # a mano: dos trazos de plumón
        sd = E.i // (P["paso"] * 2) % 3
        trazo(E.f, [(x, y), (x + w, y)], _pista(E, .30), max(1.6, g * .55), a, 4 + sd)
        trazo(E.f, [(x, y), (x + w * frac, y)], col, g * 1.5, e, 9 + sd, 1, P["enfasis"].get("seco", 0))
        return
    rect(E.f, x, y - g * .2, x + w * a, y + g * .2, _pista(E, .34))
    rect(E.f, x, y - g / 2, x + w * frac * e, y + g / 2, col)
    if frac < .995:
        rect(E.f, x + w * frac * e - g * .3, y - g * 1.7, x + w * frac * e + g * .3, y + g * 1.7, col, a)


# ============================================================================= piezas de datos
def bl_dato(R, s, i, k):
    """Una cifra que manda y una frase chica. valor, desde, decimales, prefijo, sufijo, texto (*énfasis*), etiqueta, fuente.
    forma: "pila" (cifra y debajo su frase) | "lado" (la frase cuelga a la derecha) | "fila" (etiqueta · cifra · texto en un renglón) |
           "esquinas" (la frase arriba a la izquierda, la cifra abajo a la derecha, una línea las une)
    grafica: "barra" | "puntos" | "anillo" | null, de: 100 (total de la gráfica). relleno: "relieve" | "toma"."""
    E = _Esc(R, s, i, k); P, u = E.P, E.u
    g = s.get("grafica")
    n = min(E.D * .40, 26)
    frac = PE.clamp((float(s.get("valor", 0)) if "parte" not in s else float(s["parte"])) / float(s.get("de", 100)))
    lf = E.lf(E.ini)
    lug, al = E.lugar()
    forma = s.get("forma") or ("pila" if g or E.v else P.get("dato", "pila"))
    gol = _g(E, 0)
    if forma == "fila" and not E.v:
        Ba, Bb = (E.bloque(s.get(q), "apoyo", E.cap("apoyo") * 1.45, E.ancho * .34, 1, "l") for q in ("etiqueta", "texto"))
        aire = u * .062
        out, w, cap = _cifra(E, s, E.cap("cifra") * P.get("fila_cifra", .50), lf - 3, n, E.ancho * .6)
        tot = w + (Ba.w + aire if Ba.n else 0) + (Bb.w + aire if Bb.n else 0)
        if tot <= E.ancho:
            yb = E.cy + cap / 2; x = E.cx - tot / 2
            E.velo(x, yb - cap, tot, cap)
            if Ba.n:
                texto(E.f, Ba, x, yb - Ba.ps[0]["y"], lf, P, None, 2, seed=1, i=E.i); x += Ba.w + aire
            _pinta_cifra(E, out, x, yb, cap, lf - 3); x += w + aire
            if Bb.n:
                texto(E.f, Bb, x, yb - Bb.ps[0]["y"], lf - 9, P, gol, 2, seed=2, i=E.i)
            E.fuente(s.get("fuente"), "c")
            return E.fin()
        forma = "pila"
    if forma == "esquinas":
        Ba = E.bloque(s.get("texto"), "frase", E.cap("frase") * 1.02, E.ancho * (.9 if E.v else .46), 4, "l")
        out, w, cap = _cifra(E, s, E.cap("cifra") * .74, lf - 6, n, E.ancho * .8)
        Be = E.bloque(s.get("etiqueta"), "apoyo", None, E.ancho * .5, 2, "r")
        yb = E.y1 - (Be.h + u * .03 if Be.n else 0)
        E.velo(E.x0, E.y0, Ba.w, Ba.h); E.velo(E.x1 - w, yb - cap, w, cap)
        texto(E.f, Ba, E.x0, E.y0, lf, P, gol, 2.2, seed=E.seed, i=E.i)
        e = PE.EASE["inout"](PE.clamp((lf - 5) / 16))
        yl = yb - cap * .5
        linea(E.f, E.x0, yl, E.x0 + (E.x1 - w - u * .045 - E.x0) * e, yl, P["acento"], max(1, u * .0018), .8)
        _pinta_cifra(E, out, E.x1 - w, yb, cap, lf - 10)
        if Be.n:
            texto(E.f, Be, E.x1 - Be.w, yb + u * .03, lf - 14, P, None, 1.4, seed=5, i=E.i)
        E.fuente(s.get("fuente"))
        return E.fin()
    if forma == "lado" and not E.v:
        out, w, cap = _cifra(E, s, E.cap("cifra"), lf, n, E.ancho * .7)
        Bt = E.bloque(s.get("texto"), "apoyo", E.cap("apoyo") * 1.12, E.columna("apoyo", 23), 3, "l")
        aire = u * .034
        tot = w + (aire + Bt.w if Bt.n else 0)
        x = E.x0 if "izq" in lug else E.x1 - tot if "der" in lug else E.cx - w * .5 - (Bt.w * .28 if Bt.n else 0)
        yb = (E.y1 if "abajo" in lug else E.y0 + cap if "arriba" in lug else E.cy + cap / 2)
        E.velo(x, yb - cap, tot, cap)
        if s.get("etiqueta"):
            Be = E.bloque(s["etiqueta"], "etiqueta", None, E.ancho * .6, 1, "l", sin_enfasis=True)
            texto(E.f, Be, x, yb - cap - u * .034 - Be.h, 99, P, col=P["apagado"], a=PE.clamp((lf + 1) / 8), entra="corte", sin_enf=True, i=E.i)
        _pinta_cifra(E, out, x, yb, cap, lf)
        texto(E.f, Bt, x + w + aire, yb - cap / 2 - Bt.h / 2 + Bt.px * .03, lf - 8, P, gol, 1.8, seed=E.seed, i=E.i)
        E.fuente(s.get("fuente"), al)
        return E.fin()
    # pila
    A = _Pila(E, al)
    ra = u * (.165 if E.v else .150) if g == "anillo" else 0
    if s.get("etiqueta") and not ra:
        Be = E.bloque(s["etiqueta"], "etiqueta", None, E.ancho * .8, 1, al, sin_enfasis=True)
        A.mas(Be.w, Be.h, lambda x, y: texto(E.f, Be, x, y, 99, P, col=P["apagado"], a=PE.clamp((lf + 1) / 8), entra="corte", sin_enf=True, i=E.i))
    if ra:
        return _dato_anillo(E, s, ra, frac, lf, n, lug, gol)
    out, w, cap = _cifra(E, s, E.cap("cifra") * (.82 if g == "puntos" and not E.v else 1), lf, n, E.ancho * (1 if E.v else .82))
    A.mas(w, cap, lambda x, y: _pinta_cifra(E, out, x, y + cap, cap, lf), u * .036)
    if g == "barra":
        wb = max(w, min(E.ancho, u * (.62 if E.v else .52)))
        A.mas(wb, u * .004, lambda x, y: _riel(E, x, y + u * .002, wb, frac, lf - 3, n), u * .052)
    elif g == "puntos":
        cols, rows = (25, 4) if E.v else (50, 2)
        pz = E.ancho / cols if E.v else u * .0165
        A.mas(pz * (cols - 1) + pz * .5, pz * (rows - 1) + pz * .5, lambda x, y: _puntos(E, x, y, pz, cols, rows, frac, lf - 3, n), u * .055)
    Bt = E.bloque(s.get("texto"), "apoyo", None, E.columna("apoyo", 29), 3, al)
    A.txt(Bt, lf - 7, u * .046, golpes=gol, cada=1.8, seed=E.seed)
    A.pon(lug)
    E.fuente(s.get("fuente"), al)
    return E.fin()


def _dato_anillo(E, s, r, frac, lf, n, lug, gol):
    """Anillo delgado con la cifra adentro; del borde sale una guía de un pelo hasta su frase."""
    P, u, f = E.P, E.u, E.f
    g = max(2.0, u * .0068)
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / max(n, 1)))
    out, w, cap = _cifra(E, s, min(E.cap("cifra") * .36, r * .62), lf, n, r * 1.35)
    Bt = E.bloque(s.get("texto"), "apoyo", None, E.columna("apoyo", 24), 3, "c" if E.v else "l")
    guia = u * .105
    if E.v:
        tot = 2 * r + guia + Bt.h
        cx, cy = E.cx, max(E.y0, E.cy - tot / 2) + r
        xt, yt = E.cx - Bt.w / 2, cy + r + guia
        E.velo(E.cx - max(r, Bt.w / 2), cy - r, max(2 * r, Bt.w), tot)
    else:
        tot = 2 * r + guia + Bt.w
        x = E.x0 if "izq" in lug else E.x1 - tot if "der" in lug else E.cx - tot / 2
        cy = E.y1 - r if "abajo" in lug else E.y0 + r if "arriba" in lug else E.cy
        cx = x + r
        xt, yt = cx + r + guia, cy - Bt.h / 2
        E.velo(x, cy - r, tot, 2 * r)
    T = 2 * int(r + g + 3)
    c = T / 2
    def arco(a0, a1, gr):
        m = np.zeros((T, T), np.uint8)
        cv2.ellipse(m, (int(c * 16), int(c * 16)), (int(r * 16), int(r * 16)), 0, a0, a1, 255, max(1, int(round(gr))), cv2.LINE_AA, 4)
        return m
    pinta(f, arco(-90, 270, max(1.0, g * .34)), cx - c, cy - c, _pista(E, .36), PE.clamp((lf + 1) / 8))
    col = P.get("color_dato", P["acento"])
    if frac * e > .004:
        m = arco(-90, -90 + 360 * frac * e, g)
        if P.get("halo") or P["enfasis"]["tipo"] == "resplandor":
            suma_luz(f, m, cx - c, cy - c, col, u * .016, .55)
        pinta(f, m, cx - c, cy - c, col)
    _pinta_cifra(E, out, cx - w / 2, cy + cap / 2, cap, lf)
    if Bt.n:
        eg = PE.EASE["out_expo"](PE.clamp((lf - 5) / 14)); m = u * .02
        gl = max(1, u * .0016)
        if E.v:
            linea(f, cx, cy + r + m, cx, cy + r + m + (guia - 2 * m) * eg, _pista(E, .6), gl)
        else:
            linea(f, cx + r + m, cy, cx + r + m + (guia - 2 * m) * eg, cy, _pista(E, .6), gl)
        texto(f, Bt, xt, yt, lf - 10, P, gol, 1.8, seed=E.seed, i=E.i)
    if s.get("etiqueta"):
        Be = E.bloque(s["etiqueta"], "etiqueta", None, E.ancho * .8, 1, "l", sin_enfasis=True)
        texto(f, Be, (E.cx - Be.w / 2) if E.v else xt, (cy - r - u * .05 - Be.h) if E.v else yt - u * .03 - Be.h, 99, P, col=P["apagado"], a=PE.clamp((lf + 1) / 8), entra="corte", sin_enf=True, i=E.i)
    E.fuente(s.get("fuente"), "c" if E.v else "l")
    return E.fin()


def _puntos(E, x, y, pz, cols, rows, frac, lf, n):
    """Cien puntos chicos en renglones: cuántos de cada cien."""
    P, f = E.P, E.f
    r = pz * .235
    enc = int(round(frac * 100))
    col = P.get("color_dato", P["acento"])
    apa = _pista(E, .30)
    for j in range(cols * rows):
        c_, r_ = j // rows, j % rows                           # se llenan por columnas: se lee como un medidor
        a = PE.EASE["out"](PE.clamp((lf - c_ * 8.0 / cols + 1) / 5))
        if a <= 0:
            continue
        b = PE.EASE["out"](PE.clamp((lf - 6 - j * (n / 100.0) + 1) / 4)) if j < enc else 0
        X, Y = x + (c_ + .25) * pz, y + (r_ + .25) * pz
        rr = r * (.72 + .28 * b) * a
        cv2.circle(f, (int(X * 16), int(Y * 16)), int(rr * 16), _mezcla(apa, col, b), -1, cv2.LINE_AA, 4)


def _mitad(E, d, tm, W2, H2, i, dur, luz):
    """Una toma en su mitad del cuadro, con la luz de la piel."""
    f = _viva(E.P, tm, i, dur, _Marco(E.R, W2, H2))
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    f = cv2.addWeighted(f, E.P["toma"].get("sat", .9), cv2.merge([g, g, g]), 1 - E.P["toma"].get("sat", .9), 0)
    return cv2.convertScaleAbs(f, alpha=luz)


class _Marco:
    """El mismo motor, pero dibujando la toma en un recuadro de otro tamaño."""
    def __init__(self, R, W, H): self.R, self.W, self.H, self.fps = R, W, H, R.fps
    def plate(self, sp, i, dur): return self.R.plate(sp, i, dur, W=self.W, H=self.H)


def bl_comparacion(R, s, i, k):
    """Dos cosas frente a frente. a, b: {"valor", "prefijo", "sufijo", "decimales", "texto", "toma"}; cuando (0–1): en qué momento llega b.
    Con "toma" en cada lado, el cuadro se parte en dos tomas; sin tomas, la primera cifra se apaga y la segunda entra más grande.
    modo: "barras" las pone como barras. titulo, fuente."""
    A, B = s["a"], s["b"]
    if s.get("modo") == "barras":
        E = _Esc(R, s, i, k)
        return _barras_h(E, [dict(A), dict(B, clave=True)], s.get("titulo"), s.get("fuente"), min(E.D * .4, 26))
    par = bool(A.get("toma") or B.get("toma"))
    E = _Esc(R, dict(s, toma=None) if par else s, i, k); P, u, W, H, f = E.P, E.u, E.W, E.H, E.f
    n = min(E.D * .34, 22)
    corte = E.D * s.get("cuando", .36)
    q = PE.EASE["inout"](PE.clamp((E.lf(corte) + 1) / 12))
    ta = E.lf(5 if par else E.ini)
    tb = E.lf(corte + (9 if par else 3))

    def pila(d, al, cap, lf, a=1.0, col=None, capt=None):
        """cifra y su frase como una pila lista para poner"""
        S = _Pila(E, al)
        if "valor" in d:
            out, w, c = _cifra(E, d, cap, lf, n, (W * .40 if not E.v else E.ancho))
            S.mas(w, c, lambda x, y: _pinta_cifra(E, out, x, y + c, c, lf, a, col=col))
        t = d.get("texto", "")
        Bt = E.bloque(t, "apoyo" if "valor" in d else "frase", capt, (W * .36 if not E.v else E.ancho * .9), 3, al, sin_enfasis=True)
        S.txt(Bt, lf - 5, u * .034, golpes=None, cada=1.6, a=a, sin_enf=True, seed=E.seed)
        return S

    if par:
        P = E.P = dict(P, sombra=.5)
        m = u * .075
        if E.v:
            yc = H - H / 2 * q
            hh = H // 2
            fa = _mitad(E, A, A.get("toma") or B["toma"], W, H, i, E.dur, PE.lerp(.80, .46, q))
            y0 = int(max(0, (H - yc) * .5))                    # la toma de arriba se recorre para que su centro siga a la vista
            f[:int(yc)] = fa[y0:y0 + int(yc)]
            if q > 0:
                fb = _mitad(E, B, B.get("toma") or A["toma"], W, hh, max(0, i - int(corte * E.seg)), E.dur, .84)
                h_ = H - int(yc)
                f[int(yc):] = fb[:h_] if h_ <= hh else cv2.resize(fb, (W, h_))
                rect(f, 0, yc - max(1.5, u * .0022), W, yc + max(1.5, u * .0022), "#060606")
            zA, zB = (E.x0, H * .10, E.x1, PE.lerp(E.y1, H / 2 - u * .07, q)), (E.x0, H / 2, E.x1, E.y1 + H * .02)
        else:
            xc = W - W / 2 * q
            ww = W // 2
            fa = _mitad(E, A, A.get("toma") or B["toma"], W, H, i, E.dur, PE.lerp(.80, .46, q))
            x0 = int(max(0, (W - xc) * .5))
            f[:, :int(xc)] = fa[:, x0:x0 + int(xc)]
            if q > 0:
                fb = _mitad(E, B, B.get("toma") or A["toma"], ww, H, max(0, i - int(corte * E.seg)), E.dur, .84)
                w_ = W - int(xc)
                f[:, int(xc):] = fb[:, :w_] if w_ <= ww else cv2.resize(fb, (w_, H))
                rect(f, xc - max(1.5, u * .0022), 0, xc + max(1.5, u * .0022), H, "#060606")
            zA, zB = (E.x0, E.y0, W / 2 - m, E.y1), (W / 2 + m, E.y0, E.x1, E.y1)
        E.f = f = np.ascontiguousarray(f); E.viva = f
        cap = E.cap("cifra") * (.62 if E.v else .60)
        lu = s.get("lugar", "abajo-izq")
        pila(A, "l", cap, ta, PE.lerp(1, .72, q)).pon(lu, .40, zA)
        if tb >= 0:
            pila(B, "l", cap, tb).pon(lu, .34, zB)
        if s.get("titulo"):
            Bt = E.bloque(s["titulo"], "etiqueta", None, E.ancho, 1, "l", sin_enfasis=True)
            texto(f, Bt, E.x0, E.y0, 99, P, col=P["tinta"], a=PE.clamp((ta + 1) / 8), entra="corte", sin_enf=True, i=E.i)
        if s.get("fuente") and not E.v:
            Bf = E.bloque(s["fuente"], "etiqueta", E.cap("etiqueta") * .92, E.ancho, 1, "l", sin_enfasis=True)
            texto(f, Bf, E.x1 - Bf.w, E.y0, 99, P, col=P["apagado"], a=PE.clamp((tb + 1) / 8), entra="corte", sin_enf=True, i=E.i)
        elif s.get("fuente"):
            Bf = E.bloque(s["fuente"], "etiqueta", E.cap("etiqueta") * .92, E.ancho, 1, "l", sin_enfasis=True)
            texto(f, Bf, E.x0, E.y0, 99, P, col=P["apagado"], a=PE.clamp((tb + 1) / 8), entra="corte", sin_enf=True, i=E.i)
        return E.fin()
    # sin tomas: la primera se apaga, la segunda entra más grande sobre la misma base
    c1, c2 = E.cap("cifra") * .50, E.cap("cifra") * .92
    gris = _mezcla(P["fondo"].get("color", "#000000"), P["tinta"], PE.lerp(1, .46, q))
    SA = pila(A, "l", c1, ta, 1, gris); SB = pila(B, "l", c2, tb)
    if E.v:
        tot = SA.h + SB.h + u * .20
        y = max(E.y0, E.cy - tot / 2)
        x = E.x0 if E.al == "l" else E.cx - max(SA.w, SB.w) / 2
        E.velo(x, y, max(SA.w, SB.w), tot)
        SA.pon("arriba-izq", 0, (x, y, E.x1, y + SA.h))
        yl = y + SA.h + u * .10
        linea(f, x, yl, x + (E.x1 - x) * q, yl, _pista(E, .34), max(1, u * .0018))
        if tb >= 0:
            SB.pon("arriba-izq", 0, (x, y + SA.h + u * .20, E.x1, E.y1))
    else:
        aire = u * .16
        tot = SA.w + SB.w + 2 * aire
        x = E.cx - tot / 2 if E.al == "c" else E.x0
        ya, yb = SA.it[0][1], SB.it[0][1]                      # comparten línea base
        base = E.cy + yb * .42
        E.velo(x, base - yb, tot, yb + u * .1)
        SA.pon("arriba-izq", 0, (x, base - ya, x + SA.w, base + H))
        xl = x + SA.w + aire
        linea(f, xl, base - yb * .5 - yb * .62 * q, xl, base - yb * .5 + yb * .86 * q, _pista(E, .34), max(1, u * .0018))
        if tb >= 0:
            SB.pon("arriba-izq", 0, (xl + aire, base - yb, xl + aire + SB.w, base + H))
    if s.get("titulo"):
        Bt = E.bloque(s["titulo"], "etiqueta", None, E.ancho, 1, "l", sin_enfasis=True)
        texto(f, Bt, E.x0 if E.al == "l" else E.cx - Bt.w / 2, E.y0, 99, P, col=P["apagado"], a=PE.clamp((ta + 1) / 8), entra="corte", sin_enf=True, i=E.i)
    E.fuente(s.get("fuente"), E.al)
    return E.fin()


def _barras_h(E, items, titulo, fuente, n):
    """Gráfica de periódico: nombre a la izquierda, valor a la derecha y una línea que crece debajo. Solo la que importa lleva color."""
    P, u, f = E.P, E.u, E.f
    lug, al = E.lugar("izq")
    al = "l"
    mx = float(E.s.get("de") or max(abs(float(d.get("valor", 0))) for d in items) or 1)
    clave = next((j for j, d in enumerate(items) if d.get("clave")), max(range(len(items)), key=lambda q: float(items[q].get("valor", 0))))
    w = E.ancho if E.v else E.ancho * E.s.get("ancho", .52)
    A = _Pila(E, al)
    Bt = E.bloque(titulo, "frase", E.cap("frase") * .86, w, 3 if E.v else 2, al)
    A.txt(Bt, E.lf(E.ini), golpes=_g(E, 0) if E.G and isinstance(E.G[0], (list, tuple)) else None, cada=1.6, seed=E.seed)
    G = E.G if E.G and not isinstance(E.G[0], (list, tuple)) else None
    ct = E.cap("apoyo") * .94
    for j, d in enumerate(items):
        lf = E.lf(G[j] if G and j < len(G) else E.ini + 7 + j * 5)
        es = j == clave
        Bl = E.bloque(d.get("texto", ""), "apoyo", ct, w * .7, 1, "l", sin_enfasis=True)
        out, wv, cap = _cifra(E, d, ct * 1.18, lf, n, w * .4)
        tono = P["tinta"] if es else _mezcla(P["fondo"].get("color", "#000000"), P["tinta"], .66 if E.viva is None else .78)
        frac = PE.clamp(abs(float(d.get("valor", 0))) / mx)

        def fila(x, y, lf=lf, es=es, Bl=Bl, out=out, wv=wv, cap=cap, tono=tono, frac=frac, j=j):
            if lf < 0:
                return
            yb = y + Bl.ps[0]["y"] if Bl.ps else y + cap
            texto(f, Bl, x, y, lf, P, None, 1.2, col=tono, sin_enf=True, seed=j, i=E.i)
            Q = E.P; E.P = dict(P, halo=0, contorno=None, cifra_relleno=None, sombra=P.get("sombra", 0))
            _pinta_cifra(E, out, x + w - wv, yb, cap, lf, col=tono); E.P = Q
            yr = yb + u * .024
            e = PE.EASE["out_expo"](PE.clamp((lf + 1) / max(n, 1)))
            g = max(1.6, u * (.0062 if es else .0026))
            if P["paso"] > 1:
                trazo(f, [(x, yr), (x + w * frac, yr)], P.get("color_dato", P["acento"]) if es else _pista(E, .62), g * 1.25, e, 20 + j * 3 + E.i // (P["paso"] * 2) % 3, 1, .25 if es else .4)
            else:
                rect(f, x, yr - max(.5, u * .0005), x + w * PE.clamp((lf + 1) / 8), yr + max(.5, u * .0005), _pista(E, .26))
                rect(f, x, yr - g / 2, x + w * frac * e, yr + g / 2, P.get("color_dato", P["acento"]) if es else _pista(E, .62))
        A.mas(w, (Bl.ps[0]["y"] if Bl.ps else cap) + u * .030, fila, u * (.066 if j == 0 and Bt.n else .040 if not E.v else .056))
    A.pon(lug)
    E.fuente(fuente)
    return E.fin()


def bl_barras(R, s, i, k):
    """Barras de una línea. titulo, items: [{"texto", "valor", "sufijo", "clave": true, "toma"}], de (el total; si no, el mayor), fuente.
    Si un renglón trae "toma", el fondo corta a ella cuando entra ese renglón. golpes: cuadro de cada renglón."""
    its = s["items"]; n = len(its); G = s.get("golpes"); seg = R.fps / 24.0; D = s["dur"] / seg
    tomas = [d.get("toma") for d in its]
    if G and not isinstance(G[0], (list, tuple)):
        T = [g / seg for g in G[:n]] + [G[-1] / seg] * (n - len(G))
    elif any(tomas):
        T = [6 + j * (D * .66 / n) for j in range(n)]
    else:
        return _barras_h(_Esc(R, s, i, k), its, s.get("titulo"), s.get("fuente"), min(D * .35, 24))
    E, _ = _por_paso(R, s, i, k, T, tomas); E.G = T
    return _barras_h(E, its, s.get("titulo"), s.get("fuente"), min(D * .30, 18))


def bl_linea(R, s, i, k):
    """Línea de tiempo que la cámara recorre. hitos: [{"cuando": "1997", "texto": "...", "toma": {...}}]; golpes: cuadro en que llega cada hito.
    Si un hito trae "toma", al llegar a él el fondo corta a esa toma."""
    hs = s["hitos"]; n = len(hs)
    seg = R.fps / 24.0
    D = s["dur"] / seg
    G = s.get("golpes")
    T = [g / seg for g in G[:n]] if G and not isinstance(G[0], (list, tuple)) else [4 + j * (D * .90 / n) for j in range(n)]
    T += [T[-1]] * (n - len(T))
    t = i / seg
    E, _ = _por_paso(R, s, i, k, T, [h.get("toma") for h in hs]); tm = E.tm
    P, u, f, W, H = E.P, E.u, E.f, E.W, E.H
    pos = sum(PE.EASE["inout"](PE.clamp((t - T[j] + 8) / 13)) for j in range(1, n))
    riel = _pista(E, .42)
    g = max(1.2, u * .0018)
    ca, ct = E.cap("cifra") * .50, E.cap("apoyo")
    est = dict(P["cifra"], rol="cifra", sin_enfasis=True)
    Ba = [maqueta(h["cuando"], P, est, E.ancho * .9, H, ca / _rel(est["fuente"], "cifra"), 14, 1, "l") for h in hs]
    Bt = [E.bloque(h["texto"], "apoyo", ct, E.columna("apoyo", 25) if not E.v else E.ancho * .82, 3, "l") for h in hs]
    if E.v:
        xl = E.x0 + u * .006
        paso = max([u * .30] + [Ba[j].h + u * .036 + Bt[j].h + u * .14 for j in range(n)])
        y_ = PE.lerp(E.y0 + u * .10, E.cy - u * .02, pos / max(n - 1, 1))
        org = lambda j: y_ + (j - pos) * paso
        E.velo(xl, org(pos) - ca * .6, E.ancho * .8, paso * .8)
        linea(f, xl, 0, xl, H * PE.EASE["out"](PE.clamp((t + 1) / 14)), riel, g)
        linea(f, xl, 0, xl, org(min(pos, n - 1)), P["tinta"], g * 1.5, .9)
    else:
        yl = H * s.get("altura", .60)
        paso = max(W * .40, max(max(a.w, b.w) for a, b in zip(Ba, Bt)) + u * .16)
        x_ = PE.lerp(E.x0, E.x0 + E.ancho * .16, pos / max(n - 1, 1))
        org = lambda j: x_ + (j - pos) * paso
        E.velo(E.x0, yl - ca * 1.6, E.ancho * .5, ca * 1.6 + u * .16)
        linea(f, 0, yl, W * PE.EASE["out"](PE.clamp((t + 1) / 12)), yl, riel, g)
        linea(f, 0, yl, org(min(pos, n - 1)), yl, P["tinta"], g * 1.5, .9)
        for q in range(-12, n * 12 + 24):                      # graduación fina, como una regla
            x = org(q / 12)
            if 0 < x < W and q % 12:
                linea(f, x, yl, x, yl + u * (.011 if q % 6 else .017), riel, max(1, g * .7), .8)
    for j, h in enumerate(hs):
        lf = E.lf(T[j] - 1 + (4 if j == 0 and tm else 0))
        c = org(j)
        if (c < -W * .6 or c > W * 1.2) if not E.v else (c < -H * .3 or c > H * 1.1):
            continue
        viva = PE.clamp(1 - abs(j - pos) * 1.5)
        a = (.30 + .70 * viva) if lf >= 0 else 0
        if E.v:                                                # al salir por arriba se apaga antes de tocar el título o la orilla
            a *= PE.clamp((c - Ba[j].h - (E.y0 * .84 + E.cap("etiqueta") * 2.2 if s.get("titulo") else H * .05)) / (u * .10))
        X, Y = (xl, c) if E.v else (c, yl)
        r = u * .0052
        col = P["acento"] if lf >= 0 and viva > .4 else riel if lf < 0 else _mezcla(P["fondo"].get("color", "#000"), P["tinta"], .6)
        cv2.circle(f, (int(X * 16), int(Y * 16)), int(r * (1.5 if viva > .4 and lf >= 0 else 1) * 16), _col(col), -1, cv2.LINE_AA, 4)
        if lf < 0:
            continue
        if E.v:
            x = xl + u * .062
            texto(f, Ba[j], x, Y - Ba[j].h * .5, lf, P, None, 1, col=P.get("color_cifra", P["tinta"]), a=a, sin_enf=True, seed=j, i=E.i)
            texto(f, Bt[j], x, Y + Ba[j].h * .5 + u * .036, lf - 4, P, None, 1.5, a=a, seed=j + 40, i=E.i)
        else:
            texto(f, Ba[j], X, Y - u * .042 - Ba[j].h, lf, P, None, 1, col=P.get("color_cifra", P["tinta"]), a=a, sin_enf=True, seed=j, i=E.i)
            texto(f, Bt[j], X, Y + u * .046, lf - 4, P, None, 1.5, a=a, seed=j + 40, i=E.i)
    if s.get("titulo"):
        B = E.bloque(s["titulo"], "etiqueta", None, E.ancho, 1, "l", sin_enfasis=True)
        texto(f, B, E.x0 if not E.v else xl + u * .062, E.y0 if not E.v else E.y0 * .84, 99, P, col=P["apagado"], a=PE.clamp((t + 1) / 8), entra="corte", sin_enf=True, i=E.i)
    if not E.v:
        E.fuente(s.get("fuente"))
    return E.fin()


# ============================================================================= piezas de voz
def bl_cita(R, s, i, k):
    """Frase con autor. texto (*énfasis*), autor, cargo, comillas: true. Sobre una "toma" (o "retrato", que es lo mismo) y donde haya aire."""
    if s.get("retrato") and not s.get("toma"):
        s = dict(s, toma=s["retrato"]); s.setdefault("lugar", "abajo-izq" if PE.fmt(R.W, R.H) == "v" else "izq")
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    lug, al = E.lugar()
    t = str(s.get("texto", ""))
    com = s.get("comillas", True)
    if com:
        t = "“" + t + "”"
    nn = len(_tokens(t))
    cap = E.cap("frase") * (1.12 if nn <= 6 else 1 if nn <= 14 else .86)
    B = E.bloque(t, "frase", cap, min(E.ancho * (1 if E.v else .74), cap * 17), 7 if E.v else 5, al)
    cuelga = _glifo(P["titular"]["fuente"], B.px, "“")[4] if com and al == "l" and not str(s.get("texto", "")).startswith("*") else 0      # la comilla cuelga en el margen
    cada = PE.clamp(E.D * .46 / max(B.n, 1), 1.2, 5)
    lf = E.lf(E.ini)
    A = _Pila(E, al)
    gol = _g(E, 0)
    A.mas(B.w - cuelga, B.h, lambda x, y: texto(f, B, x - cuelga, y, lf, P, gol, cada, seed=E.seed, i=E.i))
    if s.get("autor"):
        la = lf - min((max(gol) if gol else B.n * cada) + 5, E.D * .62)
        ce = E.cap("etiqueta") * 1.18
        Ba = E.bloque(s["autor"], "etiqueta", ce, E.ancho * .8, 1, "l", sin_enfasis=True)
        Bc = E.bloque(s.get("cargo"), "etiqueta", ce, E.ancho * .6, 1, "l", sin_enfasis=True)
        wl, aire = u * .036, u * .018
        w = wl + aire + Ba.w + (aire + Bc.w if Bc.n else 0)

        def firma(x, y):
            if la < 0:
                return
            e = PE.EASE["out_expo"](PE.clamp((la + 1) / 12)); q = PE.clamp((la + 1) / 7)
            linea(f, x, y + Ba.h * .56, x + wl * e, y + Ba.h * .56, P["acento"], max(1, u * .0022))
            texto(f, Ba, x + wl + aire, y, 99, P, col=P["tinta"], a=q, entra="corte", sin_enf=True, i=E.i)
            if Bc.n:
                texto(f, Bc, x + wl + aire + Ba.w + aire, y, 99, P, col=P["apagado"], a=q, entra="corte", sin_enf=True, i=E.i)
        A.mas(w, Ba.h, firma, u * .052)
    A.pon(lug)
    return E.fin()


def bl_pregunta(R, s, i, k):
    """Una pregunta sobre la toma. texto (*énfasis*), etiqueta. respuesta (opcional): en el cuadro `cuando` el cuadro corta a negro
    (o a "toma_respuesta") y la respuesta queda sola, chica y al centro."""
    res = s.get("respuesta")
    seg = R.fps / 24.0
    tr = s["cuando"] if "cuando" in s else int(s["dur"] * .64)
    if res and i >= tr:
        tm2 = s.get("toma_respuesta")
        E = _Esc(R, dict(s, toma=tm2, texto=res, lugar=s.get("lugar_respuesta", "centro")), i, k, i_toma=i - tr, dur_toma=s["dur"] - tr)
        P, u = E.P, E.u
        if not tm2:                                            # se apaga la luz: el fondo más oscuro de la piel (o la hoja, si es de papel)
            E.f = _guarda(("sola", str(P["fondo"].get("color")), E.W, E.H), lambda: _nivel(_radial(E.W, E.H, .5, .5, .7, .8) * .5, "#050505", _mezcla("#050505", P["fondo"].get("color", "#0a0a0a"), .9))).copy() if not E.clara else fondo(P, E.W, E.H, E.i, E.dur, R, s)
        lug, al = E.lugar()
        B = E.bloque(res, "titular", E.cap("titular") * .92, E.ancho * .8, 3, al)
        A = _Pila(E, al).txt(B, E.lf(tr / seg + (4 if tm2 else 1)), cada=2.2, seed=E.seed, entra="corte" if P["entra"] in ("sube", "escala", "zoom") else None)
        A.pon(lug)
        return E.fin()
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    lug, al = E.lugar()
    D = min(tr / seg, E.D) if res else E.D
    B = E.bloque(s.get("texto", ""), "titular", None, min(E.ancho * (1 if E.v else .80), E.cap("titular") * 15), 6 if E.v else 4, al)
    A = _Pila(E, al)
    if s.get("etiqueta"):
        Be = E.bloque(s["etiqueta"], "etiqueta", None, E.ancho * .8, 1, al, sin_enfasis=True)
        A.mas(Be.w, Be.h, lambda x, y: texto(f, Be, x, y, 99, P, col=P["apagado"], a=PE.clamp((E.lf(E.ini) + 1) / 8), entra="corte", sin_enf=True, i=E.i))
    A.txt(B, E.lf(E.ini + 1), u * .034, golpes=_g(E, 0), cada=PE.clamp(D * .42 / max(B.n, 1), 1.2, 5), seed=E.seed)
    A.pon(lug)
    return E.fin()


def bl_definicion(R, s, i, k):
    """Entrada de diccionario. palabra, silabas ("a·pren·der", opcional), clase ("m."), texto (*énfasis*), nota (de dónde sale)."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    lug, al = E.lugar("izq" if E.P["alinea"] == "l" else None)
    lf = E.lf(E.ini)
    w = min(E.ancho * (1 if E.v else .5), E.cap("apoyo") * 24)
    B1 = E.bloque(s["palabra"], "titular", E.cap("titular") * 1.16, E.ancho * (1 if E.v else .7), 1, al, sin_enfasis=True)
    B2 = E.bloque(s["texto"], "apoyo", E.cap("apoyo") * 1.06, w, 7 if E.v else 5, al)
    cl = "   ".join(x for x in (s.get("silabas"), s.get("clase")) if x)
    Bc = E.bloque(cl, "etiqueta", E.cap("etiqueta") * 1.15, w, 1, al, sin_enfasis=True)
    A = _Pila(E, al)
    A.txt(B1, lf, golpes=_g(E, 1), cada=2, col=P["tinta"], sin_enf=True, seed=E.seed)
    if Bc.n:
        A.mas(Bc.w, Bc.h, lambda x, y: texto(f, Bc, x, y, 99, P, col=P["apagado"], a=PE.clamp((lf - 5) / 8), entra="corte", sin_enf=True, i=E.i), u * .026)
    wl = u * .062
    A.mas(wl, max(1, u * .0022), lambda x, y: linea(f, x, y, x + wl * PE.EASE["out_expo"](PE.clamp((lf - 7) / 14)), y, P["acento"], max(1, u * .0022)) if lf > 7 else None, u * .038)
    A.txt(B2, lf - 11, u * .042, golpes=_g(E, 0), cada=PE.clamp(E.D * .34 / max(B2.n, 1), 1, 4), seed=E.seed + 5)
    A.pon(lug)
    E.fuente(s.get("nota"), al, 22)
    return E.fin()


def bl_capitulo(R, s, i, k):
    """Separador de capítulo, como un rótulo de película. numero, de (total), etiqueta ("Parte"), titulo (*énfasis*)."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    lug, al = E.lugar()
    lf = E.lf(E.ini)
    num, tot = s.get("numero", 1), s.get("de", 0)
    et = s.get("etiqueta", "Parte")
    t = f"{et} {num}".strip() + (f"  de {tot}" if tot else "")
    Be = E.bloque(t, "etiqueta", E.cap("etiqueta") * 1.2, E.ancho, 1, al, sin_enfasis=True)
    B1 = E.bloque(s.get("titulo", ""), "titular", E.cap("titular") * 1.18, min(E.ancho * (1 if E.v else .8), E.cap("titular") * 15), 4 if E.v else 3, al)
    A = _Pila(E, al)
    A.mas(Be.w, Be.h, lambda x, y: texto(f, Be, x, y, 99, P, col=P["apagado"], a=PE.clamp((lf + 1) / 10), entra="corte", sin_enf=True, i=E.i))
    A.txt(B1, lf - 7, u * .036, golpes=_g(E, 0), cada=2.6, seed=E.seed + 1)
    if tot and not isinstance(num, str):                       # avance: tantas marcas como partes, la actual se llena
        sep = u * .012; an = u * .040; w = an * tot + sep * (tot - 1); g = max(1.5, u * .0026)

        def avance(x, y):
            for j in range(tot):
                X = x + j * (an + sep)
                rect(f, X, y, X + an * PE.EASE["out_expo"](PE.clamp((lf - 8 - j + 1) / 12)), y + g, _pista(E, .34))
                if j < num - 1:
                    rect(f, X, y, X + an * PE.EASE["out_expo"](PE.clamp((lf - 8 - j + 1) / 12)), y + g, P["tinta"], .8)
                elif j == num - 1:
                    rect(f, X, y, X + an * PE.EASE["inout"](PE.clamp((lf - 14) / 20)), y + g, P["acento"])
        A.mas(w, g, avance, u * .058)
    A.pon(lug)
    return E.fin()


def bl_lista(R, s, i, k):
    """Puntos que llegan de uno en uno, al golpe de la voz; el actual manda y los anteriores se apagan.
    titulo, puntos: ["…"] o [{"texto", "toma"}]: si un punto trae toma, al decirlo el fondo corta a esa toma. golpes: cuadro de cada punto."""
    pts = [p if isinstance(p, dict) else {"texto": p} for p in s["puntos"]]; n = len(pts)
    seg = R.fps / 24.0; D = s["dur"] / seg
    G = s.get("golpes")
    T = [g / seg for g in G[:n]] if G and not isinstance(G[0], (list, tuple)) else [(10 if s.get("titulo") else 4) + j * (D * .80 / n) for j in range(n)]
    t = i / seg
    E, act = _por_paso(R, s, i, k, T, [p.get("toma") for p in pts])
    P, u, f = E.P, E.u, E.f
    lug, al = E.lugar()
    cap = E.cap("frase") * (1.05 if n <= 3 else .92)
    Bs = [E.bloque(p["texto"], "frase", cap, E.ancho * (1 if E.v else .7), 2, al) for p in pts]
    A = _Pila(E, al)
    if s.get("titulo"):
        Bt = E.bloque(s["titulo"], "etiqueta", E.cap("etiqueta") * 1.25, E.ancho * .9, 2, al, sin_enfasis=True)
        A.mas(Bt.w, Bt.h, lambda x, y: texto(f, Bt, x, y, 99, P, col=P["apagado"], a=PE.clamp((E.lf(E.ini) + 1) / 8), entra="corte", sin_enf=True, i=E.i))
    junto = s.get("cierra_junto") and act == n - 1 and t - T[-1] > 14
    for j in range(n):
        ap = PE.clamp((t - T[j + 1] + 1) / 6) if j + 1 < n else 0.0
        a = 1 if junto else 1 - (.50 if E.viva is not None else .56) * ap
        A.txt(Bs[j], E.lf(T[j]), (u * .044 if j == 0 else u * .026), golpes=None, cada=PE.clamp(9 / max(Bs[j].n, 1), .8, 2), a=a, seed=E.seed + j, sin_enf=ap >= 1 and not junto)
    A.pon(lug)
    return E.fin()


# ============================================================================= piezas de unión
def bl_tarjeta(R, s, i, k):
    """Tu foto o clip como objeto sobre el fondo de la piel, con una frase y su pie. imagen: ruta | {"src", "in", "look"}, titulo, pie,
    proporcion (1.5), lado: "izq" | "der"."""
    E = _Esc(R, s, i, k); P, u, f, W, H = E.P, E.u, E.f, E.W, E.H
    im = s["imagen"] if isinstance(s["imagen"], dict) else {"src": s["imagen"]}
    prop = s.get("proporcion", 1.5 if not E.v else 1.0)
    hay = bool(s.get("titulo") or s.get("pie"))
    izq = s.get("lado", "der") == "izq"
    al = "l"
    B1 = E.bloque(s.get("titulo", ""), "frase", None, E.ancho * (.96 if E.v else .33), 4, al)
    B2 = E.bloque(s.get("pie", ""), "etiqueta", E.cap("etiqueta") * 1.18, E.ancho * (.9 if E.v else .30), 3, al, sin_enfasis=True)
    tx = B1.h + (u * .030 if B1.n and B2.n else 0) + B2.h
    if E.v:
        w = E.ancho * (.94 if hay else 1); h = min(w / prop, H * .46); w = h * prop
        y0 = max(E.y0 * .9, E.cy - (h + (u * .085 + tx if hay else 0)) / 2)
        cx, cy = E.x0 + w / 2 if hay else E.cx, y0 + h / 2
    else:
        h = H * s.get("alto", .74); w = min(h * prop, W * (.58 if hay else .84)); h = w / prop
        cx, cy = ((E.x0 + w / 2) if izq else (E.x1 - w / 2)) if hay else W / 2, H / 2
    e = PE.EASE["out_expo"](PE.clamp((E.lf(0) + 1) / 16))
    foto = R.plate(dict(im, cam=im.get("cam", {"s": [1.03, 1.10]})), E.i, E.dur, W=int(w), H=int(h))
    foto = PE.grade(foto, im.get("look", P["toma"].get("look_tarjeta", "none")))
    mk = s.get("marco", P["marco"])
    rot = {"cinta": -1.6, "polaroid": 1.4}.get(mk, 0) * (1 if k % 2 else -1) * s.get("giro", 1)
    mg = {"cinta": u * .010, "polaroid": u * .022}.get(mk, 0)
    ab = u * .064 if mk == "polaroid" else mg
    hh, ww = int(h + mg + ab), int(w + 2 * mg)
    car = np.empty((hh, ww, 3), np.uint8); car[:] = _col({"cinta": "#f3f0e9", "polaroid": "#efece4"}.get(mk, "#000000"))
    car[int(mg):int(mg) + foto.shape[0], int(mg):int(mg) + foto.shape[1]] = foto
    m = np.full((hh, ww), 255, np.uint8)
    if mk == "redondo":
        m[:] = 0; rr = int(u * .018)
        cv2.rectangle(m, (rr, 0), (ww - rr - 1, hh), 255, -1); cv2.rectangle(m, (0, rr), (ww, hh - rr - 1), 255, -1)
        for a, b in ((rr, rr), (ww - rr - 1, rr), (rr, hh - rr - 1), (ww - rr - 1, hh - rr - 1)): cv2.circle(m, (a, b), rr, 255, -1, cv2.LINE_AA)
    giro = rot + (1 - e) * (1.6 if izq else -1.6) * (1 if P["paso"] == 1 else 0)
    yy = cy + (1 - e) * u * (.10 if P["paso"] == 1 else 0)
    X, Y = cx - ww / 2, yy - hh / 2
    if mk != "ninguno":                                        # dos sombras: una pegada y otra amplia, como un papel apoyado
        cl = E.clara
        for sg, dy, al_ in ((3, .004, .34 if cl else .5), (15, .020, .30 if cl else .55)):
            b = sg * 3 // 4 * 4 + 8
            so = np.zeros((hh // 4 + 2 * b, ww // 4 + 2 * b), np.uint8); so[b:b + hh // 4, b:b + ww // 4] = 255
            so = cv2.resize(cv2.GaussianBlur(so, (0, 0), sg * u / 1080 + .5), None, fx=4, fy=4)
            pinta(f, so, X - 4 * b, Y - 4 * b + u * dy, "#0b0705", al_ * e, rot=giro)
    pad = 6
    c2 = cv2.copyMakeBorder(car, pad, pad, pad, pad, cv2.BORDER_REPLICATE); m2 = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    M = cv2.getRotationMatrix2D((c2.shape[1] / 2, c2.shape[0] / 2), giro, 1); M[:, 2] += [cx - c2.shape[1] / 2, yy - c2.shape[0] / 2]
    ca = cv2.warpAffine(c2, M, (W, H), flags=cv2.INTER_LINEAR); ma = cv2.warpAffine(m2, M, (W, H), flags=cv2.INTER_LINEAR)
    _pega_im(f, ca, 0, 0, cv2.convertScaleAbs(ma, alpha=min(1, e * 1.4)))
    if mk == "cinta":
        for sx in (-1, 1):
            q = np.full((int(u * .030), int(u * .105)), 255, np.uint8); q[:, ::max(4, int(u * .006))] = 232
            pinta(f, q, cx + sx * ww * .44 - q.shape[1] / 2, yy - hh / 2 - q.shape[0] * .42, P.get("cinta", "#e6dcc0"), .62 * e, rot=giro + sx * 22)
    if hay:
        if E.v:
            x, y = E.x0, cy + hh / 2 + u * .085
        else:
            x = E.x0 if not izq else E.x0 + ww + u * .085
            y = cy + hh / 2 - tx - u * .004                    # el texto se sienta en la base de la foto
        texto(f, B1, x, y, E.lf(6), P, _g(E, 0), 2, seed=E.seed, i=E.i)
        texto(f, B2, x, y + B1.h + u * .030, 99, P, col=P["apagado"], a=PE.clamp((E.lf(14) + 1) / 8), entra="corte", sin_enf=True, i=E.i)
    return E.fin()


def _pega_im(f, im, x, y, m):
    h, w = im.shape[:2]
    r = f[y:y + h, x:x + w]
    m3 = cv2.merge([m, m, m])
    r[:] = cv2.add(cv2.multiply(r, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(im, m3, scale=1 / 255))


def bl_cierre(R, s, i, k):
    """Última frase y firma. texto ("Guárdalo para *mañana*"), marca, cuenta, logo: ruta PNG con transparencia (opcional). Mejor sobre una toma."""
    E = _Esc(R, s, i, k); P, u, f = E.P, E.u, E.f
    lug, al = E.lugar()
    lf = E.lf(E.ini)
    A = _Pila(E, al)
    B = E.bloque(s.get("texto", ""), "titular", None, min(E.ancho * (1 if E.v else .84), E.cap("titular") * 15), 4 if E.v else 3, al)
    A.txt(B, lf, golpes=_g(E, 0), cada=2.6, seed=E.seed)
    a = PE.clamp((lf - 14) / 12)
    if s.get("logo"):
        L = cv2.imread(s["logo"] if os.path.isabs(s["logo"]) else os.path.join(R.base, s["logo"]), cv2.IMREAD_UNCHANGED)
        if L is not None and L.ndim == 3 and L.shape[2] == 4:
            kk = u * .058 / L.shape[0]
            L = cv2.resize(L, None, fx=kk, fy=kk, interpolation=cv2.INTER_AREA)
            A.mas(L.shape[1], L.shape[0], lambda x, y: PE.blit(f, L, x + L.shape[1] / 2, y + L.shape[0] / 2, a) if a > 0 else None, u * .07)
    ce = E.cap("etiqueta") * 1.25
    Bm = E.bloque(s.get("marca"), "etiqueta", ce, E.ancho * .6, 1, "l", sin_enfasis=True)
    Bc = E.bloque(s.get("cuenta"), "etiqueta", ce, E.ancho * .6, 1, "l", sin_enfasis=True)
    if Bm.n or Bc.n:
        sep = u * .026 if Bm.n and Bc.n else 0

        def firma(x, y):
            if a > 0:
                texto(f, Bm, x, y, 99, P, col=P["tinta"], a=a, entra="corte", sin_enf=True, i=E.i)
                texto(f, Bc, x + Bm.w + sep, y, 99, P, col=P["apagado"], a=a, entra="corte", sin_enf=True, i=E.i)
        A.mas(Bm.w + sep + Bc.w, max(Bm.h, Bc.h), firma, u * .058)
    A.pon(lug)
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


def _vecino(R, k, lado, i, dur):
    """El plano de antes (que sigue moviéndose) o el de después (que ya venía moviéndose), con su acabado, para que el puente
    salga de uno y llegue al otro sin congelar la imagen."""
    q = k + lado
    if q < 0 or q >= len(R.shots) or R.shots[q].get("scene") == "bl_puente":
        return None
    sh = R.shots[q]
    if lado < 0:
        j = sh["dur"] + i if not sh.get("scene") else sh["dur"] - 1
    else:
        j = i - dur if not sh.get("scene") and sh.get("in", 0) * R.fps > dur else 0
    key = (q, j)
    if not hasattr(R, "_vec"):
        R._vec = {}
    if key not in R._vec:
        while len(R._vec) > 5:
            R._vec.pop(next(iter(R._vec)))
        f = np.ascontiguousarray(R.shot(q, j))
        if not sh.get("clean"):
            f = _acaba(R, {"finish": sh.get("finish") or R.e.get("finish", {})}, f, sh["_start"] + max(j, 0))
        R._vec[key] = f
    return R._vec[key]


def _empuja(f, z):
    if abs(z - 1) < .0008:
        return f
    H, W = f.shape[:2]
    return cv2.warpAffine(f, np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def bl_puente(R, s, i, k):
    """Une dos bloques distintos y, si quieres, dice una palabra en medio. Usa "clean": true.
    texto, forma:
      "negro"     corte a negro con la palabra chica al centro y corte de vuelta: el más usado en documental
      "disolver"  los dos planos se cruzan fuera de foco y a media luz
      "luz"       una fuga de luz cruza el cuadro y del otro lado ya está el siguiente plano
      "barras"    el siguiente plano entra en tiras que se cierran como persiana
      "circulo"   el siguiente se abre desde un círculo de orilla suave
      "ventanas"  el siguiente se asoma por recortes hasta que ocupa todo
      "rasgado"   una tira de papel roto cruza el cuadro: se lleva un plano y deja el otro
      "tinta"     una mancha de tinta crece, tapa y se abre
    La palabra va en el tamaño de una frase, nunca gigante."""
    W, H, dur = R.W, R.H, s["dur"]
    P = _piel_de(s, R); u = min(W, H); ver = PE.fmt(W, H) == "v"
    forma = s.get("forma", P.get("puente", "negro"))
    tx = s.get("texto")
    ps = max(1, P["paso"]) if forma in ("rasgado", "tinta") else 1
    ii = i // ps * ps
    p = PE.clamp((ii + .5) / dur)
    A, B = _vecino(R, k, -1, i, dur), _vecino(R, k, 1, i, dur)
    neg = np.zeros((H, W, 3), np.uint8)
    A = neg if A is None else A
    B = neg if B is None else B
    B = _empuja(B, 1 + .05 * (1 - PE.EASE["out"](p)))          # el que llega se asienta; termina exactamente en su primer cuadro
    A = _empuja(A, 1 + .05 * p * p)
    sd = PE.hash_estable(str(tx) + forma) % 991
    osc = _mezcla("#060505", P["fondo"].get("color", "#060505"), .5) if _luz(P["fondo"].get("color", "#000000")) < .3 else "#0a0908"
    e = PE.EASE["inout"](p)
    vis, tinta = 1.0, "#f4f1ea"
    if forma == "negro":
        n = max(2, int(round(dur * .16)))
        ka, kb = 1 - PE.clamp((i + 1) / n), PE.clamp((i + 1 - (dur - n)) / n)
        f = np.empty((H, W, 3), np.uint8); f[:] = _col(osc)
        if ka > 0: f = cv2.addWeighted(A, ka ** 1.6, f, 1 - ka ** 1.6, 0)
        if kb > 0: f = cv2.addWeighted(B, kb ** 1.6, f, 1 - kb ** 1.6, 0)
        vis = PE.clamp((i - n + 2) / 3) * PE.clamp((dur - n * .5 - i) / 3)
    elif forma == "disolver":
        m = math.sin(math.pi * p)
        f = cv2.addWeighted(_suave(A, u * .012 * m), 1 - e, _suave(B, u * .012 * m), e, 0)
        f = cv2.convertScaleAbs(f, alpha=1 - (.52 if tx else .30) * m)
        vis = PE.clamp(m * 2.4 - .7)
    elif forma == "luz":
        f = cv2.addWeighted(A, 1 - PE.clamp((p - .38) / .2), B, PE.clamp((p - .38) / .2), 0)
        q = 8; w, h = W // q + 1, H // q + 1
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = (xx / w if not ver else yy / h) + .22 * (yy / h if not ver else xx / w) - (-.5 + 2.1 * p)
        m = np.exp(-(d / .34) ** 2) * (.55 + .9 * _fbm(w, h, min(w, h) * .5, sd, 2)) * (math.sin(math.pi * p) ** .7)
        c = np.array(_col(s.get("color", P.get("color_luz", "#ff9a4a"))), np.float32)
        L = np.clip(m[..., None] * c * .62 + np.clip(m - .72, 0, 1)[..., None] * 120, 0, 255).astype(np.uint8)   # brasa, no fogonazo
        if tx: f = cv2.convertScaleAbs(f, alpha=1 - .45 * math.sin(math.pi * p))
        f = cv2.add(f, cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC))
        vis = PE.clamp(math.sin(math.pi * p) * 2.4 - .7)
    elif forma == "barras":
        m = _forma(forma, W, H, p, u, sd, False)
        f = A.copy(); _pega_im(f, B, 0, 0, m)
        vis = PE.clamp(math.sin(math.pi * p) * 3 - .9)
    elif forma == "circulo":
        r = math.hypot(W, H) / 2 * PE.EASE["inout"](PE.clamp(p * 1.02)) * 1.08
        q = 4; m = np.zeros((H // q, W // q), np.uint8)
        cv2.circle(m, (W // (2 * q), H // (2 * q)), int(r / q), 255, -1, cv2.LINE_AA)
        m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(u * .012 / q, .6)), (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.convertScaleAbs(A, alpha=1 - .45 * e); _pega_im(f, B, 0, 0, m)
        vis = PE.clamp(math.sin(math.pi * p) * 3 - .9)
    elif forma == "ventanas":
        m = _forma(forma, W, H, p, u, sd, False)
        f = cv2.convertScaleAbs(A, alpha=1 - .35 * e); _pega_im(f, B, 0, 0, m)
        vis = PE.clamp(math.sin(math.pi * p) * 3 - .9)
    elif forma == "tinta":
        e1, e2 = PE.EASE["inout"](PE.clamp(p / .46)), PE.EASE["inout"](PE.clamp((p - .54) / .46))
        c = s.get("color", P.get("color_puente", "#0e0d0d"))
        t_ = _guarda(("tinta", str(c), W, H), lambda: _papel(W, H, c, 8, 0, 0))
        f = A.copy(); _pega_im(f, t_, 0, 0, _forma("tinta", W, H, e1, u, sd, False))
        if e2 > 0: _pega_im(f, B, 0, 0, _forma("tinta", W, H, e2, u, sd + 5, True))
        vis = PE.clamp((p - .26) / .10) * PE.clamp((.74 - p) / .10); tinta = _tinta_sobre(c)
    elif forma == "rasgado":                                   # tira de papel que cruza: su orilla de llegada muerde A, la de salida descubre B
        c = s.get("color", P.get("color_puente", "#ece6d8"))
        hoja = _guarda(("tira", str(c), W, H), lambda: _papel(W, H, c, 8, .5, 1.2)).copy()
        an = .62 if tx else .34
        x = -an - .12 + (1.24 + an) * PE.EASE["inout"](p)
        eje = (np.arange(H, dtype=np.float32) / H)[:, None] if ver else (np.arange(W, dtype=np.float32) / W)[None]
        nz1, nz2 = _fbm(W, H, u * .5, sd, 6), _fbm(W, H, u * .5, sd + 9, 6)
        fino = (_ruido(W, H, max(u * .006, 1.2), sd + 3) - .5) * .008
        lad = np.broadcast_to(eje, (H, W))
        ma = (np.clip((x + an - lad + (nz1 - .5) * .16 + fino) * u, 0, 1) * 255).astype(np.uint8)       # todo lo que ya pasó la orilla de llegada
        mb = (np.clip((x - lad + (nz2 - .5) * .16 - fino) * u, 0, 1) * 255).astype(np.uint8)            # lo que ya soltó la de salida
        f = A.copy()
        so = cv2.resize(cv2.GaussianBlur(cv2.resize(ma, (W // 8, H // 8)), (0, 0), u * .012 / 8 + .6), (W, H))
        pinta(f, so, u * .004, u * .006, "#000000", .42)
        _pega_im(f, hoja, 0, 0, ma); _canto(f, ma, u)
        if x > -.2:
            so = cv2.resize(cv2.GaussianBlur(cv2.resize(cv2.bitwise_not(mb), (W // 8, H // 8)), (0, 0), u * .012 / 8 + .6), (W, H))
            b2 = B.copy(); pinta(b2, so, 0, 0, "#000000", .42)
            _pega_im(f, b2, 0, 0, mb); _canto(f, cv2.bitwise_not(mb), u)
        vis = 1.0; tinta = _tinta_sobre(c)
        if tx:                                                 # la palabra va escrita en la tira y viaja con ella
            P2 = dict(P, sombra=0, halo=0, contorno=None)
            B_ = _palabra_puente(tx, P2, s, W, H, u, ver)
            pc = x + an / 2
            texto(f, B_, (pc * W if not ver else W / 2) - B_.w / 2, (H / 2 if not ver else pc * H) - B_.h / 2, 99, P2, col=tinta, entra="corte", sin_enf=True, i=i)
        return f
    else:
        raise SystemExit(f"forma de puente desconocida: {forma}")
    if tx and vis > .01:
        P2 = dict(P, sombra=.55 if forma not in ("negro", "tinta") else 0, halo=0, contorno=None)
        B_ = _palabra_puente(tx, P2, s, W, H, u, ver)
        texto(f, B_, W / 2 - B_.w / 2, (H * .455 if ver else H / 2) - B_.h / 2, 99, P2, col=tinta, entra="corte", sin_enf=True, a=vis, i=i)
    return f


def _palabra_puente(tx, P, s, W, H, u, ver):
    est = dict(P["titular"], rol="titular", sin_enfasis=True); est.pop("escala", None)
    cap = u * _MED["frase"][1 if ver else 0] * s.get("tam", 1.0)
    return maqueta(tx, P, est, W * .8, H, cap / _rel(est["fuente"], "alta" if est.get("caja") == "alta" else "mixto"), 12, 3, "c")


def _canto(f, m, u):
    """Fibra blanca en la orilla rota del papel."""
    k = max(3, int(u * .005)) | 1
    pinta(f, cv2.subtract(cv2.dilate(m, np.ones((k, k), np.uint8)), m), 0, 0, "#f6f2ea", .95)


def _forma(forma, W, H, e, u, sd, sale):
    """Máscara 0..255 de lo descubierto cuando el avance es e (0..1)."""
    m = np.zeros((H, W), np.uint8)
    if e <= 0:
        return m
    if e >= 1:
        m[:] = 255
        return m
    ver = H > W
    if forma == "barras":
        n = 7
        for j in range(n):                                     # tiras que se abren desde su orilla, una apenas detrás de otra
            q = PE.EASE["inout"](PE.clamp(e * 1.45 - (j if not sale else n - 1 - j) / n * .45))
            if ver:
                y0, y1 = H * j // n, H * (j + 1) // n
                m[y0:y0 + int(round((y1 - y0) * q)), :] = 255
            else:
                x0, x1 = W * j // n, W * (j + 1) // n
                m[:, x0:x0 + int(round((x1 - x0) * q))] = 255
    elif forma == "tinta":
        nz = _fbm(W, H, u * .3, sd, 6)
        ax = (np.arange(H, dtype=np.float32) / H)[:, None] if ver else (np.arange(W, dtype=np.float32) / W)[None]
        d = np.broadcast_to(ax, (H, W)) * .45 + nz * .9
        lo, hi = float(d.min()), float(d.max())
        m = (np.clip((lo + (hi - lo) * e * 1.04 - d) * 26, 0, 1) * 255).astype(np.uint8)
    elif forma == "ventanas":
        r = _rng(sd, 2)
        nn = int(e ** 1.4 * 20) + 1
        for j in range(20):
            a, b = r.random() * .90 - .08, r.random() * .90 - .08
            c, d = a + r.uniform(.14, .46), b + r.uniform(.12, .40)
            if j < nn:
                m[max(0, int(b * H)):int(d * H), max(0, int(a * W)):int(c * W)] = 255
        if e > .84:
            m[:] = 255
    else:
        raise SystemExit(f"forma de puente desconocida: {forma}")
    return m


# ============================================================================= sobre la toma
def _mancha(f, x, y, w, h, u, a):
    """Sombra amplia y sin borde detrás de un rótulo."""
    H, W = f.shape[:2]
    q = 16; g = u * .03
    k = ("mancha", W, H, int(x) // q, int(y) // q, int(w) // q, int(h) // q)
    def mk():
        m = np.zeros((H // q + 1, W // q + 1), np.float32)
        m[max(0, int((y - g) / q)):int((y + h + g) / q) + 1, max(0, int((x - g) / q)):int((x + w + g) / q) + 1] = 1
        m = cv2.GaussianBlur(m, (0, 0), u * .10 / q)
        return (np.clip(cv2.resize(m / max(float(m.max()), 1e-3), (W, H), interpolation=cv2.INTER_CUBIC), 0, 1) * 255).astype(np.uint8)
    m = cv2.bitwise_not(cv2.convertScaleAbs(_guarda(k, mk), alpha=a))
    f[:] = cv2.multiply(f, cv2.merge([m, m, m]), scale=1 / 255)


def bl_rotulo(f, g, lf, W, H, seed, R):
    """Nombre y cargo (o lugar y hora) sobre la toma: una línea fina, dos renglones chicos y nada de caja. Entra y se guarda solo.
    nombre, cargo, piel, lado: "izq" | "der"; placa: true le pone caja (solo si el fondo es muy claro o muy movido)."""
    P = _piel_de(g, R); u = min(W, H); v = PE.fmt(W, H) == "v"
    a = PE.area_segura(W, H)
    x0, x1, yb = a[0] * W, a[2] * W, (a[3] - .02) * H if v else (a[3] - .01) * H
    dur = g.get("dur", 72)
    sal = PE.EASE["in"](PE.clamp((lf - (dur - 9)) / 9))
    ps = max(1, P["paso"]); i = lf // ps * ps
    et_, ec_ = dict(P["titular"], rol="titular", sin_enfasis=True), dict(P["apoyo"], rol="apoyo", sin_enfasis=True)
    for q in (et_, ec_): q.pop("escala", None)
    c1, c2 = u * (.0370 if v else .0310), u * (.0265 if v else .0220)
    et = maqueta(g["nombre"], P, et_, (x1 - x0) * (.86 if v else .5), H, c1 / _rel(et_["fuente"], "alta" if et_.get("caja") == "alta" else "mixto"), 12, 1, "l")
    ec = maqueta(g.get("cargo", ""), P, ec_, (x1 - x0) * (.86 if v else .5), H, c2 / _rel(ec_["fuente"], "alta" if ec_.get("caja") == "alta" else "mixto"), 10, 2, "l")
    ai = u * .022
    h = et.h + (u * .019 + ec.h if ec.n else 0)
    w = max(et.w, ec.w) + ai
    x = x0 if g.get("lado", "izq") == "izq" else x1 - w
    y = yb - h
    e = PE.EASE["out_expo"](PE.clamp((i + 1) / 14)) * (1 - sal)
    if e <= .002:
        return
    placa = g.get("placa", False)
    if placa:
        p = u * .024
        rect(f, x - p, y - p, x - p + (w + 2 * p) * e, y + h + p, P["fondo"].get("color", "#000000"), .86)
    else:
        _mancha(f, x, y, w, h, u, .50 * e)
    clara = placa and _luz(P["fondo"].get("color", "#000000")) > .45
    ti, ap = (P["tinta"], P["apagado"]) if placa else ("#f7f4ee", "#d9d5cc")
    lw = max(1.5, u * .0028)
    rect(f, x, y + h * (1 - e), x + lw, y + h, P["acento"])
    if sal < .6:
        Q = dict(P, contorno=None, halo=0, sombra=0 if placa else .5)
        k = 1 - 1.6 * sal
        texto(f, et, x + ai, y, i - 3, Q, None, 1.5, col=ti, sin_enf=True, a=k, seed=seed, i=i)
        texto(f, ec, x + ai, y + et.h + u * .019, 99, Q, col=ap, entra="corte", sin_enf=True, a=k * PE.clamp((i - 7) / 7), seed=seed + 1, i=i)


def bl_ficha(f, g, lf, W, H, seed, R):
    """Dato chico en una esquina, sin tapar la toma y sin caja. valor, sufijo, prefijo, texto, piel, esquina: "ad" | "ai" | "bd" | "bi"; placa: true."""
    P = _piel_de(g, R); u = min(W, H); v = PE.fmt(W, H) == "v"
    a = PE.area_segura(W, H)
    dur = g.get("dur", 72)
    sal = PE.EASE["in"](PE.clamp((lf - (dur - 9)) / 9))
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / 12)) * (1 - sal)
    if e <= .002:
        return
    placa = g.get("placa", False)
    E = _Esc.__new__(_Esc)
    E.P = P if placa else dict(P, tinta="#f7f4ee", apagado="#d9d5cc", color_cifra="#f7f4ee", halo=0, contorno=None, sombra=.5, cifra_relleno=None)
    E.f, E.W, E.H, E.u, E.i, E.seed, E.s, E.viva = f, W, H, u, lf, seed, {}, None
    out, w, cap = _cifra(E, g, u * (.092 if v else .078), lf, 22, u * .6)
    ec_ = dict(P["apoyo"], rol="apoyo", sin_enfasis=True); ec_.pop("escala", None)
    Bt = maqueta(g.get("texto", ""), P, ec_, u * (.46 if v else .34), H, u * (.0275 if v else .0225) / _rel(ec_["fuente"], "alta" if ec_.get("caja") == "alta" else "mixto"), 10, 3, "l")
    es = g.get("esquina", "ad")
    bw, bh = max(w, Bt.w), cap + (u * .026 + Bt.h if Bt.n else 0)
    x = a[0] * W if es[1] == "i" else a[2] * W - bw
    y = a[1] * H if es[0] == "a" else a[3] * H - bh
    if placa:
        p = u * .026
        rect(f, x - p, y - p, x + bw + p, y + bh + p, P["fondo"].get("color", "#000000"), .86 * e)
    else:
        _mancha(f, x, y, bw, bh, u, .48 * e)
    if sal < .6:
        k = 1 - 1.6 * sal
        _pinta_cifra(E, out, x, y + cap, cap, lf - 2, k)
        texto(f, Bt, x, y + cap + u * .026, lf - 8, E.P, None, 1.4, col=E.P["apagado"] if not placa else P["apagado"], sin_enf=True, a=k, seed=seed, i=lf)


SHOTS = {"bl_dato": bl_dato, "bl_comparacion": bl_comparacion, "bl_barras": bl_barras, "bl_linea": bl_linea, "bl_cita": bl_cita,
         "bl_pregunta": bl_pregunta, "bl_definicion": bl_definicion, "bl_capitulo": bl_capitulo, "bl_lista": bl_lista,
         "bl_tarjeta": bl_tarjeta, "bl_cierre": bl_cierre, "bl_anidado": bl_anidado, "bl_puente": bl_puente}
GFX = {"bl_rotulo": bl_rotulo, "bl_ficha": bl_ficha}
POST = {"bl_apaga": lambda f, p, i, s, R: _apaga(f, p)}         # en un plano a pelo: "post": [{"type": "bl_apaga", "tono": "azul", "cuanto": .35, "pre": true}]
