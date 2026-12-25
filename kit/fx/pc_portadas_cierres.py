"""pc_portadas_cierres: portadas, carteles y cierres (skill general `portadas-y-cierres`).

14 escenas y 2 gráficos para abrir, presentar o cerrar una pieza con el nivel de un título de serie. Parten de una toma filmada:
el papel, la trama y la luz se hacen por código con tu texto y tu video (ningún logotipo ni producto ajeno). Tamaños en fracción
del lado corto; 16:9, 9:16 y 1:1, con composición propia en vertical. En todas: `fuente` ("bodoni", "serif", "cursiva", "sans"… o
la ruta de un .ttf), `fuente_texto` para lo chico, `*palabra*` pone esa palabra en cursiva y `|` corta el renglón.
Una fuente de video es "src/x.mp4" o ["src/x.mp4", segundo]; `foco` [x, y] dice qué parte de la toma queda en el encuadre.

GFX   pc_titulo     título de serie: las letras aparecen en desorden, un filo de luz cruza `corta` y las dos mitades se corren
      pc_frase      frase chica en el hueco de la toma, palabra por palabra (`tiempos` o `cada`)
SHOTS pc_apertura   con `src`: la toma nace impresa en puntos y los puntos se afinan hasta ser película; `lineas` encima si hay título
      pc_muro       decenas de pantallas en una pared curva; las que quedan detrás de la frase se apagan
      pc_triptico   la toma se aleja y resulta ser la del centro de tres; un rótulo por panel
      pc_matchcut   dos tomas a sangre con la cabeza en el mismo sitio y corte seco ("estilo": "album" lo pone en una foto con esquineros)
      pc_hoja       una página de diario barre la escena; la foto está viva y la cámara la recorre con luz de ventana
      pc_cartel     `tiras`: el cartel llega en tiras que caen y embonan. Sin `tiras`: lámina donde las fotos caen una por una
      pc_cierre     marca chica en negro, una línea y silencio; `src` deja la toma casi apagada detrás; `quema` es opcional
      pc_revelado   caja o libro que gira desde negro total: primero el canto, luego la luz recorre la cara
      pc_objeto3d   objeto en 3D con grosor y brillo que cruza (`cara` = tu toma); con `fuente` el título va mediano y sobrio
      pc_diagonal   la toma a un lado de una diagonal y el dato al otro; cada variante entra barriendo el corte
      pc_tarjeta    tarjeta impresa sobre una toma fuera de foco; solo cambia la palabra, y cambia con un corte
      pc_zigzag     2 a 5 pasos que alternan arriba y abajo, unidos por un hilo que se traza
      pc_partida    media pantalla cambia de toma a golpes y en la otra se junta la frase
      pc_emblemas   íconos de línea que se trazan con luz y se borran por la cola (navaja, tijera, peine y formas simples)
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
CURS = os.path.join(FD, "InstrumentSerif-Italic.ttf")
SERIF = os.path.join(FD, "InstrumentSerif-Regular.ttf")
LECT = os.path.join(FD, "PTSerif-Regular.ttf")
_c, _peso = {}, [0]


# ----------------------------------------------------------------------------- base
def _nb(v):
    return v.nbytes if isinstance(v, np.ndarray) else (sum(_nb(x) for x in v) if isinstance(v, (list, tuple)) else 64)


def _memo(key, fn, tope=260 * 2 ** 20):
    """Caché con tope de memoria (se va lo más viejo)."""
    if key in _c:
        return _c[key]
    v = fn()
    _c[key] = v
    _peso[0] += _nb(v)
    while _peso[0] > tope and len(_c) > 1:
        _peso[0] -= _nb(_c.pop(next(iter(_c))))
    return v


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _bgr(c):
    return PE.hex2bgr(c) if isinstance(c, str) else tuple(int(x) for x in c)


def _mz(a, b, t):
    a, b = _bgr(a), _bgr(b)
    return tuple(int(round(x * (1 - t) + y * t)) for x, y in zip(a, b))


def _hx(c):
    c = _bgr(c)
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in (c[2], c[1], c[0]))


def _luma(c):
    c = _bgr(c)
    return (.114 * c[0] + .587 * c[1] + .299 * c[2]) / 255.0


def _sobre(c):
    return "#17130f" if _luma(c) > .50 else "#ffffff"


def _seg(W, H):
    x0, y0, x1, y1 = PE.area_segura(W, H)
    return x0 * W, y0 * H, x1 * W, y1 * H


def _lleno(W, H, col):
    f = np.empty((H, W, 3), np.uint8)
    f[:] = _bgr(col)
    return f


def _sale(t, s=1.5):
    """Entrada con un pasón corto que se asienta."""
    t = PE.clamp(t) - 1
    return 1 + t * t * ((s + 1) * t + s)


def _e(i, t0, n, c="out"):
    return PE.EASE[c](PE.clamp((i - t0 + 1) / float(max(1e-3, n))))


def _papel(W, H, col, seed=1, fuerza=10, luz=.10):
    """Papel de verdad: grano de 1–2 px, fibras cortas casi invisibles y una caída de luz; nunca manchas."""
    W, H = int(W), int(H)

    def hace():
        r = _rng("pap", seed)
        k = fuerza / 10.0
        n = r.rand(H, W).astype(np.float32) - .5
        n2 = cv2.GaussianBlur(r.rand(H, W).astype(np.float32) - .5, (0, 0), 1.1) * 3.2
        fib = np.full((H, W), 128, np.uint8)
        u = min(W, H)
        for _ in range(int(W * H / 5200)):
            x, y, a, l = r.rand() * W, r.rand() * H, r.rand() * math.pi, r.uniform(.004, .014) * max(u, 700)
            c = 128 + int(r.choice([-1, 1]) * r.uniform(8, 26))
            p = np.array([[x, y], [x + math.cos(a) * l * .5, y + math.sin(a) * l * .5], [x + math.cos(a + .5) * l, y + math.sin(a + .5) * l]])
            cv2.polylines(fib, [np.int32(p * 8)], False, c, 1, cv2.LINE_AA, 3)
        fb = (cv2.GaussianBlur(fib, (3, 3), 0).astype(np.float32) - 128) / 128.0
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot(xx * 8 / W - .36, yy * 8 / H - .26)
        g = cv2.resize(1 + luz * (.35 - np.clip(d, 0, 1.1) ** 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
        base = np.array(_bgr(col), np.float32) * g[..., None]
        esc = 1.0 if _luma(col) > .25 else .55
        return np.clip(base + ((n * 6.0 + n2 * 4.0 + fb * 34) * k * esc)[..., None], 0, 255).astype(np.uint8)
    return _memo(("pap", W, H, _bgr(col), seed, fuerza, luz), hace).copy()


def _fondo_luz(W, H, col, tono, cx=.5, cy=.45, fza=.5, radio=.7, seed=2):
    """Fondo liso con un charco de luz de otro tono y grano fino (sin bandas)."""
    def hace():
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot(xx * 8 - cx * W, yy * 8 - cy * H) / (radio * max(W, H))
        m = cv2.resize(np.clip(1 - d, 0, 1) ** 1.8 * fza, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        f = np.array(_bgr(col), np.float32) * (1 - m) + np.array(_bgr(tono), np.float32) * m
        return np.clip(f + ((_rng("fl", seed).rand(H, W).astype(np.float32) - .5) * 5)[..., None], 0, 255).astype(np.uint8)
    return _memo(("flz", W, H, _bgr(col), _bgr(tono), cx, cy, fza, radio), hace).copy()


def _grano(f, i, fza=9):
    """Grano de película vivo (cambia cada cuadro); barato: una loseta desplazada."""
    H, W = f.shape[:2]
    t = _memo(("gr", W, H, fza), lambda: np.clip(cv2.GaussianBlur(_rng("gr").normal(0, 1, (H + 64, W + 64)).astype(np.float32), (0, 0), .7) * fza * 1.4 + 128, 0, 255).astype(np.uint8))
    r = _rng("gro", i)
    y, x = r.randint(64), r.randint(64)
    g = cv2.merge([t[y:y + H, x:x + W]] * 3)
    return cv2.addWeighted(f, 1.0, g, 1.0, -128)


def _vin(f, borde=.78, cx=.5, cy=.5):
    """Viñeta suave."""
    H, W = f.shape[:2]

    def hace():
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot(xx * 8 / W - cx, yy * 8 / H - cy) / .72
        m = cv2.resize(1 + (borde - 1) * np.clip(d, 0, 1.15) ** 2.2, (W, H), interpolation=cv2.INTER_CUBIC)
        return cv2.merge([np.clip(m * 255, 0, 255).astype(np.uint8)] * 3)
    return cv2.multiply(f, _memo(("vin", W, H, borde, cx, cy), hace), scale=1 / 255.0)


def _cap(w, px):
    f = PE.font(w, int(px))
    b = f.getbbox("H")
    return b[3] - b[1], f.getmetrics()[0]


def _anc(t, px, w="Black", tr=-.03):
    f = PE.font(w, max(7, int(round(px))))
    return sum(f.getlength(ch) for ch in t) + tr * px * max(0, len(t) - 1)


def _parte(t, px, w, maxw, tr=-.03):
    out, cur = [], ""
    for p in str(t).split():
        n = (cur + " " + p).strip()
        if cur and _anc(n, px, w, tr) > maxw:
            out.append(cur); cur = p
        else:
            cur = n
    return out + [cur] if cur else out


def _pareja(t, px, w, maxw, tr=-.01):
    """Parte en renglones de largo parecido: evita que quede una palabra sola abajo."""
    ls = _parte(t, px, w, maxw, tr)
    if len(ls) < 2:
        return ls
    lo, hi = max(_anc(p, px, w, tr) for p in str(t).split()), maxw
    for _ in range(12):
        m = (lo + hi) / 2
        if len(_parte(t, px, w, m, tr)) <= len(ls):
            hi = m
        else:
            lo = m
    return _parte(t, px, w, hi + .5, tr)


def _cabe(t, w, maxw, maxh, tr=-.03, lh=1.0, tope=1e9, lineas=4):
    """Mejor partición en renglones: la que deja la letra más grande dentro de maxw×maxh. Devuelve (px, renglones)."""
    ws = str(t).split() or [""]
    mejor = (0, [str(t)], 0)
    for n in range(1, min(lineas, len(ws)) + 1):
        lo, hi = max(_anc(x, 100, w, tr) for x in ws), _anc(t, 100, w, tr)
        for q in range(14):                                   # ancho mínimo que da n renglones
            m = (lo + hi) / 2
            if len(_parte(t, 100, w, m, tr)) <= n:
                hi = m
            else:
                lo = m
        ls = _parte(t, 100, w, hi + .5, tr)
        px = min(tope, 100.0 * maxw / max(1.0, max(_anc(l, 100, w, tr) for l in ls)), maxh / (lh * len(ls)))
        solo = len(ls) > 1 and any(len(l) <= 3 for l in ls)   # un «de» o un «el» solo en su renglón se ve mal
        if px * (.72 if solo else 1) > mejor[2] * 1.12:
            mejor = (px, ls, px * (.72 if solo else 1))
    return mejor[:2]


def _tx(im, t, x, y, px, w="Black", col="#ffffff", tr=-.03, maxw=None, an="l", a=1.0, esc=1.0, base=False, glow=0.0, ex=1.0):
    """Escribe t. y = centro óptico de las mayúsculas (o línea base si base=True); ex estira a lo ancho. Devuelve el ancho."""
    px = max(7, int(round(px)))
    if not t or a <= 0:
        return 0
    rg = PE.text_rgba(str(t), px, w, _hx(col), tr, 0.0, glow)
    pad = int(glow * px * 3) + 4
    cap, asc = _cap(w, px)
    k = (min(1.0, maxw / float(max(1, rg.shape[1] - 2 * pad))) if maxw else 1.0) * esc
    if abs(k - 1) > 1e-3 or abs(ex - 1) > 1e-3:
        rg = cv2.resize(rg, (max(1, int(rg.shape[1] * k * ex)), max(1, int(rg.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 and ex <= 1 else cv2.INTER_LINEAR)
    an_ = rg.shape[1] - 2 * pad * k * ex
    xb = {"l": x, "c": x - an_ / 2, "r": x - an_}[an] - pad * k * ex
    yb = y - (pad + asc) * k if base else y - (pad + asc - cap / 2.0) * k
    PE.blit(im, rg, xb + rg.shape[1] / 2.0, yb + rg.shape[0] / 2.0, a)
    return an_


def _mrr(w, h, r):
    """Máscara float de rectángulo redondeado con borde suave."""
    w, h = int(max(1, w)), int(max(1, h)); r = int(max(0, min(r, w / 2, h / 2)))

    def hace():
        m = np.ones((h, w), np.float32)
        if r > 0:
            g = np.arange(r, dtype=np.float32) + .5
            q = np.clip(r - np.hypot(r - g[None, :], r - g[:, None]) + .5, 0, 1)
            m[:r, :r] = q; m[:r, w - r:] = q[:, ::-1]; m[h - r:, :r] = q[::-1]; m[h - r:, w - r:] = q[::-1, ::-1]
        return m
    return _memo(("mrr", w, h, r), hace)


def _mezcla(roi, src, m8):
    """roi ← src con máscara uint8 (h, w); src es imagen o color. Todo en enteros: mucho más rápido que en flotante."""
    m3 = cv2.merge([m8, m8, m8])
    if isinstance(src, np.ndarray):
        enc = cv2.multiply(src if src.dtype == np.uint8 else np.clip(src, 0, 255).astype(np.uint8), m3, scale=1 / 255.0)
    else:
        enc = cv2.merge([cv2.convertScaleAbs(m8, alpha=c / 255.0) for c in src])
    roi[:] = cv2.add(cv2.multiply(roi, 255 - m3, scale=1 / 255.0), enc)


def _pon(im, x, y, m, col, a=1.0):
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    mm = m[y0 - y:y1 - y, x0 - x:x1 - x]
    mm = cv2.convertScaleAbs(mm[..., 0] if mm.ndim == 3 else mm, alpha=255.0 * a)
    _mezcla(im[y0:y1, x0:x1], col[y0 - y:y1 - y, x0 - x:x1 - x] if isinstance(col, np.ndarray) and col.ndim == 3 else _bgr(col), mm)


def _caja(im, x0, y0, x1, y1, r, col, a=1.0):
    if x1 - x0 >= 1 and y1 - y0 >= 1:
        _pon(im, x0, y0, _mrr(round(x1 - x0), round(y1 - y0), r), col, a)


def _marco(im, x0, y0, x1, y1, g, col, a=1.0, r=0):
    """Filete rectangular de grosor g."""
    w, h, g = int(round(x1 - x0)), int(round(y1 - y0)), max(1, int(round(g)))
    if w <= 2 * g or h <= 2 * g:
        return
    m = _mrr(w, h, r).copy(); m[g:h - g, g:w - g] -= _mrr(w - 2 * g, h - 2 * g, max(0, r - g))
    _pon(im, x0, y0, np.clip(m, 0, 1), col, a)


def _sombra_q(f, q, sig, a=.4, dx=0.0, dy=0.0):
    """Sombra suave de un polígono (px)."""
    H, W = f.shape[:2]
    s = max(2, min(8, int(sig / 2)))
    q = np.asarray(q, np.float32) + (dx, dy)
    p = sig * 3
    x0, y0 = np.floor(q.min(0) - p).astype(int); x1, y1 = np.ceil(q.max(0) + p).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 4 or y1 - y0 < 4 or a <= 0:
        return
    m = np.zeros(((y1 - y0) // s + 1, (x1 - x0) // s + 1), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round((q - (x0, y0)) / s * 8))], 255, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(m, (0, 0), max(.8, sig / s))
    m = cv2.convertScaleAbs(cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR), alpha=a)
    roi = f[y0:y1, x0:x1]
    roi[:] = cv2.multiply(roi, 255 - cv2.merge([m] * 3), scale=1 / 255.0)


def _pega_q(f, tex, q, luz=1.0, a=1.0):
    """Textura BGR(A) deformada al cuadrilátero q (px), solo en su zona, con orilla suave."""
    H, W = f.shape[:2]
    q = np.asarray(q, np.float32)
    x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 3
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2 or a <= 0:
        return
    if tex.shape[2] == 3:
        tex = np.dstack([tex, np.full(tex.shape[:2], 255, np.uint8)])
        tex[0, :, 3] = tex[-1, :, 3] = 0; tex[:, 0, 3] = tex[:, -1, 3] = 0                    # orilla suave al deformar
    h, w = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q - (x0, y0)))
    g = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    _mezcla(f[y0:y1, x0:x1], cv2.convertScaleAbs(g[..., :3], alpha=luz) if abs(luz - 1) > 1e-3 else g[..., :3], cv2.convertScaleAbs(g[..., 3], alpha=a) if a < 1 else g[..., 3])


def _rect_q(cx, cy, w, h, giro=0.0, esc=1.0):
    a = math.radians(giro)
    p = np.array([[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]]) * esc
    return p @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + (cx, cy)


def _vel(R, src, t0, dur):
    so = R.source(src)
    if getattr(so, "is_img", True) or not getattr(so, "n", 0):
        return 1.0
    return float(np.clip((so.n / float(so.sfps) - t0 - .08) / max(.1, dur / float(R.fps)), .3, 1.0))


def _clip(R, src, t, w, h, z=1.0, px=0.0, py=0.0):
    """Cuadro de una fuente que cubre w×h, con acercamiento z y paneo en fracción (subpíxel, sin brincos)."""
    w, h = int(w), int(h)
    im = R.source(src).frame(t)
    k = max(w / float(im.shape[1]), h / float(im.shape[0])) * z
    if k < .6:
        q = max(k * 1.3, .05)
        im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); k /= q
    mx, my = max(0, im.shape[1] * k - w) / 2, max(0, im.shape[0] * k - h) / 2
    M = np.float32([[k, 0, w / 2.0 - im.shape[1] * k / 2 + float(np.clip(px * w, -mx, mx))], [0, k, h / 2.0 - im.shape[0] * k / 2 + float(np.clip(py * h, -my, my))]])
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC if k > 1.15 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _vid(R, s, src, i, w, h, t0=None, z=(1.0, 1.05)):
    """Clip que dura todo el plano (se ralentiza si es corto) con empuje suave."""
    t0 = s.get("in", 0) if t0 is None else t0
    return _clip(R, src, t0 + i / float(R.fps) * _vel(R, src, t0, s["dur"]), w, h, PE.lerp(z[0], z[1], i / float(max(1, s["dur"] - 1))))


def _impreso(im, g, papel="#fbf8f0"):
    """Foto impresa: orilla blanca con grano y un filete interior casi invisible."""
    h, w = im.shape[:2]
    p = _papel(w + 2 * g, h + 2 * g, papel, 23, 6, .05)
    p[g:g + h, g:g + w] = im
    _marco(p, g, g, g + w, g + h, 1, (60, 60, 60), .35)
    return p


# ----------------------------------------------------------------------------- letra
LETRAS = {"bodoni": "BodoniModa-var.ttf", "cursiva": "InstrumentSerif-Italic.ttf", "serif": "InstrumentSerif-Regular.ttf", "lectura": "PTSerif-Regular.ttf"}
LETRAS_KIT = {"sans": "Inter-Medium", "sans_regular": "Inter-Regular", "sans_negrita": "Inter-SemiBold"}


def _ft(v, d="sans"):
    """Nombre corto → fuente: "bodoni", "cursiva", "serif", "lectura", "sans", "sans_negrita". También acepta un peso del motor o la ruta de un .ttf."""
    v = v or d
    return os.path.join(FD, LETRAS[v]) if v in LETRAS else LETRAS_KIT.get(v, v)


def _px_cap(w, alto):
    """Tamaño de fuente para que la mayúscula mida `alto` píxeles."""
    return max(8, alto * 200.0 / max(1, _cap(w, 200)[0]))


def _pal(t, px, w, tr=0.0):
    """Máscara uint8 de una palabra o letra y dónde queda su línea base: (máscara, margen, y de la base)."""
    m = PE.text_rgba(str(t), int(round(px)), w, "#ffffff", tr)[..., 3]
    return m, 4, 4 + _cap(w, int(round(px)))[1]


def _pon8(im, x, y, m8, col, a=1.0):
    """Pega un color (o imagen del tamaño de la máscara) con máscara uint8."""
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = m8[y0 - y:y1 - y, x0 - x:x1 - x]
    _mezcla(im[y0:y1, x0:x1], col[y0 - y:y1 - y, x0 - x:x1 - x] if isinstance(col, np.ndarray) and col.ndim == 3 else _bgr(col), cv2.convertScaleAbs(m, alpha=a) if a < 1 else m)


def _apaga8(im, x, y, m8, a=1.0):
    """Oscurece donde la máscara es clara (sombra o velo)."""
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m8.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a <= 0 or x1 <= x0 or y1 <= y0:
        return
    m = 255 - cv2.convertScaleAbs(m8[y0 - y:y1 - y, x0 - x:x1 - x], alpha=a)
    im[y0:y1, x0:x1] = cv2.multiply(im[y0:y1, x0:x1], cv2.merge([m, m, m]), scale=1 / 255.0)


def _halo8(clave, m8, sig):
    """Copia muy difusa de una máscara, con margen: sirve de sombra para leer sobre la toma sin poner caja."""
    def hace():
        p = int(sig * 2.6)
        g = cv2.copyMakeBorder(m8, p, p, p, p, cv2.BORDER_CONSTANT, value=0)
        q = max(1, int(sig / 3))
        s = cv2.GaussianBlur(cv2.resize(g, (max(1, g.shape[1] // q), max(1, g.shape[0] // q)), interpolation=cv2.INTER_AREA), (0, 0), sig / q)
        s = cv2.convertScaleAbs(s, alpha=min(3.0, 255.0 / max(1, int(s.max()))))
        return [cv2.resize(s, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_LINEAR), np.array([p])]
    m, p = _memo(("h8",) + clave + (int(sig),), hace)
    return m, int(p[0])


def _maqueta(t, px, w, maxw, tr, wc=None, kc=1.0):
    """Acomoda una frase en renglones parejos. «|» fuerza renglón y *una o varias palabras* piden la fuente de énfasis.
    Devuelve [[(texto, x, fuente, px), …], …] y el ancho de cada renglón."""
    ren = []
    for r in str(t).split("|"):
        ps, enf = [], False
        for p in r.split():
            enf = enf or (p[:1] == "*" and len(p) > 1)
            cie = enf and p[1 if p[:1] == "*" else 0:].rstrip(".,;:!?…»)")[-1:] == "*"
            ps.append((p.replace("*", ""), wc if enf and wc else w, px * kc if enf and wc else px))
            enf = enf and not cie
        ren.append(ps)
    esp = PE.font(w, int(round(px))).getlength(" ") + tr * px
    an = lambda p: _anc(p[0], p[2], p[1], tr)
    out = []
    for ps in ren:
        tot = sum(an(p) for p in ps) + esp * max(0, len(ps) - 1)
        n = max(1, int(math.ceil(tot / max(1.0, maxw))))
        obj, l, x = tot / n, [], 0.0
        for j, p in enumerate(ps):                            # renglones parejos: se corta cerca de tot/n, nunca pasa de maxw
            a = an(p)
            if l and (x + a > maxw or (len(out) < 99 and n > 1 and x + a * .5 > obj * 1.06)):
                out.append(l); l, x = [], 0.0
            l.append((p[0], x, p[1], p[2])); x += a + esp
        out.append(l)
    return out, [l[-1][1] + _anc(l[-1][0], l[-1][3], l[-1][2], tr) if l else 0 for l in out]


def _frase(f, t, lf, W, H, x, y, alto, w, col, maxw, an="l", tr=-.012, wc=None, kc=1.24, tiempos=None, cada=3, entra=3, sombra=.55, a=1.0, lh=1.62):
    """Frase chica en el hueco de la toma, palabra por palabra. (x, y) = ancla y centro del bloque en px; alto = altura de la mayúscula en px."""
    px = _px_cap(w, alto)
    ls, anc = _maqueta(t, px, w, maxw, tr, wc, kc)
    n = 0
    y0 = y - (len(ls) - 1) * alto * lh / 2.0 + alto / 2.0     # línea base del primer renglón
    for r, l in enumerate(ls):
        xb = x - {"l": 0, "c": anc[r] / 2.0, "r": anc[r]}[an]
        yb = y0 + r * alto * lh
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
    return len(ls) * alto * lh, max(anc) if anc else 0


# ----------------------------------------------------------------------------- título que se corta
def _corta(m, e, ang, abre, hueco):
    """Parte una máscara uint8 por una línea inclinada y corre las dos mitades en sentido contrario. e 0..1."""
    h, w = m.shape
    ca, sa = math.cos(ang), math.sin(ang)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = (yy - h / 2.0) * ca - (xx - w / 2.0) * sa             # distancia con signo a la línea
    g = hueco * min(1.0, e * 3) / 2.0
    arr = (m * np.clip(-d - g + .5, 0, 1)).astype(np.uint8)
    aba = (m * np.clip(d - g + .5, 0, 1)).astype(np.uint8)
    mv = lambda z, k: cv2.warpAffine(z, np.float32([[1, 0, k * abre * e * ca], [0, 1, k * abre * e * sa]]), (w, h), flags=cv2.INTER_LINEAR)
    return mv(arr, 1), mv(aba, -1)


def _filo(f, p0, p1, q, col, u):
    """Destello que corre por una línea (q 0..1): la navaja pasa y deja luz."""
    H, W = f.shape[:2]
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32)
    mg = .10 * u
    x0, y0 = np.floor(np.minimum(p0, p1) - mg).astype(int); x1, y1 = np.ceil(np.maximum(p0, p1) + mg).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return
    lay = np.zeros((y1 - y0, x1 - x0), np.uint8)
    pt = lambda z: tuple(np.int32((p0 + (p1 - p0) * z - (x0, y0)) * 16))
    for k in range(14):                                       # cabeza brillante y cola que se apaga
        a, b = q - .46 * (k + 1) / 14.0, q - .46 * k / 14.0
        if b > 0 and a < 1:
            cv2.line(lay, pt(max(0, a)), pt(min(1, b)), int(255 * (1 - k / 14.0) ** 1.7), max(1, int(round(.0022 * u))), cv2.LINE_AA, 4)
    sm = cv2.resize(lay, (max(1, lay.shape[1] // 4), max(1, lay.shape[0] // 4)), interpolation=cv2.INTER_AREA)
    hal = cv2.resize(cv2.add(cv2.GaussianBlur(sm, (0, 0), max(1, .010 * u / 4)), cv2.GaussianBlur(sm, (0, 0), max(1, .032 * u / 4))), (lay.shape[1], lay.shape[0]), interpolation=cv2.INTER_LINEAR)
    g = cv2.add(lay, cv2.convertScaleAbs(hal, alpha=1.7))
    f[y0:y1, x0:x1] = cv2.add(f[y0:y1, x0:x1], cv2.merge([cv2.convertScaleAbs(g, alpha=c / 255.0) for c in _bgr(col)]))


def _titulo(f, g, lf, W, H, cx=None, cy=None, quieto=False):
    """Letrero de serie: las letras aparecen en desorden, una navaja de luz cruza la palabra y las dos mitades se corren.
    quieto=True lo pone ya cortado (para el cartel y el cierre). Devuelve (y de abajo del bloque, altura de mayúscula)."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _seg(W, H)
    w, tr = _ft(g.get("fuente"), "bodoni"), g.get("tr", .10)
    al = g.get("alto", .082 if not v else .096) * u
    t = str(g.get("texto", "TU SERIE"))
    mxw = g.get("ancho", .80 if not v else .84) * W
    med = lambda l, a_: _anc(l, _px_cap(w, a_), w, tr)
    ls = t.split("|")
    if len(ls) == 1 and v and med(t, al) > mxw:
        ls = t.split()
    k = min(1.0, mxw / max(1.0, max(med(l, al) for l in ls)))
    al *= k
    px = _px_cap(w, al)
    lh = al * g.get("interlinea", 1.40)
    cx = g.get("x", .5) * W if cx is None else cx
    cy = g.get("y", .5) * H if cy is None else cy
    an = g.get("an", "c")
    ini, cc, sale = g.get("inicio", 0), g.get("corta_en", 24), g.get("sale", 0)
    a0 = PE.clamp((g.get("dur", 10 ** 6) - lf) / float(sale)) if sale else 1.0
    if quieto:
        lf = 10 ** 5
    col = g.get("color", "#efe6d4")
    todo = "".join(ls)
    orden = np.argsort(_rng("tit", t).rand(len(todo)))
    pos = {int(o): q for q, o in enumerate(orden)}
    dur_l = g.get("letras", 14)
    j = 0
    for r, l in enumerate(ls):
        aw = med(l, al)
        x = cx - {"l": 0, "c": aw / 2.0, "r": aw}[an]
        yb = cy + (r - (len(ls) - 1) / 2.0) * lh + al / 2.0
        for p in l.split(" "):
            pw = _anc(p, px, w, tr)
            mg = int(.35 * al) + 6
            can = np.zeros((int(al * 1.9) + 2 * mg, int(pw) + 2 * mg), np.uint8)
            bx, xx = mg + al * 1.45, float(mg)                # línea base dentro del lienzo de la palabra
            for ch in p:
                q = PE.clamp((lf - ini - pos[j] * dur_l / float(max(1, len(todo))) + 1) / 7.0)
                if q > 0:
                    m, pad, base = _pal(ch, px, w, 0.0)
                    xi, yi = int(round(xx - pad)), int(round(bx - base))
                    a_, b_ = max(0, yi), min(can.shape[0], yi + m.shape[0])
                    c_, d_ = max(0, xi), min(can.shape[1], xi + m.shape[1])
                    z = m[a_ - yi:b_ - yi, c_ - xi:d_ - xi]
                    can[a_:b_, c_:d_] = cv2.max(can[a_:b_, c_:d_], cv2.convertScaleAbs(z, alpha=q) if q < 1 else z)
                xx += PE.font(w, int(round(px))).getlength(ch) + tr * px
                j += 1
            j += 0
            ox, oy = x - mg, yb - bx
            if g.get("sombra", .45) > 0:
                h8, m2 = _halo8(("ti", p, int(px), w, tr, bool(lf > ini + dur_l + 8), 0 if lf > ini + dur_l + 8 else int(lf)), can, al * .5)
                _apaga8(f, ox - m2, oy - m2, h8, g.get("sombra", .45) * a0)
            if g.get("corta") and p.strip(".,").upper() == str(g["corta"]).upper() and lf >= cc:
                e = PE.EASE["out_expo"](PE.clamp((lf - cc - 2) / float(g.get("abre_en", 12))))
                ang = math.radians(g.get("angulo", -3.5))
                hh = can.shape[0]
                pedir = lambda: list(_corta(np.roll(can, int(hh / 2 - (bx - al / 2)), 0), e, ang, g.get("abre", .009) * u, max(1.2, .0022 * u)))
                up, lo = _memo(("cor", p, int(px), w, tr, ang, g.get("abre", .009)), pedir) if e >= 1 else pedir()
                oy2 = oy - int(hh / 2 - (bx - al / 2))
                _pon8(f, ox, oy2, up, col, a0)
                _pon8(f, ox, oy2, lo, _mz(col, (0, 0, 0), .13), a0)
                q = (lf - cc + 1) / float(g.get("filo", 6))
                if q <= 1.46 and not quieto:
                    c0 = np.array([ox + can.shape[1] / 2.0, yb - al / 2.0])
                    d = np.array([math.cos(ang), math.sin(ang)]) * (pw * .5 + .16 * u)
                    _filo(f, c0 - d, c0 + d, q, g.get("color_filo", "#fff1d6"), u)
            else:
                _pon8(f, ox, oy, can, col, a0)
            x += pw + PE.font(w, int(round(px))).getlength(" ") + tr * px
    return cy + (len(ls) - 1) / 2.0 * lh + al / 2.0, al


def pc_titulo(f, g, lf, W, H, seed, R):
    """Título de serie sobre la toma: letra con aire, corte de navaja y una línea chica debajo."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _seg(W, H)
    ve = g.get("velo", .26)
    if ve > 0:
        def velo():
            yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
            d = np.hypot((xx * 8 / W - g.get("x", .5)) / (.62 if not v else .95), (yy * 8 / H - g.get("y", .5)) / (.52 if not v else .34))
            return (cv2.resize(np.clip(1.15 - d, 0, 1), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8)
        _apaga8(f, 0, 0, _memo(("vti", W, H, g.get("x", .5), g.get("y", .5)), velo), ve * PE.clamp((lf + 1) / 12.0))
    yb, al = _titulo(f, g, lf, W, H)
    if g.get("sub"):
        sa = g.get("sub_alto", .0315 if not v else .0400) * u
        n = len(str(g["sub"]).split())
        t0 = g.get("sub_en", g.get("corta_en", 24) + 9)
        _frase(f, g["sub"], lf - t0, W, H, g.get("x", .5) * W, yb + al * g.get("sub_sep", .80) + sa / 2, sa, _ft(g.get("sub_fuente"), "sans"), g.get("sub_color", g.get("color", "#efe6d4")),
               (x1 - x0), g.get("an", "c"), g.get("sub_tr", .02), cada=max(1, int(9.0 / max(1, n))), entra=6, sombra=.4, a=.92)


def pc_frase(f, g, lf, W, H, seed, R):
    """Frase corta en el hueco de la toma: letra chica, palabra por palabra. *palabra* la pasa a cursiva."""
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _seg(W, H)
    al = g.get("alto", .034 if not v else .043) * u
    sale = g.get("sale", 0)
    a = PE.clamp((g.get("dur", 10 ** 6) - lf) / float(sale)) if sale else 1.0
    _frase(f, g.get("texto", ""), lf, W, H, g.get("x", .07 if not v else .5) * W, g.get("y", .5 if not v else .68) * H, al, _ft(g.get("fuente"), "sans"), g.get("color", "#f3ecdf"),
           g.get("ancho", .40 if not v else .82) * W, g.get("an", "l" if not v else "c"), g.get("tr", -.012), _ft(g.get("fuente_clave"), "cursiva"), g.get("escala_clave", 1.24),
           g.get("tiempos"), g.get("cada", 3), g.get("entra", 3), g.get("sombra", .55), a, g.get("interlinea", 1.62))


# ----------------------------------------------------------------------------- objetos en 3D (con grosor)
def _rot(rx, ry, rz):
    a, b, c = [math.radians(v) for v in (rx, ry, rz)]
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def _caja3d(f, cx, cy, w, h, g, giro, caras, foc, luz=1.0, brillo=None, r=0.0, a=1.0):
    """Caja w×h×g girada (rx, ry, rz) con caras texturadas: {"frente", "lado", "tapa"} BGR(A). x derecha, y abajo, z hacia el fondo.
    r>0: esquinas redondeadas (el canto se arma por capas). brillo: posición -0.3..1.3 de la banda de luz que cruza el frente.
    Devuelve el contorno del frente en px."""
    Rm = _rot(*giro)
    P = lambda p: (lambda q: np.stack([cx + q[:, 0] * foc / (foc + q[:, 2]), cy + q[:, 1] * foc / (foc + q[:, 2])], 1))(np.asarray(p, np.float64) @ Rm.T)
    n = lambda v: Rm @ np.array(v, np.float64)
    L = np.array([-.42, -.55, -.72])                          # luz: arriba, izquierda y al frente
    sh = lambda v: luz * (.42 + .68 * max(0.0, float(n(v) @ L)))
    x, y, z = w / 2.0, h / 2.0, g / 2.0
    fr = P([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z)])
    if r > 0:
        lado = caras["lado"]
        base = _bgr(lado) if isinstance(lado, (str, tuple)) else tuple(int(v) for v in cv2.mean(lado)[:3])
        tw, th = 480, max(8, int(480 * h / w))
        m = (_mrr(tw, th, r / w * tw) * 255).astype(np.uint8)
        cap = int(np.clip(abs(n((0, 0, 1))[0]) * g / 3.0, 5, 16))
        for q in range(cap, -1, -1):
            t = q / float(cap)
            zz = -z + g * t
            c0 = _mz(base, (0, 0, 0), .30 if .10 < t < .46 or .54 < t < .92 else .02)          # canto con media caña al centro
            tx = _memo(("capa", tw, th, int(r / w * tw), c0), lambda: np.dstack([_lleno(tw, th, c0), m]))
            _pega_q(f, tx, P([(-x, -y, zz), (x, -y, zz), (x, y, zz), (-x, y, zz)]), sh((1 if n((1, 0, 0))[2] < 0 else -1, 0, 0)) * .95 + .10 * luz, a)
    else:
        if n((1, 0, 0))[2] < 0:
            _pega_q(f, caras["lado"], P([(x, -y, -z), (x, -y, z), (x, y, z), (x, y, -z)]), sh((1, 0, 0)), a)
        else:
            _pega_q(f, caras["lado"][:, ::-1], P([(-x, -y, z), (-x, -y, -z), (-x, y, -z), (-x, y, z)]), sh((-1, 0, 0)), a)
        if n((0, 1, 0))[2] < 0:
            _pega_q(f, caras["tapa"], P([(-x, y, -z), (x, y, -z), (x, y, z), (-x, y, z)]), sh((0, 1, 0)), a)
        elif n((0, -1, 0))[2] < 0:
            _pega_q(f, caras["tapa"], P([(-x, -y, z), (x, -y, z), (x, -y, -z), (-x, -y, -z)]), sh((0, -1, 0)), a)
    _pega_q(f, caras["frente"], fr, sh((0, 0, -1)) * 1.02, a)
    if brillo is not None:                                    # banda de luz que cruza la cara
        th = max(8, int(320 * h / w))
        xx = np.arange(320, dtype=np.float32)[None, :] / 320 + (np.arange(th, dtype=np.float32)[:, None] / th - .5) * .30
        b = np.exp(-((xx - brillo) / .085) ** 2) * .50 + np.exp(-((xx - brillo - .20) / .022) ** 2) * .28
        b = b * (_mrr(320, th, r / w * 320) if r > 0 else 1)
        _pega_q(f, np.dstack([np.full((th, 320, 3), 255, np.uint8), (b * 255).astype(np.uint8)]), fr, 1.0, a * min(1.0, luz))
    return fr


FORMAS = {
    "estrella": lambda: [[.5 + (.48 if q % 2 == 0 else .2) * math.sin(q * math.pi / 5), .5 - (.48 if q % 2 == 0 else .2) * math.cos(q * math.pi / 5)] for q in range(10)],
    "hexagono": lambda: [[.5 + .46 * math.cos(q * math.pi / 3 + math.pi / 6), .5 + .46 * math.sin(q * math.pi / 3 + math.pi / 6)] for q in range(6)],
    "rayo": lambda: [[.6, .02], [.18, .56], [.46, .56], [.36, .98], [.84, .4], [.56, .4]],
    "gota": lambda: _gota(),
    "rombo": lambda: [[.5, .03], [.93, .5], [.5, .97], [.07, .5]],
    "circulo": lambda: [[.5 + .46 * math.cos(a), .5 + .46 * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)],
    "escudo": lambda: [[.12, .12], [.5, .04], [.88, .12], [.88, .52], [.80, .70], [.66, .85], [.5, .96], [.34, .85], [.20, .70], [.12, .52]],
    "montana": lambda: [[.02, .86], [.34, .22], [.50, .52], [.62, .34], [.98, .86]],
    "destello": lambda: [[.5 + (.49 if q % 2 == 0 else .13) * math.sin(q * math.pi / 4), .5 - (.49 if q % 2 == 0 else .13) * math.cos(q * math.pi / 4)] for q in range(8)],
}


def _gota():
    a = np.linspace(-.72 * math.pi, .72 * math.pi, 40)
    return [[.5, .03]] + [[.5 + .33 * math.sin(v), .63 + .33 * math.cos(v)] for v in a[::-1]]


def _forma(nombre, lado):
    pts = np.array(FORMAS.get(nombre, FORMAS["hexagono"])(), np.float32) * lado
    m = np.zeros((lado, lado), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(pts * 16))], 255, cv2.LINE_AA, 4)
    return m, pts


def _destello(f, cx, cy, l, col, a=1.0, giro=0.0):
    """Destello de cuatro puntas."""
    q = np.array(FORMAS["destello"]()) * 2 - 1
    c, s = math.cos(giro), math.sin(giro)
    q = q @ np.array([[c, s], [-s, c]]) * l + (cx, cy)
    if a >= 1:
        cv2.fillPoly(f, [np.int32(np.round(q * 16))], _bgr(col), cv2.LINE_AA, 4)
    elif a > 0:
        g = f.copy(); cv2.fillPoly(g, [np.int32(np.round(q * 16))], _bgr(col), cv2.LINE_AA, 4)
        cv2.addWeighted(g, a, f, 1 - a, 0, f)


def _quemado(f, k, col="#ffe9c2", seed=0):
    """k 0..1: el cuadro se quema como película: entra por las orillas en naranja, sube a crema y se come todo."""
    if k <= 0:
        return f
    H, W = f.shape[:2]

    def ruido():
        r = _rng("qm", seed)
        n = sum(cv2.resize(r.rand(a, b).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC) * p for a, b, p in ((4, 5, .6), (8, 11, .28), (17, 23, .12)))
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.hypot((xx * 4 / W - .5) * 1.25, (yy * 4 / H - .5) * 1.25)
        return n * .75 + d * .85
    n = _memo(("qmr", W, H, seed), ruido)
    k2 = k * 1.60
    m = np.clip((n - 1.12 + k2) * 2.0, 0, 1)                  # crema
    o = np.clip((n - .92 + k2) * 1.8, 0, 1)                   # orilla naranja que va por delante
    m, o = [cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] for x in (m, o)]
    g = cv2.convertScaleAbs(f, alpha=1 + 1.1 * k, beta=26 * k).astype(np.float32)
    nar = np.array((40, 120, 255), np.float32)
    g = 255 - (255 - g) * (1 - o * .82 * nar / 255.0)
    return np.clip(g * (1 - m) + np.array(_bgr(col), np.float32) * m, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------- objeto 3D de serie
def _cara_casete(w, h, etiqueta, sub, col, tinta, paleta, fase=0):
    """Frente de un casete genérico: plástico con bisel, tornillos, etiqueta de papel con franjas, ventana y carretes que giran."""
    col = _bgr(col)
    r = _rng("cs", 1)
    t = np.linspace(1.10, .88, h, dtype=np.float32)[:, None, None]
    im = np.clip(np.array(col, np.float32) * t + ((r.rand(h, w).astype(np.float32) - .5) * 7)[..., None], 0, 255).astype(np.uint8)
    rr = int(h * .055)
    _marco(im, 0, 0, w, h, h * .010, _mz(col, (255, 255, 255), .45), .8, rr)
    _marco(im, h * .012, h * .012, w - h * .012, h - h * .012, h * .008, _mz(col, (0, 0, 0), .35), .55, int(rr * .8))
    for x, y in ((.032, .055), (.968, .055), (.032, .945), (.968, .945)):
        c = (int(w * x), int(h * y)); q = int(h * .019)
        cv2.circle(im, c, q, _mz(col, (0, 0, 0), .45), -1, cv2.LINE_AA)
        cv2.circle(im, c, int(q * .74), (176, 176, 180), -1, cv2.LINE_AA)
        for d in ((1, .35), (-.35, 1)):
            cv2.line(im, (int(c[0] - d[0] * q * .55), int(c[1] - d[1] * q * .55)), (int(c[0] + d[0] * q * .55), int(c[1] + d[1] * q * .55)), (74, 74, 78), max(1, q // 5), cv2.LINE_AA)
    # etiqueta de papel
    lx0, ly0, lx1, ly1 = w * .065, h * .075, w * .935, h * .735
    _caja(im, lx0 - 3, ly0 - 1, lx1 + 3, ly1 + 5, h * .03, (0, 0, 0), .28)
    lab = _papel(int(lx1 - lx0), int(ly1 - ly0), "#f4ecda", 31, 7, .05)
    lh, lw = lab.shape[:2]
    fr = [p for p in paleta if _bgr(p) != col][:3] or paleta[:3]
    for q, p in enumerate(fr):                                # franjas de color al pie de la etiqueta
        cv2.rectangle(lab, (0, int(lh * (.70 + q * .10))), (lw, int(lh * (.70 + (q + 1) * .10)) - 1), _bgr(p), -1)
    lado = "A"
    _caja(lab, lw * .035, lh * .085, lw * .035 + lh * .20, lh * .285, lh * .03, tinta)
    _tx(lab, lado, lw * .035 + lh * .10, lh * .185, lh * .15, "Black", "#f4ecda", 0, None, "c")
    x = lw * .035 + lh * .27
    _tx(lab, etiqueta, x, lh * .185, lh * .185, "Black", tinta, -.035, lw * .955 - x)
    for q in (.335, .465):
        cv2.line(lab, (int(lw * .035), int(lh * q)), (int(lw * .965), int(lh * q)), (176, 170, 156), max(1, h // 330), cv2.LINE_AA)
    if sub:
        _tx(lab, sub, lw * .045, lh * .435, lh * .125, CURS, tinta, 0, lw * .8, base=True)
    _pon(im, lx0, ly0, _mrr(lw, lh, int(h * .025)), lab)
    # ventana con los carretes
    wx0, wy0, wx1, wy1 = w * .245, h * .428, w * .755, h * .678
    _caja(im, wx0 - w * .012, wy0 - w * .012, wx1 + w * .012, wy1 + w * .012, h * .135, _mz(col, (0, 0, 0), .30))
    _caja(im, wx0, wy0, wx1, wy1, h * .125, (28, 25, 26))
    cy = int((wy0 + wy1) / 2)
    vent = im[int(wy0):int(wy1), int(wx0):int(wx1)]
    capa = vent.copy()
    for q, (cx, rc) in enumerate(((.13, .62), (.87, .30))):   # cinta enrollada: un lado lleno y el otro casi vacío
        cv2.circle(capa, (int(vent.shape[1] * cx), vent.shape[0] // 2), int(h * (.13 + rc * .15)), (38, 48, 70), -1, cv2.LINE_AA)
    m = _mrr(vent.shape[1], vent.shape[0], int(h * .125))[..., None]
    vent[:] = (vent * (1 - m) + capa * m).astype(np.uint8)
    for cx in (wx0 + (wy1 - wy0) * .5, wx1 - (wy1 - wy0) * .5):
        c, q = (int(cx), cy), int(h * .098)
        cv2.circle(im, c, q, (236, 238, 240), -1, cv2.LINE_AA)
        cv2.circle(im, c, int(q * .74), (30, 27, 28), -1, cv2.LINE_AA)
        for z in range(6):
            a = math.radians(z * 60 + fase)
            p0, p1 = (int(cx + math.cos(a) * q * .78), int(cy + math.sin(a) * q * .78)), (int(cx + math.cos(a) * q * .44), int(cy + math.sin(a) * q * .44))
            cv2.line(im, p0, p1, (236, 238, 240), max(2, int(q * .20)), cv2.LINE_AA)
    _caja(im, wx0 + h * .05, wy0 + h * .018, wx1 - h * .05, wy0 + h * .034, h * .01, (255, 255, 255), .16)
    # pieza trapezoidal de abajo
    tp = np.array([[w * .20, h * .995], [w * .235, h * .80], [w * .765, h * .80], [w * .80, h * .995]])
    cv2.fillPoly(im, [np.int32(tp)], _mz(col, (0, 0, 0), .12), cv2.LINE_AA)
    cv2.polylines(im, [np.int32(tp)], False, _mz(col, (255, 255, 255), .28), max(1, h // 200), cv2.LINE_AA)
    for x, q in ((.31, .022), (.42, .015), (.58, .015), (.69, .022)):
        cv2.circle(im, (int(w * x), int(h * .905)), int(h * q), (24, 21, 22), -1, cv2.LINE_AA)
    return np.dstack([im, (_mrr(w, h, rr) * 255).astype(np.uint8)])


def _capa_borrosa(f, dibuja, sig, a=1.0, q=4):
    """Capa fuera de foco: se dibuja chica sobre negro y sobre blanco para sacar su transparencia, se desenfoca y se pega."""
    H, W = f.shape[:2]
    n, b = np.zeros((H // q, W // q, 3), np.uint8), np.full((H // q, W // q, 3), 255, np.uint8)
    dibuja(n, 1.0 / q); dibuja(b, 1.0 / q)
    al = 255 - cv2.max(cv2.max(*cv2.split(cv2.subtract(b, n))[:2]), cv2.split(cv2.subtract(b, n))[2])
    if sig > 0:
        n, al = cv2.GaussianBlur(n, (0, 0), sig / q), cv2.GaussianBlur(al, (0, 0), sig / q)
    n, al = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(al, (W, H), interpolation=cv2.INTER_LINEAR)
    f[:] = cv2.add(cv2.multiply(f, cv2.merge([255 - (al * a).astype(np.uint8)] * 3), scale=1 / 255.0), cv2.convertScaleAbs(n, alpha=a))


def pc_objeto3d(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seg(W, H)
    h_ = PE.fmt(W, H) == "h"
    dur = s["dur"]
    col, pal = s.get("color", "#e4572e"), s.get("paleta", ["#f2c230", "#f3ecdc", "#2f6f8f", "#e4572e"])
    lado = bool(h_ and s.get("titulo") and s.get("disposicion", "lado") == "lado")       # apaisado: objeto a la izquierda y título a la derecha
    cx, cy = (W * .335 if lado else W / 2), H * (.5 if lado else (.44 if h_ else .385))
    f = _fondo_luz(W, H, s.get("fondo", "#1b1626"), _mz(s.get("fondo", "#1b1626"), col, .42), cx / W, cy / H - .05, .85, .62)
    t = i / float(max(1, dur - 1))
    g0, g1 = s.get("giro", [-38, 24])
    ry = PE.lerp(g0, g1, PE.EASE["out"](t) * .82 + t * .18)
    asp = s.get("aspecto", .64)
    ow = s.get("ancho", .7) * u * (1.30 if lado else (1.0 if h_ else 1.16))
    oh = ow * asp
    mxh = (.62 if h_ else .40) * H
    if oh > mxh:
        ow, oh = ow * mxh / oh, mxh
    foc = 2.0 * max(W, H) * (.62 if h_ else .55)
    tw = 1100
    th = int(tw * asp)
    if s.get("cara"):
        cara = _memo(("cara3", s["cara"], s.get("in"), tw, th), lambda: _clip(R, s["cara"], s.get("in", 0), tw, th).copy())
        red = 0.0
    else:
        fs = int(i * 2.2) % 60 // 6 * 6
        cara = _memo(("cas", tw, th, s.get("etiqueta"), s.get("sub"), col, s.get("tinta"), tuple(pal), fs), lambda: _cara_casete(tw, th, s.get("etiqueta", "EPISODIO 01"), s.get("sub", "cara A"), col, s.get("tinta", "#151515"), pal, fs))
        red = .055 * oh
    lisa = lambda c: _memo(("lisa", _bgr(c)), lambda: _papel(200, 200, c, 5, 6, .0))
    ent = _e(i, 0, 14)
    flo = math.sin(i * .07) * .010 * u + (1 - ent) * .10 * u
    # --- satélites: hermanos chicos fuera de foco; los de atrás tras el objeto, los cercanos delante
    ns = s.get("satelites", 6)
    sat = []
    for q in range(ns):
        r = _rng("sat", k, q)
        a = q / float(max(1, ns)) * 2 * math.pi + .5 + i * .0045
        z = math.sin(q * 2.4 + 1) * .5 + .5
        px_, py_ = cx + math.cos(a) * (.62 * ow + .10 * u) * (1.05 + .22 * z), cy + math.sin(a) * ((.60 if h_ else .92) * ow) * (.80 + .22 * z)
        if lado and px_ > .54 * W and .16 * H < py_ < .84 * H:  # nunca encima del título
            py_ = .07 * H if q % 2 else .93 * H
        elif s.get("titulo") and not lado and py_ > cy + oh * .5 - .02 * H:
            px_, py_ = (px_, .90 * H) if not h_ else (W * (.06 if px_ < W / 2 else .94), py_)
        elif s.get("serie") and not lado and py_ < cy - oh * .5 and abs(px_ - W / 2) < .32 * W:
            py_ = .045 * H
        sat.append((z, px_, py_, (.12 + .15 * z) * u * (1.0 if h_ else 1.1), (r.uniform(-28, 28), r.uniform(-40, 40) + i * .35, r.uniform(-35, 35)), pal[q % len(pal)]))

    def dib(lista):
        def fn(im, e):
            for z, px_, py_, w_, gi, c in lista:
                if s.get("cara"):
                    tex = cara
                else:
                    tex = _memo(("casm", c, asp, tuple(pal)), lambda: _cara_casete(260, int(260 * asp), "", "", c, "#151515", [p for p in pal if p != c] or pal))
                _caja3d(im, px_ * e, (py_ + math.sin(i * .05 + z * 9) * .012 * u) * e, w_ * e, w_ * asp * e, w_ * .15 * e, gi, {"frente": tex, "lado": c, "tapa": lisa(c)} if red else {"frente": tex, "lado": lisa(c), "tapa": lisa(c)}, foc * e, .92, None, .055 * w_ * asp * e if red else 0)
        return fn
    at, de = [q for q in sat if q[0] < .72], [q for q in sat if q[0] >= .72]
    if at:
        _capa_borrosa(f, dib(at), .011 * u, .78 * ent)
    # --- objeto con sombra proyectada en el fondo
    inc = s.get("inclina", -6)
    qs = _rect_q(cx, cy + flo, ow * (.62 + .38 * math.cos(math.radians(ry))), oh, inc)
    _sombra_q(f, qs, .060 * u, .52 * ent, .035 * u, .085 * u)
    _sombra_q(f, qs, .022 * u, .34 * ent, .012 * u, .026 * u)
    gr = s.get("grosor", .13) * ow
    b = PE.lerp(-.3, 1.35, PE.clamp((t - s.get("brillo_en", .18)) / .55))
    _caja3d(f, cx, cy + flo, ow, oh, gr, (6 + 3 * math.sin(i * .05), ry, inc), {"frente": cara, "lado": col if red else lisa(col), "tapa": lisa(col)}, foc, PE.lerp(.55, 1.04, ent), b, red)
    if de:
        _capa_borrosa(f, dib(de), .020 * u, .92 * ent)
    # --- textos
    t0 = s.get("titulo_en", 8)
    if s.get("fuente"):                                       # con fuente propia: título mediano y serie en chico, sin barra
        wt, w2 = _ft(s["fuente"]), _ft(s.get("fuente_texto"), "sans")
        al, a2 = s.get("alto", .056 if h_ else .062) * u, (.0165 if h_ else .0250) * u
        tx, an_ = (.585 * W, "l") if lado else (W / 2, "c")
        ty = H * .5 if lado else cy + oh * .5 + (.17 if h_ else .22) * u
        hh, _ = _frase(f, s.get("titulo", ""), i - t0, W, H, tx, ty, al, wt, s.get("tinta_titulo", "#efe6d4"), (x1 - tx) if lado else x1 - x0, an_, -.012, _ft(s.get("fuente_clave"), "cursiva"), 1.05, cada=3, entra=5, sombra=0, lh=1.42)
        if s.get("serie"):
            _tx(f, s["serie"], tx, ty - hh / 2 - a2 * 1.7, _px_cap(w2, a2), w2, s.get("acento", "#c79a5e"), .10, None, an_, _e(i, t0 - 3, 9))
        return _grano(_vin(f, .72), i, 5)
    tt, ac = s.get("tinta_titulo", "#ffffff"), s.get("acento", "#f2c230")
    if s.get("titulo"):
        mw = (x1 - .625 * W) if lado else (x1 - x0)
        px, ls = _cabe(s["titulo"], "Black", mw, (.46 if lado else .20) * H, -.045, 1.0, (.165 if lado else (.12 if h_ else .165)) * u, 3 if lado else 2)
        tx, an = (.625 * W, "l") if lado else (W / 2, "c")
        ty = (H * .5 - (len(ls) - 1) * px * .5 + .02 * u) if lado else (cy + oh * .5 + .13 * u + px * .35 if not h_ else y1 - px * (len(ls) - .55))
        if s.get("serie"):
            e = _e(i, t0 - 3, 9)
            ps = (.034 if lado else .040 if not h_ else .030) * u
            ys = ty - px * .62 - ps * 1.5 if lado else (cy - oh * .5 - .15 * u if not h_ else y0 + .02 * u)
            if not lado:
                ys = max(ys, y0 + ps)
            _tx(f, s["serie"], tx, ys, ps, "Bold", ac, .16, mw, an, e)
            if lado:
                _caja(f, tx, ys + ps * 1.15, tx + .10 * u * e, ys + ps * 1.15 + max(2, .004 * u), 0, ac)
        for q, l in enumerate(ls):
            e = _e(i, t0 + q * 3, 10)
            _tx(f, l, tx - (1 - e) * .05 * u if lado else tx, ty + q * px * 1.0 + ((1 - e) * .05 * u if not lado else 0), px, "Black", tt, -.045, mw + 4, an, PE.clamp(e * 1.4))
    return _grano(_vin(f, .72), i, 5)


def _curvas_nivel(w, h, col, seed, a=.35, n=11):
    """Trama de curvas de nivel (mapa inventado) en un tono más claro."""
    r = _rng("niv", seed)
    z = sum(cv2.resize(r.rand(p + 3, p + 2).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * q for p, q in ((3, 1.0), (6, .35)))
    z = z * n
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1) / 8
    d = np.abs(z - np.round(z)) / np.maximum(np.hypot(gx, gy), 1e-4)
    gr = np.where(np.round(z).astype(int) % 4 == 0, 1.7, .9) * max(1.0, w / 520.0)
    m = np.clip(gr - d + .5, 0, 1)[..., None] * a
    base = _papel(w, h, col, 15, 6, .10).astype(np.float32)
    return (base * (1 - m) + np.array(_mz(col, (255, 255, 255), .75), np.float32) * m).astype(np.uint8)


# ----------------------------------------------------------------------------- apertura de trama
def _tinta(t, px, w="Black"):
    """(alto sobre la línea base, bajo la línea base) de la tinta real, con acentos y colas."""
    f = PE.font(w, max(7, int(round(px))))
    b = f.getbbox(t or "H", anchor="ls")
    return -b[1], max(0, b[3])


def pc_apertura(R, s, i, k):
    if s.get("src"):
        return _apertura_toma(R, s, i)
    W, H = R.W, R.H
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _seg(W, H)
    dur = s["dur"]
    fon, col, ac = s.get("fondo", "#1238d6"), s.get("color", "#ffffff"), s.get("acento", "#ffd23f")
    # --- la trama de puntos se abre desde el centro hasta cerrar el color; queda una orilla de medio tono como impreso
    c = max(8, int(.026 * u))

    def campo():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a, b = (xx + yy) * .7071 / c, (xx - yy) * .7071 / c
        d = np.hypot(a - np.floor(a) - .5, b - np.floor(b) - .5)
        ca, cb = (np.floor(a) + .5), (np.floor(b) + .5)       # centro de cada punto, para que crezcan enteros
        px_, py_ = (ca + cb) * c * .7071, (ca - cb) * c * .7071
        rad = np.hypot(px_ - W * .5, py_ - H * .5) / math.hypot(W, H) * 2
        esq = np.clip(((px_ / W) * (.9 if h_ else .55) + (py_ / H) * (.6 if h_ else .9) - .80) / .75, 0, 1)
        return [d, rad.astype(np.float32), esq.astype(np.float32)]
    d, rad, esq = _memo(("apc", W, H, c), campo)
    e0 = PE.clamp((i + 1) / float(s.get("aclara", 14)))
    base = _papel(W, H, fon, 29, 5, .16)
    if e0 < 1:
        r_ = np.clip((e0 * 2.1 - rad) * .95, 0, .80)
        dot = np.clip((r_ - d) * c * .9 + .5, 0, 1)[..., None]
        base = (base * dot + np.array(_mz(fon, (0, 0, 0), .86), np.float32) * (1 - dot)).astype(np.uint8)
    f = base
    es = _e(i, s.get("aclara", 14) - 4, 16)
    if es > 0:
        m = np.clip((esq * .62 * es - d) * c * .9 + .5, 0, 1)
        _pon(f, 0, 0, m, _mz(fon, (0, 0, 0), .30), .55)
    # --- palabras justificadas al ancho del bloque, como cartel: cada renglón a su tamaño
    lin = list(s.get("lineas", ["TODO", "EMPIEZA", "AQUÍ"]))[:6]
    emb = s.get("emblema")
    aw = (.56 if emb else .80) * W if h_ else x1 - x0
    ah = (.80 if h_ else (.42 if emb else .58)) * H
    pxs = [min(100.0 * aw / max(1.0, _anc(l, 100, "Black", -.055)), .62 * u if h_ else .40 * u) for l in lin]
    gap = .030 * u
    med = lambda ps: [_tinta(l, p) for l, p in zip(lin, ps)]
    tot = sum(a + b for a, b in med(pxs)) + gap * (len(lin) - 1)
    if tot > ah:                                              # si no caben de alto, se achican todas parejo
        kz = (ah - gap * (len(lin) - 1)) / max(1.0, tot - gap * (len(lin) - 1))
        pxs = [p * kz for p in pxs]
        tot = sum(a + b for a, b in med(pxs)) + gap * (len(lin) - 1)
    lado = int(min((.40 if h_ else .32) * u, (.34 * W) if h_ else .9 * W))
    yb = (H - tot) / 2 if h_ else y0 + max(0, (y1 - y0) - tot - (lado * 1.12 + .03 * u if emb else 0)) * .5
    anl = max(_anc(l, p, "Black", -.055) for l, p in zip(lin, pxs))
    xb = x0 if (h_ and emb) else W / 2 - anl / 2
    ini, cada = s.get("inicio", 8), s.get("cada", 5)
    for q, (l, p, (a, b)) in enumerate(zip(lin, pxs, med(pxs))):
        y = yb + a
        yb += a + b + gap
        lo = i - ini - q * cada
        if lo < 0:
            continue
        e = PE.EASE["out"](PE.clamp((lo + 1) / 7.0))
        ex = 1 + 2.4 * (1 - e) ** 1.4                          # entra estirada a lo ancho y se recoge
        _tx(f, l, xb, y, p, "Black", col if q != s.get("linea_acento", -1) else ac, -.055, None, "l", 1.0 if lo else .8, 1.0, True, 0.0, ex)
    # --- emblema: sello con aro que se dibuja y forma que se descubre de abajo arriba
    if emb:
        t0 = ini + len(lin) * cada
        if i >= t0:
            ex_, ey = (W * .795, H * .5) if h_ else (W / 2, min(yb + .015 * u + lado * .55, y1 - lado * .5))
            e = _e(i, t0, 12, "inout")
            g = max(2, int(.0075 * u))
            cv2.ellipse(f, (int(ex_ * 16), int(ey * 16)), (int(lado * .5 * 16),) * 2, -90, 0, 360 * e, _bgr(ac), g, cv2.LINE_AA, 4)
            for q in range(36):                               # marcas finas por fuera, como sello
                a = math.radians(q * 10 - 90 + i * .5)
                if q / 36.0 <= e:
                    r0, r1 = lado * .555, lado * (.60 if q % 3 else .625)
                    cv2.line(f, (int((ex_ + math.cos(a) * r0) * 16), int((ey + math.sin(a) * r0) * 16)), (int((ex_ + math.cos(a) * r1) * 16), int((ey + math.sin(a) * r1) * 16)), _bgr(ac), max(1, int(.0024 * u)), cv2.LINE_AA, 4)
            e2 = _e(i, t0 + 4, 10)
            if e2 > 0:
                l2 = int(lado * .66)
                m, _ = _forma(emb, l2)
                m = m.astype(np.float32) / 255
                yy = np.arange(l2, dtype=np.float32)[:, None]
                m = m * np.clip(yy - l2 * (1 - e2) + 1, 0, 1)
                _pon(f, ex_ - l2 / 2, ey - l2 / 2 + .02 * l2, m, ac)
    if i >= dur - s.get("negativo", 3):
        f = cv2.bitwise_not(f)
    return f


# ----------------------------------------------------------------------------- hoja cortina con video
TXT_HOJA = ("Durante años el camino fue el mismo: subir de noche, llegar con frío y bajar antes del calor. Nadie lo anotaba porque nadie pensaba que fuera a cambiar. "
            "Esta temporada cambió. El agua bajó tres semanas antes, los puentes quedaron cortos y la ruta que conocían todos dejó de servir. "
            "Quienes viven ahí lo dicen sin drama. El río avisa, cuentan, pero avisa a su manera: primero suena distinto, luego se lleva una piedra que siempre estuvo ahí, y un día amanece por otro lado. "
            "Lo que sigue es el registro de esos meses, armado con sus apuntes, sus fotografías y lo que recuerdan. No todo coincide. Se deja como lo contaron, porque en las diferencias también hay información. "
            "La primera señal fue pequeña. Un vado que se cruzaba a pie pidió cuerda. Después, dos. En abril ya se rodeaba por arriba, media hora más, y al mes siguiente el rodeo era el camino. "
            "Hoy la ruta nueva tiene marcas, un descanso y una sombra. Nadie la planeó. Se hizo como se hacen casi todas: alguien pasó primero y los demás siguieron las huellas.")


def _columna(im, palabras, x, y, w, y1, px, col):
    """Columna de texto justificado; devuelve las palabras que no cupieron."""
    j, lh = 0, px * 1.42
    while y + px * .3 < y1 and j < len(palabras):
        l, n = [palabras[j]], j + 1
        while n < len(palabras) and _anc(" ".join(l + [palabras[n]]), px, LECT, 0) <= w:
            l.append(palabras[n]); n += 1
        ult = n >= len(palabras)
        hueco = (w - sum(_anc(p, px, LECT, 0) for p in l)) / max(1, len(l) - 1)
        if ult or hueco > px * 2.0:
            hueco = _anc(" ", px, LECT, 0)
        xx = x
        for p in l:
            _tx(im, p, xx, y, px, LECT, col, 0, None, "l", 1.0, 1.0, True)
            xx += _anc(p, px, LECT, 0) + hueco
        j = n
        y += lh
    return palabras[j:]


# ----------------------------------------------------------------------------- match cut en el mismo marco
def pc_matchcut(R, s, i, k):
    if s.get("estilo", "pleno") == "pleno":
        return _match_pleno(R, s, i)
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    corte = s.get("corte", s["dur"] // 2)
    fon, tin = s.get("fondo", "#e2dac8"), s.get("tinta", "#1a1612")
    f = _papel(W, H, fon, 19, 11, .20)
    asp = s.get("aspecto", 1.38 if not v else .92)
    mh = min((.70 if not v else .50) * H, (x1 - x0) * (.80 if not v else .92) / asp)
    mw, mh = int(mh * asp), int(mh)
    cx, cy = W / 2, H * (.445 if not v else .405)
    a = i < corte
    resp = s.get("respiro", 8)                                # antes del corte el plano se queda quieto
    lo = i - corte
    if a:
        im = _clip(R, s["src"], s.get("in", 0) + min(i, max(0, corte - resp)) / float(R.fps) * _vel(R, s["src"], s.get("in", 0), corte), mw, mh, s.get("zoom", 1.0) + .03 * min(i, corte - resp) / float(max(1, corte - resp)))
    else:
        im = _clip(R, s["src2"], s.get("in2", 0) + lo / float(R.fps) * _vel(R, s["src2"], s.get("in2", 0), s["dur"] - corte), mw, mh, s.get("zoom2", 1.0) + .03 + .04 * PE.EASE["out"](PE.clamp(lo / 24.0)))
    b = int(.020 * u)
    p = _impreso(im, b, s.get("marco", "#fbf8f0"))
    z = 1 + (.016 * (1 - PE.clamp(lo / 5.0)) if lo >= 0 else 0)       # el corte se siente en el papel, no en la luz
    q = _rect_q(cx, cy, p.shape[1], p.shape[0], s.get("giro", 0.0), z)
    _sombra_q(f, q, .050 * u, .30, .012 * u, .034 * u)        # luz de lado: penumbra ancha, contacto corto y filo
    _sombra_q(f, q, .014 * u, .30, .005 * u, .010 * u)
    _sombra_q(f, q, .004 * u, .34, .001 * u, .0025 * u)
    _pega_q(f, p, q)
    e_ = .060 * u                                             # esquineros de álbum
    nq = np.array(q)
    for j in range(4):
        c, n1, n2 = nq[j], nq[(j + 1) % 4], nq[(j - 1) % 4]
        d1, d2 = (n1 - c) / np.linalg.norm(n1 - c), (n2 - c) / np.linalg.norm(n2 - c)
        o = c - (d1 + d2) * .007 * u
        t = np.array([o, o + d1 * e_, o + d2 * e_])
        _sombra_q(f, t, .006 * u, .34, .001 * u, .003 * u)
        cv2.fillPoly(f, [np.int32(np.round(t * 16))], _mz(fon, (0, 0, 0), .16 if j < 2 else .20), cv2.LINE_AA, 4)
        cv2.line(f, tuple(np.int32(t[1] * 16)), tuple(np.int32(t[2] * 16)), _mz(fon, (255, 255, 255), .35), max(1, int(.0018 * u)), cv2.LINE_AA, 4)
    # --- rótulo: lo que comparten los dos no se mueve; solo cambia la cola
    ra, rb = s.get("rotulo", "antes"), s.get("rotulo2", "después")
    com = os.path.commonprefix([ra, rb])
    com = com[:com.rfind(" ") + 1] if " " in com else ""
    pt = (.092 if not v else .118) * u
    mayor = max(_anc(ra, pt, CURS, -.01), _anc(rb, pt, CURS, -.01))
    if mayor > x1 - x0:
        pt *= (x1 - x0) / mayor; mayor = x1 - x0
    xx, y = W / 2 - mayor / 2, cy + mh / 2 + b + (.092 if not v else .125) * u
    if not com:                                               # sin nada en común, cada rótulo se centra solo
        xx = W / 2 - _anc(ra if a else rb, pt, CURS, -.01) / 2
    ent = _e(i, 2, 10)
    w = _anc(com, pt, CURS, -.01) - (.01 * pt if com else 0)
    if com:
        _tx(f, com.rstrip(), xx, y, pt, CURS, tin, -.01, a=ent)
    if a:
        _tx(f, ra[len(com):], xx + w, y, pt, CURS, tin, -.01, a=_e(i, 5, 10))
    else:
        e = PE.EASE["out"](PE.clamp((lo + 1) / 6.0))
        _tx(f, rb[len(com):], xx + w, y + (1 - e) * .022 * u, pt, CURS, s.get("acento", "#b3341d"), -.01, a=PE.clamp((lo + 2) / 4.0))
        wb = _anc(rb[len(com):], pt, CURS, -.01)              # subrayado que se traza bajo lo que cambió
        _caja(f, xx + w, y + pt * .52, xx + w + wb * _e(i, corte + 3, 12, "inout"), y + pt * .52 + max(2, .0035 * u), 0, s.get("acento", "#b3341d"))
    return f


# ----------------------------------------------------------------------------- toma con encuadre propio
def _toma(R, src, t, w, h, z=1.0, foco=(.5, .5), giro=0.0):
    """Cuadro de una fuente que cubre w×h. foco = punto de la imagen (0–1) que queda al centro; nunca deja ver la orilla."""
    w, h = int(w), int(h)
    im = R.source(src).frame(t)
    k = max(w / float(im.shape[1]), h / float(im.shape[0])) * z
    if giro:
        k *= 1 + abs(math.sin(math.radians(giro))) * 1.1
    if k < .6:
        q = max(k * 1.3, .05)
        im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); k /= q
    W_, H_ = im.shape[1] * k, im.shape[0] * k
    tx, ty = float(np.clip(w / 2.0 - foco[0] * W_, w - W_, 0)), float(np.clip(h / 2.0 - foco[1] * H_, h - H_, 0))
    if giro:
        c, s = math.cos(math.radians(giro)) * k, math.sin(math.radians(giro)) * k
        fx, fy = (w / 2.0 - tx) / k, (h / 2.0 - ty) / k
        M = np.float32([[c, -s, w / 2.0 - c * fx + s * fy], [s, c, h / 2.0 - s * fx - c * fy]])
    else:
        M = np.float32([[k, 0, tx], [0, k, ty]])
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _src(q, base=0.0):
    """Fuente de una lista: "ruta" o ["ruta", segundo]."""
    return (q[0], float(q[1])) if isinstance(q, (list, tuple)) else (q, base)


# ----------------------------------------------------------------------------- apertura: la toma nace de la trama de imprenta
def _puntos(im, c, papel, tinta, color=0.0, gana=1.15):
    """Medio tono: un punto de luz por celda, del tamaño que pide la imagen. color 0 = dos tintas, 1 = color de la toma."""
    H, W = im.shape[:2]
    c = float(max(3, c))

    def mapa():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = .7071 / c
        a, b = (xx + yy) * r, (xx - yy) * r
        ca, cb = np.floor(a) + .5, np.floor(b) + .5
        d = np.hypot(a - ca, b - cb).astype(np.float32)
        m1, m2 = cv2.convertMaps(((ca + cb) * c * .7071 * .25).astype(np.float32), ((ca - cb) * c * .7071 * .25).astype(np.float32), cv2.CV_16SC2)
        return [d, m1, m2]
    d, m1, m2 = _memo(("pun", W, H, c), mapa)
    ch = cv2.resize(im, (W // 4 + 1, H // 4 + 1), interpolation=cv2.INTER_AREA)
    ch = cv2.GaussianBlur(ch, (0, 0), max(.6, c / 4 * .30))
    m = cv2.remap(ch, m1, m2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lum = cv2.cvtColor(m, cv2.COLOR_BGR2GRAY)
    tab = np.float32([.74 * math.sqrt(PE.clamp((q / 255.0 - .035) * gana)) for q in range(256)])
    dot = np.clip((cv2.LUT(lum, tab) - d) * c + .5, 0, 1)
    dot8 = (dot * 255).astype(np.uint8)
    out = _lleno(W, H, papel)
    luz = _lleno(W, H, tinta)
    if color > 0:
        luz = cv2.addWeighted(cv2.convertScaleAbs(m, alpha=1.18, beta=4), color, luz, 1 - color, 0)
    _mezcla(out, luz, dot8)
    return out


def _apertura_toma(R, s, i):
    """La toma nace impresa en puntos grandes, los puntos se afinan, toman color y se vuelven película. Encima, palabras apiladas que entran estiradas."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    n = int(s.get("aclara", 11))
    z0, z1 = s.get("zoom", [1.04, 1.0])
    f = _toma(R, s["src"], s.get("in", 0) + i / float(R.fps) * s.get("velocidad", 1.0), W, H, PE.lerp(z0, z1, PE.EASE["out"](PE.clamp(i / float(max(1, s["dur"] - 1))))), s.get("foco", [.5, .5]))
    if i < n:
        q = i / float(n)
        if s.get("hueco"):                                    # [x, y, ancho, alto, fuerza]: la trama se adelgaza ahí para que la frase se lea
            hx, hy, hw, hh, hf = s["hueco"]
            hm = _memo(("hue", W, H, hx, hy, hw, hh), lambda: np.exp(-(np.abs((np.arange(W) / W - hx) / (hw / 2.0)) ** 3)[None, :] - (np.abs((np.arange(H) / H - hy) / (hh / 2.0)) ** 3)[:, None]).astype(np.float32))
            f = (f * (1 - hf * (1 - q) ** 1.5 * hm)[..., None]).astype(np.uint8)
        pasos = [(0, .0260, 0.0), (.18, .0180, .15), (.36, .0122, .45), (.54, .0082, .85)]
        c, co = [(b, k) for a, b, k in pasos if q >= a][-1]
        g = _puntos(f, c * u, s.get("papel", "#0b0907"), s.get("tinta", "#e9dcc3"), co)
        m = PE.clamp((q - .58) / .42)
        f = cv2.addWeighted(g, 1 - m, f, m, 0) if m > 0 else g
    lin = list(s.get("lineas", []))
    if lin:
        w = _ft(s.get("fuente"), "bodoni")
        al = s.get("alto", .105 if not v else .115) * u
        px = _px_cap(w, al)
        enc = PE.EASE["inout"](PE.clamp((i - s.get("encoge_en", 10 ** 6)) / 9.0))
        z = PE.lerp(1.0, s.get("encoge", .62), enc)
        cx, cy = s.get("x", .5) * W, s.get("y", .5) * H
        for q, l in enumerate(lin):
            lo = i - s.get("inicio", 5) - q * s.get("cada", 4)
            if lo < 0:
                continue
            e = PE.EASE["out"](PE.clamp((lo + 1) / 7.0))
            _tx(f, l, cx, cy + (q - (len(lin) - 1) / 2.0) * al * 1.34 * z, px, w, s.get("color", "#f1e8d8"), s.get("tr", .04), .86 * W, "c", PE.clamp((lo + 1) / 2.0), z, False, 0.0, 1 + 2.2 * (1 - e) ** 1.5)
    if s.get("negativo") and i >= s["dur"] - s["negativo"]:
        f = cv2.bitwise_not(f)
    return f


# ----------------------------------------------------------------------------- muro curvo
def pc_muro(R, s, i, k):
    """Decenas de pantallas vivas por dentro de un cilindro. Entra girando con barrido, frena y se queda a la deriva; la frase va chica, en un claro del muro."""
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    srcs = s["srcs"]
    cols, rows = s.get("cols", 10 if PE.fmt(W, H) == "h" else 6), s.get("rows", 6 if PE.fmt(W, H) == "h" else 10)
    cw, chh = 380, (240 if not v else 248)
    aire = s.get("aire", .11)
    gx, gy = int(cw * aire), int(chh * aire * 1.25)
    r = _rng("muro", k)
    N = cols * rows
    # --- cada celda toma un momento distinto de su clip: con pocas tomas el muro no se ve repetido
    fps = float(R.fps)
    t = (i // 2 * 2) / fps
    vac = set(int(q) for q in r.permutation(N)[:int(N * s.get("vacias", .07))])
    ctr = np.array([math.hypot(((q % cols) + .5) / cols - .5, ((q // cols) + .5) / rows - .5) for q in range(N)])
    orden = np.argsort(np.argsort(ctr * .8 + r.rand(N) * .8))
    cada = s.get("cascada", .10)
    fon = _bgr(s.get("fondo", "#0a0908"))
    mos = np.empty((rows * chh, cols * cw, 3), np.uint8); mos[:] = fon
    lw, lh = cw - gx, chh - gy
    m8 = _memo(("mce", lw, lh), lambda: (_mrr(lw, lh, s.get("radio", 3)) * 255).astype(np.uint8))
    fase = r.rand(N)
    # --- las pantallas que quedan detrás de la frase se apagan: el texto respira sin caja
    paso, cur = s.get("celda", .255 if not v else .215), float(s.get("curva", 1.0))
    al = s.get("alto", .040 if not v else .048) * u
    wf = _ft(s.get("fuente"), "sans")
    mw = s.get("ancho", .42 if not v else .78) * W
    t0f = s.get("palabra_en", 7)
    ef, nw, nh = 0.0, 0.0, 0.0
    if s.get("palabra"):
        ef = _e(i, t0f - 5, 9, "inout")
        _, an_ = _maqueta(s["palabra"], _px_cap(wf, al), wf, mw, -.012)
        cpx = paso * .62 * max(W, H) / (1 + min(.80, .46 * cur))          # ancho en pantalla de una celda del centro
        cpy = cpx * (chh / float(cw) if not v else cw / float(chh))
        nw, nh = (max(an_) / 2 + 1.0 * al) / (cpx if not v else cpy), (len(an_) * al * 1.62 / 2 + .15 * al) / (cpy if not v else cpx)
    for q in range(N):
        a = PE.clamp((i - orden[q] * cada + 1) / 4.0)
        c_, r_ = q % cols, q // cols
        if ef > 0 and abs(c_ + .5 - cols / 2.0) - .5 < nw and abs(r_ + .5 - (rows / 2.0 if not v else rows * .5 - .0)) - .5 < nh:
            a *= 1 - ef
        if q in vac or a <= .01:
            continue
        src, t0 = _src(srcs[(c_ * 5 + r_ * 3 + (r_ * c_) % 2) % len(srcs)])
        so = R.source(src)
        L = (so.n / float(so.sfps)) if getattr(so, "n", 0) else 0
        tt = (t0 + (fase[q] * max(0.0, L - .6) + t) % max(.1, L - .15)) if L else 0
        im = _memo(("mmi", src, int(tt * 12), lw, lh), lambda: _clip(R, src, int(tt * 12) / 12.0, lw, lh))
        g = s.get("luz", 1.35) * (.80 + .36 * fase[(q * 7) % N])
        im = cv2.convertScaleAbs(im, alpha=g * (1 + .9 * (1 - a)))
        _pon8(mos, c_ * cw + gx // 2, r_ * chh + gy // 2, m8, im, a)
    # --- rayo de la cámara contra el cilindro (eje vertical en apaisado, horizontal en vertical)
    p = i / float(max(1, s["dur"] - 1))

    def mapa():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a, b = ((xx - W / 2.0), (yy - H / 2.0)) if not v else ((yy - H / 2.0), (xx - W / 2.0))
        F = .62 * max(W, H)
        c0 = min(.80, .46 * cur)
        dx, dz = a / F, np.ones_like(a)
        A, B, C = dx * dx + dz * dz, -2 * c0 * dz, c0 * c0 - 1
        ts = (-B + np.sqrt(np.maximum(B * B - 4 * A * C, 0))) / (2 * A)
        th = np.arctan2(ts * dx, ts * dz - c0)
        return [th.astype(np.float32), (ts * b / F).astype(np.float32)]
    th, hh = _memo(("mci2", W, H, v, cur), mapa)
    alt = paso * (chh / float(cw) if not v else cw / float(chh))
    ne = float(s.get("entra", 9))
    vira = (1 - PE.EASE["out"](PE.clamp((i + 1) / ne))) * s.get("vuelta", 1.5)
    gir = PE.lerp(-.05, .07, p) * s.get("deriva", 1.0) - vira
    nc, nr = (cols, rows) if not v else (rows, cols)
    acerca = 1 - .05 * p
    U, V = th * (acerca / paso) + (gir / paso + nc / 2.0), hh * (acerca / alt) + nr / 2.0
    if not v:
        mx, my = np.mod(U, nc) * cw, np.mod(V, nr) * chh
    else:
        mx, my = np.mod(V, nr) * cw, np.mod(U, nc) * chh
    f = cv2.remap(mos, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if vira > .01:                                            # barrido de la entrada: sigue la velocidad real del giro
        ant = (1 - PE.EASE["out"](PE.clamp(i / ne))) * s.get("vuelta", 1.5)
        px = int(min(.30, (ant - vira) * .55) * max(W, H))
        if px > 2:
            f = cv2.blur(f, (px, 1) if not v else (1, px))

    def luz():
        an = np.abs(th) / max(.1, float(np.abs(th).max()))
        l = .94 + .22 * np.clip(an, 0, 1) ** 1.4 - .66 * np.clip((an - .74) / .26, 0, 1) ** 1.3
        yy = np.abs(np.linspace(-1, 1, H, dtype=np.float32))[:, None] if not v else np.abs(np.linspace(-1, 1, W, dtype=np.float32))[None, :]
        return cv2.merge([np.clip(l * (1 - .22 * yy ** 2) * 200, 0, 255).astype(np.uint8)] * 3)
    f = cv2.multiply(f, _memo(("mlu2", W, H, v, cur), luz), scale=1 / 200.0)
    if ef > 0:
        _frase(f, s["palabra"], i - t0f, W, H, s.get("x", .5) * W, s.get("y", .5) * H, al, wf, s.get("color", "#f3ecdf"), mw, "c", -.012, _ft(s.get("fuente_clave"), "cursiva"), cada=s.get("cada", 2), sombra=0)
    return f


# ----------------------------------------------------------------------------- alejamiento a tríptico
def pc_triptico(R, s, i, k):
    """El plano se aleja y resulta ser el panel central de una tira de tres. Sin marcos ni papel: tres tomas a sangre con una junta negra."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    ini, al = s.get("inicio", 20), float(s.get("aleja", 20))
    e = PE.EASE["inout"](PE.clamp((i - ini) / al))
    lados = list(s.get("lados", [s["src"], s["src"]]))[:2]
    lados += [s["src"]] * (2 - len(lados))
    junta = max(2, s.get("junta", .010) * u)
    fps = float(R.fps)
    f = _lleno(W, H, s.get("fondo", "#050404"))
    LA = W if not v else H                                    # lado por el que corre la tira
    fin = s.get("final", .36 if not v else .335) * LA
    an = PE.lerp(LA, fin, e)
    fo = s.get("focos", [[.5, .5]] * 3)
    zi = s.get("zoom", 1.30 if not v else 1.0)
    pos = [LA / 2.0 - an - junta, LA / 2.0, LA / 2.0 + an + junta]
    for j in (0, 2, 1):
        src, t0 = _src(lados[0] if j == 0 else lados[1]) if j != 1 else (s["src"], s.get("in", 0))
        a, b = pos[j] - an / 2.0, pos[j] + an / 2.0
        a_, b_ = int(round(max(0, a))), int(round(min(LA, b)))
        if b_ - a_ < 2:
            continue
        lar = max(b_ - int(round(a)), int(math.ceil(an))) + 1    # un píxel de más: el redondeo nunca deja una franja vacía
        ww, hh = (lar, H) if not v else (W, lar)
        z = PE.lerp(zi, 1.0, e) * (1 + .035 * (1 - i / float(max(1, s["dur"] - 1)))) if j == 1 else 1.05 - .035 * i / float(s["dur"])
        im = _toma(R, src, t0 + i / fps * s.get("velocidad", 1.0), ww, hh, z, fo[j])
        if s.get("looks") and s["looks"][j]:
            im = PE.grade(im, s["looks"][j])
        o = a_ - int(round(a))
        if not v:
            f[:, a_:b_] = im[:, o:o + b_ - a_]
        else:
            f[a_:b_, :] = im[o:o + b_ - a_, :]
        if j != 1 and s.get("apaga_lados", .0) > 0:
            z_ = f[:, a_:b_] if not v else f[a_:b_, :]
            z_[:] = cv2.convertScaleAbs(z_, alpha=1 - s["apaga_lados"])
    rot = s.get("rotulos")
    if rot:
        w = _ft(s.get("fuente"), "sans")
        ah = s.get("alto", .034 if not v else .045) * u
        en = s.get("rotulos_en", [ini + al * .9 + q * 9 for q in range(3)])
        for j, r_ in enumerate(rot):
            lo = i - en[j]
            if lo < 0 or not r_:
                continue
            if not v:
                x, y = pos[j], H * s.get("y_rotulo", .865)
                x = min(max(x, _seg(W, H)[0] + _anc(r_, _px_cap(w, ah), w) / 2), _seg(W, H)[2] - _anc(r_, _px_cap(w, ah), w) / 2)
                _frase(f, r_, lo, W, H, x, y, ah, w, s.get("color", "#f3ecdf"), an * .9, "c", sombra=.7, cada=2)
            else:
                _frase(f, r_, lo, W, H, .075 * W, pos[j] + an / 2 - .075 * u, ah, w, s.get("color", "#f3ecdf"), .8 * W, "l", sombra=.7, cada=2)
    return f


# ----------------------------------------------------------------------------- match cut en el mismo marco
def _match_pleno(R, s, i):
    """Dos tomas a sangre con el sujeto en el mismo sitio: la primera respira, corta en seco y la cámara sigue el mismo empuje."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    co, fps = s.get("corte", s["dur"] // 2), float(R.fps)
    a = i < co
    em = 1 + s.get("empuje", .045) * i / float(max(1, s["dur"] - 1))
    if a:
        t = s.get("in", 0) + min(i, max(0, co - s.get("respiro", 4))) / fps * s.get("velocidad", 1.0)
        f = _toma(R, s["src"], t, W, H, s.get("zoom", 1.0) * em, s.get("foco", [.5, .5]), s.get("giro", 0.0))
    else:
        f = _toma(R, s["src2"], s.get("in2", 0) + (i - co) / fps * s.get("velocidad2", 1.0), W, H, s.get("zoom2", 1.0) * em, s.get("foco2", [.5, .5]), s.get("giro2", 0.0))
    w = _ft(s.get("fuente"), "sans")
    al = s.get("alto", .034 if not v else .043) * u
    for t_, t0, on in ((s.get("rotulo"), s.get("rotulo_en", 5), a), (s.get("rotulo2"), co + s.get("rotulo2_en", 0), not a)):
        if t_ and on:
            _frase(f, t_, i - t0, W, H, s.get("x", .5) * W, s.get("y", .80 if not v else .70) * H, al, w, s.get("color", "#f3ecdf"), s.get("ancho", .5 if not v else .82) * W, s.get("an", "c"), wc=_ft(s.get("fuente_clave"), "cursiva"), cada=s.get("cada", 2))
    return f


# ----------------------------------------------------------------------------- cartel que se arma con tiras
def _tinta_impresa(im, papel, tinta, seed=0, contraste=1.25, trama=.16, brillo=1.0):
    """Pasa una toma a impresión de cartel: dos tintas, curva dura y un rayado fino de imprenta."""
    h, w = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if brillo != 1.0:
        g = cv2.convertScaleAbs(g, alpha=brillo)
    a, b = _bgr(tinta), _bgr(papel)

    def tabla():
        x = np.linspace(0, 1, 256)
        x = np.clip((x - .40) * contraste + .47, 0, 1)
        x = x * x * (3 - 2 * x)
        return np.stack([a[c] + (b[c] - a[c]) * x for c in range(3)], -1).clip(0, 255).astype(np.uint8)[:, None, :]
    f = cv2.LUT(cv2.merge([g, g, g]), _memo(("tin", a, b, contraste), tabla))

    def ray():
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        p = max(3.0, h / 300.0)
        l = .5 + .5 * np.sin((xx * .34 + yy * .94) * 2 * math.pi / p)
        n = cv2.GaussianBlur(_rng("tin", seed).rand(h, w).astype(np.float32), (0, 0), .8)
        n = (n - n.mean()) / (n.std() + 1e-4)
        return cv2.merge([np.clip(255 * (1 - trama * .55 * l) + n * 255 * trama * .22 - 4, 0, 255).astype(np.uint8)] * 3)
    return cv2.multiply(f, _memo(("ray", w, h, trama, seed), ray), scale=1 / 255.0)


def _cartel_tiras(R, s, i):
    """El cartel de la serie llega en tiras verticales que caen alternadas y embonan; al cerrar, se imprime el título."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fps, n = float(R.fps), int(s.get("tiras", 6))
    # --- pared: la misma toma, muy oscura y fuera de foco, con un charco de luz detrás del cartel
    ph = s.get("alto_cartel", .90 if not v else .735) * H
    pw = min(ph * s.get("aspecto", .68), .84 * W)
    ph = pw / s.get("aspecto", .68)
    cx, cy = s.get("x", .5) * W, s.get("y", .5 if not v else .462) * H
    if s.get("pared"):
        src, t0 = _src(s["pared"])
        im = R.source(src).frame(t0 + i / fps)
        q = cv2.GaussianBlur(cv2.resize(im, (W // 12, H // 12), interpolation=cv2.INTER_AREA), (0, 0), 3.2)
        f = cv2.convertScaleAbs(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), alpha=s.get("pared_luz", .42))
    else:
        f = _fondo_luz(W, H, s.get("fondo", "#0c0a09"), _mz(s.get("fondo", "#0c0a09"), s.get("luz", "#8a5a34"), .42), cx / W, .36, .8, .62)
    pw, ph = int(pw), int(ph)
    papel, tinta = s.get("papel", "#dccbad"), s.get("tinta", "#120e0c")
    z = 1.10 - .06 * PE.clamp(i / float(max(1, s["dur"] - 1)))
    ban = s.get("banda", .31)                                 # parte de abajo sin foto: papel para el título (0 = foto completa)
    fa = int(ph * (1 - ban))
    foto = _tinta_impresa(_toma(R, s["src"], s.get("in", 0) + i / fps * s.get("velocidad", .8), pw, fa, z * s.get("zoom", 1.0), s.get("foco", [.5, .5]), s.get("giro", 0.0)), papel, tinta, 3, s.get("contraste", 1.35), brillo=s.get("brillo", 1.5))
    arte = _memo(("cpa", pw, ph, papel), lambda: _papel(pw, ph, papel, 51, 9, .05)).copy()
    arte[:fa] = foto

    def sombreado():                                          # el pie se oscurece para el título y la orilla queda sin tinta
        yy = np.linspace(0, 1, ph, dtype=np.float32)[:, None]
        g = 1 - (s.get("pie_oscuro", .82) * np.clip((yy - .52) / .30, 0, 1) ** 1.3 if ban <= 0 else 0) - .30 * np.clip((.13 - yy) / .13, 0, 1)
        return cv2.merge([np.repeat((g * 255).clip(0, 255).astype(np.uint8), pw, 1)] * 3)
    arte = cv2.multiply(arte, _memo(("som", pw, ph, s.get("pie_oscuro", .82), ban > 0), sombreado), scale=1 / 255.0)
    # --- letra impresa dentro del arte: título abajo, una línea arriba y el pie en chico
    ini, cada, cae = s.get("inicio", 0), s.get("cada", 3), float(s.get("cae", 9))
    fin = ini + (n - 1) * cada + cae
    U = pw * .92
    te = s.get("titulo_en", int(fin) - 2)
    lay = arte
    if i >= te and s.get("titulo"):
        _titulo(lay, {"texto": s["titulo"], "fuente": s.get("fuente"), "alto": s.get("alto", .125), "color": s.get("color_titulo", tinta if ban > 0 else "#efe3cb"), "tr": s.get("tr", .03), "corta": s.get("corta"), "inicio": te, "letras": 5,
                      "corta_en": s.get("corta_en", te + 9), "abre": .012, "ancho": .86, "sombra": 0, "interlinea": 1.34, "color_filo": s.get("acento", "#b4472f") if ban > 0 else "#fff1d6"}, i, pw, ph, pw / 2.0, ph * s.get("y_titulo", 1 - ban * .56 if ban > 0 else .775))
    w2 = _ft(s.get("fuente_texto"), "sans")
    a2 = PE.clamp((i - te - 6) / 8.0)
    for t_, y_, al_, tr_, c_ in ((s.get("arriba"), .045, .0230, .10, s.get("color_texto", "#efe3cb")), (s.get("pie"), .962, .0205, .10, tinta if ban > 0 else s.get("color_texto", "#efe3cb"))):
        if t_ and a2 > 0:
            px = _px_cap(w2, al_ * U)
            px *= min(1.0, .88 * pw / max(1.0, _anc(t_, px, w2, tr_)))
            _tx(lay, t_, pw / 2.0, ph * y_, px, w2, c_, tr_, None, "c", a2)
    # --- tiras: unas caen y otras suben; quedan con un corrimiento mínimo, como pegadas a mano
    r = _rng("tir", n)
    cor = r.uniform(-1, 1, n) * s.get("corrimiento", .0035) * ph
    xs = [int(round(pw * q / float(n))) for q in range(n + 1)]
    x0, y0 = int(round(cx - pw / 2.0)), int(round(cy - ph / 2.0))
    emb = PE.EASE["inout"](PE.clamp((i - te + 1) / 9.0))      # al imprimirse el título las tiras acaban de embonar: la letra chica queda entera
    cor = cor * (1 - emb)
    orden = s.get("orden") or [q for q in range(0, n, 2)] + [q for q in range(1, n, 2)]
    for q in range(n):
        lo = i - ini - orden.index(q) * cada
        if lo < 0:
            continue
        e = PE.EASE["out"](PE.clamp((lo + 1) / cae))
        ant = PE.EASE["out"](PE.clamp(lo / cae))
        sg = -1 if q % 2 == 0 else 1
        dy = sg * (1 - e) * (H * .98) + cor[q]
        a, b = xs[q], xs[q + 1]
        ti = lay[:, a:b]
        vel = abs(e - ant) * H * .98 * .45
        if vel > 3:
            ti = cv2.blur(ti, (1, int(min(vel, .25 * H))))
        qd = np.float32([[x0 + a, y0 + dy], [x0 + b, y0 + dy], [x0 + b, y0 + ph + dy], [x0 + a, y0 + ph + dy]])
        _sombra_q(f, qd, .022 * u, .50 * e, .004 * u, .012 * u)
        ya = int(round(y0 + dy))
        c, d = max(0, ya), min(H, ya + ph)
        if d > c:
            xa, xb = max(0, x0 + a), min(W, x0 + b)
            f[c:d, xa:xb] = ti[c - ya:d - ya, xa - x0 - a:xb - x0 - a]
            for x_, al_ in ((xa, .34 - .20 * emb), (xa + 1, .12 - .08 * emb)):        # filo de cada tira: se nota que es papel cortado
                if x_ < W and q > 0:
                    f[c:d, x_] = (f[c:d, x_] * (1 - al_)).astype(np.uint8)
            if xb - 1 > xa:
                f[c:d, xb - 1] = cv2.addWeighted(f[c:d, xb - 1], .90, np.full_like(f[c:d, xb - 1], 235), .10, 0)
    return f


# ----------------------------------------------------------------------------- hoja impresa
def _pagina(s, Lw, Lh, v, foto):
    """Página de diario con jerarquía de verdad: cabecera, filetes, titular a dos renglones, foto y columnas justificadas."""
    pap, tin = s.get("papel", "#cdbfa5"), s.get("tinta", "#1a1511")
    fx0, fy0, fw, fh = foto
    h = _papel(Lw, Lh, pap, 17, 9, .05)
    U = float(min(Lw, Lh))
    mx = fx0
    wt, wl, wc = _ft(s.get("fuente"), "bodoni"), LECT, _ft(s.get("fuente_texto"), "sans")
    gr = max(1, int(U * .0014))
    cab = s.get("cabecera", "El Diario del Barrio")
    yc = Lh * (.052 if not v else .040)
    ac = U * (.040 if not v else .046)
    _tx(h, cab, Lw / 2.0, yc + ac / 2, _px_cap(wt, ac), wt, tin, .01, Lw - 2 * mx, "c")
    yl = yc + ac * 1.95
    _caja(h, mx, yl, Lw - mx, yl + gr * 2, 0, tin); _caja(h, mx, yl + U * .030, Lw - mx, yl + U * .030 + gr, 0, tin)
    at = U * .0088
    _tx(h, s.get("fecha", "EDICIÓN DE LA TARDE"), mx, yl + U * .0158, _px_cap(wc, at), wc, tin, .10)
    _tx(h, s.get("seccion", "LA CIUDAD"), Lw - mx, yl + U * .0158, _px_cap(wc, at), wc, tin, .10, None, "r")
    a0, a1 = yl + U * .030 + gr, fy0
    ls = str(s.get("titulo", "Lo que nadie vio venir")).split("|")
    al = min(U * (.066 if not v else .062), (a1 - a0) / (1.42 * len(ls) + .75))
    k = min(1.0, (Lw - 2 * mx) / max(1.0, max(_anc(l, _px_cap(wt, al), wt, -.012) for l in ls)))
    al *= k
    for q, l in enumerate(ls):
        _tx(h, l, mx, (a0 + a1) / 2 + (q - (len(ls) - 1) / 2.0) * al * 1.46, _px_cap(wt, al), wt, tin, -.012)
    ws = (s.get("texto") or TXT_HOJA).split()
    px = U * (.0205 if not v else .0265)
    gc = Lw * .020
    if not v:
        xa, y_a, y_b = fx0 + fw + gc * 1.5, fy0, Lh * .965
        nc = 2
        wc_ = (Lw - mx - xa - gc * (nc - 1)) / float(nc)
        cs = [(xa + q * (wc_ + gc), y_a) for q in range(nc)]
    else:
        y_a, y_b = fy0 + fh + U * .080, Lh * .975
        nc = 2
        wc_ = (Lw - 2 * mx - gc) / 2.0
        cs = [(mx + q * (wc_ + gc), y_a) for q in range(nc)]
    ap = U * .0100
    _tx(h, s.get("pie_foto", "La silla, a media tarde."), fx0, fy0 + fh + U * .026, _px_cap(CURS, ap * 1.35), CURS, tin, 0, fw)
    y0_ = cs[0][1] + px * .70
    cap = ws[0][:1].upper()                                   # capitular de tres renglones
    pq = px * 1.42 * 3.0 / .70 * .93
    wq = _tx(h, cap, cs[0][0], y0_ + 2 * px * 1.42, pq, wt, s.get("acento", "#7c2a20"), 0, None, "l", 1.0, 1.0, True) + px * .45
    ws = [w_ for w_ in [ws[0][1:]] + ws[1:] if w_]
    for q in range(3):
        lin, n = [], 0
        while n < len(ws) and _anc(" ".join(lin + [ws[n]]), px, wl, 0) <= wc_ - wq:
            lin.append(ws[n]); n += 1
        hu = (wc_ - wq - sum(_anc(p, px, wl, 0) for p in lin)) / max(1, len(lin) - 1)
        xx = cs[0][0] + wq
        for p in lin:
            _tx(h, p, xx, y0_ + q * px * 1.42, px, wl, tin, 0, None, "l", 1.0, 1.0, True)
            xx += _anc(p, px, wl, 0) + hu
        ws = ws[n:]
    ws = _columna(h, ws, cs[0][0], y0_ + 3 * px * 1.42, wc_, y_b, px, tin)
    for c in cs[1:]:
        ws = _columna(h, ws, c[0], y0_, wc_, y_b, px, tin)
        _caja(h, c[0] - gc / 2, y_a, c[0] - gc / 2 + 1, y_b, 0, tin, .35)
    return h


def pc_hoja(R, s, i, k):
    """Una hoja impresa barre la escena; la foto de la hoja está viva y la cámara la recorre con luz de lado y foco corto."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fps = float(R.fps)
    barre = s.get("barre", 12)
    e = PE.EASE["inout"](PE.clamp((i + 1) / float(barre)))
    esc = 1.42
    Lw, Lh = int(W * esc), int(H * esc)
    mx = int(Lw * (.050 if not v else .122))
    if not v:
        foto = (mx, int(Lh * .375), int(Lw * .500), int(Lh * .520))
    else:
        foto = (mx, int(Lh * .235), Lw - 2 * mx, int(Lh * .330))
    fx0, fy0, fw, fh = foto
    pap = s.get("papel", "#cdbfa5")
    hoja = _memo(("hj2", Lw, Lh, s.get("titulo"), s.get("cabecera"), s.get("texto"), s.get("fecha"), s.get("seccion"), s.get("pie_foto"), s.get("acento"), pap, s.get("tinta"), s.get("fuente")), lambda: _pagina(dict(s, papel=pap), Lw, Lh, v, foto)).copy()
    src2, t2 = _src(s.get("src2", s["src"]), s.get("in2", 0))
    ft = _toma(R, src2, t2 + i / fps * s.get("velocidad", 1.0), fw, fh, PE.lerp(1.02, 1.08, i / float(s["dur"])), s.get("foco2", [.5, .5]))
    hoja[fy0:fy0 + fh, fx0:fx0 + fw] = _tinta_impresa(ft, pap, s.get("tinta", "#1a1511"), 5, s.get("contraste", 1.15), .22)
    # --- cámara: titular → foto; la hoja nunca está derecha del todo
    t = PE.clamp((i - barre * .5) / float(max(1, s["dur"] - barre * .5)))
    ks = s.get("camara") or ([(0, .400, .275, .90), (.42, .385, .33, .93), (1, .300, .60, 1.18)] if not v else [(0, .497, .262, .765), (.42, .497, .285, .785), (1, .495, .335, .845)])
    j = max(q for q in range(len(ks)) if t >= ks[q][0])
    a, b = ks[j], ks[min(j + 1, len(ks) - 1)]
    ee = PE.EASE["inout"]((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 0
    ccx, ccy, z = [PE.lerp(a[q], b[q], ee) for q in (1, 2, 3)]
    ccx, ccy = ccx * Lw, ccy * Lh
    g = math.radians(PE.lerp(*(s.get("giro", [-2.6, -1.2]) + [PE.EASE["inout"](t)])))
    mk = 1 + abs(math.sin(g)) * (1.35 if not v else 1.5)
    hw, hh = W / (2 * z) * mk, H / (2 * z) * mk
    if hw * 2 < Lw: ccx = float(np.clip(ccx, hw, Lw - hw))
    if hh * 2 < Lh: ccy = float(np.clip(ccy, hh, Lh - hh))
    zc, zs = z * math.cos(g), z * math.sin(g)
    M = np.float32([[zc, -zs, W / 2.0 - zc * ccx + zs * ccy], [zs, zc, H / 2.0 - zs * ccx - zc * ccy]])
    vista = cv2.warpAffine(hoja, M, (W, H), flags=cv2.INTER_AREA if z < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    vista = cv2.multiply(vista, _ventana(W, H, s.get("luz", 1.06)), scale=1 / 255.0)
    if s.get("foco_corto", 1.0) > 0:
        vista = PE.tilt_dof(vista, s.get("foco_corto", 1.0), "y", .46, .62)
    if e >= 1:
        return vista
    # --- barrido: entra con la orilla enrollada y tira sombra sobre la escena
    src0, t0 = _src(s["src"], s.get("in", 0))
    base = PE.grade(_toma(R, src0, t0 + i / fps, W, H, s.get("zoom", 1.0), s.get("foco", [.5, .5])), s.get("look_base", "none"))
    d = int(e * (W + .10 * W))
    rl = int(.085 * u * (1 - e * .5)) + 6
    sg = int(.12 * u)
    som = np.zeros((W,), np.float32)
    xa = min(W, d); som[xa:min(W, d + sg)] = (np.linspace(1, 0, sg, dtype=np.float32) ** 1.6)[:max(0, min(W, d + sg) - xa)] * .70
    base = (base * (1 - som[None, :, None])).astype(np.uint8)
    pl = min(W, max(0, d - rl))
    if pl > 0:
        base[:, :pl] = vista[:, W - pl:]
        cu = min(pl, int(.14 * u))
        base[:, pl - cu:pl] = (base[:, pl - cu:pl] * (1 - .40 * np.linspace(0, 1, cu, dtype=np.float32) ** 2)[None, :, None]).astype(np.uint8)
    xs = np.arange(max(0, d - rl), min(W, d))
    if len(xs):
        q = (xs - (d - rl)) / float(rl)
        lz = .30 + .42 * np.sin(np.clip(q * 1.12, 0, 1) * math.pi) ** .8 - .22 * np.clip(q - .82, 0, 1) / .18
        base[:, xs] = np.clip(_memo(("rev2", H, pap), lambda: _papel(240, H, pap, 43, 8, 0))[:, (q * 200).astype(int)] * lz[None, :, None], 0, 255).astype(np.uint8)
    return base


# ----------------------------------------------------------------------------- cierre
def pc_cierre(R, s, i, k):
    """Cierre sobrio: marca chica en negro, una línea debajo y silencio. Con quema / quema_sale entra y sale quemando película."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    dur, qn, qs = s["dur"], s.get("quema", 0), s.get("quema_sale", 0)
    col, fon = s.get("color", "#efe6d4"), s.get("fondo", "#060505")
    f = _fondo_luz(W, H, fon, _mz(fon, s.get("luz", "#5a4636"), .30), .5, .47, .8, .55)
    if s.get("src"):                                          # opcional: la toma sigue viva, casi apagada, detrás de la marca
        im = _toma(R, s["src"], s.get("in", 0) + i / float(R.fps) * s.get("velocidad", 1.0), W, H, s.get("zoom", 1.0) * (1 + .03 * i / float(dur)), s.get("foco", [.5, .5]))
        f = cv2.convertScaleAbs(im, alpha=PE.lerp(s.get("toma_luz", .30), s.get("toma_luz_fin", .10), PE.EASE["inout"](PE.clamp(i / float(dur * .7)))))
    al = s.get("alto", .044 if not v else .060)
    y = s.get("y", .47 if not v else .44)
    cap = f.copy() if i < qn + 3 else f
    yb, ah = _titulo(cap, {"texto": s.get("marca", "TU MARCA"), "fuente": s.get("fuente"), "alto": al, "color": col, "tr": s.get("tr", .10), "corta": s.get("corta"), "abre": s.get("abre", .010), "sombra": 0,
                           "ancho": s.get("ancho", .70 if not v else .80)}, i, W, H, W * .5, H * y, True)
    fa = s.get("falla", 2)
    if qn <= i < qn + fa:                                     # dos o tres cuadros de imagen mal enganchada, no más
        r = _rng("reb", k, i)
        ya, yf = int(H * y - .16 * u), int(H * y + .16 * u)
        while ya < yf:
            h = int(r.uniform(.010, .045) * u) + 1
            cap[ya:min(yf, ya + h)] = np.roll(cap[ya:min(yf, ya + h)], int(r.uniform(-1, 1) * .050 * W * (1 - (i - qn) / float(fa))), axis=1)
            ya += h
    f = cap
    wt = _ft(s.get("fuente_texto"), "sans")
    t0 = s.get("bloque_en", qn + 7)
    if s.get("lema"):
        a2 = s.get("alto_lema", .0260 if not v else .0340) * u
        _frase(f, s["lema"], i - t0, W, H, W * .5, yb + ah * s.get("lema_sep", 1.05) + a2 / 2, a2, wt, _mz(col, fon, .14), W * (.62 if not v else .80), "c", .02, cada=1, entra=8, sombra=0)
    if s.get("aliado"):
        a3 = s.get("alto_aliado", .0125 if not v else .0190) * u
        el = _e(i, t0 + 8, 12)
        _tx(f, s["aliado"], W * .5, H * (.885 if not v else .715), _px_cap(wt, a3), wt, _mz(col, fon, .42), .10, W * .8, "c", el)
    if i < qn:
        f = _quemado(f, .82 * (1 - i / float(qn)), "#ffe2b8", seed=1)
    if qs and i >= dur - qs:
        f = _quemado(f, (i - (dur - qs) + 1) / float(qs), "#ffe2b8", seed=2)
    return f


# ----------------------------------------------------------------------------- revelado desde negro
def pc_revelado(R, s, i, k):
    """Un objeto rectangular (caja, libro, estuche) gira despacio en negro total: primero se adivina el canto, luego la luz recorre la cara."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    x0, y0, x1, y1 = _seg(W, H)
    t = i / float(max(1, s["dur"] - 1))
    asp = s.get("aspecto", 1.42)
    oh = s.get("alto_objeto", .60 if not v else .40) * H; ow = oh / asp
    if ow > .60 * W:
        ow = .60 * W; oh = ow * asp
    cx, cy = s.get("x", .5) * W, s.get("y", .5 if not v else .43) * H
    col, ac = s.get("color", "#d9c7a6"), s.get("acento", "#ffe9c9")
    tw = 700; th = int(tw * asp)

    def cara():
        if s.get("src"):
            return cv2.resize(_toma(R, s["src"], s.get("in", 0), tw, th, 1.0, s.get("foco", [.5, .5])), (tw, th))
        c = _papel(tw, th, col, 15, 9, .06)                   # caja impresa a una tinta: filete, título y una línea
        w, w2, tin = _ft(s.get("fuente"), "bodoni"), _ft(s.get("fuente_texto"), "sans"), s.get("tinta", "#1b1512")
        g = int(tw * .060)
        _marco(c, g, g, tw - g, th - g, max(2, tw // 300), tin, .9)
        _marco(c, g * 1.35, g * 1.35, tw - g * 1.35, th - g * 1.35, 1, tin, .8)
        ls = str(s.get("titulo", "TU|SERIE")).split("|")
        al = min(tw * .150, tw * .70 / max(.1, max(_anc(l, _px_cap(w, 100), w, .02) for l in ls) / 100.0))
        for q, l in enumerate(ls):
            _tx(c, l, tw / 2.0, th * .40 + (q - (len(ls) - 1) / 2.0) * al * 1.42, _px_cap(w, al), w, tin, .02, None, "c")
        if s.get("arriba"):
            _tx(c, s["arriba"], tw / 2.0, th * .135, _px_cap(w2, tw * .021), w2, tin, .12, tw * .76, "c")
        if s.get("sub"):
            _tx(c, s["sub"], tw / 2.0, th * .40 + len(ls) * al * .72 + tw * .070, _px_cap(CURS, tw * .034), CURS, tin, 0, tw * .74, "c")
        if s.get("pie"):
            _tx(c, s["pie"], tw / 2.0, th * .868, _px_cap(w2, tw * .019), w2, tin, .10, tw * .76, "c")
        _caja(c, tw * .5 - tw * .10, th * .66, tw * .5 + tw * .10, th * .66 + max(2, tw // 260), 0, s.get("acento_tinta", "#8a2a1f"))
        return c
    fr = _memo(("rv2", tw, th, s.get("src"), s.get("in"), s.get("titulo"), s.get("sub"), s.get("arriba"), s.get("pie"), col, s.get("tinta"), s.get("fuente")), cara)

    def canto(w_, h_, vert):
        if s.get("lomo"):
            return _papel(w_, h_, s["lomo"], 20 + vert, 6, 0)
        p = _papel(w_, h_, _mz(col, (0, 0, 0), .10), 19, 6, 0)
        if vert and s.get("titulo"):                          # el lomo lleva el título de lado
            w = _ft(s.get("fuente"), "bodoni")
            z = np.repeat(np.repeat(p[:1, :1], w_, 0), h_, 1).copy()
            _tx(z, str(s["titulo"]).replace("|", " "), h_ / 2.0, w_ / 2.0, _px_cap(w, w_ * .26), w, s.get("tinta", "#1b1512"), .06, h_ * .8, "c")
            m = cv2.rotate(z, cv2.ROTATE_90_CLOCKWISE)
            p = cv2.addWeighted(p, .35, m, .65, 0)
        return p
    lado, tapa = _memo(("cn2", 1, s.get("titulo"), col, s.get("lomo")), lambda: canto(130, 900, True)), _memo(("cn2", 0, s.get("titulo"), col, s.get("lomo")), lambda: canto(700, 130, False))
    g0, g1 = s.get("giro", [-78, -20])
    ry = PE.lerp(g0, g1, PE.EASE["inout"](t) * .72 + PE.EASE["out"](t) * .28)
    en = s.get("luz_en", 6)
    luz = PE.EASE["inout"](PE.clamp((i - en) / float(s.get("luz", 34))))
    f = _fondo_luz(W, H, "#040303", _mz("#060505", s.get("fondo_luz", "#5b4330"), .55), cx / W, cy / H, .85, .50)
    f = cv2.convertScaleAbs(f, alpha=.12 + .88 * luz)
    gr = s.get("grosor", .20) * ow
    foc = 1.55 * max(W, H) * (1.0 if not v else .62)
    b = PE.lerp(-.35, 1.45, PE.clamp((i - en - s.get("luz", 34) * .30) / float(s.get("brillo", 40))))
    q = _caja3d(f, cx, cy + math.sin(i * .05) * .004 * u, ow, oh, gr, (3, ry, s.get("inclina", 0)), {"frente": fr, "lado": lado[:, ::-1] if ry < 0 else lado, "tapa": tapa}, foc, .02 + .94 * luz, b if -.3 < b < 1.35 else None)
    yb = int(min(H - 2, q[:, 1].max() + .010 * u))            # piso de charol
    hh = min(int(.16 * H), H - yb, yb)
    if hh > 8:
        ref = cv2.GaussianBlur(cv2.flip(f[yb - hh:yb], 0), (0, 0), max(1, .006 * u))
        g = (np.linspace(.26, 0, hh, dtype=np.float32) ** 1.3)[:, None, None]
        f[yb:yb + hh] = np.clip(f[yb:yb + hh] * (1 - g) + ref * g * 1.4, 0, 255).astype(np.uint8)
    if s.get("trazo", True):                                  # un hilo de luz recorre el canto antes de que se vea la cara
        per = np.concatenate([np.linspace(q[j], q[(j + 1) % 4], 60, endpoint=False) for j in range(4)])
        n = len(per)
        a = i * s.get("vel", 5) * n / 160.0
        am = 1 - .75 * luz
        glow = np.zeros((H // 2, W // 2), np.uint8)
        cola = int(n * .30)
        for j in range(cola, 0, -2):
            p0, p1 = per[int(a - j) % n], per[int(a - j + 2) % n]
            if np.linalg.norm(p1 - p0) < .2 * u:
                cv2.line(glow, tuple(np.int32(p0 * 8)), tuple(np.int32(p1 * 8)), int(230 * am * (1 - j / float(cola)) ** 1.6), max(1, int(.0014 * u)), cv2.LINE_AA, 4)
        hal = cv2.GaussianBlur(cv2.resize(glow, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(1, .012 * u / 8))
        gl = cv2.resize(cv2.add(glow, cv2.resize(cv2.convertScaleAbs(hal, alpha=1.8), (W // 2, H // 2), interpolation=cv2.INTER_LINEAR)), (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(gl, alpha=c / 255.0) for c in _bgr(ac)]))
    ws = list(s.get("palabras", []))[:6]                      # palabras chicas con una línea fina, a los lados o arriba y abajo
    w = _ft(s.get("fuente_texto"), "sans")
    al = s.get("alto", .0215 if not v else .0300) * u
    fil = int(math.ceil(len(ws) / 2.0))
    bx0, bx1, by0, by1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    for j, w_ in enumerate(ws):
        t0 = s.get("palabras_en", 26) + j * s.get("cada", 7)
        if i < t0:
            continue
        e = _e(i, t0, 9)
        izq, r_ = j % 2 == 0, j // 2
        if not v:
            y = cy + (r_ - (fil - 1) / 2.0) * min(.24 * H, .56 * H / max(1, fil - .4)) + (.030 if not izq else -.030) * H
            ex = bx0 - .030 * u if izq else bx1 + .030 * u
            tx = min(ex - .12 * u, .315 * W) if izq else max(ex + .12 * u, .685 * W)
            _tx(f, w_, tx, y, _px_cap(w, al), w, "#efe6d4", -.01, tx - x0 if izq else x1 - tx, "r" if izq else "l", e * .95)
            xa = tx + .016 * u * (1 if izq else -1)
            xb = PE.lerp(xa, ex, e)
            _caja(f, min(xa, xb), y, max(xa, xb), y + 1, 0, "#efe6d4", .45 * e)
        else:
            arriba = r_ % 2 == 0
            _tx(f, w_, W * (.29 if izq else .71), (y0 + .020 * H if arriba else y1 - .010 * H) + (0 if izq else .026 * H) * (1 if arriba else -1), _px_cap(w, al), w, "#efe6d4", -.01, .42 * W, "c", e * .95)
    return f


# ----------------------------------------------------------------------------- lámina con impresos
def _ventana(W, H, luz=1.06):
    """Mapa de luz de ventana: entra de lado, deja la otra orilla en penumbra y cruza una sombra blanda de persiana."""
    v = PE.fmt(W, H) != "h"

    def hace():
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        x_, y_ = xx * 8 / W, yy * 8 / H
        d = np.hypot((x_ - .36) * (1.25 if not v else 1.0), (y_ - .36) * (1.0 if not v else 1.3))
        l = np.clip(1.04 - .90 * d ** 1.25, .10, 1)
        ban = .5 + .5 * np.tanh(np.sin((x_ * .86 + y_ * .50) * 9.4 + .6) * 2.2)
        l = l * (.80 + .20 * ban)
        return cv2.merge([np.clip(cv2.resize(l * luz, (W, H), interpolation=cv2.INTER_CUBIC) * 255 * c, 0, 255).astype(np.uint8) for c in (.86, .95, 1.0)])
    return _memo(("hlu", W, H, luz), hace)


def pc_cartel(R, s, i, k):
    """tiras: n → el cartel de la serie llega en tiras. Sin tiras: lámina de papel donde las fotos caen una por una, a dos tintas, y al final se imprime el título."""
    if s.get("tiras"):
        return _cartel_tiras(R, s, i)
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fps = float(R.fps)
    pap, tin = s.get("papel", "#cdbfa5"), s.get("tinta", "#17120f")
    wt, w2 = _ft(s.get("fuente"), "bodoni"), _ft(s.get("fuente_texto"), "sans")
    f = _memo(("lam", W, H, pap), lambda: _papel(W, H, pap, 61, 9, .05)).copy()
    mx, gp = (.066 if not v else .085) * W, (.018 if not v else .024) * u
    ims = list(s.get("imagenes", []))[:4]
    n = max(1, len(ims)); col = n if not v or n < 2 else 2; fil = int(math.ceil(n / float(col)))
    pw = (W - 2 * mx - gp * (col - 1)) / col
    ph = pw * s.get("aspecto", 1.26 if not v else 1.20)
    yc = (.078 if not v else .095) * H
    a2, e = (.0125 if not v else .0185) * u, _e(i, 0, 14, "inout")
    _tx(f, s.get("marca", "TU SERIE"), mx, yc, _px_cap(w2, a2), w2, tin, .12, None, "l", _e(i, 1, 8))
    _tx(f, s.get("pie", "LÁMINA 1"), W - mx, yc, _px_cap(w2, a2), w2, tin, .12, None, "r", _e(i, 4, 8))
    _caja(f, mx, yc + a2 * 1.9, mx + (W - 2 * mx) * e, yc + a2 * 1.9 + max(1, .0014 * u), 0, tin, .8)
    y0 = yc + a2 * 1.9 + (.030 if not v else .024) * H
    r = _rng("lam", n)
    cada, ini = s.get("cada", 5), s.get("inicio", 3)
    focos = s.get("focos") or [[.5, .5]] * n
    for q, src in enumerate(ims):
        lo = i - ini - q * cada
        if lo < 0:
            continue
        e = PE.EASE["out_expo"](PE.clamp((lo + 1) / 12.0))
        src, t0 = _src(src, s.get("in", 0))
        im = _tinta_impresa(_toma(R, src, t0 + i / fps, int(pw), int(ph), 1.06 - .05 * PE.clamp(i / float(s["dur"])), focos[q]), pap, tin, 7 + q, s.get("contraste", 1.3), .20, s.get("brillo", 1.35))
        cx, cy = mx + pw / 2 + (q % col) * (pw + gp), y0 + ph / 2 + (q // col) * (ph + gp)
        qd = _rect_q(cx, cy - (1 - e) * .20 * H, pw, ph, r.uniform(-.55, .55) + (1 - e) * (7 if q % 2 else -7), 1 + .07 * (1 - e))
        _sombra_q(f, qd, (.008 + .030 * (1 - e)) * u, .42, .002 * u, (.005 + .030 * (1 - e)) * u)
        _pega_q(f, im, qd, 1.0, PE.clamp((lo + 1) / 3.0))
    te = s.get("titulo_en", ini + n * cada + 4)
    if s.get("titulo") and i >= te:
        yb = y0 + fil * ph + (fil - 1) * gp
        al = s.get("alto", .074 if not v else .078) * u
        _frase(f, s["titulo"], i - te, W, H, mx, yb + (H * (1 - (.055 if not v else .115)) - yb) * .5, al, wt, tin, W - 2 * mx, "l", -.012, _ft(s.get("fuente_clave"), "cursiva"), 1.06, cada=3, entra=4, sombra=0, lh=1.45)
    f = cv2.multiply(f, _ventana(W, H, s.get("luz", 1.10)), scale=1 / 255.0)
    return f


# ----------------------------------------------------------------------------- diagonal con variantes
def pc_diagonal(R, s, i, k):
    """La toma ocupa un lado de una diagonal y el dato el otro; cada variante entra barriendo el corte con un filo de luz."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fps = float(R.fps)
    var = s["variantes"]                                      # [{"src":…, "titulo":…, "detalle":…, "foco":[x, y], "in":0}]
    cada = s.get("cada", 30)
    n = min(len(var) - 1, i // cada)
    lo = i - n * cada
    c0, c1 = s.get("corte", [.545, .405] if not v else [.615, .535])
    fon = s.get("fondo", "#0b0908")
    bw, bh = (int(W * (1 - min(c0, c1)) + 4), H) if not v else (W, int(H * max(c0, c1) + 4))
    ox, oy = (W - bw, 0) if not v else (0, 0)

    def toma(q, lc):
        d = var[q]
        im = _toma(R, d["src"], d.get("in", 0) + lc / fps, bw, bh, d.get("zoom", 1.0) * (1.07 - .06 * PE.EASE["out"](PE.clamp(lc / float(cada)))), d.get("foco", [.5, .5]))
        return PE.grade(im, d["look"]) if d.get("look") else im

    def pol(d):                                               # d corre el corte hacia fuera del cuadro
        return np.float32([[c0 * W + d, 0], [W + d + 9, 0], [W + d + 9, H], [c1 * W + d, H]]) if not v else np.float32([[0, c0 * H - d], [W, c1 * H - d], [W, -d - 9], [0, -d - 9]])
    a = toma(n, lo)
    q = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (max(2, bw // 16), max(2, bh // 16)), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)
    f = cv2.addWeighted(q, s.get("reflejo", .16), _lleno(W, H, fon), .85, 0)       # el lado del texto no es negro plano: respira con la toma

    def pega(im, d):
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(np.round(pol(d) * 16))], 255, cv2.LINE_AA, 4)
        _mezcla(f[oy:oy + bh, ox:ox + bw], im, m[oy:oy + bh, ox:ox + bw])
    e = PE.EASE["out_expo"](PE.clamp((lo + 1) / float(s.get("barre", 14))))
    rec = (1 - e) * (W if not v else H) * .72
    if n and e < .999:
        pega(toma(n - 1, cada + lo), 0)
    pega(a, rec)
    p = pol(rec)
    b0, b1 = (p[0], p[3]) if not v else (p[0], p[1])
    cv2.line(f, tuple(np.int32(b0 * 16)), tuple(np.int32(b1 * 16)), _mz(s.get("filo", "#efe0c4"), fon, .35), max(1, int(round(.0012 * u))), cv2.LINE_AA, 4)
    z = (lo - 1) / float(s.get("filo_dura", 15))
    if 0 <= z <= 1.46:
        _filo(f, b0, b1, z, s.get("filo", "#ffe7c0"), u)
    d = var[n]
    wt, w2, tin = _ft(s.get("fuente"), "bodoni"), _ft(s.get("fuente_texto"), "sans"), s.get("tinta", "#efe6d4")
    al, a2 = s.get("alto", .064 if not v else .070) * u, s.get("alto_texto", .0195 if not v else .0285) * u
    x, y, an = s.get("x", .070 if not v else .085) * W, s.get("y", .5 if not v else .715) * H, s.get("ancho", .315 if not v else .80) * W
    if s.get("indice", True):
        _tx(f, "%d / %d" % (n + 1, len(var)), x, y - al * 1.75, _px_cap(w2, a2 * .80), w2, _mz(tin, fon, .42), .06)
    hh, _ = _frase(f, d.get("titulo", (d.get("lineas") or ["Uno"])[0]), lo - 2, W, H, x, y, al, wt, tin, an, "l", -.012, _ft(s.get("fuente_clave"), "cursiva"), 1.05, cada=2, entra=4, sombra=0, lh=1.42)
    det = d.get("detalle", " · ".join((d.get("lineas") or [""])[1:]))
    if det:
        _frase(f, det, lo - 7, W, H, x, y + hh / 2 + a2 * 1.6, a2, w2, _mz(tin, fon, .16), an, "l", 0, cada=1, entra=5, sombra=0)
    return f


# ----------------------------------------------------------------------------- tarjeta sobre la mesa
def pc_tarjeta(R, s, i, k):
    """Una tarjeta impresa, quieta, sobre una toma fuera de foco. Lo único que cambia es la palabra, y cambia con un corte."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    t = i / float(max(1, s["dur"] - 1))
    tar, tin, ac = s.get("tarjeta", "#d8cbb0"), s.get("tinta", "#17120f"), s.get("acento", "#7c2a20")
    if s.get("src"):
        im = _toma(R, s["src"], s.get("in", 0) + i / float(R.fps) * .6, W, H, s.get("zoom", 1.25), s.get("foco", [.5, .5]))
        q = cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(1, .016 * u / 8))
        f = cv2.convertScaleAbs(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), alpha=s.get("fondo_luz", .62))
    else:
        f = _fondo_luz(W, H, s.get("fondo", "#0b0908"), "#4a3526", .5, .42, .8, .6)
    cw, ch = [int(z) for z in (((.98 * u, .60 * u) if not v else (.80 * W, .98 * W)))]
    wt, w2, wc = _ft(s.get("fuente"), "bodoni"), _ft(s.get("fuente_texto"), "sans"), _ft(s.get("fuente_clave"), "cursiva")

    def base():
        c = _papel(cw, ch, tar, 71, 8, .05)
        g = int(.045 * cw)
        _marco(c, g, g, cw - g, ch - g, max(1, cw // 520), tin, .8)
        _tx(c, s.get("linea", "Su próxima cita:"), cw / 2.0, ch * (.235 if not v else .285), _px_cap(wc, cw * (.026 if not v else .036)), wc, tin, 0, cw * .8, "c")
        if s.get("pie"):
            _tx(c, s["pie"], cw / 2.0, ch * (.835 if not v else .815), _px_cap(w2, cw * (.0135 if not v else .020)), w2, tin, .14, cw * .8, "c")
        return c
    c = _memo(("tj2", cw, ch, tar, tin, s.get("linea"), s.get("pie"), s.get("fuente")), base).copy()
    ps, cada, fin = s.get("palabras", ["HOY"]), s.get("cada", 16), 6
    n = min(len(ps) - 1, i // cada)
    lo = i - n * cada
    al = cw * s.get("alto", .088 if not v else .105)
    al *= min(1.0, .74 * cw / max(1.0, max(_anc(p, _px_cap(wt, al), wt, .05) for p in ps)))
    m, pad, bs = _pal(ps[n], _px_cap(wt, al), wt, .05)
    m = cv2.copyMakeBorder(m, int(al * .3), int(al * .3), int(al * .4), int(al * .4), cv2.BORDER_CONSTANT, value=0)
    x, y = cw / 2.0 - m.shape[1] / 2.0, ch * (.545 if not v else .55) + al / 2 - bs - int(al * .3)
    ult = n == len(ps) - 1
    e = 0 if ult or lo < cada - fin else (lo - cada + fin + 1) / float(fin)
    cl = s.get("color_ultima", ac) if ult and len(ps) > 1 else tin
    if e > 0:
        up, dn = _corta(np.roll(m, int(m.shape[0] / 2 - (bs + al * .3 - al / 2)), 0), PE.EASE["in"](e), math.radians(-3.5), al * .42, max(1.2, al * .02))
        y2 = y - int(m.shape[0] / 2 - (bs + al * .3 - al / 2))
        for z in (up, dn):
            _pon8(c, x, y2, z, cl, 1 - PE.clamp((e - .55) / .45))
    else:
        _pon8(c, x, y, m, cl, PE.clamp((lo + 1) / 2.0) if n else 1.0)
    q = _rect_q(W * .5, H * (.5 if not v else .47), cw, ch, s.get("giro", -2.4) + .8 * t, 1.0 + .05 * t)
    _sombra_q(f, q, .060 * u, .62, .012 * u, .046 * u)
    _sombra_q(f, q, .012 * u, .45, .003 * u, .010 * u)
    _pega_q(f, c, q)
    return cv2.multiply(f, _ventana(W, H, s.get("luz", 1.12)), scale=1 / 255.0)


# ----------------------------------------------------------------------------- lámina en zigzag
def pc_zigzag(R, s, i, k):
    """Pasos que alternan arriba y abajo (o izquierda y derecha), unidos por un hilo que se traza; cada toma se abre como persiana."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fps, it = float(R.fps), s["items"][:5]                    # [{"src":…, "titulo":…, "texto":…, "foco":[x, y]}]
    n, fon, tin = len(it), s.get("fondo", "#0b0908"), s.get("tinta", "#efe6d4")
    f = _fondo_luz(W, H, fon, _mz(fon, s.get("luz", "#6a4a34"), .40), .42, .40, .7, .7).copy()
    wt, w2, wc = _ft(s.get("fuente"), "bodoni"), _ft(s.get("fuente_texto"), "sans"), _ft(s.get("fuente_clave"), "cursiva")
    cada, ini = s.get("cada", 14), s.get("inicio", 2)
    al, a2 = s.get("alto", .046 if not v else .052) * u, s.get("alto_texto", .0180 if not v else .0260) * u
    caj = []
    if not v:
        mx, gp = .070 * W, .050 * W
        cw = (W - 2 * mx - gp * (n - 1)) / n; ch = s.get("alto_foto", .555) * H
        for q in range(n):
            xa = mx + q * (cw + gp)
            caj.append((xa, .085 * H if q % 2 == 0 else H * .915 - ch, cw, ch, xa, (.085 * H + ch + .050 * H + al / 2) if q % 2 == 0 else .085 * H + al / 2, cw))
    else:
        x0, y0, x1, y1 = _seg(W, H)
        ya, yb = .075 * H, .845 * H
        gp = .022 * H; ch = (yb - ya - gp * (n - 1)) / n; cw = .475 * W
        for q in range(n):
            iz = q % 2 == 0
            y = ya + q * (ch + gp)
            caj.append((0 if iz else W - cw, y, cw, ch, cw + .055 * W if iz else .085 * W, y + ch * .40, W - cw - .055 * W - .085 * W))
    pts = np.float32([[x + w / 2, y + h / 2] for x, y, w, h, *_ in caj])          # el hilo va de centro a centro, por detrás de las tomas
    pr = (i - ini) / float(cada)
    for q in range(n - 1):
        e = PE.EASE["inout"](PE.clamp((pr - q - .25) / .75))
        if e > 0:
            b = pts[q] + (pts[q + 1] - pts[q]) * e
            cv2.line(f, tuple(np.int32(pts[q] * 16)), tuple(np.int32(b * 16)), _mz(fon, tin, .55), max(1, int(round(.0016 * u))), cv2.LINE_AA, 4)
    for q, d in enumerate(it):
        lo = i - ini - q * cada
        if lo < 0:
            continue
        x, y, w, h, tx, ty, tw = caj[q]
        x, y, w, h = int(round(x)), int(round(y)), int(round(w)), int(round(h))
        e = PE.EASE["out_expo"](PE.clamp((lo + 1) / 13.0))
        im = _toma(R, d["src"], d.get("in", 0) + i / fps, w, h, d.get("zoom", 1.0) * (1.16 - .14 * e), d.get("foco", [.5, .5]))
        if d.get("look"):
            im = PE.grade(im, d["look"])
        if not v:                                             # se abre desde la orilla que toca el borde del cuadro
            hh = max(1, int(h * e))
            a, b = (0, hh) if q % 2 == 0 else (h - hh, h)
            f[y + a:y + b, x:x + w] = im[a:b]
        else:
            ww = max(1, int(w * e))
            a, b = (0, ww) if q % 2 == 0 else (w - ww, w)
            z = f[y:y + h, x + a:x + b]
            z[:] = im[:z.shape[0], a:a + z.shape[1]]
        num, tit = _numera(d.get("titulo", ""))
        xt = tx
        if num:
            _tx(f, num, tx, ty, _px_cap(w2, a2), w2, s.get("acento", "#c79a5e"), 0, None, "l", _e(i, ini + q * cada + 4, 6))
            xt = tx + a2 * 1.9
        hh, _ = _frase(f, tit, lo - 5, W, H, xt, ty, al, wt, tin, tw - (xt - tx), "l", -.012, wc, 1.05, cada=2, entra=4, sombra=0, lh=1.42)
        if d.get("texto"):
            nl = len(_maqueta(d["texto"], _px_cap(w2, a2), w2, tw - (xt - tx), 0, wc, 1.0)[0])
            _frase(f, d["texto"], lo - 9, W, H, xt, ty + hh / 2 + a2 * (1.35 + .925 * nl), a2, w2, _mz(tin, fon, .20), tw - (xt - tx), "l", 0, cada=1, entra=5, sombra=0, lh=1.85)
    return f


def _numera(t):
    """Separa el número del título: «1. El río» → ("1", "El río")."""
    p = str(t).split(None, 1)
    if len(p) == 2 and p[0].rstrip(".)").isdigit():
        return p[0].rstrip(".)"), p[1]
    return "", str(t)


# ----------------------------------------------------------------------------- pantalla partida
def pc_partida(R, s, i, k):
    """Media pantalla cambia de toma a golpes y la otra media deja que la frase se junte palabra por palabra."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    srcs, rota = s["srcs"], s.get("rota", 12)
    q, lr = (i // rota) % len(srcs), i % rota
    p = s.get("parte", .56 if not v else .585)
    vw, vh = (int(W * p), H) if not v else (W, int(H * p))
    der = s.get("lado", "izq") == "der"
    fon, tin = s.get("fondo", "#0b0908"), s.get("tinta", "#efe6d4")
    src, t0 = _src(srcs[q], s.get("in", 0))
    fo = (s.get("focos") or [[.5, .5]] * len(srcs))[q]
    vid = _toma(R, src, t0 + lr / float(R.fps), vw, vh, 1.07 - .05 * PE.EASE["out"]((lr + 1) / float(rota)), fo)
    f = _fondo_luz(W, H, fon, _mz(fon, s.get("luz", "#6a4a34"), .34), (.30 if der else .78) if not v else .5, .5 if not v else .80, .7, .5).copy()
    xa = (W - vw if der else 0) if not v else 0
    f[0:vh, xa:xa + vw] = vid
    lin = _mz(fon, tin, .5)
    if not v:
        xl = xa if der else vw
        cv2.line(f, (xl, 0), (xl, H), lin, max(1, int(round(.0012 * u))))
    else:
        cv2.line(f, (0, vh), (W, vh), lin, max(1, int(round(.0012 * u))))
    ws = s.get("texto") or " ".join(s.get("palabras", []))
    al = s.get("alto", .036 if not v else .046) * u
    mg = .055 * W if not v else .085 * W
    x = (mg if der else vw + mg) if not v else mg
    y = s.get("y", .5 if not v else (1 + p) / 2 - .045) * H
    _frase(f, ws, i - s.get("inicio", 3), W, H, x, y, al, _ft(s.get("fuente"), "sans"), tin, (W - vw - 2 * mg) if not v else W - 2 * mg, "l", -.012, _ft(s.get("fuente_clave"), "cursiva"), cada=s.get("cada", 6), entra=4, sombra=0, lh=1.75, tiempos=s.get("tiempos"))
    return f


# ----------------------------------------------------------------------------- emblemas de luz
def _curva(p, cerrada=False, n=3):
    """Suaviza una línea quebrada (Chaikin)."""
    p = np.float32(p)
    for _ in range(n):
        a = np.concatenate([p, p[:1]]) if cerrada else p
        q = np.stack([a[:-1] * .75 + a[1:] * .25, a[:-1] * .25 + a[1:] * .75], 1).reshape(-1, 2)
        p = q if cerrada else np.concatenate([p[:1], q[1:-1], p[-1:]])
    return np.concatenate([p, p[:1]]) if cerrada else p


def _aro(x, y, r, n=40, a0=0.0):
    a = np.linspace(a0, a0 + 2 * math.pi, n)
    return np.float32(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1))


ICONOS = {                                                    # trazos en un cuadro de 0 a 1; cada uno se dibuja a la vez
    "navaja": lambda: [_curva([[.545, .560], [.470, .665], [.200, .905], [.090, .930], [.065, .850], [.160, .770], [.460, .560]], True), _curva([[.500, .640], [.520, .520], [.600, .420], [.900, .095], [.985, .150], [.960, .270], [.660, .560], [.580, .590]], True, 2), np.float32([[.640, .520], [.930, .215]]), _aro(.515, .595, .020, 20)],
    "tijera": lambda: [_aro(.285, .800, .125, a0=-.9), _aro(.715, .800, .125, a0=-2.2), _curva([[.350, .690], [.480, .470], [.655, .060], [.560, .420], [.420, .715]], False, 2), _curva([[.650, .690], [.520, .470], [.345, .060], [.440, .420], [.580, .715]], False, 2), _aro(.5, .500, .022, 20)],
    "peine": lambda: [np.float32([[.070, .400], [.930, .400], [.930, .300], [.900, .270], [.100, .270], [.070, .300], [.070, .400]]), np.float32([z for q in range(16) for z in ([.085 + q * .0553, .400], [.095 + q * .0553, .690 - .06 * (q in (0, 15))], [.115 + q * .0553, .690 - .06 * (q in (0, 15))], [.125 + q * .0553, .400])])],
}


def pc_emblemas(R, s, i, k):
    """Un ícono de línea se traza con una cabeza de luz sobre una toma casi apagada; al irse, la cola se lo come y entra el siguiente."""
    W, H = R.W, R.H
    u, v = PE.corto(W, H), PE.fmt(W, H) != "h"
    fo, cada = s.get("formas", ["navaja", "tijera", "peine"]), s.get("cada", 30)
    n = min(len(fo) - 1, i // cada)
    lo = i - n * cada
    col, cx, cy = s.get("color", "#ffdca6"), W * s.get("x", .5), H * s.get("y", .47 if not v else .44)
    if s.get("src"):
        src, t0 = _src(s["src"], s.get("in", 0))
        im = _toma(R, src, t0 + i / float(R.fps), W, H, s.get("zoom", 1.05), s.get("foco", [.5, .5]))
        f = cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), max(.6, s.get("desenfoque", .006) * u)), alpha=s.get("toma_luz", .36))
    else:
        f = _fondo_luz(W, H, s.get("fondo", "#0b0908"), "#4a3526", cx / W, cy / H, .8, .5).copy()
    lado = s.get("lado", .36 if not v else .58) * u
    tz, sale = s.get("traza", 16), s.get("borra", 8)
    e = PE.EASE["inout"](PE.clamp((lo + 1) / float(tz)))
    ult = n == len(fo) - 1 and not s.get("cierra", False)
    b = 0 if ult else PE.EASE["in"](PE.clamp((lo - cada + sale + 1) / float(sale)))
    tr = ICONOS[fo[n]]() if fo[n] in ICONOS else [np.float32(FORMAS.get(fo[n], FORMAS["hexagono"])() + FORMAS.get(fo[n], FORMAS["hexagono"])()[:1])]
    lay = np.zeros((H, W), np.uint8)
    g = max(1, int(round(s.get("grosor", .0030) * u)))
    cab = []
    for p in tr:
        p = (p - .5) * lado + (cx, cy)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        a, z = d[-1] * b, d[-1] * e
        if z - a < 1:
            continue
        t = np.r_[a, d[(d > a) & (d < z)], z]
        pl = np.stack([np.interp(t, d, p[:, j]) for j in (0, 1)], 1)
        cv2.polylines(lay, [np.int32(np.round(pl * 16))], False, 255, g, cv2.LINE_AA, 4)
        if e < 1:
            cab.append(pl[-1])
    m = int(lado * .5 + .16 * u)
    xa, ya, xb, yb = max(0, int(cx - m)), max(0, int(cy - m)), min(W, int(cx + m)), min(H, int(cy + m))
    z = lay[ya:yb, xa:xb]
    sm = cv2.resize(z, (max(1, z.shape[1] // 6), max(1, z.shape[0] // 6)), interpolation=cv2.INTER_AREA)
    for c in cab:
        cv2.circle(sm, (int((c[0] - xa) / 6), int((c[1] - ya) / 6)), max(1, int(.007 * u / 6)), 255, -1, cv2.LINE_AA)
    par = 1 + .06 * math.sin(i * .9) + .04 * math.sin(i * 2.3)      # respira como un filamento, casi nada
    hal = cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), max(1, .007 * u / 6)), 1.5 * par, cv2.GaussianBlur(sm, (0, 0), max(1, .034 * u / 6)), 1.9 * par, 0)
    hal = cv2.resize(hal, (z.shape[1], z.shape[0]), interpolation=cv2.INTER_CUBIC)
    c = _bgr(col); cal = _bgr(s.get("halo", "#e8893a"))
    f[ya:yb, xa:xb] = cv2.add(f[ya:yb, xa:xb], cv2.merge([cv2.convertScaleAbs(hal, alpha=q / 255.0 * .62) for q in cal]))
    _mezcla(f[ya:yb, xa:xb], _mz(c, (255, 255, 255), .35), z)
    rot = s.get("rotulos", [])
    if n < len(rot):
        w2 = _ft(s.get("fuente_texto"), "sans")
        _frase(f, rot[n], lo - int(tz * .55), W, H, cx, cy + lado * .5 + (.060 if not v else .085) * u, s.get("alto", .0220 if not v else .0320) * u, w2, s.get("tinta", "#efe6d4"), .8 * W, "c", 0, _ft(s.get("fuente_clave"), "cursiva"), cada=2, entra=5, sombra=0, a=1 - b)
    return f


SHOTS = {"pc_objeto3d": pc_objeto3d, "pc_cartel": pc_cartel, "pc_diagonal": pc_diagonal, "pc_tarjeta": pc_tarjeta, "pc_zigzag": pc_zigzag,
         "pc_partida": pc_partida, "pc_cierre": pc_cierre, "pc_revelado": pc_revelado, "pc_apertura": pc_apertura, "pc_emblemas": pc_emblemas,
         "pc_muro": pc_muro, "pc_triptico": pc_triptico, "pc_hoja": pc_hoja, "pc_matchcut": pc_matchcut}
GFX = {"pc_titulo": pc_titulo, "pc_frase": pc_frase}
TRANS = {}
POST = {}
