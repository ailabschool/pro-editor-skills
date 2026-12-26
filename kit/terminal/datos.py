#!/usr/bin/env python3
"""ESCENAS NEÓN DE DATOS: 24 escenas dibujadas que cuentan una relación (crece, se atora, se reparte, se desvía…) y se componen solas en 9:16 y en 16:9.
El formato se elige antes de importar: FORMATO=16:9 en el entorno (sin nada, 9:16).

    import datos
    v.dato(0, 2.4, datos.embudo, "entran *setenta*", "salen siete", ent=70, sal=7)      # con pieza/terminal: deja plano y sonido
    datos.embudo(2.4, "entran *setenta*", "salen siete")                                # suelta: devuelve un MP4 mudo

Todas reciben (dur, dice, pie, …). `dice` y `pie` son la frase de la voz:
    "entran *setenta* al día"       entra palabra por palabra; lo que va entre asteriscos sale en naranja; | parte el renglón
    ("texto", inicio, paso)         lo mismo con su tiempo en segundos
    [("palabra", t), …]             con el tiempo de cada palabra (v.W("frase", t) lo da solo)
python3 datos.py hoja hoja.jpg [escena…]   una hoja con todas (o las que pidas)"""
import cv2, numpy as np, math, os, sys
from PIL import Image, ImageDraw
import cine, trazo
from cine import *
from cine import _sac, _falla
from trazo import Z, P, S, mz, cam3, G2
V = 8; VER = H > W; SON = []
cl = lambda v, a=0., b=1.: min(b, max(a, v))
sv = lambda u: 3 * u * u - 2 * u ** 3
def _s(tipo, t, db=0., dur=None): SON.append((tipo, max(0., t), db, dur))
ent_ = lambda *v: tuple(int(round(q)) for q in v)
def punto(z, x, y, r, col=HU, luz=None, halo=9):
    """disco que emite luz"""
    cv2.circle(z.e, ent_(x, y), int(r + halo), tuple(int(v) for v in (luz or col)), -1); cv2.circle(z.b, ent_(x, y), int(r + halo * .7), tuple(int(v * .8) for v in (luz or col)), -1, cv2.LINE_AA); cv2.circle(z.b, ent_(x, y), max(1, int(r)), tuple(int(v) for v in col), -1, cv2.LINE_AA)

# ══ dónde va cada cosa ══
class Lugar:
    """lado: figura de 900×900; en 9:16 al centro con la frase arriba, en 16:9 a un costado con la frase en columna. ancho: la figura cruza el cuadro y la frase va arriba"""
    def __init__(s, modo="lado", lado="der"):
        s.modo, s.lado = modo, lado
        if VER: s.cx, s.cy, s.w, s.h = 540, 950, 900 if modo == "lado" else W, 900
        elif modo == "lado": s.cx, s.cy, s.w, s.h = (1390 if lado == "der" else 530), 540, 900, 900
        else: s.cx, s.cy, s.w, s.h = 960, 590, W, 640
def _frase(x, t0=.12, paso=.13):
    """→ renglones [[(palabra, t, color)]]"""
    if not x: return []
    if isinstance(x, list): return [[(a[0], a[1], a[2].get("col", HU) if len(a) > 2 else HU) for a in x]]
    if isinstance(x, tuple): x, t0, paso = (list(x) + [t0, paso][len(x) - 1:])[:3]
    out = []; n = 0; on = False
    for ren in x.split("|"):
        q = []
        for w in ren.split():
            ini, fin = w.startswith("*"), w.rstrip(".,:;?!").endswith("*") and len(w) > 1; on = on or ini; q.append((w.replace("*", ""), t0 + paso * n, NA if on else HU)); on = on and not fin; n += 1
        out.append(q)
    return out
def _an(q, sz): return sum(ancho(w, "sb", sz) for w, _, _ in q) + .27 * sz * (len(q) - 1)
def _parte(L, sz, maxi):
    """reparte en renglones que quepan en maxi"""
    out = []
    for q in L:
        r = []
        for w in q:
            if r and _an(r + [w], sz) > maxi: out.append(r); r = []
            r.append(w)
        out.append(r)
    return out
def _compone(dice, pie, o):
    """[(renglón, x izquierda, línea base, tamaño)] de la frase y del pie"""
    L, Q = _frase(dice), _frase(pie, .7); R = []
    if not VER and o.modo == "lado":
        x = 110 if o.lado == "der" else W - 110 - 780; s1, s2 = 150, 84; a = _parte(L, s1, 780); m = max([_an(q, s1) for q in a] or [0]); s1 = s1 * min(1, 780 / m) if m else s1; b = _parte(Q, s2, 780); alto = len(a) * s1 * 1.06 + (34 + len(b) * s2 * 1.12 if b else 0); y = 540 - alto / 2 + s1 * .84
        for q in a: R.append((q, x, y, s1)); y += s1 * 1.06
        y += 34 - s1 * 1.06 + s2 * 1.16
        for q in b: R.append((q, x, y, s2)); y += s2 * 1.12
    else:
        maxi, s1, s2 = (W * .87, 120, 92) if VER else (W * .8, 116, 74); a = _parte(L, s1, maxi); s1 = min([s1] + [s1 * maxi / _an(q, s1) for q in a]); y = (400 if VER else 172) - (len(a) - 1) * s1 * 1.04 * (.72 if VER else .5)
        for q in a: R.append((q, W / 2 - _an(q, s1) / 2, y, s1)); y += s1 * 1.04
        b = _parte(Q, s2, maxi); s2 = min([s2] + [s2 * maxi / _an(q, s2) for q in b]); y = 1500 if VER else 1010 - (len(b) - 1) * s2 * 1.1
        for q in b: R.append((q, W / 2 - _an(q, s2) / 2, y, s2)); y += s2 * 1.1
    return R
_so = {}
def _sombra(capas, x0, y0, x1, y1, k=.94):
    """oscurece con orilla suave detrás de un renglón, para que se lea encima de lo que sea"""
    x0, y0, x1, y1 = ent_(max(0, x0), max(0, y0), min(W, x1), min(H, y1)); c = (x1 - x0, y1 - y0)
    if min(c) < 8: return
    if c not in _so: a = np.zeros((c[1] // 4 + 2, c[0] // 4 + 2), np.float32); m = max(3, c[1] // 13); a[m:-m, m:-m] = 1; _so[c] = cv2.resize(cv2.GaussianBlur(a, (0, 0), m * .55), c)[..., None]
    for a in capas: q = a[y0:y1, x0:x1]; q[:] = (q * (1 - k * _so[c])).astype(np.uint8)
def _texto(z, t, R, sombra):
    for q, x, y, sz in R:
        if t < q[0][1]: continue
        if sombra: v = [w for w in q if t >= w[1]]; _sombra((z.b, z.e), x - sz * .8, y - sz * 1.35, x + _an(v, sz) + sz * .8, y + sz * .75)
        for w, t0, c in q: z.pal(t0, t, w, x, y, "sb", sz, c, "l", .75); x += ancho(w, "sb", sz) + .27 * sz
def _neon(nom, dur, fig, o, dice, pie, par, post=None, k=1.1, sombra=False, fondo=True):
    R = _compone(dice, pie, o)
    def draw(i, t):
        z = C(i, fondo); fig(z, i, t); _texto(z, t, R, sombra); im = z.sale(k); return post(im, i, t) if post else im
    return cine.render("dato_" + nom, dur, draw, [par, dice, pie, o.modo, o.lado, V])
def _linea(nom, dur, dib, o, dice, pie, par, glow=1.):
    """escena de trazo fino (lienzo de trazo.py)"""
    R = _compone(dice, pie, o)
    def draw(i, t):
        z = Z(t); dib(z, t)
        for q, x, y, sz in R:
            for w, t0, c in q:
                n = fr(t, t0)
                if n >= 0: z.tx(w, x, y, "sb", sz, c, (.35, .7, .92)[n] if n < 3 else 1, "l", blur=(12, 6, 2)[n] if n < 3 else 0)
                x += ancho(w, "sb", sz) + .27 * sz
        return z.sale(glow)
    return cine.render("dato_" + nom, dur, draw, [par, dice, pie, o.modo, o.lado, V])
def golpe(*T, amp=14):
    """sacudida corta en esos segundos"""
    def f(im, i, t):
        for a in T:
            if a is not None and 0 <= fr(t, a) < 4: return _sac(im, i, amp)
        return im
    return f

# ══ cantidades ══
def contador(dur, dice=None, pie=None, a=0, b=1000, t0=.1, t1=1.2, pre="", suf="", col=HU, mil=True, col_fin=None):
    """cifra gigante que rueda como odómetro de a hasta b (sube o baja). col_fin: color al que cambia cuando llega"""
    o = Lugar("ancho"); f_ = lambda v: f"{pre}{int(v):,}{suf}" if mil else f"{pre}{int(v)}{suf}"; may = f_(max(a, b)); sy = 1.5 if VER else 1.18; s0 = min(cabe(may, "anton", W * (.85 if VER else .74)), (560 if VER else 520) / (sy * .86)); m0, _, bl, _ = mask("0", "anton", s0); ys = np.where(m0.max(1) > 40)[0]; ya, yb = ys[0], ys[-1]; ch = int((yb - ya) * sy) + 26
    def tira(c): m = cv2.resize(mask(c, "anton", s0)[0], None, fx=1, fy=sy, interpolation=cv2.INTER_CUBIC); q = max(0, int(ya * sy) - 13); return m[q:q + ch]
    dg = {c: tira(c) for c in "0123456789"}; am = max(m.shape[1] for m in dg.values()); dg = {c: np.pad(m, ((0, ch - m.shape[0]), ((am - m.shape[1]) // 2, am - m.shape[1] - (am - m.shape[1]) // 2))) for c, m in dg.items()}
    _s("contador", t0, 3, t1 - t0); _s("hit", t1); _s("sub", t1)
    def fig(z, i, t):
        p = cl((t - t0) / (t1 - t0)); v = a + (b - a) * (1 - (1 - p) ** 3); v = b if p >= 1 else v; tx = f_(v); k = fr(t, t1); es = 1 + (.05 * max(0, 1 - k / 5) if k >= 0 else 0); lay = np.zeros((H, W), np.uint8); x = W / 2 - ancho(tx, "anton", s0) / 2; y0 = int(o.cy - ch / 2); j = sum(c.isdigit() for c in tx)
        for c in tx:
            w = ancho(c, "anton", s0); m = None
            if c.isdigit():
                j -= 1; pot = 10 ** j; q = v / pot; d = int(q) % 10; f = q % 1; f = 0 if p >= 1 else (cl((f - .72) / .28) if j else f); vel = 0 if p >= 1 else min(60, abs(b - a) / pot * 3 * (1 - p) ** 2 / (t1 - t0) / FPS * 60)
                if v >= pot or p >= 1 or j == 0:
                    g = np.vstack([dg[str(d)], dg[str((d + 1) % 10)]]); h = int(f * ch); m = g[h:h + ch]; m = cv2.blur(m, (1, int(vel) | 1)) if vel > 6 else m; xa = int(x + w / 2 - am / 2)
            elif c != "," or v >= 1000 or p >= 1: m = tira(c) if c != "," else cv2.resize(mask(c, "anton", s0)[0], None, fx=1, fy=sy)[max(0, int(ya * sy) - 13):]; xa = int(x - mask(c, "anton", s0)[3])
            if m is not None: x0 = max(0, xa); q = m[:, x0 - xa:x0 - xa + W - x0]; r = lay[y0:y0 + q.shape[0], x0:x0 + q.shape[1]]; r[:] = np.maximum(r, q[:r.shape[0]])
            x += w + TR["anton"] * s0
        if es != 1: lay = cv2.warpAffine(lay, np.float32([[es, 0, W / 2 * (1 - es)], [0, es, o.cy * (1 - es)]]), (W, H))
        z.pon(lay, 0, 0, col_fin if col_fin and k >= 0 else col, 1, .42 if k < 0 else .5 + .45 * max(0, 1 - k / 8))
    return _neon("contador", dur, fig, o, dice, pie, [a, b, t0, t1, pre, suf, col, mil, col_fin], golpe(t1))
def rejilla(dur, dice=None, pie=None, n=64, k=6, cols=8, t_k=1., cifra=None, on=VE, off=(62, 66, 78), lado="der"):
    """de n, solo k: los cuadros se pintan uno por uno y al final se encienden los que cuentan. cifra=(texto, t)"""
    o = Lugar("lado", lado); rows = -(-n // cols); alto = 650 if cifra else 880; p = min(900 / cols, alto / rows); x0 = o.cx - p * cols / 2; y0 = o.cy - 440 + (alto - p * rows) / 2; el = set(np.random.default_rng(21).permutation(n)[:k].tolist()); T = [-.12 + .6 * j / n for j in range(n)]; _s("contador", .02, 4, .6); _s("hit", t_k); _s("brillo", t_k, -2)
    def fig(z, i, t):
        kk = fr(t, t_k)
        for j in range(n):
            q = fr(t, T[j])
            if q < 0: continue
            a, b = j % cols, j // cols; s = p * .76 * min(1, (q + 1) / 4); cx, cy = x0 + (a + .5) * p, y0 + (b + .5) * p; g = kk - (a + b) * .45; c = (150, 154, 166) if g < 0 else on if j in el else off; f = 1.
            if g >= 0 and j in el: s *= 1 + .16 * max(0, 1 - g / 7) + .03 * math.sin(t * 6 + j)
            z.caja(cx - s / 2, cy - s / 2, s, s, c, f, (.25 if g < 0 else .9 if j in el else .05))
        if cifra and t >= cifra[1]: m = fr(t, cifra[1]); s0 = min(cabe(cifra[0], "anton", 760), 250); z.txt(cifra[0], o.cx, o.cy + 440, "anton", s0, on, 1, "m", .6, pix=(40, 20)[m] if m < 2 else 0)
    return _neon("rejilla", dur, fig, o, dice, pie, [n, k, cols, t_k, cifra, on, off], golpe(t_k, amp=9))
def crono(dur, dice=None, pie=None, a=0, b=480, t0=.1, t1=1.5, fmt="hm", unidad="", col=NA, lado="der"):
    """aro que se llena mientras corre el tiempo. a y b en minutos; fmt: hm → 7:45, n → número solo"""
    o = Lugar("lado", lado); cx, cy, R = o.cx, o.cy, 350; [_s("reloj", t0 + d, 0, .8) for d in np.arange(0, max(.1, t1 - t0), .8)]; _s("tono", t1, 2)
    def fig(z, i, t):
        p = cl((t - t0) / (t1 - t0)); p = p * p * (3 - 2 * p); v = a + (b - a) * p; k = fr(t, t1); ap = ease(t / .4)
        for j in range(int(60 * ap)):
            an = math.radians(j * 6 - 90); q = j / 60 <= p; r0 = R + 34; r1 = r0 + (50 if j % 5 == 0 else 28); z.linea([(cx + r0 * math.cos(an), cy + r0 * math.sin(an)), (cx + r1 * math.cos(an), cy + r1 * math.sin(an))], col if q else (70, 74, 88), 6, 1 if q else .1, q)
        z.linea([(cx + R * math.cos(q), cy + R * math.sin(q)) for q in np.linspace(0, 6.284, 120)], (44, 46, 54), 4, .1, False); fi = -math.pi / 2 + 2 * math.pi * p; z.linea([(cx + R * math.cos(q), cy + R * math.sin(q)) for q in np.linspace(-math.pi / 2, max(fi, -math.pi / 2 + .02), 120)], col, 16, 1); punto(z, cx + R * math.cos(fi), cy + R * math.sin(fi), 18, HU, halo=11)
        v = int(round(v)); tx = f"{v // 60}:{v % 60:02d}" if fmt == "hm" else f"{v:,}"; mx = max(ancho(q, "anton", 100) for q in ((f"{int(a) // 60}:00", f"{int(b) // 60}:00") if fmt == "hm" else (f"{a:,}", f"{b:,}"))); s0 = min(280, 100 * 520 / mx) * (1 + .06 * (max(0, 1 - k / 6) if k >= 0 else 0)); z.txt(tx, cx, cy + s0 * (.31 if unidad else .43), "anton", s0, HU, 1, "m", .6); unidad and z.txt(unidad, cx, cy + s0 * .31 + 92, "sb", 60, GR, 1, "m", .3)
    return _neon("crono", dur, fig, o, dice, pie, [a, b, t0, t1, fmt, unidad, col], golpe(t1, amp=8))
def tablero(dur, dice=None, pie=None, msgs=("¿ya quedó?", "es urgente", "te lo reenvío"), t_ac=.5, vmax=1100, quien="mensaje", cifra=None):
    """avisos que llegan de a uno y se aceleran hasta volverse borrón. cifra=(tope, t): cuántos van"""
    o = Lugar("ancho"); rng = np.random.default_rng(11); cs = [CI, RS, MO, VE, NA, AM]; cw, chh, paso = (900, 176, 200) if VER else (590, 158, 180); ncol = 1 if VER else 3; T_ = []; sz = min([52] + [cabe(m, "m", cw - 170) for m in msgs]); [_s("celular" if q % 2 else "ui", q * .22, -2, .3) for q in range(int(max(1, t_ac / .22)) + 2)]; _s("whoosh_l", min(dur - .3, t_ac + .9), 1)
    for j in range(24):
        im = Image.new("RGB", (cw, chh), (8, 9, 12)); d = ImageDraw.Draw(im); c = cs[j % 6]; d.rounded_rectangle((1, 1, cw - 2, chh - 2), 28, fill=(21, 22, 29), outline=(62, 64, 76), width=2); d.ellipse((28, 34, 102, 108), fill=tuple(int(v * .28) for v in c), outline=c, width=5); d.ellipse((57, 63, 73, 79), fill=c); d.text((128, 26), f"{quien} {rng.integers(100, 999)}", font=font("mono", 34), fill=c); d.text((128, 72), msgs[j % len(msgs)], font=font("m", sz), fill=(240, 239, 234)); T_.append(np.array(im))
    pos = lambda t: 330 * t + vmax * max(0, t - t_ac) ** 2 * .9
    def fig(z, i, t):
        v = pos(t + 1 / FPS) - pos(t); lay = z.b
        for g in range(ncol):
            u = pos(t) * (1, .82, 1.14)[g] + (H * .72, H * .5, H * .86)[g] if not VER else pos(t) + 1100; xg = 90 if VER else 60 + g * 605
            for j in range(int(u // paso) - H // paso - 1, int(u // paso) + 1):
                y0 = int(H - 20 - (u - j * paso)); a, b = max(0, y0), min(H, y0 + chh); x0 = xg + ((14 if j % 2 else -14) if VER else 0)
                if b > a: lay[a:b, x0:x0 + cw] = T_[(j + g * 7) % 24][a - y0:b - y0]
        if v > 14: lay[:] = cv2.blur(lay, (1, int(min(170, v * .8)) | 1))
        lay[:] = (lay * np.clip(1 - np.abs(np.linspace(-1.02, 1.02, H)) ** 4, 0, 1)[:, None, None] * (1 if v < 30 else max(.45, 1 - v / 420))).astype(np.uint8); z.e[:] = (lay * .28).astype(np.uint8)
        if cifra and t >= cifra[1]: tx = f"{int(cifra[0] * ease((t - cifra[1]) / max(.3, dur - cifra[1] - .3))):,}"; s0 = min(cabe(f"{cifra[0]:,}", "anton", W * (.84 if VER else .5)), 430); y = o.cy + s0 * .43; _sombra((z.b, z.e), W * .02, y - s0 * 1.2, W * .98, y + s0 * .35, .75); z.txt(tx, W / 2, y, "anton", s0, HU, 1, "m", .6)
    return _neon("tablero", dur, fig, o, dice, pie, [msgs, t_ac, vmax, quien, cifra], sombra=True)

# ══ comparar y decidir ══
def tarjetas(dur, dice=None, pie=None, items=(("respaldos", True, .2), ("llave única", False, .8), ("bitácora", True, 1.4)), lado="der"):
    """renglones que entran de los lados y se marcan. items: [(texto, True ✓ | False ✗ | None ·, t)] o con un detalle al final"""
    o = Lugar("lado", lado); n = len(items); al = min(230, 880 / n - 36); paso = al + 36; y0 = o.cy - (paso * n - 36) / 2; x0 = o.cx - 450; [(_s("swish", q[2], -1), _s("aprobado" if q[1] else "negado" if q[1] is False else "ui", q[2] + .25)) for q in items]
    def fig(z, i, t):
        act = max([j for j, q in enumerate(items) if t >= q[2]] or [-1])
        for j, q in enumerate(items):
            tx, ok, t0 = q[:3]; det = q[3] if len(q) > 3 else None; k = fr(t, t0)
            if k < 0: continue
            e = expo((k + 1) / 7); col = VE if ok else RO if ok is False else NA; x = x0 + (1 - e) * 420 * (1 if j % 2 else -1); y = y0 + j * paso; viv = j == act; f = 1 if viv else .6; z.caja(x + 3, y + 3, 894, al - 6, (15, 16, 21), .96); z.rr(x, y, 900, al, 40, tuple(int(v * f) for v in col), 5, 1. if viv else .3, p=min(1, (k + 1) / 8)); s0 = min(cabe(tx, "sb", 620), 100, al * .5); z.pal(t0 + .04, t, tx, x + 56, y + (al * .47 if det else al / 2 + s0 * .35), "sb", s0, HU if viv else (200, 200, 198), "l"); det and z.pal(t0 + .2, t, det, x + 58, y + al * .8, "mono", min(46, cabe(det, "mono", 620)), col, "l")
            cx, cy = x + 790, y + al / 2; p = ease((k - 5) / 7)
            if p <= 0: continue
            if ok: L = [(cx - 50, cy + 4), (cx - 14, cy + 42), (cx + 60, cy - 50)]; z.linea(L[:2] if p < .5 else [L[0], L[1], (L[1][0] + 74 * (2 * p - 1), L[1][1] - 92 * (2 * p - 1))], col, 14, 1)
            elif ok is False: z.linea([(cx - 44, cy - 44), (cx - 44 + 88 * min(1, p * 2), cy - 44 + 88 * min(1, p * 2))], col, 14, 1); p > .5 and z.linea([(cx + 44, cy - 44), (cx + 44 - 88 * (2 * p - 1), cy - 44 + 88 * (2 * p - 1))], col, 14, 1)
            else: punto(z, cx, cy, 22, col, halo=12)
    mal = [q[2] + .25 for q in items if q[1] is False]
    return _neon("tarjetas", dur, fig, o, dice, pie, [items], lambda im, i, t: _falla(im, i, .4) if any(0 <= fr(t, a) < 3 for a in mal) else im)
def versus(dur, A=dict(titulo="a mano", valor="6 h", nota="cada lunes", t=.1), B=dict(titulo="con plantilla", valor="20 min", nota="una vez", t=1., col=VE), clips=(None, None)):
    """dos lados con el corte en diagonal: arriba/abajo en 9:16, izquierda/derecha en 16:9. Cada lado: titulo, valor, nota, t, col. clips=(ruta, ruta): video detrás"""
    o = Lugar("ancho"); cap = {}; _s("whoosh", .2); [_s("hit", D["t"] + .35) for D in (A, B)]
    pol = [[(0, 0), (W, 0), (W, H / 2 - 80), (0, H / 2 + 80)], [(0, H), (W, H), (W, H / 2 - 80), (0, H / 2 + 80)]] if VER else [[(0, 0), (W / 2 + 90, 0), (W / 2 - 90, H), (0, H)], [(W, 0), (W / 2 + 90, 0), (W / 2 - 90, H), (W, H)]]; M = []
    for q in pol: m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(q, np.int32)], 255); M.append(m)
    cen = [(W / 2, 520), (W / 2, 1300)] if VER else [(500, 540), (1420, 540)]; an = 860 if VER else 720
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); lz = [np.exp(-(((xx - c[0]) / (W * (.55 if VER else .30))) ** 2 + ((yy - c[1]) / (H * (.20 if VER else .5))) ** 2))[..., None] for c in cen]
    def fig(z, i, t):
        e = expo((fr(t, 0) + 1) / 9)
        for q, D in enumerate((A, B)):
            c = D.get("col", NA if q == 0 else VE); on = S(t, D["t"], .4); cx, cy = cen[q]
            if clips[q]:
                if q not in cap: cap[q] = cv2.VideoCapture(clips[q])
                ok, f = cap[q].read()
                if ok: k = max(W / f.shape[1], H / f.shape[0]); f = cv2.resize(f, None, fx=k, fy=k)[:, :, ::-1]; a, b = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2; f = (f[a:a + H, b:b + W] * .38).astype(np.uint8); z.b[M[q] > 0] = f[M[q] > 0]
            else: ad = (lz[q] * np.array(c, np.float32) * (.06 + .13 * on)).astype(np.uint8); z.b[M[q] > 0] = cv2.add(z.b, ad)[M[q] > 0]
            if t < D["t"]: continue
            z.pal(D["t"], t, D["titulo"], cx, cy - 178, "sb", min(94, cabe(D["titulo"], "sb", an))); k = fr(t, D["t"] + .35)
            if k >= 0: s0 = min(cabe(D["valor"], "anton", an), 330); z.txt(D["valor"], cx, cy + s0 * .43 + 10, "anton", s0 * (1 + .08 * max(0, 1 - k / 5)), c, 1, "m", .6, pix=(40, 20)[k] if k < 2 else 0); D.get("nota") and z.pal(D["t"] + .6, t, D["nota"], cx, cy + s0 * .43 + 104, "sb", min(62, cabe(D["nota"], "sb", an)), HU)
        a, b = ((0, H / 2 + 80), (W, H / 2 - 80)) if VER else ((W / 2 - 90, H), (W / 2 + 90, 0)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); z.linea([(m[0] + (a[0] - m[0]) * e, m[1] + (a[1] - m[1]) * e), (m[0] + (b[0] - m[0]) * e, m[1] + (b[1] - m[1]) * e)], HU, 7, .9)
    return _neon("versus", dur, fig, o, None, None, [A, B, clips], golpe(A["t"] + .35, B["t"] + .35))
def ruteo(dur, dice=None, pie=None, tareas=(("pagar luz", .3, 0), ("ideas", .6, 1), ("contrato", .9, 0), ("junta", 1.2, 1)), carriles=("hoy", "después"), cols=(NA, CI, VE), lado="der"):
    """cada tarea cae y se va al carril que le toca. tareas: [(texto, t, carril)]; de 2 a 3 carriles"""
    o = Lugar("lado", lado); n = len(carriles); ys, yf, y1 = o.cy - 250, o.cy - 60, o.cy + 440; aw = 900 / n - 24; X = [o.cx + (q - (n - 1) / 2) * 900 / n for q in range(n)]; [(_s("swish", b, -2), _s("pieza", b + .62)) for _, b, _ in tareas]; paso = min(120, (y1 - yf - 120) / max(1, max(sum(q[2] == g for q in tareas) for g in range(n))))
    cam = lambda q, u: (o.cx + (X[q] - o.cx) * sv(u), ys + (yf - ys) * u)
    def fig(z, i, t):
        e = ease(t / .45); z.linea([(o.cx, ys - 190), (o.cx, ys - 190 + 190 * e)], HU, 7, .8); cnt = [0] * n
        for q in range(n): z.linea([cam(q, u) for u in np.linspace(0, max(.03, e), 24)], cols[q], 8, 1); z.rr(X[q] - aw / 2, yf, aw, y1 - yf, 36, cols[q], 6, 1, p=e); z.txt(carriles[q], X[q], yf + 82, "sb", min(74, cabe(carriles[q], "sb", aw * .82)), cols[q], e, "m", .7)
        punto(z, o.cx, ys, 13, HU)
        for tx, t0, q in tareas:
            u = (t - t0) / .7
            if u < 0: continue
            a, b = cl(u / .4), cl((u - .4) / .6); fy = yf + 158 + cnt[q] * paso; cnt[q] += 1; xx, yy = (o.cx, ys - 230 + 230 * a * a) if b <= 0 else (cam(q, min(1, b * 1.5))[0], ys + (fy - ys) * b * b * (3 - 2 * b)); s0 = min(58, cabe(tx, "sb", aw - 84)); w = ancho(tx, "sb", s0) + 56; c = HU if b < 1 else cols[q]; z.caja(xx - w / 2 + 6, yy - 44, w - 12, 88, (16, 17, 23), .97); z.rr(xx - w / 2, yy - 47, w, 94, 44, c, 4, .7); z.txt(tx, xx, yy + s0 * .34, "sb", s0, HU, 1, "m", .3)
    return _neon("ruteo", dur, fig, o, dice, pie, [tareas, carriles, cols])
def puerta(dur, dice=None, pie=None, golpes=(.4, .9), t_abre=1.6, quien="tú", etiqueta="no", lado="der"):
    """los que tocan rebotan; en t_abre la puerta se abre con luz para uno. t_abre=None: nunca abre"""
    o = Lugar("lado", lado); cx, w, h = o.cx, 420, 800; x0, y0 = cx - w / 2, o.cy - 430; ys = y0 + h; fon = 440 if not VER else W; [(_s("negado", g), _s("hit", g, -4)) for g in golpes]; t_abre is None or (_s("candado", t_abre - .1), _s("whoosh", t_abre + .1), _s("brillo", t_abre + .2))
    def fig(z, i, t):
        ka = fr(t, t_abre) if t_abre is not None else -1; e = expo(ka / 12) if ka >= 0 else 0; ap = ease(t / .4); col = NA if ka >= 0 else RO if any(0 <= fr(t, g) < 5 for g in golpes) else CI
        if e > 0: m = np.zeros((H // 4, W // 4), np.uint8); cv2.fillPoly(m, [np.array([(x0, ys), (x0 + w, ys), (x0 + w + 300 * e, H + 40), (x0 - 300 * e, H + 40)], np.int32) // 4], 255); g_ = np.linspace(1, .15, H // 4 - int(ys) // 4 + 1); yq = int(ys) // 4; m[yq:] = (m[yq:] * g_[:m.shape[0] - yq, None]).astype(np.uint8); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (W, H)); z.pon(m, 0, 0, NA, .5 * e, .35); z.caja(x0, y0, w, h, grad(w + 2, h + 2, [(255, 236, 200), (255, 190, 110)], True), .96 * e, .8)
        for a, b in ((cx - fon / 2 - 20, x0), (x0 + w, cx + fon / 2 + 20)): z.linea([(a, ys), (b, ys)], (74, 78, 96), 4, .3, False)
        z.linea([(x0, ys), (x0, y0), (x0 + w, y0), (x0 + w, ys)][:max(2, int(4 * ap + .01))], col, 12, 1); hx = x0 + w * (1 - .84 * e); inc = 90 * e; P_ = np.array([(x0, y0), (hx, y0 - inc * .4), (hx, ys + inc), (x0, ys)], np.int32); cv2.fillPoly(z.b, [P_], (17, 19, 26), cv2.LINE_AA); cv2.fillPoly(z.e, [P_], (0, 0, 0)); z.linea(list(map(tuple, P_)) + [tuple(P_[0])], col, 7, 1); punto(z, hx - 46 * (1 - .8 * e), o.cy + 20, 14, HU, col)
        for j, g in enumerate(golpes):
            k = fr(t, g)
            if -7 <= k < 16: ld = -1 if j % 2 else 1; u = (k + 7) / 7 if k < 0 else 1 - k / 16; X_ = cx + ld * (120 + 300 * (1 - u)); Y_ = o.cy - 140 + (j % 3) * 150 + (0 if k < 0 else k * k * 2.); c = HU if k < 0 else RO; al = 1 if k < 9 else 1 - (k - 9) / 7; punto(z, X_, Y_, 34, tuple(v * al for v in c), halo=12)
            if 0 <= k < 11: z.txt(etiqueta, cx, o.cy + 40 + 5 * math.sin(k * 2), "cond", min(190, cabe(etiqueta, "cond", 360)), RO, 1, "m", .9, rot=-7)
        if ka >= 4: u = expo((ka - 4) / 15); r = 54 + 44 * u; X_, Y_ = cx + 30, o.cy + 40 + 190 * u; z.caja(X_ - r + 6, Y_ - r + 6, 2 * r - 12, 2 * r - 12, (16, 15, 14), 1); z.rr(X_ - r, Y_ - r, 2 * r, 2 * r, r * .5, NA, 9, 1); z.txt(quien, X_, Y_ + r * .3, "sb", min(r * .95, cabe(quien, "sb", r * 1.5)), HU, 1, "m", .6)
    return _neon("puerta", dur, fig, o, dice, pie, [golpes, t_abre, quien, etiqueta], golpe(*golpes))

# ══ flujo ══
def embudo(dur, dice=None, pie=None, ent=70, sal=7, rot=("entra", "sale"), lado="der"):
    """cuello de botella: entran `ent` por segundo, salen `sal`, y la fila (en rojo) crece"""
    o = Lugar("lado", lado); N = int(ent * (dur + 1.4)) + 40; rng = np.random.default_rng(2); X = rng.uniform(-1, 1, N) * 360; ta = rng.uniform(13, 22, N) * .72; y1, yk, yb = o.cy - 400, o.cy + 170, o.cy + 300; an = lambda y: 46 + 374 * cl((yk - y) / (yk - y1)) ** 1.15; fil = []; y = yk - 20; _s("teclitas", .05, 1, dur - .1); _s("energia", .3, 1, dur - .4)
    while len(fil) < N and y > y1 - 700: a = an(y) - 18; m = max(1, int(2 * a / 34)); fil += [((k + .5) / m * 2 * a - a, y) for k in range(m)]; y -= 34
    def fig(z, i, t):
        ts = t + 1.3; sr = int(sal * ts); e = ease((t + .15) / .5)
        for g in (-1, 1): L = [(o.cx + g * an(v), v) for v in np.linspace(y1, yk, 24)] + [(o.cx + g * 46, yb)]; z.linea(L[:max(2, int(len(L) * e))], CI, 7, 1)
        for j in range(N):
            s = j / ent
            if ts < s: break
            if j < sr:
                u = (ts - (j + 1) / sal) / .9
                if not 0 <= u < 1: continue
                yy = yk + u * (o.cy + 460 - yk); xx = o.cx + 10 * math.sin(j); col = VE
            else:
                px, py = fil[min(j - sr, len(fil) - 1)]; u = cl((ts - s) / .5); xx = o.cx + X[j] * (1 - u) + px * u; yy = max(y1 - 330, o.cy - 760) * (1 - u * u) + py * u * u; col = RO if u >= 1 else HU
                if u >= 1: xx += 2.5 * math.sin(t * 23 + j); yy += 2 * math.cos(t * 19 + j)
                if yy < y1 - (60 if VER else 100) and u >= 1: continue
            if VER and yy < o.cy - 470: continue
            r = ta[j]; a, b = ent_(xx - r, yy - r), ent_(xx + r, yy + r); cv2.rectangle(z.b, a, b, col, -1); cv2.rectangle(z.e, a, b, tuple(int(v * .5) for v in col), -1)
        if rot: z.txt(rot[0], o.cx + 445, o.cy + 20, "sb", 66, RO, cl(t * 3), "r", .8); z.txt(rot[1], o.cx + 90, o.cy + 410, "sb", 66, VE, cl(t * 3 - .6), "l", .8)
    return _neon("embudo", dur, fig, o, dice, pie, [ent, sal, rot], sombra=VER)
def enjambre(dur, dice=None, pie=None, n=40, t_split=.4, centro="tú", etiquetas=(), junta=None, col=MO, lider=NA):
    """un nodo se parte en muchos y les manda trabajo. etiquetas: [(texto, t)] con n ≤ 6. junta=(t, texto): todos regresan y nace uno nuevo"""
    o = Lugar("ancho"); rng = np.random.default_rng(4); ang = np.arange(n) * 2.39996; rad = np.sqrt((np.arange(n) + .8) / n); rx, ry = (490, 460) if VER else (800, 340); Q = np.stack([np.cos(ang) * rad * rx, np.sin(ang) * rad * ry], -1); fz = rng.uniform(0, 6.28, n); gde = bool(etiquetas) and n <= 6; _s("subdrop", t_split); _s("riser", t_split, -3, .5); _s("whoosh", t_split + .1)
    if gde: Q = np.array([[0, -380], [-250, 250], [250, 250], [0, 400], [-290, -140], [290, -140]] if VER else [[-620, -110], [620, -110], [-430, 230], [430, 230], [0, -270], [0, 290]], np.float32)[:n]; [_s("ui", b) for _, b in etiquetas]
    if junta: _s("riser", junta[0] + .4, 0, .6); _s("hit", junta[0] + .4)
    def fig(z, i, t):
        k = fr(t, t_split); c = np.array([o.cx, o.cy]); jn = expo((fr(t, junta[0]) + 1) / 12) if junta and t >= junta[0] else 0; q = Q + np.stack([np.sin(t * 1.7 + fz), np.cos(t * 1.4 + fz)], -1) * 10
        for a in range(n):
            e = expo((k - a * (10 / n) + 1) / 9) * (1 - jn); p = c + q[a] * e
            if k < a * (10 / n): continue
            z.linea([c, p], tuple(int(v * .55) for v in col), 2 if n > 20 else 4, .55, False); u = (t * 1.1 + fz[a]) % 1; s_ = c + (p - c) * u; punto(z, *s_, 4 if n > 20 else 6, HU, lider, 5)
            if gde and a < len(etiquetas):
                tx, t0 = etiquetas[a]
                if t >= t0: s0 = 76; w = ancho(tx, "sb", s0) + 76; X_ = cl(p[0], w / 2 + 40, W - w / 2 - 40); z.caja(X_ - w / 2 + 6, p[1] - 62, w - 12, 124, (12, 12, 18), .96); z.rr(X_ - w / 2, p[1] - 66, w, 132, 62, col, 6, 1); z.pal(t0, t, tx, X_, p[1] + 26, "sb", s0)
                else: punto(z, *p, 18, col)
            else: r = 9 if n > 60 else 14 if n > 20 else 24; punto(z, *p, r, col, tuple(v * .8 for v in col), 6); cv2.circle(z.b, ent_(*p), max(2, r // 2), HU, -1, cv2.LINE_AA)
        R_ = 104 * (1 + .05 * math.sin(t * 8)) * (1 + .5 * (max(0, 1 - k / 6) if k >= 0 else 0)) * (1 + .7 * jn); cc = RS if jn > .5 else lider; cv2.circle(z.e, ent_(*c), int(R_ + 16), cc, -1); cv2.circle(z.b, ent_(*c), int(R_), (12, 12, 16), -1, cv2.LINE_AA); cv2.circle(z.b, ent_(*c), int(R_), cc, 9, cv2.LINE_AA); tx = junta[1] if jn > .5 else centro
        if tx: s0 = min(cabe(tx, "sb", R_ * 1.5), 92); z.txt(tx, c[0], c[1] + s0 * .32, "sb", s0, HU, 1, "m", .4)
    return _neon("enjambre", dur, fig, o, dice, pie, [n, t_split, centro, etiquetas, junta, col, lider], golpe(t_split, junta[0] + .4 if junta else None), 1.15)
def ventanas(dur, dice=None, pie=None, nombres=("ventas", "correo", "pagos", "citas"), t_cae=.9, error="404"):
    """todo abierto a la vez; en t_cae las ventanas se van poniendo en error, una tras otra"""
    o = Lugar("ancho"); rng = np.random.default_rng(8); n = 15; B = [(-.42 + .42 * (j % 3), -.42 + .21 * (j // 3)) if VER else (-.42 + .21 * (j % 5), -.36 + .36 * (j // 5)) for j in range(n)]; Q = sorted([(x + rng.uniform(-.07, .07), y + rng.uniform(-.06, .06), rng.uniform(.6, 1.3), nombres[j % len(nombres)], j) for j, (x, y) in enumerate(B)], key=lambda q: q[2]); mem = {}; [_s("ui", .05 * j, -4) for j in range(6)]; _s("intruso", t_cae); [_s("glitch", t_cae + .2 * j, -2) for j in range(3)]
    def ven(tx, r):
        if (tx, r) not in mem:
            a = Image.new("RGBA", (460, 330)); d = ImageDraw.Draw(a); d.rounded_rectangle((0, 0, 459, 329), 26, fill=(150, 8, 16, 255) if r else (22, 24, 32, 255), outline=(255, 90, 90, 255) if r else (96, 102, 122, 255), width=3); d.line((0, 70, 459, 70), fill=(255, 90, 90, 255) if r else (70, 75, 92, 255), width=3); [d.ellipse((24 + q * 34, 24, 44 + q * 34, 44), fill=(255, 255, 255, 220) if r else c) for q, c in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63)))]
            if r: d.text((230, 200), error, font=font("wide", int(min(118, cabe(error, "wide", 380)))), fill=(255, 238, 238, 255), anchor="mm")
            else: d.text((36, 140), tx, font=font("sb", int(min(60, cabe(tx, "sb", 380)))), fill=(240, 239, 234, 255), anchor="lm"); [d.rounded_rectangle((36, 200 + g * 38, 36 + (370, 280, 330)[g], 214 + g * 38), 7, fill=(74, 80, 98, 255)) for g in range(3)]
            mem[(tx, r)] = np.array(a)
        return mem[(tx, r)]
    def fig(z, i, t):
        for x, y, p, tx, j in Q:
            pop = min(1, (fr(t, .03 * j) + 1) / 3)
            if pop <= 0: continue
            r = fr(t, t_cae + .055 * ((j * 7) % n)) >= 0; s = p * (.80 + .16 * t / dur) * (.8 + .2 * pop); b = cv2.resize(ven(tx, r), None, fx=s, fy=s, interpolation=cv2.INTER_AREA); cx = W / 2 + x * W * (1 + .3 * p * t / dur); cy = H / 2 + y * H * (1 + .3 * p * t / dur); h, w = b.shape[:2]; al = b[..., 3]; rgb = b[..., :3]; bl = 4 if p < .72 else 0
            if bl: rgb = cv2.GaussianBlur(rgb, (0, 0), bl); al = cv2.GaussianBlur(al, (0, 0), bl)
            z.pon(al, cx - w / 2, cy - h / 2, rgb, pop * min(1, .4 + .5 * p), .7 if r else .22)
    return _neon("ventanas", dur, fig, o, dice, pie, [nombres, t_cae, error], lambda im, i, t: _falla(im, i, .6) if 0 <= fr(t, t_cae) < 4 else im, sombra=True)

# ══ cambio y rumbo ══
def grafica(dur, dice=None, pie=None, antes=(0, 16, 6, 34, 22, 52, 43, 74, 66, 88), despues=(60, 66, 30, 34, 8, 10), t_cambia=1.2, cols=(VE, RO), et=None):
    """una línea que venía en una dirección y en t_cambia cambia de golpe. antes/despues: valores de 0 a 100. et=(rótulo antes, rótulo después)"""
    o = Lugar("ancho"); mar = 90 if VER else 170; x0, x1 = mar, W - mar; yb, al = o.cy + o.h * (.46 if VER else .42), o.h * (.90 if VER else .80); n1, n2 = len(antes), len(despues); X = lambda k: x0 + (x1 - x0) * k / (n1 + n2 - 1); Y = lambda v: yb - al * v / 100; A = [(X(k), Y(v)) for k, v in enumerate(antes)]; D = [A[-1]] + [(X(n1 + k), Y(v)) for k, v in enumerate(despues)]; d2 = max(.35, min(1.1, dur - t_cambia - .4)); _s("trazo", .05, 6, t_cambia); _s("subdrop" if cols[1] == RO else "brillo", t_cambia); _s("whoosh", t_cambia + .1)
    def corta(L, p):
        q = np.array(L, float); s = np.hypot(*np.diff(q, axis=0).T); ac = np.concatenate([[0], np.cumsum(s)]); d = ac[-1] * cl(p); k = max(1, min(int(np.searchsorted(ac, d)), len(q) - 1)); return [tuple(v) for v in q[:k]] + [tuple(q[k - 1] + (q[k] - q[k - 1]) * (d - ac[k - 1]) / max(1e-6, s[k - 1]))]
    def area(z, L, c):
        m = np.zeros((H // 2, W // 2), np.uint8); cv2.fillPoly(m, [np.array(L + [(L[-1][0], yb), (L[0][0], yb)], np.float32).astype(np.int32) // 2], 255); m = cv2.resize(m, (W, H)); g = np.clip((yb - np.arange(H)) / al, 0, 1)[:, None] ** 1.1 * .42; z.b[:] = np.clip(z.b + (m[..., None] / 255. * g[..., None] * np.array(c, np.float32)), 0, 255).astype(np.uint8)
    def fig(z, i, t):
        for g in range(5): cv2.line(z.b, ent_(x0 - 40, yb - al * g / 4), ent_(x1 + 40, yb - al * g / 4), (30, 33, 40), 2)
        L = corta(A, (t + .15) / (t_cambia + .15)); area(z, L, cols[0]); fin, c = L[-1], cols[0]
        if t >= t_cambia: M_ = corta(D, ease((t - t_cambia) / d2)); area(z, M_, cols[1]); z.linea(L, cols[0], 10, .6); z.linea(M_, cols[1], 12, 1); fin, c = M_[-1], cols[1]; k = fr(t, t_cambia); q = A[-1]; r = 26 + 9 * k; k < 14 and cv2.circle(z.b, ent_(*q), int(r), tuple(int(v * (1 - k / 14)) for v in HU), 4, cv2.LINE_AA)
        else: z.linea(L, cols[0], 12, 1)
        punto(z, *fin, 15 + 3 * math.sin(t * 9), HU, c, 14)
        if et:
            z.pal(.12, t, et[0], x0, Y(90 if np.mean(antes[:n1 // 2]) < 50 else 6), "sb", 78, cols[0], "l", .9); z.pal(t_cambia + .25, t, et[1], x1, Y(90 if np.mean(despues[n2 // 2:]) < 50 else 6), "sb", 78, cols[1], "r", .9)
    return _neon("grafica", dur, fig, o, dice, pie, [antes, despues, t_cambia, cols, et], golpe(t_cambia, amp=10))
def deriva(dur, dice=None, pie=None, t_d=.6, meta="meta", real="hoy", lado="der"):
    """la meta está derecho; el camino real se va abriendo sin que nadie lo note"""
    o = Lugar("lado", lado); xg, y0, y1 = o.cx + 150, o.cy + 420, o.cy - 340; _s("trazo", .05, 5, dur * .8); _s("mal", t_d + .5); _s("glitch", t_d + .5, -3)
    def fig(z, i, t):
        p = ease((t + .12) / (dur * .86)); td = t_d / (dur * .86) * .8; [z.linea([(xg, a), (xg, a + 24)], (78, 150, 104), 5, .5, False) for a in np.arange(y1 + 90, y0, 48)]; q = 1 + .08 * math.sin(t * 6)
        for r in (78, 46): cv2.circle(z.e, ent_(xg, y1), int(r * q), VE, 9); cv2.circle(z.b, ent_(xg, y1), int(r * q), VE, 7, cv2.LINE_AA)
        punto(z, xg, y1, 10, HU, VE); z.txt(meta, xg + 108, y1 + 20, "sb", min(64, cabe(meta, "sb", 185)), VE, 1, "l", .8); L = []
        for a in np.linspace(0, p, 90): d = max(0, a - td) / max(.05, 1 - td); L.append((xg - 500 * d ** 1.8, y0 - (y0 - y1) * (a - .16 * d ** 2)))
        for a in L[::5]:
            if xg - a[0] > 14: z.linea([(xg - 6, a[1]), a], (150, 26, 32), 3, .5, False)
        k = next((j for j, v in enumerate(L) if xg - v[0] > 6), len(L)); z.linea(L[:max(2, k)], HU, 10, 1); m = L[max(0, k - 1):]
        if len(m) > 1: z.linea(m, RO, 11, 1); z.pal(t_d + .5, t, real, cl(m[-1][0], o.cx - 330, o.cx + 100), m[-1][1] - 62, "sb", 64, RO)
        punto(z, *L[-1], 15, HU, RO if len(m) > 1 else HU, 14)
    return _neon("deriva", dur, fig, o, dice, pie, [t_d, meta, real], None, 1.15)
def partitura(dur, dice=None, pie=None, t_mal=None, col=AM):
    """notas en orden sobre un pentagrama que cruza el cuadro; en t_mal se desafinan"""
    o = Lugar("ancho"); rng = np.random.default_rng(9); N_ = [(j * .42 - 3, int(rng.integers(0, 9)), rng.random()) for j in range(60)]; sep = 96 if VER else 84; [_s("tono", b, -6) for b in np.arange(.1, (t_mal or dur) - .2, .42)]; t_mal is None or (_s("fallo", t_mal), _s("glitch_l", t_mal, 0, min(1.2, dur - t_mal)))
    def fig(z, i, t):
        m = S(t, t_mal, .4) if t_mal is not None else 0; Y = lambda x, l: o.cy + (l - 2) * sep + 56 * math.sin(x * .0042 + t * 1.5) + m * 46 * math.sin(x * .031 + t * 21 + l) * (.5 + .5 * math.sin(x * .011 + l * 2)); cc = tuple(int(a * (1 - m) + b * m) for a, b in zip(col, RO))
        for l in range(5): z.linea([(x, Y(x, l)) for x in range(-20, W + 40, 22)], cc, 5, .9)
        for a, b, f in N_:
            x = W * .9 - (t * 1.35 + 2.2 - a) * 330 + (W - 1080)
            if not -80 < x < W + 80: continue
            yy = Y(x, b / 2) + m * 150 * (f - .5) * math.sin(t * 17 + f * 30); s = 1.12 + .5 * max(0, 1 - abs(x - W * .62) / 90); c = HU if m < .4 else RO; cv2.ellipse(z.e, ent_(x, yy), ent_(34 * s, 25 * s), -20, 0, 360, cc, -1); cv2.ellipse(z.b, ent_(x, yy), ent_(28 * s, 20 * s), -20, 0, 360, c, -1, cv2.LINE_AA); z.linea([(x + 25 * s, yy - 6), (x + 25 * s + m * 40 * (f - .5), yy - 150 * s)], c, 6, .8)
    return _neon("partitura", dur, fig, o, dice, pie, [t_mal, col], lambda im, i, t: _falla(im, i, .45) if t_mal is not None and t > t_mal and i % 7 < 2 else im, 1.15)
def onda(dur, dice=None, pie=None, wav=None, inn=0., cols=(MO, RS, NA)):
    """el sonido de verdad del archivo `wav` desde `inn`: cada barra es el volumen en ese instante. Sin archivo, una onda de muestra"""
    o = Lugar("ancho"); nb = 46 if VER else 84; sr = 48000
    if wav: import foley; a = np.abs(foley._lee(wav)).mean(1); e = np.convolve(a, np.ones(960) / 960, "same"); e = e / max(1e-6, np.percentile(e, 99.6))
    else: r = np.random.default_rng(6); u = np.arange(int(sr * (dur + 1))) / sr; e = np.abs(np.sin(u * 9 + 2 * np.sin(u * 2.3))) * np.interp(u, np.arange(0, dur + 2, .12), r.uniform(.05, 1, len(np.arange(0, dur + 2, .12))) ** 1.4)
    G = grad(nb, 1, cols)[0]; az = np.random.default_rng(4).uniform(.55, 1, nb)
    def fig(z, i, t):
        for j in range(nb):
            d = abs(j - (nb - 1) / 2) / (nb / 2); tt = inn + t - d * .42; v = min(1, float(e[int(cl(tt * sr, 0, len(e) - 1))]) if tt > 0 else 0) * (1 - d * d * .72) * float(np.clip(az[j] + .25 * math.sin(t * 13 + j * 1.7), .3, 1)); h = 16 + (640 if VER else 560) * v; x = W * .06 + j * W * .88 / (nb - 1); c = tuple(int(q) for q in G[j]); [cv2.rectangle(b, ent_(x - 8, o.cy - h / 2), ent_(x + 8, o.cy + h / 2), c, -1) for b in (z.b, z.e)]
    return _neon("onda", dur, fig, o, dice, pie, [wav, inn, cols, os.path.getmtime(wav) if wav else 0], None, 1.25)
def terreno(dur, dice=None, pie=None, modo="malla", col=VE, vel=7., sendero=NA):
    """vuelo sobre un relieve: malla = lo imaginado; puntos = lo medido, que se pinta con un barrido. sendero=None lo quita"""
    o = Lugar("ancho"); hf = lambda x, z_: 1.5 * np.sin(x * .33 + 1) * np.cos(z_ * .21) + .8 * np.sin(x * .8 + z_ * .37) + .45 * np.sin(z_ * .9) + .012 * x * x; sx = lambda z_: 2. * np.sin(z_ * .16) + .8 * np.sin(z_ * .37 + 1); hz, foc = (H * .40, 1150) if VER else (H * .36, 900); lx = 13 if VER else 20; jit = np.random.default_rng(8).uniform(-.5, .5, (400, 90, 2)); _s("espacio_f", 0, 4, dur); _s("whoosh_l", .5)
    def proy(x, y, z_, cz, cx, ch): d = np.maximum(z_ - cz, .35); return W / 2 + (x - cx) * foc / d, hz - (y - ch) * foc / d, d
    def fig(z, i, t):
        cz = t * vel; zc = cz + 5.2; cx = sx(zc) * .75; ch = hf(cx, cz + 3) + 3.4
        if modo == "malla":
            Q = np.arange(math.floor(cz) + 1, math.floor(cz) + 34, 1.); gx, gz = np.meshgrid(np.arange(-lx, lx + .1, 1.), Q); px, py, d = proy(gx, hf(gx, gz), gz, cz, cx, ch)
            for a in range(len(Q) - 1, -1, -1): f = cl(1 - (Q[a] - cz) / 34) ** 1.3; c = tuple(int(v * (.1 + .85 * f)) for v in col); L = [np.round(np.clip(np.stack([px[a], py[a]], -1), -5000, 7000) * 8).astype(np.int32)]; cv2.polylines(z.b, L, False, c, 2 if f < .6 else 3, cv2.LINE_AA, 3); cv2.polylines(z.e, L, False, tuple(int(v * .55) for v in c), 3, cv2.LINE_AA, 3)
            for b in range(gx.shape[1]): cv2.polylines(z.b, [np.round(np.clip(np.stack([px[:, b], py[:, b]], -1), -5000, 7000) * 8).astype(np.int32)], False, tuple(int(v * .42) for v in col), 2, cv2.LINE_AA, 3)
        else:
            Q = np.arange(math.floor(cz) + 1, math.floor(cz) + 30, .26); gx, gz = np.meshgrid(np.linspace(-9 if VER else -16, 9 if VER else 16, 90), Q); k = (gz * 3.85).astype(int) % 400; gx = gx + jit[k, np.arange(90)[None], 0] * .34; gz = gz + jit[k, np.arange(90)[None], 1] * .3; gy = hf(gx, gz); px, py, d = proy(gx, gy, gz, cz, cx, ch); ok = (px > 0) & (px < W) & (py > 0) & (py < H) & (gz - cz < 4 + 30 * cl(t / .9)); hh = np.clip((gy + 2) / 5, 0, 1); cs = np.stack([np.interp(hh, [0, .5, 1], [c[j] for c in ((30, 80, 255), (45, 235, 220), (255, 170, 60))]) for j in range(3)], -1) * np.clip(1.15 - (gz - cz) / 32, .12, 1)[..., None]
            for x, y, c, dd in zip(px[ok].astype(int), py[ok].astype(int), cs[ok].astype(int), d[ok]): r = max(2, int(22 / dd)); cv2.circle(z.b, (x, y), r, tuple(int(v) for v in c), -1, cv2.LINE_AA); cv2.circle(z.e, (x, y), r + 1, tuple(int(v * .6) for v in c), -1)
        if sendero:
            zt = np.arange(cz + 1.2, cz + 28, .4); vis = proy(sx(zt), hf(sx(zt), zt) + .06, zt, cz, cx, ch)[1]; f = next((j for j in range(2, len(vis)) if vis[j] > vis[:j].min() + 6), len(vis))
            for g in (-.5, .5): px, py, _ = proy(sx(zt) + g, hf(sx(zt), zt) + .06, zt, cz, cx, ch); z.linea(np.stack([px, py], -1)[:max(2, f)], sendero, 7, 1)
            zb = cz + 5.6 + .5 * math.sin(t * 2); px, py, d = proy(sx(zb), hf(sx(zb), zb) + .3, zb, cz, cx, ch); punto(z, px, py, 20, HU, sendero, 18)
    return _neon("terreno", dur, fig, o, dice, pie, [modo, col, vel, sendero], sombra=True)

# ══ encontrar y revelar ══
def apilar(dur, dice=None, pie=None, t_sum=.7, t_ap=1.6, et=None):
    """una señal que no se ve en ninguna toma aparece al sumarlas todas: puro ruido → camino → punto"""
    o = Lugar("ancho"); w, h = W // 4, H // 4; rng = np.random.default_rng(3); st = np.zeros((h, w), np.float32); NF = 60; st[rng.integers(0, h, 230), rng.integers(0, w, 230)] = rng.uniform(.3, 1., 230); st = cv2.GaussianBlur(st, (0, 0), .8) * 4.2 + .05; p0, cen = (np.array([80., 320.]), np.array([186., 205.])) if VER else (np.array([110., 205.]), np.array([318., 128.])); vel = (cen - p0) / (NF - 1); rn = [rng.normal(0, .12, (h, w)).astype(np.float32) for _ in range(12)]; F_, A, ac = [], [], np.zeros((h, w), np.float32); _s("glitch_l", 0, -2, t_sum); _s("riser", t_ap, 2, t_ap - t_sum); _s("hit", t_ap); _s("brillo", t_ap)
    for k in range(NF): g = np.zeros((h, w), np.float32); cv2.circle(g, ent_(*((p0 + vel * k) * 8)), 12, 1., -1, cv2.LINE_AA, 3); F_.append(st + np.roll(rn[k % 12], (k * 17, k * 29), (0, 1)) + cv2.GaussianBlur(g, (0, 0), 1.2) * .16)
    for k in range(NF): d = vel * (NF - 1 - k); ac += cv2.warpAffine(F_[k], np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (w, h), borderMode=cv2.BORDER_REFLECT); A.append(ac / (k + 1))
    TN = np.array([[4, 7, 16], [70, 110, 190], [235, 244, 255]], np.float32)
    def fig(z, i, t):
        p = cl((t - t_sum) / max(.1, t_ap - t_sum)); m = int(p * (NF - 1)); im = F_[(i // 2) % NF] if t < t_sum else .07 + (A[m] - np.median(A[m])) * (1 + 5.5 * m / NF); g = cv2.resize(np.clip(im, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR); z.b[:] = np.stack([np.interp(g, [0, .5, 1], TN[:, j]) for j in range(3)], -1).astype(np.uint8)
        if t < t_sum:
            r = np.random.default_rng(i // 2)
            for _ in range(int(40 * cl(t / t_sum))): a = r.uniform(-2.9, -.4); x, y = r.uniform(80, W - 80), r.uniform(H * .3, H * .85); L = r.uniform(260, 720); z.linea([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], (90, 150, 255), 2, .5, False)
            return
        a, b = p0 * 4, cen * 4; z.linea([a, a + (b - a) * max(.02, p)], NA, 5, 1); k = fr(t, t_ap)
        if k >= 0:
            punto(z, *b, 16, HU, HU, 16); e = 1 - expo((k + 1) / 9); l = 74 + 220 * e; [z.linea([(b[0] + g * l, b[1] + q * (l - 36)), (b[0] + g * l, b[1] + q * l), (b[0] + g * (l - 36), b[1] + q * l)], NA, 7, 1) for g in (-1, 1) for q in (-1, 1)]; et and z.pal(t_ap + .15, t, et, b[0], b[1] - 110, "mono", 52, NA)
    return _neon("apilar", dur, fig, o, dice, pie, [t_sum, t_ap, et], golpe(t_ap), 1.15, True, False)
def documento(d):
    """hoja de 620×820: ruta de una imagen, o dict(titulo, renglones=[(concepto, valor)], total=(texto, valor), sello)"""
    if isinstance(d, str): a = cv2.imread(d)[:, :, ::-1]; k = max(620 / a.shape[1], 820 / a.shape[0]); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); y, x = (a.shape[0] - 820) // 2, (a.shape[1] - 620) // 2; return np.ascontiguousarray(a[y:y + 820, x:x + 620])
    im = Image.new("RGB", (620, 820), (238, 235, 226)); q = ImageDraw.Draw(im); K = (28, 28, 32); q.text((46, 40), d.get("titulo", "RECIBO").upper(), font=font("cond", min(108, cabe(d.get("titulo", "RECIBO").upper(), "cond", 528))), fill=K); q.rectangle((46, 176, 574, 181), fill=K); R = d.get("renglones", (("renta", "8,200"), ("luz", "640"), ("agua", "310")))
    for j, (a, b) in enumerate(R): y = 206 + j * 88; q.text((46, y), a, font=font("sb", 46), fill=K); q.text((574, y), b, font=font("mono", 46), fill=K, anchor="ra"); q.rectangle((46, y + 70, 574, y + 72), fill=(176, 173, 166))
    y = 226 + len(R) * 88; a, b = d.get("total", ("total", "9,150")); q.rectangle((46, y, 574, y + 128), fill=(232, 104, 18)); q.text((72, y + 64), a, font=font("sb", 54), fill=(255, 250, 240), anchor="lm"); q.text((550, y + 64), b, font=font("wide", 62), fill=(255, 250, 240), anchor="rm"); [q.rectangle((46, g, 520 - (g * 7) % 190, g + 13), fill=(186, 183, 175)) for g in range(int(y + 170), 780, 36)]; return np.array(im)
def triturar(dur, dice=None, pie=None, doc=None, fases=(("corta", .3, .9), ("arma", 1.4, .8)), n=(16, 22), lado="der"):
    """una hoja (o foto) se hace pedazos y se vuelve a armar. fases: [(corta | arma | regada, inicio, duración)]"""
    o = Lugar("lado", lado); D = documento(doc or {}); nx, ny = n; pw, ph = 620 / nx, 820 / ny; rng = np.random.default_rng(12); N = nx * ny; R_ = np.stack([rng.uniform(-.5, .5, N) * W, rng.uniform(-.5, .5, N) * H, rng.uniform(-3.4, 3.4, N), rng.uniform(0, 1, N)], -1); orden = np.argsort(R_[:, 3]); [_s("rasga" if q[0] == "corta" else "hoja", q[1]) for q in fases]; [_s("pieza", q[1] + q[2]) for q in fases if q[0] == "arma"]
    def fig(z, i, t):
        act = [q for q in fases if t >= q[1]]; modo, t0, dd = act[-1] if act else ("quieta", 0, 1); u = (t - t0) / dd
        for g in orden:
            gx, gy = g % nx, g // nx; ox, oy = (gx + .5) * pw - 310, (gy + .5) * ph - 410; rx, ry, ra, rz = R_[g]; rx, ry = rx - (o.cx - W / 2) * .6 + 26 * math.sin(t * .9 + rz * 9), ry + 30 * math.cos(t * .8 + rz * 7); ra += t * .5 * (rz - .5); e = 0 if modo == "quieta" else ease(cl(u * 1.8 - (gy / ny) * .7 - .08 * rz)) if modo == "corta" else 1 - expo(cl(u * 1.7 - rz * .7)) if modo == "arma" else 1; fx, fy, fa = ox + (rx - ox) * e, oy + (ry - oy) * e, ra * e; pz = D[int(gy * ph):int(gy * ph + ph) + 1, int(gx * pw):int(gx * pw + pw) + 1]; h, w = pz.shape[:2]; X_, Y_ = o.cx + fx, o.cy + fy
            if e < 1e-3: x0, y0 = ent_(X_ - w / 2, Y_ - h / 2); z.b[y0:y0 + h, x0:x0 + w] = pz; z.nx[y0:y0 + h, x0:x0 + w] = 255; continue
            ca, sa = math.cos(fa), math.sin(fa); m = int(math.hypot(w, h) / 2) + 3; x0, y0 = int(X_) - m, int(Y_) - m; xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + 2 * m), min(H, y0 + 2 * m)
            if xb <= xa or yb <= ya: continue
            M = np.float32([[ca, -sa, m - ca * w / 2 + sa * h / 2 - (xa - x0)], [sa, ca, m - sa * w / 2 - ca * h / 2 - (ya - y0)]]); tm = (xb - xa, yb - ya); q = cv2.warpAffine(pz, M, tm, borderMode=cv2.BORDER_REPLICATE); a = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, tm) > 110; z.b[ya:yb, xa:xb][a] = (q[a] * (.70 + .30 * abs(math.cos(fa)))).astype(np.uint8); z.nx[ya:yb, xa:xb][a] = 255
        z.nx[:] = z.nx // 2
        if modo in ("corta", "arma") and 0 <= u < 1: yl = o.cy - 430 + 860 * u; z.linea([(o.cx - 400, yl), (o.cx + 400, yl)], RO if modo == "corta" else CI, 7, 1)
    return _neon("triturar", dur, fig, o, dice, pie, [doc, fases, n], golpe(*[q[1] for q in fases if q[0] == "corta"], amp=10), sombra=True)
def deducir(dur, dice=None, pie=None, etiqueta="dato oculto", cifra="482,300", t_ded=1.1, d=.6, final=None):
    """un dato tapado que se destapa con un barrido. final=(texto, t)"""
    o = Lugar("ancho"); s0 = min(cabe(cifra, "wide", W * (.80 if VER else .62)), 300); w = ancho(cifra, "wide", s0); x = W / 2 - w / 2; y = o.cy + s0 * .36; _s("tecla", .15); _s("riser", t_ded, 0, .7); _s("whoosh", t_ded + .15); _s("tono", t_ded + d)
    def fig(z, i, t):
        q = fr(t, .08); e = expo((q + 1) / 7) if q >= 0 else 0; p = S(t, t_ded, d); z.txt(etiqueta, W / 2, y - s0 * 1.28, "mono", 56, GR, e, "m", .4, tr=.06); x0, an = x - 34, (w + 68) * e; h = s0 * 1.18; yc = y - s0 * .95
        if p > 0: m, _, bl, pad = mask(cifra, "wide", s0); c = max(1, int(pad + 34 + (w + 34) * p - 14)); z.pon(m[:, :c], x - pad, y - bl, HU, 1, .8)
        if p < 1:
            xb = x0 + (w + 68) * p; a = max(0, x0 + an - xb)
            if a > 4: z.caja(xb, yc, a, h, grad(int(a) + 3, int(h) + 3, [RS, NA] if p > 0 else [(30, 32, 40), (44, 47, 58)]), 1, 1 if p > 0 else .05); p <= 0 and z.rr(x0, yc, an, h, 16, HU, 4, .5)
            if p <= 0 and e > .9: [z.caja(W / 2 + (g - 2.5) * w / 7 - 13, y - s0 * .36 - 13, 26, 26, (120, 124, 138) if (i // 4 + g) % 6 else HU, 1, .3) for g in range(6)]
        else: k = fr(t, t_ded + d); f = max(0, 1 - k / 10); z.linea([(W / 2 - (w / 2 + 34) * ease(k / 8), y + s0 * .34), (W / 2 + (w / 2 + 34) * ease(k / 8), y + s0 * .34)], NA, 8, 1)
        if final and t >= final[1]: z.pal(final[1], t, final[0], W / 2, y + s0 * .34 + 116, "sb", min(80, cabe(final[0], "sb", W * .8)), NA)
    return _neon("deducir", dur, fig, o, dice, pie, [etiqueta, cifra, t_ded, d, final], golpe(t_ded + d, amp=8), 1.2)

# ══ trazo fino ══
def linea_tiempo(dur, dice=None, pie=None, a=2010, b=2026, hitos=((2010, "se publica", .3), (2026, "alguien pregunta", 1.5)), cuenta="años"):
    """regla de a hasta b con hitos: el punto naranja recorre y cuenta lo que pasó en medio"""
    o = Lugar("ancho"); mar = 120 if VER else 200; x0, x1, y = mar, W - mar, o.cy; X = lambda u: mz(x0, x1, (u - a) / (b - a)); paso = max(1, (b - a) // (16 if VER else 32)); T0, T1 = hitos[0][2], hitos[-1][2]; _s("trazo", 0, 4, .7); [_s("interruptor", q[2]) for q in hitos]; _s("contador", T0 + .15, 2, max(.3, T1 - T0 - .2))
    def dib(z, t):
        z.l([(x0, y), (x1, y)], P(t, -.1, .6), HU, 4)
        for k, u in enumerate(range(a, b + 1, paso)): g = u in (a, b); z.l([(X(u), y - (30 if g else 15)), (X(u), y + (30 if g else 15))], P(t, .015 * k, .2), HU if g else GR, 3, cab=False)
        v = np.interp(t, [q[2] for q in hitos], [q[0] for q in hitos]) if len(hitos) > 1 else a; z.l([(X(hitos[0][0]), y), (max(X(hitos[0][0]) + 1, X(v)), y)], 1, NA, 11, .95 * P(t, T0, .1)); z.pt(X(v), y, 20 * P(t, T0, .2), NA); z.arc(X(v), y, 30 + 46 * ((t * 1.3) % 1), th=3, col=NA, a=P(t, T0, .2) * (1 - (t * 1.3) % 1), cab=False)
        for k, (u, tx, t0) in enumerate(hitos):
            q = P(t, t0, .25); an = "l" if u - a < (b - a) * .3 else "r" if b - u < (b - a) * .3 else "m"; dx = {"l": -20, "r": 20, "m": 0}[an]; up = -1 if VER and k % 2 == 0 or not VER else 1; yy = y - 130 if up < 0 else y + 200; z.l([(X(u), y + up * 34), (X(u), y + up * 84)], q, HU, 3, cab=False); z.tx(str(u), X(u) + dx, yy, "b", 124, HU, q, an); z.tx(tx, X(u) + dx, yy + (up * 118 if up < 0 else 78), "mono", min(50, cabe(tx, "mono", W * .62 if VER else 700)), GR if k < len(hitos) - 1 else NA, P(t, t0 + .12, .2), an)
        n = int(round(v - hitos[0][0])); z.tx(f"{n} {cuenta}", x0 if VER else W / 2, y + (470 if VER else 190), "b", 150 if VER else 130, NA, P(t, T0 + .2, .2), "l" if VER else "m")
    return _linea("tiempo", dur, dib, o, dice, pie, [a, b, hitos, cuenta])
def entre_fotos(dur, dice=None, pie=None, base=(52, 55, 53, 57, 55, 58, 56, 60, 58, 61, 60, 62), hoyos=((6.5, -46), (8.5, -30), (2.5, 18)), t_curva=1.2, marcas="EFMAMJJASOND", nota="nadie lo vio"):
    """la foto de cada mes se ve tranquila; la curva completa enseña lo que pasó en medio. hoyos: [(posición, cuánto se mueve)]"""
    o = Lugar("ancho"); mar = 100 if VER else 170; n = len(base); xs = np.linspace(mar, W - mar, n); u = np.linspace(0, n - 1, 400); cur = np.interp(u, range(n), base) + sum(b * np.exp(-((u - a) / .21) ** 2) for a, b in hoyos); yb, al = o.cy + (410 if VER else 280), 900 if VER else 560; Y = lambda v: yb - v / 100 * al; X = lambda a: mz(mar, W - mar, a / (n - 1)); [_s("obt", .1 + .07 * i, -5, .2) for i in range(0, n, 2)]; _s("trazo", t_curva, 7, 1.); _s("subdrop", t_curva + .5, -2); h0 = min(hoyos, key=lambda q: q[1])
    def dib(z, t):
        z.l([(mar - 30, yb), (W - mar + 30, yb)], P(t, -.1, .5), GR, 3, cab=False)
        for i, x in enumerate(xs):
            a = P(t, .04 + .06 * i, .2); y = Y(base[i]); z.tx(marcas[i % len(marcas)], x, yb + 66, "mono", 44, GR, a); z.l([(x, yb), (x, y)], a, G2, 2, dash=[3, 9], cab=False); e = 28 + 26 * (1 - a); [z.l([(x + g * e, y + h * (e - 13)), (x + g * e, y + h * e), (x + g * (e - 13), y + h * e)], 1, HU, 3, a, cab=False) for g in (-1, 1) for h in (-1, 1)]; z.pt(x, y, 9 * a, HU)
        if t >= t_curva: z.l([(X(a), Y(b)) for a, b in zip(u, cur)], S(t, t_curva, 1.), NA, 6)
        q = t_curva + .62; x, y = X(h0[0]), Y(float(np.interp(h0[0], u, cur))); k = P(t, q, .3)
        if k > 0: z.arc(x, y, 30 + 40 * ((t * 1.3) % 1), th=3, col=NA, a=1 - (t * 1.3) % 1, cab=False); z.pt(x, y, 13 * k, NA); nota and z.tx(nota, x - 84, y + 14, "mono", 50, NA, k, "r")
    return _linea("fotos", dur, dib, o, dice, pie, [base, hoyos, t_curva, marcas, nota])
def bucle(dur, dice=None, pie=None, nodos=(("prueba", .2), ("falla", .5), ("ajusta", .8), ("repite", 1.1)), centro="intentos", vueltas=1., lado="der"):
    """ciclo de 3 a 5 pasos; cuando se cierra, un cometa da vueltas cada vez más rápido y el contador se dispara"""
    o = Lugar("lado", lado); cx, cy, R = o.cx, o.cy, 318; n = len(nodos); t1 = nodos[-1][1] + .3; [_s("interruptor", q[1]) for q in nodos]; _s("energia", t1, 6, max(.4, dur - t1)); G = [math.radians(-90 + 360 * i / n) for i in range(n)]
    def dib(z, t):
        z.arc(cx, cy, R, -90, 270, P(t, -.1, .8), th=4, col=GR); a = -90 + 360 * ((t - t1) * .5 + max(0, t - t1) ** 2.2 * vueltas) if t >= t1 else 0
        if t >= t1: [z.pt(cx + R * math.cos(math.radians(a - 4 * j)), cy + R * math.sin(math.radians(a - 4 * j)), 17 - j * .8, NA, 1 - j / 18) for j in range(18)]
        act = int(((a + 90) % 360) / 360 * n + .5) % n if t >= t1 else sum(t >= q[1] for q in nodos) - 1
        for i, (tx, t0) in enumerate(nodos): x, y = cx + R * math.cos(G[i]), cy + R * math.sin(G[i]); x = cl(x, o.cx - 300, o.cx + 300); q = P(t, t0, .25); on = i == act; s0 = 66; w = ancho(tx, "sb", s0) + 72; z.rr(x - w / 2, y - 60, w, 120, 60, P(t, .06 * i, .35), th=5 if on else 3.5, col=NA if on and q > 0 else HU if q > 0 else G2, fill=((0, 0, 0), 1), cab=False); z.tx(tx, x, y + 23, "sb", s0, NA if on else HU, q)
        N = 1 + int(max(0, t - t1) ** 3 * 4000); q = f"{min(N, 99999):,}"; z.tx(q, cx, cy + 34, "anton", min(170, cabe(q, "anton", 330)), HU, P(t, .3, .3)); z.tx(centro, cx, cy + 104, "mono", min(50, cabe(centro, "mono", 330)), GR, P(t, .3, .3))
    return _linea("bucle", dur, dib, o, dice, pie, [nodos, centro, vueltas])
def pila(dur, dice=None, pie=None, capas=("tu app", "sistema", "nube", "energía"), t_base=1.2, lado="der"):
    """losas apiladas, de arriba abajo; en t_base se enciende la de hasta abajo, la que sostiene todo"""
    o = Lugar("lado", lado); n = len(capas); sep = min(.72, 2.5 / n); [_s("pieza", .12 * (n - 1 - i) + .15, 0) for i in range(n)]; _s("subdrop", t_base); _s("brillo", t_base)
    def dib(z, t):
        for i in range(n - 1, -1, -1):
            v = (n - 1) / 2 - i; ap = P(t, .12 * (n - 1 - i) - .05, .4); ba = i == n - 1 and t >= t_base; c = NA if ba else HU; dy = v * sep + (1 - ap) * .9 + (.0 if not ba else .05 * math.sin(t * 5)); cx = o.cx - 150; e = lambda y: [(-1, y, -1), (1, y, -1), (1, y, 1), (-1, y, 1)]; yw = .78 + .05 * t; a, _ = cam3(e(dy), yw, .5, cx, o.cy, 232, 8); b, _ = cam3(e(dy - .18), yw, .5, cx, o.cy, 232, 8); [z.l([a[p], a[q], b[q], b[p]], 1, c, 4, ap, cerr=True, cab=False, fill=((0, 0, 0), ap)) for p, q in ((0, 1), (0, 3))]; z.l(a, 1, c, 4.5, ap, cerr=True, cab=False, fill=((96, 42, 6) if ba else (11, 12, 14), ap)); m = max(a, key=lambda q: q[0]); xt = o.cx + 205; z.l([(m[0] + 12, m[1]), (xt - 12, m[1])], ap, c, 3, .8); z.tx(capas[i], xt, m[1] + 18, "sb", min(62, cabe(capas[i], "sb", 250)), c, ap, "l")
    return _linea("pila", dur, dib, o, dice, pie, [capas, t_base])
def dispersion(dur, dice=None, pie=None, puntos=((88, 93), (62, 86), (70, 70), (45, 60), (30, 42), (17, 30), (52, 48), (82, 80)), buena=(20, 92, "esta"), t_ok=1.1, ejes=("cuesta más", "rinde más"), lado="der"):
    """muchas opciones en dos ejes y una que gana. puntos: [(x, y)] de 0 a 100; buena=(x, y, texto)"""
    o = Lugar("lado", lado); x0, x1, y0, y1 = o.cx - 400, o.cx + 420, o.cy + 370, o.cy - 420; X = lambda u: mz(x0, x1, u / 100); Y = lambda v: mz(y0, y1, v / 100); _s("trazo", 0, 3, .6); [_s("ui", .2 + .06 * i, -4) for i in range(len(puntos))]; _s("aprobado", t_ok); _s("sub", t_ok)
    def dib(z, t):
        z.l([(x0, y1), (x0, y0), (x1, y0)], P(t, -.1, .5), HU, 4); [z.l([(x0, Y(v)), (x1, Y(v))], P(t, .1, .4), G2, 2, .8, dash=[3, 12], cab=False) for v in (25, 50, 75, 100)]; z.tx(ejes[0] + " →", x1, y0 + 64, "mono", 46, GR, P(t, .2, .2), "r"); z.tx("↑ " + ejes[1], x0 + 26, y0 - 26, "mono", 46, GR, P(t, .2, .2), "l")
        for i, (u, v) in enumerate(puntos): q = P(t, .15 + .06 * i, .25); z.arc(X(u), Y(v), 24, p=q, th=5, col=GR if t >= t_ok else HU, cab=False)
        if t >= t_ok: k = P(t, t_ok, .3); x, y = X(buena[0]), Y(buena[1]); z.l([(x, y0), (x, y), (x0, y)], k, NA, 3, .9, dash=[8, 8]); z.pt(x, y, 30 * k, NA); z.arc(x, y, 42 + 60 * ((t * 1.2) % 1), th=4, col=NA, a=1 - (t * 1.2) % 1, cab=False); z.tx(buena[2], x + 62, y + 108, "sb", min(84, cabe(buena[2], "sb", 480)), NA, P(t, t_ok + .1, .2), "l")
    return _linea("dispersion", dur, dib, o, dice, pie, [puntos, buena, t_ok, ejes])

TODAS = [contador, rejilla, crono, tablero, tarjetas, versus, ruteo, puerta, embudo, enjambre, ventanas, grafica, deriva, partitura, onda, terreno, apilar, triturar, deducir, linea_tiempo, entre_fotos, bucle, pila, dispersion]
if __name__ == "__main__":
    a = sys.argv[1:]; q = [f for f in TODAS if len(a) < 3 or f.__name__ in a[2:]]; cine.MUESTRA = (.5, .95); [f(2.4, f"escena *{f.__name__}*") if f is not versus else f(2.4) for f in q]; w = 270 if VER else 480; T = [cv2.resize(im, (w, w * H // W), interpolation=cv2.INTER_AREA) for _, im in cine.IMS]; c = 8 if VER else 4; T += [np.zeros_like(T[0])] * (-len(T) % c); cv2.imwrite(a[1] if len(a) > 1 else "hoja.jpg", np.vstack([np.hstack(T[k:k + c]) for k in range(0, len(T), c)])[:, :, ::-1])
