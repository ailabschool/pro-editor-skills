"""bf_boceto_final — comparativa «Boceto vs Video final» (medida del reel DfMzGyNBdUH, 1080×1920, 25 fps).

Dos tarjetas fijas sobre un fondo casi negro con un panel de capas apenas visible:
  · izquierda, chica y blanca: el BOCETO a lápiz (una imagen fija por par);
  · derecha, más grande y con filo blanco de 2 px: el VIDEO FINAL animado (a 20 fps dentro de un video de 25).
Las dos cambian juntas por corte seco, plano a plano. Todo entra con un solo zoom-out de 18 cuadros (1.33 → 1).

Registra:
  SHOTS["bf_comparativa"]  escena completa (fondo + tarjetas + etiquetas + entrada)
  GFX["bf_boceto"]         convierte a boceto lo que haya en un rectángulo del cuadro (para usarlo fuera de la escena)
Función pública: bf_boceto(img, w, h, ...) -> BGR uint8 (plano → boceto a lápiz, blanco y negro).
Generadores del «final» (clave "gen" de cada plano): palabra, terminal, estallido, vuelo, boton, objeto, cierre.
"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(os.path.dirname(_HERE), "fonts")
PIXEL = os.path.join(_FONTS, "bf", "PixelifySans-var.ttf")          # la del reel (Pixelify Sans, OFL)
SERIF_IT = os.path.join(_FONTS, "InstrumentSerif-Italic.ttf")
SANS_IT = os.path.join(_FONTS, "Montserrat-SemiBoldItalic.ttf")

# ------------------------------------------------------------------ medidas del reel (fracción de 1080×1920)
CAJA_BOCETO = (0.0296, 0.3630, 0.3907, 0.3547)     # x, y, w, h  → 32,697 · 422×681 px
CAJA_FINAL = (0.4463, 0.2365, 0.5287, 0.4813)      # x, y, w, h  → 482,454 · 571×924 px (los dos bordes de abajo coinciden)
# 16:9: dos tarjetas apaisadas (16:9) lado a lado, el final más grande y los bordes de abajo alineados
CAJA_BOCETO_H = (0.0250, 0.4150, 0.4000, 0.4000)   # 48,448 · 768×432 px en 1920×1080
CAJA_FINAL_H = (0.4450, 0.2800, 0.5350, 0.5350)    # 854,302 · 1027×578 px
# 1:1: tarjetas 4:5 lado a lado
CAJA_BOCETO_C = (0.0300, 0.3325, 0.3900, 0.4875)
CAJA_FINAL_C = (0.4450, 0.1575, 0.5300, 0.6625)

def _unidad(W, H):
    """Unidad de los tamaños (etiquetas, título, panel): el alto en vertical; fuera de él, lado corto × 16/9,
    para que el texto mida lo mismo respecto al lado corto que en el 9:16 medido."""
    return H if PE.fmt(W, H) == "v" else int(round(min(W, H) * 16 / 9))

# escala global por cuadro durante la entrada (centro del cuadro), medida cuadro a cuadro; después 1.0
ENTRADA = [1.330, 1.229, 1.182, 1.150, 1.125, 1.103, 1.084, 1.069, 1.057, 1.046, 1.037, 1.029, 1.022, 1.016, 1.012,
           1.007, 1.004, 1.002]

_fc, _tc, _cache = {}, {}, {}

def _font(path, px, wght=None):
    k = (path, px, wght)
    if k not in _fc:
        if not os.path.isabs(path) and not os.path.exists(path):
            path = os.path.join(_FONTS, path if path.lower().endswith((".ttf", ".otf")) else f"Montserrat-{path}.ttf")
        f = ImageFont.truetype(path, px)
        if wght:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        _fc[k] = f
    return _fc[k]

def _texto(txt, px, path=PIXEL, color="#ffffff", tracking=0.0, wght=None):
    """BGRA del texto, letra por letra (sin ligaduras: la «fi» de Pixelify rompe el píxel)."""
    k = (txt, px, path, color, tracking, wght)
    if k in _tc:
        return _tc[k]
    f = _font(path, px, wght)
    xs, x = [], 0.0
    for ch in txt:
        xs.append(x)
        x += f.getlength(ch) + tracking * px
    asc, desc = f.getmetrics()
    pad = max(4, px // 4)
    im = Image.new("L", (int(x) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(txt, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im)
    ys, xs_ = np.where(a > 8)
    if len(ys):
        a = a[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color)
    out[..., 3] = a
    _tc[k] = out
    return out

def _pega(dst, rgba, cx, cy, alpha=1.0, ancla="c"):
    """Pega BGRA con uint8 (sin float en cuadro completo). ancla: c centro, l izquierda-centro vertical."""
    h, w = rgba.shape[:2]
    x0 = int(round(cx - w / 2)) if ancla == "c" else int(round(cx))
    y0 = int(round(cy - h / 2))
    H, W = dst.shape[:2]
    a0, b0 = max(0, x0), max(0, y0)
    a1, b1 = min(W, x0 + w), min(H, y0 + h)
    if a1 <= a0 or b1 <= b0:
        return
    src = rgba[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
    al = src[..., 3]
    if alpha < 1:
        al = cv2.convertScaleAbs(al, alpha=alpha)
    al3 = cv2.merge([al, al, al])
    roi = dst[b0:b1, a0:a1]
    dst[b0:b1, a0:a1] = cv2.add(cv2.multiply(roi, 255 - al3, scale=1 / 255.0), cv2.multiply(src[..., :3], al3, scale=1 / 255.0))

def _ease_out(p, k=3.0):
    return 1 - (1 - max(0.0, min(1.0, p))) ** k

def _cubre(img, w, h, cx=0.5, cy=0.5, zoom=1.0):
    """Recorta/escala para cubrir w×h."""
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
    y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

# ------------------------------------------------------------------ plano → boceto a lápiz
def _rayado(w, h, ang, paso, seed, grosor=1, hueco=0.25, largo=(18, 60)):
    """Textura de rayas a lápiz (uint8, 255 = raya) con trazos cortos e irregulares."""
    k = ("ray", w, h, ang, paso, seed, grosor, hueco)
    if k in _cache:
        return _cache[k]
    rnd = random.Random(seed)
    m = np.zeros((h, w), np.uint8)
    dx, dy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    nx, ny = -dy, dx
    D = int(math.hypot(w, h))
    for o in range(-D, D, paso):
        t = -D + rnd.uniform(0, 30)
        while t < D:
            L = rnd.uniform(*largo)
            if rnd.random() > hueco:
                j = rnd.uniform(-1.2, 1.2)
                x0 = w / 2 + nx * (o + j) + dx * t
                y0 = h / 2 + ny * (o + j) + dy * t
                x1, y1 = x0 + dx * L, y0 + dy * L + rnd.uniform(-1, 1)
                if -L < x0 < w + L and -L < y0 < h + L:
                    cv2.line(m, (int(x0), int(y0)), (int(x1), int(y1)), rnd.randint(150, 255), grosor, cv2.LINE_AA)
            t += L + rnd.uniform(2, 9)
    _cache[k] = m
    return m

def bf_boceto(img, w=None, h=None, trazo=1.0, sombreado=0.62, rayado_fondo=0.5, detalle=1.0, seed=7, papel=255):
    """Convierte un plano (BGR) en un boceto a lápiz blanco y negro del tamaño w×h.

    Receta (todo uint8 + OpenCV):
      1. gris + filtro bilateral (quita textura, deja formas);
      2. «el fondo dominante es papel»: la sombra sale de |gris − mediana|, así un plano negro, rojo o azul da papel blanco
         y solo el sujeto queda sombreado (los bocetos del reel son blancos aunque el final sea oscuro);
      3. contorno a tinta: Canny engrosado + bordes de esquive (dodge) para la línea fina de lápiz;
      4. sombreado con rayas a 45° en tres niveles (cruzado en lo más oscuro);
      5. rayitas diagonales tenues y dispersas sobre el papel vacío.
    trazo: grosor/fuerza del contorno · sombreado: 0–1 · rayado_fondo: 0–1 · detalle: <1 simplifica más.
    """
    if w is None or h is None:
        h, w = img.shape[:2]
    if img.shape[1] != w or img.shape[0] != h:
        img = _cubre(img, w, h)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    d = max(5, int(round(7 / max(detalle, 0.3))) | 1)
    g = cv2.bilateralFilter(g, d, 45, 6)
    g = cv2.bilateralFilter(g, d, 35, 6)
    # --- contorno
    med = float(np.median(g))
    v = max(18.0, float(g.std()))
    ed = cv2.Canny(g, 0.55 * v / detalle, 1.45 * v / detalle)
    gr = max(1, int(round(1.6 * trazo * w / 422)))
    tinta = cv2.dilate(ed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (gr + 1, gr + 1)))
    tinta = cv2.GaussianBlur(tinta, (0, 0), 0.7)
    inv = 255 - g
    bl = cv2.GaussianBlur(inv, (0, 0), max(2.0, w / 140))
    dodge = cv2.divide(g, cv2.max(255 - bl, 1), scale=256)                 # línea fina de lápiz (255 = papel)
    lapiz = cv2.convertScaleAbs(cv2.subtract(255 - dodge, 26), alpha=1.1 * trazo)       # sin el «ruido de gusanos» de las zonas lisas
    # --- sombra relativa al fondo dominante
    dif = cv2.absdiff(g, np.full_like(g, int(med)))
    dif = cv2.GaussianBlur(dif, (0, 0), 1.2)
    s1 = cv2.convertScaleAbs(cv2.subtract(dif, 22), alpha=3.2)             # máscaras suaves por nivel
    s2 = cv2.convertScaleAbs(cv2.subtract(dif, 62), alpha=3.2)
    s3 = cv2.convertScaleAbs(cv2.subtract(dif, 105), alpha=3.2)
    p1 = max(4, int(round(6 * w / 422)))
    r1 = _rayado(w, h, 48, p1, seed)
    r2 = _rayado(w, h, 44, max(3, p1 - 2), seed + 1)
    r3 = _rayado(w, h, -40, p1, seed + 2)
    sombra = cv2.multiply(r1, s1, scale=0.55 / 255)
    sombra = cv2.add(sombra, cv2.multiply(r2, s2, scale=0.60 / 255))
    sombra = cv2.add(sombra, cv2.multiply(r3, s3, scale=0.65 / 255))
    sombra = cv2.add(sombra, cv2.multiply(s1, np.full_like(s1, 255), scale=0.10 / 255))
    sombra = cv2.add(sombra, cv2.multiply(s2, np.full_like(s2, 255), scale=0.16 / 255))   # grafito difuminado
    sombra = cv2.convertScaleAbs(sombra, alpha=sombreado / 0.62)
    # --- rayitas del papel
    out = np.full((h, w), papel, np.uint8)
    if rayado_fondo > 0:
        rf = _rayado(w, h, 55, max(9, int(15 * w / 422)), seed + 5, hueco=0.6, largo=(25, 80))
        vacio = cv2.subtract(np.full_like(g, 255), cv2.convertScaleAbs(dif, alpha=6.0))
        out = cv2.subtract(out, cv2.multiply(rf, vacio, scale=0.20 * rayado_fondo / 255))
    out = cv2.subtract(out, sombra)
    out = cv2.subtract(out, lapiz)
    out = cv2.subtract(out, cv2.convertScaleAbs(tinta, alpha=0.92))
    return cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)

def bf_silueta(img, w=None, h=None, trazo=1.0, sombreado=0.62, rayado_fondo=0.5, seed=7, corte=None, **_):
    """Boceto de una figura a CONTRALUZ (negra sobre color): contorno a dos pasadas, relleno de rayado denso con la luz
    entrando por la izquierda y papel limpio alrededor. bf_boceto() la dejaría hueca o toda negra."""
    if w is None or h is None:
        h, w = img.shape[:2]
    S = 2                                                                 # se dibuja al doble y se reduce: línea fina
    g = cv2.cvtColor(_cubre(img, w * S, h * S), cv2.COLOR_BGR2GRAY)
    u = w / 422.0
    g = cv2.GaussianBlur(g, (0, 0), max(.6, .7 * u * S))
    if corte is None:
        corte = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0] * 0.72
    m = cv2.GaussianBlur(cv2.threshold(g, corte, 255, cv2.THRESH_BINARY_INV)[1], (0, 0), max(.6, .7 * u * S))
    m = cv2.threshold(m, 127, 255, cv2.THRESH_BINARY)[1]
    W, H = w * S, h * S
    rnd = np.random.RandomState(seed)
    linea = np.zeros((H, W), np.uint8)
    cs = [c for c in cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 60 * u]
    for pasada, (gr, tono, des) in enumerate(((2.2, 255, 0.0), (1.1, 170, 2.4))):
        for c in cs:
            q = c[:, 0].astype(np.float32)
            n = len(q)
            k = max(3, n // max(int(26 * u), 1))                          # temblor suave de la mano a lo largo del trazo
            for e in range(2):
                r = rnd.normal(0, 1, k)
                q[:, e] += np.interp(np.arange(n), np.linspace(0, n, k), r) * des * u * S
            borde = (q[:, 0] < 3) | (q[:, 0] > W - 4) | (q[:, 1] < 3) | (q[:, 1] > H - 4)
            pts = q[::3].astype(np.int32)
            for a, b, x in zip(pts[:-1], pts[1:], borde[::3][:-1]):
                if not x:
                    cv2.line(linea, tuple(int(v) for v in a), tuple(int(v) for v in b), int(tono), max(1, int(round(gr * trazo * u * S / 2))), cv2.LINE_AA)
    p1 = max(4, int(round(5 * u * S)))
    r1, r2, r3 = (_rayado(W, H, 52, p1, seed, grosor=max(1, int(u * S * .8)), hueco=.1), _rayado(W, H, 47, max(3, p1 - 3), seed + 1, grosor=max(1, int(u * S * .7)), hueco=.15),
                  _rayado(W, H, -38, p1, seed + 2, grosor=max(1, int(u * S * .7)), hueco=.2))
    den = cv2.convertScaleAbs(cv2.distanceTransform(m, cv2.DIST_L2, 3), alpha=6.0 / (u * S))      # el centro de la masa, más oscuro que la orilla
    gx = np.repeat(np.linspace(110, 255, W).astype(np.uint8)[None], H, 0)                          # la luz entra por la izquierda
    d1 = cv2.multiply(den, gx, scale=1 / 255.0)
    som = cv2.convertScaleAbs(m, alpha=0.24)
    for r, z, k in ((r1, m, .6), (r2, den, .62), (r3, d1, .55)):
        som = cv2.add(som, cv2.multiply(r, z, scale=k / 255.0))
    som = cv2.convertScaleAbs(som, alpha=sombreado / 0.62)
    out = np.full((H, W), 255, np.uint8)
    if rayado_fondo > 0:
        rf = _rayado(W, H, 55, max(9, int(15 * u * S)), seed + 5, hueco=0.6, largo=(50, 160))
        out = cv2.subtract(out, cv2.multiply(rf, 255 - m, scale=0.20 * rayado_fondo / 255))
    out = cv2.subtract(cv2.subtract(out, som), linea)
    return cv2.cvtColor(cv2.resize(out, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR)

# ------------------------------------------------------------------ fondo: negro con panel de capas apenas visible
_NOMBRES = ["boceto.borde.{n}", "final.punto.{n}", "capa.sombra.{n}", "Sólido blanco {n}", "[boceto.trazo.{n},y]", "Mate apagado",
            "final.capa.{n}", "Cuadro frente {n}", "Cuadro atrás {n}", "Ancla círculo {n}", "Forma capa {n}", "[Lado oscuro]",
            "idea.luz.{n}", "Seguir a {n}", "Borde blanco {n}", "prompt.nodo.{n}"]

def _fondo(W, H, p):
    k = ("fondo", W, H, repr(sorted(p.items())))
    if k in _cache:
        return _cache[k]
    U, C = _unidad(W, H), min(W, H)
    base = PE.hex2bgr(p.get("color", "#090909"))
    f = np.full((H, W, 3), base, np.uint8)
    if p.get("panel", True):
        rnd = random.Random(p.get("seed", 3))
        lay = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(lay)
        paso = p.get("paso", 0.01406) * U                      # 27 px entre filas
        fn = _font(os.path.join(_FONTS, "Montserrat-Bold.ttf"), int(paso * 0.62))
        colores = []
        y, n = paso * 0.2, 100
        while y < H:
            d.text((W * 0.040, y), str(n), font=fn, fill=150)
            colores.append((int(W * 0.078), int(y + paso * 0.12), rnd.choice([(40, 70, 90), (80, 60, 30), (70, 40, 80), (60, 60, 60)])))
            d.text((W * 0.118, y - 1), "•", font=fn, fill=170)
            d.text((W * 0.146, y), "▸" if fn.getlength("▸") > 2 else ">", font=fn, fill=150)
            d.text((W * 0.168, y), rnd.choice(_NOMBRES).format(n=rnd.randint(1, 9)), font=fn, fill=140)
            for cx in (0.505, 0.535, 0.572, 0.690, 0.715):
                if rnd.random() < 0.55:
                    d.text((W * cx, y), rnd.choice(["fx", "◦", "⊕", "▾", "·"]), font=fn, fill=130)
            if rnd.random() < 0.7:
                d.text((W * 0.762, y), str(n + rnd.randint(-6, 6)), font=fn, fill=140)
            y += paso
            n += 1
        a = np.asarray(lay)
        # se apaga hacia la derecha y hacia abajo (viñeta del panel)
        gx = np.clip(1.15 - np.linspace(0, 1, W) * 0.75, 0, 1)
        gy = np.clip(1.0 - np.abs(np.linspace(-1, 1, H)) * 0.35, 0, 1)
        op = p.get("opacidad", 0.11)
        a = (a.astype(np.float32) * gx[None, :] * gy[:, None] * op).astype(np.uint8)
        f = cv2.add(f, cv2.merge([a, a, a]))
        for (x, yy, c) in colores:
            s = int(paso * 0.5)
            cv2.rectangle(f, (x, yy), (x + s, yy + s), tuple(int(base[j] + c[j] * 0.35) for j in range(3)), -1)
    if p.get("reticula"):                                   # retícula opcional (versión de marca)
        r = p["reticula"]
        c = PE.hex2bgr(r.get("color", "#1c1c1c"))
        st = int(r.get("paso", 0.05) * C)
        for x in range(0, W, st):
            cv2.line(f, (x, 0), (x, H), c, 1)
        for y in range(0, H, st):
            cv2.line(f, (0, y), (W, y), c, 1)
    _cache[k] = f
    return f

# ------------------------------------------------------------------ generadores del «final» (w×h de la tarjeta)
def _grad_v(w, h, c0, c1, gamma=1.0):
    t = (np.linspace(0, 1, h) ** gamma)[:, None, None]
    col = np.array(PE.hex2bgr(c0), np.float32) * (1 - t) + np.array(PE.hex2bgr(c1), np.float32) * t
    return np.repeat(col, w, axis=1).astype(np.uint8)

def gen_palabra(w, h, li, c, n, p, R):
    """Palabra centrada que cambia de color cada 1–2 cuadros. pasos: [dur, fondo, color, escala]."""
    pasos = p.get("pasos") or [[2, "#0b0b0b", "#ffffff", 0.18], [1, "#0b0b0b", "#ffffff", 1], [2, "#0b0b0b", "#ffb400", 1],
                               [2, "#0b0b0b", "#1596f0", 1], [2, "#0b0b0b", "#9be015", 1], [1, "#0b0b0b", "#c44be8", 1],
                               [2, "#e9e9e9", "#1717c8", 1], [9, "#0b0b0b", "#f2e21b", 1]]
    a = 0
    for dur, bg, col, sc in pasos:
        a += dur
        if li < a:
            break
    f = np.full((h, w, 3), PE.hex2bgr(bg), np.uint8)
    px = int(p.get("size", 0.30) * w * sc)
    t = _texto(p.get("texto", "Aprende"), px, p.get("fuente", os.path.join(_FONTS, "Montserrat-SemiBold.ttf")), col, -0.02)
    if t.shape[1] > w * 0.94 and sc >= 1:
        k = w * 0.94 / t.shape[1]
        t = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    _pega(f, t, w / 2, h * p.get("y", 0.5))
    return f

def gen_terminal(w, h, li, c, n, p, R):
    """Ventana de interfaz retro con barra de progreso que avanza (empuje lento)."""
    S = 2
    im = Image.new("RGB", (w * S, h * S), p.get("fondo", "#f3c9a8"))
    d = ImageDraw.Draw(im)
    for yy in range(0, h * S, 46 * S // 2):                           # papel tapiz de puntos
        for xx in range((yy // 23) % 2 * 23, w * S, 46):
            d.ellipse([xx, yy, xx + 6, yy + 6], fill=p.get("puntos", "#e9b48c"))
    z = 1.0 + 0.06 * c / max(n - 1, 1)
    cw, ch = w * S * 0.80 * z, h * S * 0.34 * z
    wr = w                                                           # ancho de referencia del teclado
    if w > h:                                                        # tarjeta apaisada: la ventana conserva su forma
        ch = h * S * 0.50 * z
        cw = ch * 1.454
        wr = cw / (0.80 * z * S)
    x0, y0 = w * S / 2 - cw / 2, h * S * (0.46 if w <= h else 0.40) - ch / 2
    d.rounded_rectangle([x0 + 14, y0 + 18, x0 + cw + 14, y0 + ch + 18], 18, fill="#3a2a22")
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 18, fill="#fff7ee", outline="#1a1a1a", width=6)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch * 0.17], 18, fill=p.get("barra", "#ff7a1a"), outline="#1a1a1a", width=6)
    for j, col in enumerate(["#1a1a1a", "#fff7ee", "#1a1a1a"]):
        d.ellipse([x0 + 26 + j * 34, y0 + ch * 0.05, x0 + 48 + j * 34, y0 + ch * 0.05 + 22], fill=col)
    fn = _font(PIXEL, int(cw * 0.085), 700)
    lineas = p.get("lineas", ["ENTRENANDO", "TU MODELO"])
    for j, t in enumerate(lineas):
        tw = sum(fn.getlength(ch_) for ch_ in t)
        xx = x0 + cw / 2 - tw / 2
        for ch_ in t:
            d.text((xx, y0 + ch * (0.27 + 0.17 * j)), ch_, font=fn, fill="#1a1a1a")
            xx += fn.getlength(ch_)
    pct = p.get("de", 40) + (p.get("a", 62) - p.get("de", 40)) * c / max(n - 1, 1)
    bx0, bx1, by = x0 + cw * 0.12, x0 + cw * 0.88, y0 + ch * 0.68
    d.rectangle([bx0, by, bx1, by + ch * 0.10], outline="#1a1a1a", width=6)
    seg = int((bx1 - bx0 - 16) / 16)
    for j in range(int(16 * pct / 100)):
        d.rectangle([bx0 + 10 + j * seg, by + 10, bx0 + 4 + (j + 1) * seg, by + ch * 0.10 - 10], fill=p.get("relleno", "#1e5bff"))
    fn2 = _font(PIXEL, int(cw * 0.06), 700)
    d.text((x0 + cw / 2 - fn2.getlength(f"{int(pct)}%") / 2, by + ch * 0.13), f"{int(pct)}%", font=fn2, fill="#1a1a1a")
    # teclado sugerido
    ky = y0 + ch + h * S * 0.07
    for r in range(4):
        for q in range(11):
            kx = w * S * 0.12 + q * w * S * 0.07 + r * 8
            if w > h:
                kx = w * S / 2 + (q - 5.5) * wr * S * 0.07 + r * 8
            d.rounded_rectangle([kx, ky + r * 44, kx + wr * S * 0.058, ky + r * 44 + 34], 6,
                                fill="#fff7ee" if (q + r) % 4 else p.get("barra", "#ff7a1a"), outline="#1a1a1a", width=3)
    return cv2.cvtColor(cv2.resize(np.asarray(im), (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)

def gen_estallido(w, h, li, c, n, p, R):
    """Estallido de cómic que cambia de paleta por cuadro. paletas: [dur, fondo, rayos, estrella]."""
    pal = p.get("paletas") or [[1, "#f2b233", "#1d3fd0", "#8ad12a"], [2, "#7ac516", "#f2b233", "#ffd91a"],
                               [1, "#f5c400", "#7ac516", "#0d0d0d"], [1, "#f5c400", "#f08a1a", "#0d0d0d"]]
    a = 0
    for q, (dur, bg, ray, est) in enumerate(pal):
        a += dur
        if li < a:
            break
    f = np.full((h, w, 3), PE.hex2bgr(bg), np.uint8)
    cx, cy = w / 2, h / 2
    rot = q * 0.21
    pts = []
    for j in range(24):                                              # rayos desde los bordes
        ang = rot + j * math.pi / 12
        r = (max(w, h) * 0.95) if j % 2 == 0 else max(w, h) * (0.30 + 0.06 * ((j * 7) % 3))
        pts.append([cx + math.cos(ang) * r, cy + math.sin(ang) * r * 1.0])
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255)
    f[m == 0] = PE.hex2bgr(ray)
    pts = []
    for j in range(28):
        ang = -rot + j * math.pi / 14
        r = min(w, h) * (0.30 if j % 2 == 0 else 0.17)
        pts.append([cx + math.cos(ang) * r, cy + math.sin(ang) * r])
    cv2.fillPoly(f, [np.int32(pts)], PE.hex2bgr(est), cv2.LINE_AA)
    s = int(min(w, h) * 0.20)
    cv2.rectangle(f, (int(cx - s / 2), int(cy - s * 0.42)), (int(cx + s / 2), int(cy + s * 0.42)), (238, 247, 255), -1)
    cv2.rectangle(f, (int(cx - s / 2), int(cy - s * 0.42)), (int(cx + s / 2), int(cy + s * 0.42)), (26, 26, 26), 3)
    t = _texto(p.get("texto", "¡LISTO!"), int(s * 0.24), PIXEL, "#1a1a1a", 0, 700)
    _pega(f, t, cx, cy)
    return f

def gen_vuelo(w, h, li, c, n, p, R):
    """Imágenes que salen volando del centro hacia la cámara sobre un fondo azul noche."""
    f = _grad_v(w, h, p.get("arriba", "#0b0b0d"), p.get("abajo", "#16284f"), 2.2)
    srcs = p.get("srcs", [])
    N = p.get("n", 12)
    rnd = random.Random(p.get("seed", 11))
    cartas = []
    for j in range(N):
        ang = rnd.uniform(0, 2 * math.pi)
        cartas.append((rnd.uniform(0.35, 1.0), ang, rnd.uniform(-40, 40), rnd.uniform(0.55, 1.5), j, rnd.uniform(0, 0.12)))
    t = c / max(n - 1, 1)
    for prof, ang, giro, vel, j, ret in sorted(cartas, key=lambda q: q[0]):
        e = _ease_out(max(0.0, t - ret) / (1 - ret), 2.4) * 0.82 + 0.18 * max(0.0, t - ret)   # sale rápido y luego deriva
        if e <= 0:
            continue
        dist = e * vel * prof * 0.62
        lado = int(min(w, h) * (0.035 + 0.44 * e * prof * vel * 0.8))
        if lado < 6:
            continue
        if srcs:
            im = _cubre(R.source(srcs[j % len(srcs)]).frame(0), lado, lado)
        else:
            im = np.full((lado, lado, 3), (60 + j * 13 % 160, 120, 200 - j * 17 % 150), np.uint8)
        rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
        m = np.zeros((lado, lado), np.uint8)
        rr = max(2, lado // 8)
        cv2.rectangle(m, (rr, 0), (lado - rr, lado), 255, -1)
        cv2.rectangle(m, (0, rr), (lado, lado - rr), 255, -1)
        for (qx, qy) in ((rr, rr), (lado - rr - 1, rr), (rr, lado - rr - 1), (lado - rr - 1, lado - rr - 1)):
            cv2.circle(m, (qx, qy), rr, 255, -1, cv2.LINE_AA)
        rgba[..., 3] = m
        g = giro * (0.4 + e)
        D = int(lado * 1.5)
        M = cv2.getRotationMatrix2D((lado / 2, lado / 2), g, 1.0)
        M[0, 2] += (D - lado) / 2
        M[1, 2] += (D - lado) / 2
        M[0, 0] *= 0.82                                             # leve escorzo
        M[1, 0] *= 0.82
        M[0, 2] += lado * 0.09
        rot = cv2.warpAffine(rgba, M, (D, D), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if prof * vel > 1.05 and e > 0.3:                           # las más cercanas, fuera de foco
            kk = int(lado * 0.05) | 1
            rot = cv2.GaussianBlur(rot, (kk, kk), 0)
        _pega(f, rot, w / 2 + math.cos(ang) * dist * w * 1.15, h * 0.47 + math.sin(ang) * dist * h * 0.95)
    return f

def gen_boton(w, h, li, c, n, p, R):
    """Una yema baja y oprime un botón azul; la cámara empuja hacia el botón."""
    t = c / max(n - 1, 1)
    e = _ease_out(t, 2.2)
    S = 2
    W2, H2 = w * S, h * S
    im = Image.new("RGB", (W2, H2), "#060607")
    d = ImageDraw.Draw(im)
    z = 1.0 + 0.85 * e
    py = H2 * (0.42 - 0.13 * e)                                      # borde del panel
    d.rectangle([0, py, W2, H2], fill=p.get("panel", "#1d1e23"))
    d.line([0, py, W2, py], fill="#2c2e36", width=4)
    bw, bh = W2 * 0.86 * z, H2 * 0.034 * z
    Wr = W2
    if w > h:                                                        # tarjeta apaisada: botón y yema con su forma
        Wr = H2 * 1.25
        bw, bh = Wr * 0.86 * z, Wr / 0.618 * 0.034 * z
    by = H2 * (0.555 - 0.07 * e)
    hund = 6 * S * min(1.0, t * 2.2)
    col = p.get("color", "#1c6dff") if t < 0.45 else p.get("color_on", "#3b8bff")
    d.rounded_rectangle([W2 / 2 - bw / 2, by + 10 * S, W2 / 2 + bw / 2, by + bh + 10 * S], bh / 2.2, fill="#0b2a6b")
    d.rounded_rectangle([W2 / 2 - bw / 2, by + hund, W2 / 2 + bw / 2, by + bh + hund], bh / 2.2, fill=col)
    fn = _font(os.path.join(_FONTS, "Montserrat-SemiBoldItalic.ttf"), int(bh * 0.62))
    txt = p.get("texto", "Empezar hoy")
    d.text((W2 / 2 - fn.getlength(txt) / 2, by + hund + bh * 0.12), txt, font=fn, fill="#e8f1ff")
    # yema (forma generada: cápsula con degradado)
    fw = Wr * 0.44
    fy = by - H2 * 0.012 + hund - (1 - _ease_out(t * 2.0, 2)) * H2 * 0.05
    a = np.asarray(im).copy()
    yema = np.zeros((H2, W2), np.uint8)
    cv2.rectangle(yema, (int(W2 / 2 - fw / 2), -10), (int(W2 / 2 + fw / 2), int(fy - fw / 2)), 255, -1)
    cv2.ellipse(yema, (int(W2 / 2), int(fy - fw / 2)), (int(fw / 2), int(fw / 2 * 1.05)), 0, 0, 180, 255, -1, cv2.LINE_AA)
    xx = np.abs(np.linspace(-1, 1, W2))[None, :]
    if w > h:
        xx = xx * (W2 / Wr)
    lum = np.clip(1.0 - np.clip((xx - 0.05) / 0.42, 0, 1) ** 2 * 0.55, 0, 1)
    piel = np.zeros((H2, W2, 3), np.float32)
    for j, v in enumerate((176, 112, 86)):                          # RGB piel
        piel[..., j] = v * lum
    yb = cv2.GaussianBlur(yema, (0, 0), 2)[..., None].astype(np.float32) / 255
    a = (a * (1 - yb) + piel * yb).astype(np.uint8)
    return cv2.cvtColor(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)

def gen_objeto(w, h, li, c, n, p, R):
    """Objeto partido en dos (un lápiz) que deriva muy lento sobre un degradado cálido."""
    k = ("objbg", w, h, p.get("centro", "#f6b63a"), p.get("borde", "#c8780f"))
    if k not in _cache:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.clip(np.sqrt(((xx - w * 0.45) / w) ** 2 + ((yy - h * 0.45) / h) ** 2) / 0.75, 0, 1)[..., None]
        a, b = np.array(PE.hex2bgr(k[3]), np.float32), np.array(PE.hex2bgr(k[4]), np.float32)
        _cache[k] = (a * (1 - r) + b * r).astype(np.uint8)
    t = c / max(n - 1, 1)
    S = 2
    L = int(w * 1.2) * S
    lay = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cy, g = L / 2, L * 0.085                                         # eje y grosor del lápiz
    sep = L * (0.035 + 0.02 * t)
    x0, xm, x1 = L * 0.14, L * 0.50, L * 0.80
    cuerpo, luz, somb = p.get("cuerpo", "#fdfdfd"), "#ffffff", p.get("sombra", "#bcd9f2")
    # mitad izquierda (goma)
    zig = [(xm - sep, cy - g / 2), (xm - sep + g * 0.25, cy - g * 0.2), (xm - sep - g * 0.1, cy + g * 0.05), (xm - sep + g * 0.2, cy + g / 2)]
    d.polygon([(x0, cy - g / 2)] + zig + [(x0, cy + g / 2)], fill=cuerpo)
    d.rectangle([x0, cy + g * 0.12, xm - sep - g * 0.1, cy + g / 2], fill=somb)
    d.rounded_rectangle([x0 - g * 0.55, cy - g / 2, x0 + g * 0.1, cy + g / 2], g * 0.2, fill=p.get("goma", "#ff7a1a"))
    d.rectangle([x0, cy - g / 2, x0 + g * 0.22, cy + g / 2], fill="#9aa7b5")
    # mitad derecha (punta), girada un poco
    lay2 = Image.new("RGBA", (L, L), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(lay2)
    zig2 = [(xm + sep, cy - g / 2), (xm + sep + g * 0.25, cy - g * 0.2), (xm + sep - g * 0.1, cy + g * 0.05), (xm + sep + g * 0.2, cy + g / 2)]
    d2.polygon(zig2 + [(x1, cy + g / 2), (x1, cy - g / 2)], fill=cuerpo)
    d2.polygon([(xm + sep + g * 0.2, cy + g / 2), (xm + sep - g * 0.1, cy + g * 0.12), (x1, cy + g * 0.12), (x1, cy + g / 2)], fill=somb)
    d2.polygon([(x1, cy - g / 2), (x1 + g * 1.1, cy), (x1, cy + g / 2)], fill="#f3dcc0")
    d2.polygon([(x1 + g * 0.72, cy - g * 0.17), (x1 + g * 1.1, cy), (x1 + g * 0.72, cy + g * 0.17)], fill="#22252b")
    lay2 = lay2.rotate(-14 - 3 * t, resample=Image.BICUBIC, center=(xm + sep, cy))
    lay.alpha_composite(lay2)
    for j in range(5):                                               # astillas
        ax = xm + (j - 2) * g * 0.16
        ay = cy - g * (0.75 + 0.18 * (j % 2)) - L * 0.012 * t * (1 + j % 3)
        d.polygon([(ax, ay), (ax + g * 0.12, ay - g * 0.2), (ax + g * 0.2, ay + g * 0.03)], fill=luz)
    lay = lay.rotate(-28 + 2.0 * t, resample=Image.BICUBIC)
    lay = lay.resize((L // S, L // S), Image.LANCZOS)
    rgba = cv2.cvtColor(np.asarray(lay), cv2.COLOR_RGBA2BGRA)
    f = _cache[k].copy()
    sh = rgba.copy()
    sh[..., :3] = (20, 70, 150)
    sh[..., 3] = cv2.GaussianBlur(rgba[..., 3], (0, 0), w * 0.02) // 3
    _pega(f, sh, w * (0.5 + 0.012 * t) + w * 0.02, h * 0.5 + w * 0.04)
    _pega(f, rgba, w * (0.5 + 0.012 * t), h * (0.5 - 0.006 * t))
    return f

_ICONO = ["....YYYYYYY....",
          "..YYyyyyyyyYY..",
          ".YyyyyyKyyyyyY.",
          ".YyyyyKKKyyyyY.",
          ".YyKKKKKKKKKyY.",
          ".YyyKKKKKKKyyY.",
          ".YyyyKKKKKyyyY.",
          ".YyyKKKyKKKyyY.",
          ".YyyKKyyyKKyyY.",
          "..YYyyyyyyyYY..",
          "....YYYYYYY....",
          "......OOO......",
          ".....OOOOO.....",
          "....OOOOOOO...."]

def gen_cierre(w, h, li, c, n, p, R):
    """Cierre en negro: icono de píxeles que sube y crece, palabra blanca y remate amarillo en fuente pixel."""
    f = np.full((h, w, 3), PE.hex2bgr(p.get("fondo", "#0a0a0a")), np.uint8)
    pasos = p.get("anima", 16)
    e = _ease_out(min(c, pasos) / pasos, 2.5)
    wt = w                                                           # ancho de referencia de icono y texto
    if w > h:
        wt = int(h * 1.15)
    cel = max(2, int(round(wt * (0.021 + 0.010 * e))))
    pal = {"Y": p.get("oro", "#f7c21a"), "y": p.get("oro_luz", "#ffe14d"), "K": "#141414", "O": p.get("oro_sombra", "#d9900f")}
    iw, ih = len(_ICONO[0]) * cel, len(_ICONO) * cel
    ix, iy = int(w / 2 - iw / 2), int(h * (0.47 - 0.10 * e) - ih / 2)
    if w > h:
        iy = int(h * (0.42 - 0.07 * e) - ih / 2)
    for r, fila in enumerate(_ICONO):
        for q, ch in enumerate(fila):
            if ch != ".":
                cv2.rectangle(f, (ix + q * cel, iy + r * cel), (ix + (q + 1) * cel - 1, iy + (r + 1) * cel - 1), PE.hex2bgr(pal[ch]), -1)
    yb = iy + ih + h * 0.035
    fuente = p.get("fuente", PIXEL)
    t1 = _texto(p.get("texto", "Sigue"), int(wt * p.get("size", 0.11)), fuente, "#ffffff", 0.04)
    _pega(f, t1, w / 2, yb)
    if c >= p.get("remate_en", 8):
        t2 = _texto(p.get("remate", "APRENDIENDO"), int(wt * p.get("size_remate", 0.105)), fuente, p.get("color_remate", "#f7c21a"), 0.03)
        if t2.shape[1] > w * 0.9:
            kk = w * 0.9 / t2.shape[1]
            t2 = cv2.resize(t2, None, fx=kk, fy=kk, interpolation=cv2.INTER_AREA)
        _pega(f, t2, w / 2, yb + t1.shape[0] * 0.5 + h * 0.012 + t2.shape[0] * 0.5)
    for j, linea in enumerate(p.get("extra", [])):                   # CTA de marca (opcional)
        if c >= linea.get("en", 12):
            t3 = _texto(linea["t"], int(wt * linea.get("size", 0.05)), linea.get("fuente", fuente), linea.get("color", "#ffffff"), 0.0)
            if t3.shape[1] > w * 0.92:
                kk = w * 0.92 / t3.shape[1]
                t3 = cv2.resize(t3, None, fx=kk, fy=kk, interpolation=cv2.INTER_AREA)
            _pega(f, t3, w / 2, h * linea.get("y", 0.80 + 0.06 * j))
    return f

GENS = {"palabra": gen_palabra, "terminal": gen_terminal, "estallido": gen_estallido, "vuelo": gen_vuelo, "boton": gen_boton,
        "objeto": gen_objeto, "cierre": gen_cierre}

# ------------------------------------------------------------------ el «final» de un par en un cuadro local
def _indice20(g, paso):
    """El final corre a 20 fps dentro de 25: 1 de cada `paso` cuadros se repite (medido: se repiten los g ≡ 1 mod 5)."""
    return g - (g + paso - 1) // paso if paso else g

def _final(R, s, par, lp, g, w, h):
    """lp: cuadro local del par; g: cuadro global de la escena (para la cadencia)."""
    a = 0
    planos = par["planos"]
    for pl in planos:
        if lp < a + pl["dur"] or pl is planos[-1]:
            break
        a += pl["dur"]
    li = min(lp - a, pl["dur"] - 1)
    paso = pl.get("cadencia", s.get("cadencia", 5))
    c = _indice20(g, paso) - _indice20(g - li, paso) if paso else li
    n = max(2, _indice20(pl["dur"], paso) if paso else pl["dur"])
    if pl.get("gen"):
        f = GENS[pl["gen"]](w, h, li, c, n, pl, R)
    else:
        sp = dict(pl)
        cam = dict(sp.get("cam", {"s": [1.0, 1.04]}))
        sp["cam"] = cam
        fps_c = R.fps * (paso - 1) / paso if paso else R.fps
        sp["in"] = pl.get("in", 0) + (c / fps_c - c / R.fps) * pl.get("speed", 1.0)     # plate suma c/fps·speed; corrige a tiempo real
        f = R.plate(sp, c, n, W=w, H=h)
        if pl.get("look"):
            f = PE.grade(f, pl["look"])
    if pl.get("aterriza"):                                           # el plano llega desenfocado y se asienta
        q = 1 - _ease_out(c / pl["aterriza"], 2.0) if c < pl["aterriza"] else 0
        if q > 0.02:
            f = cv2.GaussianBlur(f, (0, 0), q * w * 0.03)
    for tx in pl.get("textos", []):
        if c < tx.get("en", 0):
            continue
        q = min(1.0, (c - tx.get("en", 0) + 1) / max(tx.get("fade", 3), 1))
        fuente = {"serif": SERIF_IT, "sans": SANS_IT, "pixel": PIXEL}.get(tx.get("fuente", "serif"), tx.get("fuente"))
        t = _texto(tx["t"], int(min(w, h) * tx.get("size", 0.11)), fuente, tx.get("color", "#ffffff"), tx.get("tracking", 0.0))
        dx = tx.get("deriva", 0.0) * (c - tx.get("en", 0)) / max(n, 1)
        _pega(f, t, w * (tx.get("x", 0.5) + dx), h * tx.get("y", 0.2), q)
        if tx.get("arco"):                                           # línea punteada curva de la palabra al sujeto
            x0, y0 = w * tx.get("x", 0.5), h * tx.get("y", 0.2) + t.shape[0] * 0.8
            x1, y1 = w * tx["arco"][0], h * tx["arco"][1]
            for j in range(14):
                u = j / 13
                if u > q:
                    break
                bx = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * x0 + u * u * x1
                by = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y1
                cv2.circle(f, (int(bx), int(by)), max(1, w // 300), PE.hex2bgr(tx.get("color", "#ffffff")), -1, cv2.LINE_AA)
    return f

def _boceto_de(R, s, par, kpar, w, h, wf, hf):
    k = ("boc", id(s), kpar, w, h)
    if k in _cache:
        return _cache[k]
    b = par.get("boceto") or {}
    if isinstance(b, str):
        b = {"src": b}
    if b.get("src"):                                                 # boceto dibujado a mano / imagen propia
        im = _cubre(R.source(b["src"]).frame(0), w, h)
        if b.get("convertir"):
            im = bf_boceto(im, w, h)
    else:
        clave = b.get("clave", par.get("clave", sum(p["dur"] for p in par["planos"]) // 2))
        # las palabras se dibujan aparte, limpias y en gris: pasadas por el filtro quedarían hechas mancha
        fin = _final(R, dict(s, cadencia=0), {"planos": [dict(p, cadencia=0, aterriza=0, textos=[]) for p in par["planos"]]}, clave, clave, wf, hf)
        op = {q: b[q] for q in ("trazo", "sombreado", "rayado_fondo", "detalle", "seed") if q in b}
        op.setdefault("seed", 7 + kpar)
        if b.get("silueta"):
            if not isinstance(b["silueta"], bool):
                op["corte"] = b["silueta"]
            im = bf_silueta(fin, w, h, **op)
        elif b.get("aclara"):                                        # plano en penumbra: abre las sombras antes de sacar la línea
            lab = cv2.cvtColor(_cubre(fin, w, h), cv2.COLOR_BGR2LAB)
            lab[..., 0] = cv2.createCLAHE(4.0, (4, 4)).apply(lab[..., 0])
            im = bf_boceto(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), w, h, **op)
        elif all(p.get("src") == "black" for p in par["planos"]):
            im = np.full((h, w, 3), 255, np.uint8)
        else:
            im = bf_boceto(_cubre(fin, w, h), w, h, **op)
        a_ = 0
        for pl in par["planos"]:
            if clave < a_ + pl["dur"] or pl is par["planos"][-1]:
                break
            a_ += pl["dur"]
        for tx in pl.get("textos", []):
            fuente = {"serif": SERIF_IT, "sans": SANS_IT, "pixel": PIXEL}.get(tx.get("fuente", "serif"), tx.get("fuente"))
            _pega(im, _texto(tx["t"], int(min(w, h) * tx.get("size", 0.11)), fuente, "#3c3c3c", tx.get("tracking", 0.0)), w * tx.get("x", 0.5), h * tx.get("y", 0.2))
    if b.get("filas"):                                               # filas de guiones «texto por definir» (plano de texto)
        rnd = random.Random(kpar)
        fn = _font(PIXEL, max(8, int(w * 0.035)))
        pil = Image.fromarray(im)
        d = ImageDraw.Draw(pil)
        y = h * 0.03
        while y < h:
            if not (b["filas"][0] * h < y < b["filas"][1] * h):
                x = w * 0.03
                while x < w * 0.95:
                    t = rnd.choice(["▫▫▫", "▫▫▫▫▫", "– –", "– – –", "▫▫", "–"])
                    d.text((x, y), t, font=fn, fill=(190, 190, 190))
                    x += fn.getlength(t) + w * 0.03
            y += h * 0.047
        im = np.asarray(pil).copy()
    _cache[k] = im
    return im

def bf_comparativa(R, s, i, k):
    """Escena completa. Claves del plano:
      pares: [{f, fb?, clave?, boceto?, planos:[{dur, src|gen, in, cam, look, textos, aterriza, cadencia, ...}]}]
             f = cuadro en que entra el final; fb = cuadro en que entra el boceto (por defecto f; en el reel a veces ±1–2)
      caja_boceto, caja_final: [x, y, w, h] en fracción · etiquetas: {boceto, final, fuente, color, size_boceto, size_final, hueco}
      borde: {color, px} (filo del final) · borde_boceto: {color, px} · fondo: {color, panel, opacidad, reticula}
      entrada: lista de escalas por cuadro (o false) · cadencia: 5 (20 fps dentro de 25; 0 = cada cuadro)
      titulo: {t, hasta, y, size, fuente, color} (solo gancho)
    """
    W, H = R.W, R.H
    pares = s["pares"]
    f = _fondo(W, H, s.get("fondo", {})).copy()
    fm = PE.fmt(W, H)
    U = _unidad(W, H)                                                 # unidad de tamaños (= H en vertical)
    cb0, cf0 = {"h": (CAJA_BOCETO_H, CAJA_FINAL_H), "c": (CAJA_BOCETO_C, CAJA_FINAL_C)}.get(fm, (CAJA_BOCETO, CAJA_FINAL))
    bx, by, bw, bh = [int(round(v * d)) for v, d in zip(s.get("caja_boceto", cb0), (W, H, W, H))]
    fx, fy, fw, fh = [int(round(v * d)) for v, d in zip(s.get("caja_final", cf0), (W, H, W, H))]
    # par activo del final y del boceto (pueden ir desfasados 1–2 cuadros)
    kf_ = max([q for q, p in enumerate(pares) if p["f"] <= i] or [0])
    kb_ = max([q for q, p in enumerate(pares) if p.get("fb", p["f"]) <= i] or [0])
    f[fy:fy + fh, fx:fx + fw] = _final(R, s, pares[kf_], i - pares[kf_]["f"], i, fw, fh)
    f[by:by + bh, bx:bx + bw] = _boceto_de(R, s, pares[kb_], kb_, bw, bh, fw, fh)
    bo = s.get("borde", {"color": "#ffffff", "px": 2})
    if bo and bo.get("px", 0) > 0:
        cv2.rectangle(f, (fx - 1, fy - 1), (fx + fw, fy + fh), PE.hex2bgr(bo.get("color", "#ffffff")), bo["px"])
    bb = s.get("borde_boceto")
    if bb and bb.get("px", 0) > 0:
        cv2.rectangle(f, (bx - 1, by - 1), (bx + bw, by + bh), PE.hex2bgr(bb.get("color", "#ffffff")), bb["px"])
    et = s.get("etiquetas", {})
    fuente = et.get("fuente", PIXEL)
    hueco = et.get("hueco", 0.0151) * U                              # 29 px entre la etiqueta y su tarjeta
    for txt, size, cx, top in ((et.get("boceto", "Boceto"), et.get("size_boceto", 0.0307), bx + bw / 2 + et.get("dx_boceto", -0.012 if fm == "v" else 0) * W, by),
                               (et.get("final", "Video final"), et.get("size_final", 0.0380), fx + fw / 2 + et.get("dx_final", -0.009 if fm == "v" else 0) * W, fy)):
        if not txt:
            continue
        t = _texto(txt, int(size * U), fuente, et.get("color", "#ffffff"), et.get("tracking", 0.045), et.get("peso"))
        _pega(f, t, cx, top - hueco - t.shape[0] / 2)
    en = s.get("entrada", ENTRADA)
    if en and i < len(en) and en[i] != 1.0:                          # zoom-out único de entrada (todo el cuadro, fondo incluido)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, en[i])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ti = s.get("titulo")                                           # después del zoom: el título no se escala
    if ti and i < ti.get("hasta", 60):
        q = min(1.0, (ti.get("hasta", 60) - i) / 5.0)
        for j, linea in enumerate(ti["t"] if isinstance(ti["t"], list) else [ti["t"]]):
            col = ti.get("colores", [ti.get("color", "#ffffff")] * 9)[j]
            t = _texto(linea, int(ti.get("size", 0.040) * U), ti.get("fuente", os.path.join(_FONTS, "Montserrat-ExtraBold.ttf")), col, -0.01)
            if fm == "v":
                _pega(f, t, W * ti.get("x", 0.5), H * (ti.get("y", 0.10) + j * ti.get("size", 0.040) * 1.25), q)
            else:      # apaisado/cuadrado: sobre el boceto (hueco libre a la izquierda), sin pisar la etiqueta del final
                tx_ = W * ti["x"] if "x" in ti else bx + bw / 2
                t = PE.fit_w(t, bw * 1.02)
                _pega(f, t, tx_, H * ti.get("y", 0.10) + j * ti.get("size", 0.040) * 1.25 * U, q)
    return f

def g_bf_boceto(frame, g, lf, W, H, seed, R):
    """Gráfico: vuelve boceto lo que haya en la caja [x, y, w, h] (fracciones) del cuadro. Sirve para un «antes/después»
    por barrido: 'hasta' (0–1) limita el ancho convertido."""
    x, y, w, h = g.get("caja", [0, 0, 1, 1])
    x0, y0, w0, h0 = int(x * W), int(y * H), int(w * W), int(h * H)
    w1 = max(1, int(w0 * g.get("hasta", 1.0)))
    roi = frame[y0:y0 + h0, x0:x0 + w0]
    b = bf_boceto(roi, w0, h0, **{q: g[q] for q in ("trazo", "sombreado", "rayado_fondo", "detalle") if q in g})
    frame[y0:y0 + h0, x0:x0 + w1] = b[:, :w1]

SHOTS = {"bf_comparativa": bf_comparativa}
GFX = {"bf_boceto": g_bf_boceto}
TRANS = {}
POST = {}
