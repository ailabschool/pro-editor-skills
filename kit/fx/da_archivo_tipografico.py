"""da_archivo_tipografico: montaje «documental de archivo tipográfico» (refs. DfhzVs8q9NH y DgLsl-oOTR_).

Escenas (SHOTS):
  da_plano      material de archivo con virado por plano (LUT sobre luma, con rampa entre virados), desenfoque,
                barrido, empuje y niveles crema (blanco #fbece0, negro #1b1718)
                Con "mate" (PNG del sujeto) la foto fija se separa en capas: paralaje 2.5D y textos DETRÁS de la gente
  da_recorte    persona recortada (con "mate" propio o MediaPipe) sobre color liso (rojo / crema / blanco) que sube desde
                abajo, con golpe de acercamiento y textos gigantes DETRÁS del sujeto (frase cursiva, palabra serif gigante)
  da_letrero    tarjeta de título de archivo: muro de ladrillo + letras metálicas con relieve, dibujado por código
  da_tv         persona dentro de un televisor CRT sobre mueble oscuro (vidrio curvo, reflejo, líneas, encendido)
  da_documento  página de ensayo escaneada a pantalla completa con título que se resalta en rojo
Gráficos (GFX):
  da_palabras   línea de tiempo de palabras: una (o 2–3) por golpe, cada una con estilo tipográfico, tamaño y posición
  da_numero     número enorme en serif que se completa dígito a dígito («19» → «195» → «1956»)
  da_esquinas   4 etiquetas pequeñas en las esquinas (HUD de archivo)
  da_logo       palabra blanca grande con brillo sobre el plano (sustituye logotipos; siempre palabra genérica)
Todo uint8 + OpenCV. PE lo inyecta el cargador. Marca propia: clave raíz del EDL "da_estilo": {"acento": "#ff7a1a", "sans": "Montserrat"}.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(_KIT, "fonts")
MODELS = os.environ.get("DA_MODELS") or next((p for p in (os.path.join(os.path.dirname(_KIT), "models"), os.path.join(_KIT, "models"),
                                                           "/home/claude/tools/models") if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), "")
CREMA, ROJO_TXT, NEGRO = "#fbece0", "#f83e21", "#1b1718"

# ----------------------------------------------------------------------------- virados (posición de luma -> color)
VIRADOS = {
    "bn":        [[0, "#000000"], [1, "#ffffff"]],
    "rojo":      [[0, "#150203"], [.3, "#6a0406"], [.6, "#b80406"], [.85, "#dc0507"], [1, "#ea0a0e"]],
    "oro":       [[0, "#0c0603"], [.3, "#46300f"], [.5, "#6b4c1c"], [.7, "#90672a"], [1, "#f0c060"]],
    "menta":     [[0, "#0a0508"], [.3, "#4a2d31"], [.55, "#766d62"], [.8, "#9fbe98"], [1, "#d2f0c8"]],
    "rosa":      [[0, "#55182a"], [.5, "#9b4e66"], [1, "#dcc0a8"]],
    "frio":      [[0, "#000000"], [.4, "#151424"], [.7, "#a07274"], [1, "#e6a0c8"]],
    "gris_lavado": [[0, "#241c1c"], [.5, "#8e827c"], [1, "#d6c2b8"]],
    "sepia":     [[0, "#0a0604"], [.5, "#8a705a"], [1, "#fff0dc"]],
    "naranja":   [[0, "#140802"], [.5, "#b44e0a"], [1, "#ff7a1a"]],
    "tv_calido": [[0, "#0a0604"], [.5, "#9a6a40"], [1, "#ffe2b4"]],
    "sujeto_rojo": [[0, "#2c0606"], [.45, "#b0140c"], [.8, "#f04a22"], [1, "#ff8a50"]],
}
_LUT = {}
def _lut(v):
    """v: nombre de VIRADOS, lista de stops, o 'color' (None = sin LUT)."""
    if v in (None, "color"):
        return None
    key = v if isinstance(v, str) else str(v)
    if key not in _LUT:
        _LUT[key] = PE.build_lut(VIRADOS[v] if isinstance(v, str) else v).reshape(256, 1, 3)
    return _LUT[key]

def virar(img, v, sat=.8):
    """Aplica un virado. 'color' conserva el color de la fuente con saturación `sat`."""
    if v in (None, "color"):
        if sat == 1:
            return img
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return cv2.addWeighted(img, sat, cv2.merge([g, g, g]), 1 - sat, 0)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.LUT(cv2.merge([g, g, g]), _lut(v))

def virado_rampa(img, spec, i):
    """spec: nombre | lista de stops | rampa [[cuadro, nombre], ...] (se funde entre claves: b/n -> rosa -> rojo)."""
    es_rampa = isinstance(spec, list) and spec and isinstance(spec[0], list) and isinstance(spec[0][1], str) and not spec[0][1].startswith("#")
    if not es_rampa:
        return virar(img, spec)
    ks = spec
    if i <= ks[0][0]:
        return virar(img, ks[0][1])
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if a <= i < b:
            t = (i - a) / float(b - a)
            return cv2.addWeighted(virar(img, va), 1 - t, virar(img, vb), t, 0)
    return virar(img, ks[-1][1])

_NIV = {}
def niveles(f, blanco=CREMA, negro=NEGRO):
    """Punto blanco crema y negro levantado (firma del look: nada llega a blanco puro)."""
    key = (blanco, negro)
    if key not in _NIV:
        hi, lo = np.array(PE.hex2bgr(blanco), np.float32), np.array(PE.hex2bgr(negro), np.float32)
        x = np.arange(256, dtype=np.float32)[:, None] / 255
        _NIV[key] = (lo[None] + x * (hi - lo)[None]).clip(0, 255).astype(np.uint8).reshape(256, 1, 3)
    return cv2.LUT(f, _NIV[key])

def _kf(v, i, n):
    """número | [a, b] (lineal en el plano) | [[cuadro, valor], ...]."""
    if isinstance(v, (int, float)):
        return float(v)
    if v and isinstance(v[0], (list, tuple)):
        return float(np.interp(i, [k[0] for k in v], [k[1] for k in v]))
    return float(v[0] + (v[1] - v[0]) * min(max(i / max(n - 1, 1), 0), 1))

def _frame(R, s, i):
    src = s.get("src")
    if src in (None, "black"):
        return np.full((R.H, R.W, 3), PE.hex2bgr(s.get("color", "#000000")), np.uint8)
    return R.source(src).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))

def _cover(im, W, H, s=1.0, ox=0.0, oy=0.0):
    h, w = im.shape[:2]
    k = max(W / w, H / h) * s
    M = np.float32([[k, 0, W / 2 - k * w / 2 + ox * W], [0, k, H / 2 - k * h / 2 + oy * H]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

def _grano(f, i, amt, big=2):
    if amt <= 0:
        return f
    H, W = f.shape[:2]
    rng = np.random.default_rng(1000 + i % 12)
    n = rng.integers(0, 255, (H // big, W // big), np.uint8)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(f, 1, cv2.merge([n, n, n]), amt, -127 * amt)

# ----------------------------------------------------------------------------- tipografía mezclada
def _estilo_marca(R):
    return (getattr(R, "e", None) or {}).get("da_estilo", {}) if R is not None else {}

# estilo -> (archivo, ejes variables, tracking em, mayúsculas, color por defecto)
ESTILOS = {
    "sans":          ("Inter-var.ttf", {"wght": 450}, -0.035, False, CREMA),
    "sans_negra":    ("Inter-var.ttf", {"wght": 700}, -0.045, False, CREMA),
    "sans_cursiva":  ("Inter-Italic-var.ttf", {"wght": 700}, -0.04, False, CREMA),
    "roja":          ("Inter-Italic-var.ttf", {"wght": 700}, -0.04, False, ROJO_TXT),
    "roja_fina":     ("Inter-var.ttf", {"wght": 450}, -0.035, False, ROJO_TXT),
    "serif":         ("InstrumentSerif-Regular.ttf", None, -0.03, False, CREMA),
    "serif_cursiva": ("InstrumentSerif-Italic.ttf", None, -0.03, False, CREMA),
    "serif_negra":   ("PlayfairDisplay-var.ttf", {"wght": 800}, -0.04, False, CREMA),
    "serif_titulo":  ("PlayfairDisplay-var.ttf", {"wght": 520}, -0.045, False, CREMA),
    "serif_roja":    ("InstrumentSerif-Regular.ttf", None, -0.03, False, ROJO_TXT),
    "versalitas":    ("InstrumentSerif-Regular.ttf", None, 0.10, True, CREMA),
    "espaciada":     ("Inter-var.ttf", {"wght": 600}, 0.32, True, CREMA),
    "romana":        ("sis/LiberationSerif-Regular.ttf", None, -0.055, False, CREMA),
    "romana_roja":   ("sis/LiberationSerif-Regular.ttf", None, -0.055, False, ROJO_TXT),
    "roja_gigante":  ("Inter-var.ttf", {"wght": 660}, -0.06, False, ROJO_TXT),
    "etiqueta":      ("Inter-var.ttf", {"wght": 700}, -0.01, True, CREMA),
    "logo":          ("Inter-var.ttf", {"wght": 800}, 0.16, True, "#ffffff"),
}
_FC, _TC = {}, {}
def _font(est, px, R=None):
    marca = _estilo_marca(R)
    fn, axes, tr, up, col = ESTILOS.get(est, ESTILOS["sans"])
    if marca.get("sans") == "Montserrat" and fn.startswith("Inter"):
        w = (axes or {}).get("wght", 500)
        fn, axes = ("Montserrat-Bold.ttf" if w >= 650 else "Montserrat-Medium.ttf"), None
    key = (fn, str(axes), px)
    if key not in _FC:
        f = ImageFont.truetype(os.path.join(FONTS, fn), px)
        if axes:
            try:
                names = [a["name"] if isinstance(a["name"], str) else a["name"].decode() for a in f.get_variation_axes()]
                vals = []
                for a, nm in zip(f.get_variation_axes(), names):
                    low = nm.lower()
                    vals.append(axes["wght"] if "weight" in low or low == "wght" else (min(max(px, a["minimum"]), a["maximum"]) if "optical" in low or low == "opsz" else a["default"]))
                f.set_variation_by_axes(vals)
            except Exception:
                pass
        _FC[key] = f
    return _FC[key]

def texto(t, px, est="sans", color=None, brillo=.5, R=None, tracking=None, cursiva_falsa=False):
    """BGRA del texto en un estilo de ESTILOS, con halo suave (brillo 0–1)."""
    marca = _estilo_marca(R)
    fn, axes, tr, up, col = ESTILOS.get(est, ESTILOS["sans"])
    color = color or (marca.get("acento") if col == ROJO_TXT and marca.get("acento") else col)
    tr = tr if tracking is None else tracking
    px = max(int(px), 6)
    key = (t, px, est, color, brillo, tr, marca.get("sans"))
    if key in _TC:
        return _TC[key]
    if up:
        t = t.upper()
    f = _font(est, px, R)
    slant = marca.get("sans") == "Montserrat" and "Italic" in fn      # Montserrat no trae cursiva en el kit: se inclina
    feats = ["lnum"] if "Playfair" in fn else None       # cifras alineadas (necesita libraqm; sin ella PIL lo ignora)
    try:
        f.getlength("1", features=feats)
    except Exception:
        feats = None
    xs, x = [], 0.0
    for ch in t:
        xs.append(x)
        x += f.getlength(ch, features=feats) + tr * px
    asc, desc = f.getmetrics()
    pad = int(px * .5) + 6
    im = Image.new("L", (int(x) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(t, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255, features=feats)
    a = np.asarray(im, np.uint8)
    if slant:
        hh = a.shape[0]
        a = cv2.warpAffine(a, np.float32([[1, -0.2, 0.2 * hh / 2], [0, 1, 0]]), (a.shape[1], hh))
    al = a
    if brillo > 0:
        g = cv2.GaussianBlur(a, (0, 0), max(px * .16, 1.5))
        al = cv2.max(a, cv2.convertScaleAbs(g, alpha=brillo * 1.1))
    out = np.empty(a.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color)
    out[..., 3] = al
    _TC[key] = out
    return out

_SC = {}
def _sombra(rgba, px):
    """Mancha oscura y blanda del mismo texto: lo separa de un fondo claro o cargado sin que se note como sombra."""
    if id(rgba) not in _SC:
        a = cv2.GaussianBlur(cv2.dilate((rgba[..., 3] > 200).astype(np.uint8) * 255, np.ones((3, 3), np.uint8)), (0, 0), max(px * .16, 2))
        out = np.zeros_like(rgba)
        out[..., :3] = (10, 8, 12)
        out[..., 3] = cv2.convertScaleAbs(a, alpha=1.5)
        _SC[id(rgba)] = (out, rgba)                      # se guarda también el original: su id no se puede reciclar
    return _SC[id(rgba)][0]

def pegar(dst, rgba, cx, cy, alpha=1.0, blur=0.0, anchor="c"):
    """Pega BGRA centrado (o anclado a la izquierda). blur>0 desenfoca el alfa (entrada por desenfoque)."""
    if alpha <= 0:
        return
    if blur > .3:
        rgba = rgba.copy()
        rgba[..., 3] = cv2.GaussianBlur(rgba[..., 3], (0, 0), blur)
    PE.blit(dst, rgba, cx, cy, alpha=alpha, anchor=anchor)

def _entrada(ent, lf):
    """-> (alfa, desenfoque px relativo a tamaño). corte | fundido (3 cuadros) | desenfoque (5 cuadros)."""
    if ent == "fundido":
        return min(1.0, (lf + 1) / 3.0), 0.0
    if ent == "desenfoque":
        t = min(1.0, (lf + 1) / 5.0)
        return t, (1 - t) * .12
    return 1.0, 0.0

def _nat(W, H):
    """El estilo se midió en 16:9: ahí los tamaños son fracción del alto. En vertical y cuadrado, del lado corto."""
    return PE.fmt(W, H) == "h"

def _cabe(im, x, px, W, anchor="c"):
    """(solo fuera de 16:9) reduce el texto si no cabe a lo ancho y lo recorre para que no se salga del cuadro."""
    pad = int(px * .5) + 6
    ink = im.shape[1] - 2 * pad
    if ink > .94 * W:
        im = PE.fit_w(im, int(im.shape[1] * .94 * W / ink))
        ink = .94 * W
    if anchor == "c":
        x = min(max(x, .03 * W + ink / 2), .97 * W - ink / 2)
    return im, x

def _dibuja_item(f, it, lf, W, H, R, pos=None):
    partes = it.get("partes") or [it]
    a, b = _entrada(it.get("ent", "corte"), lf)
    a *= it.get("alpha", 1.0)
    nat = _nat(W, H)
    U = H if nat else PE.corto(W, H)
    x0, y0 = pos or (it.get("x", .5) * W, it.get("y", .5) * H)
    if it.get("mancha"):                     # penumbra amplia y blanda detrás de la palabra (0–1): sobre fondo claro
        an = max(texto(p["t"], int(p.get("size", it.get("size", .04)) * U), p.get("e", it.get("e", "sans")), None, 0, R).shape[1] for p in partes)
        q = np.zeros((H // 8 + 1, W // 8 + 1), np.uint8)
        cv2.ellipse(q, (int(x0 / 8), int(y0 / 8)), (int(an * .5 / 8), int(U * .085 / 8)), 0, 0, 360, 255, -1)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), U * .045 / 8), (W, H), interpolation=cv2.INTER_LINEAR)
        q = cv2.bitwise_not(cv2.convertScaleAbs(q, alpha=it["mancha"] * a))
        f[:] = cv2.multiply(f, cv2.merge([q, q, q]), scale=1 / 255.)
    for p in partes:
        size = p.get("size", it.get("size", .04))
        px = int(size * U)
        bri = p.get("brillo", it.get("brillo", .5))
        im = texto(p["t"], px, p.get("e", it.get("e", "sans")), p.get("color", it.get("color")), bri, R)
        som = it.get("sombra", .6 if bri > 0 and not it.get("detras") else 0)
        base = im
        if nat:
            x = (it.get("x", .5) + p.get("dx", 0)) * W if p is not it else it.get("x", .5) * W
            y = (it.get("y", .5) + p.get("dy", 0)) * H if p is not it else it.get("y", .5) * H
        else:                                # los desfases de las partes siguen al tamaño del texto, no al cuadro
            x = x0 + (p.get("dx", 0) * U * 16 / 9. if p is not it else 0)
            y = y0 + (p.get("dy", 0) * U if p is not it else 0)
            im, x = _cabe(im, x, px, W, p.get("anchor", it.get("anchor", "c")))
        if som and im is base:
            pegar(f, _sombra(im, px), x, y + px * .03, a * som, b * px, p.get("anchor", it.get("anchor", "c")))
        pegar(f, im, x, y, a, b * px, p.get("anchor", it.get("anchor", "c")))

def _filas(g, items, W, H, R):
    """(solo fuera de 16:9) Las filas que se suman con "mas" y ya no caben a lo ancho se reparten en renglones centrados.
    -> {id(item): (x, y)} con la posición nueva; el reparto se calcula con la fila completa para que no brinque."""
    key = "_filas_%dx%d" % (W, H)
    if key in g:
        return g[key]
    U, out, runs = PE.corto(W, H), {}, []
    for it in items:
        if it.get("fin"):
            continue
        if it.get("mas") and runs:
            runs[-1].append(it)
        else:
            runs.append([it])
    for run in runs:
        if len(run) < 2 or any(it.get("partes") for it in run):
            continue
        bx = []
        for it in run:
            px = int(it.get("size", .04) * U)
            im = texto(it["t"], px, it.get("e", "sans"), it.get("color"), it.get("brillo", .5), R)
            bx.append([it.get("x", .5) * W, it.get("y", .5) * H, im.shape[1] - 2 * (int(px * .5) + 6), px])
        mal = any(x - w / 2 < .03 * W or x + w / 2 > .97 * W for x, y, w, px in bx)
        for a in range(len(bx)):
            for b in range(a + 1, len(bx)):
                (xa, ya, wa, pa), (xb, yb, wb, pb) = bx[a], bx[b]
                if abs(xa - xb) < (wa + wb) / 2 + .2 * min(pa, pb) and abs(ya - yb) < (pa + pb) * .45:
                    mal = True
        if not mal:
            continue
        pm = max(b[3] for b in bx)
        gap, maxw, lines = .3 * pm, .86 * W, [[]]
        for k, b in enumerate(bx):
            wl = sum(bx[j][2] for j in lines[-1]) + gap * len(lines[-1])
            if lines[-1] and wl + b[2] > maxw:
                lines.append([])
            lines[-1].append(k)
        tot = max(sum(bx[j][2] for j in ln) + gap * (len(ln) - 1) for ln in lines)
        cxm = min(max(sum(b[0] for b in bx) / len(bx), .05 * W + tot / 2), .95 * W - tot / 2) if len(lines) == 1 else .5 * W
        cym = sum(b[1] for b in bx) / len(bx)
        for r, ln in enumerate(lines):
            wl = sum(bx[j][2] for j in ln) + gap * (len(ln) - 1)
            x = cxm - wl / 2
            for j in ln:
                out[id(run[j])] = (x + bx[j][2] / 2, cym + (r - (len(lines) - 1) / 2.) * 1.28 * pm)
                x += bx[j][2] + gap
    g[key] = out
    return out

def da_palabras(frame, g, lf, W, H, seed, R):
    """items: [{"f": cuadro, "t": "palabra", "e": estilo, "size": .04, "x": .5, "y": .5, "ent": "corte", "mas": true}]
    Cada item borra al anterior salvo "mas": true (se suma a la fila: «era · una · sola»). {"f": N, "fin": true} limpia."""
    items = sorted(g["items"], key=lambda it: it["f"])
    vis = []
    for it in items:
        if it["f"] > lf:
            break
        if it.get("fin"):
            vis = []
        elif it.get("mas"):
            vis.append(it)
        else:
            vis = [it]
    pos = {} if _nat(W, H) else _filas(g, items, W, H, R)
    for it in vis:
        _dibuja_item(frame, it, lf - it["f"], W, H, R, pos.get(id(it)))

def da_numero(frame, g, lf, W, H, seed, R):
    """Número que se completa: {"text": "1956", "inicial": 2, "pasos": [0, 5, 10], "size": .2}. Siempre centrado."""
    t, pasos = g["text"], g.get("pasos", [0, 5, 10])
    n = g.get("inicial", 2) - 1
    for p in pasos:
        if lf >= p:
            n += 1
    if n < g.get("inicial", 2):
        return
    px = int(g.get("size", .2) * (H if _nat(W, H) else PE.corto(W, H)))
    im = texto(t[:min(n, len(t))], px, g.get("e", "serif_negra"), g.get("color"), g.get("brillo", .45), R)
    x = g.get("x", .5) * W
    if not _nat(W, H):                       # el número completo debe caber: se mide con todos los dígitos
        full = texto(t, px, g.get("e", "serif_negra"), g.get("color"), g.get("brillo", .45), R)
        k = min(1.0, .9 * W / max(full.shape[1] - 2 * (int(px * .5) + 6), 1))
        if k < 1:
            im = PE.fit_w(im, int(im.shape[1] * k))
    pegar(frame, im, x, g.get("y", .5) * H, 1.0)

def da_esquinas(frame, g, lf, W, H, seed, R):
    """4 etiquetas en esquinas: {"textos": ["ARCHIVO", "ROLLO 03", "1956", "AI LAB"], "size": .027, "mx": .012, "my": .03}."""
    tx = g["textos"]
    px, mx, my = int(g.get("size", .027) * H), g.get("mx", .012) * W, g.get("my", .032) * H
    yb = H - my
    if not _nat(W, H):                       # vertical: letra por lado corto y dentro del área que no tapa la interfaz
        sx0, sy0, sx1, sy1 = PE.area_segura(W, H, texto=False)
        px = int(g.get("size", .027) * PE.corto(W, H) * 1.15)
        mx, my, yb = max(mx, sx0 * W), max(my, sy0 * H + px * .5), min(H - my, sy1 * H - px * .5)
    for k, t in enumerate(tx[:4]):
        if not t:
            continue
        im = texto(t, px, "etiqueta", g.get("color"), .15, R)
        w = im.shape[1]
        pad = int(px * .5) + 6
        x = mx - pad + w / 2 if k % 2 == 0 else W - mx + pad - w / 2
        y = my if k < 2 else yb
        pegar(frame, _sombra(im, px), x, y, .7)
        pegar(frame, im, x, y, g.get("alpha", .95))

def da_logo(frame, g, lf, W, H, seed, R):
    """Palabra blanca grande con brillo (en lugar de un logotipo). {"text": "FUTURO", "size": .12, "ent": "corte", "linea": true}."""
    nat = _nat(W, H)
    px = int(g.get("size", .12) * (H if nat else PE.corto(W, H)))
    a, b = _entrada(g.get("ent", "corte"), lf)
    im = texto(g["text"], px, g.get("e", "logo"), g.get("color", "#ffffff"), g.get("brillo", .8), R)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    if not nat:                              # la palabra-logo completa dentro del ancho (88 %)
        ink = im.shape[1] - 2 * (int(px * .5) + 6)
        if ink > .88 * W:
            kf = .88 * W / ink
            im, px = PE.fit_w(im, int(im.shape[1] * kf)), int(px * kf)
        im, cx = _cabe(im, cx, px, W)
    pegar(frame, im, cx, cy, a, b * px)
    if g.get("linea"):                       # trazo curvo que cruza la palabra (remate gráfico genérico)
        w = im.shape[1] * .5
        pts = np.array([[cx - w * .1 + t * w * 1.1, cy - px * .15 - (t ** 2.2) * px * .55] for t in np.linspace(0, 1, 40)], np.int32)
        ov = frame.copy()
        for j in range(len(pts) - 1):
            cv2.line(ov, tuple(pts[j]), tuple(pts[j + 1]), (255, 255, 255), max(1, int(px * .09 * (1 - j / 40))), cv2.LINE_AA)
        cv2.addWeighted(ov, a, frame, 1 - a, 0, frame)

# ----------------------------------------------------------------------------- planos
_CAPA = {}
def _capas(R, s, im):
    """Foto + mate -> (fondo con el hueco del sujeto rellenado, mate). Se calcula una vez por foto."""
    key = (s["src"], s["mate"])
    if key not in _CAPA:
        m = R.source(s["mate"]).frame(0)
        m = m[..., 0] if m.ndim == 3 else m
        if m.shape[:2] != im.shape[:2]:
            m = cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_AREA)
        h, w = im.shape[:2]
        k = 360.0 / max(h, w)                            # el relleno va chico y borroso: solo asoma unos pixeles en la orilla
        si = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        sm = cv2.dilate(cv2.resize(m, (si.shape[1], si.shape[0]), interpolation=cv2.INTER_AREA), np.ones((7, 7), np.uint8))
        rel = cv2.inpaint(si, (sm > 24).astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
        rel = cv2.resize(cv2.GaussianBlur(rel, (0, 0), 1.6), (w, h), interpolation=cv2.INTER_CUBIC)
        md = cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 3)
        a = cv2.merge([md, md, md])
        fondo = cv2.add(cv2.multiply(rel, a, scale=1 / 255), cv2.multiply(im, cv2.bitwise_not(a), scale=1 / 255))
        if len(_CAPA) > 8:
            _CAPA.clear()
        _CAPA[key] = (fondo, m)
    return _CAPA[key]

def _mezcla(a, b, m):
    """a donde m es blanco, b donde es negro."""
    q = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, q, scale=1 / 255), cv2.multiply(b, cv2.bitwise_not(q), scale=1 / 255))

def _luz(f, i, n, l):
    """Franja de luz que cruza el plano (una foto fija deja de verse quieta). {"x": [-.2, 1.2], "ancho": .22, "ang": 24,
    "fuerza": .5, "color": "#ffd9a0"}: solo aclara, y pega más en lo que ya brilla."""
    H, W = f.shape[:2]
    h, w = max(H // 8, 1), max(W // 8, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.tan(np.radians(l.get("ang", 24)))
    d = (xx / w - _kf(l.get("x", [-.2, 1.2]), i, n)) + (yy / h - .5) * t * H / W
    b = np.exp(-(d / (l.get("ancho", .22) / 2)) ** 2 * .7) * l.get("fuerza", .5)
    b = cv2.resize((b * 255).clip(0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    col = np.array(PE.hex2bgr(l.get("color", "#ffd9a0")), np.float32) / 255
    g = cv2.multiply(f, cv2.merge([cv2.convertScaleAbs(b, alpha=float(c)) for c in col]), scale=1 / 110)
    return cv2.add(f, g)

def _tono(f, s, i):
    hc = s.get("alto_contraste")
    if hc:                                   # foto de archivo quemada: blancos reventados
        f = cv2.convertScaleAbs(f, alpha=hc, beta=-(hc - 1) * s.get("pivote", 70))
    return virar(f, "color", s.get("sat", .8)) if s.get("virado") == "color" else virado_rampa(f, s.get("virado", "bn"), i)

def _textos(f, s, i, R, detras):
    for t in s.get("textos", []):
        lf = i - t.get("start", 0)
        if bool(t.get("detras")) == detras and lf >= 0 and i < t.get("end", 10 ** 6):
            _dibuja_item(f, t, lf, R.W, R.H, R)

def da_plano(R, s, i, k):
    """Archivo con virado. Claves: src, in, speed, zoom [a,b], x, y, virado (nombre | rampa), sat, desenfoque [a,b] (px),
    barrido [[cuadro, px]...] (desenfoque horizontal), destello [cuadro, largo], alto_contraste, pivote, grano, niveles false.
    Foto fija: mate (PNG del sujeto), paralaje [a,b] (cuánto más crece el sujeto que el fondo), textos [{..., "detras": true}],
    luz {x, ancho, ang, fuerza, color}, respira (px de vaivén de la película; 1.6 en fotos, 0 en video)."""
    W, H, n = R.W, R.H, s["dur"]
    im = _frame(R, s, i)
    z, ox, oy = _kf(s.get("zoom", [1.0, 1.04]), i, n), _kf(s.get("x", 0), i, n), _kf(s.get("y", 0), i, n)
    foto = str(s.get("src", "")).lower().endswith((".jpg", ".jpeg", ".png"))
    resp = s.get("respira", 1.6 if foto else 0)
    if resp:                                 # la película baila un poco en la ventanilla: dos senos que no se repiten
        ox += resp / 1920. * (math.sin(i * .83 + k) + .5 * math.sin(i * 2.7))
        oy += resp / 1080. * (math.sin(i * 1.13 + 2 * k) + .5 * math.sin(i * 3.1))
        z = max(z, 1.0) + .004
    if s.get("mate"):
        fondo, m = _capas(R, s, im)
        p = _kf(s.get("paralaje", [0, .05]), i, n)
        f = _tono(_cover(fondo, W, H, z, ox, oy), s, i)
        bf = _kf(s.get("fondo_borroso", 0), i, n)
        if bf > .3:
            f = cv2.GaussianBlur(f, (0, 0), bf)
        _textos(f, s, i, R, True)
        z2 = z * (1 + p)
        px, py = s.get("ancla", [.5, 1.0])   # el sujeto crece desde sus pies: no flota
        ox2, oy2 = ox - (px - .5) * p, oy - (py - .5) * p
        f = _mezcla(_tono(_cover(im, W, H, z2, ox2, oy2), s, i), f, _cover(m, W, H, z2, ox2, oy2))
    else:
        f = _tono(_cover(im, W, H, z, ox, oy), s, i)
        _textos(f, s, i, R, True)
    if s.get("luz"):
        f = _luz(f, i, n, s["luz"])
    if resp:                                 # parpadeo de exposición del proyector (±2 %)
        f = cv2.convertScaleAbs(f, alpha=1 + .02 * math.sin(i * 2.3 + k) + .012 * math.sin(i * 5.1))
    bl = _kf(s.get("desenfoque", 0), i, n)
    if bl > .3:
        f = cv2.GaussianBlur(f, (0, 0), bl)
    br = _kf(s.get("barrido", 0), i, n)
    if br > 2:
        f = PE.dir_blur(f, int(br), 0.0)
    d = s.get("destello")
    if d and d[0] <= i < d[0] + d[1]:
        t = 1 - abs((i - d[0]) / max(d[1] - 1, 1) * 2 - .6) / 1.4
        f = cv2.addWeighted(f, 1, np.full_like(f, PE.hex2bgr(CREMA)), max(t, 0) * .85, 0)
    _textos(f, s, i, R, False)
    f = _grano(f, i + k * 7, s.get("grano", .06))
    return niveles(f) if s.get("niveles", True) else f

_SEG = {}
def _mascara(R, s, i, im):
    """Máscara 0–255 de la persona (MediaPipe selfie_segmenter); sin modelo usa un óvalo suave."""
    key = (s.get("src"), int(round((s.get("in", 0) + i / R.fps * s.get("speed", 1.0)) * 1000)))
    if key in _SEG:
        return _SEG[key]
    m = None
    try:
        if "s" not in _SEG:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
            opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=os.path.join(MODELS, "selfie_segmenter.tflite")), output_confidence_masks=True)
            _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(opt))
        mp, seg = _SEG["s"]
        res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))))
        c = np.squeeze(res.confidence_masks[0].numpy_view()).astype(np.float32)
        m = cv2.GaussianBlur((np.clip((c - .4) / .3, 0, 1) * 255).astype(np.uint8), (0, 0), 1.6)
    except Exception as ex:
        if not _SEG.get("_avisado"):
            print("da_recorte: sin MediaPipe (%s); uso un óvalo como máscara" % ex)
            _SEG["_avisado"] = True
        h, w = im.shape[:2]
        m = np.zeros((h, w), np.uint8)
        cv2.ellipse(m, (w // 2, int(h * .62)), (int(w * .3), int(h * .55)), 0, 0, 360, 255, -1)
        m = cv2.GaussianBlur(m, (0, 0), w * .02)
    if len(_SEG) > 400:
        for kk in [q for q in _SEG if isinstance(q, tuple)][:200]:
            _SEG.pop(kk)
    _SEG[key] = m
    return m

FONDOS = {"rojo": "#ea070c", "crema": CREMA, "blanco": "#fdf9f1", "negro": "#0a0708"}
def da_recorte(R, s, i, k):
    """Persona recortada sobre color liso, con textos delante y DETRÁS.
    Claves: src, in, mate (PNG propio; sin él lo calcula MediaPipe), fondo (rojo|crema|blanco|negro|hex), virado del sujeto,
    contraste (del sujeto), giro (grados) kf, alto (fracción del alto que ocupa la fuente) kf,
    cx, cy (centro de la fuente, fracción) kf, recorte [x0,y0,x1,y1] de la fuente, desenfoque kf, grano_sujeto,
    textos: [{"t","e","size","x","y","start","ent","detras":true,"color","end"}]."""
    W, H, n = R.W, R.H, s["dur"]
    im = _frame(R, s, i)
    m = _capas(R, s, im)[1] if s.get("mate") else _mascara(R, s, i, im)
    c = s.get("recorte")
    if c:
        h0, w0 = im.shape[:2]
        sl = (slice(int(c[1] * h0), int(c[3] * h0)), slice(int(c[0] * w0), int(c[2] * w0)))
        im, m = im[sl], m[sl]
    fondo = PE.hex2bgr(FONDOS.get(s.get("fondo", "rojo"), s.get("fondo", "rojo")))
    f = np.full((H, W, 3), fondo, np.uint8)
    _textos(f, s, i, R, True)
    if s.get("contraste"):
        im = cv2.convertScaleAbs(im, alpha=s["contraste"], beta=-(s["contraste"] - 1) * s.get("pivote", 90))
    suj = virar(im, s.get("virado", "bn"))
    suj = _grano(suj, i, s.get("grano_sujeto", 0), 1)
    h, w = suj.shape[:2]
    al = _kf(s.get("alto", 1.0), i, n)
    kk = al * H / h
    cx, cy = _kf(s.get("cx", .5), i, n) * W, _kf(s.get("cy", .5), i, n) * H
    if not _nat(W, H):                       # vertical: la fuente no cubre el alto (el sujeto saldría enorme y sin hombros);
        F = s.get("alto_v", .62 if PE.fmt(W, H) == "v" else .8) * H     # se mide contra 0.62 del alto y se ancla por abajo
        kk = al * F / h
        cy = H + (_kf(s.get("cy", .5), i, n) + al / 2 - 1) * F - al * F / 2
    M = np.float32([[kk, 0, cx - kk * w / 2], [0, kk, cy - kk * h / 2]])
    gi = _kf(s.get("giro", 0), i, n)
    if gi:                                   # leve balanceo sobre los pies
        G = np.vstack([cv2.getRotationMatrix2D((cx, H), gi, 1.0), [0, 0, 1]])
        M = (G @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
    sw = cv2.warpAffine(suj, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    mw = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    bl = _kf(s.get("desenfoque", 0), i, n)
    if bl > .3:
        sw, mw = cv2.GaussianBlur(sw, (0, 0), bl), cv2.GaussianBlur(mw, (0, 0), bl)
    a = cv2.merge([mw, mw, mw])
    f = cv2.add(cv2.multiply(sw, a, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255))
    _textos(f, s, i, R, False)
    f = _grano(f, i, s.get("grano", .05))
    return niveles(f, s.get("blanco", CREMA), s.get("negro", "#120a0a")) if s.get("niveles", True) else f

_LET = {}
def _letrero_base(s, R, fm="h"):
    key = str([s.get("lineas"), s.get("sub"), fm])
    if key in _LET:
        return _LET[key]
    W, H = {"h": (1920, 1080), "v": (1080, 1920), "c": (1080, 1080)}[fm]
    U = min(W, H)                                        # en vertical el muro se dibuja de pie y las letras se ajustan al ancho
    rng = np.random.default_rng(5)
    f = np.full((H, W), 92, np.uint8)
    bh, bw = 46, 150                                     # ladrillos
    for r in range(H // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, W // bw + 2):
            x0, y0 = c * bw + off, r * bh
            v = int(84 + rng.integers(-14, 14))
            cv2.rectangle(f, (x0 + 3, y0 + 3), (x0 + bw - 3, y0 + bh - 3), v, -1)
        cv2.line(f, (0, r * bh), (W, r * bh), 50, 5)
    f = cv2.add(f, cv2.resize(rng.integers(0, 26, (H // 3, W // 3), np.uint8), (W, H)))
    lineas = s.get("lineas", ["LABORATORIO", "DE CÓMPUTO"])
    def relieve(t, px, cy, tr, bar=False):
        fn = ImageFont.truetype(os.path.join(FONTS, "Inter-var.ttf"), px)
        try:
            fn.set_variation_by_axes([32, 900])
        except Exception:
            pass
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        tw = sum(fn.getlength(ch) + tr * px for ch in t) - tr * px
        if fm != "h" and tw > .84 * W:                   # no cabe a lo ancho: se achica la letra
            return relieve(t, int(px * .84 * W / tw), cy, tr, bar)
        x = (W - tw) / 2
        x0 = x
        for ch in t:
            d.text((x, cy - px * .62), ch, font=fn, fill=255); x += fn.getlength(ch) + tr * px
        a = np.asarray(im)
        if bar:                                          # placa blanca bajo la primera línea
            a = a.copy(); cv2.rectangle(a, (int(x0), int(cy + px * .62)), (int(x), int(cy + px * 1.12)), 255, -1)
        sh = np.zeros_like(a)
        for dd in range(2, 20, 2):                       # extrusión: copia desplazada en diagonal
            sh = cv2.max(sh, cv2.warpAffine(a, np.float32([[1, 0, dd], [0, 1, dd]]), (W, H)))
        return a, sh
    y = .24 * H if fm == "h" else .5 * H - .3 * U
    for j, t in enumerate(lineas[:2]):
        px = int((.2 if j == 0 else .13) * U)
        a, sh = relieve(t, px, y + px * .3, .1 if j == 0 else .06, bar=(j == 0))
        f[sh > 128] = 30
        f = cv2.max(f, cv2.convertScaleAbs(a, alpha=.94))
        y += px * (1.75 if j == 0 else 1.0)
    subs = [s["sub"]] if s.get("sub") else []
    if subs and fm != "h" and " · " in subs[0]:          # el pie largo se parte en dos renglones
        subs = subs[0].split(" · ", 1)
    for j, t in enumerate(subs):
        a, sh = relieve(t, int(.05 * U), y + .07 * U + j * .075 * U, .04)
        f[sh > 128] = 34
        f = cv2.max(f, cv2.convertScaleAbs(a, alpha=.6))
    f = cv2.merge([f, f, f])
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])        # leve perspectiva: muro visto de lado
    dst = np.float32([[0, 40], [W, -30], [W, H + 40], [0, H - 30]])
    f = cv2.warpPerspective(f, cv2.getPerspectiveTransform(src, dst), (W, H), borderMode=cv2.BORDER_REFLECT_101)
    _LET[key] = f
    return f

def da_letrero(R, s, i, k):
    """Tarjeta de título de archivo dibujada por código. Claves: lineas [grande, mediana], sub, zoom [a,b], desenfoque, virado."""
    W, H, n = R.W, R.H, s["dur"]
    f = _cover(_letrero_base(s, R, PE.fmt(W, H)), W, H, _kf(s.get("zoom", [1.02, 1.08]), i, n), _kf(s.get("x", 0), i, n), _kf(s.get("y", 0), i, n))
    jit = int(round(math.sin(i * 2.1) * 1.5))            # gate weave: la película baila 1–2 px
    f = np.roll(f, jit, 0)
    f = cv2.GaussianBlur(f, (0, 0), max(_kf(s.get("desenfoque", 2.2), i, n), .4))
    f = cv2.convertScaleAbs(f, alpha=1.25, beta=-25)
    f = virar(f, s.get("virado", "bn"))
    return niveles(_grano(f, i, s.get("grano", .09)))

def _rrect(m, x0, y0, x1, y1, r, v=255):
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), v, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), v, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx, cy), r, v, -1, cv2.LINE_AA)

_BAR = {}
def _barril(img, k):
    """Vidrio curvo: distorsión de barril sin la viñeta ovalada de PE.barrel."""
    H, W = img.shape[:2]
    if (k, W, H) not in _BAR:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        x, y = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        fct = (1 + k * (x * x + y * y)) / (1 + k)
        _BAR[(k, W, H)] = ((x * fct + 1) * W / 2, (y * fct + 1) * H / 2)
    mx, my = _BAR[(k, W, H)]
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR)

def da_tv(R, s, i, k):
    """Persona dentro de un televisor CRT. Claves: src, in, escala kf (1 = TV de 0.42 de ancho), cx, cy, encendido true,
    virado ('color' cálido por defecto), pila true (pila de hojas junto al mueble)."""
    W, H, n = R.W, R.H, s["dur"]
    sc = _kf(s.get("escala", 1.0), i, n)
    cx, cy = _kf(s.get("cx", .5), i, n) * W, _kf(s.get("cy", .47), i, n) * H
    kw = {"h": .40, "v": .62, "c": .5}[PE.fmt(W, H)]      # vertical: el televisor ocupa más ancho (0.62; de cerca casi todo)
    tw, th = kw * W * sc, kw * W * sc * .78
    x0, y0, x1, y1 = int(cx - tw / 2), int(cy - th / 2), int(cx + tw / 2), int(cy + th / 2)
    f = np.full((H, W, 3), (14, 10, 12), np.uint8)
    cv2.rectangle(f, (int(cx - tw * .75), int(y1 - th * .02)), (int(cx + tw * .75), H), (24, 20, 22), -1)      # mueble
    cv2.rectangle(f, (int(cx - tw * .75), int(y1 - th * .02)), (int(cx + tw * .75), int(y1 + th * .03)), (40, 36, 36), -1)
    if s.get("pila", True):                                                                                 # pila de hojas
        px0, py0 = int(cx - tw * .82), int(y1 + th * .02)
        for j in range(7):
            o = j * int(th * .022)
            pts = np.array([[px0 + (j % 3) * 6, py0 + th * .22 - o], [px0 + tw * .34 + (j % 2) * 8, py0 + th * .14 - o],
                            [px0 + tw * .42, py0 + th * .27 - o], [px0 + tw * .07, py0 + th * .37 - o]], np.int32)
            cv2.fillConvexPoly(f, pts, (150 - j * 3, 176 - j * 3, 190 - j * 3), cv2.LINE_AA)
            cv2.polylines(f, [pts], True, (80, 96, 108), 1, cv2.LINE_AA)
    r = int(th * .06)
    body = np.zeros((H, W), np.uint8); _rrect(body, x0, y0, x1, y1, r)
    f[body > 0] = (46, 44, 44)
    bez = np.zeros((H, W), np.uint8); bx, by = int(tw * .075), int(th * .09)
    _rrect(bez, x0 + bx - 6, y0 + by - 6, x1 - bx + 6, y1 - int(by * 1.25) + 6, int(th * .09))
    f[bez > 0] = (92, 90, 88)
    sx0, sy0, sx1, sy1 = x0 + bx, y0 + by, x1 - bx, y1 - int(by * 1.25)
    sw_, sh_ = sx1 - sx0, sy1 - sy0
    scr = np.zeros((H, W), np.uint8); _rrect(scr, sx0, sy0, sx1, sy1, int(th * .085))
    e = i if s.get("encendido") else 99
    if e < 2:                                            # línea de encendido
        img = np.full((sh_, sw_, 3), (10, 12, 12), np.uint8)
        cv2.ellipse(img, (sw_ // 2, sh_ // 2), (int(sw_ * .45), max(2, int(sh_ * .012))), 0, 0, 360, (255, 240, 220), -1, cv2.LINE_AA)
        img = cv2.GaussianBlur(img, (0, 0), 3)
    elif e < 5:
        img = np.full((sh_, sw_, 3), (236, 246, 255), np.uint8)
    else:
        img = _cover(_frame(R, s, i), sw_, sh_, s.get("zoom", 1.05))
        img = virar(img, s.get("virado", "color"), s.get("sat", 1.0))
        img = cv2.addWeighted(img, .9, np.full_like(img, (60, 120, 190)), .16, 0)        # tubo cálido
        if e < 9:                                        # arranque con ruido y dominante roja
            rng = np.random.default_rng(i)
            nz = cv2.resize(rng.integers(0, 255, (sh_ // 6, sw_ // 6), np.uint8), (sw_, sh_), interpolation=cv2.INTER_NEAREST)
            img = cv2.addWeighted(img, .6, cv2.merge([nz // 3, nz // 3, nz]), .5, 0)
        img = _barril(img, .12)
        img[::3] = cv2.convertScaleAbs(img[::3], alpha=.78)                              # líneas
        yy, xx = np.mgrid[0:sh_, 0:sw_].astype(np.float32)
        v = 1 - .28 * np.clip(((xx / sw_ - .5) ** 2 + (yy / sh_ - .5) ** 2) * 2.0 - .45, 0, 1)
        img = cv2.multiply(img, cv2.merge([(v * 255).astype(np.uint8)] * 3), scale=1 / 255)
        refl = np.zeros((sh_, sw_), np.uint8)                                             # reflejo del vidrio
        cv2.ellipse(refl, (int(sw_ * .2), int(sh_ * .12)), (int(sw_ * .32), int(sh_ * .1)), -18, 0, 360, 60, -1, cv2.LINE_AA)
        refl = cv2.GaussianBlur(refl, (0, 0), sw_ * .03)
        img = cv2.add(img, cv2.merge([refl, refl, refl]))
    roi = f[sy0:sy1, sx0:sx1]
    mk = scr[sy0:sy1, sx0:sx1]
    if roi.shape[:2] == img.shape[:2]:
        a = cv2.merge([mk, mk, mk])
        f[sy0:sy1, sx0:sx1] = cv2.add(cv2.multiply(img, a, scale=1 / 255), cv2.multiply(roi, cv2.bitwise_not(a), scale=1 / 255))
    g4 = cv2.resize(cv2.multiply(f, cv2.merge([scr, scr, scr]), scale=1 / 255), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(g4, (0, 0), W * .03 / 8), (W, H), interpolation=cv2.INTER_LINEAR)   # la pantalla ilumina el cuarto
    f = cv2.addWeighted(f, 1, glow, .55, 0)
    return _grano(f, i, s.get("grano", .05))

_DOC = {}
def _doc_base(s):
    key = str([s.get("sobre"), s.get("titulo"), s.get("parrafos")])
    if key in _DOC:
        return _DOC[key]
    PW, PH = 1700, 2200
    im = Image.new("RGB", (PW, PH), (253, 241, 230)); d = ImageDraw.Draw(im)
    def F(fn, px, w=None):
        f = ImageFont.truetype(os.path.join(FONTS, fn), px)
        if w:
            try: f.set_variation_by_axes([32, w])
            except Exception: pass
        return f
    f1, f2 = F("Inter-var.ttf", 30, 600), F("Inter-var.ttf", 54, 600)
    fb, fh = F("PTSerif-Bold.ttf", 31), F("PTSerif-Bold.ttf", 36)
    sob, tit = s.get("sobre", "CUADERNOS DE CÓMPUTO"), s.get("titulo", "¿PUEDEN PENSAR LAS MÁQUINAS?")
    d.text(((PW - d.textlength(sob, font=f1)) / 2, 150), sob, font=f1, fill=(60, 56, 56))
    tx = (PW - d.textlength(tit, font=f2)) / 2
    d.text((tx, 205), tit, font=f2, fill=(34, 30, 32))
    y = 330
    for j, par in enumerate(s.get("parrafos", ["INTRODUCCIÓN", "Proponemos estudiar si una máquina puede aprender, razonar y usar el lenguaje como una persona.",
                                               "El problema", "Nadie sabe todavía cómo describir con precisión cada aspecto del aprendizaje para que una máquina lo simule.",
                                               "Lo que sigue", "Un grupo pequeño, un verano y una hipótesis: toda forma de inteligencia puede escribirse paso a paso."] * 3)):
        if len(par) < 28:
            d.text((150, y + 14), par, font=fh if j % 2 == 0 and j else f1, fill=(40, 36, 40)); y += 70
            continue
        words, line = par.split(), ""
        for wd in words:
            if d.textlength(line + " " + wd, font=fb) > PW - 300:
                d.text((150, y), line, font=fb, fill=(34, 30, 34)); y += 44; line = wd
            else:
                line = (line + " " + wd).strip()
        d.text((150, y), line, font=fb, fill=(34, 30, 34)); y += 64
    base = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    box = (int(tx) - 22, 196, int(tx + d.textlength(tit, font=f2)) + 22, 282)
    _DOC[key] = (base, box)
    return _DOC[key]

def da_documento(R, s, i, k):
    """Página escaneada. Claves: sobre, titulo, parrafos, corte (cuadro en que salta al título), resalta [inicio, fin] (cuadros),
    entrada (cuadros de subida con barrido vertical)."""
    W, H, n = R.W, R.H, s["dur"]
    base, box = _doc_base(s)
    page = base
    r0, r1 = s.get("resalta", [int(n * .45), int(n * .85)])
    if i >= r0:                                          # resaltado rojo que avanza de izquierda a derecha (multiplica)
        t = min(1.0, (i - r0 + 1) / max(r1 - r0, 1))
        page = base.copy()
        xe = int(box[0] + (box[2] - box[0]) * t)
        roi = page[box[1]:box[3], box[0]:xe]
        page[box[1]:box[3], box[0]:xe] = cv2.multiply(roi, np.full_like(roi, (20, 14, 246)), scale=1 / 255)
    PH, PW = page.shape[:2]
    corte, ent = s.get("corte", int(n * .5)), s.get("entrada", 12)
    if i < corte:                                        # vista general: la hoja sube y se asienta
        kk = (.8 if _nat(W, H) else .92) * W / PW
        t = min(1.0, i / max(ent, 1)); t = 1 - (1 - t) ** 3
        top = (.52 - .2 * t - .04 * i / max(corte, 1)) * H
        cxp = .5 * W
        blur_v = (1 - t) * 26
        soft = 2.2 * (1 - min(1.0, i / max(ent * 1.5, 1))) + .6
    else:                                                # acercamiento al título
        kk = 1.62 * W / PW * (1 + .012 * (i - corte) / 30.0)
        top = .56 * H - kk * (box[1] + box[3]) / 2
        cxp = .5 * W
        blur_v = 0
        soft = max(5.0 * (1 - (i - corte) / 8.0), .9)
    M = np.float32([[kk, 0, cxp - kk * PW / 2], [0, kk, top]])
    f = np.full((H, W, 3), (208, 228, 250), np.uint8)
    sh = cv2.warpAffine(np.full((PH, PW), 255, np.uint8), M, (W, H))
    shb = cv2.GaussianBlur(np.roll(sh, int(W * .008), 1), (0, 0), 14)
    f = cv2.subtract(f, cv2.merge([shb // 4] * 3))
    pw = cv2.warpAffine(page, M, (W, H), flags=cv2.INTER_AREA if kk < 1 else cv2.INTER_LINEAR)
    a = cv2.merge([sh, sh, sh])
    f = cv2.add(cv2.multiply(pw, a, scale=1 / 255), cv2.multiply(f, cv2.bitwise_not(a), scale=1 / 255))
    if blur_v > 2:
        f = PE.dir_blur(f, int(blur_v), 90.0)
    f = cv2.GaussianBlur(f, (0, 0), soft)
    return _grano(f, i, s.get("grano", .035))

SHOTS = {"da_plano": da_plano, "da_recorte": da_recorte, "da_letrero": da_letrero, "da_tv": da_tv, "da_documento": da_documento}
GFX = {"da_palabras": da_palabras, "da_numero": da_numero, "da_esquinas": da_esquinas, "da_logo": da_logo}
TRANS = {}
POST = {}
