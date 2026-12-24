"""tg_transiciones: transiciones generales por código, sacadas del desarrollo completo de 9 reels de referencia.

Todas son transiciones de ENTRADA de un plano («tin» del plano que llega): reciben el plano anterior (A) y el nuevo (B),
no necesitan material y funcionan igual en 16:9, 9:16 y 1:1 (todo se mide en fracción del lado corto).

    {"src": "b.mp4", "dur": 60, "tin": {"type": "tg_iris", "frames": 5, "color": "#f2c230"}}

  tg_iris       color plano que tapa A y un agujero circular que crece y deja ver B                 (3–6 cuadros)
  tg_fuga       fuga de luz de color que cruza y quema; el corte queda escondido en el pico          (10–12)
  tg_quemado    A se satura a crema, B cae desde el quemado; opcional golpe negativo de 2 cuadros    (6–8)
  tg_rasgado    A se abre en grietas dentadas, como papel, y deja ver B debajo                       (12–24)
  tg_mancha     mancha de borde irregular (espuma, pintura) que invade el cuadro con B dentro        (14–30)
  tg_garabatos  rayones blancos a mano que invaden el cuadro y se llevan el corte                    (8–10)
  tg_persiana   alterna A en umbral / rayado vertical / blanco cada 2–3 cuadros y suelta en B        (8–16)
  tg_radial     golpe de trazos radiales con el centro quemado                                       (6–10)
  tg_tapa       una forma oscura crece hacia cámara hasta cubrir; al cubrir ya está B                (8–14)
  tg_temblor    reencuadre, espejo y escala cada 2 cuadros sobre B (o sobre A la primera mitad)      (8–30)

Duraciones medidas en las referencias (entre paréntesis): respétalas; más largas dejan de ser un corte.
Aviso: tg_persiana y tg_temblor parpadean rápido; úsalas una sola vez por pieza.
"""
import math
import numpy as np, cv2

PE = globals().get("PE")
_c = {}


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _col(h, d="#ffffff"):
    return np.array(PE.hex2bgr(h or d), np.float32)


def _ruido(W, H, esc, seed):
    """Ruido suave 0..1 (cuarto de tamaño, ampliado)."""
    key = ("n", W, H, round(esc, 1), seed)
    if key not in _c:
        if len(_c) > 40:
            _c.clear()
        r = _rng("tg", seed)
        gw, gh = max(2, int(W / esc) + 2), max(2, int(H / esc) + 2)
        a = cv2.resize(r.rand(gh, gw).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        b = cv2.resize(r.rand(gh * 3, gw * 3).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        d = cv2.resize(r.rand(gh * 9, gw * 9).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
        n = .6 * a + .28 * b + .12 * d
        n = (n - n.min()) / (n.max() - n.min() + 1e-6)
        _c[key] = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return _c[key]


def _mix(A, B, m):
    """m: máscara float 0..1 (H, W); 1 = B."""
    m8 = (np.clip(m, 0, 1) * 255).astype(np.uint8)
    m3 = cv2.merge([m8, m8, m8])
    return cv2.add(cv2.multiply(B, m3, scale=1 / 255.0), cv2.multiply(A, 255 - m3, scale=1 / 255.0))


def _t(i, n):
    return (i + 1) / float(n + 1)


# ----------------------------------------------------------------------------- iris de color
def tg_iris(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = _t(i, n)
    col = _col(p.get("color"), "#f2c230")
    cx, cy = p.get("centro", (.5, .5))
    f = np.empty_like(B)
    f[:] = col
    if t < p.get("tapa", .25):                       # primer tramo: el color entra de golpe sobre A
        return f if p.get("seco", True) else cv2.addWeighted(A, 1 - t * 4, f, t * 4, 0)
    q = PE.EASE["out"]((t - p.get("tapa", .25)) / (1 - p.get("tapa", .25)))
    R = int(q * math.hypot(W, H) * .62)
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (int(cx * W), int(cy * H)), R, 255, -1, cv2.LINE_AA)
    return np.where(m[..., None] > 0, B, f)


# ----------------------------------------------------------------------------- fuga de luz
def tg_fuga(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = _t(i, n)
    base = A if t < .5 else B
    col = _col(p.get("color"), "#ff5fa2")
    col2 = _col(p.get("color2"), "#ffd9a0")
    r = _rng("fuga", seed)
    ang = r.uniform(-.5, .5)
    sw, sh = W // 4, H // 4
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    u = (xx / sw - .5) * math.cos(ang) + (yy / sh - .5) * math.sin(ang) + .5
    pos = -0.3 + 1.6 * t                              # la mancha cruza de un lado al otro
    fuerza = math.sin(t * math.pi) ** .7
    g1 = np.exp(-((u - pos) / .28) ** 2)
    g2 = np.exp(-((u - pos + .18) / .12) ** 2)
    n_ = cv2.resize(_ruido(W, H, .5 * min(W, H), seed), (sw, sh))
    leak = (g1[..., None] * col + g2[..., None] * col2) * (.55 + .9 * n_[..., None]) * fuerza * p.get("fuerza", 1.0)
    leak = cv2.resize(np.clip(leak, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    inv = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(base), cv2.bitwise_not(leak), scale=1 / 255.0))   # mezcla «aclarar» (pantalla)
    return inv


# ----------------------------------------------------------------------------- quemado a crema + negativo
def tg_quemado(A, B, i, n, p, seed):
    t = _t(i, n)
    crema = _col(p.get("color"), "#fff3d6")
    neg = p.get("negativo", 2)
    if neg and i >= n - neg:                          # golpe final en negativo
        return cv2.bitwise_not(B)
    n2 = n - neg
    tt = (i + 1) / float(n2 + 1)
    if tt < .5:
        k = PE.EASE["in"](tt * 2)
        src = A
    else:
        k = 1 - PE.EASE["out"]((tt - .5) * 2)
        src = B
    f = cv2.convertScaleAbs(src, alpha=1 + 2.6 * k, beta=60 * k)
    lay = np.empty_like(B)
    lay[:] = crema
    return cv2.addWeighted(f, 1 - .75 * k, lay, .75 * k, 0)


# ----------------------------------------------------------------------------- papel rasgado
def _grieta(W, H, seed):
    key = ("gr", W, H, seed)
    if key not in _c:
        r = _rng("rasga", seed)
        n = 3
        d = np.full((H, W), 1e9, np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        for q in range(n):                            # líneas quebradas que cruzan el cuadro
            horiz = r.rand() < .5
            pts, m = [], 14
            base = r.uniform(.25, .75)
            for j in range(m + 1):
                a = j / float(m)
                off = base + r.uniform(-.06, .06) + (a - .5) * r.uniform(-.3, .3)
                pts.append((a * W, off * H) if horiz else (off * W, a * H))
            canvas = np.full((H, W), 255, np.uint8)
            cv2.polylines(canvas, [np.int32(pts)], False, 0, 1)
            d = np.minimum(d, cv2.distanceTransform(canvas, cv2.DIST_L2, 3))
        d = d / (.5 * min(W, H))
        d += (_ruido(W, H, .03 * min(W, H), seed + 5) - .5) * .05      # borde dentado
        _c[key] = d
    return _c[key]


def tg_rasgado(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = PE.EASE["inout"](_t(i, n))
    d = _grieta(W, H, p.get("semilla", seed))
    ancho = t * p.get("abre", 1.1)
    m = (d < ancho).astype(np.float32)
    f = _mix(A, B, m)
    borde = ((d >= ancho) & (d < ancho + .012)).astype(np.uint8) * 255   # canto blanco del papel
    sombra = cv2.GaussianBlur(((d >= ancho) & (d < ancho + .03)).astype(np.float32), (0, 0), .008 * min(W, H))
    f = _mix(f, (f * .45).astype(np.uint8), sombra * m * .0 + sombra * (d < ancho) * .7)
    f[borde > 0] = _col(p.get("papel"), "#f4efe4").astype(np.uint8)
    return f


# ----------------------------------------------------------------------------- mancha orgánica
def tg_mancha(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = PE.EASE["inout"](_t(i, n))
    d = p.get("desde", "abajo")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = {"abajo": 1 - yy / H, "arriba": yy / H, "izq": xx / W, "der": 1 - xx / W}[d]
    campo = g + (_ruido(W, H, .22 * min(W, H), seed) - .5) * .55
    lim = -0.3 + 1.6 * t
    m = (campo < lim).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), .002 * min(W, H) + .5)
    f = _mix(A, B, m)
    if p.get("espuma", True):                         # cresta clara en el frente
        cresta = ((campo >= lim) & (campo < lim + .035)).astype(np.float32)
        cresta = cv2.GaussianBlur(cresta, (0, 0), .004 * min(W, H))
        lay = np.empty_like(B)
        lay[:] = _col(p.get("color"), "#ffffff")
        f = _mix(f, lay, cresta * .9)
    return f


# ----------------------------------------------------------------------------- garabatos
def tg_garabatos(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = _t(i, n)
    u = min(W, H)
    base = (A if t < .6 else B).copy()
    r = _rng("gar", seed)
    total = p.get("trazos", 46)
    hasta = int(total * min(1.0, t / .6)) if t < .6 else int(total * (1 - (t - .6) / .4) * .6)
    col = tuple(int(c) for c in _col(p.get("color"), "#ffffff"))
    for q in range(total):
        cx, cy = r.uniform(0, W), r.uniform(0, H)
        L, amp, fr = r.uniform(.15, .5) * u, r.uniform(.02, .08) * u, r.uniform(8, 22)
        ang = r.uniform(0, math.pi)
        gro = max(2, int(r.uniform(.004, .012) * u))
        if q >= hasta:
            continue
        s = np.linspace(-1, 1, 40)
        jit = _rng("gj", seed, q, i // 2).uniform(-1, 1, 40) * .004 * u      # la línea «hierve» cada 2 cuadros
        x = cx + s * L * math.cos(ang) - (np.sin(s * fr) * amp + jit) * math.sin(ang)
        y = cy + s * L * math.sin(ang) + (np.sin(s * fr) * amp + jit) * math.cos(ang)
        cv2.polylines(base, [np.int32(np.stack([x, y], 1))], False, col, gro, cv2.LINE_AA)
    return base


# ----------------------------------------------------------------------------- persiana de líneas
def tg_persiana(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    paso = p.get("paso", 2)
    if i >= n - paso:
        return B
    fase = (i // paso) % 3
    g = cv2.cvtColor(A if i < n * .6 else B, cv2.COLOR_BGR2GRAY)
    if fase == 0:                                     # imagen en umbral
        _, th = cv2.threshold(g, int(p.get("umbral", .45) * 255), 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(th, cv2.COLOR_GRAY2BGR)
    if fase == 1:                                     # rayado vertical modulado por la imagen
        per = max(4, int(.012 * min(W, H)))
        x = (np.arange(W) // (per // 2)) % 2
        ray = np.where(x[None, :] > 0, 255, 0).astype(np.uint8)
        _, th = cv2.threshold(g, 110, 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(cv2.bitwise_and(np.repeat(ray, H, 0), cv2.bitwise_or(th, 60)), cv2.COLOR_GRAY2BGR)
    return np.full_like(B, 255)


# ----------------------------------------------------------------------------- explosión radial
def tg_radial(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = _t(i, n)
    u = min(W, H)
    base = (A if t < .5 else B).copy()
    k = math.sin(t * math.pi)
    r = _rng("rad", seed)
    cx, cy = p.get("centro", (.5, .5))
    cx, cy = cx * W, cy * H
    lay = np.zeros((H // 2, W // 2, 3), np.uint8)
    col = tuple(int(c) for c in _col(p.get("color"), "#ffffff"))
    for q in range(p.get("trazos", 90)):
        a = r.uniform(0, 2 * math.pi)
        r0 = r.uniform(.02, .2) * u + t * .5 * u
        r1 = r0 + r.uniform(.1, .6) * u * (.4 + k)
        if r.rand() > k + .15:
            continue
        cv2.line(lay, (int((cx + math.cos(a) * r0) / 2), int((cy + math.sin(a) * r0) / 2)),
                 (int((cx + math.cos(a) * r1) / 2), int((cy + math.sin(a) * r1) / 2)), col, max(1, int(r.uniform(.002, .008) * u)), cv2.LINE_AA)
    cv2.circle(lay, (int(cx / 2), int(cy / 2)), int(k * .22 * u / 2), (255, 255, 255), -1, cv2.LINE_AA)
    lay = cv2.add(lay, cv2.GaussianBlur(lay, (0, 0), .01 * u))
    lay = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.add(cv2.convertScaleAbs(base, alpha=1 + .8 * k), lay)


# ----------------------------------------------------------------------------- tapa de lente
def tg_tapa(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    t = _t(i, n)
    cubre = p.get("cubre", .7)                        # fracción de la transición en que ya tapó
    col = _col(p.get("color"), "#0a0a0a")
    cx, cy = p.get("centro", (.5, .62))
    if t < cubre:
        q = PE.EASE["in"](t / cubre)
        f = A.copy()
        R = (.04 + q * 1.3) * math.hypot(W, H)
        m = np.zeros((H, W), np.uint8)
        cv2.ellipse(m, (int(cx * W), int(cy * H + (1 - q) * .3 * H)), (int(R), int(R * .9)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 2 + q * .02 * min(W, H)).astype(np.float32) / 255.0
        lay = np.empty_like(B)
        lay[:] = col
        return _mix(f, lay, m)
    q = (t - cubre) / (1 - cubre)
    lay = np.empty_like(B)
    lay[:] = col
    return cv2.addWeighted(lay, 1 - q, B, q, 0)


# ----------------------------------------------------------------------------- temblor de pantalla
def tg_temblor(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    src = A if (p.get("sobre", "B") == "A" and i < n // 2) else B
    r = _rng("tem", seed, i // p.get("paso", 2))
    s = r.uniform(1.05, 1.0 + p.get("escala", .45))
    dx, dy = r.uniform(-.12, .12) * W, r.uniform(-.12, .12) * H
    M = np.float32([[s, 0, W / 2 - s * W / 2 + dx], [0, s, H / 2 - s * H / 2 + dy]])
    f = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if r.rand() < p.get("espejo", .4):
        f = cv2.flip(f, 1)
    if r.rand() < p.get("negativo", .15):
        f = cv2.bitwise_not(f)
    return f


SHOTS = {}
GFX = {}
POST = {}
TRANS = {"tg_iris": tg_iris, "tg_fuga": tg_fuga, "tg_quemado": tg_quemado, "tg_rasgado": tg_rasgado, "tg_mancha": tg_mancha,
         "tg_garabatos": tg_garabatos, "tg_persiana": tg_persiana, "tg_radial": tg_radial, "tg_tapa": tg_tapa, "tg_temblor": tg_temblor}
