"""Plugin ht_hipercorte_tecnicas — cámara virtual, tarjetas, rastreo y datos que se ven filmados, no armados.

SHOTS
  ht_documento   cámara virtual sobre un documento real (carta, plano, tabla, página, foto): claves con el punto que se mira, cuánto
                 ancho se ve y la inclinación; perspectiva, foco selectivo por distancia, desenfoque de movimiento de obturador,
                 luz que cae hacia las orillas, ruta de luz, pulsos, notas y renglón iluminado pegados al papel.
  ht_tarjetas    tus clips como tarjetas en un espacio 3D, sin borde blanco: la cámara viaja entre ellas y cambia de foco.
  ht_encoge      el plano completo se vuelve tarjeta con esquinas y adentro cambia de toma por corte seco; también al revés.
  ht_rastreo     cajas que siguen de verdad a las personas u objetos que marques en el primer cuadro.
GFX
  ht_horizonte   una serie de datos como barras de luz paradas en el horizonte de la toma, con su reflejo en el agua.
  ht_mono        renglones chicos en letra mono, para la fuente del dato o una lectura de instrumento.
  ht_tablero     tablero de fechas de paletas: casi negro, cada mitad con su luz.
POST
  ht_franjas     la misma toma en varias tintas a la vez, una franja por hora: el duotono contado en un cuadro.
  ht_sombra      sombra que cae desde una orilla y esconde lo que estorba.
  ht_apoyo       caída de luz debajo del texto, para que se lea sobre una toma clara sin poner caja.
  ht_lente       la óptica: nítido al centro, suave hacia las orillas, y halo cálido en las luces. Va antes de los textos ("pre": true).

Medidas tomadas del reel DgseSddIpQy: orillas suaves en todos los planos, subtítulo de 4.6 % de alto, tarjetas de 45–55 % del
ancho giradas −14° → −6°, látigos de 4 cuadros y empujes que aceleran.
"""
import os, math
import numpy as np, cv2

_K = {}


def _mono(px):
    k = ("mono", px)
    if k not in _K:
        from PIL import ImageFont
        _K[k] = ImageFont.truetype(os.path.join(PE.FONTS, "kt", "IBMPlexMono-Medium.ttf"), px)
    return _K[k]


def _rad(a):
    return math.radians(a)


def _mezcla(a, b, m):
    """a donde m = 255 y b donde m = 0; todo en uint8."""
    return cv2.add(cv2.multiply(a, m, scale=1 / 255), cv2.multiply(b, cv2.bitwise_not(m), scale=1 / 255))


def _m3(m):
    m = np.clip(m, 0, 255).astype(np.uint8)
    return m if m.ndim == 3 else cv2.merge([m, m, m])


# ----------------------------------------------------------------------------- óptica
def ht_lente(f, p, i, s, R):
    """borde 1.0 (cuánto se suavizan las orillas), desde .5 y hasta 1.15 (radio: 1 = orilla, 1.41 = esquina), px 13, halo .35."""
    H, W = f.shape[:2]
    U = PE.corto(W, H)
    k = ("lente", W, H, p.get("desde", .5), p.get("hasta", 1.15), p.get("borde", 1.0))
    if k not in _K:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        m = np.clip((r - k[3]) / (k[4] - k[3]), 0, 1)
        _K[k] = _m3(m * m * (3 - 2 * m) * 255 * k[5])
    ch = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(ch, (0, 0), max(p.get("px", 13) * U / 1080 / 4, .3)), (W, H), interpolation=cv2.INTER_LINEAR)
    f = _mezcla(bl, f, _K[k])
    if p.get("halo", .35) > 0:
        hi = cv2.GaussianBlur(cv2.subtract(ch, (140, 140, 140, 0)), (0, 0), 8 * U / 1080 + 1)
        h = p.get("halo", .35)
        hi = cv2.merge([cv2.convertScaleAbs(c, alpha=a * h * 1.6) for c, a in zip(cv2.split(hi), (.45, .7, 1.0))])
        f = cv2.add(f, cv2.resize(hi, (W, H), interpolation=cv2.INTER_LINEAR))
    return f


def ht_sombra(f, p, i, s, R):
    """Oscurece una orilla para esconder lo que estorba en la toma (un pie de foto, plantas, un letrero): de "abajo" | "arriba" |
    "izquierda" | "derecha"; y .8 (dónde empieza la sombra, medido hacia esa orilla), suave .16, min 0."""
    H, W = f.shape[:2]
    d = p.get("de", "abajo")
    k = ("sombra", W, H, d, p.get("y", .8), p.get("suave", .16), p.get("min", 0))
    if k not in _K:
        n = H if d in ("abajo", "arriba") else W
        t = np.linspace(0, 1, n, dtype=np.float32)
        t = 1 - t if d in ("arriba", "izquierda") else t
        m = 1 - np.clip((t - k[4] + k[5]) / max(k[5], 1e-3), 0, 1)
        m = k[6] + (1 - k[6]) * m * m * (3 - 2 * m)
        m = np.broadcast_to(m[:, None] if n == H and d in ("abajo", "arriba") else m[None, :], (H, W))
        _K[k] = _m3(m * 255)
    return cv2.multiply(f, _K[k], scale=1 / 255)


def ht_apoyo(f, p, i, s, R):
    """Caída de luz debajo del texto, tan suave que no se ve como caja: x, y, w, h (fracción del cuadro), luz .62."""
    H, W = f.shape[:2]
    k = ("apoyo", W, H, p.get("x", .5), p.get("y", .5), p.get("w", .34), p.get("h", .2), p.get("luz", .62))
    if k not in _K:
        yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
        d = ((xx / W - k[3]) / (k[5] / 2)) ** 2 + ((yy / H - k[4]) / (k[6] / 2)) ** 2
        _K[k] = _m3(cv2.resize((1 - (1 - k[7]) * np.exp(-d * .7)) * 255, (W, H), interpolation=cv2.INTER_LINEAR))
    return cv2.multiply(f, _K[k], scale=1 / 255)


def ht_franjas(f, p, i, s, R):
    """La misma toma en varias tintas a la vez: una franja por hora del día, como las fotos hechas a rebanadas de tiempo. El plano va con
    "look": "none". looks: una por franja; luces: exposición de cada una; claves [{"f", "w": [peso de cada franja], "ease"}]: el ancho se
    reparte según el peso, así que una franja con todo el peso llena el cuadro. "dir": "cols" | "rows"."""
    L = p["looks"]
    H, W = f.shape[:2]
    fil = p.get("dir", "cols") == "rows"
    w = np.maximum(_clave(p["claves"], i, {"w": [1.0] * len(L)})["w"], 0)
    lim = np.concatenate([[0], np.cumsum(w) / max(sum(w), 1e-6)]) * (H if fil else W)
    out = np.empty_like(f)
    for j, lk in enumerate(L):
        a, b = int(round(lim[j])), int(round(lim[j + 1]))
        if b <= a:
            continue
        z = f[a:b] if fil else f[:, a:b]
        z = PE.grade(cv2.convertScaleAbs(z, alpha=p.get("luces", [1.0] * len(L))[j]), lk)
        if fil:
            out[a:b] = z
        else:
            out[:, a:b] = z
    return out


# ----------------------------------------------------------------------------- claves de cámara
def _clave(C, t, campos, log=()):
    """Interpola una lista de claves [{"f": cuadro, ...}]. La curva ("ease") es la de llegada a cada clave."""
    if t <= C[0]["f"]:
        a = b = C[0]
        q = 0.0
    elif t >= C[-1]["f"]:
        a = b = C[-1]
        q = 0.0
    else:
        a, b = next((x, y) for x, y in zip(C, C[1:]) if t <= y["f"])
        q = PE.EASE[b.get("ease", "inout")]((t - a["f"]) / float(b["f"] - a["f"]))
    o = {}
    for k, d in campos.items():
        x, y = a.get(k, d), b.get(k, d)
        if isinstance(x, (list, tuple)):
            o[k] = [PE.lerp(u, v, q) for u, v in zip(x, y)]
        elif k in log:
            o[k] = math.exp(PE.lerp(math.log(x), math.log(y), q))
        else:
            o[k] = PE.lerp(x, y, q)
    return o


def _giro(rx, ry, rz):
    """rx > 0: lo de arriba se aleja; ry > 0: lo de la derecha se aleja; rz: giro dentro del cuadro."""
    a, b, c = _rad(rx), _rad(ry), _rad(rz)
    X = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, -math.sin(b)], [0, 1, 0], [math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z


# ----------------------------------------------------------------------------- documento
_CAMPOS = {"c": [.5, .5], "a": 1.0, "rx": 0.0, "ry": 0.0, "rz": 0.0, "en": [0.0, 0.0]}


def _hoja(R, src):
    """El documento completo y sus mitades (para que el texto fino no parpadee al verse de lejos)."""
    k = ("hoja", src)
    if k not in _K:
        p = src if os.path.isabs(src) else os.path.join(R.base, src)
        im = cv2.imread(p)
        if im is None:
            raise SystemExit(PE._falta(p))
        L = [im]
        while max(L[-1].shape[:2]) > 900:
            L.append(cv2.resize(L[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        _K[k] = L
    return _K[k]


def _homografia(W, H, w, h, K):
    """De píxeles del documento (w x h) a pantalla, más los coeficientes de q = distancia mirada / distancia de cada píxel."""
    F = 1.25 * max(W, H)
    G = _giro(K["rx"], K["ry"], K["rz"])
    D = K["a"] * F / W
    cx, cy = W / 2 + K["en"][0] * W, H / 2 + K["en"][1] * H
    A = np.array([[F, 0, cx], [0, F, cy], [0, 0, 1.0]]) @ np.column_stack([G[:, 0], G[:, 1], [0, 0, D]])
    A = A @ np.array([[1 / w, 0, -K["c"][0]], [0, 1 / w, -K["c"][1] * h / w], [0, 0, 1.0]])
    n = G[:, 2]
    n2 = n[2] if abs(n[2]) > 1e-3 else 1e-3
    return A, (n[0] / (F * n2), n[1] / (F * n2), cx, cy)


def _foco(f, px, U):
    """Desenfoque progresivo: px (float32, H x W) es cuánto se desenfoca cada píxel. Tres niveles calculados en chico."""
    H, W = f.shape[:2]
    if float(px.max()) < 1.2:
        return f
    ant, na = f, 0.0
    for nivel, d, sg in ((4, 2, 2.0), (12, 4, 3.0), (30, 8, 3.75)):
        nv = nivel * U / 1080
        m = np.clip((px - na) / max(nv - na, 1e-3), 0, 1)
        if float(m.max()) <= .01:
            break
        ch = cv2.resize(f, (max(W // d, 2), max(H // d, 2)), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(ch, (0, 0), max(sg * U / 1080, .3)), (W, H), interpolation=cv2.INTER_LINEAR)
        m = np.clip(m * 255, 0, 255).astype(np.uint8)
        ant = _mezcla(bl, ant, _m3(m) if f.ndim == 3 else m)
        na = nv
    return ant


def _proyecta(A, P):
    q = np.column_stack([P, np.ones(len(P))]) @ A.T
    return q[:, :2] / np.where(np.abs(q[:, 2:]) < 1e-6, 1e-6, q[:, 2:]), q[:, 2]


def ht_documento(R, s, i, k):
    """src: imagen del documento (o clip: una pantalla con video). claves: [{"f", "c": [x, y] (punto mirado, fracción del documento),
    "a": ancho visible (fracción del ancho del documento), "rx", "ry", "rz", "en": [dx, dy] (desplaza el punto en pantalla), "ease"}].
    look_doc: color del papel. desenfoque 40 (px a media distancia), obturador .5, luz {"r": .75, "min": .06, "en": [0, 0]}, fondo.
    ruta {"p": [[x, y]…], "f": [entra, llega], "color", "grosor"}; pulsos [{"p", "f"}]; notas [{"p", "f", "t": [renglones], "d": [dx, dy]}];
    resalta {"caja": [x0, y0, x1, y1], "f", "resto": .3}: baja la luz de todo menos ese renglón."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    video = str(s["src"]).lower().endswith((".mp4", ".mov", ".webm", ".mkv"))
    L = [R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1))] if video else _hoja(R, s["src"])
    h0, w0 = L[0].shape[:2]
    C = s["claves"]
    ob = s.get("obturador", .5)
    K = _clave(C, i, _CAMPOS, ("a",))
    # cuánto se mueve la imagen durante la exposición: decide cuántas pasadas y a qué tamaño
    mira = np.float64([[.5, .5], [0, 0], [1, 0], [0, 1], [1, 1]]) * [W, H]
    A, q = _homografia(W, H, w0, h0, K)
    Ai = np.linalg.inv(A)
    en_doc, _ = _proyecta(Ai, mira)
    A2, _ = _homografia(W, H, w0, h0, _clave(C, i + ob, _CAMPOS, ("a",)))
    mov = _proyecta(A2, en_doc)[0] - mira
    des = float(np.percentile(np.abs(mov).max(1), 60)) if np.isfinite(mov).all() else 0.0
    n = 1 if des < U * .0035 else int(np.clip(math.ceil(des / (U * .0045)), 5, 22))      # con pocas pasadas se ve imagen doble o una rejilla
    e = 1.0 if n == 1 or des < U * .012 else (.5 if des < U * .05 else .375)            # con mucho movimiento se calcula en chico: no se nota
    w1, h1 = int(W * e), int(H * e)
    E = np.diag([e, e, 1.0])
    esc = W / K["a"] * e / w0                                 # píxeles de pantalla por píxel del documento
    niv = min(max(int(math.floor(math.log2(max(1 / max(esc, 1e-6), 1)) + .15)), 0), len(L) - 1)
    im = L[niv]
    hh, ww = im.shape[:2]
    fondo = PE.hex2bgr(s.get("fondo", "#000106"))
    acc = np.zeros((h1, w1, 3), np.float32)
    for j in range(n):
        Kj = K if n == 1 else _clave(C, i + ob * (j / (n - 1) - .5) * 1.0, _CAMPOS, ("a",))
        Aj, _ = _homografia(W, H, ww, hh, Kj)
        cv2.accumulate(cv2.warpPerspective(im, E @ Aj, (w1, h1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fondo), acc)
    f = cv2.convertScaleAbs(acc, alpha=1.0 / n)
    if n > 1 and des * e / (n - 1) > 1.6:                     # el hueco entre pasada y pasada se cierra con un desenfoque chico
        f = cv2.GaussianBlur(f, (0, 0), min(des * e / (n - 1) * .42, 6))
    if e != 1.0:
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR)
    f = PE.grade(f, s.get("look_doc", "none"))
    # q: 1 en el plano mirado, < 1 lejos, > 1 cerca; <= 0 es más allá del horizonte
    sw, sh = W // 4, H // 4
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32) * 4 + 2
    Q = 1 + q[0] * (xx - q[2]) + q[1] * (yy - q[3])
    luz = s.get("luz", {})
    ox, oy = luz.get("en", [0, 0])
    d2 = ((xx - W / 2 - ox * W) / (luz.get("r", .75) * W * .62)) ** 2 + ((yy - H / 2 - oy * H) / (luz.get("r", .75) * H * .62)) ** 2
    cae = luz.get("min", .06) + (1 - luz.get("min", .06)) * np.exp(-d2 * .8)
    cae *= np.clip(Q * 2.2 - .25, 0, 1)
    ink = None
    ru, pu, no = s.get("ruta"), s.get("pulsos", []), s.get("notas", [])
    if ru or pu:
        ink = np.zeros((H, W), np.uint8)
        gr = max(int(round((ru or {}).get("grosor", 4) * U / 1080)), 1)
        if ru:
            a, b = ru.get("f", [0, s["dur"]])
            av = PE.EASE[ru.get("ease", "inout")](PE.clamp((i + 1 - a) / max(b - a, 1)))
            P = np.float64(ru["p"]) * [w0, h0]
            lar = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            tt = np.linspace(0, lar[-1] * av, 90)
            X = np.column_stack([np.interp(tt, lar, P[:, 0]), np.interp(tt, lar, P[:, 1])])
            S, z = _proyecta(A, X)
            if av > 0:
                for a_ in range(len(S) - 1):
                    if z[a_] > 0 and z[a_ + 1] > 0 and np.abs(S[a_:a_ + 2]).max() < 20000:
                        cv2.line(ink, tuple(int(v * 8) for v in S[a_]), tuple(int(v * 8) for v in S[a_ + 1]), int(70 + 150 * (a_ / 89) ** 1.6), gr, cv2.LINE_AA, 3)
                if z[-1] > 0 and np.abs(S[-1]).max() < 20000:
                    cv2.circle(ink, tuple(int(v * 8) for v in S[-1]), int(gr * 2.1 * 8), 255, -1, cv2.LINE_AA, 3)
        for p_ in pu:
            j = i - p_.get("f", 0)
            if j < 0:
                continue
            c = np.float64(p_["p"]) * [w0, h0]
            t = np.linspace(0, 2 * math.pi, 40)
            for o in range(int(j // 15) + 1):
                e_ = j - o * 15
                if e_ > 30:
                    continue
                rr = p_.get("r", .035) * K["a"] * w0 * (.12 + 2.1 * PE.EASE["out"](e_ / 30))
                S, z = _proyecta(A, np.column_stack([c[0] + rr * np.cos(t), c[1] + rr * np.sin(t)]))
                if (z > 0).all() and np.abs(S).max() < 20000:
                    cv2.polylines(ink, [np.int32(S * 8)], True, int(235 * (1 - e_ / 30) ** 1.3), max(gr - 1, 1), cv2.LINE_AA, 3)
            S, z = _proyecta(A, c[None])
            if z[0] > 0:
                cv2.circle(ink, tuple(int(v * 8) for v in S[0]), int(gr * 1.9 * 8 * min(1, (j + 1) / 3)), 255, -1, cv2.LINE_AA, 3)
    re = s.get("resalta")
    if re and i >= re.get("f", 0):
        x0, y0, x1, y1 = re["caja"]
        S, z = _proyecta(A, np.float64([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) * [w0, h0])
        m = np.zeros((sh, sw), np.uint8)
        if (z > 0).all():
            cv2.fillConvexPoly(m, np.int32(S / 4), 255, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), U * .012 / 4 * 1.6).astype(np.float32) / 255
        t = PE.clamp((i - re.get("f", 0) + 1) / 4)
        cae = cae * (1 - t * (1 - re.get("resto", .3)) * (1 - m)) * (1 + t * .25 * m)
    coc = np.abs(1 - Q / s.get("q_foco", 1.0)) / .5 * s.get("desenfoque", 40) * U / 1080
    coc = np.clip(coc - s.get("nitido", 2.0) * U / 1080, 0, 46)
    coc = cv2.resize(coc, (W, H), interpolation=cv2.INTER_LINEAR)
    f = _foco(f, coc, U)
    f = cv2.multiply(f, cv2.resize(_m3(np.clip(cae, 0, 1.25) * 204), (W, H), interpolation=cv2.INTER_LINEAR), scale=1 / 204)
    if ink is not None:
        ink = _foco(ink, coc, U)
        col = PE.hex2bgr((ru or {}).get("color", s.get("acento", "#ffb057")))
        gl = cv2.resize(cv2.GaussianBlur(cv2.resize(ink, (sw, sh), interpolation=cv2.INTER_AREA), (0, 0), U * .009 / 4 * 2.4), (W, H), interpolation=cv2.INTER_LINEAR)
        f = _mezcla(np.full_like(f, col), f, cv2.merge([ink] * 3))
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(gl, alpha=1.25 * c / 255) for c in col]))
    for nt in no:
        j = i - nt.get("f", 0)
        if j < 0:
            continue
        S, z = _proyecta(A, (np.float64(nt["p"]) * [w0, h0])[None])
        if z[0] > 0:
            _nota(f, S[0], nt, j, U)
    return f


def _nota(f, P, nt, j, U):
    """Nota de cartógrafo: línea corta y uno o dos renglones chicos en mono que se teclean."""
    px = max(int(nt.get("size", .0195) * U), 8)
    fn = _mono(px)
    dx, dy = nt.get("d", [.05, -.07])
    q = PE.EASE["out"](PE.clamp((j + 1) / 5))
    col = PE.hex2bgr(nt.get("color", "#f4ead2"))
    x1, y1 = P[0] + dx * U * q, P[1] + dy * U * q
    cv2.line(f, (int(P[0] + dx * U * .16), int(P[1] + dy * U * .16)), (int(x1), int(y1)), col, max(int(U * .0013), 1), cv2.LINE_AA)
    from PIL import Image, ImageDraw
    der = dx >= 0
    tx = nt["t"]
    an = max(int(fn.getlength(t)) for t in tx) + 6
    al = int(px * 1.42) * len(tx) + 4
    x0 = int(x1 + U * .008) if der else int(x1 - U * .008 - an)
    y0 = int(y1 - al * (.5 if abs(dy) < .02 else (1 if dy < 0 else 0)))
    H, W = f.shape[:2]
    if x0 < 0 or y0 < 0 or x0 + an > W or y0 + al > H:
        return
    im = Image.fromarray(f[y0:y0 + al, x0:x0 + an])
    d = ImageDraw.Draw(im, "RGBA")
    for n, t in enumerate(tx):
        v = t[:max(0, int((j - 2 - n * 3) * 2.4))]
        if v:
            d.text((2, 1 + n * int(px * 1.42)), v, font=fn, fill=(*col, 235 if n == 0 else 165))
    f[y0:y0 + al, x0:x0 + an] = np.asarray(im)


# ----------------------------------------------------------------------------- tarjetas en el espacio
_CAM = {"p": [0.0, 0.0, 0.0], "rz": 0.0, "z": 1.0}


def _tarjetas_en(f, s, ims, t, e, W, H, U):
    """Compone una pasada: f es el fondo (ya a la escala e)."""
    w1, h1 = f.shape[1], f.shape[0]
    K = _clave(s["claves"], t, _CAM)
    cx, cy, cz = K["p"]
    c, sn = math.cos(_rad(K["rz"])), math.sin(_rad(K["rz"]))
    orden = sorted(range(len(ims)), key=lambda j: -s["tarjetas"][j]["p"][2])
    for j in orden:
        T = s["tarjetas"][j]
        im = ims[j]
        hh, ww = im.shape[:2]
        G = _giro(*T.get("r", [0, 0, 0]))
        a, b = T["w"] / 2, T["w"] / 2 * hh / ww
        P = np.float64([[-a, -b, 0], [a, -b, 0], [a, b, 0], [-a, b, 0]]) @ G.T + np.float64(T["p"])
        Z = P[:, 2] - cz
        if Z.min() < .08:
            continue
        x, y = (P[:, 0] - cx) / Z, (P[:, 1] - cy) / Z
        q = np.float32(np.column_stack([W / 2 + W * (x * c - y * sn), H / 2 + W * (x * sn + y * c)]) * e)
        if q[:, 0].max() < 0 or q[:, 0].min() > w1 or q[:, 1].max() < 0 or q[:, 1].min() > h1:
            continue
        zz = float(T["p"][2] - cz)
        bl = np.clip(abs(1 - K["z"] / zz) * s.get("desenfoque", 46) - s.get("nitido", 3.0), 0, 30) * U / 1080 * e
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q)
        esc = np.linalg.norm(q[1] - q[0]) / ww
        src = im if esc > .55 else cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        if src is not im:
            M = M @ np.diag([2.0, 2.0, 1.0])
        t_ = cv2.warpPerspective(src, M, (w1, h1), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((h1, w1), np.uint8)
        cv2.fillConvexPoly(m, np.int32(np.round(q * 8)), 255, cv2.LINE_AA, 3)
        if bl > 1:
            d = 4 if bl > 5 else 2
            t_ = cv2.resize(cv2.GaussianBlur(cv2.resize(t_, (w1 // d, h1 // d), interpolation=cv2.INTER_AREA), (0, 0), bl / d), (w1, h1), interpolation=cv2.INTER_LINEAR)
            m = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (w1 // d, h1 // d), interpolation=cv2.INTER_AREA), (0, 0), bl / d), (w1, h1), interpolation=cv2.INTER_LINEAR)
        sm = cv2.GaussianBlur(cv2.resize(m, (w1 // 8, h1 // 8), interpolation=cv2.INTER_AREA), (0, 0), 3.2 * U / 1080 + .6)
        sm = cv2.warpAffine(cv2.resize(sm, (w1, h1), interpolation=cv2.INTER_LINEAR), np.float32([[1, 0, U * .006 * e], [0, 1, U * .02 * e]]), (w1, h1))
        f = cv2.multiply(f, cv2.merge([255 - cv2.convertScaleAbs(sm, alpha=.72)] * 3), scale=1 / 255)
        f = _mezcla(t_, f, cv2.merge([m] * 3))
    return f


def ht_tarjetas(R, s, i, k):
    """tarjetas [{"src", "in", "look", "p": [x, y, z] (z 1 = tamaño real; más grande, más lejos), "w": ancho en cuadros de pantalla,
    "r": [rx, ry, rz], "foco": [x, y], "zoom", "ar"}]; claves de cámara [{"f", "p": [x, y, z], "rz", "z": distancia enfocada, "ease"}];
    fondo {"src", "in", "look", "luz": .3, "px": 30}. Sin borde: la separación la dan la sombra y el foco."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    b = s.get("fondo", {})
    if b.get("src"):
        g = PE.grade(cv2.resize(R.plate(dict(b, cam=b.get("cam", {"s": [1.15, 1.3], "rz": [-3, 3]})), i, s["dur"]), (W // 4, H // 4), interpolation=cv2.INTER_AREA), b.get("look", "teal"))
        g = cv2.convertScaleAbs(cv2.GaussianBlur(g, (0, 0), max(b.get("px", 30) * U / 1080 / 4, .5)), alpha=b.get("luz", .3))
    else:
        g = np.full((H // 4, W // 4, 3), PE.hex2bgr(b.get("color", "#04070a")), np.uint8)
    ims = []
    for T in s["tarjetas"]:
        im = R.source(T["src"]).frame(T.get("in", 0) + i / R.fps * T.get("speed", 1))
        h_, w_ = im.shape[:2]
        ar, z = T.get("ar", 16 / 9), T.get("zoom", 1.0)
        cw = min(w_, h_ * ar) / z
        ch = cw / ar
        fx, fy = T.get("foco", [.5, .5])
        x0, y0 = int(np.clip(fx * w_ - cw / 2, 0, w_ - cw)), int(np.clip(fy * h_ - ch / 2, 0, h_ - ch))
        im = im[y0:y0 + int(ch), x0:x0 + int(cw)]
        if im.shape[1] > 1300:
            im = cv2.resize(im, (1280, int(1280 / ar)), interpolation=cv2.INTER_AREA)
        ims.append(PE.grade(im, T.get("look", "none")))
    ob = s.get("obturador", .5)
    a, c = _clave(s["claves"], i, _CAM), _clave(s["claves"], i + ob, _CAM)
    zf = max(a["z"], .2)
    des = max(abs(a["p"][0] - c["p"][0]) * W / zf, abs(a["p"][1] - c["p"][1]) * W / zf, abs(a["p"][2] - c["p"][2]) / zf * W * .45, abs(a["rz"] - c["rz"]) * W * .0085)
    n = 1 if des < U * .0035 else int(np.clip(math.ceil(des / (U * .0065)), 4, 8))
    e = 1.0 if n == 1 or des < U * .012 else .5
    w1, h1 = int(W * e), int(H * e)
    fo = cv2.resize(g, (w1, h1), interpolation=cv2.INTER_CUBIC)
    if e != 1.0:
        ims = [cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for x in ims]
    if n == 1:
        return _tarjetas_en(fo, s, ims, i, e, W, H, U)
    acc = np.zeros((h1, w1, 3), np.float32)
    for j in range(n):
        cv2.accumulate(_tarjetas_en(fo.copy(), s, ims, i + ob * (j / (n - 1) - .5), e, W, H, U), acc)
    return cv2.resize(cv2.convertScaleAbs(acc, alpha=1.0 / n), (W, H), interpolation=cv2.INTER_LINEAR)


# ----------------------------------------------------------------------------- rastreo real
def _sigue(R, s):
    """Posición de cada objeto (en píxeles de la fuente) en cada cuadro: plantilla que se busca cerca y se renueva despacio."""
    k = ("sigue", s["src"], s.get("in", 0), s.get("speed", 1), s["dur"], repr(s["objetos"]))
    if k in _K:
        return _K[k]
    src = R.source(s["src"])
    q = None
    pos, pl, vel, out = [], [], [], []
    for j in range(s["dur"]):
        g = src.frame(s.get("in", 0) + j / R.fps * s.get("speed", 1))
        if q is None:
            q = 960 / g.shape[1]
        g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(g, None, fx=q, fy=q, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY), (0, 0), 1.0)
        h, w = g.shape
        if j == 0:
            for o in s["objetos"]:
                x, y = o["p"][0] * w, o["p"][1] * h
                t = int(o.get("t", 18))
                pos.append([x, y]), vel.append([0.0, 0.0])
                x0, y0 = int(np.clip(x - t, 0, w - 2 * t)), int(np.clip(y - t, 0, h - 2 * t))
                pl.append((g[y0:y0 + 2 * t, x0:x0 + 2 * t].astype(np.float32), x - x0, y - y0))
        else:
            for a, (T, ox, oy) in enumerate(pl):
                th, tw = T.shape
                px, py = pos[a][0] + vel[a][0] - ox, pos[a][1] + vel[a][1] - oy
                m = 9
                x0, y0 = int(np.clip(px - m, 0, w - tw - 1)), int(np.clip(py - m, 0, h - th - 1))
                x1, y1 = min(int(px + m) + tw + 1, w), min(int(py + m) + th + 1, h)
                if x1 - x0 < tw or y1 - y0 < th:
                    pos[a] = [pos[a][0] + vel[a][0], pos[a][1] + vel[a][1]]
                    continue
                r = cv2.matchTemplate(g[y0:y1, x0:x1], T.astype(np.uint8), cv2.TM_CCOEFF_NORMED)
                _, v, _, (bx, by) = cv2.minMaxLoc(r)
                if v > .35:
                    nx, ny = x0 + bx + ox, y0 + by + oy
                    vel[a] = [.6 * vel[a][0] + .4 * (nx - pos[a][0]), .6 * vel[a][1] + .4 * (ny - pos[a][1])]
                    pos[a] = [nx, ny]
                    T[:] = T * .9 + g[y0 + by:y0 + by + th, x0 + bx:x0 + bx + tw] * .1
                else:
                    pos[a] = [pos[a][0] + vel[a][0], pos[a][1] + vel[a][1]]
        out.append([[x / q, y / q] for x, y in pos])
    P = np.float32(out)
    for a in range(P.shape[1]):                               # se alisa: la caja no tiembla
        for c in (0, 1):
            v = np.pad(P[:, a, c], 3, mode="edge")
            P[:, a, c] = np.convolve(v, np.ones(7) / 7, "valid")
    _K[k] = P
    return P


def ht_rastreo(R, s, i, k):
    """src, in, cam y look_toma como un plano normal. objetos [{"p": [x, y] en el primer cuadro (fracción de la toma), "f": cuadro en
    que aparece, "n": rótulo, "b": [ancho, alto] de la caja en fracción del lado corto}]; une: índice desde el que salen líneas;
    color, relleno .2."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    f = PE.grade(R.plate(s, i, s["dur"]), s.get("look_toma", "none"))
    P = _sigue(R, s)[min(i, s["dur"] - 1)]
    im = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1))
    h, w = im.shape[:2]
    cam = s.get("cam", {})
    p = PE.EASE[cam.get("ease", "linear")](PE.clamp(i / max(s["dur"] - 1, 1)))
    Q = PE.quad(w, h, W, H, PE.kf(cam.get("s", [1.0, 1.06]), p), PE.kf(cam.get("x", 0), p), PE.kf(cam.get("y", 0), p), PE.kf(cam.get("rz", 0), p))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), Q)
    S = cv2.perspectiveTransform(P[None], M)[0]
    col = PE.hex2bgr(s.get("color", "#ff8a3c"))
    lay = np.zeros_like(f)
    fn = _mono(max(int(U * .0175), 8))
    une = s.get("une")
    vis = [j for j, o in enumerate(s["objetos"]) if i >= o.get("f", 0)]
    gr = max(int(round(U / 620)), 1)
    if une is not None and une in vis:
        for j in vis:
            if j != une:
                q = PE.EASE["out"](PE.clamp((i - s["objetos"][j].get("f", 0) + 1) / 7))
                a, b = S[une], S[une] + (S[j] - S[une]) * q
                cv2.line(lay, tuple(int(v) for v in a), tuple(int(v) for v in b), (120, 128, 132), max(gr - 1, 1), cv2.LINE_AA)
    rel = s.get("relleno", .2)
    textos = []
    for j in vis:
        o = s["objetos"][j]
        t = i - o.get("f", 0)
        z = 1 + .5 * (1 - PE.EASE["out"](PE.clamp((t + 1) / 6)))
        bw, bh = [v * U * z for v in o.get("b", [.075, .075])]
        x, y = S[j]
        a, b = (int(x - bw / 2), int(y - bh / 2)), (int(x + bw / 2), int(y + bh / 2))
        if t % 40 < 1 or t == 2:                              # se prende con un parpadeo
            continue
        x0, y0, x1, y1 = max(a[0], 0), max(a[1], 0), min(b[0], W), min(b[1], H)
        if x1 > x0 and y1 > y0:
            f[y0:y1, x0:x1] = cv2.addWeighted(f[y0:y1, x0:x1], 1 - rel, np.full((y1 - y0, x1 - x0, 3), col, np.uint8), rel, 0)
        cv2.rectangle(lay, a, b, col, gr, cv2.LINE_AA)
        if o.get("n"):
            textos.append((o["n"], b[0] + int(U * .008), a[1] - int(U * .002)))
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 2.2), (W, H), interpolation=cv2.INTER_LINEAR)
    f = cv2.add(cv2.add(f, lay), cv2.convertScaleAbs(gl, alpha=.9))
    if textos:
        from PIL import Image, ImageDraw
        im = Image.fromarray(f)
        d = ImageDraw.Draw(im, "RGBA")
        for t, x, y in textos:
            d.text((x, y), t, font=fn, fill=(236, 240, 244, 215))
        f = np.array(im)
    return f


# ----------------------------------------------------------------------------- datos en el horizonte
def ht_horizonte(frame, g, lf, W, H, seed, R):
    """valores; y (línea del horizonte, fracción del alto), x0, x1, alto .28 (de la barra más alta), color, clave (color de la mayor),
    entra 20 (cuadros en que se arma), reflejo .3, ancho .5 (de cada paso), marca: texto junto a la barra mayor."""
    V = np.float32(g["valores"])
    n = len(V)
    U = PE.corto(W, H)
    x0, x1, y = g.get("x0", .08) * W, g.get("x1", .92) * W, int(g.get("y", .4) * H)
    paso = (x1 - x0) / n
    an = max(paso * g.get("ancho", .5), 2)
    top = g.get("alto", .28) * H
    mx = float(g.get("max", V.max()))
    mayor = int(np.argmax(V))
    c1, c2 = PE.hex2bgr(g.get("color", "#a9d6d2")), PE.hex2bgr(g.get("clave", "#ffb057"))
    lay = np.zeros((H, W, 3), np.uint8)
    for j, v in enumerate(V):
        q = PE.EASE["out"](PE.clamp((lf + 1 - j / n * g.get("entra", 20) * .7) / (g.get("entra", 20) * .45)))
        if q <= 0:
            continue
        hh = v / mx * top * q
        a = int(x0 + j * paso + (paso - an) / 2)
        b = int(a + an)
        yt = int(y - hh)
        c = c2 if j == mayor else c1
        m = np.linspace(1.0, .16, max(y - yt, 1), dtype=np.float32) ** 1.25
        lay[yt:yt + len(m), a:b] = np.clip(m[:, None, None] * np.float32(c)[None, None] * (.95 if j == mayor else .62), 0, 255).astype(np.uint8)
        cv2.rectangle(lay, (a, yt), (b - 1, yt + max(int(U * .0022), 1)), tuple(int(z) for z in c), -1)
    # reflejo: volteado, más corto, roto por el agua
    r = g.get("reflejo", .3)
    if r > 0:
        alto = int(top * .85)
        up = lay[max(y - int(top * 1.02), 0):y]
        fl = cv2.resize(cv2.flip(up, 0), (W, alto), interpolation=cv2.INTER_AREA)
        yy, xx = np.mgrid[0:alto, 0:W].astype(np.float32)
        ond = np.sin(yy * (.55 * 1080 / U) - lf * .5) * (1 + yy / alto * 5) * U / 1080 + np.sin(yy * .17 + lf * .23 + xx * .01) * (yy / alto) * 7 * U / 1080
        fl = cv2.remap(cv2.GaussianBlur(fl, (0, 0), 1.6), xx + ond, yy, cv2.INTER_LINEAR)
        ap = (np.linspace(1, 0, alto) ** 1.5 * r)[:, None, None]
        y2 = min(y + alto, H)
        lay[y:y2] = cv2.add(lay[y:y2], (fl * ap).astype(np.uint8)[:y2 - y])
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H), interpolation=cv2.INTER_LINEAR)
    al = min(1.0, (lf + 1) / 2)
    np.copyto(frame, cv2.add(frame, cv2.addWeighted(lay, .85 * al, gl, .8 * al, 0)))
    if g.get("marca") and lf > g.get("entra", 20) * .7 + mayor / n * 4:
        rg = PE.text_rgba(g["marca"], int(U * .034), "Inter-Medium", "#fff1dc", -.01)
        x = min(x0 + (mayor + .5) * paso, W * .95 - rg.shape[1] / 2)
        PE.blit(frame, rg, x, y - V[mayor] / mx * top - U * .035, min(1, (lf - g.get("entra", 20) * .7) / 4))


# ----------------------------------------------------------------------------- renglones mono
def ht_mono(frame, g, lf, W, H, seed, R):
    """lineas [...], x, y, size .018 (del lado corto), alfa .55, color, lado "l"|"r", cps 2.2 (letras por cuadro)."""
    from PIL import Image, ImageDraw
    U = PE.corto(W, H)
    px = max(int(g.get("size", .018) * U), 8)
    fn = _mono(px)
    L = g["lineas"]
    an = max(int(fn.getlength(t)) for t in L) + 8
    al = int(px * 1.5) * len(L) + 4
    x0 = int(g.get("x", .06) * W) - (an if g.get("lado", "l") == "r" else 0)
    y0 = int(g.get("y", .08) * H)
    x0, y0 = max(0, min(x0, W - an)), max(0, min(y0, H - al))
    im = Image.fromarray(frame[y0:y0 + al, x0:x0 + an])
    d = ImageDraw.Draw(im, "RGBA")
    c = PE.hex2bgr(g.get("color", "#dfe9ea"))
    left = g.get("dur", 24) - lf
    a = g.get("alfa", .55) * min(1, left / max(g.get("fade_out", 1), 1))
    for n, t in enumerate(L):
        v = t[:max(0, int((lf + 1 - n * 2) * g.get("cps", 2.2)))]
        if v:
            tx = an - 4 - fn.getlength(t) if g.get("lado", "l") == "r" else 2
            d.text((tx, 1 + n * int(px * 1.5)), v, font=fn, fill=(*c, int(255 * a * (1 if n == 0 else .8))))
    frame[y0:y0 + al, x0:x0 + an] = np.asarray(im)


# ----------------------------------------------------------------------------- tablero de paletas
def _paleta(txt, w, h, U, brillo=.55):
    """Una paleta: letra ancha y pesada recortada en dos mitades, cada una con su propia luz."""
    k = ("paleta", txt, w, h, brillo)
    if k not in _K:
        f = np.zeros((h, w, 3), np.uint8)
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        rg = PE.text_rgba(txt, int(h * .98), "Inter-Black", "#ffffff", -.045)[..., 3]
        ys, xs = np.where(rg > 40)
        rg = rg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        lw = int(w * .74)
        rg = cv2.resize(rg, (lw, int(h * .58)), interpolation=cv2.INTER_AREA)
        m = np.zeros((h, w), np.float32)
        y0, x0 = (h - rg.shape[0]) // 2, (w - lw) // 2
        m[y0:y0 + rg.shape[0], x0:x0 + lw] = rg / 255.0
        luz = np.where(yy < .5, .30 + .52 * yy * 2, .20 + .26 * (1 - (yy - .5) * 2))
        base = np.where(yy < .5, .020 + .030 * yy * 2, .016)
        v = m * luz * brillo + (1 - m) * base
        for c, a in enumerate((1.0, .95, .88)):
            f[..., c] = np.clip(v * 255 * a, 0, 255).astype(np.uint8)
        _K[k] = f
    return _K[k]


def ht_tablero(frame, g, lf, W, H, seed, R):
    """valores [[izq, der], …]; cada uno dura "per" cuadros (número o lista) y cae como paleta: la mitad de arriba se pliega sobre la de
    abajo. En vertical los dos paneles se apilan. "luz" .55: queda baja para que la frase del centro se lea."""
    V = g["valores"]
    per = g.get("per", 2)
    if isinstance(per, (int, float)):
        per = [per] * len(V)
    ac, n, t = 0.0, len(V) - 1, 1.0
    for j, p in enumerate(per):
        if lf < ac + p:
            n, t = j, min((lf - ac + .5) / min(max(p, 1), 3), 1.0)
            break
        ac += p
    U = PE.corto(W, H)
    hz = PE.fmt(W, H) == "h"
    frame[:] = (3, 2, 1)
    gap = max(int(U * .012), 2)
    zona = [(0, 0, W // 2 - gap // 2, H), (W // 2 + gap // 2, 0, W - W // 2 - gap // 2, H)] if hz else [(0, 0, W, H // 2 - gap // 2), (0, H // 2 + gap // 2, W, H - H // 2 - gap // 2)]
    q = PE.clamp(t * 1.25) if per[n] > 1 else 1.0
    for lado, (x, y, w, h) in enumerate(zona):
        nue = _paleta(V[n][lado], w, h, U, g.get("luz", .55))
        vie = _paleta(V[n - 1][lado], w, h, U, g.get("luz", .55)) if n > 0 else nue
        z = nue.copy()
        m = h // 2
        if q < 1 and V[n][lado] != V[max(n - 1, 0)][lado]:
            z[m:] = vie[m:]
            if q < .5:                                        # la paleta vieja cae
                a = int(m * (1 - q * 2))
                if a > 1:
                    z[m - a:m] = cv2.convertScaleAbs(cv2.resize(vie[:m], (w, a), interpolation=cv2.INTER_AREA), alpha=1 - q * 1.2)
            else:                                             # y la nueva termina de bajar
                a = int(m * (q * 2 - 1))
                if a > 1:
                    z[m:m + a] = cv2.convertScaleAbs(cv2.resize(nue[m:], (w, a), interpolation=cv2.INTER_AREA), alpha=.7 + .5 * q)
            z = PE.dir_blur(z, int(U * .028 * (1 - abs(q - .5) * 1.2)), 90)
        cv2.line(z, (0, m), (w, m), (0, 0, 0), max(int(U * .006), 2))
        frame[y:y + h, x:x + w] = z


# ----------------------------------------------------------------------------- el plano se vuelve tarjeta
def ht_encoge(R, s, i, k):
    """tomas [{"src", "in", "look", "foco": [x, y], "zoom", "f": cuadro en que entra}]: la primera llena el cuadro y se encoge a tarjeta en
    "cuadros" 9 (cada cuadro recorre 40 % de lo que falta); las demás cambian adentro por corte seco. ancho .47 (del cuadro), ar 1.6;
    "desde": cuadro en que empieza; deriva 1.03 (la tarjeta nunca se queda quieta); esquinas true; "al_reves": true crece de tarjeta a pleno."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    T = [t for t in s["tomas"] if i >= t.get("f", 0)][-1]
    ar, an = s.get("ar", 1.6), s.get("ancho", .47)
    im = R.source(T["src"]).frame(T.get("in", 0) + (i - T.get("f", 0)) / R.fps * T.get("speed", 1))
    h, w = im.shape[:2]
    im = PE.grade(im, T.get("look", "none"))

    def caja(t):
        q = 0.0 if t < s.get("desde", 0) else 1 - .6 ** ((t - s.get("desde", 0)) * 9.0 / s.get("cuadros", 9))
        if s.get("al_reves"):
            n = s["dur"] - 1 - t
            q = 1 - .6 ** (max(n, 0) * 9.0 / s.get("cuadros", 9))
        d = 1 + (s.get("deriva", 1.03) - 1) * t / max(s["dur"], 1)
        return PE.lerp(W, an * W * d, q), PE.lerp(H, an * W / ar * d, q), q

    def pinta(t):
        bw, bh, q = caja(t)
        z = T.get("zoom", 1.0)
        cw = min(w, h * bw / bh) / z
        ch = cw * bh / bw
        fx, fy = T.get("foco", [.5, .5])
        x0, y0 = np.clip(fx * w - cw / 2, 0, w - cw), np.clip(fy * h - ch / 2, 0, h - ch)
        m = bw / cw
        M = np.float32([[m, 0, W / 2 - bw / 2 - x0 * m], [0, m, H / 2 - bh / 2 - y0 * m]])
        f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if m < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k0 = np.zeros((H, W), np.uint8)
        cv2.rectangle(k0, (int(round(W / 2 - bw / 2)), int(round(H / 2 - bh / 2))), (int(round(W / 2 + bw / 2)) - 1, int(round(H / 2 + bh / 2)) - 1), 255, -1)
        return cv2.bitwise_and(f, f, mask=k0)
    a, b = caja(i), caja(i + .5)
    n = int(np.clip(math.ceil(abs(a[0] - b[0]) / (U * .02)), 1, 5))
    if n == 1:
        f = pinta(i)
    else:
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(n):
            cv2.accumulate(pinta(i + .6 * (j / (n - 1) - .5)), acc)
        f = cv2.convertScaleAbs(acc, alpha=1.0 / n)
    if s.get("esquinas", True) and a[2] > .93:
        z = max(int(U * .0105), 3)
        o = int(U * .021)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = int(W / 2 + sx * (a[0] / 2 + o)), int(H / 2 + sy * (a[1] / 2 + o))
                cv2.rectangle(f, (x - z, y - z), (x + z, y + z), (196, 200, 202), -1)
    return f


SHOTS = {"ht_documento": ht_documento, "ht_tarjetas": ht_tarjetas, "ht_rastreo": ht_rastreo, "ht_encoge": ht_encoge}
GFX = {"ht_horizonte": ht_horizonte, "ht_mono": ht_mono, "ht_tablero": ht_tablero}
TRANS = {}
POST = {"ht_lente": ht_lente, "ht_sombra": ht_sombra, "ht_apoyo": ht_apoyo, "ht_franjas": ht_franjas}
