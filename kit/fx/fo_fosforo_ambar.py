"""Monitor de fósforo ámbar (skill monitor-fosforo-ambar): escena «fo_monitor».

Un monitor de tubo de un solo color que muestra video o imágenes convertidos a una rejilla de celdas encendidas: lo más
claro son barras verticales pegadas (una columna sí, una no), los medios tonos son rayitas sueltas y lo oscuro queda apagado.
Las figuras suben desde abajo, aparecen barridas a chispazos, se deslizan dejando su estela, giran, se acercan y flotan;
el texto se teclea letra por letra en matriz de 5×7; la pantalla se llena de luz y se apaga en una estrella que se encoge.
Todo se compone en la rejilla (no en pixeles) y luego pasa por la óptica del tubo: vidrio curvo, halo, foco suave, franja
de color en las orillas, viñeta, banda que recorre la pantalla, luz derramada sobre el bisel y grano.
"""
import math, cv2, numpy as np
PE = globals().get("PE")
_C = {}

# ---------------------------------------------------------------- letra de matriz 5×7 (propia)
_G = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####", "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.###.", "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.", "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#", "N": "#...#|##..#|#.#.#|#..##|#...#|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#", "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
    " ": ".....|.....|.....|.....|.....|.....|.....", ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.##..|..#..|.#...", ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    "-": ".....|.....|.....|#####|.....|.....|.....", "'": "..#..|..#..|.#...|.....|.....|.....|.....",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#", "?": ".###.|#...#|....#|...#.|..#..|.....|..#..",
    "¿": "..#..|.....|..#..|.#...|#....|#...#|.###.", "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "¡": "..#..|.....|..#..|..#..|..#..|..#..|..#..", "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....", "%": "##..#|##..#|...#.|..#..|.#...|#..##|#..##",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.", ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "=": ".....|.....|#####|.....|#####|.....|.....", "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    ">": "#....|.#...|..#..|...#.|..#..|.#...|#....", "<": "....#|...#.|..#..|.#...|..#..|...#.|....#",
    "_": ".....|.....|.....|.....|.....|.....|#####", "*": ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
    "\"": ".#.#.|.#.#.|.....|.....|.....|.....|.....", "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
}
_ACENTO = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U"}
ALTO_G = 10                                   # 2 renglones de acento + 7 de letra + 1 de aire


def _glifo(ch):
    """Matriz 10×5 de un carácter (los dos renglones de arriba son para el acento o la virgulilla)."""
    if ch not in _C:
        a = np.zeros((ALTO_G, 5), np.uint8)
        base = _ACENTO.get(ch, "N" if ch == "Ñ" else ("U" if ch == "Ü" else ch))
        g = _G.get(base, _G["?"])
        a[2:9] = np.array([[c == "#" for c in r] for r in g.split("|")], np.uint8)
        if ch in _ACENTO:
            a[0, 3] = a[1, 2] = 1
        elif ch == "Ñ":
            a[0, 1:4] = 1
        elif ch == "Ü":
            a[0, 1] = a[0, 3] = 1
        _C[ch] = a
    return _C[ch]


def _ease(t, tipo="io"):
    t = min(1.0, max(0.0, t))
    if tipo == "sale":
        return 1 - (1 - t) ** 3
    if tipo == "entra":
        return t ** 3
    if tipo == "lin":
        return t
    return t * t * (3 - 2 * t)


def _rnd(*k):
    return np.random.RandomState(PE.hash_estable(k) % (2 ** 31))


# ---------------------------------------------------------------- geometría de la pantalla y de la rejilla
def _geo(W, H, s):
    v = PE.fmt(W, H) == "v"
    tubo = s.get("tubo_v", [.065, .105, .935, .895]) if v else s.get("tubo_h", [.086, .077, .916, .913])
    k = (W, H, tuple(tubo), s.get("filas", 132))
    if k in _C:
        return _C[k]
    x0, y0, x1, y1 = int(W * tubo[0]), int(H * tubo[1]), int(W * tubo[2]), int(H * tubo[3])
    Ws, Hs = x1 - x0, y1 - y0
    n = s.get("filas", 132)                                    # celdas finas en el lado corto de la pantalla
    if Ws >= Hs:
        NF = n; ch = Hs / float(NF); cw = ch * .88; CF = int(round(Ws / cw / 2)) * 2
    else:
        CF = n; cw = Ws / float(CF); ch = cw / .88; NF = int(round(Hs / ch / 2)) * 2
    cwp, chp = max(2, int(round(Ws / float(CF)))), max(2, int(round(Hs / float(NF))))
    # máscara del vidrio: orillas apenas abombadas
    m = np.zeros((H, W), np.uint8)
    p = []
    bx, by = Ws * .006, Hs * .008
    for t in np.linspace(0, 1, 24): p.append((x0 + Ws * t, y0 - by * math.sin(math.pi * t)))
    for t in np.linspace(0, 1, 24): p.append((x1 + bx * math.sin(math.pi * t), y0 + Hs * t))
    for t in np.linspace(0, 1, 24): p.append((x1 - Ws * t, y1 + by * math.sin(math.pi * t)))
    for t in np.linspace(0, 1, 24): p.append((x0 - bx * math.sin(math.pi * t), y1 - Hs * t))
    cv2.fillPoly(m, [np.int32(p)], 255, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), max(1.0, min(W, H) / 700.0))
    # bisel: casi negro con un morado que sube hacia los lados
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lado = np.clip(np.abs(xx / W - .5) * 2, 0, 1) ** 2.2
    bisel = np.dstack([9 + 19 * lado, 1 + 2 * lado, 6 + 15 * lado]).astype(np.float32)          # BGR
    marco = np.zeros((H, W), np.float32)                                                         # filo interior
    cv2.rectangle(marco, (x0 - int(Ws * .02), y0 - int(Hs * .025)), (x1 + int(Ws * .02), y1 + int(Hs * .025)), 1.0, max(2, W // 400))
    bisel += cv2.GaussianBlur(marco, (0, 0), W / 300.0)[..., None] * np.float32([16, 2, 9])
    # desfase vertical fijo por columna gruesa: las barras no terminan todas a la misma altura
    r = _rnd("col", CF)
    jit = np.round((r.rand(CF // 2) - .5) * chp * 1.5).astype(int)
    perfil = np.ones(cwp, np.float32)
    if cwp >= 4:
        perfil[0] = perfil[-1] = .55
    derrame = cv2.GaussianBlur(m, (0, 0), min(W, H) / 22.0).astype(np.float32)[..., None] / 255.0
    g = dict(v=v, derrame=derrame, x0=x0, y0=y0, Ws=Ws, Hs=Hs, NF=NF, CF=CF, cwp=cwp, chp=chp, masc=m.astype(np.float32)[..., None] / 255.0,
             bisel=bisel, jit=jit, perfil=perfil)
    _C[k] = g
    return g


# ---------------------------------------------------------------- figuras (video, foto o dibujo)
def _val(fig, clave, v, defecto=None):
    if v and "v" in fig and clave in fig["v"]:
        return fig["v"][clave]
    return fig.get(clave, defecto)


def _gris(im, alto_max=432):
    a = im[..., 3] if im.ndim == 3 and im.shape[2] == 4 and im[..., 3].min() < 250 else (cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY) if im.ndim == 3 else im)
    if a.shape[0] > alto_max:
        k = alto_max / float(a.shape[0])
        a = cv2.resize(a, (int(round(a.shape[1] * k)), alto_max), interpolation=cv2.INTER_AREA)
    return a.astype(np.float32) / 255.0


def _niveles(R, fig, src, mate):
    """Negro y blanco de la fuente, fijos para todo el clip (así la figura no «bombea» de un cuadro a otro)."""
    k = ("niv", src, mate, fig.get("in", 0))
    if k not in _C:
        S = R.source(src)
        ts = [0.0] if S.is_img else [fig.get("in", 0) + q for q in (0.0, .8, 1.6, 2.4)]
        vals = []
        for t in ts:
            a = _gris(S.frame(t), 216)
            if mate:
                m = cv2.resize(_gris(R.source(mate).frame(t), 216), (a.shape[1], a.shape[0]))
                a = a[m > .5]
            vals.append(a.ravel())
        vals = np.concatenate(vals) if sum(len(x) for x in vals) > 50 else np.float32([0, 1])
        _C[k] = (float(np.percentile(vals, 3)), float(np.percentile(vals, 97)))
    return _C[k]


def _fuente(R, fig, src, g):
    """Cuadro de la fuente en gris 0–1 listo para la rejilla: niveles fijos, gamma, realce de detalle y recorte por mate."""
    S = R.source(src)
    t = 0.0 if S.is_img else fig.get("in", 0) + max(0, g - fig["f"]) * fig.get("vel", 1.0) / float(R.fps)
    mate = fig.get("mate")
    k = ("fu", src, mate, fig.get("invertir", False), fig.get("gamma", 1.0), fig.get("nitidez"), tuple(fig.get("niveles", ())), fig.get("recorte"))
    if S.is_img and k in _C:
        return _C[k]
    a = _gris(S.frame(t))
    if fig.get("invertir", False):
        a = 1 - a
    rc = fig.get("recorte")                                    # [x0, y0, x1, y1] de la fuente, en fracción
    if rc:
        h, w = a.shape
        a = a[int(rc[1] * h):int(rc[3] * h), int(rc[0] * w):int(rc[2] * w)]
    lo, hi = fig.get("niveles") or _niveles(R, fig, src, mate)
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1) ** fig.get("gamma", 1.0)
    nit = fig.get("nitidez", 0.0 if fig.get("modo", "tonos") in ("lleno", "trama", "contorno", "lineas") and S.is_img else 1.1)
    if nit:                                                    # realce local: las facciones quedan como líneas oscuras
        a = np.clip(a + nit * (a - cv2.GaussianBlur(a, (0, 0), a.shape[0] / 38.0)), 0, 1)
    if mate:
        m = _gris(R.source(mate).frame(t))
        if rc:
            h, w = m.shape
            m = m[int(rc[1] * h):int(rc[3] * h), int(rc[0] * w):int(rc[2] * w)]
        m = cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = a * np.clip((m - .35) / .3, 0, 1)
        a = np.maximum(a, fig.get("piso", .34) * (m > .6))      # dentro de la persona nada queda apagado del todo
    ov = fig.get("ovalo")                                      # [cx, cy, rx, ry]: solo se ve lo de adentro del óvalo
    if ov:
        h, w = a.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dd = ((xx / w - ov[0]) / ov[2]) ** 2 + ((yy / h - ov[1]) / ov[3]) ** 2
        a = a * np.clip((1 - dd) / max(ov[4] if len(ov) > 4 else .02, .01), 0, 1)       # quinto valor: qué tan suave es la orilla
    if S.is_img:
        _C[k] = a
    return a


def _estado(fig, g, v):
    """(x, y, alto, giro) de la figura en el cuadro g. `mov` = [[cuadro, x, y, alto, giro], …] con suavizado entre llaves."""
    mov = _val(fig, "mov", v)
    base = [_val(fig, "x", v, .5), _val(fig, "y", v, .5), _val(fig, "alto", v, .8), _val(fig, "giro", v, 0.0)]
    if not mov:
        return base
    ks = [[m[0]] + [m[j] if j < len(m) and m[j] is not None else base[j - 1] for j in range(1, 5)] for m in mov]
    if g <= ks[0][0]:
        return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if a[0] <= g < b[0]:
            e = _ease((g - a[0]) / float(b[0] - a[0]), _val(fig, "suave", v, "io"))
            return [a[j] + (b[j] - a[j]) * e for j in range(1, 5)]
    return ks[-1][1:]


def _raster(a, G, x, y, alto, giro, grueso, estira=1.0):
    """Lleva la imagen `a` a la rejilla (gruesa o fina): devuelve el valor medio 0–1 de cada celda."""
    rows, cols = (G["NF"] // 2, G["CF"] // 2) if grueso else (G["NF"], G["CF"])
    ss = 3                                                     # sobremuestreo antes de decidir cada celda
    h0, w0 = a.shape
    sy = alto * rows * ss / float(h0)                          # celdas·ss por pixel de la imagen
    sx = sy / .88                                              # la celda es más angosta que alta
    c, sn = math.cos(math.radians(giro)), math.sin(math.radians(giro))
    M = np.float32([[sx * c, -sx * sn, 0], [sy * sn * estira, sy * c * estira, 0]])
    cx, cy = w0 / 2.0, h0 / 2.0
    M[0, 2] = x * cols * ss - (M[0, 0] * cx + M[0, 1] * cy)
    M[1, 2] = y * rows * ss - (M[1, 0] * cx + M[1, 1] * cy)
    if sy < .5:                                                # si se reduce mucho, primero se suaviza para que no parpadee
        a = cv2.GaussianBlur(a, (0, 0), .35 / sy)
    big = cv2.warpAffine(a, M, (cols * ss, rows * ss), flags=cv2.INTER_LINEAR)
    return cv2.resize(big, (cols, rows), interpolation=cv2.INTER_AREA)


def _atras(t, s=1.35):
    """Llega, se pasa un poco y regresa (para entradas con peso)."""
    t = min(1.0, max(0.0, t)) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def _figura(R, fig, g, G, F, Gl):
    v = G["v"]
    f0, fin = fig["f"], fig.get("fin", 10 ** 9)
    if not (f0 <= g < fin):
        return
    S0 = R.source((fig.get("poses") or [fig["src"]])[0])
    modo = fig.get("modo", "lleno" if S0.is_img and not fig.get("mate") else "tonos")
    grueso = modo in ("lleno", "trama", "tonos")
    x, y, alto, giro = _estado(fig, g, v)
    t = g - f0
    sem = fig.get("semilla", fig["f"])
    # vida: flota, respira y de vez en cuando brinca una celda
    fl = _val(fig, "flota", v, .009)
    if fl:
        y += fl * math.sin(2 * math.pi * (g + sem * 7) / 41.0) + fl * .5 * ((PE.hash_estable(("br", sem, g // 9)) % 3) - 1)
        x += fl * .35 * math.sin(2 * math.pi * (g + sem * 3) / 67.0)
    alto *= 1 + _val(fig, "late", v, .012) * math.sin(2 * math.pi * (g + sem) / 53.0)
    ne, ns = fig.get("n_entra", 16), fig.get("n_sale", 12)
    entra, sale = fig.get("entra", "corte"), fig.get("sale", "corte")
    estira, prob = 1.0, 1.0
    if entra == "sube" and t < ne:                             # sube desde debajo de la pantalla, se pasa y asienta
        u = (t + 1) / float(ne)
        y += (1 - _atras(u)) * (1.0 - y + alto * .5)
        estira = 1 + .16 * (1 - u) ** 2                        # estirada mientras va rápido
    elif entra == "estira" and t < ne:                         # nace aplastada en una franja y se abre con rebote
        estira = max(.1, .1 + .9 * _atras((t + 1) / float(ne), 1.8))
    elif entra == "chispas" and t < ne:
        prob = (t + 1) / float(ne + 1)
    if sale == "baja" and g >= fin - ns:                       # toma impulso hacia arriba y cae
        u = (g - (fin - ns) + 1) / float(ns)
        y += (u * u * (2.7 * u - 1.7)) * (1.0 - y + alto * .5)
        estira = 1 + .14 * u ** 2
    elif sale == "chispas" and g >= fin - ns:
        prob = min(prob, 1 - (g - (fin - ns) + 1) / float(ns + 1))
    poses = fig.get("poses") or [fig["src"]]
    cada = fig.get("cada", 12)
    ip = (t // cada) % len(poses)
    usar = [poses[ip]]
    if len(poses) > 1 and t >= cada and t % cada < fig.get("barrido", 2):      # al cambiar de pose se ven las dos un instante
        usar.append(poses[(ip - 1) % len(poses)])
    val = None
    for src in usar:
        vv = _raster(_fuente(R, fig, src, g), G, x, y, alto, giro, grueso, estira)
        val = vv if val is None else np.maximum(val, vv)
    rows, cols = val.shape
    luz = fig.get("luz", 1.0)
    r = _rnd("vd", sem, g)
    if prob < 1:                                               # barrido de arriba abajo con frente de chispas
        yy = np.linspace(0, 1, rows, dtype=np.float32)[:, None]
        orden = yy * .55 + r.rand(rows, cols).astype(np.float32) * .45
        visto = orden < prob * 1.05
        frente = np.abs(orden - prob * 1.05) < .05
        val = np.where(visto, val, 0) + (frente & (r.rand(rows, cols) < .35)) * .9 * (entra == "chispas" and t < ne)
    if modo in ("contorno", "lineas"):
        u = (val > fig.get("fino", .3)).astype(np.uint8)
        u = u & (1 - cv2.erode(u, cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)), borderValue=1))
        m = np.zeros_like(u)                                   # solo columnas pares: lo horizontal queda punteado, lo vertical continuo
        m[:, 0::2] = u[:, 0::2] | u[:, 1::2]
        ch = r.rand(rows, cols)
        F[:] = np.maximum(F, m * np.where(ch > .88, 1.0, np.where(ch < .1, .3, .82)) * luz)
        Gl[:] = np.maximum(Gl, cv2.dilate(m.astype(np.float32), np.ones((3, 3), np.uint8)) * (.5 * luz))
        return
    u2, u1 = fig.get("umbral", .5), fig.get("umbral_bajo", .27)
    if modo == "lleno":
        n2, n1 = val > u2, np.zeros_like(val, bool)
    elif modo == "trama":
        n2, n1 = np.zeros_like(val, bool), val > u2
    else:                                                      # tonos: claro = barra, medio = rayita, oscuro = apagado
        n2 = val > u2 + .05 * (r.rand(rows, cols) - .5)        # el umbral tiembla: la orilla de cada tono «hierve»
        n1 = (val > u1 + .05 * (r.rand(rows, cols) - .5)) & ~n2
    hierve = r.rand(rows, cols)
    if modo == "tonos":                                        # cuarto tono: en lo más oscuro de la figura, una rayita sí y una no
        um = (u2 + u1) / 2.0
        yy, xx = np.mgrid[0:rows, 0:cols]
        n1 = n1 & ((val > um) | ((xx + yy) % 2 == 0))
    arriba = (n2 | n1) & ~(n1 & (hierve < .09))                # alguna rayita falta en cada cuadro
    abajo = n2 & (hierve > fig.get("hierve", .1))             # alguna barra se interrumpe en cada cuadro
    F[0::2, 0::2] = np.maximum(F[0::2, 0::2], arriba * luz)
    F[1::2, 0::2] = np.maximum(F[1::2, 0::2], abajo * luz + (n1 & (hierve > .7)) * (.22 * luz))
    campo = n2.astype(np.float32) + n1 * .34
    Gl[:] = np.maximum(Gl, cv2.resize(campo, (G["CF"], G["NF"]), interpolation=cv2.INTER_NEAREST) * luz)


# ---------------------------------------------------------------- texto tecleado
def _texto(tx, g, G, F, Gl):
    v = G["v"]
    f0, fin = tx["f"], tx.get("fin", 10 ** 9)
    if not (f0 <= g < fin):
        return
    grande = tx.get("tam", "g") == "g"
    rows, cols = (G["NF"] // 2, G["CF"] // 2) if grande else (G["NF"], G["CF"])
    ren = _val(tx, "t", v)
    ren = [ren] if isinstance(ren, str) else ren
    sep = _val(tx, "sep", v, 7 if grande else 8)               # avance por letra, en celdas
    inter = _val(tx, "interlinea", v, 12 if grande else 13)
    cpc = tx.get("cpc", 2.0 if grande else .5)                 # cuadros por carácter
    total = sum(len(l) for l in ren)
    n = int((g - f0) / cpc) + 1
    alinea = _val(tx, "alinea", v, "i")
    X, Y = int(round(_val(tx, "x", v, .08) * cols)), int(round(_val(tx, "y", v, .1) * rows))
    m = np.zeros((rows, cols), np.float32)
    hecho = 0
    disuelve = 1.0
    ns = tx.get("n_sale", 6)
    if tx.get("sale") == "disuelve" and g >= fin - ns:
        disuelve = 1 - (g - (fin - ns) + 1) / float(ns + 1)

    def pega(gl, yy, xx):
        y0, y1, x0, x1 = max(0, yy), min(rows, yy + gl.shape[0]), max(0, xx), min(cols, xx + gl.shape[1])
        if y1 > y0 and x1 > x0:
            m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], gl[y0 - yy:y1 - yy, x0 - xx:x1 - xx])

    cur = None
    for j, linea in enumerate(ren):
        ancho = len(linea) * sep - (sep - 5)
        xi = X if alinea == "i" else (X - ancho if alinea == "d" else X - ancho // 2)
        for q, ch in enumerate(linea):
            if hecho >= n:
                break
            hecho += 1
            cur = (Y + j * inter, xi + (q + 1) * sep)
            if ch == " ":
                continue
            gl = _glifo(ch.upper()).astype(np.float32)
            if hecho == n and n <= total:                      # la letra recién tecleada sale a medio formar y más brillante
                gl = gl * (_rnd("nv", tx["f"], hecho, g).rand(*gl.shape) < .6) * 1.25
            else:                                              # el fósforo titila: cada 2 cuadros faltan algunos puntos
                gl = gl * (_rnd("ti", tx["f"], hecho, g // 2).rand(*gl.shape) > tx.get("titila", .05 if grande else .08))
            if disuelve < 1:
                gl = gl * (_rnd("ds", tx["f"], hecho, g).rand(*gl.shape) < disuelve)
            pega(gl, Y + j * inter - 2, xi + q * sep)
    # cursor: bloque que parpadea mientras teclea y un rato después
    if tx.get("cursor", True) and cur and disuelve >= 1 and g - f0 < total * cpc + tx.get("cursor_n", 30):
        tecleando = n <= total
        if tecleando or (g // 6) % 2 == 0:
            bl = np.zeros((ALTO_G, 5), np.float32); bl[2:9] = 1.0 if tecleando else .8
            if cur[1] + 5 <= cols:
                pega(bl, cur[0] - 2, cur[1])
    luz = tx.get("luz", .9)
    if grande:                                                 # cada punto es una rayita; los trazos verticales no se cortan
        abajo = np.zeros_like(m); abajo[:-1] = m[1:]
        F[0::2, 0::2] = np.maximum(F[0::2, 0::2], np.minimum(m, 1.15) * luz)
        F[1::2, 0::2] = np.maximum(F[1::2, 0::2], np.minimum(m, 1) * luz * np.where(abajo > 0, .9, .25))
        Gl[:] = np.maximum(Gl, cv2.resize(np.minimum(m, 1), (G["CF"], G["NF"]), interpolation=cv2.INTER_NEAREST) * .4)
    else:
        F[:] = np.maximum(F, np.minimum(m, 1.1) * luz)
        Gl[:] = np.maximum(Gl, cv2.dilate(np.minimum(m, 1), np.ones((3, 3), np.uint8)) * .3)


# ---------------------------------------------------------------- adornos dibujados en la rejilla
def _adorno(ad, g, G, F, Gl):
    f0, fin = ad["f"], ad.get("fin", 10 ** 9)
    if not (f0 <= g < fin):
        return
    v = G["v"]
    NF, CF = G["NF"], G["CF"]
    t = g - f0
    ss = 3
    x, y = _val(ad, "x", v, .5), _val(ad, "y", v, .5)
    mov = _val(ad, "mov", v)
    if mov:
        x, y, _, _ = _estado({"mov": mov, "x": x, "y": y}, g, False)
    cx, cy = x * CF * ss, y * NF * ss
    lienzo = np.zeros((NF * ss, CF * ss), np.uint8)
    sale = min(1.0, (fin - g) / 5.0)                           # se desvanece en puntos al salir
    if ad["tipo"] == "anillos":                                # arcos a los lados que laten, como un radar
        r0 = _val(ad, "r", v, .16) * NF * ss
        for j in range(ad.get("n", 3)):
            fase = (t / float(ad.get("pulso", 22)) + j * .33) % 1.0
            if fase > .85:
                continue
            r = r0 * (1 + .42 * j) * (1 + .1 * fase)
            ab = (30 + 22 * math.sin(t * .21 + j * 1.7)) * min(1.0, (t + 1) / 8.0)
            for centro in (0, 180):
                cv2.ellipse(lienzo, (int(cx), int(cy)), (int(r / .88), int(r)), 0, centro - ab, centro + ab, 255, ss)
        m = cv2.resize(lienzo, (CF, NF), interpolation=cv2.INTER_AREA) > 60
        m = m & (_rnd("an", f0, g // 2).rand(NF, CF) > 1 - .78 * sale)
        F[:] = np.maximum(F, m * .9); Gl[:] = np.maximum(Gl, m * .4)
    elif ad["tipo"] == "arcos":                                # dos arcos que crecen desde abajo y envuelven la figura
        e = _ease(t / float(ad.get("n_entra", 26)), "sale")
        r = _val(ad, "r", v, .55) * NF * ss
        for lado in (-1, 1):
            a0 = 180 if lado < 0 else 0
            for k2, rr in enumerate((r, r * 1.09)):
                cv2.ellipse(lienzo, (int(cx), int(cy)), (int(rr / .88), int(rr)), 0, a0, a0 - lado * (78 - 14 * k2) * e, 255, ss * (2 - k2))
        m = cv2.resize(lienzo, (CF // 2, NF // 2), interpolation=cv2.INTER_AREA) > 40
        m = m & (_rnd("ar", f0, g // 2).rand(*m.shape) > 1 - .7 * sale)
        F[0::2, 0::2] = np.maximum(F[0::2, 0::2], m * .95); F[1::2, 0::2] = np.maximum(F[1::2, 0::2], m * .95)
        Gl[:] = np.maximum(Gl, cv2.resize(m.astype(np.float32), (CF, NF), interpolation=cv2.INTER_NEAREST) * .6)
    elif ad["tipo"] == "haz":                                  # haz de luz que crece desde la orilla de abajo
        e = _ease((t + 1) / float(ad.get("n_entra", 12)), "sale")
        y1 = NF * ss
        ytop = y1 - (y1 - cy) * e
        wb, wp = _val(ad, "base", v, .22) * CF * ss, _val(ad, "punta", v, .03) * CF * ss
        wt = wb + (wp - wb) * e
        cv2.fillPoly(lienzo, [np.int32([[cx - wb, y1], [cx + wb, y1], [cx + wt, ytop], [cx - wt, ytop]])], 255)
        m = cv2.resize(lienzo, (CF // 2, NF // 2), interpolation=cv2.INTER_AREA) > 127
        F[0::2, 0::2] = np.maximum(F[0::2, 0::2], m * 1.0); F[1::2, 0::2] = np.maximum(F[1::2, 0::2], m * 1.0)
        Gl[:] = np.maximum(Gl, cv2.resize(m.astype(np.float32), (CF, NF), interpolation=cv2.INTER_NEAREST))
    elif ad["tipo"] == "mira":                                 # crucecita que se pasea (marca un punto)
        c, r = int(x * CF), int(y * NF)
        k = 2 + (t // 4) % 2
        F[max(0, r - k):r + k + 1, c:c + 1] = .9
        F[r:r + 1, max(0, c - k - 1):c + k + 2] = .9
    elif ad["tipo"] == "marco":                                # esquinas de encuadre que se abren
        e = _ease((t + 1) / float(ad.get("n_entra", 8)), "sale") * sale
        w, h = _val(ad, "ancho", v, .5) * CF * e / 2, _val(ad, "alto", v, .5) * NF * e / 2
        c, r, L = int(x * CF), int(y * NF), max(2, int(CF * .03))
        for sx in (-1, 1):
            for sy in (-1, 1):
                px, py = int(c + sx * w) // 2 * 2, int(r + sy * h)
                if 0 <= py < NF:
                    F[py, max(0, min(px, px - sx * L)):max(0, max(px, px - sx * L))] = .85
                if 0 <= px < CF:
                    F[max(0, min(py, py - sy * L)):max(0, max(py, py - sy * L)), px] = .85


def _rejilla(R, s, g):
    """Celdas encendidas (fina F y resplandor Gl) del cuadro g, antes de volverse pixeles."""
    G = _geo(R.W, R.H, s)
    k = ("rej", id(s), R.W, R.H, g)
    if k in _C:
        return _C[k]
    F = np.zeros((G["NF"], G["CF"]), np.float32)
    Gl = np.zeros_like(F)
    for fig in s.get("figuras", []):
        _figura(R, fig, g, G, F, Gl)
    for ad in s.get("adornos", []):
        _adorno(ad, g, G, F, Gl)
    for tx in s.get("textos", []):
        _texto(tx, g, G, F, Gl)
    for f0, n in s.get("fallas", []):                          # la señal se rompe: franjas corridas de lado e imagen doble
        if f0 <= g < f0 + n:
            u = (g - f0 + 1) / float(n)
            r = _rnd("fa", f0, g)
            F2, G2 = F.copy(), Gl.copy()
            y = 0
            while y < G["NF"]:
                h = int(r.randint(4, 22))
                d = int(G["CF"] * s.get("paso_falla", .09) * u * (r.rand() - .35)) * 2
                F2[y:y + h] = np.roll(F[y:y + h], d, 1); G2[y:y + h] = np.roll(Gl[y:y + h], d, 1)
                y += h
            d = int(G["CF"] * .03 * u) * 2
            F = np.maximum(F2, np.roll(F, -d, 1) * .7); Gl = np.maximum(G2, np.roll(Gl, -d, 1) * .7)
    for viejo in [q for q in _C if isinstance(q, tuple) and q[0] == "rej" and q[4] < g - 4]:
        del _C[viejo]
    _C[k] = (F, Gl)
    return F, Gl


def _estrella(G, t, n, centro):
    """Apagado: la luz se encoge en una estrella de cuatro puntas, luego en una cruz y al final en un punto."""
    NF, CF = G["NF"], G["CF"]
    u = t / float(n)
    yy, xx = np.mgrid[0:NF, 0:CF].astype(np.float32)
    dx, dy = np.abs(xx / CF - centro[0]), np.abs(yy / NF - centro[1])
    a = 1.5 * (1 - u) ** 3.2 + .004                            # medio ancho de la estrella
    b = a * 1.05
    p = 2.0 if u < .06 else max(.52, 2.0 - (u - .06) * 14)     # de rectángulo a estrella
    m = ((dx / a) ** p + (dy / b) ** p) < 1
    brazo = .62 * (1 - u) ** 1.6
    if u > .12:
        m |= (dy < .6 / NF) & (dx < brazo)
        m |= (dx < .6 / CF) & (dy < brazo * .8)
    if u > .9:
        m &= (dx < 1.2 / CF) & (dy < 2.2 / NF)
    return m.astype(np.float32)


# ---------------------------------------------------------------- óptica del tubo
def _optica(W, H, G):
    k = ("opt", W, H, G["x0"], G["y0"], G["Ws"], G["Hs"])
    if k in _C:
        return _C[k]
    Ws, Hs = G["Ws"], G["Hs"]
    yy, xx = np.mgrid[0:Hs, 0:Ws].astype(np.float32)
    u, w = (xx / Ws - .5) * 2, (yy / Hs - .5) * 2
    r2 = u * u + w * w
    kb = .028                                                  # vidrio abombado: la imagen se curva hacia las orillas
    f = 1 + kb * r2
    mapx = ((u * f / (1 + kb)) * .5 + .5) * Ws
    mapy = ((w * f / (1 + kb)) * .5 + .5) * Hs
    vin = np.clip(1 - .22 * np.clip(r2 / 2.0, 0, 1) ** 1.3, 0, 1)[..., None]
    # reflejo tenue de la habitación en el vidrio (arriba a la izquierda) y brillo en la orilla superior
    refl = np.exp(-(((u + .78) / .22) ** 2 + ((w + .42) / .5) ** 2)) * 5.0 + np.exp(-((w + 1.0) / .06) ** 2) * 3.0
    refl = refl[..., None] * np.float32([1.25, .7, .75])
    # filo interior del bisel: recibe la luz de la pantalla
    filo = np.zeros((H, W), np.float32)
    x0, y0 = G["x0"], G["y0"]
    cv2.rectangle(filo, (x0 - int(Ws * .012), y0 - int(Hs * .016)), (x0 + Ws + int(Ws * .012), y0 + Hs + int(Hs * .016)), 1.0, max(2, W // 300))
    filo = cv2.GaussianBlur(filo, (0, 0), W / 520.0)[..., None]
    _C[k] = dict(mapx=mapx, mapy=mapy, vin=vin, refl=refl, filo=filo)
    return _C[k]


# ---------------------------------------------------------------- la escena
AMBAR = dict(barra=(140, 226, 255), campo=(58, 134, 208), brasa=(20, 60, 150), lleno=(153, 231, 247))      # BGR
PALETAS = {"ambar": AMBAR,
           "verde": dict(barra=(150, 255, 190), campo=(60, 170, 60), brasa=(22, 70, 12), lleno=(180, 255, 215)),
           "blanco": dict(barra=(255, 246, 236), campo=(190, 160, 140), brasa=(70, 46, 36), lleno=(255, 250, 244))}


def fo_monitor(R, s, i, k):
    """Plano: figuras [{src (video, foto o dibujo), mate, in, f, fin, modo tonos|lleno|trama|contorno, x, y, alto, giro, mov,
    entra, sale, flota, late}], textos [{t, f, fin, tam g|c, x, y, alinea, cpc, sale}], adornos [{tipo anillos|arcos|haz|mira|marco}],
    destellos [[cuadro, duración, cola]], fallas [[cuadro, duración]], apaga, n_apaga, apaga_en, paleta, camara [de, a]."""
    W, H = R.W, R.H
    g = i + s.get("desde", 0)
    G = _geo(W, H, s)
    O = _optica(W, H, G)
    S = float(min(W, H))
    pal = PALETAS[s.get("paleta", "ambar")]
    F, Gl = _rejilla(R, s, g)
    est = s.get("fantasma", .5)
    if est > 0:                                                # persistencia del fósforo: estela de los dos cuadros anteriores
        for d, p in ((1, est), (2, est * .45)):
            if g - d >= 0:
                Fa, Ga = _rejilla(R, s, g - d)
                F, Gl = np.maximum(F, Fa * p), np.maximum(Gl, Ga * p)
    # destello: toda la pantalla se enciende; al salir deja ver lo que viene
    lleno, banda, golpe = 0.0, None, 0.0
    for d in s.get("destellos", []):
        f0, n = d[0], d[1]
        cola = d[2] if len(d) > 2 else 5
        if f0 - 2 <= g < f0 + n + cola:
            t = g - f0
            if t < 0:                                          # dos cuadros antes la imagen ya se quema
                golpe = .35 * (3 + t) / 2.0
            else:
                lleno = .7 if t == 0 else (1.0 if t < n else (1 - (t - n + 1) / float(cola + 1)) ** 1.6)
                golpe = max(0.0, 1 - t / 5.0) * .6
                banda = min(1.0, t / float(max(n, 1)))
    ap = s.get("apaga")
    na = s.get("n_apaga", 26)
    brasa_final = 0.0
    if ap is not None and g >= ap:
        if g >= ap + na:
            F = np.zeros_like(F); Gl = np.zeros_like(F); lleno = 0.0
            brasa_final = max(0.0, 1 - (g - ap - na) / 14.0) ** 2      # queda un punto tibio que se enfría
        else:
            e = _estrella(G, g - ap, na, s.get("apaga_en", [.5, .5]))
            F = np.zeros_like(F); F[:, 0::2] = e[:, 0::2]
            Gl = e; lleno = 0.0
            golpe = max(golpe, .5 * (1 - (g - ap) / float(na)))
    # de celdas a pixeles
    cwp, chp = G["cwp"], G["chp"]
    Fp = np.repeat(np.repeat(F, chp, 0), cwp, 1)
    Fp *= np.tile(G["perfil"], G["CF"])[None, :]
    for c, d in enumerate(G["jit"]):                           # cada columna de barras un poco corrida
        if d:
            x = c * 2 * cwp
            Fp[:, x:x + cwp] = np.roll(Fp[:, x:x + cwp], d, 0)
    Fp = cv2.GaussianBlur(Fp, (0, 0), cwp * .2, sigmaY=chp * .16)
    Ws, Hs = G["Ws"], G["Hs"]
    B = np.clip(cv2.resize(Fp, (Ws, Hs), interpolation=cv2.INTER_AREA if Fp.shape[1] > Ws else cv2.INTER_LINEAR), 0, 1.2)
    q = 4
    paso = Ws / float(G["CF"])
    chico = cv2.resize(Gl, (Ws // q, Hs // q), interpolation=cv2.INTER_LINEAR)
    cerca = cv2.resize(cv2.GaussianBlur(chico, (0, 0), paso * 1.25 / q), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
    lejos = cv2.resize(cv2.GaussianBlur(chico, (0, 0), paso * 9.0 / q), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
    amb = cv2.resize(cv2.GaussianBlur(cv2.resize(chico, (Ws // 16, Hs // 16), interpolation=cv2.INTER_AREA), (0, 0), Ws * .11 / 16.0), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
    campo = np.clip(cerca * 1.15, 0, 1) ** 1.2                 # naranja entre las barras de una zona llena
    brasa = np.clip(lejos * 2.3 + cerca * .7 + amb * .6, 0, 1) ** .9       # rojo oscuro alrededor, hasta lejos
    img = (brasa * (1 - campo))[..., None] * np.float32(pal["brasa"]) + campo[..., None] * np.float32(pal["campo"])
    Bc = np.clip(B, 0, 1)[..., None]
    img = img * (1 - Bc) + Bc * np.float32(pal["barra"]) * (1 + .12 * np.clip(B - 1, 0, 1)[..., None])
    if lleno > 0:                                              # pantalla llena: barras apenas marcadas sobre amarillo pálido
        cols = np.tile(np.repeat(np.float32([1.0, .9]), cwp), G["CF"] // 2)
        rayas = cv2.resize(np.tile(cols[None, :], (2, 1)), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
        luzf = np.float32(pal["lleno"])[None, None, :] * rayas[..., None]
        if banda is not None:                                  # una franja apenas más oscura sube desde abajo
            yb = int(Hs * (1 - .22 * banda))
            luzf[yb:] *= .93
        img = img * (1 - lleno) + luzf * lleno
    if brasa_final > 0:
        c = s.get("apaga_en", [.5, .5])
        px = np.zeros((Hs, Ws), np.float32)
        cv2.circle(px, (int(c[0] * Ws), int(c[1] * Hs)), max(2, int(S * .004)), 1.0, -1, cv2.LINE_AA)
        img += cv2.GaussianBlur(px, (0, 0), S * .012)[..., None] * np.float32(pal["campo"]) * (2.2 * brasa_final)
    # ---- óptica: foco suave, halo, franja de color, vidrio curvo, viñeta, banda y reflejo
    if s.get("optica", True):
        img = cv2.GaussianBlur(img, (0, 0), S * .00075)
        peq = cv2.resize(img, (Ws // 8, Hs // 8), interpolation=cv2.INTER_AREA)
        halo = cv2.resize(cv2.GaussianBlur(peq, (0, 0), S * .022 / 8), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
        velo = cv2.resize(cv2.GaussianBlur(peq, (0, 0), S * .09 / 8), (Ws, Hs), interpolation=cv2.INTER_LINEAR)
        hl = 1 - .85 * lleno
        img = img + halo * (.18 + .5 * golpe) * hl + velo * (.09 + .5 * golpe) * hl
        d = max(1, int(round(S * .0011)))                      # el rojo y el verde no caen en el mismo sitio
        img[..., 2] = np.roll(img[..., 2], d, 1)
        img[..., 0] = np.roll(img[..., 0], -d, 1)
        dy = 0
        if PE.hash_estable(("vh", g)) % 11 == 0:               # de vez en cuando la imagen brinca un pixel
            dy = (PE.hash_estable(("vh2", g)) % 3 - 1) * max(1, int(S * .0014))
        img = cv2.remap(img, O["mapx"], O["mapy"] + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        yb = ((g * .0065) % 1.3 - .15) * Hs                    # banda ancha que recorre la pantalla hacia abajo
        fila = 1 - .07 * np.exp(-((np.arange(Hs, dtype=np.float32) - yb) / (Hs * .09)) ** 2)
        img *= fila[:, None, None]
        img *= O["vin"]
        img += O["refl"]
    # parpadeo: caídas de un cuadro cada 5 a 12, y una respiración lenta de la luz
    brillo = 1.0 + .035 * math.sin(g * .43) + .02 * math.sin(g * 1.37)
    if s.get("parpadeo", True) and PE.hash_estable(("pp", g)) % 8 == 0 and PE.hash_estable(("pp", g - 1)) % 8 != 0:
        brillo *= .8
    img *= brillo
    img += 1.6 * np.float32([1.0, .4, .9])                      # el vidrio nunca es negro total
    out = G["bisel"].copy()
    y0, x0 = G["y0"], G["x0"]
    lienzo = np.zeros((H, W, 3), np.float32)
    lienzo[y0:y0 + Hs, x0:x0 + Ws] = img
    # la luz de la pantalla se derrama sobre el bisel y enciende su filo
    peq = cv2.resize(lienzo, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    derr = cv2.resize(cv2.GaussianBlur(peq, (0, 0), S * .05 / 8), (W, H), interpolation=cv2.INTER_LINEAR)
    out += derr * .3 + derr * O["filo"] * 1.4
    out = out * (1 - G["masc"]) + lienzo * G["masc"]
    cam = s.get("camara")                                      # empuje lento de cámara sobre todo el monitor
    if cam:
        z = cam[0] + (cam[1] - cam[0]) * _ease(i / float(max(1, s.get("dur", 1) - 1)), "lin")
        M = cv2.getRotationMatrix2D((W * (cam[2] if len(cam) > 2 else .5), H * (cam[3] if len(cam) > 3 else .5)), 0, z)
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    rr = _rnd("gr", g)                                         # grano de película, más visible en lo oscuro
    gr = cv2.resize(rr.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    out += gr[..., None] * (2.6 - 1.2 * np.clip(out.mean(2, keepdims=True) / 160.0, 0, 1))
    return np.clip(out, 0, 255).astype(np.uint8)


# ================================================================ estilo propio: «fo_cine»
# La pantalla a cuadro completo, sin televisor ni cuarto. Tres cosas la separan de la escena anterior:
#   1. Trazo: cada celda se mide en 2 × 4 muestras y la barra cambia de ancho y se pega al lado más claro (la forma manda,
#      no solo el brillo), con histéresis para que no parpadee. Idea tomada de ascii-openings (Brayham Jaimes, MIT):
#      elegir la marca por su forma, contraste dentro de la celda, «al menos un punto» y conservar la marca anterior.
#   2. Cámara: trabaja sobre el vidrio, de frente y en acercamientos inclinados con foco selectivo; nunca enseña la orilla.
#   3. Gramática: enciende con una línea, reescribe la imagen con un barrido, pierde el vertical para cambiar de tarjeta
#      y al final la imagen se queda quemada en el fósforo.
# («cuarto»: true dibuja además un televisor en un cuarto oscuro; queda como experimento, no es parte del estilo.)
SW, SH, PASO, SUB = 1280, 960, 10, 4                          # textura de la pantalla, paso de barra y alto de sub-renglón
NC, NR = SW // PASO, SH // SUB                                 # 128 barras × 240 sub-renglones


def _dims(W, H, cuarto):
    """La pantalla toma la proporción del cuadro (a cuadro completo no hay televisor): 1280 de lado largo."""
    global SW, SH, NC, NR
    if cuarto:
        SW, SH = 1280, 960
    elif W >= H:
        SW, SH = 1280, int(round(1280.0 * H / W / 16)) * 16
    else:
        SH, SW = 1280, int(round(1280.0 * W / H / 20)) * 20
    NC, NR = SW // PASO, SH // SUB


def _adapta(s, v):
    """En vertical cada figura, palabra y rótulo puede traer sus valores en `v`. Devuelve el plano ya resuelto."""
    k = ("ad", id(s), v)
    if k not in _C:
        def r(d):
            return dict(d, **d.get("v", {})) if v and isinstance(d, dict) else d
        tj2 = []
        for t in s["tarjetas"]:
            t = dict(r(t))
            if "figura" in t: t["figura"] = r(t["figura"])
            t["palabras"] = [r(x) for x in t.get("palabras", [])]
            t["rotulos"] = [r(x) for x in t.get("rotulos", [])]
            tj2.append(t)
        _C[k] = dict(s, tarjetas=tj2)
    return _C[k]


def _vidrio():
    k = ("vd", SW, SH)
    if k not in _C:
        gy, gx = np.mgrid[0:SH, 0:SW].astype(np.float32)
        u, w = (gx / SW - .5) * 2, (gy / SH - .5) * 2
        r2 = u * u + w * w
        kb = .03
        mapx = ((u * (1 + kb * r2) / (1 + kb)) * .5 + .5) * SW
        mapy = ((w * (1 + kb * r2) / (1 + kb)) * .5 + .5) * SH
        vin = np.clip(1 - .26 * np.clip(r2 / 2.0, 0, 1) ** 1.2, 0, 1)[..., None]
        refl = np.exp(-(((u + .55) / .16) ** 2 + ((w + .2) / .75) ** 2)) * 6 + np.exp(-(((u + .32) / .05) ** 2 + ((w + .25) / .7) ** 2)) * 3
        _C[k] = dict(mapx=mapx, mapy=mapy, vin=vin, refl=refl[..., None] * np.float32([1.5, 1.15, .7]))
    return _C[k]


def _tono_tarjeta(R, tj, g):
    """Imagen de tonos (NR × 2·NC) de una tarjeta en el cuadro g: figura filmada + palabra grande."""
    T = np.zeros((NR, NC * 2), np.float32)
    fg = tj.get("figura")
    if fg:
        fig = dict(fg); fig.setdefault("f", tj["f"]); fig.setdefault("modo", "tonos"); fig.setdefault("nitidez", 1.0); fig.setdefault("piso", .16)
        a = _fuente(R, fig, fig["src"], g)
        u = (g - tj["f"]) / float(max(1, tj.get("fin", tj["f"] + 96) - tj["f"]))
        dv = fig.get("deriva", [0, 0, .06])                    # la figura nunca está quieta: se desplaza y crece despacio
        alto = fig.get("alto", .9) * (1 + dv[2] * u)
        cx, cy = fig.get("x", .5) + dv[0] * u, fig.get("y", .5) + dv[1] * u
        h0, w0 = a.shape
        sy = alto * NR / float(h0)
        sx = sy * (SUB * 2.0 / PASO)                           # la muestra es más angosta que alta
        if sy < .5:
            a = cv2.GaussianBlur(a, (0, 0), .4 / sy)
        M = np.float32([[sx, 0, cx * NC * 2 - sx * w0 / 2.0], [0, sy, cy * NR - sy * h0 / 2.0]])
        T = np.maximum(T, cv2.warpAffine(a, M, (NC * 2, NR), flags=cv2.INTER_AREA if sy < 1 else cv2.INTER_LINEAR))
    for pl in tj.get("palabras", []):                          # palabra grande en tipografía, hecha del mismo trazo
        f0 = tj["f"] + pl.get("f", 0)
        if g < f0:
            continue
        alto_px = int(pl.get("alto", .16) * SH)
        k = ("pal", pl["t"], alto_px, pl.get("peso", "Black"))
        if k not in _C:
            al = PE.text_rgba(pl["t"], int(alto_px / .72), pl.get("peso", "Black"), "#ffffff", pl.get("tracking", -.02))[..., 3]
            ys, xs = np.where(al > 20)
            _C[k] = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255.0
        al = _C[k]
        w = int(al.shape[1] * (NC * 2.0 / SW)); h = int(al.shape[0] * (NR / float(SH)))
        tope = int(NC * 2 * pl.get("ancho_max", .9))
        if w > tope:                                           # si no cabe, se achica entera
            h = int(h * tope / float(w)); w = tope
        peq = cv2.resize(al, (max(2, w), max(2, h)), interpolation=cv2.INTER_AREA)
        n = pl.get("n_entra", 10)                              # entra descubriéndose de izquierda a derecha
        cubre = int(peq.shape[1] * min(1.0, (g - f0 + 1) / float(n)))
        peq = peq.copy(); peq[:, cubre:] = 0
        x0 = int(pl.get("x", .06) * NC * 2); y0 = int(pl.get("y", .7) * NR)
        if pl.get("alinea") == "d":
            x0 -= peq.shape[1]
        Y0, Y1, X0, X1 = max(0, y0), min(NR, y0 + peq.shape[0]), max(0, x0), min(NC * 2, x0 + peq.shape[1])
        if Y1 > Y0 and X1 > X0:
            rec = peq[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
            aire = np.zeros((NR, NC * 2), np.float32); aire[Y0:Y1, X0:X1] = rec       # la palabra apaga lo que tiene alrededor
            aire = np.clip(cv2.GaussianBlur(cv2.dilate(aire, np.ones((9, 13), np.uint8)), (0, 0), 9) * 1.4, 0, 1)
            T *= 1 - .8 * aire
            T[Y0:Y1, X0:X1] = np.maximum(T[Y0:Y1, X0:X1], rec * pl.get("luz", .95))
    return T


def _trazo(T, prev, sem, g):
    """De tonos a marcas: nivel de ancho (0–6) y corrimiento lateral de cada sub-renglón de cada barra.
    Mide izquierda y derecha de la celda: la barra se pega al lado más claro, así los bordes siguen la forma."""
    L, Rr = T[:, 0::2], T[:, 1::2]
    t = (L + Rr) * .5
    # contraste dentro de la celda (4 sub-renglones): separa lo claro de lo oscuro sin perder el tono general
    cel = t.reshape(NR // 4, 4, NC)
    m = cel.max(1, keepdims=True)
    cel = np.where(m > .02, (m ** .8) * (cel / np.maximum(m, 1e-3)) ** 1.45, 0)
    t2 = cel.reshape(NR, NC)
    h = ((np.arange(NR)[:, None] * 73856093) ^ (np.arange(NC)[None, :] * 19349663)) & 1023    # textura fija por celda
    nivel = np.clip(t2 * 6.4 + (h / 1023.0 - .5) * .5, 0, 6)
    q = np.round(nivel)
    if prev is not None:                                       # histéresis: la marca anterior se queda si sigue sirviendo
        q = np.where(np.abs(nivel - prev) < .72, prev, q)
    alguno = (m[:, 0, :] > .07) & (q.reshape(NR // 4, 4, NC).max(1) == 0)      # al menos un punto en lo muy tenue
    punto = np.zeros((NR, NC), bool); punto[1::4] = alguno
    bal = np.clip((Rr - L) / np.maximum(L + Rr, .05), -1, 1)
    return q.astype(np.float32), bal, punto


def _estado_trazo(R, tj, g):
    """Marcas de la tarjeta en el cuadro g. La histéresis se reinicia cada 12 cuadros con 12 de arranque, así un cuadro
    suelto y el mismo cuadro dentro del video salen idénticos."""
    ancla = max(tj["f"], (g // 12) * 12 - 12)
    k = ("tz", id(tj), g)
    if k in _C:
        return _C[k]
    kp = ("tz", id(tj), g - 1)
    if g - 1 >= ancla and kp in _C and (g % 12) != 0:
        prev = _C[kp][0]
    else:
        prev = None
        for gg in range(ancla, g):
            prev = _trazo(_tono_tarjeta(R, tj, gg), prev, tj["f"], gg)[0]
    T = _tono_tarjeta(R, tj, g)
    out = _trazo(T, prev, tj["f"], g) + (T,)
    for viejo in [q for q in _C if isinstance(q, tuple) and q[0] == "tz" and q[2] < g - 3]:
        del _C[viejo]
    _C[k] = out
    return out


def _rotulos(tj, g):
    """Letra chica de matriz 5×7 tecleada: devuelve la capa de puntos a tamaño de pantalla."""
    capa = np.zeros((SH, SW), np.float32)
    d, paso = 4, 6
    for rt in tj.get("rotulos", []):
        f0 = tj["f"] + rt.get("f", 0)
        if g < f0:
            continue
        ren = rt["t"] if isinstance(rt["t"], list) else [rt["t"]]
        cpc = rt.get("cpc", 1.0)
        n = int((g - f0) / cpc) + 1
        total = sum(len(l) for l in ren)
        esc = rt.get("escala", 1)
        dd, pp = d * esc, paso * esc
        X, Y = int(rt.get("x", .06) * SW), int(rt.get("y", .08) * SH)
        hecho, cur = 0, None
        for j, linea in enumerate(ren):
            ancho = len(linea) * 6 * pp
            xi = X - ancho if rt.get("alinea") == "d" else X
            for qi, chh in enumerate(linea):
                if hecho >= n:
                    break
                hecho += 1
                cur = (Y + j * 11 * pp, xi + (qi + 1) * 6 * pp)
                if chh == " ":
                    continue
                gl = _glifo(chh.upper())
                vivo = _rnd("rt", f0, hecho, g // 3).rand(*gl.shape) > .04
                for (yy, xx) in zip(*np.where((gl > 0) & vivo)):
                    y0, x0 = Y + j * 11 * pp + (yy - 2) * pp, xi + qi * 6 * pp + xx * pp
                    if 0 <= y0 < SH - dd and 0 <= x0 < SW - dd:
                        capa[y0:y0 + dd, x0:x0 + dd] = rt.get("luz", .85) * (1.3 if hecho == n and n <= total else 1)
        if cur and (n <= total or (g // 7) % 2 == 0) and g - f0 < total * cpc + 40:      # cursor
            y0, x0 = cur[0], cur[1]
            if 0 <= y0 < SH - 7 * pp and 0 <= x0 < SW - 5 * pp:
                capa[y0:y0 + 7 * pp:2, x0:x0 + 4 * pp] = .9
    return capa


def _pinta_tarjeta(R, tj, g, pal):
    """Tarjeta → textura de pantalla (SH × SW × 3, BGR float) todavía sin óptica."""
    q, bal, punto, T = _estado_trazo(R, tj, g)
    hv = _rnd("hv", tj["f"], g // 2).rand(NR, NC).astype(np.float32)           # hervor leve, cada 2 cuadros
    ancho = np.where(q > 0, (.12 + .105 * q) * PASO * (1 + (hv - .5) * .16), 0).astype(np.float32)
    ancho = np.where(punto, PASO * .22, ancho)
    off = bal * (PASO - ancho) * .42
    W2 = np.repeat(np.repeat(ancho, SUB, 0), PASO, 1)
    O2 = np.repeat(np.repeat(off, SUB, 0), PASO, 1)
    W2 = cv2.blur(W2, (1, 3))                                  # el ancho cambia suave a lo largo de la barra
    dx = np.tile(np.arange(PASO, dtype=np.float32) - (PASO - 1) / 2.0, NC)[None, :] - O2
    B = np.clip((W2 * .5 - np.abs(dx)) / 1.1 + .5, 0, 1) * (W2 > .5)
    luzb = np.repeat(np.repeat(.5 + .5 * np.clip(q / 5.0, 0, 1) + punto * .2, SUB, 0), PASO, 1)
    B = B * luzb
    dots = _rotulos(tj, g)
    B = np.maximum(B, dots)
    tono = cv2.resize(np.clip(q / 6.0, 0, 1) ** 1.3, (SW // 4, SH // 4), interpolation=cv2.INTER_AREA)
    tono = np.maximum(tono, cv2.resize(dots, (SW // 4, SH // 4), interpolation=cv2.INTER_AREA) * .5)
    cerca = cv2.resize(cv2.GaussianBlur(tono, (0, 0), 3.2), (SW, SH), interpolation=cv2.INTER_LINEAR)
    lejos = cv2.resize(cv2.GaussianBlur(tono, (0, 0), 24), (SW, SH), interpolation=cv2.INTER_LINEAR)
    campo = np.clip(cerca * 1.05, 0, 1) ** 1.35
    brasa = np.clip(lejos * 2.0 + cerca * .6, 0, 1)
    img = (brasa * (1 - campo))[..., None] * np.float32(pal["brasa"]) + campo[..., None] * np.float32(pal["campo"]) * .82
    nucleo = np.clip((B - .82) / .18, 0, 1)[..., None]                         # el centro de las barras gruesas se quema a blanco
    col = np.float32(pal["barra"]) * (1 - nucleo * .55) + np.float32([225, 246, 255]) * nucleo * .55
    Bc = np.clip(B, 0, 1)[..., None]
    return img * (1 - Bc) + Bc * col


def _pantalla_cine(R, s, g):
    """Textura de la pantalla en el cuadro g, con las transiciones entre tarjetas y el encendido y el quemado final."""
    pal = PALETAS[s.get("paleta", "ambar")]
    tjs = s["tarjetas"]
    act = [t for t in tjs if t["f"] <= g]
    if not act:
        return np.zeros((SH, SW, 3), np.float32), 0.0
    tj = act[-1]
    ant = act[-2] if len(act) > 1 else None
    gq = min(g, s["quema"]) if s.get("quema") is not None else g               # al final la imagen se congela
    img = _pinta_tarjeta(R, tj, gq, pal)
    t = g - tj["f"]
    n = tj.get("n_entra", 14)
    modo = tj.get("entra", "corte")
    luz_extra = 0.0
    yy = np.arange(SH, dtype=np.float32)[:, None]
    if modo == "enciende" and t < n + 10:                      # una línea que se abre, se pasa de luz y asienta
        u = min(1.0, (t + 1) / float(n))
        ab = (SH * .5 + 6) * (u ** 2.4) + 2
        m = np.clip((ab - np.abs(yy - SH / 2)) / 3.0, 0, 1)
        img = img * m[..., None] * min(1.0, .25 + u)
        img += (np.exp(-((yy - SH / 2) / (3 + 40 * (1 - u))) ** 2) * (1 - u) ** 1.5 * 255)[..., None] * np.float32([.6, .9, 1.0])
        luz_extra = .9 * max(0.0, 1 - t / float(n + 10)) ** 2
    elif modo == "barrido" and ant is not None and t < n:      # una línea brillante baja reescribiendo la imagen
        u = (t + 1) / float(n)
        yf = (u * u * (3 - 2 * u)) * (SH + 40) - 20
        vieja = _pinta_tarjeta(R, ant, min(g, ant.get("fin", g)), pal) * (.72 - .3 * u)
        nueva = np.clip((yf - yy) / 6.0, 0, 1)[..., None]
        fresco = np.exp(-np.clip(yf - yy, 0, 1e9) / 90.0) * (yy < yf)          # lo recién escrito brilla más y tiembla
        desp = (np.sin(yy * .35 + g * 2.1) * 5 * fresco).astype(np.int32)[:, 0]
        im2 = img.copy()
        for y in np.nonzero(desp)[0]:
            im2[y] = np.roll(img[y], int(desp[y]), 0)
        img = vieja * (1 - nueva) + im2 * nueva * (1 + .5 * fresco[..., None])
        img += (np.exp(-((yy - yf) / 3.5) ** 2) * 255 + np.exp(-((yy - yf) / 26.0) ** 2) * 70)[..., None] * np.float32([.55, .88, 1.0])
        luz_extra = .25
    elif modo == "rueda" and ant is not None and t < n:        # pierde el vertical: la imagen rueda y llega la siguiente
        u = (t + 1) / float(n)
        e = u * u * (3 - 2 * u)
        vueltas = tj.get("vueltas", 2)
        oy = int((e * vueltas) % 1.0 * (SH + 60))
        fuente = _pinta_tarjeta(R, ant, min(g, ant.get("fin", g)), pal) if e * vueltas < vueltas - 1 + .5 else img
        if e * vueltas >= vueltas - 1 and fuente is not img:
            fuente = img
        lienzo = np.zeros((SH + 60, SW, 3), np.float32)
        lienzo[:SH] = fuente
        img = np.roll(lienzo, oy, 0)[:SH]
        sk = (np.sin(yy / SH * 6 + g) * 10 * (1 - u)).astype(np.int32)[:, 0]    # mientras rueda, la imagen se inclina
        for y in range(0, SH, 4):
            if sk[y]:
                img[y:y + 4] = np.roll(img[y:y + 4], int(sk[y]), 1)
        luz_extra = .15
    q0 = s.get("quema")
    apagado = 1.0
    if q0 is not None and g >= q0:                             # la última imagen se queda quemada y se enfría hacia el rojo
        u = (g - q0) / float(max(1, s.get("n_quema", 40)))
        gris = img.mean(2, keepdims=True)
        frio = gris * np.float32(pal["brasa"]) / 120.0
        k = min(1.0, u * 1.6)
        img = (img * (1 - k) + frio * k) * math.exp(-2.6 * u) * (1 + .5 * math.exp(-u * 30))
        apagado = math.exp(-2.6 * u)
    return img, luz_extra


def _frente_monitor(W_, H_):
    """Frente del monitor (carcasa, marco, foquito y placa) dibujado una vez. Devuelve la base y el rectángulo del vidrio."""
    k = ("mf",)
    if k in _C:
        return _C[k]
    mx, my0, my1 = 150, 120, 210                               # márgenes de la carcasa
    MW, MH = SW + 2 * mx, SH + my0 + my1
    base = np.zeros((MH, MW, 3), np.float32)
    yy, xx = np.mgrid[0:MH, 0:MW].astype(np.float32)
    rr = _rnd("carc")
    ruido = cv2.GaussianBlur(rr.rand(MH, MW).astype(np.float32), (0, 0), 1.2)
    base[:] = np.float32([40, 37, 36]) * (1.08 - .34 * yy / MH)[..., None] + (ruido[..., None] - .5) * 7       # plástico gris cálido
    m = np.zeros((MH, MW), np.uint8)
    cv2.rectangle(m, (60, 50), (MW - 60, MH - 50), 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 26) > 110                  # esquinas redondeadas de la carcasa
    alfa = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)
    # bisel interior en talud: más oscuro, con filo
    bis = np.zeros((MH, MW), np.float32)
    cv2.rectangle(bis, (mx - 46, my0 - 40), (mx + SW + 46, my0 + SH + 40), 1.0, -1)
    bis = cv2.GaussianBlur(bis, (0, 0), 14)
    base = base * (1 - bis[..., None] * .78)
    filo = np.zeros((MH, MW), np.float32)
    cv2.rectangle(filo, (mx - 46, my0 - 40), (mx + SW + 46, my0 + SH + 40), 1.0, 3)
    base += cv2.GaussianBlur(filo, (0, 0), 2.0)[..., None] * 16
    # rejilla de ventilación y placa sin texto
    for j in range(9):
        cv2.line(base, (mx + 40, MH - 120 + j * 7), (mx + 330, MH - 120 + j * 7), (14, 13, 13), 2)
    cv2.rectangle(base, (MW - mx - 250, MH - 118), (MW - mx - 110, MH - 78), (58, 54, 52), -1)
    led = (MW - mx - 60, MH - 98)
    vidrio = np.zeros((MH, MW), np.float32)
    cv2.rectangle(vidrio, (mx, my0), (mx + SW, my0 + SH), 1.0, -1)
    vidrio = cv2.GaussianBlur(vidrio, (0, 0), 18)
    vidrio = np.clip((vidrio - .5) * 12 + .5, 0, 1)            # vidrio de esquinas redondas
    # mapa del vidrio abombado
    gy, gx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    u, w = (gx / SW - .5) * 2, (gy / SH - .5) * 2
    r2 = u * u + w * w
    kb = .034
    mapx = ((u * (1 + kb * r2) / (1 + kb)) * .5 + .5) * SW
    mapy = ((w * (1 + kb * r2) / (1 + kb)) * .5 + .5) * SH
    vin = np.clip(1 - .3 * np.clip(r2 / 2.0, 0, 1) ** 1.2, 0, 1)[..., None]
    refl = np.exp(-(((u + .55) / .16) ** 2 + ((w + .2) / .75) ** 2)) * 9 + np.exp(-(((u + .32) / .05) ** 2 + ((w + .25) / .7) ** 2)) * 5
    refl = refl[..., None] * np.float32([1.5, 1.15, .7])       # ventana lejana reflejada, fría
    _C[k] = dict(base=base, alfa=alfa, vidrio=vidrio[..., None], mx=mx, my0=my0, MW=MW, MH=MH, led=led, mapx=mapx, mapy=mapy, vin=vin, refl=refl, filo=filo)
    return _C[k]


def _proy(W, H, cam, pts):
    """Proyecta puntos del mundo (x derecha, y arriba, z hacia la cámara; el frente del monitor es z = 0 y mide 1 de alto)."""
    yaw, pitch = math.radians(cam["giro"]), math.radians(cam["altura"])
    L = np.float32([cam.get("mx", 0), cam.get("my", 0), 0])
    C = L + cam["dist"] * np.float32([math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch)])
    f = (L - C) / np.linalg.norm(L - C)
    r = np.cross(f, np.float32([0, 1, 0])); r /= np.linalg.norm(r)
    up = np.cross(r, f)
    q = np.float32(pts) - C
    xc, yc, zc = q @ r, q @ up, q @ f
    F = cam.get("focal", 1.5) * min(W, H) * (1.0 if W >= H else 1.25)
    x, y = F * xc / zc, -F * yc / zc
    ro = math.radians(cam.get("ladeo", 0))
    return np.stack([W / 2 + x * math.cos(ro) - y * math.sin(ro), H / 2 + x * math.sin(ro) + y * math.cos(ro)], 1).astype(np.float32), zc


def _camara_en(s, i, W, H):
    v = PE.fmt(W, H) == "v"
    cams = [c for c in s["camaras"] if c["f"] <= i]
    c = cams[-1]
    sig = [x["f"] for x in s["camaras"] if x["f"] > c["f"]]
    fin = sig[0] if sig else s.get("dur", c["f"] + 96)
    u = (i - c["f"]) / float(max(1, fin - c["f"] - 1))
    de, a = (c.get("v", c) if v else c)["de"], (c.get("v", c) if v else c)["a"]
    e = _ease(u, c.get("suave", "io")) if c.get("suave", "lin") != "lin" else u
    cam = {k: de[k] + (a.get(k, de[k]) - de[k]) * e for k in de}
    if v and s.get("cuarto"):                                  # con televisor, en vertical la cámara se aleja para que quepa
        cam["dist"] *= s.get("dist_v", 1.45)
    cam["corte"] = i - c["f"]
    return cam


def _lente(out, g, W, H, S):
    """Lente: destello suave, raya anamórfica, viñeta, franja de color, tono y grano."""
    gy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    gx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
    # ---- lente: destello suave, raya anamórfica, viñeta, franja de color, tono y grano
    alto_luz = np.clip(out - 185, 0, None)
    pq = cv2.resize(alto_luz, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    out += cv2.resize(cv2.GaussianBlur(pq, (0, 0), S * .02 / 8), (W, H), interpolation=cv2.INTER_LINEAR) * .6
    raya = cv2.resize(cv2.GaussianBlur(pq, (0, 0), S * .16 / 8, sigmaY=S * .004 / 8 + .3), (W, H), interpolation=cv2.INTER_LINEAR)
    out += raya * np.float32([1.5, 1.0, .75]) * .55             # raya horizontal fría, como lente anamórfico
    rv = np.clip(gx * gx * .55 + ((gy - .5) * 2) ** 2 * .55, 0, 1)
    out *= 1 - .42 * rv ** 1.4
    dca = max(1, int(S * .0012))
    out[..., 2] = cv2.warpAffine(out[..., 2], np.float32([[1 + dca * 2.0 / W, 0, -dca], [0, 1 + dca * 2.0 / H, -dca]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lum = out.mean(2, keepdims=True)
    out += (1 - np.clip(lum / 60.0, 0, 1)) * np.float32([2.2, 1.2, 0])          # sombras hacia el azul verdoso
    out = 255.0 * (1 - np.exp(-out / 250.0)) * 1.1                             # hombro suave en las luces altas
    rr = _rnd("gc", g)
    gr = cv2.resize(rr.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    out += gr[..., None] * (3.2 - 1.6 * np.clip(lum / 150.0, 0, 1))
    ws = (PE.hash_estable(("gw", g // 2)) % 3 - 1) * .4       # la película respira un pelo en la ventanilla
    out = cv2.warpAffine(out, np.float32([[1, 0, ws], [0, 1, ws * .6]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(out, 0, 255).astype(np.uint8)


def _cine_cuarto(R, s, i, k):
    """Plano: tarjetas [{f, fin, figura {src, mate, in, x, y, alto, deriva}, palabras [{t, x, y, alto, f}], rotulos [{t, x, y, f}],
    entra enciende|barrido|rueda|corte, n_entra}], camaras [{f, de {dist, giro, altura, mx, my, focal, ladeo, foco, apertura}, a {…},
    v {de, a}}], quema (cuadro), n_quema, paleta."""
    W, H = R.W, R.H
    g = i + s.get("desde", 0)
    S = float(min(W, H))
    MF = _frente_monitor(W, H)
    MW, MH, mx, my0 = MF["MW"], MF["MH"], MF["mx"], MF["my0"]
    pant, luz_extra = _pantalla_cine(R, s, g)
    # ---- el vidrio: curvatura, foco propio del tubo, halo, viñeta, banda de refresco y reflejo
    pant = cv2.GaussianBlur(pant, (0, 0), .9)
    peq = cv2.resize(pant, (SW // 8, SH // 8), interpolation=cv2.INTER_AREA)
    pant = pant + cv2.resize(cv2.GaussianBlur(peq, (0, 0), 3.0), (SW, SH)) * (.14 + .4 * luz_extra) + cv2.resize(cv2.GaussianBlur(peq, (0, 0), 14), (SW, SH)) * (.07 + .4 * luz_extra)
    pant[..., 2] = np.roll(pant[..., 2], 1, 1); pant[..., 0] = np.roll(pant[..., 0], -1, 1)
    pant = cv2.remap(pant, MF["mapx"], MF["mapy"], cv2.INTER_LINEAR)
    yb = ((g * .021) % 1.5 - .25) * SH                         # al filmar un tubo se ve pasar la banda de refresco
    fila = 1 + .16 * np.exp(-((np.arange(SH, dtype=np.float32) - yb) / (SH * .07)) ** 2) - .05
    brillo = 1.0 + .03 * math.sin(g * .43) + .02 * math.sin(g * 1.37)
    if PE.hash_estable(("pc", g)) % 9 == 0 and PE.hash_estable(("pc", g - 1)) % 9 != 0:
        brillo *= .86
    pant = pant * fila[:, None, None] * MF["vin"] * brillo + MF["refl"] + 1.2
    frente = MF["base"].copy()
    v0 = frente[my0:my0 + SH, mx:mx + SW]
    a0 = MF["vidrio"][my0:my0 + SH, mx:mx + SW]
    frente[my0:my0 + SH, mx:mx + SW] = v0 * (1 - a0) + pant * a0
    # la pantalla ilumina su propio bisel
    lz = np.zeros((MH // 8, MW // 8, 3), np.float32)
    lz[my0 // 8:my0 // 8 + SH // 8, mx // 8:mx // 8 + SW // 8] = peq
    derr = cv2.resize(cv2.GaussianBlur(lz, (0, 0), 7), (MW, MH), interpolation=cv2.INTER_LINEAR)
    frente += derr * (1 - MF["vidrio"]) * .55
    led = MF["led"]
    cv2.circle(frente, led, 7, (60, 170, 255), -1, cv2.LINE_AA)
    # ---- cámara
    cam = _camara_en(s, i, W, H)
    asp = MW / float(MH)
    esq = np.float32([[-asp / 2, .5, 0], [asp / 2, .5, 0], [asp / 2, -.5, 0], [-asp / 2, -.5, 0]])
    dst, zc = _proy(W, H, cam, esq)
    # foco selectivo: desenfoque según la distancia de cada punto del frente al plano enfocado
    zf = _proy(W, H, cam, [[cam.get("fx", cam.get("mx", 0)), cam.get("fy", cam.get("my", 0)), 0]])[1][0]
    zmap = cv2.resize(np.float32([[zc[0], zc[1]], [zc[3], zc[2]]]), (MW // 8, MH // 8), interpolation=cv2.INTER_LINEAR)
    escala_px = np.linalg.norm(dst[1] - dst[0]) / float(MW)                    # pixeles de salida por pixel del frente
    coc = (cam.get("apertura", .5) * np.abs(zmap - zf) / zmap * .03 + cam.get("foco", 0.0) * .022) * S      # en px de salida
    coc_mf = cv2.resize(coc / max(escala_px, .05), (MW, MH), interpolation=cv2.INTER_LINEAR)[..., None]
    if float(coc_mf.max()) > 1.0:
        f4 = cv2.resize(frente, (MW // 4, MH // 4), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(f4, (0, 0), 1.6), (MW, MH), interpolation=cv2.INTER_LINEAR)     # ~6 px
        b2 = cv2.resize(cv2.GaussianBlur(f4, (0, 0), 5.5), (MW, MH), interpolation=cv2.INTER_LINEAR)     # ~22 px
        b3 = cv2.resize(cv2.GaussianBlur(cv2.resize(f4, (MW // 16, MH // 16), interpolation=cv2.INTER_AREA), (0, 0), 4.5), (MW, MH), interpolation=cv2.INTER_LINEAR)   # ~70 px
        w1 = np.clip(coc_mf / 6.0, 0, 1); w2 = np.clip((coc_mf - 6) / 16.0, 0, 1); w3 = np.clip((coc_mf - 22) / 48.0, 0, 1)
        frente = frente * (1 - w1) + b1 * w1
        frente = frente * (1 - w2) + b2 * w2
        frente = frente * (1 - w3) + b3 * w3 * 1.08            # lo muy desenfocado gana un poco de luz, como bokeh
    src = np.float32([[0, 0], [MW, 0], [MW, MH], [0, MH]])
    Hm = cv2.getPerspectiveTransform(src, dst)
    inter = cv2.INTER_AREA if escala_px < .7 else cv2.INTER_LINEAR
    if escala_px < .7:                                         # al alejarse, primero se suaviza para que las barras no hagan muaré
        frente = cv2.GaussianBlur(frente, (0, 0), .45 / escala_px)
    mon = cv2.warpPerspective(frente, Hm, (W, H), flags=cv2.INTER_LINEAR)
    am = cv2.warpPerspective(MF["alfa"], Hm, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    # ---- cuarto: fondo frío, cuerpo del monitor, mesa con reflejo y la luz ámbar que se derrama
    gy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    gx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
    out = np.float32([16, 11, 6]) * (1.25 - .7 * gy) * (1 - .35 * gx * gx)                 # penumbra azul verdosa
    # luz de ventana con persiana en la pared del fondo: se mueve al revés que la cámara (paralaje)
    px0 = .55 - cam["giro"] * .012 - cam.get("mx", 0) * .2
    py0 = -.35 + cam["altura"] * .012
    zz = 2.2 / max(cam["dist"], .6) + .55
    a_ = (gx - px0) / (.55 * zz) + ((gy - .5) * 2 - py0) / (1.6 * zz)
    b_ = ((gy - .5) * 2 - py0) / (.5 * zz) - (gx - px0) / (2.2 * zz)
    vent = np.exp(-(a_ ** 2 + b_ ** 2) * 1.6) * (.62 + .38 * np.sin(b_ * 17.0))
    out += vent * np.float32([46, 30, 14]) * s.get("ventana", 1.0)
    fondo_m = np.float32([[-asp / 2 * .86, .44, -.75], [asp / 2 * .86, .44, -.75], [asp / 2 * .86, -.46, -.75], [-asp / 2 * .86, -.46, -.75]])
    dstb, _ = _proy(W, H, cam, fondo_m)
    cuerpo = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(cuerpo, cv2.convexHull(np.int32(np.vstack([dst, dstb]))), 255, cv2.LINE_AA)
    cuerpo = (cv2.GaussianBlur(cuerpo, (0, 0), 1.2).astype(np.float32) / 255.0)[..., None]
    out = out * (1 - cuerpo) + np.float32([17, 15, 14]) * cuerpo
    yd = -.5 - .09                                             # altura de la mesa
    zcer = min(cam["dist"] * .55, 1.5)
    mesa_w = np.float32([[-2.6, yd, -.95], [2.6, yd, -.95], [2.6, yd, zcer], [-2.6, yd, zcer]])
    dm, zm = _proy(W, H, cam, mesa_w)
    mesa = np.zeros((H, W), np.uint8)
    if (zm > .05).all():
        cv2.fillConvexPoly(mesa, np.int32(dm), 255, cv2.LINE_AA)
    mesa = (mesa.astype(np.float32) / 255.0)[..., None]
    out = out * (1 - mesa * .96) + (np.float32([24, 19, 15]) * (1.15 - .6 * gy)) * mesa
    canto = np.zeros((H, W), np.float32)                       # canto de la mesa: una línea de luz fría
    if (zm > .05).all():
        cv2.line(canto, tuple(np.int32(dm[3])), tuple(np.int32(dm[2])), 1.0, max(2, int(S * .004)), cv2.LINE_AA)
        out += cv2.GaussianBlur(canto, (0, 0), S * .002)[..., None] * np.float32([42, 34, 26])
        bajo = np.zeros((H, W), np.uint8)                      # debajo del canto, el frente de la mesa en sombra
        cv2.fillConvexPoly(bajo, np.int32([dm[3], dm[2], dm[2] + [0, H], dm[3] + [0, H]]), 255)
        out *= 1 - (bajo.astype(np.float32) / 255.0)[..., None] * .55
    esp = esq.copy(); esp[:, 1] = 2 * yd - esp[:, 1]           # el monitor reflejado en la mesa
    dr, zr = _proy(W, H, cam, esp)
    if (zr > .05).all():
        Hr = cv2.getPerspectiveTransform(src, dr)
        refl = cv2.warpPerspective(cv2.resize(frente, (MW // 4, MH // 4), interpolation=cv2.INTER_AREA), Hr @ np.diag([4.0, 4.0, 1.0]).astype(np.float32), (W, H), flags=cv2.INTER_LINEAR)
        refl = cv2.GaussianBlur(refl, (0, 0), S * .012, sigmaY=S * .03)
        out += refl * mesa * .55
    luzp = cv2.resize(mon * am, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    derrame = cv2.resize(cv2.GaussianBlur(luzp, (0, 0), S * .11 / 16), (W, H), interpolation=cv2.INTER_LINEAR)
    out += derrame * (.3 + .3 * mesa)                         # la pantalla alumbra la pared y la mesa
    out = out * (1 - am) + mon * am
    return _lente(out, g, W, H, S)


def fo_cine(R, s, i, k):
    """Plano a cuadro completo: solo lo que pasa en el vidrio. tarjetas [{f, fin, figura {src, mate, in, x, y, alto, deriva},
    palabras [{t, x, y, alto, f}], rotulos [{t, x, y, f}], entra enciende|barrido|rueda|corte, n_entra}],
    camaras [{f, de {dist, giro, altura, mx, my, apertura, foco, ladeo}, a {…}}], quema, n_quema, paleta."""
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    _dims(W, H, bool(s.get("cuarto")))
    s = _adapta(s, v)
    if s.get("cuarto"):
        return _cine_cuarto(R, s, i, k)
    g = i + s.get("desde", 0)
    S = float(min(W, H))
    V = _vidrio()
    pant, luz_extra = _pantalla_cine(R, s, g)
    # ---- el vidrio: foco propio del tubo, halo, franja de color, curvatura, banda de refresco, viñeta y reflejo
    pant = cv2.GaussianBlur(pant, (0, 0), .8)
    peq = cv2.resize(pant, (SW // 8, SH // 8), interpolation=cv2.INTER_AREA)
    pant = pant + cv2.resize(cv2.GaussianBlur(peq, (0, 0), 3.0), (SW, SH)) * (.14 + .4 * luz_extra) + cv2.resize(cv2.GaussianBlur(peq, (0, 0), 14), (SW, SH)) * (.07 + .4 * luz_extra)
    pant[..., 2] = np.roll(pant[..., 2], 1, 1); pant[..., 0] = np.roll(pant[..., 0], -1, 1)
    pant = cv2.remap(pant, V["mapx"], V["mapy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    yb = ((g * .021) % 1.5 - .25) * SH                         # al filmar un tubo se ve pasar la banda de refresco
    fila = 1 + .14 * np.exp(-((np.arange(SH, dtype=np.float32) - yb) / (SH * .07)) ** 2) - .04
    brillo = 1.0 + .03 * math.sin(g * .43) + .02 * math.sin(g * 1.37)
    if PE.hash_estable(("pc", g)) % 9 == 0 and PE.hash_estable(("pc", g - 1)) % 9 != 0:
        brillo *= .86
    pant = pant * fila[:, None, None] * V["vin"] * brillo + V["refl"] + 1.0
    # ---- cámara sobre el vidrio: el vidrio siempre llena el cuadro
    cam = _camara_en(s, i, W, H)
    asp = SW / float(SH)
    esq = np.float32([[-asp / 2, .5, 0], [asp / 2, .5, 0], [asp / 2, -.5, 0], [-asp / 2, -.5, 0]])
    cam.setdefault("focal", 1.5)
    src = np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]])
    cuadro = np.float32([[[0, 0]], [[W, 0]], [[W, H]], [[0, H]]])
    cam["mx"] = cam.get("mx", 0) * asp                         # mx y my van en fracción de la pantalla (−.5 a .5)
    if "fx" in cam:
        cam["fx"] *= asp
    f0 = cam["focal"]
    for _ in range(140):                                       # nunca se ve la orilla: primero acerca un poco, luego endereza
        dst, zc = _proy(W, H, cam, esq)
        Hm = cv2.getPerspectiveTransform(src, dst)
        q = cv2.perspectiveTransform(cuadro, np.linalg.inv(Hm))[:, 0]
        if (zc > .05).all() and q[:, 0].min() >= 0 and q[:, 0].max() <= SW and q[:, 1].min() >= 0 and q[:, 1].max() <= SH:
            break
        if cam["focal"] < f0 * 1.5:
            cam["focal"] *= 1.03
        else:
            for kk in ("giro", "altura", "mx", "my"):
                cam[kk] = cam.get(kk, 0) * .93
    zf = _proy(W, H, cam, [[cam.get("fx", cam.get("mx", 0)), cam.get("fy", cam.get("my", 0)), 0]])[1][0]
    zmap = cv2.resize(np.float32([[zc[0], zc[1]], [zc[3], zc[2]]]), (SW // 8, SH // 8), interpolation=cv2.INTER_LINEAR)
    escala_px = np.linalg.norm(dst[1] - dst[0]) / float(SW)
    coc = (cam.get("apertura", .5) * np.abs(zmap - zf) / zmap * .03 + cam.get("foco", 0.0) * .022) * S
    coc_t = cv2.resize(coc / max(escala_px, .05), (SW, SH), interpolation=cv2.INTER_LINEAR)[..., None]
    if float(coc_t.max()) > 1.0:                               # foco selectivo: lo que se aleja del plano enfocado se abre en bokeh
        f4 = cv2.resize(pant, (SW // 4, SH // 4), interpolation=cv2.INTER_AREA)
        b1 = cv2.resize(cv2.GaussianBlur(f4, (0, 0), 1.6), (SW, SH), interpolation=cv2.INTER_LINEAR)
        b2 = cv2.resize(cv2.GaussianBlur(f4, (0, 0), 5.5), (SW, SH), interpolation=cv2.INTER_LINEAR)
        b3 = cv2.resize(cv2.GaussianBlur(cv2.resize(f4, (SW // 16, SH // 16), interpolation=cv2.INTER_AREA), (0, 0), 4.5), (SW, SH), interpolation=cv2.INTER_LINEAR)
        w1 = np.clip(coc_t / 6.0, 0, 1); w2 = np.clip((coc_t - 6) / 16.0, 0, 1); w3 = np.clip((coc_t - 22) / 48.0, 0, 1)
        pant = pant * (1 - w1) + b1 * w1
        pant = pant * (1 - w2) + b2 * w2
        pant = pant * (1 - w3) + b3 * w3 * 1.08
    out = cv2.warpPerspective(pant, Hm, (W, H), flags=cv2.INTER_CUBIC if escala_px > 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return _lente(out, g, W, H, S)


SHOTS = {"fo_monitor": fo_monitor, "fo_cine": fo_cine}

GFX = {}
TRANS = {}
POST = {}
