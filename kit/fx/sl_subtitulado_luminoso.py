"""sl_ · Subtitulado luminoso (reel DgiUvTtNNJ-): capa gráfica de un clip de podcast.

Todo lo que brilla va en UNA capa GFX global (`sl_capa`) que se alimenta del palabras.json de la voz
(formato faster-whisper: [{"w","s","e"}...] en segundos) más una lista de marcas ("elementos"):

  subtítulo palabra por palabra  frase maquetada completa, cada palabra entra en su lugar con fundido+desenfoque
                                 (5 cuadros), sans semibold blanca con resplandor; acentos en serif cursiva negrita;
                                 palabras rojas; modos de frase: normal · abierta (espacios anchos) · repartida
  clave      palabra roja neón gigante (serif cursiva negra), entra con barrido horizontal de 6 cuadros, delante
             o detrás (z) de tarjetas, con contorno opcional, por palabras
  pastel     gráfica de pastel blanco/rojo con resplandor, barrido horario, porcentajes animados y etiquetas
  guia       línea guía en codo que se dibuja + etiqueta serif cursiva
  documento  tarjeta-documento blanca (o gris de texto) con renglones que se escriben, rayado y fundido inferior
  resaltado  palabra serif cursiva blanca con caja roja que la barre de izquierda a derecha
  rotulo     rótulo de nombre: barra vertical que crece + texto mono en mayúsculas que se decodifica
  imagen     tarjeta redondeada con video/foto, borde luminoso que se dibuja, rayado y fundido inferior
  logo       placa gris translúcida con logotipo genérico dibujado por código + nombre

  fichas     cuadros con icono, inclinados y apagados, detrás de la palabra clave

SHOTS  sl_estudio   estudio armado por capas recortadas (personas, mesa, micrófono) con luz, piso, sombra y paralaje propios
SHOTS  sl_plato     plano general de "estudio oscuro": el material (4:3) pequeño abajo-centro sobre fondo gris
                    oscuro con piso iluminado; deja el tercio superior libre para los gráficos
POST   sl_etalon    etalonaje del fondo (pre): desaturado, gris oscuro, viñeta lateral y caída a negro abajo
POST   sl_destello  destello cálido de 5–8 cuadros (rojo → amarillo-blanco → naranja) en los cortes
Las coordenadas son fracción del cuadro (x del ancho, y del alto); tamaños en fracción del ALTO. Cuadros a fps del EDL.
Composición en uint8 salvo las ROIs de cada sprite (float32 pequeño). Nada a cuadro completo en float.
"""
import os, json, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

_FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
# nombre -> (archivo relativo a kit/fonts, ejes variables)
FUENTES = {
    "sans":      ("Inter-var.ttf", {"Optical size": 32, "Weight": 600}),          # subtítulo (≈ sans grotesca semibold)
    "sans_med":  ("Inter-var.ttf", {"Optical size": 32, "Weight": 500}),
    "serif_it":  ("sl/Fraunces-Italic-var.ttf", {"Optical Size": 72, "Weight": 800, "Softness": 0, "Wonky": 0}),
    "clave":     ("sl/Fraunces-Italic-var.ttf", {"Optical Size": 144, "Weight": 900, "Softness": 0, "Wonky": 0}),
    "mono":      ("sl/IBMPlexMono-Medium.ttf", None),
    "mont_semi": ("Montserrat-SemiBold.ttf", None),
    "mont_bold": ("Montserrat-Bold.ttf", None),
    "mont_xbi":  ("Montserrat-ExtraBoldItalic.ttf", None),
    "mont_bi":   ("Montserrat-BlackItalic.ttf", None),
}

# Valores medidos en el original (1080x1920). glow = [[k, sigma_frac_alto], ...] (suma de gaussianas del trazo).
ESTILO = {
    "f_sub": "sans", "f_acento": "serif_it", "f_clave": "clave", "f_etiqueta": "serif_it", "f_pct": "sans", "f_mono": "mono",
    "sub_px": 0.0285, "sub_y": 0.657, "sub_color": "#f6f6f6", "sub_glow": [[0.5, 0.004], [2.5, 0.022]],
    "acento_esc": 1.06,                                   # la serif cursiva se ve 6 % mayor que la sans
    "sub_rojo": "#ff2a2a", "sub_rojo_glow": [[0.7, 0.004], [0.5, 0.018]],
    "entrada": 5, "entrada_blur": 0.0045,                 # cuadros de fundido y desenfoque inicial de cada palabra
    "clave_color": "#fb0102", "clave_glow": [[0.45, 0.004], [0.7, 0.022], [0.9, 0.06]], "clave_glow_color": "#d80000",
    "pastel_rojo": "#fc2e2f", "pastel_blanco": "#f7f7f7", "pastel_glow_rojo": [[0.25, 0.02], [1.0, 0.09]],
    "pastel_glow_blanco": [[0.40, 0.008], [0.18, 0.03]], "pct_rojo": "#ef3a42", "pct_blanco": "#ffffff",
    "linea_w": 0.0026, "linea_glow": [[0.6, 0.004], [1.6, 0.026]], "blanco": "#f8f8f8",
    "doc_color": "#f4f4f4", "doc_linea": "#3b3b3b", "doc_glow": [[0.45, 0.006], [0.30, 0.035]],
    "resaltado": "#e73040", "barra": "#e12326", "barra_glow": [[0.6, 0.003], [0.35, 0.012]],
    "rotulo_glow": [[0.35, 0.003], [0.15, 0.010]],
    "placa": "#5a5a5a", "placa_tinta": "#1c1c1c",
}
PRESETS = {
    # Versión AI Lab School: Montserrat, naranja #ff7a1a en lugar de rojo
    "ailab": {"f_sub": "mont_semi", "f_acento": "mont_xbi", "f_clave": "mont_bi", "f_etiqueta": "mont_xbi", "f_pct": "mont_bold",
              "acento_esc": 1.0, "sub_px": 0.0262, "sub_rojo": "#ff8a33", "clave_color": "#ff7a1a", "pastel_rojo": "#ff7a1a",
              "pct_rojo": "#ff7a1a", "resaltado": "#ff7a1a", "barra": "#ff7a1a", "clave_glow_color": "#f05a00", "f_mono": "mont_semi"},
}
_EJES = {}
_fc, _sp = {}, {}

def _st(g):
    e = dict(ESTILO)
    if g.get("preset") in PRESETS:
        e.update(PRESETS[g["preset"]])
    e.update(g.get("estilo", {}))
    return e

def _font(nombre, px):
    k = (nombre, int(px))
    if k in _fc:
        return _fc[k]
    arch, ejes = FUENTES.get(nombre, (nombre, None))
    p = arch if os.path.isabs(arch) else os.path.join(_FD, arch)
    f = ImageFont.truetype(p, max(4, int(px)))
    if ejes:
        try:
            ax = f.get_variation_axes()
            vals = []
            for a in ax:
                n = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
                vals.append(ejes.get(n, a["default"]))
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    _fc[k] = f
    return f

def _bgr(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)

def _ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3

def _ease_io(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)

def _cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

# ----------------------------------------------------------------------------- sprites con resplandor
def _blur(m, sigma):
    """Gaussiana rápida: con sigma grande se hace a resolución reducida (uint8 / float32 de tamaño sprite)."""
    if sigma < 0.6:
        return m
    d = int(max(1, sigma // 5))
    if d > 1:
        h, w = m.shape[:2]
        sm = cv2.resize(m, (max(1, w // d), max(1, h // d)), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), sigma / d)
        return cv2.resize(sm, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(m, (0, 0), sigma)

def _pad_for(glow, H):
    return int(max([s for _, s in glow] + [0]) * H * 2.6) + 4

def _sprite(mask, color, glow, H, glow_color=None, fill=None):
    """mask: float32 0..1 (ya con padding). fill: imagen BGR float32 opcional para el interior.
    Devuelve (C premultiplicado float32 HxWx3, A float32 HxW)."""
    g = np.zeros_like(mask)
    for k, s in glow:
        g += k * _blur(mask, s * H)
    g = np.clip(g, 0, 1)
    A = mask + (1 - mask) * g
    core = fill if fill is not None else np.broadcast_to(_bgr(color), mask.shape + (3,))
    gc = _bgr(glow_color or color)
    C = core * mask[..., None] + gc[None, None] * (g * (1 - mask))[..., None]
    return C.astype(np.float32), A.astype(np.float32)

def _over(f, spr, x, y, op=1.0):
    """Compone un sprite premultiplicado (C, A) en f (uint8) con esquina sup-izq en (x, y)."""
    if spr is None or op <= 0.003:
        return
    C, A = spr
    h, w = A.shape
    x, y = int(round(x)), int(round(y))
    H, W = f.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    c = C[y0 - y:y1 - y, x0 - x:x1 - x]
    a = A[y0 - y:y1 - y, x0 - x:x1 - x]
    roi = f[y0:y1, x0:x1].astype(np.float32)
    if op < 1:
        c = c * op; a = a * op
    roi = roi * (1 - a[..., None]) + c
    f[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)

def _scale_spr(spr, s):
    if spr is None or abs(s - 1) < 1e-3:
        return spr
    C, A = spr
    h, w = A.shape
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    it = cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR
    return cv2.resize(C, (nw, nh), interpolation=it), cv2.resize(A, (nw, nh), interpolation=it)

def _text_mask(txt, fname, px, pad, tracking=0.0):
    """Máscara float32 del texto con padding. Devuelve (mask, ox, base) con ox = x del origen y base = y de la línea base."""
    fnt = _font(fname, px)
    if tracking:
        adv = [fnt.getlength(ch) + tracking * px for ch in txt]
        w = int(sum(adv)) + 2
    else:
        w = int(fnt.getlength(txt)) + 2
    asc, desc = fnt.getmetrics()
    im = Image.new("L", (w + 2 * pad + int(px * 0.3), asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    if tracking:
        x = pad
        for ch, a in zip(txt, adv):
            d.text((x, pad + asc), ch, font=fnt, fill=255, anchor="ls")
            x += a
    else:
        d.text((pad, pad + asc), txt, font=fnt, fill=255, anchor="ls")
    return np.asarray(im, np.float32) / 255.0, pad, pad + asc, w

def _text_spr(txt, fname, px, color, glow, H, tracking=0.0, glow_color=None):
    k = ("t", txt, fname, int(px), color, json.dumps(glow), tracking, glow_color)
    if k not in _sp:
        pad = _pad_for(glow, H)
        m, ox, base, w = _text_mask(txt, fname, px, pad, tracking)
        _sp[k] = (_sprite(m, color, glow, H, glow_color), ox, base, w)
    return _sp[k]

# ----------------------------------------------------------------------------- tiempos
def _palabras(g, R):
    """Lista [{w, f, fe}] con f = cuadro de inicio (global) a partir de palabras.json o g['palabras'] (lista)."""
    if "_pal" in g:
        return g["_pal"]
    src = g.get("palabras", [])
    if isinstance(src, str):
        p = src if os.path.isabs(src) else os.path.join(R.base, src)
        src = json.load(open(p, encoding="utf-8"))
        if isinstance(src, dict):
            src = src.get("words", src.get("palabras", []))
    fps = R.fps
    off = g.get("t0", 0.0)
    out = []
    for i, w in enumerate(src):
        f = int(round((w["s"] - off) * fps)) + g.get("f0", 0)
        fe = int(round((w.get("e", w["s"] + .3) - off) * fps)) + g.get("f0", 0)
        out.append({"i": i, "w": w["w"].strip(), "f": f, "fe": fe})
    g["_pal"] = out
    return out

def _zoom_at(g, fr):
    """Escala del 'mundo' (todo menos subtítulo y rótulo) en el cuadro global fr."""
    for z in g.get("zoom", []):
        if z["f0"] <= fr < z["f1"]:
            t = (fr - z["f0"]) / max(z["f1"] - z["f0"] - 1, 1)
            e = _ease_out(t) if z.get("ease", "out") == "out" else _ease_io(t) if z.get("ease") == "inout" else t
            s0, s1 = z["s"]
            return s0 + (s1 - s0) * e, z.get("cx", 0.5), z.get("cy", 0.5)
    return 1.0, 0.5, 0.5

def _place(spr_tuple, cx, cy, zinfo, W, H):
    """Aplica el zoom del mundo: devuelve (sprite escalado, x, y) para un sprite centrado en (cx, cy) px."""
    s, ax, ay = zinfo
    spr = spr_tuple
    if abs(s - 1) > 1e-3:
        cx = ax * W + (cx - ax * W) * s
        cy = ay * H + (cy - ay * H) * s
        spr = _scale_spr(spr, s)
    h, w = spr[1].shape
    return spr, cx - w / 2, cy - h / 2

# ----------------------------------------------------------------------------- subtítulo
def _frases(g, pal, H, W, e):
    if "_fr" in g:
        return g["_fr"]
    cursiva = set(g.get("cursiva", []))
    rojas = set(g.get("rojas", []))
    specs = g.get("frases")
    if not specs:            # automático: corta cada 4 palabras o en pausas > 0.35 s
        specs, cur = [], [0]
        for i in range(1, len(pal)):
            if len(cur) >= g.get("max_palabras", 4) or pal[i]["f"] - pal[i - 1]["fe"] > 0.35 * 30:
                specs.append({"desde": cur[0], "hasta": cur[-1]}); cur = []
            cur.append(i)
        if cur:
            specs.append({"desde": cur[0], "hasta": cur[-1]})
    out = []
    for j, sp in enumerate(specs):
        idx = list(range(sp["desde"], sp["hasta"] + 1))
        px = sp.get("px", e["sub_px"]) * H
        modo = sp.get("modo", "normal")
        piezas = []
        for i in idx:
            w = pal[i]["w"]
            ital = i in cursiva or w in cursiva
            red = i in rojas
            fn = e["f_acento"] if ital else e["f_sub"]
            p = px * (e["acento_esc"] if ital else 1.0)
            col = e["sub_rojo"] if red else e["sub_color"]
            gl = e["sub_rojo_glow"] if red else e["sub_glow"]
            spr, ox, base, tw = _text_spr(w, fn, p, col, gl, H)
            piezas.append({"i": i, "spr": spr, "ox": ox, "base": base, "w": tw, "f": pal[i]["f"]})
        esp = px * {"normal": 0.26, "abierta": 0.78}.get(modo, 0.26)
        cx, cy = sp.get("x", 0.5) * W, sp.get("y", e["sub_y"]) * H + px * 0.36   # cy = línea base
        if modo == "repartida":
            x0, x1 = sp.get("x0", 0.12) * W, sp.get("x1", 0.88) * W
            n = len(piezas)
            for k, pz in enumerate(piezas):
                c = x0 + (x1 - x0) * (k + 0.5) / n
                pz["x"] = c - pz["w"] / 2
        else:
            tot = sum(p_["w"] for p_ in piezas) + esp * (len(piezas) - 1)
            x = cx - tot / 2
            for pz in piezas:
                pz["x"] = x; x += pz["w"] + esp
        fin = sp.get("fin")
        if fin is None:
            fin = specs[j + 1]["_f"] if False else None
        out.append({"piezas": piezas, "base": cy, "f0": piezas[0]["f"], "fin": fin, "mundo": sp.get("mundo", False),
                    "salida": sp.get("salida", 0), "crece": sp.get("crece"), "cx": cx})
    for j in range(len(out)):
        if out[j]["fin"] is None:
            out[j]["fin"] = out[j + 1]["f0"] if j + 1 < len(out) else pal[out[j]["piezas"][-1]["i"]]["fe"] + 12
        elif isinstance(out[j]["fin"], float):
            out[j]["fin"] = int(out[j]["fin"])
    g["_fr"] = out
    return out

def _dibuja_sub(f, g, fr, W, H, e, zinfo):
    pal = _palabras(g, R_[0])
    n_in = e["entrada"]
    for ph in _frases(g, pal, H, W, e):
        if not (ph["f0"] <= fr < ph["fin"]):
            continue
        op_ph = 1.0
        if ph["salida"] and fr >= ph["fin"] - ph["salida"]:
            op_ph = (ph["fin"] - fr) / ph["salida"]
        for pz in ph["piezas"]:
            if fr < pz["f"]:
                continue
            t = (fr - pz["f"] + 1) / n_in
            spr = pz["spr"]
            if t < 1:
                sg = e["entrada_blur"] * H * (1 - t)
                if sg > 0.5:
                    C, A = spr
                    spr = (cv2.GaussianBlur(C, (0, 0), sg), cv2.GaussianBlur(A, (0, 0), sg))
            op = _ease_io(min(t, 1.0)) * op_ph
            x, y = pz["x"] - pz["ox"], ph["base"] - pz["base"]
            if ph["crece"]:                           # remate: la frase entera crece despacio desde su centro
                q = ph["crece"][0] + (ph["crece"][1] - ph["crece"][0]) * _ease_out((fr - ph["f0"]) / max(ph["fin"] - ph["f0"] - 1, 1))
                spr = _scale_spr(spr, q)
                x, y = ph["cx"] + (x - ph["cx"]) * q, ph["base"] - pz["base"] * q
            if ph["mundo"]:
                h_, w_ = spr[1].shape
                spr, x, y = _place(spr, x + w_ / 2, y + h_ / 2, zinfo, W, H)
            _over(f, spr, x, y, op)

# ----------------------------------------------------------------------------- palabra clave neón
def _smear(spr, amt, seed, H):
    """Barrido horizontal de entrada: desenfoque direccional + franjas desplazadas (amt 0..1)."""
    C, A = spr
    if amt <= 0.02:
        return spr
    k = int(max(3, amt * 0.035 * H)) | 1
    ker = np.zeros((1, k), np.float32); ker[0, :] = 1.0 / k
    C = cv2.filter2D(C, -1, ker); A = cv2.filter2D(A, -1, ker)
    rng = random.Random(seed)
    h = A.shape[0]
    band = max(4, int(h / rng.choice([5, 6, 7])))
    C = C.copy(); A = A.copy()
    for y0 in range(0, h, band):
        dx = int(rng.uniform(-1, 1) * amt * 0.022 * H)
        if dx:
            C[y0:y0 + band] = np.roll(C[y0:y0 + band], dx, 1)
            A[y0:y0 + band] = np.roll(A[y0:y0 + band], dx, 1)
    return C, A

def _clave(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 60)
    if not (f0 <= fr < f1):
        return
    px = el.get("alto", 0.085) * H
    col = el.get("color", e["clave_color"])
    gl = el.get("glow", e["clave_glow"])
    palabras = el.get("palabras") or [[f0, el.get("texto", "")]]
    fn = el.get("fuente", e["f_clave"])
    # maquetación en una línea centrada (o la posición de cada palabra si trae "x")
    key = ("cl", json.dumps(palabras), fn, int(px), col, el.get("contorno", False))
    if key not in _sp:
        esp = px * el.get("espacio", 0.18)
        items = []
        for fw, w in palabras:
            if el.get("contorno"):
                pad = _pad_for(gl, H)
                m, ox, base, tw = _text_mask(w, fn, px, pad)
                er = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(1, int(px * 0.018)))
                spr = (_sprite(np.clip(m - er, 0, 1), col, gl, H, el.get("glow_color", e["clave_glow_color"])), ox, base, tw)
            else:
                spr = _text_spr(w, fn, px, col, gl, H, glow_color=el.get("glow_color", e["clave_glow_color"]))
            items.append([fw, spr])
        tot = sum(it[1][3] for it in items) + esp * (len(items) - 1)
        x = -tot / 2
        for it in items:
            it.append(x); x += it[1][3] + esp
        _sp[key] = items
    items = _sp[key]
    cx, cy = el.get("x", 0.5) * W, el.get("y", 0.42) * H
    n_in = el.get("entrada", 4)
    sal = el.get("salida", 5)
    op_out = 1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1)
    for k, (fw, (spr, ox, base, tw), xoff) in enumerate(items):
        if fr < fw:
            continue
        t = (fr - fw) / n_in
        s_ = spr
        if t < 1:
            s_ = _smear(spr, (1 - t) ** 1.5, fr * 7 + k, H)
        op = (0.8 + 0.2 * _ease_out(t)) * op_out * el.get("opacidad", 1.0)
        h_, w_ = s_[1].shape
        sx = cx + xoff - ox + w_ / 2
        sy = cy + px * 0.33 - base + h_ / 2      # cy ≈ centro de la x-height
        s2, x, y = _place(s_, sx, sy, zinfo, W, H)
        _over(f, s2, x, y, op)

# ----------------------------------------------------------------------------- pastel
def _kf(lst, fr):
    if not lst:
        return 0.0
    if fr <= lst[0][0]:
        return lst[0][1]
    for (a, va, *ea), (b, vb, *eb) in zip(lst, lst[1:]):
        if a <= fr <= b:
            t = (fr - a) / max(b - a, 1)
            mode = (eb[0] if eb else "out")
            t = _ease_out(t) if mode == "out" else _ease_io(t) if mode == "inout" else t
            return va + (vb - va) * t
    return lst[-1][1]

def _pastel(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 120)
    if not (f0 <= fr < f1):
        return
    r = el.get("r", 0.0885) * H
    lf = fr - f0
    rojo = _kf(el.get("rojo", [[0, 0], [20, 80]]), lf)       # % del sector rojo (humano), keyframes en cuadros locales
    aparece = el.get("aparece", 12)
    ta = _cl(lf / max(aparece, 1))
    col_b = _bgr(el.get("blanco", e["pastel_blanco"]))
    gris = np.array([95, 95, 95], np.float32)
    colw = gris + (col_b - gris) * _ease_io(ta)
    op = 0.25 + 0.75 * _ease_io(ta)
    sal = el.get("salida", 4)
    if fr >= f1 - sal:
        op *= (f1 - fr) / max(sal, 1)
    gl_r, gl_w = e["pastel_glow_rojo"], e["pastel_glow_blanco"]
    pad = _pad_for(gl_r, H)
    S = int(2 * r + 2 * pad)
    c0 = S / 2
    segs = el.get("lados", 46)                    # el original es un disco ligeramente facetado
    key = ("pie", int(r), int(rojo * 10), tuple(colw.astype(int)), segs)
    if key not in _sp:
        if len(_sp) > 4000:
            _sp.clear()
        ang = np.linspace(0, 2 * np.pi, segs + 1)
        circ = np.stack([c0 + r * np.sin(ang), c0 - r * np.cos(ang)], 1)
        disk = np.zeros((S, S), np.uint8)
        cv2.fillPoly(disk, [np.round(circ * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
        red = np.zeros((S, S), np.uint8)
        a1 = 2 * np.pi * rojo / 100.0
        if rojo > 0.2:
            n = max(2, int(segs * rojo / 100) + 2)
            aa = np.linspace(0, a1, n)
            poly = np.concatenate([[[c0, c0]], np.stack([c0 + (r + 2) * np.sin(aa), c0 - (r + 2) * np.cos(aa)], 1)])
            cv2.fillPoly(red, [np.round(poly * 4).astype(np.int32)], 255, cv2.LINE_AA, 2)
            red = cv2.min(red, disk)
        md = disk.astype(np.float32) / 255; mr = red.astype(np.float32) / 255
        mw = np.clip(md - mr, 0, 1)
        # núcleo: rojo + blanco dentro del disco; resplandor (rojo del sector rojo, blanco del blanco) solo por fuera
        gr = np.zeros_like(md); gw = np.zeros_like(md)
        for k_, s_ in gl_r: gr += k_ * _blur(mr, s_ * H)
        for k_, s_ in gl_w: gw += k_ * _blur(mw, s_ * H)
        gr = np.clip(gr, 0, 1) * (1 - md); gw = np.clip(gw, 0, 1) * (1 - md)
        gt = np.clip(gr + gw, 0, 1)
        A = md + gt
        cr, cw = _bgr(e["pastel_rojo"]), colw.astype(np.float32)
        C = cr * mr[..., None] + cw * mw[..., None] + cr * gr[..., None] + _bgr("#ffffff") * gw[..., None]
        _sp[key] = (C, A)
    spr = _sp[key]
    cx, cy = el.get("x", 0.519) * W, el.get("y", 0.30) * H
    spr2, x, y = _place(spr, cx, cy, zinfo, W, H)
    _over(f, spr2, x, y, op)
    # porcentajes
    s_z = zinfo[0]
    for lab in el.get("etiquetas", []):
        if lf < lab.get("f", 0):
            continue
        ti = _cl((lf - lab.get("f", 0) + 1) / lab.get("entrada", 5))
        val = rojo if lab.get("de", "rojo") == "rojo" else 100 - rojo
        txt = lab["texto"].replace("{v}", str(int(round(val))))   # sin {v}: texto fijo (p. ej. "80%")
        lines = txt.split("\n")
        pxl = lab.get("px", 0.0257) * H
        colr = lab.get("color", e["pct_blanco"] if lab.get("de", "rojo") == "rojo" else e["pct_rojo"])
        # posición: ángulo medio del sector (o fija dx, dy en fracción de r)
        if "dx" in lab:
            lx, ly = lab["dx"], lab["dy"]
        else:
            a1 = 2 * np.pi * rojo / 100.0
            am = a1 / 2 if lab.get("de", "rojo") == "rojo" else a1 + (2 * np.pi - a1) / 2
            rr = lab.get("rad", 0.52)
            lx, ly = rr * math.sin(am), -rr * math.cos(am)
        for li, ln in enumerate(lines):
            sp, ox, base, tw = _text_spr(ln, lab.get("fuente", e["f_pct"]), pxl * lab.get("esc", [1] * 9)[li], colr, [[0.25, 0.003]], H)
            h_, w_ = sp[1].shape
            yy = cy + ly * r + (li - (len(lines) - 1) / 2) * pxl * 0.92
            s2, x, y = _place(sp, cx + lx * r - tw / 2 - ox + w_ / 2, yy + pxl * 0.36 - base + h_ / 2, zinfo, W, H)
            _over(f, s2, x, y, op * _ease_io(ti))

# ----------------------------------------------------------------------------- guía en codo
def _guia(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 120)
    if not (f0 <= fr < f1):
        return
    pts = np.array([[p[0] * W, p[1] * H] for p in el["puntos"]], np.float32)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    tot = seg.sum()
    t = _ease_io(_cl((fr - f0 + 1) / max(el.get("dibujo", 8), 1)))
    L = tot * t
    sal = el.get("salida", 4)
    op = 1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1)
    lw = max(2, int(round(e["linea_w"] * H)))
    gl = e["linea_glow"]
    pad = _pad_for(gl, H)
    x0, y0 = pts.min(0) - pad; x1, y1 = pts.max(0) + pad
    key = ("guia", json.dumps(el["puntos"]), int(L), lw)
    if key not in _sp:
        if len(_sp) > 4000:
            _sp.clear()
        m = np.zeros((int(y1 - y0) + 1, int(x1 - x0) + 1), np.uint8)
        acc = 0
        for a, b, s in zip(pts[:-1], pts[1:], seg):
            if acc >= L:
                break
            q = min(1.0, (L - acc) / max(s, 1e-3))
            bb = a + (b - a) * q
            cv2.line(m, tuple(np.round((a - [x0, y0]) * 4).astype(int)), tuple(np.round((bb - [x0, y0]) * 4).astype(int)), 255, lw, cv2.LINE_AA, 2)
            acc += s
        _sp[key] = _sprite(m.astype(np.float32) / 255, e["blanco"], gl, H)
    spr = _sp[key]
    h_, w_ = spr[1].shape
    s2, x, y = _place(spr, x0 + w_ / 2, y0 + h_ / 2, zinfo, W, H)
    _over(f, s2, x, y, op)
    if el.get("texto") and fr >= el.get("f_texto", f0 + el.get("dibujo", 8)):
        ti = _cl((fr - el.get("f_texto", f0 + el.get("dibujo", 8)) + 1) / el.get("entrada_texto", 6))
        px = el.get("px", 0.0289) * H
        sp, ox, base, tw = _text_spr(el["texto"], el.get("fuente", e["f_etiqueta"]), px, e["blanco"], e["sub_glow"], H)
        if ti < 1:
            sg = 0.006 * H * (1 - ti)
            sp = (cv2.GaussianBlur(sp[0], (0, 0), sg), cv2.GaussianBlur(sp[1], (0, 0), sg)) if sg > .5 else sp
        h_, w_ = sp[1].shape
        tx, ty = el["tx"] * W, el["ty"] * H        # centro horizontal y línea base de la etiqueta
        s2, x, y = _place(sp, tx - tw / 2 - ox + w_ / 2, ty - base + h_ / 2, zinfo, W, H)
        _over(f, s2, x, y, op * _ease_io(ti))

# ----------------------------------------------------------------------------- tarjetas
def _rrect_mask(w, h, rad, pad, ss=2):
    m = np.zeros(((h + 2 * pad) * ss, (w + 2 * pad) * ss), np.uint8)
    r = rad * ss
    x0, y0, x1, y1 = pad * ss, pad * ss, (pad + w) * ss - 1, (pad + h) * ss - 1
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1)
    cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx_, cy_ in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx_, cy_), r, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, (w + 2 * pad, h + 2 * pad), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def _fundido_inf(h, pad, desde, hasta=1.0):
    """Perfil vertical: 1 arriba, cae a 0 entre 'desde' y 'hasta' (fracción de la altura de la tarjeta)."""
    y = (np.arange(h + 2 * pad, dtype=np.float32) - pad) / max(h, 1)
    v = 1 - np.clip((y - desde) / max(hasta - desde, 1e-3), 0, 1)
    return (v * v * (3 - 2 * v))[:, None]

def _rayado(h, w, paso, fuerza):
    s = np.ones((h, w), np.float32)
    ph = np.arange(h) % max(2, int(paso))
    s[ph == 0] -= fuerza
    s[ph == 1] -= fuerza * 0.45
    return s

def _documento(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 90)
    if not (f0 <= fr < f1):
        return
    w, h = int(el.get("w", 0.474) * W), int(el.get("h", 0.36) * H)
    rad = int(el.get("radio", 0.016) * H)
    estilo = el.get("estilo", "papel")
    gl = el.get("glow", e["doc_glow"] if estilo == "papel" else [[0.15, 0.01]])
    pad = _pad_for(gl, H)
    nl = el.get("lineas", 10)
    cada = el.get("cada", 3.3)
    fl = fr - el.get("f_lineas", f0 + 2)
    prog = _cl(fl / max(cada, 0.1) / nl) * nl if fl >= 0 else 0
    key = ("doc", w, h, rad, estilo, round(prog * 3) / 3, el.get("seed", 1), nl)
    if key not in _sp:
        if len(_sp) > 4000:
            _sp.clear()
        m = _rrect_mask(w, h, rad, pad)
        fade = _fundido_inf(h, pad, el.get("fundido", [0.6, 1.02])[0], el.get("fundido", [0.6, 1.02])[1])
        col = _bgr(el.get("color", e["doc_color"] if estilo == "papel" else "#8a8a8a"))
        fill = np.ones(m.shape + (3,), np.float32) * col
        tinta = _bgr(el.get("tinta", e["doc_linea"]))
        rng = random.Random(el.get("seed", 1))
        lw = max(2, int(el.get("grosor", 0.0033) * H))
        inter = el.get("interlineado", 0.028) * H
        ytop = pad + el.get("margen_sup", 0.046) * H
        lin = np.zeros((m.shape[0] * 2, m.shape[1] * 2), np.uint8)
        for k in range(nl):
            q = _cl(prog - k)
            if q <= 0:
                break
            largo = 1.0 if k < nl - 1 else rng.uniform(0.15, 0.3)
            if k in el.get("cortas", []):
                largo = rng.uniform(0.35, 0.5)
            q = _ease_out(q)
            xa = pad + w * 0.13; xb = xa + (w * 0.74) * largo * q
            yv = ytop + k * inter + rng.uniform(-1, 1)
            if estilo == "texto":       # renglones finos de texto pequeño (párrafo)
                for wx in np.arange(xa, xb, rng.uniform(18, 34)):
                    cv2.line(lin, (int(wx * 2), int(yv * 2)), (int(min(xb, wx + rng.uniform(10, 26)) * 2), int(yv * 2)), 255, max(2, lw), cv2.LINE_AA)
            else:
                cv2.line(lin, (int(xa * 2), int(yv * 2)), (int(xb * 2), int(yv * 2 + rng.uniform(-2, 2))), 255, lw * 2, cv2.LINE_AA)
        lin = cv2.resize(lin, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        fill = fill * (1 - lin[..., None] * 0.92) + tinta * lin[..., None] * 0.92
        ray = _rayado(m.shape[0], m.shape[1], el.get("rayado_paso", 4.5), el.get("rayado", 0.10))
        fill = fill * ray[..., None]
        mm = m * fade
        C, A = _sprite(mm, None, gl, H, glow_color=el.get("glow_color", "#ffffff"), fill=fill)
        _sp[key] = (C, A)
    spr = _sp[key]
    ti = _cl((fr - f0 + 1) / max(el.get("entrada", 3), 1))
    sal = el.get("salida", 4)
    op = _ease_io(ti) * (1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1)) * el.get("opacidad", 1.0)
    cx, ytop = el.get("x", 0.483) * W, el.get("y", 0.129) * H
    h_, w_ = spr[1].shape
    s2, x, y = _place(spr, cx, ytop - pad + h_ / 2, zinfo, W, H)
    _over(f, s2, x, y, op)

def _resaltado(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 40)
    if not (f0 <= fr < f1):
        return
    px = el.get("alto", 0.063) * H
    sp, ox, base, tw = _text_spr(el["texto"], el.get("fuente", e["f_acento"]), px, e["blanco"], [[0.35, 0.004]], H)
    lf = fr - f0
    t = _cl((lf + 1) / el.get("barrido", 11))
    te = _ease_io(t)
    # caja
    bw, bh = int(tw + px * 0.34), int(px * 1.30)
    cx, cy = el.get("x", 0.484) * W, el.get("y", 0.423) * H
    key = ("box", bw, bh, el.get("color", e["resaltado"]))
    if key not in _sp:
        m = np.ones((bh, bw), np.float32)
        _sp[key] = _sprite(np.pad(m, 12), el.get("color", e["resaltado"]), [[0.25, 0.006]], H)
    C, A = _sp[key]
    cut = int(12 + bw * te)
    Ac = A.copy(); Ac[:, cut:] = 0
    Cc = C.copy(); Cc[:, cut:] = 0
    sal = el.get("salida", 4)
    op = 1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1)
    h_, w_ = A.shape
    s2, x, y = _place((Cc, Ac), cx, cy, zinfo, W, H)
    _over(f, s2, x, y, op * el.get("caja_op", 0.97))
    # palabra blanca: aparece con fundido y desenfoque mientras la caja la barre
    ti = _cl((lf + 1) / el.get("entrada", 8))
    s_ = sp
    if ti < 1:
        sg = 0.006 * H * (1 - ti)
        s_ = (cv2.GaussianBlur(sp[0], (0, 0), sg), cv2.GaussianBlur(sp[1], (0, 0), sg))
    h2, w2 = s_[1].shape
    s2, x, y = _place(s_, cx - tw / 2 - ox + w2 / 2, cy + px * 0.30 - base + h2 / 2, zinfo, W, H)
    _over(f, s2, x, y, op * (0.35 + 0.65 * _ease_io(ti)))

_SCR = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_SCR2 = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&/,.<>+*"

def _scramble(txt, lf, start, dur, seed, pool):
    n = len(txt)
    out = []
    for k, ch in enumerate(txt):
        tk = start + dur * (k + 1) / max(n, 1)          # se resuelve de izquierda a derecha
        appear = start + 0.25 * dur * k / max(n, 1)
        if lf < appear:
            out.append(" ")
        elif lf >= tk or ch == " ":
            out.append(ch)
        else:
            out.append(random.Random(seed * 1000 + lf * 37 + k).choice(pool))
    return "".join(out)

def _rotulo(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 90)
    if not (f0 <= fr < f1):
        return
    lf = fr - f0
    sal = el.get("salida", 3)
    op = 1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1)
    bx, by0, by1 = el.get("x", 0.2) * W, el.get("y0", 0.4625) * H, el.get("y1", 0.588) * H
    # barra: aparece como chispa (3 cuadros después del cargo) y crece hacia arriba y abajo en ~5 cuadros
    lb = lf - el.get("barra_inicio", 3)
    if lb >= 0:
        tb = _ease_out(_cl((lb + 1) / el.get("barra_dur", 5)))
        cyb = (by0 + by1) / 2
        hh = max(2, (by1 - by0) * (0.12 + 0.88 * tb))
        bwid = max(3, int(el.get("barra_w", 0.0075) * W))
        gl = e["barra_glow"]
        pad = _pad_for(gl, H)
        key = ("bar", int(hh), bwid, e["barra"])
        if key not in _sp:
            m = np.zeros((int(hh) + 2 * pad, bwid + 2 * pad), np.float32)
            m[pad:pad + int(hh), pad:pad + bwid] = 1
            _sp[key] = _sprite(m, e["barra"], gl, H)
        spr = _sp[key]
        _over(f, spr, bx - spr[1].shape[1] / 2, cyb - spr[1].shape[0] / 2, op * (0.6 + 0.4 * tb))
    # textos mono que se decodifican (medido: el cargo empieza en el cuadro 0 y se resuelve en ~9;
    # el nombre empieza en el 5 y se resuelve en ~10 más)
    tx = el.get("tx", 0.2565) * W
    for li, (key_t, pxf, yb, trk, pool, d0, dd) in enumerate((
            ("nombre", el.get("px_nombre", 0.0258), el.get("y_nombre", 0.5225), el.get("trk_nombre", 0.10), _SCR,
             el.get("nombre_inicio", 5), el.get("nombre_deco", 10)),
            ("cargo", el.get("px_cargo", 0.0172), el.get("y_cargo", 0.5555), el.get("trk_cargo", 0.02), _SCR2,
             el.get("cargo_inicio", 0), el.get("cargo_deco", 9)))):
        txt = el.get(key_t, "")
        if not txt or lf < d0:
            continue
        s_ = _scramble(txt, lf, d0, dd, li + 1, pool)
        sp, ox, base, tw = _text_spr(s_, e["f_mono"], pxf * H, e["blanco"], e["rotulo_glow"], H, tracking=trk)
        _over(f, sp, tx - ox, yb * H - base, op)

def _imagen(f, el, fr, W, H, e, zinfo, R):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 60)
    if not (f0 <= fr < f1):
        return
    w, h = int(el.get("w", 0.6) * W), int(el.get("h", 0.33) * H)
    rad = int(el.get("radio", 0.022) * H)
    gl = el.get("glow", [[0.30, 0.006], [0.22, 0.03]])
    pad = _pad_for(gl, H)
    lf = fr - f0
    src = R.source(el["src"])
    t = el.get("in", 0.0) + lf / R.fps * el.get("speed", 1.0)
    im = src.frame(t)
    sh, sw = im.shape[:2]
    k = max(w / sw, h / sh) * el.get("zoom_img", 1.0)
    im = cv2.resize(im, (int(sw * k) + 1, int(sh * k) + 1), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    oy, ox_ = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
    im = im[oy:oy + h, ox_:ox_ + w].astype(np.float32)
    ds = el.get("desat", 0.15)
    if ds:
        gy = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
        im = im * (1 - ds) + gy * ds
    key = ("imgm", w, h, rad, pad)
    if key not in _sp:
        m = _rrect_mask(w, h, rad, pad)
        fade = _fundido_inf(h, pad, el.get("fundido", [0.62, 1.0])[0], el.get("fundido", [0.62, 1.0])[1])
        ray = _rayado(h, w, el.get("rayado_paso", 4.5), el.get("rayado", 0.12))
        inner = cv2.erode((m > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(2, int(0.0026 * H)))
        borde = np.clip(m - inner.astype(np.float32), 0, 1)
        _sp[key] = (m, fade, ray, borde)
    m, fade, ray, borde = _sp[key]
    fill = np.zeros(m.shape + (3,), np.float32)
    fill[pad:pad + h, pad:pad + w] = im * ray[..., None]
    # borde luminoso que se dibuja recorriendo el perímetro desde arriba-izquierda (sentido horario)
    tb = _ease_out(_cl((lf + 1) / el.get("borde_dur", 9)))
    hh_, ww_ = m.shape
    yy, xx = np.mgrid[0:hh_, 0:ww_]
    ang = (np.degrees(np.arctan2(xx - ww_ / 2, -(yy - hh_ / 2))) + 360 - el.get("borde_desde", 315)) % 360
    bm = borde * (ang <= 360 * tb) * el.get("borde_op", 0.95) * np.clip(fade * 1.15, 0, 1)
    mm = m * fade
    col_b = _bgr("#ffffff")
    fill = fill * (1 - bm[..., None]) + col_b * bm[..., None]
    mm2 = np.maximum(mm, bm * 0.9)
    C, A = _sprite(mm2, None, gl, H, glow_color="#ffffff", fill=fill)
    ti = _cl((lf + 1) / max(el.get("entrada", 2), 1))
    sal = el.get("salida", 4)
    op = _ease_io(ti) * (1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1))
    cx, ytop = el.get("x", 0.5) * W, el.get("y", 0.125) * H
    s2, x, y = _place((C, A), cx, ytop - pad + A.shape[0] / 2, zinfo, W, H)
    _over(f, s2, x, y, op)

def _icono(S, estilo="nudo"):
    """Logotipo genérico inventado: tres pétalos redondeados entrelazados (contorno)."""
    m = np.zeros((S * 2, S * 2), np.uint8)
    c = S
    for k in range(3):
        a = k * 2 * np.pi / 3 - np.pi / 2
        cx, cy = c + 0.30 * S * math.cos(a), c + 0.30 * S * math.sin(a)
        cv2.ellipse(m, (int(cx), int(cy)), (int(0.52 * S), int(0.30 * S)), math.degrees(a) + 90, 0, 360, 255, max(2, int(S * 0.13)), cv2.LINE_AA)
    return cv2.resize(m, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

def _logo(f, el, fr, W, H, e, zinfo):
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 60)
    if not (f0 <= fr < f1):
        return
    w, h = int(el.get("w", 0.40) * W), int(el.get("h", 0.068) * H)
    rad = int(el.get("radio", 0.006) * H)
    gl = [[0.18, 0.006], [0.10, 0.03]]
    pad = _pad_for(gl, H)
    key = ("logo", w, h, el.get("texto", "Lumo"), e["placa"])
    if key not in _sp:
        m = _rrect_mask(w, h, rad, pad)
        fill = np.ones(m.shape + (3,), np.float32) * _bgr(el.get("placa", e["placa"]))
        tinta = _bgr(el.get("tinta", e["placa_tinta"]))
        S = int(h * 0.78)
        ic = _icono(S)
        ix, iy = pad + int(h * 0.14), pad + (h - S) // 2
        ink = np.zeros(m.shape, np.float32)
        ink[iy:iy + S, ix:ix + S] = ic
        px = h * 0.74
        tm, ox, base, tw = _text_mask(el.get("texto", "Lumo"), el.get("fuente", "sans"), px, 0)
        ty = pad + int(h * 0.5 + px * 0.36) - base
        tx = ix + S + int(h * 0.12)
        hh, ww = tm.shape
        hh = min(hh, m.shape[0] - ty); ww = min(ww, m.shape[1] - tx)
        ink[ty:ty + hh, tx:tx + ww] = np.maximum(ink[ty:ty + hh, tx:tx + ww], tm[:hh, :ww])
        fill = fill * (1 - ink[..., None] * 0.85) + tinta * ink[..., None] * 0.85
        fill = fill * _rayado(m.shape[0], m.shape[1], 4.5, 0.06)[..., None]
        _sp[key] = _sprite(m * el.get("alfa", 0.88), None, gl, H, glow_color="#bdbdbd", fill=fill)
    spr = _sp[key]
    lf = fr - f0
    ti = _cl((lf + 1) / max(el.get("entrada", 4), 1))
    sal = el.get("salida", 2)
    op = _ease_io(ti) * (1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1))
    cx, cy = el.get("x", 0.5) * W, el.get("y", 0.305) * H
    s2, x, y = _place(spr, cx, cy, zinfo, W, H)
    _over(f, s2, x, y, op)

R_ = [None]

# ----------------------------------------------------------------------------- otros formatos (16:9, 1:1)
# Los tamaños se midieron en fracción del ALTO de un cuadro 9:16. En horizontal esa unidad queda a la mitad, así
# que la capa se dibuja con una unidad de tamaño H·k ("escala") y las posiciones verticales se dejan en fracción
# del alto real. Vertical: k = 1 y nada de esto corre (camino nativo intacto).
_YDEF = {"fichas": {"y": 0.33}, "clave": {"y": 0.42}, "pastel": {"y": 0.30}, "resaltado": {"y": 0.423}, "documento": {"y": 0.129},
         "imagen": {"y": 0.125}, "logo": {"y": 0.305}}
_WH = {"documento": (0.474, 0.36), "imagen": (0.6, 0.33), "logo": (0.40, 0.068)}

def _k_escala(g, W, H):
    k = g.get("escala")
    if k is None:
        fm = PE.fmt(W, H) if PE else "v"
        # un EDL que fija estilo.sub_px ya viene calibrado a mano en fracción del alto (p. ej. edl_ailab_169.json)
        k = 1.0 if fm == "v" or "sub_px" in g.get("estilo", {}) else (1.6 if fm == "h" else 1.25)
    return float(k)

def _reescala(g, W, H, k):
    """Copia de la capa con las y (fracción del alto real) divididas entre k, para dibujarla con unidad H·k."""
    if "_esc" in g:
        return g["_esc"]
    hz = PE.fmt(W, H) == "h"
    ydef = (lambda y: 0.40 + (y - 0.30) * k) if hz else (lambda y: y)     # zona de gráficos centrada en y 0.40
    q = dict(g)
    q["frases"] = [dict(sp, y=sp["y"] / k) if "y" in sp else sp for sp in g["frases"]] if g.get("frases") else g.get("frases")
    q["zoom"] = [dict(z, cy=z.get("cy", 0.5) / k) for z in g.get("zoom", [])]
    els = []
    for el in g.get("elementos", []):
        el = dict(el); tp = el["tipo"]
        for kk, v in _YDEF.get(tp, {}).items():
            el[kk] = el.get(kk, ydef(v)) / k
        if tp in _WH:                      # tarjetas: w/h explícitos son fracción del cuadro; por defecto, la forma nativa
            w0, h0 = _WH[tp]
            el.setdefault("w", w0 * 0.5625 * 0.5625 * k if hz else w0)
            el["h"] = el["h"] / k if "h" in el else h0
        if tp == "guia":
            el["puntos"] = [[p[0], p[1] / k] for p in el["puntos"]]
            el["ty"] = el["ty"] / k
        if tp == "rotulo":                 # en horizontal va abajo a la izquierda
            for kk, vv, vh in (("y0", 0.4625, 0.50), ("y1", 0.588, 0.70), ("y_nombre", 0.5225, 0.596), ("y_cargo", 0.5555, 0.649)):
                el[kk] = el.get(kk, vh if hz else vv) / k
            if hz:
                el.setdefault("x", 0.06); el.setdefault("tx", 0.087)
            el.setdefault("barra_w", 0.0075 * 1080 * k / 1.7778 / W * (H / 1080.0))
        els.append(el)
    q["elementos"] = els
    q["_k"] = k
    g["_esc"] = q
    return q

def sl_capa(frame, g, lf, W, H, seed, R):
    """Capa completa. g: {palabras, t0, f0, frases[], cursiva[], rojas[], zoom[], elementos[], preset, estilo, escala}.
    lf = cuadro local de la capa (la capa global debe empezar en 0 para que los cuadros sean globales).
    escala: unidad de tamaño = alto·escala (1 en vertical; 1.6 en 16:9 y 1.25 en 1:1 si no se indica)."""
    R_[0] = R
    k = _k_escala(g, W, H)
    if abs(k - 1) > 1e-6:
        g = _reescala(g, W, H, k)
        H = H * k
    fr = lf + g.get("start", 0)
    e = _st(g)
    if g.get("_k"):                        # subtítulo: en 16:9 baja a y 0.84 si el EDL no dice otra cosa
        if "sub_y" not in g.get("estilo", {}) and PE.fmt(W, H / k) == "h":
            e["sub_y"] = 0.84
        e["sub_y"] = e["sub_y"] / k
    zinfo = _zoom_at(g, fr)
    zinfo = _zoom_at(g, fr)
    els = sorted(g.get("elementos", []), key=lambda el: el.get("z", -1 if el.get("detras") else 0))
    for el in els:
        tp = el["tipo"]
        if tp == "clave":
            _clave(frame, el, fr, W, H, e, zinfo)
        elif tp == "pastel":
            _pastel(frame, el, fr, W, H, e, zinfo)
        elif tp == "guia":
            _guia(frame, el, fr, W, H, e, zinfo)
        elif tp == "documento":
            _documento(frame, el, fr, W, H, e, zinfo)
        elif tp == "resaltado":
            _resaltado(frame, el, fr, W, H, e, zinfo)
        elif tp == "rotulo":
            _rotulo(frame, el, fr, W, H, e, zinfo)
        elif tp == "imagen":
            _imagen(frame, el, fr, W, H, e, zinfo, R)
        elif tp == "logo":
            _logo(frame, el, fr, W, H, e, zinfo)
        elif tp == "fichas":
            _fichas(frame, el, fr, W, H, e, zinfo)
    if g.get("palabras") is not None:
        _dibuja_sub(frame, g, fr, W, H, e, zinfo)

# ----------------------------------------------------------------------------- fichas de iconos
def _icono(d, n, t, S):
    """Icono de línea dibujado en un lienzo S×S (t = grosor)."""
    P = lambda *q: [(x * S, y * S) for x, y in q]
    L = lambda *q: d.line(P(*q), fill=255, width=t, joint="curve")
    if n == "lapiz":
        L((.30, .72), (.34, .56), (.66, .24), (.78, .36), (.46, .68), (.30, .72)); L((.58, .32), (.70, .44))
    elif n == "play":
        d.polygon(P((.36, .28), (.74, .50), (.36, .72)), fill=255)
    elif n == "chat":
        d.rounded_rectangle(P((.24, .28), (.76, .62)), radius=S * .08, outline=255, width=t); L((.38, .62), (.34, .76), (.52, .62))
    elif n == "codigo":
        L((.38, .34), (.22, .50), (.38, .66)); L((.62, .34), (.78, .50), (.62, .66)); L((.55, .28), (.45, .72))
    elif n == "duda":
        L((.36, .38), (.40, .28), (.52, .24), (.64, .32), (.62, .44), (.50, .54), (.50, .62)); d.ellipse(P((.455, .70), (.545, .79)), fill=255)
    elif n == "lista":
        for y in (.32, .50, .68):
            L((.42, y), (.76, y)); d.ellipse(P((.24, y - .04), (.32, y + .04)), fill=255)
    elif n == "palomita":
        L((.26, .52), (.44, .70), (.76, .32))
    else:                                                      # cualquier otra cosa: 1–2 letras
        f = _font("sans", int(S * .42)); d.text((S / 2, S / 2), n[:2], font=f, fill=255, anchor="mm")

def _fichas(f, el, fr, W, H, e, zinfo):
    """Fichas cuadradas con icono, inclinadas y apagadas, DETRÁS de la palabra clave (usa "z": -1). lista: ["duda", "lista"] o
    [["duda", "#colorfondo"], ...]; x, y centro del grupo; alto de cada ficha; separa (del ancho); inclina grados; f0, f1."""
    f0, f1 = el["f0"], el.get("f1", el["f0"] + 60)
    if not (f0 <= fr < f1):
        return
    lado = int(el.get("alto", .105) * H)
    L = el["lista"]
    sal = el.get("salida", 3)
    for n, it in enumerate(L):
        ic, col = it if isinstance(it, list) else (it, ["#3b1030", "#23164a", "#4a1414"][n % 3])
        t0 = f0 + n * el.get("cada", 2)
        if fr < t0:
            continue
        ang = (n - (len(L) - 1) / 2) * -2 * el.get("inclina", 11) / max(len(L) - 1, 1)
        key = ("ficha", ic, col, lado, round(ang, 1))
        if key not in _sp:
            pad = int(lado * .42); S = lado + 2 * pad
            m = Image.new("L", (S * 2, S * 2), 0)
            ImageDraw.Draw(m).rounded_rectangle((pad * 2, pad * 2, (pad + lado) * 2, (pad + lado) * 2), radius=lado * .44, fill=255)
            ic_ = Image.new("L", (lado * 2, lado * 2), 0); _icono(ImageDraw.Draw(ic_), ic, int(lado * .13), lado * 2)
            g = Image.new("L", (S * 2, S * 2), 0); g.paste(ic_, (pad * 2, pad * 2))
            q = lambda im: np.asarray(im.rotate(ang, resample=Image.BICUBIC).resize((S, S), Image.LANCZOS), np.float32) / 255
            mk, gi = q(m), q(g)
            yy = np.linspace(1.25, .75, S, dtype=np.float32)[:, None, None]
            fill = _bgr(col)[None, None] * yy * (1 - gi[..., None]) + _bgr(el.get("tinta", "#b9a9c9"))[None, None] * gi[..., None]
            _sp[key] = _sprite(mk, col, [[.35, .012], [.25, .035]], H, fill=fill)
        t = _ease_out((fr - t0 + 1) / 6)
        op = el.get("opacidad", .85) * min(t * 1.2, 1) * (1.0 if fr < f1 - sal else (f1 - fr) / max(sal, 1))
        cx = (el.get("x", .5) + (n - (len(L) - 1) / 2) * el.get("separa", .26)) * W
        cy = el.get("y", .33) * H + (1 - t) * lado * .35 + math.sin(fr * .07 + n * 2) * lado * .018
        s2, x, y = _place(_sp[key], cx, cy, zinfo, W, H)
        _over(f, s2, x, y, op)

# ----------------------------------------------------------------------------- fondo y etalonaje
_mk = {}

def sl_plato(R, s, i, k):
    """Plano general de estudio oscuro: material 4:3 pequeño abajo-centro, fondo gris con piso iluminado.
    s: src, in, mat {w, y, feather}, fondo {centro, borde}, piso {y, brillo}."""
    W, H = R.W, R.H
    key = ("plato", W, H, json.dumps(s.get("fondo", {})), json.dumps(s.get("piso", {})), json.dumps(s.get("mat", {})))
    if key not in _mk:
        fd = s.get("fondo", {}); ps = s.get("piso", {}); mt = s.get("mat", {})
        if PE.fmt(W, H) == "h":            # 16:9: material más chico (alto ≈ 56 % del cuadro) y piso más abajo
            mt = dict({"w": 0.42, "y": 0.60}, **mt); ps = dict({"y": 0.74}, **ps)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cxf, cyf = fd.get("cx", 0.5) * W, fd.get("cy", 0.47) * H
        d = np.sqrt(((xx - cxf) / (0.62 * W)) ** 2 + ((yy - cyf) / (0.34 * H)) ** 2)
        lum = fd.get("borde", 22) + (fd.get("centro", 104) - fd.get("borde", 22)) * np.exp(-d ** 2 * 1.1)
        fy = ps.get("y", 0.615) * H
        floor = ps.get("brillo", 46) * np.exp(-np.clip(yy - fy, 0, None) / (0.05 * H)) * (yy > fy) * np.exp(-((xx - W / 2) / (0.42 * W)) ** 2)
        line = ps.get("linea", 30) * np.exp(-((yy - fy) / (0.004 * H)) ** 2) * np.exp(-((xx - W / 2) / (0.45 * W)) ** 2)
        bg = np.clip(lum + floor + line, 0, 255)
        tint = np.array(fd.get("tinte", [1.0, 1.0, 1.0]), np.float32)
        bgc = np.clip(bg[..., None] * tint, 0, 255).astype(np.uint8)
        mw = int(mt.get("w", 0.66) * W); mh = int(mw * mt.get("ar", 0.75))
        my = int(mt.get("y", 0.545) * H - mh / 2); mx = (W - mw) // 2
        if "x" in mt:                      # material a un costado (16:9 con los gráficos al otro lado)
            mx = int(mt["x"] * W - mw / 2)
        mx = min(max(mx, 0), W - mw); my = min(max(my, 0), max(H - mh, 0)); mh = min(mh, H)
        m = np.zeros((H, W), np.float32)
        m[my:my + mh, mx:mx + mw] = 1
        fe = mt.get("feather", 0.26)
        m = cv2.GaussianBlur(m, (0, 0), fe * mw * 0.5)
        m = (np.clip(m * 1.6 - 0.3, 0, 1) * 255).astype(np.uint8)
        _mk[key] = (bgc, cv2.merge([m, m, m]), (mx, my, mw, mh))
    bgc, m3, (mx, my, mw, mh) = _mk[key]
    if not s.get("src"):
        return bgc.copy()
    src = R.source(s["src"])
    dur_src = max(src.n / src.sfps, 0.5) if not src.is_img and src.n > 0 else 1e9
    t = (s.get("in", 0.0) + i / R.fps * s.get("speed", 1.0)) % dur_src
    im = src.frame(t)
    im = cv2.resize(im, (mw, mh), interpolation=cv2.INTER_AREA)
    gl = s.get("mat", {}).get("ganancia", 0.62)
    im = cv2.convertScaleAbs(im, alpha=gl, beta=s.get("mat", {}).get("negro", -6))
    layer = bgc.copy()
    layer[my:my + mh, mx:mx + mw] = im
    inv = cv2.bitwise_not(m3)
    out = cv2.add(cv2.multiply(layer, m3, scale=1 / 255), cv2.multiply(bgc, inv, scale=1 / 255))
    return out

def sl_etalon(f, p, i, s, R):
    """Etalonaje medido del fondo: saturación 0.35–0.5, gris oscuro, viñeta lateral (0.62 en los bordes a media
    altura) y caída a negro abajo (de y 0.60 a 0.86) y arriba. Se aplica con "pre": true (debajo de los gráficos)."""
    W, H = R.W, R.H
    key = ("et", W, H, json.dumps({k: v for k, v in p.items() if k not in ("start", "dur", "type", "pre")}, sort_keys=True))
    if key not in _mk:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        yn, xn = yy / H, (xx - W / 2) / (W / 2)
        lat = 1 - p.get("lateral", 0.38) * np.clip(np.abs(xn) ** 2.2, 0, 1)
        b0, b1 = p.get("abajo", [0.78, 1.0] if PE.fmt(W, H) == "h" else [0.64, 0.86])
        ab = 1 - (1 - p.get("abajo_min", 0.03)) * np.clip((yn - b0) / (b1 - b0), 0, 1) ** 1.25
        a0, a1 = p.get("arriba", [0.0, 0.18])
        ar = 1 - p.get("arriba_fuerza", 0.0) * (1 - np.clip((yn - a0) / max(a1 - a0, 1e-3), 0, 1))
        m = (np.clip(lat * ab * ar, 0, 1) * 255).astype(np.uint8)
        _mk[key] = cv2.merge([m, m, m])
    sat = p.get("saturacion", 0.45)
    if sat != 1:
        gy = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.addWeighted(f, sat, gy, 1 - sat, 0)
    tint = p.get("tinte", [1.0, 1.0, 1.0])            # BGR (el original es casi neutro)
    if tint != [1, 1, 1]:
        b, g_, r = cv2.split(f)
        f = cv2.merge([cv2.convertScaleAbs(b, alpha=tint[0]), cv2.convertScaleAbs(g_, alpha=tint[1]), cv2.convertScaleAbs(r, alpha=tint[2])])
    f = cv2.convertScaleAbs(f, alpha=p.get("ganancia", 0.78), beta=p.get("negro", -4))
    return cv2.multiply(f, _mk[key], scale=1 / 255)

# intensidades medidas del destello (por cuadro) en el corte de 7.2 s: -2..+4 respecto al corte
CURVA_DESTELLO = [0.10, 0.62, 1.0, 0.92, 0.42, 0.14, 0.0]

def sl_destello(f, p, i, s, R):
    """Destello cálido. p: start, dur, curva (intensidad por cuadro desde start), tono "rojo" (sin amarillo)."""
    cur = p.get("curva", CURVA_DESTELLO)
    j = i - p.get("start", 0)
    if j < 0 or j >= len(cur):
        return f
    q = cur[j]
    if q <= 0:
        return f
    W, H = R.W, R.H
    key = ("fl", W, H, p.get("cx", 0.35), p.get("cy", 0.3))
    if key not in _mk:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - p.get("cx", 0.35) * W) / W) ** 2 + ((yy - p.get("cy", 0.3) * H) / H) ** 2)
        rng = np.random.default_rng(6)                # manchas de película quemada: la orilla cae a naranja y rojo
        n = cv2.resize(rng.random((9, 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - 0.5
        _mk[key] = np.clip(1.22 - d * 0.95 + n * 0.42, 0.42, 1.0).astype(np.float32)
    sp = _mk[key]
    r = np.clip(q * 2.6 * sp, 0, 1)
    gch = np.clip((q * sp - 0.18) / 0.62, 0, 1) ** 1.2
    bch = np.clip((q * sp - 0.45) / 0.55, 0, 1) ** 1.6 * 0.88
    if p.get("tono") == "rojo":                      # para piezas roja, negra y blanca: el destello pasa de rojo a blanco sin amarillo
        gch = bch = np.clip((q * sp - 0.55) / 0.55, 0, 1) ** 1.3 * 0.8
    L = (np.dstack([bch, gch, r]) * 255).astype(np.uint8)
    # trama "screen": 255 - (255-f)(255-L)/255
    return cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(f), cv2.bitwise_not(L), scale=1 / 255))

# ============================================================================= estudio por capas (sl_estudio)
_EST = {}

def _capa(R, ruta):
    p = ruta if os.path.isabs(ruta) else os.path.join(R.base, ruta)
    if p not in _EST:
        im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if im is None:
            raise SystemExit(f"Falta la capa del estudio: {p} (viene en src/; hacer_estudio.py la vuelve a armar)")
        if im.shape[2] == 3:
            im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
        a = im[..., 3:].astype(np.float32) / 255
        _EST[p] = np.dstack([im[..., :3] * a, im[..., 3]]).astype(np.uint8)         # premultiplicada: se escala sin orillas claras
    return _EST[p]

def _fondo_general(W, H, piso, luz):
    """Ciclorama gris: resplandor detrás de la mesa, orilla de piso encendida y caída a negro."""
    k = ("gen", W, H, piso, luz)
    if k not in _EST:
        w, h = W // 4, H // 4
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = min(w, h)
        x, y = (xx - w / 2) / u, (yy - piso * h) / u
        pared = np.exp(-((x / .72) ** 2 + ((y + .20) / .46) ** 2)) * 78 + np.exp(-((x / 1.5) ** 2 + ((y + .1) / .9) ** 2)) * 20 + 5
        borde = np.exp(-np.abs(y) / .012) * np.exp(-(x / .62) ** 2) * 70
        suelo = np.exp(-np.maximum(y, 0) / .13) * np.exp(-(x / .66) ** 2) * 92 + 2
        m = np.clip(y / .006 + .5, 0, 1)
        g = pared * (1 - m) + suelo * m + borde * .5
        g = cv2.resize(g * luz, (W, H), interpolation=cv2.INTER_CUBIC)
        g += np.random.default_rng(4).normal(0, .9, (H, W)).astype(np.float32)          # sin bandas en el degradado
        _EST[k] = np.clip(np.stack([g * 1.03, g, g * .985], -1), 0, 255).astype(np.uint8)
    return _EST[k]

def _fondo_medio(W, H, luz, lado):
    k = ("med", W, H, luz, lado)
    if k not in _EST:
        w, h = W // 4, H // 4
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        x, y = xx / w - lado, yy / h - .22
        g = 92 * np.exp(-((x * w / max(w, h) / .62) ** 2 + (y / .62) ** 2)) + 26
        g = cv2.resize(g * luz, (W, H), interpolation=cv2.INTER_CUBIC) + np.random.default_rng(5).normal(0, .9, (H, W)).astype(np.float32)
        _EST[k] = np.clip(np.stack([g * 1.09, g * 1.01, g * .93], -1), 0, 255).astype(np.uint8)
    return _EST[k]

def _pega(f, im, x, y, alto, ang, luz, blur):
    """Capa premultiplicada con su punto (0.5, 1.0) —o el centro si "alto" manda— en (x, y) px."""
    H, W = f.shape[:2]
    h, w = im.shape[:2]
    s = alto / h
    M = cv2.getRotationMatrix2D((w / 2, h), ang, s)
    M[0, 2] += x - w / 2; M[1, 2] += y - h
    c = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if blur > .6:
        c = cv2.GaussianBlur(c, (0, 0), blur)
    a = cv2.cvtColor(c[..., 3], cv2.COLOR_GRAY2BGR)
    b = c[..., :3] if luz == 1 else cv2.convertScaleAbs(c[..., :3], alpha=luz)
    return cv2.add(cv2.multiply(f, 255 - a, scale=1 / 255), b), c[..., 3]

def sl_estudio(R, s, i, k):
    """Estudio armado por capas recortadas (ver hacer_estudio.py). plano: "general" (mesa y dos personas) | "medio" (una persona).
    capas: [{"src", "x", "y" (dónde se apoya la base), "alto" (del cuadro), "z" (0 fondo … 1 frente: paralaje), "vaiven" grados,
    "luz", "blur" px, "refleja"}]. zoom [a, b] con ease (se dibuja nítido: no uses "cam"); cx, cy = centro del zoom; deriva [dx, dy]."""
    W, H = R.W, R.H
    dur = max(s["dur"] - 1, 1)
    e = PE.EASE[s.get("ease", "out")](PE.clamp(i / dur))
    z0, z1 = s.get("zoom", [1.0, 1.0])
    zz = z0 + (z1 - z0) * e
    dx, dy = s.get("deriva", [0, 0])
    cx, cy = s.get("cx", .5) * W, s.get("cy", .5) * H
    med = s.get("plano", "general") == "medio"
    piso = s.get("piso", .605)
    late = 1 + .012 * math.sin(i * .37) + .008 * math.sin(i * .91 + 1)                   # la luz nunca está clavada
    fondo = _fondo_medio(W, H, s.get("luz", 1.0), s.get("lado", .3)) if med else _fondo_general(W, H, piso, s.get("luz", 1.0))
    zf = zz if not med else 1 + (zz - 1) * .4
    if abs(zf - 1) > 1e-3:
        fondo = cv2.warpAffine(fondo, np.float32([[zf, 0, cx * (1 - zf)], [0, zf, cy * (1 - zf)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    f = cv2.convertScaleAbs(fondo, alpha=late)
    t = i + s.get("fase", 0)
    for n, c in enumerate(s["capas"]):
        im = _capa(R, c["src"])
        zc = 1 + (zz - 1) * (1 + (c.get("z", .5) - .5) * .5)
        x = cx + (c["x"] * W - cx) * zc + dx * W * (e - .5) * (.4 + c.get("z", .5) * 1.6)
        y = cy + (c["y"] * H - cy) * zc + dy * H * (e - .5) * (.4 + c.get("z", .5) * 1.6)
        al = c["alto"] * H * zc * (1 + c.get("respira", 0) * math.sin(t * .105 + n * 1.7))
        ang = c.get("vaiven", 0) * (math.sin(t * .061 + n * 2.1) + .5 * math.sin(t * .139 + n))
        if c.get("refleja"):                              # sombra y reflejo en el piso
            r = cv2.flip(im, 0)
            sh = np.zeros_like(f)
            h_, w_ = im.shape[:2]
            q = al * .55 / h_
            M = np.float32([[al / h_, 0, x - w_ / 2 * al / h_], [0, q, y]])
            cc = cv2.GaussianBlur(cv2.warpAffine(r, M, (W, H), flags=cv2.INTER_AREA)[..., 3], (0, 0), H * .004)
            cae = np.clip(1 - (np.arange(H, dtype=np.float32) - y) / max(al * .5, 1), 0, 1)[:, None]
            f = cv2.multiply(f, cv2.cvtColor(255 - (cc * cae * c["refleja"]).astype(np.uint8), cv2.COLOR_GRAY2BGR), scale=1 / 255)
        f, _ = _pega(f, im, x, y, al, ang, c.get("luz", 1), c.get("blur", 0) * min(W, H) / 1080)
    if s.get("polvo", 1):
        rng = np.random.default_rng(3)
        lay = np.zeros((H // 2, W // 2), np.uint8)
        for q in range(46):
            px, py, d, v = rng.random(), rng.random(), rng.uniform(.3, 1), rng.uniform(.4, 1.3)
            X, Y = (px + math.sin(i * .02 * v + q) * .012) % 1, (py - i * .0009 * v * d) % 1
            cv2.circle(lay, (int(X * W / 2), int(Y * H / 2)), 1 if d < .8 else 2, int(70 * d * (.6 + .4 * math.sin(i * .11 + q))), -1, cv2.LINE_AA)
        lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), .8), (W, H))
        f = cv2.add(f, cv2.cvtColor(cv2.convertScaleAbs(lay, alpha=.55 * s.get("polvo", 1)), cv2.COLOR_GRAY2BGR))
    return f


SHOTS = {"sl_plato": sl_plato, "sl_estudio": sl_estudio}
GFX = {"sl_capa": sl_capa}
TRANS = {}
POST = {"sl_etalon": sl_etalon, "sl_destello": sl_destello}
