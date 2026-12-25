"""ip_portal_iris — «portal en el iris»: zoom a un ojo macro hasta que la PUPILA es una ventana circular a otra imagen,
la ventana crece, corta a cuadro completo (ráfaga de planos de 2 cuadros en positivo/negativo) y regresa.

Medido en el reel DfSJ2P5hE-3 (references/DfSJ2P5hE-3/analisis.md). Todo es una sola escena SHOTS:

  {"scene": "ip_portal", "dur": 175,
   "ojo": {...},                       # ojo generado por código (o "src": foto, "centro": [x, y], "r_pupila": 0.117)
   "radio": [[cuadro, r/H], ...],      # radio de la pupila/ventana por cuadro (la escala del ojo es r / r_pupila)
   "pan":   [[cuadro, dy], ...],       # barrido vertical en altos de cuadro (látigo de entrada y de salida)
   "ventana": [23, 152],               # cuadros en los que la pupila es ventana
   "lleno": [61, 118],                 # cuadros a cuadro completo (ráfaga)
   "contenido": [[cuadro, {...}], ...] # qué se ve desde ese cuadro: {"gen": nombre, "var": "pos|neg|gris|osc", "z": 1.0, ...}
   "borde": {"color": "#ff7a1a", "px": 0.006, "brillo": 0.5},   # opcional (el original no lleva borde)
   "dentado": 0.03}                    # irregularidad del contorno (máscara de rotoscopia ampliada)

Con tomas filmadas (lo que usa el ejemplo):
   "ojo": {"src": "src/ojo.mp4", "reloj": [[cuadro, segundo], ...], "pupila": [[segundo, x, y], ...], "r_clip": .1,
           "r_pantalla": .106, "cx": .49, "cy": .49, "tono": {...}, "look": {...}}
       reloj = qué segundo del clip se ve en cada cuadro (así se elige cuándo parpadea); pupila = su centro medido en el clip
       (fracción de la toma); r_clip = su radio en altos de la toma; r_pantalla = radio en reposo.
   contenido: {"gen": "toma", "src": ..., "in": 1.2, "desde": 40, "speed": 1, "cam": {...}, "var": "pos|neg", "tono", "look"}
       el clip corre vivo dentro de la pupila; "desde" es el cuadro de la escena en que está en su segundo "in".
   "ventana" y "lleno" aceptan una lista de tramos: [[25, 164], [192, 262]].

Generadores de contenido (GEN): blanco, negro, marmol, nube, venas, multitud, ojo_ascii, ojo_puntos, malla,
manos_lineas, figura_ondas, tunel, termico, rayosx, imagen (src + espejo/duotono/acentos).
"""
import numpy as np, cv2, math, os, hashlib, tempfile
PE = globals().get("PE")   # lo inyecta el cargador

# ============================================================================ utilidades
def _kf(tab, f):
    """Interpolación lineal de una tabla [[cuadro, valor], ...]."""
    if not tab:
        return 0.0
    xs = [t[0] for t in tab]; ys = [t[1] for t in tab]
    return float(np.interp(f, xs, ys))

def _ruido(H, W, escala, seed, sigma=None):
    rnd = np.random.RandomState(seed)
    n = rnd.randn(max(2, int(H // escala)), max(2, int(W // escala))).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(n, (0, 0), sigma) if sigma else n

def _u8(a):
    return np.clip(a, 0, 255).astype(np.uint8)

def _bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

# ============================================================================ ojo macro generado por código
# Geometría (fracción del cuadro a escala 1), medida en el original: pupila en (0.464, 0.445), r_pupila 0.117 H,
# r_iris 0.455 H, párpado superior cruzando el iris arriba, brillo especular abajo a la derecha.
OJO = {"cx": .464, "cy": .445, "r_pupila": .117, "r_iris": .455, "arriba": 1.7, "q": 1.25,
       "iris": "#3a2210", "iris_claro": "#94602c", "piel": "#d9a79b", "esclera": "#ddd0d2"}
_PLACA = {}

def placa_ojo(W, H, p=None):
    """Placa alta (cuadro + `arriba` altos de piel/ceja encima) a q× de resolución. Devuelve (BGR uint8, q, y0)."""
    o = dict(OJO); o.update(p or {})
    key = hashlib.md5(repr((W, H, sorted(o.items()))).encode()).hexdigest()[:12]
    if key in _PLACA:
        return _PLACA[key]
    cache = os.path.join(tempfile.gettempdir(), f"ip_ojo_{key}.png")
    q = o["q"]; y0 = int(o["arriba"] * H * q)
    if os.path.exists(cache):
        img = cv2.imread(cache)
        if img is not None:
            _PLACA[key] = (img, q, y0); return _PLACA[key]
    PW, PH = int(W * q), int(H * q) + y0 + int(o.get("abajo", 0) * H * q)     # "abajo": altos extra de piel bajo el cuadro (vertical)
    hq = H * q                                              # un alto de cuadro en px de placa
    y, x = np.mgrid[0:PH, 0:PW].astype(np.float32)
    xn = x / PW; yn = (y - y0) / hq                          # yn: 0..1 dentro del cuadro, negativo arriba
    cx, cy = o["cx"] * PW, y0 + o["cy"] * hq
    ri, rp = o["r_iris"] * hq, o["r_pupila"] * hq
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    ang = np.arctan2(y - cy, x - cx)
    # ---- piel: rosada, luz suave, líneas finas y poros
    piel = np.array(_bgr(o["piel"]), np.float32)
    lum = 1.0 + .07 * _ruido(PH, PW, 260, 1, 60) + .035 * _ruido(PH, PW, 40, 2, 6)
    lin = np.zeros((PH, PW), np.float32)
    rnd = np.random.RandomState(7)
    for _ in range(int(2600 * (PH / hq) / 2.7)):             # arrugas finas en diagonal (como el arranque del original)
        px_, py_ = rnd.uniform(0, PW), rnd.uniform(0, PH)
        L = rnd.uniform(.03, .12) * hq; a = math.radians(rnd.normal(-24, 9))
        cv2.line(lin, (int(px_), int(py_)), (int(px_ + L * math.cos(a)), int(py_ + L * math.sin(a))), rnd.uniform(.25, 1), 1, cv2.LINE_AA)
    lin = cv2.GaussianBlur(lin, (0, 0), 1.1)
    lum -= .11 * lin
    lum += .02 * _ruido(PH, PW, 3, 3)
    f = piel[None, None] * lum[..., None]
    f[..., 2] += 6 * _ruido(PH, PW, 120, 4, 30)              # manchas rojizas
    # ---- ceja: vellos oscuros en la banda -0.75..-0.3 H, más densa a la izquierda
    ceja = np.zeros((PH, PW), np.float32)
    for _ in range(1500):
        u = rnd.uniform(-.05, 1.05); bx = u * PW
        by = y0 + (rnd.triangular(-.85, -.5, -.22) + .12 * (u - .5)) * hq
        L = rnd.uniform(.05, .13) * hq; a = math.radians(rnd.normal(-18, 12))
        cv2.line(ceja, (int(bx), int(by)), (int(bx + L * math.cos(a)), int(by + L * math.sin(a))), rnd.uniform(.3, .9), 2, cv2.LINE_AA)
    ceja = np.clip(cv2.GaussianBlur(ceja, (0, 0), 1.6), 0, 1)[..., None]
    f = f * (1 - .7 * ceja) + np.array([38, 52, 86], np.float32) * .7 * ceja
    # ---- contornos de párpados (en px de placa)
    yu = y0 + (.155 + .22 * np.clip((.5 - xn) * 2, 0, 1) ** 1.6 - .09 * np.clip((xn - .5) * 2, 0, 1)) * hq    # superior
    yl = y0 + (1.03 - .32 * np.clip((xn - .28) / .72, 0, 1) ** 1.25 + .5 * np.clip((.28 - xn) / .28, 0, 1) ** 2) * hq  # inferior
    dentro = cv2.GaussianBlur(((y > yu) & (y < yl)).astype(np.float32), (0, 0), 2.5)
    # ---- esclerótica con venas y sombra hacia los párpados
    scl = np.array(_bgr(o["esclera"]), np.float32)[None, None] * (1 - .28 * np.clip((d - ri) / (1.2 * hq), 0, 1))[..., None]
    ven = np.zeros((PH, PW), np.float32)
    for k in range(46):
        a0 = rnd.uniform(0, 2 * math.pi); r_ = rnd.uniform(1.25, 2.3) * ri
        px_, py_ = cx + r_ * math.cos(a0), cy + r_ * math.sin(a0) * .8
        pts = [(px_, py_)]
        for _ in range(7):
            px_ -= math.cos(a0) * rnd.uniform(.03, .1) * ri + rnd.uniform(-.03, .03) * ri
            py_ -= math.sin(a0) * rnd.uniform(.03, .1) * ri + rnd.uniform(-.04, .04) * ri
            pts.append((px_, py_))
        cv2.polylines(ven, [np.int32(pts)], False, rnd.uniform(.25, .8), 2, cv2.LINE_AA)
    ven = cv2.GaussianBlur(ven, (0, 0), 1.6)[..., None]
    scl = scl * (1 - .5 * ven) + np.array([120, 110, 205], np.float32) * .5 * ven
    scl[..., 2] += 10 * np.clip((d - ri) / hq, 0, 1)         # lagrimal rosado hacia los bordes
    # ---- iris: fibras radiales en polar -> cartesiano
    PA, PR = 1440, 360
    rnd2 = np.random.RandomState(11)
    fib = cv2.resize(rnd2.randn(PA, 14).astype(np.float32), (PR, PA), interpolation=cv2.INTER_CUBIC)      # largas en el radio
    fib = cv2.GaussianBlur(fib, (0, 0), 1.2) + .5 * cv2.resize(rnd2.randn(PA // 3, 30).astype(np.float32), (PR, PA), interpolation=cv2.INTER_CUBIC)
    fib = np.concatenate([fib, fib[:40]], 0)                 # costura
    fib[:40] = fib[:40] * np.linspace(0, 1, 40)[:, None] + fib[PA:PA + 40] * np.linspace(1, 0, 40)[:, None]
    fib = fib[:PA]
    ai = ((ang + math.pi) / (2 * math.pi) * (PA - 1)).astype(np.float32)
    rr = np.clip((d - rp) / (ri - rp), 0, 1)
    tex = cv2.remap(fib, (rr * (PR - 1)).astype(np.float32), ai, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    c0, c1 = np.array(_bgr(o["iris"]), np.float32), np.array(_bgr(o["iris_claro"]), np.float32)
    tono = np.clip(.5 + .33 * tex, 0, 1)[..., None]
    iris = c0 * (1 - tono) + c1 * tono
    cripta = np.clip(_ruido(PH, PW, 15, 12, 3) - .95, 0, 1)[..., None]      # criptas oscuras
    iris *= 1 - .5 * cripta * (rr[..., None] < .7)
    surco = np.clip(np.sin(ang * 23 + 4 * _ruido(PH, PW, 200, 13, 40)) - .82, 0, 1)[..., None] * 4      # surcos radiales oscuros
    iris *= 1 - .3 * surco * np.clip(rr * 2, 0, 1)[..., None]
    collar = np.exp(-((rr - .22) / .1) ** 2)[..., None]                    # collarete más claro junto a la pupila
    iris = iris * (1 + .28 * collar)
    iris *= (1 - .62 * np.clip((rr - .72) / .28, 0, 1) ** 2)[..., None]    # anillo limbal oscuro
    iris *= (.62 + .38 * np.clip((y - (y0 + .1 * hq)) / (.35 * hq), 0, 1))[..., None]   # sombra del párpado superior
    mi = np.clip((ri - d) / (.012 * hq), 0, 1)[..., None]
    ojo = scl * (1 - mi) + iris * mi
    mp = np.clip((rp - d) / (.006 * hq) + .5, 0, 1)[..., None]
    ojo = ojo * (1 - mp) + np.array([14, 12, 12], np.float32) * mp
    # ---- brillo especular: arco blanco abajo a la derecha (ventana reflejada)
    spec = np.zeros((PH, PW), np.float32)
    cv2.ellipse(spec, (int(cx + .02 * hq), int(cy - .02 * hq)), (int(ri * .78), int(ri * .78)), 0, 38, 82, 1.0, int(.05 * hq), cv2.LINE_AA)
    spec = cv2.GaussianBlur(spec, (0, 0), .008 * hq)[..., None]
    ojo = ojo * (1 - spec) + np.array([255, 250, 244], np.float32) * spec
    f = f * (1 - dentro[..., None]) + ojo * dentro[..., None]
    # ---- borde de los párpados: línea de agua rosada abajo, sombra y pestañas (desenfocadas) arriba
    agua = np.exp(-((y - yl) / (.03 * hq)) ** 2)[..., None]
    f = f * (1 - .55 * agua) + np.array([150, 150, 228], np.float32) * .55 * agua
    gotas = np.clip(_ruido(PH, PW, 9, 21, 2) - .9, 0, 1)[..., None] * np.exp(-((y - yl - .07 * hq) / (.05 * hq)) ** 2)[..., None]
    f += 90 * gotas
    sombra = np.exp(-np.clip(y - yu, 0, None) / (.07 * hq))[..., None] * dentro[..., None]
    f *= 1 - .5 * sombra
    pest = np.zeros((PH, PW), np.float32)
    for k in range(520):
        u = rnd.uniform(-.02, 1.02); xx = int(np.clip(u * PW, 0, PW - 1))
        yb = float(yu[0, xx]) + rnd.uniform(-.015, .02) * hq
        L = rnd.uniform(.08, .2) * hq; a = math.radians(-100 + (u - .45) * 70 + rnd.normal(0, 9))
        pts = [(xx + L * t * math.cos(a) - L * .3 * t * t, yb + L * t * math.sin(a) * (1 - .35 * t)) for t in np.linspace(0, 1, 6)]
        cv2.polylines(pest, [np.int32(pts)], False, rnd.uniform(.4, 1), 3, cv2.LINE_AA)
    pest = np.clip(cv2.GaussianBlur(pest, (0, 0), 3.5) * 1.4, 0, 1)[..., None]
    f = f * (1 - .8 * pest) + np.array([26, 30, 46], np.float32) * .8 * pest
    borde = np.exp(-((y - yu + .012 * hq) / (.02 * hq)) ** 2)[..., None]       # canto claro del párpado superior
    f = f * (1 - .35 * borde) + np.array([196, 200, 236], np.float32) * .35 * borde
    img = _u8(f)
    # profundidad de campo: el macro solo tiene nítido el iris
    blur = cv2.GaussianBlur(img, (0, 0), .012 * hq)
    w = (np.clip((d - ri * .9) / (ri * 1.1), 0, 1) * np.clip((yn + .25) / .2, 0, 1))[..., None]     # la piel de arriba queda nítida
    img = _u8(img * (1 - w) + blur * w)
    cv2.imwrite(cache, img)
    _PLACA[key] = (img, q, y0)
    return _PLACA[key]

def _unidad(W, H):
    """El efecto se midió en 16:9, con radios y barridos en altos de cuadro. En vertical y cuadrado la unidad es el lado
    corto: el iris (0.455) llena el ancho como en 16:9 llena el alto. -> (U, nativo)."""
    nat = PE is None or PE.fmt(W, H) == "h"
    return (H if nat else min(W, H)), nat

def vista_ojo(W, H, o, S, dy):
    """Cuadro del ojo a escala S (anclada en la pupila) con barrido vertical dy (en altos de cuadro)."""
    U, nat = _unidad(W, H)
    if not nat:
        return _vista_ojo_v(W, H, o, S, dy, U)
    if o.get("src"):
        key = ("foto", o["src"])
        if key not in _PLACA:
            _PLACA[key] = (cv2.imread(o["src"]), None, 0)
        img = _PLACA[key][0]
        ph, pw = img.shape[:2]; q = max(W / pw, H / ph); y0 = 0
        cxp, cyp = o.get("centro", [.5, .5])[0] * pw, o.get("centro", [.5, .5])[1] * ph
        rp = o.get("r_pupila", .117) * ph
        qq = (o.get("r_pantalla", OJO["r_pupila"]) * H) / rp          # px de pantalla por px de foto a S = 1
        cx, cy = o.get("cx", OJO["cx"]) * W, o.get("cy", OJO["cy"]) * H
        M = np.float32([[S * qq, 0, cx - S * qq * cxp], [0, S * qq, cy - S * qq * cyp + dy * H]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    img, q, y0 = placa_ojo(W, H, o)
    oo = dict(OJO); oo.update(o)
    cx, cy = oo["cx"] * W, oo["cy"] * H
    k = S / q
    # pantalla = c + S (P - c) + (0, dy H);  P = (px / q, (py - y0) / q)
    M = np.float32([[k, 0, cx - S * cx], [0, k, cy - S * cy - k * y0 + dy * H]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR if k >= .8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)

# ============================================================================ generadores de contenido (W×H, uint8 BGR)
def _persona(img, x, y, h, fase, col, lw=None):
    """Pictograma de persona caminando (silueta): cabeza, torso, piernas y brazos en zancada."""
    lw = lw or max(2, int(h * .11))
    hx, hy = x, y - h * .9
    cv2.circle(img, (int(hx), int(hy)), int(h * .075), col, -1, cv2.LINE_AA)
    sh, hp = (x, y - h * .78), (x, y - h * .45)
    cv2.line(img, (int(sh[0]), int(sh[1])), (int(hp[0]), int(hp[1])), col, int(lw * 1.7), cv2.LINE_AA)
    s = math.sin(fase)
    for sg in (1, -1):
        kx = x + sg * s * h * .1; ky = y - h * .22
        fx_ = x + sg * s * h * .2; fy_ = y - abs(s) * h * .02 * (sg > 0)
        cv2.polylines(img, [np.int32([hp, (kx, ky), (fx_, fy_)])], False, col, lw, cv2.LINE_AA)
        ex = x - sg * s * h * .12; ey = y - h * .6
        mx = x - sg * s * h * .17; my = y - h * .46
        cv2.polylines(img, [np.int32([sh, (ex, ey), (mx, my)])], False, col, max(2, int(lw * .7)), cv2.LINE_AA)

def g_blanco(W, H, it): return np.full((H, W, 3), 255, np.uint8)
def g_negro(W, H, it): return np.zeros((H, W, 3), np.uint8)

def g_marmol(W, H, it):
    s = it.get("seed", 1)
    n = _ruido(H, W, 90, s, 25) + .5 * _ruido(H, W, 30, s + 1, 8)
    v = np.exp(-(np.abs(n) / .12) ** 1.2)                           # vetas donde el ruido cruza cero
    g = 150 + 60 * _ruido(H, W, 160, s + 2, 40) - 120 * v + 8 * _ruido(H, W, 2, s + 3)
    return cv2.cvtColor(_u8(g), cv2.COLOR_GRAY2BGR)

def g_nube(W, H, it):
    s = it.get("seed", 5)
    n = _ruido(H, W, 200, s, 50) + .6 * _ruido(H, W, 60, s + 1, 14) + .3 * _ruido(H, W, 18, s + 2, 4)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    g = 128 + 190 * (n + (.45 - y) * 1.4)
    g = np.where(y > .62 + .05 * _ruido(H, W, 80, s + 5, 20), 60 + 120 * np.abs(_ruido(H, W, 8, s + 6, 1.5)), g)   # suelo granulado
    return cv2.cvtColor(_u8(g), cv2.COLOR_GRAY2BGR)

def g_venas(W, H, it):
    """Árbol de venas (angiografía): ramas recursivas oscuras sobre blanco, con halo."""
    rnd = np.random.RandomState(it.get("seed", 3))
    m = np.zeros((H, W), np.float32)
    def rama(x, y, a, L, w, n):
        if n == 0 or w < .6:
            return
        pts = [(x, y)]
        for _ in range(7):
            a += rnd.normal(0, .16); x += math.cos(a) * L / 7; y += math.sin(a) * L / 7; pts.append((x, y))
        cv2.polylines(m, [np.int32(pts)], False, 1.0, max(1, int(w)), cv2.LINE_AA)
        for sg in (1, -1):
            if rnd.rand() < .93:
                rama(x, y, a + sg * rnd.uniform(.3, .9), L * rnd.uniform(.62, .82), w * rnd.uniform(.5, .72), n - 1)
        if rnd.rand() < .5:
            j = rnd.randint(2, 6)
            rama(pts[j][0], pts[j][1], a + rnd.choice([-1, 1]) * rnd.uniform(.7, 1.3), L * .55, w * .4, n - 1)
    for (x, y, a) in it.get("raices", [[-.03, .2, .35], [.15, 1.05, -1.1]]):
        rama(x * W, y * H, a, .42 * H, it.get("grosor", .05) * H, 7)
    halo = cv2.GaussianBlur(m, (0, 0), .012 * H)
    g = 245 - 205 * np.clip(m * .85 + halo * .5, 0, 1) - 30 * np.clip(_ruido(H, W, 120, 9, 30), 0, 1) + 5 * _ruido(H, W, 2, 4)
    return cv2.cvtColor(_u8(g), cv2.COLOR_GRAY2BGR)

def g_multitud(W, H, it):
    rnd = np.random.RandomState(it.get("seed", 2))
    img = np.full((H, W, 3), 232, np.uint8)
    n = it.get("n", 78); h = it.get("alto", .24) * H
    ps = sorted([(rnd.uniform(-.02, 1.02) * W, rnd.uniform(.12, 1.12) * H, rnd.uniform(0, 6.28), rnd.uniform(.85, 1.15)) for _ in range(n)], key=lambda p: p[1])
    for (x, y, fa, k) in ps:
        _persona(img, x, y, h * k, fa, (rnd.randint(8, 40),) * 3)
    return img

def _ojo_gris(W, H, it, gw, gh):
    o = dict(it.get("ojo", {}))
    fr = vista_ojo(W, H, o, it.get("S", .5), 0)                    # ojo entero pequeño, centrado
    oo = dict(OJO); oo.update(o)
    M = np.float32([[1, 0, (.5 - oo["cx"]) * W], [0, 1, (.5 - oo["cy"]) * H]])
    g = cv2.cvtColor(cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REPLICATE), cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_AREA).astype(np.float32)
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    el = ((xx / gw - .5) / it.get("ex", .23)) ** 2 + ((yy / gh - .5) / it.get("ey", .3)) ** 2
    return g, el

def g_ojo_ascii(W, H, it):
    """Ojo en caracteres (líneas de escaneo): el propio ojo generado, muestreado a una rejilla y escrito en ASCII."""
    gw, gh = 150, 46
    g, el = _ojo_gris(W, H, dict(it, S=it.get("S", .78), ex=.47, ey=.46), gw, gh)
    g = 255 - g                                                     # lo oscuro (iris, pestañas) es lo que se escribe
    g = (g - g[el < 1].min()) / max(1, g[el < 1].max() - g[el < 1].min())
    chars = " .':;clodxkO0KXNWM"
    img = np.zeros((H, W, 3), np.uint8)
    cw = W * .46 / gw; ch = H * .5 / gh
    fs = ch / 22.0
    for j in range(gh):
        for i in range(gw):
            if el[j, i] > 1:
                continue
            v = g[j, i] * (1 - el[j, i] ** 2 * .6)
            c = chars[int(np.clip(v, 0, .999) * len(chars))]
            if c != " ":
                cv2.putText(img, c, (int(W * .27 + i * cw), int(H * .27 + j * ch)), cv2.FONT_HERSHEY_PLAIN, fs * 1.55, (235, 235, 235), 1, cv2.LINE_AA)
    return img

def g_ojo_puntos(W, H, it):
    """Ojo en trama de puntos (medio tono) sobre negro."""
    gw, gh = 132, 74
    g, el = _ojo_gris(W, H, dict(it, ex=.27, ey=.3), gw, gh)
    img = np.zeros((H, W), np.uint8)
    cw, ch = W / gw, H / gh
    for j in range(gh):
        for i in range(gw):
            e = el[j, i]
            if e > 1:
                continue
            v = g[j, i] / 255 * (1 - e ** 1.5)
            r = v * cw * .62
            if r > .5:
                cv2.circle(img, (int((i + .5) * cw), int((j + .5) * ch)), int(round(r)), int(120 + 135 * v), -1, cv2.LINE_AA)
    return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

def g_malla(W, H, it):
    """Mallas de alambre 3D: fila de lentes de revolución en perspectiva + líneas de flujo."""
    img = np.zeros((H, W, 3), np.uint8)
    f = 1.5 * W; t = it.get("t", 0.0)
    def proj(X, Y, Z):
        ry = math.radians(it.get("ry", 76)); c, s = math.cos(ry), math.sin(ry)
        X2, Z2 = X * c + Z * s, -X * s + Z * c + 2.2 * H
        k = f / (f + Z2)
        return np.stack([W * .5 + X2 * k, H * .5 + Y * k], -1)
    lentes = it.get("lentes", [[-2.7, .62, .3], [-1.7, .5, .2], [-.95, .46, .09], [-.3, .4, .16]])
    for (zc, R_, gr) in lentes:
        th = np.linspace(0, 2 * math.pi, 49)
        for u in np.linspace(-1, 1, 11):                               # paralelos
            r = R_ * math.sqrt(max(0, 1 - u * u)) * H; z = (zc + gr * u) * H
            p = proj(z + 0 * th, r * np.sin(th), r * np.cos(th))
            cv2.polylines(img, [np.int32(p)], False, (225, 225, 225), 1, cv2.LINE_AA)
        uu = np.linspace(-1, 1, 25)
        for a in np.linspace(0, 2 * math.pi, 25)[:-1]:                 # meridianos
            r = R_ * np.sqrt(np.clip(1 - uu * uu, 0, 1)) * H
            p = proj((zc + gr * uu) * H, r * math.sin(a), r * math.cos(a))
            cv2.polylines(img, [np.int32(p)], False, (190, 190, 190), 1, cv2.LINE_AA)
    rnd = np.random.RandomState(4)
    for k in range(70):                                               # líneas de flujo que convergen a la derecha
        y0_ = rnd.uniform(-.5, .5) * H; ph = rnd.uniform(0, 6.28)
        xs = np.linspace(.5 * W, 1.02 * W, 40)
        u = (xs - .5 * W) / (.5 * W)
        ys = H * .5 + y0_ * (1 - .75 * np.sin(u * math.pi) ** 2) + 10 * np.sin(u * 9 + ph + t)
        cv2.polylines(img, [np.int32(np.stack([xs, ys], -1))], False, (int(rnd.uniform(70, 200)),) * 3, 1, cv2.LINE_AA)
    for yy_ in (.33, .5, .67):
        cv2.line(img, (0, int(yy_ * H)), (W, int(yy_ * H)), (90, 90, 90), 1, cv2.LINE_AA)
    return img

# mano: 21 puntos (como MediaPipe), unidades = ancho de palma, muñeca en el origen, dedos hacia +x
MANO_SENALA = np.float32([[0, 0], [.3, -.32], [.6, -.55], [.9, -.66], [1.15, -.7],
                          [1.15, -.25], [1.7, -.3], [2.1, -.3], [2.45, -.27],
                          [1.2, .05], [1.7, .12], [2.0, .25], [2.15, .42],
                          [1.15, .32], [1.55, .45], [1.75, .62], [1.8, .8],
                          [1.05, .55], [1.35, .68], [1.5, .82], [1.5, .98]])
MANO_ABIERTA = np.float32([[0, 0], [.45, -.5], [.85, -.85], [1.2, -1.1], [1.5, -1.3],
                           [1.25, -.42], [1.95, -.55], [2.4, -.62], [2.8, -.68],
                           [1.3, -.05], [2.1, -.08], [2.6, -.1], [3.05, -.12],
                           [1.25, .3], [1.95, .38], [2.4, .43], [2.8, .47],
                           [1.1, .6], [1.6, .82], [1.95, .97], [2.25, 1.1]])
DEDOS = [[0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [0, 9, 10, 11, 12], [0, 13, 14, 15, 16], [0, 17, 18, 19, 20]]

def _mano(W, H, x, y, s, rz=0, flip=False, pts=None, brazo=3.2):
    P = (MANO_SENALA if pts is None else pts).copy()
    if flip:
        P[:, 1] *= -1
    a = math.radians(rz); sc = s * H
    Rm = np.float32([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    P = P @ Rm.T * sc + np.float32([x * W, y * H])
    m = np.zeros((H, W), np.uint8); w = int(sc * .3)
    cv2.fillPoly(m, [np.int32(P[[0, 1, 5, 9, 13, 17]])], 255, cv2.LINE_AA)
    for dd in DEDOS:
        for a_, b_ in zip(dd[1:-1], dd[2:]):
            ww = max(2, int(w * (.85 if dd[1] == 1 else .75)))
            cv2.line(m, tuple(np.int32(P[a_])), tuple(np.int32(P[b_])), 255, ww, cv2.LINE_AA)
    back = np.float32([math.cos(a + math.pi), math.sin(a + math.pi)]) * sc * brazo
    cv2.line(m, tuple(np.int32(P[0] + (P[17] - P[0]) * .5)), tuple(np.int32(P[0] + (P[17] - P[0]) * .5 + back)), 255, int(sc * .95), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), sc * .05)
    return np.where(m > 127, 255, 0).astype(np.uint8), P

def _dos_manos(W, H, it):
    s = it.get("s", .17)
    a, _ = _mano(W, H, .12, .33, s, rz=12, flip=False)
    b, _ = _mano(W, H, .9, .56, s, rz=188, flip=False)
    return a, b

def g_manos_lineas(W, H, it):
    """Dos manos que casi se tocan, dibujadas solo con líneas de escaneo horizontales (relieve por distancia al borde)."""
    a, b = _dos_manos(W, H, it)
    m = cv2.max(a, b)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5); dt = dt / max(1, dt.max())
    per = max(4, int(H * .0085))
    yy = np.arange(H)[:, None]
    desplaz = (dt * per * 2.2).astype(np.int32)                      # las líneas se curvan con el relieve
    raya = (((yy + desplaz) % per) < max(1, per * .42)) & (m > 0)
    img = np.zeros((H, W), np.uint8)
    img[raya] = 225
    return cv2.cvtColor(cv2.GaussianBlur(img, (0, 0), .6), cv2.COLOR_GRAY2BGR)

def g_termico(W, H, it):
    """Las mismas manos como cámara térmica: mapa de color por profundidad dentro de la silueta, fondo casi negro."""
    a, b = _dos_manos(W, H, it)
    out = np.full((H, W, 3), (22, 26, 18), np.uint8)
    for m, s in ((a, 1), (b, 2)):
        dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        v = np.clip(dt / (.075 * H), 0, 1) ** .8 + .1 * _ruido(H, W, 60, s, 12)
        v = (np.floor(np.clip(v, 0, .999) * 7) / 6)                    # bandas
        col = cv2.applyColorMap(_u8(70 + v * 185), cv2.COLORMAP_JET)
        out[m > 0] = col[m > 0]
    return cv2.GaussianBlur(out, (0, 0), 1.2)

def g_rayosx(W, H, it):
    """Radiografía de mano generada: carne tenue + huesos por falange, tinte azul con núcleo naranja."""
    m, P = _mano(W, H, it.get("x", .5), it.get("y", 1.0), it.get("s", .34), rz=-90 + it.get("rz", 6), pts=MANO_ABIERTA, brazo=.8)
    sc = it.get("s", .34) * H
    hueso = np.zeros((H, W), np.float32)
    for dd in DEDOS:
        for j, (a_, b_) in enumerate(zip(dd[:-1], dd[1:])):
            pa, pb = P[a_], P[b_]
            if j == 0:
                pa = pa + (pb - pa) * .25                              # metacarpo
            va = pa + (pb - pa) * .06; vb = pa + (pb - pa) * .94
            w = sc * (.2 if j == 0 else .17) * (1.15 if dd[1] == 1 else 1)
            cv2.line(hueso, tuple(np.int32(va)), tuple(np.int32(vb)), .75, int(w * .62), cv2.LINE_AA)
            for pt in (va, vb):                                        # cabezas articulares
                cv2.circle(hueso, tuple(np.int32(pt)), int(w * .5), 1.0, -1, cv2.LINE_AA)
    hueso = cv2.GaussianBlur(hueso, (0, 0), sc * .018)
    carne = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), sc * .05)
    tr = np.clip(_ruido(H, W, 5, 8, 1.2) * .08, -.1, .1)
    v = np.clip(.1 + .3 * carne + .62 * hueso * (1 + tr), 0, 1)
    lut = np.zeros((256, 1, 3), np.uint8)                             # azul noche -> azul -> blanco hueso
    for i_, (c0, c1, x0, x1) in enumerate(((_bgr("#06141f"), _bgr("#1f5f96"), 0, 110), (_bgr("#1f5f96"), _bgr("#dfeaf2"), 110, 256))):
        for x_ in range(x0, x1):
            t = (x_ - x0) / (x1 - x0 - 1)
            lut[x_, 0] = [c0[k] + (c1[k] - c0[k]) * t for k in range(3)]
    out = cv2.LUT(cv2.cvtColor(_u8(v * 255), cv2.COLOR_GRAY2BGR), lut).astype(np.float32)
    nuc = cv2.GaussianBlur(np.clip(hueso - .7, 0, 1), (0, 0), sc * .02)[..., None] * 1.3    # núcleo naranja
    out = out * (1 - np.clip(nuc, 0, .75)) + np.array(_bgr("#c9772f"), np.float32) * np.clip(nuc, 0, .75)
    return _u8(out)

def g_figura_ondas(W, H, it):
    """Figura de pie entre ondas: mallas senoidales simétricas (espejo en X y Y) y una silueta al centro."""
    q = np.zeros((H // 2, W // 2), np.uint8)
    h2, w2 = q.shape
    xs = np.arange(0, w2, 2, dtype=np.float32); u = xs / w2
    for k in range(26):
        amp = (k / 25) * h2 * .95
        ys = h2 - amp * np.abs(np.sin(u * math.pi * 1.5)) ** 1.3 - 2
        cv2.polylines(q, [np.int32(np.stack([xs, ys], -1))], False, int(90 + 6 * k), 1, cv2.LINE_AA)
        if k % 3 == 0:
            for j in range(0, len(xs), 9):
                cv2.circle(q, (int(xs[j]), int(h2 - (h2 - ys[j]) * .55)), 1, 200, -1)
    for k in range(9):
        r = (.15 + .1 * k) * h2
        cv2.ellipse(q, (0, h2), (int(r * 1.7), int(r)), 0, 270, 360, 120, 1, cv2.LINE_AA)
    top = np.hstack([q, q[:, ::-1]])
    g = np.vstack([top, top[::-1]])
    g = cv2.resize(g, (W, H))
    cv2.ellipse(g, (W // 2, H // 2), (int(.075 * H), int(.3 * H)), 0, 0, 360, 0, -1, cv2.LINE_AA)
    img = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    _figura_frente(img, W * .5, H * .7, H * .42, (250, 250, 250))
    return img

def _figura_frente(img, x, y, h, col):
    """Figura de pie, de frente, brazos ligeramente abiertos (pies en y)."""
    lw = max(2, int(h * .075))
    cv2.circle(img, (int(x), int(y - h * .9)), int(h * .075), col, -1, cv2.LINE_AA)
    cv2.fillPoly(img, [np.int32([(x - h * .12, y - h * .79), (x + h * .12, y - h * .79), (x + h * .08, y - h * .45), (x - h * .08, y - h * .45)])], col, cv2.LINE_AA)
    for sg in (1, -1):
        cv2.line(img, (int(x + sg * h * .045), int(y - h * .47)), (int(x + sg * h * .06), int(y)), col, lw, cv2.LINE_AA)
        cv2.polylines(img, [np.int32([(x + sg * h * .12, y - h * .77), (x + sg * h * .17, y - h * .58), (x + sg * h * .19, y - h * .4)])], False, col, int(lw * .8), cv2.LINE_AA)

def g_tunel(W, H, it):
    """Túnel de luz: rayas radiales de colores desde el centro, estrellas y una figura con halo."""
    rnd = np.random.RandomState(it.get("seed", 6))
    img = np.zeros((H, W, 3), np.float32)
    cx, cy = W * it.get("cx", .5), H * it.get("cy", .5)
    for k in range(1100):
        a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(.05, .7) ** 1.2 * W; L = rnd.uniform(.1, .7) * W * (r0 / W + .25)
        hue = rnd.randint(0, 180); col = cv2.cvtColor(np.uint8([[[hue, rnd.randint(60, 220), 255]]]), cv2.COLOR_HSV2BGR)[0, 0].astype(np.float32)
        ya = .55                                                       # achatado: el túnel es apaisado
        p0 = (int(cx + r0 * math.cos(a)), int(cy + r0 * math.sin(a) * ya)); p1 = (int(cx + (r0 + L) * math.cos(a)), int(cy + (r0 + L) * math.sin(a) * ya))
        cv2.line(img, p0, p1, tuple(float(c) * rnd.uniform(.25, .9) for c in col), rnd.randint(1, 3), cv2.LINE_AA)
    for k in range(700):
        cv2.circle(img, (rnd.randint(0, W), rnd.randint(0, H)), rnd.randint(1, 3), (float(rnd.randint(120, 255)),) * 3, -1)
    img = img + cv2.GaussianBlur(img, (0, 0), .01 * H) * .9
    fig = np.zeros((H, W, 3), np.uint8)
    _figura_frente(fig, cx, cy + .17 * H, .34 * H, (255, 255, 255))
    figf = fig.astype(np.float32)
    halo = cv2.GaussianBlur(figf, (0, 0), .035 * H) * np.array([.35, .85, 1.0], np.float32) * 1.6
    img = img * (1 - figf / 255 * .9) + halo + figf * np.array([.8, .97, 1.0], np.float32)
    return _u8(img)

_IMG = {}
def g_imagen(W, H, it, R=None):
    """Imagen de archivo (PD/CC0) recortada a cuadro: `src`, `recorte` [x0,y0,x1,y1], `espejo`, `duotono`, `acentos`."""
    p = it["src"]
    if R is not None and not os.path.isabs(p):
        p = os.path.join(R.base, p)
    if p not in _IMG:
        _IMG[p] = cv2.imread(p)
        if _IMG[p] is None:
            raise SystemExit("ip_portal: no encuentro " + p)
    im = _IMG[p]
    ih, iw = im.shape[:2]
    x0, y0, x1, y1 = it.get("recorte", [0, 0, 1, 1])
    im = im[int(y0 * ih):int(y1 * ih), int(x0 * iw):int(x1 * iw)]
    ih, iw = im.shape[:2]
    k = max(W / iw, H / ih)
    im = cv2.resize(im, (int(iw * k + .5), int(ih * k + .5)), interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
    oy, ox = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    im = im[oy:oy + H, ox:ox + W]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    lo, hi = np.percentile(g, it.get("pct", [3, 97]))
    g = _u8((g.astype(np.float32) - lo) * 255 / max(1, hi - lo))
    if it.get("inv"):
        g = 255 - g
    if it.get("espejo"):                                             # simetría bilateral (columna / caleidoscopio)
        half = g[:, :W // 2]
        g = np.hstack([half, half[:, ::-1]])
        g = cv2.resize(g, (W, H))
    out = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    if it.get("duotono"):                                            # [color de la tinta, color del papel]
        c0, c1 = [np.array(_bgr(c), np.float32) for c in it["duotono"]]
        t = (g.astype(np.float32) / 255)[..., None]
        out = _u8(c0 * (1 - t) + c1 * t)
    for (ax, ay, ar, col, kk) in it.get("acentos", []):              # manchas de color multiplicadas (rojo, azul…)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        w = np.clip(1 - np.sqrt(((xx - ax * W) / (ar * H)) ** 2 + ((yy - ay * H) / (ar * H)) ** 2), 0, 1)[..., None] ** .6 * kk
        tinta = (1 - g.astype(np.float32) / 255)[..., None]
        out = _u8(out * (1 - w * tinta) + np.array(_bgr(col), np.float32) * w * tinta)
    return out

GEN = {"blanco": g_blanco, "negro": g_negro, "marmol": g_marmol, "nube": g_nube, "venas": g_venas, "multitud": g_multitud,
       "ojo_ascii": g_ojo_ascii, "ojo_puntos": g_ojo_puntos, "malla": g_malla, "manos_lineas": g_manos_lineas,
       "figura_ondas": g_figura_ondas, "tunel": g_tunel, "termico": g_termico, "rayosx": g_rayosx, "imagen": g_imagen}
_CONT = {}

def variante(img, var):
    """pos = tal cual · neg = negativo puro · gris = sin color · osc = gris oscurecido (negativo de luminancia suave)
    · negc = negativo en gris (papel claro)."""
    if var in (None, "pos"):
        return img
    if var == "neg":
        return 255 - img
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    if var == "gris":
        return g
    if var == "osc":
        return cv2.convertScaleAbs(255 - g, alpha=.62, beta=6) if g.mean() > 127 else cv2.convertScaleAbs(g, alpha=.62, beta=6)
    if var == "negc":
        return 255 - g if g.mean() < 127 else g
    return img

def _gen_fmt(fn, W, H, it):
    """Vertical: los generadores apaisados se rehacen. Las dos manos se dibujan apaisadas y se giran 90° (una entra por
    arriba y otra por abajo); el ojo de puntos / ASCII se dibuja 16:9 más ancho que el cuadro y se centra sobre negro."""
    if PE is None or PE.fmt(W, H) != "v":
        return fn(W, H, it)
    if fn in (g_manos_lineas, g_termico):
        return np.ascontiguousarray(cv2.rotate(fn(H, W, it), cv2.ROTATE_90_CLOCKWISE))
    if fn in (g_ojo_ascii, g_ojo_puntos):
        ww, hh = int(W * 1.6) // 2 * 2, int(W * .9) // 2 * 2
        im = fn(ww, hh, it)[:, (ww - W) // 2:(ww - W) // 2 + W]
        out = np.zeros((H, W, 3), np.uint8)
        out[(H - hh) // 2:(H - hh) // 2 + hh] = im
        return out
    return fn(W, H, it)

def contenido(R, it, W, H):
    """Cuadro de contenido ya con variante, zoom (`z`), desenfoque (`blur`), mezcla y bulto. Con caché."""
    key = repr(sorted((k, repr(v)) for k, v in it.items())) + f"{W}x{H}"
    if key in _CONT:
        return _CONT[key]
    base_it = {k: v for k, v in it.items() if k not in ("var", "z", "blur", "mezcla", "bulto", "dx", "dy")}
    bkey = "B" + repr(sorted((k, repr(v)) for k, v in base_it.items())) + f"{W}x{H}"
    if bkey not in _CONT:
        fn = GEN[it.get("gen", "negro")]
        _CONT[bkey] = fn(W, H, base_it, R) if fn is g_imagen else _gen_fmt(fn, W, H, base_it)
    img = variante(_CONT[bkey], it.get("var"))
    if it.get("mezcla"):                                             # disolvencia fija con otro contenido: [item, alfa]
        b = contenido(R, it["mezcla"][0], W, H)
        img = cv2.addWeighted(img, 1 - it["mezcla"][1], b, it["mezcla"][1], 0)
    z = it.get("z", 1.0); dx, dy = it.get("dx", 0), it.get("dy", 0)
    if z != 1.0 or dx or dy:
        M = np.float32([[z, 0, (1 - z) * W / 2 + dx * W], [0, z, (1 - z) * H / 2 + dy * H]])
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if it.get("blur"):
        img = cv2.GaussianBlur(img, (0, 0), it["blur"] * H)
    if it.get("bulto"):                                              # mancha gris desenfocada al centro (como el cuadro 89)
        m = np.zeros((H, W), np.float32); cv2.circle(m, (W // 2, H // 2), int(it["bulto"] * H), 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), it["bulto"] * H * .35)[..., None]
        img = _u8(img * (1 - m * .85) + 150 * m * .85)
    if len(_CONT) > 160:
        for k_ in [k_ for k_ in _CONT if not k_.startswith("B")][:60]:
            _CONT.pop(k_)
    _CONT[key] = img
    return img

def _vista_ojo_v(W, H, o, S, dy, U):
    """Vertical / cuadrado: el cuadro es una ventana sobre el mismo ojo 16:9 (de alto U), con más piel arriba y abajo."""
    oo = dict(OJO); oo.update({kk: v for kk, v in o.items() if kk in OJO})
    cx, cy = oo["cx"] * W, oo["cy"] * H
    if o.get("src"):
        key = ("foto", o["src"])
        if key not in _PLACA:
            _PLACA[key] = (cv2.imread(o["src"]), None, 0)
        img = _PLACA[key][0]
        ph, pw = img.shape[:2]
        cxp, cyp = o.get("centro", [.5, .5])[0] * pw, o.get("centro", [.5, .5])[1] * ph
        qq = (o.get("r_pantalla", OJO["r_pupila"]) * U) / (o.get("r_pupila", .117) * ph)
        M = np.float32([[S * qq, 0, cx - S * qq * cxp], [0, S * qq, cy - S * qq * cyp + dy * U]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    Wv, Hv = int(round(U * 16 / 9.)), U
    ab = max(0.0, (H - cy) / U - (1 - oo["cy"]))
    img, q, y0 = placa_ojo(Wv, Hv, dict(o, abajo=round(ab + .08, 2), arriba=max(oo["arriba"], 2.0)) if ab > 0 else o)
    cxv, cyv = oo["cx"] * Wv, oo["cy"] * Hv
    k = S / q
    M = np.float32([[k, 0, cx - S * cxv], [0, k, cy - S * cyv - k * y0 + dy * U]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR if k >= .8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)

# ============================================================================ tomas filmadas
_TLUT, _TLUZ = {}, {}
def tono(img, t):
    """Etalonaje por toma: niveles y gamma, saturación, y luz con centro que cae a un color en las orillas.
    t: {"negro", "blanco", "gamma", "sat", "luz": {"x", "y", "r", "hasta", "caida", "orilla"}} (radios en lados cortos)."""
    h, w = img.shape[:2]
    k = (t.get("negro", 0.0), t.get("blanco", 1.0), t.get("gamma", 1.0))
    if k not in _TLUT:
        _TLUT[k] = np.round(np.clip((np.arange(256) / 255.0 - k[0]) / max(k[1] - k[0], 1e-3), 0, 1) ** k[2] * 255).astype(np.uint8)
    img = cv2.LUT(img, _TLUT[k])
    s = t.get("sat", 1.0)
    if s != 1.0:
        img = cv2.transform(img, np.float32([[.114, .587, .299]] * 3) * (1 - s) + np.eye(3, dtype=np.float32) * s)
    lz = t.get("luz")
    if lz:
        key = (w, h, str(sorted(lz.items())))
        if key not in _TLUZ:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = np.hypot(xx - lz.get("x", .5) * w, yy - lz.get("y", .5) * h) / min(w, h)
            m = np.clip((d - lz.get("r", .35)) / max(lz.get("hasta", 1.0) - lz.get("r", .35), 1e-3), 0, 1)
            m = m * m * (3 - 2 * m) * lz.get("caida", .8)
            _TLUZ[key] = np.dstack([np.round(255 * (1 - m * (1 - v / 255.0))).astype(np.uint8) for v in _bgr(lz.get("orilla", "#000000"))])
        img = cv2.multiply(img, _TLUZ[key], scale=1 / 255)
    return img

def _viste(img, it):
    if it.get("tono"):
        img = tono(img, it["tono"])
    if it.get("var") == "neg":                                       # el negativo va antes del look: conserva la tinta de la pieza
        img = 255 - img
    return PE.grade(img, it["look"]) if it.get("look") else img

def toma_viva(R, it, i, W, H):
    t = it.get("in", 0) + (i - it.get("desde", 0)) / R.fps * it.get("speed", 1.0)
    return _viste(R.plate({"src": it["src"], "in": max(t, 0), "speed": 0, "flip": it.get("flip"), "cam": it.get("cam", {"s": 1.0})}, 0, 2, W=W, H=H), it)

def _es_video(o):
    return str(o.get("src", "")).lower().endswith((".mp4", ".mov", ".webm", ".mkv"))

def ojo_filmado(R, o, i, r, W, H, U, dy):
    """El ojo del clip, con la pupila clavada en (cx, cy) y escalado para que mida r."""
    seg = _kf(o.get("reloj", [[0, 0], [10 ** 5, 10 ** 5 / R.fps]]), i)
    im = R.source(o["src"]).frame(seg)
    ph, pw = im.shape[:2]
    P = o.get("pupila", [[0, .5, .5]])
    px, py = (float(np.interp(seg, [q[0] for q in P], [q[j] for q in P])) for j in (1, 2))
    k = r * U / (o.get("r_clip", .1) * ph)
    cx, cy = o.get("cx", .5) * W, o.get("cy", .5) * H + dy * U
    M = np.float32([[k, 0, cx - k * px * pw], [0, k, cy - k * py * ph]])
    return _viste(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if k > 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), o)

def _dentro(tramos, i):
    if not tramos:
        return False
    return any(a <= i < b for a, b in (tramos if isinstance(tramos[0], (list, tuple)) else [tramos]))

# ============================================================================ ventana
_POLI = {}
def mascara_ventana(W, H, cx, cy, r, dentado=.03, seed=3):
    """Círculo de borde duro con contorno ligeramente irregular (una máscara de rotoscopia pequeña, ampliada)."""
    k = (dentado, seed)
    if k not in _POLI:
        rnd = np.random.RandomState(seed); n = 44
        rad = 1 + dentado * np.clip(rnd.randn(n), -1.5, 1.5)
        rad = (rad + np.roll(rad, 1)) / 2
        ang = np.linspace(0, 2 * math.pi, 180, endpoint=False)          # contorno suave: se interpola a 180 puntos
        rad = np.interp(ang, np.linspace(0, 2 * math.pi, n + 1), np.append(rad, rad[0]))
        rad = (rad + np.roll(rad, 1) + np.roll(rad, -1)) / 3
        _POLI[k] = (ang, rad)
    a, rad = _POLI[k]
    pts = np.stack([cx + r * rad * np.cos(a), cy + r * rad * np.sin(a)], -1)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(pts * 8)], 255, cv2.LINE_AA, shift=3)
    return m, pts

def ip_portal(R, s, i, k):
    W, H = R.W, R.H
    U, _ = _unidad(W, H)                                              # = H en 16:9
    o = dict(s.get("ojo", {}))
    filmado = _es_video(o)
    if o.get("src") and not filmado and not os.path.isabs(o["src"]):
        o["src"] = os.path.join(R.base, o["src"])
    oo = dict(OJO); oo.update({kk: v for kk, v in o.items() if kk in OJO})
    rp = o.get("r_pantalla", .106) if filmado else oo["r_pupila"]
    ver = lambda c: toma_viva(R, c, i, W, H) if c.get("gen") == "toma" else contenido(R, c, W, H)
    cx, cy = oo["cx"] * W, oo["cy"] * H
    r = _kf(s.get("radio", [[0, rp]]), i)                            # radio de la pupila/ventana en altos de cuadro
    S = r / rp
    dy = _kf(s.get("pan", []), i)
    # contenido vigente
    it = None
    for (f0, c) in s.get("contenido", []):
        if f0 <= i:
            it = c
        else:
            break
    lleno = s.get("lleno")
    if _dentro(lleno, i) and it is not None:                         # ráfaga a cuadro completo
        return ver(it).copy()
    f = ojo_filmado(R, o, i, r, W, H, U, dy) if filmado else vista_ojo(W, H, o, S, dy)
    # desenfoques de movimiento: látigo vertical y empuje de zoom
    d_dy = abs(dy - _kf(s.get("pan", []), i - 1)) if i > 0 else 0
    if d_dy > .01 and PE:
        f = PE.dir_blur(f, d_dy * U * s.get("obturador", .5), 90)
    rprev = _kf(s.get("radio", [[0, rp]]), i - 1) if i > 0 else r
    dz = abs(r / max(rprev, 1e-6) - 1)
    if dz > .03 and PE:
        f = PE.zoom_blur(f, min(.12, dz * .5), n=5, cx=oo["cx"], cy=oo["cy"])
    ven = s.get("ventana")
    if _dentro(ven, i) and it is not None:
        C = ver(it)
        t = float(np.clip((r - rp) / (s.get("r_lleno", .78) - rp), 0, 1))
        kc = s.get("escala_contenido", .6) + (1 - s.get("escala_contenido", .6)) * t   # el contenido crece con la ventana
        if filmado:                                                  # la toma siempre alcanza a llenar la ventana
            kc = max(kc, min(2.04 * r, 1.0))
        ccx, ccy = cx + (W / 2 - cx) * t, cy + (H / 2 - cy) * t                         # y se centra al llenar
        M = np.float32([[kc, 0, ccx - kc * W / 2], [0, kc, ccy - kc * H / 2]])
        C = cv2.warpAffine(C, M, (W, H), flags=cv2.INTER_AREA if kc < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        m, pts = mascara_ventana(W, H, cx, cy + dy * U, r * U, s.get("dentado", .018))
        cv2.copyTo(C, m, f)
        if m.max() and m.min() == 0:                                 # antialias del canto
            pass
        b = s.get("borde")
        if b:                                                        # aro de color (versión AI Lab School)
            col = _bgr(b.get("color", "#ff7a1a")); px = max(2, int(b.get("px", .006) * U))
            if b.get("brillo", 0):
                g = np.zeros((H, W, 3), np.uint8)
                cv2.polylines(g, [np.int32(pts * 8)], True, col, px * 3, cv2.LINE_AA, shift=3)
                g = cv2.GaussianBlur(g, (0, 0), px * 2.2)
                f = cv2.add(f, cv2.convertScaleAbs(g, alpha=b["brillo"] * 1.6))
                cv2.copyTo(C, cv2.erode(m, np.ones((3, 3), np.uint8)), f)
            cv2.polylines(f, [np.int32(pts * 8)], True, col, px, cv2.LINE_AA, shift=3)
    return f

SHOTS = {"ip_portal": ip_portal}
GFX = {}
TRANS = {}
POST = {}
