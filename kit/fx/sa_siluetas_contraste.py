"""sa_ · Siluetas de alto contraste (referencias Instagram De7QfA0T7fO y tutorial DdpGgJpO6Gs).

Dos familias:
 A) «Edit» 1‑bit: blanco y negro puros con punteado (tramado tipo ruido azul) en los medios tonos, resplandor en los
    blancos, cortes de 6–16 cuadros, sacudidas y franja horizontal centrada en un cuadro vertical.
 B) Silueta roja: sólido rojo multiplicado sobre el plano, persona recortada (MediaPipe) llevada a negro con la curva
    (255→0), alternancia plano a color / silueta, máscara que barre y sol circular detrás.

    Variante «reel» (medida cuadro a cuadro en DdmKrMEN_b-, 263 cuadros a 29.97 fps, 1920×1080): `"perfil": "reel"` o la
    escena sa_silueta_reel. Rojo de un solo canal con curva exponencial sobre la luminancia, ventanas rectangulares fijas
    que cambian por corte cada 5–7 cuadros y revelan otro acabado (claro, negativo, natural o rojo), plano natural por
    mapa de degradado y persona generada por código (busto de espaldas / brazos abiertos).

Escenas (SHOTS): sa_plano, sa_blanco, sa_figura, sa_contador, sa_letreros, sa_espiral, sa_ojo, sa_esfera, sa_silueta_roja,
sa_silueta_reel.
Gráficos (GFX): sa_texto (palabra del gancho / CTA en Montserrat).
Todo uint8 + OpenCV. Las escenas A se dibujan al tamaño de la franja y se pegan sobre negro.
"""
import os, math
import numpy as np, cv2
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
_C = {}
BANDA = [0.3167, 0.6833]          # medido: y 608–1311 de 1920 (704 px, 1.534:1)


# ───────────────────────── utilidades comunes ─────────────────────────
def _rng(*k):
    return np.random.default_rng(abs(hash(k)) % (2 ** 32))


def _bn(h, w):
    """Mapa de umbrales tipo ruido azul (sin grumos), en mosaico. Fijo: el punteado no hierve entre cuadros."""
    if "bn" not in _C:
        r = np.random.default_rng(7)
        n = r.random((192, 192)).astype(np.float32)
        for _ in range(5):
            pad = np.pad(n, 8, mode="wrap")                 # desenfoque con borde envolvente (el mosaico no deja costura)
            n = n - cv2.GaussianBlur(pad, (0, 0), 1.3)[8:-8, 8:-8]
            o = np.argsort(n.ravel()); rk = np.empty_like(o); rk[o] = np.arange(o.size)
            n = (rk.reshape(n.shape) / o.size).astype(np.float32)
        _C["bn"] = (n * 236 + 10).astype(np.uint8)        # 10..246: el negro y el blanco puros no se puntean
    t = _C["bn"]
    return np.tile(t, (h // 192 + 1, w // 192 + 1))[:h, :w]


def _bit(g, u=None):
    """Gris uint8 -> 1 bit con punteado. u: contraste, pivote, gamma, bloom, radio, corte, grano, suave."""
    u = u or {}
    c, pv, gm = u.get("contraste", 1.9), u.get("pivote", 118), u.get("gamma", 1.0)
    k = ("lut", c, pv, gm)
    if k not in _C:
        x = np.arange(256, dtype=np.float32)
        x = 255 * (x / 255) ** gm
        _C[k] = np.clip((x - pv) * c + pv, 0, 255).astype(np.uint8)
    g = cv2.LUT(g, _C[k])
    b = u.get("bloom", 0.55)
    if b > 0:                                             # resplandor: solo lo que pasa del corte, desenfocado y sumado
        hi = cv2.threshold(g, u.get("corte", 215), 255, cv2.THRESH_TOZERO)[1]
        rad = u.get("radio", 0.028) * g.shape[1]          # medido: halo de ~30 px en 1080 (2.8 % del ancho)
        sm = cv2.resize(hi, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), max(rad / 4 / 1.6, .6))
        g = cv2.add(g, cv2.convertScaleAbs(cv2.resize(sm, (g.shape[1], g.shape[0])), alpha=b))
    gr = max(int(u.get("grano", 1)), 1)
    h, w = g.shape
    if gr > 1:
        t = cv2.resize(_bn(h // gr + 1, w // gr + 1), None, fx=gr, fy=gr, interpolation=cv2.INTER_NEAREST)[:h, :w]
    else:
        t = _bn(h, w)
    o = cv2.compare(g, t, cv2.CMP_GT)
    s = u.get("suave", 0.55)
    return cv2.GaussianBlur(o, (0, 0), s) if s > 0 else o


def _sacude(img, i, s):
    """Sacudida: {"px": 2, "cada": 3, "eje": "y"|"xy", "deriva": [dx,dy] px/cuadro, "golpes": [[cuadro, dx, dy, cuadros]]}."""
    q = s.get("sacudida")
    if not q:
        return img
    dx = dy = 0.0
    px, cada = q.get("px", 0), max(q.get("cada", 3), 1)
    if px:
        r = _rng("sh", s.get("_start", 0), i // cada)
        a = r.uniform(-1, 1, 2) * px
        dy += a[1]
        if q.get("eje", "y") == "xy":
            dx += a[0]
    if q.get("deriva"):
        st = i // cada * cada
        dx += q["deriva"][0] * st; dy += q["deriva"][1] * st
    for gp in q.get("golpes", []):
        f0, gx, gy = gp[0], gp[1], gp[2]
        n = gp[3] if len(gp) > 3 else 1
        if f0 <= i < f0 + n:
            dx += gx; dy += gy
    if abs(dx) < .01 and abs(dy) < .01:
        return img
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _banda(R):
    """Franja de la familia A. Se midió en vertical (franja 1.534:1 al centro, negro arriba y abajo). En 16:9 la imagen
    llena el cuadro; en cuadrado conserva la proporción de la franja."""
    f = PE.fmt(R.W, R.H)
    if f == "v":
        return BANDA
    if f == "h":
        return [0.0, 1.0]
    h = min(R.W / 1.534 / R.H, 1.0)
    return [.5 - h / 2, .5 + h / 2]


def _tam(R, s):
    b = s.get("banda") or _banda(R)
    y0, y1 = int(round(b[0] * R.H)), int(round(b[1] * R.H))
    return R.W, y1 - y0, y0


def _fin(R, s, i, g):
    """Cola común de la familia A: sacudida -> estrobo -> 1 bit -> franja sobre negro."""
    W, bh, y0 = _tam(R, s)
    g = _sacude(g, i, s)
    u = dict(s.get("umbral", {}))
    e = s.get("estrobo")
    if e and (i // e.get("cada", 1)) % 2 == 1:           # estrobo: cuadros alternos más oscuros y sin resplandor
        g = cv2.convertScaleAbs(g, alpha=e.get("gain", .45)); u["bloom"] = 0
    if s.get("invertir"):
        g = 255 - g
    o = _bit(g, u)
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = cv2.merge([o, o, o])
    return f


def _txt(text, px, weight="Black", tr=0.0):
    k = ("t", text, px, weight, tr)
    if k not in _C:
        _C[k] = PE.text_rgba(text, px, weight, "#ffffff", tr)
    return _C[k]


def _pega_txt(g, text, px, cx, cy, val=255, weight="Black", tr=0.0, anchor="c"):
    """Texto sobre lienzo gris (una canal)."""
    a = _txt(text, px, weight, tr)[..., 3]
    h, w = a.shape
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, g.shape[1]), min(y0 + h, g.shape[0])
    if X1 <= X0 or Y1 <= Y0:
        return
    al = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    reg = g[Y0:Y1, X0:X1]
    g[Y0:Y1, X0:X1] = cv2.add(cv2.multiply(reg, 255 - al, scale=1 / 255), cv2.multiply(np.full_like(reg, val), al, scale=1 / 255))


# ───────────────────────── familia A: escenas ─────────────────────────
def sa_plano(R, s, i, k):
    """Material (video o imagen) -> 1 bit. Claves: src, in, speed, cam (del motor, pon "auto_blur": false), umbral, sacudida,
    estrobo, invertir, espejo ("x": calidoscopio izquierda/derecha), banda,
    niveles [negro, blanco] (niveles automáticos: fracción objetivo de negro y de blanco puros; sustituye contraste/pivote)."""
    W, bh, _ = _tam(R, s)
    sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit", "color")}
    sp["cam"] = s.get("camara", {"s": [1.0, 1.0]})
    f = R.plate(sp, i, s["dur"], 1.0, W, bh)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if s.get("espejo") == "x":
        g[:, W // 2:] = g[:, :W - W // 2][:, ::-1]
    au = s.get("niveles")                      # [negro, blanco]: fracción del cuadro que debe quedar negra pura / blanca pura
    if au:
        key = ("niv", s.get("_start", 0), s.get("src"))
        if key not in _C:                      # se mide una vez (primer cuadro pedido del plano) y se fija: no parpadea
            lo, hi = np.percentile(g[::4, ::4], [au[0] * 100, 100 - au[1] * 100])
            x = np.arange(256, dtype=np.float32)
            _C[key] = np.clip((x - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
        g = cv2.LUT(g, _C[key])
        s = dict(s); s["umbral"] = {"contraste": 1.0, "pivote": 128, **{kk: v for kk, v in s.get("umbral", {}).items() if kk not in ("contraste", "pivote", "gamma")}}
    return _fin(R, s, i, g)


def _persona(g, cx, pie, alto, val=255, brazos=0.0, grosor=1.0):
    """Persona de frente dibujada por código. brazos: 0 = en cruz, 1 = caídos. Sin rasgos (silueta)."""
    u = alto / 8.0
    cab = (int(cx), int(pie - 7.25 * u))
    cv2.circle(g, cab, int(.62 * u * grosor), val, -1, cv2.LINE_AA)
    hom, cad = pie - 6.45 * u, pie - 3.9 * u
    t = np.array([[cx - 1.05 * u * grosor, hom], [cx + 1.05 * u * grosor, hom], [cx + .8 * u * grosor, cad], [cx - .8 * u * grosor, cad]], np.int32)
    cv2.fillConvexPoly(g, t, val, cv2.LINE_AA)
    ang = brazos * math.radians(78)
    for sg in (-1, 1):
        x0, y0 = cx + sg * .95 * u * grosor, hom + .28 * u
        x1, y1 = x0 + sg * 2.9 * u * math.cos(ang), y0 + 2.9 * u * math.sin(ang)
        cv2.line(g, (int(x0), int(y0)), (int(x1), int(y1)), val, max(int(.5 * u * grosor), 1), cv2.LINE_AA)
        cv2.circle(g, (int(x1), int(y1)), max(int(.3 * u * grosor), 1), val, -1, cv2.LINE_AA)
        cv2.line(g, (int(cx + sg * .42 * u * grosor), int(cad - .2 * u)), (int(cx + sg * .5 * u * grosor), int(pie)), val, max(int(.62 * u * grosor), 1), cv2.LINE_AA)
    cv2.line(g, (int(cx), int(hom - .1 * u)), cab, val, max(int(.42 * u * grosor), 1), cv2.LINE_AA)


def sa_blanco(R, s, i, k):
    """Tarjeta blanca con dos figuras diminutas al centro (cuadro de arranque y de bucle)."""
    W, bh, _ = _tam(R, s)
    g = np.full((bh, W), 252, np.uint8)
    h = s.get("alto", .2) * bh
    for sg in (-1, 1):
        _persona(g, W / 2 + sg * .02 * W, bh * .5 + h / 2, h, 70, brazos=1.0, grosor=.8)
    return _fin(R, s, i, g)


def sa_figura(R, s, i, k):
    """Figura de brazos abiertos que brilla sobre negro. modo: "cruz" (cuerpo entero), "busto" (masa blanca abajo), "lejos"."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    modo = s.get("modo", "cruz")
    v = s.get("valor", 255)
    if modo == "cruz":
        h = bh * 1.05
        cv2.rectangle(g, (int(W * .24), int(bh * .19)), (int(W * .76), int(bh * .30)), 96, -1)      # travesaño gris (se puntea)
        _persona(g, W / 2, bh * 1.03, h, v, brazos=s.get("brazos", 0.0))
    elif modo == "busto":
        cv2.rectangle(g, (0, int(bh * .12)), (W, int(bh * .2)), 80, -1)
        pts = np.array([[0, bh], [0, bh * .62], [W * .3, bh * .5], [W * .42, bh * .34], [W * .58, bh * .34], [W * .7, bh * .5], [W, bh * .62], [W, bh]], np.int32)
        cv2.fillPoly(g, [pts], v, cv2.LINE_AA)
        cv2.ellipse(g, (W // 2, int(bh * .2)), (int(W * .06), int(bh * .15)), 0, 0, 360, v, -1, cv2.LINE_AA)
        cv2.ellipse(g, (W // 2, int(bh * .21)), (int(W * .042), int(bh * .115)), 0, 0, 360, 120, -1, cv2.LINE_AA)
    else:                                                                                           # lejos
        cv2.rectangle(g, (int(W * .2), 0), (int(W * .8), bh), 26, -1)
        _persona(g, W / 2, bh * .68, bh * .36, v, brazos=0.0, grosor=1.5)
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    return _fin(R, s, i, g)


_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def _digito(g, ch, x, y, w, h, val=255):
    t = max(int(w * .2), 2)
    P = {"a": ((x, y), (x + w, y)), "b": ((x + w, y), (x + w, y + h / 2)), "c": ((x + w, y + h / 2), (x + w, y + h)),
         "d": ((x, y + h), (x + w, y + h)), "e": ((x, y + h / 2), (x, y + h)), "f": ((x, y), (x, y + h / 2)), "g": ((x, y + h / 2), (x + w, y + h / 2))}
    for sgm in _SEG.get(ch, ""):
        (a, b), (c, d) = P[sgm]
        m = t * .75
        if a == c: b += m; d -= m
        else: a += m; c -= m
        cv2.line(g, (int(a), int(b)), (int(c), int(d)), val, t, cv2.LINE_AA)


def sa_contador(R, s, i, k):
    """Contador digital de 7 segmentos inclinado; las centésimas cambian en cada cuadro. Textos propios y genéricos.
    Claves: base ("0:15"), rz (-17), rotulo, caja ([titulo, sub]), botones."""
    W, bh, _ = _tam(R, s)
    Wc = W if PE.fmt(R.W, R.H) == "v" else min(W, int(bh * 1.534))     # fuera de vertical el tablero conserva su proporción medida
    cw, ch = int(Wc * 1.5), int(bh * 1.6)
    g = np.zeros((ch, cw), np.uint8)
    grad = np.tile(np.linspace(190, 95, cw // 3).astype(np.uint8), (int(ch * .24), 1))            # placa gris: se puntea
    g[:int(ch * .24), :cw // 3] = grad
    r = _rng("cnt", s.get("_start", 0), i)
    cs = "%02d" % r.integers(0, 100)
    base = s.get("base", "0:15")
    if s.get("baja") and i >= s["baja"]:
        base = s.get("base2", "0:14")
    txt = base + ":" + cs
    dw, dh = cw * .075, ch * .36
    x, y = cw * .16, ch * .36
    for c in txt:
        if c == ":":
            for yy in (.33, .67):
                cv2.circle(g, (int(x + dw * .1), int(y + dh * yy)), int(dw * .11), 255, -1, cv2.LINE_AA)
            x += dw * .55
        else:
            _digito(g, c, x, y, dw, dh)
            x += dw * 1.5
    _pega_txt(g, s.get("rotulo", "TIEMPO RESTANTE:"), int(ch * .035), cw * .16, ch * .31, 235, "SemiBold", anchor="l")
    cj = s.get("caja", ["SISTEMA", "ENERGÍA PRINCIPAL"])
    bx0, by0, bx1, by1 = int(cw * .58), int(ch * .2), int(cw * .86), int(ch * .43)
    cv2.rectangle(g, (bx0, by0), (bx1, by1), 255, 3)
    _pega_txt(g, cj[0], int(ch * .075), (bx0 + bx1) / 2 - cw * .03, by0 + (by1 - by0) * .36, 255, "Black")
    cv2.line(g, (bx0, int(by0 + (by1 - by0) * .68)), (bx1, int(by0 + (by1 - by0) * .68)), 255, 3)
    _pega_txt(g, cj[1], int(ch * .035), (bx0 + bx1) / 2, by0 + (by1 - by0) * .84, 235, "SemiBold")
    for j in range(4):                                                                             # franjas de aviso
        xx = bx1 - int(cw * .012) - j * int(cw * .016)
        cv2.line(g, (xx, by0 + 6), (xx - int(cw * .012), int(by0 + (by1 - by0) * .6)), 200, 6, cv2.LINE_AA)
    by = int(ch * .8)
    cv2.rectangle(g, (int(cw * .14), by - int(ch * .035)), (int(cw * .6), by + int(ch * .035)), 110, -1)
    for j, b in enumerate(s.get("botones", ["ALTO", "LENTO", "NORMAL", "RÁPIDO"])):
        cxx = cw * (.2 + j * .105)
        cv2.rectangle(g, (int(cxx - cw * .042), by - int(ch * .024)), (int(cxx + cw * .042), by + int(ch * .024)), 0 if j < 3 else 200, -1)
        _pega_txt(g, b, int(ch * .028), cxx, by, 255 if j < 3 else 0, "Bold")
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), s.get("rz", 17), s.get("escala", .98))
    M[0, 2] += W / 2 - cw / 2 + s.get("dx", -.02) * Wc
    M[1, 2] += bh / 2 - ch / 2 + s.get("dy", .02) * bh
    return _fin(R, s, i, cv2.warpAffine(g, M, (W, bh), flags=cv2.INTER_LINEAR))


def _letrero(word, px):
    k = ("sign", word, px)
    if k not in _C:
        a = _txt(word, px, "Black", -0.02)[..., 3]
        th, tw = a.shape
        w, h = int(tw * 1.22), int(tw * 1.9)
        g = np.zeros((h, w), np.uint8)
        c = w * .24
        oc = np.array([[c, 0], [w - c, 0], [w, c], [w, h - c], [w - c, h], [c, h], [0, h - c], [0, c]], np.int32)
        cv2.fillConvexPoly(g, oc, 255, cv2.LINE_AA)
        y0, x0 = (h - th) // 2, (w - tw) // 2
        g[y0:y0 + th, x0:x0 + tw] = cv2.subtract(g[y0:y0 + th, x0:x0 + tw], a)
        t = tw * .2
        for sg in (-1, 1):
            cy = h / 2 + sg * (th / 2 + t * 1.5)
            cv2.fillConvexPoly(g, np.array([[w / 2, cy + sg * t], [w / 2 - t, cy - sg * t * .7], [w / 2 + t, cy - sg * t * .7]], np.int32), 0, cv2.LINE_AA)
        _C[k] = g
    return _C[k]


def sa_letreros(R, s, i, k):
    """Letreros octagonales con una palabra que se multiplican: cada cuadro es un acomodo distinto con más letreros.
    Claves: palabra ("ALERTA"), cuenta ([2,2,2,4,5,6,8]), rz (-68: la palabra queda casi vertical), ruido (granos sueltos)."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    cu = s.get("cuenta", [2, 2, 2, 4, 5, 6, 8])
    n = cu[min(i, len(cu) - 1)]
    r = _rng("let", s.get("_start", 0), i)
    if s.get("ruido", True):                                                                         # manchas de grano gris
        for _ in range(2):
            cv2.circle(g, (int(r.uniform(0, W)), int(r.uniform(0, bh))), int(bh * .22), 38, -1)
        g = cv2.blur(g, (61, 61))
    sign = _letrero(s.get("palabra", "ALERTA"), int(bh * .2))
    sh, sw = sign.shape
    cols = max(int(math.ceil(n / 2)), 1)
    for j in range(n):
        sc = r.uniform(.45, .8) if n > 3 else r.uniform(.8, 1.05)
        if n <= 3:
            cx, cy = W * (.12 + .78 * (j / max(n - 1, 1))) + r.uniform(-.04, .04) * W, bh * r.uniform(.35, .65)
        else:
            cx = W * ((j // 2 + .5) / cols) + r.uniform(-.05, .05) * W
            cy = bh * (.28 + .5 * (j % 2)) + r.uniform(-.08, .08) * bh
        M = cv2.getRotationMatrix2D((sw / 2, sh / 2), s.get("rz", -68) + r.uniform(-9, 9), sc)
        M[0, 2] += cx - sw / 2; M[1, 2] += cy - sh / 2
        lay = cv2.warpAffine(sign, M, (W, bh), flags=cv2.INTER_LINEAR)
        mk = cv2.warpAffine(np.full_like(sign, 255), M, (W, bh), flags=cv2.INTER_NEAREST)
        mk = cv2.dilate(mk, np.ones((9, 9), np.uint8))                                              # filo negro entre letreros
        g = np.where(mk > 0, lay, g)
    return _fin(R, s, i, g)


def _polar(W, bh, cx, cy):
    k = ("pol", W, bh, cx, cy)
    if k not in _C:
        y, x = np.mgrid[0:bh // 2, 0:W // 2].astype(np.float32)
        dx, dy = x * 2 - cx * W, (y * 2 - cy * bh) * 1.25
        _C[k] = (np.sqrt(dx * dx + dy * dy) / bh, np.arctan2(dy, dx))
    return _C[k]


def sa_espiral(R, s, i, k):
    """Remolino por código con disco oscuro al centro (gira un poco por cuadro). modo "rayos": abanico de rayos + medio disco
    abajo (úsalo con estrobo)."""
    W, bh, _ = _tam(R, s)
    cx, cy = s.get("cx", .5), s.get("cy", .5)
    r, th = _polar(W, bh, cx, cy)
    if s.get("modo") == "rayos":
        r2, th2 = _polar(W, bh, .5, .08)
        v = (np.cos(th2 * 26) > .82) & (r2 > .1) & (th2 > .12) & (th2 < math.pi - .12)
        g = np.where(v, 255, 0).astype(np.uint8)
        g = cv2.resize(g, (W, bh), interpolation=cv2.INTER_LINEAR)
        cv2.ellipse(g, (W // 2, int(bh * .06)), (int(W * .09), int(bh * .07)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        cv2.circle(g, (W // 2, int(bh * 1.08)), int(bh * .3), 70, -1, cv2.LINE_AA)
        cv2.circle(g, (W // 2, int(bh * 1.1)), int(bh * .3), 0, -1, cv2.LINE_AA)
        for sg in (-1, 1):                                                                           # rombos laterales
            for yy in (.2, .55, .9):
                c = (int(W / 2 + sg * W * .42), int(bh * yy))
                cv2.fillConvexPoly(g, np.array([[c[0], c[1] - bh * .12], [c[0] + W * .05, c[1]], [c[0], c[1] + bh * .12], [c[0] - W * .05, c[1]]], np.int32), 255, cv2.LINE_AA)
        return _fin(R, s, i, g)
    ph = i * s.get("giro", .09)
    v = np.sin(s.get("brazos", 5) * th + 9.0 * np.log(r + .03) - ph * 4) * .5 + .5
    v = v * np.clip((r - .2) * 2.2, 0, 1) ** .6 * 235 + 12
    ring = np.exp(-((r - .27) / .035) ** 2) * 150                                                   # aro claro del ojo del remolino
    g = np.clip(v + ring, 0, 255)
    g[r < .2] = 8
    g = cv2.resize(g.astype(np.uint8), (W, bh), interpolation=cv2.INTER_LINEAR)
    return _fin(R, s, i, g)


def sa_ojo(R, s, i, k):
    """Ojo dibujado por código sobre blanco: párpado, pestañas, iris con fibras y brillo. El iris tiembla 1–2 px."""
    W, bh, _ = _tam(R, s)
    g = np.full((bh, W), 250, np.uint8)
    r = _rng("ojo", i // 3)
    cx, cy = W * .5 + r.uniform(-2, 2), bh * .58
    a, b = W * .3, bh * .2
    xs = np.linspace(-1, 1, 60)
    up = np.stack([cx + xs * a, cy - b * (1 - xs ** 2) ** .8 - xs * bh * .03], 1)
    lo = np.stack([cx + xs * a, cy + b * .62 * (1 - xs ** 2) ** .9 - xs * bh * .03], 1)
    mk = np.zeros_like(g); cv2.fillPoly(mk, [np.concatenate([up, lo[::-1]]).astype(np.int32)], 255, cv2.LINE_AA)
    ir = np.full_like(g, 250)
    R0 = int(bh * .2)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), R0, 60, -1, cv2.LINE_AA)
    rr = _rng("fib")
    for _ in range(90):
        t = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(.45, .6) * R0; r1 = rr.uniform(.8, .98) * R0
        cv2.line(ir, (int(cx + r0 * math.cos(t)), int(cy - bh * .02 + r0 * math.sin(t))), (int(cx + r1 * math.cos(t)), int(cy - bh * .02 + r1 * math.sin(t))), int(rr.uniform(20, 150)), 2, cv2.LINE_AA)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), R0, 10, max(int(R0 * .09), 2), cv2.LINE_AA)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), int(R0 * .42), 6, -1, cv2.LINE_AA)
    cv2.ellipse(ir, (int(cx - R0 * .35), int(cy - bh * .02 - R0 * .45)), (int(R0 * .22), int(R0 * .1)), -25, 0, 360, 255, -1, cv2.LINE_AA)
    g = np.where(mk > 0, ir, g)
    cv2.polylines(g, [up.astype(np.int32)], False, 10, max(int(bh * .012), 2), cv2.LINE_AA)
    cv2.polylines(g, [lo.astype(np.int32)], False, 90, 2, cv2.LINE_AA)
    cv2.polylines(g, [(up - [0, bh * .13]).astype(np.int32)[6:-6]], False, 170, 2, cv2.LINE_AA)       # pliegue
    for j in range(8, 60, 2):                                                                        # pestañas
        x0, y0 = up[j]
        L = bh * (.05 + .05 * (j / 60))
        cv2.line(g, (int(x0), int(y0)), (int(x0 + L * (.3 + j / 60)), int(y0 - L * .8)), 20, 2, cv2.LINE_AA)
    return _fin(R, s, i, g)


def sa_esfera(R, s, i, k):
    """Esfera de retícula blanca con puntos, sobre negro; gira un paso por cuadro."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    cx, cy, rad = W * .5, bh * .47, bh * .42
    ph = i * .05
    for m in range(10):
        lon = ph + m * math.pi / 10
        ax = abs(rad * math.sin(lon))
        cv2.ellipse(g, (int(cx), int(cy)), (max(int(ax), 1), int(rad)), 0, 0, 360, 255, 3, cv2.LINE_AA)
    for p in range(1, 8):
        la = -math.pi / 2 + p * math.pi / 8
        yy, rx = cy + rad * math.sin(la), rad * math.cos(la)
        cv2.ellipse(g, (int(cx), int(yy)), (int(rx), max(int(rx * .12), 1)), 0, 0, 180, 255, 3, cv2.LINE_AA)
    cv2.circle(g, (int(cx), int(cy)), int(rad), 255, 4, cv2.LINE_AA)
    rr = _rng("est")
    for _ in range(60):
        a, d = rr.uniform(0, 2 * math.pi), rr.uniform(0, .9) * rad
        cv2.circle(g, (int(cx + d * math.cos(a)), int(cy + d * math.sin(a))), 3, 255, -1, cv2.LINE_AA)
    cv2.rectangle(g, (int(W * .9), int(bh * .05)), (int(W * .92), int(bh * .3)), 255, -1)
    return _fin(R, s, i, g)


# ───────────────────────── familia B: silueta roja ─────────────────────────
def _modelo():
    for d in (os.environ.get("SA_MODELOS", ""), os.path.join(HERE, "..", "models"), "/home/claude/tools/models"):
        p = os.path.join(d, "selfie_segmenter.tflite")
        if d and os.path.exists(p):
            return p
    raise SystemExit("sa_silueta_roja: falta selfie_segmenter.tflite (pon la carpeta en SA_MODELOS) o usa la clave \"matte\"")


def sa_matte(bgr):
    """Máscara de persona 0–255 con MediaPipe selfie_segmenter (API tasks). La usa hacer_matte.py y el modo en vivo."""
    if "seg" not in _C:
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        _C["mp"] = mp
        _C["seg"] = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpp.BaseOptions(model_asset_path=_modelo()), output_confidence_masks=True))
    mp = _C["mp"]
    res = _C["seg"].segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(bgr[..., ::-1])))
    m = res.confidence_masks[-1].numpy_view()
    return (np.clip(m, 0, 1) * 255).astype(np.uint8)


def _mascara(W, H, mk, p):
    """Máscara de revelado 0–255. tipo: lineal (borde que barre; ang 0 = de izq a der, 90 = de arriba a abajo),
    franja (banda vertical/horizontal: x, ancho), rect (x, y, w, h). de/a: posición 0–1 del borde al inicio y al final."""
    m = np.zeros((H, W), np.uint8)
    t = mk.get("tipo", "lineal")
    q = mk.get("de", 0.0) + (mk.get("a", 1.0) - mk.get("de", 0.0)) * PE.EASE[mk.get("ease", "out")](p)
    if t == "lineal":
        if mk.get("ang", 0) == 90:
            m[:int(q * H)] = 255
        else:
            m[:, :int(q * W)] = 255
    elif t == "franja":
        an = mk.get("ancho", .16)
        if mk.get("ang", 0) == 90:
            m[int((q - an / 2) * H):int((q + an / 2) * H)] = 255
        else:
            m[:, max(int((q - an / 2) * W), 0):int((q + an / 2) * W)] = 255
    elif "x0" in mk or "y0" in mk or "x1" in mk or "y1" in mk:                                     # rect por esquinas (fracciones), fijo
        m[int(round(mk.get("y0", 0.0) * H)):int(round(mk.get("y1", 1.0) * H)), int(round(mk.get("x0", 0.0) * W)):int(round(mk.get("x1", 1.0) * W))] = 255
    else:
        x, y, w, h = mk.get("x", .5), mk.get("y", .5), mk.get("w", .6), mk.get("h", .25)
        w = w * (mk.get("crece", [1, 1])[0] + (mk.get("crece", [1, 1])[1] - mk.get("crece", [1, 1])[0]) * p)
        m[max(int((y - h / 2) * H), 0):int((y + h / 2) * H), max(int((x - w / 2) * W), 0):int((x + w / 2) * W)] = 255
    if mk.get("invertir"):
        m = 255 - m
    return m


def sa_silueta_roja(R, s, i, k):
    """Plano a color <-> silueta negra sobre color pleno (técnica del tutorial).
    Claves: src, in, speed, camara; matte (video/imagen de máscara; si falta se calcula en vivo con MediaPipe);
    rojo ("#e60000"; AI Lab: "#ff7a1a"); mezcla ("multiplicar" | "plano"); sol {x, y, r, color}; negro (0–1, curva 255→0);
    patron: lista de [cuadros, estado, mascara?] con estado "color" | "silueta"; con máscara la silueta solo aparece dentro
    de ella (el resto queda a color) y la máscara puede barrer (de/a). banda: [y0, y1] o [0, 1] para cuadro completo."""
    if s.get("perfil") == "reel":
        return _silueta_reel(R, s, i, k)
    b = s.get("banda", [0.0, 1.0])
    W, y0 = R.W, int(round(b[0] * R.H))
    bh = int(round(b[1] * R.H)) - y0
    sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit")}
    sp["cam"] = s.get("camara", {"s": [1.0, 1.04]})
    col = R.plate(sp, i, s["dur"], 1.0, W, bh)
    if s.get("matte"):
        ms = dict(sp); ms["src"] = s["matte"]
        m = cv2.cvtColor(R.plate(ms, i, s["dur"], 1.0, W, bh), cv2.COLOR_BGR2GRAY)
    else:
        key = ("mt", s.get("src"), s.get("_start", 0), i)
        if key not in _C:
            sm = cv2.resize(col, (W // 3, bh // 3), interpolation=cv2.INTER_AREA)
            _C[key] = cv2.resize(sa_matte(sm), (W, bh), interpolation=cv2.INTER_LINEAR)
        m = _C[key]
    m = cv2.GaussianBlur(cv2.convertScaleAbs(m, alpha=1.6, beta=-70), (0, 0), 1.5)                  # borde firme
    m3 = cv2.merge([m, m, m])
    if s.get("gris", True) is False:
        pass
    sol = s.get("sol")
    if sol:                                                                                          # sol detrás de la persona
        lay = col.copy()
        cv2.circle(lay, (int(sol.get("x", .68) * W), int(sol.get("y", .22) * bh)), int(sol.get("r", .16) * W),
                   PE.hex2bgr(sol.get("color", "#ff5a4a")), -1, cv2.LINE_AA)
        col = cv2.add(cv2.multiply(col, m3, scale=1 / 255), cv2.multiply(lay, 255 - m3, scale=1 / 255))
    rojo = np.full_like(col, PE.hex2bgr(s.get("rojo", "#e60000")))
    if s.get("mezcla", "multiplicar") == "multiplicar":
        fondo = cv2.multiply(cv2.convertScaleAbs(col, alpha=s.get("fondo_gain", 1.7), beta=45), rojo, scale=1 / 255)
    else:
        fondo = rojo
    ng = s.get("negro", 1.0)
    sujeto = cv2.convertScaleAbs(col, alpha=1 - ng)                                                  # curva: 255 -> 0
    sil = cv2.add(cv2.multiply(sujeto, m3, scale=1 / 255), cv2.multiply(fondo, 255 - m3, scale=1 / 255))
    # estado según el patrón
    est, mk, p, acc = "color", None, 0.0, 0
    pat = s.get("patron", [[s["dur"], "silueta"]])
    for seg in pat:
        if i < acc + seg[0] or seg is pat[-1]:
            est = seg[1]; mk = seg[2] if len(seg) > 2 else None
            p = min(max((i - acc) / max(seg[0] - 1, 1), 0), 1)
            break
        acc += seg[0]
    if est == "color":
        out = col
    elif mk:
        mm = _mascara(W, bh, mk, p)
        out = np.where(cv2.merge([mm, mm, mm]) > 0, sil, col)
    else:
        out = sil
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = out
    return f


# ───────────────────── variante «reel» de la silueta roja (DdmKrMEN_b-) ─────────────────────
# Mapas de degradado del plano natural: [luminancia, color]. Medidos en el reel (mediana por tramo de luminancia).
MAPAS = {
    "cielo_azul": [[0, "#02000b"], [30, "#171939"], [50, "#2a2d58"], [70, "#3d4271"], [90, "#505687"], [110, "#636b9d"], [130, "#7680b3"],
                   [150, "#8a9ccd"], [170, "#9fb0db"], [190, "#a9bbe2"], [255, "#c9d6f2"]],                       # plano cerrado (cielo liso, S≈78)
    "cielo_gris": [[0, "#020101"], [40, "#232c4f"], [77, "#3f4f76"], [92, "#4e5e80"], [107, "#5e6d8b"], [122, "#717b94"], [137, "#818aa2"],
                   [152, "#9099af"], [167, "#9ea9bd"], [182, "#adb9c9"], [197, "#bcc8d5"], [212, "#c8d2dd"], [255, "#e8eef4"]],   # plano abierto (nubes, S≈41)
}
# Percentiles 1·5·25·50·75·95·99 de la luminancia del cielo en el plano natural del reel.
NIVELES = {"cielo_azul": [73, 96, 156, 169, 178, 186, 192], "cielo_gris": [65, 95, 135, 167, 193, 207, 212]}
_PCT = [1, 5, 25, 50, 75, 95, 99]
REEL = {                              # predeterminados medidos (cada uno se puede cambiar en el plano)
    "rojo": "#ff0000",                # un solo canal: tono 0°, saturación 100 % (G = 0 en todo el cuadro)
    "curva": [2.663, 0.0139],         # R = exp(a + k·Y): plano abierto. Plano cerrado: [3.181, 0.0113]
    "vineta": 0.124,                  # caída hacia las esquinas (logarítmica; esquina ≈ ×0.88)
    "tope": "#fe0025",                # al saturar, el rojo se va a rosa: R>243 sube el azul hasta 37
    "gain_ventana": 0.93,             # el rojo dentro de una ventana es 7 % más oscuro que el rojo a cuadro completo
    "suave": 2.2,                     # desenfoque del cielo (px a 1080 de alto)
    "claro": {"fondo": "#fcfcfc", "gain": 3.2, "desat": 0.6, "sube": 4},   # persona recortada sobre blanco, algo levantada y menos azul
    "negativo": {"sat": 1.5, "tono": 6, "luz": 0.89},
}


def _lut_mapa(tabla):
    tb = MAPAS[tabla] if isinstance(tabla, str) else tabla
    cols = np.array([PE.hex2bgr(p[1]) for p in tb], np.float32)
    xs = cols @ np.array([.114, .587, .299], np.float32)             # cada color se coloca en SU luminancia: el mapa no cambia el brillo
    xs[0], xs[-1] = 0, 255
    xs = np.maximum.accumulate(xs + np.arange(len(xs)) * 1e-3)
    lut = np.stack([np.interp(np.arange(256), xs, cols[:, c]) for c in range(3)], 1)
    return np.clip(lut + .5, 0, 255).astype(np.uint8).reshape(256, 1, 3)


def _natural(g, cfg, key, excl=None):
    """Plano natural por mapa de degradado. g: gris uint8. cfg: {"mapa": nombre|tabla, "niveles": nombre|7 percentiles|False}.
    Los niveles igualan los percentiles 1·5·25·50·75·95·99 del cielo (sin la persona: `excl`) a los del reel."""
    mapa = cfg.get("mapa", "cielo_gris")
    niv = cfg.get("niveles", mapa if isinstance(mapa, str) else None)
    if niv:
        dst = NIVELES[niv] if isinstance(niv, str) else niv
        ck = ("niv", key)
        if ck not in _C:                                           # la tabla se calcula una vez por plano (primer cuadro pedido)
            v = g[::4, ::4]
            if excl is not None and (excl[::4, ::4] < 128).sum() > 2000:
                v = v[excl[::4, ::4] < 128]
            src = np.percentile(v, _PCT).astype(np.float32)
            src = np.maximum.accumulate(src + np.arange(7) * 1e-3)
            xs = np.concatenate([[min(src[0] - 30, 0)], src, [max(src[-1] + 30, 255)]])
            ys = np.concatenate([[max(dst[0] - 22, 0)], dst, [min(dst[-1] + 10, 255)]])
            _C[ck] = np.clip(np.interp(np.arange(256), xs, ys) + .5, 0, 255).astype(np.uint8)
        g = cv2.LUT(g, _C[ck])
    lk = ("mapa", str(mapa))
    if lk not in _C:
        _C[lk] = _lut_mapa(mapa)
    return cv2.LUT(cv2.merge([g, g, g]), _C[lk]), g


def _rizos(m, cx, cy, rx, ry, seed, n=52, r=(0.06, 0.21), base=True):
    """Borde rizado: círculos de radio desigual sobre el contorno de una elipse + rizos sueltos (arcos finos)."""
    rng = np.random.default_rng(1000 + int(seed))
    if base:
        cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    for j in range(n):
        a = 2 * math.pi * j / n + rng.uniform(-.07, .07)
        rr = rx * rng.uniform(*r)
        d = rng.uniform(.0, .45)
        if math.sin(a) > .55:                                      # abajo va el cuello: sin rizos
            continue
        cv2.circle(m, (int(cx + (rx - rr * d) * math.cos(a)), int(cy + (ry - rr * d) * math.sin(a))), int(rr), 255, -1, cv2.LINE_AA)


def _rizos_sueltos(m, cx, cy, rx, ry, seed, n=14):
    rng = np.random.default_rng(3000 + int(seed))
    for j in range(n):
        a = -math.pi * rng.uniform(.04, .96)
        rr = rx * rng.uniform(.05, .11)
        c = (int(cx + (rx + rr * .35) * math.cos(a)), int(cy + (ry + rr * .35) * math.sin(a)))
        cv2.ellipse(m, c, (int(rr), int(rr * rng.uniform(.55, 1.0))), rng.uniform(0, 360), 0, rng.uniform(200, 330), 255, max(int(rx * .008), 2), cv2.LINE_AA)


def _redondea(m, sigma):
    """Redondea esquinas de una máscara dura: desenfoque + umbral firme (borde de ~1.5 px)."""
    return cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(m, (0, 0), sigma), 106), alpha=6)


def _kfr(kfs, i):
    """Cuadros clave [[cuadro, valor], …] con interpolación suave."""
    if isinstance(kfs, (int, float)):
        return float(kfs)
    if i <= kfs[0][0]:
        return float(kfs[0][1])
    for (a, va), (b, vb) in zip(kfs, kfs[1:]):
        if i <= b:
            p = (i - a) / max(b - a, 1)
            return va + (vb - va) * p
    return float(kfs[-1][1])


def sa_figura_reel(W, H, fg, i):
    """Persona de espaldas generada por código (no copia a nadie): máscara 0–255.
    modo "busto": cabeza rizada + hombros, plano cerrado; `sube` = cuadros clave del descenso de la cabeza (fracción del alto).
    modo "abierto": cuerpo entero lejos con los brazos abriéndose; `brazos` = cuadros clave del ángulo bajo la horizontal (grados).
    Comunes: x (centro, fracción del ancho), y (desplazamiento, fracción del alto), escala, seed. Las medidas internas son px de un
    cuadro de 1920×1080 centrado: en vertical usa escala ≈ 0.56–0.6 y mueve las ventanas con la misma transformación (build_edl_reel.py)."""
    m = np.zeros((H, W), np.uint8)
    cx = fg.get("x", .502) * W
    e = fg.get("escala", 1.0)
    oy = fg.get("y", 0.0) * H
    if fg.get("modo", "busto") == "busto":
        u = H / 1080.0 * e                                          # las medidas van en px de un cuadro de 1080 de alto
        P = lambda pts: np.array([[cx + (x - .5) * 1920 * u, H / 2 + (y - .5) * 1080 * u + oy] for x, y in pts], np.int32)
        cv2.fillPoly(m, [P([(.10, 3.0), (.150, 1.05), (.174, .97), (.193, .857), (.216, .746), (.246, .652), (.300, .592), (.392, .556), (.50, .548), (.612, .540),
                            (.660, .580), (.705, .640), (.760, .690), (.795, .746), (.815, .857), (.840, .97), (.855, 1.05), (.90, 3.0)])], 255, cv2.LINE_AA)
        dy = _kfr(fg.get("sube", [[0, .178], [14, .105], [29, .054], [57, .0], [121, -.018]]), i)
        hx, hy = .508, .305 + dy
        cv2.fillPoly(m, [P([(hx - .100, hy + .04), (hx + .100, hy + .04), (hx + .088, hy + .21), (.592, .545), (.612, .60), (.392, .60), (.410, .548), (hx - .092, hy + .21)])], 255, cv2.LINE_AA)
        c = P([(hx, hy)])[0]
        _rizos(m, c[0], c[1], .136 * 1920 * u, .195 * 1080 * u, fg.get("seed", 7))
        m = _redondea(m, 5 * u)
        _rizos_sueltos(m, c[0], c[1], .142 * 1920 * u, .205 * 1080 * u, fg.get("seed", 7), 26)
        return cv2.GaussianBlur(m, (0, 0), 1.0)
    u = H / 1080.0 * e
    X = lambda x: cx + x * u
    Y = lambda y: H / 2 + (y - 540) * u + oy
    pol = lambda pts: cv2.fillPoly(m, [np.array([[X(x), Y(y)] for x, y in pts], np.int32)], 255, cv2.LINE_AA)
    cir = lambda x, y, r: cv2.circle(m, (int(X(x)), int(Y(y))), max(int(r * u), 1), 255, -1, cv2.LINE_AA)
    ang = math.radians(_kfr(fg.get("brazos", [[0, 52], [43, 29], [87, 16], [105, 8], [140, 0]]), i))
    pol([(-116, 3000), (-112, 1090), (-104, 972), (-140, 952), (-147, 840), (-160, 730), (-150, 690), (-100, 662), (-48, 642), (48, 642), (100, 662), (150, 690),
         (160, 730), (149, 840), (143, 952), (104, 972), (114, 1090), (118, 3000)])                              # saco + cadera
    pol([(-50, 665), (-45, 585), (45, 585), (50, 665)])                                             # cuello
    _rizos(m, X(3), Y(537), 62 * u, 64 * u, fg.get("seed", 11), n=22, r=(0.10, 0.22))
    dedos = []
    for sg in (-1, 1):                                                                              # brazo en dos tramos con codo suave
        sx, sy = sg * 142, 716
        a2 = ang - math.radians(7)                                                                  # el antebrazo sube un poco más
        ex, ey = sx + sg * 158 * math.cos(ang), sy + 158 * math.sin(ang)
        wx, wy = ex + sg * 150 * math.cos(a2), ey + 150 * math.sin(a2)
        for (x0, y0, r0), (x1, y1, r1), aa in (((sx, sy, 42), (ex, ey, 30), ang), ((ex, ey, 30), (wx, wy, 21), a2)):
            nx, ny = -math.sin(aa) * sg, math.cos(aa)
            pol([(x0 - nx * r0, y0 - ny * r0), (x1 - nx * r1, y1 - ny * r1), (x1 + nx * r1, y1 + ny * r1), (x0 + nx * r0, y0 + ny * r0)])
            cir(x0, y0, r0); cir(x1, y1, r1)
        hxm, hym = wx + sg * 30 * math.cos(a2), wy + 30 * math.sin(a2)
        cv2.ellipse(m, (int(X(hxm)), int(Y(hym))), (max(int(30 * u), 1), max(int(17 * u), 1)), math.degrees(a2) * sg, 0, 360, 255, -1, cv2.LINE_AA)
        dedos.append((hxm, hym, a2, sg))
    m = _redondea(m, 4 * u)
    for hxm, hym, a2, sg in dedos:                                                                  # pulgar y dedos abiertos (después de redondear)
        for da, ln in ((-.62, 36), (-.12, 46), (.14, 46), (.45, 38)):
            af = a2 + da
            cv2.line(m, (int(X(hxm)), int(Y(hym))), (int(X(hxm + sg * ln * math.cos(af))), int(Y(hym + ln * math.sin(af)))), 255, max(int(8 * u), 1), cv2.LINE_AA)
    _rizos_sueltos(m, X(3), Y(537), 62 * u, 64 * u, fg.get("seed", 11), 8)
    return cv2.GaussianBlur(m, (0, 0), .8)


def _cuerpo_natural(W, H, seed):
    """Color de la persona en el plano natural: casi negro azulado con algo de detalle (medido: mediana #02000b, p95 #0e0d23)."""
    k = ("cuerpo", W, H, seed)
    if k not in _C:
        rng = np.random.default_rng(2000 + int(seed))
        n = cv2.resize(rng.random((5, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)   # relieve muy amplio (tela)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        n = np.clip((n - .5) * 85 * np.clip((yy - .3) * 2.2, 0, 1), 0, 34)                               # casi todo negro; manchas de luz en la espalda
        g = rng.integers(0, 5, (H, W)).astype(np.float32)                                                # grano fino
        n = (n + g * (n > 2)).astype(np.uint8)
        _C[k] = cv2.merge([cv2.add(n, 4), cv2.add(cv2.multiply(n, 1, scale=.36), 1), cv2.add(cv2.multiply(n, 1, scale=.40), 2)])
    return _C[k]


def _mix(a, b, m):
    """a donde m=255, b donde m=0 (m uint8 de 1 canal)."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, m3, scale=1 / 255), cv2.multiply(b, 255 - m3, scale=1 / 255))


def _rojo_reel(Y, W, H, cfg, gain=1.0):
    """Acabado rojo medido: R = exp(a + k·Y)·viñeta; G = 0; al saturar vira a `tope`. Y: luminancia uint8 del plano natural."""
    a, k = cfg["curva"]
    kk = ("rlut", a, k, gain)
    if kk not in _C:
        _C[kk] = np.clip(np.exp(a + k * np.arange(256)) * gain * 64, 0, 65535).astype(np.uint16)
    raw = _C[kk][Y]                                                                                # ×64
    v = cfg.get("vineta", 0)
    if v:
        vk = ("vin", W, H, v)
        if vk not in _C:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r2 = ((xx / W - .5) * W / H) ** 2 + (yy / H - .5) ** 2
            _C[vk] = np.clip(np.exp(-v * r2) * 256, 0, 65535).astype(np.uint16)
        raw = cv2.multiply(raw, _C[vk], scale=1 / 256, dtype=cv2.CV_16U)
    idx = np.minimum(raw >> 4, 1199)                                                               # R×4
    ck = ("rcol", cfg["rojo"], cfg.get("tope"))
    if ck not in _C:
        col = np.array(PE.hex2bgr(cfg["rojo"]), np.float32)
        top = np.array(PE.hex2bgr(cfg.get("tope") or cfg["rojo"]), np.float32)
        r = np.arange(1200, dtype=np.float32) / 4.0
        base = np.minimum(r, 255)[:, None] / 255.0 * col[None]
        t = np.clip((r - 243) / 22.0, 0, 1)[:, None]
        _C[ck] = np.clip(base + (top[None] - col[None] * np.minimum(r, 255)[:, None] / 255.0) * t * (col.max() / 255.0) + .5, 0, 255).astype(np.uint8)
    return _C[ck][idx]


def _negativo(col, cfg):
    """Negativo de luminancia que conserva el tono: L → 1−L (×luz), saturación ×sat, tono +grados."""
    hls = cv2.cvtColor(col, cv2.COLOR_BGR2HLS)
    h, l, sa = cv2.split(hls)
    lz = cfg.get("luz", .89)                                                                        # lo negro queda casi blanco (#eee7f6–#fafafa)
    l = cv2.LUT(l, np.clip(np.interp(np.arange(256), [0, 40, 128, 255], [247, 215 * lz + 14, 127 * lz, 0]) + .5, 0, 255).astype(np.uint8))
    sa = cv2.convertScaleAbs(sa, alpha=cfg.get("sat", 1.5))
    h = ((h.astype(np.int16) + int(round(cfg.get("tono", 6) / 2))) % 180).astype(np.uint8)
    return cv2.cvtColor(cv2.merge([h, l, sa]), cv2.COLOR_HLS2BGR)


def _silueta_reel(R, s, i, k):
    """Variante medida en DdmKrMEN_b-. Claves (además de src, in, speed, flip, banda, patron, matte):
    natural {mapa, niveles} | False · figura {modo, …} · recorte [x0,y0,x1,y1] de la fuente · suave · curva [a,k] · vineta · rojo · tope ·
    gain_ventana · claro {fondo, gain} · negativo {sat, tono, luz}.
    Pieza del patrón: [cuadros, "color"|"silueta"|"claro"|"negativo", ventana?]. Ventana = rect por esquinas {x0,y0,x1,y1} (fija) o cualquier
    máscara antigua. Con "dentro": el estado de la pieza queda fuera y `dentro` se ve en la ventana; sin "dentro" (uso antiguo): el estado
    se ve dentro y fuera queda el plano a color. gain: brillo del acabado dentro de la ventana. filo: {lado, px [de, a], color}."""
    cfg = dict(REEL)
    for kk in REEL:
        if kk in s:
            cfg[kk] = {**REEL[kk], **s[kk]} if isinstance(REEL[kk], dict) else s[kk]
    b = s.get("banda", [0.0, 1.0])
    W, y0 = R.W, int(round(b[0] * R.H))
    bh = int(round(b[1] * R.H)) - y0
    cam = s.get("camara", {"s": [1.0, 1.0]})
    fijo = cam.get("s", [1, 1]) in ([1.0, 1.0], [1, 1], 1, 1.0) and not any(cam.get(q) for q in ("x", "y", "rz")) and str(s.get("src", "")).lower().endswith((".jpg", ".jpeg", ".png"))
    pk = ("placa", k, s.get("src"), W, bh)
    if fijo and pk in _C:
        col, Y = _C[pk]
    else:
        if s.get("recorte") and s.get("src") not in (None, "black"):
            fr = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))
            x0r, y0r, x1r, y1r = s["recorte"]
            sh, sw = fr.shape[:2]
            fr = fr[int(y0r * sh):int(y1r * sh), int(x0r * sw):int(x1r * sw)]
            if s.get("flip"):
                fr = cv2.flip(fr, 1)
            if s.get("flip_v"):
                fr = cv2.flip(fr, 0)
            sc = max(W / fr.shape[1], bh / fr.shape[0])
            fr = cv2.resize(fr, (max(int(fr.shape[1] * sc + .5), W), max(int(fr.shape[0] * sc + .5), bh)), interpolation=cv2.INTER_CUBIC)
            oy, ox = (fr.shape[0] - bh) // 2, (fr.shape[1] - W) // 2
            col = np.ascontiguousarray(fr[oy:oy + bh, ox:ox + W])
        else:
            sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit", "color")}
            sp["cam"] = cam
            col = R.plate(sp, i, s["dur"], 1.0, W, bh)
        if cfg.get("suave"):
            col = cv2.GaussianBlur(col, (0, 0), cfg["suave"] * bh / 1080.0)
        nat = s.get("natural", {"mapa": "cielo_gris"})
        Y = cv2.cvtColor(col, cv2.COLOR_BGR2GRAY)
        if nat:
            col, Y = _natural(Y, nat, (k, s.get("src")), sa_figura_reel(W, bh, s["figura"], s["dur"] - 1) if s.get("figura") else None)
        if fijo:
            _C[pk] = (col, Y)
    # persona: figura por código, máscara en archivo o MediaPipe en vivo
    fg = s.get("figura")
    if fg:
        m = sa_figura_reel(W, bh, fg, i)
        col = _mix(_cuerpo_natural(W, bh, fg.get("seed", 7)), col, m)
    elif s.get("matte"):
        ms = {kk: v for kk, v in s.items() if kk in ("in", "speed", "flip", "fit")}
        ms["src"] = s["matte"]; ms["cam"] = cam
        m = cv2.cvtColor(R.plate(ms, i, s["dur"], 1.0, W, bh), cv2.COLOR_BGR2GRAY)
        m = cv2.GaussianBlur(cv2.convertScaleAbs(m, alpha=1.6, beta=-70), (0, 0), 1.5)
    elif s.get("persona", True):
        key = ("mt", s.get("src"), k, i)
        if key not in _C:
            sm = cv2.resize(col, (W // 3, bh // 3), interpolation=cv2.INTER_AREA)
            _C[key] = cv2.resize(sa_matte(sm), (W, bh), interpolation=cv2.INTER_LINEAR)
        m = cv2.GaussianBlur(cv2.convertScaleAbs(_C[key], alpha=1.6, beta=-70), (0, 0), 1.5)
    else:
        m = np.zeros((bh, W), np.uint8)
    inv = 255 - m

    def acabado(nombre, gain=1.0):
        if nombre == "color":
            return col if gain == 1.0 else cv2.convertScaleAbs(col, alpha=gain)
        if nombre == "claro":                                                                      # persona recortada sobre blanco
            c = cfg["claro"]
            pg = cv2.cvtColor(cv2.cvtColor(col, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            pp = cv2.addWeighted(col, 1 - c.get("desat", .6), pg, c.get("desat", .6), 0)
            return _mix(cv2.convertScaleAbs(pp, alpha=c.get("gain", 3.2), beta=c.get("sube", 4)), np.full_like(col, PE.hex2bgr(c.get("fondo", "#fcfcfc"))), m)
        if nombre == "negativo":
            return _negativo(col, cfg["negativo"])
        rj = _rojo_reel(Y, W, bh, cfg, gain)                                                       # "silueta"
        ng = s.get("negro", 1.0)
        return cv2.multiply(rj, cv2.merge([inv, inv, inv]), scale=1 / 255) if ng >= 1 else _mix(cv2.convertScaleAbs(col, alpha=1 - ng), rj, m)

    est, mk, p, acc = "color", None, 0.0, 0
    pat = s.get("patron", [[s["dur"], "silueta"]])
    for seg in pat:
        if i < acc + seg[0] or seg is pat[-1]:
            est = seg[1]; mk = seg[2] if len(seg) > 2 else None
            p = min(max((i - acc) / max(seg[0] - 1, 1), 0), 1)
            break
        acc += seg[0]
    if not mk:
        out = acabado(est)
    else:
        mm = _mascara(W, bh, mk, p)
        if "dentro" in mk:
            den, fue = acabado(mk["dentro"], mk.get("gain", 1.0)), acabado(est)
        else:
            den, fue = acabado(est, mk.get("gain", cfg["gain_ventana"] if est == "silueta" else 1.0)), col
        out = fue.copy()
        sel = mm > 0
        out[sel] = den[sel]
        fl = mk.get("filo")
        if fl and "y0" in mk:                                                                      # filo: línea de 2–8 px en un lado de la ventana
            px = fl.get("px", [4, 8])
            g = int(round((px[0] + (px[1] - px[0]) * p) * bh / 1080.0))
            xa, xb = int(round(mk.get("x0", 0) * W)), int(round(mk.get("x1", 1) * W))
            ya, yb = int(round(mk.get("y0", 0) * bh)), int(round(mk.get("y1", 1) * bh))
            cfl = PE.hex2bgr(fl.get("color", "#000000"))
            if fl.get("lado", "arriba") == "arriba":
                out[ya:ya + g, xa:xb] = cfl
            else:
                out[yb - g:yb, xa:xb] = cfl
    if bh == R.H:
        return out
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = out
    return f


def sa_silueta_reel(R, s, i, k):
    """Atajo: sa_silueta_roja con "perfil": "reel" (valores medidos en DdmKrMEN_b- como predeterminados)."""
    return _silueta_reel(R, s, i, k)



# ───────────────────────── gráficos ─────────────────────────
def sa_texto(frame, g, lf, W, H, seed, R):
    """Palabra del gancho o CTA. Claves: text, size (fracción del alto), weight, color, x, y, caja (color de placa) , pop (cuadros)."""
    px = int(g.get("size", .06) * H)     # fracción del alto: en 16:9 usa ~1.6× el size de vertical (0.075 → 0.12)
    rgba = PE.fit_w(PE.text_rgba(g["text"], px, g.get("weight", "Black"), g.get("color", "#ffffff"), g.get("tracking", -0.02)), .9 * W)
    sc = 1.0
    if g.get("pop") and lf < g["pop"]:
        sc = 1.25 - .25 * PE.EASE["out"](lf / g["pop"])
    cx, cy = int(g.get("x", .5) * W), int(g.get("y", .5) * H)
    if g.get("caja"):
        h_, w_ = rgba.shape[:2]
        pad = int(px * .35)
        cv2.rectangle(frame, (cx - w_ // 2 - pad, cy - h_ // 2 - pad // 2), (cx + w_ // 2 + pad, cy + h_ // 2 + pad // 2), PE.hex2bgr(g["caja"]), -1)
    PE.blit(frame, rgba, cx, cy, 1.0, sc)


SHOTS = {"sa_plano": sa_plano, "sa_blanco": sa_blanco, "sa_figura": sa_figura, "sa_contador": sa_contador, "sa_letreros": sa_letreros,
         "sa_espiral": sa_espiral, "sa_ojo": sa_ojo, "sa_esfera": sa_esfera, "sa_silueta_roja": sa_silueta_roja, "sa_silueta_reel": sa_silueta_reel}
GFX = {"sa_texto": sa_texto}
TRANS = {}
POST = {}
