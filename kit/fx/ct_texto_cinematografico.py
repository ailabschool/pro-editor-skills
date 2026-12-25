"""ct_ · Texto cinematográfico (reel DgNl2dyTFm7): tipografía neón sobre material que corta por debajo.

GFX  ct_texto   Capa de texto completa de un video: lista de "piezas" (golpe, bloque, frase, sub) con el cuadro
                exacto de cada palabra. Las palabras entran por CORTE, en su lugar final (la frase se maqueta
                completa desde el inicio) y la pieza se queda quieta mientras el fondo corta.
SHOTS ct_fondo  Fondo generado (luces de ciudad desenfocadas) para cuando no hay material.
SHOTS ct_casete Cortinilla de serie: tu objeto recortado (casete, libro, cámara…) flota casi a oscuras con luz de color y
                otros iguales pasan desenfocados. Sin título: solo el subtítulo, como en el reel.

Todo se compone en uint8: cada estado de una pieza (n palabras visibles) se cachea como capa premultiplicada
(color + alfa inversa) del tamaño de su caja; por cuadro solo hay un multiply + add sobre esa caja.
"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")

_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
# nombre -> (archivo en kit/fonts, ejes variables o None)
FUENTES = {
    "sans_golpe":  ("ct/BarlowCondensed-ExtraBold.ttf", None),          # ≈ Futura Condensed ExtraBold del original
    "sans_bloque": ("ct/BarlowSemiCondensed-ExtraBold.ttf", None),      # palabras blancas del bloque (algo más anchas)
    "serif":       ("ct/Fraunces-var.ttf", {"opsz": 88, "wght": 400, "SOFT": 0, "WONK": 0}),
    "serif_it":    ("ct/Fraunces-Italic-var.ttf", {"opsz": 100, "wght": 850, "SOFT": 0, "WONK": 0}),   # acento *negrita cursiva*
    "serif_sub":   ("ct/RobotoSerif-Condensed75-460.ttf", None),
    "mont_black":  ("Montserrat-Black.ttf", None),
    "mont_bold":   ("Montserrat-Bold.ttf", None),
    "mont_semi":   ("Montserrat-SemiBold.ttf", None),
}
_EJES = {"Optical Size": "opsz", "Weight": "wght", "Softness": "SOFT", "Wonky": "WONK", "Width": "wdth"}

# Estilos medidos en el original (1080x1920). Alturas en fracción del ALTO del cuadro.
#   alto: altura de la letra de referencia ("H" si ref=cap, "h" si ref=asc)   color/glow en hex
#   glow: [a0, L]  -> alfa del resplandor = a0 · exp(−d / (L·alto_cuadro)), d = distancia en px al borde de la letra
#   sombra: [k, Ls] -> alfa de la sombra negra = k · exp(−(d / (Ls·alto_cuadro))²)   (va debajo del resplandor)
AMARILLO, AMARILLO_SUB, BLANCO = "#fcff1e", "#f4fd34", "#fefefe"
ESTILOS = {
    "golpe":  {"fuente": "sans_golpe",  "ref": "cap", "alto": 0.0680, "color": AMARILLO, "glow_color": "#fff500",
               "glow": [0.32, 0.0110], "sombra": [0.30, 0.0105], "track": 0.022},
    "grande": {"fuente": "sans_bloque", "ref": "cap", "alto": 0.0610, "color": BLANCO, "glow_color": "#f0fff6",
               "glow": [0.42, 0.0062], "sombra": [0.12, 0.0090], "track": 0.012},
    "serif":  {"fuente": "serif", "acento": "serif_it", "ref": "asc", "alto": 0.0292, "color": AMARILLO_SUB, "glow_color": "#fff500",
               "glow": [0.42, 0.0073], "sombra": [0.18, 0.0073], "track": 0.0, "esc_acento": 1.0},
    "sub":    {"fuente": "serif_sub", "acento": "serif_it", "ref": "cap", "alto": 0.0180, "color": "#eff43e", "glow_color": None,
               "glow": None, "sombra": [0.80, 0.0030], "track": 0.004},
}
# Interlineado: distancia en fracción del alto entre la línea base de una línea y el tope de la siguiente.
HUECO = {("serif", "serif"): 0.0078, ("serif", "grande"): 0.0130, ("grande", "grande"): 0.0120, ("grande", "serif"): 0.0090,
         ("golpe", "golpe"): 0.0150, ("sub", "sub"): 0.0080}
CENTRO_Y = {"golpe": 0.4995, "bloque": 0.4995, "frase": 0.4955, "sub": 0.681}

# En horizontal el subtítulo pequeño baja al tercio inferior (en 9:16 va a 0.681 para librar el pie de Reels).
CENTRO_Y_H = {"sub": 0.855}

_fc, _ref, _capas, _maq = {}, {}, {}, {}

def _alto_ref(W, H):
    """Alto de referencia de las medidas (tomadas a 1080x1920). En vertical es el alto del cuadro (camino nativo);
    en 16:9 y cuadrado es lado corto × 16/9, así la letra mide lo mismo respecto al lado corto."""
    return H if PE.fmt(W, H) == "v" else PE.corto(W, H) * 16 / 9.0

def _fuente(nombre, px):
    k = (nombre, px)
    if k not in _fc:
        arch, ejes = FUENTES[nombre] if nombre in FUENTES else (nombre, None)
        p = arch if os.path.isabs(arch) else os.path.join(_DIR, arch)
        f = ImageFont.truetype(p, px)
        if ejes:
            vals = []
            for a in f.get_variation_axes():
                n = a["name"]; n = n.decode() if isinstance(n, bytes) else n
                vals.append(ejes.get(_EJES.get(n, n), a["default"]))
            f.set_variation_by_axes(vals)
        _fc[k] = f
    return _fc[k]

def _px_para(nombre, ref, alto_px):
    """Tamaño de fuente (px) para que la 'H' (cap) o la 'h' (asc) mida alto_px."""
    k = (nombre, ref)
    if k not in _ref:
        b = _fuente(nombre, 400).getbbox("H" if ref == "cap" else "h", anchor="ls")
        _ref[k] = -b[1] / 400.0
    return max(4, int(round(alto_px / _ref[k])))

def _estilo(g, nombre, linea=None):
    e = dict(ESTILOS[nombre if nombre in ESTILOS else "serif"])
    e.update((g.get("estilos") or {}).get(nombre, {}))
    if linea:
        for k in ("color", "color_acento", "glow_color", "alto", "fuente", "acento", "track", "glow", "sombra"):
            if k in linea:
                e[k] = linea[k]
    return e

def _palabras(linea):
    """[["texto", cuadro], ...]; *texto* = acento (negrita cursiva). Devuelve (texto, cuadro, acento)."""
    out = []
    for w, f in linea["p"]:
        ac = w.startswith("*") and w.endswith("*") and len(w) > 2
        out.append((w.strip("*") if ac else w, int(f), ac))
    return out

def _maqueta(g, pi, W, H):
    """Maqueta la pieza completa una vez: posición final de cada palabra."""
    k = (id(g), pi)
    if k in _maq:
        return _maq[k]
    p = g["piezas"][pi]
    tipo = p.get("t", "frase")
    Hr = _alto_ref(W, H)
    esc = float(p.get("esc", 1.0))
    lineas, total = _lineas(g, p, W, Hr, esc)
    amax = max([ln["ancho"] for ln in lineas] or [0])
    lim = 0.94 * W if PE.fmt(W, H) == "v" else (PE.area_segura(W, H)[2] - PE.area_segura(W, H)[0]) * W
    if amax > lim:                              # la línea más ancha no cabe: se reduce la pieza entera
        lineas, total = _lineas(g, p, W, Hr, esc * lim / amax)
    cen = dict(CENTRO_Y, **({"v": {}, "c": {"sub": 0.79}}.get(PE.fmt(W, H), CENTRO_Y_H)))
    cy = p.get("y", (g.get("centros") or {}).get(tipo, cen.get(tipo, 0.5))) * H
    cx = p.get("x", 0.5) * W
    y0 = cy - total / 2
    x0b, x1b, y0b, y1b = 1e9, -1e9, 1e9, -1e9
    for ln in lineas:
        ln["base"] = y0 + ln["y"]
        ln["x0"] = cx - ln["ancho"] / 2 + ln["dx"]
        x0b = min(x0b, ln["x0"]); x1b = max(x1b, ln["x0"] + ln["ancho"])
        y0b = min(y0b, ln["base"] - ln["alto"] * 1.25); y1b = max(y1b, ln["base"] + ln["alto"] * 0.5)
    pad = int(0.05 * Hr)
    caja = (max(0, int(x0b) - pad), max(0, int(y0b) - pad), min(W, int(x1b) + pad), min(H, int(y1b) + pad))
    frames = sorted({w["f"] for ln in lineas for w in ln["ws"]})
    _maq[k] = {"lineas": lineas, "caja": caja, "frames": frames}
    return _maq[k]

def _lineas(g, p, W, H, esc):
    """Líneas de la pieza con el ancho y la posición de cada palabra (H = alto de referencia)."""
    lineas, y, prev = [], 0.0, None
    for ln in p["lineas"]:
        en = ln.get("e", "serif")
        e = _estilo(g, en, ln)
        alto = e["alto"] * H * esc
        px = _px_para(e["fuente"], e["ref"], alto)
        f = _fuente(e["fuente"], px)
        fa = _fuente(e.get("acento", e["fuente"]), int(round(px * e.get("esc_acento", 1.0))))
        if prev is not None:
            y += (g.get("huecos") or {}).get(prev + ">" + en, HUECO.get((prev, en), 0.010)) * H * esc + alto
        else:
            y += alto
        tr = e.get("track", 0) * px
        esp = f.getlength(" ") + tr
        ws, x = [], 0.0
        for (txt, fr, ac) in _palabras(ln):
            ff = fa if ac else f
            wpx = sum(ff.getlength(c) + tr for c in txt) - tr
            ws.append({"txt": txt, "f": fr, "font": ff, "x": x, "w": wpx, "tr": tr, "col": e.get("color_acento", e["color"]) if ac else e["color"]})
            x += wpx + esp
        ancho = x - esp
        lineas.append({"e": e, "y": y, "ws": ws, "ancho": ancho, "alto": alto, "dx": ln.get("dx", 0) * W})
        prev = en
    return lineas, y                            # y = del tope de la primera línea a la base de la última

def _capa(g, pi, W, H, hasta):
    """Capa premultiplicada (color uint8, 255-alfa uint8) con las palabras cuyo cuadro <= hasta."""
    k = (id(g), pi, hasta)
    if k in _capas:
        return _capas[k]
    m = _maqueta(g, pi, W, H)
    x0, y0, x1, y1 = m["caja"]
    w, h = x1 - x0, y1 - y0
    H = _alto_ref(W, H)                         # el resplandor y la sombra escalan con la letra
    grupos = {}
    for ln in m["lineas"]:
        e = ln["e"]
        for wd in ln["ws"]:
            if wd["f"] > hasta:
                continue
            gcol = e.get("glow_color") if wd["col"] == e["color"] else wd["col"]
            key = (wd["col"], gcol, tuple(e["glow"]) if e.get("glow") else None, tuple(e["sombra"]) if e.get("sombra") else None)
            if key not in grupos:
                grupos[key] = Image.new("L", (w, h), 0)
            d = ImageDraw.Draw(grupos[key])
            x = ln["x0"] + wd["x"] - x0
            for c in wd["txt"]:
                d.text((x, ln["base"] - y0), c, font=wd["font"], fill=255, anchor="ls")
                x += wd["font"].getlength(c) + wd["tr"]
    C = np.zeros((h, w, 3), np.float32)
    A = np.zeros((h, w), np.float32)
    ms = {k2: np.asarray(im, np.float32) / 255.0 for k2, im in grupos.items()}
    ds = {k2: cv2.distanceTransform((M < 0.5).astype(np.uint8), cv2.DIST_L2, 5) for k2, M in ms.items()}
    for key, M in ms.items():                               # 1) sombra suave negra
        som = key[3]
        if som:
            S = cv2.GaussianBlur(som[0] * np.exp(-(ds[key] / (som[1] * H)) ** 2), (0, 0), 1.2)
            A = 1 - (1 - A) * (1 - S); C *= (1 - S)[..., None]
    for key, M in ms.items():                               # 2) resplandor (mezcla normal hacia el color del glow)
        glow = key[2]
        if glow:
            G = cv2.GaussianBlur(glow[0] * np.exp(-ds[key] / (glow[1] * H)), (0, 0), 1.2)
            gc = np.array(PE.hex2bgr(key[1] or key[0]), np.float32)
            C = C * (1 - G)[..., None] + gc * G[..., None]; A = 1 - (1 - A) * (1 - G)
    for (col, gcol, glow, som), M in ms.items():            # 3) núcleo plano de la letra
        tc = np.array(PE.hex2bgr(col), np.float32)
        C = C * (1 - M)[..., None] + tc * M[..., None]; A = 1 - (1 - A) * (1 - M)
    out = (np.clip(C, 0, 255).astype(np.uint8), cv2.merge([np.clip((1 - A) * 255, 0, 255).astype(np.uint8)] * 3))
    if len(_capas) > 400:
        _capas.clear()
    _capas[k] = out
    return out

def _pega(frame, caja, capa):
    x0, y0, x1, y1 = caja
    roi = frame[y0:y1, x0:x1]
    frame[y0:y1, x0:x1] = cv2.add(cv2.multiply(roi, capa[1], scale=1 / 255.0), capa[0])

def ct_texto(frame, g, lf, W, H, seed, R):
    """g = {"type":"ct_texto","start":0,"dur":N,"piezas":[pieza,...], "entrada":"corte"|"fundido"|"parpadeo", "over_finish":true}
    pieza = {"t":"golpe|bloque|frase|sub", "fin":cuadro, "lineas":[{"e":"golpe|grande|serif|sub","p":[["palabra",cuadro],...]}],
             "y":centro (0-1), "esc":1.0}.  Los cuadros son relativos al inicio del gráfico."""
    ent = g.get("entrada", "corte")
    nf = int(g.get("frames_entrada", 3))
    for pi, p in enumerate(g["piezas"]):
        m = _maqueta(g, pi, W, H)
        if not m["frames"] or lf < m["frames"][0] or lf >= p["fin"]:
            continue
        vis = [f for f in m["frames"] if f <= lf]
        cur = vis[-1]
        capa = _capa(g, pi, W, H, cur)
        d = lf - cur
        if ent != "corte" and d < nf:
            prev = _capa(g, pi, W, H, vis[-2]) if len(vis) > 1 else (np.zeros_like(capa[0]), np.full_like(capa[1], 255))
            a = (d + 1) / (nf + 1) if ent == "fundido" else (1.0, 0.25, 0.85)[min(d, 2)]     # parpadeo de neón: 1, .25, .85, 1
            capa = (cv2.addWeighted(capa[0], a, prev[0], 1 - a, 0), cv2.addWeighted(capa[1], a, prev[1], 1 - a, 0))
        fo = int(p.get("fade_out", 0))
        if fo and lf >= p["fin"] - fo:
            a = (p["fin"] - lf) / (fo + 1.0)
            capa = (cv2.convertScaleAbs(capa[0], alpha=a), cv2.addWeighted(capa[1], a, np.full_like(capa[1], 255), 1 - a, 0))
        _pega(frame, m["caja"], capa)

# ----------------------------------------------------------------------------- fondo generado
_luces = {}
def ct_fondo(R, s, i, k):
    """Luces de ciudad desenfocadas (bokeh) que derivan: {"scene":"ct_fondo","paleta":["#ff7a1a","#ffd08a","#3a6cff"],
    "base":"#07080d","n":46,"vel":1.0,"semilla":3}. Se dibuja a 1/4 de resolución y se amplía (uint8)."""
    W, H = R.W, R.H
    w, h = W // 4, H // 4
    key = (k, s.get("semilla", 0), w, h)
    if key not in _luces:
        rng = np.random.RandomState(1000 + int(s.get("semilla", 0)) * 7 + k)
        pal = [PE.hex2bgr(c) for c in s.get("paleta", ["#ff7a1a", "#ffd08a", "#3a6cff", "#ff3d6e"])]
        L = []
        for _ in range(int(s.get("n", 46))):
            r = int(rng.uniform(0.012, 0.05) * h) + 2
            c = np.array(pal[rng.randint(len(pal))], np.float32) * rng.uniform(0.25, 0.8)
            d = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
            cv2.circle(d, (r, r), r - 1, 1.0, -1, cv2.LINE_AA)
            cv2.circle(d, (r, r), r - 1, 1.25, 1, cv2.LINE_AA)
            d = cv2.GaussianBlur(d, (0, 0), max(0.6, r * 0.08))
            sp = np.clip(d[..., None] * c, 0, 255).astype(np.uint8)
            L.append((sp, rng.uniform(0, w), rng.uniform(0, h), rng.uniform(-0.25, 0.25), rng.uniform(-0.12, 0.12), rng.uniform(0, 6.28), rng.uniform(0.03, 0.12)))
        base = np.array(PE.hex2bgr(s.get("base", "#07080d")), np.float32)
        yy = np.linspace(1.25, 0.55, h, dtype=np.float32)[:, None, None]
        bg = np.clip(np.ones((h, w, 3), np.float32) * base * yy, 0, 255).astype(np.uint8)
        _luces[key] = (L, bg)
    L, bg = _luces[key]
    f = bg.copy()
    v = float(s.get("vel", 1.0))
    for sp, x, y, vx, vy, ph, fq in L:
        r = sp.shape[0] // 2
        cx = int((x + vx * v * i) % (w + 2 * r)) - r
        cy = int((y + vy * v * i) % (h + 2 * r)) - r
        x0, y0, x1, y1 = max(0, cx - r), max(0, cy - r), min(w, cx + r + 1), min(h, cy + r + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        a = 0.75 + 0.25 * np.sin(ph + fq * i)
        src = sp[y0 - (cy - r):y1 - (cy - r), x0 - (cx - r):x1 - (cx - r)]
        f[y0:y1, x0:x1] = cv2.add(f[y0:y1, x0:x1], cv2.convertScaleAbs(src, alpha=a))
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)

# ----------------------------------------------------------------------------- cortinilla de serie: el objeto, casi a oscuras
_obj = {}
def _objeto(R, s, U):
    """Tu recorte (PNG o WebP con transparencia) ya iluminado: sombras hundidas en el color de fondo, medios en el color de la
    luz y solo el filo y los brillos claros. Devuelve (BGR premultiplicado, alfa, brillos), los tres en float32 0–1."""
    key = (s["src"], s.get("luz", "#6f5cff"), s.get("filo", "#b9c4ff"), s.get("brillo", 1.0), U)
    if key in _obj:
        return _obj[key]
    ruta = s["src"] if os.path.isabs(s["src"]) else os.path.join(R.base, s["src"])
    im = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
    if im is None or im.ndim != 3 or im.shape[2] != 4:
        raise SystemExit(f"ct_casete necesita un recorte con transparencia (PNG o WebP): {ruta}")
    k = min(1.0, 1.15 * U / im.shape[1])
    if k < 1:
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    im = cv2.copyMakeBorder(im, 12, 12, 12, 12, cv2.BORDER_CONSTANT)
    a = im[..., 3].astype(np.float32) / 255
    c = im[..., :3].astype(np.float32) / 255
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    luz, filo = (np.array(PE.hex2bgr(s.get(n, d)), np.float32) / 255 for n, d in (("luz", "#6f5cff"), ("filo", "#b9c4ff")))
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cae = np.clip(1.15 - .95 * (xx / w * .55 + yy / h * .45), .16, 1.1)           # la luz entra por arriba a la izquierda y se apaga
    m = np.clip((g - .06) / .94, 0, 1) ** 1.35
    q = (m * 1.05 * cae)[..., None] * luz + (c * .34 * cae[..., None])
    borde = np.clip(a - cv2.GaussianBlur(cv2.erode(a, np.ones((5, 5), np.uint8)), (0, 0), 2.2), 0, 1)
    arriba = np.clip(1.25 - 1.5 * yy / h, 0, 1)
    q += (borde * arriba * .85)[..., None] * filo                                  # filo de contraluz: separa el objeto del fondo
    q = np.clip(q * s.get("brillo", 1.0), 0, 1)
    _obj[key] = (q * a[..., None], a, np.clip((g - .30) / .5, 0, 1) * a)
    return _obj[key]

def ct_casete(R, s, i, k):
    """src: recorte con transparencia. ancho (.74 en vertical, .40 en horizontal), x, y; luz, filo y fondo (colores), brillo;
    otros: cuántos pasan desenfocados (7); giro [de, a] en grados; ladeo [de, a] (gira sobre su eje vertical); destello: cuadros
    que tarda la luz en recorrerlo. Medidas del reel: fondo casi negro (6 % de luz), objeto a −8°, el resto fuera de foco."""
    W, H = R.W, R.H
    U = PE.corto(W, H)
    vert = PE.fmt(W, H) != "h"
    dur = max(s["dur"] - 1, 1)
    p = i / dur
    kf = ("fondo", W, H, s.get("fondo", "#0d0730"))
    if kf not in _obj:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.sqrt(((xx * 4 - W * .46) / (U * .95)) ** 2 + ((yy * 4 - H * (.40 if vert else .42)) / (U * .95)) ** 2)
        n = cv2.GaussianBlur(np.random.default_rng(6).random((H // 4, W // 4)).astype(np.float32), (0, 0), U / 4 * .09)
        n = (n - n.mean()) / max(n.std(), 1e-6)
        v = (np.exp(-(d / .78) ** 2) * (1 + .12 * n))[..., None] * np.array(PE.hex2bgr(s.get("fondo", "#0d0730")), np.float32) * 1.9
        _obj[kf] = cv2.resize(np.clip(v + 2, 0, 255), (W, H), interpolation=cv2.INTER_CUBIC)
    f = _obj[kf] * (1 + .05 * np.sin(i * .21))
    C, A, B = _objeto(R, s, U)
    h, w = A.shape
    # los que pasan fuera de foco: atrás chicos y suaves, adelante grandes y muy borrosos, todos muy oscuros
    rng = np.random.default_rng(int(s.get("semilla", 5)))
    lejos = [(-.44, -.40, .30, 24), (.46, -.36, .26, -31), (.42, .42, .34, 18), (-.40, .44, .28, -14), (.06, -.60, .22, 40), (-.58, .02, .24, 62), (.60, .10, .20, -52)]
    for j, (dx, dy, t, g0) in enumerate(lejos[:int(s.get("otros", 7))]):
        kb = ("lejos", s["src"], s.get("luz"), j, W, H)
        if kb not in _obj:
            z = t * U / w
            c_, a_ = cv2.resize(C, None, fx=z, fy=z, interpolation=cv2.INTER_AREA), cv2.resize(A, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
            if j % 2:
                c_, a_ = c_[:, ::-1], a_[:, ::-1]
            b_ = int(U * .03)
            c_, a_ = (cv2.copyMakeBorder(np.ascontiguousarray(v), b_, b_, b_, b_, cv2.BORDER_CONSTANT) for v in (c_, a_))
            sg = U * (.0035 + .0055 * abs(.27 - t) / .07)
            _obj[kb] = (cv2.GaussianBlur(c_, (0, 0), sg), cv2.GaussianBlur(a_, (0, 0), sg), rng.uniform(-1, 1, 3))
        c_, a_, r_ = _obj[kb]
        hh, ww = a_.shape
        X = W / 2 + dx * U * (1 if vert else 1.45) + r_[0] * U * .05 * (p - .5)
        Y = H * (.46 if vert else .5) + dy * U * (1.25 if vert else .92) - U * .07 * (p - .5) * (1 + r_[1] * .5)
        M = cv2.getRotationMatrix2D((ww / 2, hh / 2), g0 + r_[2] * 9 * (p - .5), 1 + .05 * p)
        M[:, 2] += (X - ww / 2, Y - hh / 2)
        c2 = cv2.warpAffine(c_, M.astype(np.float32), (W, H)); a2 = cv2.warpAffine(a_, M.astype(np.float32), (W, H))
        f = f * (1 - a2[..., None] * .96) + c2 * 255 * .40
    # el protagonista: gira y se ladea despacio, la luz lo recorre una vez
    e = PE.EASE["inout"](p) * .35 + p * .65
    ancho = s.get("ancho", .74 if vert else .40 * W / U)
    z = ancho * U / w * PE.lerp(1.0, 1.06, p)
    rz = np.radians(PE.kf(s.get("giro", [-1.5, 3.0]), e)); ry = np.radians(PE.kf(s.get("ladeo", [-11, 9]), e))
    q = np.float32([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]) * z
    X3 = q[:, 0] * np.cos(ry); Z3 = q[:, 0] * np.sin(ry)
    kz = 1 / (1 + Z3 / (U * 2.2))
    q = np.stack([X3 * kz, q[:, 1] * kz], 1) @ np.float32([[np.cos(rz), np.sin(rz)], [-np.sin(rz), np.cos(rz)]])
    q += (s.get("x", .5) * W, s.get("y", .44 if vert else .45) * H + U * .012 * np.sin(i * .09))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype(np.float32))
    fl = cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR
    a2 = cv2.warpPerspective(A, M, (W, H), flags=fl)
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :] + np.linspace(0, .35, h, dtype=np.float32)[:, None]
    ld = s.get("destello", 44)
    barra = np.exp(-((xs - (-.25 + 1.95 * i / max(ld, 1))) / .13) ** 2)                # reflejo que cruza en diagonal
    filo = np.array(PE.hex2bgr(s.get("filo", "#b9c4ff")), np.float32) / 255
    viva = np.clip(C + (barra * (B * .55 + A * .05))[..., None] * filo, 0, 1)
    c2 = cv2.warpPerspective(viva, M, (W, H), flags=fl)
    som = cv2.resize(cv2.GaussianBlur(cv2.resize(a2, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), U / 8 * .045), (W, H))
    f = f * (1 - .55 * som[..., None])
    f = f * (1 - a2[..., None]) + c2 * 255
    # polvo en el haz
    lay = np.zeros((H // 2, W // 2), np.uint8)
    for x, y, d in np.random.default_rng(11).random((70, 3)):
        cv2.circle(lay, (int(((x + .012 * np.sin(i * .04 + d * 9)) % 1) * W / 2), int(((y - i * .0011 * (.3 + d)) % 1) * H / 2)), 1 if d < .85 else 2, int(40 + 90 * d), -1, cv2.LINE_AA)
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), .9), (W, H)).astype(np.float32)
    f += lay[..., None] * .5 * np.array(PE.hex2bgr(s.get("luz", "#6f5cff")), np.float32) / 255
    if len(_obj) > 60:
        _obj.clear()
    return np.clip(f, 0, 255).astype(np.uint8)

SHOTS = {"ct_fondo": ct_fondo, "ct_casete": ct_casete}
GFX = {"ct_texto": ct_texto}
TRANS = {}
POST = {}
