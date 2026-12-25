"""Láminas y tomas compuestas por capas para el hipercorte editorial (grupo mmc; medido en 9 videos de referencia).

Un solo sistema de capas sirve a casi todo: fondo → adornos (p.deco) → bloques de texto (p.bl) → adornos al frente ("enc": 1) → parches.
Unidades: x, y son el desvío desde el centro en lados cortos (U); tamaños también en U; tiempos en segundos desde el inicio de la escena.
  p.nat    "v" | "h": formato en que se midió; en el otro se recoloca solo (p.alt = {sx, sy, k} lo ajusta a mano)
  p.fondo  blanco · puro · sucio · lienzo · gris · negro · trama · tela · puntos · #hex · toma · borroso
  p.bl     bloques: {x, y, al: c|i|d, l: [[estilo, tamaño, desvío, color], …], t: [entra, termina], fin}; toman los renglones de «textos» en orden
           estilos: s sans · n negra · f fina · i itálica negrita · c serif cursiva · S serif · k condensada · m mono · g gris con trama y halo · h halo · e contorno
  p.cam    viaje de cámara [[segundo, x, y, zoom], …] con frenado; p.parches [[segundo, x, y, ancho, alto, "inv"|"blanco"], …] duran 2 cuadros
"""
import cv2, math, os, numpy as np
from PIL import ImageFont
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(os.path.dirname(HERE), "fonts")
_LISTO = False
def _imp():
    """Trae los helpers de la escena general (se carga antes en orden alfabético)."""
    global _LISTO
    if _LISTO: return
    G = PE.PLUGIN_SHOTS["mm_metraje"].__globals__
    for k in ("mm", "cl", "out", "expo", "io", "hx", "rnd", "T", "TRK", "desenfoca", "toma", "mate", "mezcla", "papel", "tarjeta", "foto", "base", "elige", "camara", "ancho", "trama", "fuente", "hoja_papel", "_marco"): globals()[k] = G[k]
    _LISTO = True
def escena(fn):
    def w(R, s, i, k): _imp(); return fn(R, s, i, k)
    w.__doc__ = fn.__doc__; w.__name__ = fn.__name__; return w
def pega(f, r, x, y, a=1., s=1., an="c"):
    """Pegado en enteros (misma geometría que el blit del motor, 4–6 veces más rápido con piezas grandes)."""
    if a <= 0: return
    if an == "r": x -= r.shape[1]*s; an = "l"
    if s != 1.: r = cv2.resize(r, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR if s > 1 else cv2.INTER_AREA)
    h, w = r.shape[:2]; H, W = f.shape[:2]; x0 = int(round(x-w/2)) if an == "c" else int(round(x)); y0 = int(round(y-h/2)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
    if X1 <= X0 or Y1 <= Y0: return
    q = r[Y0-y0:Y1-y0, X0-x0:X1-x0]; m = q[..., 3] if a >= .999 else cv2.convertScaleAbs(q[..., 3], alpha=float(a)); A = cv2.merge([m]*3); z = f[Y0:Y1, X0:X1]; z[:] = cv2.add(cv2.multiply(q[..., :3], A, scale=1/255), cv2.multiply(z, 255-A, scale=1/255))
_CC = {}
_PESO = [0]
def cache(k, fn, tope=0):
    """Guarda lo quieto con tope de memoria (220 MB): al pasarse suelta lo más viejo."""
    if k in _CC: return _CC[k]
    v = _CC[k] = fn(); p = lambda v: sum(a.nbytes for a in (v if isinstance(v, (tuple, list)) else (v,)) if isinstance(a, np.ndarray)); _PESO[0] += p(v)
    while _PESO[0] > 220e6 and len(_CC) > 1: _PESO[0] -= p(_CC.pop(next(iter(_CC))))
    return v

# ───────── letra ─────────
EST = {"s": ("Inter-var.ttf", 700, -.06), "n": ("Inter-var.ttf", 800, -.065), "f": ("Inter-var.ttf", 500, -.05), "l": ("Inter-var.ttf", 400, -.07), "i": ("Inter-Italic-var.ttf", 800, -.06), "c": ("InstrumentSerif-Italic.ttf", 0, -.045), "S": ("InstrumentSerif-Regular.ttf", 0, -.045),
       "k": ("ce/Anton-Regular.ttf", 0, -.005), "m": (None, 0, -.02), "g": ("Inter-var.ttf", 700, -.05), "h": ("Inter-var.ttf", 600, -.05), "e": ("Inter-Italic-var.ttf", 800, -.05), "o": ("Inter-var.ttf", 800, -.065), "a": ("GochiHand-Regular.ttf", 0, .0), "p": ("PTSerif-Bold.ttf", 0, -.02)}
def letra(est, px):
    a, w, _ = EST[est]; key = "mmc:"+est
    if (key, px) not in PE._font_cache:
        f = ImageFont.truetype(os.path.join(FD, a) if a else PE.fsis("DejaVuSansMono.ttf"), px)
        if w: f.set_variation_by_axes([32 if px >= 32 else 14, w])
        PE._font_cache[(key, px)] = f
    return key
_AV = {}
def _es(t, est): return t.replace(' ', ' \u2009') if est in 'snifhlgo' else t      # el interletrado cerrado se come los espacios
def avance(t, est, px):
    t = _es(t, est)
    a = 0.
    for c in t:
        if (est, c) not in _AV: letra(est, 60); _AV[(est, c)] = PE._font_cache[("mmc:"+est, 60)].getlength(c)+EST[est][2]*60
        a += _AV[(est, c)]
    return a*px/60
def tx(t, est, px, col="#ffffff", sombra=0., brillo=0.):
    px = max(7, int(px)); key = letra(est, px); t = _es(t, est)
    if len(PE._text_cache) > 700: PE._text_cache.clear()      # los textos que crecen con la cámara no deben llenar la memoria
    if col == "grad":
        def gr(): r = PE.text_rgba(t, px, key, "#808080", EST[est][2]).copy(); h = r.shape[0]; r[..., :3] = np.clip(np.linspace(-.25, 1.15, h), 0, 1)[:, None, None]*165+34; return r
        return cache(("gr", t, est, px), gr, 400)
    if est == "c":      # la itálica del estilo pesa más que el archivo
        def ne_(): r = PE.text_rgba(t, px, key, col, EST[est][2], sombra, brillo).copy(); k = max(1, int(round(px*.013))); a = r[..., 3].copy(); r[:, k:, 3] = np.maximum(a[:, k:], a[:, :-k]); r[..., :3] = hx(col); return r
        return cache(("cn", t, px, col), ne_, 400)
    if est == "o": return PE.text_rgba(t, px, key, col, EST[est][2], .1)
    if est not in "geh": return PE.text_rgba(t, px, key, col, EST[est][2], sombra, brillo)
    def mk():
        if est == "h": return PE.text_rgba(t, px, key, col, EST[est][2], 0, .16)
        r = PE.text_rgba(t, px, key, col, EST[est][2], .12 if est == "g" else 0).copy(); h, w = r.shape[:2]
        if est == "g":      # gris con trama de renglones y halo difuso
            m = PE.text_rgba(t, px, key, col, EST[est][2], 0); d = (r.shape[0]-m.shape[0])//2; a = np.zeros((h, w), np.float32); a[d:d+m.shape[0], d:d+m.shape[1]] = m[..., 3]/255.
            per = max(3, px//22); ln = np.where((np.arange(h)//max(1, per//2)) % 2 == 0, 1., .72)[:, None]; h_ = cv2.GaussianBlur(a, (0, 0), px*.11); r[..., :3] = hx(col); r[..., 3] = np.clip((a*ln*.92+h_*.5*(1-a))*255, 0, 255)
        else:               # solo el contorno
            a = r[..., 3]; g = cv2.dilate(a, np.ones((3, 3), np.uint8)); r[..., :3] = hx(col); r[..., 3] = cv2.subtract(g, cv2.erode(a, np.ones((3, 3), np.uint8)))
        return r
    return cache(("tx", t, est, px, col), mk, 400)
OSC = "#151517"

# ───────── contexto ─────────
class Ctx:
    def __init__(c, R, s, i):
        c.R, c.s, c.i = R, s, i; c.W, c.H, c.U, c.V, c.g, c.n, c.q, c.M, c.X, c.p = base(R, s, i); c.fps = R.fps; c.t = c.g/R.fps; c.d = c.n/R.fps; c.j = s.get("j", 0); c.jn = s.get("jn", 1); c.esc = s.get("esc", 0)
        nv = c.p.get("nat", "v") == "v"; a = c.p.get("alt") or {}; same = nv == c.V; c.igual = same
        c.sx, c.sy, c.k = (1, 1, 1) if same else (a.get("sx", 1.45), a.get("sy", .56), a.get("k", .74)) if nv else (a.get("sx", .55), a.get("sy", 1.45), a.get("k", .82))
        c.kw = 1 if same else a.get("kw", c.k)
        c.cx = c.cy = 0.; c.z = 1.; c.vel = (0, 0); K = c.p.get("cam")
        if K:
            c.cx, c.cy, c.z = c.via(K, c.t); b = c.via(K, c.t-1/c.fps); c.vel = ((c.cx-b[0])*c.sx*c.U*c.z, (c.cy-b[1])*c.sy*c.U*c.z)
        e = c.p.get("zoom")
        if e: c.z *= e[0]+(e[1]-e[0])*(out(c.q) if c.p.get("frena") else c.q)
    def via(c, K, t):
        a = K[0]
        for b in K[1:]:
            if t < b[0]: q = (t-a[0])/max(.01, b[0]-a[0]); e = expo(q) if len(b) < 5 else (io(q) if b[4] == "io" else q); return [a[u]+(b[u]-a[u])*e for u in (1, 2, 3)]
            a = b
        return a[1:4]
    def P(c, x, y): return c.W/2+(x-c.cx)*c.sx*c.U*c.z, c.H/2+(y-c.cy)*c.sy*c.U*c.z
    def S(c, v): return v*c.U*c.k*c.z
    def m(c, a): return c.M[int(a) % len(c.M)]
    def ent(c, d, dur=8): return expo(((c.t-d.get("t", 0))*c.fps+1)/dur)
    def viva(c, d):
        """¿Se ve ahora? t/fin en segundos, js = cortes en los que aparece, ve = patrón de cuadros [prende, apaga, …]."""
        if c.t < d.get("t", 0)-1e-6 or c.t >= d.get("fin", 1e9): return False
        if "js" in d and c.j not in d["js"]: return False
        if "ve" in d:
            g = int(round((c.t-d.get("t", 0))*c.fps)); on = True
            for v in d["ve"]:
                if g < v: return on
                g -= v; on = not on
            return on
        return True

# ───────── fondos ─────────
def lienzo(W, H, tipo):
    """Papeles y negros del estilo: sucio (dobleces y motas), lienzo (gris con grano), blanco (renglones tenues), trama (negro con puntos), tela (moiré), puntos (retícula)."""
    def mk():
        r = np.random.default_rng(11); U = min(W, H); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/1.414, 0, 1)
        if tipo in ("sucio", "lienzo", "blanco", "gris", "cuadricula"):
            col = {"sucio": (243, 243, 244), "lienzo": (234, 231, 232), "blanco": (247, 243, 246), "gris": (240, 238, 238), "cuadricula": (240, 240, 240)}[tipo]; f = np.ones((H, W, 3), np.float32)*col
            n = cv2.resize(r.normal(0, 1, (H//2+1, W//2+1)).astype(np.float32), (W, H)); b = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//16+1, W//16+1)).astype(np.float32), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)
            if tipo == "blanco": f *= (1-.018*((np.arange(H)//max(2, U//180)) % 2))[:, None, None]
            elif tipo == "gris": f *= (1.02-.36*np.clip((d-.16)/.8, 0, 1)**1.6)[..., None]; f += n[..., None]*1.5
            else: f += n[..., None]*3.4+b[..., None]*(16 if tipo == "sucio" else 12); f *= (1.01-.05*d**2)[..., None]
            f = np.clip(f, 0, 255).astype(np.uint8)
            if tipo == "cuadricula":
                for G, c in ((U//24, (226, 224, 222)), (U//6, (206, 203, 200))):
                    for x in range(0, W, G): cv2.line(f, (x, 0), (x, H), c, 1)
                    for y in range(0, H, G): cv2.line(f, (0, y), (W, y), c, 1)
            if tipo == "sucio":
                for _ in range(130):
                    x, y = (int(W/2+r.normal(0, W*.012)), int(r.uniform(.08, .95)*H)) if r.random() < .55 else (int(r.integers(W)), int(H*.5+r.normal(0, H*.006))) if r.random() < .5 else (int(r.integers(W)), int(r.integers(H))); v = int(r.integers(110, 215)); cv2.ellipse(f, (x, y), (int(r.integers(1, 4)), int(r.integers(1, 3))), int(r.integers(180)), 0, 360, (v, v, v), -1, cv2.LINE_AA)
                cv2.line(f, (W//2, int(H*.68)), (W//2+1, int(H*.77)), (70, 70, 72), max(1, U//360), cv2.LINE_AA); cv2.line(f, (0, H//2), (W, H//2), (222, 222, 224), 1); cv2.line(f, (W//2, 0), (W//2, H), (228, 228, 230), 1)
            return f
        if tipo == "tela":
            m = np.sin(xx*1.9+4*np.sin(yy/U*9))*np.sin(yy*1.7+3*np.sin(xx/U*7)); f = 34+m*7-14*d; return np.clip(cv2.merge([f+2, f, f]), 0, 255).astype(np.uint8)
        f = np.ones((H, W, 3), np.float32)*(9, 8, 9); f += r.normal(0, 2.2, (H, W, 1))
        if tipo == "trama": P = max(3, U//140); m = ((np.sin(xx*math.pi/P)*np.sin(yy*math.pi/P)) > .2)*np.clip(1-yy/(H*.45), 0, 1)**1.3; f += m[..., None]*np.array((22, 26, 34), np.float32)+(np.clip(1-yy/(H*.6), 0, 1)**2)[..., None]*np.array((10, 12, 18), np.float32)
        f = np.clip(f, 0, 255).astype(np.uint8)
        if tipo == "puntos":
            for x in range(U//30, W, U//13):
                for y in range(U//30, H, U//13): cv2.circle(f, (x, y), max(1, U//500), (74, 72, 72), -1, cv2.LINE_AA)
        return f
    return cache(("lz", W, H, tipo), mk)
def negativo(f, a=1., b=0): return 255-cv2.convertScaleAbs(f, alpha=a, beta=b)
def pixela(f, n=14, sat=1.):
    H, W = f.shape[:2]; c = max(4, max(W, H)//(n*2)); q = cv2.resize(f, (max(1, W//c), max(1, H//c)), interpolation=cv2.INTER_AREA)
    if sat != 1: h = cv2.cvtColor(q, cv2.COLOR_BGR2HSV).astype(np.int32); h[..., 1] = np.clip(h[..., 1]*sat+70, 0, 255); h[..., 2] = np.clip(h[..., 2]*1.25+20, 0, 255); q = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)
def solar(f):
    """Curva solarizada: negativo de croma con luces hundidas (el cuadro raro antes del blanco)."""
    L = np.arange(256, dtype=np.float32)/255; c = np.clip(np.abs(np.sin(L*math.pi*1.15))*.75, 0, 1); g = cv2.LUT(f, (c*255).astype(np.uint8)); return cv2.addWeighted(g, .75, cv2.transform(255-f, np.float32([[.2, .6, .1], [.1, .5, .3], [.3, .4, .1]])), .3, 0)
def blanco_lineas(W, H, con=True):
    f = np.full((H, W, 3), 255, np.uint8)
    if con: y = int(H*.27); cv2.line(f, (int(W*.12), y), (int(W*.37), y), (20, 20, 20), max(1, H//500)); cv2.line(f, (int(W*.54), y-2), (int(W*.97), y-2), (20, 20, 20), max(2, H//320))
    return f
def puntua(f, modo):
    H, W = f.shape[:2]
    if modo == "blanco": return blanco_lineas(W, H, False)
    if modo == "inv": return 255-f
    if modo == "lineas": return blanco_lineas(W, H)
    if modo == "solar": return solar(f)
    if modo == "pix": return pixela(f, 9, 1.7)
    if modo == "negv": return cv2.blur(negativo(f), (1, max(3, H//9)))
    if modo == "neg": return cv2.convertScaleAbs(cv2.addWeighted(negativo(f), .8, desenfoca(negativo(f), H*.01), .2, 0), alpha=.92, beta=18)
    if modo == "termico": return cv2.applyColorMap(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLORMAP_JET)
    if modo == "rojo": return PE.grade(cv2.convertScaleAbs(f, alpha=1.5), {"stops": [[0, "#0a0000"], [.45, "#e01010"], [1, "#fff2f0"]], "mix": 1})
    return f
def orilla(f, a=1.):
    """Bordes fuera de foco y apagados: la óptica común de los videos de cine."""
    H, W = f.shape[:2]
    def mk(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx-W/2)/(W*.56))**2+((yy-H/2)/(H*.56))**2); return (np.clip((d-.62)/.5, 0, 1)*255).astype(np.uint8)
    return mezcla(f, cv2.convertScaleAbs(desenfoca(f, min(W, H)*.012), alpha=1-.28*a), cache(("ori", W, H), mk))
def plano(c, jj=None, s=1.):
    """Toma del corte j con su cámara, color medido (p.looks), orden de tomas (p.ord), recuadro (p.ven) y puntuación (p.punt)."""
    p, j = c.p, c.j if jj is None else jj; o = p.get("ord"); m = dict(c.m(o[j % len(o)] if o else j)); lk = (p.get("looks") or {}).get(str(j), p.get("look")); W, H = c.W, c.H
    if lk: m["look"] = lk
    z, dx, dy, rz = camara(c.s, c.i); q_ = rnd('sal', c.esc, j) if p.get('salto') else None; z, dx = (z*q_.uniform(1.05, 1.7), dx+q_.uniform(-.12, .12)) if q_ else (z, dx); v = (p.get("ven") or {}).get(str(j)) or p.get("vent"); t = c.i/c.fps if not p.get("sigue") else c.t
    if v:
        w, h = (v[0]*W, v[1]*H) if c.igual or not c.V else (min(.92, v[0]*1.25)*W, v[1]*H*.55); f = lienzo(W, H, p.get("tras", "negro")).copy() if p.get("tras") != "borroso" else cv2.convertScaleAbs(desenfoca(toma(c.R, m, t, W, H, 1.25), H*.03), alpha=.55); e = 1+.03*c.i/max(1, c.s["dur"])
        im = foto(c.R, m, t, w, h, z*s); y = H/2+(v[2] if len(v) > 2 else 0)*H
        if p.get("curva"): im = comba(im, .06)
        pega(f, im if im.shape[2] == 4 else tarjeta(im, int(p.get("marco", 0)*c.U), hx(p.get("mcol", "#e8e6e2")), 0, False), W/2, y, 1, e)
    else: f = toma(c.R, m, t, W, H, z*s, dx, dy, rz)
    if p.get("duo"): f = PE.grade(f, {"stops": [(0, p["duo"][0]), (1, p["duo"][1])], "mix": 1})
    if p.get("bn"): f = cv2.convertScaleAbs(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), alpha=1.25, beta=-14) if p["bn"] == 1 else trama(cv2.convertScaleAbs(f, alpha=1.5, beta=-40))
    a = p.get("alfa", 1); L = p.get("luz")
    if L: a *= L[min(j, len(L)-1)]
    if p.get("enciende"): a *= cl((c.t-p["enciende"][0]+.03)/p["enciende"][1])**1.6
    if p.get("neg0"): f = 255-f
    if a != 1: f = cv2.convertScaleAbs(f, alpha=a)
    if p.get("barre"): f = cv2.blur(f, (1, max(3, int(H*p["barre"])))) if c.i < 3 or p["barre"] > .1 else f
    if p.get("barrex"): f = cv2.blur(f, (max(3, int(W*p["barrex"])), 1))
    if p.get("trama"): f = cv2.addWeighted(f, 1, cache(("tr3", W, H), lambda: cv2.merge([np.uint8(((np.indices((H, W)).sum(0) % max(4, min(W, H)//130)) < max(2, min(W, H)//260))*26)]*3)), 1, -8)
    if p.get("orilla"): f = orilla(f)
    u = (p.get("punt") or {}).get(str(j)); return puntua(f, u) if u else f
def comba(im, k=.05, dentro=False):
    """Pantalla de tubo: orillas curvas. Devuelve BGRA."""
    h, w = im.shape[:2]
    def mk():
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx/w*2-1, yy/h*2-1; g = -1 if dentro else 1; a = u*(1+k*g*v*v)/(1 if g > 0 else 1-k); b = v*(1+k*1.6*g*u*u)/(1 if g > 0 else 1-k*1.6); al = np.clip((1-np.maximum(np.abs(a), np.abs(b)))*min(w, h)*.35, 0, 1); return ((a+1)/2*w).astype(np.float32), ((b+1)/2*h).astype(np.float32), (al*255).astype(np.uint8)
    mx, my, al = cache(("comba", w, h, k, dentro), mk); return np.dstack([cv2.remap(im[..., :3], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), al])
def pon_fondo(c):
    f = c.p.get("fondo", "blanco"); W, H = c.W, c.H
    F = c.p.get("fondos")
    if F: f = F[min(c.j, len(F)-1)]
    if f in ("sucio", "lienzo", "blanco", "gris", "cuadricula", "trama", "tela", "puntos", "negro"): b = lienzo(W, H, f).copy()
    elif f == "puro": b = np.full((H, W, 3), 255, np.uint8)
    elif f == "toma": b = plano(c)
    elif f == "borroso": b = cv2.convertScaleAbs(desenfoca(toma(c.R, c.m(c.j), c.t, W, H, 1.25), H*.03), alpha=.6)
    elif f == "rojo": b = cache(("rojo", W, H), lambda: np.clip(lienzo(W, H, "lienzo").astype(np.float32)*np.array(hx("#d6151a"), np.float32)/232, 0, 255).astype(np.uint8)).copy()
    else: b = cache(("col", W, H, f), lambda: papel(c.R, W, H, f, .015, False)).copy()
    return b
def es_claro(f, x, y, w, h):
    H, W = f.shape[:2]; r = f[max(0, int(y-h/2)):max(1, min(H, int(y+h/2))), max(0, int(x-w/2)):max(1, min(W, int(x+w/2)))]; return r.size > 0 and r[::6, ::6].mean() > 138

# ───────── texto ─────────
def bloque(c, f, b, L):
    """Renglones pegados y escalonados; cada palabra entra gris y borrosa y asienta en 4 cuadros."""
    t0, t1 = (b.get("t") or [0, c.d*.6]); tf = b.get("fin", 1e9)
    if c.t < t0 or c.t >= tf or not c.viva({k: v for k, v in b.items() if k in ("js", "ve")}): return
    x, y = c.P(b.get("x", 0), b.get("y", 0)); al = b.get("al", "c"); S = []; tot = 0; kk = c.k**.35*c.z*b.get("s", 1)
    for (est, tam, *ex), txt in zip(b["l"], L):
        px = tam*c.U*kk; w = avance(txt, est, px); mx = c.W*b.get("mw", .88)
        if w > mx and not b.get("sale"): px *= mx/w; w = mx
        S.append([txt, est, px, w, (ex[0] if ex else 0)*c.U*kk, ex[1] if len(ex) > 1 and ex[1] else None]); tot += len(txt.split())
    ne = b.get("ne", .86); hs = [v[2]*ne for v in S]; y -= sum(hs)/2; vis = (c.t-t0)/max(.05, t1-t0)*tot; k = 0; cr = 1
    if b.get("crece"): cr = b["crece"][0]+(b["crece"][1]-b["crece"][0])*cl((c.t-t0)/max(.1, min(tf, c.d)-t0))
    osc0 = b.get("col")
    # que ningún renglón se salga del cuadro
    if not b.get("sale") and not c.p.get("cam"):
        iz = min(x+v[4]-(v[3]/2 if al == "c" else v[3] if al == "d" else 0) for v in S); de = max(x+v[4]+(v[3]/2 if al == "c" else 0 if al == "d" else v[3]) for v in S); m = c.W*.06; x += max(0, m-iz)-max(0, de-(c.W-m)) if de-iz < c.W-2*m else c.W/2-(iz+de)/2
    if osc0 is None: osc0 = OSC if es_claro(f, x, y+sum(hs)/2, max(v[3] for v in S), sum(hs)) else "#ffffff"
    for (txt, est, px, w, dx, col), h in zip(S, hs):
        co = {"g": "#8a888c"}.get(est) if not col and est == "g" else col or osc0; xx = x+dx-(w/2 if al == "c" else w if al == "d" else 0); ac = 0
        for wd in txt.split():
            a = vis-k; k += 1; adv = avance(wd+" ", est, px)
            if a > 0:
                e = 1 if b.get("seco") else cl(a*max(1, (t1-t0)*c.fps/max(1, tot))/4+.3); r = tx(wd, est, px, co, brillo=.0, sombra=.05 if co == "#ffffff" and est in "sni" and b.get("sombra", 1) and c.p.get("fondo") == "toma" else 0)
                if e < .75 and not b.get("seco"): r = cache(("bw", wd, est, int(px), co), lambda r=r: borra(r, px*.07), 400)
                yy = y+h/2+(1-e)*px*.12
                if cr != 1: pega(f, r, c.W/2+(xx+ac-c.W/2)*cr, c.H/2+(yy-c.H/2)*cr, e, cr, an="l")
                else: pega(f, r, xx+ac-(r.shape[1]-adv_real(wd, est, px))/2, yy, e, an="l")
            ac += adv
        y += h
def adv_real(wd, est, px): return avance(wd, est, px)-EST[est][2]*px
def borra(r, s):
    p = int(s*3)+1; q = cv2.copyMakeBorder(r, p, p, p, p, cv2.BORDER_CONSTANT, value=(*[int(v) for v in r[r[..., 3] > 0][0][:3]], 0) if (r[..., 3] > 0).any() else (0, 0, 0, 0)); q[..., 3] = cv2.GaussianBlur(q[..., 3], (0, 0), max(.6, s)); q[..., :3] = q[..., :3].max(axis=(0, 1)) if r[..., :3].max() > 200 else q[..., :3]; return q
def textos(c, f):
    n = 0
    for b in c.p.get("bl") or []: b = {**b, **b["alt"]} if not c.igual and "alt" in b else b; a = len(b["l"]); bloque(c, f, b, c.X[n:n+a]); n += a

# ───────── adornos ─────────
def d_foto(c, f, d):
    """Foto o video recto: m toma, w×h, rz giro, bn, marco, de [dx,dy] entra desde ahí, crece [a,b], corte: cambia de toma por corte, video dentro de tarjeta."""
    m = dict(c.m(d.get("m", 0)+(c.j if d.get("corte") else 0)+(int((c.t-d.get("t", 0))/d["cada"]) if d.get("cada") else 0)));
    if "in" in d: m["in"] = d["in"]
    if d.get("img"): m = {"src": RECURSO(d["img"]), "foco": d.get("foco", [.5, .5]), "fijo": 1}
    if d.get("look") or c.p.get("natural"): m["look"] = d.get("look")
    e = c.ent(d, d.get("dur", 9)) if d.get("de") or d.get("nace") else 1; k = d.get("crece"); z = k[0]+(k[1]-k[0])*cl((c.t-d.get("t", 0))/max(.1, d.get("fin", c.d)-d.get("t", 0))) if k else 1
    w, h = c.S(d["w"])*z*c.kw/c.k, c.S(d["h"])*z; a = d.get("de", (0, 0)); x, y = c.P(d.get("x", 0)+a[0]*(1-e), d.get("y", 0)+a[1]*(1-e)); w, h = min(w, c.W*1.4), min(h, c.H*1.4)
    if x+w < 0 or x-w > c.W or y+h < 0 or y-h > c.H: return
    im = foto(c.R, {**m, "fijo": d.get("fijo", 0)}, c.t, w, h, d.get("z", 1.02))
    if d.get("bn"): im = trama(im) if d["bn"] == 2 else cv2.convertScaleAbs(cv2.merge([cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)]*3), alpha=1.2, beta=-8)
    if d.get("neg"): im = negativo(im)
    if d.get("blur"): im = desenfoca(im, d["blur"]*c.U)
    if d.get("dof"): b = max(0, math.hypot(x-c.W/2, y-c.H/2)/c.U-d["dof"]); im = desenfoca(im, min(.03, b*.05)*c.U) if b > .02 else im
    if d.get("circ"): N = min(im.shape[:2]); al = cache(("circ", im.shape[:2]), lambda: (lambda yy, xx: (np.clip((1-np.hypot((xx-im.shape[1]/2)/(im.shape[1]/2), (yy-im.shape[0]/2)/(im.shape[0]/2)))*N*.4, 0, 1)*255).astype(np.uint8))(*np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32))); pega(f, np.dstack([im, al]), x, y); cv2.circle(f, (int(x), int(y)), int(w/2), hx(d.get("mcol", "#e9c9cf")), max(1, int(c.U*.005)), cv2.LINE_AA); return
    if d.get("enc") and d.get("rz") and not d.get("sombra"): pass
    r = tarjeta(im, int(d.get("marco", 0)*c.U*c.z), hx(d.get("mcol", "#f2f1ee")), d.get("rz", 0)+d.get("gira", 0)*(1-e), d.get("sombra", 0) > 0) if d.get("marco") or d.get("rz") or d.get("sombra") else np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    pega(f, r, x, y, d.get("a", 1)*(e if d.get("nace") else 1), .8+.2*e if d.get("nace") else 1)
def d_recorte(c, f, d):
    """Persona recortada con su mate dentro de una caja w×h; bn trama, som sombra, rz giro, espejo, franja de ojos (cinta)."""
    m = {**c.m(d.get("m", 0)+(c.j if d.get("corte") else 0))}
    if not m.get("mate"): return d_foto(c, f, d)
    if d.get("espejo"): m["espejo"] = 1
    if c.p.get("natural"): m["look"] = None
    e = c.ent(d, 9); k = d.get("crece", (1, 1)); z = k[0]+(k[1]-k[0])*c.q; w, h = int(c.S(d["w"])*z), int(c.S(d["h"])*z); a = d.get("de", (0, 0)); x, y = c.P(d.get("x", 0)+a[0]*(1-e), d.get("y", 0)+a[1]*(1-e)); m["fijo"] = d.get("fijo", 1); s = d.get("z", 1.)
    im = toma(c.R, m, c.t, w, h, s, look=not d.get("bn")); a = mate(c.R, m, c.t, w, h, s)
    if d.get("bn"): im = cv2.convertScaleAbs(trama(im), alpha=1.12, beta=8)
    if d.get("relleno") is not None: im = foto(c.R, c.m(d["relleno"]), c.t, w, h, 1.1); im = cv2.convertScaleAbs(cv2.merge([cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)]*3), alpha=1.1, beta=-30)
    if d.get("plano"): im = np.full_like(im, hx(d["plano"]))
    v = np.clip((np.arange(h)[::-1])/(h*.06), 0, 1) if d.get("desv") else None
    if v is not None: a = (a*v[:, None]).astype(np.uint8)
    if d.get("blur"): im, a = desenfoca(im, d["blur"]*c.U), desenfoca(a, d["blur"]*c.U)
    r = np.dstack([im, a])
    if d.get("rz"): M = cv2.getRotationMatrix2D((w/2, h/2), d["rz"], 1); r = cv2.warpAffine(r, M, (w, h))
    if d.get("som"): s_ = np.zeros_like(r); s_[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), max(1, w*.02)); pega(f, s_, x+w*.02, y+h*.015, .4)
    pega(f, r, x, y, d.get("a", 1)*(e if d.get("nace", 1) else 1))
    if d.get("cinta"):      # franja de ojos corrida como tira de papel
        yy, hh = d["cinta"]; t = r[int(h*(yy-hh/2)):int(h*(yy+hh/2))]; pega(f, t[:, :int(w*.6)], x-w*.27, y+(yy-.5)*h)
def d_bloque(c, f, d):
    """Rectángulo liso; inv: invierte lo que pisa. Puede brincar de lugar cada pocos cuadros (salta) o crecer (nace x)."""
    e = c.ent(d, d.get("dur", 7)); S = d.get("salta"); x, y, w, h = d.get("x", 0), d.get("y", 0), d["w"], d["h"]
    if S: r = rnd("salta", c.esc, int(c.g/S) if S > 0 else c.j); x, y, w, h = r.uniform(-.35, .35), r.uniform(-.6, .4), r.uniform(.35, .6), r.uniform(.22, .36)
    a = d.get("de", (0, 0)); X, Y = c.P(x+a[0]*(1-e), y+a[1]*(1-e)); w, h = c.S(w), c.S(h)
    if d.get("cubre"): X, Y, w, h = c.W/2, c.H*(1-(d["cubre"][0]+(d["cubre"][1]-d["cubre"][0])*e)/2), c.W+4, c.H*(d["cubre"][0]+(d["cubre"][1]-d["cubre"][0])*e)
    x0, y0, x1, y1 = max(0, int(X-w/2)), max(0, int(Y-h/2)), min(c.W, int(X+w/2)), min(c.H, int(Y+h/2))
    if x1 <= x0 or y1 <= y0: return
    q = f[y0:y1, x0:x1]
    if d.get("inv"): q[:] = 255-q
    elif d.get("aclara"): q[:] = cv2.convertScaleAbs(q, alpha=1.1, beta=95) if c.j % 2 else 255-cv2.convertScaleAbs(q, alpha=.7)
    else: q[:] = cv2.addWeighted(q, 1-d.get("a", 1), np.full_like(q, hx(d.get("col", "#0b0b0d"))), d.get("a", 1), 0)
def curva(pts, n=26):
    """Catmull-Rom por los puntos."""
    P = np.float32(pts); P = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); o = []
    for a in range(1, len(P)-2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; p0, p1, p2, p3 = P[a-1:a+3]; o.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.vstack(o+[P[-2:-1]])
def linea(c, f, pts, q, gr, col, punta=0, brocha=False):
    L = np.array([c.P(*a) for a in pts], np.float32); n = len(L)-1; e = cl(q)*n; a = int(e)
    if e <= 0: return
    L = np.vstack([L[:a+1], (L[a]+(L[min(n, a+1)]-L[a])*(e-a))[None]]) if a < n else L; I = (L*8).astype(np.int32).reshape(-1, 1, 2); g = max(1, int(round(gr*c.U*c.z)))
    if brocha:
        for b in range(len(L)-1): u = b/max(1, n); gg = max(1, int(g*((.35+1.1*math.sin(math.pi*min(1, u*1.02))**.5*(.8+.2*math.sin(b*1.7))) if brocha == 1 else .93+.07*math.sin(b*.9)))); cv2.line(f, tuple((L[b]*8).astype(int).tolist()), tuple((L[b+1]*8).astype(int).tolist()), col, gg, cv2.LINE_AA, 3)
    else: cv2.polylines(f, [I], False, col, g, cv2.LINE_AA, 3)
    if punta and len(L) > 3 and q >= .98:
        d = L[-1]-L[-4]; d /= max(1e-3, np.hypot(*d)); s = punta*c.U*c.z
        for an in (150, -150): u = math.radians(an); v = np.float32([d[0]*math.cos(u)-d[1]*math.sin(u), d[0]*math.sin(u)+d[1]*math.cos(u)])*s; cv2.line(f, tuple(L[-1].astype(int).tolist()), tuple((L[-1]+v).astype(int).tolist()), col, g, cv2.LINE_AA)
def d_trazo(c, f, d):
    """Línea que se dibuja: pts, liso (curva), gr grosor, dur segundos, punta de flecha, brocha seca, bola al inicio/fin."""
    P = d["pts"]; P = curva(P) if d.get("liso", 1) and len(P) > 2 else P; q = io((c.t-d.get("t", 0)+.02)/max(.03, d.get("dur", .5))); co = hx(d.get("col", OSC)); linea(c, f, P, q, d.get("gr", .003), co, d.get("punta", 0), d.get("brocha"))
    if d.get("bola") and q > .95: x, y = c.P(*P[-1]); cv2.circle(f, (int(x), int(y)), max(2, int(c.S(d["bola"]))), co, -1, cv2.LINE_AA)
def d_circulo(c, f, d):
    e = c.ent(d, 9); x, y = c.P(d.get("x", 0), d.get("y", 0)); r = c.S(d["r"])*(e if d.get("nace", 1) else 1)*(max(.03, io(c.q*1.3)) if d.get("crec") else 1); g = d.get("gr"); cv2.circle(f, (int(x), int(y)), max(1, int(r)), hx(d.get("col", OSC)), max(1, int(g*c.U)) if g else -1, cv2.LINE_AA)
def d_texto(c, f, d):
    """Texto suelto (fantasma, vertical, contorno, letrero): txt, est, tam, rz, col, a, mueve [vx,vy] en U/s."""
    e = c.ent(d, d.get("dur", 6)) if d.get("nace", 1) else 1; v = d.get("mueve", (0, 0)); a = d.get("de", (0, 0)); x, y = c.P(d.get("x", 0)+v[0]*(c.t-d.get("t", 0))+a[0]*(1-e), d.get("y", 0)+v[1]*(c.t-d.get("t", 0))+a[1]*(1-e)); t = d["txt"]
    if d.get("tecla"): t = t[:int((c.t-d.get("t", 0))*d["tecla"])+1]
    if not t: return
    px = c.S(d["tam"]); mw = d.get("mw")
    if mw: w = avance(t, d.get("est", "s"), px); px *= min(1, mw*(c.H if abs(d.get("rz", 0)) == 90 else c.W)/max(1, w))
    r = tx(t, d.get("est", "s"), px, d.get("col", OSC)); z = d.get("rz", 0)
    if z in (90, -90, 180): r = np.rot90(r, {90: 1, -90: 3, 180: 2}[z]).copy()
    elif z: h, w = r.shape[:2]; L = int(math.hypot(w, h))+2; M = cv2.getRotationMatrix2D((w/2, h/2), z, 1); M[:, 2] += [(L-w)/2, (L-h)/2]; r = cv2.warpAffine(r, M, (L, L), borderMode=cv2.BORDER_CONSTANT, borderValue=(*hx(d.get("col", OSC)), 0))
    pega(f, r, x, y, d.get("a", 1)*e, an=d.get("an", "c"))
RELLENO = "las fuentes de la época describen el hallazgo con cautela y dejan notas al margen que nadie volvió a leer hasta muchos años después cuando otro taller repitió la prueba y obtuvo el mismo resultado".split()
def d_micro(c, f, d):
    """Párrafo diminuto que se teclea; n renglones, w ancho en U."""
    px = max(8, c.S(d.get("tam", .014))); W = c.S(d.get("w", .3)); ws = (d.get("txt") or " ".join(RELLENO)).split(); x, y = c.P(d.get("x", 0), d.get("y", 0)); L, l = [], []
    for w in ws*4:
        if avance(" ".join(l+[w]), d.get("est", "f"), px) > W: L.append(" ".join(l)); l = []
        l.append(w)
        if len(L) >= d.get("n", 4): break
    v = int((c.t-d.get("t", 0))*c.fps*d.get("vel", 6))+1
    for l in L:
        if v <= 0: break
        pega(f, tx(l[:v], d.get("est", "f"), px, d.get("col", "#55555a")), x, y, d.get("a", .9), an="l"); v -= len(l); y += px*1.25
def d_fila(c, f, d): pass
# ───────── figura humana dibujada (sin rostro, siempre propia) ─────────
# ángulos en grados desde «hacia abajo»: tronco, cabeza, brazo izq (hombro, codo), brazo der, pierna izq (cadera, rodilla), pierna der
POSES = {"pie": (0, 0, 8, 4, -8, -4, 4, 2, -4, -2), "camina": (-4, 0, 24, 40, -26, -8, -26, -4, 22, 40), "sentado": (24, 34, 52, 100, 40, 88, 84, 4, 72, -4), "cae1": (0, 8, 112, 142, -104, -64, 32, -36, -20, -52), "cae2": (10, -10, 150, 122, -62, -112, 62, -8, 10, -62), "cae3": (-8, 10, 70, 24, -132, -160, 26, 10, -36, -72),
         "salta": (-6, 0, 120, 150, -110, -80, 40, -60, 20, -70), "recostado": (60, -12, 30, 80, -20, 10, -86, -88, -128, -48), "gesto": (0, 0, 62, 130, -40, -120, 4, 2, -4, -2), "brazos": (0, 0, 88, 92, -88, -92, 5, 2, -5, -2), "espalda": (0, 0, 10, 2, -10, -2, 5, 2, -5, -2)}
def corre(q):
    a = 2*math.pi*q; s, c = math.sin(a), math.cos(a); return (-14, 6, 52*s, 52*s+78, -52*s, -52*s+78, -46*s-6, -46*s-6-34-34*c, 46*s-6, 46*s-6-34+34*c)
_CONT = [(.0, .118), (.021, .118), (.024, .138), (.055, .152), (.098, .168), (.122, .196), (.131, .25), (.137, .32), (.139, .39), (.134, .455), (.133, .492), (.127, .522), (.113, .519), (.108, .49), (.106, .535), (.097, .62), (.088, .72), (.082, .82), (.074, .925), (.079, .965), (.074, .987), (.034, .987), (.031, .94), (.029, .83), (.022, .70), (.009, .575), (.0, .55)]
def cuerpo(pose, h, abrigo=False, foto_=True, tono=0):
    """BGRA de una figura de altura h (se dibuja en una escalera de tamaños y se ajusta, para no redibujar en cada cuadro de zoom)."""
    b = 48
    while b < h and b < 1500: b = int(b*1.3)
    r = _cuerpo(pose, b, abrigo, foto_, tono); N = max(8, int(h*1.5)); return r if r.shape[0] == N else cv2.resize(r, (N, N), interpolation=cv2.INTER_AREA if N < r.shape[0] else cv2.INTER_LINEAR)
def _cuerpo(pose, h, abrigo, foto_, tono):
    """Contorno de pie (traje o abrigo) o cápsulas por ángulos; luz lateral, pliegues y trama; sin rostro."""
    def mk():
        N = int(h*1.5); s = 3 if h < 420 else 2; L = N*s; e = h*s; o = np.float32([L/2, L*.52]); cu = np.zeros((L, L), np.uint8); pi, ro, pe, ca = (cu.copy() for _ in range(4)); d = lambda an: np.float32([math.sin(math.radians(an)), math.cos(math.radians(an))])
        def rel(M, P): cv2.fillPoly(M, [(np.float32(P)*8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        def cabeza(hc, hu, gi=0, atras=False):
            an = math.degrees(math.atan2(hu[1], hu[0]))+90; t = tuple(int(v) for v in hc); cv2.ellipse(ro, t, (int(e*.044), int(e*.06)), an, 0, 360, 255, -1, cv2.LINE_AA); lat = np.float32([-hu[1], hu[0]])
            if atras: cv2.ellipse(pe, tuple(int(v) for v in hc+hu*e*.006), (int(e*.048), int(e*.056)), an, 0, 360, 255, -1, cv2.LINE_AA)
            else: cv2.ellipse(pe, tuple(int(v) for v in hc+hu*e*.02-lat*e*.012*gi), (int(e*.05), int(e*.047)), an, 165, 385, 255, -1, cv2.LINE_AA)
        if pose in ("pie", "espalda"):
            P0 = np.float32(_CONT); y0 = o[1]-e*.5; X_ = lambda P, sg: np.stack([o[0]+sg*P[:, 0]*e, y0+P[:, 1]*e], 1)
            for sg in (-1, 1):
                Q = curva(P0, 8); rel(pi, np.vstack([X_(Q, sg), [[o[0], y0+.55*e], [o[0], y0+.118*e]]])); J = Q[Q[:, 1] < (.535 if not abrigo else .535)]; J = J[:np.argmax(J[:, 1] > .533)+1 or len(J)] if (J[:, 1] > .533).any() else J; rel(cu, np.vstack([X_(J, sg), [[o[0], y0+.54*e], [o[0], y0+.118*e]]]))
                if abrigo: rel(cu, [(o[0], y0+.3*e), (o[0]+sg*.1*e, y0+.3*e), (o[0]+sg*.128*e, y0+.7*e), (o[0]+sg*.02*e, y0+.71*e), (o[0], y0+.68*e)])
                cv2.ellipse(ro, (int(o[0]+sg*.121*e), int(y0+.507*e)), (int(.0125*e), int(.024*e)), 0, 0, 360, 255, -1, cv2.LINE_AA)
            cabeza(np.float32([o[0], y0+.066*e]), np.float32([0, -1]), 0, pose == "espalda"); rel(ro, [(o[0]-.021*e, y0+.1*e), (o[0]+.021*e, y0+.1*e), (o[0]+.024*e, y0+.142*e), (o[0]-.024*e, y0+.142*e)])
            if pose == "pie": rel(ca, [(o[0]-.024*e, y0+.142*e), (o[0]+.024*e, y0+.142*e), (o[0], y0+.29*e)]); rel(pe, [(o[0]-.007*e, y0+.15*e), (o[0]+.007*e, y0+.15*e), (o[0]+.009*e, y0+.25*e), (o[0], y0+.268*e), (o[0]-.009*e, y0+.25*e)])
        else:
            A = POSES[pose] if isinstance(pose, str) else pose; fr = pose in ("brazos", "gesto")
            def cap(M, a, b, ra, rb, m=None, rm=0):
                P = []; v = b-a; u = math.atan2(v[1], v[0]); T_ = [(a, ra)]+([(a+v*m, rm)] if m else [])+[(b, rb)]; n = np.float32([-math.sin(u), math.cos(u)]); iz = [q+n*r*e for q, r in T_]; de = [q-n*r*e for q, r in T_]; fin = [b+rb*e*np.float32([math.cos(t), math.sin(t)]) for t in np.linspace(u+math.pi/2, u-math.pi/2, 9)[1:-1]]; ini = [a+ra*e*np.float32([math.cos(t), math.sin(t)]) for t in np.linspace(u-math.pi/2, u-1.5*math.pi, 9)[1:-1]]; rel(M, curva(iz, 6).tolist()+fin+curva(de[::-1], 6).tolist()+ini)
            up = -d(-A[0]); side = np.float32([-up[1], up[0]]); hip = o; ch = hip+up*e*.30; an = .098 if fr else .05; mira = 1 if A[6]+A[8] >= 0 else -1
            for k, sg in ((6, -1), (8, 1)):
                r0 = hip+side*sg*e*(.045 if fr else .014); kn = r0+d(A[k])*e*.235; fo = kn+d(A[k+1])*e*.235; cap(pi, r0, kn, .058, .042, .45, .054); cap(pi, kn, fo, .042, .029, .35, .041); q = d(A[k+1]+(70*(sg if fr else mira))); cap(pi, fo+d(A[k+1])*e*.012, fo+d(A[k+1])*e*.018+q*e*.06, .022, .014)
            hem = hip-up*e*.045; rel(cu, curva([ch+side*e*(an-.01)+up*e*.03, ch+side*e*(an+.012)-up*e*.02, hip+side*e*(.072 if not fr else .08)+up*e*.12, hem+side*e*(.082 if not fr else .1)-up*e*(.18 if abrigo else 0)], 8).tolist()+curva([hem-side*e*(.082 if not fr else .1)-up*e*(.18 if abrigo else 0), hip-side*e*(.072 if not fr else .08)+up*e*.12, ch-side*e*(an+.012)-up*e*.02, ch-side*e*(an-.01)+up*e*.03], 8).tolist())
            for k, sg in ((2, -1), (4, 1)):
                r0 = ch+side*sg*e*(an-.012); el = r0+d(A[k])*e*.165; ma = el+d(A[k+1])*e*.145; cap(cu, r0, el, .037, .031, .5, .037); cap(cu, el, ma, .031, .021, .4, .029); cap(ro, ma, ma+d(A[k+1])*e*.042, .015, .011, .5, .018)
            hu = -d(-A[0]-A[1]); cap(ro, ch+up*e*.015, ch+up*e*.05+hu*e*.03, .026, .023); cabeza(ch+up*e*.045+hu*e*.075, hu, mira if not fr else 0)
            if fr: rel(ca, [ch+side*e*.024+up*e*.028, ch-side*e*.024+up*e*.028, ch-up*e*.12])
        T_ = cv2.max(cv2.max(cu, pi), cv2.max(ro, pe)); q = lambda M: cv2.resize(cv2.GaussianBlur(M, (0, 0), s*.7), (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255; a = q(T_)
        if not foto_: return np.dstack([np.zeros((N, N, 3), np.uint8)+np.uint8(tono), (a*255).astype(np.uint8)])
        g = np.full((N, N), 60., np.float32)
        for M, v in ((pi, 50), (cu, 38), (ca, 190), (ro, 150), (pe, 22)): z = q(M); g = g*(1-z)+v*z
        r = np.random.default_rng(3); dt = np.clip(cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5)/max(1, h*.05), 0, 1)**.6; b = cv2.GaussianBlur(dt, (0, 0), max(1, h*.006)); luz = cv2.Sobel(b, cv2.CV_32F, 1, 0, ksize=3)*h*.012-cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3)*h*-.006; pl = cv2.GaussianBlur(r.normal(0, 1, (N, N)).astype(np.float32), (0, 0), sigmaX=max(1, h*.008), sigmaY=max(1, h*.022)); pl /= pl.std()+1e-6
        g = g*(1+np.clip(luz, -.8, 1.4)*.9+.16*pl)+np.clip(luz, 0, 1.2)*20; g = g+r.normal(0, 6, (N, N)); g = np.clip(g, 5, 235).astype(np.uint8); return np.dstack([g, g, g, (a*255).astype(np.uint8)])
    return cache(("cu", pose if isinstance(pose, str) else tuple(round(v) for v in pose), int(h), abrigo, foto_, tono), mk)
def d_figura(c, f, d):
    """Figura propia: pose, h altura, rz, tono plano (0–255) o foto; blur; col; sombra al piso; puntos (trama o partículas); gira lento."""
    e = c.ent(d, d.get("dur", 9)); a = d.get("de", (0, 0)); v = d.get("mueve", (0, 0)); x, y = c.P(d.get("x", 0)+a[0]*(1-e)+v[0]*c.t, d.get("y", 0)+a[1]*(1-e)+v[1]*c.t); h = c.S(d["h"])*(1+(d.get("crece", 0))*c.q); po = d.get("pose", "pie")
    if po == "corre": po = corre(int((c.t*d.get("hz", 1.4)*8))/8+d.get("fase", 0))
    if h < 6: return
    if not d.get("puntos") and not d.get("sombra") and not d.get("rz") and not d.get("gira"):      # camino rápido: sprite recortado y ya desenfocado
        b = 48
        while b < h and b < 1500: b = int(b*1.3)
        bl = d.get("blur", 0)*c.U*b/h; bl = round(bl*2)/2
        def spr():
            r = _cuerpo(po, b, d.get("abrigo", 0), "col" not in d, 0).copy(); N = r.shape[0]
            if "col" in d: r[..., :3] = hx(d["col"])
            if d.get("espejo"): r = r[:, ::-1].copy()
            if bl: r[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), max(.5, bl)); r[..., :3] = r[..., :3] if "col" in d else cv2.GaussianBlur(r[..., :3], (0, 0), max(.5, bl))
            ys, xs = np.nonzero(r[..., 3] > 2); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; return r[y0:y1, x0:x1].copy(), ((x0+x1)/2-N/2)/b, ((y0+y1)/2-N/2)/b
        r, ox, oy = cache(("spr", po if isinstance(po, str) else tuple(round(v) for v in po), b, d.get("abrigo", 0), d.get("col"), d.get("espejo"), bl), spr, 400); k = h/b
        if x+ox*h+r.shape[1]*k < 0 or x+ox*h-r.shape[1]*k > c.W or y+oy*h-r.shape[0]*k > c.H: return
        pega(f, r, x+ox*h, y+oy*h, d.get("a", 1)*(e if d.get("nace", 1) else 1), k); return
    h = int(h); r = cuerpo(po, max(24, h), d.get("abrigo", 0), "col" not in d, 0)
    if x+h*.75 < 0 or x-h*.75 > c.W or y+h*.8 < 0 or y-h*.8 > c.H: return
    if "col" in d: r = r.copy(); r[..., :3] = hx(d["col"])
    if d.get("espejo"): r = r[:, ::-1].copy()
    if d.get("puntos"):
        P = d["puntos"]; N = r.shape[0]; cel = max(3, int(h*.016)); yy, xx = np.mgrid[0:N, 0:N]; 
        if P == "trama": m = (np.hypot((xx % cel)-cel/2, ((yy+(xx//cel % 2)*cel//2) % cel)-cel/2) < cel*.36)
        else: q = np.random.default_rng(int(c.t*12)).random((N//cel+1, N//cel+1)); m = cv2.resize((q > .45).astype(np.uint8), (N//cel*cel+cel, N//cel*cel+cel), interpolation=cv2.INTER_NEAREST)[:N, :N] > 0
        r = r.copy(); r[..., 3] = r[..., 3]*m
    z = d.get("rz", 0)+d.get("gira", 0)*c.t
    if z or d.get("blur"):
        r = cv2.warpAffine(r, cv2.getRotationMatrix2D((r.shape[1]/2, r.shape[0]/2), z, 1), (r.shape[1], r.shape[0])) if z else r
        if d.get("blur"): r = cv2.GaussianBlur(r, (0, 0), max(.6, d["blur"]*c.U))
    if d.get("sombra"):
        s_ = np.zeros_like(r); s_[..., 3] = r[..., 3]; N = r.shape[0]; s_[..., :3] = hx(d.get("scol", "#000000")); M = np.float32([[1, -.55, N*.55], [0, -.35, N*1.35]]) if d["sombra"] == "piso" else np.float32([[1, 0, N*.03], [0, 1, N*.02]]); n4 = max(8, N//4); s_ = cv2.resize(s_, (n4, n4), interpolation=cv2.INTER_AREA); M[:, 2] *= n4/N; s_ = cv2.GaussianBlur(cv2.warpAffine(s_, M, (n4, n4), borderValue=(*hx(d.get("scol", "#000000")), 0)), (0, 0), max(.6, h*.012*n4/N)); pega(f, cv2.resize(s_, (N, N)), x, y, .35*e)
    pega(f, r, x, y, d.get("a", 1)*(e if d.get("nace", 1) else 1))
def d_multitud(c, f, d):
    """Gente a contraluz de espaldas, en filas; al fondo más clara. n, h, foco (una en negro pleno)."""
    r = rnd("mul", c.esc); n = d.get("n", 24); F = d.get("filas", 3); mz = lambda a, b, q: "#%02x%02x%02x" % tuple(int(u*(1-q)+v*q) for u, v in zip(hx(a)[::-1], hx(b)[::-1]))
    for b in range(F):
        q = (b+1)/F; h = d["h"]*(.5+.5*q); 
        for a in range(n//F+1): x = (a-(n//F)/2+r.uniform(-.25, .25))*d.get("paso", .11)*(.7+.5*q); d_figura(c, f, {"pose": r.choice(("pie", "espalda")), "h": h, "x": d.get("x", 0)+x, "y": d.get("y", 0)+d.get("alto", .2)*q+r.uniform(-.01, .01), "col": mz(d.get("col2", "#2a2a2e"), d.get("col", "#0a0a0c"), b/max(1, F-1)), "abrigo": r.random() < .5, "blur": .0015+.001*(F-1-b), "a": 1, "nace": 0})
# ───────── ojo ─────────
def ojo_img(w, h, mira=0., abre=1., iris="#6b4a2c", piel="#b98a72", bn=False, zoom=1.):
    """Ojo dibujado con fibras, párpados, pestañas y brillo; con zoom ≥3 queda el iris a cuadro completo."""
    ss = 1; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R0 = min(w/1.9, h/1.15)*zoom; u = (xx-w/2)/R0; v = (yy-h/2)/R0; r = np.random.default_rng(4)
    sup = -.36*abre*np.clip(1-np.abs(u/.92)**2.1, 0, 1)**.8+.03*u; inf = .26*abre*np.clip(1-np.abs(u/.92)**2.4, 0, 1)**.9+.03*u; px = 1.4/R0; den = np.clip((v-sup)/px, 0, 1)*np.clip((inf-v)/px, 0, 1)
    n = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (max(2, h//3), max(2, w//3))).astype(np.float32), (0, 0), 1.2), (w, h))*3; P = np.array(hx(piel), np.float32); f = P[None, None]*(1.02+.03*n-.35*np.clip(np.abs(u)-.6, 0, 1)-.28*np.exp(-((v-sup+.07)/.05)**2)*(v < sup)-.25*np.exp(-((v+.62)/.12)**2))[..., None]
    cx, cy, ri = mira*.3, -.03, .29; dx, dy = u-cx, v-cy; rr = np.sqrt(dx*dx+dy*dy)/ri; th = np.arctan2(dy, dx); k = r.normal(0, 1, 720).astype(np.float32); k = np.convolve(np.r_[k, k, k], np.ones(3)/3, "same")[720:1440]; ix = ((th+math.pi)/(2*math.pi)*719).astype(np.int32); fib = k[ix]*.35+k[(ix*3) % 720]*.2
    bl = np.stack([238-26*np.abs(u)*1.5, 236-34*np.abs(u)*1.5, 240-24*np.abs(u)*1.5], -1)*(1-.45*np.exp(-(v-sup)/.05)*(v > sup))[..., None]; I = np.array(hx(iris), np.float32); br = (.55+.75*np.clip(rr, 0, 1)*(1-np.clip(rr-.86, 0, 1)*6)+fib*(.4+rr*.6)); ir = I[None, None]*np.clip(br, .05, 2.4)[..., None]+np.exp(-((rr-.5)/.14)**2)[..., None]*np.array((14, 46, 70), np.float32)*.8
    ma = np.clip((1-rr)*ri/px/2, 0, 1)[..., None]; o = bl*(1-ma)+ir*ma; pu = np.clip((.4-rr)*ri/px/2, 0, 1)[..., None]; o = o*(1-pu)+6*pu; rh = .085 if zoom < 2.6 else .034; hi = np.clip((rh-np.hypot(u-cx-.09, v-cy+.1))/(px*2 if zoom < 2.6 else .02), 0, 1)[..., None]*(1 if zoom < 2.6 else .8); o = o*(1-hi)+250*hi; f = f*(1-den[..., None])+o*den[..., None]; f = np.clip(f, 0, 255).astype(np.uint8)
    if zoom < 2.6:
        for b in range(46):
            q = (b+.5)/46*1.7-.85; y0 = -.36*abre*max(0, 1-abs(q/.92)**2.1)**.8+.03*q; l = .13*(1-.3*abs(q))+r.uniform(-.02, .02); a = -math.pi/2+q*.9; p0 = (w/2+q*R0, h/2+y0*R0); p1 = (p0[0]+math.cos(a)*l*R0, p0[1]+math.sin(a)*l*R0); cv2.line(f, tuple(int(z*8) for z in p0), tuple(int(z*8) for z in p1), (18, 16, 18), max(1, int(R0*.008)), cv2.LINE_AA, 3)
        X_ = np.linspace(-.92, .92, 60); L = np.stack([w/2+X_*R0, h/2+(-.36*abre*np.clip(1-np.abs(X_/.92)**2.1, 0, 1)**.8+.03*X_)*R0], 1); cv2.polylines(f, [(L*8).astype(np.int32)], False, (16, 14, 16), max(1, int(R0*.022)), cv2.LINE_AA, 3)
    if bn: f = cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), alpha=1.25, beta=-12)]*3)
    return f
def ojo_linea(w, h, mira, abre, estilo):
    """1bit: figura blanca sobre negro. grabado: el tono del ojo decide el grosor de anillos concéntricos."""
    if estilo == "1bit":
        S = 2; f = np.full((h*S, w*S), 12, np.uint8); X_ = np.linspace(-1, 1, 80); a = w*S*.4; u = np.stack([w*S/2+X_*a, h*S/2-(1-np.abs(X_)**2)*h*S*.3*abre+X_*h*.03], 1); d = np.stack([w*S/2+X_[::-1]*a, h*S/2+(1-np.abs(X_[::-1])**2.4)*h*S*.24*abre], 1); al = np.zeros_like(f); cv2.fillPoly(al, [np.vstack([u, d]).astype(np.int32)], 255, cv2.LINE_AA)
        o = np.full_like(f, 246); c = (int(w*S/2+mira*a*.4), int(h*S*.47)); r = int(h*S*.23); cv2.circle(o, c, r, 10, -1, cv2.LINE_AA); cv2.circle(o, (c[0]-r//3, c[1]-r//3), r//3, 246, -1, cv2.LINE_AA); cv2.ellipse(o, c, (int(r*.78),)*2, 0, 20, 110, 200, max(1, r//14), cv2.LINE_AA); f = np.where(al > 127, o, f).astype(np.uint8); return cv2.merge([cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)]*3)
    g = cv2.cvtColor(ojo_img(w, h, mira, abre, piel="#dcdcdc", iris="#4a4a4a"), cv2.COLOR_BGR2GRAY).astype(np.float32)/255; g = cv2.GaussianBlur(g, (0, 0), max(1, h*.006)); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); R0 = min(w/1.9, h/1.15); rr = np.hypot((xx-w/2-mira*.3*R0)*.82, yy-h*.47); pa = max(5., h/24); s = .5+.5*np.sin(rr*2*math.pi/pa+.35*np.sin(np.arctan2(yy-h*.47, xx-w/2)*3)); b = np.clip((g*1.06-s*.92)*pa*.9+.5, 0, 1); b = np.where(g < .16, 0, b); vi = np.clip(1.6-np.hypot((xx-w/2)/(w*.5), (yy-h/2)/(h*.5))*1.35, 0, 1); return np.dstack([(cv2.merge([b]*3)*225+16).astype(np.uint8), ((1-b)*vi*255).astype(np.uint8)])
def d_ojo(c, f, d):
    """Ojo dibujado: estilo 1bit | grabado | foto; w, h; mira se mueve y parpadea solo."""
    w, h = max(16, int(c.S(d["w"]))), max(16, int(c.S(d["h"]))); g = int(c.t*12); mi = d.get("mira", 0) if "mira" in d else (.0, .5, .5, -.4, -.4, .1)[int(c.t*4) % 6]; ab = d.get("abre", (1, 1, 1, 1, .35, .05, .5, 1, 1, 1)[g % 10] if d.get("parpadea", 1) else 1); st = d.get("estilo", "foto"); x, y = c.P(d.get("x", 0), d.get("y", 0))
    if c.p.get("cam") or c.p.get("zoom"): w0, h0 = w, h; q_ = max(1, round(w/40)*40)/w; w, h = int(w*q_), int(h*q_)
    else: w0, h0 = w, h
    r = cache(("ojo", w, h, mi, ab, st, d.get("bn"), d.get("iris")), lambda: ojo_linea(w, h, mi, ab, st) if st != "foto" else ojo_img(w, h, mi, ab, d.get("iris", "#6b4a2c"), bn=d.get("bn")))
    if (w, h) != (w0, h0): r = cv2.resize(r, (w0, h0)); w, h = w0, h0
    if d.get("rec"): yy, xx = np.mgrid[-1:1:h*1j, -1:1:w*1j].astype(np.float32); a = (np.clip((1.02-np.abs(xx*1.02)**2.6-np.abs((yy+.06)*1.12)**2.2)*5, 0, 1)*255).astype(np.uint8); r = np.dstack([r[..., :3], a])
    if d.get("marco"): r = cv2.copyMakeBorder(r, *(int(d["marco"]*c.U),)*4, cv2.BORDER_CONSTANT, value=hx(d.get("mcol", "#b0101a")))
    pega(f, r if r.shape[2] == 4 else np.dstack([r, np.full(r.shape[:2], 255, np.uint8)]), x, y, d.get("a", 1))

# ───────── objetos ─────────
def pieza(nombre):
    """Objeto renderizado una vez (campos de distancia, hecho para este kit): kit/recursos/mm/mmc_<nombre>.png; tiras de giro en cuadros de lado h."""
    return cache(("pz", nombre), lambda: cv2.imread(os.path.join(os.path.dirname(HERE), "recursos", "mm", f"mmc_{nombre}.png"), cv2.IMREAD_UNCHANGED), 400)
RECURSO = lambda n: os.path.join(os.path.dirname(HERE), "recursos", "mm", n)
def d_objeto(c, f, d):
    """Objeto 3D pre-renderizado: n nombre, h alto, rz, gira (cuadros de la tira por segundo), cae (entra desde arriba con rebote), som."""
    r = pieza(d["n"]); H_ = r.shape[0]; K = r.shape[1]//H_
    if K > 1:
        v = d.get("gira", 8); q = c.t*v
        if d.get("rampa"): q = v*(c.t*.5+1.4*math.floor(c.t*3)/3*(c.t < 1.1)+1.4*min(c.t, 1.1)*(c.t >= 1.1))
        a = int(q) % K; r = r[:, a*H_:(a+1)*H_]
    e = c.ent(d, d.get("dur", 9)); a = d.get("de", (0, 0)); q = (c.t-d.get("t", 0))/.45; b = 0 if not d.get("cae") else (1-min(1, q)**2)*-.9 if q < 1 else -.07*abs(math.sin(math.pi*min(1, (q-1)/.8)))*(q < 1.8); x, y = c.P(d.get("x", 0)+a[0]*(1-e), d.get("y", 0)+a[1]*(1-e)+b); h = c.S(d["h"])*(1+d.get("crece", 0)*c.q); s = h/H_
    r = cv2.resize(r, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR); z = d.get("rz", 0)+d.get("vz", 0)*c.t+(d.get("rz0", 0)*(1-cl(q)) if d.get("cae") else 0)
    if z: r = cv2.warpAffine(r, cv2.getRotationMatrix2D((r.shape[1]/2, r.shape[0]/2), z, 1), (r.shape[1], r.shape[0]))
    if d.get("blur"): r = cv2.GaussianBlur(r, (0, 0), max(.6, d["blur"]*c.U))
    if d.get("neg"): r = r.copy(); r[..., :3] = 255-r[..., :3]
    if d.get("neon"):       # aristas encendidas con halo
        L = linea_de(r, d["neon"]); g = np.zeros((*r.shape[:2], 3), np.uint8); pega(g, r, r.shape[1]/2, r.shape[0]/2); g = PE.grade(g, {"stops": [[0, "#08040c"], [.5, "#5a1f66"], [1, "#ffd0f6"]], "mix": 1}); r = np.dstack([g, r[..., 3]]); pega(f, r, x, y); k = np.zeros_like(f); pega(k, L, x, y); f[:] = cv2.add(cv2.add(f, desenfoca(k, c.U*.012)), k); return
    if d.get("som", 1): s_ = np.zeros_like(r); s_[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), max(1, h*.025)); pega(f, s_, x+h*.03, y+h*.035, .32*e)
    pega(f, r, x, y, d.get("a", 1)*(e if not d.get("cae") else 1))
def d_mano(c, f, d):
    """Mano que señala, en grabado propio (manecilla de imprenta): rz dirección (0 = derecha), h grosor de la muñeca."""
    N0 = max(40, int(c.S(d["h"])*5)//2*2); N = 200
    while N < N0 and N < 1200: N = int(N*1.35)//2*2
    def mk():
        S = 2; L = N*S; a = np.zeros((L, L), np.uint8); q = L/100.; cu = [(-4, 41), (16, 40), (30, 37), (42, 33), (52, 33), (58, 37), (74, 38.5), (90, 39.5), (95, 42.5), (91, 46), (74, 47), (63, 48), (66, 52), (63, 56.5), (64, 61), (59, 64.5), (58, 69), (52, 71.5), (44, 70), (34, 66), (18, 63), (-4, 63)]; P = curva(cu, 10)*q; cv2.fillPoly(a, [P.astype(np.int32)], 255, cv2.LINE_AA)
        g = np.full((L, L), 206., np.float32); b = cv2.GaussianBlur(a.astype(np.float32), (0, 0), L*.022); g += (np.roll(b, -int(L*.018), 0)-np.roll(b, int(L*.018), 0))*.62; I = np.zeros((L, L), np.uint8)
        for l in ([(58, 48), (50, 47), (45, 50)], [(65, 52), (54, 52), (48, 54)], [(64, 57), (53, 57.5), (47, 58)], [(60, 64), (51, 64), (45, 63)], [(42, 34), (52, 40), (60, 44), (55, 47), (44, 44), (36, 46)], [(88, 41), (92, 42.5), (89, 44.5)], [(74, 39), (75, 43)], [(61, 38), (62, 42)]): cv2.polylines(I, [(curva(l, 10)*q).astype(np.int32)], False, 255, max(1, int(q*.7)), cv2.LINE_AA)
        g -= cv2.GaussianBlur(I, (0, 0), q*.9).astype(np.float32)*.55+I*.45; yy, xx = np.mgrid[0:L, 0:L].astype(np.float32); s = np.sin((yy*1.0+xx*.35)*2*math.pi/(q*1.7)); g = np.where(g < 178, g+s*(178-g)*.75, g); m = xx < 17*q; g = np.where(m, 30+18*np.sin(yy/q*2.4)+(yy/q-41)*1.2, g); m2 = (xx > 17*q) & (xx < 23*q); g = np.where(m2, 236-(yy/q-40)*1.6, g)
        r = np.random.default_rng(2); g = np.clip((g-24)*.86+r.normal(0, 8, (L, L)), 5, 245).astype(np.uint8); a = cv2.GaussianBlur(a, (0, 0), 1.2); return cv2.resize(np.dstack([g, g, g, a]), (N, N), interpolation=cv2.INTER_AREA)
    r = cache(("mano", N), mk); z = d.get("rz", 0); e = c.ent(d, 9); r = cv2.resize(r, (N0, N0), interpolation=cv2.INTER_AREA) if N != N0 else r; N = N0
    if d.get("espejo"): r = r[::-1].copy()
    if z: r = cv2.warpAffine(r, cv2.getRotationMatrix2D((N/2, N*.5), z, 1), (N, N))
    a = d.get("de", (0, 0)); x, y = c.P(d.get("x", 0)+a[0]*(1-e), d.get("y", 0)+a[1]*(1-e)); pega(f, r, x, y, 1)
# símbolos de línea: cada uno es una lista de trazos en un cuadro de −1 a 1
def _cir(x, y, r, a0=0, a1=360, n=40): return [(x+r*math.cos(math.radians(t)), y+r*math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]
SIMB = {"bici": [_cir(-.56, .18, .36), _cir(.58, .18, .36), [(-.56, .18), (-.3, -.3), (.36, -.3), (.02, .2), (-.56, .18)], [(-.36, -.42), (.02, .2)], [(.3, -.5), (.58, .18)], [(-.48, -.43), (-.24, -.42)], [(.3, -.5), (.44, -.55), (.52, -.48)], _cir(.02, .2, .07), [(.02, .2), (.1, .33)]],
        "copo": sum([[[(0, 0), (math.cos(a), math.sin(a))]]+[[(math.cos(a)*r, math.sin(a)*r), (math.cos(a)*r+math.cos(a+s)*l, math.sin(a)*r+math.sin(a+s)*l)] for r, l in ((.42, .3), (.68, .22)) for s in (.9, -.9)] for a in [math.radians(60*b+30) for b in range(6)]], []),
        "y_logica": [_cir(0, 0, .95), [(-.45, .4), (0, -.42), (.45, .4)]], "engrane": [_cir(0, 0, .3)]+[[(math.cos(t)*r, math.sin(t)*r) for b in range(33) for t, r in ((2*math.pi*b/32, (.72, .92)[b//2 % 2]),)]], "rueda": [_cir(0, 0, .9), _cir(0, 0, .16)]+[[(0, 0), (.9*math.cos(a), .9*math.sin(a))] for a in [math.pi*b/6 for b in range(12)]],
        "clip": [[(.3, -.5), (.3, .5)]+_cir(0, .5, .3, 0, 180, 16)+[(-.3, -.6)]+_cir(-.05, -.6, .25, 180, 360, 14)+[(.2, .4)]+_cir(.02, .4, .17, 0, 180, 10)+[(-.15, -.4)]], "tijera": [_cir(-.5, .62, .26), _cir(.5, .62, .26), [(-.36, .4), (.4, -.9)], [(.36, .4), (-.4, -.9)]], "foco": [_cir(0, -.2, .6, 130, 410), [(-.38, .26), (-.25, .55), (.25, .55), (.38, .26)], [(-.22, .7), (.22, .7)], [(-.2, .1), (-.1, -.25), (0, .05), (.1, -.25), (.2, .1)]],
        "lentes": [sum([_cir(sx*.52+a*.2, b*.12, .2, z, z+90, 8) for a, b, z in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))], [])+[(sx*.52+.4, .12)] for sx in (-1, 1)]+[_cir(0, -.02, .14, 205, 335, 10), [(-.92, -.12), (-1.15, -.5), (-.7, -.95)], [(.92, -.12), (1.15, -.5), (1.5, -.7)]], "brujula": [_cir(0, 0, .9), [(0, -.75), (.17, 0), (0, .75), (-.17, 0), (0, -.75)], [(-.17, 0), (.17, 0)]], "lupa": [_cir(-.2, -.2, .55), [(.2, .2), (.8, .8)]], "persona": [_cir(0, -.5, .35), _cir(0, .85, .75, 180, 360)],
        "agua": [[(0, -.9), (.5, .1)]+_cir(0, .3, .55, -20, 200, 20)+[(0, -.9)]], "vapor": [_cir(0, .1, .6), [(-.6, .1), (.6, .1)], [(0, -.5), (0, -.9)], [(-.25, -.9), (.25, -.9)]], "libro": [[(0, -.5), (-.5, -.62), (-.95, -.5), (-.95, .5), (-.5, .4), (0, .5), (.5, .4), (.95, .5), (.95, -.5), (.5, -.62), (0, -.5), (0, .5)]], "mas": [[(-.5, 0), (.5, 0)], [(0, -.5), (0, .5)]]}
def d_simbolo(c, f, d):
    """Símbolo propio de línea (bici, copo, y_logica, engrane…): r tamaño, gr, estilo plano | lapiz | pincel | tecnico | luz; se dibuja en «dur» si trae."""
    n = d["n"]; r = d["r"]; x, y = d.get("x", 0), d.get("y", 0); st = d.get("estilo", "plano"); co = hx(d.get("col", OSC)); gr = d.get("gr", .09)*r; q = cl((c.t-d.get("t", 0))/d["dur"]) if d.get("dur") else 1; z = math.radians(d.get("rz", 0)+d.get("vz", 0)*c.t); rr = rnd("sim", int(c.t*10) if st == "lapiz" else 1); e = c.ent(d, 8) if d.get("nace") else 1; r *= (2-e) if d.get("cae") else e if d.get("nace") else 1
    esc = lambda P, j=0: [(x+(a*math.cos(z)-b*math.sin(z))*r/c.sx*c.k+rr.gauss(0, j), y+(a*math.sin(z)+b*math.cos(z))*r/c.sy*c.k+rr.gauss(0, j)) for a, b in P]
    if st == "luz":
        g = np.zeros_like(f); 
        for P in SIMB[n]: linea(c, g, esc(P), q, gr, co)
        f[:] = cv2.add(cv2.add(f, desenfoca(g, c.U*.022)), cv2.add(g, desenfoca(g, c.U*.006))); return
    for P in SIMB[n]:
        if st == "lapiz":
            for b in range(4): linea(c, f, esc(P, r*.018), q, .0022, tuple(int(v*(.6+.1*b)+255*(.4-.1*b)*(sum(co) < 380)) for v in co))
        elif st == "pincel": linea(c, f, esc(P, r*.006), q, gr*1.25, co, 0, 2)
        else: linea(c, f, esc(P), q, gr if st == "plano" else .0025, co)
    if st == "tecnico":
        g = tuple(int(v*.45+255*.55) for v in co) if sum(co) < 380 else tuple(int(v*.5) for v in co)
        for a in (-1.15, -.56, 0, .58, 1.15): linea(c, f, esc([(a, -1), (a, .95)]), 1, .0014, g); linea(c, f, esc([(-1.35, a*.6), (1.35, a*.6)]), 1, .0014, g)
        for a in (-.56, .58): linea(c, f, esc(_cir(a, .18, .5)), 1, .0014, g)
def d_burbuja(c, f, d):
    """Globo de «pensando» con tres puntos que laten."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); h = c.S(d.get("h", .15))*c.ent(d, 7); w = h*1.7; co = hx(d.get("col", "#d9dce6")); r = h/2
    cv2.rectangle(f, (int(x-w/2+r), int(y-r)), (int(x+w/2-r), int(y+r)), co, -1)
    for a in (-1, 1): cv2.circle(f, (int(x+a*(w/2-r)), int(y)), int(r), co, -1, cv2.LINE_AA)
    cv2.circle(f, (int(x-w*.42), int(y+h*.45)), int(h*.13), co, -1, cv2.LINE_AA); cv2.circle(f, (int(x-w*.54), int(y+h*.64)), int(h*.07), co, -1, cv2.LINE_AA)
    for a in range(3): v = .5+.5*math.sin(c.t*9-a*1.1); cv2.circle(f, (int(x+(a-1)*h*.36), int(y-h*.05*v)), int(h*.115), tuple(int(150-60*v+b) for b in (12, 4, 0)), -1, cv2.LINE_AA)
def d_haz(c, f, d):
    """Cono de luz: x, y origen, a ángulo [desde, hasta], ab apertura [desde, hasta], l largo; mascara: fuera del cono todo queda de color «col»."""
    q = io((c.t-d.get("t", 0))/max(.05, d.get("dur", c.d))); A = d.get("ang", (90, 90)); B = d.get("ab", (24, 24)); an = A[0]+(A[1]-A[0])*q; ab = B[0]+(B[1]-B[0])*q
    if d.get("barre"): an = A[0]+(A[1]-A[0])*(.5-.5*math.cos(c.t*d["barre"]))
    v = d.get("mueve", (0, 0)); x, y = c.P(d.get("x", 0)+v[0]*q, d.get("y", 0)+v[1]*q); l = c.S(d.get("l", 1)); s = d.get("boca", .02)*c.U*c.k; u, w = math.radians(an-ab/2), math.radians(an+ab/2); n = (math.cos(math.radians(an+90))*s, math.sin(math.radians(an+90))*s); P = np.array([(x-n[0], y-n[1]), (x-n[0]+math.cos(u)*l, y-n[1]+math.sin(u)*l), (x+n[0]+math.cos(w)*l, y+n[1]+math.sin(w)*l), (x+n[0], y+n[1])])
    m = np.zeros((c.H, c.W), np.uint8); cv2.fillPoly(m, [(P*8).clip(-4e6, 4e6).astype(np.int32)], 255, cv2.LINE_AA, 3)
    if d.get("mascara"): f[:] = mezcla(np.full_like(f, hx(d["col"])), f, m)
    else:
        m = desenfoca(m, c.U*.006)
        def mk(): yy, xx = np.mgrid[0:c.H, 0:c.W].astype(np.float32); return (np.clip(1-np.hypot(xx-x, yy-y)/l, 0, 1)**d.get("caida", .7)*255).astype(np.uint8)
        g = cache(("haz", c.W, c.H, int(x), int(y), int(l)), mk); f[:] = mezcla(f, np.full_like(f, hx(d.get("col", "#ffffff"))), cv2.convertScaleAbs(cv2.multiply(m, g, scale=1/255), alpha=d.get("a", .95)))
    if d.get("linterna"):
        L = d["linterna"]*c.U*c.k; r = math.radians(an); d_, e_ = np.float32([math.cos(r), math.sin(r)]), np.float32([-math.sin(r), math.cos(r)]); o = np.float32([x, y])
        for a, b, g, co in ((-1, -.25, .13, "#2747e8"), (-.3, 0, .19, "#1c37c4")): cv2.fillConvexPoly(f, np.array([o+d_*L*a+e_*L*g, o+d_*L*b+e_*L*g*(1 if a < -.5 else 1.25), o+d_*L*b-e_*L*g*(1 if a < -.5 else 1.25), o+d_*L*a-e_*L*g]).astype(np.int32), hx(co), cv2.LINE_AA)
def d_esfera(c, f, d):
    """Esfera: tipo gris (luz al centro), croma (rueda de color), bolitas (racimo dorado), planeta (toma m con noche), cristal negro."""
    r = int(c.S(d["r"])*(1+d.get("crece", 0)*c.q)*c.ent(d, 10)); r = max(4, r); r0, r = r, min(r, 460); x, y = c.P(d.get("x", 0), d.get("y", 0)); N = 2*r; ti = d.get("tipo", "gris"); v, u = np.mgrid[-1:1:N*1j, -1:1:N*1j].astype(np.float32); R2 = np.sqrt(u*u+v*v); al = (np.clip((1-R2)*r*.8, 0, 1)*255).astype(np.uint8)
    if ti == "gris": g = np.clip(250-165*R2**1.5, 0, 255); im = cv2.merge([g]*3).astype(np.uint8)
    elif ti == "croma": h = np.zeros((N, N, 3), np.uint8); h[..., 0] = (np.degrees(np.arctan2(v, u)) % 360)/2; h[..., 1] = np.clip(R2*300, 0, 255); h[..., 2] = 255; im = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    elif ti == "planeta":
        im = foto(c.R, {**c.m(d.get("m", 0)), "look": d.get("look")}, c.t, N, N, 1.1); z = np.sqrt(np.clip(1-R2**2, 0, 1)); L = d.get("luz", (-.7, -.3, .5)); l = np.clip(u*L[0]+v*L[1]+z*L[2], 0, 1)**.8; fr = np.clip(R2-.86, 0, 1)*5*np.clip(u*L[0]+v*L[1]+.2, 0, 1); im = np.clip(im*(l*1.35+.02)[..., None]+fr[..., None]*np.array(hx(d.get("aura", "#6fb7ff")), np.float32), 0, 255).astype(np.uint8); g = np.zeros_like(f); cv2.circle(g, (int(x), int(y)), r0, hx(d.get("aura", "#6fb7ff")), max(2, r//30), cv2.LINE_AA); f[:] = cv2.addWeighted(f, 1, desenfoca(g, r*.08), .55, 0)
    pega(f, np.dstack([im, al]), x, y, 1, r0/r)
def d_bolitas(c, f, d):
    """Esfera hecha de bolitas doradas que gira despacio."""
    N = 170; r = c.S(d["r"])*(.75+.25*c.ent(d, 14)+.1*c.q); x, y = c.P(d.get("x", 0), d.get("y", 0)); k = np.arange(N)+.5; ph = np.arccos(1-2*k/N); th = math.pi*(1+5**.5)*k+c.t*.5; P = np.stack([np.cos(th)*np.sin(ph), np.cos(ph), np.sin(th)*np.sin(ph)], 1); P *= (1+.05*np.sin(k*7.3))[:, None]; b = max(3, int(r*.115)); yy, xx = np.mgrid[-1:1:(4*b)*1j, -1:1:(4*b)*1j].astype(np.float32); R2 = np.hypot(xx, yy); l = np.clip(.95-.62*np.hypot(xx+.3, yy+.35), .1, 1)**1.2; co = np.array(hx(d.get("col", "#f0c777")), np.float32); s = np.dstack([np.clip(l[..., None]*co+np.clip(.25-np.hypot(xx+.35, yy+.4), 0, 1)[..., None]*500, 0, 255), np.clip((1-R2)*2*b*.7, 0, 1)*255]).astype(np.uint8); s = cv2.resize(s, (2*b, 2*b), interpolation=cv2.INTER_AREA)
    for a in np.argsort(P[:, 2]):
        if P[a, 2] < -.35: continue
        q = s.copy(); q[..., :3] = (q[..., :3]*(.35+.65*(P[a, 2]+1)/2)).astype(np.uint8); pega(f, q, x+P[a, 0]*r, y+P[a, 1]*r)
def linea_de(r, col, sep=1.):
    """Dibujo de línea sacado del propio objeto 3D: contorno y aristas."""
    a = r[..., 3]; g = cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2GRAY); g = np.where(a > 40, g, 255 if g[a > 40].mean() < 128 else 0).astype(np.uint8); e = cv2.max(cv2.Canny(g, 26, 70), cv2.Canny(a, 60, 160)); e = cv2.GaussianBlur(cv2.dilate(e, np.ones((2, 2), np.uint8)), (0, 0), .7); return np.dstack([np.zeros_like(r[..., :3])+np.uint8(hx(col)), cv2.convertScaleAbs(e, alpha=1.5)])
def d_plano_objeto(c, f, d):
    """El mismo objeto como dibujo técnico: línea, ejes, cotas y etiquetas mono; n objeto o «planta» (planta arquitectónica)."""
    co = d.get("col", "#ffffff"); x, y = c.P(d.get("x", 0), d.get("y", 0)); h = c.S(d["h"])*(1+d.get("crece", 0)*c.q); q = cl((c.t-d.get("t", 0))/max(.01, d.get("dur", .01))); k = hx(co); g1 = max(1, int(c.U*.0016)); C2 = tuple(int(v) for v in k); lay = np.zeros_like(f); al = np.zeros(f.shape[:2], np.uint8)
    def seg(a, b, g=1, v=255): cv2.line(al, (int(x+a[0]*h), int(y+a[1]*h)), (int(x+b[0]*h), int(y+b[1]*h)), v, max(1, int(g*g1)), cv2.LINE_AA)
    if d["n"] == "planta":
        for a, b, g in [((-.62, -.44), (.62, -.44), 3), ((.62, -.44), (.62, .44), 3), ((.62, .44), (-.62, .44), 3), ((-.62, .44), (-.62, -.44), 3), ((-.2, -.44), (-.2, .1), 2), ((-.62, -.05), (-.34, -.05), 2), ((-.2, .1), (-.34, .1), 2), ((.1, .44), (.1, .02), 2), ((.1, .02), (.36, .02), 2), ((.5, .02), (.62, .02), 2), ((-.62, .22), (-.1, .22), 2), ((.24, -.44), (.24, -.14), 2)]: seg(a, b, g)
        for a in range(-7, 8): seg((a*.1, -.58), (a*.1, .58), 1, 60); seg((-.76, a*.075), (.76, a*.075), 1, 60)
        for a, b, r0 in ((-.34, -.05, 0), (.36, .02, 90), (-.1, .22, 180)): cv2.ellipse(al, (int(x+a*h), int(y+b*h)), (int(.12*h),)*2, r0, 0, 90, 200, g1, cv2.LINE_AA)
        for a, b in ((-.42, -.25), (.42, -.28), (.36, .24), (-.34, .34)): cv2.rectangle(al, (int(x+(a-.06)*h), int(y+(b-.035)*h)), (int(x+(a+.06)*h), int(y+(b+.035)*h)), 190, g1, cv2.LINE_AA)
    else:
        r = pieza(d["n"]); r = r[:, :r.shape[0]]; r = cache(("lin", d["n"], int(h)), lambda: linea_de(cv2.resize(r, (int(h), int(h)), interpolation=cv2.INTER_AREA), "#ffffff")); pega(lay, r, x, y); al = lay[..., 0].copy()
        for a in (-.36, 0, .36): seg((a, -.56), (a, .56), 1, 70); seg((-.62, a), (.62, a), 1, 70)
        for a in (-1, 1): seg((-.4, a*.5), (.4, a*.5), 1, 190); seg((-.4, a*.5-.015), (-.4, a*.5+.015), 1, 220); seg((.4, a*.5-.015), (.4, a*.5+.015), 1, 220)
    if q < 1: al[:, int(c.W*(.1+.85*q)):] = 0
    f[:] = mezcla(f, np.full_like(f, k), al)
    for b, t in enumerate(("ESC 1:20", "CORTE A–A", "Ø 0.42")): pega(f, tx(t, "m", h*.026, co), x+h*(.44 if c.V else .56), y+h*(-.3+.16*b), .8*q, an="l")
def d_hoja(c, f, d):
    """Hoja impresa: periódico con canto de color corrido o página con clip y nota; tit titular, foto m opcional."""
    e = c.ent(d, 10); w, h = int(c.S(d["w"])*c.kw/c.k), int(c.S(d["h"])); x, y = c.P(d.get("x", 0), d.get("y", 0)); T_ = d.get("tit", "")
    def mk():
        im = papel(c.R, w, h, d.get("col", "#f3f1ec"), .08, False); m = int(w*.08); u = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); 
        if d.get("cabeza"): t = tx(d["cabeza"], "p", w*.115, "#26262a"); t = t if t.shape[1] < w*.88 else cv2.resize(t, None, fx=w*.88/t.shape[1], fy=w*.88/t.shape[1], interpolation=cv2.INTER_AREA); pega(im, t, w/2, h*.16); cv2.line(im, (m, int(h*.27)), (w-m, int(h*.27)), (60, 60, 64), max(1, w//260)); cv2.line(im, (m, int(h*.285)), (w-m, int(h*.285)), (60, 60, 64), 1)
        if d.get("rayas", 1):
            yy = int(h*d.get("y0", .62)); r = rnd("hj", T_)
            while yy < h*.93:
                xx = m
                while xx < w-m*1.6: l = int(w*r.uniform(.03, .1)); cv2.line(im, (xx, yy), (min(w-m, xx+l), yy), (176, 174, 172), max(1, w//170)); xx += l+int(w*.016)
                yy += int(h*.042)
        r = tarjeta(im, 0, rz=d.get("rz", 0)); return r
    r = cache(("hoja", c.esc, d.get("cabeza"), w, h, d.get("rz", 0)), mk); z = 1.12-.12*e
    if d.get("filo"):       # canto cromático rojo / azul
        k = np.zeros_like(r); 
        for dx, co in ((-1, "#ff5a1e"), (1, "#1746ff")): k[..., :3] = hx(co); k[..., 3] = cv2.GaussianBlur(np.where(r[..., 3] > 250, 255, 0).astype(np.uint8), (0, 0), 1.6); pega(f, k, x+dx*c.U*.013, y+dx*c.U*.007, e*.95, z)
    pega(f, r, x, y+(1-e)*c.U*.3, e, z)
def d_clip(c, f, d):
    x, y = c.P(d["x"], d["y"]); h = c.S(d["h"]); co = (70, 70, 74); g = max(2, int(h*.05))
    for a, b in ((.5, 1.), (.32, .72)): cv2.ellipse(f, (int(x), int(y-h*b*.36)), (int(h*a*.3), int(h*a*.3)), 0, 180, 360, co, g, cv2.LINE_AA); cv2.ellipse(f, (int(x), int(y+h*b*.3)), (int(h*a*.3), int(h*a*.3)), 0, 0, 180, co, g, cv2.LINE_AA); [cv2.line(f, (int(x+s*h*a*.3), int(y-h*b*.36)), (int(x+s*h*a*.3), int(y+h*b*.3)), co, g, cv2.LINE_AA) for s in (-1, 1)]
def d_pausa(c, f, d):
    """Dos barras o cualquier rectángulo gris con trama de renglones y halo."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); h = int(c.S(d["h"])*c.ent(d, 8)); w = int(h*.36)
    if h < 6: return
    a = np.zeros((h*2, h*2), np.float32); [a.__setitem__((slice(h//2, h//2+h), slice(int(h+s*w*.72-w/2), int(h+s*w*.72+w/2))), 1.) for s in (-1, 1)]; ln = np.where((np.arange(h*2)//max(1, h//60)) % 2 == 0, 1., .74)[:, None]; g = cv2.GaussianBlur(a, (0, 0), h*.07); pega(f, np.dstack([np.full((h*2, h*2, 3), 118, np.uint8), np.clip((a*ln*.95+g*.55*(1-a))*255, 0, 255).astype(np.uint8)]), x, y)
def d_icono(c, f, d):
    """Persona, botón o corazón en gris con trama."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); h = c.S(d["h"])*(1.0 if not d.get("bota") else 1+.14*math.sin(min(1, (c.t-d.get("t", 0))*4)*math.pi)); e = c.ent(d, 6); N = int(h*1.6)//2*2; m = np.zeros((N, N), np.uint8); o = N//2; t = d.get("tipo", "persona")
    if t == "persona": cv2.circle(m, (o, int(o-h*.24)), int(h*.2), 255, -1, cv2.LINE_AA); cv2.ellipse(m, (o, int(o+h*.42)), (int(h*.42), int(h*.4)), 0, 180, 360, 255, -1, cv2.LINE_AA)
    elif t == "corazon": P = [(16*math.sin(a)**3, -(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0, 2*math.pi, 60)]; cv2.fillPoly(m, [(np.float32(P)*h/36+o).astype(np.int32)], 255, cv2.LINE_AA)
    elif t == "boton": r = h*.5; q = h*.13; g = max(2, int(h*.06)); P = [(o+sx*(r-q)+q*math.cos(a), o+sy*(r-q)+q*math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0+90, 8))]; cv2.polylines(m, [np.int32(P)], True, 255, g, cv2.LINE_AA); [cv2.line(m, a, b, 255, g, cv2.LINE_AA) for a, b in (((int(o-h*.2), o), (int(o+h*.2), o)), ((o, int(o-h*.2)), (o, int(o+h*.2))))]
    a = m.astype(np.float32)/255
    if d.get("trama", t == "persona"): a = np.clip(a*np.where((np.arange(N)//max(1, N//110)) % 2 == 0, .92, .68)[:, None]+cv2.GaussianBlur(a, (0, 0), h*.05)*.3*(1-a), 0, 1)
    pega(f, np.dstack([np.zeros((N, N, 3), np.uint8)+np.uint8(hx(d.get("col", "#77757a"))), (a*255).astype(np.uint8)]), x, y, e)
def d_noticia(c, f, d):
    """Rótulo de noticiero propio: bloque de color, titular y cintillo que corre."""
    W, H, U = c.W, c.H, c.U; e = c.ent(d, 8); y = H*(.74 if not c.V else .66); w = W*(.62 if not c.V else .86)*e; x0 = W*.07; co = hx(d.get("col", "#17407a")); h = U*.09; cv2.rectangle(f, (int(x0), int(y-h/2)), (int(x0+w), int(y+h/2)), co, -1); cv2.rectangle(f, (int(x0), int(y-h/2)), (int(x0+U*.018), int(y+h/2)), hx("#d8161c"), -1); cv2.rectangle(f, (int(x0), int(y-h*.95)), (int(x0+U*.3*e), int(y-h/2)), (245, 245, 245), -1)
    if e > .6: pega(f, tx(d["kicker"], "n", U*.028, "#17171a"), x0+U*.02, y-h*.72, e, an="l"); t = tx(d["tit"], "n", U*.046, "#ffffff"); t = t if t.shape[1] < w-U*.06 else cv2.resize(t, None, fx=(w-U*.06)/t.shape[1], fy=(w-U*.06)/t.shape[1], interpolation=cv2.INTER_AREA); pega(f, t, x0+U*.036, y, e, an="l")
    cv2.rectangle(f, (0, int(y+h*.62)), (W, int(y+h*1.05)), (16, 16, 18), -1); pega(f, tx("  ·  ".join([d.get("cinta", "el taller queda en manos del prestamista")]*4), "f", U*.024, "#e8e8e8"), W*.02-c.t*U*.2, y+h*.83, .9, an="l")
def d_panel_led(c, f, d):
    """Set de estudio dibujado: anillos y trazos de color sobre azul noche, para que la toma quede en pantalla."""
    W, H, U = c.W, c.H, c.U; r = rnd("set", c.esc, c.j); g = np.zeros_like(f)
    for b in range(5): cv2.ellipse(g, (int(W*d.get("cx", .3)), int(H*.5)), (int(U*(.35+.13*b)),)*2, 0, r.uniform(0, 360)+c.t*30*(1 if b % 2 else -1), r.uniform(80, 250)+c.t*30, hx(("#1f6fe0", "#e8a21a", "#2f9fe8")[b % 3]), max(2, int(U*.016)), cv2.LINE_AA)
    f[:] = cv2.add(f, cv2.convertScaleAbs(cv2.add(g, desenfoca(g, U*.02)), alpha=.65))
def d_circuito(c, f, d):
    """Pistas de placa que se dibujan solas con puntos de luz; col, n, a."""
    W, H, U = c.W, c.H, c.U; k = d.get("esc", 1); lay = np.zeros((H, W), np.uint8); r = rnd("pcb", d.get("sem", 1)); G = U*.045*k; q = cl((c.t-d.get("t", 0))/d.get("dur", .8)); z = c.z*(1+d.get("crece", 0)*c.q); pts = []
    def mk():
        P = []
        for _ in range(d.get("n", 70)):
            x, y = r.randint(-16, 16), r.randint(-14, 14); L = [(x, y)]; dx, dy = r.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            for _ in range(r.randint(2, 4)):
                m = r.randint(1, 5); L.append((L[-1][0]+dx*m, L[-1][1]+dy*m)); s = r.choice((-1, 1)); a = (dx+dy*s, dy+dx*s); L.append((L[-1][0]+a[0], L[-1][1]+a[1])); 
            P.append(L)
        return P
    for b, L in enumerate(cache(("pcb", d.get("sem", 1), d.get("n", 70)), mk)):
        A = (np.float32(L)*G*z+[W/2-c.cx*U*z, H/2-c.cy*U*z]); m = max(2, int(math.ceil(len(A)*q))); I = (A[:m]*8).clip(-3e5, 3e5).astype(np.int32); cv2.polylines(lay, [I], False, 190, max(1, int(U*.0022*z*k)), cv2.LINE_AA, 3); cv2.circle(lay, tuple(int(v) for v in A[0].clip(-9999, 9999)), max(2, int(U*.005*z*k)), 235, max(1, int(U*.0018*z)), cv2.LINE_AA)
        if b % 4 == 0: u = (c.t*1.1+b*.13) % 1*(len(A)-1); a = int(u); p = A[a]+(A[min(len(A)-1, a+1)]-A[a])*(u-a); cv2.circle(lay, tuple(int(v) for v in p.clip(-9999, 9999)), max(2, int(U*.006*z)), 255, -1, cv2.LINE_AA)
    g = cv2.add(lay, cv2.convertScaleAbs(desenfoca(lay, U*.008), alpha=.8)); f[:] = mezcla(f, np.full_like(f, hx(d.get("col", "#d8d8d8"))), cv2.convertScaleAbs(g, alpha=d.get("a", .8)))
def d_polvo(c, f, d):
    r = np.random.default_rng(5); n = d.get("n", 90); P = r.uniform(-1, 1, (n, 2)); z = r.uniform(.3, 1, n); col = d.get("col", "#ffffff")
    for a in range(n): x = c.W/2+((P[a, 0]+c.t*.05*z[a]) % 2-1)*c.W*.55*(1+.2*c.q*z[a]); y = c.H/2+((P[a, 1]-c.t*.04*z[a]) % 2-1)*c.H*.55; cv2.circle(f, (int(x), int(y)), max(1, int(c.U*.004*z[a]*d.get("tam", 1))), tuple(int(v*(.3+.7*z[a])) for v in hx(col)), -1, cv2.LINE_AA)
def d_retrato_fila(c, f, d):
    """Retícula de fotos: cols, filas, w, h, sep; cada una otra toma; bn, blur; entran por orden (paso)."""
    C, F = (d["cols"], d["filas"]) if c.igual else (d["filas"], d["cols"]); n = 0
    for b in range(F):
        for a in range(C): d_foto(c, f, {"m": d.get("m", 0)+n, "x": d.get("x", 0)+(a-(C-1)/2)*d["w"]*d.get("sep", 1.06), "y": d.get("y", 0)+(b-(F-1)/2)*d["h"]*d.get("sep", 1.06), "w": d["w"], "h": d["h"], "bn": d.get("bn"), "blur": d.get("blur", 0), "t": d.get("t", 0)+n*d.get("paso", 0), "nace": 0, "z": 1.3}) if c.t >= d.get("t", 0)+n*d.get("paso", 0) else None; n += 1
def d_letrero(c, f, d):
    """Caja de texto (etiqueta, enlace, corchetes de ficha): txt, tam, fondo, col."""
    if "tecla" in d: t = d["txt"][:int((c.t-d.get("t", 0))*d["tecla"])+1]
    else: t = d["txt"]
    x, y = c.P(d.get("x", 0), d.get("y", 0)); px = c.S(d["tam"]); r = tx(t, d.get("est", "f"), px, d.get("col", "#ffffff")); w0 = avance(d["txt"], d.get("est", "f"), px); h = px*1.7; cv2.rectangle(f, (int(x-w0/2-px*.6), int(y-h/2)), (int(x+w0/2+px*.6), int(y+h/2)), hx(d.get("fondo", "#0c0c0e")), -1); pega(f, r, x-w0/2-px*.1, y, an="l")
def d_publicacion(c, f, d):
    """Tarjeta de publicación genérica con marco hundido, corazón rojo y contadores."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); w, h = int(c.S(d.get("w", .82))), int(c.S(d.get("h", 1.12))); e = c.ent(d, 8)
    def mk():
        P = int(w*.06); r = int(w*.055); a = np.zeros((h+2*P, w+2*P), np.uint8); cv2.rectangle(a, (P+r, P), (P+w-r, P+h), 255, -1); cv2.rectangle(a, (P, P+r), (P+w, P+h-r), 255, -1); [cv2.circle(a, (P+u, P+v), r, 255, -1, cv2.LINE_AA) for u in (r, w-r) for v in (r, h-r)]; g = cv2.GaussianBlur(a, (0, 0), w*.02); im = np.full((*a.shape, 3), 120, np.uint8); im[a > 0] = (246, 243, 245); m = int(w*.045); y0, y1 = P+int(h*.1), P+int(h*.77); q = np.zeros(a.shape, np.uint8); cv2.rectangle(q, (P+m, y0), (P+w-m, y1), 255, -1); b = cv2.GaussianBlur(255-q, (0, 0), w*.018); im = np.where((q > 0)[..., None], (im*(1-.42*(b/255.)[..., None])).astype(np.uint8), im).astype(np.uint8); px = w*.036
        for a_ in range(3): cv2.circle(im, (P+int(w*(.9+.02*a_)), P+int(h*.05)), max(1, w//170), (120, 118, 120), -1, cv2.LINE_AA)
        Y = y1+int(h*.045); C = [(16*math.sin(t)**3, -(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in np.linspace(0, 2*math.pi, 40)]; cv2.fillPoly(im, [(np.float32(C)*w*.0016+[P+m+w*.025, Y]).astype(np.int32)], (36, 28, 226), cv2.LINE_AA); g2 = max(1, w//190); k = (92, 90, 92); cv2.circle(im, (P+m+int(w*.11), Y), int(w*.022), k, g2, cv2.LINE_AA); cv2.polylines(im, [(np.float32([[-1, -.8], [1, -.8], [-.1, 1], [-.25, 0], [-1, -.8]])*w*.024+[P+m+w*.19, Y]).astype(np.int32)], True, k, g2, cv2.LINE_AA); cv2.polylines(im, [(np.float32([[-.7, -1], [.7, -1], [.7, 1], [0, .4], [-.7, 1], [-.7, -1]])*w*.024+[P+w-m-w*.02, Y]).astype(np.int32)], True, k, g2, cv2.LINE_AA)
        for b_, (t, co, es) in enumerate((("9 311 me gusta", "#3a383c", "s"), ("tu libreta", "#4a484c", "s"), ("ver los comentarios", "#9b999e", "f"))): pega(im, tx(t, es, px, co), P+m, Y+w*.075+b_*px*1.5, an="l")
        return np.dstack([im, np.maximum(a, (g*.35).astype(np.uint8))])
    pega(f, cache(("pub", w, h), mk), x, y, e, 1+.02*c.q)
def d_tinte(c, f, d):
    """Color que sube desde abajo sobre el papel."""
    e = cl(c.q*d.get("vel", 1.4)+.15); a = np.clip((np.linspace(0, 1, c.H)-1+e*1.3)/.9, 0, 1)**1.2*d.get("a", .8); f[:] = np.clip(f*(1-a[:, None, None])+f*(np.float32(hx(d["col"]))/255.)*a[:, None, None], 0, 255).astype(np.uint8)
def d_ovalo(c, f, d):
    """Óvalo de luz sobre la pared; lo de afuera se apaga."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); yy, xx = np.mgrid[0:c.H, 0:c.W].astype(np.float32); a = np.clip((1.05-np.hypot((xx-x)/c.S(d["w"]), (yy-y)/c.S(d["h"])))/.12, 0, 1); f[:] = np.clip(f*(d.get("fuera", .45)+(1.5-d.get("fuera", .45))*a)[..., None], 0, 255).astype(np.uint8)
def d_arcos(c, f, d):
    """Dos arcos de color que muerden el cuadro por arriba y abajo: la tela que se encoge."""
    q = expo((c.i+1)/d.get("dur", 5))*d.get("hasta", .36); xx = np.linspace(0, c.W, 50); u = 1-((xx-c.W/2)/(c.W/2))**2
    for sg in (0, 1): y = c.H*q*(.12+.88*(u if d.get("panza", 1) else 1-u)); y = y if not sg else c.H-y; cv2.fillPoly(f, [np.vstack([np.stack([xx, y], 1), [[c.W, c.H*sg], [0, c.H*sg]]]).astype(np.int32)], hx(d["col"]), cv2.LINE_AA)
def d_reloj(c, f, d):
    """Reloj de bolsillo punteado a lápiz que gira despacio."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); r = int(c.S(d["r"])); N = r*4
    def mk():
        g = np.full((N, N), 255., np.float32); o = N//2; cv2.circle(g, (o, o), r, 60, -1, cv2.LINE_AA); cv2.circle(g, (o, o), int(r*.9), 246, -1, cv2.LINE_AA); cv2.circle(g, (o, o), int(r*.86), 120, max(1, r//50), cv2.LINE_AA); cv2.rectangle(g, (o-r//9, o-int(r*1.2)), (o+r//9, o-r), 70, -1); cv2.circle(g, (o, o-int(r*1.38)), int(r*.2), 60, max(2, r//16), cv2.LINE_AA)
        for a in range(60): u = math.radians(a*6); l = .72 if a % 5 == 0 else .8; cv2.line(g, *[(int(o+math.sin(u)*r*z), int(o-math.cos(u)*r*z)) for z in (l, .84)], 40, max(1, r//(30 if a % 5 == 0 else 70)), cv2.LINE_AA)
        for u, l, w in ((-52, .46, 18), (12, .66, 26)): u = math.radians(u); cv2.line(g, (o, o), (int(o+math.sin(u)*r*l), int(o-math.cos(u)*r*l)), 20, max(2, r//w), cv2.LINE_AA)
        cv2.circle(g, (o, o), r//16, 20, -1, cv2.LINE_AA); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); g -= np.clip((np.hypot(xx-o, yy-o)/r)**2, 0, 1)*np.clip((xx-o)*-.6+(yy-o)*.8, 0, r)/r*70*(np.hypot(xx-o, yy-o) < r); so = np.exp(-(np.hypot((xx-o+r*.75)/(r*1.15), (yy-o-r*.28)/(r*.8)))**2*1.6)*150*(np.hypot(xx-o, yy-o) > r); n = np.random.default_rng(3).random((N, N)); g = np.where(g-so < n*255, 34, 255); g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), .7); return np.dstack([np.full((N, N, 3), 30, np.uint8), (255-g).astype(np.uint8)])
    q = cache(("rel", r), mk); z = d.get("rz", -8)+16*c.q; pega(f, cv2.warpAffine(q, cv2.getRotationMatrix2D((N/2, N/2), z, 1), (N, N)), x, y, c.ent(d, 8))
def d_orbita(c, f, d):
    a = math.radians(d.get("f0", 0))+c.t*d.get("vel", 1); x, y = c.W/2+math.cos(a)*c.S(d["r"]), c.H/2+math.sin(a)*c.S(d["r"]); cv2.circle(f, (int(x), int(y)), int(c.S(d["b"])), hx(d.get("col", OSC)), -1, cv2.LINE_AA)
def d_rayas(c, f, d):
    """Fila de rayitas verticales que se comprime (regla)."""
    q = io((c.t-d.get("t", 0)-.25)/d.get("dur", 1)); a, b = d["w"]; w = a+(b-a)*q; n = d["n"]; v = int(cl((c.t-d.get("t", 0))/.3)*n)
    for k in range(v): x, y = c.P(d["x"]+w*k/(n-1), d["y"]); h = c.S(d["h"]); cv2.line(f, (int(x*8), int((y-h/2)*8)), (int(x*8), int((y+h/2)*8)), hx(d.get("col", OSC)), max(1, int(c.U*.0032)), cv2.LINE_AA, 3)
def d_orbitan(c, f, d):
    """Decenas de piezas oscuras que vuelan en círculo alrededor del objeto con desenfoque de giro; brincos de velocidad al principio."""
    r = np.random.default_rng(12 if d.get("frente") else 5); n = d["n"]; q = c.t; vel = 3.2*max(0, 1-q/1.1)+.55; an0 = 2.4*min(q, 1.1)*(1-min(q, 1.1)/2.2)*1.6+.55*q; z = pieza(d["obj"]); zz = z[:, :z.shape[0]]
    for a in range(n):
        rr = r.uniform(.34, 1.05) if not d.get("frente") else r.uniform(.12, .7); an = r.uniform(0, 6.283)+an0*(1.2-.5*rr); x, y = c.P(math.cos(an)*rr*.95, math.sin(an)*rr*1.15); h = max(14, int(c.S(r.uniform(.16, .26) if not d.get("frente") else r.uniform(.2, .3))))//8*8; g = int(r.uniform(0, 12)+q*vel*4) % 12; b = 1 if vel > 1.6 else 0
        def mk(h=h, g=g, b=b): t = cv2.resize(zz, (h, h), interpolation=cv2.INTER_AREA); t = cv2.warpAffine(t, cv2.getRotationMatrix2D((h/2, h/2), g*30, 1), (h, h)); t[..., :3] = cv2.convertScaleAbs(t[..., :3], alpha=.75); return cv2.GaussianBlur(t, (0, 0), h*(.07 if b else .018)+.4)
        pega(f, cache(("orb", d["obj"], h, g, b), mk, 400), x, y)
def d_punto(c, f, d):
    """Punto de color que hace de cursor: va por delante de lo tecleado."""
    if c.t < d.get("t", 0): return
    px = c.S(d["tam"]); n = int((c.t-d.get("t", 0))*d["tecla"])+1; t = d["txt"][:n]; x, y = c.P(d["x"], d["y"]); w = avance(t, d.get("est", "n" if d["tam"] > .1 else "s"), px); cv2.circle(f, (int(x+w+px*.38), int(y+px*.06)), int(c.S(d["r"])*(1+.12*math.sin(c.t*9))), hx(d["col"]), -1, cv2.LINE_AA)
def d_cuad(c, f, d):
    """Cuadrícula dibujada a mano."""
    r = rnd("cuad", 1); n = 11; x0, y0, w, h = d["x"]-d["w"]/2, d["y"]-d["h"]/2, d["w"], d["h"]; m = int(n*h/w)
    for a in range(n+1): j = r.uniform(-.004, .004); linea(c, f, [(x0+w*a/n+j, y0), (x0+w*a/n-j, y0+h)], cl(c.t*3-.05*a), .0016, (150, 156, 160))
    for a in range(m+1): j = r.uniform(-.004, .004); linea(c, f, [(x0, y0+h*a/m+j), (x0+w, y0+h*a/m-j)], cl(c.t*3-.03*a), .0016, (150, 156, 160))
def d_barras(c, f, d):
    """Marca propia chica: tres barras inclinadas."""
    x, y = c.P(d.get("x", 0), d.get("y", 0)); h = c.S(d["h"])
    for b in range(3): u, v = np.float32([.42, -.9])*h/2*(1+.25*(b-1)), np.float32([.9, .42])*h*.1; o = np.float32([x+(b-1)*h*.44, y]); cv2.fillConvexPoly(f, np.array([o-u-v, o-u+v, o+u+v, o+u-v]).astype(np.int32), (250, 250, 250) if b < 2 else hx(mm(c.R)["acento"]), cv2.LINE_AA)
def d_malla(c, f, d):
    """Terreno en malla de alambre visto en perspectiva."""
    n = 26; r = np.random.default_rng(4); z = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 2.2)*2.6; P = np.zeros((n, n, 2), np.float32); a = .5+c.t*.35
    for i in range(n):
        for j in range(n): u, v = (j/(n-1)-.5)*2.6, (i/(n-1)-.5)*2.6; X, Y = u*math.cos(a)-v*math.sin(a), u*math.sin(a)+v*math.cos(a); k = 1.5/(2.3+Y); P[i, j] = (c.W/2+X*k*c.U*.9, c.H*.5+(.36-z[i, j]*.34)*k*c.U*.75)
    co = hx(d.get("col", "#2c3a40"))
    for i in range(n): cv2.polylines(f, [(P[i]*8).astype(np.int32)], False, co, 1, cv2.LINE_AA, 3); cv2.polylines(f, [(P[:, i]*8).astype(np.int32)], False, co, 1, cv2.LINE_AA, 3)
def d_rejilla(c, f, d):
    """Retícula fina en plano 3D inclinado."""
    G = np.zeros((c.U, c.U, 3), np.uint8); s = c.U//14; co = hx(d.get("col", "#1f5a26"))
    for a in range(0, c.U, s): cv2.line(G, (a, 0), (a, c.U), co, 1); cv2.line(G, (0, a), (c.U, a), co, 1)
    f[:] = cv2.add(f, PE.warp(G, PE.quad(c.U, c.U, c.W, c.H, 1.7-.2*c.q, 0, 0, d.get("rz", -14)*(1-.5*c.q), 26, 18), c.W, c.H, cv2.BORDER_CONSTANT))
def d_lista(c, f, d):
    """Lista en pantalla con botones azules, dentro de la burbuja que ya llenó el cuadro."""
    e = c.ent(d, 8)
    if e <= 0: return
    x0 = c.W*(.52 if not c.V else .3); 
    for b in range(6): y = c.H*(.06+.17*b); pega(f, tx(("1.46 GB", "741 MB", "2.10 GB", "1.42 GB", "980 MB", "46 GB")[b], "f", c.U*.075, "#3a4350"), x0, y, e, an="l"); q = f[max(0, int(y-c.U*.05)):int(y+c.U*.05), int(x0+c.U*.36):int(x0+c.U*.8)]; q[:] = cv2.addWeighted(q, 1-e, np.full_like(q, hx("#2d5f9e")), e, 0); pega(f, tx("Bajar", "s", c.U*.05, "#ffffff"), x0+c.U*.42, y, e, an="l")
AD = {"lista": d_lista, "malla": d_malla, "rejilla": d_rejilla, "punto": d_punto, "cuad": d_cuad, "barras": d_barras, "orbitan": d_orbitan, "rayas": d_rayas, "orbita": d_orbita, "publicacion": d_publicacion, "tinte": d_tinte, "ovalo": d_ovalo, "arcos": d_arcos, "reloj": d_reloj, "foto": d_foto, "recorte": d_recorte, "bloque": d_bloque, "trazo": d_trazo, "circulo": d_circulo, "texto": d_texto, "micro": d_micro, "figura": d_figura, "multitud": d_multitud, "ojo": d_ojo, "objeto": d_objeto, "mano": d_mano, "simbolo": d_simbolo, "burbuja": d_burbuja, "haz": d_haz, "esfera": d_esfera, "bolitas": d_bolitas, "plano": d_plano_objeto, "hoja": d_hoja, "clip": d_clip, "pausa": d_pausa, "icono": d_icono, "noticia": d_noticia, "set": d_panel_led, "circuito": d_circuito, "polvo": d_polvo, "reticula": d_retrato_fila, "letrero": d_letrero}
def adornos(c, f, frente):
    for d in c.p.get("deco") or []:
        if not c.igual and c.V and d["k"] in ("foto", "recorte") and d.get("w", 0) >= 1.5 and "alt" not in d: d = {**d, "x": 0, "y": 0, "w": 1.02/c.kw, "h": 1.8/c.k}      # lo que llenaba el cuadro apaisado llena el vertical
        if not c.igual and "alt" in d: d = {**d, **d["alt"]}      # ajuste propio de la capa en el otro formato
        if bool(d.get("enc")) == frente and c.viva(d) and d.get("solo", "nv"[1] if 0 else ("v" if c.V else "h")) == ("v" if c.V else "h"): AD[d["k"]](c, f, d)
_B = {"vignette": 0, "grain": .012, "bloom": 0, "soft": .1, "ca": .001, "cap": 1}
ACABADO = {"blanco": _B, "puro": {**_B, "grain": 0}, "sucio": {**_B, "grain": .03}, "cuadricula": _B, "lienzo": {**_B, "grain": .03, "vignette": 0, "soft": .3, "ca": .0022}, "gris": _B, "": None}; ACABADO.pop("")
def remate(c, f):
    """Parches en negativo, giro de cámara, arrastre del viaje, filo RGB y puntuación final."""
    p = c.p; fo = p.get("fondos", [p.get("fondo", "")])[min(c.j, len(p.get("fondos", [0]))-1)] if c.s["scene"] == "mmc_lamina" else ""
    if fo.startswith("#") or fo == "negro" and p.get("limpio"): fo = "blanco"
    if p.get("acabado"): c.s["finish"] = p["acabado"]
    elif fo in ACABADO: c.s["finish"] = ACABADO[fo]      # el papel no lleva la viñeta ni el resplandor de las tomas
    for a in p.get("parches") or []:
        t, x, y, w, h, *mo = a; g = round((c.t-t)*c.fps)
        if 0 <= g < 2:
            X, Y = c.P(x, y) if not p.get("cam") else (c.W/2+x*c.U*c.sx, c.H/2+y*c.U*c.sy); x0, x1, y0, y1 = (int(v) for v in (max(0, X-w*c.U/2), min(c.W, X+w*c.U/2), max(0, Y-h*c.U/2), min(c.H, Y+h*c.U/2)))
            if x1 > x0 and y1 > y0: f[y0:y1, x0:x1] = 252 if mo and mo[0] == "blanco" else np.uint8([80, 82, 80])//1+0 if mo and mo[0] == "gris" else 255-cv2.convertScaleAbs(f[y0:y1, x0:x1], alpha=.9)
    v = math.hypot(*c.vel)
    if v > c.U*.02: f = PE.dir_blur(f, min(v*.75, c.U*.3), math.degrees(math.atan2(c.vel[1], c.vel[0])))
    r = p.get("giro")
    if r: a = r[0]+(r[1]-r[0])*(out(c.q) if p.get("frena") else c.q); z = 1+abs(math.sin(math.radians(a)))*.9*max(c.W, c.H)/min(c.W, c.H)*.55; M = cv2.getRotationMatrix2D((c.W/2, c.H/2), a, z if p.get("fondo") == "toma" else 1); f = cv2.warpAffine(f, M, (c.W, c.H), borderMode=cv2.BORDER_REFLECT_101)
    if p.get("filo"): d = max(1, int(c.U*.0028*p["filo"])); f = f.copy(); f[:, d:, 2] = f[:, :-d, 2].copy(); f[:, :-d, 0] = f[:, d:, 0].copy()
    if p.get("viñeta"): f = orilla(f, .5)
    b = p.get("entra")
    if b and c.i == c.g and c.g < b: f = desenfoca(f, c.U*.05*(1-(c.g+1)/(b+1)))
    u = (p.get("puntf") or {}).get(str(c.j)); return puntua(f, u) if u else f
@escena
def lamina(R, s, i, k):
    """Lámina por capas: papel, negro o color con fotos, figuras, objetos, trazos y bloques de texto mixto (blanco #f6f3f7, 2–5 renglones escalonados, palabra nueva en 3–5 cuadros)."""
    c = Ctx(R, s, i); f = pon_fondo(c); adornos(c, f, False); textos(c, f); adornos(c, f, True); return remate(c, f)
@escena
def toma_punt(R, s, i, k):
    """Toma con puntuación de 1 cuadro: solarizado + blanco con líneas, mosaico + negativo arrastrado, recuadro que crece por corte, luz que parpadea; con bloques de texto que sobreviven al corte."""
    c = Ctx(R, s, i); f = plano(c) if c.p.get("fondo", "toma") == "toma" else pon_fondo(c); adornos(c, f, False); textos(c, f); adornos(c, f, True); return remate(c, f)

# ───────── muros, domos y contadores ─────────
@escena
def muro_celdas(R, s, i, k):
    """Muro de celdas (3×3 o 4×4) con hilos blancos: prende por celdas en 0.3–1.1 s, cambia de contenido tras el negativo, cámara de la celda central al total; tarjeta central y cifra que se escribe."""
    c = Ctx(R, s, i); W, H, U, p = c.W, c.H, c.U, c.p; N = int(p.get("lado", 3)); C, F = (N, N) if not c.V else (max(2, N-1) if N > 3 else 3, N+1 if N > 3 else 5); z0, z1 = p.get("z", [1.08, 1.]); q = io(c.q) if p.get("suave") else out(c.q); z = z0*(z1/z0)**q; cw, ch = W/C*z, H/F*z*(1 if not c.V else 1.); ox, oy = (C//2+.5)*cw, (F//2+.5)*ch; k_ = cl((z-1)/(max(C, F)-1)) if C % 2 == 0 or F % 2 == 0 else 0; f = np.full((H, W, 3), 7, np.uint8); on = p.get("prende"); se = sum(1 for a in p.get("cambia", []) if c.j >= a); cen = (C//2, F//2); r = rnd("mur", c.esc)
    ox += (W/2-ox)*0; ax, ay = W/2-(cen[0]+.5)*cw, H/2-(cen[1]+.5)*ch
    if z < N: ax += (((cen[0]+.5)-C/2)*cw)*cl(1-(z-1)/(N-1))**1.5; ay += (((cen[1]+.5)-F/2)*ch)*cl(1-(z-1)/(N-1))**1.5
    g = max(1, int(U*.004*min(2, z)))
    for b in range(F):
        for a in range(C):
            x0, y0 = ax+a*cw, ay+b*ch; es = (a, b) == cen; t0 = 0 if es or not on else on[0]+(on[1]-on[0])*r.random()
            if x0 > W or y0 > H or x0+cw < 0 or y0+ch < 0: continue
            e = cl((c.t-t0)*c.fps/4) if on else 1
            if es and p.get("tarjeta"):
                im = np.full((max(8, int(ch-g)), max(8, int(cw-g)), 3), hx(p["tarjeta"]), np.uint8); h_, w_ = im.shape[:2]; n = 40; v = np.array([(u/n)**2.2*.7+.05*math.sin(u*1.3)+.03*math.sin(u*.7) for u in range(n+1)]); m = max(2, int(n*cl(c.t/(c.d*.5)))); P = np.stack([w_*(.12+.76*np.arange(n+1)/n), h_*(.8-.62*v)], 1); cv2.polylines(im, [P[:m].astype(np.int32)], False, hx("#1d4a2c"), max(2, h_//70), cv2.LINE_AA)
            else: im = foto(R, c.m((b*C+a)*(1 if not se else 5)+se*3) if not (es and se == 0) else c.m(0), c.t, cw-g, ch-g, 1.05)
            if e < 1: im = cv2.convertScaleAbs(im, alpha=.12+.88*e)
            l = 1.12 if es else p.get("luz_orilla", .82)*1.28; im = cv2.convertScaleAbs(im, alpha=l) if l != 1 else im; h_, w_ = im.shape[:2]; X0, Y0 = int(x0+g/2), int(y0+g/2); a0, b0 = max(0, -X0), max(0, -Y0); a1, b1 = min(w_, W-X0), min(h_, H-Y0)
            if a1 > a0 and b1 > b0: f[Y0+b0:Y0+b1, X0+a0:X0+a1] = im[b0:b1, a0:a1]
    if p.get("hilos", 1):
        lay = np.zeros((H, W), np.uint8)
        for a in range(C+1): cv2.line(lay, (int(ax+a*cw), 0), (int(ax+a*cw), H), 210, g, cv2.LINE_AA)
        for b in range(F+1): cv2.line(lay, (0, int(ay+b*ch)), (W, int(ay+b*ch)), 210, g, cv2.LINE_AA)
        f = mezcla(f, np.full_like(f, 235), cv2.convertScaleAbs(lay, alpha=p["hilos"] if isinstance(p.get("hilos"), float) else .55))
    f = orilla(f, .7); cf = p.get("cifra")
    if cf:
        t0, d = p.get("tcifra", [.9, .9]); n = int(cl((c.t-t0)/d)*len(cf)); f = cv2.convertScaleAbs(f, alpha=1-.55*cl((c.t-t0)/.25)) if c.t > t0 else f
        if n > 0: px = min(U*.34, W*.92/avance(cf, "k", 1)); w = avance(cf, "k", px); r_ = tx(cf[:n], "k", px, "#ffffff", .06); pega(f, r_, W/2-w/2-px*.18, H/2, an="l")
    elif c.X and c.X[0]:
        px = U*.046; w = avance(c.X[0], "n", px)*1.1+px; y = H*(.82 if not c.V else .7); e = c.ent({"t": .25}, 7); cv2.rectangle(f, (int(W/2-w/2), int(y-px*.8)), (int(W/2-w/2+w*e), int(y+px*.8)), hx(p.get("color", "#c01818")), -1); pega(f, tx(c.X[0], "n", px), W/2, y, cl(e*2-1))
    return remate(c, f)
@escena
def domo(R, s, i, k):
    """Domo de 12–18 retratos encendidos uno por uno alrededor del rótulo, con halo de proyector; se rompe en tiras negras, se quema en rojo y vuelve con otro juego de fotos."""
    c = Ctx(R, s, i); W, H, U, p = c.W, c.H, c.U, c.p; f = np.full((H, W, 3), (6, 5, 8), np.uint8); A = p.get("actos") or ["prende"]; ac = A[min(c.j, len(A)-1)]; se = p.get("juego", 0)+sum(1 for a in A[:c.j+1] if a == "vuelve")*5; r = rnd("domo", 3); n = int(p.get("n", 14)); z = 1.12-.12*out(c.q)
    for a in range(n):
        an = 2*math.pi*a/n+r.uniform(-.1, .1); rr = 1+.32*(a % 2); x = W/2+math.cos(an)*W*(.36 if not c.V else .33)*rr*z; y = H/2+math.sin(an)*H*(.36 if not c.V else .31)*rr*z; t0 = r.random()*.55 if ac == "prende" and c.j == 0 else 0
        if c.t < t0: continue
        w = U*(.21-.03*(a % 2))*z; u = math.cos(an); im = foto(R, c.m(a+se), c.t, w, w*1.05, 1.35); im = PE.grade(im, {"stops": [[0, "#120500"], [.5, ("#b0602a", "#b0602a", "#2a9a94", "#a02a88")[a % 4 if a % 5 == 0 else 0]], [1, "#ffe9b8"]], "mix": .55}); q = np.float32([[x-w/2, y-w/2*(1+.14*u)], [x+w/2, y-w/2*(1-.14*u)], [x+w/2, y+w/2*(1-.14*u)], [x-w/2, y+w/2*(1+.14*u)]]); h_, w_ = im.shape[:2]; x0, y0 = np.floor(q.min(0)).astype(int); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), q-np.float32([x0, y0])); S = tuple((np.ceil(q.max(0))-[x0, y0]).astype(int)); PE.blit(f, np.dstack([cv2.warpPerspective(im, M, S), cv2.warpPerspective(np.full((h_, w_), 255, np.uint8), M, S)]), x0+S[0]/2, y0+S[1]/2, .8+.2*math.sin(c.g*1.7+a))
    if ac == "rojo": f = puntua(f, "rojo")
    f = cv2.addWeighted(f, 1, desenfoca(f, U*.022), .75 if ac != "rojo" else 1.1, 0)
    if c.X: e = c.ent({"t": p.get("trot", .3 if c.j == 0 and ac == "prende" else 0)}, 7); r_ = tx(c.X[0], "n", U*.11, p.get("crot", "#ffffff"), 0, .12); pega(f, r_, W/2, H*(.58 if not c.V else .55), e) if e > 0 else None
    if ac in ("tiras", "vuelve"):
        q = cl(c.i/(.55*c.s["dur"])) if ac == "vuelve" else 0; rr = rnd("tir", c.esc, c.g//2); y = 0
        while y < H:
            h = int(U*rr.uniform(.012, .05))
            if rr.random() < (.62 if ac == "tiras" else .55*(1-q)): x0 = int(rr.uniform(-.2, .7)*W); w = int(rr.uniform(.3, 1.)*W); f[y:y+h] = np.roll(f[y:y+h], int(U*rr.uniform(-.09, .09)), 1); f[y:y+h, max(0, x0):x0+w] = 4
            y += h
    d = max(1, int(U*.004)); f[:, d:, 2] = f[:, :-d, 2].copy(); return remate(c, f)
@escena
def contador(R, s, i, k):
    """Cifra que sube un valor por corte (o en curva) sobre tomas que cambian cada 1–8 cuadros; el primer valor puede ir en banda blanca; año, toneladas o tope con coma."""
    c = Ctx(R, s, i); W, H, U, p = c.W, c.H, c.U, c.p; f = plano(c); a, b = p["desde"], p["hasta"]; J = p.get("llega", c.jn-1); q = cl(c.j/max(1, J)) if c.jn > 1 else out(c.q); q = q if p.get("anual") else q**p.get("pot", .8); v = int(round(a+(b-a)*q)); r = rnd("ct", c.j); v = v if q >= 1 or q <= 0 or p.get("anual") else v-v % 100+r.randint(0, 99); t = p.get("pre", "")+(f"{v:,}" if not p.get("anual") else str(v))+p.get("suf", ""); est = p.get("est", "s"); tot = p.get("pre", "")+(f"{b:,}" if not p.get("anual") else str(b))+p.get("suf", ""); px = min(U*p.get("tam", .24), W*p.get("mw", .88)/avance(tot, est, 1)); y = H*(p.get("y", .5)); w = avance(t, est, px)
    if p.get("banda") and c.j == 0: cv2.rectangle(f, (int(W/2-w*.56), int(y-px*.62)), (W, int(y+px*.62)), (250, 250, 250), -1); pega(f, tx(t, est, px, OSC), W/2, y)
    else: pega(f, tx(t, est, px, p.get("color", "#ffffff"), .05), W/2, y)
    if p.get("rotulo") and c.j >= p.get("jrot", 0): pega(f, tx(p["rotulo"], p.get("erot", "h"), U*p.get("trot", .03)), W/2, y+px*.68)
    return remate(c, f)

# ───────── viajes y efectos de una sola toma ─────────
@escena
def concava(R, s, i, k):
    """Tarjeta cóncava: tela gris oscuro entre dos arcos blancos que se cierran como párpados en 0.7 s; sale en mosaico, negativo y acercamiento a la tela."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = lienzo(W, H, "tela").copy(); q = out(c.t/.55); b = H*(.02+.24*q); xx = np.linspace(0, W, 60); y = b-(b*.72)*(1-((xx-W/2)/(W/2))**2)*0-(np.abs((xx-W/2)/(W/2))**2)*b*.95+0; z = c.j
    if z <= 1:
        for sg in (0, 1): yy = y if not sg else H-y; P = np.vstack([np.stack([xx, yy], 1), [[W, 0 if not sg else H], [0, 0 if not sg else H]]]); cv2.fillPoly(f, [P.astype(np.int32)], (255, 255, 255), cv2.LINE_AA)
        if c.g < 3: cv2.line(f, (0, H//2), (W, H//2), (255, 255, 255), max(1, U//300))
    e = c.ent({"t": .1}, 6); pega(f, tx(c.X[0] if c.X else "", "s", U*.055), W/2, H/2, e) if c.X and e > 0 and z <= 1 else None; return remate(c, f)
@escena
def tela(R, s, i, k):
    """Tela carbón vacía: silencio visual con el puro subtítulo, 0.8–1.2 s."""
    c = Ctx(R, s, i); f = lienzo(c.W, c.H, "tela").copy(); x = int(c.W*(.12+.05*c.q)); cv2.line(f, (x, 0), (x-c.U//9, c.H), (58, 56, 56), 1, cv2.LINE_AA); return remate(c, f)
@escena
def tunel_ojo(R, s, i, k):
    """Planeta → iris → pupila: empuje continuo ×2.9 a través de dos formas redondas, por fundido, tras mosaico y negativos."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; g0 = sum((c.p.get("ini") or [0])); u = (c.p.get("punt") or {}).get(str(c.j)); q = cl(c.q)
    f = np.full((H, W, 3), (14, 8, 5), np.uint8); d_esfera(c, f, {"tipo": "planeta", "m": 1, "x": .42*(1-q), "y": .5*(1-q), "r": .75+1.1*q, "luz": (-.7, -.5, .35)}) if q < .62 else None
    a = cl((q-.3)/.28)
    if a > 0: z = 3.0+3.4*out((q-.3)/.7); im = cache(("tun", W, H), lambda: ojo_img(W, H, 0, 1, "#c0527c", zoom=4.)); k_ = z/4.; oy = H/2-.03*min(W/1.9, H/1.15)*4.; im = cv2.warpAffine(im, np.float32([[k_, 0, W/2*(1-k_)], [0, k_, oy*(1-k_)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); im = PE.grade(im, {"stops": [[0, "#05060c"], [.42, "#a8325e"], [.7, "#5fb4ec"], [1, "#fff2f6"]], "mix": .72}); f = cv2.addWeighted(f, 1-a, im, a, 0)
    return puntua(f, u) if u else orilla(f)
@escena
def cajas_ojo(R, s, i, k):
    """Ojo a cuadro completo y luego cajas cada vez más chicas (100, 82, 57, 38 % del ancho, 1–3 cuadros), cada una con otro color de ojo; el fondo alterna negro y blanco."""
    c = Ctx(R, s, i); W, H = c.W, c.H; j = c.j; w = (1, .82, .57, .57, .38, .38)[min(j, 5)]; co = ("#4d5a72", "#b0431c", "#1f8a74", "#2f7fc4", "#7a4a26", "#7a4a26")[min(j, 5)]; f = np.full((H, W, 3), 255 if j in (3, 4) else 0, np.uint8); a, b = int(W*w), int(H*w*(1 if not c.V else .62)); a, b = (W, H) if j == 0 else (a, b); im = cache(("cj", a, b, co), lambda: ojo_img(a, b, 0, 1, co, "#7c3a26" if j < 3 else "#c9927c", zoom=2.9 if j == 0 else 1.15))
    if j == 2: im = puntua(im, "termico")
    if j == 3: im = 255-im
    if j == 0: im = PE.warp(im, PE.quad(a, b, a, b, 1+.05*c.i/8), a, b) if c.i else im
    y0, x0 = (H-b)//2, (W-a)//2; f[y0:y0+b, x0:x0+a] = im; return remate(c, f)
@escena
def silueta_rostro(R, s, i, k):
    """Silueta con resplandor sobre ámbar que salta de escala (33, 100, 300 %) hasta llenar de luz; se vuelve ojos en alto contraste, negativo y positivo."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; j = c.j
    if j < 3 or c.jn < 5 and c.q < .6:
        z = (1, 2.4, 7)[min(j, 2)]*(1+.05*c.i); f = cache(("amb", W, H), lambda: (lambda yy: np.clip(np.dstack([np.full((H, W), 10.)+90*np.clip(yy-.7, 0, 1), 60+260*np.clip(yy-.62, 0, 1)**.7, 95+300*np.clip(yy-.6, 0, 1)**.6]), 0, 255).astype(np.uint8))(np.repeat(np.linspace(0, 1, H)[:, None], W, 1))).copy(); r = cuerpo("pie", int(U*.62), False, False).copy(); r = cv2.resize(r, None, fx=z, fy=z) if z < 3 else cv2.resize(r[r.shape[0]//5:r.shape[0]//2, r.shape[1]//3:r.shape[1]*2//3], None, fx=z, fy=z); r[..., :3] = hx("#fff3c4"); g = np.zeros_like(f); pega(g, r, W/2, H*(.52 if z < 3 else .5)); g = cv2.add(g, desenfoca(g, U*.05*min(2, z))); return remate(c, cv2.addWeighted(f, .8, desenfoca(g, U*.008*z), .8, 0))
    f = cv2.cvtColor(cache(("sro", W, H), lambda: ojo_img(W, H, .1, .9, "#2a2a2a", "#c8c8c8", zoom=1.7)), cv2.COLOR_BGR2GRAY); f = cv2.merge([cv2.convertScaleAbs(f, alpha=2.1, beta=-150)]*3); return remate(c, PE.grade(255-f if j % 2 else f, {"stops": [[0, "#120a00"], [1, "#ffe9a8"]], "mix": .8}))
@escena
def vidrio(R, s, i, k):
    """Estallido de vidrio: astillas con destello de arcoíris que salen del centro sobre negro, 0.9 s."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = np.zeros((H, W, 3), np.uint8); g = np.zeros_like(f); r = np.random.default_rng(8); q = expo((c.g+1)/12)*.8+.2*c.q
    for a in range(420):
        an = r.uniform(0, 2*math.pi); d = r.uniform(.02, 1.05)**1.7*q*U*1.05; l = U*r.uniform(.004, .034)*(.5+q); gi = an+r.uniform(-.5, .5)+c.t*r.uniform(-2, 2); x, y = W/2+math.cos(an)*d, H/2+math.sin(an)*d*.85; w = l*r.uniform(.1, .45); u, v = np.float32([math.cos(gi), math.sin(gi)]), np.float32([-math.sin(gi), math.cos(gi)]); o = np.float32([x, y]); P = np.array([o-u*l, o+v*w, o+u*l*.8, o-v*w*.6]).astype(np.int32); b = int(r.uniform(40, 235)); co = (b, b, b) if a % 9 else tuple(int(v) for v in cv2.cvtColor(np.uint8([[[r.integers(180), 210, 255]]]), cv2.COLOR_HSV2BGR)[0, 0]); cv2.fillConvexPoly(f if a % 9 else g, P, co, cv2.LINE_AA)
        if a % 3 == 0: cv2.polylines(f, [P], True, (255, 255, 255), 1, cv2.LINE_AA)
    g = desenfoca(g, U*.006); f = cv2.add(PE.zoom_blur(f, .05+.12*(1-c.q), 5), cv2.convertScaleAbs(cv2.add(g, desenfoca(g, U*.025)), alpha=1.6)); return remate(c, f)
@escena
def celulas(R, s, i, k):
    """La toma nocturna se discretiza en puntos LED y termina como autómata de celdas naranja y azul que crece."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; q = c.q; B = toma(R, c.m(0), c.t*2, W, H, 1.05+.1*q); B = PE.grade(B, {"stops": [[0, "#070a0a"], [.5, "#5a2418"], [1, "#ffd9a8"]], "mix": .5})
    if c.t < .18: return remate(c, B)
    cel = max(5, int(U*(.012+.022*io((c.t-.18)/max(.1, c.d-.2))))); nx, ny = W//cel+1, H//cel+1; q2 = cv2.resize(B, (nx, ny), interpolation=cv2.INTER_AREA).astype(np.float32); a = cl((c.t-.45)/.3); r = np.random.default_rng(int(c.t*8)); n = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (ny+40, nx+40)).astype(np.float32), (0, 0), 1.7)[int(c.t*6) % 30:][:ny, 5:5+nx]; n /= n.std()+1e-6; A = np.where((n > .25)[..., None], np.float32(hx("#ff9238")), np.float32(hx("#3a120c"))); A = np.where(((n < -.9) & (r.random((ny, nx)) < .5))[..., None], np.float32(hx("#4a78ff")), A); q2 = np.clip(q2*1.7+18, 0, 255)*(1-a)+A*a; f = cv2.resize(q2.astype(np.uint8), (nx*cel, ny*cel), interpolation=cv2.INTER_NEAREST)[:H, :W]
    m = cache(("cel", cel, W, H), lambda: (lambda u: (np.minimum(u[0], u[1]) > max(1, cel*.14)).astype(np.uint8)*255)((np.arange(H)[:, None]*np.ones((1, W)) % cel, np.arange(W)[None]*np.ones((H, 1)) % cel))); f = cv2.bitwise_and(f, cv2.merge([m]*3)); return remate(c, cv2.addWeighted(f, 1, desenfoca(f, U*.01), .35, 0))
@escena
def carita(R, s, i, k):
    """Carita de píxeles en caja de línea discontinua sobre azul noche, con puntos que orbitan; empuje ×1.24."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = np.full((H, W, 3), hx(c.p.get("color", "#120b35")), np.uint8); z = 1+.24*c.q; u = U*.014*z; g = np.zeros_like(f); o = np.float32([W/2, H/2]); bl = (255, 250, 246)
    def px(a, b, w=1, h=1): x, y = o+np.float32([a, b])*u; cv2.rectangle(g, (int(x), int(y)), (int(x+w*u*.82), int(y+h*u*.82)), bl, -1)
    ph = int(c.t*10) % 3
    for a in range(-9, 9):
        if (a+ph) % 3: px(a, -7); px(a, 6)
    for b in range(-7, 7):
        if (b+ph) % 3: px(-9, b); px(8, b)
    ab = 0 if int(c.t*10) % 11 == 5 else 1
    for a in (-5, 3): px(a, -3+(1-ab), 2, 2 if ab else .6)
    px(-1, 0); px(-3, 3); px(2, 3); [px(a, 3.6) for a in (-2, -1, 0, 1)]
    for a in range(5): an = c.t*2.4+a*1.256; px(math.cos(an)*14-.5, math.sin(an)*10-.5, 1.1, 1.1)
    return remate(c, cv2.add(cv2.add(f, desenfoca(g, U*.012)), g))
@escena
def una_imagen(R, s, i, k):
    """Una sola imagen exprimida: «losas» (retícula 3×3 con hilos negros cuyas losas se levantan en blanco y asientan; luego foto que gira y estalla en triángulos) · «latigo» (la cámara salta de zona en zona, zona nombrada iluminada, nombre en serif)."""
    c = Ctx(R, s, i); W, H, U, p = c.W, c.H, c.U, c.p; m = {**(c.m(0) or {"src": ""}), "fijo": 1}; m = {"src": RECURSO(p["img"]), "foco": [.5, .5], "fijo": 1} if p.get("img") else m; bn = {"stops": [[0, "#060606"], [.5, "#7c7c7c"], [1, "#f2f2f2"]], "mix": 1}
    bw_ = int(1.6*max(W, H*.75)); B = cache(("uimg", m["src"], W, H), lambda: cv2.convertScaleAbs(PE.grade(foto(R, m, 0, bw_, bw_*9/16, 1.0), bn), alpha=1.1)); BH, BW = B.shape[:2]; cen = lambda: B[:, (BW-int(BH*W/H))//2:(BW+int(BH*W/H))//2] if W/H < BW/BH else B
    if p.get("modo") == "latigo":
        Z = p["zonas"]; j = min(c.j, len(Z)-1); a, b = Z[max(0, j-1)], Z[j]; e = expo((c.i+1)/8) if j else 1; x, y = a[0]+(b[0]-a[0])*e, a[1]+(b[1]-a[1])*e; z = p.get("acerca", 2.1)*(1+.05*c.i/max(1, s["dur"])); k_ = z*(W/BW if not c.V else .62*H/BH); im = cv2.warpAffine(B, np.float32([[k_, 0, W/2-x*BW*k_], [0, k_, H/2-y*BH*k_]]), (W, H), borderMode=cv2.BORDER_REFLECT_101); v = abs(e-expo(c.i/8))*math.hypot((b[0]-a[0])*BW, (b[1]-a[1])*BH)*k_ if j else 0
        if v > U*.02: im = PE.dir_blur(im, min(v, U*.4), math.degrees(math.atan2((b[1]-a[1])*BH, (b[0]-a[0])*BW)))
        L = cache(("foco", W, H), lambda: (lambda yy, xx: (np.clip(1.25-np.hypot((xx-W*.5)/(U*.42), (yy-H*.54)/(U*.46)), 0, 1)**.7*255).astype(np.uint8))(*np.mgrid[0:H, 0:W].astype(np.float32))); f = mezcla(cv2.convertScaleAbs(im, alpha=.3), im, cv2.convertScaleAbs(L, alpha=cl(c.i/6)))
        if c.X: e = cl((c.i-1)/5); t = c.X[j % len(c.X)]; r = tx(t, "S", U*(.17 if not c.V else .19), "#f3f1ec", .04); r = borra(r, U*.02*(1-e)) if e < .9 and e > 0 else r; sd = -1 if j % 2 else 1; pega(f, r, W/2-(sd*U*.36 if not c.V else 0), H*(.42 if not c.V else .3), e)
        return remate(c, orilla(f, .4))
    t = c.t; bg = cache(("ubg", W, H, m["src"]), lambda: cv2.convertScaleAbs(desenfoca(cv2.resize(cen(), (W, H)), U*.03), alpha=.45)); f = bg.copy(); rz = 0; w = W*(.62+.12*cl(t/.5)) if t < 1.6 else W*(.98-.5*io((t-1.6)/1.5)) if t < 3.3 else W*.48
    if .5 < t < 1.6: w = W*(.74+.26*io((t-.5)/.7))
    rz = -10*io((t-1.7)/1.5) if t > 1.7 else 0; h = w*9/16
    tb = p.get("estalla", 3.3)
    if t < tb:
        im = cv2.resize(B, (int(w), int(h)), interpolation=cv2.INTER_AREA)
        if t > 1.55: im = comba(im, .05*cl((t-1.55)/.4)); r = cv2.copyMakeBorder(im, *(int(w*.1),)*4, cv2.BORDER_CONSTANT); r = cv2.warpAffine(r, cv2.getRotationMatrix2D((r.shape[1]/2, r.shape[0]/2), rz, 1), (r.shape[1], r.shape[0])); pega(f, r, W/2, H/2)
        else:
            x0, y0 = W/2-w/2, H/2-h/2; pega(f, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), W/2, H/2)
            if t > .45:
                g = max(1, U//300)
                for n_, (a, b) in enumerate(((1, 0), (2, 0), (0, 0), (2, 2), (0, 1), (1, 2), (0, 2), (2, 1), (1, 1))):
                    u = (t-.5-n_*.085)*c.fps
                    if 0 <= u < 5: q = u/5; X0, Y0 = x0+a*w/3, y0+b*h/3-(1-q)*h*.05; cv2.rectangle(f, (int(X0), int(Y0)), (int(X0+w/3), int(Y0+h/3)), (int(252-40*q),)*3, -1) if u < 2 else f.__setitem__((slice(max(0, int(Y0)), max(0, int(Y0+h/3))), slice(max(0, int(X0)), max(0, int(X0+w/3)))), cv2.convertScaleAbs(f[max(0, int(Y0)):max(0, int(Y0+h/3)), max(0, int(X0)):max(0, int(X0+w/3))], alpha=1, beta=110*(1-q)))
                for a in (1, 2): cv2.line(f, (int(x0+a*w/3), int(max(0, y0))), (int(x0+a*w/3), int(min(H, y0+h))), (10, 10, 10), g); cv2.line(f, (int(max(0, x0)), int(y0+a*h/3)), (int(min(W, x0+w)), int(y0+a*h/3)), (10, 10, 10), g)
    else:
        q = cl((t-tb)/.3); r = rnd("est", c.esc); im = cv2.resize(cen(), (W, H), interpolation=cv2.INTER_AREA)
        for a in range(26):
            an = 2*math.pi*a/26+r.uniform(-.1, .1); d = (.2+out(q)*1.25)*max(W, H)*.55; o = np.float32([W/2+math.cos(an)*d, H/2+math.sin(an)*d]); l = U*r.uniform(.1, .26); P = np.array([o+l*np.float32([math.cos(an+u+a), math.sin(an+u+a)]) for u in (0, 2.1, 4.1)]).astype(np.int32); mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [P], 255, cv2.LINE_AA); f = mezcla(f, im, mk)
        if c.X: tt = " ".join(c.X); r_ = tx(tt, "k", min(U*.2, W*.8/avance(tt, "k", 1)), "#ffffff", .06); r_ = PE.rgb_split(r_, 0) if 0 else r_; pega(f, r_, W/2, H/2+U*.02*((c.g % 3)-1))
    return remate(c, f)
@escena
def dato_polvo(R, s, i, k):
    """El dato se hace dibujo: dígito enorme que cambia cada 2–3 cuadros → fila de operadores que se abre → se deshace en polvo → el polvo se reagrupa como la frase siguiente."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = lienzo(W, H, "gris").copy(); q = c.q; fr = c.X[-1] if c.X else "Y esa idea"; col = "#222226"
    if len(c.X) > 1 and c.t < c.d*.74: a_ = min(len(c.X)-2, int(c.t/(c.d*.74)*(len(c.X)-1))); pega(f, tx(c.X[a_], "s", U*.062, col), W/2, H*(.76 if not c.V else .62))
    if q < .2: d = "01"[(c.g//3) % 2]; pega(f, tx(d, "n", U*.46, col), W/2, H*.46); return remate(c, f)
    if q < .41:
        e = expo((q-.2)/.14); op = "+ × = + ×".split()
        for a, o in enumerate(op): pega(f, tx(o, "n", U*(.2 if not c.V else .17), col), W/2+(a-2)*U*(.27 if not c.V else .19)*e, H*.46, e if a != 2 else 1)
        return remate(c, desenfoca(f, U*.02*cl((q-.36)/.05)))
    def pts(kind):
        m = np.zeros((H, W), np.uint8)
        if kind: r = tx(fr, "n", U*(.085 if not c.V else .1), "#ffffff"); z = np.zeros((H, W, 3), np.uint8); pega(z, r, W/2, H/2); m = z[..., 0]
        else:
            z = np.zeros((H, W, 3), np.uint8); [pega(z, tx(o, "n", U*(.2 if not c.V else .17), "#ffffff"), W/2+(a-2)*U*(.27 if not c.V else .19), H*.46) for a, o in enumerate("+ × = + ×".split())]; m = z[..., 0]
        y, x = np.nonzero(m > 120); r = np.random.default_rng(6); a = r.integers(0, len(x), 5200); return np.stack([x[a], y[a]], 1).astype(np.float32)
    A, B = cache(("pA", W, H), lambda: pts(0)), cache(("pB", W, H, fr), lambda: pts(1)); r = cache(("pr", W, H), lambda: np.random.default_rng(9).normal(0, 1, (5200, 3)).astype(np.float32)); u = (q-.41)/.59; e, v = out(u/.3), io((u-.42)/.3); nube = np.float32([W/2, H/2])+r[:, :2]*[W*.26, H*.2]+np.stack([np.sin(r[:, 2]*3+c.t*2), np.cos(r[:, 2]*2+c.t*2)], 1)*U*.02; P = A+(nube-A)*e; P = P+(B-P)*v; al = cl((u-.7)/.08); I = P.astype(np.int32); ok = (I[:, 0] > 0) & (I[:, 0] < W-2) & (I[:, 1] > 0) & (I[:, 1] < H-2); I = I[ok]; a_ = .85*(1-al); s_ = 2 if U > 700 else 1
    for dx in range(s_):
        for dy in range(s_): f[I[:, 1]+dy, I[:, 0]+dx] = (f[I[:, 1]+dy, I[:, 0]+dx]*(1-a_)+34*a_).astype(np.uint8)
    if al > 0: pega(f, tx(fr, "n", U*(.085 if not c.V else .1), col), W/2, H/2, al)
    return remate(c, f)
@escena
def viaje_circuito(R, s, i, k):
    """Viaje continuo en negro: circuito a tiza con interruptores y foco → placa de pistas con luz que corre → túnel de columnas de 0 y 1; tres capas que se relevan con fundido y desenfoque; palabra al final."""
    c = Ctx(R, s, i); W, H, U, q = c.W, c.H, c.U, c.q; f = lienzo(W, H, "negro").copy()
    def capa(n):
        g = lienzo(W, H, "negro").copy(); K = max(.8, .85+.0*n)
        if n == 0:
            z = .92+1.5*max(0, q-.05)**1.3*2.2; jit = rnd("tz", int(c.t*8)); V = lambda x, y: (W/2+(x-.2*(z-1)*.4)*U*z, H/2+y*U*z); co = (225, 228, 230); th = max(1, int(U*.004*z))
            def ln(P, col=co): cv2.polylines(g, [np.array([V(x+jit.gauss(0, .0008), y+jit.gauss(0, .0008)) for x, y in P]).astype(np.int32)], False, col, th, cv2.LINE_AA)
            kx = .62 if not c.V else .4
            ln([(-kx, .0), (-kx*.62, 0), (-kx*.62, -.16), (-.12, -.16)]); ln([(-kx*.62, 0), (-kx*.62, .16), (-.12, .16)]); 
            for y in (-.16, .16): ln([(-.12, y), (.02, y-.07*(1 if (y < 0 or q < .12) else 0))]); ln([(.04, y), (.2, y), (.2, 0)]); [cv2.circle(g, tuple(int(v) for v in V(x, y)), max(2, int(U*.008*z)), co, -1, cv2.LINE_AA) for x in (-.12, .04)]
            ln([(.2, 0), (kx*.7, 0)]); ln(_cir(kx*.7+.07, 0, .07)); ln(_cir(kx*.7+.07, 0, .03)); ln([(kx*.7+.14, 0), (kx+.1, 0), (kx+.1, .3), (-kx, .3), (-kx, 0)]); [pega(g, tx(t, "a", U*.07*z, "#e9ecec"), *V(x, y)) for t, x, y in (("A", -.05, -.27), ("B", -.05, .06), ("A o B", 0, -.36))]; gl = np.zeros_like(g); cv2.circle(gl, tuple(int(v) for v in V(kx*.7+.07, 0)), int(U*.07*z), (120, 200, 255), -1); g = cv2.add(g, cv2.convertScaleAbs(desenfoca(gl, U*.03), alpha=.7*cl((q-.12)*12)))
        elif n == 1: c.z = .5+2.6*(1-io((q-.28)/.2))+.5*max(0, q-.5); d_circuito(c, g, {"esc": 1., "n": 80, "dur": .3, "a": .95}); c.z = 1
        else:
            r = np.random.default_rng(4); L = []
            G = [tx(ch, "m", U*.05, "#e8eef0") for ch in "01"]; n_ = 150; an = r.uniform(0, 2*math.pi, n_); rr = r.uniform(.3, 1.2, n_); z0 = r.uniform(0, 1, n_)
            for a in range(n_):
                z = (z0[a]-c.t*.28) % 1; pr = .28/(z+.12); x = W/2+math.cos(an[a])*rr[a]*pr*W*.55; 
                if abs(x-W/2) > W*.6: continue
                y0 = H/2+math.sin(an[a])*rr[a]*pr*H*.4
                for b in range(7): pega(g, G[(a*3+b*5+int(c.t*10+a)) % 2], x, y0+(b-3)*U*.05*pr*1.05, min(1, .15+(1-z)*.9)*(1-abs(b-3)*.14), min(2.4, pr*.75))
            g = PE.zoom_blur(g, .06, 5)
        return g
    a, b = cl((q-.3)/.08), cl((q-.63)/.08); g = capa(0) if a <= 0 else capa(1) if a >= 1 and b <= 0 else capa(2) if b >= 1 else None
    if g is None: A, B, e = (capa(0), capa(1), a) if a < 1 else (capa(1), capa(2), b); g = cv2.addWeighted(desenfoca(PE.zoom_blur(A, .15*e, 5), U*.03*e), 1-e, desenfoca(B, U*.03*(1-e)), e, 0)
    f = g
    if c.X and q > .8: e = c.ent({"t": .8*c.d}, 6); pega(f, tx(c.X[0], "n", U*.12, "#ffffff", .05), W/2, H/2, e)
    return remate(c, f)
COD = ["def y(a, b):", "    return a and b", "class Compuerta:", "    def __init__(self, entrada):", "        self.entrada = entrada", "        self.salida = None", "    def evalua(self):", "        for a, b in self.entrada:", "            if a == 1 and b == 1:", "                self.salida = True", "            elif a or b:", "                self.salida = not (a and b)", "        return self.salida", "tabla = [(0, 0), (0, 1), (1, 0), (1, 1)]", "for fila in tabla:", "    circuito = Compuerta([fila])", "    print(fila, circuito.evalua())", "assert not (True and False)", "x = {'verdadero': 1, 'falso': 0}"]
@escena
def codigo(R, s, i, k):
    """Código propio en plano 3D con profundidad de campo: cambia de pantalla y acercamiento en cada corte de 4–8 cuadros; el texto corre a saltos; palabra 2.2× al centro."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; j = c.j; S = int(U*1.5); r = rnd("cod", c.esc, j)
    def mk():
        f = np.zeros((S, S, 3), np.uint8)+4; px = S*.031
        for a in range(27): l = COD[(a*7+j*5) % len(COD)]; co = ("#d9dde2", "#c9cf8e", "#9fb6d8", "#e8e8e8", "#8e9298")[(a*3+j) % 5]; pega(f, tx(l, "m", px, co), S*.05+(a % 4)*S*.03, S*(.03+a*.036), .95, an="l")
        return f
    B = np.roll(cache(("cod", c.esc, j, S), mk), -int(c.g*S*.004)-int(c.g//5*S*.02), 0); z = (1.25, 1.5, 1.75, 1.35, 2.0)[j % 5]*(1+.12*c.i/max(1, s["dur"])); f = PE.warp(B, PE.quad(S, S, W, H, z, r.uniform(-.06, .06), 0, r.uniform(-3, 3), 14, -24 if j % 2 else 22), W, H, cv2.BORDER_CONSTANT); f = PE.tilt_dof(f, 1.2, "x", .45 if j % 2 else .55, .22); f = cv2.addWeighted(f, 1.15, desenfoca(f, U*.012), .6, 0)
    if c.p.get("deshace") and c.q > .55: e = (c.q-.55)/.45; f = cv2.blur(f, (max(1, int(W*.2*e)), 1)); f = cv2.convertScaleAbs(f, alpha=1+e)
    if c.X: e = c.ent({"t": .1*c.d}, 5); pega(f, tx(c.X[0], "n", U*.12, "#ffffff", .05), W/2, H/2, e)
    return remate(c, f)
FORM = ["A · B = B · A", "x² = x", "A + 0 = A", "1 − x", "x(1 − x) = 0", "A · 1 = A", "¬(A · B)", "¬A + ¬B", "x + y − xy", "0 · 1 = 0", "∑ x", "y = x", "A + A = A", "P ∧ Q", "P ∨ Q"]
@escena
def formulas(R, s, i, k):
    """Campo 3D de fórmulas a mano y en serif sobre blanco: la cámara vuela hacia delante; lo cercano y lo lejano salen de foco, con barrido radial."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = lienzo(W, H, "gris").copy(); r = np.random.default_rng(12); n = 58; P = r.uniform(-1, 1, (n, 2)); z0 = r.uniform(0, 1, n); O = []
    for a in range(n): O.append((((z0[a]-c.t*.17) % 1), a))
    for z, a in sorted(O, reverse=True):
        pr = .34/(z+.1); x, y = W/2+P[a, 0]*W*.95*pr, H/2+P[a, 1]*H*.95*pr
        if abs(x-W/2) > W*.7 or abs(y-H/2) > H*.7: continue
        bl = int(min(5, abs(z-.32)*11)); t = (c.X+FORM)[a % (len(FORM)+len(c.X))]; b = "aSa"[a % 3]; px = int(U*.055*min(3.4, pr))//4*4+4; q = tx(t, b if not set("∑∧∨¬²") & set(t) else "m", px, "#26262a"); q = cache(("fo", t, px, b, bl), lambda: borra(q, U*.0025*bl) if bl else q, 400); pega(f, q, x, y, min(1, (1-z)*1.5)*(.9 if bl < 3 else .55))
    return remate(c, PE.zoom_blur(f, .035, 4))
@escena
def carrusel(R, s, i, k):
    """Carrusel de pantallas curvas (borde de barril) sobre papel gris: gira hacia la izquierda, una pantalla por palabra; las vecinas asoman en las orillas."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = lienzo(W, H, "gris").copy(); N = int(c.p.get("n", 3)); u = c.q*N; a0 = min(N-1, int(u)); x = a0+io((u-a0-.7)/.3) if a0 < N-1 else a0+.5*io((u-a0-.72)/.28); w, h = (W*.64, H*.74) if not c.V else (W*.86, H*.46)
    for b in range(-1, N+1):
        d = b-x; 
        if abs(d) > 1.6: continue
        im = comba(foto(R, c.m(b+1), c.t, w, h, 1.05), .07); e = 1-.12*min(1, abs(d)); s_ = np.zeros_like(im); s_[..., 3] = cv2.GaussianBlur(im[..., 3], (0, 0), U*.02); pega(f, s_, W/2+d*w*1.12, H/2+U*.025, .45, e); pega(f, im, W/2+d*w*1.12, H/2, 1, e)
    return remate(c, f)
@escena
def renglon(R, s, i, k):
    """Página amarilla de libro muy cerca: el renglón dicho está en foco y negro, los demás casi invisibles y borrosos; la cámara lo recorre a la velocidad de la voz."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; px = U*.105; t = c.X[0] if c.X else "…"; w = avance(t, "p", px); L = int(w+W*.5)
    def mk():
        P = papel(R, L, H, c.p.get("color", "#e8dcae"), .05); r = rnd("ren", t); ws = RELLENO
        for b in range(-4, 5):
            if b == 0: continue
            x = -U*.1; 
            while x < L: l = " ".join(r.choice(ws) for _ in range(6)); q = tx(l, "p", px, "#8d8058"); pega(P, q, x, H/2+b*px*1.5, .5, an="l"); x += q.shape[1]
        P = desenfoca(P, U*.004); pega(P, tx(t, "p", px, "#2a2620"), W*.12, H/2, an="l"); return P
    B = cache(("reng", t, W, H), mk); x = int((L-W)*(.02+.94*(c.q*.75+.25*io(c.q)))); f = B[:, x:x+W].copy(); z = 1.03+.05*c.q; f = cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)); return remate(c, PE.tilt_dof(f, .9, "y", .5, .34))
@escena
def interfaz(R, s, i, k):
    """Interfaz propia en tres actos por corte: caja de texto que se escribe (empuje ×1.4) · pantalla curva con «pensando» gris · resultados que corren hacia arriba hasta blanco."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; j = c.j if c.jn > 1 else min(2, int(c.q*3)); q = c.i/max(1, s["dur"]-1) if c.jn > 1 else (c.q*3) % 1; X = c.X+[""]*3
    if j == 0:
        f = np.full((H, W, 3), (24, 22, 22), np.uint8); z = 1+.4*io(q); w, h = min(W*.86, U*1.15*z), U*.13*z; x0, y0 = W/2-w/2, H/2-h/2; r = h/2; co = (52, 48, 47); cv2.rectangle(f, (int(x0+r), int(y0)), (int(x0+w-r), int(y0+h)), co, -1); [cv2.circle(f, (int(x), int(H/2)), int(r), co, -1, cv2.LINE_AA) for x in (x0+r, x0+w-r)]; t = X[0][:int(len(X[0])*cl(q/.7))]; px = h*.36; pega(f, tx("+", "f", px*1.2, "#b9b9bd"), x0+h*.55, H/2); pega(f, tx(t+("|" if c.g//6 % 2 else " "), "f", px, "#f1f1f3"), x0+h, H/2, an="l"); cv2.circle(f, (int(x0+w-h*.55), int(H/2)), int(h*.32), hx("#2d6cf0"), -1, cv2.LINE_AA); cx, cy, a = x0+w-h*.55, H/2, h*.13; [cv2.line(f, (int(cx+b*a), int(cy-a*v)), (int(cx+b*a), int(cy+a*v)), (255, 255, 255), max(2, int(h*.035)), cv2.LINE_AA) for b, v in ((-1, .5), (0, 1), (1, .6))]; g = tx("Ruta", "s", U*.05*z, "#e9e9ea"); pega(f, g, W/2, H/2-h*1.6); return remate(c, f)
    if j == 1:
        f = np.zeros((H, W, 3), np.uint8); w, h = (W*.66, H*.72) if not c.V else (W*.88, H*.4); im = comba(lienzo(int(w), int(h), "gris"), .06); pega(f, im, W/2, H/2, 1, 1+.05*q); t = X[1]; r = tx(t+"…"[:1], "s", min(U*.07, w*.8/avance(t+"…", "s", 1)), "#a5a5aa").copy(); a = np.linspace(0, 1, r.shape[1]); br = np.exp(-((a-(c.t*1.3 % 1.4-.2))/.14)**2); r[..., 3] = (r[..., 3]*(.55+.45*(1-br))).astype(np.uint8); pega(f, r, W/2, H/2); return remate(c, f)
    def mk():
        L = int(U*4.2); P = np.full((L, W, 3), (252, 251, 251), np.uint8); r = rnd("resu", c.esc); y = U*.1; x0 = W*(.14 if not c.V else .08); w = W*(.72 if not c.V else .84)
        for b in range(7):
            pega(P, tx(("Señal recibida", "Reloj a bordo", "Distancia", "Posición", "Corrección", "Altura", "Deriva de la placa")[b], "s", U*.045, "#1b1b1f"), x0, y, an="l"); y += U*.07
            for a in range(4): y += U*.05; cv2.line(P, (int(x0), int(y+U*.026)), (int(x0+w), int(y+U*.026)), (226, 224, 224), 1); [pega(P, tx(t, "f", U*.03, "#55555c"), x0+w*u, y, an="l") for t, u in ((f"satélite {r.randint(2, 32)}", 0), (f"{r.uniform(20, 26):.3f} mil km", .36), (("en vista", "ajustado", "estable")[a % 3], .74))]
            y += U*.1
        return P
    P = cache(("resu", W, H), mk); y = int((P.shape[0]-H*.2)*io(q*1.15)); f = np.full((H, W, 3), (252, 251, 251), np.uint8); v = P[y:y+H]; f[:len(v)] = v; sp = abs(io(q*1.15)-io(q*1.15-.02))*P.shape[0]; f = PE.dir_blur(f, min(sp, U*.12), 90) if sp > 4 else f; return remate(c, f)
@escena
def emblema(R, s, i, k):
    """Chispas con rastro que se juntan sobre azul noche hasta formar un emblema de línea luminosa; después le nacen cuadritos verdes y magenta de falla."""
    c = Ctx(R, s, i); W, H, U, p = c.W, c.H, c.U, c.p; f = np.full((H, W, 3), hx(p.get("color", "#000820")), np.uint8); t = c.t-p.get("espera", .1)
    if t < 0: return np.zeros_like(f)
    r = np.random.default_rng(3); g = np.zeros_like(f); q = io(t/.42); n = p.get("n", "copo"); L = SIMB[n]; k_ = U*.24
    for a in range(120):
        P = L[a % len(L)]; b = P[r.integers(len(P))]; o = np.float32([W/2+b[0]*k_, H/2+b[1]*k_]); d = r.normal(0, 1, 2)*[W*.4, H*.3]; pa = lambda u: o+d*(1-io(u)); x, y = pa(t/.42), pa(t/.42-.12); co = ((255, 214, 190), (255, 255, 255), (60, 90, 255))[a % 3]
        if q < .97: cv2.line(g, tuple(int(v) for v in x), tuple(int(v) for v in y), co, max(1, int(U*.004*(1+a % 3))), cv2.LINE_AA)
    f = cv2.add(cv2.add(f, desenfoca(g, U*.02)), g)
    if q < 1: y = int(H/2); z = np.zeros_like(f); cv2.line(z, (0, y), (W, y), (255, 170, 60), max(2, U//160)); f = cv2.add(f, cv2.convertScaleAbs(desenfoca(z, U*.02), alpha=1.6*q))
    if q > .7: d_simbolo(c, f, {"n": n, "r": .24*(1/c.k), "col": "#d9ecff", "estilo": "luz", "gr": .055})
    if t > .52:
        for a in range(int((t-.52)*130)+4):
            x, y = W/2+r.normal(0, .16)*W+math.sin(c.g//2+a)*U*.02, H/2+r.normal(0, .06)*H; w = U*r.uniform(.012, .05); cv2.rectangle(f, (int(x), int(y)), (int(x+w*1.6), int(y+w)), hx(("#2dff8a", "#ff2df0", "#2d6bff")[a % 3]), -1)
    return remate(c, f)
@escena
def joya(R, s, i, k):
    """Anillo de luces doradas visto desde arriba con hueco negro al centro (mesa como joya); empuje lento."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = np.zeros((H, W, 3), np.uint8); z = 1+.12*c.q; r = np.random.default_rng(7); g = np.zeros_like(f)
    for a in range(260): an = r.uniform(0, 2*math.pi); d = U*(.5+abs(r.normal(0, .22)))*z; l = U*r.uniform(.01, .06); p0 = np.float32([W/2+math.cos(an)*d, H/2+math.sin(an)*d*.82]); cv2.line(g, tuple(p0.astype(int).tolist()), tuple((p0+np.float32([math.cos(an), math.sin(an)*.82])*l).astype(int).tolist()), tuple(int(v*r.uniform(.1, .5)) for v in (40, 150, 225)), max(1, int(U*.004)), cv2.LINE_AA)
    for ring, n, rr in ((.36, 14, .036), (.27, 22, .014), (.21, 26, .008)):
        for a in range(n):
            an = 2*math.pi*a/n+c.t*.08*(1 if n % 4 else -1); x, y = W/2+math.cos(an)*U*ring*z, H/2+math.sin(an)*U*ring*z*.82; b = .75+.25*math.sin(c.g*.6+a*2); cv2.circle(g, (int(x), int(y)), max(2, int(U*rr*z)), tuple(int(v*b) for v in (170, 225, 255)), -1, cv2.LINE_AA); cv2.circle(g, (int(x+math.cos(an)*U*rr*1.2), int(y+math.sin(an)*U*rr)), max(1, int(U*rr*.5*z)), (60, 160, 235), -1, cv2.LINE_AA); cv2.circle(g, (int(x), int(y)), max(1, int(U*rr*z*.45)), (30, 70, 110), -1, cv2.LINE_AA) if rr > .02 else None
    f = cv2.add(cv2.add(g, cv2.convertScaleAbs(desenfoca(g, U*.02), alpha=1.2)), cv2.convertScaleAbs(desenfoca(g, U*.07), alpha=.9)); return remate(c, orilla(f, .5))
@escena
def estandarte(R, s, i, k):
    """Estandarte propio que ondea contra cielo azul; la palabra (1.7× el subtítulo) va encima y ondula con la tela."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; yy = np.linspace(0, 1, H)[:, None]; f = cache(("cieloaz", W, H), lambda: np.clip(np.dstack([np.repeat(200-40*yy, W, 1), np.repeat(104-20*yy, W, 1), np.repeat(26+20*yy, W, 1)]), 0, 255).astype(np.uint8)).copy(); fw, fh = int(U*1.15 if not c.V else W*.78), int(U*.56)
    def mk():
        t = np.zeros((fh, fw, 3), np.uint8); t[:] = hx("#b3202a"); b = int(fh*.1); cv2.rectangle(t, (b, b), (fw-b, fh-b), hx("#e9d9ae"), max(2, b//3)); cv2.circle(t, (int(fw*.24), fh//2), int(fh*.24), hx("#e9d9ae"), max(2, b//3), cv2.LINE_AA); pega(t, tx("R", "p", fh*.36, "#e9d9ae"), fw*.24, fh/2); return t
    t = cache(("esta", fw, fh), mk).copy(); e = c.ent({"t": .08}, 6)
    if c.X: r = tx(c.X[0], "s", min(fh*.26, fw*.5/avance(c.X[0], "s", 1)), "#ffffff", .05); pega(t, r, fw*.665, fh*.5, e)
    x = np.arange(fw, dtype=np.float32)[None].repeat(fh, 0); y = np.arange(fh, dtype=np.float32)[:, None].repeat(fw, 1); u = x/fw; ph = c.t*7; w = np.sin(u*8-ph)*.05*u**.6+np.sin(u*15-ph*1.4)*.015*u; P = int(fh*.12); mx = np.pad(x, ((P, P), (0, 0)), "edge"); my = (np.arange(fh+2*P, dtype=np.float32)[:, None]-P)-np.pad(w, ((P, P), (0, 0)), "edge")*fh; q = cv2.remap(t, mx, my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); al = cv2.remap(np.full((fh, fw), 255, np.uint8), mx, my.astype(np.float32), cv2.INTER_LINEAR); l = 1+np.cos(u[0]*8-ph)*.32*u[0]**.5+np.cos(u[0]*15-ph*1.4)*.12; q = np.clip(q*l[None, :, None], 0, 255).astype(np.uint8); x0 = W*(.5 if c.V else .54); pega(f, np.dstack([q, al]), x0, H*.47); xa = int(x0-fw/2); cv2.line(f, (xa, int(H*.1)), (xa-U//30, H), (150, 152, 156), max(3, int(U*.018)), cv2.LINE_AA); cv2.circle(f, (xa, int(H*.1)), int(U*.02), (120, 190, 220), -1, cv2.LINE_AA); a = c.p.get("giro_", 2)*(1-2*c.q); M = cv2.getRotationMatrix2D((W/2, H/2), a, 1.08-.05*c.q); return remate(c, cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE))
@escena
def mensaje(R, s, i, k):
    """Una tarjeta de mensaje gris claro, redondeada, sobre la toma oscurecida: dos renglones que se escriben."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = cv2.convertScaleAbs(plano(c), alpha=.55); w, h = min(W*.86, U*1.05), U*.25; x0, y0 = W/2-w/2, H*(.5 if c.V else .56)-h/2; r = h*.22; al = np.zeros((H, W), np.uint8); cv2.rectangle(al, (int(x0+r), int(y0)), (int(x0+w-r), int(y0+h)), 255, -1); cv2.rectangle(al, (int(x0), int(y0+r)), (int(x0+w), int(y0+h-r)), 255, -1); [cv2.circle(al, (int(a), int(b)), int(r), 255, -1, cv2.LINE_AA) for a in (x0+r, x0+w-r) for b in (y0+r, y0+h-r)]; f = mezcla(f, np.full_like(f, 232), al); cv2.circle(f, (int(x0+h*.42), int(y0+h*.5)), int(h*.25), hx("#7c4a2a"), -1, cv2.LINE_AA); pega(f, tx("G", "p", h*.28, "#f3e6c8"), x0+h*.42, y0+h*.48); n = int(c.t*c.fps*2.6)+4; px = min(h*.19, (w-h*1.1)/max(1, max(avance(l, "f", 1) for l in c.X[:2]))); pega(f, tx("taller_1455  ·  ahora", "f", h*.115, "#77777d"), x0+h*.84, y0+h*.22, an="l")
    for a, l in enumerate(c.X[:2]): v = l[:max(0, n)]; n -= len(l); pega(f, tx(v, "s", px, "#1c1c20"), x0+h*.84, y0+h*(.47+.24*a), an="l") if v else None
    return remate(c, f)
@escena
def pantalla_llamado(R, s, i, k):
    """Cierre: pantalla blanca curva entre franjas negras, ícono de documento arriba, renglón grande que se teclea y renglón chico después."""
    c = Ctx(R, s, i); W, H, U = c.W, c.H, c.U; f = np.zeros((H, W, 3), np.uint8); w, h = (W*1.06, H*.6) if not c.V else (W*1.06, H*.5); pega(f, comba(np.full((int(h), int(w), 3), (239, 238, 243), np.uint8), .035, True), W/2, H/2); X = c.X+["", ""]; y = H*(.36 if not c.V else .4); q = U*.05
    P = np.float32([[-1, -1.25], [.45, -1.25], [1, -.7], [1, 1.25], [-1, 1.25]])*q+[W/2, y]; cv2.fillPoly(f, [P.astype(np.int32)], (208, 205, 204), cv2.LINE_AA); cv2.fillPoly(f, [(np.float32([[.45, -1.25], [.45, -.7], [1, -.7]])*q+[W/2, y]).astype(np.int32)], (150, 147, 146), cv2.LINE_AA); [cv2.line(f, (int(W/2-q*.6), int(y+q*b)), (int(W/2+q*(.6 if b < .9 else .1)), int(y+q*b)), (120, 117, 116), max(2, U//240), cv2.LINE_AA) for b in (-.3, .1, .5, .9)]; px = min(U*.115, W*.84/avance(X[0], "n", 1)); n = int(c.t*c.fps*1.1)+1; r = tx(X[0][:n], "n", px, "#121214"); w0 = avance(X[0], "n", px); pega(f, r, W/2-w0/2, y+U*.16, an="l"); m = max(0, n-len(X[0])-3); p2 = min(U*.042, W*.8/max(1, avance(X[1], "f", 1))); w1 = avance(X[1], "f", p2)
    if m: pega(f, tx(X[1][:m], "f", p2, "#2b2b30"), W/2-w1/2, y+U*.265, an="l")
    return remate(c, f)

SHOTS = {"mmc_lamina": lamina, "mmc_toma": toma_punt, "mmc_muro": muro_celdas, "mmc_domo": domo, "mmc_contador": contador, "mmc_concava": concava, "mmc_tela": tela, "mmc_tunel_ojo": tunel_ojo, "mmc_cajas_ojo": cajas_ojo, "mmc_silueta_rostro": silueta_rostro, "mmc_vidrio": vidrio, "mmc_celulas": celulas, "mmc_carita": carita, "mmc_una_imagen": una_imagen, "mmc_dato_polvo": dato_polvo, "mmc_viaje_circuito": viaje_circuito,
         "mmc_codigo": codigo, "mmc_formulas": formulas, "mmc_carrusel": carrusel, "mmc_renglon": renglon, "mmc_interfaz": interfaz, "mmc_emblema": emblema, "mmc_joya": joya, "mmc_estandarte": estandarte, "mmc_mensaje": mensaje, "mmc_llamado": pantalla_llamado}
# ───────── transiciones ─────────
def _t(fn):
    def w(A, B, i, n, p, seed): _imp(); return fn(A, B, i, n, p, seed)
    w.__doc__ = fn.__doc__; return w
def _sec(*M):
    """Puntuación cuadro a cuadro: cada paso es (de quién, tratamiento)."""
    def f(A, B, i, n, p, seed): a, m = M[min(i, len(M)-1)]; return puntua(A if a == "A" else B, m) if m else B
    return f
def t_doble(A, B, i, n, p, seed):
    """Doble exposición corta entre dos tomas."""
    q = (i+1)/(n+1); return cv2.addWeighted(cv2.max(A, B), .6, cv2.addWeighted(A, 1-q, B, q, 0), .5, 0)
def t_nitido(A, B, i, n, p, seed):
    """La tarjeta entra desde desenfoque de 4–6 cuadros."""
    q = (i+1)/(n+1); return desenfoca(cv2.addWeighted(A, max(0, 1-q*1.8), B, min(1, q*1.8), 0), B.shape[0]*.045*(1-q)**1.4)
TRANS = {"mmc_destello": _t(_sec(("A", "solar"), ("A", "lineas"), ("B", None))), "mmc_pixneg": _t(_sec(("A", "pix"), ("A", "negv"), ("B", "neg"), ("B", None))), "mmc_negblanco": _t(_sec(("A", "neg"), ("A", "blanco"), ("B", None))), "mmc_neg": _t(_sec(("B", "neg"), ("B", "neg"), ("B", None))), "mmc_doble": _t(t_doble), "mmc_nitido": _t(t_nitido)}
