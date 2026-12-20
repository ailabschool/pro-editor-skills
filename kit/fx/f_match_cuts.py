"""Plugin f_match_cuts: tramo 45.958-60.375 s del original (cuadros 1103-1448).

Escenas generadas por código para el tramo de "match cuts": pantalla partida con divisor que deriva,
billete que gira con desenfoque, billetes contándose con parpadeo de duotono, maniquí y rostros de robot
con título grande, OCULAR (12 imágenes circulares de 1 cuadro -> luna -> cielo con luna), oficina que se
encoge a tarjeta con 4 esquinas, remolino de 2 cuadros y gráfica 3D de barras verdes.
Todo el material circular, billetes, chips, rostros y barras se dibuja aquí (nada de personas ni marcas reales).
PE = módulo proedit (helpers)."""
import math, os, random
import numpy as np, cv2
PE = globals().get("PE")  # inyectado por proedit.load_plugins

SRC = "/home/claude/demo/src"
_C = {}


def _hex(h):
    return PE.hex2bgr(h)


def _lut3(stops):
    """LUT de mapa de degradado (gris -> color) con paradas [(pos, '#hex')]."""
    return PE.build_lut(stops, 1.0)


def _map(img, lut):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    return cv2.LUT(cv2.merge([g, g, g]), lut)


def _noise(h, w, scale, seed, octaves=3):
    """Ruido de baja frecuencia (suma de octavas de ruido gaussiano reescalado), 0..1 float32."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        sh, sw = max(2, int(h / scale * 2 ** o)), max(2, int(w / scale * 2 ** o))
        n = rng.random((sh, sw)).astype(np.float32)
        acc += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp
        amp *= .5
    acc /= tot
    acc = (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)
    return acc


# ----------------------------------------------------------------------------- material generado
def bill_texture():
    """Billete ficticio "AI LAB" (2000x860): papel crema, guilloché, rosetas, sello verde, numeración."""
    if "bill" in _C:
        return _C["bill"]
    W, H = 2000, 860
    rng = np.random.default_rng(7)
    paper = (np.full((H, W, 3), _hex("#c9c4ad"), np.float32) * (0.9 + 0.1 * _noise(H, W, 80, 1)[..., None])).astype(np.uint8)
    ink = _hex("#2f3a30")
    cv2.rectangle(paper, (30, 30), (W - 30, H - 30), ink, 6)
    cv2.rectangle(paper, (60, 60), (W - 60, H - 60), ink, 2)
    for k in range(0, W, 9):                      # guilloché de ondas
        y = (H / 2 + 300 * np.sin(np.linspace(0, 6 * np.pi, 200) + k * .02)).astype(np.int32)
    for j in range(60):                            # bandas sinusoidales finas
        xs = np.arange(60, W - 60, 6)
        ys = (H * .82 + 25 * np.sin(xs * .02 + j * .3) + j * .6).astype(np.int32)
        cv2.polylines(paper, [np.stack([xs, ys], 1)], False, ink, 1, cv2.LINE_AA)
    for cx, cy, R in ((330, 430, 210), (1650, 430, 190)):   # rosetas
        for a in range(0, 360, 6):
            t = np.linspace(0, 2 * np.pi, 120)
            r = R * (0.55 + 0.45 * np.abs(np.sin(3 * t + math.radians(a))))
            pts = np.stack([cx + r * np.cos(t + math.radians(a)), cy + r * np.sin(t + math.radians(a))], 1).astype(np.int32)
            cv2.polylines(paper, [pts], True, ink, 1, cv2.LINE_AA)
    # óvalo central con un motivo geométrico (en lugar de retrato)
    cv2.ellipse(paper, (1000, 420), (260, 320), 0, 0, 360, ink, 5, cv2.LINE_AA)
    for r in range(40, 300, 14):
        cv2.ellipse(paper, (1000, 420), (int(r * .82), r), 0, 0, 360, ink, 1, cv2.LINE_AA)
    cv2.circle(paper, (1650, 430), 110, _hex("#2f6b45"), 10, cv2.LINE_AA)   # sello verde
    cv2.circle(paper, (1650, 430), 80, _hex("#2f6b45"), 3, cv2.LINE_AA)
    for txt, x, y, s, th in (("AI LAB", 760, 140, 3.2, 8), ("100", 90, 790, 3.0, 9), ("100", 1720, 160, 2.6, 8),
                             ("AL 0617268 A", 120, 200, 1.6, 4), ("AL 0617268 A", 1380, 760, 1.6, 4), ("CIEN", 860, 800, 2.0, 5)):
        cv2.putText(paper, txt, (x, y), cv2.FONT_HERSHEY_TRIPLEX, s, ink, th, cv2.LINE_AA)
    paper = cv2.GaussianBlur(paper, (0, 0), 1.2)
    _C["bill"] = paper
    return paper


def chip_texture(n=900):
    """Chip de procesador cuadrado visto de frente (dorado, con pines y troquel central)."""
    key = ("chip", n)
    if key in _C:
        return _C[key]
    im = np.zeros((n, n, 3), np.uint8)
    cv2.rectangle(im, (0, 0), (n, n), _hex("#1f3a2c"), -1)
    m = n // 12
    cv2.rectangle(im, (m, m), (n - m, n - m), _hex("#b8902f"), -1)
    for k in range(m + 10, n - m - 10, 14):                       # pines/pistas
        for a, b in (((k, 4), (k, m - 6)), ((k, n - m + 6), (k, n - 4)), ((4, k), (m - 6, k)), ((n - m + 6, k), (n - 4, k))):
            cv2.line(im, a, b, _hex("#d8c890"), 4)
    for r in range(0, 8):
        cv2.rectangle(im, (n // 2 - 260 + r * 18, n // 2 - 260 + r * 18), (n // 2 + 260 - r * 18, n // 2 + 260 - r * 18), _hex("#7a5c22"), 2)
    cv2.rectangle(im, (n // 2 - 120, n // 2 - 120), (n // 2 + 120, n // 2 + 120), _hex("#e0b850"), -1)
    noise = (_noise(n, n, 30, 3) * 40 - 20).astype(np.int16)
    im = np.clip(im.astype(np.int16) + noise[..., None], 0, 255).astype(np.uint8)
    _C[key] = im
    return im


def _disc(kind, n=900, seed=0):
    """Imagen circular para el ocular. kind: orbits, chart, plane, sun, hexagram, radar, clock, wheel, eye, plate, rings, moon."""
    rng = np.random.default_rng(seed)
    c = n // 2
    paper = (np.full((n, n, 3), _hex("#d8d2bf"), np.float32) * (0.88 + 0.12 * _noise(n, n, 60, seed)[..., None])).astype(np.uint8)
    ink = _hex("#2a2620")
    if kind == "orbits":
        im = paper
        for r in (430, 400, 330, 260, 240):
            cv2.circle(im, (c, c), r, ink, 3, cv2.LINE_AA)
        cv2.circle(im, (c - 30, c), 220, _hex("#5b7d7a"), -1, cv2.LINE_AA)
        for k in range(0, 440, 7):
            cv2.line(im, (c - 250, c - 220 + k), (c + 190, c - 220 + k), _hex("#2d4644"), 1)
        for t, (x, y) in zip("ABCDEFG", ((150, 300), (180, 700), (420, 470), (560, 140), (610, 170), (720, 500), (520, 760))):
            cv2.putText(im, t, (x, y), cv2.FONT_HERSHEY_TRIPLEX, 1.3, ink, 2, cv2.LINE_AA)
    elif kind == "chart":
        im = paper
        for a in range(0, 360, 15):
            cv2.line(im, (c, c), (int(c + 600 * math.cos(math.radians(a))), int(c + 600 * math.sin(math.radians(a)))), _hex("#4a8a8a"), 2, cv2.LINE_AA)
        for r in range(80, 480, 90):
            cv2.circle(im, (c + 60, c - 80), r, _hex("#b04a3a"), 2, cv2.LINE_AA)
        cv2.circle(im, (c, c), 60, _hex("#8a3020"), -1, cv2.LINE_AA)
        cv2.putText(im, "Ascensio", (c + 80, c - 120), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, 1.8, ink, 2, cv2.LINE_AA)
    elif kind == "plane":
        im = np.full((n, n, 3), _hex("#1d5a8e"), np.uint8)
        for k in range(9):
            cv2.ellipse(im, (c + rng.integers(-80, 80), c + rng.integers(-80, 80)), (int(rng.integers(150, 430)), int(rng.integers(90, 300))),
                        float(rng.integers(0, 180)), 0, 360, _hex("#bcd8ec"), 2, cv2.LINE_AA)
        for r in (30, 60, 90):
            cv2.circle(im, (c, c), r, _hex("#e0f0ff"), 2, cv2.LINE_AA)
    elif kind == "sun":
        im = np.full((n, n, 3), _hex("#d89a30"), np.uint8)
        for a in range(0, 360, 12):
            p1 = (c + 250 * math.cos(math.radians(a - 4)), c + 250 * math.sin(math.radians(a - 4)))
            p2 = (c + 250 * math.cos(math.radians(a + 4)), c + 250 * math.sin(math.radians(a + 4)))
            p3 = (c + 640 * math.cos(math.radians(a)), c + 640 * math.sin(math.radians(a)))
            cv2.fillPoly(im, [np.int32([p1, p2, p3])], _hex("#b84a18") if a % 24 else _hex("#f0c040"), cv2.LINE_AA)
        cv2.circle(im, (c, c), 250, _hex("#e8b050"), -1, cv2.LINE_AA)
        cv2.circle(im, (c, c), 250, _hex("#8a4a18"), 4, cv2.LINE_AA)
        for r in range(40, 240, 30):
            cv2.circle(im, (c, c), r, _hex("#c88a3a"), 2, cv2.LINE_AA)
    elif kind == "hexagram":
        im = paper
        pts = [(c + 280 * math.cos(math.radians(a)), c + 280 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        cv2.polylines(im, [np.int32(pts[::2])], True, ink, 3, cv2.LINE_AA)
        cv2.polylines(im, [np.int32(pts[1::2])], True, ink, 3, cv2.LINE_AA)
        cv2.circle(im, (c, c), 300, ink, 2, cv2.LINE_AA)
        for k in range(14):
            cv2.line(im, (60, 120 + k * 24), (int(60 + rng.integers(120, 260)), 120 + k * 24), ink, 2)
    elif kind == "radar":
        im = np.full((n, n, 3), _hex("#06140e"), np.uint8)
        for r in range(90, 460, 90):
            cv2.circle(im, (c, c), r, _hex("#2f9a6a"), 2, cv2.LINE_AA)
        cv2.line(im, (0, c), (n, c), _hex("#2f9a6a"), 1); cv2.line(im, (c, 0), (c, n), _hex("#2f9a6a"), 1)
        for a in range(0, 60, 2):
            cv2.ellipse(im, (c, c), (440, 440), 0, a - 60, a - 58, (40, int(60 + a * 3), 30), -1)
    elif kind == "clock":
        im = paper
        cv2.circle(im, (c, c), 420, ink, 8, cv2.LINE_AA)
        for k in range(60):
            a = math.radians(k * 6)
            r0 = 360 if k % 5 else 320
            cv2.line(im, (int(c + r0 * math.cos(a)), int(c + r0 * math.sin(a))), (int(c + 400 * math.cos(a)), int(c + 400 * math.sin(a))), ink, 3 if k % 5 else 8, cv2.LINE_AA)
        cv2.line(im, (c, c), (c + 180, c - 200), ink, 12, cv2.LINE_AA); cv2.line(im, (c, c), (c - 40, c + 300), ink, 6, cv2.LINE_AA)
    elif kind == "wheel":
        im = np.full((n, n, 3), _hex("#3a2a1c"), np.uint8)
        cv2.circle(im, (c, c), 430, _hex("#7a5a38"), 40, cv2.LINE_AA)
        for a in range(0, 360, 20):
            cv2.line(im, (c, c), (int(c + 420 * math.cos(math.radians(a))), int(c + 420 * math.sin(math.radians(a)))), _hex("#9a7448"), 14, cv2.LINE_AA)
        cv2.circle(im, (c, c), 70, _hex("#b08858"), -1, cv2.LINE_AA)
    elif kind == "eye":
        im = np.full((n, n, 3), _hex("#4a3a18"), np.uint8)
        for a in range(0, 360, 2):
            col = (30, int(90 + rng.integers(0, 80)), int(150 + rng.integers(0, 80)))
            cv2.line(im, (c, c), (int(c + 450 * math.cos(math.radians(a))), int(c + 450 * math.sin(math.radians(a)))), col, 3, cv2.LINE_AA)
        cv2.ellipse(im, (c, c), (60, 260), 0, 0, 360, (5, 5, 5), -1, cv2.LINE_AA)
        cv2.circle(im, (c + 90, c - 140), 40, (230, 235, 235), -1, cv2.LINE_AA)
        im = cv2.GaussianBlur(im, (0, 0), 2)
    elif kind == "plate":
        im = np.full((n, n, 3), _hex("#e6e2da"), np.uint8)
        for r, col in ((440, "#2c4a7a"), (420, "#e6e2da"), (330, "#2c4a7a"), (322, "#e6e2da")):
            cv2.circle(im, (c, c), r, _hex(col), -1, cv2.LINE_AA)
        for a in range(0, 360, 30):
            cv2.circle(im, (int(c + 375 * math.cos(math.radians(a))), int(c + 375 * math.sin(math.radians(a)))), 22, _hex("#2c4a7a"), 3, cv2.LINE_AA)
    elif kind == "rings":
        im = np.full((n, n, 3), _hex("#2a2218"), np.uint8)
        for k, (ax, ay, ang) in enumerate(((420, 140, 20), (420, 420, 0), (420, 200, -35), (150, 420, 0), (380, 90, 70))):
            cv2.ellipse(im, (c, c), (ax, ay), ang, 0, 360, _hex("#c8a050"), 14, cv2.LINE_AA)
        cv2.circle(im, (c, c), 60, _hex("#5a8ab0"), -1, cv2.LINE_AA)
    elif kind == "moon":
        # superficie lunar procedural: ruido de relieve + cráteres con luz rasante desde arriba a la izquierda
        h = _noise(n, n, 90, seed, 5) * .5 + _noise(n, n, 18, seed + 1, 2) * .5
        g = (h * 110 + 70).astype(np.float32)
        gx = cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 2), cv2.CV_32F, 1, 1)          # relieve con luz rasante
        g = g + gx * 900
        for _ in range(220):
            r = int(rng.integers(3, 14) if rng.random() < .85 else rng.integers(14, 45))
            x, y = int(rng.integers(0, n)), int(rng.integers(0, n))
            cv2.circle(g, (x, y), r, float(g[min(y, n - 1), min(x, n - 1)] - 12), -1, cv2.LINE_AA)
            cv2.ellipse(g, (x, y), (r, r), 0, 200, 380, 190, max(1, r // 6), cv2.LINE_AA)
            cv2.ellipse(g, (x, y), (r, r), 0, 20, 200, 55, max(1, r // 8), cv2.LINE_AA)
        sea = np.zeros_like(g); cv2.ellipse(sea, (int(n * .52), int(n * .5)), (int(n * .24), int(n * .22)), 0, 0, 360, 1.0, -1)
        g = g - cv2.GaussianBlur(sea, (0, 0), 25) * 30                                                # mar (más oscuro, sin borde)
        g = cv2.GaussianBlur(g, (0, 0), 1.6)
        im = _map(np.clip(g, 0, 255).astype(np.uint8), _lut3([(0, "#1a2024"), (.4, "#4d565a"), (.75, "#8a9292"), (1, "#c8cccc")]))
    else:
        im = paper
    return im


DISC_KINDS = ["orbits", "chart", "plane", "radar", "eye", "sun", "clock", "hexagram", "wheel", "plate", "rings", "chart"]


def _disc_cached(kind, idx):
    key = ("disc", kind, idx)
    if key not in _C:
        _C[key] = _disc(kind, 900, idx + 11)
    return _C[key]


def _ring_layer(W, H, cx, cy, r):
    """Anillo del ocular: fuera de la apertura, cuerpo negro con costillas concéntricas (#020106 + grises 8-24)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    rib = 10 + 9 * (np.sin((d - r) / 9.0) > .6) + 7 * np.exp(-((d - r - 40) / 18) ** 2) + 10 * np.exp(-((d - r - 160) / 40) ** 2)
    rib = rib * np.clip(1 - (d - r) / 900, .25, 1)
    body = np.stack([rib * .9 + 4, rib * .8 + 1, rib * .85 + 2], -1)
    return d, body


# ----------------------------------------------------------------------------- escenas (SHOTS)
def fm_ocular(R, s, i, k):
    """Ocular de telescopio (56.333-57.250, 22 f). Medido: 12 imágenes circulares de 1 cuadro con apertura
    Ø 1660,1627,1590,1560,1525,1491,1430,1416,1399,1354,1314,1265 px centrada en (962,540) (desacelera);
    luego luna quieta 6 f; anillo y luna bajan e inclinan en 4 f (borde sup. y 24->210->691->fuera, luma ×1,.55,.25,.1).
    Orilla cromática de 2 px en la apertura. s: {"diam": [...], "kinds": [...]}"""
    W, H = R.W, R.H
    diam = s.get("diam", [1660, 1627, 1590, 1560, 1525, 1491, 1430, 1416, 1399, 1354, 1314, 1265])
    kinds = s.get("kinds", DISC_KINDS)
    sc = H / 1078
    if PE.fmt(W, H) != "h":                    # vertical: la apertura se mide sobre el lado largo (se ve arriba y abajo)
        sc = max(W, H) / 1916
    cx, cy = 962 * W / 1916, 540 * H / 1078
    if i < 12:
        r = diam[i] / 2 * sc
        img = _disc_cached(kinds[i % len(kinds)], i)
        dy, fade, sy = 0, 1.0, 1.0
    else:
        r = diam[-1] / 2 * sc
        img = _disc_cached("moon", 99)
        j = i - 12
        if j >= 9:                                            # último cuadro: el borde desenfocado del ocular barre (cima y≈130)
            sky = fm_moonsky(R, {"dur": 16}, 0, k)
            return tr_edge_sweep(None, sky, -1, 2, {}, k)
        drop = [0, 0, 0, 0, 0, 0, 186, 667, 1150, 1400]
        lum = [1, 1, 1, 1, 1, 1, .55, .25, .1, .05]
        dy, fade = drop[min(j, 9)] * sc, lum[min(j, 9)]
        sy = 1 - .12 * (drop[min(j, 9)] / 1150)          # inclinación hacia abajo: el círculo se achata
    cy2 = cy + dy
    # imagen circular: escalada para que su círculo llene la apertura (+4 %)
    side = int(2 * r * 1.04)
    disc = cv2.resize(img, (side, max(int(side * sy), 2)), interpolation=cv2.INTER_AREA)
    f = np.zeros((H, W, 3), np.uint8)
    x0, y0 = int(cx - disc.shape[1] / 2), int(cy2 - disc.shape[0] / 2)
    PE.blit(f, np.dstack([disc, np.full(disc.shape[:2], 255, np.uint8)]), cx, cy2, 1.0)
    d, body = _ring_layer(W, H, cx, cy2, r)
    m = np.clip((r - d) / 2.0 + .5, 0, 1)[..., None]
    # viñeta interior del ocular (el borde de la imagen se oscurece)
    inner = np.clip(1 - ((d / r) ** 6) * .55, 0, 1)[..., None]
    out = f.astype(np.float32) * inner * m + body * (1 - m)
    # orilla cromática: rojo 2 px hacia fuera
    b, g_, rr = cv2.split(out)
    mr = np.clip((r + 2 - d) / 2.0 + .5, 0, 1) - m[..., 0]
    rr = rr + mr * 90
    b = b + np.clip((r - 2 - d) / 2.0 + .5, 0, 1) * 0 + (m[..., 0] - np.clip((r - 2 - d) / 2.0 + .5, 0, 1)) * 60
    out = cv2.merge([b, g_, rr]) * fade
    out = cv2.GaussianBlur(out, (0, 0), .8)
    return np.clip(out, 0, 255).astype(np.uint8)


def fm_moonsky(R, s, i, k):
    """Cielo teal con luna creciente y nubes crema (57.250-57.917, 16 f). Paleta #14485F/#1B5D76/#217292,
    nubes #AFA69B; luna arriba al centro-izquierda (x≈0.45 W, y≈0.36 H, Ø≈0.19 H); empuje lento 1.00->1.025."""
    W, H = R.W, R.H
    ksky = ("sky", W, H)
    if ksky not in _C:
        yy = np.linspace(0, 1, H)[:, None, None]
        top, bot = np.array(_hex("#14485f"), np.float32), np.array(_hex("#2a82a2"), np.float32)
        sky = np.broadcast_to(top * (1 - yy) + bot * yy, (H, W, 3)).copy()
        # nubes: ruido umbralizado en la mitad inferior, crema #AFA69B con sombra
        n = _noise(H, W, 260, 5, 4)
        ramp = np.clip((np.linspace(0, 1, H)[:, None] - .5) / .3, 0, 1)
        cl = np.clip((n * (.35 + ramp) * 1.5 - .62) / .18, 0, 1)
        shade = np.clip(n * 1.2, .55, 1)[..., None]
        cream = np.array(_hex("#c9bfb0"), np.float32) * shade
        sky = sky * (1 - cl[..., None]) + cream * cl[..., None]
        # luna creciente
        moon = _disc("moon", 400, 4)
        mr = int(H * .095)
        mx, my = int(W * .45), int(H * .36)
        mm = cv2.resize(moon, (2 * mr, 2 * mr)).astype(np.float32) * 1.35 + 40
        yy2, xx2 = np.mgrid[-mr:mr, -mr:mr]
        lit = ((xx2 ** 2 + yy2 ** 2) < mr ** 2) & (((xx2 - mr * .75) ** 2 + (yy2 + mr * .35) ** 2) > (mr * .95) ** 2)
        a = cv2.GaussianBlur(lit.astype(np.float32), (0, 0), 1.5)[..., None] * .9
        roi = sky[my - mr:my + mr, mx - mr:mx + mr]
        # la luna queda detrás de las nubes
        a = a * (1 - cl[my - mr:my + mr, mx - mr:mx + mr, None])
        sky[my - mr:my + mr, mx - mr:mx + mr] = roi * (1 - a) + np.clip(mm, 0, 255) * a
        _C[ksky] = np.clip(sky, 0, 255).astype(np.uint8)
    sc = 1 + .025 * i / max(s["dur"] - 1, 1)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, sc)
    return cv2.warpAffine(_C[ksky], M, (W, H), borderMode=cv2.BORDER_REFLECT)


def fm_split(R, s, i, k):
    """Pantalla partida (48.000-48.750, 19 f): dos retratos de ~958 px con divisor claro de 3-5 px
    (#A8BBA2 con brillo) que deriva ±5 px. s: {"a": plate, "b": plate}"""
    W, H = R.W, R.H
    dx = int(5 * math.sin(i * .45) + 2 * math.sin(i * 1.3))
    if PE.fmt(W, H) == "v":                    # vertical: los dos retratos se apilan y el divisor es horizontal
        ym = H // 2 + dx
        f = np.zeros((H, W, 3), np.uint8)
        for j, key in enumerate(("a", "b")):
            sp = s[key]
            pl = PE.grade(R.plate(sp, i, s["dur"], 1.0, W, H // 2 + 12), sp.get("look", "teal"))
            if j == 0:
                f[:ym] = pl[pl.shape[0] - ym:] if ym <= pl.shape[0] else cv2.resize(pl, (W, ym))
            else:
                f[ym:] = pl[:H - ym] if H - ym <= pl.shape[0] else cv2.resize(pl, (W, H - ym))
        glow = np.zeros_like(f)
        cv2.line(glow, (0, ym), (W, ym), _hex("#a8bba2"), 4)
        f = cv2.add(f, cv2.GaussianBlur(glow, (0, 0), 6))
        cv2.line(f, (0, ym), (W, ym), _hex("#b8c8b4"), 3)
        return f
    xm = W // 2 + dx
    f = np.zeros((H, W, 3), np.uint8)
    for j, key in enumerate(("a", "b")):
        sp = s[key]
        pl = R.plate(sp, i, s["dur"], 1.0, W // 2 + 12, H)
        pl = PE.grade(pl, sp.get("look", "teal"))
        if j == 0:
            f[:, :xm] = pl[:, (W // 2 + 12) - xm:][:, :xm] if xm <= W // 2 + 12 else cv2.resize(pl, (xm, H))
        else:
            wb = W - xm
            f[:, xm:] = pl[:, :wb] if wb <= W // 2 + 12 else cv2.resize(pl, (wb, H))
    glow = np.zeros_like(f)
    cv2.line(glow, (xm, 0), (xm, H), _hex("#a8bba2"), 4)
    f = cv2.add(f, cv2.GaussianBlur(glow, (0, 0), 6))
    cv2.line(f, (xm, 0), (xm, H), _hex("#b8c8b4"), 3)
    return f


def fm_spin_bill(R, s, i, k):
    """Billete que GIRA en plano macro con desenfoque de movimiento extremo (48.792-49.625, 21 f).
    Paleta #3F4336/#757261/#A7A594. Giro ~7°/f alrededor de un pivote fuera de cuadro + desenfoque
    rotacional de 10-14° y direccional; escala 2.6 (sólo se ven fragmentos: sello verde, numeración)."""
    W, H = R.W, R.H
    bill = bill_texture()
    ang = -28 + 7.0 * i
    sc = 2.6 + .1 * math.sin(i * .3)
    M = cv2.getRotationMatrix2D((bill.shape[1] * .62, bill.shape[0] * .45), ang, sc * H / bill.shape[0] * .5)
    M[0, 2] += W / 2 - bill.shape[1] * .62
    M[1, 2] += H / 2 - bill.shape[0] * .45
    f = cv2.warpAffine(bill, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    small = cv2.resize(f, (W // 2, H // 2))
    small = PE.rot_blur(small, 13, 10)
    small = PE.dir_blur(small, 40, 25)
    f = cv2.resize(small, (W, H))
    lut = _lut3([(0, "#141610"), (.35, "#3f4336"), (.65, "#757261"), (1, "#c2c0ae")])
    g = _map(f, lut)
    # el sello conserva algo de verde
    return cv2.addWeighted(g, .8, f, .2, 0)


def fm_bills_count(R, s, i, k):
    """Fajo de billetes contándose a 12 fps (49.667-50.958, 32 f) con parpadeo de duotono por paso:
    navy #001527 -> cian #156583 -> amarillo #9B8657 (pico #D8BC60) alterna con cian puro.
    Usar con "hold": 2 en el plano. Cada paso: el billete de arriba salta, a veces una franja negra arriba."""
    W, H = R.W, R.H
    step = i // 2
    rnd = random.Random(step * 31 + 5)
    bill = bill_texture()
    f = np.zeros((H, W, 3), np.uint8)
    bh = int(H * 1.02)
    bw = int(bh * bill.shape[1] / bill.shape[0])
    b = cv2.resize(bill, (bw, bh))
    # 3 capas: fajo de fondo, billete de abajo y el que se cuenta
    for layer, (ox, oy, sh) in enumerate(((-.06, .08, .55), (rnd.uniform(-.05, .02), rnd.uniform(.0, .07), .8),
                                          (rnd.uniform(-.08, .0), rnd.uniform(-.06, .05), 1.0))):
        x0 = int(W / 2 - bw / 2 + ox * W)
        y0 = int(H / 2 - bh / 2 + oy * H)
        tmp = np.zeros_like(f)
        PE.blit(tmp, np.dstack([b, np.full(b.shape[:2], 255, np.uint8)]), x0 + bw / 2, y0 + bh / 2)
        msk = (tmp.sum(2) > 0)[..., None]
        f = np.where(msk, (tmp * sh).astype(np.uint8), f)
    top = rnd.choice([0, 0, int(H * .12), int(H * .22), int(H * .45)])
    if top:
        f[:top] = (f[:top] * .08).astype(np.uint8)
        f[max(top - 30, 0):top] = cv2.GaussianBlur(f[max(top - 30, 0):top + 30], (0, 0), 8)[:min(30, top)]
    f = cv2.GaussianBlur(f, (0, 0), 1.6)
    yellow = step % 2 == 0
    stops = [(0, "#001527"), (.35, "#014260"), (.6, "#156583"), (.85, "#9b8657"), (1, "#d8bc60")] if yellow else \
            [(0, "#001527"), (.4, "#014260"), (.7, "#2a86a6"), (1, "#a8d8e4")]
    return _map(f, _lut3(stops))


def _vcanvas(W, H):
    """Vertical/cuadrado: las figuras centradas se dibujan en un lienzo W x 1.3 W (medidas sobre el ancho) y
    _vplace lo coloca en el cuadro. Devuelve el alto del lienzo (H en horizontal)."""
    return H if PE.fmt(W, H) == "h" else min(H, int(W * 1.3))


def _vplace(m, W, H, cy=.44):
    """Coloca el lienzo m (Hv x W) en un cuadro H x W repitiendo la primera y la última fila."""
    hv = m.shape[0]
    if hv >= H:
        return m, 0
    top = int((H - hv) * cy)
    return cv2.copyMakeBorder(m, top, H - hv - top, 0, 0, cv2.BORDER_REPLICATE), top


def _mannequin(W, H):
    kk = ("mann", W, H)
    if kk in _C:
        return _C[kk]
    H0, H = H, _vcanvas(W, H)
    m = np.zeros((H, W), np.float32)
    cx = W // 2
    cv2.ellipse(m, (cx, int(H * .30)), (int(H * .17), int(H * .26)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)   # cabeza
    cv2.ellipse(m, (cx, int(H * .48)), (int(H * .10), int(H * .07)), 0, 0, 360, .9, -1, cv2.LINE_AA)    # barbilla
    cv2.rectangle(m, (cx - int(H * .08), int(H * .5)), (cx + int(H * .08), int(H * .72)), .75, -1)      # cuello
    cv2.ellipse(m, (cx, int(H * 1.02)), (int(H * .48), int(H * .30)), 0, 180, 360, .7, -1, cv2.LINE_AA)  # hombros
    cv2.ellipse(m, (cx - int(H * .18), int(H * .32)), (int(H * .02), int(H * .06)), 0, 0, 360, .85, -1)   # orejas
    cv2.ellipse(m, (cx + int(H * .18), int(H * .32)), (int(H * .02), int(H * .06)), 0, 0, 360, .85, -1)
    shade = np.clip(1.0 - np.abs(np.linspace(-1, 1, W))[None] * .35, 0, 1)
    vert = np.linspace(1.05, .7, H)[:, None]
    m = cv2.GaussianBlur(m, (0, 0), H * .012) * shade * vert
    nose = np.zeros_like(m)
    cv2.ellipse(nose, (cx + 8, int(H * .36)), (int(H * .012), int(H * .05)), 0, 0, 360, .12, -1)
    m = np.clip(m + cv2.GaussianBlur(nose, (0, 0), 6), 0, 1)
    m = _vplace(m, W, H0)[0]
    _C[kk] = m
    return m


def fm_mannequin(R, s, i, k):
    """Maniquí blanco sin rostro sobre negro (51.000-51.708, 18 f). Fijo + punch-in +13 % en el cuadro 11
    (51.458). Paleta #020308 / #737474 / #BCBBB8, desenfoque suave de foco."""
    W, H = R.W, R.H
    m = _mannequin(W, H)
    img = _map((m * 255).astype(np.uint8), _lut3([(0, "#020308"), (.5, "#737474"), (1, "#c4c3c0")]))
    sc = 1.13 if i >= s.get("punch", 11) else 1.0
    hv = _vcanvas(W, H)
    M = cv2.getRotationMatrix2D((W / 2, int((H - hv) * .44) + hv * .38), 0, sc)
    return cv2.warpAffine(img, M, (W, H))


def _robot(W, H, tone):
    key = ("robot", tone, W, H)
    if key in _C:
        return _C[key]
    H0, H = H, _vcanvas(W, H)
    cx = W // 2
    base = np.zeros((H, W), np.float32)
    cv2.ellipse(base, (cx, int(H * .48)), (int(H * .34), int(H * .58)), 0, 0, 360, .22, -1, cv2.LINE_AA)
    cv2.rectangle(base, (cx - int(H * .30), int(H * .22)), (cx + int(H * .30), int(H * .34)), .32, -1)   # visera de cejas
    light = np.zeros_like(base)
    for ex in (-1, 1):
        cv2.circle(light, (cx + ex * int(H * .14), int(H * .30)), int(H * .035), 1.0, 5, cv2.LINE_AA)       # ojos-anillo
        cv2.ellipse(light, (cx + ex * int(H * .14), int(H * .31)), (int(H * .09), int(H * .04)), 0, 0, 360, .45, -1)
    cv2.rectangle(light, (cx - int(H * .025), int(H * .30)), (cx + int(H * .025), int(H * .48)), .9, -1)     # nariz
    yy = np.linspace(0, 1, H)[:, None]
    under = np.clip(1 - np.abs(yy - .33) * 2.6, 0, 1) if tone == "orange" else np.clip(1 - np.abs(yy - .37) * 1.6, 0, 1)
    face = base * (.4 + under) + cv2.GaussianBlur(light, (0, 0), 3) * .8 + cv2.GaussianBlur(light, (0, 0), 25) * .6
    face = cv2.GaussianBlur(face, (0, 0), 2)
    _C[key] = _vplace(np.clip(face, 0, 1), W, H0)[0]
    return _C[key]


def fm_robot(R, s, i, k):
    """Rostro de robot. tone "orange" (51.750-52.167, 11 f): luz naranja desde abajo #AC390B sobre #000005,
    la luma sube 10.6->16.4 en el plano. tone "cyan" (52.208-52.542, 9 f): #001A26/#1A2A36/#61787F con banda
    de luz horizontal: gaussiana en y≈400 px, FWHM 260 px, pico de luma ~175, #A3A39C en modo pantalla."""
    W, H = R.W, R.H
    tone = s.get("tone", "orange")
    face = _robot(W, H, tone)
    p = i / max(s["dur"] - 1, 1)
    if tone == "orange":
        g = (np.clip(face * (0.85 + 0.5 * p), 0, 1) * 255).astype(np.uint8)
        return _map(g, _lut3([(0, "#000005"), (.3, "#1e0d09"), (.65, "#ac390b"), (1, "#ffb070")]))
    g = (face * 255).astype(np.uint8)
    img = _map(g, _lut3([(0, "#001a26"), (.35, "#1a2a36"), (.75, "#61787f"), (1, "#c8e4ea")])).astype(np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    hv = _vcanvas(W, H)                        # la banda sigue a la cara (lienzo W x 1.3 W en vertical)
    sig = 260 / 2.355 * hv / 1078
    band = np.exp(-.5 * ((yy - int((H - hv) * .44) - 400 * hv / 1078) / sig) ** 2)[..., None]
    col = np.array(_hex("#a3a39c"), np.float32)
    img = 255 - (255 - img) * (1 - band * col / 255 * 1.05)
    return np.clip(img, 0, 255).astype(np.uint8)


def fm_card(R, s, i, k):
    """Plano que se ENCOGE A TARJETA con 4 esquinas (57.958-58.708, 18 f) y cambio de contenido dentro
    de la tarjeta (chip, 58.708-58.917, 5 f). Medido: desde el cuadro 10 s(f)=0.47+0.53·0.6^f; tarjeta final
    ≈ 902×640; 4 cuadros #C8C8C8 de 27 px justo afuera de las esquinas; fondo navy #06070C.
    Barrido vertical de luces (ventanas estiradas hasta ~300 px, envolvente .3,.7,1,.8,.3) en los cuadros 4-7 y 15-17.
    s: {"content": "plate"|"chip", "src":..., "shrink_at": 10, "smear": [[4,8],[15,18]]}"""
    W, H = R.W, R.H
    content = s.get("content", "plate")
    f = np.full((H, W, 3), _hex("#06070c"), np.uint8)
    if content == "chip":
        side = int(790 * PE.corto(W, H) / 1078)
        chip = chip_texture(900)
        chip = cv2.resize(chip, (side, side))
        chip = PE.grade(chip, {"stops": [[0, "#06070c"], [.5, "#3a5a66"], [.8, "#848b8b"], [1, "#e0c070"]], "mix": .75})
        cx, cy = W / 2, H / 2
        tw = side / 2 + 13 * PE.corto(W, H) / 1078 / 2
        q = np.float32([[cx - side / 2, cy - side / 2], [cx + side / 2, cy - side / 2], [cx + tw, cy + side / 2], [cx - tw, cy + side / 2]])
        f = cv2.add(f, PE.warp(chip, q, W, H, cv2.BORDER_CONSTANT))
        x0, y0, x1, y1 = cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2
    else:
        sa = s.get("shrink_at", 10)
        sc = 1.0 if i < sa else .47 + .53 * .6 ** (i - sa + 1)
        pl = R.plate(s, i, s["dur"])
        pl = PE.grade(pl, s.get("look", "amber"))
        for a, b in s.get("smear", [[4, 8], [15, 18]]):
            if a <= i < b:
                env = [.3, .7, 1, .8, .3][min(i - a, 4)]
                hi = cv2.threshold(pl, 110, 255, cv2.THRESH_TOZERO)[1]
                pl = cv2.max(pl, PE.dir_blur(hi, int(300 * env) + 2, 90))
        cw, ch = sc * W, min(H, sc * W * .71)
        if PE.fmt(W, H) != "h":                # vertical: de cuadro completo a tarjeta 4:5 de 0.8 W
            t_ = (sc - .47) / .53
            cw = W * (.8 + .2 * t_)
            ch = H * t_ + cw * 1.25 * (1 - t_)
        x0, y0, x1, y1 = W / 2 - cw / 2, H / 2 - ch / 2, W / 2 + cw / 2, H / 2 + ch / 2
        small = cv2.resize(pl, (max(int(cw), 2), max(int(ch), 2)), interpolation=cv2.INTER_AREA) if ch < H else cv2.resize(pl, (int(cw), int(ch)))
        if sc < 1:
            PE.blit(f, np.dstack([small, np.full(small.shape[:2], 255, np.uint8)]), W / 2, H / 2)
        else:
            f = small[:H, :W].copy()
        if sc >= .999:
            return f
    sq, off = int(27 * PE.corto(W, H) / 1078), int(12 * PE.corto(W, H) / 1078)
    for (px, py, dx, dy) in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        ax = int(px + dx * off - (sq if dx < 0 else 0))
        ay = int(py + dy * off - (sq if dy < 0 else 0))
        cv2.rectangle(f, (ax, ay), (ax + sq, ay + sq), _hex("#c8c8c8"), -1)
    return f


def fm_swirl(R, s, i, k):
    """Inserto de remolino/tinta de 2 cuadros (58.917-59.000): fluido arremolinado con desenfoque rotacional.
    Cuadro 0 verde-teal-crema, cuadro 1 rojo-rosa-teal (#4A252E / #6A4D58 / #A1B0A0)."""
    W, H = R.W, R.H
    w, h = W // 2, H // 2
    n = _noise(h, w, 120, 40 + i, 4)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * (.55 + .05 * i), h * .45
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx ** 2 + dy ** 2) + 1
    th = np.arctan2(dy, dx) + 260 / (r ** .55) * (1 if i == 0 else -1)
    mapx = (cx + r * np.cos(th)).astype(np.float32)
    mapy = (cy + r * np.sin(th)).astype(np.float32)
    sw = cv2.remap(n, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    stops = [(0, "#0e2a26"), (.4, "#3a6a5e"), (.7, "#8aa898"), (1, "#e2dcc8")] if i == 0 else \
            [(0, "#2a0e16"), (.35, "#4a252e"), (.6, "#6a4d58"), (.85, "#a1b0a0"), (1, "#d8c8c8")]
    img = _map((sw * 255).astype(np.uint8), _lut3(stops))
    img = PE.rot_blur(img, 18, 10)
    return cv2.resize(img, (W, H))


def _bars_layer(W, H, n, seed, horizon, push, heights=None):
    """Barras 3D verdes en perspectiva (fila frente a cámara, punto de fuga al centro)."""
    rnd = random.Random(seed)
    f = np.full((H, W, 3), _hex("#01202c"), np.uint8)
    yy = np.linspace(0, 1, H)[:, None, None]
    f = (f * (0.6 + 0.6 * (1 - yy))).astype(np.uint8)
    hs = heights or [rnd.uniform(.25, .75) for _ in range(n)]
    span = W * 1.1 * push
    bw = span / n * .78
    vx = W / 2
    for j in range(n):
        x = W / 2 - span / 2 + (j + .5) * span / n
        top = horizon - hs[j] * H * .85 * push
        x0, x1 = int(x - bw / 2), int(x + bw / 2)
        y0, y1 = int(top), int(horizon)
        depth = int((x - vx) / W * 60 * push)                  # cara lateral hacia el punto de fuga
        front = _hex("#207469") if j % 3 else _hex("#24806e")
        cv2.rectangle(f, (x0, y0), (x1, y1), front, -1)
        side = np.int32([[x0 if depth > 0 else x1, y0], [x0 - depth if depth > 0 else x1 - depth, y0 - 14], [x0 - depth if depth > 0 else x1 - depth, y1], [x0 if depth > 0 else x1, y1]])
        cv2.fillPoly(f, [side], _hex("#1e7162"))
        cv2.rectangle(f, (x0, y0), (x1, y0 + 4), _hex("#5ad0a8"), -1)
        for xx in range(x0 + 4, x1, 7):                           # rayado vertical de la cara
            cv2.line(f, (xx, y0 + 6), (xx, y1), _hex("#1f7a62"), 1)
    glow = cv2.GaussianBlur(cv2.threshold(f, 90, 255, cv2.THRESH_TOZERO)[1], (0, 0), 18)
    return cv2.add(f, (glow * .25).astype(np.uint8)), hs


def fm_bars3d(R, s, i, k):
    """Gráfica 3D de ~22 barras verdes, estática, en dos planos (59.375-60.375).
    plane "a" (7 f): barras gigantes detrás de una silueta de auto con faros (CG). plane "b" (17 f): barras
    detrás de una azotea, empuje lento 1.00->1.02. Paleta #012936 / #207469 / #2A8977 (verde monocromo)."""
    W, H = R.W, R.H
    plane = s.get("plane", "a")
    p = i / max(s["dur"] - 1, 1)
    if plane == "a":
        f, _ = _bars_layer(W, H, s.get("n", 20 if PE.fmt(W, H) == "h" else 12), 3, H * .78, 1.0)
        car = np.zeros((H, W), np.uint8)
        cv2.ellipse(car, (W // 2, int(H * .86)), (int(W * .17), int(H * .16)), 0, 180, 360, 255, -1)
        cv2.rectangle(car, (int(W * .33), int(H * .82)), (int(W * .67), H), 255, -1)
        cv2.ellipse(car, (W // 2 + 30, int(H * .55)), (int(H * .035), int(H * .045)), 0, 0, 360, 255, -1)   # figura
        cv2.rectangle(car, (W // 2 + 5, int(H * .58)), (W // 2 + 60, int(H * .80)), 255, -1)
        f[car > 0] = _hex("#03141a")
        for ex in (-1, 1):
            cv2.circle(f, (W // 2 + ex * int(W * .12), int(H * .9)), 26, _hex("#7af0c0"), -1, cv2.LINE_AA)
        f = cv2.add(f, cv2.GaussianBlur(cv2.threshold(f, 200, 255, cv2.THRESH_TOZERO)[1], (0, 0), 30))
    else:
        f, _ = _bars_layer(W, H, s.get("n", 22 if PE.fmt(W, H) == "h" else 13), 9, H * .62, 1.0 + .02 * p)
        roof = np.int32([[0, H], [int(W * .08), int(H * .62)], [int(W * .92), int(H * .62)], [W, H]])
        cv2.fillPoly(f, [roof], _hex("#0c3a3e"))
        top = np.int32([[int(W * .22), int(H * .78)], [int(W * .3), int(H * .64)], [int(W * .7), int(H * .64)], [int(W * .78), int(H * .78)]])
        cv2.fillPoly(f, [top], _hex("#1a5a54"))
        n_ = (_noise(H, W, 30, 2) * 30).astype(np.uint8)
        f = cv2.add(f, cv2.merge([n_ // 3, n_, n_ // 2]))
    f[::5] = (f[::5] * .9).astype(np.uint8)
    return f


def fm_clouds_sun(R, s, i, k):
    """Nubes de tormenta con disco de sol y textos HUD diminutos (59.000-59.333, 9 f), deriva lenta.
    Paleta #070D18 / #0E273D / #874731. El sol queda en (0.47 W, 0.62 H)."""
    W, H = R.W, R.H
    pl = R.plate(s, i, s["dur"])
    f = PE.grade(pl, {"stops": [[0, "#070d18"], [.45, "#0e273d"], [.8, "#2a4a60"], [1, "#8a98a0"]], "mix": 1})
    sx, sy = int(W * .47 + i * 1.5), int(H * .62)
    glow = np.zeros_like(f, np.float32)
    cv2.circle(glow, (sx, sy), 160, (49, 71, 135), -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 90)
    f = np.clip(f + glow * 1.6, 0, 255).astype(np.uint8)
    cv2.circle(f, (sx, sy), 18, (220, 235, 245), -1, cv2.LINE_AA)
    cv2.circle(f, (sx, sy), 26, (120, 160, 220), 2, cv2.LINE_AA)
    fnt = cv2.FONT_HERSHEY_PLAIN
    for j, t in enumerate(("OBJ 04  ALT 9.2", "AZ 112.4", "TRK")):
        cv2.putText(f, t, (sx + 34, sy - 10 + j * 12), fnt, .7, (150, 170, 200), 1, cv2.LINE_AA)
    return f


def fm_chip_hand(R, s, i, k):
    """Chip en dedos con guante, macro (47.125-48.000, 21 f, 12 fps con "hold": 2).
    Paleta #00050B / #377188 / #A7946F: chip dorado inclinado ~30°, dedos azul petróleo desenfocados, deriva."""
    W, H = R.W, R.H
    f = np.zeros((H, W, 3), np.float32)
    rnd = random.Random(3)
    blob = np.zeros((H, W), np.float32)
    for (x, y, a, b, ang) in ((.25, .75, .2, .12, 30), (.75, .25, .18, .1, -20), (.82, .7, .16, .1, 60), (.15, .3, .12, .08, 10)):
        cv2.ellipse(blob, (int(x * W), int(y * H)), (int(a * W), int(b * W)), ang, 0, 360, 1.0, -1)
    blob = cv2.GaussianBlur(blob, (0, 0), 40)
    f += blob[..., None] * np.array(_hex("#377188"), np.float32)
    side = int(H * .62) if PE.fmt(W, H) == "h" else int(W * .74)
    chip = cv2.resize(chip_texture(900), (side, side)).astype(np.float32)
    ang = 32 + i * .4
    cx, cy = W * .5 + i * 1.2, H * .48 - i * .8
    M = cv2.getRotationMatrix2D((side / 2, side / 2), ang, 1.0)
    M[0, 2] += cx - side / 2
    M[1, 2] += cy - side / 2
    c = cv2.warpAffine(chip, M, (W, H))
    m = cv2.warpAffine(np.ones((side, side), np.float32), M, (W, H))[..., None]
    f = f * (1 - m) + c * m
    f = cv2.GaussianBlur(f, (0, 0), 2.5)
    out = f.astype(np.uint8)
    return PE.grade(out, {"stops": [[0, "#00050b"], [.4, "#123a4a"], [.7, "#377188"], [.9, "#a7946f"], [1, "#e8c880"]], "mix": .9})


# ----------------------------------------------------------------------------- transiciones (TRANS)
def tr_edge_sweep(A, B, i, n, p, seed):
    """Barrido del borde desenfocado del ocular (57.250-57.333, 2 f): el ocular sigue bajando; dentro del
    tubo queda negro, fuera se ve el plano nuevo muy desenfocado, con un aro gris borroso entre ambos.
    Cuadro -1 (último del ocular, 57.208): cima en y≈130; cuadro 0 (primero del cielo, 57.250): cima en y≈640."""
    H, W = B.shape[:2]
    top = {-1: 130, 0: 640}.get(i, 1000) * H / 1078
    Rr = W * .75
    cy = top + Rr
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - W / 2) ** 2 + (yy - cy) ** 2)
    blurB = cv2.GaussianBlur(B, (0, 0), 5).astype(np.float32)
    inside = np.clip((Rr - d) / 40 + .5, 0, 1)[..., None]
    ring = np.exp(-((d - Rr - 60) / 70) ** 2)[..., None]
    cream = np.array([150, 162, 172], np.float32)
    tube = np.array([14, 8, 6], np.float32) + 10 * np.exp(-((Rr - d) / 120) ** 2)[..., None]
    out = (blurB * (1 - ring) + cream * ring) * (1 - inside) + tube * inside
    return np.clip(out, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- gráficos (GFX)
def g_bigword(frame, g, lf, W, H, seed, R):
    """TÍTULO GRANDE de una palabra sobre el rostro (51.750-52.542, 20 f, cruza un corte).
    Medido: Bold, interletrado −4 %, #FFFFFF, bbox ≈ 41 % W, altura de x 97 px (9 % H), línea base y≈632 (58.6 % H)."""
    px = int(g.get("size", .168) * H)
    if PE.fmt(W, H) != "h":                    # vertical: la palabra llena 0.88 W como máximo
        px = int(g.get("size", .168) * PE.corto(W, H))
        w0 = PE.text_rgba(g["text"], px, g.get("weight", "Bold"), "#ffffff", -0.04).shape[1]
        px = int(px * min(1.0, .88 * W / w0))
    rg = PE.text_rgba(g["text"], px, g.get("weight", "Bold"), "#ffffff", -0.04)
    asc = PE.font(g.get("weight", "Bold"), px).getmetrics()[0]
    pad = (rg.shape[0] - (asc + PE.font(g.get("weight", "Bold"), px).getmetrics()[1])) // 2
    base_y = g.get("y", .586) * H
    cy = base_y - asc - pad + rg.shape[0] / 2
    PE.blit(frame, rg, g.get("x", .503) * W, cy, 1.0)


SHOTS = {"fm_ocular": fm_ocular, "fm_moonsky": fm_moonsky, "fm_split": fm_split, "fm_spin_bill": fm_spin_bill,
         "fm_bills_count": fm_bills_count, "fm_mannequin": fm_mannequin, "fm_robot": fm_robot, "fm_card": fm_card,
         "fm_swirl": fm_swirl, "fm_bars3d": fm_bars3d, "fm_clouds_sun": fm_clouds_sun, "fm_chip_hand": fm_chip_hand}
GFX = {"fm_bigword": g_bigword}
TRANS = {"fm_edge_sweep": tr_edge_sweep}
def p_inv(f, p, i, s, R):
    """Negativo solo del material en los cuadros [start, end) de un plano generado (el subtítulo queda blanco).
    Réplica de 47.083-47.250: 1 f saliente + 4 f entrante (2 imágenes a 12 fps)."""
    return cv2.bitwise_not(f) if p.get("start", 0) <= i < p.get("end", 1) else f


POST = {"fm_inv": p_inv}
