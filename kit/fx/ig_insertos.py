"""ig_insertos: insertos generados (skill general `insertos-generados`).

Planos de 1 a 3 s para cuando la voz dice algo que no se puede filmar: un olor, un recuerdo, un nervio, los años. Se hacen por
código para que parezcan filmados (luz de un solo lado, foco corto, grano, cámara que se mueve poco) y varios parten de una toma tuya.
Tamaños en fracción del lado corto: 16:9, 9:16 y 1:1. Una fuente de video es "src/x.mp4" o ["src/x.mp4", segundo]; `foco` [x, y]
dice qué parte de la toma queda en el encuadre.

SHOTS ig_humo          hilos de humo que suben de `focos`, se tuercen y se deshacen; con `src`, salen de las mechas de tu toma
      ig_simbolico     "modo": "ramas" (señales que hacen fila y una que entra directo y enciende la red), "dibujo" (crayón sobre
                       papel, a la luz de una vela) u "ojos" (franjas de miradas filmadas que se abren en lo negro)
      ig_pelicula      con `src`, la toma como si saliera de un proyector de casa; sin `src`, película rayada, cinta y papel roto
      ig_doble         doble exposición: en la sombra de una persona (src) se revela otra toma (relleno), desde `origen`
      ig_aro           un aro de luz se queda quieto alrededor de lo importante mientras las tomas (srcs) cambian debajo
      ig_punta         la cámara va pegada a la punta de un lápiz que subraya una palabra impresa y luego se aleja
      ig_rostro        retrato (src) a alto contraste que alterna positivo y negativo, y franjas repetidas de los ojos
      ig_materia       ráfaga de papel rasgado, brochazos, fuego y tinta
      ig_grano         campo de trazos cortos que fluye: respiro o fondo de una frase
      ig_metamorfosis  una mancha de luz se va volviendo llama mientras cambia la toma de atrás
      ig_pintura       pintura simétrica que invade el plano, se vuelve luz y colapsa a una forma chica
      ig_fichas        palabra · ícono · palabra; luego el ícono se multiplica 4 → 16 → 64 mientras se completa la frase
GFX   ig_frase         frase chica en el hueco de la toma, palabra por palabra; *palabra* va en cursiva y «|» corta renglón
TRANS ig_quema (el plano que sale es papel y se quema hasta descubrir el que entra) · ig_adelantado (la persona del plano nuevo entra
      antes que su fondo) · ig_motas · ig_astillas · ig_remolino
POST  ig_estrobo       normal / quemado / negro / franja invertida sobre el plano, como remate

Subtítulo en cualquier escena: "sub": "texto", "sub_estilo": "frase" (predeterminado) o "maquina" (máquina de escribir amarilla).
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.path.join(_KIT, "fonts")
MANO = os.path.join(FD, "PermanentMarker-Regular.ttf")
MAQ = os.path.join(FD, "eg", "CourierPrime-Bold.ttf")
_MH = os.path.join(os.path.dirname(_KIT), "models")
MODELS = os.environ.get("PROEDIT_MODELS") or next((p for p in (_MH, os.path.join(_KIT, "models")) if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), _MH)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"
CARA_URL = "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite"
_c, _SEG = {}, {}


# ----------------------------------------------------------------------------- utilidades
def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _memo(key, fn, tope=70):
    if key not in _c:
        if len(_c) > tope:
            _c.clear()
        _c[key] = fn()
    return _c[key]


def _tinta(im):
    """Recorta una imagen RGBA a su caja real de tinta."""
    a = im[..., 3] > 10
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] if len(ys) else im


def _txt(t, px, w="Black", col="#ffffff", tr=-0.03, maxw=None):
    im = _tinta(PE.text_rgba(t, max(6, int(px)), w, col, tr, 0.0, 0.0))
    return PE.fit_w(im, maxw) if maxw else im


def _seg(W, H):
    x0, y0, x1, y1 = PE.area_segura(W, H)
    return x0 * W, y0 * H, x1 * W, y1 * H


def _bgr(h):
    return PE.hex2bgr(h) if isinstance(h, str) else tuple(int(x) for x in h)


def _col(h):
    return np.array(_bgr(h), np.float32)


def _suave(a, b, x):
    t = np.clip((x - a) / float(b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _ruido(W, H, esc, seed, oct_=3):
    """Ruido suave 0..1 a un cuarto de tamaño, ampliado."""
    def gen():
        r = _rng("ig", seed)
        n, amp, tot = np.zeros((H // 4, W // 4), np.float32), 1.0, 0.0
        for o in range(oct_):
            gw, gh = max(2, int(W / esc * 2 ** o) + 2), max(2, int(H / esc * 2 ** o) + 2)
            n += amp * cv2.resize(r.rand(gh, gw).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
            tot += amp
            amp *= .5
        n = (n - n.min()) / (n.max() - n.min() + 1e-6)
        return cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return _memo(("n", W, H, round(esc), seed, oct_), gen)


def _grano(f, i, k=.10):
    """Grano de película: cambia cada 2 cuadros."""
    H, W = f.shape[:2]
    def gen():
        n = _rng("grano").normal(128, 60, (H // 2 + 64, W // 2 + 64))
        return cv2.GaussianBlur(np.clip(n, 0, 255).astype(np.uint8), (0, 0), .6)
    t = _memo(("grano", W, H), gen)
    r = _rng("go", i // 2)
    y, x = r.randint(0, 60), r.randint(0, 60)
    n = cv2.resize(t[y:y + H // 2, x:x + W // 2], (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(f, 1.0, cv2.merge([n, n, n]), k, -128 * k)


def _papel(W, H, col, seed=1, k=1.0):
    """Papel: fibra fina, motas y una luz muy leve. Nada de nubes."""
    def gen():
        r = _rng("papel", seed)
        n = r.normal(0, 1, (H, W)).astype(np.float32)
        fib = cv2.GaussianBlur(n, (0, 0), sigmaX=3.2, sigmaY=.7) * 5 + cv2.GaussianBlur(n, (0, 0), 1.0) * 5
        luz = (_ruido(W, H, 1.1 * min(W, H), seed + 9, 1) - .5) * 9
        f = _col(col)[None, None] + (fib + luz)[..., None] * k
        for q in range(int(W * H / 26000)):                    # motas y fibras sueltas
            x, y, a = r.randint(0, W), r.randint(0, H), r.uniform(0, math.pi)
            L = r.uniform(1, 7)
            cv2.line(f, (x, y), (int(x + math.cos(a) * L), int(y + math.sin(a) * L)), tuple(float(c) for c in (_col(col) * r.uniform(.78, .93))), 1, cv2.LINE_AA)
        return np.clip(f, 0, 255).astype(np.uint8)
    return _memo(("papel", W, H, str(col), seed, k), gen).copy()


def _clip(R, src, t, w, h, foco=(.5, .5), zoom=1.0):
    im = R.source(src).frame(t)
    k = max(w / float(im.shape[1]), h / float(im.shape[0])) * zoom
    big = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    oy = int(np.clip(big.shape[0] * foco[1] - h / 2, 0, max(0, big.shape[0] - h)))
    ox = int(np.clip(big.shape[1] * foco[0] - w / 2, 0, max(0, big.shape[1] - w)))
    return big[oy:oy + h, ox:ox + w]


def _persona(img):
    """Máscara uint8 (255 = persona). None si MediaPipe no está instalado."""
    if "no" in _SEG:
        return None
    if "s" not in _SEG:
        try:
            import mediapipe as mp
            from mediapipe.tasks.python import vision, BaseOptions
        except ImportError:
            _SEG["no"] = True
            print('ig_insertos: sin MediaPipe uso la zona oscura o el centro en lugar de la silueta (pip install mediapipe).')
            return None
        p = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(p):
            os.makedirs(MODELS, exist_ok=True)
            import urllib.request
            urllib.request.urlretrieve(SEG_URL, p)
        _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(
            vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=p), output_confidence_masks=True)))
    mp, seg = _SEG["s"]
    H, W = img.shape[:2]
    sm = cv2.resize(img, (512, max(int(512 * H / W), 16)), interpolation=cv2.INTER_AREA)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))))
    c = np.squeeze(res.confidence_masks[0].numpy_view())
    m = cv2.resize(np.clip((c - .4) / .25 * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(m, (0, 0), 1.6)


def _cara(img):
    """(cx, ojos_y, ancho) de la cara principal, en fracción; None si no hay cara o no está MediaPipe."""
    try:
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
    except ImportError:
        return None
    p = os.path.join(MODELS, "blaze_face_short_range.tflite")
    if not os.path.exists(p):
        os.makedirs(MODELS, exist_ok=True)
        import urllib.request
        urllib.request.urlretrieve(CARA_URL, p)
    if "c" not in _SEG:
        _SEG["c"] = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(base_options=BaseOptions(model_asset_path=p), min_detection_confidence=.4))
    r = _SEG["c"].detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)))).detections
    if not r:
        return None
    d = max(r, key=lambda q: q.bounding_box.width)
    o = d.keypoints[:2]
    return (o[0].x + o[1].x) / 2, (o[0].y + o[1].y) / 2, d.bounding_box.width / float(img.shape[1])


def _mezcla(a, b, m):
    """m uint8 (H, W): 255 = b."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(b, m3, scale=1 / 255.0), cv2.multiply(a, 255 - m3, scale=1 / 255.0))


def _color(f, lay, col, k=1.0):
    """Pinta la capa uint8 `lay` con color sobre f."""
    c = np.empty_like(f)
    c[:] = _bgr(col)
    return _mezcla(f, c, lay if k == 1.0 else cv2.convertScaleAbs(lay, alpha=k))


def _luz(f, lay, col, u, halo=1.0, nucleo=235):
    """Suma la capa `lay` como luz: núcleo casi blanco + dos halos de color (calculados a un cuarto de tamaño)."""
    H, W = lay.shape
    q = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(q, (0, 0), max(.6, .006 * u / 4)).astype(np.float32) * 1.0 + cv2.GaussianBlur(q, (0, 0), .03 * u / 4).astype(np.float32) * .9 \
        + cv2.GaussianBlur(q, (0, 0), .09 * u / 4).astype(np.float32) * .5
    g3 = np.clip(g[..., None] / 255.0 * _col(col) * halo, 0, 255).astype(np.uint8)
    f = cv2.add(f, cv2.resize(g3, (W, H), interpolation=cv2.INTER_LINEAR))
    n = cv2.convertScaleAbs(lay, alpha=nucleo / 255.0)
    return cv2.add(f, cv2.merge([n, n, n]))


def _curva(pts, n=16, cerrada=False):
    """Curva suave (Catmull-Rom) por los puntos."""
    p = np.asarray(pts, np.float32)
    p = np.concatenate([p[-1:], p, p[:2]]) if cerrada else np.concatenate([p[:1], p, p[-1:]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for a, b, c, d in zip(p[:-3], p[1:-2], p[2:-1], p[3:]):
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + [p[-2:-1]])


def _trazo(lay, pts, gro, val=255, punta=.6):
    """Línea con grosor que adelgaza en las puntas."""
    n = len(pts)
    P = np.int32(np.asarray(pts) * 8)
    for q in range(n - 1):
        g = max(1, int(round(gro * max(.12, math.sin(math.pi * (q + .5) / n)) ** punta)))
        cv2.line(lay, tuple(int(v) for v in P[q]), tuple(int(v) for v in P[q + 1]), val, g, cv2.LINE_AA, 3)


def _brocha(f, pts, ancho, col, r, seco=.55, e=1.0, var=.16):
    """Pincelada de cerdas: muchas líneas paralelas con color y arranque propios que se van quedando sin pintura."""
    p = np.asarray(pts, np.float32)
    n = len(p)
    d = np.gradient(p, axis=0)
    nor = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-6)
    nb = int(np.clip(ancho / 2.0, 8, 170))
    col = _col(col)
    t = np.linspace(0, 1, n)
    cuerpo = (t >= .04) & (t <= min(e, .62))                   # base cubierta: la brocha todavía trae pintura
    if cuerpo.sum() > 2:
        c_ = np.where(cuerpo)[0]
        bor = np.interp(t, np.linspace(0, 1, 14), r.uniform(.40, .47, 14)) * ancho
        cv2.fillPoly(f, [np.int32(np.concatenate([(p + nor * bor[:, None])[c_], (p - nor * bor[:, None])[c_][::-1]]) * 8)], tuple(float(x) for x in col * .97), cv2.LINE_AA, 3)
    for b in range(nb):
        q = (b + .5) / nb - .5
        off = q * ancho + r.uniform(-1, 1) * ancho / nb
        w = np.interp(t, np.linspace(0, 1, 9), r.uniform(-1, 1, 9)) * ancho * .02
        ini, fin = r.uniform(0, .05) + abs(q) * .05, 1 - r.uniform(0, .10) - abs(q) * .06
        falta = np.interp(t, np.linspace(0, 1, 26), r.rand(26))
        on = (t >= ini) & (t <= fin) & (falta > seco * (.10 + .9 * t ** 2.6)) & (t <= e)
        linea = p + nor * (off + w)[:, None]
        c = np.clip(col * (1 + r.uniform(-var, var)) + (14 if r.rand() < .12 else 0), 0, 255)
        g = max(1, int(round(ancho / nb * r.uniform(.8, 1.9))))
        idx = np.where(on)[0]
        if len(idx) < 2:
            continue
        for tramo in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
            if len(tramo) > 1:
                cv2.polylines(f, [np.int32(linea[tramo] * 8)], False, tuple(float(x) for x in c), g, cv2.LINE_AA, 3)
    return f


# ----------------------------------------------------------------------------- simbólicos
def _planta(W, H, u, r, x, alto):
    """Una rama: tallo curvo y hojas alternas, con el momento en que nace cada una."""
    n = 46
    t = np.linspace(0, 1, n)
    inc, fr = r.uniform(-.28, .28), r.uniform(1.2, 2.4)
    xs = x + inc * alto * t ** 1.6 + np.sin(t * math.pi * fr + r.uniform(0, 6)) * .022 * u * t
    ys = H + .02 * u - alto * t
    hojas = []
    for q in range(r.randint(5, 9)):
        p = r.uniform(.28, .96)
        hojas.append((p, 1 if q % 2 else -1, r.uniform(.045, .085) * u * (1.15 - p * .55), r.uniform(.5, 1.0)))
    return np.stack([xs, ys], 1), hojas


def _hoja(lay, x, y, ang, L, val=255):
    s = np.linspace(0, 1, 14)
    anc = np.sin(s * math.pi) ** .8 * L * .2
    ux, uy, vx, vy = math.cos(ang), math.sin(ang), -math.sin(ang), math.cos(ang)
    a = np.stack([x + s * L * ux + anc * vx, y + s * L * uy + anc * vy], 1)
    b = np.stack([x + s * L * ux - anc * vx, y + s * L * uy - anc * vy], 1)[::-1]
    cv2.fillPoly(lay, [np.int32(np.concatenate([a, b]) * 8)], int(val * .42), cv2.LINE_AA, 3)
    cv2.polylines(lay, [np.int32(np.concatenate([a, b]) * 8)], True, val, max(1, int(L * .03)), cv2.LINE_AA, 3)
    cv2.line(lay, (int(x), int(y)), (int(x + ux * L * .8), int(y + uy * L * .8)), val, 1, cv2.LINE_AA)


def _figuras():
    c = lambda cx, cy, r, a0=0, a1=2 * math.pi, n=40: [[cx + math.cos(a) * r, cy + math.sin(a) * r] for a in np.linspace(a0, a1, n)]
    return {
        "casa": {"lineas": [[[.16, .9], [.84, .9]], [[.24, .9], [.24, .5]], [[.76, .5], [.76, .9]], [[.15, .56], [.5, .22], [.85, .56]], [[.62, .33], [.62, .2], [.7, .2], [.7, .41]],
                            [[.44, .9], [.44, .68], [.56, .68], [.56, .9]], [[.31, .6], [.39, .6], [.39, .7], [.31, .7], [.31, .6]], [[.35, .6], [.35, .7]], [[.61, .6], [.69, .6], [.69, .7], [.61, .7], [.61, .6]],
                            _curva([[.66, .17], [.7, .12], [.65, .08], [.7, .03], [.67, -.03]]).tolist()],
                 "rellenos": [([[.24, .9], [.24, .5], [.5, .25], [.76, .5], [.76, .9]], 0), ([[.31, .6], [.39, .6], [.39, .7], [.31, .7]], 1), ([[.61, .6], [.69, .6], [.69, .7], [.61, .7]], 1), ([[.44, .9], [.44, .68], [.56, .68], [.56, .9]], 1)]},
        "montana": {"lineas": [[[.02, .84], [.3, .34], [.46, .62], [.64, .2], [.98, .84], [.02, .84]], [[.22, .48], [.27, .52], [.31, .47], [.36, .52], [.4, .51]], [[.55, .4], [.6, .45], [.65, .39], [.7, .45], [.76, .42]],
                               c(.27, .17, .075), [[.1, .92], [.9, .92]], [[.24, .98], [.76, .98]]],
                    "rellenos": [([[.02, .84], [.3, .34], [.46, .62], [.64, .2], [.98, .84]], 0), (c(.27, .17, .075), 1)]},
        "corazon": {"lineas": [_curva([[.5, .34], [.4, .2], [.22, .2], [.12, .38], [.22, .6], [.5, .88], [.78, .6], [.88, .38], [.78, .2], [.6, .2], [.5, .34]]).tolist(), _curva([[.24, .4], [.26, .31], [.33, .27]]).tolist()],
                    "rellenos": [(_curva([[.5, .34], [.4, .2], [.22, .2], [.12, .38], [.22, .6], [.5, .88], [.78, .6], [.88, .38], [.78, .2], [.6, .2], [.5, .34]]).tolist(), 0)]},
        "llave": {"lineas": [c(.26, .5, .17), c(.26, .5, .075), [[.43, .47], [.92, .47], [.92, .53], [.43, .53]], [[.9, .53], [.9, .66], [.83, .66], [.83, .53]], [[.76, .53], [.76, .62], [.7, .62], [.7, .53]]],
                  "rellenos": [(c(.26, .5, .17), 0), ([[.43, .47], [.92, .47], [.92, .53], [.43, .53]], 0), ([[.9, .53], [.9, .66], [.83, .66], [.83, .53]], 0), ([[.76, .53], [.76, .62], [.7, .62], [.7, .53]], 0)]},
        "foco": {"lineas": [_curva([[.4, .68], [.36, .56], [.24, .42], [.28, .2], [.5, .1], [.72, .2], [.76, .42], [.64, .56], [.6, .68]]).tolist(), [[.4, .72], [.6, .72]], [[.41, .78], [.59, .78]], [[.44, .84], [.56, .84]],
                             [[.45, .68], [.43, .42], [.5, .5], [.57, .42], [.55, .68]], [[.5, -.02], [.5, -.1]], [[.14, .12], [.07, .06]], [[.86, .12], [.93, .06]], [[.08, .4], [-.02, .4]], [[.92, .4], [1.02, .4]]],
                 "rellenos": [(_curva([[.4, .68], [.36, .56], [.24, .42], [.28, .2], [.5, .1], [.72, .2], [.76, .42], [.64, .56], [.6, .68]]).tolist(), 1)]},
    }


def ig_simbolico(R, s, i, k):
    if s.get("modo", "ramas") in ("ramas", "trazos"):
        return _nervios(R, s, i, k)
    if s.get("modo") == "dibujo":
        return _papel_crayon(R, s, i, k)
    if s.get("modo") == "ojos" and s.get("src"):
        return _miradas(R, s, i, k)
    W, H = R.W, R.H
    u = PE.corto(W, H)
    modo = s.get("modo", "trazos")
    col = s.get("color", "#ff5a2a")
    x0, y0, x1, y1 = _seg(W, H)
    t = i / float(max(1, s["dur"] - 1))

    def fondo():                                               # negro con una luz baja del color de la pieza
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        cy = {"trazos": 1.05, "ojos": .5}.get(modo, .5)
        d = np.hypot((xx / (W / 8.0) - .5) * W / u, (yy / (H / 8.0) - cy) * H / u)
        g = np.exp(-(d / .75) ** 2)[..., None] * _col(col) * (.20 if modo == "trazos" else .10) + _col(s.get("fondo", "#08080b"))
        return cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    f = _memo(("simf", W, H, modo, col, s.get("fondo")), fondo).copy()
    lay = np.zeros((H, W), np.uint8)
    r = _rng("sim", k, s.get("semilla", 0))
    if modo == "trazos":
        n = s.get("cuantos", 11 if PE.fmt(W, H) == "h" else 7)
        for q in range(n):
            x = W * ((q + .5 + r.uniform(-.3, .3)) / n)
            alto = r.uniform(.42, .86) * H * (.9 if PE.fmt(W, H) == "h" else .8)
            pts, hojas = _planta(W, H, u, r, x, alto)
            t0 = r.uniform(0, .22)
            e = PE.EASE["out"](PE.clamp((t - t0) / .62))
            if e <= .02:
                continue
            m = max(3, int(len(pts) * e))
            for j in range(m - 1):                             # tallo: grueso abajo, fino en la punta
                g = max(1, int(round(.0105 * u * (1 - .82 * j / len(pts)))))
                cv2.line(lay, tuple(int(v * 8) for v in pts[j]), tuple(int(v * 8) for v in pts[j + 1]), 255, g, cv2.LINE_AA, 3)
            for p, lado, L, ab in hojas:
                eh = PE.EASE["out"](PE.clamp((e - p) / .2)) if e > p else 0
                if eh > .05:
                    j = min(len(pts) - 2, int(p * len(pts)))
                    d = pts[j + 1] - pts[j]
                    a = math.atan2(d[1], d[0]) + lado * (.75 + .25 * ab) + math.sin(i * .12 + p * 9) * .04
                    _hoja(lay, pts[j][0], pts[j][1], a, L * eh)
            cv2.circle(lay, tuple(int(v) for v in pts[m - 1]), max(2, int(.006 * u * (1 + .3 * math.sin(i * .4 + q)))), 255, -1, cv2.LINE_AA)   # la punta que crece, encendida
        f = _luz(f, lay, col, u, .95)
        for q in range(24):                                    # chispas que suben
            sx, v0, fase = r.uniform(0, W), r.uniform(.05, .2) * H, r.uniform(0, 1)
            p = (fase + i / 30.0 * v0 / H) % 1.0
            cv2.circle(f, (int(sx + math.sin(i * .07 + q) * .012 * u), int(H * (1 - p))), max(1, int(r.uniform(.0012, .003) * u)), tuple(float(c) for c in _col(col) * (1 - p) * 1.1 + 20), -1, cv2.LINE_AA)
    elif modo == "ojos":
        pares, tope, inten = [], y0 + (y1 - y0) * (.80 if s.get("sub") else .98), np.zeros((H, W), np.uint8)
        for q in range(400):
            if len(pares) >= s.get("cuantos", 9):
                break
            sz = r.uniform(.022, .06) * u * (1.35 if not pares else 1.0)
            cx, cy = r.uniform(x0 + sz * 3, x1 - sz * 3), r.uniform(y0 + sz * 1.5, tope - sz)
            if not pares:
                cx, cy = W / 2, y0 + (tope - y0) * .5          # la mirada principal, al centro
            if all(math.hypot((cx - a) * .75, (cy - b) * 1.7) > (sz + c) * 2.6 for a, b, c, _ in pares):
                pares.append((cx, cy, sz, .02 if not pares else r.uniform(.12, .72)))
        for q, (cx, cy, sz, t0) in enumerate(pares):
            if t < t0:
                continue
            ab = PE.EASE["out"](PE.clamp((t - t0) / .10))
            fase = (i + q * 17) % 47
            if fase < 4 and t > t0 + .15:                      # parpadeo de 4 cuadros
                ab *= [.45, .08, .3, .75][fase]
            ox = math.sin(i * .045 + q) * sz * .16
            for lado in (-1, 1):
                ex, ey = cx + lado * sz * 1.45, cy
                s_ = np.linspace(-1, 1, 18)
                sup = np.stack([ex + s_ * sz, ey - (1 - s_ ** 2) * sz * .5 * ab + lado * s_ * sz * -.12], 1)
                inf = np.stack([ex + s_ * sz, ey + (1 - s_ ** 2) * sz * .34 * ab + lado * s_ * sz * -.12], 1)[::-1]
                pol = np.int32(np.concatenate([sup, inf]) * 8)
                m = np.zeros((H, W), np.uint8)
                cv2.fillPoly(m, [pol], 120, cv2.LINE_AA, 3)
                iris = np.zeros((H, W), np.uint8)
                cv2.circle(iris, (int(ex + ox), int(ey)), int(sz * .42), 255, -1, cv2.LINE_AA)
                cv2.ellipse(iris, (int(ex + ox), int(ey)), (max(1, int(sz * .10)), int(sz * .34)), 0, 0, 360, 0, -1, cv2.LINE_AA)
                m = np.where(iris > 0, cv2.min(iris, cv2.threshold(m, 1, 255, cv2.THRESH_BINARY)[1]), m)
                cv2.polylines(m, [pol], True, 200, max(1, int(sz * .05)), cv2.LINE_AA, 3)
                lay = cv2.max(lay, m)
        f = _luz(f, lay, col, u, .8, 150)
    else:
        fig = _figuras().get(s.get("figura", "casa")) or _figuras()["casa"]
        lado = s.get("tam", .62 if s.get("sub") else .7) * u
        ox, oy = W / 2 - lado / 2, y0 + ((y1 - y0) * (.86 if s.get("sub") else 1) - lado) / 2 + .03 * u
        A = lambda p: np.asarray(p, np.float32) * lado + (ox, oy)
        e2 = PE.clamp((t - .42) / .32)                         # relleno: brochazos diagonales recortados por la figura
        if e2 > 0:
            cols = [col, s.get("color2", "#ffd27a")]
            for j, (pol, ci) in enumerate(fig["rellenos"]):
                m = np.zeros((H, W), np.uint8)
                P = A(pol)
                cv2.fillPoly(m, [np.int32(P * 8)], 255, cv2.LINE_AA, 3)
                xa, ya, xb, yb = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
                pin = f.copy()
                rr = _rng("rell", k, j)
                nt = max(2, int((yb - ya) / (.05 * u)))
                for q in range(nt):
                    eq = PE.clamp(e2 * (nt + 1.5) - q)
                    if eq > 0:
                        y = ya + (q + .5) * (yb - ya) / nt
                        pts = np.stack([np.linspace(xa - .03 * u, xb + .03 * u, 40)[:: 1 if q % 2 else -1], np.linspace(y + .02 * u, y - .02 * u, 40)], 1)
                        _brocha(pin, pts, (yb - ya) / nt * 1.5, cols[ci], rr, .35, eq)
                f = _mezcla(f, pin, m)
        tot = sum(len(l) if len(l) > 6 else 24 for l in fig["lineas"])
        e = PE.EASE["inout"](PE.clamp(t / .46)) * len(fig["lineas"])
        for j, l in enumerate(fig["lineas"]):                  # la línea se dibuja trazo por trazo y tiembla cada 3 cuadros
            ej = PE.clamp(e - j)
            if ej <= 0:
                continue
            P = A(l)
            if len(l) <= 6:
                P = np.concatenate([np.linspace(P[q], P[q + 1], 14) for q in range(len(P) - 1)])
            jit = _rng("simj", k, j, i // 3).uniform(-1, 1, (len(P) // 5 + 2, 2))
            tt = np.linspace(0, 1, len(P))
            P = P + np.stack([np.interp(tt, np.linspace(0, 1, len(jit)), jit[:, c]) for c in (0, 1)], 1) * .0035 * u
            cv2.polylines(lay, [np.int32(P[:max(2, int(len(P) * ej))] * 8)], False, 255, max(2, int(.0075 * u)), cv2.LINE_AA, 3)
        f = _luz(f, lay, col, u, .8)
    if modo == "trazos" and s.get("sub"):                      # la base se hunde en sombra para que el subtítulo respire
        som = _memo(("bajo", W, H), lambda: np.repeat((np.exp(-((np.arange(H, dtype=np.float32) - (y1 - .03 * u)) / (.085 * u)) ** 2) * 190).astype(np.uint8)[:, None], W, 1))
        f = _color(f, som, "#050506")
    f = _sub(_grano(f, i, .07), s, W, H, i)
    q = PE.clamp((t - .84) / .16) if s.get("quema", modo == "dibujo") else 0
    return cv2.convertScaleAbs(f, alpha=1 + 3.0 * q, beta=255 * q ** 1.8) if q > 0 else f


# ----------------------------------------------------------------------------- película rayada
def _rayon(lay, p0, p1, r, gro, dens=.75, tem=.0016):
    """Raya de emulsión: temblorosa, interrumpida y con polvo alrededor."""
    n = 90
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32)
    L = np.linalg.norm(p1 - p0)
    nor = np.array([-(p1 - p0)[1], (p1 - p0)[0]]) / (L + 1e-6)
    t = np.linspace(0, 1, n)
    w = np.cumsum(r.normal(0, 1, n))
    w = (w - np.linspace(w[0], w[-1], n)) * L * tem
    pts = p0 + (p1 - p0) * t[:, None] + nor * w[:, None]
    hay = np.interp(t, np.linspace(0, 1, 22), r.rand(22)) < dens
    for q in range(n - 1):
        if hay[q]:
            g = max(1, int(round(gro * r.uniform(.5, 1.3))))
            cv2.line(lay, tuple(int(v * 8) for v in pts[q]), tuple(int(v * 8) for v in pts[q + 1]), int(r.uniform(130, 255)), g, cv2.LINE_AA, 3)
    for q in range(int(26 * dens)):
        j = r.randint(0, n)
        d = r.normal(0, gro * 5)
        cv2.circle(lay, tuple(int(v) for v in pts[j] + nor * d), 1, int(r.uniform(60, 200)), -1, cv2.LINE_AA)


def _textura(W, H, u, r, base, tipo):
    f = _papel(W, H, base, 40, .8)
    lay = np.zeros((H, W), np.uint8)
    L = math.hypot(W, H)
    if tipo in (0, 3):                                         # cinta: rectángulos translúcidos con canto claro
        for q in range(r.randint(1, 3)):
            cx, cy, a = r.uniform(.2, .8) * W, r.uniform(.2, .8) * H, r.uniform(-.12, .12) + (math.pi / 2 if r.rand() < .5 else 0)
            w, h = r.uniform(.5, 1.3) * u, r.uniform(.18, .6) * u
            box = np.array([[-w, -h], [w, -h], [w, h], [-w, h]]) / 2
            rot = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            P = box @ rot.T + (cx, cy)
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.int32(P * 8)], int(r.uniform(22, 46)), cv2.LINE_AA, 3)
            f = _color(f, m, "#f4efe2")
            for j in range(4):
                if r.rand() < .75:
                    _rayon(lay, P[j], P[(j + 1) % 4], r, max(1, .0016 * u), r.uniform(.3, .85), .0008)
    if tipo in (1, 3, 4):                                      # rayas largas de emulsión
        for q in range(r.randint(2, 6)):
            if r.rand() < .7:
                x = r.uniform(.04, .96) * W
                _rayon(lay, (x, -.05 * H), (x + r.uniform(-.06, .06) * W, 1.05 * H), r, max(1, r.uniform(.001, .003) * u), r.uniform(.35, .95))
            else:
                y = r.uniform(.05, .95) * H
                _rayon(lay, (-.05 * W, y), (1.05 * W, y + r.uniform(-.12, .12) * H), r, max(1, r.uniform(.001, .0025) * u), r.uniform(.35, .9))
    if tipo in (2, 4):                                         # emulsión arrancada: mancha blanca de borde roto que entra por una orilla
        n = _ruido(W, H, .16 * u, 60 + tipo, 4) * .55 + _ruido(W, H, .035 * u, 70 + tipo, 2) * .45
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        lado = r.randint(4)
        g = [xx / W, 1 - xx / W, yy / H, 1 - yy / H][lado] * 1.0
        c = np.exp(-(([yy / H, yy / H, xx / W, xx / W][lado] - r.uniform(.25, .75)) / .22) ** 2)
        m = c * .75 - g * 1.5 + (n - .5) * 1.0
        a = np.clip((m - .16) / .03, 0, 1)
        fib = .72 + .28 * _ruido(W, H, .012 * u + 6, 71, 1)
        f = _color(f, (a * fib * 235).astype(np.uint8), "#efece2")
        can = np.clip(1 - np.abs(m - .12) / .03, 0, 1) * .5
        f = _color(f, (can * 255).astype(np.uint8), "#050505")
    f = _color(f, lay, "#e9e6da")
    for q in range(r.randint(20, 60)):                         # polvo y pelusas
        x, y = r.randint(0, W), r.randint(0, H)
        if r.rand() < .85:
            cv2.circle(f, (x, y), r.randint(1, max(2, int(.0022 * u)) + 1), (215, 220, 222), -1, cv2.LINE_AA)
        else:
            a = r.uniform(0, 6.28)
            P = np.array([[x + math.cos(a + z * .5) * z * .008 * u, y + math.sin(a + z * .7) * z * .008 * u] for z in np.linspace(0, 3, 9)])
            cv2.polylines(f, [np.int32(P)], False, (190, 195, 198), 1, cv2.LINE_AA)
    return f


def ig_pelicula(R, s, i, k):
    if s.get("src"):
        return _proyector(R, s, i, k)
    W, H = R.W, R.H
    u = PE.corto(W, H)
    n = i // s.get("cada", 3)
    r = _rng("pel", k, n)
    pal = s.get("paleta", ["#1b1f20", "#232627", "#17191b"])
    tipo = [1, 0, 3, 2, 4][(n + k) % 5]
    f = _memo(("pel", W, H, k, n, tuple(pal)), lambda: _textura(W, H, u, r, pal[n % len(pal)], tipo), 40).copy()
    j = _rng("pelj", k, i)                                     # la película salta en la ventanilla
    M = np.float32([[1.02, 0, -.01 * W + j.normal(0, .0016) * u], [0, 1.02, -.01 * H + j.normal(0, .003) * u]])
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    f = cv2.convertScaleAbs(f, alpha=1 + j.uniform(-.06, .06))
    return _sub(_grano(f, i, .16), dict(s, sub_estilo=s.get("sub_estilo", "maquina")), W, H, i)


# ----------------------------------------------------------------------------- rostro rayado y rebanadas
def _quema(img, u, duro=1.0):
    """Alto contraste lavado: sombras azul negro, luces crema, sin medios."""
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), .0022 * u)
    p1, p2 = np.percentile(g[::6, ::6], (8, 90))
    x = (np.arange(256) - p1) / max(1.0, p2 - p1)
    y = 1 / (1 + np.exp(-(x - .46) * 9 * duro))
    return cv2.LUT(g, np.clip(y * 255, 0, 255).astype(np.uint8))


def _tono(g):
    lo, hi = _col("#0b0807"), _col("#dfd0b4")
    lut = (lo + (hi - lo) * (np.arange(256) / 255.0)[:, None]).astype(np.uint8)
    return cv2.merge([cv2.LUT(g, lut[:, c]) for c in range(3)])


def ig_rostro(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    esp = s.get("speed", .6)
    crudo = R.source(s["src"]).frame(s.get("in", 0) + i / float(R.fps) * esp)
    cara = _memo(("cara", s["src"], s.get("in", 0)), lambda: _cara(R.source(s["src"]).frame(s.get("in", 0))))
    cx, oy, cw = s.get("cara") or cara or (.5, .36, .28)       # centro x, altura de los ojos y ancho de la cara, en fracción de la fuente
    esc = max(W / float(crudo.shape[1]), H / float(crudo.shape[0]))
    zoom = max(1.0, s.get("llena", .46 if PE.fmt(W, H) == "h" else .72) * u / (cw * crudo.shape[1] * esc)) * (1 + .05 * i / float(s["dur"]))
    alto_cara = cw * crudo.shape[1] / crudo.shape[0]
    img = _clip(R, s["src"], s.get("in", 0) + i / float(R.fps) * esp, W, H, (cx, oy + alto_cara * .22), zoom)
    # posición real de los ojos dentro del cuadro
    bw, bh = crudo.shape[1] * esc * zoom, crudo.shape[0] * esc * zoom
    ox = np.clip(bw * cx - W / 2, 0, bw - W)
    oyy = np.clip(bh * (oy + alto_cara * .22) - H / 2, 0, bh - H)
    ex, ey, fw = bw * cx - ox, bh * oy - oyy, cw * bw
    cambia = s.get("rebanadas_en", int(s["dur"] * .52))
    g = _quema(img, u)
    bl = s.get("cambia_cada", 5)
    if i < cambia:
        nb = i // bl
        neg = nb % 3 == 1                                      # positivo, negativo, positivo…
        if neg:
            g = 255 - g
        f = _tono(g)
        if i % bl == 0 and i:                                  # el primer cuadro de cada bloque sale movido
            f = cv2.blur(f, (1, int(.09 * u) | 1))
        r = _rng("tubos", k)
        cla, osc = "#e8e6d6", "#070d10"
        lay = np.zeros((H, W), np.uint8)
        nt = s.get("lineas", 3)
        for q in range(nt):                                    # líneas gruesas que cruzan la cara de lado a lado
            e = PE.EASE["out"](PE.clamp((i - 2 - q * 2) / 7.0))
            if e <= 0:
                continue
            yb = ey + fw * (.30 + q * .17) + r.uniform(-.03, .03) * fw
            xs = np.linspace(-.05 * W, 1.05 * W, 60)
            fr, ph = r.uniform(3, 6), r.uniform(0, 6)
            jj = _rng("tj", k, q, i // 3).uniform(-1, 1, 8)
            ys = yb + np.sin(xs / W * fr + ph) * .055 * fw + (r.uniform(-.1, .1) * fw) * (xs / W - .5) + np.interp(xs, np.linspace(0, W, 8), jj) * .008 * u
            P = np.stack([xs, ys], 1)
            P = P if q % 2 else P[::-1]
            cv2.polylines(lay, [np.int32(P[:max(2, int(60 * e))] * 8)], False, 255, max(1, int(r.uniform(.0025, .0075) * u)), cv2.LINE_AA, 3)
        sh = cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .01 * u / 4)
        f = _color(f, cv2.resize(sh, (W, H)), osc if neg else cla, .55)
        f = _color(f, lay, cla if neg else osc)
        fin = np.zeros((H, W), np.uint8)
        for q in range(s.get("trazos", 0)):                    # tiza fina que baja de los ojos y rodea la cara
            t0 = 5 + q * 1.6
            if i < t0:
                continue
            e = PE.clamp((i - t0) / 6.0)
            lado = -1 if q % 2 else 1
            x_, y_ = ex + lado * r.uniform(.12, .3) * fw, ey + r.uniform(-.06, .1) * fw
            P = [[x_, y_]]
            for z in range(6):
                P.append([P[-1][0] + r.uniform(-.16, .16) * fw, P[-1][1] + r.uniform(.05, .24) * fw])
            C = _curva(P, 10)
            C = C + np.interp(np.arange(len(C)), np.linspace(0, len(C), 12), _rng("tz", k, q, i // 3).uniform(-1, 1, 12))[:, None] * .004 * u
            _trazo(fin, C[:max(2, int(len(C) * e))], .0045 * u, 235, .3)
        for lado in ((-1, 1) if s.get("trazos", 0) else ()):   # garabato sobre cada ojo
            e = PE.clamp((i - 6) / 8.0)
            if e > 0:
                a = np.linspace(0, 6 * math.pi, 70)[:max(2, int(70 * e))]
                rr = (.055 + .02 * np.sin(a * .7)) * fw
                _trazo(fin, np.stack([ex + lado * .19 * fw + np.cos(a) * rr * 1.5, ey + np.sin(a) * rr * .8], 1), .004 * u, 240, .2)
        gz = cv2.resize((_rng("gz", k, i // 3).rand(H // 2, W // 2) > .22).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR)
        f = _color(f, cv2.bitwise_and(fin, gz), "#f1efe2")
        if s.get("palabra") and i > cambia * .35:
            tm = PE.fit_w(PE.text_rgba(s["palabra"], int(.13 * u), MANO, "#efeddd", 0), W * .5)
            PE.blit(f, tm, ex, max(.12 * H, ey - fw * .62) + _rng("pj", i // 3).uniform(-1, 1) * .003 * u)
    else:                                                      # franjas de los ojos, repetidas y a distinta escala
        loc = i - cambia
        blq = loc // s.get("cada", 4)
        r = _rng("reb", k, blq // 2)
        hor = PE.fmt(W, H) == "h"
        hb, wb = max(8, int(fw * (.23 if hor else .30))), int(min(W, fw * (1.30 if hor else 1.12)))
        ya, xa = int(np.clip(ey - hb / 2, 0, H - hb)), int(np.clip(ex - wb / 2, 0, W - wb))
        ojo = g[ya:ya + hb, xa:xa + wb]
        lo_, hi_ = np.percentile(ojo, (4, 96))                 # las franjas se nivelan solas: una vela en el cuadro ya no las apaga
        ojo = np.clip((ojo.astype(np.float32) - lo_) * 255 / max(12.0, hi_ - lo_), 0, 255).astype(np.uint8)
        out = np.zeros((H, W), np.uint8)
        y, q = -int(r.uniform(0, .08) * H), 0
        n_vis = 2 + loc * 2                                        # se van sumando, muy rápido
        while y < H:
            z = r.uniform(1.0, 1.32)
            w2 = int(W * z)
            h2 = max(8, int(hb * w2 / float(wb) * r.uniform(.72, 1.0)))
            fr = cv2.resize(ojo, (w2, h2), interpolation=cv2.INTER_CUBIC)
            dx = int(np.clip((w2 - W) / 2 + r.uniform(-.06, .06) * W + math.sin(i * .5 + q) * .006 * u, 0, w2 - W))
            fr = fr[:, dx:dx + W]
            if q % 4 == 3:
                fr = cv2.flip(fr, 1)
            if q < n_vis:
                a, b = max(0, y), min(H, y + h2)
                if b > a:
                    out[a:b] = fr[a - y:b - y]
                    cor = np.int32(np.interp(np.arange(W), np.linspace(0, W, 60), r.uniform(-1, 1, 60)) * .006 * u + b)   # corte de tijera irregular
                    P = np.stack([np.arange(W), np.clip(cor, 0, H)], 1)[::4]
                    cv2.polylines(out, [np.int32(P)], False, 6, max(2, int(.008 * u)), cv2.LINE_AA)
            y += int(h2 * .94)
            q += 1
        f = _tono(out)
        if s["dur"] - i <= 3:                                  # sale barrido
            f = cv2.blur(f, (int(.22 * W) | 1, 1))
    return _sub(_grano(f, i, .17), dict(s, sub_estilo=s.get("sub_estilo", "maquina")), W, H, i)


# ----------------------------------------------------------------------------- ráfaga de materia pintada
def _rampa(x, pal):
    p = np.array([_bgr(h) for h in pal], np.float32)
    x = np.clip(x, 0, 1) * (len(p) - 1.0001)
    i0 = np.floor(x).astype(np.int32)
    t = (x - i0)[..., None]
    return p[i0] * (1 - t) + p[i0 + 1] * t


def _materia(W, H, u, r, tipo, pal):
    a, b, c = [pal[q] for q in r.permutation(len(pal))[:3]]
    if tipo == 0:                                              # papel de color rasgado sobre otro papel, con renglones de tinta
        f = _papel(W, H, "#cdbfa5", 51)
        for q in range(int(H / (.052 * u)) + 1):
            y, x = (q + .5) * .052 * u + r.uniform(-.004, .004) * u, .05 * W
            while x < W * .96:
                L = r.uniform(.012, .06) * u
                n = max(3, int(L / (.006 * u)))
                P = np.stack([np.linspace(x, x + L, n), y + r.uniform(-1, 1, n) * .008 * u], 1)
                cv2.polylines(f, [np.int32(P * 8)], False, _bgr("#3a2f2a"), max(1, int(.0022 * u)), cv2.LINE_AA, 3)
                x += L + r.uniform(.012, .03) * u
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ang = r.uniform(-.7, .7) + (math.pi if r.rand() < .5 else 0)
        d = ((xx - W / 2) * math.cos(ang) + (yy - H / 2) * math.sin(ang)) / u + r.uniform(-.12, .12)
        d += (_ruido(W, H, .12 * u, 52) - .5) * .10 + (_ruido(W, H, .02 * u + 6, 53, 2) - .5) * .022
        som = np.exp(-np.clip(d, 0, 9) / .028) * (d > 0) * .5
        f = _color(f, (som * 255).astype(np.uint8), "#1a1410")
        f = _color(f, (np.clip((.010 - d) / .003, 0, 1) * 255).astype(np.uint8), "#e6dac2")
        return _mezcla(f, _papel(W, H, a, 54), (np.clip((-.004 - d) / .003, 0, 1) * 255).astype(np.uint8))
    if tipo == 1:                                              # brochazos cruzados
        f = _papel(W, H, a, 55)
        for q in range(7):
            col = [b, c, "#cdbfa5", b][q % 4]
            if q % 2 == 0:
                y = r.uniform(.05, .95) * H
                P = np.stack([np.linspace(-.05 * W, W * r.uniform(.7, 1.1), 60), y + np.sin(np.linspace(0, 2.5, 60) + r.uniform(0, 6)) * .03 * u + np.linspace(0, r.uniform(-.1, .1) * H, 60)], 1)
            else:
                x = r.uniform(.05, .95) * W
                P = np.stack([x + np.sin(np.linspace(0, 2.5, 60) + r.uniform(0, 6)) * .03 * u, np.linspace(-.05 * H, H * r.uniform(.6, 1.1), 60)], 1)
            _brocha(f, P if r.rand() < .5 else P[::-1], r.uniform(.12, .26) * u, col, r, r.uniform(.45, .9))
        return f
    if tipo == 2:                                              # fuego: cintas verticales desenfocadas pasadas por una rampa
        q4 = np.zeros((H // 4, W // 4), np.float32)
        for q in range(int(9 * max(1, W / float(H) * 1.2))):
            n = 40
            ys = np.linspace(H / 4 * 1.1, -H / 4 * .1, n)
            x = r.uniform(0, W / 4)
            xs = x + np.sin(np.linspace(0, r.uniform(3, 7), n) + r.uniform(0, 6)) * r.uniform(.03, .1) * u / 4 + np.linspace(0, r.uniform(-.12, .12) * u / 4, n)
            l, gr = np.zeros_like(q4), r.uniform(.04, .15)
            for j in range(n - 1):
                cv2.line(l, (int(xs[j]), int(ys[j])), (int(xs[j + 1]), int(ys[j + 1])), float(1 - .7 * j / n), max(1, int(gr * u / 4 * (1 - .72 * j / n))), cv2.LINE_AA)
            q4 += cv2.GaussianBlur(l, (0, 0), r.uniform(.010, .035) * u / 4) * r.uniform(.5, 1)
        q4 += (np.linspace(0, 1, H // 4, dtype=np.float32) ** 3)[:, None] * .7
        q4 = cv2.resize(q4, (W, H), interpolation=cv2.INTER_CUBIC)
        return np.clip(_rampa(q4 / 2.1, ["#120705", "#5c1206", "#c8420c", "#f79a1e", "#ffe08a", "#fff8dc"]), 0, 255).astype(np.uint8)
    if tipo == 3:                                              # un solo brochazo enorme sobre papel
        f = _papel(W, H, "#cdbfa5", 56)
        C = _curva([[-.05 * W, H * r.uniform(.3, .7)], [.3 * W, H * r.uniform(.2, .8)], [.65 * W, H * r.uniform(.25, .75)], [1.02 * W, H * r.uniform(.3, .7)]], 40)
        _brocha(f, C, .34 * u, a, r, .8)
        for q in range(26):
            j = r.randint(20, len(C))
            x, y = C[j] + r.normal(0, .16 * u, 2)
            cv2.circle(f, (int(x), int(y)), max(1, int(abs(r.normal(0, .006)) * u) + 1), _bgr(a), -1, cv2.LINE_AA)
        return f
    f = _papel(W, H, "#cdbfa5", 57)                                    # mancha de tinta con salpicaduras y escurridos
    n = _ruido(W, H, .1 * u, 58, 4)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * r.uniform(.35, .65), H * r.uniform(.35, .6)
    d = np.hypot(xx - cx, yy - cy) / u - .2 - (n - .5) * .34
    lay = (np.clip(-d / .004, 0, 1) * 255).astype(np.uint8)
    for q in range(60):
        an, di = r.uniform(0, 6.28), abs(r.normal(.32, .14)) * u
        cv2.circle(lay, (int(cx + math.cos(an) * di), int(cy + math.sin(an) * di)), max(1, int(abs(r.normal(0, .011)) * u) + 1), 255, -1, cv2.LINE_AA)
    for q in range(5):
        x, L = cx + r.uniform(-.16, .16) * u, r.uniform(.1, .4) * u
        cv2.line(lay, (int(x), int(cy + .08 * u)), (int(x), int(cy + .08 * u + L)), 255, max(2, int(r.uniform(.004, .009) * u)), cv2.LINE_AA)
        cv2.circle(lay, (int(x), int(cy + .08 * u + L)), max(2, int(.008 * u)), 255, -1, cv2.LINE_AA)
    return _color(f, lay, "#15110f")


def ig_materia(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    cada = s.get("cada", 4)
    n = i // cada
    r = _rng("mat", k, n)
    pal = s.get("paleta", ["#7c2a20", "#b98a4a", "#2b211c", "#a5532f", "#46423a"])
    tipo = s.get("orden", [0, 1, 2, 3, 4, 2, 1, 0, 3])[n % len(s.get("orden", [0] * 9))]
    f = _memo(("mat", W, H, k, n, tuple(pal)), lambda: _materia(W, H, u, r, tipo, pal), 30)
    z = 1.05 + .035 * (i % cada) / float(cada)                 # cada lámina empuja un poco
    rr = _rng("matz", k, n)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rr.uniform(-1.5, 1.5), z)
    M[1, 2] += (i % cada) * rr.uniform(-.006, .006) * u
    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return _sub(_grano(f, i, .13), dict(s, sub_estilo=s.get("sub_estilo", "maquina")), W, H, i)


# ----------------------------------------------------------------------------- campo de grano en flujo
def ig_grano(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    f = np.full((H, W, 3), _bgr(s.get("fondo", "#0a0807")), np.uint8)
    n = int(s.get("cuantos", 2600) * W * H / (1920.0 * 1080))
    r = _rng("gra", k)
    px, py, lar = r.rand(n) * W, r.rand(n) * H, r.rand(n)
    campo = _ruido(W, H, .55 * u, 21 + k, 2)
    t = i * s.get("vel", .02)
    ang = campo[np.clip(py.astype(int), 0, H - 1), np.clip(px.astype(int), 0, W - 1)] * math.pi * 4 + t * 2 + np.sin(px / W * 3 + t) * .6
    L = (.010 + .026 * lar) * u
    ox, oy = np.cos(ang + 1.3) * t * 40, np.sin(ang + 1.3) * t * 40
    cols = s.get("colores", ["#e8d9bb", "#6d5f4e", "#c98a3c"])
    idx = r.choice(len(cols), n, p=np.array([.38, .42, .20]) if len(cols) == 3 else None)
    dist = np.hypot((px - W / 2) / W, (py - H / 2) / H)
    apaga = np.clip((dist - .10) / .25, .18, 1) if s.get("texto") else np.ones(n)          # alrededor del texto el campo baja de luz
    a = np.stack([(px + ox) % W, (py + oy) % H], 1)
    b = a + np.stack([np.cos(ang) * L, np.sin(ang) * L], 1)
    for c in range(len(cols)):
        for nivel in (.25, .55, 1.0):
            sel = (idx == c) & (np.abs(apaga - nivel) <= .2 + .05 * (nivel == 1.0))
            if sel.any():
                cc = _col(cols[c]) * nivel + _col(s.get("fondo", "#0a0807")) * (1 - nivel)
                cv2.polylines(f, list(np.int32(np.stack([a[sel], b[sel]], 1) * 8)), False, tuple(float(v) for v in cc), max(1, int(.0024 * u)), cv2.LINE_AA, 3)
    if s.get("texto"):
        x0, y0, x1, y1 = _seg(W, H)
        tm = _txt(s["texto"], _px_cap(_ft(s.get("fuente"), "serif"), s.get("alto", .070) * u), _ft(s.get("fuente"), "serif"), s.get("tinta", "#f3e7cf"), 0, (x1 - x0) * .9)
        pad = int(.1 * u)
        v = cv2.GaussianBlur(cv2.copyMakeBorder(tm[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), .035 * u)
        e = PE.EASE["out"](PE.clamp((i + 1) / 10.0))
        PE.blit(f, np.dstack([np.zeros(v.shape + (3,), np.uint8), v]), W / 2, H / 2, e)
        PE.blit(f, tm, W / 2, H / 2, e, .97 + .03 * e + .02 * i / float(s["dur"]))
    return _sub(_grano(f, i, .08), s, W, H, i)


def _irisado(ang, i):
    """Luz de vela alrededor de un contorno: del crema al ámbar, y va girando."""
    b = .5 + .5 * np.cos(ang * 2 + i * .05)
    return np.stack([60 + 100 * b, 140 + 70 * b, np.full_like(b, 245)], -1).astype(np.float32)


def _fondo_luz(R, s, n, i, W, H, u):
    """Fondo para las escenas de luz: un plano oscurecido y frío, o un degradado con motas desenfocadas."""
    if s.get("srcs"):
        src, t0 = _fuente(s["srcs"][n % len(s["srcs"])], s.get("in", .2)); f = _clip(R, src, t0 + (i % s.get("cada", 9)) / float(R.fps), W, H, (.5, .5), 1.04 + .002 * (i % 30))
        g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.addWeighted(f, .5, g, .5, 0)
        return cv2.convertScaleAbs(f, alpha=s.get("oscurece", .42))
    pal = s.get("fondos", ["#2a140b", "#1d0f0c", "#33190c", "#170d0b"])

    def gen():
        w, h = W // 4, H // 4
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = _rng("fl", n)
        d = np.hypot((xx / w - r.uniform(.3, .7)) * W / u, (yy / h - r.uniform(.3, .7)) * H / u)
        g = np.exp(-(d / .8) ** 2)[..., None] * _col(pal[n % len(pal)]) * 1.5 + 6
        for q in range(30):
            x, y, rr = r.uniform(0, w), r.uniform(0, h), r.uniform(.006, .05) * u / 4
            l = np.zeros((h, w), np.float32)
            cv2.circle(l, (int(x), int(y)), max(1, int(rr)), .7, -1, cv2.LINE_AA)
            cv2.circle(l, (int(x), int(y)), max(1, int(rr)), 1.0, 1, cv2.LINE_AA)
            g += cv2.GaussianBlur(l, (0, 0), 1.2)[..., None] * _col(pal[n % len(pal)]) * r.uniform(.3, 1.1)
        return cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    return _memo(("fl", W, H, n % len(pal), tuple(pal)), gen).copy()


def ig_metamorfosis(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    cada = s.get("cada", 9)
    n, loc = i // cada, i % cada
    pasos = max(2, s.get("pasos", int(math.ceil(s["dur"] / float(cada)))))
    f = _fondo_luz(R, s, n, i, W, H, u)
    t = min(1.0, (n + .25 * PE.EASE["out"](PE.clamp(loc / 5.0))) / float(pasos - 1))         # de mancha a forma, un salto por destello
    a = np.linspace(0, 2 * math.pi, 220, endpoint=False)
    r = _rng("meta", k)
    irr = sum(r.uniform(.4, 1) * np.sin(a * q + r.uniform(0, 6) + n * .9) for q in (2, 3, 5, 7)) * .085 * (1 - t) ** .8
    lob = s.get("lobulos", 5)
    es_llama = s.get("forma", "llama") == "llama"
    rr = s.get("radio", .16) * u * (1 + irr * (.8 if es_llama else 1) + (0 if es_llama else t * s.get("fuerza", .42) * np.cos(a * lob))) * (1 + .02 * math.sin(i * .3))
    cx, cy = W / 2, H * (.45 if s.get("sub") else .5)
    P = np.stack([np.cos(a - math.pi / 2) * rr, np.sin(a - math.pi / 2) * rr], 1)
    if es_llama:                                              # de mancha a llama: el mismo contorno, punto por punto
        P = P * (1 - t) + _llama(a, i * .35) * s.get("radio", .16) * u * 1.12 * t
    P = (P + (cx, cy)) / 2
    m = np.zeros((H // 2, W // 2), np.uint8)
    cv2.fillPoly(m, [np.int32(P * 8)], 255, cv2.LINE_AA, 3)
    di = cv2.distanceTransform(m, cv2.DIST_L2, 5) * 2 / u
    do = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) * 2 / u
    yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    ang = np.arctan2(yy - cy / 2, xx - cx / 2)
    tex = cv2.resize(_ruido(W, H, .2 * u, 81, 3), (W // 2, H // 2))
    dentro = (m / 255.0) * (.16 + .42 * _suave(0, .20, di) + .5 * (tex - .5))               # interior lechoso con vetas
    filo = np.where(m > 127, np.exp(-di / .010), np.exp(-do / .006))
    luz = dentro[..., None] * _col(s.get("color", "#fff1d6")) + _irisado(ang + di * 26 + tex * 3, i) * (np.exp(-di / .035) * (m / 255.0) * .62)[..., None]
    luz += filo[..., None] * 255 + (np.exp(-do / .06) * (1 - m / 255.0))[..., None] * _irisado(ang, i) * .34 + np.exp(-do / .22)[..., None] * _col(s.get("color", "#fff1d6")) * .18
    f = cv2.add(f, cv2.resize(np.clip(luz, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
    if n and loc < s.get("destello", 2):
        q = 1 - loc / float(s.get("destello", 2))
        f = cv2.convertScaleAbs(f, alpha=1 + .35 * q, beta=16 * q)
    return _sub(_grano(f, i, .09), s, W, H, i)


# ----------------------------------------------------------------------------- pintura a icono
def _poli(forma, n=60):
    if forma == "estrella":
        return [[math.sin(q * math.pi / 5) * (1 if q % 2 == 0 else .42), -math.cos(q * math.pi / 5) * (1 if q % 2 == 0 else .42)] for q in range(10)]
    if forma == "gota":
        a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
        return (_llama(a) * .82).tolist()
    if forma == "corazon":
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        return np.stack([np.sin(a) ** 3, -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16], 1).tolist()
    if forma == "rombo":
        return [[0, -1], [.72, 0], [0, 1], [-.72, 0]]
    if forma == "cuadro":
        return [[-.8, -.8], [.8, -.8], [.8, .8], [-.8, .8]]
    return [[math.cos(a), math.sin(a)] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def ig_pintura(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    dur = float(s["dur"])
    ini_forma, fin_forma = int(dur * s.get("forma_en", .5)), int(dur * s.get("colapsa_en", .78))
    osc = s.get("fondo_fin", "#0a0706")
    if i < ini_forma:                                          # 1) manchas simétricas que invaden, con otra paleta cada pocos cuadros
        base = _clip(R, s["src"], s.get("in", 0) + i / float(R.fps), W, H) if s.get("src") else _papel(W, H, s.get("fondo", "#14171d"), 33)
        paso = i // 2
        e = (paso * 2 + 2) / float(ini_forma)
        cb = s.get("cambia_cada", max(6, ini_forma // 4))
        q = i // cb
        pals = s.get("paletas", [["#120805", "#6b2413", "#c0662c", "#f1d3a0"], ["#0d0a08", "#4a3423", "#a5814f", "#ead9b6"], ["#170706", "#7c2a20", "#d08a3e", "#f6e2b8"]])
        q4w, q4h = W // 2, H // 2
        n1, n2, n3 = [cv2.resize(_ruido(W, H, z * u, sd, 3), (q4w, q4h)) for z, sd in ((.6, 91), (.42, 92 + q % 3), (.30, 95))]
        yy, xx = np.mgrid[0:q4h, 0:q4w].astype(np.float32)
        d = .10 * u / 2                                        # el ruido se deforma a sí mismo: bordes de pintura, no nubes
        xm = np.abs(xx - q4w / 2) if s.get("simetria", True) else xx
        X, Y = xm + (n1 - .5) * d * 6, yy + (n3 - .5) * d * 5 + i * .0025 * u
        v = cv2.remap(n2, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        v2 = cv2.remap(n3, X * 1.0, Y * 1.0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        campo = cv2.resize(v * .72 + v2 * .28, (W, H), interpolation=cv2.INTER_CUBIC)
        tex = cv2.resize(v2, (W, H), interpolation=cv2.INTER_CUBIC)
        lim = .86 - .86 * PE.clamp(e) ** .9
        gy, gx = np.gradient(cv2.GaussianBlur(tex, (0, 0), .006 * u))
        luz = np.clip((-gx - gy) * .035 * u, -.13, .13)         # relieve de la pintura
        pin = np.clip(_rampa(np.clip((tex - .18) / .64, 0, 1), pals[q % len(pals)]) * (1 + luz)[..., None], 0, 255).astype(np.uint8)
        m = np.clip((campo - lim) / .012, 0, 1)
        som = np.clip((cv2.blur(np.roll(m, int(.008 * u), 0), (int(.02 * u) | 1,) * 2) - m), 0, 1) * .5
        f = _color(base, (som * 255).astype(np.uint8), "#000000")
        f = _mezcla(f, pin, (m * 255).astype(np.uint8))
        if i % cb == 0 and i:
            f = cv2.convertScaleAbs(f, alpha=1.12, beta=6)
        return _sub(_grano(f, i, .10), s, W, H, i)
    # 2) la forma de luz: degradado por distancia al contorno; 3) colapsa a un icono chico y se queda
    e = PE.EASE["inout"](PE.clamp((i - ini_forma) / float(max(1, fin_forma - ini_forma))))
    rad = PE.lerp(1.15, s.get("punto", .07), e ** .8) * u
    if i > fin_forma:
        rad *= 1 + .16 * math.exp(-(i - fin_forma) * .35) * math.cos((i - fin_forma) * .9)   # asienta con un rebote corto
    qw, qh = W // 2, H // 2
    m = np.zeros((qh, qw), np.uint8)
    giro = (1 - e) * .5
    P = np.array(_poli(s.get("forma", "gota")), np.float32) @ np.array([[math.cos(giro), -math.sin(giro)], [math.sin(giro), math.cos(giro)]], np.float32).T
    cv2.fillPoly(m, [np.int32((P * rad + (W / 2, H * (.45 if s.get("sub") else .5))) / 2 * 8)], 255, cv2.LINE_AA, 3)
    di = cv2.distanceTransform(m, cv2.DIST_L2, 5) * 2 / rad
    do = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) * 2 / rad
    v = np.where(m > 127, .52 - di * 1.0, .52 + do * .75)
    col = _rampa(np.clip(v, 0, 1), s.get("paleta_forma", ["#1a0a06", "#6b2413", "#c0662c", "#ffd9a0", "#d9762f", "#5a1d10", "#0f0706"]))
    fin = np.empty_like(col)
    fin[:] = _col(osc)
    a = PE.clamp((e - .55) / .35)                              # al hacerse chica se vuelve blanca sobre el fondo liso
    ic = fin * (1 - m[..., None] / 255.0) + 250.0 * (m[..., None] / 255.0) + (np.exp(-do * .9) * (1 - m / 255.0))[..., None] * _col("#ff9a45") * .30 * (1 - a * .7)
    f = cv2.resize(np.clip(col * (1 - a) + ic * a, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    if i > fin_forma - 1:                                      # nítido en reposo
        f = np.empty_like(f)
        f[:] = _bgr(osc)
        lay = np.zeros((H, W), np.uint8)
        cv2.fillPoly(lay, [np.int32((P * rad + (W / 2, H * (.45 if s.get("sub") else .5))) * 8)], 255, cv2.LINE_AA, 3)
        f = _luz(f, lay, "#ff9a45", u, .45, 250)
    if i - ini_forma < 3:
        f = cv2.convertScaleAbs(f, alpha=1.3 - .1 * (i - ini_forma), beta=18 - 6 * (i - ini_forma))
    return _sub(_grano(f, i, .08), s, W, H, i)


# ----------------------------------------------------------------------------- fichas que se multiplican
def _icono(nombre, lado, tinta="#141210", acento="#d7402b", papel="#efeae2"):
    """Iconos propios de recorte: bandeja, avion, caja, foco, reloj, sobre, moneda, rayo, corazon."""
    S = 4
    n = int(lado * S)
    im = np.zeros((n, n, 4), np.uint8)
    T, A, B = _bgr(tinta) + (255,), _bgr(acento) + (255,), _bgr(papel) + (255,)
    P = lambda pts, c=T: cv2.fillPoly(im, [np.int32(np.array(pts) * n)], c, cv2.LINE_AA)
    Ln = lambda pts, c=T, g=.045: cv2.polylines(im, [np.int32(np.array(pts) * n)], False, c, max(1, int(g * n)), cv2.LINE_AA)
    Ci = lambda x, y, r, c=T, g=-1: cv2.circle(im, (int(x * n), int(y * n)), int(r * n), c, g if g < 0 else max(1, int(g * n)), cv2.LINE_AA)
    if nombre == "vela":
        P([[.36, .40], [.63, .38], [.65, .96], [.34, .97]]); P([[.41, .45], [.585, .435], [.60, .915], [.395, .925]], B)
        for q in range(3):
            Ln([[.395, .60 + q * .13], [.60, .52 + q * .13]], A, .045)
        Ln([[.495, .40], [.50, .30]], T, .030)
        P([[.50, .02], [.585, .16], [.57, .25], [.50, .295], [.43, .25], [.415, .16]], A); P([[.502, .12], [.54, .19], [.50, .255], [.462, .19]], B)
    elif nombre == "bandeja":
        P([[.17, .32], [.8, .3], [.95, .6], [.94, .86], [.07, .88], [.06, .6]])
        P([[.25, .4], [.73, .38], [.82, .58], [.64, .59], [.6, .7], [.4, .71], [.36, .6], [.17, .61]], B)
        Ci(.83, .24, .15, A)
        Ln([[.8, .18], [.84, .16], [.84, .32]], B, .035)
    elif nombre == "avion":
        P([[.04, .5], [.96, .1], [.62, .92], [.44, .62]])
        P([[.17, .49], [.8, .2], [.45, .53]], B)
        P([[.5, .6], [.86, .22], [.61, .8]], B)
        Ln([[.44, .62], [.4, .86], [.53, .72]], T, .04)
    elif nombre == "caja":
        P([[.1, .42], [.5, .55], [.5, .95], [.12, .82]]); P([[.9, .42], [.5, .55], [.5, .95], [.88, .82]])
        P([[.17, .5], [.46, .6], [.46, .87], [.18, .77]], B); P([[.83, .5], [.54, .6], [.54, .87], [.82, .77]], B)
        P([[.1, .42], [.0, .26], [.38, .36], [.5, .55]]); P([[.9, .42], [1.0, .26], [.62, .36], [.5, .55]])
        for x, y, x2, y2 in ((.5, .2, .5, .04), (.34, .22, .24, .08), (.66, .22, .76, .08)):
            Ln([[x, y], [x2, y2]], A, .05)
    elif nombre == "foco":
        Ci(.5, .38, .30); Ci(.5, .38, .225, B); P([[.37, .6], [.63, .6], [.6, .74], [.4, .74]])
        Ln([[.42, .82], [.58, .82]], T, .06); Ln([[.45, .92], [.55, .92]], T, .06); Ln([[.42, .36], [.47, .48], [.53, .36], [.58, .48]], A, .045)
    elif nombre == "reloj":
        Ci(.5, .5, .44); Ci(.5, .5, .345, B); Ln([[.5, .27], [.5, .52], [.67, .6]], T, .055); Ci(.5, .51, .05, A)
    elif nombre == "sobre":
        P([[.05, .22], [.95, .2], [.95, .8], [.05, .82]]); P([[.12, .29], [.88, .27], [.5, .57]], B); P([[.12, .39], [.36, .58], [.12, .75]], B); P([[.88, .38], [.64, .57], [.88, .73]], B)
        Ci(.9, .2, .12, A)
    elif nombre == "moneda":
        Ci(.5, .5, .45); Ci(.5, .5, .36, B); Ci(.5, .5, .31, T, .025); Ln([[.62, .37], [.5, .31], [.4, .38], [.48, .49], [.6, .57], [.52, .68], [.38, .63]], T, .06); Ln([[.5, .24], [.5, .76]], A, .045)
    elif nombre == "corazon":
        Q = np.array(_poli("corazon")) * .44 + .5
        P(Q.tolist()); P(((Q - .5) * .62 + .5 + (0, .0)).tolist(), A)
    else:
        P([[.6, .02], [.16, .56], [.45, .56], [.34, .98], [.86, .4], [.55, .4]])
    return cv2.resize(im, (int(lado), int(lado)), interpolation=cv2.INTER_AREA)


def ig_fichas(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    pasos = s.get("fichas") or [{"a": s.get("a", "una"), "icono": s.get("icono", "vela"), "b": s.get("b", "vela")}]
    pap, acc, tin = s.get("papel", "#cdbfa5"), s.get("acento", "#8a2f20"), s.get("tinta", "#17120f")
    cada, cmul = s.get("cada", 16), s.get("cada_mult", 11)
    n1 = len(pasos) * cada
    px = _px_cap(_ft("sans_negrita"), s.get("alto", .036 if not v else .046) * u)
    if i < n1:                                                 # palabra · icono · palabra
        q, loc = i // cada, i % cada
        rojo = q % 2 == 1
        f = cv2.multiply(_papel(W, H, pap, 61 + q % 2), _luz_vela(W, H, .30, .12, .30, 1.5), scale=1.25 / 255.0)
        d = pasos[q]
        lado = int(s.get("icono_tam", .36) * u)
        ic = _icono(d.get("icono", "rayo"), lado, tin, acc, pap)
        ta, tb = _txt(d.get("a", ""), px, _ft(s.get("fuente"), "sans_negrita"), tin, 0, (x1 - x0) * .8), _txt(d.get("b", ""), px, _ft(s.get("fuente"), "sans_negrita"), tin, 0, (x1 - x0) * .8)
        e = PE.EASE["out"](PE.clamp((loc - 2) / 4.0))
        gi = _rng("fg", k, i // 4).uniform(-3, 3)              # el recorte se mueve cada 4 cuadros, como stop-motion
        M = cv2.getRotationMatrix2D((lado / 2, lado / 2), gi, .92)
        ic = cv2.warpAffine(ic, M, (lado, lado), flags=cv2.INTER_AREA)
        cx, cy, gap = W / 2, (H / 2 if not v else y0 + (y1 - y0) * .5), .05 * u
        if loc >= 2:
            sm = np.zeros_like(ic)
            sm[..., 3] = cv2.GaussianBlur(ic[..., 3], (0, 0), .006 * u)
            PE.blit(f, sm, cx + .006 * u, cy + .009 * u, .28, .7 + .3 * e)
            PE.blit(f, ic, cx, cy, 1.0, .7 + .3 * e + .08 * math.sin(math.pi * PE.clamp((loc - 2) / 6.0)))
        if not v:
            PE.blit(f, ta, cx - lado / 2 - gap - ta.shape[1] / 2, cy, 1.0)
            if loc >= 5:
                PE.blit(f, tb, cx + lado / 2 + gap + tb.shape[1] / 2, cy, 1.0)
        else:
            PE.blit(f, ta, cx, cy - lado / 2 - gap - ta.shape[0] / 2, 1.0, 1.25)
            if loc >= 5:
                PE.blit(f, tb, cx, cy + lado / 2 + gap + tb.shape[0] / 2, 1.0, 1.25)
        return _sub(_grano(f, i, .07), s, W, H, i)
    m = min(s.get("niveles", 3) - 1, (i - n1) // cmul)         # multiplicación: 4 → 16 → 64
    loc = i - n1 - m * cmul
    rojo = (len(pasos) + m) % 2 == 1
    f = cv2.multiply(_papel(W, H, pap, 61 + (len(pasos) + m) % 2), _luz_vela(W, H, .30, .12, .30, 1.5), scale=1.25 / 255.0)
    g = 2 ** (m + 1)
    frase = s.get("remate", "y luego ya no caben en el pastel").split()
    una = _txt(" ".join(frase), px, _ft(s.get("fuente"), "sans_negrita"), tin, 0).shape[1]
    if una > (x1 - x0) * .94 and una * .72 < (x1 - x0) * .94:   # si cabe en un renglón con un poco menos de cuerpo, un renglón
        px *= (x1 - x0) * .93 / una
    nv = max(1, int(math.ceil(len(frase) * (m + 1) / float(s.get("niveles", 3)))))
    lin, cur = [], ""                                          # la frase completa define el espacio; se va llenando
    for w in frase:
        if cur and _txt(cur + " " + w, px, _ft(s.get("fuente"), "sans_negrita"), tin, 0).shape[1] > (x1 - x0) * .94:
            lin.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lin.append(cur)
    fr = len(lin) * px * 1.25 + .05 * u                        # franja libre para la frase
    alto = ((y1 - y0) - fr) / 2.0
    cw, chh = (x1 - x0) / g, alto / (g / 2)
    lado = int(min(cw, chh) * (.78 if g > 2 else .74))
    ic = _icono(pasos[m % len(pasos)].get("icono", "rayo"), max(12, lado), tin, acc, pap)
    for r_ in range(g):
        for c_ in range(g):
            t0 = _rng("fm", k, m, r_, c_).uniform(0, 3.5)
            if loc + 1 < t0:
                continue
            e = PE.EASE["out"](PE.clamp((loc + 1 - t0) / 3.0))
            y = y0 + (r_ + .5) * chh if r_ < g // 2 else y0 + alto + fr + (r_ - g // 2 + .5) * chh
            gi = _rng("fg2", r_, c_, i // 4).uniform(-5, 5)
            M = cv2.getRotationMatrix2D((ic.shape[1] / 2, ic.shape[0] / 2), gi, .92)
            PE.blit(f, cv2.warpAffine(ic, M, ic.shape[1::-1], flags=cv2.INTER_LINEAR), x0 + (c_ + .5) * cw, y, 1.0, .5 + .5 * e)
    cy, puesto = y0 + alto + fr / 2 - (len(lin) - 1) * px * .625, 0
    for l in lin:
        ws = l.split()
        vis = max(0, min(len(ws), nv - puesto))
        puesto += len(ws)
        ful = _txt(l, px, _ft(s.get("fuente"), "sans_negrita"), tin, 0, x1 - x0)
        if vis:
            par = _txt(" ".join(ws[:vis]), px, _ft(s.get("fuente"), "sans_negrita"), tin, 0)
            z = ful.shape[1] / float(_txt(l, px, _ft(s.get("fuente"), "sans_negrita"), tin, 0).shape[1])
            xa = W / 2 - ful.shape[1] / 2 if v else x0
            PE.blit(f, par, xa + par.shape[1] * z / 2, cy, 1.0, z)
        cy += px * 1.25
    return _sub(_grano(f, i, .07), s, W, H, i)


# ----------------------------------------------------------------------------- POST: estrobo de exposición
def ig_estrobo(frame, p, i, s, R):
    paso = p.get("paso", 2)
    fase = ((i - p.get("start", 0)) // paso) % 4
    if fase == 0:
        return frame
    if fase == 1:                                              # quemado: las luces se comen el cuadro
        g = cv2.GaussianBlur(cv2.resize(frame, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 6)
        return cv2.add(cv2.convertScaleAbs(frame, alpha=p.get("quema", 1.55), beta=6), cv2.convertScaleAbs(cv2.resize(g, frame.shape[1::-1]), alpha=.35))
    if fase == 2:
        return cv2.convertScaleAbs(frame, alpha=.05)
    H = frame.shape[0]
    a, b = [int(H * z) for z in p.get("franja", [.36, .6])]
    f = cv2.convertScaleAbs(frame, alpha=.8)
    f[a:b] = cv2.bitwise_not(frame[a:b])
    return f


# ----------------------------------------------------------------------------- transiciones de recorte
def ig_astillas(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    e = PE.EASE["in"]((i + 1) / float(n + 1))
    r = _rng("ast", seed)
    f = B.copy()
    y = 0
    while y < H:                                               # tiras de alto desigual: cada una sale a su velocidad, estirada
        h = int(np.clip(abs(r.normal(.028, .02)), .006, .09) * H) + 2
        tira = A[y:y + h]
        v = r.uniform(.55, 1.9)
        d = int(e * W * v * 1.15) * (1 if r.rand() < .62 else -1)
        kx = max(1, int(abs(d) * .3)) | 1
        tira = cv2.blur(tira, (kx, 1))
        if d > 0:
            a, b = d, W
            if b > a:
                f[y:y + h, a:b] = tira[:, :b - a]
        else:
            b = W + d
            if b > 0:
                f[y:y + h, :b] = tira[:, W - b:]
        y += h
    return f


def ig_remolino(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    e = (i + 1) / float(n + 1)
    a = math.sin(e * math.pi) * p.get("fuerza", 3.4)
    a = a if e < .5 else -a                                    # se enrosca con el plano viejo y se desenrosca con el nuevo
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - W / 2, yy - H / 2
    d = np.hypot(dx, dy)
    w = np.exp(-d / (min(W, H) * .42))
    c, s_ = np.cos(a * w), np.sin(a * w)
    z = 1 - .35 * abs(a) / 3.4 * w
    mx, my = W / 2 + (dx * c - dy * s_) * z, H / 2 + (dx * s_ + dy * c) * z
    rem = lambda I: cv2.remap(I, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    m = PE.clamp((e - .4) / .2)
    f = rem(A) if m <= 0 else rem(B) if m >= 1 else cv2.addWeighted(rem(A), 1 - m, rem(B), m, 0)
    return cv2.convertScaleAbs(f, alpha=1 + .35 * math.sin(e * math.pi) ** 4)


def ig_motas(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    e = (i + 1) / float(n + 1)
    c = max(6, int(p.get("celda", .026) * min(W, H)))
    r = _rng("mot", seed)
    gy, gx = H // c + 2, W // c + 2
    ret = cv2.GaussianBlur(cv2.resize(r.rand(gy // 3 + 2, gx // 3 + 2).astype(np.float32), (gx, gy), interpolation=cv2.INTER_CUBIC), (0, 0), .5) * .5 + r.rand(gy, gx).astype(np.float32) * .15
    rad = np.clip((e * 1.35 - ret) / .5, 0, 1) * .78                                       # cada mota crece con su propio retraso, por zonas
    R_ = cv2.resize(rad, (gx * c, gy * c), interpolation=cv2.INTER_NEAREST)[:H, :W]
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx % c) - c / 2.0 + .5, (yy % c) - c / 2.0 + .5) / c
    m = (np.clip((R_ - d) * c * .8 + .5, 0, 1) * (R_ > 0) * 255).astype(np.uint8)
    return _mezcla(A, B, m)


def ig_adelantado(A, B, i, n, p, seed):
    H, W = B.shape[:2]
    e = (i + 1) / float(n + 1)
    corte = p.get("fondo_en", .62)
    if e >= corte:                                             # …y luego llega su fondo con un destello
        q = 1 - (e - corte) / (1 - corte)
        return cv2.convertScaleAbs(B, alpha=1 + q * .30, beta=q * 8)
    m = _persona(B) if p.get("mascara", "persona") == "persona" else None
    if m is None or m.mean() < 4:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cx, cy = p.get("centro", (.5, .5))
        rx, ry = p.get("radio", (.24, .36))
        m = (np.clip((1.0 - np.hypot((xx - cx * W) / (rx * W), (yy - cy * H) / (ry * H))) / .04, 0, 1) * 255).astype(np.uint8)
    k = PE.EASE["out"](PE.clamp(e / corte * 1.15))             # el sujeto del plano nuevo entra primero, sobre el plano viejo
    dx, dy = (1 - k) * W * p.get("desde", .0), (1 - k) * H * p.get("sube", .55)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    mm = cv2.warpAffine(m, M, (W, H))
    bor = cv2.dilate(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(.012 * min(W, H))) | 1,) * 2))
    f = _color(cv2.convertScaleAbs(A, alpha=1 - .25 * k), cv2.warpAffine(cv2.GaussianBlur(cv2.resize(bor, (W // 4, H // 4)), (0, 0), 5), np.float32([[4, 0, .012 * W], [0, 4, .012 * W]]), (W, H)), "#000000", .5)
    if p.get("contorno"):                                     # contorno de recorte, solo si lo pides
        f = _color(f, bor, p["contorno"])
    return _mezcla(f, cv2.warpAffine(B, M, (W, H), borderMode=cv2.BORDER_REPLICATE), mm)


# ----------------------------------------------------------------------------- letra chica, palabra por palabra
LETRAS = {"bodoni": "BodoniModa-var.ttf", "cursiva": "InstrumentSerif-Italic.ttf", "serif": "InstrumentSerif-Regular.ttf", "lectura": "PTSerif-Regular.ttf", "lectura_negra": "PTSerif-Bold.ttf",
          "maquina": "eg/CourierPrime-Bold.ttf", "mano": "PermanentMarker-Regular.ttf"}
LETRAS_KIT = {"sans": "Inter-Medium", "sans_regular": "Inter-Regular", "sans_negrita": "Inter-SemiBold"}


def _ft(v, d="sans"):
    """Nombre corto → fuente: "sans", "cursiva", "serif", "bodoni", "lectura", "maquina"… También acepta un peso del motor o la ruta de un .ttf."""
    v = v or d
    return os.path.join(FD, LETRAS[v]) if v in LETRAS else LETRAS_KIT.get(v, v)


def _cap(w, px):
    """Altura de la mayúscula y línea base dentro de PE.text_rgba, en px."""
    def hace():
        b = PE.font(w, int(px)).getbbox("H")
        return b[3] - b[1], b[3]
    return _memo(("cap", w, int(px)), hace, 400)


def _px_cap(w, alto):
    return max(8, alto * 200.0 / max(1, _cap(w, 200)[0]))


def _anc(t, px, w, tr=0.0):
    f = PE.font(w, int(round(px)))
    return f.getlength(t) + tr * px * max(0, len(t) - 1)


def _pal(t, px, w, tr=0.0):
    """Máscara uint8 de una palabra: (máscara, margen, y de la línea base)."""
    def hace():
        return PE.text_rgba(str(t), int(round(px)), w, "#ffffff", tr)[..., 3]
    m = _memo(("pal", str(t), int(round(px)), w, tr), hace, 400)
    return m, 4, 4 + _cap(w, int(round(px)))[1]


def _pon8(im, x, y, m8, col, a=1.0):
    """Pega un color plano con máscara uint8 en (x, y)."""
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = m8[y0 - y:y1 - y, x0 - x:x1 - x]
    m = cv2.convertScaleAbs(m, alpha=a) if a < 1 else m
    z = im[y0:y1, x0:x1]
    c = np.empty_like(z); c[:] = _bgr(col)
    im[y0:y1, x0:x1] = _mezcla(z, c, m)


def _apaga8(im, x, y, m8, a=1.0):
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = 255 - cv2.convertScaleAbs(m8[y0 - y:y1 - y, x0 - x:x1 - x], alpha=a)
    im[y0:y1, x0:x1] = cv2.multiply(im[y0:y1, x0:x1], cv2.merge([m, m, m]), scale=1 / 255.0)


def _halo8(clave, m8, sig):
    """Copia muy difusa de una máscara: sirve de sombra para leer sobre la toma sin poner caja."""
    p = int(sig * 2.6)

    def hace():
        g = cv2.copyMakeBorder(m8, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
        q = max(1, int(sig / 3))
        z = cv2.GaussianBlur(cv2.resize(g, (max(1, g.shape[1] // q), max(1, g.shape[0] // q)), interpolation=cv2.INTER_AREA), (0, 0), sig / q)
        z = cv2.convertScaleAbs(z, alpha=min(3.0, 255.0 / max(1, int(z.max()))))
        return cv2.resize(z, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR)
    return _memo(("h8",) + clave + (int(sig),), hace, 400), p


def _maqueta(t, px, w, maxw, tr, wc=None, kc=1.0):
    """Renglones parejos. «|» fuerza renglón y *palabra* pide la fuente de énfasis. → [[(texto, x, fuente, px), …], …], anchos."""
    esp, out = PE.font(w, int(round(px))).getlength(" ") + tr * px, []
    for r in str(t).split("|"):
        ps, enf = [], False
        for p in r.split():                                   # *una* o *varias palabras* en la fuente de énfasis
            enf = enf or (p[:1] == "*" and len(p) > 1)
            cie = enf and p[1 if p[:1] == "*" else 0:].rstrip(".,;:!?…»)")[-1:] == "*"
            ps.append((p.replace("*", ""), wc if enf and wc else w, px * kc if enf and wc else px))
            enf = enf and not cie
        an = lambda p: _anc(p[0], p[2], p[1], tr)
        tot = sum(an(p) for p in ps) + esp * max(0, len(ps) - 1)
        n = max(1, int(math.ceil(tot / max(1.0, maxw))))
        obj, l, x = tot / n, [], 0.0
        for p in ps:
            a = an(p)
            if l and (x + a > maxw or (n > 1 and x + a * .5 > obj * 1.06)):
                out.append(l); l, x = [], 0.0
            l.append((p[0], x, p[1], p[2])); x += a + esp
        out.append(l)
    return out, [l[-1][1] + _anc(l[-1][0], l[-1][3], l[-1][2], tr) if l else 0 for l in out]


def _frase(f, t, lf, W, H, x, y, alto, w, col, maxw, an="l", tr=-.012, wc=None, kc=1.24, tiempos=None, cada=3, entra=3, sombra=.55, a=1.0, lh=1.62):
    """Frase chica en el hueco de la toma, palabra por palabra. (x, y) = ancla y centro del bloque en px; alto = altura de la mayúscula en px."""
    px = _px_cap(w, alto)
    ls, anc = _maqueta(t, px, w, maxw, tr, wc, kc)
    n, y0 = 0, y - (len(ls) - 1) * alto * lh / 2.0 + alto / 2.0
    for r, l in enumerate(ls):
        xb, yb = x - {"l": 0, "c": anc[r] / 2.0, "r": anc[r]}[an], y0 + r * alto * lh
        for p, dx, wf, pf in l:
            t0 = tiempos[min(n, len(tiempos) - 1)] if tiempos else n * cada
            n += 1
            q = PE.clamp((lf - t0 + 1) / float(max(1, entra))) * a
            if q <= 0:
                continue
            m, pad, base = _pal(p, pf, wf, tr)
            if sombra > 0:
                h8, mg = _halo8(("fr", p, int(pf), wf, tr), m, alto * .62)
                _apaga8(f, xb + dx - pad - mg, yb - base - mg, h8, sombra * q)
            _pon8(f, xb + dx - pad, yb - base, m, col, q)
    return len(ls) * alto * lh


def ig_frase(f, g, lf, W, H, seed, R):
    """GFX: frase corta en el hueco de la toma. *palabra* pasa a cursiva; «|» corta renglón."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    al, sale = g.get("alto", .034 if not v else .043) * u, g.get("sale", 0)
    a = PE.clamp((g.get("dur", 10 ** 6) - lf) / float(sale)) if sale else 1.0
    _frase(f, g.get("texto", ""), lf, W, H, g.get("x", .07 if not v else .5) * W, g.get("y", .5 if not v else .68) * H, al, _ft(g.get("fuente"), "sans"), g.get("color", "#f3ecdf"),
           g.get("ancho", .40 if not v else .82) * W, g.get("an", "l" if not v else "c"), g.get("tr", -.012), _ft(g.get("fuente_clave"), "cursiva"), g.get("escala_clave", 1.24),
           g.get("tiempos"), g.get("cada", 3), g.get("entra", 3), g.get("sombra", .55), a, g.get("interlinea", 1.62))


def _sub(f, s, W, H, i=99):
    """Subtítulo de la escena: letra chica abajo ("sub_estilo": "frase") o máquina de escribir amarilla ("maquina")."""
    if s.get("sub"):
        u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
        maq = s.get("sub_estilo") == "maquina"
        _frase(f, s["sub"], i - s.get("sub_en", 0), W, H, W * s.get("sub_x", .5), H * s.get("sub_y", .84 if not v else .72), s.get("sub_alto", (.024 if maq else .032) if not v else (.030 if maq else .041)) * u,
               _ft("maquina" if maq else s.get("fuente"), "sans"), s.get("sub_color", "#e9d98f" if maq else "#f3ecdf"), W * (.6 if not v else .82), "c", 0 if maq else -.012, _ft("cursiva"), cada=s.get("sub_cada", 2), sombra=.75)
    return f


# ----------------------------------------------------------------------------- toma con encuadre propio
def _toma(R, src, t, w, h, z=1.0, foco=(.5, .5), giro=0.0):
    """Recorte de la toma al tamaño pedido, centrado en `foco` (fracción de la fuente) y con aumento z."""
    im = R.source(src).frame(t)
    w, h = int(w), int(h)
    H0, W0 = im.shape[:2]
    k = max(w / float(W0), h / float(H0)) * max(1.0, z)
    if giro:
        k *= 1 + abs(math.sin(math.radians(giro))) * max(w, h) / float(min(w, h)) * .5
    cx = float(np.clip(foco[0] * W0, w / (2 * k), max(w / (2 * k), W0 - w / (2 * k))))
    cy = float(np.clip(foco[1] * H0, h / (2 * k), max(h / (2 * k), H0 - h / (2 * k))))
    a = math.radians(giro)
    M = np.float32([[k * math.cos(a), -k * math.sin(a), 0], [k * math.sin(a), k * math.cos(a), 0]])
    M[0, 2] = w / 2.0 - M[0, 0] * cx - M[0, 1] * cy
    M[1, 2] = h / 2.0 - M[1, 0] * cx - M[1, 1] * cy
    if k < .6:                                                # reducción fuerte: primero a la mitad, para que no brinque
        im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); M[:, :2] *= 2
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR if k < 1.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def _a_punto(R, src, t, W, H, punto, destino, z=1.0):
    """La toma a cuadro lleno con `punto` (fracción de la fuente) puesto en `destino` (px). Aumenta lo justo para no enseñar la orilla."""
    im = R.source(src).frame(t)
    H0, W0 = im.shape[:2]
    px, py, (dx, dy) = punto[0] * W0, punto[1] * H0, destino
    k = max(W / float(W0), H / float(H0), dx / max(1.0, px), (W - dx) / max(1.0, W0 - px), dy / max(1.0, py), (H - dy) / max(1.0, H0 - py)) * max(1.0, z)
    return cv2.warpAffine(im, np.float32([[k, 0, dx - k * px], [0, k, dy - k * py]]), (W, H), flags=cv2.INTER_LINEAR if k < 1.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def _fuente(q, base=0.0):
    """"src/x.mp4" o ["src/x.mp4", segundo] → (ruta, segundo)."""
    return (q[0], base + (q[1] if len(q) > 1 else 0)) if isinstance(q, (list, tuple)) else (q, base)


def _amp(lay, W, H, sig, q=4):
    """Desenfoque grande y barato: se calcula en chico y se amplía."""
    s = cv2.resize(lay, (max(1, W // q), max(1, H // q)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), max(.5, sig / q)), (W, H), interpolation=cv2.INTER_LINEAR)


# ----------------------------------------------------------------------------- humo
def _humo(W, H, t, focos, u, semilla=1, sube=.50, abre=1.0, dura=2.2, viento=0.0, ganancia=1.0):
    """Densidad de humo 0..1 (float32, media resolución). Cada mecha suelta una lámina de filamentos que se tuerce; donde se juntan, brilla."""
    w, h, tau = W // 2, H // 2, 2 * math.pi
    q = u / 2.0
    N, P = 72, 640
    a = np.linspace(-1, 1, N, dtype=np.float32)[:, None]
    capas = [np.zeros(w * h, np.float32) for _ in range(3)]
    for j, (fx, fy) in enumerate(focos):
        ph = _rng("hum", semilla, j).uniform(0, tau, 9)
        sm = max(.02, min(t, 2.8))
        s = (np.linspace(0, 1, P, dtype=np.float32) ** 1.12)[None, :] * sm      # edad de cada punto
        e = t - s                                             # cuándo salió de la mecha: el dibujo sube con el aire
        sube_ = sube * H / 2 * s ** .94 * (1 + .05 * np.sin(1.9 * e + ph[0]))
        A = (.0022 + .085 * np.maximum(0, s - .12) ** 1.35) * abre * q
        x = A * (np.sin(tau * (.46 * e + .16 * s) + ph[1]) + .58 * np.sin(tau * (1.02 * e - .20 * s) + ph[2]) + .30 * np.sin(tau * (2.1 * e + .33 * s) + ph[3]))
        th = tau * (.38 * e + .27 * s) + ph[4] + .9 * np.sin(tau * .62 * e + ph[5])
        an = (.0014 + .044 * s ** 1.30) * abre * q
        dx = an * (a * np.cos(th) + .42 * a * a * np.sin(1.7 * th + ph[6]))
        dy = an * .62 * a * np.sin(th)
        B = .075 * np.maximum(0, s - .42) ** 1.3 * abre * q   # al enfriarse, se enrosca
        ps = tau * .74 * e + ph[7] + a * 1.7
        X = fx * w + x + dx + B * np.cos(ps) + viento * q * s ** 1.6
        Y = fy * h - sube_ + dy + B * np.sin(ps)
        pes = np.exp(-s / 1.15) * np.exp(-(np.maximum(0, e) / dura) ** 2) * (.45 + .55 * np.sin(tau * .9 * e + ph[8]) ** 2) * np.clip((sm - s) / (.12 * sm + .01), 0, 1)
        pes = (pes * .135 * (u / 1080.0) ** 2 * ganancia * np.exp(-(a * 1.15) ** 4)).astype(np.float32)
        X, Y, pes = [np.broadcast_to(z, (N, P)) for z in (X, Y, pes)]
        for c, (s0, s1) in enumerate(((0, .42), (.42, 1.1), (1.1, 9))):
            m = (s[0] >= s0) & (s[0] < s1)
            if not m.any():
                continue
            xx, yy, pp = X[:, m].ravel(), Y[:, m].ravel(), pes[:, m].ravel()
            ok = (xx > 0) & (xx < w - 2) & (yy > 0) & (yy < h - 2)
            xx, yy, pp = xx[ok], yy[ok], pp[ok]
            ix, iy = xx.astype(np.int32), yy.astype(np.int32)
            fx_, fy_ = xx - ix, yy - iy
            b = iy * w + ix
            for d, k in ((0, (1 - fx_) * (1 - fy_)), (1, fx_ * (1 - fy_)), (w, (1 - fx_) * fy_), (w + 1, fx_ * fy_)):
                capas[c] += np.bincount(b + d, k * pp, w * h).astype(np.float32)
    D = np.zeros((h, w), np.float32)
    for c, sg in enumerate((.0011, .0022, .0052)):
        D += cv2.GaussianBlur(capas[c].reshape(h, w), (0, 0), max(.45, sg * q))
    return 1 - np.exp(-D)


def _pon_humo(f, D, col, k=1.0, lado=None):
    """Suma el humo como luz dispersa. lado (x 0..1): de dónde viene la luz."""
    H, W = f.shape[:2]
    d = cv2.resize(D, (W, H), interpolation=cv2.INTER_LINEAR)
    if lado is not None:
        d = d * (.42 + .72 * np.exp(-((np.arange(W, dtype=np.float32) / W - lado) / .42) ** 2))[None, :]
    m = np.clip(d * 255 * k, 0, 255).astype(np.uint8)
    c = _bgr(col)
    return cv2.add(cv2.multiply(f, cv2.merge([255 - cv2.convertScaleAbs(m, alpha=.35)] * 3), scale=1 / 255.0), cv2.merge([cv2.convertScaleAbs(m, alpha=v / 255.0) for v in c]))


def ig_humo(R, s, i, k):
    """La vela se apaga y queda el humo: sube de cada mecha, se tuerce y se deshace. `focos` = mechas, en fracción de la toma (con `src`) o del cuadro."""
    W, H = R.W, R.H
    u, t = PE.corto(W, H), i / float(R.fps)
    fo = s.get("focos", [[.5, .78]])
    if s.get("src"):                                          # la misma toma, ya a oscuras: el humo sale justo de donde estaba la llama
        z, fc = s.get("zoom", 1.0), s.get("foco", [.5, .5])
        im = R.source(s["src"]).frame(s.get("in", 0) + t)
        H0, W0 = im.shape[:2]
        kk = max(W / float(W0), H / float(H0)) * max(1.0, z)
        cx = float(np.clip(fc[0] * W0, W / (2 * kk), max(W / (2 * kk), W0 - W / (2 * kk)))); cy = float(np.clip(fc[1] * H0, H / (2 * kk), max(H / (2 * kk), H0 - H / (2 * kk))))
        f = cv2.convertScaleAbs(_toma(R, s["src"], s.get("in", 0) + t, W, H, z, fc), alpha=s.get("toma_luz", 1.0))
        fo = [[(p[0] * W0 - cx) * kk / W + .5, (p[1] * H0 - cy) * kk / H + .5] for p in fo]
    else:
        f = np.full((H, W, 3), _bgr(s.get("fondo", "#050404")), np.uint8)
    dy = s.get("sigue", .34) * PE.EASE["inout"](PE.clamp(i / float(s["dur"] * .8)))      # la cámara sube con el humo: las mechas bajan en el cuadro
    if dy > 0:
        f = cv2.warpAffine(f, np.float32([[1, 0, 0], [0, 1, dy * H]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=_bgr(s.get("fondo", "#050404")))
        fo = [[p[0], p[1] + dy] for p in fo]
    t2 = t + s.get("adelanta", .10)
    D = _humo(W, H, t2, fo, u, s.get("semilla", 1), s.get("sube", .50), s.get("abre", 1.0), s.get("dura", 2.2), s.get("viento", 0.0), s.get("ganancia", 1.0))
    f = _pon_humo(f, D, s.get("color", "#c4bcb2"), s.get("luz", .92), s.get("lado", .30))
    if s.get("brasa", True):                                  # la mecha todavía roja, que se va
        lay = np.zeros((H, W), np.uint8)
        for q, p in enumerate(fo):
            b = math.exp(-t2 / .75) * (.86 + .14 * math.sin(i * 1.7 + q * 2))
            cv2.circle(lay, (int(p[0] * W * 16), int(p[1] * H * 16)), int(.0030 * u * 16), int(255 * b), -1, cv2.LINE_AA, 4)
        g = _amp(lay, W, H, .010 * u, 3)
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(cv2.add(lay, cv2.convertScaleAbs(g, alpha=2.6)), alpha=v / 255.0) for v in _bgr(s.get("color_brasa", "#ff6a22"))]))
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(lay, alpha=v) for v in (.25, .55, .9)]))
    return _sub(f, s, W, H, i)


# ----------------------------------------------------------------------------- película vieja
def _proyector(R, s, i, k):
    """La toma como si saliera de un proyector de casa: menos cuadros, ventanilla redondeada que tiembla, rayas, pelusa, parpadeo y una fuga de luz."""
    W, H = R.W, R.H
    u, fps = PE.corto(W, H), float(R.fps)
    paso = float(s.get("cuadros_s", 16))
    n = int(i / fps * paso)                                   # se repiten cuadros: el paso de la película se nota
    r = _rng("pro", k, n)
    m, dano = s.get("margen", .030) * u, s.get("dano", 1.0)
    im = _toma(R, s["src"], s.get("in", 0) + n / paso * s.get("velocidad", 1.0), W, H, s.get("zoom", 1.0) * (1.04 + .03 * i / float(s["dur"])), s.get("foco", [.5, .5]))

    def tabla():                                              # emulsión: sombras cafés que no llegan a negro, luces cremosas
        x = np.arange(256, dtype=np.float32) / 255
        return np.stack([np.clip(c, 0, 1) * 255 for c in (.030 + .74 * x ** 1.10, .032 + .88 * x, .050 + .97 * x ** .88)], -1).astype(np.uint8)[None]
    f = cv2.LUT(im, _memo("lpro", tabla))
    salto = 0
    for e in s.get("empalmes", [0]):                          # empalme: el cuadro cae y se vuelve a enganchar
        if 0 <= i - e < 4:
            salto = int((.46, .16, -.04, .012)[i - e] * H)
    M = np.float32([[1, 0, r.normal(0, .0011) * W], [0, 1, r.normal(0, .0017) * H + salto]])
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_WRAP if salto else cv2.BORDER_REFLECT_101)
    if abs(salto) > 6:                                        # la barra negra entre cuadro y cuadro
        y = salto % H
        cv2.rectangle(f, (0, int(y - .012 * H)), (W, int(y + .012 * H)), (8, 9, 12), -1)
    cla, osc = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    for q in range(int(4 * dano)):                            # rayas largas que viven todo el plano y se van corriendo
        p = _rng("ray", k, q)
        if math.sin(n * p.uniform(.10, .32) + p.uniform(0, 6)) < p.uniform(-.7, .3):
            continue
        xb = p.uniform(.08, .92) * W + math.sin(n * .11 + q * 2) * .010 * W
        P = np.stack([xb + np.cumsum(_rng("rw", k, q, n).normal(0, .0006, 14)) * W, np.linspace(-10, H + 10, 14)], 1)
        cv2.polylines(cla if q % 3 else osc, [np.int32(P * 16)], False, int(p.uniform(60, 135)), max(1, int(round(p.uniform(.0008, .0020) * u))), cv2.LINE_AA, 4)
    for q in range(int(r.poisson(9 * dano))):                 # mugre: un solo cuadro
        x, y, a, b = r.uniform(0, W), r.uniform(0, H), abs(r.normal(0, .0034)) * u + 1, r.uniform(.4, 1)
        cv2.ellipse(osc if r.rand() < .6 else cla, (int(x), int(y)), (max(1, int(a)), max(1, int(a * b))), r.uniform(0, 180), 0, 360, int(r.uniform(110, 220)), -1, cv2.LINE_AA)
    pe = _rng("pelo", k, n // 5)
    if pe.rand() < .7 * dano:                                 # un pelo atorado en la ventanilla
        C, an = [np.array([pe.uniform(.1, .9) * W, pe.uniform(.1, .9) * H])], pe.uniform(0, 6.28)
        for z in range(26):
            an += pe.normal(0, .28)
            C.append(C[-1] + np.array([math.cos(an), math.sin(an)]) * .0055 * u)
        cv2.polylines(osc, [np.int32(np.array(C) * 16)], False, 190, max(1, int(round(.0014 * u))), cv2.LINE_AA, 4)
    f = _color(f, cv2.GaussianBlur(cla, (0, 0), max(.4, .0005 * u)), "#e9dcc0", .75)
    f = _color(f, osc, "#120c0a", .85)
    fu, fx = s.get("fuga", .55) * (.35 + .65 * max(0.0, math.sin(i * .11 + 1.2 + k))), s.get("fuga_x", 1.02)
    if fu > 0:                                                # luz que se cuela por un lado
        g = _memo(("fug", W, H, fx), lambda: (np.exp(-((np.arange(W) / W - fx) / .26) ** 2)[None, :] * (.55 + .45 * _ruido(W, H, .7 * u, 77, 2)) * 255).astype(np.uint8))
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(g, alpha=fu * c / 255.0) for c in _bgr(s.get("color_fuga", "#d8561c"))]))
    f = cv2.convertScaleAbs(f, alpha=1 + r.uniform(-.055, .055) + .03 * math.sin(n * 1.9))

    def ventana():                                            # orilla redondeada y blanda; afuera, negro
        z, rr = np.zeros((H, W), np.uint8), int(.055 * u)
        a, b, c, d = int(m), int(m), int(W - m), int(H - m)
        cv2.rectangle(z, (a + rr, b), (c - rr, d), 255, -1); cv2.rectangle(z, (a, b + rr), (c, d - rr), 255, -1)
        for p in ((a + rr, b + rr), (c - rr, b + rr), (a + rr, d - rr), (c - rr, d - rr)):
            cv2.circle(z, p, rr, 255, -1, cv2.LINE_AA)
        return cv2.GaussianBlur(z, (0, 0), .0032 * u)
    v = _memo(("ven", W, H, int(m)), ventana)
    f = cv2.multiply(f, cv2.merge([v] * 3), scale=1 / 255.0)
    return _sub(_grano(f, n, .15 * dano), s, W, H, i)


# ----------------------------------------------------------------------------- aro de luz
def ig_aro(R, s, i, k):
    """Un aro fino de luz se queda quieto alrededor de lo importante mientras las tomas cambian debajo. Dentro, la imagen se acerca como en una lupa.
    srcs: ["src/a.mp4", ["src/b.mp4", 2.0], {"src":…, "in":…, "foco":[x, y] del punto que va dentro del aro, "zoom":…}]"""
    W, H = R.W, R.H
    u, v, fps = PE.corto(W, H), PE.fmt(W, H) != "h", float(R.fps)
    cada, ns = s.get("cada", 12), len(s["srcs"])
    n = i // cada if s.get("repite") else min(i // cada, ns - 1)
    loc, q = i - n * cada, s["srcs"][n % ns]
    q = q if isinstance(q, dict) else {"src": _fuente(q)[0], "in": _fuente(q)[1]}
    cx, cy, rad = s.get("x", .5) * W, s.get("y", .47 if not v else .43) * H, s.get("radio", .205 if not v else .255) * u
    im = _a_punto(R, q["src"], q.get("in", 0) + loc / fps * q.get("velocidad", 1.0), W, H, q.get("foco", [.5, .5]), (cx, cy), q.get("zoom", 1.0) * (1 + .0015 * loc))
    if q.get("luz", 1.0) != 1.0:
        im = cv2.convertScaleAbs(im, alpha=q["luz"])
    f = cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), max(.5, .0022 * u)), alpha=s.get("oscurece", .46))
    r0 = int(rad * 1.02) + 2
    x0, y0 = int(cx) - r0, int(cy) - r0

    def lupa():                                               # al centro aumenta; en la orilla empata con lo de afuera
        yy, xx = np.mgrid[0:2 * r0, 0:2 * r0].astype(np.float32)
        dx, dy = xx + x0 - cx, yy + y0 - cy
        d = np.hypot(dx, dy) / rad
        g = 1 - s.get("aumento", .17) * (1 - np.clip(d, 0, 1) ** 5)
        return [(cx + dx * g).astype(np.float32), (cy + dy * g).astype(np.float32), (np.clip((1 - d) * rad / 1.3 + .5, 0, 1) * 255).astype(np.uint8)]
    mx, my, md = _memo(("lup", W, H, int(cx), int(cy), int(rad)), lupa)
    den = cv2.convertScaleAbs(cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), alpha=s.get("dentro", 1.06))
    ya, xa, yb, xb = max(0, y0), max(0, x0), min(H, y0 + 2 * r0), min(W, x0 + 2 * r0)
    z = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    f[ya:yb, xa:xb] = _mezcla(f[ya:yb, xa:xb], den[z], md[z])
    # --- el aro: se traza una vez y después solo respira; en cada corte da un pulso
    tz = PE.EASE["inout"](PE.clamp((i + 1) / float(s.get("traza", 11))))
    pul = 1 + s.get("pulso", .8) * max(0.0, 1 - loc / 5.0) * (n > 0)
    rm = int(rad + .15 * u)

    def campo():
        yy, xx = np.mgrid[-rm:rm:2, -rm:rm:2].astype(np.float32)
        d = np.hypot(xx, yy) - rad
        return [np.where(d > 0, np.exp(-d / (.030 * u)), np.exp(d / (.050 * u))) * .30 + np.exp(-(d / (.012 * u)) ** 2) * .40, (np.arctan2(yy, xx) + 2.5 * math.pi) % (2 * math.pi)]
    ha, an = _memo(("car", int(rad), int(rm)), campo)
    hay = 1.0 if tz >= 1 else np.clip((tz * 2 * math.pi - an) * 9, 0, 1)
    viv = (.70 + .30 * np.cos(an - i * .07) + .10 * np.cos(3 * an + i * .11)) * hay * pul
    luz = np.clip((ha * viv)[..., None] * _col(s.get("color", "#ffb56b")) * .85, 0, 255).astype(np.uint8)
    luz = cv2.resize(luz, (2 * rm, 2 * rm), interpolation=cv2.INTER_LINEAR)
    lin = np.zeros((2 * rm, 2 * rm), np.uint8)
    cv2.ellipse(lin, (rm * 16, rm * 16), (int(rad * 16), int(rad * 16)), -90, 0, 360 * tz, 255, max(1, int(round(s.get("grosor", .0030) * u))), cv2.LINE_AA, 4)
    luz = cv2.add(luz, cv2.merge([cv2.convertScaleAbs(lin, alpha=min(1.0, .82 * pul) * g) for g in (.78, .93, 1.0)]))
    if tz < 1:                                                # la cabeza que lo dibuja
        a = -math.pi / 2 + 2 * math.pi * tz
        cv2.circle(luz, (int(rm + math.cos(a) * rad), int(rm + math.sin(a) * rad)), int(.0065 * u), (225, 245, 255), -1, cv2.LINE_AA)
    x1, y1 = int(cx) - rm, int(cy) - rm
    ya, xa, yb, xb = max(0, y1), max(0, x1), min(H, y1 + 2 * rm), min(W, x1 + 2 * rm)
    f[ya:yb, xa:xb] = cv2.add(f[ya:yb, xa:xb], luz[ya - y1:yb - y1, xa - x1:xb - x1])
    return _sub(f, s, W, H, i)


# ----------------------------------------------------------------------------- doble exposición
def ig_doble(R, s, i, k):
    """Doble exposición de laboratorio: la persona queda en sombra y en su sombra se revela otra toma. Entra desde `origen` y nunca tapa: se suma como luz."""
    W, H = R.W, R.H
    u, fps = PE.corto(W, H), float(R.fps)
    p = i / float(max(1, s["dur"] - 1))
    suj = _toma(R, s["src"], s.get("in", 0) + i / fps * s.get("velocidad", .6), W, H, s.get("zoom", 1.0) * (1.0 + .045 * p), s.get("foco", [.5, .5]))
    m = _persona(suj) if s.get("silueta", "persona") == "persona" else None
    if m is None:                                             # sin recorte de persona: vale la zona oscura (o clara) de la toma
        x = np.clip((cv2.GaussianBlur(cv2.cvtColor(suj, cv2.COLOR_BGR2GRAY), (0, 0), .002 * u).astype(np.float32) / 255.0 - s.get("umbral", .30)) / .10, 0, 1)
        m = ((x if s.get("silueta") == "clara" else 1 - x) * 255).astype(np.uint8)
    m = cv2.GaussianBlur(m, (0, 0), s.get("suave", .0035) * u)
    fon = cv2.convertScaleAbs(suj, alpha=s.get("fondo_luz", .34))
    gf = cv2.cvtColor(cv2.cvtColor(fon, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    fon = cv2.addWeighted(fon, s.get("fondo_color", .62), gf, 1 - s.get("fondo_color", .62), 0)
    per = cv2.convertScaleAbs(suj, alpha=s.get("persona_luz", .80), beta=-6)
    src2, t2 = _fuente(s["relleno"], s.get("in_relleno", 0))
    tex, zr = R.source(src2).frame(t2 + i / fps * s.get("velocidad_relleno", 1.0)), s.get("zoom_relleno", 1.0) * (1.06 - .05 * p)
    k_ = max(W / float(tex.shape[1]), H / float(tex.shape[0])) * zr      # `relleno_en`: dónde cae el centro del recuerdo; lo que falte queda negro (negro no suma)
    rx, ry = s.get("relleno_en", [.5, .5])
    tex = cv2.warpAffine(tex, np.float32([[k_, 0, rx * W - k_ * tex.shape[1] / 2], [0, k_, ry * H - k_ * tex.shape[0] / 2]]), (W, H), flags=cv2.INTER_LINEAR if k_ > .6 else cv2.INTER_AREA)
    tex = cv2.subtract(cv2.convertScaleAbs(tex, alpha=s.get("relleno_luz", 1.22)), (s.get("negro", 16),) * 3 + (0,))
    ew, eh = k_ * R.source(src2).frame(t2).shape[1] / 2, k_ * R.source(src2).frame(t2).shape[0] / 2
    gx = np.clip((ew - np.abs(np.arange(W) - rx * W)) / (.09 * u), 0, 1)[None, :] * np.clip((eh - np.abs(np.arange(H) - ry * H)) / (.09 * u), 0, 1)[:, None]
    if s.get("relleno_hasta"):                                # el recuerdo se deshace hacia abajo, nunca se corta
        gx = gx * np.clip((s["relleno_hasta"] - np.arange(H) / float(H)) / s.get("deshace", .10), 0, 1)[:, None] ** 1.3
    tex = cv2.multiply(tex, cv2.merge([(gx * 255).astype(np.uint8)] * 3), scale=1 / 255.0)
    # --- por dónde entra: una mancha irregular que crece desde el origen
    ox, oy = s.get("origen", [.5, .5])

    def camino():
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        n = cv2.resize(_ruido(W, H, .34 * u, 91, 3), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        return np.hypot((xx * 4 - ox * W) / u, (yy * 4 - oy * H) / u) + (n - .5) * .46
    d = _memo(("dcm", W, H, ox, oy), camino)
    e = PE.EASE["inout"](PE.clamp((i - s.get("entra_en", 0) + 1) / float(s.get("entra", 30))))
    a = np.clip((e * 1.55 - .18 - d) / .30, 0, 1)
    a = cv2.resize((a * a * (3 - 2 * a) * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    ma = cv2.multiply(m, a, scale=1 / 255.0)
    tx = cv2.multiply(tex, cv2.merge([ma] * 3), scale=1 / 255.0)
    if s.get("afuera", .10) > 0:                              # un eco muy tenue del recuerdo se cuela también al cuarto
        tx = cv2.add(tx, cv2.multiply(tex, cv2.merge([cv2.convertScaleAbs(a, alpha=s.get("afuera", .10))] * 3), scale=1 / 255.0))
    f = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(_mezcla(fon, per, m)), cv2.bitwise_not(tx), scale=1 / 255.0))        # «pantalla»: luz sobre luz
    if s.get("hilo"):                                         # hilo de humo que llega hasta el origen
        x0, y0 = s["hilo"]
        D = _hilo(W, H, u, i / fps, (x0 * W, y0 * H), (ox * W, oy * H), PE.EASE["out"](PE.clamp((i + 4) / 16.0)), 1 - PE.clamp((i - s.get("entra", 30)) / 20.0))
        f = _pon_humo(f, D, s.get("color_hilo", "#d9c4ad"), .95)
    return _sub(f, s, W, H, i)


def _hilo(W, H, u, t, a, b, e, vida):
    """Un listón de humo que viaja de `a` a `b` (px)."""
    w, h, tau = W // 2, H // 2, 2 * math.pi
    N, P = 46, 520
    v = np.linspace(-1, 1, N, dtype=np.float32)[:, None]
    s = np.linspace(0, 1, P, dtype=np.float32)[None, :]
    d = np.array(b, np.float32) - np.array(a, np.float32)
    L = float(np.hypot(*d)); nx, ny = -d[1] / L, d[0] / L
    A = np.sin(math.pi * np.clip(s, 0, 1) ** .8) * .055 * u
    o = A * (np.sin(tau * (1.15 * s - .42 * t) + 1.0) + .45 * np.sin(tau * (2.3 * s - .77 * t) + 2.2))
    th = tau * (1.3 * s - .5 * t) + .7
    an = (.0016 + .030 * s * (1 - s) * 2.6) * u
    o = o + an * (v * np.cos(th) + .4 * v * v * np.sin(1.7 * th))
    X = (a[0] + d[0] * s + nx * o + an * .5 * v * np.sin(th) * d[0] / L) / 2
    Y = (a[1] + d[1] * s + ny * o + an * .5 * v * np.sin(th) * d[1] / L) / 2
    pes = np.clip((e - s) / .10, 0, 1) * (.35 + .65 * s) * vida * .088 * (u / 1080.0) ** 2 * np.exp(-(v * 1.15) ** 4)
    X, Y, pes = [np.broadcast_to(z, (N, P)).ravel() for z in (X, Y, pes)]
    ok = (X > 0) & (X < w - 2) & (Y > 0) & (Y < h - 2)
    X, Y, pes = X[ok], Y[ok], pes[ok]
    ix, iy = X.astype(np.int32), Y.astype(np.int32)
    fx, fy = X - ix, Y - iy
    D, q = np.zeros(w * h, np.float32), iy * w + ix
    for z, k in ((0, (1 - fx) * (1 - fy)), (1, fx * (1 - fy)), (w, (1 - fx) * fy), (w + 1, fx * fy)):
        D += np.bincount(q + z, k * pes, w * h).astype(np.float32)
    return 1 - np.exp(-cv2.GaussianBlur(D.reshape(h, w), (0, 0), max(.5, .0009 * u)))


# ----------------------------------------------------------------------------- dibujo de crayón
def _tiembla(p, amp, r, paso=5):
    """Pulso de mano chica: corrimientos suaves a lo largo del trazo."""
    p = np.float32(p)
    n = max(3, len(p) // paso + 2)
    q = r.normal(0, amp, (n, 2)).astype(np.float32)
    x = np.linspace(0, n - 1, len(p))
    return p + np.stack([np.interp(x, np.arange(n), q[:, c]) for c in (0, 1)], 1)


def _densa(p, d):
    """Repone puntos cada d px."""
    p = np.float32(p)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], max(2, int(s[-1] / max(.5, d)) + 1))
    return np.stack([np.interp(t, s, p[:, c]) for c in (0, 1)], 1)


def _rayado(poly, sep, ang, r):
    """Vaivén de crayón que llena un polígono."""
    p = np.float32(poly); c = p.mean(0)
    a = math.radians(ang); M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32)
    q = (p - c) @ M
    x0, x1, y0, y1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    o, y, k = [], y0, 0
    while y < y1:
        e = r.uniform(-.8, 1.4, 2) * sep
        o += [[x0 - e[0], y + r.uniform(-.25, .25) * sep], [x1 + e[1], y + r.uniform(.1, .6) * sep]][::1 if k % 2 == 0 else -1]
        y += sep * r.uniform(.8, 1.15); k += 1
    return (np.float32(o) @ M.T) + c


def _casita(W, H, u, v):
    """El dibujo del ejemplo: casa, árbol, sol y dos personas de la mano. Devuelve trazos [(puntos, color o None, polígono, t0, t1, grueso)] con t de 0 a 1."""
    r = _rng("casita")
    T = []
    lin = lambda p, t0, t1, g=1.0, c=None: T.append((_tiembla(_densa(p, .012 * u), .0016 * u, r), c, None, t0, t1, .0062 * u * g))
    lle = lambda p, c, t0, t1, ang, g=1.0: T.append((_tiembla(_densa(_rayado(p, .0125 * u * g, ang, r), .02 * u), .0016 * u, r), c, np.float32(p), t0, t1, .0150 * u * g))
    aro = lambda x, y, q, n=26, a=-1.6: np.stack([x + q * np.cos(np.linspace(a, a + 6.5, n)), y + q * np.sin(np.linspace(a, a + 6.5, n))], 1)
    k = 1.0 if not v else 1.36
    cx, gy = (.560 * W, .800 * H) if not v else (.565 * W, .655 * H)
    a, b, t = .200 * u * k, .265 * u * k, .165 * u * k         # medio ancho, alto de pared y alto de techo
    P = lambda x, y: [cx + x * a, gy - y * b]
    lle([[0, gy], [W, gy - .008 * u], [W, gy + .075 * u], [0, gy + .085 * u]], "#6f7f3f", .40, .62, -78, 1.15)
    lle([P(-1, .02), P(-.98, 1), P(1, .98), P(1.02, 0)], "#cf9a3c", .34, .58, 62)
    lle([P(-1.22, .97), [cx - .02 * a, gy - b - t], P(1.2, .98)], "#a23c26", .44, .72, -52)
    lle([P(-.22, 0), P(-.2, .60), P(.2, .60), P(.22, 0)], "#5a3322", .62, .74, 84)
    for s_ in (-1, 1):
        lle([P(s_ * .62 - .17, .42), P(s_ * .62 - .17, .74), P(s_ * .62 + .17, .74), P(s_ * .62 + .17, .42)], "#7fa3a6", .66, .78, 40)
    lin([P(-1, 0), P(-.98, 1.0), P(1, .98), P(1.02, .01), P(-1.02, 0)], .0, .14, 1.15)
    lin([P(-1.24, .96), [cx - .02 * a, gy - b - t * 1.02], P(1.22, .97), P(-1.2, .97)], .06, .20, 1.15)
    lin([P(-.22, 0), P(-.2, .60), P(.2, .61), P(.22, 0)], .18, .25)
    lin(aro(cx + .11 * a, gy - .28 * b, .006 * u, 10), .25, .27)
    for s_ in (-1, 1):
        x = s_ * .62
        lin([P(x - .17, .42), P(x - .17, .75), P(x + .17, .74), P(x + .18, .42), P(x - .18, .42)], .20, .28)
        lin([P(x, .42), P(x, .74)], .27, .29); lin([P(x - .17, .58), P(x + .17, .58)], .28, .30)
    ch = [cx + .62 * a, gy - b - .46 * t]
    lin([[ch[0] - .045 * u * k, ch[1] + .02 * u], [ch[0] - .043 * u * k, ch[1] - .085 * u * k], [ch[0] + .018 * u * k, ch[1] - .083 * u * k], [ch[0] + .020 * u * k, ch[1] + .055 * u * k]], .18, .24)
    e = np.linspace(0, 1, 60)                                 # el humo de la chimenea: un resorte
    lin(np.stack([ch[0] - .010 * u + e * .085 * u * k + np.sin(e * 19) * .017 * u * k * (.4 + e), ch[1] - .095 * u * k - e * .150 * u * k + np.cos(e * 19) * .013 * u * k], 1), .26, .42, .8)
    tx, tr = (cx + a + .195 * u, .105 * u) if not v else (cx + a + .115 * u, .100 * u)
    lle([[tx - .016 * u, gy], [tx - .012 * u, gy - .15 * u * k], [tx + .014 * u, gy - .15 * u * k], [tx + .020 * u, gy]], "#5a3a24", .56, .62, 88, .8)
    e = np.linspace(0, 1, 260)                                # copa: garabato en espiral
    T.append((_tiembla(np.stack([tx + np.cos(e * 62) * tr * (.25 + .75 * e), gy - (.15 * k + .068) * u + np.sin(e * 62) * tr * .92 * (.25 + .75 * e)], 1), .003 * u, r), "#66803c", None, .48, .74, .0135 * u))
    sx, sy, sr = (.205 * W, .255 * H, .058 * u) if not v else (.215 * W, .225 * H, .075 * u)
    e = np.linspace(0, 1, 150)
    T.append((np.stack([sx + np.cos(e * 44) * sr * e, sy + np.sin(e * 44) * sr * e], 1), "#e0a02c", None, .60, .78, .0140 * u))
    for q in range(11):
        z = q * 6.283 / 11 + .2
        lin([[sx + math.cos(z) * sr * 1.35, sy + math.sin(z) * sr * 1.35], [sx + math.cos(z) * sr * (1.95 + .25 * (q % 2)), sy + math.sin(z) * sr * (1.95 + .25 * (q % 2))]], .70 + q * .012, .72 + q * .012, 1.25, "#e0a02c")
    # dos personas de palitos, de la mano
    f1, f2, q = (.292 * W, .345 * W, 1.0) if not v else (.115 * W, .222 * W, 1.22)
    for x, al, falda, t0 in ((f1, .185 * u * q, True, .28), (f2, .118 * u * q, False, .36)):
        c = al * .15
        lin(aro(x, gy - al + c, c, 22), t0, t0 + .04)
        lin([[x, gy - al + 2 * c], [x + .002 * u, gy - al * .36]], t0 + .03, t0 + .05)
        if falda:
            lin([[x, gy - al * .60], [x - al * .20, gy - al * .24], [x + al * .20, gy - al * .24], [x, gy - al * .60]], t0 + .05, t0 + .08)
            lle([[x, gy - al * .60], [x - al * .19, gy - al * .25], [x + al * .19, gy - al * .25]], "#a23c26", .74, .80, 70, .7)
            lin(aro(x + c * .2, gy - al - c * .35, c * .42, 14), t0 + .06, t0 + .08)      # el chongo
        lin([[x, gy - al * (.24 if falda else .36)], [x - al * .11, gy]], t0 + .06, t0 + .08); lin([[x, gy - al * (.24 if falda else .36)], [x + al * .12, gy]], t0 + .07, t0 + .09)
        lin([[x, gy - al * .58], [x - al * .24, gy - al * .44]], t0 + .08, t0 + .10)
    m = [(f1 + f2) / 2 + .004 * u, gy - .070 * u * q]
    lin([[f1, gy - .185 * u * q * .58], m], .44, .46); lin([[f2, gy - .118 * u * q * .60], m], .45, .47)
    for q in range(7):                                        # florecitas
        x = (.06 + .145 * q + (.03 if q % 2 else 0)) * W
        if abs(x - cx) < a * .4:
            continue
        lin([[x, gy + .055 * u], [x + .003 * u, gy + .018 * u]], .76, .79, .8, "#54682e")
        lin(aro(x + .003 * u, gy + .010 * u, .0075 * u, 12), .79, .83, 1.3, ["#a23c26", "#e0a02c"][q % 2])
    return T


def _una_figura(W, H, u, v, nombre):
    """Una de las figuras simples (montana, corazon, llave, foco) con el mismo crayón."""
    r, fig = _rng("fig", nombre), _figuras()[nombre]
    lado = (.66 if not v else .74) * u
    A = lambda p: np.float32(p) * lado + (W * .5 - lado / 2, H * (.47 if not v else .44) - lado / 2)
    T, n = [], len(fig["lineas"])
    for q, (pol, c) in enumerate(fig["rellenos"]):
        p = A(pol)
        T.append((_tiembla(_densa(_rayado(p, .0125 * u, 40 + 55 * q, r), .02 * u), .0016 * u, r), ["#a23c26", "#cf9a3c"][c], p, .40 + .10 * q, .78 + .04 * q, .0150 * u))
    for q, l in enumerate(fig["lineas"]):
        T.append((_tiembla(_densa(A(l), .012 * u), .0016 * u, r), None, None, .44 * q / n, .44 * (q + 1) / n, .0070 * u))
    return T


def _luz_vela(W, H, x, y, piso=.10, r=1.0):
    """Mapa de luz de una vela que está fuera de cuadro: cálida cerca, casi nada lejos."""
    def hace():
        u = PE.corto(W, H)
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot(xx * 8 - x * W, yy * 8 - y * H) / u
        l = piso + (.90 - piso) * np.exp(-(d / (1.10 * r)) ** 1.5)
        c = np.stack([l * (.36 + .30 * l), l * (.68 + .14 * l), l], -1)
        return np.clip(cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC) * 255, 0, 255).astype(np.uint8)
    return _memo(("vel", W, H, x, y, piso, r), hace)


def _flama(i):
    """Parpadeo de vela: casi quieto, con un tropiezo de vez en cuando."""
    return 1 + .030 * math.sin(i * .9) + .022 * math.sin(i * 2.1 + 1) - .07 * max(0.0, math.sin(i * .37 + 2)) ** 12


def _papel_crayon(R, s, i, k):
    """Un dibujo de niño hecho con crayón sobre papel, a la luz de una vela: primero la línea, luego el color. La sombra de la mano va siguiendo el trazo."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    e = 1.18                                                  # el papel se dibuja más grande que el cuadro para poder inclinarlo
    Cw, Ch = int(W * e), int(H * e)
    fi = s.get("figura", "casa")
    T = _memo(("cas", Cw, Ch, fi), lambda: _una_figura(Cw, Ch, u * e, v, fi) if fi != "casa" and fi in _figuras() else _casita(Cw, Ch, u * e, v))
    p = PE.clamp((i + s.get("adelanta", 4)) / float(s.get("dibuja", s["dur"] * .86)))
    C, L, pig = np.zeros((Ch, Cw), np.uint8), np.zeros((Ch, Cw), np.uint8), np.zeros((Ch, Cw, 3), np.uint8)
    tip = None
    for q, (pts, col, poly, t0, t1, g) in enumerate(T):
        a = PE.clamp((p - t0) / max(1e-6, t1 - t0))
        if a <= 0:
            continue
        n = max(2, int(len(pts) * a))
        z = [np.int32(np.round(pts[:n] * 8))]
        if a < 1:
            tip = pts[n - 1]
        if col is None:
            cv2.polylines(L, z, False, 255, max(1, int(round(g))), cv2.LINE_AA, 3)
            continue
        ref = poly if poly is not None else pts
        x0, y0 = np.maximum(0, ref.min(0) - .02 * u).astype(int); x1, y1 = np.minimum([Cw, Ch], ref.max(0) + .02 * u).astype(int)
        tm = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.polylines(tm, [z[0] - np.int32([x0 * 8, y0 * 8])], False, 255, max(1, int(round(g))), cv2.LINE_AA, 3)
        if poly is not None:                                  # se sale poquito de la raya, como debe ser
            mp = np.zeros_like(tm); cv2.fillPoly(mp, [np.int32(np.round((poly - (x0, y0)) * 8))], 255, cv2.LINE_AA, 3)
            tm = cv2.bitwise_and(tm, cv2.dilate(mp, np.ones((max(1, int(.009 * u)),) * 2, np.uint8)))
        zc = pig[y0:y1, x0:x1]; zc[tm > 30] = _bgr(col)
        C[y0:y1, x0:x1] = cv2.max(C[y0:y1, x0:x1], tm)

    def diente():                                             # grano del papel: ahí el crayón no agarra
        n = _rng("die").normal(0, 1, (Ch, Cw)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), max(.6, .0009 * u)) * 2.2 + cv2.GaussianBlur(n, (0, 0), max(1, .0024 * u)) * 3.2
        return np.clip(118 + n * 62, 0, 255).astype(np.uint8)
    d = _memo(("die", Cw, Ch), diente)
    f = _papel(Cw, Ch, s.get("papel", "#d9cdb2"), 31, 1.1)
    f = _mezcla(f, pig, cv2.convertScaleAbs(cv2.subtract(cv2.convertScaleAbs(C, alpha=1.0), cv2.convertScaleAbs(d, alpha=.62)), alpha=1.18))
    f = _color(f, cv2.convertScaleAbs(cv2.subtract(L, cv2.convertScaleAbs(d, alpha=.40)), alpha=1.25), s.get("linea", "#2a1f1a"), .92)
    # --- mesa, papel en perspectiva y luz
    z = 1 + .035 * i / float(s["dur"])
    Q = np.float32([[.035, -.16], [.985, -.05], [1.13, 1.17], [-.13, 1.08]] if not v else [[.02, -.05], [1.05, -.03], [1.16, 1.06], [-.13, 1.03]])
    Q = ((Q - .5) * z + .5) * np.float32([W, H])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [Cw, 0], [Cw, Ch], [0, Ch]]), Q)
    hoja = cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_LINEAR)
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(np.round(Q * 16))], 255, cv2.LINE_AA, 4)
    mesa = np.empty_like(hoja); mesa[:] = _bgr(s.get("mesa", "#2a1710"))
    so = _amp(m, W, H, .020 * u, 6)
    mesa = cv2.multiply(mesa, cv2.merge([255 - cv2.convertScaleAbs(so, alpha=.85)] * 3), scale=1 / 255.0)
    o = _mezcla(mesa, hoja, m)
    if tip is not None:                                       # sombra de la mano
        x, y = cv2.perspectiveTransform(np.float32([[tip]]), M)[0, 0]
        q8 = np.zeros((H // 8, W // 8), np.uint8)
        k8 = u / 8.0
        cv2.ellipse(q8, (int(x / 8 + .115 * k8), int(y / 8 + .105 * k8)), (int(.125 * k8), int(.070 * k8)), 38, 0, 360, 255, -1)
        cv2.line(q8, (int(x / 8 + .004 * k8), int(y / 8 + .004 * k8)), (int(x / 8 + .10 * k8), int(y / 8 + .09 * k8)), 255, max(1, int(.020 * k8)))
        cv2.line(q8, (int(x / 8 + .16 * k8), int(y / 8 + .15 * k8)), (int(x / 8 + .75 * k8), int(y / 8 + .80 * k8)), 255, max(1, int(.13 * k8)))
        q8 = cv2.GaussianBlur(q8, (0, 0), max(.8, .016 * k8))
        o = cv2.multiply(o, cv2.merge([255 - cv2.convertScaleAbs(cv2.resize(q8, (W, H), interpolation=cv2.INTER_CUBIC), alpha=.46)] * 3), scale=1 / 255.0)
    lx, ly = s.get("vela", [.98, .16] if not v else [.92, .10])
    o = cv2.multiply(o, _luz_vela(W, H, lx, ly, s.get("piso", .20), s.get("alcance", 1.45 if not v else 1.55)), scale=_flama(i) * s.get("luz", 1.12) / 255.0)
    o = PE.tilt_dof(o, s.get("foco_corto", .8), "y", .60, .50)
    return _sub(o, s, W, H, i)


# ----------------------------------------------------------------------------- nervios
def _brota(lay, arr, p, t0, u, r, nivel, g, largo, curva=.16):
    """Ramas hijas a lo largo de un trazo; cada punto guarda en `arr` a qué distancia (en u) llega la señal."""
    n = len(p)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] / u
    for q in range(r.randint(2, 5) if nivel > 1 else r.randint(1, 4)):
        j = r.randint(int(n * .15), n - 2)
        t = p[min(n - 1, j + 2)] - p[j]
        a = math.atan2(t[1], t[0]) + r.choice([-1, 1]) * r.uniform(.45, 1.15)
        L = largo * r.uniform(.45, 1.0)
        z, x = [p[j].copy()], p[j].copy()
        for _ in range(max(4, int(L / .012))):
            a += r.normal(0, curva); x = x + np.array([math.cos(a), math.sin(a)]) * .012 * u; z.append(x)
        z = np.float32(z)
        _nervio(lay, arr, z, t0 + d[j], u, g * .66)
        if nivel > 1:
            _brota(lay, arr, z, t0 + d[j], u, r, nivel - 1, g * .66, largo * .62)


def _nervio(lay, arr, p, t0, u, g, punta=.45):
    n = len(p)
    d = t0 + np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] / u
    P = np.int32(np.round(p * 16))
    for j in range(n - 1):
        w = max(1, int(round(g * (1 - (1 - punta) * j / float(n)))))
        cv2.line(lay, tuple(P[j].tolist()), tuple(P[j + 1].tolist()), int(255 * (1 - .35 * j / n)), w, cv2.LINE_AA, 4)
        cv2.line(arr, (int(p[j][0]), int(p[j][1])), (int(p[j + 1][0]), int(p[j + 1][1])), float(d[j]), w + 4)


def _nervios(R, s, i, k):
    """Cuatro señales hacen fila frente a una puerta y una quinta entra directo: al llegar, enciende toda la red. Tejido visto de cerca, con fondo y primer plano fuera de foco."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    G, C = [np.float32(p) * (W, H) for p in ((s.get("puerta", [.490, .455]), s.get("centro", [.665, .470])) if not v else (s.get("puerta", [.50, .335]), s.get("centro", [.50, .500])))]

    def red():
        r = _rng("red", s.get("semilla", 3))
        l1, a1 = np.zeros((H, W), np.uint8), np.full((H, W), 99, np.float32)
        l2, a2 = np.zeros((H, W), np.uint8), np.full((H, W), 99, np.float32)
        cola = []
        for q in range(4):
            if not v:
                p = [[-.03 * W, (.180 + .172 * q) * H], [.16 * W, (.188 + .168 * q) * H], [.32 * W, (.325 + .088 * q) * H], G + [-.030 * u, (q - 1.5) * .034 * u]]
            else:
                p = [[(.14 + .24 * q) * W, -.02 * H], [(.15 + .235 * q) * W, .115 * H], [(.30 + .135 * q) * W, .225 * H], G + [(q - 1.5) * .040 * u, -.030 * u]]
            c = _curva([np.float32(z) for z in p], 26)
            c = _densa(c + np.interp(np.arange(len(c)), np.linspace(0, len(c), 9), r.normal(0, 1, 9))[:, None] * np.float32([.2, 1] if not v else [1, .2]) * .010 * u * np.sin(np.linspace(0, math.pi, len(c)))[:, None], .010 * u)
            cola.append(c)
            _nervio(l1, a1, c, 0, u, .0052 * u, .8)
            _brota(l1, a1, c[:int(len(c) * .8)], 0, u, r, 2, .0040 * u, .13)
        di = [[.86 * W, 1.03 * H], [.80 * W, .86 * H], [.735 * W, .66 * H], C] if not v else [[.80 * W, 1.02 * H], [.74 * W, .86 * H], [.60 * W, .66 * H], C]
        di = _densa(_curva([np.float32(z) for z in di], 30), .010 * u)
        Ld = float(np.hypot(*np.diff(di, axis=0).T).sum() / u)
        for q in range(s.get("dendritas", 17)):               # la red que se enciende desde el centro
            a = q * 2 * math.pi / 17 + r.uniform(-.16, .16)
            L = r.uniform(.34, .80) * (1 + .55 * abs(math.cos(a)) if not v else 1 + .55 * abs(math.sin(a)))
            z, x = [C + np.float32([math.cos(a), math.sin(a)]) * .020 * u], C.copy()
            x = z[0]
            for _ in range(int(L / .013)):
                a += r.normal(0, .105); x = x + np.float32([math.cos(a), math.sin(a)]) * .013 * u; z.append(x)
            z = np.float32(z)
            _nervio(l2, a2, z, .02, u, .0060 * u, .25)
            _brota(l2, a2, z, .02, u, r, 3, .0044 * u, .20)
        _nervio(l2, a2, di, -Ld, u, .0066 * u, 1.0)
        fo, x = [np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)], np.full((H, W), 0, np.float32)
        for q in range(11):                                   # tejido de atrás y dos o tres ramas gruesas pegadas al lente
            a = r.uniform(0, 6.28); z = [np.float32([r.uniform(0, 1) * W, r.uniform(0, 1) * H])]
            for _ in range(60):
                a += r.normal(0, .12); z.append(z[-1] + np.float32([math.cos(a), math.sin(a)]) * .016 * u)
            _nervio(fo[0], x, np.float32(z), 0, u, .0070 * u, .5); _brota(fo[0], x, np.float32(z), 0, u, r, 2, .005 * u, .2)
        for q in range(3):
            y = [.05, .93, .50][q]; z = _curva([np.float32([-.1 * W, y * H]), np.float32([.25 * W, (y + r.uniform(-.1, .1)) * H]), np.float32([.6 * W, (y + r.uniform(-.2, .2)) * H]), np.float32([1.1 * W, (y + r.uniform(-.3, .3)) * H])], 20)
            _nervio(fo[1], x, _densa(z, .02 * u), 0, u, r.uniform(.020, .045) * u, .9)
        return [l1, a1, l2, a2, _amp(fo[0], W, H, .0060 * u, 3), _amp(fo[1], W, H, .024 * u, 6), di] + cola
    l1, a1, l2, a2, atras, frente, di, *cola = _memo(("red", W, H, s.get("semilla", 3), tuple(G), tuple(C)), red)
    dur = float(s["dur"])
    ti = s.get("enciende_en", int(dur * .62))                 # cuadro en que la señal directa llega al centro
    viaje = s.get("viaje", 9)
    z = 1 + .075 * PE.EASE["inout"](i / dur)
    cam = lambda im, e: cv2.warpAffine(im, np.float32([[e, 0, C[0] * (1 - e)], [0, e, C[1] * (1 - e)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    c1, c2 = _col(s.get("color_fila", "#8f6a55")), _col(s.get("color", "#ffab5e"))
    T = (i - ti) * s.get("avance", .070)                      # qué tan lejos va la señal desde el centro (en u)
    Ld = float(np.hypot(*np.diff(di, axis=0).T).sum() / u)
    Td = -Ld + Ld * PE.clamp((i - ti + viaje) / float(viaje)) if i < ti else 0
    b1 = .30 + .42 * np.exp(-((((i * .022) % .50) + .02 - (a1 % .50)) / .035) ** 2) * (a1 < 90)
    b2 = np.where(a2 < T, .34 + .80 * np.exp(-np.clip(T - a2, 0, 9) / .20), .13)
    if i >= ti - viaje:
        b2 = np.where(a2 < 0, .18 + 1.1 * np.exp(-np.abs(Td - a2) / .055) + .35 * (a2 < Td), b2)
    m1, m2 = np.clip(l1 * b1, 0, 255).astype(np.uint8), np.clip(l2 * b2, 0, 255).astype(np.uint8)
    on = PE.clamp((i - ti + 1) / 5.0) * (1 - .30 * PE.clamp((i - ti - 5) / 14.0))
    f = np.empty((H, W, 3), np.uint8); f[:] = _bgr(s.get("fondo", "#0a0607"))
    if on > 0:
        g = _memo(("nuc", W, H, tuple(C)), lambda: (np.exp(-np.hypot((np.arange(W) - C[0])[None, :], (np.arange(H) - C[1])[:, None]) / (.42 * u)) * 255).astype(np.uint8))
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(g, alpha=on * .50 * q / 255.0) for q in _bgr("#a2401a")]))
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(cam(atras, 1 + (z - 1) * .45), alpha=(.20 + .25 * on) * q / 255.0) for q in _bgr("#8a4a34")]))
    capa = np.zeros((H, W, 3), np.uint8)
    for m, c, h1, h2 in ((m1, c1, .55, .35), (m2, c2, .95, .80)):
        g = cv2.addWeighted(_amp(m, W, H, .0055 * u, 3), h1 * 1.6, _amp(m, W, H, .030 * u, 6), h2 * 2.0, 0)
        capa = cv2.add(capa, cv2.merge([cv2.convertScaleAbs(g, alpha=q / 255.0) for q in c]))
        capa = cv2.add(capa, cv2.merge([cv2.convertScaleAbs(m, alpha=min(1.0, (q * .6 + 255 * .4) / 255.0)) for q in c]))
    f = cv2.add(f, cam(capa, z))
    # --- cuentas de luz: las de la fila se forman y se impacientan; la otra ni voltea
    pun, ca = np.zeros((H, W), np.uint8), lambda p: C + (p - C) * z
    for q, c in enumerate(cola):
        for j in range(s.get("fila", 5)):
            meta = 1 - (.030 + .060 * j) * (.62 * W if not v else .48 * H) / max(1.0, np.hypot(*(c[-1] - c[0])))
            x = min(meta, -.05 + (i + 30 - j * 7 - q * 3) * .034)
            if x <= 0:
                continue
            x += .0035 * math.sin(i * .8 + j * 1.9 + q) * (x >= meta - 1e-6)
            a = ca(c[int(np.clip(x, 0, 1) * (len(c) - 1))])
            cv2.circle(pun, (int(a[0] * 16), int(a[1] * 16)), int(.0052 * u * 16), int(200 + 40 * math.sin(i * .5 + j)), -1, cv2.LINE_AA, 4)
    if ti - viaje <= i <= ti:
        a = ca(di[int(PE.clamp((i - ti + viaje) / float(viaje)) * (len(di) - 1))])
        cv2.circle(pun, (int(a[0] * 16), int(a[1] * 16)), int(.0095 * u * 16), 255, -1, cv2.LINE_AA, 4)
    a = ca(C)
    cv2.circle(pun, (int(a[0] * 16), int(a[1] * 16)), int((.0060 + .0085 * on) * u * 16), int(90 + 165 * on), -1, cv2.LINE_AA, 4)
    g = cv2.addWeighted(_amp(pun, W, H, .007 * u, 3), 1.9, _amp(pun, W, H, .034 * u, 6), 2.6 + 3 * on, 0)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(g, alpha=q / 255.0) for q in _bgr("#ffa04e")]))
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(pun, alpha=q) for q in (.70, .90, 1.0)]))
    pg = ca(G)                                                # la puerta: dos arcos delgados que laten despacio
    lay = np.zeros((H, W), np.uint8)
    for q, (rx, ry) in enumerate(((.020, .098), (.031, .118))):
        ej = (int(rx * u * 16), int(ry * u * 16)) if not v else (int(ry * u * 16), int(rx * u * 16))
        cv2.ellipse(lay, (int(pg[0] * 16), int(pg[1] * 16)), ej, 0, 0, 360, int((150 if q == 0 else 80) * (.85 + .15 * math.sin(i * .25))), max(1, int(round(.0016 * u))), cv2.LINE_AA, 4)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(cv2.add(lay, cv2.convertScaleAbs(_amp(lay, W, H, .010 * u, 3), alpha=1.4)), alpha=q / 255.0) for q in _bgr("#d9b08c")]))
    w2, al, tin = _ft(s.get("fuente"), "sans"), s.get("alto", .0260 if not v else .0330) * u, s.get("tinta", "#e6d8c4")
    for q, t in enumerate(s.get("rotulos", [])[:4]):
        c = cola[q]
        if not v:
            _frase(f, t, i + 6 - q * 2, W, H, .070 * W, c[int(len(c) * .16)][1] - .034 * u, al, w2, tin, .3 * W, "l", 0, sombra=.6)
        else:
            _frase(f, t, i + 6 - q * 2, W, H, (.14 + .24 * q) * W, .088 * H, al, w2, tin, .3 * W, "c", 0, sombra=.6)
    if s.get("rotulo_directo"):
        _frase(f, s["rotulo_directo"], i - ti + viaje + 4, W, H, (.875 if not v else .800) * W, (.800 if not v else .770) * H, al * 1.15, _ft("cursiva"), "#ffd9a8", .3 * W, "l" if not v else "c", 0, sombra=.6)
    n8 = cam(frente, 1 + (z - 1) * 2.4)
    f = cv2.multiply(f, cv2.merge([255 - cv2.convertScaleAbs(n8, alpha=.75)] * 3), scale=1 / 255.0)       # lo pegado al lente tapa, no brilla
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(n8, alpha=(.05 + .10 * on) * q / 255.0) for q in _bgr("#b05a30")]))
    return _sub(f, s, W, H, i)


# ----------------------------------------------------------------------------- subrayado sobre papel
DICCIONARIO = [
    ("eclipse", "m.", "Momento en que algo pequeño tapa algo enorme."), ("eco", "m.", "Respuesta de quien solo sabe repetir lo último que oyó."),
    ("edad", "f.", "Cuenta que los demás llevan mejor que uno."), ("efectismo", "m.", "Afán de impresionar antes que de decir."),
    ("efectivo, va", "adj.", "Que sí funciona. 2. m. Dinero que se puede doblar."), ("efecto", "m.", "Lo que queda después de una causa."),
    ("efecto dominó", "m.", "Una cosa tira a la siguiente, y esa a la otra."), ("efecto mariposa", "m.", "Cambio mínimo que, con el tiempo, lo mueve todo."),
    ("efecto Proust", "m.", "Regreso súbito y vívido a un momento del pasado, provocado por un olor. Suele llevar a los primeros diez años de vida."),
    ("efectuar", "tr.", "Hacer, dicho con corbata."), ("efeméride", "f.", "Fecha que se recuerda porque alguien la anotó."),
    ("efervescente", "adj.", "Que no se está quieto por dentro."), ("eficaz", "adj.", "Que logra lo que promete."),
    ("efigie", "f.", "Retrato que mira de lado, casi siempre en monedas."), ("efímero, ra", "adj.", "Que dura lo que el humo de una vela."),
    ("égloga", "f.", "Poema con ovejas."), ("eje", "m.", "Línea que nadie ve y alrededor de la cual gira todo."), ("ejemplo", "m.", "Caso que se cuenta para no dar explicaciones."),
    ("elipsis", "f.", "Lo que se deja fuera porque ya se entendió."), ("embeleso", "m.", "Quedarse viendo sin darse cuenta."), ("ember", "", ""),
    ("emoción", "f.", "Lo que llega antes que las palabras."), ("enagua", "f.", "Prenda que las abuelas guardaban con jabón de olor."), ("encender", "tr.", "Hacer que algo empiece a gastarse."),
    ("enigma", "m.", "Pregunta que se ve mejor sin respuesta."), ("ensayo", "m.", "Intento que se queda escrito."), ("entonces", "adv.", "En aquel tiempo; casi siempre, en la infancia."),
    ("época", "f.", "Rato largo que solo se nota cuando termina."), ("esencia", "f.", "Lo que cabe en un frasco."), ("espera", "f.", "Tiempo que se mide con los pies."),
    ("estela", "f.", "Rastro de lo que ya pasó."), ("evocar", "tr.", "Llamar a alguien que no va a venir."), ("extrañar", "tr.", "Notar un hueco con forma de alguien.")]


def _pagina_dic(K, clave, entradas, papel, tinta, cw=1640):
    """Página de diccionario a dos columnas, grande. Devuelve la imagen y la caja (x0, línea base, x1, altura de mayúscula) de la palabra que se va a subrayar."""
    px, mg, cw, gt = 76 * K, 170 * K, cw * K, 150 * K
    Lw, Lh = int(2 * mg + 2 * cw + gt), int(4100 * K)
    g = np.zeros((Lh, Lw), np.uint8)
    wn, wr, wi = _ft("lectura_negra"), _ft("lectura"), _ft("cursiva")
    lh, caja = px * 1.46, None

    def pon(t, x, y, w, p):
        m, pad, base = _pal(t, p, w)
        x, y = int(round(x - pad)), int(round(y - base))
        a, b, c, d = max(0, y), min(Lh, y + m.shape[0]), max(0, x), min(Lw, x + m.shape[1])
        if b > a and d > c:
            g[a:b, c:d] = cv2.max(g[a:b, c:d], m[a - y:b - y, c - x:d - x])
        return _anc(t, p, w)
    ent = [e for e in entradas if e[2]]
    ic = next((q for q, e in enumerate(ent) if e[0].lower() == clave.lower()), 0)

    def compone(ent, x0, y, alto):
        nonlocal caja
        for tit, gra, tex in ent:
            if y > alto:
                break
            es = tit.lower() == clave.lower()
            x = x0
            a = pon(tit, x, y, wn, px)
            if es:
                caja = (x, y, x + a, _cap(wn, int(px))[0])
            x += a + px * .30
            if gra:
                x += pon(gra, x, y, wi, px * 1.08) + px * .28
            ws, lin, xi = tex.split(), [], x
            for w in ws + [None]:
                an = sum(_anc(p, px, wr) for p in lin) + (len(lin)) * px * .26 + (_anc(w, px, wr) if w else 0)
                if w is None or xi + an > x0 + cw:
                    hu = px * .26
                    if w is not None and len(lin) > 1:        # justificada
                        hu = (x0 + cw - xi - sum(_anc(p, px, wr) for p in lin)) / (len(lin) - 1)
                    for p in lin:
                        xi += pon(p, xi, y, wr, px) + hu
                    if w is None:
                        break
                    y += lh; xi = x0 + px * .62; lin = []
                lin.append(w)
            y += lh * 1.22
        return y
    yc = Lh * .47                                             # la palabra clave cae a media página
    alto = lambda e: (1 + (_anc(e[0], px, wn) + _anc(e[2], px, wr) + px * 1.6) // (cw * .97)) * lh + lh * .22
    y = yc - sum(alto(e) for e in ent[:ic])
    compone(ent, mg, y, Lh)
    compone(ent[-14:] + ent[:8], mg + cw + gt, y - lh * .4, Lh)
    cv2.line(g, (int(mg + cw + gt / 2), 0), (int(mg + cw + gt / 2), Lh), 120, max(1, int(3 * K)))
    p = _papel(Lw, Lh, papel, 41, .8)
    n = cv2.resize(_rng("tin").normal(0, 1, (Lh // 3, Lw // 3)).astype(np.float32), (Lw, Lh), interpolation=cv2.INTER_LINEAR)
    g = np.clip(cv2.GaussianBlur(g, (0, 0), max(.5, .9 * K)).astype(np.float32) * (.90 + .07 * n), 0, 255).astype(np.uint8)       # tinta que no cargó parejo
    return [_color(p, g, tinta), np.float32(caja)]


def ig_diccionario(R, s, i, k):
    """La cámara recorre de cerca una palabra impresa en una página de diccionario y al final se aleja. Sin lápiz ni raya. Mismos parámetros que ig_punta."""
    return ig_punta(R, dict(s, lapiz=s.get("lapiz", False)), i, k)


def ig_punta(R, s, i, k):
    """La cámara va pegada a la punta de un lápiz que subraya una palabra impresa; al terminar se aleja y se alcanza a leer lo demás.
    texto: la palabra o frase que se subraya. entradas: [[palabra, abreviatura, definición], …] para la página; sin ellas usa la del kit."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    K = u / 1080.0
    ent, col = [tuple(e) for e in s.get("entradas", DICCIONARIO)], s.get("columna", 1640 if not v else 1230)
    cl = s.get("texto", "efecto Proust")
    if cl.lower() not in [e[0].lower() for e in ent]:
        ent = ent[:8] + [(cl, s.get("abrev", ""), s.get("definicion", " "))] + ent[9:]
    pag, (x0, yb, x1, cap) = _memo(("dic", round(K, 4), col, cl, str(ent), s.get("papel"), s.get("tinta")), lambda: _pagina_dic(K, cl, ent, s.get("papel", "#d6c9ad"), s.get("tinta", "#211a16"), col))
    dur, ini, fin = float(s["dur"]), s.get("inicio", 3), s.get("acaba", int(s["dur"] * .52))
    e = PE.clamp((i - ini + 1) / float(max(1, fin - ini)))
    e = PE.EASE["inout"](e) * .7 + e * .3
    xa, xb, yl = x0 - cap * .12, x1 + cap * .20, yb + cap * .42
    q = np.linspace(0, 1, 80)
    r = _rng("sub", cl)
    ln = np.stack([xa + (xb - xa) * q, yl + np.interp(q, np.linspace(0, 1, 7), r.normal(0, .035, 7)) * cap - (xb - xa) * .010 * q], 1)
    n = max(2, int(80 * e))
    tip = ln[n - 1]
    # --- el trazo se dibuja en la página (y se quita después: la página se guarda entre cuadros)
    a, b = np.maximum(0, ln.min(0) - cap * .5).astype(int), np.minimum([pag.shape[1], pag.shape[0]], ln.max(0) + cap * .5).astype(int)
    roi = pag[a[1]:b[1], a[0]:b[0]]
    guarda = roi.copy()
    if False:                                                 # prohibido subrayar: el lápiz recorre la palabra sin dejar raya
        m = np.zeros(roi.shape[:2], np.uint8)
        cv2.polylines(m, [np.int32(np.round((ln[:n] - a) * 16))], False, 255, max(1, int(cap * s.get("grueso", .13))), cv2.LINE_AA, 4)
        di = _memo(("dl", roi.shape[:2]), lambda: np.clip(105 + cv2.GaussianBlur(_rng("dl").normal(0, 1, roi.shape[:2]).astype(np.float32), (0, 0), max(.6, 1.4 * K)) * 190, 0, 255).astype(np.uint8))
        m = cv2.convertScaleAbs(cv2.subtract(m, cv2.convertScaleAbs(di, alpha=.55)), alpha=1.5)
        c = np.empty_like(roi); c[:] = _bgr(s.get("color", "#8f2f1d"))
        roi[:] = cv2.addWeighted(_mezcla(roi, cv2.multiply(roi, c, scale=1 / 215.0), m), .55, _mezcla(roi, c, m), .45, 0)
    # --- cámara
    al = PE.EASE["inout"](PE.clamp((i - fin + 3) / (dur - fin + 1)))
    z = PE.lerp(s.get("cerca", 1.16), s.get("lejos", .80), al)
    cen = np.float32([x0 + (col * .5 if v else 900) * K, yb + 76 * K * 1.33])
    foc = np.float32([PE.lerp(tip[0], (x0 + x1) / 2, .35), yl - cap * .6]) * (1 - al) + cen * al
    g = math.radians(PE.lerp(-4.2, -1.6, al))
    A = np.float32([[z * math.cos(g), -z * math.sin(g), 0], [z * math.sin(g), z * math.cos(g), 0], [0, 0, 1]])
    A[:2, 2] = -A[:2, :2] @ foc
    pe = s.get("inclina", .00023) / K
    B = np.float32([[1, 0, 0], [0, 1, 0], [0, -pe, 1]])       # lo de arriba queda más lejos
    D = np.float32([[1, 0, W * (.5 if not v else .5)], [0, 1, H * (.47 if not v else .45)], [0, 0, 1]])
    M = D @ B @ A
    f = cv2.warpPerspective(pag, M, (W, H), flags=cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if z < .8:
        f = cv2.addWeighted(f, .5, cv2.GaussianBlur(f, (0, 0), .55), .5, 0)
    roi[:] = guarda
    f = PE.tilt_dof(f, s.get("foco_corto", 1.0) * PE.lerp(1.25, .75, al), "y", .47 if not v else .45, .42 if not v else .30)
    # --- lápiz: punta en foco, cuerpo cada vez más borroso; al terminar se levanta y sale
    x, y = cv2.perspectiveTransform(np.float32([[tip]]), M)[0, 0]
    sal = PE.EASE["in"](PE.clamp((i - fin) / 9.0))
    if sal < 1 and s.get("lapiz", True):
        x, y = x + sal * .75 * u, y + sal * .70 * u
        an = math.radians(s.get("angulo", 41)) + .02 * math.sin(i * .5)
        d, nn = np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)])
        gr = .034 * u * z / 1.16 * 1.05
        tr = lambda l0, w0, l1, w1, o0=-1, o1=1: np.int32(np.round((np.float32([d * l0 + nn * w0 * o0, d * l1 + nn * w1 * o0, d * l1 + nn * w1 * o1, d * l0 + nn * w0 * o1]) + (x, y)) * 16))
        capa, ma = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8)
        lm, lc = gr * .9, gr * 3.6
        for col, l0, w0, l1, w1 in ((s.get("color", "#8f2f1d"), 0, gr * .06, lm, gr * .26), ("#b98a5c", lm, gr * .26, lc, gr), (s.get("color_lapiz", "#5a1d14"), lc, gr, 2.2 * u, gr)):
            for o0, o1, lz in ((-1, -.45, .50), (-.45, .15, 1.0), (.15, .55, .72), (.55, 1, .38)):
                cv2.fillPoly(capa, [tr(l0, w0, l1, w1, o0, o1)], tuple(int(c * lz) for c in _bgr(col)), cv2.LINE_AA, 4)
            cv2.fillPoly(ma, [tr(l0, w0, l1, w1)], 255, cv2.LINE_AA, 4)
        so = np.zeros((H // 6, W // 6), np.uint8)
        cv2.fillPoly(so, [np.int32((tr(0, gr * .2, 2.2 * u, gr * 1.5) / 16.0 + np.float32([.018 * u + sal * .05 * u, .060 * u + sal * .10 * u]) * np.float32([[.15], [1], [1], [.15]])) / 6)], 255)
        so = cv2.resize(cv2.GaussianBlur(so, (0, 0), max(.8, .018 * u / 6)), (W, H), interpolation=cv2.INTER_CUBIC)
        f = cv2.multiply(f, cv2.merge([255 - cv2.convertScaleAbs(so, alpha=.55 * (1 - sal))] * 3), scale=1 / 255.0)
        yy, xx = np.arange(H, dtype=np.float32)[:, None], np.arange(W, dtype=np.float32)[None, :]
        le = np.clip(((xx - x) * d[0] + (yy - y) * d[1]) / (.55 * u), 0, 1)
        o0 = _mezcla(f, cv2.GaussianBlur(capa, (0, 0), max(.5, (.0010 + .012 * sal) * u)), cv2.GaussianBlur(ma, (0, 0), max(.5, (.0010 + .012 * sal) * u)))
        b2, m2 = [_amp(z_, W, H, .016 * u, 4) for z_ in (capa, ma)]
        f = _mezcla(o0, cv2.add(cv2.multiply(f, cv2.merge([255 - m2] * 3), scale=1 / 255.0), b2), (le * 255).astype(np.uint8))
    lx, ly = s.get("vela", [.90, -.10] if not v else [.88, .04])
    f = cv2.multiply(f, _luz_vela(W, H, lx, ly, s.get("piso", .20), s.get("alcance", 1.40 if not v else 1.60)), scale=_flama(i) * s.get("luz", 1.14) / 255.0)
    return _sub(f, s, W, H, i)


# ----------------------------------------------------------------------------- el plano se quema
def ig_quema(A, B, i, n, p, seed):
    """TRANS: el plano que sale es papel y se quema desde `origen`; la brasa come la orilla y por el hueco se ve el plano que entra."""
    H, W = A.shape[:2]
    u = PE.corto(W, H)
    ox, oy = p.get("origen", [.62, .60])
    q = 2

    def campo():
        yy, xx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
        r = np.hypot((xx * q - ox * W) / u, (yy * q - oy * H) / u)
        n_ = lambda e, s, o: cv2.resize(_ruido(W, H, e * u, s, o), (W // q, H // q), interpolation=cv2.INTER_AREA) - .5
        d = r + n_(.40, 121 + seed, 3) * .62 + n_(.060, 122 + seed, 3) * .085
        for x, y, f in p.get("otros", [[.16, .30, .34]]):     # otros puntos donde prende un poco después
            d = np.minimum(d, np.hypot((xx * q - x * W) / u, (yy * q - y * H) / u) + f + n_(.30, 123 + seed, 3) * .50 + n_(.055, 124 + seed, 3) * .085)
        return [d - d.min(), n_(.030, 125, 2) + .5]
    d, chis = _memo(("qmz", W, H, ox, oy, seed), campo)
    t = (i + 1) / float(n)
    h = PE.lerp(-.10, float(d.max()) + .12, PE.EASE["in"](t) * .45 + t * t * .55)
    e = d - h                                                 # <0 hueco · 0 brasa · luego carbón · luego tostado
    up = lambda m: cv2.resize(np.clip(m * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    tos = up(np.clip(1 - (e - .02) / .26, 0, 1) ** 1.6)
    car = up(np.clip(1 - (e - .010) / .046, 0, 1) ** 1.2)
    hue = up(np.clip(.5 - e / .0045, 0, 1))
    par = .72 + .28 * math.sin(i * 1.3) + (chis - .5) * 1.1
    bra = np.exp(-(np.clip(e - .003, 0, 9) / .0075) ** 1.2) * (e > -.004) * np.clip(par, .15, 1.5)
    f = cv2.multiply(A, cv2.merge([255 - cv2.convertScaleAbs(tos, alpha=k) for k in (.86, .66, .44)]), scale=1 / 255.0)       # tostado: se va el azul, luego el verde
    f = _color(f, car, p.get("carbon", "#0c0806"), .97)
    f = _mezcla(f, B, hue)
    b8 = up(bra)
    g = cv2.addWeighted(_amp(b8, W, H, .010 * u, 3), 1.5, _amp(b8, W, H, .055 * u, 6), 1.9, 0)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(g, alpha=c / 255.0) for c in _bgr(p.get("color", "#ff6a1c"))]))
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(b8, alpha=c) for c in (.32, .70, 1.0)]))
    lay = np.zeros((H, W), np.uint8)                          # pavesas que se sueltan de la orilla y suben
    ys, xs = np.where(np.abs(e) < .006)
    r = _rng("pav", seed)
    for j in range(p.get("chispas", 26)):
        t0 = r.uniform(0, n * .85)
        if i < t0 or not len(xs):
            continue
        z = _rng("pv", seed, j)
        w = (i - t0) / 24.0
        if w > .9:
            continue
        c = z.randint(len(xs))
        x = xs[c] * q + (z.uniform(-.1, .1) * w + .02 * math.sin(i * .5 + j)) * u
        y = ys[c] * q - z.uniform(.25, .60) * w * u
        cv2.circle(lay, (int(x * 16), int(y * 16)), int(z.uniform(.0010, .0026) * u * 16), int(235 * (1 - w / .9)), -1, cv2.LINE_AA, 4)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(cv2.add(lay, cv2.convertScaleAbs(_amp(lay, W, H, .006 * u, 3), alpha=1.6)), alpha=c / 255.0) for c in _bgr("#ff9a45")]))
    return f


# ----------------------------------------------------------------------------- miradas en lo oscuro
def _miradas(R, s, i, k):
    """Franjas de ojos filmados que se abren una por una en lo negro. `ojos` = [x0, y0, x1, y1] de la zona de los ojos en la toma (si falta, se busca la cara)."""
    W, H = R.W, R.H
    u, v, fps = PE.corto(W, H), PE.fmt(W, H) != "h", float(R.fps)
    im0 = R.source(s["src"]).frame(s.get("in", 0))
    caja = s.get("ojos")
    if not caja:
        c = _memo(("mic", s["src"], s.get("in", 0)), lambda: _cara(im0)) or (.5, .40, .30)
        al = c[2] * im0.shape[1] / float(im0.shape[0]) * .30
        caja = [c[0] - c[2] * .52, c[1] - al * .5, c[0] + c[2] * .52, c[1] + al * .5]
    r, n = _rng("mir", s.get("semilla", 2)), s.get("cuantas", 9)
    f = np.empty((H, W, 3), np.uint8); f[:] = _bgr(s.get("fondo", "#060404"))
    asp = (caja[2] - caja[0]) * im0.shape[1] / ((caja[3] - caja[1]) * im0.shape[0])
    puestas, q = [], 0
    while len(puestas) < n and q < 900:                       # se acomodan sin encimarse; la primera, grande y casi al centro
        q += 1
        an = (.46 if not puestas else r.uniform(.14, .30)) * (W if not v else W * 1.55)
        h = an / asp
        x, y = (W * .5, H * .46) if not puestas else (r.uniform(.04, .96) * W, r.uniform(.06, .80 if not v else .84) * H)
        if all(abs(x - a) > (an + b) * .53 or abs(y - c) > (h + d) * .80 for a, c, b, d in puestas):
            puestas.append((x, y, an, h))
    for j, (x, y, an, h) in enumerate(puestas):
        lo = i - s.get("inicio", 2) - j * s.get("cada", 4)
        if lo < 0:
            continue
        z = _rng("mz", j)
        ab = PE.EASE["out"](PE.clamp((lo + 1) / 6.0))
        pa = (lo + z.randint(0, 20)) % z.randint(30, 46)      # parpadean cada quien a su tiempo
        ab *= 1 - (.92 * math.sin(math.pi * pa / 5.0) if lo > 10 and pa < 5 else 0)
        im = R.source(s["src"]).frame(s.get("in", 0) + ((i + j * 5) % s.get("vuelta", 24)) / fps)
        H0, W0 = im.shape[:2]
        w, h2 = max(8, int(an)), max(6, int(h))
        rec = im[int(caja[1] * H0):int(caja[3] * H0), int(caja[0] * W0):int(caja[2] * W0)]
        rec = cv2.resize(cv2.flip(rec, 1) if j % 3 == 1 else rec, (w, h2), interpolation=cv2.INTER_AREA if w < rec.shape[1] else cv2.INTER_CUBIC)

        def orilla():                                         # franja de luz: orillas largas y blandas
            a, b = np.linspace(-1, 1, w)[None, :], np.linspace(-1, 1, h2)[:, None]
            return [(np.abs(a) ** 2.6).astype(np.float32), np.abs(b).astype(np.float32)]
        ex, by = _memo(("mio", w, h2), orilla)
        m = np.clip((1 - ex - (by / max(.04, ab)) ** 2) / .55, 0, 1)
        luz = s.get("luz", 1.5) * (1.0 if j == 0 else .78) * (.9 + .1 * math.sin(i * .6 + j))
        g = cv2.cvtColor(rec, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
        lo_, hi_ = np.percentile(g, (4, 93))
        rec = np.clip((np.clip((g - lo_) / max(8.0, hi_ - lo_), 0, 1) ** 1.25 * 205 * .72 + rec * .42) * luz * .82 * m[..., None], 0, 255).astype(np.uint8)
        x0, y0 = int(x - w / 2), int(y - h2 / 2)
        a, b, c, d = max(0, y0), max(0, x0), min(H, y0 + h2), min(W, x0 + w)
        if c > a and d > b:
            f[a:c, b:d] = cv2.max(f[a:c, b:d], rec[a - y0:c - y0, b - x0:d - x0])
    return _sub(f, s, W, H, i)


def _llama(a, fase=0.0):
    """Contorno de una llama (a = 0 en la punta), centrada y de radio cercano a 1: gota que se inclina un poco."""
    a = np.asarray(a, np.float32)
    x, y = .60 * np.sin(a) * np.abs(np.sin(a / 2)) ** 1.35, .10 - 1.02 * np.cos(a) - .16 * np.cos(a / 2) ** 8
    q = np.clip((.6 - y) / 1.8, 0, 1) ** 2
    return np.stack([x + q * .13 * math.sin(fase), y], 1)


SHOTS = {"ig_humo": ig_humo, "ig_simbolico": ig_simbolico, "ig_pelicula": ig_pelicula, "ig_rostro": ig_rostro, "ig_materia": ig_materia, "ig_grano": ig_grano,
         "ig_doble": ig_doble, "ig_aro": ig_aro, "ig_metamorfosis": ig_metamorfosis, "ig_pintura": ig_pintura, "ig_fichas": ig_fichas, "ig_punta": ig_punta, "ig_diccionario": ig_diccionario}
GFX = {"ig_frase": ig_frase}
TRANS = {"ig_quema": ig_quema, "ig_astillas": ig_astillas, "ig_remolino": ig_remolino, "ig_motas": ig_motas, "ig_adelantado": ig_adelantado}
POST = {"ig_estrobo": ig_estrobo}
