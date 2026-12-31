"""jw_diario_escritura: edit vertical «diario cinematográfico» (referencia Instagram DXFPWGTkXUW).

Registra:
  SHOTS jw_cuaderno     cuaderno abierto visto desde arriba sobre fondo rojo (generado), con empuje lento y destello de entrada
        jw_hojas        macro de hoja manuscrita generada (papel + tinta) con paneo, giro, látigo (desenfoque direccional) y foco corto
        jw_bajo_lampara toma de día vuelta noche: poza de luz sobre la mano y negro alrededor, antes del etalonaje
        jw_negro        negro texturizado (#0c0c0c con trama fina) para la firma y el cierre
        jw_velocimetro  número digital que sube (pantalla azul noche, rótulo + cifra, fantasma del valor anterior)
        jw_barras       barrido abstracto de barras verticales desenfocadas (látigo entre planos)
  GFX   jw_palabra      UNA palabra en MAYÚSCULAS sans negrita con halo; cambia en seco por golpe ("sola") o se acumula ("acumula")
        jw_columna      frase en columna: una palabra por renglón muy espaciada que se arma de arriba abajo
        jw_manuscrita   letra manuscrita que se escribe sola: garabato de 2-4 cuadros -> trazo revelado por longitud de arco
        jw_firma        firma grande sobre negro con guion de variantes a doses (fina, gruesa, tenue, gigante, acento rojo)
        jw_garabatos    garabatos de línea fina (corchetes, flechas, eles, rayas) que viven 2 cuadros
        jw_trazo        anotación de pluma sobre la toma: encierra, tacha, subraya, flecha o contorno de la persona
        jw_chispas      estallido radial de rayitas blancas
        jw_residuo      la tinta de la hoja anterior se queda 12 cuadros sobre el plano siguiente
  POST  jw_vineta       viñeta elíptica sobre negro
        jw_falla        falla/destello de color por cuadro: "estirado", "falso", "banda", "rojo"
        jw_tinta        negativo de color: tinta oscura sobre papel rojo (destello de 1-2 cuadros)
        jw_halacion     halo rojo-naranja alrededor de las altas luces

Toda la escritura va «a doses» (cambia cada 2 cuadros a 30 fps = 15 dibujos por segundo), como en el original.
Medidas en references/DXFPWGTkXUW/analisis.md.
"""
import os, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

# ----------------------------------------------------------------------------- tipografías
FUENTES = {
    "mano":   "jw/LaBelleAurore.ttf",              # letra de diario (OFL, Kimberly Geswein)
    "rapida": "jw/ReenieBeanie.ttf",               # apunte rápido (OFL, James Grieshaber)
    "pluma":  "jw/NothingYouCouldDo.ttf",          # pluma fina inclinada (OFL, Kimberly Geswein)
    "firma":  "jw/MrsSaintDelafield-Regular.ttf",  # firma (OFL, Alejandro Paul / Sudtipos)
    "sans":   "Montserrat-Bold.ttf",
    "sans_md": "Montserrat-Medium.ttf",
}
_fc = {}

def _fdir():
    return getattr(PE, "FONTS", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts"))

def _fnt(key, px):
    k = (key, int(px))
    if k not in _fc:
        fn = key if str(key).lower().endswith((".ttf", ".otf")) else FUENTES.get(key, FUENTES["mano"])
        p = fn if os.path.isabs(fn) else os.path.join(_fdir(), fn)
        _fc[k] = ImageFont.truetype(p, int(px))
    return _fc[k]

def _nat(W, H):
    return PE.fmt(W, H) == "v"

def _U(W, H):
    """Unidad de los tamaños. El estilo se midió en vertical (fracción del alto, 1920). En 16:9 y cuadrado es 1.5 × lado
    corto (1620): letra y trazos casi de los mismos píxeles, sin llenar el alto."""
    return H if _nat(W, H) else int(PE.corto(W, H) * 1.5)

def _UW(W, H):
    """Ancho del cuadro vertical equivalente (para lo que en vertical se mide contra el ancho)."""
    return W if _nat(W, H) else int(_U(W, H) * 9 / 16.)

def _bgr(h):
    return PE.hex2bgr(h)

def _rng(*a):
    return np.random.default_rng(zlib.crc32(repr(a).encode()))

# ----------------------------------------------------------------------------- escritura por longitud de arco
def _adelgaza(bw):
    try:
        return cv2.ximgproc.thinning(bw * 255) > 0
    except Exception:
        from skimage.morphology import skeletonize
        return skeletonize(bw > 0)

_N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

def _ordena(sk):
    """Ordena los píxeles del esqueleto como los trazaría una pluma: componentes de izquierda a derecha,
    cada uno recorrido desde su extremo más a la izquierda; en las bifurcaciones sigue la dirección y vuelve después."""
    n, lab = cv2.connectedComponents(sk.astype(np.uint8), connectivity=8)
    comps = []
    for c in range(1, n):
        ys, xs = np.nonzero(lab == c)
        comps.append((xs.min() + (xs.max() - xs.min()) * .15, ys, xs))
    comps.sort(key=lambda t: t[0])
    orden = []
    for _, ys, xs in comps:
        pix = set(zip(ys.tolist(), xs.tolist()))
        def vecinos(p):
            return [(p[0] + dy, p[1] + dx) for dy, dx in _N8 if (p[0] + dy, p[1] + dx) in pix]
        ext = [p for p in pix if len(vecinos(p)) == 1]
        cur = min(ext or pix, key=lambda p: (p[1], p[0]))
        visto, pila, d = {cur}, [], (0, 1)
        orden.append(cur)
        while True:
            nb = [q for q in vecinos(cur) if q not in visto]
            if nb:
                nb.sort(key=lambda q: -((q[0] - cur[0]) * d[0] + (q[1] - cur[1]) * d[1]))
                nxt = nb[0]
                if len(nb) > 1:
                    pila.append(cur)
                d = (nxt[0] - cur[0], nxt[1] - cur[1])
                cur = nxt
                visto.add(cur); orden.append(cur)
            elif pila:
                cur = pila.pop()
            else:
                break
    return orden

_esc = {}

def _letras_sueltas(texto, f, px, pad, suelto, semilla):
    """Dibuja letra por letra con giro, tamaño y renglón apenas distintos: dos «a» seguidas nunca salen iguales."""
    rng = _rng("suelto", texto, semilla)
    asc, desc = f.getmetrics()
    w = int(f.getlength(texto) * 1.08) + 2 * pad
    h = asc + desc + 2 * pad
    m = np.zeros((h, w), np.uint8)
    x = float(pad)
    for j, ch in enumerate(texto):
        g = Image.new("L", (int(px * 1.6) + 2 * pad, h), 0)
        ImageDraw.Draw(g).text((pad, pad), ch, font=f, fill=255)
        ang, esc = rng.normal(0, 2.4) * suelto, 1 + rng.normal(0, .055) * suelto
        dy = rng.normal(0, px * .022) * suelto
        M = cv2.getRotationMatrix2D((pad + f.getlength(ch) / 2, pad + asc * .7), ang, esc)
        M[0, 2] += x - pad
        M[1, 2] += dy
        m = cv2.max(m, cv2.warpAffine(np.asarray(g), M, (w, h), flags=cv2.INTER_CUBIC))
        x += f.getlength(texto[:j + 1]) - f.getlength(texto[:j]) + rng.normal(0, px * .012) * suelto
    return m

def escritura(texto, fuente, px, suelto=0.0, semilla=0):
    """Devuelve {"m": máscara uint8, "T": orden 0..1 float32 por píxel, "w", "h"} de un texto manuscrito.
    T es la fracción de longitud de arco a la que la pluma pasa por el punto del esqueleto más cercano.
    suelto (0..1): letra por letra con variación propia y trazo que engorda y adelgaza con la presión."""
    k = (texto, fuente, int(px)) + ((suelto, semilla) if suelto else ())
    if k in _esc:
        return _esc[k]
    f = _fnt(fuente, px)
    pad = int(px * .6) + 4
    w = int(f.getlength(texto)) + 2 * pad
    asc, desc = f.getmetrics()
    if suelto:
        m = _letras_sueltas(texto, f, px, pad, suelto, semilla)
    else:
        im = Image.new("L", (w, asc + desc + 2 * pad), 0)
        ImageDraw.Draw(im).text((pad, pad), texto, font=f, fill=255)
        m = np.asarray(im)
    ys, xs = np.nonzero(m > 20)
    if len(xs) == 0:
        r = {"m": np.zeros((4, 4), np.uint8), "T": np.zeros((4, 4), np.float32), "w": 4, "h": 4}
        _esc[k] = r
        return r
    m = np.ascontiguousarray(m[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5])
    sk = _adelgaza((m > 90).astype(np.uint8))
    orden = _ordena(sk)
    idx = np.zeros(m.shape, np.float32)
    for n_, (y, x) in enumerate(orden):
        idx[y, x] = n_
    _, lab = cv2.distanceTransformWithLabels(np.where(sk, 0, 255).astype(np.uint8), cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    sy, sx = np.nonzero(sk)
    lut = np.zeros(int(lab.max()) + 1, np.float32)
    lut[lab[sy, sx]] = idx[sy, sx]
    T = lut[lab] / max(len(orden) - 1, 1)
    if suelto:                                           # presión de la pluma: más tinta en unos tramos que en otros
        u = T * len(orden) / max(px, 1)
        w_ = np.clip(.5 + .38 * np.sin(u * 2.3 + 1.1) + .3 * np.sin(u * 5.1), 0, 1)
        k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        fino, gordo = cv2.addWeighted(m, .45, cv2.erode(m, k3), .55, 0), cv2.dilate(m, k3)
        m = np.ascontiguousarray((fino * (1 - w_) + gordo * w_).astype(np.uint8))
    r = {"m": m, "T": T.astype(np.float32), "w": m.shape[1], "h": m.shape[0], "arco": len(orden)}
    _esc[k] = r
    return r

def _pega_alfa(frame, a8, cx, cy, color, alpha=1.0):
    """Pega una máscara uint8 como tinta de color centrada en (cx, cy)."""
    h, w = a8.shape
    bgra = np.empty((h, w, 4), np.uint8)
    bgra[..., :3] = color
    bgra[..., 3] = a8
    PE.blit(frame, bgra, cx, cy, alpha)

def dibuja_escritura(frame, E, cx, cy, p, color, alpha=1.0, escala=1.0, grosor=0):
    """Dibuja el texto revelado hasta la fracción p (0..1) de su longitud de arco."""
    if p <= 0:
        return
    if p >= 1:
        a = E["m"]
    else:
        s = .035
        a = (E["m"] * np.clip((p * (1 + s) - E["T"]) / s, 0, 1)).astype(np.uint8)
    if grosor > 0:
        k = int(grosor) * 2 + 1
        a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    if escala != 1.0:
        a = cv2.resize(a, None, fx=escala, fy=escala, interpolation=cv2.INTER_LINEAR)
    _pega_alfa(frame, a, cx, cy, color, alpha)

def _chaikin(p, it=2):
    for _ in range(it):
        q = np.empty((len(p) * 2 - 2, 2), np.float32)
        q[0::2] = p[:-1] * .75 + p[1:] * .25
        q[1::2] = p[:-1] * .25 + p[1:] * .75
        p = q
    return p

def garabato(frame, rng, cx, cy, w, h, color, grosor=2, n=12, alpha=1.0):
    """Garabato nervioso: zigzag de izquierda a derecha con 2-3 picos altos y una coleta. Es el «borrador» de cada palabra."""
    xs = np.sort(rng.uniform(-.5, .5, n)) * w + rng.normal(0, w * .06, n)
    ys = rng.normal(0, h * .28, n)
    for j in rng.choice(n, size=min(3, n), replace=False):
        ys[j] += rng.choice([-1, 1]) * h * rng.uniform(.8, 1.9)
    pts = _chaikin(np.stack([xs + cx, ys + cy], 1).astype(np.float32), 2)
    if alpha < 1:
        ov = frame.copy()
        cv2.polylines(ov, [pts.astype(np.int32)], False, color, grosor, cv2.LINE_AA)
        cv2.addWeighted(ov, alpha, frame, 1 - alpha, 0, frame)
    else:
        cv2.polylines(frame, [pts.astype(np.int32)], False, color, grosor, cv2.LINE_AA)

# ----------------------------------------------------------------------------- GFX: letra manuscrita
def jw_manuscrita(frame, g, lf, W, H, seed, R):
    """Palabras manuscritas que se escriben solas.
    texto: "este es mi diario" (\\n = renglón) · fuente · alto (px de fuente / H) · x, y (centro del bloque)
    vel: caracteres por segundo (20) · garabato: cuadros de borrador antes de cada palabra (4) · doses: true
    inicio: cuadro en que empieza · fade_out: cuadros de salida · tachar: cuadros finales en que se vuelve garabato
    modo "reemplaza": cada palabra borra la anterior (rótulo que cambia), con `pausa` cuadros de espera entre palabras."""
    fps = R.fps if R is not None else 30
    lf2 = lf // 2 * 2 if g.get("doses", True) else lf
    px = int(g.get("alto", .034) * _U(W, H))
    fu = g.get("fuente", "mano")
    col = _bgr(g.get("color", "#ffffff"))
    vel, gb = g.get("vel", 20), g.get("garabato", 4)
    reemplaza = g.get("modo") == "reemplaza"
    lineas = [l.split(" ") for l in g.get("texto", "").split("\n")]
    f = _fnt(fu, px)
    esp = f.getlength(" ") * g.get("espacio", 1.0)
    inter = px * g.get("interlinea", 1.05)
    dur = g.get("dur", 10 ** 6)
    fo = g.get("fade_out", 0)
    al = g.get("opacity", 1.0)
    if fo and lf >= dur - fo:
        al *= max(0.0, (dur - lf2) / fo)
    tach = 0                                             # prohibido: la frase ya no se tacha
    t = g.get("inicio", 0)
    su, sm = g.get("suelto", 0), g.get("seed", 0)
    items = []
    for li, pal in enumerate(lineas):
        anchos = [escritura(w_, fu, px, su, sm)["w"] - 8 for w_ in pal]
        tot = sum(anchos) + esp * (len(pal) - 1)
        x = g.get("x", .5) * W - tot / 2
        y = g.get("y", .5) * H + (li - (len(lineas) - 1) / 2) * inter
        for w_, aw in zip(pal, anchos):
            n = max(2, int(round(len(w_) * fps / vel)))
            cx = W * g.get("x", .5) if reemplaza else x + aw / 2
            items.append((w_, cx, y, t, t + gb, t + gb + n, aw))
            t += gb + n + g.get("pausa", 0)
            x += aw + esp
    if tach and lf >= dur - tach:                       # la frase se tacha/deshace en garabatos antes de irse
        for j, (w_, cx, y, *_r, aw) in enumerate(items):
            garabato(frame, _rng(seed, "t", j, lf2), cx, y, aw * 1.1, px * .5, col, max(1, px // 28), alpha=al)
        return
    for j, (w_, cx, y, t0, t1, t2, aw) in enumerate(items):
        if lf2 < t0:
            continue
        if reemplaza and j + 1 < len(items) and lf2 >= items[j + 1][3]:
            continue
        if lf2 < t1:                                     # borrador: garabato nuevo cada 2 cuadros
            garabato(frame, _rng(seed, j, lf2), cx, y, aw * g.get("garabato_w", 1.15), px * g.get("garabato_h", .55), col, max(1, px // 26), alpha=al)
            continue
        p = 1.0 if lf2 >= t2 else (lf2 - t1 + 2) / max(t2 - t1, 1)
        dibuja_escritura(frame, escritura(w_, fu, px, su, sm), cx, y, min(p, 1.0), col, al, grosor=g.get("grosor", 0))
    if False and g.get("subraya") and items and lf2 >= items[-1][5]:
        w_, cx, y, *_r, aw = items[-1]
        q = min(1.0, (lf2 - items[-1][5] + 2) / 6)
        x0 = cx - aw * .55
        pts = np.float32([[x0 + aw * 1.1 * q * u, y + px * .62 + np.sin(u * 9) * px * .03 - u * px * .05] for u in np.linspace(0, 1, 12)])
        cv2.polylines(frame, [pts.astype(np.int32)], False, col, max(1, px // 30), cv2.LINE_AA)

# ----------------------------------------------------------------------------- GFX: firma con variantes
GUION_FIRMA = [["garabato", 4], ["fina", 15], ["gruesa", 2], ["gruesa_roja", 2], ["tenue", 2], ["gruesa", 2],
               ["media", 2], ["gruesa", 2], ["gigante", 2], ["fina", 22]]

def _brocha(E, k, rng):
    a = cv2.dilate(E["m"], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n = rng.integers(200, 256, (max(a.shape[0] // 3, 1), max(a.shape[1] // 40, 1)), dtype=np.uint8)   # cerdas: vetas suaves
    n = cv2.resize(n, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.multiply(a, n, scale=1 / 255)

def jw_firma(frame, g, lf, W, H, seed, R):
    """Firma grande sobre negro. guion: [[variante, cuadros], ...] con variantes
    garabato · fina · roja · media · gruesa · gruesa_roja · tenue · gigante; con [variante, cuadros, fuente, escala]
    la misma palabra pasa por varias manos. Cada variante «hierve» a doses."""
    lf2 = lf // 2 * 2
    px = int(g.get("alto", .10) * _U(W, H))
    E = escritura(g.get("texto", "Firma"), g.get("fuente", "mano"), px, g.get("suelto", 0), g.get("seed", 0))
    col = _bgr(g.get("color", "#e9e5dc"))
    cx, cy = g.get("x", .5) * W, g.get("y", .44) * H
    guion = g.get("guion", GUION_FIRMA)
    t, paso = 0, guion[-1]
    for e in guion:
        if lf < t + e[1]:
            paso = e
            break
        t += e[1]
    var = paso[0]                                        # [variante, cuadros] o [variante, cuadros, fuente, escala]
    if len(paso) > 2 and paso[2]:
        E = escritura(g.get("texto", "Firma"), paso[2], int(px * (paso[3] if len(paso) > 3 else 1)), g.get("suelto", 0), g.get("seed", 0) + t)
    rng = _rng(seed, "f", lf2)
    jx, jy = rng.normal(0, 1.6, 2)
    if var == "garabato":
        garabato(frame, rng, cx, cy, E["w"] * 1.1, px * .9, col, max(2, px // 40), n=14)
    elif var == "fina":
        dibuja_escritura(frame, E, cx + jx, cy + jy, 1, col, .9, grosor=g.get("grosor", 1))
    elif var == "roja":
        dibuja_escritura(frame, E, cx + jx, cy + jy, 1, _bgr(g.get("acento", "#e0141c")), 1, grosor=g.get("grosor", 1))
    elif var == "tenue":
        dibuja_escritura(frame, E, cx + jx, cy + jy, 1, _bgr("#5a5a5e"), .8, escala=1.5, grosor=2)
    else:
        esc_, k = {"media": (1.25, px // 16), "gruesa": (1.5, px // 9), "gruesa_roja": (1.5, px // 9), "gigante": (3.1, px // 8)}[var]
        a = _brocha(E, k | 1, rng)
        fx_ = 1.35 if var == "gigante" else esc_        # la gigante se estira a lo alto, no a lo ancho
        a = cv2.resize(a, None, fx=fx_ * rng.uniform(.94, 1.08), fy=esc_ * rng.uniform(.94, 1.08), interpolation=cv2.INTER_LINEAR)
        _pega_alfa(frame, a, cx + jx, cy + jy + (px * .5 if var == "gigante" else 0), col)
        if var in ("gruesa_roja", "gigante"):
            garabato(frame, rng, cx + E["w"] * .25, cy + px * .45 * esc_, px * .9, px * .18, _bgr(g.get("acento", "#e0141c")), max(3, px // 14), n=7)

# ----------------------------------------------------------------------------- GFX: garabatos finos
def jw_garabatos(frame, g, lf, W, H, seed, R):
    """Garabatos de línea fina que viven `cada` cuadros (2): corchete, ele, flecha, rayas, onda, zigzag.
    region [x0,y0,x1,y1] (fracciones) · n por dibujo · grosor · color · opacity · gordo: true = zigzags gruesos de gancho."""
    cada = g.get("cada", 2)
    rng = _rng(seed, g.get("seed", 0), lf // cada)
    x0, y0, x1, y1 = g.get("region", [.08, .2, .92, .8])
    col = _bgr(g.get("color", "#ffffff"))
    al = g.get("opacity", .6)
    th = g.get("grosor", 1)
    ov = frame.copy()
    UW, U = _UW(W, H), _U(W, H)                         # los trazos conservan su tamaño; la región sigue al cuadro
    for _ in range(g.get("n", 2)):
        if g.get("gordo"):
            garabato(ov, rng, rng.uniform(x0, x1) * W, rng.uniform(y0, y1) * H, UW * rng.uniform(.3, .5), U * .035, col, th, n=16)
            continue
        cx, cy = rng.uniform(x0, x1) * W, rng.uniform(y0, y1) * H
        s = rng.uniform(.04, .16) * UW
        tipo = rng.integers(0, 6)
        if tipo == 0:      # corchete abierto
            pts = np.float32([[cx, cy + s * .2], [cx, cy], [cx + s * 1.6, cy - s * .05], [cx + s * 1.62, cy + s * .25]])
        elif tipo == 1:    # ele larga
            pts = np.float32([[cx, cy], [cx + rng.normal(0, 3), cy + s * 2.2], [cx + s * .9, cy + s * 2.25]])
        elif tipo == 2:    # flecha
            pts = np.float32([[cx, cy], [cx + s * .1, cy + s * 1.3], [cx - s * .08, cy + s * 1.18], [cx + s * .1, cy + s * 1.3], [cx + s * .24, cy + s * 1.15]])
        elif tipo == 3:    # rayas de conteo
            for j in range(3):
                cv2.line(ov, (int(cx + j * s * .12), int(cy)), (int(cx + j * s * .12 - s * .2), int(cy + s * .35)), col, th, cv2.LINE_AA)
            continue
        elif tipo == 4:    # onda / subrayado
            u = np.linspace(0, 1, 14)
            pts = _chaikin(np.stack([cx + u * s * 1.4, cy + np.sin(u * rng.uniform(6, 14)) * s * .07], 1).astype(np.float32), 1)
        else:              # zigzag suelto
            pts = _chaikin(np.stack([cx + np.cumsum(rng.normal(s * .12, s * .1, 7)), cy + rng.normal(0, s * .3, 7)], 1).astype(np.float32), 2)
        cv2.polylines(ov, [pts.astype(np.int32)], False, col, th, cv2.LINE_AA)
    cv2.addWeighted(ov, al, frame, 1 - al, 0, frame)

def _pluma(frame, pts, col, th, alpha=1.0, presion=True, semilla=0):
    """Línea de pluma: el grosor sube y baja a lo largo del trazo y adelgaza en la punta."""
    n = len(pts)
    if n < 2:
        return
    x0, y0 = np.floor(pts.min(0) - th * 3 - 4).astype(int)
    x1, y1 = np.ceil(pts.max(0) + th * 3 + 4).astype(int)
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    q = pts - np.float32([x0, y0])
    for j in range(n - 1):
        u = j / max(n - 1, 1)
        g = th * (.72 + .34 * np.sin(u * 7.3 + semilla) + .2 * np.sin(u * 17)) if presion else th
        g *= min(1.0, (1 - u) * 9 + .35)
        cv2.line(m, (int(q[j, 0] * 8), int(q[j, 1] * 8)), (int(q[j + 1, 0] * 8), int(q[j + 1, 1] * 8)), 255, max(1, int(round(g))), cv2.LINE_AA, 3)
    a = (m.astype(np.float32) * (alpha / 255))[..., None]
    roi = frame[y0:y1, x0:x1]
    roi[:] = (roi * (1 - a) + np.float32(col) * a).astype(np.uint8)

def _curva(tipo, rng, w, h):
    """Puntos (alrededor de 0,0) de un trazo de anotación hecho a mano."""
    if tipo == "circulo":                                # vuelta y un poco más, que no cierra exacto
        a0, vuelta = rng.uniform(-2.5, -2.1), rng.uniform(1.1, 1.22) * 2 * np.pi
        u = np.linspace(0, 1, 90)
        r = 1 + .05 * np.sin(u * 5 + rng.uniform(0, 6)) + u * rng.uniform(.03, .1)
        return np.stack([np.cos(a0 + u * vuelta) * r * w / 2, np.sin(a0 + u * vuelta) * r * h / 2], 1)
    if tipo == "tacha":                                  # ida y vuelta sobre la palabra
        ida, vta = np.linspace(-.5, .5, 26), np.linspace(.47, -.38, 22)
        y = np.concatenate([np.linspace(.12, -.16, 26), np.linspace(-.05, .2, 22)]) * h
        x = np.concatenate([ida, vta]) * w
        return np.stack([x, y + np.sin(np.linspace(0, 9, 48)) * h * .035], 1)
    if tipo == "flecha":
        u = np.linspace(0, 1, 34)
        c = np.stack([(u - .5) * w, (u - .5) * h + np.sin(u * np.pi) * w * .16], 1)
        d = c[-1] - c[-6]
        d = d / max(np.hypot(*d), 1e-3) * np.hypot(w, h) * .17
        R_ = lambda a: np.array([d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a)])
        return np.concatenate([c, [c[-1] - R_(.55)], [c[-1]], [c[-1] - R_(-.55)]])
    u = np.linspace(0, 1, 30)                            # subraya
    return np.stack([(u - .5) * w, np.sin(u * 8 + rng.uniform(0, 3)) * h * .12 - u * h * .3], 1)

def jw_trazo(frame, g, lf, W, H, seed, R):
    """Anotación de pluma sobre la toma: "circulo" (encierra), "tacha", "subraya", "flecha" o "puntos" (camino propio).
    x, y (centro; fijo o [desde, hasta] para seguir algo que se mueve) · w, h en fracción del ancho/alto del cuadro ·
    frames: cuadros que tarda en trazarse (10) · grosor px · color · fade_out · hierve: true (tiembla cada 2 cuadros)
    puntos: [[x, y], ...] en fracción del cuadro (contorno de una persona, por ejemplo)."""
    lf2 = lf // 2 * 2
    dur = g.get("dur", 10 ** 6)
    q = PE.clamp(lf / max(dur - 1, 1)) if dur < 10 ** 6 else 0
    al = g.get("opacity", 1.0)
    fo = g.get("fade_out", 0)
    if fo and lf >= dur - fo:
        al *= max(0.0, (dur - lf) / (fo + 1))
    tipo = g.get("tipo", "circulo")
    if tipo != "puntos":                                 # prohibido marcar con rayas: ni encerrar, ni tachar, ni subrayar, ni flecha
        return
    base = _rng("trazo", g.get("seed", 0), tipo)
    if tipo == "puntos":
        c = np.float32(g["puntos"]) * [W, H]
    else:
        c = _curva(tipo, base, g.get("w", .3) * W, g.get("h", .1) * H).astype(np.float32)
        a = np.radians(g.get("giro", 0))
        c = c @ np.float32([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        c += np.float32([PE.kf(g.get("x", .5), q) * W, PE.kf(g.get("y", .5), q) * H])
    c = _chaikin(np.float32(c), 1)
    if g.get("hierve", True):
        r = _rng("hierve", g.get("seed", 0), lf2)
        n = len(c)
        amp = g.get("temblor", .0016) * _U(W, H)
        k = max(n // 9, 2)
        ruido = np.stack([np.interp(np.arange(n), np.linspace(0, n - 1, k), r.normal(0, amp, k)) for _ in range(2)], 1)
        c = c + ruido.astype(np.float32)
    p = 1.0 if g.get("frames", 10) <= 0 else PE.EASE["inout"](PE.clamp((lf2 + 2) / g.get("frames", 10)))
    c = c[:max(2, int(len(c) * p))]
    borra = g.get("borra", 0)                            # el trazo se recoge por donde empezó
    if borra and lf >= dur - borra:
        c = c[int(len(c) * (lf - (dur - borra) + 1) / (borra + 1)):]
    _pluma(frame, c, _bgr(g.get("color", "#ffffff")), g.get("grosor", .0024) * _U(W, H) if g.get("grosor", .0024) < 1 else g["grosor"], al, semilla=g.get("seed", 0))

def jw_chispas(frame, g, lf, W, H, seed, R):
    """Estallido radial de rayitas: n rayas que salen del centro y se acortan en `frames` cuadros (a doses)."""
    n, fr = g.get("n", 26), g.get("frames", 10)
    lf2 = lf // 2 * 2
    if lf2 >= fr:
        return
    q = lf2 / fr
    rng = _rng(seed, "ch")
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    col = _bgr(g.get("color", "#ffffff"))
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi)
        r0 = (rng.uniform(.12, .5) + q * .55) * _U(W, H)
        ln = rng.uniform(.015, .11) * _U(W, H) * (1 - q) ** 1.5
        if ln < 2:
            continue
        p0 = (int(cx + np.cos(a) * r0), int(cy + np.sin(a) * r0))
        p1 = (int(cx + np.cos(a) * (r0 + ln)), int(cy + np.sin(a) * (r0 + ln)))
        cv2.line(frame, p0, p1, col, 1 if rng.random() < .7 else 2, cv2.LINE_AA)

# ----------------------------------------------------------------------------- GFX: palabra roja y columna
_CAP = {}

def _px_de_cap(cap_px, peso="Bold"):
    """px de fuente para que la altura de las mayúsculas mida cap_px (Montserrat: 0.70 em)."""
    if peso not in _CAP:
        b = PE.font(peso, 400).getbbox("H")
        _CAP[peso] = (b[3] - b[1]) / 400
    return int(round(cap_px / _CAP[peso]))

def _sans(texto, cap_px, color, peso="Bold", tracking=-0.02, glow=.16, glow_color=None):
    return PE.text_rgba(texto, _px_de_cap(cap_px, peso), peso, color, tracking, 0.0, glow, glow_color)

def jw_palabra(frame, g, lf, W, H, seed, R):
    """UNA palabra en mayúsculas, centrada, que cambia en seco.
    palabras: [[cuadro, "TEXTO"], ...] (cuadro relativo al inicio del gráfico; "" = nada)
    color "#f3380b" · cap .0344 (alto de mayúscula / H) · y .5 · modo "sola" | "acumula" (la frase crece hacia la derecha
    con el borde izquierdo fijo, como el subtítulo blanco del gancho) · peso · tracking · halo."""
    pal = g.get("palabras", [])
    act = [(f, w) for f, w in pal if f <= lf]
    if not act:
        return
    cap = g.get("cap", .0344) * _U(W, H)
    col = g.get("color", "#f3380b")
    kw = dict(peso=g.get("peso", "Bold"), tracking=g.get("tracking", -0.035), glow=g.get("halo", .16), glow_color=g.get("halo_color"))
    if g.get("modo") == "acumula":
        ult = max(j for j, (f, w) in enumerate(act) if w == "") + 1 if any(w == "" for _, w in act) else 0
        vis = [w for _, w in act[ult:]]
        if not vis:
            return
        todas = []
        for f, w in pal[ult:] if ult == 0 else pal[pal.index(act[ult]):]:
            if w == "":
                break
            todas.append(w)
        full = _sans(" ".join(todas), cap, col, **kw)
        part = _sans(" ".join(vis), cap, col, **kw)
        PE.blit(frame, part, g.get("x", .5) * W - full.shape[1] / 2, g.get("y", .666) * H, g.get("opacity", 1.0), anchor="l")
        return
    w = act[-1][1]
    if w:
        PE.blit(frame, _sans(w, cap, col, **kw), g.get("x", .5) * W, g.get("y", .5) * H, g.get("opacity", 1.0))

def jw_columna(frame, g, lf, W, H, seed, R):
    """Frase en columna: una palabra por renglón, centrada, renglones muy separados; aparece de arriba abajo.
    palabras: ["ES","LA",...] · entradas: cuadro de cada renglón (medido: 33,39,45,52,62,73,79)
    y0 .084 · paso .1385 · cap .0208 · color blanco con halo suave."""
    pal = g.get("palabras", [])
    ent = g.get("entradas") or [33 + int(j * 7.7) for j in range(len(pal))]
    cap = g.get("cap", .0208) * _U(W, H)
    for j, w in enumerate(pal):
        if lf >= ent[j]:
            im = _sans(w, cap, g.get("color", "#ffffff"), g.get("peso", "Bold"), g.get("tracking", -0.02), g.get("halo", .22), g.get("halo_color", "#ffffff"))
            PE.blit(frame, im, g.get("x", .5) * W, (g.get("y0", .084) + j * g.get("paso", .1385)) * H, g.get("opacity", 1.0))

# ----------------------------------------------------------------------------- escenas generadas
_cache = {}

TEXTO_DIARIO = ("hoy probé otra forma de pedirle las cosas a la máquina y por fin entendí por qué fallaba ayer "
                "lo anoto para no olvidarlo mañana vuelvo a intentar con un ejemplo más corto y una sola pregunta "
                "aprender es repetir con atención cada día una página aunque sea mala lo importante es volver "
                "la idea no era mía hasta que la escribí con mis palabras y la pude explicar sin mirar").split()

def _renglones(rng, n, por=6):
    out, k = [], int(rng.integers(0, len(TEXTO_DIARIO)))
    for _ in range(n):
        m = int(rng.integers(por - 2, por + 2))
        out.append(" ".join(TEXTO_DIARIO[(k + j) % len(TEXTO_DIARIO)] for j in range(m)))
        k += m
    return out

def _hoja(s, W, H):
    """Hoja manuscrita generada (más grande que el cuadro). Devuelve BGR uint8."""
    key = ("hoja", s.get("semilla", 1), s.get("papel", "#e8c7a6"), s.get("tinta", "#120c0a"), s.get("renglon", .075),
           s.get("fuente", "mano"), tuple(s.get("texto") or []), s.get("cuadricula", True), W, H)
    if key in _cache:
        return _cache[key]
    rng = _rng(key)
    PW, PH = int(W * 1.5), int(H * 1.5)
    papel = np.array(_bgr(s.get("papel", "#e8c7a6")), np.int16)
    base = np.empty((PH, PW, 3), np.uint8)
    n = cv2.GaussianBlur(rng.integers(0, 255, (PH // 4, PW // 4), dtype=np.uint8), (0, 0), 1.2)
    n = cv2.resize(n, (PW, PH)).astype(np.int16) - 128
    for c in range(3):
        base[..., c] = np.clip(papel[c] + n // 9, 0, 255)
    rg = int(s.get("renglon", .075) * _U(W, H))
    if s.get("cuadricula", True):
        gcol = tuple(int(v * .86) for v in papel)
        for y in range(rg // 2, PH, rg // 2):
            for x in range(0, PW, 14):
                cv2.line(base, (x, y), (x + 6, y), gcol, 1)
        for x in range(rg // 2, PW, rg // 2):
            for y in range(0, PH, 14):
                cv2.line(base, (x, y), (x, y + 6), gcol, 1)
    im = Image.fromarray(base)
    d = ImageDraw.Draw(im)
    f = _fnt(s.get("fuente", "mano"), int(rg * 1.05))
    tinta = tuple(_bgr(s.get("tinta", "#120c0a")))
    por = s.get("por", 5)
    if not _nat(W, H):                                   # hoja apaisada: renglones más largos para que la tinta llene el ancho
        por = max(por, int(round(por * (PW / float(rg)) / (.84375 / s.get("renglon", .075)) * 1.45)))   # 0.84375 = 1.5·1080/1920; ×1.45 llena el ancho
    lineas = s.get("texto") or _renglones(rng, PH // rg + 1, por)
    cy0 = PH // 2 - (len(lineas) * rg) // 2 if s.get("texto") else rg // 3
    for j, ln in enumerate(lineas):
        x = PW * .5 - f.getlength(ln) / 2 + rng.normal(0, rg * .25) if s.get("texto") else rng.normal(-rg * .4, rg * .3)
        d.text((x, cy0 + j * rg + rng.normal(0, rg * .04)), ln, font=f, fill=tinta)
    out = cv2.GaussianBlur(np.asarray(im), (0, 0), max(rg / 90, .6))      # tinta que sangra un poco
    _cache[key] = out
    return out

def _hoja_cuadro(s, i, dur, W, H):
    pg = _hoja(s, W, H)
    p = PE.EASE[s.get("ease", "linear")](PE.clamp(i / max(dur - 1, 1)))
    esc = PE.kf(s.get("zoom", [1.0, 1.03]), p)
    rot = PE.kf(s.get("giro", 0), p)
    px = PE.kf(s.get("pan_x", 0), p) * _UW(W, H)         # el paneo sigue al tamaño de la letra (en vertical: al cuadro)
    py = PE.kf(s.get("pan_y", 0), p) * _U(W, H)
    M = cv2.getRotationMatrix2D((pg.shape[1] / 2 + px, pg.shape[0] / 2 + py), rot, esc)
    M[0, 2] += W / 2 - (pg.shape[1] / 2 + px)
    M[1, 2] += H / 2 - (pg.shape[0] / 2 + py)
    return cv2.warpAffine(pg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

def jw_hojas(R, s, i, k):
    """Macro de hoja manuscrita. zoom [a,b] · giro (grados) · pan_x/pan_y [a,b] (fracción del cuadro) ·
    latigo [px0, px1] + latigo_ang (desenfoque direccional que decae o crece) · foco (0..1 fuerza del foco corto) ·
    texto: lista de renglones (si falta, se rellena con texto de diario) · renglon (alto / H) · papel · tinta · fringe px."""
    W, H = R.W, R.H
    f = _hoja_cuadro(s, i, s["dur"], W, H)
    lt = s.get("latigo")
    if lt:
        v = PE.kf(lt, PE.clamp(i / max(s["dur"] - 1, 1)))
        if v > 2:
            f = PE.dir_blur(f, int(v), s.get("latigo_ang", 90))
    if s.get("foco", .6) > 0:
        f = PE.tilt_dof(f, s.get("foco", .6) * 14, "y", s.get("foco_y", .55), s.get("foco_ancho", .3))
    fr = s.get("fringe", 3)
    if fr:                                                   # franja roja/cian de lente macro en los bordes de la tinta
        b, g_, r = cv2.split(f)
        f = cv2.merge([np.roll(b, fr, 1), g_, np.roll(r, -fr, 1)])
    return f

def jw_residuo(frame, g, lf, W, H, seed, R):
    """La tinta de la hoja anterior se queda encima del plano nuevo y se desvanece en `frames` cuadros (12).
    hoja: los mismos parámetros del plano jw_hojas anterior (se usa su último cuadro)."""
    n = g.get("frames", 12)
    if lf >= n:
        return
    s = dict(g.get("hoja", {}))
    key = ("res", repr(sorted((k_, repr(v)) for k_, v in s.items())), W, H)
    if key not in _cache:
        pg = _hoja_cuadro(s, s.get("dur", 1) - 1, s.get("dur", 1), W, H)
        _cache[key] = cv2.merge([255 - cv2.cvtColor(pg, cv2.COLOR_BGR2GRAY)] * 3)
        thr = int(255 - .55 * 255)
        _cache[key] = cv2.convertScaleAbs(cv2.subtract(_cache[key], (thr, thr, thr, 0)), alpha=2.2)
    a = (1 - lf / n) ** 1.3
    ink = cv2.convertScaleAbs(_cache[key], alpha=a)
    frame[:] = cv2.multiply(frame, cv2.bitwise_not(ink), scale=1 / 255)

def _fondo_rojo(W, H, c0, c1, cx=.5, cy=.3):
    key = ("fr", W, H, c0, c1, cx, cy)
    if key not in _cache:
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        d = np.sqrt(((xx / (W / 8) - cx) * 1.25) ** 2 + (yy / (H / 8) - cy) ** 2)
        t = np.clip(d / .95, 0, 1)[..., None] ** 1.2
        a, b = np.float32(_bgr(c0)), np.float32(_bgr(c1))
        _cache[key] = cv2.resize((a * (1 - t) + b * t).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    return _cache[key]

def _cuaderno_sprite(W, H, s):
    key = ("cu", W, H, s.get("semilla", 3), s.get("hoja", "#b39a62"), s.get("tinta_cuaderno", "#3b2c14"))
    if key in _cache:
        return _cache[key]
    rng = _rng(key)
    w, h = int(W * .62 * 1.3), int(H * .25 * 1.3)
    m = 26
    im = np.zeros((h + 2 * m, w + 2 * m, 4), np.uint8)
    sh = np.zeros(im.shape[:2], np.uint8)                                   # sombra hacia abajo-izquierda
    cv2.rectangle(sh, (m - 16, m + 14), (m + w - 10, m + h + 18), 150, -1)
    im[..., 3] = cv2.GaussianBlur(sh, (0, 0), 9)
    hoja = np.array(_bgr(s.get("hoja", "#b39a62")), np.float32)
    page = np.empty((h, w, 3), np.uint8)
    xs = np.abs(np.linspace(-1, 1, w, dtype=np.float32))
    luz = (1 - .22 * np.exp(-(xs / .06) ** 2) - .08 * xs)                  # canal central más oscuro
    page[:] = np.clip(hoja[None, None, :] * luz[None, :, None], 0, 255)
    pim = Image.fromarray(page)
    d = ImageDraw.Draw(pim)
    fz = max(int(h / 30), 10)
    f = _fnt("rapida", int(fz * 1.5))
    tinta = tuple(_bgr(s.get("tinta_cuaderno", "#3b2c14")))
    for lado in (0, 1):
        x0 = int(w * (.03 + lado * .5))
        for j, ln in enumerate(_renglones(rng, 26, 7)):
            if rng.random() < .08:
                continue
            d.text((x0 + rng.normal(0, 2), int(h * .04) + j * fz * 1.08), ln[:int(w * .44 / (fz * .36))], font=f, fill=tinta)
    page = np.asarray(pim)
    im[m:m + h, m:m + w, :3] = page
    im[m:m + h, m:m + w, 3] = 255
    cv2.rectangle(im, (m, m), (m + w - 1, m + h - 1), (60, 96, 120, 255), 2)   # canto
    cv2.line(im, (m + int(w * .22), m + h), (m + int(w * .215), m + h + 22), (20, 22, 60, 255), 3)   # listón
    _cache[key] = im
    return im

def jw_cuaderno(R, s, i, k):
    """Cuaderno abierto desde arriba sobre rojo. zoom [1, 1.10] (empuje lento) · destello: cuadros iniciales con
    golpe de escala y rojo encendido (2) · fondo ["#a42606", "#6c1202"] · y .50."""
    W, H = R.W, R.H
    c0, c1 = s.get("fondo", ["#a42606", "#6c1202"])
    f = _fondo_rojo(W, H, c0, c1, .5, .72).copy()
    p = PE.clamp(i / max(s["dur"] - 1, 1))
    z = PE.kf(s.get("zoom", [1.0, 1.10]), p) / 1.3
    ds = s.get("destello", 2)
    if i < ds:
        z *= .82 + .09 * i
    if _nat(W, H):
        sp = _cuaderno_sprite(W, H, s)
    else:                                                # horizontal: el cuaderno conserva su proporción y ocupa ~0.45 del alto
        hv = int(H * s.get("alto_h", 1.8))
        sp = _cuaderno_sprite(int(hv * 9 / 16.), hv, s)
    PE.blit(f, sp, W * .5, H * s.get("y", .50), 1.0, z)
    if i < ds:
        f = cv2.convertScaleAbs(f, alpha=1.5 - .2 * i, beta=18)
    return f

def jw_bajo_lampara(R, s, i, k):
    """Noche americana: una toma de día queda como escrita de noche bajo una lámpara. Deja una poza de luz y manda lo demás
    a negro ANTES del etalonaje, para que la sombra caiga por el rojo y no por el gris.
    src, in, speed · encuadre: cámara de la toma (como `cam`) · poza [x, y, rx, ry] en fracción del cuadro · fuerza 1.35 · resto .05"""
    W, H = R.W, R.H
    f = R.plate({"src": s["src"], "in": s.get("in", 0), "speed": s.get("speed", 1.0), "flip": s.get("flip"), "cam": s.get("encuadre", {})}, i, s["dur"])
    x, y, rx, ry = s.get("poza", [.5, .55, .5, .4])
    key = ("poza", W, H, x, y, rx, ry, s.get("fuerza", 1.35), s.get("resto", .05))
    if key not in _cache:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.sqrt(((xx / (W // 4) - x) / rx) ** 2 + ((yy / (H // 4) - y) / ry) ** 2)
        m = np.clip(1.12 - d, 0, 1) ** 1.35 * s.get("fuerza", 1.35) + s.get("resto", .05)
        m = cv2.resize(np.clip(m * 128, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)     # 128 = igual que la toma
        _cache[key] = cv2.merge([m] * 3)
    return cv2.multiply(f, _cache[key], scale=1 / 128)

def jw_negro(R, s, i, k):
    """Negro texturizado: base #0c0c0c con trama diagonal fina (±5 niveles)."""
    W, H = R.W, R.H
    key = ("neg", W, H, s.get("color", "#0c0c0c"))
    if key not in _cache:
        f = np.full((H, W, 3), _bgr(s.get("color", "#0c0c0c")), np.uint8)
        yy, xx = np.mgrid[0:H, 0:W]
        t = (((xx + yy) % 7 < 2) & ((xx - yy) % 7 < 3)).astype(np.uint8) * 7
        _cache[key] = cv2.add(f, cv2.merge([t, t, t]))
    return _cache[key].copy()

def jw_velocimetro(R, s, i, k):
    """Número digital que sube. valor [a, b] · rotulo "km/h" · y .5 · color "#efe9d2" · fondo ["#0a1a36", "#01030a"]
    · giro −4° · por_cuadro: cuadros que dura cada valor (1)."""
    W, H = R.W, R.H
    c0, c1 = s.get("fondo", ["#0b1d3c", "#01030a"])
    f = _fondo_rojo(W, H, c0, c1, .5, s.get("y", .5) - .05).copy()
    a, b = s.get("valor", [38, 59])
    pc = s.get("por_cuadro", 1)
    v = int(round(a + (b - a) * (i // pc * pc) / max(s["dur"] - 1, 1)))
    col = s.get("color", "#efe9d2")
    ly = np.zeros((H, W, 3), np.uint8)
    U = _U(W, H)
    num = PE.text_rgba(str(v), int(U * .30), "Medium", col, -0.03)
    PE.blit(ly, num, W * .5, H * s.get("y", .5))
    if i > 0:
        v0 = int(round(a + (b - a) * (max(i - 1, 0) // pc * pc) / max(s["dur"] - 1, 1)))
        if v0 != v:
            PE.blit(ly, PE.text_rgba(str(v0), int(U * .30), "Medium", "#5fa3c4", -0.03), W * .5, H * s.get("y", .5), .45)
    PE.blit(ly, PE.text_rgba(s.get("rotulo", "km/h"), int(U * .085), "Medium", col, -0.02), W * .5, H * s.get("y", .5) - .165 * U)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), s.get("giro", -4), 1.0)
    ly = cv2.GaussianBlur(cv2.warpAffine(ly, M, (W, H)), (0, 0), 1.6)
    return cv2.add(f, ly)

def jw_barras(R, s, i, k):
    """Barrido abstracto de barras verticales desenfocadas. colores: lista hex · vel: px por cuadro · borroso: sigma px."""
    W, H = R.W, R.H
    cols = s.get("colores", ["#8a7a5c", "#c98a2c", "#e09a2e", "#7d2012", "#a39678", "#3b3026"])
    key = ("bar", W, tuple(cols), s.get("semilla", 5), s.get("borroso", 28))
    if key not in _cache:
        rng = _rng(key)
        strip = np.zeros((1, W * 4, 3), np.uint8)
        x = 0
        while x < W * 4:
            w = int(rng.uniform(.06, .3) * W)
            strip[0, x:x + w] = _bgr(cols[int(rng.integers(0, len(cols)))])
            x += w
        _cache[key] = cv2.GaussianBlur(strip, (0, 0), s.get("borroso", 28), sigmaY=.1)
    st = _cache[key]
    off = int(abs(s.get("vel", 60)) * i) % (W * 3)
    f = cv2.resize(st[:, off:off + W], (W, H), interpolation=cv2.INTER_NEAREST)
    rng = _rng(k, i // 2, "ln")
    if s.get("rayas", True):                                                 # rayas verticales oscuras que saltan
        for _ in range(2):
            x = int(rng.uniform(.1, .9) * W)
            cv2.line(f, (x, 0), (x + int(rng.normal(0, 12)), H), (30, 26, 24), int(rng.integers(2, 9)), cv2.LINE_AA)
        f = cv2.GaussianBlur(f, (0, 0), 5)
    return f

# ----------------------------------------------------------------------------- POST
def jw_vineta(frame, p, i, s, R):
    """Viñeta elíptica sobre negro: x .5 · y .56 · rx .40 (de W) · ry .17 (de H) · suave .5."""
    W, H = R.W, R.H
    key = ("vin", W, H, p.get("x", .5), p.get("y", .56), p.get("rx", .40), p.get("ry", .17), p.get("suave", .5))
    if key not in _cache:
        m = np.zeros((H // 4, W // 4), np.uint8)
        rx, ry = p.get("rx", .40) * W, p.get("ry", .17) * H
        if not _nat(W, H):                               # la elipse conserva su proporción (1.32:1) y cubre ~0.8 del alto
            rx, ry = p.get("rx", .40) * _UW(W, H) * 1.6, p.get("ry", .17) * _U(W, H) * 1.6
        cv2.ellipse(m, (int(p.get("x", .5) * W / 4), int(p.get("y", .56) * H / 4)), (int(rx / 4), int(ry / 4)), 0, 0, 360, 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), p.get("suave", .5) * rx / 4 * .35)
        _cache[key] = cv2.merge([cv2.resize(m, (W, H))] * 3)
    return cv2.multiply(frame, _cache[key], scale=1 / 255)

def jw_falla(frame, p, i, s, R):
    """Falla de color por cuadro. sec: lista de modos por cuadro desde `start`:
    "estirado" (una franja estirada a todo el alto), "falso" (falso color: giro de tono + contraste),
    "banda" (barra horizontal brillante sobre negro), "rojo" (todo a rojo), "" (sin efecto)."""
    sec = p.get("sec", ["estirado", "falso", "banda"])
    j = i - p.get("start", 0)
    modo = sec[min(j, len(sec) - 1)]
    H, W = frame.shape[:2]
    rng = _rng(p.get("seed", 1), j)
    if modo == "estirado":
        y = int(rng.uniform(.2, .8) * H)
        band = cv2.GaussianBlur(frame[y:y + 6], (0, 0), 6)
        return cv2.resize(band, (W, H), interpolation=cv2.INTER_LINEAR)
    if modo == "falso":
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hsv[..., 0] = (hsv[..., 0].astype(np.int16) + int(p.get("tono", 45 + 35 * (j % 2)))) % 180
        hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1.6, beta=40)
        hsv[..., 2] = cv2.convertScaleAbs(hsv[..., 2], alpha=1.9, beta=10)
        return cv2.GaussianBlur(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), (0, 0), 3)
    if modo == "banda":
        f = np.zeros_like(frame)
        y = int(rng.uniform(.3, .6) * H)
        c = _bgr(p.get("banda", ["#dfe36a", "#ff8a3a", "#7ad0ff"][j % 3]))
        cv2.rectangle(f, (0, y), (W, y + int(H * .06)), c, -1)
        return cv2.GaussianBlur(f, (0, 0), 18)
    if modo == "rojo":
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.merge([g // 8, g // 6, cv2.convertScaleAbs(g, alpha=1.4, beta=30)])
    return frame

def jw_tinta(frame, p, i, s, R):
    """Negativo de color: la luz se vuelve tinta sobre papel de color. papel "#d8430f" · tinta "#160402"."""
    key = ("tinta", p.get("papel", "#d8430f"), p.get("tinta", "#160402"))
    if key not in _cache:
        a = np.clip((np.arange(256, dtype=np.float32) - 24) / 170, 0, 1)[:, None]
        _cache[key] = (np.float32(_bgr(key[1])) * (1 - a) + np.float32(_bgr(key[2])) * a).astype(np.uint8).reshape(256, 1, 3)
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.LUT(cv2.merge([g, g, g]), _cache[key])

def jw_halacion(frame, p, i, s, R):
    """Halación: las altas luces sangran en rojo-naranja. fuerza .5 · umbral 170 · radio 10 (a 1/4 de resolución)."""
    H, W = frame.shape[:2]
    sm = cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    hl = cv2.GaussianBlur(cv2.subtract(g, int(p.get("umbral", 170))), (0, 0), p.get("radio", 10))
    k = p.get("fuerza", .5) * 3
    halo = cv2.merge([cv2.convertScaleAbs(hl, alpha=k * .08), cv2.convertScaleAbs(hl, alpha=k * .38), cv2.convertScaleAbs(hl, alpha=k)])
    return cv2.add(frame, cv2.resize(halo, (W, H)))

SHOTS = {"jw_cuaderno": jw_cuaderno, "jw_bajo_lampara": jw_bajo_lampara, "jw_hojas": jw_hojas, "jw_negro": jw_negro, "jw_velocimetro": jw_velocimetro, "jw_barras": jw_barras}
GFX = {"jw_palabra": jw_palabra, "jw_columna": jw_columna, "jw_manuscrita": jw_manuscrita, "jw_firma": jw_firma,
       "jw_garabatos": jw_garabatos, "jw_trazo": jw_trazo, "jw_chispas": jw_chispas, "jw_residuo": jw_residuo}
TRANS = {}
POST = {"jw_vineta": jw_vineta, "jw_falla": jw_falla, "jw_tinta": jw_tinta, "jw_halacion": jw_halacion}
