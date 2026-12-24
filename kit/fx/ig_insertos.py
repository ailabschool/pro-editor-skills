"""ig_insertos: insertos generados, sin material (skill general `insertos-generados`).

14 técnicas para cuando la voz dice algo abstracto y no hay imagen que lo ilustre: se dibujan por código. Las que
necesitan un plano tuyo (`src`) lo dicen. Tamaños en fracción del lado corto: 16:9, 9:16 y 1:1.

SHOTS ig_simbolico     "modo": "trazos" (ramas que crecen), "ojos" (miradas que se encienden) o "dibujo" (línea que se llena de color y se quema)
      ig_pelicula      interludio de película rayada, cinta y papel roto, 3 cuadros cada textura, con subtítulo fijo
      ig_rostro        retrato (src) a alto contraste que alterna positivo y negativo, líneas que lo cruzan y franjas repetidas de los ojos
      ig_materia       ráfaga de papel rasgado, brochazos, fuego y tinta, 4 cuadros cada uno
      ig_grano         campo de trazos cortos orientados que fluye: respiro o fondo de texto
      ig_doble         doble exposición: la silueta de una persona (src) rellena de otra textura, sobre un paisaje lavado
      ig_aro           aro de luz con filo irisado, fijo a través de destellos y cambios de fondo
      ig_metamorfosis  una misma mancha de luz se deforma entre destellos mientras cambia el fondo
      ig_pintura       manchas de pintura simétricas que invaden el plano, se vuelven una forma de luz y colapsan a un icono
      ig_fichas        palabra · icono · palabra; luego el icono se multiplica 4 → 16 → 64 mientras se completa la frase
      ig_punta         cámara pegada a la punta de un plumón: baja, dobla, subraya la frase y se aleja
POST  ig_estrobo       normal / quemado / negro / franja invertida sobre el plano, como remate
TRANS ig_astillas (el plano se barre en astillas) · ig_remolino · ig_motas (el nuevo se arma desde puntos) · ig_adelantado (el sujeto del plano nuevo entra antes que su fondo)

Subtítulo en cualquier escena: "sub": "texto", "sub_estilo": "negrita" (predeterminado) o "maquina" (máquina de escribir amarilla).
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


def _sub(f, s, W, H, i=99):
    if not s.get("sub"):
        return f
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seg(W, H)
    maq = s.get("sub_estilo") == "maquina"
    px = s.get("sub_alto", .052 if maq else .056) * u
    ws, lin, cur = s["sub"].split(), [], ""
    fu, tr = (MAQ, 0) if maq else ("ExtraBold", -0.02)
    col = s.get("sub_color", "#f0dc82" if maq else "#ffffff")
    for w in ws:
        if cur and _txt(cur + " " + w, px, fu, col, tr).shape[1] > (x1 - x0) * .92:
            lin.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lin.append(cur)
    base = y1 - .02 * u - (len(lin) - 1) * px * 1.12
    a = PE.clamp((i + 1) / 3.0)
    for q, l in enumerate(lin):
        im = PE.text_rgba(l, int(px), fu, col, tr, 0.0, 0.0)
        cy = base + q * px * 1.12
        pad = int(.03 * u)
        v = cv2.GaussianBlur(cv2.copyMakeBorder(im[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), .010 * u)
        PE.blit(f, np.dstack([np.zeros(v.shape + (3,), np.uint8), cv2.convertScaleAbs(v, alpha=3.2 if maq else 1.8)]), W / 2, cy, (.80 if maq else .72) * a)
        PE.blit(f, im, W / 2, cy, a)
    return f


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
    lo, hi = _col("#0a1318"), _col("#dcdccb")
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
        nt = 5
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
            cv2.polylines(lay, [np.int32(P[:max(2, int(60 * e))] * 8)], False, 255, max(3, int(r.uniform(.012, .024) * u)), cv2.LINE_AA, 3)
        sh = cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .01 * u / 4)
        f = _color(f, cv2.resize(sh, (W, H)), osc if neg else cla, .55)
        f = _color(f, lay, cla if neg else osc)
        fin = np.zeros((H, W), np.uint8)
        for q in range(s.get("trazos", 9)):                    # tiza fina que baja de los ojos y rodea la cara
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
        for lado in (-1, 1):                                   # garabato sobre cada ojo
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
        f = _papel(W, H, "#f3efe6", 51)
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
        f = _color(f, (np.clip((.010 - d) / .003, 0, 1) * 255).astype(np.uint8), "#fbf9f3")
        return _mezcla(f, _papel(W, H, a, 54), (np.clip((-.004 - d) / .003, 0, 1) * 255).astype(np.uint8))
    if tipo == 1:                                              # brochazos cruzados
        f = _papel(W, H, a, 55)
        for q in range(7):
            col = [b, c, "#f3efe6", b][q % 4]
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
        f = _papel(W, H, "#f3efe6", 56)
        C = _curva([[-.05 * W, H * r.uniform(.3, .7)], [.3 * W, H * r.uniform(.2, .8)], [.65 * W, H * r.uniform(.25, .75)], [1.02 * W, H * r.uniform(.3, .7)]], 40)
        _brocha(f, C, .34 * u, a, r, .8)
        for q in range(26):
            j = r.randint(20, len(C))
            x, y = C[j] + r.normal(0, .16 * u, 2)
            cv2.circle(f, (int(x), int(y)), max(1, int(abs(r.normal(0, .006)) * u) + 1), _bgr(a), -1, cv2.LINE_AA)
        return f
    f = _papel(W, H, a, 57)                                    # mancha de tinta con salpicaduras y escurridos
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
    pal = s.get("paleta", ["#d9432b", "#1f4e8c", "#f0a81e", "#e87fa8", "#26705a"])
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
    f = np.full((H, W, 3), _bgr(s.get("fondo", "#0d0e10")), np.uint8)
    n = int(s.get("cuantos", 2600) * W * H / (1920.0 * 1080))
    r = _rng("gra", k)
    px, py, lar = r.rand(n) * W, r.rand(n) * H, r.rand(n)
    campo = _ruido(W, H, .55 * u, 21 + k, 2)
    t = i * s.get("vel", .02)
    ang = campo[np.clip(py.astype(int), 0, H - 1), np.clip(px.astype(int), 0, W - 1)] * math.pi * 4 + t * 2 + np.sin(px / W * 3 + t) * .6
    L = (.010 + .026 * lar) * u
    ox, oy = np.cos(ang + 1.3) * t * 40, np.sin(ang + 1.3) * t * 40
    cols = s.get("colores", ["#efe8d6", "#7d786c", "#d9a441"])
    idx = r.choice(len(cols), n, p=np.array([.38, .42, .20]) if len(cols) == 3 else None)
    dist = np.hypot((px - W / 2) / W, (py - H / 2) / H)
    apaga = np.clip((dist - .10) / .25, .18, 1) if s.get("texto") else np.ones(n)          # alrededor del texto el campo baja de luz
    a = np.stack([(px + ox) % W, (py + oy) % H], 1)
    b = a + np.stack([np.cos(ang) * L, np.sin(ang) * L], 1)
    for c in range(len(cols)):
        for nivel in (.25, .55, 1.0):
            sel = (idx == c) & (np.abs(apaga - nivel) <= .2 + .05 * (nivel == 1.0))
            if sel.any():
                cc = _col(cols[c]) * nivel + _col(s.get("fondo", "#0d0e10")) * (1 - nivel)
                cv2.polylines(f, list(np.int32(np.stack([a[sel], b[sel]], 1) * 8)), False, tuple(float(v) for v in cc), max(1, int(.0024 * u)), cv2.LINE_AA, 3)
    if s.get("texto"):
        x0, y0, x1, y1 = _seg(W, H)
        tm = _txt(s["texto"], s.get("alto", .17) * u, "Black", s.get("tinta", "#ffffff"), -0.04, (x1 - x0) * .9)
        pad = int(.1 * u)
        v = cv2.GaussianBlur(cv2.copyMakeBorder(tm[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), .035 * u)
        e = PE.EASE["out"](PE.clamp((i + 1) / 10.0))
        PE.blit(f, np.dstack([np.zeros(v.shape + (3,), np.uint8), v]), W / 2, H / 2, e)
        PE.blit(f, tm, W / 2, H / 2, e, .97 + .03 * e + .02 * i / float(s["dur"]))
    return _sub(_grano(f, i, .08), s, W, H, i)


# ----------------------------------------------------------------------------- doble exposición
def ig_doble(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    t = i / float(R.fps)
    p = i / float(max(1, s["dur"] - 1))
    suj = _clip(R, s["src"], s.get("in", 0) + t * .5, W, H, s.get("foco", (.5, .5)), 1.0 + .04 * p)
    g = cv2.GaussianBlur(cv2.cvtColor(suj, cv2.COLOR_BGR2GRAY), (0, 0), .002 * u)
    m = _persona(suj) if s.get("silueta", "persona") == "persona" else None
    if m is None:
        x = np.clip((g.astype(np.float32) / 255.0 - s.get("umbral", .42)) / .12, 0, 1)
        m = cv2.GaussianBlur(((x if s.get("silueta") == "clara" else 1 - x) * 255).astype(np.uint8), (0, 0), .003 * u)
    claro = _col(s.get("papel", "#efe6d6"))
    fon = _clip(R, s["fondo"], s.get("in_fondo", 0) + t, W, H, (.5, .5), 1.08 - .06 * p)
    fg = cv2.cvtColor(cv2.GaussianBlur(fon, (0, 0), .003 * u), cv2.COLOR_BGR2GRAY)
    fon = cv2.addWeighted(fon, .35, cv2.cvtColor(fg, cv2.COLOR_GRAY2BGR), .65, 0)
    cl = np.empty_like(fon)
    cl[:] = claro
    lav = s.get("lava", .72)
    fon = cv2.addWeighted(fon, 1 - lav, cl, lav, 18)          # el paisaje queda lavado, casi papel
    tex = _clip(R, s["relleno"], s.get("in_relleno", 0) + t, W, H, (.5, .5), 1.05 + .18 * p)
    tex = cv2.convertScaleAbs(tex, alpha=1.15, beta=-12)
    lo, hi = np.percentile(g[m > 128], (6, 96)) if (m > 128).any() else (20, 220)
    sj = np.clip((g.astype(np.float32) - lo) / max(1.0, hi - lo), 0, 1) ** 1.35 * .82        # la persona, en grises oscuros
    sj3 = np.clip(sj[..., None] * claro, 0, 255).astype(np.uint8)
    den = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(tex), cv2.bitwise_not(sj3), scale=1 / 255.0))      # «pantalla»: en sus sombras vive la textura
    e = PE.EASE["inout"](PE.clamp((i + 1) / float(s.get("funde", 14))))
    f = _mezcla(fon, den, cv2.convertScaleAbs(m, alpha=e))
    bor = cv2.subtract(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .02 * u / 4), cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA))
    f = cv2.add(f, np.clip(cv2.resize(bor, (W, H))[..., None].astype(np.float32) / 255 * _col(s.get("halo", "#ffe2b0")) * .55 * e, 0, 255).astype(np.uint8))
    return _sub(_grano(f, i, .09), s, W, H, i)


# ----------------------------------------------------------------------------- aro de luz y metamorfosis
def _irisado(ang, i):
    """Color de película de jabón: tonos claros que giran con el ángulo."""
    base = np.stack([.5 + .5 * np.cos(ang * 2 + i * .05 + f) for f in (0.0, 2.1, 4.2)], -1)
    return 120 + 135 * base.astype(np.float32)


def _fondo_luz(R, s, n, i, W, H, u):
    """Fondo para las escenas de luz: un plano oscurecido y frío, o un degradado con motas desenfocadas."""
    if s.get("srcs"):
        f = _clip(R, s["srcs"][n % len(s["srcs"])], s.get("in", .4) + i / float(R.fps), W, H, (.5, .5), 1.04 + .002 * (i % 30))
        g = cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        f = cv2.addWeighted(f, .5, g, .5, 0)
        return cv2.convertScaleAbs(f, alpha=s.get("oscurece", .42))
    pal = s.get("fondos", ["#101a33", "#2a1030", "#0e2a26", "#2e1c0e"])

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


def ig_aro(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    cada = s.get("cada", 10)
    f = _fondo_luz(R, s, i // cada, i, W, H, u)
    cx, cy = s.get("x", .5) * W, s.get("y", .46) * H
    rad = s.get("radio", .27) * u * (1 + .012 * math.sin(i * .15)) * PE.EASE["out"](PE.clamp((i + 2) / 8.0))
    gro = s.get("grosor", .016) * u
    yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    dx, dy = xx - cx / 2, yy - cy / 2
    d, ang = np.hypot(dx, dy) * 2, np.arctan2(dy, dx)
    viv = .62 + .38 * np.cos(ang - i * .06)                    # una zona del aro brilla más y va girando
    x = (d - rad) / gro
    filo = np.exp(-(x * 3.2) ** 2) * (.6 + .6 * viv)
    fuera = np.where(x > 0, np.exp(-x * .55), np.exp(x * 1.6)) * viv
    luz = _irisado(ang + d / u * 6, i) * fuera[..., None] * .85 + filo[..., None] * 255
    luz += np.exp(-np.abs(d - rad) / (.16 * u))[..., None] * _col(s.get("color", "#a9c4ff")) * .28
    if s.get("disco", False):
        luz += _suave(rad, rad - gro * 2, d)[..., None] * 225.0
    raya = np.exp(-(dy * 2 / (.0035 * u)) ** 2) * np.exp(-(np.abs(np.abs(dx * 2) - rad) / (.30 * u)))       # destello anamórfico
    luz += raya[..., None] * _col("#bcd4ff") * .75
    f = cv2.add(f, cv2.resize(np.clip(luz, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR))
    loc = i % cada
    if i >= cada and loc < s.get("destello", 3):               # destello en cada cambio de fondo; el aro no se mueve
        q = 1 - loc / float(s.get("destello", 3))
        f = cv2.convertScaleAbs(f, alpha=1 + 1.3 * q, beta=70 * q)
    return _sub(_grano(f, i, .09), s, W, H, i)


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
    rr = s.get("radio", .23) * u * (1 + irr + t * s.get("fuerza", .42) * np.cos(a * lob)) * (1 + .02 * math.sin(i * .3))
    cx, cy = W / 2, H * (.45 if s.get("sub") else .5)
    P = np.stack([cx + np.cos(a - math.pi / 2) * rr, cy + np.sin(a - math.pi / 2) * rr], 1) / 2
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
    if n and loc < s.get("destello", 3):
        q = 1 - loc / float(s.get("destello", 3))
        f = cv2.convertScaleAbs(f, alpha=1 + 1.0 * q, beta=70 * q)
    return _sub(_grano(f, i, .09), s, W, H, i)


# ----------------------------------------------------------------------------- pintura a icono
def _poli(forma, n=60):
    if forma == "estrella":
        return [[math.sin(q * math.pi / 5) * (1 if q % 2 == 0 else .42), -math.cos(q * math.pi / 5) * (1 if q % 2 == 0 else .42)] for q in range(10)]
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
    osc = s.get("fondo_fin", "#1a1f29")
    if i < ini_forma:                                          # 1) manchas simétricas que invaden, con otra paleta cada pocos cuadros
        base = _clip(R, s["src"], s.get("in", 0) + i / float(R.fps), W, H) if s.get("src") else _papel(W, H, s.get("fondo", "#14171d"), 33)
        paso = i // 2
        e = (paso * 2 + 2) / float(ini_forma)
        cb = s.get("cambia_cada", max(6, ini_forma // 4))
        q = i // cb
        pals = s.get("paletas", [["#2b1a2f", "#c65a7c", "#f6b8a6", "#fff3e4"], ["#2a1204", "#b4470f", "#f59b23", "#ffe9a8"], ["#101c0a", "#4d6b12", "#b7c22a", "#f5f0b0"], ["#1b0b34", "#7b2a8f", "#ff6a3d", "#ffd28a"]])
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
            f = cv2.convertScaleAbs(f, alpha=1.35, beta=18)
        return _sub(_grano(f, i, .10), s, W, H, i)
    # 2) la forma de luz: degradado por distancia al contorno; 3) colapsa a un icono chico y se queda
    e = PE.EASE["inout"](PE.clamp((i - ini_forma) / float(max(1, fin_forma - ini_forma))))
    rad = PE.lerp(1.15, s.get("punto", .07), e ** .8) * u
    if i > fin_forma:
        rad *= 1 + .16 * math.exp(-(i - fin_forma) * .35) * math.cos((i - fin_forma) * .9)   # asienta con un rebote corto
    qw, qh = W // 2, H // 2
    m = np.zeros((qh, qw), np.uint8)
    giro = (1 - e) * .5
    P = np.array(_poli(s.get("forma", "estrella")), np.float32) @ np.array([[math.cos(giro), -math.sin(giro)], [math.sin(giro), math.cos(giro)]], np.float32).T
    cv2.fillPoly(m, [np.int32((P * rad + (W / 2, H * (.45 if s.get("sub") else .5))) / 2 * 8)], 255, cv2.LINE_AA, 3)
    di = cv2.distanceTransform(m, cv2.DIST_L2, 5) * 2 / rad
    do = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) * 2 / rad
    v = np.where(m > 127, .52 - di * 1.0, .52 + do * .75)
    col = _rampa(np.clip(v, 0, 1), s.get("paleta_forma", ["#3d2a6b", "#a33fb5", "#ff7ab0", "#ffd9a0", "#ff8a3d", "#8f2d6d", "#2b1b45"]))
    fin = np.empty_like(col)
    fin[:] = _col(osc)
    a = PE.clamp((e - .55) / .35)                              # al hacerse chica se vuelve blanca sobre el fondo liso
    ic = fin * (1 - m[..., None] / 255.0) + 250.0 * (m[..., None] / 255.0) + (np.exp(-do * .9) * (1 - m / 255.0))[..., None] * _col("#ff9ac0") * .30 * (1 - a * .7)
    f = cv2.resize(np.clip(col * (1 - a) + ic * a, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    if i > fin_forma - 1:                                      # nítido en reposo
        f = np.empty_like(f)
        f[:] = _bgr(osc)
        lay = np.zeros((H, W), np.uint8)
        cv2.fillPoly(lay, [np.int32((P * rad + (W / 2, H * (.45 if s.get("sub") else .5))) * 8)], 255, cv2.LINE_AA, 3)
        f = _luz(f, lay, "#ff9ac0", u, .35, 250)
    if i - ini_forma < 3:
        f = cv2.convertScaleAbs(f, alpha=1.7 - .2 * (i - ini_forma), beta=60 - 20 * (i - ini_forma))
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
    if nombre == "bandeja":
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
    pasos = s.get("fichas") or [{"a": s.get("a", "REVISAR"), "icono": s.get("icono", "bandeja"), "b": s.get("b", "MENSAJES")}]
    pap, acc, tin = s.get("papel", "#e8e4e2"), s.get("acento", "#c2261f"), s.get("tinta", "#141210")
    cada, cmul = s.get("cada", 16), s.get("cada_mult", 11)
    n1 = len(pasos) * cada
    px = s.get("alto", .074) * u
    if i < n1:                                                 # palabra · icono · palabra
        q, loc = i // cada, i % cada
        rojo = q % 2 == 1
        f = _papel(W, H, acc if rojo else pap, 61 + q % 2)
        d = pasos[q]
        lado = int(s.get("icono_tam", .36) * u)
        ic = _icono(d.get("icono", "rayo"), lado, tin, pap if rojo else acc, acc if rojo else pap)
        ta, tb = _txt(d.get("a", ""), px, "ExtraBold", tin, -0.02, (x1 - x0) * .8), _txt(d.get("b", ""), px, "ExtraBold", tin, -0.02, (x1 - x0) * .8)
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
    f = _papel(W, H, acc if rojo else pap, 61 + (len(pasos) + m) % 2)
    g = 2 ** (m + 1)
    frase = s.get("remate", "DEMASIADO PARA UNA SOLA PERSONA").split()
    una = _txt(" ".join(frase), px, "ExtraBold", tin, -0.02).shape[1]
    if una > (x1 - x0) * .94 and una * .72 < (x1 - x0) * .94:   # si cabe en un renglón con un poco menos de cuerpo, un renglón
        px *= (x1 - x0) * .93 / una
    nv = max(1, int(math.ceil(len(frase) * (m + 1) / float(s.get("niveles", 3)))))
    lin, cur = [], ""                                          # la frase completa define el espacio; se va llenando
    for w in frase:
        if cur and _txt(cur + " " + w, px, "ExtraBold", tin, -0.02).shape[1] > (x1 - x0) * .94:
            lin.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lin.append(cur)
    fr = len(lin) * px * 1.25 + .05 * u                        # franja libre para la frase
    alto = ((y1 - y0) - fr) / 2.0
    cw, chh = (x1 - x0) / g, alto / (g / 2)
    lado = int(min(cw, chh) * (.78 if g > 2 else .74))
    ic = _icono(pasos[m % len(pasos)].get("icono", "rayo"), max(12, lado), tin, pap if rojo else acc, acc if rojo else pap)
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
        ful = _txt(l, px, "ExtraBold", tin, -0.02, x1 - x0)
        if vis:
            par = _txt(" ".join(ws[:vis]), px, "ExtraBold", tin, -0.02)
            z = ful.shape[1] / float(_txt(l, px, "ExtraBold", tin, -0.02).shape[1])
            xa = W / 2 - ful.shape[1] / 2 if v else x0
            PE.blit(f, par, xa + par.shape[1] * z / 2, cy, 1.0, z)
        cy += px * 1.25
    return _sub(_grano(f, i, .07), s, W, H, i)


# ----------------------------------------------------------------------------- seguir la punta del trazo
def ig_punta(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seg(W, H)
    dur = s["dur"]
    frase = s.get("texto", "más fácil así")
    tin = s.get("tinta", "#0e0f12")

    def letrero():                                             # en vertical, si hay tres palabras o más, va en dos renglones
        ws = frase.split()
        if PE.fmt(W, H) != "v" or len(ws) < 3:
            return _tinta(PE.text_rgba(frase, int(.36 * u), MANO, tin, 0.01))
        c = min(range(1, len(ws)), key=lambda q: abs(len(" ".join(ws[:q])) - len(" ".join(ws[q:]))))
        a_, b_ = [_tinta(PE.text_rgba(" ".join(l), int(.36 * u), MANO, tin, 0.01)) for l in (ws[:c], ws[c:])]
        gap = int(.05 * u)
        out = np.zeros((a_.shape[0] + gap + b_.shape[0], max(a_.shape[1], b_.shape[1]), 4), np.uint8)
        out[..., :3] = _bgr(tin)
        out[:a_.shape[0], :a_.shape[1], 3] = a_[..., 3]
        out[a_.shape[0] + gap:, :b_.shape[1], 3] = b_[..., 3]
        return out
    tm = _memo(("pt", frase, W, H, tin), letrero)
    tw, th = tm.shape[1], tm.shape[0]
    gro = .034 * u
    # lienzo a escala 1: el trazo baja, dobla y corre bajo la frase
    ex, ey = 0.0, 0.0                                          # esquina del trazo
    sub_y = 0.0
    caida = 1.25 * u
    esq = .16 * u
    a = np.linspace(0, math.pi / 2, 22)
    P = np.concatenate([np.stack([np.zeros(50) + np.sin(np.linspace(0, 5, 50)) * .006 * u, np.linspace(-caida, -esq, 50)], 1),
                        np.stack([esq - np.cos(a) * esq, -esq + np.sin(a) * esq], 1)[1:],
                        np.stack([np.linspace(esq, tw + esq * .8, 90), np.sin(np.linspace(0, 7, 90)) * .010 * u + np.linspace(0, -.012 * u, 90)], 1)[1:]])
    seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    tz = s.get("traza", .74)
    x = PE.clamp((i + 1) / float(dur * tz))
    e = .55 * x + .45 * PE.EASE["inout"](x)                    # la mano arranca de inmediato y frena al final
    L = seg[-1] * (.10 + .90 * e)
    m = int(np.searchsorted(seg, L))
    q = P[:max(2, m)]
    px, py = np.interp(L, seg, P[:, 0]), np.interp(L, seg, P[:, 1])
    q = np.concatenate([q, [[px, py]]])
    zf = min(1.0, (x1 - x0) * .9 / (tw + esq * 1.8))           # encuadre final: la frase completa
    af = PE.EASE["inout"](PE.clamp((i - dur * (tz - .10)) / float(dur * .24)))
    z = PE.lerp(s.get("zoom", 1.0), zf, af)
    fx, fy = tw / 2 + esq * .4, -(th + .05 * u) / 2
    cx, cy = PE.lerp(px + .10 * u, fx, af), PE.lerp(py - (.16 * u if px > esq else 0), fy, af)
    cy = cy if af > 0 else cy
    T = lambda p: (np.asarray(p, np.float32) - (cx, cy)) * z + (W / 2, H / 2)
    pap = _papel(W, H, s.get("fondo", "#9fb0b5"), 71)
    M = np.float32([[max(z, .75), 0, (-cx * z) % (2 * W)], [0, max(z, .75), (-cy * z) % (2 * H)]])
    f = cv2.warpAffine(pap, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ox, oy = T((esq * .7, -(th + .07 * u)))                     # la frase, ya escrita sobre el papel
    Mt = np.float32([[z, 0, ox], [0, z, oy]])
    lt = cv2.warpAffine(tm[..., 3], Mt, (W, H), flags=cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR)
    Q = T(q)
    lay = np.zeros((H, W), np.uint8)
    g0 = max(2, int(gro * z))
    r = _rng("pun", k)
    anc = 1 + .16 * np.interp(np.arange(len(Q)), np.linspace(0, len(P), 40), r.uniform(-1, 1, 40))       # el plumón aprieta y afloja
    for j in range(len(Q) - 1):
        if max(abs(Q[j][0] - W / 2), abs(Q[j + 1][0] - W / 2)) < W and max(abs(Q[j][1] - H / 2), abs(Q[j + 1][1] - H / 2)) < H:
            cv2.line(lay, tuple(int(v * 8) for v in Q[j]), tuple(int(v * 8) for v in Q[j + 1]), 255, max(2, int(g0 * anc[j])), cv2.LINE_AA, 3)
    tin_m = cv2.max(lay, lt)
    seco = _memo(("seco", W, H), lambda: (np.clip((_ruido(W, H, .02 * u + 8, 77, 2) - .16) / .1, 0, 1) * 60 + 195).astype(np.uint8))
    f = _color(f, cv2.multiply(tin_m, seco, scale=1 / 255.0), tin)
    tx, ty = T((px, py))                                        # sombra desenfocada de la mano y el plumón, junto a la punta
    som = np.zeros((H // 8, W // 8), np.float32)
    cv2.fillPoly(som, [np.int32([[tx / 8, ty / 8], [(tx + .42 * u) / 8, (ty + .9 * u) / 8], [(tx + 1.0 * u) / 8, (ty + .9 * u) / 8]])], 1.0)
    som = cv2.GaussianBlur(som, (0, 0), .075 * u / 8) * (1 - PE.clamp((i - dur * tz) / 6.0))
    f = _color(f, (cv2.resize(som, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 105).astype(np.uint8), "#1c2529")
    if af < 1:                                                  # de cerca, la lente separa un poco el color en las orillas
        b, g_, rr = cv2.split(f)
        d = .0035 * (1 - af)
        esc = lambda c, zz: cv2.warpAffine(c, np.float32([[zz, 0, W / 2 * (1 - zz)], [0, zz, H / 2 * (1 - zz)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        f = cv2.merge([esc(b, 1 + d), g_, esc(rr, 1 - d)])
    return _sub(_grano(f, i, .10), s, W, H, i)


# ----------------------------------------------------------------------------- POST: estrobo de exposición
def ig_estrobo(frame, p, i, s, R):
    paso = p.get("paso", 2)
    fase = ((i - p.get("start", 0)) // paso) % 4
    if fase == 0:
        return frame
    if fase == 1:                                              # quemado: las luces se comen el cuadro
        g = cv2.GaussianBlur(cv2.resize(frame, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 6)
        return cv2.add(cv2.convertScaleAbs(frame, alpha=2.3, beta=30), cv2.resize(g, frame.shape[1::-1]))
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
        return cv2.convertScaleAbs(B, alpha=1 + q * 1.0, beta=q * 45)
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
    f = _color(f, bor, p.get("contorno", "#f6f2e8"))           # contorno de recorte
    return _mezcla(f, cv2.warpAffine(B, M, (W, H), borderMode=cv2.BORDER_REPLICATE), mm)


SHOTS = {"ig_simbolico": ig_simbolico, "ig_pelicula": ig_pelicula, "ig_rostro": ig_rostro, "ig_materia": ig_materia, "ig_grano": ig_grano,
         "ig_doble": ig_doble, "ig_aro": ig_aro, "ig_metamorfosis": ig_metamorfosis, "ig_pintura": ig_pintura, "ig_fichas": ig_fichas, "ig_punta": ig_punta}
GFX = {}
TRANS = {"ig_astillas": ig_astillas, "ig_remolino": ig_remolino, "ig_motas": ig_motas, "ig_adelantado": ig_adelantado}
POST = {"ig_estrobo": ig_estrobo}
