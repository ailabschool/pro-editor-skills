"""hd_hud_diagramas: datos sobre la imagen (skill general `hud-y-diagramas-sobre-la-toma`).

Técnicas para poner una capa de lectura encima de una toma filmada con acción. Trazo de 1.5 a 2 px a 1080, letra chica sin placas y un
solo color de acento. Tamaños en fracción del lado corto: 16:9, 9:16 y 1:1.

GFX   hd_vigilancia  cajas que siguen algo de la toma, con guías a la orilla, coordenadas, nombre, dato y estela
      hd_rastreo     puntos de la imagen unidos por líneas, con coordenadas, y recortes en negativo que se corren
      hd_diagrama    líneas, arcos, zonas, cotas y textos que se trazan en orden (o las figuras de siempre: circulo, ejes, triangulo…)
      hd_neon        marco, subrayado, flecha, círculo, tache, corona o palabra a mano, con un lápiz de luz que hierve
      hd_cintillo    renglón de dato: línea que se abre, fuente en chico y cifra que cuenta
      hd_testigo     segundo video en un recuadro que se abre desde una línea
      hd_frase       frase chica en el hueco de la toma, palabra por palabra; *palabra* va en cursiva
SHOT  hd_titulares   ráfaga de titulares propios en papel de periódico, con una pregunta quieta abajo
POST  hd_tono        prepara la toma: baja un solo color (verde, azul, rojo), la luz o el foco para que el dato se lea
      hd_umbral      pasa el plano a blanco y negro esmerilado para que el neón resalte ("trama": grano, lineas, puntos, plana)

Seguir algo: "pistas": [{"claves": [[segundo de la toma, cx, cy, ancho, alto], …]}] en fracción de la toma (la cámara del plano ya va
descontada), o "puntos": [[x, y], …] con "sigue": true, o "auto": N (esquinas detectadas y seguidas por flujo óptico).
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
_fd = lambda *p: os.path.join(FD, *p)
F = {"sans": "Inter-Black", "negrita": "Inter-Bold", "media": "Inter-Medium", "mono": _fd("gt", "IBMPlexMono-Medium.ttf"),
     "serif": _fd("PTSerif-Bold.ttf"), "math": _fd("fa", "EBGaramond-var.ttf"), "cursiva": _fd("InstrumentSerif-Italic.ttf"),
     "mano": _fd("CoveredByYourGrace.ttf"), "marcador": _fd("PermanentMarker-Regular.ttf"), "cabeza": _fd("pv", "AlfaSlabOne-Regular.ttf"),
     "bodoni": _fd("BodoniModa-var.ttf"), "condensada": _fd("ce", "Anton-Regular.ttf")}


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


_c, _GL, _PZ = {}, _Tope(96), _Tope(320)


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _col(g, k="color", d="#ffffff"):
    return PE.hex2bgr(g.get(k, d))


def _area(W, H, texto=True):
    return [a * b for a, b in zip(PE.area_segura(W, H, texto), (W, H, W, H))]


# ----------------------------------------------------------------------------- tipografía medida por su tinta y capas
def _glifo(t, px, fuente="media", tr=-0.02):
    """(alfa recortada a la tinta, x respecto a la pluma, y respecto a la línea base, avance)."""
    px = max(6, int(round(px)))
    key = (t, px, fuente, tr)
    if key not in _GL:
        fp = F.get(fuente, fuente)
        f = PE.font(fp, px)
        av = sum(f.getlength(ch) + tr * px for ch in t)
        a = PE.text_rgba(t, px, fp, "#ffffff", tr)[..., 3] if t.strip() else np.zeros((2, 2), np.uint8)
        PE._text_cache.pop((t, px, fp, "#ffffff", tr, 0.0, 0.0, None), None)           # aquí ya queda recortado
        x, y, w, h = cv2.boundingRect(a)
        _GL[key] = (a[y:y + h, x:x + w].copy(), x - 4, y - 4 - f.getmetrics()[0], av) if w else (np.zeros((1, 1), np.uint8), 0, 0, av)
    return _GL[key]


def _cap(px, fuente="media"):
    return _glifo("H", px, fuente, 0)[0].shape[0]


def _cabe(t, px, fuente, tr, maxw):
    q = 100.0 if px > 130 else px                             # los cuerpos grandes se miden en chico: rápido y proporcional
    z = px / float(max(6, int(round(q))))
    return px * min(1.0, .997 * maxw / max(1.0, _glifo(t, q, fuente, tr)[0].shape[1] * z))


def _mete(frame, a, col, x0, y0, al=1.0):
    """Pega una alfa (y color o textura) con la esquina en (x0, y0), en px enteros."""
    H, W = frame.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
    if xb <= xa or yb <= ya or al <= 0:
        return
    k = (a[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) * (al / 255.0))[..., None]
    c = col[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) if isinstance(col, np.ndarray) and col.ndim == 3 else np.array(col, np.float32)
    r = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = np.clip(r + (c - r) * k + .5, 0, 255).astype(np.uint8)


def _escribe(frame, t, px, fuente, col, x, base, tr=-0.02, al=1.0, ancla="l"):
    a, ox, oy, av = _glifo(t, px, fuente, tr)
    x = x if ancla == "l" else (x - av / 2.0 if ancla == "c" else x - av)
    if t.strip():
        _mete(frame, a, col, x + ox, base + oy, al)
    return av


def _caja(w, h, rad):
    """Alfa de un rectángulo de esquinas redondas, con borde suave."""
    w, h = max(2, int(w)), max(2, int(h))
    key = ("caja", w, h, round(rad, 1))
    if key not in _PZ:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        qx, qy = np.abs(xx + .5 - w / 2) - (w / 2 - rad), np.abs(yy + .5 - h / 2) - (h / 2 - rad)
        d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - rad
        _PZ[key] = (np.clip(.5 - d, 0, 1) * 255).astype(np.uint8)
    return _PZ[key]


class _Lienzo:
    """Capa de líneas finas: se dibujan en una sola máscara (valor = opacidad) y se pegan con una sombra común."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.m = np.zeros((H, W), np.uint8)

    def linea(self, a, b, g=2, al=1.0):
        p = lambda q: (int(round(q[0] * 8)), int(round(q[1] * 8)))
        cv2.line(self.m, p(a), p(b), int(255 * al), max(1, int(round(g))), cv2.LINE_AA, 3)

    def poli(self, pts, g=2, al=1.0, cierra=False):
        if len(pts) > 1:
            cv2.polylines(self.m, [np.int32(np.round(np.asarray(pts, np.float64) * 8))], cierra, int(255 * al), max(1, int(round(g))), cv2.LINE_AA, 3)

    def punteada(self, a, b, paso, g=2, al=1.0, lleno=.5):
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.hypot(*(b - a)))
        for q in range(int(L / paso) + 1):
            s, e = q * paso, min(L, (q + lleno) * paso)
            if e > s:
                self.linea(a + (b - a) * s / L, a + (b - a) * e / L, g, al)

    def punto(self, c, r, al=1.0, g=-1):
        cv2.circle(self.m, (int(round(c[0] * 8)), int(round(c[1] * 8))), max(8, int(round(r * 8))), int(255 * al), g if g < 0 else max(1, int(round(g))), cv2.LINE_AA, 3)

    def esquinas(self, x0, y0, x1, y1, L, g=2, al=1.0):
        for cx, cy, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            self.poli([(cx + sx * L, cy), (cx, cy), (cx, cy + sy * L)], g, al)

    def pega(self, f, col, sombra=.5, halo=0.0):
        W, H = self.W, self.H
        u = PE.corto(W, H)
        if sombra > 0 or halo > 0:
            q = cv2.GaussianBlur(cv2.resize(self.m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.8, .006 * u / 4))
            q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
            if sombra > 0:
                b = 255 - cv2.convertScaleAbs(q, alpha=sombra * 1.8)
                f[:] = cv2.multiply(f, cv2.merge([b, b, b]), scale=1 / 255.0)
            if halo > 0:
                f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(q, alpha=halo * c / 255.0) for c in col]))
        c3 = np.empty_like(f); c3[:] = col
        m3 = cv2.merge([self.m] * 3)
        f[:] = cv2.add(cv2.multiply(c3, m3, scale=1 / 255.0), cv2.multiply(f, 255 - m3, scale=1 / 255.0))


# ----------------------------------------------------------------------------- base de dibujo
_m = {}


def _memo(key, fn, tope=300):
    if key not in _m:
        if len(_m) > tope:
            _m.clear()
        _m[key] = fn()
    return _m[key]


def _bgr(c):
    return PE.hex2bgr(c) if isinstance(c, str) else tuple(int(x) for x in c)


def _mezcla(a, b, m):
    """m uint8 (H, W): 255 = b."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(b, m3, scale=1 / 255.0), cv2.multiply(a, 255 - m3, scale=1 / 255.0))


def _pinta(f, lay, col, a=1.0, brillo=.35, u=1080):
    """Tinta una capa uint8 sobre f y le deja un respiro de luz alrededor, muy corto."""
    if a <= 0:
        return
    l = cv2.convertScaleAbs(lay, alpha=a) if a < 1 else lay
    H, W = f.shape[:2]
    if brillo > 0:
        g = cv2.resize(cv2.GaussianBlur(cv2.resize(l, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.6, .006 * u / 4)), (W, H), interpolation=cv2.INTER_LINEAR)
        f[:] = cv2.add(f, cv2.merge([cv2.convertScaleAbs(g, alpha=brillo * c / 255.0) for c in _bgr(col)]))
    z = np.empty_like(f); z[:] = _bgr(col)
    f[:] = _mezcla(f, z, l)


def _i(p):
    return int(round(p[0] * 16)), int(round(p[1] * 16))


def _raya(lay, a, b, g, v=255):
    cv2.line(lay, _i(a), _i(b), int(v), g, cv2.LINE_AA, 4)


def _guiones(lay, a, b, g, v, paso):
    a, b = np.float32(a), np.float32(b)
    n = max(1, int(np.hypot(*(b - a)) / paso))
    for q in range(n):
        _raya(lay, a + (b - a) * q / n, a + (b - a) * (q + .5) / n, g, v)


def _dato(f, t, x, y, alto, col, an="l", a=1.0, fuente="mono", sombra=.6):
    """Dato chico sin placa: (x, y) = centro vertical del renglón."""
    _frase(f, t, 99, f.shape[1], f.shape[0], x, y, alto, _ft(fuente), col, 9e9, an, 0, None, 1, None, 0, 1, sombra, a)


# ----------------------------------------------------------------------------- letra chica, palabra por palabra
LETRAS = {"bodoni": "BodoniModa-var.ttf", "cursiva": "InstrumentSerif-Italic.ttf", "serif": "InstrumentSerif-Regular.ttf", "lectura": "PTSerif-Regular.ttf", "lectura_negra": "PTSerif-Bold.ttf",
          "maquina": "eg/CourierPrime-Bold.ttf", "mano": "PermanentMarker-Regular.ttf"}
LETRAS_KIT = {"mono": "Inter-Medium", "sans": "Inter-Medium", "sans_regular": "Inter-Regular", "sans_negrita": "Inter-SemiBold"}


def _ft(v, d="sans"):
    """Nombre corto → fuente: "sans", "cursiva", "serif", "bodoni", "lectura", "maquina"… También acepta un peso del motor o la ruta de un .ttf."""
    v = v or d
    return os.path.join(FD, LETRAS[v]) if v in LETRAS else LETRAS_KIT.get(v, v)


def _capw(w, px):
    """Altura de la mayúscula y línea base dentro de PE.text_rgba, en px."""
    def hace():
        b = PE.font(w, int(px)).getbbox("H")
        return b[3] - b[1], b[3]
    return _memo(("cap", w, int(px)), hace, 400)


def _px_cap(w, alto):
    return max(8, alto * 200.0 / max(1, _capw(w, 200)[0]))


def _anc(t, px, w, tr=0.0):
    f = PE.font(w, int(round(px)))
    return f.getlength(t) + tr * px * max(0, len(t) - 1)


def _pal(t, px, w, tr=0.0):
    """Máscara uint8 de una palabra: (máscara, margen, y de la línea base)."""
    def hace():
        return PE.text_rgba(str(t), int(round(px)), w, "#ffffff", tr)[..., 3]
    m = _memo(("pal", str(t), int(round(px)), w, tr), hace, 400)
    return m, 4, 4 + _capw(w, int(round(px)))[1]


def _pon8(im, x, y, m8, col, a=1.0):
    """Pega un color plano con máscara uint8 en (x, y)."""
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = m8[y0 - y:y1 - y, x0 - x:x1 - x]
    m = cv2.convertScaleAbs(m, alpha=a) if a < 1 else m
    z = im[y0:y1, x0:x1]
    c = np.empty_like(z); c[:] = _bgr(col)
    im[y0:y1, x0:x1] = _mezcla(z, c, m)


def _apaga8(im, x, y, m8, a=1.0):
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = 255 - cv2.convertScaleAbs(m8[y0 - y:y1 - y, x0 - x:x1 - x], alpha=a)
    im[y0:y1, x0:x1] = cv2.multiply(im[y0:y1, x0:x1], cv2.merge([m, m, m]), scale=1 / 255.0)


def _halo8(clave, m8, sig):
    """Copia muy difusa de una máscara: sirve de sombra para leer sobre la toma sin poner caja."""
    p = int(sig * 2.6)

    def hace():
        g = cv2.copyMakeBorder(m8, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
        q = max(1, int(sig / 3))
        z = cv2.GaussianBlur(cv2.resize(g, (max(1, g.shape[1] // q), max(1, g.shape[0] // q)), interpolation=cv2.INTER_AREA), (0, 0), sig / q)
        z = cv2.convertScaleAbs(z, alpha=min(3.0, 255.0 / max(1, int(z.max()))))
        return cv2.resize(z, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR)
    return _memo(("h8",) + clave + (int(sig),), hace, 400), p


def _maqueta(t, px, w, maxw, tr, wc=None, kc=1.0):
    """Renglones parejos. «|» fuerza renglón y *palabra* pide la fuente de énfasis. → [[(texto, x, fuente, px), …], …], anchos."""
    esp, out = PE.font(w, int(round(px))).getlength(" ") + tr * px, []
    for r in str(t).split("|"):
        ps, enf = [], False
        for p in r.split():                                   # *una* o *varias palabras* en la fuente de énfasis
            enf = enf or (p[:1] == "*" and len(p) > 1)
            cie = enf and p[1 if p[:1] == "*" else 0:].rstrip(".,;:!?…»)")[-1:] == "*"
            ps.append((p.replace("*", ""), wc if enf and wc else w, px * kc if enf and wc else px))
            enf = enf and not cie
        an = lambda p: _anc(p[0], p[2], p[1], tr)
        tot = sum(an(p) for p in ps) + esp * max(0, len(ps) - 1)
        n = max(1, int(math.ceil(tot / max(1.0, maxw))))
        obj, l, x = tot / n, [], 0.0
        for p in ps:
            a = an(p)
            if l and (x + a > maxw or (n > 1 and x + a * .5 > obj * 1.06)):
                out.append(l); l, x = [], 0.0
            l.append((p[0], x, p[1], p[2])); x += a + esp
        out.append(l)
    return out, [l[-1][1] + _anc(l[-1][0], l[-1][3], l[-1][2], tr) if l else 0 for l in out]


def _frase(f, t, lf, W, H, x, y, alto, w, col, maxw, an="l", tr=-.012, wc=None, kc=1.24, tiempos=None, cada=3, entra=3, sombra=.55, a=1.0, lh=1.62):
    """Frase chica en el hueco de la toma, palabra por palabra. (x, y) = ancla y centro del bloque en px; alto = altura de la mayúscula en px."""
    px = _px_cap(w, alto)
    ls, anc = _maqueta(t, px, w, maxw, tr, wc, kc)
    n, y0 = 0, y - (len(ls) - 1) * alto * lh / 2.0 + alto / 2.0
    for r, l in enumerate(ls):
        xb, yb = x - {"l": 0, "c": anc[r] / 2.0, "r": anc[r]}[an], y0 + r * alto * lh
        for p, dx, wf, pf in l:
            t0 = tiempos[min(n, len(tiempos) - 1)] if tiempos else n * cada
            n += 1
            q = PE.clamp((lf - t0 + 1) / float(max(1, entra))) * a
            if q <= 0:
                continue
            m, pad, base = _pal(p, pf, wf, tr)
            if sombra > 0:
                h8, mg = _halo8(("fr", p, int(pf), wf, tr), m, alto * .62)
                _apaga8(f, xb + dx - pad - mg, yb - base - mg, h8, sombra * q)
            _pon8(f, xb + dx - pad, yb - base, m, col, q)
    return len(ls) * alto * lh


def hd_frase(f, g, lf, W, H, seed, R):
    """GFX: frase corta en el hueco de la toma. *palabra* pasa a cursiva; «|» corta renglón."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    if g.get("franja"):                                       # suelo claro: la franja del texto baja de luz, sin caja
        y_ = g.get("y", .5 if not v else .68)
        _apaga8(f, 0, 0, _memo(("frj", W, H, y_), lambda: np.repeat((np.exp(-((np.arange(H, dtype=np.float32) / H - y_) * H / (.13 * u)) ** 4) * 255).astype(np.uint8)[:, None], W, 1)), g["franja"])
    al, sale = g.get("alto", .034 if not v else .043) * u, g.get("sale", 0)
    a = PE.clamp((g.get("dur", 10 ** 6) - lf) / float(sale)) if sale else 1.0
    _frase(f, g.get("texto", ""), lf, W, H, g.get("x", .07 if not v else .5) * W, g.get("y", .5 if not v else .68) * H, al, _ft(g.get("fuente"), "sans"), g.get("color", "#f3ecdf"),
           g.get("ancho", .40 if not v else .82) * W, g.get("an", "l" if not v else "c"), g.get("tr", -.012), _ft(g.get("fuente_clave"), "cursiva"), g.get("escala_clave", 1.24),
           g.get("tiempos"), g.get("cada", 3), g.get("entra", 3), g.get("sombra", .55), a, g.get("interlinea", 1.62))


# ----------------------------------------------------------------------------- puntos que siguen la imagen
def _puntos(frame, g, W, H, seed, lf=0, margen=.1):
    fijos = g.get("puntos")
    if fijos and not g.get("sigue"):
        return [(p[0] * W, p[1] * H) for p in fijos]
    key = ("pts", seed, id(g))
    gr = cv2.cvtColor(cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    st = _c.get(key)
    if st and st[0] == lf:
        return list(st[2])
    if st and st[0] == lf - 1 and st[2]:                      # flujo óptico desde el cuadro anterior
        a = np.float32([[x / 4, y / 4] for x, y in st[2]]).reshape(-1, 1, 2)
        b, ok, err = cv2.calcOpticalFlowPyrLK(st[1], gr, a, None, winSize=(25, 25), maxLevel=3)
        d = (b - a).reshape(-1, 2)
        ok = ok.reshape(-1).astype(bool) & (np.hypot(d[:, 0], d[:, 1]) < .04 * min(W, H) / 4 + 2)
        med = np.median(d[ok], 0) if ok.any() else np.zeros(2)
        pts = [(x + 4 * float(v[0]), y + 4 * float(v[1])) for (x, y), v in zip(st[2], [dd * .8 + med * .2 if o else med for dd, o in zip(d, ok)])]
    elif fijos:
        pts = [(p[0] * W, p[1] * H) for p in fijos]
    else:
        n = max(1, int(g.get("auto", 5)))
        x0, y0, x1, y1 = PE.area_segura(W, H)
        m = np.zeros_like(gr)
        m[int((y0 + margen) * H / 4):int((y1 - margen * .8) * H / 4), int((x0 + .02) * W / 4):int((x1 - .06) * W / 4)] = 255
        c = cv2.goodFeaturesToTrack(cv2.GaussianBlur(gr, (0, 0), 2), n, .01, min(W, H) / 4 * g.get("separa", .2), mask=m)
        pts = [(float(p[0][0]) * 4, float(p[0][1]) * 4) for p in c] if c is not None else []
    _c[key] = (lf, gr, pts, st[3] if st and st[0] == lf - 1 and st[2] else lf)
    return list(pts)


# ----------------------------------------------------------------------------- grabado y neón dibujado a mano
def hd_umbral(frame, p, i, s, R):
    """Umbral con trama: sombras a tinta plena, luces a papel y los medios resueltos con línea de buril (o punto)."""
    H, W = frame.shape[:2]
    u = PE.corto(W, H)
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    q = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    q = cv2.createCLAHE(2.2, (6, 6)).apply(q)
    q = cv2.bilateralFilter(q, 7, 28, 5)
    l = cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    um = p.get("umbral", .32)
    t = np.clip((l - um * .62) / (.98 - um * .62), 0, 1) ** p.get("gamma", .8)
    trama = p.get("trama", "grano")
    paso = p.get("paso", .0085) * u
    key = ("rej", W, H, paso)
    if key not in _PZ:
        _PZ[key] = np.mgrid[0:H, 0:W].astype(np.float32)
    yy, xx = _PZ[key]
    if trama == "plana":
        k = np.clip((t - .3) * 14 + .5, 0, 1)
    elif trama == "grano":                                    # luces de vidrio esmerilado: puntos sueltos que cambian cada 2 cuadros
        n = _rng("gr", i // 2).rand(int(H / (.0022 * u)) + 1, int(W / (.0022 * u)) + 1).astype(np.float32)
        k = np.clip((t * 1.25 - .10 - cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR) * .80) * 3.2 + .28, 0, 1)
    else:
        rel = cv2.GaussianBlur(cv2.resize(q, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .014 * u / 4)
        rel = cv2.resize(rel, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        if trama == "puntos":
            a = (xx + yy) / 1.414 / paso; b = (xx - yy) / 1.414 / paso
            onda = .5 + .25 * (np.cos(a * 2 * math.pi) + np.cos(b * 2 * math.pi))
        else:                                                 # la línea se dobla con el volumen, como en un billete
            f = (yy + xx * .16) / paso + rel * 7.0
            onda = np.abs((f % 1.0) * 2 - 1)
        k = np.clip((t * 1.12 - .06 - onda * .92) * paso * .55 + .5, 0, 1)
        k = np.where(t > .9, np.maximum(k, (t - .9) * 10), k)
    bor = cv2.adaptiveThreshold(cv2.GaussianBlur(q, (0, 0), 1.0), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 25, p.get("sesgo", 6) + 3)
    bor = cv2.resize(cv2.GaussianBlur(bor, (0, 0), .7), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    k = k * np.clip(bor * 1.3 - .15, 0, 1)
    vi = p.get("vineta", .55)
    d = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2
    k = k * (1 - vi * np.clip(d - .12, 0, 1)) * p.get("luz", 1.0)
    a, b = np.array(PE.hex2bgr(p.get("tinta", "#0d0c0e")), np.float32), np.array(PE.hex2bgr(p.get("papel", "#e2d8c4")), np.float32)
    return (a + (b - a) * k[..., None]).astype(np.uint8)


def _ruido_suave(r, n, nudos):
    """n valores suaves entre −1 y 1 (interpolados entre unos pocos nudos)."""
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, nudos), r.uniform(-1, 1, nudos))


def hd_neon(frame, g, lf, W, H, seed, R):
    u = PE.corto(W, H)
    col = np.array(_col(g, "color", "#ffb27a"), np.float32)
    x0, y0, x1, y1 = _area(W, H)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    w, h = g.get("ancho", .5) * min(W, (x1 - x0)), g.get("alto", .34) * u
    forma = g.get("forma", "marco")
    if forma in ("marco", "subrayado", "circulo", "flecha", "tache", "corona"):      # prohibido marcar con rayas; queda la palabra a mano
        return
    paso = lf // max(1, g.get("hierve", 3))                   # la línea cambia un poco cada 3 cuadros
    r, rf = _rng("neo", seed, forma, paso), _rng("neof", seed, forma)
    e = PE.EASE["inout"](PE.clamp((lf + 1) / float(max(1, g.get("traza", 12)))))
    gro = max(2.0, g.get("grosor", .0048) * u)
    lay = np.zeros((H, W), np.uint8)
    puntas = []

    def trazo(pts, t0=0.0, t1=1.0, k=1.0):
        """Pincel: presión que entra y sale, grosor vivo y punta redonda. (t0, t1): tramo del tiempo total que ocupa."""
        ee = PE.clamp((e - t0) / max(1e-3, t1 - t0))
        if ee <= 0:
            return
        pts = np.asarray(pts, float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        n = max(12, int(d[-1] / (.011 * u)))
        s = np.linspace(0, 1, n)
        q = np.stack([np.interp(s * d[-1], d, pts[:, 0]), np.interp(s * d[-1], d, pts[:, 1])], 1)
        nd = max(4, int(d[-1] / (.09 * u)))
        q += np.stack([_ruido_suave(r, n, nd), _ruido_suave(r, n, nd)], 1) * .0042 * u
        pres = (.5 + .5 * np.clip(np.minimum(s * 7, (1 - s) * 5), 0, 1) ** .7) * (1 + .2 * _ruido_suave(rf, n, nd + 3) + .1 * _ruido_suave(r, n, nd * 2))
        m = max(2, int(round(n * ee)))
        for j in range(m - 1):
            cv2.line(lay, tuple(int(v) for v in np.round(q[j] * 8)), tuple(int(v) for v in np.round(q[j + 1] * 8)), 255, max(1, int(round(gro * k * pres[j]))), cv2.LINE_AA, 3)
        if ee < 1:
            puntas.append(q[m - 1])
    lin = lambda a, b, n=30: np.linspace(a, b, n)
    if forma == "marco":                                      # cuatro lados que se pasan en las esquinas, como a mano
        o = .022 * u
        c = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        c = [(a + rf.uniform(-.4, .4) * o, b + rf.uniform(-.4, .4) * o) for a, b in c]
        for q in range(4):
            a, b = np.array(c[q]), np.array(c[(q + 1) % 4])
            d = (b - a) / max(1.0, np.hypot(*(b - a)))
            t = np.linspace(0, 1, 40)[:, None]
            arco = np.sin(t * math.pi) * np.array([d[1], -d[0]]) * rf.uniform(-.012, .012) * u
            trazo((a - d * o) + (b - a + d * o * rf.uniform(1.4, 2.6)) * t + arco, q * .25, q * .25 + .25)
    elif forma == "subrayado":
        t = np.linspace(0, 1, 60)
        trazo(np.stack([cx - w / 2 + t * w, cy - np.sin(t * math.pi) * .016 * u], 1), 0, .6, 1.15)
        trazo(np.stack([cx + w * .42 - t * w * .78, cy + .038 * u - np.sin(t * math.pi) * .01 * u], 1), .62, 1, .8)
    elif forma == "circulo":
        a = np.linspace(-2.2, 2 * math.pi - 1.55, 120)
        z = np.linspace(0, 1, 120)
        trazo(np.stack([cx + np.cos(a) * w / 2 * (1.03 - z * .07), cy + np.sin(a) * h / 2 * (1.05 - z * .1)], 1))
    elif forma == "flecha":                                   # curva con lazo de muñeca y punta de dos golpes
        t = np.linspace(0, 1, 60)
        p = np.stack([cx + (-w / 2 + t * w) * (-1 if g.get("espejo") else 1), cy + h * .3 - np.sin(t * math.pi * .78) * h * .75], 1)
        trazo(p, 0, .72)
        d = p[-1] - p[-6]
        a = math.atan2(d[1], d[0])
        for q, (da, L_) in enumerate(((2.55, .085), (-2.5, .08))):
            f = p[-1] + np.array([math.cos(a + da), math.sin(a + da)]) * L_ * u
            trazo(lin(f, p[-1] + d * .02), .74 + q * .13, .86 + q * .13)
    elif forma == "tache":
        trazo(lin((cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)), 0, .48, 1.2)
        trazo(lin((cx + w / 2, cy - h / 2), (cx - w / 2, cy + h / 2)), .52, 1, 1.2)
    elif forma == "corona":
        p = [(-.5, .5), (-.56, -.3), (-.24, .1), (0, -.55), (.24, .1), (.56, -.3), (.5, .5)]
        p = [(cx + a * w, cy + b * h) for a, b in p]
        trazo(np.concatenate([lin(p[q], p[q + 1], 14) for q in range(6)]), 0, .8)
        trazo(lin((cx - w * .5, cy + h * .52), (cx + w * .52, cy + h * .5)), .8, 1)
    else:                                                     # palabra a mano: se escribe letra por letra
        t = g.get("texto", "aquí")
        fu = g.get("fuente", "mano")
        px = _cabe(t, h * 1.35, fu, .01, w * 1.04)
        ps = [_glifo(z, px, fu, .01) for z in t.split() or ["·"]]       # espacio corto entre palabras: se lee como un solo gesto
        esp = int(px * .2)
        arr, aba = max(-z[2] for z in ps), max(z[2] + z[0].shape[0] for z in ps)
        a = np.zeros((arr + aba, sum(z[0].shape[1] for z in ps) + esp * (len(ps) - 1)), np.uint8)
        x = 0
        for z in ps:
            a[arr + z[2]:arr + z[2] + z[0].shape[0], x:x + z[0].shape[1]] = z[0]
            x += z[0].shape[1] + esp
        pad = int(.02 * u)
        a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
        gh, gw = a.shape
        sw = a.max(0)                                         # borde de avance inclinado, con la pendiente de la mano
        yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
        av_ = -.1 * gw + e * gw * 1.25
        if e < 1:
            a = (a * np.clip((av_ - (xx - yy * .25)) / (.03 * u) + .5, 0, 1)).astype(np.uint8)
            puntas.append(np.array([cx - gw / 2 + min(gw - pad, max(pad, av_)), cy + math.sin(lf * 1.9) * gh * .18]))
        dn = lambda: cv2.resize(r.uniform(-1, 1, (4, max(4, int(gw / (.08 * u))))).astype(np.float32), (gw, gh), interpolation=cv2.INTER_CUBIC) * .0032 * u
        a = cv2.remap(a, xx + dn(), yy + dn(), cv2.INTER_LINEAR)
        X, Y = int(cx - gw / 2), int(cy - gh / 2)
        xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + gw), min(H, Y + gh)
        if xb > xa and yb > ya:
            lay[ya:yb, xa:xb] = a[ya - Y:yb - Y, xa - X:xb - X]
        gro = max(gro, px * .05)
        if False:
            t_ = np.linspace(0, 1, 50)
            trazo(np.stack([cx - gw * .46 + t_ * gw * .92, cy + gh * .46 - np.sin(t_ * math.pi) * .012 * u], 1), .8, 1, .9)
    quema = g.get("quema")                                    # cuadro local en que se quema a blanco
    qk = PE.clamp((lf - quema + 1) / 5.0) if quema is not None and lf >= quema else 0.0
    fl = 1 + .05 * _rng("fl", seed, lf // 2).uniform(-1, 1)
    ini = lf - g.get("traza", 12)
    if 0 <= ini < 5:                                          # al cerrarse el trazo el tubo «prende»
        fl *= (1.5, .7, 1.35, .95, 1.15)[ini]
    q4 = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    for p in puntas:
        cv2.circle(q4, (int(p[0] / 4), int(p[1] / 4)), max(2, int(gro / 4)), 255, -1, cv2.LINE_AA)
    k = 1 + 2.2 * qk
    b1 = cv2.GaussianBlur(q4, (0, 0), .009 * u / 4 * k).astype(np.float32) / 255
    b2 = cv2.GaussianBlur(q4, (0, 0), .028 * u / 4 * k).astype(np.float32) / 255
    b3 = cv2.GaussianBlur(q4, (0, 0), .085 * u / 4 * k).astype(np.float32) / 255
    L = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    osc = L(np.clip(b2 * 1.5 + b3 * 2.0, 0, 1)) * g.get("apaga", .7) * (1 - qk)   # primero se apaga lo de alrededor: sobre papel claro el brillo no se ve
    luz = L((b1 * .60 + b2 * .70 + b3 * .55) * g.get("brillo", 1.0) * fl * (1 + 1.6 * qk))
    A = (lay.astype(np.float32) / 255)[..., None]
    nuc = np.clip(cv2.GaussianBlur(lay, (0, 0), max(1.0, gro * .2)).astype(np.float32) / 255 * 2.1 - 1.02, 0, 1)[..., None]
    tubo = col * .8 + 51
    f = frame.astype(np.float32) * (1 - osc)
    f = f + col * luz
    f = f * (1 - A) + (tubo * (1 - nuc) + 255 * nuc) * A * min(1.15, .9 + .1 * fl)
    if qk > 0:                                                # el plano se sobreexpone y termina en blanco
        f = f * (1 + 1.4 * qk) + 255 * PE.EASE["in"](PE.clamp((lf - quema - 1) / 5.0))
    frame[:] = np.clip(f, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- ráfaga de titulares
def _hoja(s, n, k, W, H, R):
    """Una plana de periódico: papel, cabecera, titular y columnas de texto real; se dibuja una vez y se guarda."""
    tit = s["titulares"]
    key = ("hoja", k, n, W, H, tuple(tit), str(s.get("resalta")))
    if key in _PZ:
        return _PZ[key]
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    r = _rng("tit", k, n)
    x0, y0, x1, y1 = _area(W, H)
    papel = np.float32([(168, 194, 208), (160, 186, 201), (174, 199, 211), (152, 178, 194)][r.randint(4)])
    fib = _rng("fibra", n % 3)
    ru = cv2.GaussianBlur(fib.standard_normal((H // 2, W // 2)).astype(np.float32), (0, 0), .9) * 11
    ru += cv2.resize(fib.standard_normal((9, 9)).astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_CUBIC) * 4.5
    ru = cv2.resize(ru, (W, H), interpolation=cv2.INTER_LINEAR)
    f = papel + ru[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dob = W * r.uniform(.3, .7) if not v else H * r.uniform(.35, .65)   # doblez de la plana
    d = ((xx if not v else yy) - dob) / (.05 * u)
    f *= (1 - .1 * np.exp(-np.maximum(0, d) * 1.2) * (d > 0) + .035 * np.exp(-np.maximum(0, -d) * 1.5) * (d <= 0))[..., None]
    tinta = np.zeros((H, W), np.uint8)                        # toda la impresión negra va en una sola plancha
    roja = np.zeros((H, W), np.uint8)

    def imp(capa, t, px, fu, x, base, tr=-0.02, al=1.0):
        a, ox, oy, av = _glifo(t, px, fu, tr)
        X, Y = int(x + ox), int(base + oy)
        xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + a.shape[1]), min(H, Y + a.shape[0])
        if xb > xa and yb > ya:
            capa[ya:yb, xa:xb] = np.maximum(capa[ya:yb, xa:xb], (a[ya - Y:yb - Y, xa - X:xb - X] * al).astype(np.uint8))
        return av
    m = (W * .1, W * .9) if not v else (W * .085, W * .915)
    ancho = m[1] - m[0]
    fuente = ["serif", "bodoni", "serif", "bodoni"][r.randint(4)]
    tr = -0.02 if fuente != "condensada" else 0.0
    px = r.uniform(*s.get("alto", (.115, .150))) * u * (1.0 if fuente != "condensada" else 1.15)
    ws = tit[n].split()
    for _ in range(30):                                       # el titular manda: hasta 3 (h) o 5 (v) renglones a todo el ancho
        lin, cur = [], ""
        for w in ws:
            if cur and _glifo(cur + " " + w, px, fuente, tr)[3] > ancho:
                lin.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lin.append(cur)
        if len(lin) <= (5 if v else 3) and max(_glifo(l, px, fuente, tr)[3] for l in lin) <= ancho:
            break
        px *= .95
    cap = _cap(px, fuente)
    paso = px * (1.04 if fuente != "condensada" else 1.12)
    ht = cap + paso * (len(lin) - 1)
    top = (H * .4 if not v else H * .42) - ht / 2.0 + r.uniform(-.05, .05) * H
    med = s.get("medios", ["EL DIARIO", "LA GACETA", "CRÓNICA", "EL MATUTINO"])
    pc = .05 * u                                              # cabecera: medio en rojo, fecha a la derecha y filete doble
    yb = top - .075 * u
    imp(tinta, med[r.randint(len(med))], pc, "bodoni", m[0], yb, .02)
    t = s.get("fecha", "EDICIÓN DE LA MAÑANA")
    pf = .032 * u
    imp(tinta, t, pf, "negrita", m[1] - _glifo(t, pf, "negrita", .06)[3], yb, .06, .85)
    cv2.rectangle(tinta, (int(m[0]), int(yb + .018 * u)), (int(m[1]), int(yb + .018 * u + .0055 * u)), 240, -1)
    cv2.rectangle(tinta, (int(m[0]), int(yb + .03 * u)), (int(m[1]), int(yb + .03 * u + max(1, .0015 * u))), 220, -1)
    marca = np.zeros((H, W), np.uint8)
    res = [w.lower().strip(".,") for w in (s.get("resalta") or [])] if not isinstance(s.get("resalta"), str) else [s["resalta"].lower()]
    for j, l in enumerate(lin):
        x, base = m[0], top + cap + j * paso
        for w in l.split():
            av = imp(tinta, w, px, fuente, x, base, tr)
            if w.lower().strip(".,") in res:                  # marcatextos con borde irregular
                xa, xb = x - .012 * u, x + av + .01 * u
                p = [(xa, base - cap * 1.12 + r.uniform(-4, 4)), (xb, base - cap * 1.08 + r.uniform(-4, 4)), (xb + .006 * u, base + cap * .16), (xa - .006 * u, base + cap * .2)]
                cv2.fillPoly(marca, [np.int32(p)], 255, cv2.LINE_AA)
            x += av + _glifo("a a", px, fuente, tr)[3] - 2 * _glifo("a", px, fuente, tr)[3]
    yt = top + ht + .075 * u                                  # cuerpo: columnas con palabras de los propios titulares
    ncol = 2 if v else 4
    sep = .03 * u
    cw = (ancho - sep * (ncol - 1)) / ncol
    bolsa = " ".join(tit).lower().split()
    pb = .029 * u
    foto_col = r.randint(ncol) if s.get("fotos") else -1
    for c in range(ncol):
        xc = m[0] + c * (cw + sep)
        y = yt
        if c == foto_col:                                     # foto en trama de punto
            fo = s["fotos"][(n + k) % len(s["fotos"])]
            im = R.source(fo).frame(.4 + .25 * n)
            hf, wf = int(cw * (.72 if v else .82)), int(cw)
            z = max(wf / im.shape[1], hf / im.shape[0])
            im = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
            im = im[(im.shape[0] - hf) // 2:, (im.shape[1] - wf) // 2:][:hf, :wf]
            gr = cv2.createCLAHE(2.0, (4, 4)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)).astype(np.float32) / 255
            y2, x2 = np.mgrid[0:gr.shape[0], 0:gr.shape[1]].astype(np.float32)
            pt = .0062 * u
            on = .5 + .25 * (np.cos((x2 + y2) / 1.414 / pt * 2 * math.pi) + np.cos((x2 - y2) / 1.414 / pt * 2 * math.pi))
            ho = (np.clip((on - gr * 1.05) * 3.2 + .5, 0, 1) * 235).astype(np.uint8)
            Y, X = int(y - pb * .7), int(xc)
            ya, yb_ = max(0, Y), min(H, Y + ho.shape[0])
            xb_ = min(W, X + ho.shape[1])
            if yb_ > ya:
                tinta[ya:yb_, X:xb_] = ho[ya - Y:yb_ - Y, :xb_ - X]
            y += hf + pb * .6
        while y < H + pb:
            x = xc
            while x < xc + cw - pb:
                w = bolsa[r.randint(len(bolsa))]
                av = _glifo(w, pb, "serif", 0)[3]
                if x + av > xc + cw:
                    break
                imp(tinta, w, pb, "serif", x, y, 0, .78)
                x += av + pb * .32
            y += pb * 1.36
        if c < ncol - 1:
            cv2.line(tinta, (int(xc + cw + sep / 2), int(yt - pb)), (int(xc + cw + sep / 2), H), 110, 1)
    kt = tinta.astype(np.float32) / 255 * np.clip(.93 - np.maximum(0, ru) * .012, 0, 1)      # la tinta no tapa toda la fibra
    if marca.any():
        km = (cv2.GaussianBlur(marca, (0, 0), 1.2).astype(np.float32) / 255 * .9)[..., None]
        f = f * (1 - km) + f * (np.float32(_col(s, "acento", "#e8a06a")) / 255.0) * km
    f = f * (1 - kt[..., None]) + np.float32((26, 22, 22)) * kt[..., None]
    kr = roja.astype(np.float32)[..., None] / 255 * .92
    f = f * (1 - kr) + np.float32((32, 30, 186)) * kr
    f *= (np.clip(1.06 - 1.15 * np.hypot((xx / W - .42) * (1.0 if not v else .8), yy / H - .36) ** 1.35, .10, 1))[..., None]
    _PZ[key] = (np.clip(f, 0, 255).astype(np.uint8), r.uniform(-3.5, 3.5), r.uniform(1.04, 1.09), r.uniform(-.008, .008), r.uniform(-.015, .015))
    return _PZ[key]


def hd_titulares(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _area(W, H)
    cada = max(1, s.get("cada", 2))
    n = (i // cada) % len(s["titulares"])
    hoja, ang, esc, dx, dy = _hoja(s, n, k, W, H, R)
    q = (i % cada) / float(cada)
    M = cv2.getRotationMatrix2D((W / 2, H * .42), ang + q * .3, esc + .012 * q + .0012 * i)   # empuje corto dentro de cada golpe
    M[0, 2] += dx * W; M[1, 2] += dy * H
    f = cv2.warpAffine(hoja, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    d = s.get("desfase", .006) * u * (1.4 if i % cada == 0 else .7)    # desfase de color, más fuerte en el cuadro del golpe
    b, g_, r_ = cv2.split(f)
    T = lambda c, a: cv2.warpAffine(c, np.float32([[1, 0, a], [0, 1, a * .15]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    f = cv2.merge([T(b, d), g_, T(r_, -d)])
    v = PE.fmt(W, H) != "h"
    if s.get("sub"):                                          # la pregunta queda quieta abajo, donde el papel se va a la sombra
        yy = np.arange(H, dtype=np.float32)[:, None] / H
        _apaga8(f, 0, 0, _memo(("tsb", W, H), lambda: np.repeat((np.clip((yy - (.50 if not v else .46)) / .22, 0, 1) * 255).astype(np.uint8), W, 1)), .93)
        _frase(f, s["sub"], i, W, H, W * .5, H * s.get("sub_y", .82 if not v else .70), s.get("alto_sub", .044 if not v else .052) * u, _ft(s.get("fuente"), "sans"), "#f3ecdf", W * (.7 if not v else .82), "c", -.012, _ft("cursiva"), cada=2)
    return f


def _toma_a_cuadro(R, k, lf, g):
    """Función que lleva un punto de la toma (fracción de la fuente) al cuadro, siguiendo la cámara del plano. Devuelve también el segundo de la toma."""
    s = R.shots[k] if k < len(R.shots) else R.shots[-1]
    i = lf + g.get("start", 0)
    im = R.source(s["src"]).frame(s.get("in", 0) + i / float(R.fps) * s.get("speed", 1.0))
    h, w = im.shape[:2]
    c = s.get("cam", {})
    p = PE.EASE[c.get("ease", "linear")](PE.clamp(i / float(max(s["dur"] - 1, 1))))
    q = PE.quad(w, h, R.W, R.H, PE.kf(c.get("s", [1.0, 1.06]), p), PE.kf(c.get("x", 0), p), PE.kf(c.get("y", 0), p), PE.kf(c.get("rz", 0), p))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32(q))
    return (lambda pts: cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), M).reshape(-1, 2)), s.get("in", 0) + i / float(R.fps) * s.get("speed", 1.0)


def _pista(p, t):
    """Caja (cx, cy, ancho, alto) de una pista en el segundo t. claves: [[segundo, cx, cy, ancho, alto], …]; None fuera de su tramo."""
    c = np.float32(p["claves"])
    if t < c[0, 0] - .021 or t > c[-1, 0] + p.get("dura", .05):
        return None
    return [float(np.interp(t, c[:, 0], c[:, j])) for j in range(1, 5)]


# ----------------------------------------------------------------------------- seguimiento con cajas
def hd_vigilancia(frame, g, lf, W, H, seed, R):
    """Cajas de detección que siguen algo de la toma: esquinas finas, guías hasta la orilla con su coordenada, nombre y dato. Sin placas ni marcos.
    pistas: [{"claves": [[segundo, cx, cy, ancho, alto], …] en fracción de la toma, "nombre", "dato", "estela", "principal"}] · o puntos/auto."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    col, ac = g.get("color", "#e9e6dc"), g.get("acento", "#ff6a2b")
    fino, al = max(1, int(round(g.get("trazo", .0016) * u))), g.get("alto", .024 if not v else .028) * u
    cajas = []
    if g.get("pistas"):
        T, t = _toma_a_cuadro(R, seed, lf, g)
        for p in g["pistas"]:
            c = _pista(p, t)
            if c is None:
                continue
            q = T([[c[0] - c[2] / 2, c[1] - c[3] / 2], [c[0] + c[2] / 2, c[1] + c[3] / 2]])
            e = []
            if p.get("estela"):                               # por dónde ha pasado
                for z in np.linspace(max(p["claves"][0][0], t - p["estela"]), t, 26):
                    b = _pista(p, z)
                    if b:
                        e.append(T([[b[0], b[1]]])[0])
            cajas.append((q[0], q[1], p, e))
    else:
        for n, (x, y) in enumerate(_puntos(frame, g, W, H, seed, lf)):
            d = np.float32([1, 1]) * g.get("caja", .12) * u / 2
            cajas.append((np.float32([x, y]) - d, np.float32([x, y]) + d, {"nombre": "%02d" % (n + 1), "guias": False}, []))
    for n, (a, b, p, est) in enumerate(cajas):
        lo = lf - p.get("entra", n * 4)
        if lo < 0:
            continue
        e = PE.EASE["out"](PE.clamp((lo + 1) / 7.0))
        a, b = a - (1 - e) * .05 * u - .010 * u, b + (1 - e) * .05 * u + .010 * u
        lay, ten = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        L = min(.030 * u, .32 * min(b - a))
        for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)):
            c = np.float32([(a, b)[sx][0], (a, b)[sy][1]])
            _raya(lay, c, c + (L * (1 - 2 * sx), 0), fino + 1); _raya(lay, c, c + (0, L * (1 - 2 * sy)), fino + 1)
        cx, cy = (a + b) / 2
        if p.get("guias", True):                              # guías: van del borde de la caja a la orilla
            for q0, q1 in (((0, cy), (a[0], cy)), ((b[0], cy), (W, cy)), ((cx, 0), (cx, a[1])), ((cx, b[1]), (cx, H))):
                _raya(ten, q0, q1, fino, 95 * e)
        for q in range(1, len(est)):
            _raya(lay, est[q - 1], est[q], fino + 1, 255 * q / float(len(est)))
        c = ac if p.get("principal", n == 0) else col
        _pinta(frame, ten, col, 1, 0, u); _pinta(frame, lay, c, e, .5, u)
        x0, y0, x1, y1 = _area(W, H, False)
        if p.get("nombre"):
            t_ = p["nombre"]
            ab = b[1] + al * 3.4 < y1 and not p.get("arriba")
            y = b[1] + al * 1.5 if ab else a[1] - al * (3.0 if p.get("dato") else 1.4)
            _dato(frame, t_, a[0], y, al, c, "l", e)
            if p.get("dato"):
                _dato(frame, p["dato"], a[0], y + al * 1.7, al, col, "l", PE.clamp((lo - 5) / 4.0))
        if p.get("guias", True):
            _dato(frame, "%04d" % int(cx / W * 1920), min(cx + al * .7, x1 - al * 4), y0 + al * .5, al * .88, col, "l", .8 * e)
            _dato(frame, "%04d" % int(cy / H * 1080), x0, cy - al * 1.1, al * .88, col, "l", .8 * e)


# ----------------------------------------------------------------------------- rastreo
def hd_rastreo(frame, g, lf, W, H, seed, R):
    """Puntos de la imagen unidos por líneas finas, con su coordenada, y dos o tres recortes en negativo que se corren. auto: N o puntos."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    col, ac = g.get("color", "#e9e6dc"), g.get("acento", "#ff6a2b")
    pts = [np.float32(p) for p in _puntos(frame, g, W, H, seed, lf)]
    if not pts:
        return
    r, ori = _rng("ras", seed, lf // g.get("salta", 5)), frame.copy()
    for q in range(g.get("recortes", 3)):                     # losetas: la imagen misma, corrida y en negativo
        p = pts[r.randint(len(pts))]
        w, h = [int(z * u) for z in (r.uniform(.08, .20), r.uniform(.05, .11))]
        x, y = int(np.clip(p[0] - w / 2, 0, W - w)), int(np.clip(p[1] - h / 2, 0, H - h))
        x2, y2 = int(np.clip(x + r.uniform(-.09, .09) * u, 0, W - w)), int(np.clip(y + r.uniform(-.06, .06) * u, 0, H - h))
        t = ori[y:y + h, x:x + w]
        gr = cv2.cvtColor(255 - t if q % 2 == 0 else t, cv2.COLOR_BGR2GRAY)
        frame[y2:y2 + h, x2:x2 + w] = cv2.convertScaleAbs(cv2.merge([gr] * 3), alpha=g.get("recorte_luz", .72))
    lay, fino = np.zeros((H, W), np.uint8), max(1, int(round(.0015 * u)))
    orden = sorted(range(len(pts)), key=lambda q: pts[q][0] if not v else pts[q][1])
    e = PE.clamp((lf + 1) / float(g.get("traza", 14))) * (len(pts) - 1)
    for j in range(len(orden) - 1):
        z = PE.clamp(e - j)
        if z > 0:
            a, b = pts[orden[j]], pts[orden[j + 1]]
            _raya(lay, a, a + (b - a) * z, fino, 210)
    for j, q in enumerate(orden):
        if e >= j - .01:
            cv2.circle(lay, _i(pts[q]), int(.0060 * u * 16), 255, fino, cv2.LINE_AA, 4)
            cv2.circle(lay, _i(pts[q]), int(.0018 * u * 16), 255, -1, cv2.LINE_AA, 4)
    _pinta(frame, lay, col, 1, .4, u)
    al = g.get("alto", .022 if not v else .026) * u
    x0, y0, x1, y1 = _area(W, H, False)
    for j, q in enumerate(orden):
        if e >= j - .01:
            p = pts[q]
            iz = p[0] > x1 - al * 9
            _dato(frame, "%.3f  %.3f" % (p[0] / W, p[1] / H), p[0] + (-1 if iz else 1) * .012 * u, p[1] - al * 1.1, al, ac if j == int(lf / 6) % len(orden) else col, "r" if iz else "l")


# ----------------------------------------------------------------------------- diagramas
def _presets(g, W, H, u):
    """Las figuras de siempre (circulo, ejes, triangulo, angulo, espiral, formula) como trazos sueltos alrededor de (x, y)."""
    cx, cy, r = g.get("x", .5) * W, g.get("y", .5) * H, g.get("radio", .26) * u
    P = lambda a, z=1.0: [(cx + math.cos(a) * r * z) / W, (cy + math.sin(a) * r * z) / H]
    V = [P(-math.pi / 2 + q * 2 * math.pi / 3) for q in range(3)]
    d = {"circulo": [{"linea": [P(-1.6 + q * 2 * math.pi / 72) for q in range(73)]}],
         "ejes": [{"linea": [[(cx - 1.35 * r) / W, cy / H], [(cx + 1.35 * r) / W, cy / H]], "guiones": True, "tenue": True}, {"linea": [[cx / W, (cy + 1.3 * r) / H], [cx / W, (cy - 1.3 * r) / H]], "guiones": True, "tenue": True}],
         "triangulo": [{"linea": V + V[:1]}], "angulo": [{"linea": [P(-math.pi / 2 + q * (2 * math.pi / 3) / 24, .34) for q in range(25)], "acento": True, "cota": "120°"}],
         "espiral": [{"linea": [P(-1.6 + q * .13, .98 * math.exp(-q * .034)) for q in range(110)], "tenue": True}],
         "formula": [{"texto": t, "en": [(cx + 1.42 * r) / W if W > H else (cx - .5 * r) / W, (cy + (q - 1) * .075 * u + (0 if W > H else 1.5 * r)) / H], "an": "l"} for q, t in enumerate(g.get("formulas", ["a² + b² = c²", "φ = 1.618", "r = d / 2"]))]}
    return [t for f in g["figuras"] for t in d.get(f, [])]


def hd_diagrama(frame, g, lf, W, H, seed, R):
    """Geometría que se traza en orden. trazos: {"linea": [[x, y], …]} · {"arco": [x, y, radio (u), de°, a°]} · {"zona": [[x, y], …]} ·
    {"punto": [x, y]} · {"texto": "…", "en": [x, y]}; en cada uno: en_cuadro, dura, acento, tenue, guiones, topes, cota, cota_en, lado.
    "sobre": "toma" lee las coordenadas en la toma y las mueve con la cámara; si no, son del cuadro."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    col, ac = g.get("color", "#efe9dc"), g.get("acento", "#ff6a2b")
    T = _toma_a_cuadro(R, seed, lf, g)[0] if g.get("sobre") == "toma" else (lambda p: np.float32(p).reshape(-1, 2) * np.float32([W, H]))
    tz = _presets(g, W, H, u) if g.get("figuras") else g.get("trazos", [])
    fino, al = max(1, int(round(g.get("trazo", .0018) * u))), g.get("alto", .026 if not v else .032) * u
    capas = {False: np.zeros((H, W), np.uint8), True: np.zeros((H, W), np.uint8)}
    textos = []
    for n, t in enumerate(tz):
        lo = lf - t.get("en_cuadro", g.get("inicio", 0) + n * g.get("cada", 6))
        if lo < 0:
            continue
        e = PE.EASE["inout"](PE.clamp((lo + 1) / float(t.get("dura", 10))))
        es, k = bool(t.get("acento")), 120 if t.get("tenue") else 255
        lay, c = capas[es], ac if es else col
        if "zona" in t:
            z = np.zeros((H, W), np.uint8)
            cv2.fillPoly(z, [np.int32(np.round(T(t["zona"]) * 16))], int(255 * t.get("luz", .22) * e), cv2.LINE_AA, 4)
            zz = np.empty_like(frame); zz[:] = _bgr(c)
            frame[:] = _mezcla(frame, zz, z)
            if t.get("cota"):
                textos.append((t["cota"], T([np.mean(t["zona"], 0)])[0], "c", c, PE.clamp((lo - 3) / 5.0), t.get("alto", 1)))
            continue
        if "punto" in t:
            p = T([t["punto"]])[0]
            cv2.circle(lay, _i(p), int(.0055 * u * 16 * e), 255, -1, cv2.LINE_AA, 4)
            cv2.circle(lay, _i(p), int((.010 + .020 * (lo % 24) / 24.0) * u * 16), int(150 * (1 - (lo % 24) / 24.0)), fino, cv2.LINE_AA, 4)
            continue
        if "arco" in t:
            x, y, r, a0, a1 = t["arco"]
            o = T([[x, y]])[0]
            a = np.radians(np.linspace(a0, a1, 40))
            P = o + np.stack([np.cos(a), np.sin(a)], 1) * r * u
        elif "linea" in t:
            P = T(t["linea"])
        else:
            textos.append((t["texto"], T([t["en"]])[0], t.get("an", "c"), c, PE.clamp((lo + 1) / 5.0), t.get("alto", 1)))
            continue
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        z = d[-1] * e
        q = np.r_[d[d < z], z]
        L = np.stack([np.interp(q, d, P[:, j]) for j in (0, 1)], 1)
        if t.get("guiones"):
            for j in range(len(L) - 1):
                _guiones(lay, L[j], L[j + 1], fino, k, .016 * u)
        else:
            cv2.polylines(lay, [np.int32(np.round(L * 16))], False, k, fino + (1 if es else 0), cv2.LINE_AA, 4)
        if t.get("topes"):                                    # marcas de cota en las puntas
            for a_, b_, s_ in ((P[0], P[1], 1), (P[-1], P[-2], e >= 1)):
                if s_:
                    w = b_ - a_; w = np.float32([-w[1], w[0]]) / max(1.0, np.hypot(*w)) * .010 * u
                    _raya(lay, a_ - w, a_ + w, fino, k)
        if t.get("cota"):
            j = len(P) // 2
            m = (P[0] + P[-1]) / 2 if len(P) == 2 else P[j]
            dx, dy, an = {"arriba": (0, -1.5, "c"), "abajo": (0, 1.5, "c"), "der": (1.0, 0, "l"), "izq": (-1.0, 0, "r")}[t.get("lado", "arriba")]
            textos.append((t["cota"], m + np.float32([dx, dy]) * al, an, c, PE.clamp((lo - t.get("dura", 10) * .6) / 5.0), t.get("alto", 1)))
    for es, lay in capas.items():
        if lay.any():
            _pinta(frame, lay, ac if es else col, 1, .45, u)
    for t, p, an, c, a, z in textos:
        _dato(frame, t, p[0], p[1], al * z, c, an, a, g.get("fuente", "sans"), .7)


# ----------------------------------------------------------------------------- tono de la toma
def hd_tono(frame, p, i, s, R):
    """POST: prepara la toma para recibir datos. verde/azul/rojo: cuánto color les queda (0–1); luz, desenfoque (u), centro [x, y] que se queda claro."""
    H, W = frame.shape[:2]
    u = PE.corto(W, H)
    f = cv2.GaussianBlur(frame, (0, 0), p["desenfoque"] * u) if p.get("desenfoque") else frame
    if any(k in p for k in ("verde", "azul", "rojo")):
        h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        x = np.arange(256, dtype=np.float32)
        q, l = np.ones(256, np.float32), np.ones(256, np.float32)
        for k, c, a in (("verde", 55, 32), ("azul", 108, 22), ("rojo", 175, 14)):
            if k in p:
                d = np.minimum(np.abs(x - c), 180 - np.abs(x - c))
                m = np.clip((a - d) / 10 + .5, 0, 1)
                q, l = q * (1 - m * (1 - p[k])), l * (1 - m * (1 - p.get("luz_" + k, 1.0)))
        sa = cv2.multiply(h[..., 1], cv2.LUT(h[..., 0], (q * 255).astype(np.uint8)), scale=1 / 255.0)
        va = cv2.multiply(h[..., 2], cv2.LUT(h[..., 0], (l * 255).astype(np.uint8)), scale=1 / 255.0)
        f = cv2.cvtColor(cv2.merge([h[..., 0], sa, va]), cv2.COLOR_HSV2BGR)
    lz = PE.kf(p.get("luz", 1.0), PE.clamp((i - p.get("start", 0)) / float(p.get("entra", 12))))
    if p.get("centro"):
        cx, cy = p["centro"]; r = p.get("radio", .5)
        m = _memo(("cen", W, H, cx, cy, r), lambda: (np.exp(-(np.hypot((np.arange(W) - cx * W)[None], (np.arange(H) - cy * H)[:, None]) / (r * u)) ** 2.2) * 255).astype(np.uint8))
        return _mezcla(cv2.convertScaleAbs(f, alpha=lz), f, m)
    return cv2.convertScaleAbs(f, alpha=lz) if lz != 1 else f


# ----------------------------------------------------------------------------- cintillo
def hd_cintillo(frame, g, lf, W, H, seed, R):
    """Renglón de dato al pie: una línea fina que se abre, la fuente en chico y el dato en grande con la cifra contando. cifra, sufijo, texto, fuente_dato."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _area(W, H)
    x0, x1 = max(x0, .07 * W if not v else .085 * W), min(x1, .93 * W if not v else .915 * W)
    col, ac = g.get("color", "#efe9dc"), g.get("acento", "#ff6a2b")
    y = g.get("y", .755 if not v else .655) * H
    e = PE.EASE["inout"](PE.clamp((lf + 1) / 14.0))
    s = _memo(("cin", W, H, int(y)), lambda: np.repeat((np.clip((np.arange(H, dtype=np.float32) - (y - .16 * u)) / (.22 * u), 0, 1) * 255).astype(np.uint8)[:, None], W, 1))
    _apaga8(frame, 0, 0, s, g.get("velo", .62) * e)
    lay = np.zeros((H, W), np.uint8)
    _raya(lay, (x0, y), (x0 + (x1 - x0) * e, y), max(1, int(round(.0015 * u))), 200)
    _pinta(frame, lay, col, 1, .2, u)
    a2 = (.026 if not v else .030) * u
    if g.get("seccion"):
        _dato(frame, g["seccion"], x0, y - a2 * 1.5, a2, ac, "l", PE.clamp((lf - 3) / 5.0), "sans")
    if g.get("fecha"):
        _dato(frame, g["fecha"], x1, y - a2 * 1.5, a2, col, "r", .75 * PE.clamp((lf - 6) / 5.0), "sans")
    xt, yt, an = x0, y + (.085 if not v else .095) * u, x1 - x0
    if g.get("cifra") is not None:
        a1 = g.get("alto_cifra", .088 if not v else .105) * u
        n = g["cifra"] * PE.EASE["out"](PE.clamp((lf - 4) / float(g.get("cuenta", 20))))
        t = ("%." + str(g.get("decimales", 0)) + "f") % n + g.get("sufijo", "")
        fu = _ft(g.get("fuente_cifra", "bodoni"))
        yt = y + a1 * .5 + .045 * u
        _frase(frame, t, lf - 4, W, H, x0, yt, a1, fu, col, 9e9, "l", 0, sombra=.3)
        xt = x0 + _anc(("%." + str(g.get("decimales", 0)) + "f") % g["cifra"] + g.get("sufijo", ""), _px_cap(fu, a1), fu) + .045 * u
        an = x1 - xt
    _frase(frame, g.get("texto", ""), lf - 10, W, H, xt, yt, g.get("alto", .032 if not v else .040) * u, _ft(g.get("fuente"), "sans"), col, an, "l", -.012, _ft("cursiva"), cada=2, sombra=.3)


# ----------------------------------------------------------------------------- recuadro con segundo video
def hd_testigo(frame, g, lf, W, H, seed, R):
    """Segundo video en un recuadro de esquina casi recta, sin borde: se abre desde una línea. src, in, foco, x, y (centro), ancho (fracción del cuadro), rotulo."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    w = g.get("ancho", .34 if not v else .62) * W
    h = w / g.get("aspecto", 1.6)
    d = {"abajo_der": (.93 * W - w / 2, .86 * H - h / 2), "abajo_izq": (.07 * W + w / 2, .86 * H - h / 2), "arriba_der": (.93 * W - w / 2, .12 * H + h / 2), "arriba_izq": (.07 * W + w / 2, .12 * H + h / 2), "abajo": (.5 * W, .64 * H)}
    cx, cy = d.get(g.get("esquina"), (g.get("x", .74 if not v else .5) * W, g.get("y", .36 if not v else .24) * H))
    e = PE.EASE["out_expo"](PE.clamp((lf + 1) / 13.0))
    im = R.source(g["src"]).frame(g.get("in", 0) + lf / float(R.fps) * g.get("velocidad", 1.0))
    z, fo = max(w / im.shape[1], h / im.shape[0]) * g.get("zoom", 1.0) * (1 + .0006 * lf), g.get("foco", [.5, .5])
    wi, hi = int(w), int(h)
    ox, oy = np.clip(fo[0] * im.shape[1] * z - w / 2, 0, im.shape[1] * z - w), np.clip(fo[1] * im.shape[0] * z - h / 2, 0, im.shape[0] * z - h)
    t = cv2.warpAffine(im, np.float32([[z, 0, -ox], [0, z, -oy]]), (wi, hi), flags=cv2.INTER_LINEAR if z > .6 else cv2.INTER_AREA)
    if g.get("look"):
        t = PE.grade(t, g["look"])
    if g.get("tono"):
        t = hd_tono(t, g["tono"], 99, {}, R)
    hh = max(2, int(hi * e))
    x, y = int(cx - w / 2), int(cy - hh / 2)
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (x, y), (x + wi, y + hh), 255, -1)
    so = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(1, .035 * u / 8)), (W, H), interpolation=cv2.INTER_LINEAR)
    _apaga8(frame, 0, .014 * u, so, .60 * e)
    a, b, c, q = max(0, y), max(0, x), min(H, y + hh), min(W, x + wi)
    y0 = (hi - hh) // 2
    frame[a:c, b:q] = t[y0 + a - y:y0 + c - y, b - x:q - x][:c - a, :q - b]
    if g.get("rotulo"):
        al = (.026 if not v else .030) * u
        _dato(frame, g["rotulo"], x, y + hh + al * 1.6, al, g.get("color", "#efe9dc"), "l", PE.clamp((lf - 7) / 5.0), "sans")


SHOTS = {"hd_titulares": hd_titulares}
GFX = {"hd_vigilancia": hd_vigilancia, "hd_rastreo": hd_rastreo, "hd_diagrama": hd_diagrama, "hd_neon": hd_neon, "hd_cintillo": hd_cintillo, "hd_testigo": hd_testigo, "hd_frase": hd_frase}
TRANS = {}
POST = {"hd_umbral": hd_umbral, "hd_tono": hd_tono}
