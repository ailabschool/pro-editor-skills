"""bt_ — mini-biografía con texto sans negrita enorme (reel DfnpMzdP3nC, 16:9, 24 fps).

Registros:
  SHOTS  bt_palabra_gigante  destellos de planos técnicos + palabras gigantes a pantalla sobre negro con tiras de plano azul
         bt_recorte          personas u objetos recortados que entran uno por palabra, con el texto enorme DETRÁS y plano azul de fondo
         bt_detras           foto/video en ventana sobre negro con 2–3 palabras enormes apiladas DETRÁS del sujeto (MediaPipe)
         bt_foto             foto o video flotando en marco sobre negro (corte seco o deslizando), o a pantalla con lados desenfocados
         bt_carga            barra de carga pixelada retro sobre un cielo (por código o con src)
         bt_sitio            sitio web antiguo (página por código o captura) a pantalla con desplazamiento, o en ventana sobre negro
         bt_croma            mano filmada sobre verde: el verde pasa a blanco y en la pantalla azul del celular va tu foto o video
         bt_logo             logotipo genérico sobre blanco con empuje lento (el texto va con bt_bloque en negro)
         bt_boton            botón enorme con cursor que llega y hace clic
         bt_cierre           cierre negro con texto pequeño centrado que cambia por corte
  GFX    bt_bloque           bloque de 1–4 renglones alineado a la izquierda: "fade" (medido: 16 cuadros, de gris a blanco),
                             "palabras" (una palabra cada 5–7 cuadros, en seco) o "karaoke" (gris → blanco palabra por palabra)
         bt_flecha           flecha blanca a mano (curva, punta abierta) que se traza en N cuadros + etiqueta o número en círculo
         bt_cursor           cursor (flecha o mano) que recorre puntos y hace clic

Números medidos en references/DfnpMzdP3nC/analisis.md. Todo uint8 + OpenCV.
"""
import os, math, random, json
import numpy as np, cv2
from PIL import Image, ImageDraw
PE = globals().get("PE")

_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MODELS_HERE = os.path.join(os.path.dirname(_KIT), "models")
MODELS = os.environ.get("PROEDIT_MODELS") or next(
    (p for p in (_MODELS_HERE, os.path.join(_KIT, "models"), "/home/claude/tools/models")
     if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), _MODELS_HERE)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

FUENTE = "Inter-Bold"       # la más parecida libre (OFL) a la grotesca apretada del reel; AI Lab: "ExtraBold" (Montserrat)
TRACK = -0.075              # tracking medido con Inter Bold para igualar el ancho del original (las letras casi se tocan)
AZUL = "#0d37f6"            # azul del plano (medido BGR 246,55,13)
NEGRO = "#020001"           # negro del fondo (medido)

# ----------------------------------------------------------------------------- utilidades
def _hz(W, H):
    """True en 16:9 (formato medido): ese camino no cambia."""
    return PE.fmt(W, H) == "h"

def _U(W, H):
    """Unidad de los tamaños (em, grosores, radios): el alto en 16:9; en 9:16 y 1:1 el lado corto, para que la letra
    mida lo mismo respecto al lado corto que en el original."""
    return H if _hz(W, H) else PE.corto(W, H)

def _cabe(W, H, lineas, px, peso, tracking, x, x1=None):
    """Factor ≤ 1 para que el renglón más ancho quepa entre x (px) y el borde derecho seguro. En 16:9 siempre 1."""
    if _hz(W, H):
        return 1.0
    lim = (PE.area_segura(W, H)[2] * W if x1 is None else x1) - x
    an = max([_texto(l, px, peso, "#ffffff", tracking).shape[1] - 8 for l in lineas if l] or [1])
    return min(1.0, max(lim, 1) / float(an))
def _ease(name, t):
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    if name == "out2":                      # ease-out cuadrático: la curva medida en el fundido del bloque
        return 1 - (1 - t) ** 2
    return PE.EASE.get(name, PE.EASE["linear"])(t)

def _path(R, src):
    src = PE.media(src)
    return src if os.path.isabs(src) else os.path.join(R.base, src)

_IMG = {}
def _fuente_cuadro(R, src, t=0.0):
    """Cuadro BGR de una imagen o de un video (segundo t)."""
    if os.path.splitext(src)[1].lower() in (".mp4", ".mov", ".webm", ".mkv", ".avi"):
        return R.source(src).frame(t)
    p = _path(R, src)
    if p not in _IMG:
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(f"bt: no pude abrir {p}")
        _IMG[p] = im
    return _IMG[p]

def _cover(im, w, h, cx=0.5, cy=0.5, zoom=1.0):
    ih, iw = im.shape[:2]
    a = w / h
    cw, ch = (iw, iw / a) if iw / ih < a else (ih * a, ih)
    cw, ch = cw / zoom, ch / zoom
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    crop = im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (max(int(w), 1), max(int(h), 1)), interpolation=cv2.INTER_AREA if crop.shape[1] > w else cv2.INTER_CUBIC)

def _look(im, lk):
    """look del motor; como dict acepta además "contraste" (con "pivote") y "sat", para igualar tomas de distinto origen."""
    if not lk or lk == "none":
        return im
    if isinstance(lk, dict) and ("contraste" in lk or "sat" in lk):
        if lk.get("contraste"):
            pv = lk.get("pivote", 60)
            im = cv2.convertScaleAbs(cv2.subtract(im, (pv * (1 - 1 / lk["contraste"]),) * 3 + (0,)), alpha=lk["contraste"])
        if lk.get("sat") is not None:
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            im = cv2.addWeighted(im, lk["sat"], cv2.merge([g, g, g]), 1 - lk["sat"], 0)
        if "stops" not in lk:
            return im
        lk = {q: v for q, v in lk.items() if q not in ("contraste", "pivote", "sat")}
    return PE.grade(im, lk)

def _mix(a, b, m):
    """a donde m = 255, b donde m = 0 (m uint8 de 1 canal). Sin float."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, m3, scale=1 / 255.0), cv2.multiply(b, cv2.bitwise_not(m3), scale=1 / 255.0))

def _rrect_mask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    r = int(max(min(r, w // 2, h // 2), 0))
    if r <= 0:
        m[:] = 255
        return m
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m

def _texto(texto, px, peso=None, color="#ffffff", tracking=None):
    return PE.text_rgba(texto, int(px), peso or FUENTE, color, TRACK if tracking is None else tracking, 0, 0, None)

def _tinta(rgba):
    """Caja (x0, y0, x1, y1) de la tinta dentro de la imagen de texto."""
    ys, xs = np.where(rgba[..., 3] > 40)
    if len(xs) == 0:
        return 0, 0, rgba.shape[1], rgba.shape[0]
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def _pon(frame, rgba, x, y, alpha=1.0):
    """Pega rgba con su esquina superior izquierda en (x, y)."""
    PE.blit(frame, rgba, x, y + rgba.shape[0] / 2, alpha, 1.0, anchor="l")

def _linea_base(px, peso):
    return PE.font(peso or FUENTE, int(px)).getmetrics()[0]

def _renglones(frame, lineas, x, y0, px, paso, peso=None, color="#ffffff", tracking=None, alphas=None, suave=0):
    """Renglones alineados a la izquierda; y0 = línea base del primer renglón (px). alphas: por renglón."""
    asc = _linea_base(px, peso)
    for n, tx in enumerate(lineas):
        if not tx:
            continue
        al = 1.0 if alphas is None else alphas[n]
        if al <= 0:
            continue
        im = _texto(tx, px, peso, color, tracking)
        if suave:
            im = cv2.GaussianBlur(im, (0, 0), suave)
        _pon(frame, im, x - 4, y0 + n * paso - asc - 4, al)       # 4 = margen que deja text_rgba

# ----------------------------------------------------------------------------- máscara de persona
_SEG = {}
def _segmenter():
    if "s" not in _SEG:
        mp_ = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(mp_):
            os.makedirs(MODELS, exist_ok=True)
            import urllib.request
            urllib.request.urlretrieve(SEG_URL, mp_)
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=mp_), output_confidence_masks=True)
        _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(opt))
    return _SEG["s"]

_MASKC = {}
def persona(img, key=None, umbral=0.4, borde=2.0):
    """Máscara uint8 (255 = persona) del cuadro BGR (selfie_segmenter de MediaPipe)."""
    if key is not None and key in _MASKC:
        return _MASKC[key]
    mp, seg = _segmenter()
    H, W = img.shape[:2]
    sm = cv2.resize(img, (512, max(int(512 * H / W), 16)), interpolation=cv2.INTER_AREA)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))))
    c = np.squeeze(res.confidence_masks[0].numpy_view())
    m = cv2.resize(np.clip((c - umbral) / 0.25 * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), borde)
    if key is not None:
        if len(_MASKC) > 300:
            _MASKC.clear()
        _MASKC[key] = m
    return m

# ----------------------------------------------------------------------------- plano técnico por código
_PLANO = {}
def plano(W, H, seed=1, estilo="azul"):
    """Plano técnico generado (habitaciones, cotas, arcos). estilos: azul (líneas blancas sobre azul), blanco, sepia, cian."""
    key = (W, H, seed, estilo)
    if key in _PLANO:
        return _PLANO[key]
    rnd = random.Random(seed)
    fondo, tinta = {"azul": (AZUL, "#ffffff"), "blanco": ("#fbfbfb", "#30343c"), "sepia": ("#cdbb9c", "#2a2118"),
                    "cian": ("#eefcff", "#1f58c8")}[estilo]
    im = np.full((H, W, 3), PE.hex2bgr(fondo), np.uint8)
    col = PE.hex2bgr(tinta)
    u = H / 1080
    if estilo == "azul":                      # cuadrícula fina clara
        g = tuple(int(c * .45 + f * .55) for c, f in zip(col, PE.hex2bgr(fondo)))
        for x in range(0, W, int(54 * u)):
            cv2.line(im, (x, 0), (x, H), g, 1)
        for y in range(0, H, int(54 * u)):
            cv2.line(im, (0, y), (W, y), g, 1)
    def muro(x0, y0, x1, y1, t):
        cv2.rectangle(im, (x0, y0), (x1, y1), col, t)
    for _ in range(26):                        # habitaciones de muro doble
        w, h = rnd.randint(int(120 * u), int(520 * u)), rnd.randint(int(90 * u), int(420 * u))
        x, y = rnd.randint(-40, W - 60), rnd.randint(-40, H - 60)
        t = rnd.choice([2, 3, 6, 9])
        muro(x, y, x + w, y + h, max(int(t * u), 1))
        if rnd.random() < .6:
            muro(x + int(12 * u), y + int(12 * u), x + w - int(12 * u), y + h - int(12 * u), 1)
        if rnd.random() < .5:                  # puerta: arco de 90°
            r = rnd.randint(int(40 * u), int(90 * u))
            cv2.ellipse(im, (x, y + h), (r, r), 0, -90, 0, col, max(int(2 * u), 1), cv2.LINE_AA)
            cv2.line(im, (x, y + h), (x + r, y + h), col, max(int(2 * u), 1))
        if rnd.random() < .7:                  # cota con número
            yy = y + h + int(18 * u)
            cv2.line(im, (x, yy), (x + w, yy), col, 1)
            for xx in (x, x + w):
                cv2.line(im, (xx, yy - int(7 * u)), (xx, yy + int(7 * u)), col, 1)
            cv2.putText(im, str(rnd.choice([700, 1300, 1800, 2360, 3475, 5700, 5300])), (x + w // 2 - int(20 * u), yy - int(5 * u)),
                        cv2.FONT_HERSHEY_SIMPLEX, .5 * u, col, 1, cv2.LINE_AA)
    for _ in range(10):                        # escaleras / rejillas
        x, y = rnd.randint(0, W - 200), rnd.randint(0, H - 200)
        n = rnd.randint(5, 12); d = int(rnd.randint(12, 22) * u); L = int(rnd.randint(70, 160) * u)
        for k in range(n):
            if rnd.random() < .5:
                cv2.line(im, (x + k * d, y), (x + k * d, y + L), col, max(int(2 * u), 1))
            else:
                cv2.line(im, (x, y + k * d), (x + L, y + k * d), col, max(int(2 * u), 1))
    for _ in range(6):
        c = (rnd.randint(0, W), rnd.randint(0, H)); r = rnd.randint(int(30 * u), int(110 * u))
        cv2.circle(im, c, r, col, max(int(2 * u), 1), cv2.LINE_AA)
        cv2.line(im, (c[0] - r, c[1]), (c[0] + r, c[1]), col, 1); cv2.line(im, (c[0], c[1] - r), (c[0], c[1] + r), col, 1)
    for k in range(4):
        cv2.putText(im, f"FIG. {k + 1}", (rnd.randint(40, W - 200), rnd.randint(60, H - 40)), cv2.FONT_HERSHEY_SIMPLEX, .9 * u, col, 2, cv2.LINE_AA)
    _PLANO[key] = im
    return im

def _recorte_plano(W, H, seed, estilo, zoom, gira=True):
    """Recorte ampliado (zoom) del plano, distinto por seed: en el reel cada tira muestra otra parte, ampliada."""
    base = plano(W, H, 1 + seed % 3, estilo)
    rnd = random.Random(seed * 13 + 5)
    cw, ch = int(W / zoom), int(H / zoom)
    x0, y0 = rnd.randint(0, W - cw), rnd.randint(0, H - ch)
    out = cv2.resize(base[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_LINEAR)
    if gira and rnd.random() < .5:
        out = cv2.rotate(out, cv2.ROTATE_180)
    return out

def _duotono(im, oscuro=AZUL, claro="#ffffff", gamma=1.0):
    """Foto en dos tintas (sombras → oscuro, luces → claro) para que comparta color con el plano azul."""
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    a, b = np.array(PE.hex2bgr(oscuro), np.float32), np.array(PE.hex2bgr(claro), np.float32)
    t = (np.arange(256, dtype=np.float32) / 255.0) ** gamma
    lut = (a[None] * (1 - t[:, None]) + b[None] * t[:, None]).clip(0, 255).astype(np.uint8)
    return cv2.merge([cv2.LUT(g, lut[:, c]) for c in range(3)])

_TIRA = {}
def _tira(R, s, est, W, H, seed, zoom, foto):
    """Relleno de una tira o del cuadro lleno: el plano azul por código o, si `foto`, tu foto en azul y blanco."""
    fs = est.get("foto", s.get("foto"))
    if not (foto and fs):
        return _recorte_plano(W, H, seed, "azul", zoom)
    c = est.get("foco", s.get("foco", [0.5, 0.5]))
    key = (_path(R, fs), W, H, tuple(c), zoom, s.get("foto_gamma", 1.0))
    if key not in _TIRA:
        if len(_TIRA) > 12:
            _TIRA.clear()
        _TIRA[key] = _duotono(_cover(_fuente_cuadro(R, fs), W, H, c[0], c[1], zoom), gamma=s.get("foto_gamma", 1.0))
    return _TIRA[key]

# ----------------------------------------------------------------------------- SHOT: palabra gigante
def bt_palabra_gigante(R, s, i, k):
    """Palabras gigantes una por golpe sobre negro con tiras de plano azul que saltan de lugar.
    estados: [{"f": cuadro, "texto": "2023", "x": borde izq. de la tinta (frac. ancho), "y": centro vertical de la tinta (frac. alto),
               "alto": alto de mayúscula/cifra (frac. alto, medido 0.667), "tiras": [[x, ancho(, y, alto)], ...], "lleno": true}]
 foto: tu foto; se tiñe de azul y llena las tiras y el cuadro "lleno" (sin foto: plano por código). Por estado: foto, foco [x, y],
    zoom, "plano": true (fuerza el plano por código).
    destellos: [{"f": 0, "estilo": "blanco" | "sepia" | "cian" | "negro", "zoom": 1.5}] antes de la primera palabra."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", NEGRO)), np.uint8)
    est = None
    for e in s.get("estados", []):
        if e["f"] <= i:
            est = e
    if est is None:
        d = None
        for e in s.get("destellos", []):
            if e["f"] <= i:
                d = e
        if d is not None and d.get("estilo", "negro") != "negro":
            f = _recorte_plano(W, H, d.get("seed", d["f"]), d["estilo"], d.get("zoom", 1.6)).copy()
        return f
    n_est = s["estados"].index(est)
    if est.get("lleno"):
        f = _tira(R, s, est, W, H, 40 + n_est, est.get("zoom", 2.2 if not s.get("foto") else 1.0), not est.get("plano")).copy()
    for n, t in enumerate(est.get("tiras", [])):
        x0, w = int(t[0] * W), int(t[1] * W)
        y0, h = (int(t[2] * H), int(t[3] * H)) if len(t) > 2 else (0, H)
        src = _tira(R, s, est, W, H, n_est * 7 + n, est.get("zoom", 2.2 if not s.get("foto") else 1.0), not est.get("plano"))
        x0 = max(x0, 0); y0 = max(y0, 0)
        f[y0:y0 + h, x0:x0 + w] = src[y0:y0 + h, x0:x0 + w]
    tx = est.get("texto")
    if tx:
        peso = s.get("peso", FUENTE)
        hz = _hz(W, H)
        U = _U(W, H)
        alto = est.get("alto", s.get("alto", 0.667)) * U
        px0 = 400
        ref = _tinta(_texto("H1", px0, peso, "#ffffff", 0))
        px = int(px0 * alto / (ref[3] - ref[1]))
        im = _texto(tx, px, peso, s.get("color", "#ffffff"), s.get("tracking", TRACK))
        cond = s.get("condensa")
        if cond is None:                       # condensa automática: la palabra más ancha del plano debe caber en `ancho` (0.85)
            if "_cond" not in s:
                peor = 1.0
                for e in s["estados"]:
                    if e.get("texto"):
                        a_ = e.get("alto", s.get("alto", 0.667)) * U
                        t_ = _tinta(_texto(e["texto"], int(px0 * a_ / (ref[3] - ref[1])), peso, "#ffffff", s.get("tracking", TRACK)))
                        peor = min(peor, s.get("ancho", 0.85) * W / max(t_[2] - t_[0], 1))
                s["_cond"] = peor
            cond = s["_cond"]
        if cond < 0.999 and not hz:            # vertical/cuadrado: la palabra se reduce entera (no se aplasta) hasta caber
            px = max(int(px * cond), 8); alto *= cond
            im = _texto(tx, px, peso, s.get("color", "#ffffff"), s.get("tracking", TRACK))
        elif cond < 0.999:
            im = cv2.resize(im, (max(int(im.shape[1] * cond), 1), im.shape[0]), interpolation=cv2.INTER_AREA)
        if s.get("suave", 1.2):                # el texto del reel tiene el borde ligeramente blando
            im = cv2.GaussianBlur(im, (0, 0), s.get("suave", 1.2) * U / 1080)
        x0, y0, x1, y1 = _tinta(im)
        # el centro vertical se mide sobre el alto de mayúscula: usa la línea base de la fuente
        asc = _linea_base(px, peso)
        base_y = est.get("y", 0.516) * H + alto / 2
        xi = est.get("x", 0.075) * W
        if not hz:                             # nunca se sale por la derecha: se recorre hacia dentro del área segura
            a = PE.area_segura(W, H)
            xi = max(min(xi, a[2] * W - (x1 - x0)), a[0] * W)
        _pon(f, im, xi - x0, base_y - asc - 4)
    return f

_GRIS = {}
def _gris(p, forma=None):
    """Mate en gris (cacheado), al tamaño de su foto."""
    key = (p, None if forma is None else forma[:2])
    if key not in _GRIS:
        m = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if m is None:
            raise SystemExit(f"bt: no pude abrir el mate {p}")
        if forma is not None and m.shape != tuple(forma[:2]):
            m = cv2.resize(m, (forma[1], forma[0]), interpolation=cv2.INTER_LINEAR)
        _GRIS[key] = m
    return _GRIS[key]

# ----------------------------------------------------------------------------- SHOT: recortes que entran con cada palabra
_REC = {}
def bt_recorte(R, s, i, k):
    """Fondo de plano azul, palabras enormes y, delante, recortes de una misma foto que entran uno por palabra.
    src · mates [{"mate": "src/a.png", "f": 0}, ...] (uno por persona u objeto, hechos con kit/mate_foto.py)
    · foto_caja [x, y, ancho] (fracciones de la ventana: esquina superior izquierda y ancho de la foto; el alto sale solo)
    · lineas [{"f", "texto", "x", "y" (línea base, frac. del alto de la ventana), "size"}] · size (em, frac. del lado corto)
    · caja [x0, y0, x1, y1] ventana sobre negro (por defecto a pantalla) · fondo "plano" | "#rrggbb" · deriva (del plano, frac. ancho)
    · franja [x, ancho]: el plano azul solo en esa franja, lo demás negro (el azul a cuadro lleno cansa después de medio segundo)
    · entra {"dy": 0.10, "cuadros": 5} · empuje [1.0, 1.04] · sombra 0–1 · look_foto."""
    W, H = R.W, R.H
    c = s.get("caja", [0, 0, 1, 1])
    X0, Y0, X1, Y1 = int(c[0] * W), int(c[1] * H), int(c[2] * W), int(c[3] * H)
    w, h = X1 - X0, Y1 - Y0
    U = _U(W, H)
    p = i / max(s["dur"] - 1, 1)
    em = s.get("empuje", [1.0, 1.04]); z = em[0] + (em[1] - em[0]) * p
    fo = s.get("fondo", "plano")
    if fo == "plano":
        key = ("fondo", w, h, s.get("seed", 2))
        if key not in _REC:
            _REC[key] = _recorte_plano(int(w * 1.12), int(h * 1.12), s.get("seed", 2), "azul", s.get("zoom_plano", 1.7), False)
        b = _REC[key]; d = int(s.get("deriva", 0.03) * w * p)
        im = b[int(h * .05):int(h * .05) + h, d:d + w].copy()
        v = s.get("vela", 0.45)                  # baja el contraste de las líneas para que mande la palabra
        im = cv2.addWeighted(im, 1 - v, np.full_like(im, PE.hex2bgr(AZUL)), v, 0)
        if s.get("franja"):                      # [x, ancho]: el azul solo en una franja; lo demás, negro (como en el reel)
            xa, xb = int(s["franja"][0] * w), int((s["franja"][0] + s["franja"][1]) * w)
            im[:, :max(xa, 0)] = PE.hex2bgr(NEGRO); im[:, xb:] = PE.hex2bgr(NEGRO)
    else:
        im = np.full((h, w, 3), PE.hex2bgr(fo), np.uint8)
    for l in s.get("lineas", []):
        if l["f"] <= i:
            px = l.get("size", s.get("size", 0.25)) * U
            _renglones(im, [l["texto"]], l["x"] * w, l["y"] * h, px, 0, s.get("peso"), l.get("color", s.get("color", "#ffffff")),
                       s.get("tracking", TRACK), suave=s.get("suave", 0.8) * U / 1080)
    fx, fy, fw = s.get("foto_caja", [0.1, 0.1, 0.8])
    key = (_path(R, s["src"]), w, fw, str(s.get("look_foto")), tuple(m["mate"] for m in s["mates"]))
    if key not in _REC:
        src = _fuente_cuadro(R, s["src"]); an = int(fw * w * 1.05); al = int(an * src.shape[0] / src.shape[1])
        it = cv2.INTER_AREA if an < src.shape[1] else cv2.INTER_CUBIC
        _REC[key] = (_look(cv2.resize(src, (an, al), interpolation=it), s.get("look_foto")),
                     [cv2.resize(_gris(_path(R, m["mate"])), (an, al), interpolation=it) for m in s["mates"]])
    foto, mates = _REC[key]
    en = s.get("entra", {"dy": 0.10, "cuadros": 5})
    esc = fw * w / foto.shape[1] * z
    ox, oy = (fx + fw / 2) * w - foto.shape[1] / 2 * esc, fy * h - (z - 1) * h * .25
    for m, mt in zip(s["mates"], mates):
        lf = i - m["f"]
        if lf < 0:
            continue
        q = _ease("out", (lf + 1) / max(en.get("cuadros", 5), 1))
        M = np.float32([[esc, 0, ox], [0, esc, oy + en.get("dy", 0.10) * h * (1 - q)]])
        f1 = cv2.warpAffine(foto, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m1 = cv2.warpAffine(mt, M, (w, h), flags=cv2.INTER_LINEAR)
        so = s.get("sombra", 0.55)
        if so:                                   # sombra difusa a 1/4: despega el recorte del plano y de la palabra
            sh = cv2.GaussianBlur(cv2.resize(m1, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 7 * U / 1080)
            sh = cv2.warpAffine(sh, np.float32([[1, 0, 4 * U / 1080], [0, 1, 5 * U / 1080]]), (w // 4, h // 4))
            im = _mix(np.full_like(im, PE.hex2bgr("#04103f")), im, cv2.convertScaleAbs(cv2.resize(sh, (w, h)), alpha=so))
        im = _mix(f1, im, m1)
    if (w, h) == (W, H):
        return im
    f = np.full((H, W, 3), PE.hex2bgr(NEGRO), np.uint8)
    f[Y0:Y1, X0:X1] = im
    return f

# ----------------------------------------------------------------------------- SHOT: texto detrás del sujeto
def bt_detras(R, s, i, k):
    """Foto/video en ventana sobre negro; palabras enormes apiladas que entran en seco y quedan DETRÁS de la persona.
    caja [x0, y0, x1, y1] (medida 0.081, 0, 0.917, 1) · lineas [{"f": 4, "texto": "con"}, ...] · size (em, frac. alto; medido 0.368)
    · paso (interlínea, medido 0.275) · x (borde izq., medido 0.135) · y0 (línea base del 1er renglón, medido 0.354)
    · mascara: "persona" | "ninguna" | ruta a PNG · empuje [1.0, 1.03] (escala de la imagen en la ventana)."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", NEGRO)), np.uint8)
    cx0, cy0, cx1, cy1 = s.get("caja", [0.081, 0.0, 0.917, 1.0])
    x0, y0, x1, y1 = int(cx0 * W), int(cy0 * H), int(cx1 * W), int(cy1 * H)
    w, h = x1 - x0, y1 - y0
    p = i / max(s["dur"] - 1, 1)
    em = s.get("empuje", [1.0, 1.0])
    t = s.get("in", 0) + i / R.fps * s.get("speed", 1.0)
    src = _fuente_cuadro(R, s["src"], t)
    rc = s.get("recorte", [0.5, 0.5, 1.0])
    img = _look(_cover(src, w, h, rc[0], rc[1], rc[2] * (em[0] + (em[1] - em[0]) * p)), s.get("look_foto"))
    capa = img.copy()
    U = _U(W, H)
    px = s.get("size", 0.368) * U
    lineas = [l["texto"] if l["f"] <= i else "" for l in s.get("lineas", [])]
    xt = s.get("x", 0.135) * W
    kf = _cabe(W, H, [l["texto"] for l in s.get("lineas", [])], px, s.get("peso"), s.get("tracking", TRACK), xt, x1 - (xt - x0))
    _renglones(capa, lineas, xt - x0, s.get("y0", 0.354) * H - y0 - (1 - kf) * px * .7, px * kf, s.get("paso", 0.275) * U * kf,
               s.get("peso"), s.get("color", "#ffffff"), s.get("tracking", TRACK), suave=s.get("suave", 1.0) * U / 1080)
    modo = s.get("mascara", "persona")
    if modo == "persona":
        m = persona(img, (s["src"], round(t, 3), w, h, tuple(rc)), s.get("umbral", 0.4))
        if s.get("encoge"):                    # px: recorta el borde de la máscara para que el texto no "muerda" el pelo
            m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s["encoge"] * 2 + 1,) * 2))
        capa = _mix(img, capa, m)
    elif modo != "ninguna":
        m = _cover(_gris(_path(R, modo), src.shape), w, h, rc[0], rc[1], rc[2] * (em[0] + (em[1] - em[0]) * p))   # mismo encuadre que la foto
        capa = _mix(img, capa, m)
    f[y0:y1, x0:x1] = capa
    return f

_VELO = {}
def _velo(im, v):
    """Sombra en degradado que nace en un lado de la foto, para que el texto blanco se lea sobre zonas claras.
    velo {"lado": "abajo" | "arriba" | "izq" | "der", "hasta": 0.5 (frac. que cubre), "fuerza": 0.7}"""
    if not v:
        return im
    h, w = im.shape[:2]
    lado, hasta, fz = v.get("lado", "abajo"), v.get("hasta", 0.5), v.get("fuerza", 0.7)
    key = (w, h, lado, hasta, fz)
    if key not in _VELO:
        n = h if lado in ("abajo", "arriba") else w
        t = np.clip(1 - np.linspace(0, 1, n) / max(hasta, .01), 0, 1)
        t = t * t * (3 - 2 * t)
        if lado in ("abajo", "der"):
            t = t[::-1]
        g = (255 * (1 - fz * t)).astype(np.uint8)
        _VELO[key] = cv2.merge([np.repeat(g[:, None], w, 1) if n == h and lado in ("abajo", "arriba") else np.repeat(g[None], h, 0)] * 3)
    return cv2.multiply(im, _VELO[key], scale=1 / 255.0)

# ----------------------------------------------------------------------------- SHOT: foto flotante
def bt_foto(R, s, i, k):
    """Foto o video flotando en marco sobre negro.
    caja [x, y, w, h] (frac.; medida 0.183, 0.126, 0.629, 0.748) · rz (grados, medido −0.6..0.8) · radio (px a 1080, 10)
    · entra {"tipo": "desliza", "dx": −0.59 (desde dónde, frac. ancho), "cuadros": 24, "curva": "linear"} (medido: 55 px/cuadro, lineal)
      o {"tipo": "escala", "s0": 0.9, "cuadros": 6, "curva": "out"}; sin "entra" = corte seco (lo normal en el reel)
    · pantalla true = a cuadro completo; foco {"x": 0.5, "w": 0.2, "blur": 14} desenfoca los lados (deja nítido al sujeto)
    · velo {"lado": "abajo", "hasta": 0.5, "fuerza": 0.7}: sombra en degradado bajo el texto
    · borde: tono cálido del canto de la foto · sombra 0–1."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", NEGRO)), np.uint8)
    p = i / max(s["dur"] - 1, 1)
    t = s.get("in", 0) + i / R.fps * s.get("speed", 1.0)
    src = _fuente_cuadro(R, s["src"], t)
    em = s.get("empuje", [1.0, 1.0])
    rc = s.get("recorte", [0.5, 0.5, 1.0])
    z = rc[2] * (em[0] + (em[1] - em[0]) * p)
    if s.get("pantalla"):
        img = _look(_cover(src, W, H, rc[0], rc[1], z), s.get("look_foto"))
        fo = s.get("foco")
        if fo:
            bl = cv2.GaussianBlur(img, (0, 0), fo.get("blur", 14) * _U(W, H) / 1080)
            m = np.zeros((H, W), np.uint8)
            xa, xb = int((fo["x"] - fo["w"] / 2) * W), int((fo["x"] + fo["w"] / 2) * W)
            m[:, max(xa, 0):xb] = 255
            m = cv2.GaussianBlur(m, (0, 0), fo.get("pluma", 60) * _U(W, H) / 1080)
            img = _mix(img, bl, m)
        return _velo(img, s.get("velo"))
    # marco por defecto: el medido en 16:9; en 9:16 uno apaisado arriba (deja sitio al bloque debajo); en 1:1 centrado
    bx, by, bw, bh = s.get("caja") or {"h": [0.183, 0.126, 0.629, 0.748], "v": [0.08, 0.15, 0.84, 0.42]}.get(PE.fmt(W, H), [0.14, 0.1, 0.72, 0.6])
    w, h = int(bw * W), int(bh * H)
    img = _look(_cover(src, w, h, rc[0], rc[1], z), s.get("look_foto")).copy()
    img = _velo(img, s.get("velo"))
    u = _U(W, H) / 1080
    if s.get("borde", True):                   # canto cálido tenue de foto impresa + viñeta interior
        cv2.rectangle(img, (0, 0), (w - 1, h - 1), PE.hex2bgr(s.get("borde_color", "#e9d9c2")), max(int(3 * u), 1))
    m = _rrect_mask(w, h, s.get("radio", 10) * u)
    m = cv2.GaussianBlur(m, (0, 0), 1.2 * u)
    dx, sc, al = 0.0, 1.0, 255
    en = s.get("entra")
    if en:
        q = _ease(en.get("curva", "linear"), (i + 1) / max(en.get("cuadros", 24), 1))
        if en.get("tipo", "desliza") == "desliza":
            dx = en.get("dx", -0.59) * (1 - q)
            dy = en.get("dy", 0.0) * (1 - q)
        else:
            sc = en.get("s0", 0.9) + (1 - en.get("s0", 0.9)) * q; dy = 0.0
            al = int(255 * min(q * 2, 1))
    else:
        dy = 0.0
    # compone la foto en una capa del tamaño del cuadro y la gira/escala con una sola transformación
    capa = np.zeros((H, W, 3), np.uint8); mk = np.zeros((H, W), np.uint8)
    X0, Y0 = int(bx * W), int(by * H)
    capa[Y0:Y0 + h, X0:X0 + w] = img[:min(h, H - Y0), :min(w, W - X0)]
    mk[Y0:Y0 + h, X0:X0 + w] = m[:min(h, H - Y0), :min(w, W - X0)]
    M = cv2.getRotationMatrix2D((X0 + w / 2, Y0 + h / 2), s.get("rz", 0.0), sc)
    M[0, 2] += dx * W; M[1, 2] += dy * H
    capa = cv2.warpAffine(capa, M, (W, H), flags=cv2.INTER_LINEAR)
    mk = cv2.warpAffine(mk, M, (W, H), flags=cv2.INTER_LINEAR)
    if al < 255:
        mk = cv2.convertScaleAbs(mk, alpha=al / 255.0)
    if s.get("sombra", 0):
        sh = cv2.GaussianBlur(mk, (0, 0), 28 * u)
        sh = cv2.warpAffine(sh, np.float32([[1, 0, 0], [0, 1, 14 * u]]), (W, H))
        luz = np.full((H, W, 3), 26, np.uint8)       # sobre negro la "sombra" se lee como un halo gris muy tenue
        f = _mix(luz, f, cv2.convertScaleAbs(sh, alpha=s["sombra"]))
    return _mix(capa, f, mk)

# ----------------------------------------------------------------------------- SHOT: barra de carga retro
_PIX = {  # fuente de píxeles 5x7 mínima (solo lo que usa la barra)
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"], "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"], "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"], "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"], "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"], "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"], "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"], "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"], "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"], "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"], "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    " ": ["00000"] * 7,
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"], "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"], "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["10010", "10010", "10010", "11111", "00010", "00010", "00010"], "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"], "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"], "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
}
def _pixtexto(frame, txt, cx, cy, celda, color, esp=2):
    n = len(txt)
    ancho = n * 5 * celda + (n - 1) * esp * celda
    x = int(cx - ancho / 2); y = int(cy - 3.5 * celda)
    for ch in txt:
        g = _PIX.get(ch.upper(), _PIX[" "])
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "1":
                    cv2.rectangle(frame, (x + c * celda, y + r * celda), (x + (c + 1) * celda - 1, y + (r + 1) * celda - 1), color, -1)
        x += (5 + esp) * celda

_CIELO = {}
def cielo(W, H, seed=3):
    """Cielo azul con nubes (ruido por octavas) y una loma de árboles abajo: fondo por código para la barra."""
    key = (W, H, seed)
    if key in _CIELO:
        return _CIELO[key]
    rng = np.random.RandomState(seed)
    acc = np.zeros((H // 4, W // 4), np.float32)
    for o, amp in ((6, 1.0), (12, .5), (24, .25), (48, .12)):
        n = rng.rand(o * H // W + 2, o + 2).astype(np.float32)
        acc += amp * cv2.resize(n, (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    nub = np.clip((acc - .5) / .22, 0, 1)
    nub = cv2.resize(nub, (W, H), interpolation=cv2.INTER_CUBIC)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    az = np.zeros((H, W, 3), np.float32)
    az[..., 0] = 235 - 40 * yy; az[..., 1] = 140 + 50 * yy; az[..., 2] = 40 + 60 * yy       # BGR: azul de 1x a horizonte
    bl = np.zeros_like(az); sombra = cv2.GaussianBlur(nub, (0, 0), 30)
    bl[..., 0] = 255 - 45 * sombra; bl[..., 1] = 255 - 55 * sombra; bl[..., 2] = 255 - 60 * sombra
    im = az * (1 - nub[..., None]) + bl * nub[..., None]
    im = np.clip(im, 0, 255).astype(np.uint8)
    # loma de árboles
    xs = np.arange(W)
    top = (H * (.80 - .10 * np.exp(-((xs - W * .46) / (W * .26)) ** 2)) + 10 * np.sin(xs / 37.0) + 6 * np.sin(xs / 11.0)).astype(np.int32)
    tex = (rng.rand(H // 6, W // 6) * 255).astype(np.uint8)
    tex = cv2.resize(tex, (W, H), interpolation=cv2.INTER_CUBIC)
    verde = cv2.merge([cv2.convertScaleAbs(tex, alpha=.10, beta=14), cv2.convertScaleAbs(tex, alpha=.32, beta=52), cv2.convertScaleAbs(tex, alpha=.16, beta=22)])
    m = np.zeros((H, W), np.uint8)
    pts = np.concatenate([np.stack([xs, top], 1), [[W, H], [0, H]]]).astype(np.int32)
    cv2.fillPoly(m, [pts], 255)
    m = cv2.GaussianBlur(m, (0, 0), 3)
    im = _mix(verde, im, m)
    im[int(H * .965):] = (40, 150, 215)        # franja de pasto seco al pie
    im[int(H * .93):] = cv2.GaussianBlur(im[int(H * .93):], (0, 0), 6)
    _CIELO[key] = im
    return im

def bt_carga(R, s, i, k):
    """Barra de carga pixelada. Medido: barra 0.175–0.825 del ancho, 0.39–0.61 del alto, celda 24 px (a 1080), sube ~10.8 %
    cada 2 cuadros (0, 11, 22, 32, 43, 54, 65, 76, 87 en 18 cuadros), rótulo arriba con puntos que se suman, porcentaje abajo,
    empuje lento del fondo 1 → 1.06. texto "CARGANDO" · color "#3a2416" · paso 2 · por_paso 10.8 · src (opcional)."""
    W, H = R.W, R.H
    p = i / max(s["dur"] - 1, 1)
    base = _fuente_cuadro(R, s["src"], s.get("in", 0) + i / R.fps) if s.get("src") else cielo(W, H, s.get("seed", 3))
    em = s.get("empuje", [1.0, 1.06])
    f = _cover(base, W, H, .5, .45, em[0] + (em[1] - em[0]) * p).copy()
    paso = s.get("paso", 2)
    n = i // paso
    pct = min(s.get("desde", 0) + n * s.get("por_paso", 10.8), 100)
    c = max(int(round(24 * _U(W, H) / 1080 * s.get("escala", 1.0))), 2)
    col = PE.hex2bgr(s.get("color", "#3a2416"))
    if _hz(W, H):
        x0, x1 = int(.175 * W) // c * c, int(.825 * W) // c * c
        y0, y1 = int(.39 * H) // c * c, int(.61 * H) // c * c
        yr, yp = .30 * H, .70 * H
    else:                                      # vertical/cuadrado: barra de 0.10 a 0.90 del ancho, misma celda y mismo alto en px
        U = _U(W, H); yc = s.get("y", 0.45) * H
        x0, x1 = int(.10 * W) // c * c, int(.90 * W) // c * c
        y0, y1 = int(yc - .11 * U) // c * c, int(yc + .11 * U) // c * c
        yr, yp = yc - .20 * U, yc + .20 * U
    # contorno escalonado (esquinas a 45° en 2 escalones)
    cv2.rectangle(f, (x0 + c, y0), (x1 - c, y0 + c - 1), col, -1); cv2.rectangle(f, (x0 + c, y1 - c), (x1 - c, y1 - 1), col, -1)
    for xx in (x0, x1 - c):
        cv2.rectangle(f, (xx, y0 + c), (xx + c - 1, y1 - c - 1), col, -1)
    for xx in (x0 - c, x1):
        cv2.rectangle(f, (xx, y0 + 2 * c), (xx + c - 1, y1 - 2 * c - 1), col, -1)
    # segmentos: medio ancho de celda cada uno, con hueco igual
    seg, hueco = max(int(c * 1.2), 2), max(int(c * 1.1), 2)
    xa, xb = x0 + 2 * c, x1 - 2 * c
    total = (xb - xa + hueco) // (seg + hueco)
    for j in range(int(round(total * pct / 100))):
        xs_ = xa + j * (seg + hueco)
        cv2.rectangle(f, (xs_, y0 + 2 * c), (xs_ + seg - 1, y1 - 2 * c - 1), col, -1)
    puntos = "." * min(1 + n // max(s.get("cada_punto", 3), 1), 3)
    _pixtexto(f, s.get("texto", "CARGANDO") + puntos, W / 2, yr, max(int(c * .4), 2), col, 2)
    _pixtexto(f, f"{int(pct)}%", W / 2, yp, max(int(c * .33), 2), PE.hex2bgr(s.get("color_pct", "#d9c8f0")), 2)
    return f

# ----------------------------------------------------------------------------- SHOT: sitio web antiguo
_PAG = {}
_PALABRAS = ["modelos", "datos", "curso", "taller", "nivel", "guía", "práctica", "notas", "clase", "fotos", "enlaces", "avisos", "libros", "ideas"]
def pagina(w, h, seed=1, estilo="tienda", titulo="mi primera página", acento="#1f4fa8", secciones=None, fotos=None, zoom=1.0):
    """Página web de los noventa dibujada por código (sin marcas): cabecera con degradado, menú de enlaces azules subrayados,
    fichas con foto, texto y precio o fecha. estilos: tienda | portal | panel.
    secciones: [{"titulo", "renglones": [...], "nota"}] con tu propio texto (sin ellas: palabras de relleno)
    · fotos: lista de imágenes BGR para las fichas (sin ellas: formas de color)
    · zoom: letra y fotos más grandes; el acomodo se ajusta al ancho que queda (sin menú y a una columna si no cabe)."""
    key = (w, h, seed, estilo, titulo, acento, json.dumps(secciones, ensure_ascii=False), len(fotos or []), zoom)
    if key in _PAG:
        return _PAG[key]
    rnd = random.Random(seed)
    A = 1920 / zoom                              # ancho de la página en unidades de diseño
    u = w / A
    ac = tuple(PE.hex2bgr(acento)[::-1])
    gr = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    base = np.full((h, w, 3), 252, np.uint8)
    hh = int(150 * u)
    base[:hh] = (np.array(ac, np.float32)[None, None] * (1 - gr) + 236 * gr).astype(np.uint8)
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    AZ, GR, NG = (20, 40, 190), (96, 96, 96), (30, 30, 30)
    def t(txt, x, y, px, col=NG, f="fonts/sis/DejaVuSans.ttf", sub=False):
        ft = PE.font(f, max(int(px * u), 6))
        d.text((int(x * u), int(y * u)), txt, font=ft, fill=col)
        if sub:
            b_ = d.textbbox((int(x * u), int(y * u)), txt, font=ft)
            d.line([(b_[0], b_[3] + int(3 * u)), (b_[2], b_[3] + int(3 * u))], fill=col, width=max(int(2 * u), 1))
    def rect(x, y, x1, y1, col, borde=None, g=1):
        d.rectangle([int(x * u), int(y * u), int(x1 * u), int(y1 * u)], fill=col, outline=borde, width=max(int(g * u), 1))
    def foto(n, x, y, an, al):
        if fotos:
            f = _cover(fotos[n % len(fotos)], int(an * u), int(al * u), .5, .4)
            im.paste(Image.fromarray(f[..., ::-1]), (int(x * u), int(y * u)))
        else:
            rect(x, y, x + an, y + al, rnd.choice([(190, 40, 40), (30, 70, 150), (40, 120, 40), (205, 140, 30)]))
        rect(x, y, x + an, y + al, None, (120, 120, 120), 3)
    def frase(n):
        return " ".join(rnd.choice(_PALABRAS) for _ in range(n)).capitalize()
    sec = list(secciones or [])
    def dato(n, reng=4, largo=4):
        if n < len(sec):
            q = sec[n]; return q.get("titulo", ""), q.get("renglones", []), q.get("nota", "")
        return frase(2), [frase(rnd.randint(largo - 1, largo + 1)) for _ in range(reng)], f"{rnd.choice([12, 48, 99, 149])} visitas"
    alto = h / u
    t(titulo, 60, 34, 66, (255, 255, 255), "fonts/sis/LiberationSerif-Regular.ttf")
    rect(0, 150, A, 158, ac)
    if estilo == "portal":
        cols = max(int(round(A / 600)), 1); an = (A - 40) / cols
        y, n = 190, 0
        while y < alto:
            for c_ in range(cols):
                x = 30 + c_ * an
                tt, rr, nota = dato(n)
                rect(x, y, x + an - 20, y + 62, rnd.choice([(190, 220, 250), (215, 240, 210), (250, 225, 190), (240, 214, 240)]), (150, 150, 150), 2)
                t(tt, x + 16, y + 12, 32, ac)
                foto(n, x, y + 80, 230, 190)
                for r, ln in enumerate(rr[:4]):
                    t(ln, x + 250, y + 84 + r * 46, 27, AZ, sub=True)
                t(nota, x, y + 284, 26, (190, 30, 30))
                n += 1
            y += 360
    elif estilo == "panel":
        x0 = 440 if A > 1500 else 40
        if x0 > 100:
            rect(0, 158, 400, alto, (44, 52, 78))
            for r in range(12):
                t(frase(1), 44, 200 + r * 78, 34, (225, 230, 240))
        xc = x0 + (A - 40 - x0) * .42
        y, n = 200, 0
        while y < alto:
            tt, rr, nota = dato(n)
            rect(x0, y, A - 40, y + 330, (238, 241, 246), (170, 176, 188), 2)
            rect(x0, y, A - 40, y + 60, ac)
            t(tt, x0 + 22, y + 10, 34, (255, 255, 255))
            for r, ln in enumerate(rr[:3]):
                t(ln, x0 + 30, y + 92 + r * 74, 32)
                rect(xc, y + 84 + r * 74, A - 80, y + 138 + r * 74, (255, 255, 255), (130, 130, 130), 3)
                if n < len(sec) and r < len(sec[n].get("campos", [])):
                    t(sec[n]["campos"][r], xc + 16, y + 92 + r * 74, 32, GR)
            y += 366; n += 1
    else:
        x0 = 450 if A > 1400 else 50
        if x0 > 100:
            for r in range(9):
                t(frase(1), 70, 230 + r * 74, 34, AZ, sub=True)
            d.line([(int(400 * u), int(200 * u)), (int(400 * u), h)], fill=(205, 205, 205), width=max(int(3 * u), 1))
        junto = A - x0 > 1000                    # texto junto a la foto; si no cabe, debajo
        y, n = 200, 0
        while y < alto:
            tt, rr, nota = dato(n)
            t(tt, x0, y, 46, ac, "fonts/sis/LiberationSerif-Regular.ttf")
            d.line([(int(x0 * u), int((y + 64) * u)), (int((A - 60) * u), int((y + 64) * u))], fill=(190, 190, 190), width=max(int(2 * u), 1))
            fa, fh = (560, 400) if junto else (A - x0 - 60, (A - x0 - 60) * .62)
            foto(n, x0, y + 92, fa, fh)
            tx, ty = (x0 + 600, y + 100) if junto else (x0, y + 112 + fh)
            for r, ln in enumerate(rr[:5]):
                t(ln, tx, ty + r * 56, 34)
            t(nota, tx, ty + 12 + min(len(rr), 5) * 56, 40, (200, 24, 40))
            if junto:
                t("Leer más...", tx, y + 440, 32, AZ, sub=True)
            y += 560 if junto else 230 + fh + min(len(rr), 5) * 56
            n += 1
    out = np.array(im)[..., ::-1].copy()
    _PAG[key] = out
    return out

def bt_sitio(R, s, i, k):
    """Sitio web antiguo. Sin "caja": a pantalla con desplazamiento lento (medido ≈ 0.0011 del alto por cuadro hacia arriba,
    empuje 1.0 → 1.02) y borde izquierdo desenfocado. Con caja [x, y, w, h]: ventana estática sobre negro (corte seco).
    src: captura propia (opcional; si no, página por código con estilo/titulo/acento/seed y tu contenido en `secciones` y `fotos`:
    ["src/a.jpg", {"src", "foco": [x, y], "zoom"}]) · scroll · alto_pagina (en pantallas)
    · zoom_pagina (1.25 a pantalla, 1.7 en ventana; 1.9 a pantalla en 9:16)."""
    def _fotos():
        o = []
        for q in s.get("fotos", []):
            q = {"src": q} if isinstance(q, str) else q
            c = q.get("foco", [.5, .5])
            o.append(_look(_cover(_fuente_cuadro(R, q["src"]), 640, 460, c[0], c[1], q.get("zoom", 1.0)), q.get("look")))
        return o
    W, H = R.W, R.H
    p = i / max(s["dur"] - 1, 1)
    caja = s.get("caja")
    w, h = (int(caja[2] * W), int(caja[3] * H)) if caja else (W, H)
    if s.get("src"):
        pg = _fuente_cuadro(R, s["src"])
        pg = cv2.resize(pg, (w, int(pg.shape[0] * w / pg.shape[1])), interpolation=cv2.INTER_AREA)
        if pg.shape[0] < h:
            pg = cv2.copyMakeBorder(pg, 0, h - pg.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(252, 252, 252))
    else:
        zp = s.get("zoom_pagina", 1.7 if caja else 1.25)      # letra más grande sin perder nitidez; el acomodo se ajusta
        key = ("pg", w, h, zp, s.get("seed", 1), s.get("estilo", "tienda"), s.get("titulo"), s.get("acento"), str(s.get("secciones")), str(s.get("fotos")))
        if key not in _PAG:
            _PAG[key] = pagina(w, int(h * s.get("alto_pagina", 1.6)), s.get("seed", 1), s.get("estilo", "tienda"), s.get("titulo", "mi primera página"),
                               s.get("acento", "#1f4fa8"), s.get("secciones"), _fotos(), zp)
        pg = _PAG[key]
    y = int(min(max(s.get("y_ini", 0.0) * h + s.get("scroll", 0.0011) * h * i, 0), pg.shape[0] - h))
    vis = pg[y:y + h]
    em = s.get("empuje", [1.0, 1.02] if not caja else [1.0, 1.0])
    z = em[0] + (em[1] - em[0]) * p
    if z != 1.0:
        vis = _cover(vis, w, h, .5, .5, z)
    if not caja:
        vis = vis.copy()
        d = s.get("desenfoque_izq", 0.16)       # el reel desenfoca la columna izquierda (profundidad de campo falsa)
        if d:
            bl = cv2.GaussianBlur(vis, (0, 0), 7 * _U(W, H) / 1080)
            m = np.zeros((H, W), np.uint8); m[:, int(d * W):] = 255
            m = cv2.GaussianBlur(m, (0, 0), 50 * _U(W, H) / 1080)
            vis = _mix(vis, bl, m)
        return vis
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", NEGRO)), np.uint8)
    X0, Y0 = int(caja[0] * W), int(caja[1] * H)
    f[Y0:Y0 + h, X0:X0 + w] = vis[:H - Y0, :W - X0]
    return f

# ----------------------------------------------------------------------------- SHOT: logotipo genérico
def _logo(size, color="#ff7a1a", forma="chispa"):
    """Logotipo propio sin marca: cuadro redondeado con una chispa de 4 puntas (o "nodo": tres puntos unidos)."""
    S = int(size)
    im = np.zeros((S, S, 4), np.uint8)
    m = _rrect_mask(S, S, int(S * .22))
    col = PE.hex2bgr(color)
    im[..., :3] = col
    osc = tuple(int(c * .72) for c in col)      # cara lateral más oscura: da volumen como el original
    pts = np.array([[int(S * .62), 0], [S, 0], [S, S], [int(S * .78), S]], np.int32)
    lado = np.zeros((S, S), np.uint8); cv2.fillPoly(lado, [pts], 255, cv2.LINE_AA)
    im[..., :3] = _mix(np.full((S, S, 3), osc, np.uint8), im[..., :3].copy(), lado)
    im[..., 3] = m
    c = S // 2
    if forma == "nodo":
        P = [(int(S * .30), int(S * .68)), (int(S * .50), int(S * .30)), (int(S * .70), int(S * .68))]
        for a, b in ((0, 1), (1, 2), (0, 2)):
            cv2.line(im, P[a], P[b], (255, 255, 255, 255), int(S * .05), cv2.LINE_AA)
        for q in P:
            cv2.circle(im, q, int(S * .085), (255, 255, 255, 255), -1, cv2.LINE_AA)
    else:
        R1, R2 = S * .34, S * .09
        pts = []
        for j in range(8):
            ang = math.pi / 4 * j - math.pi / 2
            r = R1 if j % 2 == 0 else R2
            pts.append([c + r * math.cos(ang), c + r * math.sin(ang)])
        cv2.fillPoly(im, [np.array(pts, np.int32)], (255, 255, 255, 255), cv2.LINE_AA)
    return im

def bt_logo(R, s, i, k):
    """Logotipo genérico sobre blanco (#fbfbfd medido) con empuje lento 1.0 → 1.05 (lineal, toda la toma).
    x, y (centro, medido 0.50, 0.50) · alto (medido 0.80) · color · forma "chispa" | "nodo" · src (PNG propio con alfa, opcional)."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#fbfbfd")), np.uint8)
    p = i / max(s["dur"] - 1, 1)
    em = s.get("empuje", [1.0, 1.05])
    S = int(s.get("alto", 0.80) * _U(W, H) * (em[0] + (em[1] - em[0]) * p))
    if s.get("src"):
        lg = cv2.imread(_path(R, s["src"]), cv2.IMREAD_UNCHANGED)
        lg = cv2.resize(lg, (int(lg.shape[1] * S / lg.shape[0]), S), interpolation=cv2.INTER_AREA)
    else:
        big = _logo(900, s.get("color", "#ff7a1a"), s.get("forma", "chispa"))
        lg = cv2.resize(big, (S, S), interpolation=cv2.INTER_AREA)
    PE.blit(f, lg, s.get("x", 0.5) * W, s.get("y", 0.5) * H)
    return f

# ----------------------------------------------------------------------------- SHOT: mano filmada con tu imagen en la pantalla
def _cuadro_azul(m):
    """Las cuatro esquinas de la pantalla azul (sup. izq., sup. der., inf. der., inf. izq.) según cómo está girado el celular."""
    cs = cv2.findContours(cv2.threshold(m, 128, 255, cv2.THRESH_BINARY)[1], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[-2]
    if not cs:
        return None
    b = cv2.boxPoints(cv2.minAreaRect(cv2.convexHull(max(cs, key=cv2.contourArea))))
    b = b[np.argsort(b[:, 1])]                       # el celular va parado: dos puntos arriba y dos abajo
    a, c = b[:2][np.argsort(b[:2, 0])], b[2:][np.argsort(b[2:, 0])]
    return np.float32([a[0], a[1], c[1], c[0]])

def bt_croma(R, s, i, k):
    """Persona u objeto filmado sobre verde, con pantalla azul: el verde se vuelve `fondo` y en la pantalla va tu foto o video.
    src · in · speed · flip · fondo ("#fbfbfd") · alto (del cuadro filmado, frac. del lado corto) · x, y (dónde cae `ancla`)
    · ancla [x, y] (punto de la toma, frac.) · empuje [1.0, 1.05]
    · pantalla {"src", "in", "speed", "recorte": [cx, cy, zoom], "look_foto", "brillo": 1.0}."""
    W, H = R.W, R.H
    t = s.get("in", 0) + i / R.fps * s.get("speed", 1.0)
    v = _fuente_cuadro(R, s["src"], t)
    if s.get("flip"):
        v = cv2.flip(v, 1)
    b, g, r = cv2.split(v)
    verde = cv2.subtract(g, cv2.max(b, r)); azul = cv2.subtract(b, cv2.max(g, r))
    mv = cv2.GaussianBlur(cv2.convertScaleAbs(cv2.subtract(verde, s.get("corte_verde", 16)), alpha=s.get("gana_verde", 6)), (0, 0), 1.1)
    ma = cv2.GaussianBlur(cv2.convertScaleAbs(cv2.subtract(azul, s.get("corte_azul", 50)), alpha=5), (0, 0), .9)
    g2 = cv2.min(g, cv2.max(b, r))                   # quita el reflejo verde de la piel y del canto
    b2 = cv2.min(b, cv2.addWeighted(cv2.max(g2, r), 1, r, .06, 6))
    im = cv2.merge([b2, g2, r])
    pa = s.get("pantalla")
    q = _cuadro_azul(ma) if pa else None
    if q is not None:
        lado = lambda u, w_: float(np.hypot(*(q[u] - q[w_])))
        an, al = max(int((lado(0, 1) + lado(3, 2)) / 2), 8), max(int((lado(0, 3) + lado(1, 2)) / 2), 8)
        dentro = _look(_cover(_fuente_cuadro(R, pa["src"], pa.get("in", 0) + i / R.fps * pa.get("speed", 1.0)), an, al,
                              *(pa.get("recorte", [.5, .5, 1.0]))), pa.get("look_foto"))
        if pa.get("brillo", 1) != 1:
            dentro = cv2.convertScaleAbs(dentro, alpha=pa["brillo"])
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [an, 0], [an, al], [0, al]]), q)
        im = _mix(cv2.warpPerspective(dentro, M, (v.shape[1], v.shape[0]), borderMode=cv2.BORDER_REPLICATE), im, ma)
    p = i / max(s["dur"] - 1, 1)
    em = s.get("empuje", [1.0, 1.05])
    esc = s.get("alto", 1.0) * _U(W, H) / v.shape[0] * (em[0] + (em[1] - em[0]) * p)
    ax, ay = s.get("ancla", [.5, .5])
    M = np.float32([[esc, 0, s.get("x", .5) * W - ax * v.shape[1] * esc], [0, esc, s.get("y", .5) * H - ay * v.shape[0] * esc]])
    fig = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if esc < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # fuera de la toma manda el fondo; el brazo sigue hasta la orilla por la que entra
    mk = cv2.warpAffine(cv2.bitwise_not(mv), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if s.get("sigue") else cv2.BORDER_CONSTANT)
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#fbfbfd")), np.uint8)
    so = s.get("sombra", .16)
    if so:                                           # sombra blanda en el fondo: la mano deja de verse pegada
        u = _U(W, H) / 1080
        sh = cv2.GaussianBlur(cv2.resize(mk, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 12 * u)
        sh = cv2.warpAffine(sh, np.float32([[1, 0, 5 * u], [0, 1, 9 * u]]), (W // 4, H // 4))
        f = _mix(np.zeros_like(f), f, cv2.convertScaleAbs(cv2.resize(sh, (W, H)), alpha=so))
    return _mix(fig, f, mk)

# ----------------------------------------------------------------------------- cursor
def _cursor_img(tipo, alto):
    S = 200
    im = np.zeros((S, S, 4), np.uint8)
    if tipo == "mano":
        cuerpo = np.zeros((S, S), np.uint8)
        cv2.rectangle(cuerpo, (70, 20), (92, 120), 255, -1); cv2.circle(cuerpo, (81, 20), 11, 255, -1)           # índice
        for n, x in enumerate((98, 122, 146)):                                                                 # otros dedos
            cv2.rectangle(cuerpo, (x, 78 + n * 4), (x + 20, 130), 255, -1); cv2.circle(cuerpo, (x + 10, 78 + n * 4), 10, 255, -1)
        cv2.rectangle(cuerpo, (70, 110), (166, 160), 255, -1)
        cv2.ellipse(cuerpo, (118, 160), (48, 26), 0, 0, 180, 255, -1)
        cv2.ellipse(cuerpo, (62, 122), (16, 30), -30, 0, 360, 255, -1)                                          # pulgar
        borde = cv2.dilate(cuerpo, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        im[..., 3] = borde
        im[..., :3] = _mix(np.full((S, S, 3), 255, np.uint8), np.full((S, S, 3), 20, np.uint8), cuerpo)
        for x in (104, 128, 152):
            cv2.line(im, (x - 8, 100), (x - 8, 128), (20, 20, 20, 255), 4)
        punta = (81 / S, 10 / S)
    else:
        pts = np.array([[40, 16], [40, 150], [72, 120], [96, 172], [118, 162], [94, 112], [136, 112]], np.int32)
        cv2.fillPoly(im, [pts], (20, 20, 20, 255), cv2.LINE_AA)
        cv2.polylines(im, [pts], True, (255, 255, 255, 255), 8, cv2.LINE_AA)
        punta = (40 / S, 16 / S)
    im = cv2.resize(im, (int(alto), int(alto)), interpolation=cv2.INTER_AREA)
    return im, punta

def _cursor(frame, g, lf, W, H):
    """puntos [[f, x, y], ...] (cuadros locales, frac.) interpolados con ease-out; clic: cuadro del clic (anillo 4 cuadros)."""
    P = g.get("puntos", [[0, .3, .3], [6, .5, .5]])
    x, y = P[0][1], P[0][2]
    for a, b in zip(P, P[1:]):
        if lf >= a[0]:
            q = _ease(g.get("curva", "out"), (lf - a[0]) / max(b[0] - a[0], 1))
            x, y = a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q
    tipo = g.get("tipo", "flecha")
    if g.get("mano_desde") is not None and lf >= g["mano_desde"]:
        tipo = "mano"
    U = _U(W, H)
    alto = g.get("alto", 0.12) * U
    ck = g.get("clic")
    if ck is not None and 0 <= lf - ck < 2:
        alto *= 0.9                              # se encoge 10 % dos cuadros: el "apretón" del clic
    im, punta = _cursor_img(tipo, alto)
    if ck is not None and 0 <= lf - ck < 5:
        r = int((0.02 + 0.018 * (lf - ck)) * U)
        ov = frame.copy()
        cv2.circle(ov, (int(x * W), int(y * H)), r, (255, 255, 255), max(int(U * .006), 2), cv2.LINE_AA)
        cv2.addWeighted(ov, 1 - (lf - ck) / 5, frame, (lf - ck) / 5, 0, frame)
    _pon(frame, im, x * W - punta[0] * im.shape[1], y * H - punta[1] * im.shape[0])

def bt_cursor(frame, g, lf, W, H, seed, R):
    if lf < 0 or lf >= g.get("dur", 10 ** 6):
        return
    _cursor(frame, g, lf, W, H)

def bt_boton(R, s, i, k):
    """Botón enorme sobre fondo oscuro con cursor. Medido: botón x 0.09–0.93, y 0.37–0.78 (radio 14 px),
    el cursor llega en 6 cuadros (ease-out) desde arriba a la izquierda, cambia de flecha a mano al entrar al botón y se queda.
    texto · color "#57a639" (verde medido; AI Lab: #ff7a1a) · caja [x0, y0, x1, y1] · deriva (−0.09) · cursor {...} (ver bt_cursor)."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#0d0d0e")), np.uint8)
    U = _U(W, H); u = U / 1080
    # siluetas oscuras apenas visibles detrás (en el reel es una captura ampliada de un sitio oscuro)
    cv2.rectangle(f, (int(.18 * W), 0), (int(.62 * W), int(.22 * H)), (5, 5, 5), -1)
    cv2.rectangle(f, (int(.2 * W), int(.93 * H)), (int(.85 * W), H), (4, 4, 4), -1)
    # en 9:16 el botón conserva su proporción apaisada (0.82 del ancho) en vez de estirarse a lo alto
    x0, y0, x1, y1 = s.get("caja") or {"h": [0.09, 0.37, 0.93, 0.78], "v": [0.09, 0.385, 0.91, 0.512]}.get(PE.fmt(W, H), [0.09, 0.39, 0.91, 0.62])
    dv = s.get("deriva", -0.09) * U / H * i / max(s["dur"] - 1, 1)       # la página sube mientras llega el cursor (medido −0.09 en 14 cuadros)
    y0, y1 = y0 + dv, y1 + dv
    X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
    col = PE.hex2bgr(s.get("color", "#57a639"))
    cur = s.get("cursor", {})
    ck = cur.get("clic")
    if ck is not None and 0 <= i - ck < 3:
        col = tuple(int(c * .8) for c in col)   # el botón se oscurece 3 cuadros al clic
    bt = np.full((Y1 - Y0, X1 - X0, 3), col, np.uint8)
    f[Y0:Y1, X0:X1] = _mix(bt, f[Y0:Y1, X0:X1].copy(), _rrect_mask(X1 - X0, Y1 - Y0, 14 * u))
    px = s.get("size", 0.135) * U
    im = _texto(s.get("texto", "Crea tu agente"), px, s.get("peso", "Inter-Medium"), "#f4f7f0", s.get("tracking", 0.02))
    if not _hz(W, H):
        im = PE.fit_w(im, int((X1 - X0) * .84), int((Y1 - Y0) * .7))
    PE.blit(f, im, (X0 + X1) / 2, (Y0 + Y1) / 2)
    f = cv2.GaussianBlur(f, (0, 0), s.get("blando", 2.2) * u)        # captura ampliada: se ve blanda
    if cur:
        _cursor(f, cur, i, W, H)
    return f

# ----------------------------------------------------------------------------- SHOT: cierre
def bt_cierre(R, s, i, k):
    """Cierre negro con texto pequeño centrado que cambia por corte seco.
    textos [{"f": 0, "texto": "...", "color": "#fff"}, ...] · size (em; medido 0.054) · y (medido 0.49) · peso "Inter-SemiBold"."""
    W, H = R.W, R.H
    f = np.full((H, W, 3), PE.hex2bgr(s.get("fondo", "#030304")), np.uint8)
    cur = None
    for t in s.get("textos", []):
        if t["f"] <= i:
            cur = t
    if cur and cur.get("texto"):
        lineas = cur["texto"].split("\n")
        px = cur.get("size", s.get("size", 0.054)) * _U(W, H)
        a = PE.area_segura(W, H)
        px *= _cabe(W, H, lineas, px, cur.get("peso", s.get("peso", "Inter-SemiBold")), s.get("tracking", -0.02), a[0] * W)
        for n, ln in enumerate(lineas):
            im = _texto(ln, px, cur.get("peso", s.get("peso", "Inter-SemiBold")), cur.get("color", "#ffffff"), s.get("tracking", -0.02))
            PE.blit(f, im, W / 2, s.get("y", 0.49) * H + (n - (len(lineas) - 1) / 2) * px * 1.25)
    return f

# ----------------------------------------------------------------------------- GFX: bloque de texto
def bt_bloque(frame, g, lf, W, H, seed, R):
    """Bloque alineado a la izquierda. lineas: ["renglón 1", "renglón 2"] · x (borde izq.) · y (línea base del 1er renglón)
    · size (em; medido 0.092–0.115 del alto) · paso (interlínea; medido 0.89 em) · color · peso · tracking
    modo "fade"     : todo el bloque de transparente a blanco en `cuadros` (16) con ease-out cuadrático → se lee gris → blanco
    modo "palabras" : cada palabra entra en seco; `ritmo` = cuadros por palabra (medido 5–7) o `cuadros_palabra` = lista de cuadros
    modo "karaoke"  : todo el bloque en gris (`gris`, 45 %) y cada palabra pasa a blanco en `sube` cuadros (3), una cada `ritmo`
    resalta: {"palabra": "#ff7a1a"} · dur · fade_out."""
    dur = g.get("dur", 10 ** 6)
    if lf < 0 or lf >= dur:
        return
    U = _U(W, H)
    px = g.get("size", 0.10) * U
    paso = g.get("paso", 0.89 * g.get("size", 0.10)) * U
    peso = g.get("peso"); col = g.get("color", "#ffffff"); tr = g.get("tracking", TRACK)
    x = g.get("x", 0.08) * W; y = g.get("y", 0.60) * H
    kf = _cabe(W, H, g["lineas"], px, peso, tr, x)           # fuera de 16:9: el bloque se reduce si un renglón no cabe
    px *= kf; paso *= kf
    asc = _linea_base(px, peso)
    modo = g.get("modo", "fade")
    fout = 1.0
    if g.get("fade_out"):
        fout = min(max((dur - lf) / g["fade_out"], 0), 1)
    res = g.get("resalta", {})
    if modo == "fade" and not res:
        al = _ease(g.get("curva", "out2"), (lf + 1) / max(g.get("cuadros", 16), 1)) * fout
        _renglones(frame, g["lineas"], x, y, px, paso, peso, col, tr, [al] * len(g["lineas"]))
        return
    esp = PE.font(peso or FUENTE, int(px)).getlength(" ") + tr * px
    ritmo = g.get("ritmo", 6)
    lista = g.get("cuadros_palabra")
    n = 0
    for li, ln in enumerate(g["lineas"]):
        cx = x
        for wd in ln.split(" "):
            f0 = lista[min(n, len(lista) - 1)] if lista else n * ritmo
            c = res.get(wd.strip(".,;:¡!¿?…\"“”"), col)
            im = _texto(wd, px, peso, c, tr)
            if modo == "palabras":
                al = 1.0 if lf >= f0 else 0.0
            elif modo == "karaoke":
                gr = g.get("gris", 0.45)
                al = gr + (1 - gr) * min(max((lf - f0 + 1) / max(g.get("sube", 3), 1), 0), 1)
                al *= _ease("out2", (lf + 1) / max(g.get("cuadros", 6), 1))
            else:
                al = _ease(g.get("curva", "out2"), (lf + 1) / max(g.get("cuadros", 16), 1))
            if al > 0:
                _pon(frame, im, cx - 4, y + li * paso - asc - 4, al * fout)
            cx += im.shape[1] - 8 + esp
            n += 1

# ----------------------------------------------------------------------------- GFX: flecha a mano + etiqueta
def _curva(p0, p1, comba, n=40):
    """Curva cuadrática de p0 a p1 con comba (frac. de la longitud, + = hacia la izquierda del avance)."""
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    cx, cy = mx + dy * comba, my - dx * comba
    out = []
    for j in range(n + 1):
        t = j / n
        out.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    return out

def bt_flecha(frame, g, lf, W, H, seed, R):
    """Flecha blanca a mano: curva gruesa de punta redonda con cabeza abierta (dos trazos), + etiqueta en sans negrita.
    de [x, y] → a [x, y] (frac.) · comba (0.28) · grosor (medido ≈ 0.02 del alto) · cabeza (largo, 0.055 del alto)
    · trazo: cuadros que tarda en trazarse (medido: 1–2, prácticamente aparece; sube a 6–8 si quieres verla dibujarse)
    · etiqueta "Nombre" · size (medido 0.092) · et_x, et_y (esquina inf. izq. del texto; por defecto bajo el inicio de la flecha)
    · circulo true: círculo a mano alrededor de la etiqueta (para números) · color."""
    dur = g.get("dur", 10 ** 6)
    if lf < 0 or lf >= dur:
        return
    col = PE.hex2bgr(g.get("color", "#ffffff"))
    p0 = (g["de"][0] * W, g["de"][1] * H); p1 = (g["a"][0] * W, g["a"][1] * H)
    pts = _curva(p0, p1, g.get("comba", 0.28))
    q = min((lf + 1) / max(g.get("trazo", 2), 1), 1.0)
    nseg = max(int(len(pts) * q), 2)
    U = _U(W, H)
    gr = max(int(g.get("grosor", 0.021) * U), 2)
    rnd = random.Random(seed + 11)
    tem = [(x + rnd.uniform(-1, 1) * gr * .06, y + rnd.uniform(-1, 1) * gr * .06) for x, y in pts]      # temblor de mano
    capa = np.zeros((H, W), np.uint8)
    P = np.array(tem[:nseg], np.float32)
    cv2.polylines(capa, [np.round(P * 4).astype(np.int32)], False, 255, gr, cv2.LINE_AA, shift=2)
    for a in (P[0], P[-1]):
        cv2.circle(capa, (int(a[0]), int(a[1])), gr // 2, 255, -1, cv2.LINE_AA)
    if q >= 1.0:                                  # cabeza abierta: dos trazos desde la punta
        ax, ay = P[-1]; bx, by = P[-6]
        ang = math.atan2(ay - by, ax - bx)
        L = g.get("cabeza", 0.055) * U
        for da in (2.45, -2.45):
            ex, ey = ax + L * math.cos(ang + da), ay + L * math.sin(ang + da)
            cv2.line(capa, (int(ax), int(ay)), (int(ex), int(ey)), 255, gr, cv2.LINE_AA)
            cv2.circle(capa, (int(ex), int(ey)), gr // 2, 255, -1, cv2.LINE_AA)
    et = g.get("etiqueta")
    if et and lf >= g.get("et_f", 0):
        px = g.get("size", 0.092) * U
        im = _texto(et, px, g.get("peso"), g.get("et_color", g.get("color", "#ffffff")), g.get("tracking", TRACK))
        x0, y0, x1, y1 = _tinta(im)
        ex = g.get("et_x", g["de"][0] - 0.05) * W; ey = g.get("et_y", g["de"][1] + 0.085) * H
        if g.get("circulo"):
            cxm, cym = ex + (x1 - x0) / 2, ey - (y1 - y0) / 2
            rx, ry = (x1 - x0) * .5 + px * .32, (y1 - y0) * .5 + px * .30
            cc = [(cxm + rx * math.cos(a) * (1 + .04 * math.sin(3 * a)), cym + ry * math.sin(a) * (1 + .05 * math.cos(2 * a)))
                  for a in np.linspace(-1.9, -1.9 + 2 * math.pi * 1.06 * q, 50)]
            cv2.polylines(capa, [np.round(np.array(cc) * 4).astype(np.int32)], False, 255, max(gr // 2, 2), cv2.LINE_AA, shift=2)
        frame[:] = _mix(np.full_like(frame, col), frame, capa)
        _pon(frame, im, ex - x0, ey - y1)
        return
    frame[:] = _mix(np.full_like(frame, col), frame, capa)

SHOTS = {"bt_palabra_gigante": bt_palabra_gigante, "bt_recorte": bt_recorte, "bt_detras": bt_detras, "bt_foto": bt_foto, "bt_carga": bt_carga,
         "bt_sitio": bt_sitio, "bt_logo": bt_logo, "bt_croma": bt_croma, "bt_boton": bt_boton, "bt_cierre": bt_cierre}
GFX = {"bt_bloque": bt_bloque, "bt_flecha": bt_flecha, "bt_cursor": bt_cursor}
TRANS = {}
POST = {}
