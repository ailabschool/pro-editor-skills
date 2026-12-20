"""Plugin c_dinero_tierra: tramo 9.583-16.125 s del original (cuadros 230-386).

Escenas generadas (SHOTS):
  humo      - humo azul con brillo ámbar, empuje 1.005/f, 2 cuadros de negativo solo del material al entrar.
  tierra    - campo de estrellas con Tierra diminuta (quieta ~19 f) y ZAMBULLIDA hasta las nubes.
  rafaga    - 16 clips de 1 cuadro con etiqueta mono "\\ nombre \\" y cuadro de iris negro.
  tiza      - mano (desenfocada) escribiendo con gis en pizarrón macro.
  formulas  - fórmulas cian tipo LaTeX sobre azul petróleo que se transforman cada 2-3 cuadros.
Generadores de imágenes fijas (usados por examples/paridad/c_dinero_tierra/gen_assets.py):
  gen_billete_letras, gen_billete_ojo, gen_fajo, gen_boveda, gen_silueta, gen_pizarron, gen_aula, gen_manuscrito.
Todo el material es procedural (sin personas reales ni marcas): guilloché, grabado por líneas, ruido fbm.
"""
import math, os, random, functools
import numpy as np, cv2

PE = globals().get("PE")   # el motor inyecta el módulo proedit antes de ejecutar este archivo

def _pe():
    global PE
    if PE is None:
        import sys
        PE = sys.modules.get("proedit") or sys.modules.get("__main__")
    return PE

# ----------------------------------------------------------------------------- utilidades
def hexc(h):
    h = h.lstrip("#"); return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)

def ramp(v, stops):
    """Mapa de degradado: v (HxW 0-1) -> BGR float con paradas [(pos, '#hex'), ...]."""
    out = np.zeros(v.shape + (3,), np.float32)
    xs = [p for p, _ in stops]; cs = [hexc(c) for _, c in stops]
    for ch in range(3):
        out[..., ch] = np.interp(v, xs, [c[ch] for c in cs])
    return out

def fbm(h, w, seed, oct=6, base=4, pers=.55):
    """Ruido fractal (suma de octavas de rejillas aleatorias interpoladas), normalizado 0-1."""
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0
    for o in range(oct):
        g = rng.random((base * 2 ** o + 2, int(base * 2 ** o * w / h) + 2)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= pers
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)

def _font(path, px):
    from PIL import ImageFont
    return ImageFont.truetype(path, px)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

def engrave(tone, period=12, ang=0.0, wob=5.0, seed=0):
    """Grabado de buril: líneas paralelas onduladas cuyo grosor crece con la oscuridad 'tone' (0 claro .. 1 oscuro).
    Devuelve tinta 0-1 (1 = tinta)."""
    h, w = tone.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(ang)
    u = -xx * math.sin(a) + yy * math.cos(a)
    u = u + wob * np.sin(xx * .021 + seed) + wob * .6 * np.sin(yy * .017 + 2 * seed)
    ph = (u / period) % 1.0
    d = np.abs(ph - .5) * 2          # 0 en el centro de la línea, 1 en el hueco
    return np.clip((tone * 1.05 - d) / .12 + .5, 0, 1)

def guilloche(h, w, cx, cy, R, n=60, seed=0):
    """Roseta guilloché: superposición de epitrocoides finas (tinta 0-1)."""
    m = np.zeros((h, w), np.uint8)
    t = np.linspace(0, 2 * math.pi, 4000)
    for k in range(n):
        ph = k * 2 * math.pi / n
        r = R * (1 + .18 * np.sin(9 * t + ph) + .07 * np.sin(23 * t - ph))
        pts = np.stack([cx + r * np.cos(t + ph * .1), cy + r * .62 * np.sin(t + ph * .1)], 1).astype(np.int32)
        cv2.polylines(m, [pts], True, 255, 1, cv2.LINE_AA)
    return m.astype(np.float32) / 255

def paper(h, w, seed, lo="#2e4a48", hi="#8fa8a0"):
    n = fbm(h, w, seed, 5, 3) * .5 + fbm(h, w, seed + 1, 3, 40) * .5
    return ramp(n * .35 + .6, [(0, lo), (1, hi)])

# ----------------------------------------------------------------------------- imágenes fijas
def gen_billete_letras(W=2600, H=1500):
    """Billete macro con letras grabadas en diagonal (escena 10.042 s, 6 f). Guilloché fino + leyenda serif
    rellena de rayado. Paleta medida: medio #2E4A48, altas #8FA8A0."""
    from PIL import Image, ImageDraw
    pap = paper(H, W, 11)
    ink = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ink = np.maximum(ink, .35 * (np.sin((xx * .7 + yy) * .09 + 3 * np.sin(xx * .004)) > .82))
    ink = np.maximum(ink, .8 * guilloche(H, W, W * .2, H * .75, 420, 70, 1))
    txt = Image.new("L", (W, H), 0); d = ImageDraw.Draw(txt)
    d.text((W * .30, H * .08), "BANCO DE LA IA", font=_font(SERIF_B, 250), fill=255)
    d.text((W * .40, H * .44), "EN DATOS CONFIAMOS", font=_font(SERIF_B, 150), fill=255)
    d.text((W * .05, H * .62), "AI LAB  ·  SERIE 2026", font=_font(SERIF_B, 110), fill=255)
    t = np.asarray(txt).astype(np.float32) / 255
    M = cv2.getRotationMatrix2D((W / 2, H / 2), -34, 1.0)
    t = cv2.warpAffine(t, M, (W, H))
    hatch = engrave(np.full((H, W), .55, np.float32), 7, 30)
    ink = np.maximum(ink, t * (.55 + .45 * hatch))
    out = pap * (1 - ink[..., None] * .82)
    # profundidad de campo macro: nítido en una franja diagonal
    blur = cv2.GaussianBlur(out, (0, 0), 9)
    band = np.clip(1 - np.abs((xx - W * .55) * .55 + (yy - H * .5) * .85) / (H * .32), 0, 1)
    out = out * band[..., None] + blur * (1 - band[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)

def gen_billete_ojo(W=2600, H=1500):
    """Retrato grabado macro: un ojo genérico hecho con rayado de buril (escena 10.292 s, 8 f).
    Paleta medida: medio #4B4A46, altas #9A9188 (crema desaturado); sombra baja desenfocada abajo."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * .46, H * .30
    tone = .12 + .10 * fbm(H, W, 5, 4, 3)
    ex, ey = (xx - cx) / 330, (yy - cy) / 150
    eye = ex ** 2 + ey ** 2
    tone += .45 * np.exp(-((xx - cx - 60) ** 2 / 2 / 420 ** 2 + (yy - cy + 60) ** 2 / 2 / 200 ** 2))  # cuenca
    brow = np.exp(-(((yy - (cy - 190 + ((xx - cx) / 420) ** 2 * 90)) / 55) ** 2)) * (np.abs(xx - cx - 80) < 520)
    tone += .5 * brow
    tone = np.where(eye < 1, .10, tone)                          # blanco del ojo
    ir = np.hypot(xx - cx + 40, yy - cy) / 120
    tone = np.where((ir < 1) & (eye < 1.05), .7 + .2 * np.sin(np.arctan2(yy - cy, xx - cx + 40) * 30), tone)
    tone = np.where(ir < .42, 1.0, tone)
    tone = np.where(np.hypot(xx - cx + 10, yy - cy + 40) < 26, 0, tone)       # brillo
    lid = np.abs(eye - 1) < .06
    tone = np.where(lid, 1.0, tone)
    tone += .5 * np.clip((yy - H * .78) / (H * .22), 0, 1)       # sombra inferior
    ink = engrave(np.clip(tone, 0, 1), 11, 8, 7, 2)
    ink = np.maximum(ink, .5 * engrave(np.clip(tone - .45, 0, 1) * 1.6, 9, -40, 3, 4))
    pap = paper(H, W, 21, "#4b4a46", "#a39a90")
    out = pap * (1 - ink[..., None] * .85)
    blur = cv2.GaussianBlur(out, (0, 0), 10)
    band = np.clip(1 - np.abs(yy - cy - 80) / (H * .38), 0, 1) ** .7
    out = out * band[..., None] + blur * (1 - band[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)

def gen_fajo(W=2600, H=1500):
    """Fajo de billetes de canto sobre negro con dos puntos de bokeh arriba (escena 10.625 s, 7 f).
    Banda de cantos y=0.40-0.66, altas #A1A69E, fondo #000000."""
    out = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(7)
    xx = np.arange(W, dtype=np.float32)
    y0, y1 = H * .40, H * .66
    n = 70
    for k in range(n):
        q = k / n
        y = y0 + (y1 - y0) * q + 14 * np.sin(xx / 380 + k * .3) + 6 * np.sin(xx / 97 + k)
        b = 170 + 70 * rng.random() - 60 * abs(q - .45)
        col = np.array([b * .93, b * .98, b * .95])
        pts = np.stack([xx, y], 1).astype(np.int32)
        cv2.polylines(out, [pts], False, col.tolist(), int(rng.integers(2, 6)), cv2.LINE_AA)
    for bx in (.38, .66):   # fajillas oscuras
        cv2.rectangle(out, (int(W * bx), int(y0 - 20)), (int(W * bx + 90), int(y1 + 20)), (18, 22, 22), -1)
    sharp = out.copy()
    out = cv2.GaussianBlur(out, (0, 0), 14)
    yy = np.arange(H, dtype=np.float32)[:, None]
    band = np.clip(1 - np.abs(yy - H * .52) / (H * .10), 0, 1)
    out = sharp * band[..., None] + out * (1 - band[..., None])
    for bx, by, r in ((.42, .07, 22), (.60, .09, 18)):
        bk = np.zeros((H, W), np.float32); cv2.circle(bk, (int(W * bx), int(H * by)), r, 1, -1, cv2.LINE_AA)
        bk = cv2.GaussianBlur(bk, (0, 0), 4)
        out += bk[..., None] * np.array([150, 190, 200])
    return np.clip(out, 0, 255).astype(np.uint8)

def gen_boveda(W=2600, H=1500):
    """Bóveda oscura muy desenfocada con un solo brillo metálico (escena 10.917 s, 6 f). #01080A / #1E3A3A."""
    out = np.full((H, W, 3), hexc("#02090b"), np.float32)
    for k in range(9):   # estantes/fajos verticales
        x = int(W * (.25 + k * .065))
        cv2.rectangle(out, (x, int(H * .12)), (x + int(W * .045), int(H * .70)), (40 + 6 * (k % 3), 52, 34), -1)
    cv2.rectangle(out, (int(W * .2), int(H * .7)), (int(W * .85), int(H * .74)), (30, 40, 26), -1)
    out = cv2.GaussianBlur(out, (0, 0), 28)
    hl = np.zeros((H, W), np.float32)
    cv2.ellipse(hl, (int(W * .34), int(H * .86)), (70, 110), 0, 0, 360, 1, -1)
    hl = cv2.GaussianBlur(hl, (0, 0), 16)
    out += hl[..., None] * np.array([150, 160, 130])
    return np.clip(out, 0, 255).astype(np.uint8)

def _figure(m, cx, base_y, hgt, shirt=None):
    """Silueta genérica de pie (de espaldas): cabeza, hombros, torso y piernas."""
    u = hgt / 10
    cv2.ellipse(m, (int(cx), int(base_y - 9.1 * u)), (int(.55 * u), int(.7 * u)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    torso = np.array([[cx - 1.3 * u, base_y - 8.1 * u], [cx + 1.3 * u, base_y - 8.1 * u], [cx + 1.1 * u, base_y - 4.6 * u],
                      [cx - 1.1 * u, base_y - 4.6 * u]], np.int32)
    cv2.fillConvexPoly(m, torso, 255, cv2.LINE_AA)
    for sx in (-1, 1):
        leg = np.array([[cx + sx * .1 * u, base_y - 4.8 * u], [cx + sx * 1.0 * u, base_y - 4.8 * u],
                        [cx + sx * .8 * u, base_y], [cx + sx * .25 * u, base_y]], np.int32)
        cv2.fillConvexPoly(m, leg, 255, cv2.LINE_AA)

def gen_silueta(W=1920, H=1080):
    """Silueta de espaldas frente a un diagrama de árbol en la pared (escena 14.250 s, 5 f).
    Lámina iluminada x 0.29-0.70, y 0.0-0.62; figura oscura a la derecha. #000002 / #00141D / #8CA5A6."""
    out = np.full((H, W, 3), hexc("#00090d"), np.float32)
    x0, x1, y0, y1 = int(W * .29), int(W * .70), int(-H * .02), int(H * .64)
    sheet = np.zeros((H, W), np.float32); sheet[y0:y1, x0:x1] = 1
    lum = np.exp(-(((np.arange(W) - W * .5) / (W * .25)) ** 2))[None, :] * np.exp(-(((np.arange(H) - H * .25) / (H * .45)) ** 2))[:, None]
    out += (sheet * lum)[..., None] * (hexc("#8ca5a6") - hexc("#00090d")) * .9
    rnd = random.Random(3)
    for gen, ny in enumerate((.10, .25, .40, .52)):    # diagrama genealógico: cuadros y círculos unidos
        n = [3, 5, 7, 8][gen]
        for j in range(n):
            x = x0 + (x1 - x0) * (j + .5) / n; y = H * ny
            c = (20, 30, 32)
            if rnd.random() < .5: cv2.rectangle(out, (int(x - 11), int(y - 11)), (int(x + 11), int(y + 11)), c, -1 if rnd.random() < .4 else 2)
            else: cv2.circle(out, (int(x), int(y)), 11, c, -1 if rnd.random() < .4 else 2, cv2.LINE_AA)
            cv2.line(out, (int(x), int(y - 30)), (int(x), int(y - 14)), c, 2)
            cv2.line(out, (int(x - 25), int(y - 30)), (int(x + 25), int(y - 30)), c, 2)
            cv2.line(out, (int(x - 10), int(y + 26)), (int(x + rnd.randint(0, 12)), int(y + 26)), c, 2)
    # mueble bajo (archivero)
    cv2.rectangle(out, (int(W * .32), int(H * .78)), (int(W * .52), int(H * 1.0)), (14, 22, 24), -1)
    m = np.zeros((H, W), np.uint8)
    _figure(m, W * .66, H * 1.35, H * 1.0)
    cv2.ellipse(m, (int(W * .66), int(H * .335)), (38, 30), 0, 0, 360, 255, -1)    # chongo
    m = cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32) / 255
    out = out * (1 - m[..., None]) + m[..., None] * hexc("#010203")
    return np.clip(out, 0, 255).astype(np.uint8)

def _scribble(img, x0, y0, x1, y1, rows, color, thick, seed, size=14):
    rnd = random.Random(seed)
    for r in range(rows):
        y = y0 + (y1 - y0) * (r + .5) / rows
        x = x0 + rnd.uniform(0, 30)
        while x < x1 - 20:
            wl = rnd.uniform(20, 90)
            xs = np.linspace(x, x + wl, int(wl / 2))
            ys = y + size * .45 * np.sin(xs * rnd.uniform(.25, .45) + rnd.random() * 6) * np.sin(xs * .05 + r)
            cv2.polylines(img, [np.stack([xs, ys], 1).astype(np.int32)], False, color, thick, cv2.LINE_AA)
            x += wl + rnd.uniform(10, 30)

def gen_pizarron(W=1920, H=1080):
    """Plano general: hombre de pie ante un pizarrón largo en un salón institucional (escena 14.458 s, 12 f).
    Pizarrón x 0.14-0.86, y 0.40-0.62; figura centrada (camisa clara). #01070A / #202F2E / #58766B."""
    wall = ramp(fbm(H, W, 31, 5, 3) * .3 + .45, [(0, "#0e1a1a"), (1, "#3a4c48")])
    out = wall.copy()
    for x in range(0, W, 120):
        cv2.line(out, (x, 0), (x, int(H * .78)), (20, 30, 30), 2)
    cv2.line(out, (0, int(H * .78)), (W, int(H * .78)), (18, 26, 26), 3)
    out[int(H * .78):] = ramp(fbm(H - int(H * .78), W, 33, 4, 3) * .4 + .2, [(0, "#050a0a"), (1, "#2a3330")])
    bx0, bx1, by0, by1 = int(W * .14), int(W * .86), int(H * .40), int(H * .62)
    cv2.rectangle(out, (bx0 - 8, by0 - 8), (bx1 + 8, by1 + 8), (40, 50, 55), -1)
    out[by0:by1, bx0:bx1] = hexc("#0b1414")
    _scribble(out, bx0 + 30, by0 + 20, bx1 - 30, by1 - 15, 6, (120, 130, 125), 1, 4, 10)
    cv2.rectangle(out, (int(W * .09), int(H * .44)), (int(W * .12), int(H * .58)), (40, 80, 120), -1)   # tablero de corcho
    for cx in (.80, .90):
        cv2.rectangle(out, (int(W * cx), int(H * .70)), (int(W * cx + 60), int(H * .82)), (28, 32, 34), 3)  # sillas
    m = np.zeros((H, W), np.uint8); _figure(m, W * .50, H * .92, H * .42)
    shirt = np.zeros((H, W), np.uint8); _figure(shirt, W * .50, H * .92, H * .42)
    shirt[int(H * .70):] = 0
    out = out * (1 - (m[..., None] / 255.)) + (m[..., None] / 255.) * hexc("#0a0d0f")
    out = out * (1 - (shirt[..., None] / 255.)) + (shirt[..., None] / 255.) * hexc("#b5c4c4")
    return np.clip(cv2.GaussianBlur(out, (0, 0), 1.2), 0, 255).astype(np.uint8)

def gen_aula(W=1920, H=1080):
    """Aula con muro de pizarrones blancos (escena 14.958 s, 10 f): 3 columnas de paneles claros, huecos oscuros,
    figura pequeña abajo a la izquierda. #010105 / #8A948A / #AFB4AC."""
    out = np.full((H, W, 3), hexc("#05080a"), np.float32)
    cols = [(.0, .27), (.29, .56), (.58, .86)]
    for c, (a, b) in enumerate(cols):
        for r, (p, q) in enumerate([(.02, .37), (.39, .70), (.72, .98)]):
            x0, x1, y0, y1 = int(W * a), int(W * b), int(H * p), int(H * q)
            out[y0:y1, x0:x1] = hexc("#b4b9b1") * (0.92 + .08 * np.linspace(1, 0, x1 - x0))[None, :, None]
            _scribble(out, x0 + 15, y0 + 15, x1 - 40, y1 - 20, 5, (95, 100, 96), 1, 10 * c + r, 8)
            cv2.rectangle(out, (x0, y0), (x1, y1), (60, 66, 62), 3)
    m = np.zeros((H, W), np.uint8); _figure(m, W * .07, H * .97, H * .30)
    out = out * (1 - m[..., None] / 255.) + (m[..., None] / 255.) * hexc("#c8d0d0")
    cv2.ellipse(out, (int(W * .07), int(H * .655)), (14, 17), 0, 0, 360, (20, 25, 30), -1)
    return np.clip(cv2.GaussianBlur(out, (0, 0), 1.5), 0, 255).astype(np.uint8)

def gen_manuscrito(W=2400, H=1350):
    """Manuscrito macro con letra cursiva y poca profundidad de campo (escena 15.375 s, 18 f). Sepia #5A584D/#8A8476."""
    out = paper(H, W, 41, "#4a4840", "#9a9484")
    ink = np.zeros((H, W, 3), np.float32)
    _scribble(ink, 40, 40, W - 40, H - 40, 13, (1, 1, 1), 3, 77, 30)
    out = out * (1 - .55 * ink)
    yy = np.arange(H, dtype=np.float32)[:, None]
    blur = cv2.GaussianBlur(out, (0, 0), 7)
    band = np.clip(1 - np.abs(yy - H * .55) / (H * .45), 0, 1) ** .6
    out = out * band[..., None] + blur * (1 - band[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- escenas animadas
@functools.lru_cache(4)
def _humo_fields(w, h):
    a = fbm(h, w, 101, 6, 3); b = fbm(h, w, 202, 6, 3); c = fbm(h, w, 303, 4, 2)
    return a, b, c

def humo(R, s, i, k):
    """Humo azul con brillo ámbar arriba a la derecha (orig. 9.583 s, 11 f = 2 de negativo + 9).
    Medido: sombra #000206, medio #003C5C, altas #7E938D; empuje 1.005/f; cuadros 0-1 en negativo del material
    (el subtítulo queda blanco). Parámetros: inv_head (2), push (1.005)."""
    W, H = R.W, R.H
    w, h = 480, 270
    a, b, c = _humo_fields(w, h)
    t = i * .012
    M = np.float32([[1, 0, -t * 60], [0, 1, t * 25]])
    a2 = cv2.warpAffine(a, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wx = xx + (b - .5) * 70; wy = yy + (c - .5) * 70
    d = cv2.remap(a2, wx, wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    d = np.clip((d - .12) * 1.5, 0, 1) * np.clip(1.35 - yy / h * .8, 0, 1)
    col = ramp(d, [(0, "#000206"), (.35, "#00243a"), (.6, "#003c5c"), (.85, "#2f6f8c"), (1, "#7e938d")])
    amber = np.exp(-(((xx / w - .86) / .16) ** 2 + ((yy / h - .12) / .2) ** 2)) * d ** 1.5
    col += amber[..., None] * (hexc("#d09a50") - col) * .8
    f = cv2.resize(col, (W, H), interpolation=cv2.INTER_CUBIC)
    sc = s.get("push", 1.005) ** i * 1.02
    M2 = cv2.getRotationMatrix2D((W / 2, H / 2), 0, sc)
    f = cv2.warpAffine(f, M2, (W, H), borderMode=cv2.BORDER_REFLECT)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if i < s.get("inv_head", 2):
        f = cv2.bitwise_not(f).astype(np.float32)
        f = np.clip((f - 40) * .95, 0, 255) * np.array([.55, .85, 1.1])   # negativo calibrado: naranja #C87A30
        f = np.clip(f, 0, 255).astype(np.uint8)
    return f

@functools.lru_cache(2)
def _stars(W, H):
    rng = np.random.default_rng(9)
    f = np.full((H, W, 3), hexc("#000409"), np.float32)
    n = 4200
    xs, ys = rng.integers(0, W, n), rng.integers(0, H, n)
    br = rng.random(n) ** 4 * 230 + 30
    for x, y, b in zip(xs, ys, br):
        f[y, x] = (b * .95, b, b)
    f = np.maximum(cv2.GaussianBlur(f, (0, 0), .7) * 2.2, f)
    return np.clip(f, 0, 255)

_cloud_cache = {}
def _clouds(R, path):
    if path not in _cloud_cache:
        if path == "procedural":      # nubes procedurales: océano teal + bandas de nubes crema (ruido fbm deformado)
            n = fbm(1024, 1024, 77, 7, 5, .6); w2 = fbm(1024, 1024, 78, 4, 2)
            yy, xx = np.mgrid[0:1024, 0:1024].astype(np.float32)
            n = cv2.remap(n, xx + (w2 - .5) * 160, yy + (w2 - .5) * 90, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            c = np.clip((n - .28) * 2.2, 0, 1)
            src = ramp(c, [(0, "#000000"), (.25, "#3a3a3a"), (.7, "#c0c0c0"), (1, "#ffffff")]).astype(np.uint8)
        else:
            src = R.source(path).frame(2.0)
        _cloud_cache[path] = src
    return _cloud_cache[path]

def tierra(R, s, i, k):
    """Campo de estrellas con Tierra diminuta en el centro y zambullida hasta las nubes (orig. 11.167 s, 32 f).
    Medido: quieta 19 f (diámetro ~45 px), cuadro 19 = primer salto (escala x1.8), luego por cuadro
    1.39 x6 (saturado) y 1.31, 1.27, 1.22, 1.19, 1.20 (frenado); desenfoque radial ~100 px; nubes crema #CBC1B0
    con sombras teal #082E41. Cuadro 31 = mezcla 50 % con el primer clip de la ráfaga (s['blend_last']).
    Parámetros: quieto (19; no usar "hold", que el motor interpreta como impresión a pasos), d0 (150 px), ratios, clouds (ruta del material de nubes)."""
    W, H = R.W, R.H
    PEm = _pe()
    hold = s.get("quieto", 19)
    ratios = s.get("ratios", [1.33, 2.0, 1.42, 1.47, 1.53, 1.33, 1.31, 1.27, 1.22, 1.19, 1.2, 1.1, 1.05])
    sc, prev = 1.0, 1.0
    for j in range(max(0, i - hold + 1)):
        prev = sc; sc *= ratios[min(j, len(ratios) - 1)]
    r = s.get("d0", 45) / 2 * sc
    f = _stars(W, H).copy() if r < W else np.zeros((H, W, 3), np.float32)
    cl = _clouds(R, s.get("clouds", "procedural")).astype(np.float32)
    # textura de nubes sobre esfera (abultamiento) con luz desde arriba-izquierda
    side = int(min(2 * r, 4 * W))
    if side >= 4:
        tex_s = max(side, 8)
        cxE, cyE = W * .49, H * .50
        x0, y0 = int(cxE - r), int(cyE - r)
        X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + side, W), min(y0 + side, H)
        if X1 > X0 and Y1 > Y0:
            yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
            nx, ny = (xx - cxE) / r, (yy - cyE) / r
            rho = np.sqrt(nx ** 2 + ny ** 2)
            inside = rho < 1
            k_ = np.where(inside, np.arcsin(np.clip(rho, 0, .999)) / (rho + 1e-6) / (math.pi / 2) * 1.2, 1)
            th, tw = cl.shape[:2]
            zoom_tex = sc ** .45     # la textura crece ~sc^0.55: siempre hay detalle de nubes al llegar
            u = (nx * k_ * zoom_tex * .5 + .5) * (tw - 1); v = (ny * k_ * zoom_tex * .5 * tw / th + .5) * (th - 1)
            tex = cv2.remap(cl, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            lo_, hi_ = np.percentile(cl, 3), np.percentile(cl, 97)      # estirar contraste del material
            tex = np.clip((tex - lo_) / (hi_ - lo_ + 1e-3) * 255, 0, 255)
            tex = PEm.grade(np.clip(tex, 0, 255).astype(np.uint8), {"stops": [[0, "#03141c"], [.4, "#0b3a52"], [.72, "#8a8676"], [1, "#cbc1b0"]], "mix": 1}).astype(np.float32)
            shade = np.clip(1.15 - .55 * np.clip(rho, 0, 1) ** 3 - .25 * (nx + ny), .25, 1.2)
            edge = np.clip((1 - rho) * r / 2, 0, 1)
            if r > W * 1.2:
                edge = np.ones_like(edge); shade = np.ones_like(shade)
            a = edge[..., None]
            f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1] * (1 - a) + tex * shade[..., None] * a
            if r < W:   # halo atmosférico
                glow = np.clip(1 - np.abs(rho - 1) * 8, 0, 1) * (rho > .9)
                f[Y0:Y1, X0:X1] += glow[..., None] * np.array([90, 70, 40]) * .5
    f = np.clip(f, 0, 255).astype(np.uint8)
    ratio = sc / prev if i >= hold else 1.0
    if ratio > 1.03:
        f = PEm.zoom_blur(f, min((ratio - 1) * 1.1, .5))
    if s.get("blend_last") and i == s["dur"] - 1:
        b = R.source(s["blend_last"]).frame(1.0)
        b = PEm.grade(PEm.warp(b, PEm.quad(b.shape[1], b.shape[0], W, H), W, H), {"stops": [[0, "#0d1a08"], [.5, "#6f7a2a"], [1, "#d9d79a"]], "mix": 1})
        f = cv2.addWeighted(f, .5, b, .5, 0)
    return f

RAFAGA_LOOKS = [
    {"stops": [[0, "#06140f"], [.5, "#3c7f74"], [1, "#d6cfb4"]], "mix": 1},
    {"stops": [[0, "#0a0610"], [.5, "#7b4f7a"], [1, "#e0c3d6"]], "mix": 1},
    {"stops": [[0, "#02080e"], [.5, "#25546a"], [1, "#b8c6c2"]], "mix": 1},
    {"stops": [[0, "#120802"], [.5, "#a8661c"], [1, "#efd9a0"]], "mix": 1},
    {"stops": [[0, "#030807"], [.5, "#3c5a46"], [1, "#c8cbb5"]], "mix": 1},
    {"stops": [[0, "#14040a"], [.5, "#b4475f"], [1, "#f0c9c9"]], "mix": 1},
]

def rafaga(R, s, i, k):
    """Ráfaga de clips de 1 cuadro (orig. 12.500 s, 16 f). Cuadro 0 = iris negro (círculo que tapa casi todo
    sobre un clip oscuro); cuadros 1-15 = un clip distinto por cuadro, cada uno con su paleta empujada a sombras
    teal / altas crema, algunos en negativo; etiqueta mono "\\ Nombre-con-guiones \\" centrada detrás del subtítulo
    (~18 px de altura de mayúscula, gris claro ~60 %). Parámetros: srcs, tags, invert (índices), iris (cuadro)."""
    W, H = R.W, R.H
    PEm = _pe()
    srcs = s["srcs"]; src = srcs[i % len(srcs)]
    im = R.source(src).frame(1.0 + (i * .37) % 3)
    rnd = random.Random(i * 31 + 7)
    q = PEm.quad(im.shape[1], im.shape[0], W, H, 1.0 + rnd.uniform(0, .25), rnd.uniform(-.03, .03), rnd.uniform(-.03, .03), rnd.choice([0, 0, 90, -90, 180]) if i % 5 == 3 else 0)
    f = PEm.warp(im, q, W, H)
    f = PEm.grade(f, RAFAGA_LOOKS[i % len(RAFAGA_LOOKS)])
    if i in s.get("invert", []):
        f = cv2.convertScaleAbs(cv2.bitwise_not(f), alpha=.85, beta=30)
    if i == s.get("iris", 0):
        f = cv2.convertScaleAbs(f, alpha=.35)
        cv2.circle(f, (int(W * .47), int(H * .55)), int(.62 * (H if PEm.fmt(W, H) == "h" else max(W, H) * .6)), (2, 3, 4), -1, cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 6)
    tags = s.get("tags", [])
    if tags:
        from PIL import Image, ImageDraw
        img = Image.fromarray(f); d = ImageDraw.Draw(img, "RGBA")
        fnt = _font(MONO, int(.024 * (H if PEm.fmt(W, H) == "h" else PEm.corto(W, H) * 1.25))); t = "\\ " + tags[i % len(tags)] + " \\"
        tw = d.textlength(t, font=fnt)
        d.text((W / 2 - tw / 2, H * .505 - .014 * H), t, font=fnt, fill=(225, 230, 232, 150))
        f = np.asarray(img).copy()
    return f

@functools.lru_cache(2)
def _board(W, H):
    b = ramp(fbm(H, W, 55, 6, 3) * .5 + .25, [(0, "#05090c"), (1, "#152a32")])
    n = fbm(H, W, 56, 3, 60)
    b += (n[..., None] - .5) * 8
    return b

def tiza(R, s, i, k):
    """Mano escribiendo con gis en pizarrón, macro (orig. 13.167 s, 11 f; los últimos 5 salen por tinta a negro
    con tout ink). Medido: sombra #06080C, medio #0C1A20, gis #9A9C98; la mano entra por la izquierda desenfocada,
    el trazo avanza ~1 letra cada 3 f. Glifos: s['glifos'] (por defecto '∂k')."""
    W, H = R.W, R.H
    f = _board(W, H).copy()
    # trazos de gis: curvas que se dibujan progresivamente (letra grande arriba-izquierda)
    strokes = [
        [(.30, .05), (.30, .22), (.27, .36), (.24, .40), (.22, .35)],
        [(.36, .02), (.35, .20), (.37, .38), (.40, .30)],
        [(.42, .10), (.38, .22), (.44, .36)],
        [(.20, .55), (.23, .70), (.21, .85)],
    ]
    prog = (i + 4) / 9.0
    chalk = np.zeros((H, W), np.float32)
    tip = None
    for si, st in enumerate(strokes):
        p = np.clip(prog * len(strokes) - si, 0, 1)
        if p <= 0: continue
        pts = np.array(st) * [W, H]
        if _pe().fmt(W, H) != "h":             # vertical: la letra conserva su proporción (caja 16:9 de 1.5 W centrada)
            bw = W * 1.5; bh = bw * 9 / 16
            pts = np.array(st) * [bw, bh] + [W * .5 - .32 * bw, H * .42 - .4 * bh]
        tt = np.linspace(0, 1, 60)
        idx = tt * (len(pts) - 1)
        xs = np.interp(idx, np.arange(len(pts)), pts[:, 0]); ys = np.interp(idx, np.arange(len(pts)), pts[:, 1])
        m = int(max(2, p * 60))
        poly = np.stack([xs[:m], ys[:m]], 1).astype(np.int32)
        cv2.polylines(chalk, [poly], False, 1, 16, cv2.LINE_AA)
        tip = poly[-1]
    grit = (fbm(H, W, 57, 2, 120) > .45).astype(np.float32)
    chalk = cv2.GaussianBlur(chalk, (0, 0), 1.5) * (.6 + .4 * grit)
    f = f * (1 - chalk[..., None]) + chalk[..., None] * hexc("#b8bab5")
    if tip is not None:
        # mano desenfocada: dedos (elipses tono piel oscuro) que sostienen el gis en la punta del trazo
        hand = np.zeros((H, W, 3), np.float32); ha = np.zeros((H, W), np.float32)
        tx, ty = int(tip[0]), int(tip[1])
        cv2.line(hand, (tx, ty), (tx - 90, ty + 50), (210, 215, 215), 34, cv2.LINE_AA)   # gis
        cv2.line(ha, (tx, ty), (tx - 90, ty + 50), 1, 34, cv2.LINE_AA)
        for j, (dx, dy, ax, ay, ang) in enumerate([(-230, 80, 220, 70, 25), (-260, 170, 240, 80, 30), (-280, 270, 230, 85, 40), (-420, 260, 220, 260, 10)]):
            cv2.ellipse(hand, (tx + dx, ty + dy), (ax, ay), ang, 0, 360, (52, 66, 92), -1, cv2.LINE_AA)
            cv2.ellipse(ha, (tx + dx, ty + dy), (ax, ay), ang, 0, 360, 1, -1, cv2.LINE_AA)
        hand = cv2.GaussianBlur(hand, (0, 0), 26); ha = cv2.GaussianBlur(ha, (0, 0), 26)
        sh = np.clip(ha * 1.2, 0, 1)
        f = f * (1 - sh[..., None]) + hand / np.maximum(ha[..., None], 1e-3) * sh[..., None] * .8
    return np.clip(f, 0, 255).astype(np.uint8)

_formula_cache = {}
def _formula_rgba(tex, px):
    key = (tex, px)
    if key not in _formula_cache:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        matplotlib.rcParams["mathtext.fontset"] = "cm"
        fig = plt.figure(figsize=(12, 3), dpi=100); fig.patch.set_alpha(0)
        fig.text(.5, .5, f"${tex}$", fontsize=px, color="white", ha="center", va="center")
        fig.canvas.draw()
        a = np.asarray(fig.canvas.buffer_rgba())[..., 3].copy(); plt.close(fig)
        ys, xs = np.where(a > 0)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
        th = int(px * 5)                       # px*5 = alto final en pixeles (C/2r medido ~170 px)
        a = cv2.resize(a, (max(1, int(a.shape[1] * th / a.shape[0])), th), interpolation=cv2.INTER_CUBIC)
        _formula_cache[key] = np.clip(a, 0, 1)
    return _formula_cache[key]

def formulas(R, s, i, k):
    """Fórmulas tipo LaTeX en cian sobre azul petróleo (orig. 13.708 s, 13 f). Aparecen de golpe desde negro,
    cámara fija, una fórmula nueva cada 2-3 f con transformación suave (fundido cruzado + desenfoque 1 f).
    Medido: fondo #000A0C con centro más claro #0E2A30, fórmula #2FB5A8, ~60-110 px de alto, centradas cerca
    del subtítulo (x 0.5-0.6, y 0.42-0.6). Parámetros: seq = [[tex, cuadros, x, y, px], ...]."""
    W, H = R.W, R.H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
    bgv = np.clip(1 - rr * 1.6, 0, 1)
    f = ramp(bgv, [(0, "#000608"), (.6, "#06191d"), (1, "#0e2a30")])
    seq = s.get("seq")
    t0, cur, nxt = 0, None, None
    for j, it in enumerate(seq):
        if t0 <= i < t0 + it[1]:
            cur = it; li = i - t0; nxt = seq[j + 1] if j + 1 < len(seq) else None; prv = seq[j - 1] if j else None
            break
        t0 += it[1]
    if cur is None:
        cur, li, prv = seq[-1], 0, None
    layers = [(cur, 1.0, 0.0)]
    if li == 0 and prv is not None:          # morph: el anterior se va desenfocado al 45 %, el nuevo entra suave
        layers = [(prv, .45, 4.0), (cur, .75, 1.5)]
    col = hexc("#2fb5a8")
    vert = _pe().fmt(W, H) != "h"
    for (tex, _, x, y, px), a, bl in layers:
        m = _formula_rgba(tex, px)
        if vert:                               # vertical: la fórmula cabe en 0.86 W, centrada y encima del subtítulo
            m = _pe().fit_w(m, W * .86)
            x, y = .5, y - .17
        if bl: m = cv2.GaussianBlur(m, (0, 0), bl)
        h_, w_ = m.shape
        X0, Y0 = int(x * W - w_ / 2), int(y * H - h_ / 2)
        X1, Y1 = min(X0 + w_, W), min(Y0 + h_, H)
        sx, sy = max(-X0, 0), max(-Y0, 0); X0, Y0 = max(X0, 0), max(Y0, 0)
        mm = m[sy:sy + Y1 - Y0, sx:sx + X1 - X0] * a
        glow = cv2.GaussianBlur(mm, (0, 0), 6) * .35
        f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1] * (1 - mm[..., None]) + col * mm[..., None] + col * glow[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)

def flicker(frame, p, i, s, R):
    """POST: parpadeo de exposición por cuadro (aula ±8 %, manuscrito ±9 %). p: amp, seed."""
    rnd = random.Random(p.get("seed", 1) * 1000 + i)
    return cv2.convertScaleAbs(frame, alpha=1 + rnd.uniform(-1, 1) * p.get("amp", .08))

SHOTS = {"humo": humo, "tierra": tierra, "rafaga": rafaga, "tiza": tiza, "formulas": formulas}
GFX = {}
TRANS = {}
POST = {"flicker": flicker}
