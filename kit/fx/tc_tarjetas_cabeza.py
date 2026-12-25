"""tc_ — ráfaga de match cuts por cara + ráfaga de tarjetas que se acomodan (reel DfTSYM_NBV7).

Registros:
  SHOTS  tc_rafaga_caras   imágenes a pantalla con la cara alineada al mismo punto (MediaPipe), 2 cuadros c/u,
                           fondo = la composición anterior con desenfoque de giro + zoom, cuadros fantasma 50/50, grano.
  GFX    tc_tarjetas       tarjetas que aparecen en seco una tras otra, en posiciones medidas o repartidas solas
                           (algoritmo que llena una zona sin tapar la cara), con orden de capas.
  GFX    tc_palabras       texto serif (Instrument Serif) que se arma palabra por palabra en posiciones FIJAS
                           ("columnas" a ambos lados de la cara o "parrafo" con espacio ancho entre palabras).
  SHOTS  tc_muro           fondo carmesí de terciopelo gastado para láminas y carteles
  POST   tc_piso           la toma se hunde en sombra hacia un lado: deja sitio para tarjetas y texto
  GFX    tc_subtitulo      subtítulo pequeño sans negro de 1–2 líneas junto a la cabeza, cambia por frase.

Números medidos en references/DfTSYM_NBV7/analisis.md. Todo uint8 + OpenCV.
"""
import os, json, math, random
import numpy as np, cv2
PE = globals().get("PE")

_HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(_HERE), "fonts")
SERIF = os.path.join(FONTS, "InstrumentSerif-Regular.ttf")
SERIF_IT = os.path.join(FONTS, "InstrumentSerif-Italic.ttf")
MODELS = os.environ.get("PROEDIT_MODELS") or next((d for d in (os.path.join(os.path.dirname(os.path.dirname(_HERE)), "models"),
                                                      "/home/claude/tools/models") if os.path.isdir(d)), os.path.join(os.path.dirname(os.path.dirname(_HERE)), "models"))
FACE_URL = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task"

# ----------------------------------------------------------------------------- formato
def _caja916(W, H):
    """(Wr, Hr): caja 9:16 de referencia para los TAMAÑOS (cara, ventana, tarjetas, letra, interlínea). El estilo se
    midió en 9:16 y ahí es el cuadro mismo; en 16:9 o 1:1 es una caja 9:16 de alto 1.44 × lado corto, para que la
    tarjeta de la cara quepa entera y todo conserve su proporción. Las POSICIONES siguen siendo fracción del cuadro."""
    if W / float(H) <= 0.6:
        return W, H
    Hr = 1.44 * min(W, H)
    return Hr * 9 / 16, Hr

# ----------------------------------------------------------------------------- utilidades
def _path(R, src):
    src = PE.media(src) if PE else src
    return src if os.path.isabs(src) else os.path.join(R.base, src)

_IMG = {}
def _img(R, src, maxside=2000):
    """src: ruta de una imagen, o {"src": "clip.mp4", "t": 1.2} para usar un cuadro de un video."""
    if isinstance(src, dict):
        key = (_path(R, src["src"]), float(src.get("t", 0)))
        if key not in _IMG:
            _IMG[key] = R.source(src["src"]).frame(key[1]).copy()
        return _IMG[key]
    p = _path(R, src)
    if p not in _IMG:
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(f"tc: no pude abrir {p}")
        m = max(im.shape[:2])
        if m > maxside:
            im = cv2.resize(im, None, fx=maxside / m, fy=maxside / m, interpolation=cv2.INTER_AREA)
        _IMG[p] = im
    return _IMG[p]

def _frame_de(R, src, t=0.0):
    """Imagen o cuadro de video (segundos) de cualquier fuente."""
    ext = os.path.splitext(src)[1].lower()
    if ext in (".mp4", ".mov", ".webm", ".mkv", ".avi"):
        return R.source(src).frame(t)
    return _img(R, src)

def _cover(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    """Recorta im al aspecto w:h (cubriendo), centrado en (cx, cy) de la fuente, con zoom >= 1, y escala a w x h."""
    ih, iw = im.shape[:2]
    a = w / h
    cw, ch = (iw, iw / a) if iw / ih < a else (ih * a, ih)
    cw, ch = cw / zoom, ch / zoom
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    crop = im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (max(w, 1), max(h, 1)), interpolation=cv2.INTER_AREA if crop.shape[1] > w else cv2.INTER_CUBIC)

def _look(im, lk):
    if not lk or lk == "none":
        return im
    if lk == "bw":
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        return cv2.merge([g, g, g])
    return PE.grade(im, lk)

def _giro_zoom_blur(img, deg, zoom, cx, cy, n=7, scale=0.5):
    """Desenfoque de giro + zoom alrededor de (cx, cy) (fracción), calculado a media resolución."""
    H, W = img.shape[:2]
    sm = cv2.resize(img, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
    h, w = sm.shape[:2]
    acc = np.zeros(sm.shape, np.float32)
    for j in range(n):
        t = j / (n - 1) - 0.5
        M = cv2.getRotationMatrix2D((cx * w, cy * h), deg * t, 1 + zoom * (t + 0.5))
        cv2.accumulate(cv2.warpAffine(sm, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), acc)
    out = cv2.convertScaleAbs(acc, alpha=1.0 / n)
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR)

def _grano(f, amt, seed):
    if amt <= 0:
        return f
    H, W = f.shape[:2]
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 255 * amt, (H // 2, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return np.clip(f.astype(np.int16) + n.astype(np.int16)[..., None], 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- caras (MediaPipe face_landmarker)
_FL = {}
def _detector():
    if "f" not in _FL:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        p = os.path.join(MODELS, "face_landmarker.task")
        if not os.path.exists(p):
            import urllib.request
            os.makedirs(MODELS, exist_ok=True)
            print("tc: bajando face_landmarker.task (Google, Apache-2.0)")
            urllib.request.urlretrieve(FACE_URL, p)
        opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=p), num_faces=1,
                                           min_face_detection_confidence=0.3)
        _FL["f"] = (mp, vision.FaceLandmarker.create_from_options(opt))
    return _FL["f"]

_CARAS = {}
def cara(R, src):
    """{ojos:[x,y] px, alto: px (frente 10 -> barbilla 152), giro: grados} o None. Se guarda en _cache_caras.json."""
    t = "@%g" % float(src.get("t", 0)) if isinstance(src, dict) else ""
    ruta = _path(R, src["src"] if t else src)
    p = ruta + t
    if p in _CARAS:
        return _CARAS[p]
    cache_f = os.path.join(R.base, "_cache_caras.json")
    disk = {}
    if os.path.exists(cache_f):
        try: disk = json.load(open(cache_f))
        except Exception: disk = {}
    key = os.path.relpath(ruta, R.base) + t
    if key in disk:
        _CARAS[p] = disk[key]; return disk[key]
    im = _img(R, src)
    mp, fl = _detector()
    res = None
    for up in (1.0, 2.0):                       # caras pequeñas: segundo intento ampliando 2x
        x = im if up == 1 else cv2.resize(im, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
        r = fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB))))
        if r.face_landmarks:
            h, w = x.shape[:2]
            P = np.array([[q.x * w, q.y * h] for q in r.face_landmarks[0]]) / up
            le, re_ = P[[33, 133]].mean(0), P[[362, 263]].mean(0)
            res = {"ojos": ((le + re_) / 2).round(2).tolist(), "alto": float(np.linalg.norm(P[152] - P[10])),
                   "giro": float(math.degrees(math.atan2(re_[1] - le[1], re_[0] - le[0])))}
            break
    if res is None:
        print("tc: sin cara en", key, "-> la centro sin alinear")
    _CARAS[p] = res
    disk[key] = res
    try: json.dump(disk, open(cache_f, "w"), indent=1)
    except Exception: pass
    return res

def alinea(R, src, W, H, ojos=(0.49, 0.288), alto_cara=0.155, enderezar=0.0, nitidez=0.0):
    """Coloca la imagen con una transformación de semejanza: punto medio de los ojos -> ojos (fracción del cuadro),
    alto de la cara (frente->barbilla) -> alto_cara * H. Devuelve (BGR, máscara 0..255)."""
    im = _img(R, src)
    if nitidez > 0:
        im = cv2.addWeighted(im, 1 + nitidez, cv2.GaussianBlur(im, (0, 0), 2.0), -nitidez, 0)
    c = cara(R, src)
    ih, iw = im.shape[:2]
    if isinstance(src, dict) and src.get("tapa"):        # "tapa": [u, v, ru, rv] desenfoca una marca que venía en la toma
        u, v, ru, rv = src["tapa"]
        mt = np.zeros((ih, iw), np.uint8)
        cv2.ellipse(mt, (int(u * iw), int(v * ih)), (int(ru * iw), int(rv * ih)), 0, 0, 360, 255, -1)
        mt = cv2.GaussianBlur(mt, (0, 0), ih * .02).astype(np.float32)[..., None] / 255
        im = (im * (1 - mt) + cv2.GaussianBlur(im, (0, 0), ih * .035) * mt).astype(np.uint8)
    if c:
        s = alto_cara * _caja916(W, H)[1] / max(c["alto"], 1)
        ang = c["giro"] * enderezar
        M = cv2.getRotationMatrix2D(tuple(c["ojos"]), ang, s)
        M[0, 2] += ojos[0] * W - c["ojos"][0]; M[1, 2] += ojos[1] * H - c["ojos"][1]
    else:
        s = max(W / iw, H / ih)
        M = np.float32([[s, 0, (W - iw * s) / 2], [0, s, (H - ih * s) / 2]])
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.warpAffine(np.full((ih, iw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return out, m

# ----------------------------------------------------------------------------- SHOTS: ráfaga de match cuts por cara
_COMP = {}
def tc_rafaga_caras(R, s, i, k):
    """Plano: {"scene":"tc_rafaga_caras", "dur":38, "imgs":[...], "durs":[3,2,...] (o "cada":2),
       "ojos":[0.49,0.288], "alto_cara":0.155, "enderezar":0, "fantasma":[2,7,12,...] (cuadros locales),
       "fondo":{"giro":14,"zoom":0.10}, "fondo_inicial":{"src":"cabeza.mp4","in":1.2}, "grano":0.05, "nitidez":0.6,
       "borde_suave":0.004, "look_img": null, "looks":[null,"bw",...] (look por imagen; cada imagen {"src","t","tapa":[u,v,ru,rv]} puede desenfocar una marca), "ventana":{"ancho":0.82,"arriba":0.16,"abajo":0.48}}"""
    W, H = R.W, R.H
    imgs = s["imgs"]
    durs = s.get("durs") or [s.get("cada", 2)] * len(imgs)
    starts = np.cumsum([0] + list(durs))
    j = int(np.searchsorted(starts, i, side="right") - 1)
    j = min(max(j, 0), len(imgs) - 1)
    ojos, ac = s.get("ojos", [0.49, 0.288]), s.get("alto_cara", 0.155)
    fb = s.get("fondo", {"giro": 14, "zoom": 0.10})
    key0 = (id(s), W, H)

    def comp(n, full=False):
        """Composición de la imagen n. full=True: la imagen completa (sin ventana) sobre el fondo; es lo que se
        desenfoca como fondo de la siguiente (en el reel el fondo es la imagen anterior entera, girada y ampliada)."""
        kk = key0 + (n,)
        if kk in _COMP:
            return _COMP[kk][1 if full else 0]
        if n < 0:
            fi = s.get("fondo_inicial")
            if fi:
                base = _cover(_frame_de(R, fi["src"], fi.get("in", 0.0)), W, H)
            else:
                base = np.zeros((H, W, 3), np.uint8)
            c = _giro_zoom_blur(base, fb.get("giro", 14), fb.get("zoom", 0.10), ojos[0], ojos[1])
            _COMP[kk] = (c, c)
            return c
        lay, m = alinea(R, imgs[n], W, H, ojos, ac, s.get("enderezar", 0.0), s.get("nitidez", 0.6))
        looks = s.get("looks") or []
        lay = _look(lay, looks[n] if n < len(looks) and looks[n] else s.get("look_img"))
        prev = comp(n - 1, True)
        bg = _giro_zoom_blur(prev, fb.get("giro", 14), fb.get("zoom", 0.10), ojos[0], ojos[1])
        Wr, Hr = _caja916(W, H)
        bs = s.get("borde_suave", 0.004) * Hr
        def mezcla(mm):
            if bs > 0.5:
                mm = cv2.GaussianBlur(mm, (0, 0), bs)
            a = mm.astype(np.float32)[..., None] / 255
            return (lay.astype(np.float32) * a + bg.astype(np.float32) * (1 - a)).astype(np.uint8)
        cfull = mezcla(m)
        v = s.get("ventana")                    # la imagen queda como tarjeta alrededor de la cara (medido: ancho .72-1.0,
        if v:                                   # de .10-.14 a .72-.85 del alto); varía ±10 % por imagen
            rv = random.Random(n * 7 + 3)
            aw = v.get("ancho", 0.82) * rv.uniform(0.9, 1.12); up = v.get("arriba", 0.16) * rv.uniform(0.85, 1.1)
            dn = v.get("abajo", 0.48) * rv.uniform(0.88, 1.12)
            box = np.zeros_like(m)
            x0_, x1_ = int(ojos[0] * W - aw / 2 * Wr), int(ojos[0] * W + aw / 2 * Wr)
            y0_, y1_ = int(ojos[1] * H - up * Hr), int(ojos[1] * H + dn * Hr)
            box[max(y0_, 0):max(y1_, 0), max(x0_, 0):max(x1_, 0)] = 255
            c = mezcla(cv2.min(m, box))
        else:
            c = cfull
        _COMP[kk] = (c, cfull)
        if len(_COMP) > 40:                     # memoria acotada
            for kq in list(_COMP)[:10]:
                _COMP.pop(kq, None)
        return cfull if full else c

    f = comp(j)
    if i in s.get("fantasma", []):              # cuadro fantasma: 50/50 con la imagen vecina (siguiente si va en la 2a mitad)
        off = i - starts[j]
        jj = j + 1 if (off >= durs[j] / 2 and j + 1 < len(imgs)) or j == 0 else j - 1
        nx = comp(jj)
        z = s.get("fantasma_zoom", 1.04)
        M = cv2.getRotationMatrix2D((ojos[0] * W, ojos[1] * H), 0, z)
        nx = cv2.warpAffine(nx, M, (W, H), borderMode=cv2.BORDER_REFLECT_101)
        f = cv2.addWeighted(f, 0.5, nx, 0.5, 0)
    f = _grano(f, s.get("grano", 0.05), (k * 1000 + i) & 0xffff)
    return f

# ----------------------------------------------------------------------------- reparto automático de tarjetas
def reparte(n, zona=(0.0, 0.5, 1.0, 1.0), evitar=None, tam=((0.26, 0.19), (0.36, 0.27)), semilla=7, fases=2,
            margen=0.02, intentos=160):
    """Devuelve n rectángulos [x, y, w, h] (fracción) que llenan `zona` poco a poco: cada tarjeta nueva va donde
    tapa más superficie AÚN VACÍA (o la más vieja), sin entrar en `evitar` (caja de la cara). `tam` = tamaño de la
    fase 1 y de la última fase: las tarjetas crecen por fases como en el reel (8 chicas, luego 8 grandes)."""
    rnd = random.Random(semilla)
    zx0, zy0, zx1, zy1 = zona
    G = 48
    edad = np.full((G, G), -1, np.int32)       # -1 = vacío; si no, índice de la tarjeta que lo cubre
    xs = np.linspace(zx0, zx1, G, endpoint=False) + (zx1 - zx0) / G / 2
    ys = np.linspace(zy0, zy1, G, endpoint=False) + (zy1 - zy0) / G / 2
    out = []
    for t in range(n):
        fase = min(int(t * fases / max(n, 1)), fases - 1)
        q = fase / max(fases - 1, 1)
        bw = tam[0][0] + (tam[1][0] - tam[0][0]) * q
        bh = tam[0][1] + (tam[1][1] - tam[0][1]) * q
        best, bsc = None, -1e9
        for _ in range(intentos):
            w = bw * rnd.uniform(0.88, 1.15); h = bh * rnd.uniform(0.85, 1.15)
            x = rnd.uniform(zx0 - margen, zx1 - w + margen); y = rnd.uniform(zy0, zy1 - h + margen)
            if evitar:
                ex0, ey0, ex1, ey1 = evitar
                ix = max(0, min(x + w, ex1) - max(x, ex0)); iy = max(0, min(y + h, ey1) - max(y, ey0))
                if ix * iy > 0.002:
                    continue
            cx = (xs >= x) & (xs < x + w); cy = (ys >= y) & (ys < y + h)
            cell = edad[np.ix_(cy, cx)]
            if cell.size == 0:
                continue
            vacio = (cell < 0).mean()
            viejo = ((t - cell[cell >= 0]) / max(t, 1)).mean() if (cell >= 0).any() else 0
            dist = min([abs(x - o[0]) + abs(y - o[1]) for o in out[-2:]] or [1])  # que no caiga junto a la anterior
            sc = 2.0 * vacio + 0.6 * viejo + 0.4 * min(dist, 0.4)
            if sc > bsc:
                bsc, best = sc, (x, y, w, h)
        if best is None:
            best = (rnd.uniform(zx0, zx1 - bw), rnd.uniform(zy0, zy1 - bh), bw, bh)
        x, y, w, h = best
        cx = (xs >= x) & (xs < x + w); cy = (ys >= y) & (ys < y + h)
        edad[np.ix_(cy, cx)] = t
        out.append([round(x, 3), round(y, 3), round(w, 3), round(h, 3)])
    return out

# ----------------------------------------------------------------------------- GFX: ráfaga de tarjetas
_CARD = {}
def _card_img(R, c, w, h, lf=0):
    rc = c.get("recorte", [0.5, 0.5, 1.0])
    if c.get("vivo"):                           # la tarjeta es una toma en movimiento: sigue corriendo mientras está en pantalla
        q = lf - (0 if c.get("sincro") else c["f"])
        im = _frame_de(R, c["src"], c.get("in", 0.0) + q / R.fps * c.get("vel", 1.0))
        z = (rc[2] if len(rc) > 2 else 1.0) * (1 + c.get("empuje", 0) * q / R.fps)
        im = _look(_cover(im, w, h, rc[0], rc[1], z), c.get("look"))
        return cv2.convertScaleAbs(im, alpha=c["luz"]) if c.get("luz") else im
    key = (c["src"], w, h, tuple(rc), c.get("look"), c.get("in", 0))
    if key not in _CARD:
        im = _frame_de(R, c["src"], c.get("in", 0.0))
        _CARD[key] = _look(_cover(im, w, h, rc[0], rc[1], rc[2] if len(rc) > 2 else 1.0), c.get("look"))
        if len(_CARD) > 200:
            for kq in list(_CARD)[:50]:
                _CARD.pop(kq, None)
    return _CARD[key]

def _lista_tarjetas(g):
    """Expande g["tarjetas"] (manual) o g["auto"] (reparto automático) a una lista con f, x, y, w, h, z."""
    if "_lista" in g:
        return g["_lista"]
    out = []
    if g.get("auto"):
        a = g["auto"]
        srcs = a["srcs"]
        n = a.get("n", len(srcs))
        rects = reparte(n, tuple(a.get("zona", (0, 0.5, 1, 1))), a.get("evitar"), a.get("tam", ((0.26, 0.19), (0.36, 0.27))),
                        a.get("semilla", 7), a.get("fases", 2))
        cada, f0 = a.get("cada", 2), a.get("inicio", 0)
        for t, r in enumerate(rects):
            out.append({"src": srcs[t % len(srcs)], "f": f0 + t * cada, "x": r[0], "y": r[1], "w": r[2], "h": r[3],
                        "z": t, "look": (a.get("looks") or [None] * n)[t] if t < len(a.get("looks") or []) else a.get("look")})
    for t, c in enumerate(g.get("tarjetas", [])):
        c = dict(c); c.setdefault("z", 1000 + t); c["_manual"] = True; out.append(c)
    g["_lista"] = out
    return out

def tc_tarjetas(frame, g, lf, W, H, seed, R):
    """{"type":"tc_tarjetas", "tarjetas":[{"src","f","x","y","w","h","z","recorte":[cx,cy,zoom],"look","hasta",
        "vivo":true,"in":s,"vel","empuje","luz","sincro"}],   (vivo: la tarjeta es un clip corriendo; sincro: varias tarjetas del
        mismo clip corren al mismo tiempo; empuje: acercamiento por segundo; luz: ganancia)
        "auto":{"srcs":[...],"n":16,"cada":2,"zona":[0,0.5,1,1],"evitar":[x0,y0,x1,y1],"tam":[[.26,.19],[.36,.27]]},
        "borde":0, "borde_color":"#ffffff", "sombra":0, "entrada":"seco"|"escala", "entrada_cuadros":2}"""
    vis = [c for c in _lista_tarjetas(g) if c["f"] <= lf < c.get("hasta", 10 ** 9)]
    vis.sort(key=lambda c: c["z"])
    bd = int(g.get("borde", 0) * H); sh = g.get("sombra", 0)
    Wr, Hr = _caja916(W, H)
    # Fuera del 9:16, las tarjetas MANUALES (medidas en 9:16) conservan su proporción: el centro sigue en su fracción
    # del cuadro y el tamaño se mide sobre la caja 9:16 de referencia × "escala". Con "base": "cuadro" (o las de
    # "auto", que ya se reparten sobre el cuadro real) x, y, w, h son fracción del cuadro tal cual.
    remap = (Wr, Hr) != (W, H) and g.get("base", "9:16") != "cuadro"
    esc = g.get("escala", 1.0)
    for c in vis:
        x0, y0 = int(round(c["x"] * W)), int(round(c["y"] * H))
        w, h = int(round(c["w"] * W)), int(round(c["h"] * H))
        if remap and c.get("_manual"):
            w2, h2 = int(round(c["w"] * Wr * esc)), int(round(c["h"] * Hr * esc))
            x0, y0, w, h = int(round(x0 + w / 2 - w2 / 2)), int(round(y0 + h / 2 - h2 / 2)), w2, h2
        if g.get("entrada") == "escala":       # opcional: crece 0.85 -> 1 en N cuadros (el reel usa corte seco)
            n = g.get("entrada_cuadros", 2); q = min((lf - c["f"] + 1) / n, 1.0)
            sc = 0.85 + 0.15 * PE.EASE["out"](q)
            x0 += int(w * (1 - sc) / 2); y0 += int(h * (1 - sc) / 2); w = int(w * sc); h = int(h * sc)
        if w < 4 or h < 4:
            continue
        im = _card_img(R, c, w, h, lf)
        if bd:
            im = cv2.copyMakeBorder(im[bd:-bd, bd:-bd], bd, bd, bd, bd, cv2.BORDER_CONSTANT, value=PE.hex2bgr(g.get("borde_color", "#ffffff")))
        if sh > 0:
            o = int(sh * H)
            xa, ya, xb, yb = max(x0 + o, 0), max(y0 + o, 0), min(x0 + w + o, W), min(y0 + h + o, H)
            if xb > xa and yb > ya:
                frame[ya:yb, xa:xb] = (frame[ya:yb, xa:xb] * 0.45).astype(np.uint8)
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
        if xb <= xa or yb <= ya:
            continue
        frame[ya:yb, xa:xb] = im[ya - y0:yb - y0, xa - x0:xb - x0]

# ----------------------------------------------------------------------------- GFX: palabras serif en posiciones fijas
def _serif(g):
    """Instrument Serif por defecto; "fuente" acepta un nombre de kit/fonts ("Montserrat-ExtraBold.ttf") o una ruta."""
    if g.get("cursiva"):
        return SERIF_IT
    f = g.get("fuente", SERIF)
    return f if os.path.isabs(f) or not os.path.exists(os.path.join(FONTS, f)) else os.path.join(FONTS, f)

def tc_palabras(frame, g, lf, W, H, seed, R):
    """Modo "columnas" (gancho): {"type":"tc_palabras","modo":"columnas","palabras":[{"w":"Hay","f":0,"col":0,"lin":0},...],
         "x_izq":0.124,"x_der":0.870,"y0":0.480,"paso":0.0585,"size":0.064,"color":"#ffffff"}
       col 0 = columna izquierda alineada a la izquierda en x_izq; col 1 = derecha alineada a la derecha en x_der.
       y0 = línea base de la primera línea (fracción del alto). Las palabras entran en seco y no se mueven.
       Modo "parrafo": {"modo":"parrafo","lineas":[["Porque",0],["desear",5]] por línea..., "x":0.12,"y0":0.648,
         "paso":0.034,"size":0.030,"espacio":0.45}  (espacio entre palabras en em).
       Modo "cartel": {"modo":"cartel","palabras":[["CIEN",0,14],["INTENTOS",14,30]],"x":0.5,"y0":0.62,"ancho":0.6,"alto_max":0.2}"""
    Hr = _caja916(W, H)[1]                      # letra e interlínea sobre la caja 9:16; posiciones sobre el cuadro
    px = int(g.get("size", 0.064) * Hr)
    col = g.get("color", "#ffffff")
    fnt = _serif(g)
    tr = g.get("tracking", -0.01)
    asc = PE.font(fnt, px).getmetrics()[0]
    def put(word, x, ybase, anchor):
        rg = PE.text_rgba(word, px, fnt, col, tr, g.get("sombra", 0))
        pad = (rg.shape[0] - (asc + PE.font(fnt, px).getmetrics()[1])) // 2
        top = ybase - asc - pad
        xl = x - pad if anchor == "l" else x - rg.shape[1] + pad
        PE.blit(frame, rg, xl, top + rg.shape[0] / 2, g.get("opacity", 1.0), anchor="l")
    if g.get("modo", "columnas") == "columnas":
        for p in g["palabras"]:
            if p["f"] <= lf < p.get("hasta", 10 ** 9):
                yb = g.get("y0", 0.480) * H + p.get("lin", 0) * g.get("paso", 0.0585) * Hr
                if p.get("col", 0) == 0:
                    put(p["w"], g.get("x_izq", 0.124) * W, yb, "l")
                else:
                    put(p["w"], g.get("x_der", 0.870) * W, yb, "r")
    elif g["modo"] == "cartel":                 # una palabra gigante que llena un ancho fijo y se releva en seco
        for w_, f0, f1 in g["palabras"]:
            if not f0 <= lf < f1:
                continue
            ancho = g.get("ancho", 0.5) * _caja916(W, H)[0]
            pw = int(min(100.0 * ancho / max(PE.font(fnt, 100).getlength(w_), 1), g.get("alto_max", 0.2) * Hr / 0.7))
            rg = PE.text_rgba(w_, pw, fnt, col, g.get("tracking", -0.02), g.get("sombra", 0))
            a_, d_ = PE.font(fnt, pw).getmetrics()
            pad = (rg.shape[0] - a_ - d_) // 2
            PE.blit(frame, rg, g.get("x", 0.5) * W, g.get("y0", 0.6) * H - a_ - pad + rg.shape[0] / 2, g.get("opacity", 1.0))
    else:
        sp = g.get("espacio", 0.45) * px
        f_ = PE.font(fnt, px)
        for li, linea in enumerate(g["lineas"]):
            x = g.get("x", 0.12) * W
            yb = g.get("y0", 0.648) * H + li * g.get("paso", 0.034) * Hr
            for w_, f0 in linea:
                if f0 <= lf:
                    put(w_, x, yb, "l")
                x += f_.getlength(w_) + sp

# ----------------------------------------------------------------------------- GFX: subtítulo pequeño junto a la cabeza
def tc_subtitulo(frame, g, lf, W, H, seed, R):
    """{"type":"tc_subtitulo","frases":[{"t":"línea 1\\nlínea 2","f":0,"hasta":35}], "x":0.26, "y0":0.418,
        "paso":0.0234, "size":0.023, "peso":"Inter-Medium", "color":"#0b0b0b"}  x = centro; y0 = base de la línea 1."""
    Hr = _caja916(W, H)[1]
    px = int(g.get("size", 0.023) * Hr)
    wt = g.get("peso", "Inter-Medium")
    asc, desc = PE.font(wt, px).getmetrics()
    for fr in g["frases"]:
        if fr["f"] <= lf < fr.get("hasta", 10 ** 9):
            for li, t in enumerate(fr["t"].split("\n")):
                rg = PE.text_rgba(t, px, wt, g.get("color", "#0b0b0b"), g.get("tracking", -0.02), 0)
                pad = (rg.shape[0] - asc - desc) // 2
                yb = g.get("y0", 0.418) * H + li * g.get("paso", 0.0234) * Hr
                PE.blit(frame, rg, g.get("x", 0.26) * W, yb - asc - pad + rg.shape[0] / 2, 1.0)

# ----------------------------------------------------------------------------- fondo de muro y piso de sombra
_MURO = {}
def tc_muro(R, s, i, k):
    """Fondo de un solo color con cuerpo, como terciopelo gastado: oscuro parejo, parches raídos más claros, vetas verticales y
    pelusa fina solo donde está gastado. Se acerca apenas para no quedarse quieto.
    {"scene":"tc_muro","dur":80,"color":"#a02a36","orilla":"#430409"}  color = lo gastado · orilla = lo profundo"""
    W, H = R.W, R.H
    key = (W, H, s.get("color", "#a02a36"), s.get("orilla", "#430409"))
    if key not in _MURO:
        rng = np.random.default_rng(PE.hash_estable("muro") & 0xffff)
        u = min(W, H)
        def capa(px, py=None, inter=cv2.INTER_CUBIC):
            py = py or px
            n = rng.normal(0, 1, (max(int(H / py), 2) + 2, max(int(W / px), 2) + 2)).astype(np.float32)
            return cv2.resize(n, (W, H), interpolation=inter)
        parche = sum(capa(u * q, u * q * .85) * a_ for q, a_ in ((.38, .66), (.17, .44), (.07, .28), (.034, .22), (.016, .22), (.008, .22)))
        parche += capa(u * .007, u * .06) * .12
        t = np.clip(.34 + .235 * parche, 0.02, 1.1) ** 1.35
        pelusa = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .85) * 2.9      # hilo de 2 px
        t = np.clip(t + pelusa * (.075 + .20 * t), 0, 1.35)[..., None]
        a, b = np.float32(PE.hex2bgr(key[3])), np.float32(PE.hex2bgr(key[2]))
        _MURO[key] = np.clip(a + (b - a) * t, 0, 255).astype(np.uint8)
    z = 1.02 + .02 * i / max(s["dur"], 1)
    return cv2.warpAffine(_MURO[key], np.float32([[z, 0, W * (1 - z) / 2], [0, z, H * (1 - z) / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT_101)

_PISO = {}
def tc_piso(frame, p, i, s, R):
    """La toma se hunde en sombra hacia abajo (o hacia un lado): sirve para bajar el encuadre y dejar sitio a tarjetas y texto.
    y0 -> y1: dónde empieza y dónde termina (fracción; con "arriba" o "izq" y1 es menor que y0) · color de la sombra · lado "abajo" | "arriba" | "izq" | "der"."""
    H, W = frame.shape[:2]
    lado, y0, y1 = p.get("lado", "abajo"), p.get("y0", .6), p.get("y1", .8)
    key = (W, H, lado, y0, y1)
    if key not in _PISO:
        n = H if lado in ("abajo", "arriba") else W
        u = np.linspace(0, 1, n, dtype=np.float32)
        t = np.clip((u - y0) / (y1 - y0), 0, 1)
        m = 1 - t * t * (3 - 2 * t)
        m = (np.repeat(m[:, None], W, 1) if n == H and lado in ("abajo", "arriba") else np.repeat(m[None, :], H, 0)) * 255
        _PISO[key] = cv2.merge([m.astype(np.uint8)] * 3)
    m = _PISO[key]
    c = np.array(PE.hex2bgr(p.get("color", "#0a0505")), np.float32)
    out = cv2.multiply(frame, m, scale=1 / 255)
    return cv2.add(out, cv2.multiply(cv2.bitwise_not(m), np.array([c[0], c[1], c[2], 0], np.float64), scale=1 / 255))

SHOTS = {"tc_rafaga_caras": tc_rafaga_caras, "tc_muro": tc_muro}
GFX = {"tc_tarjetas": tc_tarjetas, "tc_palabras": tc_palabras, "tc_subtitulo": tc_subtitulo}
TRANS = {}
POST = {"tc_piso": tc_piso}
