"""Relleno fractal dentro de una máscara (referencia: reel DdRkI5hMu64).

Un sujeto (iris, silueta, persona, manos) se rellena con texturas fractales que cambian cada cuadro
(medido: 1 cuadro por textura a 24 fps, ciclo de 9 estilos) y, en las escenas finales, el relleno se
prende y se apaga con un patrón cada vez más espaciado. El relleno REEMPLAZA al sujeto (plano, opaco,
sin sombreado) con borde duro (~1-1.5 px de antialias) y la textura se centra en el sujeto.

Registra:
  SHOTS["rf_escena"]  escena completa: fondo generado o material + sujeto con máscara + relleno.
  POST["relleno_mascara"]  sobre cualquier plano normal (src): calcula la máscara del cuadro y pinta.
  GFX["rf_parpado"], GFX["rf_halo"], GFX["rf_estrellas"]  ayudas sueltas.

Máscaras (clave "mascara"):
  {"modo": "persona"}                   selfie_segmenter (persona entera)
  {"modo": "multiclase", "clases": [1,2,3,4]}   selfie_multiclass: 0 fondo 1 pelo 2 piel cuerpo 3 piel cara 4 ropa 5 otros
  {"modo": "piel"}                      = multiclase con clases [2,3]  (manos)
  {"modo": "iris"}                      face_landmarker, puntos 468-477; si no hay cara usa "circulo"
  {"modo": "circulo", "cx":.5, "cy":.5, "r":.1, "pupila":.33}   fracciones del cuadro de la fuente (r sobre el alto)
  {"modo": "umbral", "thr":110, "inv":true}  silueta oscura sobre papel claro
  {"modo": "secuencia", "ruta": "mascaras/%04d.png"} o {"modo":"video","ruta":"m.mp4"}  máscara precalculada
  Opciones comunes: "mayor": n (deja las n componentes más grandes), "dilata": px, "cache": carpeta.
Las máscaras se guardan en disco por cuadro (carpeta "cache", por defecto <EDL>/_cache_mascaras).

Relleno (clave "relleno"):
  {"estilos": ["S","C","G","P","Z","K","R","W","L"], "cuadros": 1, "fase": 0,
   "patron": "1111001000" | [1,1,0,...] (se repite el último valor), "avanza": "on"|"siempre",
   "pluma": 1.2, "escala": 1.15, "rot": 0, "modo": "reemplazar"|"sombreado", "opacidad": 1,
   "paleta": true | ["#050505","#8a3a06","#ff7a1a","#fff3e6"]}   (true = marca AI Lab School: negro, naranja, blanco)
"""
import os, hashlib, math
import numpy as np, cv2
PE = globals().get("PE")

_HERE_MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models")
MODELS = os.environ.get("RF_MODELS") or next((p for p in (_HERE_MODELS, "/home/claude/tools/models") if os.path.isdir(p)),
                                             os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache", "models"))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX_DIR = os.path.join(REPO, "examples", "relleno_fractal", "texturas")
CICLO = ["S", "C", "G", "P", "Z", "K", "R", "W", "L"]   # orden medido cuadro a cuadro en el original
# letras del análisis -> nombres de kit/fx/texturas_fractales.py (mismo ciclo, rotado)
ALIAS = {"S": "abismo", "C": "cian", "G": "oro", "P": "lavanda", "Z": "espiral", "K": "rosa",
         "R": "mandala", "W": "marfil", "L": "cobre"}

def _ref(W, H):
    """Lado de referencia de los tamaños ("s", "r"): el alto en horizontal (como se midió) y el ancho en vertical,
    para que un sujeto mida los mismos píxeles en 16:9 y en 9:16 en vez de salir al doble y cortado."""
    return H if W >= H else W

# ----------------------------------------------------------------------------- texturas
_TEXMOD = None
def _texmod():
    global _TEXMOD
    if _TEXMOD is None:
        _TEXMOD = False
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "texturas_fractales.py")
        if os.path.exists(p):
            import importlib.util
            try:
                sp = importlib.util.spec_from_file_location("texturas_fractales", p)
                m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
                if hasattr(m, "textura"):
                    _TEXMOD = m
            except Exception as e:      # el otro agente puede estar escribiendo el archivo
                print("relleno_fractal: no pude cargar texturas_fractales:", e)
    return _TEXMOD or None

# paletas provisionales (BGR) por estilo, medidas en el original: color medio de cada estilo
_TMP = {"S": [(40, 20, 120), (200, 190, 40), (60, 30, 200)], "C": [(60, 50, 10), (230, 210, 60), (120, 100, 20)],
        "G": [(10, 40, 70), (90, 190, 230), (20, 80, 140)], "P": [(120, 80, 90), (250, 225, 225), (170, 120, 140)],
        "Z": [(40, 50, 220), (80, 220, 120), (90, 110, 250)], "K": [(110, 40, 170), (230, 200, 250), (150, 70, 220)],
        "R": [(30, 30, 110), (120, 200, 230), (60, 60, 160)], "W": [(60, 70, 80), (240, 245, 250), (140, 150, 160)],
        "L": [(20, 40, 120), (130, 170, 240), (50, 90, 200)]}
_TEXC = {}

def _tex_tmp(nombre, size):
    """Textura provisional: caleidoscopio polar con la paleta del estilo (hasta que existan las definitivas)."""
    k = CICLO.index(nombre) if nombre in CICLO else PE.hash_estable(nombre) % 9
    y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j].astype(np.float32)
    r = np.sqrt(x * x + y * y) + 1e-6; a = np.arctan2(y, x)
    sym = 5 + k
    v = np.sin(a * sym + np.sin(r * (6 + k) * 3.1) * 2.0) * np.cos(r * (9 + 2 * k) - a * (k % 3))
    v2 = np.sin(np.log(r) * (5 + k) + a * (2 + k % 4))
    t = (v * .6 + v2 * .4) * .5 + .5
    c0, c1, c2 = [np.array(c, np.float32) for c in _TMP.get(nombre, _TMP["S"])]
    t3 = t[..., None]
    out = np.where(t3 < .5, c0 + (c2 - c0) * (t3 * 2), c2 + (c1 - c2) * (t3 * 2 - 1))
    lines = (np.abs(np.sin(v * 9)) > .93)[..., None]
    out = np.where(lines, c1, out)
    return np.clip(out, 0, 255).astype(np.uint8)

def textura(nombre, size, t=0.0):
    size = int(max(64, -(-int(size) // 64) * 64))       # tamaños de 64 en 64: la caché sirve entre cuadros
    m_ = _texmod()
    if m_ is not None and nombre in ALIAS and nombre not in getattr(m_, "TODOS", getattr(m_, "ESTILOS", [])):
        nombre = ALIAS[nombre]
    key = (nombre, size)
    if key in _TEXC:
        return _TEXC[key]
    m = _texmod()
    img = None
    if m is not None:
        try:
            img = m.textura(nombre, t, size)
            if img is not None:
                img = np.asarray(img)
                if img.ndim == 3 and img.shape[2] == 4:
                    img = img[..., :3]
                if img.shape[:2] != (size, size):
                    img = cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)
        except Exception as e:
            print("relleno_fractal: textura() falló:", e); img = None
    if img is None:
        for ext in (".png", ".jpg"):
            p = os.path.join(TEX_DIR, nombre + ext)
            if os.path.exists(p):
                im = cv2.imread(p, cv2.IMREAD_COLOR)
                if im is not None:
                    h, w = im.shape[:2]; c = min(h, w)
                    im = im[(h - c) // 2:(h - c) // 2 + c, (w - c) // 2:(w - c) // 2 + c]
                    img = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA if c > size else cv2.INTER_CUBIC)
                    break
    if img is None:
        img = _tex_tmp(nombre, size)
    if len(_TEXC) > 64:
        _TEXC.clear()
    _TEXC[key] = img
    return img

def estilos_disponibles():
    m = _texmod()
    if m is not None and hasattr(m, "ESTILOS"):
        e = m.ESTILOS
        return list(e.keys()) if isinstance(e, dict) else list(e)
    return CICLO

# ----------------------------------------------------------------------------- patrón y estilo por cuadro
def patron_lista(p):
    if p is None:
        return None
    if isinstance(p, str):
        return [1 if ch == "1" else 0 for ch in p if ch in "01"]
    return [1 if v else 0 for v in p]

def estado(rel, i):
    """(encendido, nombre_estilo) para el cuadro local i."""
    pat = patron_lista(rel.get("patron"))
    on = 1 if pat is None else (pat[i] if i < len(pat) else pat[-1] if rel.get("repite_ultimo", True) else 0)
    est = rel.get("estilos") or CICLO
    q = max(1, int(rel.get("cuadros", 1)))
    if rel.get("secuencia"):                      # lista explícita de estilos por cuadro ("-" = apagado)
        seq = rel["secuencia"]; n = seq[min(i, len(seq) - 1)]
        return (n not in ("-", None, "")), n
    if rel.get("avanza", "on") == "on" and pat is not None:
        n_on = sum(pat[:min(i, len(pat))]) + (0 if i < len(pat) else (i - len(pat)) * pat[-1])
        idx = n_on // q
    else:
        idx = i // q
    return bool(on), est[(idx + rel.get("fase", 0)) % len(est)]

# ----------------------------------------------------------------------------- máscaras (MediaPipe + caché)
_URLS = {"selfie_multiclass_256x256.tflite": "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite",
         "selfie_segmenter.tflite": "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite",
         "face_landmarker.task": "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task"}
def _modelo_ok(model):
    """True si el modelo está en MODELS; si falta, intenta bajarlo una vez (Google, Apache-2.0)."""
    p = os.path.join(MODELS, model)
    if os.path.exists(p):
        return True
    if model in _URLS:
        try:
            import urllib.request
            os.makedirs(MODELS, exist_ok=True)
            print("relleno_fractal: bajando", model); urllib.request.urlretrieve(_URLS[model], p)
            return os.path.exists(p)
        except Exception as e:
            print("relleno_fractal: no pude bajar", model, "->", e)
    return False

_SEG = {}
def _segmenter(model):
    if model not in _SEG:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=os.path.join(MODELS, model)),
                                           output_category_mask=True, output_confidence_masks=True)
        _SEG[model] = (mp, vision.ImageSegmenter.create_from_options(opt))
    return _SEG[model]

_FACE = {}
def _face():
    if "f" not in _FACE:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=os.path.join(MODELS, "face_landmarker.task")), num_faces=1)
        _FACE["f"] = (mp, vision.FaceLandmarker.create_from_options(opt))
    return _FACE["f"]

def _keep_largest(m, n):
    num, lab, st, _ = cv2.connectedComponentsWithStats((m > 127).astype(np.uint8), 8)
    if num <= 2:
        return m
    order = np.argsort(-st[1:, cv2.CC_STAT_AREA])[:n] + 1
    keep = np.isin(lab, order)
    return np.where(keep, m, 0).astype(np.uint8)

def calcula_mascara(img, spec):
    """img BGR -> máscara uint8 0..255 del mismo tamaño."""
    modo = spec.get("modo", "persona")
    h, w = img.shape[:2]
    if spec.get("aclara"):                             # exponente < 1: MediaPipe encuentra a la persona en una toma casi negra
        img = cv2.LUT(img, (255 * (np.arange(256) / 255.0) ** spec["aclara"]).astype(np.uint8))
    if modo in ("persona", "multiclase", "piel"):
        model = "selfie_segmenter.tflite" if modo == "persona" else "selfie_multiclass_256x256.tflite"
        if modo != "persona" and not _modelo_ok(model):          # sin multiclase: cae a silueta de persona
            print("relleno_fractal: sin", model, "-> uso modo persona"); modo, model = "persona", "selfie_segmenter.tflite"
        mp, seg = _segmenter(model)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        if modo == "persona":
            conf = np.squeeze(res.confidence_masks[-1].numpy_view())
            m = (np.clip(conf, 0, 1) * 255).astype(np.uint8)
        else:
            clases = spec.get("clases", [2, 3] if modo == "piel" else [1, 2, 3, 4, 5])
            confs = [np.squeeze(c.numpy_view()) for c in res.confidence_masks]
            acc = np.zeros(confs[0].shape, np.float32)
            for c in clases:
                acc += confs[c]
            m = (np.clip(acc, 0, 1) * 255).astype(np.uint8)
        if m.shape[:2] != (h, w):
            m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
        m = np.where(m > int(spec.get("umbral_conf", .5) * 255), 255, 0).astype(np.uint8)
    elif modo == "umbral":
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        g = cv2.GaussianBlur(g, (0, 0), spec.get("suave", 1.0))
        m = ((g < spec.get("thr", 110)) if spec.get("inv", True) else (g > spec.get("thr", 110))).astype(np.uint8) * 255
    elif modo in ("iris", "circulo"):
        m = np.zeros((h, w), np.uint8)
        cx, cy, r = spec.get("cx", .5) * w, spec.get("cy", .5) * h, spec.get("r", .1) * h
        if modo == "iris":
            try:
                mp, fl = _face()
                res = fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))
                if res.face_landmarks:
                    L = res.face_landmarks[0]; ii = spec.get("ojo", 0)
                    c0, ring = (468, range(469, 473)) if ii == 0 else (473, range(474, 478))
                    cx, cy = L[c0].x * w, L[c0].y * h
                    r = np.mean([math.hypot(L[j].x * w - cx, L[j].y * h - cy) for j in ring])
            except Exception as e:
                print("relleno_fractal: iris sin face_landmarker:", e)
        cv2.circle(m, (int(cx), int(cy)), int(r), 255, -1, cv2.LINE_AA)
        if spec.get("pupila"):
            cv2.circle(m, (int(cx), int(cy)), int(r * spec["pupila"]), 0, -1, cv2.LINE_AA)
        if spec.get("parpado_y") is not None:            # recorta lo que tapa el párpado (fracción del alto)
            m[:int(spec["parpado_y"] * h)] = 0
    elif modo == "ojo":                                # ojo filmado: anillo del iris recortado por el contorno de los párpados
        m = np.zeros((h, w), np.uint8); cx, cy, r = spec["cx"] * w, spec["cy"] * h, spec["r"] * h
        cv2.ellipse(m, (int(cx), int(cy)), (int(r * spec.get("ancho", 1.0)), int(r)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        if spec.get("pupila"):
            cv2.circle(m, (int(cx), int(cy)), int(r * spec["pupila"]), 0, -1, cv2.LINE_AA)
        if spec.get("parpados"):                       # polígono (fracciones de la toma) con lo que se ve del ojo
            q = np.zeros((h, w), np.uint8); cv2.fillPoly(q, [np.int32([(x * w, y * h) for x, y in spec["parpados"]])], 255, cv2.LINE_AA)
            m = np.minimum(m, q)
    else:
        raise ValueError("modo de máscara desconocido: " + str(modo))
    if spec.get("zona"):                               # [x0,y0,x1,y1]: solo cuenta lo que cae ahí (quita micrófonos, muebles…)
        x0, y0, x1, y1 = spec["zona"]; z = np.zeros_like(m); z[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 255; m = np.minimum(m, z)
    if spec.get("cierra"):                         # cierre morfológico: tapa agujeros (manos en B/N)
        c = int(spec["cierra"]); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * c + 1, 2 * c + 1))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    if spec.get("mayor"):
        m = _keep_largest(m, int(spec["mayor"]))
    if spec.get("dilata"):
        d = int(spec["dilata"]); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * abs(d) + 1, 2 * abs(d) + 1))
        m = cv2.dilate(m, k) if d > 0 else cv2.erode(m, k)
    return m

_MEM = {}
def mascara_cacheada(R, spec, key, img_fn, idx=None):
    """Máscara con caché en disco. img_fn() devuelve la imagen sobre la que se calcula."""
    modo = spec.get("modo", "persona")
    base = getattr(R, "base", ".") if R is not None else "."
    if modo in ("secuencia", "video"):
        ruta = spec["ruta"] if os.path.isabs(spec["ruta"]) else os.path.join(base, spec["ruta"])
        if modo == "secuencia":
            m = cv2.imread(ruta % idx, cv2.IMREAD_GRAYSCALE)
        else:
            cap = _MEM.setdefault(("cap", ruta), cv2.VideoCapture(ruta)); cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, f = cap.read(); m = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) if ok else None
        return m
    h = hashlib.md5((repr(sorted((k, str(v)) for k, v in spec.items())) + "|" + key).encode()).hexdigest()[:16]
    if h in _MEM:
        return _MEM[h]
    cdir = spec.get("cache") or os.path.join(base, "_cache_mascaras")
    os.makedirs(cdir, exist_ok=True)
    p = os.path.join(cdir, h + ".png")
    m = cv2.imread(p, cv2.IMREAD_GRAYSCALE) if os.path.exists(p) else None
    if m is None:
        m = calcula_mascara(img_fn(), spec)
        cv2.imwrite(p, m)
    if len(_MEM) > 300:
        _MEM.clear()
    _MEM[h] = m
    return m

# ----------------------------------------------------------------------------- pintar el relleno
def pinta(frame, mask, nombre, rel, i=0):
    """Pinta la textura `nombre` dentro de `mask` (uint8, tamaño del cuadro). Devuelve cuadro nuevo."""
    H, W = frame.shape[:2]
    ys, xs = np.nonzero(mask > 127)
    if len(xs) < 20:
        return frame
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = rel.get("cx"), rel.get("cy")
    cx = xs.mean() if cx is None else cx * W
    cy = ys.mean() if cy is None else cy * H
    size = int(max(x1 - x0, y1 - y0) * rel.get("escala", 1.15)) + 4
    size = max(size, 16)
    tex = textura(nombre, size, i / 24.0)
    if rel.get("paleta"):                       # recolorear con un degradado propio (p. ej. marca: negro, naranja, blanco)
        cols = rel["paleta"] if isinstance(rel["paleta"], list) else ["#050505", "#8a3a06", "#ff7a1a", "#fff3e6"]
        key = ("pal", nombre, tex.shape[0], tuple(cols))
        if key not in _TEXC:
            g = cv2.equalizeHist(cv2.cvtColor(tex, cv2.COLOR_BGR2GRAY))
            cs = [tuple(int(c.lstrip("#")[k:k + 2], 16) for k in (4, 2, 0)) for c in cols]
            xs = np.linspace(0, 255, len(cs)); lut = np.zeros((256, 1, 3), np.uint8)
            for ch in range(3):
                lut[:, 0, ch] = np.interp(np.arange(256), xs, [c[ch] for c in cs]).astype(np.uint8)
            _TEXC[key] = cv2.LUT(cv2.merge([g, g, g]), lut)
        tex = _TEXC[key]
    size = tex.shape[0]
    rot = rel.get("rot", 0)
    # colocar la textura centrada en el sujeto (lienzo del cuadro)
    M = np.float32([[1, 0, cx - size / 2], [0, 1, cy - size / 2]])
    if rot:
        Rm = cv2.getRotationMatrix2D((size / 2, size / 2), rot, 1.0)
        M = np.vstack([M, [0, 0, 1]]) @ np.vstack([Rm, [0, 0, 1]]); M = M[:2].astype(np.float32)
    big = cv2.warpAffine(tex, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    a = mask.astype(np.float32) / 255.0
    pl = rel.get("pluma", 1.2)
    if pl and pl > 0:
        a = cv2.GaussianBlur(a, (0, 0), pl)
    a *= rel.get("opacidad", 1.0)
    if rel.get("modo", "reemplazar") == "sombreado":
        lum = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
        mu = max(float(lum[mask > 127].mean()), 1.0)
        big = np.clip(big.astype(np.float32) * (lum / mu)[..., None] ** rel.get("sombra_gamma", .7), 0, 255)
    big = big.astype(np.float32)
    if rel.get("limbo") or rel.get("borde"):
        dist = cv2.distanceTransform((mask > 127).astype(np.uint8), cv2.DIST_L2, 5)
        if rel.get("limbo"):                         # iris: se oscurece hacia el borde exterior (limbo)
            L = rel["limbo"]; w = L.get("px", 12)
            big *= (1 - L.get("k", .45) * np.exp(-dist / w))[..., None]
        if rel.get("borde"):                         # siluetas: el fondo claro "envuelve" el borde (light wrap)
            B = rel["borde"]; w = B.get("px", 8)
            col = np.array(PE.hex2bgr(B["color"]) if isinstance(B.get("color"), str) else B.get("color", (252, 250, 253)), np.float32)
            kk = (B.get("k", .4) * np.exp(-dist / w))[..., None]
            big = big * (1 - kk) + col * kk
    a3 = a[..., None]
    out = frame.astype(np.float32) * (1 - a3) + big * a3
    if rel.get("brillos"):                           # devuelve los brillos especulares del material (luma > umbral)
        lum = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hb = cv2.GaussianBlur(((lum > rel["brillos"]) & (mask > 0)).astype(np.float32), (0, 0), 1.2)[..., None]
        out = out * (1 - hb) + frame.astype(np.float32) * hb
    return np.clip(out, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- fondos generados
def fondo_blanco(W, H, p):
    return np.full((H, W, 3), PE.hex2bgr(p.get("color", "#fcfafd")) if PE else (253, 250, 252), np.uint8)

def fondo_halo(W, H, p, i=0):
    """Contraluz: círculo luminoso (cian claro al centro, lavanda al borde) sobre azul noche."""
    cx, cy, r = p.get("cx", .49) * W, p.get("cy", .48) * H, p.get("r", .36) * _ref(W, H)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    bg = np.array(p.get("fondo", (30, 18, 14)), np.float32)
    c0 = np.array(p.get("centro", (205, 182, 140)), np.float32)
    c1 = np.array(p.get("borde", (150, 118, 120)), np.float32)
    core = np.clip(1 - d, 0, 1) ** .55
    edge = 1 / (1 + np.exp((d - 1) * p.get("dureza", 9)))
    col = c1[None, None] * (1 - core[..., None]) + c0[None, None] * core[..., None]
    out = bg[None, None] * (1 - edge[..., None]) + col * edge[..., None]
    vig = np.clip(1 - ((x / W - .5) ** 2 + (y / H - .5) ** 2) * p.get("vineta", 1.6), 0.15, 1)
    out *= vig[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

def fondo_estrellas(W, H, p, i=0):
    """Negro con campo de estrellas tenue y un brillo central pequeño (escena de manos)."""
    rnd = np.random.RandomState(p.get("seed", 7))
    out = np.zeros((H, W, 3), np.float32)
    n = p.get("n", 260)
    xs, ys = rnd.rand(n) * W, rnd.rand(n) * H
    b = rnd.rand(n) ** 3 * p.get("brillo", 70)
    for x, y, v in zip(xs, ys, b):
        out[int(y), int(x)] = (v * .8, v * .85, v)
    out = cv2.GaussianBlur(out, (0, 0), .7) * 2.2
    cx, cy = p.get("cx", .5) * W, p.get("cy", .48) * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / _ref(W, H)
    pulse = 1 + .25 * math.sin(i * .9)
    glow = (np.exp(-(d / .012) ** 2) * 200 + np.exp(-(d / .09) ** 2) * 22) * pulse
    out += glow[..., None] * np.array([.55, .78, 1.0], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def fondo_campo(W, H, p, i=0):
    """Llanura de noche azul: cielo cian uniforme, horizonte a 0.68, suelo casi negro con grano."""
    hz = p.get("horizonte", .68)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    sky0, sky1 = np.array(p.get("cielo_arriba", (146, 124, 42)), np.float32), np.array(p.get("cielo_horizonte", (112, 86, 32)), np.float32)
    g0, g1 = np.array(p.get("suelo_cerca", (22, 15, 14)), np.float32), np.array(p.get("suelo_lejos", (60, 44, 22)), np.float32)
    ts = np.clip(y / hz, 0, 1) ** 1.6
    sky = sky0 * (1 - ts[..., None]) + sky1 * ts[..., None]
    tg = np.clip((y - hz) / (1 - hz), 0, 1) ** .35
    gnd = g1 * (1 - tg[..., None]) + g0 * tg[..., None]
    out = np.where((y < hz)[..., None], sky, gnd) * np.ones((1, W, 1), np.float32)
    out *= (1 - .18 * (np.abs(x - .5) * 2) ** 2)[..., None]
    rnd = np.random.RandomState(3)
    noise = rnd.randn(H, W).astype(np.float32) * 6
    out += (noise * (y > hz))[..., None]
    for k in range(p.get("luces", 6)):             # lucecitas rojas lejanas en el horizonte
        px = int((.02 + .03 * k) * W); py = int(hz * H) - 3
        if (i // 12 + k) % 2 == 0:
            cv2.circle(out, (px, py), 2, (60, 60, 200), -1, cv2.LINE_AA)
    return np.clip(out, 0, 255).astype(np.uint8)

FONDOS = {"blanco": fondo_blanco, "halo": fondo_halo, "estrellas": fondo_estrellas, "campo": fondo_campo}

def parpado(frame, p, lf):
    """Párpado que se abre: banda de piel oscura que sube desde el borde inferior del ojo (cuadros 0-3)."""
    H, W = frame.shape[:2]
    n = p.get("cuadros", 4)
    cer = p.get("cerrado", 0)                      # cuadros con el ojo cerrado antes de abrir
    t = min(1.0, max(0.0, (lf - cer + 1) / max(n - cer, 1)))
    t = 1 - (1 - t) ** 2
    cx, cy, rx, ry = p.get("cx", .47) * W, p.get("cy", .52) * H, p.get("rx", .2) * W, p.get("ry", .13) * H
    lid = np.array(p.get("color", (150, 175, 225)), np.float32)
    m = np.zeros((H, W), np.float32)
    top = cy - ry + (2 * ry) * (1 - t) * .98            # el borde del párpado baja -> se abre
    cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    yy = np.arange(H, dtype=np.float32)[:, None]
    m *= (yy < top).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), p.get("suave", 6))
    yy2 = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    xx2 = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    rnd = np.random.RandomState(11)
    tex = cv2.GaussianBlur(rnd.randn(H // 4, W // 4).astype(np.float32), (0, 0), 1.5)
    tex = cv2.resize(tex, (W, H))[..., None] * 6
    shade = lid[None, None] * (1.1 - .35 * np.abs(xx2 - p.get("cx", .47)) * 2) * (0.8 + .35 * (1 - np.abs(yy2 - p.get("cy", .52)) * 3)) + tex
    shade = np.clip(shade, 0, 255)
    out = frame.astype(np.float32) * (1 - m[..., None]) + shade * m[..., None]
    if t < 1:                                         # línea de pestañas en el borde del párpado
        ov = out.copy()
        cv2.ellipse(ov, (int(cx), int(top)), (int(rx * .85), int(ry * .12)), 0, 0, 180, (30, 45, 70), 4, cv2.LINE_AA)
        out = ov
    return np.clip(out, 0, 255).astype(np.uint8)
    out = frame.astype(np.float32) * (1 - m[..., None]) + shade * m[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- sujeto colocado
def _coloca(img, W, H, pl):
    """Matriz afín que coloca la fuente: centro (x,y) en fracciones, alto relativo s, giro rz, espejo flip."""
    h, w = img.shape[:2]
    sc = pl.get("s", 1.0) * _ref(W, H) / h
    cx, cy = pl.get("x", .5) * W, pl.get("y", .5) * H
    M = cv2.getRotationMatrix2D((w / 2, h / 2), pl.get("rz", 0), sc)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    if pl.get("flip"):
        F = np.float32([[-1, 0, w], [0, 1, 0], [0, 0, 1]])
        M = (np.vstack([M, [0, 0, 1]]) @ F)[:2]
    return M.astype(np.float32)

def _kf(v, p):
    if isinstance(v, list) and len(v) == 2 and all(isinstance(z, (int, float)) for z in v):
        return v[0] + (v[1] - v[0]) * p
    return v

def rf_escena(R, s, i, k):
    W, H, dur = R.W, R.H, s["dur"]
    p = i / max(dur - 1, 1)
    fd = s.get("fondo", {"tipo": "src"})
    tipo = fd.get("tipo", "src")
    rel = s.get("relleno", {})
    mspec = s.get("mascara", {"modo": "persona"})
    suj = s.get("sujeto")
    if tipo == "src":
        sp = {kk: s[kk] for kk in ("src", "in", "speed", "flip", "fit", "color") if kk in s}
        sp["cam"] = s.get("plate_cam", {"s": [1, 1]})
        f = R.plate(sp, i, dur)
        if s.get("look_base"):
            f = PE.grade(f, s["look_base"])
        mask = mascara_cacheada(R, mspec, f"{s.get('src')}|{k}|{i}|{W}x{H}|{s.get('in',0)}|{s.get('plate_cam')}", lambda: f, i)
        if mask is not None and mask.shape[:2] != (H, W):
            mask = cv2.resize(mask, (W, H))
    else:
        f = FONDOS[tipo](W, H, fd, i) if tipo != "blanco" else fondo_blanco(W, H, fd)
        if s.get("look_base"):
            f = PE.grade(f, s["look_base"])
        mask = np.zeros((H, W), np.uint8)
        if suj:
            src = R.source(suj["src"])
            t = suj.get("in", 0) + i / R.fps * suj.get("speed", 1.0)
            img = src.frame(t)
            if suj.get("recorte"):                       # [x0,y0,x1,y1] en fracciones de la fuente
                x0, y0, x1, y1 = suj["recorte"]; hh, ww = img.shape[:2]
                img = img[int(y0 * hh):int(y1 * hh), int(x0 * ww):int(x1 * ww)]
            sidx = int(round(t * (getattr(src, "sfps", 24) or 24))) if not src.is_img else 0
            m0 = mascara_cacheada(R, mspec, f"{suj['src']}|{sidx}|{img.shape}|{suj.get('recorte')}", lambda: img, sidx)
            colocs = suj.get("copias") or [{}]
            for c in colocs:
                pl = {kk: _kf(suj.get(kk, dflt), p) for kk, dflt in (("x", .5), ("y", .5), ("s", 1.0), ("rz", 0), ("flip", False))}
                pl.update({kk: _kf(v, p) for kk, v in c.items()})
                M = _coloca(img, W, H, pl)
                mm = cv2.warpAffine(m0, M, (W, H), flags=cv2.INTER_LINEAR)
                ren = suj.get("render", "orig")
                if ren != "ocultar":
                    if ren == "negro":
                        layer = np.full((H, W, 3), PE.hex2bgr(suj.get("color", "#030304")), np.uint8)
                    else:
                        layer = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
                        if suj.get("look"):
                            layer = PE.grade(layer, suj["look"])
                        if suj.get("gain"):
                            layer = cv2.convertScaleAbs(layer, alpha=suj["gain"][0], beta=suj["gain"][1] if len(suj["gain"]) > 1 else 0)
                    a = cv2.GaussianBlur(mm.astype(np.float32) / 255, (0, 0), suj.get("pluma", 1.0))[..., None]
                    f = (f.astype(np.float32) * (1 - a) + layer.astype(np.float32) * a).astype(np.uint8)
                mask = np.maximum(mask, mm)
    on, nombre = estado(rel, i)
    if on and mask is not None:
        f = pinta(f, mask, nombre, rel, i)
    if s.get("parpado") and i < s["parpado"].get("cuadros", 4):
        f = parpado(f, s["parpado"], i)
    return f

def post_relleno(frame, pp, i, s, R):
    """POST para planos normales: máscara del cuadro (MediaPipe o precalculada) + textura."""
    H, W = frame.shape[:2]
    mspec = pp.get("mascara", {"modo": "persona"})
    li = i - pp.get("start", 0)
    m = mascara_cacheada(R, mspec, f"post|{s.get('src')}|{s.get('_start')}|{i}|{W}x{H}", lambda: frame, li)
    if m is None:
        return frame
    if m.shape[:2] != (H, W):
        m = cv2.resize(m, (W, H))
    on, nombre = estado(pp, li)
    return pinta(frame, m, nombre, pp, li) if on else frame

def gfx_parpado(frame, g, lf, W, H, seed, R):
    frame[:] = parpado(frame, g, lf)

def gfx_fondo(nombre):
    def fn(frame, g, lf, W, H, seed, R):
        bg = FONDOS[nombre](W, H, g, lf) if nombre != "blanco" else fondo_blanco(W, H, g)
        a = g.get("opacity", 1.0)
        frame[:] = cv2.addWeighted(bg, a, frame, 1 - a, 0)
    return fn

SHOTS = {"rf_escena": rf_escena}
GFX = {"rf_parpado": gfx_parpado, "rf_halo": gfx_fondo("halo"), "rf_estrellas": gfx_fondo("estrellas"), "rf_campo": gfx_fondo("campo")}
TRANS = {}
POST = {"relleno_mascara": post_relleno}


# ============================================================================= segunda ronda: sujetos generados
def _ruido(H, W, escala, seed, sigma=None):
    rnd = np.random.RandomState(seed)
    n = rnd.randn(max(2, H // escala), max(2, W // escala)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(n, (0, 0), sigma) if sigma else n

_OJO_BASE = {}
def ojo_generado(W, H, p, i):
    """Ojo en cualquier formato: se midió en 3:2; en cuadros más angostos (4:3, 1:1, 9:16) se dibuja sobre un lienzo
    virtual más ancho con el ojo a escala del ancho y se recorta centrado en el ojo (no se estira ni se corta)."""
    if W / float(H) >= 1.45 or p.get("_hk"):
        return _ojo_generado(W, H, p, i)
    Wv = int(min(1.5 * H, 1.92 * W)) // 2 * 2            # el ojo (0.48 del lienzo) ocupa ~0.92 del ancho en vertical
    q = dict(p, _hk=(Wv / 1.5) / H)
    f, m = _ojo_generado(Wv, H, q, i)
    xo = int(min(max((p.get("x0", .23) + p.get("x1", .71)) / 2 * Wv - W / 2, 0), Wv - W))
    return np.ascontiguousarray(f[:, xo:xo + W]), np.ascontiguousarray(m[:, xo:xo + W])

def _ojo_generado(W, H, p, i):
    """Ojo macro fotorrealista por código (piel con poros, esclerótica con venas, párpado con pestañas, luz cálida,
    viñeta oscura a la derecha). Devuelve (cuadro BGR, máscara del iris sin pupila ya recortada por los párpados)."""
    ap = p.get("aperturas", [0, 0, 0, .45, 1])
    a = ap[i] if i < len(ap) else ap[-1]
    cx, cy, ri = p.get("cx", .45) * W, p.get("cy", .53) * H, p.get("r_iris", .11) * W
    x0, x1 = p.get("x0", .23) * W, p.get("x1", .71) * W
    Hk = H * p.get("_hk", 1.0)                           # alto de referencia de párpados y pestañas
    hu, hl = p.get("hu", .165) * Hk, p.get("hl", .1) * Hk
    key = (W, H, p.get("_hk", 1.0))
    if key not in _OJO_BASE:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        xn, yn = x / W, y / H
        # piel cálida: luz desde arriba-izquierda, sombra fuerte a la derecha y en la banda de la ceja
        lum = np.clip(1.05 - 1.0 * np.clip((xn - .5) / .35, 0, 1) ** 1.1 - .35 * np.clip((.15 - xn) / .15, 0, 1), 0, 1.2)
        lum *= 1 - .55 * np.exp(-((yn - .12) / .1) ** 2) * np.clip(1 - xn * 1.2, 0, 1)
        lum *= .75 + .35 * np.exp(-((xn - .42) ** 2 / .12 + (yn - .7) ** 2 / .08))
        lum += .025 * _ruido(H, W, 90, 1, 20)
        dark, mid, light = np.array([2, 10, 45], np.float32), np.array([38, 62, 150], np.float32), np.array([110, 148, 222], np.float32)
        l3 = np.clip(lum, 0, 1.2)[..., None]
        skin = np.where(l3 < .55, dark + (mid - dark) * (l3 / .55), mid + (light - mid) * np.clip((l3 - .55) / .55, 0, 1))
        por = _ruido(H, W, 2, 2) * 3 + _ruido(H, W, 6, 3, 1.5) * 3
        skin += por[..., None] * l3
        # cejas: pelo cobrizo arriba
        rnd = np.random.RandomState(5)
        br = np.zeros((H, W), np.float32)
        for _ in range(900):
            bx = rnd.uniform(-.05, .75) * W; by = (rnd.triangular(-.08, -.02, .26) + .04 * math.sin(bx / W * 3)) * H
            L = rnd.uniform(.03, .08) * W; ang = rnd.uniform(-.35, .05)
            cv2.line(br, (int(bx), int(by)), (int(bx + L * math.cos(ang)), int(by + L * math.sin(ang))), rnd.uniform(.3, 1), 2, cv2.LINE_AA)
        br = cv2.GaussianBlur(br, (0, 0), 1.6)[..., None] * .8
        skin = skin * (1 - .5 * np.clip(br, 0, 1)) + np.array([30, 70, 140], np.float32) * .5 * np.clip(br, 0, 1) * l3
        # esclerótica con venas
        scl = np.full((H, W, 3), (175, 190, 222), np.float32)
        scl *= (1 - .45 * np.clip(np.abs(xn - cx / W) / .25, 0, 1) ** 1.5)[..., None]
        vein = np.zeros((H, W), np.float32)
        for k in range(40):
            side = -1 if k % 2 else 1
            px, py = cx + side * rnd.uniform(1.3, 2.4) * ri, cy + rnd.uniform(-.6, .6) * ri
            pts = [(px, py)]
            for _ in range(6):
                px += -side * rnd.uniform(.05, .18) * ri; py += rnd.uniform(-.08, .08) * ri; pts.append((px, py))
            cv2.polylines(vein, [np.int32(pts)], False, rnd.uniform(.3, .9), 1, cv2.LINE_AA)
        vein = cv2.GaussianBlur(vein, (0, 0), .8)[..., None]
        scl = scl * (1 - .55 * vein) + np.array([60, 60, 190], np.float32) * .55 * vein
        # iris y pupila (se tapan con la textura casi siempre)
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        irisc = np.array([40, 70, 95], np.float32) * (1 + .3 * np.sin(np.arctan2(y - cy, x - cx) * 40))[..., None]
        eye = np.where((d < ri)[..., None], irisc * (1 - .5 * (d / ri) ** 4)[..., None], scl)
        eye = np.where((d < ri * p.get("pupila", .34))[..., None], np.array([6, 6, 8], np.float32), eye)
        _OJO_BASE[key] = (skin, eye, d, xn, yn)
    skin, eye, d, xn, yn = _OJO_BASE[key]
    # contorno de párpados
    xs = np.arange(W, dtype=np.float32)
    u = np.clip((xs - x0) / (x1 - x0), 0, 1)
    sh = np.clip(np.sin(np.pi * u ** p.get("sesgo", .85)), 0, 1)
    yl = cy + hl * sh ** 1.2 + (u - .5) * p.get("incl", .03) * Hk
    yu = yl - (hu + hl) * sh ** .8 * a
    yy = np.arange(H, dtype=np.float32)[:, None]
    inside = ((yy > yu[None]) & (yy < yl[None]) & (u[None] > 0) & (u[None] < 1)).astype(np.float32)
    inside = cv2.GaussianBlur(inside, (0, 0), 2.2)
    dist_o = cv2.distanceTransform((inside < .5).astype(np.uint8), cv2.DIST_L2, 5)
    sock = (1 - .45 * np.exp(-dist_o / (.035 * Hk)))[..., None]
    skin = skin * sock
    # sombra del párpado superior sobre el ojo
    sh_lid = np.clip((yy - yu[None]) / (.06 * Hk), 0, 1) ** .6
    f = skin * (1 - inside[..., None]) + eye * (sh_lid * inside)[..., None] * (.55 + .45 * np.clip(1 - (xn - .5) * 1.2, 0, 1))[..., None]
    # pliegue del párpado y línea de agua
    crease = np.zeros((H, W), np.float32)
    pts_c = np.int32([(xx, yu[xx] - .07 * Hk * sh[xx] - .02 * Hk) for xx in range(int(x0), int(x1), 6)]) if a > .1 else np.int32([(xx, yl[xx] - .07 * Hk * sh[xx]) for xx in range(int(x0), int(x1), 6)])
    cv2.polylines(crease, [pts_c], False, 1.0, int(.012 * Hk), cv2.LINE_AA)
    crease = cv2.GaussianBlur(crease, (0, 0), .012 * Hk)[..., None]
    f *= 1 - .45 * crease
    wl = np.zeros((H, W), np.float32)
    cv2.polylines(wl, [np.int32([(xx, yl[xx] + 3) for xx in range(int(x0), int(x1), 4)])], False, 1.0, 5, cv2.LINE_AA)
    wl = cv2.GaussianBlur(wl, (0, 0), 2)[..., None]
    f = f * (1 - .5 * wl) + np.array([110, 120, 200], np.float32) * .5 * wl
    # pestañas
    lash = np.zeros((H, W), np.float32)
    rnd = np.random.RandomState(9)
    for k in range(140):
        uu = rnd.uniform(.04, .97); xx = int(x0 + uu * (x1 - x0))
        L = (.015 + .025 * math.sin(math.pi * uu)) * Hk * rnd.uniform(.7, 1.2)
        if a > .2:      # abiertas: hacia arriba y afuera desde el borde superior
            ang = -math.pi / 2 + (uu - .5) * 1.6 + rnd.uniform(-.2, .2); y0_ = yu[xx]
        else:           # cerrado: pestañas abajo
            ang = math.pi / 2 + (uu - .5) * 1.2 + rnd.uniform(-.2, .2); y0_ = yl[xx]
        pts = [(xx + L * t * math.cos(ang) + (L * .25 * t * t) * (1 if uu > .5 else -1), y0_ + L * t * math.sin(ang)) for t in np.linspace(0, 1, 5)]
        cv2.polylines(lash, [np.int32(pts)], False, rnd.uniform(.4, .8), 1, cv2.LINE_AA)
    for k in range(60):         # pestañas inferiores cortas
        uu = rnd.uniform(.1, .95); xx = int(x0 + uu * (x1 - x0)); L = .015 * Hk * rnd.uniform(.6, 1.3)
        ang = math.pi / 2 + (uu - .5) * 1.0
        cv2.line(lash, (xx, int(yl[xx] + 4)), (int(xx + L * math.cos(ang)), int(yl[xx] + 4 + L * math.sin(ang))), .5, 1, cv2.LINE_AA)
    lash = cv2.GaussianBlur(lash, (0, 0), .7)[..., None]
    lashcol = np.array([20, 45, 90], np.float32) if a <= .2 else np.array([8, 12, 22], np.float32)
    f = f * (1 - .85 * lash) + lashcol * .85 * lash
    # brillo especular
    hx, hy = int(cx - ri * .32), int(cy - ri * .38)
    spec = np.zeros((H, W), np.float32); cv2.ellipse(spec, (hx, hy), (int(ri * .09), int(ri * .14)), -20, 0, 360, 1.0, -1, cv2.LINE_AA)
    spec = cv2.GaussianBlur(spec, (0, 0), 2)[..., None] * inside[..., None]
    f = f * (1 - spec) + 250 * spec
    f = np.clip(f, 0, 255).astype(np.uint8)
    # máscara del iris: anillo pupila..iris recortado por los párpados
    m = ((d < ri) & (d > ri * p.get("pupila", .34))).astype(np.float32) * inside
    cv2.ellipse(m, (hx, hy), (int(ri * .09), int(ri * .14)), -20, 0, 360, 0.0, -1, cv2.LINE_AA)
    return f, (np.clip(m, 0, 1) * 255).astype(np.uint8)

# ---------------------------------------------------------------- mano señalando a partir de 21 puntos (como MediaPipe)
# pose base (unidades = ancho de palma), muñeca en el origen, dedos hacia +x; índice extendido, demás medio cerrados
MANO_SENALA = np.float32([
    [0, 0], [.3, -.32], [.55, -.52], [.78, -.62], [.95, -.64],         # pulgar 1-4 (corto, pegado)
    [1.15, -.25], [1.65, -.28], [2.0, -.3], [2.3, -.32],                 # índice 5-8 extendido
    [1.2, .05], [1.5, .15], [1.5, .38], [1.3, .42],                      # medio 9-12 doblado
    [1.15, .32], [1.42, .42], [1.42, .62], [1.25, .64],                    # anular
    [1.05, .55], [1.3, .64], [1.3, .8], [1.15, .82]])                  # meñique
DEDOS = [[0, 1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16], [17, 18, 19, 20]]

def mano_mascara(W, H, pl, i=0, pts=None):
    """Silueta de mano: polígono de palma + cápsulas por falange + antebrazo, suavizada."""
    P = (MANO_SENALA if pts is None else np.float32(pts)).copy()
    if pl.get("flip"):
        P[:, 1] *= -1
    sc = pl.get("s", .2) * _ref(W, H)
    ang = math.radians(pl.get("rz", 0) + pl.get("osc", 3) * math.sin(i * .25))
    Rm = np.float32([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    P = P @ Rm.T * sc + np.float32([pl.get("x", .5) * W, pl.get("y", .5) * H])
    m = np.zeros((H, W), np.uint8)
    w = int(sc * .3)
    cv2.fillPoly(m, [np.int32(P[[0, 1, 5, 9, 13, 17]])], 255, cv2.LINE_AA)
    for dd in DEDOS:
        for a_, b_ in zip(dd[:-1], dd[1:]):
            ww = int(w * (.85 if dd[0] == 0 else .75))
            cv2.line(m, tuple(np.int32(P[a_])), tuple(np.int32(P[b_])), 255, ww, cv2.LINE_AA)
            cv2.circle(m, tuple(np.int32(P[b_])), ww // 2, 255, -1, cv2.LINE_AA)
    # antebrazo: desde la muñeca hacia atrás
    back = np.float32([math.cos(ang + math.pi), math.sin(ang + math.pi)]) * sc * pl.get("brazo", 3.0)
    cv2.line(m, tuple(np.int32(P[0] + (P[17] - P[0]) * .5)), tuple(np.int32(P[0] + back)), 255, int(sc * .95), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), sc * .04)
    return np.where(m > 127, 255, 0).astype(np.uint8)

# ---------------------------------------------------------------- caminante de espaldas (ciclo de paso), a dos tonos
def caminante(W, H, pl, i, fps=24):
    """Persona de espaldas caminando hacia el fondo: camisa clara, pantalón oscuro. Devuelve (capa BGR, máscara)."""
    p = i / max(pl.get("dur", 84) - 1, 1)
    hgt = (pl.get("s", .37) + (pl.get("s_fin", .33) - pl.get("s", .37)) * p) * _ref(W, H)
    fx = (pl.get("x", .53) + (pl.get("x_fin", .54) - pl.get("x", .53)) * p) * W
    fy = (pl.get("y", .985) + (pl.get("y_fin", .955) - pl.get("y", .985)) * p) * H     # pies
    ph = 2 * math.pi * i / pl.get("periodo", 26)
    u = hgt / 8.0                                        # módulo: 8 cabezas
    lay = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W), np.float32)
    shirt = np.array(pl.get("camisa", (122, 112, 88)), np.float32)
    pants = np.array(pl.get("pantalon", (22, 18, 16)), np.float32)
    hair = np.array(pl.get("pelo", (25, 28, 32)), np.float32)
    def cap(a, b, wdt, col, img=True):
        cv2.line(m, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 1.0, max(1, int(wdt)), cv2.LINE_AA)
        if img:
            cv2.line(lay, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), tuple(float(c) for c in col), max(1, int(wdt)), cv2.LINE_AA)
    hip = (fx, fy - 4.0 * u); sh_y = fy - 6.55 * u
    sway = math.sin(ph * 2) * .05 * u
    # piernas (atrás/adelante en profundidad: se ven como cambio de largo y leve abertura)
    for sgn in (-1, 1):
        sw = math.sin(ph + (0 if sgn < 0 else math.pi))
        hx = hip[0] + sgn * .42 * u
        knee = (hx + sgn * .08 * u, hip[1] + 2.0 * u - abs(sw) * .15 * u)
        foot = (hx + sgn * .12 * u, fy - (.25 * u if sw > .3 else 0) - sw * .1 * u)
        cap((hx, hip[1]), knee, .62 * u, pants); cap(knee, foot, .5 * u, pants)
    # torso (camisa)
    torso = np.int32([(hip[0] - .78 * u + sway, hip[1] + .2 * u), (hip[0] + .78 * u + sway, hip[1] + .2 * u),
                      (hip[0] + .95 * u + sway, sh_y), (hip[0] - .95 * u + sway, sh_y)])
    cv2.fillPoly(m, [torso], 1.0, cv2.LINE_AA); cv2.fillPoly(lay, [torso], tuple(float(c) for c in shirt), cv2.LINE_AA)
    cv2.fillPoly(lay, [np.int32([(hip[0] - .8 * u, hip[1] - .05 * u), (hip[0] + .8 * u, hip[1] - .05 * u),
                                 (hip[0] + .8 * u, hip[1] + .35 * u), (hip[0] - .8 * u, hip[1] + .35 * u)])], tuple(float(c) for c in pants))
    # brazos balanceándose
    for sgn in (-1, 1):
        sw = math.sin(ph + (math.pi if sgn < 0 else 0)) * .35
        s0 = (hip[0] + sgn * .82 * u + sway, sh_y + .25 * u)
        el = (s0[0] + sgn * .05 * u + sw * .3 * u, s0[1] + 1.45 * u)
        wr = (el[0] - sgn * .05 * u + sw * .5 * u, el[1] + 1.3 * u)
        cap(s0, el, .42 * u, shirt); cap(el, wr, .34 * u, shirt * .92)
        cap(wr, (wr[0], wr[1] + .35 * u), .3 * u, np.array([40, 55, 75], np.float32))
    # cuello y cabeza (pelo oscuro, de espaldas)
    cap((fx + sway, sh_y), (fx + sway, sh_y - .45 * u), .45 * u, np.array([45, 60, 80], np.float32))
    cv2.ellipse(m, (int(fx + sway), int(sh_y - .95 * u)), (int(.43 * u), int(.55 * u)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    cv2.ellipse(lay, (int(fx + sway), int(sh_y - .95 * u)), (int(.43 * u), int(.55 * u)), 0, 0, 360, tuple(float(c) for c in hair), -1, cv2.LINE_AA)
    # sombreado: luz desde arriba-izquierda (borde derecho más oscuro)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    lay *= 1 - .35 * np.clip((xx * W - (fx - u)) / (2 * u), 0, 1)
    lay += _ruido(H, W, 3, 4)[..., None] * 4
    return np.clip(lay, 0, 255).astype(np.uint8), (np.clip(m, 0, 1) * 255).astype(np.uint8)

def destello(f, p):
    """Destello radial blanco (bloom) sumado al cuadro."""
    H, W = f.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    Wd, Hd = (W, H) if W >= H else (1.5 * W, W)          # en vertical el destello conserva su forma (óvalo ancho)
    d = np.sqrt(((x - p.get("cx", .5) * W) / Wd) ** 2 + ((y - p.get("cy", .68) * H) / Hd) ** 2)
    g = p.get("k", 1.0) * (np.exp(-(d / p.get("r", .08)) ** 2) * 255 + np.exp(-(d / (p.get("r", .08) * 4)) ** 2) * 90)
    return np.clip(f.astype(np.float32) + g[..., None], 0, 255).astype(np.uint8)

_rf_escena_v1 = rf_escena
def rf_escena(R, s, i, k):
    """v2: fondo 'ojo' generado; sujetos 'proc': 'mano' | 'caminante'; fondo con 'invierte' + 'destello'."""
    W, H = R.W, R.H
    fd = s.get("fondo", {})
    suj = s.get("sujeto") or {}
    if fd.get("tipo") == "ojo" or fd.get("invierte") or suj.get("proc"):
        rel = s.get("relleno", {})
        mask = np.zeros((H, W), np.uint8)
        if fd.get("tipo") == "ojo":
            f, mask = ojo_generado(W, H, fd, i)
        else:
            f = FONDOS[fd["tipo"]](W, H, fd, i) if fd["tipo"] != "blanco" else fondo_blanco(W, H, fd)
        if suj.get("proc") == "caminante":
            pl = dict(suj); pl.setdefault("dur", s["dur"])
            lay, mm = caminante(W, H, pl, i + suj.get("i0", 0))
            a = cv2.GaussianBlur(mm.astype(np.float32) / 255, (0, 0), .8)[..., None]
            f = (f.astype(np.float32) * (1 - a) + lay.astype(np.float32) * a).astype(np.uint8)
            mask = np.maximum(mask, mm)
        elif suj.get("proc") == "mano":
            for c in suj.get("copias", [{}]):
                mask = np.maximum(mask, mano_mascara(W, H, c, i))
        if fd.get("invierte"):
            f = 255 - f
        if fd.get("destello"):
            f = destello(f, fd["destello"])
        on, nombre = estado(rel, i)
        if on and mask.any():
            f = pinta(f, mask, nombre, rel, i)
        return f
    return _rf_escena_v1(R, s, i, k)

SHOTS["rf_escena"] = rf_escena


# ---------------------------------------------------------------- toma filmada con el sujeto recortado (rf_toma)
def _afina(m, img, r=8, eps=1e-3):
    """Pega el borde de la máscara al borde real de la imagen (filtro guiado a 1/2 de tamaño): pelo y dedos sin escalones."""
    h, w = m.shape[:2]; hw = (max(w // 2, 2), max(h // 2, 2))
    I = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), hw, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    P = cv2.resize(m, hw, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    b = lambda a: cv2.boxFilter(a, -1, (2 * r + 1, 2 * r + 1))
    mi, mp = b(I), b(P); a = (b(I * P) - mi * mp) / (b(I * I) - mi * mi + eps); q = b(a) * I + b(mp - a * mi)
    q = np.clip((cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR) - .3) / .4, 0, 1)
    return (q * 255).astype(np.uint8)

def rf_toma(R, s, i, k):
    """Toma filmada cuyo sujeto se rellena. La máscara se calcula en la toma original y viaja con el encuadre.
      src, in, speed · mascara {…, "afina": true} · relleno {…}
      encuadre {"foco":[x,y] punto de la toma, "en":[x,y] dónde cae en el cuadro, "zoom":[a,b] 1 = llena el cuadro}
      color (look propio de la toma; no tiñe el relleno) · gana [a,b] · fondo "#hex" o {"tipo": "estrellas"…} (solo queda el sujeto)
      sujeto "#hex" (silueta de ese color) · sombra {"x","y","r","k"} (viñeta con centro libre) · invierte · destello"""
    W, H, dur = R.W, R.H, s["dur"]; p = PE.EASE[s.get("curva", "linear")](i / max(dur - 1, 1))
    src = R.source(s["src"]); t = s.get("in", 0) + i / R.fps * s.get("speed", 1.0); raw = src.frame(t)
    h, w = raw.shape[:2]; e = s.get("encuadre", {})
    if s.get("espejo"):
        raw = cv2.flip(raw, 1)
    ms = dict(s.get("mascara", {"modo": "persona"})); af = ms.pop("afina", False)
    m0 = mascara_cacheada(R, ms, f"toma|{s['src']}|{t:.4f}|{w}x{h}|{bool(s.get('espejo'))}", lambda: raw, i)
    if af:
        m0 = _afina(m0, raw)
    z = _kf(e.get("zoom", [1, 1]), p) * max(W / w, H / h); fx, fy = e.get("foco", [.5, .5]); ex, ey = e.get("en", [.5, .5])
    if e.get("foco_fin"):
        fx += (e["foco_fin"][0] - fx) * p; fy += (e["foco_fin"][1] - fy) * p
    tx, ty = ex * W - fx * w * z, ey * H - fy * h * z
    if not s.get("fondo"):                             # con la toma completa el encuadre nunca enseña su orilla
        tx, ty = min(0, max(W - w * z, tx)), min(0, max(H - h * z, ty))
    elif not e.get("suelta"):                          # recortado sobre otro fondo: brazos y busto siempre salen por abajo del cuadro
        ty = max(ty, H - h * z)
    M = np.float32([[z, 0, tx], [0, z, ty]]); fl = cv2.INTER_AREA if z < .6 else cv2.INTER_CUBIC
    f = cv2.warpAffine(raw, M, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE)
    mask = cv2.warpAffine(m0, M, (W, H), flags=cv2.INTER_LINEAR)
    if s.get("gana"):
        f = cv2.convertScaleAbs(f, alpha=s["gana"][0], beta=s["gana"][1])
    if s.get("color"):
        f = PE.grade(f, s["color"])
    if s.get("sombra"):
        q = s["sombra"]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = _ref(W, H)
        d = np.sqrt(((x - q["x"] * W) / u) ** 2 + ((y - q["y"] * H) / u) ** 2) / q.get("r", .6)
        f = (f * (1 - q.get("k", .9) * np.clip(d - .35, 0, 1)[..., None] ** 1.2)).astype(np.uint8)
    if s.get("fondo") or s.get("sujeto"):
        a = cv2.GaussianBlur(mask, (0, 0), 1.0)[..., None].astype(np.float32) / 255
        S = np.float32(PE.hex2bgr(s["sujeto"])) if s.get("sujeto") else f.astype(np.float32)
        B = f.astype(np.float32)
        if s.get("fondo"):
            B = FONDOS[s["fondo"]["tipo"]](W, H, s["fondo"], i).astype(np.float32) if isinstance(s["fondo"], dict) else np.float32(PE.hex2bgr(s["fondo"]))
        f = np.clip(B * (1 - a) + S * a, 0, 255).astype(np.uint8)
    on, nombre = estado(s.get("relleno", {"secuencia": ["-"]}), i)
    if on:
        f = pinta(f, mask, nombre, s["relleno"], i)
    if s.get("invierte"):
        f = 255 - f
    return destello(f, s["destello"]) if s.get("destello") else f

SHOTS["rf_toma"] = rf_toma
