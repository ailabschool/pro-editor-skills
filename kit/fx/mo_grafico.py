"""mo_grafico: deporte como gráfico. Persona entera recortada, negra y brillante, sobre blanco o negro puros; una cancha de asfalto
dibujada por código que se curva como forma abstracta; un solo objeto (el balón) que se enciende en rojo con un recuadro fino.

Escenas: `mo_figura` (persona y balón con mate), `mo_cancha` (ráfaga de líneas en asfalto), `mo_puntos` (la figura se arma o se
deshace en polvo), `mo_cuero` (macro del balón) y `mo_cenital` (toma aérea en blanco y negro puros sobre la cancha).
El mate viene de examples/monocromo_acento/hacer_matte.py: arriba la persona, abajo el balón.
"""
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador

ROJO = "#e2231a"
BLANCO, NEGRO = 241, 6
_cache = {}


def _bgr(c):
    return np.array([int(c.lstrip("#")[j:j + 2], 16) for j in (4, 2, 0)], np.float32)


def _val(kf, i, d=0.0):
    """Número o claves [[cuadro, valor], ...]."""
    if kf is None:
        return d
    if isinstance(kf, (int, float)):
        return float(kf)
    return float(np.interp(i, [k[0] for k in kf], [k[1] for k in kf]))


def _guarda(k, hacer, tope=24):
    if k not in _cache:
        if len(_cache) > tope:
            _cache.pop(next(iter(_cache)))
        _cache[k] = hacer()
    return _cache[k]


# ------------------------------------------------------------------ asfalto y cancha
def _grano():
    """Asfalto que se repite sin costura, 1024 px = 1.28 m: piedra clara y hueco negro."""
    def hacer():
        g = np.random.default_rng(11)
        n = 1024
        def ruido(s):
            a = g.random((n, n), np.float32)
            a = cv2.GaussianBlur(np.tile(a, (3, 3)), (0, 0), s)[n:2 * n, n:2 * n]
            return (a - a.mean()) / a.std()
        piedra = ruido(1.7) * .62 + ruido(4.2) * .38
        sucio = ruido(60)
        return np.clip(.17 + .105 * piedra + .16 * np.clip(piedra - 1.0, 0, 3) + .025 * sucio, 0, 1).astype(np.float32)
    return _guarda("grano", hacer)


def _lineas(x, z, px):
    """Pintura de la cancha en metros: 0..1. `px` = metros por pixel (para el suavizado de la orilla)."""
    w = .045
    r0 = np.hypot(x, z)
    d = np.minimum(np.abs(r0 - 1.8), np.abs(r0 - .62))                                    # círculo central
    d = np.minimum(d, np.abs(z))                                                         # media cancha
    d = np.minimum(d, np.abs(np.abs(x) - 7.5))                                            # bandas
    za = np.abs(z)
    q = 14.0 - za                                                                        # distancia a la línea de fondo
    d = np.minimum(d, np.abs(q))
    rc = np.hypot(x, q - 1.6)
    d = np.minimum(d, np.where(q > 1.6, np.abs(rc - 6.75), np.abs(np.abs(x) - 6.75)))     # tres puntos
    d = np.minimum(d, np.where(q < 5.8, np.abs(np.abs(x) - 2.45), 9))                     # zona
    d = np.minimum(d, np.where(np.abs(x) < 2.45, np.abs(q - 5.8), 9))
    d = np.minimum(d, np.abs(np.hypot(x, q - 5.8) - 1.8))
    return np.clip((w - d) / np.maximum(px, .004) + .5, 0, 1)


def cancha(W, H, c):
    """Una imagen de la cancha vista por una cámara. Devuelve (gris uint8, cobertura uint8): fuera de la cobertura es vacío.
    c: "de" [x, y, z] posición en metros (y = altura), "mira" [x, y, z], "fov" grados del lado corto, "gira" grados,
    "forma": "plano" (se corta en las bandas), "disco" (radio "radio" alrededor de "centro") o
    "rampa" (desde "sube_en" el piso se curva hacia arriba con radio "curva" y la cancha se vuelve pared)."""
    def hacer():
        e = max(W, H) / 1920.0
        o = np.array(c["de"], np.float32)
        f = np.array(c["mira"], np.float32) - o
        f /= np.linalg.norm(f)
        up = np.array([0, 1, 0], np.float32) if abs(f[1]) < .98 else np.array([0, 0, 1], np.float32)
        r = np.cross(up, f); r /= np.linalg.norm(r)
        u = np.cross(f, r)
        g = np.radians(c.get("gira", 0))
        r, u = r * np.cos(g) + u * np.sin(g), u * np.cos(g) - r * np.sin(g)
        k = np.tan(np.radians(c.get("fov", 50)) / 2) / (min(W, H) / 2)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a, b = (xx - W / 2) * k, (H / 2 - yy) * k
        dx, dy, dz = [f[j] + a * r[j] + b * u[j] for j in range(3)]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(dy < -1e-4, -o[1] / dy, np.inf)
            x, z = o[0] + dx * t, o[2] + dz * t
            forma = c.get("forma", "plano")
            nz = np.zeros_like(z)
            if forma == "rampa":
                z1, R = c.get("sube_en", 6.0), c.get("curva", 7.0)
                oy, oz = o[1] - R, o[2] - z1
                A, B, C = dy * dy + dz * dz, oy * dy + oz * dz, oy * oy + oz * oz - R * R
                D = B * B - A * C
                t2 = np.where(D > 0, (-B + np.sqrt(np.maximum(D, 0))) / A, np.inf)
                py, pz = oy + dy * t2, oz + dz * t2
                ang = np.arctan2(pz, -py)                              # 0 = piso, pi/2 = pared, pi = techo
                en = (z > z1) | ~np.isfinite(t)
                ok = en & (t2 > 0) & np.isfinite(t2) & (ang > 0) & (ang < c.get("hasta", 2.6))
                x = np.where(en, o[0] + dx * t2, x)
                z = np.where(en, z1 + R * ang, z)
                t = np.where(en, np.where(ok, t2, np.inf), t)
                nz = np.where(en, ang, 0)
            m = np.isfinite(t) & (t > 0)
            t = np.where(m, t, 1e4)
        x, z = np.where(m, x, 1e4).astype(np.float32), np.where(m, z, 1e4).astype(np.float32)
        inc = np.maximum(np.abs(dy), .05)
        px = (t * k / np.sqrt(inc)).astype(np.float32)                  # metros por pixel
        if forma == "disco":
            cx, cz = c.get("centro", [0, 0])
            cob = np.clip((c.get("radio", 9.0) - np.hypot(x - cx, z - cz)) / np.maximum(px, .004) + .5, 0, 1)
        else:
            lim = c.get("ancho", 8.6)
            cob = np.clip((lim - np.abs(x - c.get("eje", 0))) / np.maximum(px, .004) + .5, 0, 1)
            if c.get("largo"):
                cob *= np.clip((c["largo"] - np.abs(z)) / np.maximum(px, .004) + .5, 0, 1)
        cob = np.where(m, cob, 0).astype(np.float32)
        G = _grano()
        u_, v_ = np.mod(x * 800, 1024).astype(np.float32), np.mod(z * 800, 1024).astype(np.float32)
        G1 = _guarda("grano1", lambda: np.pad(G, ((0, 2), (0, 2)), mode="wrap"))         # sin costura al repetir
        G2 = _guarda("grano2", lambda: np.pad(cv2.GaussianBlur(np.tile(G, (3, 3)), (0, 0), 5)[1024:2048, 1024:2048], ((0, 2), (0, 2)), mode="wrap"))
        fino = cv2.remap(G1, u_, v_, cv2.INTER_LINEAR)
        lejos = np.clip(px / .0035, 0, 1)                                # a lo lejos el grano se promedia
        gr = fino * (1 - lejos) + .175 * lejos
        zurdo = cv2.remap(G2, np.mod(x * 170, 1024).astype(np.float32), np.mod(z * 170, 1024).astype(np.float32), cv2.INTER_LINEAR)
        gr = gr + (zurdo - .19) * .30
        brillo = .30 * np.exp(-((t - c.get("luz_en", 9.0)) / c.get("luz_an", 5.0)) ** 2) * np.clip(1 - inc * 1.2, 0, 1)
        gr = np.clip(gr * c.get("piso", .62) * (1 + 2.2 * brillo) + brillo * .22, 0, 1) * (1 - .35 * np.clip(nz / 1.6, 0, 1))
        li = _lineas(x, z, px)
        gasto = np.clip((fino - .035) / .05, 0, 1) * (1 - lejos) + lejos   # la pintura no entra en los huecos
        li = li * (.35 + .65 * gasto)
        gr = gr * (1 - li) + li * np.clip(.80 + .35 * (fino - .17), 0, .95)
        gr = gr * 255
        return np.clip(gr, 0, 255).astype(np.uint8), (cob * 255).astype(np.uint8)
    return _guarda(("cancha", W, H, repr(c)), hacer, 24)


def _fondo(R, spec):
    """BGR del fondo: "blanco", "negro" o {"cancha": {...}, "vacio": "blanco" | "negro"}, "estudio"."""
    if isinstance(spec, dict):
        g, m = cancha(R.W, R.H, spec["cancha"])
        v = np.full_like(g, BLANCO if spec.get("vacio", "blanco") == "blanco" else NEGRO)
        y = cv2.add(cv2.multiply(v, cv2.bitwise_not(m), scale=1 / 255), cv2.multiply(g, m, scale=1 / 255))
        return cv2.merge([y, y, y])
    if spec == "estudio":                                                # pared casi negra con una caída de luz: el retrato no flota
        def pared():
            yy, xx = np.mgrid[0:R.H, 0:R.W].astype(np.float32)
            e = min(R.W, R.H)
            d = np.hypot((xx - .34 * R.W) / e, (yy - .30 * R.H) / e)
            r = cv2.GaussianBlur(cv2.resize(np.random.default_rng(3).random((14, 24)).astype(np.float32), (R.W, R.H), interpolation=cv2.INTER_CUBIC), (0, 0), e / 60)
            v = NEGRO + 40 * np.clip(1.05 - d, 0, 1) ** 1.6 * (.6 + .8 * r)
            return cv2.merge([v, v, v]).astype(np.uint8)
        return _guarda(("pared", R.W, R.H), pared)
    return np.full((R.H, R.W, 3), BLANCO if spec == "blanco" else NEGRO, np.uint8)


def mo_cancha(R, s, i, k):
    """Un golpe de cancha: el primer cuadro nítido y los demás con empuje radial (así se siente rápido sin destello)."""
    f = _fondo(R, {"cancha": s["cancha"], "vacio": s.get("vacio", "blanco")})
    z = s.get("empuje", .42)
    p = i / max(s["dur"] - 1, 1)
    if i:
        cx, cy = s.get("centro", [.5, .5])
        e = 1 + z * p
        M = np.float32([[e, 0, (1 - e) * R.W * cx], [0, e, (1 - e) * R.H * cy]])
        f = cv2.warpAffine(f, M, (R.W, R.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = PE.zoom_blur(f, s.get("borroso", .16) * min(1, .5 + p), 7, cx, cy)
    r = s.get("raya")                                                   # filo rojo de orilla de rollo
    if r is not None and i in s.get("raya_en", (1, 2)):
        x = int(r * R.W)
        w = max(2, int(min(R.W, R.H) * .0032))
        tira = f[:, x:x + w]
        tira[:] = _bgr(ROJO)
        halo = max(6, w * 7)
        x0, x1 = max(0, x - halo), min(R.W, x + halo)
        h = np.exp(-((np.arange(x0, x1) - x) / (halo * .4)) ** 2)[None, :, None] * _bgr(ROJO) * .35
        f[:, x0:x1] = np.clip(f[:, x0:x1] + h, 0, 255).astype(np.uint8)
    return f


# ------------------------------------------------------------------ persona y balón
def _tono(g, n):
    """Piel negra y brillante: contraste local grande y curva dura. n = [negro, blanco, gamma, relieve]."""
    a = max(g.shape) / 1920.0
    base = cv2.GaussianBlur(g, (0, 0), 22 * a)
    x = cv2.addWeighted(g, 1 + n[3], base, -n[3], 0)
    u = np.clip((np.arange(256) / 255.0 - n[0]) / (n[1] - n[0]), 0, 1) ** n[2]
    return cv2.LUT(x, (255 * u * u * (3 - 2 * u)).astype(np.uint8))


def _rampa(c, brillo=1.0):
    """Negro -> color -> brillo casi blanco: el objeto conserva costuras y volumen."""
    c = _bgr(c)
    u = np.arange(256) / 255.0
    P = [c * .05, c * .55, c, np.minimum(c * 1.05 + [30, 60, 25], 255), np.array([215, 222, 255.])]
    return np.stack([np.interp(u, [0, .22, .52, .82, 1], [p[j] * brillo for p in P]) for j in range(3)], 1).clip(0, 255).astype(np.uint8).reshape(256, 1, 3)


def _toma(R, s, i):
    """Segundo de la fuente: "trozos" [[segundo, cuadros, velocidad], ...] (saltos dentro del plano) o in + speed."""
    T = s.get("trozos")
    if T:
        n = i
        for q in T:
            if n < q[1] or q is T[-1]:
                return q[0] + n * (q[2] if len(q) > 2 else 1.0) / R.fps
            n -= q[1]
    v = s.get("vel")
    if v:
        return s.get("in", 0) + float(np.sum(np.interp(np.arange(i) + .5, [k[0] for k in v], [k[1] for k in v]))) / R.fps
    return s.get("in", 0) + i * s.get("speed", 1.0) / R.fps


def _capas(R, s, i):
    """(gris del clip ya colocado, mate persona, mate balón, color del clip colocado, matriz)."""
    t = _toma(R, s, i)
    f, m = R.source(s["src"]).frame(t), R.source(s["mate"]).frame(t)[..., 0]
    h, w = f.shape[:2]
    mh, mw = m.shape[0] // 2, m.shape[1]
    W, H = R.W, R.H
    p = i / max(s["dur"] - 1, 1)
    a0, a1 = s.get("alto", [1.0, 1.0])
    k = H * (a0 + (a1 - a0) * p) / h                                    # alto del clip en fracción del cuadro
    fx, fy = s.get("foco", [.5, .5])
    ex, ey = s.get("en", [.5, .5])
    dx = _val(s.get("mueve_x"), i) * W
    M = np.float32([[k, 0, ex * W + dx - k * fx * w], [0, k, ey * H - k * fy * h]])
    if s.get("espejo"):
        M = np.float32([[-k, 0, ex * W + dx + k * fx * w], [0, k, ey * H - k * fy * h]])
    c = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    K = M @ np.float32([[w / mw, 0, 0], [0, h / mh, 0], [0, 0, 1]])
    per, bal = [cv2.warpAffine(q, K, (W, H), flags=cv2.INTER_LINEAR) for q in (m[:mh], m[mh:2 * mh])]
    return c, per, bal, M


def _solo_balon(c, bal, letras=None, disco=None):
    """Quita del círculo los dedos que lo tapan: el balón es más saturado que la piel."""
    x, y, w, h = cv2.boundingRect((bal > 8).astype(np.uint8))
    if w < 3:
        return bal, None
    roi = cv2.GaussianBlur(c[y:y + h, x:x + w], (0, 0), max(.8, w * .012))
    hh, ss, vv = cv2.split(cv2.cvtColor(roi, cv2.COLOR_BGR2HSV))
    q = cv2.LUT(ss, np.clip((np.arange(256) - 96) * 8, 0, 255).astype(np.uint8))
    q = cv2.max(q, cv2.LUT(vv, np.clip((34 - np.arange(256)) * 12, 0, 255).astype(np.uint8)))      # la sombra del balón también es balón
    if letras:                                                            # [x0, y0, x1, y1] del balón: ahí lo negro es tinta impresa, no dedos
        cx, cy, r = disco
        a, u = [int(np.clip(cx - r + 2 * r * v - x, 0, w)) for v in (letras[0], letras[2])]
        b, v = [int(np.clip(cy - r + 2 * r * v - y, 0, h)) for v in (letras[1], letras[3])]
        if u > a and v > b:
            q[b:v, a:u] = cv2.max(q[b:v, a:u], cv2.LUT(vv[b:v, a:u], np.clip((95 - np.arange(256)) * 12, 0, 255).astype(np.uint8)))
    e = max(3, int(w * .10) | 1)
    q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e)))
    q = cv2.GaussianBlur(q, (0, 0), max(.8, w * .008))
    out = np.zeros_like(bal)
    out[y:y + h, x:x + w] = cv2.multiply(bal[y:y + h, x:x + w], q, scale=1 / 255)
    return out, (x, y, w, h)


def _disco(R, s, i, M, x, y):
    """Centro y radio del balón dentro de su recorte, aunque el cuadro lo corte."""
    m = R.source(s["mate"]).frame(_toma(R, s, i))[..., 0]
    q = m[m.shape[0] // 2:]
    c = max(cv2.findContours((q > 120).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    (cx, cy), r = cv2.minEnclosingCircle(c)
    e = R.source(s["src"]).frame(_toma(R, s, i)).shape[1] / m.shape[1]
    return M[0, 0] * cx * e + M[0, 2] - x, M[1, 1] * cy * e + M[1, 2] - y, M[1, 1] * r * e


def _costuras(gb, p5, p95, giro, disco):
    """Devuelve volumen, poro y costuras al balón que se alisó: luz de arriba a la izquierda y tres curvas sobre la esfera."""
    h, w = gb.shape
    cx, cy, r = disco
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = (xx - cx) / r, (yy - cy) / r
    Z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1))
    luz = np.clip(-.45 * X - .62 * Y + .64 * Z, 0, 1)
    g, v = np.radians(giro), np.radians(24)
    A, B = X * np.cos(g) + Y * np.sin(g), -X * np.sin(g) + Y * np.cos(g)
    B, C = B * np.cos(v) + Z * np.sin(v), -B * np.sin(v) + Z * np.cos(v)
    k = 2.2 / r
    c = np.ones_like(X)
    for d in (np.abs(A), np.abs(B), np.abs(np.hypot(A - 1.02, B * .62) - .62), np.abs(np.hypot(A + 1.02, B * .62) - .62)):
        c = np.minimum(c, np.clip((d - .020) / (.016 + k), .12, 1))
    cv2.setRNGSeed(4)
    n = cv2.GaussianBlur(cv2.randn(np.zeros((h, w), np.float32), 0, 1), (0, 0), max(.8, r * .012))
    e = p5 + (p95 - p5) * np.clip((.10 + .98 * luz ** 1.25) * (1 + .22 * n), 0, 1.15)
    return np.clip((.72 * e + .28 * gb) * c, 0, 255).astype(np.uint8)


def _recuadro(f, caja, col, inv=False, aire=.34, grosor=None):
    """Recuadro fino sobre el objeto; `inv` lo rellena en rojo con el objeto en su complementario (2 o 3 cuadros)."""
    if caja is None:
        return
    x, y, w, h = caja
    H, W = f.shape[:2]
    e = int(max(w, h) * aire)
    l = max(w, h) + 2 * e
    cx, cy = x + w // 2, y + h // 2
    x0, y0, x1, y1 = cx - l // 2, cy - l // 2, cx + l // 2, cy + l // 2
    a, b, c, d = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if inv and c > a and d > b:
        g = cv2.cvtColor(f[b:d, a:c], cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32) / 255
        f[b:d, a:c] = (np.array([222, 226, 40.]) * (1 - g) + np.array([24, 20, 236.]) * g).astype(np.uint8)
    gr = grosor or max(1, int(round(min(W, H) / 640)))
    cv2.rectangle(f, (x0, y0), (x1, y1), tuple(int(v) for v in _bgr(col)), gr, cv2.LINE_AA)


def mo_figura(R, s, i, k):
    """Persona entera y su balón, fuera del lugar donde se filmó.
    fondo · alto/foco/en (escala y lugar) · trozos/in/speed/vel · niveles · rojo [[cuadro, 0..1]] (el balón se enciende) ·
    persona [[cuadro, 0..1]] (0 = solo se ve el balón) · tinta [[cuadro, 0..1]] (el cuerpo entero en rojo) · apaga [[y0, y1, tope]] (tapa logotipos claros) · funde [[x, y, a, b]] (borra un letrero de la ropa) · recuadro [de, hasta] · recuadro_inv [de, hasta] ·
    halo · luz [x, y, radio] (deja caer a negro lo que queda lejos) · "fondo": "toma" usa el lugar real, oscuro y con barrido."""
    c, per, bal, M = _capas(R, s, i)
    n = s.get("niveles", [.12, .68, 1.32, .9])
    g = _tono(cv2.transform(c, np.float32([s.get("pesos", [.15, .40, .45])])), n)
    for y0, y1, tope, *xs in s.get("apaga", []):                         # zona de la toma donde nada brilla (un logotipo en la ropa)
        h, w = R.source(s["src"]).frame(_toma(R, s, i)).shape[:2]
        x0, x1 = (xs[0], xs[1]) if xs else (0, 1)
        X = sorted(M[0, 0] * x * w + M[0, 2] for x in (x0, x1))
        a, b, x0, x1 = [int(np.clip(q, 0, m)) for q, m in ((M[1, 1] * y0 * h + M[1, 2], R.H), (M[1, 1] * y1 * h + M[1, 2], R.H), (X[0], R.W), (X[1], R.W))]
        if b > a and x1 > x0:
            g[a:b, x0:x1] = cv2.min(g[a:b, x0:x1], int(tope))
    for x, y, a, b in s.get("funde", []):                                # letrero sobre la ropa: se funde con la tela
        h, w = c.shape[:2]
        fh, fw = R.source(s["src"]).frame(_toma(R, s, i)).shape[:2]
        X, Y = M[0, 0] * x * fw + M[0, 2], M[1, 1] * y * fh + M[1, 2]
        a, b = abs(M[0, 0]) * a * fw, M[1, 1] * b * fh
        x0, x1, y0, y1 = max(0, int(X - 2 * a)), min(w, int(X + 2 * a)), max(0, int(Y - 2 * b)), min(h, int(Y + 2 * b))
        if x1 - x0 > 4 and y1 - y0 > 4:
            m = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.ellipse(m, (int(X) - x0, int(Y) - y0), (int(a), int(b)), 0, 0, 360, 255, -1)
            m = cv2.GaussianBlur(m, (0, 0), max(1, b * .3))
            q = g[y0:y1, x0:x1]
            g[y0:y1, x0:x1] = PE.mezcla(cv2.merge([q, q, q]), cv2.merge([cv2.GaussianBlur(q, (0, 0), b * .8)] * 3), m)[..., 0]
    if s.get("luz"):
        lx, ly, lr = s["luz"]
        def cae():
            yy, xx = np.mgrid[0:R.H, 0:R.W].astype(np.float32)
            d = np.hypot(xx - lx * R.W, yy - ly * R.H) / (lr * min(R.W, R.H))
            return (255 * np.clip(1.25 - d, .03, 1)).astype(np.uint8)
        g = cv2.multiply(g, _guarda(("luz", R.W, R.H, lx, ly, lr), cae), scale=1 / 255)
    persona = _val(s.get("persona"), i, 1.0)
    rojo = _val(s.get("rojo"), i, 0.0)
    tinta = _val(s.get("tinta"), i, 0.0)
    sob, caja = _solo_balon(c, bal, s.get("letras"), _disco(R, s, i, M, 0, 0) if s.get("letras") and (bal > 8).any() else None)
    todo = cv2.max(per, cv2.erode(bal, np.ones((5, 5), np.uint8)))          # el balón nunca queda mordido por el mate del cuerpo
    fig = cv2.merge([g, g, g])
    if tinta > 0:
        lum = np.arange(256) / 255.0
        T = np.clip(_bgr(ROJO)[None] * (1 - .92 * np.clip((lum - .25) / .5, 0, 1)[:, None]), 0, 255).astype(np.uint8).reshape(256, 1, 3)
        fig = cv2.addWeighted(cv2.LUT(fig, T), tinta, fig, 1 - tinta, 0)
    if caja and (rojo > 0 or s.get("liso")):
        x, y, w, h = caja
        gb = cv2.transform(c[y:y + h, x:x + w], np.float32([[.05, .25, .70]]))
        p5, p95 = np.percentile(gb[bal[y:y + h, x:x + w] > 128], [4, 96]) if (bal[y:y + h, x:x + w] > 128).any() else (0, 255)
        if s.get("liso"):                                                # borra letreros impresos en el objeto (fracción de su ancho)
            e = int(w * s["liso"]) | 1
            gb = cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(gb, cv2.MORPH_CLOSE, np.ones((e, e), np.uint8)), cv2.MORPH_OPEN, np.ones((e, e), np.uint8)), (0, 0), w * .02)
            gb = _costuras(gb, p5, p95, s.get("giro_balon", 18) + i * s.get("rueda", .8), _disco(R, s, i, M, x, y))
        gb = cv2.LUT(gb, (np.clip((np.arange(256) - p5) / max(p95 - p5, 12) * .73 + .165, 0, 1) ** .8 * 255).astype(np.uint8))
        a = sob[y:y + h, x:x + w]
        if s.get("liso") and rojo < 1:                                   # todavía sin color, pero ya sin letreros
            n_ = cv2.LUT(gb, (np.arange(256) * .52).astype(np.uint8))
            fig[y:y + h, x:x + w] = PE.mezcla(fig[y:y + h, x:x + w], cv2.merge([n_, n_, n_]), cv2.convertScaleAbs(a, alpha=1 - tinta))
        rb = cv2.LUT(cv2.merge([gb, gb, gb]), _rampa(s.get("color", ROJO)))
        fig[y:y + h, x:x + w] = PE.mezcla(fig[y:y + h, x:x + w], rb, cv2.convertScaleAbs(a, alpha=rojo))
    spec = s.get("fondo", "blanco")
    if spec == "toma":                                                   # el lugar real, casi negro y corrido
        b = cv2.LUT(g, np.clip(np.arange(256) * s.get("lugar", .34), 0, 255).astype(np.uint8))
        f = PE.zoom_blur(cv2.merge([b, b, b]), s.get("barrido", .22), 9, *s.get("en", [.5, .5]))
    else:
        f = _fondo(R, spec).copy()
    if s.get("sombra"):                                                  # contacto con el piso: elipse corta bajo los pies
        sx, sy, sw = s["sombra"]
        o = np.zeros((R.H // 4, R.W // 4), np.uint8)
        cv2.ellipse(o, (int(sx * R.W / 4), int(sy * R.H / 4)), (int(sw * R.W / 4), int(sw * R.W / 26)), 0, 0, 360, 150, -1)
        o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 9 * min(R.W, R.H) / 1080), (R.W, R.H))
        f = PE.mezcla(f, np.zeros_like(f), o)
    a = cv2.convertScaleAbs(todo, alpha=persona)
    if persona < 1:
        a = cv2.max(a, sob)
    if spec in ("negro", "estudio") or isinstance(spec, dict) and spec.get("vacio") == "negro":
        a = cv2.erode(a, np.ones((3, 3), np.uint8))                       # sin filo claro del lugar original
    f = PE.mezcla(f, fig, a)
    if s.get("halo") and rojo > 0 and caja:                               # el objeto alumbra
        q = cv2.resize(sob, (R.W // 8, R.H // 8), interpolation=cv2.INTER_AREA)
        r = max(caja[2], caja[3]) / 8
        q = cv2.addWeighted(cv2.GaussianBlur(q, (0, 0), max(1, r * .16)), .6, cv2.GaussianBlur(q, (0, 0), max(2, r * .55)), .8, 0)
        q = cv2.resize(q, (R.W, R.H))
        col = _bgr(ROJO) / 255 * s["halo"] * rojo
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(q, alpha=float(v)) for v in col]))
    rec, inv = s.get("recuadro"), s.get("recuadro_inv")
    if rec and rec[0] <= i < rec[1] or inv and inv[0] <= i < inv[1]:
        _recuadro(f, caja, ROJO, bool(inv and inv[0] <= i < inv[1]))
    if s.get("tiembla"):
        a = s["tiembla"] * min(R.W, R.H) / 1080
        f = cv2.warpAffine(f, np.float32([[1, 0, a * np.sin(i * 2.3)], [0, 1, a * np.sin(i * 3.1 + 1)]]), (R.W, R.H), borderMode=cv2.BORDER_REPLICATE)
    e = s.get("estira", 0)                                                # los últimos n cuadros la imagen se corre de lado
    if e and i >= s["dur"] - e:
        q = (i - (s["dur"] - e) + 1) / e
        x0 = int(R.W * (1 - s.get("estira_hasta", .55) * PE.EASE["out"](q)))
        f[:, x0:] = f[:, x0:x0 + 1]
    return f


def mo_puntos(R, s, i, k):
    """La figura se arma con polvo (o se deshace con "sale": true). Fondo "blanco" (gris nublado) o "negro"."""
    p = (i + 1) / s["dur"]
    p = 1 - p if s.get("sale") else p
    q = dict(s, dur=1)
    c, per, bal, M = _capas(R, q, 0)
    W, H = R.W, R.H
    e = min(W, H) / 1080
    neg = s.get("fondo", "blanco") == "negro"

    def puntos():
        rng = np.random.default_rng(PE.hash_estable(s["src"]) % 2 ** 31)
        paso = s.get("paso", 3.3) * e
        yy, xx = np.mgrid[0:int(H / paso), 0:int(W / paso)]
        x, y = (xx.ravel() + rng.random(xx.size)) * paso, (yy.ravel() + rng.random(xx.size)) * paso
        xi, yi = np.clip(x.astype(int), 0, W - 1), np.clip(y.astype(int), 0, H - 1)
        ok = np.maximum(per, bal)[yi, xi] > 120
        x, y, xi, yi = x[ok], y[ok], xi[ok], yi[ok]
        g = _tono(cv2.transform(c, np.float32([[.15, .40, .45]])), s.get("niveles", [.12, .68, 1.32, .9]))
        n = x.size
        # tres remolinos grandes: el polvo no va en línea recta
        a = rng.normal(0, 1, (n, 2)) * [.20 * W, .13 * H]
        fase = x / W * 5 + rng.random(n) * .8
        a[:, 0] += .24 * W * np.sin(fase * 1.3) + .1 * W
        a[:, 1] += (.55 * H - y) * .78 + .07 * H * np.sin(fase * 2.1)
        return x, y, g[yi, xi], bal[yi, xi] > 120, a, rng.random(n), rng.random(n)
    x, y, g, esb, a, d, az = _guarda(("pts", W, H, s["src"], s.get("in"), repr(s.get("en")), repr(s.get("alto"))), puntos)
    u = np.clip(p * 1.5 - d * .5, 0, 1)
    u = 1 - (1 - u) ** 2.4
    px, py = x + a[:, 0] * (1 - u), y + a[:, 1] * (1 - u)
    if neg:
        f = np.full((H, W, 3), NEGRO, np.uint8)
    else:
        def nube():
            r = np.random.default_rng(5).random((9, 16)).astype(np.float32)
            r = cv2.GaussianBlur(cv2.resize(r, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 60 * e)
            y_ = np.linspace(0, 1, H, dtype=np.float32)[:, None]
            v = 238 - 46 * np.clip(y_ * 1.3 - .3, 0, 1) - 40 * np.abs(r - .5)
            return cv2.merge([np.clip(v + 5, 0, 255), v, v]).astype(np.uint8)
        f = _guarda(("nube", W, H), nube).copy()
    rj = s.get("rojo", 0.0) * np.clip(u * 1.3 - .2, 0, 1)
    base = (np.full(x.size, 232.0) if neg else np.full(x.size, 26.0))[:, None].repeat(3, 1)
    base = base * (.55 + .45 * az[:, None]) if neg else base + 60 * az[:, None] * (1 - u[:, None])
    fin = _bgr(ROJO)[None] * (1 - .8 * (g[:, None] / 255.0))
    col = (base * (1 - rj[:, None]) + fin * rj[:, None]).clip(0, 255).astype(np.uint8)
    t = np.where(az > .985, 4, np.where(az > .9, 2, 1)) if u.mean() < .8 else np.full(x.size, 1.6)
    t = np.maximum(1, (t * 1.5 * e).round().astype(int))
    ix, iy = px.astype(int), py.astype(int)
    for r in np.unique(t):
        q = t == r
        if r >= 5:
            for X, Y, C in zip(ix[q], iy[q], col[q]):
                cv2.circle(f, (int(X), int(Y)), int(r * .8), tuple(int(v) for v in C), -1, cv2.LINE_AA)
            continue
        for oy in range(r + 1):
            for ox in range(r + 1):
                X, Y = ix[q] + ox, iy[q] + oy
                ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
                f[Y[ok], X[ok]] = col[q][ok]
    return f


def mo_cuero(R, s, i, k):
    """Macro del balón dibujado con relieve: poros, costura y luz rasante. "rojo" 0..1; "giro" mueve la luz; "costura" [x, ángulo]."""
    W, H = R.W, R.H
    e = min(W, H) / 1080

    def relieve():
        rng = np.random.default_rng(23 + int(s.get("semilla", 0)))
        paso = s.get("poro", 46) * e
        yy, xx = np.mgrid[0:int(H / paso) + 3, 0:int(W / paso) + 3]
        x = (xx + (yy % 2) * .5 + rng.uniform(-.22, .22, xx.shape) - .5) * paso
        y = (yy + rng.uniform(-.22, .22, xx.shape) - .5) * paso
        m = np.full((H, W), 255, np.uint8)
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        m[y[ok].astype(int), x[ok].astype(int)] = 0
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / paso
        domo = np.clip(1 - (d / .56) ** 2.4, 0, 1)
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        cx, an = s.get("costura", [.62, 14])
        q = (X - cx * W) * np.cos(np.radians(an)) + (Y - H / 2) * np.sin(np.radians(an)) + ((Y - H / 2) / H) ** 2 * 190 * e
        ca = np.abs(q) / (62 * e)
        hondo = 1 / (1 + np.exp((1 - ca) * 9))                            # 0 dentro de la costura
        h = domo * hondo * .42 * paso * .5 - (1 - hondo) * 34 * e
        h += -((X - W * .45) ** 2 + (Y - H * .5) ** 2) / (2 * 2100 * e)    # el balón es redondo
        n = cv2.randn(np.zeros((H, W), np.float32), 0, 1)
        h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.6 * e) + cv2.GaussianBlur(n, (0, 0), 1.4 * e) * .5 * e
        return cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=.125), hondo.astype(np.float32), q
    cv2.setRNGSeed(9)
    gx, gy, hondo, q = _guarda(("cuero", W, H, s.get("semilla", 0), repr(s.get("costura")), s.get("poro")), relieve)
    p = i / max(s["dur"] - 1, 1)
    ang = np.radians(s.get("luz", 205) + s.get("giro", 26) * p)
    N = 1 / np.sqrt(gx * gx + gy * gy + 1)
    L = np.array([np.cos(ang) * .86, np.sin(ang) * .86, .50])
    dif = np.clip((-gx * L[0] - gy * L[1] + L[2]) * N, 0, 1)
    hv = L + [0, 0, 1]; hv = hv / np.linalg.norm(hv)
    esp = np.clip((-gx * hv[0] - gy * hv[1] + hv[2]) * N, 0, 1) ** 38
    g = dif ** 1.35 * (.16 + .50 * hondo) + esp * .75 * (.25 + .75 * hondo)
    g = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    a = 1.04 + s.get("empuje", .08) * p
    g = cv2.warpAffine(g, np.float32([[a, 0, (1 - a) * W / 2], [0, a, (1 - a) * H / 2]]), (W, H), flags=cv2.INTER_LINEAR)
    b = cv2.GaussianBlur(g, (0, 0), 9 * e)                                 # poca profundidad de campo
    foco = _guarda(("foco", W, H), lambda: (255 * np.clip((np.abs(np.mgrid[0:H, 0:W][1] / W - .52) - .16) / .3, 0, 1)).astype(np.uint8))
    g = PE.mezcla(cv2.merge([g, g, g]), cv2.merge([b, b, b]), foco)
    rj = s.get("rojo", 0.0)
    if rj:
        g = cv2.addWeighted(cv2.LUT(g, _rampa(ROJO)), rj, g, 1 - rj, 0)
    return g


def mo_cenital(R, s, i, k):
    """Toma aérea fija: se queda con las personas y sus sombras, en negro puro, sobre la cancha dibujada. Balón rojo con recuadro."""
    t = _toma(R, s, i)
    S = R.source(s["src"])
    h, w = S.frame(t).shape[:2]
    ref = _guarda(("placa", s["placa"], h), lambda: cv2.resize(cv2.cvtColor(R.source(s["placa"]).frame(.1), cv2.COLOR_BGR2GRAY), (w, h)))   # el mismo piso, vacío
    f = S.frame(t)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    q = cv2.divide(g, cv2.GaussianBlur(ref, (0, 0), w / 640), scale=200)
    q = cv2.LUT(q, (255 * np.clip((np.arange(256) - 58) / 50.0, 0, 1)).astype(np.uint8))     # 0 = sombra o persona
    q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))                       # sin motas del concreto
    p = i / max(s["dur"] - 1, 1)
    a0, a1 = s.get("alto", [1.6, 1.7])
    fx, fy = s.get("foco", [.6, .5]); ex, ey = s.get("en", [.5, .5])
    kk = R.H * (a0 + (a1 - a0) * p) / h
    ang = np.radians(s.get("gira", 0) + s.get("gira_mas", 0) * p)
    ca, sa = np.cos(ang) * kk, np.sin(ang) * kk
    M = np.float32([[ca, -sa, ex * R.W - ca * fx * w + sa * fy * h], [sa, ca, ey * R.H - sa * fx * w - ca * fy * h]])
    q = cv2.warpAffine(q, M, (R.W, R.H), flags=cv2.INTER_CUBIC, borderValue=255)
    fondo = _fondo(R, s["fondo"])
    z = 1 + s.get("empuje", .05) * p
    fondo = cv2.warpAffine(fondo, np.float32([[z, 0, (1 - z) * ex * R.W], [0, z, (1 - z) * ey * R.H]]), (R.W, R.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out = cv2.multiply(fondo, cv2.merge([q, q, q]), scale=1 / 255)
    B = s.get("balon")                                                     # [[segundo, x, y, r], ...] en fracción de la toma
    if B and B[0][0] <= t <= B[-1][0]:
        ts = [b[0] for b in B]
        x, y, r = [float(np.interp(t, ts, [b[j] for b in B])) for j in (1, 2, 3)]
        X = M @ np.float32([x * w, y * h, 1])
        r = r * w * kk
        cv2.circle(out, (int(X[0] * 16), int(X[1] * 16)), int(r * 16), tuple(int(v) for v in _bgr(ROJO)), -1, cv2.LINE_AA, 4)
        rec = s.get("recuadro")
        if rec and rec[0] <= i < rec[1]:
            _recuadro(out, (int(X[0] - r), int(X[1] - r), int(2 * r), int(2 * r)), ROJO, aire=1.3)
    return out


SHOTS = {"mo_figura": mo_figura, "mo_cancha": mo_cancha, "mo_puntos": mo_puntos, "mo_cuero": mo_cuero, "mo_cenital": mo_cenital}
GFX = {}
TRANS = {}
POST = {}
