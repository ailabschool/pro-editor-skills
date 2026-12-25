"""tb_ · Texto DETRÁS del sujeto («character edit» cinematográfico, ref. DfFjNVpIR1A).

Frase enorme (serif didona muy condensada o sans negrita extendida) que ocupa casi todo el ancho del tercio
superior y queda detrás de la persona: la cabeza y los hombros la tapan. Entra con parpadeo (fantasma
desenfocado → blanco → color → blanco → color fijo) y debajo aparece un subtítulo pequeño (caligráfico o sans).

Registros
  SHOTS  tb_plano    plano completo: material + etalonaje oscuro + frases detrás + marca de agua
         tb_cierre   pantalla negra con una palabra de marca que se escribe letra por letra
  GFX    tb_texto_detras   lo mismo sobre cualquier plano del motor (recorta a la persona del cuadro ya dibujado)
  POST   tb_texto_detras   igual, como efecto posterior ("pre": true para que quede bajo otros gráficos)

Plano (EDL)
  {"scene": "tb_plano", "dur": 535, "src": "src/clip.mp4", "in": 0.0, "speed": 1.0, "fit": "cover",
   "plate_cam": {"s": [1.0, 1.0], "x": 0, "y": 0},          # cámara del material (la máscara la sigue)
   "etalonaje": {...}                                         # ver ETALONAJE
   "mascara": {"modelo": "multiclase"|"persona", "suaviza": 0.002, "contrae": 0.0, "umbral": 0.5, "cache": carpeta,
               "zona": [x0, y0, x1, y1],                    # recorta la toma a la persona antes de segmentar: borde 2–3 veces más fino
               "sombras": 0.55,                             # gamma con que se levantan las sombras SOLO para el modelo (tomas oscuras)
               "limpia": true,                              # quita islas sueltas (muebles, estatuas) que el modelo confunde
               "contorno": 0.003, "rampa": 0.12,            # con "tiempo": contorno suavizado y corte firme, como rotoscopia a mano
               "quita": [[[x,y], ...], ...],                # polígonos (fracción de la TOMA) que nunca son persona: silla, estatua, sombra
               "tiempo": true},                             # promedia con el cuadro anterior y el siguiente: el borde no hierve
   "sombra": [0.02, 0.26],                                  # la toma nace del negro entre esas alturas: techo para la frase en 9:16
   "ancla": 1.0,                                            # 0–1: el texto se queda pegado al FONDO cuando la cámara se mueve
   "luz": {"halo": .10, "borde": .35, "radio": .035},      # el color del texto ilumina el fondo y el filo de la persona
   "frases": [ {"texto": "AL FINAL", "start": 35, "dur": 43, "fuente": "didona"|"sans"|"black"|ruta.ttf,
                "caja": [x0, y0, x1, y1],                    # fracción del cuadro; la tinta se ajusta a la caja
                "ajuste": "caja"|"ancho",                    # caja = deforma hasta llenar (condensada); ancho = proporción intacta
                "peso": 900, "optico": 11,                   # solo didona: trazo grueso y filete delgado, sin engrosar por código
                "color": "#ff0000", "color_in": "#ffffff", "estados": "auto"|[[n, "in"|"color"|"off", alfa, blur], ...],
                "sub": {"texto": "...", "estilo": "caligrafica"|"sans", "x": .066, "y": .61, "alto": .058,
                        "start": 53, "estados": "auto"|[...], "detras": true}} ],
   "marca": {"texto": "AI LAB SCHOOL", "x": .5, "y": .9, "alto": .011, "tracking": .28, "opacidad": .8}}

Los cuadros de "estados" están medidos a 60 fps; con otro fps se escalan solos (fps/60, mínimo 1 cuadro).
La máscara se calcula una vez por cuadro de la fuente (no por cuadro de salida) y se guarda en disco.
"""
import os, hashlib, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(os.path.dirname(_HERE), "fonts")
_HERE_MODELS = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "models")
MODELS = os.environ.get("TB_MODELS") or os.environ.get("RF_MODELS") or next(
    (p for p in (_HERE_MODELS, "/home/claude/tools/models") if os.path.isdir(p)), _HERE_MODELS)
_URLS = {"selfie_multiclass_256x256.tflite": "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite",
         "selfie_segmenter.tflite": "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"}

# ----------------------------------------------------------------------------- estados medidos (60 fps)
# [cuadros, capa, alfa, desenfoque (× alto del cuadro)]; el último dura hasta el final de la frase.
ESTADOS = {
    # 1ª frase del reel: fantasma, golpe blanco, 2 fantasmas, gris, blanco, ROJO 5, BLANCO 6, rojo fijo
    "auto":   [[1, "in", .30, .010], [1, "in", 1, .003], [1, "in", .25, .010], [1, "in", .30, .010], [1, "in", .55, .005],
               [1, "in", 1, 0], [5, "color", 1, 0], [6, "in", 1, 0], [0, "color", 1, 0]],
    # relevo de una frase por otra: entra blanca muy desenfocada y se apaga en 4 cuadros antes de fijarse
    "relevo": [[1, "in", .85, .012], [1, "in", .35, .012], [1, "in", .20, .012], [1, "in", .10, .012], [1, "in", .08, .012],
               [1, "in", .75, .004], [1, "in", 1, 0], [7, "color", 1, 0], [6, "in", 1, 0], [0, "color", 1, 0]],
    # sans: apagado, blanco borroso, apagado, blanco borroso ×2, blanco, ROJO 5, BLANCO 7, rojo fijo
    "golpe":  [[1, "off", 0, 0], [1, "in", 1, .012], [1, "off", 0, 0], [1, "in", 1, .012], [1, "in", .78, .006], [1, "in", 1, 0],
               [5, "color", 1, 0], [7, "in", 1, 0], [0, "color", 1, 0]],
    # tras un hueco sin texto: gris, gris claro, apagado, fantasma, gris, blanco, ROJO 7, BLANCO 5, rojo fijo
    "tras_hueco": [[1, "in", .60, .008], [1, "in", .78, .005], [1, "off", 0, 0], [1, "in", .30, .010], [1, "in", .55, .006],
                   [1, "in", 1, 0], [7, "color", 1, 0], [5, "in", 1, 0], [0, "color", 1, 0]],
    "corte":  [[0, "color", 1, 0]],
    # subtítulo: fantasma, nada, fantasma, nítido 2, nada 4, fijo
    "sub":    [[1, "in", .5, .006], [2, "off", 0, 0], [2, "in", .5, .006], [2, "in", 1, 0], [4, "off", 0, 0], [0, "in", 1, 0]],
    "sub_suave": [[1, "in", .15, .004], [1, "in", .3, .004], [1, "in", .5, .003], [1, "in", .7, .002], [2, "in", .85, 0], [0, "in", 1, 0]],
}

# etalonaje medido del plano original: mediana de luma ≈ 20/255, p75 ≈ 30, p99 ≈ 136; sombras hacia rojo-magenta
ETALONAJE = {"stops": [[0, "#0d0809"], [0.2, "#23110f"], [0.5, "#573427"], [0.8, "#a98972"], [1, "#e8dccb"]],
             "gamma": 1.0, "mix": 1.0, "exposicion": 1.0, "vineta": 0.35}

# ----------------------------------------------------------------------------- tipografía
def _ttf(fuente, px):
    """didona = Bodoni Moda 900/opsz 96 (OFL) · sans = Inter Bold · black = Montserrat Black · caligrafica = Great Vibes."""
    f = str(fuente)
    if f.startswith("didona:"):                                # "didona:900:11" = peso y tamaño óptico propios
        _, w, o = f.split(":")
        ft = ImageFont.truetype(os.path.join(_FONTS, "BodoniModa-var.ttf"), px)
        ft.set_variation_by_axes([float(w), float(o)])
        return ft
    if f.lower().endswith((".ttf", ".otf")):
        return ImageFont.truetype(f if os.path.isabs(f) else os.path.join(_FONTS, f), px)
    if f == "didona":
        ft = ImageFont.truetype(os.path.join(_FONTS, "BodoniModa-var.ttf"), px)
        ft.set_variation_by_axes([DIDONA["peso"], DIDONA["optico"]])
        return ft
    if f == "caligrafica":
        return ImageFont.truetype(os.path.join(_FONTS, "GreatVibes-Regular.ttf"), px)
    if f in ("sans", "sans_fina"):
        ft = ImageFont.truetype(os.path.join(_FONTS, "Inter-var.ttf"), px)
        ft.set_variation_by_axes([32, 700 if f == "sans" else 350])
        return ft
    if f == "black":
        return ImageFont.truetype(os.path.join(_FONTS, "Montserrat-Black.ttf"), px)
    return ImageFont.truetype(os.path.join(_FONTS, f"Montserrat-{f}.ttf"), px)

DIDONA = {"peso": 700, "optico": 18}     # óptico bajo = filetes más gruesos: aguantan la compresión horizontal
_ink_cache = {}
def tinta(texto, fuente, px=400, tracking=0.0):
    """Máscara L (uint8) del texto recortada a su tinta + (arriba, abajo, alto_mayúscula) en px:
    cuánto sobresale la tinta por encima de la altura de mayúscula (tildes) y por debajo de la línea base."""
    key = (texto, fuente, px, tracking)
    if key not in _ink_cache:
        ft = _ttf(fuente, px)
        asc, desc = ft.getmetrics()
        pad = px
        def dib(t):
            xs, x = [], 0.0
            for ch in t:
                xs.append(x); x += ft.getlength(ch) + tracking * px
            im = Image.new("L", (int(x) + 2 * pad, asc + desc + 2 * pad), 0)
            d = ImageDraw.Draw(im)
            for ch, cx in zip(t, xs):
                d.text((pad + cx, pad), ch, font=ft, fill=255)
            a = np.asarray(im)
            ys, xx = np.where(a > 8)
            return a, ys.min(), ys.max() + 1, xx.min(), xx.max() + 1
        _, ht, hb, _, _ = dib("H")
        a, y0, y1, x0, x1 = dib(texto)
        _ink_cache[key] = (a[y0:y1, x0:x1].copy(), max(ht - y0, 0), max(y1 - hb, 0), hb - ht)
    return _ink_cache[key]

_layer_cache = {}
def capa_texto(texto, fuente, W, H, caja=None, ajuste="caja", tracking=0.0, x=None, y=None, alto=None, ancla="l", grosor=0.0):
    """Devuelve (alfa uint8, x0, y0) ya a tamaño final.
    Con caja [x0,y0,x1,y1]: 'caja' deforma la tinta hasta llenarla (así sale la didona ultracondensada);
    'ancho' conserva la proporción, llena el ancho y alinea arriba. Sin caja: alto de mayúscula `alto` en (x, y)."""
    key = (texto, fuente, W, H, tuple(caja) if caja else None, ajuste, tracking, x, y, alto, ancla, grosor)
    if key in _layer_cache:
        return _layer_cache[key]
    if caja:
        ink, arriba, abajo, cap = tinta(texto, fuente, 400, tracking)
        bw, bh = int(round((caja[2] - caja[0]) * W)), int(round((caja[3] - caja[1]) * H))
        if ajuste == "ancho":                                  # proporción intacta: llena el ancho, mayúsculas desde y0
            sy = bw / ink.shape[1]
        else:                                                  # la ALTURA DE MAYÚSCULA llena la caja (las tildes sobresalen)
            sy = bh / max(cap + min(abajo, cap * .03), 1)
        g = int(round(grosor * W))                              # engrosa los filetes que la compresión deja en 1 px
        a = cv2.resize(ink, (max(bw - 2 * g, 8), max(int(round(ink.shape[0] * sy)), 1)), interpolation=cv2.INTER_AREA)
        if g > 0:
            a = cv2.copyMakeBorder(a, 0, 0, g, g, cv2.BORDER_CONSTANT, value=0)
            a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * g + 1, max(g // 2, 1) * 2 + 1)))
        res = (a, int(round(caja[0] * W)), int(round(caja[1] * H - arriba * sy)))
    else:
        k = alto * H / tinta("H", fuente, 400, 0)[3]           # alto de mayúscula de referencia
        px = max(int(round(400 * k)), 6)
        ft = _ttf(fuente, px)
        # si el renglón se sale del cuadro (p. ej. un EDL horizontal llevado a vertical) se reduce hasta caber
        tw = sum(ft.getlength(ch) + tracking * px for ch in texto) - tracking * px
        lim = (2 * min(x, 1 - x) - .05) * W if ancla == "c" else (.975 - x) * W
        if tw > lim > 0:
            px = max(int(px * lim / tw), 6)
            ft = _ttf(fuente, px)
        asc, desc = ft.getmetrics()
        xs, xx = [], 0.0
        for ch in texto:
            xs.append(xx); xx += ft.getlength(ch) + tracking * px
        pad = px // 2 + 4
        im = Image.new("L", (int(xx) + 2 * pad, asc + desc + 2 * pad), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(texto, xs):
            d.text((pad + cx, pad), ch, font=ft, fill=255, stroke_width=int(round(grosor * px)))
        a = np.asarray(im).copy()
        tw = xx - tracking * px
        x0 = x * W - pad - (tw / 2 if ancla == "c" else 0)
        y0 = y * H - pad - asc                                 # y = línea base
        res = (a, int(round(x0)), int(round(y0)))
    _layer_cache[key] = res
    return res

# ----------------------------------------------------------------------------- máscara de la persona
_seg = {}
def _segmenter(model):
    if model not in _seg:
        p = os.path.join(MODELS, model)
        if not os.path.exists(p):
            try:
                import urllib.request
                os.makedirs(MODELS, exist_ok=True)
                urllib.request.urlretrieve(_URLS[model], p)
            except Exception as e:
                print(f"tb_texto_detras: falta {p} y no pude bajarlo ({e}); el texto irá DELANTE"); _seg[model] = None
                return None
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
            _seg[model] = (mp, vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=p), output_confidence_masks=True)))
        except Exception as e:
            print(f"tb_texto_detras: sin MediaPipe ({e}); el texto irá DELANTE"); _seg[model] = None
    return _seg[model]

def _segmenta(img, m):
    """Persona = 255. multiclase: 1 − confianza de fondo; persona: selfie_segmenter."""
    model = "selfie_segmenter.tflite" if m.get("modelo") == "persona" else "selfie_multiclass_256x256.tflite"
    if "multiclass" in model and not os.path.exists(os.path.join(MODELS, model)) \
            and os.path.exists(os.path.join(MODELS, "selfie_segmenter.tflite")):
        model = "selfie_segmenter.tflite"                        # el multiclase pesa 16 MB y no viaja con la skill
    sg = _segmenter(model)
    if sg is None:
        return None
    mp, seg = sg
    H0, W0 = img.shape[:2]
    z = m.get("zona")
    if z:
        zx0, zy0, zx1, zy1 = int(z[0] * W0), int(z[1] * H0), int(z[2] * W0), int(z[3] * H0)
        img = img[zy0:zy1, zx0:zx1]
    if m.get("sombras"):                                         # el modelo distingue mejor pelo negro sobre pared negra
        img = cv2.LUT(img, np.clip((np.arange(256) / 255.0) ** m["sombras"] * 255, 0, 255).astype(np.uint8))
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))))
    c = r.confidence_masks[0].numpy_view()
    c = (1 - c) if "multiclass" in model else c
    c = cv2.resize(np.squeeze(c), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    u = m.get("umbral", .5)
    if not m.get("contorno"):                                    # con "contorno" se guarda la confianza cruda: el borde se decide al final
        c = np.clip((c - u) / max(m.get("rampa", .25), 1e-3) + .5, 0, 1)  # borde con rampa, no escalón
    c = (c * 255).astype(np.uint8)
    if m.get("limpia"):                                          # se queda con la persona: la mancha más grande y lo que mida ≥ 12 % de ella
        n, lab, st, _ = cv2.connectedComponentsWithStats((c > 90).astype(np.uint8))
        if n > 2:
            mx = st[1:, 4].max()
            fuera = np.isin(lab, [i for i in range(1, n) if st[i, 4] < .12 * mx]).astype(np.uint8)
            c[cv2.dilate(fuera, np.ones((31, 31), np.uint8)) > 0] = 0
    if z:
        full = np.zeros((H0, W0), np.uint8); full[zy0:zy1, zx0:zx1] = c
        return full
    return c

_mem = {}
def mascara(R, m, key, img_fn):
    """Máscara cacheada en memoria y en disco (<EDL>/_cache_tb/<md5>.png)."""
    m = m or {}
    h = hashlib.md5((key + repr(sorted((k, v) for k, v in m.items() if k not in ("cache", "quita", "tiempo", "contorno" if m.get("contorno") else "",
                                                                                 "umbral" if m.get("contorno") else "", "rampa" if m.get("contorno") else "")))
                     + str(bool(m.get("contorno")))).encode()).hexdigest()[:16]
    if h in _mem:
        return _mem[h]
    cdir = m.get("cache") or os.path.join(getattr(R, "base", "."), "_cache_tb")
    p = os.path.join(cdir, h + ".png")
    mk = cv2.imread(p, cv2.IMREAD_GRAYSCALE) if os.path.exists(p) else None
    if mk is None:
        img = img_fn()
        mk = _segmenta(img, m)
        if mk is None:                                           # sin modelo: no se guarda nada (texto delante)
            return np.zeros(img.shape[:2], np.uint8)
        H, W = mk.shape
        if m.get("contrae", 0):                                  # contrae (+) o dilata (−) el borde, fracción del ancho
            n = max(int(abs(m["contrae"]) * W), 1)
            ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
            mk = cv2.erode(mk, ker) if m["contrae"] > 0 else cv2.dilate(mk, ker)
        sv = m.get("suaviza", .002)
        if sv:
            mk = cv2.GaussianBlur(mk, (0, 0), max(sv * W, .5))
        try:
            os.makedirs(cdir, exist_ok=True); cv2.imwrite(p, mk)
        except Exception:
            pass
    if len(_mem) > 6:
        _mem.pop(next(iter(_mem)))
    _mem[h] = mk
    return mk

_fr = {}
def _cuadro(S, idx):
    """Cuadro idx de la fuente con memoria corta: pedir el siguiente no obliga a rebobinar el video."""
    idx = max(0, min(idx, S.n - 1)) if S.n > 0 else max(idx, 0)
    k = (S.path, idx)
    if k not in _fr:
        if len(_fr) > 8:
            _fr.pop(next(iter(_fr)))
        _fr[k] = S.frame(idx / S.sfps)
    return _fr[k]

def _huella(S):
    """Tamaño del archivo: si cambias el clip y conservas el nombre, la caché vieja no se reutiliza."""
    try:
        return os.path.getsize(S.path)
    except OSError:
        return 0

_est = {}
def mascara_estable(R, S, s, idx):
    """Máscara del cuadro idx promediada con sus vecinos (¼ · ½ · ¼). Se guarda la de cada cuadro, no se recalcula."""
    m = s.get("mascara") or {}
    fl = bool(s.get("flip"))
    def una(j):
        j = max(0, min(j, S.n - 1))
        im = _cuadro(S, j)
        sh, sw = im.shape[:2]
        return mascara(R, m, f"{s['src']}|{_huella(S)}|{j}|{sw}x{sh}|{fl}", lambda: cv2.flip(im, 1) if fl else im)
    if not m.get("tiempo"):
        return una(idx)
    k = (S.path, idx, repr(m), fl)                              # "quita" y "contorno" no obligan a volver a segmentar
    if k not in _est:
        if len(_est) > 3:
            _est.pop(next(iter(_est)))
        a, b, c = una(idx - 1), una(idx), una(idx + 1)
        c = cv2.addWeighted(b, .5, cv2.addWeighted(a, .5, c, .5, 0), .5, 0)
        for z in m.get("quita", []):                             # mate de basura: polígonos que nunca son persona (silla, estatua, sombra)
            if isinstance(z, dict):                              # {"poli": [...], "de": s, "a": s}: solo entre esos segundos de la toma
                if not z.get("de", 0) <= idx / S.sfps < z.get("a", 1e9):
                    continue
                z = z["poli"]
            cv2.fillPoly(c, [np.int32([[x * c.shape[1], y * c.shape[0]] for x, y in z])], 0)
        if m.get("contorno"):                                    # rotoscopia: contorno suave, corte firme y 1–2 px de difuminado
            W0 = c.shape[1]
            g = cv2.GaussianBlur(cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (0, 0), max(m["contorno"] * W0 / 2, .8))
            u, r = m.get("umbral", .5) * 255, max(m.get("rampa", .12), .02) * 255
            g = cv2.LUT(g, np.clip(((np.arange(256) - u) / r + .5) * 255, 0, 255).astype(np.uint8))
            if m.get("limpia"):
                n, lab, st, _ = cv2.connectedComponentsWithStats((g > 60).astype(np.uint8))
                for i in range(1, n):
                    if st[i, 4] < .12 * st[1:, 4].max():
                        g[cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0
            c = cv2.GaussianBlur(cv2.resize(g, (W0, c.shape[0]), interpolation=cv2.INTER_LINEAR), (0, 0), max(.0007 * W0, .6))
        _est[k] = c
    return _est[k]

_seg_cam = {}
def camara_fondo(R, S, s, de, a):
    """Movimiento de la cámara entre los cuadros de..a de la fuente: lista de matrices 3×3 (acumuladas, en px de la fuente).
    Puntos del fondo (sin la persona) + similitud robusta, suavizada; así el texto se queda pegado a la pared."""
    k = (S.path, de, a, bool(s.get("flip")))
    if k in _seg_cam:
        return _seg_cam[k]
    h = hashlib.md5(("cam|" + str(s["src"]) + str(_huella(S)) + repr(k[1:]) + repr((s.get("mascara") or {}).get("zona"))).encode()).hexdigest()[:16]
    cdir = (s.get("mascara") or {}).get("cache") or os.path.join(getattr(R, "base", "."), "_cache_tb")
    p = os.path.join(cdir, "cam_" + h + ".npy")
    if os.path.exists(p):
        _seg_cam[k] = np.load(p)
        return _seg_cam[k]
    E = 4                                                       # se sigue a 1/4 de tamaño: sobra para una cámara en riel
    prev, pts, acum, out = None, None, np.zeros(4), [np.zeros(4)]    # dx, dy, giro, log(escala)
    for j in range(de, a + 1):
        im = _cuadro(S, j)
        if s.get("flip"):
            im = cv2.flip(im, 1)
        g = cv2.cvtColor(cv2.resize(im, None, fx=1 / E, fy=1 / E, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        g = cv2.LUT(g, np.clip((np.arange(256) / 255.0) ** .5 * 255, 0, 255).astype(np.uint8))
        if prev is not None:
            d = np.zeros(4)
            if pts is None or len(pts) < 60 or (j - de) % 8 == 0:
                fondo = cv2.resize(mascara_estable(R, S, s, j - 1), (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
                fondo = 255 - cv2.dilate(fondo, np.ones((15, 15), np.uint8))
                pts = cv2.goodFeaturesToTrack(prev, 260, .008, 7, mask=(fondo > 200).astype(np.uint8))
            if pts is not None and len(pts) >= 8:
                q, ok, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(21, 21), maxLevel=3)
                ok = ok.ravel() == 1
                if ok.sum() >= 8:
                    M, inl = cv2.estimateAffinePartial2D(pts[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=.6)
                    if M is not None:
                        c = np.array([g.shape[1] / 2, g.shape[0] / 2])
                        mov = M[:, :2] @ c + M[:, 2] - c              # desplazamiento del centro: no mezcla giro con traslado
                        d = np.array([mov[0] * E, mov[1] * E, math.atan2(M[1, 0], M[0, 0]), math.log(max(math.hypot(M[0, 0], M[1, 0]), 1e-6))])
                pts = q[ok].reshape(-1, 1, 2)
            acum = acum + d
            out.append(acum.copy())
        prev = g
    v = np.array(out)
    if len(v) > 5:                                              # quita el temblor de la medición, no el movimiento
        ker = np.exp(-.5 * (np.arange(-6, 7) / 2.6) ** 2); ker /= ker.sum()
        ext = np.concatenate([2 * v[:1] - v[1:7][::-1], v, 2 * v[-1:] - v[-7:-1][::-1]]) if len(v) > 7 else np.pad(v, ((6, 6), (0, 0)), "edge")
        v = np.stack([np.convolve(ext[:, c], ker, "valid") for c in range(4)], 1)
    _seg_cam[k] = v
    try:
        os.makedirs(cdir, exist_ok=True); np.save(p, v)
    except Exception:
        pass
    return v

def _sim(v, cx, cy):
    """Matriz 3×3 de (dx, dy, giro, log escala) alrededor del centro del cuadro."""
    c, sn, e = math.cos(v[2]), math.sin(v[2]), math.exp(v[3])
    A = np.array([[e * c, -e * sn], [e * sn, e * c]])
    t = np.array([cx + v[0], cy + v[1]]) - A @ np.array([cx, cy])
    return np.array([[A[0, 0], A[0, 1], t[0]], [A[1, 0], A[1, 1], t[1]], [0, 0, 1.0]])

# ----------------------------------------------------------------------------- composición
def _escala(estados, fps):
    k = fps / 60.0
    return [[(max(int(round(n * k)), 1) if n else 0), c, a, b] for n, c, a, b in estados]

def estado(estados, lf, fps=60, defecto="auto"):
    """Estado (capa, alfa, blur) del cuadro local lf."""
    if isinstance(estados, str) or estados is None:
        estados = ESTADOS[estados or defecto]
    t = 0
    es = _escala(estados, fps)
    for n, c, a, b in es:
        if n == 0 or lf < t + n:
            return c, a, b
        t += n
    return es[-1][1:]

def _mueve(alfa, x0, y0, M, W, H):
    """Lleva la capa con la matriz M (px de salida → px de salida) y devuelve la nueva capa recortada a lo visible."""
    h, w = alfa.shape
    q = (M @ np.array([[x0, x0 + w, x0 + w, x0], [y0, y0, y0 + h, y0 + h], [1, 1, 1, 1.0]]))
    q = q[:2] / q[2]
    X0, Y0 = int(max(math.floor(q[0].min()) - 1, -4)), int(max(math.floor(q[1].min()) - 1, -H))
    X1, Y1 = int(min(math.ceil(q[0].max()) + 1, W + 4)), int(min(math.ceil(q[1].max()) + 1, H + 4))
    if X1 <= X0 or Y1 <= Y0:
        return alfa[:0, :0], 0, 0
    T = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1.0]]) @ M @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
    return cv2.warpAffine(alfa, T[:2], (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR), X0, Y0

def ilumina(frame, alfa, x0, y0, color, opac, mask, luz):
    """La letra alumbra: halo tenue en el fondo y filo de color en la orilla de la persona. Se calcula a 1/8 de tamaño."""
    H, W = frame.shape[:2]
    e = 8
    w8, h8 = W // e, H // e
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + alfa.shape[1], W), min(y0 + alfa.shape[0], H)
    if xb <= xa or yb <= ya:
        return
    t = np.zeros((H, W), np.uint8); t[ya:yb, xa:xb] = alfa[ya - y0:yb - y0, xa - x0:xb - x0]
    t = cv2.resize(t, (w8, h8), interpolation=cv2.INTER_AREA)
    sg = max(luz.get("radio", .035) * H / e, .8)
    g = cv2.GaussianBlur(t, (0, 0), sg).astype(np.float32) / 255
    if mask is None:
        k = g * luz.get("halo", .1)
    else:
        m = cv2.resize(mask, (w8, h8), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        dentro = cv2.GaussianBlur(m, (0, 0), max(sg * .45, .6))
        k = g * ((1 - m) * luz.get("halo", .1) + m * np.clip(2 * (1 - dentro), 0, 1) * luz.get("borde", .35))
    k = cv2.resize(np.clip(k * opac * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    b = PE.hex2bgr(color)
    cv2.add(frame, cv2.merge([cv2.convertScaleAbs(k, alpha=float(c) / 255) for c in b]), dst=frame)

def pinta(frame, alfa, x0, y0, color, opac=1.0, blur=0.0, mask=None, M=None, luz=None):
    """Pega una capa alfa (uint8) de un color sobre frame, multiplicada por (255 − mask). Todo en uint8."""
    H, W = frame.shape[:2]
    if opac <= 0:
        return
    if M is not None:
        alfa, x0, y0 = _mueve(alfa, x0, y0, M, W, H)
        if alfa.size == 0:
            return
    if luz:
        ilumina(frame, alfa, x0, y0, color, opac, mask, luz)
    if blur > 0:
        pad = int(blur * H * 3) + 2
        alfa = cv2.copyMakeBorder(alfa, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        alfa = cv2.GaussianBlur(alfa, (0, 0), blur * H)
        x0 -= pad; y0 -= pad
    h, w = alfa.shape
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xb <= xa or yb <= ya:
        return
    a = alfa[ya - y0:yb - y0, xa - x0:xb - x0]
    if opac < 1:
        a = cv2.convertScaleAbs(a, alpha=opac)
    if mask is not None:
        a = cv2.multiply(a, cv2.bitwise_not(mask[ya:yb, xa:xb]), scale=1 / 255)
    a3 = cv2.merge([a, a, a])
    roi = frame[ya:yb, xa:xb]
    col = np.empty_like(roi); col[:] = PE.hex2bgr(color)
    frame[ya:yb, xa:xb] = cv2.add(cv2.multiply(roi, cv2.bitwise_not(a3), scale=1 / 255), cv2.multiply(col, a3, scale=1 / 255))

def caja_defecto(W, H):
    """Caja de la frase si el EDL no la da: tercio superior en 16:9; en 9:16 una banda dentro del área segura
    (la letra condensada no debe pasar de ~2.5 veces su ancho natural: parte la frase en renglones)."""
    f = PE.fmt(W, H)
    return [.09, .08, .91, .59] if f == "h" else ([.07, .14, .93, .36] if f == "v" else [.07, .09, .93, .5])

def dibuja_frase(frame, fr, lf, W, H, fps, mask, M=None, luz=None):
    """Dibuja una frase (y su subtítulo) en su cuadro local lf."""
    if lf < 0 or lf >= fr.get("dur", 10 ** 9):
        return
    capa, a, b = estado(fr.get("estados", "auto"), lf, fps)
    mk = mask if fr.get("detras", True) else None
    if capa != "off" and a > 0:
        fu = fr.get("fuente", "didona")
        if fu == "didona" and fr.get("peso"):
            fu = f"didona:{fr['peso']}:{fr.get('optico', 11)}"
        al, x0, y0 = capa_texto(fr["texto"], fu, W, H, fr.get("caja") or caja_defecto(W, H),
                                fr.get("ajuste", "caja"), fr.get("tracking", 0.0),
                                grosor=fr.get("grosor", .0022 if fu == "didona" else 0))
        pinta(frame, al, x0, y0, fr.get("color", "#ff0000") if capa == "color" else fr.get("color_in", "#ffffff"), a, b, mk, M, luz)
    sb = fr.get("sub")
    if sb:
        ls = lf - int(round(sb.get("start", 50) * fps / 60.0))
        if ls >= 0:
            capa, a, b = estado(sb.get("estados", "sub"), ls, fps, "sub")
            if capa != "off" and a > 0:
                cal = sb.get("estilo", "caligrafica") == "caligrafica"
                al, x0, y0 = capa_texto(sb["texto"], sb.get("fuente", "caligrafica" if cal else "sans_fina"), W, H, None, None,
                                        sb.get("tracking", 0.0), sb.get("x", .066), sb.get("y", .64),
                                        sb.get("alto", .058 if cal else .05), sb.get("ancla", "l"), sb.get("grosor", 0.0))
                pinta(frame, al, x0, y0, sb.get("color", "#ffffff"), a * sb.get("opacidad", 1), b,
                      mask if sb.get("detras", True) else None, M)

def etalona(img, e):
    """Etalonaje oscuro: curva de color por luma + exposición + viñeta. uint8."""
    e = {**ETALONAJE, **(e or {})}
    if e.get("stops"):
        img = PE.grade(img, {"stops": e["stops"], "gamma": e.get("gamma", 1), "mix": e.get("mix", 1)})
    if e.get("exposicion", 1) != 1:
        img = cv2.convertScaleAbs(img, alpha=e["exposicion"])
    v = e.get("vineta", 0)
    if v:
        H, W = img.shape[:2]
        key = ("vig", W, H, v)
        if key not in _layer_cache:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
            m = (1 - v * np.clip((d - .3) / .7, 0, 1) ** 1.5) * 255
            _layer_cache[key] = cv2.merge([m.astype(np.uint8)] * 3)
        img = cv2.multiply(img, _layer_cache[key], scale=1 / 255)
    return img

def _marca(frame, mc, W, H):
    if not mc:
        return
    al, x0, y0 = capa_texto(mc["texto"], mc.get("fuente", "sans_fina"), W, H, None, None, mc.get("tracking", .28),
                            mc.get("x", .5), mc.get("y", .9), mc.get("alto", .011), mc.get("ancla", "c"))
    pinta(frame, al, x0, y0, mc.get("color", "#ffffff"), mc.get("opacidad", .8))

# ----------------------------------------------------------------------------- SHOTS
def tb_plano(R, s, i, k):
    W, H, fps = R.W, R.H, R.fps
    if s.get("src") in (None, "black"):
        f = np.full((H, W, 3), PE.hex2bgr(s.get("color", "#000000")), np.uint8)
        mask = None
    else:
        S = R.source(s["src"])
        t = s.get("in", 0) + i / fps * s.get("speed", 1.0)
        srcf = S.frame(t)
        if s.get("flip"):
            srcf = cv2.flip(srcf, 1)
        cam = s.get("plate_cam", {})
        p = PE.EASE[cam.get("ease", "linear")](PE.clamp(i / max(s["dur"] - 1, 1)))
        sh, sw = srcf.shape[:2]
        q = PE.quad(sw, sh, W, H, PE.kf(cam.get("s", 1.0), p), PE.kf(cam.get("x", 0), p), PE.kf(cam.get("y", 0), p),
                    PE.kf(cam.get("rz", 0), p), 0, 0, s.get("fit", "cover"))
        f = PE.warp(srcf, q, W, H)
        f = etalona(f, s.get("etalonaje"))
        if s.get("sombra"):                                    # [y0, y1]: la toma nace del negro entre esas alturas (da techo para la frase en vertical)
            y0, y1 = s["sombra"]
            u = np.clip((np.arange(H) / H - y0) / max(y1 - y0, 1e-3), 0, 1)
            u = ((u * u * (3 - 2 * u)) * 255).astype(np.uint8)
            f = cv2.multiply(f, np.repeat(np.repeat(u[:, None, None], W, 1), 3, 2), scale=1 / 255)
        if s.get("sombra_x"):                                  # [x0, x1]: la toma se apaga de x0 a x1 (hacia el lado que sea): deja correr a la persona y da pared negra a la frase
            x0, x1 = s["sombra_x"]
            u = np.clip((np.arange(W) / W - x1) / (x0 - x1 if x0 != x1 else 1e-3), 0, 1)
            u = ((u * u * (3 - 2 * u)) * 255).astype(np.uint8)
            f = cv2.multiply(f, np.repeat(np.repeat(u[None, :, None], H, 0), 3, 2), scale=1 / 255)
        mask = None
        vivas = [fr for fr in s.get("frases", []) if 0 <= i - fr.get("start", 0) < fr.get("dur", 10 ** 9)]
        if any(fr.get("detras", True) for fr in vivas):
            if S.is_img:
                m0 = mascara(R, s.get("mascara"), f"{s['src']}|0|{sw}x{sh}|{bool(s.get('flip'))}", lambda: srcf)
            else:
                m0 = mascara_estable(R, S, s, max(0, min(int(round(max(t, 0) * S.sfps)), S.n - 1)))
            mask = PE.warp(m0, q, W, H, cv2.BORDER_CONSTANT)
        anc = s.get("ancla", 0)
        if anc and vivas and not S.is_img:                     # el texto vive en la pared: sigue a la cámara de la toma y a plate_cam
            u = lambda c: max(0, min(int(round((s.get("in", 0) + c / fps * s.get("speed", 1.0)) * S.sfps)), S.n - 1))
            de, a_ = u(0), u(max(s["dur"] - 1, 0))
            cam_v = camara_fondo(R, S, s, de, a_)
            esq = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])
            Qi = cv2.getPerspectiveTransform(esq, q).astype(np.float64)
    for fr in s.get("frases", []):
        lf = i - fr.get("start", 0)
        if lf < 0 or lf >= fr.get("dur", 10 ** 9):
            continue
        M = None
        if mask is not None and s.get("ancla", 0) and not S.is_img:
            ir = int(fr.get("start", 0) + fr.get("fija", .5) * min(fr.get("dur", s["dur"]), s["dur"] - fr.get("start", 0)))   # cuadro en que la caja cae justo donde la pediste
            pr = PE.EASE[cam.get("ease", "linear")](PE.clamp(ir / max(s["dur"] - 1, 1)))
            Qr = cv2.getPerspectiveTransform(esq, PE.quad(sw, sh, W, H, PE.kf(cam.get("s", 1.0), pr), PE.kf(cam.get("x", 0), pr), PE.kf(cam.get("y", 0), pr),
                                                          PE.kf(cam.get("rz", 0), pr), 0, 0, s.get("fit", "cover"))).astype(np.float64)
            tf = (s.get("in", 0) + i / fps * s.get("speed", 1.0)) * S.sfps - de; tr = (s.get("in", 0) + ir / fps * s.get("speed", 1.0)) * S.sfps - de
            val = lambda c: cam_v[max(0, min(int(round(c)), len(cam_v) - 1))]
            D = _sim(val(tf), sw / 2, sh / 2) @ np.linalg.inv(_sim(val(tr), sw / 2, sh / 2))
            M = Qi @ D @ np.linalg.inv(Qr); M /= M[2, 2]
            M = np.eye(3) + float(anc) * (M - np.eye(3)); M[2] = [0, 0, 1]
        dibuja_frase(f, fr, lf, W, H, fps, mask, M, s.get("luz"))
    _marca(f, s.get("marca"), W, H)
    return f

def tb_cierre(R, s, i, k):
    """Negro con una palabra pequeña que se escribe letra por letra (medido: 1ª letra al cuadro 1, palabra completa ≈ 23 cuadros a 60 fps)."""
    W, H, fps = R.W, R.H, R.fps
    f = np.full((H, W, 3), PE.hex2bgr(s.get("color", "#000000")), np.uint8)
    for ln in s.get("lineas", [{"texto": s.get("texto", "AI LAB SCHOOL")}]):
        txt = ln["texto"]
        li = i - int(round(ln.get("start", 1) * fps / 60.0))
        if li < 0:
            continue
        cps = ln.get("cada", 2.6) * fps / 60.0                   # cuadros por letra
        n = len(txt) if ln.get("corte") else min(len(txt), int(li / cps) + 1)
        full = capa_texto(txt, ln.get("fuente", "ExtraBold"), W, H, None, None, ln.get("tracking", 0.0),
                          ln.get("x", .5), ln.get("y", .517), ln.get("alto", .036), "c")
        if n >= len(txt):
            al, x0, y0 = full
        else:                                                    # mismas posiciones que la palabra completa: recorta por la derecha
            part = capa_texto(txt[:n], ln.get("fuente", "ExtraBold"), W, H, None, None, ln.get("tracking", 0.0),
                              0, ln.get("y", .517), ln.get("alto", .036), "l")
            al, x0, y0 = part[0], full[1], full[2]
        pinta(f, al, x0, y0, ln.get("color", "#ffffff"), ln.get("opacidad", 1.0))
    return f

# ----------------------------------------------------------------------------- GFX / POST
def _sobre_cuadro(frame, g, lf, R, key):
    H, W = frame.shape[:2]
    fps = getattr(R, "fps", 24)
    frases = g.get("frases") or [dict(g, start=0)]
    mask = None
    if any(fr.get("detras", True) for fr in frases):
        small = cv2.resize(frame, (64, 36), interpolation=cv2.INTER_AREA)
        hk = hashlib.md5(small.tobytes()).hexdigest()            # la llave es el propio cuadro: sirve con cualquier cámara
        mask = mascara(R, g.get("mascara"), f"gfx|{key}|{hk}|{W}x{H}", lambda: frame)
    for fr in frases:
        dibuja_frase(frame, fr, lf - fr.get("start", 0), W, H, fps, mask)

def gfx_texto_detras(frame, g, lf, W, H, seed, R):
    _sobre_cuadro(frame, g, lf, R, "g")

def post_texto_detras(frame, p, i, s, R):
    _sobre_cuadro(frame, p, i - p.get("start", 0), R, "p")
    return frame

SHOTS = {"tb_plano": tb_plano, "tb_cierre": tb_cierre}
GFX = {"tb_texto_detras": gfx_texto_detras}
TRANS = {}
POST = {"tb_texto_detras": post_texto_detras}
