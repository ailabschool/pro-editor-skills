"""Hipercorte editorial: las escenas del estilo «documental de hipercorte» medido en 30 videos (3,600 planos).

Cada función compone UNA idea visual completa en 16:9 y en 9:16. Reciben siempre las mismas claves en el plano:
  gi, gn   cuadro donde empieza este plano dentro de su escena y cuadros totales de la escena (la escena sigue viva al cruzar cortes)
  j, jn    número de corte dentro de la escena y cuántos hay (cada corte cambia foto, encuadre o palabra)
  tomas    lista de {"src","in","foco":[x,y],"mate","fijo","look"}; textos: lista de renglones; p: ajustes de la escena
Color y letra del video entero: clave "mm" en la raíz del EDL (acento, papel, fuente, marca)."""
import cv2, math, random, os, numpy as np
from PIL import ImageFont
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(os.path.dirname(HERE), "fonts")
DEF = {"acento": "#d8161c", "papel": "#ebe9e8", "fuente": "Inter", "marca": "AI LAB SCHOOL"}

# ───────── utilería ─────────
def mm(R): return {**DEF, **R.e.get("mm", {})}
def cl(x): return 0. if x < 0 else 1. if x > 1 else x
def out(t): return 1 - (1 - cl(t)) ** 3
def expo(t): t = cl(t); return 1. if t >= 1 else 1 - 2 ** (-10 * t)
def io(t): t = cl(t); return 4*t*t*t if t < .5 else 1 - (-2*t+2) ** 3 / 2
def hx(h): return PE.hex2bgr(h)
def rnd(*k): return random.Random(PE.hash_estable("|".join(map(str, k))))
def fuente(R, est, px):
    """Registra en el motor la letra del estilo: base por video (Inter o Montserrat) y serif, condensada, mono, itálica, mano."""
    b = mm(R)["fuente"]; key = f"mm:{b}:{est}"
    if (key, px) not in PE._font_cache:
        ital = est == "italica"; w = {"fina": 500, "sans": 700, "negra": 800, "italica": 800}.get(est, 700)
        if est == "serif": f = ImageFont.truetype(os.path.join(FD, "InstrumentSerif-Regular.ttf"), px)
        elif est == "prensa": f = ImageFont.truetype(os.path.join(FD, "PTSerif-Bold.ttf"), px)
        elif est == "condensada": f = ImageFont.truetype(os.path.join(FD, "ce", "Anton-Regular.ttf"), px)
        elif est == "mono": f = ImageFont.truetype(PE.fsis("DejaVuSansMono.ttf"), px)
        elif est == "mano": f = ImageFont.truetype(os.path.join(FD, "PermanentMarker-Regular.ttf"), px)
        elif b == "Montserrat":
            f = ImageFont.truetype(os.path.join(FD, "Montserrat-%s.ttf" % ("BlackItalic" if ital else {500: "SemiBold", 700: "Bold", 800: "Black"}[w])), px)
        else:
            f = ImageFont.truetype(os.path.join(FD, "Inter-Italic-var.ttf" if ital else "Inter-var.ttf"), px)
            f.set_variation_by_axes([32 if px >= 32 else 14, w])
        PE._font_cache[(key, px)] = f
    return key
TRK = {"sans": -.055, "negra": -.06, "fina": -.035, "italica": -.05, "serif": -.05, "condensada": -.01, "mono": -.02, "prensa": -.03, "mano": 0}
def T(R, txt, px, color="#ffffff", est="sans", sombra=0., brillo=0., bcol=None, maxw=None):
    px = max(8, int(px)); r = PE.text_rgba(str(txt), px, fuente(R, est, px), color, TRK[est], sombra, brillo, bcol)
    if maxw and r.shape[1] > maxw:
        q = max(8, int(px * maxw / r.shape[1])); r = PE.text_rgba(str(txt), q, fuente(R, est, q), color, TRK[est], sombra, brillo, bcol)
    return r
def alto(r): return r.shape[0]
def pega(f, r, x, y, a=1., s=1., an="c"):
    if an == "r": x -= r.shape[1] * s; an = "l"
    PE.blit(f, r, x, y, a, s, an)
def desenfoca(f, s):
    if s < .6: return f
    k = 4 if s > 6 else 2 if s > 2.5 else 1; h, w = f.shape[:2]
    if k == 1: return cv2.GaussianBlur(f, (0, 0), s)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(f, (w//k, h//k), interpolation=cv2.INTER_AREA), (0, 0), s/k), (w, h))
def toma(R, m, t, W, H, s=1., dx=0., dy=0., rz=0., look=True):
    """Toma a cuadro lleno: recorta alrededor del foco (así un clip apaisado funciona en vertical), con escala, paneo y giro."""
    im = R.source(m["src"]).frame(m.get("in", .4) + (0 if m.get("fijo") else t * m.get("vel", 1.)))
    return _marco(im, m, W, H, s, dx, dy, rz, look, cv2.BORDER_REFLECT_101)
def _marco(im, m, W, H, s, dx, dy, rz, look, borde):
    h, w = im.shape[:2]; k = max(W/w, H/h) * s; fx, fy = m.get("foco", (.5, .45))
    hx_, hy_ = W/k/2/w, H/k/2/h
    cx = min(max(fx, hx_), 1-hx_) if hx_ < .5 else .5; cy = min(max(fy, hy_), 1-hy_) if hy_ < .5 else .5
    a = math.radians(rz); c, z = k*math.cos(a), k*math.sin(a)
    if m.get("espejo"): im = im[:, ::-1]; cx = 1-cx
    M = np.float32([[c, -z, W/2+dx*W-(c*cx*w-z*cy*h)], [z, c, H/2+dy*H-(z*cx*w+c*cy*h)]])
    f = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR if k > .7 else cv2.INTER_AREA, borderMode=borde)
    return PE.grade(f, m["look"]) if look and m.get("look") else f
def mate(R, m, t, W, H, s=1., dx=0., dy=0., rz=0.):
    if not m.get("mate"): return None
    im = R.source(m["mate"]).frame(m.get("in", .4) + (0 if m.get("fijo") else t * m.get("vel", 1.)))
    a = _marco(im, m, W, H, s, dx, dy, rz, False, cv2.BORDER_CONSTANT)[..., 0]
    a = cv2.LUT(a, _LUTM); z = max(1, min(W, H)//180); q = cv2.resize(a, (W//z, H//z), interpolation=cv2.INTER_AREA)      # solo la persona principal
    n, L, st, _ = cv2.connectedComponentsWithStats((q > 90).astype(np.uint8))
    if n > 2:
        g = 1+int(np.argmax(st[1:, 4])); k = cv2.dilate((L == g).astype(np.uint8)*255, np.ones((5, 5), np.uint8)); a = cv2.min(a, cv2.resize(k, (W, H)))
    return a
_LUTM = np.clip((np.arange(256) - 70) * 255 / 110, 0, 255).astype(np.uint8)
def mezcla(b, f, a):
    """b debajo, f encima según el mate a (uint8)."""
    A = cv2.merge([a]*3); return cv2.add(cv2.multiply(f, A, scale=1/255), cv2.multiply(b, 255-A, scale=1/255))
_C = {}
def cache(k, fn):
    if k not in _C:
        if len(_C) > 90: _C.clear()
        _C[k] = fn()
    return _C[k]
def papel(R, W, H, col=None, vin=.22, motas=True):
    """Papel claro con viñeta gris y motas mínimas: el fondo blanco del estilo nunca es blanco plano."""
    col = col or mm(R)["papel"]
    def mk():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/1.414
        f = np.ones((H, W, 3), np.float32)*np.array(hx(col), np.float32)*(1.03-vin*np.clip((d-.25)/.75, 0, 1)**1.7)[..., None]
        r = np.random.default_rng(5); n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2)*5; f += n[..., None]
        f = np.clip(f, 0, 255).astype(np.uint8)
        if motas:
            for _ in range(26):
                x, y = int(r.integers(W)), int(r.integers(H)); cv2.circle(f, (x, y), int(r.integers(1, max(2, H//400)+1)), tuple(int(v*.8) for v in f[y, x]), -1, cv2.LINE_AA)
        return f
    return cache(("papel", W, H, col, vin, motas), mk).copy()
def fondo(R, c, m, t, W, H):
    c = c or "blanco"
    if c == "borroso" and m: return cv2.convertScaleAbs(desenfoca(toma(R, m, t, W, H, 1.25), H*.03), alpha=.6)
    return papel(R, W, H, {"blanco": None, "negro": "#08080a", "rojo": mm(R)["acento"], "verde": "#0d6b4a", "corcho": "#b8895a", "gris": "#77777a"}.get(c, c if str(c).startswith("#") else None), .5 if c in ("negro", "rojo") else .22, c not in ("negro", "rojo"))
def claro(f): return f[::16, ::16].mean() > 128
def tarjeta(im, borde=0, col=(245, 245, 245), rz=0., sombra=True):
    """Foto a BGRA con marco, giro y sombra suave."""
    if borde: im = cv2.copyMakeBorder(im, borde, borde, borde, borde, cv2.BORDER_CONSTANT, value=col)
    h, w = im.shape[:2]; p = max(8, int(.09*max(h, w))) + int(abs(math.sin(math.radians(rz)))*max(h, w)*.55); L = (w+2*p, h+2*p)
    M = cv2.getRotationMatrix2D((w/2, h/2), rz, 1); M[:, 2] += p
    c = cv2.warpAffine(im, M, L, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, L, flags=cv2.INTER_LINEAR)
    if not sombra: return np.dstack([c, a])
    q = 4; s = cv2.resize(a, (L[0]//q+1, L[1]//q+1), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(np.roll(s, max(1, h//q//40), 0), (0, 0), max(1., .025*max(h, w)/q)); s = cv2.resize(s, L)
    A = a[..., None]/255.; return np.dstack([(c*A).astype(np.uint8), np.maximum(a, (s*.5*(1-A[..., 0])+a*A[..., 0])).astype(np.uint8)])
def foto(R, m, t, w, h, s=1.): return toma(R, m, t, max(8, int(w)), max(8, int(h)), s)
def base(R, s, i):
    W, H = R.W, R.H; g = s.get("gi", 0)+i; n = max(1, s.get("gn", s["dur"])); return W, H, PE.corto(W, H), PE.fmt(W, H) == "v", g, n, g/n, s.get("tomas") or [None], s.get("textos") or [], s.get("p") or {}
def elige(M, j): return M[j % len(M)]
def camara(s, i):
    """Cámara medida en ese plano de la referencia (zoom, paneo, giro), repartida a lo largo del plano."""
    c = s.get("cm") or {}; q = i/max(1, s["dur"]-1); z = c.get("s", 1.05); z = min(max(z, .75), 1.5); a, b = (1.0, z) if z >= 1 else (1/z, 1.0)
    e = out(q) if abs(z-1) > .15 else q
    dx, dy = (max(-.12, min(.12, c.get(k, 0))) for k in ("dx", "dy")); m = 1+2*max(abs(dx), abs(dy))
    return (a+(b-a)*e)*m, dx*(q-.5), dy*(q-.5), max(-6, min(6, c.get("rz", 0)))*(q-.5)
def palabras(txt, q, reparto=.72):
    """Palabras visibles cuando ha pasado la fracción q de la escena."""
    w = txt.split(); return w, sum(1 for k in range(len(w)) if q >= reparto*k/max(1, len(w)))

# ───────── tomas ─────────
def metraje(R, s, i, k):
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); z, dx, dy, rz = camara(s, i); m = elige(M, s.get("j", 0))
    f = toma(R, m, i/R.fps, W, H, z, dx, dy, rz)
    if p.get("duo"): f = PE.grade(f, {"stops": [(0, p["duo"][0]), (1, p["duo"][1])], "mix": 1})
    return f
def rafaga(R, s, i, k):
    """Ráfaga: planos de 1–8 cuadros. El tratamiento cambia por corte: natural, alto contraste, negativo, un color."""
    f = metraje(R, s, i, k); t = s.get("trat") or ("natural", "duro", "natural", "negativo", "color")[s.get("j", 0) % 5]
    if t == "duro": f = cv2.convertScaleAbs(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), alpha=2.1, beta=-95)
    elif t == "negativo": f = 255-cv2.convertScaleAbs(f, alpha=1.5, beta=-30)
    elif t == "color": f = PE.grade(f, {"stops": [(0, "#000000"), (.55, mm(R)["acento"]), (1, "#ffffff")], "mix": 1})
    elif t == "quemado": f = cv2.convertScaleAbs(f, alpha=1.7, beta=25)
    return f
def ancho(R, t, est):
    fo = PE.font(fuente(R, est, 60), 60); return sum(fo.getlength(c)+TRK[est]*60 for c in t)
def pila(R, f, X, q, x, y, U, est="sans", col="#ffffff", an="c", tam=.1, acento=None, maxw=None):
    """Bloque apilado: la última palabra entra en gris y pasa a pleno; el renglón fuerte es 1.7× el débil."""
    W = R.W; maxw = maxw or W*.44; tot = sum(len(l.split()) for l in X) or 1; vis = q/.72*tot; L = []; c = 0
    fuerte = max(range(len(X)), key=lambda a: (-len(X[a].split()), len(X[a]))) if len(X) > 1 else 0
    for a, l in enumerate(X):
        r = T(R, l, U*tam*(1 if a == fuerte else .58), acento if acento and a == fuerte else col, est, maxw=maxw, sombra=.05 if col == "#ffffff" else 0); w = len(l.split()); L.append((r, c, w)); c += w
    hs = [r.shape[0]*.74 for r, _, _ in L]; y -= sum(hs)/2
    hechos = []
    for (r, c0, w), h in zip(L, hs):
        v = vis-c0
        if v > 0:
            x0 = x-r.shape[1]/2 if an == "c" else x-r.shape[1] if an == "r" else x; lp, u = r.shape[1], min(w, int(v)+1); ws = X[len(hechos)].split()
            cort = lambda z: lp if z >= w else int(lp*ancho(R, " ".join(ws[:z])+" ", est)/max(1, ancho(R, X[len(hechos)], est)))
            a, b = cort(u-1) if u > 1 else 0, cort(u); fr = cl((v-(u-1))*2.5)
            if a: pega(f, r[:, :a], x0, y+h/2, an="l")
            if b > a: pega(f, r[:, a:b], x0+a, y+h/2, .4+.6*fr, an="l")
        hechos.append(1)
        y += h
def lateral(R, s, i, k):
    """Persona a un lado, bloque de texto grande al otro; el lado del texto se oscurece."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); izq = p.get("lado", "der") == "izq"; z, dx, dy, rz = camara(s, i); m = elige(M, s.get("j", 0))
    if V: f = toma(R, m, g/R.fps, W, H, z*1.02, dx, dy); f[int(H*.5):] = cv2.convertScaleAbs(f[int(H*.5):], alpha=.75)
    else: f = toma(R, m, g/R.fps, W, H, z*1.06, (.17 if izq else -.17)+dx, dy)
    def deg():
        x = np.linspace(0, 1, H if V else W, dtype=np.float32); x = x if (V or not izq) else x[::-1]; a = 1-.86*np.clip((x-.42)/.36, 0, 1); a = a[:, None] if V else a[None]
        return cv2.merge([(np.broadcast_to(a, (H, W))*255).astype(np.uint8)]*3)
    f = cv2.multiply(f, cache(("lat", W, H, izq, V), deg), scale=1/255)
    x, y = (W*.5, H*.66) if V else (W*(.27 if izq else .74), H*.48); pila(R, f, X or [""], q, x, y, U, tam=.15 if V else .125, maxw=W*(.84 if V else .42)); return f
def palabra(R, s, i, k):
    """Palabra o cifra grande sobre la toma: entra a 1.12 y asienta en 5 cuadros; sigue creciendo apenas."""
    f = metraje(R, s, i, k); W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = cv2.convertScaleAbs(f, alpha=.82)
    if not X: return f
    m = min(len(X), max(1, s.get("jn", 1))); a = min(len(X)-1, int(q*len(X))); est = p.get("fuente", "negra"); est = est if est in TRK else "negra"
    li = g-int(a*n/len(X)); e = expo((li+1)/7); r = T(R, X[a], U*(.21 if len(X[a]) < 9 else .16), p.get("color", "#ffffff"), est, sombra=.04, maxw=W*(.86 if V else .8))
    pega(f, r, W/2, H*.5, .35+.65*e, 1.14-.14*e+.03*li/max(1, n)); return f
def titulo_detras(R, s, i, k):
    """Palabra gigante detrás de la persona: fondo → palabra → persona recortada con su mate."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = next((x for x in M if x and x.get("mate")), M[0]); z = 1.02+.1*q; a = mate(R, m, g/R.fps, W, H, z, 0, .05)
    f0 = toma(R, m, g/R.fps, W, H, z, 0, .05); f = cv2.convertScaleAbs(desenfoca(f0, U*.006), alpha=.78); col = p.get("color", mm(R)["acento"]); y = H*(.24 if len(X) < 2 else .17)
    for b, l in enumerate(X[:3]):
        e = expo((g-3*b+1)/9)
        if e > 0: r = T(R, l.upper(), U*(.34 if V else .4), col, p.get("fuente") if p.get("fuente") in TRK else "negra", maxw=W*.96); pega(f, r, W/2, y+(1-e)*H*.12, e); y += r.shape[0]*.72
    return f if a is None else mezcla(f, f0, a)

# ───────── tarjetas y fotos ─────────
def renglones(R, txt, px, est, maxw):
    L, c = [], []
    for w in txt.split():
        if c and T(R, " ".join(c+[w]), px, est=est).shape[1] > maxw: L.append(c); c = []
        c.append(w)
    return L+[c] if c else L
def tarjeta_txt(R, s, i, k):
    """Tarjeta de solo palabras: chica y al centro (respiro) o enorme en esquinas opuestas si p.color/p.fuente o ≥2 renglones."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); neg = s["scene"].endswith("negra") or p.get("fondo") in ("negro", "rojo"); f = fondo(R, p.get("fondo") or ("negro" if neg else "blanco"), None, 0, W, H); col = "#ffffff" if neg else "#141416"
    if not X: return f
    if len(X) == 2 and max(map(len, X)) < 13 and not V:      # palabras enormes en esquinas opuestas, con deriva contraria
        for b, l in enumerate(X):
            e = expo((g-b*n*.3+1)/8)
            if e > 0: r = T(R, l, U*.27, p.get("color", col) if b else col, "negra", maxw=W*.72); x = W*.06+(q*.03)*W if not b else W*.94-(q*.03)*W; pega(f, r, x, H*(.27 if not b else .72)+(1-e)*(H*.1)*(1 if b else -1), e, an="l" if not b else "r")
        return f
    a = min(len(X)-1, int(q*len(X))) if s.get("una") else None
    if len(X) == 1:
        w, v = palabras(X[0], q); px = U*(.1 if len(X[0]) < 26 else .068); L = renglones(R, X[0], px, "sans", W*.86); y = H*.5-(len(L)-1)*px*.55; c = 0
        for l in L:
            full = T(R, " ".join(l), px, col, "sans").shape[1]; vis = l[:max(0, v-c)]; c += len(l)
            if vis: pega(f, T(R, " ".join(vis), px, col, "sans"), W/2-full/2, y, an="l")
            y += px*1.1
    else: pila(R, f, X, q, W/2, H*.5, U, col=col, tam=.17, acento=p.get("color"), maxw=W*.86)
    return f
def frase_foto(R, s, i, k):
    """palabras — foto — palabras: la foto cambia en cada corte y las palabras se abren hacia los lados."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = fondo(R, p.get("fondo"), M[0], g/R.fps, W, H); osc = not claro(f); col = "#ffffff" if osc else "#17171a"; e = expo((g+1)/9)
    j = s.get("j", 0) if s.get("jn", 1) > 1 else int(g/R.fps/.42); w, h = (W*.66, W*.5) if V else (W*.3, H*.36); c = tarjeta(foto(R, elige(M, j), i/R.fps, w, h, 1.03+.06*q), int(U*.008) if p.get("borde", True) else 0, rz=rnd(j, "ff").uniform(-3, 3)); pega(f, c, W/2, H*.5, e, .86+.14*e+.03*q)
    t = " ".join(X); ws, v = palabras(t, q, .8); a = (len(ws)+1)//2; px = U*(.075 if V else .05); A, B = ws[:min(a, v)], ws[a:v] if v > a else []
    if V: 
        for t_, y in ((A, H*.5-h/2-px*1.7), (B, H*.5+h/2+px*1.7)):
            if t_: pega(f, T(R, " ".join(t_), px, col, "sans", maxw=W*.86), W/2, y)
    else:
        if A: pega(f, T(R, " ".join(A), px, col, "sans", maxw=W*.29), W/2-w/2-U*.05, H*.5, an="r")
        if B: pega(f, T(R, " ".join(B), px, col, "sans", maxw=W*.29), W/2+w/2+U*.05, H*.5, an="l")
    return f
def fotos_flotantes(R, s, i, k):
    """Fotos que salen del centro a su lugar y derivan con paralaje; al medio la persona recortada o la frase."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = fondo(R, p.get("fondo"), M[0], g/R.fps, W, H); osc = not claro(f); N = int(p.get("n") or 6); N = max(4, min(N, 9)); r = rnd("fl", s.get("esc", k))
    for b in range(N):
        an = 2*math.pi*b/N+r.uniform(-.25, .25)+(.5 if V else .3); z = r.uniform(.7, 1.25); e = expo((g-b*1.3+2)/11)
        if e <= 0: continue
        w = (W*.36 if V else W*.19)*z; h = w*r.choice((.66, .75, 1.1)); rx, ry = (W*.36, H*.33) if V else (W*.38, H*.36); d = e*(1+.16*q*z)
        im = foto(R, elige(M, b), g/R.fps, w, h); c = tarjeta(im, 0 if osc else int(U*.005), rz=r.uniform(-7, 7)*(1-.4*q))
        if z > 1.15: c[..., :3] = desenfoca(c[..., :3].copy(), U*.004)
        pega(f, c, W/2+math.cos(an)*rx*d, H/2+math.sin(an)*ry*d, e, .6+.4*e)
    m = next((x for x in M if x and x.get("mate")), None)
    if m and p.get("centro", "persona") == "persona": f = recorta(R, f, m, g, .82+.05*q, 0, .1, p.get("bn"))
    if X: pila(R, f, X, q, W*.5, H*(.8 if m else .5), U, col="#ffffff" if osc or m else "#141416", tam=.1, maxw=W*.8)
    return f
def recorta(R, f, m, g, s, dx, dy, bn=False, fijo=True):
    W, H = R.W, R.H; m = {**m, "fijo": fijo}; a = mate(R, m, g/R.fps, W, H, s, dx, dy); c = toma(R, m, g/R.fps, W, H, s, dx, dy, look=not bn)
    if bn: c = trama(c)
    b = cv2.GaussianBlur(a, (0, 0), max(1, W*.006)); f = cv2.multiply(f, cv2.merge([255-cv2.convertScaleAbs(b, alpha=.45)]*3), scale=1/255); return mezcla(f, c, a)
def trama(c):
    g = cv2.convertScaleAbs(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), alpha=1.35, beta=-18); H, W = g.shape; P = max(3, min(W, H)//200)
    def mk():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return ((np.cos((xx+yy)*math.pi/P/1.4)*np.cos((xx-yy)*math.pi/P/1.4))*34).astype(np.float32)
    g = np.clip(g.astype(np.float32)+cache(("trama", W, H), mk), 0, 255).astype(np.uint8); return cv2.merge([g]*3)
def ventana(R, s, i, k):
    """Video en recuadro sobre fondo: 0.68 del ancho en 16:9; el recuadro crece 4 % y las palabras quedan fuera o encima."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = elige(M, s.get("j", 0)); f = fondo(R, p.get("fondo", "negro"), m, g/R.fps, W, H); ver = s["scene"].endswith("vertical"); e = expo((i+3)/8)
    if ver: h = H*(.6 if V else .84); w = h*.58
    else: w = W*(.9 if V else .68); h = w*(.75 if V else .56)
    c = tarjeta(foto(R, m, i/R.fps, w, h, 1.02+.05*q), rz=0, sombra=claro(f)); pega(f, c, W/2, H*(.45 if V else .5), 1, .94+.06*e+.02*q); 
    if X: osc = not claro(f); pila(R, f, X, q, W/2 if V or not ver else W*.8, H*(.45 if V else .5)+(h/2+U*.12 if V else 0), U, col="#ffffff" if osc or not ver else "#141416", tam=.09, maxw=W*(.86 if V else .3 if ver else .6))
    return f
def panel(R, s, i, k):
    """2–4 paneles que entran uno por uno; con 3 y p.y (o por defecto) se cortan en Y. En vertical se apilan."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); N = max(2, min(4, int(p.get("n") or 3))); f = np.zeros((H, W, 3), np.uint8); Y = N == 3 and not V and p.get("forma", "y") == "y"
    if Y: P = [[(0, 0), (.5, 0), (.5, .5), (0, .92)], [(.5, 0), (1, 0), (1, .92), (.5, .5)], [(0, .92), (.5, .5), (1, .92), (1, 1), (0, 1)]]
    elif V: P = [[(0, b/N), (1, b/N), (1, (b+1)/N), (0, (b+1)/N)] for b in range(N)]
    elif N == 4: P = [[(x, y), (x+.5, y), (x+.5, y+.5), (x, y+.5)] for y in (0, .5) for x in (0, .5)]
    else: P = [[(b/N, 0), ((b+1)/N, 0), ((b+1)/N, 1), (b/N, 1)] for b in range(N)]
    for b, pts in enumerate(P):
        st = b*n*.55/N if s.get("jn", 1) == 1 or s.get("jn", 1) < N else 0; e = expo((g-st+1)/8)
        if g < st: continue
        a = np.float32(pts); c = a.mean(0); a = (a-c)*(1-.006)+c; d = [(-1, 0), (1, 0), (0, 1), (0, -1)][b % 4] if not V else [(-1, 0), (1, 0)][b % 2]; a = (a+np.float32(d)*(1-e)*.6)*[W, H]
        x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int); w, h = x1-x0, y1-y0; im = foto(R, elige(M, b), g/R.fps, w, h, 1.04+.06*q); mk = np.zeros((h, w), np.uint8); cv2.fillPoly(mk, [(a-[x0, y0]).astype(np.int32)], 255, cv2.LINE_AA); PE.blit(f, np.dstack([im, mk]), x0+w/2, y0+h/2)
        if b < len(X): r = T(R, X[b], U*.085, "#ffffff", "sans", sombra=.06, maxw=min(w*.86, W*.8)); cy = (a[:, 1].mean()-(0 if not Y or b < 2 else 0)); pega(f, r, a[:, 0].mean(), min(cy, H*.9), e)
    return f
def muro(R, s, i, k):
    """Muro de pantallas oscuras con parpadeo; cámara que se acerca o se aleja; persona o palabra al frente."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); c_, r_ = (3, 5) if V else (5, 4); f = np.full((H, W, 3), (9, 8, 8), np.uint8); z = 1.55-.45*io(q*1.3); cw, ch = W/c_*z, H/r_*z; R_ = rnd("muro", s.get("esc", k))
    for a in range(c_*r_):
        x, y = a % c_, a//c_; cx, cy = W/2+(x-(c_-1)/2)*cw, H/2+(y-(r_-1)/2)*ch
        if abs(cx-W/2) > W/2+cw/2 or abs(cy-H/2) > H/2+ch/2: continue
        l = .45+.4*R_.random(); l *= .4 if math.sin(g*.9+a*2.3) > .93 else 1; im = foto(R, elige(M, a*7+a//c_), g/R.fps, cw*.93, ch*.92); PE.blit(f, np.dstack([cv2.convertScaleAbs(im, alpha=l), np.full(im.shape[:2], 255, np.uint8)]), cx, cy)
    f = cv2.addWeighted(f, .9, desenfoca(f, U*.02), .35, 0); m = next((x for x in M if x and x.get("mate")), None)
    if m and p.get("centro", "persona") == "persona":
        a = mate(R, {**m, "fijo": True}, 0, W, H, .86+.05*q, 0, .1)
        for b in range(4, 0, -1):
            sh = np.float32([[1, 0, -b*W*.022*expo((g+1)/12)], [0, 1, 0]]); e = cv2.morphologyEx(cv2.warpAffine(a, sh, (W, H)), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); f = cv2.max(f, cv2.merge([cv2.convertScaleAbs(e, alpha=.75-.13*b)]*3))
        f = recorta(R, f, m, g, .86+.05*q, 0, .1, True)
    if X: 
        for b, l in enumerate(X[:3]): e = expo((g-b*4+1)/8); r = T(R, l.upper(), U*.19, p.get("color", mm(R)["acento"]), "negra", maxw=W*.8); y = H*((.16, .84, .5)[b] if len(X) > 1 else .82); pega(f, r, W*(.5 if V else (.36, .64, .5)[b] if len(X) > 1 else .5), y, max(0, e), 1.2-.2*e)
    return f

# ───────── tablero, prensa, documento ─────────
def hoja_papel(R, w, h, tit, sem, resalta=True, foto_=None):
    w, h = int(w), int(h); r = rnd("hoja", sem, tit); f = papel(R, w, h, "#f4f1ea", .06, False); m = int(w*.09); y = m; t = T(R, tit, w*.1, "#17171a", "sans", maxw=w*.82)
    if resalta: cv2.rectangle(f, (m, int(y+t.shape[0]*.2)), (m+t.shape[1], int(y+t.shape[0]*.86)), hx("#f5bd3a"), -1)
    pega(f, t, m, y+t.shape[0]/2, an="l"); y += int(t.shape[0]*1.15)
    if foto_ is not None: q = cv2.resize(foto_, (w-2*m, int((w-2*m)*.52))); f[y:y+q.shape[0], m:m+q.shape[1]] = q[:max(0, h-y)]; y += q.shape[0]+m//2
    while y < h-m:
        x = m
        while x < w-m-w*.05: l = int(w*r.uniform(.03, .11)); cv2.line(f, (x, y), (min(x+l, w-m), y), (120, 118, 118), max(1, w//130), cv2.LINE_AA); x += l+int(w*.018)
        y += int(w*.047)
    return f
def tablero(R, s, i, k):
    """Tablero de investigación: un lienzo 2.4× el cuadro con papeles, fotos, chinches e hilo; la cámara viaja de pieza en pieza (látigo de 9 cuadros)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); fo = p.get("fondo", "corcho"); verde = "verde" in fo; CW, CH = int(W*2.3), int(H*2.1); N = max(4, min(8, int(p.get("n") or 6))); esc = s.get("esc", k); X = X or ["NOTAS"]
    r = rnd("tab", esc); pos = [(.5, .5)]+[(.5+math.cos(a)*(.32+r.uniform(-.03, .03)), .5+math.sin(a)*(.31+r.uniform(-.03, .03))) for a in (2*math.pi*b/(N-1)+.6 for b in range(N-1))]
    def mk():
        g0 = np.random.default_rng(PE.hash_estable(str(esc)) % 9999); f = np.ones((CH, CW, 3), np.float32)*np.array(hx("#0f6f4e" if verde else "#b98a5b"), np.float32)
        a = cv2.resize(g0.normal(0, 1, (CH//2, CW//2)).astype(np.float32), (CW, CH)); b = cv2.GaussianBlur(g0.normal(0, 1, (CH//4, CW//4)).astype(np.float32), (0, 0), 1.5); f += (a*(4 if verde else 15)+cv2.resize(b, (CW, CH))*(5 if verde else 34))[..., None]; f = np.clip(f, 0, 255).astype(np.uint8)
        if verde:
            G = int(U*.085)
            for x in range(0, CW, G): cv2.line(f, (x, 0), (x, CH), (150, 190, 120), 2 if x//G % 5 == 0 else 1, cv2.LINE_AA)
            for y in range(0, CH, G): cv2.line(f, (0, y), (CW, y), (150, 190, 120), 2 if y//G % 5 == 0 else 1, cv2.LINE_AA)
        pts = []
        for b, (x, y) in enumerate(pos):
            w = U*(.72 if b == 0 else r.uniform(.42, .56)); rz = r.uniform(-7, 7); tipo = b % 3 if b else (0 if p.get("centro") == "papel" else 1)
            if tipo == 1: im = foto(R, elige(M, b), 0, w, w*.7); im = cv2.copyMakeBorder(im, *(int(w*.035),)*4, cv2.BORDER_CONSTANT, value=(238, 243, 245)); y0 = -im.shape[0]/2
            else: im = hoja_papel(R, w*.8, w*(1. if tipo == 0 else .55), X[b % len(X)], b, tipo == 0); y0 = -im.shape[0]/2
            pega(f, tarjeta(im, rz=rz), x*CW, y*CH); pts.append((int(x*CW+math.sin(math.radians(rz))*y0), int(y*CH+y0*.88)))
        for a, b in zip(pts, pts[1:]):
            c = ((a[0]+b[0])/2, (a[1]+b[1])/2+U*.05); L = np.array([[(1-t)**2*a[z]+2*t*(1-t)*c[z]+t*t*b[z] for z in (0, 1)] for t in np.linspace(0, 1, 24)], np.int32); cv2.polylines(f, [L+3], False, (20, 25, 30), max(2, int(U*.005)), cv2.LINE_AA); cv2.polylines(f, [L], False, (30, 24, 190), max(2, int(U*.0045)), cv2.LINE_AA)
        for a in pts: cv2.circle(f, (a[0]+3, a[1]+5), int(U*.014), (25, 25, 30), -1, cv2.LINE_AA); cv2.circle(f, a, int(U*.013), (35, 30, 205), -1, cv2.LINE_AA); cv2.circle(f, (a[0]-2, a[1]-3), int(U*.004), (190, 180, 255), -1, cv2.LINE_AA)
        return f
    B = cache(("tab", esc, W, H), mk); P = max(1, min(N, max(s.get("jn", 1), int(n/R.fps/1.3)))); d = n/P; b = min(P-1, int(g/d)); l = g-b*d; e = expo(l/9) if b else 1
    A, Z = pos[b-1] if b else pos[0], pos[b]; x, y = A[0]+(Z[0]-A[0])*e, A[1]+(Z[1]-A[1])*e; z = (1.02 if b else 1.5-.45*out(g/14))+.07*l/d; w, h = W/z, H/z; vel = abs(expo(l/9)-expo((l-1)/9))*math.hypot((Z[0]-A[0])*CW, (Z[1]-A[1])*CH) if b and l < 10 else 0
    M_ = np.float32([[z, 0, W/2-x*CW*z], [0, z, H/2-y*CH*z]]); f = cv2.warpAffine(B, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if vel > U*.02: f = PE.dir_blur(f, min(vel*.7, U*.3), math.degrees(math.atan2((Z[1]-A[1])*CH, (Z[0]-A[0])*CW)))
    return PE.tilt_dof(f, .8, "y", .5, .5)
def periodicos(R, s, i, k):
    """Recortes de prensa rasgados sobre texto gris; empuje lento de cámara."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); esc = s.get("esc", k); X = X or ["EXTRA"]
    def mk():
        r = rnd("per", esc); f = np.full((H, W, 3), (52, 50, 50), np.uint8); y = 0
        while y < H: 
            x = -r.randint(0, 40)
            while x < W: w = r.randint(8, 60)*W//1280+4; cv2.line(f, (x, y), (x+w, y), (84, 82, 82), max(1, U//220), cv2.LINE_AA); x += w+U//90
            y += U//45
        for b in range(6): im = PE.grade(foto(R, elige(M, b), 0, U*.36, U*.27), "bw"); pega(f, tira(im, r), W*r.random(), H*(b+.5)/6, .8)
        return f
    def tira(im, r):
        h, w = im.shape[:2]; a = np.zeros((h, w), np.uint8); c = max(3, h//12); pt = [(x, r.randint(0, c)) for x in range(0, w+1, max(4, w//40))]+[(w-r.randint(0, c), y) for y in range(0, h, max(4, h//12))]+[(x, h-r.randint(1, c)) for x in range(w, -1, -max(4, w//40))]; cv2.fillPoly(a, [np.array(pt)], 255, cv2.LINE_AA); return np.dstack([im, a])
    f = cache(("per", esc, W, H), mk); z = 1.03+.09*q; f = cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)); y = H*.5-(len(X[:3])-1)*U*.085
    for b, l in enumerate(X[:3]):
        e = expo((g-b*5+1)/6)
        if e <= 0: y += U*.17; continue
        def hz(l=l, b=b): t = T(R, l, U*(.11 if V else .125), "#17161a", "prensa", maxw=W*.84); h, w = t.shape[:2]; pa = papel(R, w+int(U*.09), int(h*1.06), "#e9e5da", .05, False); pega(pa, t, pa.shape[1]/2, pa.shape[0]*.5); return tira(pa, rnd("ti", l))
        c = cache(("tira", l, W, H), hz); s_ = np.dstack([np.zeros_like(c[..., :3]), cv2.GaussianBlur(c[..., 3], (0, 0), U*.01)]); s_, c = (cv2.warpAffine(v, cv2.getRotationMatrix2D((v.shape[1]/2, v.shape[0]/2), (-1.4, 1.1, -.6)[b], 1), (v.shape[1], v.shape[0])) for v in (s_, c)); pega(f, s_, W/2+U*.008, y+U*.012, .7*e, z); pega(f, c, W/2, y, e, (1.18-.18*e)*z*.97); y += U*.17
    return f
def documento(R, s, i, k):
    """Página muy cerca, texto serif; el resaltador cruza la frase clave y todo lo demás queda fuera de foco."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); X = X or ["…"]; px = U*(.085 if V else .1); f = papel(R, W, H, "#ecebea", .25); L = []
    for l in X: L += [" ".join(a) for a in renglones(R, l, px, "prensa", W*.86)]
    c = len(L)//2; lh = px*1.55; z = 1+.06*q; r = rnd("doc", s.get("esc", k)); im = f.copy()
    for b in range(-5, 6):
        y = H/2+b*lh
        if 0 <= c+b < len(L): continue
        x = W*.06
        while x < W: w = r.uniform(.4, 1.9)*px; cv2.rectangle(im, (int(x), int(y-px*.2)), (int(x+w), int(y+px*.18)), (150, 148, 148), -1); x += w+px*.3
    f = desenfoca(im, U*.014); e = io((g-4)/(n*.45)); col = hx(p.get("color", "#8fc9ee"))
    for b, l in enumerate(L):
        y = H/2+(b-c)*lh; t = T(R, l, px, "#1b1b1f" if b == c or len(L) < 3 else "#5a5a60", "prensa"); x = W*.07 if not V else W*.07
        if b == c or len(L) < 3: cv2.rectangle(f, (int(x), int(y-px*.55)), (int(x+t.shape[1]*cl(e*(1 if len(L) > 2 else len(L))-(0 if len(L) > 2 else b))), int(y+px*.6)), col, -1)
        pega(f, t, x, y, an="l")
    return cv2.warpAffine(f, np.float32([[z, 0, W*.3*(1-z)], [0, z, H/2*(1-z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

# ───────── datos y pantallas ─────────
def odometro(R, s, i, k):
    """Tambor mecánico: los dígitos giran con desenfoque vertical y frenan de izquierda a derecha."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); t = str((X or ["1969"])[min(len(X or [1])-1, s.get("j", 0) if s.get("jn", 1) > 1 else int(q*len(X or [1])))]); f = papel(R, W, H, "#8d8d90", .6)
    px = int(min(U*.42, W*.86/max(1, len(t))/.62)); cw = int(px*.66); ch = int(px*1.16); x = W/2-cw*(len(t)-1)/2; g0 = i if s.get("jn", 1) > 1 else g % max(1, n//max(1, len(X or [1]))); F = int(min(18, n*.45)); cv2.rectangle(f, (int(x-cw*.75), int(H/2-ch*.62)), (int(x+cw*(len(t)-.25)), int(H/2+ch*.62)), (26, 26, 28), -1)
    for b, c in enumerate(t):
        cel = papel(R, cw-6, ch, "#e9e8e6", .1, False); e = out(g0/max(1, F*(.5+.5*(b+1)/len(t))))
        if c.isdigit():
            v = int(c)-(1-e)*(12+4*b); a = math.floor(v); fr = v-a
            for z in (0, 1): d = T(R, (a+z) % 10, px*.86, "#151517", "condensada"); pega(cel, d, cw/2-3, ch/2+(z-fr)*ch)
            if e < .97: cel = cv2.blur(cel, (1, max(1, int((1-e)*ch*.5))))
        else: pega(cel, T(R, c, px*.86, "#151517", "condensada"), cw/2-3, ch/2)
        yy = np.abs(np.linspace(-1, 1, ch)); cel = (cel*(1-.55*yy**2.2)[:, None, None]).astype(np.uint8); x0, y0 = int(x+b*cw-cw/2+3), int(H/2-ch/2); X0 = max(0, x0); X1 = min(W, x0+cel.shape[1])
        if X1 > X0: f[y0:y0+ch, X0:X1] = cel[:, X0-x0:X1-x0]
    z = 1.02+.06*q; return cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H))
def dossier(R, s, i, k):
    """Expediente: persona o toma oscura con marcos de rastreo, etiquetas mono y ficha roja que se escriben solas."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = elige(M, s.get("j", 0)); z, dx, dy, rz = camara(s, i); f = cv2.convertScaleAbs(toma(R, m, g/R.fps, W, H, z, dx, dy), alpha=.68); r = rnd("dos", s.get("esc", k)); G = (120, 235, 120); th = max(1, U//540)
    for x in range(0, W, U//9): cv2.line(f, (x, 0), (x, H), (52, 56, 52), 1)
    for y in range(0, H, U//9): cv2.line(f, (0, y), (W, y), (52, 56, 52), 1)
    fx, fy = .5, .42; e = expo((g+1)/12); w = U*(.62-.12*e); a, b, c, d = int(W*fx-w/2), int(H*fy-w/2), int(W*fx+w/2), int(H*fy+w/2); L = int(w*.16)
    for x, y, u, v in ((a, b, 1, 1), (c, b, -1, 1), (a, d, 1, -1), (c, d, -1, -1)): cv2.line(f, (x, y), (x+u*L, y), (245, 245, 245), th*3, cv2.LINE_AA); cv2.line(f, (x, y), (x, y+v*L), (245, 245, 245), th*3, cv2.LINE_AA)
    lin = [f"> expediente_{r.randint(100, 999)}", f"x {r.random():.4f}  y {r.random():.4f}", "cotejando archivo…", "coincidencia 97 %"]; C = g*2.2; y = H*(.15 if V else .1)
    for l in lin:
        v = l[:max(0, int(C))]; C -= len(l)
        if v: pega(f, T(R, v, U*.026, "#78eb78", "mono"), W*.05, y, an="l")
        y += U*.042
    for b, m2 in enumerate(M[1:3]):
        st = 5+b*6; e = expo((g-st)/8)
        if g < st: continue
        w = U*.3; x, y = (W*(.2 if b else .8), H*(.68 if V else (.78 if b else .24))); pega(f, tarjeta(PE.grade(foto(R, m2, g/R.fps, w, w*.72), "bw"), int(U*.004), hx(mm(R)["acento"])), x, y, e, .7+.3*e)
    for b, l in enumerate(X[:3]):
        st = b*n*.22; e = expo((g-st+1)/6)
        if g < st: continue
        t = T(R, l.upper(), U*.07, "#ffffff", "sans", maxw=W*.8); w, h = t.shape[1]*1.06, t.shape[0]*.9; y = H*(.66 if V else .72)+b*U*.1; w_ = w*e; cv2.rectangle(f, (int(W/2-w_/2), int(y-h/2)), (int(W/2+w_/2), int(y+h/2)), hx(mm(R)["acento"]) if b == 1 else (10, 10, 12), -1); pega(f, t, W/2, y, cl(e*2-1))
    return f
def chat(R, s, i, k):
    """Mensajes que suben uno por uno: entran borrosos y se enfocan; el texto grande queda al otro lado."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = papel(R, W, H, None, .15); X = X or ["Mensaje nuevo"]; w = int(W*(.8 if V else .42)); h = int(U*.15); N = max(4, len(X)); d = n*.85/N; vis = int(g/d); x = W*(.5 if V else .3)
    for b in range(vis+1):
        e = expo((g-b*d+1)/9); y = H*(.62 if V else .72)-(vis-b+expo((g-vis*d+1)/9)-1)*h*1.18
        if y < -h: continue
        def mk(b=b):
            c = np.full((h, w, 3), 255, np.uint8); cv2.circle(c, (int(h*.5), h//2), int(h*.3), (92, 78, 66), -1, cv2.LINE_AA); cv2.circle(c, (int(h*.5), int(h*.43)), int(h*.11), (225, 220, 215), -1, cv2.LINE_AA); cv2.ellipse(c, (int(h*.5), int(h*.7)), (int(h*.19), int(h*.13)), 0, 180, 360, (225, 220, 215), -1, cv2.LINE_AA)
            pega(c, T(R, X[b % len(X)], h*.27, "#1a1a1d", "sans", maxw=w-h*1.3), h, h*.36, an="l"); pega(c, T(R, "ahora · mensaje %d" % (b+1), h*.19, "#8b8b92", "fina"), h, h*.68, an="l"); a = np.zeros((h, w), np.uint8); ra = int(h*.2); cv2.rectangle(a, (ra, 0), (w-ra, h), 255, -1); cv2.rectangle(a, (0, ra), (w, h-ra), 255, -1)
            for u in ((ra, ra), (w-ra, ra), (ra, h-ra), (w-ra, h-ra)): cv2.circle(a, u, ra, 255, -1, cv2.LINE_AA)
            t = tarjeta(c, rz=0); P = (t.shape[0]-h)//2; Q = (t.shape[1]-w)//2; z = t[..., 3]; z[P:P+h, Q:Q+w] = a; return t
        c = cache(("chat", b, tuple(X), W, H), mk)
        if e < .9: c = c.copy(); c[:] = desenfoca(c, (1-e)*U*.02)
        pega(f, c, x, y, e*min(1, max(.15, (y+h)/(H*.3))), .9+.1*e)
    return f
def terminal(R, s, i, k):
    """Texto mono con cursor sobre un piso de imágenes oscuras en perspectiva."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); S = int(max(W, H)*1.3); X = X or ["buscando…"]
    def mk():
        f = np.zeros((S, S, 3), np.uint8); c = S//4
        for b in range(16): f[b//4*c+4:(b//4+1)*c-4, b % 4*c+4:(b % 4+1)*c-4] = PE.grade(foto(R, elige(M, b), 0, c-8, c-8), "bw")
        return cv2.convertScaleAbs(f, alpha=.36)
    B = cache(("term", s.get("esc", k), W, H), mk); f = PE.warp(B, PE.quad(S, S, W, H, 1.5+.15*q, -.05+.1*q, 0, 12*q-6, 48, 14), W, H, cv2.BORDER_REFLECT_101); a = min(len(X)-1, int(q*len(X))); l = X[a]; t = g-a*n/len(X); v = l[:int(t*1.5)+1]; px = U*(.072 if V else .078)
    while len(l)*px*.6 > W*.88: px *= .94
    x = W/2-len(l)*px*.29; y = H*(.5+.06*math.sin(a*2)); pega(f, T(R, v+("_" if g//5 % 2 or len(v) < len(l) else ""), px, "#f1f1ee", "mono", brillo=.12), x, y, an="l"); cx, cy = W*(.62+.1*math.cos(q*5)), y+U*(.16+.05*math.sin(q*6)); c = U*.0028; pt = (np.float32([(0, 0), (0, 17), (4, 13), (7, 19), (9.5, 18), (7, 12), (12, 12)])*c+[cx, cy]).astype(np.int32); cv2.fillPoly(f, [pt], (245, 245, 245), cv2.LINE_AA); cv2.polylines(f, [pt], True, (0, 0, 0), max(1, U//600), cv2.LINE_AA); return f
def grafica(R, s, i, k):
    """Línea que se dibuja con brillo y punta viva; la cámara sigue la punta. p.baja invierte la tendencia."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); cla = p.get("fondo") in ("blanco",); f = fondo(R, "blanco" if cla else "negro", None, 0, W, H); r = rnd("gra", s.get("esc", k)); N = 64; y, v = [], 0
    for b in range(N): v += r.gauss(.012, .055); y.append(v+(b/N)**2.4*1.1)
    y = np.array(y); y = (y-y.min())/(np.ptp(y)+1e-6); y = 1-y if not p.get("baja") else y; G = U//8; col = p.get("color") or mm(R)["acento"]; bc = (205, 203, 202) if cla else (38, 36, 34)
    for x in range(0, W, G): cv2.line(f, (x, 0), (x, H), bc, 1)
    for a in range(0, H, G): cv2.line(f, (0, a), (W, a), bc, 1)
    e = io(q*1.12)*(N-1); a = int(e); P = np.stack([np.linspace(W*.06, W*.92, N), H*(.24 if V else .2)+y*H*(.42 if V else .56)], 1); L = P[:a+1].tolist()
    if a < N-1: L.append((P[a]+(P[a+1]-P[a])*(e-a)).tolist())
    L = np.array(L); I = L.astype(np.int32).reshape(-1, 1, 2); z = 1.18-.14*q; c = np.zeros_like(f); cv2.polylines(c, [I], False, hx(col), int(U*.012), cv2.LINE_AA)
    if cla: cv2.polylines(f, [I], False, hx(col), int(U*.009), cv2.LINE_AA)
    else: f = cv2.add(cv2.add(f, desenfoca(c, U*.02)), c)
    t = tuple(int(v) for v in L[-1]); cv2.circle(f, t, int(U*(.016+.005*math.sin(g*.5))), (255, 255, 255) if not cla else hx(col), -1, cv2.LINE_AA); f = cv2.warpAffine(f, np.float32([[z, 0, t[0]*(1-z)*.6+W*.2*(1-z)], [0, z, H/2*(1-z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if X: pila(R, f, X, q, W*(.5 if V else .3), H*(.72 if V else .3), U, col="#141416" if cla else "#ffffff", tam=.13, maxw=W*(.86 if V else .46))
    return f

# ───────── editorial, papel, objetos ─────────
def editorial(R, s, i, k):
    """Cartel: persona en trama B/N recortada, franjas del color de acento con palabras repetidas y título encima."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); ac = hx(mm(R)["acento"]); X = X or [mm(R)["marca"]]; cla = p.get("fondo") == "blanco"; f = papel(R, W, H, "#dedcd9" if cla else "#19191c", .35); m = next((x for x in M if x and x.get("mate")), None)
    b = cv2.addWeighted(trama(desenfoca(toma(R, elige(M, 1), 0, W, H, 1.1+.05*q), 2)), .16, f, .84, 0); f = b; e = expo((g+1)/10); wb = int(U*.2)
    for a, (y, an, d) in enumerate(((.16, -13, -1), (.86, -13, 1))):
        t = T(R, "  ".join([X[a % len(X)].upper()]*7), wb*.8, "#ffffff" if not cla else "#151517", "negra"); B = np.full((wb, W*2, 3), ac, np.uint8); x = -W*.3+d*q*W*.14-(1-e)*W*d; pega(B, t, x, wb*.5, an="l"); C = cv2.warpAffine(B, (M_ := cv2.getRotationMatrix2D((W, wb/2), an if not V else an*1.4, 1))+np.float32([[0, 0, -W/2], [0, 0, H*y-wb/2]]), (W, H)); A = cv2.warpAffine(np.full((wb, W*2), 255, np.uint8), M_+np.float32([[0, 0, -W/2], [0, 0, H*y-wb/2]]), (W, H)); f = mezcla(f, C, A)
    if m: f = recorta(R, f, m, g, (.92 if V else .98)+.05*q, 0, .1+(1-e)*.2, True)
    else: im = trama(foto(R, M[0], g/R.fps, W*(.8 if V else .5), H*(.4 if V else .62))); pega(f, tarjeta(im, int(U*.012), rz=-2), W/2, H/2, e, .9+.1*e)
    for a, l in enumerate(X[:2]):
        e = expo((g-4-a*n*.18)/7)
        if e > 0: r = T(R, l.upper(), U*.15, "#ffffff", "negra", sombra=.05, maxw=W*.7); w, h = r.shape[1]*1.05, r.shape[0]*.86; x, y = (W*(.5 if V else (.3, .7)[a]), H*((.62, .74)[a] if V else (.34, .7)[a])); cv2.rectangle(f, (int(x-w/2), int(y-h/2)), (int(x-w/2+w*e), int(y+h/2)), (12, 12, 14) if a == 0 else ac, -1); pega(f, r, x, y, cl(e*2-1))
    return f
def papel_silueta(R, s, i, k):
    """Papel claro, figura en alto contraste y tipografía mixta (chica + itálica enorme) que se arma por palabra."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); col = p.get("fondo"); rojo = col == "rojo"; f = fondo(R, col if col in ("rojo", "negro", "gris") else "blanco", None, 0, W, H); r = rnd("pap", s.get("esc", k), s.get("j", 0)); m = elige(M, s.get("j", 0)); osc = col in ("rojo", "negro"); e = expo((i+2)/9); z = (.78 if V else .92)*(1+.05*q); lado = r.choice((-1, 1)) if not V else 0
    if m.get("mate"):
        a = mate(R, {**m, "fijo": True}, 0, W, H, z, lado*.24, .2 if V else .08); c = cv2.cvtColor(toma(R, {**m, "fijo": True}, 0, W, H, z, lado*.24, .2 if V else .08, look=False), cv2.COLOR_BGR2GRAY); c = cv2.merge([cv2.convertScaleAbs(c, alpha=1.5, beta=-70)]*3); f = mezcla(f, c, cv2.convertScaleAbs(a, alpha=e))
    else:
        c = cv2.cvtColor(toma(R, m, i/R.fps, W, H, 1.02+.05*q, look=False), cv2.COLOR_BGR2GRAY); c = cv2.convertScaleAbs(c, alpha=1.9, beta=-70)
        def mk(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = ((xx/W-.5-lado*.2)/(.6 if V else .4))**2+((yy/H-(.72 if V else .55))/(.3 if V else .5))**2; return (np.clip(1.5-1.5*d, 0, 1)*255).astype(np.uint8)
        A = cache(("papm", W, H, lado), mk); c = cv2.max(c, 255-A); f = cv2.multiply(f, cv2.merge([c]*3), scale=1/255) if not osc else cv2.addWeighted(f, 1, cv2.merge([255-c]*3), -.8, 0)
    x, y = (W*.5, H*.32) if V else (W*(.5-lado*.22), H*.42); tc = "#ffffff" if osc else "#151517"
    if X: pila(R, f, X, q, x, y, U, est="italica" if len(X) > 1 or len(X[0]) < 12 else "sans", col=tc, tam=.14 if V else .15, acento=p.get("color"), maxw=W*(.86 if V else .48))
    return f
def objeto(R, s, i, k):
    """Objeto dibujado al centro del papel. p.objeto: cuaderno (se abre y deja ver el llamado), reloj, planeta, tarjeta."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); o = str(p.get("objeto") or p.get("obj") or "cuaderno").lower(); X = X or ["comenta"]
    if "planeta" in o or "tierra" in o:
        f = np.zeros((H, W, 3), np.uint8); r = rnd("est"); 
        for _ in range(170): x, y, b = r.randrange(W), r.randrange(H), r.randint(60, 230); cv2.circle(f, (int((x-W/2)*(1+.1*q)+W/2), int((y-H/2)*(1+.1*q)+H/2)), 1 if b < 190 else 2, (b, b, b), -1, cv2.LINE_AA)
        d = int(U*(.5-.32*io(q*1.4))); d = max(24, d); t = foto(R, M[0], 0, d*2, d*2); x, y = np.meshgrid(np.linspace(-1, 1, 2*d, dtype=np.float32), np.linspace(-1, 1, 2*d, dtype=np.float32)); a = np.clip((1-np.sqrt(x*x+y*y))*d*.7, 0, 1); l = np.clip(1.15-.75*(x*.6+y*.5+.35), .08, 1.2); im = np.clip(t*l[..., None], 0, 255).astype(np.uint8); pega(f, np.dstack([im, (a*255).astype(np.uint8)]), W/2, H*.42); pila(R, f, X, q, W/2, H*(.42 if V else .45)+U*.33, U, est="mono", tam=.06, maxw=W*.88); return f
    f = papel(R, W, H, None, .3); e = expo((g+1)/11)
    if "reloj" in o:
        d = int(U*.26*(.8+.2*e)); c = (W//2, int(H*.45)); cv2.circle(f, (c[0]+6, c[1]+12), d, (150, 148, 147), -1, cv2.LINE_AA); f = desenfoca(f, U*.008); cv2.circle(f, c, d, (28, 28, 30), -1, cv2.LINE_AA); cv2.circle(f, c, int(d*.92), (240, 241, 243), -1, cv2.LINE_AA)
        for a in range(60): u = math.radians(a*6); l = .8 if a % 5 == 0 else .87; cv2.line(f, tuple(int(c[z]+(math.cos, math.sin)[z](u)*d*l) for z in (0, 1)), tuple(int(c[z]+(math.cos, math.sin)[z](u)*d*.9) for z in (0, 1)), (40, 40, 44), max(1, int(U*(.005 if a % 5 == 0 else .002))), cv2.LINE_AA)
        for a, l, w in ((-90+q*330, .5, .012), (-90+q*3960, .76, .007)): u = math.radians(a); cv2.line(f, c, (int(c[0]+math.cos(u)*d*l), int(c[1]+math.sin(u)*d*l)), (25, 25, 28), max(2, int(U*w)), cv2.LINE_AA)
        cv2.circle(f, c, int(U*.012), hx(mm(R)["acento"]), -1, cv2.LINE_AA); pila(R, f, X, q, W/2, H*.45+U*.38, U, col="#151517", tam=.09, maxw=W*.86); return f
    w, h = int(U*.42), int(U*.56); ab = io((q-.3)/.3); z = 1+.9*io((q-.55)/.3); cx, cy = W/2+w*.0*ab, H*.5
    pg = papel(R, w, h, "#f0e6d2", .12, False); 
    if ab > .1: pila(R, pg_ := pg.copy(), X, cl((q-.45)/.4), w/2, h*.42, w, col="#1c1a18", tam=.19, maxw=w*.86); pg = pg_
    c = tarjeta(pg, rz=0); pega(f, c, cx, cy+(1-e)*H*.3, 1, z)
    def tapa(): t = papel(R, w, h, mm(R)["acento"], .3, False); b = int(w*.12); cv2.rectangle(t, (b, int(h*.28)), (w-b, int(h*.55)), (235, 240, 243), -1); pega(t, T(R, X[0].upper(), h*.12, "#17171a", "negra", maxw=w*.68), w/2, h*.415); pega(t, T(R, mm(R)["marca"], h*.04, "#ffffff", "sans"), w/2, h*.88); return t
    if ab <= 1:
        t = cache(("tapa", X[0], w, h), tapa) if ab < .5 else papel(R, w, h, "#e6dcc8", .2, False); a = ab*math.pi*.98; x0 = cx-w*z/2; ww = math.cos(a)*w*z; sk = math.sin(a)*h*z*.12; y0 = cy-h*z/2+(1-e)*H*.3; Q = np.float32([[x0, y0], [x0+ww, y0-sk], [x0+ww, y0+h*z+sk], [x0, y0+h*z]]); M_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), Q)
        if abs(ww) > 3: f = mezcla(f, cv2.convertScaleAbs(cv2.warpPerspective(t, M_, (W, H)), alpha=1-.35*math.sin(a)), cv2.warpPerspective(np.full((h, w), 255, np.uint8), M_, (W, H)))
    for b in range(9): y = int(cy-h*z/2+(1-e)*H*.3+h*z*(b+.7)/9.4); x = int(cx-w*z/2); cv2.ellipse(f, (x, y), (int(w*.045*z), int(w*.022*z)), 0, 0, 360, (45, 45, 50), max(2, int(U*.004*z)), cv2.LINE_AA)
    return f
def titulo_cine(R, s, i, k):
    """Rótulo de película: toma muy oscura, título con resplandor que titila al entrar y luego respira."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); z, dx, dy, rz = camara(s, i); f = cv2.convertScaleAbs(toma(R, elige(M, s.get("j", 0)), i/R.fps, W, H, z*1.03, dx, dy), alpha=.5); l = 1 if g > 9 else (.2, .9, .1, .6, 1, .3, 1, .7, 1, 1)[g]; X = X or [""]; est = p.get("fuente") if p.get("fuente") in ("serif", "condensada", "mono") else "condensada"; y = H*.5-(len(X)-1)*U*.1
    for b, x in enumerate(X[:3]): r = T(R, x.upper() if est != "serif" else x, U*(.23 if est != "mono" else .1), p.get("color", "#f4efe4"), est, brillo=.035, maxw=W*(.88 if V else .74)); pega(f, r, W/2, y, l, 1+.05*q); y += r.shape[0]*.62
    return cv2.addWeighted(f, 1, desenfoca(f, U*.03), .1, 0)
def logo(R, s, i, k):
    """Cierre: tres barras cruzan el cuadro, frenan y arman la marca; el nombre se abre desde el centro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = mm(R); cla = p.get("fondo") == "blanco"; f = papel(R, W, H, None if cla else "#060607", .3, cla); e = expo((g-2)/14); col = (25, 25, 28) if cla else (245, 245, 245); cy = H*.46; ov = f.copy()
    for b, (dx, dy, an) in enumerate(((-1, -1.1, 0), (1, -.7, 0), (.2, 1.3, 0))):
        x, y = W/2+(b-1)*U*.062+dx*(1-e)*W*.7, cy+(1-b)*U*.0+dy*(1-e)*H*.7; h, w = U*(.09+.025*b), U*.021*(1+3*(1-e)); h *= 1+3*(1-e); a = math.radians(24+(1-e)*50*(b-1)); u, v = np.float32([math.sin(a), -math.cos(a)]), np.float32([math.cos(a), math.sin(a)]); P = np.float32([-u*h/2-v*w/2, -u*h/2+v*w/2, u*h/2+v*w/2, u*h/2-v*w/2])+[x, y]; cv2.fillConvexPoly(ov, P.astype(np.int32), hx(m["acento"]) if b == 2 else col, cv2.LINE_AA)
    f = ov; t = (g-12)/12
    if t > 0: r = T(R, X[0] if X else m["marca"], U*.05, "#19191c" if cla else "#f4f4f4", "sans", maxw=W*.8); a = out(t); w = int(r.shape[1]*a/2); c = r.shape[1]//2; pega(f, r[:, max(0, c-w):c+w+1], W/2, cy+U*.14, a)
    return f
def negro(R, s, i, k): return np.zeros((R.H, R.W, 3), np.uint8)

SHOTS = {"mm_metraje": metraje, "mm_retrato": metraje, "mm_rafaga": rafaga, "mm_lateral": lateral, "mm_palabra": palabra, "mm_titulo_detras": titulo_detras, "mm_tarjeta_blanca": tarjeta_txt, "mm_tarjeta_negra": tarjeta_txt, "mm_frase_foto": frase_foto, "mm_fotos_flotantes": fotos_flotantes,
         "mm_ventana": ventana, "mm_ventana_vertical": ventana, "mm_panel": panel, "mm_muro": muro, "mm_tablero": tablero, "mm_periodicos": periodicos, "mm_documento": documento, "mm_odometro": odometro, "mm_dossier": dossier, "mm_chat": chat, "mm_terminal": terminal, "mm_grafica": grafica,
         "mm_editorial": editorial, "mm_papel": papel_silueta, "mm_objeto": objeto, "mm_titulo_cine": titulo_cine, "mm_logo": logo, "mm_negro": negro}

# ───────── transiciones medidas ─────────
def t_latigo(A, B, i, n, p, seed):
    """Barrido con desenfoque: sale la toma A y entra B en la misma dirección. 5–7 cuadros."""
    q = (i+1)/(n+1); H, W = B.shape[:2]; v = p.get("eje", "x") == "y"; d = p.get("dir", 1 if seed % 2 else -1); e = io(q); L = H if v else W; o = int(-d*e*L); X = np.zeros_like(B)
    for im, off in ((A, o), (B, o+d*L)):
        M = np.float32([[1, 0, 0 if v else off], [0, 1, off if v else 0]]); X = cv2.max(X, cv2.warpAffine(im, M, (W, H)))
    return PE.dir_blur(X, max(2, L*.22*math.sin(math.pi*q)), 90 if v else 0)
def t_empuje(A, B, i, n, p, seed):
    """Zoom que atraviesa: A crece y se desenfoca, B llega desde 0.8× y asienta."""
    q = (i+1)/(n+1); H, W = B.shape[:2]
    if q < .45: z = 1+q*1.6; f = cv2.warpAffine(A, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)); return PE.zoom_blur(f, .32*q/.45, 6)
    e = out((q-.45)/.55); z = 1.35-.35*e; f = cv2.warpAffine(B, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)); return PE.zoom_blur(f, .28*(1-e), 6)
def t_estrobo(A, B, i, n, p, seed):
    """Negativo de alto contraste de la toma que entra, luego blanco roto y toma limpia."""
    return 255-cv2.convertScaleAbs(cv2.cvtColor(cv2.cvtColor(B, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), alpha=1.8, beta=-60) if i % 2 == 0 else cv2.convertScaleAbs(B, alpha=1.6, beta=40)
def t_canales(A, B, i, n, p, seed):
    """Canales separados que se cierran sobre la toma que entra."""
    d = int(B.shape[1]*.03*(1-(i+1)/(n+1))); M = lambda x: np.float32([[1, 0, x], [0, 1, 0]]); W, H = B.shape[1], B.shape[0]; b, g, r = cv2.split(B); return cv2.merge([cv2.warpAffine(b, M(d), (W, H), borderMode=cv2.BORDER_REPLICATE), g, cv2.warpAffine(r, M(-d), (W, H), borderMode=cv2.BORDER_REPLICATE)])
TRANS = {"mm_latigo": t_latigo, "mm_empuje": t_empuje, "mm_estrobo": t_estrobo, "mm_canales": t_canales}
