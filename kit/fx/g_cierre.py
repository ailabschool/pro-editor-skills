"""Plugin g_cierre: tramo 60.375-75.708 s del original (cuadros 1449-1816), el cierre.

Escenas generadas por código (SHOTS), gráficos (GFX), una transición (TRANS) y un efecto por plano (POST).
Todas las medidas vienen de references/DgseSddIpQy/segmentos/seg5.md y de cuadros del original a tamaño real.
Todo el contenido es propio: ni personas, ni marcas, ni el logotipo del original (el cierre usa una marca
"Ai" naranja #ff7a1a con el texto "AI Lab School").

PE = módulo proedit (lo inyecta el motor).
"""
import math, random
import numpy as np, cv2

_cache = {}


# ----------------------------------------------------------------------------- utilidades internas
def _noise(seed, W, H, cell, octaves=3):
    """Ruido de baja frecuencia (suma de octavas de valores aleatorios reescalados), 0..1, cacheado."""
    key = ("n", seed, W, H, cell, octaves)
    if key in _cache:
        return _cache[key]
    rng = np.random.default_rng(seed)
    acc = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(int(cell / 2 ** o), 2)
        g = rng.random((H // c + 3, W // c + 3)).astype(np.float32)
        acc += amp * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= .5
    acc /= tot
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    _cache[key] = acc
    return acc


def _lut(stops):
    key = ("lut", tuple(map(tuple, stops)))
    if key not in _cache:
        _cache[key] = PE.build_lut(stops)
    return _cache[key]


def _colorize(v, stops):
    """v float 0..1 (H,W) -> BGR uint8 por paradas de color."""
    g = np.clip(v * 255, 0, 255).astype(np.uint8)
    return cv2.LUT(cv2.merge([g, g, g]), _lut(stops))


def _oval_mask(W, H, ax, ay, feather):
    key = ("oval", W, H, ax, ay, feather)
    if key not in _cache:
        m = np.zeros((H, W), np.uint8)
        cv2.ellipse(m, (W // 2, H // 2), (int(W * ax / 2), int(H * ay / 2)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), feather)
        _cache[key] = cv2.merge([m, m, m])
    return _cache[key]


def _rot_rect(img, cx, cy, length, thick, ang, color, alpha=1.0):
    """Rectángulo girado (ang en grados, eje largo) con suavizado, mezclado con alpha."""
    box = cv2.boxPoints(((cx, cy), (length, thick), ang)).astype(np.float32)
    if alpha >= 1:
        cv2.fillConvexPoly(img, (box * 16).astype(np.int32), color, cv2.LINE_AA, 4)
        return
    ov = img.copy()
    cv2.fillConvexPoly(ov, (box * 16).astype(np.int32), color, cv2.LINE_AA, 4)
    cv2.addWeighted(ov, alpha, img, 1 - alpha, 0, img)


def _mono(img, text, x, y, px, color, alpha):
    rg = PE.text_rgba(text, px, "Medium", color, 0.0) if False else None
    im = PE.Image.fromarray(img)
    d = PE.ImageDraw.Draw(im, "RGBA")
    c = color.lstrip("#")
    d.text((x, y), text, font=PE.mono_font(px), fill=(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(255 * alpha)))
    img[:] = np.asarray(im)


# ----------------------------------------------------------------------------- 1. insertos abstractos
def inserto_abstracto(R, s, i, k):
    """Insertos de 1-2 cuadros entre planos (60.375 s f1449-1451 y 61.667 s f1480-1481).
    variant "rosa":    textura orgánica rosa/roja con estallido blanco a la izquierda; luma media 67 (#503a3f).
    variant "moteado": moteado rosa/gris tipo quemadura de película, más oscuro (#2c2427), blob blanco suave.
    variant "rojo":    macro rojo de bloques (circuito) con barrido diagonal ~30°, 20-40 px; #341519 -> #1e0b0f.
    Cada cuadro usa otro desplazamiento del mismo campo (como dos offsets del mismo clip)."""
    W, H = R.W, R.H
    v = s.get("variant", "rosa")
    sm = (W // 4, H // 4)
    if v == "rosa":
        n = _noise(11, sm[0], sm[1], 60, 4)
        sp = _noise(12, sm[0], sm[1], 8, 2)
        val = np.clip(n * .8 + sp * .35 - .1, 0, 1)
        f = _colorize(val, [[0, "#0d0508"], [.4, "#4a1a28"], [.62, "#a8384e"], [.8, "#d68a98"], [1, "#f4e6ea"]])
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        burst = np.zeros((H, W), np.float32)
        cv2.circle(burst, (int(W * .06), int(H * .52)), int(H * .3), 1.0, -1)
        burst = cv2.GaussianBlur(burst, (0, 0), H * .09)
        f = (f * (1 - burst[..., None] * .9) + np.array([236, 232, 205], np.float32) * burst[..., None] * .9).astype(np.uint8)
    elif v == "moteado":
        n = _noise(21 + i, sm[0], sm[1], 40, 3)
        sp = _noise(22 + i, sm[0], sm[1], 4, 2)
        val = np.clip(n * .5 + cv2.GaussianBlur((sp > .6).astype(np.float32), (0, 0), 1.5) * .3 * n + .02, 0, 1)
        f = _colorize(val, [[0, "#0b0809"], [.35, "#2a1e22"], [.6, "#6e4d5a"], [.85, "#c79aa8"], [1, "#efe2e6"]])
        f = cv2.GaussianBlur(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 2)
        burst = np.zeros((H, W), np.float32)
        cv2.ellipse(burst, (int(W * .13), int(H * .42)), (int(H * .22), int(H * .4)), 15, 0, 360, 1.0, -1)
        burst = cv2.GaussianBlur(burst, (0, 0), H * .06) * cv2.resize((sp > .45).astype(np.float32), (W, H))
        burst = cv2.GaussianBlur(burst.astype(np.float32), (0, 0), 3)
        f = (f * (1 - burst[..., None] * .75) + 220 * burst[..., None] * .75).astype(np.uint8)
    else:  # rojo con barrido diagonal
        rnd = random.Random(31 + i)
        f = np.zeros((H, W, 3), np.uint8)
        f[:] = (14, 6, 26)
        for _ in range(140):
            x, y = rnd.randint(-100, W), rnd.randint(-100, H)
            w, h = rnd.randint(30, 260), rnd.randint(30, 200)
            r = rnd.choice([(30, 22, 120), (50, 40, 190), (20, 12, 70), (80, 90, 230), (8, 4, 20)])
            cv2.rectangle(f, (x, y), (x + w, y + h), r, -1)
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H / 2), 35, 1.3), (W, H), borderMode=cv2.BORDER_REFLECT)
        n = _noise(33, sm[0], sm[1], 50, 3)
        f = (f * cv2.resize(n, (W, H))[..., None] * 1.6).clip(0, 255).astype(np.uint8)
        f = cv2.GaussianBlur(f, (0, 0), 6)
        f = PE.dir_blur(f, 60 if i == 0 else 45, -35)
        f = cv2.convertScaleAbs(f, alpha=1.0 if i == 0 else .62)
    return f


# ----------------------------------------------------------------------------- 2. anillo de archivo B/N con ojo de pez
def _ring(W, H, cx, cy, Rr, roll, tilt, ghost=0.0):
    f = np.zeros((H, W), np.uint8)
    def P(a, r):  # punto del anillo en elipse inclinada y girada
        x, y = r * math.cos(a) * tilt, r * math.sin(a)
        cr, sr = math.cos(roll), math.sin(roll)
        return (int((cx + x * cr - y * sr) * 4), int((cy + x * sr + y * cr) * 4))
    th = max(int(Rr * .11), 3)
    pts_o = np.array([P(a, Rr) for a in np.linspace(0, 2 * math.pi, 180)], np.int32)
    pts_i = np.array([P(a, Rr * .86) for a in np.linspace(0, 2 * math.pi, 180)], np.int32)
    cv2.polylines(f, [pts_o], True, 255, th, cv2.LINE_AA, 2)
    cv2.polylines(f, [pts_i], True, 200, max(th // 3, 2), cv2.LINE_AA, 2)
    # módulos: ventanas negras sobre el aro (textura de estación)
    for a in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        p = P(a, Rr * .97)
        cv2.circle(f, p, int(th * .55), 0, -1, cv2.LINE_AA, 2)
        cv2.rectangle(f, (p[0] - th * 3, p[1] - th * 3), (p[0] + th * 3, p[1] + th * 3), 255, max(th // 4, 1), cv2.LINE_AA, 2)
    # rayos y núcleo
    for a in (0.3, 0.3 + math.pi / 2, 0.3 + math.pi, 0.3 + 3 * math.pi / 2):
        cv2.line(f, P(a, Rr * .12), P(a, Rr * .86), 235, int(th * .9), cv2.LINE_AA, 2)
        cv2.line(f, P(a + .05, Rr * .2), P(a + .05, Rr * .8), 0, max(int(th * .2), 1), cv2.LINE_AA, 2)
    cv2.circle(f, P(0, 0), int(Rr * .14 * 4 / 4), 230, -1, cv2.LINE_AA)
    cv2.circle(f, P(0, 0), int(Rr * .07), 30, -1, cv2.LINE_AA)
    if ghost > 0:   # segunda rueda de la estación sobre el mismo eje (desplazada a la izquierda)
        M = np.float32([[1, 0, -Rr * .62 * math.cos(roll)], [0, 1, -Rr * .62 * math.sin(roll)]])
        f = cv2.max(f, cv2.convertScaleAbs(cv2.warpAffine(f, M, (W, H)), alpha=ghost))
    return f


def anillo_archivo(R, s, i, k):
    """Estación de anillo de archivo B/N (60.50-61.67 s, planos de 12 y 16 f).
    Medido: umbral de alto contraste (sombra #000005, altas #878784 tras el acabado), ojo de pez k1 ~ +0.15,
    viñeta ovalada negra que deja ~70 % de ancho x 90 % de alto, halo de 1-2 px.
    Parámetros del plano: cx/cy/R/roll (pares [ini, fin] en fracción de W/H y grados), tilt, ghost, ease."""
    W, H = R.W, R.H
    p = PE.EASE[s.get("ease", "linear")](PE.clamp(i / max(s["dur"] - 1, 1)))
    cx = PE.kf(s.get("cx", .5), p) * W
    cy = PE.kf(s.get("cy", .5), p) * H
    Rr = PE.kf(s.get("R", .6), p) * (H if PE.fmt(W, H) == "h" else PE.corto(W, H) * 1.25)   # vertical: radio sobre el ancho
    roll = math.radians(PE.kf(s.get("roll", 0), p))
    g = _ring(W, H, cx, cy, Rr, roll, s.get("tilt", .92), s.get("ghost", 0.0))
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    _, g = cv2.threshold(g, 110, 255, cv2.THRESH_BINARY)
    halo = cv2.GaussianBlur(g, (0, 0), 2.5)
    g = cv2.max(g, cv2.convertScaleAbs(halo, alpha=.5))
    f = _colorize(g.astype(np.float32) / 255, [[0, "#000005"], [1, "#a6a6a2"]])
    if s.get("mblur"):
        f = PE.dir_blur(f, s["mblur"], 0)
    f = PE.barrel(f, s.get("barrel", .15))
    f = cv2.multiply(f, _oval_mask(W, H, .72, .94, 40), scale=1 / 255)
    return f


# ----------------------------------------------------------------------------- 3. lanzamiento nocturno
def lanzamiento_nocturno(R, s, i, k):
    """Lanzamiento nocturno (62.79-63.38 s, 14 f): cohete diminuto con estallido de luz en estrella sobre casi negro.
    Medido: fondo #040609, núcleo #ffffff con caída azul fría #9fb8d0; el estallido está en (0.56 W, 0.47 H),
    ~130 px de radio con rayos largos; los rayos giran despacio. Fijo."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), (9, 6, 4), np.uint8)
    cx, cy = int(W * .565), int(H * .475)
    lay = np.zeros((H, W), np.float32)
    rnd = random.Random(5)
    for j in range(14):
        a = j * math.pi / 7 + rnd.uniform(-.15, .15) + i * .012
        L = rnd.uniform(30, 90) * (1.5 if j % 3 == 0 else 1)
        cv2.line(lay, (cx, cy), (int(cx + L * math.cos(a)), int(cy + L * math.sin(a))), rnd.uniform(.4, 1), 6, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 5)
    core = np.zeros((H, W), np.float32)
    cv2.circle(core, (cx, cy), 16, 1.0, -1, cv2.LINE_AA)
    core = cv2.GaussianBlur(core, (0, 0), 7) * 2.5
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (cx, cy), 45, 1.0, -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 50) * .5
    # estela tenue hacia abajo y cohete
    cv2.line(lay, (cx, cy), (cx - 6, cy + 120), .25, 4, cv2.LINE_AA)
    tot = np.clip(lay + core + glow, 0, 1.6)
    cold = np.array([208, 184, 159], np.float32)
    out = f.astype(np.float32) + tot[..., None] * cold
    out += np.clip(tot - .8, 0, 1)[..., None] * 255
    out = out.clip(0, 255).astype(np.uint8)
    cv2.line(out, (cx + 2, cy - 4), (cx + 4, cy - 34), (40, 46, 52), 4, cv2.LINE_AA)
    return out


# ----------------------------------------------------------------------------- 4. cajas de detección sobre multitud
def cajas_deteccion(frame, g, lf, W, H, seed, R):
    """GFX: ~70 cajas rojas de detección sobre la multitud desaturada (63.62-64.33 s).
    Medido: 60-80 rectángulos de 15-130 px, relleno #c84040 al 40-50 %, contorno 1 px rojo claro,
    líneas blancas finas de 1 px que unen algunas cajas (red). Cubren ~6.8 % del cuadro. Quietas respecto al material."""
    rnd = random.Random(g.get("seed", 7))
    n = g.get("n", 70)
    boxes = []
    cx, cy = W * .5, H * .52
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.uniform(0, 1)) * .44 * H
        x, y = cx + r * math.cos(a) * 1.25, cy + r * math.sin(a)
        if PE.fmt(W, H) != "h":                # vertical: la nube de cajas llena 0.9 W x 0.8 H
            x, y = cx + r / (.44 * H) * math.cos(a) * .45 * W, cy + r / (.44 * H) * math.sin(a) * .4 * H
        w = rnd.randint(22, 120); h = int(w * rnd.uniform(.7, 1.4))
        boxes.append((int(x - w / 2), int(y - h / 2), w, h))
    ov = frame.copy()
    for (x, y, w, h) in boxes:
        cv2.rectangle(ov, (x, y), (x + w, y + h), (64, 64, 200), -1)
    cv2.addWeighted(ov, g.get("alpha", .45), frame, 1 - g.get("alpha", .45), 0, frame)
    lines = frame.copy()
    for j in range(0, n - 1, 2):
        a, b = boxes[j], boxes[(j * 7 + 3) % n]
        cv2.line(lines, (a[0] + a[2] // 2, a[1] + a[3] // 2), (b[0] + b[2] // 2, b[1] + b[3] // 2), (230, 230, 230), 1, cv2.LINE_AA)
    for j in range(6):   # rayos largos hacia los bordes (como en el original)
        a = boxes[j]
        cv2.line(lines, (a[0], a[1]), (0 if j % 2 else W, rnd.randint(0, H)), (220, 220, 220), 1, cv2.LINE_AA)
    cv2.addWeighted(lines, .35, frame, .65, 0, frame)
    for (x, y, w, h) in boxes:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (110, 110, 230), 1, cv2.LINE_AA)


# ----------------------------------------------------------------------------- 6. ojo macro procedimental
def iris_macro(R, s, i, k):
    """Ojo en macro extremo (66.83-67.33 s, 12 f), sin persona: iris generado por código.
    Medido: iris teal-azul #1c6981 centrado en (0.50 W, 0.60 H), radio ~0.34 W, pupila ~1/3 del iris,
    párpado superior oscuro arriba; media #101c20 -> #263133 (la rampa de exposición va en fx.gain del EDL);
    empuje 1.0 -> 1.05 (cam del EDL no aplica a escenas: se hace aquí con 'push')."""
    W, H = R.W, R.H
    p = PE.clamp(i / max(s["dur"] - 1, 1))
    sc = PE.kf(s.get("push", [1.0, 1.05]), p)
    key = ("iris", W, H)
    if key not in _cache:
        S = 2
        w2, h2 = W * S // 2, H * S // 2   # se dibuja a resolución media para velocidad
        w2, h2 = W, H
        yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
        cx, cy, Ri = w2 * .5, h2 * .6, w2 * .34
        dx, dy = xx - cx, yy - cy
        r = np.sqrt(dx * dx + dy * dy) / Ri
        th = np.arctan2(dy, dx)
        rng = np.random.default_rng(4)
        fib = np.zeros_like(r)
        for fr, amp in ((60, .5), (140, .3), (320, .2)):
            ph = rng.random(fr) * 2 * np.pi
            idx = ((th + np.pi) / (2 * np.pi) * fr).astype(np.int32) % fr
            fib += amp * (.5 + .5 * np.sin(ph[idx] + r * rng.uniform(4, 9)))
        fib = cv2.GaussianBlur(fib, (0, 0), 1.2)
        iris = np.clip(fib * (0.55 + .5 * (1 - np.abs(r - .62) / .62)), 0, 1)
        val = np.where(r < .33, .02, np.where(r < 1.0, .12 + .55 * iris, 0))
        ring = np.exp(-((r - 1.0) / .05) ** 2) * .0
        sclera = np.where(r >= 1.0, .42 - .25 * np.clip((r - 1) / .5, 0, 1), 0)
        val = val + sclera
        lid = 1 / (1 + np.exp((h2 * .2 - yy + 30 * np.cos(dx / w2 * 3)) / 25))
        val = val * lid + (1 - lid) * .05
        val = np.clip(val, 0, 1).astype(np.float32)
        f0 = _colorize(val, [[0, "#04080a"], [.2, "#0c2a33"], [.45, "#1c6981"], [.7, "#5aa0b2"], [1, "#d8e6e8"]])
        # brillo especular
        cv2.ellipse(f0, (int(cx + Ri * .18), int(cy - Ri * .28)), (int(Ri * .06), int(Ri * .03)), -20, 0, 360, (225, 230, 230), -1, cv2.LINE_AA)
        f0 = cv2.GaussianBlur(f0, (0, 0), .8)
        _cache[key] = f0
    f0 = _cache[key]
    M = cv2.getRotationMatrix2D((W * .5, H * .6), 0, sc)
    return cv2.warpAffine(f0, M, (W, H), borderMode=cv2.BORDER_REFLECT)


# ----------------------------------------------------------------------------- 8. HUD de vigilancia
HUD_CROPS = [  # (cx, cy, escala) del material dentro de la PiP para cada subcorte
    (.50, .55, 1.8), (.32, .40, 2.6), (.62, .60, 2.2), (.45, .35, 3.0), (.55, .50, 2.0)]


def hud_cctv(R, s, i, k):
    """HUD tipo cámara de vigilancia (68.83-69.46 s, 15 f con 5 subcortes de 4, 2, 4, 2, 3 f).
    Medido: campo azul marino casi negro #060916/#17141a; material oscuro al centro con caja naranja de 2 px
    (#d08040) en x 0.37-0.63 W, y 0.26-0.76 H que cambia de objetivo en cada subcorte; telemetría mono arriba
    a la izquierda (~12 px de alto, gris cian al 25-35 %) con contador que avanza (00:00:08 -> 00:00:10, fps 6.6/6.5/6.7);
    abajo a la izquierda 'persona conf:0.647 [..] 226x239' y barra de progreso blanca pequeña abajo a la derecha.
    Parámetros: src (clip para la PiP), cuts [4,2,4,2,3]."""
    W, H = R.W, R.H
    cuts = s.get("cuts", [4, 2, 4, 2, 3])
    acc, sub = 0, 0
    for j, c in enumerate(cuts):
        if i >= acc:
            sub = j
        acc += c
    cxr, cyr, sc = HUD_CROPS[sub % len(HUD_CROPS)]
    src = R.source(s["src"]).frame(s.get("in", 0) + sub * .7 + i / R.fps)
    sh, sw = src.shape[:2]
    # material: llena el cuadro, muy oscuro y teñido azul marino con centro cálido
    base = cv2.resize(src, (W, H))
    M = cv2.getRotationMatrix2D((sw * cxr * W / sw, sh * cyr * H / sh), 0, sc * .7)
    base = cv2.warpAffine(base, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    base = cv2.GaussianBlur(base, (0, 0), 6)
    base = PE.grade(base, {"stops": [[0, "#03050f"], [.5, "#1b1a2c"], [.8, "#6a3c2c"], [1, "#c08060"]], "mix": 1})
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * .35)) ** 2 + ((yy - H * .52) / (H * .5)) ** 2)
    m = cv2.resize(np.clip(1.15 - d * .7, .25, 1).astype(np.float32), (W, H))
    f = (base * m[..., None]).astype(np.uint8)
    f = cv2.addWeighted(f, .85, np.full_like(f, (22, 9, 6)), .15, 0)
    # caja naranja (se re-centra en cada subcorte)
    rnd = random.Random(sub * 13 + 1)
    bw, bh = int(W * rnd.uniform(.2, .27)), int(H * rnd.uniform(.44, .52))
    tk = 1.0
    if PE.fmt(W, H) != "h":                    # vertical: caja de 0.5 W x 0.3 H y letra 1.5x
        bw, bh, tk = int(bw * 2.2), int(bh * .62), 1.5
    bx, by = int(W * .5 - bw / 2 + rnd.randint(-60, 60)), int(H * .51 - bh / 2 + rnd.randint(-30, 30))
    cv2.rectangle(f, (bx, by), (bx + bw, by + bh), (64, 128, 208), 2, cv2.LINE_AA)
    _mono(f, "persona", bx + 4, by - int(20 * tk), int(15 * tk), "#d08040", .8)
    # telemetría
    secs = 8 + sub // 2
    fps_ = [6.6, 6.6, 6.5, 6.7, 6.6, 6.5][sub % 6]
    _mono(f, f"REC  \\ cam_04   10.{2 + sub}%   00:00:{secs:02d}   {fps_}fps   1.0x", int(W * .022), int(H * .018) if tk == 1 else int(PE.area_segura(W, H)[1] * H), int(17 * tk), "#9fb4c0", .32)
    _mono(f, f"det: 1  trk: {37 + sub}  q: 0.9{sub}", int(W * .022), int(H * .045) if tk == 1 else int(PE.area_segura(W, H)[1] * H + 34), int(15 * tk), "#9fb4c0", .25)
    yb = H if tk == 1 else int((PE.area_segura(W, H)[3] + .065) * H)      # vertical: el pie sube al área segura
    _mono(f, f"conf:0.{85 - sub}", int(W * .022), yb - int(H * .065), int(15 * tk), "#9fb4c0", .3)
    _mono(f, f"persona conf:0.{647 + sub * 13} [{135 + sub * 40},{1535 - sub * 22},{361 + sub * 9},{1774 - sub * 5}] 226x239",
          int(W * .022), yb - int(H * .042), int((15 if tk == 1 else 13) * tk), "#9fb4c0", .3)
    px0 = int(W * .86) if tk == 1 else int(W * .78)
    cv2.rectangle(f, (px0, yb - int(H * .035)), (int(px0 + 160 * (i + 1) / sum(cuts)), yb - int(H * .028)), (230, 230, 230), -1)
    cv2.rectangle(f, (px0, yb - int(H * .035)), (int(px0 + 160), yb - int(H * .028)), (120, 120, 120), 1)
    return f


# ----------------------------------------------------------------------------- 9. tablero de datos
def tablero_datos(R, s, i, k):
    """Tablero de datos (69.46-70.67 s, 29 f), fijo; los paneles se actualizan cada cuadro.
    Medido (en 1916x1078, escalado a W x H): fondo #010003; 6 barras contiguas blanco #bfbdbb / naranja #b16403,
    ~66 px de ancho, x 573-969, base y 1058, topes W450 O645 W518 O712 W450 O685; líneas de barrido senoidales
    de 6.5 px (±10 niveles) sobre las barras; separación RGB 4-6 px (rojo a la izquierda, cian a la derecha).
    Columna derecha: onda ruidosa (x 1000-1240, y 490-600), gráfica de línea ascendente con relleno naranja oscuro
    (x 1000-1235, y 690-845), línea plana debajo, etiqueta mono 'total pistas: 4,759'.
    Arriba: 2 PiP de detección (x 340-615 y 965-1785, y 40-385) con cajas naranjas que cambian cada cuadro.
    Izquierda: lista mono de estadísticas al ~30 %. Todo un poco suave/con brillo."""
    W, H = R.W, R.H
    if PE.fmt(W, H) != "h":
        # vertical/cuadrado: mismo tablero a escala uniforme en x (1300 unidades de diseño = W) y 1.5x en y,
        # centrado en el alto; el PiP ancho se angosta (x 640-1250) para caber y la letra crece 1.5x
        ky = 1.5 if PE.fmt(W, H) == "v" else 1.0
        cw, chh = int(1916 * W / 1300), min(int(1078 * W / 1300 * ky), H)
        c = _tablero(R, s, i, cw, chh, (640, 1250), 1.5)
        out = np.full((H, W, 3), (3, 0, 1), np.uint8)
        oy = (H - chh) // 2
        x0 = int(12 * cw / 1916)
        out[oy:oy + chh] = c[:, x0:x0 + W]
        return out
    return _tablero(R, s, i, W, H)


def _tablero(R, s, i, W, H, pipb=(965, 1785), tk=1.0):
    sx, sy = W / 1916, H / 1078
    f = np.full((H, W, 3), (3, 0, 1), np.uint8)
    rnd = random.Random(i * 7 + 3)
    # PiPs superiores
    for (x0, x1, src, t0) in ((340, 615, s.get("pip_a"), 1.0), (pipb[0], pipb[1], s.get("pip_b"), 2.0)):
        if not src:
            continue
        x0, x1, y0, y1 = int(x0 * sx), int(x1 * sx), int(40 * sy), int(385 * sy)
        im = R.source(src).frame(t0 + i / R.fps)
        im = cv2.resize(im, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        im = PE.grade(im, {"stops": [[0, "#020306"], [.5, "#1a2a38"], [.85, "#8a7a6a"], [1, "#d8c8b0"]], "mix": 1})
        im = cv2.convertScaleAbs(im, alpha=.8)
        f[y0:y1, x0:x1] = im
        for _ in range(2):
            bw, bh = rnd.randint(40, 120), rnd.randint(30, 80)
            bx, by = rnd.randint(x0 + 10, max(x1 - bw - 10, x0 + 11)), rnd.randint(y0 + 10, y1 - bh - 10)
            cv2.rectangle(f, (bx, by), (bx + bw, by + bh), (64, 128, 208), 2, cv2.LINE_AA)
        if x0 > 900:
            cv2.rectangle(f, (int(1300 * sx), int(310 * sy)), (int(1530 * sx), int(350 * sy)), (10, 90, 200), -1)
    # barras
    tops = [450, 645, 518, 712, 450, 685]
    bars = np.zeros_like(f)
    for j, t in enumerate(tops):
        x0 = int((573 + j * 66) * sx); x1 = int((573 + (j + 1) * 66) * sx) - 1
        col = (187, 189, 191) if j % 2 == 0 else (3, 100, 177)
        cv2.rectangle(bars, (x0, int(t * sy)), (x1, int(1058 * sy)), col, -1)
    yy = np.arange(H, dtype=np.float32)
    scan = (1 + 10 / 128 * np.sin(2 * np.pi * yy / 6.5)).astype(np.float32)
    bars = (bars * scan[:, None, None]).clip(0, 255).astype(np.uint8)
    b, g_, r = cv2.split(bars)
    sh_ = 5
    r = np.roll(r, -sh_, 1); b = np.roll(b, sh_, 1); g_ = np.roll(g_, sh_ // 2, 1)
    f = cv2.max(f, cv2.merge([b, g_, r]))
    # onda
    xs = np.arange(int(1000 * sx), int(1240 * sx))
    cy = 545 * sy
    amp = np.array([rnd.uniform(.1, 1) for _ in xs]) * 50 * sy * np.sin(xs * .3 + i)
    pts = np.stack([xs, cy + amp], 1).astype(np.int32)
    wave = np.zeros_like(f)
    cv2.polylines(wave, [pts], False, (220, 220, 220), 1, cv2.LINE_AA)
    wb, wg, wr = cv2.split(wave)
    f = cv2.max(f, cv2.merge([np.roll(wb, 3, 1), wg, np.roll(wr, -3, 1)]))
    # gráfica de línea ascendente con relleno
    xs = np.linspace(1000 * sx, 1235 * sx, 40)
    ys = 845 * sy - (np.linspace(0, 1, 40) ** 1.4 * 140 * sy + np.sin(np.arange(40) * 1.7 + i * .5) * 5 * sy)
    poly = np.concatenate([np.stack([xs, ys], 1), [[1235 * sx, 845 * sy], [1000 * sx, 845 * sy]]]).astype(np.int32)
    ov = f.copy(); cv2.fillPoly(ov, [poly], (8, 50, 110)); cv2.addWeighted(ov, .7, f, .3, 0, f)
    cv2.polylines(f, [np.stack([xs, ys], 1).astype(np.int32)], False, (40, 130, 220), 2, cv2.LINE_AA)
    cv2.line(f, (int(1000 * sx), int(900 * sy)), (int(1235 * sx), int(902 * sy)), (150, 150, 150), 1, cv2.LINE_AA)
    _mono(f, "total pistas: 4,759", int(1000 * sx), int(455 * sy), int(15 * tk), "#c8c8c8", .55)
    _mono(f, "total pistas: 4,759", int(pipb[0] * sx), int(395 * sy), int(14 * tk), "#d08040", .6)
    # lista de estadísticas a la izquierda
    stats = ["activos ahora      17", "personas total  2,891", "zonas              6", "alertas            3",
             "permanencia   04:12", "latencia       38 ms", "fps               24", "modelo        det-v3",
             "cola                0", "gpu              61%", "temp            58 C", "sesion       00:%02d:41" % (12 + i // 8)]
    for j, t in enumerate(stats):
        _mono(f, t, int(30 * sx), int((430 + j * 22) * sy), int(14 * tk), "#a0b4c0", .3)
    cv2.rectangle(f, (int(30 * sx), int(700 * sy)), (int(300 * sx), int(1040 * sy)), (40, 40, 44), 1)
    for j in range(1, 8):
        cv2.line(f, (int(30 * sx), int((700 + j * 42) * sy)), (int(300 * sx), int((700 + j * 42) * sy)), (26, 26, 30), 1)
    f = cv2.addWeighted(f, .8, cv2.GaussianBlur(f, (0, 0), 2), .3, 0)
    return f


# ----------------------------------------------------------------------------- 10. cúmulo de motores
def cumulo_motores(R, s, i, k):
    """Cúmulo de ~33 toberas de cohete visto desde abajo (72.92-74.04 s, 27 f), gris neutro.
    Medido: media #323334 -> #161516 (la bajada L 52->22 va en fx.gain del EDL); toberas en anillos
    (3 interiores, 10 medias, 20 exteriores) sobre una masa oscura; empuje leve 1.0 -> 1.04."""
    W, H = R.W, R.H
    p = PE.clamp(i / max(s["dur"] - 1, 1))
    sc = 1 + .04 * p
    key = ("mot", W, H)
    if key not in _cache:
        f = np.zeros((H, W, 3), np.uint8)
        n = _noise(77, W // 4, H // 4, 30, 3)
        sky = _colorize(n * .5 + .1, [[0, "#0e0f10"], [1, "#3a3b3c"]])
        f[:] = cv2.resize(sky, (W, H))
        cx, cy = W * .5, H * .58
        # cuerpo (cilindro) en perspectiva desde abajo
        cv2.ellipse(f, (int(cx), int(cy + 120)), (int(W * .3), int(H * .3)), 0, 0, 180, (52, 54, 56), -1, cv2.LINE_AA)
        cv2.rectangle(f, (int(cx - W * .3), int(cy - 40)), (int(cx + W * .3), int(cy + 120)), (52, 54, 56), -1)
        bells = [(0, 0)]
        bells += [(.13 * math.cos(a), .13 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 3, endpoint=False)]
        bells += [(.42 * math.cos(a), .42 * math.sin(a)) for a in np.linspace(.2, 2 * np.pi + .2, 10, endpoint=False)]
        bells += [(.78 * math.cos(a), .78 * math.sin(a)) for a in np.linspace(.1, 2 * np.pi + .1, 20, endpoint=False)]
        bells.sort(key=lambda b: b[1])
        for (bx, by) in bells:
            x, y = int(cx + bx * W * .27), int(cy - 30 + by * H * .2)
            rw, rh = 48, 18
            cv2.rectangle(f, (x - rw, y), (x + rw, y + 60), (70, 72, 74), -1)
            cv2.ellipse(f, (x, y + 60), (rw, rh), 0, 0, 180, (60, 62, 64), -1, cv2.LINE_AA)
            cv2.ellipse(f, (x, y), (rw, rh), 0, 0, 360, (200, 202, 204), -1, cv2.LINE_AA)
            cv2.ellipse(f, (x, y), (rw - 6, rh - 3), 0, 0, 360, (170, 172, 174), -1, cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 1.0)
        _cache[key] = f
    M = cv2.getRotationMatrix2D((W * .5, H * .55), 0, sc)
    f = cv2.warpAffine(_cache[key], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return cv2.convertScaleAbs(f, alpha=PE.kf(s.get("gain", 1.0), p))   # antes de los gfx: la marca no se atenúa


# ----------------------------------------------------------------------------- 10b. cierre de marca
LOGO = {  # marca propia "Ai" (no es la forma del original): dos patas de una A + punto cuadrado de la i
    "color": "#ff7a1a",
    "thick": 60,
    # piezas: (cx, cy final en px sobre 1920x1080, largo, ángulo del eje largo en grados, dirección de entrada [dx, dy])
    "pieces": [
        (880, 520, 210, -65, (-1, 1)),    # pata izquierda "/" entra desde abajo-izquierda subiendo por su eje
        (968, 520, 210, 65, (1, 1)),      # pata derecha "\" entra desde abajo-derecha subiendo por su eje
        (1072, 566, 60, 45, (1, -1)),     # punto cuadrado: entra desde arriba-derecha a 45° y se vuelve cuadrado
    ],
}


def logo_cierre(frame, g, lf, W, H, seed, R):
    """GFX global del cierre de marca (72.79-75.67 s): cruza el corte de 72.917 s.
    Medido en el original: las piezas entran por su propio eje desde tres esquinas en 11 f (f1749-1760),
    ~80 % del recorrido en los primeros 5 f (salida exponencial), estiradas por la velocidad hasta ~3x su largo y
    semitransparentes (60-80 %) en vuelo, 100 % al llegar; la pieza corta llega como barra y se vuelve cuadrado.
    Luego la marca se sostiene; sobre negro dura 13 f y se apaga linealmente en 13 f (fin en f1816).
    Aquí: marca propia naranja #ff7a1a y texto 'AI Lab School' debajo (aparece al fijarse la marca).
    Parámetros g: fly (11), fade_start (cuadro local en que empieza el fundido), fade (13), text_at."""
    sx, sy = W / 1920, H / 1080
    ox = oy = 0.0
    vert = PE.fmt(W, H) != "h"
    if vert:                                   # vertical: marca a escala uniforme (1.9x sobre el ancho), centrada
        sx = sy = W / 1920 * 1.9
        ox, oy = W / 2 - 976 * sx, H * .47 - 520 * sy
    fly = g.get("fly", 11)
    a_all = 1.0
    if lf >= g.get("fade_start", 55):
        a_all = max(0.0, 1 - (lf - g["fade_start"] + 1) / g.get("fade", 13))
    if a_all <= 0:
        return
    col = PE.hex2bgr(LOGO["color"])
    T = LOGO["thick"] * sy
    ez = PE.EASE[g.get("ease", "out")]
    p = PE.clamp(lf / fly)
    p0 = PE.clamp((lf - 1) / fly)
    lay = np.zeros_like(frame)
    for (cx, cy, L, ang, (dx, dy)) in LOGO["pieces"]:
        rad = math.radians(ang)
        ax_, ay_ = math.cos(rad), math.sin(rad)        # eje largo
        if ax_ * dx + ay_ * dy < 0:
            ax_, ay_ = -ax_, -ay_
        dist = 1300 * sx                               # sale de fuera del cuadro por su eje
        e, e0 = ez(p), ez(p0)
        off = dist * (1 - e)
        vel = (e - e0) / (3.0 / fly)                   # 1 = velocidad del primer cuadro
        x, y = cx * sx + ox + ax_ * off, cy * sy + oy + ay_ * off
        Lc = L * sx
        if L < 100 and p < 1:                          # pieza corta: barra "/" en vuelo -> cuadrado al llegar
            Lc = L * sx * (1 + 2.2 * (1 - e))
        stretch = 1 + 2.0 * min(vel, 1)
        alpha = .6 + .4 * e if p < 1 else 1.0
        draw_ang = ang if not (L < 100 and p < 1) else ang
        _rot_rect(lay, x, y, Lc * stretch, T * (1 if L >= 100 else (1 if p >= 1 else .8)), draw_ang, col, 1.0)
        if p < 1:
            lay = lay  # el estiramiento ya simula el desenfoque
        lay_a = alpha
    if p < 1:
        lay = cv2.GaussianBlur(lay, (0, 0), 2)
        a = .75 * a_all
    else:
        a = a_all
    m = (lay.max(2, keepdims=True) > 0).astype(np.float32) * a
    lm = cv2.GaussianBlur(m[..., 0], (0, 0), .7)[..., None] if p >= 1 else m
    frame[:] = (frame * (1 - lm) + lay * lm).astype(np.uint8)
    if lf >= g.get("text_at", fly):
        rg = PE.text_rgba("AI Lab School", int(.05 * H) if not vert else int(.075 * PE.corto(W, H)), "SemiBold", LOGO["color"], -0.01)
        PE.blit(frame, rg, W * .5 - rg.shape[1] / 2 + (10 * sx if not vert else 0), H * .655 if not vert else H * .47 + 200 * sy, a_all, anchor="l")


# ----------------------------------------------------------------------------- transiciones y post
def blurfade_fantasma(A, B, i, n, p, seed):
    """Disolvencia con desenfoque de 4 f + fantasma (66.00-66.17 s, auto -> compás).
    Medido: luma 36->44->67->82->130; A con desenfoque horizontal y radial de 20->60 px mientras B entra con
    rampa lineal 0->1 en 4 f; después, manchas de A al ~30 % sobre B durante 4 f más.
    p: frames (8 = 4 de mezcla + 4 de fantasma), mix (4)."""
    H, W = A.shape[:2]
    nm = p.get("mix", 4)
    sm = cv2.GaussianBlur(cv2.resize(A, (W // 4, H // 4)), (0, 0), 6)
    Ab = cv2.resize(sm, (W, H))
    Ab = cv2.convertScaleAbs(Ab, alpha=p.get("lift", 1.8))   # el saliente se ve como mancha de luz
    if i < nm:
        q = (i + 1) / (nm + 1)
        Ab = PE.zoom_blur(PE.dir_blur(Ab, 20 + 40 * q, 0), .08 * q)
        return cv2.addWeighted(Ab, 1 - q, B, q, 0)
    g = .3 * (1 - (i - nm) / max(n - nm, 1))
    return cv2.addWeighted(B, 1.0, cv2.GaussianBlur(Ab, (0, 0), 20), g, 0)


def rampa_luz(frame, p, i, s, R):
    """POST: rampa de brillo dentro del plano entre los cuadros 'from' y 'to' (p. ej. la atenuación de 16 %
    en los últimos 8 f del cohete sobre la costa, 72.58-72.92 s). p: a, b (ganancias), from, to."""
    a, b = p.get("a", 1.0), p.get("b", .84)
    f0, f1 = p.get("from", 0), p.get("to", s["dur"] - 1)
    q = PE.clamp((i - f0) / max(f1 - f0, 1))
    return cv2.convertScaleAbs(frame, alpha=PE.lerp(a, b, q))


def oval_bn(frame, p, i, s, R):
    """POST: viñeta ovalada negra (70 % x 90 %) para material de archivo; usado si el plano es un clip."""
    return cv2.multiply(frame, _oval_mask(R.W, R.H, p.get("ax", .72), p.get("ay", .94), 40), scale=1 / 255)


SHOTS = {"inserto_abstracto": inserto_abstracto, "anillo_archivo": anillo_archivo,
         "lanzamiento_nocturno": lanzamiento_nocturno, "iris_macro": iris_macro, "hud_cctv": hud_cctv,
         "tablero_datos": tablero_datos, "cumulo_motores": cumulo_motores}
GFX = {"cajas_deteccion": cajas_deteccion, "logo_cierre": logo_cierre}
TRANS = {"blurfade_fantasma": blurfade_fantasma}
POST = {"rampa_luz": rampa_luz, "oval_bn": oval_bn}
