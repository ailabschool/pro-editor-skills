"""pc_portadas_cierres: portadas, carteles y cierres (skill general `portadas-y-cierres`).

14 escenas completas para abrir, presentar o cerrar una pieza. Todas se dibujan por código con tu texto y tus imágenes
(ningún logotipo ni producto ajeno). Tamaños en fracción del lado corto: 16:9, 9:16 y 1:1, con composición propia en vertical.

SHOTS pc_objeto3d   cortinilla de serie: objeto rectangular (casete, caja, libro) en 3D con grosor, brillo que cruza y sombra; satélites y título
      pc_cartel     cartel que se monta pieza por pieza: marca, caja, imágenes desde las esquinas, título en cursiva, destellos
      pc_diagonal   panel diagonal + recorte que sube y cambia de variante en seco, nombre tenue gigante y texto apilado
      pc_tarjeta    tarjeta centrada sobre color: línea chica + palabra gigante que se cambia, y alejamiento
      pc_zigzag     lámina editorial: 2–4 imágenes alternadas con su bloque de texto, armada con la voz
      pc_partida    medio cuadro de video + panel (rayos o rayado) donde se acumulan palabras; el video rota cada 0.5 s
      pc_cierre     cierre: quemado de película, marca con falla de rebanadas, línea, bloque quieto y salida con el mismo quemado
      pc_revelado   caja o libro en 3D que gira y se ilumina desde negro, con trazo que recorre su contorno y palabras sueltas
      pc_apertura   trama que se aclara, palabras apiladas que entran estiradas, emblema revelado y salida en negativo
      pc_emblemas   contorno luminoso → relleno de abajo arriba → estallido en anillos y chispas, encadenando formas propias
      pc_muro       decenas de miniaturas sobre una superficie cóncava que aparecen en cascada, con una palabra al centro
      pc_triptico   el plano se aleja y queda como panel central de una tira de tres, enmarcada
      pc_hoja       una hoja impresa barre la escena, queda como pantalla con video dentro y la cámara la recorre
      pc_matchcut   dos planos con el mismo marco: respiro y corte seco al segundo, con el rótulo que continúa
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


# ----------------------------------------------------------------------------- cartel armado
def pc_cartel(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _seg(W, H)
    tinta, caja = s.get("tinta", "#1b1712"), s.get("caja", "#c8442b")
    f = _papel(W, H, s.get("fondo", "#e9dfc9"), 5)
    m = .028 * u
    _marco(f, m, m, W - m, H - m, max(2, .0035 * u), tinta, .85)          # doble filete de imprenta
    _marco(f, m * 1.42, m * 1.42, W - m * 1.42, H - m * 1.42, max(1, .0012 * u), tinta, .7)
    paso = s.get("cada", 6)
    E = lambda n, d=10: _e(i, n * paso, d)
    ims = list(s.get("imagenes", []))[:4]
    cx = W / 2
    # --- marca entre dos filetes
    e = E(0)
    pm = (.040 if h_ else .046) * u
    ym = (.098 * H if h_ else .118 * H) - (1 - e) * .04 * u
    an = _tx(f, s.get("marca", "CASA NORTE"), cx, ym, pm, "ExtraBold", tinta, .22, (x1 - x0) * .62, "c", e)
    for sg in (-1, 1):
        xa = cx + sg * (an / 2 + .035 * u)
        xb = xa + sg * (.16 if h_ else .10) * u * e
        _caja(f, min(xa, xb), ym - .001 * u, max(xa, xb), ym + max(1, .0022 * u), 0, tinta, e)
        _destello(f, xb + sg * .02 * u, ym, .014 * u * e, caja)
    # --- caja central de color con filete interior
    if h_:
        bx0, by0, bx1, by1 = W * .215, H * .165, W * .785, H * .90
    else:
        bx0, by0, bx1, by1 = W * .115, H * .262, W * .885, H * .672
    e = E(1, 11)
    ec = _sale(PE.clamp((i - paso + 1) / 11.0), 1.1) if e > 0 else 0
    ccx, ccy = (bx0 + bx1) / 2, (by0 + by1) / 2
    if e > 0:
        z = .72 + .28 * ec
        q = _rect_q(ccx, ccy, (bx1 - bx0) * z, (by1 - by0) * z, (1 - ec) * -5)
        _sombra_q(f, q, .026 * u, .34 * e, .006 * u, .016 * u)

        def caj():
            c = _papel(int(bx1 - bx0), int(by1 - by0), caja, 8, 11, .16)
            g = .020 * u
            _marco(c, g, g, c.shape[1] - g, c.shape[0] - g, max(2, .0022 * u), s.get("tinta_titulo", "#fff6e6"), .75, int(.012 * u))
            return c
        _pega_q(f, _memo(("cajc", int(bx1 - bx0), int(by1 - by0), caja, s.get("tinta_titulo")), caj), q, 1.0, PE.clamp(e * 2.2))
    # --- impresos desde las esquinas: cada uno cae girado y se asienta
    esq = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    if h_:
        lw, lh = .37 * u, .40 * u
        pos = [(bx0 - .062 * W, H * .315), (bx1 + .062 * W, H * .335), (bx0 - .058 * W, H * .735), (bx1 + .058 * W, H * .715)]
    else:
        lw, lh = .335 * u, .335 * u
        pos = [(W * .232, H * .240), (W * .768, H * .250), (W * .235, H * .695), (W * .765, H * .690)]
    if len(ims) == 1:
        pos = [pos[1]]
    elif len(ims) == 2:
        pos, esq = [pos[0], pos[3]], [esq[0], esq[3]]
    for q, src in enumerate(ims):
        a = PE.clamp((i - (2 + q) * paso + 1) / 11.0)
        if a <= 0:
            continue
        e = _sale(a, 1.0)
        tx, ty = pos[q]
        sx, sy = tx + esq[q][0] * (1 - e) * W * .28, ty + esq[q][1] * (1 - e) * H * .22
        g = (-7, 6, 5, -6)[q] + esq[q][0] * (1 - e) * 26
        im = _impreso(_vid(R, s, src, i, lw, lh, s.get("in", 0)), int(.013 * u))
        q_ = _rect_q(sx, sy, im.shape[1], im.shape[0], g)
        _sombra_q(f, q_, .020 * u, .40, .005 * u, .014 * u)
        _sombra_q(f, q_, .006 * u, .28, .001 * u, .004 * u)
        _pega_q(f, im, q_)
    # --- título en cursiva, renglón por renglón, y pie dentro de la caja
    n = 2 + len(ims)
    tt = s.get("tinta_titulo", "#fff6e6")
    aw = (bx1 - bx0) * (.71 if h_ else .84)
    px, ls = _cabe(s.get("titulo", "edición de invierno"), CURS, aw, (by1 - by0) * (.62 if h_ else .46), -.015, .86, (.30 if h_ else .24) * u, 3)
    yt = ccy - (.035 if h_ else .048) * u - (len(ls) - 1) * px * .43
    for q, l in enumerate(ls):
        a = PE.clamp((i - n * paso - q * 4 + 1) / 11.0)
        if a > 0:
            e = PE.EASE["out"](a)
            _tx(f, l, ccx + (1 - e) * (.10 if q % 2 else -.10) * u, yt + q * px * .86, px, CURS, tt, -.015, aw + 8, "c", PE.clamp(a * 2))
    e2 = _e(i, (n + 2) * paso, 9)
    if s.get("pie", "solo este mes") and e2 > 0:
        pp = (.034 if h_ else .044) * u
        yp = (by1 - .095 * u if h_ else min(ccy + .186 * u, by1 - .055 * u)) + (1 - e2) * .02 * u
        w = _tx(f, s.get("pie", "solo este mes"), ccx, yp, pp, "Bold", tt, .06, aw, "c", e2)
        for sg in (-1, 1):
            xa = ccx + sg * (w / 2 + .025 * u); xb = xa + sg * .07 * u * e2
            _caja(f, min(xa, xb), yp - .001 * u, max(xa, xb), yp + max(1, .002 * u), 0, tt, .8 * e2)
    if e2 > .4:                                               # destellos fijos que respiran, cada uno a su tiempo
        r = _rng("des", k)
        for q, (dx, dy, l) in enumerate(((-.41, -.36, .030), (.40, -.30, .022), (-.36, .34, .020), (.42, .33, .032), (.02, -.43, .017))):
            b = max(0.0, math.sin((i - n * paso) * .16 + q * 1.9)) ** 1.5
            _destello(f, ccx + dx * (bx1 - bx0), ccy + dy * (by1 - by0), l * u * (.35 + .75 * b), tt, .25 + .75 * b, q)
    return f


# ----------------------------------------------------------------------------- diagonal con variantes
def pc_diagonal(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seg(W, H)
    var = s["variantes"]                                      # [{"src":..., "color":..., "nombre":..., "lineas":[...]}]
    cada = s.get("cada", 24)
    n = min(len(var) - 1, i // cada)
    loc = i - n * cada
    v = var[n]
    v_ = PE.fmt(W, H) != "h"
    fondo, tinta = s.get("fondo", "#f2ede3"), s.get("tinta", "#15130f")
    col = _bgr(v.get("color", "#3b6cff"))
    e = PE.EASE["out"](PE.clamp((loc + 1) / 9.0))
    pol = np.array([[0, H * .405], [W, H * .315], [W, H], [0, H]] if v_ else [[W * .545, 0], [W, 0], [W, H], [W * .405, H]], np.float32)
    nom = v.get("nombre", "UNO")

    def base():
        f = _papel(W, H, fondo, 21)
        pan = _papel(W, H, col, 22, 9, .22)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)        # rayado diagonal apenas más oscuro
        p = .030 * u
        ray = np.clip(np.abs(((xx * .966 + yy * .259) % p) - p / 2) - p * .40, 0, 1)[..., None]
        pan = (pan * (1 - ray * .10)).astype(np.uint8)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(np.round(pol * 16))], 255, cv2.LINE_AA, 4)
        _sombra_q(f, pol, .020 * u, .30)
        m = m[..., None].astype(np.float32) / 255
        f = (f * (1 - m) + pan * m).astype(np.uint8)
        a, b = (pol[0], pol[1]) if v_ else (pol[0], pol[3])    # filo claro en el corte
        cv2.line(f, tuple(np.int32(a * 16)), tuple(np.int32(b * 16)), _mz(col, (255, 255, 255), .55), max(2, int(.005 * u)), cv2.LINE_AA, 4)
        return [f, (m[..., 0] * 255).astype(np.uint8)]
    f, mk = _memo(("dia", W, H, _bgr(fondo), col), base)
    f = f.copy()
    # --- nombre tenue gigante, impreso en el panel, corre despacio
    lay = f.copy()
    pn = min(.62 * u, (1.30 * W if v_ else .86 * W) / max(.1, _anc(nom, 100, "Black", -.05) / 100.0))
    _tx(lay, nom, (W * .5 if v_ else W * .72) - (i * .0009 - .02) * W, H * (.845 if v_ else .5), pn, "Black", _mz(col, (255, 255, 255), .13), -.05, None, "c")
    if v_:
        _tx(lay, nom, W * .5 + (i * .0009 - .02) * W, H * .445, pn, "Black", _mz(col, (255, 255, 255), .13), -.05, None, "c")
    m3 = cv2.merge([mk] * 3)
    f = cv2.add(cv2.multiply(lay, m3, scale=1 / 255.0), cv2.multiply(f, 255 - m3, scale=1 / 255.0))
    # --- recorte que sube, con impulso y asiento
    es = _sale(PE.clamp((loc + 1) / 10.0), 1.2)
    pw, ph = (.335 * W, .74 * H) if not v_ else (.78 * W, .40 * H)
    pcx, pcy = (W * .725, H * .5) if not v_ else (W * .5, H * .575)
    im = _vid(R, dict(s, dur=cada), v["src"], loc, pw, ph, v.get("in", 0), (1.10, 1.0))
    rad = int(.030 * u)
    cy = pcy + (1 - es) * .20 * H
    g = (1 - es) * 5 + (0 if v_ else 2.0)
    q = _rect_q(pcx, cy, pw, ph, g)
    _sombra_q(f, q, .045 * u, .42, 0, .040 * u)
    _sombra_q(f, q, .012 * u, .30, 0, .010 * u)
    _pega_q(f, np.dstack([im, (_mrr(im.shape[1], im.shape[0], rad) * 255).astype(np.uint8)]), q)
    # --- texto apilado: índice, título, línea y detalle
    ls = list(v.get("lineas", []))
    mw = (.40 * W - x0) if not v_ else (x1 - x0)
    pi = (.028 if not v_ else .036) * u
    if ls:
        px, tl = _cabe(ls[0], "Black", mw, (.36 * H if not v_ else .12 * H), -.045, .96, (.235 if not v_ else .165) * u, 3)
        pd = (.038 if not v_ else .046) * u
        ll = _pareja(" · ".join(ls[1:]), pd, "SemiBold", mw, -.015)[:3] if ls[1:] else []
        alto = pi * 2.6 + px * .96 * len(tl) + pd * 1.2 + len(ll) * pd * 1.35
        y = (H * .5 - alto / 2) if not v_ else y0 + .005 * H
        if s.get("indice", True):
            _tx(f, "%02d" % (n + 1), x0, y + pi * .5, pi, "Bold", tinta, .04)
            a = _anc("00", pi, "Bold", .04) + pi * .6
            _caja(f, x0 + a, y + pi * .5 - .001 * u, x0 + a + .07 * u, y + pi * .5 + max(1, .002 * u), 0, tinta, .8)
            _tx(f, "%02d" % len(var), x0 + a + .07 * u + pi * .6, y + pi * .5, pi, "Medium", tinta, .04, a=.55)
        for q_, c in enumerate(var):                          # muestras de color: la activa, con aro
            r_ = (.013 if not v_ else .017) * u
            cx_ = (x0 + r_ + q_ * r_ * 3.6) if not v_ else (x1 - r_ - (len(var) - 1 - q_) * r_ * 3.6)
            cy_ = (y1 - r_) if not v_ else y + pi * .5
            cv2.circle(f, (int(cx_ * 16), int(cy_ * 16)), int(r_ * 16), _bgr(c.get("color", "#3b6cff")), -1, cv2.LINE_AA, 4)
            if q_ == n:
                cv2.circle(f, (int(cx_ * 16), int(cy_ * 16)), int(r_ * 1.55 * 16), _bgr(tinta), max(2, int(.0025 * u)), cv2.LINE_AA, 4)
        y += pi * 2.6
        for q_, l in enumerate(tl):
            el = _e(loc, q_ * 2, 7)
            _tx(f, l, x0 - (1 - el) * .06 * u, y + px * (.5 + q_ * .96), px, "Black", tinta, -.045, mw + 4, a=PE.clamp(el * 1.6))
        y += px * .96 * len(tl) + pd * .9
        for q_, l in enumerate(ll):
            el = _e(loc, 4 + q_ * 2, 7)
            _tx(f, l, x0 - (1 - el) * .04 * u, y + pd * (.5 + q_ * 1.35), pd, "SemiBold", _mz(tinta, fondo, .22), -.015, mw, a=el)
    return f


# ----------------------------------------------------------------------------- tarjeta cartel
def pc_tarjeta(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    fon, tar, tin = s.get("fondo", "#d7402b"), s.get("tarjeta", "#f4eee0"), s.get("tinta", "#15130f")
    f = _papel(W, H, fon, 7, 10, .26)
    pal = s.get("palabras", ["HOY"])
    cada = s.get("cada", 14)
    n = min(len(pal) - 1, i // cada)
    loc = i - n * cada
    z0, z1 = s.get("zoom", [1.25, 1.0])
    z = PE.lerp(z0, z1, PE.EASE["out"](PE.clamp(i / float(s["dur"] * .8))))                 # alejamiento
    cw, ch = (min(1.32 * u, .88 * W), min(.73 * u, .74 * H)) if not v else (.86 * W, .50 * H)
    cx, cy = W / 2, (y0 + y1) / 2 + (0 if not v else .005 * H)
    golpe = (1 - PE.clamp(loc / 5.0)) if n else 0
    # --- dos tarjetas debajo dan grueso al montón
    giro = s.get("giro", -2.5)
    for q, (g, d, o) in enumerate(((5.2, .018, .10), (1.2, .010, .05))):
        qq = _rect_q(cx + d * u * (1 if q == 0 else -1), cy + d * u, cw, ch, giro + g, z)
        _sombra_q(f, qq, .020 * u * z, .30, 0, .010 * u)
        _pega_q(f, _memo(("tjb", q, _bgr(tar), int(cw), int(ch)), lambda: _papel(int(cw) // 2, int(ch) // 2, _mz(tar, (0, 0, 0), o), 9 + q, 6)), qq)

    def hoja():
        c = _papel(cw, ch, tar, 9, 7, .06)
        g = .026 * u
        _marco(c, g, g, c.shape[1] - g, c.shape[0] - g, max(2, .0022 * u), tin, .85)
        return c
    card = _memo(("tjc", int(cw), int(ch), _bgr(tar), _bgr(tin)), hoja).copy()
    W_, H_ = card.shape[1], card.shape[0]
    ln = s.get("linea", "lo único que importa")
    pl, ll = _cabe(ln, CURS, W_ * .80, H_ * (.17 if not v else .20), -.01, .98, (.085 if not v else .115) * u, 1 if not v else 2)
    yl = H_ * (.185 if not v else .20) - (len(ll) - 1) * pl * .49
    for q, l in enumerate(ll):
        _tx(card, l, W_ / 2, yl + q * pl * .98, pl, CURS, tin, -.01, W_ * .84, "c")
    e = PE.EASE["out"](PE.clamp((loc + 1) / 5.0))
    px = min(H_ * (.62 if not v else .40), W_ * .86 / max(.1, _anc(pal[n], 100, "Black", -.055) / 100.0))
    px = min(px, 100.0 * H_ * (.27 if not v else .22) / max(1.0, _tinta(pal[n], 100)[0] - 35.0))       # que la virgulilla o el acento no toquen la línea
    _tx(card, pal[n], W_ / 2, H_ * (.565 if not v else .545), px, "Black", s.get("acento", "#15130f"), -.055, None, "c", 1.0, 1 + .22 * (1 - e))
    yb = H_ * (.875 if not v else .885)
    if s.get("pie"):
        _tx(card, s["pie"], W_ / 2, yb, (.026 if not v else .038) * u, "Bold", tin, .16, W_ * .62, "c")
    if len(pal) > 1:                                          # cuántas van: puntos en las esquinas de abajo
        for q in range(len(pal)):
            c = (int(W_ * .065 + q * .024 * u), int(yb)) if not v else (int(W_ / 2 + (q - (len(pal) - 1) / 2.0) * .034 * u), int(H_ * .80))
            cv2.circle(card, c, int((.0062 if not v else .0085) * u), _bgr(s.get("acento", "#15130f")) if q <= n else _mz(tar, tin, .22), -1, cv2.LINE_AA)
    q = _rect_q(cx, cy + golpe * .006 * u, W_, H_, giro + (.9 if n % 2 else -.9) * golpe, z * (1 + .028 * golpe))
    _sombra_q(f, q, .045 * u * z, .38, 0, .040 * u)
    _sombra_q(f, q, .010 * u * z, .30, 0, .008 * u)
    _pega_q(f, card, q)
    return _vin(f, .84)


# ----------------------------------------------------------------------------- lámina en zigzag
def _numera(t):
    """Separa el número del título: «1. El río» → ("1", "El río")."""
    p = str(t).split(None, 1)
    if len(p) == 2 and p[0].rstrip(".)").isdigit():
        return p[0].rstrip(".)"), p[1]
    return "", str(t)


def pc_zigzag(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    x0, y0, x1, y1 = _seg(W, H)
    f = _papel(W, H, s.get("fondo", "#243b2f"), 11, 12, .28)
    it = s["items"][:6]                                       # [{"src":..., "titulo":..., "texto":...}]
    n = len(it)
    cada = s.get("cada", max(8, int(s["dur"] * .62 / n)))
    ac, tin = s.get("acento", "#f2c230"), s.get("tinta", "#f1ecdf")
    cols = PE.fmt(W, H) == "h" and n > 1                      # apaisado: columnas que alternan imagen arriba / imagen abajo
    for q, d in enumerate(it):
        t0 = s["tiempos"][q] if s.get("tiempos") else s.get("inicio", 4) + q * cada
        if i < t0:
            continue
        par = q % 2 == 0
        a = PE.clamp((i - t0 + 1) / 12.0)
        e, es = PE.EASE["out"](a), _sale(a, .9)
        num, tit = _numera(d.get("titulo", ""))
        if cols:
            gp = .045 * u
            cw = (W - 2 * .045 * W - gp * (n - 1)) / n
            xa = .045 * W + q * (cw + gp)
            ih, iw = .52 * H, cw
            ya, yb = .065 * H, H - .065 * H
            icx, icy = xa + cw / 2, (ya + ih / 2 if par else yb - ih / 2)
            tx, tw = xa, cw
            t_a, t_b = (ya + ih + .035 * u, yb) if par else (ya, yb - ih - .035 * u)
            dx, dy = 0, (-.10 if par else .10) * H * (1 - es)
        else:                                                 # vertical: renglones; la imagen sale a sangre por su lado
            al = (y1 - y0 + .05 * H) / n
            ya = y0 - .025 * H + q * al
            iw, ih = .53 * W if PE.fmt(W, H) != "h" else .5 * W, al - .032 * u
            icx, icy = (iw / 2 - .01 * W if par else W - iw / 2 + .01 * W), ya + al / 2
            tx = iw + .045 * u if par else x0
            tw = (x1 - tx) if par else (W - iw - .045 * u - x0)
            t_a, t_b = icy - ih / 2, icy + ih / 2
            dx, dy = (-.22 if par else .22) * W * (1 - es), 0
        im = _vid(R, s, d["src"], i, iw, ih, d.get("in", 0), (1.12, 1.0) if q % 2 else (1.0, 1.10))
        m = (_mrr(im.shape[1], im.shape[0], int(.014 * u)) * 255).astype(np.uint8)
        g = (1 - e) * (-4 if par else 4)
        qq = _rect_q(icx + dx, icy + dy, iw, ih, g)
        _sombra_q(f, qq, .030 * u, .42 * e, 0, .018 * u)
        _pega_q(f, np.dstack([im, m]), qq, 1.0, PE.clamp(a * 3))
        # --- bloque de texto: número en serif, título y dos o tres renglones, uno tras otro
        pn = min(.15 * u, (t_b - t_a) * .30)
        pt, tl = _cabe(tit, "Black", tw * (.98 if cols else 1), (t_b - t_a) * (.28 if cols else .34), -.035, 1.0, (.074 if cols else .084) * u, 2)
        px = max((.034 if cols else .040) * u, pt * .46)
        xl = _pareja(d.get("texto", ""), px, "Medium", tw, -.01)[:4]
        mide = lambda: (pn * .95 if num else 0) + pt * 1.0 * len(tl) + (px * .55 + px * 1.32 * len(xl) if xl else 0)
        for _ in range(6):                                    # con mucho texto o muchos renglones, el bloque baja hasta caber
            if mide() <= (t_b - t_a) * 1.02:
                break
            pn, pt, px = pn * .92, pt * .95, max(px * .93, .026 * u)
            xl = _pareja(d.get("texto", ""), px, "Medium", tw, -.01)[:4]
        while len(xl) > 1 and mide() > (t_b - t_a) * 1.08:
            xl = xl[:-1]
        alto = mide()
        y = (t_a if par else t_b - alto) if cols else (t_a + t_b) / 2 - alto / 2
        if num:
            en = _e(i, t0 + 3, 9)
            w = _tx(f, num, tx - (1 - en) * .03 * u, y + pn * .42, pn, SERIF, ac, -.02, a=en)
            _caja(f, tx + w + .02 * u, y + pn * .42, tx + w + .02 * u + max(0, tw - w - .02 * u) * _e(i, t0 + 5, 14, "inout") * (.98 if cols else 1), y + pn * .42 + max(1, .0022 * u), 0, ac, .75)
            y += pn * .95
        for j, l in enumerate(tl):
            el = _e(i, t0 + 5 + j * 3, 9)
            _tx(f, l, tx, y + pt * (.42 + j * 1.0) + (1 - el) * .03 * u, pt, "Black", ac if not num else tin, -.035, tw + 4, a=el)
        y += pt * 1.0 * len(tl) + px * .35
        for j, l in enumerate(xl):
            el = _e(i, t0 + 9 + j * 3, 9)
            _tx(f, l, tx, y + px * (.5 + j * 1.32) + (1 - el) * .02 * u, px, "Medium", _mz(tin, s.get("fondo", "#243b2f"), .18), -.01, tw + 4, a=el)
    return f


# ----------------------------------------------------------------------------- pantalla partida
def pc_partida(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    srcs = s["srcs"]
    rota = s.get("rota", 15)                                  # cuadros por clip (0.5 s a 30 fps)
    q, lr = (i // rota) % len(srcs), i % rota
    vw, vh = (W // 2, H) if not v else (W, int(H * .425))
    vid = _clip(R, srcs[q], s.get("in", .3) + (lr + q * 7) / float(R.fps), vw, vh, 1.10 - .07 * PE.EASE["out"]((lr + 1) / float(rota)))
    if lr == 0 and i:                                         # el corte entra con un cuadro más claro
        vid = cv2.convertScaleAbs(vid, alpha=1.18, beta=14)
    der = s.get("lado", "izq") == "der"                       # "der" pone el video a la derecha
    pw, ph = (W - vw, H) if not v else (W, H - vh)
    rayos = s.get("estilo", "rayos") == "rayos"
    pcol = _bgr(s.get("panel", "#f2c230")) if rayos else _bgr(s.get("panel_oscuro", "#121114"))
    ac = s.get("acento", "#d7402b")
    tinta = s.get("tinta", "#17130c" if rayos else "#f5f1e8")
    # zona útil del panel
    if v:
        rx0, ry0, rx1, ry1 = x0, .030 * H, x1, y1 - vh - .012 * H
    else:
        rx0, ry0, rx1, ry1 = pw * .08, H * .10, pw * .92, H * .90
    cxp, cyp = pw / 2.0, (ry0 + ry1) / 2.0
    if rayos:
        def base():
            p = _papel(pw, ph, pcol, 27, 9, .10).astype(np.float32)
            yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
            d = np.hypot(xx - cxp, yy - cyp) / max(pw, ph)
            c = .014 * u                                      # medio tono que crece hacia la orilla
            a, b = (xx + yy) / c, (xx - yy) / c
            dot = np.hypot(a - np.floor(a) - .5, b - np.floor(b) - .5)
            m = np.clip((np.clip(d - .34, 0, .5) * 1.15 - dot) * c * .7 + .5, 0, 1)[..., None]
            osc = np.array(_mz(pcol, (0, 60, 190), .34), np.float32)
            return np.clip(p * (1 - m * .55) + osc * m * .55, 0, 255).astype(np.uint8)
        panel = _memo(("rayb", pw, ph, pcol, v), base).copy()
        col2 = _mz(pcol, (255, 255, 255), .30)
        m = np.zeros((ph, pw), np.uint8)
        nr = 14
        for a in range(nr):
            a1, a2 = (a * 2 * math.pi / nr + i * .006), ((a + .5) * 2 * math.pi / nr + i * .006)
            L = 2.0 * max(pw, ph)
            cv2.fillPoly(m, [np.int32([[cxp, cyp], [cxp + math.cos(a1) * L, cyp + math.sin(a1) * L], [cxp + math.cos(a2) * L, cyp + math.sin(a2) * L]])], 255, cv2.LINE_AA)
        _pon(panel, 0, 0, m.astype(np.float32) / 255 * .85, col2)
    else:
        def base():
            p = _papel(pw, ph, pcol, 27, 8, .4)
            for y in np.arange(0, ph, .020 * u):
                cv2.line(p, (0, int(y)), (pw, int(y)), _mz(pcol, (255, 255, 255), .10), max(1, int(.0016 * u)))
            return p
        panel = _memo(("rayn", pw, ph, pcol), base).copy()
    # --- palabras que se acumulan: la nueva entra en bloque invertido y se queda impresa al llegar la que sigue
    ws = list(s.get("palabras", []))
    ini, cada = s.get("inicio", 3), s.get("cada", 8)
    n = min(len(ws), (i - ini) // cada + 1) if i >= ini else 0
    if ws:
        px, ls = _cabe(" ".join(ws), "Black", rx1 - rx0, ry1 - ry0, -.05, .98, (.27 if not v else .25) * u, 6)
        lh, j = px * .98, 0
        an_ = lambda l: sum(_anc(p, px, "Black", -.05) for p in l.split(" ")) + .36 * px * l.count(" ")
        ku = min(1.0, (rx1 - rx0) / max(1.0, max(an_(l) for l in ls)))
        px, lh = px * ku, lh * ku
        esp = .36 * px
        for q_, l in enumerate(ls):
            pls = l.split(" ")
            xx = (rx0 + rx1) / 2 - an_(l) / 2
            yy = (ry0 + ry1) / 2 + (q_ - (len(ls) - 1) / 2.0) * lh
            for p in pls:
                w = _anc(p, px, "Black", -.05)
                if j < n:
                    lo = i - ini - j * cada
                    z = 1 + .24 * (1 - PE.EASE["out"](PE.clamp((lo + 1) / 5.0)))
                    if j == n - 1 and (n < len(ws) or s.get("ultima_en_bloque", True)):
                        g = .10 * px
                        cap = px * .70
                        qb = _rect_q(xx + w / 2, yy, w + 2 * g, cap + 2 * g * 1.15, -1.6 if j % 2 else 1.4, z)
                        cv2.fillPoly(panel, [np.int32(np.round(qb * 16))], _bgr(ac) if not rayos or n == len(ws) else _bgr(tinta), cv2.LINE_AA, 4)
                        _tx(panel, p, xx + w / 2, yy, px, "Black", _sobre(ac) if not rayos or n == len(ws) else pcol, -.05, None, "c", 1.0, z)
                    else:
                        _tx(panel, p, xx + w / 2, yy, px, "Black", tinta, -.05, None, "c", 1.0, z)
                xx += w + esp
                j += 1
    f = np.zeros((H, W, 3), np.uint8)
    if not v:
        f[:, :vw] = panel if der else vid
        f[:, vw:] = vid if der else panel
        xs = np.array([[vw, -20], [vw + W, -20], [vw + W, H + 20], [vw, H + 20]]) if not der else np.array([[-W, -20], [vw, -20], [vw, H + 20], [-W, H + 20]])
    else:
        f[:vh] = vid
        f[vh:] = panel
    # sombra del panel sobre el video y filo
    g = int(.05 * u)
    som = (np.linspace(0, 1, g, dtype=np.float32) ** 2 * .42)
    if v:
        z = f[vh - g:vh]; z[:] = (z * (1 - som[:, None, None])).astype(np.uint8)
        cv2.line(f, (0, vh), (W, vh), _bgr(tinta if rayos else ac), max(3, int(.008 * u)))
    elif not der:
        z = f[:, vw - g:vw]; z[:] = (z * (1 - som[None, :, None])).astype(np.uint8)
        cv2.line(f, (vw, 0), (vw, H), _bgr(tinta if rayos else ac), max(3, int(.008 * u)))
    else:
        z = f[:, vw:vw + g]; z[:] = (z * (1 - som[::-1][None, :, None])).astype(np.uint8)
        cv2.line(f, (vw, 0), (vw, H), _bgr(tinta if rayos else ac), max(3, int(.008 * u)))
    return f


# ----------------------------------------------------------------------------- cierre quemado
def pc_cierre(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _seg(W, H)
    dur = s["dur"]
    qn = s.get("quema", 7)
    col, fon, ac = s.get("color", "#fbf6ec"), s.get("fondo", "#100d0d"), s.get("acento", "#ff9a4a")
    fw = s.get("fuente", "Black")
    cy = H * (.45 if h_ else .41)
    # --- fondo: negro cálido con un charco de luz que respira y polvo suelto
    f = _fondo_luz(W, H, fon, _mz(fon, ac, .30), .5, cy / H, .95, .58 if h_ else .50)
    res = 1 + .10 * math.sin(i * .075)
    f = cv2.convertScaleAbs(f, alpha=res)
    pol = np.zeros((H // 4, W // 4), np.uint8)
    r = _rng("pol", k)
    for q in range(26):
        z = r.uniform(.3, 1)
        x, y = (r.rand() * W + i * r.uniform(-.7, .7) * z) % W, (r.rand() * H - i * r.uniform(.15, .7) * z) % H
        cv2.circle(pol, (int(x / 4 * 8), int(y / 4 * 8)), max(4, int(.0026 * u * z / 4 * 8)), int(150 * z * (.55 + .45 * math.sin(i * .11 + q))), -1, cv2.LINE_AA, 3)
    pol = cv2.resize(cv2.GaussianBlur(pol, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_LINEAR)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(pol, alpha=c / 255.0 * .7) for c in _mz(ac, (255, 255, 255), .45)]))
    # --- marca
    px, ls = _cabe(s.get("marca", "TU MARCA"), fw, x1 - x0, (.40 if h_ else .28) * H, -.045, .94, (.20 if h_ else .19) * u, 2 if h_ else 3)
    fa = s.get("falla", [qn, qn + 10])
    lh = px * .94

    def capa():
        lay = np.zeros((H, W, 3), np.uint8)
        for q, l in enumerate(ls):
            _tx(lay, l, W / 2, cy + (q - (len(ls) - 1) / 2.0) * lh, px, fw, "#ffffff", -.045, x1 - x0 + 4, "c")
        return lay[..., 0]
    m = _memo(("cie", W, H, s.get("marca"), fw, int(px)), capa)
    ya, yb = int(max(0, cy - lh * len(ls) * .62 - .02 * u)), int(min(H, cy + lh * len(ls) * .62 + .02 * u))
    if i >= fa[0]:
        p = PE.clamp((i - fa[0]) / float(max(1, fa[1] - fa[0])))
        can = [m, m, m]
        if p < 1:                                             # rebanadas corridas con los colores despegados, se ordenan solas
            r = _rng("reb", k, i // 2)
            fz = (1 - p) ** 1.3
            m2, y = m.copy(), ya
            while y < yb:
                h = int(r.uniform(.012, .055) * u)
                d = int(r.uniform(-1, 1) * .16 * W * fz) if r.rand() < .72 else 0
                m2[y:min(yb, y + h)] = np.roll(m2[y:min(yb, y + h)], d, axis=1) if r.rand() > .10 * fz else 0
                y += h
            dd = int(.012 * u * fz) + 1
            can = [np.roll(m2, dd, 1), m2, np.roll(m2, -dd, 1)]
        lay = cv2.merge([cv2.convertScaleAbs(c, alpha=v / 255.0) for c, v in zip(can, _bgr(col))])
        sm = cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), .045 * u / 8)
        gl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(gl, alpha=v / 255.0 * (.34 * res + .5 * (1 - p))) for v in _bgr(ac)]))       # resplandor cálido
        mm = cv2.max(cv2.max(*can[:2]), can[2])
        f = cv2.add(cv2.multiply(f, 255 - cv2.merge([mm] * 3), scale=1 / 255.0), lay)
    # --- bloque quieto: línea que se abre, lema y aliado
    blo = s.get("bloque_en", fa[1] + 2)
    y = cy + lh * (len(ls) - 1) / 2.0 + px * .36 + .062 * u
    e = _e(i, blo - 4, 16, "inout")
    if e > 0 and (s.get("lema") or s.get("aliado")):
        L = (.12 if h_ else .16) * u * e
        _caja(f, W / 2 - L, y - .0015 * u, W / 2 + L, y + max(1, .0025 * u), 0, ac)
    ym = y
    if s.get("lema"):
        pl = (.046 if h_ else .056) * u
        ym = y + .058 * u + pl * 2.0
        for q, l in enumerate(_pareja(s["lema"], pl, "Medium", x1 - x0, -.005)[:2]):
            el = _e(i, blo + q * 3, 10)
            _tx(f, l, W / 2, y + .058 * u + q * pl * 1.3 + (1 - el) * .02 * u, pl, "Medium", col, -.005, x1 - x0, "c", el)
    if s.get("aliado"):
        el = _e(i, blo + 7, 12)
        pr, pa = (.022 if h_ else .036) * u, (.040 if h_ else .056) * u
        ya_ = y1 - pa * .6 if PE.fmt(W, H) != "v" else min(y1 - pa * .6, .72 * H)
        ya_ = max(ya_, ym + pa * 1.6)
        _tx(f, s.get("aliado_rotulo", "CON EL APOYO DE"), W / 2, ya_ - pa * 1.35, pr, "SemiBold", _mz(col, fon, .42), .14, x1 - x0, "c", el)
        _tx(f, s["aliado"], W / 2, ya_, pa, "ExtraBold", col, .03, x1 - x0, "c", el)
    p = i / float(max(1, dur - 1))                            # empuje mínimo: el cuadro nunca queda muerto
    z = 1 + .022 * p
    f = cv2.warpAffine(f, np.float32([[z, 0, W / 2.0 * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = _grano(_vin(f, .70), i, 8)
    if i < qn:
        f = _quemado(f, 1 - i / float(qn), seed=1)
    if i >= dur - qn:
        f = _quemado(f, (i - (dur - qn) + 1) / float(qn), seed=2)
    return f


# ----------------------------------------------------------------------------- revelado desde negro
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


def pc_revelado(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _seg(W, H)
    t = i / float(max(1, s["dur"] - 1))
    asp = s.get("aspecto", 1.3)
    oh = s.get("ancho", .44) * asp * u * (1.24 if h_ else 1.42)
    oh = min(oh, (.70 if h_ else .415) * H); ow = oh / asp
    if ow > .62 * W:
        ow = .62 * W; oh = ow * asp
    cx, cy = W / 2, H * (.47 if h_ else .43)
    col, ac = s.get("color", "#1f3a5f"), s.get("acento", "#ffd27a")
    tw, th = int(760), int(760 * asp)

    def cara():
        if s.get("src"):
            c = _clip(R, s["src"], s.get("in", 0), tw, th).copy()
        else:
            c = _curvas_nivel(tw, th, col, s.get("semilla", 4))
            g = int(tw * .055)
            _marco(c, g, g, tw - g, th - g, max(2, tw // 260), ac, .9)
            sub, tit = s.get("sub", "volumen uno"), s.get("titulo", "GUÍA")
            px, ls = _cabe(tit, "Black", tw * .74, th * .34, -.05, .94, tw * .30, 3)
            y = th * .40 - (len(ls) - 1) * px * .47
            ps = tw * .095
            band = np.zeros((th, tw), np.float32)              # el mapa se apaga detrás del título
            band[int(y - px * .62):int(y + px * (.62 + (len(ls) - 1) * .94) + ps * 1.6)] = 1
            band = cv2.GaussianBlur(band, (0, 0), th * .04)[..., None] * .82
            c = (c * (1 - band) + np.array(_mz(col, (0, 0, 0), .10), np.float32) * band).astype(np.uint8)
            for q, l in enumerate(ls):
                _tx(c, l, tw / 2, y + q * px * .94, px, "Black", "#ffffff", -.05, None, "c")
            _tx(c, sub, tw / 2, y + px * (.58 + (len(ls) - 1) * .94) + ps * .5, ps, CURS, ac, 0, tw * .7, "c")
            _destello(c, tw / 2, th * .845, tw * .045, ac)
        sh = np.exp(-((np.arange(tw, dtype=np.float32) - tw * .035) / (tw * .012)) ** 2)[None, :, None] * .35    # pliegue junto al lomo
        return (c * (1 - sh)).astype(np.uint8)
    fr = _memo(("rev", tw, th, s.get("src"), s.get("in"), s.get("semilla"), s.get("titulo"), s.get("sub"), col, ac), cara)

    def hojas(w_, h_2, vert):
        p = _papel(w_, h_2, "#efe6d2", 19, 6, 0).astype(np.float32)
        r = _rng("hj", vert)
        l = np.repeat(r.uniform(.80, 1.0, (w_ if vert else h_2)), 1).astype(np.float32)
        return np.clip(p * (l[None, :, None] if vert else l[:, None, None]), 0, 255).astype(np.uint8)
    lado, tapa = _memo(("hoj", 1), lambda: hojas(90, 700, True)), _memo(("hoj", 0), lambda: hojas(600, 90, False))
    lomo = _memo(("lom", _bgr(col)), lambda: _papel(90, 700, _mz(col, (0, 0, 0), .12), 20, 6, 0))
    g0, g1 = s.get("giro", [-55, 14])
    ry = PE.lerp(g0, g1, PE.EASE["out"](t) * .85 + t * .15)
    luz = PE.EASE["inout"](PE.clamp((i - s.get("luz_en", 4)) / float(s.get("luz", 22))))
    f = _fondo_luz(W, H, "#050506", _mz("#08080a", col, .60), .5, cy / H, .95, .52)
    f = cv2.convertScaleAbs(f, alpha=.25 + .75 * luz)
    gr = s.get("grosor", .16) * ow
    foc = 1.35 * max(W, H) * (1.0 if h_ else .62)
    fl = math.sin(i * .06) * .006 * u
    izq = ry < 0                                              # del lado que se ve: lomo u hojas
    cr = {"frente": fr, "lado": lado if izq else lomo[:, ::-1], "tapa": tapa}
    lz = .035 + .97 * luz
    b = PE.lerp(-.35, 1.4, PE.clamp((i - s.get("luz_en", 4) - s.get("luz", 22) * .45) / 22.0))
    q = _caja3d(f, cx, cy + fl, ow, oh, gr, (4, ry, s.get("inclina", 0)), cr, foc, lz, b if -.3 < b < 1.35 else None)
    # --- piso de charol: reflejo que se apaga
    yb = int(min(H - 2, q[:, 1].max() + .012 * u))
    hh = min(int(.20 * H), H - yb, yb)
    if hh > 8:
        ref = cv2.GaussianBlur(cv2.flip(f[yb - hh:yb], 0), (0, 0), max(1, .004 * u))
        g = (np.linspace(.34, 0, hh, dtype=np.float32) ** 1.2)[:, None, None]
        f[yb:yb + hh] = np.clip(f[yb:yb + hh] * (1 - g) + ref * g * 1.5, 0, 255).astype(np.uint8)
    # --- trazo de luz que recorre el contorno, con cabeza brillante y cola que se apaga
    per = np.concatenate([np.linspace(q[j], q[(j + 1) % 4], 60, endpoint=False) for j in range(4)])
    n = len(per)
    glow = np.zeros((H // 2, W // 2), np.uint8)
    a = i * s.get("vel", 4) * n / 160.0
    cola = int(n * .36)
    for j in range(cola, 0, -2):
        p0, p1 = per[int(a - j) % n], per[int(a - j + 2) % n]
        if np.linalg.norm(p1 - p0) < .2 * u:
            cv2.line(glow, tuple(np.int32(p0 * 8)), tuple(np.int32(p1 * 8)), int(255 * (1 - j / float(cola)) ** 1.6), max(1, int(.0026 * u)), cv2.LINE_AA, 4)
    hal = cv2.GaussianBlur(cv2.resize(glow, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(1, .014 * u / 8))
    gl = cv2.add(glow, cv2.resize(cv2.convertScaleAbs(hal, alpha=2.2), (W // 2, H // 2), interpolation=cv2.INTER_LINEAR))
    gl = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
    f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(gl, alpha=c / 255.0) for c in _bgr(ac)]))
    # --- palabras a los lados (apaisado) o arriba y abajo (vertical), unidas al objeto por una línea fina
    ws = list(s.get("palabras", []))[:8]
    fil = int(math.ceil(len(ws) / 2.0))
    pw = (.060 if h_ else .062) * u
    bx0, bx1, by0, by1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    for j, w_ in enumerate(ws):
        t0 = s.get("palabras_en", 16) + j * s.get("cada", 6)
        e = _e(i, t0, 10)
        if i < t0:
            continue
        izq, r_ = j % 2 == 0, j // 2
        if h_:
            y = cy + (r_ - (fil - 1) / 2.0) * min(.30 * H, .62 * H / max(1, fil - .4)) + (.045 if not izq else -.045) * H
            ex = bx0 - .025 * u if izq else bx1 + .025 * u
            fx = x0 + .30 * W if izq else x1 - .30 * W
            aw = _anc(w_, pw, "ExtraBold", -.03)
            tx = min(ex - .10 * u, .30 * W) if izq else max(ex + .10 * u, .70 * W)
            _tx(f, w_, tx - (1 - e) * .03 * u * (1 if izq else -1), y, pw, "ExtraBold", "#ffffff", -.03, tx - x0 if izq else x1 - tx, "r" if izq else "l", e)
            xa = tx + .018 * u * (1 if izq else -1)
            xb = PE.lerp(xa, ex, e)
            _caja(f, min(xa, xb), y - .001 * u, max(xa, xb), y + max(1, .002 * u), 0, ac, .85 * e)
            cv2.circle(f, (int(xb * 8), int(y * 8)), int(.005 * u * 8), _bgr(ac), -1, cv2.LINE_AA, 3)
        else:
            tx = W * (.27 if izq else .73)
            arriba = r_ % 2 == 0
            nv = r_ // 2
            y = (y0 + .012 * H - nv * .045 * H if arriba else y1 - .015 * H + nv * .04 * H) + (0 if izq else .022 * H) * (1 if arriba else -1)
            _tx(f, w_, tx, y + (1 - e) * .02 * u * (-1 if arriba else 1), pw, "ExtraBold", "#ffffff", -.03, .42 * W, "c", e)
            ya, yb_ = (y + pw * .75, by0 - .02 * u) if arriba else (y - pw * .75, by1 + .02 * u)
            ye = PE.lerp(ya, yb_, e)
            _caja(f, tx - .001 * u, min(ya, ye), tx + max(1, .002 * u), max(ya, ye), 0, ac, .85 * e)
            cv2.circle(f, (int(tx * 8), int(ye * 8)), int(.006 * u * 8), _bgr(ac), -1, cv2.LINE_AA, 3)
    return _grano(f, i, 6)


# ----------------------------------------------------------------------------- apertura de trama
def _tinta(t, px, w="Black"):
    """(alto sobre la línea base, bajo la línea base) de la tinta real, con acentos y colas."""
    f = PE.font(w, max(7, int(round(px))))
    b = f.getbbox(t or "H", anchor="ls")
    return -b[1], max(0, b[3])


def pc_apertura(R, s, i, k):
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
    emb = s.get("emblema", "estrella")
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


# ----------------------------------------------------------------------------- emblemas encadenados
def pc_emblemas(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    h_ = PE.fmt(W, H) == "h"
    x0, y0, x1, y1 = _seg(W, H)
    fo = s.get("formas", ["hexagono", "rayo", "estrella"])
    cada = s.get("cada", 30)
    n = min(len(fo) - 1, i // cada)
    lo = i - n * cada
    loc = lo / float(cada)
    cols = s.get("colores", ["#39ff88", "#ffd23f", "#ff3d9a"])
    ch = cols[n % len(cols)]
    col = np.array(_bgr(ch), np.float32)
    lado = int(s.get("lado", .42) * u * 1.28)
    rot = s.get("rotulos", [])
    cy = H * (.5 if not rot else (.43 if h_ else .40))
    cx = W / 2.0
    m, pts = _forma(fo[n], lado)
    e3 = PE.clamp((loc - .74) / .26)                          # 3) estallido
    ent = PE.EASE["out"](PE.clamp((lo + 1) / 8.0))
    f = _fondo_luz(W, H, s.get("fondo", "#0a090c"), _mz("#0a090c", ch, .34), .5, cy / H, .9, .5)
    f = cv2.convertScaleAbs(f, alpha=.65 + .35 * ent + .25 * math.sin(math.pi * e3)).astype(np.float32)
    S = 2                                                     # las luces se pintan a la mitad
    ox, oy = cx - lado / 2, cy - lado / 2
    lay = np.zeros((H // S, W // S), np.uint8)
    cer = np.concatenate([pts, pts[:1]]) + (ox, oy)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(cer, axis=0).T))]
    N = 240
    per = np.stack([np.interp(np.linspace(0, d[-1], N), d, cer[:, j]) for j in (0, 1)], 1)
    e1 = PE.EASE["inout"](PE.clamp(loc / .36))                 # 1) el contorno se traza con una cabeza de luz
    mm = max(2, int(N * e1))
    g = max(2, int(.0055 * u / S))
    if e3 < 1:
        cv2.polylines(lay, [np.int32(np.round(per[:mm] / S * 16))], e1 >= 1, int(255 * (1 - e3)), g, cv2.LINE_AA, 4)
        de = (per - (cx, cy)) * 1.16 + (cx, cy)               # eco fino por fuera
        cv2.polylines(lay, [np.int32(np.round(de[max(0, mm - N // 3 if e1 < 1 else 0):mm] / S * 16))], e1 >= 1, int(92 * (1 - e3)), max(1, g // 3), cv2.LINE_AA, 4)
    if e1 < 1:
        cv2.circle(lay, tuple(np.int32(per[mm - 1] / S * 16)), int(.009 * u / S * 16), 255, -1, cv2.LINE_AA, 4)
    r = _rng("chis", k, n)
    for q in range(46):                                       # chispas: saltan de la cabeza al trazar y de todo el borde al estallar
        if e3 > 0:
            p0 = per[r.randint(N)]
            v = (p0 - (cx, cy)); v = v / max(1.0, np.linalg.norm(v)) + r.uniform(-.35, .35, 2)
            a = PE.EASE["out"](e3) * r.uniform(.16, .75) * u
            L, z = .055 * u * (1 - e3) * r.uniform(.4, 1.2), (1 - e3) ** .8
        else:
            t0 = r.rand() * .36
            nac = PE.clamp((loc - t0) / .20)
            pi_ = per[min(N - 1, int(N * PE.EASE["inout"](t0 / .36)))]
            r2 = r.uniform(-1, 1, 2)
            if nac <= 0 or nac >= 1 or q > 26:
                continue
            p0, v = pi_, r2 / max(.2, np.linalg.norm(r2))
            a, L, z = PE.EASE["out"](nac) * r.uniform(.03, .11) * u, .012 * u * (1 - nac), 1 - nac
        a_, b_ = p0 + v * a, p0 + v * (a + L)
        cv2.line(lay, tuple(np.int32(a_ / S * 16)), tuple(np.int32(b_ / S * 16)), int(255 * z), max(1, int(.0032 * u / S)), cv2.LINE_AA, 4)
    if e3 > 0:                                                # anillos que se adelgazan
        for q in range(3):
            ee = PE.clamp(e3 * 1.25 - q * .14)
            if ee > 0:
                rr = (lado * .52 + PE.EASE["out"](ee) * u * (.34 + q * .15)) / S
                cv2.circle(lay, (int(cx / S * 16), int(cy / S * 16)), int(rr * 16), int(255 * (1 - ee) ** 1.3 * (1 - q * .22)), max(1, int(.014 * u * (1 - ee) / S)), cv2.LINE_AA, 4)
    e2 = PE.EASE["inout"](PE.clamp((loc - .32) / .32))         # 2) relleno de abajo arriba, con filo encendido y brillo
    if e2 > 0 and e3 < 1:
        z = 1 + .10 * PE.EASE["out"](e3)
        l2 = int(lado * z)
        y = np.arange(l2, dtype=np.float32)[:, None]
        M = cv2.resize(m, (l2, l2), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
        on = .010 * u * np.sin(np.arange(l2, dtype=np.float32)[None, :] / l2 * 9 + i * .5) * (1 - e2)
        cor = np.clip(y - l2 * (1 - e2) - on + 1, 0, 1)
        filo = np.exp(-((y - l2 * (1 - e2) - on) / (.014 * u)) ** 2) * (e2 < .995)
        t = (y / l2)[..., None]
        tono = np.array(_mz(ch, (255, 255, 255), .34), np.float32) * (1 - t) + np.array(_mz(ch, (0, 0, 0), .16), np.float32) * t
        xx = np.arange(l2, dtype=np.float32)[None, :] / l2
        bri = np.exp(-((xx + y / l2 * .35 - PE.lerp(-.2, 1.7, PE.clamp((loc - .52) / .26))) / .07) ** 2)
        tono = tono + (255 - tono) * np.clip(bri * .75 + filo, 0, 1)[..., None]
        a = (M * cor * (1 - e3) ** .7)[..., None]
        px, py = int(round(cx - l2 / 2.0)), int(round(cy - l2 / 2.0))
        xa, ya, xb, yb = max(0, px), max(0, py), min(W, px + l2), min(H, py + l2)
        a, tono = a[ya - py:yb - py, xa - px:xb - px], tono[ya - py:yb - py, xa - px:xb - px]
        f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - a) + tono * a
        sm = cv2.resize((M * cor * 255).astype(np.uint8), (max(1, l2 // S), max(1, l2 // S)), interpolation=cv2.INTER_AREA)
        hal = np.zeros_like(lay); sy, sx = int(py / S), int(px / S)
        hal[max(0, sy):sy + sm.shape[0], max(0, sx):sx + sm.shape[1]] = sm[max(0, -sy):max(0, -sy) + min(sm.shape[0], lay.shape[0] - sy), max(0, -sx):max(0, -sx) + min(sm.shape[1], lay.shape[1] - sx)]
    else:
        hal = np.zeros_like(lay)
    q8 = lambda im, sg: cv2.resize(cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), max(.8, sg / 8)), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    f += (q8(lay, .012 * u) * 1.5 + q8(lay, .045 * u) * 1.3 + q8(hal, .055 * u) * .42 * (1 - e3)) * col
    nu = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    f = f * (1 - nu) + (col * .45 + 255 * .55) * nu
    out = np.clip(f, 0, 255).astype(np.uint8)
    if n < len(rot):
        px = (.105 if h_ else .125) * u
        y = min(y1 - px * .5, cy + lado * .5 + .135 * u)
        a = PE.clamp((loc - .36) / .10) * (1 - PE.clamp(e3 * 1.8))
        tr = PE.lerp(.10, -.03, PE.EASE["out"](PE.clamp((loc - .36) / .22)))
        t = rot[n]
        xx = cx - _anc(t, px, "Black", tr) / 2                 # las letras se juntan al entrar
        for c in t:
            _tx(out, c, xx, y, px, "Black", "#ffffff", 0, None, "l", a)
            xx += _anc(c, px, "Black", 0) + tr * px
    return _grano(out, i, 6)


# ----------------------------------------------------------------------------- muro curvo
def pc_muro(R, s, i, k):
    """Se arma un mosaico plano y se proyecta por dentro de un cilindro: el centro queda lejos y las orillas se vienen encima."""
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    srcs = s["srcs"]
    cols, rows = s.get("cols", 9 if PE.fmt(W, H) == "h" else 5), s.get("rows", 5 if PE.fmt(W, H) == "h" else 8)
    cw, chh = (300, 188) if not v else (300, 200)
    gp = 9
    r = _rng("muro", k)
    N = cols * rows
    ctr = np.array([math.hypot(((q % cols) + .5) / cols - .5, ((q // cols) + .5) / rows - .5) for q in range(N)])
    orden = np.argsort(np.argsort(ctr * .9 + r.rand(N) * .7))          # del centro hacia afuera, con azar
    cada = s.get("cascada", max(.12, s["dur"] * .42 / N))
    # --- miniaturas vivas: un cuadro nuevo de cada clip cada 2 cuadros
    t = (i // 2 * 2) / float(R.fps)
    mini = []
    for q, src in enumerate(srcs):
        so = R.source(src)
        L = (so.n / float(so.sfps)) if getattr(so, "n", 0) else 0
        tt = (.2 + q * .11 + t * min(1.0, max(.2, (L - .5)) / max(.1, s["dur"] / float(R.fps)))) if L else 0
        mini.append(_clip(R, src, tt, cw - gp, chh - gp))
    m = _mrr(cw - gp, chh - gp, 9)[..., None]
    fon = _bgr(s.get("fondo", "#0b0b0d"))
    mos = np.empty((rows * chh, cols * cw, 3), np.uint8); mos[:] = fon
    nudo = _mz(fon, (255, 255, 255), .05)
    for q in range(N):
        c_, r_ = q % cols, q // cols
        xa, ya = c_ * cw + gp // 2, r_ * chh + gp // 2
        z = mos[ya:ya + chh - gp, xa:xa + cw - gp]
        lo = i - orden[q] * cada
        a = PE.clamp((lo + 1) / 4.0)
        z[:] = (z * (1 - m) + np.array(nudo, np.float32) * m).astype(np.uint8)            # hueco apagado, como monitor sin señal
        if a > 0:
            im = mini[(c_ * max(1, len(mini) // 2) + r_ * (1 if len(mini) < 5 else 2) + r_ // 3) % len(mini)].astype(np.float32) * float(.90 + .16 * _rng("mb", q).rand())
            if lo < 5:                                        # se prende con un fogonazo
                im = im + (255 - im) * (.75 * (1 - lo / 5.0))
            z[:] = np.clip(z * (1 - m * a) + im * m * a, 0, 255).astype(np.uint8)
    # --- proyección: rayo de la cámara contra el cilindro (eje vertical en apaisado, horizontal en vertical)
    cur = float(s.get("curva", 1.1))
    p = i / float(max(1, s["dur"] - 1))

    def mapa():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a, b = ((xx - W / 2.0), (yy - H / 2.0)) if not v else ((yy - H / 2.0), (xx - W / 2.0))
        F = .60 * max(W, H)
        c0 = min(.80, .50 * cur)                              # qué tan atrás del eje está la cámara: más atrás, más curva
        dx, dz = a / F, np.ones_like(a)
        A, B, C = dx * dx + dz * dz, -2 * c0 * dz, c0 * c0 - 1
        ts = (-B + np.sqrt(np.maximum(B * B - 4 * A * C, 0))) / (2 * A)
        th = np.arctan2(ts * dx, ts * dz - c0)
        return [th.astype(np.float32), (ts * b / F).astype(np.float32), ts.astype(np.float32)]
    th, hh, dist = _memo(("mcil", W, H, v, cur), mapa)
    paso = (.235 if not v else .185)                          # ángulo de cada celda sobre el cilindro
    alt = paso * (chh / float(cw) if not v else cw / float(chh))
    gir = PE.lerp(-.10, .10, p) * s.get("deriva", 1.0)
    nc, nr = (cols, rows) if not v else (rows, cols)
    U, V = (th + gir) / paso + nc / 2.0, hh / alt * (1 - .06 * p) + nr / 2.0
    if not v:
        mx, my = np.mod(U, nc) * cw, np.mod(V, nr) * chh
    else:
        mx, my = np.mod(V, nr) * cw, np.mod(U, nc) * chh
    f = cv2.remap(mos, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def luz():
        an = np.abs(th) / max(.1, float(np.abs(th).max()))
        l = .80 + .42 * np.clip(an, 0, 1) ** 1.5 - .62 * np.clip(an - .80, 0, 1) / .20       # sube hacia las orillas y cae al final
        return cv2.merge([np.clip(l * 128, 0, 255).astype(np.uint8)] * 3)
    f = cv2.multiply(f, _memo(("mluz", W, H, v, cur), luz), scale=1 / 128.0)
    sm = cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    f = cv2.addWeighted(f, 1.0, cv2.resize(cv2.GaussianBlur(sm, (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR), .20, 0)
    if s.get("palabra"):
        t0 = s.get("palabra_en", int(s["dur"] * .46))
        if i >= t0:
            lo = i - t0
            e = PE.EASE["out"](PE.clamp((lo + 1) / 7.0))

            def velo():
                yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
                d = np.hypot((xx * 8 - W / 2.0) / (.62 * W if not v else .85 * W), (yy * 8 - H * (.5 if not v else .46)) / (.52 * H if not v else .30 * H))
                return cv2.resize(np.clip(1.10 - d, 0, 1) ** .8, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
            f = (f * (1 - .18 * e) * (1 - np.clip(_memo(("mvel", W, H), velo), 0, 1) * .66 * e)).astype(np.uint8)
            px, ls = _cabe(s["palabra"], "Black", (x1 - x0) * (.80 if not v else 1.0), (.46 if not v else .24) * H, -.055, .94, .50 * u, 2)
            for q, l in enumerate(ls):
                _tx(f, l, W / 2, H * (.5 if not v else .46) + (q - (len(ls) - 1) / 2.0) * px * .94, px, "Black", s.get("color", "#ffffff"), -.055, None, "c", PE.clamp((lo + 1) / 2.0), 1 + .34 * (1 - e))
    return _grano(f, i, 5)


# ----------------------------------------------------------------------------- alejamiento a tríptico
def pc_triptico(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    x0, y0, x1, y1 = _seg(W, H)
    ini, al = s.get("inicio", 6), float(s.get("aleja", 20))
    e = PE.EASE["inout"](PE.clamp((i - ini) / al))
    fon = s.get("fondo", "#1a1714")
    f = _papel(W, H, fon, 33, 12, .55)
    lados = list(s.get("lados", [s["src"], s["src"]]))[:2]
    lados += [s["src"]] * (2 - len(lados))
    mar = s.get("marco", "#f6f0e2")
    bo, gap = .016 * u, .030 * u
    rot = s.get("rotulos")
    if not v:                                                 # tres hojas altas que llenan el ancho; rótulo al pie
        pw = min(s.get("final", .31) * W, (W - 2 * .045 * W - 2 * gap) / 3.0) - 2 * bo
        ph = (.76 if rot else .84) * H - 2 * bo
        cy = H * (.455 if rot else .5)
        cen = [(W / 2 + j * (pw + 2 * bo + gap), cy) for j in (-1, 0, 1)]
    else:                                                     # tres hojas anchas apiladas; rótulo dentro de cada una
        pw = .86 * W - 2 * bo
        ph = min(s.get("final", .30) * .70 * H, (.70 * H - 2 * gap) / 3.0) - 2 * bo
        cy = H * .445
        cen = [(W / 2, cy + j * (ph + 2 * bo + gap)) for j in (-1, 0, 1)]
    cv_, ch_ = PE.lerp(W, pw, e), PE.lerp(H, ph, e)
    b = PE.lerp(0, bo, PE.clamp(e * 1.6))
    fps = float(R.fps)

    def hoja(src, cx, cy_, w, h, t0, giro=0.0, z=1.0, b_=None):
        b_ = bo if b_ is None else b_
        q = _rect_q(cx, cy_, w + 2 * b_, h + 2 * b_, giro)
        _sombra_q(f, q, .030 * u, .55, 0, .020 * u); _sombra_q(f, q, .008 * u, .40, 0, .006 * u)
        im = _vid(R, s, src, i, max(2, round(w)), max(2, round(h)), t0, (z, z))
        if b_ >= 1:
            p = _papel(int(w + 2 * b_), int(h + 2 * b_), mar, 34, 6, .04) if e >= 1 else _lleno(int(w + 2 * b_), int(h + 2 * b_), mar)
            y_, x_ = int(b_), int(b_)
            p[y_:y_ + im.shape[0], x_:x_ + im.shape[1]] = im[:p.shape[0] - y_, :p.shape[1] - x_]
            _marco(p, x_, y_, x_ + im.shape[1], y_ + im.shape[0], 1, (40, 36, 34), .5)
        else:
            p = im
        if giro or p.shape[0] < 4:
            _pega_q(f, p, q)
        else:
            x_, y_ = int(round(cx - p.shape[1] / 2.0)), int(round(cy_ - p.shape[0] / 2.0))
            _pon(f, x_, y_, _mrr(p.shape[1], p.shape[0], 0), p)
    for j, src in ((0, lados[0]), (2, lados[1])):             # las de los lados llegan después, con giro que se endereza
        a = PE.clamp((i - ini - al * .38 - (3 if j else 0)) / (al * .72))
        if a > 0:
            ea = _sale(a, .8)
            d = (1 - ea) * (1 if j else -1)
            cx, cy_ = cen[j]
            hoja(src, cx + (d * W * .42 if not v else 0), cy_ + (d * H * .36 if v else 0), pw, ph, s.get("in_lados", .6), d * 7, 1.02)
    hoja(s["src"], PE.lerp(W / 2, cen[1][0], e), PE.lerp(H / 2, cen[1][1], e), cv_, ch_, s.get("in", 0), 0, 1.0, b)
    if rot:
        t0 = ini + al * .95
        for j, r_ in zip((0, 1, 2), rot):
            el = _e(i, t0 + (1, 0, 2)[j] * 2, 9)
            if el <= 0:
                continue
            cx, cy_ = cen[j]
            if not v:
                pt = .044 * u
                y = cy_ + ph / 2 + bo + .062 * u
                _tx(f, r_, cx, y + (1 - el) * .02 * u, pt, "ExtraBold", mar, .10, pw * .95, "c", el)
            else:                                             # sobre la imagen: velo al pie y nombre grande
                hv = int(ph * .52)
                xa, ya = int(cx - pw / 2), int(cy_ + ph / 2 - hv)
                g = (np.linspace(0, 1, hv, dtype=np.float32) ** 1.4 * .68 * el)[:, None]
                _pon(f, xa, ya, np.repeat(g, int(pw), 1), (12, 10, 10))
                _tx(f, r_, cx - pw / 2 + .035 * u, cy_ + ph / 2 - .055 * u + (1 - el) * .02 * u, .062 * u, "Black", "#ffffff", -.02, pw * .9, "l", el)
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


def pc_hoja(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) != "h"
    base = _vid(R, s, s["src"], i, W, H, s.get("in", 0))
    barre = s.get("barre", 14)
    e = PE.EASE["inout"](PE.clamp((i + 1) / float(barre)))
    esc = 1.5
    Lw, Lh = int(W * esc), int(H * esc)                       # la hoja es más grande que el cuadro: la cámara la recorre
    pap, tin = s.get("papel", "#efe8d8"), s.get("tinta", "#1a1612")
    mx = int(Lw * (.055 if not v else .070))
    if not v:
        fx0, fy0, fw, fh = mx, int(Lh * .335), int(Lw * .455), int(Lh * .545)
    else:
        fx0, fy0, fw, fh = mx, int(Lh * .325), Lw - 2 * mx, int(Lh * .315)

    def pagina():
        h = _papel(Lw, Lh, pap, 17, 9, .06)
        U = min(Lw, Lh)
        gr = max(2, int(U * .0022))
        cab, tit = s.get("cabecera", "EL INFORME"), s.get("titulo", "Lo que nadie vio venir")
        yc = Lh * (.072 if not v else .100)
        pc = min(U * (.082 if not v else .115), 100.0 * (Lw - 2 * mx) * (.62 if not v else .96) / _anc(cab, 100, "Black", -.02))
        _tx(h, cab, mx, yc, pc, "Black", tin, -.02)
        if not v:
            _tx(h, s.get("fecha", "Edición especial"), Lw - mx, yc, U * .026, CURS, tin, 0, None, "r")
        yl = yc + pc * .62
        _caja(h, mx, yl, Lw - mx, yl + gr * 3, 0, tin); _caja(h, mx, yl + gr * 5.5, Lw - mx, yl + gr * 6.5, 0, tin)
        a0, a1 = yl + gr * 6.5, fy0 - U * .012
        pt, tl = _cabe(tit, SERIF, Lw - 2 * mx, (a1 - a0) * .90, -.022, .98, U * (.150 if not v else .150), 1 if not v else 2)
        y = (a0 + a1) / 2 - (len(tl) - 1) * pt * .49 + U * .004
        for q, l in enumerate(tl):
            _tx(h, l, mx, y + q * pt * .98, pt, SERIF, tin, -.022, Lw - 2 * mx + 6)
        ws = s["texto"].split() if s.get("texto") else TXT_HOJA.split() * 2           # tu texto va una sola vez
        px = U * (.0222 if not v else .0290)
        gc = Lw * .024
        if not v:
            xa, y_a, y_b = fx0 + fw + gc * 1.3, fy0, Lh * .945
            wc = (Lw - mx - xa - gc) / 2.0
            cs = [(xa, y_a), (xa + wc + gc, y_a)]
        else:
            y_a, y_b = fy0 + fh + U * .085, Lh * .955
            wc = (Lw - 2 * mx - gc) / 2.0
            cs = [(mx, y_a), (mx + wc + gc, y_a)]
        _tx(h, s.get("pie_foto", "El paso, la mañana del cambio."), fx0, fy0 + fh + U * .030, U * (.028 if not v else .036), CURS, tin, 0, fw)
        cap = ws[0][:1].upper()                               # capitular de tres renglones
        pq = px * 1.42 * 3.02 / .70
        wq = _tx(h, cap, cs[0][0] - pq * .02, cs[0][1] + px * 1.42 * 2 + px * .78, pq, SERIF, s.get("acento", "#c23a22"), 0, None, "l", 1.0, 1.0, True) + px * .35
        ws = [w_ for w_ in [ws[0][1:]] + ws[1:] if w_]
        y0_ = cs[0][1] + px * .78
        for q in range(3):
            lin, n = [], 0
            while n < len(ws) and _anc(" ".join(lin + [ws[n]]), px, LECT, 0) <= wc - wq:
                lin.append(ws[n]); n += 1
            hu = (wc - wq - sum(_anc(p, px, LECT, 0) for p in lin)) / max(1, len(lin) - 1)
            xx = cs[0][0] + wq
            for p in lin:
                _tx(h, p, xx, y0_ + q * px * 1.42, px, LECT, tin, 0, None, "l", 1.0, 1.0, True)
                xx += _anc(p, px, LECT, 0) + hu
            ws = ws[n:]
        ws = _columna(h, ws, cs[0][0], y0_ + 3 * px * 1.42, wc, y_b, px, tin)
        _columna(h, ws, cs[1][0], y0_, wc, y_b, px, tin)
        _caja(h, cs[1][0] - gc / 2, y_a, cs[1][0] - gc / 2 + max(1, gr * .5), y_b, 0, tin, .45)
        _marco(h, fx0 - gr, fy0 - gr, fx0 + fw + gr, fy0 + fh + gr, gr, tin, .9)
        return h
    hoja = _memo(("hoja", Lw, Lh, s.get("titulo"), s.get("cabecera"), s.get("texto"), s.get("fecha"), s.get("pie_foto"), s.get("acento"), pap, tin), pagina).copy()
    ft = _vid(R, dict(s), s.get("src2", s["src"]), i, fw, fh, s.get("in2", .3), (1.0, 1.08))
    hoja[fy0:fy0 + fh, fx0:fx0 + fw] = cv2.multiply(ft, _memo(("vf", fw, fh, pap), lambda: _papel(fw, fh, _mz(pap, (255, 255, 255), .5), 41, 14, 0)), scale=1 / 255.0)     # la «foto» es video, teñida por el papel
    # --- cámara: cabeza de la página → foto → columnas, con giro mínimo que se endereza
    t = PE.clamp((i - barre * .55) / float(max(1, s["dur"] - barre * .55)))
    c0 = (Lw * .5, Lh * (.5 if not v else .47), 1 / esc * 1.02)
    if not v:
        ks = [(0, Lw * .36, Lh * .36, .84), (.30, Lw * .355, Lh * .40, .88), (.72, Lw * .47, Lh * .60, .98), (1, Lw * .60, Lh * .62, 1.02)]
    else:
        ks = [(0, Lw * .50, Lh * .335, .695), (.30, Lw * .50, Lh * .365, .715), (.72, Lw * .40, Lh * .53, .88), (1, Lw * .35, Lh * .61, .95)]
    j = max(q for q in range(len(ks)) if t >= ks[q][0])
    a, b = ks[j], ks[min(j + 1, len(ks) - 1)]
    ee = PE.EASE["inout"]((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 0
    ccx, ccy, z = [PE.lerp(a[q], b[q], ee) for q in (1, 2, 3)]
    hw, hh = W / (2 * z), H / (2 * z)                          # nunca se sale del papel
    ccx, ccy = float(np.clip(ccx, hw, Lw - hw)), float(np.clip(ccy, hh, Lh - hh))
    g = math.radians(PE.lerp(-1.1, .5, PE.EASE["inout"](t)))
    zc, zs = z * 1.03 * math.cos(g), z * 1.03 * math.sin(g)
    M = np.float32([[zc, -zs, W / 2.0 - zc * ccx + zs * ccy], [zs, zc, H / 2.0 - zs * ccx - zc * ccy]])
    vista = cv2.warpAffine(hoja, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    vista = _vin(vista, .82, .5, .5)
    if e >= 1:
        return vista
    # --- barrido: la hoja entra con la orilla enrollada, más clara por el reverso, y tira sombra sobre la escena
    d = int(e * (W + .10 * W))
    rl = int(.085 * u * (1 - e * .5)) + 6
    sg = int(.10 * u)
    som = np.zeros((W,), np.float32)
    xa = min(W, d); som[xa:min(W, d + sg)] = (np.linspace(1, 0, sg, dtype=np.float32) ** 1.6)[:max(0, min(W, d + sg) - xa)] * .62
    base = (base * (1 - som[None, :, None])).astype(np.uint8)
    pl = min(W, max(0, d - rl))
    if pl > 0:
        base[:, :pl] = vista[:, W - pl:]
        cu = min(pl, int(.12 * u))                            # la hoja se oscurece antes de doblar
        base[:, pl - cu:pl] = (base[:, pl - cu:pl] * (1 - .24 * np.linspace(0, 1, cu, dtype=np.float32) ** 2)[None, :, None]).astype(np.uint8)
    xs = np.arange(max(0, d - rl), min(W, d))
    if len(xs):
        q = (xs - (d - rl)) / float(rl)
        lz = .70 + .42 * np.sin(np.clip(q * 1.12, 0, 1) * math.pi) ** .8 - .30 * np.clip(q - .82, 0, 1) / .18
        base[:, xs] = np.clip(_memo(("rev", H, pap), lambda: _papel(240, H, _mz(pap, (255, 255, 255), .25), 43, 8, 0))[:, (q * 200).astype(int)] * lz[None, :, None], 0, 255).astype(np.uint8)
    return base


# ----------------------------------------------------------------------------- match cut en el mismo marco
def pc_matchcut(R, s, i, k):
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


SHOTS = {"pc_objeto3d": pc_objeto3d, "pc_cartel": pc_cartel, "pc_diagonal": pc_diagonal, "pc_tarjeta": pc_tarjeta, "pc_zigzag": pc_zigzag,
         "pc_partida": pc_partida, "pc_cierre": pc_cierre, "pc_revelado": pc_revelado, "pc_apertura": pc_apertura, "pc_emblemas": pc_emblemas,
         "pc_muro": pc_muro, "pc_triptico": pc_triptico, "pc_hoja": pc_hoja, "pc_matchcut": pc_matchcut}
GFX = {}
TRANS = {}
POST = {}
