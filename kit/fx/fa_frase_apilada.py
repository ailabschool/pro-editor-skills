"""fa_frase_apilada: «frase apilada con tipografías mezcladas» (referencia DS5JwJEjAAD).

Fondo liso, un bloque chico de 3 renglones escalonados que se arma palabra por palabra en seco (sin fundido),
cada palabra en una tipografía y tamaño distintos (serif tipo Garamond / sans negrita apretada). El bloque se
reemplaza por el siguiente en un corte. La última palabra cicla tipografías (~8 cuadros cada una a 30 fps).

Registra:
  SHOTS fa_frase    escena completa: fondo liso + bloque (un plano por bloque).
  GFX   fa_bloque   el mismo bloque como gráfico sobre cualquier plano (usa "over_finish": true).
Ayudas para build_edl.py (el plugin no depende de PE, se puede importar suelto):
  fa_layout(rows, ...)  acomodo automático apilado/escalonado -> lista de palabras con x, y, xh
  fa_tiempos(words, frames)  asigna el cuadro de entrada de cada palabra
Medidas en references/DS5JwJEjAAD/analisis.md.
"""
import os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

FDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")

# clave -> (archivo en kit/fonts, eje wght o None, tracking por defecto en em, inclinación sintética, mayúsculas)
FONTS = {
    # las dos voces del bloque
    "serif":     ("fa/EBGaramond-var.ttf", 560, -0.045, 0.0, False),   # Garamond: palabras «calladas»
    "sans":      ("fa/Arimo-var.ttf", 700, -0.065, 0.0, False),        # grotesca negrita apretada: palabras «fuertes»
    # ciclo de la última palabra (orden medido en el original)
    "mano":      ("CoveredByYourGrace.ttf", None, 0.0, 0.0, False),    # 2 plumón delgado
    "gorda":     ("fa/AbrilFatface-Regular.ttf", None, -0.01, 0.0, False),  # 3 didona gorda
    "brocha":    ("PermanentMarker-Regular.ttf", None, -0.02, 0.0, False),  # 4 brocha
    "fina":      ("Inter-var.ttf", 200, 0.04, 0.0, True),              # 5 mayúsculas finas
    "cooper":    ("fa/Chango-Regular.ttf", None, -0.02, 0.0, False),   # 6 redonda gorda tipo Cooper
    "mano2":     ("GochiHand-Regular.ttf", None, 0.0, 0.12, False),    # 7 manuscrita inclinada
    "estrecha":  ("fa/BarlowCondensed-Medium.ttf", None, 0.03, 0.0, True),  # 8 mayúsculas estrechas
    "italica":   ("InstrumentSerif-Italic.ttf", None, -0.01, 0.0, False),   # 9 cursiva fina
    # versión AI Lab School (solo Montserrat)
    "m_reg":     ("Montserrat-Regular.ttf", None, -0.02, 0.0, False),
    "m_med":     ("Montserrat-Medium.ttf", None, -0.02, 0.0, False),
    "m_semi":    ("Montserrat-SemiBold.ttf", None, -0.03, 0.0, False),
    "m_bold":    ("Montserrat-Bold.ttf", None, -0.04, 0.0, False),
    "m_xbold":   ("Montserrat-ExtraBold.ttf", None, -0.045, 0.0, False),
    "m_black":   ("Montserrat-Black.ttf", None, -0.05, 0.0, False),
    "m_semi_it": ("Montserrat-SemiBoldItalic.ttf", None, -0.03, 0.0, False),
    "m_xbold_it": ("Montserrat-ExtraBoldItalic.ttf", None, -0.045, 0.0, False),
    "m_black_it": ("Montserrat-BlackItalic.ttf", None, -0.05, 0.0, False),
    "m_reg_up":  ("Montserrat-Regular.ttf", None, 0.06, 0.0, True),
    "m_black_up": ("Montserrat-Black.ttf", None, -0.03, 0.0, True),
}
# ciclo medido en la última palabra (cuadros 181-252): 9 variantes, 7-9 cuadros cada una
CICLO = ["sans", "mano", "gorda", "brocha", "fina", "cooper", "mano2", "estrecha", "italica"]
CICLO_DUR = [9, 8, 9, 8, 8, 7, 9, 7, 7]
CICLO_AILAB = ["m_black", "m_reg_up", "m_semi_it", "m_black_up", "m_med", "m_black_it", "m_xbold", "m_reg", "m_black"]

_fc, _xr, _wc = {}, {}, {}

def _spec(key):
    if str(key).lower().endswith((".ttf", ".otf")):
        return (key, None, 0.0, 0.0, False)
    return FONTS.get(key, FONTS["sans"])

def _font(key, px):
    k = (key, px)
    if k not in _fc:
        fn, wt = _spec(key)[:2]
        f = ImageFont.truetype(fn if os.path.isabs(fn) else os.path.join(FDIR, fn), px)
        if wt is not None:
            try:
                ax = f.get_variation_axes()
                f.set_variation_by_axes([wt] if len(ax) == 1 else [32 if px >= 32 else 14, wt])
            except Exception:
                pass
        _fc[k] = f
    return _fc[k]

def _xratio(key):
    """alto de x / px de la fuente: el tamaño se da por alto de x, que es lo que se mide en el reel."""
    if key not in _xr:
        f = _font(key, 200)
        bb = f.getbbox("X" if _spec(key)[4] else "x")
        _xr[key] = max((bb[3] - bb[1]) / 200.0, 0.2)
    return _xr[key]

def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def word_mask(text, key, xh_px, tracking=None):
    """Máscara uint8 de la palabra + caja de tinta. Devuelve (a, x0, y0, x1, y1, base):
    x0..x1 / y0..y1 = tinta dentro de la imagen, base = fila de la línea base."""
    ck = (text, key, round(float(xh_px), 2), tracking)
    if ck in _wc:
        return _wc[ck]
    fn, wt, tr0, slant, upper = _spec(key)
    t = text.upper() if upper else text
    px = max(6, int(round(xh_px / _xratio(key))))
    f = _font(key, px)
    tr = (tr0 if tracking is None else tracking) * px
    xs, x = [], 0.0
    for ch in t:
        xs.append(x)
        x += f.getlength(ch) + tr
    asc, desc = f.getmetrics()
    pad = int(px * 0.35 + slant * asc) + 6
    im = Image.new("L", (int(x - tr) + 2 * pad + 4, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(t, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im, np.uint8)
    base = pad + asc
    if slant:
        M = np.float32([[1, -slant, slant * base], [0, 1, 0]])
        a = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
    cols = np.nonzero(a.max(0) > 48)[0]
    rows = np.nonzero(a.max(1) > 48)[0]
    if len(cols) == 0:
        res = (a, 0, 0, 1, 1, base)
    else:
        res = (a, int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1, base)
    _wc[ck] = res
    return res

def word_w(text, key, xh_px, tracking=None):
    a, x0, y0, x1, y1, b = word_mask(text, key, xh_px, tracking)
    return x1 - x0

def _put(dst, a, x, y, col, op=1.0):
    """Compone la máscara a (uint8) en dst con su esquina en (x, y)."""
    h, w = a.shape[:2]
    H, W = dst.shape[:2]
    x, y = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    m = a[Y0 - y:Y1 - y, X0 - x:X1 - x]
    if op < 1.0:
        m = cv2.convertScaleAbs(m, alpha=op)
    m3 = cv2.merge([m, m, m])
    roi = dst[Y0:Y1, X0:X1]
    fg = np.empty_like(roi)
    fg[:] = col
    # roi*(255-m)/255 + col*m/255, todo en uint8
    dst[Y0:Y1, X0:X1] = cv2.add(cv2.multiply(roi, 255 - m3, scale=1 / 255.0), cv2.multiply(fg, m3, scale=1 / 255.0))

def _variant(wd, lf):
    """Variante del ciclo activa en el cuadro local lf (o None si la palabra no cicla)."""
    cy = wd.get("cycle")
    if not cy:
        return None
    if cy is True:
        cy = CICLO
    t = lf - int(wd.get("f", 0))
    durs = wd.get("cycle_frames", CICLO_DUR)
    if isinstance(durs, (int, float)):
        durs = [int(durs)] * len(cy)
    durs = list(durs) + [durs[-1]] * (len(cy) - len(durs))
    total = sum(durs[:len(cy)])
    if t >= total:
        if wd.get("loop"):
            t %= total
        else:
            return cy[-1], len(cy) - 1          # se queda en la última
    acc = 0
    for n, (v, dn) in enumerate(zip(cy, durs)):
        acc += dn
        if t < acc:
            return v, n
    return cy[-1], len(cy) - 1

def _lienzo(W, H, p):
    """Lienzo de las medidas: (ancho, alto, x0, y0) en px. Las x/y/xh del bloque están medidas sobre un cuadro
    9:16; en 16:9 o 1:1 se dibuja sobre un lienzo 9:16 virtual centrado (ancho = lado corto, ×1.25 en horizontal
    para que el bloque no se pierda en el cuadro ancho), así el bloque conserva su forma y su tamaño de lectura.
    "lienzo": "cuadro" en el plano = x/y/xh son fracciones del cuadro real (comportamiento sin adaptar)."""
    if abs(W * 16 - H * 9) <= 2 or p.get("lienzo") == "cuadro":
        return W, H, 0, 0
    wv = float(p.get("lienzo_w", min(W, H) * (1.25 if W > H * 1.2 else 1.0)))
    hv = wv * 16.0 / 9.0
    return wv, hv, (W - wv) / 2.0, (H - hv) / 2.0

def draw_block(frame, p, lf):
    """Dibuja el bloque en frame (BGR uint8) en el cuadro local lf.
    Palabra: {"w", "font", "f" (cuadro de entrada), "x" (borde izq. de la tinta, 0-1), "y" (línea base, 0-1),
    "xh" (alto de x, fracción del alto), "color", "tracking", "out" (cuadro de salida)}.
    Con "cycle": [fuentes] la palabra cambia de tipografía: cada variante se ajusta a "fit_w" (ancho de tinta,
    fracción del ancho), centrada en "cx" y con el tope de su x (o de su mayúscula) en "top". La 1.ª variante puede llevar
    su propio "xh" y usar x/y normales con "first_big": true (como en el original). Una variante puede ser un dict
    {"font", "s" (multiplica fit_w), "dy" (baja/sube el tope), "color", "tracking"}. Sin ciclo, "top" (en vez de
    "y") ancla la palabra por el tope de su tinta."""
    Hr, Wr = frame.shape[:2]
    W, H, xo, yo = _lienzo(Wr, Hr, p)
    col0 = p.get("color", "#f7f0d8")
    sc = float(p.get("scale", 1.0))
    ox, oy = p.get("cx", 0.5), p.get("cy", 0.5)       # el escalado se hace alrededor de este punto
    def X(v): return (ox + (v - ox) * sc) * W + xo
    def Y(v):
        y = (oy + (v - oy) * sc) * H + yo
        return y if not yo else min(max(y, 0.07 * Hr), 0.94 * Hr)   # fuera de 9:16 nada se sale por arriba/abajo
    for wd in p.get("words", []):
        f0 = int(wd.get("f", 0))
        if lf < f0 or ("out" in wd and lf >= wd["out"]):
            continue
        col = _hex(wd.get("color", col0))
        key = wd.get("font", p.get("font", "sans"))
        xh = wd.get("xh", 0.025) * sc * H
        var = _variant(wd, lf)
        if var is not None:
            v, n = var
            vd = v if isinstance(v, dict) else {"font": v}
            key = vd.get("font", key)
            if "color" in vd:
                col = _hex(vd["color"])
            elif wd.get("cycle_colors"):
                col = _hex(wd["cycle_colors"][n % len(wd["cycle_colors"])])
            if not (n == 0 and wd.get("first_big")) and "fit_w" in wd:
                # ajusta al ancho: mide a un tamaño de prueba y reescala el alto de x
                fw = wd["fit_w"] * vd.get("s", 1.0) * sc * W
                w0 = word_w(wd["w"], key, 100.0, vd.get("tracking"))
                xh = 100.0 * fw / max(w0, 1)
                xh = min(xh, wd.get("max_xh", 0.06) * sc * H)
                a, x0, y0, x1, y1, base = word_mask(wd["w"], key, xh, vd.get("tracking"))
                cx = X(wd.get("cx", wd.get("x", 0.5)))
                top = Y(wd.get("top", wd.get("y", 0.5)) + vd.get("dy", 0.0))
                # ancla por el tope de la x (o de la mayúscula): acentos y ascendentes salen hacia arriba
                _put(frame, a, cx - (x0 + x1) / 2.0, top + xh - base, col)
                continue
        a, x0, y0, x1, y1, base = word_mask(wd["w"], key, xh, wd.get("tracking"))
        if "top" in wd and "y" not in wd:        # anclada por el tope de la tinta (comillas, signos)
            _put(frame, a, X(wd.get("x", 0.5)) - x0, Y(wd["top"]) - y0, col)
        else:
            _put(frame, a, X(wd.get("x", 0.5)) - x0, Y(wd.get("y", 0.5)) - base, col)
    return frame

def fa_frase(R, s, i, k):
    """Escena: fondo liso + bloque. Claves del plano: bg, color, words, scale, cx, cy, soft (sigma en px a 1280 de alto)."""
    f = np.empty((R.H, R.W, 3), np.uint8)
    f[:] = _hex(s.get("bg", "#000000"))
    draw_block(f, s, i)
    sg = float(s.get("soft", 0.0)) * _lienzo(R.W, R.H, s)[1] / 1280.0
    if sg > 0.05:
        f = cv2.GaussianBlur(f, (0, 0), sg)
    return f

def fa_bloque(frame, g, lf, W, H, seed, R):
    draw_block(frame, g, lf)

# ----------------------------------------------------------------------------- ayudas para build_edl.py
def fa_layout(rows, cx=0.5, cy=0.495, W=1080, H=1920, gap_y=0.009, gap_x=0.45, scale=1.0, max_w=0.86):
    """Acomodo automático con las reglas medidas:
      rows = [{"dx": sangría (fracción del ancho, respecto al borde izq. del bloque), "right": True para pegar el
               renglón al borde derecho del bloque, "words": [{"w", "font", "xh", "gap" (múltiplo del alto de x)}]}]
      - renglones apretados: el tope de la x del renglón siguiente queda gap_y (0.009 del alto) bajo la línea base
        del anterior, así que ascendentes y descendentes se tocan;
      - separación entre palabras del mismo renglón: gap_x × alto de x (0.35-0.7 medido);
      - el bloque se centra en (cx, cy); si pasa de max_w del ancho se encoge completo.
    Devuelve la lista plana de palabras con x, y, xh (sin "f": usa fa_tiempos)."""
    out, y, lines = [], 0.0, []
    for r in rows:
        ws = []
        xh_row = max(w["xh"] for w in r["words"]) * scale
        y = (y + gap_y * scale + xh_row) if lines else xh_row
        x = 0.0
        for n, wd in enumerate(r["words"]):
            w = dict(wd)
            w["xh"] = wd["xh"] * scale
            ww = word_w(w["w"], w.get("font", "sans"), w["xh"] * H, w.get("tracking")) / float(W)
            if n:
                x += wd.get("gap", gap_x) * w["xh"] * H / float(W)
            w["x"], w["y"], w["_w"] = x, y, ww
            x += ww
            ws.append(w)
        lines.append((r, ws, x))
    bw = max([(r.get("dx", 0.0) * scale + wtot) for r, ws, wtot in lines if not r.get("right")] + [wtot for r, ws, wtot in lines])
    if bw > max_w:                      # no cabe: encoge todo el bloque (nunca se corta una palabra)
        return fa_layout(rows, cx, cy, W, H, gap_y, gap_x, scale * max_w / bw * 0.995, max_w)
    y0 = lines[0][1][0]["y"] - lines[0][1][0]["xh"] * 1.45      # tope aproximado (ascendentes)
    bh = y + 0.3 * lines[-1][1][0]["xh"] - y0
    for r, ws, wtot in lines:
        dx = (bw - wtot) if r.get("right") else r.get("dx", 0.0) * scale
        for w in ws:
            w["x"] = round(cx - bw / 2 + dx + w["x"], 5)
            w["y"] = round(cy - bh / 2 + (w["y"] - y0), 5)
            w["xh"] = round(w["xh"], 5)
            w.pop("_w", None); w.pop("gap", None)
            out.append(w)
    return out

def fa_tiempos(words, frames):
    """Pone "f" (cuadro de entrada, relativo al plano) a cada palabra, en orden."""
    assert len(frames) >= len(words), (len(frames), len(words))
    for w, f in zip(words, frames):
        w["f"] = int(f)
    return words

SHOTS = {"fa_frase": fa_frase}
GFX = {"fa_bloque": fa_bloque}
TRANS = {}
POST = {}
