"""mo_monocromo: pieza deportiva en blanco y negro o sepia muy contrastado con UN solo objeto en color.

Escena `mo_toma` (plano): encuadre propio por formato, rampas de velocidad, revelado monocromo, fondo quemado (con mate
de persona), color aislado por tono y zona con máscara suave y seguimiento, estela y arrastre final.
Transición `mo_latigo` y gráfico `mo_frase`. El negativo de 1–2 cuadros es el `accent: ["invert"]` del motor.
"""
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador

# tonos: color (B,G,R) de la sombra, del medio y de la luz
TONOS = {"bn": ((9, 9, 9), (120, 120, 120), (244, 244, 244)),
         "sepia": ((8, 11, 15), (100, 117, 134), (222, 237, 246)),
         "crema": ((12, 13, 14), (112, 121, 128), (232, 241, 245))}
# color que se salva: tono central en grados (0 = rojo), medio ancho con máscara llena, caída, saturación y luz mínimas (rampa),
# saturación que se gana, cuánto se jala al tono central, área mínima de una mancha (fracción del cuadro) y pluma (px a 1080)
CLAVE = {"h": -8, "ancho": 14, "suave": 6, "sat": [.30, .46], "val": [.04, .12], "viva": 1.16, "jala": .6, "luz": 1.0,
         "min_area": .002, "pluma": 2.2,
         "tinta": "#b3221c", "sat_min": [.14, .30]}      # solo con "roto": color de salida y saturación mínima
_lut, _pista, _rotos = {}, {}, {}


def _curva(negro, blanco, gamma, s):
    k = (negro, blanco, gamma, s)
    if k not in _lut:
        x = np.clip((np.arange(256) / 255. - negro) / max(blanco - negro, .01), 0, 1) ** gamma
        y = x
        for _ in range(int(s)):
            y = y * y * (3 - 2 * y)
        y = y + (s - int(s)) * (y * y * (3 - 2 * y) - y)
        _lut[k] = (y * 255 + .5).astype(np.uint8)
    return _lut[k]


def _tinte(tono):
    k = ("t", tono)
    if k not in _lut:
        a, m, b = [np.array(c, np.float32) for c in TONOS[tono]]
        x = np.linspace(0, 1, 256, dtype=np.float32)[:, None]
        _lut[k] = np.where(x < .5, a + (m - a) * (x * 2), m + (b - m) * (x * 2 - 1)).astype(np.uint8).reshape(256, 1, 3)
    return _lut[k]


def _claves(kf, i, defecto):
    """Valor interpolado de [[cuadro, v...], ...] en el cuadro i."""
    if not kf:
        return defecto
    f = [k[0] for k in kf]
    return [float(np.interp(i, f, [k[j] for k in kf])) for j in range(1, len(kf[0]))]


def _tiempo(s, i, fps):
    """Segundo de la fuente en el cuadro i: "in" + integral de la velocidad ("vel": [[cuadro, x], ...], 0 = congelado)."""
    t = float(s.get("in", 0))
    vel = s.get("vel")
    if not vel:
        return t + i * float(s.get("speed", 1)) / fps
    f, v = [k[0] for k in vel], [k[1] for k in vel]
    return t + float(np.sum(np.interp(np.arange(i) + .5, f, v))) / fps


def _llave(bgr, c):
    """Máscara uint8 del color elegido (a la resolución de bgr)."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV_FULL)
    x = np.arange(256, dtype=np.float32)
    d = np.abs((x * 360 / 256 - c["h"] + 180) % 360 - 180)
    lh = np.clip((c["ancho"] + c["suave"] - d) / c["suave"], 0, 1)
    ls = np.clip((x / 255 - c["sat"][0]) / max(c["sat"][1] - c["sat"][0], .01), 0, 1)
    lv = np.clip((x / 255 - c["val"][0]) / max(c["val"][1] - c["val"][0], .01), 0, 1)
    h, s, v = cv2.split(hsv)
    m = cv2.multiply(cv2.LUT(h, (lh * 255).astype(np.uint8)), cv2.LUT(s, (ls * 255).astype(np.uint8)), scale=1 / 255)
    return cv2.multiply(m, cv2.LUT(v, (lv * 255).astype(np.uint8)), scale=1 / 255)


def _limpia(m, min_area):
    """Quita manchas sueltas (labios, pómulos, reflejos) y cierra huecos de brillo dentro del objeto."""
    h, w = m.shape
    k = max(3, int(w * .022) | 1)
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    duro = cv2.morphologyEx((m > 90).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    duro = cv2.morphologyEx(duro, cv2.MORPH_CLOSE, el)
    n, lab, st, _ = cv2.connectedComponentsWithStats(duro, 8)
    ok = np.zeros(n, np.uint8)
    ok[1:] = (st[1:, cv2.CC_STAT_AREA] >= min_area * w * h) * 255
    keep = cv2.dilate(ok[lab], el)
    lleno = cv2.morphologyEx(m, cv2.MORPH_CLOSE, el)
    return cv2.min(lleno, keep)


def _zonas(R, s, i, c):
    """Círculos (x, y, r) en fracción de la fuente para el cuadro i. Con "sigue" cada centro camina hacia el centro del color
    que encuentra cerca; la pista se calcula desde el primer cuadro del plano, así un --still da lo mismo que el video."""
    Z = c.get("zonas")
    if not Z:
        return None
    if not c.get("sigue", True):
        return [_claves(z["claves"], i, None) if isinstance(z, dict) else z for z in Z]
    key = (s["src"], s.get("in", 0), repr(s.get("vel")), repr(c))
    P = _pista.setdefault(key, [])
    while len(P) <= i:
        f = R.source(s["src"]).frame(_tiempo(s, len(P), R.fps))
        sm = cv2.resize(f, (320, int(round(320 * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_AREA)
        m = _llave(sm, c).astype(np.float32)
        h, w = m.shape
        yy, xx = np.mgrid[0:h, 0:w]
        ant = P[-1] if P else Z
        nuevo = []
        for x, y, r in ant:
            w_ = m * (((xx - x * w) ** 2 + (yy - y * h) ** 2) < (r * w * 1.25) ** 2)
            tot = w_.sum()
            if tot > 255 * 12:
                x = .35 * x + .65 * float((w_ * xx).sum() / tot) / w
                y = .35 * y + .65 * float((w_ * yy).sum() / tot) / h
            nuevo.append([x, y, r])
        P.append(nuevo)
    return P[i]


def _roto(R, s, t, c):
    """Máscara del objeto dibujada a mano: "roto" = [[segundo, polígono, ...], ...] con puntos en fracción de la fuente.
    Los polígonos se interpolan por segundo de la fuente (mismo número de puntos en cada clave) y GrabCut pega la orilla
    al objeto. Devuelve uint8 a 640 px de ancho."""
    clave = (s["src"], int(t * 30 + .5), repr(c["roto"]))
    if clave not in _rotos:
        f = R.source(s["src"]).frame(t)
        w, h = 640, int(round(640 * f.shape[0] / f.shape[1]))
        sm = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
        K = c["roto"]
        ts = [k[0] for k in K]
        polis = []
        for j in range(1, len(K[0])):
            P = np.array([k[j] for k in K], np.float32)                     # claves x puntos x 2
            q = np.array([[np.interp(t, ts, P[:, n, e]) for e in (0, 1)] for n in range(P.shape[1])])
            polis.append(np.round(q * [w, h]).astype(np.int32))
        tot = np.zeros((h, w), np.uint8)
        for q in polis:                                                     # un GrabCut por objeto
            poli = np.zeros((h, w), np.uint8)
            cv2.fillPoly(poli, [q], 255)
            ancho = cv2.dilate(poli, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
            x, y, bw, bh = cv2.boundingRect(ancho)
            x0, y0, x1, y1 = max(0, x - 12), max(0, y - 12), min(w, x + bw + 12), min(h, y + bh + 12)
            if x1 - x0 < 20 or y1 - y0 < 20:
                continue
            P, A, roi = poli[y0:y1, x0:x1], ancho[y0:y1, x0:x1], sm[y0:y1, x0:x1]
            g = np.full(P.shape, cv2.GC_BGD, np.uint8)
            g[A > 0] = cv2.GC_PR_BGD
            g[P > 0] = cv2.GC_PR_FGD
            g[cv2.erode(P, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0] = cv2.GC_FGD
            cv2.setRNGSeed(7)
            cv2.grabCut(roi, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
            fg = np.where((g == cv2.GC_FGD) | (g == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
            fg = cv2.min(fg, cv2.dilate(P, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))))
            fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
            tot[y0:y1, x0:x1] = cv2.max(tot[y0:y1, x0:x1], fg)
        _rotos[clave] = tot
    return _rotos[clave]


def _rampa(tinta):
    """Tabla 256x3 de negro a la tinta (en la luz media, 0.62) y a su brillo: el objeto queda de un color hondo y parejo."""
    k = ("r", tinta)
    if k not in _lut:
        c = np.array([int(tinta.lstrip("#")[j:j + 2], 16) for j in (4, 2, 0)], np.float32)
        x = [0, .28, .62, .86, 1.0]
        P = np.array([c * 0, c * .42, c, np.minimum(c * 1.18 + [14, 20, 22], 255), c * .35 + [150, 165, 180]], np.float32)
        u = np.arange(256) / 255.
        _lut[k] = np.stack([np.interp(u, x, P[:, j]) for j in range(3)], 1).astype(np.uint8).reshape(256, 1, 3)
    return _lut[k]


def _matriz(sw, sh, W, H, z, fx, fy, dx=0, dy=0):
    k = max(W / sw, H / sh) * z
    cx = min(max(fx * sw, W / 2 / k), sw - W / 2 / k)
    cy = min(max(fy * sh, H / 2 / k), sh - H / 2 / k)
    return np.float32([[k, 0, W / 2 - k * cx + dx], [0, k, H / 2 - k * cy + dy]])


def revelar(R, s, i, t):
    """Un cuadro ya revelado (encuadre + monocromo + fondo + color) en el segundo t de la fuente."""
    W, H = R.W, R.H
    dur = s["dur"]
    src = R.source(s["src"]).frame(t)
    sh, sw = src.shape[:2]
    p = i / max(dur - 1, 1)
    z0, z1 = s.get("zoom", [1.0, 1.06])
    fx, fy = _claves(s.get("foco_claves"), i, s.get("foco", [.5, .5]))
    dx = dy = 0.0
    if s.get("sacude"):                                             # golpe de cámara que se apaga en ~6 cuadros
        a = s["sacude"] * min(W, H) / 1080 * max(0, 1 - i / 6.0)
        dx, dy = a * np.sin(i * 2.9), a * np.cos(i * 4.1)
    M = _matriz(sw, sh, W, H, z0 + (z1 - z0) * p, fx, fy, dx, dy)
    f = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    negro, blanco, gamma, curva = s.get("niveles", [.05, .82, 1.0, 1.0])
    pesos = np.float32([s.get("pesos", [.12, .40, .48])])          # B, G, R: filtro rojo, piel clara y turquesa hondo
    g = cv2.transform(f, pesos)
    y = cv2.LUT(g, _curva(negro, blanco, gamma, curva))
    mate = None
    if s.get("mate") and s.get("fondo"):
        m = R.source(s["mate"]).frame(t)
        mh, mw = m.shape[:2]
        k = np.float32([[sw / mw, 0, 0], [0, sh / mh, 0], [0, 0, 1]])
        mate = cv2.warpAffine(m[..., 0], (M @ k), (W, H), flags=cv2.INTER_LINEAR)
        mate = cv2.GaussianBlur(mate, (0, 0), max(1.0, 2.2 * min(W, H) / 1080))
        if s["fondo"] == "blanco":                                  # el fondo casi desaparece: queda un 10 % de su textura
            b = cv2.LUT(cv2.GaussianBlur(g, (0, 0), 3), np.clip(236 + np.arange(256) * .10, 0, 255).astype(np.uint8))
            y = PE.mezcla(cv2.merge([b, b, b]), cv2.merge([y, y, y]), mate)[..., 0]
        else:
            b = cv2.LUT(y, np.clip(np.arange(256) * .12, 0, 255).astype(np.uint8))
            y = PE.mezcla(cv2.merge([b, b, b]), cv2.merge([y, y, y]), mate)[..., 0]
    out = cv2.LUT(cv2.merge([y, y, y]), _tinte(s.get("tono", "sepia")))
    if s.get("color"):
        c = dict(CLAVE, **s["color"])
        a, b_ = c.get("de", 0), c.get("hasta", 10 ** 6)
        if a <= i < b_ and c.get("roto"):
            r = _roto(R, s, t, c)
            mh, mw = r.shape
            k = np.float32([[sw / mw, 0, 0], [0, sh / mh, 0], [0, 0, 1]])
            m = cv2.warpAffine(r, (M @ k), (W, H), flags=cv2.INTER_LINEAR)
            m = cv2.GaussianBlur(m, (0, 0), max(c["pluma"] * min(W, H) / 1080, .9 * (M @ k)[0, 0]))       # sin escalones al ampliar
            x0, y0, bw, bh = cv2.boundingRect((m > 2).astype(np.uint8))
            if bw and bh:
                roi = f[y0:y0 + bh, x0:x0 + bw]
                hh_, ss, vv = cv2.split(cv2.cvtColor(cv2.GaussianBlur(roi, (0, 0), 3.5 * min(W, H) / 1080), cv2.COLOR_BGR2HSV_FULL))   # sin grumos de croma
                x = np.arange(256, dtype=np.float32)
                d = np.abs((x * 360 / 256 - c["h"] + 180) % 360 - 180)
                lh = np.clip((18 - d) / 6, 0, 1)                    # tono: la piel (20-35 grados) queda fuera
                ls = np.clip((x / 255 - c["sat_min"][0]) / (c["sat_min"][1] - c["sat_min"][0]), 0, 1)   # saturación mínima
                puerta = cv2.multiply(cv2.LUT(hh_, (lh * 255).astype(np.uint8)), cv2.LUT(ss, (ls * 255).astype(np.uint8)), scale=1 / 255)
                puerta = cv2.morphologyEx(puerta, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(min(W, H) * .012) | 1,) * 2))
                mm = m[y0:y0 + bh, x0:x0 + bw]
                k = int(min(W, H) * .035) | 1                      # adentro del objeto las sombras (luz fría) también son rojas
                centro = cv2.erode(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
                sombra = cv2.LUT(vv, np.clip((.74 - x / 255) / .16 * 255, 0, 255).astype(np.uint8))
                brillo = cv2.LUT(ss, np.clip((x / 255 - .05) / .05 * 255, 0, 255).astype(np.uint8))         # reflejo teñido, no letra blanca
                ajeno = cv2.max(cv2.LUT(hh_, (((d < 15) | (d > 55)) * 255).astype(np.uint8)),                  # ni piel
                                cv2.LUT(vv, ((x < 110) * 255).astype(np.uint8)))
                dentro = cv2.multiply(cv2.multiply(centro, cv2.max(sombra, brillo), scale=1 / 255), ajeno, scale=1 / 255)
                puerta = cv2.GaussianBlur(cv2.max(puerta, dentro), (0, 0), 3.0 * min(W, H) / 1080)
                mm = cv2.multiply(mm, puerta, scale=1 / 255)
                gris = np.clip(cv2.transform(roi, np.float32([[.10, .25, .65]])) * 1.22, 0, 255).astype(np.uint8)   # conserva el volumen
                col = cv2.LUT(cv2.merge([gris, gris, gris]), _rampa(c["tinta"]))
                out[y0:y0 + bh, x0:x0 + bw] = PE.mezcla(out[y0:y0 + bh, x0:x0 + bw], col, mm)
        elif a <= i < b_:
            hw, hh = W // 2, H // 2
            sm = cv2.resize(f, (hw, hh), interpolation=cv2.INTER_AREA)
            m = _limpia(_llave(sm, c), c["min_area"])
            Z = _zonas(R, s, i, c)
            if Z:
                zm = np.zeros_like(m)
                for x, yy_, r in Z:
                    px = M @ np.float32([x * sw, yy_ * sh, 1])
                    cv2.circle(zm, (int(px[0] / 2), int(px[1] / 2)), int(r * sw * M[0, 0] / 2), 255, -1)
                zm = cv2.GaussianBlur(zm, (0, 0), max(2, hw * .015))
                m = cv2.multiply(m, zm, scale=1 / 255)
            for x, yy_, r, *desde in c.get("sin", []):              # zonas que nunca se colorean (labios, un letrero)
                if i >= (desde[0] if desde else 0):
                    px = M @ np.float32([x * sw, yy_ * sh, 1])
                    cv2.circle(m, (int(px[0] / 2), int(px[1] / 2)), int(r * sw * M[0, 0] / 2), 0, -1)
            m = cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), c["pluma"] * min(W, H) / 1080)
            x0, y0, bw, bh = cv2.boundingRect((m > 2).astype(np.uint8))
            if bw and bh:                                           # solo se pinta la caja del objeto
                roi = f[y0:y0 + bh, x0:x0 + bw]
                hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV_FULL)
                x = np.arange(256, dtype=np.float32)
                deg = (x * 360 / 256 - c["h"] + 180) % 360 - 180
                lh = (((c["h"] + deg * (1 - c["jala"])) % 360) * 256 / 360).astype(np.uint8)
                ls = np.clip(x * c["viva"], 0, 255).astype(np.uint8)
                lv = _curva(.02, .92 / c["luz"], 1.0, .5)
                hh_, ss, vv = cv2.split(hsv)
                col = cv2.cvtColor(cv2.merge([cv2.LUT(hh_, lh), cv2.LUT(ss, ls), cv2.LUT(vv, lv)]), cv2.COLOR_HSV2BGR_FULL)
                out[y0:y0 + bh, x0:x0 + bw] = PE.mezcla(out[y0:y0 + bh, x0:x0 + bw], col, m[y0:y0 + bh, x0:x0 + bw])
    return out


def mo_toma(R, s, i, k):
    t = _tiempo(s, i, R.fps)
    E = s.get("estela")
    if E:                                                           # exposición múltiple: se quedan las figuras anteriores
        prev = [revelar(R, s, i, max(t - n * E.get("paso", .16), 0)) for n in range(E.get("n", 2), 0, -1)]
    f = revelar(R, s, i, t)
    if E:
        a = E.get("alfa", .55)
        for p in prev:
            f = cv2.addWeighted(f, 1 - a, cv2.min(f, p), a, 0)
    n = s.get("estira", 0)                                          # los últimos n cuadros: la imagen se arrastra de lado
    if n and i >= s["dur"] - n:
        q = (i - (s["dur"] - n) + 1) / n
        x0 = int(R.W * (1 - .62 * PE.EASE["out"](q)))
        f[:, x0:] = f[:, x0:x0 + 1]
    return f


def mo_latigo(A, B, i, n, p, seed):
    """Látigo de cámara: A sale y B entra por el mismo lado con arrastre; "dir" 1 (hacia la izquierda) o -1, "eje" x|y."""
    H, W = B.shape[:2]
    eje = p.get("eje", "x")
    L = W if eje == "x" else H
    q = (i + 1) / (n + 1)
    e = q * q * (3 - 2 * q)
    off = int(e * L)
    ax = 1 if eje == "x" else 0
    a, b = (A, B) if p.get("dir", 1) > 0 else (B, A)
    if p.get("dir", 1) < 0:
        off = L - off
    tira = np.concatenate([a, b], axis=ax)
    f = tira[:, off:off + W] if eje == "x" else tira[off:off + H]
    k = max(3, int(L * .22 * 4 * q * (1 - q)) | 1)
    return cv2.blur(np.ascontiguousarray(f), (k, 1) if eje == "x" else (1, k))


def mo_frase(frame, g, lf, W, H, seed, R):
    """Frase chica y quieta (serif). "size" es fracción del lado corto, "tinta" el color y "\\n" parte renglones. Sin caja ni velo: va donde la toma está vacía."""
    fuente = "fonts/%s.ttf" % g.get("fuente", "InstrumentSerif-Regular")
    px = max(8, int(g.get("size", .052) * min(W, H)))
    col = g.get("tinta", "#f6efe4")
    claro = sum(int(col.lstrip("#")[j:j + 2], 16) for j in (0, 2, 4)) < 384      # tinta oscura sobre fondo quemado
    som = 0.0 if claro else g.get("sombra", .22)                # tinta oscura sin nada detrás; clara con sombra de letra
    hacer = lambda t, p: PE.text_rgba(t, p, fuente, col, g.get("tracking", .01), som)
    L = g["t"].split("\n")
    T = [hacer(t, px) for t in L]
    maxw, ancho = int(W * .86), max(q.shape[1] for q in T)
    if ancho > maxw:
        px = int(px * maxw / ancho)
        T = [hacer(t, px) for t in L]
    cx, cy = g.get("x", .5) * W, g.get("y", .8) * H
    a = min(1.0, (lf + 1) / max(g.get("entra", 4), 1))
    for k, q in enumerate(T):
        PE.blit(frame, q, cx, cy + (k - (len(T) - 1) / 2) * px, alpha=a)


SHOTS = {"mo_toma": mo_toma}
GFX = {"mo_frase": mo_frase}
TRANS = {"mo_latigo": mo_latigo}
POST = {}
