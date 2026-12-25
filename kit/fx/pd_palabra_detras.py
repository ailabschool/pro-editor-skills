"""pd_ · Palabra detrás: UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (ref. DgqYwEnh0Mt).

Lo que se midió en el original (references/DgqYwEnh0Mt/analisis.md, v2 de dic 2026):
  · No hay máscara de persona. El «detrás» es una ilusión del modo de fusión DIFERENCIA al 83.5 % (pendiente −0.67 de
    la luma del texto contra la del fondo): sobre negro la palabra sale gris claro (≈ 174); sobre la piel, la camiseta
    blanca o la sudadera clara se oscurece hasta ≈ 75 y se tiñe del complementario — parece que el sujeto la tapa.
  · Grotesca tipo Helvetica Black: Overused Grotesk wght 900 (OFL, kit/fonts/pd/), R de pata vertical, G con espolón.
    Alto de mayúscula 0.116 del alto (125 px a 1078), tracking −0.015 em, tamaño fijo; centro x 0.500; mayúscula de
    457.5 a 582.6 px (centro y 0.4824). Si la palabra lleva acento, el bloque baja 14 px (0.39 de lo que sube el
    acento) y el acento mide 27 px (0.82 del de la fuente).
  · Relleno: degradado del reel (banda clara arriba 1.16, meseta 1.0, valle 0.97 al 70 %, filo brillante abajo 1.30),
    color #dbd5d7 × perfil, bisel oscuro de 2–3 px en los bordes que miran abajo y a la derecha (no en la base), borde blando de
    ≈ 0.6 px, textura lisa (vetas verticales suaves, manchas amplias, rayones cortos, muescas y motas; ≈ 1.1 % de la
    letra 25 de luma más oscura). Sin sombra ni resplandor.
  · Corte seco: aparece y desaparece en 1 cuadro, sin fundido, escala ni desenfoque. Fija en pantalla (no sigue a la
    cámara) y cruza los cortes de plano: cambia con la voz, no con el montaje.

Registros
  GFX    pd_palabra   la palabra activa sobre cualquier plano (global, start 0, dur = todo el video)
  SHOTS  pd_toma      toma filmada: encuadre propio, luz de penumbra (una curva para el cuerpo y otra para el fondo) y
                      recorte estable de la persona, que la palabra usa para quedar detrás de verdad (v3)
         pd_plano     material + fondo oscurecido fuera de la persona (para que la fusión se lea como en el gimnasio)
  POST   pd_palabra   igual que el GFX, como efecto posterior de un plano

SHOT pd_toma (EDL)
  {"scene": "pd_toma", "src": "src/barra.mp4", "in": 1.2, "dur": 24, "speed": 1.0, "flip": false,
   "encuadre": {"s": [1.0, 1.05], "x": [0, 0.02], "y": 0, "rz": 0, "ease": "linear"},   # NO uses "cam": se aplicaría dos veces
   "luz": {"cuerpo": "auto", "fondo": 1.0, "mezcla": 0.5},  # exposición de cada parte (auto = iguala la piel entre planos) y tono frío
   "mate": {"zona": [x0, y0, x1, y1], "sombras": 0.6, "quita": [[[x, y], ...]], "pone": [[[x, y], ...]]} | false,
   "apaga": [{"desde": 12, "zona": [x0, y0, x1, y1]}, {"desde": 20}]}     # lámparas que se apagan; sin zona = todo el cuadro
  La zona del recorte se busca sola (caja fija de la persona en ese tramo); "zona" la fija a mano, en fracción de la TOMA.

GFX (EDL)
  {"type": "pd_palabra", "start": 0, "dur": N,
   "palabras": [{"w": "hola", "s": 0.00, "e": 0.32}, ...]  |  "palabras_json": "palabras.json",   # faster-whisper
   "estilo": "original" (= "reel", medido v2) | "original_v1" (render anterior a dic 2026) | "ailab",
   "fuente": "overused_black" | "inter_black" | "montserrat_black" | "montserrat_extrabold" | ruta.ttf,
   "alto": 0.116, "x": 0.5, "y": 0.4831,      # alto de mayúscula y centro, fracción del cuadro
   "centrado": "reel" | "mayuscula" | "tinta", "centrado_peso": 0.39, "acento": 0.82,
   "tracking": -0.015, "ancho_max": 0.94,     # em; si la palabra no cabe se reduce
   "color": "#dbd5d7", "perfil": "reel" | "metal" | "plano" | [[t, k], ...],
   "fusion": "diferencia" | "normal" | "exclusion", "opacidad": 0.835,
   "textura": 1.0, "textura_tipo": "reel" | "rayones",   # 0 = limpia
   "texturas": {"grietas": 1.5},              # rayones propios de una palabra; las demás usan "textura"
   "tinte": 1.0,                              # cuánto se tiñe del complementario del fondo (1 = la fusión tal cual, 0 = gris parejo)
   "suavizado": 0.6,                          # px de borde blando (a 125 px de mayúscula)
   "bisel": {"dx": 1.5, "dy": 2.4, "fuerza": 0.30, "blur": 0.6} | null,
   "detras": false | "persona" | "cercana",   # máscara MediaPipe: todas las personas o solo la más grande
   "mascara": {"umbral": 0.5, "rampa": 0.25, "suaviza": 0.004, "dilata": 0.0},
   "max_tapado": 1.0,                         # fracción máxima de la tinta que el sujeto puede tapar (ailab: 0.3)
   "fantasma": 0.0,                           # cuánto se transparenta la palabra a través de la persona (0.2 = se completa sola)
   "sombra": 0.0, "sombra_radio": 0.012,      # sombra suave que la persona echa sobre la letra: separa los dos planos
   "claves": ["IA"], "color_clave": "#ff7a1a",   # palabras clave en otro color (o "clave": true en la palabra)
   "une_huecos": 0.0, "adelanto": 0.0, "mayusculas": true}

Con un cuadro vertical (h > w): original alto 0.052, centro y 0.45 y ancho máximo 0.86 (área segura); ailab alto 0.058 y centro y 0.30 (a la altura de la cabeza).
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
            "plano": [[0, 1.0], [1, 1.0]],
            # v2 (dic 2026): medido fila por fila sobre negro, relativo a la meseta (1.0 = luma 174 con la fusión al 83.5 %).
            # Banda clara arriba (2–6 % del alto), meseta, valle leve al 66–80 % y filo brillante abajo (≈ 228 de luma).
            # Fuera de la mayúscula (acentos, Ñ) se usa el valor del borde más cercano: el acento sale claro como arriba.
            "reel": [[0, 1.13], [.016, 1.16], [.04, 1.17], [.065, 1.14], [.08, 1.12], [.10, 1.10], [.12, 1.08],
                     [.137, 1.06], [.16, 1.033], [.18, 1.012], [.20, 1.0], [.26, .99], [.55, 1.0], [.62, .985],
                     [.70, .968], [.78, .968], [.81, .985], [.84, 1.022], [.87, 1.056], [.90, 1.089], [.935, 1.122],
                     [.97, 1.167], [.984, 1.244], [.992, 1.30], [1, 1.25]]}
_V2 = {"fuente": "overused_black", "alto": .116, "x": .5, "y": .4831, "tracking": -.015, "ancho_max": .94,
       "centrado": "reel", "acento": .82, "color": "#dbd5d7", "perfil": "reel", "fusion": "diferencia", "opacidad": .835,
       "textura": 1.0, "textura_tipo": "reel", "suavizado": .6,
       "bisel": {"dx": 1.5, "dy": 2.4, "fuerza": .30, "blur": .6},
       "detras": False, "color_clave": None}
ESTILOS = {
    # «original» = el reel medido (v2, dic 2026). Mismo nombre que antes: las EDL que ya lo usan ganan la paridad nueva.
    "original": dict(_V2),
    "reel": dict(_V2),
    # v1 tal cual (Inter Black, opacidad .86, rayones): para rehacer exactamente un render anterior
    "original_v1": {"fuente": "inter_black", "alto": .116, "x": .5, "y": .482, "tracking": .015, "ancho_max": .94,
                    "centrado": "mayuscula", "color": "#fffaff", "perfil": "metal", "fusion": "diferencia",
                    "opacidad": .86, "textura": 1.0, "textura_tipo": "rayones", "suavizado": 0, "bisel": None,
                    "detras": False, "color_clave": None},
    "ailab":    {"fuente": "montserrat_black", "alto": .105, "x": .5, "y": .47, "tracking": -.01, "ancho_max": .9,
                 "centrado": "mayuscula", "color": "#ffffff", "perfil": "plano", "fusion": "normal", "opacidad": 1.0,
                 "textura": 0.0, "textura_tipo": "rayones", "suavizado": 0, "bisel": None,
                 "detras": "cercana", "color_clave": "#ff7a1a", "max_tapado": .3},
}
# ancho_max 0.86 = área segura de Reels (0.07 a 0.93): la palabra larga no toca los bordes
VERTICAL = {"original": {"alto": .052, "y": .45, "ancho_max": .86}, "reel": {"alto": .052, "y": .45, "ancho_max": .86},
            "original_v1": {"alto": .052, "y": .45, "ancho_max": .86}, "ailab": {"alto": .058, "y": .30, "ancho_max": .86}}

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
                    "color": p.get("color"), "delante": bool(p.get("delante"))})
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
    elif n in ("overused_black", "overused"):                  # grotesca tipo Helvetica Black (OFL), la del reel
        ft = ImageFont.truetype(os.path.join(_FONTS, "pd", "OverusedGrotesk-VF.ttf"), px)
        ft.set_variation_by_axes([900])                          # wght 900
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
    k = (word, P["fuente"], P["alto"], P["x"], P["y"], P["tracking"], P["ancho_max"], P.get("centrado"),
         P.get("centrado_peso"), P.get("acento", 1.0), P.get("suavizado", 0), W, H)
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
    f_ac = P.get("acento", 1.0)
    if f_ac != 1.0:                                           # acentos más bajos (medido: 27 px sobre 125 de mayúscula)
        filas = np.where(a[:cap_top].max(1) > 6)[0]
        if len(filas):
            vac = [r for r in range(filas.min(), cap_top) if a[r].max() <= 6]
            if vac:
                r = max(vac)                                  # última fila vacía entre el acento y la mayúscula
                t0 = filas.min()
                blk = a[t0:r]
                if blk.shape[0] > 2:
                    nh = max(int(round(blk.shape[0] * f_ac)), 1)
                    a = a.copy()
                    a[t0:r] = 0
                    a[r - nh:r] = cv2.resize(blk, (blk.shape[1], nh), interpolation=cv2.INTER_AREA)
    ys, xs = np.where(a > 6)
    if len(xs) == 0:
        r = (np.zeros((1, 1), np.uint8), 0, 0, 0, 1)
    else:
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        a = a[y0:y1, x0:x1].copy()
        gx = int(round(P["x"] * W - (x1 - x0) / 2))            # centro de la TINTA en x (medido 0.4997)
        ct = cap_top - y0
        modo_c = P.get("centrado", "mayuscula")
        if modo_c == "tinta":                                  # centro de la tinta completa (acentos incluidos)
            gy = int(round(P["y"] * H - (y1 - y0) / 2))
        elif modo_c == "reel":                                 # v2 medido: el bloque baja 0.39 de lo que sube el acento
            arriba = ct if ct > .06 * cap_px else 0            # (acento de 36 px → la mayúscula baja 14 px)
            abajo = (y1 - y0) - (ct + cap_px)
            abajo = abajo if abajo > .06 * cap_px else 0
            gy = int(round(P["y"] * H - cap_px / 2 - ct + P.get("centrado_peso", .39) * (arriba - abajo)))
        else:                                                  # v1: centro de la MAYÚSCULA en y
            gy = int(round(P["y"] * H - cap_px / 2 - ct))
        sv = P.get("suavizado", 0) * cap_px / 125.0            # borde blando medido: 1 px → 121/174, 2 px → 168/174
        if sv > 0:
            pd_ = int(np.ceil(sv * 3)) + 1
            a = cv2.GaussianBlur(np.pad(a, pd_), (0, 0), sv)
            gx, gy = gx - pd_, gy - pd_
        r = (a, gx, gy, ct + (pd_ if sv > 0 else 0), cap_px)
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

def _blur1d(v, sig):
    return cv2.GaussianBlur(v.reshape(1, -1).astype(np.float32), (0, 0), max(sig, .3)).ravel()

def _norm(v):
    sd = float(v.std())
    return (v - float(v.mean())) / sd if sd > 1e-6 else v * 0

def textura_reel(h, w, cap_px, semilla, fuerza=1.0):
    """Textura v2 medida en el reel (multiplicador float32, 1 = intacto), fija para cada palabra:
    · relleno liso y suave: vetas verticales de cepillado apenas visibles y manchas amplias (±2 %);
    · rayones finos y cortos de 1 px (algunos largos en diagonal, 3 de cada 10 con su filo claro al lado),
      muescas cortas y gruesas, motas y alguna abolladura: ≈ 1.1 % de la letra queda 25+ de luma más oscura;
    · a veces una esquirla clara en cuña."""
    k = ("reel", h, w, cap_px, semilla, fuerza)
    if k in _tex_cache:
        return _tex_cache[k]
    rng = np.random.default_rng(semilla)
    m = np.ones((h, w), np.float32)
    if fuerza <= 0:
        _tex_cache[k] = m
        return m
    s = cap_px / 125.0
    # 1) vetas verticales (cepillado) suaves: se ven solo de cerca
    col = .7 * _norm(_blur1d(rng.normal(size=w), 2.0 * s)) + .7 * _norm(_blur1d(rng.normal(size=w), 8 * s))
    col = _norm(col) * .016 * fuerza
    low = _norm(cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), .3 * cap_px))
    m += col[None, :] * np.clip(1 + .35 * low, .3, 1.7)
    # 2) manchas amplias y suaves
    bl = _norm(cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), .08 * cap_px))
    bl2 = _norm(cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), .2 * cap_px))
    m += (.016 * bl + .012 * bl2) * fuerza
    fino = cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), .8 * s)
    m += _norm(fino) * .006 * fuerza
    area = w * h / float(cap_px * cap_px)
    # 3) rayones finos y cortos (1 px), algunos con su filo claro al lado
    for _ in range(int(area * 2.6 * min(fuerza, 1.5))):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        L = (rng.uniform(.05, .22) if rng.random() < .8 else rng.uniform(.3, .6)) * cap_px
        a = rng.uniform(-.6, .6) + (np.pi / 2 if rng.random() < .1 else 0)
        dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2
        p0, p1 = (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy))
        th = max(int(round(s)), 1)
        cv2.line(m, p0, p1, float(1 - rng.uniform(.3, .55) * fuerza), th, cv2.LINE_AA)
        if rng.random() < .3:
            ox, oy = -np.sin(a) * 1.3 * s, np.cos(a) * 1.3 * s
            cv2.line(m, (int(p0[0] + ox), int(p0[1] + oy)), (int(p1[0] + ox), int(p1[1] + oy)),
                     float(1 + rng.uniform(.08, .16) * fuerza), th, cv2.LINE_AA)
    # 3b) muescas: trazos cortos y gruesos, más oscuros
    for _ in range(int(area * 1.1 * min(fuerza, 1.5))):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        L = rng.uniform(.03, .1) * cap_px
        a = rng.uniform(-.5, .5)
        dx, dy = np.cos(a) * L / 2, np.sin(a) * L / 2
        cv2.line(m, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), float(1 - rng.uniform(.4, .65) * fuerza),
                 max(int(round(rng.uniform(2, 3.5) * s)), 1), cv2.LINE_AA)
    # 4) abolladuras alargadas (oscuras, borde suave)
    dent = np.zeros((h, w), np.float32)
    for _ in range(int(area * .5)):
        c = (int(rng.uniform(0, w)), int(rng.uniform(0, h)))
        ax_ = (max(int(rng.uniform(.04, .12) * cap_px), 2), max(int(rng.uniform(.01, .022) * cap_px), 1))
        cv2.ellipse(dent, c, ax_, float(rng.uniform(-50, 50)), 0, 360, float(rng.uniform(.06, .14)), -1, cv2.LINE_AA)
    m -= cv2.GaussianBlur(dent, (0, 0), 1.2 * s) * fuerza
    # 5) motas
    for _ in range(int(area * 1.6 * min(fuerza, 1.5))):
        cv2.circle(m, (int(rng.uniform(0, w)), int(rng.uniform(0, h))), max(int(round(rng.uniform(.5, 1.5) * s)), 1),
                   float(1 - rng.uniform(.25, .55) * fuerza), -1, cv2.LINE_AA)
    # 6) esquirla clara en cuña (la mitad de las palabras)
    if rng.random() < .5:
        cx, cy = rng.uniform(.1, .9) * w, rng.uniform(.3, .9) * h
        L = rng.uniform(.3, .7) * cap_px
        ang = rng.uniform(-.6, .6)
        pts = np.array([(cx - np.cos(ang) * L / 2, cy - np.sin(ang) * L / 2), (cx + np.cos(ang) * L / 2, cy + np.sin(ang) * L / 2),
                        (cx + rng.uniform(-.2, .2) * cap_px, cy + rng.uniform(.15, .35) * cap_px)], np.int32)
        cv2.fillPoly(m, [pts], float(1 + rng.uniform(.04, .07) * fuerza), cv2.LINE_AA)
        cv2.polylines(m, [pts[:2]], False, float(1 - .25 * fuerza), max(int(round(s)), 1), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), .5 * max(s, .5))
    _tex_cache[k] = m
    return m

_bis_cache = {}
def bisel(a, cap_px, b, cap_top=None):
    """Filo oscuro de ≈2–3 px en los bordes que miran ABAJO y a la DERECHA (medido: −27 % a 2 px del borde de abajo,
    −12 % a 2 px del de la derecha; los de arriba e izquierda solo tienen el antialias). Multiplicador float32."""
    k = (id(a), a.shape, cap_px, cap_top, repr(sorted(b.items())))
    if k in _bis_cache:
        return _bis_cache[k]
    s = cap_px / 125.0
    af = a.astype(np.float32) / 255.0
    M = np.float32([[1, 0, -b.get("dx", 1.6) * s], [0, 1, -b.get("dy", 2.6) * s]])   # muestra a(p + d)
    sh = cv2.warpAffine(af, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR, borderValue=0)
    sombra = np.clip(af - sh, 0, 1)
    if b.get("blur", .8):
        sombra = cv2.GaussianBlur(sombra, (0, 0), b.get("blur", .8) * s)
    if cap_top is not None:          # en la línea base manda el filo brillante del degradado: ahí no hay bisel (medido)
        t = (np.arange(a.shape[0], dtype=np.float32) - cap_top) / max(cap_px, 1)
        sombra = sombra * np.clip((.95 - t) / .07, 0, 1)[:, None]
    r = 1 - b.get("fuerza", .42) * sombra
    if len(_bis_cache) > 64:
        _bis_cache.clear()
    _bis_cache[k] = r
    return r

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
        if H < W * 1.4:                              # 4:5 y parecidos: mismo tamaño de letra que en 9:16 (0.0925 del ancho)
            P["alto"] = P["alto"] * W * 16 / 9.0 / H
    for k_ in ("fuente", "alto", "x", "y", "tracking", "ancho_max", "color", "perfil", "fusion", "opacidad", "textura",
               "textura_tipo", "centrado", "centrado_peso", "acento", "suavizado", "bisel", "detras", "color_clave",
               "max_tapado", "fantasma", "sombra", "sombra_radio", "tinte"):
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
        som = P.get("sombra", 0.0)                             # sombra de contacto: la persona oscurece la letra junto a su orilla
        if som:
            rad = max(P.get("sombra_radio", .012) * max(W, H), .6)
            m0 = int(rad * 3) + 1
            ya, yb, xa, xb = max(y0 - m0, 0), min(y1 + m0, H), max(x0 - m0, 0), min(x1 + m0, W)
            e = max(int(rad / 3), 1)                           # se difumina en chico: es una sombra, no necesita detalle
            sb = cv2.resize(mask[ya:yb, xa:xb], (max((xb - xa) // e, 1), max((yb - ya) // e, 1)), interpolation=cv2.INTER_AREA)
            sb = cv2.resize(cv2.GaussianBlur(sb, (0, 0), rad / e), (xb - xa, yb - ya), interpolation=cv2.INTER_LINEAR)
            sb = sb[y0 - ya:y0 - ya + y1 - y0, x0 - xa:x0 - xa + x1 - x0].astype(np.float32) / 255.0
            sombra_ = 1.0 - som * np.clip(sb * 1.6, 0, 1)
        else:
            sombra_ = None
        al *= 1.0 - mk * (1.0 - P.get("fantasma", 0.0))
    else:
        sombra_ = None
    # relleno: color × degradado vertical × textura
    col = np.array(_hex(color or P["color"]), np.float32)
    prof = _perfil(P["perfil"], h, cap_top, cap_px)[ay0:ay0 + y1 - y0]
    fill = prof[:, None, None] * col[None, None, :]
    if P.get("textura", 0):
        fn = textura_reel if P.get("textura_tipo", "rayones") == "reel" else textura
        tx = fn(h, w, cap_px, semilla, P["textura"])[ay0:ay0 + y1 - y0, ax0:ax0 + x1 - x0]
        fill = fill * tx[:, :, None]
    else:
        fill = np.broadcast_to(fill, (y1 - y0, x1 - x0, 3))
    if P.get("bisel"):
        fill = fill * bisel(a, cap_px, P["bisel"], cap_top)[ay0:ay0 + y1 - y0, ax0:ax0 + x1 - x0, None]
    if sombra_ is not None:
        fill = fill * sombra_[:, :, None]
    fill = np.clip(fill, 0, 320)          # el perfil «reel» pasa de 255 en el filo de abajo (medido 228 de luma al 83.5 %)
    bg = frame[y0:y1, x0:x1].astype(np.float32)
    modo = P["fusion"]
    if modo == "diferencia":
        top = np.abs(fill - bg)
        ti = P.get("tinte", 1.0)                               # 1 = el complementario del fondo, como sale de la fusión; 0 = gris parejo
        if ti < 1:
            lum = (top @ np.array([.114, .587, .299], np.float32))[:, :, None] * (col / max(float(col.mean()), 1e-3))[None, None, :]
            top = lum + (top - lum) * ti
    elif modo == "exclusion":
        top = fill + bg - 2 * fill * bg / 255.0
    else:
        top = fill
    out = bg + (top - bg) * al[:, :, None]
    frame[y0:y1, x0:x1] = np.clip(out + .5, 0, 255).astype(np.uint8)
    return frame

def _mate_del_plano(R, gf):
    """Recorte que dejó listo pd_toma para el cuadro gf del video (o None si ese plano no lo tiene)."""
    d = getattr(R, "_pd_mate", None)
    if not d or gf is None:
        return None
    k = 0
    for j, s in enumerate(R.shots):
        if s["_start"] <= gf:
            k = j
    r = d.get(k)
    return r[1] if r is not None and r[0] == gf - R.shots[k]["_start"] else None

def _dibuja(frame, g, t, R, W, H, gf=None):
    i, p = palabra_en(g, t, R)
    if p is None:
        return frame
    P = parametros(g, W, H)
    tx = {_sin_acentos(limpia(k)): v for k, v in g.get("texturas", {}).items()}.get(_sin_acentos(p["w"]))
    if tx is not None:                                         # rayones marcados solo en las palabras que los piden
        P["textura"] = tx
    color = p.get("color") or (P.get("color_clave") or g.get("color_clave") if p["clave"] else None)
    mask = None
    if P.get("detras") and not p.get("delante"):              # "delante": true en una palabra = esa va por encima de la persona
        mask = _mate_del_plano(R, gf)
        if mask is None and not _es_toma(R, gf):               # pd_toma con "mate": false = a propósito sin recorte
            mask = mascara_persona(frame, g.get("mascara"), P["detras"], R)
    semilla = int(hashlib.md5(f"{p['w']}|{i}|{g.get('semilla', 0)}".encode()).hexdigest()[:8], 16)
    return pinta_palabra(frame, p["w"], P, semilla, color, mask)

def gfx_palabra(frame, g, lf, W, H, seed, R):
    fps = getattr(R, "fps", 30)
    t = (lf + g.get("desde", 0)) / fps + g.get("adelanto", 0.0)
    gf = lf + g.get("start", 0)                                # 99 = gráfico global del motor; si no, seed es el número de plano
    if seed != 99:
        gf = gf + R.shots[seed]["_start"] if seed < len(R.shots) else None
    _dibuja(frame, g, t, R, W, H, gf)

def post_palabra(frame, p, i, s, R):
    fps = getattr(R, "fps", 30)
    t = (s.get("_start", 0) + i) / fps + p.get("adelanto", 0.0)
    return _dibuja(frame, p, t, R, R.W, R.H, s.get("_start", 0) + i)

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

# ----------------------------------------------------------------------------- v3 · toma filmada: recorte estable + luz de penumbra
MULTI_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"
# Curvas medidas contra el reel (percentiles de luma 5/25/50/75/95/99 = 3/5/9/22/74/130; 60 % del cuadro por debajo de 12):
# el fondo se hunde casi a negro, el cuerpo conserva su luz, y las sombras caen a un azul muy oscuro (5, 5, 12).
LUZ = {"curva_cuerpo": [[0, 0], [10, 2], [20, 7], [44, 32], [63, 56], [97, 108], [130, 148], [156, 172], [200, 210], [255, 250]],
       "curva_fondo": [[0, 0], [18, 2], [33, 5], [44, 8], [63, 17], [83, 36], [97, 56], [130, 100], [156, 138], [200, 196], [255, 250]],
       "tono": [[0, "#030308"], [.047, "#05050c"], [.08, "#101119"], [.16, "#24282f"], [.29, "#454c5b"], [.47, "#75788a"],
                [.73, "#bab6c0"], [1, "#f4f2f6"]],
       "mezcla": .55, "mezcla_cuerpo": .36, "pluma": .003, "fondo": 1.0,      # el cuerpo conserva más de su color
       "cuerpo": "auto", "blanco_cuerpo": 104,                 # auto = cada plano se expone hasta que la piel iluminada llega a 104
       "apaga_color": [18, 95, .25]}                           # del fondo: tonos de amarillo a verde (0–180 de OpenCV), a un cuarto

def _es_toma(R, gf):
    if gf is None or not getattr(R, "shots", None):
        return False
    k = 0
    for j, s in enumerate(R.shots):
        if s["_start"] <= gf:
            k = j
    return R.shots[k].get("scene") == "pd_toma"

_fr = {}
def _cuadro_src(S, idx):
    """Cuadro idx de la fuente, con memoria corta: pedir los vecinos no obliga a rebobinar el video."""
    idx = max(0, min(idx, S.n - 1)) if S.n > 0 else max(idx, 0)
    k = (S.path, idx)
    if k not in _fr:
        while len(_fr) > 6:
            _fr.pop(next(iter(_fr)))
        _fr[k] = S.frame(idx / S.sfps)
    return _fr[k]

_multi = {}
def _modelo_multi():
    if "s" not in _multi:
        p = os.path.join(MODELS, "selfie_multiclass_256x256.tflite")
        try:
            if not os.path.exists(p):
                import urllib.request
                print("pd_toma: bajando el modelo de recorte de persona (16 MB, una sola vez)…")
                os.makedirs(MODELS, exist_ok=True)
                urllib.request.urlretrieve(MULTI_URL, p)
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
            _multi["s"] = (mp, vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=p), output_confidence_masks=True)))
        except Exception as e:
            print(f"pd_toma: sin recorte de persona ({e}); la palabra irá DELANTE. Instala mediapipe y corre una vez con internet.")
            _multi["s"] = None
    return _multi["s"]

def _segmenta(img, gamma):
    """Confianza 0–255 de persona. Levanta las sombras SOLO para el modelo: en penumbra pierde brazos y pelo."""
    sg = _modelo_multi()
    if sg is None:
        return None
    mp, seg = sg
    x = cv2.LUT(img, np.clip((np.arange(256) / 255.0) ** gamma * 255, 0, 255).astype(np.uint8))
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB))))
    c = 1.0 - np.squeeze(r.confidence_masks[0].numpy_view())
    return cv2.resize((np.clip(c, 0, 1) * 255).astype(np.uint8), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)

def _cache_dir(R):
    d = os.path.join(getattr(R, "base", "."), "_cache_pd")
    os.makedirs(d, exist_ok=True)
    return d

def _firma(S):
    try:
        return f"{os.path.basename(S.path)}|{os.path.getsize(S.path)}"
    except OSError:
        return S.path

def _chico(img):
    """El recorte trabaja a lo más a 1280 px de ancho: de ahí sale el borde fino y no cuesta el doble."""
    h, w = img.shape[:2]
    k = min(1280.0 / w, 1280.0 / h, 1.0)
    return cv2.resize(img, (int(round(w * k)), int(round(h * k))), interpolation=cv2.INTER_AREA) if k < 1 else img

_zonas = {}
def _zona_persona(R, S, s, m):
    """(caja fija donde está la persona durante ese tramo, luz de su cuerpo): el modelo la mira de cerca y no brinca."""
    a = s.get("in", 0) * S.sfps
    b = a + max(s.get("dur", 1) - 1, 1) / R.fps * s.get("speed", 1.0) * S.sfps
    a, b = int(round(a)), int(round(b))
    k = f"zona2|{_firma(S)}|{a}|{b}|{m.get('sombras', .6)}|{m.get('zona')}"
    if k in _zonas:
        return _zonas[k]
    p = os.path.join(_cache_dir(R), "z_" + hashlib.md5(k.encode()).hexdigest()[:14] + ".json")
    z = json.load(open(p)) if os.path.exists(p) else None
    if z is None:
        x0 = y0 = 1.0; x1 = y1 = 0.0
        luces = []
        for q in (0, .25, .5, .75, 1.0):
            im = _chico(_cuadro_src(S, int(round(a + (b - a) * q))))
            c = _segmenta(im, m.get("sombras", .6))
            if c is None:
                return (0, 0, 1, 1), 90.0
            n, lab, st, _ = cv2.connectedComponentsWithStats((c > 127).astype(np.uint8), 8)
            if n < 2:
                continue
            g = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); h, w = c.shape
            luces.append(float(np.percentile(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[lab == g], 72)))
            x0, y0 = min(x0, st[g, 0] / w), min(y0, st[g, 1] / h)
            x1, y1 = max(x1, (st[g, 0] + st[g, 2]) / w), max(y1, (st[g, 1] + st[g, 3]) / h)
        if m.get("zona"):
            z = list(m["zona"])
        elif x1 <= x0:
            z = [0, 0, 1, 1]
        else:                                                  # cuadrada en píxeles y con aire, sin salirse de la toma
            h, w = _chico(_cuadro_src(S, a)).shape[:2]
            L = max((x1 - x0) * w, (y1 - y0) * h) * 1.14
            cx, cy = (x0 + x1) / 2 * w, (y0 + y1) / 2 * h
            lx, ly = min(L, w), min(L, h)
            xa, ya = min(max(cx - lx / 2, 0), w - lx), min(max(cy - ly / 2, 0), h - ly)
            z = [round(xa / w, 4), round(ya / h, 4), round((xa + lx) / w, 4), round((ya + ly) / h, 4)]
        z = {"zona": z, "luz": round(float(np.median(luces)), 1) if luces else 90.0}
        json.dump(z, open(p, "w"))
    _zonas[k] = tuple(z["zona"]), z["luz"]
    return _zonas[k]

def _confianza(R, S, idx, z, m):
    idx = max(0, min(idx, S.n - 1))
    g = m.get("sombras", .6)
    p = os.path.join(_cache_dir(R), hashlib.md5(f"{_firma(S)}|{idx}|{tuple(z)}|{g}".encode()).hexdigest()[:18] + ".png")
    if p in _mk_mem:
        return _mk_mem[p]
    c = cv2.imread(p, cv2.IMREAD_GRAYSCALE) if os.path.exists(p) else None
    if c is None:
        im = _chico(_cuadro_src(S, idx))
        h, w = im.shape[:2]
        x0, y0, x1, y1 = int(z[0] * w), int(z[1] * h), int(round(z[2] * w)), int(round(z[3] * h))
        r = _segmenta(im[y0:y1, x0:x1], g)
        if r is None:
            return None
        c = np.zeros((h, w), np.uint8)
        c[y0:y1, x0:x1] = r
        cv2.imwrite(p, c)
    if len(_mk_mem) > 24:
        _mk_mem.pop(next(iter(_mk_mem)))
    _mk_mem[p] = c
    return c

def _guiado(I, p, r, eps):
    """Filtro guiado: pega el recorte a la orilla que sí se ve en la imagen (brazos, pelo, hombros)."""
    k = (2 * r + 1, 2 * r + 1)
    mI, mp_ = cv2.blur(I, k), cv2.blur(p, k)
    a = (cv2.blur(I * p, k) - mI * mp_) / (cv2.blur(I * I, k) - mI * mI + eps)
    return cv2.blur(a, k) * I + cv2.blur(mp_ - a * mI, k)

def mate_toma(R, S, s, idx):
    """Recorte de la persona en el cuadro idx de la toma: promedio con sus vecinos (el borde no hierve) + orilla pegada a la imagen."""
    m = dict(s.get("mate") or {})
    z, _ = _zona_persona(R, S, s, m)
    b = _confianza(R, S, idx, z, m)
    if b is None:
        return None
    a, c = _confianza(R, S, idx - 1, z, m), _confianza(R, S, idx + 1, z, m)
    c = cv2.addWeighted(b, .6, cv2.addWeighted(a, .5, c, .5, 0), .4, 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((c > 110).astype(np.uint8), 8)
    if n > 2:                                                  # quita manchas sueltas que no son la persona
        mx = st[1:, cv2.CC_STAT_AREA].max()
        for j in range(1, n):
            if st[j, cv2.CC_STAT_AREA] < m.get("limpia", .06) * mx:
                x, y, w, h = st[j, :4]
                c[max(y - 6, 0):y + h + 6, max(x - 6, 0):x + w + 6][lab[max(y - 6, 0):y + h + 6, max(x - 6, 0):x + w + 6] != 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))] = 0
    H, W = c.shape
    for poli, v in [(q, 0) for q in m.get("quita", [])] + [(q, 255) for q in m.get("pone", [])]:
        cv2.fillPoly(c, [np.int32([[x * W, y * H] for x, y in poli])], v, cv2.LINE_AA)
    im = _chico(_cuadro_src(S, idx))
    I = cv2.LUT(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (((np.arange(256) / 255.0) ** .6) * 255).astype(np.uint8)).astype(np.float32) / 255
    g = _guiado(I, c.astype(np.float32) / 255, max(int(round(W / 200.0)), 2), 2e-4)
    u, r = m.get("umbral", .5), m.get("rampa", .5)
    g = np.clip((g - u) / r + .5, 0, 1)
    return cv2.GaussianBlur((g * 255).astype(np.uint8), (0, 0), max(W / 1600.0, .5))

_lut_luz = {}
def _curva(p, k):
    q = (repr(p), round(k, 4))
    if q not in _lut_luz:
        xs, ys = zip(*p)
        v = np.interp(np.arange(256), xs, ys)
        _lut_luz[q] = np.clip(255 * (1 - (1 - v / 255) ** k) if k != 1 else v, 0, 255).astype(np.uint8)   # exposición sin quemar altas
    return _lut_luz[q]

def _sin_aura(f, mk, n):
    """A contraluz la orilla del recorte trae fondo, y es MÁS claro que el cuerpo: al subirle luz al cuerpo, esa franja se
    vuelve un contorno blanco. Aquí nada de la franja (n px) puede ser más claro que el cuerpo unos píxeles más adentro.
    Donde el fondo es oscuro no hace nada: el filo de luz que sí es de la persona se queda."""
    H, W = mk.shape
    e = 4
    n = max(int(round(n / e)), 1)
    chico = (W // e, H // e)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
    m, c = cv2.resize(mk, chico, interpolation=cv2.INTER_AREA), cv2.resize(f, chico, interpolation=cv2.INTER_AREA)
    a = cv2.multiply(cv2.erode(m, ker), 1 / 255.0, dtype=cv2.CV_32F)                                  # cuerpo seguro
    z = cv2.multiply(cv2.bitwise_not(cv2.dilate(m, ker)), 1 / 255.0, dtype=cv2.CV_32F)                # fondo seguro
    def cerca(q):                                              # color medio de esa parte, extendido hasta la orilla
        v = cv2.GaussianBlur(q, (0, 0), 1.4 * n)
        return cv2.GaussianBlur(cv2.multiply(c, cv2.merge([q, q, q]), dtype=cv2.CV_32F), (0, 0), 1.4 * n) / (v[..., None] + 1e-3), v
    (C, vc), (B, vb) = cerca(a), cerca(z)
    dif = cv2.transform(B - C, np.float32([[.114, .587, .299]]))                                      # cuánto más claro es el fondo ahí
    k = np.clip((dif - 8) / 30, 0, 1) * np.clip((np.minimum(vc, vb) - .01) / .05, 0, 1) * (1 - cv2.GaussianBlur(a, (0, 0), .4 * n))
    if float(k.max()) < .02:
        return f
    k = cv2.resize(k.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    techo = cv2.resize(np.clip(C + 2, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.blendLinear(cv2.min(f, techo), f, k, 1 - k)

def ilumina_toma(f, mk, luz, luz_cuerpo=90.0, escala=1.0):
    """Penumbra con intención: el cuerpo con su curva, el fondo con otra, y un mismo tono frío para todo.
    luz_cuerpo = luma de la piel iluminada en la toma: con "cuerpo": "auto" todos los planos quedan a la misma exposición.
    escala = píxeles de pantalla por cada píxel de una toma de 1920 (el ancho de la franja que se limpia crece con el encuadre)."""
    L = dict(LUZ, **(luz or {}))
    fondo = cv2.LUT(f, _curva(L["curva_fondo"], L["fondo"]))
    if L.get("apaga_color"):                                   # letreros, vigas pintadas: pierden color para no jalar el ojo
        h0, h1, kc = L["apaga_color"]
        hsv = cv2.cvtColor(fondo, cv2.COLOR_BGR2HSV)
        tono = np.arange(256, dtype=np.float32)
        q = np.clip(np.minimum(tono - h0, h1 - tono) / 8 + .5, 0, 1)
        lut = np.clip((1 - q * (1 - kc)) * 255, 0, 255).astype(np.uint8)
        hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], cv2.LUT(hsv[:, :, 0], lut), scale=1 / 255)
        fondo = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    if mk is not None:
        k = L["cuerpo"]
        if k == "auto":
            v = float(np.interp(luz_cuerpo, *zip(*L["curva_cuerpo"])))
            k = float(np.clip(np.log(1 - L["blanco_cuerpo"] / 255) / np.log(max(1 - v / 255, 1e-3)), .7, 2.4)) if v > 1 else 1.0
        lado = max(f.shape[:2])
        n = max(int(round(lado * .0018)), 1)                   # la luz del cuerpo se queda 3 px adentro de la orilla
        w = cv2.erode(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)))
        if L.get("orilla", True):
            f = _sin_aura(f, mk, 14 * escala)
        w = cv2.multiply(cv2.GaussianBlur(w, (0, 0), max(L["pluma"] * lado, .6)), 1 / 255.0, dtype=cv2.CV_32F)
        fondo = PE.grade(fondo, {"stops": L["tono"], "mix": L["mezcla"]})
        cuerpo = PE.grade(cv2.LUT(f, _curva(L["curva_cuerpo"], round(k, 2))), {"stops": L["tono"], "mix": L["mezcla_cuerpo"]})
        return cv2.blendLinear(cuerpo, fondo, w, 1 - w)
    return PE.grade(fondo, {"stops": L["tono"], "mix": L["mezcla"]})

def _camara(s, i, sw, sh, W, H):
    e = s.get("encuadre") or {}
    p = PE.EASE[e.get("ease", "linear")](PE.clamp(i / max(s["dur"] - 1, 1)))
    v = lambda k, d: PE.kf(e.get(k, d), p)
    q = PE.quad(sw, sh, W, H, v("s", 1.0), v("x", 0), v("y", 0), v("rz", 0), 0, 0, "cover")
    return cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), q)

def _apaga(f, mk, ap, i, M, sw, sh, W, H):
    """Una lámpara que se apaga: cae en 1 cuadro y deja 3 o 4 de rescoldo azulado. Sin zona se apaga todo el cuadro."""
    for z in ap:
        n = i - z["desde"]
        if n < 0:
            continue
        cae = z.get("cae", [.30, .13, .06, .025, .01, 0])
        k = cae[min(n, len(cae) - 1)]
        k = z.get("queda", 0.0) + (1 - z.get("queda", 0.0)) * k
        if not z.get("zona"):
            f = cv2.convertScaleAbs(f, alpha=k)
            continue
        x0, y0, x1, y1 = z["zona"]                             # la zona se mueve con la toma: va en fracción de la fuente
        P = np.float32([[[x0 * sw, y0 * sh], [x1 * sw, y0 * sh], [x1 * sw, y1 * sh], [x0 * sw, y1 * sh]]])
        P = cv2.perspectiveTransform(P, M)[0]
        e = 8
        a = np.zeros((H // e + 1, W // e + 1), np.uint8)
        cv2.fillPoly(a, [np.int32(P / e)], 255)
        a = cv2.GaussianBlur(a, (0, 0), max(z.get("pluma", .03) * W / e, .6))
        a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
        if mk is not None and z.get("respeta", True):          # la persona no se apaga con la lámpara: solo pierde un poco de luz
            a = cv2.multiply(a, cv2.addWeighted(cv2.bitwise_not(mk), 1 - z.get("toca", .35), np.full_like(mk, 255), z.get("toca", .35), 0), scale=1 / 255)
        w = cv2.multiply(a, 1 / 255.0, dtype=cv2.CV_32F)
        f = cv2.blendLinear(cv2.convertScaleAbs(f, alpha=k), f, w, 1 - w)
    return f

def pd_toma(R, s, i, k):
    """Toma filmada, lista para llevar una palabra detrás (parámetros en la cabecera del archivo)."""
    S = R.source(s["src"])
    W, H = R.W, R.H
    idx = int(round(max(s.get("in", 0) + i / R.fps * s.get("speed", 1.0), 0) * S.sfps)) if not S.is_img else 0
    f = S.img if S.is_img else _cuadro_src(S, idx)
    sh, sw = f.shape[:2]
    mk = mate_toma(R, S, s, min(idx, S.n - 1)) if (s.get("mate", True) is not False and not S.is_img) else None
    if s.get("flip"):
        f = cv2.flip(f, 1)
        mk = cv2.flip(mk, 1) if mk is not None else None
    M = _camara(s, i, sw, sh, W, H)
    f = cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_AREA if W < sw else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if mk is not None:
        Mk = M @ np.diag([sw / mk.shape[1], sh / mk.shape[0], 1.0])
        mk = cv2.warpPerspective(mk, Mk, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = ilumina_toma(f, mk, s.get("luz"), _zona_persona(R, S, s, dict(s.get("mate") or {}))[1] if mk is not None else 90.0,
                     float(np.sqrt(abs(np.linalg.det(M[:2, :2])))) * sw / 1920.0)
    if s.get("apaga"):
        f = _apaga(f, mk, s["apaga"], i, M, sw, sh, W, H)
        for z in s["apaga"]:                                   # sin luz no hay cuerpo que tape: la palabra se completa en lo oscuro
            if mk is not None and not z.get("zona") and i >= z["desde"]:
                mk = cv2.convertScaleAbs(mk, alpha=max(1 - (i - z["desde"] + 1) / 4.0, 0))
    if not hasattr(R, "_pd_mate"):
        R._pd_mate = {}
    R._pd_mate = {k: (i, mk)} if mk is not None else {}
    return f

SHOTS = {"pd_plano": pd_plano, "pd_toma": pd_toma}
GFX = {"pd_palabra": gfx_palabra}
TRANS = {}
POST = {"pd_palabra": post_palabra}
