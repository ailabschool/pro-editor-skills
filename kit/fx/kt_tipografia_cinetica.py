"""kt_ · Tipografía cinética de video-ensayo (referencia Instagram DgrNN8aPHGM, 1920x1080, 24 fps).

Todo se mide en fracción del cuadro (x de 0 a 1 sobre el ancho, y y tamaños sobre el alto) y en cuadros a 24 fps.

GFX (se dibujan sobre cualquier plano):
  kt_fila      fila de palabras sueltas: "cuartos" (centros en k/(n+1)), "justificado" (primera pegada al margen
               izquierdo, última al derecho) o "centro" (bloque centrado con tamaños mezclados)
  kt_cifra     cifra gigante por partes (aparece glifo a glifo, una parte entra estirada) + palabra chica arriba/abajo
  kt_codigo    texto tipo terminal con marcas de esquina, corchetes, palabra de color y cursor de bloque
  kt_grafica   línea que se dibuja con brillo (verde) y remate de otro color (rojo)
  kt_iconos    cuadrícula de tarjetas-icono en cascada (tarjeta blanca -> icono) que luego se dispersa
  kt_estela    sprite de puntos con estela de copias de colores
  kt_barra     barra de progreso con degradado y brillo
  kt_logo      logotipo genérico que se arma (punto -> giro y escala) con datos a los lados
  kt_bajo      palabras chicas alineadas bajo una cifra (una por glifo)
  kt_descifra  línea espaciada que se descifra de izquierda a derecha con cursor de bloque
ESCENAS (plano completo, "scene"):
  kt_negro     fondo liso (negro #07080b por defecto) para colgar gráficos
  kt_resalte   frase de periódico desenfocada con una palabra resaltada en caja (alterna papel blanco / negro)
  kt_detras    texto enorme detrás de la persona (mate) + contorno pixelado + caja de imagen con marcas; con "fondo_src"
               el fondo es otra toma con su propia cámara (paralaje) y con "sube" el texto sale por detrás (de un horizonte)
  kt_texto_video  palabra gigante con el video dentro de las letras sobre negro
  kt_circular  anillos de texto que giran alrededor de un punto, inclinados y con desenfoque
  kt_paneles   paneles de video con esquinas redondas que entran deslizándose, etiquetas HUD
  kt_titular   tarjeta de titular de noticia girada en perspectiva que se acerca
POST:
  kt_glitch    barras desplazadas + bloques + negativo de 1 cuadro
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

HERE = os.path.dirname(os.path.abspath(__file__))
KTF = os.path.join(HERE, "..", "fonts", "kt")
NEGRO = "#07080b"
BLANCO = "#f6f5f0"
_fc, _tc = {}, {}

# ----------------------------------------------------------------------------- texto
def _font(spec, px):
    """spec: "Inter-Medium" / "SemiBold" (Montserrat) / ruta .ttf (los resuelve PE.font),
    "Archivo-<ancho 62..125>-<peso 100..900>" (variable, OFL) o "Plex" (IBM Plex Mono Medium, OFL)."""
    px = max(int(px), 4)
    key = (spec, px)
    if key in _fc:
        return _fc[key]
    if spec.startswith("Archivo"):
        _, wd, wg = spec.split("-")
        f = ImageFont.truetype(os.path.join(KTF, "Archivo-var.ttf"), px)
        f.set_variation_by_axes([int(wg), int(wd)])
    elif spec == "Plex":
        f = ImageFont.truetype(os.path.join(KTF, "IBMPlexMono-Medium.ttf"), px)
    else:
        f = PE.font(spec, px)
    _fc[key] = f
    return f

def _txt(text, px, spec="Inter-Medium", color=BLANCO, tracking=-0.055):
    """BGRA del texto recortado al alto de línea. Devuelve (img, ancho_util, pad)."""
    key = (text, int(px), spec, color, tracking)
    if key in _tc:
        return _tc[key]
    f = _font(spec, px)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += f.getlength(ch) + tr
    w = max(int(x - tr) + 2, 2)
    asc, desc = f.getmetrics()
    pad = 6
    im = Image.new("L", (w + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color)
    out[..., 3] = a
    _tc[key] = (out, w, pad)
    return _tc[key]

def _nat(W, H):
    return PE.fmt(W, H) == "h"

def _U(W, H):
    """Unidad de los tamaños. El estilo se midió en 16:9 (fracción del alto); en vertical y cuadrado es el lado corto,
    así un texto mide los mismos píxeles en 1920×1080 y en 1080×1920."""
    return H if _nat(W, H) else PE.corto(W, H)

def _UW(W, H):
    """Unidad de las distancias que en 16:9 se dan en fracción del ancho (separaciones, pasos de estela)."""
    return W if _nat(W, H) else PE.corto(W, H) * 16 / 9.

def _cabe(im, maxw):
    """Reduce un texto (img, ancho, pad) si pasa de maxw px."""
    if im[1] <= maxw:
        return im
    k = maxw / float(im[1])
    return (cv2.resize(im[0], None, fx=k, fy=k, interpolation=cv2.INTER_AREA), int(im[1] * k), im[2] * k)

def _cap_px(spec, cap_h):
    """Tamaño de fuente (px) para que la mayúscula mida cap_h px."""
    f = _font(spec, 200)
    b = f.getbbox("H")
    return cap_h * 200.0 / max(b[3] - b[1], 1)

def _ease(name, p):
    return PE.EASE[name](PE.clamp(p))

def _kf(keys, lf, ease="out_expo"):
    """keys: [[cuadro, v...], ...] -> lista interpolada con ease-out entre claves."""
    if lf <= keys[0][0]:
        return [v for v in keys[0][1:] if not isinstance(v, str)]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= lf <= b[0]:
            e = b[-1] if isinstance(b[-1], str) else ease        # una clave puede terminar con su curva: [..., "in"]
            p = _ease(e, (lf - a[0]) / max(b[0] - a[0], 1))
            return [x + (y - x) * p for x, y in zip(a[1:], b[1:]) if not isinstance(y, str) and not isinstance(x, str)]
    return [v for v in keys[-1][1:] if not isinstance(v, str)]

def _entrada(img, a):
    """Entrada de palabra en 3 cuadros: 45 % y desenfocada -> 80 % -> nítida."""
    if a >= 2:
        return img, 1.0
    return cv2.GaussianBlur(img, (0, 0), [5, 1.6][a]), [.45, .8][a]

# ----------------------------------------------------------------------------- GFX: fila de palabras
def kt_fila(frame, g, lf, W, H, seed=0, R=None):
    words = g["words"]
    size = g.get("size", .062)
    font, col, trk = g.get("font", "Inter-Medium"), g.get("color", BLANCO), g.get("tracking", -0.055)
    m = g.get("margin", .033)
    ims = []
    for w in words:
        ims.append(_txt(w["w"], size * _U(W, H) * w.get("big", 1), w.get("font", font), w.get("color", col), w.get("tracking", trk)))
    n = len(words)
    ws = [im[1] for im in ims]
    modo = g.get("modo", "cuartos")
    cys = None
    if not _nat(W, H):                   # vertical: la fila que no cabe a lo ancho se reparte en renglones
        ims = [_cabe(im, W * (1 - 2 * m)) for im in ims]
        ws = [im[1] for im in ims]
        cx, cys = _fila_v(g, ws, modo, m, size * _U(W, H), W, H)
    elif modo == "cuartos":
        cx = [(k + 1) / (n + 1) * W for k in range(n)]
    elif modo == "justificado":
        libre = (W * (1 - 2 * m) - sum(ws)) / max(n - 1, 1)
        cx, x = [], m * W
        for w_ in ws:
            cx.append(x + w_ / 2)
            x += w_ + libre
        if n == 3:                       # con tres palabras la del medio va al centro exacto (medido)
            cx[1] = W / 2
    else:                                # centro: bloque compacto
        gap = g.get("gap", .037) * W
        tot = sum(ws) + gap * (n - 1)
        cx, x = [], g.get("x", .5) * W - tot / 2
        for w_ in ws:
            cx.append(x + w_ / 2)
            x += w_ + gap
    y = g.get("y", .5) * H
    sH = size * _U(W, H)
    for j, (w, (im, _, _), c) in enumerate(zip(words, ims, cx)):
        a = lf - w.get("f", 0)
        if a < 0 or lf >= w.get("out", 10 ** 6):
            continue
        if cys:
            y = cys[j]
        im2, al = _entrada(im, a)
        if w.get("dim"):
            al *= w["dim"]
        if w.get("caja"):                # etiqueta: caja de color detrás de la palabra
            x0, x1 = int(c - im.shape[1] / 2 - .004 * W), int(c + im.shape[1] / 2 + .004 * W)
            hh = int(sH * .62)
            cv2.rectangle(frame, (x0, int(y - hh)), (x1, int(y + hh)), PE.hex2bgr(w["caja"]), -1)
        if g.get("sombra"):              # sombra suave para leer sobre metraje claro
            sh = cv2.GaussianBlur(im, (0, 0), sH * .12)
            sh[..., :3] = 0
            PE.blit(frame, sh, c, y + sH * .03, al * g["sombra"])
        if g.get("halo"):                # resplandor blanco suave (cierre): 0.3–1
            _halo(frame, im, c, y, sH * g.get("halo_r", .42), al * g["halo"])
        PE.blit(frame, im2, c, y, al)

def _halo(frame, im, cx, cy, radio, fuerza):
    """Suma el resplandor de un texto BGRA (a 1/4 de tamaño, para que no cueste)."""
    H, W = frame.shape[:2]
    m = int(radio * 3)
    a = cv2.copyMakeBorder(im, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    q = cv2.resize(a, (max(a.shape[1] // 4, 1), max(a.shape[0] // 4, 1)), interpolation=cv2.INTER_AREA).astype(np.float32)
    lz = q[..., :3] * (q[..., 3:] / 255.)
    lz = cv2.GaussianBlur(lz, (0, 0), radio / 4) * 1.5 + cv2.GaussianBlur(lz, (0, 0), radio / 14) * .5
    lz = cv2.resize(np.clip(lz * fuerza, 0, 255).astype(np.uint8), (a.shape[1], a.shape[0]))
    x0, y0 = int(cx - a.shape[1] / 2), int(cy - a.shape[0] / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + a.shape[1], W), min(y0 + a.shape[0], H)
    if xb > xa and yb > ya:
        frame[ya:yb, xa:xb] = cv2.add(frame[ya:yb, xa:xb], lz[ya - y0:yb - y0, xa - x0:xb - x0])

def _fila_v(g, ws, modo, m, px, W, H):
    """Reparto de una fila fuera de 16:9 -> (centros x, centros y). Mismo modo dentro de cada renglón; los renglones se
    apilan centrados en "y" (hacia arriba si "y" pasa de 0.7, para no salir del área segura)."""
    n, util, sep = len(ws), W * (1 - 2 * m), .32 * px
    gap = min(g.get("gap", .037) * _UW(W, H), .6 * px) if modo == "centro" else sep
    rows = [[]]
    for k in range(n):
        if rows[-1] and sum(ws[j] for j in rows[-1]) + gap * len(rows[-1]) + ws[k] > util:
            rows.append([])
        rows[-1].append(k)
    if len(rows) > 1:                    # renglones parejos: se reparte de nuevo con el ancho medio como tope
        tope = max((sum(ws) + gap * (n - 1)) / len(rows) * 1.12, max(ws))
        r2 = [[]]
        for k in range(n):
            if r2[-1] and sum(ws[j] for j in r2[-1]) + gap * len(r2[-1]) + ws[k] > tope and len(r2) < len(rows):
                r2.append([])
            r2[-1].append(k)
        if all(sum(ws[j] for j in q) + gap * (len(q) - 1) <= util for q in r2):      # si un renglón ya no cabe, se queda el primer reparto
            rows = r2
    cx, cy = [0.0] * n, [0.0] * n
    y, paso = g.get("y", .5) * H, px * g.get("interlinea", 1.28)
    y0 = y - (len(rows) - 1) * paso * (1.0 if g.get("y", .5) > .7 else (0.0 if g.get("y", .5) < .3 else .5))
    for r, row in enumerate(rows):
        tot = sum(ws[j] for j in row)
        nr = len(row)
        if modo == "cuartos" and len(rows) == 1 and all(ws[j] < W / (nr + 1) - sep for j in row):
            xs = [(q + 1) / (nr + 1) * W for q in range(nr)]
        elif modo == "justificado" and nr > 1:
            libre = (util - tot) / (nr - 1)
            xs, x = [], m * W
            for j in row:
                xs.append(x + ws[j] / 2); x += ws[j] + libre
            if nr == 3:
                xs[1] = W / 2
        else:
            x = (g.get("x", .5) if modo == "centro" else .5) * W - (tot + gap * (nr - 1)) / 2
            x = min(max(x, m * W), W * (1 - m) - (tot + gap * (nr - 1)))
            xs = []
            for j in row:
                xs.append(x + ws[j] / 2); x += ws[j] + gap
        for j, xx in zip(row, xs):
            cx[j], cy[j] = xx, y0 + r * paso
    return cx, cy

# ----------------------------------------------------------------------------- GFX: cifra gigante
_EST = [3.2, 2.7, 1.7, 1.25, 1.08, 1.02]
def kt_cifra(frame, g, lf, W, H, seed=0, R=None):
    parts = g["parts"]
    cap = g.get("cap", .30) * _U(W, H)
    col = g.get("color", BLANCO)
    z = 1.0
    if g.get("zoom"):                    # [cuadro en que empieza, escala final, cuadros]
        f0, s1 = g["zoom"][0], g["zoom"][1]
        z = 1 + (s1 - 1) * _ease("in", (lf - f0) / max(g["zoom"][2] if len(g["zoom"]) > 2 else 8, 1)) if lf >= f0 else 1
    ancho = g.get("ancho", .935) * W
    def medidas(k):
        ims = []
        for p in parts:
            sp = p.get("font", g.get("font", "Inter-SemiBold"))
            ims.append(_txt(p["t"], _cap_px(sp, cap) * k * p.get("s", 1), sp, p.get("color", col), p.get("tracking", g.get("tracking", -0.06))))
        return ims
    ims = medidas(1.0)
    gap = g.get("gap", .012) * _UW(W, H)
    tot = sum(im[1] for im in ims) + gap * (len(ims) - 1)
    k = min(1.0, ancho / tot) * z
    if k != 1.0:
        ims = medidas(k)
        gap *= k
        tot = sum(im[1] for im in ims) + gap * (len(ims) - 1)
    cx0, y = g.get("x", .5) * W, g.get("y", .5) * H
    x = cx0 - tot / 2
    for p, (im, w_, pad) in zip(parts, ims):
        a = lf - p.get("f", 0)
        c = x + w_ / 2
        x += w_ + gap
        if a < 0:
            continue
        if p.get("stretch") and a < len(_EST):
            sy = _EST[a]
            im2 = cv2.resize(im, None, fx=1, fy=sy, interpolation=cv2.INTER_LINEAR)
            if a < 2:                    # dos cuadros de mosaico
                q = 26 if a == 0 else 14
                sm = cv2.resize(im2, (max(im2.shape[1] // q, 1), max(im2.shape[0] // q, 1)), interpolation=cv2.INTER_AREA)
                sm[..., 3] = np.where(sm[..., 3] > 90, 255, 0)
                im2 = cv2.resize(sm, (im2.shape[1], im2.shape[0]), interpolation=cv2.INTER_NEAREST)
            PE.blit(frame, im2, c, y)
        else:
            PE.blit(frame, im, c, y)
    for key, dy in (("arriba", -1), ("abajo", 1)):
        s = g.get(key)
        if s and lf >= s.get("f", 0):
            px = s.get("size", .125) * _U(W, H)
            im, _, _ = _txt(s["t"], px, s.get("font", "Inter-Medium"), s.get("color", col), -0.06)
            capz = cap * z
            if not _nat(W, H):           # la palabra chica cabe en el ancho y se pega a la cifra ya reducida
                im, capz = _cabe((im, im.shape[1], 6), .92 * W)[0], cap * k
            im2, al = _entrada(im, lf - s.get("f", 0))
            PE.blit(frame, im2, s.get("x", g.get("x", .5)) * W, y + dy * (capz * .5 + px * s.get("sep", .62)), al)

def kt_bajo(frame, g, lf, W, H, seed=0, R=None):
    """Palabras chicas con x izquierda fija cada una: {"words": [{"w","x","f"}], "y", "size"}."""
    px = g.get("size", .046) * _U(W, H)
    if not _nat(W, H):                   # las x son fijas: si las palabras se enciman se achica la letra (hasta 0.6)
        ww = sorted((w["x"] * W, _txt(w["w"], px, g.get("font", "Inter-Medium"), g.get("color", BLANCO), -0.055)[1]) for w in g["words"])
        ks = [(xb - xa - .25 * px) / max(wa, 1) for (xa, wa), (xb, _) in zip(ww, ww[1:])] + [(.97 * W - ww[-1][0]) / max(ww[-1][1], 1)]
        px *= min(1.0, max(min(ks), .6))
    for w in g["words"]:
        a = lf - w.get("f", 0)
        if a < 0:
            continue
        im, w_, pad = _txt(w["w"], px, g.get("font", "Inter-Medium"), g.get("color", BLANCO), -0.055)
        im2, al = _entrada(im, a)
        PE.blit(frame, im2, w["x"] * W - pad, g.get("y", .707) * H, al, anchor="l")

# ----------------------------------------------------------------------------- GFX: código / terminal
def kt_codigo(frame, g, lf, W, H, seed=0, R=None):
    words = [w for w in g["words"] if lf >= w.get("f", 0)]
    if not words:
        return
    px = g.get("size", .058) * _U(W, H)
    font = g.get("font", "Plex")
    if not _nat(W, H):                   # la línea completa (todas las palabras) debe caber en 0.88 del ancho
        full = sum(_txt(w["w"], px, font, BLANCO, g.get("tracking", -0.02))[1] for w in g["words"]) + px * .55 * (len(g["words"]) - 1)
        px *= min(1.0, .88 * W / max(full, 1))
    ims = [_txt(w["w"], px, font, w.get("color", g.get("color", BLANCO)), g.get("tracking", -0.02)) for w in words]
    sp = px * .55
    tot = sum(im[1] for im in ims) + sp * (len(ims) - 1)
    x, y = g.get("x", .5) * W - tot / 2, g.get("y", .5) * H
    x0 = x
    cur = g.get("cursor")               # [cuadro inicio, cuadro fin]: bloque blanco que tapa la última palabra
    for j, (w, (im, w_, pad)) in enumerate(zip(words, ims)):
        if cur and j == len(words) - 1 and cur[0] <= lf < cur[1]:
            cv2.rectangle(frame, (int(x), int(y - px * .42)), (int(x + w_), int(y + px * .42)), PE.hex2bgr(BLANCO), -1)
        else:
            PE.blit(frame, im, x - pad, y, 1.0, anchor="l")
        x += w_ + sp
    if g.get("esquinas", True):         # marcas de esquina de 2 px alrededor del bloque
        c = PE.hex2bgr(BLANCO)
        t = max(int(.003 * _U(W, H)), 2)
        xa, xb, ya, yb = int(x0 - px * .25), int(x - sp + px * .25), int(y - px * .55), int(y + px * .55)
        for (cx, cy) in ((xa, ya), (xb, ya), (xa, yb), (xb, yb)):
            cv2.rectangle(frame, (cx - t, cy - t), (cx + t, cy + t), c, -1)

# ----------------------------------------------------------------------------- GFX: línea que se descifra
_CIF = "ABCDEFGHKLMNPRSTUXYZ0123456789#/+"
def kt_descifra(frame, g, lf, W, H, seed=0, R=None):
    """"t" en mayúsculas muy espaciadas: cada letra pasa por signos al azar (con semilla) y se fija de izquierda a derecha en
    "frames" cuadros; un cursor de bloque va delante y al llegar al final adelgaza hasta irse."""
    t = g["t"]
    px, sep = g.get("size", .05) * _U(W, H), g.get("sep", .95)
    font = g.get("font", "Plex")
    filas = t.split("|")                 # "|" parte la línea solo fuera de 16:9 (en 16:9 es un espacio)
    if _nat(W, H):
        filas = [" ".join(filas)]
    n = max(len(q) for q in filas)
    paso = min(px * sep, (.9 * W) / max(n, 1))
    px = paso / sep
    N = sum(len(q) for q in filas)
    fr = g.get("frames", 16)
    fijas = int(N * PE.clamp((lf + 1) / fr))
    rng = np.random.default_rng(seed * 31 + 7 + lf // 2)
    azar = rng.integers(0, len(_CIF), N + 1)
    k, y0 = 0, g.get("y", .5) * H - (len(filas) - 1) * px * .85
    for fi, q in enumerate(filas):
        x = g.get("x", .5) * W - (len(q) - 1) * paso / 2
        y = y0 + fi * px * 1.7
        for ch in q:
            if k < fijas or (k < fijas + g.get("cola", 5) and lf < fr):
                c = ch if k < fijas or ch == " " else _CIF[azar[k]]
                if c != " ":
                    im, _, _ = _txt(c, px, font, g.get("color", BLANCO) if k < fijas else g.get("color_cif", "#8d9096"), 0)
                    PE.blit(frame, im, x, y)
            if k == min(fijas, N - 1) and lf < fr + 6:
                an = paso * .62 * (1 if lf < fr else max(1 - (lf - fr + 1) / 6., .06))
                xc = x + (paso * .9 if fijas >= N else 0)
                cv2.rectangle(frame, (int(xc - an / 2), int(y - px * .5)), (int(xc + an / 2), int(y + px * .5)), PE.hex2bgr(g.get("cursor", "#ffb21a")), -1)
            x += paso
            k += 1

# ----------------------------------------------------------------------------- GFX: gráfica de línea
def kt_grafica(frame, g, lf, W, H, seed=0, R=None):
    pts = np.array(g["pts"], np.float32) * [W, H]
    p = _ease(g.get("ease", "linear"), (lf + 1) / max(g.get("frames", 16), 1))
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = seg.sum() * p
    caida = g.get("caida", len(pts))    # índice del punto desde el que la línea cambia de color
    lay = np.zeros_like(frame)
    th = max(int(g.get("grosor", .007) * _U(W, H)), 2)
    acc = 0.0
    for j, s_ in enumerate(seg):
        if acc >= L:
            break
        t = min(1.0, (L - acc) / max(s_, 1e-3))
        a, b = pts[j], pts[j] + (pts[j + 1] - pts[j]) * t
        col = PE.hex2bgr(g.get("color2", "#ff2a2a") if j + 1 >= caida else g.get("color", "#19e34a"))
        for q, c_ in g.get("tramos", []):   # [[índice de punto, "#color"], ...]: la línea cambia de color varias veces
            if j >= q:
                col = PE.hex2bgr(c_)
        cv2.line(lay, tuple(int(v) for v in a), tuple(int(v) for v in b), col, th, cv2.LINE_AA)
        acc += s_
    sm = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(sm, (0, 0), g.get("brillo", 7)), (W, H))
    cv2.add(frame, glow, frame)
    cv2.add(frame, glow, frame)
    m = lay.max(axis=2) > 0
    frame[m] = cv2.addWeighted(lay, .8, np.full_like(lay, 255), .2, 0)[m]

# ----------------------------------------------------------------------------- iconos generados
_PAL = ["#c8402f", "#1f7a8c", "#e0a526", "#2b4c7e", "#5a8f3c", "#7d3c98", "#d9622b", "#16324f", "#b83b5e", "#3a7d6b"]
_ic = {}
def _icono(kind, size, color=None, mono=False):
    key = (kind, size, color, mono)
    if key in _ic:
        return _ic[key]
    s = size
    bg = PE.hex2bgr(color or _PAL[kind % len(_PAL)])
    im = np.full((s, s, 3), bg, np.uint8)
    cv2.rectangle(im, (0, int(s * .72)), (s, s), tuple(int(v * .6) for v in bg), -1)
    w = (245, 244, 240)
    t = max(s // 22, 2)
    c = s // 2
    k = kind % 10
    if k == 0:      # chip
        cv2.rectangle(im, (int(s * .3), int(s * .25)), (int(s * .7), int(s * .62)), w, t)
        for j in range(4):
            x = int(s * (.36 + j * .095))
            cv2.line(im, (x, int(s * .16)), (x, int(s * .25)), w, t); cv2.line(im, (x, int(s * .62)), (x, int(s * .7)), w, t)
    elif k == 1:    # globo de chat
        cv2.rectangle(im, (int(s * .22), int(s * .22)), (int(s * .78), int(s * .56)), w, -1)
        cv2.fillPoly(im, [np.array([[s * .32, s * .56], [s * .3, s * .7], [s * .46, s * .56]], np.int32)], w)
    elif k == 2:    # red de nodos
        P = [(int(s * a), int(s * b)) for a, b in ((.25, .3), (.72, .22), (.5, .45), (.3, .62), (.76, .6))]
        for a, b in ((0, 2), (1, 2), (2, 3), (2, 4), (0, 1)):
            cv2.line(im, P[a], P[b], w, t, cv2.LINE_AA)
        for q in P:
            cv2.circle(im, q, s // 14, w, -1, cv2.LINE_AA)
    elif k == 3:    # documento
        cv2.rectangle(im, (int(s * .3), int(s * .16)), (int(s * .7), int(s * .66)), w, -1)
        for j in range(4):
            cv2.line(im, (int(s * .36), int(s * (.26 + j * .1))), (int(s * (.64 - (j % 2) * .1)), int(s * (.26 + j * .1))), bg, t)
    elif k == 4:    # reproducir
        cv2.fillPoly(im, [np.array([[s * .36, s * .2], [s * .36, s * .64], [s * .72, s * .42]], np.int32)], w, cv2.LINE_AA)
    elif k == 5:    # barras
        for j, hh in enumerate((.2, .34, .26, .46)):
            cv2.rectangle(im, (int(s * (.24 + j * .14)), int(s * (.66 - hh))), (int(s * (.33 + j * .14)), int(s * .66)), w, -1)
    elif k == 6:    # ojo / lente
        cv2.ellipse(im, (c, int(s * .42)), (int(s * .3), int(s * .17)), 0, 0, 360, w, t, cv2.LINE_AA)
        cv2.circle(im, (c, int(s * .42)), s // 10, w, -1, cv2.LINE_AA)
    elif k == 7:    # letras IA
        f = _font("Archivo-75-900", int(s * .46))
        pil = Image.fromarray(im); ImageDraw.Draw(pil).text((int(s * .25), int(s * .16)), "IA", font=f, fill=w); im = np.array(pil)
    elif k == 8:    # rayo
        cv2.fillPoly(im, [np.array([[s * .56, s * .14], [s * .32, s * .46], [s * .48, s * .46], [s * .4, s * .7], [s * .68, s * .36], [s * .52, s * .36]], np.int32)], w, cv2.LINE_AA)
    else:           # engrane
        cv2.circle(im, (c, int(s * .42)), int(s * .2), w, t * 2, cv2.LINE_AA)
        for j in range(8):
            a = j * math.pi / 4
            cv2.line(im, (int(c + s * .2 * math.cos(a)), int(s * .42 + s * .2 * math.sin(a))), (int(c + s * .29 * math.cos(a)), int(s * .42 + s * .29 * math.sin(a))), w, t * 2)
    if mono:
        gq = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        im = cv2.addWeighted(im, .35, cv2.merge([gq] * 3), .65, 0)
    _ic[key] = im
    return im

_fo = {}
def _foto(R, src, w, h, mono=False):
    """Foto o cuadro de un clip recortado al tamaño de la tarjeta (se guarda: cada tarjeta se calcula una vez)."""
    key = (R.base, src, w, h, mono)
    if key not in _fo:
        im = R.source(src).frame(0)
        k = max(w / im.shape[1], h / im.shape[0])
        im = cv2.resize(im, (max(int(im.shape[1] * k + .5), w), max(int(im.shape[0] * k + .5), h)), interpolation=cv2.INTER_AREA)
        y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
        im = im[y:y + h, x:x + w].copy()
        if mono:
            im = cv2.addWeighted(im, .45, cv2.merge([cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)] * 3), .55, 0)
        _fo[key] = im
    return _fo[key]

def kt_iconos(frame, g, lf, W, H, seed=0, R=None):
    cols, rows = g.get("cols", 6), g.get("rows", 3)
    x0, y0, x1, y1 = g.get("box", [.36, .12, .64, .9])
    n = g.get("n", cols * rows)
    paso = g.get("paso", 1)             # cuadros entre tarjeta y tarjeta
    disp = g.get("dispersa", 10 ** 6)
    fuera = g.get("fuera", 10 ** 6)
    rng = np.random.default_rng(seed + 5)
    orden_out = rng.permutation(n)
    cw, ch = (x1 - x0) * W / cols, (y1 - y0) * H / rows
    abre = g.get("abre", 2.3)
    if not _nat(W, H):                   # vertical: la retícula conserva la proporción de sus celdas y ocupa el ancho
        asp = g.get("celda", ((y1 - y0) * 9 / rows) / ((x1 - x0) * 16 / cols))      # alto/ancho de la celda
        bw = min(max(x1 - x0, .8), .88)
        cw = bw * W / cols
        ch = min(cw * asp, .62 * H / rows)
        xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
        abre = max((x1 - x0) * (1 + abre) / bw - 1, .12)          # al dispersarse llega igual de lejos respecto al cuadro
        x0, x1, y0, y1 = xc - bw / 2, xc + bw / 2, yc - ch * rows / 2 / H, yc + ch * rows / 2 / H
    side = int(min(cw, ch) * .94)
    pd = _ease("out_expo", (lf - disp) / 6) if lf >= disp else 0
    for j in range(n):
        a = lf - j * paso
        if a < 0:
            continue
        if lf >= fuera and (lf - fuera) * g.get("fuera_paso", 2) > orden_out[j]:
            continue
        cx = x0 * W + (j % cols + .5) * cw + g.get("deriva", 0) * W * (1 - _ease("out", lf / max(n * paso, 1)))
        cy = y0 * H + (j // cols + .5) * ch
        sc = 1.0
        if pd > 0:                       # se abren desde el centro y se encogen
            cx = W / 2 + (cx - W / 2) * (1 + pd * abre)
            cy = H / 2 + (cy - H / 2) * (1 + pd * .55)
            sc = 1 - pd * .42
        tw, th_ = max(int(cw * .95 * sc), 8), max(int(ch * .95 * sc), 8)      # tarjeta vertical que llena su celda
        if a < 2:                        # 2 cuadros de tarjeta blanca, la primera a media anchura (giro)
            im = np.full((th_, max(int(tw * (.55 if a == 0 else 1)), 4), 3), PE.hex2bgr(BLANCO), np.uint8)
        elif g.get("srcs"):              # tarjetas con fotos propias en vez de iconos
            im = _foto(R, g["srcs"][j % len(g["srcs"])], int(cw * .95), int(ch * .95), mono=pd > .5)
            if im.shape[:2] != (th_, tw):
                im = cv2.resize(im, (tw, th_), interpolation=cv2.INTER_AREA)
        else:
            im = cv2.resize(_icono(j + g.get("desfase", 0), side, mono=pd > .5), (tw, th_), interpolation=cv2.INTER_AREA)
        hh, ww = im.shape[:2]
        xa, ya = int(cx - ww / 2), int(cy - hh / 2)
        xb, yb = min(xa + ww, W), min(ya + hh, H)
        if xb <= max(xa, 0) or yb <= max(ya, 0):
            continue
        frame[max(ya, 0):yb, max(xa, 0):xb] = im[max(-ya, 0):yb - ya, max(-xa, 0):xb - xa]

# ----------------------------------------------------------------------------- sprite de puntos + estela
_SPR = ["....######....", "...########...", "..##.####.##..", "..##.####.##..", "..##########..", "...###..###...", "...########...",
        ".....####.....", "..##########..", ".####.##.####.", ".###.####.###.", ".##.######.##.", "....##..##....", "....##..##....", "...###..###..."]
_SOL = ["......##......", "..#...##...#..", "...#......#...", "......##......", "....######....", "#..########..#", "..##########..",
        ".############.", ".############.", "..............", "..##########..", "..............", "....######....", "..............", "......##......"]
FIGURAS = {"robot": _SPR, "sol": _SOL}   # filas de 14 celdas: # = punto encendido
_sp = {}
def _sprite(px, modo="puntos", dens=1.0, seed=0, color="#f6f5f0", figura="robot"):
    _SPR = FIGURAS[figura]
    key = (px, modo, round(dens, 2), seed, color, figura)
    if key in _sp:
        return _sp[key]
    hh, ww = len(_SPR), len(_SPR[0])
    sub = 4                              # cada celda = 4x4 subpíxeles con tramado ordenado
    m = np.array([[c == "#" for c in r] for r in _SPR], np.uint8)
    m = np.kron(m, np.ones((sub, sub), np.uint8))
    if modo == "puntos":
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        m = m * (((xx + yy) % 2 == 0) | (yy < 10)).astype(np.uint8)
    if dens < 1:
        rng = np.random.default_rng(seed)
        blk = rng.random((m.shape[0] // 2 + 1, m.shape[1] // 2 + 1)) < dens
        m = m * np.kron(blk, np.ones((2, 2), np.uint8))[:m.shape[0], :m.shape[1]]
    k = max(int(px / (hh * sub)), 1)
    a = np.kron(m, np.ones((k, k), np.uint8)) * 255
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color)
    out[..., 3] = a
    _sp[key] = out
    return out

def kt_estela(frame, g, lf, W, H, seed=0, R=None):
    px = g.get("size", .16) * _U(W, H)
    cols = g.get("colores", ["#f6f5f0", "#bdbdbd", "#8f8f8f", "#3fae8f", "#2f8fbf", "#2b6fd0", "#1e4fa8"])
    n = len(cols)
    f0 = g.get("estela_f", 14)          # cuadro en que empiezan a salir las copias (una por cuadro)
    dx = g.get("dx", .017) * _UW(W, H)
    x = (_kf(g["xk"], lf)[0] if g.get("xk") else g.get("x", .5)) * W
    if not _nat(W, H):                   # el recorrido (medido desde el centro) y la estela siguen a la unidad, y caben
        x = W / 2 + (x / W - .5) * _UW(W, H)
        dx = min(dx, (.94 * W - px) / max(n - 1, 1))
        cola = (n - 1) * dx
        izq = g.get("sentido", 1) < 0
        x = min(max(x, .03 * W + px / 2 + (cola if izq else 0)), .97 * W - px / 2 - (0 if izq else cola))
    y = g.get("y", .5) * H
    dens = PE.clamp((lf + 1) / max(g.get("revela", 8), 1))
    modo = g.get("modo", "puntos")
    vis = 1 if lf < f0 else min(n, 1 + (lf - f0) // g.get("estela_paso", 1) + 1)
    sent = g.get("sentido", 1)          # 1: la estela crece a la derecha; -1: queda detrás a la derecha del sprite
    fig = g.get("figura", "robot")      # "robot" | "sol" (o la que agregues a FIGURAS)
    for j in range(vis - 1, -1, -1):     # las copias primero, el sprite principal encima
        spr = _sprite(px, modo if (j == 0 or modo == "puntos") else "solido", dens if j == 0 else 1.0, seed + lf // 2, cols[j], fig)
        PE.blit(frame, spr, x + sent * j * dx, y)
    if g.get("borde"):                   # contorno de color alrededor del sprite principal (estilo recorte)
        spr = _sprite(px, "solido", 1.0, 0, g["borde"], fig)
        a = spr[..., 3]
        ring = cv2.dilate(a, np.ones((9, 9), np.uint8)) - a
        r2 = spr.copy(); r2[..., 3] = ring
        PE.blit(frame, r2, x, y)
        PE.blit(frame, _sprite(px, modo, 1.0, 0, cols[0], fig), x, y)

# ----------------------------------------------------------------------------- barra de progreso
def kt_barra(frame, g, lf, W, H, seed=0, R=None):
    p = _ease("inout", (lf + 1) / max(g.get("frames", 24), 1))
    w, h = min(g.get("w", .09) * _UW(W, H), .8 * W), g.get("h", .014) * _U(W, H)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    x0, x1 = int(cx - w / 2), int(cx - w / 2 + w * max(p, .08))
    ca, cb = np.array(PE.hex2bgr(g.get("color", "#3b6cff")), np.float32), np.array(PE.hex2bgr(g.get("color2", "#c05cff")), np.float32)
    lay = np.zeros_like(frame)
    grad = np.linspace(0, 1, max(x1 - x0, 1), dtype=np.float32)[None, :, None]
    lay[int(cy - h / 2):int(cy + h / 2), x0:x1] = (ca * (1 - grad) + cb * grad).astype(np.uint8)
    glow = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4)), (0, 0), 6), (W, H))
    cv2.add(frame, glow, frame)
    m = lay.max(axis=2) > 0
    frame[m] = lay[m]

# ----------------------------------------------------------------------------- logotipo genérico
def kt_logo(frame, g, lf, W, H, seed=0, R=None):
    """Monograma genérico (dos glifos + rótulo espaciado). Entra como punto, gira -18°->0 y escala con out-expo en 6 cuadros,
    luego crece despacio. "datos": [{"k","v","lado":-1|1,"f"}] aparecen a los lados."""
    col = g.get("color", "#0b0b0d")
    U, UW = _U(W, H), _UW(W, H)
    cap0 = g.get("cap", .11) * U
    p = _ease("out_expo", (lf + 1) / 6)
    grow = 1 + g.get("crece", .9) * _ease("inout", (lf - 6) / max(g.get("frames", 30) - 6, 1)) if lf > 6 else 1
    cap = max(cap0 * (.06 + .94 * p) * grow, 3)
    im, w_, pad = _txt(g.get("t", "A1"), _cap_px("Archivo-110-900", cap), "Archivo-110-900", col, -0.09)
    sub, sw, _ = _txt(g.get("sub", "L A B  D E  E J E M P L O"), max(cap * .16, 4), "Archivo-100-700", g.get("color_sub", col), .1)
    hh = im.shape[0] + sub.shape[0]
    lay = np.zeros((hh, max(im.shape[1], sub.shape[1]), 4), np.uint8)
    lay[:im.shape[0], (lay.shape[1] - im.shape[1]) // 2:(lay.shape[1] - im.shape[1]) // 2 + im.shape[1]] = im
    y0 = int(im.shape[0] * .86)
    xs = (lay.shape[1] - sub.shape[1]) // 2
    reg = lay[y0:y0 + sub.shape[0], xs:xs + sub.shape[1]]
    reg[:] = np.maximum(reg, sub[:reg.shape[0]])
    ang = g.get("giro", -18) * (1 - p)
    if abs(ang) > .2:
        M = cv2.getRotationMatrix2D((lay.shape[1] / 2, lay.shape[0] / 2), ang, 1)
        lay = cv2.warpAffine(lay, M, (lay.shape[1], lay.shape[0]))
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    PE.blit(frame, lay, cx, cy)
    def lado(d, ancho):                  # ¿cabe el dato junto a las siglas? (si uno no cabe, bajan los dos)
        q = cx + d.get("lado", 1) * (w_ / 2 + .075 * UW * grow)
        return .04 * W + ancho / 2 < q < .96 * W - ancho / 2
    baja = not _nat(W, H) and any(not lado(d, max(_txt(d["k"], .026 * U * grow, "Inter-Regular", "#8a8a8a", -0.04)[1],
                                                  _txt(d["v"], .046 * U * grow, "Inter-SemiBold", d.get("color", col), -0.05)[1])) for d in g.get("datos", []))
    for d in g.get("datos", []):
        a = lf - d.get("f", 8)
        if a < 0:
            continue
        kx = cx + d.get("lado", 1) * (w_ / 2 + .075 * UW * grow)
        k1, _, _ = _txt(d["k"], .026 * U * grow, "Inter-Regular", "#8a8a8a", -0.04)
        v1, _, _ = _txt(d["v"], .046 * U * grow, "Inter-SemiBold", d.get("color", col), -0.05)
        k2, al = _entrada(k1, a)
        ky = cy
        if baja:
            kx = cx + d.get("lado", 1) * .22 * W             # no caben a los lados: van debajo del logotipo, en dos columnas
            ky = cy + lay.shape[0] * .5 + .075 * U * grow
        PE.blit(frame, k2, kx, ky - .03 * U * grow, al)
        PE.blit(frame, v1, kx, ky + .012 * U * grow, al)

# ----------------------------------------------------------------------------- POST: glitch
def kt_glitch(f, p, i, s, R):
    H, W = f.shape[:2]
    li = i - p.get("start", 0)
    if li in p.get("inv", []):
        f = cv2.bitwise_not(f)
    rng = np.random.default_rng(p.get("seed", 3) * 977 + li // p.get("cada", 1))
    fz = p.get("fuerza", 1.0)
    f = f.copy()
    for _ in range(int(p.get("barras", 3) * fz)):
        y = int(rng.integers(0, H - 40)); h = int(rng.integers(6, int(.05 * H))); dx = int(rng.integers(-int(.07 * W), int(.07 * W)))
        f[y:y + h] = np.roll(f[y:y + h], dx, axis=1)
    for _ in range(int(p.get("bloques", 5) * fz)):
        x = int(rng.integers(0, W - 80)); y = int(rng.integers(0, H - 30))
        w = int(rng.integers(int(.008 * W), int(.045 * W))); h = int(rng.integers(int(.008 * H), int(.03 * H)))
        v = int(rng.integers(120, 250))
        blk = np.full((h, w, 3), v, np.uint8)
        blk[:, ::max(w // 4, 1)] = max(v - 70, 0)
        f[y:y + h, x:x + w] = blk[:f[y:y + h, x:x + w].shape[0], :f[y:y + h, x:x + w].shape[1]]
    return f

# ----------------------------------------------------------------------------- ESCENA: fondo liso
def _viñeta(W, H, fuerza):
    key = ("v", W, H, fuerza)
    if key not in _ic:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
        m = 1 - fuerza * np.clip((d - .3) / .7, 0, 1) ** 1.5
        _ic[key] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
    return _ic[key]

def kt_negro(R, s, i, k):
    f = np.full((R.H, R.W, 3), PE.hex2bgr(s.get("color", NEGRO)), np.uint8)
    for a, b, c in s.get("cambia", []):  # [[cuadro ini, cuadro fin, "#color"], ...] cambios secos de fondo
        if a <= i < b:
            f[:] = PE.hex2bgr(c)
    if s.get("vineta"):
        f = cv2.multiply(f, _viñeta(R.W, R.H, s["vineta"]), scale=1 / 255)
    return f

# ----------------------------------------------------------------------------- ESCENA: frase de periódico resaltada
def kt_resalte(R, s, i, k):
    W, H = R.W, R.H
    cada = s.get("cada", 3)
    vs = s["variantes"]                  # [{"antes","clave","despues","linea2","font","papel":true}]
    v = vs[min(i // cada, len(vs) - 1) % len(vs)]
    papel = v.get("papel", (i // cada) % 2 == 0)
    if s.get("flips") is not None:       # cuadros exactos en que el fondo cambia de papel a negro o al revés
        papel = (sum(1 for f_ in s["flips"] if f_ <= i) % 2 == 1) != s.get("papel0", False)
    bg, fg = (PE.hex2bgr("#f1efea"), "#16161a") if papel else (PE.hex2bgr(NEGRO), "#e9e7e2")
    f = np.full((H, W, 3), bg, np.uint8)
    px = s.get("size", .15) * _U(W, H)
    y = s.get("y", .46) * H
    xk = s.get("x", .345) * W            # x fija donde empieza la palabra clave en todas las variantes
    font = v.get("font", "PTSerif-Bold")
    font = os.path.join(HERE, "..", "fonts", font + ".ttf") if font.startswith("PTSerif") else font
    if not _nat(W, H):                   # la palabra clave (la más larga de las variantes) cabe entera: letra y x se ajustan
        key = ("res", id(s), W, H)
        if key not in _ic:
            fq = lambda vv: (os.path.join(HERE, "..", "fonts", vv.get("font", "PTSerif-Bold") + ".ttf") if vv.get("font", "PTSerif-Bold").startswith("PTSerif") else vv["font"])
            mw = max(_txt(vv["clave"], px, fq(vv), "#000000", -0.02)[1] for vv in vs)
            kq = min(1.0, .84 * W / mw)
            _ic[key] = (kq, min(xk, .93 * W - mw * kq))
        px, xk = px * _ic[key][0], max(_ic[key][1], .07 * W)
    cl, cw, pad = _txt(v["clave"], px, font, fg, -0.02)
    an, aw, _ = _txt(v.get("antes", ""), px, font, fg, -0.02)
    de, dw, _ = _txt(v.get("despues", ""), px, font, fg, -0.02)
    l2, lw, _ = _txt(v.get("linea2", ""), px, font, fg, -0.02)
    lay = np.full((H, W, 3), bg, np.uint8)
    PE.blit(lay, an, xk - aw - px * .28 - pad, y, anchor="l")
    PE.blit(lay, de, xk + cw + px * .28 - pad, y, anchor="l")
    PE.blit(lay, l2, xk - aw * .6 - pad, y + px * 1.22, anchor="l")
    lay = cv2.GaussianBlur(lay, (0, 0), s.get("blur", 5))
    f = lay
    # palabra clave nítida + caja que crece letra a letra
    n = len(v["clave"])
    q = min(n, int(max(i - s.get("caja_f", 6), 0) * s.get("caja_vel", 1.0)) + (1 if i >= s.get("caja_f", 6) else 0))
    PE.blit(f, cl, xk - pad, y, anchor="l")
    if q > 0:
        fn = _font(font, px)
        wq = sum(fn.getlength(ch) - 0.02 * px for ch in v["clave"][:q])
        x0, x1 = int(xk - px * .08), int(xk + wq + (px * .08 if q == n else 0))
        y0, y1 = int(y - px * .5), int(y + px * .52)
        cajac = PE.hex2bgr(s.get("caja", "#0b0b0d") if papel else s.get("caja_inv", "#f6f5f0"))
        reg = f[y0:y1, x0:x1]
        ci, _, _ = _txt(v["clave"], px, font, "#f6f5f0" if papel else "#0b0b0d", -0.02)
        tmp = np.full_like(f, cajac)
        PE.blit(tmp, ci, xk - pad, y, anchor="l")
        reg[:] = tmp[y0:y1, x0:x1]
    if s.get("etiqueta"):               # etiqueta fija a la izquierda (caja negra, texto blanco)
        e = s["etiqueta"]
        U = _U(W, H)
        im, w_, pd = _txt(e["t"], e.get("size", .062) * U, "Inter-Medium", "#f6f5f0", -0.055)
        ex, ey = e.get("x", .262) * W, y
        if not _nat(W, H):               # la etiqueta va encima de la palabra clave, alineada a su inicio
            ex, ey = xk + w_ / 2 + .008 * U, y - px * .5 - .06 * U
        cv2.rectangle(f, (int(ex - w_ / 2 - .008 * _UW(W, H)), int(ey - .04 * U)), (int(ex + w_ / 2 + .008 * _UW(W, H)), int(ey + .042 * U)), PE.hex2bgr("#0b0b0d"), -1)
        PE.blit(f, im, ex, ey)
    f = cv2.multiply(f, _viñeta(W, H, s.get("vineta", .55)), scale=1 / 255)
    return f

# ----------------------------------------------------------------------------- ESCENA: texto detrás de la persona
def _mate(R, s, i, dur):
    sp = {"src": s["matte"], "in": s.get("in", 0), "speed": s.get("speed", 1.0), "cam": s.get("cam_sujeto") or s.get("cam", {"s": [1, 1]}), "fit": s.get("fit", "cover"), "flip": s.get("flip")}
    m = R.plate(sp, i, dur)
    return m[..., 1]

def kt_detras(R, s, i, k):
    W, H = R.W, R.H
    dur = s["dur"]
    s.setdefault("cam", {"s": [1, 1]})
    # "cam_sujeto": cámara solo de la persona (la de "cam" la aplica además el motor a todo el cuadro, letras incluidas)
    pl = R.plate(dict(s, cam=s["cam_sujeto"]) if s.get("cam_sujeto") else s, i, dur)
    pl = PE.grade(pl, s.get("plate_look", "none"))
    m = _mate(R, s, i, dur)
    fondo = s.get("fondo", "bn")
    pb = pl
    if s.get("fondo_src"):               # el fondo es otra toma, con su propia cámara (paralaje entre fondo, texto y persona)
        pb = R.plate({"src": s["fondo_src"], "in": s.get("fondo_in", 0), "speed": s.get("fondo_speed", 1.0), "cam": s.get("cam_fondo", {"s": [1.12, 1.0]})}, i, dur)
        pb = PE.grade(pb, s.get("fondo_look", "none"))
    g = cv2.cvtColor(pb, cv2.COLOR_BGR2GRAY)
    if fondo == "trama":                 # blanco y negro con trama de puntos
        key = ("tr", W, H)
        if key not in _ic:
            yy, xx = np.mgrid[0:H, 0:W]
            _ic[key] = (((xx // 3 + yy // 3) % 2) * 60 + 195).astype(np.uint8)
        g2 = cv2.convertScaleAbs(g, alpha=1.25, beta=-10)
        bg = cv2.merge([cv2.multiply(g2, _ic[key], scale=1 / 255)] * 3)
    elif fondo == "bn":
        bg = cv2.merge([g] * 3)
    elif fondo == "color":
        bg = pb.copy()
    else:
        bg = np.full_like(pl, PE.hex2bgr(NEGRO))
    f = bg
    if s.get("caja"):                    # ventana: el fondo solo se ve dentro de la caja; claves [[cuadro,x0,y0,x1,y1],...]
        x0, y0, x1, y1 = _kf(s["caja"], i)
        f = np.full_like(pl, PE.hex2bgr(NEGRO))
        if i >= s["caja"][0][0]:
            xa, ya, xb, yb = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
            f[ya:yb, xa:xb] = bg[ya:yb, xa:xb]
            t = max(int(.004 * _U(W, H)), 2); L = int(.012 * H)
            for (cx, cy) in ((xa, ya), (xb, ya), (xa, yb), (xb, yb)):   # marcas de esquina
                cv2.rectangle(f, (cx - t, cy - t), (cx + t, cy + t), (245, 244, 240), -1)
    for tx in s.get("textos", []):       # palabras gigantes DETRÁS del sujeto
        a = i - tx.get("f", 0)
        if a < 0:
            continue
        sp = tx.get("font", "Inter-SemiBold")
        im, w_, pad = _txt(tx["t"], _cap_px(sp, tx.get("cap", .2) * _U(W, H)), sp, tx.get("color", BLANCO), tx.get("tracking", -0.065))
        if not _nat(W, H):               # la palabra gigante completa dentro del ancho (desde su x hasta el 96 %)
            im, w_, pad = _cabe((im, w_, pad), (.96 - tx.get("x", .04)) * W)
        if a < 2 and tx.get("mosaico", True):
            q = 22 if a == 0 else 10
            sm = cv2.resize(im, (max(im.shape[1] // q, 1), max(im.shape[0] // q, 1)), interpolation=cv2.INTER_AREA)
            sm[..., 3] = np.where(sm[..., 3] > 100, 255, 0)
            im = cv2.resize(sm, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST)
        dy = 0
        if tx.get("sube"):               # [fracción del alto, cuadros]: nace más abajo y sube (sale de detrás del sujeto)
            dy = tx["sube"][0] * H * (1 - _ease("out", (a + tx.get("sube_f", 0)) / tx["sube"][1]))
        if tx.get("halo"):
            _halo(f, im, tx.get("x", .04) * W - pad + im.shape[1] / 2, tx.get("y", .2) * H + dy, tx.get("cap", .2) * _U(W, H) * .22, tx["halo"])
        PE.blit(f, im, tx.get("x", .04) * W - pad, tx.get("y", .2) * H + dy, anchor="l")
    vis = PE.clamp((i - s.get("sujeto_f", 0) + 1) / 3) if i >= s.get("sujeto_f", 0) else 0
    if vis > 0:
        if s.get("borde"):               # contorno pixelado (bloques de 1/160 del ancho)
            q = max(int(W / 160 * s.get("borde_k", 1)), 2)          # borde_k .5 = contorno a la mitad
            sm = (cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_AREA) > 110).astype(np.uint8) * 255
            dil = cv2.dilate(sm, np.ones((3, 3), np.uint8), iterations=s.get("borde_px", 1))
            ring = cv2.resize(dil, (W, H), interpolation=cv2.INTER_NEAREST) > 0
            f[ring] = PE.hex2bgr(s["borde"])
        a3 = cv2.merge([m] * 3)
        suj = PE.grade(pl, s.get("sujeto_look", "none"))
        f = cv2.add(cv2.multiply(suj, a3, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255))
    return f

# ----------------------------------------------------------------------------- ESCENA: video dentro del texto
def kt_texto_video(R, s, i, k):
    W, H = R.W, R.H
    s.setdefault("cam", {"s": [1.0, 1.06]})
    pl = PE.grade(R.plate(s, i, s["dur"]), s.get("plate_look", "none"))
    sp = s.get("font", "Archivo-62-900")
    key = ("tv", s["t"], sp, W, H, s.get("ancho", .97), s.get("alto", .56))
    if key not in _ic:
        im, w_, pad = _txt(s["t"], 400, sp, "#ffffff", s.get("tracking", -0.02))
        a = im[..., 3]
        ys, xs = np.where(a > 20)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        alto = s.get("alto", .56) * H
        if not _nat(W, H):               # las letras se estiran a lo alto como mucho 2× su proporción de 16:9
            alto = min(alto, s.get("ancho", .97) * W * s.get("alto", .56) * 9 / (s.get("ancho", .97) * 16) * s.get("estira_v", 2.0))
        a = cv2.resize(a, (int(s.get("ancho", .97) * W), int(alto)), interpolation=cv2.INTER_AREA)
        if s.get("pixel", 10):           # borde pixelado de las letras (bloques)
            q = s.get("pixel", 10)
            a = cv2.resize(cv2.resize(a, (a.shape[1] // q, a.shape[0] // q), interpolation=cv2.INTER_AREA), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST)
            a = np.where(a > 110, 255, 0).astype(np.uint8)
        m = np.zeros((H, W), np.uint8)
        y0, x0 = (H - a.shape[0]) // 2, (W - a.shape[1]) // 2
        m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
        _ic[key] = m
    m = _ic[key]
    if i == 0:                           # 1 cuadro aplastado en una raya
        m = cv2.resize(cv2.resize(m, (W, max(H // 22, 2)), interpolation=cv2.INTER_AREA), (W, H))
        m2 = np.zeros_like(m); hh = H // 22
        m2[H // 2 - hh // 2:H // 2 - hh // 2 + hh] = cv2.resize(m, (W, hh), interpolation=cv2.INTER_AREA)
        m = cv2.blur(m2, (61, 1))
    elif i < 3:                          # 2 cuadros desenfocados
        m = cv2.GaussianBlur(m, (0, 0), [0, 9, 4][i])
    f = cv2.multiply(pl, cv2.merge([m] * 3), scale=1 / 255)
    bgc = np.full_like(f, PE.hex2bgr(NEGRO))
    f = cv2.add(f, cv2.multiply(bgc, cv2.merge([cv2.bitwise_not(m)] * 3), scale=1 / 255))
    if s.get("matte") and i >= 1:        # el sujeto sale por encima de las letras, con contorno
        mt = _mate(R, s, i, s["dur"])
        if s.get("borde"):
            q = max(W // 160, 2)
            sm = (cv2.resize(mt, (W // q, H // q), interpolation=cv2.INTER_AREA) > 110).astype(np.uint8) * 255
            ring = cv2.resize(cv2.dilate(sm, np.ones((3, 3), np.uint8)), (W, H), interpolation=cv2.INTER_NEAREST) > 0
            f[ring] = PE.hex2bgr(s["borde"])
        a3 = cv2.merge([mt] * 3)
        f = cv2.add(cv2.multiply(pl, a3, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255))
    return f

# ----------------------------------------------------------------------------- ESCENA: texto circular
def _rot_rgba(img, deg):
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1)
    c, s_ = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * s_ + w * c) + 2, int(h * c + w * s_) + 2
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR)

def _anillos(rings, S, H, font, color):
    key = ("an", str(rings), S, font, color)
    if key in _ic:
        return _ic[key]
    lay = np.zeros((S, S, 4), np.uint8)
    c = S / 2
    for r in rings:
        px = r.get("size", .1) * H
        rad = r["r"] * H
        sp = r.get("font", font)
        f = _font(sp, px)
        th = math.radians(r.get("ang", 90))       # ángulo del centro de la palabra (90 = abajo, sentido horario en pantalla)
        adv = [f.getlength(ch) + r.get("tracking", -0.05) * px for ch in r["t"]]
        tot = sum(adv)
        a = th + (tot / 2) / rad                  # se lee de izquierda a derecha: el ángulo decrece
        for ch, ad in zip(r["t"], adv):
            a -= (ad / 2) / rad
            if ch != " ":
                g, _, _ = _txt(ch, px, sp, r.get("color", color), 0)
                g = _rot_rgba(g, -(math.degrees(a) - 90))
                PE.blit(lay[..., :3], g, c + rad * math.cos(a), c + rad * math.sin(a))
                al = np.zeros((S, S, 3), np.uint8)
                PE.blit(al, cv2.merge([g[..., 3]] * 3 + [g[..., 3]]), c + rad * math.cos(a), c + rad * math.sin(a))
                lay[..., 3] = np.maximum(lay[..., 3], al[..., 0])
            a -= (ad / 2) / rad
    _ic[key] = lay
    return lay

def kt_circular(R, s, i, k):
    W, H = R.W, R.H
    rings = s["anillos"]
    rmax = max(r["r"] + r.get("size", .1) for r in rings)
    U = _U(W, H)                         # radios y letra de los anillos, en la unidad del formato
    S = int(2 * rmax * U) + 8
    lay = _anillos(rings, S, U, s.get("font", "Inter-Medium"), s.get("color", BLANCO))
    ang = s.get("ang0", 0) + s.get("vel", 1.0) * i            # grados por cuadro (positivo = horario en pantalla)
    sc = _kf(s["escala"], i)[0] if s.get("escala") else 1.0
    cx, cy = s.get("x", .5) * W, s.get("y", .5) * H
    A = np.vstack([cv2.getRotationMatrix2D((S / 2, S / 2), -ang, sc), [0, 0, 1]])
    A[0, 2] += W / 2 - S / 2
    A[1, 2] += H / 2 - S / 2
    q = PE.quad(W, H, W, H, 1.0, cx / W - .5, cy / H - .5, 0, s.get("rx", 28), s.get("ry", -22))
    P = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), q)
    L = cv2.warpPerspective(lay, P @ A, (W, H), flags=cv2.INTER_LINEAR)
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#151b21")), np.uint8)
    if s.get("icono", True):             # punto central: cuadro redondeado con brillo
        ic = np.zeros((H, W, 3), np.uint8)
        r_ = int(.028 * U)
        cv2.rectangle(ic, (int(cx - r_), int(cy - r_)), (int(cx + r_), int(cy + r_)), PE.hex2bgr(s.get("icono_color", "#ff7a1a")), max(r_ // 5, 2), cv2.LINE_AA)
        cv2.circle(ic, (int(cx), int(cy)), r_ // 3, (245, 244, 240), -1, cv2.LINE_AA)
        f = cv2.add(f, cv2.add(ic, cv2.GaussianBlur(ic, (0, 0), 9)))
    a = L[..., 3]
    blur = s.get("blur", 7)
    if blur:                             # desenfoque de profundidad: nítido en la franja de foco, borroso abajo y arriba
        Lb = cv2.GaussianBlur(L, (0, 0), blur)
        key = ("dof", W, H, s.get("foco", .45), s.get("foco_ancho", .22))
        if key not in _ic:
            yy = np.abs(np.linspace(0, 1, H, dtype=np.float32) - s.get("foco", .45))
            wv = np.clip((yy - s.get("foco_ancho", .22)) / .25, 0, 1)
            _ic[key] = np.repeat((wv * 255).astype(np.uint8)[:, None], W, 1)
        wm = cv2.merge([_ic[key]] * 4)
        L = cv2.add(cv2.multiply(Lb, wm, scale=1 / 255), cv2.multiply(L, cv2.bitwise_not(wm), scale=1 / 255))
        a = L[..., 3]
    a3 = cv2.merge([a] * 3)
    f = cv2.add(cv2.multiply(L[..., :3], a3, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255))
    return cv2.multiply(f, _viñeta(W, H, s.get("vineta", .45)), scale=1 / 255)

# ----------------------------------------------------------------------------- ESCENA: paneles de video
def _redondo(w, h, r):
    key = ("rd", w, h, r)
    if key not in _ic:
        m = np.zeros((h, w), np.uint8)
        cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
        for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
            cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        _ic[key] = cv2.merge([m] * 3)
    return _ic[key]

def kt_paneles(R, s, i, k):
    """paneles: [{"src","in","f": cuadro en que entra,"look","etq_izq","etq_der","ins":[[cuadro, segundo],...]}].
    El área útil es x 0.033–0.967, y 0.057–0.83; al entrar un panel los demás se angostan en 8 cuadros (out-expo)."""
    W, H = R.W, R.H
    if PE.fmt(W, H) == "v":
        return _paneles_v(R, s, i)
    f = np.full((H, W, 3), PE.hex2bgr(s.get("color", NEGRO)), np.uint8)
    mx, y0, y1 = s.get("margin", .033), s.get("y0", .057), s.get("y1", .83)
    gap = s.get("gap", .014) * W
    ps = s["paneles"]
    # anchura objetivo: n visibles reparten el ancho; el que entra viene de fuera por la derecha
    xs = []
    def layout(n):
        w = (W * (1 - 2 * mx) - gap * (n - 1)) / n
        return [(mx * W + j * (w + gap), w) for j in range(n)]
    nvis = sum(1 for p in ps if i >= p.get("f", 0))
    if nvis == 0:
        return f
    cur = layout(nvis)
    last_f = max(p.get("f", 0) for p in ps if i >= p.get("f", 0))
    t = _ease("out_expo", (i - last_f + 1) / s.get("entra", 8)) if nvis > 1 or s.get("desliza_primero") else 1.0
    prev = layout(nvis - 1) if nvis > 1 else [(W * 1.02, cur[0][1])]
    for j in range(nvis):
        p = ps[j]
        xa, wa = prev[j] if j < len(prev) else (W * 1.02, cur[j][1])
        xb, wb = cur[j]
        x, w = xa + (xb - xa) * t, wa + (wb - wa) * t
        xi, wi = int(round(x)), int(round(w))
        hi = int((y1 - y0) * H)
        if xi >= W or wi < 8:
            continue
        li = i - p.get("f", 0)
        tin = p.get("in", 0)
        base = 0
        for fr, sec in p.get("ins", []):         # cortes internos del panel
            if li >= fr:
                tin, base = sec, fr
        sp = {"src": p["src"], "in": tin, "speed": p.get("speed", 1.0), "cam": p.get("cam", {"s": [1.0, 1.04]}), "flip": p.get("flip")}
        img = R.plate(sp, li - base, max(s["dur"] - p.get("f", 0), 2), W=wi, H=hi)
        img = PE.grade(img, p.get("look", "none"))
        if p.get("bn"):
            img = cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), alpha=p.get("bn", .7))] * 3)
        rm = _redondo(wi, hi, int(s.get("radio", .012) * W))
        img = cv2.multiply(img, rm, scale=1 / 255)
        ya = int(y0 * H)
        xe = min(xi + wi, W)
        reg = f[ya:ya + hi, xi:xe]
        inv = cv2.bitwise_not(rm[:, :xe - xi])
        reg[:] = cv2.add(img[:, :xe - xi], cv2.multiply(reg, inv, scale=1 / 255))
        for key, anc in (("etq_izq", "l"), ("etq_der", "r")):   # etiquetas HUD en las esquinas superiores
            e = p.get(key)
            if not e:
                continue
            if isinstance(e, str):
                e = {"t": e}
            a = li - e.get("f", 0)
            if a < 0:
                continue
            txt = e["t"][:max(1, a // 2 + 1)] if e.get("teclea") else e["t"]
            im, w_, pad = _txt(txt, .028 * _U(W, H), "Inter-Regular", e.get("color", "#b9bcc2" if anc == "l" else "#e9e9e6"), -0.03)
            tx = xi + .022 * W - pad if anc == "l" else xi + wi - .022 * W - w_ - pad
            if 0 <= tx < W - 4:
                PE.blit(f, im, tx, ya + .058 * _U(W, H), .85, anchor="l")
    return f

def _paneles_v(R, s, i):
    """Vertical: los paneles se APILAN (cada uno a todo el ancho) y el que entra sube desde abajo; los demás se acortan.
    Área útil x 0.045–0.955, y "y0_v" 0.10 – "y1_v" 0.68 (debajo queda la fila de texto, dentro del área segura)."""
    W, H = R.W, R.H
    U = W
    f = np.full((H, W, 3), PE.hex2bgr(s.get("color", NEGRO)), np.uint8)
    mx, y0, y1 = s.get("margin_v", .045), s.get("y0_v", .10), s.get("y1_v", .68)
    gap = s.get("gap", .014) * U * 16 / 9.
    ps = s["paneles"]
    def layout(n):
        h = ((y1 - y0) * H - gap * (n - 1)) / n
        return [(y0 * H + j * (h + gap), h) for j in range(n)]
    nvis = sum(1 for p in ps if i >= p.get("f", 0))
    if nvis == 0:
        return f
    cur = layout(nvis)
    last_f = max(p.get("f", 0) for p in ps if i >= p.get("f", 0))
    t = _ease("out_expo", (i - last_f + 1) / s.get("entra", 8)) if nvis > 1 or s.get("desliza_primero") else 1.0
    prev = layout(nvis - 1) if nvis > 1 else [(H * 1.02, cur[0][1])]
    xi, wi = int(mx * W), int(W * (1 - 2 * mx))
    for j in range(nvis):
        p = ps[j]
        ya_, ha = prev[j] if j < len(prev) else (H * 1.02, cur[j][1])
        yb_, hb = cur[j]
        yi, hi = int(round(ya_ + (yb_ - ya_) * t)), int(round(ha + (hb - ha) * t))
        if yi >= H or hi < 8:
            continue
        li = i - p.get("f", 0)
        tin, base = p.get("in", 0), 0
        for fr, sec in p.get("ins", []):
            if li >= fr:
                tin, base = sec, fr
        sp = {"src": p["src"], "in": tin, "speed": p.get("speed", 1.0), "cam": p.get("cam", {"s": [1.0, 1.04]}), "flip": p.get("flip")}
        img = R.plate(sp, li - base, max(s["dur"] - p.get("f", 0), 2), W=wi, H=hi)
        img = PE.grade(img, p.get("look", "none"))
        if p.get("bn"):
            img = cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), alpha=p.get("bn", .7))] * 3)
        rm = _redondo(wi, hi, int(s.get("radio", .012) * U * 16 / 9.))
        img = cv2.multiply(img, rm, scale=1 / 255)
        ye = min(yi + hi, H)
        reg = f[yi:ye, xi:xi + wi]
        reg[:] = cv2.add(img[:ye - yi], cv2.multiply(reg, cv2.bitwise_not(rm[:ye - yi]), scale=1 / 255))
        for key, anc in (("etq_izq", "l"), ("etq_der", "r")):
            e = p.get(key)
            if not e:
                continue
            if isinstance(e, str):
                e = {"t": e}
            a = li - e.get("f", 0)
            if a < 0:
                continue
            txt = e["t"][:max(1, a // 2 + 1)] if e.get("teclea") else e["t"]
            im, w_, pad = _txt(txt, .032 * U, "Inter-Regular", e.get("color", "#b9bcc2" if anc == "l" else "#e9e9e6"), -0.03)
            tx = xi + .035 * U - pad if anc == "l" else xi + wi - .035 * U - w_ - pad
            if yi + .055 * U < H - 4:
                PE.blit(f, im, tx, yi + .055 * U, .85, anchor="l")
    return f

# ----------------------------------------------------------------------------- ESCENA: titular de noticia en perspectiva
def kt_titular(R, s, i, k):
    W, H = R.W, R.H
    cw, chh = int(s.get("card_w", .41) * _UW(W, H) * 1.6), int(s.get("card_h", .86) * _U(W, H) * 1.6)   # la tarjeta conserva su proporción
    key = ("tit", str(s.get("lineas")), s.get("kicker"), s.get("pie"), cw, chh, s.get("acento"))
    if key not in _ic:
        card = np.full((chh, cw, 3), PE.hex2bgr("#f4f3ef"), np.uint8)
        km, kw, _ = _txt(s.get("kicker", "N O T I C I A S"), chh * .017, "Archivo-100-700", "#111111", .25)
        PE.blit(card, km, cw / 2, chh * .062)
        sp = s.get("font", "Archivo-62-800")
        cap = chh * s.get("cap", .058)
        for j, ln in enumerate(s["lineas"]):
            y = chh * .135 + j * cap * 1.5
            if isinstance(ln, str):
                ln = [{"t": ln}]
            ims = [_txt(p["t"], _cap_px(sp, cap), sp, p.get("color", "#0b0b0d"), .01) for p in ln]
            tot = sum(im[1] for im in ims)
            if tot > cw * .88:           # la línea se encoge para caber en la tarjeta
                kk = cw * .88 / tot
                ims = [_txt(p["t"], _cap_px(sp, cap) * kk, sp, p.get("color", "#0b0b0d"), .01) for p in ln]
                tot = sum(im[1] for im in ims)
            x = cw / 2 - tot / 2
            for p, (im, w_, pad) in zip(ln, ims):
                if p.get("caja"):       # palabra resaltada: caja de color con letras claras
                    cv2.rectangle(card, (int(x - cap * .12), int(y - cap * .72)), (int(x + w_ + cap * .12), int(y + cap * .72)), PE.hex2bgr(p["caja"]), -1)
                PE.blit(card, im, x - pad, y, anchor="l")
                x += w_
        pm, pw, _ = _txt(s.get("pie", "E J E M P L O   |   V Í A :  A R C H I V O"), chh * .013, "Archivo-100-700", "#111111", .25)
        PE.blit(card, pm, cw / 2, chh * .135 + len(s["lineas"]) * cap * 1.5 - cap * .2)
        _ic[key] = card
    card = _ic[key].copy()
    yi = int(chh * s.get("img_y", .36))
    if s.get("src"):
        img = R.plate({"src": s["src"], "in": s.get("in", 0), "cam": {"s": [1.0, 1.05]}}, i, s["dur"], W=cw, H=chh - yi)
        img = PE.grade(img, s.get("plate_look", "none"))
        fade = np.linspace(0, 1, int(chh * .06), dtype=np.float32)[:, None, None]
        n = fade.shape[0]
        img[:n] = (img[:n] * fade + card[yi:yi + n] * (1 - fade)).astype(np.uint8)
        card[yi:] = img
    sc, x, y, rz, ry, rx = _kf(s["cam_k"], i, s.get("cam_ease", "out"))
    if PE.fmt(W, H) == "v":              # en vertical la tarjeta se ajusta por ancho: a escala 1 ya lo llena
        sc, y = sc * s.get("escala_v", .5), y * s.get("y_v", .3)
    q = PE.quad(cw, chh, W, H, sc, x, y, rz, rx, ry, "contain")
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [cw, 0], [cw, chh], [0, chh]]), q)
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#151b21")), np.uint8)
    wc = cv2.warpPerspective(card, M, (W, H), flags=cv2.INTER_LINEAR)
    wm = cv2.warpPerspective(np.full((chh, cw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    halo = cv2.resize(cv2.GaussianBlur(cv2.resize(wm, (W // 4, H // 4)), (0, 0), 10), (W, H))
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(halo, alpha=.16)] * 3))
    a3 = cv2.merge([wm] * 3)
    f = cv2.add(cv2.multiply(wc, a3, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a3), scale=1 / 255))
    if s.get("blur_borde", 3):           # la tarjeta sale de foco en los bordes del cuadro
        fb = cv2.GaussianBlur(f, (0, 0), s.get("blur_borde", 3))
        v = cv2.bitwise_not(_viñeta(W, H, 1.0))
        f = cv2.add(cv2.multiply(fb, v, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(v), scale=1 / 255))
    return cv2.multiply(f, _viñeta(W, H, s.get("vineta", .4)), scale=1 / 255)

SHOTS = {"kt_negro": kt_negro, "kt_resalte": kt_resalte, "kt_detras": kt_detras, "kt_texto_video": kt_texto_video,
         "kt_circular": kt_circular, "kt_paneles": kt_paneles, "kt_titular": kt_titular}
GFX = {"kt_fila": kt_fila, "kt_cifra": kt_cifra, "kt_bajo": kt_bajo, "kt_codigo": kt_codigo, "kt_descifra": kt_descifra, "kt_grafica": kt_grafica,
       "kt_iconos": kt_iconos, "kt_estela": kt_estela, "kt_barra": kt_barra, "kt_logo": kt_logo}
TRANS = {}
POST = {"kt_glitch": kt_glitch}
