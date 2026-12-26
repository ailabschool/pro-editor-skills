"""Franjas que arman la toma: una misma imagen se abre en franjas, marcos y ventanas y vuelve a cerrarse en el plano siguiente.

Escena `fr_franjas`. Todas las piezas muestran la MISMA toma en su mismo sitio (o más cerca), así la acción cruza de una a
otra. Con un mate, el jinete va entero por encima de las franjas. Ver skills/franjas-que-arman-la-toma."""
import numpy as np, cv2
PE = globals().get("PE")

_STOPS = [(0.0, "#0b0502"), (0.22, "#2e1a06"), (0.48, "#8a5a19"), (0.74, "#e2a94c"), (1.0, "#fff0c2")]
_LUT = {}


def _lut():
    if "oro" not in _LUT:
        x = np.linspace(0, 1, 256)
        cols = np.array([PE.hex2bgr(c) for _, c in _STOPS], np.float32)
        pos = [p for p, _ in _STOPS]
        _LUT["oro"] = np.dstack([np.interp(x, pos, cols[:, k]) for k in range(3)]).astype(np.uint8)
    return _LUT["oro"]


def _oro(img, expo=1.0, mezcla=0.74):
    """Un solo color dorado: mapa de degradado sobre la luminancia, con algo del color real."""
    if expo != 1.0:
        x = np.arange(256) / 255.0
        img = cv2.LUT(img, np.clip(255 * (1 - (1 - x) ** expo), 0, 255).astype(np.uint8))
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(cv2.LUT(g, _lut()), mezcla, img, 1 - mezcla, 0)


def _matriz(sw, sh, W, H, pl, t01):
    v = PE.fmt(W, H) == "v"
    c = list(pl.get("c_v" if v else "c", pl.get("c", (0.5, 0.5))))
    if v and "sigue_v" in pl:
        a, b = pl["sigue_v"]
        c[0] = a + (b - a) * t01
    z = pl.get("zoom_v" if v else "zoom", 1.0) * (1 + pl.get("empuja", 0.06) * t01)
    k = max(W / sw, H / sh) * z
    x = c[0] * sw - W / k / 2
    y = c[1] * sh - H / k / 2
    x = min(max(x, 0), sw - W / k) if sw * k >= W else (sw - W / k) / 2
    y = min(max(y, 0), sh - H / k) if sh * k >= H else sh - H / k        # con zoom < 1 solo crece el cielo
    return np.float64([[k, 0, -x * k], [0, k, -y * k]])


def _toma(R, pl, i, dur, con_mate=False):
    """Cuadro completo, ya en oro, de una toma. i = cuadros desde que entró."""
    W, H = R.W, R.H
    t = pl.get("in", 0) + max(i, 0) / R.fps * pl.get("vel", 1.0)
    f = R.source(pl["src"]).frame(t)
    sh, sw = f.shape[:2]
    M = _matriz(sw, sh, W, H, pl, i / max(1, dur))
    img = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    y0 = int(M[1, 2])
    if y0 > 1:                            # con zoom < 1 lo que crece arriba es cielo desenfocado, sin espejo visible
        alto = min(H, y0 + int(H * 0.06))
        chico = cv2.resize(img[y0:y0 + max(8, H // 40)], (W // 24, 1), interpolation=cv2.INTER_AREA)
        liso = cv2.resize(cv2.GaussianBlur(chico, (0, 0), 3), (W, alto), interpolation=cv2.INTER_LINEAR)
        rampa = np.clip((y0 + H * 0.06 - np.arange(alto)) / (H * 0.06), 0, 1).astype(np.float32)[:, None, None]
        img[:alto] = (liso * rampa + img[:alto] * (1 - rampa)).astype(np.uint8)
    img = _oro(img, pl.get("expo", 1.0))
    if not con_mate:
        return img, None
    m = R.source(pl["mate"]).frame(t)
    mh, mw = m.shape[:2]
    Mm = M.copy()
    Mm[0, 0] *= sw / mw
    Mm[1, 1] *= sh / mh
    m = cv2.warpAffine(m[..., 0], Mm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if Mm[1, 2] > 1:                      # el cielo reflejado arriba no lleva sujeto
        m[:int(Mm[1, 2])] = 0
    return img, m


def _e(i, a, dur):
    return PE.EASE["out_expo"](min(1.0, max(0.0, (i - a) / float(max(1, dur)))))


def _pega(out, img, rect, W, H, dx=0, dy=0, zoom=1.0, foco=(0.5, 0.5), borde=0, sombra=True, centra=None):
    """Franja: la porción `rect` de la imagen, corrida (dx, dy) junto con su contenido; con zoom, la misma escena más cerca."""
    x0, y0, x1, y1 = rect
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    fuente = img
    if zoom != 1.0:
        M = cv2.getRotationMatrix2D((foco[0] * W, foco[1] * H), 0, zoom)
        if centra is not None:           # acercamiento de verdad: el punto `foco` queda al centro del marco
            M[0, 2] += centra[0] - foco[0] * W
            M[1, 2] += centra[1] - foco[1] * H
        fuente = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    X0, Y0, X1, Y1 = int(round(x0 + dx)), int(round(y0 + dy)), int(round(x1 + dx)), int(round(y1 + dy))
    a0, b0, a1, b1 = max(X0, 0), max(Y0, 0), min(X1, W), min(Y1, H)
    if a1 <= a0 or b1 <= b0:
        return
    sx0, sy0 = int(round(x0)) + (a0 - X0), int(round(y0)) + (b0 - Y0)
    trozo = fuente[max(sy0, 0):max(sy0, 0) + (b1 - b0), max(sx0, 0):max(sx0, 0) + (a1 - a0)]
    if sombra:
        g = max(3, int(min(W, H) * 0.02))
        r = out[max(b0 - g, 0):min(b1 + g, H), max(a0 - g, 0):min(a1 + g, W)]
        r[:] = cv2.convertScaleAbs(r, alpha=0.72)
    out[b0:b0 + trozo.shape[0], a0:a0 + trozo.shape[1]] = trozo
    if borde:
        cv2.rectangle(out, (a0, b0), (a1 - 1, b1 - 1), (8, 12, 18), borde)


def _franjas(W, H, n, eje, hueco, caja=None):
    x0, y0, x1, y1 = caja or (0, 0, W, H)
    out = []
    for k in range(n):
        if eje == "v":
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            out.append((a + (hueco / 2 if k else 0), y0, b - (hueco / 2 if k < n - 1 else 0), y1))
        else:
            a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
            out.append((x0, a + (hueco / 2 if k else 0), x1, b - (hueco / 2 if k < n - 1 else 0)))
    return out


def fr_franjas(R, s, i, k):
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    dur = s["dur"]
    modo = s.get("modo", "tiras")
    g = max(4, int(min(W, H) * 0.009))
    a, ant = s["a"], s.get("de")
    previa = None
    if ant is not None:
        pa = dict(ant)
        pa["empuja"] = 0.06
        previa, _ = _toma(R, pa, ant["dur"] + i, ant["dur"])

    if modo == "abre":
        # el jinete solo en negro; las franjas de su propio cielo llegan una por una y al final llenan el cuadro
        img, m = _toma(R, a, i, dur, True)
        out = np.zeros((H, W, 3), np.uint8)
        n = 3 if v else 4
        c = _e(i, s.get("cierra", 38), 12)
        mx, my = W * 0.07 * (1 - c), H * (0.16 if v else 0.09) * (1 - c)
        for j, r in enumerate(_franjas(W, H, n, "v", g * 2.2 * (1 - c), (mx, my, W - mx, H - my))):
            en = s.get("desde", 10) + j * s.get("cada", 6)
            if i >= en:
                _pega(out, img, r, W, H, dy=(1 - _e(i, en, 9)) * H * 0.05 * (-1) ** j, sombra=False)
        sujeto = PE.mezcla(out, img, m)
        out = sujeto
    elif modo == "tiras":
        # la toma nueva entra en franjas que se corren sobre la anterior y cierran
        img, _ = _toma(R, a, i, dur)
        out = previa if previa is not None else np.zeros_like(img)
        eje = s.get("eje", "v")
        n = s.get("n", 3 if v else 5)
        orden = s.get("orden", [2, 0, 3, 1, 4])
        c = _e(i, s.get("cierra", 22), 10)
        for j, r in enumerate(_franjas(W, H, n, eje, g * 2 * (1 - c))):
            turno = orden[j % len(orden)] % n
            en = turno * s.get("cada", 3)
            if i < en:
                continue
            falta = 1 - _e(i, en, 16)
            signo = 1 if j % 2 else -1
            d = falta * signo * (H if eje == "v" else W) * 0.55
            _pega(out, img, r, W, H, dx=0 if eje == "v" else d, dy=d if eje == "v" else 0, sombra=c < 1)
    elif modo == "sujeto":
        # primero entra la persona siguiente sobre el plano que aún corre; detrás, su lugar llega en bandas
        img, m = _toma(R, a, i, dur, True)
        out = previa
        entra = 1 - _e(i, 0, 12)
        eje = s.get("eje", "h")
        n = s.get("n", 5 if v else 4)
        c = _e(i, s.get("cierra", 30), 10)
        for j, r in enumerate(_franjas(W, H, n, eje, g * 2 * (1 - c))):
            en = s.get("desde", 10) + j * s.get("cada", 4)
            if i >= en:
                falta = 1 - _e(i, en, 14)
                _pega(out, img, r, W, H, dx=falta * W * (1 if j % 2 else -1), sombra=c < 1)
        dy = int(entra * H * 0.10)
        T = np.float64([[1, 0, 0], [0, 1, dy]])
        ms = cv2.warpAffine(m, T, (W, H))
        ss = cv2.warpAffine(img, T, (W, H), borderMode=cv2.BORDER_REFLECT)
        ms = cv2.convertScaleAbs(ms, alpha=_e(i, 0, 5))
        out = PE.mezcla(out, ss, ms)
    elif modo == "ventana":
        # la toma siguiente asoma en una ventana dentro de la anterior, más cerca, y crece hasta ocupar todo
        img, _ = _toma(R, a, i, dur)
        out = cv2.convertScaleAbs(previa, alpha=1 - 0.25 * _e(i, 0, 10))
        foco = tuple(s.get("foco_v" if v else "foco", (0.5, 0.5)))
        p = PE.EASE["inout"](min(1.0, max(0.0, (i - s.get("crece", 16)) / 12.0)))
        w0, h0 = W * (0.62 if v else 0.40), H * (0.34 if v else 0.46)
        abre = _e(i, 0, 9)
        cx = W * (foco[0] * (1 - p) + 0.5 * p)
        cy = H * (foco[1] * (1 - p) + 0.5 * p)
        ww = (w0 * abre) * (1 - p) + W * p
        hh = h0 * (1 - p) + H * p
        r = (max(0, cx - ww / 2), max(0, cy - hh / 2), min(W, cx + ww / 2), min(H, cy + hh / 2))
        _pega(out, img, r, W, H, zoom=1 + 0.35 * (1 - p), foco=foco, borde=0 if p >= 1 else max(2, g // 2), sombra=p < 1)
    else:                                              # "suelta": las franjas se van y queda una con lo que importa
        img, _ = _toma(R, a, i, dur)
        if previa is not None and i < 24:
            out = previa
            n = 3 if v else 5
            c = _e(i, 14, 9)
            for j, r in enumerate(_franjas(W, H, n, "v", g * 2 * (1 - c))):
                en = [1, 3, 0, 4, 2][j % 5] % n * 2
                if i >= en:
                    _pega(out, img, r, W, H, dy=(1 - _e(i, en, 12)) * H * 0.6 * (1 if j % 2 else -1), sombra=c < 1)
        else:
            out = img

    for mc in s.get("marcos", []):
        # marcos dentro del marco: la misma escena más cerca (o más lejos); la acción pasa de un lado al otro
        j = i - mc["en"]
        if j < 0 or i >= mc.get("fin", dur):
            continue
        img, _ = (img, None) if modo != "abre" else _toma(R, a, i, dur)
        sale = _e(i, mc.get("fin", dur) - 7, 7)
        entra = _e(i, mc["en"], 11)
        x0, y0, x1, y1 = mc.get("caja_v" if v else "caja")
        rs = (x0 * W, y0 * H, x1 * W, y1 * H)
        n = mc.get("n", 1)
        eje = mc.get("eje", "v")
        for q, r in enumerate(_franjas(W, H, n, eje, g * 1.6, rs) if n > 1 else [rs]):
            d = ((1 - entra) + sale) * (1 if q % 2 == 0 else -1) * (H if eje == "v" else W)
            _pega(out, img, r, W, H, dx=d if eje == "h" else 0, dy=d if eje == "v" else 0, zoom=mc.get("zoom_v" if v else "zoom", mc.get("zoom", 1.5)),
                  foco=tuple(mc.get("foco_v" if v else "foco", (0.5, 0.5))), borde=max(2, g // 3),
                  centra=((rs[0] + rs[2]) / 2, (rs[1] + rs[3]) / 2))

    ap = s.get("apaga")
    if ap and i >= ap["en"]:
        # el rancho se apaga franja por franja; queda la franja de en medio con los dos
        img = out.copy()
        x0, y0, x1, y1 = ap.get("queda_v" if v else "queda")
        n = 3 if v else 4
        izq = _franjas(W, H, n, "v", 0, (0, 0, x0 * W, H))
        der = _franjas(W, H, n, "v", 0, (x1 * W, 0, W, H))
        lista = [z for par in zip(izq, der[::-1]) for z in par]
        for q, r in enumerate(lista):
            p = _e(i, ap["en"] + q * ap.get("cada", 4), 12)
            if p <= 0:
                continue
            a0, b0, a1, b1 = [int(round(z)) for z in r]
            tira = img[b0:b1, a0:a1].copy()
            out[b0:b1, a0:a1] = 0
            d = int(p * H)
            if d < H:
                if q % 2:
                    out[b0:b1 - d, a0:a1] = tira[d:]
                else:
                    out[b0 + d:b1, a0:a1] = tira[:b1 - b0 - d]
        t = _e(i, ap["en"] + 8, 20)
        yy0, yy1 = int(H * y0 * t), int(H - H * (1 - y1) * t)
        out[:yy0] = 0
        out[yy1:] = 0
        sube = int(H * ap.get("sube_v" if v else "sube", 0) * _e(i, ap["en"] + 12, 22))
        if sube:                          # lo que queda sube a su lugar, lejos de la interfaz
            out = np.concatenate([out[sube:], np.zeros((sube, W, 3), np.uint8)])
    return out


# ---------------------------------------------------------------- fr_corte: el armado por cortes secos (el del reel medido)
_LUZ = {}


def _luz(img, pl):
    """Etalonaje por toma: `expo` (gama), `cont` (curva), `calor` (+ oro, - azul), `sat` y `dorar` (campo rojo o verde hacia trigo)."""
    k = tuple(pl.get(c, d) for c, d in (("expo", 1.0), ("cont", .25), ("calor", 0.0), ("sat", 1.0), ("dorar", 0.0)))
    if k not in _LUZ:
        e, c, t, s, d = k
        x = np.arange(256) / 255.0
        y = 1 - (1 - x) ** e
        y = y * (1 - c) + (y * y * (3 - 2 * y)) * c
        y = .012 + y * .972                                # negro apenas levantado y blanco sin quemar
        gan = (1 - .30 * t, 1 + .02 * t, 1 + .16 * t) if t > 0 else (1 - .10 * t, 1 - .03 * t, 1 + .26 * t)
        lut = np.dstack([np.clip(255 * y * g, 0, 255) for g in gan]).astype(np.uint8)
        L = np.array([.114, .587, .299])
        M = np.eye(3) * s + np.tile(L, (3, 1)) * (1 - s)   # orden B, G, R
        _LUZ[k] = (lut, M.astype(np.float32), d)
    lut, M, d = _LUZ[k]
    if d:                                                  # solo toca rojos y amarillos: el cielo azul y la sombra se quedan igual
        b, g, r = cv2.split(img)
        g = cv2.add(g, cv2.multiply(cv2.subtract(r, g), round(.52 * d, 3)))
        ama = cv2.subtract(cv2.min(r, g), b)
        img = cv2.merge([b, cv2.subtract(g, cv2.multiply(ama, .08 * d)), cv2.add(r, cv2.multiply(ama, .12 * d))])
    return cv2.LUT(cv2.transform(img, M), lut)


def _cuadro(R, pl, i, dur, con_mate=False):
    """Toma encuadrada y etalonada; `fondo` cambia lo que hay detrás del sujeto recortado y `cielo` llena un cielo quemado."""
    W, H = R.W, R.H
    t = pl.get("in", 0) + max(i, 0) / R.fps * pl.get("vel", 1.0)
    f = R.source(pl["src"]).frame(t)
    sh, sw = f.shape[:2]
    M = _matriz(sw, sh, W, H, pl, min(1.5, i / max(1, dur)))
    cru = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = _luz(cru, pl)
    if pl.get("cielo"):                                    # cielo blanco quemado: detrás del horizonte se pone otra sierra
        c = pl["cielo"]
        a, b = c.get("umbral", (182, 214))
        q = cv2.min(cv2.min(cru[..., 0], cru[..., 1]), cru[..., 2])
        q = cv2.LUT(q, np.clip((np.arange(256) - a) * 255.0 / (b - a), 0, 255).astype(np.uint8))
        q[int(H * c.get("hasta", .5)):] = 0
        n = max(3, int(min(W, H) * .0035)) | 1
        q = cv2.GaussianBlur(cv2.dilate(q, np.ones((n, n), np.uint8)), (0, 0), max(.6, min(W, H) * .0012))   # se come el filo claro del cerro
        img = PE.mezcla(img, _cuadro(R, dict({"empuja": pl.get("empuja", .05)}, **c), i, dur)[0], q)
    m = None
    if pl.get("mate") and (con_mate or pl.get("fondo")):
        q = R.source(pl["mate"]).frame(t)[..., 0]
        Mm = M.copy()
        Mm[0, 0] *= sw / q.shape[1]
        Mm[1, 1] *= sh / q.shape[0]
        m = cv2.warpAffine(q, Mm, (W, H), flags=cv2.INTER_LINEAR)
    if pl.get("fondo"):
        b, _ = _cuadro(R, dict({"empuja": pl.get("empuja", .05)}, **pl["fondo"]), i, dur)
        d = pl["fondo"].get("desenfoque", 0) * min(W, H)
        if d:
            q = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            b = cv2.resize(cv2.GaussianBlur(q, (0, 0), max(.4, d / 4)), (W, H), interpolation=cv2.INTER_LINEAR)
        img = PE.mezcla(b, img, m)
    return img, m


def fr_corte(R, s, i, k):
    """Un plano que se arma sobre el anterior, siempre a cortes secos:
      `sujeto`: cuadro en que aparece la figura recortada (necesita `mate`) · `todo`: cuadro en que la toma llena la pantalla
      `piezas`: [{en, fin, caja, caja_v, n, n_v, eje, cada, orden, cierra, escala}] franjas o ventana con la toma nueva.
    Con `escala` la pieza trae el cuadro completo en chico (y el sujeto se achica con él); sin ella es una mirilla a su sitio."""
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    dur, todo = s["dur"], s.get("todo", 0)
    suj = s.get("sujeto")
    img, m = _cuadro(R, s["a"], i, dur, suj is not None and suj <= i < todo)
    if i >= todo:
        return img
    de = s.get("de")
    out = _cuadro(R, de, de["dur"] + i, de["dur"])[0] if de else np.full((H, W, 3), 3, np.uint8)
    marco = None
    for p in s.get("piezas", []):
        if not p["en"] <= i < p.get("fin", 10 ** 9):
            continue
        x0, y0, x1, y1 = p.get("caja_v" if v else "caja", p.get("caja", (0, 0, 1, 1)))
        caja = (x0 * W, y0 * H, x1 * W, y1 * H)
        fuente = img
        if p.get("escala"):
            z = max(x1 - x0, y1 - y0)
            marco = np.float64([[z, 0, (x0 + x1) / 2 * W - z * W / 2], [0, z, (y0 + y1) / 2 * H - z * H / 2]])
            fuente = cv2.warpAffine(img, marco, (W, H), flags=cv2.INTER_LINEAR)
        n = p.get("n_v" if v else "n", p.get("n", 1))
        eje = p.get("eje_v" if v else "eje", p.get("eje", "v"))
        hueco = 0 if i >= p.get("cierra", 10 ** 9) else p.get("hueco", .011) * min(W, H)
        orden = p.get("orden", list(range(n)))
        for j, r in enumerate(_franjas(W, H, n, eje, hueco, caja)):
            if i >= p["en"] + (orden.index(j) if j in orden else j) * p.get("cada", 0):
                a0, b0, a1, b1 = [int(round(q)) for q in r]
                out[max(0, b0):b1, max(0, a0):a1] = fuente[max(0, b0):b1, max(0, a0):a1]
    if suj is not None and i >= suj:
        S, ms = img, m
        if marco is not None or s.get("marco"):             # el sujeto solo ya viene del tamaño del marco que lo espera
            mm = marco
            if mm is None:
                x0, y0, x1, y1 = s["marco_v" if v and "marco_v" in s else "marco"]
                z = max(x1 - x0, y1 - y0)
                mm = np.float64([[z, 0, (x0 + x1) / 2 * W - z * W / 2], [0, z, (y0 + y1) / 2 * H - z * H / 2]])
            S = cv2.warpAffine(img, mm, (W, H), flags=cv2.INTER_LINEAR)
            ms = cv2.warpAffine(m, mm, (W, H), flags=cv2.INTER_LINEAR)
        out = PE.mezcla(out, S, ms)
    return out


SHOTS = {"fr_franjas": fr_franjas, "fr_corte": fr_corte}
