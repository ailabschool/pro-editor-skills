"""tg_transiciones: transiciones generales por código, sacadas del desarrollo completo de 9 reels de referencia.

Todas son transiciones de ENTRADA de un plano («tin» del plano que llega): reciben el plano anterior (A) y el nuevo (B),
no necesitan material y funcionan igual en 16:9, 9:16 y 1:1 (todo se mide en fracción del lado corto).

    {"src": "b.mp4", "dur": 60, "tin": {"type": "tg_iris", "frames": 5, "color": "#f2c230"}}

  tg_iris       plano de color con un agujero circular que ya nace abierto y crece hasta dejar ver B    (4–6 cuadros)
  tg_fuga       fuga de luz de película: núcleo quemado, orilla de color y polvo; el corte va en el pico (10–12)
  tg_quemado    las luces de A revientan a crema, B baja desde el quemado; golpe negativo opcional       (6–9)
  tg_rasgado    A es una hoja que se rasga: grieta, tiras que se separan, canto de fibra y sombra        (14–24)
  tg_mancha     ola de espuma (o pintura) de orilla nítida que invade el cuadro con B detrás             (16–30)
  tg_garabatos  escritura a mano ilegible en tres estados: fina, gruesa encima de todo y tachón          (8–10)
  tg_persiana   A y B en alto contraste: umbral, trama de líneas verticales y barrido, cada 2 cuadros    (8–16)
  tg_radial     estallido de hebras radiales con el centro quemado, un cuadro a oscuras y rebote         (7–12)
  tg_tapa       una tapa de lente (u otra forma) vuela a cámara, acelera, tapa, y B se abre en exposición (10–18)
  tg_temblor    reencuadre, giro, espejo y exposición cada 2 cuadros; se calma hasta caer en B           (8–30)

Duraciones medidas en las referencias (entre paréntesis): respétalas; más largas dejan de ser un corte.
Aviso: tg_persiana, tg_radial y tg_temblor parpadean rápido; úsalas una sola vez por pieza.
"""
import math
import numpy as np, cv2

PE = globals().get("PE")
_c = {}


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _col(h, d="#ffffff"):
    h = h or d
    return np.array(PE.hex2bgr(h) if isinstance(h, str) else h, np.float32)


def _memo(key, fn, tope=24):
    if key not in _c:
        while len(_c) >= tope:
            _c.pop(next(iter(_c)))
        _c[key] = fn()
    return _c[key]


def _suave(a, b, x):
    t = np.clip((x - a) / float(b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _ruido(W, H, esc, seed):
    """Ruido suave 0..1 de tres escalas (cuarto de tamaño, ampliado)."""
    def haz():
        r = _rng("tg", seed)
        w, h = max(2, W // 4), max(2, H // 4)
        gw, gh = max(2, int(W / esc) + 2), max(2, int(H / esc) + 2)
        n = sum(p * cv2.resize(r.rand(gh * q, gw * q).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for q, p in ((1, .6), (3, .28), (9, .12)))
        n = (n - n.min()) / (n.max() - n.min() + 1e-6)
        return cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return _memo(("n", W, H, round(esc, 1), seed), haz)


def _grano(W, H, seed, n=4):
    """Una de n placas de grano (−1..1, float32) para que nada quede plano."""
    return _memo(("grano", W, H, seed % n), lambda: np.clip(_rng("gr", seed % n).normal(0, .45, (H, W)), -1, 1).astype(np.float32))


def _gris3(m):
    m8 = m if m.dtype == np.uint8 else (np.clip(m, 0, 1) * 255).astype(np.uint8)
    return cv2.merge([m8, m8, m8])


def _mix(A, B, m):
    """m: máscara 0..1 (H, W); 1 = B."""
    m3 = _gris3(m)
    return cv2.add(cv2.multiply(B, m3, scale=1 / 255.0), cv2.multiply(A, cv2.bitwise_not(m3), scale=1 / 255.0))


def _pantalla(f, luz):
    """Mezcla «pantalla» (aclara sin cortar)."""
    return cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(f), cv2.bitwise_not(luz), scale=1 / 255.0))


def _t(i, n):
    return (i + 1) / float(n + 1)


def _zoom(f, s, dx=0.0, dy=0.0, ang=0.0):
    H, W = f.shape[:2]
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, s)
    M[0, 2] += dx
    M[1, 2] += dy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _florecer(f, umbral, fuerza, radio):
    """Resplandor de las luces altas (a un octavo de tamaño)."""
    H, W = f.shape[:2]
    s = cv2.resize(f, (max(4, W // 8), max(4, H // 8)), interpolation=cv2.INTER_AREA).astype(np.float32)
    lum = s.max(2, keepdims=True)
    s = s * np.clip((lum - umbral) / max(1.0, 255.0 - umbral), 0, 1)
    b = cv2.GaussianBlur(s, (0, 0), max(.6, radio * min(W, H) / 8)) * .6 + cv2.GaussianBlur(s, (0, 0), max(.8, radio * 2.6 * min(W, H) / 8)) * .7
    return cv2.resize(np.clip(b * fuerza, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)


# ----------------------------------------------------------------------------- iris de color
def tg_iris(A, B, i, n, p, seed):
    """Medido: cuadro 1, agujero de 0.39 del alto; 2, 0.64; 3, 0.76; 5, ya salió por las esquinas. Sin cuadro liso previo."""
    H, W = B.shape[:2]
    u = min(W, H)
    cx, cy = p.get("centro", (.5, .5))
    cx, cy = cx * W, cy * H
    tapa = int(round(p.get("tapa", 0) * n))
    lleno = max(math.hypot(x - cx, y - cy) for x in (0, W) for y in (0, H)) * 1.02

    def plano():                                       # color impreso: grano fino y luz apenas más fuerte al centro
        c = _col(p.get("color"), "#f2c230")
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / lleno
        f = c[None, None] * (1.05 - .20 * d[..., None] ** 1.5) + _grano(W, H, 0)[..., None] * 7
        return np.clip(f, 0, 255).astype(np.uint8), d * lleno
    f, d = _memo(("iris", W, H, str(p.get("color")), round(cx), round(cy)), plano, 24)
    if i < tapa:
        return f.copy()
    q = (i - tapa) / float(max(1, n - tapa - 1))
    q = 1 - (1 - min(1.0, q)) ** 2.1
    R = PE.lerp(p.get("abre", .39) * u, lleno, q)
    b = _zoom(B, 1.05 - .05 * q)
    # la hoja de color está encima: su orilla echa sombra sobre B
    sombra = 1 - .42 * _suave(R - .075 * u, R + .004 * u, d + (0.012 * u))
    b = cv2.multiply(b, _gris3(sombra), scale=1 / 255.0)
    m = np.clip(R - d + .5, 0, 1)
    out = _mix(f, b, m)
    filo = np.clip(1.6 - np.abs(d - R - .0022 * u) / (.0011 * u), 0, 1) * .35      # canto de luz de la hoja
    return cv2.add(out, _gris3(filo * .5))


# ----------------------------------------------------------------------------- fuga de luz
def tg_fuga(A, B, i, n, p, seed):
    """Luz que se cuela en la película: velo de color, mancha que cruza con el núcleo quemado, segunda fuga en la esquina
    contraria, polvo y grano. La temperatura sube con la intensidad: orilla roja → color → color2 → blanco."""
    H, W = B.shape[:2]
    u = min(W, H)
    t = _t(i, n)
    base = A if t < .5 else B
    c1, c2 = _col(p.get("color"), "#ff5fa2"), _col(p.get("color2"), "#ffd9a0")
    r = _rng("fuga", seed)
    w, h = max(8, W // 6), max(8, H // 6)
    lado = 1 if r.rand() < .5 else -1
    ang = r.uniform(.25, .7) * (1 if r.rand() < .5 else -1)

    def geo():
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        x, y = (xx / w - .5) * W / u, (yy / h - .5) * H / u
        L = .5 * (abs(W / u * math.cos(ang)) + abs(H / u * math.sin(ang)))
        return (x * math.cos(ang) + y * math.sin(ang)) / (2 * L) * lado + .5, (-x * math.sin(ang) + y * math.cos(ang))
    a, b = _memo(("fg", W, H, round(ang, 4), lado), geo)
    lisa = lambda esc, sm, se: cv2.GaussianBlur(cv2.resize(_ruido(W, H, esc * u, se), (w, h), interpolation=cv2.INTER_AREA), (0, 0), sm * u / 6)
    n1, n2 = _memo(("fgn", W, H, seed), lambda: (lisa(.70, .085, seed), lisa(.34, .050, seed + 3)))     # luz: manchas anchas y lisas, sin grumos
    tiembla = _rng("fgj", seed, i).uniform(-1, 1, 3)               # la luz no avanza pareja: brinca un poco en cada cuadro
    pos = -.22 + 1.42 * (t ** 1.15) + .035 * tiembla[0]
    ax = a + (n1 - .5) * .42 + .10 * np.sin(b * 2.6 + seed)
    sube = _suave(-.05, .36, t) * (1 - _suave(.55, 1.02, t)) * (1 + .10 * tiembla[1])
    velo = np.exp(-((ax - pos) / .36) ** 2)
    nucleo = np.exp(-((ax - pos + .03) / (.075 + .085 * n1)) ** 2) * (.50 + .80 * n2)
    esq = np.exp(-(((a - 1.02 + .25 * t) / .20) ** 2 + ((b + .35 * lado) / .42) ** 2)) * .8
    I = (velo * .74 + nucleo * 1.05 + esq * _suave(.15, .5, t)) * sube
    pico = max(0.0, 1 - abs(t - .5) * n / 2.2)                     # 3 cuadros alrededor del corte: nada queda sin velo
    I = (I + pico * (.40 + .30 * n1)) * p.get("fuerza", 1.0)
    paradas = np.stack([np.zeros(3), c1 * .30 * np.array((.55, .45, 1.0)), c1 * .92, c1 * .45 + c2 * .60, np.array((236., 246., 255.))]).astype(np.float32)
    x = np.clip(np.interp(I, (0, .22, .62, 1.02, 1.5), (0, 1, 2, 3, 4)), 0, 3.999).astype(np.float32)
    k = np.floor(x).astype(np.int32)
    fr = (x - k)[..., None]
    luz = cv2.resize(np.clip(paradas[k] * (1 - fr) + paradas[k + 1] * fr, 0, 255), (W, H), interpolation=cv2.INTER_CUBIC)
    luz = np.clip(luz * (1 + .07 * _grano(W, H, i)[..., None]), 0, 255).astype(np.uint8)
    if pico > 0:                                                   # la imagen se lava un poco en el pico
        base = cv2.addWeighted(base, 1 - .30 * pico, cv2.GaussianBlur(cv2.resize(base, (W // 4, H // 4)), (0, 0), .010 * u / 4).repeat(4, 0).repeat(4, 1)[:H, :W]
                               if W % 4 == 0 and H % 4 == 0 else base, .30 * pico, 0)
    f = _pantalla(base, luz)
    if p.get("polvo", True) and sube > .25:                        # motas y pelusas que solo se ven a contraluz
        rp = _rng("polvo", seed, i)
        m = np.zeros((H, W), np.uint8)
        for _ in range(int(26 * W * H / (u * u * 1.78))):
            x_, y_ = rp.uniform(0, W), rp.uniform(0, H)
            if rp.rand() < .75:
                cv2.circle(m, (int(x_ * 16), int(y_ * 16)), int(rp.uniform(.0008, .0026) * u * 16), int(rp.uniform(60, 170)), -1, cv2.LINE_AA, 4)
            else:
                g, l = rp.uniform(0, 6.28), rp.uniform(.01, .035) * u
                q = np.linspace(-1, 1, 9)
                pts = np.stack([x_ + q * l * math.cos(g) - q * q * l * .5 * math.sin(g), y_ + q * l * math.sin(g) + q * q * l * .5 * math.cos(g)], 1)
                cv2.polylines(m, [np.int32(pts * 16)], False, int(rp.uniform(50, 120)), max(1, int(.0011 * u)), cv2.LINE_AA, 4)
        f = cv2.add(f, _gris3(cv2.convertScaleAbs(m, alpha=float(min(1.0, sube)))))
    return f


# ----------------------------------------------------------------------------- quemado a crema + negativo
def tg_quemado(A, B, i, n, p, seed):
    """Medido (6 cuadros): florecen las luces de A → casi blanco → crema puro → B emerge lavado con halo ancho y baja en 3–4.
    El golpe negativo es una inversión cálida y con poco color, no un negativo digital."""
    H, W = B.shape[:2]
    crema = _col(p.get("color"), "#fff3d6")
    neg = min(int(p.get("negativo", 2)), max(0, n - 3))
    n2 = n - neg
    if neg and i >= n2:
        g = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        v = np.clip(1.06 - g * 1.12, 0, 1) ** (.80 if i == n2 else 1.05)          # el primero casi blanco, el segundo con más cuerpo
        c = 255 - B.astype(np.float32)
        f = (v[..., None] * (crema * .8 + 51) * .90 + c * .14)
        f = np.clip(f + _grano(W, H, i)[..., None] * 5, 0, 255).astype(np.uint8)
        return cv2.add(f, _florecer(f, 170, .28 if i == n2 else .16, .02))
    corte = max(1, int(round(n2 * .42)))                           # cuadro totalmente crema
    if i < corte:
        k, src = ((i + 1) / float(corte + 1)) ** 1.25, A
    elif i == corte:
        k, src = 1.0, B
    else:
        k, src = (1 - (i - corte) / float(n2 - corte)) ** 1.5, B
    f = cv2.convertScaleAbs(src, alpha=1 + 1.1 * k, beta=26 * k)
    f = cv2.add(f, _florecer(src, 120 - 95 * k, .35 + 2.1 * k, .022 + .02 * k))
    if k > .02:
        lay = np.empty_like(B)
        lay[:] = crema
        f = cv2.addWeighted(f, 1 - .96 * k ** 2.2, lay, .96 * k ** 2.2, 0)
        tinte = (crema / 255.0)[None, None]                        # lo que revienta, revienta en crema y no en blanco azul
        f = np.clip(f.astype(np.float32) * (1 - .35 * k + .35 * k * tinte) + 7 * k, 0, 255).astype(np.uint8)
    return f


# ----------------------------------------------------------------------------- papel rasgado
def _linea_rota(L, N, r, amp):
    """Perfil 1D dentado de un rasgón: ondas largas + dientes de varias escalas."""
    s = np.linspace(0, 1, N)
    y = np.zeros(N)
    for k, a in ((3, 1.0), (7, .50), (17, .27), (43, .15), (110, .07), (260, .035)):
        y += a * np.interp(s, np.linspace(0, 1, k + 1), r.uniform(-1, 1, k + 1))
    return (y * amp).astype(np.float32)


def _hoja_rota(W, H, seed, nl):
    """Coordenadas a lo largo (s) y a lo ancho (v) del rasgón, y sus perfiles, en px."""
    def haz():
        u = min(W, H)
        r = _rng("rasga", seed)
        # el rasgón cruza el lado corto en diagonal (en vertical queda acostado; en horizontal, casi parado)
        base = 90 if W > H else 0
        ang = math.radians(base + r.uniform(12, 26) * (1 if r.rand() < .5 else -1))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        x, y = xx - W / 2, yy - H / 2
        s = x * math.cos(ang) + y * math.sin(ang)
        v = -x * math.sin(ang) + y * math.cos(ang)
        L = .5 * (abs(W * math.cos(ang)) + abs(H * math.sin(ang))) * 1.15
        N = 2048
        sep = .5 * (abs(W * math.sin(ang)) + abs(H * math.cos(ang)))
        off = [0.0] if nl == 1 else [-.26 * sep + r.uniform(-.05, .05) * sep, .24 * sep + r.uniform(-.05, .05) * sep]
        per = [_linea_rota(L, N, r, .060 * u) + o for o in off]
        idx = np.clip((s + L) / (2 * L) * (N - 1), 0, N - 1).astype(np.int32)
        # ancho de la fibra blanca que queda a la vista en cada lado de cada línea
        fib = [[(np.abs(_linea_rota(L, N, r, .012 * u)) + .0045 * u) * k for k in ((1.0, .30) if q % 2 == 0 else (.35, 1.0))] for q in range(nl)]
        det = (_rng("fibra", seed).normal(0, 1, (H // 2 + 1, W // 2 + 1))).astype(np.float32)
        det = cv2.GaussianBlur(det, (0, 0), .7, sigmaY=1.6)
        det = cv2.resize(det / (np.abs(det).max() + 1e-6), (W, H), interpolation=cv2.INTER_LINEAR)
        per = [np.asarray(q)[idx] for q in per]
        fib = [[np.asarray(f)[idx] for f in q] for q in fib]
        tiras = []
        for q in range(nl + 1):                                    # cada tira: silueta, banda de fibra, sombreado y fibra
            d0 = (v - per[q - 1]) if q > 0 else None
            d1 = (per[q] - v) if q < nl else None
            d = d0 if d1 is None else d1 if d0 is None else np.minimum(d0, d1)
            ancho = fib[q - 1][1] if d1 is None else fib[q][0] if d0 is None else np.where(d0 <= d1, fib[q - 1][1], fib[q][0])
            m = np.clip(d + det * .0030 * u + .5, 0, 1)            # pelusa: la orilla no es una línea limpia
            fibra = np.clip((ancho + det * .0045 * u - d) / (.0016 * u), 0, 1) * m
            som = 1 + .13 * np.exp(-np.maximum(d - ancho, 0) / (.020 * u)) - .12 * np.exp(-((d - ancho - .045 * u) / (.030 * u)) ** 2)
            som = som * (1 - .35 * np.exp(-((d - ancho) / (.0013 * u)) ** 2))      # la orilla se enrosca; sombra fina donde la tinta se despega
            tono = np.clip(.93 + .10 * det - .10 * np.clip(1 - d / np.maximum(ancho, 1), 0, 1), 0, 1)
            tiras.append(tuple((np.clip(z, 0, 1) * 255).astype(np.uint8) for z in (m, fibra, som / 1.15, tono)))
        s8 = (np.clip((s + L) / (2 * L), 0, 1) * 255).astype(np.uint8)
        return ang, L, tiras, s8
    return _memo(("hoja", W, H, seed, nl), haz, 24)


def tg_rasgado(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    u = min(W, H)
    nl = max(1, min(2, int(p.get("grietas", 2))))
    sem = p.get("semilla", seed)
    ang, L, tiras, s8 = _hoja_rota(W, H, sem, nl)
    paso = max(1, int(p.get("paso", 2 if n >= 12 else 1)))         # cuadro por cuadro a mano: cada pose dura 2
    j = min(n - 1, (i // paso) * paso + paso - 1)
    t = _t(j, n)
    papel = _col(p.get("papel"), "#f4efe4")
    r = _rng("mueve", sem)
    dirv, dirs = np.array((-math.sin(ang), math.cos(ang))), np.array((math.cos(ang), math.sin(ang)))      # a lo ancho y a lo largo del rasgón
    f = _zoom(B, 1.06 - .06 * PE.EASE["out"](t))
    nt = nl + 1
    abre = p.get("abre", 1.1) / 1.1
    sep = .5 * (abs(W * math.sin(ang)) + abs(H * math.cos(ang))) * 1.35
    piv = np.array((W / 2, H / 2)) + dirs * L * .92
    g = _suave(-.04, .50, t)                                       # 1) la grieta corre; 2) las tiras se van, acelerando
    # la fibra solo se ve donde ya rompió: el frente avanza del extremo libre al otro
    x = np.arange(256) / 255.0
    lut = (_suave(0, .10, (1.30 * _suave(-.10, .42, t)) - x) * 255).astype(np.uint8)
    roto = cv2.LUT(s8, lut)
    for q in ([0, 2, 1] if nt == 3 else [0, 1]):
        lado = -1.0 if q == 0 else (1.0 if q == nt - 1 else 0.0)
        e = float(_suave(.30 if lado else .40, 1.06, t) ** 1.7)
        if lado:
            giro, d = -lado * (4.6 * g + 8 * e), dirv * lado * (.012 * g + 1.05 * e) * abre * sep
        else:                                                      # la tira de en medio se cae
            giro, d = 1.1 * g + 13 * e, np.array((0.0, 1.0)) * e * H * 1.15 + dirs * .05 * u * e
        M = cv2.getRotationMatrix2D((float(piv[0]), float(piv[1])), float(giro), 1.0 + .05 * e)
        M[0, 2] += d[0]
        M[1, 2] += d[1]
        m, fibra, som, tono = tiras[q]
        plano = cv2.addWeighted(som, 1.0, cv2.multiply(cv2.subtract(np.full_like(som, 222), som), cv2.bitwise_not(roto), scale=1 / 255.0), 1.0, 0)      # donde no rompe, la foto queda plana
        hoja = cv2.multiply(A, _gris3(plano), scale=1.15 / 255.0)
        pap = cv2.merge([cv2.convertScaleAbs(tono, alpha=float(c) / 255.0) for c in papel])
        hoja = _mix(hoja, pap, cv2.multiply(fibra, roto, scale=1 / 255.0))
        hw = cv2.warpAffine(hoja, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        mw = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if e < .02 else cv2.BORDER_CONSTANT)
        # la hoja se despega: sombra de contacto + sombra ancha que crece con la separación
        alza = .004 + .018 * g + .03 * e
        sh = cv2.resize(mw, (max(4, W // 8), max(4, H // 8)), interpolation=cv2.INTER_AREA)
        T = np.float32([[1, 0, alza * .5 * u / 8], [0, 1, alza * u / 8]])
        s1 = cv2.warpAffine(cv2.GaussianBlur(sh, (0, 0), max(.5, alza * .75 * u / 8)), T, (sh.shape[1], sh.shape[0]), borderMode=cv2.BORDER_REPLICATE)
        sh = cv2.resize(cv2.addWeighted(s1, .58, cv2.GaussianBlur(sh, (0, 0), .55), .30, 0), (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.multiply(f, _gris3(cv2.bitwise_not(sh)), scale=1 / 255.0)
        f = _mix(f, hw, mw)
    return f


# ----------------------------------------------------------------------------- mancha orgánica
def _burbujas(W, H, esc, seed):
    """Distancia al centro de burbuja más cercano (0 centro … 1 pared), en celdas de esc px. A media resolución."""
    def haz():
        w, h = W // 2, H // 2
        e = max(2.0, esc / 2.0)
        gw, gh = int(w / e) + 4, int(h / e) + 4
        r = _rng("burb", seed)
        px, py = r.rand(gh, gw).astype(np.float32), r.rand(gh, gw).astype(np.float32)
        rad = r.uniform(.45, 1.0, (gh, gw)).astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        gx, gy = xx / e + 1, yy / e + 1
        ix, iy = gx.astype(np.int32), gy.astype(np.int32)
        best = np.full((h, w), 9.0, np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                jx, jy = ix + dx, iy + dy
                d = np.sqrt((jx + px[jy, jx] - gx) ** 2 + (jy + py[jy, jx] - gy) ** 2) / rad[jy, jx]
                best = np.minimum(best, d)
        return cv2.resize(best, (W, H), interpolation=cv2.INTER_LINEAR)
    return _memo(("bur", W, H, round(esc, 1), seed), haz)


def tg_mancha(A, B, i, n, p, seed):
    """Ola que entra por un lado: frente nítido con lóbulos, masa espesa detrás, encaje de burbujas que se abre y deja B."""
    H, W = B.shape[:2]
    u = min(W, H)
    t = _t(i, n)
    e = _suave(-.06, 1, t) * .45 + t * .55
    lado = p.get("desde", "abajo")
    espuma = p.get("espuma", True)

    def campo():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g, largo = {"abajo": (H - yy, H), "arriba": (yy, H), "izq": (xx, W), "der": (W - xx, W)}.get(lado, (H - yy, H))
        o = {"abajo": xx, "arriba": xx, "izq": yy, "der": yy}.get(lado, xx) / u
        n1, n2, n3 = _ruido(W, H, .62 * u, seed), _ruido(W, H, .20 * u, seed + 7), _ruido(W, H, .055 * u, seed + 13)
        inc = .16 * np.sin(o * 2.3 + seed) * u
        return (g + inc + (n1 - .5) * .55 * u + (n2 - .5) * .19 * u + (n3 - .5) * .045 * u) / largo, largo / u
    c, k = _memo(("mancha", W, H, lado, seed), campo)
    rel = .60 / k if espuma else .10 / k                           # cuánto cuadro ocupa la masa de espuma
    lim = -.34 / k + e * (1.0 + .62 / k + rel * .85)
    d = (lim - c) * k                                              # distancia al frente, en lados cortos (positivo = ya cubierto)
    pix = 1.0 / u
    m = np.clip(d / pix + .5, 0, 1)
    f = cv2.multiply(A, _gris3(1 - .38 * _suave(-.030, 0, d) * (1 - m)), scale=1 / 255.0)      # lo mojado / la sombra antes del frente
    col = _col(p.get("color"), "#ffffff")
    if not espuma:                                                 # pintura: B dentro, con canto brillante y grosor
        g = _mix(f, B, m)
        borde = np.exp(-((d - .006) / .0045) ** 2) * m
        g = cv2.multiply(g, _gris3(1 - .30 * np.exp(-((d - .018) / .010) ** 2) * m), scale=1 / 255.0)
        lay = np.empty_like(B)
        lay[:] = col
        return _mix(g, lay, np.clip(borde, 0, 1) * .85)
    # la masa de espuma se calcula a media resolución; el frente, a resolución completa para que tenga filo
    w, h = W // 2, H // 2
    med = lambda z: cv2.resize(z, (w, h), interpolation=cv2.INTER_AREA)

    def masa():
        return (med(_burbujas(W, H, .036 * u, seed)), med(_burbujas(W, H, .014 * u, seed + 1)), med(rel * k * (.66 + .58 * _ruido(W, H, .40 * u, seed + 21))),
                med(.93 + .09 * _ruido(W, H, .09 * u, seed + 5)))
    b1, b2, anc, veta = _memo(("masa", W, H, lado, seed), masa)
    dm = med(d.astype(np.float32))
    x = np.clip(dm / anc, 0, 1.6)                                  # 0 en el frente … 1 donde la espuma ya se deshizo
    hue = np.maximum(_suave(.0, .14, np.clip(x * 1.9 - .85, 0, 1.6) - b1), _suave(.0, .20, np.clip(x * 1.7 - .55, 0, 1.5) - b2))      # agujeros que crecen: encaje
    al = (1 - hue) * (1 - _suave(.95, 1.28, x))
    luz = veta - .15 * _suave(.55, .95, b1) * _suave(.22, .7, x) - .08 * _suave(.5, .95, b2) * _suave(.08, .4, x)
    luz = luz + .07 * np.exp(-((dm - .012) / .010) ** 2) - .07 * np.exp(-((dm - .040) / .022) ** 2)      # labio del frente: brillo y grosor
    lay = cv2.resize(np.clip(col[None, None] * np.clip(luz, 0, 1.0)[..., None], 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    al8 = cv2.multiply(cv2.resize((al * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), (m * 255).astype(np.uint8), scale=1 / 255.0)
    al8 = cv2.LUT(al8, (_suave(.18, .82, np.arange(256) / 255.0) * 255).astype(np.uint8))      # recupera el filo del encaje
    dentro = cv2.multiply(B, _gris3(cv2.resize(1 - .30 * (1 - _suave(.3, 1.1, x)).astype(np.float32), (W, H))), scale=1 / 255.0)      # B se ve primero en sombra
    g = _mix(f, dentro, m)
    som = cv2.GaussianBlur(cv2.warpAffine(al8, np.float32([[1, 0, .0022 * u], [0, 1, .0034 * u]]), (W, H)), (0, 0), .0028 * u)
    g = cv2.multiply(g, _gris3(cv2.bitwise_not(cv2.convertScaleAbs(som, alpha=.42))), scale=1 / 255.0)
    return _mix(g, lay, al8)


# ----------------------------------------------------------------------------- garabatos
def _letra(r, tipo):
    """Puntos de control (x, y) de un trazo de cursiva inventada, ancho 1 = una letra; y positivo hacia arriba."""
    a = r.uniform(.85, 1.15)
    if tipo == "l":
        return [(0, 0), (.35, .5 * a), (.62, 1.7 * a), (.42, 2.05 * a), (.20, 1.6 * a), (.30, .5), (.55, 0), (.85, .12)]
    if tipo == "e":
        return [(0, .1), (.35, .45), (.60, .85 * a), (.40, 1.0 * a), (.18, .55), (.35, .02), (.70, .05), (.95, .25)]
    if tipo == "m":
        return [(0, 0), (.15, .8 * a), (.30, .95), (.38, .1), (.50, .75), (.68, .95 * a), (.75, .1), (1.0, .10)]
    if tipo == "g":
        return [(0, .2), (.35, .9 * a), (.60, .55), (.55, -.6), (.30, -1.25 * a), (.10, -.9), (.45, -.15), (.95, .3)]
    if tipo == "t":
        return [(0, 0), (.30, .8), (.52, 1.75 * a), (.48, .6), (.55, .05), (.80, .1)]
    return [(0, .1), (.25, .25 * a), (.5, .05), (.75, .22), (1.0, .1)]            # guion ondulado


def _curva(P, paso=14):
    """Catmull-Rom por los puntos."""
    P = np.asarray(P, np.float64)
    Q = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    s = np.linspace(0, 1, paso, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s ** 2 + (3 * b - a - 3 * c + d) * s ** 3) for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:])]
    return np.vstack(out + [P[-1:]])


def _trazo(m, P, grosor, S, r, presion=.75):
    """Trazo de plumón: más grueso al bajar que al subir, puntas afiladas y presión irregular. m está a escala S."""
    P = np.asarray(P) * S
    d = np.diff(P, axis=0)
    an = np.arctan2(d[:, 1], d[:, 0])
    N = len(d)
    pres = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, 9), r.uniform(.75, 1.15, 9))
    g = grosor * S * ((1 - presion) + presion * np.abs(np.sin(an - .55)) ** 1.2) * pres
    s = np.linspace(0, 1, N)
    g = g * np.clip(np.minimum(s / .03, (1 - s) / .06), .15, 1)
    g = np.convolve(np.r_[g[:1].repeat(3), g, g[-1:].repeat(3)], np.ones(7) / 7, "valid")
    for q in range(N):
        cv2.line(m, (int(P[q, 0] * 8), int(P[q, 1] * 8)), (int(P[q + 1, 0] * 8), int(P[q + 1, 1] * 8)), 255, max(1, int(round(g[q]))), cv2.LINE_AA, 3)


def _escritura(W, H, seed, estado, dens):
    """Los tres estados medidos: 0 renglones finos sueltos; 1 letra enorme que llena el cuadro; 2 un tachón y unos trazos."""
    def haz():
        u = min(W, H)
        S = 1.0
        m = np.zeros((H, W), np.uint8)
        r = _rng("gar", seed, estado)

        def renglon(x0, y0, alto, largo, grosor, ang=0.0, inc=.55):
            x, pts = 0.0, []
            while x < largo:
                l = _letra(r, "leemgtel~"[r.randint(9)])
                w = alto * r.uniform(.75, 1.25)
                pts += [(x + px * w + py * alto * inc * .5, -py * alto) for px, py in l[(1 if pts else 0):]]
                x += w * .98
                if r.rand() < .16:                                 # la palabra termina y la mano salta
                    if len(pts) > 4:
                        _rot(pts, x0, y0, ang, grosor)
                    pts, x = [], x + alto * r.uniform(.5, 1.0)
            if len(pts) > 4:
                _rot(pts, x0, y0, ang, grosor)

        def _rot(pts, x0, y0, ang, grosor):
            C = _curva(pts, 10)
            c, s = math.cos(ang), math.sin(ang)
            _trazo(m, np.stack([x0 + C[:, 0] * c - C[:, 1] * s, y0 + C[:, 0] * s + C[:, 1] * c], 1), grosor, S, r)
        if estado == 0:
            for q in range(max(2, int(round(7 * dens * H / u / 1.0)))):
                renglon(r.uniform(-.05, .45) * W, r.uniform(.08, .95) * H, r.uniform(.028, .050) * u, r.uniform(.25, .6) * W, r.uniform(.0030, .0050) * u, r.uniform(-.10, .03), .75)
        elif estado == 1:
            paso = .150 * u / max(.4, dens)
            y = .02 * H
            while y < H * 1.06:
                a = r.uniform(.070, .112) * u
                renglon(r.uniform(-.18, -.02) * W, y + r.uniform(-.02, .02) * u, a, W * 1.2, r.uniform(.0085, .0155) * u, r.uniform(-.11, -.02), .80)
                y += paso * r.uniform(.8, 1.15)
        else:
            cx, cy, R = r.uniform(.24, .36) * W, r.uniform(.34, .48) * H, .135 * u
            a = np.linspace(0, 2 * np.pi * 8.5, 330)               # el tachón: vueltas encimadas
            rr = R * (.62 + .38 * np.sin(a * 1.37 + 1) * np.cos(a * .31))
            P = np.stack([cx + np.cos(a) * rr * 1.05 + np.sin(a * .23) * R * .25, cy + np.sin(a) * rr * .80 + np.cos(a * .17) * R * .2], 1)
            _trazo(m, P, .0125 * u, S, r)
            z = np.array([(cx - .10 * u, cy - .25 * u), (cx + .06 * u, cy - .33 * u), (cx - .05 * u, cy - .22 * u), (cx + .11 * u, cy - .29 * u), (cx + .0 * u, cy - .19 * u), (cx + .13 * u, cy - .235 * u)])
            _trazo(m, _curva(z, 14), .0105 * u, S, r)
            for q in range(max(1, int(round(3 * dens)))):
                renglon(r.uniform(.55, .9) * W, r.uniform(.10, .3) * H, r.uniform(.022, .034) * u, r.uniform(.35, .6) * H, r.uniform(.0028, .0040) * u, math.pi / 2 + r.uniform(-.08, .08))
        return m
    return _memo(("gara", W, H, seed, estado, round(dens, 2)), haz)


def tg_garabatos(A, B, i, n, p, seed):
    return B                                             # prohibido tachar con rayones: queda en corte seco
    H, W = B.shape[:2]
    u = min(W, H)
    dens = max(.3, p.get("trazos", 46) / 46.0)
    a1, a2 = max(1, int(round(n * .30))), max(2, int(round(n * .66)))
    est = 0 if i < a1 else 1 if i < a2 else 2
    base = A if est < 2 else B                                     # el corte va escondido en el cambio de escritura
    m = _escritura(W, H, seed, est, dens)
    r = _rng("hierve", seed, i // 2)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), r.uniform(-.35, .35), 1 + r.uniform(-.004, .004))      # la línea «hierve» cada 2 cuadros
    M[0, 2] += r.uniform(-.003, .003) * u
    M[1, 2] += r.uniform(-.003, .003) * u
    m = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    tiza = np.clip(1.02 + .30 * _grano(W, H, i // 2), .55, 1)      # grano seco dentro del trazo
    m = (m * tiza).astype(np.uint8)
    f = cv2.convertScaleAbs(base, alpha=(.86, .52, .80)[est])
    halo = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .007 * u / 4)
    halo = cv2.resize(halo, (W, H), interpolation=cv2.INTER_LINEAR)
    col = _col(p.get("color"), "#fbf6ea")
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(halo, alpha=.28 * float(c) / 255.0) for c in col]))
    lay = np.empty_like(B)
    lay[:] = col.astype(np.uint8)
    return _mix(f, lay, m)


# ----------------------------------------------------------------------------- persiana de líneas
def _tinta_dura(img, umbral, claro=False):
    """La imagen como grabado: contraste local + punteado en los medios tonos."""
    H, W = img.shape[:2]
    u = min(W, H)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    s = cv2.resize(g, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    med = cv2.resize(cv2.GaussianBlur(s, (0, 0), .10 * u / 8), (W, H), interpolation=cv2.INTER_LINEAR)
    lo, hi = np.percentile(s, 4), np.percentile(s, 96)
    g = np.clip((g - lo) / max(.08, hi - lo), 0, 1) * .55 + np.clip((g - med) * 2.6 + .5, 0, 1) * .45
    x = g + _memo(("pun", W, H), lambda: cv2.GaussianBlur(_grano(W, H, 2), (0, 0), max(.5, .0009 * u)) * .55, 24) * (.9 - np.abs(g - .5))
    um = umbral + (-.17 if claro else .06)
    return np.clip((x - um) * 9 + .5, 0, 1), g


def tg_persiana(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    u = min(W, H)
    paso = max(1, int(p.get("paso", 2)))
    if i >= n - paso:
        return B
    ranuras = max(1, int(math.ceil((n - paso) / float(paso))))
    k = i // paso
    mitad = (ranuras + 1) // 2
    src, orden = (A, ("umbral", "lineas", "claro")) if k < mitad else (B, ("barrido", "lineas", "umbral"))
    fase = orden[(k if k < mitad else k - mitad) % 3]
    um = float(p.get("umbral", .45))
    negro, blanco = np.array((12, 9, 8), np.float32), np.array((240, 246, 248), np.float32)
    if fase == "barrido":                                          # la imagen se corre de lado: vetas horizontales de alto contraste
        t_, g = _tinta_dura(_zoom(src, 1.12), um)
        s = cv2.resize(t_, (max(8, W // 48), H), interpolation=cv2.INTER_AREA)
        s = np.roll(s, _rng("bar", seed).randint(1, 9), 1)
        t_ = cv2.resize(cv2.GaussianBlur(s, (0, 0), 1.2, sigmaY=.6), (W, H), interpolation=cv2.INTER_CUBIC)
        t_ = np.clip((t_ + (_ruido(W, H, .02 * u, seed + 9) - .5) * .35 - .32) * 2.6, 0, 1)
    elif fase == "lineas":                                         # trama de líneas: el grosor de cada raya lo da la luz de la imagen
        per = max(5.0, p.get("linea", .0175) * u)
        _, g = _tinta_dura(src, um)
        gs = cv2.GaussianBlur(cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), .0020 * u)
        gs = cv2.resize(gs, (W, H), interpolation=cv2.INTER_LINEAR)
        x = (np.arange(W, dtype=np.float32) + (i % paso) * per * .5) / per
        tri = np.abs((x % 1.0) - .5) * 2
        gr = .10 + .82 * _suave(um - .32, um + .34, gs)
        t_ = np.clip((gr - tri[None]) * per * .5 + .5, 0, 1)
    else:
        t_, _ = _tinta_dura(src, um, fase == "claro")
    f = negro + (blanco - negro) * t_[..., None]
    f = np.clip(f + _grano(W, H, i)[..., None] * 6, 0, 255).astype(np.uint8)
    return cv2.add(f, _florecer(f, 200, .16, .010))


# ----------------------------------------------------------------------------- explosión radial
def _hebras(W, H, cx, cy, seed, dens):
    """Textura de hebras radiales finas (0..1) y radio normalizado: ruido en polares, muy fino en ángulo y largo en radio."""
    def haz():
        w, h = W // 2, H // 2
        r = _rng("hebra", seed)
        nr, R = 420, max(math.hypot(x - cx, y - cy) for x in (0, W) for y in (0, H)) / 2.0
        pol = np.zeros((2400, nr), np.float32)
        for na, nl, pe in ((int(1100 * dens), 7, .52), (int(420 * dens), 5, .32), (int(120 * dens), 3, .22)):
            z = r.rand(max(8, na), nl).astype(np.float32) ** 1.7
            pol += cv2.resize(np.vstack([z, z[:1]]), (nr, 2400), interpolation=cv2.INTER_LINEAR) * pe
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        x, y = xx - cx / 2, yy - cy / 2
        d = np.sqrt(x * x + y * y) / R
        a = (np.arctan2(y, x) / (2 * np.pi) + .5) * 2398
        v = cv2.remap(pol, d * (nr - 1), a.astype(np.float32), cv2.INTER_LINEAR)
        v = (v - v.min()) / (v.max() - v.min() + 1e-6)
        return cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(d, (W, H), interpolation=cv2.INTER_LINEAR)
    return _memo(("heb", W, H, round(cx), round(cy), seed, round(dens, 2)), haz)


def tg_radial(A, B, i, n, p, seed):
    """Medido: 4 cuadros casi blancos con hebras, 3 a oscuras, 4 de rebote. Aquí: arranque sobre A, golpe, 1 cuadro negro, rebote sobre B."""
    H, W = B.shape[:2]
    u = min(W, H)
    cx, cy = p.get("centro", (.5, .5))
    dens = max(.3, p.get("trazos", 90) / 90.0)
    doble = p.get("doble", True) and n >= 6
    corte = max(1, int(round(n * .38)))
    osc = doble and i == corte
    if i < corte:
        k, src = (.42 if i == 0 and corte > 1 else 1.0 if i < corte - 1 or corte == 1 else .92), A
    elif osc:
        k, src = .16, B
    else:
        j = i - corte - (1 if doble else 0)
        k, src = (.86 if doble else .95) * (1 - j / float(max(1, n - corte - (1 if doble else 0)))) ** 1.35, B
    v, d = _hebras(W, H, cx * W, cy * H, "%s%d" % (seed, (i // 2) % 2), dens)
    base = PE.zoom_blur(src, .04 + .34 * k, 7 + int(9 * k), cx, cy)
    if osc:
        base = cv2.convertScaleAbs(base, alpha=.20)
    # luz del estallido: centro quemado, hebras que cortan hacia afuera, esquinas que caen
    fuera = _suave(.10, .85, d)
    x = np.clip((1.16 - .62 * d) - (.75 * fuera) * (1 - v) ** 1.6 * (1.25 - .35 * k), 0, 1.2)
    x = x + np.exp(-(d / (.10 + .20 * k)) ** 2) * .9
    x = np.clip(x * (k ** .75) * 1.06, 0, 1)
    if k < .6:                                                     # al apagarse solo quedan hebras sueltas
        x = x * _suave(.62 - k * .8, 1.0 - k * .4, v + .55 * np.exp(-(d / .22) ** 2) * k * 2)
    col = _col(p.get("color"), "#ffffff")
    rosa = _col(p.get("mancha"), "#f3a9b4")
    m = (np.exp(-((d - .17) / .09) ** 2) * _ruido(W, H, .24 * u, seed + 2) * .42 * min(1.0, k * 1.2))[..., None]
    luz = np.clip((col * (1 - m) + rosa * m) * x[..., None] * (1 + .05 * _grano(W, H, i)[..., None]), 0, 255).astype(np.uint8)
    f = cv2.addWeighted(base, 1 - .55 * k, base, 0, 0) if k > .3 else base
    f = _pantalla(f, luz)
    if k > .7:                                                     # en el golpe las hebras oscuras también muerden la imagen
        f = cv2.multiply(f, _gris3(np.clip(1.02 - .55 * fuera * (1 - v) ** 2, 0, 1)), scale=1 / 255.0)
    return f


# ----------------------------------------------------------------------------- tapa de lente
def _tapa_img(D, col):
    """Tapa de lente vista de frente (BGR, alfa): borde moleteado, escalón, anillos torneados, dos pestañas y reflejo barrido."""
    def haz():
        S = D + 8
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
        x, y = (xx - S / 2) / (D / 2.0), (yy - S / 2) / (D / 2.0)
        d, a = np.sqrt(x * x + y * y), np.arctan2(y, x)
        base = np.maximum(col, 19.0)
        l = np.full((S, S), 1.0, np.float32)
        l += .22 * np.sin(d * 330) * (d < .80) * .35                                      # torneado fino
        dif = .5 + .5 * np.cos(2 * (a + .9))                                              # reflejo anisótropo del torneado
        l += 1.25 * dif ** 3.5 * _suave(-.05, .75, d) * (d < .80) + .5 * (.5 + .5 * np.cos(4 * (a - .3))) ** 5 * (d < .80) * d
        l += np.where((d > .92) & (d < 1.0), .9 * (np.sin(a * 150) > 0) - .15, 0)          # moleteado
        for r0, w, v in ((.80, .010, -.75), (.815, .008, 1.9), (.905, .010, -.7), (.92, .006, 1.3), (.30, .006, .55), (.312, .006, -.5)):
            l += v * np.exp(-((d - r0) / w) ** 2) * (.55 + .75 * np.clip(-(x * .5 + y * .85), -.4, 1))
        for sg in (-1, 1):                                                                 # pestañas a presión
            q = (np.abs(x - sg * .60) < .115) & (np.abs(y) < .20)
            l = np.where(q, 1.35 + .55 * (np.sin(y * 150) > 0), l)
            l += .9 * np.exp(-((np.abs(x - sg * .60) - .115) / .006) ** 2) * (np.abs(y) < .20)
        l += .9 * np.clip(-(x * .45 + y * .8), 0, 1) * _suave(.2, 1, d) + 2.2 * np.exp(-((d - .985) / .012) ** 2) * np.clip(.35 - (x * .45 + y * .8), 0, 1)                    # luz de arriba
        im = np.clip(base[None, None] * l[..., None] + (l[..., None] - 1).clip(0) * 16, 0, 255).astype(np.uint8)
        return im, (np.clip((1 - d) * D / 2 + .5, 0, 1) * 255).astype(np.uint8)
    return _memo(("tapa", D, tuple(np.round(col))), haz)


def tg_tapa(A, B, i, n, p, seed):
    """Medido: de 8 % a más de 100 % del ancho en 18 cuadros; los últimos 4 son los que aceleran; 1 cuadro negro y corte."""
    H, W = B.shape[:2]
    u = min(W, H)
    cubre = p.get("cubre", .7)                                     # fracción de la transición en que ya tapó
    col = _col(p.get("color"), "#0a0a0a")
    cx, cy = p.get("centro", (.5, .62))
    nc = max(2, int(round(n * cubre)))
    if i < nc:
        q = (i + 1) / float(nc)
        lleno = 2.3 * math.hypot(W, H) / u                         # diámetro final, en lados cortos
        esc = lambda q_: .10 * (lleno / .10) ** (.30 * q_ + .70 * q_ ** 3.2)
        D, D0 = esc(q) * u, esc(max(0.0, q - 1.0 / nc)) * u
        lado = 1 if _rng("tapa", seed).rand() < .5 else -1
        v = (1 - q) ** 1.2
        px, py = cx * W + lado * v * .34 * W, cy * H - math.sin(min(1.0, q * 1.1) * math.pi) * .20 * H - v * .30 * H + (H * .5 - cy * H) * q ** 3
        px = px + (W / 2 - px) * q ** 4
        f = _zoom(A, 1 + .05 * q)
        ang = lado * (150 * (1 - q) - 20)
        forma = p.get("forma", "tapa")
        R0 = 1100
        if forma == "tapa":
            im, al = _tapa_img(R0, col)
        else:                                                      # mancha lisa de orilla irregular
            def liso():
                S = R0 + 8
                yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
                a = np.arctan2(yy - S / 2, xx - S / 2)
                d = np.hypot(xx - S / 2, yy - S / 2) / (R0 / 2.0)
                r_ = _rng("liso", seed).uniform(0, 6.28, 4)
                br = .90 + .04 * np.sin(3 * a + r_[0]) + .03 * np.sin(5 * a + r_[1]) + .02 * np.sin(9 * a + r_[2])
                im_ = np.clip(col[None, None] * (1.1 - .25 * d[..., None]) + 4, 0, 255).astype(np.uint8)
                return im_, (np.clip((br - d) * R0 / 2 + .5, 0, 1) * 255).astype(np.uint8)
            im, al = _memo(("liso", seed, tuple(np.round(col))), liso)
        S = im.shape[0]
        tilt = .55 + .45 * min(1.0, q * 1.35)                      # llega ladeada y se pone de frente
        k = D / float(R0)
        c_, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        G = np.array([[c_, -s_], [s_, c_]])
        L = np.diag((k, k * tilt))
        T = np.array([[math.cos(.5 * lado), -math.sin(.5 * lado)], [math.sin(.5 * lado), math.cos(.5 * lado)]])
        Q = T @ L @ T.T @ G
        M = np.float32(np.hstack([Q, (np.array((px, py)) - Q @ np.array((S / 2.0, S / 2.0)))[:, None]]))
        fl = cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR
        if k < .5:                                                 # reducir bien antes de girar
            z = max(16, int(S * k * 1.5))
            im, al = cv2.resize(im, (z, z), interpolation=cv2.INTER_AREA), cv2.resize(al, (z, z), interpolation=cv2.INTER_AREA)
            M[:, :2] *= S / float(z)
            fl = cv2.INTER_LINEAR
        ca = cv2.warpAffine(im, M, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE)
        ma = cv2.warpAffine(al, M, (W, H), flags=fl)
        cre = (D - D0) / max(1.0, D)                               # cuánto creció en este cuadro: desenfoque de acercamiento
        if cre > .10:
            x_, y_ = min(.98, max(.02, px / W)), min(.98, max(.02, py / H))
            ca, ma3 = PE.zoom_blur(ca, .30 * cre, 9, x_, y_), PE.zoom_blur(_gris3(ma), .30 * cre, 9, x_, y_)
            ma = ma3[..., 0]
        cerca = _suave(.60, 1.0, q)
        if cerca > .15:                                            # tan cerca del vidrio, ya no hay foco
            sg = .010 * u * cerca
            ma = cv2.resize(cv2.GaussianBlur(cv2.resize(ma, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sg / 4), (W, H), interpolation=cv2.INTER_LINEAR)
            ca = cv2.addWeighted(ca, 1 - .8 * cerca, cv2.resize(cv2.GaussianBlur(cv2.resize(ca, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sg / 4), (W, H)), .8 * cerca, 0)
            ca = cv2.convertScaleAbs(ca, alpha=1 - .72 * cerca ** 2)
        sh = cv2.resize(ma, (W // 8, H // 8), interpolation=cv2.INTER_AREA)       # sombra sobre la escena: crece y se abre
        sh = cv2.GaussianBlur(sh, (0, 0), max(1.0, (.02 + .09 * q) * u / 8))
        sh = cv2.warpAffine(sh, np.float32([[1, 0, -lado * .02 * u / 8], [0, 1, (.03 + .05 * q) * u / 8]]), sh.shape[::-1], borderMode=cv2.BORDER_REPLICATE)
        f = cv2.multiply(f, _gris3(cv2.bitwise_not(cv2.convertScaleAbs(cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR), alpha=.62))), scale=1 / 255.0)
        if i == nc - 1:
            ma = np.full_like(ma, 255)
        return _mix(f, ca, ma)
    j = i - nc
    m_ = n - nc
    if j == 0 and m_ > 2:                                          # un cuadro a oscuras
        f = np.empty_like(B)
        f[:] = np.clip(col * .7, 0, 255)
        return f
    q = (j + (0 if m_ > 2 else 1)) / float(max(1, m_))             # la cámara se acomoda: B entra pasado de luz y sin foco
    k = (1 - q) ** 1.6
    f = B
    if k > .03:
        s = cv2.GaussianBlur(cv2.resize(B, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(.4, .016 * u * k / 4))
        f = cv2.addWeighted(B, 1 - min(1.0, 1.3 * k), cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR), min(1.0, 1.3 * k), 0)
        f = cv2.add(cv2.convertScaleAbs(f, alpha=1 + .85 * k), _florecer(B, 130, .9 * k, .03))
    return _zoom(f, 1 + .03 * k)


# ----------------------------------------------------------------------------- temblor de pantalla
def tg_temblor(A, B, i, n, p, seed):
    """Medido: cada 2 cuadros otro encuadre (con la imagen repetida en espejo en la orilla), otra inclinación y otra
    exposición; el primer cuadro de cada brinco va barrido. La sacudida pierde fuerza y termina quieta."""
    H, W = B.shape[:2]
    u = min(W, H)
    paso = max(1, int(p.get("paso", 2)))
    src = A if (p.get("sobre", "B") == "A" and i < n // 2) else B
    k, tot = i // paso, max(1, int(math.ceil(n / float(paso))))
    fza = (1 - k / float(tot)) ** .75
    r = _rng("tem", seed, k)
    esp = p.get("escala", .45)
    s = 1.03 + esp * fza * r.uniform(.25, 1.0)
    g = r.uniform(0, 2 * math.pi)
    am = .15 * fza * r.uniform(.55, 1.0)
    dx, dy = math.cos(g) * am * W, math.sin(g) * am * H
    ang = r.uniform(-1, 1) * p.get("giro", 5.0) * fza
    per = r.uniform(-1, 1, 2) * .085 * fza
    S = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    D = S.copy()
    D[[0, 3], 1] += np.float32([-1, 1]) * per[0] * H                # perspectiva: un lado más cerca
    D[[0, 1], 0] += np.float32([-1, 1]) * per[1] * W
    P = cv2.getPerspectiveTransform(S, D)
    M = np.vstack([cv2.getRotationMatrix2D((W / 2, H / 2), ang, s), [0, 0, 1]])
    M[0, 2] += dx
    M[1, 2] += dy
    if r.rand() < p.get("espejo", .4) * (1 if fza > .3 else 0):
        M = M @ np.array([[-1, 0, W], [0, 1, 0], [0, 0, 1]], np.float64)
    f = cv2.warpPerspective(src, M @ P, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if i % paso == 0 and fza > .12:                                 # el brinco se ve: barrido en la dirección del salto
        f = PE.dir_blur(f, .050 * u * fza + 2, -math.degrees(g))
    ex = 1 + r.uniform(-.28, .42) * fza
    f = cv2.convertScaleAbs(f, alpha=float(ex), beta=float(10 * fza * (ex > 1)))
    ca = int(round(.0055 * u * fza))
    if ca > 0:                                                     # franja de color del golpe
        b, v, q = cv2.split(f)
        corre = lambda z, dx_: cv2.warpAffine(z, np.float32([[1, 0, dx_], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT_101)
        f = cv2.merge([corre(b, -ca), v, corre(q, ca)])
    if r.rand() < p.get("negativo", 0.0):
        f = cv2.bitwise_not(f)
    return f


SHOTS = {}
GFX = {}
POST = {}
TRANS = {"tg_iris": tg_iris, "tg_fuga": tg_fuga, "tg_quemado": tg_quemado, "tg_rasgado": tg_rasgado, "tg_mancha": tg_mancha,
         "tg_garabatos": tg_garabatos, "tg_persiana": tg_persiana, "tg_radial": tg_radial, "tg_tapa": tg_tapa, "tg_temblor": tg_temblor}
