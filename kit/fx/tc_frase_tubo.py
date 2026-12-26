"""Frase en tubo CRT (skill frase-en-tubo-crt): escena «tc_tubo», la voz de una máquina que te habla.

Letra blanca apretada dentro de un tubo curvo casi negro: entra por golpes (un instante fina e inclinada y luego negra),
salta, parpadea, se ensancha, se separa en rojo y azul hacia las orillas y a veces deja ver una toma muy oscura detrás.
"""
import math, cv2, numpy as np
PE = globals().get("PE")
_C = {}
CAP = .727                                   # alto de mayúscula de Inter respecto a su cuerpo


def _palabra(t, px, fino, tr=None):
    """Cobertura (0–255) de una palabra, recortada a lo ancho y con su línea de base fija. `fino` = delgada e inclinada."""
    k = (t, px, fino, tr)
    if k not in _C:
        peso = "Inter-Regular" if fino else "Inter-Black"
        a = PE.text_rgba(t, px, peso, "#ffffff", (-.012 if fino else -.034) if tr is None else tr)[..., 3]
        f = PE.font("Inter-Black", px)
        asc, _ = f.getmetrics()
        cols = np.flatnonzero(a.max(0) > 8)
        a = a[:, cols[0]:cols[-1] + 1] if len(cols) else a
        top = (a.shape[0] - sum(f.getmetrics())) // 2                  # margen que añade text_rgba
        base = top + asc
        a = a.copy()
        if fino:                                                       # inclinada el primer instante
            h, w = a.shape
            m = np.float32([[1, -.21, .21 * base], [0, 1, 0]])
            a = cv2.warpAffine(a, m, (w + int(h * .21), h))
        _C[k] = (a, base)
    return _C[k]


def _pega(lienzo, a, x, y):
    H, W = lienzo.shape
    h, w = a.shape
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if X1 > X0 and Y1 > Y0:
        lienzo[Y0:Y1, X0:X1] = cv2.max(lienzo[Y0:Y1, X0:X1], a[Y0 - y:Y1 - y, X0 - x:X1 - x])


def _frase(R, fr, g, W, H):
    """Capa de letra (gris) de la frase activa en el cuadro g y la caja de cada palabra {palabra: (x, base, ancho, alto)}.

    La frase es un bloque que llena `ancho` (.82 del cuadro): `tam` solo reparte el tamaño entre renglones. `pesos` = «f» o «n»
    por renglón. Al entrar tartamudea: `brinco` es una lista de cuadros [escala, dx, dy, fino, tracking]."""
    lienzo = np.zeros((H, W), np.uint8)
    v = PE.fmt(W, H) == "v"
    t = g - fr["f"]
    renglones = fr["t_v"] if v and "t_v" in fr else fr["t"]
    tam = fr.get("tam_v", fr.get("tam", 1.0)) if v else fr.get("tam", 1.0)
    pesos = fr.get("pesos", "n" * len(renglones))
    if tam == "ajusta":                                       # cada renglón crece hasta llenar el ancho (hasta 2.6 veces el más chico)
        an = [sum(_palabra(p.lstrip("+"), 100, pesos[k] == "f")[0].shape[1] + (0 if p[0] == "+" else 20) for p, _ in ren) - 20 for k, ren in enumerate(renglones)]
        tam = [min(max(an) / a, 2.6) for a in an]
    tam = tam if isinstance(tam, list) else [tam] * len(renglones)
    br = fr.get("brinco", [])
    br = br[t] if t < len(br) else None
    tr = br[4] if br and len(br) > 4 else None
    ref = 100
    def largo(ren, px, fino, tr=None):
        an = [_palabra(p.lstrip("+"), px, fino, tr)[0].shape[1] for p, _ in ren]
        return an, sum(an) + int(px * .20) * sum(1 for p, _ in ren[1:] if p[0] != "+")
    # el bloque se mide con la letra en reposo: el tartamudeo no cambia el tamaño, solo lo desborda
    anchos = [largo(ren, int(ref * tm), pesos[k] == "f")[1] for k, (ren, tm) in enumerate(zip(renglones, tam))]
    aire = [.40 if any(c in 'ÁÉÍÓÚÑ' for p, _ in ren for c in p) else .27 for ren in renglones]      # el acento pide más aire
    alto1 = sum(ref * tm * CAP for tm in tam) + sum(ref * tm * CAP * ai for tm, ai in zip(tam[1:], aire[1:]))
    esc = min(W * fr.get("ancho_v" if v else "ancho_h", fr.get("ancho", .82 if v else .74)) / max(anchos), H * fr.get("alto_h", .56) / alto1)
    filas, alto = [], 0
    for k, (ren, tm) in enumerate(zip(renglones, tam)):
        px = max(8, int(ref * tm * esc))
        if k:
            alto += px * CAP * aire[k]
        alto += px * CAP
        filas.append((ren, px, pesos[k] == "f"))
    y = H * fr.get("y", .47 if v else .5) - alto / 2
    x0 = (W - max(anchos) * esc) / 2
    cajas = {}
    for k, (ren, px, fino_) in enumerate(filas):
        if k:
            y += px * CAP * aire[k]
        base = y + px * CAP
        _, tot = largo(ren, px, fino_)
        x = x0 if fr.get("izq", True) else (W - tot) / 2
        for j, (palabra, cuando) in enumerate(ren):
            if j:
                x += int(px * (.01 if palabra[0] == "+" else .20))      # «+» = pegada a la anterior
            palabra = palabra.lstrip("+")
            an = _palabra(palabra, px, fino_)[0].shape[1]
            cajas[palabra] = (x, base, an, px * CAP)
            if t >= cuando:
                fino = fino_ or t - cuando < fr.get("fino", 2) or bool(br and br[3])
                a, b = _palabra(palabra, px, fino, tr)
                _pega(lienzo, a, int(x), int(base - b))
            x += an
        y += px * CAP
    # se ensancha despacio y, si se pide, da un golpe a lo ancho
    sx = 1 + fr.get("ensancha", .02) * min(1.0, t / 45)
    sy = 1 + fr.get("ensancha", .02) * .5 * min(1.0, t / 45)
    dx = dy = 0.0
    for gf in fr.get("golpes", []):
        if 0 <= t - gf < 2:
            sx *= 1.16 - .08 * (t - gf)
            dx += (.05 - .08 * (t - gf)) * W
    if br:
        sx, sy, dx, dy = sx * br[0], sy * br[0], br[1] * W, br[2] * H
    if abs(sx - 1) > .001 or dx or dy:
        cx, cy = W / 2, H * fr.get("y", .47 if v else .5)
        M = np.float32([[sx, 0, cx * (1 - sx) + dx], [0, sy, cy * (1 - sy) + dy]])
        lienzo = cv2.warpAffine(lienzo, M, (W, H), flags=cv2.INTER_LINEAR)
    for rb in fr.get("rebanadas", []):
        if t == rb:
            rng = np.random.RandomState(PE.hash_estable("reb%d" % g) % (2 ** 31))
            y0 = int(H * .25)
            while y0 < H * .75:
                alto_ = rng.randint(max(2, H // 120), H // 30)
                lienzo[y0:y0 + alto_] = np.roll(lienzo[y0:y0 + alto_], int(rng.uniform(-.07, .07) * W), 1)
                y0 += int(alto_ * 1.6)
    return lienzo, cajas


def _anzuelo(lienzo, cajas, gg, g, W, H):
    """Un anzuelo baja, engancha la palabra y se la lleva hacia arriba."""
    x, base, an, alto = cajas[gg["palabra"]]
    t = (g - gg["f"]) / float(gg["n"])
    A = alto * 3.1                                           # tamaño del anzuelo
    px, py = x + an * gg.get("donde", .5), base - alto * .30      # punto donde pica
    baja, jala = gg.get("baja", .38), gg.get("jala", .72)
    if t < baja:
        d = -(1 - PE.EASE["out_expo"](t / baja)) * (py + A)
    elif t < jala:
        d = math.sin((t - baja) * 60) * alto * .06
    else:
        d = -((t - jala) / (1 - jala)) ** 2 * H * .75
    if t >= jala:                                            # la palabra se va con él, tantito girada
        y0, y1 = int(max(0, base - alto * 1.18)), int(min(H, base + alto * .35))
        x0, x1 = int(max(0, x - alto * .3)), int(min(W, x + an + alto * .45))        # con aire: la frase ya se ensanchó
        trozo = lienzo[y0:y1, x0:x1].copy()
        lienzo[y0:y1, x0:x1] = 0
        capa = np.zeros_like(lienzo)
        capa[y0:y1, x0:x1] = trozo
        M = cv2.getRotationMatrix2D((px, py), 9 * min(1, (t - jala) * 6), 1)
        M[1, 2] += d
        capa = cv2.warpAffine(capa, M, (W, H))
        n = max(3, int(alto * .22)) | 1
        lienzo[:] = cv2.max(cv2.subtract(lienzo, cv2.dilate(capa, np.ones((n, n), np.uint8))), capa)
    m, luz = _metal(int(A))
    k = m.shape[0] / 5.0                                     # la punta queda en (1.0, 3.4) k de su lámina
    ox, oy = int(px - 1.0 * k), int(py + d - 3.55 * k)
    capa, mask = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    _pega(capa, _grano(luz, g), ox, oy)
    _pega(mask, m, ox, oy)
    cv2.line(capa, (int(ox + 2.62 * k), oy + int(.45 * k)), (int(ox + 2.62 * k), 0), 150, max(1, int(k * .07)), cv2.LINE_AA)   # sedal
    mask = cv2.max(cv2.dilate(mask, np.ones((max(3, int(k * .22)) | 1,) * 2, np.uint8)), capa)
    lienzo[:] = cv2.max(cv2.multiply(lienzo, cv2.bitwise_not(mask), scale=1 / 255), capa)


def _metal(A):
    """Lámina con un anzuelo de alambre torneado: grosor que se afila, rebaba y brillo de un lado. Devuelve (máscara, luz)."""
    k_ = ("metal", A)
    if k_ in _C:
        return _C[k_]
    S = max(220, A * 2)
    k = S / 5.0
    m = np.zeros((S, int(S * .72)), np.uint8)
    pts = [(2.62, .55, .17), (2.60, 1.4, .18), (2.60, 2.6, .20)]
    pts += [(1.80 + .80 * math.cos(q), 3.45 + 1.02 * math.sin(q), .21 - .02 * q) for q in np.linspace(0, math.pi * .97, 26)]
    pts += [(1.0, 3.2, .13), (1.04, 2.75, .08), (1.10, 2.25, .015)]
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        for q in np.linspace(0, 1, 40):
            cv2.circle(m, (int((x0 + (x1 - x0) * q) * k * 8), int((y0 + (y1 - y0) * q) * k * 8)), int(max(.6, (r0 + (r1 - r0) * q) * k) * 8), 255, -1, cv2.LINE_AA, 3)
    cv2.fillPoly(m, [np.int32(np.array([[1.10, 2.6], [1.50, 3.05], [1.06, 2.95]]) * k)], 255, cv2.LINE_AA)       # rebaba
    cv2.circle(m, (int(2.62 * k), int(.42 * k)), int(.25 * k), 255, max(2, int(.13 * k)), cv2.LINE_AA)
    # volumen: relieve de la distancia a la orilla, con la luz desde arriba a la izquierda
    dt = cv2.GaussianBlur(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5), (0, 0), max(1, k * .03))
    gx, gy = cv2.Sobel(dt, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(dt, cv2.CV_32F, 0, 1, ksize=3)
    n = (gx * .8 + gy * .6) / 8
    luz = np.clip(np.where(m > 60, 120 + n * 190 + (dt / max(.01, dt.max())) * 60, 0), 0, 255).astype(np.uint8)
    f = A / float(S)
    _C[k_] = (cv2.resize(m, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), cv2.resize(luz, None, fx=f, fy=f, interpolation=cv2.INTER_AREA))
    return _C[k_]


def _grano(a, g):
    """Contraste de foto mal pasada: grano que hierve cada 3 cuadros y medios tonos que se van a blanco o negro."""
    rng = np.random.RandomState(PE.hash_estable("gr_gag%d" % (g // 3)) % (2 ** 31))
    h, w = a.shape
    r = cv2.resize(rng.randint(0, 110, (max(2, h // 2), max(2, w // 2))).astype(np.uint8), (w, h), interpolation=cv2.INTER_LINEAR)
    x = cv2.subtract(cv2.add(a, cv2.multiply(r, a, scale=1 / 150)), 45)
    return cv2.LUT(x, np.clip((np.arange(256) - 50) * 2.0, 0, 255).astype(np.uint8))


def _sol(lienzo, cajas, gg, g, W, H, foto):
    """La última letra se vuelve sol (una foto en grises con su corona), se queda un momento y luego se come la pantalla."""
    x, base, an, alto = cajas[gg["palabra"]]
    pre = _palabra(gg["palabra"][:-1], 100, False)[0].shape[1] / float(_palabra(gg["palabra"], 100, False)[0].shape[1])
    ox = x + an * pre
    t = (g - gg["f"]) / float(gg["n"])
    lienzo[int(max(0, base - alto * 1.45)):int(base + alto * .1), int(ox + alto * .02):int(min(W, x + an + alto * .12))] = 0
    e = gg.get("espera", .45)
    cx, cy, r, gana = ox + (x + an - ox) / 2 + alto * .10, base - alto / 2, alto * .47, 3.0
    if t > e:
        q = (t - e) / (1 - e)
        q = q * q * (3 - 2 * q)
        r += (math.hypot(W, H) * .60 - r) * q ** 2.4
        cx, cy = cx + (W / 2 - cx) * q, cy + (H * .5 - cy) * q
        gana += 9 * q ** 1.6                                     # al crecer se quema hasta el blanco
    esc = r / (foto.shape[0] * .437)                               # radio del disco dentro de la foto
    M = np.float32([[esc, 0, cx - foto.shape[1] / 2 * esc], [0, esc, cy - foto.shape[0] / 2 * esc]])
    s = cv2.warpAffine(foto, M, (W, H), flags=cv2.INTER_LINEAR if esc > .6 else cv2.INTER_AREA)
    if esc < .6:
        s = cv2.warpAffine(cv2.GaussianBlur(foto, (0, 0), .35 / esc), M, (W, H), flags=cv2.INTER_LINEAR)
    s = cv2.convertScaleAbs(cv2.subtract(s, 26), alpha=gana)
    n = np.zeros((H, W), np.uint8)
    cv2.circle(n, (int(cx), int(cy)), int(r * 1.03), 255, -1, cv2.LINE_AA)
    lienzo[:] = cv2.max(cv2.multiply(lienzo, cv2.bitwise_not(n), scale=1 / 255), s)


def _tubo(W, H, forma):
    """Máscara del vidrio (bordes abombados) y mapas de curvatura por canal (separa rojo y azul hacia las orillas)."""
    k = ("tubo", W, H, str(forma))
    if k not in _C:
        x0, y0, x1, y1, panza = forma
        cx, cy, hw, hh = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H, (x1 - x0) / 2 * W, (y1 - y0) / 2 * H
        s = np.linspace(-1, 1, 60)
        der = [(cx + hw * (1 - panza * v * v), cy + hh * v) for v in s]
        aba = [(cx + hw * (1 - panza) * u, cy + hh * (1 - panza * .35 * u * u)) for u in s[::-1]]
        izq = [(cx - hw * (1 - panza * v * v), cy + hh * v) for v in s[::-1]]
        arr = [(cx + hw * (1 - panza) * u, cy - hh * (1 - panza * .35 * u * u)) for u in s]
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round(np.array(arr + der + aba + izq) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        m = cv2.GaussianBlur(m, (0, 0), max(1.0, min(W, H) * .0045))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        mapas = []
        for c in (.9885, 1.0, 1.0115):                                  # B, G, R
            f = (1 + .055 * u * u + .06 * v * v) * .965
            mx = (u * f * (W / 2) * c + W / 2).astype(np.float32)
            my = (v * (1 + .03 * u * u) * .99 * (H / 2) * c + H / 2).astype(np.float32)
            mapas.append(cv2.convertMaps(mx, my, cv2.CV_16SC2))
        d = np.clip(1 - ((u * u) * .55 + (v * v) * .45), 0, 1)
        fondo = cv2.merge([(3 + d * c).astype(np.uint8) for c in (4.0, 4.4, 3.8)])
        lineas = np.full((H, W), 255, np.uint8)
        paso = max(3, H // 360)
        lineas[::paso] = 214
        _C[k] = (cv2.merge([m] * 3), mapas, fondo, cv2.merge([lineas] * 3))
    return _C[k]


def _toma(R, fo, g, W, H):
    so = R.source(fo["src"])
    im = so.frame(fo.get("in", 0) + (g - fo["f"]) / R.fps * fo.get("speed", 1.0))
    h, w = im.shape[:2]
    z = fo.get("zoom", 1.0) * (1 + fo.get("empuja", .05) * (g - fo["f"]) / max(1, fo["n"]))
    esc = max(W / w, H / h) * z
    fx, fy = fo.get("foco_v" if PE.fmt(W, H) == "v" else "foco", [.5, .5])
    ox = min(0, max(W - w * esc, W / 2 - fx * w * esc))
    oy = min(0, max(H - h * esc, H / 2 - fy * h * esc))
    im = cv2.warpAffine(im, np.float32([[esc, 0, ox], [0, esc, oy]]), (W, H), flags=cv2.INTER_LINEAR)
    gris = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    im = cv2.addWeighted(im, fo.get("color", .35), cv2.merge([gris] * 3), 1 - fo.get("color", .35), 0)
    lut = (np.clip(np.power(np.arange(256) / 255, fo.get("gamma", 1.5)) * 255 * fo.get("luz", .3), 0, 255)).astype(np.uint8)
    return cv2.LUT(im, lut)


def _estatica(g, W, H, nivel, semilla):
    """Señal perdida a cuadro completo (sin vidrio): lluvia fina en curvas arriba y abajo, bloques de código de barras al
    centro, dos o tres franjas quemadas y el rojo, verde y azul corridos. Todo pasa por una curva de barril más cerrada."""
    k = ("est", semilla, W, H)
    if k in _C:
        return cv2.convertScaleAbs(_C[k], alpha=nivel)
    rng = np.random.RandomState(PE.hash_estable("est%s" % semilla) % (2 ** 31))
    h, w = 480, 300 if H >= W else 760
    def ruido(a, b, cx=1.0):
        return cv2.resize(rng.rand(max(2, a), max(2, b)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR if cx else cv2.INTER_NEAREST)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    fino = cv2.blur(rng.rand(h, w).astype(np.float32), (5, 1))
    motas = np.clip((fino - .60) * 7, 0, 1)
    nube = np.clip((ruido(9, 4) - .47) * 3.6, 0, 1)
    lluvia = np.clip(motas * (.25 + 1.2 * nube) + nube * np.clip((fino - .35) * 3, 0, 1) * .85, 0, 1)
    # bloques: renglones de alto desigual con columnas que se repiten de uno a otro
    cols = np.repeat(rng.rand(1, w // 4 + 1), 4, 1)[:, :w].astype(np.float32)
    gordas = np.repeat(rng.rand(1, w // 12 + 1), 12, 1)[:, :w].astype(np.float32)
    bloque = np.zeros((h, w), np.float32)
    y = int(h * rng.uniform(.24, .30))
    fin = int(h * rng.uniform(.74, .80))
    while y < fin:
        a = int(rng.choice([4, 6, 9, 14, 24]))
        r = rng.rand()
        if r < .20:
            z = np.zeros((1, w), np.float32)                              # hueco negro
        elif r < .44:
            z = np.clip((np.roll(cols, rng.randint(w)) - .45) * 2.6, 0, 1)      # franja quemada con rayado
            z = np.maximum(z, np.clip((cv2.resize(rng.rand(1, 5).astype(np.float32), (w, 1)) - .62) * 4, 0, 1))
        else:
            z = np.clip((gordas - .80) * 8, 0, 1) + np.clip((cols - .55), 0, 1) * .55
        ren = np.ones((a, 1), np.float32)
        if .44 <= r:
            ren[::4] = .25
            ren[1::4] = .55
        bloque[y:y + a] = (z * ren)[:max(0, min(a, h - y))]
        y += a
    centro = ((yy > .24) & (yy < .80)).astype(np.float32)
    s = np.clip(lluvia * (1 - centro * .55) + bloque, 0, 1)
    y0 = rng.uniform(.38, .46)                                           # la franja que se quema detrás de la frase
    s = np.maximum(s, np.exp(-((yy - y0) / .035) ** 2) * np.clip(ruido(3, 7) * 1.9 - .35, 0, 1))
    s = np.maximum(s, np.exp(-((yy - .93) / .03) ** 2) * np.clip(ruido(2, 5) * 2 - .5, 0, 1))
    s = (s * 255).astype(np.uint8)
    d = 4 if H >= W else 6
    img = cv2.merge([np.roll(s, d, 1), s, np.roll(s, -d, 1)])
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
    v, u = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    f = .70 + .148 * (u * u + v * v)
    img = cv2.remap(img, ((u * f * .5 + .5) * W).astype(np.float32), ((v * f * .5 + .5) * H).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    peq = cv2.GaussianBlur(cv2.resize(img, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), min(W, H) / 400)
    img = cv2.addWeighted(img, .88, cv2.resize(peq, (W, H), interpolation=cv2.INTER_LINEAR), .55, 0)
    for v_ in [q for q in _C if q[0] == "est"][:-3]:
        _C.pop(v_)
    _C[k] = img
    return cv2.convertScaleAbs(img, alpha=nivel)


def tc_tubo(R, s, i, k):
    """Plano: frases [{f, t: [[[palabra, cuadro]…] por renglón], tam, pesos, brinco, golpes, y}], gags [{tipo, f, n, palabra}],
    fondos [{f, n, src, in, luz}], estatica [[cuadro, duración]], parpadeos [cuadros], apaga (cuadro),
    tubo_h / tubo_v [x0, y0, x1, y1, panza]."""
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    g = i + s.get("desde", 0)
    masc, mapas, fondo, lineas = _tubo(W, H, s.get("tubo_v", [.045, .07, .955, .93, .075]) if v else s.get("tubo_h", [.055, .05, .945, .95, .07]))
    img = fondo.copy()
    for fo in s.get("fondos", []):
        if fo["f"] <= g < fo["f"] + fo["n"]:
            t = g - fo["f"]
            ent = min(1.0, (t + 1) / max(1, fo.get("entra", 6)))
            img = cv2.addWeighted(img, 1.0, _toma(R, fo, g, W, H), ent, 0)
    nieve = None
    for f0, n in s.get("estatica", []):
        if f0 <= g < f0 + n:                                  # cada dibujo de estática dura 3 cuadros: así no parpadea
            nieve = _estatica(g, W, H, s.get("nivel_estatica", .95), "%d_%d" % (f0, (g - f0) // 3))
    act = [f for f in s["frases"] if f["f"] <= g < f.get("fin", 10 ** 9)]
    if act:
        fr = act[-1]
        letra, cajas = _frase(R, fr, g, W, H)
        for gg in s.get("gags", []):
            if gg["f"] <= g < gg["f"] + gg["n"]:
                if gg["tipo"] == "sol":
                    foto = R.source(gg["src"]).frame(0)
                    _sol(letra, cajas, gg, g, W, H, foto if foto.ndim == 2 else foto[..., 1])
                else:
                    _anzuelo(letra, cajas, gg, g, W, H)
    else:
        letra = np.zeros((H, W), np.uint8)
    brillo = 1.0 + .025 * math.sin(g * 2.1) + .015 * math.sin(g * 5.3)
    if g in s.get("parpadeos", []):
        brillo *= .28
    # curvatura: cada canal con su escala
    canales = [cv2.remap(letra, m1, m2, cv2.INTER_LINEAR) for m1, m2 in mapas]
    corr = max(1, int(round(min(W, H) * s.get("separacion", .0048))))          # rojo y azul corridos; más al entrar
    if act and g - act[-1]["f"] < 4 or any(0 <= g - act[-1]["f"] - q < 2 for q in (act[-1].get("golpes", []) if act else [])):
        corr *= 3
    canales[0] = np.roll(canales[0], corr, 1)
    canales[2] = np.roll(canales[2], -corr, 1)
    tx = cv2.merge(canales)
    tx = cv2.GaussianBlur(tx, (0, 0), max(.6, min(W, H) * .0016))
    peq = cv2.resize(tx, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    halo1 = cv2.resize(cv2.GaussianBlur(peq, (0, 0), min(W, H) / 540), (W, H), interpolation=cv2.INTER_LINEAR)
    halo2 = cv2.resize(cv2.GaussianBlur(peq, (0, 0), min(W, H) / 95), (W, H), interpolation=cv2.INTER_LINEAR)
    img = cv2.remap(img, mapas[1][0], mapas[1][1], cv2.INTER_LINEAR)
    luz = cv2.addWeighted(tx, .78 * brillo, halo1, .24 * brillo, 0)
    luz = cv2.addWeighted(luz, 1.0, halo2, .24 * brillo, 0)
    img = cv2.add(img, luz)
    tin = [(1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 1), (0, 1, 1)][PE.hash_estable('tin%d' % (g // 5)) % 5]     # el negro del tubo respira
    img = cv2.add(img, np.uint8([[tin]]).repeat(H, 0).repeat(W, 1)) if any(tin) else img
    img = cv2.multiply(img, lineas, scale=1 / 255)
    lleno = nieve is not None or any(gg["tipo"] == "sol" and gg["f"] + gg["n"] * (gg.get("espera", .45) + .22) <= g < gg["f"] + gg["n"] for gg in s.get("gags", []))
    if nieve is not None:
        img = cv2.add(cv2.subtract(nieve, cv2.convertScaleAbs(luz, alpha=.35)), luz)
    if not lleno:                                            # la estática y el sol se salen del vidrio
        img = cv2.multiply(img, masc, scale=1 / 255)
    # grano del tubo
    rng = np.random.RandomState(PE.hash_estable("gr%d" % g) % (2 ** 31))
    gr = cv2.resize(rng.randint(0, 11, (H // 2, W // 2)).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    img = cv2.add(img, cv2.multiply(cv2.merge([gr] * 3), masc, scale=1 / 255))
    # apagado: la imagen se aplasta en una línea y queda un punto
    ap = s.get("apaga")
    if ap is not None and g >= ap:
        t = g - ap
        out = np.zeros_like(img)
        if t < 5:
            h2 = max(3, int(H * (1 - t / 5) ** 2.2)); w2 = W
            z = cv2.resize(img, (w2, h2), interpolation=cv2.INTER_AREA)
            z = cv2.convertScaleAbs(z, alpha=1 + .45 * t)           # sube la luz sin aclarar lo negro
            out[H // 2 - h2 // 2:H // 2 - h2 // 2 + h2] = z
        else:
            w2 = int(W * .7 * max(0, 1 - (t - 5) / 6) ** 2) + 4
            cv2.ellipse(out, (W // 2, H // 2), (w2 // 2 + 2, max(2, H // 420)), 0, 0, 360, (int(235 * max(0, 1 - (t - 5) / 14)),) * 3, -1, cv2.LINE_AA)
            out = cv2.add(out, cv2.GaussianBlur(out, (0, 0), min(W, H) / 120))
        return out
    return img


SHOTS = {"tc_tubo": tc_tubo}
GFX = {}
TRANS = {}
POST = {}
