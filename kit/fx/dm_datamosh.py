"""Datamosh por macrobloques: los pixeles de la toma anterior se quedan y los arrastra el movimiento de la nueva
(vectores de flujo óptico en bloques de 8, 16 y 32 px con orillas mezcladas) con estelas y escurrido, más el residuo
del códec (lo nuevo asoma por sus orillas), bloques que se refrescan poco a poco, bloques rotos tomados de las dos
tomas, canales separados de 3 a 8 px y textura sucia. No inventa colores y no lleva destellos.

Escena `dm_ruptura`: la pieza entera sin un solo cuadro clave. Una forma centrada muta de una toma a otra: cada golpe
aplica el residuo de la toma nueva sobre la referencia equivocada (la de otra toma), los bloques que casi no cambian se
saltan y quedan como picaduras de la imagen anterior, y los vectores de lo nuevo arrastran todo lo que ya había.

Escena `dm_toma` (transición suave entre dos tomas). Con `de` la toma entra derritiendo a la anterior durante `funde` cuadros; `animo` son tramos en los
que la imagen se vuelve a pegar dentro de la misma toma."""
import numpy as np, cv2
PE = globals().get("PE")

_EST = {}
_FLU = {}


def _cubre(img, W, H, foco, zoom):
    h, w = img.shape[:2]
    e = max(W / w, H / h) * zoom
    cw, ch = W / e, H / e
    x = min(max(foco[0] * w - cw / 2, 0), w - cw)
    y = min(max(foco[1] * h - ch / 2, 0), h - ch)
    if zoom < 1:                                     # más abierto que la toma: lo que falta se completa en espejo
        x = foco[0] * w - cw / 2 if cw <= w else (w - cw) / 2
        y = (h - ch) / 2 if ch > h else y
        x = min(max(x, 0), w - cw) if cw <= w else x
        return cv2.warpAffine(img, np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    M = np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _lee(R, src, t, W, H, foco, zoom):
    return _cubre(R.source(src).frame(t), W, H, foco, zoom)


def _ruido(seed, gh, gw):
    """Ruido por bloque en manchas: los bloques vecinos fallan juntos."""
    rg = np.random.default_rng(seed)
    a = rg.random((max(gh // 6, 2), max(gw // 6, 2))).astype(np.float32)
    a = cv2.resize(a, (gw, gh), interpolation=cv2.INTER_CUBIC)
    b = rg.random((gh, gw)).astype(np.float32)
    n = a * .65 + b * .35
    orden = np.argsort(n, axis=None, kind="stable")
    out = np.empty(n.size, np.float32)
    out[orden] = np.linspace(0, 1, n.size)
    return out.reshape(gh, gw)


def _sube(a, W, H, mb):
    """Rejilla de bloques -> cuadro completo, sin suavizar."""
    gh, gw = a.shape[:2]
    return cv2.resize(a, (gw * mb, gh * mb), interpolation=cv2.INTER_NEAREST)[:H, :W]


def _mezclado(seed, W, H, mb):
    """Ruido 0-1 en bloques de tres tamaños (medio, entero y doble) repartidos por zonas: no queda un mosaico parejo."""
    capas = []
    for n, t in enumerate((max(mb // 2, 2), mb, mb * 2)):
        capas.append(_sube(_ruido(seed + 31 * n, -(-H // t), -(-W // t)), W, H, t))
    z = _sube(_ruido(seed + 977, -(-H // (mb * 8)), -(-W // (mb * 8))), W, H, mb * 8)
    return np.where(z < .34, capas[0], np.where(z < .72, capas[1], capas[2]))


def _vectores(prev, cur, W, H, mb):
    """Vectores por macrobloque de 8, 16 o 32 px según cuánto varía el movimiento, con las orillas mezcladas."""
    esc = 4
    a = cv2.cvtColor(cv2.resize(prev, (W // esc, H // esc), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    b = cv2.cvtColor(cv2.resize(cur, (W // esc, H // esc), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    # flujo hacia atrás: de dónde viene cada bloque del cuadro nuevo
    f = cv2.calcOpticalFlowFarneback(b, a, None, .5, 3, 21, 3, 5, 1.1, 0) * esc
    capas = []
    for t in (max(mb // 2, 2), mb, mb * 2):
        g = cv2.resize(f, (-(-W // t), -(-H // t)), interpolation=cv2.INTER_AREA)
        capas.append(_sube(g, W, H, t))
    var = np.abs(capas[0] - capas[2]).sum(2)
    var = cv2.resize(cv2.resize(var, (-(-W // (mb * 2)), -(-H // (mb * 2))), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
    u = min(W, H) / 1080.0
    out = np.where((var > 3.0 * u)[..., None], capas[0], np.where((var > 1.0 * u)[..., None], capas[1], capas[2]))
    k = max(int(mb * .7) | 1, 3)
    return cv2.blur(out, (k, k))


def _fuerza_animo(s, i):
    for tramo in s.get("animo", []):
        a, b, v = tramo
        if a <= i < b:
            sube = min((i - a + 1) / 6.0, 1.0, (b - i) / 8.0)
            return float(v) * max(sube, 0)
    return 0.0


def dm_toma(R, s, i, k):
    """Plano: src, in, speed, dur, foco (foco_v), zoom; de {src, t, foco}, funde (cuadros), animo [[ini, fin, fuerza]],
    arrastre (multiplica los vectores), deriva [dx, dy] px por cuadro a 1080, residuo, bloque (px a 1080), bandas."""
    W, H = R.W, R.H
    vert = PE.fmt(W, H) != "h"
    foco = s.get("foco_v" if vert else "foco", s.get("foco", [.5, .5]))
    zoom = float(s.get("zoom", 1.0))
    t0, vel = float(s.get("in", 0)), float(s.get("speed", 1))
    tiempo = lambda j: t0 + j / R.fps * vel
    de = s.get("de")
    funde = int(s.get("funde", 0)) if de else 0
    animo = s.get("animo", [])
    limpio = i >= funde and not any(a <= i < b for a, b, _ in animo)
    cur = _lee(R, s["src"], tiempo(i), W, H, foco, zoom)
    if limpio:
        return cur

    u = min(W, H) / 1080.0
    mb = max(int(round(float(s.get("bloque", 16)) * u / 2) * 2), 4)
    seed = PE.hash_estable((s["src"], s.get("semilla", 1))) % (2 ** 31)
    # el tramo pegado en el que está este cuadro y desde dónde hay que acumular
    if i < funde:
        ini, fin, modo = 0, funde, "funde"
    else:
        ini, fin = next((a, b) for a, b, _ in animo if a <= i < b)
        modo = "animo"
    key = (s["src"], W, H, ini, fin, seed, s.get("de", {}).get("src"), tiempo(0))
    est = _EST.get(key)
    if est is None or est[0] > i:
        if modo == "funde":
            fv = de.get("foco_v" if vert else "foco", de.get("foco", [.5, .5]))
            buf = _lee(R, de["src"], float(de["t"]), W, H, fv, float(de.get("zoom", 1.0)))
        else:
            buf = _lee(R, s["src"], tiempo(ini), W, H, foco, zoom)
        est = (ini - 1, buf)
    j0, buf = est
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    prev = _lee(R, s["src"], tiempo(max(j0, 0)), W, H, foco, zoom)
    der = s.get("deriva", [0.0, 3.0])
    r_vez = _mezclado(seed, W, H, mb)
    # escurrido: columnas anchas y suaves, unas caen mucho y otras casi nada
    col = np.random.default_rng(seed + 5).random((1, max(W // int(90 * u + 1), 4))).astype(np.float32)
    col = cv2.resize(col, (W, 1), interpolation=cv2.INTER_CUBIC)
    col = cv2.resize(np.clip(col, 0, 1), (W, H), interpolation=cv2.INTER_NEAREST)
    k5 = max(int(9 * u) | 1, 3)
    for j in range(j0 + 1, i + 1):
        c = cur if j == i else _lee(R, s["src"], tiempo(j), W, H, foco, zoom)
        q = (j - ini + 1) / float(max(fin - ini, 1))
        fl = _vectores(prev, c, W, H, mb) * float(s.get("arrastre", 2.2))
        empuje = np.sin(np.pi * min(q, 1.0)) ** .5
        fl[..., 0] += der[0] * u
        fl[..., 1] -= (der[1] + 3.0) * u * (.15 + 2.6 * col ** 3) * empuje
        mx = X + fl[..., 0].astype(np.float32)
        my = Y + fl[..., 1].astype(np.float32)
        movido = cv2.remap(buf, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # estela: donde hay movimiento queda una copia del cuadro anterior detrás
        movido = cv2.addWeighted(movido, .8, buf, .2, 0)
        # al interpolar se ablanda: se le devuelve el filo, como el bloque que el códec repite
        movido = cv2.addWeighted(movido, 1.35, cv2.blur(movido, (3, 3)), -.35, 0)
        # residuo del códec: lo que cambió en la toma nueva se suma sobre los pixeles viejos
        pm = cv2.remap(prev, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        res = float(s.get("residuo", .65))
        movido = cv2.add(movido, cv2.convertScaleAbs(cv2.subtract(c, pm), alpha=res))
        buf = cv2.subtract(movido, cv2.convertScaleAbs(cv2.subtract(pm, c), alpha=res))
        if modo == "funde":
            # refresco por bloques: primero donde hay movimiento, al final todo
            mov = np.clip(np.hypot(fl[..., 0], fl[..., 1]) / (14 * u), 0, 1)
            llega = np.clip((q - .3) / .7, 0, 1) ** 1.6
            nuevo = (r_vez - .14 * mov) < llega * 1.08 - .03
        else:
            nuevo = r_vez < .01
        if nuevo.any():
            m = cv2.blur(nuevo.astype(np.uint8) * 255, (k5, k5))
            buf = PE.mezcla(buf, c, m)
        prev = c
    _EST[key] = (i, buf)
    while len(_EST) > 6:
        _EST.pop(next(iter(_EST)))

    q = (i - ini + 1) / float(max(fin - ini, 1))
    fuerza = np.sin(np.pi * min(q * .92 + .04, 1.0)) ** .6 if modo == "funde" else _fuerza_animo(s, i)
    out = buf.copy()
    # ánimo: a fuerza baja la toma limpia se asoma por debajo
    if modo == "animo":
        v = max(v for a, b, v in animo if a <= i < b)
        mezcla = min(fuerza / max(v, .01), 1) * v
        out = cv2.addWeighted(out, mezcla, cur, 1 - mezcla, 0)
    # bloques rotos: pixeles de la toma que se va o de la que llega, desplazados (ningún color inventado)
    if modo == "funde":
        fv = de.get("foco_v" if vert else "foco", de.get("foco", [.5, .5]))
        vieja = _lee(R, de["src"], float(de["t"]), W, H, fv, float(de.get("zoom", 1.0)))
    else:
        vieja = _lee(R, s["src"], tiempo(ini), W, H, foco, zoom)
    for n, fuente in enumerate((vieja, cur)):
        rc = _mezclado(seed + 100 + 7 * n + i // 3, W, H, mb)
        malos = rc < .055 * fuerza
        if malos.any():
            rg = np.random.default_rng(seed + 400 + n + i // 3)
            d = (int(rg.integers(-140, 141) * u), int(rg.integers(-60, 61) * u))
            m = cv2.blur(malos.astype(np.uint8) * 255, (k5, k5))
            out = PE.mezcla(out, np.roll(fuente, (d[1], d[0]), (0, 1)), m)
    # bandas horizontales corridas (la fila entera) y canales separados de 3 a 8 px
    rg = np.random.default_rng(seed + i // 3)
    for _ in range(int(round(float(s.get("bandas", 6)) * fuerza))):
        y = int(rg.integers(0, H - mb * 2))
        h = int(rg.integers(1, 5)) * mb // 2
        out[y:y + h] = np.roll(out[y:y + h], int(rg.integers(-70, 71) * u), 1)
    dx = int(round((3 + 5 * fuerza) * u)) if fuerza > .05 else 0
    if dx:
        out[..., 2] = np.roll(out[..., 2], dx, 1)
        out[..., 0] = np.roll(out[..., 0], -dx, 1)
    return _ensucia(out, fuerza, seed + i // 2, u, mb)


def _ensucia(out, f, seed, u, mb):
    """Textura de códec: filo crujiente, grumo en bloques chicos, huecos oscuros y la imagen un punto más apagada."""
    if f <= .02:
        return out
    H, W = out.shape[:2]
    k = max(int(7 * u) | 1, 3)
    out = cv2.addWeighted(out, 1 + .9 * f, cv2.blur(out, (k, k)), -.9 * f, 0)
    rg = np.random.default_rng(seed)
    t = max(mb // 4, 2)
    g = rg.normal(0, 1, (-(-H // t), -(-W // t))).astype(np.float32)
    g = _sube(g, W, H, t)
    manchas = _mezclado(seed + 55, W, H, mb)
    peso = np.where(manchas < .4, 17.0, 6.0).astype(np.float32) * f
    osc = np.where(manchas < .06, .62, 1.0).astype(np.float32)
    mult = (1 - .2 * f) * (1 - (1 - osc) * f)
    y = out.astype(np.float32) * mult[..., None] + (g * peso)[..., None] - 6 * f
    return np.clip(y, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- ruptura: sin cuadro clave de principio a fin
_RUP = {}


def _dobla(x):
    """Lo que se sale de 0-255 regresa: así truena el color cuando el residuo cae sobre la referencia equivocada."""
    x = np.abs(x)
    return np.where(x > 255, np.abs(510 - x), x)


def _manchas(rg, h, w, granos=((40, .28), (15, .22), (6, .17), (3, .08)), zona=.55):
    """Ruido de manchas de varios tamaños [(px, peso)], agrupado en zonas: picaduras de óxido, no puntitos parejos."""
    o = cv2.resize(rg.random((5, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * zona
    for g, p in granos:
        o += cv2.resize(rg.random((max(h // g, 2), max(w // g, 2))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * p
    return o


# hacia dónde truena el color cuando el residuo cae en la referencia equivocada (B, G, R)
_TRUENA = np.float32([[2.0, .50, .42], [.50, .40, .98], [.60, .95, .36], [1.45, .36, .58], [.26, .70, .84], [1.3, .95, .28]])


def _tinta(rn, h, w):
    """Dos colores repartidos por zonas de orilla rota: multiplicador por pixel."""
    p, q = rn.permutation(len(_TRUENA))[:2]
    m = np.clip((_manchas(rn, h, w, ((90, .5), (12, .12)), .5) - .55) * 9, 0, 1)[..., None]
    return _TRUENA[p] * (1 - m) + _TRUENA[q] * m


def _raspa(rg, h, w, vert, largo=26):
    """Rayitas de códec (−1 a 1): cortas y acostadas, o paradas si `vert`."""
    a, b = (max(h // largo, 2), w // 2) if vert else (h // 2, max(w // largo, 2))
    n = cv2.resize(rg.normal(0, 1, (a, b)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    return n


def _forma(modo, a, b):
    """La imagen que «quiere» aparecer, ya con el residuo de b mal restado. a, b en flotante 0-255."""
    if modo == "resta":                      # oscuro y de color profundo
        return np.abs(a * 1.15 - b * .85) * 1.1
    if modo == "claro":                      # negativo pálido: la piel naranja se vuelve azul
        d = 255 - np.abs(a * 1.0 - b * .22)
        return 96 + d * .52
    if modo == "canal":                      # cada canal resta el de junto: rojo, azul y verde hondos
        return np.stack([np.abs(a[..., 0] - b[..., 2] * .9), np.abs(a[..., 1] - b[..., 0] * .9), np.abs(a[..., 2] - b[..., 1] * .7)], 2) * 1.25
    if modo == "pliega":                     # solarizado
        return _dobla(a * 1.9 - b * .5)
    if modo == "negativo":
        return np.clip(np.abs(215 - a * 1.1) * .8, 0, 255)
    if modo == "ocre":                       # apagado, casi sin contraste, con el azul hundido
        g = a.mean(2, keepdims=True)
        return np.clip((a * .55 + g * .45) * np.float32([.62, .92, 1.02]) * .62 + np.abs(a - b) * np.float32([.30, .22, .16]) + 26, 0, 255)
    return np.clip((a - 70) * 1.45 + 60, 0, 255)       # "toma": la imagen casi limpia


def _seguro(img, mem, j, luz, fps):
    """Candado de destellos (regla de tres por segundo): lleva la cuenta de las veces que la luz sube; mientras hay cupo pasa
    tal cual y, si no lo hay, la zona solo puede subir menos de lo que cuenta como destello. Los golpes `luz` tienen el cupo
    apartado. El rojo puro se ensucia lo justo para no contar como rojo saturado."""
    b, g, r = img[..., 0], img[..., 1], img[..., 2]
    piso = np.where(r > 66, r * .40, 0)
    img[..., 0], img[..., 1] = np.maximum(b, piso), np.maximum(g, piso)
    lin = np.power(np.clip(cv2.resize(img, (32, 32), interpolation=cv2.INTER_AREA) / 255.0, 0, 1), 2.2) @ np.float32([.0722, .7152, .2126])
    lo = mem.get("lo")
    if lo is None:
        mem.update(lo=lin.copy(), sube=[j])
        return img
    lo = np.minimum(lo, lin)
    quiere = lin - lo > .085
    if quiere.mean() > .06:
        rec = [t for t in mem["sube"] if j - t < fps]
        prox = [t for t in luz if j < t < j + fps]
        if (rec and j - rec[-1] <= 1) or j in luz or len(rec) + len(prox) < 3:
            if not (rec and j - rec[-1] <= 1):
                rec.append(j)
            mem["sube"] = rec
            mem["lo"] = np.where(quiere, lin, lo)
            return img
    L = np.minimum(lin, lo + .083)
    mem["lo"] = np.minimum(lo + .0009, np.maximum(L, lo))
    k = np.power(np.clip(L / np.maximum(lin, 1e-4), .02, 1), 1 / 2.2).astype(np.float32)
    if k.min() < .995:
        img *= cv2.resize(cv2.GaussianBlur(k, (3, 3), 0), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None]
    return img


def dm_ruptura(R, s, i, k):
    """Plano único. `tomas` {nombre: {src, in, dur, c [x, y] centro del motivo (c_fin si camina), zoom, c_v, zoom_v}}; `golpes`
    [[cuadro, toma, modo, toma equivocada, picadura 0-1]] (modos: resta, claro, canal, pliega, negativo, ocre, toma);
    `luz` [cuadros] con cupo apartado para subir la luz de golpe; arrastre, macro (px del bloque a 540), parches (parte del
    cuadro que brinca con la toma equivocada), nucleo (la marca del centro que nunca se repone), raspa, semilla."""
    W, H = R.W, R.H
    vert = PE.fmt(W, H) != "h"
    S = 540
    w, h = (int(round(S * W / H / 2)) * 2, S) if W >= H else (S, int(round(S * H / W / 2)) * 2)
    T, G = s["tomas"], s["golpes"]
    sem = int(s.get("semilla", 1))
    mb = int(s.get("macro", 8))
    arr = float(s.get("arrastre", 2.4))

    def lee(n, j):
        t = T[n]
        d = float(t.get("dur", 3.0))
        q = (j / R.fps * float(t.get("vel", 1))) % (2 * d)
        q = q if q < d else 2 * d - q                    # de ida y vuelta: nunca brinca al inicio del clip
        c = t.get("c_v" if vert else "c", t.get("c", [.5, .5]))
        if "c_fin" in t:                                 # el motivo camina dentro de la toma: el centro lo sigue
            c = [c[e] + (t["c_fin"][e] - c[e]) * q / d for e in (0, 1)]
        z = float(t.get("zoom_v" if vert else "zoom", t.get("zoom", 1)))
        return _cubre(R.source(t["src"]).frame(float(t.get("in", 0)) + q), w, h, c, z)

    key = (repr(sorted(T.items(), key=lambda x: x[0])), repr(G), w, h, sem, arr, mb)
    est = _RUP.get(key)
    if est is None or est["j"] > i:
        est = {"j": -1, "buf": None, "mem": {}, "out": None}
        _RUP.clear()
        _RUP[key] = est
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for j in range(est["j"] + 1, i + 1):
        n = max([q for q, g in enumerate(G) if g[0] <= j] or [0])
        g = G[n]
        toma, modo, mala = g[1], g[2], g[3]
        pica = float(g[4]) if len(g) > 4 else .3
        desde = j - g[0]
        rg = np.random.default_rng(PE.hash_estable((sem, j)) % (2 ** 31))
        rn = np.random.default_rng(PE.hash_estable((sem, "g", n)) % (2 ** 31))
        a8 = lee(toma, j)
        a, b = a8.astype(np.float32), lee(mala, j).astype(np.float32)
        if modo in ("resta", "canal", "pliega"):             # el residuo guarda el detalle, no la mancha: textura al frente
            a += (a - cv2.blur(a, (41, 41))) * 1.1
        b += (b - cv2.blur(b, (41, 41))) * 1.3
        obj = _forma(modo, a, b)
        if modo in ("resta", "canal", "pliega"):
            if est.get("nt") != n:
                est["nt"], est["tinta"] = n, _tinta(rn, h, w)
            v = .55 if modo == "resta" else .8
            obj = np.clip(obj * (1 - v + v * est["tinta"]), 0, 255)
        buf = est["buf"]
        if buf is None:
            buf = obj.copy()
        # 1) vectores de la toma nueva, por macrobloque, moviendo lo que ya estaba
        gr = cv2.cvtColor(cv2.resize(a8, (w // 3, h // 3), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        ant = est.get("gr") if est.get("toma") == toma else None
        if ant is not None and ant.shape == gr.shape:
            fl = cv2.calcOpticalFlowFarneback(gr, ant, None, .5, 2, 17, 2, 5, 1.1, 0) * 3
        else:
            fl = np.zeros((h // 3, w // 3, 2), np.float32)
        fb = cv2.resize(fl, (-(-w // mb), -(-h // mb)), interpolation=cv2.INTER_AREA) * arr
        # unos cuantos bloques traen un vector descompuesto
        rot = rn.random(fb.shape[:2]) < .05
        fb[rot] += rn.normal(0, 5, (int(rot.sum()), 2)).astype(np.float32)
        fl = _sube(fb, w, h, mb)
        raspa = _raspa(rg, h, w, n % 3 == 1)
        fuerza = float(s.get("raspa", 1.0))
        dx = fl[..., 0] + (0 if n % 3 == 1 else raspa * 3.0 * fuerza)
        dy = fl[..., 1] + (raspa * 3.0 * fuerza if n % 3 == 1 else 0)
        buf = cv2.remap(buf, X + dx.astype(np.float32), Y + dy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # 2) residuo: lo que cambió en la toma se suma sobre lo que haya, sea o no su referencia
        if est.get("obj") is not None and desde > 0:
            buf = _dobla(buf + (obj - est["obj"]) * 1.2)
        # 3) el golpe: entra la toma nueva, menos donde el códec «se saltó» el bloque
        if desde == 0:
            hoyo = _manchas(rn, h, w)
            dif = np.abs(obj - buf).mean(2) / 255
            corte = np.quantile(hoyo - .35 * dif, pica)
            m = np.clip((hoyo - .35 * dif - corte) * 22, 0, 1)[..., None]
            est["m"] = m
            buf = obj * m + np.abs(buf - obj * .35) * .8 * (1 - m)
        else:
            # repone de a poco, a pedazos, sin tocar las picaduras
            q = (_sube(rg.random((-(-h // mb), -(-w // mb))).astype(np.float32), w, h, mb) < .22)[..., None] * est["m"] * .75
            buf = buf + (obj - buf) * q
            if j % 3 == 0:                                   # las picaduras hierven: cada 3 cuadros se rompen otras
                hoyo = _manchas(rg, h, w)
                p2 = np.clip((np.quantile(hoyo, .06 + .22 * pica) - hoyo) * 20, 0, 1)[..., None]
                buf = buf * (1 - p2) + np.abs(buf - b) * .7 * p2
        est["buf"] = np.clip(buf, 0, 255)
        est["obj"], est["gr"], est["toma"] = obj, gr, toma
        # 4) lo que se ve: parches de la toma equivocada que brincan, sobre todo en las orillas; rayado de códec por canal, núcleo que nunca se repone y candado de destellos
        out = est["buf"].copy()
        pa = float(s.get("parches", .30))
        if pa > 0 and desde > 0:
            z = _manchas(rg, h, w, ((120, .48), (26, .22), (9, .16), (4, .10)), .25) + .30 * np.hypot((X / w - .5) * 1.7, (Y / h - .5) * 1.7)
            m = np.clip((z - np.quantile(z[::8, ::8], 1 - pa * (.5 if modo in ("toma", "claro") else 1.15))) * 16, 0, 1)[..., None]
            e = np.clip((np.abs(b - out * .6) + raspa[..., None] * 24) * _TRUENA[int(rg.integers(len(_TRUENA)))] * 1.2, 0, 255)
            if modo == "claro":
                e = 40 + e * .8
            out = out * (1 - m) + e * m
        lum = out.mean(2)
        peso = (6 + 20 * np.clip(1 - np.abs(lum - 90) / 120, 0, 1)) * fuerza
        for c in range(3):
            out[..., c] += (raspa * .55 + _raspa(rg, h, w, n % 3 == 1, 60) * .75) * peso
        nu = float(s.get("nucleo", .030))
        if nu > 0:
            rx = np.random.default_rng(sem + 9)
            ang = np.arctan2(Y - h * .5, X - w * .5)
            m = np.zeros((h, w), np.float32)
            for q, (ox, oy, rr) in enumerate(((-.75, .15, .62), (.55, -.25, .8), (.25, 1.0, .36))):
                r0 = S * nu * rr * (1 + .16 * np.sin(j * .21 + q * 2))
                d = np.hypot((X - w * .5 - ox * S * nu) * .8, Y - h * .5 - oy * S * nu)
                m = np.maximum(m, np.clip((r0 * (1 + .22 * np.sin(ang * 3 + q * 2.1 + j * .05)) - d) / 2.5, 0, 1))
            cen = float(out[h // 2 - 30:h // 2 + 30, w // 2 - 30:w // 2 + 30].mean())
            tinta = np.clip(b * 1.1 + 70, 0, 235) if cen < 95 else np.abs(b - a) * .45
            tinta = np.clip(tinta + raspa[..., None] * 46, 0, 245)
            m = m * np.clip((_manchas(rx, h, w, ((11, .5), (4, .5)), 0) - .26) * 9, 0, 1)      # orilla comida, no calcomanía
            out = out * (1 - m[..., None]) + tinta * m[..., None]
        out = _seguro(np.clip(out, 0, 255).astype(np.float32), est["mem"], j, s.get("luz", []), R.fps)
        est["out"] = np.clip(out, 0, 255).astype(np.uint8)
        est["j"] = j
    o = est["out"]
    if (w, h) != (W, H):
        o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LINEAR if W > w else cv2.INTER_AREA)
        if W > w:
            o = cv2.addWeighted(o, 1.5, cv2.blur(o, (3, 3)), -.5, 0)
    return o


SHOTS = {"dm_toma": dm_toma, "dm_ruptura": dm_ruptura}
