"""Osciloscopio con mensaje (skill osciloscopio-mensaje): escena «os_escena».

Una foto real de un osciloscopio con la pantalla sustituida por un haz de fósforo verde que dibuja puntos, ondas,
figuras de Lissajous, trazos de una línea y palabras (letra de un solo trazo incluida). Todo es determinista.
"""
import math, cv2, numpy as np
PE = globals().get("PE")

N = 2400            # puntos del haz en cada figura: todas tienen los mismos, así una se convierte en otra
_C = {}

# ---------------------------------------------------------------- letra de un solo trazo (rejilla 4 × 6)
_G = {
 "A": "06 02 20 42 46|04 44", "B": "06 00 30 41 42 33 03|33 44 45 36 06", "C": "41 30 10 01 05 16 36 45", "D": "00 20 42 44 26 06 00",
 "E": "40 00 06 46|03 33", "F": "40 00 06|03 33", "G": "41 30 10 01 05 16 36 45 43 23", "H": "00 06|40 46|03 43", "I": "10 30|20 26|16 36",
 "J": "40 45 36 16 05", "K": "00 06|40 03 46", "L": "00 06 46", "M": "06 00 23 40 46", "N": "06 00 46 40", "O": "10 30 41 45 36 16 05 01 10",
 "P": "06 00 30 41 42 33 03", "Q": "10 30 41 45 36 16 05 01 10|24 46", "R": "06 00 30 41 42 33 03|23 46", "S": "41 30 10 01 02 13 33 44 45 36 16 05",
 "T": "00 40|20 26", "U": "00 05 16 36 45 40", "V": "00 26 40", "W": "00 16 23 36 40", "X": "00 46|40 06", "Y": "00 23 40|23 26", "Z": "00 40 06 46",
 "0": "10 30 41 45 36 16 05 01 10", "1": "11 20 26|16 36", "2": "01 10 30 41 42 06 46", "3": "00 40 22 33 44 45 36 16 05", "4": "36 30 04 44",
 "5": "40 00 02 32 43 45 36 06", "6": "30 10 01 05 16 36 45 44 33 03", "7": "00 40 16", "8": "10 30 41 42 33 13 02 01 10|13 04 05 16 36 45 44 33",
 "9": "43 13 02 01 10 30 41 45 36 16", ".": "25 26 16 15 25", ",": "25 26 17", ":": "22 23|25 26", "!": "20 24|25 26", "¡": "20 21|22 26",
 "?": "01 10 30 41 42 23 24|25 26", "¿": "20 21|22 23 04 05 16 36 45", "-": "13 33", "(": "30 12 14 36", ")": "10 32 34 16", "'": "20 21", " ": "",
}
_ACENTOS = {"Á": ("A", "ac"), "É": ("E", "ac"), "Í": ("I", "ac"), "Ó": ("O", "ac"), "Ú": ("U", "ac"), "Ñ": ("N", "ti"), "Ü": ("U", "di")}
_MARCA = {"ac": ["2.-0.6 3.-1.7"], "ti": ["0.6-0.7 1.5-1.5 2.5-0.7 3.4-1.5"], "di": ["1.-1.3 1.-0.8", "3.-1.3 3.-0.8"]}


def _letra(ch):
    base, m = _ACENTOS.get(ch, (ch, None))
    out = [[(int(p[0]), int(p[1])) for p in tr.split()] for tr in _G.get(base, "").split("|") if tr]
    if m == "ac":
        out.append([(2, -0.7), (3, -1.7)])
    elif m == "ti":
        out.append([(.6, -.8), (1.5, -1.5), (2.5, -.9), (3.4, -1.6)])
    elif m == "di":
        out += [[(1, -1.4), (1, -.9)], [(3, -1.4), (3, -.9)]]
    return out


def texto_trazos(lineas, ancho=1.6, alto=.42, inter=1.7):
    """Renglones → polilíneas en unidades de pantalla (−1…1, y hacia abajo), centradas."""
    largo = max(max(len(l) * 5.6 - 1.6 for l in lineas), 1)
    u = min(ancho / largo, alto / 6)
    total = 6 + inter * 6 * (len(lineas) - 1) / 1.0 if len(lineas) > 1 else 6
    paso = 6 * inter
    total = 6 + paso * (len(lineas) - 1)
    out = []
    for j, l in enumerate(lineas):
        x0 = -(len(l) * 5.6 - 1.6) * u / 2
        y0 = -total * u / 2 + j * paso * u
        for k, ch in enumerate(l.upper()):
            for tr in _letra(ch):
                out.append([(x0 + (k * 5.6 + p[0]) * u, y0 + p[1] * u) for p in tr])
    return out


def _muestrea(trazos, n=N):
    """Polilíneas → n puntos (x, y) y su brillo: el salto entre trazos casi no se ve (borrado del haz)."""
    trazos = [np.array(t, np.float32) for t in trazos if len(t) > 1]
    if not trazos:
        return np.zeros((n, 2), np.float32), np.ones(n, np.float32)
    piezas = []
    for k, t in enumerate(trazos):
        for a, b in zip(t[:-1], t[1:]):
            piezas.append((a, b, 1.0))
        sig = trazos[(k + 1) % len(trazos)][0]
        if np.hypot(*(sig - t[-1])) > 1e-4:
            piezas.append((t[-1], sig, 0.0))
    largos = np.array([np.hypot(*(b - a)) * (1 if v else .12) + 1e-5 for a, b, v in piezas])
    acu = np.concatenate([[0], np.cumsum(largos)])
    s = np.linspace(0, acu[-1], n, endpoint=False)
    idx = np.clip(np.searchsorted(acu, s, "right") - 1, 0, len(piezas) - 1)
    A = np.array([p[0] for p in piezas]); B = np.array([p[1] for p in piezas]); V = np.array([p[2] for p in piezas], np.float32)
    f = ((s - acu[idx]) / largos[idx])[:, None]
    return (A[idx] + (B[idx] - A[idx]) * f).astype(np.float32), V[idx]


def _figura(g, t):
    """Puntos y brillo de la figura g en el cuadro t (t: cuadros desde que empezó)."""
    tipo = g.get("tipo", "punto")
    s = np.linspace(0, 1, N, endpoint=False, dtype=np.float32)
    tau = 2 * np.pi
    if tipo == "punto":
        r = g.get("vaga", .0)
        c = np.array([g.get("x", 0) + r * math.sin(t * .13), g.get("y", 0) + r * math.sin(t * .19 + 1.3)], np.float32)
        P = np.repeat(c[None], N, 0)
        P = P + .004 * np.stack([np.cos(s * tau * 3), np.sin(s * tau * 3)], 1)
        return P.astype(np.float32), np.ones(N, np.float32)
    if tipo == "onda":
        x = -g.get("ancho", .86) + 2 * g.get("ancho", .86) * s
        amp = g.get("amp", .34) * min(1.0, t / max(1, g.get("crece", 10)))
        env = np.sin(np.pi * s) ** .8
        habla = 1 + g.get("voz", .0) * np.sin(t * .9) * np.sin(t * .37)
        y = amp * habla * env * (np.sin(tau * (g.get("ciclos", 3) * s - t * g.get("vel", .045))) + .28 * np.sin(tau * (g.get("ciclos", 3) * 3.1 * s + t * .09)))
        return np.stack([x, y], 1).astype(np.float32), np.ones(N, np.float32)
    if tipo == "lissajous":
        a, b = g.get("a", 3), g.get("b", 2)
        d = t * g.get("giro", .055)
        r = g.get("radio", .66)
        P = np.stack([r * np.sin(a * tau * s + d), r * np.sin(b * tau * s)], 1)
        return P.astype(np.float32), np.full(N, .85, np.float32)
    clave = (tipo, str(g.get("t")), str(g.get("trazos")), g.get("ancho"), g.get("alto"))
    if clave not in _C:
        if tipo == "texto":
            t_ = g["t"] if isinstance(g["t"], list) else [g["t"]]
            tr = texto_trazos(t_, g.get("ancho", 1.62), g.get("alto", .44))
        else:
            tr = g["trazos"]
        _C[clave] = _muestrea(tr)
    return _C[clave]


def _estado(figs, i):
    """(puntos, brillo, fracción ya dibujada, ¿cabeza visible?) del haz en el cuadro i."""
    k = 0
    while k + 1 < len(figs) and figs[k + 1]["f"] <= i:
        k += 1
    g = figs[k]; t = i - g["f"]
    P, V = _figura(g, t)
    c = g.get("cambio", 7)
    if k and t < c:
        p = figs[k - 1]
        P0, V0 = _figura(p, i - p["f"])
        u = PE.EASE["inout"]((t + 1) / (c + 1))
        P = P0 + (P - P0) * u
        # la figura se parte en ondas mientras cambia
        s = np.linspace(0, 1, N, dtype=np.float32)
        rizo = g.get("rizo", .09) * math.sin(math.pi * u)
        P = P + rizo * np.stack([np.sin(s * 71 + i * 1.7), np.cos(s * 53 - i * 1.3)], 1).astype(np.float32)
        V = V0 + (V - V0) * u
    d = g.get("dibuja", 0)
    frac = 1.0 if t >= d else (t + 1) / (d + 1)
    return P, V, frac, t < d


def _traza(S, P, V, frac, cabeza, seed, i, grosor, escala, temblor=.004):
    c = np.zeros((S, S), np.uint8)
    n = max(2, int(N * frac))
    rng = np.random.RandomState((seed + i * 131) % (2 ** 31))
    ruido = cv2.GaussianBlur(rng.randn(N, 2).astype(np.float32), (1, 0), sigmaX=.1, sigmaY=9)
    Q = ((P[:n] + ruido[:n] * temblor) * (S * .5 * escala) + S * .5)
    Vn = V[:n]
    # brillo en tres niveles: trazo, cambio de figura y salto borrado
    for lo, hi, val in ((.02, .3, 34), (.3, .7, 130), (.7, 9, 235)):
        sel = (Vn > lo) & (Vn <= hi)
        if not sel.any():
            continue
        cortes = np.flatnonzero(np.diff(sel.astype(np.int8))) + 1
        segs = [np.round(x * 8).astype(np.int32) for x, s_ in zip(np.split(Q, cortes), np.split(sel, cortes)) if s_[0] and len(x) > 1]
        cv2.polylines(c, segs, False, val, grosor, cv2.LINE_AA, 3)
    # el haz se entretiene donde va despacio: esos puntos brillan más
    paso = np.hypot(*np.diff(Q, axis=0).T)
    lentos = np.flatnonzero((paso < S * .0004) & (Vn[1:] > .7))[::40]
    for j in lentos:
        cv2.circle(c, (int(Q[j, 0]), int(Q[j, 1])), max(1, grosor), 255, -1, cv2.LINE_AA)
    if cabeza:
        cv2.circle(c, (int(Q[n - 1, 0]), int(Q[n - 1, 1])), int(S * .016), 255, -1, cv2.LINE_AA)
    return c


def _foto(R, s):
    k = ("foto", s["foto"], R.W, R.H, str(s.get("revelado")))
    if k not in _C:
        im = R.source(s["foto"]).frame(0)
        rv = s.get("revelado", {})
        x = im.astype(np.float32) / 255
        x = np.power(x, rv.get("gamma", 1.35))
        x *= np.array(rv.get("tinte", [.50, .56, .60]), np.float32)
        _C[k] = np.clip(x * 255, 0, 255).astype(np.uint8)
    return _C[k]


def _mascara(S, forma):
    k = ("masc", S, forma)
    if k not in _C:
        m = np.zeros((S, S), np.uint8)
        if forma == "redonda":
            cv2.circle(m, (S // 2, S // 2), int(S * .5) - 2, 255, -1, cv2.LINE_AA)
        else:
            r = int(S * .09)
            cv2.rectangle(m, (r, 2), (S - r, S - 3), 255, -1); cv2.rectangle(m, (2, r), (S - 3, S - r), 255, -1)
            for cx in (r, S - r):
                for cy in (r, S - r):
                    cv2.circle(m, (cx, cy), r - 2, 255, -1, cv2.LINE_AA)
        _C[k] = cv2.GaussianBlur(m, (0, 0), max(.8, S * .006))
    return _C[k]


def _vidrio(S, ret):
    """Vidrio apagado y retícula grabada (con marcas), precalculados."""
    k = ("vidrio", S, ret)
    if k not in _C:
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S - .5
        r = np.sqrt(xx * xx + yy * yy)
        base = np.clip(1 - r * 1.25, 0, 1)[..., None] * np.array([14, 27, 15], np.float32) + np.array([5, 9, 5], np.float32)
        brillo = np.exp(-(((xx + .17) ** 2) / .03 + ((yy + .27) ** 2) / .006))[..., None] * np.array([20, 24, 22], np.float32)
        g = np.zeros((S, S), np.uint8)
        th = max(1, int(S / 650))
        for j in range(-4, 5):
            p = int(S / 2 + j * S / 10)
            cv2.line(g, (p, int(S * .1)), (p, int(S * .9)), 255 if j == 0 else 150, th, cv2.LINE_AA)
            cv2.line(g, (int(S * .1), p), (int(S * .9), p), 255 if j == 0 else 150, th, cv2.LINE_AA)
        for j in range(-24, 25):
            p = int(S / 2 + j * S / 60)
            cv2.line(g, (p, S // 2 - S // 110), (p, S // 2 + S // 110), 190, th)
            cv2.line(g, (S // 2 - S // 110, p), (S // 2 + S // 110, p), 190, th)
        _C[k] = ((base + brillo).astype(np.uint8), (g.astype(np.float32) * ret / 255))
    return _C[k]


def _curva(S, k_):
    k = ("curva", S, k_)
    if k not in _C:
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
        u, v = xx / S * 2 - 1, yy / S * 2 - 1
        f = 1 + k_ * (u * u + v * v)
        _C[k] = cv2.convertMaps((u * f + 1) * S / 2, (v * f + 1) * S / 2, cv2.CV_16SC2)
    return _C[k]


def os_escena(R, s, i, k):
    """Plano: foto, pantallas [{x,y,w,h en pixeles de la foto, forma, figuras?, semilla?}], encuadre {de:[x,y,alto], a:[...]},
    mira (índice de la pantalla que sigue la cámara), figuras (las de la primera pantalla) y focos [{x,y,r,amp,vel}]."""
    W, H = R.W, R.H
    v = PE.fmt(W, H) == "v"
    foto = _foto(R, s)
    pans = s["pantallas"]
    mira = pans[s.get("mira", 0)]
    cuadro = i + s.get("desde", 0)                       # las figuras se cuentan sobre el video, no sobre el plano
    enc = s.get("encuadre_v" if v else "encuadre") or {"de": [.5, .45, .2]}
    a, b = enc["de"], enc.get("a", enc["de"])
    u = PE.EASE[s.get("curva_camara", "inout")](i / max(1, s["dur"] - 1))
    ex, ey, alto = [a[j] + (b[j] - a[j]) * u for j in range(3)]
    mano = s.get("pulso_camara", .0016)
    ex += mano * math.sin(cuadro * .071) + mano * .5 * math.sin(cuadro * .19 + 2)
    ey += mano * math.sin(cuadro * .053 + 1)
    esc = alto * (H if not v else W) / mira["h"]
    fh, fw = foto.shape[:2]
    esc = max(esc, W / fw, H * s.get("cubre_alto", 0) / fh)   # nunca se ve la orilla de la foto a lo ancho
    ox, oy = ex * W - mira["x"] * esc, ey * H - mira["y"] * esc
    ox = min(0.0, max(W - fw * esc, ox))
    oy = min(0.0, max(H - fh * esc, oy)) if fh * esc >= H else (H - fh * esc) * .5
    M = np.float32([[esc, 0, ox], [0, esc, oy]])
    fr = cv2.warpAffine(foto, M, (W, H), flags=cv2.INTER_LINEAR if esc > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
    foco = s.get("foco_fondo", 0)
    if foco:
        fr = cv2.GaussianBlur(fr, (0, 0), foco * H / 1080)
    for fo in s.get("focos", []):                        # un piloto o una torreta que late despacio
        px, py, r = fo["x"] * esc + ox, fo["y"] * esc + oy, fo["r"] * esc
        if -r < px < W + r and -r < py < H + r:
            g = _halo(int(px), int(py), r, W, H)
            amp = fo.get("amp", .5) * math.sin(cuadro * fo.get("vel", .16))
            luz = cv2.merge([cv2.convertScaleAbs(g, alpha=c * abs(amp)) for c in fo.get("color", [12, 24, 110])])
            fr = cv2.add(fr, luz) if amp > 0 else cv2.subtract(fr, luz)
    for n, pan in enumerate(pans):
        figs = pan.get("figuras") or s["figuras"]
        _pantalla(fr, s, pan, figs, cuadro, esc, ox, oy, n)
    return fr


def _halo(px, py, r, W, H):
    g = np.zeros((H // 8, W // 8), np.uint8)
    cv2.circle(g, (px // 8, py // 8), max(1, int(r / 14)), 255, -1)
    g = cv2.GaussianBlur(g, (0, 0), max(1.0, r / 14))
    return cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)


def _pantalla(fr, s, pan, figs, cuadro, esc, ox, oy, n):
    H, W = fr.shape[:2]
    dw, dh = pan["w"] * esc, pan["h"] * esc
    cx, cy = pan["x"] * esc + ox, pan["y"] * esc + oy
    if cx + dw < 0 or cx - dw > W or cy + dh < 0 or cy - dh > H:
        return
    S = int(max(160, min(1100, max(dw, dh))))
    forma = pan.get("forma", "rect")
    seed = PE.hash_estable(pan.get("semilla", "osc%d" % n)) % 100000
    grosor = max(1, int(round(S * s.get("grosor", .0046))))
    zoom_fig = pan.get("escala_figura", .72 if forma == "redonda" else .90)
    aplasta = min(1.0, dw / max(dh, 1)), min(1.0, dh / max(dw, 1))      # que el estirado a la pantalla no deforme la figura
    acum = np.zeros((S, S), np.uint8)
    decae = s.get("persistencia", .54)
    for j in range(s.get("estela", 6) if n == 0 else 3, -1, -1):        # el fósforo guarda lo de los cuadros anteriores
        if cuadro - j < 0:
            continue
        P, V, frac, cab = _estado(figs, cuadro - j)
        P = P * np.array([min(1.0, dh / dw), min(1.0, dw / dh)], np.float32)
        c = _traza(S, P, V, frac, cab, seed, cuadro - j, grosor, zoom_fig, s.get("temblor", .004))
        acum = cv2.max(acum, c if j == 0 else cv2.convertScaleAbs(c, alpha=decae ** j))
    P, V, frac, cab = _estado(figs, cuadro)
    if np.ptp(P[:, 0]) < .05 and np.ptp(P[:, 1]) < .05:                 # punto quieto: halo grande y caliente
        q = (P[0] * np.array([min(1.0, dh / dw), min(1.0, dw / dh)]) * (S * .5 * zoom_fig) + S * .5).astype(int)
        cv2.circle(acum, (int(q[0]), int(q[1])), int(S * s.get("radio_punto", .019)), 255, -1, cv2.LINE_AA)
    foco_haz = cv2.GaussianBlur(acum, (0, 0), max(.6, S * s.get("desenfoque_haz", .0017)))
    g1 = cv2.GaussianBlur(acum, (0, 0), S * .012)
    q_ = cv2.resize(acum, (S // 4, S // 4), interpolation=cv2.INTER_AREA)
    g2 = cv2.resize(cv2.GaussianBlur(q_, (0, 0), S * .012), (S, S), interpolation=cv2.INTER_LINEAR)
    base, ret = _vidrio(S, s.get("reticula", .42))
    col = np.array(s.get("color_haz", [150, 255, 96]), np.float32) / 255      # BGR, verde P31
    f = foco_haz.astype(np.float32); a1 = g1.astype(np.float32); a2 = g2.astype(np.float32)
    parpadeo = 1 + .035 * math.sin(cuadro * 2.3) + .02 * math.sin(cuadro * 5.1)
    luz = (f * 1.05 + a1 * 1.15 + a2 * 1.5) * parpadeo
    pant = base.astype(np.float32) + luz[..., None] * col
    pant += (np.clip(f - 150, 0, None) * 1.9)[..., None] * np.array([1, .7, 1], np.float32)
    pant += (ret * (22 + a2 * 2.6 + a1 * .5))[..., None] * np.array([.55, 1, .6], np.float32)
    pant = np.clip(pant, 0, 255).astype(np.uint8)
    m1, m2 = _curva(S, s.get("curvatura", .045))
    pant = cv2.remap(pant, m1, m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    masc = _mascara(S, forma)
    k_ = ("borde", S, forma)
    if k_ not in _C:
        bm = cv2.copyMakeBorder((masc > 128).astype(np.uint8) * 255, 2, 2, 2, 2, cv2.BORDER_CONSTANT)
        d = cv2.distanceTransform(bm, cv2.DIST_L2, 3)[2:-2, 2:-2]
        _C[k_] = (np.clip(.30 + d / (S * .09), 0, 1) * 255).astype(np.uint8)
    pant = cv2.multiply(pant, cv2.merge([_C[k_]] * 3), scale=1 / 255)
    iw, ih = int(round(dw)), int(round(dh))
    pant = cv2.resize(pant, (iw, ih), interpolation=cv2.INTER_AREA if iw < S else cv2.INTER_LINEAR)
    masc = cv2.resize(masc, (iw, ih), interpolation=cv2.INTER_LINEAR)
    x0, y0 = int(round(cx - iw / 2)), int(round(cy - ih / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + iw), min(H, y0 + ih)
    if X1 > X0 and Y1 > Y0:
        p_ = pant[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; m_ = masc[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        fr[Y0:Y1, X0:X1] = PE.mezcla(fr[Y0:Y1, X0:X1], p_, m_)
    # ---- la luz del haz se derrama sobre el aparato y el cuarto
    wq, hq = W // 8, H // 8
    sp = np.zeros((hq, wq), np.float32)
    energia = min(1.0, float(q_.mean()) / 9 + .12) * pan.get("derrame", 1.0)
    cv2.ellipse(sp, (int(cx / 8), int(cy / 8)), (max(1, int(dw / 15)), max(1, int(dh / 15))), 0, 0, 360, energia, -1)
    sp = cv2.GaussianBlur(sp, (0, 0), max(2.0, dh / 26))
    sp = cv2.resize(sp, (W, H), interpolation=cv2.INTER_LINEAR)
    tex = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    derr = cv2.multiply(sp, tex.astype(np.float32) * s.get("derrame", 1.25) + 12)
    fr[:] = cv2.add(fr, cv2.merge([cv2.convertScaleAbs(derr, alpha=float(c)) for c in col]))


# ================================================================== el aparato filmado (escena «os_rack»)
"""os_rack  Una toma filmada de un osciloscopio (cámara fija) puesta en un cuarto oscuro: el panel se endereza, se apila dos
veces, se le quita la señal original y se le pone la nuestra; la luz del haz enciende perillas y metal, y todo se vuelve a
filmar con cámara en mano, foco que respira, polvo y ruido de sensor.

  {"scene": "os_rack", "src": …, "panel": [4 esquinas del frente en pixeles de la toma: ↖ ↗ ↘ ↙], "vidrio": [4 esquinas de la pantalla],
   "aparatos": [{"in": 0, "y": 0, "x": 0, "esc": 1, "cola": .12, "fondo": .05}, …], "cuarto": {src, in, …},
   "encuadre": {"x", "y", "ancho"} (y encuadre_v), "figuras": [{"f", "tipo", …, "vel"}], "letrero": {...}}

Unidades del plano: el frente del aparato mide 1 de ancho. El haz es un punto que recorre la figura: `vel` son vueltas por
segundo. Con vel < 1 se ve la cabeza caliente y su cola; con vel > 12 la figura entera se sostiene sola."""
ALTO_PANEL = .53
CIAN = (176, 238, 36)                                    # BGR del fósforo medido en el reel; el centro se quema a blanco
PPU = 860                                                # pixeles por unidad del plano


def _ruido(t, semilla, f=(.23, .61, 1.37, 2.9), a=(1, .55, .22, .07)):
    """Pulso de mano: lento y grande, con temblor chico encima. Suave y repetible."""
    r = np.random.RandomState(semilla)
    fa = r.uniform(0, 6.283, len(f))
    return sum(k * math.sin(6.283 * q * t + p) for q, k, p in zip(f, a, fa)) / 1.2


def _camino(g, n=4096):
    """La figura como un solo recorrido cerrado, por longitud: (puntos, brillo)."""
    k = ("camino", str({q: v for q, v in g.items() if q not in ("f", "vel", "cambio")}))
    if k not in _C:
        t = g.get("tipo")
        s = np.linspace(0, 1, n, endpoint=False, dtype=np.float32)
        if t in ("texto", "trazo"):
            tr = texto_trazos(g["t"], g.get("ancho", 1.5), g.get("alto", .4)) if t == "texto" else g["trazos"]
            P, V = _muestrea(tr, n)
        elif t == "xy":                                   # figura XY libre: suma de vueltas [frecuencia, radio, fase]
            P = np.stack([sum(r * np.cos(6.2832 * (f * s) + a) for f, r, a in g["x"]), sum(r * np.sin(6.2832 * (f * s) + a) for f, r, a in g["y"])], 1).astype(np.float32)
            V = np.ones(n, np.float32)
        else:
            P, V = np.zeros((n, 2), np.float32), np.ones(n, np.float32)
        _C[k] = (P * g.get("tam", 1.0), V)
    return _C[k]


def _punto_en(g, fase, t):
    """Posición y brillo del haz para un arreglo de fases (en vueltas)."""
    P, V = _camino(g)
    n = len(P)
    if g.get("tipo") == "punto":
        r = g.get("vaga", .3)
        return np.stack([r * np.sin(t * 2.1) + .25 * r * np.sin(t * 5.3), r * .8 * np.sin(t * 2.9 + 1)], 1), np.ones(len(fase), np.float32)
    u = fase % 1.0
    m = g.get("mosaico")                                  # la figura chica repetida en renglones: cada copia, un instante
    if m:
        c, r = m
        z = fase * g.get("vel", 1)
        celda = np.floor(u * c * r).astype(int)
        i = ((u * c * r) % 1.0 * n).astype(int) % n
        cx, cy = celda % c, celda // c
        baila = g.get("baila", .10)
        ox = (cx + .5) / c * 2 - 1 + baila * np.sin(t * 7 + cy * 1.9 + cx * .6) / c
        oy = (cy + .5) / r * 2 - 1 + baila * 1.4 * np.sin(t * 5.2 + cx * 1.3 + cy) / r
        q = P[i] * np.array([.92 / c, .92 / r]) + np.stack([ox * .84, oy * .84], 1)
        return q, V[i] * (.72 + .28 * np.sin(t * 9 + celda * 1.7))
    i = (u * n).astype(int) % n
    q, b = P[i].copy(), V[i]
    d = g.get("deforma", 0)                               # interferencia: un gajo de la figura se jala y vibra
    if d:
        a = np.exp(-((u - (.5 + .32 * np.sin(t * 1.3))) / .05) ** 2)
        q += (d * a * np.sin(u * 420 + t * 31))[:, None] * np.array([.7, 1.0])
        q += .35 * d * np.stack([np.sin(q[:, 1] * 5 + t * 6), np.sin(q[:, 0] * 4 + t * 4.4)], 1)
    g_ = g.get("giro", 0)
    if g_:                                                # vuelta con volumen
        q[:, 0] *= math.cos(g_ * t)
    return q, b


def _haz(figs, t, fps, cola, S, seed):
    """Raster del haz en el instante t: deposita luz por cada pasada reciente, con la cola del fósforo."""
    m = 5200
    edad = np.concatenate([np.linspace(0, cola * 1.2, m // 2), np.linspace(cola * 1.2, cola * 5, m // 2)]).astype(np.float32)
    r = np.random.RandomState((seed + int(t * fps) * 97) % (2 ** 31))
    edad = edad + r.uniform(0, cola * 5 / m, m)
    tt = t - edad
    X, Y, B = [], [], []
    luz = np.exp(-edad / cola) * np.r_[np.ones(m // 2), np.full(m // 2, 3.2)]
    for k, g in enumerate(figs):
        a = g["f"] / fps
        b = figs[k + 1]["f"] / fps if k + 1 < len(figs) else 1e9
        sel = (tt >= a) & (tt < b)
        if not sel.any():
            continue
        q, v = _punto_en(g, g.get("fase", 0) + (tt[sel] - a) * g.get("vel", 1.0), tt[sel])
        nace = np.clip((tt[sel] - a) / max(g.get("cambio", 5) / fps, 1e-3), 0, 1)
        if k and g.get("tipo") != "punto":                # al cambiar de figura la señal se desordena un instante
            q = q + ((1 - nace) ** 2 * .22)[:, None] * np.stack([np.sin(tt[sel] * 310), np.cos(tt[sel] * 270 + 1)], 1)
        X.append(q[:, 0]); Y.append(q[:, 1]); B.append(v * luz[sel] * g.get("luz", 1.0))
    c = np.zeros((S, S), np.float32)
    if X:
        x, y, b = np.concatenate(X), np.concatenate(Y), np.concatenate(B)
        x = (x + r.normal(0, .0035, len(x))) * .5 * S * .94 + S / 2
        y = (y + r.normal(0, .0035, len(y))) * .5 * S * .94 + S / 2
        ok = (x > 1) & (x < S - 2) & (y > 1) & (y < S - 2)
        x, y, b = x[ok], y[ok], b[ok].astype(np.float32)
        x0, y0 = x.astype(int), y.astype(int)
        fx, fy = x - x0, y - y0
        for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            np.add.at(c, (y0 + dy, x0 + dx), b * w)
    return c / m * 5200


def _tono_panel(s, img):
    """La toma, apagada: el cuarto casi no se ve, el rojo de las perillas sí."""
    x = img.astype(np.float32) / 255
    g = x.mean(2, keepdims=True)
    x = g + (x - g) * s.get("sat", .95)
    return np.clip(x, 0, 1) ** s.get("gamma", 1.7)


def _aparato(F, s, a, esq, rect, ts, medidas):
    """Un aparato enderezado sobre el plano, sin su señal original: (imagen, máscara, matriz del vidrio)."""
    x0, x1, y0, ppu, pw, ph = medidas
    e, ox, oy = a.get("esc", 1.0), a.get("x", 0), a["y"]
    T = cv2.getPerspectiveTransform(esq, (rect - [x0, y0]).astype(np.float32) * ppu)
    f = PE.promedio([F.frame(max(ts + d, 0)) for d in (-.06, 0, .06)])     # la toma trae pocos cuadros: se funden
    g = cv2.warpPerspective(f, T, (pw, ph), flags=cv2.INTER_CUBIC)
    m = cv2.warpPerspective(np.full(f.shape[:2], 255, np.uint8), T, (pw, ph)).astype(np.float32) / 255
    yy = (np.arange(ph) / ppu + y0)[:, None]; xx = (np.arange(pw) / ppu + x0)[None]
    arriba, abajo = oy - a.get("techo", .0), oy + ALTO_PANEL * e + (a.get("mesa", 0) or .004)
    borde = np.clip((yy - arriba) * 120, 0, 1) * np.clip((abajo - yy) * (120 if not a.get("mesa") else 6), 0, 1)
    lado = np.clip((xx - (ox - .012)) * 90, 0, 1) * np.clip((ox + e + .012 - xx) * 90, 0, 1)
    bajo = np.clip((yy - oy - ALTO_PANEL * e) * 60, 0, 1)                  # la mesa sí se extiende a los lados
    m = m * borde * np.maximum(lado, bajo * np.clip((xx - x0) * 8, 0, 1) * np.clip((x1 - xx) * 8, 0, 1))
    x = _tono_panel(s, cv2.GaussianBlur(g, (0, 0), ppu * .0012)) * a.get("luz", 1.0)
    # ---- vidrio nuevo: se tapa la señal original
    q = cv2.perspectiveTransform(np.float32([s["vidrio"]]), T)[0]
    S = 440
    VT = cv2.getPerspectiveTransform(np.float32([[0, 0], [S, 0], [S, S], [0, S]]), q)
    base, _ = _vidrio(S, 0)
    vid = cv2.warpPerspective(base, VT, (pw, ph)).astype(np.float32) / 255 * np.array([1.25, 1.0, .5], np.float32) * a.get("vidrio", .5)
    mv = cv2.warpPerspective(cv2.resize(_mascara(S, "rect"), (S, S)), VT, (pw, ph)).astype(np.float32)[..., None] / 255
    x = x * (1 - mv) + vid * mv
    return x, m, VT


def os_rack(R, s, i, k):
    W0, H0 = R.W, R.H
    v = PE.fmt(W0, H0) == "v"
    q0 = s.get("res", .6) if min(W0, H0) > 700 else 1.0      # el cuarto a oscuras se arma al 60 % y se amplía: el ruido y el letrero van a tamaño real
    W, H = int(W0 * q0), int(H0 * q0)
    t = (i + s.get("desde", 0)) / R.fps
    K = min(W, H)
    ppu = max(300, int(PPU * K / 1080))
    x0, x1, y0 = -.16, 1.16, -.16                          # lo que se dibuja del plano
    y1 = max(a["y"] + ALTO_PANEL * a.get("esc", 1) for a in s["aparatos"]) + .42
    pw, ph = int((x1 - x0) * ppu), int((y1 - y0) * ppu)
    plano = np.zeros((ph, pw, 3), np.float32)
    capa = np.zeros((ph, pw), np.float32)                  # dónde hay aparato (lo demás es cuarto)
    luz = np.zeros((ph // 8, pw // 8), np.float32)
    haces = []
    F = R.source(s["src"])
    esq, S = np.float32(s["panel"]), 440
    for n in range(len(s["aparatos"]) - 1, -1, -1):        # de abajo hacia arriba: el de encima tapa
        a = s["aparatos"][n]
        e, ox, oy = a.get("esc", 1.0), a.get("x", 0), a["y"]
        rect = np.float32([[ox, oy], [ox + e, oy], [ox + e, oy + ALTO_PANEL * e], [ox, oy + ALTO_PANEL * e]])
        ts = round((a.get("in", 0) + t) * s.get("cuadros_toma", 9)) / s.get("cuadros_toma", 9)      # la toma trae 9 cuadros por segundo: entre uno y otro se reusa
        clave = ("aparato", n, ts, pw, ph)
        if clave not in _C:
            for z in [z for z in _C if z[0] == "aparato" and z[1] == n]:
                del _C[z]
            _C[clave] = _aparato(F, s, a, esq, rect, ts, (x0, x1, y0, ppu, pw, ph))
        x, m, VT = _C[clave]
        m3 = m[..., None]
        plano = plano * (1 - m3) + x * m3
        capa = np.maximum(capa, m)
        # ---- el haz
        c = _haz(s["figuras"], t - a.get("tarde", 0), R.fps, a.get("cola", .11), S, 7 + n * 131)
        if a.get("memoria"):                               # fósforo largo: la figura entera se queda, tenue
            c += _haz([dict(z, vel=max(z.get("vel", 1), 9.0) if z.get("tipo") != "punto" else 1, luz=1) for z in s["figuras"]], t - a.get("tarde", 0), R.fps, .16, S, 11) * a["memoria"]
        nit = cv2.GaussianBlur(c, (0, 0), 1.7) * 2.1          # trazo del reel: ~1.6 % del vidrio, con halo
        med = cv2.GaussianBlur(c, (0, 0), 5.0) * 4.6
        lar = cv2.resize(cv2.GaussianBlur(cv2.resize(c, (S // 4, S // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (S, S)) * 6.5
        ex = s.get("exposicion", 1.0)
        nit, med, lar = nit * ex, med * ex, lar * ex
        brillo = np.dstack([np.minimum((nit * .85 + med * .42 + lar * .26) * z / 255, 1.6) for z in CIAN]) + (np.clip(nit - .9, 0, 1.6) * .42)[..., None]
        if ("ventana", S) not in _C:                       # el halo se apaga antes de la orilla del vidrio
            u = np.clip(np.minimum(np.arange(S), np.arange(S)[::-1]) / (S * .07), 0, 1); u = u * u * (3 - 2 * u)
            _C[("ventana", S)] = (u[:, None] * u[None])[..., None].astype(np.float32)
        haces.append((VT, brillo * _C[("ventana", S)]))
        en = float(min(c.mean() * 1.0, .55)) * s.get("derrame", 1.0)
        pos = cv2.moments(c.astype(np.float32))
        px = (pos["m10"] / pos["m00"], pos["m01"] / pos["m00"]) if pos["m00"] > 1e-3 else (S / 2, S / 2)
        cen = cv2.perspectiveTransform(np.float32([[px]]), VT)[0, 0]
        o = np.zeros_like(luz); cv2.circle(o, (int(cen[0] / 8), int(cen[1] / 8)), max(2, int(ppu * .10 / 8)), en, -1)
        luz += cv2.GaussianBlur(o, (0, 0), ppu * .055 / 8) * 1.3 + cv2.GaussianBlur(o, (0, 0), ppu * .17 / 8) * 3.0
    L = cv2.resize(luz, (pw, ph), interpolation=cv2.INTER_LINEAR)[..., None]
    amb = np.array(s.get("ambiente", [.212, .217, .226]), np.float32)
    out = plano * (amb + L * np.array([z / 255 for z in CIAN], np.float32) * 2.2)
    for VT, b in haces:                                    # el haz va encima, ya con su resplandor dentro del vidrio
        out += cv2.warpPerspective(b.astype(np.float32), VT, (pw, ph), flags=cv2.INTER_LINEAR)
    for q in s.get("leds", []):                            # testigos encendidos
        o = np.zeros((ph, pw), np.uint8); px = (int((q[0] - x0) * ppu), int((q[1] - y0) * ppu)); rr_ = max(2, int(ppu * .0042))
        cv2.ellipse(o, px, (int(rr_ * q[3] if len(q) > 3 else rr_), rr_), 0, 0, 360, 255, -1, cv2.LINE_AA)
        o = cv2.GaussianBlur(o, (0, 0), 1).astype(np.float32) / 255 + cv2.GaussianBlur(o, (0, 0), ppu * .010).astype(np.float32) / 255 * 1.6
        out += o[..., None] * (np.array(PE.hex2bgr(q[2]), np.float32) / 255)
    for q in s.get("cables", []):                          # cables que cuelgan de un aparato al otro
        p = np.array(q["p"], np.float32)
        u = np.linspace(0, 1, 40)[:, None]
        c = (1 - u) ** 3 * p[0] + 3 * (1 - u) ** 2 * u * p[1] + 3 * (1 - u) * u * u * p[2] + u ** 3 * p[3]
        c = ((c - [x0, y0]) * ppu * 8).astype(np.int32)
        gr = max(2, int(ppu * q.get("g", .013)))
        cm = np.zeros((ph, pw), np.uint8); cv2.polylines(cm, [c], False, 255, gr, cv2.LINE_AA, 3)
        cb = np.zeros((ph, pw), np.uint8); cv2.polylines(cb, [c - [int(gr * 1.6), int(gr * 2.2)]], False, 255, max(1, gr // 4), cv2.LINE_AA, 3)
        z = (cv2.GaussianBlur(cm, (0, 0), 1.3).astype(np.float32) / 255 * capa)[..., None]      # pasa detrás de la orilla del aparato
        out = out * (1 - z * .95) + (cv2.GaussianBlur(cb, (0, 0), 1).astype(np.float32) / 255)[..., None] * z * (np.array([.030, .032, .034], np.float32) + L * np.array([.35, .45, .1], np.float32))
    # ---------------------------------------------------------------- otra vez la cámara, ahora en la mano
    en = s.get("encuadre_v" if v else "encuadre")
    mano = s.get("mano", 1.0)
    dx, dy = _ruido(t, 3) * .020 * mano, _ruido(t, 8) * .017 * mano
    rz, zz = math.radians(en.get("rz", 0) + _ruido(t, 21) * .85 * mano), 1 + .012 * _ruido(t, 34, (.17, .43), (1, .5)) * mano
    u = np.clip(t / s.get("dur_total", 14), 0, 1)
    der = s.get("deriva", [[0, 0, 0, 1]])                  # [u, x, y, zoom]: a dónde se va la mano a lo largo de la toma
    D = [float(np.interp(u, [q[0] for q in der], [q[j] for q in der])) for j in (1, 2, 3)]
    anc = en["ancho"] * W * zz * D[2]
    cx, cy = (en["x"] + D[0] + dx) * W, (en["y"] + D[1] + dy * W / H) * H
    alt = s["aparatos"][-1]["y"] + ALTO_PANEL
    pit, yaw = .035 * _ruido(t, 55, (.13, .37), (1, .4)) + en.get("pica", .05), .03 * _ruido(t, 66, (.11, .31), (1, .4)) + en.get("gira", -.05)
    P3 = []
    for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        X, Y = px - .5, py - alt / 2
        Z = 1 + yaw * X + pit * Y
        X, Y = X / Z, Y / Z
        P3.append([cx + anc * (X * math.cos(rz) - Y * math.sin(rz)), cy + anc * (X * math.sin(rz) + Y * math.cos(rz))])
    HM = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]), np.float32(P3))
    cu = s["cuarto"]
    B = R.source(cu["src"]); L_ = cu.get("largo", 6.5)
    tb = (t * cu.get("vel", .5)) % (2 * L_); tb = cu.get("in", .2) + (tb if tb < L_ else 2 * L_ - tb)
    b = B.frame(tb)
    esc = cu.get("esc_v" if v else "esc", 1.0) * max(W / b.shape[1], H / b.shape[0]) * (1 + (D[2] * zz - 1) * .45)
    c_, s_ = math.cos(rz) * esc, math.sin(rz) * esc
    fx, fy = cu.get("foco_v" if v else "foco", [.5, .5])
    mx, my = W / 2 + (D[0] + dx) * W * .45, H / 2 + (D[1] + dy * W / H) * H * .45      # el fondo se mueve menos: hay distancia
    MB = np.float32([[c_, -s_, mx - c_ * fx * b.shape[1] + s_ * fy * b.shape[0]], [s_, c_, my - s_ * fx * b.shape[1] - c_ * fy * b.shape[0]]])
    q_ = 4
    b = cv2.warpAffine(b, MB / np.float32([[q_], [q_]]), (W // q_, H // q_), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    b = cv2.GaussianBlur(b, (0, 0), cu.get("borroso", .006) * K / q_).astype(np.float32) / 255
    kl = ("luzcuarto", W, H, str(cu))
    if kl not in _C:                                       # una lámpara fuera de cuadro toca solo un pedazo del librero
        gy, gx = np.mgrid[0:H // q_, 0:W // q_].astype(np.float32)
        lx, ly, lr = cu.get("lampara_v" if v else "lampara", [.95, .2, .35])
        d = np.hypot((gx * q_ - lx * W) / K, (gy * q_ - ly * H) / K * .8)
        _C[kl] = (np.exp(-(d / lr) ** 2) * cu.get("luz", .55) + cu.get("minimo", .012))[..., None]
    b = b ** 1.5 * _C[kl] * np.array([.70, .84, 1.08], np.float32)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    fr = cv2.warpPerspective(out, HM, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpPerspective(cv2.GaussianBlur(capa, (0, 0), 1.2), HM, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    q8 = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    halo = cv2.resize(cv2.GaussianBlur(np.maximum(q8 - .25, 0), (0, 0), K * .05 / 8), (W, H))       # lente: velo alrededor de lo encendido
    fr = b * (1 - al) + fr + halo * .20
    # ---- foco que respira y se pierde un instante
    foco = .55 + .35 * abs(_ruido(t, 77, (.4, .9), (1, .5)))
    for a_ in s.get("desenfoques", []):
        foco += a_.get("px", 7) * math.exp(-((t - a_["t"]) / a_.get("dura", .22)) ** 2)
    fr = cv2.GaussianBlur(fr, (0, 0), max(.3, foco * K / 1080))
    # ---- polvo cerca de la luz
    r = np.random.RandomState(41)
    for _ in range(s.get("polvo", 26)):
        px, py, pz, fa = r.uniform(0, 1), r.uniform(0, 1), r.uniform(.4, 1.5), r.uniform(0, 6.28)
        X = int(((px + .012 * t * pz + .015 * math.sin(t * .7 + fa)) % 1) * W); Y = int(((py - .010 * t * pz + .012 * math.sin(t * .5 + fa * 2)) % 1) * H)
        z = q8[min(Y // 8, H // 8 - 1), min(X // 8, W // 8 - 1)].max() + .05
        rad = max(1, int(K * .0011 * pz * (1 + 1.6 * (pz > 1.25))))
        if 3 * rad < X < W - 3 * rad and 3 * rad < Y < H - 3 * rad:
            cv2.circle(fr, (X, Y), rad, tuple(float(fr[Y, X, j]) + float(min(z, .5) * .16 * (.5 + .5 * math.sin(t * 2 + fa)) * q) for j, q in enumerate((.9, 1, .6))), -1, cv2.LINE_AA)
    fr = cv2.pow(cv2.max(fr + s.get("negro", .012), 0), 1 / 1.12)
    fr = cv2.convertScaleAbs(fr, alpha=255)
    if q0 != 1:
        fr = cv2.resize(fr, (W0, H0), interpolation=cv2.INTER_CUBIC)
    # ---- ruido de sensor: más en las sombras, con un poco de color
    kn = ("ruido", W0, H0)
    if kn not in _C:
        rr = np.random.RandomState(5)
        nz = rr.normal(0, 1, ((H0 + 128) // 2, (W0 + 128) // 2, 3)).astype(np.float32)
        nz = cv2.resize(nz * .45 + nz.mean(2, keepdims=True), (W0 + 128, H0 + 128))
        _C[kn] = np.clip(nz * 255 * s.get("ruido", .012), 0, 60).astype(np.uint8), np.clip(-nz * 255 * s.get("ruido", .012), 0, 60).astype(np.uint8)
    rr = np.random.RandomState((k * 7919 + i * 104729) % (2 ** 31))
    ox, oy = rr.randint(0, 128, 2)
    fr = cv2.subtract(cv2.add(fr, _C[kn][0][oy:oy + H0, ox:ox + W0]), _C[kn][1][oy:oy + H0, ox:ox + W0])
    le = s.get("letrero")
    if le:
        _letrero(fr, le, W0, H0, v)
    return fr


def _letrero(fr, le, W, H, v):
    """Dos renglones blancos y chicos, quietos, como los pone la app."""
    from PIL import Image, ImageDraw
    k = ("letrero", W, H, str(le))
    if k not in _C:
        K = min(W, H)
        px = int(K * le.get("size_v" if v else "size", .041))
        fu = PE.font("Bold", px)
        L = le["t_v"] if v and "t_v" in le else le["t"]
        an = [fu.getlength(q) for q in L]
        im = Image.new("L", (int(max(an)) + 8, int(px * 1.26 * len(L)) + 8), 0)
        d = ImageDraw.Draw(im)
        for j, q in enumerate(L):
            d.text((4 + ((max(an) - an[j]) / 2 if (v or le.get("centro")) else 0), 2 + j * px * 1.26), q, font=fu, fill=250)
        _C[k] = np.array(im)
    a = _C[k]
    x, y = le["pos_v"] if v else le["pos"]
    X = int(x * W - (a.shape[1] / 2 if (v or le.get("centro")) else 0)); Y = int(y * H - a.shape[0] / 2)
    z = fr[Y:Y + a.shape[0], X:X + a.shape[1]]
    z[:] = PE.mezcla(z, np.full_like(z, 250), a)


SHOTS = {"os_escena": os_escena, "os_rack": os_rack}
GFX = {}
TRANS = {}
POST = {}
