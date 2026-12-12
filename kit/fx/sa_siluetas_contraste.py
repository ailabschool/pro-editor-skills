"""sa_ · Siluetas de alto contraste (referencias Instagram De7QfA0T7fO y tutorial DdpGgJpO6Gs).

Dos familias:
 A) «Edit» 1‑bit: blanco y negro puros con punteado (tramado tipo ruido azul) en los medios tonos, resplandor en los
    blancos, cortes de 6–16 cuadros, sacudidas y franja horizontal centrada en un cuadro vertical.
 B) Silueta roja: sólido rojo multiplicado sobre el plano, persona recortada (MediaPipe) llevada a negro con la curva
    (255→0), alternancia plano a color / silueta, máscara que barre y sol circular detrás.

Escenas (SHOTS): sa_plano, sa_blanco, sa_figura, sa_contador, sa_letreros, sa_espiral, sa_ojo, sa_esfera, sa_silueta_roja.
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


def _tam(R, s):
    b = s.get("banda", BANDA)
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
    cw, ch = int(W * 1.5), int(bh * 1.6)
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
    M[0, 2] += W / 2 - cw / 2 + s.get("dx", -.02) * W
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


# ───────────────────────── gráficos ─────────────────────────
def sa_texto(frame, g, lf, W, H, seed, R):
    """Palabra del gancho o CTA. Claves: text, size (fracción del alto), weight, color, x, y, caja (color de placa) , pop (cuadros)."""
    px = int(g.get("size", .06) * H)
    rgba = PE.text_rgba(g["text"], px, g.get("weight", "Black"), g.get("color", "#ffffff"), g.get("tracking", -0.02))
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
         "sa_espiral": sa_espiral, "sa_ojo": sa_ojo, "sa_esfera": sa_esfera, "sa_silueta_roja": sa_silueta_roja}
GFX = {"sa_texto": sa_texto}
TRANS = {}
POST = {}
