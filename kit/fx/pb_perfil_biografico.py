"""pb_perfil_biografico — video-ensayo biográfico de cortes rápidos (referencia medida: De9yb6rMm2s, 16:9, 24 fps).

SHOTS (plano {"scene": "..."}):
  pb_columnas   gancho: dos columnas de tarjetas-foto envejecidas que suben desde abajo, una nueva cada ~5 cuadros
  pb_mosaico    retícula de clips que se destapa loseta por loseta sobre blanco
  pb_marco_luz  foto o video al 60 % sobre blanco con haz de luz (dos cuñas grises con grano); ráfaga previa de fotos chicas con esquinas
  pb_textura    fotocopia / ruido en blanco y negro del material, alternada con cuadros oscuros de solo subtítulo
  pb_palabra    palabra negra gastada sobre blanco con figura recortada que se encoge y se aleja
  pb_billete    acercamientos a un billete ficticio generado por código, un encuadre nuevo cada 2 cuadros
  pb_carta      carta de juego propia girada sobre madera roja con título rojo condensado
  pb_collage    personas recortadas en blanco y negro sobre verde con círculo y mano de sombra; cambian por corte
  pb_logo       logo de rombos de luz: fase gigante con barrido de luz, corte a tamaño chico, respiración y fundido
GFX:
  pb_sub          subtítulo de 1–3 palabras al centro (sans negrita + cursiva serif con _guiones_), halo, estilos grande / negro
  pb_titulo_rojo  palabra roja condensada gigante sobre el plano
POST:
  pb_tinte      virados por plano: negativo_cian, rojo, verde, verde_claro, bar (cálido oscuro)
  pb_tv         pantalla de tubo cian con franjas verticales
  pb_limpia     empareja tomas: menos nitidez, azules más callados y marcas desenfocadas
"""
import os, math
import numpy as np, cv2
PE = globals().get("PE")

# ----------------------------------------------------------------------------- utilidades
_C = {}
def _rng(seed):
    return np.random.default_rng(int(seed) & 0x7fffffff)

def _ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3

def _fv(W, H, h, v):
    """Valor por defecto según el formato: h en horizontal (lo medido en 16:9), v en vertical."""
    return v if PE.fmt(W, H) == "v" else h

def _path(R, src):
    src = PE.media(src)
    return src if os.path.isabs(src) else os.path.join(R.base, src)

def _fuente(R, src, t=0.0):
    """Cuadro BGR de imagen o video (segundo t)."""
    return R.source(src).frame(t)

def _cover(img, w, h, zoom=1.0, cx=.5, cy=.5):
    """Recorta y escala para llenar w x h. cx, cy = centro del recorte en la fuente (0-1)."""
    w, h = int(w), int(h)
    sh, sw = img.shape[:2]
    k = max(w / sw, h / sh) * zoom
    cw, ch = min(sw, w / k), min(sh, h / k)
    x0 = min(max(cx * sw - cw / 2, 0), sw - cw); y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
    crop = img[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)

def _ruido(H, W, n=0, sigma=40, escala=1):
    """Grano uint8 centrado en 128 (se guarda en caché; n elige la variante)."""
    key = ("ruido", H, W, n % 6, sigma, escala)
    if key not in _C:
        r = _rng(977 + n % 6 * 31 + sigma)
        g = r.normal(128, sigma, (max(H // escala, 1), max(W // escala, 1))).clip(0, 255).astype(np.uint8)
        if escala > 1:
            g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
        _C[key] = g
    return _C[key]

def _grano(img, n, amp=.06, sigma=40):
    """Suma grano (amp = fracción) sin pasar por float."""
    g = _ruido(img.shape[0], img.shape[1], n, sigma)
    g3 = cv2.merge([g, g, g]) if img.ndim == 3 else g
    return cv2.addWeighted(img, 1.0, g3, amp, -128 * amp)

def _pegar(dst, bgr, a, x0, y0):
    """Compone bgr (uint8) con máscara a (uint8) en dst, esquina (x0, y0), recortando a los bordes."""
    H, W = dst.shape[:2]; h, w = a.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    xa, ya = max(0, x0), max(0, y0)
    if x1 <= xa or y1 <= ya:
        return
    roi = dst[ya:y1, xa:x1]
    aa = a[sy:sy + y1 - ya, sx:sx + x1 - xa]
    bb = bgr[sy:sy + y1 - ya, sx:sx + x1 - xa]
    a3 = cv2.merge([aa, aa, aa])
    roi[:] = cv2.add(cv2.multiply(bb, a3, scale=1 / 255.0), cv2.multiply(roi, cv2.bitwise_not(a3), scale=1 / 255.0))

def _hex(h):
    return PE.hex2bgr(h)

SANS = "Inter-Bold"
def _serif():
    return os.path.join(PE.FONTS, "InstrumentSerif-Italic.ttf")
def _anton():
    p = os.path.join(PE.FONTS, "ce", "Anton-Regular.ttf")
    return p if os.path.exists(p) else "Black"

def _alpha_texto(text, px, weight, tracking):
    """Máscara alfa uint8 del texto (sin color)."""
    return PE.text_rgba(text, int(px), weight=weight, color="#ffffff", tracking=tracking)[..., 3]

def _gastar(a, seed, fuerza=.5):
    """Borde irregular + motas (tinta gastada). fuerza 0-1."""
    if fuerza <= 0:
        return a
    h, w = a.shape
    n = _rng(seed).integers(0, 256, (h // 2 + 1, w // 2 + 1), dtype=np.uint8)
    n = cv2.GaussianBlur(cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.0)
    b = cv2.GaussianBlur(a, (0, 0), max(1.0, h * .012))
    m = cv2.addWeighted(b, 1.0, n, .55 * fuerza, -128 * .55 * fuerza)
    m = cv2.threshold(m, 118, 255, cv2.THRESH_BINARY)[1]
    m = cv2.GaussianBlur(m, (0, 0), .8)
    if fuerza > .7:                         # motas blancas dentro de la letra
        mot = _rng(seed + 5).random((h // 3 + 1, w // 3 + 1)) > (1 - .004 * fuerza)
        mot = cv2.dilate(mot.astype(np.uint8) * 255, np.ones((2, 2), np.uint8))
        mot = cv2.GaussianBlur(cv2.resize(mot, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.2)
        m = cv2.subtract(m, cv2.multiply(mot, 3))
    return m

# ----------------------------------------------------------------------------- subtítulo
def _linea_sub(text, px, tracking, seed, gastado, sans=None):
    """Compone una línea con tramos _cursiva serif_ y sans negrita. Devuelve alfa uint8 y alfa de la parte serif."""
    key = ("sub", text, int(px), tracking, gastado, sans)
    if key in _C:
        return _C[key]
    partes, serif = [], False
    for trozo in text.split("_"):
        if trozo:
            partes.append((trozo, serif))
        serif = not serif
    capas = []
    for trozo, es_serif in partes:
        if es_serif:
            a = _alpha_texto(trozo, px * 1.06, _serif(), 0.0)
        else:
            a = _alpha_texto(trozo, px, sans or SANS, tracking)
        capas.append((a, es_serif))
    h = max(a.shape[0] for a, _ in capas); w = sum(a.shape[1] for a, _ in capas)
    out = np.zeros((h, w), np.uint8); ser = np.zeros((h, w), np.uint8)
    x = 0
    for a, es_serif in capas:
        ah, aw = a.shape
        y = (h - ah) // 2
        out[y:y + ah, x:x + aw] = np.maximum(out[y:y + ah, x:x + aw], a)
        if es_serif:
            ser[y:y + ah, x:x + aw] = a
        x += aw - int(px * .06) - 8         # los bloques traen margen (4 px por lado y 4 de cola); se enciman un poco
    out, ser = out[:, :x + int(px * .06) + 8], ser[:, :x + int(px * .06) + 8]
    out = _gastar(out, seed, gastado)
    _C[key] = (out, ser)
    return _C[key]

def _dibuja_sub(frame, text, cx, cy, px, color="#ffffff", halo=1.0, tracking=-.055, seed=1, gastado=.35, opacidad=1.0, sans=None):
    a, ser = _linea_sub(text, px, tracking, seed, gastado, sans)
    h, w = a.shape
    H, W = frame.shape[:2]
    col = _hex(color)
    if halo > 0:
        key = ("halo", text, int(px), tracking, gastado, sans)
        if key not in _C:
            pad = int(px * 2.6)
            big = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            ch = cv2.resize(big, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
            g1 = cv2.GaussianBlur(ch, (0, 0), max(px * .16 * .25, .6))       # halo corto
            g2 = cv2.GaussianBlur(ch, (0, 0), max(px * 1.05 * .25, 1.0))     # luz ancha (se ve sobre negro)
            g = cv2.addWeighted(g1, .62, g2, 1.35, 0)
            _C[key] = (cv2.resize(g, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR), pad)
        g, pad = _C[key]
        gg = cv2.convertScaleAbs(g, alpha=halo * opacidad)
        luz = np.empty(gg.shape + (3,), np.uint8); luz[:] = col
        x0, y0 = int(round(cx - w / 2 - pad)), int(round(cy - h / 2 - pad))
        sx, sy = max(0, -x0), max(0, -y0); x1, y1 = min(W, x0 + gg.shape[1]), min(H, y0 + gg.shape[0])
        xa, ya = max(0, x0), max(0, y0)
        if x1 > xa and y1 > ya:
            roi = frame[ya:y1, xa:x1]
            ga = gg[sy:sy + y1 - ya, sx:sx + x1 - xa]
            add = cv2.multiply(luz[sy:sy + y1 - ya, sx:sx + x1 - xa], cv2.merge([ga, ga, ga]), scale=1 / 255.0)
            # pantalla (screen): no quema los blancos
            roi[:] = cv2.subtract(cv2.add(roi, add), cv2.multiply(roi, add, scale=1 / 255.0))
    bgr = np.empty((h, w, 3), np.uint8); bgr[:] = col
    if ser.any() and color.lower() in ("#ffffff", "#fff"):      # la cursiva serif va un poco más tenue (medido ~#d8d4d0)
        s3 = cv2.merge([ser, ser, ser])
        bgr = cv2.subtract(bgr, cv2.multiply(s3, .16))
    aa = a if opacidad >= 1 else cv2.convertScaleAbs(a, alpha=opacidad)
    _pegar(frame, bgr, aa, cx - w / 2, cy - h / 2)

def _cabe(text, px, tracking, seed, gastado, sans, maxw):
    """Tamaño (px) con el que la línea cabe en maxw; si ya cabe, el mismo."""
    w = _linea_sub(text, px, tracking, seed, gastado, sans)[0].shape[1]
    return px if w <= maxw else px * maxw / w * .995

def pb_sub(frame, g, lf, W, H, seed, R):
    """Subtítulo que cambia con la voz. g["caps"]: [{"f": cuadro, "t": "texto", "estilo": "normal|grande|negro", "y": 0.47}].
    Cada entrada dura hasta la siguiente ("t": "" limpia). _texto_ entre guiones bajos = cursiva serif.
    Medido (16:9): em 0.079 del alto (altura de ascendente 0.0575), centro (0.50, 0.471), Inter Bold con tracking -0.055,
    corte seco, 1-3 palabras, 2.2-2.6 cambios por segundo, halo blanco. En diálogo baja a y 0.65. En 9:16 usa size 0.036."""
    caps = g.get("caps", [])
    cur = None
    for c in caps:
        if c["f"] <= lf:
            cur = c
        else:
            break
    if not cur or not cur.get("t"):
        return
    est = cur.get("estilo", g.get("estilo", "normal"))
    size = cur.get("size", g.get("size", _fv(W, H, .079, .036))) * H
    c_ = PE.corto(W, H)                     # un EDL de otro formato no deja la letra enana ni gigante
    size = min(max(size, .055 * c_), .085 * c_)
    y = cur.get("y", g.get("y", .471)) * H
    x = cur.get("x", g.get("x", .5)) * W
    halo = cur.get("halo", g.get("halo", 1.0))
    color = cur.get("color", g.get("color", "#ffffff"))
    gast = g.get("gastado", .35)
    sans = g.get("fuente")
    trk = g.get("tracking", -.055)
    if est == "grande":                     # palabra clave: 2.35x, tracking más cerrado, halo fuerte
        size *= cur.get("k", 2.35); halo *= 1.25
        size = _cabe(cur["t"], size, trk - .015, seed + len(cur["t"]), gast, sans, .92 * W)
        _dibuja_sub(frame, cur["t"], x, y, size, cur.get("color", g.get("color_grande", color)), halo, trk - .015, seed + len(cur["t"]), gast, 1.0, sans)
        return
    size = _cabe(cur["t"], size, trk, seed, gast, sans, .92 * W)
    if est == "negro":                      # sobre fondos claros: negro, sin halo
        _dibuja_sub(frame, cur["t"], x, y, size, cur.get("color", "#0a0a0a"), 0.0, trk, seed, gast, 1.0, sans)
        return
    _dibuja_sub(frame, cur["t"], x, y, size, color, halo, trk, seed, gast, 1.0, sans)

def pb_titulo_rojo(frame, g, lf, W, H, seed, R):
    """Palabra roja condensada gigante (Anton, OFL). Medido: ancho 0.84 del cuadro, alto de letra 0.50 del alto, rojo #f0121a,
    sombra negra suave, entra por corte y crece 1.00 -> 1.03 mientras dura. "plano": true = color parejo, sin sombra."""
    txt = g.get("text", "IDEA")
    ancho = g.get("w", _fv(W, H, .86, .92)) * W
    alto = g.get("alto", _fv(W, H, .60, .20)) * H
    key = ("tit", txt, int(ancho), int(alto), int(H))
    if key not in _C:
        a = _alpha_texto(txt, int(H * .5), _anton(), g.get("tracking", -.01))
        ys, xs = np.where(a > 40)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        nat = a.shape[0] * ancho / a.shape[1]              # alto sin deformar; el estirado queda entre 0.9x y 1.7x
        a = cv2.resize(a, (int(ancho), int(min(max(alto, .9 * nat), 1.7 * nat))), interpolation=cv2.INTER_AREA)
        _C[key] = a
    a = _C[key]
    n = max(g.get("dur", 24) - 1, 1)
    k = 1 + g.get("crece", .03) * min(lf / n, 1)
    if k != 1:
        a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    h, w = a.shape
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    if g.get("plano"):                                     # rojo parejo, sin sombra ni degradado (como en el reel)
        col = np.empty((h, w, 3), np.uint8); col[:] = _hex(g.get("color", "#f0121a"))
        _pegar(frame, col, a, cx - w / 2, cy - h / 2)
        return
    pad = int(H * .05)
    sh = cv2.GaussianBlur(cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0), (0, 0), H * .012)
    _pegar(frame, np.zeros(sh.shape + (3,), np.uint8), cv2.convertScaleAbs(sh, alpha=.8), cx - w / 2 - pad + H * .006, cy - h / 2 - pad + H * .01)
    col = np.empty((h, w, 3), np.uint8); col[:] = _hex(g.get("color", "#f0121a"))
    # degradado leve: más oscuro abajo
    ramp = np.linspace(255, 205, h).astype(np.uint8)[:, None]
    col = cv2.multiply(col, cv2.merge([np.repeat(ramp, w, 1)] * 3), scale=1 / 255.0)
    _pegar(frame, col, a, cx - w / 2, cy - h / 2)

# ----------------------------------------------------------------------------- virados
TINTES = {
    # paradas medidas sobre la luminancia del plano (hex RGB)
    "rojo":         {"stops": [[0, "#000000"], [.30, "#310000"], [.62, "#8f0003"], [.86, "#e2141a"], [1, "#ff8a7a"]], "gamma": 1.15},
    "verde":        {"stops": [[0, "#000a00"], [.30, "#06420f"], [.62, "#1f9a3a"], [.86, "#8fd69a"], [1, "#eafbe6"]], "gamma": 1.1},
    "verde_claro":  {"stops": [[0, "#12a03a"], [.40, "#66dc82"], [.72, "#befdcd"], [1, "#fcfffa"]], "gamma": .8},
    "negativo_cian": {"stops": [[0, "#021d03"], [.22, "#0b6f7a"], [.50, "#35c8d2"], [.78, "#c9f4f2"], [1, "#ffffff"]], "gamma": .9},
    "bar":          {"stops": [[0, "#050102"], [.35, "#3a0f0c"], [.70, "#a8705a"], [1, "#f4e2cf"]], "mix": .82, "gamma": 1.25},
    "azul_noche":   {"stops": [[0, "#03040a"], [.40, "#1b2740"], [.75, "#8fa6c4"], [1, "#f2f6ff"]], "gamma": 1.2},
}
def pb_tinte(frame, p, i, s, R):
    """Virado del plano. p["modo"]: rojo | verde | verde_claro | negativo_cian | bar | azul_noche. "contraste" opcional."""
    modo = p.get("modo", "rojo")
    f = frame
    if modo == "negativo_cian":
        f = cv2.bitwise_not(f)
    c = p.get("contraste", 1.25 if modo != "bar" else 1.0)
    if c != 1:
        f = cv2.convertScaleAbs(f, alpha=c, beta=128 * (1 - c))
    return PE.grade(f, TINTES[modo])

_LIMPIA = {}
def pb_limpia(frame, p, i, s, R):
    """Empareja una toma con las demás antes del revelado. suave 0-1: baja la nitidez dura de cámara (parece HDR) · azul 0-1: cuánta
    saturación se le quita solo a los azules · tapa [[cuadro, x, y, rx, ry], ...]: desenfoca una marca y la sigue (fracción del cuadro)."""
    f, (H, W) = frame, frame.shape[:2]
    q = p.get("suave", 0)
    if q > 0:
        f = cv2.addWeighted(f, 1 - q, cv2.GaussianBlur(f, (0, 0), min(W, H) * p.get("radio", .0022)), q, 0)
    az = p.get("azul", 0)
    if az > 0:
        b, g_, r = cv2.split(f)
        d = cv2.subtract(b, cv2.max(g_, r))                       # cuánto manda el azul en cada punto
        m = cv2.convertScaleAbs(d, alpha=min(255 * az / 40.0, 255))
        m = cv2.min(m, int(255 * az))
        gris = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        m3, g3 = cv2.merge([m, m, m]), cv2.merge([gris, gris, gris])
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(m3), scale=1 / 255.0), cv2.multiply(g3, m3, scale=1 / 255.0))
    tp = p.get("tapa")
    if tp:
        k = [np.interp(i, [t[0] for t in tp], [t[j] for t in tp]) for j in (1, 2, 3, 4)]
        x0, x1 = int(max((k[0] - 1.6 * k[2]) * W, 0)), int(min((k[0] + 1.6 * k[2]) * W, W))
        y0, y1 = int(max((k[1] - 1.6 * k[3]) * H, 0)), int(min((k[1] + 1.6 * k[3]) * H, H))
        if x1 - x0 > 4 and y1 - y0 > 4:
            f = f.copy(); roi = f[y0:y1, x0:x1]
            mt = np.zeros(roi.shape[:2], np.uint8)
            cv2.ellipse(mt, (int(k[0] * W) - x0, int(k[1] * H) - y0), (int(k[2] * W), int(k[3] * H)), 0, 0, 360, 255, -1)
            mt = cv2.GaussianBlur(mt, (0, 0), max(k[3] * H * .25, 1)).astype(np.float32)[..., None] / 255
            bl = cv2.GaussianBlur(roi, (0, 0), max(k[3] * H * .55, 1))
            f[y0:y1, x0:x1] = (roi * (1 - mt) + bl * mt).astype(np.uint8)
    return f

def pb_tv(frame, p, i, s, R):
    """Pantalla de tubo refotografiada: baja resolución, cian lavado, franjas verticales de fósforo y banda que rueda."""
    H, W = frame.shape[:2]
    k = p.get("celda", 7)
    sm = cv2.resize(frame, (W // k, H // k), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.2)
    f = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    f = PE.grade(cv2.convertScaleAbs(f, alpha=1.5, beta=10),
                 {"stops": [[0, "#1a0c0c"], [.35, "#3d5a5c"], [.7, "#9fd9dc"], [1, "#f2ffff"]], "mix": .85})
    key = ("tvmask", H, W, k)
    if key not in _C:
        m = np.full((H, W), 255, np.uint8)
        m[:, ::max(k // 2, 3)] = 170
        m = cv2.GaussianBlur(m, (3, 1), 0)
        _C[key] = cv2.merge([m, m, m])
    f = cv2.multiply(f, _C[key], scale=1 / 255.0)
    y = int((i * .013 % 1.0) * H)
    banda = f[max(y - H // 14, 0):y]
    if banda.size:
        banda[:] = cv2.convertScaleAbs(banda, alpha=1.18, beta=6)
    return _grano(f, i, .10)

# ----------------------------------------------------------------------------- gancho: columnas de tarjetas
def _tarjeta_vieja(img, w, h, seed):
    key = ("tarj", id(img), w, h, seed)
    if key in _C:
        return _C[key]
    b = int(w * .035)
    foto = _cover(img, w - 2 * b, h - 2 * b, 1.0, .5, .38)
    foto = cv2.addWeighted(foto, .82, PE.grade(foto, "sepia"), .18, 6)           # amarilleo leve
    card = np.empty((h, w, 3), np.uint8); card[:] = (196, 222, 232)              # crema
    card[b:h - b, b:w - b] = foto
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (b, b), (w - b, h - b), 255, -1)
    r = _rng(seed)
    n = cv2.resize(r.integers(0, 256, (h // 24 + 2, w // 24 + 2), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    borde = np.zeros((h, w), np.uint8)
    cv2.rectangle(borde, (int(b * .5), int(b * .5)), (w - int(b * .5), h - int(b * .5)), 255, -1)
    borde = cv2.GaussianBlur(borde, (0, 0), b * .5)
    n2 = cv2.resize(r.integers(0, 256, (h // 7 + 2, w // 7 + 2), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    a = cv2.threshold(cv2.addWeighted(cv2.addWeighted(borde, 1.0, n, .16, -20), 1.0, n2, .10, -13), 100, 255, cv2.THRESH_BINARY)[1]   # orilla gastada
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    man = cv2.GaussianBlur(cv2.resize(r.integers(150, 256, (6, 5), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
    card = cv2.multiply(card, cv2.merge([man, man, man]), scale=1 / 235.0)       # manchas
    card = _grano(card, seed, .10)
    _C[key] = (card, a)
    return _C[key]

def pb_columnas(R, s, i, k):
    """Dos columnas de tarjetas-foto que suben. srcs: lista de imágenes o videos. paso: cuadros entre tarjetas (medido 5-6).
    Cada tarjeta mide 0.5 del ancho, entra desde abajo en 7 cuadros con desenfoque y tapa a la anterior de su columna.
    filas: 1 en 16:9, 2 en 9:16. flash: cuadro con blanco de 1 cuadro (medido en 1.17 s)."""
    W, H = R.W, R.H
    f = np.zeros((H, W, 3), np.uint8)
    srcs = s.get("srcs", [])
    paso = s.get("paso", 5.4)
    filas = s.get("filas", _fv(W, H, 1, 2))
    cols = s.get("cols", 2)
    cw = W // cols
    ch = int(H / filas * 1.12)
    ent = s.get("entrada", 7)
    for j, src in enumerate(srcs):
        f0 = int(round(j * paso)) + s.get("retraso", 2)
        if i < f0:
            break
        img = _fuente(R, src, s.get("in", 0.5))
        card, a = _tarjeta_vieja(img, cw + int(W * .012), ch, 100 + j)
        col = j % cols
        fila = (j // cols) % filas
        p = _ease_out((i - f0 + 1) / ent)
        y_rest = fila * (H / filas) - ch * .04 - (i - f0) * H * .0016
        y = H + (y_rest - H) * p
        c2, a2 = card, a
        if p < .98:
            sg = (1 - p) * H * .02 + .5
            c2 = cv2.GaussianBlur(card, (0, 0), sg); a2 = cv2.GaussianBlur(a, (0, 0), sg)
        _pegar(f, c2, a2, col * cw - W * .006 + (W * .004 * math.sin(j * 1.7)), y)
    if s.get("flash") is not None and i == s["flash"]:
        f = cv2.addWeighted(f, .25, np.full_like(f, 255), .9, 0)
    return f

# ----------------------------------------------------------------------------- mosaico
def pb_mosaico(R, s, i, k):
    """Retícula de clips que se destapa. srcs (cols*rows), cols 3, rows 2, paso: cuadros por loseta (medido 2), orden opcional.
    Lo no destapado queda en blanco; separación blanca de 0.003 del ancho."""
    W, H = R.W, R.H
    cols, rows = s.get("cols", _fv(W, H, 3, 2)), s.get("rows", _fv(W, H, 2, 3))
    f = np.full((H, W, 3), s.get("vacio", 255), np.uint8)   # vacio: gris de lo no destapado (255 = referencia, 10 = versión oscura)
    srcs = s.get("srcs", [])
    orden = s.get("orden", list(range(cols * rows)))
    paso = s.get("paso", 2)
    gap = max(int(W * .003), 2)
    tw, th = W / cols, H / rows
    ins = s.get("ins", [])
    for n, celda in enumerate(orden):
        if i < n * paso or celda >= len(srcs):
            continue
        cx, cy = celda % cols, celda // cols
        t0 = ins[celda] if celda < len(ins) else 0.3
        img = _fuente(R, srcs[celda], t0 + i / R.fps)
        x0, y0 = int(cx * tw) + gap // 2, int(cy * th) + gap // 2
        w, h = int(tw) - gap, int(th) - gap
        tile = _cover(img, w, h, 1.0 + .0015 * i, .5, .4)
        tile = cv2.convertScaleAbs(tile, alpha=1.15, beta=4)
        if i - n * paso == 0:                # primer cuadro de cada loseta: quemada
            tile = cv2.addWeighted(tile, .55, np.full_like(tile, 255), .45, 0)
        f[y0:y0 + h, x0:x0 + w] = tile
    return f

# ----------------------------------------------------------------------------- marco con haz de luz
def _fondo_luz(H, W, n, p=None):
    """Blanco con dos cuñas de sombra gris con grano (haz de luz diagonal, fijo). Medido en 16:9:
    cuña superior: por encima de la recta (0.209, 0.04) -> (0.95, 0.269); cuña inferior: por debajo de (0.05, 0.603) -> (0.333, 0.96);
    gris 103 con grano sigma 5.5, borde suave ~0.008 del ancho."""
    p = p or {}
    key = ("luz", H, W, str(p))
    if key not in _C:
        a1, b1 = p.get("arriba", [[.209, .04], [.95, .269]])
        a2, b2 = p.get("abajo", [[.05, .603], [.333, .96]])
        def ext(a, b, t):
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        m = np.zeros((H, W), np.uint8)
        pa, pb_ = ext(a1, b1, -3), ext(a1, b1, 3)
        cv2.fillPoly(m, [np.array([[pa[0] * W, pa[1] * H], [pb_[0] * W, pb_[1] * H], [pb_[0] * W, -3 * H], [pa[0] * W, -3 * H]], np.int32)], 255)
        pa, pb_ = ext(a2, b2, -3), ext(a2, b2, 3)
        cv2.fillPoly(m, [np.array([[pa[0] * W, pa[1] * H], [pb_[0] * W, pb_[1] * H], [-3 * W, pb_[1] * H + 3 * H], [-3 * W, pa[1] * H]], np.int32)], 255)
        m = cv2.GaussianBlur(m, (0, 0), W * .006)
        _C[key] = m
    m = _C[key]
    gris = cv2.addWeighted(np.full((H, W), p.get("gris", 103), np.uint8), 1.0, _ruido(H, W, n, 40), .14, -128 * .14)
    out = cv2.add(cv2.multiply(gris, m, scale=1 / 255.0), cv2.bitwise_not(m))
    return cv2.merge([out, out, out])

def pb_marco_luz(R, s, i, k):
    """Foto o video sobre blanco con haz de luz. src, in. rect: [x0, y0, x1, y1] final (medido 0.20, 0.22, 0.80, 0.825).
    asienta: la foto llega 1.18x y se asienta en 8 cuadros (ease-out); luego encoge 1.5 % mientras dura.
    intro: [{"src", "negro": bool}] fotos chicas (0.19 -> 0.22 del ancho) con cuatro esquinas cuadradas, 3 cuadros cada una
    (medido 13 cuadros en total, las de fondo negro llevan resplandor). borde: marco blanco opcional (fracción del ancho)."""
    W, H = R.W, R.H
    if PE.fmt(W, H) == "v":                 # en vertical la foto es una franja apaisada al centro y el haz va de arriba abajo
        s = dict({"rect": [.09, .36, .91, .64], "luz": {"arriba": [[.0, .10], [1.0, .30]], "abajo": [[.0, .72], [1.0, .93]]}}, **s)
    intro = s.get("intro", [])
    por = s.get("intro_dur", 3)
    ni = len(intro) * por
    if i < ni:
        it = intro[i // por]
        loc = i % por
        img = _fuente(R, it["src"], it.get("in", .5))
        w = int(W * (.19 + .012 * (i / max(ni, 1)) + .006 * loc)); h = int(w * .92)
        cx = W * (.5 + .01 * math.sin(i // por * 2.1)); cy = H * (.5 + .012 * math.cos(i // por * 1.3))
        foto = _cover(img, w, h, 1.0, .5, .35)
        negro = it.get("negro", False)
        if negro:
            f = np.zeros((H, W, 3), np.uint8)
            glow = np.zeros((H, W), np.uint8)
            cv2.rectangle(glow, (int(cx - w * .56), int(cy - h * .56)), (int(cx + w * .56), int(cy + h * .56)), 150, -1)
            glow = cv2.GaussianBlur(cv2.resize(glow, (W // 8, H // 8)), (0, 0), W * .004)
            glow = cv2.resize(glow, (W, H))
            f = cv2.merge([cv2.multiply(glow, .78), cv2.multiply(glow, .90), glow])
        else:
            f = _fondo_luz(H, W, i, s.get("luz"))
        foto = cv2.convertScaleAbs(foto, alpha=1.1, beta=8)
        _pegar(f, foto, np.full((h, w), 255, np.uint8), cx - w / 2, cy - h / 2)
        q = max(int(W * .0052), 3)
        colq = (255, 255, 255) if negro else (10, 10, 10)
        for sx in (-1, 1):
            for sy in (-1, 1):
                px, py = int(cx + sx * w * .56), int(cy + sy * h * .56)
                cv2.rectangle(f, (px - q, py - q), (px + q, py + q), colq, -1)
        if loc == por - 1 and i // por == len(intro) - 1:       # último cuadro de la ráfaga: barrido borroso
            f = PE.dir_blur(f, int(W * .05), 0.0)
        return f
    j = i - ni
    f = _fondo_luz(H, W, i, s.get("luz"))
    x0, y0, x1, y1 = s.get("rect", [.20, .22, .80, .825])
    n = s.get("asienta", 8)
    k0 = s.get("escala0", 1.18)
    sc = 1 + (k0 - 1) * (1 - _ease_out((j + 1) / n)) - s.get("deriva", .015) * (j / max(s["dur"] - ni, 1))
    cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
    w, h = int((x1 - x0) * W * sc), int((y1 - y0) * H * sc)
    img = _fuente(R, s["src"], s.get("in", 0) + j / R.fps * s.get("speed", 1.0))
    fu, fv = s.get("foco") or (.5, s.get("fy", .4))                # "foco": [u, v] = punto de la toma al centro del marco
    foto = _cover(img, w, h, s.get("zoom", 1.0), fu, fv)
    foto = cv2.convertScaleAbs(foto, alpha=s.get("contraste", 1.12), beta=4)
    if s.get("tinte"):
        foto = PE.grade(foto, TINTES[s["tinte"]])
    foto = _grano(foto, i, .09)
    b = int(s.get("borde", 0) * W)
    if b:
        cv2.rectangle(f, (int(cx - w / 2) - b, int(cy - h / 2) - b), (int(cx + w / 2) + b, int(cy + h / 2) + b), (255, 255, 255), -1)
    # sombra corta bajo la foto
    sh = np.zeros((H // 4, W // 4), np.uint8)
    cv2.rectangle(sh, (int((cx - w / 2) / 4), int((cy - h / 2) / 4) + 2), (int((cx + w / 2) / 4), int((cy + h / 2) / 4) + 3), 70, -1)
    sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 2.5), (W, H))
    f = cv2.subtract(f, cv2.merge([sh, sh, sh]))
    _pegar(f, foto, np.full((h, w), 255, np.uint8), cx - w / 2, cy - h / 2)
    if j < 2:                               # llega con desenfoque de movimiento
        f = PE.zoom_blur(f, .10 - .04 * j)
    return f

# ----------------------------------------------------------------------------- textura fotocopia
def pb_textura(R, s, i, k):
    """Fotocopia ruidosa en blanco y negro. src, in. patron: una letra por cuadro (se repite):
    o = cuadro oscuro (#1b171d con grano, solo subtítulo) · a = textura en grises oscuros · b = textura quemada a blanco ·
    c = otro encuadre quemado. Medido: 'aaabooaaaaaabbooaabbbooaaabboaaaaoa' (bloques de 2-4 cuadros). zoom: acercamiento base."""
    W, H = R.W, R.H
    pat = s.get("patron", "aaaboobbbbbbbaoaabbaoaaoaabbbboaaaoaab")
    ch = pat[i % len(pat)]
    bloque = sum(1 for q in range(1, i % len(pat) + 1) if pat[q] != pat[q - 1])
    if ch == "o":
        f = np.empty((H, W, 3), np.uint8); f[:] = (29, 23, 27)
        v = cv2.resize(_ruido(H // 8, W // 8, 3, 30), (W, H), interpolation=cv2.INTER_CUBIC)
        f = cv2.addWeighted(f, 1.0, cv2.merge([v, v, v]), .08, -10)
        return _grano(f, i, .16, 40)
    srcs = s.get("srcs") or [s["src"]]
    src = srcs[bloque % len(srcs)]
    img = _fuente(R, src, s.get("in", 0) + i / R.fps)
    r = _rng(k * 131 + bloque * 17)
    z = s.get("zoom", 2.2) * (1 + .5 * r.random())
    g = cv2.cvtColor(_cover(img, W // 2, H // 2, z, .3 + .4 * r.random(), .25 + .4 * r.random()), cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 2.0)
    g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
    if bloque % 2:
        g = cv2.bitwise_not(g)
    n = _ruido(H // 2, W // 2, i, 60)
    if ch == "a":                           # grises oscuros con grano grueso
        g = cv2.convertScaleAbs(g, alpha=.62, beta=18)
        g = cv2.addWeighted(g, 1.0, n, .42, -128 * .42 + 8)
    else:                                   # quemada: umbral con ruido
        m = cv2.addWeighted(g, 1.0, n, .55, -128 * .55)
        thr = 70 if ch == "b" else 120
        g = cv2.threshold(m, thr, 255, cv2.THRESH_BINARY)[1]
        g = cv2.GaussianBlur(g, (0, 0), .8)
    # rayas horizontales de arrastre
    rr = _rng(i * 7 + 3)
    for _ in range(5):
        y = int(rr.integers(0, H // 2 - 4)); dx = int(rr.integers(-W // 60, W // 60 + 1))
        g[y:y + int(rr.integers(1, 4))] = np.roll(g[y:y + 1], dx, axis=1)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    f = cv2.merge([g, cv2.multiply(g, .97), g])
    return f

# ----------------------------------------------------------------------------- palabra sobre blanco
def _avion(sz):
    """Avión de papel propio (máscara uint8)."""
    m = np.zeros((sz, sz), np.uint8)
    P = lambda pts: np.array([[x * sz, y * sz] for x, y in pts], np.int32)
    cv2.fillPoly(m, [P([(.05, .42), (.95, .12), (.48, .62)])], 255)
    cv2.fillPoly(m, [P([(.48, .62), (.95, .12), (.62, .92)])], 255)
    cv2.fillPoly(m, [P([(.40, .58), (.48, .62), (.44, .80)])], 200)
    return m

def pb_palabra(R, s, i, k):
    """Palabra sola negra sobre blanco con figura recortada pequeña. text. Medido: em 0.172 del alto (ancho ~0.47 con 12 letras),
    centro (0.50, 0.44), negro puro con borde gastado y motas; figura: silueta negra que llena el cuadro y se encoge en `sil`
    cuadros (7) hasta 0.11 del ancho en (0.70, 0.67), y sigue alejándose a (0.78, 0.74) y 0.03; la palabra entra por corte
    en el cuadro `sil`. Los últimos `rayas` cuadros (7) pasan franjas de video en blanco y negro barridas bajo la palabra.
    figura: "avion" (dibujado) o ruta a un matte (imagen o video, blanco = figura). rayas_src: video para las franjas."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), 255, np.uint8)
    sil = s.get("sil", 7)
    dur = s["dur"]
    nr = s.get("rayas", 7)
    if s.get("rayas_src") and i >= dur - nr:
        img = _fuente(R, s["rayas_src"], s.get("rayas_in", .5) + i / R.fps)
        g = cv2.cvtColor(_cover(img, W, H, 1.6, .5, .5), cv2.COLOR_BGR2GRAY)
        g = cv2.convertScaleAbs(g, alpha=2.2, beta=-90)
        g = PE.dir_blur(cv2.merge([g, g, g]), int(W * .09), 8.0)
        q = (i - (dur - nr)) / max(nr - 1, 1)
        lim = int(H * (.35 + .5 * abs(math.sin(q * 3.1))))
        f[lim:] = g[lim:]
        f[lim - 6:lim] = 255
    # figura
    fig = s.get("figura", "avion")
    if fig == "avion":
        base = _C.setdefault(("avion", H), _avion(int(H * 1.2)))
    else:
        fr = _fuente(R, fig, s.get("figura_in", 0) + i / R.fps)
        base = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (int(H * 1.2 * fr.shape[1] / fr.shape[0]), int(H * 1.2)))
    if i < sil:
        p = i / max(sil - 1, 1)
        e = p ** .55
        ancho = (2.6 * (1 - e) + .11 * e) * W
        cx = (.42 + (.70 - .42) * e) * W; cy = (.50 + (.67 - .50) * e) * H
        rot = -40 + 55 * e
    else:
        p = (i - sil) / max(dur - sil - 1, 1)
        ancho = (.11 - .08 * min(p * 1.4, 1)) * W
        cx = (.70 + .08 * p) * W; cy = (.67 + .07 * p) * H
        rot = 15 + 20 * p
    k_ = ancho / base.shape[1]
    M = cv2.getRotationMatrix2D((base.shape[1] / 2, base.shape[0] / 2), rot, k_)
    M[0, 2] += cx - base.shape[1] / 2; M[1, 2] += cy - base.shape[0] / 2
    m = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_AREA if k_ < 1 else cv2.INTER_LINEAR)
    if i < sil:
        m = cv2.GaussianBlur(m, (0, 0), max(ancho * .004, .6))
    f = cv2.subtract(f, cv2.merge([m, m, m]))
    if i >= sil and s.get("text"):
        px = s.get("size", _fv(W, H, .172, .085)) * H
        px = min(max(px, .12 * PE.corto(W, H)), .18 * PE.corto(W, H))
        a = _C.get(("pal", s["text"], int(px), W))
        if a is None:
            a = _gastar(_alpha_texto(s["text"], px, "Inter-Black", s.get("tracking", -.045)), 11, 1.0)
            if a.shape[1] > .92 * W:            # la palabra nunca se sale del ancho
                a = cv2.resize(a, (int(.92 * W), int(a.shape[0] * .92 * W / a.shape[1])), interpolation=cv2.INTER_AREA)
            _C[("pal", s["text"], int(px), W)] = a
        h, w = a.shape
        _pegar(f, np.zeros((h, w, 3), np.uint8), a, s.get("x", .5) * W - w / 2, s.get("y", .44) * H - h / 2)
    return f

# ----------------------------------------------------------------------------- billete ficticio
def _billete(valor, W0=2400):
    """Billete propio (no imita ninguno real): papel crema, orla de ondas, cifra grande calada, leyendas de AI Lab."""
    key = ("bill", valor, W0)
    if key in _C:
        return _C[key]
    from PIL import Image, ImageDraw, ImageFont
    H0 = int(W0 * .425)
    papel = np.empty((H0, W0, 3), np.uint8); papel[:] = (222, 251, 251)          # crema amarillo (medido #fdfde0 quemado)
    fib = cv2.resize(_rng(valor).integers(200, 256, (H0 // 6, W0 // 6), dtype=np.uint8), (W0, H0), interpolation=cv2.INTER_CUBIC)
    papel = cv2.multiply(papel, cv2.merge([fib, fib, fib]), scale=1 / 242.0)
    tinta = np.zeros((H0, W0), np.uint8)
    # orla de ondas (guilloché) alrededor
    m = int(H0 * .06)
    xs = np.arange(m, W0 - m, 2)
    for q in range(7):
        for y0, sg in ((m, 1), (H0 - m, -1)):
            ys = y0 + sg * (q * 5 + 14 * np.sin(xs / 23.0 + q * .9) * np.cos(xs / 61.0))
            cv2.polylines(tinta, [np.stack([xs, ys], 1).astype(np.int32)], False, 255, 2, cv2.LINE_AA)
    ysv = np.arange(m, H0 - m, 2)
    for q in range(7):
        for x0, sg in ((m, 1), (W0 - m, -1)):
            xv = x0 + sg * (q * 5 + 14 * np.sin(ysv / 23.0 + q * .9) * np.cos(ysv / 61.0))
            cv2.polylines(tinta, [np.stack([xv, ysv], 1).astype(np.int32)], False, 255, 2, cv2.LINE_AA)
    cv2.rectangle(tinta, (m + 60, m + 60), (W0 - m - 60, H0 - m - 60), 255, 4)
    # medallón central: red de nodos (no retrato)
    c = (W0 // 2, H0 // 2)
    for r_ in range(60, int(H0 * .36), 9):
        cv2.ellipse(tinta, c, (int(r_ * 1.15), r_), 0, 0, 360, 255, 1, cv2.LINE_AA)
    rr = _rng(valor + 9)
    capas = [[(c[0] + (li - 1.5) * 150, c[1] + (ni - (n - 1) / 2) * 95) for ni in range(n)] for li, n in enumerate((3, 5, 5, 2))]
    for a_, b_ in zip(capas, capas[1:]):
        for p1 in a_:
            for p2 in b_:
                cv2.line(tinta, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), 255, 2, cv2.LINE_AA)
    lleno = np.zeros_like(tinta)
    for capa in capas:
        for p1 in capa:
            cv2.circle(lleno, (int(p1[0]), int(p1[1])), 26, 255, -1, cv2.LINE_AA)
    tinta = cv2.bitwise_or(cv2.bitwise_and(tinta, cv2.bitwise_not(cv2.dilate(lleno, np.ones((9, 9), np.uint8)))), lleno)
    im = Image.fromarray(tinta); d = ImageDraw.Draw(im)
    fd = ImageFont.truetype(os.path.join(PE.FONTS, "PlayfairDisplay-var.ttf"), int(H0 * .30))
    try:
        fd.set_variation_by_axes([900])
    except Exception:
        pass
    ft = ImageFont.truetype(os.path.join(PE.FONTS, "PlayfairDisplay-var.ttf"), int(H0 * .085))
    try:
        ft.set_variation_by_axes([800])
    except Exception:
        pass
    fs = ImageFont.truetype(os.path.join(PE.FONTS, "PTSerif-Regular.ttf"), int(H0 * .038))
    txt = str(valor)
    for (ax, ay, anc) in ((m + 95, m + 60, "la"), (W0 - m - 95, m + 60, "ra"), (m + 95, H0 - m - 60, "ld"), (W0 - m - 95, H0 - m - 60, "rd")):
        # cifra calada: contorno grueso + interior con rayado
        bb = d.textbbox((ax, ay), txt, font=fd, anchor=anc)
        d.rectangle((bb[0] - 26, bb[1] - 18, bb[2] + 26, bb[3] + 18), fill=0)
        d.text((ax + 9, ay + 9), txt, font=fd, anchor=anc, fill=255, stroke_width=5, stroke_fill=255)     # sombra grabada
        d.text((ax, ay), txt, font=fd, anchor=anc, fill=0, stroke_width=13, stroke_fill=255)
        d.text((ax, ay), txt, font=fd, anchor=anc, fill=0, stroke_width=5, stroke_fill=0)
        d.text((ax, ay), txt, font=fd, anchor=anc, fill=255)
        for yy_ in range(int(bb[1]), int(bb[3]), 9):                                                     # rayado blanco fino
            d.line((bb[0], yy_, bb[2], yy_), fill=0, width=2)
        d.text((ax, ay), txt, font=fd, anchor=anc, fill=None, stroke_width=4, stroke_fill=255)
    tinta = np.asarray(im).copy()
    # rayado fino dentro de las cifras (zona encerrada por el contorno)
    im = Image.fromarray(tinta); d = ImageDraw.Draw(im)
    d.text((W0 // 2, m + 78), "BANCO DE LAS IDEAS", font=ft, anchor="ma", fill=255)
    d.text((W0 // 2, H0 - m - 78), "APRENDER · PRACTICAR · ENSEÑAR", font=ft, anchor="md", fill=255)
    d.text((int(W0 * .30), int(H0 * .30)), "ESTE BILLETE NO ES DINERO\nVALE LO QUE APRENDAS HOY", font=fs, anchor="ma", fill=255, align="center")
    d.text((int(W0 * .72), int(H0 * .66)), "Serie 2026 · AI Lab", font=fs, anchor="ma", fill=255)
    tinta = np.asarray(im).copy()
    a3 = cv2.merge([tinta, tinta, tinta])
    bill = cv2.subtract(papel, cv2.multiply(a3, .93))
    # número de serie verde
    im = Image.fromarray(np.zeros((H0, W0), np.uint8)); d = ImageDraw.Draw(im)
    fm = ImageFont.truetype(os.path.join(PE.FONTS, "Inter-var.ttf"), int(H0 * .075))
    serie = f"IA {rr.integers(10000000, 99999999)} {'ABCDEFGH'[valor % 8]}"
    d.text((int(W0 * .16), int(H0 * .56)), serie, font=fm, fill=255)
    d.text((int(W0 * .66), int(H0 * .27)), serie, font=fm, fill=255)
    sv = np.asarray(im)
    verde = np.empty_like(bill); verde[:] = (70, 120, 30)
    s3 = cv2.merge([sv, sv, sv])
    bill = cv2.add(cv2.multiply(bill, cv2.bitwise_not(s3), scale=1 / 255.0), cv2.multiply(verde, s3, scale=1 / 255.0))
    _C[key] = bill
    return bill

def _tela(H, W):
    key = ("tela", H, W)
    if key not in _C:
        n = _ruido(H, W, 2, 50)
        hilo = cv2.GaussianBlur(n, (0, 0), 1.2)
        rot = cv2.warpAffine(hilo, cv2.getRotationMatrix2D((W / 2, H / 2), 35, 1.3), (W, H), borderMode=cv2.BORDER_REFLECT)
        v = cv2.convertScaleAbs(rot, alpha=.22, beta=-14)
        _C[key] = cv2.merge([cv2.multiply(v, 1.25), cv2.multiply(v, .8), v])        # azul muy oscuro
    return _C[key]

def pb_billete(R, s, i, k):
    """Acercamientos a un billete ficticio sobre tela oscura. cada: cuadros por encuadre (medido 2 = 12 cortes por segundo,
    ~28 encuadres seguidos). valores: cifras que rotan. zoom: [mín, máx] veces el ancho del cuadro. Cada encuadre muestra una
    esquina con cifra, deja ver la orilla del billete y parte de la tela."""
    W, H = R.W, R.H
    cada = s.get("cada", 2)
    c = i // cada
    vals = s.get("valores", [10, 20, 50, 100])
    r = _rng(k * 977 + c * 131 + s.get("seed", 0))
    val = vals[int(r.integers(0, len(vals)))] if c else vals[0]
    bill = _billete(val)
    bh, bw = bill.shape[:2]
    z0, z1 = s.get("zoom", _fv(W, H, [1.7, 2.9], [3.2, 5.0]))
    z = z0 + (z1 - z0) * r.random()
    esc = W * z / bw
    esquina = int(r.integers(0, 4))
    ax = .14 if esquina % 2 == 0 else .86          # punto del billete que cae al centro del cuadro
    ay = .22 if esquina < 2 else .78
    ax += (r.random() - .5) * .16; ay += (r.random() - .5) * .22
    rot = (r.random() - .5) * 3.0
    M = cv2.getRotationMatrix2D((ax * bw, ay * bh), rot, esc)
    M[0, 2] += W * (.5 + (r.random() - .5) * .3) - ax * bw
    M[1, 2] += H * (.5 + (r.random() - .5) * .3) - ay * bh
    f = _tela(H, W).copy()
    wb = cv2.warpAffine(bill, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    wm = cv2.warpAffine(np.full((bh, bw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR)
    sh = cv2.GaussianBlur(cv2.resize(wm, (W // 8, H // 8)), (0, 0), 3)
    sh = cv2.resize(sh, (W, H))
    f = cv2.subtract(f, cv2.merge([sh, sh, sh]))
    _pegar(f, wb, wm, 0, 0)
    return _grano(f, i, .05)

# ----------------------------------------------------------------------------- carta + título rojo
def _madera(H, W):
    key = ("madera", H, W)
    if key not in _C:
        n = _rng(5).integers(0, 256, (H // 3, W // 90 + 2), dtype=np.uint8)
        n = cv2.resize(n, (int(W * 1.8), int(H * 1.8)), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 1.5)
        M = cv2.getRotationMatrix2D((n.shape[1] / 2, n.shape[0] / 2), 58, 1.0)
        M[0, 2] += W / 2 - n.shape[1] / 2; M[1, 2] += H / 2 - n.shape[0] / 2
        v = cv2.warpAffine(n, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        v = cv2.convertScaleAbs(v, alpha=.55, beta=60)
        base = np.empty((H, W, 3), np.uint8); base[:] = (20, 34, 122)                # rojo caoba (medido #571d11 - #60150a)
        f = cv2.multiply(base, cv2.merge([v, v, v]), scale=1 / 150.0)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .5) / H) ** 2)
        vig = (np.clip(1.15 - d * 1.1, .35, 1) * 255).astype(np.uint8)
        _C[key] = cv2.multiply(f, cv2.merge([vig, vig, vig]), scale=1 / 255.0)
    return _C[key]

def _carta(w, h, letra):
    """Carta propia: esquinas con letra y rombo, figura central de rombos concéntricos rojo/negro."""
    key = ("carta", w, h, letra)
    if key in _C:
        return _C[key]
    S = 3
    cw, ch = w * S, h * S
    c = np.full((ch, cw, 3), 250, np.uint8)
    a = np.zeros((ch, cw), np.uint8)
    r = int(cw * .08)
    cv2.rectangle(a, (r, 0), (cw - r, ch), 255, -1); cv2.rectangle(a, (0, r), (cw, ch - r), 255, -1)
    for px, py in ((r, r), (cw - r, r), (r, ch - r), (cw - r, ch - r)):
        cv2.circle(a, (px, py), r, 255, -1, cv2.LINE_AA)
    rojo, negro = (38, 30, 200), (25, 25, 25)
    cx, cy = cw // 2, ch // 2
    cv2.rectangle(c, (int(cw * .2), int(ch * .14)), (int(cw * .8), int(ch * .86)), (120, 120, 120), S)
    for n_, col in enumerate((rojo, (250, 250, 250), negro, (250, 250, 250), rojo)):
        k_ = 1 - n_ * .2
        pts = np.array([[cx, cy - ch * .30 * k_], [cx + cw * .26 * k_, cy], [cx, cy + ch * .30 * k_], [cx - cw * .26 * k_, cy]], np.int32)
        cv2.fillPoly(c, [pts], col, cv2.LINE_AA)
    cv2.line(c, (int(cw * .2), cy), (int(cw * .8), cy), (250, 250, 250), S * 2)
    t = PE.text_rgba(letra, int(ch * .13), weight="Black", color="#191919", tracking=-.02)
    for (px, py, rot) in ((cw * .12, ch * .09, 0), (cw * .88, ch * .91, 180)):
        tt = t if rot == 0 else cv2.rotate(t, cv2.ROTATE_180)
        PE.blit(c, tt, px, py)
        d = int(cw * .045); qy = py + (ch * .085 if rot == 0 else -ch * .085)
        cv2.fillPoly(c, [np.array([[px, qy - d * 1.3], [px + d, qy], [px, qy + d * 1.3], [px - d, qy]], np.int32)], negro, cv2.LINE_AA)
    c = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    _C[key] = (c, a)
    return _C[key]

def pb_carta(R, s, i, k):
    """Carta girada sobre madera roja con título rojo. Medido: carta 0.195 del ancho x 0.50 del alto, giro -8°, centro (0.345, 0.50);
    título rojo #e8101c condensado, alto 0.25 del alto, de x 0.49 a 0.86, con resplandor rojo; todo deriva 0.03 del ancho
    a la izquierda en 30 cuadros y la carta gira 2° más. text: título; letra: esquina de la carta."""
    W, H = R.W, R.H
    if PE.fmt(W, H) == "v":                 # en vertical: carta a la izquierda y título más chico a su lado
        s = dict({"cx": .24, "tx": .44, "alto": .11, "ancho_max": .50}, **s)
    f = _madera(H, W).copy()
    p = i / max(s["dur"] - 1, 1)
    dx = -s.get("deriva", .03) * W * p
    # título
    txt = s.get("text", "IDEA")
    th = int(s.get("alto", .25) * H)
    key = ("ctit", txt, th, W)
    if key not in _C:
        a = _alpha_texto(txt, int(H * .4), _anton(), -.01)
        ys, xs = np.where(a > 40); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        tw = min(int(a.shape[1] * th / a.shape[0]), int(W * s.get("ancho_max", .40)))
        _C[key] = cv2.resize(a, (tw, th), interpolation=cv2.INTER_AREA)
    a = _C[key]
    th, tw = a.shape
    tx, ty = s.get("tx", .49) * W + dx, H * s.get("y", .5) - th / 2
    pad = int(H * .08)
    gl = cv2.GaussianBlur(cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0), (0, 0), H * .02)
    rojo = np.empty(gl.shape + (3,), np.uint8); rojo[:] = (20, 10, 255)
    _pegar(f, rojo, cv2.convertScaleAbs(gl, alpha=.55), tx - pad, ty - pad)
    col = np.empty((th, tw, 3), np.uint8); col[:] = _hex(s.get("color", "#e8101c"))
    _pegar(f, col, a, tx, ty)
    # carta
    cw, ch = int(.195 * W), int(.50 * H)
    if H > W:
        cw, ch = int(.30 * W), int(.30 * W * 1.42)
    card, ca = _carta(cw, ch, s.get("letra", "IA"))
    ang = -s.get("giro", 8) - 2 * p
    D = int(math.hypot(cw, ch)) + 8
    big = np.zeros((D, D, 3), np.uint8); ba = np.zeros((D, D), np.uint8)
    ox, oy = (D - cw) // 2, (D - ch) // 2
    big[oy:oy + ch, ox:ox + cw] = card; ba[oy:oy + ch, ox:ox + cw] = ca
    M = cv2.getRotationMatrix2D((D / 2, D / 2), -ang, 1.0)
    big = cv2.warpAffine(big, M, (D, D), flags=cv2.INTER_LINEAR); ba = cv2.warpAffine(ba, M, (D, D), flags=cv2.INTER_LINEAR)
    cx, cy = s.get("cx", .345) * W + dx, H * s.get("y", .5)
    sh = cv2.GaussianBlur(ba, (0, 0), H * .012)
    _pegar(f, np.zeros((D, D, 3), np.uint8), cv2.convertScaleAbs(sh, alpha=.7), cx - D / 2 + H * .012, cy - D / 2 + H * .016)
    _pegar(f, big, ba, cx - D / 2, cy - D / 2)
    return _grano(f, i, .05)

# ----------------------------------------------------------------------------- collage verde
def _fondo_verde(H, W, mano=True):
    """Verde #6c9071 con círculo y mano de sombra más oscuros (medido: fondo (108,144,113), sombra (83,130,92))."""
    key = ("verde", H, W, mano)
    if key not in _C:
        f = np.empty((H, W, 3), np.uint8); f[:] = (113, 144, 108)
        m = np.zeros((H, W), np.uint8)
        u = min(W, H)
        cv2.circle(m, (int(W * .42), int(H * .52)), int(u * .52), 255, -1, cv2.LINE_AA)
        luz = np.zeros((H, W), np.uint8)
        cv2.circle(luz, (int(W * .42), int(H * .52)), int(u * .40), 255, -1, cv2.LINE_AA)
        m = cv2.subtract(m, cv2.multiply(luz, .45))
        if mano:                             # mano abierta de sombra arriba a la derecha: palma + cinco dedos en abanico
            hx, hy, hs = W * .76, H * .40, u * .34
            cv2.ellipse(m, (int(hx), int(hy)), (int(hs * .36), int(hs * .40)), 20, 0, 360, 255, -1, cv2.LINE_AA)
            for ang, lon, gr in ((-58, .95, .13), (-30, 1.22, .14), (-6, 1.30, .14), (18, 1.18, .13), (62, .80, .15)):
                a_ = math.radians(ang + 20)
                x1_, y1_ = hx + math.sin(a_) * hs * .25, hy - math.cos(a_) * hs * .25
                x2_, y2_ = hx + math.sin(a_) * hs * lon, hy - math.cos(a_) * hs * lon
                cv2.line(m, (int(x1_), int(y1_)), (int(x2_), int(y2_)), 255, int(hs * gr), cv2.LINE_AA)
            cv2.ellipse(m, (int(hx - hs * .16), int(hy + hs * .85)), (int(hs * .22), int(hs * .7)), 14, 0, 360, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), u * .012)
        osc = np.empty_like(f); osc[:] = (88, 127, 80)
        m3 = cv2.merge([m, m, m])
        f = cv2.add(cv2.multiply(f, cv2.bitwise_not(m3), scale=1 / 255.0), cv2.multiply(osc, m3, scale=1 / 255.0))
        _C[key] = f
    return _C[key]

def pb_collage(R, s, i, k):
    """Personas recortadas en blanco y negro sobre verde. personas: [{"src", "matte", "in", "dur", "fondo": "verde"|"oscuro",
    "x": 0.5, "alto": 0.92, "fx", "fy"}] que cambian por corte seco (medido: 7, 6, 6, 9 y 7 cuadros). El recorte va en grises
    con contraste alto y grano; entra 1.05x y se asienta en 3 cuadros. fondo "oscuro": el mismo material virado a verde
    oscuro y ampliado detrás (medido en los dos primeros recortes); "verde": plano #6c9071 con círculo y mano de sombra."""
    W, H = R.W, R.H
    pers = s.get("personas", [])
    acc, cur, loc = 0, None, 0
    for p in pers:
        if i < acc + p["dur"]:
            cur, loc = p, i - acc
            break
        acc += p["dur"]
    if cur is None:
        cur, loc = pers[-1], pers[-1]["dur"] - 1
    t = cur.get("in", 0) + loc / R.fps
    img = _fuente(R, cur["src"], t)
    if cur.get("fondo", "verde") == "oscuro":
        fsrc = _fuente(R, cur.get("fondo_src", cur["src"]), cur.get("fondo_in", t))
        f = _cover(fsrc, W, H, 1.7, .5, .3)
        f = PE.grade(cv2.convertScaleAbs(cv2.GaussianBlur(f, (0, 0), 2), alpha=1.5, beta=-50), TINTES["verde"])
        f = cv2.convertScaleAbs(f, alpha=.75)
    else:
        f = _fondo_verde(H, W, s.get("mano", True)).copy()
    mat = cv2.cvtColor(_fuente(R, cur["matte"], t), cv2.COLOR_BGR2GRAY)
    ph = int(cur.get("alto", _fv(W, H, .92, .56)) * H * (1 + .05 * (1 - _ease_out((loc + 1) / 3))))
    sh_, sw_ = img.shape[:2]
    # recorte de la fuente alrededor de la persona
    nn, lab, st, _ = cv2.connectedComponentsWithStats((mat > 128).astype(np.uint8))
    if nn > 2:
        mat = np.where(lab == 1 + int(np.argmax(st[1:, 4])), mat, 0).astype(np.uint8)
    ys, xs = np.where(mat > 128)
    if len(xs) < 50:
        return _grano(f, i, .07)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    mh, mw = mat.shape
    kx, ky = sw_ / mw, sh_ / mh
    crop = img[int(y0 * ky):int(y1 * ky) + 1, int(x0 * kx):int(x1 * kx) + 1]
    cm = mat[y0:y1 + 1, x0:x1 + 1]
    pw = int(ph * crop.shape[1] / crop.shape[0])
    g = cv2.cvtColor(cv2.resize(crop, (pw, ph), interpolation=cv2.INTER_LINEAR), cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(2.5, (4, 4)).apply(g)
    g = cv2.convertScaleAbs(g, alpha=1.5, beta=-55)
    g = cv2.addWeighted(g, 1.0, _ruido(ph, pw, i, 60), .22, -128 * .22)
    cm = cv2.resize(cm, (pw, ph), interpolation=cv2.INTER_LINEAR)
    cm = cv2.threshold(cv2.GaussianBlur(cm, (0, 0), 2.0), 140, 255, cv2.THRESH_BINARY)[1]
    cm = cv2.GaussianBlur(cm, (0, 0), 1.0)
    _pegar(f, cv2.merge([g, g, g]), cm, cur.get("x", .5) * W - pw / 2, H - ph + cur.get("baja", .0) * H)
    return _grano(f, i, .07)

# ----------------------------------------------------------------------------- logo de rombos de luz
def _rombo(m, cx, cy, rx, ry, redondeo, val=255):
    pts = np.array([[cx, cy - ry], [cx + rx, cy], [cx, cy + ry], [cx - rx, cy]], np.int32)
    cv2.fillPoly(m, [pts], val, cv2.LINE_AA)

def _logo_mask(H, W, esc, partes):
    """Marca propia: tres rombos en escalera (chico, mediano, grande) que suben a la derecha. partes: cuántos se dibujan."""
    m = np.zeros((H, W), np.uint8)
    u = min(W, H) * esc
    defs = [(-.62, .20, .17), (-.20, .05, .26), (.38, -.10, .40)]       # (x, y, radio) en unidades u
    for (x, y, r) in defs[:partes]:
        _rombo(m, W / 2 + x * u, H / 2 + y * u, r * u * .82, r * u, 0)
    k = max(int(u * .035) | 1, 3)
    m = cv2.GaussianBlur(m, (k, k), 0)                                  # puntas redondeadas
    m = cv2.threshold(m, 128, 255, cv2.THRESH_BINARY)[1]
    return cv2.GaussianBlur(m, (0, 0), max(u * .004, .8))

def pb_logo(R, s, i, k):
    """Logo de rombos de luz sobre negro. Medido: fase gigante (26 cuadros, escala 2.7x, descentrado a la izquierda) con una
    franja vertical de luz más clara que recorre la figura de izquierda a derecha mientras la cámara se aleja 2.7 -> 2.45;
    corte seco a tamaño final (figura de 0.50 del alto), 52 cuadros con respiración del resplandor, fundido a negro en 20.
    Blanco cálido #f3f1eb, borde con franja ámbar, fondo #07080f con grano, resplandor ancho (sigma 0.06 del alto).
    grande: cuadros de la fase gigante; fundido: cuadros del fundido final; texto: palabra bajo el logo (versión de marca)."""
    W, H = R.W, R.H
    dur = s["dur"]
    ng = s.get("grande", 26)
    nf = s.get("fundido", 20)
    base = s.get("escala", _fv(W, H, .70, .50))      # en vertical el logo completo cabe en el ancho
    if i < ng:
        p = i / max(ng - 1, 1)
        esc = base * (2.7 - .25 * p)
        partes = 1 + (i >= ng * .22) + (i >= ng * .5)                  # los rombos se suman: se arma
        off = (-.10 + .06 * p) * W
    else:
        esc, partes, off = base, 3, 0
    key = ("logo", H, W, round(esc, 3), partes)
    if key not in _C:
        if len([q for q in _C if q[0] == "logo"]) > 40:
            for q in [q for q in _C if q[0] == "logo"]:
                del _C[q]
        _C[key] = _logo_mask(H, W, esc, partes)
    m = _C[key]
    if off:
        m = cv2.warpAffine(m, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))
    amp = 1.0
    if i >= ng:
        amp = .93 + .07 * math.sin((i - ng) * .21)
        if i >= dur - nf:
            amp *= max(0.0, 1 - (i - (dur - nf) + 1) / nf)
    sm = cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    g1 = cv2.resize(cv2.GaussianBlur(sm, (0, 0), H * .06 / 8), (W, H))
    g2 = cv2.resize(cv2.GaussianBlur(sm, (0, 0), H * .018 / 8), (W, H))
    f = np.empty((H, W, 3), np.uint8); f[:] = (15, 8, 7)
    luzb = cv2.addWeighted(g1, .62 * amp, g2, .55 * amp, 0)
    f = cv2.add(f, cv2.merge([cv2.multiply(luzb, .92), cv2.multiply(luzb, .95), luzb]))
    # franja ámbar en el borde (aberración cálida): la máscara desplazada 0.003 hacia la derecha en naranja
    d = max(int(W * .003), 2)
    borde = cv2.subtract(cv2.warpAffine(m, np.float32([[1, 0, d], [0, 1, 0]]), (W, H)), m)
    f = cv2.add(f, cv2.merge([cv2.multiply(borde, .15 * amp), cv2.multiply(borde, .55 * amp), cv2.multiply(borde, .95 * amp)]))
    cuerpo = np.empty((H, W, 3), np.uint8); cuerpo[:] = (235, 241, 243)
    if i < ng:                               # franja de luz que barre: zona más clara y zona aún tenue
        p = i / max(ng - 1, 1)
        xb = (-.05 + 1.0 * p) * W
        ancho = W * .16
        xs = np.arange(W, dtype=np.float32)
        perfil = np.clip(1 - np.abs(xs - xb) / ancho, 0, 1)
        tenue = np.clip((xb - xs) / (W * .5) + .78, .70, 1.0)       # lo ya barrido queda pleno; lo que falta, 70 %
        row = np.clip(tenue * 232 + perfil * 40, 0, 255).astype(np.uint8)
        gan = np.repeat(row[None, :], H, 0)
        cuerpo = cv2.multiply(cuerpo, cv2.merge([gan, gan, gan]), scale=1 / 240.0)
    ma = m if amp >= 1 else cv2.convertScaleAbs(m, alpha=amp)
    _pegar(f, cuerpo, ma, 0, 0)
    if s.get("texto") and i >= ng + 6:
        a = min((i - ng - 6) / 8, 1) * amp
        t = PE.text_rgba(s["texto"], int(H * s.get("texto_size", .05)), weight=s.get("texto_peso", "SemiBold"),
                         color=s.get("texto_color", "#f3f1eb"), tracking=.12)
        PE.blit(f, t, W / 2, H * s.get("texto_y", .86), alpha=a)
    return _grano(f, i, .07)

SHOTS = {"pb_columnas": pb_columnas, "pb_mosaico": pb_mosaico, "pb_marco_luz": pb_marco_luz, "pb_textura": pb_textura,
         "pb_palabra": pb_palabra, "pb_billete": pb_billete, "pb_carta": pb_carta, "pb_collage": pb_collage, "pb_logo": pb_logo}
GFX = {"pb_sub": pb_sub, "pb_titulo_rojo": pb_titulo_rojo}
TRANS = {}
POST = {"pb_tinte": pb_tinte, "pb_tv": pb_tv, "pb_limpia": pb_limpia}
