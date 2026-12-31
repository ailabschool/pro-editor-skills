"""tp_ · tinta, partículas y tipografía, con tomas filmadas (referencia: reel DdwyJtRKnIk; 18 fps, blanco y negro + un rojo).

Escenas (SHOTS):
  tp_enjambre     toma a contraluz en blanco y negro de grano duro (o a color) + bandada que sale de la figura + trazo + texto detrás
  tp_tinta        el plano anterior se vuelve arena; brochazos con cerdas dibujan (un sombrero, un pelo) y la tinta revela un rostro
  tp_disolucion   una cara se derrite dentro de una silueta llena de nubes; texto que ondula y se asienta
  tp_collage      bloque editorial sobre blanco: palabra en negrita, letra de mano, serif y tomas chicas vivas, por golpes
  tp_papel        hojas arrugadas con intentos de dibujo, sobre negro o blanco, y la palabra en rejilla roja
  tp_tiza         un trazo de tiza que se dibuja solo; puede ser el contorno de una persona filmada
  tp_recorte      una forma roja recortada (haz de luz, cruz, ventana) que tiembla detrás de la persona + serif a los lados
  tp_texto_curvo  frase serif enorme con una tira de tus propios planos: entra recta, se dobla, cierra en anillo, gira y se hace polvo
Gráficos (GFX): tp_tiza, tp_maquina.   Transición (TRANS): tp_liquido.

Medidas. Las posiciones son fracción del cuadro REAL (x del ancho, y del alto) en cualquier formato; los tamaños de letra, grosores
y grano se miden sobre el lado corto. Cada formato se compone aparte en el EDL: aquí no se recorta un 16:9 para hacer un 9:16.

Tomas. Donde se pide una toma se escribe {"src", "in", "speed", "enc"}. El encuadre `enc` dice a qué ancho queda la toma completa y
dónde cae un punto suyo: {"w": 0.86, "ax": 0.70, "ay": 1.0, "x": 0.60, "y": 1.0} = «mide 0.86 del ancho del cuadro y su punto
(0.70, 1.0) cae en (0.60, 1.0)». Lo que sobra se rellena en espejo. Las rutas son relativas al EDL.
"""
import os, math
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador

ROJO = "#ae1935"           # carmesí medido en la tiza; trazo fino sobre la foto: #873e4f; recorte: #c36c60; palabra: #f80007
BLANCO = "#fdf9fc"         # el blanco del original: apenas rosado
_c = {}                    # caché de lo que no cambia entre cuadros

def _guarda(key, fn, tope=140):
    """Caché con tope: lo caro se calcula una vez."""
    if key not in _c:
        if len(_c) > tope:
            for k in list(_c)[:30]:
                _c.pop(k, None)
        _c[key] = fn()
    return _c[key]

# ----------------------------------------------------------------------------- letra
_F = {  # nombre corto: (archivo en kit/fonts, ejes si la fuente es variable)
    "sans": ("fa/Arimo-var.ttf", [400]), "sans_m": ("fa/Arimo-var.ttf", [560]), "sans_b": ("fa/Arimo-var.ttf", [700]),
    "serif": ("fa/EBGaramond-var.ttf", [440]), "serif_g": ("fa/EBGaramond-var.ttf", [520]), "serif_i": ("tp/EBGaramond-Italic-var.ttf", [440]),
    "pluma": ("jw/LaBelleAurore.ttf", None), "mano": ("jw/ReenieBeanie.ttf", None)}

def _fuente(nombre, px):
    from PIL import ImageFont
    px = max(4, int(round(px)))
    def hacer():
        arch, ejes = _F.get(nombre, (nombre, None))
        if not str(arch).lower().endswith((".ttf", ".otf")):
            return PE.font(arch, px)                             # un peso de Montserrat ("ExtraBold") o "Inter-Medium"
        p = arch if os.path.isabs(arch) else os.path.join(PE.FONTS, arch)
        if not os.path.exists(p):
            raise SystemExit(f"tp_: falta la fuente {p}; viene en el repo (kit/fonts). No se cambia por otra.")
        f = ImageFont.truetype(p, px)
        if ejes:
            f.set_variation_by_axes(ejes)
        return f
    return _guarda(("f", nombre, px), hacer)

def _renglon(texto, nombre, px, tracking=0.0):
    """Máscara uint8 de un renglón con pares ajustados. Devuelve (máscara, xs de cada letra + final, línea base, margen)."""
    def hacer():
        from PIL import Image, ImageDraw
        f = _fuente(nombre, px)
        xs, x = [], 0.0
        for j, ch in enumerate(texto):
            xs.append(x)
            par = f.getlength(ch + texto[j + 1]) - f.getlength(texto[j + 1]) if j + 1 < len(texto) else f.getlength(ch)
            x += par + tracking * px
        xs.append(x - tracking * px)
        asc, desc = f.getmetrics()
        m = int(px * .35) + 2
        im = Image.new("L", (int(xs[-1]) + 2 * m, asc + desc + 2 * m), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(texto, xs):
            d.text((m + cx, m), ch, font=f, fill=255)
        return np.asarray(im), xs, m + asc, m
    return _guarda(("r", texto, nombre, int(round(px)), tracking), hacer)

def _pega_mascara(f, m, x, y, color, alpha=1.0, rot=0.0, pers=None, multiplica=False, tapa=None):
    """Pinta una máscara (uint8) con su esquina superior izquierda en (x, y) px. rot en grados sobre su centro; `tapa`: máscara del
    cuadro completo que la oculta (la persona que va adelante)."""
    H, W = f.shape[:2]
    h, w = m.shape[:2]
    if rot or pers:
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        cx, cy = x + w / 2.0, y + h / 2.0
        q = []
        for (u, v) in ((-w / 2.0, -h / 2.0), (w / 2.0, -h / 2.0), (w / 2.0, h / 2.0), (-w / 2.0, h / 2.0)):
            k = 1 + (pers or 0) * u / w                          # perspectiva simple: un lado más cerca que el otro
            u2, v2 = u * k, v * k
            q.append((cx + c * u2 - s * v2, cy + s * u2 + c * v2))
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q))
        x0, y0 = int(max(min(p[0] for p in q), 0)), int(max(min(p[1] for p in q), 0))
        x1, y1 = int(min(max(p[0] for p in q) + 1, W)), int(min(max(p[1] for p in q) + 1, H))
        if x1 <= x0 or y1 <= y0:
            return
        T = np.float64([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]])
        a = cv2.warpPerspective(m, T @ M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    else:
        xi, yi = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(xi, 0), max(yi, 0), min(xi + w, W), min(yi + h, H)
        if x1 <= x0 or y1 <= y0:
            return
        a = m[y0 - yi:y1 - yi, x0 - xi:x1 - xi]
    if tapa is not None:
        a = cv2.multiply(a, cv2.bitwise_not(tapa[y0:y1, x0:x1]), scale=1 / 255)
    if alpha < 1:
        a = cv2.convertScaleAbs(a, alpha=max(alpha, 0))
    roi = f[y0:y1, x0:x1]
    a3 = cv2.merge([a, a, a])
    col = np.empty_like(roi)
    col[:] = PE.hex2bgr(color) if isinstance(color, str) else color
    if multiplica:
        col = cv2.multiply(roi, col, scale=1 / 255)
    f[y0:y1, x0:x1] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(a3), scale=1 / 255), cv2.multiply(col, a3, scale=1 / 255))

def _escribe(f, t, i, W, H, tapa=None, borra=None):
    """Renglones a máquina. t: text (con | para saltar), x, y (centro vertical del bloque), size (cuerpo sobre el lado corto), font, color,
    start, cps, cursor, alpha, blur, ancla (l, c, r), rot, pers, inter, multiplica, max_w (si el renglón no cabe, se reduce)."""
    li = i - t.get("start", 0)
    if li < 0 or (t.get("dur") and li >= t["dur"]):
        return
    U = min(W, H)
    px, fn, tr = t.get("size", .045) * U, t.get("font", "sans"), t.get("tracking", -.012)
    ren = t["text"].split("|")
    an = max(_renglon(r, fn, px, tr)[1][-1] for r in ren)
    lim = t.get("max_w", .9) * W
    if an > lim:
        px *= lim / an
    total, cps = sum(len(r) for r in ren), t.get("cps", 1.0)
    n = total if cps <= 0 else min(total, int(li * cps) + 1)
    alto = px * t.get("inter", 1.12)
    al = t.get("alpha", 1.0)
    if t.get("sale") and i >= t["sale"]:
        al *= max(0.0, 1 - (i - t["sale"] + 1) / float(t.get("sale_en", 5)))
    for j, r in enumerate(ren):
        if n <= 0:
            break
        s, falta = r[:n], n < len(r)
        n -= len(r)
        m, xs, base, mg = _renglon(r, fn, px, tr)
        if falta:
            m = m.copy()
            m[:, int(mg + xs[len(s)] - tr * px * .5):] = 0
        if t.get("cursor") and (falta or (n <= 0 and (li // 4) % 2 == 0 and j == len(ren) - 1)):
            m = m.copy()
            xc = int(mg + xs[len(s)] + px * .10)
            m[int(base - px * .74):int(base + px * .08), xc:xc + max(2, int(px * .05))] = 255
        if t.get("blur"):
            m = cv2.GaussianBlur(m, (0, 0), t["blur"] * U)
        x = t.get("x", .5) * W - mg
        x -= {"l": 0, "c": xs[-1] / 2, "r": xs[-1]}[t.get("ancla", "l")]
        y = t.get("y", .5) * H + (j - (len(ren) - 1) / 2.0) * alto - (base - px * .35)
        if t.get("rot"):                                          # los renglones giran juntos alrededor del bloque
            c, s_ = math.cos(math.radians(t["rot"])), math.sin(math.radians(t["rot"]))
            cx, cy = x + m.shape[1] / 2.0, y + m.shape[0] / 2.0
            ox, oy = t.get("x", .5) * W, t.get("y", .5) * H
            dx, dy = cx - ox, cy - oy
            x += c * dx - s_ * dy - dx
            y += s_ * dx + c * dy - dy
        _pega_mascara(f, m, x, y, t.get("color", "#0b090b"), al, t.get("rot", 0), t.get("pers"), t.get("multiplica"), tapa)

# ----------------------------------------------------------------------------- ruido y turbulencia
def _ruido(H, W, j, px=1, n=6):
    """Ruido blanco uint8 con grano de px pixeles (n variantes en caché)."""
    def hacer():
        rng = np.random.default_rng(11 + px)
        L = []
        for _ in range(n):
            a = rng.integers(0, 256, (H // px + 1, W // px + 1), dtype=np.uint8)
            if px > 1:
                a = cv2.resize(a, None, fx=px, fy=px, interpolation=cv2.INTER_LINEAR)
                a = cv2.convertScaleAbs(a.astype(np.float32), alpha=1.35, beta=-45) if False else a
            L.append(np.ascontiguousarray(a[:H, :W]))
        return L
    return _guarda(("rb", H, W, px, n), hacer)[j % n]

def _campo(H, W, celda, seed, oct=4, pers=.55, an=(1.0, 1.0)):
    """Ruido suave con octavas, float32 de media 0 y desviación ~0.45. celda = tamaño del rasgo mayor en px; an = estiramiento."""
    def hacer():
        rng = np.random.default_rng(PE.hash_estable(("campo", seed)))
        out, amp = np.zeros((H, W), np.float32), 1.0
        for o in range(oct):
            cx, cy = max(celda * an[0] / 2 ** o, 2.0), max(celda * an[1] / 2 ** o, 2.0)
            nh, nw = int(H / cy) + 4, int(W / cx) + 4
            g = rng.normal(0, 1, (nh, nw)).astype(np.float32)
            M = np.float32([[cx, 0, -cx * rng.uniform(.5, 1.5)], [0, cy, -cy * rng.uniform(.5, 1.5)]])
            out += amp * cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            amp *= pers
        return out * (.45 / max(float(out.std()), 1e-6))
    return _guarda(("campo", H, W, int(celda), seed, oct, pers, an), hacer)

def _vivo(H, W, t, celda, seed, oct=4, pers=.55, an=(1.0, 1.0)):
    """El mismo ruido, moviéndose despacio: mezcla de dos campos que nunca se detiene (t en radianes)."""
    a, b = _campo(H, W, celda, seed, oct, pers, an), _campo(H, W, celda, seed + 501, oct, pers, an)
    return cv2.addWeighted(a, math.cos(t), b, math.sin(t), 0)

def _rejilla(H, W):
    return _guarda(("xy", H, W), lambda: tuple(np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))))

def _mueve(img, dx, dy, borde=cv2.BORDER_REFLECT_101, val=0):
    """Lee cada pixel desde (x + dx, y + dy): la base de toda la turbulencia."""
    xx, yy = _rejilla(*img.shape[:2])
    return cv2.remap(img, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=borde, borderValue=val)

def _turbulencia(img, amp, t, seed, celda, oct=5, pers=.6, an=(1.0, 1.0), eje=(1.0, 1.0), borde=cv2.BORDER_REFLECT_101, val=0):
    """Desplazamiento turbulento (como el de After Effects): con octavas altas los filos se vuelven escamas y plumas."""
    a = np.max(amp) if isinstance(amp, np.ndarray) else amp
    if a < .4:
        return img
    H, W = img.shape[:2]
    return _mueve(img, _vivo(H, W, t, celda, seed, oct, pers, an) * (amp * eje[0]), _vivo(H, W, t + .7, celda, seed + 7, oct, pers, an) * (amp * eje[1]), borde, val)

def _suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def _alisa(p, sg):
    """Suaviza una lista de puntos o valores (N×k) a lo largo, con los extremos fijos."""
    p = np.float32(p).reshape(len(p), -1)
    m = int(sg * 3) + 1
    k = np.exp(-.5 * (np.arange(-m, m + 1) / float(sg)) ** 2)
    k /= k.sum()
    q = np.concatenate([2 * p[:1] - p[m:0:-1] if len(p) > m else np.repeat(p[:1], m, 0), p, 2 * p[-1:] - p[-2:-m - 2:-1] if len(p) > m + 1 else np.repeat(p[-1:], m, 0)])
    return np.stack([np.convolve(q[:, j], k, "valid") for j in range(p.shape[1])], 1).astype(np.float32)

def _kf(v, p):
    return v[0] + (v[1] - v[0]) * p if isinstance(v, (list, tuple)) else v

def _curva(pts):
    """Tabla de 256 valores que pasa por los puntos [(entrada, salida)…] en 0–255. Se usa en vez de convertScaleAbs, que devuelve el
    valor absoluto: con contraste alto volvía grises los negros."""
    x, y = zip(*pts)
    return np.clip(np.interp(np.arange(256), x, y), 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- tomas, encuadre y cámara
def _lee(R, v, i):
    f = R.source(v["src"]).frame(v.get("in", 0) + i / float(R.fps) * v.get("speed", 1.0))
    return cv2.flip(f, 1) if v.get("flip") else f

def _camara(cam, p, W, H, prof=1.0):
    """Matriz 3×3 de la cámara sobre el cuadro: s (empuje), x, y (fracción), rz (grados), px, py (pivote). prof 0–1: qué tanto le toca
    a esa capa (el cielo se mueve menos que la persona)."""
    q = PE.EASE[cam.get("ease", "linear")](p)
    z = 1 + (_kf(cam.get("s", 1.0), q) - 1) * prof
    a = math.radians(_kf(cam.get("rz", 0), q))
    cx, cy = cam.get("px", .5) * W, cam.get("py", .5) * H
    c, s = math.cos(a) * z, math.sin(a) * z
    tx, ty = _kf(cam.get("x", 0), q) * W * prof, _kf(cam.get("y", 0), q) * H * prof
    return np.float64([[c, -s, cx + tx - c * cx + s * cy], [s, c, cy + ty - s * cx - c * cy], [0, 0, 1]])

def _encuadre(enc, sw, sh, W, H):
    k = enc.get("w", 1.0) * W / float(sw)
    return np.float64([[k, 0, enc.get("x", .5) * W - enc.get("ax", .5) * sw * k], [0, k, enc.get("y", .5) * H - enc.get("ay", .5) * sh * k], [0, 0, 1]])

def _cubre(sw, sh, W, H, ax=.5, ay=.5, z=1.0):
    """Encuadre que llena el cuadro con la toma, centrado en su punto (ax, ay) y sin salirse."""
    w = max(1.0, (sw / float(sh)) / (W / float(H))) * z
    k = w * W / sw
    x = min(max(.5, 1 - (1 - ax) * w), ax * w)
    hh = sh * k / H
    y = min(max(.5, 1 - (1 - ay) * hh), ay * hh)
    return {"w": w, "ax": ax, "ay": ay, "x": x, "y": y}

def _toma(R, v, i, p, W, H, cam=None, borde=cv2.BORDER_REFLECT_101, val=0, inter=cv2.INTER_LINEAR):
    """Un cuadro de la toma ya encuadrado al tamaño del video."""
    im = _lee(R, v, i)
    sh, sw = im.shape[:2]
    e = v.get("enc")
    if e is None or "z" in e or "w" not in e:
        e = _cubre(sw, sh, W, H, *(((e or {}).get("ax", .5), (e or {}).get("ay", .5), (e or {}).get("z", 1.0))))
    M = _encuadre(e, sw, sh, W, H)
    if cam:
        M = _camara(cam, p, W, H) @ M
    k = math.hypot(M[0, 0], M[1, 0])
    if k < .62:                                                   # reducir mucho sin promediar da filos con dientes
        r = max(k * 1.15, .1)
        im = cv2.resize(im, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
        M = M @ np.diag([1 / r, 1 / r, 1])
    return cv2.warpAffine(im, M[:2], (W, H), flags=inter, borderMode=borde, borderValue=val)

def _gris(f):
    return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if f.ndim == 3 else f

def _bgr(g):
    return cv2.merge([g, g, g])

def _papel(v, papel=BLANCO):
    """Un gris 0–255 sobre el blanco del papel (negro = tinta)."""
    lut = _guarda(("lutp", papel), lambda: np.stack([np.arange(256) * c / 255.0 for c in PE.hex2bgr(papel)], -1).astype(np.uint8).reshape(256, 1, 3))
    return cv2.LUT(_bgr(v), lut)

# ----------------------------------------------------------------------------- 1 · la bandada y la figura
def _bandada(e, dur, W, H):
    """Simula la bandada una sola vez: nace en la figura, se desordena y acaba en anillos que giran. Devuelve (x, y, vx, vy, viva) por cuadro.
    e: n, emisor [x, y] o [[x0, y0], [x1, y1]], boca (radio de salida), centro [[x0, y0], [x1, y1]], r (fracción del lado corto), cierra,
    giro (rad/cuadro), viento, desorden, previo (cuadros simulados antes del primero), seed."""
    key = ("band", PE.hash_estable(sorted((k, str(v)) for k, v in e.items())), dur, W, H)
    def hacer():
        n, pre, U = e.get("n", 2200), e.get("previo", 46), float(min(W, H))
        rng = np.random.default_rng(e.get("seed", 3))
        nace = rng.uniform(-pre, dur * e.get("hasta", .7), n)
        nace[: int(n * .55)] = rng.uniform(-pre, -pre * .35, int(n * .55))
        anillo = rng.choice(4, n, p=[.30, .36, .20, .14])                 # aro de adentro, aro grande, corona suelta y rezagados
        banda = np.float64([.50, .92, 1.25, 1.75])[anillo] * (1 + rng.normal(0, 1, n) * np.float64([.13, .11, .20, .32])[anillo]).clip(.3, 1.8)
        fase, paso_ = rng.uniform(0, 2 * math.pi, n), rng.uniform(.03, .09, n)
        ce, em = np.float64(e.get("centro", [[.42, .32], [.34, .36]])), np.float64(e.get("emisor", [.6, .4]))
        if ce.ndim == 1: ce = np.stack([ce, ce])
        if em.ndim == 1: em = np.stack([em, em])
        boca = e.get("boca", .05) * U
        ang = rng.uniform(0, 2 * math.pi, n)
        sal = np.stack([np.cos(ang), np.sin(ang) * .6], 1) * (boca * np.sqrt(rng.uniform(0, 1, n)))[:, None]
        P, V = np.zeros((n, 2)), rng.normal(0, .004 * U, (n, 2))
        fz = 256
        cu = np.random.default_rng(77).normal(0, 1, (fz, fz)).astype(np.float32)
        cu = cv2.GaussianBlur(np.tile(cu, (3, 3)), (0, 0), 7)[fz:2 * fz, fz:2 * fz]
        cu /= cu.std()
        gx, gy = np.gradient(cu)[1] * 9, np.gradient(cu)[0] * 9
        w, des, R0 = e.get("giro", .085), e.get("desorden", 1.0), e.get("r", .33) * U
        vi = np.float64(e.get("viento", [-.0006, -.0002])) * U
        out = []
        for g in range(-pre, dur):
            q = _suave((g + pre) / float(dur + pre))
            pt = min(max(g / float(max(dur - 1, 1)), 0), 1)
            C = (ce[0] * (1 - pt) + ce[1] * pt) * [W, H]
            E = (em[0] * (1 - pt) + em[1] * pt) * [W, H]
            nue = (nace <= g) & (nace > g - 1)
            P[nue] = E + sal[nue]
            viva = nace <= g
            d = P - C
            r = np.hypot(d[:, 0], d[:, 1] * 1.18) + 1e-6
            Rb = R0 * (1 - e.get("cierra", .3) * pt) * banda * (1 + .16 * np.sin(fase + g * paso_))      # nadie se queda en su carril
            tan = np.stack([d[:, 1], -d[:, 0]], 1) / r[:, None]
            quiere = tan * (w * np.minimum(r, Rb * 1.4) * (1.15 / np.sqrt(np.maximum(banda, .3))))[:, None]
            quiere += d / r[:, None] * ((Rb - r) * (.012 + .07 * q))[:, None]
            ix, iy = ((P[:, 0] / U * 90 + g * .35).astype(int)) % fz, ((P[:, 1] / U * 90 - g * .2).astype(int)) % fz
            quiere += np.stack([gy[iy, ix], -gx[iy, ix]], 1) * (des * U * .0085 * (1.25 - .8 * q)) + vi
            V += (quiere - V) * .2
            P[viva] += V[viva]
            if g >= 0:
                out.append((P[:, 0].astype(np.float32).copy(), P[:, 1].astype(np.float32).copy(), V[:, 0].astype(np.float32).copy(), V[:, 1].astype(np.float32).copy(), viva.copy()))
        return out
    return _guarda(key, hacer)

_AVE = [np.float32(p) for p in (                                  # manchitas de 6–8 lados: de lejos, aves; de cerca, tinta
    [[-1, .1], [-.35, -.42], [.15, -.2], [.95, -.35], [.5, .1], [.1, .5], [-.4, .28]],
    [[-1, -.2], [-.2, -.35], [.35, -.55], [1, 0], [.3, .25], [-.25, .45]],
    [[-.9, .25], [-.45, -.3], [.1, -.05], [.6, -.5], [1, -.1], [.35, .35], [-.2, .3]],
    [[-1, 0], [-.3, -.5], [.5, -.35], [1, .15], [.2, .42], [-.5, .4]])]

def _dibuja_bandada(f, e, i, dur, W, H, tapa=None, contorno=0.0, corre=None):
    """Pinta la bandada. contorno > 0: solo los bordes (cuando el plano se deshace); corre: (dx, dy) extra por ave."""
    B = _bandada(e, dur, W, H)
    x, y, vx, vy, viva = B[min(max(i, 0), len(B) - 1)]
    key = ("bandt", len(x), e.get("seed", 3))
    def rasgos():
        rng = np.random.default_rng(e.get("seed", 3) + 40)
        return rng.lognormal(-.12, .52, len(x)).clip(.28, 2.6), rng.integers(0, 4, len(x)), rng.uniform(-.55, .55, len(x)), rng.uniform(.9, 1.6, len(x))
    tam, forma, gira, ancho = _guarda(key, rasgos)
    U = min(W, H)
    esc = e.get("tam", .0062) * U
    col = PE.hex2bgr(e.get("color", "#070507"))
    ang = np.arctan2(vy, vx) + gira
    ca, sa = np.cos(ang), np.sin(ang)
    if corre is not None:
        x, y = x + corre[0], y + corre[1]
    sel = np.nonzero(viva & (x > -20) & (x < W + 20) & (y > -20) & (y < H + 20))[0]
    if e.get("despeja"):                                            # hueco para leer: [x0, y0, x1, y1, desde]; las aves salen de ahí en 8 cuadros
        x0, y0, x1, y1, de = e["despeja"]
        den = (x[sel] > x0 * W) & (x[sel] < x1 * W) & (y[sel] > y0 * H) & (y[sel] < y1 * H)
        sel = sel[~(den & ((sel * 40503 % 1000) < 1000 * min(max((i - de + 6) / 8.0, 0), 1)))]
    if contorno and contorno < 1:
        sel = sel[(sel * 2654435761 % 1000) < 1000 * contorno]
    for j in sel:
        L = _AVE[(forma[j] + (i + j) // 3) % 4]
        a, b = L[:, 0] * esc * tam[j] * ancho[j], L[:, 1] * esc * tam[j] * .88
        q = np.stack([x[j] + a * ca[j] - b * sa[j], y[j] + a * sa[j] + b * ca[j]], 1)
        q = np.round(q * 8).astype(np.int32)
        if contorno:
            cv2.polylines(f, [q], True, col, 1, cv2.LINE_AA, 3)
        else:
            cv2.fillPoly(f, [q], col, cv2.LINE_AA, 3)

def _lazo(t, i, C, U):
    """Puntos en px del trazo fino: una reata que da la vuelta a la bandada. t: pts (en radios, alrededor del centro), r, start, frames."""
    pts = np.float64(t.get("pts", [[.86, -.62], [.62, -1.02], [.1, -1.08], [-.5, -.72], [-.82, .05], [-.92, .85], [-.72, 1.5], [-.25, 1.78], [.25, 1.62], [.58, 1.12], [.55, .55]]))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    q = np.linspace(0, d[-1], 260)
    p = np.stack([np.interp(q, d, pts[:, 0]), np.interp(q, d, pts[:, 1])], 1).astype(np.float32)
    return _alisa(p, 13) * t.get("r", .2) * U + C

def _trazo(f, t, i, C, W, H):
    """Trazo fino que se dibuja solo y, al final, se arruga y gotea."""
    li = i - t.get("start", 8)
    if li < 0:
        return
    U = min(W, H)
    p = _lazo(t, i, np.float64(C), U)
    n = max(3, int(len(p) * min(1.0, (li + 1) / float(t.get("frames", 26)))))
    p = p[:n]
    m = np.zeros((H, W), np.uint8)
    g = t.get("grosor", .0085) * U
    td = t.get("tiembla", 10 ** 6)
    rng = np.random.default_rng(5)
    if i >= td:
        k = (i - td + 1)
        r2 = np.random.default_rng(90 + i // 2)
        r1 = np.random.default_rng(91)
        a, b = _alisa(r1.normal(0, 1, (260, 2)), 5)[:n] * 3.2, _alisa(r2.normal(0, 1, (260, 2)), 2)[:n] * 1.6
        p = p + (a * 1.2 + b * .5) * (.0052 * U * k)
        g = max(1.2, g * (1 - .13 * k))
        for j in rng.integers(0, n, 5 + 2 * k):                    # gotas donde la tinta se junta
            cv2.circle(m, tuple(int(v) for v in p[j]), int(g * rng.uniform(.7, 1.9)), 255, -1, cv2.LINE_AA)
    q = np.round(p * 8).astype(np.int32)
    ro, ne = np.float64(PE.hex2bgr(t.get("color", "#8a3346"))), np.float64(PE.hex2bgr(t.get("sombra", "#1d0c12")))
    capa = np.zeros((H, W, 3), np.uint8)
    capa[:] = [int(v) for v in ro]
    vet = _alisa(np.random.default_rng(12).normal(0, 1, 300), 16)[:, 0] * 3.2            # donde carga la tinta se va a negro
    for j in range(0, n - 1, 3):
        th = g * (.8 + .28 * math.sin(j * .045 + 1.3)) * min(1, (j + 4) / 14.0)
        cv2.polylines(m, [q[j:j + 5]], False, 255, max(1, int(round(th))), cv2.LINE_AA, 3)
        u = min(max(.5 + vet[j], 0), .92)
        cv2.polylines(capa, [q[j:j + 5]], False, [int(v) for v in ro * (1 - u) + ne * u], max(2, int(round(th * 2.4))), cv2.LINE_8, 3)
    sg = max(.6, .0009 * U)
    a3 = _bgr(cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), sg), alpha=t.get("alpha", .93)))
    f[:] = cv2.add(cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255), cv2.multiply(cv2.GaussianBlur(capa, (0, 0), sg * 1.6), a3, scale=1 / 255))

def _cielo(R, s, W, H):
    """Cielo solo, más grande que el cuadro: se toma del momento en que la persona ya salió, se borran los árboles y se extiende en espejo."""
    pl, bn = s["placa"], s.get("modo", "bn") == "bn"
    key = ("cielo", pl["src"], pl.get("in", 0), bn, str(s.get("tono_cielo")), str(s.get("borra_placa")))
    def hacer():
        f = R.source(pl["src"]).frame(pl.get("in", 0))
        k = 1280.0 / f.shape[1]
        f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        h, w = f.shape[:2]
        g = _gris(f)
        osc = cv2.dilate((g < s.get("clave", [70, 128])[1] + 14).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
        for (x0, y0, x1, y1) in s.get("borra_placa", []):
            osc[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
        ch_, cw_ = h // 8, w // 8                                    # el relleno se calcula a 1/8: de cerca a lejos
        mo = cv2.resize(1 - osc.astype(np.float32), (cw_, ch_), interpolation=cv2.INTER_AREA)
        fo = cv2.resize(f.astype(np.float32) * (1 - osc.astype(np.float32))[..., None], (cw_, ch_), interpolation=cv2.INTER_AREA)
        lleno, falta = np.full((ch_, cw_, 3), 235, np.float32), np.ones((ch_, cw_), bool)
        for sg in (1.5, 5, 15, 40):
            num, den = cv2.GaussianBlur(fo, (0, 0), sg), cv2.GaussianBlur(mo, (0, 0), sg)
            q = falta & (den > .12)
            lleno[q] = (num / np.maximum(den, 1e-4)[..., None])[q]
            falta &= ~q
        lleno = cv2.resize(cv2.GaussianBlur(lleno, (0, 0), 1.5), (w, h), interpolation=cv2.INTER_CUBIC)
        mz = cv2.GaussianBlur(osc.astype(np.float32), (0, 0), 6)[..., None]
        f2 = np.clip(f * (1 - mz) + lleno * mz, 0, 255).astype(np.uint8)
        hh = int(h * s.get("alto_cielo", .62))
        f2 = f2[:hh]                                                # de aquí para abajo todo lo tapa el cerro
        if bn:
            L = _gris(f2).astype(np.float32) / 255
            bl = cv2.GaussianBlur(L, (0, 0), .07 * w)
            de = cv2.GaussianBlur(np.abs(L - bl), (0, 0), .09 * w) + .012       # contraste local: nubes parejas en todo el cielo
            tc = s.get("tono_cielo", [.80, .17, .35])                            # gris base, fuerza de las nubes, luz del sol
            v = tc[0] + tc[1] * (L - bl) / de + tc[2] * (bl - float(bl.mean()))
            f2 = _bgr((np.clip(v, .22, 1) * 255).astype(np.uint8))
        up, lado = int(h * .9), int(w * .45)
        ext = cv2.copyMakeBorder(f2, up, h - hh + int(h * .5), lado, lado, cv2.BORDER_REFLECT_101)
        return ext, lado, up, w, h
    return _guarda(key, hacer)

def _lienzo(R, s, W, H):
    """Cielo para blanco y negro: se recorta de la placa el pedazo limpio (recorte_cielo [x0, y0, x1, y1]), se agranda hasta cubrir el cuadro con
    margen y se le devuelve detalle con turbulencia. Estirarlo a lo alto engorda las nubes. Devuelve (gris, margen x, margen y)."""
    pl, rc = s["placa"], s["recorte_cielo"]
    px, py = int(.20 * W), int(.20 * H)
    def hacer():
        f = _gris(R.source(pl["src"]).frame(pl.get("in", 0)))
        h, w = f.shape[:2]
        f = f[int(rc[1] * h):int(rc[3] * h), int(rc[0] * w):int(rc[2] * w)].astype(np.float32)
        if s.get("cielo_flip"):
            f = f[:, ::-1]
        N, T = W + 2 * px, H + 2 * py
        k = max(N / float(f.shape[1]), T / float(f.shape[0]) / s.get("cielo_estira", 1.7))     # cuánto se agranda a lo ancho
        ty = T / float(f.shape[0])
        g = cv2.warpAffine(f, np.float32([[k, 0, (N - f.shape[1] * k) * s.get("cielo_ax", .5)], [0, ty, 0]]), (N, T), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        g = cv2.GaussianBlur(g, (0, 0), .0022 * W) / 255.0
        bl = cv2.GaussianBlur(cv2.resize(g, (N // 4, T // 4), interpolation=cv2.INTER_AREA), (0, 0), .035 * W)
        de = cv2.GaussianBlur(np.abs(cv2.resize(g, (N // 4, T // 4), interpolation=cv2.INTER_AREA) - bl), (0, 0), .05 * W) + .010
        bl, de = (cv2.resize(q, (N, T), interpolation=cv2.INTER_CUBIC) for q in (bl, de))
        U = min(W, H)
        nu = _campo(T, N, .30 * U, 611, 6, .60, (1.5, 1.0))
        tc = s.get("tono_cielo", [.70, .185, .055])                      # gris base, fuerza de las nubes de la toma, nubes finas de ruido
        v = tc[0] + tc[1] * np.clip((g - bl) / de, -1.6, 2.2) + tc[2] * nu
        v = _turbulencia((np.clip(v, .30, 1) * 255).astype(np.uint8), .016 * U, .3, 612, .07 * U, 4, .6)
        return v
    return _guarda(("lienzo", pl["src"], pl.get("in", 0), str(rc), str(s.get("tono_cielo")), s.get("cielo_flip"), s.get("cielo_estira"), s.get("cielo_ax"), W, H), hacer), px, py

def _clave(g, lo, hi):
    return cv2.LUT(g, _guarda(("clave", lo, hi), lambda: _curva([(0, 255), (lo, 255), (hi, 0), (255, 0)])))

def _alfa_capa(a, M, W, H, espejo=True):
    """Lleva una máscara de la toma al cuadro: a los lados y abajo sigue en espejo, arriba se acaba."""
    sh, sw = a.shape[:2]
    pa, pl = int(sh * .8), int(sw * .45)
    if espejo:
        a = cv2.copyMakeBorder(a, 0, pa, pl, pl, cv2.BORDER_REFLECT_101)
    else:                                                            # la persona no se repite a los lados: solo baja
        a = cv2.copyMakeBorder(cv2.copyMakeBorder(a, 0, pa, 0, 0, cv2.BORDER_REPLICATE), 0, 0, pl, pl, cv2.BORDER_CONSTANT, value=0)
    a = cv2.copyMakeBorder(a, pa, 0, 0, 0, cv2.BORDER_CONSTANT, value=0)
    Mp = M @ np.float64([[1, 0, -pl], [0, 1, -pa], [0, 0, 1]])
    k = math.hypot(M[0, 0], M[1, 0])
    if k < .62:
        r = k * 1.15
        a = cv2.resize(a, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
        Mp = Mp @ np.diag([1 / r, 1 / r, 1])
    return cv2.warpAffine(a, Mp[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def _alfa_persona(R, v, i, f, placa=None, clave=(70, 128)):
    """Alfa de la persona en el tamaño de la toma. Contra el cielo el filo sale de la luz de la propia toma (nítido); contra lo oscuro,
    del mate."""
    sh, sw = f.shape[:2]
    m = _gris(_lee(R, {"src": v["mate"], "in": v.get("in", 0), "speed": v.get("speed", 1.0), "flip": v.get("flip")}, i))
    an = max(sw, int(round(sh * m.shape[1] / float(m.shape[0]))))     # mate más ancho que la toma: la persona sigue fuera del cuadro
    an = sw if an < sw * 1.02 else an
    m = cv2.resize(m, (an, sh), interpolation=cv2.INTER_LINEAR) if m.shape[:2] != (sh, an) else m
    m = cv2.LUT(m, _guarda(("mt",), lambda: _curva([(0, 0), (70, 0), (180, 255), (255, 255)])))
    if not placa:
        return m
    fuera, m = m[:, sw:], m[:, :sw]
    def claro():
        g = _gris(R.source(placa["src"]).frame(placa.get("in", 0)))
        g = cv2.resize(g, (sw, sh), interpolation=cv2.INTER_AREA) if g.shape[:2] != (sh, sw) else g
        q = cv2.morphologyEx((g > clave[1]).astype(np.uint8) * 255, cv2.MORPH_ERODE, np.ones((5, 5), np.uint8))
        return cv2.GaussianBlur(q, (0, 0), 2.0)
    B = _guarda(("claro", placa["src"], placa.get("in", 0), sw, sh), claro)
    d = cv2.dilate(m, _guarda(("disco", 13), lambda: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))))
    n = cv2.min(d, _clave(_gris(f), *clave))
    m = cv2.add(cv2.multiply(n, B, scale=1 / 255), cv2.multiply(m, cv2.bitwise_not(B), scale=1 / 255))
    return np.hstack([m, fuera]) if fuera.shape[1] else m

def _figura(R, s, i, p, W, H):
    """Cielo + figura con profundidad. Devuelve (cuadro BGR, alfa de lo oscuro de adelante, matriz de la figura)."""
    v, cam = s["toma"], s.get("camara", {})
    f = _lee(R, v, i)
    sh, sw = f.shape[:2]
    enc = v.get("enc") or _cubre(sw, sh, W, H)
    if s.get("modo", "bn") == "bn" and s.get("recorte_cielo"):
        ext, px, py = _lienzo(R, s, W, H)
        Mc = _camara(cam, p, W, H, s.get("lejos", .35)) @ np.float64([[1, 0, s.get("nubes", .0005) * i * W - px], [0, 1, -py], [0, 0, 1]])
        S = _bgr(cv2.warpAffine(ext, Mc[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101))
    else:
        ext, lado, up, cw, ch = _cielo(R, s, W, H)
        ec = s.get("enc_cielo") or enc
        k0 = sw / float(cw)
        Mc = _camara(cam, p, W, H, s.get("lejos", .35)) @ np.float64([[1, 0, s.get("nubes", .0005) * i * W], [0, 1, 0], [0, 0, 1]]) \
            @ _encuadre(ec, sw, sh, W, H) @ np.float64([[k0, 0, -lado * k0], [0, k0, -up * k0], [0, 0, 1]])
        S = cv2.warpAffine(ext, Mc[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    M = _camara(cam, p, W, H) @ _encuadre(enc, sw, sh, W, H)
    lo, hi = s.get("clave", [70, 128])
    if v.get("mate"):
        A = _alfa_capa(_alfa_persona(R, v, i, f, s.get("placa"), (lo, hi)), M, W, H, False)
        for n, c in enumerate(s.get("cerros", [])):                  # horizonte negro con copas de árbol: "linea" en fracciones del cuadro
            pd = int(.25 * W)
            def cerro(c=c, n=n):
                q, rng = np.float64(c["linea"]), np.random.default_rng(31 + n)
                N, u = W + 2 * pd, H / 1080.0
                ln = np.interp((np.arange(N) - pd) / float(W), q[:, 0], q[:, 1]) * H
                copas = np.abs(_alisa(rng.normal(0, 1, N), 26 * u)[:, 0]) * 1.9 + np.abs(_alisa(rng.normal(0, 1, N), 9 * u)[:, 0]) * .5 + _alisa(rng.normal(0, 1, N), 2.4 * u)[:, 0] * .13
                ln -= copas * c.get("copas", .03) * H
                a = np.zeros((H + pd, N), np.uint8)
                a[np.arange(H + pd)[:, None] >= ln[None, :]] = 255
                return a
            a = _guarda(("cerro", n, PE.hash_estable(str(c)), W, H), cerro)
            Mk = _camara(cam, p, W, H, c.get("prof", .6)) @ np.float64([[1, 0, -pd], [0, 1, 0], [0, 0, 1]])
            A = cv2.max(A, cv2.warpAffine(a, Mk[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0))
    else:
        a = _clave(_gris(f), lo, hi)
        for (x0, y0, x1, y1) in s.get("borra", []):                  # lo que estorba de la toma (una rama, un poste)
            a[int(y0 * sh):int(y1 * sh), int(x0 * sw):int(x1 * sw)] = 0
        A = _alfa_capa(a, M, W, H)
    if s.get("modo", "bn") == "bn":
        return S, A, M
    F = cv2.warpAffine(f, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    A3 = _bgr(A)
    return cv2.add(cv2.multiply(S, cv2.bitwise_not(A3), scale=1 / 255), cv2.multiply(F, A3, scale=1 / 255)), A, M

def _grano(f, cant, j, seed=0):
    """Grano de fotocopia sobre BGR: fuerte en los medios, casi nada en el negro y en el blanco. Medido en el reel: ±32 en grises de 96 a 190,
    con el tamaño de un cuadro de 720 líneas (a 1080 se agranda igual)."""
    H, W = f.shape[:2]
    def hacer(k=(j + seed) % 8):
        e = 720.0 / min(H, W) if min(H, W) > 720 else 1.0
        n = np.random.default_rng(700 + k).normal(0, 1, (int(math.ceil(H * e)) + 2, int(math.ceil(W * e)) + 2)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), .62)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) if e < 1 else n[:H, :W]
        return np.clip(n / n.std() * 42, -127, 127).astype(np.int16)
    n = _guarda(("gf", H, W, (j + seed) % 8), hacer)
    g = _gris(f)
    fz = cv2.LUT(g, _guarda(("gfz", cant), lambda: _curva([(0, 2 * cant), (32, 14 * cant), (64, 26 * cant), (112, 36 * cant), (165, 35 * cant), (205, 25 * cant), (238, 11 * cant), (255, 4 * cant)])))
    d = (n * fz.astype(np.int16)) // 42
    return np.clip(f.astype(np.int16) + d[..., None], 0, 255).astype(np.uint8)


def _grano_duro(g, cant, j, U, esc=2.0):
    """Grano de fotocopia: fuerte en los medios, nada en el negro ni en el blanco."""
    H, W = g.shape[:2]
    px = max(1, int(round(U / 1080.0 * esc)))
    n = _ruido(H, W, j, px)
    fuerza = cv2.LUT(g, _guarda(("fz", cant), lambda: _curva([(0, 0), (30, 80 * cant), (110, 190 * cant), (180, 170 * cant), (235, 80 * cant), (255, 20 * cant)])))
    s16 = g.astype(np.int16) + ((n.astype(np.int16) - 128) * fuerza.astype(np.int16) >> 7)
    return cv2.LUT(np.clip(s16, 0, 255).astype(np.uint8), _guarda(("s1",), lambda: _curva([(0, 0), (38, 0), (128, 124), (214, 255), (255, 255)])))

def _centro(e, p, W, H):
    """Centro de la bandada en el avance p (0–1), en pixeles."""
    ce = np.float64(e.get("centro", [[.42, .32], [.34, .36]])) if e else np.float64([[.4, .35], [.4, .35]])
    if ce.ndim == 1: ce = np.stack([ce, ce])
    return (ce[0] * (1 - p) + ce[1] * p) * [W, H]


def tp_enjambre(R, s, i, k):
    """toma, placa (la misma toma sin la persona: de ahí sale el cielo), modo (bn | color), camara, enjambre, trazo, textos, grano, borra.
    contorno: {mate, in, color, sale}: trazo de tiza sobre el borde de la persona que se va (el corte desde tp_tiza)."""
    W, H = R.W, R.H
    dur, U = s["dur"], min(R.W, R.H)
    p = i / float(max(dur - 1, 1))
    bn = s.get("modo", "bn") == "bn"
    if not bn and not s.get("placa"):                                # a color y sin placa: la toma tal cual
        f, A = np.ascontiguousarray(_toma(R, s["toma"], i, p, W, H, s.get("camara"))), None
    else:
        f, A, M = _figura(R, s, i, p, W, H)
    e, tz = s.get("enjambre"), s.get("trazo")
    if bn:                                                          # cielo → letra → bandada → trazo → figura, y el grano encima de todo
        g = f[..., 0].copy()
        for tx in s.get("textos", []):
            if tx.get("detras", True):
                gg = _bgr(g)
                _escribe(gg, tx, i, W, H)
                g = gg[..., 0]
        f = _bgr(g)
        if e:
            _dibuja_bandada(f, e, i, dur, W, H)
        f = cv2.GaussianBlur(f, (0, 0), max(.35, U / 1080.0 * s.get("suave", .95)))
        if tz:
            _trazo(f, tz, i, _centro(e, p, W, H), W, H)
        A = cv2.GaussianBlur(_turbulencia(A, .0016 * U, i * .6, 21, .010 * U, oct=2, borde=cv2.BORDER_REPLICATE), (0, 0), max(.4, U / 1080.0 * 1.1))
        f = cv2.multiply(f, _bgr(cv2.bitwise_not(A)), scale=1 / 255)
        f = _grano(f, s.get("grano", 1.0), i)
        pa = PE.hex2bgr(s.get("papel", "#fdf6fa"))
        f = cv2.multiply(f, (pa[0] / 255.0, pa[1] / 255.0, pa[2] / 255.0, 1.0))
    else:                                                           # el etalonaje va antes que la letra y la tiza
        if s.get("etalona"):
            f = np.ascontiguousarray(PE.grade(f, s["etalona"]))
        for t in s.get("textos", []):
            if t.get("detras", True):
                _escribe(f, t, i, W, H, tapa=A)
    if not bn and e:                                                # a color la bandada pasa por detrás de la persona
        libre, c = f.copy(), s.get("contorno") or {}
        _dibuja_bandada(f, e, i, dur, W, H)
        if c.get("mate"):
            v = dict(s["toma"], mate=c["mate"])
            a = _alfa_persona(R, v, i, _lee(R, v, i))
            a = _bgr(_alfa_capa(a, _camara(s.get("camara", {}), p, W, H) @ _encuadre(v.get("enc") or _cubre(a.shape[1], a.shape[0], W, H), a.shape[1], a.shape[0], W, H), W, H, False))
            f = cv2.add(cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255), cv2.multiply(libre, a, scale=1 / 255))
    if not bn and tz:
        _trazo(f, tz, i, _centro(e, p, W, H), W, H)
    for t in s.get("textos", []):
        if not t.get("detras", True):
            _escribe(f, t, i, W, H)
    q = s.get("contorno")
    if q and i < q.get("dur", 5) and (i < 2 or i % 2 == 0 or q.get("fijo")):
        _tiza(f, _contorno(R, dict(q, enc=q.get("enc") or s["toma"].get("enc")), W, H), q.get("color", ROJO), q.get("grosor", .017) * U, 60 + i // 2, U)
    return f

# ----------------------------------------------------------------------------- 2 · arena, brochazos y rostro
def _brochazo(b, W, H, seed):
    """Un brochazo con cerdas. b: pts [[x, y]…] (fracción del cuadro), w (ancho sobre el lado corto), punta (qué tan seca acaba, 0–1),
    entra (afilado del arranque). Devuelve (tinta uint8, llegada uint8 1–250): cuánta tinta queda y en qué momento pasa la brocha."""
    def hacer():
        U = min(W, H)
        rng = np.random.default_rng(PE.hash_estable(("broch", seed)))
        pts = np.float64(b["pts"]) * [W, H]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        n = 240
        q = np.linspace(0, d[-1], n)
        c = _alisa(np.stack([np.interp(q, d, pts[:, 0]), np.interp(q, d, pts[:, 1])], 1), b.get("alisa", 15))
        t = np.gradient(c, axis=0)
        t /= np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-6
        nor = np.stack([-t[:, 1], t[:, 0]], 1)
        s_ = np.linspace(0, 1, n)
        an = b.get("w", .1) * U / 2
        pres = np.interp(s_, [0, b.get("entra", .06), .5, .86, 1], [.55, 1, 1.04, .92, .66]) * (1 + _alisa(rng.normal(0, 1, n), 16)[:, 0] * .28)
        seca = b.get("punta", .7)
        tin, lle = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        P = lambda u: np.round((c + nor * (u * pres * an)[:, None]) * 8).astype(np.int32)
        val = np.clip(1 + s_ * 249, 1, 250)
        for u in np.linspace(-1.12, 1.12, max(9, int(an / 5))):     # mapa de llegada: cubre un poco más que la tinta
            L = P(np.full(n, u))
            for j in range(0, n - 1, 3):
                cv2.polylines(lle, [L[j:j + 4]], False, float(val[j]), int(an / 4) + 4, cv2.LINE_8, 3)
        nuc = b.get("nucleo", .72)                                  # el centro va cargado
        for u in np.linspace(-nuc, nuc, max(7, int(an / 4))):
            fin = n - int(n * seca * (.10 + .16 * rng.random()))
            ini = int(n * .01 * rng.random())
            cv2.polylines(tin, [P(np.full(n, u))[ini:fin]], False, 255, int(an / 4 * 1.5) + 2, cv2.LINE_AA, 3)
        nc = int(b.get("cerdas", 150))
        for _ in range(nc):
            u0 = np.sign(rng.uniform(-1, 1)) * (1 - rng.uniform(0, 1) ** 1.7 * .8)
            u = u0 + _alisa(rng.normal(0, 1, n), 22)[:, 0] * .11
            ini = int(n * abs(rng.normal(0, .02)) + n * .03 * abs(u0) ** 3)
            fin = n - int(n * min(.75, abs(rng.normal(0, .05)) + seca * .2 * rng.uniform(.2, 1.3) * abs(u0) ** .6))
            carga = _alisa(rng.normal(0, 1, n), 7)[:, 0] * 2.2 + 1.25 - 1.5 * seca * s_ ** 2.2 - .5 * max(0, abs(u0) - .85) * 6
            L, g = P(u), max(1, int(round(an / 24 * rng.uniform(.5, 1.7))))
            j = ini
            while j < fin - 2:
                if carga[j] > 0:
                    e = j + 1
                    while e < fin - 1 and carga[e] > 0:
                        e += 1
                    if e - j > 1:
                        cv2.polylines(tin, [L[j:e + 1]], False, 255, g, cv2.LINE_AA, 3)
                    j = e
                j += 1
        f1, f2 = _campo(H, W, .11 * U, 900 + seed, 4, .55), _campo(H, W, .26 * U, 901 + seed, 2, .5)
        gri = ((np.abs(f1) < .014) & (f2 > .28)).astype(np.uint8) * 255                                         # grietas y motas
        mot = (_campo(H, W, .010 * U, 902 + seed, 2, .6) > 1.32).astype(np.uint8) * 255
        tin = cv2.subtract(tin, cv2.max(gri, mot))
        return tin, cv2.GaussianBlur(lle, (0, 0), max(1.0, .003 * U)), lle > 0
    return _guarda(("broch", PE.hash_estable((str(b["pts"]), b.get("w"), b.get("punta"), b.get("cerdas"), b.get("nucleo"), b.get("alisa"))), seed, W, H), hacer)

def _tinta(trazos, i, W, H, sem=0):
    """Alfa uint8 de los brochazos en el cuadro i: el frente llega hecho escamas y detrás se asienta."""
    U = min(W, H)
    out = np.zeros((H, W), np.uint8)
    for k, b in enumerate(trazos):
        li = i - b.get("start", 0)
        if li < 0:
            continue
        n = float(max(b.get("frames", 18), 1))
        q = min(1.0, (li + 1) / n)
        q = 1 - (1 - q) ** b.get("frena", 1.7)
        tin, lle, hay = _brochazo(b, W, H, sem * 10 + k)
        fr = lle.astype(np.float32) / 250
        borde = _campo(H, W, .045 * U, 330 + k, 4, .6) * .055
        pasa = (fr + borde <= q * 1.08) & hay
        m = np.where(pasa, tin, 0).astype(np.uint8)
        edad = np.clip((q * 1.08 - fr) * n / 7.0, 0, 1) if q < 1 else np.full((H, W), min(1.0, .55 + (li + 1 - n) / 9.0), np.float32)
        amp = (.034 * (1 - edad) ** 1.6 + .0042) * U
        m = _turbulencia(m, amp.astype(np.float32), li * .05, 410 + k, .030 * U, 5, .62, (1.25, .8), (1.0, .8), cv2.BORDER_CONSTANT, 0)
        out = cv2.max(out, m)
    return out

def _restos(R, k, W, H):
    """Lo que había en el último cuadro del plano anterior, si fue tp_enjambre: figura, texto, bandada y trazo."""
    s0 = R.shots[k - 1] if k > 0 else {}
    if s0.get("scene") != "tp_enjambre":
        return None
    i, U = s0["dur"] - 1, min(W, H)
    _, A, _ = _figura(R, dict(s0, modo="bn"), i, 1.0, W, H)
    tx = np.zeros((H, W, 3), np.uint8)
    for t in s0.get("textos", []):
        _escribe(tx, dict(t, color="#ffffff", alpha=1, multiplica=False, blur=0), i, W, H, tapa=A if t.get("detras", True) else None)
    e, tr = s0.get("enjambre"), s0.get("trazo")
    ce = np.float64((e or {}).get("centro", [.4, .35]))
    ce = ce[-1] if ce.ndim == 2 else ce
    lin = _lazo(tr, i, ce * [W, H], U) if tr else None
    return dict(figura=A, texto=tx[..., 0], bandada=_bandada(e, s0["dur"], W, H)[-1] if e else None, lazo=lin, enjambre=e, dur=s0["dur"])

def _arena(R, s, i, k, W, H, f):
    """El plano anterior hecho arena: cada grano sale de donde estaba lo oscuro y se lo lleva una corriente. El texto, la bandada y el trazo
    se dispersan en menos de un segundo. La persona se desmorona y, con arena.hacia = [x, y], su polvo viaja a donde nace la cara (radio
    arena.boca); sin `hacia` se queda casi quieta y adelgaza."""
    a = s.get("arena", {})
    U = min(W, H)
    g = max(1, int(round(U / 1080.0 * 1.7)))
    dur = s["dur"] + 6
    def hacer():
        rs = _restos(R, k, W, H)
        if rs is None:
            return None
        rng = np.random.default_rng(21)
        def saca(m, dens):
            ys, xs = np.nonzero(rng.random(m.shape, dtype=np.float32) * 255 * g * g < m.astype(np.float32) * dens)
            return xs.astype(np.float32), ys.astype(np.float32)
        gr = []
        fig = cv2.GaussianBlur(rs["figura"], (0, 0), .004 * U)
        tex = np.clip(.62 + _campo(H, W, .16 * U, 71, 3) * .75, .18, 1.15).astype(np.float32)
        x, y = saca(np.clip(fig * tex, 0, 255), a.get("figura", .60))
        dt = cv2.distanceTransform((rs["figura"] > 128).astype(np.uint8), cv2.DIST_L2, 3)
        bo = np.exp(-dt[y.astype(int).clip(0, H - 1), x.astype(int).clip(0, W - 1)] / (.022 * U))
        gr.append((x, y, .0006 + .0042 * bo * rng.uniform(.2, 1.6, len(x)), dur * (.30 + rng.exponential(a.get("dura", .95), len(x)) * (1 - .55 * bo)), rng.integers(28, 120, len(x))))
        x, y = saca(rs["texto"], 1.0)
        gr.append((x, y, rng.uniform(.0025, .0085, len(x)), rng.uniform(4, 19, len(x)), rng.integers(20, 95, len(x))))
        if rs["lazo"] is not None:
            q = np.repeat(rs["lazo"], max(6, int(U / 60)), 0) + rng.normal(0, .003 * U, (len(rs["lazo"]) * max(6, int(U / 60)), 2))
            gr.append((q[:, 0].astype(np.float32), q[:, 1].astype(np.float32), rng.uniform(.002, .006, len(q)), rng.uniform(2, 13, len(q)), np.full(len(q), 300)))
        X, Y = np.concatenate([q[0] for q in gr]), np.concatenate([q[1] for q in gr])
        V, D, T = np.concatenate([q[2] for q in gr]) * U, np.concatenate([q[3] for q in gr]), np.concatenate([q[4] for q in gr])
        nf = len(gr[0][0])                                          # los primeros nf granos son la persona
        if a.get("hacia"):
            hx, hy, bo_ = a["hacia"][0] * W, a["hacia"][1] * H, a.get("boca", .16) * U
            lx, ly = hx + rng.normal(0, bo_, nf), hy + rng.normal(0, bo_ * 1.15, nf)
            lejos = np.hypot(X[:nf] - hx, Y[:nf] - hy)
            sale = a.get("sale", 3) + 15 * (lejos / (lejos.max() + 1)) ** 1.3 + rng.exponential(2.6, nf)
            viaje = rng.uniform(13, 21, nf)
            D[:nf] = np.minimum(sale + viaje * rng.uniform(.72, .97, nf), dur)
        p1 = _campo(H, W, .20 * U, 81, 3, .6)
        gy, gx = cv2.Sobel(p1, cv2.CV_32F, 0, 1, ksize=5), cv2.Sobel(p1, cv2.CV_32F, 1, 0, ksize=5)
        n = np.sqrt(gx * gx + gy * gy) + 1e-6
        cx, cy = gy / n, -gx / n
        pasos = []
        for t in range(dur):
            if a.get("hacia"):
                u = np.clip((t - sale) / viaje, 0, 1)
                u = u * u * (3 - 2 * u)
                qx, qy = X.copy(), Y.copy()
                qx[:nf], qy[:nf] = X[:nf] * (1 - u) + lx * u, Y[:nf] * (1 - u) + ly * u - np.sin(u * math.pi) * .05 * U
                pasos.append((qx.astype(np.int16), qy.astype(np.int16)))
            else:
                pasos.append((X.astype(np.int16), Y.astype(np.int16)))
            xi, yi = X.astype(int).clip(0, W - 1), Y.astype(int).clip(0, H - 1)
            fr = 1.0 if t < 14 else .55
            X = X + (cx[yi, xi] + a.get("viento", [-.25, -.15])[0] + rng.normal(0, .55, len(X))) * V * fr
            Y = Y + (cy[yi, xi] + a.get("viento", [-.25, -.15])[1] + rng.normal(0, .55, len(Y))) * V * fr
        return pasos, D, T, rs
    est = _guarda(("arena", k, W, H, g), hacer)
    if est is None:
        return
    pasos, D, T, rs = est
    x, y = pasos[min(i, len(pasos) - 1)]
    viva = (D > i) & (x >= 0) & (y >= 0) & (x < W - g) & (y < H - g)
    if i > 0:
        viva &= ((np.arange(len(x)) * 7 + i * 3) % 11) > 1             # chispea: cada cuadro faltan otros granos
    x, y, T = x[viva], y[viva], T[viva]
    rojo = PE.hex2bgr(s.get("rojo", "#a83a50"))
    col = np.where((T >= 300)[:, None], np.array(rojo), np.stack([T, T * .93, T], 1)).astype(np.uint8)
    for dx in range(g):
        for dy in range(g):
            f[y + dy, x + dx] = col
    if rs["enjambre"] and i < 15:                                      # la bandada queda en contornos que se desbaratan
        c1, c2 = _campo(H, W, .13 * U, 83, 3), _campo(H, W, .13 * U, 84, 3)
        bx, by = rs["bandada"][0], rs["bandada"][1]
        xi, yi = bx.astype(int).clip(0, W - 1), by.astype(int).clip(0, H - 1)
        d = (i + 1) * .0055 * U
        e2 = dict(rs["enjambre"], tam=rs["enjambre"].get("tam", .0062) * 1.15, color="#4a4148")
        _dibuja_bandada(f, e2, rs["dur"] - 1, rs["dur"], W, H, None, max(.08, .95 - i / 14.0), (c1[yi, xi] * d * 1.6 - d * .5, c2[yi, xi] * d * 1.6 + d * .25))

def _xilo(g, U, n0=.30, n1=.62, det=.62, sg=.040, seed=5, grueso=1.0):
    """Un gris filmado vuelto grabado: negro sólido en lo oscuro, punteado en la media sombra, papel en lo claro.
    det: cuánto pesa el detalle local frente a la luz general; n0, n1: dónde acaba el negro y dónde empieza el papel."""
    H, W = g.shape[:2]
    L = g.astype(np.float32) / 255
    k = 4
    ch = cv2.resize(L, (max(W // k, 2), max(H // k, 2)), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(ch, (0, 0), sg * U / k)
    de = cv2.GaussianBlur(np.abs(ch - bl), (0, 0), sg * U / k * 1.6) + .022
    bl, de = cv2.resize(bl, (W, H)), cv2.resize(de, (W, H))
    t = det * (.5 + (L - bl) / de * .20) + (1 - det) * L
    t += _campo(H, W, .008 * U, 700 + seed, 2, .6) * .045 * grueso       # filo de papel, no de computadora
    v = np.full((H, W), 255, np.uint8)
    dens = np.clip((n1 - t) / max(n1 - n0, .01), 0, 1) ** 1.35
    px = max(1, int(round(U / 1080.0 * 1.5)))
    rn = _ruido(H, W, seed, px)
    v[rn < (dens * 235).astype(np.uint8)] = 38
    v[t < n0] = 0
    return v

def _rostro(R, r, i, dur, W, H):
    """La cara grabada, ya encuadrada, con su óvalo de papel alrededor. r: toma + ovalo [cx, cy, rx, ry], n0, n1, det, mate, sombra."""
    U = min(W, H)
    if r.get("sigue"):                                                 # [[segundo de la toma, x, y]…]: el punto que debe quedarse quieto
        t = r.get("in", 0) + i / float(R.fps) * r.get("speed", 1.0)
        q = np.float64(r["sigue"])
        r = dict(r, enc=dict(r["enc"], ax=float(np.interp(t, q[:, 0], q[:, 1])), ay=float(np.interp(t, q[:, 0], q[:, 2]))))
    im = _toma(R, r, i, 0, W, H, None, cv2.BORDER_CONSTANT, (255, 255, 255))
    g = cv2.LUT(_gris(im), _guarda(("niv", str(r.get("niveles", [10, 205]))), lambda: _curva([(0, 0), (r.get("niveles", [10, 205])[0], 0), (r.get("niveles", [10, 205])[1], 255), (255, 255)])))
    v = _xilo(g, U, r.get("n0", .30), r.get("n1", .60), r.get("det", .62), r.get("sg", .040), 5)
    if r.get("mate"):                                                  # sin fondo: solo la persona
        m = _gris(_toma(R, dict(r, src=r["mate"]), i, 0, W, H, None, cv2.BORDER_CONSTANT, (0, 0, 0)))
        m = cv2.LUT(m, _guarda(("mt",), lambda: _curva([(0, 0), (70, 0), (180, 255), (255, 255)])))
        v = cv2.max(v, cv2.bitwise_not(m))
    o = r.get("ovalo")
    if o:
        def hacer():
            xx, yy = _rejilla(H, W)
            d = ((xx / W - o[0]) / o[2]) ** 2 + ((yy / H - o[1]) / o[3]) ** 2
            q = np.clip((1.12 - np.sqrt(d) + _campo(H, W, .05 * U, 733, 4, .6) * .10) / .16, 0, 1)
            return (255 - q * 255).astype(np.uint8)
        q = _guarda(("oval", str(o), W, H), hacer)
        v[_ruido(H, W, 3, 1) < q] = 255
    return v

def tp_tinta(R, s, i, k):
    """arena {figura, dura, viento}: restos del plano anterior (automático si fue tp_enjambre). trazos: brochazos [{pts, w, start, frames, punta}].
    rostro {src, in, speed, enc, ovalo, mate, n0, n1, start, frames, desde}: la cara que revela la tinta; crece desde `desde` [x, y].
    inclina: grados de cámara de todo el dibujo. textos: a máquina, encima."""
    W, H = R.W, R.H
    U = min(W, H)
    f = np.full((H, W, 3), PE.hex2bgr(s.get("papel", BLANCO)), np.uint8)
    if s.get("arena", {}) is not None:
        _arena(R, s, i, k, W, H, f)
    M = _camara(s["camara"], i / float(max(s["dur"] - 1, 1)), W, H) if s.get("camara") else None
    r = s.get("rostro")
    if r and i >= r.get("start", 8):
        li, n = i - r.get("start", 8), float(r.get("frames", 20))
        q = min(1.0, (li + 1) / n)
        v = _rostro(R, r, li, s["dur"], W, H)
        de = r.get("desde", [.36, .30])
        def llegada():
            xx, yy = _rejilla(H, W)
            d = np.hypot((xx - de[0] * W) / U, (yy - de[1] * H) / U * .92)
            return (d / r.get("alcance", .85) + _campo(H, W, .09 * U, 740, 5, .62) * .20).astype(np.float32)
        ll = _guarda(("lleg", str(de), r.get("alcance", .85), W, H), llegada)
        if q < 1:
            v[ll > q * 1.15] = 255
        ed = np.clip((q * 1.15 - ll) * n / 8.0, 0, 1) if q < 1 else min(1.0, .7 + (li + 1 - n) / 12.0)
        amp = (.026 * (1 - ed) ** 1.5 + .0013) * U
        v = _turbulencia(v, amp.astype(np.float32) if isinstance(amp, np.ndarray) else amp, li * .03, 440, .024 * U, 5, .62, (1.2, .85), (1, .8), cv2.BORDER_CONSTANT, 255)
        if M is not None:
            v = cv2.warpAffine(v, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=255)
        f = cv2.min(f, _papel(v, s.get("papel", BLANCO)))
    if s.get("trazos"):
        t = _tinta(s["trazos"], i, W, H, s.get("seed", 0))
        if M is not None:
            t = cv2.warpAffine(t, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        f = cv2.multiply(f, _bgr(cv2.bitwise_not(t)), scale=1 / 255)
    for t in s.get("textos", []):
        _escribe(f, t, i, W, H)
    return f

# ----------------------------------------------------------------------------- 3 · la cara que se derrite
def tr_liquido(A, B, i, n, p, seed):
    """Transición: el papel del plano que sale se vuelve agua gris, se ondula y deja ver el siguiente. Lo negro aguanta hasta el final."""
    H, W = A.shape[:2]
    U = min(W, H)
    q = (i + 1) / float(n + 1)
    g = _gris(A)
    base = p.get("gris", 158)
    g2 = cv2.LUT(g, _guarda(("liq", i, n, base), lambda: _curva([(0, 0), (60, 20), (190, 130 + (1 - q) * 60), (255, 255 - (255 - base) * min(1, q * 1.7))])))
    olas = _campo(H, W, .10 * U, 610, 5, .62)
    g2 = np.clip(g2.astype(np.float32) + np.clip(np.abs(olas) - .06, 0, 1) * 105 * (g > 40) * math.sin(math.pi * min(1, q * 1.15)), 0, 255).astype(np.uint8)
    g2 = _turbulencia(g2, p.get("px", .06) * U * q, i * .22, 612, .11 * U, 5, .62, (1, 1.5), (.5, 1.0))
    r = _suave((q - .35) / .65)
    b = _turbulencia(B, p.get("px", .06) * U * (1 - q) * 1.5, i * .2, 614, .10 * U, 5, .62, (.8, 1.6), (.5, 1.0))
    return cv2.addWeighted(_bgr(g2), 1 - r, b, r, 0)

def tp_disolucion(R, s, i, k):
    """figura {src, mate, in, speed, enc}: silueta oscura. fondo {src, in, enc}: cielo que se desenfoca detrás. cara {src, in, enc, dur}: rostro que
    vive dentro de la silueta y se va (espera: cuadros antes de empezar a irse). nubes: fuerza de lo que queda adentro. hueco [cx, cy, rx, ry]:
    donde estaba la cara (hueco_desde, hueco_en). amp, frames:
    turbulencia inicial (sobre el lado corto) y cuadros que tarda en asentarse; residuo: la que se queda. textos: ondulan y se asientan."""
    W, H = R.W, R.H
    U, dur = min(W, H), s["dur"]
    p = i / float(max(dur - 1, 1))
    cam = s.get("camara", {})
    fg = s["figura"]
    m = _gris(_lee(R, dict(fg, src=fg["mate"]), i))
    sh, sw = _guarda(("med", fg["src"]), lambda: R.source(fg["src"]).frame(0).shape[:2])       # el encuadre se da sobre la toma, no sobre el mate
    m = cv2.resize(m, (int(round(m.shape[1] * sh / float(m.shape[0]))), sh), interpolation=cv2.INTER_LINEAR) if m.shape[0] != sh else m
    m = cv2.LUT(m, _guarda(("mt",), lambda: _curva([(0, 0), (70, 0), (180, 255), (255, 255)])))
    M = _camara(cam, p, W, H) @ _encuadre(fg.get("enc") or _cubre(sw, sh, W, H), sw, sh, W, H)
    A = _alfa_capa(m, M, W, H, False)
    A = cv2.GaussianBlur(A, (0, 0), .0022 * U)
    fo = s.get("fondo", {})
    def hacer_fondo():
        if fo.get("src"):
            b = _toma(R, fo, 0, 0, W, H)
            b = cv2.GaussianBlur(cv2.resize(_gris(b), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .02 * U)
            b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            b = (b - b.mean()) / (b.std() + 1e-3) * 17
        else:
            b = np.zeros((H, W), np.float32)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        b = fo.get("luz", 168) + b + (yy - .45) * fo.get("baja", 34) + _campo(H, W, .7 * U, 620, 2) * 16
        return np.clip(b, 60, 226).astype(np.uint8)
    B = _guarda(("dfo", str(fo), W, H), hacer_fondo)
    nu = _vivo(H, W, i * .035, .34 * U, 630, 6, .58, (1.15, 1.0))
    lob = np.clip(_campo(H, W, .62 * U, 640, 3, .5) * 1.1 + .42, 0, 1)      # las nubes no llenan todo: dejan masas negras
    den = np.clip((nu * .55 + .42) * lob, 0, 1) * 128 * s.get("nubes", 1.0) + 9
    c = s.get("cara")
    if c:
        nf = float(c.get("dur", 26))
        qf = _suave((i - c.get("espera", 3)) / nf)
        if qf < 1:
            im = cv2.LUT(_gris(_toma(R, c, i, 0, W, H, None, cv2.BORDER_CONSTANT, (0, 0, 0))), _guarda(("carad",), lambda: _curva([(0, 6), (40, 10), (120, 74), (200, 150), (255, 172)])))
            o = c.get("ovalo", [.5, .5, .16, .4])
            def mask():
                xx, yy = _rejilla(H, W)
                d = np.sqrt(((xx / W - o[0]) / o[2]) ** 2 + ((yy / H - o[1]) / o[3]) ** 2) + _campo(H, W, .12 * U, 650, 4) * .22
                return np.clip((1.08 - d) / .34, 0, 1).astype(np.float32)
            mk = _guarda(("caram", str(o), W, H), mask) * (1 - qf)
            im = _turbulencia(im, .12 * U * qf ** 1.4, i * .05, 655, .09 * U, 5, .6, (.8, 1.7), (.45, 1.0))
            den = den * (1 - mk) + im * mk
    h = s.get("hueco")
    if h:
        def agujero():
            xx, yy = _rejilla(H, W)
            d = np.sqrt(((xx / W - h[0]) / h[2]) ** 2 + ((yy / H - h[1]) / h[3]) ** 2) + _campo(H, W, .10 * U, 660, 4) * .16
            return np.clip((1.05 - d) / .16, 0, 1).astype(np.float32)
        hm = _guarda(("hueco", str(h), W, H), agujero) * _suave((i - s.get("hueco_desde", 8)) / float(s.get("hueco_en", 16)))
        den = den * (1 - hm * .93) + 10 * hm
    den = np.clip(den, 0, 200).astype(np.uint8)
    g = cv2.add(cv2.multiply(B, cv2.bitwise_not(A), scale=1 / 255), cv2.multiply(den, A, scale=1 / 255))
    q = _suave(i / float(s.get("frames", 24)))
    amp = (s.get("amp", .14) * (1 - q) ** 1.3 + s.get("residuo", .010)) * U
    g = _turbulencia(g, amp, i * .045, 670, (.075 - .035 * q) * U, 6, .66, (.75, 1.55), (.42, 1.0))
    px = max(1, int(round(U / 1080.0 * 1.5)))
    g = cv2.addWeighted(g, 1, _ruido(H, W, i, px), s.get("grano", .055), -128 * s.get("grano", .055))
    f = cv2.LUT(_bgr(g), _guarda(("dtono", str(s.get("stops"))), lambda: PE.build_lut(s.get("stops", [[0, "#060507"], [.16, "#1e1b1d"], [.42, "#6b625f"], [.7, "#b3afb0"], [1, "#efeef1"]]))))
    for t in s.get("textos", []):
        li = i - t.get("start", 0)
        if li < 0 or (t.get("dur") and li >= t["dur"]):
            continue
        lay = np.zeros((H, W, 3), np.uint8)
        _escribe(lay, dict(t, start=0, cps=0, color="#ffffff"), 0, W, H)
        z = 1 - _suave(li / float(t.get("frames", 20)))
        a = _turbulencia(lay[..., 0], .030 * U * z ** 1.2, 0.9 + i * .11, 680, (.022 + .05 * (1 - z)) * U, 3, .5, (1.7, 1), (.6, 1.0), cv2.BORDER_CONSTANT, 0) if z > .015 else lay[..., 0]
        _pega_mascara(f, a, 0, 0, t.get("color", "#ffffff"))
    return f

# ----------------------------------------------------------------------------- 4 · bloque collage
def tp_collage(R, s, i, k):
    """items, en orden de capas: {t: txt|toma|linea, start, …}. txt: text, font, size, x, y (izquierda y línea base), color, rot.
    toma: src, in, speed, x, y (esquina), w, h (fracciones), ax, ay, z (encuadre), sesgo (cuadros que entra como paralelogramo).
    linea: de, a, frames, largo. bloque {s, rot, x, y, cx, cy}: todo junto deriva y crece. fondo: toma a cuadro lleno en vez del papel
    (golpe de color) con `fondo_stops`; apaga: el bloque queda como sombra. tinta_out: el penúltimo cuadro se tiñe y el último queda en blanco."""
    W, H = R.W, R.H
    U, dur = min(W, H), s["dur"]
    papel = PE.hex2bgr(s.get("papel", BLANCO))
    p = i / float(max(dur - 1, 1))
    if s.get("fondo"):
        f = _toma(R, s["fondo"], i, p, W, H)
        if s.get("fondo_stops"):
            f = PE.grade(f, {"stops": s["fondo_stops"], "mix": s.get("fondo_mix", 1.0)})
    else:
        f = np.empty((H, W, 3), np.uint8)
        f[:] = papel
    out = bool(s.get("tinta_out")) and i >= dur - 2
    if out and i == dur - 1:
        return f
    b = s.get("bloque", {})
    j0 = i + s.get("sigue", 0)                                          # `sigue`: el bloque ya venía armado de otro plano
    pb = j0 / float(max(s.get("bloque_dur", dur) - 1, 1))
    z, rot = _kf(b.get("s", 1.0), pb), _kf(b.get("rot", 0), pb)
    cx, cy = b.get("cx", .5) * W, b.get("cy", .5) * H
    ox, oy = _kf(b.get("x", 0), pb) * W, _kf(b.get("y", 0), pb) * H
    ca, sa = math.cos(math.radians(rot)) * z, math.sin(math.radians(rot)) * z
    def lleva(x, y):
        return cx + ox + ca * (x - cx) - sa * (y - cy), cy + oy + sa * (x - cx) + ca * (y - cy)
    ap = s.get("apaga", 0)
    for n, it in enumerate(s["items"]):
        li = j0 - it.get("start", 0)
        if li < 0 or (it.get("dur") and li >= it["dur"]):
            continue
        t = it.get("t", "txt")
        if t == "txt":
            px = it.get("size", .11) * U * z
            fn = it.get("font", "sans_b")
            m, xs, base, mg = _renglon(it["text"], fn, px, it.get("tracking", -.022 if fn == "sans_b" else 0))
            r_ = rot + it.get("rot", 0)
            x, y = lleva(it["x"] * W, it["y"] * H)                       # izquierda de la línea base
            c2, s2 = math.cos(math.radians(r_)), math.sin(math.radians(r_))
            vx, vy = m.shape[1] / 2.0 - mg, m.shape[0] / 2.0 - base      # del ancla al centro de la máscara
            mx, my = x + c2 * vx - s2 * vy, y + s2 * vx + c2 * vy
            col = it.get("color", "#000000")
            col = s.get("acento", "#f80007") if col == "acento" else col
            if out:
                nz = _campo(m.shape[0], m.shape[1], .05 * U, 20 + n, 3) > .22
                _pega_mascara(f, m, mx - m.shape[1] / 2.0, my - m.shape[0] / 2.0, "#ddd7cb", 1, r_)
                m = np.where(nz, m, 0).astype(np.uint8)
                col = s.get("tinta_color", ROJO)
            _pega_mascara(f, m, mx - m.shape[1] / 2.0, my - m.shape[0] / 2.0, col, 1 - ap * .25, r_)
        elif t == "toma":
            w, h = int(round(it["w"] * W * z)), int(round(it["h"] * H * z))
            im = _toma(R, dict(it, enc={"ax": it.get("ax", .5), "ay": it.get("ay", .5), "z": it.get("z", 1.0)}), li, 0, w, h)
            if it.get("look"):
                im = PE.grade(im, it["look"])
            if out:
                im = PE.grade(im, {"stops": [[0, "#7d0f22"], [.55, "#d9596c"], [1, "#fbeef0"]]})
                im[_campo(h, w, .05 * U, 60 + n, 3) > .35] = papel
            if ap:
                im = cv2.convertScaleAbs(im, alpha=1 - ap)
            sg = it.get("sesgo", 0)
            q = 1 - li / float(sg) if sg and li < sg else 0
            x, y = lleva(it["x"] * W, it["y"] * H)
            dx, alt = .62 * q * h, h * (1 - .42 * q)
            esq = np.float32([[dx, h / 2.0 - alt / 2], [w + dx, h / 2.0 - alt / 2], [w - dx * .2, h / 2.0 + alt / 2], [-dx * .2, h / 2.0 + alt / 2]])
            c2, s2 = math.cos(math.radians(rot + it.get("rot", 0))), math.sin(math.radians(rot + it.get("rot", 0)))
            Q = np.float32([[x + c2 * a - s2 * b2, y + s2 * a + c2 * b2] for a, b2 in esq])
            Mt = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), Q)
            x0, y0 = int(max(Q[:, 0].min() - 1, 0)), int(max(Q[:, 1].min() - 1, 0))
            x1, y1 = int(min(Q[:, 0].max() + 2, W)), int(min(Q[:, 1].max() + 2, H))
            if x1 > x0 and y1 > y0:
                T = np.float64([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]) @ Mt
                c3 = cv2.warpPerspective(im, T, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                mk = _bgr(cv2.warpPerspective(np.full((h, w), 255, np.uint8), T, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR))
                roi = f[y0:y1, x0:x1]
                f[y0:y1, x0:x1] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(mk), scale=1 / 255), cv2.multiply(c3, mk, scale=1 / 255))
        elif t == "linea":                                               # rayita que cruza: da pulso entre golpe y golpe
            q = li / float(max(it.get("frames", 6) - 1, 1))
            if q <= 1:
                a, e = np.float64(it["de"]) * [W, H], np.float64(it["a"]) * [W, H]
                d = (e - a) / (np.hypot(*(e - a)) + 1e-6)
                c = a + (e - a) * q
                L = it.get("largo", .042) * U * .9
                nor = np.array([-d[1], d[0]]) * L * .07
                q3 = np.float64([c - d * L, c + nor, c + d * L])
                tt = np.linspace(0, 1, 14)[:, None]
                cur = (1 - tt) ** 2 * q3[0] + 2 * tt * (1 - tt) * q3[1] + tt ** 2 * q3[2]
                cv2.polylines(f, [np.round(cur * 8).astype(np.int32)], False, PE.hex2bgr(s.get("tinta_color", ROJO) if out else it.get("color", "#000000")),
                              max(1, int(round(.0032 * U))), cv2.LINE_AA, 3)
    for t in s.get("textos", []):
        _escribe(f, t, i, W, H)
    return f

# ----------------------------------------------------------------------------- 5 · tiza y contornos
def _contorno(R, q, W, H):
    """El borde de una persona filmada como un solo trazo abierto, de abajo a la izquierda a abajo a la derecha. q: mate, in, enc, cam."""
    def hacer():
        m = _gris(R.source(q["mate"]).frame(q.get("in", 0)))
        sh, sw = m.shape[:2]
        enc = q.get("enc") or _cubre(sw, sh, W, H)
        A = _alfa_capa(m, _camara(q.get("camara", {}), q.get("p", 0.0), W, H) @ _encuadre(enc, sw, sh, W, H), W, H, False)
        cs, _ = cv2.findContours((cv2.GaussianBlur(A, (0, 0), .003 * min(W, H)) > 128).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
        den = (c[:, 0] > 2) & (c[:, 0] < W - 3) & (c[:, 1] > 2) & (c[:, 1] < H - 3)
        n = len(c)
        mejor, j = (0, 0), 0
        dd = np.concatenate([den, den])
        while j < 2 * n:                                                # el tramo más largo que no toca la orilla
            if dd[j]:
                e = j
                while e < 2 * n and dd[e] and e - j < n:
                    e += 1
                if e - j > mejor[1] - mejor[0]:
                    mejor = (j, e)
                j = e
            j += 1
        c = np.concatenate([c, c])[mejor[0]:mejor[1]]
        if c[0, 0] > c[-1, 0]:
            c = c[::-1]
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        t = np.linspace(0, d[-1], 460)
        return _alisa(np.stack([np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])], 1), 2.2)
    return _guarda(("cont", q["mate"], q.get("in", 0), str(q.get("enc")), str(q.get("camara")), W, H), hacer)

def _ruta(R, g, W, H):
    """Puntos del trazo: contorno de una persona, puntos sueltos o un lazo con espiral."""
    if g.get("mate"):
        return _contorno(R, g, W, H)
    U = min(W, H)
    pts = np.float64(g.get("pts", [[-.05, .95], [.10, .62], [.28, .30], [.50, .16], [.72, .24], [.82, .50], [.70, .74], [.46, .82], [.26, .70], [.24, .46], [.40, .30], [.60, .34], [.70, .52], [.58, .66], [.42, .64]])) * [W, H]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    t = np.linspace(0, d[-1], 520)
    return _alisa(np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1), g.get("alisa", 14))

def _tiza(f, pts, color, g, paso, U, alpha=1.0):
    """Banda de tiza hecha de escamas: el color cambia a lo largo (de casi negro a casi blanco) y el filo se desmorona."""
    H, W = f.shape[:2]
    if len(pts) < 3:
        return
    x0, y0 = int(max(pts[:, 0].min() - 3 * g, 0)), int(max(pts[:, 1].min() - 3 * g, 0))
    x1, y1 = int(min(pts[:, 0].max() + 3 * g, W)), int(min(pts[:, 1].max() + 3 * g, H))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    h, w = y1 - y0, x1 - x0
    m, tono = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)
    q = np.round((pts - [x0, y0]) * 8).astype(np.int32)
    rng = np.random.default_rng(8)
    n = len(pts)
    a = _alisa(rng.normal(0, 1, 560), 13)[:, 0]
    b = _alisa(rng.normal(0, 1, 560), 5)[:, 0]
    a = np.clip(.47 + a / (a.std() + 1e-6) * .17 + b / (b.std() + 1e-6) * .08, .06, .97)
    an = .78 + .30 * np.sin(np.arange(n) * .05 + 1) + .16 * np.sin(np.arange(n) * .013)
    for j in range(0, n - 1, 2):
        punta = min(1.0, (n - 1 - j) / 9.0 + .25)
        cv2.polylines(m, [q[j:j + 4]], False, 255, max(1, int(g * an[j] * punta)), cv2.LINE_8, 3)
        cv2.polylines(tono, [q[j:j + 4]], False, float(a[j] * 255), int(g * 2.6), cv2.LINE_8, 3)
    ox = (paso * 37) % 61
    def ca(cel, sem, oc, per, an_):
        return np.roll(_campo(H, W, cel, sem, oc, per, an_), ox, 1)[y0:y1, x0:x1]
    esc = ca(.0095 * U, 701, 3, .8, (.62, 1.5))
    dx, dy = ca(.020 * U, 703, 3, .7, (1, 1)) * g * .62, ca(.017 * U, 704, 3, .7, (1, 1)) * g * 1.05
    sua = cv2.GaussianBlur(m, (0, 0), max(.8, g * .30)).astype(np.float32) / 255
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    sua = cv2.remap(sua, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    k = np.clip((sua * 1.75 - .74 + esc * .62) * 5, 0, 1)
    tn = np.clip(cv2.GaussianBlur(tono, (0, 0), g * .35).astype(np.float32) + esc * 34 + ca(.006 * U, 705, 2, .6, (1, 1)) * 26, 0, 255).astype(np.uint8)
    def tinte():
        base = np.float32(PE.hex2bgr(color))
        ps = [(0, base * .13), (.22, base * .42), (.46, base), (.70, base * .62 + 255 * .30), (.88, base * .30 + 255 * .62), (1, base * .08 + 255 * .90)]
        return np.stack([np.interp(np.linspace(0, 1, 256), [q_[0] for q_ in ps], [q_[1][c] for q_ in ps]) for c in range(3)], -1).clip(0, 255).astype(np.uint8).reshape(256, 1, 3)
    col = cv2.LUT(_bgr(tn), _guarda(("tinte", color), tinte))
    k8 = _bgr((k * 255 * alpha).astype(np.uint8))
    roi = f[y0:y1, x0:x1]
    f[y0:y1, x0:x1] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(k8), scale=1 / 255), cv2.multiply(col, k8, scale=1 / 255))

def _dibuja_tiza(R, f, g, i, W, H):
    li = i - g.get("start", 0)
    if li < 0 or (g.get("dur") and li >= g["dur"]):
        return
    U = min(W, H)
    pts = _ruta(R, g, W, H)
    q = min(1.0, (li + 1) / float(max(g.get("frames", 17), 1)))
    q = q ** g.get("curva", .92)
    _tiza(f, pts[:max(3, int(len(pts) * q))], g.get("color", ROJO), g.get("grosor", .030) * U, i // 2, U, g.get("alpha", 1.0))

def tp_tiza(R, s, i, k):
    """trazo {mate, in, enc | pts, frames, color, grosor}. Fondo: color liso, o una toma {src, in, enc} en blanco y negro con grano (bn).
    Sin trazo es una toma con encuadre propio: orilla "negro" y funde {arriba: [a, b], abajo: [a, b]} para que no se note dónde acaba."""
    W, H = R.W, R.H
    if s.get("toma"):
        ne = s.get("orilla") == "negro"
        f = _toma(R, s["toma"], i, i / float(max(s["dur"] - 1, 1)), W, H, s.get("camara"), cv2.BORDER_CONSTANT if ne else cv2.BORDER_REFLECT_101, (0, 0, 0))
        for lado, (a, b) in s.get("funde", {}).items():                # se apaga hacia arriba o hacia abajo: [sigue negro hasta, ya se ve en]
            y = np.linspace(0, 1, H, dtype=np.float32) if lado == "arriba" else np.linspace(1, 0, H, dtype=np.float32)
            q = np.clip((y - a) / max(b - a, 1e-3), 0, 1)
            f = cv2.multiply(f, _bgr(np.repeat((q * q * (3 - 2 * q) * 255).astype(np.uint8)[:, None], W, 1)), scale=1 / 255)
        if s.get("bn", True):
            c = s.get("niveles", [14, 212])
            g = cv2.LUT(_gris(f), _guarda(("nivt", str(c)), lambda: _curva([(0, 0), (c[0], 0), ((c[0] + c[1]) / 2, 118), (c[1], 250), (255, 255)])))
            f = _papel(_grano_duro(g, s.get("grano", .42), i + k, min(W, H)), "#f7f2f5")
    else:
        f = np.empty((H, W, 3), np.uint8)
        f[:] = PE.hex2bgr(s.get("color", "#000000"))
    for g in s.get("trazos", [s["trazo"]] if s.get("trazo") else []):
        _dibuja_tiza(R, f, g, i, W, H)
    for t in s.get("textos", []):
        _escribe(f, t, i, W, H)
    return f

def gfx_tiza(frame, g, lf, W, H, seed, R):
    _dibuja_tiza(R, frame, dict(g, start=0, dur=None), lf + g.get("desde", 0), W, H)

def gfx_maquina(frame, g, lf, W, H, seed, R):
    _escribe(frame, dict(g, start=0, dur=None), lf, W, H)

# ----------------------------------------------------------------------------- 6 · hojas arrugadas
def _hoja(R, it, n, W, H):
    """Una hoja con su dibujo, arrugada de verdad (relieve de papel real, CC0) y con la orilla ondulada. Devuelve BGRA."""
    def hacer():
        U = min(W, H)
        w = int(it.get("w", .30) * U)
        h = int(w * it.get("ar", 1.12))
        rng = np.random.default_rng(300 + it.get("seed", n))
        v = np.full((h, w), 255, np.uint8)
        if it.get("src"):
            mg = int(w * it.get("margen", .09))
            im = _toma(R, dict(it, enc=it.get("enc") or {"ax": it.get("ax", .5), "ay": it.get("ay", .5), "z": it.get("z", 1.0)}), 0, 0, w - 2 * mg, h - 2 * mg)
            g = _gris(im)
            if it.get("mate"):
                mt = _gris(_toma(R, dict(it, src=it["mate"], enc=it.get("enc") or {"ax": it.get("ax", .5), "ay": it.get("ay", .5), "z": it.get("z", 1.0)}), 0, 0, w - 2 * mg, h - 2 * mg))
                g = cv2.max(g, cv2.bitwise_not(mt))
            if it.get("modo", "grabado") == "grabado":
                c = it.get("niveles", [10, 205])
                g = cv2.LUT(g, _curva([(0, 0), (c[0], 0), (c[1], 255), (255, 255)]))
                g = _xilo(g, w * 1.9, it.get("n0", .28), it.get("n1", .55), it.get("det", .45), it.get("sg", .08), 2 + n)
            else:
                g = cv2.LUT(g, _curva([(0, 8), (40, 20), (130, 120), (215, 226), (255, 240)]))
            v[mg:h - mg, mg:w - mg] = g
        if False and it.get("tacha"):                                             # el intento que no salió: rayado encima
            c = np.float64(it.get("tacha_en", [.5, .45])) * [w, h]
            m = np.zeros((h, w), np.uint8)
            for _ in range(int(it["tacha"])):
                a0, L = rng.normal(-.55, .16), w * rng.uniform(.20, .34)
                p0 = c + rng.normal(0, .05 * w, 2)
                P = [p0 + [math.cos(a0) * L * (1 if j % 2 else -1) * rng.uniform(.75, 1.1) + rng.normal(0, .03 * w), math.sin(a0) * L * (1 if j % 2 else -1) + (j - 5) * .038 * w] for j in range(11)]
                P = np.float64(P)
                d = np.linspace(0, len(P) - 1, 160)
                Q = _alisa(np.stack([np.interp(d, np.arange(len(P)), P[:, 0]), np.interp(d, np.arange(len(P)), P[:, 1])], 1), 2.6)
                cv2.polylines(m, [np.round(Q * 8).astype(np.int32)], False, 255, max(2, int(w * .013)), cv2.LINE_AA, 3)
            v = cv2.subtract(v, cv2.convertScaleAbs(m, alpha=.95))
        tx = _guarda(("papel", it.get("papel", "src/papel_arrugado.jpg")), lambda: _gris(R.source(it.get("papel", "src/papel_arrugado.jpg")).frame(0)))
        z = tx.shape[0] / float(it.get("escala", 1.25) * w)
        th, tw = min(tx.shape[0], int(h * z)), min(tx.shape[1], int(w * z))
        a, b = int(rng.integers(0, tx.shape[0] - th + 1)), int(rng.integers(0, tx.shape[1] - tw + 1))
        rel = cv2.resize(tx[a:a + th, b:b + tw], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 205.0
        o = 1 + (rel - 1) * it.get("relieve", 1.7)
        v = np.clip(v.astype(np.float32) * .90 * o + 6, 0, 246)
        col = np.stack([v * .965, v * .985, v], -1).clip(0, 255).astype(np.uint8)      # papel tibio
        pad = int(w * .07)
        q = cv2.copyMakeBorder(np.dstack([col, np.full((h, w), 255, np.uint8)]), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        hh, ww = q.shape[:2]
        def onda(sem):
            r2 = np.random.default_rng(sem)
            return cv2.resize(r2.normal(0, 1, (6, 6)).astype(np.float32), (ww, hh), interpolation=cv2.INTER_CUBIC) * pad * .20
        xx, yy = np.meshgrid(np.arange(ww, dtype=np.float32), np.arange(hh, dtype=np.float32))
        return cv2.remap(q, xx + onda(400 + n), yy + onda(500 + n), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return _guarda(("hoja", str(sorted((k, str(v)) for k, v in it.items() if k not in ("x", "y", "rot"))), n, W, H), hacer)

def tp_papel(R, s, i, k):
    """hojas: [{src, in, ax, ay, z, modo (grabado|foto), x, y (centro), w (sobre el lado corto), ar, rot, tacha}], fondo, rejilla {text, x, y, cols,
    rows, size, color, rot}: la palabra repetida, más viva de un lado."""
    W, H = R.W, R.H
    U = min(W, H)
    f = np.empty((H, W, 3), np.uint8)
    f[:] = PE.hex2bgr(s.get("fondo", "#000000"))
    q = s.get("rejilla")
    if q:
        px = q.get("size", .085) * U
        m, xs, base, mg = _renglon(q["text"], q.get("font", "sans"), px, .01)
        a = math.radians(q.get("rot", 0))
        for c in range(q.get("cols", 2)):
            for r in range(q.get("rows", 5)):
                u, v = c * (xs[-1] + px * .30), r * px * .98
                x, y = q.get("x", .7) * W + math.cos(a) * u - math.sin(a) * v, q.get("y", .1) * H + math.sin(a) * u + math.cos(a) * v
                _pega_mascara(f, m, x - mg, y - base, q.get("color", "#f80007"), (.30 + .70 * c / max(q.get("cols", 2) - 1, 1)) * (1 - .10 * r), q.get("rot", 0))
    for n, it in enumerate(s.get("hojas", [])):
        im = _hoja(R, it, n, W, H)
        h, w = im.shape[:2]
        c, s_ = math.cos(math.radians(it.get("rot", 0))), math.sin(math.radians(it.get("rot", 0)))
        x, y = it.get("x", .5) * W, it.get("y", .5) * H
        M = np.float32([[c, -s_, x - c * w / 2 + s_ * h / 2], [s_, c, y - s_ * w / 2 - c * h / 2]])
        cap = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        al = cap[..., 3]
        if s.get("fondo", "#000000") != "#000000" or n:                   # sombra corta sobre lo que haya debajo
            so = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, .004 * U], [0, 1, .008 * U]]), (W, H)), (0, 0), .008 * U)
            f = cv2.multiply(f, _bgr(cv2.bitwise_not(cv2.convertScaleAbs(so, alpha=.42))), scale=1 / 255)
        a3 = _bgr(al)
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255), cv2.multiply(cap[..., :3], a3, scale=1 / 255))
    return f

# ----------------------------------------------------------------------------- 7 · forma roja recortada
def tp_recorte(R, s, i, k):
    """toma {src, in, enc}, mate (persona que va adelante), stops (etalonaje). forma {pts: [[x, y]…] en fracción de la TOMA, o [inicio, fin] si la
    cámara se mueve; color, cada, rejas {largo, ancho: por dónde pasan las barras (0–1), grueso, grueso2}}: el recorte salta cada `cada` cuadros y su orilla blanca se deshilacha de un lado distinto. textos."""
    W, H = R.W, R.H
    U, dur = min(W, H), s["dur"]
    p = i / float(max(dur - 1, 1))
    v = s["toma"]
    f = _toma(R, v, i, p, W, H, s.get("camara"))
    f = PE.grade(f, {"stops": s.get("stops", [[0, "#040405"], [.30, "#1b2022"], [.62, "#5c6666"], [1, "#d4dad7"]]), "mix": s.get("mezcla", .86), "gamma": s.get("gamma", 1.12)})
    f = np.ascontiguousarray(f)
    base = f.copy()
    q = s["forma"]
    im = _lee(R, v, i)
    sh, sw = im.shape[:2]
    e = v.get("enc")
    e = e if e and "w" in e else _cubre(sw, sh, W, H, (e or {}).get("ax", .5), (e or {}).get("ay", .5), (e or {}).get("z", 1.0))
    M = _camara(s.get("camara", {}), p, W, H) @ _encuadre(e, sw, sh, W, H)
    P = q["pts"]
    P = np.float64(P[0]) * (1 - p) + np.float64(P[1]) * p if np.ndim(P) == 3 else np.float64(P)
    P = (np.c_[P * [sw, sh], np.ones(len(P))] @ M.T)[:, :2]
    paso = i // q.get("cada", 2)
    rng = np.random.default_rng(100 + paso)
    P = P + rng.normal(0, .0034 * U, P.shape) + rng.normal(0, .003 * U, 2)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(P * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    hueco = np.zeros((H, W), np.uint8)                              # rejas: las barras de la ventana parten el rayo en vidrios
    rj = q.get("rejas")
    if rj and len(P) == 4:
        A0, B0, B1, A1 = P                                          # P va: arriba izq, arriba der, abajo der, abajo izq
        pt = lambda u, w_: (A0 * (1 - u) + B0 * u) * (1 - w_) + (A1 * (1 - u) + B1 * u) * w_
        gr = rj.get("grueso", .10) / 2
        barras = [[pt(u - gr, -.1), pt(u + gr, -.1), pt(u + gr, 1.1), pt(u - gr, 1.1)] for u in rj.get("largo", [.5])]
        barras += [[pt(-.2, w_ - g2), pt(1.2, w_ - g2), pt(1.2, w_ + g2), pt(-.2, w_ + g2)] for w_ in rj.get("ancho", []) for g2 in [rj.get("grueso2", .02) / 2]]
        for b in barras:
            cv2.fillPoly(hueco, [np.round(np.float64(b) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    m = cv2.subtract(m, hueco)
    lum = _gris(base).astype(np.float32) / 255
    tx = 1 + _campo(H, W, .0045 * U, 720, 2, .7) * .060 + _campo(H, W, .16 * U, 721, 3) * .055
    c = np.float32(PE.hex2bgr(q.get("color", "#c36c60")))
    cap = np.clip(c[None, None] * (tx * (.90 + .16 * lum))[..., None], 0, 255).astype(np.uint8)
    m3 = _bgr(cv2.convertScaleAbs(m, alpha=q.get("alpha", .95)))
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(cap, m3, scale=1 / 255))
    # orilla: hilo blanco en todos los lados; de uno o dos, desgarrado
    ori = np.zeros((H, W), np.uint8)
    n = len(P)
    largos = np.hypot(*(np.roll(P, -1, 0) - P).T)
    lados = np.argsort(-largos)[:2]
    roto = [int(lados[paso % 2])] + ([int(lados[(paso + 1) % 2])] if paso % 3 == 0 else [])
    for j in range(n):
        a, b = np.round(P[j] * 8).astype(np.int32), np.round(P[(j + 1) % n] * 8).astype(np.int32)
        cv2.line(ori, tuple(int(z) for z in a), tuple(int(z) for z in b), 255 if j in roto else 120, max(1, int(U * (.0052 if j in roto else .0018))), cv2.LINE_AA, 3)
    des = np.zeros((H, W), np.uint8)
    for j in roto:
        a, b = np.round(P[j] * 8).astype(np.int32), np.round(P[(j + 1) % n] * 8).astype(np.int32)
        cv2.line(des, tuple(int(z) for z in a), tuple(int(z) for z in b), 255, max(2, int(U * .013)), cv2.LINE_AA, 3)
    fl = np.roll(_campo(H, W, .010 * U, 724, 4, .72, (1.5, .7)), paso * 53, 0)
    des = cv2.remap(des, _rejilla(H, W)[0] + fl * .040 * U, _rejilla(H, W)[1] + np.roll(fl, 211, 1) * .012 * U, cv2.INTER_LINEAR)
    des[np.roll(fl, 97, 1) < .12] = 0
    des, ori = cv2.subtract(des, hueco), cv2.subtract(ori, hueco)
    o3 = _bgr(cv2.max(ori, des))
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(o3), scale=1 / 255), cv2.multiply(np.full_like(f, 246), o3, scale=1 / 255))
    if s.get("mate"):
        A = _gris(_toma(R, dict(v, src=s["mate"]), i, p, W, H, s.get("camara"), cv2.BORDER_REPLICATE))
        A = _bgr(cv2.LUT(A, _guarda(("mt",), lambda: _curva([(0, 0), (70, 0), (180, 255), (255, 255)]))))
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(A), scale=1 / 255), cv2.multiply(base, A, scale=1 / 255))
    px = max(1, int(round(U / 1080.0 * 1.5)))
    f = cv2.addWeighted(f, 1, _bgr(_ruido(H, W, i, px)), s.get("grano", .06), -128 * s.get("grano", .06))
    for t in s.get("textos", []):
        _escribe(f, t, i, W, H)
    return f

# ----------------------------------------------------------------------------- 8 · frase que se cierra en anillo
def _plano_de(R, g):
    n = 0
    for k, s in enumerate(R.shots):
        if g < n + s["dur"]:
            return k, g - n
        n += s["dur"]
    return len(R.shots) - 1, R.shots[-1]["dur"] - 1

def _tira(R, s, W, H):
    """La frase en una tira larga, con los propios planos del video como miniaturas montadas en la altura de la x."""
    def hacer():
        U = min(W, H)
        px = s.get("size", .40) * U
        m, xs, base, mg = _renglon(s["text"], s.get("font", "serif_g"), px, s.get("tracking", -.012))
        mh, mw = int(s.get("mini", .125) * U), int(s.get("mini", .125) * U * 16 / 9.0)
        xalt = int(px * .43)                                            # altura de la x
        top = max(int(mh * 1.05 - (base - xalt - m.shape[0] * 0)), 0) + 4
        Ht = m.shape[0] + top + 4
        tira = np.full((Ht, m.shape[1], 3), 255, np.uint8)
        tira[top:top + m.shape[0]] = _bgr(cv2.bitwise_not(m))
        vb = top + base
        minis = s.get("minis", [])
        paso = mw + max(3, int(.0055 * U))
        yb = vb - xalt + int(px * .085)                                  # muerden un poco las minúsculas
        for j in range(int(m.shape[1] / paso) + 1 if minis else 0):
            q = minis[j % len(minis)]
            def mini(q=q):
                if isinstance(q, dict):
                    return _toma(R, dict(q, enc={"ax": q.get("ax", .5), "ay": q.get("ay", .5), "z": q.get("z", 1)}), 0, 0, mw, mh)
                k, li = _plano_de(R, q)
                fr = R.shot(k, li)
                h, w = fr.shape[:2]
                hh = min(h, int(w * mh / float(mw)))
                a = int((h - hh) * s.get("mini_y", .5))
                return cv2.resize(fr[a:a + hh], (mw, mh), interpolation=cv2.INTER_AREA)
            im = _guarda(("mini", str(q), mw, mh, W, H), mini)
            x0 = mg + j * paso
            x1 = min(x0 + mw, m.shape[1])
            if x1 > x0 and yb - mh >= 0:
                tira[yb - mh:yb, x0:x1] = im[:, :x1 - x0]
        return tira, [mg + x for x in xs], vb, paso, mg
    return _guarda(("tira", s["text"], s.get("size"), str(s.get("minis")), W, H), hacer, 400)

def tp_texto_curvo(R, s, i, k):
    """text, size (cuerpo sobre el lado corto), minis (cuadros del propio video, por número global), cps, y [renglón, centro del anillo], dobla
    [a, b], gira_desde, giro (grados por cuadro), inclina, onda_desde, fin [jirones, polvo], radio (línea base, sobre el lado corto)."""
    W, H = R.W, R.H
    U, dur = min(W, H), s["dur"]
    tira, xs, vb, paso, mg = _tira(R, s, W, H)
    n = min(len(s["text"]), int(i * s.get("cps", .5)) + 1)
    uh = xs[n]
    t = tira
    if n < len(s["text"]):
        t = tira.copy()
        xa = s.get("size", .40) * U * .43
        yb = int(vb - xa)
        t[max(yb - 2, 0):, int(uh):] = 255
        nm = mg + (int((uh - mg) / paso + .55)) * paso
        t[:int(yb + s.get("size", .40) * U * .087), int(nm):] = 255
    da, db = s.get("dobla", [18, 56])
    q = _suave((i - da) / float(max(db - da, 1)))
    Rf = s.get("radio", .47) * U
    Rr = 1.0 / max(q ** 2.2 / Rf, 1e-6)
    xh = min(s.get("x0", .26) * W + (uh - mg), s.get("x_tope", .94) * W)
    uc = uh - (xh - W / 2.0) * (1 - q) - q * (math.pi * Rf * .92)
    yc = s.get("y", [.70, .5])
    yb = yc[0] * H * (1 - q) + (yc[1] * H + Rf) * q
    cx, cyc = W / 2.0, yb - Rr
    gd = s.get("gira_desde", 50)
    vel = s.get("giro", 13) * min(1.0, max(0, i - gd) / 8.0)
    giro = math.radians(s.get("giro", 13)) * (max(0, i - gd) - 4 * (1 - math.exp(-max(0, i - gd) / 4.0)))
    inc = math.radians(s.get("inclina", -8)) * math.sin(math.pi * min(1, max(0, (i - da + 6) / float(db - da + 6))))
    xx, yy = _rejilla(H, W)
    ci, si = math.cos(inc), math.sin(inc)
    ex, ey = xx - cx, yy - yb
    dx, dy = ci * ex - si * ey, si * ex + ci * ey + (yb - cyc)
    r = cv2.magnitude(dx, dy)
    phi = cv2.phase(dy, dx)
    phi = np.where(phi > math.pi, phi - 2 * math.pi, phi)
    if giro:
        phi = np.mod(phi + giro + math.pi, 2 * math.pi) - math.pi
    mu, mv = (uc + Rr * phi).astype(np.float32), (r - Rr + vb).astype(np.float32)
    f = cv2.remap(t, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
    if q < .35:
        f = PE.dir_blur(f, int(s.get("barrido", .013) * U * (1 - q * 2)), 0)
    elif vel > 2:
        for pasos, paso in ((4, vel * .95 / 16.0), (4, vel * .95 / 4.0)):       # 16 copias con 8 giros: sin escalones
            acc = np.zeros(f.shape, np.float32)
            for j in range(pasos):
                Mg = cv2.getRotationMatrix2D((cx, cyc), paso * (j - (pasos - 1) / 2.0), 1)
                cv2.accumulate(cv2.warpAffine(f, Mg, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255)), acc)
            f = cv2.convertScaleAbs(acc, alpha=1.0 / pasos)
    od, fin = s.get("onda_desde", dur - 14), s.get("fin", [dur - 5, dur - 2])
    if i >= od:                                                          # se ondula, se hace jirones y acaba en polvo
        a = min(1.0, (i - od + 1) / float(max(fin[0] - od, 1)))
        cel = (.30 * (1 - a) + .055 * a) * U
        f = _turbulencia(f, (.022 + .070 * a) * U, i * .30, 750, cel, 3 + int(2 * a), .55, (1, 1), (1, 1), cv2.BORDER_CONSTANT, (255, 255, 255))
    if i >= fin[0]:
        xr = np.abs(cv2.magnitude(xx - cx, yy - cyc) - Rf * .87) / U
        b = (i - fin[0] + 1) / float(max(fin[1] - fin[0], 1))
        if i < fin[1]:
            esc = _vivo(H, W, i * .5, .028 * U, 760, 5, .68, (1.3, .8))
            banda = xr + esc * .032
            tono = 118 + _campo(H, W, .13 * U, 762, 4) * 95 + (cv2.magnitude(xx - cx, yy - cyc) / Rf - .87) * -260
            v = np.where(banda < .070 - .012 * b, np.clip(tono, 6, 214), 255).astype(np.uint8)
            g = cv2.addWeighted(_gris(f), max(0, 1 - b * 1.3), np.full((H, W), 255, np.uint8), min(1, b * 1.3), 0)
            f = _bgr(cv2.min(g, v))
        else:
            px = max(1, int(round(U / 1080.0 * 1.8)))
            v = np.full((H, W), 255, np.uint8)
            v[(_ruido(H, W, i, px) < 26) & (xr + _campo(H, W, .02 * U, 764, 2) * .008 < .072)] = 60
            f = _bgr(v)
    return cv2.LUT(f, _guarda(("lutp", BLANCO), lambda: np.stack([np.arange(256) * c / 255.0 for c in PE.hex2bgr(BLANCO)], -1).astype(np.uint8).reshape(256, 1, 3)))

SHOTS = {"tp_enjambre": tp_enjambre, "tp_tinta": tp_tinta, "tp_disolucion": tp_disolucion, "tp_collage": tp_collage, "tp_papel": tp_papel,
         "tp_tiza": tp_tiza, "tp_recorte": tp_recorte, "tp_texto_curvo": tp_texto_curvo}
GFX = {"tp_tiza": gfx_tiza, "tp_maquina": gfx_maquina}
TRANS = {"tp_liquido": tr_liquido}
POST = {}
