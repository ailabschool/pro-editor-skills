"""pd_ · Palabra detrás: UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (ref. DgqYwEnh0Mt).

Lo que se midió en el original (references/DgqYwEnh0Mt/analisis.md):
  · No hay máscara de persona. El «detrás» es una ilusión del modo de fusión DIFERENCIA al 86 %: sobre fondo oscuro la
    palabra sale gris claro (luma ≈ 170–210); sobre la piel, la camiseta blanca o la sudadera clara se oscurece hasta
    ≈ 75 y se tiñe del complementario (oliva, caqui) — el sujeto parece tapar la palabra, pero la letra sigue ahí.
  · Grotesca negra (Inter Black, opsz 32, la libre más parecida), alto de mayúscula 0.116 del alto, centro (0.500, 0.482),
    tracking +0.015 em, tamaño fijo para todas las palabras. Relleno con degradado vertical (bordes 1.0, centro 0.82) y
    textura de rayones y esquirlas propia de cada palabra. Sin sombra ni resplandor.
  · Corte seco: aparece y desaparece en 1 cuadro, sin fundido, escala ni desenfoque. Fija en pantalla (no sigue a la
    cámara) y cruza los cortes de plano: cambia con la voz, no con el montaje.

Registros
  GFX    pd_palabra   la palabra activa sobre cualquier plano (global, start 0, dur = todo el video)
  SHOTS  pd_plano     material + fondo oscurecido fuera de la persona (para que la fusión se lea como en el gimnasio)
  POST   pd_palabra   igual que el GFX, como efecto posterior de un plano

GFX (EDL)
  {"type": "pd_palabra", "start": 0, "dur": N,
   "palabras": [{"w": "hola", "s": 0.00, "e": 0.32}, ...]  |  "palabras_json": "palabras.json",   # faster-whisper
   "estilo": "original" | "ailab",           # preajuste (todo lo de abajo lo pisa)
   "fuente": "inter_black" | "montserrat_black" | "montserrat_extrabold" | ruta.ttf,
   "alto": 0.116, "x": 0.5, "y": 0.482,       # alto de mayúscula y centro de la mayúscula, fracción del cuadro
   "tracking": 0.01, "ancho_max": 0.94,       # em; si la palabra no cabe se reduce
   "color": "#fffaff", "perfil": "metal" | null,   # color del borde y degradado vertical medido
   "fusion": "diferencia" | "normal" | "exclusion", "opacidad": 0.86,
   "textura": 1.0,                            # rayones y esquirlas (0 = limpia)
   "detras": false | "persona" | "cercana",   # máscara MediaPipe: todas las personas o solo la más grande
   "mascara": {"umbral": 0.5, "rampa": 0.25, "suaviza": 0.004, "dilata": 0.0},
   "max_tapado": 1.0,                         # fracción máxima de la tinta que el sujeto puede tapar (ailab: 0.3)
   "claves": ["IA"], "color_clave": "#ff7a1a",   # palabras clave en otro color (o "clave": true en la palabra)
   "une_huecos": 0.0, "adelanto": 0.0, "mayusculas": true}

Con un cuadro vertical (h > w): original alto 0.052 y centro y 0.45; ailab alto 0.058 y centro y 0.30 (a la altura de la cabeza).
"""
import os, re, json, hashlib, unicodedata
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(os.path.dirname(_HERE), "fonts")
_HERE_MODELS = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "models")
MODELS = os.environ.get("PD_MODELS") or os.environ.get("TB_MODELS") or next(
    (p for p in (_HERE_MODELS, "/home/claude/tools/models") if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))),
    _HERE_MODELS)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

# ----------------------------------------------------------------------------- valores medidos
# luma del relleno sobre negro por altura de la mayúscula (0 = arriba, 1 = línea base), relativa al borde (≈ 212/255)
PERFILES = {"metal": [[0, 1.0], [.05, .92], [.12, .89], [.20, .845], [.28, .82], [.85, .82], [.90, .88], [.95, .94], [1, 1.0]],
            "plano": [[0, 1.0], [1, 1.0]]}
ESTILOS = {
    "original": {"fuente": "inter_black", "alto": .116, "x": .5, "y": .482, "tracking": .015, "ancho_max": .94,
                 "color": "#fffaff", "perfil": "metal", "fusion": "diferencia", "opacidad": .86, "textura": 1.0,
                 "detras": False, "color_clave": None},
    "ailab":    {"fuente": "montserrat_black", "alto": .105, "x": .5, "y": .47, "tracking": -.01, "ancho_max": .9,
                 "color": "#ffffff", "perfil": "plano", "fusion": "normal", "opacidad": 1.0, "textura": 0.0,
                 "detras": "cercana", "color_clave": "#ff7a1a", "max_tapado": .3},
}
VERTICAL = {"original": {"alto": .052, "y": .45, "ancho_max": .9}, "ailab": {"alto": .058, "y": .30, "ancho_max": .86}}

def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

# ----------------------------------------------------------------------------- palabras
_PUNT = re.compile(r"[^\w%$#@&+\-'’]", re.UNICODE)
def limpia(w, mayus=True):
    w = _PUNT.sub("", str(w).strip())
    return w.upper() if mayus else w

def _sin_acentos(w):
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn").upper()

def carga_palabras(g, R):
    """Lista [{w,s,e,clave}] desde g["palabras"] o g["palabras_json"] (lista plana, o salida de faster-whisper
    con segments[].words[] y claves word/start/end). Ordena, limpia y aplica une_huecos."""
    key = "_pd_cache"
    if key in g:
        return g[key]
    src = g.get("palabras")
    if src is None and g.get("palabras_json"):
        p = g["palabras_json"]
        p = p if os.path.isabs(p) else os.path.join(getattr(R, "base", "."), p)
        src = json.load(open(p, encoding="utf-8"))
    if isinstance(src, dict):
        src = src.get("words") or [w for sg in src.get("segments", []) for w in sg.get("words", [])]
    if src and isinstance(src[0], dict) and "words" in src[0]:
        src = [w for sg in src for w in sg["words"]]
    claves = {_sin_acentos(limpia(c)) for c in g.get("claves", [])}
    out = []
    for p in src or []:
        w = limpia(p.get("w", p.get("word", p.get("text", ""))), g.get("mayusculas", True))
        if not w:
            continue
        s = float(p.get("s", p.get("start", 0))); e = float(p.get("e", p.get("end", s + .3)))
        out.append({"w": w, "s": s, "e": max(e, s + 1e-3), "clave": bool(p.get("clave")) or _sin_acentos(w) in claves,
                    "color": p.get("color")})
    out.sort(key=lambda d: d["s"])
    uh = g.get("une_huecos", 0.0)
    for a, b in zip(out, out[1:]):
        if b["s"] - a["e"] < uh:
            a["e"] = b["s"]
        a["e"] = min(a["e"], b["s"])            # nunca dos palabras a la vez
    g[key] = out
    return out

def palabra_en(g, t, R):
    for i, p in enumerate(carga_palabras(g, R)):
        if p["s"] <= t < p["e"]:
            return i, p
    return None, None

# ----------------------------------------------------------------------------- tipografía
_ft_cache = {}
def _fuente(nombre, px):
    k = (nombre, px)
    if k in _ft_cache:
        return _ft_cache[k]
    n = str(nombre)
    if n.lower().endswith((".ttf", ".otf")):
        ft = ImageFont.truetype(n if os.path.isabs(n) else os.path.join(_FONTS, n), px)
    elif n == "inter_black":
        ft = ImageFont.truetype(os.path.join(_FONTS, "Inter-var.ttf"), px)
        ft.set_variation_by_axes([32, 900])                      # opsz 32, wght 900
    elif n.startswith("montserrat_"):
        peso = {"montserrat_black": "Black", "montserrat_extrabold": "ExtraBold", "montserrat_bold": "Bold"}.get(n, "Black")
        ft = ImageFont.truetype(os.path.join(_FONTS, f"Montserrat-{peso}.ttf"), px)
    else:
        ft = ImageFont.truetype(os.path.join(_FONTS, n), px)
    _ft_cache[k] = ft
    return ft

_cap_cache = {}
def _cap_ratio(nombre):
    """Alto de mayúscula / tamaño de fuente."""
    if nombre not in _cap_cache:
        ft = _fuente(nombre, 400)
        b = ft.getbbox("H")
        _cap_cache[nombre] = (b[3] - b[1]) / 400
    return _cap_cache[nombre]

_capa_cache = {}
def capa(word, P, W, H):
    """(alfa uint8, x0, y0, cap_top_local, cap_px) de la palabra ya a tamaño final y en su sitio."""
    k = (word, P["fuente"], P["alto"], P["x"], P["y"], P["tracking"], P["ancho_max"], W, H)
    if k in _capa_cache:
        return _capa_cache[k]
    cap = P["alto"] * H
    px = max(int(round(cap / _cap_ratio(P["fuente"]))), 6)
    for _ in range(3):                                        # reduce si no cabe en ancho_max
        ft = _fuente(P["fuente"], px)
        tr = P["tracking"] * px
        adv = [ft.getlength(c) for c in word]
        tot = sum(adv) + tr * (len(word) - 1)
        if tot <= P["ancho_max"] * W or px <= 8:
            break
        px = max(int(px * P["ancho_max"] * W / tot) - 1, 8)
    asc, desc = ft.getmetrics()
    pad = int(px * .35)
    im = Image.new("L", (int(tot) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    x = pad
    for c, a in zip(word, adv):
        d.text((x, pad), c, font=ft, fill=255)
        x += a + tr
    a = np.asarray(im)
    hb = ft.getbbox("H")
    cap_top, cap_px = pad + hb[1], hb[3] - hb[1]
    ys, xs = np.where(a > 6)
    if len(xs) == 0:
        r = (np.zeros((1, 1), np.uint8), 0, 0, 0, 1)
    else:
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        a = a[y0:y1, x0:x1].copy()
        gx = int(round(P["x"] * W - (x1 - x0) / 2))            # centro de la TINTA en x (medido 0.4997)
        gy = int(round(P["y"] * H - cap_px / 2 - (cap_top - y0)))   # centro de la MAYÚSCULA en y
        r = (a, gx, gy, cap_top - y0, cap_px)
    _capa_cache[k] = r
    return r

# ----------------------------------------------------------------------------- relleno: degradado + textura
def _perfil(nombre_o_lista, h, cap_top, cap_px):
    st = PERFILES.get(nombre_o_lista, nombre_o_lista) if isinstance(nombre_o_lista, str) else nombre_o_lista
    if not st:
        return np.ones(h, np.float32)
    ys = (np.arange(h, dtype=np.float32) - cap_top) / max(cap_px - 1, 1)
    xs, vs = zip(*st)
    return np.interp(np.clip(ys, 0, 1), xs, vs).astype(np.float32)

_tex_cache = {}
def textura(h, w, cap_px, semilla, fuerza=1.0):
    """Multiplicador float32 (1 = intacto) con rayones finos, motas y 1–2 esquirlas de vidrio, fijo para cada palabra.
    Medido: ≈1.2 % de los píxeles de la letra con −25 de luma o más, trazos de 1–2 px, largos de 0.1–0.6 del alto."""
    k = (h, w, cap_px, semilla, fuerza)
    if k in _tex_cache:
        return _tex_cache[k]
    rng = np.random.default_rng(semilla)
    m = np.ones((h, w), np.float32)
    if fuerza <= 0:
        _tex_cache[k] = m
        return m
    s = cap_px / 125.0                                         # escala: medido a 125 px de mayúscula
    # esquirlas: cuña grande con borde oscuro de 1 px y relleno ±7 %
    for _ in range(int(rng.integers(1, 3))):
        cx, cy = rng.uniform(.1, .9) * w, rng.uniform(.1, .9) * h
        L = rng.uniform(.8, 1.8) * cap_px
        ang = rng.uniform(-.6, .6) + (np.pi if rng.random() < .5 else 0)
        p0 = (cx - np.cos(ang) * L / 2, cy - np.sin(ang) * L / 2)
        p1 = (cx + np.cos(ang) * L / 2, cy + np.sin(ang) * L / 2)
        p2 = (cx + rng.uniform(-.3, .3) * cap_px, cy + rng.uniform(.25, .6) * cap_px * (1 if rng.random() < .5 else -1))
        pts = np.array([p0, p1, p2], np.int32)
        cv2.fillPoly(m, [pts], float(1 + rng.choice([-1, 1]) * rng.uniform(.04, .08) * fuerza), cv2.LINE_AA)
        cv2.polylines(m, [pts[:2]], False, float(1 - .30 * fuerza), max(int(round(s)), 1), cv2.LINE_AA)
    # rayones
    n = int(w * h / (cap_px * cap_px) * 7 * min(fuerza, 1.5))
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        L = rng.uniform(.08, .6) * cap_px * (1 if rng.random() < .8 else .3)
        a = rng.uniform(-.75, .75) + (rng.choice([0, np.pi / 2]) if rng.random() < .25 else 0)
        dk = float(1 - rng.uniform(.35, .75) * fuerza)
        th = 1 if rng.random() < .75 else 2
        segs = 1 if rng.random() < .7 else int(rng.integers(2, 4))
        for j in range(segs):
            q0, q1 = j / segs, (j + .65) / segs
            a0 = (int(x + np.cos(a) * L * (q0 - .5)), int(y + np.sin(a) * L * (q0 - .5)))
            a1 = (int(x + np.cos(a) * L * (q1 - .5)), int(y + np.sin(a) * L * (q1 - .5)))
            cv2.line(m, a0, a1, dk, max(int(round(th * s)), 1), cv2.LINE_AA)
    # motas
    for _ in range(int(n * .6)):
        cv2.circle(m, (int(rng.uniform(0, w)), int(rng.uniform(0, h))), max(int(round(rng.uniform(.5, 1.6) * s)), 1),
                   float(1 - rng.uniform(.3, .6) * fuerza), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), .6 * max(s, .5))
    _tex_cache[k] = m
    return m

# ----------------------------------------------------------------------------- máscara de persona (MediaPipe)
_seg = {}
def _segmenter():
    if "s" not in _seg:
        p = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(p):
            try:
                import urllib.request
                os.makedirs(MODELS, exist_ok=True)
                urllib.request.urlretrieve(SEG_URL, p)
            except Exception as e:
                print(f"pd_palabra: falta {p} y no pude bajarlo ({e}); la palabra irá DELANTE")
                _seg["s"] = None
                return None
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
            _seg["s"] = (mp, vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=p), output_confidence_masks=True)))
        except Exception as e:
            print(f"pd_palabra: sin MediaPipe ({e}); la palabra irá DELANTE")
            _seg["s"] = None
    return _seg["s"]

_mk_mem = {}
def mascara_persona(img, m, modo, R=None):
    """uint8 255 = persona, con borde en rampa. modo 'cercana' deja solo la mancha más grande (la persona más cerca)."""
    m = m or {}
    th = cv2.resize(img, (96, 54), interpolation=cv2.INTER_AREA)
    key = hashlib.md5(th.tobytes() + repr((sorted(m.items()), modo, img.shape)).encode()).hexdigest()[:16]
    if key in _mk_mem:
        return _mk_mem[key]
    cdir = m.get("cache") or (os.path.join(R.base, "_cache_pd") if R is not None and getattr(R, "base", None) else None)
    p = os.path.join(cdir, key + ".png") if cdir else None
    if p and os.path.exists(p):
        mk = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if mk is not None and mk.shape == img.shape[:2]:
            _mk_mem[key] = mk
            return mk
    sg = _segmenter()
    if sg is None:
        return None
    mp, seg = sg
    H, W = img.shape[:2]
    sc = 512 / max(H, W)                                      # el modelo trabaja a 256; 512 basta para el borde
    small = cv2.resize(img, (max(int(W * sc), 1), max(int(H * sc), 1)), interpolation=cv2.INTER_AREA)
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))))
    c = np.squeeze(r.confidence_masks[0].numpy_view())
    c = cv2.resize(c, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_LINEAR)
    u, rampa = m.get("umbral", .5), max(m.get("rampa", .25), 1e-3)
    c = np.clip((c - u) / rampa + .5, 0, 1)
    if modo == "cercana":                                     # solo la mancha conexa más grande
        n, lab, st, _ = cv2.connectedComponentsWithStats((c > .5).astype(np.uint8), 8)
        if n > 2:
            big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))
            c = c * keep
    mk = cv2.resize((c * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    d = m.get("dilata", 0.0)
    if d:
        n_ = max(int(abs(d) * W), 1)
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n_ + 1, 2 * n_ + 1))
        mk = cv2.dilate(mk, ker) if d > 0 else cv2.erode(mk, ker)
    sv = m.get("suaviza", .004)
    if sv:
        mk = cv2.GaussianBlur(mk, (0, 0), max(sv * W, .5))
    _mk_mem[key] = mk
    if p:
        os.makedirs(cdir, exist_ok=True)
        cv2.imwrite(p, mk)
    return mk

# ----------------------------------------------------------------------------- composición
def parametros(g, W, H):
    est = g.get("estilo", "original")
    P = dict(ESTILOS.get(est, ESTILOS["original"]))
    if H > W:
        P.update(VERTICAL.get(est, VERTICAL["original"]))
    for k_ in ("fuente", "alto", "x", "y", "tracking", "ancho_max", "color", "perfil", "fusion", "opacidad", "textura",
               "detras", "color_clave", "max_tapado"):
        if k_ in g:
            P[k_] = g[k_]
    return P

def pinta_palabra(frame, word, P, semilla=0, color=None, mask=None):
    """Dibuja `word` en `frame` (BGR uint8, en sitio) con la fusión, el degradado y la textura de P.
    mask: uint8 255 = persona delante (la palabra queda detrás)."""
    H, W = frame.shape[:2]
    a, gx, gy, cap_top, cap_px = capa(word, P, W, H)
    h, w = a.shape
    x0, y0, x1, y1 = max(gx, 0), max(gy, 0), min(gx + w, W), min(gy + h, H)
    if x1 <= x0 or y1 <= y0:
        return frame
    ax0, ay0 = x0 - gx, y0 - gy
    al = a[ay0:ay0 + y1 - y0, ax0:ax0 + x1 - x0].astype(np.float32) * (P["opacidad"] / 255.0)
    if mask is not None:
        mk = mask[y0:y1, x0:x1].astype(np.float32) / 255.0
        lim = P.get("max_tapado", 1.0)                         # legibilidad: el sujeto nunca tapa más de esta fracción
        if lim < 1.0:
            tinta = float(al.sum()) + 1e-6
            tap = float((al * mk).sum()) / tinta
            if tap > lim:
                mk *= lim / tap
        al *= 1.0 - mk
    # relleno: color × degradado vertical × textura
    col = np.array(_hex(color or P["color"]), np.float32)
    prof = _perfil(P["perfil"], h, cap_top, cap_px)[ay0:ay0 + y1 - y0]
    fill = prof[:, None, None] * col[None, None, :]
    if P.get("textura", 0):
        tx = textura(h, w, cap_px, semilla, P["textura"])[ay0:ay0 + y1 - y0, ax0:ax0 + x1 - x0]
        fill = fill * tx[:, :, None]
    else:
        fill = np.broadcast_to(fill, (y1 - y0, x1 - x0, 3))
    fill = np.clip(fill, 0, 255)
    bg = frame[y0:y1, x0:x1].astype(np.float32)
    modo = P["fusion"]
    if modo == "diferencia":
        top = np.abs(fill - bg)
    elif modo == "exclusion":
        top = fill + bg - 2 * fill * bg / 255.0
    else:
        top = fill
    out = bg + (top - bg) * al[:, :, None]
    frame[y0:y1, x0:x1] = np.clip(out + .5, 0, 255).astype(np.uint8)
    return frame

def _dibuja(frame, g, t, R, W, H):
    i, p = palabra_en(g, t, R)
    if p is None:
        return frame
    P = parametros(g, W, H)
    color = p.get("color") or (P.get("color_clave") or g.get("color_clave") if p["clave"] else None)
    mask = None
    if P.get("detras"):
        mask = mascara_persona(frame, g.get("mascara"), P["detras"], R)
    semilla = int(hashlib.md5(f"{p['w']}|{i}|{g.get('semilla', 0)}".encode()).hexdigest()[:8], 16)
    return pinta_palabra(frame, p["w"], P, semilla, color, mask)

def gfx_palabra(frame, g, lf, W, H, seed, R):
    fps = getattr(R, "fps", 30)
    t = (lf + g.get("desde", 0)) / fps + g.get("adelanto", 0.0)
    _dibuja(frame, g, t, R, W, H)

def post_palabra(frame, p, i, s, R):
    fps = getattr(R, "fps", 30)
    t = (s.get("_start", 0) + i) / fps + p.get("adelanto", 0.0)
    return _dibuja(frame, p, t, R, R.W, R.H)

# ----------------------------------------------------------------------------- plano: fondo oscuro, sujeto con luz
def pd_plano(R, s, i, k):
    """Material con el fondo oscurecido fuera de la persona: imita el gimnasio en penumbra del original, donde la
    fusión diferencia vuelve oscura la palabra solo sobre el sujeto iluminado.
    {"scene": "pd_plano", "src": ..., "in": 0, "dur": N, "fondo": 0.32, "sujeto": 1.05, "mascara": {...}}"""
    f = R.plate(s, i, s["dur"])
    fondo, sujeto = s.get("fondo", .32), s.get("sujeto", 1.0)
    if fondo >= 1 and sujeto == 1:
        return f
    mk = mascara_persona(f, dict(s.get("mascara") or {}, suaviza=(s.get("mascara") or {}).get("suaviza", .02)),
                         s.get("modo_mascara", "persona"), R)
    if mk is None:
        return cv2.convertScaleAbs(f, alpha=fondo)
    w = cv2.multiply(mk, 1 / 255.0, dtype=cv2.CV_32F)          # mezcla con OpenCV, sin float por canal
    return cv2.blendLinear(cv2.convertScaleAbs(f, alpha=sujeto), cv2.convertScaleAbs(f, alpha=fondo), w, 1 - w)

SHOTS = {"pd_plano": pd_plano}
GFX = {"pd_palabra": gfx_palabra}
TRANS = {}
POST = {"pd_palabra": post_palabra}
