"""co_texto_codigo: la palabra o la frase que nace de símbolos de código. Se apoya en ea_analogico (atlas de símbolos, lluvia y toma hecha de código).

GFX   co_lluvia    la lluvia cae y se congela en una palabra gigante                         cuaja, dur_cuaja, solido, sale
      co_viva      palabra rellena de símbolos vivos que se vuelve sólida                    entra, solido, modo
      co_descifra  frase que se descifra letra por letra cuando la voz la dice               texto + tiempos, o voz {archivo, de, a}
      co_vuelve    una palabra se desarma en símbolos y con ellos se arma la siguiente       pasos [{texto, en, …}]
      co_consola   se teclea con cursor y lo tecleado vuela a formar la palabra gigante      lineas, remate
POST  co_persona   la toma hecha de código, sola o con la palabra: dentro, delante o detrás  modo, mate, resuelve
TRANS co_cortina   el plano se vuelve código y del código sale el siguiente                  forma: lluvia · centro · ruido · palabra

Tiempos en cuadros del plano (o del gráfico). Medidas en fracción del cuadro; cuerpos y celdas sobre el lado corto: sirve en 16:9 y 9:16.
Todos los GFX aceptan acerca [1, 1.06]: un empuje lento para que nada se quede quieto.
Cualquier clave con `_v` manda en vertical: "texto": "TE QUIERO", "texto_v": ["TE", "QUIERO"].
color: verde · naranja · blanco · cian · rojo · "#rrggbb". En co_persona y co_cortina también "toma" (cada símbolo toma el color de la imagen).
"""
import glob, itertools, json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")
_AQ = os.path.dirname(os.path.abspath(__file__))
if _AQ not in sys.path: sys.path.append(_AQ)
import ea_analogico as ea

COLOR = {"verde": "#40ff8c", "naranja": "#ff7a1a", "blanco": "#f6f7f2", "cian": "#4fdcff", "rojo": "#ff3b30"}
NEGRO = np.array((7, 9, 4), np.uint8)                      # negro verdoso (BGR) bajo la lluvia
FUENTE = {"anton": "Anton-Regular.ttf", "mono": "IBMPlexMono-Medium.ttf", "sans": "Inter-var.ttf", "pixel": "VT323-Regular.ttf"}
APRIETA = {"sans": -.045, "anton": .004}
_c = {}
_uid = itertools.count(1)


def _guarda(k, f, tope=160):
    """caché chica: k → f()"""
    if k not in _c:
        if len(_c) > tope: _c.pop(next(iter(_c)))
        _c[k] = f()
    return _c[k]


def _bgr(c, d="verde"):
    h = str(c or d); h = COLOR.get(h, h).lstrip("#")
    try: return int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)
    except ValueError: raise SystemExit(f"co_texto_codigo: no conozco el color «{c}». Usa {', '.join(COLOR)} o #rrggbb")


def _u(x): return 0. if x < 0 else 1. if x > 1 else float(x)
def _s(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def _p(g, W, H):
    """las claves con _v mandan en vertical"""
    return g if W >= H else {**g, **{k[:-2]: v for k, v in g.items() if k.endswith("_v")}}
def _tinta(m, c, a=1.): return cv2.merge([cv2.convertScaleAbs(m, alpha=v / 255 * a) for v in c])
def _suma(f, x): cv2.add(f, x, dst=f)
def _tapa(f, m, c, a=1.):
    """pone un color plano (o una imagen) con máscara"""
    k = m if a >= 1 else cv2.convertScaleAbs(m, alpha=a); k3 = cv2.merge([k, k, k]); cv2.multiply(f, 255 - k3, dst=f, scale=1 / 255)
    _suma(f, _tinta(k, c) if not isinstance(c, np.ndarray) else cv2.multiply(c, k3, scale=1 / 255))
def _halo(f, e, a=.8):
    """resplandor: uno pegado a la letra y otro ancho"""
    if a <= 0: return
    H, W = f.shape[:2]; q = min(W, H) / 1080; s = cv2.resize(e, (max(2, W // 6), max(2, H // 6)), interpolation=cv2.INTER_AREA)
    s = cv2.addWeighted(cv2.GaussianBlur(s, (0, 0), 3 * q + .3), .55, cv2.GaussianBlur(s, (0, 0), 13 * q + .3), .75, 0); _suma(f, cv2.convertScaleAbs(cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR), alpha=a))


# ------------------------------------------------------------------ letra
def _ft(n, px):
    def abre():
        a = FUENTE.get(n, n); L = sorted(glob.glob(os.path.join(os.path.dirname(_AQ), "fonts", "**", a), recursive=True))
        if not L: raise SystemExit(f"co_texto_codigo: falta la fuente {a} en kit/fonts. Copia la carpeta kit completa")
        f = ImageFont.truetype(L[0], px)
        if n == "sans": f.set_variation_by_axes([32, 640])
        return f
    return _guarda(("f", n, px), abre)


def _avance(t, n, px):
    """x de cada letra y ancho total"""
    f = _ft(n, px); k = APRIETA.get(n, 0) * px; X = [f.getlength(t[:j]) + k * j for j in range(len(t) + 1)]; return X[:-1], X[-1] - k


def _renglon(t, n, px, sy=1.):
    """máscara recortada de un renglón"""
    X, an = _avance(t, n, px); f = _ft(n, px); im = Image.new("L", (int(an + px), int(px * 1.9))); d = ImageDraw.Draw(im)
    for x, ch in zip(X, t): d.text((px * .3 + x, px * .35), ch, font=f, fill=255)
    a = np.array(im); ys, xs = np.where(a.max(1) > 20)[0], np.where(a.max(0) > 20)[0]
    if not len(ys): return np.zeros((2, 2), np.uint8)
    a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; return cv2.resize(a, None, fx=1, fy=sy, interpolation=cv2.INTER_LINEAR) if sy != 1 else a


def _palabra(W, H, g):
    """texto gigante → (máscara HxW, (x0, y0, x1, y1, número)). Cada renglón llena `ancho`; el bloque no pasa de `alto`."""
    g = _p(g, W, H); L = g.get("texto", "CÓDIGO"); L = [L] if isinstance(L, str) else list(L); v = W < H
    n = g.get("fuente", "anton"); an = g.get("ancho", .86 if v else .74) * W; al = g.get("alto", .62 if v else .56) * H; sy = g.get("estira", 1.22 if v and n == "anton" else 1.); sep = g.get("sep", .055); cx, cy = g.get("x", .5) * W, g.get("y", .47 if v else .5) * H; igual = g.get("iguala", n != "anton")
    def haz():
        base = 200; A = [_renglon(t, n, base, sy) for t in L]; E = [an / a.shape[1] for a in A]; s = sep * min(W, H); hs = s * (len(L) - 1)
        if igual: E = [min(E)] * len(E)
        else: b = min(a.shape[0] * e for a, e in zip(A, E)) * g.get("salto", 1.3); E = [min(e, b / a.shape[0]) for a, e in zip(A, E)]          # un renglón corto no se come a los demás
        h = sum(a.shape[0] * e for a, e in zip(A, E)); q = min(1, (al - hs) / h); E = [e * q for e in E]; h = h * q + hs
        m = np.zeros((H, W), np.uint8); y = cy - h / 2
        for t, a, e in zip(L, A, E):
            a = _renglon(t, n, max(8, int(round(base * e))), sy); x0, y0 = int(cx - a.shape[1] / 2), int(y); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0])
            if X1 > X0 and Y1 > Y0: m[Y0:Y1, X0:X1] = np.maximum(m[Y0:Y1, X0:X1], a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])
            y += a.shape[0] + s
        ys, xs = np.where(m.max(1) > 20)[0], np.where(m.max(0) > 20)[0]; return m, ((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1) if len(ys) else (0, 0, W, H)) + (next(_uid),)      # el último número identifica la máscara en la caché
    return _guarda(("p", W, H, str(L), n, an, al, sy, sep, cx, cy, igual, g.get("salto")), haz)


# ------------------------------------------------------------------ rejilla de símbolos
def _celda(W, H, k): cw = max(5, int(round(k * min(W, H) / 1080))); return cw, max(8, int(round(cw * 5 / 3)))


def _atlas(cw, ch, signos=None):
    if not signos: return ea._atlas(cw, ch)
    def haz():
        L = []
        for s in signos: a = Image.new("L", (cw, ch)); ImageDraw.Draw(a).text((cw / 2, ch / 2), s, font=_ft("mono", int(ch * .9)), fill=255, anchor="mm"); L.append(np.array(a))
        return np.stack(L)
    return _guarda(("a", cw, ch, signos), haz)


def _signos(C, R, n, i, seed=3, cada=7):
    """qué símbolo va en cada celda; cada una cambia a su tiempo"""
    b, f = _guarda(("s", C, R, seed), lambda: (np.random.RandomState(seed).randint(0, 9999, (R, C)), np.random.RandomState(seed + 1).randint(0, 60, (R, C)))); q = (i + 600 + f) // cada; return (b + q * 31 + (q * q) % 17) % n


def _arma(A, G, L, W, H):
    """rejilla de símbolos con brillo L (0..1) → una capa HxW"""
    R, C = G.shape; ch, cw = A.shape[1:]; a = A[G].transpose(0, 2, 1, 3).reshape(R * ch, C * cw); l = cv2.resize((np.clip(L, 0, 1) * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST); return cv2.multiply(a, l, scale=1 / 255)[:H, :W]


def _cubre(m, cw, ch):
    """fracción de cada celda que ocupa la letra"""
    H, W = m.shape; C, R = W // cw + 1, H // ch + 1; q = np.zeros((R * ch, C * cw), np.uint8); q[:H, :W] = m; return cv2.resize(q, (C, R), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def _cae(f, i, g, W, H, nivel=1., quita=None, celda=None, cuadro=None):
    """lluvia de código sobre f; quita = máscara por celda donde no llueve"""
    if nivel <= 0: return
    cw, ch = _celda(W, H, celda or g.get("celda_lluvia", 17)); C, R = W // cw + 1, H // ch + 1; A = _atlas(cw, ch, g.get("signos_lluvia")); B, K = ea.lluvia(W, H, i + 60, (cw, ch), g.get("seed", 3), g.get("densidad", 1.)); L, T = B * .62, K.astype(np.float32)
    if quita is not None: q = 1 - cv2.resize(quita.astype(np.float32), (C, R), interpolation=cv2.INTER_AREA); L, T = L * q, T * q
    G = _signos(C, R, len(A), i, g.get("seed", 3)); _suma(f, _tinta(_arma(A, G, L * nivel, W, H), _bgr(g.get("color_lluvia"), "verde"))); _suma(f, _tinta(_arma(A, G, T * nivel * .9, W, H), (225, 255, 235)))


def _velo(f, g, i, d=.86, dur=5):
    """oscurece lo que hay detrás para que la letra mande. velo 1 = fondo casi negro"""
    a = g.get("velo", d) * _u((i + 1) / max(1, g.get("dur_velo", dur)))
    if a > 0: cv2.convertScaleAbs(f, dst=f, alpha=1 - a); _suma(f, np.full_like(f, np.array(NEGRO * a, np.uint8)))


# ------------------------------------------------------------------ la palabra sólida
def _solida(f, m, caja, g, i, l, W, H, halo=.62):
    """letra llena. l = 0..1 cuánto se ha llenado; modo: barrido (sube una línea de luz) · golpe (de una) · centro (se abre)"""
    if l <= 0: return
    x0, y0, x1, y1 = caja[:4]; col = _bgr(g.get("color"), "naranja"); mo = g.get("modo", "barrido"); mm = m; q = min(W, H) / 1080
    if l < 1 and mo == "barrido": yb = int(y1 - (y1 - y0) * l); mm = m.copy(); mm[:max(0, yb)] = 0
    elif l < 1 and mo == "centro": w = (x1 - x0) / 2 * l; c = (x0 + x1) / 2; mm = m.copy(); mm[:, :max(0, int(c - w))] = 0; mm[:, int(c + w):] = 0
    def cara():
        y = np.linspace(1.03, .90, max(1, y1 - y0)); a = np.zeros((H, W, 3), np.uint8); a[y0:y1] = np.clip(np.array(col)[None, None] * y[:, None, None], 0, 255).astype(np.uint8); per = max(3, int(round(5 * q))); a[y0:y1][::per] = (a[y0:y1][::per] * (1 - g.get("lineas", .11))).astype(np.uint8); return a
    _halo(f, _tinta(mm, col), halo * g.get("halo", 1.)); _tapa(f, mm, _guarda(("cara", W, H, caja, col, g.get("lineas", .11)), cara))      # el halo va debajo: la cara conserva su color
    if l < 1 and mo == "barrido": h = max(2, int(5 * q)); a, b = max(0, x0 - int(30 * q)), min(W, x1 + int(30 * q)); z = np.zeros_like(f); cv2.rectangle(z, (a, yb - h), (b, yb), (235, 250, 255), -1); _suma(f, z); _halo(f, z, 1.6)


def _acerca(f, g, i, n):
    """empuje lento de todo el gráfico: acerca [1, 1.06]"""
    a = g.get("acerca")
    if not a: return
    H, W = f.shape[:2]; s = a[0] + (a[1] - a[0]) * _u(i / max(1, n - 1))
    if abs(s - 1) > 1e-4: f[:] = cv2.warpAffine(f, np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _con_empuje(h):
    def dibuja(f, g, i, W, H, k, R): h(f, g, i, W, H, k, R); _acerca(f, g, i, g.get("dur", 72))
    dibuja.__doc__ = h.__doc__; return dibuja


def _golpe(f, n, seed=1, a=1.):
    """tres cuadros de falla cuando la palabra queda sólida: rebanadas corridas y color separado"""
    if not 0 <= n < 3: return
    H, W = f.shape[:2]; r = np.random.RandomState(seed * 31 + n); k = a * (1, .55, .2)[n]
    for _ in range(int(7 * k) + 1): y = r.randint(H); h = r.randint(max(2, H // 90), max(3, H // 22)); f[y:y + h] = np.roll(f[y:y + h], int(r.normal(0, W * .035 * k)), 1)
    d = int(W * .006 * k) + 1; f[:, :, 2] = np.roll(f[:, :, 2], d, 1); f[:, :, 0] = np.roll(f[:, :, 0], -d, 1); cv2.convertScaleAbs(f, dst=f, alpha=1 + .25 * k)


def _nace(g, W, H, cw, ch, mc, caja, tipo, t0, dur):
    """cuadro en que cada celda queda prendida"""
    R, C = mc.shape; seed = g.get("seed", 3); r = np.random.RandomState(seed + 9); y = np.arange(R)[:, None]; x = np.arange(C)[None]; a, b = caja[1] / ch, max(caja[3] / ch, caja[1] / ch + 1); v = (y - a) / (b - a)
    if tipo == "lluvia": q = r.rand(C)[None] * .46 + v * .54                                  # cada columna deja letra a su paso, de arriba abajo
    elif tipo == "onda": q = (x - caja[0] / cw) / max(1, (caja[2] - caja[0]) / cw) * .8 + r.rand(R, C) * .2
    elif tipo == "ya": return np.full((R, C), -99, np.float32)
    else: q = r.rand(R, C)
    return (t0 + dur * np.clip(q, 0, 1)).astype(np.float32)


def _viva(f, g, i, W, H, tipo, t0, dur, lluvia):
    """núcleo de co_lluvia y co_viva"""
    m, caja = _palabra(W, H, g); cw, ch = _celda(W, H, g.get("celda", 13)); mc = _guarda(("mc", W, H, cw, ch, caja[4]), lambda: _cubre(m, cw, ch)); R, C = mc.shape; A = _atlas(cw, ch, g.get("signos")); T = _guarda(("T", W, H, cw, ch, caja[4], tipo, t0, dur, g.get("seed", 3)), lambda: _nace(g, W, H, cw, ch, mc, caja, tipo, t0, dur))
    so = g.get("solido"); ds = g.get("dur_solido", 7); l = 0. if so is None else _u((i - so + 1) / ds); sale = g.get("sale"); col = _bgr(g.get("color"), "naranja"); d = i - T; on = (d >= 0) & (mc > .03)
    baja = _u((i - t0) / max(1, dur)); niv = lluvia * (1 - .62 * baja) * (1 - .45 * l)
    if sale is not None and i >= sale:                                      # se desmorona: cada celda se suelta y cae
        q = i - sale; r = _guarda(("cae", R, C), lambda: np.random.RandomState(5).rand(R, C)); on = on & (r * g.get("dur_sale", 12) > q); l = l if q < 1 else 0.; niv = lluvia
    _cae(f, i, g, W, H, niv, on * np.minimum(1, mc * 1.5)); G = _signos(C, R, len(A), i, g.get("seed", 3) + 2, g.get("cambia", 6)); yy, xx = np.mgrid[0:R, 0:C]; ola = .5 + .5 * np.sin(i * .33 - xx * .21 - yy * .34)
    B = on * (.70 + .40 * ola * ((G * 7 + i // 3) % 5 > 0)); F = np.where(on, np.exp(-np.maximum(d, 0) / 2.4), 0)          # al congelarse, cada símbolo destella en blanco
    if l < 1:
        su = cv2.resize((on * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST)[:H, :W]; fo = cv2.multiply(m, su, scale=1 / 255); _tapa(f, fo, tuple(int(v * .20) for v in col)); den = cv2.min(cv2.convertScaleAbs(_arma(A, G, B, W, H), alpha=1.4), m); e = _tinta(den, col); _suma(e, _tinta(cv2.min(_arma(A, G, F, W, H), m), (190, 235, 235)))
        o = _guarda(("or", caja[4]), lambda: cv2.subtract(m, cv2.erode(m, np.ones((3, 3), np.uint8)))); _suma(e, _tinta(cv2.multiply(o, su, scale=1 / 255), col, .7)); _suma(f, e); _halo(f, e, .85 * g.get("halo", 1.))
    if l > 0: _solida(f, m, caja, g, i, l, W, H, .62 + .5 * math.exp(-max(0, i - so - ds + 1) / 4))
    if so is not None and g.get("falla", 1): _golpe(f, i - so - ds + 1, 3, g.get("falla", 1))


def co_lluvia(f, g, i, W, H, k, R):
    """texto; cuaja 10 (cuadro en que empieza a congelarse), dur_cuaja 20, solido (cuadro; sin él se queda viva), modo, sale, lluvia 1, color_lluvia"""
    g = _p(g, W, H); _velo(f, g, i, .96); c = g.get("cuaja", 10); _viva(f, g, i, W, H, "lluvia", c, g.get("dur_cuaja", 20), g.get("lluvia", 1.))


def co_viva(f, g, i, W, H, k, R):
    """texto; entra: ruido · onda · lluvia · ya, dur_entra 9, solido, modo, lluvia 0"""
    g = _p(g, W, H); _velo(f, g, i, .72); _viva(f, g, i, W, H, g.get("entra", "ruido"), 0, g.get("dur_entra", 9), g.get("lluvia", 0.))


# ------------------------------------------------------------------ símbolos que vuelan
def _puntos(m, cw, ch, seed):
    """celdas de una palabra como lista de posiciones, ordenadas de izquierda a derecha con algo de azar"""
    mc = _cubre(m, cw, ch); y, x = np.where(mc > .30); y, x = (y, x) if len(y) else np.where(mc > 0); r = np.random.RandomState(seed); o = np.argsort(x + r.normal(0, 7, len(x))); return np.stack([x[o] * cw, y[o] * ch], 1).astype(np.float32)


def _vuelo(f, a, b, ids, i, t, cw, ch, signos, ca, cb, seed, caos, W, H):
    """t 0..1: los símbolos de la palabra a viajan a su lugar en b; al salir van con el color de a y al llegar con el de b"""
    def pares():
        P, Q = _puntos(a, cw, ch, seed), _puntos(b, cw, ch, seed + 1); n = max(len(P), len(Q)); n = min(max(n, 60), 2600); r = np.random.RandomState(seed); P, Q = P[(np.arange(n) * len(P) // n)], Q[(np.arange(n) * len(Q) // n)]; an = r.uniform(0, 6.283, n); return P, Q, np.stack([np.cos(an), np.sin(an) * .8 + .25], 1) * r.uniform(.2, 1, n)[:, None], r.rand(n), r.randint(0, 9999, n)
    P, Q, V, az, gl = _guarda(("vu", ids, cw, ch, seed), pares); A = _atlas(cw, ch, signos); x = _s(np.clip((t * 1.42 - az * .42), 0, 1))[:, None]; e = np.zeros((H, W, 3), np.uint8); rad = min(W, H) * .30 * caos
    for paso, luz in ((.055, .30), (.028, .5), (0, 1.)):                    # dos ecos atrasados dejan la estela
        u = np.clip(x - paso * (4 * x * (1 - x)), 0, 1); X = P + (Q - P) * u + V * rad * np.sin(np.pi * u) ** 1.3; S = (gl + i // 3 + (gl % 5)) % len(A); mueve = 4 * u[:, 0] * (1 - u[:, 0])
        for (px, py), s, w, q in zip(X.astype(int), S, u[:, 0], mueve):
            if luz < 1 and q < .08 or px < 0 or py < 0 or px + cw > W or py + ch > H: continue
            c = [int((ca[j] + (cb[j] - ca[j]) * w) * (1 - .45 * q) + 235 * .45 * q) for j in range(3)]; z = e[py:py + ch, px:px + cw]; np.maximum(z, (A[s][..., None] * (np.array(c, np.float32) * luz / 255)).astype(np.uint8), out=z)
    _suma(f, e); _halo(f, e, .8)


def co_vuelve(f, g, i, W, H, k, R):
    """pasos: [{texto, en (cuadro en que empieza a armarse; el primero 0), color, fuente, ancho, alto, y…}]; dur_cambio 16; caos 1; signos ("01" = se desarma en bits); entra: ya · ruido · lluvia"""
    g = _p(g, W, H); P = [_p({**{q: v for q, v in g.items() if q in ("color", "fuente", "celda", "modo", "lineas", "halo", "x", "y")}, **p}, W, H) for p in g["pasos"]]; D = g.get("dur_cambio", 16); _velo(f, g, i, .92); j = max(q for q, p in enumerate(P) if q == 0 or i >= p["en"]); p = P[j]; m, caja = _palabra(W, H, p); cw, ch = _celda(W, H, g.get("celda", 15)); _cae(f, i, g, W, H, g.get("lluvia", .22), _cubre(m, cw, ch))
    if j == 0:
        if g.get("entra", "ya") != "ya": q = dict(p, solido=g.get("solido", 9), dur_solido=5, falla=0, celda=g.get("celda", 15), signos=g.get("signos"), lluvia=0); return _viva(f, q, i, W, H, g["entra"], 0, 9, 0)
        return _solida(f, m, caja, p, i, 1., W, H)
    a, ca = _palabra(W, H, P[j - 1]); t = (i - p["en"]) / D
    if t < .16: _solida(f, cv2.convertScaleAbs(a, alpha=1 - t / .16), ca, P[j - 1], i, 1., W, H, .4)      # la letra se deshace en su sitio
    if t < 1: _vuelo(f, a, m, (ca[4], caja[4]), i, _u(t), cw, ch, g.get("signos"), _bgr(P[j - 1].get("color"), "naranja"), _bgr(p.get("color"), "naranja"), 7 + j, g.get("caos", 1.), W, H)
    if t > .86: _solida(f, cv2.convertScaleAbs(m, alpha=_u((t - .86) / .2)), caja, p, i, 1., W, H, .62 + .6 * math.exp(-max(0, (t - 1) * D) / 4))


# ------------------------------------------------------------------ frase que se descifra con la voz
def _dice(g, R):
    """[(palabra, cuadro, es_clave)] desde texto + tiempos o desde palabras.json"""
    v = g.get("voz"); cl = {_llana(x) for x in str(g.get("clave", "")).split()}; fps = R.fps if R else 24
    if v:
        p = v["archivo"]; p = p if os.path.isabs(p) or not R else os.path.join(R.base, p); L = _guarda(("json", p, os.path.getmtime(p) if os.path.exists(p) else 0), lambda: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else sys.exit(f"co_descifra: no encuentro {p}")); L = L.get("palabras", L) if isinstance(L, dict) else L
        de, a = v.get("de", 0), v.get("a", 1e9); W_ = [(x["w"], round((x["s"] - de) * fps)) for x in L if de - .02 <= x["s"] < a]
        if not W_: raise SystemExit(f"co_descifra: ninguna palabra de {p} empieza entre {de} y {a} s")
    else: T = g["texto"].split(); t = g.get("tiempos") or [6 + 7 * j for j in range(len(T))]; W_ = list(zip(T, t))
    return [(w, t, _llana(w) in cl) for w, t in W_]
def _llana(w): return "".join(c for c in w.lower() if c.isalnum())


def co_descifra(f, g, i, W, H, k, R):
    """texto + tiempos (cuadro de cada palabra) o voz {archivo, de, a} en segundos; clave = palabras en `color_clave`; cuerpo .10, ancho .84, y, dur_letra 5, alinea centro · izq, cursor"""
    g = _p(g, W, H); D = _dice(g, R); L = min(W, H); n = g.get("fuente", "sans"); px = int(g.get("cuerpo", .104) * L); an = g.get("ancho", .84 if W < H else .7) * W; esp = px * .25; al = g.get("alinea", "centro"); _velo(f, g, i, .45); dl = g.get("dur_letra", 5); ca, cb, cd = _bgr(g.get("color"), "blanco"), _bgr(g.get("color_clave"), "naranja"), _bgr(g.get("color_codigo"), "verde")
    def reparte():
        F = [[]]; x = 0
        for w, t, c in D:
            X, a = _avance(w, n, px)
            if x and x + a > an or w.startswith("/"): F.append([]); x = 0
            F[-1].append((w, t, c, x, X, a)); x += a + esp
        return F
    F = _guarda(("fr", str(D), n, px, an), reparte); il = px * g.get("interlinea", 1.12); Y = g.get("y", .5) * H - il * (len(F) - 1) / 2; mo, fn = _ft("mono", int(px * .86)), _ft(n, px); capa = {c: Image.new("L", (W, H)) for c in (ca, cb, cd)}; dr = {c: ImageDraw.Draw(v) for c, v in capa.items()}; r = np.random.RandomState(i // 2 + 7); S = "01<>[]{}#$%&*+=/\\|?ABCDEFHKLMNRSTXYZ0123456789"; ult = None
    for a, fila in enumerate(F):
        tot = fila[-1][3] + fila[-1][5]; x0 = g.get("x", .5) * W - (tot / 2 if al == "centro" else an / 2); y = Y + a * il
        for w, t, cl, x, X, _ in fila:
            paso = min(1.6, 9 / max(1, len(w)))                                # la palabra queda entera en ~9 cuadros aunque sea larga
            for j, c in enumerate(w):
                d = i - (t - 4 + j * paso); xx = x0 + x + X[j]
                if d < 0: continue
                if d < dl: ac = fn.getlength(c); q = max(.5, min(1, ac * 1.06 / mo.getlength("0"))); dr[cd].text((xx + ac / 2, y + px * .04), S[r.randint(len(S))], font=mo if q > .97 else _ft("mono", int(px * .86 * q)), fill=255, anchor="mm")
                else: dr[cb if cl else ca].text((xx, y + px * .355), c, font=fn, fill=255, anchor="ls")
                ult = (x0 + x + X[j] + fn.getlength(c), y)
    ps = i - max(t for _, t, _ in D); e = np.zeros_like(f); som = np.zeros((H, W), np.uint8)
    if g.get("cursor", 1) and ult and (ps < 10 or (i // 6) % 2): dr[cb].rectangle((ult[0] + px * .12, ult[1] - px * .40, ult[0] + px * .42, ult[1] + px * .40), fill=255)
    M = {c: np.array(v) for c, v in capa.items()}
    for v in M.values(): som = cv2.max(som, v)
    q = cv2.GaussianBlur(cv2.resize(som, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), px / 16); q = cv2.resize(q, (W, H)); cv2.multiply(f, 255 - cv2.merge([cv2.convertScaleAbs(q, alpha=.8)] * 3), dst=f, scale=1 / 255)
    for c, v in M.items():
        if v.any(): _tapa(f, v, c); _suma(e, _tinta(v, c))
    _halo(f, e, .45 * g.get("halo", 1.))


# ------------------------------------------------------------------ consola con remate
def _tecleado(g, i, W, H):
    """máscaras de la consola en el cuadro i: (orden, salida, alerta) y cursor"""
    L = min(W, H); px = int(g.get("cuerpo", .054) * L); f = _ft("mono", px); x0 = int(g.get("margen", .09 if W < H else .16) * W); y = int(g.get("y", .30 if W < H else .30) * H); il = px * 1.62; C = {q: Image.new("L", (W, H)) for q in "$>!"}; D = {q: ImageDraw.Draw(v) for q, v in C.items()}; cur = None; cps = g.get("cps", 26); tope = W - 2 * x0
    for l in g["lineas"]:
        q, t, en = l[:3]
        if i < en: continue
        m = len(t) if q != "$" else int((i - en) / g.get("_fps", 24) * cps) + 1; sg = f.getlength("$ ") if q == "$" else 0; caben = max(4, int((tope - sg) / f.getlength("0"))); F = [""]
        for w in t.split(" "):                                             # lo que no cabe baja de renglón: nunca se encoge
            if F[-1] and len(F[-1]) + 1 + len(w) > caben: F.append(w)
            else: F[-1] = w if F == [""] else F[-1] + " " + w
        if sg: D["!"].text((x0, y), "$", font=f, fill=255, anchor="lm")
        for r in F:
            if q != "!" or i - en > 7 or (i - en) // 2 % 2 == 0: D[q if q in D else ">"].text((x0 + sg, y), r[:max(0, m)], font=f, fill=255, anchor="lm")
            cur = (x0 + sg + f.getlength(r[:max(0, m)]) + px * .14, y, px); y += il; m -= len(r) + 1
            if m <= 0 and q == "$": break
    return {q: np.array(v) for q, v in C.items()}, cur


def co_consola(f, g, i, W, H, k, R):
    """lineas: [["$", orden tecleada, cuadro], [">", salida, cuadro], ["!", aviso, cuadro]]; titulo; cps 26; cuerpo .054; remate {texto, en, dur 14, color…}: lo escrito vuela y arma la palabra; al sostenerse, `solido` la llena"""
    g = dict(_p(g, W, H)); g["_fps"] = R.fps if R else 24; _velo(f, g, i, .97); L = min(W, H); rm = g.get("remate"); en = rm["en"] if rm else 10 ** 9; col = {"$": _bgr(g.get("color_orden"), "blanco"), ">": _bgr(g.get("color"), "verde"), "!": _bgr(g.get("color_aviso"), "naranja")}; _cae(f, i, g, W, H, g.get("lluvia", .30) * (1 if i < en else 1.2))
    if i < en + 3:
        M, cur = _tecleado(g, i, W, H); e = np.zeros_like(f); a = 1. if i < en else 1 - (i - en + 1) / 4
        if g.get("titulo"): fz = _ft("mono", int(.044 * L)); T = Image.new("L", (W, H)); d = ImageDraw.Draw(T); x = int(g.get("margen", .09 if W < H else .16) * W); y = int(g.get("y", .30) * H - .115 * L); d.text((x, y), g["titulo"], font=fz, fill=170, anchor="ls"); d.line((x, y + .026 * L, W - x, y + .026 * L), fill=110, width=max(1, int(.002 * L))); _suma(e, _tinta(np.array(T), col[">"], a))
        for q, m in M.items(): _suma(e, _tinta(m, col[q], a))
        if cur and (i // 6) % 2 == 0 or cur and i % 3: x, y, p = cur; z = e[max(0, int(y - p * .52)):int(y + p * .52), int(x):int(x + p * .56)]; z[:] = np.array(col[">"], np.float32) * a
        _suma(f, e); _halo(f, e, .7)
    if rm and i >= en:
        w = _p({"color": "naranja", **rm}, W, H); m, caja = _palabra(W, H, w); D = w.get("dur", 14); t = (i - en) / D; cw, ch = _celda(W, H, g.get("celda", 15))
        a = _guarda(("te", W, H, str(g["lineas"]), en, g.get("cuerpo"), g.get("y")), lambda: cv2.max(cv2.max(*[_tecleado(g, 10 ** 6, W, H)[0][q] for q in "$>"]), _tecleado(g, 10 ** 6, W, H)[0]["!"]))
        if t < 1: _vuelo(f, a, m, (str(g["lineas"]), caja[4]), i, _u(t), cw, ch, g.get("signos"), col[">"], _bgr(w["color"]), 11, g.get("caos", .8), W, H)
        if t > .86: _solida(f, cv2.convertScaleAbs(m, alpha=_u((t - .86) / .2)), caja, w, i, 1., W, H, .62 + .6 * math.exp(-max(0, (t - 1) * D) / 4)); _golpe(f, int(i - en - D), 5, .8)


# ------------------------------------------------------------------ la toma hecha de código
def _hecho(im, i, celda, color, W, H, seed=3, llueve=.4, gana=1.35, signos=None):
    """la imagen escrita con símbolos. color "toma" = cada símbolo con el color de la imagen"""
    ce = _celda(W, H, celda); g = cv2.createCLAHE(2.2, (6, 6)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); q = cv2.merge([g, g, g])
    if color != "toma": return ea.codigo(q, i, ce, _bgr(color), seed=seed, llueve=llueve, gana=gana)
    c = ea.codigo(q, i, ce, (255, 255, 255), seed=seed, llueve=llueve * .5, gana=gana, cabeza=(40, 40, 40)); s = cv2.resize(cv2.resize(im, (W // ce[0] + 1, H // ce[1] + 1), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST); s = cv2.convertScaleAbs(s, alpha=1.5, beta=26); return cv2.multiply(c, s, scale=1 / 255)


def _funde(f, d, H):
    """apaga la orilla de una toma que no llena el cuadro: {"arriba": [y0, y1]} · {"abajo": [y0, y1]}"""
    if not d: return f
    y = np.linspace(0, 1, H); k = np.ones(H)
    if "arriba" in d: a, b = d["arriba"]; k *= _s((y - a) / (b - a))
    if "abajo" in d: a, b = d["abajo"]; k *= 1 - _s((y - a) / (b - a))
    return (f * k[:, None, None]).astype(np.uint8)


def co_persona(f, p, i, s, R):
    """la toma del plano se escribe con símbolos (celda 9). resuelve = cuadro en que se vuelve video, dur_res 10.
    texto + modo: dentro (la toma solo se ve dentro de la letra) · delante (palabra sólida sobre la toma) · detras (palabra detrás de la persona: pide `mate`, video en blanco y negro con el mismo encuadre)
    en = cuadro en que entra la palabra (de a poco, por celdas), color_texto, fondo .10 (lo que se ve fuera de la letra), luz 1 (dentro), orilla 7 (cuánto se mete el recorte de la persona), funde {arriba|abajo: [y0, y1]} para una toma que no llena el cuadro"""
    H, W = f.shape[:2]; p = _p(p, W, H); col = p.get("color", "verde"); f = _funde(f, p.get("funde"), H); c = _hecho(f, i, p.get("celda", 9), col, W, H, p.get("seed", 3), p.get("llueve", .4), p.get("gana", 1.35)); mo = p.get("modo", "delante"); a = p.get("resuelve"); o = c
    if a is not None and i >= a:                                            # el video real baja por columnas, detrás de las cabezas de la lluvia
        r = np.random.RandomState(8).rand(W // 24 + 1); fr = np.repeat(r, 24)[:W]; q = (i - a + 1) / max(1, p.get("dur_res", 10)); y = np.linspace(0, 1, H)[:, None]; u = (np.clip((q * 1.7 - fr[None] * .6 - y) * 9, 0, 1) * 255).astype(np.uint8); u3 = cv2.merge([u, u, u]); o = cv2.add(cv2.multiply(f, u3, scale=1 / 255), cv2.multiply(c, 255 - u3, scale=1 / 255)); b = cv2.multiply(u, 255 - u, scale=4 / 255); _suma(o, _tinta(b, _bgr(None if col == "toma" else col), .5))
    if not p.get("texto"): return o
    t = {**p, "color": p.get("color_texto", "blanco"), "halo": p.get("halo", .8)}; m, caja = _palabra(W, H, t); en = p.get("en", 0); l = _u((i - en + 1) / p.get("dur_en", 8))
    if l <= 0: return o
    if l < 1: cw, ch = _celda(W, H, 22); r = np.random.RandomState(12).rand(H // ch + 1, W // cw + 1).astype(np.float32); m = cv2.multiply(m, cv2.resize(((r < l) * 255).astype(np.uint8), None, fx=cw, fy=ch, interpolation=cv2.INTER_NEAREST)[:H, :W], scale=1 / 255)
    if mo == "dentro":                                                     # símbolos sobre la imagen aclarada: la letra se lee aunque la toma sea oscura
        fo = p.get("fondo", .10); b = cv2.convertScaleAbs(o, alpha=1 - (1 - fo) * l); z = f if col == "toma" or (a is not None and i >= a) else cv2.convertScaleAbs(o); hi = np.percentile(z[::9, ::9].max(2), 96); d = cv2.convertScaleAbs(z, alpha=min(3.2, 225 / max(30, hi)) * p.get("luz", 1.), beta=16); d = cv2.addWeighted(d, .52, cv2.convertScaleAbs(o, alpha=1.5), .85, 0)
        _tapa(b, m, d); an = max(3, int(min(W, H) / 200)) | 1; bo = cv2.subtract(cv2.dilate(m, np.ones((an, an), np.uint8)), m); e = _tinta(bo, _bgr(t["color"]), .9); _suma(b, e); _halo(b, cv2.multiply(d, cv2.merge([m] * 3), scale=1 / 255), .55); return b
    if mo == "detras":
        if not p.get("mate"): raise SystemExit("co_persona: modo «detras» necesita «mate» (video en blanco y negro de la persona; lo hace kit/preparar.py)")
        k = R.plate({**s, "src": p["mate"], "in": p.get("mate_in", s.get("in", 0))}, i, s["dur"])[:, :, 1]; n = max(3, int(round(p.get("orilla", 7) * min(W, H) / 1080))) | 1; k = cv2.GaussianBlur(cv2.erode(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))), (3, 3), 0); k3 = cv2.merge([k, k, k]); b = cv2.convertScaleAbs(o, alpha=1 - (1 - p.get("fondo", .45)) * l); _solida(b, m, caja, t, i, 1., W, H); som = cv2.resize(cv2.GaussianBlur(cv2.resize(k, (W // 6, H // 6), interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H)); b = cv2.multiply(b, 255 - cv2.convertScaleAbs(cv2.merge([som] * 3), alpha=.6), scale=1 / 255); return cv2.add(cv2.multiply(b, 255 - k3, scale=1 / 255), cv2.multiply(o, k3, scale=1 / 255))
    b = cv2.convertScaleAbs(o, alpha=1 - (1 - p.get("fondo", .62)) * l); _solida(b, m, caja, t, i, 1., W, H); return b


# ------------------------------------------------------------------ transición
def co_cortina(A, B, i, n, p, seed):
    """forma: lluvia (cae por columnas) · centro (se abre desde el centro) · ruido · palabra (B aparece dentro de `texto` y luego llena el cuadro). color "toma" o un color. 12–18 cuadros"""
    H, W = B.shape[:2]; p = _p(p, W, H); cw, ch = _celda(W, H, p.get("celda", 15)); C, R = W // cw + 1, H // ch + 1; fo = p.get("forma", "lluvia"); col = p.get("color", "toma"); t = (i + 1) / (n + 1); cola = p.get("cola", .34)
    def orden():
        r = np.random.RandomState(p.get("seed", 6)); y, x = np.mgrid[0:R, 0:C]; y = y / max(1, R - 1); x = x / max(1, C - 1)
        if fo == "centro": q = np.hypot((x - .5) * W, (y - .5) * H) / (np.hypot(W, H) / 2) * .82 + r.rand(R, C) * .18
        elif fo == "ruido": z = cv2.resize(r.rand(max(2, R // 7), max(2, C // 9)).astype(np.float32), (C, R), interpolation=cv2.INTER_CUBIC); q = np.argsort(np.argsort((z * .75 + r.rand(R, C) * .25).ravel())).reshape(R, C) / (R * C)
        elif fo == "palabra": q = np.where(_cubre(_palabra(W, H, p)[0], cw, ch) > .3, r.rand(R, C) * .16, .52 + r.rand(R, C) * .30 + .18 * np.abs(y - .5))
        else: q = y * .62 + r.rand(C)[None] * .38
        return q.astype(np.float32)
    q = _guarda(("co", W, H, cw, ch, fo, str(p.get("texto")), p.get("seed", 6)), orden); d = t * (1 + 2 * cola) - cola - q                  # d<0 aún es A · 0..cola símbolos · >cola ya es B
    u = np.clip((d + cola * .5) / (cola * .5), 0, 1); v = np.clip((d - cola * .45) / (cola * .55), 0, 1); up = lambda z: (lambda a: cv2.merge([a, a, a]))(cv2.resize((z * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST)[:H, :W])
    X = np.where(up((d > cola * .1).astype(np.float32)) > 0, B, A); G = _hecho(X, i + 40, p.get("celda", 15), col, W, H, 7, .25, 1.6); ca = np.exp(-((d - .02) / (cola * .16)) ** 2); L = _atlas(cw, ch, p.get("signos")); _suma(G, _tinta(_arma(L, _signos(C, R, len(L), i, 4, 3), ca, W, H), _bgr(None if col == "toma" else col, "verde") if col != "toma" else (235, 255, 240)))
    U, V = up(u), up(v); f = cv2.add(cv2.multiply(A, 255 - U, scale=1 / 255), cv2.multiply(cv2.add(cv2.multiply(G, 255 - V, scale=1 / 255), cv2.multiply(B, V, scale=1 / 255)), U, scale=1 / 255)); e = cv2.multiply(G, up(ca * (1 - v)), scale=1 / 255); _halo(f, e, .9); return f


SHOTS = {}
GFX = {h.__name__: _con_empuje(h) for h in (co_lluvia, co_viva, co_descifra, co_vuelve, co_consola)}
POST = {"co_persona": co_persona}
TRANS = {"co_cortina": co_cortina}
