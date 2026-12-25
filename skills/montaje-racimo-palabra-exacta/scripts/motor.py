"""motor.py · composición por escenas: cada escena es una función y cada palabra entra cuando se dice.

Cada escena es una función fn(c) que dibuja sobre c.f (W×H, BGR: 1080×1920, o 1920×1080 con RACIMO_FORMATO=16:9). c trae el tiempo local (c.t en segundos, c.i en cuadros,
c.q de 0 a 1), la voz palabra por palabra (c.voz) y las piezas: toma, ventana, bloque de texto, gigante, líneas, retícula, papel, negro.
Reglas que lo hacen verse caro: texto chico y apretado que aparece justo cuando se dice, una sola palabra enorme por escena,
ventanas que se abren con acercamiento por dentro, cámara que nunca se detiene y un acabado de lente (fleco RGB, malla, orillas suaves)."""
import cv2, json, math, os, random, re, sys, unicodedata, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = (1920, 1080, 24) if os.environ.get('RACIMO_FORMATO', '9:16') == '16:9' else (1080, 1920, 24); VERT = H > W
B = os.path.dirname(os.path.abspath(__file__)); NAR = '#ff7a00'; NEG = '#0b0a0b'; HUE = '#f4f2f5'
cv2.setNumThreads(1)
# ───────── números ─────────
def cl(x, a=0., b=1.): return a if x < a else b if x > b else x
def out(t): return 1-(1-cl(t))**3
def expo(t): t = cl(t); return 1. if t >= 1 else 1-2**(-10*t)
def io(t): t = cl(t); return 4*t*t*t if t < .5 else 1-(-2*t+2)**3/2
def ioexpo(t): t = cl(t); return 0. if t <= 0 else 1. if t >= 1 else 2**(20*t-10)/2 if t < .5 else (2-2**(-20*t+10))/2
def lerp(a, b, t): return a+(b-a)*t
def hx(h): h = h.lstrip('#'); return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))
def rnd(*k): return random.Random('|'.join(map(str, k)))
def nrm(s): return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if ch.isalnum())
# ───────── memoria ─────────
_K, _B = {}, [0]
def _peso(v): return v.nbytes if hasattr(v, 'nbytes') else sum(map(_peso, v)) if isinstance(v, (list, tuple)) else 64
def cache(k, fn, tope=float(os.environ.get("RACIMO_MEM", 420e6))):
    if k not in _K:
        v = fn(); n = _peso(v)
        while _K and _B[0]+n > tope: _B[0] -= _peso(_K.pop(next(iter(_K))))
        _K[k] = v; _B[0] += n
    return _K[k]
# ───────── video ─────────
class Fuente:
    def __init__(s, p):
        s.img = None
        if p.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED); m = max(im.shape[:2]); s.img = im if m <= 3600 else cv2.resize(im, None, fx=3600/m, fy=3600/m, interpolation=cv2.INTER_AREA)
        else: s.c = cv2.VideoCapture(p); s.fps = s.c.get(5) or 24; s.n = int(s.c.get(7)); s.i = -1; s.f = None
    def __call__(s, t):
        if s.img is not None: return s.img[..., :3]
        k = min(max(0, int(round(t*s.fps))), max(0, s.n-1))
        if k == s.i and s.f is not None: return s.f
        if k < s.i or k > s.i+40: s.c.set(1, k); s.i = k-1
        while s.i < k:
            ok, f = s.c.read()
            if not ok: break
            s.i += 1; s.f = f
        return s.f if s.f is not None else np.zeros((720, 1280, 3), np.uint8)
_F = {}
def fuente(p):
    if p not in _F:
        if len(_F) > 26: _F.pop(next(iter(_F)))
        _F[p] = Fuente(p)
    return _F[p]
# Material: se nombra sin ruta ni extensión ('cohete_05'). Se busca en RACIMO_MATERIAL, en las carpetas que agregue tu módulo
# (MATERIAL.insert(0, …)) y en material/hipercorte del repo. Un indice.json opcional da el punto de interés: [{"f": "x.mp4", "foco": [0.5, 0.4]}]
def _repo():
    d = B
    while os.path.dirname(d) != d:
        if os.path.isdir(d+'/material/hipercorte'): return [d+'/material/hipercorte']
        d = os.path.dirname(d)
    return []
MATERIAL = [d for d in os.environ.get('RACIMO_MATERIAL', '').split(os.pathsep) if d]+_repo(); IDX = {}
def indexa(d):
    if os.path.exists(d+'/indice.json'): IDX.update({x['f'].rsplit('.', 1)[0]: x for x in json.load(open(d+'/indice.json', encoding='utf-8'))})
for _d in MATERIAL: indexa(_d)
def ruta(n):
    if os.path.exists(n): return n
    for d in MATERIAL:
        for e in ('', '.mp4', '.jpg', '.png', '.webp', '.mov'):
            if os.path.isfile(os.path.join(d, n+e)): return os.path.join(d, n+e)
    raise SystemExit(f'No encuentro el material «{n}». Busqué en: {", ".join(MATERIAL) or "(ninguna carpeta)"}. Ponlo ahí o apunta RACIMO_MATERIAL a tu carpeta.')
def foco(n): return IDX.get(n, {}).get('foco', (.5, .5))
# ───────── color ─────────
def curva(stops):
    xs = [a for a, _ in stops]; C = np.array([hx(c) for _, c in stops], np.float32); g = np.linspace(0, 1, 256); return np.stack([np.interp(g, xs, C[:, k]) for k in range(3)], 1).astype(np.uint8).reshape(256, 1, 3)
LOOK = {'cine': dict(con=1.10, sat=.86, som=(8, 3, 0), luz=(-6, 0, 7)), 'frio': dict(con=1.12, sat=.6, som=(16, 6, 0), luz=(6, 0, -4)), 'calido': dict(con=1.10, sat=.9, som=(0, 2, 8), luz=(-14, 0, 12)), 'nat': dict(con=1.04, sat=1.0, som=(0, 0, 0), luz=(0, 0, 0)),
        'noche': dict(con=1.18, sat=.72, som=(10, 4, 0), luz=(-4, 0, 8), exp=.86), 'bn': dict(con=1.22, sat=0, som=(4, 2, 0), luz=(0, 0, 0))}
def _lut(L):
    g = np.arange(256, dtype=np.float32)/255; g = np.clip((g*L.get('exp', 1)-.5)*L['con']+.5, 0, 1); g = g*(1-.10*(1-g))  ; o = np.zeros((256, 1, 3), np.float32)
    for k in range(3): o[:, 0, k] = np.clip(g*255+L['som'][k]*(1-g)**2+L['luz'][k]*g**2, 0, 255)
    return o.astype(np.uint8)
def etalona(f, look):
    if not look or look == 'crudo': return f
    if isinstance(look, (list, tuple)):          # duotono: lista de colores
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); return cv2.LUT(cv2.merge([g]*3), cache(('dt', tuple(look)), lambda: curva([(a/(len(look)-1), x) for a, x in enumerate(look)])))
    L = LOOK[look]; f = cv2.LUT(f, cache(('lut', look), lambda: _lut(L)))
    if L['sat'] == 0: return cv2.merge([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)]*3)
    if L['sat'] != 1: g = cv2.merge([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)]*3); f = cv2.addWeighted(f, L['sat'], g, 1-L['sat'], 0)
    return f
def duro(f, a=1.9, b=-80): return cv2.convertScaleAbs(cv2.merge([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)]*3), alpha=a, beta=0) if b is None else cv2.merge([np.clip(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)*a+b, 0, 255).astype(np.uint8)]*3)
def trama(f, p=7, ang=45, a=1.):
    """Medio tono de imprenta en blanco y negro."""
    h, w = f.shape[:2]; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    def mk(): yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = math.radians(ang); return .5+.25*(np.cos((xx*math.cos(u)+yy*math.sin(u))*2*math.pi/p)+np.cos((-xx*math.sin(u)+yy*math.cos(u))*2*math.pi/p))
    m = cache(('tra', h, w, p, ang), mk); o = np.clip((g-m)*4+.5, 0, 1)*255; return cv2.merge([(o*a+g*255*(1-a)).astype(np.uint8)]*3)
def desenfoca(f, s):
    if s < .6: return f
    k = 4 if s > 6 else 2 if s > 2.5 else 1; h, w = f.shape[:2]
    if k == 1: return cv2.GaussianBlur(f, (0, 0), s)
    return cv2.resize(cv2.GaussianBlur(cv2.resize(f, (max(1, w//k), max(1, h//k)), interpolation=cv2.INTER_AREA), (0, 0), s/k), (w, h))
def arrastre(f, px, ang=0.):
    px = int(px)
    if px < 3: return f
    if ang % 180 == 0: return cv2.blur(f, (px, 1))
    if ang % 180 == 90: return cv2.blur(f, (1, px))
    k = np.zeros((px, px), np.float32); c = (px-1)/2; a = math.radians(ang); cv2.line(k, (int(c-math.cos(a)*c), int(c+math.sin(a)*c)), (int(c+math.cos(a)*c), int(c-math.sin(a)*c)), 1, 1); return cv2.filter2D(f, -1, k/k.sum())
def zoomblur(f, a, n=6, cx=.5, cy=.5):
    if a < .004: return f
    h, w = f.shape[:2]; q = cv2.resize(f, (w//2, h//2), interpolation=cv2.INTER_AREA) if a > .05 else f; h2, w2 = q.shape[:2]; o = np.zeros(q.shape, np.float32)
    for k in range(n): s = 1+a*k/(n-1); cv2.accumulate(cv2.warpAffine(q, np.float32([[s, 0, (1-s)*w2*cx], [0, s, (1-s)*h2*cy]]), (w2, h2), borderMode=cv2.BORDER_REFLECT_101), o)
    o = cv2.convertScaleAbs(o, alpha=1/n); return cv2.resize(o, (w, h)) if a > .05 else o
def canales(f, px, ang=0.):
    """Separa rojo y azul en una dirección."""
    if abs(px) < .3: return f
    a = math.radians(ang); dx, dy = px*math.cos(a), px*math.sin(a); b, g, r = cv2.split(f); h, w = b.shape; M = lambda s: np.float32([[1, 0, s*dx], [0, 1, s*dy]]); return cv2.merge([cv2.warpAffine(b, M(1), (w, h), borderMode=cv2.BORDER_REPLICATE), g, cv2.warpAffine(r, M(-1), (w, h), borderMode=cv2.BORDER_REPLICATE)])
def encuadra(im, w, h, z=1., fo=(.5, .5), dx=0., dy=0., rz=0., espejo=False, borde=cv2.BORDER_REFLECT_101):
    """Recorta alrededor del foco y llena w×h con escala, paneo (fracción) y giro."""
    ih, iw = im.shape[:2]; k = max(w/iw, h/ih)*z; hx_, hy_ = w/k/2/iw, h/k/2/ih; cx = min(max(fo[0]+dx, hx_), 1-hx_) if hx_ < .5 else .5; cy = min(max(fo[1]+dy, hy_), 1-hy_) if hy_ < .5 else .5
    if espejo: im = im[:, ::-1]; cx = 1-cx
    if k < .5:          # reducir antes evita dientes
        q = max(k*1.6, .12); im = cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); ih, iw = im.shape[:2]; k = k/q
    a = math.radians(rz); c_, s_ = k*math.cos(a), k*math.sin(a); M = np.float32([[c_, -s_, w/2-(c_*cx*iw-s_*cy*ih)], [s_, c_, h/2-(s_*cx*iw+c_*cy*ih)]]); return cv2.warpAffine(im, M, (int(w), int(h)), flags=cv2.INTER_LINEAR if k > .8 else cv2.INTER_AREA, borderMode=borde)
# ───────── pegado ─────────
def pega(f, rgba, x, y, a=1.):
    """Esquina superior izquierda (x, y); BGRA."""
    if a <= .003: return
    h, w = rgba.shape[:2]; x, y = int(round(x)), int(round(y)); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(f.shape[1], x+w), min(f.shape[0], y+h)
    if X1 <= X0 or Y1 <= Y0: return
    q = rgba[Y0-y:Y1-y, X0-x:X1-x]; m = q[..., 3] if a >= .999 else cv2.convertScaleAbs(q[..., 3], alpha=float(a)); A = cv2.merge([m]*3); z = f[Y0:Y1, X0:X1]; z[:] = cv2.add(cv2.multiply(q[..., :3], A, scale=1/255), cv2.multiply(z, 255-A, scale=1/255))
def tinta(f, m, x, y, col, a=1., modo=None):
    """Pega una máscara de texto (uint8) con color; modo 'dif' invierte lo que pisa."""
    if a <= .003: return
    h, w = m.shape[:2]; x, y = int(round(x)), int(round(y)); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(f.shape[1], x+w), min(f.shape[0], y+h)
    if X1 <= X0 or Y1 <= Y0: return
    q = m[Y0-y:Y1-y, X0-x:X1-x]; q = q if a >= .999 else cv2.convertScaleAbs(q, alpha=float(a)); A = cv2.merge([q]*3); z = f[Y0:Y1, X0:X1]
    c = 255-z if modo == 'dif' else np.full_like(z, 0)+np.array(hx(col), np.uint8); z[:] = cv2.add(cv2.multiply(c, A, scale=1/255), cv2.multiply(z, 255-A, scale=1/255))
def mezcla(b, f, m): A = cv2.merge([m]*3); return cv2.add(cv2.multiply(f, A, scale=1/255), cv2.multiply(b, 255-A, scale=1/255))
# ───────── letra ─────────
FT = B+'/fonts/'; _fo = {}
def fnt(px, w=600, it=False):
    k = (int(px), int(w), it)
    if k not in _fo: f = ImageFont.truetype(FT+('Montserrat-Italic-var.ttf' if it else 'Montserrat-var.ttf'), int(px)); f.set_variation_by_axes([int(w)]); _fo[k] = f
    return _fo[k]
def largo(t, px, w=600, it=False, tr=-.055): f = fnt(px, w, it); return sum(f.getlength(c) for c in t)+tr*px*max(0, len(t)-1)
def letra(t, px, w=600, it=False, tr=-.055, mono=False):
    """Máscara de un texto en una línea: (uint8, margen, ascenso)."""
    px = max(8, int(round(px)))
    def mk():
        f = ImageFont.truetype(FT+'IBMPlexMono-Medium.ttf', px) if mono else fnt(px, w, it); xs, x = [], 0.
        for c in t: xs.append(x); x += f.getlength(c)+(0 if mono else tr*px)
        asc, des = f.getmetrics(); p = max(4, int(px*.16)); im = Image.new('L', (int(x+2*p+px*.12), asc+des+2*p), 0); d = ImageDraw.Draw(im)
        if len(t) > 1 and tr < -.03 and not mono:      # letras encimadas: se suman sin restar
            for c, z in zip(t, xs): q = Image.new('L', im.size, 0); ImageDraw.Draw(q).text((p+z, p), c, font=f, fill=255); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(q)))
        else:
            for c, z in zip(t, xs): d.text((p+z, p), c, font=f, fill=255)
        return np.asarray(im).copy(), p, asc
    return cache(('le', t, px, int(w), it, round(tr, 3), mono), mk)
def estilo(s):
    """'600' · '300i' (ligera itálica) · '900i' · 'mono' → (peso, itálica, mono)."""
    s = str(s); return (500, False, True) if s == 'mono' else (int(re.sub(r'\D', '', s) or 600), s.endswith('i'), False)
# ───────── fondos ─────────
def papel(tono='#eceaec', cuad=True, var=0):
    def mk():
        r = np.random.default_rng(5+var); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f = np.ones((H, W, 3), np.float32)*np.array(hx(tono), np.float32); b = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//24, W//24)).astype(np.float32), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC); f += b[..., None]*26+r.normal(0, 2.6, (H, W, 1)); d = np.sqrt(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.62))**2); f *= (1.02-.13*np.clip(d-.35, 0, 1)**1.5)[..., None]
        if cuad:
            for x in range(0, W+1, 90): f[:, max(0, x-1):x+1] -= 9
            for y in range(15, H+1, 90): f[max(0, y-1):y+1] -= 9
            f[:, W//2-1:W//2+1] -= 26; f[H//2-1:H//2+1] -= 16
        f = np.clip(f, 0, 255).astype(np.uint8)
        for _ in range(90): x, y = int(r.normal(W/2, W*.3)), int(r.uniform(0, H)); v = int(r.integers(120, 200)); cv2.circle(f, (x, y), int(r.integers(1, 3)), (v, v, v), -1, cv2.LINE_AA)
        return f
    return cache(('papel', tono, cuad, var), mk).copy()
def negro(tex=True, tono=(10, 9, 9)):
    """Negro con tejido fino y una luz sucia arriba a la derecha."""
    def mk():
        r = np.random.default_rng(3); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f = np.ones((H, W, 3), np.float32)*np.array(tono, np.float32); m = (np.sin(xx*.9+yy*.35)*np.sin(yy*1.1-xx*.2))*.5+.5; l = np.clip(1-np.hypot((xx-W*.86)/(W*1.1), (yy-H*.06)/(H*.55)), 0, 1)**1.7; f += (l*(9+26*m))[..., None]*np.array((.62, .82, 1.), np.float32); f += r.normal(0, 1.8, (H, W, 1)); return np.clip(f, 0, 255).astype(np.uint8)
    return cache(('negro', tex, tono), mk).copy()
def liso(col): return np.zeros((H, W, 3), np.uint8)+np.array(hx(col), np.uint8)
# ───────── contexto de escena ─────────
class C:
    def __init__(c, doc, i, n, f0, k):
        c.doc, c.i, c.n, c.f0, c.k = doc, i, n, f0, k; c.t, c.d = i/FPS, n/FPS; c.q = i/max(1, n-1); c.f = None; c.cx = c.cy = c.rz = 0.; c.z = 1.; c.T0 = f0/FPS; c._w = 0
    # tiempos de la voz (segundos locales)
    def v(c, txt, n=0):
        """Segundo local en que se dice la primera palabra de txt."""
        return c.doc.busca(txt, c.T0-.35, n)-c.T0
    def tiempos(c, ws):
        o = []; p = c.T0-.35
        for w in ws:
            q = c.doc.sig(w, p, c.T0+c.d+.4)
            if q is None: q = (o[-1]+.07) if o else c.T0
            else: p = q+.01
            o.append(q)
        return [x-c.T0 for x in o]
    def cam(c, z=(1, 1.05), x=(0, 0), y=(0, 0), rz=(0, 0), e=lambda q: q):
        q = e(c.q); c.z, c.cx, c.cy, c.rz = lerp(*z, q), lerp(*x, q), lerp(*y, q), lerp(*rz, q)
    def P(c, x, y, d=1.):
        """Punto del lienzo (0–1080, 0–1920) a pantalla según la cámara y la profundidad d (1 = plano, >1 = cerca)."""
        z = 1+(c.z-1)*d; return W/2+(x-W/2-c.cx*d)*z, H/2+(y-H/2-c.cy*d)*z, z
    # ── capas ──
    def toma(c, n, i=.3, z=(1.06, 1.14), x=(0, 0), y=(0, 0), rz=(0, 0), fo=None, look='cine', vel=1., e=None, espejo=False, luz=1., fijo=False, desde=0.):
        q = (e or (lambda q: q))(cl((c.t-desde)/max(.05, c.d-desde))); im = fuente(ruta(n))(i+(0 if fijo else (c.t-desde)*vel)); f = encuadra(im, W, H, lerp(*z, q), fo or foco(n), lerp(*x, q), lerp(*y, q), lerp(*rz, q), espejo); f = etalona(f, look); c._u = (n, i, z, x, y, rz, fo, vel, e, espejo, fijo, desde)
        c.f = f if luz == 1 else cv2.convertScaleAbs(f, alpha=luz); return c.f
    def persona(c, look=None, dil=0, sombra=0.):
        """La persona de la última toma, encima de lo que ya se dibujó (texto detrás). Necesita mate."""
        n, i, z, x, y, rz, fo, vel, e, espejo, fijo, desde = c._u; q = (e or (lambda q: q))(cl((c.t-desde)/max(.05, c.d-desde))); m = None
        for ex in ('_matte.mp4', '_matte.png'):
            p = ruta(n).rsplit('.', 1)[0]+ex
            if os.path.exists(p): m = p
        if not m: return
        a = encuadra(fuente(m)(i+(0 if fijo else (c.t-desde)*vel)), W, H, lerp(*z, q), fo or foco(n), lerp(*x, q), lerp(*y, q), lerp(*rz, q), espejo, cv2.BORDER_CONSTANT)[..., 0]; a = cv2.LUT(a, cache('lutm', lambda: np.clip((np.arange(256)-60)*255/130, 0, 255).astype(np.uint8)))
        if sombra: s = desenfoca(a, 26); c.f = cv2.multiply(c.f, cv2.merge([255-cv2.convertScaleAbs(s, alpha=sombra)]*3), scale=1/255)
        im = etalona(encuadra(fuente(ruta(n))(i+(0 if fijo else (c.t-desde)*vel)), W, H, lerp(*z, q), fo or foco(n), lerp(*x, q), lerp(*y, q), lerp(*rz, q), espejo), look or 'cine'); c.f = mezcla(c.f, im, a)
    def ventana(c, n, x, y, w, h, t=0., modo='y', dur=.34, i=.3, z=(1.22, 1.06), fo=None, look='cine', vel=1., d=1., fin=None, sale=None, filo=None, trat=None, espejo=False, rz=0., parpa=True, corre=(0, 0), a=1., fijo=False):
        """Ventana con video que se abre (modo y|x|c|arriba|abajo|izq|der) y sigue acercándose por dentro. x, y = centro."""
        tl = c.t-t
        if tl < -1e-6 or (fin is not None and c.t >= fin): return
        e = expo((tl+1/FPS)/dur); k = 1.
        if sale is not None and c.t > sale: k = 1-ioexpo((c.t-sale)/.3+.05)
        if k <= .01: return
        px, py, zz = c.P(x+corre[0]*tl, y+corre[1]*tl, d); ww, hh = w*zz, h*zz; q = cl(tl/max(.1, (fin or c.d)-t)); im = encuadra(fuente(ruta(n))(i+(0 if fijo else tl*vel)), max(8, round(ww)), max(8, round(hh)), lerp(*z, out(q)), fo or foco(n), 0, 0, 0, espejo); im = etalona(im, look)
        g = int(round(tl*FPS))
        if trat: im = trat(im)
        if parpa and g == 0: im = 255-duro(im)
        elif parpa and g == 1: im = cv2.convertScaleAbs(im, alpha=1.7, beta=30)
        hh_, ww_ = im.shape[:2]; X0, Y0 = px-ww/2, py-hh/2; e *= k
        if modo == 'y': r = int(hh_*e/2); im = im[hh_//2-r:hh_//2+r]; Y0 = py-r
        elif modo == 'x': r = int(ww_*e/2); im = im[:, ww_//2-r:ww_//2+r]; X0 = px-r
        elif modo == 'c': r, s = int(hh_*e/2), int(ww_*e/2); im = im[hh_//2-r:hh_//2+r, ww_//2-s:ww_//2+s]; X0, Y0 = px-s, py-r
        elif modo == 'arriba': im = im[hh_-int(hh_*e):]; Y0 = py+hh/2-im.shape[0]
        elif modo == 'abajo': im = im[:int(hh_*e)]
        elif modo == 'izq': im = im[:, ww_-int(ww_*e):]; X0 = px+ww/2-im.shape[1]
        elif modo == 'der': im = im[:, :int(ww_*e)]
        if im.shape[0] < 2 or im.shape[1] < 2: return
        if rz: c._gira(im, px, py, rz, a); return
        pega(c.f, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), X0, Y0, a)
        if filo: cv2.rectangle(c.f, (int(X0), int(Y0)), (int(X0+im.shape[1]), int(Y0+im.shape[0])), hx(filo), 2)
    def _gira(c, im, px, py, rz, a=1.):
        h, w = im.shape[:2]; L = int(math.hypot(w, h))+4; M = cv2.getRotationMatrix2D((w/2, h/2), rz, 1); M[:, 2] += [(L-w)/2, (L-h)/2]; p = cv2.warpAffine(im, M, (L, L), flags=cv2.INTER_LINEAR); m = cv2.warpAffine(np.full((h, w), 255, np.uint8), M, (L, L), flags=cv2.INTER_LINEAR); pega(c.f, np.dstack([p, m]), px-L/2, py-L/2, a)
    def recorte(c, png, x, y, h, a=1., d=1., rz=0., look=None, espejo=False, blur=0., trat=None, sombra=.0, corta=None):
        """PNG con transparencia (persona, robot, objeto) de alto h, centrado en x, y."""
        px, py, z = c.P(x, y, d); hh = int(h*z); src = ruta(png)
        im = cache(('png', src), lambda: cv2.imread(src, cv2.IMREAD_UNCHANGED))
        if im is None: raise SystemExit('png '+src)
        if im.shape[2] == 3:
            m = cv2.imread(src.rsplit('.', 1)[0]+'_matte.png', 0); im = np.dstack([im, m])
        k = hh/im.shape[0]; r = cv2.resize(im, (max(2, int(im.shape[1]*k)), max(2, hh)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
        if espejo: r = r[:, ::-1].copy()
        if look or trat: q = etalona(r[..., :3].copy(), look) if look else r[..., :3].copy(); q = trat(q) if trat else q; r = np.dstack([q, r[..., 3]])
        if rz: hh_, ww_ = r.shape[:2]; L = int(math.hypot(ww_, hh_))+4; M = cv2.getRotationMatrix2D((ww_/2, hh_/2), rz, 1); M[:, 2] += [(L-ww_)/2, (L-hh_)/2]; r = cv2.warpAffine(r, M, (L, L), flags=cv2.INTER_LINEAR)
        if blur: r = desenfoca(r, blur)
        if sombra: s = np.zeros_like(r); s[..., 3] = desenfoca(r[..., 3], h*.02); pega(c.f, s, px-r.shape[1]/2+h*.012, py-r.shape[0]/2+h*.02, sombra)
        pega(c.f, r, px-r.shape[1]/2, py-r.shape[0]/2, a)
    # ── texto ──
    def bloque(c, x, y, L, tam=64, est='600', al='l', inter=.98, col=None, t=None, fin=None, modo='gris', tr=-.055, d=1., caja=None, sal=0., dif=False, a=1., tiempos=None):
        """Racimo de renglones. Cada renglón: 'texto' o (texto, escala, estilo, sangría, color). Cada palabra entra cuando se dice."""
        if fin is not None and c.t >= fin: return
        L = [(l, 1., est, 0, None) if isinstance(l, str) else (l[0], l[1] if len(l) > 1 else 1., l[2] if len(l) > 2 and l[2] else est, l[3] if len(l) > 3 else 0, l[4] if len(l) > 4 else None) for l in L]
        ws = [w for l in L for w in l[0].split()]; ts = tiempos or (c.tiempos(ws) if t is None else [t[0]+(t[1]-t[0])*k/max(1, len(ws)) for k in range(len(ws))] if isinstance(t, (tuple, list)) else [t]*len(ws)); px0, py0, z = c.P(x, y, d); k = 0; yy = py0
        for txt, esc, es, sg, co in L:
            px = tam*esc*z; w, it, mo = estilo(es); lw = largo(txt, px, w, it, tr) if not mo else len(txt)*px*.6; xx = px0+sg*z-(lw/2 if al == 'c' else lw if al == 'r' else 0); base = yy+px*.78
            for wd in txt.split():
                tw = ts[k]; k += 1; adv = (largo(wd, px, w, it, tr)+px*(.27+tr)) if not mo else (len(wd)+1)*px*.6; g = (c.t-tw)*FPS+1
                if g > 0: c._palabra(wd, xx, base, px, w, it, tr, mo, co or col, g, modo, dif, a)
                xx += adv
            yy += px*inter
    def _palabra(c, wd, xx, base, px, w, it, tr, mo, co, g, modo, dif, a=1.):
        m, p, asc = letra(wd, px, w, it, tr, mo); X, Y = xx-p, base-asc-p; h, wm = m.shape
        if co is None and not dif: x0, x1, y0, y1 = int(max(0, xx)), int(min(W, xx+wm-2*p)), int(max(0, base-px*.75)), int(min(H, base+2)); r = c.f[y0:y1:5, x0:x1:5]; co = '#121113' if r.size and r.mean() > 142 else HUE
        md = 'dif' if dif else None
        if modo == 'bloque' and g <= 5:          # placa que se vuelve palabra
            e = expo(g/4); x1 = int(xx+(wm-2*p)*e); y0, y1 = int(base-px*.80), int(base+px*.16); cv2.rectangle(c.f, (int(xx-px*.04), y0), (x1, y1), hx(co), -1)
            if g >= 3: tinta(c.f, m, X, Y, NEG if co == HUE else HUE, a)
            return
        if modo == 'sube':
            e = expo(g/8); o = int((1-e)*px*.95); q = np.zeros_like(m);
            if o < h: q[o:] = m[:h-o] if o else m
            q[int(p+asc+px*.22):] = 0 if e < 1 else q[int(p+asc+px*.22):]; q = arrastre(q, o*.35, 90) if o > 8 else q; tinta(c.f, q, X, Y, co, a, md); return
        if modo == 'tecla': return tinta(c.f, letra(wd[:max(1, int(g*1.2))], px, w, it, tr, mo)[0], X, Y, co, a, md)
        if modo == 'zoom' and g < 7:
            e = expo(g/7); s = 1+(1-e)*.55; q = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR); q = desenfoca(q, (1-e)*px*.05); tinta(c.f, q, X-(q.shape[1]-wm)/2, Y-(q.shape[0]-h)/2, co, cl(e*1.3)*a, md); return
        if g < 4 and modo != 'corte':          # gris y suave → nítida
            q = desenfoca(m, px*(.055, .03, .012)[int(g)-1 if g >= 1 else 0]); tinta(c.f, q, X, Y+px*(.05, .02, .0)[int(g)-1 if g >= 1 else 0], co, (.38, .66, .9)[int(g)-1 if g >= 1 else 0]*a, md); return
        tinta(c.f, m, X, Y, co, a, md)
    def gigante(c, txt, x, y, px, est='300', col=None, a=1., rz=0, tr=-.075, d=1., t=0., modo='mascara', al='c', dif=False, fin=None, blur=0., dur=.5):
        """Una palabra o cifra enorme (puede salirse del cuadro o ir girada 90)."""
        if c.t < t or (fin is not None and c.t >= fin): return
        X, Y, z = c.P(x, y, d); px = px*z; w, it, mo = estilo(est); m, p, asc = letra(txt, px, w, it, tr, mo); e = expo((c.t-t+1/FPS)/dur); h, wm = m.shape; A = a
        if modo == 'mascara' and e < 1: o = int((1-e)*px*.85); q = np.zeros_like(m); q[o:] = m[:h-o] if o else m; m = arrastre(q, o*.3, 90) if o > 10 else q
        elif modo == 'abre' and e < 1: s = 1+(1-e)*.28; m = cv2.resize(m, None, fx=s, fy=1); m = arrastre(m, (1-e)*px*.35, 0); A = a*cl(e*1.6); h, wm = m.shape
        elif modo == 'funde': A = a*cl(e*1.2)
        if blur: m = desenfoca(m, blur)
        if rz in (90, -90): m = np.rot90(m, 1 if rz == 90 else 3).copy(); h, wm = m.shape; tinta(c.f, m, X-wm/2, Y-h/2, col or HUE, A, 'dif' if dif else None); return
        if rz: L = int(math.hypot(wm, h))+4; M = cv2.getRotationMatrix2D((wm/2, h/2), rz, 1); M[:, 2] += [(L-wm)/2, (L-h)/2]; m = cv2.warpAffine(m, M, (L, L)); h, wm = m.shape; tinta(c.f, m, X-wm/2, Y-h/2, col or HUE, A, 'dif' if dif else None); return
        yb = Y-p-asc+px*.36; tinta(c.f, m, X-(wm/2 if al == 'c' else p if al == 'l' else wm-p), yb, col or HUE, A, 'dif' if dif else None)
    def micro(c, x, y, L, px=17, col='#8b888d', t=0., vel=60, est='500', d=1., inter=1.42, al='l', a=1., fin=None):
        """Renglones diminutos con texto real que se teclean."""
        if c.t < t or (fin is not None and c.t >= fin): return
        X, Y, z = c.P(x, y, d); n = int((c.t-t)*vel)+1; w, it, mo = estilo(est)
        for l in L:
            if n <= 0: return
            s = l[:n]; n -= len(l); m, p, asc = letra(s, px*z, w, it, -.01 if not mo else 0, mo); lw = m.shape[1]-2*p; tinta(c.f, m, X-p-(lw if al == 'r' else lw/2 if al == 'c' else 0), Y-p, col, a); Y += px*inter*z
    # ── trazo ──
    def linea(c, P_, col=HUE, g=2, t=0., dur=.4, d=1., a=1., fin=None, punta=0, e=io, bola=0):
        if c.t < t or (fin is not None and c.t >= fin): return
        Q = np.array([c.P(*p, d)[:2] for p in P_], np.float32); q = e((c.t-t+1/FPS)/max(.03, dur)); S = np.hypot(*np.diff(Q, axis=0).T); L = S.sum()*q; o = [Q[0]]
        for k, s in enumerate(S):
            if L <= 0: break
            r = min(1, L/max(1e-3, s)); o.append(Q[k]+(Q[k+1]-Q[k])*r); L -= s
        I = (np.array(o)*8).astype(np.int32).reshape(-1, 1, 2); z = c.f if a >= .99 else c.f.copy(); cv2.polylines(z, [I], False, hx(col), max(1, int(round(g))), cv2.LINE_AA, 3)
        if bola: u = o[-1]; cv2.circle(z, (int(u[0]*8), int(u[1]*8)), int(bola*8), hx(col), -1, cv2.LINE_AA, 3)
        if a < .99: c.f[:] = cv2.addWeighted(z, a, c.f, 1-a, 0)
    def rect(c, x, y, w, h, col=NAR, t=0., fin=None, a=1., d=1., inv=False, g=0, modo=None, dur=.25):
        if c.t < t or (fin is not None and c.t >= fin): return
        X, Y, z = c.P(x, y, d); e = expo((c.t-t+1/FPS)/dur) if modo else 1; w, h = w*z, h*z
        if modo == 'x': X0, X1, Y0, Y1 = X-w/2, X-w/2+w*e, Y-h/2, Y+h/2
        elif modo == 'y': X0, X1, Y0, Y1 = X-w/2, X+w/2, Y+h/2-h*e, Y+h/2
        else: X0, X1, Y0, Y1 = X-w/2, X+w/2, Y-h/2, Y+h/2
        X0, Y0, X1, Y1 = [int(round(v)) for v in (X0, Y0, X1, Y1)]
        if g: cv2.rectangle(c.f, (X0, Y0), (X1, Y1), hx(col), g, cv2.LINE_AA); return
        q = c.f[max(0, Y0):max(0, Y1), max(0, X0):max(0, X1)]
        if q.size: q[:] = 255-q if inv else cv2.addWeighted(np.full_like(q, 0)+np.array(hx(col), np.uint8), a, q, 1-a, 0)
    def cruz(c, x, y, r=16, col='#77747a', g=2, d=1.): X, Y, z = c.P(x, y, d); cv2.line(c.f, (int(X-r), int(Y)), (int(X+r), int(Y)), hx(col), g, cv2.LINE_AA); cv2.line(c.f, (int(X), int(Y-r)), (int(X), int(Y+r)), hx(col), g, cv2.LINE_AA)
    def registro(c, col='#8f8c92', m=54, a=1.):
        for x in (m, W-m):
            for y in (m+70, H-m-70): c.cruz(x, y, 13, col, 2, .0)
    def marco(c, x, y, w, h, l=34, col=HUE, g=3, t=0., d=1., dur=.3, fin=None):
        """Esquinas de visor que llegan de afuera."""
        if c.t < t or (fin is not None and c.t >= fin): return
        e = expo((c.t-t+1/FPS)/dur); X, Y, z = c.P(x, y, d); k = 1+(1-e)*.6; w, h, l = w*z*k/2, h*z*k/2, l*z
        for sx in (-1, 1):
            for sy in (-1, 1): px, py = X+sx*w, Y+sy*h; cv2.line(c.f, (int(px), int(py)), (int(px-sx*l), int(py)), hx(col), g, cv2.LINE_AA); cv2.line(c.f, (int(px), int(py)), (int(px), int(py-sy*l)), hx(col), g, cv2.LINE_AA)
    def parches(c, n=5, amp=.5, semilla=0, col=None, hasta=.2):
        """Recuadros en negativo que titilan al entrar."""
        if c.t > hasta: return
        r = rnd('par', c.k, c.i//2, semilla)
        for _ in range(n): w, h = int(r.uniform(.12, amp)*W), int(r.uniform(.03, .16)*H); x, y = int(r.uniform(-.05, .9)*W), int(r.uniform(.05, .9)*H); q = c.f[max(0, y):y+h, max(0, x):x+w]; q[:] = 255-q if col is None else np.array(hx(col), np.uint8)
# ───────── acabado de lente ─────────
def acabado(f, i, fuerza=1.):
    def ms():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.60))**2); o = (np.clip((d-.72)/.5, 0, 1)*230).astype(np.uint8); v = (np.clip(1.0-.42*np.clip(d-.42, 0, 1)**1.8, 0, 1)*255).astype(np.uint8); m = (.5+.25*(np.cos(xx*2*math.pi/4)+np.cos(yy*2*math.pi/4))); m = (255-14*m*fuerza).astype(np.uint8); return o, cv2.merge([v]*3), cv2.merge([m]*3)
    o, v, m = cache(('ac', fuerza), ms); k = .0026*fuerza; b, g, r = cv2.split(f); Z = lambda s: np.float32([[s, 0, W/2*(1-s)], [0, s, H/2*(1-s)]]); r = cv2.warpAffine(r, Z(1+k), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = cv2.warpAffine(b, Z(1-k), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); f = cv2.merge([b, g, r])
    q = cv2.resize(f, (W//4, H//4), interpolation=cv2.INTER_AREA); bl = cv2.GaussianBlur(q, (0, 0), 1.6); f = mezcla(f, cv2.resize(bl, (W, H)), o)          # orillas suaves
    hi = cv2.GaussianBlur(cv2.subtract(q, (150, 150, 150)), (0, 0), 9); f = cv2.add(f, cv2.convertScaleAbs(cv2.resize(hi, (W, H)), alpha=.34))          # halo de luces
    f = cv2.multiply(f, v, scale=1/255); f = cv2.multiply(f, m, scale=1/255); gr = cache('grano', lambda: [np.random.default_rng(s).normal(0, 5.2, (H//2+40, W//2+40)).astype(np.float32) for s in range(5)])[i % 5]; r_ = rnd('g', i); a, b_ = r_.randrange(40), r_.randrange(40); n = cv2.resize(gr[a:a+H//2, b_:b_+W//2], (W, H), interpolation=cv2.INTER_LINEAR); n = cv2.merge([n]*3); return np.clip(f.astype(np.float32)+n*fuerza, 0, 255).astype(np.uint8)
# ───────── transiciones ─────────
def tr_latigo(A, B, i, n, eje='x', dir=1, giro=0.):
    q = (i+1)/(n+1); e = io(q); L = W if eje == 'x' else H; o = -dir*e*L; X = np.zeros_like(B)
    for im, off in ((A, o), (B, o+dir*L)):
        M = cv2.getRotationMatrix2D((W/2, H/2), giro*math.sin(math.pi*q), 1+.12*math.sin(math.pi*q)*(giro != 0)).astype(np.float32); M[0 if eje == 'x' else 1, 2] += off; X = cv2.max(X, cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_CONSTANT))
    v = math.sin(math.pi*q); return canales(arrastre(X, L*.20*v, 0 if eje == 'x' else 90), 16*v, 0 if eje == 'x' else 90)
def tr_zoom(A, B, i, n, dir=1):
    q = (i+1)/(n+1); Z = lambda im, s: cv2.warpAffine(im, np.float32([[s, 0, W/2*(1-s)], [0, s, H/2*(1-s)]]), (W, H), borderMode=cv2.BORDER_REFLECT_101)
    if q < .5: u = q/.5; f = zoomblur(Z(A, 1+u**2.4*(1.1 if dir > 0 else -.35)), .34*u**1.5)
    else: u = expo((q-.5)/.5); f = zoomblur(Z(B, (1.0+(1-u)*(-.32 if dir > 0 else .7))), .26*(1-u))
    return canales(f, 9*math.sin(math.pi*q), 90)
def tr_parches(A, B, i, n, semilla=0):
    r = rnd('tp', semilla); f = A.copy(); K = [(r.uniform(-.05, .85), r.uniform(-.03, .92), r.uniform(.14, .62), r.uniform(.04, .24), r.random()) for _ in range(16)]; m = int(16*((i+1)/n)**.8)
    for x, y, w, h, u in K[:m]: a, b, c, d = int(max(0, y)*H), int(min(1, y+h)*H), int(max(0, x)*W), int(min(1, x+w)*W); q = B[a:b, c:d]; f[a:b, c:d] = 255-duro(q) if u < .3 and i < n-1 else q
    return f
def tr_tiras(A, B, i, n, eje='x', k=9):
    q = ioexpo((i+1)/(n+1)); f = np.empty_like(B); h = H//k+1
    for a in range(k): y0, y1 = a*h, min(H, (a+1)*h); s = 1 if a % 2 else -1; e = cl(q*1.35-.35*a/k); o = int(W*e); f[y0:y1] = np.hstack([A[y0:y1], B[y0:y1]])[:, o:o+W] if s > 0 else np.hstack([B[y0:y1], A[y0:y1]])[:, W-o:2*W-o]
    return arrastre(f, W*.06*math.sin(math.pi*q))
def tr_neg(A, B, i, n): return (255-duro(B, 1.7, -40)) if i % 2 == 0 else cv2.convertScaleAbs(B, alpha=1.5, beta=20)
def tr_flash(A, B, i, n): u = 1-(i+1)/(n+1); return cv2.addWeighted(cv2.convertScaleAbs(B, alpha=1+1.2*u), 1-u*.8, np.full_like(B, 255), u*.8, 0)
def tr_funde(A, B, i, n): u = io((i+1)/(n+1)); return cv2.addWeighted(desenfoca(A, 14*u), 1-u, desenfoca(B, 14*(1-u)), u, 0)
TR = {'latigo': (tr_latigo, 6), 'zoom': (tr_zoom, 8), 'parches': (tr_parches, 5), 'tiras': (tr_tiras, 7), 'neg': (tr_neg, 2), 'flash': (tr_flash, 3), 'funde': (tr_funde, 7)}
# ───────── documento ─────────
class Doc:
    def __init__(s, id, voz):
        s.id = id; w = json.load(open(voz if voz.endswith('.json') else voz+'/palabras.json', encoding='utf-8')); w = w['palabras'] if isinstance(w, dict) else w; w = [{'w': x.get('w', x.get('palabra')), 's': x.get('s', x.get('ini')), 'e': x.get('e', x.get('fin'))} for x in w]; s.W = [{**x, 'n': nrm(x['w'])} for x in w if nrm(x['w'])]; s.S = []; s.fin_voz = s.W[-1]['e']
    def busca(s, txt, desde=0., n=0):
        ws = [nrm(x) for x in txt.split()]; k = 0
        for a in range(len(s.W)):
            if s.W[a]['s'] >= desde-1e-6 and all(a+b < len(s.W) and s.W[a+b]['n'] == x for b, x in enumerate(ws)):
                if k == n: return s.W[a]['s']
                k += 1
        raise SystemExit(f'{s.id}: no encuentro «{txt}» desde {desde:.2f}')
    def sig(s, w, desde, hasta):
        q = nrm(w)
        if not q: return None
        for x in s.W:
            if desde <= x['s'] <= hasta and x['n'] == q: return x['s']
        return None
    def E(s, ref, fn, tr=None, **k):
        """ref: '@frase' (cuando se dice), '@frase-4' (4 cuadros antes) o segundos. tr: 'latigo' o ('latigo', {opciones})."""
        a = s.S[-1]['f'] if s.S else -1
        if isinstance(ref, str): m = re.match(r'@(.+?)([+-]\d+)?$', ref); f = round(s.busca(m.group(1), max(0, (a+1)/FPS))*FPS)+int(m.group(2) or 0)
        else: f = round(ref*FPS)
        s.S.append(dict(f=max(f, a+1) if s.S else 0, fn=fn, tr=(tr, {}) if isinstance(tr, str) else tr)); return s
    def cierra(s, cola=1.):
        s.total = round((s.fin_voz+cola)*FPS)
        for a, x in enumerate(s.S): x['n'] = (s.S[a+1]['f'] if a+1 < len(s.S) else s.total)-x['f']
        return s
    def escena(s, k, i): x = s.S[k]; c = C(s, i, x['n'], x['f'], k); x['fn'](c); return c.f
    def cuadro(s, g, fin=True):
        k = max(a for a, x in enumerate(s.S) if x['f'] <= g); x = s.S[k]; i = g-x['f']; f = s.escena(k, i)
        if x['tr'] and k:
            fn, n = TR[x['tr'][0]]; o = dict(x['tr'][1]); n = min(o.pop('n', n), x['n'])
            if i < n: A = s.escena(k-1, s.S[k-1]['n']+i) if x['tr'][0] not in ('neg', 'flash') else f; f = fn(A, f, i, n, **o)
        return acabado(f, g) if fin else f
def hoja(doc, out_, cada=12, cols=12, w=150, a=0, b=None, fs=None):
    T = []
    for g in (fs or range(a, b or doc.total, cada)):
        f = cv2.resize(doc.cuadro(g), (w, w*H//W), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{g/FPS:.1f}', (3, 13), 0, .4, (0, 0, 0), 3); cv2.putText(f, f'{g/FPS:.1f}', (3, 13), 0, .4, (0, 255, 255), 1); T.append(f)
    while len(T) % cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(out_, np.vstack([np.hstack(T[k:k+cols]) for k in range(0, len(T), cols)]), [1, 87]); print(len(T), out_)
def rinde(doc, out_, a=0, b=None, crf=17):
    import subprocess; b = b or doc.total; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', out_], stdin=subprocess.PIPE)
    for g in range(a, b): p.stdin.write(doc.cuadro(g).tobytes())
    p.stdin.close(); p.wait()
