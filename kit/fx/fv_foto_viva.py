"""Plugin fv_foto_viva — escenas densas con TU material (fotos y clips modernos), para que un montaje no dependa de archivo.

SHOTS
  foto_viva       una foto fija con cámara 2.5D: se mueve por capas según su mapa de profundidad (<foto>_prof.jpg), el humo,
                  las nubes o el fuego fluyen en su lugar ("flujo"), suelta chispas o polvo con profundidad y respira la luz.
  rastreo_puntos  N puntos de rastreo reales sobre un clip (esquinas detectadas y seguidas con flujo óptico), red de líneas,
                  etiquetas y conteo; sirve para «344 cosas podían fallar» o «la máquina ve».
  panal           retícula de hexágonos de luz que converge sobre tu imagen, con vetas de partículas.
  ocular_propio   match cut de círculos con tus imágenes: 1 cuadro cada una y la última se queda.
  tarjetas_tunel  3 tarjetas inclinadas con tus clips sobre un túnel de luz; la cámara empuja hacia la última.
POST
  termico         paleta de cámara térmica sobre el plano (con barra de escala opcional).

Mapa de profundidad: imagen gris (claro = cerca) del mismo encuadre que la foto; 480 px de lado bastan. Si no hay, se usa
una rampa vertical (abajo = cerca). Los del ejemplo se calcularon con MiDaS v2.1 small (MIT); el motor no lo necesita.
"""
import os, math
import numpy as np, cv2

_K = {}


def _q(p, e="inout"):
    return PE.EASE[e](PE.clamp(p))


def _leer_prof(R, s, h, w):
    base = s["src"] if os.path.isabs(s["src"]) else os.path.join(R.base, s["src"])
    ruta = s.get("prof")
    ruta = (ruta if os.path.isabs(ruta) else os.path.join(R.base, ruta)) if ruta else os.path.splitext(base)[0] + "_prof.jpg"
    if os.path.exists(ruta):
        d = cv2.imread(ruta, 0).astype(np.float32) / 255
        return cv2.GaussianBlur(d, (0, 0), 2.2)
    return np.repeat(np.linspace(0, 1, 270, dtype=np.float32)[:, None], max(int(270 * w / h), 2), 1)


def _ruido(h, w, celda, seed):
    r = np.random.default_rng(seed)
    n = r.random((h // celda + 3, w // celda + 3)).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)


def foto_viva(R, s, i, k):
    """src, prof, s [1.06, 1.16] (acercamiento), x/y (encuadre, fracción de la foto), mov [dx, dy] (viaje lateral de cámara en
    fracción del cuadro; lo cercano se mueve más), amp .035 (fuerza del relieve), ease.
    flujo {"dir": [0, -1], "amp": .02, "vel": .9, "desde": .5, "hasta": .8, "zona": "claro"|"oscuro"|"todo"} mueve humo/fuego/nubes.
    chispas {"n": 90, "color": "#ffb050", "sube": 1}; respira .06 (parpadeo de la luz); foco (0-1) y desenfoque px = DOF."""
    W, H = R.W, R.H
    dur = s["dur"]
    im = R.source(s["src"]).frame(0)
    h, w = im.shape[:2]
    kd = ("prof", s["src"], s.get("prof"), W, H)
    if kd not in _K:
        d = _leer_prof(R, s, h, w)
        _K[kd] = d
        g = cv2.cvtColor(cv2.resize(im, (d.shape[1], d.shape[0]), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        _K[kd + ("luz",)] = cv2.GaussianBlur(g, (0, 0), 3)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _K["xy", W, H] = (xx - W / 2, yy - H / 2)
    d, luz = _K[kd], _K[kd + ("luz",)]
    xx, yy = _K["xy", W, H]
    p = _q(i / max(dur - 1, 1), s.get("ease", "linear"))
    z = PE.kf(s.get("s", [1.06, 1.16]), p) * max(W / w, H / h)
    cx, cy = PE.kf(s.get("x", .5), p) * w, PE.kf(s.get("y", .5), p) * h
    # dentro de la foto: el encuadre no se sale
    mx, my = W / z / 2, H / z / 2
    cx, cy = float(np.clip(cx, mx, w - mx)) if 2 * mx <= w else w / 2, float(np.clip(cy, my, h - my)) if 2 * my <= h else h / 2
    A = np.float32([[1 / z, 0, cx - W / 2 / z], [0, 1 / z, cy - H / 2 / z]])
    e = np.float32([[d.shape[1] / w, 0, 0], [0, d.shape[0] / h, 0], [0, 0, 1]])
    Ad = (e @ np.vstack([A, [0, 0, 1]]))[:2].astype(np.float32)
    f4 = cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR
    dep = cv2.warpAffine(d, Ad, (W, H), flags=f4, borderMode=cv2.BORDER_REPLICATE)
    amp = s.get("amp", .035)
    mov = s.get("mov", [0, 0])
    q = p - .5
    rel = dep - s.get("pivote", .45)
    # empuje por capas: lo cercano crece más que el fondo; más el viaje lateral
    dz = amp * rel * (q * 2) * s.get("empuje", 1.0)
    mapx = (xx * (1 - dz) - mov[0] * W * q * (1 + rel * 2.2)) / z + cx
    mapy = (yy * (1 - dz) - mov[1] * H * q * (1 + rel * 2.2)) / z + cy
    f = cv2.remap(im, mapx, mapy, cv2.INTER_LINEAR if z > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    fl = s.get("flujo")
    if fl:
        ld = cv2.warpAffine(luz, Ad, (W, H), flags=f4, borderMode=cv2.BORDER_REPLICATE)
        a, b = fl.get("desde", .35), fl.get("hasta", .65)
        zona = fl.get("zona", "claro")
        m = np.ones_like(ld) if zona == "todo" else np.clip((ld - a) / (b - a), 0, 1)
        if zona == "oscuro":
            m = 1 - m
        if fl.get("lejos"):                                  # solo el fondo (cielo): lo cercano no se derrite
            m = m * np.clip((fl["lejos"] - dep) / .15, 0, 1)
        kn = ("turb", W, H)
        if kn not in _K:
            _K[kn] = (_ruido(H, W, 110, 4) - .5, _ruido(H, W, 110, 9) - .5)
        nx, ny = _K[kn]
        L = fl.get("amp", .02) * PE.corto(W, H) * m
        dx, dy = fl.get("dir", [0, -1])
        vx, vy = (dx + nx * 1.1) * L / z, (dy + ny * 1.1) * L / z
        t = i / R.fps * fl.get("vel", .9)
        capas = []
        for o in (0.0, .5):                                  # dos fases cruzadas: el humo avanza sin que se note el reinicio
            ph = (t + o) % 1.0
            capas.append((cv2.remap(im, mapx - vx * ph, mapy - vy * ph, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), 1 - abs(2 * ph - 1)))
        g = cv2.addWeighted(capas[0][0], capas[0][1], capas[1][0], capas[1][1], 0)
        m3 = cv2.merge([cv2.convertScaleAbs(np.clip(m * 1.6, 0, 1), alpha=255)] * 3)
        f = cv2.add(cv2.multiply(g, m3, scale=1 / 255), cv2.multiply(f, 255 - m3, scale=1 / 255))
    if s.get("desenfoque"):
        dd = np.clip(np.abs(dep - s.get("foco", .6)) * 2.2, 0, 1)
        m3 = cv2.merge([cv2.convertScaleAbs(dd, alpha=255)] * 3)
        bl = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), s["desenfoque"] / 2), (W, H))
        f = cv2.add(cv2.multiply(bl, m3, scale=1 / 255), cv2.multiply(f, 255 - m3, scale=1 / 255))
    if s.get("respira"):
        r = s["respira"] * (math.sin(i * 1.9) * .5 + math.sin(i * .83 + 1) * .5)
        hi = cv2.GaussianBlur(cv2.resize(cv2.subtract(f, (120, 120, 120, 0)), (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7)
        f = cv2.addWeighted(f, 1.0, cv2.resize(hi, (W, H)), .3 + r * 4, 0)
    ch = s.get("chispas")
    if ch:
        f = _chispas(f, ch, i, k)
    return f


def _chispas(f, ch, i, k):
    H, W = f.shape[:2]
    U = min(W, H)
    rng = np.random.default_rng(PE.hash_estable(str(ch.get("semilla", 3))) % 9999)
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    col = np.array(PE.hex2bgr(ch.get("color", "#ffb050")), np.float32)
    n = ch.get("n", 90)
    X, Y, D, V, F = rng.random(n) * 1.2 - .1, rng.random(n), rng.uniform(.25, 1, n) ** 1.6, rng.uniform(.5, 1.4, n), rng.uniform(0, 6.3, n)
    up = ch.get("sube", 1)
    for x, y, d, v, a in zip(X, Y, D, V, F):
        yy = (y - up * v * d * i * .011) % 1.1 - .05
        xx = x + math.sin(i * .09 + a) * .012 * d + ch.get("viento", 0) * i * .004 * d
        r = max(int(U * .0032 * d * (2.2 if d > .8 else 1)), 1)
        b = (.45 + .55 * math.sin(i * .5 + a) ** 2) * (.35 + .65 * d)
        cv2.circle(lay, (int(xx * W / 2), int(yy * H / 2)), r, (col * b).tolist(), -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(lay, (0, 0), 5)
    return cv2.add(f, cv2.resize(cv2.addWeighted(lay, 1, halo, 1.6, 0), (W, H), interpolation=cv2.INTER_LINEAR))


# ----------------------------------------------------------------------------- puntos de rastreo
def _pistas(R, s, k):
    """Posición de cada punto en cada cuadro del plano: esquinas de Shi-Tomasi seguidas con Lucas-Kanade a 640 px."""
    key = ("pistas", k, s["src"], s.get("in", 0), s.get("n", 344), R.W, R.H, s["dur"])
    if key in _K:
        return _K[key]
    q = 640 / max(R.W, R.H)
    wq, hq = int(R.W * q), int(R.H * q)
    lee = lambda j: cv2.cvtColor(cv2.resize(R.plate(s, j, s["dur"]), (wq, hq), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    g0 = lee(0)
    n = s.get("n", 344)
    eq = cv2.createCLAHE(3.0, (8, 8)).apply(g0)
    pts = cv2.goodFeaturesToTrack(eq, n, .004, s.get("separa", 9))
    pts = pts.reshape(-1, 2) if pts is not None else np.zeros((0, 2), np.float32)
    if len(pts) < n:                                         # faltan esquinas: se completan con puntos repartidos
        r = np.random.default_rng(5)
        pts = np.vstack([pts, np.column_stack([r.uniform(8, wq - 8, n - len(pts)), r.uniform(8, hq - 8, n - len(pts))]).astype(np.float32)])
    out = [pts.copy()]
    prev = g0
    for j in range(1, s["dur"]):
        g = lee(j)
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts.reshape(-1, 1, 2).astype(np.float32), None, winSize=(17, 17), maxLevel=3)
        nxt, st = nxt.reshape(-1, 2), st.ravel() > 0
        med = np.median((nxt - pts)[st], 0) if st.any() else np.zeros(2)
        mal = ~st | (np.abs(nxt - pts - med).max(1) > 14)     # el que se pierde sigue el movimiento general
        nxt[mal] = pts[mal] + med
        pts = nxt.astype(np.float32)
        out.append(pts.copy())
        prev = g
    orden = np.argsort(np.random.default_rng(8).random(n))
    _K[key] = (np.stack(out) / q, orden)
    return _K[key]


def rastreo_puntos(R, s, i, k):
    """src, in, cam, look como un plano normal (la gradación se aplica antes de los puntos con "look_toma"). n: cuántos puntos;
    llena: en cuántos cuadros aparecen todos; color y acento; etiquetas: número de códigos (P-017…) o lista de textos que se pegan a algunos puntos; si pones textos, que nombren de verdad
    lo que señalan: los puntos se eligen solos."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    f = PE.grade(R.plate(s, i, s["dur"]), s.get("look_toma", "none"))
    P, orden = _pistas(R, s, k)
    n = P.shape[1]
    vis = int(round(n * _q((i + 1) / s.get("llena", max(s["dur"] * .7, 1)), "out")))
    col, ac = PE.hex2bgr(s.get("color", "#eaf4ff")), PE.hex2bgr(s.get("acento", "#ff7a1a"))
    pts = P[min(i, len(P) - 1)]
    sel = orden[:vis]
    lay = np.zeros_like(f)
    u = U / 1080
    # red: cada punto con su vecino más cercano entre los ya visibles
    if vis > 3:
        V = pts[sel]
        D = np.linalg.norm(V[:, None] - V[None], axis=2)
        np.fill_diagonal(D, 1e9)
        for a in range(vis):
            for b in np.argsort(D[a])[:2]:
                if D[a, b] < .16 * U:
                    cv2.line(lay, tuple(int(v) for v in V[a]), tuple(int(v) for v in V[b]), tuple(int(c * .42) for c in col), 1, cv2.LINE_AA)
    r = max(int(5 * u), 2)
    for j, o in enumerate(sel):
        x, y = pts[o]
        nuevo = vis - j < n * .06
        c = ac if (j % 7 == 0 or nuevo) else col
        rr = r * (3 if nuevo else (2 if j % 7 == 0 else 1))
        x, y = int(x), int(y)
        if j % 7 == 0 or nuevo:
            cv2.rectangle(lay, (x - rr, y - rr), (x + rr, y + rr), c, max(int(1.6 * u), 1), cv2.LINE_AA)
        cv2.circle(lay, (x, y), max(int(2.4 * u), 1), c, -1, cv2.LINE_AA)
    f = cv2.convertScaleAbs(f, alpha=s.get("fondo", .8))
    halo = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H))
    f = cv2.add(cv2.add(f, lay), cv2.convertScaleAbs(halo, alpha=1.4))
    et = s.get("etiquetas", [])
    if isinstance(et, int):
        et = [f"P-{7 + 29 * j:03d}" for j in range(et)]
    if et:
        x0, y0, x1, y1 = PE.area_segura(W, H)
        puestos = []
        for j, t in enumerate(et):
            if i < 2 + j * s.get("cada", 2):
                continue
            for o in orden[j * 7::7]:                         # se pega a un punto con espacio libre alrededor
                x, y = pts[o]
                X0, Y0 = P[0][o]
                if x0 * W < X0 < x1 * W - .2 * U and y0 * H + .05 * U < Y0 < y1 * H and abs(Y0 - H * .5) > .11 * U and all(abs(X0 - a) > .26 * U or abs(Y0 - b) > .07 * U for a, b in puestos):
                    puestos.append((X0, Y0))
                    rg = PE.text_rgba(t, int(.021 * U), "SemiBold", "#ffffff", .02)
                    hh, ww = rg.shape[:2]
                    ax, ay = int(x + .028 * U), int(y - .034 * U)
                    cv2.line(f, (int(x), int(y)), (ax, ay), ac, max(int(1.6 * u), 1), cv2.LINE_AA)
                    cv2.line(f, (ax, ay), (ax + ww, ay), ac, max(int(1.6 * u), 1), cv2.LINE_AA)
                    PE.blit(f, rg, ax + ww / 2, ay - hh * .42)
                    break
    return f


# ----------------------------------------------------------------------------- panal
def _panal(W, H):
    key = ("panal", W, H)
    if key in _K:
        return _K[key]
    S = 1.35
    gw, gh = int(W * S), int(H * S)
    U = min(W, H)
    lay = np.zeros((gh, gw), np.uint8)
    R0 = U * .105                                            # hexágonos que se encogen hacia el centro (rejilla en r^0.8)
    cx, cy = gw / 2, gh / 2
    dx, dy = R0 * 1.5, R0 * math.sqrt(3)

    def f(x, y):
        r = math.hypot(x, y) / (U * .5) + 1e-6
        e = r ** 1.55 / r
        return cx + x * e, cy + y * e
    for a in range(-14, 15):
        for b in range(-14, 15):
            x, y = a * dx, (b + (a % 2) / 2) * dy
            v = [f(x + R0 * .93 * math.cos(math.radians(60 * t)), y + R0 * .93 * math.sin(math.radians(60 * t))) for t in range(6)]
            r = math.hypot(x, y) / (U * .5)
            cv2.polylines(lay, [np.int32(v)], True, int(np.clip(250 - 26 * r, 90, 250)), max(int(U * .0016), 1), cv2.LINE_AA)
    for r in (.33, .62, 1.0, 1.55):
        cv2.circle(lay, (int(cx), int(cy)), int(U * r * .62), 90, 1, cv2.LINE_AA)
    cv2.line(lay, (0, int(cy)), (gw, int(cy)), 120, 1, cv2.LINE_AA)
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (gw // 4, gh // 4), interpolation=cv2.INTER_AREA), (0, 0), 3), (gw, gh))
    _K[key] = cv2.addWeighted(lay, .85, gl, 1.7, 0)
    return _K[key]


def panal(R, s, i, k):
    """src (foto o clip de fondo), luz .8, color de la retícula; la retícula converge 1.008/cuadro y el fondo empuja 1.004."""
    W, H = R.W, R.H
    U = min(W, H)
    bg = PE.grade(R.plate(dict(s, cam=s.get("cam", {"s": [1.05, 1.05 * 1.004 ** s["dur"]]})), i, s["dur"]), s.get("look_toma", "none"))
    f = cv2.convertScaleAbs(bg, alpha=s.get("luz", .8))
    g = _panal(W, H)
    z = 1.012 ** i / 1.0
    M = np.float32([[z, 0, W / 2 - z * g.shape[1] / 2], [0, z, H / 2 - z * g.shape[0] / 2]])
    m = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR)
    c = np.array(PE.hex2bgr(s.get("color", "#bfe9f2")), np.float32) / 255
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(m, alpha=float(v) * s.get("reticula", .8)) for v in c]))
    rng = np.random.default_rng(9)
    lay = np.zeros_like(f)
    cols = [PE.hex2bgr(x) for x in s.get("chispas", ["#ffb36b", "#cfeeff", "#ffd9a0"])]
    for p in range(230):
        a, r0, v, life = rng.uniform(0, 2 * math.pi), rng.uniform(.03, .75), rng.uniform(.014, .04), rng.uniform(.4, 1)
        al = max(0.0, 1 - i / (12 + 30 * life))
        r = (r0 + v * i) * U
        L = v * U * .8
        cv2.line(lay, (int(W / 2 + r * math.cos(a)), int(H / 2 + r * math.sin(a))),
                 (int(W / 2 + (r - L) * math.cos(a)), int(H / 2 + (r - L) * math.sin(a))), tuple(int(q * al) for q in cols[p % len(cols)]), 2, cv2.LINE_AA)
    return cv2.add(f, lay)


# ----------------------------------------------------------------------------- match cut de círculos
def ocular_propio(R, s, i, k):
    """discos: [{"src", "in", "c": [x, y], "r": radio}] en fracción de TU imagen (r sobre su alto): el círculo de cada imagen
    llena la misma apertura. Cada uno dura 1 cuadro ("cada") y el último se queda. diam: apertura inicial y final sobre el lado corto."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    D = s["discos"]
    n = min(i // s.get("cada", 1), len(D) - 1)
    c = D[n]
    im = R.source(c["src"]).frame(c.get("in", 0) + i / R.fps)
    h, w = im.shape[:2]
    a, b = s.get("diam", [1.5, .9])
    t = PE.clamp(i / max(s["dur"] - 1, 1))
    r = .5 * U * PE.lerp(a, b, _q(min(1, i / max(len(D) * s.get("cada", 1), 1)), "out")) * (1 + .05 * t)
    z = r / (c.get("r", .4) * h)
    ang = c.get("gira", 0) + s.get("giro", 9) * t
    M = cv2.getRotationMatrix2D((c.get("c", [.5, .5])[0] * w, c.get("c", [.5, .5])[1] * h), ang, z)
    M[0, 2] += W / 2 - c.get("c", [.5, .5])[0] * w
    M[1, 2] += H / 2 - c.get("c", [.5, .5])[1] * h
    f = cv2.warpAffine(im, M.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR if z > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    f = PE.grade(f, c.get("look", s.get("look_toma", "none")))
    key = ("d", W, H)
    if key not in _K:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _K[key] = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
    d = _K[key]
    dentro = np.clip((r - d) / 2 + .5, 0, 1)
    borde = np.clip(1 - (d / r) ** 7 * .55, 0, 1)
    fuera = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H), interpolation=cv2.INTER_CUBIC)
    cost = (.20 + .10 * (np.sin((d - r) / (U * .009)) > .55)) * np.clip(1.15 - (d - r) / (U * .9), .2, 1)
    aro = np.exp(-((d - r - U * .006) / (U * .006)) ** 2) * 210 + np.exp(-((d - r - U * .055) / (U * .012)) ** 2) * 34
    out = f * (dentro * borde)[..., None] + fuera * (cost * (1 - dentro))[..., None] + (aro * (1 - dentro))[..., None] * np.float32([.82, .93, 1.0])
    return np.clip(out, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- tarjetas sobre túnel
def _tunel(W, H, t, c1, c2):
    w, h = W // 3, H // 3
    key = ("tunel", w, h)
    if key not in _K:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nr = max(w, h) * .42
        dx, dy = (xx - w * .5) / nr, (yy - h * .5) / nr
        r = np.sqrt(dx * dx + dy * dy) + 1e-3
        ang = np.arctan2(dy, dx) / (2 * np.pi) + .5
        tex = np.clip(cv2.resize(_ruido(64, 1024, 8, 5), (1024, 512), interpolation=cv2.INTER_LINEAR) * .6 + _ruido(512, 1024, 4, 6) * .5 - .2, 0, 1) ** 2
        tex[:, -40:] = tex[:, -40:] * np.linspace(1, 0, 40, dtype=np.float32) + tex[:, :40] * np.linspace(0, 1, 40, dtype=np.float32)
        _K[key] = (r, ang, tex)
    r, ang, tex = _K[key]
    s = cv2.remap(tex, ((ang * 1024 + t * 6) % 1023).astype(np.float32), ((np.log(r) * 120 - t * 9) % 511).astype(np.float32), cv2.INTER_LINEAR)
    c1, c2 = np.array(PE.hex2bgr(c1), np.float32), np.array(PE.hex2bgr(c2), np.float32)
    calido = np.exp(-((r - .42) / .2) ** 2)
    aro = np.exp(-((r - .62 - .02 * math.sin(t * .2)) / .035) ** 2)
    luz = np.exp(-(r / .55) ** 2) * .30                      # resplandor de fondo: el túnel nunca queda en negro plano
    col = (s * np.clip(r * 1.3, 0, 1) + .10)[..., None] * c2 * .8 + (s * calido * 1.5 + luz)[..., None] * c1 + (aro * (.35 + .9 * s))[..., None] * (c1 * .5 + 120)
    return cv2.resize(np.clip(col, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)


def tarjetas_tunel(R, s, i, k):
    """srcs: 3 (o 4) {"src", "in", "look", "foco"}; la última es a la que empuja la cámara desde el cuadro "empuja" (16).
    colores: [cálido, frío] del túnel; borde: filo claro (0 lo quita). Curva medida: entran a −14° y 1.4x, se asientan a −6° en 8 cuadros."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    f = _tunel(W, H, i, *s.get("colores", ["#ff8a3c", "#7f93c8"]))
    vert = PE.fmt(W, H) != "h"
    C = s["srcs"]
    pos = ([(.24, .30, .46), (.62, .84, .44), (.76, .30, .44), (.12, .86, .34)] if not vert else
           [(.34, .20, .84), (.40, .80, .80), (.62, .50, .88), (.9, .96, .5)])
    if len(C) == 2:
        pos = [pos[0], pos[2]]
    elif len(C) == 4:
        pos = [pos[0], pos[1], pos[3], pos[2]]
    else:
        pos = pos[:3]
    p0 = PE.EASE["out_expo"](min(i / 8, 1))
    cs, rot = 1.4 - .4 * p0, -14 + 8 * p0
    e0 = s.get("empuja", 16)
    n2 = max(s["dur"] - 1 - e0, 1)
    pe = _q((i - e0) / n2, "inout") if i > e0 else 0.0
    final = max(W / (pos[-1][2] * W), H / (pos[-1][2] * W * 9 / 16)) * s.get("llega", 1.04)
    push = final ** pe
    ax, ay = pos[-1][0] * W, pos[-1][1] * H
    tx, ty = PE.lerp(ax, W / 2, pe), PE.lerp(ay, H / 2, pe)
    for j, c in enumerate(C):
        x, y, w = pos[j]
        ult = j == len(C) - 1
        vx, vy = (x * W - W / 2) * cs, (y * H - H / 2) * cs
        a = math.radians(-(rot + 6))
        X = W / 2 + vx * math.cos(a) - vy * math.sin(a)
        Y = H / 2 + vx * math.sin(a) + vy * math.cos(a)
        X, Y = tx + (X - ax) * push, ty + (Y - ay) * push
        im = PE.grade(R.source(c["src"]).frame(c.get("in", 0) + i / R.fps), c.get("look", "none"))
        h_, w_ = im.shape[:2]
        z = c.get("zoom", 1.0)
        cw = min(w_, h_ * 16 / 9) / z
        ch = cw * 9 / 16
        fx, fy = c.get("foco", [.5, .5])
        x0, y0 = np.clip(fx * w_ - cw / 2, 0, w_ - cw), np.clip(fy * h_ - ch / 2, 0, h_ - ch)
        ww = w * W * cs * push
        hh = ww * 9 / 16
        r_ = math.radians(-(rot * (1 - pe) if ult else rot))
        esq = np.float32([[-ww / 2, -hh / 2], [ww / 2, -hh / 2], [ww / 2, hh / 2], [-ww / 2, hh / 2]])
        q = esq @ np.float32([[math.cos(r_), math.sin(r_)], [-math.sin(r_), math.cos(r_)]]) + np.float32([X, Y])
        if q[:, 0].max() < 0 or q[:, 0].min() > W or q[:, 1].max() < 0 or q[:, 1].min() > H:
            continue
        M = cv2.getPerspectiveTransform(np.float32([[x0, y0], [x0 + cw, y0], [x0 + cw, y0 + ch], [x0, y0 + ch]]), q)
        t = cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR if ww > cw * .7 else cv2.INTER_AREA)
        m = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(m, np.int32(np.round(q * 8)), 255, cv2.LINE_AA, 3)
        if s.get("borde", .005):                             # grosor del filo claro sobre el lado corto; 0 = sin filo, como en el reel
            cv2.polylines(t, [np.int32(np.round(q * 8))], True, (226, 232, 236), max(int(U * s.get("borde", .005)), 2), cv2.LINE_AA, 3)
        mb = .03 * W * (1 - min(i / 6, 1)) + (.05 * W * pe * (1 - pe) * 4 if not ult and i > e0 else 0)
        if mb > 3:
            t, m = PE.dir_blur(t, mb, rot), PE.dir_blur(m, mb, rot)
        sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H))
        sh = cv2.warpAffine(sh, np.float32([[1, 0, U * .012], [0, 1, U * .018]]), (W, H))
        f = cv2.multiply(f, cv2.merge([255 - cv2.convertScaleAbs(sh, alpha=.62)] * 3), scale=1 / 255)
        m3 = cv2.merge([m] * 3)
        f = cv2.add(cv2.multiply(t, m3, scale=1 / 255), cv2.multiply(f, 255 - m3, scale=1 / 255))
    if pe > 0:
        f = PE.zoom_blur(f, .05 * math.sin(math.pi * pe))
    return f


# ----------------------------------------------------------------------------- cámara térmica
def termico(frame, p, i, s, R):
    """POST: paleta térmica (negro, violeta, magenta, naranja, amarillo, blanco) sobre la luz del plano. mezcla 1.0, sube 1.15."""
    if "lut_t" not in _K:
        c = [(0, "#04020f"), (.18, "#27105c"), (.38, "#8b1a86"), (.58, "#e2443c"), (.78, "#ffa12a"), (.93, "#ffe88a"), (1, "#ffffff")]
        xs = np.linspace(0, 1, 256)
        B = np.stack([np.interp(xs, [a for a, _ in c], [PE.hex2bgr(h)[j] for _, h in c]) for j in range(3)], -1)
        _K["lut_t"] = B.clip(0, 255).astype(np.uint8)[None]
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    g = cv2.convertScaleAbs(cv2.GaussianBlur(g, (0, 0), R.H * .0016), alpha=p.get("sube", 1.15), beta=p.get("base", 0))
    t = cv2.LUT(cv2.merge([g] * 3), _K["lut_t"])
    return cv2.addWeighted(t, p.get("mezcla", 1.0), frame, 1 - p.get("mezcla", 1.0), 0)


SHOTS = {"foto_viva": foto_viva, "rastreo_puntos": rastreo_puntos, "panal": panal, "ocular_propio": ocular_propio,
         "tarjetas_tunel": tarjetas_tunel}
GFX, TRANS, POST = {}, {}, {"termico": termico}
