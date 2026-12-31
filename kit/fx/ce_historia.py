"""comic-edit · escenas de HISTORIA (prefijo ce_h_): una mini historieta vertical en tres actos, todo dibujado por código.
Usa ce_base.py, la viñeta de ce_comic.py y el héroe de ce_cenital.py.

Personajes propios (no copies personajes existentes):
  · Villano «la tarea repetitiva»: pila de hojas de cálculo con ojos de cursor, dientes de celdas y brazos de papel continuo.
  · Héroe: el del loop cenital (casco liso con cresta y visor en V), aquí con pose propia y capa.

Escenas (SHOTS):
  ce_h_acecho     gancho: sombra del villano que se alza detrás de una persona recortada + título por palabras
  ce_h_ficha      carta de cómic que gira en 3D: arte, nombre que se estampa y medidor de amenaza (villano o héroe)
  ce_h_crimenes   viñetas que se multiplican (1 → 2 → 4 → 12) con una palabra gigante por golpe
  ce_h_reloj      despertador al que le roban gajos de horas + cajas de narrador + tira de la semana
  ce_h_pero       el villano de cuerpo entero y un haz de luz que entra
  ce_h_kapow      cambio de paleta: el héroe entra volando, estallido con onomatopeya y el villano se deshace en celdas
  ce_h_agente     el héroe de pie con capa, cámara que orbita y confeti de celdas
  ce_h_trabajo    hoja de pendientes que se palomea sola mientras el héroe pasa volando
  ce_h_segundos   cronómetro + palabra gigante con líneas de velocidad
  ce_h_eres_tu    persona real con capa y halo dibujados, palabra gigante DETRÁS de ella
  ce_h_siguenos   palabra gigante + botón que un cursor presiona
  ce_h_cierre     marca + cajas de llamado + héroe de pie
"""
import os, sys, math, random
import numpy as np, cv2
PE = globals().get("PE")

def _mod(nombre, alias):
    if alias not in sys.modules:
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre + ".py")
        sp = importlib.util.spec_from_file_location(alias, p)
        m = importlib.util.module_from_spec(sp); m.PE = PE
        sys.modules[alias] = m; sp.loader.exec_module(m)
    return sys.modules[alias]
B = _mod("ce_base", "ce_base")
CM = _mod("ce_comic", "ce_comic_h")
CZ = _mod("ce_cenital", "ce_cenital_h")
_C = {}

NAR, QUE, NEG, BLA, CRE = "#ff7a1a", "#b8480a", "#0d0806", "#ffffff", "#fff4e6"

def _memo(key, fn, tope=40):
    """Caché chico con desalojo (los sprites animados cambian cada 2 cuadros)."""
    d = _C.setdefault("memo", {})
    if key not in d:
        if len(d) > tope:
            for kk in list(d)[:tope // 2]:
                d.pop(kk)
        d[key] = fn()
    return d[key]

# ----------------------------------------------------------------------------- fondos
def _noche(W, H, cx=.5, cy=.4, r=.8, c1=QUE, c0="#0b0604", celda=13, pot=1.3):
    """Fondo oscuro con luz en trama de puntos (acto del villano)."""
    key = ("noche", W, H, round(cx, 2), round(cy, 2), r, c1, c0, celda, pot)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - cx * W) / (r * W)) ** 2 + ((yy - cy * H) / (r * W)) ** 2)
        g = (np.clip(1 - d, 0, 1) ** pot * 215).astype(np.uint8)
        f = np.full((H, W, 3), B.hexc(c0), np.uint8)
        B.over_color(f, B.hexc(c1), B.trama(cv2.bitwise_not(g), celda))
        _C[key] = f
    return _C[key]

def _piso_puntos(f, color, y0=.62, celda=12, pot=1.2, tope=255):
    """Degradado de puntos que sube desde el borde inferior (piso de cómic)."""
    H, W = f.shape[:2]
    key = ("piso", W, H, y0, celda, pot, tope)
    if key not in _C:
        ramp = np.clip((np.linspace(0, 1, H, dtype=np.float32) - y0) / (1 - y0), 0, 1) ** pot * tope
        _C[key] = B.trama(cv2.bitwise_not(np.repeat(ramp.astype(np.uint8)[:, None], W, 1)), celda)
    B.over_color(f, B.hexc(color), _C[key])

def _sol(f, cx, cy, n, giro, color, alfa=1.0, r0=0.0):
    """Rayos de sol en cuñas (fondo del héroe). giro en radianes."""
    H, W = f.shape[:2]
    m = np.zeros((H, W), np.uint8)
    X, Y, Rm = cx * W, cy * H, math.hypot(W, H) * 1.1
    for k in range(n):
        a0 = giro + 2 * math.pi * k / n; a1 = a0 + math.pi / n
        p = [(X + r0 * W * math.cos(a0), Y + r0 * W * math.sin(a0)), (X + Rm * math.cos(a0), Y + Rm * math.sin(a0)),
             (X + Rm * math.cos(a1), Y + Rm * math.sin(a1)), (X + r0 * W * math.cos(a1), Y + r0 * W * math.sin(a1))]
        cv2.fillPoly(m, [np.array(p, np.int32)], 255, cv2.LINE_AA)
    B.over_color(f, B.hexc(color), m if alfa >= 1 else cv2.multiply(m, float(alfa)))

def _estrella(cx, cy, r, n=14, rot=0.0, hondo=.62, seed=3, ky=1.0):
    """Puntos de un globo de impacto (estrella dentada irregular)."""
    rnd = random.Random(seed); pts = []
    for j in range(n * 2):
        a = rot + math.pi * j / n
        rr = r * (rnd.uniform(.88, 1.12) if j % 2 == 0 else hondo * rnd.uniform(.9, 1.08))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * ky))
    return np.array(pts, np.int32)

def _lineas_vel(f, i, color, n=16, seed=4, ang=0.0, grosor=(3, 9), vel=.22):
    """Líneas de velocidad que cruzan el cuadro (se mueven con i)."""
    H, W = f.shape[:2]
    rnd = random.Random(seed)
    m = np.zeros((H, W), np.uint8)
    ca, sa = math.cos(ang), math.sin(ang)
    for _ in range(n):
        y = rnd.uniform(-.1, 1.1) * H; L = rnd.uniform(.25, .8) * W; g = rnd.randint(*grosor)
        x = ((rnd.uniform(0, 1) - i * vel * rnd.uniform(.7, 1.4)) % 1.6 - .3) * W
        cv2.line(m, (int(x), int(y + x * sa)), (int(x + L * ca), int(y + (x + L) * sa)), 255, g, cv2.LINE_AA)
    B.over_color(f, B.hexc(color), m)

def _confeti(f, i, n=40, seed=9, colores=(BLA, "#111111", "#ffd2ad"), tam=(14, 34), vel=.012, alto=(0.0, 1.0)):
    """Papelitos (celdas del villano) que caen girando."""
    H, W = f.shape[:2]
    rnd = random.Random(seed)
    for _ in range(n):
        x0, y0 = rnd.uniform(0, 1), rnd.uniform(0, 1.2)
        vy, ph, w = rnd.uniform(.6, 1.5) * vel, rnd.uniform(0, 6.28), rnd.uniform(*tam)
        col = B.hexc(rnd.choice(colores)); vr = rnd.uniform(-.35, .35)
        y = ((y0 + vy * i) % 1.2 - .1)
        if not (alto[0] <= y <= alto[1]):
            continue
        x = x0 + .03 * math.sin(ph + i * .11)
        a = ph + i * vr
        hw, hh = w * .5, w * .5 * abs(math.cos(ph * 2 + i * .21)) + 2
        q = np.array([[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]], np.float32)
        rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32)
        q = (q @ rot.T + [x * W, y * H]).astype(np.int32)
        cv2.fillPoly(f, [q], col, cv2.LINE_AA)
        cv2.polylines(f, [q], True, (12, 10, 10), 2, cv2.LINE_AA)

def _sacude(f, dx, dy):
    if dx == 0 and dy == 0:
        return f
    return cv2.warpAffine(f, np.float32([[1, 0, dx], [0, 1, dy]]), (f.shape[1], f.shape[0]), borderMode=cv2.BORDER_REFLECT_101)

def _gira_cuadro(f, s=1.0, rz=0.0, rx=0.0, ry=0.0, fondo=None):
    """Proyecta el cuadro completo como una lámina en 3D (entradas y salidas de página)."""
    H, W = f.shape[:2]
    q = B.quad3d(W, H, W, H, .5, .5, s, rz, rx, ry)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), q)
    if fondo is None:
        return cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    out = np.full_like(f, B.hexc(fondo))
    return cv2.warpPerspective(f, M, (W, H), dst=out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)

# ----------------------------------------------------------------------------- rótulos
def _rotulo(lineas, px, fnt="BlackItalic", fill=BLA, borde="#111111", sombra=None, gro=.075, des=.09, track=0.0,
            puntos=None, justo=False, gap=.12):
    """Texto de cómic con contorno grueso y sombra dura. `lineas` = str o lista (centradas; justo=True las iguala de ancho).
    puntos = hex: trama de puntos de ese color en la mitad baja de las letras. Devuelve (bgr, alfa)."""
    if isinstance(lineas, str):
        lineas = [lineas]
    key = ("rot", tuple(lineas), int(px), fnt, fill, borde, sombra, gro, des, track, puntos, justo, gap)
    if key in _C:
        return _C[key]
    ms = [B.texto_mask(t, px, fnt, track) for t in lineas]
    if justo:
        wmax = max(m.shape[1] for m in ms)
        ms = [cv2.resize(m, (wmax, max(int(m.shape[0] * wmax / m.shape[1]), 2)), interpolation=cv2.INTER_AREA) for m in ms]
    g = max(int(px * gro), 2); d = int(px * des) if sombra else 0; pad = g + 3; gp = int(px * gap)
    w = max(m.shape[1] for m in ms); h = sum(m.shape[0] for m in ms) + gp * (len(ms) - 1)
    base = np.zeros((h + 2 * pad + d, w + 2 * pad + d), np.uint8)
    y = pad
    for m in ms:
        x = pad + (w - m.shape[1]) // 2
        base[y:y + m.shape[0], x:x + m.shape[1]] = m; y += m.shape[0] + gp
    bd = cv2.dilate(base, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, 2 * g + 1)))
    bd = cv2.GaussianBlur(bd, (0, 0), .8)
    a = bd.copy()
    bgr = np.full(base.shape + (3,), B.hexc(borde), np.uint8)
    if sombra:
        sh = B.desplaza(bd, d, d)
        bgr[:] = B.hexc(sombra)
        a = cv2.max(a, sh)
        B.over_color(bgr, B.hexc(borde), bd)
    B.over_color(bgr, B.hexc(fill), base)
    if puntos:
        ramp = np.clip((np.linspace(0, 1, base.shape[0], dtype=np.float32) - .35) / .6, 0, 1) * 235
        dots = B.trama(cv2.bitwise_not(np.repeat(ramp.astype(np.uint8)[:, None], base.shape[1], 1)), max(px / 11, 6))
        B.over_color(bgr, B.hexc(puntos), cv2.bitwise_and(dots, base))
    _C[key] = (bgr, a)
    return _C[key]

def _pon(f, spr, cx, cy, s=1.0, rz=0.0, rx=0.0, ry=0.0):
    B.pon_caja(f, spr, cx, cy, rz, s, rx, ry)

def _pop(i, f0, n=5, de=.55):
    """Escala de aparición con rebote (0 si aún no toca)."""
    if i < f0:
        return 0.0
    return de + (1 - de) * B.ease((i - f0) / float(n), "back")

def _caja(txt, px, fill=BLA, texto="#111111", borde="#111111", sombra="#111111", fnt="ExtraBold", track=.03):
    """Caja de narrador: relleno plano, borde, sombra dura y texto de color independiente. txt = str o lista de líneas."""
    lineas = [txt] if isinstance(txt, str) else list(txt)
    key = ("cajah", tuple(lineas), int(px), fill, texto, borde, sombra, fnt, track)
    if key in _C:
        return _C[key]
    px = int(px)
    ms = [B.texto_mask(t, px, fnt, track) for t in lineas]
    tw = max(m.shape[1] for m in ms); lh = int(px * 1.08)
    p, b, sh = int(px * .46), max(int(px * .09), 3), int(px * .16)
    w, h = tw + 2 * p + 2 * b, lh * len(ms) + int(1.1 * p) + 2 * b
    bgr = np.zeros((h + sh + 8, w + sh + 8, 3), np.uint8); a = np.zeros((h + sh + 8, w + sh + 8), np.uint8)
    rnd = random.Random(PE.hash_estable(tuple(lineas)) & 0xffff)
    j = lambda: rnd.uniform(-3, 3)
    box = np.array([[4 + j(), 4 + j()], [4 + w + j(), 4 + j()], [4 + w + j(), 4 + h + j()], [4 + j(), 4 + h + j()]], np.int32)
    cv2.fillPoly(a, [box + sh], 255, cv2.LINE_AA); cv2.fillPoly(bgr, [box + sh], B.hexc(sombra), cv2.LINE_AA)
    cv2.fillPoly(a, [box], 255, cv2.LINE_AA); cv2.fillPoly(bgr, [box], B.hexc(fill), cv2.LINE_AA)
    cv2.polylines(bgr, [box], True, B.hexc(borde), b, cv2.LINE_AA); cv2.polylines(a, [box], True, 255, b, cv2.LINE_AA)
    for n, m in enumerate(ms):
        x0 = 4 + b + p + (tw - m.shape[1]) // 2; y0 = 4 + b + int(.55 * p) + n * lh + (lh - m.shape[0]) // 2
        roi = bgr[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
        B.over(roi, np.full_like(roi, B.hexc(texto)), m)
    _C[key] = (bgr, a)
    return _C[key]

def _cajas(f, cajas, i, H):
    """Dibuja la lista [{txt, x, y, f, rz, px, fill, texto, sombra, hasta}] con rebote de entrada."""
    for c in cajas or []:
        if i < c.get("f", 0) or i >= c.get("hasta", 10 ** 6):
            continue
        box = _caja(c["txt"], c.get("px", .034) * H, c.get("fill", BLA), c.get("texto", "#111111"), c.get("borde", "#111111"), c.get("sombra", "#111111"), c.get("fnt", "ExtraBold"))
        _pon(f, box, c["x"], c["y"], _pop(i, c.get("f", 0)), c.get("rz", -4))

# ----------------------------------------------------------------------------- villano «la tarea repetitiva» (diseño propio)
MW, MH = 1300, 1150
X0 = MW // 2
PAL_V = {
    "oscuro": {"papel": "#c2500f", "papel2": "#8a360a", "papel3": "#a8440c", "tinta": "#0b0604", "linea": "#6a2a06", "celda": "#ff7a1a",
               "cab": "#1c0d06", "ojo": "#ffffff", "halo": "#ff7a1a", "diente": "#ffe9d6", "hueco": "#0b0604"},
    "claro": {"papel": "#fff4e6", "papel2": "#e6d0b6", "papel3": "#f3e2cd", "tinta": "#111111", "linea": "#c9b29a", "celda": "#ffb47a",
              "cab": "#111111", "ojo": "#ffffff", "halo": "#ff7a1a", "diente": "#ffffff", "hueco": "#111111"},
}
_CURSOR = [(0, 0), (0, 1.0), (.27, .76), (.44, 1.16), (.60, 1.09), (.43, .70), (.74, .70)]

def _rotp(pts, cx, cy, deg):
    a = math.radians(deg); c, s_ = math.cos(a), math.sin(a)
    p = np.asarray(pts, np.float32) - [cx, cy]
    return np.stack([p[:, 0] * c - p[:, 1] * s_ + cx, p[:, 0] * s_ + p[:, 1] * c + cy], 1)

def _hoja(img, al, cx, cy, w, h, deg, papel, tinta, gro=8, cab=0.0, filas=0, cols=0, celdas=(), linea=None, cab_color=None, hoyos=False):
    """Hoja de cálculo girada: relleno, encabezado, cuadrícula, celdas pintadas y contorno de tinta. Devuelve L(u, v) -> punto."""
    def L(u, v):
        return _rotp([[cx + (u - .5) * w, cy + (v - .5) * h]], cx, cy, deg)[0]
    def Q(u0, v0, u1, v1):
        return np.array([L(u0, v0), L(u1, v0), L(u1, v1), L(u0, v1)], np.int32)
    q = Q(0, 0, 1, 1)
    cv2.fillPoly(img, [q], B.hexc(papel), cv2.LINE_AA); cv2.fillPoly(al, [q], 255, cv2.LINE_AA)
    for (c, r, col) in celdas:
        cv2.fillPoly(img, [Q(c / cols, cab + (1 - cab) * r / filas, (c + 1) / cols, cab + (1 - cab) * (r + 1) / filas)], B.hexc(col), cv2.LINE_AA)
    if linea:
        lc = B.hexc(linea)
        for r in range(1, filas):
            v = cab + (1 - cab) * r / filas
            cv2.line(img, tuple(int(x) for x in L(0, v)), tuple(int(x) for x in L(1, v)), lc, 3, cv2.LINE_AA)
        for c in range(1, cols):
            cv2.line(img, tuple(int(x) for x in L(c / cols, cab)), tuple(int(x) for x in L(c / cols, 1)), lc, 3, cv2.LINE_AA)
    if cab > 0:
        cv2.fillPoly(img, [Q(0, 0, 1, cab)], B.hexc(cab_color or tinta), cv2.LINE_AA)
    if hoyos:                                                       # papel continuo: perforaciones en los dos bordes
        n = max(int(w / 34), 3)
        for k in range(n):
            for v in (.14, .86):
                p = L((k + .5) / n, v)
                cv2.circle(img, (int(p[0]), int(p[1])), max(int(h * .055), 3), B.hexc(tinta), -1, cv2.LINE_AA)
    cv2.polylines(img, [q], True, B.hexc(tinta), gro, cv2.LINE_AA); cv2.polylines(al, [q], True, 255, gro, cv2.LINE_AA)
    return L

def _monstruo(tick=0, pal="oscuro", boca=.5, mira=(0.0, 0.0), enojo=1.0, silueta=False, brazos=1.0, golpe=0.0):
    """Sprite (bgr, alfa) MW×MH del villano. tick = reloj a 12 fps (vaivén con periodo de 24). boca 0–1 (abierta),
    mira = desvío de los cursores (−1..1), silueta = solo sombra con ojos encendidos, golpe 0–1 = cara de susto."""
    key = ("mon", tick % 24, pal, round(boca, 2), round(mira[0], 1), round(mira[1], 1), round(enojo, 1), silueta, round(brazos, 1), round(golpe, 1))
    def haz():
        P = PAL_V[pal]
        img = np.zeros((MH, MW, 3), np.uint8); al = np.zeros((MH, MW), np.uint8)
        w1, w2 = math.sin(2 * math.pi * tick / 24), math.cos(2 * math.pi * tick / 24)
        rnd = random.Random(7)
        T = P["tinta"]
        # pila de hojas al pie
        for (x, y, w, h, d) in [(-210, 1040, 330, 160, -13), (220, 1048, 340, 160, 10), (5, 1072, 420, 130, 3)]:
            _hoja(img, al, X0 + x, y, w, h, d + w1, P["papel2"], T, 8, .22, 3, 4, (), P["linea"], P["cab"])
        # hojas de atrás, abanicadas
        _hoja(img, al, X0 - 45, 610 + 4 * w2, 600, 800, -11 + 2.5 * w1, P["papel2"], T, 9, .08, 9, 4,
              [(rnd.randrange(4), rnd.randrange(9), P["papel3"]) for _ in range(8)], P["linea"], P["cab"])
        _hoja(img, al, X0 + 48, 618 - 4 * w1, 600, 800, 10 - 2.5 * w2, P["papel3"], T, 9, .08, 9, 4,
              [(rnd.randrange(4), rnd.randrange(9), P["papel2"]) for _ in range(8)], P["linea"], P["cab"])
        # brazos de papel continuo con garra de sobre
        for lado in (-1, 1):
            p0 = np.array([X0 + lado * 290, 610.0])
            a1 = math.radians(14 + 7 * w1 * lado + 22 * brazos); a2 = math.radians(66 + 8 * w2 + 20 * brazos)
            p1 = p0 + 200 * np.array([lado * math.cos(a1), -math.sin(a1)])
            p2 = p1 + 185 * np.array([lado * math.cos(a2), -math.sin(a2)])
            for (a, b) in ((p0, p1), (p1, p2)):
                c = (a + b) / 2; d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                _hoja(img, al, c[0], c[1], float(np.linalg.norm(b - a)) + 50, 96, d, P["papel"], T, 8, 0, 1, 5, (), P["linea"], hoyos=True)
            hd = -lado * (18 + 8 * w2)
            hc = (p2[0], p2[1] - 30)
            Lh = lambda u, v, hc=hc, hd=hd: _rotp([[hc[0] + (u - .5) * 190, hc[1] + (v - .5) * 136]], hc[0], hc[1], hd)[0]
            bu = 1.0 if lado < 0 else 0.0
            for k in range(3):                                      # tres garras hacia el centro
                v0, v1 = .04 + k * .33, .30 + k * .33
                tri = np.array([Lh(bu, v0), Lh(bu - lado * .62, (v0 + v1) / 2 + .16), Lh(bu, v1)], np.int32)
                cv2.fillPoly(img, [tri], B.hexc(P["diente"]), cv2.LINE_AA); cv2.fillPoly(al, [tri], 255, cv2.LINE_AA)
                cv2.polylines(img, [tri], True, B.hexc(T), 8, cv2.LINE_AA); cv2.polylines(al, [tri], True, 255, 8, cv2.LINE_AA)
            Lh2 = _hoja(img, al, hc[0], hc[1], 190, 136, hd, P["papel3"], T, 9)
            cv2.polylines(img, [np.array([Lh2(0, 0), Lh2(.5, .58), Lh2(1, 0)], np.int32)], False, B.hexc(T), 7, cv2.LINE_AA)
        # hoja del frente: la cara
        fx, fy, fw, fh, fd = X0, 585 + 6 * w1, 610, 760, 2.2 * w2
        celdas = [(rnd.randrange(4), rnd.randrange(9), P["celda"] if rnd.random() < .45 else P["papel3"]) for _ in range(9)]
        # cuernos: esquinas dobladas
        Lf = lambda u, v: _rotp([[fx + (u - .5) * fw, fy + (v - .5) * fh]], fx, fy, fd)[0]
        for lado in (-1, 1):
            u = lambda x: .5 + lado * x
            tri = np.array([Lf(u(.50), .02), Lf(u(.62), -.20), Lf(u(.22), .02)], np.int32)
            cv2.fillPoly(img, [tri], B.hexc(P["papel2"]), cv2.LINE_AA); cv2.fillPoly(al, [tri], 255, cv2.LINE_AA)
            cv2.polylines(img, [tri], True, B.hexc(T), 9, cv2.LINE_AA); cv2.polylines(al, [tri], True, 255, 9, cv2.LINE_AA)
        _hoja(img, al, fx, fy, fw, fh, fd, P["papel"], T, 10, .085, 9, 4, celdas, P["linea"], P["cab"])
        for c in range(4):                                          # letras de columna en el encabezado (rayitas)
            p = Lf((c + .5) / 4, .043)
            cv2.line(img, (int(p[0] - 16), int(p[1])), (int(p[0] + 16), int(p[1])), B.hexc(P["papel"]), 6, cv2.LINE_AA)
        if silueta:
            img[:] = B.hexc("#060302")
        # cuencas (celdas negras inclinadas) + cejas
        ojos = []
        for lado in (-1, 1):
            u = lambda x: .5 + lado * x
            caida = .075 * enojo * (1 - golpe) - .05 * golpe
            soc = np.array([Lf(u(.07), .245 + caida), Lf(u(.43), .235 - caida * .6), Lf(u(.43), .43), Lf(u(.07), .43)], np.int32)
            cv2.fillPoly(img, [soc], B.hexc(P["hueco"]), cv2.LINE_AA)
            if not silueta:
                ceja = np.array([Lf(u(.03), .215 + caida * 1.5), Lf(u(.47), .165 - caida * 1.3), Lf(u(.47), .215 - caida * 1.3), Lf(u(.03), .275 + caida * 1.5)], np.int32)
                cv2.fillPoly(img, [ceja], B.hexc(T), cv2.LINE_AA)
            ojos.append(Lf(u(.25) + mira[0] * .05, .345 + mira[1] * .03))
        # cursores: los ojos
        esc = 118 * (1 + .25 * golpe)
        for lado, c in zip((-1, 1), ojos):
            pts = np.array([[(-lado) * (x - .30) * esc + c[0], (y - .55) * esc + c[1]] for x, y in _CURSOR], np.float32)
            pts = _rotp(pts, c[0], c[1], fd - lado * 12).astype(np.int32)
            cv2.polylines(img, [pts], True, B.hexc(P["halo"]), 16, cv2.LINE_AA)
            cv2.fillPoly(img, [pts], B.hexc(P["ojo"] if not silueta else "#ffd9b8"), cv2.LINE_AA)
            cv2.polylines(img, [pts], True, B.hexc(P["halo"]), 4, cv2.LINE_AA)
        # boca con dientes de celdas
        bt, bb = .585 - .03 * golpe, .585 + .075 + .215 * boca
        mouth = np.array([Lf(.12, bt + .03), Lf(.88, bt + .03), Lf(.82, bb), Lf(.18, bb)], np.int32)
        cv2.fillPoly(img, [mouth], B.hexc(P["hueco"]), cv2.LINE_AA)
        n = 7; th = min(.075, (bb - bt) * .42)
        dc = B.hexc(P["diente"] if not silueta else "#8a360a")
        for k in range(n):
            u0 = .15 + (.70 / n) * k + .012; u1 = u0 + .70 / n - .024
            if k % 2 == 0:
                tq = np.array([Lf(u0, bt + .03), Lf(u1, bt + .03), Lf(u1, bt + .03 + th), Lf(u0, bt + .03 + th)], np.int32)
            else:
                k2 = (bb - bt - .03)
                tq = np.array([Lf(u0 + .012, bb - th), Lf(u1 - .012, bb - th), Lf(u1 - .02, bb), Lf(u0 + .02, bb)], np.int32)
            cv2.fillPoly(img, [tq], dc, cv2.LINE_AA)
            if not silueta:
                cv2.polylines(img, [tq], True, B.hexc(T), 5, cv2.LINE_AA)
        if not silueta:
            cv2.polylines(img, [mouth], True, B.hexc(T), 8, cv2.LINE_AA)
            # sombra propia rayada del lado derecho (da el dibujo a pluma)
            lado_s = cv2.bitwise_and(al, cv2.bitwise_not(B.desplaza(al, -46, -30)))
            ray = B.rayado(np.full((MH, MW), 120, np.uint8), 11, -40, fase=(tick * 3) % 11)
            B.over_color(img, B.hexc(T), cv2.multiply(cv2.bitwise_and(ray, lado_s), .85))
        return img, al
    return _memo(key, haz)

def _escala_spr(spr, s):
    bgr, a = spr
    if abs(s - 1) < 1e-3:
        return bgr, a
    it = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR
    return cv2.resize(bgr, None, fx=s, fy=s, interpolation=it), cv2.resize(a, None, fx=s, fy=s, interpolation=it)

def _deshace(f, spr, cx, cy, p, seed=5, n=13, origen=(.2, .8), fuerza=1.0, grav=.55, solo_vuelo=False):
    """Dibuja el sprite centrado en (cx, cy) fracción, partido en celdas que salen volando según p (0 = entero, 1 = ido).
    origen = punto del sprite (fracción) donde pegó el golpe: las celdas cercanas salen primero y todas huyen de él."""
    H, W = f.shape[:2]
    bgr, a = spr
    h, w = a.shape
    x0, y0 = cx * W - w / 2, cy * H - h / 2
    cw = w / n; nr = int(math.ceil(h / cw))
    rnd = random.Random(seed)
    for r in range(nr):
        for c in range(n):
            xa, ya = int(c * cw), int(r * cw); xb, yb = int((c + 1) * cw), min(int((r + 1) * cw), h)
            jx, jy, jr = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.random()
            if yb <= ya or not a[ya:yb, xa:xb].any():
                continue
            ux, uy = (c + .5) / n, (r + .5) / nr
            dist = math.hypot(ux - origen[0], uy - origen[1])
            ret = min(dist * .55 + jr * .18, .8)
            u = B.clamp((p - ret) / (1 - ret)) if p > 0 else 0.0
            if u >= 1 or (solo_vuelo and u <= 0):
                continue
            dx = dy = 0.0; sc = 1.0
            if u > 0:
                vx, vy = (ux - origen[0]) / (dist + .05) + jx * .5, (uy - origen[1]) / (dist + .05) + jy * .5
                dx = vx * u * W * .55 * fuerza; dy = vy * u * W * .55 * fuerza + grav * u * u * H * .35
                sc = 1 - .4 * u
            pb, pa = bgr[ya:yb, xa:xb], a[ya:yb, xa:xb]
            if sc < .98:
                nw, nh = max(int((xb - xa) * sc), 2), max(int((yb - ya) * sc), 2)
                pb = cv2.resize(pb, (nw, nh), interpolation=cv2.INTER_AREA); pa = cv2.resize(pa, (nw, nh), interpolation=cv2.INTER_AREA)
            B.pega(f, np.ascontiguousarray(pb), np.ascontiguousarray(pa), x0 + xa + dx, y0 + ya + dy)

# ----------------------------------------------------------------------------- héroe (el de ce_cenital) con pose y capa
PAL_H = {
    "blanco": {"figura": "#ffffff", "tinta": "#000000", "visor": "#ff7a1a", "acento": "#111111", "botas": True, "capa": "#111111", "forro": "#ff7a1a"},
    "negro": {"figura": "#1a1a1a", "tinta": "#000000", "visor": "#ff7a1a", "acento": "#ff7a1a", "botas": True, "capa": "#ff7a1a", "forro": "#ffffff"},
    "naranja": {"figura": "#ff7a1a", "tinta": "#000000", "visor": "#ffffff", "acento": "#ffffff", "botas": True, "capa": "#ffffff", "forro": "#ffd2ad"},
}

def _pose(nombre, t=0.0):
    """Piezas 3D del héroe (mismo formato que ce_cenital.esqueleto; la cabeza no se mueve de (.03, 0, 1.76))."""
    r = .012 * math.sin(t * 2.2)
    P = []
    if nombre == "vuelo":
        piernas = [((0, -.115, .92), (.10, -.13, .52), (-.02, -.13, .12)), ((0, .115, .92), (.26, .13, .62), (.02, .13, .30))]
        brazos = [((.02, -.30, 1.38), (.16, -.34, 1.64), (.30, -.33, 1.93)), ((.02, .30, 1.38), (-.10, .40, 1.14), (.08, .34, .96))]
    else:                                                           # «jarras»: de pie, puños a la cintura
        piernas = [((0, l * .115, .92), (.02, l * .20, .50), (0, l * .27, .07)) for l in (-1, 1)]
        brazos = [((.02, l * .30, 1.38 + r), (-.04, l * .52, 1.14 + r), (.07, l * .25, .99)) for l in (-1, 1)]
    for cad, rod, pie in piernas:
        P += [("cap", cad, rod, .105, "pierna"), ("cap", rod, pie, .085, "pierna"), ("cap", pie, (pie[0] + .16, pie[1], pie[2] - .02), .07, "bota")]
    P += [("esf", (0, 0, .95), None, .19, "torso"), ("cap", (0, 0, 1.02), (.02, 0, 1.32 + r), .185, "torso"),
          ("cap", (.02, -.20, 1.38 + r), (.02, .20, 1.38 + r), .145, "torso")]
    for hom, cod, man in brazos:
        P += [("cap", hom, cod, .085, "brazo"), ("cap", cod, man, .072, "brazo"), ("esf", man, None, .09, "guante")]
    P += [("cap", (.02, 0, 1.46), (.03, 0, 1.56), .09, "torso"),
          ("esf", (.03, 0, 1.76), None, .245, "casco"), ("esf", (-.03, 0, 1.78), None, .235, "casco")]
    return P

def _heroe(tick=0, pose="jarras", az=25.0, el=-6.0, dist=4.2, pal="blanco", tam=(900, 1200), mira_z=1.02, capa=1.0, t=0.0, foco=1.25):
    """Sprite (bgr, alfa) del héroe con capa. az/el/dist = cámara (az 0 = de frente); capa = largo relativo (0 = sin capa)."""
    key = ("her", tick, pose, round(az, 1), round(el, 1), round(dist, 2), pal, tam, mira_z, capa, foco)
    def haz():
        W, H = tam
        P = PAL_H[pal]
        cam = CZ.Cam(W, H, az, el, dist, (0, 0, mira_z), foco, .5, .5)
        f = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), np.uint8)
        if capa > 0:
            n = 8; ph = t * 5.0
            vuelo = pose == "vuelo"
            top = [(-.07, -.27, 1.47), (-.10, 0, 1.50), (-.07, .27, 1.47)]
            zb = 1.47 - (1.02 if not vuelo else 1.35) * capa
            bot = []
            for k in range(n + 1):
                y = (.72 if not vuelo else .52) * (1 - 2 * k / n)
                bot.append((-.34 - .14 * math.sin(ph + k * 1.1) - (.25 if vuelo else 0), y * (1 + .08 * math.sin(ph * .7 + k)), zb + .07 * math.sin(ph * 1.3 + k * 1.7)))
            xs, ys, _ = cam.p(np.array(top + bot))
            poly = np.stack([xs, ys], 1).astype(np.int32)
            cv2.fillPoly(f, [poly], B.hexc(P["capa"]), cv2.LINE_AA); cv2.fillPoly(al, [poly], 255, cv2.LINE_AA)
            # pliegues: líneas del cuello a cada onda, en el color del forro
            xt, yt, _ = cam.p(np.array([(-.09, 0, 1.49)]))
            for k in range(1, n, 2):
                cv2.line(f, (int(xt[0] + (xs[3 + k] - xt[0]) * .25), int(yt[0] + (ys[3 + k] - yt[0]) * .25)), (int(xs[3 + k]), int(ys[3 + k])),
                         B.hexc(P["forro"]), max(int(W * .006), 3), cv2.LINE_AA)
            g = max(int(W * .009), 5)
            cv2.polylines(f, [poly], True, B.hexc(P["tinta"]), g, cv2.LINE_AA); cv2.polylines(al, [poly], True, 255, g, cv2.LINE_AA)
            if P["capa"] in ("#111111", "#000000"):                 # capa negra: filo claro para que se lea sobre fondos oscuros
                cv2.polylines(f, [poly], True, B.hexc(P["forro"]), 3, cv2.LINE_AA)
        m = CZ.dibuja_heroe(f, cam, P, 0.0, tick, {"piezas": _pose(pose, t), "trazo": .0075})
        return f, cv2.max(al, m)
    return _memo(key, haz)

# ----------------------------------------------------------------------------- despertador
def _reloj(tam=900, minuto=0.0, hora=0.0, cara=CRE, tinta="#111111", acento=NAR, robadas=0, hueco="#0b0604", campanas=True):
    """Sprite (bgr, alfa) de un despertador de cómic. minuto/hora en vueltas (0–1). robadas = gajos de hora que ya faltan."""
    key = ("rel", tam, round(minuto, 3), round(hora, 3), cara, tinta, acento, robadas, hueco, campanas)
    def haz():
        S = tam; c = S // 2; cy = int(S * .54); r = int(S * .40)
        f = np.zeros((S, S, 3), np.uint8); al = np.zeros((S, S), np.uint8)
        T, A = B.hexc(tinta), B.hexc(acento)
        def ambos(fn):
            fn(f, True); fn(al, False)
        if campanas:
            for sg in (-1, 1):
                bc = (int(c + sg * r * .62), int(cy - r * .86))
                cv2.line(f, (int(c + sg * r * .45), int(cy + r * .86)), (int(c + sg * r * .70), int(cy + r * 1.10)), T, int(S * .035), cv2.LINE_AA)
                cv2.line(al, (int(c + sg * r * .45), int(cy + r * .86)), (int(c + sg * r * .70), int(cy + r * 1.10)), 255, int(S * .035), cv2.LINE_AA)
                cv2.ellipse(f, bc, (int(r * .30), int(r * .22)), sg * 35, 180, 360, T, -1, cv2.LINE_AA)
                cv2.ellipse(al, bc, (int(r * .30) + 4, int(r * .22) + 4), sg * 35, 180, 360, 255, -1, cv2.LINE_AA)
                cv2.ellipse(f, bc, (int(r * .30) - 12, int(r * .22) - 12), sg * 35, 180, 360, A, -1, cv2.LINE_AA)
            cv2.line(f, (c, int(cy - r)), (c, int(cy - r * 1.22)), T, int(S * .03), cv2.LINE_AA)
            cv2.line(al, (c, int(cy - r)), (c, int(cy - r * 1.22)), 255, int(S * .03), cv2.LINE_AA)
            cv2.circle(f, (c, int(cy - r * 1.22)), int(S * .03), T, -1, cv2.LINE_AA); cv2.circle(al, (c, int(cy - r * 1.22)), int(S * .03), 255, -1, cv2.LINE_AA)
        cv2.circle(al, (c, cy), r + int(S * .035), 255, -1, cv2.LINE_AA)
        cv2.circle(f, (c, cy), r + int(S * .035), T, -1, cv2.LINE_AA)
        cv2.circle(f, (c, cy), r, B.hexc(cara), -1, cv2.LINE_AA)
        cv2.circle(f, (c, cy), int(r * .90), A, max(int(S * .008), 3), cv2.LINE_AA)
        for k in range(12):
            a = math.radians(k * 30 - 90); g = int(S * (.02 if k % 3 == 0 else .011))
            cv2.line(f, (int(c + r * .76 * math.cos(a)), int(cy + r * .76 * math.sin(a))), (int(c + r * .86 * math.cos(a)), int(cy + r * .86 * math.sin(a))), T, g, cv2.LINE_AA)
        for k, tx in ((0, "12"), (3, "3"), (6, "6"), (9, "9")):
            a = math.radians(k * 30 - 90)
            tm = B.texto_mask(tx, int(S * .085), "Black")
            B.pega(f, T, tm, c + r * .58 * math.cos(a) - tm.shape[1] / 2, cy + r * .58 * math.sin(a) - tm.shape[0] / 2)
        for k in range(robadas):                                    # gajos robados: hueco oscuro con borde punteado
            a0, a1 = k * 30 - 90, (k + 1) * 30 - 90
            pts = [(c, cy)] + [(c + (r - 2) * math.cos(math.radians(a)), cy + (r - 2) * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 8)]
            cv2.fillPoly(f, [np.array(pts, np.int32)], B.hexc(hueco), cv2.LINE_AA)
            for a in (a0, a1):
                for q in np.linspace(.08, .96, 8):
                    cv2.circle(f, (int(c + r * q * math.cos(math.radians(a))), int(cy + r * q * math.sin(math.radians(a)))), max(int(S * .005), 2), A, -1, cv2.LINE_AA)
        for (v, L, g) in ((hora, .46, .034), (minuto, .72, .022)):
            a = 2 * math.pi * v - math.pi / 2
            cv2.line(f, (int(c - r * .10 * math.cos(a)), int(cy - r * .10 * math.sin(a))), (int(c + r * L * math.cos(a)), int(cy + r * L * math.sin(a))), T, int(S * g), cv2.LINE_AA)
        cv2.circle(f, (c, cy), int(S * .028), T, -1, cv2.LINE_AA); cv2.circle(f, (c, cy), int(S * .014), A, -1, cv2.LINE_AA)
        return f, al
    return _memo(key, haz)

def _gajo(tam, k, cara=CRE, tinta="#111111"):
    """Gajo de una hora (30°) suelto, para animar el robo. Sprite (bgr, alfa) del mismo tamaño que el reloj."""
    key = ("gajo", tam, k, cara)
    if key not in _C:
        S = tam; c = S // 2; cy = int(S * .54); r = int(S * .40)
        f = np.zeros((S, S, 3), np.uint8); al = np.zeros((S, S), np.uint8)
        pts = [(c, cy)] + [(c + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(k * 30 - 90, (k + 1) * 30 - 90, 8)]
        q = np.array(pts, np.int32)
        cv2.fillPoly(f, [q], B.hexc(cara), cv2.LINE_AA); cv2.fillPoly(al, [q], 255, cv2.LINE_AA)
        cv2.polylines(f, [q], True, B.hexc(tinta), int(S * .014), cv2.LINE_AA); cv2.polylines(al, [q], True, 255, int(S * .014), cv2.LINE_AA)
        ys, xs = np.where(al > 0)
        _C[key] = (np.ascontiguousarray(f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]), np.ascontiguousarray(al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]),
                   ((xs.min() + xs.max()) / 2 / S, (ys.min() + ys.max()) / 2 / S))
    return _C[key]

def _cursor_spr(px, fill=BLA, borde="#111111", sombra=NAR):
    key = ("cur", int(px), fill, borde, sombra)
    if key not in _C:
        S = int(px * 1.5)
        f = np.zeros((S, S, 3), np.uint8); al = np.zeros((S, S), np.uint8)
        g = max(int(px * .08), 3)
        pts = np.array([[x * px + g * 2, y * px + g * 2] for x, y in _CURSOR], np.int32)
        if sombra:
            cv2.fillPoly(f, [pts + int(px * .09)], B.hexc(sombra), cv2.LINE_AA); cv2.fillPoly(al, [pts + int(px * .09)], 255, cv2.LINE_AA)
            cv2.polylines(f, [pts + int(px * .09)], True, B.hexc(sombra), g, cv2.LINE_AA); cv2.polylines(al, [pts + int(px * .09)], True, 255, g, cv2.LINE_AA)
        cv2.fillPoly(f, [pts], B.hexc(fill), cv2.LINE_AA); cv2.fillPoly(al, [pts], 255, cv2.LINE_AA)
        cv2.polylines(f, [pts], True, B.hexc(borde), g, cv2.LINE_AA); cv2.polylines(al, [pts], True, 255, g, cv2.LINE_AA)
        _C[key] = (f, al)
    return _C[key]

def _sobre(w, papel=CRE, tinta="#111111"):
    key = ("sobre", int(w), papel)
    if key not in _C:
        h = int(w * .66); g = max(int(w * .045), 3)
        f = np.zeros((h + 2 * g, w + 2 * g, 3), np.uint8); al = np.zeros((h + 2 * g, w + 2 * g), np.uint8)
        cv2.rectangle(f, (g, g), (g + w, g + h), B.hexc(papel), -1); cv2.rectangle(al, (0, 0), (w + 2 * g, h + 2 * g), 255, -1)
        cv2.rectangle(f, (g, g), (g + w, g + h), B.hexc(tinta), g)
        cv2.polylines(f, [np.array([[g, g], [g + w // 2, g + int(h * .58)], [g + w, g]], np.int32)], False, B.hexc(tinta), g, cv2.LINE_AA)
        _C[key] = (f, al)
    return _C[key]

def _palomita(f, cx, cy, tam, color, gro):
    pts = np.array([[cx - tam * .45, cy], [cx - tam * .12, cy + tam * .36], [cx + tam * .52, cy - tam * .42]], np.int32)
    cv2.polylines(f, [pts], False, color, gro, cv2.LINE_AA)


# ============================================================================= ESCENAS
def _recorte(R, s, t, w, h, sujeto=("#140805", "#ffe2cc"), contorno=BLA, gro=.014, sombra=None):
    """Persona recortada (bgr, alfa) con su contorno, del tamaño w×h."""
    fr, mt = CM._persona(R, s, t, w, h, s.get("zoom", 1.0), s.get("cx", .5), s.get("cy", .5), s.get("flip", False))
    out = np.zeros((h, w, 3), np.uint8)
    co = B.contorno(mt, gro * h)
    if sombra:
        so = B.desplaza(co, int(.03 * w), int(-.012 * h))
        B.over_color(out, B.hexc(sombra), so); co2 = cv2.max(co, so)
    else:
        co2 = co
    B.over_color(out, B.hexc(contorno), co)
    B.over(out, CM._duotono(fr, *sujeto), mt)
    return out, co2

# ----------------------------------------------------------------------------- 1. gancho: la sombra que acecha
def ce_h_acecho(R, s, i, k):
    """Claves: src, matte, in, cx, cy, zoom (persona al pie), alto_persona (fracción), titulo [{txt, f, px, grande}], y_titulo, sube (cuadros)."""
    W, H = R.W, R.H
    tick = i // 2
    p = i / max(s["dur"] - 1, 1)
    f = _noche(W, H, .5, .30, .9, QUE, "#0b0604", 13).copy()
    u = B.ease(i / float(s.get("sube", 16)), "out")
    lat = .5 + .5 * math.sin(i * .9) * (1 if i % 11 < 2 else 0)      # parpadeo de la luz
    spr = _monstruo(tick, "oscuro", .30 + .25 * abs(math.sin(i * .21)), (0, 1), 1.0, True, .25 + .75 * u)
    _pon(f, spr, .5, .345 + .13 * (1 - u) - .012 * p, 1.02 + .05 * p, 0)
    # resplandor de los ojos (solo naranjas muy vivos)
    hot = cv2.inRange(f, (0, 100, 230), (120, 255, 255))
    B.brillo(f, cv2.merge([cv2.multiply(hot, .15), cv2.multiply(hot, .5), hot]), 34, .9 + .3 * lat)
    ph = int(s.get("alto_persona", .37) * H)
    rec, ra = _recorte(R, s, i / R.fps, W, ph, ("#120704", "#f6c29a"), NAR, .016)
    if i % 11 < 2:
        rec = cv2.convertScaleAbs(rec, alpha=.72)
    B.over(f[H - ph:H], rec, ra)
    # título por palabras (solo aquí, en el gancho)
    y = s.get("y_titulo", .50) * H
    for ln in s.get("titulo", []):
        g = ln.get("grande")
        px = ln.get("px", .11 if g else .034) * H
        spr = _rotulo(ln["txt"], px, "Black" if g else "ExtraBold", NAR if g else BLA, "#0b0604", BLA if g else None, .07 if g else .11, .06)
        sc = _pop(i, ln.get("f", 0), 5, .5 if g else .7)
        if sc > 0:
            dx = (random.Random(i).uniform(-10, 10) if g and i - ln["f"] < 5 else 0) / W
            _pon(f, spr, .5 + dx, (y + spr[1].shape[0] / 2) / H, sc, ln.get("rz", -3 if g else 0))
        y += spr[1].shape[0] + (.012 if g else .008) * H
    return f

# ----------------------------------------------------------------------------- 2. carta de cómic (villano o héroe)
CW, CH = 840, 1260
PAL_C = {
    "villano": {"papel": "#170c07", "filo": NAR, "banda": NAR, "titulo": "#0b0604", "placa": CRE, "nombre": "#0b0604", "texto": CRE, "pip": NAR, "pip0": "#3a1a0a", "tinta": "#050302"},
    "heroe": {"papel": "#ffffff", "filo": "#111111", "banda": "#111111", "titulo": "#ffffff", "placa": NAR, "nombre": "#111111", "texto": "#111111", "pip": "#111111", "pip0": "#e9e2d8", "tinta": "#111111"},
}

def _carta_base(c):
    key = ("cbase", c.get("paleta", "villano"), c.get("titulo"), c.get("num"), c.get("medidor"))
    if key not in _C:
        P = PAL_C[c.get("paleta", "villano")]
        T = B.hexc(P["tinta"])
        g = np.full((CH, CW, 3), B.hexc(P["papel"]), np.uint8)
        cv2.rectangle(g, (0, 0), (CW - 1, CH - 1), T, 22)
        cv2.rectangle(g, (17, 17), (CW - 18, CH - 18), B.hexc(P["filo"]), 6)
        cv2.rectangle(g, (40, 40), (CW - 40, 158), B.hexc(P["banda"]), -1); cv2.rectangle(g, (40, 40), (CW - 40, 158), T, 7)
        tm = B.texto_mask(c.get("titulo", "VILLANO"), 76, "Black", .10)
        B.pega(g, B.hexc(P["titulo"]), tm, 72, 99 - tm.shape[0] / 2)
        if c.get("num"):
            cv2.circle(g, (CW - 104, 99), 44, B.hexc(P["titulo"]), -1, cv2.LINE_AA)
            nm = B.texto_mask(c["num"], 40, "Black")
            B.pega(g, B.hexc(P["banda"]), nm, CW - 104 - nm.shape[1] / 2, 99 - nm.shape[0] / 2)
        lm = B.texto_mask(c.get("medidor", "NIVEL DE AMENAZA"), 36, "ExtraBold", .10)
        B.pega(g, B.hexc(P["texto"]), lm, 62, 1046)
        _C[key] = g
    return _C[key]

def _carta(R, c, i, tick):
    """Dibuja la carta (CH×CW). c: paleta, titulo, num, arte 'villano'|'heroe', nombre [l1, l2], f_nombre [f1, f2],
    medidor, f_medidor, pips, sello {txt, f}, tacha (cuadro en que se tacha el arte)."""
    P = PAL_C[c.get("paleta", "villano")]
    T = B.hexc(P["tinta"])
    g = _carta_base(c).copy()
    ax0, ay0, ax1, ay1 = 40, 178, CW - 40, 818
    aw, ah = ax1 - ax0, ay1 - ay0
    if c.get("arte", "villano") == "villano":
        art = _noche(aw, ah, .5, .45, .62, QUE, "#0b0604", 10, 1.1).copy()
        boca = c.get("boca", .35) + .25 * abs(math.sin(i * .25))
        spr = _escala_spr(_monstruo(tick, "oscuro", boca, (math.sin(i * .11), .4)), ah * 1.02 / MH)
        B.pega(art, spr[0], spr[1], aw / 2 - spr[1].shape[1] / 2, ah * .53 - spr[1].shape[0] / 2 + 4 * math.sin(i * .3))
    else:
        art = np.full((ah, aw, 3), B.hexc(NAR), np.uint8)
        _sol(art, .5, .42, 12, i * .012, "#ff9a47")
        spr = _heroe(tick, "jarras", 22 + 10 * math.sin(i * .05), -10, 2.5, "blanco", (760, 640), 1.42, 1.0, tick / 12.0)
        B.pega(art, spr[0], spr[1], aw / 2 - 380, ah - 640 + 6)
    tc = None                                            # prohibido tachar
    if tc is not None and i >= tc:
        u = B.ease((i - tc) / 4.0, "out")
        for (a_, b_) in (((.08, .10), (.92, .90)), ((.92, .10), (.08, .90))):
            e = (int(aw * (a_[0] + (b_[0] - a_[0]) * u)), int(ah * (a_[1] + (b_[1] - a_[1]) * u)))
            cv2.line(art, (int(aw * a_[0]), int(ah * a_[1])), e, (17, 17, 17), 58, cv2.LINE_AA)
            cv2.line(art, (int(aw * a_[0]), int(ah * a_[1])), e, (255, 255, 255), 34, cv2.LINE_AA)
    g[ay0:ay1, ax0:ax1] = art
    cv2.rectangle(g, (ax0, ay0), (ax1, ay1), T, 8)
    # placa del nombre: las líneas se estampan en su cuadro
    py0, py1 = 838, 1012
    cv2.rectangle(g, (40, py0), (CW - 40, py1), B.hexc(P["placa"]), -1); cv2.rectangle(g, (40, py0), (CW - 40, py1), T, 8)
    nom, fn = c.get("nombre", ["LA TAREA", "REPETITIVA"]), c.get("f_nombre", [0, 0])
    vis = [t for t, f0 in zip(nom, fn) if i >= f0]
    if vis:
        lh = (py1 - py0 - 30) / len(nom)
        for n, t in enumerate(nom):
            if i < fn[n]:
                continue
            tm = B.texto_mask(t, 200, "Black", .01)
            sc = min((CW - 220) / tm.shape[1], (lh - 14) / tm.shape[0], .62)
            e = 1 + .35 * (1 - B.clamp((i - fn[n]) / 3.0))               # estampado: llega grande y asienta
            tm = cv2.resize(tm, None, fx=sc * e, fy=sc * e, interpolation=cv2.INTER_AREA)
            B.pega(g, B.hexc(P["nombre"]), tm, CW / 2 - tm.shape[1] / 2, py0 + 15 + lh * (n + .5) - tm.shape[0] / 2)
    else:
        for n in range(3):
            tm = B.texto_mask("?", 110, "Black")
            B.pega(g, B.hexc(P["nombre"]), tm, CW / 2 - tm.shape[1] / 2 + (n - 1) * 110, (py0 + py1) / 2 - tm.shape[0] / 2 + 6 * math.sin(i * .5 + n))
    # medidor de celdas
    n_p = c.get("pips", 5); fm = c.get("f_medidor", 0)
    on = int(B.clamp((i - fm) / float(c.get("paso", 3)) / n_p + 1e-6, 0, 1) * n_p + (1 if i >= fm else 0)) if i >= fm else 0
    on = min(on, n_p)
    for n in range(n_p):
        x0 = 62 + n * 104; y0 = 1104
        act = n < on
        nuevo = act and n == on - 1 and (i - fm) % max(c.get("paso", 3), 1) < 2 and on < n_p + 1
        d = 8 if nuevo else 0
        cv2.rectangle(g, (x0 - d, y0 - d), (x0 + 84 + d, y0 + 84 + d), B.hexc(P["pip"] if act else P["pip0"]), -1)
        cv2.rectangle(g, (x0 - d, y0 - d), (x0 + 84 + d, y0 + 84 + d), T, 7)
    se = c.get("sello")
    if se and i >= se.get("f", 0):
        sp = _rotulo(se["txt"], 62, "BlackItalic", P["pip"], P["tinta"], None, .09)
        e = _pop(i, se["f"], 4, 1.6)
        sp = _escala_spr(sp, e)
        B.pega(g, sp[0], sp[1], CW - 56 - sp[1].shape[1], 1062 - sp[1].shape[0] / 2)
    return g

def ce_h_ficha(R, s, i, k):
    """Carta de cómic que entra girando en 3D, flota y sale. Claves: carta {…ver _carta}, fondo 'noche'|'claro', entra (cuadros),
    sale 'izq'|'voltea'|None, sale_n, escala, x, y, cajas [{txt, x, y, f, rz, px, fill, texto}], rayos (bool)."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2
    c = s["carta"]
    claro = s.get("fondo", "noche") == "claro"
    if claro:
        f = np.full((H, W, 3), B.hexc(CRE), np.uint8)
        _sol(f, .5, .45, 14, -i * .008, "#ffe6d0")
        _piso_puntos(f, NAR, .60, 12, 1.3)
    else:
        f = _noche(W, H, .5, .44, .95, QUE, "#0b0604", 13).copy()
        m = B.rayos_estallido(W, H, .5, .44, 12, 0, 11, 4, giro=.004 * i, escala=.6)
        B.over_color(f, B.hexc("#ff7a1a"), cv2.multiply(m, .55))
    g = _carta(R, c, i, tick)
    en, sn = s.get("entra", 9), s.get("sale_n", 5)
    u = B.ease(i / float(en), "back") if en else 1.0
    ry = -88 * (1 - u) if i < en else 5 * math.sin((i - en) * .16)
    rz = s.get("rz", -3) + 1.5 * math.sin(i * .11); rx = 6 + 2 * math.sin(i * .13)
    x, y = s.get("x", .5), s.get("y", .46) + .006 * math.sin(i * .2)
    sc = s.get("escala", .64) * H / CH * (.9 + .1 * min(u, 1)) * (1 + .03 * i / dur)
    q_out = B.clamp((i - (dur - sn)) / float(sn)) if s.get("sale") else 0
    blur = 0
    if q_out > 0 and s["sale"] == "izq":
        e = B.ease(q_out, "in"); x -= 1.25 * e; rz -= 22 * e; blur = e
    elif q_out > 0 and s["sale"] == "voltea":
        ry = 96 * B.ease(q_out, "in"); sc *= 1 + .12 * q_out
    q = B.quad3d(CW, CH, W, H, x, y, sc, rz, rx, ry, foco=1.2)
    wb, wa = B.warp_capa(g, np.full((CH, CW), 255, np.uint8), q, W, H)
    sh = cv2.GaussianBlur(B.desplaza(wa, int(.022 * W), int(.02 * H)), (0, 0), 14)
    B.over_color(f, (0, 0, 0) if not claro else (40, 70, 150), cv2.multiply(sh, .6 if not claro else .35))
    B.over(f, wb, wa)
    if blur > .05:
        f = PE.dir_blur(f, W * .10 * blur, 0)
    _cajas(f, s.get("cajas"), i, H)
    return f

# ----------------------------------------------------------------------------- 3. los crímenes: viñetas que se multiplican
_REJ = {1: [(.08, .13, .92, .76)],
        2: [(.08, .06, .92, .46), (.08, .50, .92, .90)],
        4: [(.05, .09, .49, .49), (.51, .09, .95, .49), (.05, .51, .49, .91), (.51, .51, .95, .91)]}
_REJ[12] = [(.025 + c * .32, .02 + r * .2425, .025 + c * .32 + .31, .02 + r * .2425 + .235) for r in range(4) for c in range(3)]

def ce_h_crimenes(R, s, i, k):
    """Viñetas que se multiplican con una palabra gigante por golpe.
    Claves: golpes [{f, txt (str o líneas), n (1|2|4|12), x, y, rz, px, fill, sombra}], personas [{src, matte, in, cx, cy, zoom}],
            fondos [hex | 'bn'], cada (2), sobres (índice del golpe con sobres volando)."""
    W, H = R.W, R.H
    gs = s["golpes"]
    b = max([n for n, g in enumerate(gs) if i >= g["f"]] or [0])
    g = gs[b]; li = i - g["f"]
    fin = gs[b + 1]["f"] if b + 1 < len(gs) else s["dur"]
    cada = s.get("cada", 2); t = (i // cada * cada) / R.fps
    pers = s["personas"]; fondos = s.get("fondos", [QUE, "#35150a", NAR])
    f = _noche(W, H, .5, .5, 1.1, "#5a2408", "#0b0604", 15).copy()
    rects = _REJ[g.get("n", 1)]
    r0 = rects[0]
    cache = {}
    paso = 1.0 if len(rects) <= 4 else .55
    for j, r in enumerate(rects):
        fj = j * paso
        if li < fj:
            continue
        u = B.ease((li - fj) / 5.0, "out") if j > 0 else 1.0
        e = _pop(li, fj, 5, .8) if j == 0 else 1.0
        rr = [r0[q] + (r[q] - r0[q]) * u for q in range(4)] if j > 0 else list(r)
        pw, ph = int((r[2] - r[0]) * W), int((r[3] - r[1]) * H)
        pj = j % len(pers); vuelta = j // len(pers)
        fo = fondos[(j + b) % len(fondos)]
        ck = (pj, pw, ph, fo)
        if ck not in cache:
            v = dict(pers[pj]); v.update({"fondo": fo, "celda": max(pw // 46, 8), "osc": .16, "contorno": [BLA], "grosor": .016,
                                          "sujeto": ["#140805", "#ffe2cc"], "gamma": .8})
            cache[ck] = CM._vineta(R, v, t, pw, ph)
        im = cache[ck]
        if vuelta % 2:
            im = cv2.flip(im, 1)
        x0 = (rr[0] + rr[2]) / 2 * W - pw * e / 2; y0 = (rr[1] + rr[3]) / 2 * H - ph * e / 2
        if e != 1.0:
            im = cv2.resize(im, (max(int(pw * e), 2), max(int(ph * e), 2)), interpolation=cv2.INTER_AREA)
        hh, ww = im.shape[:2]
        if g.get("n", 1) == 1:                                      # montón de copias detrás (pista de «copia»)
            for d in (2, 1):
                o = int(d * 20 * B.clamp(li / 6.0))
                cv2.rectangle(f, (int(x0) + o, int(y0) + o), (int(x0) + ww + o, int(y0) + hh + o), B.hexc("#1a0d06"), -1)
                cv2.rectangle(f, (int(x0) + o, int(y0) + o), (int(x0) + ww + o, int(y0) + hh + o), B.hexc(NAR), 6)
        B.pega(f, im, np.full((hh, ww), 255, np.uint8), x0, y0)
        cv2.rectangle(f, (int(x0), int(y0)), (int(x0) + ww, int(y0) + hh), B.hexc(CRE), 10)
        cv2.rectangle(f, (int(x0) + 6, int(y0) + 6), (int(x0) + ww - 6, int(y0) + hh - 6), (10, 8, 8), 4)
    p = li / max(fin - g["f"] - 1, 1)
    f = _gira_cuadro(f, 1.0 + .05 * p, g.get("giro", [-2.2, 2.0, -1.6, 0.8][b % 4]) * (1 - .4 * p), fondo=None)
    if s.get("sobres") == b:
        sp = _sobre(int(W * .17))
        rnd = random.Random(21)
        for n in range(7):
            y = rnd.uniform(.12, .9); v = rnd.uniform(.07, .11); x = -.25 + v * (li - n * .8) + rnd.uniform(0, .2)
            if -.2 < x < 1.2:
                _pon(f, sp, x, y - .04 * math.sin(x * 4 + n), rnd.uniform(.7, 1.15), -14 + 28 * rnd.random() + li * 2)
    lineas = g["txt"] if isinstance(g["txt"], list) else [g["txt"]]
    spr = _rotulo(lineas, g.get("px", .12) * H, g.get("fnt", "BlackItalic"), g.get("fill", BLA), "#0b0604", g.get("sombra", NAR), .075, .085, justo=len(lineas) > 1)
    if spr[1].shape[1] > W * .93:
        spr = _escala_spr(spr, W * .93 / spr[1].shape[1])
    sc = 1.0 if li >= 5 else 1.55 - .55 * B.ease(li / 5.0, "out")
    _pon(f, spr, g.get("x", .5), g.get("y", .8), sc * (1 + .03 * p), g.get("rz", -6))
    if li < 2:
        f = cv2.addWeighted(f, .7, np.full_like(f, B.hexc(NAR)), .3, 0)
    return f

# ----------------------------------------------------------------------------- 4. el reloj al que le roban horas
def ce_h_reloj(R, s, i, k):
    """Claves: f_roba, f_semana, cajas [...], dias (str de iniciales), paso (cuadros por hora robada), max (horas)."""
    W, H = R.W, R.H
    tick = i // 2
    f = _noche(W, H, .44, .40, .9, QUE, "#0b0604", 13).copy()
    fr_, paso, mx = s.get("f_roba", 12), s.get("paso", 5), s.get("max", 7)
    rob = min(max((i - fr_) // paso + 1, 0), mx) if i >= fr_ else 0
    # el villano asoma arriba a la derecha y se come los gajos
    come = i >= fr_
    mon = _escala_spr(_monstruo(tick, "oscuro", (.85 if come and (i // 3) % 2 == 0 else .45), (-1, 1), 1.0, False, .2), .50 * W / 1000)
    boca = (.80, .165)
    _pon(f, mon, .80, .115 + .008 * math.sin(i * .4), 1.0, 10)
    S = 900; sc = .80 * W / S
    tiem = .12 * i
    listos = sum(1 for n in range(rob) if i - (fr_ + n * paso) >= 8)
    rl = _reloj(S, (i * .09) % 1.0, (.55 + i * .0075) % 1.0, robadas=rob)
    cxr, cyr = .44 + (.006 * math.sin(i * 2.1) if come else 0), .44
    rz = (3.5 * math.sin(i * 1.3) if come else 1.5 * math.sin(i * .5))
    _pon(f, rl, cxr, cyr, sc, rz)
    for n in range(rob):                                            # gajos en vuelo hacia la boca
        age = i - (fr_ + n * paso)
        if 0 <= age < 8:
            gb, ga, (ux, uy) = _gajo(S, n)
            u = B.ease(age / 8.0, "in")
            x0 = cxr + (ux - .5) * S * sc / W; y0 = cyr + (uy - .5) * S * sc / H
            x = x0 + (boca[0] - x0) * u; y = y0 + (boca[1] - y0) * u - .05 * math.sin(math.pi * u)
            _pon(f, (gb, ga), x, y, sc * (1 - .6 * u), 40 * u)
    _cajas(f, s.get("cajas"), i, H)
    dias = s.get("dias", "LMMJVSD"); fs = s.get("f_semana", 30)
    if i >= fs - 4:
        n = len(dias); lado = int(W * .105); gap = int(W * .018)
        x0 = (W - n * lado - (n - 1) * gap) // 2; y0 = int(s.get("y_dias", .835) * H)
        a = B.clamp((i - (fs - 4)) / 4.0)
        for d in range(n):
            x = x0 + d * (lado + gap); yy = y0 + int((1 - a) * 60)
            cv2.rectangle(f, (x, yy), (x + lado, yy + lado), B.hexc(CRE), -1); cv2.rectangle(f, (x, yy), (x + lado, yy + lado), (8, 6, 6), 7)
            tm = B.texto_mask(dias[d], int(lado * .52), "Black")
            B.pega(f, (17, 17, 17), tm, x + lado / 2 - tm.shape[1] / 2, yy + lado / 2 - tm.shape[0] / 2)
            if i >= fs + d * 2:
                e = B.clamp((i - fs - d * 2) / 2.0)
                for (pa, pb) in (((.12, .12), (.88, .88)), ((.88, .12), (.12, .88))):
                    cv2.line(f, (int(x + lado * pa[0]), int(yy + lado * pa[1])), (int(x + lado * (pa[0] + (pb[0] - pa[0]) * e)), int(yy + lado * (pa[1] + (pb[1] - pa[1]) * e))),
                             B.hexc(NAR), 14, cv2.LINE_AA)
    return f

# ----------------------------------------------------------------------------- 5. «pero…»: el villano entero y la luz que entra
def ce_h_pero(R, s, i, k):
    """Claves: f_luz, cajas [...], escala [de, a]."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2; p = i / max(dur - 1, 1)
    f = _noche(W, H, .5, .42, 1.0, QUE, "#0b0604", 13).copy()
    fl = s.get("f_luz", dur // 2)
    lu = B.ease((i - fl) / max(dur - fl - 1, 1), "in") if i >= fl else 0.0
    if lu > 0:                                                      # haz que entra desde abajo a la izquierda
        m = np.zeros((H, W), np.uint8)
        a0 = math.radians(-52); ha = math.radians(3 + 30 * lu)
        L = 3 * H
        pts = np.array([[-.05 * W, 1.05 * H], [-.05 * W + L * math.cos(a0 - ha), 1.05 * H + L * math.sin(a0 - ha)],
                        [-.05 * W + L * math.cos(a0 + ha), 1.05 * H + L * math.sin(a0 + ha)]], np.int32)
        cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
        B.over_color(f, B.hexc(NAR), cv2.multiply(B.desplaza(m, 30, -30), .9))
        B.over_color(f, B.hexc("#fff4e6"), m)
    e0, e1 = s.get("escala", [.84, .93])
    spr = _monstruo(tick, "oscuro", .9 - .5 * lu, (-lu, lu * 1.0 + (1 - lu) * .3), 1.0, False, 1.0 - .8 * lu, lu)
    _pon(f, spr, .5 + .03 * lu, .44 - .01 * p, (e0 + (e1 - e0) * p) * W / 1000, 2 * math.sin(i * .25) + 5 * lu)
    _cajas(f, s.get("cajas"), i, H)
    if lu > .55:
        f = cv2.addWeighted(f, 1 - (lu - .55) * 1.6, np.full_like(f, 255), (lu - .55) * 1.6, 0)
    return f

# ----------------------------------------------------------------------------- 6. ¡kapow!
def ce_h_kapow(R, s, i, k):
    """Claves: impacto (cuadro), txt, fnt, villano [x, y], escala_villano, heroe_de [x, y], heroe_a [x, y], escala_heroe, rz_heroe."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2
    fi = s.get("impacto", 5)
    vx, vy = s.get("villano", [.55, .37])
    f = np.full((H, W, 3), B.hexc(NAR), np.uint8)
    _sol(f, vx, vy, 16, i * .02, "#ff9d4d")
    _piso_puntos(f, BLA, .72, 13, 1.4, 200)
    post = i - fi
    pd = B.clamp(post / max(dur - fi, 1) * .86) if post > 0 else 0.0
    mon = _escala_spr(_monstruo(tick, "claro", .9, (-1, 1), 1.0, False, .1 if post < 0 else 1.0, 1.0), s.get("escala_villano", .78) * W / 1000)
    emp = B.ease(post / 6.0, "out") * .05 if post > 0 else 0
    if post < 1:
        _deshace(f, mon, vx + emp, vy - emp * .5, 0, 5, 14, (.18, .82), 1.25)
    h0, h1 = s.get("heroe_de", [-.2, 1.05]), s.get("heroe_a", [.33, .68])
    if post < 0:
        u = B.ease(i / float(fi), "in")
        hx, hy = h0[0] + (h1[0] - h0[0]) * u, h0[1] + (h1[1] - h0[1]) * u
    else:
        u2 = B.ease(post / max(dur - fi, 1), "out")
        hx, hy = h1[0] + .035 * u2, h1[1] - .03 * u2
    if post >= 0:
        e = _pop(i, fi, 4, .3)
        r = .43 * W * e * (1 + .012 * post)
        st = _estrella(vx * W, vy * H, r, 13, .2 + .01 * post, .64, 3, 1.0)
        st2 = _estrella(vx * W + 18, vy * H + 20, r * 1.04, 13, .2 + .01 * post, .64, 3, 1.0)
        cv2.fillPoly(f, [st2], (17, 17, 17), cv2.LINE_AA)
        cv2.fillPoly(f, [st], (255, 255, 255), cv2.LINE_AA); cv2.polylines(f, [st], True, (17, 17, 17), 12, cv2.LINE_AA)
        if post >= 1:
            _deshace(f, mon, vx + emp, vy - emp * .5, pd, 5, 14, (.3, .7), 2.3, .4, True)
        sp = _rotulo(s.get("txt", "¡KAPOW!"), .15 * H, s.get("fnt", "Bangers"), NAR, "#111111", "#111111", .06, .07, .03, puntos="#ffd0a0")
        if sp[1].shape[1] > r * 1.42:
            sp = _escala_spr(sp, r * 1.42 / sp[1].shape[1])
        _pon(f, sp, vx, vy, e * (1 + .015 * post), -11)
    # estela y héroe
    m = np.zeros((H, W), np.uint8)
    ax, ay = h0[0] * W, h0[1] * H; bx, by = hx * W, (hy + .06) * H
    Ld = math.hypot(bx - ax, by - ay) + 1e-6; nx, ny = -(by - ay) / Ld, (bx - ax) / Ld
    for (o, g) in ((-.16, 26), (-.05, 44), (.07, 34), (.18, 18)):
        cv2.line(m, (int(ax + nx * o * W), int(ay + ny * o * W)), (int(bx + nx * o * W * .8), int(by + ny * o * W * .8)), 255, g, cv2.LINE_AA)
    B.over_color(f, (255, 255, 255), cv2.multiply(m, .9 if post < 3 else max(.9 - .12 * (post - 3), 0)))
    her = _heroe(tick, "vuelo", 62, 4, 2.9, "blanco", (900, 1200), 1.02, 1.0, tick / 12.0)
    _pon(f, her, hx, hy, s.get("escala_heroe", .92) * W / 900, s.get("rz_heroe", 38))
    if 0 <= post < 5:
        rnd = random.Random(i)
        f = _sacude(f, int(rnd.uniform(-1, 1) * 22 * (1 - post / 5)), int(rnd.uniform(-1, 1) * 22 * (1 - post / 5)))
    if post == 0:
        f = cv2.addWeighted(f, .45, np.full_like(f, 255), .55, 0)
    return f

# ----------------------------------------------------------------------------- 7. el agente: héroe de pie
def ce_h_agente(R, s, i, k):
    """Claves: cajas [...], az [de, a], paleta ('blanco'|'negro'|'naranja'), fondo, rayos, escala, y, entra, confeti."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2; p = i / max(dur - 1, 1)
    f = np.full((H, W, 3), B.hexc(s.get("fondo", NAR)), np.uint8)
    _sol(f, .5, .40, 14, -i * .012, s.get("rayos", "#ff9d4d"))
    _piso_puntos(f, s.get("piso", BLA), .68, 13, 1.25)
    if s.get("confeti", True):
        _confeti(f, i, 22, 9, (BLA, "#111111", "#ffe2cc"), (18, 40), .016)
    a0, a1 = s.get("az", [40, 12])
    her = _heroe(tick, "jarras", a0 + (a1 - a0) * B.ease(p, "out"), -9, 2.75, s.get("paleta", "blanco"), (900, 1200), 1.0, 1.0, tick / 12.0)
    en = s.get("entra", 6)
    u = B.ease(i / float(en), "back") if i < en else 1.0
    _pon(f, her, .5, s.get("y", .48) + .42 * (1 - u), s.get("escala", 1.2) * W / 900 * (1 + .03 * p), 0)
    if s.get("confeti", True):
        _confeti(f, i, 16, 31, (BLA, "#111111"), (26, 54), .022)
    _cajas(f, s.get("cajas"), i, H)
    return f

# ----------------------------------------------------------------------------- 8. el trabajo se hace solo
def ce_h_trabajo(R, s, i, k):
    """Hoja de pendientes que se palomea sola. Claves: titulo, filas [txt], f0 (primer palomeo), paso, sello {txt, f}, vuelo [f_ini, f_fin]."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2; p = i / max(dur - 1, 1)
    f = np.full((H, W, 3), B.hexc(NAR), np.uint8)
    _sol(f, .5, .5, 12, i * .01, "#ff9d4d")
    _lineas_vel(f, i, "#ffb680", 12, 6, 0, (3, 8), .05)
    filas = s.get("filas", ["COPIAR", "PEGAR", "REENVIAR", "CAPTURAR"])
    f0, paso = s.get("f0", 5), s.get("paso", 7)
    PW, PH = 860, 210 + 190 * len(filas)
    pg = np.full((PH, PW, 3), 255, np.uint8)
    cv2.rectangle(pg, (0, 0), (PW - 1, 170), (17, 17, 17), -1)
    tm = B.texto_mask(s.get("titulo", "PENDIENTES"), 72, "Black", .06)
    B.pega(pg, (255, 255, 255), tm, 56, 86 - tm.shape[0] / 2)
    for d in range(3):
        cv2.circle(pg, (PW - 70 - d * 54, 86), 16, B.hexc(NAR if d == 0 else "#ffffff"), -1, cv2.LINE_AA)
    for n, tx in enumerate(filas):
        y = 190 + n * 190
        fn = f0 + n * paso
        hecho = i >= fn
        if hecho:
            a = B.clamp((i - fn) / 3.0)
            cv2.rectangle(pg, (12, y + 6), (PW - 12, y + 178), B.hexc("#ffe7d3" if a >= 1 else NAR), -1)
        cv2.line(pg, (40, y + 186), (PW - 40, y + 186), (200, 200, 200), 4)
        cv2.rectangle(pg, (52, y + 44), (156, y + 148), (255, 255, 255), -1); cv2.rectangle(pg, (52, y + 44), (156, y + 148), (17, 17, 17), 10)
        lm = B.texto_mask(tx, 92, "Black", .01)
        if lm.shape[1] > PW - 260:
            lm = cv2.resize(lm, (PW - 260, int(lm.shape[0] * (PW - 260) / lm.shape[1])), interpolation=cv2.INTER_AREA)
        B.pega(pg, (17, 17, 17) if not hecho else (120, 120, 120), lm, 200, y + 96 - lm.shape[0] / 2)
        if hecho:
            e = _pop(i, fn, 4, 1.7)
            _palomita(pg, 108, y + 92, 120 * e, B.hexc(NAR), 26)
            _palomita(pg, 108, y + 92, 120 * e, (17, 17, 17), 8) if False else None
            cv2.line(pg, (196, y + 98), (int(196 + (lm.shape[1] + 12) * B.clamp((i - fn) / 4.0)), y + 98), (17, 17, 17), 9, cv2.LINE_AA)
    cv2.rectangle(pg, (0, 0), (PW - 1, PH - 1), (17, 17, 17), 16)
    en = B.ease(i / 6.0, "out")
    sc = .56 * H / PH * (1 + .04 * p)
    q = B.quad3d(PW, PH, W, H, .5, .59 + .5 * (1 - en), sc, -4 + 1.5 * math.sin(i * .12), 14 - 6 * p, -6 + 10 * p, foco=1.3)
    wb, wa = B.warp_capa(pg, np.full((PH, PW), 255, np.uint8), q, W, H)
    B.over_color(f, (17, 17, 17), B.desplaza(wa, int(.03 * W), int(.02 * H)))
    B.over(f, wb, wa)
    v0, v1 = s.get("vuelo", [2, dur - 4])
    if v0 <= i <= v1:
        u = (i - v0) / float(v1 - v0)
        hx, hy = -.25 + 1.5 * u, .17 - .05 * math.sin(math.pi * u)
        m = np.zeros((H, W), np.uint8)
        for (o, g) in ((-.035, 14), (0, 28), (.035, 14)):
            cv2.line(m, (int((hx - .55) * W), int((hy + o + .012) * H)), (int((hx - .08) * W), int((hy + o) * H)), 255, g, cv2.LINE_AA)
        B.over_color(f, (255, 255, 255), m)
        her = _heroe(tick, "vuelo", 80, 6, 2.9, "blanco", (900, 1200), 1.02, 1.0, tick / 12.0)
        _pon(f, her, hx, hy, .50 * W / 900, 72)
    se = s.get("sello")
    if se and i >= se["f"]:
        sp = _rotulo(se["txt"], .075 * H, "BlackItalic", BLA, "#111111", "#111111", .08, .08)
        _pon(f, sp, se.get("x", .66), se.get("y", .845), _pop(i, se["f"], 4, 1.3), se.get("rz", -9))
    return f

# ----------------------------------------------------------------------------- 9. en segundos
def ce_h_segundos(R, s, i, k):
    """Claves: lineas [chica, grande], f_txt, barre (cuadros que tarda la manecilla), vuelta (fracción que recorre)."""
    W, H = R.W, R.H
    dur = s["dur"]; p = i / max(dur - 1, 1)
    f = np.full((H, W, 3), B.hexc(CRE), np.uint8)
    _piso_puntos(f, NAR, .55, 13, 1.2)
    _lineas_vel(f, i, "#111111", 10, 2, 0, (3, 7), .16)
    _lineas_vel(f, i, NAR, 9, 8, 0, (5, 12), .11)
    n = s.get("barre", 12); vu = s.get("vuelta", .25)
    u = B.clamp(i / float(n))
    S = 900; c = S // 2; cyy = int(S * .54); r = int(S * .40)
    rl = _reloj(S, vu * u, .0, "#ffffff", "#111111", NAR)
    bgr, a = rl[0].copy(), rl[1]
    if u > 0:                                                       # gajo naranja del tiempo transcurrido
        pts = [(c, cyy)] + [(c + r * .74 * math.cos(math.radians(g)), cyy + r * .74 * math.sin(math.radians(g))) for g in np.linspace(-90, -90 + 360 * vu * u, 12)]
        ov = bgr.copy(); cv2.fillPoly(ov, [np.array(pts, np.int32)], B.hexc(NAR), cv2.LINE_AA)
        bgr = cv2.addWeighted(ov, .8, bgr, .2, 0)
        aa = 2 * math.pi * vu * u - math.pi / 2
        cv2.line(bgr, (c, cyy), (int(c + r * .74 * math.cos(aa)), int(cyy + r * .74 * math.sin(aa))), (17, 17, 17), 22, cv2.LINE_AA)
        cv2.circle(bgr, (c, cyy), 26, (17, 17, 17), -1, cv2.LINE_AA)
    para = i >= n
    sh = 4 * math.sin(i * 2.4) if para and i - n < 6 else 0
    _pon(f, (bgr, a),   .5 - .30 * (1 - B.ease(i / 5.0, "out")), .37, .80 * W / S * (1 + .03 * p), -8 + sh)
    if para:                                                        # rayitas de «¡listo!»
        e = B.clamp((i - n) / 4.0)
        for g in (-70, -45, -20):
            a0 = math.radians(g)
            x0, y0 = W * .5 + W * .40 * math.cos(a0), H * .37 + W * .40 * math.sin(a0)
            cv2.line(f, (int(x0), int(y0)), (int(x0 + 70 * e * math.cos(a0)), int(y0 + 70 * e * math.sin(a0))), (17, 17, 17), 12, cv2.LINE_AA)
    ch, gr = s.get("lineas", ["EN", "SEGUNDOS"])
    ft = s.get("f_txt", 4)
    sp1 = _rotulo(ch, .060 * H, "BlackItalic", "#111111", "#111111", None, .02)
    sc1 = _pop(i, 0, 4, .6)
    _pon(f, sp1, .22, .64, sc1, -6)
    sp = _rotulo(gr, .10 * H, "BlackItalic", NAR, "#111111", "#111111", .07, .09, puntos="#ffb680")
    if sp[1].shape[1] > W * .92:
        sp = _escala_spr(sp, W * .92 / sp[1].shape[1])
    if i >= ft:
        li = i - ft
        x = .5 + 1.1 * (1 - B.ease(li / 5.0, "out"))
        fr = f
        _pon(fr, sp, x, .725, 1 + .04 * p, -6)
        if li < 4:
            f = PE.dir_blur(f, W * .03 * (1 - li / 4.0), 0)
    return f

# ----------------------------------------------------------------------------- 10. eres tú: persona con capa y halo, palabra detrás
def ce_h_eres_tu(R, s, i, k):
    """Claves: src, matte, in, cx, cy, zoom, alto (fracción del cuadro que ocupa el recorte), txt (palabra detrás), y_txt, px_txt,
    hombros [x_izq, x_der, y] (fracciones del recorte), cajas [...], entra (cuadros de giro), fondo, rayos."""
    W, H = R.W, R.H
    dur = s["dur"]; p = i / max(dur - 1, 1); tick = i // 2
    f = np.full((H, W, 3), B.hexc(s.get("fondo", NAR)), np.uint8)
    hy = s.get("y_halo", .44)
    _sol(f, .5, hy, 16, i * .010, s.get("rayos", BLA), .92, .0)
    cv2.circle(f, (W // 2, int(hy * H)), int(W * (.37 + .01 * math.sin(i * .3))), B.hexc(s.get("fondo", NAR)), -1, cv2.LINE_AA)
    cv2.circle(f, (W // 2, int(hy * H)), int(W * (.37 + .01 * math.sin(i * .3))), (17, 17, 17), 12, cv2.LINE_AA)
    _piso_puntos(f, "#111111", .80, 12, 1.5, 150)
    sp = _rotulo(s.get("txt", "TÚ"), s.get("px_txt", .30) * H, "Black", BLA, "#111111", "#111111", .045, .05, puntos="#ffd0a0")
    e = _pop(i, s.get("f_txt", 0), 6, .6)
    if e > 0:
        _pon(f, sp, .5, s.get("y_txt", .30), e * (1 + .05 * p), -3)
    ph = int(s.get("alto", .78) * H)
    y0 = H - ph + int(.02 * H * (1 - B.ease(i / 8.0, "out")))
    # capa dibujada detrás de los hombros
    hx0, hx1, hyy = s.get("hombros", [.22, .80, .46])
    t = tick / 12.0 * 5
    n = 9
    izq = [(hx0 * W - (.15 + .22 * q) * W - 26 * math.sin(t + q * 5), y0 + hyy * ph + q * (H - y0 - hyy * ph + 60)) for q in np.linspace(0, 1, n)]
    der = [(hx1 * W + (.15 + .22 * q) * W + 26 * math.sin(t * 1.2 + q * 4 + 1), y0 + hyy * ph + q * (H - y0 - hyy * ph + 60)) for q in np.linspace(0, 1, n)]
    cuello = [(hx0 * W + (hx1 - hx0) * W * .5, y0 + (hyy - .10) * ph)]
    poly = np.array([(hx0 * W + (hx1 - hx0) * W * .30, y0 + (hyy - .06) * ph)] + izq + der[::-1] + [(hx0 * W + (hx1 - hx0) * W * .70, y0 + (hyy - .06) * ph)] + cuello, np.int32)
    cv2.fillPoly(f, [poly], (17, 17, 17), cv2.LINE_AA)
    cv2.polylines(f, [poly], True, (255, 255, 255), 10, cv2.LINE_AA)
    for q in (.25, .5, .75):
        for lado_pts, sg in ((izq, 1), (der, -1)):
            a_ = lado_pts[2]; b_ = lado_pts[-1]
            cv2.line(f, (int(a_[0] + sg * q * .12 * W), int(a_[1] + 40)), (int(b_[0] + sg * q * .22 * W), int(b_[1])), B.hexc(NAR), 7, cv2.LINE_AA)
    rec, ra = _recorte(R, s, i / R.fps, W, ph, s.get("sujeto", ("#1a0a04", "#fff1e4")), BLA, .010)
    yy0 = max(y0, 0)
    B.over(f[yy0:yy0 + ph][:H - yy0], rec[:H - yy0], ra[:H - yy0])
    # destellos
    rnd = random.Random(17)
    for n_ in range(7):
        x, y, f0 = rnd.uniform(.08, .92), rnd.uniform(.10, .62), rnd.randrange(4, max(dur - 8, 5))
        age = i - f0
        if 0 <= age < 10:
            r = W * .035 * math.sin(math.pi * age / 10)
            st = np.array([(x * W + r * (1 if j % 2 == 0 else .28) * math.cos(math.pi * j / 4 + .0), y * H + r * (1 if j % 2 == 0 else .28) * math.sin(math.pi * j / 4)) for j in range(8)], np.int32)
            cv2.fillPoly(f, [st], (255, 255, 255), cv2.LINE_AA); cv2.polylines(f, [st], True, (17, 17, 17), 5, cv2.LINE_AA)
    _cajas(f, s.get("cajas"), i, H)
    en = s.get("entra", 6)
    if i < en:
        u = B.ease(i / float(en), "out")
        f = _gira_cuadro(f, .82 + .18 * u, 0, 0, -88 * (1 - u), fondo=s.get("fondo_giro", CRE))
    return f

# ----------------------------------------------------------------------------- 11. síguenos + botón
def ce_h_siguenos(R, s, i, k):
    """Claves: txt, cajas [...], boton [antes, despues], f_clic, y_boton."""
    W, H = R.W, R.H
    dur = s["dur"]; p = i / max(dur - 1, 1)
    f = _noche(W, H, .5, .36, 1.0, QUE, "#0b0604", 13).copy()
    m = B.rayos_estallido(W, H, .5, .34, 13, 0, 23, 4, giro=.006 * i, escala=.6)
    B.over_color(f, B.hexc(NAR), cv2.multiply(m, .6))
    sp = _rotulo(s.get("txt", "SÍGUENOS"), .12 * H, "BlackItalic", BLA, "#0b0604", NAR, .07, .09, puntos="#ffd0a0")
    if sp[1].shape[1] > W * .93:
        sp = _escala_spr(sp, W * .93 / sp[1].shape[1])
    sc = 1.5 - .5 * B.ease(i / 5.0, "out") if i < 5 else 1 + .04 * p
    _pon(f, sp, .5, s.get("y", .33), sc, -6)
    _cajas(f, s.get("cajas"), i, H)
    fc = s.get("f_clic", 18); yb = s.get("y_boton", .62)
    hecho = i >= fc
    bw, bh = int(W * .66), int(H * .082)
    b0 = _pop(i, s.get("f_boton", 4), 5, .5)
    if b0 > 0:
        ap = (.92 if 0 <= i - fc < 2 else 1.0) * b0
        bt = np.zeros((bh + 40, bw + 40, 3), np.uint8); ba = np.zeros((bh + 40, bw + 40), np.uint8)
        def pastilla(img, x, y, w, h, col, th=-1):
            r = h // 2
            cv2.rectangle(img, (x + r, y), (x + w - r, y + h), col, th); cv2.circle(img, (x + r, y + r), r, col, th, cv2.LINE_AA); cv2.circle(img, (x + w - r, y + r), r, col, th, cv2.LINE_AA)
        pastilla(ba, 4, 4, bw + 30, bh + 30, 255)
        pastilla(bt, 22, 22, bw + 8, bh + 8, B.hexc(BLA if not hecho else NAR))
        pastilla(bt, 4, 4, bw + 8, bh + 8, (17, 17, 17))
        pastilla(bt, 12, 12, bw - 8, bh - 8, B.hexc(NAR if not hecho else BLA))
        tx = s.get("boton", ["+ SEGUIR", "SIGUIENDO"])[1 if hecho else 0]
        tm = B.texto_mask(tx, int(bh * .46), "Black", .04)
        ox = (bh * .5 if hecho else 0)
        B.pega(bt, (17, 17, 17), tm, 8 + bw / 2 - tm.shape[1] / 2 + ox * .5, 8 + bh / 2 - tm.shape[0] / 2)
        if hecho:
            _palomita(bt, int(8 + bw / 2 - tm.shape[1] / 2 - bh * .30), int(8 + bh / 2), bh * .5, B.hexc(NAR), 14)
        _pon(f, (bt, ba), .5, yb, ap, -2)
        if 0 <= i - fc < 7:
            e = (i - fc) / 7.0
            for g in range(10):
                a0 = 2 * math.pi * g / 10
                r0, r1 = W * (.36 + .10 * e), W * (.40 + .16 * e)
                cv2.line(f, (int(W * .5 + r0 * math.cos(a0)), int(yb * H + r0 * math.sin(a0) * .32)), (int(W * .5 + r1 * math.cos(a0)), int(yb * H + r1 * math.sin(a0) * .32)),
                         B.hexc(BLA), max(int(10 * (1 - e)), 2), cv2.LINE_AA)
    c0 = s.get("f_cursor", 8)
    if i >= c0:
        u = B.ease((i - c0) / max(fc - c0, 1), "inout")
        cx, cy = 1.05 + (.80 - 1.05) * u, 1.0 + (yb + .05 - 1.0) * u
        cur = _cursor_spr(W * .13)
        _pon(f, cur, cx, cy, .9 if 0 <= i - fc < 2 else 1.0, 0)
    return f

# ----------------------------------------------------------------------------- 12. cierre de marca
def ce_h_cierre(R, s, i, k):
    """Claves: marca [líneas], f_marca, y_marca, cajas [...], az [de, a], paleta, escala_heroe, y_heroe."""
    W, H = R.W, R.H
    dur = s["dur"]; tick = i // 2; p = i / max(dur - 1, 1)
    key = ("papel_cierre", W, H)
    if key not in _C:
        _C[key] = B.papel(W, H, CRE, 5, fibra=.08)
    f = _C[key].copy()
    _sol(f, .5, .36, 14, i * .004, "#ffe3cc")
    _piso_puntos(f, NAR, .58, 13, 1.15)
    _confeti(f, i, 14, 5, (NAR, "#111111", BLA), (16, 34), .006, (0, .62))
    a0, a1 = s.get("az", [34, -22])
    her = _heroe(tick, "jarras", a0 + (a1 - a0) * p, -8, 2.75, s.get("paleta", "negro"), (900, 1200), 1.0, 1.0, tick / 12.0)
    u = B.ease(i / 8.0, "back") if i < 8 else 1.0
    _pon(f, her, .5, s.get("y_heroe", .79) + .4 * (1 - u), s.get("escala_heroe", .98) * W / 900, 0)
    fm = s.get("f_marca", 20)
    if i >= fm:
        sp = _rotulo(s.get("marca", ["AI LAB", "SCHOOL"]), .11 * H, "Black", "#111111", "#111111", NAR, .012, .07, justo=True, gap=.10)
        sc0 = s.get("ancho_marca", .74) * W / sp[1].shape[1]
        li = i - fm
        e = 1.6 - .6 * B.ease(li / 5.0, "out") if li < 5 else 1 + .025 * (i - fm) / max(dur - fm, 1)
        _pon(f, sp, .5, s.get("y_marca", .355), sc0 * e, -2)
        if li < 2:
            f = cv2.addWeighted(f, .75, np.full_like(f, 255), .25, 0)
    _cajas(f, s.get("cajas"), i, H)
    return f

# ----------------------------------------------------------------------------- otros formatos (16:9, 1:1)
class _RV:
    """El Render visto con otro tamaño de cuadro (lo demás se delega)."""
    def __init__(self, R, W, H):
        self._R, self.W, self.H = R, W, H

    def __getattr__(self, n):
        return getattr(self._R, n)


def _en_vineta(fn):
    """Las escenas de historia están compuestas en vertical. En 9:16 salen tal cual. En apaisado o cuadrado se dibujan en un
    cuadro vertical 4:5 del alto del cuadro (texto y personajes conservan su tamaño relativo) y ese cuadro va al centro como
    una viñeta con filete de tinta; a los lados sigue la misma imagen ampliada, oscurecida y en trama de puntos."""
    def g(R, s, i, k):
        W, H = R.W, R.H
        if PE is None or PE.fmt(W, H) == "v" or s.get("vineta") is False:
            return fn(R, s, i, k)
        vh = H - 2 * int(H * .03)
        vw = int(min(W * .8, vh * s.get("vineta_asp", .8))) // 2 * 2
        v = fn(_RV(R, vw, vh), s, i, k)
        sc = max(W / float(vw), H / float(vh)) * 1.08                    # fondo: la misma viñeta ampliada
        b = cv2.resize(v, (int(vw * sc / 8), int(vh * sc / 8)), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), 5)
        b = cv2.resize(b, (int(vw * sc), int(vh * sc)), interpolation=cv2.INTER_LINEAR)
        y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2
        f = cv2.convertScaleAbs(b[y0:y0 + H, x0:x0 + W], alpha=.42)
        f = np.ascontiguousarray(f)
        pt = _memo(("vineta_pts", W, H), lambda: cv2.merge([cv2.convertScaleAbs(B.pantalla_puntos(W, H, 14), alpha=.5, beta=110)] * 3))
        f = cv2.multiply(f, pt, scale=1 / 255.0)
        x0, y0 = (W - vw) // 2, (H - vh) // 2
        g_ = max(int(H * .008), 4)
        cv2.rectangle(f, (x0 - g_ + int(H * .012), y0 - g_ + int(H * .012)), (x0 + vw + g_ + int(H * .012), y0 + vh + g_ + int(H * .012)), (8, 6, 6), -1)   # sombra dura
        cv2.rectangle(f, (x0 - g_, y0 - g_), (x0 + vw + g_ - 1, y0 + vh + g_ - 1), (17, 17, 17), -1)
        f[y0:y0 + vh, x0:x0 + vw] = v
        return f
    return g


SHOTS = {"ce_h_acecho": ce_h_acecho, "ce_h_ficha": ce_h_ficha, "ce_h_crimenes": ce_h_crimenes, "ce_h_reloj": ce_h_reloj, "ce_h_pero": ce_h_pero,
         "ce_h_kapow": ce_h_kapow, "ce_h_agente": ce_h_agente, "ce_h_trabajo": ce_h_trabajo, "ce_h_segundos": ce_h_segundos,
         "ce_h_eres_tu": ce_h_eres_tu, "ce_h_siguenos": ce_h_siguenos, "ce_h_cierre": ce_h_cierre}
SHOTS = {n: _en_vineta(f) for n, f in SHOTS.items()}
GFX, TRANS, POST = {}, {}, {}
