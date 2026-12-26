"""ea_analogico: pantalla de tubo, cinta VHS y código vivo.

POST  ea_tubo     monitor de tubo: vidrio curvo, líneas de barrido, brillo de fósforo, banda que rueda      fuerza, curva
      ea_vhs      cinta: color corrido, líneas que tiemblan, banda de seguimiento, polvo                      fuerza, banda
      ea_codigo   el plano hecho de letras y símbolos que llueven; se puede resolver a video real             celda, color, resuelve (cuadro), forma (cuadro)
GFX   ea_osd      letras de videocasetera: PLAY ▶, contador y fecha                                           modo, fecha, reloj
TRANS ea_canal    cambio de canal con estática y salto vertical (6–8)
      ea_apaga    A se aplasta a una línea de luz y B se enciende (8–10)
      ea_cinta    la cinta se desgarra por renglones de A a B (6–9)
      ea_matriz   A se vuelve código, el código se vuelve B (10–14)
Todo en BGR y en fracciones del cuadro: sirve en 9:16 y 16:9.
"""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")
_c = {}
_AQ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _fuente(nom, sz):
    k = ("f", nom, sz)
    if k not in _c:
        for r in (f"{_AQ}/fonts/", f"{_AQ}/fonts/pv/", f"{_AQ}/fonts/gt/", f"{_AQ}/fonts/ea/"):
            if os.path.exists(r + nom):
                _c[k] = ImageFont.truetype(r + nom, sz); break
        else:
            raise SystemExit(f"ea_analogico: falta la fuente {nom}")
    return _c[k]


# ------------------------------------------------------------------ tubo
def _mapa(W, H, k):
    q = ("m", W, H, k)
    if q not in _c:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); u = x / W * 2 - 1; v = y / H * 2 - 1
        a = u * (1 + k * v * v) * (1 + k * .25 * u * u); b = v * (1 + k * .8 * u * u) * (1 + k * .25 * v * v)
        r = .06; dx = np.maximum(np.abs(a) - (1 - r), 0) / r; dy = np.maximum(np.abs(b) - (1 - r * W / H), 0) / (r * W / H)
        m = np.clip((1 - np.hypot(dx, dy)) * 9, 0, 1) * np.clip(1.06 - .34 * (u * u * .8 + v * v * .8) ** 1.3, 0, 1)
        mx, my = cv2.convertMaps(((a + 1) * W / 2).astype(np.float32), ((b + 1) * H / 2).astype(np.float32), cv2.CV_16SC2)
        _c[q] = (mx, my, cv2.merge([(np.clip(m, 0, 1) * 255).astype(np.uint8)] * 3))
    return _c[q]


def _barrido(W, H, per, hondo):
    q = ("b", W, H, per, hondo)
    if q not in _c:
        y = np.arange(H) % per; f = 1 - hondo * (np.cos(y / per * 2 * math.pi) * .5 + .5); a = np.repeat((f * 255).astype(np.uint8)[:, None], W, 1); a = cv2.merge([a, a, a])
        a[:, 0::3, 0] = (a[:, 0::3, 0] * .93).astype(np.uint8); a[:, 1::3, 1] = (a[:, 1::3, 1] * .93).astype(np.uint8); a[:, 2::3, 2] = (a[:, 2::3, 2] * .93).astype(np.uint8); _c[q] = a
    return _c[q]


def tubo(im, i, fuerza=1., curva=.05, linea=None):
    H, W = im.shape[:2]; per = linea or max(4, int(round(H / 320)))
    q = cv2.resize(im, (W // 6, H // 6), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(q, (0, 0), 5), (W, H))
    f = cv2.addWeighted(im, 1.06, g, .30 * fuerza, 0)
    f = cv2.multiply(f, _barrido(W, H, per, round(.34 * fuerza, 2)), scale=1 / 255 * (1.12 + .04 * math.sin(i * 2.1)))
    y0 = int((i * H * .012) % (H * 1.4) - H * .2); a, b = max(0, y0), min(H, y0 + int(H * .16))
    if b > a: f[a:b] = cv2.convertScaleAbs(f[a:b], alpha=1.09, beta=3)
    if curva:
        mx, my, m = _mapa(W, H, curva); f = cv2.multiply(cv2.remap(f, mx, my, cv2.INTER_LINEAR), m, scale=1 / 255)
    return f


# ------------------------------------------------------------------ cinta
def _ruidos(W, H):
    q = ("r", W, H)
    if q not in _c:
        r = np.random.RandomState(4); L = []
        for _ in range(7):
            n = r.normal(0, 1, (H // 3, W // 4)).astype(np.float32); n = cv2.GaussianBlur(n, (5, 1), 0); L.append(cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR))
        _c[q] = [(np.clip(n * 26 + 128, 0, 255)).astype(np.uint8) for n in L]
    return _c[q]


def vhs(im, i, fuerza=1., banda=None, seed=1):
    """banda: None = sola, cada tanto · fracción del alto donde va la banda rota · False = sin banda"""
    H, W = im.shape[:2]; r = np.random.RandomState(seed * 1009 + i)
    y = cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb); L, Cr, Cb = cv2.split(y)
    cr = cv2.resize(cv2.resize(Cr, (max(8, W // 26), H // 3), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR); cb = cv2.resize(cv2.resize(Cb, (max(8, W // 26), H // 3), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR)
    s = int(W * .011 * fuerza); cr = np.roll(cr, s, 1); cb = np.roll(cb, s // 2, 1)
    l = cv2.resize(cv2.resize(L, (int(W * .46), H), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR); l = cv2.addWeighted(l, 1.45, cv2.GaussianBlur(l, (0, 0), W / 260), -.45, 0)
    n = _ruidos(W, H)[r.randint(7)]; n = np.roll(n, (r.randint(H), r.randint(W)), (0, 1)); l = cv2.addWeighted(l, .93, n, .16 * fuerza, 9 - 128 * .16 * fuerza)
    f = cv2.cvtColor(cv2.merge([l, cv2.addWeighted(cr, 1.12, cr, 0, -15), cv2.addWeighted(cb, 1.12, cb, 0, -15)]), cv2.COLOR_YCrCb2BGR)
    # renglones: temblor fino, cabeza que patina abajo y banda de seguimiento
    yy = np.arange(H, dtype=np.float32); d = (np.sin(yy * .021 + i * 1.7) * 1.2 + np.repeat(r.normal(0, 1.1, H // 6 + 1), 6)[:H]) * fuerza * W / 1080
    z = int(H * .024); d[-z:] += np.linspace(0, W * .11, z) + r.normal(0, 5, z); b = None
    if banda is None: c = (i % 97) / 97; b = c * 1.5 - .1 if c < .74 else None
    elif banda is not False: b = float(banda)
    if b is not None:
        w = np.exp(-((yy / H - b) / .022) ** 2); d += w * W * .05 * (1 + .6 * r.rand()) * fuerza
    mx = np.arange(W, dtype=np.float32)[None] - d[:, None]; my = np.repeat(yy[:, None], W, 1); f = cv2.remap(f, mx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if b is not None and -.05 < b < 1.05:
        a0, a1 = max(0, int((b - .02) * H)), min(H, int((b + .012) * H))
        for _ in range(int(26 * fuerza)):
            if a1 - a0 < 4: break
            y0 = r.randint(a0, a1); x0 = r.randint(-W // 5, W); w = r.randint(W // 20, W // 3); f[y0:y0 + r.randint(2, 5), max(0, x0):max(0, x0 + w)] = r.randint(150, 245)
    for _ in range(r.poisson(1.6 * fuerza)):
        y0 = r.randint(H); x0 = r.randint(W); w = r.randint(W // 30, W // 7); f[y0:y0 + 3, x0:x0 + w] = cv2.addWeighted(f[y0:y0 + 3, x0:x0 + w], .3, np.full_like(f[y0:y0 + 3, x0:x0 + w], 255), .7, 0) if x0 + 2 < W else 0
    return f


# ------------------------------------------------------------------ código vivo
GL = "01<>[]{}#$%&*+=/\\|;:?!ABCDEFHKLMNRSTXYZ0123456789アイウエカキクコサシスセタチツナニネハヒフホマミムモヤヨラリルレワン"


def _atlas(cw, ch):
    q = ("a", cw, ch)
    if q not in _c:
        L = []
        for g in GL:
            jp = ord(g) > 0x3000; ft = _fuente("NotoSansJP-kana.otf", int(ch * .72)) if jp else _fuente("IBMPlexMono-Medium.ttf", int(ch * .86))
            a = Image.new("L", (cw, ch)); d = ImageDraw.Draw(a); d.text((cw / 2, ch / 2), g, font=ft, fill=255, anchor="mm"); L.append(np.array(a.transpose(Image.FLIP_LEFT_RIGHT) if jp else a))
        L = sorted(L, key=lambda a: a.mean()); _c[q] = np.stack(L)
    return _c[q]


def lluvia(W, H, i, celda=(18, 30), seed=3, dens=1., fps=24):
    """brillo 0..1 por celda de la lluvia de código (cola que se apaga) y dónde va la cabeza"""
    cw, ch = celda; C, R = W // cw + 1, H // ch + 1; q = ("l", C, R, seed)
    if q not in _c: r = np.random.RandomState(seed); _c[q] = [(r.uniform(9, 26, C), r.uniform(0, 400, C), r.uniform(12, 34, C), r.rand(C)) for _ in range(2)]
    t = i / fps; B = np.zeros((R, C), np.float32); K = np.zeros((R, C), np.float32); y = np.arange(R)[:, None]
    for v, f0, lar, az in _c[q]:
        per = R + lar + 14; cab = (f0 + v * t) % per; d = cab[None] - y; on = (az < dens)[None]; B = np.maximum(B, np.where((d >= 0) & on, np.exp(-d / (lar[None] * .42)), 0)); K = np.maximum(K, np.where((d >= 0) & (d < 1) & on, 1, 0))
    return B, K


def codigo(im, i, celda=(18, 30), color=(140, 255, 64), piso=.0, seed=3, llueve=.75, gana=1.25, cabeza=(225, 255, 235)):
    """im BGR (o None = solo lluvia) → el plano hecho de símbolos; color en el mismo orden que im"""
    H, W = (im.shape[:2] if im is not None else (1920, 1080)); cw, ch = celda; C, R = W // cw + 1, H // ch + 1; A = _atlas(cw, ch); n = len(A); r = np.random.RandomState(seed); base = r.randint(0, n, (R, C)); fase = r.randint(0, 60, (R, C))
    cambia = ((i + fase) // 7); G = (base + cambia * 31 + (cambia * cambia) % 17) % n; B, K = lluvia(W, H, i, celda, seed)
    if im is not None:
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); g = cv2.resize(g, (C, R), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; lo, hi = np.percentile(g, 4), np.percentile(g, 97); g = np.clip((g - lo) / max(.12, hi - lo), 0, 1); g = g ** .9
        G = np.where(g > .72, n - 1 - (G % (n // 3)), np.where(g < .28, G % (n // 3), G)); L = np.clip(g * (1 - llueve + llueve * (B * .9 + .35)) * gana + B * .10, piso, 1); K = K * (.25 + .75 * g)
    else: L = B
    a = A[G].transpose(0, 2, 1, 3).reshape(R * ch, C * cw)[:H, :W]; l = cv2.resize((np.clip(L, 0, 1) * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST)[:H, :W]; k = cv2.resize((np.clip(K, 0, 1) * 255).astype(np.uint8), (C * cw, R * ch), interpolation=cv2.INTER_NEAREST)[:H, :W]
    m = cv2.multiply(a, l, scale=1 / 255); mk = cv2.multiply(a, k, scale=1 / 255); f = cv2.merge([cv2.convertScaleAbs(m, alpha=c / 255) for c in color]); f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(mk, alpha=c / 255) for c in cabeza]))
    if im is not None: f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(cv2.resize((g * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR), alpha=c / 255 * .13) for c in color]))
    q = cv2.resize(f, (W // 5, H // 5), interpolation=cv2.INTER_AREA); return cv2.add(f, cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(q, (0, 0), 4), (W, H)), alpha=.9))


def _hex(h, d): return tuple(int(x) for x in PE.hex2bgr(h)) if h else d


def ea_tubo(f, p, i, s, R): return tubo(f, i, p.get("fuerza", 1.), p.get("curva", .05))
def ea_vhs(f, p, i, s, R): return vhs(f, i, p.get("fuerza", 1.), p.get("banda"), p.get("seed", 1))


def ea_codigo(f, p, i, s, R):
    H, W = f.shape[:2]; k = p.get("celda", 18); c = codigo(f, i, (int(k * W / 1080), int(k * 5 / 3 * W / 1080)), _hex(p.get("color"), (140, 255, 64)), seed=p.get("seed", 3), llueve=p.get("llueve", .7)); a = p.get("resuelve")
    if a is None or i < a: return c
    q = min(1, (i - a) / p.get("dur_res", 9)); m = lluvia(W, H, i, (24, 40), 9)[0]; y = np.linspace(0, 1, m.shape[0])[:, None]; u = np.clip((q * 1.5 - y * .9 + m * .3) * 3, 0, 1).astype(np.float32); u = cv2.resize((u * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST); u = cv2.merge([u, u, u])
    return cv2.add(cv2.multiply(f, u, scale=1 / 255), cv2.multiply(c, 255 - u, scale=1 / 255))


# ------------------------------------------------------------------ letras de videocasetera
def osd(W, H, i, modo="PLAY", fecha="01 ENE 2027", reloj=0, fps=24):
    """máscara 0..255 con PLAY ▶, contador y fecha"""
    s = i // fps + reloj; k = ("o", W, H, modo, fecha, s, (i // 12) % 2)
    if k not in _c:
        if len(_c) > 400: [_c.pop(q) for q in [q for q in _c if q[0] == "o"]]
        a = Image.new("L", (W, H)); d = ImageDraw.Draw(a); z = int(W * .066); ft = _fuente("VT323-Regular.ttf", z); x, y = int(W * .085), int(H * .125)
        if modo != "REC" or (i // 12) % 2: d.text((x, y), modo, font=ft, fill=255)
        w = ft.getlength(modo) + z * .3; h = z * .52; yy = y + z * .30
        if modo == "PLAY": d.polygon([(x + w, yy), (x + w, yy + h), (x + w + h * .9, yy + h / 2)], fill=255)
        if modo in ("REW", "FF"):
            for j in (0, 1): q = x + w + j * h * .8; d.polygon([(q + h * .8, yy), (q + h * .8, yy + h), (q, yy + h / 2)] if modo == "REW" else [(q, yy), (q, yy + h), (q + h * .8, yy + h / 2)], fill=255)
        if modo == "REC" and (i // 12) % 2: d.ellipse((x + w, yy, x + w + h, yy + h), fill=255)
        if modo == "PAUSA": [d.rectangle((x + w + j * h * .5, yy, x + w + j * h * .5 + h * .28, yy + h), fill=255) for j in (0, 1)]
        d.text((W - x, y), f"SP {s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}", font=ft, fill=255, anchor="ra"); d.text((x, H * .765), fecha, font=ft, fill=255); _c[k] = np.array(a)
    return _c[k]


def ea_osd(f, g, i, W, H, k, R):
    m = osd(W, H, i, g.get("modo", "PLAY"), g.get("fecha", "01 ENE 2027"), g.get("reloj", 0)); s = np.roll(m, (4, 4), (0, 1)); q = cv2.merge([m, m, m]); f[:] = cv2.subtract(f, cv2.convertScaleAbs(cv2.merge([s, s, s]), alpha=.7)); f[:] = cv2.add(f, q)


# ------------------------------------------------------------------ transiciones
def _estatica(W, H, i, seed=5):
    r = np.random.RandomState(seed * 77 + i); n = cv2.resize(r.randint(0, 256, (H // 4, W // 6), np.uint8).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST); n = cv2.convertScaleAbs(n, alpha=.85); n[::6] //= 3; return cv2.merge([n, n, n])
def ea_canal(A, B, i, n, p, seed):
    H, W = B.shape[:2]; t = (i + 1) / (n + 1); E = _estatica(W, H, i, seed or 5)
    if t < .55: return cv2.addWeighted(np.roll(A, int(H * .25 * t * t), 0), .35, E, .75, 0) if t > .2 else cv2.addWeighted(A, .6, E, .5, 0)
    q = (t - .55) / .45; f = np.roll(B, int(H * .34 * (1 - q) ** 2), 0); return vhs(cv2.addWeighted(f, .55 + .45 * q, E, .5 * (1 - q), 0), i, 1.4, False, 3)
def _aplasta(X, a, b):
    H, W = X.shape[:2]; h, w = max(3, int(H * a)), max(6, int(W * b)); f = np.zeros_like(X); q = cv2.convertScaleAbs(cv2.resize(X, (w, h), interpolation=cv2.INTER_AREA), alpha=1 + 1.6 * (1 - a), beta=int(90 * (1 - a) ** 2)); f[(H - h) // 2:(H - h) // 2 + h, (W - w) // 2:(W - w) // 2 + w] = q
    g = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)); return cv2.add(f, cv2.convertScaleAbs(g, alpha=1.5))
def ea_apaga(A, B, i, n, p, seed):
    t = (i + 1) / (n + 1)
    if t < .45: q = 1 - t / .45; return _aplasta(A, max(.002, q ** 3), 1)
    if t < .62: q = (t - .45) / .17; return _aplasta(A, .002, max(.01, 1 - q))
    q = (t - .62) / .38; return _aplasta(B, max(.004, q ** 2.2), 1)
def ea_cinta(A, B, i, n, p, seed):
    H, W = B.shape[:2]; t = (i + 1) / (n + 1); r = np.random.RandomState(seed + i * 7 if seed else i * 7); c = r.rand(H // 22 + 1).repeat(22)[:H]; y = np.linspace(0, 1, H); m = (t * 1.7 - (1 - y) * .7 + (c - .5) * .5) > .5; f = np.where(m[:, None, None], B, A).astype(np.uint8); d = ((c - .5) * W * .35 * math.sin(math.pi * t)).astype(np.float32)
    mx = np.arange(W, dtype=np.float32)[None] - d[:, None]; f = cv2.remap(f, mx.astype(np.float32), np.repeat(np.arange(H, dtype=np.float32)[:, None], W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); return vhs(f, i, 1.6, 1 - t, 5)
def ea_matriz(A, B, i, n, p, seed):
    H, W = B.shape[:2]; t = (i + 1) / (n + 1); ce = (int(20 * W / 1080), int(33 * W / 1080)); col = _hex(p.get("color"), (140, 255, 64)); X = A if t < .5 else B; c = codigo(X, i + 40, ce, col, seed=7, llueve=.35); q = min(1, t / .28) if t < .5 else min(1, (1 - t) / .32)
    m = lluvia(W, H, i, (24, 40), 4)[0]; u = np.clip((q * 1.6 - .6 + m * .6) * 2.2, 0, 1).astype(np.float32); u = cv2.resize((u * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST); u = cv2.merge([u, u, u]); return cv2.add(cv2.multiply(c, u, scale=1 / 255), cv2.multiply(X, 255 - u, scale=1 / 255))


SHOTS = {}
GFX = {"ea_osd": ea_osd}
POST = {"ea_tubo": ea_tubo, "ea_vhs": ea_vhs, "ea_codigo": ea_codigo}
TRANS = {"ea_canal": ea_canal, "ea_apaga": ea_apaga, "ea_cinta": ea_cinta, "ea_matriz": ea_matriz}
