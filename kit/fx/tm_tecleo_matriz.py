"""tm_tecleo_matriz: «tipografía tecleada con matriz de puntos» (referencia x2135465401618223314, 16:9 a 60 fps).

Pieza de pura tipografía: frases que se teclean con cursor sobre papel con líneas de barrido o sobre negro, golpes de
una palabra enorme hecha de celdas (matriz de caracteres), una caja de texto inclinada sobre capturas que cambian cada
0.2 s, una pila de tarjetas que entierra la frase, y figuras de luz (ráfaga radial, llama, anillo, cohete y humo) pasadas
por la misma matriz. Todo lleva el mismo acabado: líneas de barrido, franja de color en los bordes y viñeta.

Registra:
  SHOTS tm_tecleo    frase tecleada (papel, negro o color), con rueda de dígitos, nubes y destellos de matriz
        tm_golpe     letras blancas en cajas inclinadas sobre un arco, con contornos rojos, guía punteada y coordenadas
        tm_caja      caja de texto inclinada sobre capturas borrosas que cambian cada N cuadros; la frase se teclea a través
        tm_pila      tarjetas que entran volando hasta tapar la frase; al final se rompe en mosaico
        tm_palabra   palabra enorme en matriz de celdas: destello, alejamiento, cajas por letra, se deshace en puntos
        tm_rafaga    ráfaga radial de pixeles con frase tecleada; una palabra puede desprenderse y crecer
        tm_llama     una o muchas llamas en matriz con texto
        tm_anillo    anillo de puntos de luz que se dibuja y cambia de color
        tm_cohete    cohete pixelado que despega; el humo llena el cuadro y aclara hasta el papel
  POST  tm_matriz    pasa cualquier plano por la matriz de celdas     tm_acabado  líneas de barrido + franja de color + viñeta
Medidas en references/x2135465401618223314/analisis.md. Todo tamaño va en fracción del lado corto: sirve en 16:9, 9:16 y 1:1.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

FDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FAM = {  # familia -> (archivo, peso normal, peso negrita); None = fuente estática
    "arimo": ("fa/Arimo-var.ttf", 430, 700),
    "montserrat": (("Montserrat-Medium.ttf", "Montserrat-ExtraBold.ttf"), None, None),
}
PAPEL = "#d8dad7"      # medido: centro (216, 218, 215) BGR; esquina (158, 160, 157)
TINTA = "#0d0d0f"
ROJO = (40, 40, 225)   # contorno de las cajas (BGR)
_fc, _cache = {}, {}


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _font(fam, px, bold=False):
    px = max(4, int(px))
    key = (fam, px, bold)
    if key not in _fc:
        fn, wn, wb = FAM.get(fam, FAM["arimo"])
        if isinstance(fn, tuple):
            f = ImageFont.truetype(os.path.join(FDIR, fn[1 if bold else 0]), px)
        else:
            f = ImageFont.truetype(os.path.join(FDIR, fn), px)
            try:
                f.set_variation_by_axes([wb if bold else wn])
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]


def _col(h):
    return PE.hex2bgr(h) if isinstance(h, str) else tuple(h)


def _texto(txt, px, fam="arimo", bold=False, color=(255, 255, 255), track=-0.02):
    """Texto a RGBA (BGR + alfa). Devuelve (img, avances acumulados por letra)."""
    f = _font(fam, px, bold)
    tr = track * px
    adv, x = [0.0], 0.0
    for ch in txt:
        x += f.getlength(ch) + tr
        adv.append(x)
    asc, desc = f.getmetrics()
    pad = int(px * .3)
    im = Image.new("L", (int(x) + 2 * pad + 2, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for n, ch in enumerate(txt):
        d.text((pad + adv[n], pad), ch, font=f, fill=255)
    a = np.asarray(im)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = color
    out[..., 3] = a
    return out, adv, pad


def _pega(dst, rgba, x, y, alpha=1.0):
    """Pega rgba con su esquina superior izquierda en (x, y)."""
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4].astype(np.float32) * (alpha / 255.0)
    d = dst[y0:y1, x0:x1]
    d[..., :3] = (d[..., :3] * (1 - a) + src[..., :3] * a).astype(np.uint8)
    if d.shape[2] == 4:
        d[..., 3] = np.maximum(d[..., 3], (a[..., 0] * 255).astype(np.uint8))


# ----------------------------------------------------------------------------- acabado y matriz
def _papel(W, H, color=PAPEL):
    key = ("papel", W, H, color)
    if key not in _cache:
        c = np.array(_col(color), np.float32)
        u = PE.corto(W, H)
        r = _rng("papel", W, H)
        # cepillado horizontal: ruido estirado a lo ancho
        n = cv2.resize(r.rand(max(8, H // 2), 6).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        n = (n - .5) * 14
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vig = 1 - .27 * np.clip(d / 1.35, 0, 1) ** 1.6
        f = (c[None, None] + n[..., None]) * vig[..., None]
        _cache[key] = np.clip(f, 0, 255).astype(np.uint8)
    return _cache[key].copy()


def _barrido(f, fuerza=1.0):
    """Líneas de barrido (periodo ≈ 0.0082 del lado corto: 9 px a 1080) + franja de color lateral."""
    H, W = f.shape[:2]
    key = ("scan", W, H)
    if key not in _cache:
        per = max(3.0, .0082 * PE.corto(W, H))
        y = np.arange(H, dtype=np.float32)
        _cache[key] = (1 - .055 * (0.5 + 0.5 * np.sin(2 * np.pi * y / per)))[:, None, None]
    out = (f.astype(np.float32) * (1 - (1 - _cache[key]) * fuerza))
    return np.clip(out, 0, 255).astype(np.uint8)


def acabado(f, ca=1.0, scan=1.0):
    """El acabado común: franja roja/azul que crece hacia los lados y líneas de barrido."""
    H, W = f.shape[:2]
    px = max(1, int(round(.0016 * PE.corto(W, H) * ca)))
    if ca > 0:
        b, g, r = cv2.split(f)
        M1 = np.float32([[1 + 2.0 * px / W, 0, -px], [0, 1, 0]])
        M2 = np.float32([[1 - 2.0 * px / W, 0, px], [0, 1, 0]])
        r = cv2.warpAffine(r, M1, (W, H), borderMode=cv2.BORDER_REPLICATE)
        b = cv2.warpAffine(b, M2, (W, H), borderMode=cv2.BORDER_REPLICATE)
        f = cv2.merge([b, g, r])
    return _barrido(f, scan) if scan > 0 else f


def _atlas(c):
    """Niveles de la matriz: vacío, punto, cuadrito, caja con X tenue, caja con X, caja llena."""
    key = ("atlas", c)
    if key not in _cache:
        t = np.zeros((6, c, c), np.float32)
        m = max(1, c // 8)
        cv2.circle(t[1], (c // 2, c // 2), max(1, c // 7), .55, -1, cv2.LINE_AA)
        cv2.rectangle(t[2], (c // 2 - c // 5, c // 2 - c // 5), (c // 2 + c // 5, c // 2 + c // 5), .8, -1)
        for k, (v, lw) in ((3, (.62, 1)), (4, (.92, 1))):
            cv2.rectangle(t[k], (m, m), (c - 1 - m, c - 1 - m), v, 1)
            cv2.line(t[k], (m, m), (c - 1 - m, c - 1 - m), v, lw, cv2.LINE_AA)
            cv2.line(t[k], (c - 1 - m, m), (m, c - 1 - m), v, lw, cv2.LINE_AA)
        t[5] = .5
        cv2.rectangle(t[5], (m, m), (c - 1 - m, c - 1 - m), 1.0, -1)
        _cache[key] = t
    return _cache[key]


def matriz(img, celda=None, gana=1.0, fondo=None, umbral=.06):
    """Pasa una imagen por la matriz de celdas. celda en px (por defecto 0.0115 del lado corto: 12-13 px a 1080)."""
    H, W = img.shape[:2]
    c = int(celda or max(5, round(.0115 * PE.corto(W, H))))
    rows, cols = int(math.ceil(H / c)), int(math.ceil(W / c))
    sm = cv2.resize(img, (cols, rows), interpolation=cv2.INTER_AREA)
    lum = sm.astype(np.float32).max(2) / 255.0 * gana
    idx = np.clip(((lum - umbral) / (1 - umbral) * 5.999), 0, 5).astype(np.int32)
    idx[lum < umbral] = 0
    at = _atlas(c)
    mask = at[idx].transpose(0, 2, 1, 3).reshape(rows * c, cols * c)[:H, :W]
    colr = sm.astype(np.float32) / np.maximum(lum[..., None] * 255.0 / gana, 1e-3) * 255.0   # color a tope: el brillo lo pone la celda
    colr = cv2.resize(np.clip(colr, 0, 255).astype(np.uint8), (cols * c, rows * c), interpolation=cv2.INTER_NEAREST)[:H, :W]
    out = colr.astype(np.float32) * mask[..., None]
    if fondo is not None:
        out = out + np.array(fondo, np.float32)[None, None] * (1 - mask[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)


def _ruido(W, H, esc, seed, t=0.0):
    """Ruido suave (0..1) de escala esc px, que se desliza con t."""
    key = ("ruido", W, H, esc, seed)
    if key not in _cache:
        r = _rng("ruido", seed)
        gw, gh = max(2, int(W / esc) + 3), max(2, int(H / esc) + 3)
        _cache[key] = r.rand(gh * 2, gw * 2).astype(np.float32)
    base = _cache[key]
    gh, gw = base.shape[0] // 2, base.shape[1] // 2
    oy, ox = (t * .37) % gh, (t * .21) % gw
    M = np.float32([[1, 0, -ox], [0, 1, -oy]])
    sub = cv2.warpAffine(base, M, (gw, gh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return cv2.resize(sub, (W, H), interpolation=cv2.INTER_CUBIC)


def _fbm(W, H, esc, seed, t=0.0):
    return np.clip(.55 * _ruido(W, H, esc, seed, t) + .3 * _ruido(W, H, esc / 2.3, seed + 1, t * 1.7) + .15 * _ruido(W, H, esc / 5, seed + 2, t * 2.6), 0, 1)


# ----------------------------------------------------------------------------- tecleo
def _linea(s, W, H, i, texto=None, visibles=None, color=None, tam=None, pos=None, cursor=True, alpha=1.0, bold=None):
    """Dibuja la frase del plano con las letras que ya «se teclearon». Devuelve la capa RGBA a cuadro completo y la caja de tinta."""
    u = PE.corto(W, H)
    txt = s.get("texto", "") if texto is None else texto
    px = (tam or s.get("tam", .085)) * u
    fam = s.get("fuente", "arimo")
    bold = s.get("negrita", False) if bold is None else bold
    col = _col(color or s.get("color", TINTA))
    x0s, y0s, x1s, y1s = PE.area_segura(W, H)
    maxw = (x1s - x0s) * W
    img, adv, pad = _texto(txt, px, fam, bold, col, s.get("tracking", -0.02))
    if adv[-1] > maxw:                                  # nunca se sale del área segura
        px *= maxw / adv[-1]
        img, adv, pad = _texto(txt, px, fam, bold, col, s.get("tracking", -0.02))
    cx, cy = pos or s.get("pos", (.5, .5))
    n = len(txt) if visibles is None else max(0, min(len(txt), visibles))
    f = _font(fam, px, bold)
    asc, desc = f.getmetrics()
    x = cx * W - adv[-1] / 2 - pad
    y = cy * H - (asc + desc) / 2 - pad + .04 * px
    lay = np.zeros((H, W, 4), np.uint8)
    part = img.copy()
    part[:, int(pad + adv[n]) + (2 if n == len(txt) else 0):, 3] = 0
    _pega4(lay, part, x, y)
    if cursor and (visibles is not None) and ((i // max(1, s.get("parpadeo", 18))) % 2 == 0 or n < len(txt)):
        cw = max(2, int(px * (.5 if s.get("cursor", "|") == "_" else .045)))
        ch = max(2, int(px * (.06 if s.get("cursor", "|") == "_" else .95)))
        cxp = int(x + pad + adv[n] + px * .06)
        cyp = int(y + pad + asc - (ch if s.get("cursor", "|") == "_" else asc * .86) + (px * .02 if s.get("cursor", "|") == "_" else 0))
        cv2.rectangle(lay, (cxp, cyp), (cxp + cw, cyp + ch), col + (255,), -1)
    if alpha < 1:
        lay[..., 3] = (lay[..., 3] * alpha).astype(np.uint8)
    return lay, (x + pad, y + pad, adv, px, asc)


def _pega4(lay, rgba, x, y):
    h, w = rgba.shape[:2]
    H, W = lay.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    m = src[..., 3] > lay[y0:y1, x0:x1, 3]
    lay[y0:y1, x0:x1][m] = src[m]


def _sobre(f, lay):
    a = lay[..., 3:4].astype(np.float32) / 255.0
    return (f * (1 - a) + lay[..., :3] * a).astype(np.uint8)


def _n_teclas(s, i):
    """Cuántas letras van en el cuadro i. cada = cuadros por letra (medido: 4 en el reloj, 2 en las frases, a 60 fps)."""
    if s.get("listo"):
        return None
    cada = float(s.get("cada", 2))
    return int(max(0, (i - s.get("inicio", 0)) / cada + 1)) if i >= s.get("inicio", 0) else 0


def _fondo(s, W, H, i):
    fo = s.get("fondo", "papel")
    if fo == "papel":
        return _papel(W, H, s.get("papel", PAPEL))
    if fo == "negro":
        return np.zeros((H, W, 3), np.uint8)
    return np.full((H, W, 3), _col(fo), np.uint8)


def tm_tecleo(R, s, i, k):
    W, H = R.W, R.H
    f = _fondo(s, W, H, i)
    if s.get("nubes"):                                   # nubes claras que se disuelven (cierre)
        nb = s["nubes"]
        a = PE.clamp(1 - i / float(nb.get("dur", 40))) * nb.get("fuerza", .6)
        if a > 0:
            n = _fbm(W, H, .32 * PE.corto(W, H), 77, i * .4)
            tint = np.array(_col(nb.get("color", "#b9b3d6")), np.float32)
            m = (np.clip((n - .45) * 3.2, 0, 1) * a)[..., None]
            f = (f * (1 - m) + tint[None, None] * m).astype(np.uint8)
    rueda = s.get("rueda")
    if rueda and i >= rueda["en"]:
        # los dígitos que cambian ruedan hacia arriba, de derecha a izquierda, con el anterior en fantasma
        a, b = s["texto"], rueda["a"]
        lay, (x0, y0, adv, px, asc) = _linea(s, W, H, i, texto="".join(ch if ch == b[n] else " " for n, ch in enumerate(a)), cursor=False)
        f = _sobre(f, lay)
        camb = [n for n in range(len(a)) if a[n] != b[n]][::-1]
        paso, dur = rueda.get("paso", 4), rueda.get("dur", 12)
        for q, n in enumerate(camb):
            p = PE.EASE["inout"](PE.clamp((i - rueda["en"] - q * paso) / float(dur)))
            for ch, off, al in ((a[n], -p, 1 - p), (b[n], 1 - p, p)):
                if al <= 0.02:
                    continue
                g, _, pad = _texto(ch, px, s.get("fuente", "arimo"), s.get("negrita", False), _col(s.get("color", TINTA)), 0)
                _pega(f, g, x0 + adv[n] - pad, y0 - pad + off * px * .55, al)
    else:
        lay, _ = _linea(s, W, H, i, visibles=_n_teclas(s, i), cursor=s.get("con_cursor", True))
        f = _sobre(f, lay)
    for a0, n in s.get("destellos", []):                 # la misma imagen en matriz durante n cuadros
        if a0 <= i < a0 + n:
            f = matriz(f, gana=1.0, fondo=(40, 40, 40))
    return acabado(f, s.get("ca", 1.0), s.get("scan", 1.0))


# ----------------------------------------------------------------------------- golpe: letras en cajas sobre un arco
def _letras_arco(txt, W, H, alto, curva, giro, sep=1.0, fam="arimo"):
    """Centro, ángulo y tamaño de cada letra sobre un arco cóncavo (los extremos suben y se inclinan hacia afuera)."""
    u = PE.corto(W, H)
    px = alto * u
    f = _font(fam, px, True)
    ws = [f.getlength(ch) for ch in txt]
    esp = px * .1 * sep
    total = sum(ws) + esp * (len(txt) - 1)
    x0s, _, x1s, _ = PE.area_segura(W, H)
    k = min(1.0, (x1s - x0s) * W * 1.04 / total)
    px, ws, esp, total = px * k, [w * k for w in ws], esp * k, total * k
    out, x = [], W / 2 - total / 2
    for ch, w in zip(txt, ws):
        cx = x + w / 2
        t = (cx - W / 2) / (total / 2)                   # -1..1
        out.append({"ch": ch, "cx": cx, "cy": H / 2 - curva * u * t * t + .04 * u, "ang": giro * t, "w": w, "px": px})
        x += w + esp
    return out


def _caja_letra(f, L, color=(255, 255, 255), contorno=True, dx=0.0, dy=0.0, esc=1.0, extra=0.0, fam="arimo", alpha=1.0, acento=ROJO):
    px = L["px"] * esc
    g, adv, pad = _texto(L["ch"], px, fam, True, color, 0)
    h, w = g.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -(L["ang"] + extra), 1.0)
    g2 = cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_LINEAR)
    _pega(f, g2, L["cx"] + dx - w / 2, L["cy"] + dy - h / 2, alpha)
    if contorno and L["ch"].strip():
        bw, bh = L["w"] * esc * 1.06, px * .98
        a = math.radians(L["ang"] + extra)
        pts = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = sx * bw / 2, sy * bh / 2
            pts.append([L["cx"] + dx + x * math.cos(a) - y * math.sin(a), L["cy"] + dy + x * math.sin(a) + y * math.cos(a)])
        cv2.polylines(f, [np.int32(pts)], True, acento, max(1, int(round(PE.corto(*f.shape[1::-1]) / 720.0))), cv2.LINE_AA)


def _guias(f, Ls, i, seed, W, H):
    """Curva punteada que une los centros y un par de etiquetas con coordenadas (el «andamio» a la vista)."""
    u = PE.corto(W, H)
    pts = [(L["cx"], L["cy"]) for L in Ls if L["ch"].strip()]
    if len(pts) >= 3:
        xs = np.linspace(pts[0][0], pts[-1][0], 90)
        ys = np.interp(xs, [p[0] for p in pts], [p[1] for p in pts]) + np.sin(xs / (W * .05)) * u * .012
        for n in range(0, len(xs) - 1, 2):
            cv2.line(f, (int(xs[n]), int(ys[n])), (int(xs[n + 1]), int(ys[n + 1])), (210, 210, 210), 1, cv2.LINE_AA)
    fnt = PE.mono_font(max(8, int(.014 * u)))
    im = Image.fromarray(f)
    d = ImageDraw.Draw(im)
    r = _rng("guia", seed)
    for n in r.choice(len(Ls), size=min(2, len(Ls)), replace=False):
        L = Ls[int(n)]
        d.text((L["cx"] - L["w"] / 2, L["cy"] - L["px"] * .62), "x:%d y:%d" % (L["cx"] * 1920 / W, L["cy"] * 1080 / H), font=fnt, fill=(235, 235, 235))
    f[:] = np.asarray(im)


def tm_golpe(R, s, i, k):
    W, H = R.W, R.H
    dur = s["dur"]
    f = np.zeros((H, W, 3), np.uint8)
    Ls = _letras_arco(s.get("texto", ""), W, H, s.get("alto", .36), s.get("curva", .11), s.get("giro", 16), fam=s.get("fuente", "arimo"))
    p = i / float(max(dur - 1, 1))
    for n, L in enumerate(Ls):                           # deriva lenta: cada letra respira un poco distinto
        L["ang"] += math.sin(i * .05 + n) * .8
        L["cy"] += math.sin(i * .04 + n * 1.7) * .004 * PE.corto(W, H)
        _caja_letra(f, L, fam=s.get("fuente", "arimo"), acento=_col(s["acento"]) if s.get("acento") else ROJO)
    _guias(f, Ls, i, k, W, H)
    sale = s.get("sale", 8)
    if i >= dur - sale:                                  # se deshace en matriz con tirones laterales
        q = (i - (dur - sale)) / float(sale)
        r = _rng("golpe", k, i // 2)
        c = max(6, int(.022 * PE.corto(W, H)))
        for y in range(0, H, c):
            f[y:y + c] = np.roll(f[y:y + c], int(r.randint(-3, 4) * c * q), axis=1)
        f = matriz(f, celda=c, gana=1.0)
        f[(_rng("gd", k, i).rand(H // c + 1, W // c + 1) < q * .55).repeat(c, 0).repeat(c, 1)[:H, :W]] = 0
    return acabado(f, s.get("ca", 1.6), s.get("scan", .6))


# ----------------------------------------------------------------------------- capturas (fondos y tarjetas)
def _img(R, path, maxw=1280):
    key = ("img", path, maxw)
    if key not in _cache:
        im = cv2.imread(path if os.path.isabs(path) else os.path.join(R.base, path))
        if im is None:
            raise SystemExit("No encuentro la imagen %s (tm_tecleo_matriz)" % path)
        if im.shape[1] > maxw:
            im = cv2.resize(im, (maxw, int(im.shape[0] * maxw / im.shape[1])), interpolation=cv2.INTER_AREA)
        _cache[key] = im
    return _cache[key]


def tm_caja(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    fondos = s["fondos"]
    cada = s.get("cada_fondo", 12)
    n = min(i // cada, len(fondos) - 1)
    r = _rng("caja", k, n)
    im = _img(R, fondos[n])
    # la captura: muy ampliada, inclinada en 3D y fuera de foco hacia un lado
    key = ("cajabg", fondos[n], W, H, k)
    if key not in _cache:
        if len([q for q in _cache if q[0] == "cajabg"]) > 3:
            for q in [q for q in _cache if q[0] == "cajabg"]:
                _cache.pop(q)
        q = PE.quad(im.shape[1], im.shape[0], W, H, s=r.uniform(1.7, 2.3), x=r.uniform(-.25, .25), y=r.uniform(-.2, .25),
                    rz=r.uniform(-7, 7), rx=r.uniform(-28, 28), ry=r.uniform(-34, 34))
        bg = PE.warp(im, q, W, H)
        bl = cv2.GaussianBlur(bg, (0, 0), .012 * u)
        g = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
        if r.rand() < .5:
            g = 1 - g
        _cache[key] = (bg * (1 - g * .9) + bl * (g * .9)).astype(np.uint8)
    f = _cache[key].copy()
    claro = im.mean() > 150                               # sitio claro -> caja clara; sitio oscuro -> caja oscura
    cbox = (245, 245, 245) if claro else (28, 27, 26)
    ctxt = (20, 20, 22) if claro else (245, 245, 245)
    # la caja: rectángulo redondeado dibujado de frente y llevado a 3D
    v = PE.fmt(W, H) == "v"
    bw, bh = int((.86 if v else .62) * W), int((.2 if v else .26) * u * (1.25 if v else 1))
    box = np.zeros((bh, bw, 4), np.uint8)
    rad = int(bh * .16)
    cv2.rectangle(box, (rad, 0), (bw - rad, bh), cbox + (255,), -1)
    cv2.rectangle(box, (0, rad), (bw, bh - rad), cbox + (255,), -1)
    for cx, cy in ((rad, rad), (bw - rad, rad), (rad, bh - rad), (bw - rad, bh - rad)):
        cv2.circle(box, (cx, cy), rad, cbox + (255,), -1, cv2.LINE_AA)
    txt = s.get("texto", "")
    px = bh * .3
    g, adv, pad = _texto(txt, px, s.get("fuente", "arimo"), False, ctxt, -0.02)
    if adv[-1] > bw * .86:
        px *= bw * .86 / adv[-1]
        g, adv, pad = _texto(txt, px, s.get("fuente", "arimo"), False, ctxt, -0.02)
    nvis = _n_teclas(s, i)
    nvis = len(txt) if nvis is None else min(len(txt), nvis)
    g[:, int(pad + adv[nvis]) + 1:, 3] = 0
    _pega(box, g, bh * .22 - pad, bh * .2 - pad)
    cur_x = int(bh * .22 + adv[nvis] + px * .08)
    if (i // 9) % 2 == 0 or nvis < len(txt):
        cv2.rectangle(box, (cur_x, int(bh * .2 + px * .12)), (cur_x + max(1, int(px * .045)), int(bh * .2 + px * 1.02)), ctxt + (255,), -1)
    et = s.get("etiquetas", [["Vista previa", "Dominios"], ["Publicar", "Compartir"], ["principal", "Registros"], ["Desplegar", "Invitar"]])
    e = et[n % len(et)]
    sm, _, p2 = _texto("+   " + "      ".join(e), bh * .12, s.get("fuente", "arimo"), False, tuple(int(c * .55 + cbox[q] * .45) for q, c in enumerate(ctxt)), 0)
    _pega(box, sm, bh * .24 - p2, bh * .7 - p2)
    box[..., 3] = np.where(box[..., 3] > 0, np.maximum(box[..., 3], 1), 0)
    x0s, y0s, x1s, y1s = PE.area_segura(W, H)
    q = PE.quad(bw, bh, W, H, s=1.0, x=r.uniform(-.06, .1) * (0 if v else 1), y=r.uniform(-.16, .06), rz=r.uniform(-4, 4), rx=r.uniform(-10, 10),
                ry=r.uniform(-16, 16), fit="contain", box=(bw, bh))
    wb = PE.warp(box, q, W, H, border=cv2.BORDER_CONSTANT)
    sh = cv2.GaussianBlur(wb[..., 3], (0, 0), .02 * u)
    f = (f * (1 - (sh[..., None] / 255.0) * .45)).astype(np.uint8)
    f = _sobre(f, wb)
    return acabado(f, s.get("ca", 2.2), s.get("scan", .8))


def _tarjeta(R, path, W, H, r, v):
    u = PE.corto(W, H)
    im = _img(R, path, 640)
    tw = int(r.uniform(.3, .46) * (W if not v else W * 1.5))
    th = int(tw * im.shape[0] / im.shape[1])
    card = np.dstack([cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA), np.full((th, tw), 255, np.uint8)])
    return card


def tm_pila(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    f = _fondo(s, W, H, i)
    lay, _ = _linea(s, W, H, i, visibles=None, cursor=False)
    f = _sobre(f, lay)
    tar = s["tarjetas"]
    dur = s["dur"]
    rompe = s.get("rompe", 16)
    n_tot = s.get("cuantas", max(len(tar), 26))
    # entradas: la primera en el cuadro 0, luego cada vez más seguidas (medido: 1 cada 5 cuadros -> varias por cuadro)
    t_in = [(dur - rompe) * .82 * (q / float(n_tot)) ** .62 for q in range(n_tot)]
    zoom = 1 + .22 * PE.EASE["in"](PE.clamp(i / float(dur)))        # la cámara se acerca a la pila
    sombra = np.zeros((H, W), np.float32)
    capas = []
    for q in range(n_tot):
        if i < t_in[q]:
            break
        r = _rng("pila", k, q)
        key = ("tarj", tar[q % len(tar)], W, H, q, k)
        if key not in _cache:
            _cache[key] = _tarjeta(R, tar[q % len(tar)], W, H, r, v)
        card = _cache[key]
        th, tw = card.shape[:2]
        # destino: primero las orillas (deja ver la frase), luego el centro
        ang = r.uniform(0, 2 * math.pi)
        rad = max(0.0, .42 - .42 * (q / float(n_tot)) ** .8) + r.uniform(-.06, .06)
        tx, ty = math.cos(ang) * rad * (1.0 if not v else .55), math.sin(ang) * rad * (.62 if not v else 1.0)
        p = PE.EASE["out_expo"](PE.clamp((i - t_in[q]) / 14.0))
        sx, sy = tx + math.cos(ang) * .9 * (1 - p), ty + math.sin(ang) * .9 * (1 - p)
        qd = PE.quad(tw, th, W, H, s=zoom, x=sx * zoom, y=sy * zoom, rz=r.uniform(-9, 9) * (1 + (1 - p)), rx=r.uniform(-14, 14), ry=r.uniform(-16, 16),
                     fit="contain", box=(tw, th))
        capas.append((card, qd, q, r))
    for card, qd, q, r in capas:
        wb = PE.warp(card, qd, W, H, border=cv2.BORDER_CONSTANT)
        a = wb[..., 3]
        if not a.any():
            continue
        ys, xs = np.where(a > 0)
        y0, y1, x0, x1 = max(0, ys.min() - 30), min(H, ys.max() + 30), max(0, xs.min() - 30), min(W, xs.max() + 30)
        sh = cv2.blur(a[y0:y1, x0:x1], (max(3, int(.03 * u)) | 1, max(3, int(.03 * u)) | 1)).astype(np.float32) / 255.0
        f[y0:y1, x0:x1] = (f[y0:y1, x0:x1] * (1 - sh[..., None] * .35)).astype(np.uint8)
        f = _sobre(f, wb)
        if q % 4 == 1:                                    # guía blanca y etiqueta en algunas tarjetas
            cv2.polylines(f, [np.int32(qd * .94 + qd.mean(0) * .06 + (r.uniform(-20, 20), r.uniform(-20, 20)))], True, (240, 240, 240), 1, cv2.LINE_AA)
            cx, cy = qd[0]
            cv2.putText(f, "pieza_%02d  x:%d y:%d" % (q, cx * 1920 / W, cy * 1080 / H), (int(cx), int(cy) - 6), cv2.FONT_HERSHEY_PLAIN,
                        max(.7, u / 1080.0), (245, 245, 245), 1, cv2.LINE_AA)
    ca = 1.2 + 3.5 * PE.clamp(i / float(dur))
    if i >= dur - rompe:                                  # sobrecarga: mosaico de celdas con arrastre lateral
        qv = (i - (dur - rompe)) / float(rompe)
        c = max(6, int(.02 * u))
        rr = _rng("rompe", k, i // 3)
        for y in range(0, H, c * 3):
            f[y:y + c * 3] = np.roll(f[y:y + c * 3], int(rr.randint(-6, 7) * c * (.3 + qv)), axis=1)
        f = matriz(f, celda=c, gana=1.15)
        dark = (_ruido(W, H, .18 * u, 5, i * 2) < qv * .6)
        f[dark] = (f[dark] * .12).astype(np.uint8)
    return acabado(f, s.get("ca", ca), s.get("scan", .8))


# ----------------------------------------------------------------------------- palabra enorme en matriz
def _palabra_capa(s, W, H, esc=1.0, sep=None, fam=None):
    u = PE.corto(W, H)
    txt = s.get("texto", "")
    fam = fam or s.get("fuente", "arimo")
    sep = s.get("separa", 0.0) if sep is None else sep
    x0s, _, x1s, _ = PE.area_segura(W, H)
    px = s.get("alto", .34) * u
    g, adv, pad = _texto(txt, px, fam, True, (255, 255, 255), sep)
    maxw = (x1s - x0s) * W * 1.02
    if adv[-1] > maxw:
        px *= maxw / adv[-1]
        g, adv, pad = _texto(txt, px, fam, True, (255, 255, 255), sep)
    return g, adv, pad, px


def tm_palabra(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    dur = s["dur"]
    g, adv, pad, px = _palabra_capa(s, W, H)
    entra = s.get("entra", 12)
    p = PE.EASE["out_expo"](PE.clamp(i / float(entra)))
    esc = PE.lerp(s.get("desde", 5.0), 1.0, p) * (1 + .03 * i / float(dur))
    gh, gw = g.shape[:2]
    M = np.float32([[esc, 0, W / 2 - gw / 2 * esc], [0, esc, H / 2 - gh / 2 * esc + .01 * u]])
    lay = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR)
    base = np.zeros((H, W, 3), np.uint8)
    base = _sobre(base, lay)
    if esc > 1.3:
        base = cv2.GaussianBlur(base, (0, 0), .01 * u * (esc - 1))
    c = max(5, int(round(s.get("celda", .0115) * u)))
    f = matriz(base, celda=c, gana=.95)
    sale = s.get("sale", 24)
    if sale and i >= dur - sale:                          # se deshace: las celdas se apagan al azar y brincan
        q = (i - (dur - sale)) / float(sale)
        m = _rng("pal", k).rand(H // c + 1, W // c + 1)
        hold = (m < q * 1.15).repeat(c, 0).repeat(c, 1)[:H, :W]
        f[hold] = 0
        if q > .35:
            rr = _rng("pal2", k, i // 2)
            for y in range(0, H, c * 2):
                f[y:y + c * 2] = np.roll(f[y:y + c * 2], int(rr.randint(-2, 3) * c), axis=1)
    if s.get("cajas") and i >= entra:                     # una caja roja por letra, con su etiqueta
        x0 = W / 2 - gw / 2 + pad
        y0 = H / 2 - gh / 2 + pad + .01 * u
        fnt_h = px
        for n, ch in enumerate(s.get("texto", "")):
            if not ch.strip():
                continue
            xa, xb = x0 + adv[n], x0 + adv[n + 1] - s.get("separa", 0) * px
            cv2.rectangle(f, (int(xa - px * .03), int(y0 + fnt_h * .12)), (int(xb + px * .03), int(y0 + fnt_h * 1.0)), _col(s["acento"]) if s.get("acento") else ROJO, max(1, int(round(u / 720.0))))
    if i < s.get("destello", 3):                          # arranque en negativo: golpe blanco
        f = 255 - f
    return acabado(f, s.get("ca", 1.4), s.get("scan", .5))


# ----------------------------------------------------------------------------- ráfaga radial
def _rafaga(W, H, i, fuerza, colores, seed=3):
    u = PE.corto(W, H)
    c = max(5, int(round(.0115 * u)))
    rows, cols = H // c + 1, W // c + 1
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    dx, dy = (xx - cols / 2), (yy - rows / 2) * 1.0
    ang = np.arctan2(dy, dx)
    rad = np.sqrt(dx * dx + dy * dy) / (max(rows, cols) / 2)
    nray = 64
    a_idx = ((ang + np.pi) / (2 * np.pi) * nray).astype(np.int32) % nray
    r = _rng("raf", seed)
    fase, vel, largo, tono = r.rand(nray), .6 + r.rand(nray) * 1.4, .15 + r.rand(nray) * .5, r.randint(0, len(colores), nray)
    pos = (fase[a_idx] + i * .012 * vel[a_idx]) % 1.25
    on = ((rad > pos - largo[a_idx]) & (rad < pos) & (rad > .1)).astype(np.float32)
    on *= (r.rand(nray)[a_idx] < .25 + .7 * fuerza)
    pal = np.array([_col(h) for h in colores], np.float32)
    img = pal[tono[a_idx]] * on[..., None] * np.clip(.35 + rad, 0, 1)[..., None] * min(1.0, fuerza * 1.6)
    # polvo: puntos sueltos que quedan cuando la ráfaga se apaga
    dust = (_rng("dust", seed, i // 6).rand(rows, cols) < .035) * (rad > .25)
    img = np.maximum(img, pal[(xx.astype(np.int32) + yy.astype(np.int32)) % len(pal)] * dust[..., None] * .55)
    big = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (cols * c, rows * c), interpolation=cv2.INTER_NEAREST)[:H, :W]
    return matriz(big, celda=c, gana=1.0, umbral=.04)


def tm_rafaga(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    dur = s["dur"]
    sube, baja = s.get("sube", 10), s.get("baja", [54, 66])
    fuerza = PE.clamp(i / float(sube)) * (1 - PE.clamp((i - baja[0]) / float(max(1, baja[1] - baja[0])))) + .0
    f = _rafaga(W, H, i, fuerza, s.get("colores", ["#2a39ff", "#b01cd6", "#ff2bb0", "#3d6bff"]), k)
    cae = s.get("cae")
    txt = s.get("texto", "")
    col = _col(s.get("color", "#ffffff"))
    if cae and i >= cae["desde"]:
        # la frase se apaga y la palabra final se desprende: cada letra viaja a su sitio en la palabra enorme del plano siguiente
        q = PE.clamp((i - cae["desde"]) / float(cae.get("dur", 28)))
        w0 = txt.rfind(cae["palabra"])
        lay, (x0, y0, adv, px, asc) = _linea(s, W, H, i, texto=txt[:w0], color=col, cursor=False, alpha=1 - .75 * PE.clamp(q * 3))
        lay0, (xf, yf, advf, pxf, ascf) = _linea(s, W, H, i, texto=txt, color=col, cursor=False)
        f = np.zeros_like(f) if q > .05 else f
        f = _sobre(f, lay)
        dest = dict(s); dest.update({"texto": cae["palabra"], "alto": cae.get("alto", .34), "separa": cae.get("separa", .12)})
        g, advd, padd, pxd = _palabra_capa(dest, W, H)
        gx0, gy0 = W / 2 - g.shape[1] / 2 + padd, H / 2 - g.shape[0] / 2 + padd
        e = PE.EASE["inout"](q)
        for n, ch in enumerate(cae["palabra"]):
            sx, sy = xf + advf[w0 + n], yf
            dx, dy = gx0 + advd[n], gy0
            pxn = PE.lerp(pxf, pxd, e)
            arc = math.sin(q * math.pi) * .12 * u * (1 + .3 * math.sin(n * 2.1))       # cae antes de subir a su sitio
            ang = math.sin(q * math.pi) * (28 * math.sin(n * 1.9 + 1))
            gl, _, pd = _texto(ch, pxn, s.get("fuente", "arimo"), q > .5, tuple(int(c * (.6 + .4 * e)) for c in col), 0)
            h, w = gl.shape[:2]
            M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
            gl = cv2.warpAffine(gl, M, (w, h))
            if 0.08 < q < .9:
                gl = cv2.GaussianBlur(gl, (0, 0), max(.1, .012 * pxn * math.sin(q * math.pi)))
            _pega(f, gl, PE.lerp(sx, dx, e) - pd, PE.lerp(sy, dy, e) - pd + arc)
    else:
        lay, _ = _linea(s, W, H, i, visibles=_n_teclas(s, i), color=col, bold=s.get("negrita", True))
        f = _sobre(f, lay)
    return acabado(f, s.get("ca", 1.2), s.get("scan", .5))


# ----------------------------------------------------------------------------- llamas
RAMPA = np.array([[0, 0, 0], [10, 20, 120], [20, 90, 235], [60, 170, 255], [170, 225, 255], [255, 255, 255]], np.float32)   # BGR


def _rampa(v, rampa=RAMPA):
    x = np.clip(v, 0, 1) * (len(rampa) - 1)
    i0 = np.floor(x).astype(np.int32).clip(0, len(rampa) - 2)
    t = (x - i0)[..., None]
    return rampa[i0] * (1 - t) + rampa[i0 + 1] * t


def _llama(rows, cols, cx, by, alto, ancho, t, seed):
    """Campo 0..1 de una llama (en celdas): lágrima que ondea, con la punta que se dobla."""
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    h = np.clip((by - yy) / max(alto, 1e-3), 0, 1.2)                    # 0 en la base, 1 en la punta
    vaiven = (np.sin(h * 5.0 - t * .23 + seed) * .32 + np.sin(h * 9.0 - t * .41 + seed * 2) * .14) * h * ancho
    perfil = np.sin(np.clip(h, 0, 1) ** .6 * np.pi) * (1 - h * .55) * ancho + .001
    d = np.abs(xx - cx - vaiven) / perfil
    v = np.clip(1.25 - d, 0, 1) * (h > 0) * (h < 1.05) * np.clip(1.15 - h, 0, 1) ** .5
    return v * (.85 + .15 * np.sin(t * .5 + seed))


def tm_llama(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    c = max(5, int(round(s.get("celda", .0115) * u)))
    rows, cols = H // c + 1, W // c + 1
    v = np.zeros((rows, cols), np.float32)
    fl = s.get("llamas", [{"x": .72, "y": .97, "alto": .82, "ancho": .085, "en": 4}])
    for n, L in enumerate(fl):
        if i < L.get("en", 0):
            continue
        g = PE.EASE["out"](PE.clamp((i - L.get("en", 0)) / float(L.get("crece", 14))))
        v = np.maximum(v, _llama(rows, cols, L["x"] * cols, L["y"] * rows, L["alto"] * rows * g, L["ancho"] * (u / c) * (.5 + .5 * g), i, n * 1.7 + k))
        if L.get("mecha", True):                           # palito del cerillo
            x, y = int(L["x"] * cols), int(L["y"] * rows)
            v[max(0, y - 1):min(rows, y + int(.12 * rows)), max(0, x):min(cols, x + 1)] = np.maximum(
                v[max(0, y - 1):min(rows, y + int(.12 * rows)), max(0, x):min(cols, x + 1)], .22)
    img = _rampa(v, np.array(s["rampa"], np.float32) if s.get("rampa") else RAMPA)
    big = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (cols * c, rows * c), interpolation=cv2.INTER_NEAREST)[:H, :W]
    halo = cv2.GaussianBlur(big, (0, 0), .05 * u)
    f = cv2.add(matriz(big, celda=c, gana=1.05, umbral=.05), (halo * .35).astype(np.uint8))
    lay, _ = _linea(s, W, H, i, visibles=_n_teclas(s, i), color=_col(s.get("color", "#ffffff")), bold=s.get("negrita", True), cursor=False)
    sh = cv2.GaussianBlur(lay[..., 3], (0, 0), .012 * u).astype(np.float32) / 255.0       # un velo oscuro para que el texto se lea sobre el fuego
    f = (f * (1 - sh[..., None] * .8)).astype(np.uint8)
    f = _sobre(f, lay)
    if i < s.get("destello", 0):
        f = 255 - f
    return acabado(f, s.get("ca", 1.2), s.get("scan", .5))


# ----------------------------------------------------------------------------- anillo de luces
def tm_anillo(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    n = s.get("puntos", 18)
    traza = s.get("traza", 36)                              # cuadros que tarda en cerrarse
    cambia = s.get("cambia", 48)
    rx, ry = (.4 * W, .36 * H) if not v else (.4 * W, .26 * H)
    base = np.zeros((H, W, 3), np.float32)
    a_col = [_col(h) for h in s.get("colores_a", ["#7a2cff", "#2a45ff", "#c020d8"])]
    b_col = [_col(h) for h in s.get("colores_b", ["#ff8a00", "#ff2d6a", "#ffb020"])]
    q = PE.clamp(i / float(traza))
    seg = i >= cambia
    gira = i * .004
    for j in range(n):
        if j / float(n) > q:
            break
        a = -math.pi * .75 + j / float(n) * 2 * math.pi + gira
        wob = 1 + .06 * math.sin(j * 2.3 + i * .05)
        x, y = W / 2 + math.cos(a) * rx * wob, H / 2 + math.sin(a) * ry * wob
        pal = b_col if seg else a_col
        col = np.array(pal[j % len(pal)], np.float32)
        rad = (.03 if not seg else .043) * u * (1 + .15 * math.sin(i * .12 + j))
        cv2.circle(base, (int(x), int(y)), int(rad * 2.4), tuple(float(c) * .33 for c in col), -1, cv2.LINE_AA)
        cv2.circle(base, (int(x), int(y)), int(rad), (255, 255, 255), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(base, (0, 0), .03 * u)
    img = np.clip(base * .8 + glow * 1.1, 0, 255).astype(np.uint8)
    c = max(5, int(round(.0115 * u)))
    f = cv2.addWeighted(matriz(img, celda=c, gana=1.1, umbral=.05), .75, img, .45, 0)
    lay, _ = _linea(s, W, H, i, visibles=None, color=_col(s.get("color", "#ffffff")), bold=s.get("negrita", True), cursor=False)
    f = _sobre(f, lay)
    if seg and i < cambia + 3:                               # el cambio de color entra con un tirón lateral
        rr = _rng("ani", k, i)
        for y in range(0, H, c * 2):
            f[y:y + c * 2] = np.roll(f[y:y + c * 2], int(rr.randint(-4, 5) * c), axis=1)
    return acabado(f, s.get("ca", 1.4), s.get("scan", .6))


# ----------------------------------------------------------------------------- cohete y humo
def _cohete(c, alto):
    """Cohete de pixeles gordos: cuerpo claro, punta y aletas. Devuelve BGRA."""
    w, h = max(5, int(alto * .34)) | 1, int(alto)
    im = np.zeros((h, w, 4), np.uint8)
    cx = w // 2
    for y in range(h):
        t = y / float(h)
        half = (cx * .1 + cx * .5 * min(1, t / .22)) if t < .78 else cx * (.6 + .4 * (t - .78) / .22)
        x0, x1 = int(cx - half), int(cx + half) + 1
        im[y, x0:x1, :3] = (228, 226, 222) if t < .78 else (170, 168, 172)
        im[y, x0:x1, 3] = 255
    im[int(h * .3):int(h * .4), cx - 1:cx + 2, :3] = (120, 110, 100)
    return im


def tm_cohete(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur = s["dur"]
    t0 = s.get("despega", 45)                               # cuadro del encendido
    lleno = s.get("lleno", 120)                             # el humo ya tapa todo
    c = max(5, int(round(.0115 * u)))
    f = np.zeros((H, W, 3), np.uint8)
    x = s.get("x", .14 if not v else .5) * W
    y_base = s.get("y", .62 if not v else .7) * H
    alto = s.get("alto", .12) * u
    q = PE.clamp((i - t0) / float(max(1, lleno - t0)))
    sube = PE.EASE["in"](q) * .75 * H
    if i >= t0:                                             # estrellas
        r = _rng("estrellas", k)
        pts = r.rand(160, 2)
        tw = (np.sin(i * .2 + np.arange(160)) > -.4)
        for (px_, py_), on in zip(pts, tw):
            if on:
                cv2.rectangle(f, (int(px_ * W), int(py_ * H * .8)), (int(px_ * W) + c // 3, int(py_ * H * .8) + c // 3), (240, 190, 170), -1)
    # humo y fuego: ruido que crece desde abajo
    campo = np.zeros((H, W), np.float32)
    if i >= t0:
        n = _fbm(W, H, .22 * u, 11 + k, i * 1.1)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        nivel = 1.02 - PE.EASE["inout"](q) * 1.25              # línea del humo: baja de 1 (abajo) a -0.2 (todo)
        campo = np.clip((yy - nivel) * 3.2 + (n - .5) * 1.1, 0, 1)
        xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        chorro = np.clip(1 - np.abs(xx - x / W) / (.012 + .02 * q), 0, 1) * (yy > (y_base - sube) / H)
        campo = np.maximum(campo, chorro * (.75 + .25 * n))
    if campo.any():
        calor = np.clip(campo * (1.15 - .75 * q), 0, 1)
        humo = _rampa(calor, np.array([[0, 0, 0], [70, 50, 90], [40, 110, 245], [120, 190, 255], [215, 220, 240], [235, 232, 238]], np.float32))
        claro = np.array(_col(s.get("humo", "#d9d4e6")), np.float32)
        aclara = PE.clamp((q - .55) / .45)
        humo = humo * (1 - aclara * campo[..., None]) + claro[None, None] * aclara * campo[..., None]
        big = np.clip(humo, 0, 255).astype(np.uint8)
        fm = matriz(big, celda=c, gana=1.1, umbral=.05)
        mixm = .85 * (1 - aclara)                               # al final el humo pierde la matriz y queda como nube
        hm = cv2.addWeighted(fm, mixm, big, 1 - mixm * .6, 0)
        f = np.where(campo[..., None] > .02, hm, f)
    ck = ("cohete", c, int(alto))
    if ck not in _cache:
        _cache[ck] = _cohete(c, alto)
    if q < .98:
        co = _cache[ck]
        if i < t0:                                          # antes de despegar: brillo tenue en la base
            cv2.circle(f, (int(x), int(y_base)), int(alto * .5), (20, 40, 90), -1, cv2.LINE_AA)
            f = cv2.GaussianBlur(f, (0, 0), .02 * u)
        _pega(f, co, x - co.shape[1] / 2, y_base - sube - co.shape[0])
    if q < .82:
        ss = dict(s)
        ss["texto"] = s.get("texto", "") if i < t0 else s.get("texto2", s.get("texto", ""))
        lay, _ = _linea(ss, W, H, i, visibles=None, color=_col(s.get("color", "#ffffff")), bold=s.get("negrita", True), cursor=False,
                        alpha=1 - PE.clamp((q - .62) / .2))
        f = _sobre(f, lay)
    fin = s.get("papel_fin", 14)                             # los últimos cuadros funden al papel del plano siguiente
    if i >= dur - fin:
        a = (i - (dur - fin)) / float(fin)
        f = cv2.addWeighted(f, 1 - a * .55, _papel(W, H), a * .55, 0)
    return acabado(f, s.get("ca", 1.2), s.get("scan", .6))


# ----------------------------------------------------------------------------- POST
def post_matriz(frame, p, i, s, R):
    f = matriz(frame, celda=int(p["celda"] * PE.corto(R.W, R.H)) if p.get("celda") else None, gana=p.get("gana", 1.0))
    mix = p.get("mix", 1.0)
    return f if mix >= 1 else cv2.addWeighted(f, mix, frame, 1 - mix, 0)


def post_acabado(frame, p, i, s, R):
    return acabado(frame, p.get("ca", 1.0), p.get("scan", 1.0))


SHOTS = {"tm_tecleo": tm_tecleo, "tm_golpe": tm_golpe, "tm_caja": tm_caja, "tm_pila": tm_pila, "tm_palabra": tm_palabra,
         "tm_rafaga": tm_rafaga, "tm_llama": tm_llama, "tm_anillo": tm_anillo, "tm_cohete": tm_cohete}
GFX = {}
TRANS = {}
POST = {"tm_matriz": post_matriz, "tm_acabado": post_acabado}
