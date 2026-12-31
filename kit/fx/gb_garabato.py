"""Rotoscopia con garabato: toma filmada a 12 dibujos por segundo, tratada como fotocopia a color muy expuesta, y trazos
de crayón y plumón que siguen a la persona (máscara de MediaPipe) y hierven en cada dibujo.

  SHOTS  gb_toma   src, in, cada (cuadros por dibujo), copia ("cian" | "magenta" | "noche" | "quemada"), cx / cx_v ("auto"),
                   cy, zoom, papel (repinta el fondo como hoja blanca), trazos [{t, ...}], recuadros / recuadros_v

Trazos (todos aceptan desde, hasta en cuadros del plano, color y alfa): contorno, zigzag, eco, velocidad, ojos, rayos,
puntos, alas, nudo, marco, palabra. Medidas en fracción del lado corto. El azar sale de PE.hash_estable: cada dibujo
repite siempre igual.
"""
import os
import numpy as np, cv2
PE = globals().get("PE")

TIZA, ROJO, AZUL, PAPEL = "#e6e8e2", "#d8142c", "#1d1f8e", "#f5efee"
# fotocopia: mapa de degradado por luminancia (posición, color) + cuánto pesa sobre la toma saturada
COPIAS = {
    "cian":    {"mapa": [(0, "#1d2b2a"), (.28, "#1c3f86"), (.52, "#22b4cf"), (.74, "#c9f1ee"), (1, "#fdfaf8")], "peso": .72, "negro": 8, "blanco": 196},
    "magenta": {"mapa": [(0, "#2a1c26"), (.28, "#5b1a78"), (.50, "#d01c68"), (.72, "#f59ac0"), (1, "#fdf6f4")], "peso": .70, "negro": 6, "blanco": 204},
    "noche":   {"mapa": [(0, "#15201f"), (.30, "#17286a"), (.58, "#2f74c4"), (.82, "#a9d8ee"), (1, "#f4f7f8")], "peso": .72, "negro": 6, "blanco": 232},
    "quemada": {"mapa": [(0, "#33443c"), (.22, "#1f8f74"), (.42, "#38a8e0"), (.62, "#d9f3fb"), (1, "#ffffff")], "peso": .70, "negro": 4, "blanco": 168},
}
_M = {}
_SEG = []


def _rng(*k):
    return np.random.default_rng(PE.hash_estable(k))


def _bgr(c):
    return np.array(PE.hex2bgr(c), np.uint8)


# ------------------------------------------------------------------ material y máscara
def _segmenta(img):
    """Persona = 255, a la resolución de img. Se queda con las manchas grandes."""
    if not _SEG:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        modelos = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models")
        m = os.path.join(modelos, "selfie_segmenter.tflite")
        if not os.path.exists(m):
            import urllib.request
            os.makedirs(modelos, exist_ok=True)
            urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/"
                                       "float16/latest/selfie_segmenter.tflite", m)
        _SEG.append((mp, vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=m), output_confidence_masks=True))))
    mp, seg = _SEG[0]
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img[:, :, ::-1])))
    c = np.squeeze(r.confidence_masks[0].numpy_view())
    c = cv2.resize(c, (img.shape[1], img.shape[0]))
    u = (c > .5).astype(np.uint8) * 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(u)
    if n > 2:
        mx = st[1:, 4].max()
        u[np.isin(lab, [i for i in range(1, n) if st[i, 4] < .15 * mx])] = 0
    return u


def _ventana(R, s, t):
    """Recorte de la fuente al formato del video, centrado en cx (que sigue a la persona si es "auto")."""
    f = R.source(s["src"]).frame(t)
    H0, W0 = f.shape[:2]
    z = float(s.get("zoom", 1.0))
    asp = R.W / R.H
    w, h = (H0 * asp, H0) if W0 / H0 > asp else (W0, W0 / asp)
    w, h = w / z, h / z
    cx = s.get("cx_v" if PE.fmt(R.W, R.H) == "v" else "cx", "auto")
    if cx == "auto":
        key = ("cx", s["src"], round(float(s.get("in", 0)), 2), int(s["dur"]))
        if key not in _M:
            xs = []
            for q in (.15, .5, .85):
                g = R.source(s["src"]).frame(float(s.get("in", 0)) + q * s["dur"] / R.fps)
                m = cv2.moments(_segmenta(cv2.resize(g, (480, int(480 * g.shape[0] / g.shape[1])))), True)
                xs.append(m["m10"] / m["m00"] / 480 if m["m00"] else .5)
            _M[key] = float(np.median(xs))
        cx = _M[key]
    x = int(np.clip(cx * W0 - w / 2, 0, W0 - w))
    y = int(np.clip(float(s.get("cy", .5)) * H0 - h / 2, 0, H0 - h))
    return cv2.resize(f[y:y + int(h), x:x + int(w)], (R.W, R.H), interpolation=cv2.INTER_CUBIC)


def _dibujo(R, s, d):
    """(imagen, máscara chica, escala) del dibujo d del plano. Con memoria: el eco pide dibujos anteriores."""
    cada = int(s.get("cada", 2))
    key = ("d", s["src"], round(float(s.get("in", 0)), 3), d, cada, R.W, R.H, s.get("zoom", 1.0), int(s["dur"]),
           str(s.get("cx")), str(s.get("cx_v")), s.get("cy"))
    if key not in _M:
        img = _ventana(R, s, float(s.get("in", 0)) + d * cada / R.fps)
        esc = 540 / max(R.W, R.H) if max(R.W, R.H) > 540 else 1.0
        chica = cv2.resize(img, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
        _M[key] = (img, _segmenta(chica), esc)
        viejas = [k for k in _M if k[0] == "d"]
        for k in viejas[:-12]:
            del _M[k]
    return _M[key]


# ------------------------------------------------------------------ fotocopia
def _lut(mapa):
    xs = np.array([p for p, _ in mapa]) * 255
    cs = np.array([PE.hex2bgr(c) for _, c in mapa], float)
    return np.stack([np.interp(np.arange(256), xs, cs[:, i]) for i in range(3)], 1).astype(np.uint8)[None]


def _grano(W, H, seed, que):
    """Texturas de papel y de crayón, hechas una vez y desplazadas en cada dibujo."""
    key = ("g", W, H, que)
    if key not in _M:
        r = _rng("grano", que)
        e = max(1080 / min(W, H), 1.0)
        W0, H0, W, H = W, H, int(W * e), int(H * e)
        a = r.random(((H + 96) // 2, (W + 96) // 2)).astype(np.float32)
        a = cv2.resize(cv2.GaussianBlur(a, (0, 0), .7), (W + 96, H + 96))
        b = cv2.resize(r.random(((H + 96) // 14 + 1, (W + 96) // 14 + 1)).astype(np.float32), (W + 96, H + 96))
        v = (a - a.mean()) / a.std()
        if que == "crayon":
            u = np.clip((v + .9 + (b - .5) * 1.6) * 260, 40, 255)
        elif que == "plumon":
            u = np.clip(235 + v * 22 + (b - .5) * 60, 150, 255)
        else:
            u = np.clip(128 + v * 6.5 + (b - .5) * 9, 0, 255)
        u = u.astype(np.uint8)
        W, H = W0, H0
        _M[key] = cv2.resize(u, (W + 96, H + 96), interpolation=cv2.INTER_AREA) if e > 1 else u
    r = _rng("off", seed, que)
    x, y = int(r.integers(0, 96)), int(r.integers(0, 96))
    return _M[key][y:y + H, x:x + W]


def _copia(R, img, tipo, seed):
    c = COPIAS[tipo] if isinstance(tipo, str) else dict(COPIAS["cian"], **tipo)
    W, H = R.W, R.H
    k = min(W, H)
    img = cv2.GaussianBlur(img, (0, 0), k * .0014)
    a, b = c["negro"], c["blanco"]
    curva = np.clip((np.arange(256) - a) / (b - a), 0, 1) ** .9 * 232 + 23
    img = cv2.LUT(img, curva.astype(np.uint8)[None])
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=1.9, beta=14)
    sat = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    mapa = cv2.LUT(cv2.merge([g, g, g]), _lut(c["mapa"]))
    out = cv2.addWeighted(mapa, c["peso"], sat, 1 - c["peso"], 0)
    dx = max(1, int(round(k * .0045)))                       # tinta fuera de registro
    out[:, dx:, 2] = out[:, :-dx, 2]
    out[:, :-dx, 0] = out[:, dx:, 0]
    papel = _grano(W, H, seed, "papel")
    return cv2.add(cv2.subtract(out, cv2.merge([cv2.subtract(128, papel)] * 3)), cv2.merge([cv2.subtract(papel, 128)] * 3))


# ------------------------------------------------------------------ trazo a mano
def _remuestrea(p, paso):
    p = np.asarray(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    if d[-1] < 1:
        return p
    t = np.linspace(0, d[-1], max(int(d[-1] / paso) + 1, 2))
    return np.stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])], 1)


def _suave(r, n, cada):
    m = max(int(n / cada) + 2, 2)
    return np.interp(np.linspace(0, m - 1, n), np.arange(m), r.uniform(-1, 1, m))


def trazo(M, pts, w, r, pulso=.8):
    """Un trazo con pulso: tiembla a lo largo, cambia de grosor y afina las puntas."""
    p = _remuestrea(pts, max(3.0, w * .7))
    n = len(p)
    if n < 2:
        return
    tg = np.gradient(p, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
    nor = np.stack([-tg[:, 1], tg[:, 0]], 1)
    p = p + nor * (w * pulso * _suave(r, n, 7) + w * .25 * _suave(r, n, 2))[:, None]
    g = w * (1 + .32 * _suave(r, n, 9))
    g[[0, -1]] *= .55
    q = (p * 8).astype(np.int32)
    for i in range(n - 1):
        cv2.line(M, q[i], q[i + 1], 255, max(int(round(g[i])), 1), cv2.LINE_AA, 3)


def pinta(f, M, color, alfa, tex):
    """Aplica el trazo con textura de crayón o plumón (solo en la caja que ocupa)."""
    x, y, w, h = cv2.boundingRect(M)
    if not w:
        return
    a = cv2.multiply(M[y:y + h, x:x + w], tex[y:y + h, x:x + w], scale=alfa / 255)
    sol = np.empty((h, w, 3), np.uint8)
    sol[:] = _bgr(color)
    f[y:y + h, x:x + w] = PE.mezcla(f[y:y + h, x:x + w], sol, a)


def _contornos(mask, esc, d, k, min_area=.004):
    """Contornos de la máscara dilatada d (fracción del lado corto), en píxeles del cuadro."""
    if d > 0:
        r = max(int(d * k * esc), 1)
        mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    mask = cv2.threshold(cv2.GaussianBlur(mask, (0, 0), 3), 127, 255, cv2.THRESH_BINARY)[1]
    mask = cv2.copyMakeBorder(mask, 0, 3, 0, 0, cv2.BORDER_REPLICATE)
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    lim = mask.size * min_area
    return [np.r_[c[:, 0], c[:1, 0]] / esc for c in cs if cv2.contourArea(c) > lim]


def _medidas(mask, esc):
    """Caja de la persona en el cuadro: cx, arriba, abajo, izquierda, derecha."""
    x, y, w, h = cv2.boundingRect(mask)
    if not w:
        x, y, w, h = mask.shape[1] * .35, mask.shape[0] * .2, mask.shape[1] * .3, mask.shape[0] * .7
    m = cv2.moments(mask[int(y):int(y + h * .25) + 1], True)
    cab = m["m10"] / m["m00"] if m["m00"] else x + w / 2
    return dict(cx=cab / esc, y0=y / esc, y1=(y + h) / esc, x0=x / esc, x1=(x + w) / esc)


def _bez(p0, p1, p2, n=14):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t * t * np.array(p2)


# ------------------------------------------------------------------ garabatos
def _garabatos(R, s, t, d, i, k_plano, mask, esc, fuera):
    """Devuelve (máscara del trazo, máscara de recorte) para el garabato t en el dibujo d."""
    W, H = R.W, R.H
    K = min(W, H)
    nom = t["t"]
    r = _rng(nom, k_plano, d, t.get("semilla", 0))           # cambia en cada dibujo: hierve
    fijo = _rng(nom, k_plano, "fijo", t.get("semilla", 0))   # lo que no se mueve de lugar
    M = np.zeros((H, W), np.uint8)
    w = K * t.get("grosor", .0085)
    med = _medidas(mask, esc)
    atras = t.get("atras", nom not in ("contorno", "palabra", "marco", "nudo"))
    edad = i - t.get("desde", 0)
    cada = int(s.get("cada", 2))

    if nom == "contorno":
        for paso in range(t.get("pasadas", 2)):
            for c in _contornos(mask, esc, t.get("d", .012) * (1 + .7 * paso), K):
                p = _remuestrea(c, w * 2.5)
                n = len(p)
                a = int(r.integers(0, max(n, 1)))
                p = np.r_[p[a:], p[:a]]
                lo = 0
                while lo < n - 3:                             # a tirones, con huecos
                    largo = int(r.integers(n // 6 + 4, n // 3 + 6))
                    trazo(M, p[lo:lo + largo], w * (1 - .3 * paso), r, t.get("pulso", 1.0))
                    lo += largo + int(r.integers(-3, 4))
    elif nom == "zigzag":
        for c in _contornos(mask, esc, t.get("d", .055), K):
            p = _remuestrea(c, K * t.get("paso", .022))
            tg = np.gradient(p, axis=0)
            tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
            nor = np.stack([-tg[:, 1], tg[:, 0]], 1)
            amp = K * t.get("amp", .017) * r.uniform(.5, 1.3, len(p)) * (1 - 2 * (np.arange(len(p)) % 2))
            trazo(M, p + nor * amp[:, None], w, r, .5)
    elif nom == "eco":                                        # por dónde acaba de pasar
        for n, atr in enumerate(t.get("atrasos", [3, 6])):
            _, ma, e = _dibujo(R, s, max(d - atr, 0))
            for c in _contornos(ma, e, t.get("d", .0), K):
                p = _remuestrea(c, w * 3)
                lo = int(r.integers(0, 8))
                while lo < len(p) - 4:
                    largo = int(r.integers(8, 30))
                    trazo(M, p[lo:lo + largo], w * (1 - .25 * n), r, 1.2)
                    lo += largo + int(r.integers(4, 16))
    elif nom == "velocidad":
        _, ma, e = _dibujo(R, s, max(d - 3, 0))
        m0 = _medidas(ma, e)
        v = np.array([med["cx"] - m0["cx"], (med["y0"] + med["y1"] - m0["y0"] - m0["y1"]) / 2])
        nv = np.linalg.norm(v)
        u = v / nv if nv > K * .008 else np.array([1.0, -.25])
        rastro = cv2.subtract(ma, cv2.dilate(mask, np.ones((9, 9), np.uint8)))
        ys, xs = np.nonzero(rastro)
        if len(xs) > 20:
            for j in r.choice(len(xs), min(t.get("n", 22), len(xs)), replace=False):
                p = np.array([xs[j], ys[j]]) / e
                largo = K * r.uniform(.03, .09) + nv * .5
                trazo(M, [p, p - u * largo * .5 + r.normal(0, K * .004, 2), p - u * largo], w * .9, r, .6)
    elif nom == "ojos":
        paso = K * t.get("paso", .17)
        celdas = [((x + .5 + .5 * (y % 2)) * paso * 1.12, (y + .5) * paso * .82)
                  for y in range(int(H / (paso * .82)) + 1) for x in range(-1, int(W / (paso * 1.12)) + 1)]
        orden = fijo.permutation(len(celdas))
        ve = cv2.dilate(mask, np.ones((int(K * esc * .09) | 1,) * 2, np.uint8))
        cuantos = int(np.clip(edad / max(t.get("llega", 24), 1), 0, 1) * len(celdas)) if t.get("llega") else len(celdas)
        cuantos = max(cuantos, min(t.get("minimo", 3), len(celdas)))
        for n, j in enumerate(orden[:cuantos]):
            c = np.array(celdas[j]) + fijo.normal(0, paso * .09, 2)
            a = paso * fijo.uniform(.26, .50)
            ix, iy = int(np.clip(c[0] * esc, 0, mask.shape[1] - 1)), int(np.clip(c[1] * esc, 0, mask.shape[0] - 1))
            if ve[iy, ix] or not (0 < c[0] < W and 0 < c[1] < H):
                continue
            giro = fijo.uniform(-.3, .3)
            G = np.array([[np.cos(giro), -np.sin(giro)], [np.sin(giro), np.cos(giro)]])
            P = lambda q: c + G @ (np.array(q) * a)
            cierra = t.get("cierran")
            if cierra is not None and i >= cierra + (n * 7) % 16:      # se van cerrando, uno por uno
                trazo(M, _bez(P((-1, -.05)), P((0, .55)), P((1, -.05))), w, r)
                for q in (-.55, 0, .55):
                    trazo(M, [P((q, .32)), P((q * 1.25, .68))], w * .75, r, .4)
                continue
            trazo(M, _bez(P((-1, .05)), P((0, -.95)), P((1.05, -.02))), w, r)
            trazo(M, _bez(P((-.92, .02)), P((0, .72)), P((.98, .06))), w * .85, r)
            mira = np.array([med["cx"], (med["y0"] + med["y1"]) / 2]) - c
            ic = c + mira / (np.linalg.norm(mira) + 1e-6) * a * .2
            th = np.linspace(0, 4.6 * np.pi, 34)
            rad = a * .29 * (.25 + .75 * th / th[-1])
            trazo(M, np.stack([ic[0] + rad * np.cos(th), ic[1] + rad * np.sin(th)], 1), w * .95, r, .3)
    elif nom == "rayos":
        cab = np.array([med["cx"], med["y0"] + K * .10])
        r0 = K * t.get("radio", .17)
        for j, ang in enumerate(np.linspace(-200, 20, t.get("n", 19))):
            th = np.radians(ang + fijo.uniform(-4, 4))
            u = np.array([np.cos(th), np.sin(th)])
            a0 = r0 * r.uniform(.95, 1.12)
            L = K * (.09 if j % 2 else .045) * r.uniform(.8, 1.25) * min(1, .3 + edad / 16)
            trazo(M, [cab + u * a0, cab + u * (a0 + L)], w * 1.15, r, .5)
    elif nom == "puntos":
        paso = K * t.get("paso", .062)
        ve = cv2.dilate(mask, np.ones((int(K * esc * .07) | 1,) * 2, np.uint8))
        for y in np.arange(paso * .6, H, paso):
            for x in np.arange(paso * .4 + paso * .5 * (int(y / paso) % 2), W, paso):
                p = np.array([x, y]) + fijo.normal(0, paso * .18, 2) + r.normal(0, K * .0035, 2)
                vivo = fijo.random() < t.get("densidad", .75) * min(1, edad / 14 + .15)
                ix, iy = int(np.clip(p[0] * esc, 0, mask.shape[1] - 1)), int(np.clip(p[1] * esc, 0, mask.shape[0] - 1))
                if vivo and not ve[iy, ix]:
                    u = np.array([x - med["cx"], y - med["y0"]])
                    u = u / (np.linalg.norm(u) + 1e-6)
                    trazo(M, [p, p + u * K * .011], w * 1.25, r, .2)
    elif nom == "alas":
        nace = min(1, .25 + edad / 14)
        alto = med["y1"] - med["y0"]
        raiz = np.array([med["cx"], med["y0"] + min(alto * .34, K * .30)])
        S = K * t.get("envergadura", .50) * nace
        raiz[1] = max(raiz[1], K * t.get("envergadura", .50) * .78)          # las alas no se salen por arriba
        aleteo = 1 + .09 * np.sin(d * 1.1)
        for lado in (-1, 1):
            P = lambda x, y: raiz + np.array([lado * x * S, y * S * aleteo])
            borde = np.r_[_bez(P(.06, 0), P(.30, -.72), P(.98, -.66)), _bez(P(.98, -.66), P(1.02, -.30), P(.80, -.12))]
            trazo(M, borde, w * 1.3, r)
            puntas = [(.98, -.66), (.80, -.12), (.66, .08), (.50, .22), (.34, .30), (.18, .30), (.06, .12)]
            for a, b in zip(puntas[1:-1], puntas[2:]):       # plumas: festón de abajo
                trazo(M, _bez(P(*a), P((a[0] + b[0]) / 2 + .06, (a[1] + b[1]) / 2 + .12), P(*b)), w, r)
            for q in np.linspace(.18, .86, 8):
                y0 = -.46 * np.sin(min(q, .9) * 2.0) - .02
                trazo(M, [P(q, y0 + .08), P(q * .90 - .02, y0 + .30 + .05 * np.sin(q * 9))], w * .8, r, .5)
    elif nom == "nudo":                                       # lo que pesa encima
        cab = np.array([med["cx"], max(med["y0"] - K * t.get("alto", .02), K * .15)])
        R0 = K * t.get("radio", .15)
        th = np.linspace(0, 2 * np.pi * t.get("vueltas", 11), 420)
        rx = R0 * (1 + .45 * np.sin(th * .37 + d * .9) + .25 * _suave(r, len(th), 30))
        ry = R0 * (.55 + .3 * np.sin(th * .53 + d * .6))
        p = np.stack([cab[0] + rx * np.cos(th) + R0 * .5 * _suave(r, len(th), 45),
                      cab[1] + ry * np.sin(th * 1.07) + R0 * .2 * _suave(r, len(th), 45)], 1)
        n = int(len(p) * min(1, .12 + edad / max(t.get("llega", 36), 1)))
        trazo(M, p[:max(n, 2)], w * .9, r, .8)
        for j in range(5):                                    # hilos que bajan hacia ella
            x = cab[0] + (j - 2) * R0 * .55
            trazo(M, _bez((x, cab[1] + R0 * .5), (x + r.uniform(-1, 1) * R0 * .5, cab[1] + R0 * 1.1), (x + (j - 2) * R0 * .1, cab[1] + R0 * r.uniform(1.0, 1.7))), w * .6, r, 1.6)
    elif nom == "marco":                                      # el borde de la hoja, a mano
        m = K * t.get("margen", .035)
        for a, b in (((m, m), (W - m, m)), ((W - m, m), (W - m, H - m)), ((W - m, H - m), (m, H - m)), ((m, H - m), (m, m))):
            trazo(M, [a, ((a[0] + b[0]) / 2 + r.normal(0, K * .006), (a[1] + b[1]) / 2 + r.normal(0, K * .006)), b], w, r, .7)
    elif nom == "palabra":
        from PIL import Image, ImageDraw, ImageFont
        v = PE.fmt(W, H) == "v"
        tam = int(K * t.get("size", .15))
        font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "PermanentMarker-Regular.ttf"), tam)
        txt = t["texto"]
        bb = font.getbbox(txt)
        tw, th_ = bb[2] - bb[0], bb[3] - bb[1]
        im = Image.new("L", (tw + tam, th_ + tam), 0)
        ImageDraw.Draw(im).text((tam // 2 - bb[0], tam // 2 - bb[1]), txt, font=font, fill=255)
        a = np.array(im)
        k_ = min(1.0, W * .84 / a.shape[1])
        a = cv2.resize(a, None, fx=k_, fy=k_)
        h_, w_ = a.shape
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        dx = cv2.resize(r.uniform(-1, 1, (h_ // 22 + 2, w_ // 22 + 2)).astype(np.float32), (w_, h_)) * K * .006
        dy = cv2.resize(r.uniform(-1, 1, (h_ // 22 + 2, w_ // 22 + 2)).astype(np.float32), (w_, h_)) * K * .006
        a = cv2.remap(a, xx + dx, yy + dy, cv2.INTER_LINEAR)
        a[:, int(w_ * min(1, (edad + cada) / max(t.get("escribe", 14), 1))):] = 0     # se escribe de izquierda a derecha
        cx = int(W * t.get("x_v" if v else "x", .5))
        cy = int(H * t.get("y_v" if v else "y", .70 if v else .84))
        x0, y0 = cx - w_ // 2, cy - h_ // 2
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w_, W), min(y0 + h_, H)
        M[ya:yb, xa:xb] = a[ya - y0:yb - y0, xa - x0:xb - x0]
    else:
        raise SystemExit(f"gb_toma: no conozco el trazo {nom!r}")
    if atras and fuera is not None:
        M = cv2.multiply(M, fuera, scale=1 / 255)             # pasa por DETRÁS de la persona
    return M


def _recuadros(R, f, s, lista, i, d, seed):
    """Fotos chicas pegadas encima, con su marco a mano (otros momentos de la misma toma)."""
    W, H = R.W, R.H
    K = min(W, H)
    for n, q in enumerate(lista):
        if i < q.get("desde", 0):
            continue
        r = _rng("rec", n, d)
        w, h = int(q["w"] * W), int(q["h"] * H)
        x, y = int(q["x"] * W - w / 2 + r.normal(0, K * .002)), int(q["y"] * H - h / 2 + r.normal(0, K * .002))
        g = R.source(q.get("src", s["src"])).frame(float(q.get("in", 0)) + (i - q.get("desde", 0)) // 2 * 2 / R.fps)
        k = max(w / g.shape[1], h / g.shape[0]) * q.get("zoom", 1.0)
        g = cv2.resize(g, None, fx=k, fy=k)
        gx = int(np.clip(q.get("cx", .5) * g.shape[1] - w / 2, 0, g.shape[1] - w))
        gy = int(np.clip(q.get("cy", .5) * g.shape[0] - h / 2, 0, g.shape[0] - h))
        hoja = np.zeros((H, W, 3), np.uint8)
        x, y = int(np.clip(x, 0, W - w)), int(np.clip(y, 0, H - h))
        hoja[y:y + h, x:x + w] = g[gy:gy + h, gx:gx + w]
        hoja = _copia(R, hoja, q.get("copia", "magenta"), seed + n)
        f[y:y + h, x:x + w] = hoja[y:y + h, x:x + w]
        M = np.zeros((H, W), np.uint8)
        e = K * .008
        esq = [(x - e, y - e), (x + w + e, y - e * .6), (x + w + e * .5, y + h + e), (x - e * .8, y + h + e * .7), (x - e, y - e * 2)]
        for a, b in zip(esq[:-1], esq[1:]):
            trazo(M, [a, b], K * .012, r, .6)
        pinta(f, M, q.get("color", TIZA), .9, _grano(W, H, seed + n, "crayon"))


def gb_toma(R, s, i, k):
    cada = int(s.get("cada", 2))
    d = i // cada
    W, H = R.W, R.H
    llave = ("f", k, d, W, H)
    if llave in _M:
        return _M[llave].copy()
    img, mask, esc = _dibujo(R, s, d)
    if d > 0:                                                  # la máscara no tiembla sola: lo que tiembla es el trazo
        _, prev, _ = _dibujo(R, s, d - 1)
        mask = cv2.threshold(cv2.addWeighted(mask, .7, prev, .3, 0), 127, 255, cv2.THRESH_BINARY)[1]
    seed = PE.hash_estable(("dib", k, d))
    f = _copia(R, img, s.get("copia", "cian"), seed)
    K = min(W, H)
    grande = cv2.resize(mask, (W, H))
    fuera = cv2.bitwise_not(cv2.GaussianBlur(grande, (0, 0), 2))
    if s.get("papel") and i >= s.get("papel_desde", 0):        # el fondo repintado como hoja blanca
        r = _rng("papel", k, d)
        rec = np.zeros((H, W), np.uint8)
        for c in _contornos(mask, esc, .028, K):
            p = _remuestrea(c, K * .03)
            p = p + r.normal(0, K * .006, p.shape)
            cv2.fillPoly(rec, [p.astype(np.int32)], 255, cv2.LINE_AA)
        g = _grano(W, H, seed, "papel")
        hoja = np.empty((H, W, 3), np.uint8)
        hoja[:] = _bgr(PAPEL)
        hoja = cv2.subtract(hoja, cv2.merge([cv2.subtract(134, g)] * 3))
        f = PE.mezcla(hoja, f, rec)
        M = np.zeros((H, W), np.uint8)
        for c in _contornos(mask, esc, .030, K):
            trazo(M, c, K * .0075, r, 1.3)
        pinta(f, M, "#141414", .9, _grano(W, H, seed, "plumon"))
    lista = s.get("recuadros_v" if PE.fmt(W, H) == "v" else "recuadros")
    if lista:
        _recuadros(R, f, s, lista, i, d, seed)
    for n, t in enumerate(s.get("trazos", [])):
        if not (t.get("desde", 0) <= i < t.get("hasta", 10 ** 9)):
            continue
        M = _garabatos(R, s, dict(t, semilla=n), d, i, k, mask, esc, fuera)
        color = t.get("color", TIZA)
        tex = t.get("punta", "crayon" if color == TIZA else "plumon")
        pinta(f, M, color, t.get("alfa", .93 if tex == "plumon" else .9), _grano(W, H, seed + n * 7, tex))
    _M[llave] = f
    for q in [q for q in _M if q[0] == "f"][:-3]:
        del _M[q]
    return f.copy()


# ================================================================== mundos: muchos dibujos distintos que se turnan
"""gb_mundos  Varias tomas, cada una con su tinta, su fondo y su dibujo («mundo»), y un `orden` que las turna cada 1 a 3
dibujos. Cada mundo retoma su toma donde la dejó, así que al volver sigue tocando, saltando o cantando.

  {"scene": "gb_mundos", "dur": 288, "cada": 2, "look": "none", "clean": true,
   "mundos": {"boca": {"src": …, "in": 0, "tinta": "cruda", "fondo": "papel", "dibujos": [{"t": "boca", "color": "#d8142c"}]}, …},
   "orden": "boca boca noche luna …"}

Mundo: src, in, vel, foco / foco_v [x, y], zoom / zoom_v, espejo, tinta, niveles [negro, blanco], barrido (px/lado corto),
fondo ("papel" | "rayos" | {src, in, tinta, foco, zoom, borroso}), disco {c, r, fuera} (y c_v, r_v), figuras [{src, x, y, h, tinta}]
(y sus _v), dibujos [{t, …}], fotos / fotos_v [{src, in, x, y, w, h, foco, tinta, giro}].
Dibujos: rayones, rafagas, boca, manos, halo, ondas, corona, llamas, confeti, estallido, cable, cerco, aro, marco_mano, tacha."""
NEGRO = "#17160d"
TINTAS = {   # degradado por luminancia, cuánto pesa sobre la toma y saturación de lo que queda de la toma
    "cian":    ([(0, NEGRO), (.20, "#14403f"), (.42, "#1c7fae"), (.60, "#55bdec"), (.76, "#d9f1f9"), (1, "#fdf6f8")], .90, 1.2),
    "azul":    ([(0, "#191a14"), (.22, "#23306f"), (.46, "#4a60d0"), (.68, "#8fb0f2"), (.86, "#f0f2fb"), (1, "#fdf6f8")], .90, 1.1),
    "noche":   ([(0, NEGRO), (.30, "#1f2130"), (.50, "#2a6d86"), (.70, "#7fcfe2"), (.86, "#f3f2f6"), (1, "#fdf4f6")], .82, 1.5),
    "magenta": ([(0, "#1e130f"), (.24, "#5d1046"), (.46, "#b01a78"), (.64, "#c98fd6"), (.80, "#f6dcea"), (1, "#fdf2f6")], .90, 1.2),
    "rosa":    ([(0, "#120a0c"), (.34, "#3b1420"), (.60, "#c23f7e"), (.82, "#f7a6cd"), (1, "#fff3f7")], .88, 1.4),
    "rojo":    ([(0, "#170c0a"), (.26, "#6d0f22"), (.48, "#d3183f"), (.66, "#ee8560"), (.82, "#fbdccb"), (1, "#fff4f0")], .88, 1.2),
    "quemada": ([(0, "#1f4d45"), (.14, "#23946c"), (.28, "#42b6e2"), (.44, "#9fdff6"), (.58, "#fbf4f8"), (1, "#ffffff")], .88, 1.6),
    "calle":   ([(0, NEGRO), (.22, "#2a4a4a"), (.46, "#2f9fae"), (.70, "#8fd8e4"), (1, "#fdf4f6")], .66, 2.2),
    "hueso":   ([(0, "#0d0a09"), (.30, "#4a2a22"), (.52, "#c49a92"), (.72, "#f6e3e4"), (1, "#fffafa")], .82, 1.6),
    "cruda":   ([(0, "#0f1512"), (.28, "#173f45"), (.50, "#4f8f98"), (.72, "#d9d6dc"), (1, "#fdf4f6")], .84, 1.5),
    "morada":  ([(0, "#160f1c"), (.26, "#43157a"), (.50, "#8a24b4"), (.68, "#7f9cf0"), (.86, "#ece8fa"), (1, "#fdf4f8")], .90, 1.1),
}


def _v(d, clave, v, por=None):
    """Valor de d para el formato: en vertical manda `clave_v` si existe."""
    return d.get(clave + "_v", d.get(clave, por)) if v else d.get(clave, por)


def _encuadra(R, d, t, W, H, v):
    f = R.source(d["src"]).frame(t)
    H0, W0 = f.shape[:2]
    fx, fy = _v(d, "foco", v, [.5, .5])
    z = float(_v(d, "zoom", v, 1.0))
    e = max(W / W0, H / H0) * z
    w, h = W / e, H / e
    x, y = np.clip(fx * W0 - w / 2, 0, W0 - w), np.clip(fy * H0 - h / 2, 0, H0 - h)
    g = cv2.warpAffine(f, np.float32([[e, 0, -x * e], [0, e, -y * e]]), (W, H), flags=cv2.INTER_LINEAR if e > .7 else cv2.INTER_AREA)
    return g[:, ::-1].copy() if d.get("espejo") else g


def _imprime(img, tinta, K, seed, niveles=None):
    """La toma como impresión barata: niveles duros, duotono, filo de fotocopia y tinta corrida."""
    mapa, peso, sat = TINTAS[tinta] if isinstance(tinta, str) else tinta
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    a, b = niveles or (np.percentile(g[::8, ::8], 6), np.percentile(g[::8, ::8], 95))
    x = np.clip((np.arange(256) - a) / max(b - a, 1), 0, 1)
    curva = ((x * x * (3 - 2 * x)) * .65 + x * .35) * 255
    img = cv2.LUT(cv2.GaussianBlur(img, (0, 0), K * .0016), curva.astype(np.uint8)[None])
    blando = cv2.GaussianBlur(img, (0, 0), K * .0055)
    img = cv2.addWeighted(img, 1.95, blando, -.95, 0)                       # el filo claro alrededor de todo
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    dos = cv2.LUT(cv2.merge([g, g, g]), _lut(mapa))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=sat)
    out = cv2.addWeighted(dos, peso, cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), 1 - peso, 0)
    d = max(1, int(round(K * .0032)))
    out[:, d:, 2] = out[:, :-d, 2].copy()
    out[:, :-d, 0] = out[:, d:, 0].copy()
    return out


def _trama(f, seed):
    """Papel: fibra gruesa y manchas donde la tinta no agarró."""
    H, W = f.shape[:2]
    g = _grano(W, H, seed, "papel")
    f = cv2.subtract(f, cv2.merge([cv2.convertScaleAbs(cv2.subtract(128, g), alpha=1.0)] * 3))
    return cv2.add(f, cv2.merge([cv2.convertScaleAbs(cv2.subtract(g, 128), alpha=.6)] * 3))


def _curva(p, n=10):
    """Curva suave que pasa por los puntos."""
    p = np.asarray(p, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    o = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t ** 2 + (3 * b - a - 3 * c + e) * t ** 3)
         for a, b, c, e in zip(q[:-3], q[1:-2], q[2:-1], q[3:])]
    return np.vstack(o + [p[-1:]])


def mano(M, pts, w, r, nervio=.35, curva=True):
    """Trazo de plumón hecho de un jalón: la línea va firme y larga; el pulso cambia despacio."""
    p = _remuestrea(_curva(pts) if curva else pts, max(2.5, w * .45))
    n = len(p)
    if n < 2:
        return
    tg = np.gradient(p, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
    p = p + np.stack([-tg[:, 1], tg[:, 0]], 1) * (w * nervio * _suave(r, n, 16))[:, None]
    g = w * (1 + .22 * _suave(r, n, 22))
    q = (p * 8).astype(np.int32)
    for i in range(n - 1):
        cv2.line(M, q[i], q[i + 1], 255, max(int(round(g[i])), 1), cv2.LINE_AA, 3)


def _una_mano(M, p, S, ang, r, w, relleno):
    """Mano levantada con dedos desiguales y el brazo que se va del cuadro."""
    c, s = np.cos(ang), np.sin(ang)
    G = lambda q: np.array(p) + np.array([[c, -s], [s, c]]) @ (np.array(q, float) * S)
    pts = [(-.30, 2.4), (-.26, .9), (-.42, .35), (-.86, -.06 + r.normal(0, .08)), (-.78, -.24), (-.40, .02)]
    x = -.40
    for j in range(4):
        L = (.92, 1.12, 1.04, .78)[j] * r.uniform(.72, 1.12)
        ab = (j - 1.5) * .15 + r.normal(0, .06)
        pts += [(x + ab * .5, -.55 * L), (x + .06 + ab, -L), (x + .17 + ab, -L * .97), (x + .17 + ab * .4, -.42 * L), (x + .20, -.14)]
        x += .205
    pts += [(.44, .35), (.30, .95), (.34, 2.4)]
    mano(M, [G(q) for q in pts], w, r, .3)
    if relleno:
        z = [(-.28 + .56 * (k % 2) + r.normal(0, .05), .62 - k * .075) for k in range(9)]
        mano(M, [G(q) for q in z], w, r, .2, False)


def _dibuja(M, t, r, fijo, W, H, K, mask, esc, med, v, n):
    """Un garabato del mundo sobre la máscara M. Cambia entero en cada dibujo (r); `fijo` es lo que conserva su lugar."""
    nom, w = t["t"], K * t.get("grosor", .0105)
    U = lambda x, y: np.array([x * W, y * H])
    lejos = lambda p, d=0: not (0 <= p[0] * esc < mask.shape[1] and 0 <= p[1] * esc < mask.shape[0] and mask[int(p[1] * esc), int(p[0] * esc)])
    if nom == "rayones":                                       # zigzags grandes de un jalón que invaden el cuadro
        for _ in range(t.get("n", 7)):
            c = U(r.uniform(-.02, 1.02), r.uniform(-.02, 1.02))
            for _q in range(6):
                if lejos(c):
                    break
                c = U(r.uniform(-.02, 1.02), r.uniform(-.02, 1.02))
            a = r.uniform(0, np.pi)
            eje, lado = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            g = r.random()
            if g < .34:                                        # raya suelta, larga
                L = K * r.uniform(.12, .5)
                mano(M, [c, c + eje * L * .5 + lado * L * r.uniform(-.18, .18), c + eje * L], w * r.uniform(.6, 1.2), r, .4)
                continue
            amp, paso = (K * r.uniform(.12, .30), K * r.uniform(.04, .10)) if g > .68 else (K * r.uniform(.03, .10), K * r.uniform(.02, .05))
            sesgo = r.uniform(-.7, .7)                         # el zigzag se acuesta: ningún pico sale parejo
            pts = [c + eje * paso * (j + r.normal(0, .3)) + (lado + eje * sesgo) * amp * (1 if j % 2 else -1) * r.uniform(.25, 1.2) for j in range(int(r.integers(3, 11)))]
            mano(M, pts, w * r.uniform(.8, 1.3), r, .3, r.random() < .45)
    elif nom == "rafagas":                                     # rayas de velocidad, casi paralelas
        a = np.radians(_v(t, "ang", v, -32))
        u = np.array([np.cos(a), np.sin(a)])
        for _ in range(t.get("n", 16)):
            c, L = U(r.uniform(0, 1), r.uniform(0, t.get("hasta", .8))), K * r.choice([.06, .12, .22, .36]) * r.uniform(.7, 1.3)
            b = np.array([-u[1], u[0]]) * L * r.uniform(-.09, .09)
            mano(M, [c, c + u * L * .5 + b, c + u * L], w * r.uniform(.45, 1.1), r, .3)
    elif nom == "boca":                                        # el cuadro es una boca que se la traga
        al = H * _v(t, "alto", v, .34)
        ch = _rng("boca", n // 2)                              # cada dos dibujos es otra boca, no la misma temblando
        z1, z2 = ch.uniform(-.06, .06, 2)
        labio = lambda y0, s, z: [U(-.03, y0 + s * .20 + z), U(.10, y0 + s * .05), U(.30, y0 - s * .03 + z), U(.5, y0 + s * .02), U(.70, y0 - s * .03 - z), U(.90, y0 + s * .05), U(1.03, y0 + s * .20 - z)]
        for p in range(3):
            mano(M, [q + r.normal(0, K * .012, 2) for q in labio(.03 + p * .028, 1, z1)], w * r.uniform(.8, 1.3), r)
            mano(M, [q + r.normal(0, K * .012, 2) for q in labio(.975 - p * .026, -1, z2)], w * r.uniform(.8, 1.3), r)
        for arriba in (1, -1):
            x = -.04 * W + ch.uniform(-.03, .03) * W
            while x < W * 1.02:
                a = K * ch.choice([.07, .11, .15, .22]) * ch.uniform(.8, 1.2)
                if ch.random() < .13:                          # le falta un diente
                    x += a * .8
                    continue
                h = al * ch.uniform(.35, 1.0) * (1 if arriba > 0 else .66)
                y0, chueco = (H * .05 if arriba > 0 else H * .95), a * ch.uniform(-.45, .45)
                j = lambda: r.normal(0, K * .009)
                if ch.random() < .3:                           # colmillo
                    pts = [(x, y0), (x + a * .3 + chueco * .4 + j(), y0 + arriba * h * .6), (x + a * .5 + chueco, y0 + arriba * h * 1.15), (x + a * .74 + chueco * .4 + j(), y0 + arriba * h * .5), (x + a, y0)]
                else:
                    pts = [(x, y0), (x + a * .02 + chueco * .5, y0 + arriba * h * .7), (x + a * .25 + chueco + j(), y0 + arriba * h), (x + a * .75 + chueco + j(), y0 + arriba * h * ch.uniform(.75, 1.1)), (x + a * .97 + chueco * .5, y0 + arriba * h * .6), (x + a, y0)]
                mano(M, pts, w * r.uniform(.8, 1.25), r, .5)
                if ch.random() < .3:                           # una muela tapada a rayones
                    k_ = int(ch.integers(5, 13))
                    z = [(x + a * (.12 if k % 2 else .88) + chueco * k / k_ + j(), y0 + arriba * h * (k + .5) / k_) for k in range(k_)]
                    mano(M, z, w * 1.15, r, .2, False)
                x += a * ch.uniform(.86, 1.12)
        th = np.linspace(0, 2 * np.pi * ch.uniform(2.2, 3.4), 60)          # la garganta: una espiral jalada
        R1 = K * np.linspace(.50, .16, 60)
        c = U(*_v(t, "o", v, [.5, .5]))
        ax, ay = (.95, 1.0) if v else (1.55, .62)
        if n % 3 != 1:
            mano(M, np.stack([c[0] + R1 * ax * np.cos(th) + K * .02 * _suave(r, 60, 6), c[1] + R1 * ay * np.sin(th) + K * .02 * _suave(r, 60, 6)], 1), w * .9, r, .4)
        for lado in (0, 1):                                    # las comisuras: garabatos que suben y bajan
            x0 = W * (.0 if lado == 0 else 1.0)
            for _ in range(2):
                y1, y2 = ch.uniform(.28, .45), ch.uniform(.58, .8)
                pts = [(x0 + (1 - 2 * lado) * K * (r.uniform(.02, .10) if q % 2 else r.uniform(.12, .42)), H * y) for q, y in enumerate(np.linspace(y1, y2, int(ch.integers(6, 15))))]
                mano(M, pts, w * r.uniform(.8, 1.2), r, .4, r.random() < .6)
    elif nom == "manos":                                       # el público: ninguna mano es igual a otra
        k = t.get("n", 15)
        for j in range(k):
            x, fila = (j + .5) / k + fijo.normal(0, .02), j % 3
            S = K * (.10, .145, .20)[fila] * fijo.uniform(.8, 1.25)
            y = _v(t, "y", v, .60) + (.0, .13, .27)[fila] + fijo.normal(0, .035) - abs(x - .5) * _v(t, "sube", v, .75)
            _una_mano(M, U(x, y) + r.normal(0, K * .012, 2), S, (x - .5) * -.9 + r.normal(0, .12), r, w * (.72 + .16 * fila), fijo.random() < t.get("relleno", .3))
    elif nom == "halo":                                        # púas alrededor de la persona, en vueltas cada vez más abiertas
        for m, d in enumerate(t.get("d", [.03, .075])):
            for c in _contornos(mask, esc, d, K):
                p = _remuestrea(c, K * t.get("paso", .02) * (1 + m * .45))
                tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6
                am = K * t.get("amp", .02) * (1 + .5 * m) * r.uniform(.35, 1.5, len(p)) * (1 - 2 * (np.arange(len(p)) % 2))
                mano(M, p + np.stack([-tg[:, 1], tg[:, 0]], 1) * am[:, None], w, r, .3, False)
    elif nom == "ondas":                                       # el grito: arcos quebrados que salen de un punto
        o = U(*_v(t, "o", v, [.4, .4])); a0, ab = np.radians(_v(t, "ang", v, 180)), np.radians(t.get("abre", 52))
        for j in range(t.get("n", 6)):
            R0 = K * (.09 + j * t.get("paso", .115)) * r.uniform(.95, 1.07)
            m = 7 + j * 3
            th = a0 + np.linspace(-ab, ab, m) * r.uniform(.8, 1.05)
            rr = R0 + K * .024 * (1 + j * .2) * (1 - 2 * (np.arange(m) % 2)) * r.uniform(.3, 1.4, m)
            mano(M, np.stack([o[0] + rr * np.cos(th), o[1] + rr * np.sin(th)], 1), w * (.85 + j * .07), r, .3, j % 2 == 0)
    elif nom == "corona":
        c = np.array([med["cx"] + K * t.get("dx", 0), max(med["y0"] - K * t.get("alto", .0), K * .185)]); S = K * t.get("ancho", .17)
        for _ in range(2):
            x = np.linspace(-1, 1, 11)
            y = np.where(np.arange(11) % 2, -.95 * r.uniform(.8, 1.25, 11), -.22)
            mano(M, [(c[0] + S * a, c[1] + S * b) for a, b in zip(np.r_[-1, x, 1, -1], np.r_[.12, y, .12, .16])] + r.normal(0, K * .005, (14, 2)), w, r, .3, False)
        for a in np.linspace(-150, -30, 8):
            u = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); q = c + u * S * r.uniform(1.45, 1.7)
            mano(M, [q, q + u * S * r.uniform(.2, .5)], w, r)
    elif nom == "llamas":                                      # lenguas que salen de la silueta hacia arriba
        for c in _contornos(mask, esc, .008, K):
            p = _remuestrea(c, K * .036)
            for q in p[:-1]:
                if q[1] > med["y0"] + (med["y1"] - med["y0"]) * t.get("hasta", .62) or not lejos(q - [0, K * .035]):
                    continue
                L, b = K * r.uniform(.05, t.get("alto", .20)), K * r.uniform(-.03, .03)
                mano(M, [q + [-K * .017, 0], q + [b - K * .012, -L * .5], q + [b * .4 + K * .012, -L], q + [b + K * .014, -L * .42], q + [K * .02, 0]], w * .85, r, .3)
    elif nom == "confeti":                                     # motas y rayitas de crayón, unas juntas y otras solas
        nubes = [(U(fijo.random(), fijo.random()), K * fijo.uniform(.12, .34), fijo.uniform(0, np.pi)) for _ in range(9)]
        for _ in range(t.get("n", 150)):
            c, d, a = nubes[int(r.integers(0, 9))]
            p = c + r.normal(0, d, 2)
            if lejos(p):
                L = K * (r.uniform(.002, .008) if r.random() < .55 else r.uniform(.015, .05))
                u = np.array([np.cos(a + r.normal(0, .35)), np.sin(a + r.normal(0, .35))])
                mano(M, [p, p + u * L], w * r.uniform(.75, 1.25), r, .2)
    elif nom == "estallido":                                   # golpe: rayas que salen de donde pega
        o = U(*_v(t, "o", v, [.5, .5])) + r.normal(0, K * .01, 2)
        for a in np.cumsum(r.uniform(.12, .75, 22)):
            if a > 6.2:
                break
            u = np.array([np.cos(a), np.sin(a)]); a0 = K * t.get("r", .13) * r.uniform(.6, 1.7)
            mano(M, [o + u * a0, o + u * (a0 + K * r.uniform(.05, t.get("largo", .30)))], w * r.uniform(.8, 1.4), r, .3)
    elif nom == "cable":                                       # el cable de la guitarra, enredado de lado a lado
        x = np.linspace(-.04, 1.04, 15)
        y = _v(t, "y", v, .70) + .11 * np.sin(x * 9 + n * .7) + r.normal(0, .03, 15)
        pts = []
        for j, (a, b) in enumerate(zip(x, y)):
            c = U(a, b); pts.append(c)
            if j % 3 == 1:
                q = K * r.uniform(.05, .10); pts += [c + [q, -q * .4], c + [q * .5, -q * 1.5], c + [-q * .5, -q * .8]]
        mano(M, pts, w * 1.35, r, .3)
    elif nom == "cerco":                                       # contorno repasado, más grueso de un lado
        for k_ in range(t.get("pasadas", 1)):
            for c in _contornos(mask, esc, t.get("d", .014) * (1 + .8 * k_), K):
                p = _remuestrea(c, K * .03)
                mano(M, p + r.normal(0, K * .004, p.shape), w * (1 - .25 * k_), r, .4)
    elif nom == "aro":                                         # vueltas de crayón alrededor del disco
        c, R0 = U(*_v(t, "c", v, [.5, .5])), K * _v(t, "r", v, .46)
        for k_ in range(t.get("vueltas", 3)):
            a0 = r.uniform(0, 6.28); th = np.linspace(a0, a0 + r.uniform(1.6, 5.2), 26)
            q = R0 * (1 + r.uniform(-.02, .05) + .018 * np.sin(th * 3 + a0))
            mano(M, np.stack([c[0] + q * np.cos(th), c[1] + q * np.sin(th)], 1), w * r.uniform(.7, 1.15), r)
    elif nom == "marco_mano":
        m = K * t.get("margen", .035); j = lambda: r.normal(0, K * .009, 2)
        e = [np.array(q, float) for q in ((m, m), (W - m, m), (W - m, H - m), (m, H - m))]
        for k_ in range(t.get("pasadas", 1)):
            for a, b in zip(e, e[1:] + e[:1]):
                mano(M, [a + j(), a * .67 + b * .33 + j(), a * .33 + b * .67 + j(), b + j()], w * 1.2, r)
    elif nom == "tacha":                                       # prohibido: ya no se tapa nada a rayones
        return
        x0, y0, x1, y1 = _v(t, "zona", v, [0, 0, .3, .3])
        k_ = t.get("n", 26)
        pts = [U(x0 + (x1 - x0) * (j / k_) + r.normal(0, .008), (y0 if j % 2 else y1) + r.normal(0, .02)) for j in range(k_)]
        mano(M, pts, w * 1.2, r, .3, False)
    else:
        raise SystemExit(f"gb_mundos: no conozco el dibujo {nom!r}")


def _figura(R, q, W, H, K, v, seed, r):
    """Un grabado recortado (PNG con alfa), entintado como el resto y con su orilla de crayón. Devuelve (imagen, alfa)."""
    key = ("fig", q["src"], W, H, str(q))
    if key not in _M:
        ruta = q["src"] if os.path.isabs(q["src"]) else os.path.join(R.base, q["src"])
        a = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
        h = int(_v(q, "h", v, .9) * H)
        w = int(h * a.shape[1] / a.shape[0])
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        if q.get("espejo"):
            a = a[:, ::-1]
        _M[key] = a.copy()
    a = _M[key]
    h, w = a.shape[:2]
    x, y = int(_v(q, "x", v, .75) * W - w / 2 + r.normal(0, K * .004)), int(_v(q, "y", v, .5) * H - h / 2 + r.normal(0, K * .004))
    T = np.float32([[1, 0, x], [0, 1, y]])
    g = cv2.warpAffine(a, T, (W, H), flags=cv2.INTER_NEAREST)
    luz = cv2.LUT(g[:, :, :3], _lut(q.get("mapa", [(0, "#10143a"), (.45, "#2c4fc4"), (1, "#6aa6f4")])))
    return luz, g[:, :, 3]


def _pega_foto(R, f, q, t, W, H, K, v, seed, r):
    """Foto chica con marco de crayón, un poco chueca."""
    w, h = int(q["w"] * (W if not q.get("k") else K)), int(q["h"] * (H if not q.get("k") else K))
    g = _imprime(_encuadra(R, dict(q, foco_v=q.get("foco", [.5, .5]), zoom_v=q.get("zoom", 1)), t, w, h, v), q.get("tinta", "rojo"), K, seed)
    a = np.radians(q.get("giro", 0) + r.normal(0, .7))
    c, s = np.cos(a), np.sin(a)
    cx, cy = q["x"] * W + r.normal(0, K * .003), q["y"] * H + r.normal(0, K * .003)
    T = np.float32([[c, -s, cx - c * w / 2 + s * h / 2], [s, c, cy - s * w / 2 - c * h / 2]])
    m = cv2.warpAffine(np.full((h, w), 255, np.uint8), T, (W, H))
    f = PE.mezcla(f, cv2.warpAffine(g, T, (W, H)), m)
    M = np.zeros((H, W), np.uint8)
    e = [T @ np.array([x, y, 1.0]) for x, y in ((0, 0), (w, 0), (w, h), (0, h))]
    for a_, b_ in zip(e, e[1:] + e[:1]):
        j = lambda: r.normal(0, K * .0045, 2)
        mano(M, [a_ + j(), (a_ + b_) / 2 + j(), b_ + j()], K * .017, r)
    pinta(f, M, q.get("color", TIZA), .86, _grano(W, H, seed + 5, "plumon"))
    return f


def _placa(R, m, img, W, H, v, esc):
    """Recorte contra la placa limpia (mediana de la toma, cámara fija): aguanta gente de cabeza, donde el modelo se pierde."""
    key = ("placa", m["src"], W, H, str(_v(m, "foco", v)), str(_v(m, "zoom", v)))
    if key not in _M:
        a, b = m.get("placa", [0, 6])
        q = [cv2.resize(_encuadra(R, m, t, W, H, v), None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA) for t in np.linspace(a, b, 13)]
        _M[key] = cv2.GaussianBlur(np.median(np.stack(q), 0).astype(np.uint8), (0, 0), 1.2)
    c = cv2.GaussianBlur(cv2.resize(img, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA), (0, 0), 1.2)
    u = (cv2.absdiff(c, _M[key]).max(2) > m.get("umbral", 26)).astype(np.uint8) * 255
    el = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))
    u = cv2.morphologyEx(u, cv2.MORPH_OPEN, el(5))
    cerca = cv2.dilate(u, el(17))                              # el modelo solo rellena huecos pegados a lo que sí se movió
    u = cv2.max(u, cv2.bitwise_and(cerca, _segmenta(cv2.resize(img, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA))))
    u = cv2.morphologyEx(u, cv2.MORPH_CLOSE, el(13))
    u = cv2.threshold(cv2.GaussianBlur(u, (0, 0), 2.2), 127, 255, cv2.THRESH_BINARY)[1]
    cs, _ = cv2.findContours(u, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    o = np.zeros_like(u)
    if cs:
        mx = max(cv2.contourArea(q) for q in cs)
        cv2.drawContours(o, [q for q in cs if cv2.contourArea(q) > .12 * mx], -1, 255, -1)
    return o


def _orden(s):
    """Lista de (mundo, cuántos dibujos suyos ya pasaron), uno por dibujo."""
    key = ("orden", str(s["orden"]))
    if key not in _M:
        nombres = s["orden"].split() if isinstance(s["orden"], str) else s["orden"]
        cuenta, out = {}, []
        for q in nombres:
            out.append((q, cuenta.get(q, 0)))
            cuenta[q] = cuenta.get(q, 0) + 1
        _M[key] = out
    return _M[key]


def _mundo(R, s, d):
    """El dibujo d de la pieza."""
    W, H = R.W, R.H
    K, v = min(W, H), PE.fmt(W, H) == "v"
    lista = _orden(s)
    nombre, n = lista[d % len(lista)]
    m = s["mundos"][nombre]
    paso = s.get("cada", 2) / R.fps
    seed = PE.hash_estable(("mundo", nombre, n))
    r = _rng("mundo", nombre, n)
    img = _encuadra(R, m, m.get("in", 0) + n * paso * m.get("vel", 1.0), W, H, v)
    esc = 540 / max(W, H) if max(W, H) > 540 else 1.0
    if any(m.get(q) for q in ("fondo", "figuras", "recorta")) or any(t["t"] in ("halo", "cerco", "llamas", "corona") for t in m.get("dibujos", [])):
        mask = _placa(R, m, img, W, H, v, esc) if m.get("placa") else _segmenta(cv2.resize(img, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA))
    else:
        mask = np.zeros((int(H * esc), int(W * esc)), np.uint8)
    med = _medidas(mask, esc)
    b = m.get("barrido")
    if b:                                                      # la cámara se fue de lado: todo corrido
        k_ = max(3, int(b * K)) | 1
        ker = np.zeros((k_, k_), np.float32); a = np.radians(m.get("barrido_ang", 12)); c = k_ // 2
        cv2.line(ker, (int(c - c * np.cos(a)), int(c - c * np.sin(a))), (int(c + c * np.cos(a)), int(c + c * np.sin(a))), 1, 1)
        img = cv2.filter2D(img, -1, ker / ker.sum())
    f = _imprime(img, m.get("tinta", "cian"), K, seed, m.get("niveles"))
    if m.get("fondo") or m.get("figuras"):
        rec = cv2.GaussianBlur(cv2.resize(mask, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), K * .004)
        rec = cv2.convertScaleAbs(cv2.subtract(rec, 96), alpha=255 / 60)
        q = m.get("fondo")
        if q == "papel":
            z = np.empty((H, W, 3), np.uint8); z[:] = _bgr("#fbeef0")
        elif q == "rayos":
            z = np.empty((H, W, 3), np.uint8); z[:] = _bgr(m.get("rayo_a", "#e0408f"))
            o = np.array([med["cx"], med["y0"] + K * .12]); L = W + H
            for a in np.arange(0, 2 * np.pi, .30) + r.uniform(0, .3):
                an = .15 * r.uniform(.6, 1.2)
                l1, l2 = (o + np.linspace(0, L, 60)[:, None] * [np.cos(q_), np.sin(q_)] for q_ in (a, a + an))
                l1, l2 = l1 + r.normal(0, K * .0035, l1.shape), l2 + r.normal(0, K * .0035, l2.shape)      # pintado a brocha
                cv2.fillPoly(z, [np.r_[l1, l2[::-1]].astype(np.int32)], _bgr(m.get("rayo_b", "#fbdcea")).tolist(), cv2.LINE_AA)
            mancha = cv2.resize(r.random((H // 90 + 2, W // 90 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
            z = cv2.subtract(z, cv2.merge([cv2.convertScaleAbs(np.clip(mancha - .45, 0, 1), alpha=c) for c in (40, 150, 60)]))
        elif q:
            z = _encuadra(R, q, q.get("in", 0) + n * paso, W, H, v)
            if q.get("borroso"):
                z = cv2.resize(cv2.GaussianBlur(cv2.resize(z, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), q["borroso"] * K / 6), (W, H))
            z = _imprime(z, q.get("tinta", "noche"), K, seed + 3, q.get("niveles"))
        else:
            z = f.copy()
        for g in m.get("figuras", []):
            luz, al = _figura(R, g, W, H, K, v, seed, r)
            z = PE.mezcla(z, luz, al)
            Mq = np.zeros((H, W), np.uint8)
            for c in _contornos(cv2.resize(al, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA), esc, .006, K):
                p = _remuestrea(c, K * .03); mano(Mq, p + r.normal(0, K * .003, p.shape), K * .011, r)
            pinta(z, Mq, TIZA, .85, _grano(W, H, seed + 8, "plumon"))
        # la persona con su franja sin recortar bien, como con tijeras y prisa
        if q == "papel" or m.get("orilla"):
            orilla = np.zeros((H, W), np.uint8)
            for c in _contornos(mask, esc, .016, K):
                p = _remuestrea(c, K * .035)
                cv2.fillPoly(orilla, [_curva(p + r.normal(0, K * .004, p.shape), 5).astype(np.int32)], 255, cv2.LINE_AA)
            z = PE.mezcla(z, f, orilla)
        f = PE.mezcla(z, f, rec)
    o = m.get("disco")
    if o:                                                      # todo pasa dentro de un círculo; afuera, otra tinta
        cd, rd = np.array(_v(o, "c", v, [.5, .5])) * [W, H], K * _v(o, "r", v, .46)
        th = np.linspace(0, 2 * np.pi, 60)
        q = rd * (1 + .012 * np.sin(th * 5 + n) + r.normal(0, .003, 60))
        dm = np.zeros((H, W), np.uint8)
        cv2.fillPoly(dm, [np.stack([cd[0] + q * np.cos(th), cd[1] + q * np.sin(th)], 1).astype(np.int32)], 255, cv2.LINE_AA)
        dm = cv2.GaussianBlur(dm, (0, 0), K * .006)
        af = o.get("fuera", "noche")
        if isinstance(af, dict):
            z = _imprime(_encuadra(R, af, af.get("in", 0) + n * paso, W, H, v), af.get("tinta", "azul"), K, seed + 4, af.get("niveles"))
        else:
            z = np.empty((H, W, 3), np.uint8); z[:] = _bgr(af if af.startswith("#") else NEGRO)
        f = PE.mezcla(z, f, dm)
    f = _trama(f, seed)
    for j, g in enumerate(_v(m, "fotos", v, []) or []):
        if n % g.get("cada", 1) == 0 and n >= g.get("desde", 0):
            f = _pega_foto(R, f, g, g.get("in", 0) + n * paso, W, H, K, v, seed + 20 + j, r)
    fuera = cv2.bitwise_not(cv2.resize(mask, (W, H)))
    for j, t in enumerate(m.get("dibujos", [])):
        solo = t.get("solo")                                   # en qué dibujos del mundo sale: [0, 2] de cada `de`
        if solo is not None and n % t.get("de", 3) not in solo:
            continue
        M = np.zeros((H, W), np.uint8)
        _dibuja(M, t, _rng(nombre, n, j), _rng(nombre, j, "fijo"), W, H, K, mask, esc, med, v, n)
        if t.get("atras", t["t"] in ("rayones", "manos", "boca", "ondas", "confeti", "cable", "halo", "llamas")):
            M = cv2.multiply(M, fuera, scale=1 / 255)
        color = t.get("color", TIZA)
        pinta(f, M, color, t.get("alfa", .84 if color == TIZA else .95), _grano(W, H, seed + 11 + j, "plumon"))
    return f


def gb_mundos(R, s, i, k):
    d = i // int(s.get("cada", 2))
    llave = ("mundo", k, d, R.W, R.H)
    if llave not in _M:
        for q in [q for q in _M if q[0] == "mundo"]:
            del _M[q]
        _M[llave] = _mundo(R, s, d)
    return _M[llave].copy()


SHOTS = {"gb_toma": gb_toma, "gb_mundos": gb_mundos}
