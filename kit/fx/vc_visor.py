"""Visor de videocámara: la toma vive en la pantalla abatible de una cámara filmada y a ratos sale a llenar el cuadro.

Escena `vc_visor`. La placa es un clip real de la cámara en tripié; las cuatro esquinas de su pantalla se siguen cuadro a
cuadro, el lugar de atrás se cambia con una silueta dibujada a mano de la cámara y la pantalla se pinta de nuevo con otro
clip, sus datos de grabación, el reflejo del vidrio y la luz que derrama sobre el marco. Ver skills/visor-de-videocamara."""
import numpy as np, cv2, os, math
PE = globals().get("PE")

_H = {}          # (ruta, cuadro) -> afín referencia -> cuadro
_REF = {}        # ruta -> (gris reducido, puntos)

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "vo", "VT323-Regular.ttf")


def _px(pts, w, h):
    return np.float32([[x * w, y * h] for x, y in pts])


def _seguir(src, path, t, silueta):
    """Afín (similitud) que lleva la placa del cuadro 0 al cuadro pedido, con flujo óptico sobre la propia cámara."""
    idx = int(round(t * src.sfps))
    key = (path, idx)
    if key in _H:
        return _H[key]
    if path not in _REF:
        g = cv2.cvtColor(cv2.resize(src.frame(0), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        m = np.zeros(g.shape, np.uint8)
        for p in silueta:
            cv2.fillPoly(m, [np.int32(_px(p, 960, 540))], 255)
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        _REF[path] = (g, cv2.goodFeaturesToTrack(g, 160, 0.01, 6, mask=m))
    g0, p0 = _REF[path]
    f = src.frame(t)
    g1 = cv2.cvtColor(cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    A = np.float64([[1, 0, 0], [0, 1, 0]])
    if p0 is not None and len(p0) >= 8:
        p1, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, winSize=(21, 21), maxLevel=3)
        ok = st.ravel() == 1
        if ok.sum() >= 8:
            cv2.setRNGSeed(7)
            M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], ransacReprojThreshold=1.0)
            if M is not None:
                M = M.copy()
                M[:, 2] *= (f.shape[1] / 960.0)          # la traslación, en píxeles de la placa
                A = M
    _H[key] = A
    return A


def _cubre(img, w, h, c=(0.5, 0.5), zoom=1.0):
    """Recorte que cubre w×h, centrado en c (fracción de la fuente) y con zoom."""
    sh, sw = img.shape[:2]
    k = max(w / sw, h / sh) * zoom
    cw, ch = w / k, h / k
    x = min(max(c[0] * sw - cw / 2, 0), sw - cw)
    y = min(max(c[1] * sh - ch / 2, 0), sh - ch)
    M = np.float64([[k, 0, -x * k], [0, k, -y * k]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_AREA if k < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


TINTES = {   # (ganancia BGR, levantado, saturación)
    "natural": ((1.00, 1.00, 1.00), 0, 1.05),
    "calida":  ((0.82, 0.98, 1.12), 4, 1.10),
    "verde":   ((0.92, 1.10, 0.84), 8, 0.55),
    "fria":    ((1.16, 1.00, 0.86), 6, 0.80),
    "vieja":   ((0.90, 1.00, 1.08), 18, 0.70),
}


def _tono(img, nombre, ganancia=1.0):
    gan, lev, sat = TINTES.get(nombre, TINTES["natural"])
    x = np.arange(256, dtype=np.float32)
    lut = np.dstack([np.clip(lev + x * g * ganancia * (255 - lev) / 255, 0, 255) for g in gan]).astype(np.uint8)
    if sat != 1:
        gris = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        img = cv2.addWeighted(img, sat, gris, 1 - sat, 0)
    return cv2.LUT(img, lut)


def _osd(c, modo, tc, alfa, lcd=1.0, resta="194min"):
    """Datos de grabación: pila y minutos, STBY o REC, reloj y el botón FN."""
    if alfa <= 0.01:
        return
    h, w = c.shape[:2]
    base = min(h, w * 0.6)
    px = max(10, int(base * (0.056 + 0.062 * lcd)))
    capa = c.copy()
    m = int(base * 0.07)
    y = m + px // 2
    bw, bh = int(px * 0.95), int(px * 0.45)
    cv2.rectangle(capa, (m, y - bh // 2), (m + bw, y + bh // 2), (235, 235, 235), max(1, px // 14))
    cv2.rectangle(capa, (m + 2, y - bh // 2 + 2), (m + int(bw * 0.72), y + bh // 2 - 2), (235, 235, 235), -1)
    cv2.rectangle(capa, (m + bw + 1, y - bh // 6), (m + bw + max(2, px // 8), y + bh // 6), (235, 235, 235), -1)

    def texto(t, x, yy, color, anc="l"):
        r = PE.text_rgba(t, px, FONT, color, 0.0, 0.9)
        PE.blit(capa, r, x, yy, 1.0, anchor="c") if anc == "c" else PE.blit(capa, r, x + r.shape[1] / 2, yy)

    texto(resta, m + bw + px * 0.3, y, "#f2f2f2")
    if modo:
        rec = modo == "REC"
        xc = w * 0.54
        if rec:
            cv2.circle(capa, (int(xc - px * 1.05), y), max(3, px // 4), (50, 40, 235), -1, cv2.LINE_AA)
        texto(modo, xc, y, "#ff3b30" if rec else "#4cf06a", "c")
    r = PE.text_rgba(tc, px, FONT, "#f2f2f2", 0.0, 0.9)
    PE.blit(capa, r, w - m - r.shape[1] / 2, y)
    fx, fy = w - m - int(px * 1.5), h - m - int(px * 0.9)
    cv2.rectangle(capa, (fx, fy), (fx + int(px * 1.5), fy + int(px * 0.9)), (235, 190, 150), -1)
    texto("FN", fx + px * 0.75, fy + px * 0.45, "#ffffff", "c")
    cv2.addWeighted(capa, alfa, c, 1 - alfa, 0, c)


def _menu(c, p, i):
    """Menú de la cámara: letra de pixel amarilla con el renglón elegido en caja. menu {titulo, opciones, elige [[cuadro, renglón], …]}"""
    q = p["menu"]
    h, w = c.shape[:2]
    c[:] = cv2.convertScaleAbs(c, alpha=q.get("fondo", .35))
    px = int(h * .165)

    def t(x, y, z, col):
        r = PE.text_rgba(z, px, FONT, col, 0.0, 0.0)
        PE.blit(c, r, x, y)
    t(w * .5, h * .34, q["titulo"], q.get("color", "#ffe23a"))
    el = 0
    for a, b in q.get("elige", [[0, 0]]):
        el = b if i >= a else el
    n = len(q["opciones"])
    for j, o in enumerate(q["opciones"]):
        x, y = w * (.5 + (j - (n - 1) / 2) * .30), h * .62
        if j == el and (i // 5) % 4 != 3:
            cv2.rectangle(c, (int(x - w * .11), int(y - h * .085)), (int(x + w * .11), int(y + h * .085)), (58, 226, 255), -1)
            t(x, y, o, "#14141a")
        else:
            t(x, y, o, q.get("color", "#ffe23a"))


def _contenido(R, p, w, h, i, g, lcd, W, H):
    """Lo que se ve en la pantalla, a w×h. lcd = 1 en la pantalla chica, 0 cuando ya llenó el cuadro."""
    modo = p.get("modo", "video")
    if modo == "azul":
        c = np.full((h, w, 3), (196, 62, 24), np.uint8)
    elif modo == "negro":                    # tapa puesta: casi negro, con ruido
        c = cv2.cvtColor(np.random.default_rng(g).integers(4, 26, (h // 2 + 1, w // 2 + 1), np.uint8), cv2.COLOR_GRAY2BGR)
        c = cv2.resize(c, (w, h), interpolation=cv2.INTER_NEAREST)
    else:
        src = R.source(p["src"])
        f = src.frame(p.get("in", 0) + i / R.fps * p.get("vel", 1.0))
        c_ = p.get("c_v", p.get("c", (0.5, 0.5))) if (PE.fmt(W, H) == "v" and w < h) else p.get("c", (0.5, 0.5))
        z = p.get("zoom", 1.0) * (1 + p.get("empuja", 0.05) * i / max(1, p.get("_dur", 60)))
        c = _cubre(f, w, h, c_, z)
        if modo == "noche":                  # visión nocturna: verde, levantada y con ruido
            y = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
            y = cv2.add(cv2.convertScaleAbs(y, alpha=p.get("ganancia", 1.5), beta=p.get("levanta", 26)), np.random.default_rng(g).integers(0, 22, y.shape, np.uint8))
            c = cv2.merge([cv2.convertScaleAbs(y, alpha=.62), y, cv2.convertScaleAbs(y, alpha=.50)])
        else:
            c = _tono(c, p.get("tinte", "natural"), p.get("ganancia", 1.0))
    if p.get("menu"):
        _menu(c, p, i)
    if lcd > 0.01:
        bajo = cv2.resize(c, (max(2, int(w * (1 - 0.45 * lcd))), max(2, int(h * (1 - 0.45 * lcd)))), interpolation=cv2.INTER_AREA)
        c = cv2.resize(bajo, (w, h), interpolation=cv2.INTER_LINEAR)
        halo = cv2.resize(cv2.GaussianBlur(cv2.resize(c, (w // 4 + 1, h // 4 + 1)), (0, 0), 3), (w, h))
        c = cv2.addWeighted(c, 1.0, halo, 0.16 * lcd, 2 * lcd)
        k = np.ones((h, 1, 1), np.float32)
        k[1::3] = 1 - 0.14 * lcd
        c = (c * k).astype(np.uint8)
    seg = int(p.get("reloj", 444) + g / R.fps)
    tc = f"0:{seg // 60:02d}:{seg % 60:02d}"
    osd = p.get("osd", "STBY")
    if osd == "REC" and (g // 15) % 4 == 3:
        osd = ""
    _osd(c, osd, tc, p.get("_alfa_osd", 1.0) * (0 if p.get("sin_datos") else 1), lcd, p.get("resta", "194min"))
    return c


def vc_visor(R, s, i, k):
    W, H = R.W, R.H
    g = s.get("g0", 0) + i
    pl = s["placa"]
    src = R.source(pl["src"])
    tp = g / R.fps
    A = _seguir(src, pl["src"], tp, pl["silueta"])
    P = src.frame(tp)
    ph, pw = P.shape[:2]
    v = PE.fmt(W, H) == "v"
    cx, cy, cw = pl["encuadre"]["v" if v else "h"]
    # cámara en mano: la toma es de tripié, así que el pulso se pone aquí, igual para todo
    a = s.get("mano", 1.0)
    dx = a * (math.sin(g * 0.071) * 0.6 + math.sin(g * 0.173 + 2.0) * 0.3) * 0.006
    dy = a * (math.sin(g * 0.059 + 1.0) * 0.6 + math.sin(g * 0.151) * 0.3) * 0.008
    rz = a * math.sin(g * 0.043 + 0.5) * 0.5
    zz = 1 + 0.035 * a + 0.04 * i / max(1, s["dur"])
    kk = W / (cw * pw) * zz
    V = cv2.getRotationMatrix2D((cx * pw, cy * ph), rz, kk)
    V[0, 2] += W / 2 - cx * pw + dx * W
    V[1, 2] += H / 2 - cy * ph + dy * H
    cam = cv2.warpAffine(P, V, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    VA = V[:, :2] @ A[:, :2], V[:, :2] @ A[:, 2] + V[:, 2]

    def a_salida(pts):
        return (_px(pts, pw, ph) @ VA[0].T + VA[1]).astype(np.float32)

    # silueta de la cámara (pantalla, cuerpo, tripié)
    m = np.zeros((H, W), np.uint8)
    for poly in pl["silueta"]:
        cv2.fillPoly(m, [np.int32(a_salida(poly) * 16)], 255, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), max(0.8, kk * 0.9))

    # el lugar de atrás: otra toma, fuera de foco
    fo = s.get("fondo")
    if fo:
        fs = R.source(fo["src"])
        b = fs.frame(fo.get("in", 0) + i / R.fps)
        c_ = fo.get("c_v", fo.get("c", (0.5, 0.5))) if v else fo.get("c", (0.5, 0.5))
        b = _cubre(b, W // 4, H // 4, (c_[0] - dx * 1.6, c_[1] - dy * 1.6), fo.get("zoom", 1.15))
        tinte, luz, des = fo.get("tinte", "natural"), fo.get("luz", 0.5), fo.get("desenfoque", 0.006)
    else:
        b = cv2.resize(cam, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        tinte, luz, des = "natural", 0.92, 0.0016
    b = cv2.GaussianBlur(b, (0, 0), max(0.6, des * max(W, H) / 4 * 2))
    b = cv2.resize(_tono(b, tinte, luz), (W, H), interpolation=cv2.INTER_LINEAR)
    cuerpo = _tono(cam, "natural", s.get("luz_camara", 1.5))
    out = PE.mezcla(b, cuerpo, m)

    # la pantalla
    q = a_salida(pl["pantalla"])
    p = 0.0
    sa = s.get("sale")
    if sa and i >= sa["en"]:
        p = PE.EASE["inout"](min(1.0, (i - sa["en"] + 1) / sa.get("dur", 7)))
        if "vuelve" in sa and i >= sa["vuelve"]:
            p = 1 - PE.EASE["inout"](min(1.0, (i - sa["vuelve"] + 1) / sa.get("dur", 7)))
    lleno = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    q = q * (1 - p) + lleno * p
    qw = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
    qh = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    esc = 1.0 if p > 0 else 1.25
    sw, sh = int(min(qw * esc, W * 1.0)), int(min(qh * esc, H * 1.0))
    pan = dict(s["pantalla"])
    ev = pan.get("cambios")
    if ev:                                   # varios planos dentro de la pantalla: corte seco
        for c_ in ev:
            if i >= c_["en"]:
                pan.update(c_)
    pan["_dur"] = s["dur"]
    pan["_alfa_osd"] = max(0.0, 1.0 - p * 1.6)
    c = _contenido(R, pan, sw, sh, i, g, 1 - p, W, H)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), np.float32(q))
    pant = cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mq = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mq, [np.int32(q * 16)], 255, cv2.LINE_AA, 4)
    if p < 1:
        # luz de la pantalla que derrama sobre el marco y la cámara
        solo = PE.mezcla(np.zeros_like(out), pant, mq)
        chico = cv2.resize(solo, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        chico = cv2.GaussianBlur(chico, (0, 0), max(1.0, qw / 8 * 0.11))
        luzp = cv2.resize(chico, (W, H), interpolation=cv2.INTER_LINEAR)
        out = cv2.addWeighted(out, 1.0, PE.mezcla(luzp, np.zeros_like(luzp), mq), s.get("derrame", 0.75) * (1 - p), 0)
        # reflejo del vidrio: banda diagonal tenue y el cuarto apenas espejado
        u = q[1] - q[0]
        banda = np.zeros((H, W), np.uint8)
        pts = np.float32([q[0] + u * 0.58, q[0] + u * 0.80, q[3] + u * 0.52, q[3] + u * 0.30])
        cv2.fillPoly(banda, [np.int32(pts * 16)], 26, cv2.LINE_AA, 4)
        banda = cv2.resize(cv2.GaussianBlur(cv2.resize(banda, (W // 4, H // 4)), (0, 0), max(1.0, qw / 4 * 0.035)), (W, H))
        espejo = cv2.convertScaleAbs(cv2.flip(b, 1), alpha=0.10)
        brillo = cv2.add(cv2.cvtColor(banda, cv2.COLOR_GRAY2BGR), espejo)
        pant = cv2.addWeighted(pant, 1.0, brillo, 1 - p, 0)
    out = PE.mezcla(out, pant, mq)

    # falla de cinta al cambiar de casete: rebanadas horizontales que se corren
    gl = s.get("falla", 0)
    if i < gl:
        rng = np.random.default_rng(PE.hash_estable(("vc", k, i)))
        for _ in range(9):
            y = int(rng.integers(0, H - 8))
            alto = int(rng.integers(H // 90, H // 16))
            d = int(rng.integers(-W // 7, W // 7)) * (gl - i) // gl
            tira = np.roll(out[y:y + alto], d, axis=1)
            if rng.random() < 0.3:
                tira = cv2.convertScaleAbs(tira, alpha=1.25, beta=18)
            out[y:y + alto] = tira
    return out


# ── vc_cinta: la cámara de cinta sostenida frente a la cara, destello de flash y fallas digitales ───────────────────────
_PL = {}


def _placa(R, pl):
    if pl["src"] not in _PL:
        im = cv2.imread(os.path.join(R.base, pl["src"]), cv2.IMREAD_UNCHANGED)
        if im is None or im.shape[2] != 4:
            raise SystemExit(f"vc_cinta: {pl['src']} debe ser un PNG con transparencia")
        a = im[:, :, 3:4].astype(np.float32) / 255
        _PL[pl["src"]] = ((im[:, :, :3] * a).astype(np.uint8), im[:, :, 3])
    return _PL[pl["src"]]


def _mano(g, k, a):
    """pulso: vaivén lento más un temblor corto, distinto en cada plano"""
    q = k * 1.7
    return (a * (math.sin(g * .16 + q) * .6 + math.sin(g * .47 + q * 2) * .28 + math.sin(g * 1.1 + q) * .12),
            a * (math.sin(g * .13 + q * 3) * .6 + math.sin(g * .39 + q) * .30 + math.sin(g * .95 + q * 2) * .12))


def _barrido(img, px, ang=0.0):
    n = max(int(px), 1)
    if n < 3:
        return img
    K = np.zeros((n, n), np.float32)
    c, r = (n - 1) / 2, np.radians(ang)
    cv2.line(K, (int(round(c - c * np.cos(r))), int(round(c + c * np.sin(r)))), (int(round(c + c * np.cos(r))), int(round(c - c * np.sin(r)))), 1.0, 1)
    return cv2.filter2D(img, -1, K / K.sum())


def _lugar(R, s, fo, i, k, g, W, H, v):
    """Lo que está frente a la cámara, alumbrado por un flash duro: centro claro, orillas que se hunden, color frío y quebrado."""
    q = 2 if min(W, H) >= 1000 else 1                            # a media resolución: el fondo va movido o fuera de foco
    w, h = W // q, H // q
    src = R.source(fo["src"])
    b = src.img if src.is_img else src.frame(fo.get("in", 0) + i / R.fps * fo.get("vel", 1.0))
    c_ = fo.get("c_v", fo.get("c", (.5, .5))) if v else fo.get("c", (.5, .5))
    la = fo.get("latigo", [0, 0])                                # barrido de cámara: fracción del cuadro por segundo
    mx, my = _mano(g, k, .012 * s.get("mano", 1.0))
    c_ = (c_[0] + mx + la[0] * i / R.fps, c_[1] + my + la[1] * i / R.fps)
    z = fo.get("zoom_v", fo.get("zoom", 1.25)) if v else fo.get("zoom", 1.25)
    if fo.get("giro"):
        G = cv2.getRotationMatrix2D((w / 2, h / 2), fo["giro"], 1.0 + abs(fo["giro"]) * .012)
        b = cv2.warpAffine(_cubre(b, w, h, c_, z), G, (w, h), borderMode=cv2.BORDER_REFLECT)
    else:
        b = _cubre(b, w, h, c_, z)
    if la[0] or la[1]:
        b = _barrido(b, math.hypot(la[0] * w, la[1] * h) / R.fps * .9, math.degrees(math.atan2(-la[1], la[0])))
    b = cv2.GaussianBlur(b, (0, 0), max(.5, fo.get("desenfoque", .0012) * max(w, h)))
    luz = fo.get("luz", .42)
    gr = cv2.cvtColor(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    b = cv2.addWeighted(b, fo.get("sat", .8), gr, 1 - fo.get("sat", .8), 0)
    x = np.arange(256, dtype=np.float32) / 255
    y = np.clip((x - .06) * 1.12, 0, 1) ** 1.18                  # el flash quema lo cercano y deja caer lo demás
    t = fo.get("tono", (1.05, 1.0, .97))
    b = cv2.LUT(b, np.dstack([np.clip(y * luz * e * 255, 0, 255) for e in t]).astype(np.uint8))
    key = ("flash", w, h)
    if key not in _PL:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((xx / w - .42) * (1 if not v else .8), (yy / h - .46) * (.9 if not v else 1.25))
        _PL[key] = (np.clip(1.12 - d * 1.35, .22, 1) * 255).astype(np.uint8)
    m = _PL[key]
    b = cv2.multiply(b, cv2.merge([m, m, m]), scale=1 / 255)
    return cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else b


def _nieve(w, h, sem, claro=.5):
    """estática de cinta: rayitas horizontales"""
    r = np.random.default_rng(sem)
    a = r.random((max(h // 3, 1), max(w // 14, 1)))
    a = np.where(a > 1 - claro, r.integers(150, 250, a.shape), r.integers(10, 60, a.shape)).astype(np.uint8)
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_NEAREST)
    a = np.roll(a, int(r.integers(0, 14)), 1)
    return cv2.merge([cv2.add(a, 8), a, a])


def _aviso(W, H, q):
    key = ("aviso", W, H, q["titulo"])
    if key not in _PL:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        f = np.repeat((np.float32([14, 10, 10]) * (1 - y) + np.float32([150, 104, 98]) * y), W, 1).astype(np.uint8)
        K = min(W, H)
        v = W < H
        lineas = q.get("lineas_v" if v and "lineas_v" in q else "lineas", [])
        y0 = H * (.27 if v else .17)
        for n, (z, px) in enumerate([(q["titulo"], .092)] + [(l, .064) for l in lineas]):
            yy = y0 + (0 if n == 0 else K * .135 + (n - 1) * K * .090)
            for d, c in ((.0035, "#101014"), (0, "#c9c9cc")):
                if z:
                    PE.blit(f, PE.text_rgba(z, int(px * K), "Inter-Bold", c, 0.0, 0.0), W / 2 + d * K, yy + d * K)
        _PL[key] = f
    return _PL[key].copy()


def _pila(f, x, y, u, aplasta, barras):
    """batería de pixel, blanca con filo negro. u = lado de un pixel"""
    def caja(x0, y0, x1, y1, c):
        cv2.rectangle(f, (int(x + x0 * u), int(y + y0 * u * aplasta)), (int(x + x1 * u) - 1, int(y + y1 * u * aplasta) - 1), c, -1)
    n, B = (12, 12, 12), (246, 246, 246)
    caja(-18, -6, 18, 6, n); caja(-20, -3, -17, 3, n)
    caja(-17, -5, 17, 5, B); caja(-19, -2, -16, 2, B)
    caja(-16, -4, 16, 4, n)
    for j in range(4):
        if j >= 4 - barras:
            caja(-15 + j * 7.75, -3, -15 + j * 7.75 + 6.75, 3, (222, 226, 226))


def _titulo(W, H, q, i):
    """letra roja inflada por un lente, con la misma palabra en blanco, aplastada y movida, cruzándola"""
    key = ("tit", W, H, q["t"], i % 3)
    if key not in _PL:
        w = int(W * (.96 if W < H else .90 * min(1.0, H * 1.34 / W * 1.12)))
        fnt = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "ct", "BarlowSemiCondensed-ExtraBold.ttf")
        r = PE.text_rgba(q["t"], int(H * .22 if W > H else W * .22), fnt, "#ffffff", -.02, 0.0)[:, :, 3]
        ys, xs = np.where(r > 40)
        r = r[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h = int(w * .46)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = (xx / w - .5) * 2, (yy / h - .5) * 2
        alto = np.sqrt(np.clip(1 - (u * .97) ** 2, .04, 1)) * .74 + .20        # panza: al centro alta, a los lados se cierra
        ond = .05 * np.sin(yy / h * 26 + i % 3)
        mu = (np.sign(u) * np.abs(u) ** 1.12 + ond * .10) * .5 + .5
        mv = v / alto * .5 + .5
        a = cv2.remap(r, (mu * r.shape[1]).astype(np.float32), (mv * r.shape[0]).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
        b = cv2.resize(r, (int(w * .97), max(int(h * .13), 4)), interpolation=cv2.INTER_AREA)
        bb = np.zeros((h, w), np.uint8)
        y0, x0 = (h - b.shape[0]) // 2, (w - b.shape[1]) // 2
        bb[y0:y0 + b.shape[0], x0:x0 + b.shape[1]] = b
        bb = cv2.add(cv2.blur(bb, (max(w // 60, 3), 1)), cv2.convertScaleAbs(cv2.GaussianBlur(bb, (0, 0), h * .03), alpha=.8))
        _PL[key] = (a, bb)
    return _PL[key]


def _quema(W, H, p, sem):
    """fuga de luz: el rojo entra por la izquierda y el blanco sube desde abajo hasta comerse el cuadro. p = 0..1"""
    w, h = W // 8, H // 8
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.random.default_rng(sem)
    n = cv2.resize(r.random((5, 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    t = np.maximum(p * 1.55 - xx / w * .95, p * 2.0 - (1 - yy / h) * 1.35 - np.abs(xx / w - .55) * .5) + (n - .5) * .22
    t = np.clip(t, 0, 1.3)
    c = np.dstack([np.interp(t, [.0, .62, .82, 1], [0, 8, 90, 255]), np.interp(t, [.0, .5, .75, .95], [0, 6, 120, 255]), np.interp(t, [.0, .28, .55, .8], [0, 120, 235, 255])]).astype(np.float32)
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 255).astype(np.uint8)


def _toma(R, s, i, k, g):
    """El cuadro limpio: lugar + cámara + lo que se ve en la pantallita."""
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    out = _lugar(R, s, s["fondo"], i, k, g, W, H, v)
    pl = s["placa"]
    rgb, alfa = _placa(R, pl)
    vid = np.float32(pl["vidrio"])
    pos = dict({"x": .545, "y": .46, "alto": .30, "giro": 0.0}, **s.get("camara", {}))
    if v:
        pos.update({"x": pos.get("x_v", .40), "y": pos.get("y_v", pos["y"] - .02), "alto": pos["alto"] * pos.get("escala_v", .62)})
    e = pos["alto"] * H / (vid[3][1] - vid[0][1]) * (1 + .010 * math.sin(g * .09 + k))
    mx, my = _mano(g, k + 9, .0035 * s.get("mano", 1.0))
    cx, cy = vid.mean(0)
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), pos["giro"] + .5 * math.sin(g * .11 + k * 2), e)
    M[:, 2] += (pos["x"] * W - cx + mx * W, pos["y"] * H - cy + my * H)
    P = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR)
    A = cv2.warpAffine(alfa, M, (W, H), flags=cv2.INTER_LINEAR)
    lz = s.get("luz_camara", .84)
    P = cv2.convertScaleAbs(P, alpha=lz)
    # la cámara tapa algo de luz: sombra corta sobre lo de atrás
    som = cv2.GaussianBlur(cv2.resize(A, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), W / 8 * .018)
    som = 255 - cv2.convertScaleAbs(cv2.resize(som, (W, H)), alpha=.45)
    out = cv2.multiply(out, cv2.merge([som, som, som]), scale=1 / 255)
    na = 255 - A
    out = cv2.add(cv2.multiply(out, cv2.merge([na, na, na]), scale=1 / 255), P)
    # pantalla
    q = (vid @ M[:, :2].T + M[:, 2]).astype(np.float32)
    qw, qh = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[3] - q[0])
    pan = dict(s["pantalla"])
    for c_ in pan.pop("cambios", []):
        if i >= c_["en"]:
            pan.update(c_)
    pan["_dur"] = s["dur"]
    c = _contenido(R, pan, max(int(qw * .8), 8), max(int(qh * .8), 8), i, g, .8, W, H)
    c = cv2.add(cv2.LUT(c, np.clip((np.arange(256) / 255.0) ** .92 * 262, 0, 255).astype(np.uint8)), (7, 4, 3, 0))
    hh, ww = c.shape[:2]
    T = cv2.getPerspectiveTransform(np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]), q)
    pant = cv2.warpPerspective(c, T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(q * 16)], 255, cv2.LINE_AA, 4)
    solo = cv2.resize(cv2.bitwise_and(pant, pant, mask=m), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    halo = cv2.resize(cv2.GaussianBlur(solo, (0, 0), max(1.0, qw / 8 * .10)), (W, H))
    out = PE.mezcla(cv2.addWeighted(out, 1.0, halo, s.get("derrame", .55), 0), pant, m)
    x = s.get("expo", 1.0)                                       # el flash le pega al sensor: todo se lava
    for a, b, val in s.get("golpes", []):
        x = val if a <= i < b else x
    if x != 1:
        t = np.arange(256, dtype=np.float32) / 255
        out = cv2.LUT(out, np.clip((1 - (1 - np.clip(t, 0, 1)) ** x) * 255 + (x - 1) * 3, 0, 255).astype(np.uint8))
    return out


def _previo(R, k):
    """último cuadro del plano anterior, sin sus fallas"""
    if k <= 0 or R.shots[k - 1].get("scene") != "vc_cinta":
        return None
    a = R.shots[k - 1]
    key = ("prev", id(R), k)
    if key not in _PL:
        for z in [z for z in _PL if z[0] == "prev"]:
            _PL.pop(z)
        _PL[key] = _toma(R, a, a["dur"] - 1, k - 1, a["_start"] + a["dur"] - 1)
        if a.get("negativo"):
            _PL[key] = cv2.bitwise_not(_PL[key])
    return _PL[key]


def vc_cinta(R, s, i, k):
    W, H = R.W, R.H
    K = min(W, H)
    g = s.get("_start", 0) + i
    sem = PE.hash_estable(("cinta", k))
    out = None
    av = s.get("aviso")
    if av and av.get("de", 0) <= i < av.get("a", 9999):
        out = _aviso(W, H, av)
        j = i - av.get("de", 0)
        if j < 4:                                                # la cinta engancha: la nieve se retira hacia arriba
            n = _nieve(W, H, sem + j, .55)
            y1 = [H, int(H * .62), int(H * .34), int(H * .12)][j]
            out[:y1] = n[:y1]
            r = np.random.default_rng(sem + j)
            for _ in range(24):
                y = int(r.integers(0, H - 4))
                out[y:y + max(H // 300, 1)] = n[y:y + max(H // 300, 1)]
    if out is None:
        out = _toma(R, s, i, k, g)
    if s.get("negativo"):
        a, b = s["negativo"] if isinstance(s["negativo"], list) else (0, 9999)
        if a <= i < b:
            out = cv2.convertScaleAbs(cv2.bitwise_not(out), alpha=.94)
    pr = s.get("parte")                                          # medio cuadro se queda en el plano anterior
    if pr and i < pr.get("a", 9999):
        p = _previo(R, k)
        if p is not None:
            if W >= H:
                x = int(W * (pr.get("x", .40) + pr.get("corre", 0) * i))
                out[:, :x] = p[:, :x]
            else:
                y = int(H * (pr.get("y", .36) + pr.get("corre", 0) * i))
                out[:y] = p[:y]
    n = s.get("bloques", 0)                                      # el cuadro nuevo entra por bloques, en escalera
    if i < n:
        p = _previo(R, k)
        if p is not None:
            r = np.random.default_rng(sem)
            f = 24 if W >= H else 42
            alto = H / f
            u = W / (30 if W >= H else 17)
            resta = (1 - i / n) ** 1.3
            for y in range(f):
                y0, y1 = int(y * alto), int((y + 1) * alto)
                for lado in (0, 1):
                    largo = int(r.random() ** 1.6 * 13 * resta + (1.4 * resta if r.random() < .6 else 0)) * u
                    if largo >= u:
                        a, b = (0, int(largo)) if lado == 0 else (int(W - largo), W)
                        out[y0:y1, a:b] = p[y0:y1, a:b]
            for _ in range(int(9 * resta) + 1):
                x, y, w, h = r.integers(0, W - 4 * u), r.integers(0, f - 1) * alto, r.integers(1, 5) * u, r.integers(1, 3) * alto
                x, y, w, h = int(x), int(y), int(w), int(h)
                t = cv2.convertScaleAbs(cv2.resize(cv2.resize(p[y:y + h, x:x + w], (3, 2), interpolation=cv2.INTER_AREA), (w, p[y:y + h].shape[0]), interpolation=cv2.INTER_NEAREST), alpha=1.2)
                out[y:y + h, x:x + w] = t
    ap = s.get("aplasta")                                        # el barrido se descompone: tres franjas con la imagen comprimida
    if ap and i >= ap.get("de", 0) and i < ap.get("a", 9999):
        j = (i - ap.get("de", 0)) // 3
        y = np.arange(H, dtype=np.float32) / H
        c1, c2 = [(.33, .66), (.33, .66), (.16, .84), (.14, .85)][min(j, 3)]
        z = [2.4, 2.1, 1.45, 1.3][min(j, 3)]
        m = np.where(y < c1, y * 1.0, np.where(y < c2, .46 + (y - (c1 + c2) / 2) * z, y - (0.10 if j < 2 else .03)))
        out = out[np.clip(m * H, 0, H - 1).astype(int)]
    q = s.get("quema")                                           # {de, a, tope, baja}: sube y se va en `baja` cuadros
    if q and q.get("de", 0) <= i:
        d = max(q.get("a", 6) - q.get("de", 0), 1)
        t = (i - q.get("de", 0) + 1) / d
        t = t if t <= 1 else max(1 - (t - 1) * d / max(q.get("baja", 5), 1), 0)
        if t > 0:
            out = cv2.add(out, _quema(W, H, t * q.get("tope", 1.0), sem))
    vt = s.get("ventanas")                                       # recuadros con nieve que se van sumando
    if vt and vt.get("de", 0) <= i < vt.get("a", 9999):
        r = np.random.default_rng(sem + 5)
        nv = 3 + (i - vt.get("de", 0)) * vt.get("por_cuadro", 1)
        for j in range(int(nv)):
            w, h = int(r.uniform(.10, .32) * K * 1.2), int(r.uniform(.03, .20) * K)
            x, y = int(r.uniform(-.02, .92) * W), int(r.uniform(.12, .90) * H)
            tipo = r.random()
            x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
            if x1 - x0 < 8 or y1 - y0 < 8:
                continue
            if tipo < .62 or "aviso" not in vt:
                out[y0:y1, x0:x1] = _nieve(x1 - x0, y1 - y0, sem + i * 31 + j)
            else:
                out[y0:y1, x0:x1] = _aviso(W, H, vt["aviso"])[y0:y1, x0:x1]
    b = s.get("bateria")
    if b and b.get("de", 0) <= i < b.get("a", 9999):
        j = i - b.get("de", 0)
        u = K * b.get("u", .0115)
        ap_ = b.get("aplasta", [1.0])
        _pila(out, W * b.get("x", .52), H * (b.get("y_v", b.get("y", .46)) if W < H else b.get("y", .46)), u, ap_[min(j, len(ap_) - 1)], max(b.get("barras", 4) - j // b.get("cada", 6), 0))
    t = s.get("titulo")
    if t and t.get("de", 0) <= i < t.get("a", 9999):
        a, bb = _titulo(W, H, t, i // 2)
        h, w = a.shape
        x, y = int(W * t.get("x", .5) - w / 2), int(H * t.get("y", .47) - h / 2)
        z = out[y:y + h, x:x + w]
        z = PE.mezcla(z, np.full_like(z, (8, 0, 238)), a)
        out[y:y + h, x:x + w] = PE.mezcla(z, np.full_like(z, 255), bb)
    return out


SHOTS = {"vc_visor": vc_visor, "vc_cinta": vc_cinta}
