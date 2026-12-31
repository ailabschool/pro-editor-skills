"""pj_personajes: piezas para retratos de personaje de cine o anime narrados a la voz.

Medidas en ocho shorts verticales de una misma serie (139–155 s los largos). Cada pieza sale en dos o más episodios.

SHOT pj_marco      la frase rodea la imagen por sus cuatro lados, un lado por golpe de voz (la imagen cambia adentro)
     pj_escalera   lista visual en zigzag: ventana y rótulo por renglón; se suman y las tomas siguen vivas
     pj_franjas    3–4 tomas apaisadas corren a la vez y cada una recibe su frase cuando le toca
     pj_casillas   retícula 2×2 en la que una casilla de video se barre y deja la palabra
     pj_muro       una palabra repetida llena el cuadro; las ventanas caen encima
     pj_corrido    renglones distintos que corren de lado, con ventanas recortadas en zigzag de sastre
     pj_cargos     lista que rueda como créditos junto a un retrato fijo
     pj_aviso      la señal se cae y entra un aviso institucional por tarjetas
     pj_firma      silencio, y la frase de la serie sobre la última toma
     pj_posdata    papel claro: «Ah,» y lo que faltaba decir (cuenta y videos)

Comunes a todas: `fondo`, `tinta`, `acento` (hex) o `piel` ("noche", "papel", "hielo", "sol"); `fuerte`, `suave`, `dato`
(fuentes: condensada, ancha, negrita, serif, cursiva, mono o cualquiera del motor). Los tiempos (`en`) son cuadros locales.
Una ventana (`src`) es "clip.mp4", ["clip.mp4", segundo] o {"src", "in", "foco": [x, y], "zoom", "look"}; con `srcs` lleva
varias y cambia sola cada `cambia` cuadros. Tamaños en fracción del lado corto; el texto se queda en el área segura.
"""
import os
import numpy as np, cv2

PE = globals().get("PE")
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
_fd = lambda *p: os.path.join(FD, *p)
F = {"condensada": _fd("ce", "Anton-Regular.ttf"), "ancha": "Black", "negrita": "ExtraBold", "media": "SemiBold",
     "serif": _fd("PTSerif-Regular.ttf"), "cursiva": _fd("LibreCaslonText-Italic-var.ttf"),
     "editorial": _fd("InstrumentSerif-Italic.ttf"), "mono": _fd("gt", "IBMPlexMono-Medium.ttf")}
PIEL = {"noche": ("#0a0c0d", "#f6f1e6", "#d9152c"), "papel": ("#f1eee5", "#121212", "#c8102e"),
        "hielo": ("#e7f0f3", "#101214", "#d8322a"), "sol": ("#f4bd1b", "#111111", "#111111")}
_T = {}


# ------------------------------------------------------------------ base
def _piel(s):
    b = PIEL.get(s.get("piel", "noche"), PIEL["noche"])
    return s.get("fondo", b[0]), s.get("tinta", b[1]), s.get("acento", b[2])


def _lienzo(R, col):
    return np.full((R.H, R.W, 3), PE.hex2bgr(col), np.uint8)


def _fu(s, papel, defecto):
    n = s.get(papel, defecto)
    return F.get(n, n)


def _tinta(t, px, fuente, tr=0.0):
    """Alfa de un renglón recortada a su tinta, y lo que la tinta baja de la línea base."""
    k = (t, int(round(px)), fuente, tr)
    if k not in _T:
        if len(_T) > 500:
            _T.clear()
        px = max(8, int(round(px)))
        a = PE.text_rgba(t, px, fuente, "#ffffff", tr)[..., 3]
        base = PE.text_rgba("H", px, fuente, "#ffffff", tr)[..., 3]
        x, y, w, h = cv2.boundingRect(a)
        _, yb, _, hb = cv2.boundingRect(base)
        _T[k] = (a[y:y + h, x:x + w].copy(), y + h - (yb + hb), hb)
    return _T[k]


def _mide(t, alto, fuente, tr=0.0, maxw=None):
    """Tinta con mayúsculas de `alto` px; se encoge si pasa de maxw."""
    _, _, hb = _tinta(t, 200, fuente, tr)
    px = alto * 200.0 / hb
    a, baja, hb = _tinta(t, px, fuente, tr)
    if maxw and a.shape[1] > maxw:
        a, baja, hb = _tinta(t, px * maxw / a.shape[1] * .995, fuente, tr)
    return a, baja, hb


def _a_ancho(t, ancho, fuente, tr=0.0, maxh=None):
    """Tinta que mide exactamente `ancho` px (o menos, si maxh manda)."""
    a, _, hb = _tinta(t, 200, fuente, tr)
    px = 200.0 * ancho / a.shape[1]
    if maxh:
        px = min(px, 200.0 * maxh / hb)
    a, baja, hb = _tinta(t, px, fuente, tr)
    return a, baja, hb


def _pega(f, a, x, y, col, al=1.0):
    """Pinta la alfa `a` con la esquina en (x, y)."""
    if al <= 0.003:
        return
    H, W = f.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + a.shape[1]), min(H, y + a.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    m = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)[..., None] * (al / 255.0)
    r = f[y0:y1, x0:x1].astype(np.float32)
    f[y0:y1, x0:x1] = (r + (np.float32(PE.hex2bgr(col)) - r) * m + .5).astype(np.uint8)


def _pinta(f, t, x, base, alto, fuente, col, al=1.0, an="l", maxw=None, tr=0.0):
    """Renglón con mayúsculas de `alto` px sentado en `base`. Devuelve su ancho."""
    if not t:
        return 0
    a, baja, _ = _mide(t, alto, fuente, tr, maxw)
    w = a.shape[1]
    _pega(f, a, x - (w / 2 if an == "c" else w if an == "r" else 0), base + baja - a.shape[0], col, al)
    return w


def _corta(t, maxw, alto, fuente):
    """Renglones: `|` los fija; si no, parte donde deja de caber."""
    out = []
    for p in t.split("|"):
        ren = ""
        for w in p.split():
            c = (ren + " " + w).strip()
            if ren and _mide(c, alto, fuente)[0].shape[1] > maxw:
                out.append(ren)
                ren = w
            else:
                ren = c
        out.append(ren)
    return out


def _parrafo(f, t, x, y, alto, fuente, col, maxw, al=1.0, an="l", inter=1.55, n=None):
    """Bloque desde la altura y (tope de la primera mayúscula). n = palabras visibles. Devuelve la y del final."""
    vistas = 0
    for ren in _corta(t, maxw, alto, fuente):
        ws = ren.split()
        ver = ws if n is None else ws[:max(0, n - vistas)]
        vistas += len(ws)
        if ver:
            a_ = _mide(ren, alto, fuente)[0].shape[1]
            x0 = x - (a_ / 2 if an == "c" else a_ if an == "r" else 0)
            _pinta(f, " ".join(ver), x0, y + alto, alto, fuente, col, al)
        y += alto * inter
    return y - alto * (inter - 1)


def _sale(i, en, n=4):
    return PE.EASE["out"](PE.clamp((i - en + 1) / float(n)))


def _spec(v, q=0):
    if isinstance(v, str):
        return {"src": v}
    if isinstance(v, (list, tuple)):
        return {"src": v[0], "in": v[1]}
    return dict(v)


def _ventana(R, it, i, w, h, en=0):
    """Toma de la ventana (w×h) en el cuadro i. Con `srcs` cambia cada `cambia` cuadros."""
    w, h = max(2, int(round(w))), max(2, int(round(h)))
    L = it.get("srcs") or [it["src"]]
    c = max(1, it.get("cambia", 22))
    q = min(len(L) - 1, max(0, i - en) // c) if not it.get("vuelta") else (max(0, i - en) // c) % len(L)
    e = _spec(L[q])
    lf = i - en - (q * c if not it.get("vuelta") else (max(0, i - en) // c) * c)
    im = R.source(e["src"]).frame(e.get("in", 0) + max(0, lf) / R.fps * e.get("speed", 1.0))
    sh, sw = im.shape[:2]
    fx, fy = e.get("foco", it.get("foco", [.5, .42]))
    k = max(w / sw, h / sh) * e.get("zoom", it.get("zoom", 1.0)) * (1 + it.get("empuje", .035) * PE.clamp(lf / 72.0))
    x0 = np.clip(fx * sw * k - w / 2, 0, sw * k - w)
    y0 = np.clip(fy * sh * k - h / 2, 0, sh * k - h)
    M = np.float32([[k, 0, -x0], [0, k, -y0]])
    if k < .7:                                                   # reducción fuerte: por área, sin dientes
        g = cv2.resize(im, (max(w, int(round(sw * k))), max(h, int(round(sh * k)))), interpolation=cv2.INTER_AREA)
        X, Y = int(min(x0, g.shape[1] - w)), int(min(y0, g.shape[0] - h))
        o = g[Y:Y + h, X:X + w].copy()
    else:
        o = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    lk = e.get("look", it.get("look"))
    return PE.grade(o, lk) if lk else o


def _pon(f, im, x, y, borde=None, g=0):
    H, W = f.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = im.shape[:2]
    if borde and g > 0:
        cv2.rectangle(f, (x - g, y - g), (x + w + g - 1, y + h + g - 1), PE.hex2bgr(borde), -1)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        f[y0:y1, x0:x1] = im[y0 - y:y1 - y, x0 - x:x1 - x]


def _seg(R):
    x0, y0, x1, y1 = PE.area_segura(R.W, R.H)
    return x0 * R.W, y0 * R.H, x1 * R.W, y1 * R.H


# ------------------------------------------------------------------ 1 · la frase rodea la imagen
def pj_marco(R, s, i, k):
    """lados: [{"lado": "arriba|derecha|abajo|izquierda", "t": "FRASE", "en": f, "acento": true}], remate: {"t", "en"}."""
    fo, ti, ac = _piel(s)
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    asp = s.get("proporcion", 1.0 if v else 1.22)
    h = s.get("lado", .66 * W / asp / u if v else .52) * u
    w = h * asp
    al, ga = s.get("alto", .095 if v else .098) * u, s.get("aire", .018) * u
    cx, cy = s.get("x", .5) * W, s.get("y", .425 if v else .44) * H
    x, y = cx - w / 2, cy - h / 2
    _pon(f, _ventana(R, s, i, w, h), x, y)
    fu = _fu(s, "fuerte", "condensada")
    pie = 0                                                       # alto de lo escrito abajo: el remate va después
    for L in s["lados"]:
        lf = i - L.get("en", 0)
        if lf < 0:
            continue
        lado = L["lado"]
        vert = lado in ("derecha", "izquierda")
        a, baja, hb = _a_ancho(L["t"], h if vert else w, fu, maxh=al * (1.45 if v else 1.2))
        n = L.get("barre", 6)                                      # entra de izquierda a derecha, en acento, y se asienta
        c = max(1, int(round(a.shape[1] * PE.clamp((lf + 1) / float(n)))))
        a = a.copy()
        a[:, c:] = 0
        col = ac if (lf < n + 2 or L.get("acento")) else ti
        if lado == "derecha":
            a = cv2.rotate(a, cv2.ROTATE_90_CLOCKWISE)
            _pega(f, a, x + w + ga, y, col)
        elif lado == "izquierda":
            a = cv2.rotate(a, cv2.ROTATE_90_COUNTERCLOCKWISE)
            _pega(f, a, x - ga - a.shape[1], y + h - a.shape[0], col)
        elif lado == "arriba":
            _pega(f, a, x, y - ga - a.shape[0] + baja, col)
        else:
            acento = a.shape[0] - baja - hb                         # las tildes no empujan el renglón
            _pega(f, a, x, y + h + ga - acento, col)
            pie = hb + baja
    r = s.get("remate")
    if r and i >= r.get("en", 0):
        yb = y + h + ga * 2.6 + pie + al * 1.02
        _pinta(f, r["t"], cx, min(yb, H * .97), al * .82, _fu(s, "suave", "cursiva"), r.get("color", ti), _sale(i, r.get("en", 0), 5), "c", W * (.80 if v else .6))
    return f


# ------------------------------------------------------------------ 2 · listas que crecen
def pj_escalera(R, s, i, k):
    """items: [{"src", "t", "en", "t_en", "voz": "fuerte|suave|acento"}]; alternan de lado. En 16:9 van en columnas."""
    fo, ti, ac = _piel(s)
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    I, n, v = s["items"], len(s["items"]), PE.fmt(R.W, R.H) != "h"
    g = int(round(s.get("borde", 0) * u))
    if v:
        paso = min((y1 - y0) / n, .40 * u)
        h = paso * .80
        w = min(h * s.get("proporcion", 1.62), .54 * (x1 - x0))
        top = y0 + max(0, (y1 - y0 - paso * n) * .4)
    else:
        paso = (x1 - x0) / n
        w = paso * .92
        h = min(w / s.get("proporcion", 1.45), .44 * H)
    for q, it in enumerate(I):
        en = it.get("en", 0)
        if i < en:
            continue
        izq = (it.get("lado") or ("izq" if q % 2 == 0 else "der")) == "izq"
        if v:
            X, Y = (x0 if izq else x1 - w), top + q * paso
        else:
            X, Y = x0 + q * paso, (H * .5 - h - .012 * H if izq else H * .5 + .012 * H)
        _pon(f, _ventana(R, it, i, w, h, en), X, Y, s.get("borde_color", ti), g)
        te = it.get("t_en", en)
        if i < te or not it.get("t"):
            continue
        voz = it.get("voz", "fuerte")
        fu = _fu(s, "suave", "cursiva") if voz == "suave" else _fu(s, "fuerte", "condensada")
        col = ac if voz == "acento" else ti
        aw = (x1 - x0) - w - .035 * u if v else w
        al = (.052 if voz == "suave" else .082) * u * it.get("escala", 1)
        ren = _corta(it["t"], aw, al, fu)
        z = min([1.0] + [aw / max(1, _mide(r, al, fu)[0].shape[1]) for r in ren])
        al *= z
        a_ = _sale(i, te, 4 if voz == "suave" else 1)
        alto = al * (1 + 1.32 * (len(ren) - 1))
        if v:
            yy, xx, an = Y + (h - alto) / 2, (X + w + .035 * u if izq else X - .035 * u), ("l" if izq else "r")
        else:
            yy, xx, an = (Y + h + .045 * u if izq else Y - .045 * u - alto), X, "l"
        for q2, r in enumerate(ren):
            _pinta(f, r, xx, yy + al * (1 + 1.32 * q2), al, fu, col, a_, an)
    return f


def pj_franjas(R, s, i, k):
    """items: [{"src", "t", "en", "cada"}]. Todas las tomas corren desde el cuadro 0; la frase de cada una entra en `en`."""
    fo, ti, ac = _piel(s)
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    I, n, v = s["items"], len(s["items"]), PE.fmt(R.W, R.H) != "h"
    al = s.get("alto", .036 if v else .040) * u
    fu = _fu(s, "fuerte", "negrita")
    for q, it in enumerate(I):
        en = it.get("en", 0)
        if v:
            tot = s.get("ocupa", .74) * H / n
            h, w, X, Y = tot - al * 2.5, W, 0, .045 * H + q * tot
        else:
            ga = .012 * W
            w = (W - ga * (n - 1)) / n
            h, X, Y = .69 * H, q * (w + ga), .06 * H
        im = _ventana(R, it, i, w, h, 0)
        if i < en and s.get("apaga", .45) > 0:                      # la que aún no se nombra va más baja
            im = cv2.convertScaleAbs(im, alpha=1 - s.get("apaga", .45))
        _pon(f, im, X, Y)
        if i >= en and it.get("t"):
            ws = it["t"].split()
            m = min(len(ws), (i - en) // max(1, it.get("cada", 7)) + 1)
            _parrafo(f, it["t"], X + w / 2, Y + h + al * .62, al, fu, ac if it.get("acento") else ti, min(w * .94, x1 - x0), 1, "c", 1.4, m)
    return f


def pj_casillas(R, s, i, k):
    """titulo + 4 `items` [{"src", "t", "antes", "en"}]: en `en` la casilla se barre y queda la palabra. Sin `en` sigue video."""
    fo, ti, ac = _piel(dict({"piel": "papel"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    v = PE.fmt(W, H) != "h"
    fu, su = _fu(s, "fuerte", "condensada"), _fu(s, "suave", "cursiva")
    ga = max(2, int(.012 * u))
    if v:
        an = x1 - x0
        lw = lh = (an - ga) / 2
        a, baja, hb = _a_ancho(s["titulo"], an, fu, maxh=.17 * u)
        tot = hb + .05 * u + lh * 2 + ga
        Y = y0 + (y1 - y0 - tot) * .45
        _pega(f, a, x0, Y + hb + baja - a.shape[0], ti)
        gx, gy = x0, Y + hb + .05 * u
    else:
        lh = (.80 * H - ga) / 2
        lw = lh * 1.32
        gx, gy = x1 - lw * 2 - ga, .10 * H
        a, baja, hb = _a_ancho(s["titulo"], gx - x0 - .05 * W, fu, maxh=.26 * u)
        _pega(f, a, x0, H * .5 + hb / 2 + baja - a.shape[0], ti)
    for q, it in enumerate(s["items"][:4]):
        X, Y = gx + (q % 2) * (lw + ga), gy + (q // 2) * (lh + ga)
        en = it.get("en")
        p = 0 if en is None or i < en else PE.EASE["inout"](PE.clamp((i - en + 1) / float(s.get("barre", 6))))
        if p < 1:
            im = _ventana(R, it, i, lw, lh)
            c = int(im.shape[1] * (1 - p))
            if c > 1:
                _pon(f, im[:, :c], X, Y)
        if p > 0 and it.get("t"):
            m = f.copy()
            al, col = .070 * u, ac if it.get("acento") else ti
            b, bj, hb2 = _mide(it["t"], al, _fu(s, "palabra", "negrita"), 0, lw * .88)
            by = Y + lh * .62
            _pega(m, b, X + lw * .06, by + bj - b.shape[0], col)
            if it.get("antes"):
                _pinta(m, it["antes"], X + lw * .06, by - hb2 - .032 * u, .036 * u, su, ti)
            xa = int(round(X + lw * (1 - p)))
            f[int(Y):int(Y + lh), xa:int(X + lw)] = m[int(Y):int(Y + lh), xa:int(X + lw)]
    return f


# ------------------------------------------------------------------ 3 · muros
def pj_muro(R, s, i, k):
    """palabra + ventanas [{"src", "en", "x", "y", "w"}]. Las filas alternan tono con `alterna`."""
    fo, ti, ac = _piel(dict({"piel": "papel"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    fu = _fu(s, "fuerte", "condensada")
    t = s["palabra"]
    if v:
        a, baja, hb = _a_ancho(t, W * .955, fu, maxh=H / 5.0)
    else:
        a, baja, hb = _mide(t, H / 7.4, fu)
    paso = hb * s.get("interlinea", 1.13)
    n = int(np.ceil(H / paso)) + 1
    y = hb * .45
    ap = float(s.get("alterna", 0))
    mez = lambda c, q: tuple(int(round(p1 + (p2 - p1) * q)) for p1, p2 in zip(PE.hex2bgr(c), PE.hex2bgr(fo)))
    hexa = lambda b: "#%02x%02x%02x" % (b[2], b[1], b[0])
    osc = hexa(mez(ti, ap))
    esp = hb * .28
    for q in range(n):
        col = osc if ap and q % 2 else ti
        yb = y + hb + baja - a.shape[0]
        if v:
            _pega(f, a, (W - a.shape[1]) / 2, yb, col)
        else:
            x = -((q % 2) * (a.shape[1] + esp) * .5)
            while x < W:
                _pega(f, a, x, yb, col)
                x += a.shape[1] + esp
        y += paso
    for q, it in enumerate(s.get("ventanas", [])):
        en = it.get("en", 0)
        if i < en:
            continue
        w = it.get("w", .70 if v else .34) * W
        h = w / it.get("proporcion", 1.7)
        im = _ventana(R, it, i, w, h, en)
        _pon(f, im, it.get("x", .5) * W - w / 2, it.get("y", .2 + .2 * q) * H - h / 2)
    p = s.get("pie")
    if p and i >= p.get("en", 0):
        al = .046 * u
        bh = int(al * 2.8)
        yb = int(H * (.80 if v else .86))
        cv2.rectangle(f, (0, yb), (W, yb + bh), PE.hex2bgr(fo), -1)
        _pinta(f, p["t"], W / 2, yb + bh / 2 + al / 2, al, _fu(s, "pieletra", "negrita"), ti, 1, "c", W * .86)
    return f


def _sastre(w, h, d):
    """Máscara con borde de tijera dentada."""
    m = np.zeros((h, w), np.uint8)
    nx, ny = max(4, int(round(w / d / 2))), max(3, int(round(h / d / 2)))
    P = []
    for q in range(nx):
        P += [(q * w / nx, d), ((q + .5) * w / nx, 0)]
    for q in range(ny):
        P += [(w - d, q * h / ny + d * (q == 0)), (w, (q + .5) * h / ny)]
    for q in range(nx):
        P += [(w - q * w / nx, h - d), (w - (q + .5) * w / nx, h)]
    for q in range(ny):
        P += [(d, h - q * h / ny - d * (q == 0)), (0, h - (q + .5) * h / ny)]
    cv2.fillPoly(m, [np.int32(np.round(P))], 255, cv2.LINE_AA)
    return m


def pj_corrido(R, s, i, k):
    """filas: [{"t", "en", "acento", "src", "x"}]: cada palabra llena su renglón, se repite y corre; la ventana va cosida encima."""
    fo, ti, ac = _piel(dict({"piel": "papel"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    L = s["filas"]
    fu = _fu(s, "fuerte", "condensada")
    paso = H * .96 / max(len(L), 7 if v else 5)
    al = paso * .80
    y = (H - paso * len(L)) / 2 + (paso - al) / 2
    for q, r in enumerate(L):
        en = r.get("en", 0)
        if i >= en:
            a, baja, hb = _mide(r["t"], al, fu, 0, W * .92 if v else None)
            esp = al * .30
            av = a.shape[1] + esp
            vel = r.get("vel", s.get("vel", .055)) * u / 24.0 * (24.0 / R.fps) * (1 if q % 2 else -1)
            x = ((r.get("desde", .04) * W + vel * (i - en)) % av) - av
            o = _sale(i, en, 4)
            while x < W:
                _pega(f, a, x, y + q * paso + (al + hb) / 2 + baja - a.shape[0], ac if r.get("acento") else ti, o)
                x += av
    for q, r in enumerate(L):
        en = r.get("v_en", r.get("en", 0) + 10)
        if r.get("src") or r.get("srcs"):
            if i < en:
                continue
            h = int(paso * r.get("h", .98))
            w = int(h * r.get("proporcion", 1.75))
            m = _sastre(w, h, max(5, h * .075)).astype(np.float32)[..., None] / 255.0
            X, Y = int(r.get("x", .7 if q % 2 == 0 else .25) * W - w / 2), int(y + q * paso + al / 2 - h / 2)
            x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
            im = _ventana(R, r, i, w, h, en).astype(np.float32)
            c, mm = im[y0 - Y:y1 - Y, x0 - X:x1 - X], m[y0 - Y:y1 - Y, x0 - X:x1 - X]
            b = f[y0:y1, x0:x1].astype(np.float32)
            f[y0:y1, x0:x1] = (b + (c - b) * mm + .5).astype(np.uint8)
    return f


# ------------------------------------------------------------------ 4 · interrupciones
def pj_cargos(R, s, i, k):
    """src (retrato fijo), rotulo, lista [..]. La lista rueda completa dentro del plano; `lento` marca cuántos cuadros por renglón."""
    fo, ti, ac = _piel(dict({"piel": "papel", "fondo": "#fbfaf6"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    v = PE.fmt(W, H) != "h"
    w = s.get("w", .36 * W / u if v else .62) * u
    h = w / s.get("proporcion", .86)
    X, Y = (x0 * .9, H * .44 - h / 2) if v else (x0 + .06 * W, H * .46 - h / 2)
    _pon(f, _ventana(R, dict(s, empuje=0), i, w, h), X, Y)
    if s.get("rotulo"):
        _pinta(f, s["rotulo"], X, Y + h + .085 * u, .046 * u, _fu(s, "fuerte", "negrita"), ti, 1, "l", w)
    al = s.get("alto", .036) * u
    fu = _fu(s, "dato", "media")
    cx = (X + w + x1) / 2 if v else W * .70
    aw = (x1 - X - w - .05 * u) if v else W * .40
    bl, tot = [], 0
    for t in s["lista"]:
        r = _corta(t, aw, al, fu)
        bl.append((r, tot))
        tot += al * (1.45 * len(r) + 1.35)
    vis = H * (.72 if v else .86)
    p = PE.clamp(i / float(max(1, s["dur"] - 1 - s.get("reposo", 10))))
    fin = H * .5 + al - tot if s.get("queda", True) else H * .5 - vis / 2 - tot      # el último renglón se queda al centro
    y = PE.lerp(H * .5 + vis / 2, fin, p)
    for q, (r, d) in enumerate(bl):
        for q2, t in enumerate(r):
            yy = y + d + al * 1.45 * q2
            b = min((yy - (H * .5 - vis / 2)) / (al * 2.5), ((H * .5 + vis / 2) - yy) / (al * 2.5))
            if b > 0:
                _pinta(f, t, cx, yy + al, al, fu, ac if q in s.get("marca", []) else ti, PE.clamp(b), "c")
    return f


def _rayas(f, x0, x1, y, al, col):
    p = al * 1.15
    n = int((x1 - x0) / p)
    c = PE.hex2bgr(col)
    for q in range(n):
        a = x0 + q * p
        cv2.fillPoly(f, [np.int32([(a + al * .42, y), (a + al * .95, y), (a + al * .53, y + al), (a, y + al)])], c, cv2.LINE_AA)


def pj_aviso(R, s, i, k):
    """caida (cuadros de barras rotas), barras (cuadros de barras fijas), tarjetas [{"lineas": [[texto, escala]], "en", "sello"}]."""
    fo, ti, ac = _piel(dict({"fondo": "#0b0c0c", "tinta": "#ffffff", "acento": "#f28c1e"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    bw = (.74 if v else .62) * W
    x0, x1 = (W - bw) / 2, (W + bw) / 2
    ya, yb = (.27 * H, .73 * H) if v else (.20 * H, .80 * H)
    g = max(5, int(.013 * u))
    cai, bar = s.get("caida", 6), s.get("barras", 14)
    rng = np.random.RandomState((PE.hash_estable("aviso%d" % (i // 3)) + s.get("seed", 0)) % (2 ** 31))
    if i < cai + bar:
        cols = s.get("carta", ["#d8d6cf", "#dcd06a", "#6cc4c9", "#5faf69", "#c8638f", "#bf4636", "#35407f"])
        b0, b1 = (0, H) if i < cai else (int(ya + g * 2.2), int(yb - g * 1.2))
        for q, c in enumerate(cols):
            f[b0:b1, int(q * W / len(cols)):int((q + 1) * W / len(cols))] = PE.hex2bgr(c)
        al = .042 * u
        fu = _fu(s, "dato", "mono")
        t = s.get("letrero", "SEÑAL INTERRUMPIDA")
        a, bj, hb = _mide(t, al, fu, 0, bw * .92)
        m = int(al * .9)
        cy = H // 2
        cv2.rectangle(f, (int(W / 2 - a.shape[1] / 2 - m), int(cy - hb / 2 - m)), (int(W / 2 + a.shape[1] / 2 + m), int(cy + hb / 2 + m)), PE.hex2bgr(fo), -1)
        _pega(f, a, W / 2 - a.shape[1] / 2, cy + hb / 2 + bj - a.shape[0], ti)
        if i < cai:                                                  # la señal se rompe: bandas corridas y nieve (sin destello)
            y = 0
            while y < H:
                hh = int(rng.randint(3, 34) * H / 900.0) + 1
                f[y:y + hh] = np.roll(f[y:y + hh], int(rng.randn() * .10 * W), axis=1)
                if rng.rand() < .55:
                    f[y:y + hh] = cv2.convertScaleAbs(f[y:y + hh], alpha=.16)
                y += hh
            ru = rng.randint(0, 46, (H // 2 + 1, W // 2 + 1), np.uint8)
            ru = cv2.resize(ru, (W, H), interpolation=cv2.INTER_NEAREST)
            f[:] = cv2.add(f, cv2.merge([ru] * 3))
            f[::3] = (f[::3] * .6).astype(np.uint8)
            return f
    else:
        T = [t for t in s["tarjetas"] if i >= t.get("en", 0)]
        t = T[-1] if T else s["tarjetas"][0]
        fu = _fu(s, "fuerte", "ancha")
        L = [(l, 1.0) if isinstance(l, str) else tuple(l) for l in t["lineas"]]
        als = []
        for txt, z in L:
            a, _, hb = _mide(txt, .062 * u * z, fu, 0, bw)
            als.append(hb)
        sello = t.get("sello")
        hs = .15 * u if sello else 0
        tot = sum(als) + .046 * u * (len(L) - 1) + (hs + .07 * u if sello else 0)
        y = (ya + yb) / 2 - tot / 2
        for (txt, z), hb in zip(L, als):
            _pinta(f, txt, W / 2, y + hb, .062 * u * z, fu, ti, 1, "c", bw)
            y += hb + .046 * u
        if t.get("rotulo"):
            r = " · ".join(["", t["rotulo"], ""]).strip()
            _pinta(f, r, W / 2, ya + g * 2.2 + .055 * u, .024 * u, _fu(s, "dato", "mono"), ac, 1, "c", tr=.3)
        if sello:
            y += .024 * u
            if i >= t.get("sello_en", t.get("en", 0)):
                _pinta(f, sello, W / 2, y + hs, hs, _fu(s, "sello_fuente", "condensada"), ac, 1, "c", bw)
            else:
                cv2.rectangle(f, (int(W / 2 - .09 * u), int(y + hs / 2)), (int(W / 2 + .09 * u), int(y + hs / 2) + max(1, int(.004 * u))), PE.hex2bgr(ac), -1)
    _rayas(f, x0, x1, ya, g, ac)
    _rayas(f, x0, x1, yb, g, ac)
    q, e, gr = int(.05 * u), .06 * u, max(1, int(.0025 * u))         # esquinas
    ey0, ey1 = int(.13 * H if v else .07 * H), int(.87 * H if v else .93 * H)
    c = (92, 92, 92)
    for X, sx in ((int(e), 1), (int(W - e), -1)):
        for Y, sy in ((ey0, 1), (ey1, -1)):
            cv2.line(f, (X, Y), (X + sx * q, Y), c, gr)
            cv2.line(f, (X, Y), (X, Y + sy * q), c, gr)
    yb_ = ((i * .011 + .1) % 1.25 - .12) * H                          # banda de barrido, muy baja
    m = np.exp(-((np.arange(H) - yb_) / (.035 * H)) ** 2)[:, None, None] * 20
    f = np.clip(f.astype(np.float32) + m, 0, 255)
    f[::3] *= .88
    return f.astype(np.uint8)


# ------------------------------------------------------------------ 5 · firma y posdata
def pj_firma(R, s, i, k):
    """silencio (cuadros de toma sin texto), frase [palabras], tiempos, linea (true) o apilada (true)."""
    fo, ti, ac = _piel(s)
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    if s.get("src"):
        im = _ventana(R, s, i, W, H)
        en0 = s.get("silencio", 24)
        o = PE.lerp(1.0, 1 - s.get("oscurece", .45), PE.clamp((i - en0 + 10) / 14.0))
        f = cv2.convertScaleAbs(im, alpha=float(o))
    P = s["frase"] if isinstance(s["frase"], list) else s["frase"].split()
    T = s.get("tiempos") or [s.get("silencio", 24) + 5 * q for q in range(len(P))]
    n = sum(1 for t in T if i >= t)
    if not n:
        return f
    fu = _fu(s, "fuerte", "ancha")
    al = s.get("alto", .13 if v else .15) * u
    y = s.get("y", .60 if v else .62) * H
    if s.get("apilada"):
        aw = (.72 if v else .34) * W
        for q, p in enumerate(P[:n]):
            a, bj, hb = _a_ancho(p, aw, fu, maxh=.27 * u)
            _pega(f, a, W / 2 - a.shape[1] / 2, y + hb + bj - a.shape[0], ti)
            y += hb * 1.16
    else:
        t = " ".join(P)
        a, bj, hb = _mide(t, al, fu, -.02, W * .84)
        z = hb / _tinta("H", 200, fu, -.02)[2] * 200
        x = W / 2 - a.shape[1] / 2
        b, bj, _ = _tinta(" ".join(P[:n]), z, fu, -.02)
        _pega(f, b, x, y + bj - b.shape[0], ti)
        if s.get("linea", True) and i >= T[-1] + 6:
            p = PE.EASE["out"](PE.clamp((i - T[-1] - 5) / 10.0))
            cv2.rectangle(f, (int(x), int(y + .075 * u)), (int(x + a.shape[1] * p), int(y + .075 * u) + max(2, int(.007 * u))), PE.hex2bgr(ac), -1)
    return f


def pj_posdata(R, s, i, k):
    """ah, teclea, cambio (cuadro en que se limpia), red, cuenta [2 renglones], enlace, promesa, miniaturas [..]."""
    fo, ti, ac = _piel(dict({"piel": "papel"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    v = PE.fmt(W, H) != "h"
    fu, mo = _fu(s, "fuerte", "ancha"), _fu(s, "dato", "mono")
    c = s.get("cambio", 48)
    if i < c:
        al = .165 * u
        yb = H * (.40 if v else .50)
        _pinta(f, s.get("ah", "Ah,"), x0, yb, al, fu, ti)
        t = s.get("teclea", "antes de que|se me olvide…")
        n = max(0, i - s.get("teclea_en", 14))
        for q, r in enumerate(t.split("|")):
            _pinta(f, r[:n], x0, yb + .15 * u + q * .068 * u, .036 * u, mo, ti)
            n = max(0, n - len(r))
        return f
    j = i - c
    pa = s.get("paso", 8)
    mm = s.get("miniaturas", [])
    izq = x0
    y = H * (.20 if v else .13)
    aw = (x1 - x0) if v else .46 * W
    if s.get("red"):
        al = .058 * u
        _pinta(f, s["red"], izq, y + al, al, fu, ti)
        y += al + .075 * u
    for q, r in enumerate(s.get("cuenta", [])):
        a, bj, hb = _mide(r, .070 * u, fu, 0, aw)
        if j >= pa * (1 + q):
            _pega(f, a, izq, y + hb + bj - a.shape[0], ac if q else ti)
        y += hb + .034 * u
    if s.get("enlace"):
        n = max(0, j - pa * 3) * 2
        _pinta(f, s["enlace"][:n], izq, y + .034 * u, .028 * u, mo, ti, 1, "l", aw)
        y += .10 * u
    en = pa * 5
    if s.get("promesa"):
        co = _fu(s, "promesa_fuente", "condensada")
        for r in s["promesa"].split("|"):
            a, bj, hb = _mide(r, .118 * u, co, 0, aw)
            if j >= en:
                _pega(f, a, izq, y + hb + bj - a.shape[0], ti, _sale(j, en, 3))
            y += hb + .040 * u
        y += .02 * u
    for q, it in enumerate(mm[:3]):
        e = en + pa + 5 * q
        if j < e:
            continue
        it = {"src": it} if isinstance(it, str) else ({"src": it} if isinstance(it, list) else it)
        if v:
            w = (aw - 2 * .02 * u) / 3
            _pon(f, _ventana(R, it, j, w, w * .62, e), izq + q * (w + .02 * u), y)
        else:
            w = .33 * W
            h = .235 * H
            _pon(f, _ventana(R, it, j, w, h, e), x1 - w, .115 * H + q * (h + .025 * H))
    return f


SHOTS = {n: globals()[n] for n in ("pj_marco", "pj_escalera", "pj_franjas", "pj_casillas", "pj_muro", "pj_corrido", "pj_cargos",
                                   "pj_aviso", "pj_firma", "pj_posdata")}
GFX, TRANS, POST = {}, {}, {}
