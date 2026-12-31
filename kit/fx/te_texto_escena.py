"""te_texto_escena: texto que convive con la escena (skill general `texto-y-escena`).

17 técnicas (en 15 funciones) de texto que aparecen en el desarrollo completo de los reels de referencia. Casi todas son GRÁFICOS
(`gfx`): se dibujan encima de cualquier plano de cualquier skill, en 16:9, 9:16 o 1:1 (tamaños en fracción del lado
corto, texto dentro del área segura).

    "gfx": [{"type": "te_detras", "start": 0, "dur": 60, "texto": "CALMA", "mascara": "persona"}]

GFX  te_hueca      palabra enorme: rellena fuera del sujeto, en contorno donde lo cruza
     te_detras     palabra gigante que el sujeto, un objeto oscuro/claro o el horizonte tapan (ancla entre cortes si dura varios planos)
     te_orbita     la frase se arma en anillo alrededor de un punto y no se borra
     te_rellena    palabra gigante rellena de degradado, de una imagen o del propio plano
     te_cruza      subtítulo editorial centrado: renglón que crece y se recentra, o fragmento fijo que cambia
     te_escalera   tres niveles (chico, artículo, gigante en color), palabra por palabra
     te_lista      enumeración escalonada que suma una línea por golpe y persiste
     te_enumera    un nombre en color de acento al centro por golpe
     te_apagado    frase que se propone y se apaga a gris (sin raya; te_tachado es su nombre viejo y hace lo mismo)
     te_descifra   letras al azar con cursor que se resuelven y cambian de fuente
     te_recortes   palabra armada con letras de recorte (papel, caja, color y giro por letra)
     te_fichas     palabra clave delante de 2–3 fichas con icono que cambian, y sublínea
     te_remate     última frase al doble en serif cursiva, con coletilla
     te_cielo      aplana el cielo a un color liso para poner texto ahí
SHOT te_barrido    un recorte se desliza y descubre (o empuja) una frase sobre blanco o negro

Tiempo de las palabras: `cada` (cuadros por palabra, desde `inicio`) o `tiempos` (lista de cuadros locales).
Máscara (`mascara`): "persona" (MediaPipe, opcional), "oscuro", "claro", "cielo" (todo lo que no es cielo queda delante),
"abajo:0.62" (horizonte) o la ruta de un mate.
Comunes a todos: `velo` (0–1, oscurece suave detrás del texto), `sombra` (0–1), `fade_out` (cuadros de salida) e `integra`
(0–1: el detalle fino de la toma —gotas en el vidrio, reja, humo— muerde la letra y parece que está del otro lado).
Fuentes (`fuente`): sans, negrita, media, condensada, slab, serif, cursiva, caslon, bodoni, abril, mano, redonda, mono,
montserrat, o cualquier peso/ruta que acepte el motor.
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
_fd = lambda *p: os.path.join(FD, *p)
F = {"sans": "Inter-Black", "negrita": "Inter-Bold", "media": "Inter-Medium", "montserrat": "Black", "condensada": _fd("ce", "Anton-Regular.ttf"),
     "slab": _fd("pv", "AlfaSlabOne-Regular.ttf"), "abril": _fd("fa", "AbrilFatface-Regular.ttf"), "bodoni": _fd("BodoniModa-var.ttf"),
     "chango": _fd("fa", "Chango-Regular.ttf"), "bebas": _fd("eg", "BebasNeue-Regular.ttf"), "mono": _fd("gt", "IBMPlexMono-Medium.ttf"),
     "serif": _fd("InstrumentSerif-Regular.ttf"), "cursiva": _fd("InstrumentSerif-Italic.ttf"), "caslon": _fd("PTSerif-Bold.ttf"),
     "mano": _fd("PermanentMarker-Regular.ttf"), "redonda": _fd("Fredoka.ttf"),
     "geometrica": "SemiBold", "geometrica-fina": "Medium", "geometrica-ligera": "Regular"}
_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MH = os.path.join(os.path.dirname(_KIT), "models")
MODELS = os.environ.get("PROEDIT_MODELS") or next((p for p in (_MH, os.path.join(_KIT, "models")) if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), _MH)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"


class _Tope(dict):
    """Memoria con tope en MB: al pasarse, olvida lo más viejo (videos largos con muchos textos no se comen la RAM)."""

    def __init__(self, mb):
        super().__init__()
        self.tope, self.uso = mb * 2 ** 20, 0

    def _peso(self, v):
        return v.nbytes if hasattr(v, "nbytes") else sum(self._peso(x) for x in v) if isinstance(v, (tuple, list)) else 64

    def __setitem__(self, k, v):
        if k in self:
            self.uso -= self._peso(self[k])
        super().__setitem__(k, v)
        self.uso += self._peso(v)
        while self.uso > self.tope and len(self) > 1:
            self.uso -= self._peso(self.pop(next(iter(self))))


_SEG, _MC, _GL, _PZ = {}, {}, _Tope(96), _Tope(320)


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _f(n):
    return F.get(n, n)


# ----------------------------------------------------------------------------- tipografía medida por su tinta
def _glifo(t, px, fuente="sans", tr=-0.03):
    """(alfa recortada a la tinta, x de la tinta respecto a la pluma, y de la tinta respecto a la línea base, avance)."""
    px = max(6, int(round(px)))
    key = (t, px, fuente, tr)
    if key not in _GL:
        f = PE.font(_f(fuente), px)
        av = sum(f.getlength(ch) + tr * px for ch in t)
        a = PE.text_rgba(t, px, _f(fuente), "#ffffff", tr)[..., 3] if t.strip() else np.zeros((2, 2), np.uint8)
        PE._text_cache.pop((t, px, _f(fuente), "#ffffff", tr, 0.0, 0.0, None), None)   # aquí ya queda recortado
        x, y, w, h = cv2.boundingRect(a)
        if w == 0:
            _GL[key] = (np.zeros((1, 1), np.uint8), 0, 0, av)
        else:
            _GL[key] = (a[y:y + h, x:x + w].copy(), x - 4, y - 4 - f.getmetrics()[0], av)
    return _GL[key]


def _cap(px, fuente="sans"):
    """Alto de una mayúscula en px (para centrar a ojo, no por caja)."""
    return _glifo("H", px, fuente, 0)[0].shape[0]


def _cabe(t, px, fuente, tr, maxw, maxh=None):
    """Tamaño que cabe en maxw (y maxh) sin pasar de px."""
    q = 100.0 if px > 130 else px                             # los cuerpos grandes se miden en chico: rápido y proporcional
    a = _glifo(t, q, fuente, tr)[0]
    z = px / float(max(6, int(round(q))))
    k = min(1.0, maxw / max(1.0, a.shape[1] * z), (maxh / max(1.0, a.shape[0] * z)) if maxh else 1.0)
    return px * (k if k >= 1 else k * .997)


def _reparte(ws, r, av):
    """Reparte las palabras en r renglones minimizando el más largo. Devuelve (largo máximo, renglones)."""
    n = len(ws)
    mejor = [(0.0, [])] + [(1e9, None)] * n
    for _ in range(r):
        sig = [(1e9, None)] * (n + 1)
        for b in range(1, n + 1):
            for a in range(b):
                if mejor[a][1] is None:
                    continue
                c = max(mejor[a][0], av(ws[a:b]))
                if c < sig[b][0]:
                    sig[b] = (c, mejor[a][1] + [ws[a:b]])
        mejor = [(1e9, None)] + sig[1:]
    return mejor[n]


def _ancho_de(px, fuente, tr):
    esp = _glifo("a a", px, fuente, tr)[3] - 2 * _glifo("a", px, fuente, tr)[3]
    return lambda ws: sum(_glifo(w, px, fuente, tr)[3] for w in ws) + esp * (len(ws) - 1)


def _parte(t, px, fuente, tr, maxw, maxh=None, inter=1.1):
    """Parte la frase en los renglones que hagan falta, parejos (sin viudas) y sin pasar de maxw × maxh."""
    ws = t.split()
    if not ws:
        return [[]], px
    for _ in range(40):
        av = _ancho_de(px, fuente, tr)
        masw = max(av([w]) for w in ws)
        if masw > maxw:                                       # una sola palabra no cabe: baja el cuerpo
            px *= maxw / masw * .995
            continue
        sal = next((x[1] for x in (_reparte(ws, r, av) for r in range(1, len(ws) + 1)) if x[0] <= maxw), None) or [[w] for w in ws]
        if maxh is None or px * inter * len(sal) <= maxh or px < 12:
            return sal, px
        px *= .93
    return sal, px


def _renglones(t, px, fuente, tr, maxw, maxh):
    """Renglones ("|" los fija a mano) con los que la palabra o frase sale MÁS GRANDE dentro de maxw × maxh."""
    if "|" in t:
        ls = [l.strip() for l in t.split("|") if l.strip()] or [" "]
        cand = [ls]
    else:
        ws = t.split() or [" "]
        av = _ancho_de(100, fuente, tr)
        cand = [[" ".join(l) for l in _reparte(ws, r, av)[1]] for r in range(1, min(len(ws), 7) + 1)]
    alto = _cap(100, fuente) / 100.0
    mejor = None
    for ls in cand:
        q = min(min(_cabe(l, px, fuente, tr, maxw) for l in ls), maxh / (len(ls) * alto * 1.3))
        if mejor is None or q > mejor[1] * 1.25:              # un renglón más solo si de verdad agranda la letra
            mejor = (ls, q)
    return mejor


def _bloque(t, px, fuente, tr, maxw, maxh):
    """(alfa, cuerpo) de una palabra enorme; si es una frase larga la apila en renglones centrados, por tinta."""
    ls, px = _renglones(t, px, fuente, tr, maxw, maxh)
    gs = [_glifo(l, px, fuente, tr)[0] for l in ls]
    if len(gs) == 1:
        return gs[0], px
    key = ("blq", tuple(ls), int(px), fuente, tr)
    if key not in _GL:
        ga = max(2, int(.085 * px))
        out = np.zeros((sum(g.shape[0] for g in gs) + ga * (len(gs) - 1), max(g.shape[1] for g in gs)), np.uint8)
        y = 0
        for g in gs:
            x = (out.shape[1] - g.shape[1]) // 2
            out[y:y + g.shape[0], x:x + g.shape[1]] = g
            y += g.shape[0] + ga
        _GL[key] = (out,)
    return _GL[key][0], px


def _seguro(W, H):
    x0, y0, x1, y1 = PE.area_segura(W, H)
    return x0 * W, y0 * H, x1 * W, y1 * H


def _n(g, lf, total):
    """Cuántas palabras/líneas van en el cuadro lf."""
    if g.get("tiempos"):
        return min(total, sum(1 for t in g["tiempos"] if lf >= t))
    cada = max(1, g.get("cada", 5))
    return int(max(0, min(total, (lf - g.get("inicio", 0)) // cada + 1))) if lf >= g.get("inicio", 0) else 0


def _visto(g, lf, q, cada=5):
    """Cuadros que lleva en pantalla el elemento q (negativo = todavía no)."""
    t = g.get("tiempos")
    if t:
        return lf - t[q] if q < len(t) else -999
    return lf - g.get("inicio", 0) - q * g.get("cada", cada)


def _entra(lf, n=4):
    return PE.EASE["out"](PE.clamp((lf + 1) / float(max(1, n))))


def _rebote(t, s=1.5):
    """0→1 con un pequeño pase de largo y asentamiento."""
    t = PE.clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


# ----------------------------------------------------------------------------- pegado con posición fina, sombra y velo
class _Pila:
    """Junta letras y piezas de un cuadro: una sola sombra para todas y luego cada una, con posición de subpíxel."""

    def __init__(self, W, H):
        self.W, self.H, self.it = W, H, []

    def pon(self, a, col, cx, cy, al=1.0, esc=1.0, ang=0.0):
        """a: alfa uint8; col: color BGR o textura BGR del mismo tamaño; (cx, cy): centro en px."""
        if al <= 0.003 or esc <= 0.01 or a.shape[0] < 2 or a.shape[1] < 2:
            return
        h, w = a.shape[:2]
        tex = col if isinstance(col, np.ndarray) and col.ndim == 3 else None
        if esc < .55:                                         # reducción fuerte: primero por área
            k = esc
            a = cv2.resize(a, (max(2, int(round(w * k))), max(2, int(round(h * k)))), interpolation=cv2.INTER_AREA)
            tex = cv2.resize(tex, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) if tex is not None else None
            h, w = a.shape[:2]
            esc = 1.0
        c, s = math.cos(math.radians(ang)) * esc, math.sin(math.radians(ang)) * esc
        if esc == 1.0 and ang == 0.0:
            cx, cy = round(cx - w / 2.0) + w / 2.0, round(cy - h / 2.0) + h / 2.0
        bw, bh = abs(c) * w + abs(s) * h, abs(s) * w + abs(c) * h
        x0, y0 = max(0, int(math.floor(cx - bw / 2)) - 1), max(0, int(math.floor(cy - bh / 2)) - 1)
        x1, y1 = min(self.W, int(math.ceil(cx + bw / 2)) + 1), min(self.H, int(math.ceil(cy + bh / 2)) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        M = np.float32([[c, s, cx - x0 - c * w / 2 - s * h / 2], [-s, c, cy - y0 + s * w / 2 - c * h / 2]])
        ar = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        cr = cv2.warpAffine(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if tex is not None else np.array(col, np.float32)
        self.it.append((x0, y0, x1, y1, ar, cr, al))

    def alfa(self):
        A = np.zeros((self.H, self.W), np.uint8)
        for x0, y0, x1, y1, a, _, al in self.it:
            r = A[y0:y1, x0:x1]
            cv2.max(r, a if al >= 1 else cv2.convertScaleAbs(a, alpha=al), r)
        return A

    def dibuja(self, f, sombra=.55, halo=0.0, hcol=None, sig=.02, dy=.006):
        """Pinta sobre f. Devuelve la tinta a cuarto de tamaño (uint8) por si hace falta para otra cosa."""
        if not self.it:
            return None
        W, H = self.W, self.H
        u = PE.corto(W, H)
        q = cv2.resize(self.alfa(), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        if sombra > 0:
            b = cv2.addWeighted(cv2.GaussianBlur(q, (0, 0), max(.8, sig * u / 4)), .85, cv2.GaussianBlur(q, (0, 0), max(.6, sig * u / 16)), .45, 0)
            d = int(round(dy * u / 4))
            if d > 0:
                b = np.vstack([np.zeros((d, b.shape[1]), np.uint8), b[:-d]])
            b = 255 - cv2.convertScaleAbs(cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR), alpha=sombra)
            f[:] = cv2.multiply(f, cv2.merge([b, b, b]), scale=1 / 255.0)
        if halo > 0:
            hq = cv2.addWeighted(cv2.GaussianBlur(q, (0, 0), .018 * u / 4), .75, cv2.GaussianBlur(q, (0, 0), .06 * u / 4), .8, 0)
            hq = cv2.resize(hq, (W, H), interpolation=cv2.INTER_LINEAR)
            hc = hcol if hcol is not None else (255, 255, 255)
            f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(hq, alpha=halo * c / 255.0) for c in hc]))
        for x0, y0, x1, y1, a, c, al in self.it:
            r = f[y0:y1, x0:x1].astype(np.float32)
            k = (a.astype(np.float32) * (al / 255.0))[..., None]
            f[y0:y1, x0:x1] = np.clip(r + (c - r) * k + .5, 0, 255).astype(np.uint8)
        return q


def _pluma(p, t, px, fuente, col, x, base, tr=-0.03, al=1.0, esc=1.0, dy=0.0):
    """Escribe t con la pluma en x y la línea base en `base`; crece desde el centro de su tinta. Devuelve el avance."""
    a, ox, oy, av = _glifo(t, px, fuente, tr)
    if t.strip():
        p.pon(a, col, x + ox + a.shape[1] / 2.0, base + oy + a.shape[0] / 2.0 + dy, al, esc)
    return av


def _velo(f, cx, cy, rx, ry, k=.45, tono=0):
    """Oscurece (o aclara) suave detrás del texto, más cuanto más compite el fondo."""
    if k <= 0:
        return
    H, W = f.shape[:2]
    w, h = W // 8, H // 8
    rx, ry = max(rx, .3 * W), max(ry, .09 * min(W, H))         # nunca tan angosto que parezca mancha
    xx = (np.abs(np.arange(w, dtype=np.float32) * 8 + 4 - cx) / max(1.0, rx)) ** 2.4
    yy = (np.abs(np.arange(h, dtype=np.float32) * 8 + 4 - cy) / max(1.0, ry)) ** 2.4
    m = np.exp(-(xx[None] + yy[:, None]) * .8)
    gr = cv2.cvtColor(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lum = float((gr * m).sum() / max(1e-3, m.sum()))
    k = min(.92, k * (.55 + 1.1 * (lum if tono == 0 else 1 - lum)))
    m8 = cv2.resize((m * k * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    f[:] = cv2.multiply(f, cv2.merge([255 - m8] * 3), scale=1 / 255.0)
    if tono:
        f[:] = cv2.add(f, cv2.merge([m8] * 3))


def _tono(col):
    """Velo negro para tinta clara, blanco para tinta oscura."""
    return 0 if sum(PE.hex2bgr(col)) > 300 else 255


# ----------------------------------------------------------------------------- máscaras
def _guiado(gr, m, r, eps=6e-4):
    """Filtro guiado: pega el borde de la máscara m (0–1) a los bordes reales de la imagen gris gr (0–1)."""
    c = lambda x: cv2.boxFilter(x, -1, (2 * r + 1, 2 * r + 1))
    mg, mm = c(gr), c(m)
    a = (c(gr * m) - mg * mm) / (c(gr * gr) - mg * mg + eps)
    return c(a) * gr + c(mm - a * mg)


def _calma(clave, lf, m, peso):
    """Suaviza una máscara con la del cuadro anterior (solo si es el consecutivo): quita parpadeos de un cuadro."""
    if clave is None or lf is None:
        return m
    a = _MC.get(("t",) + clave)
    if a is not None and a[0] == lf - 1 and a[1].shape == m.shape:
        m = a[1] * peso + m * (1 - peso)
    if a is None or a[0] != lf:
        _MC[("t",) + clave] = (lf, m)
    return m


def _persona(img, clave=None, lf=None):
    if "s" not in _SEG:
        mp_ = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(mp_):
            os.makedirs(MODELS, exist_ok=True)
            import urllib.request
            urllib.request.urlretrieve(SEG_URL, mp_)
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
        except ImportError:
            raise SystemExit('te_texto_escena: "mascara": "persona" necesita MediaPipe (pip install mediapipe). '
                             'Sin MediaPipe usa "oscuro", "claro", "abajo:0.6" o un mate.')
        _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(
            vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=mp_), output_confidence_masks=True)))
    mp, seg = _SEG["s"]
    H, W = img.shape[:2]
    sm = cv2.resize(img, (512, max(int(512 * H / W), 16)), interpolation=cv2.INTER_AREA)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))))
    c = np.squeeze(res.confidence_masks[0].numpy_view()).astype(np.float32)
    w, h = W // 2, H // 2
    c = cv2.resize(_calma(clave, lf, c, .4), (w, h), interpolation=cv2.INTER_LINEAR)
    gr = cv2.cvtColor(cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    c = _guiado(gr, np.clip((c - .3) / .4, 0, 1), max(3, int(.008 * min(w, h))))
    c = np.clip((c - .28) / .44, 0, 1)
    return cv2.GaussianBlur(cv2.resize((c * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 1.1)


def _cielo(frame, brillo_min=55, clave=None, lf=None):
    """Máscara uint8 (255 = cielo): zona azul, gris clara, luminosa o cálida y lisa unida al borde de arriba. Las nubes
    oscuras (islas lisas que no llegan al piso) cuentan como cielo; los árboles y el cerro, no."""
    H, W = frame.shape[:2]
    w, h = W // 4, H // 4
    sm = cv2.resize(frame, (w, h), interpolation=cv2.INTER_AREA)
    hh, ss, vv = cv2.split(cv2.cvtColor(sm, cv2.COLOR_BGR2HSV))
    gf = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY).astype(np.float32)
    det = cv2.blur(np.abs(gf - cv2.GaussianBlur(gf, (0, 0), 1.6)), (9, 9))      # cuánto detalle fino hay
    azul = (hh > 85) & (hh < 135) & (vv > brillo_min)
    n_ = max(3, int(.2 * h))                                   # bajo un escalón de luz ya no es cielo, es tierra con bruma
    vs = cv2.GaussianBlur(vv, (0, 0), 1.2).astype(np.float32)
    techo = cv2.dilate(vs, np.ones((n_, 1), np.uint8), anchor=(0, n_ - 1))
    calido = ((hh < 42) | (hh > 160)) & (vv > 78) & (det < 1.3) & (vs > .74 * techo)
    cand = (azul | ((ss < 60) & (vv > 135)) | (vv > 175) | calido).astype(np.uint8)
    nl, lb, st, _ = cv2.connectedComponentsWithStats(1 - cand)
    for q in range(1, nl):
        x, y, ww, hq, ar = st[q]
        if y + hq < h - 2 and (ar < .03 * w * h or float(det[lb == q].mean()) < 1.6):
            cand[lb == q] = 1
    lab = cv2.connectedComponents(cand)[1]
    cielo = np.isin(lab, list(set(np.unique(lab[0])) - {0})).astype(np.uint8)
    ker = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r * 2 + 1, r * 2 + 1))
    r = max(1, int(.004 * min(w, h)))
    cielo = cv2.morphologyEx(cv2.morphologyEx(cielo, cv2.MORPH_CLOSE, ker(r * 3)), cv2.MORPH_OPEN, ker(r))
    nl, lb, st, _ = cv2.connectedComponentsWithStats(1 - cielo)
    for q in range(1, nl):                                     # lo que quedó encerrado en el cielo también es cielo
        if st[q][1] + st[q][3] < h - 2 and st[q][4] < .03 * w * h:
            cielo[lb == q] = 1
    cielo = (_calma(clave, lf, cielo.astype(np.float32), .72) > .5).astype(np.uint8)
    # borde: en una franja junto al horizonte cada píxel se decide por color, entre el cielo y la tierra de su zona
    gw, gh = W // 2, H // 2
    im = cv2.resize(frame, (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32)
    c0 = (cv2.resize(cielo.astype(np.float32), (gw, gh), interpolation=cv2.INTER_LINEAR) > .5).astype(np.uint8)
    b = max(3, int(.016 * min(gw, gh)))
    dentro, fuera = cv2.erode(c0, ker(2)), 1 - cv2.dilate(c0, ker(b))
    banda = ((dentro | fuera) == 0)
    sg = b * 1.5
    def media(m):
        m = m.astype(np.float32)
        d = cv2.GaussianBlur(m, (0, 0), sg)
        return cv2.GaussianBlur(im * m[..., None], (0, 0), sg) / (d[..., None] + 1e-4), d
    (ms, ds), (ml, dl) = media(dentro), media(fuera)
    v = ms - ml
    n2 = (v * v).sum(-1)
    al = np.clip((((im - ml) * v).sum(-1) / (n2 + 1e-3) - .5) * 1.7 + .5, 0, 1)
    al = np.where((ds > 1e-3) & (dl > 1e-3) & (n2 > 90), al, c0.astype(np.float32))
    c = np.where(banda, al, c0.astype(np.float32))
    return cv2.GaussianBlur(cv2.resize((c * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), .8)


def mascara(frame, g, R=None, lf=None):
    """Máscara uint8 (255 = lo que queda DELANTE del texto)."""
    m = g.get("mascara", "oscuro")
    H, W = frame.shape[:2]
    if m == "persona":
        return _persona(frame, (id(g),), lf)
    if m == "cielo":
        return 255 - _cielo(frame, g.get("brillo_min", 55), (id(g),), lf)
    if m in ("oscuro", "claro"):
        gr = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (0, 0), g.get("afina", .004) * min(W, H)).astype(np.float32)
        u, b = g.get("umbral", .38 if m == "oscuro" else .62) * 255, max(1.0, g.get("suave", .07) * 255)      # suave: ancho de la orilla
        a = np.clip((gr - u + b) / (2 * b), 0, 1)
        a = ((1 - a if m == "oscuro" else a) * 255).astype(np.uint8)
        if g.get("piso"):                                      # solo las figuras que tocan la orilla de abajo (siluetas), sin motas del fondo
            w, h = W // 4, H // 4
            c = (cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) > 110).astype(np.uint8)
            c = cv2.morphologyEx(cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
            c = cv2.copyMakeBorder(c, 0, 2, 0, 0, cv2.BORDER_REPLICATE)
            nl, lb, st, _ = cv2.connectedComponentsWithStats(c)
            ok = [q for q in range(1, nl) if st[q][1] + st[q][3] >= h and st[q][4] > g.get("minimo", .012) * w * h]
            q = cv2.dilate(np.isin(lb[:h], ok).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
            a = cv2.min(a, cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_LINEAR))
        return a
    if m.startswith("abajo:"):
        y = float(m.split(":")[1]) * H
        k = np.clip((np.arange(H, dtype=np.float32) - y) / max(1.0, .004 * min(W, H)) + .5, 0, 1)
        return np.repeat((k * 255).astype(np.uint8)[:, None], W, 1)
    if m == "ninguna":
        return np.zeros((H, W), np.uint8)
    key = (m, W, H)
    if key not in _MC:
        im = cv2.imread(m if os.path.isabs(m) else os.path.join(R.base, m), cv2.IMREAD_GRAYSCALE)
        if im is None:
            raise SystemExit("te_texto_escena: no encuentro el mate %s" % m)
        _MC[key] = cv2.resize(im, (W, H))
    return _MC[key]


def _delante(frame, con_texto, m):
    """Devuelve con_texto con el original encima donde la máscara manda."""
    m3 = cv2.merge([m, m, m])
    frame[:] = cv2.add(cv2.multiply(frame, m3, scale=1 / 255.0), cv2.multiply(con_texto, 255 - m3, scale=1 / 255.0))


def _sombra_sujeto(t, tinta, m, u, k=.5):
    """El sujeto proyecta sombra sobre la palabra que tiene detrás: la despega del fondo."""
    H, W = t.shape[:2]
    b = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .02 * u / 4)
    dx, dy = int(.01 * u / 4), int(.006 * u / 4)
    b = cv2.warpAffine(b, np.float32([[1, 0, dx], [0, 1, dy]]), (b.shape[1], b.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    b = cv2.multiply(b, tinta, scale=k / 255.0)
    b = 255 - cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    t[:] = cv2.multiply(t, cv2.merge([b, b, b]), scale=1 / 255.0)


# ----------------------------------------------------------------------------- palabra enorme y sujeto
def te_hueca(frame, g, lf, W, H, seed, R):
    if not str(g["texto"]).strip():
        return
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    fu, tr, col = g.get("fuente", "condensada"), g.get("tracking", -0.01), g.get("color", "#ffffff")
    a, px = _bloque(g["texto"], g.get("alto", .34) * u, fu, tr, min((x1 - x0) * 1.04, g.get("ancho", 1.0) * W), (y1 - y0) * .8)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    dur = float(max(1, g.get("dur", 48)))
    n = g.get("entra", 6)
    esc = (1.14 - .14 * _entra(lf, n)) * (1 + g.get("crece", .035) * lf / dur)
    m = mascara(frame, g, R, lf)
    lleno = frame.copy()
    p = _Pila(W, H)
    p.pon(a, PE.hex2bgr(col), cx, cy, PE.clamp((lf + 1) / 3.0), esc)
    tinta = p.dibuja(lleno, g.get("sombra", .3), g.get("halo", .1), PE.hex2bgr(col), .03)
    if tinta is not None:
        _sombra_sujeto(lleno, tinta, m, u, .38)
    # contorno: filo hacia dentro de la letra, a doble tamaño para que salga limpio
    gro = max(1.2, g.get("grosor", .0020) * u)
    key = ("borde", g["texto"], int(px), fu, tr, round(gro, 1))
    if key not in _PZ:
        b = cv2.resize(cv2.copyMakeBorder(a, 4, 4, 4, 4, cv2.BORDER_CONSTANT), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        d = cv2.distanceTransform((b > 127).astype(np.uint8), cv2.DIST_L2, 5)
        k = np.clip(np.minimum(d, 2 * gro + 1 - d) , 0, 1)
        _PZ[key] = cv2.resize((k * 255).astype(np.uint8), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    hueco = frame.copy()
    p2 = _Pila(W, H)
    lin = _entra(lf - 2, 7)
    aa = cv2.copyMakeBorder(a, 4, 4, 4, 4, cv2.BORDER_CONSTANT)
    p2.pon(aa, PE.hex2bgr(col), cx, cy, g.get("tenue", .04) * lin, esc)
    p2.pon(_PZ[key], PE.hex2bgr(col), cx, cy, lin, esc)
    p2.dibuja(hueco, .0)
    m3 = cv2.merge([m, m, m])
    frame[:] = cv2.add(cv2.multiply(hueco, m3, scale=1 / 255.0), cv2.multiply(lleno, 255 - m3, scale=1 / 255.0))
    _antes(frame, g, lf, W, H, cx - a.shape[1] / 2.0, cy - a.shape[0] / 2.0, col)


def _antes(frame, g, lf, W, H, x, y, col):
    """Renglón chico que abre la frase ("antes"; "|" lo parte en dos), a plomo con la orilla izquierda de la palabra grande."""
    if not g.get("antes"):
        return
    u = PE.corto(W, H)
    fu, px = g.get("fuente_antes", "media"), g.get("alto_antes", .046) * u
    ls = [l.split() for l in g["antes"].split("|")]
    p, q, cada = _Pila(W, H), 0, g.get("cada_antes", 3)       # cada_antes 0 = el renglón completo desde el primer cuadro
    for r, l in enumerate(ls):
        w_ = x
        for w in l:
            v = lf - q * cada
            w_ += _pluma(p, w + " ", px, fu, PE.hex2bgr(col), w_, y - .032 * u - (len(ls) - 1 - r) * px * 1.22, -0.02,
                         1.0 if not cada else PE.clamp((v + 1) / 4.0) if v >= 0 else 0, 1 + 1e-4)
            q += 1
    p.dibuja(frame, .4)


def te_detras(frame, g, lf, W, H, seed, R):
    if not str(g["texto"]).strip():
        return
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    fu, tr, col = g.get("fuente", "condensada"), g.get("tracking", -0.01), g.get("color", "#ffffff")
    ancho = min(g.get("ancho", .8 if PE.fmt(W, H) == "h" else .92) * W, (x1 - x0) * 1.06)
    a, px = _bloque(g["texto"], g.get("alto", .52) * u, fu, tr, ancho, (y1 - y0) * .8)
    n = g.get("entra", 8)
    e = _rebote((lf + 1) / float(max(1, n)), 1.2) if n > 1 else 1.0
    esc = 1 + g.get("crece", .04) * lf / float(max(1, g.get("dur", 24)))
    m = mascara(frame, g, R, lf)
    t = frame.copy()
    if g.get("velo", .25) > 0:
        _velo(t, g.get("x", .5) * W, g.get("y", .5) * H, a.shape[1] * .62, a.shape[0] * .95, g.get("velo", .25), _tono(col))
    p = _Pila(W, H)                                           # sube desde detrás del sujeto y se asienta
    p.pon(a, PE.hex2bgr(col), g.get("x", .5) * W, g.get("y", .5) * H + (1 - e) * .1 * u, PE.clamp((lf + 1) / 3.0 if n > 1 else 1) * g.get("opacidad", 1.0), esc)
    tinta = p.dibuja(t, g.get("sombra", .35), g.get("halo", 0.0), PE.hex2bgr(col), .035)
    if tinta is not None:
        _sombra_sujeto(t, tinta, m, u, g.get("sombra_sujeto", .55))
    _delante(frame, t, m)
    _antes(frame, g, lf, W, H, g.get("x", .5) * W - a.shape[1] / 2.0, g.get("y", .5) * H - a.shape[0] / 2.0, col)


def _granulado(w, h, seed):
    """Textura de grano a tres escalas, media 0, ±1 aprox."""
    key = ("gran", w, h, seed)
    if key not in _PZ:
        r = _rng("gran", seed)
        out = np.zeros((h, w), np.float32)
        for esc, k in ((2, .5), (7, .5), (36, .7)):
            out += k * cv2.resize(r.standard_normal((h // esc + 2, w // esc + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        _PZ[key] = out
    return _PZ[key]


def _grano_fino(w, h, seed):
    key = ("fino", w, h, seed)
    if key not in _PZ:
        _PZ[key] = cv2.GaussianBlur(_rng("fino", seed).standard_normal((h, w)).astype(np.float32), (0, 0), .9) * 1.9
    return _PZ[key]


def te_rellena(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    fu, tr = g.get("fuente", "condensada"), g.get("tracking", -0.01)
    if not str(g["texto"]).strip():
        return
    a, px = _bloque(g["texto"], g.get("alto", .56) * u, fu, tr, (x1 - x0) * 1.02, (y1 - y0) * 1.1)
    if a.shape[0] > (y1 - y0) * .96:                          # con acento alto también tiene que caber
        a, px = _bloque(g["texto"], px * (y1 - y0) * .96 / a.shape[0], fu, tr, (x1 - x0) * 1.02, (y1 - y0) * 1.1)
    h, w = a.shape[:2]
    dur = float(max(1, g.get("dur", 24)))
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    rel = g.get("relleno", "plano")
    if isinstance(rel, list):                                # degradado entre colores, inclinado, con grano y un brillo que cruza
        cols = np.array([PE.hex2bgr(c) for c in (rel if len(rel) > 1 else rel * 2)], np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        t = np.clip((yy / h * .86 + xx / w * .14) , 0, 1) * (len(cols) - 1.001)
        i0 = np.floor(t).astype(np.int32)
        fr = (t - i0)[..., None]
        fr = fr * fr * (3 - 2 * fr)
        tex = cols[i0] * (1 - fr) + cols[i0 + 1] * fr
        tex = tex * (1 + .05 * _grano_fino(w, h, 6)[..., None])
        s = (xx + yy * .35) / w - (-.35 + 1.7 * PE.EASE["inout"](PE.clamp(lf / min(dur, 40.0))))
        tex = tex + 70 * np.exp(-(s / .08) ** 2)[..., None]
        tex = np.clip(tex, 0, 255).astype(np.uint8)
    else:
        if rel == "plano":                                   # el propio plano, sin oscurecer, dentro de las letras
            k = 1.0
            Mx = np.float32([[1, 0, w / 2.0 - cx], [0, 1, h / 2.0 - cy]])
            tex = cv2.warpAffine(frame, Mx, (w, h), borderMode=cv2.BORDER_REFLECT_101)
        else:
            src = R.source(rel).frame(g.get("in", 0) + lf / float(R.fps))
            k = max(w / src.shape[1], h / src.shape[0]) * (1.04 + .1 * lf / dur)
            oy = min(0.0, max(h - k * src.shape[0], h / 2.0 - k * src.shape[0] * g.get("foco_y", .5)))
            M = np.float32([[k, 0, w / 2.0 - k * src.shape[1] / 2], [0, k, oy]])
            tex = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        gr = cv2.cvtColor(cv2.resize(tex, (64, 32), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        lo, hi = np.percentile(gr, 4), np.percentile(gr, 96)  # niveles: la imagen siempre se lee contra el fondo
        piso, techo = g.get("niveles", [46, 236])
        al = min(3.2, (techo - piso) / max(18.0, hi - lo))
        tex = np.clip(tex.astype(np.float32) * al + (piso - lo * al if al < 3.2 else 128 - (lo + hi) / 2 * al), 0, 255).astype(np.uint8)
    osc = g.get("oscurece", .5)
    if osc:
        e = _entra(lf, 6)
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .008 * u / 4), (W, H), interpolation=cv2.INTER_LINEAR)
        g3 = cv2.cvtColor(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        b = cv2.addWeighted(b, .65 * (1 - osc), g3, .35 * (1 - osc), 0)
        frame[:] = cv2.addWeighted(frame, 1 - e, b, e, 0)
    # filo claro por dentro: separa la imagen del fondo sin parecer calcomanía
    key = ("filo", g["texto"], int(px), fu, tr)
    if key not in _PZ:
        d = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5)
        _PZ[key] = (np.clip(1 - np.abs(d - .0012 * u) / (.0014 * u), 0, 1) * 255 * g.get("filo", .18)).astype(np.uint8)
    fi = _PZ[key]
    tex = cv2.add(tex, cv2.merge([fi, fi, fi]))
    n = g.get("entra", 7)
    esc = (1.12 - .12 * _entra(lf, n)) * (1 + .035 * lf / dur)
    p = _Pila(W, H)
    p.pon(a, tex, cx, cy, PE.clamp((lf + 1) / 3.0), esc)
    p.dibuja(frame, g.get("sombra", .3), g.get("halo", 0.0), None, .035, .008)


# ----------------------------------------------------------------------------- frases
def _clave(w, g):
    return w.strip(".,;:¡!¿?…").lower() in [c.lower() for c in g.get("claves", [])]


def _sitio(g, lf):
    """(x, y) en fracción; "sigue": [[cuadro, x, y], …] acompaña a la persona cuando se mueve."""
    k = g.get("sigue")
    if not k:
        return g.get("x", .5), g.get("y", .46)
    f = [q[0] for q in k]
    return float(np.interp(lf, f, [q[1] for q in k])), float(np.interp(lf, f, [q[2] for q in k]))


def _anillo(frame, g, lf, W, H, R):
    """La frase, escrita en una cinta que rodea a la persona: lo de atrás lo tapa ella, lo de adelante pasa sobre ella."""
    u = PE.corto(W, H)
    fu, tr, px = g.get("fuente", "media"), g.get("tracking", 0.0), int(g.get("alto", .042) * u)
    ra, inc, per = g.get("radio", .24) * u, g.get("inclina", .26), g.get("fondo", .20)
    x, y = _sitio(g, lf)
    cx, cy, L = x * W, y * H, int(round(2 * math.pi * ra))
    frs = g["texto"].split("|") if isinstance(g["texto"], str) else g["texto"]
    key = ("cinta", tuple(frs), px, fu, tr, L)
    if key not in _PZ:                                        # cinta a doble tamaño con la frase repetida las veces que quepa exacta
        ss = 2
        gs = [_glifo(f.strip(), px * ss, fu, tr) for f in frs]
        un, aire = sum(z[3] for z in gs), 1.1 * px * ss
        n = max(1, int(round(L * ss / (un + aire * len(gs)))))
        gap = (L * ss / float(n) - un) / len(gs)
        al = int(px * ss * 1.9)
        cin = np.zeros((al, L * ss + 8), np.uint8)
        xx, base = 0.0, int(al * .62)
        for _ in range(n):
            for z in gs:
                a, ox, oy, av = z
                xi, yi = int(xx + gap / 2 + ox), base + oy
                w = min(a.shape[1], cin.shape[1] - xi)
                if w > 0:
                    cin[yi:yi + a.shape[0], xi:xi + w] = np.maximum(cin[yi:yi + a.shape[0], xi:xi + w], a[:, :w])
                xx += av + gap
        cin[:, -8:] = cin[:, :8]
        _PZ[key] = cin
    cin = _PZ[key]
    ss, al = 2.0, cin.shape[0]
    m2 = int(px * 1.6 + inc * ra)
    X0, X1, Y0, Y1 = max(0, int(cx - ra - 4)), min(W, int(cx + ra + 4)), max(0, int(cy - m2 - .25 * ra)), min(H, int(cy + m2 + .25 * ra))
    if X1 <= X0 or Y1 <= Y0:
        return
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    rz = math.radians(g.get("ladea", -6))
    dx, dy = xx - cx, yy - cy
    a_, b_ = dx * math.cos(rz) + dy * math.sin(rz), -dx * math.sin(rz) + dy * math.cos(rz)
    t = np.clip(a_ / ra, -1, 1)
    fi, co = np.arcsin(t), np.sqrt(np.maximum(0, 1 - t * t))
    off = math.radians(g.get("gira", 40.0) * lf / float(R.fps) + g.get("desde", 0)) * ra
    dentro = (np.abs(a_) < ra).astype(np.float32)
    ent = _entra(lf - g.get("inicio", 0), g.get("entra", 14)) if lf >= g.get("inicio", 0) else 0.0
    def cara(phi, signo):
        e = 1 + signo * per * co
        v = (b_ - signo * inc * ra * co) / e * ss + al * .5
        uu = np.mod(phi * ra - off, L) * ss
        a = cv2.remap(cin, uu.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        borde = np.clip((co - .10) / .30, 0, 1) * dentro
        barre = np.clip((ent * 1.15 * math.pi - np.abs(phi)) / .25, 0, 1) if ent < 1 else 1.0      # nace al frente y se cierra por atrás
        return a.astype(np.float32) / 255.0 * borde * barre
    col = np.array(PE.hex2bgr(g.get("color", "#ffffff")), np.float32)
    roi = frame[Y0:Y1, X0:X1].astype(np.float32)
    ms = mascara(frame, g, R, lf)[Y0:Y1, X0:X1].astype(np.float32) / 255.0 if g.get("mascara") else np.zeros_like(co)
    at = cara(math.pi - fi, -1) * (1 - ms) * g.get("atras", .42)
    ad = cara(fi, 1) * g.get("opacidad", 1.0)
    roi += (col - roi) * at[..., None]
    roi += (col - roi) * ad[..., None]
    frame[Y0:Y1, X0:X1] = np.clip(roi + .5, 0, 255).astype(np.uint8)


def te_orbita(frame, g, lf, W, H, seed, R):
    if g.get("modo") == "anillo":
        return _anillo(frame, g, lf, W, H, R)
    u = PE.corto(W, H)
    ws = g["texto"].split()
    if not ws:
        return
    n = _n(g, lf, len(ws))
    cx, cy = _sitio(g, lf)
    cx, cy = cx * W, cy * H
    x0, y0, x1, y1 = _seguro(W, H)
    fm = PE.fmt(W, H)
    fu, fk, tr = g.get("fuente", "negrita"), g.get("fuente_clave", "cursiva"), -0.045
    # bloques: las palabras de 1–3 letras se van con la siguiente para que ninguna quede suelta en el anillo
    bl, cur = [], []
    for q, w in enumerate(ws):
        cur.append(q)
        if len(w.strip(".,")) > 3 or len(cur) == 2 or q == len(ws) - 1 or len(ws) <= 6:
            bl.append(cur); cur = []
    if len(bl) > 2 and len(ws[bl[-1][0]]) <= 3 and len(bl[-1]) == 1 and len(ws) > 6:
        bl[-2] += bl.pop()
    px = g.get("alto", .054 if fm == "h" else .058) * u
    rad = g.get("radio", .30) * u
    esp = lambda p_: p_ * .24
    for _ in range(24):                                       # reparte por longitud de arco: huecos iguales entre bloques
        med = []
        for b in bl:
            av = [_glifo(ws[q], px * (1.28 if _clave(ws[q], g) else 1), fk if _clave(ws[q], g) else fu, -0.02 if _clave(ws[q], g) else tr)[3] for q in b]
            med.append((av, sum(av) + esp(px) * (len(b) - 1)))
        wm = max(m[1] for m in med)
        libre = min(cx - x0, x1 - cx)
        rx = min(rad * (1.3 if fm == "h" else 1.0), libre - .5 * wm * .82)
        ry = min(rad * (.98 if fm == "h" else 1.22), min(cy - y0, y1 - cy) - px * .5)
        rx, ry = max(rx, .1 * u), max(ry, .1 * u)
        th = np.linspace(0, 2 * math.pi, 361)
        ds = np.hypot(-rx * np.sin(th), ry * np.cos(th)) * (th[1] - th[0])
        L = np.concatenate([[0], np.cumsum(ds[:-1])])
        a0 = math.radians(g.get("desde", -128))
        ang = [a0 + 2 * math.pi * q / len(bl) for q in range(len(bl))]
        for _ in range(10):
            ext = [abs(math.sin(a)) * rx / math.hypot(rx * math.sin(a), ry * math.cos(a)) * m[1] + abs(math.cos(a)) * ry / math.hypot(rx * math.sin(a), ry * math.cos(a)) * px for a, m in zip(ang, med)]
            hueco = (L[-1] - sum(ext)) / len(bl)
            s0 = np.interp(a0 % (2 * math.pi), th, L)
            pos, s = [], 0.0
            for q in range(len(bl)):
                pos.append(s); s += ext[q] / 2 + hueco + ext[(q + 1) % len(bl)] / 2
            ang = [float(np.interp((s0 + q_) % L[-1], L, th)) for q_ in pos]
        if hueco > .42 * px or px < .04 * u:
            break
        px *= .94
    _velo(frame, cx, cy, rx * 1.45, ry * 1.4, g.get("velo", .22))
    p = _Pila(W, H)
    dur = float(max(1, g.get("dur", 48)))
    t = frame.copy()
    for b, m, a in zip(bl, med, ang):
        a += math.radians(g.get("deriva", 5)) * lf / dur      # el anillo respira: gira y se abre un poco
        ex, ey = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        ex = min(max(ex, x0 + m[1] / 2), x1 - m[1] / 2)
        x = ex - m[1] / 2
        base = ey + _cap(px, fu) / 2.0
        for q, av in zip(b, m[0]):
            v = _visto(g, lf, q)
            if q < n and v >= 0:
                e = _entra(v, 7)
                k = _clave(ws[q], g)
                sx, sy = (1 - e) * -math.cos(a) * .035 * u, (1 - e) * -math.sin(a) * .035 * u
                _pluma(p, ws[q], px * (1.28 if k else 1), fk if k else fu, PE.hex2bgr(g.get("acento", g.get("color", "#ffffff")) if k else g.get("color", "#ffffff")),
                       x + sx, base + sy, -0.02 if k else tr, PE.clamp((v + 1) / 4.0), .82 + .18 * e + 1e-4)
            x += av + esp(px)
    p.dibuja(t, g.get("sombra", .35))
    if g.get("mascara"):
        _delante(frame, t, mascara(frame, g, R, lf))
    else:
        frame[:] = t


def _renglon_vivo(frame, g, lf, W, H, texto, px, cy, fuente, tr, col, vistos, sombra=.6, velo=.45, inter=1.12, maxw=None):
    """Frase centrada en renglones parejos; cada palabra entra con curva y el renglón se recentra al crecer."""
    x0, y0, x1, y1 = _seguro(W, H)
    maxw = maxw or (x1 - x0)
    lin, px = _parte(texto, px, fuente, tr, maxw, (y1 - y0) * .92, inter)
    cap = _cap(px, fuente)
    paso = px * inter
    alto = cap + paso * (len(lin) - 1)
    base = min(max(cy - alto / 2.0, y0), y1 - alto) + cap
    esp = _glifo("a a", px, fuente, tr)[3] - 2 * _glifo("a", px, fuente, tr)[3]
    filas, q, ancho = [], 0, 1.0
    for l in lin:
        fila, wv = [], 0.0
        for w in l:
            k = _clave(w, g)
            fw, pw, tw = (g.get("fuente_clave", "cursiva"), px * (1.0 if fuente in ("serif", "cursiva") else 1.14), -0.01) if k else (fuente, px, tr)
            av = _glifo(w, pw, fw, tw)[3]
            v = vistos(q)
            q += 1
            fila.append((w, pw, fw, tw, g.get("acento", col) if k else col, wv, v))
            if v >= 0:
                wv += (av + esp) * _entra(v, 6)
        filas.append((fila, wv))
        ancho = max(ancho, wv)
    if max(f[1] for f in filas) <= 0:
        return base, paso, lin, px
    _velo(frame, W / 2.0, base - cap / 2.0 + paso * (len(lin) - 1) / 2.0, max(.22 * W, ancho * .62), alto * .5 + px * 1.15, velo, _tono(col))
    p = _Pila(W, H)
    for r, (fila, wv) in enumerate(filas):
        xs = W / 2.0 - max(0.0, wv - esp) / 2.0
        for w, pw, fw, tw, c, x, v in fila:
            if v >= 0:
                e = _entra(v, 6)
                _pluma(p, w, pw, fw, PE.hex2bgr(c), xs + x, base + r * paso, tw, PE.clamp((v + 1) / 5.0), 1 + 1e-4, (1 - e) * .22 * px)
    p.dibuja(frame, sombra, g.get("halo", 0.0), PE.hex2bgr(col))
    return base, paso, lin, px


def te_cruza(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    h = PE.fmt(W, H) == "h"
    px = g.get("alto", .098 if h else .108) * u
    fu, tr, col = g.get("fuente", "serif"), g.get("tracking", -0.02), g.get("color", "#ffffff")
    cy = g.get("y", .5) * H
    x0, y0, x1, y1 = _seguro(W, H)
    maxw = (x1 - x0) * (g.get("ancho", .78) if h else 1.0)
    if g.get("modo", "crece") == "fijo":                      # fragmentos que se relevan en el mismo sitio
        fr = g["fragmentos"]
        n = _n(g, lf, len(fr))
        if n:
            v = _visto(g, lf, n - 1)
            _renglon_vivo(frame, g, lf, W, H, fr[n - 1], px, cy, fu, tr, col, lambda q: v + 2, g.get("sombra", .35), g.get("velo", .28), 1.06, maxw)
        return
    if _n(g, lf, len(g["texto"].split())):                    # el renglón crece y se recentra con cada palabra
        _renglon_vivo(frame, g, lf, W, H, g["texto"], px, cy, fu, tr, col, lambda q: _visto(g, lf, q), g.get("sombra", .35), g.get("velo", .28), 1.06, maxw)


def te_escalera(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    niv = g["niveles"]                                        # [chico, artículo, gigante]
    v_ = PE.fmt(W, H) != "h"
    m = len(niv)
    _r = lambda l: [l[min(q, max(0, len(l) - 2))] if q < m - 1 else l[-1] for q in range(m)]   # el último nivel siempre es el gigante
    tam = _r(g.get("tamanos", [.056, .10, .40] if not v_ else [.062, .11, .38]))
    fu = _r(g.get("fuentes", ["media", "cursiva", "serif"]))
    col = [g.get("color", "#ffffff")] * (m - 1) + [g.get("acento", g.get("color", "#ffffff"))]
    trs = [-0.01 if f in ("condensada", "cursiva", "serif") else -0.03 for f in fu]
    total = sum(len(l.split()) for l in niv)
    n = _n(g, lf, total)
    cx = g.get("x", .5) * W
    maxw = min(x1 - x0, 2 * min(cx - x0, x1 - cx) if abs(cx - W / 2) > 1 else x1 - x0)
    est = sum(_cap(100, f) / 100.0 * t_ * u * 1.25 for f, t_ in zip(fu, tam)) + g.get("aire", .034) * u * (m - 1)
    kz = min(1.0, (y1 - y0) / est)                            # muchos niveles: todo baja parejo
    filas, y = [], 0.0
    for k, l in enumerate(niv):                               # se apila por tinta, no por caja de fuente
        px = _cabe(l, tam[k] * u * kz, fu[k], trs[k], maxw)
        a, ox, oy, av = _glifo(l, px, fu[k], trs[k])
        filas.append((l, px, a.shape[1], -oy, ox))
        y += a.shape[0] + (g.get("aire", .034) * u if k < m - 1 else 0)
    top = g["y"] * H if g.get("y") is not None else y0 + .06 * H
    top = max(y0 * .9, min(top, y1 - y))
    _velo(frame, cx, top + y / 2, max(f[2] for f in filas) * .68, y * .85, g.get("velo", .22) * _entra(lf - g.get("inicio", 0), 8))
    t = frame.copy()
    p = _Pila(W, H)
    c = 0
    for k, (l, px, wt, asc, ox) in enumerate(filas):
        ws = l.split()
        x = cx - wt / 2.0 - ox
        a0 = _glifo(l, px, fu[k], trs[k])
        for j, w in enumerate(ws):
            v = _visto(g, lf, c)
            if c < n and v >= 0:
                if k == m - 1:                                # el gigante cae y se asienta
                    e = _rebote((v + 1) / 8.0, 1.3)
                    _pluma(p, w, px, fu[k], PE.hex2bgr(col[k]), x, top + asc, trs[k], PE.clamp((v + 1) / 3.0), 1.22 - .22 * e + .0006 * v)
                else:
                    _pluma(p, w, px, fu[k], PE.hex2bgr(col[k]), x, top + asc, trs[k], PE.clamp((v + 1) / 4.0), 1 + 1e-4, (1 - _entra(v, 6)) * .35 * px)
            x += _glifo(w + " ", px, fu[k], trs[k])[3]
            c += 1
        top += a0[0].shape[0] + g.get("aire", .034) * u
    tinta = p.dibuja(t, g.get("sombra", .32), g.get("halo", 0.0), PE.hex2bgr(col[-1]), .028)
    if g.get("mascara"):
        ms = mascara(frame, g, R, lf)
        if tinta is not None:
            _sombra_sujeto(t, tinta, ms, u)
        _delante(frame, t, ms)
    else:
        frame[:] = t


def te_lista(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    it = g["lineas"]
    n = _n(g, lf, len(it))
    if not n:
        return
    h = PE.fmt(W, H) == "h"
    fu, tr = g.get("fuente", "negrita"), g.get("tracking", -0.035)
    centro = g.get("centro") is not None                      # "centro": x (0–1): renglones centrados y movidos un poco, como dichos de corrido
    paso_x = 0 if centro else g.get("escalon", .03 if h else .035) * u
    xi = x0 + g.get("x", 0.0) * W
    cx = g.get("centro", .5) * W if centro else 0
    maxw = 2 * min(cx - x0, x1 - cx) * .94 if centro else (x1 - xi) * (g.get("ancho", .62) if h else 1.0) - paso_x * (len(it) - 1) - .035 * u
    px = min(_cabe(l, g.get("alto", .050 if h else .054) * u, fu, tr, maxw) for l in it)
    paso = min(px * g.get("interlinea", 1.34), (y1 - y0) / max(1.0, len(it) + .3))
    cap = _cap(px, fu)
    alto = cap + paso * (len(it) - 1)
    top = min(max(g.get("y", .3) * H, y0), y1 - alto)
    ac = PE.hex2bgr(g.get("acento", g.get("color", "#ffffff")))
    e0 = _entra(_visto(g, lf, 0), 8)
    if g.get("velo", .35) > 0:
        _velo(frame, cx if centro else xi + maxw * .3, top + alto / 2, maxw * (.5 if centro else .8), alto * .5 + px * 1.3, g.get("velo", .35) * e0)
    v = _visto(g, lf, n - 1)
    e = _entra(v, 7)
    p = _Pila(W, H)
    marca = g.get("marca", False)
    sang = .035 * u if marca else 0
    baja = g.get("atenua", .55)                               # cuánto se quedan prendidos los renglones anteriores
    t = frame.copy() if g.get("mascara") else frame
    for q in range(n):
        vq = _visto(g, lf, q)
        eq = _entra(vq, 8)
        act = 1.0 if q == n - 1 else 0.0
        if q == n - 2:
            act = 1 - e                                       # la anterior cede el acento, no se apaga de golpe
        blanco = np.array(PE.hex2bgr(g.get("color", "#ffffff")), np.float32)
        col = tuple(blanco * (1 - act) + np.array(ac, np.float32) * act)
        al = PE.clamp((vq + 1) / 5.0) * (baja + (1 - baja) * act)
        if centro:
            corre = (0, -.42, .30, -.18, .38, -.30)[q % 6] * px
            _pluma(p, it[q], px, fu, col, cx - _glifo(it[q], px, fu, tr)[3] / 2.0 + corre, top + cap + q * paso, tr, al, 1 + 1e-4, (1 - eq) * .35 * px)
        else:
            _pluma(p, it[q], px, fu, col, xi + sang + q * paso_x - (1 - eq) * .06 * u, top + cap + q * paso, tr, al, 1 + 1e-4)
    if marca:                                                 # una sola marca de acento que baja de línea en línea
        j = (n - 1) if n == 1 else (n - 2 + e)
        hm = int(cap * 1.12)
        wm = max(2, int(.004 * u))
        b = np.zeros((hm + 4, wm + 4), np.uint8)
        b[2:-2, 2:-2] = 255
        p.pon(b, ac, xi + wm / 2.0 + j * paso_x, top + cap / 2.0 + j * paso, 1.0, (1 if n > 1 else e0) + 1e-4)
    p.dibuja(t, g.get("sombra", .35))
    if g.get("mascara"):
        _delante(frame, t, mascara(frame, g, R, lf))


def te_enumera(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    it = g["nombres"]
    n = _n(g, lf, len(it))
    if not n:
        return
    v = _visto(g, lf, n - 1)
    fu, tr, ac = g.get("fuente", "serif"), g.get("tracking", -0.02), g.get("acento", g.get("color", "#ffffff"))
    pxm = g.get("alto", .24 if PE.fmt(W, H) == "h" else .25) * u
    px = min(_cabe(t, pxm, fu, tr, x1 - x0) for t in it) if g.get("parejo", True) else _cabe(it[n - 1], pxm, fu, tr, x1 - x0)
    cy = g.get("y", .5) * H
    if px < .1 * u and " " in it[n - 1]:                      # nombre largo: se apila en vez de hacerse chico
        a, px = _bloque(it[n - 1], pxm, fu, tr, x1 - x0, (y1 - y0) * .5)
        cap = a.shape[0]
        oy = -cap
    else:
        a, ox, oy, av = _glifo(it[n - 1], px, fu, tr)
        cap = _cap(px, fu)
    base = cy + cap / 2.0
    _velo(frame, W / 2.0, cy + .03 * u, max(.26 * W, a.shape[1] * .7), cap * .7 + .16 * u, g.get("velo", .25))
    p = _Pila(W, H)
    e = _rebote((v + 2) / 6.0, 1.4)
    p.pon(a, PE.hex2bgr(ac), W / 2.0, base + oy + a.shape[0] / 2.0, PE.clamp((v + 2) / 3.0), 1.2 - .2 * e + .0008 * v + 1e-4)
    if g.get("contador", False):                               # cifra + una raya por nombre, pegadas a la palabra
        pc = max(.036, g.get("alto_contador", .044)) * u
        yb = base + max(0, oy + a.shape[0]) + .05 * u
        k = len(it)
        lw = min(.055 * u, (x1 - x0) * .6 / k)
        ga = .012 * u
        tx = "%02d" % n
        ta = _glifo(tx, pc, "mono", 0)
        tb = _glifo("%02d" % k, pc, "mono", 0)
        ancho = ta[3] + tb[3] + 2 * .022 * u + k * lw + (k - 1) * ga
        x = W / 2.0 - ancho / 2.0
        cm = _cap(pc, "mono")
        blanco = PE.hex2bgr(g.get("color", "#ffffff"))
        _pluma(p, tx, pc, "mono", blanco, x, yb + cm, 0)
        x += ta[3] + .022 * u
        gr = max(2, int(.005 * u))
        for q in range(k):
            b = np.full((gr + 2, int(lw)), 255, np.uint8); b[0] = b[-1] = 0
            p.pon(b, blanco, x + lw / 2, yb + cm / 2.0, .35)
            if q < n:
                ll = max(3, int(lw * (_entra(v, 6) if q == n - 1 else 1)))
                p.pon(b[:, :ll], PE.hex2bgr(ac), x + ll / 2.0, yb + cm / 2.0, 1.0)
            x += lw + ga
        _pluma(p, "%02d" % k, pc, "mono", blanco, x - ga + .022 * u, yb + cm, 0, .7)
    p.dibuja(frame, g.get("sombra", .32), g.get("halo", 0.0), PE.hex2bgr(ac), .028)


def te_tachado(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    h = PE.fmt(W, H) == "h"
    fu, tr = g.get("fuente", "media"), g.get("tracking", -0.03)
    cx = g.get("x", .5) * W
    lin, px = _parte(g["texto"], g.get("alto", .07 if h else .078) * u, fu, tr, min((x1 - x0) * (.86 if h else .96), 2 * min(cx - x0, x1 - cx)), (y1 - y0) * .8, 1.2)
    total = sum(len(l) for l in lin)
    n = _n(g, lf, total)
    if not n:
        return
    cap, paso = _cap(px, fu), px * 1.2
    alto = cap + paso * (len(lin) - 1)
    top = min(max(g.get("y", .7 if h else .6) * H - alto / 2.0, y0), y1 - alto - .02 * u)
    dur, sale = g.get("dur", 60), max(4, g.get("sale", 14))
    if g.get("borra", True):
        s = PE.clamp((lf - (dur - sale) + 1) / float(sale))   # 0→.55 la raya cruza; .55→1 se retrae y borra la frase
        raya, borra = PE.EASE["inout"](PE.clamp(s / .55)), PE.EASE["in"](PE.clamp((s - .6) / .4))
    else:                                                     # "borra": false: la raya cruza en `raya` + 6 cuadros y se queda
        s = PE.clamp((lf - g.get("raya", dur - sale) + 1) / 6.0)
        raya, borra = PE.EASE["out"](s), 0.0
    av = [[_glifo(w + (" " if j < len(l) - 1 else ""), px, fu, tr)[3] for j, w in enumerate(l)] for l in lin]
    _velo(frame, cx, top + alto / 2, max(sum(a) for a in av) * .66, alto * .5 + px * 1.2, g.get("velo", .3) * _entra(_visto(g, lf, 0), 8) * (1 - borra))
    p = _Pila(W, H)
    gris, blanco = np.array(PE.hex2bgr(g.get("gris", "#9a9a9a")), np.float32), np.array(PE.hex2bgr(g.get("color", "#ffffff")), np.float32)
    apaga = 1 - (1 - g.get("apaga", g.get("tachada", .55))) * raya if not g.get("borra", True) else 1.0      # ya tachada, la frase baja de luz
    q = 0
    ent = _visto(g, lf, total - 1)                            # la última palabra se queda gris un momento y al final prende
    barras = []
    for r, l in enumerate(lin):
        wl = sum(av[r])
        xl = cx - wl / 2.0
        base = top + cap + r * paso
        x = xl
        for j, w in enumerate(l):
            v = _visto(g, lf, q)
            if q < n and v >= 0:
                sig = _visto(g, lf, q + 1) if q < total - 1 else ent - g.get("prende", 8)
                k = PE.clamp((sig + 1) / 4.0)
                _pluma(p, w, px, fu, tuple(gris * (1 - k) + blanco * k), x, base, tr, PE.clamp((v + 1) / 4.0) * apaga, 1 + 1e-4, (1 - _entra(v, 6)) * .25 * px)
            x += av[r][j]; q += 1
        if q - len(l) < n:                                    # renglones que no alcanzaron a salir no se tachan
            barras.append((xl - .02 * u, xl + wl + .02 * u, base - _glifo("x", px, fu, tr)[0].shape[0] * .5))
    orig = frame.copy() if g.get("mascara") else None
    som = g.get("sombra", .35)
    if s > 0:
        limpio = frame.copy()
        p.dibuja(frame, som)
        k_ = .55 * raya * (1 - borra)                         # sin raya: la frase se apaga y, si `borra`, se va
        frame[:] = cv2.addWeighted(limpio, max(k_, borra), frame, 1 - max(k_, borra), 0)
    else:
        p.dibuja(frame, som)
    if orig is not None:
        t = frame.copy()
        frame[:] = orig
        _delante(frame, t, mascara(orig, g, R, lf))
    if borra < .3:
        _antes(frame, g, lf, W, H, cx - max(sum(a) for a in av) / 2.0, top, g.get("color", "#ffffff"))


def _raya(frame, limpio, barras, raya, borra, px, u, W, H, ac, gro):
    """Raya de pluma que cruza cada renglón (y, si borra > 0, se lleva la frase)."""
    m = len(barras)
    for r, (xa, xb, yb) in enumerate(barras):
        rr = PE.clamp(raya * (1 + .25 * (m - 1)) - .25 * r)
        br = PE.clamp(borra * (1 + .25 * (m - 1)) - .25 * r)
        a, b = xa + (xb - xa) * br, xa + (xb - xa) * rr
        if br > 0:                                            # lo que la raya ya soltó, desaparece con ella
            ya, yc = int(max(0, yb - px * 1.1)), int(min(H, yb + px * .95))
            xi = int(PE.clamp(a, 0, W))
            frame[ya:yc, :xi] = limpio[ya:yc, :xi]
            if rr >= 1 and br >= 1:
                frame[ya:yc] = limpio[ya:yc]
        if b - a > 2:
            t = np.linspace(0, 1, 40)
            xs = xa + (xb - xa) * t
            on = (xs >= a) & (xs <= b)
            xs = np.concatenate([[a], xs[on], [b]])
            tt = (xs - xa) / (xb - xa)
            ondul = np.sin(tt * 3.1 + r) * .035 * px - (tt - .5) * .07 * px       # a pulso: sube un poco hacia la derecha
            gg = gro * (.62 + .38 * np.sin(np.clip(tt * 1.04, 0, 1) * math.pi) ** .5 + .08 * np.sin(tt * 11 + r * 2)) * .5
            poly = np.concatenate([np.stack([xs, yb + ondul - gg], 1), np.stack([xs, yb + ondul + gg], 1)[::-1]])
            cv2.fillPoly(frame, [np.int32(np.round(poly * 8))], ac, cv2.LINE_AA, 3)


ABC = "ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#%&/"


def _cifra(frame, g, lf, W, H, seed, R):
    """Una palabra ya en su tipografía: cada lugar cambia de letra cada `cambia` cuadros y se resuelve desde `desde`
    (nunca, si no lo pones). Con `mascara` queda detrás de la persona."""
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    t, fu, tr = g["texto"], g["fuente"], g.get("tracking", 0.0)
    lo = lf - g.get("inicio", 0)
    if lo < 0 or not t.strip():
        return
    px = _cabe(t, g.get("alto", .24 if PE.fmt(W, H) == "h" else .26) * u, fu, tr, min((x1 - x0) * 1.04, g.get("ancho", .8 if PE.fmt(W, H) == "h" else .92) * W))
    x, y = _sitio(g, lf)
    tot = _glifo(t, px, fu, tr)[3]
    esc = 1 + g.get("crece", .03) * lf / float(max(1, g.get("dur", 24)))
    base = y * H + _glifo("x" if t == t.lower() else "H", px, fu, 0)[0].shape[0] / 2.0
    abc = g.get("abc") or ("abcdeghkmnopqrsuvxyz" if t == t.lower() else ABC)
    col = PE.hex2bgr(g.get("color", "#ffffff"))
    desde, res, cada = g.get("desde"), float(max(1, g.get("resuelve", 14))), max(1, g.get("cambia", 3))
    orden = list(_rng("orden", g.get("semilla", 5)).permutation(len(t)))
    anc = {z: _glifo(z, 100, fu, tr)[3] for z in abc}         # en cada lugar solo letras de ancho parecido: no se enciman ni dejan huecos
    entra = float(max(1, g.get("entra", 4)))
    p, av, brillo = _Pila(W, H), 0.0, 0.0
    for q, ch in enumerate(t):
        cel = _glifo(ch, px, fu, tr)[3]
        c = x * W + (av + cel / 2.0 - tot / 2.0) * esc
        av += cel
        if ch == " ":
            continue
        tq = desde + res * orden[q] / max(1.0, len(t) - 1.0) if desde is not None else 1e9
        r = _rng("cif", g.get("semilla", 5), q, (lo + q) // cada)
        if lo >= tq:
            z, al, e = ch, 1.0, 1 + .05 * (1 - _entra(lo - tq, 8))
            brillo = max(brillo, 1 - _entra(lo - tq, 10))
        else:
            w = _glifo(ch, 100, fu, tr)[3]
            op = sorted((z for z in abc if z != ch), key=lambda z: abs(anc[z] - w))[:8]
            z = op[r.randint(len(op))]
            al, e = (.66 + .34 * r.rand()) * g.get("opacidad", 1.0), 1.0
        a, ox, oy, _ = _glifo(z, px, fu, 0)
        p.pon(a, col, c, base + (oy + a.shape[0] / 2.0) * esc, al * PE.clamp((lo + 1 - q * g.get("escalona", 0)) / entra), esc * e + 1e-4)
    f = frame.copy()
    if g.get("velo", .2) > 0:
        _velo(f, x * W, y * H, tot * .62, px * .8, g.get("velo", .2) * _entra(lo, 6))
    p.dibuja(f, g.get("sombra", .25), g.get("halo", .16) * (1 + 1.6 * brillo), col, .03)
    if g.get("mascara"):
        _delante(frame, f, mascara(frame, g, R, lf))
    else:
        frame[:] = f
    alt = max(-_glifo(z, px, fu, 0)[2] for z in abc + (t.replace(" ", "") if desde is not None else ""))      # la letra más alta que puede salir
    _antes(frame, g, lo, W, H, x * W - tot / 2.0 * esc, base - alt * esc, g.get("color", "#ffffff"))


def te_descifra(frame, g, lf, W, H, seed, R):
    if g.get("fuente"):
        return _cifra(frame, g, lf, W, H, seed, R)
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    t = g["texto"]
    L = max(1, len(t))
    res = max(1, g.get("resuelve", 18))                       # cuadros que tarda en resolverse
    lo = lf - g.get("inicio", 0)
    if lo < 0:
        return
    k = int(L * PE.EASE["inout"](PE.clamp(lo / float(res))))
    h = PE.fmt(W, H) == "h"
    px = g.get("alto", .2 if h else .19) * u
    maxw = (x1 - x0) * (g.get("ancho", .72) if h else 1.0)
    ls = [t] if len(t) <= 14 or " " not in t else _renglones(t, px, "mono", .02, maxw, (y1 - y0) * .6)[0]
    t, L, m = " ".join(ls), max(1, len(" ".join(ls))), max(len(l) for l in ls)
    pm = _cabe("H" * m, px, "mono", .02, maxw)                # celdas fijas: el ancho no baila mientras se resuelve
    celda = _glifo("H", pm, "mono", .02)[3]
    cap = _cap(pm, "mono")
    cy = g.get("y", .5) * H
    ancho, sal = celda * m, pm * 1.15
    cel = []                                                  # centro de cada letra, renglón por renglón
    for r_, l in enumerate(ls):
        cel += [(W / 2.0 + celda * (q - (len(l) - 1) / 2.0), cy + (r_ - (len(ls) - 1) / 2.0) * sal) for q in range(len(l) + 1)]
    _velo(frame, W / 2.0, cy, ancho * .66, cap * 1.9 + sal * (len(ls) - 1) * .5, g.get("velo", .28) * _entra(lo, 6))
    p = _Pila(W, H)
    blanco, ac = PE.hex2bgr(g.get("color", "#ffffff")), PE.hex2bgr(g.get("acento", g.get("color", "#ffffff")))
    if k < L:
        n = int(math.ceil(L * PE.clamp((lo + 1) / float(max(1, res * .35)))))   # primero se teclea, luego se resuelve
        for q, ch in enumerate(t[:n]):
            if ch == " ":
                continue
            ok = q < k
            r = _rng("des", seed, q, (lo + q) // 2)
            c = ch if ok else ABC[r.randint(len(ABC))]
            a, ox, oy, av = _glifo(c, pm, "mono", 0)
            p.pon(a, blanco if ok else ac, cel[q][0], cel[q][1] + cap / 2.0 + oy + a.shape[0] / 2.0, 1.0 if ok else .68 + .32 * r.rand())
        x, yc = cel[min(L - 1, n if n < L else k)]
        if (lo // 5) % 2 == 0 or n < L:
            b = np.full((int(cap * 1.3), max(3, int(celda * .8))), 255, np.uint8)
            p.pon(b, PE.hex2bgr(g.get("cursor", g.get("acento", "#ffffff"))), x, yc, .9)
    else:
        fu = g.get("fuentes", ["mono", "media", "cursiva", "serif"])
        j = min(len(fu) - 1, max(0, lo - res) // max(1, g.get("cambia", 4)))
        v = max(0, lo - res) - j * max(1, g.get("cambia", 4))
        f = fu[j]
        ult = j == len(fu) - 1
        if f == "mono" and j == 0:
            for q, ch in enumerate(t):
                a, ox, oy, av = _glifo(ch, pm, "mono", 0)
                p.pon(a, blanco, cel[q][0], cel[q][1] + cap / 2.0 + oy + a.shape[0] / 2.0)
        else:                                                 # cada fuente entra al mismo ancho óptico; la última crece
            tr = -0.01 if f in ("condensada", "bebas", "cursiva", "serif", "slab", "bodoni") else -0.04
            meta = min(maxw, ancho * 1.02)
            if len(ls) > 1:
                a = _bloque("|".join(ls), px * 1.9, f, tr, maxw, (y1 - y0) * .7)[0]
                e = _entra(v, 5)
                p.pon(a, ac if ult else blanco, W / 2.0, cy, 1.0, (1.07 - .07 * e if ult else 1.02) + .0007 * v)
                p.dibuja(frame, g.get("sombra", .35), g.get("halo", 0.0), ac, .026)
                return
            a0 = _glifo(t, 100, f, tr)[0]
            pf = min(100 * meta / a0.shape[1], px * 1.9, 100 * .3 * H / max(1, a0.shape[0]))
            a, ox, oy, av = _glifo(t, pf, f, tr)
            cf = _cap(pf, f)
            e = _entra(v, 5)
            p.pon(a, ac if ult else blanco, W / 2.0, cy + cf / 2.0 + oy + a.shape[0] / 2.0, 1.0, (1.07 - .07 * e if ult else 1.02) + .0007 * v)
    p.dibuja(frame, g.get("sombra", .35), g.get("halo", 0.0), ac, .026)


# ----------------------------------------------------------------------------- letras de recorte
def _papel(w, h, seed):
    """Fibra de papel (float, media 0, ±1): moteado fino, manchas anchas y fibras cortas."""
    key = ("papel", 640)
    if key not in _PZ:
        r = _rng("papel")
        n = cv2.GaussianBlur(r.standard_normal((640, 640)).astype(np.float32), (0, 0), .8) * .8
        n += cv2.resize(r.standard_normal((14, 14)).astype(np.float32), (640, 640), interpolation=cv2.INTER_CUBIC) * .3
        fib = np.zeros((640, 640), np.float32)
        for _ in range(700):
            x, y, a, l = r.uniform(0, 640), r.uniform(0, 640), r.uniform(0, math.pi), r.uniform(6, 26)
            cv2.line(fib, (int(x), int(y)), (int(x + math.cos(a) * l), int(y + math.sin(a) * l)), float(r.uniform(-1.4, 1.4)), 1, cv2.LINE_AA)
        _PZ[key] = n + cv2.GaussianBlur(fib, (0, 0), .7) * 1.1
    r = _rng("pp", seed, w, h)
    t = np.tile(_PZ[key], (h // 640 + 2, w // 640 + 2))
    oy, ox = r.randint(0, 600), r.randint(0, 600)
    return t[oy:oy + h, ox:ox + w]


def _recorte(ch, alto, r, pal, previo):
    """Una letra recortada de revista: papel con fibra, impresión, canto blanco y corte a tijera. → (alfa, bgr, color)."""
    fu = ["condensada", "slab", "abril", "sans", "caslon", "cursiva", "bodoni", "chango", "bebas"]
    ops = [c for c in pal if c != previo] or pal
    bg = ops[r.randint(len(ops))]
    lum = sum(c * k for c, k in zip(PE.hex2bgr(bg), (.114, .587, .299)))
    tinta = "#15120f" if lum > 120 else "#f6f1e6"
    if lum > 200 and r.rand() < .4:
        tinta = [c for c in pal if 40 < sum(PE.hex2bgr(c)) / 3 < 180][:1] or [tinta]
        tinta = tinta[0]
    ss = 2
    if ch in "Iil1|!¡":                                       # letras delgadas: solo fuentes con remate, si no parecen un bloque
        fu = ["slab", "abril", "caslon", "bodoni"]
    f = fu[r.randint(len(fu))]
    a0 = _glifo(ch, 200, f, 0)[0]
    meta = alto * r.uniform(.62, .78) * ss
    ref = max(a0.shape[0], .62 * _cap(200, f))
    a = _glifo(ch, 200 * meta / ref, f, 0)[0]
    px, py = int(alto * ss * r.uniform(.1, .17)), int((alto * ss * r.uniform(.94, 1.06) - a.shape[0]) / 2)
    py = max(py, int(.08 * alto * ss))
    h, w = a.shape[0] + 2 * py, max(a.shape[1] + 2 * px, int(alto * ss * .5))
    B = np.empty((h, w, 3), np.float32); B[:] = PE.hex2bgr(bg)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    est = r.choice(["liso", "liso", "trama", "rayas", "marco"])
    otro = np.float32(PE.hex2bgr("#ffffff" if lum < 120 else "#000000"))
    if est == "trama":                                        # punto de imprenta
        d = alto * ss * .055
        u_, v_ = (xx + yy) / 1.414 / d, (xx - yy) / 1.414 / d
        ra = .2 + .22 * yy / h
        k = np.clip((ra - np.hypot(u_ - np.round(u_), v_ - np.round(v_))) * d * .8, 0, 1) * .2
        B = B * (1 - k[..., None]) + otro * k[..., None]
    elif est == "rayas":
        d = alto * ss * .13
        k = np.clip((np.abs(((xx + yy) / d) % 1 - .5) - .25) * d * .6 + .5, 0, 1) * .11
        B = B * (1 - k[..., None]) + otro * k[..., None]
    ox, oy = (w - a.shape[1]) // 2, (h - a.shape[0]) // 2
    k = np.zeros((h, w), np.float32)
    k[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a / 255.0
    pap = _papel(w, h, int(r.randint(10 ** 6)))
    k = k * np.clip(.95 - .1 * np.maximum(0, cv2.GaussianBlur(pap, (0, 0), 1.6)), 0, 1)     # la tinta no cubre parejo
    B = B * (1 - k[..., None]) + np.float32(PE.hex2bgr(tinta)) * k[..., None]
    # corte: cuatro lados algo torcidos con una o dos esquinas de más; canto de papel blanco
    j = lambda: r.uniform(-.035, .035) * alto * ss
    mg = .04 * alto * ss
    pts = [(mg + j(), mg + j())]
    for (xa, ya), (xb, yb) in (((mg, mg), (w - mg, mg)), ((w - mg, mg), (w - mg, h - mg)), ((w - mg, h - mg), (mg, h - mg)), ((mg, h - mg), (mg, mg))):
        if r.rand() < .55:
            q = r.uniform(.3, .7)
            pts.append((xa + (xb - xa) * q + j() * .5, ya + (yb - ya) * q + j() * .5))
        if (xb, yb) != (mg, mg):
            pts.append((xb + j(), yb + j()))
    M = np.zeros((h, w), np.uint8)
    cv2.fillPoly(M, [np.int32(pts)], 255, cv2.LINE_AA)
    d = cv2.distanceTransform((M > 127).astype(np.uint8), cv2.DIST_L2, 5)
    can = (.075 if est == "marco" else .016) * alto * ss
    c = np.clip(can - d + .5, 0, 1)[..., None]
    B = B * (1 - c) + np.float32((236, 243, 247)) * c
    luz = 1.05 - .1 * (yy / h * .7 + xx / w * .3)             # luz de arriba a la izquierda y pliegue apenas visible
    B = B * luz[..., None] + pap[..., None] * 6.5
    B += (np.clip(1 - np.abs(d - can * .3 - 1) / 2.0, 0, 1) * ((xx + yy) < (w + h) * .5) * 10)[..., None]
    sz = (max(2, w // ss), max(2, h // ss))
    return cv2.resize(M, sz, interpolation=cv2.INTER_AREA), cv2.resize(np.clip(B, 0, 255).astype(np.uint8), sz, interpolation=cv2.INTER_AREA), bg


def te_recortes(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    t = " ".join(g["texto"].split())
    if not t:
        return
    pal = g.get("paleta", ["#ece3d2", "#1a1918", "#a8452f", "#c49a58", "#33485c"])
    sem = g.get("semilla", seed)
    alto = g.get("alto", .3) * u
    key = ("rec", t, int(alto), tuple(pal), sem, W, H)
    if key not in _PZ:
        r = _rng("rec", sem, t)
        previo, pal_ = None, []
        for w in t.split(" "):
            cs = []
            for ch in w:
                a, b, previo = _recorte(ch, alto, r, pal, previo)
                cs.append((a, b, r.uniform(-7, 7), r.uniform(-.05, .05)))
            pal_.append(cs)
        anc = [sum(c[0].shape[1] for c in cs) * .97 for cs in pal_]
        esp, mejor = alto * .34, None
        for n in range(1, len(pal_) + 1):                     # elige los renglones que dejan la letra más grande
            filas, cur, lim = [], [], (sum(anc) + esp * (len(anc) - 1)) / n * (1.18 if n > 1 else 9)
            for q in range(len(pal_)):
                an = sum(anc[z] for z in cur) + esp * len(cur)
                if cur and an + anc[q] > lim:
                    filas.append(cur); cur = []
                cur.append(q)
            filas.append(cur)
            mx = max(sum(anc[z] for z in f) + esp * (len(f) - 1) for f in filas)
            e = min(1.0, (x1 - x0) / mx, (y1 - y0) * .8 / (len(filas) * alto * 1.08))
            if mejor is None or e > mejor[0] * 1.12:
                mejor = (e, filas)
        _PZ[key] = (pal_, anc, esp, mejor)
    pal_, anc, esp, (e, filas) = _PZ[key]
    todas = sum(len(p) for p in pal_)
    n = _n(g, lf, todas) if (g.get("cada") or g.get("tiempos")) else todas
    cy = g.get("y", .5) * H
    paso = alto * 1.06 * e
    cy = min(max(cy, y0 + paso * len(filas) / 2), y1 - paso * len(filas) / 2)
    _velo(frame, W / 2.0, cy, max(sum(anc[z] for z in f) for f in filas) * e * .6, paso * len(filas) * .75, g.get("velo", .3), 0)
    piso, aire = _Pila(W, H), _Pila(W, H)
    c = 0
    for j, f in enumerate(filas):
        x = W / 2.0 - (sum(anc[z] for z in f) + esp * (len(f) - 1)) * e / 2.0
        for z in f:
            for (a, b, ang, dy) in pal_[z]:
                w = a.shape[1] * .97 * e
                if c < n:
                    v = _visto(g, lf, c) if (g.get("cada") or g.get("tiempos")) else lf - c
                    k = _entra(v, 6)
                    vib = _rng("vib", sem, c, lf // 4)        # cuadro por cuadro, como papel movido a mano
                    dest = aire if k < 1 else piso
                    dest.pon(a, b, x + w / 2.0 + vib.uniform(-.0012, .0012) * u, cy + (j - (len(filas) - 1) / 2.0) * paso + dy * alto * e - (1 - k) * .05 * u,
                             PE.clamp((v + 1) / 3.0), e * (1 + .45 * (1 - k)), ang + (1 - k) * (14 if c % 2 else -14) + vib.uniform(-.8, .8))
                x += w
                c += 1
            x += esp * e
    piso.dibuja(frame, g.get("sombra", .5), 0, None, .016, .008)
    aire.dibuja(frame, g.get("sombra", .5) * .7, 0, None, .03, .022)


# ----------------------------------------------------------------------------- iconos y fichas
def _icono(nombre, lado, color="#ffffff"):
    """Iconos propios, dibujados grandes y con esquinas redondeadas: rayo, estrella, ojo, engrane, corazon, flecha, nube,
    foco, reloj, moneda, palomita, mensaje, libro. Devuelve BGRA."""
    key = ("ico", nombre, int(lado))
    if key not in _PZ:
        S = 512
        m = np.zeros((S, S), np.uint8)
        pol = lambda pts, v=255: cv2.fillPoly(m, [np.int32(np.array(pts, np.float32) * S)], v)
        cir = lambda x, y, r, v=255, g_=-1: cv2.circle(m, (int(x * S), int(y * S)), int(r * S), v, g_ if g_ < 0 else int(g_ * S))
        rec = lambda xa, ya, xb, yb, v=255: cv2.rectangle(m, (int(xa * S), int(ya * S)), (int(xb * S), int(yb * S)), v, -1)
        lin = lambda pts, g_, v=255: cv2.polylines(m, [np.int32(np.array(pts, np.float32) * S)], False, v, int(g_ * S))
        fino = []                                              # detalles que van después de redondear
        if nombre == "rayo":
            pol([[.6, .06], [.2, .56], [.46, .56], [.4, .94], [.8, .42], [.54, .42]])
        elif nombre == "estrella":
            pol([[.5 + (.47 if q % 2 == 0 else .215) * math.sin(q * math.pi / 5), .53 - (.47 if q % 2 == 0 else .215) * math.cos(q * math.pi / 5)] for q in range(10)])
        elif nombre == "ojo":
            th = np.linspace(0, math.pi, 60)
            pol(np.concatenate([np.stack([.5 - np.cos(th) * .46, .5 - np.sin(th) ** 1.2 * .29], 1), np.stack([.5 + np.cos(th) * .46, .5 + np.sin(th) ** 1.2 * .29], 1)]))
            fino = [("c", .5, .5, .19, 0), ("c", .5, .5, .115, 255), ("c", .55, .45, .035, 0)]
        elif nombre == "engrane":
            pts = []
            for q in range(8):
                a = q * math.pi / 4
                for da, r in ((-.24, .33), (-.17, .46), (.17, .46), (.24, .33)):
                    pts.append([.5 + math.sin(a + da) * r, .5 - math.cos(a + da) * r])
            pol(pts)
            fino = [("c", .5, .5, .145, 0)]
        elif nombre == "corazon":
            th = np.linspace(0, 2 * math.pi, 120)
            pol(np.stack([.5 + 16 * np.sin(th) ** 3 / 36.0, .46 - (13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)) / 36.0], 1))
        elif nombre == "flecha":
            pol([[.08, .4], [.54, .4], [.54, .17], [.93, .5], [.54, .83], [.54, .6], [.08, .6]])
        elif nombre == "nube":
            for x, y, r in ((.28, .6, .18), (.49, .43, .24), (.72, .57, .19)):
                cir(x, y, r)
            rec(.28, .56, .72, .78)
        elif nombre == "reloj":
            cir(.5, .5, .43)
            fino = [("l", [[.5, .24], [.5, .52], [.68, .62]], .07, 0)]
        elif nombre == "moneda":
            cir(.5, .5, .43)
            fino = [("a", .5, .5, .335, .035, 0), ("l", [[.5, .3], [.5, .7]], .09, 0)]
        elif nombre == "palomita":
            lin([[.14, .54], [.4, .78], [.86, .24]], .17)
        elif nombre == "mensaje":
            rec(.08, .16, .92, .7)
            pol([[.24, .66], [.24, .92], [.5, .68]])
            fino = [("l", [[.27, .36], [.73, .36]], .06, 0), ("l", [[.27, .51], [.58, .51]], .06, 0)]
        elif nombre == "libro":
            pol([[.5, .2], [.32, .13], [.07, .16], [.07, .8], [.32, .78], [.5, .86], [.68, .78], [.93, .8], [.93, .16], [.68, .13]])
            fino = [("l", [[.5, .2], [.5, .86]], .035, 0)]
        else:                                                  # foco
            cir(.5, .37, .3)
            pol([[.3, .55], [.7, .55], [.62, .72], [.38, .72]])
            rec(.39, .77, .61, .82); rec(.42, .87, .58, .92)
            fino = [("l", [[.42, .38], [.47, .47], [.53, .38], [.58, .47]], .035, 0), ("r", .3, .725, .7, .765, 0)]
        m = cv2.GaussianBlur(m, (0, 0), S * .018)              # desenfoque + umbral = esquinas redondas
        m = np.clip((m.astype(np.float32) - 127) * 9 + 127, 0, 255).astype(np.uint8)
        for f in fino:
            if f[0] == "c":
                cv2.circle(m, (int(f[1] * S), int(f[2] * S)), int(f[3] * S), f[4], -1, cv2.LINE_AA)
            elif f[0] == "a":
                cv2.circle(m, (int(f[1] * S), int(f[2] * S)), int(f[3] * S), f[5], int(f[4] * S), cv2.LINE_AA)
            elif f[0] == "l":
                cv2.polylines(m, [np.int32(np.array(f[1], np.float32) * S)], False, f[3], int(f[2] * S), cv2.LINE_AA)
            else:
                cv2.rectangle(m, (int(f[1] * S), int(f[2] * S)), (int(f[3] * S), int(f[4] * S)), f[5], -1)
        _PZ[key] = cv2.resize(m, (int(lado), int(lado)), interpolation=cv2.INTER_AREA)
    m = _PZ[key]
    out = np.empty(m.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color); out[..., 3] = m
    return out


def _sdf_caja(w, h, rad, mg=0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    qx, qy = np.abs(xx + .5 - w / 2) - (w / 2 - mg - rad), np.abs(yy + .5 - h / 2) - (h / 2 - mg - rad)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad


def _ficha(nombre, lado, acento, fondo):
    """Ficha de app: esquinas muy redondas, degradado, filo de luz arriba, icono con volumen. → (alfa, bgr)."""
    key = ("ficha", nombre, lado, acento, fondo)
    if key not in _PZ:
        ac, fo = np.float32(PE.hex2bgr(acento)), np.float32(PE.hex2bgr(fondo))
        d = _sdf_caja(lado, lado, lado * .235, 2)
        yy, xx = np.mgrid[0:lado, 0:lado].astype(np.float32) / lado
        base = fo * .62 + ac * .2
        t = (yy * .8 + xx * .2)[..., None]
        B = (base * 1.28 + ac * .1) * (1 - t) + base * .5 * t
        B += (np.exp(-(((xx - .32) / .42) ** 2 + ((yy - .1) / .3) ** 2)) * 22)[..., None]
        filo = np.clip(1 - np.abs(d + lado * .011) / (lado * .0085), 0, 1)
        B += (filo * (.95 - .75 * yy))[..., None] * (ac * .75 + 50)
        s = int(lado * .54)
        ic = _icono(nombre, s, "#ffffff")[..., 3]
        o = (lado - s) // 2
        k = np.zeros((lado, lado), np.float32); k[o:o + s, o:o + s] = ic / 255.0
        som = cv2.GaussianBlur(k, (0, 0), lado * .03)
        som = np.roll(som, int(lado * .025), 0)
        B *= (1 - .55 * som)[..., None]
        ti = (yy - .23) / .54
        ci = (ac * .45 + 140) * (1 - ti[..., None]) + ac * .92 * ti[..., None]
        B = B * (1 - k[..., None]) + np.clip(ci, 0, 255) * k[..., None]
        B += _papel(lado, lado, 3)[..., None] * 1.1
        _PZ[key] = ((np.clip(.5 - d, 0, 1) * 255).astype(np.uint8), np.clip(B, 0, 255).astype(np.uint8))
    return _PZ[key]


def te_fichas(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    pasos = g["pasos"]                                        # [{"palabra": .., "iconos": [..], "sub": ..}]
    n = max(1, _n(g, lf, len(pasos)))
    P_ = pasos[n - 1]
    v = lf - (g["tiempos"][n - 1] if g.get("tiempos") else g.get("inicio", 0) + (n - 1) * g.get("cada", 12))
    if v < 0:
        return
    h = PE.fmt(W, H) == "h"
    cx, cy = W / 2.0, g.get("y", .47) * H
    ac = g.get("acento", "#fff6e4")
    ic = P_.get("iconos", ["rayo", "estrella"])[:5]
    lado = int(min(g.get("ficha", .20 if h else .23) * u, (x1 - x0) / (len(ic) * .92 + .1)))
    fu = g.get("fuente", "serif")
    tr = -0.05 if fu in ("sans", "negrita") else -0.01
    pxm = g.get("alto", .25 if h else .26) * u
    px = min(_cabe(q["palabra"], pxm, fu, tr, x1 - x0) for q in pasos)
    a, ox, oy, av = _glifo(P_["palabra"], px, fu, tr)
    cap = _cap(px, fu)
    cy += lado * .33                                          # y es el centro del conjunto (fichas + palabra + sublínea)
    if g.get("foco", .1):                                     # luz del color del acento detrás, con grano para que no haga bandas
        w8, h8 = W // 8, H // 8
        yy, xx = np.mgrid[0:h8, 0:w8].astype(np.float32) * 8
        m = np.exp(-(((xx - cx) / (.52 * u)) ** 2 + ((yy - cy + lado * .1) / (.4 * u)) ** 2))
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * g.get("foco", .1) * (.8 + .2 * _entra(v, 10))
        m = m + (_granulado(W, H, 9) * .006)[..., None]
        frame[:] = np.clip(frame.astype(np.float32) + m * (np.float32(PE.hex2bgr(ac)) * .55 + 18), 0, 255).astype(np.uint8)
    r = _rng("fic", seed, n)
    pf = _Pila(W, H)
    giro = [-9, 9] if len(ic) == 2 else [0] if len(ic) == 1 else [(-11 + 22.0 * q / (len(ic) - 1)) for q in range(len(ic))]
    orden = sorted(range(len(ic)), key=lambda q: -abs(q - (len(ic) - 1) / 2.0))   # la del centro queda encima
    for q in orden:
        al, tex = _ficha(ic[q], lado, g.get("color_ficha", ac), g.get("fondo_ficha", "#1b1b22"))
        vq = v - q * 2
        e = _rebote((vq + 1) / 9.0, 1.7)
        d = q - (len(ic) - 1) / 2.0
        yb = cy - cap * .5 - lado * .34 + abs(d) * lado * .07
        flota = math.sin((lf + q * 17) * .09) * .004 * u
        pf.pon(al, tex, cx + d * lado * .9, yb + (1 - e) * .12 * u + flota, PE.clamp((vq + 1) / 4.0), .8 + .2 * e + 1e-4, -(giro[q] + r.uniform(-2, 2)) * (.4 + .6 * e))
    pf.dibuja(frame, .75, 0, None, .03, .018)
    p = _Pila(W, H)
    e = _rebote((v + 2) / 7.0, 1.5)
    base = cy + cap * .5
    tex = np.empty(a.shape + (3,), np.float32)                # la palabra, casi blanca arriba y en acento abajo
    ti = np.linspace(0, 1, a.shape[0], dtype=np.float32)[:, None, None]
    tex[:] = (np.float32(PE.hex2bgr(ac)) * .72 + 72) * (1 - ti) + np.float32(PE.hex2bgr(ac)) * ti
    p.pon(a, np.clip(tex, 0, 255).astype(np.uint8), cx, base + oy + a.shape[0] / 2.0, PE.clamp((v + 2) / 3.0), 1.16 - .16 * e + .0006 * v + 1e-4)
    p.dibuja(frame, g.get("sombra", .35), g.get("halo", .08) * (.8 + .2 * math.sin(lf * .5) if v > 8 else 1.35 - .05 * v), PE.hex2bgr(ac), .03)
    if P_.get("sub"):
        s = _Pila(W, H)
        ps = _cabe(P_["sub"], max(.036, g.get("alto_sub", .05 if h else .056)) * u, "media", -0.02, x1 - x0)
        sa = _glifo(P_["sub"], ps, "media", -0.02)
        es = _entra(v - 4, 7)
        _pluma(s, P_["sub"], ps, "media", PE.hex2bgr(g.get("color", "#ffffff")), cx - sa[3] / 2.0, base + max(0, oy + a.shape[0]) + .038 * u + _cap(ps, "media"), -0.02, PE.clamp((v - 3) / 5.0) * .92, 1 + 1e-4, (1 - es) * .02 * u)
        s.dibuja(frame, .5)


def te_remate(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    h = PE.fmt(W, H) == "h"
    antes, fin = g.get("antes", ""), g["texto"]
    px = g.get("alto", .05 if h else .052) * u
    lo = lf - g.get("inicio", 0)
    cre = float(max(1, g.get("crece", 10)))
    q = PE.EASE["out"](PE.clamp((lo + 1) / cre))
    osc = g.get("oscurece", .3)
    cx = g.get("x", .5) * W
    if osc:                                                   # se apaga el plano y pierde foco: solo queda la frase
        e = PE.EASE["inout"](PE.clamp((lf + 1) / 9.0))
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .007 * u / 4), (W, H), interpolation=cv2.INTER_LINEAR)
        frame[:] = cv2.addWeighted(frame, 1 - e, b, e * (1 - osc), 0)
    ff = g.get("fuente", "cursiva")
    lin, pf = _parte(fin, px * g.get("factor", 2.5), ff, -0.025, min((x1 - x0) * (.92 if h else 1.0), 2 * min(cx - x0, x1 - cx)), (y1 - y0) * (.5 if antes else .72), .98)
    capf, paso = _cap(pf, ff), pf * .92
    la, pa = _parte(antes, px, "media", -0.035, (x1 - x0) * .9, (y1 - y0) * .26, 1.2) if antes else ([[]], px)
    capa, ha = _cap(pa, "media"), 0
    aire = .062 * u
    if antes:
        ha = capa + pa * 1.2 * (len(la) - 1) + aire
    col = g.get("coletilla")
    pc = _cabe(col, max(.036, g.get("alto_coletilla", .042)) * u, "negrita", .16, x1 - x0) if col else 0
    capc = _cap(pc, "negrita") if col else 0
    hf = capf + paso * (len(lin) - 1)
    baja = pf * .22                                           # colas de g, j, y
    total = ha + hf + ((baja + .06 * u + capc) if col else 0)
    top = min(max(g.get("y", .5) * H - total / 2.0, y0), y1 - total)
    blanco, ac = PE.hex2bgr(g.get("color", "#ffffff")), PE.hex2bgr(g.get("acento", "#ffffff"))
    fondo = frame.copy() if g.get("mascara") else None
    p = _Pila(W, H)
    if antes:
        w_ = 0
        for r, l in enumerate(la):
            s = " ".join(l)
            x = cx - _glifo(s, pa, "media", -0.035)[3] / 2.0
            for w in l:
                v = lf - w_ * 2
                x += _pluma(p, w + " ", pa, "media", blanco, x, top + capa + r * pa * 1.2, -0.035, PE.clamp((v + 1) / 4.0) * (1 - .42 * q if lo >= 0 else 1), 1 + 1e-4, (1 - _entra(v, 6)) * .3 * pa)
                w_ += 1
    p.dibuja(frame, .5)
    if lo >= 0:
        pr = _Pila(W, H)
        esc = .8 + .2 * _rebote((lo + 1) / cre, .9) + .0007 * lo
        cyf = top + ha + hf / 2.0
        for r, l in enumerate(lin):                           # crece como un solo bloque desde su centro
            a, ox, oy, av = _glifo(" ".join(l), pf, ff, -0.025)
            y = top + ha + capf + r * paso + oy + a.shape[0] / 2.0
            pr.pon(a, ac, cx, cyf + (y - cyf) * esc, PE.clamp((lo + 1) / (cre * .5)), esc)
        pr.dibuja(frame, .5, g.get("halo", .22) * (1 + 1.4 * (1 - q)), ac, .03)
    d = lo - cre - 2
    if col and d >= 0:                                        # coletilla entre dos rayas que se abren
        pr = _Pila(W, H)
        s = _glifo(col, pc, "negrita", .16)
        yb = top + ha + hf + baja + .06 * u + capc
        e = _entra(d, 9)
        _pluma(pr, col, pc, "negrita", blanco, cx - (s[3] - .16 * pc) / 2.0, yb, .16, PE.clamp((d + 1) / 6.0) * .92, 1 + 1e-4)
        lr = min(.09 * u, (x1 - x0 - s[3]) / 2.0 - .04 * u)
        if lr > .02 * u:
            b = np.full((max(4, int(.003 * u) + 2), max(3, int(lr * e))), 255, np.uint8); b[0] = b[-1] = 0
            for sg in (-1, 1):
                pr.pon(b, ac, cx + sg * (s[3] / 2.0 + .03 * u + b.shape[1] / 2.0), yb - capc / 2.0, .7)
        pr.dibuja(frame, .5)
    if fondo is not None:                                     # la frase queda detrás de la persona
        t = frame.copy()
        frame[:] = fondo
        _delante(frame, t, mascara(fondo, g, R, lf))


def te_cielo(frame, g, lf, W, H, seed, R):
    """Segmenta el cielo (zona clara o azul unida al borde de arriba), lo aplana a un color de papel y escribe ahí."""
    u = PE.corto(W, H)
    # con "mascara" (p. ej. "oscuro" para siluetas al atardecer) el cielo es todo lo que la máscara no deja delante
    cielo = 255 - mascara(frame, g, R, lf) if g.get("mascara") else _cielo(frame, g.get("brillo_min", 55), (id(g),), lf)
    e = _entra(lf, g.get("entra", 8)) * g.get("fuerza", 1.0)
    key = ("cartel", W, H, g.get("color", "#efe6d2"))
    if key not in _PZ:                                        # papel: fibra, y un poco más de luz en el centro
        col = np.float32(PE.hex2bgr(g.get("color", "#efe6d2")))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx / W - .5) ** 2 + (yy / H - .4) ** 2)[..., None]
        _PZ[key] = np.clip(col * (1.015 - .16 * d) + _papel(W, H, 11)[..., None] * 2.6, 0, 255).astype(np.uint8)
    papel = _PZ[key]
    # la tierra, un paso más gráfica para que case con el papel
    tierra = frame
    if g.get("impreso", .5):
        k = g.get("impreso", .5) * e
        gr = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        c = np.float32(PE.hex2bgr(g.get("color", "#efe6d2"))) / 255.0
        duo = cv2.merge([cv2.convertScaleAbs(gr, alpha=1.12 * x, beta=b) for x, b in zip(c, (14, 10, 12))])
        tierra = cv2.addWeighted(frame, 1 - k, duo, k, 0)
    k = cv2.convertScaleAbs(cielo, alpha=e)
    k3 = cv2.merge([k, k, k])
    con = papel
    if g.get("texto"):
        x0, y0, x1, y1 = _seguro(W, H)
        ys, xs = np.where(cielo[::8, ::8] > 200)
        if len(ys):
            ys, xs = ys * 8, xs * 8
            fu, tr = g.get("fuente", "serif"), g.get("tracking", -0.02)
            fila = np.array([(cielo[y, ::8] > 200).mean() for y in range(0, H, 8)])
            hor = next((q for q in range(int(y0 // 8), len(fila)) if fila[q] < .5), len(fila)) * 8     # dónde empieza la tierra
            libre = max(.12 * H, hor - y0)
            ws = g["texto"].split()
            lin, px = _parte(g["texto"], g.get("alto", .34 if PE.fmt(W, H) == "h" else .4) * u, fu, tr, x1 - x0, libre * .95, 1.02)
            cap = _cap(px, fu)
            t_ = cap + px * 1.02 * (len(lin) - 1)
            if t_ > libre * .8:
                kk = libre * .8 / t_
                px *= kk; cap = _cap(px, fu); t_ = cap + px * 1.02 * (len(lin) - 1)
            cy = g["y"] * H if g.get("y") is not None else y0 + (hor - y0) * .5
            top = min(max(cy - t_ / 2.0, y0), max(y0, y1 - t_))
            n = _n(g, lf, len(ws)) if (g.get("cada") or g.get("tiempos")) else len(ws)
            p = _Pila(W, H)
            q = 0
            for r, l in enumerate(lin):
                x = W / 2.0 - _glifo(" ".join(l), px, fu, tr)[3] / 2.0
                for w in l:
                    v = _visto(g, lf, q) if (g.get("cada") or g.get("tiempos")) else lf - q * 2
                    if q < n and v >= 0:
                        ew = _entra(v, 9)
                        _pluma(p, w, px, fu, PE.hex2bgr(g.get("tinta", "#1a1613")), x, top + cap + r * px * 1.02, tr, PE.clamp((v + 1) / 4.0), 1 + 1e-4, (1 - ew) * .3 * cap)
                    x += _glifo(w + " ", px, fu, tr)[3]
                    q += 1
            if p.it:
                con = papel.copy()
                p.dibuja(con, 0)
                gt = cv2.convertScaleAbs(_papel(W, H, 23), alpha=9)     # la tinta deja ver un poco de fibra
                con = cv2.add(con, cv2.merge([gt] * 3))
    frame[:] = cv2.add(cv2.multiply(con, k3, scale=1 / 255.0), cv2.multiply(tierra, 255 - k3, scale=1 / 255.0))


# ----------------------------------------------------------------------------- escena: barrido por objeto
def _fondo_liso(W, H, color):
    key = ("liso", W, H, color)
    if key not in _PZ:
        c = np.float32(PE.hex2bgr(color))
        claro = c.sum() > 380
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx / W - .5) ** 2 + (yy / H - .45) ** 2)[..., None]
        B = c * (1 - (.09 if claro else 0) * d ** 1.6) + (0 if claro else 20) * np.maximum(0, 1 - 1.5 * d) + _papel(W, H, 7)[..., None] * (1.6 if claro else 1.0)
        _PZ[key] = np.clip(B, 0, 255).astype(np.uint8)
    return _PZ[key]


def te_barrido(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seguro(W, H)
    claro = s.get("fondo", "#f3eee5")
    f = _fondo_liso(W, H, claro).copy()
    es_claro = sum(PE.hex2bgr(claro)) > 380
    tinta = s.get("tinta", "#121114" if es_claro else "#ffffff")
    v = PE.fmt(W, H) != "h"
    empuja = s.get("modo", "descubre") == "empuja"
    queda = s.get("queda", True)                              # el recorte se detiene junto a la frase (false = cruza y sale)
    dur = float(max(2, s.get("dur", 54)))
    # ---- composición final: frase y recorte se reparten el área segura
    fu = s.get("fuente", "serif")
    tr = s.get("tracking", -0.045 if fu in ("sans", "negrita", "media") else -0.02)
    if v:
        cw, ch = int((x1 - x0) * s.get("ancho", .92)), int(H * s.get("alto_rec", .37))
        piso_ = PE.area_segura(W, H, False)[3] * H - .03 * u if PE.fmt(W, H) == "v" else y1
        zona = (x0, y0, x1, piso_ - ch - .07 * u) if (queda and not empuja) else (x0, y0, x1, y1)
    else:
        cw, ch = int(W * s.get("ancho", .4)), int(H * s.get("alto_rec", .78))
        piso_ = y1
        zona = (x0, y0, x1 - cw - .05 * u, y1) if (queda and not empuja) else (x0, y0, x1, y1)
    lineas = [l.strip() for l in s["texto"].split("|") if l.strip()] or [" "]
    pxm = s.get("alto", .2) * u
    if len(lineas) == 1:
        lineas = _renglones(lineas[0], pxm, fu, tr, zona[2] - zona[0], (zona[3] - zona[1]) * .92)[0]
    px = min(_cabe(l, pxm, fu, tr, zona[2] - zona[0]) for l in lineas)
    px = min(px, (zona[3] - zona[1]) / (1.04 * (len(lineas) - 1) + .74))
    cap, paso = _cap(px, fu), px * 1.04
    ht = cap + paso * (len(lineas) - 1)
    top = max(zona[1], (zona[1] + zona[3]) / 2.0 - ht / 2.0)
    if v and queda and not empuja:
        top = max(zona[1], zona[3] - ht)
    izq = queda and not empuja and not v
    pt = _Pila(W, H)
    # ---- recorrido del recorte
    ini, bar = s.get("inicio", 4), float(max(1, s.get("barre", 22)))
    e0 = PE.EASE["inout"](.24)                                 # arranca ya con velocidad: nada de cuadros vacíos esperando
    pos = lambda q: 0.0 if q <= 0 else (PE.EASE["inout"](.24 + .76 * PE.clamp(q)) - e0) / (1 - e0)
    p, p_ = pos((i - ini) / bar), pos((i - ini - 1) / bar)
    if v:
        a, b = -ch * .62, (piso_ - ch / 2.0 if queda and not empuja else (H * .5 if queda else H + ch * .62))
        cx, cy = W / 2.0, a + (b - a) * p
        vel = abs((b - a) * (p - p_))
    else:
        a, b = -cw * .62, (x1 - cw / 2.0 if queda and not empuja else (W * .5 if queda else W + cw * .62))
        cx, cy = a + (b - a) * p, H * .5
        vel = abs((b - a) * (p - p_))
    # ---- la frase
    for r, l in enumerate(lineas):
        g_ = _glifo(l, px, fu, tr)
        x = zona[0] - g_[1] if izq else (zona[0] + zona[2]) / 2.0 - g_[3] / 2.0
        dx = dy = 0.0
        if empuja:                                            # el recorte la va sacando del cuadro
            if v:
                dy = 2.7 * max(0.0, cy + ch / 2.0 + .04 * u - top)      # sale despedida: siempre por delante del recorte
            else:
                dx = 2.5 * max(0.0, cx + cw / 2.0 + .04 * u - (W / 2.0 - max(_glifo(z, px, fu, tr)[3] for z in lineas) / 2.0))
        else:                                                 # se asienta un poco en cuanto queda al descubierto
            llega = PE.clamp((i - ini - bar * (.42 + .1 * r)) / 12.0)
            dx, dy = (0.0, -(1 - PE.EASE["out"](llega)) * .05 * u) if v else (-(1 - PE.EASE["out"](llega)) * .06 * u, 0.0)
        _pluma(pt, l, px, fu, PE.hex2bgr(tinta), x + dx, top + cap + r * paso + dy, tr, 1.0, 1 + 1e-4)
    t = f.copy()
    pt.dibuja(t, 0)
    if empuja:
        f = t
    elif v:
        c = int(np.clip(cy, 0, H)); f[:c] = t[:c]             # solo se ve lo que el recorte ya pasó
    else:
        c = int(np.clip(cx, 0, W)); f[:, :c] = t[:, :c]
    # ---- el recorte: esquinas redondas, sombra, giro según velocidad y desenfoque de movimiento
    src = R.source(s["src"]).frame(s.get("in", 0) + i / float(R.fps))
    kx = max(cw / src.shape[1], ch / src.shape[0]) * (1.16 - .1 * i / dur)
    M = np.float32([[kx, 0, cw / 2.0 - kx * src.shape[1] / 2], [0, kx, ch / 2.0 - kx * src.shape[0] / 2]])
    rec = cv2.warpAffine(src, M, (cw, ch), flags=cv2.INTER_LINEAR if kx > .6 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    key = ("masc", cw, ch, int(.03 * u))
    if key not in _PZ:
        _PZ[key] = (np.clip(.5 - _sdf_caja(cw, ch, s.get("radio", .010) * u, 2), 0, 1) * 255).astype(np.uint8)
    al = _PZ[key]
    n = 1 + int(min(6, vel / (.012 * u)))
    if n > 1:                                                 # estela corta en la dirección del viaje
        L = int(vel * .5)
        kn = np.ones((1, max(3, L)), np.float32) / max(3, L) if not v else np.ones((max(3, L), 1), np.float32) / max(3, L)
        pad = L // 2 + 2
        rb = cv2.copyMakeBorder(rec, 0 if not v else pad, 0 if not v else pad, 0 if v else pad, 0 if v else pad, cv2.BORDER_REPLICATE)
        ab = cv2.copyMakeBorder(al, 0 if not v else pad, 0 if not v else pad, 0 if v else pad, 0 if v else pad, cv2.BORDER_CONSTANT)
        rec, al = cv2.filter2D(rb, -1, kn), cv2.filter2D(ab, -1, kn)
    giro = PE.clamp(vel / (.09 * u)) * (2.2 if not v else -1.6) + (s.get("giro", 0.0))
    pr = _Pila(W, H)
    pr.pon(al, rec, cx, cy, 1.0, 1 + 1e-4, -giro)
    pr.dibuja(f, .34 if es_claro else .7, 0, None, .045, .022)
    return f


def _trama(f, k):
    """1 donde la toma es lisa; baja hasta 1-k donde hay detalle fino (gotas en el vidrio, reja, follaje, humo)."""
    H, W = f.shape[:2]
    gr = cv2.cvtColor(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    d = np.abs(gr - cv2.GaussianBlur(gr, (0, 0), .006 * min(W, H) / 2))
    d = np.clip(cv2.GaussianBlur(d, (0, 0), .8) / max(6.0, 1.6 * float(np.percentile(d, 92))), 0, 1)
    return cv2.resize(1 - k * d, (W, H), interpolation=cv2.INTER_LINEAR)


def _con_salida(fn):
    """`fade_out`: N → el gráfico se funde con el plano en sus últimos N cuadros. `integra`: 0–1 → queda del otro lado del detalle."""
    def dib(frame, g, lf, W, H, seed, R):
        fo, ig = g.get("fade_out", 0), g.get("integra", 0)
        k = PE.clamp((g.get("dur", 24) - lf) / float(fo + 1)) if fo else 1.0
        if k >= 1 and not ig:
            return fn(frame, g, lf, W, H, seed, R)
        antes = frame.copy()
        fn(frame, g, lf, W, H, seed, R)
        if ig:
            m = _trama(antes, ig)[..., None]
            frame[:] = np.clip(antes + (frame.astype(np.float32) - antes) * m + .5, 0, 255).astype(np.uint8)
        if k < 1:
            frame[:] = cv2.addWeighted(frame, k, antes, 1 - k, 0)
    return dib


SHOTS = {"te_barrido": te_barrido}
GFX = {n: _con_salida(f) for n, f in {
    "te_hueca": te_hueca, "te_detras": te_detras, "te_orbita": te_orbita, "te_rellena": te_rellena, "te_cruza": te_cruza,
    "te_escalera": te_escalera, "te_lista": te_lista, "te_enumera": te_enumera, "te_tachado": te_tachado, "te_apagado": te_tachado, "te_descifra": te_descifra,
    "te_recortes": te_recortes, "te_fichas": te_fichas, "te_remate": te_remate, "te_cielo": te_cielo}.items()}
TRANS = {}
POST = {}
