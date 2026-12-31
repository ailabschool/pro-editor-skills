"""pj_personajes: piezas para retratos de personaje de cine o anime narrados a la voz.

Medidas en ocho shorts verticales de una misma serie (139–155 s los largos). Cada pieza sale en dos o más episodios.

SHOT pj_marco      la frase rodea la imagen por sus cuatro lados, un lado por golpe de voz (la imagen cambia adentro)
     pj_escalera   lista visual en zigzag: ventana y rótulo por renglón; se suman y las tomas siguen vivas
     pj_franjas    3–4 tomas apaisadas corren a la vez y cada una recibe su frase cuando le toca
     pj_casillas   retícula 2×2 en la que una casilla de video se barre y deja la palabra
     pj_muro       una palabra repetida llena el cuadro; las ventanas caen encima
     pj_corrido    renglones distintos que corren de lado, con ventanas recortadas en zigzag de sastre
     pj_cargos     lista que rueda como créditos junto a un retrato fijo
     pj_titular    tomas que cambian solas y un titular que se arma palabra por palabra, en diez plantillas y once letras
     pj_pila       fotos con marco que caen una sobre otra
     pj_mosaico    las caras llenan la pantalla en desorden
     pj_firma      silencio, y la frase de la serie sobre la última toma
     pj_posdata    papel claro: «Ah,» y lo que faltaba decir (cuenta y videos)

Comunes a todas: `fondo`, `tinta`, `acento` (hex) o `piel` ("noche", "papel", "hielo", "sol"); `fuerte`, `suave`, `dato`
(fuentes: condensada, ancha, negrita, serif, cursiva, mono o cualquiera del motor). Los tiempos (`en`) son cuadros locales.
Una ventana (`src`) es "clip.mp4", ["clip.mp4", segundo] o {"src", "in", "foco": [x, y], "zoom", "look"}; con `srcs` lleva
varias y cambia sola cada `cambia` cuadros. Tamaños en fracción del lado corto; el texto se queda en el área segura.
"""
import os
import re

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
        paso = min((y1 - y0) / n, (.47 if s.get("llena") and n < 4 else .40) * u)
        h = paso * .80
        w = min(h * s.get("proporcion", 1.62), .54 * (x1 - x0))
        top = y0 + max(0, (y1 - y0 - paso * n) * (.5 if s.get("llena") else .4))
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
    if s.get("fuerte") in ("editorial", "cursiva", "condensada"):         # letra angosta: necesita más cuerpo
        al *= 1.35
    for q, it in enumerate(I):
        en = it.get("en", 0)
        if v:
            tot = s.get("ocupa", .74) * H / n
            h, w, X, Y = tot - al * 2.5, W, 0, .045 * H + q * tot
        else:
            ga = .012 * W
            w = (W - ga * (n - 1)) / n
            h, X, Y = .69 * H, q * (w + ga), .06 * H
        if s.get("entran") and q and i < en:                      # cada franja llega con su frase, de lado
            continue
        if s.get("entran") and q and i - en < 6:
            e_ = 1 - PE.EASE["out"](PE.clamp((i - en + 1) / 6.0))
            X, Y = (X + (1 if q % 2 else -1) * e_ * W * .3, Y) if v else (X, Y + e_ * H * .25)
        im = _ventana(R, dict(it, empuje=.10), i, w, h, 0)
        if i < en and s.get("apaga", .45) > 0:                      # la que aún no se nombra va más baja
            im = cv2.convertScaleAbs(im, alpha=1 - s.get("apaga", .45))
        _pon(f, im, X, Y)
        if i >= en and it.get("t"):
            ws = it["t"].split()
            m = min(len(ws), (i - en) // max(1, it.get("cada", 7)) + 1)
            _parrafo(f, it["t"], X + w / 2, Y + h + al * .62, al, fu, ac if it.get("acento") else ti, min(w * .94, x1 - x0), 1, "c", 1.4, m)
    return f


def _deriva(f, s, i, k=.045):
    """Empuje lento de todo el cuadro: de 1 a 1+k a lo largo del plano, hacia `deriva_a` [x, y]. Para que una pieza de papel no se quede quieta."""
    d = s.get("deriva", 0)
    if not d:
        return f
    H, W = f.shape[:2]
    z = 1 + (k if d is True else d) * PE.clamp(i / float(max(1, s["dur"] - 1)))
    cx, cy = s.get("deriva_a", [.5, .5])
    M = np.float32([[z, 0, (1 - z) * cx * W], [0, z, (1 - z) * cy * H]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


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
        ll = i - q * s.get("cada_casilla", 4) if s.get("entran") else 99
        if ll < 0:
            continue
        ee = PE.EASE["out"](PE.clamp((ll + 1) / 6.0))          # cada casilla sube a su lugar, una tras otra
        Y += (1 - ee) * lh * .22
        if p < 1:
            im = _ventana(R, dict(it, empuje=it.get("empuje", .10 if s.get("entran") else .035)), i, lw, lh)
            if ee < 1:
                im = cv2.addWeighted(im, ee, np.full_like(im, 235), 1 - ee, 0)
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
    return _deriva(f, s, i)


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


# ------------------------------------------------------------------ 4 · lista que rueda
def pj_cargos(R, s, i, k):
    """src (retrato fijo), rotulo, lista [..]. La lista rueda completa dentro del plano; `lento` marca cuántos cuadros por renglón.
    "vivo": true → la toma va grande y cambia con cada renglón (corte con barrido), el renglón que toca crece y los demás se apagan."""
    if s.get("vivo"):
        return _cargos_vivos(R, s, i)
    fo, ti, ac = _piel(dict({"piel": "papel", "fondo": "#fbfaf6"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    v = PE.fmt(W, H) != "h"
    w = s.get("w", (.42 if s.get("srcs") else .36) * W / u if v else .62) * u
    h = w / s.get("proporcion", .86)
    X, Y = (x0 * .9, H * .44 - h / 2) if v else (x0 + .06 * W, H * .46 - h / 2)
    P = s.get("srcs")
    if P:                                              # la foto cambia mientras la lista rueda
        t = max(1, s["dur"] // len(P))
        q = min(len(P) - 1, i // t)
        _pon(f, _ventana(R, dict(P[q], empuje=.03), i, w, h, q * t), X, Y)
    else:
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


def _cargos_vivos(R, s, i):
    fo, ti, ac = _piel(dict({"piel": "papel", "fondo": "#fbfaf6"}, **s))
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    x0, y0, x1, y1 = _seg(R)
    v = PE.fmt(W, H) != "h"
    if v:
        w, h = x1 - x0, H * .44
        X, Y = x0, y0 + .01 * H
        cx, aw, lt, lb = W / 2.0, (x1 - x0) * .94, Y + h + .13 * u, min(H * .93, Y + h + .13 * u + H * .26)
    else:
        h = H * .70; w = h * 1.0
        X, Y = x0 + .01 * W, (H - h) / 2
        cx, aw, lt, lb = (X + w + x1) / 2.0, x1 - X - w - .06 * W, H * .08, H * .92
    al = s.get("alto", .050 if v else .040) * u
    fu, ff = _fu(s, "dato", "media"), _fu(s, "fuerte", "negrita")
    bl, tot = [], 0
    for t in s["lista"]:
        r = _corta(t.replace("|", " "), aw, al * 1.3, ff)
        bl.append((r, tot, al * 1.3 * 1.25 * len(r)))
        tot += al * 1.3 * 1.25 * len(r) + al * 1.1
    N = len(bl); Fy = (lt + lb) / 2.0
    cen = [d + hh / 2.0 for _, d, hh in bl]
    T = max(1, s["dur"] - 1 - s.get("reposo", 8))
    pasos = s.get("tiempos") or [int(round(T * q / float(N))) for q in range(N)]      # cuadro en que entra cada renglón
    q = max(0, sum(1 for t in pasos if i >= t) - 1)
    lf = i - pasos[q]
    e = PE.EASE["out"](PE.clamp((lf + 1) / 7.0))
    c0 = cen[q - 1] if q else cen[0] - al * 3
    y = Fy - PE.lerp(c0, cen[q], e)                              # la lista sube a saltos: el renglón que toca queda al centro
    P = s.get("srcs") or [s]                                     # la toma cambia con cada renglón
    sp = P[q % len(P)]
    sp = dict(sp if isinstance(sp, dict) else {"src": sp}, empuje=.10)
    im = _ventana(R, sp, i, w, h, pasos[q] - (0 if q < len(P) else 12))
    if lf < 3 and q:                                             # barrido de tres cuadros en el corte
        im = cv2.blur(im, (int(w * (.10, .05, .02)[lf]) | 1, 1))
    _pon(f, im, X, Y)
    if s.get("rotulo"):
        _pinta(f, s["rotulo"], X, Y + h + .062 * u, .040 * u, ff, ti, .8, "l", w)
    _pinta(f, "%d / %d" % (q + 1, N), X + w, Y + h + .062 * u, .034 * u, fu, ti, .55, "r", w)
    for n, (r, d, hh) in enumerate(bl):
        if n > q:
            continue
        act = n == q
        esc = PE.lerp(1.0, 1.3, e) if act else (PE.lerp(1.3, 1.0, e) if n == q - 1 else 1.0)
        for q2, t in enumerate(r):
            yy = y + d + al * 1.3 * 1.25 * q2 + al * 1.3
            if yy < lt - al or yy > lb + al:
                continue
            b = min((yy - lt + al) / (al * 2.0), (lb + al - yy) / (al * 2.0))
            op = PE.clamp(b) * (1.0 if act else PE.lerp(1.0, .34, e) if n == q - 1 else .34)
            _pinta(f, t, cx, yy, al * esc, ff if act or n == q - 1 else fu, ac if (act and n in s.get("marca", [])) else ti, op, "c")
    return _deriva(f, dict(s, deriva=s.get("deriva", .03)), i)


# ------------------------------------------------------------------ 5 · firma y posdata
def pj_firma(R, s, i, k):
    """silencio (cuadros de toma sin texto), frase [palabras], tiempos, linea (true) o apilada (true)."""
    fo, ti, ac = _piel(s)
    f, W, H, u = _lienzo(R, fo), R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    if s.get("src"):
        if sum(PE.hex2bgr(ti)) < 380:
            ti = s.get("tinta_toma", "#fff9ec")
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
        aw, mx = (.72 if v else .34) * W, .27 * u
        al = sum(_a_ancho(p, aw, fu, maxh=mx)[2] * 1.16 for p in P)
        y = min(y, H * .88 - al) if al < H * .62 else H * .26
        mx *= min(1, H * .62 / al)
        for q, p in enumerate(P[:n]):
            a, bj, hb = _a_ancho(p, aw, fu, maxh=mx)
            _pega(f, a, W / 2 - a.shape[1] / 2, y + hb + bj - a.shape[0], ti)
            y += hb * 1.16
    else:
        t = " ".join(P)
        a, bj, hb = _mide(t, al, fu, -.02, W * .84)
        z = hb / _tinta("H", 200, fu, -.02)[2] * 200
        x = W / 2 - a.shape[1] / 2
        b, bj, _ = _tinta(" ".join(P[:n]), z, fu, -.02)
        _pega(f, b, x, y + bj - b.shape[0], ti)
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


# ------------------------------------------------------------------ 6 · titulares sobre la toma
TIPO = {"tiza": _fd("CoveredByYourGrace.ttf"), "pincel": _fd("PermanentMarker-Regular.ttf"), "gotica": _fd("mg", "unifrakturcook_UnifrakturCook-Bold.ttf"),
        "maquina": _fd("gt", "IBMPlexMono-Medium.ttf")}
_MARCAS = {"*": "fuerte", "~": "tiza", "#": "gotica", "[": "contorno", "{": "relleno", "`": "maquina", "%": "inverso", "+": "media"}
_CIERRA = {"[": "]", "{": "}"}
#            toma (x, y, w, h) o None = a sangre · caja del texto · alinea · arriba/centro/abajo · degradado
PLANT = {"v": {"abajo": (None, (.07, .50, .86, .37), "l", 1, "abajo"), "arriba": (None, (.07, .085, .86, .34), "l", 0, "arriba"),
               "centro": (None, (.07, .30, .86, .40), "c", .5, "todo"), "detras": (None, (.05, .085, .90, .80), "c", 0, "arriba"),
               "banda": ((0, .27, 1, .33), (.07, .625, .86, .28), "l", 0, None), "bandabaja": ((0, .47, 1, .35), (.07, .12, .86, .32), "l", 1, None),
               "ventana": ((.10, .30, .80, .32), (.10, .645, .80, .26), "l", 0, None), "ventanabaja": ((.10, .50, .80, .33), (.10, .13, .80, .34), "l", 1, None),
               "lomo": ((.27, .20, .66, .40), (.10, .625, .83, .28), "l", 0, None), "estirado": (None, (.03, .07, .94, .86), "c", .5, "todo")},
         "h": {"abajo": (None, (.055, .40, .62, .50), "l", 1, "abajo"), "arriba": (None, (.055, .09, .62, .50), "l", 0, "arriba"),
               "centro": (None, (.14, .20, .72, .60), "c", .5, "todo"), "detras": (None, (.05, .07, .90, .86), "c", 0, "arriba"),
               "banda": ((.40, 0, .60, 1), (.045, .16, .32, .68), "l", .5, None), "bandabaja": ((0, 0, .60, 1), (.635, .16, .32, .68), "l", .5, None),
               "ventana": ((.43, .13, .52, .74), (.05, .15, .34, .70), "l", .5, None), "ventanabaja": ((.05, .13, .52, .74), (.61, .15, .34, .70), "l", .5, None),
               "lomo": ((.50, .10, .45, .80), (.05, .15, .34, .70), "l", .5, None), "estirado": (None, (.02, .05, .96, .90), "c", .5, "todo")}}
_PAP, _TAPA = {}, {}
CAMARA = ("entra", "der", "sale", "sube", "izq", "entra", "sale", "quieta")


def _papelado(R, col):
    """Papel con fibra y una luz diagonal muy leve."""
    k = (R.W, R.H, col)
    if k not in _PAP:
        g = np.random.default_rng(7)
        n = cv2.GaussianBlur(g.normal(0, 1, (R.H, R.W)).astype(np.float32), (0, 0), 1.1) * 4.2
        n += cv2.resize(cv2.GaussianBlur(g.normal(0, 1, (R.H // 8 + 1, R.W // 8 + 1)).astype(np.float32), (0, 0), 3), (R.W, R.H)) * 12
        yy, xx = np.mgrid[0:R.H, 0:R.W].astype(np.float32)
        d = (xx / R.W * .8 + yy / R.H)
        n += np.interp(d, [.25, .55, .56, .95, .96, 1.8], [0, 0, -7, -7, 0, 0]).astype(np.float32)
        _PAP[k] = np.clip(np.float32(PE.hex2bgr(col)) + cv2.GaussianBlur(n, (0, 0), 1.0)[..., None], 0, 255).astype(np.uint8)
    return _PAP[k].copy()


def _fondo(R, s, fo):
    return _papelado(R, fo) if s.get("piel") == "papel" or s.get("textura") else _lienzo(R, fo)


def _rebana(t, q=0):
    """Marcas del texto: *fuerte* ~tiza~ #gótica# [contorno] {relleno} `máquina` %inverso% +media+; _acento_, ^detrás^, =subraya=, -tacha-. Se anidan. `/` baja de renglón."""
    filas = []
    for ren in t.split("/"):
        L, pila, w = [], [], ""

        def suelta():
            nonlocal w
            if w:
                L.append((w, tuple(pila)))
                w = ""
        for q, c in enumerate(ren.strip()):
            fin = next((a for a in reversed(pila) if _CIERRA.get(a, a) == c), None)
            borde = q == 0 or ren.strip()[q - 1] in " *~#[{`%+_^=-" or q == len(ren.strip()) - 1 or ren.strip()[q + 1] in " *~#]}`%+_^=-.,;:?!"
            if fin and borde:
                suelta()
                pila.remove(fin)
            elif (c in _MARCAS or c in "_^=-") and borde:
                suelta()
                pila.append(c)
            elif c == " ":
                suelta()
            else:
                w += c
        suelta()
        if L:
            filas.append(L)
    return filas


def _palabras(t):
    return [w for f in _rebana(t) for w, _ in f]


def _brilla(f, a, x, y, col, px, al):
    """Halo de luz: suma, no tapa."""
    H, W = f.shape[:2]
    m = int(px * 3)
    b = cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT, value=0).astype(np.float32) / 255
    b = cv2.GaussianBlur(b, (0, 0), px) * .75 + cv2.GaussianBlur(b, (0, 0), px * .35) * .5
    x, y = int(round(x)) - m, int(round(y)) - m
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + b.shape[1]), min(H, y + b.shape[0])
    if x1 > x0 and y1 > y0:
        r = f[y0:y1, x0:x1].astype(np.float32)
        f[y0:y1, x0:x1] = np.clip(r + b[y0 - y:y1 - y, x0 - x:x1 - x, None] * np.float32(PE.hex2bgr(col)) * al, 0, 255).astype(np.uint8)


def _aspecto(im, lk, fo, ti, ac):
    """Looks de la familia: umbral, umbralrojo, duo, noche, tubo. Cualquier otro pasa al motor."""
    if not lk or lk == "color":
        return im
    if lk in ("umbral", "umbralrojo"):
        g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.6).astype(np.float32)
        loc = cv2.GaussianBlur(g, (0, 0), im.shape[1] / 14.0)
        m = np.clip((g - (.55 * loc + .45 * np.percentile(g, 60))) / 5.0 + .5, 0, 1)[..., None]
        c1, c0 = (np.float32((250, 252, 252)), np.float32((8, 8, 8))) if lk == "umbral" else (np.float32(PE.hex2bgr(ac)), np.float32((8, 6, 6)))
        return (c0 + (c1 - c0) * m).astype(np.uint8)
    if lk == "duo":
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        g = np.clip((g - np.percentile(g, 3)) / max(.15, np.percentile(g, 98) - np.percentile(g, 3)), 0, 1)
        a = np.float32(PE.hex2bgr(ac))
        T = np.stack([np.interp(np.arange(256) / 255, [0, .5, 1], [a[q] * .06, a[q] * .8, 255 - (255 - a[q]) * .45]) for q in range(3)], -1)
        return T[(g * 255).astype(np.uint8)].astype(np.uint8)
    if lk == "noche":
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32)
        return np.clip((im * .45 + g * .55) * np.float32([.82, .70, .62]), 0, 255).astype(np.uint8)
    if lk == "tubo":
        h, w = im.shape[:2]
        r = PE.rgb_split(im, max(1, w // 360)).astype(np.float32)
        r[::3] *= .72
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.maximum(np.abs(xx / w * 2 - 1) ** 5 + np.abs(yy / h * 2 - 1) ** 7, 0)
        return (r * np.clip(1.25 - d * 1.35, 0, 1.08)[..., None]).clip(0, 255).astype(np.uint8)
    return PE.grade(im, lk)


def _planos(s, i):
    """Qué plano toca en el cuadro i, y desde cuándo. Sin `dur`, se reparten el tiempo parejo."""
    P = s["planos"]
    D = [p.get("dur") if isinstance(p, dict) else None for p in P]
    li = s["dur"] - sum(d or 0 for d in D)
    n0 = sum(d is None for d in D)
    a = 0
    for q, d in enumerate(D):
        d = d or max(1, li // max(1, n0))
        if i < a + d or q == len(P) - 1:
            return q, a, _spec(P[q]), d
        a += d


def _toma(R, s, i, w, h, fo, ti, ac, mascara=False):
    q, a, e, d = _planos(s, i)
    lf = i - a
    t = PE.clamp(lf / float(max(8, d)))
    mv = e.get("cam") or CAMARA[(q + s.get("cam0", 0)) % len(CAMARA)]      # cada plano se mueve distinto que el anterior
    fz = s.get("fuerza_cam", 1.0)
    z, dx, dy = {"entra": (1.03 + .11 * t, 0, 0), "sale": (1.15 - .11 * t, 0, 0), "izq": (1.10, .07 * (.5 - t), 0), "der": (1.10, .07 * (t - .5), 0),
                 "sube": (1.10, 0, .06 * (.5 - t)), "quieta": (1.0 + .02 * t, 0, 0)}[mv]
    fo = e.get("foco", s.get("foco", [.5, .42]))
    it = dict(e, zoom=e.get("zoom", 1.0) * (1 + (z - 1) * fz), empuje=0, foco=[fo[0] + dx * fz, fo[1] + dy * fz])
    it.pop("look", None)
    im = _ventana(R, it, i, w, h, a)
    if q and lf < 3 and s.get("latigo", True):                    # el corte llega con un barrido de 3 cuadros, no con un salto de zoom
        kx = int(w * (.07, .035, .014)[lf]) | 1
        im = cv2.blur(im, (kx, 1))
    m = None
    if mascara and e.get("mascara"):
        m = _ventana(R, dict(it, src=e["mascara"]), i, w, h, a)[..., 0]
    lk = e.get("look", s.get("vira"))
    im = _aspecto(im, lk, fo, ti, ac)
    b = e.get("luz", s.get("luz", 1.0))
    return (np.clip(im.astype(np.float32) * b, 0, 255).astype(np.uint8) if b != 1 else im), m


def _bloque(R, s, f, i, caja, an, va, col, limpia=None, mask=None):
    """Arma el texto palabra por palabra dentro de la caja. `limpia` es la toma sin texto (para lo que va detrás)."""
    ti, ac = col
    W, H, u = R.W, R.H, PE.corto(R.W, R.H)
    X, Y, BW, BH = caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H
    FI = _rebana(s["texto"])
    if not FI:
        return
    chico = s.get("chico", .036 if W < H else .046) * u
    grande = s.get("grande", .215 if W < H else .25) * u
    F_ = {"fuerte": _fu(s, "fuerte", "negrita"), "suave": _fu(s, "suave", "media"), "media": F["media"], "contorno": _fu(s, "fuerte", "negrita"),
          "relleno": _fu(s, "fuerte", "negrita"), "inverso": _fu(s, "fuerte", "negrita"), **TIPO}
    if s.get("plantilla") == "estirado" and s.get("fuerte") in ("editorial", "cursiva"):      # una letra fina estirada no se lee
        F_["fuerte"] = F["condensada"]
    EST, n = [], 0
    for L in FI:
        r = []
        for w, m in L:
            v = next((_MARCAS[c] for c in m if c in _MARCAS), "suave")
            t = w.upper() if v in ("fuerte", "contorno", "relleno", "inverso") and s.get("mayus", True) else w
            r.append(dict(t=t, v=v, m=m, n=n, k={"suave": 0, "media": 0, "maquina": 0, "tiza": 1.15, "gotica": 1.45}.get(v, 1.0)))
            n += 1
        EST.append(r)
    # alto de cada renglón: los que llevan palabra grande llenan el ancho; los chicos van a tamaño fijo
    alto = []
    for r in EST:
        if any(p["k"] for p in r):
            an1 = sum((_mide(p["t"], 100, F_[p["v"]])[0].shape[1] * p["k"] if p["k"] else 0) for p in r) + 28 * (sum(1 for p in r if p["k"]) - 1)
            ch = sum(_mide(p["t"], chico, F_[p["v"]])[0].shape[1] + chico * .5 for p in r if not p["k"])
            alto.append(min(grande, (BW - ch) / an1 * 100))
        else:
            an1 = sum(_mide(p["t"], 100, F_[p["v"]])[0].shape[1] + 45 for p in r)
            alto.append(min(chico * (1.0 if len(EST) > 1 else 1.35), BW / an1 * 100))
    gran = [any(p["k"] for p in r) for r in EST]
    mi = lambda r: any(p["k"] and (p["t"] != p["t"].upper() or p["v"] in ("tiza", "gotica")) and re.search("[gjpqy]", p["t"]) for p in r)
    ga = [max(chico * .62, .20 * min(a, b)) + (.22 * b if any(p["v"] == "tiza" for p in r2) else .55 * b if any(p["v"] == "gotica" for p in r2) else 0) + (.36 * a if mi(r1) else 0) + (.17 * b if any(p["k"] and re.search("[ÁÉÍÓÚÑ]", p["t"]) for p in r2) else 0) + (.030 * u if any("=" in p["m"] for p in r1) else 0)
          for a, b, r1, r2 in zip(alto, alto[1:], EST, EST[1:])]
    tot = sum(alto) + sum(ga)
    if tot > BH:
        fi = sum(a for a, g in zip(alto, gran) if not g) + sum(ga)
        z = max(.35, (BH - fi) / max(1, tot - fi))
        alto = [a * z if g else a for a, g in zip(alto, gran)]
        tot = sum(alto) + sum(ga)
    if s.get("plantilla") == "estirado":
        z = BH / tot
        y = Y
    else:
        z, y = 1, Y + (BH - tot) * va
    TE = s.get("tiempos")
    for q, (r, al) in enumerate(zip(EST, alto)):
        an_ = []
        for p in r:
            al_ = al * p["k"] if p["k"] else (chico if gran[q] else al)
            p["a"], p["baja"], p["hb"] = _mide(p["t"], al_, F_[p["v"]])
            if s.get("plantilla") == "estirado" and p["k"]:
                p["a"] = cv2.resize(p["a"], (int(BW if len(r) == 1 else p["a"].shape[1]), max(2, int(p["a"].shape[0] * z))), interpolation=cv2.INTER_CUBIC)
                p["baja"], p["hb"] = p["baja"] * z, p["hb"] * z
            an_.append(p["a"].shape[1])
        es = al * .28 if all(p["k"] for p in r) else max(chico * .5, al * .16 if gran[q] else al * .45)
        tw = sum(an_) + es * (len(r) - 1)
        x = X + (BW - tw) * {"l": 0, "c": .5, "r": 1}[an]
        if s.get("escalon"):
            x = X + (BW - tw) * (q / max(1, len(EST) - 1))
        base = y + al * (z if gran[q] else 1)
        for p, w in zip(r, an_):
            en = (TE[p["n"]] if TE and p["n"] < len(TE) else p["n"] * s.get("cada", 5))
            lf = i - en
            if lf >= 0:
                _palabra(R, s, f, p, x, base, lf, i, ti, ac, u, limpia, mask)
            x += w + es
        y = base + (ga[q] * (z if s.get("plantilla") == "estirado" else 1) if q < len(ga) else 0)


def _tapada(R, s, p, base, x, en):
    """True si la figura cubriría más de un tercio de la palabra: entonces va por delante, porque detrás no se leería."""
    k = (id(s), p["n"], R.W, R.H)
    if k not in _TAPA:
        A = []
        for d in (4, 14, 24):
            m = _toma(R, s, min(s["dur"] - 1, en + d), R.W, R.H, "#000000", "#ffffff", "#ffffff", True)[1]
            if m is not None:
                y1, x0 = int(base), int(max(0, x))
                c = m[max(0, int(y1 - p["hb"])):max(1, y1), x0:x0 + p["a"].shape[1]]
                A.append(float(c.mean()) / 255 if c.size else 0)
        _TAPA[k] = bool(A) and max(A) > .36
    return _TAPA[k]


def _palabra(R, s, f, p, x, base, lf, i, ti, ac, u, limpia, mask):
    a, v = p["a"], p["v"]
    co = ac if "_" in p["m"] else ti
    yy, xx, al = base + p["baja"] - a.shape[0], x, 1.0
    apaga = 1 - .62 * PE.clamp((lf - 7) / 8.0) if "-" in p["m"] else 1.0      # lo que se desmiente se apaga solo; nunca se tacha
    if v in ("tiza",):                                            # se escribe de izquierda a derecha
        n = max(5, len(p["t"]) * 1.6)
        c = int(a.shape[1] * PE.clamp((lf + 1) / n))
        a = a.copy()
        a[:, c:] = 0
    elif p["k"]:
        en = s.get("entra", "barrido")
        if en == "parpadeo":                                      # prende como tubo: dos fallas y se queda
            al = (.9, .15, 1, .35, 1, .7)[lf] if lf < 6 else 1.0
        elif en == "sube":                                        # sale de una rendija, de abajo hacia arriba
            e = PE.EASE["out"](PE.clamp((lf + 1) / 6.0))
            if e < 1:
                c = int(a.shape[0] * e)
                a = np.vstack([a[a.shape[0] - c:], np.zeros((a.shape[0] - c, a.shape[1]), np.uint8)]) if c else a * 0
        elif en == "foco":                                        # llega desenfocada y cae en foco
            e = 1 - PE.EASE["out"](PE.clamp((lf + 1) / 6.0))
            al = PE.clamp((lf + 1) / 3.0)
            if e > .02:
                a = cv2.GaussianBlur(cv2.copyMakeBorder(a, 0, 0, 40, 40, cv2.BORDER_CONSTANT), (0, 0), max(.6, e * p["hb"] * .16))
                xx -= 40
        else:                                                     # barrido: entra de lado con estela y frena
            e = 1 - PE.EASE["out"](PE.clamp((lf + 1) / 5.0))
            al = PE.clamp((lf + 1) / 2.0)
            if e > .02:
                kx = int(e * p["hb"] * 1.6) | 1
                a = cv2.blur(cv2.copyMakeBorder(a, 0, 0, kx, kx, cv2.BORDER_CONSTANT), (kx, 1))
                xx -= kx + e * p["hb"] * .5
    else:
        al = _sale(i, i - lf, 3)
    if v == "contorno":
        g = max(2, int(round(p["hb"] * .028)))
        a = cv2.copyMakeBorder(a, g, g, g, g, cv2.BORDER_CONSTANT, value=0)
        a = cv2.subtract(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, 2 * g + 1))), a)
        xx, yy = xx - g, yy - g
    br = s.get("brillo", 0) if p["k"] else s.get("brillo", 0) * .4
    if v == "tiza":
        br = max(br, .75)
    if br and v not in ("inverso", "relleno"):
        _brilla(f, a, xx, yy, co, max(3, p["hb"] * .11), br * al * (.8 if co == ac else .5))
    if s.get("sombra", 0) and v != "inverso":
        g = cv2.GaussianBlur(cv2.copyMakeBorder(a, 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=0), (0, 0), max(3, u * .008))
        _pega(f, g, xx - 24, yy - 24 + u * .003, "#000000", s["sombra"] * al)
    if v in ("inverso", "relleno"):
        H, W = f.shape[:2]
        X0, Y0 = int(round(xx)), int(round(yy))
        x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(W, X0 + a.shape[1]), min(H, Y0 + a.shape[0])
        if x1 > x0 and y1 > y0:
            m = a[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0].astype(np.float32)[..., None] / 255 * al
            r = f[y0:y1, x0:x1].astype(np.float32)
            if v == "inverso":
                l = r.mean(-1, keepdims=True)
                c = np.where(l > 118, 8.0, 250.0) * np.ones(3, np.float32)
            else:
                e = s.get("relleno") or s["planos"][-1]
                g = _ventana(R, dict(_spec(e), empuje=.10), lf, a.shape[1], a.shape[0], 0).astype(np.float32)
                c = np.clip(g * s.get("aviva", 1.25) + 14, 0, 255)[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
                l = np.float32(PE.hex2bgr(ti)).mean()
                c = np.clip(c * .62, 0, 150) if l < 120 else np.clip(c * .8 + 60, 0, 255)      # clara sobre oscuro, oscura sobre papel
            f[y0:y1, x0:x1] = (r + (c - r) * m).astype(np.uint8)
            if v == "relleno":
                g = max(1, int(p["hb"] * .012))
                o = cv2.subtract(a, cv2.erode(a, np.ones((2 * g + 1, 2 * g + 1), np.uint8)))
                _pega(f, o, xx, yy, ti, al)
    else:
        _pega(f, a, xx, yy, co, al * apaga)
    if "^" in p["m"] and mask is not None and limpia is not None and not _tapada(R, s, p, base, x, i - lf):   # la persona vuelve encima
        m = mask.astype(np.float32)[..., None] / 255
        g = int(p["hb"] * .4)
        y0, y1 = max(0, int(base - p["hb"] - g)), min(f.shape[0], int(base + g))
        f[y0:y1] = (f[y0:y1] + (limpia[y0:y1].astype(np.float32) - f[y0:y1]) * m[y0:y1]).astype(np.uint8)


def _degrada(f, tipo, q):
    if not tipo or q <= 0:
        return f
    H = f.shape[0]
    y = np.linspace(0, 1, H, dtype=np.float32)
    g = {"abajo": np.interp(y, [.30, .85], [0, 1]), "arriba": np.interp(y, [.05, .55], [1, 0]), "todo": np.interp(y, [0, .25, .5, .75, 1], [.30, .50, .56, .50, .30])}[tipo].astype(np.float32)
    return (f.astype(np.float32) * (1 - q * g)[:, None, None]).astype(np.uint8)


def pj_titular(R, s, i, k):
    """planos (cambian solos) + texto con marcas, en una plantilla: abajo, arriba, centro, detras, banda, bandabaja, ventana, ventanabaja, lomo, estirado."""
    fo, ti, ac = _piel(s)
    W, H, u = R.W, R.H, PE.corto(R.W, R.H)
    v = "v" if PE.fmt(W, H) != "h" else "h"
    r, caja, an, va, de = PLANT[v][s.get("plantilla", "abajo")]
    if r is not None and s.get("caja_toma"):
        r = s["caja_toma"]
    an, va, caja = s.get("alinea", an), s.get("sube", va), s.get("caja", {}).get(v, caja) if isinstance(s.get("caja"), dict) else caja
    lim = mk = None
    if r is None:
        if sum(PE.hex2bgr(ti)) < 380:                             # tinta oscura sobre la toma no se lee: ahí el texto va en crema
            ti = s.get("tinta_toma", "#fff9ec")
        f, mk = _toma(R, s, i, W, H, fo, ti, ac, "^" in s.get("texto", ""))
        lim = f.copy() if mk is not None else None
        f = _degrada(f, s.get("degrade", de), s.get("vela", .70))
    else:
        f = _fondo(R, s, fo)
        w, h = r[2] * W, r[3] * H
        im, _ = _toma(R, s, i, w, h, fo, ti, ac)
        g = int(round(s.get("borde", 0) * u))
        gi = s.get("giro", 0)
        if gi:
            _foto(f, im, (r[0] + r[2] / 2) * W, (r[1] + r[3] / 2) * H, gi, s.get("borde_color", "#ffffff"), max(g, int(.010 * u)))
        else:
            _pon(f, im, r[0] * W, r[1] * H, s.get("borde_color", ti), g)
        L = s.get("lomo")
        if L and i >= L.get("en", 0):
            a, _, _ = _a_ancho(L["t"].upper(), h, _fu(s, "fuerte", "negrita"), maxh=.105 * u)
            a = cv2.rotate(a, cv2.ROTATE_90_COUNTERCLOCKWISE if v == "v" or L.get("sube") else cv2.ROTATE_90_CLOCKWISE)
            c = int(a.shape[0] * PE.clamp((i - L.get("en", 0) + 1) / 6.0))
            a = a.copy()
            a[:a.shape[0] - c] = 0
            _pega(f, a, r[0] * W - .022 * u - a.shape[1], r[1] * H + h - a.shape[0], L.get("color", ac))
    if s.get("texto"):
        _bloque(R, s, f, i, caja, an, va, (ti, ac), lim, mk)
    o = s.get("obra")
    if o:
        _pinta(f, o, W / 2 if v == "v" else W * .945, H * (.052 if v == "v" else .955), .0135 * u, F["negrita"], ti, .8, "c" if v == "v" else "r", W * .8, .22)
    return f


def pj_rafaga(R, s, i, k):
    """palabras [{"t", "en", "acento"}] + planos: una palabra enorme por golpe de voz y, con cada una, otra toma. Al final queda la última."""
    fo, ti, ac = _piel(s)
    W, H, u = R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    if sum(PE.hex2bgr(ti)) < 380:
        ti = s.get("tinta_toma", "#fff9ec")
    P = s["palabras"]
    n = max(0, sum(1 for p in P if i >= p["en"]) - 1)
    p, lf = P[n], i - P[n]["en"]
    S = dict(s, planos=[dict(_spec(s["planos"][q % len(s["planos"])]), dur=(P[q + 1]["en"] if q + 1 < len(P) else s["dur"]) - (P[q]["en"] if q else 0)) for q in range(len(P))])
    f, _ = _toma(R, S, i, W, H, fo, ti, ac)
    f = cv2.convertScaleAbs(f, alpha=s.get("luz", .5))
    if i < P[0]["en"]:
        return f
    fu = _fu(s, "fuerte", "condensada") if s.get("fuerte") not in ("editorial", "cursiva") else F["condensada"]
    bw, bh = W * (.92 if v else .80), H * (s.get("alto", .34) if v else .62)
    R_ = [r for r in p["t"].upper().split("|")]
    al = min(bh / (len(R_) * 1.12), min(bw / max(1, _mide(r, 100, fu)[0].shape[1]) * 100 for r in R_))
    y = H * s.get("y", .5) - al * 1.12 * len(R_) / 2 + al
    e = 1 - PE.EASE["out"](PE.clamp((lf + 1) / 4.0))
    for r in R_:
        a, bj, hb = _mide(r, al, fu)
        if s.get("alarga", 1.0) != 1.0:                           # letra alta y apretada, como cartel
            a = cv2.resize(a, None, fx=1, fy=s["alarga"], interpolation=cv2.INTER_CUBIC)
        x = W / 2 - a.shape[1] / 2
        if e > .02:
            kx = int(e * al * 1.2) | 1
            a = cv2.blur(cv2.copyMakeBorder(a, 0, 0, kx, kx, cv2.BORDER_CONSTANT), (kx, 1))
            x -= kx
        co = ac if p.get("acento") else ti
        if s.get("brillo"):
            _brilla(f, a, x, y + bj - a.shape[0], co, max(3, hb * .10), s["brillo"] * .7)
        _pega(f, a, x, y + bj - a.shape[0], co, PE.clamp((lf + 1) / 2.0))
        y += al * 1.12
    return f


def _foto(f, im, cx, cy, gi, borde, g, al=1.0):
    """Foto con marco, girada y con sombra."""
    im = cv2.copyMakeBorder(im, g, g, g, g, cv2.BORDER_CONSTANT, value=PE.hex2bgr(borde))
    h, w = im.shape[:2]
    H, W = f.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), gi, 1)
    M[:, 2] += (cx - w / 2, cy - h / 2)
    A = np.full((h, w), 255, np.uint8)
    m = cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR)
    p = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    d = g * 1.6
    so = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, d * .5], [0, 1, d]]), (W, H)), (0, 0), max(2, d)).astype(np.float32)[..., None] / 255
    r = f.astype(np.float32) * (1 - .45 * so * al)
    q = m.astype(np.float32)[..., None] / 255 * al
    f[:] = (r + (p - r) * q).astype(np.uint8)


def pj_pila(R, s, i, k):
    """fotos: [{"src", "en"}] que caen una sobre otra con marco; debajo, `texto` con marcas."""
    fo, ti, ac = _piel(s)
    W, H, u = R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    f = _fondo(R, s, fo)
    if s.get("tinte") and s.get("piel") != "papel":                # fondo oscuro del color de acento
        yy = np.linspace(1, .25, H, dtype=np.float32)[:, None, None]
        f = np.clip(f + np.float32(PE.hex2bgr(ac)) * .26 * yy, 0, 255).astype(np.uint8)
    P = ([(.36, .17, -5), (.66, .27, 4), (.33, .39, 3), (.66, .50, -4), (.45, .58, 6), (.60, .36, -7), (.38, .27, 8)] if v else
         [(.16, .27, -5), (.40, .24, 4), (.26, .58, 3), (.50, .55, -4), (.34, .42, 6), (.14, .62, -7), (.50, .34, 8)])
    w = s.get("ancho", .56 if v else .27) * W
    g = max(4, int(.011 * u))
    for q, it in enumerate(s["fotos"]):
        lf = i - it.get("en", q * 7)
        if lf < 0:
            continue
        x, y, gi = P[q % len(P)]
        e = PE.EASE["out"](PE.clamp((lf + 1) / 5.0))
        h = w / it.get("proporcion", 1.55)
        im = _aspecto(_ventana(R, it, i, w, h, it.get("en", q * 7)), it.get("look", s.get("vira")), fo, ti, ac)
        if e < 1:
            z = 1 + .35 * (1 - e)
            im = cv2.resize(im, None, fx=z, fy=z)
        _foto(f, im, x * W, y * H, gi * s.get("giro", 1), s.get("borde_color", "#f7f4ec"), g, PE.clamp((lf + 1) / 2.0))
    if s.get("texto"):
        _bloque(R, s, f, i, (.07, .74, .86, .17) if v else (.70, .18, .26, .64), "l", 1 if v else .5, (ti, ac))
    return f


def pj_mosaico(R, s, i, k):
    """Las casillas se llenan en desorden con caras y detalles; una franja central lleva el `texto`."""
    fo, ti, ac = _piel(s)
    W, H, u = R.W, R.H, PE.corto(R.W, R.H)
    v = PE.fmt(W, H) != "h"
    f = _fondo(R, s, fo)
    c, r = s.get("reticula", (4, 9) if v else (8, 5))
    fr = s.get("franja", r // 2) if s.get("texto") else -1
    C = [(x, y) for y in range(r) for x in range(c) if y != fr]
    o = np.random.default_rng(s.get("semilla", 3)).permutation(len(C))
    ll = s.get("llena", int(s["dur"] * .55))
    w, h = W / c, H / r
    for q, j in enumerate(o):
        en = int(ll * q / len(C))
        if i < en:
            continue
        x, y = C[j]
        it = dict(_spec(s["planos"][q % len(s["planos"])]))
        it["in"] = it.get("in", 0) + (q // len(s["planos"])) * .22
        it["zoom"] = it.get("zoom", 1) * (1, 1.35, 1.7)[q % 3]
        im = _ventana(R, it, i, int(np.ceil(w)), int(np.ceil(h)), en)
        im = _aspecto(im, s.get("vira"), fo, ti, ac)
        if i - en < 2:
            im = cv2.convertScaleAbs(im, alpha=1.0, beta=70)
        _pon(f, im, x * w, y * h)
    if s.get("texto"):
        _bloque(R, dict(s, grande=min(.6 * h / u, .2)), f, i, (.05, fr / r + .012, .90, 1.0 / r - .024), "c", .5, (ti, ac))
    return f


SHOTS = {n: globals()[n] for n in ("pj_marco", "pj_escalera", "pj_franjas", "pj_casillas", "pj_muro", "pj_corrido", "pj_cargos",
                                   "pj_titular", "pj_pila", "pj_mosaico", "pj_rafaga", "pj_firma", "pj_posdata")}
GFX, TRANS, POST = {}, {}, {}
