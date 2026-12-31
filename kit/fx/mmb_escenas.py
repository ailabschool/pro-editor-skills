"""Escenas mmb: lo que ocho videos de «documental de hipercorte» hacen y las escenas generales mm_ no cubren.

mmb_capas es la mesa de trabajo: un fondo (toma, papel, cielo, color) y una lista de capas (texto, foto, persona, objeto, figura) con su
segundo de entrada, su salida y su movimiento. Las demás son mecanismos con nombre propio (mosaico, foco de grupo, lienzo, cilindro…).
Coordenadas: x, y y tamaños en fracción del cuadro NATIVO de la escena (p.nativo "h" 1280×720 o "v" 720×1280); el otro formato se
recompone solo y admite ajustes con sufijo (xv, yv, pxv, wv para vertical; xh, yh, pxh, wh para horizontal).
p.mapa = [[toma, tratamiento, cuadro_de_inicio], …] por corte: qué toma se ve y cómo (neg, borroso, negro, blanco, gris, quemado, solar…)."""
import cv2, math, os, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(os.path.dirname(HERE), "fonts")
NOMBRES = "mm cl out expo io hx rnd T pega desenfoca toma mate mezcla cache papel tarjeta foto base elige camara trama recorta fondo".split()
def _trae():
    """Los helpers de la escena general se toman del motor la primera vez (los plugins cargan en orden alfabético)."""
    if "toma" not in globals():
        G = PE.PLUGIN_SHOTS["mm_metraje"].__globals__
        for n in NOMBRES: globals()[n] = G[n]
def reparto(s):
    """p.clips: reparto fijo (el mismo protagonista en todo el video), con archivos de la misma carpeta de material; si falta alguno se ignora."""
    C = (s.get("p") or {}).get("clips"); M = s.get("tomas") or []; d = next((os.path.dirname(m["src"]) for m in M if m), None)
    if not C or not d or s.get("_rep"): return s
    N = [{**c, "src": os.path.join(d, c["src"]), **({"mate": os.path.join(d, c["mate"])} if c.get("mate") else {})} for c in C if os.path.exists(os.path.join(d, c["src"]))]
    if N: s["tomas"] = N+[m for m in M if m][(1 if M and M[0] and M[0].get("mate") else 0):]
    s["_rep"] = True; return s
def escena(fn):
    def w(R, s, i, k):                                       # el color medido va por corte en p.looks; el recorte de persona entra con su color
        _trae(); s = reparto(s); return fn(R, s if (s.get("p") or {}).get("con_look") else {**s, "tomas": [{a: b for a, b in m.items() if a != "look"} if m else m for m in s.get("tomas") or [None]]}, i, k)
    w.__doc__ = fn.__doc__; w.__name__ = fn.__name__; return w

# ───────── tratamientos y texturas ─────────
def trata(f, q):
    """Un cuadro con carácter: los tratamientos de 1–3 cuadros medidos en los cortes."""
    if not q: return f
    if q == "neg": return 255-f
    if q == "borroso": return PE.dir_blur(f, f.shape[1]*.045, 0)
    if q == "vertical": return cv2.convertScaleAbs(PE.dir_blur(f, f.shape[0]*.2, 90), alpha=1.15, beta=25)
    if q == "negro": return cv2.convertScaleAbs(f, alpha=.05, beta=4)
    if q == "blanco": return np.full_like(f, 250)
    if q == "gris": return np.full_like(f, 128)
    if q == "quemado": return cv2.convertScaleAbs(PE.zoom_blur(f, .12, 5), alpha=2.3, beta=30)
    if q == "estalla": return cv2.convertScaleAbs(PE.zoom_blur(f, .5, 8), alpha=2.6, beta=-20)
    if q == "solar":                                       # solarizado: curva en V por canal y tonos cruzados
        g = cv2.LUT(f, np.abs(np.arange(256)*2-255).astype(np.uint8)); b, v, r = cv2.split(g); return cv2.convertScaleAbs(cv2.merge([r, cv2.convertScaleAbs(v, alpha=.75), b]), alpha=.72)
    if q == "psico":
        h = cv2.cvtColor(255-f, cv2.COLOR_BGR2HSV); h[..., 1] = cv2.convertScaleAbs(h[..., 1], alpha=2.2, beta=50); return cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    if q == "bn": return cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    if q == "calido": return PE.grade(cv2.convertScaleAbs(trata(f, "bn"), alpha=1.5, beta=-42), {"stops": [(0, "#050203"), (.3, "#5a1a0c"), (.62, "#c8693a"), (1, "#ffe9d2")], "mix": .86})
    if q == "duro": return cv2.convertScaleAbs(f, alpha=1.7, beta=-55)
    if q == "oscuro": return cv2.convertScaleAbs(f, alpha=.42)
    if q == "verde": return PE.grade(f, {"stops": [(0, "#020a05"), (.5, "#2f7a45"), (1, "#a9d6b4")], "mix": .8})
    if q == "rojo": return PE.grade(f, {"stops": [(0, "#180709"), (.45, "#b01722"), (1, "#fad3d6")], "mix": 1})
    if q == "rojoneg": return PE.grade(255-f, {"stops": [(0, "#d4141a"), (.5, "#ee6d70"), (1, "#fff7f8")], "mix": 1})
    if q == "umbral": return PE.grade(f, {"poster": {"thr": .38, "soft": .16, "lo": "#050303", "hi": "#dbb6b6"}})
    if q == "falla": return falla_rgb(f)
    if q == "pixel": h, w = f.shape[:2]; return cv2.resize(cv2.resize(f, (max(2, w//70), max(2, h//70)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)
    if q == "franjas":                                     # tres franjas verticales, la de en medio en negativo
        f = f.copy(); w = f.shape[1]; f[:, int(w*.33):int(w*.66)] = 255-f[:, int(w*.33):int(w*.66)]; return f
    if q == "franjas2": f = 255-f; w = f.shape[1]; f[:, int(w*.33):int(w*.66)] = 255-f[:, int(w*.33):int(w*.66)]; return f
    if isinstance(q, (list, tuple)): return PE.grade(f, {"stops": [(j/(len(q)-1), c) for j, c in enumerate(q)], "mix": 1})
    return f
def falla_rgb(f):
    h, w = f.shape[:2]; g = cv2.convertScaleAbs(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), alpha=2.4, beta=-120); d = max(3, w//130); r = np.zeros_like(f)
    for c, o in ((0, -d), (1, 0), (2, d)): r[..., c] = np.roll(g, o, 1)
    for y in range(0, h, max(3, h//150)): r[y] = r[y]//3
    n = np.random.default_rng(h+int(f[::40, ::40].mean()))
    for _ in range(5): y = int(n.integers(0, h-8)); a = int(n.integers(4, max(6, h//22))); r[y:y+a] = np.roll(r[y:y+a], int(n.integers(-w//12, w//12)), 1)
    return r
def textura(f, q):
    """tubo: rayas verticales finas, viñeta y polvo de papel impreso (video DT7)."""
    if not q: return f
    H, W = f.shape[:2]
    def mk():
        x = np.arange(W, dtype=np.float32); a = (.955+.045*np.cos(x*2*math.pi/max(3, min(W, H)/160)))[None]; r = np.random.default_rng(3); n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)*.045; n += cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//16+1, W//16+1)).astype(np.float32), (0, 0), 2), (W, H))*.12
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = ((xx/W-.5)**2+(yy/H-.5)**2)*2; m = a*(1+n)*(1-.3*np.clip(d-.12, 0, 1))
        return cv2.merge([(np.clip(m, 0, 1.2)*200).astype(np.uint8)]*3)
    return cv2.multiply(f, cache(("tubo", W, H), mk), scale=1/200)

# ───────── letra ─────────
LETRAS = {"gorda": ("kt/Archivo-var.ttf", {"wght": 900, "wdth": 98}, -.02, .97), "cond": ("kt/Archivo-var.ttf", {"wght": 900, "wdth": 68}, -.025, 1), "extra": ("kt/Archivo-var.ttf", {"wght": 900, "wdth": 125}, -.02, 1),
          "serifb": ("PTSerif-Bold.ttf", None, -.045, .8), "serif": ("InstrumentSerif-Regular.ttf", None, -.03, 1), "alta": ("eg/BebasNeue-Regular.ttf", None, .0, .92), "impacto": ("ce/Anton-Regular.ttf", None, .0, 1),
          "maquina": ("eg/CourierPrime-Bold.ttf", None, -.02, 1), "mano": ("PermanentMarker-Regular.ttf", None, 0, 1), "pixel": ("bf/PixelifySans-var.ttf", None, 0, 1),
          "fina": ("Inter-var.ttf", {"opsz": 32, "wght": 480}, -.055, 1), "sans": ("Inter-var.ttf", {"opsz": 32, "wght": 680}, -.06, 1), "negra": ("Inter-var.ttf", {"opsz": 32, "wght": 820}, -.065, 1), "italica": ("Inter-Italic-var.ttf", {"opsz": 32, "wght": 820}, -.06, 1)}
_F = {}
def letra(est, px):
    est = est if est in LETRAS else {"condensada": "impacto", "mono": "maquina"}.get(est, "sans")
    if (est, px) not in _F:
        a, ax, tr, sx = LETRAS[est]; f = ImageFont.truetype(os.path.join(FD, a), px)
        if ax:
            try: f.set_variation_by_axes([{"weight": ax.get("wght"), "width": ax.get("wdth"), "optical size": ax.get("opsz")}.get((v["name"].decode() if isinstance(v["name"], bytes) else v["name"]).lower()) or v["default"] for v in f.get_variation_axes()])
            except Exception: pass
        _F[(est, px)] = (f, tr, sx)
    return _F[(est, px)]
def mide(t, px, est): f, tr, sx = letra(est, px); return (sum(f.getlength(c) for c in t)+tr*px*max(0, len(t)-1))*sx
_TX = {}
def TX(t, px, est="sans", col="#ffffff", ex=None, borde=None, halo=0., hcol=None, hueco=False, sombra=0., bandas=0):
    """Texto a BGRA con extrusión en capas (ex: [color, dx, dy] en em), borde de color, halo y contorno hueco."""
    px = max(7, int(px)); k = (t, px, est, col, str(ex), str(borde), halo, hcol, hueco, sombra, bandas)
    if k in _TX: return _TX[k]
    if len(_TX) > 1500: _TX.clear()
    f, tr, sx = letra(est, px); asc, des = f.getmetrics(); P = int(px*(.12+max(abs(v) for v in (ex[1:] if ex else [0]))+(borde[1] if borde else 0)+3*max(halo, sombra)))+3; w = int(sum(f.getlength(c) for c in t)+tr*px*max(0, len(t)-1))+4
    m = Image.new("L", (max(1, w)+2*P, asc+des+2*P), 0); d = ImageDraw.Draw(m); x = P
    for c in t: d.text((x, P), c, font=f, fill=255); x += f.getlength(c)+tr*px
    a = np.asarray(m); 
    if sx != 1: a = cv2.resize(a, (int(a.shape[1]*sx), a.shape[0]), interpolation=cv2.INTER_AREA)
    H, W = a.shape; C = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    def pon(mk, c):
        nonlocal C, A
        v = mk.astype(np.float32)/255; z = v+A*(1-v); C = np.where(z[..., None] > 1e-4, (np.array(hx(c), np.float32)*v[..., None]+C*(A*(1-v))[..., None])/np.maximum(z, 1e-4)[..., None], C); A = z
    ker = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*q+1, 2*q+1))
    if halo: pon(cv2.convertScaleAbs(cv2.GaussianBlur(a, (0, 0), px*halo), alpha=1.5), hcol or col)
    if sombra: pon(cv2.convertScaleAbs(cv2.GaussianBlur(a, (0, 0), px*sombra), alpha=.75), "#000000")
    base_ = cv2.dilate(a, ker(max(1, int(px*borde[1])))) if borde else a
    if ex:
        n = max(2, int(max(abs(ex[1]), abs(ex[2]))*px)); e = np.zeros_like(a)
        for j in range(1, n+1): e = cv2.max(e, cv2.warpAffine(base_, np.float32([[1, 0, ex[1]*px*j/n], [0, 1, ex[2]*px*j/n]]), (W, H)))
        pon(e, ex[0])
    if borde: pon(base_, borde[0])
    if hueco: a = cv2.subtract(a, cv2.erode(a, ker(max(1, int(px*.018)))))
    if bandas:                                             # rota en rebanadas: huecos horizontales y corrimiento alterno
        a = a.copy(); q = max(3, int(px*bandas))
        for y in range(0, H, q): a[y:y+q] = np.roll(a[y:y+q], int(px*.018*((y//q*7) % 5-2)), 1); a[y:y+max(1, q//4)] = 0
    pon(a, col); r = np.dstack([np.clip(C, 0, 255), A*255]).astype(np.uint8); _TX[k] = r; return r
def rota(im, rz):
    if abs(rz) < .15: return im
    h, w = im.shape[:2]; a = math.radians(rz); L = (int(abs(w*math.cos(a))+abs(h*math.sin(a)))+2, int(abs(h*math.cos(a))+abs(w*math.sin(a)))+2); M = cv2.getRotationMatrix2D((w/2, h/2), rz, 1); M[:, 2] += [L[0]/2-w/2, L[1]/2-h/2]; return cv2.warpAffine(im, M, L, flags=cv2.INTER_LINEAR)
def dif(f, r, x, y, an="c"):
    """Texto en mezcla diferencia: blanco sobre oscuro, negro sobre claro."""
    m = np.zeros(f.shape, np.uint8); PE.blit(m, np.dstack([np.full(r.shape[:2]+(3,), 255, np.uint8), r[..., 3]]), x, y, 1, 1, an); return cv2.absdiff(f, m)

# ───────── lienzo nativo: medidas que se recomponen por formato ─────────
class Lz:
    def __init__(s, R, p):
        s.W, s.H = R.W, R.H; s.U = PE.corto(R.W, R.H); s.V = R.H > R.W; s.nv = p.get("nativo", "h") == "v"; s.igual = s.V == s.nv; s.NW, s.NH = (s.U, s.U*16/9) if s.nv else (s.U*16/9, s.U); s.suf = "v" if s.V else "h"; s.zz = 1.
    def g(s, l, k, d=None):
        """Valor propio del formato: x → xv en vertical o xh en horizontal si existe."""
        return l.get(k+s.suf, l.get(k, d))
    def propio(s, l, k): return k+s.suf in l
    def xy(s, l, x=None, y=None):
        x = s.g(l, "x", .5) if x is None else x; y = s.g(l, "y", .5) if y is None else y
        if s.igual or s.propio(l, "x"): X = x*s.W
        elif s.V: X = x*s.W
        else: X = s.W/2+(x-.5)*s.NW*.78*s.zz
        if s.igual or s.propio(l, "y"): Y = y*s.H
        elif s.V: Y = s.H*.47+(y-.5)*s.NH*1.2
        else: Y = s.H/2+(y-.5)*s.H*s.zz
        return X, Y
    def k(s, foto=False): return 1. if s.igual else (.78 if foto else .92) if s.V else .62*s.zz
    def ajusta(s, C):
        """Vertical → horizontal: agranda la composición hasta llenar el alto (y no más), sin tocar lo que ya trae medida propia."""
        if s.igual or s.V or not C: return s
        E = .2
        for l in C:
            t = l.get("t", "texto")
            if l.get("lleno") or t in ("cintillo", "red", "linea") or s.propio(l, "y"): continue
            h = {"texto": l.get("px", .1)*.42*(1+str(l.get("txt") or "").count("\n")), "foto": l.get("w", .5)*l.get("ar", .56)*(.75 if l.get("marco") else .55), "objeto": l.get("h", .5)*.5, "circulo": l.get("r", .3), "rect": l.get("h", .5)*.5, "persona": l.get("hw", .3)*1.2, "extra": .75}.get(t, .2); E = max(E, abs(l.get("y", .5)-.5)+h*.5625)
        s.zz = min(1.7, max(1., .47/E)); return s

# ───────── personas: cabeza, recorte y grupo ─────────
def cabeza(R, m):
    """Centro y ancho de la cabeza en fracción del clip, leídos del mate (o del foco si no hay)."""
    def mk():
        im = R.source(m["src"]).frame(m.get("in", .4)); h, w = im.shape[:2]; fx, fy = m.get("foco", (.5, .4)); D = (fx, fy, .2*h/w, h/w)
        if not m.get("mate"): return D
        a = R.source(m["mate"]).frame(m.get("in", .4))[..., 0]; a = cv2.resize(a, (160, 120)) > 128; n, L, st, _ = cv2.connectedComponentsWithStats(a.astype(np.uint8))
        if n < 2: return D
        a = L == 1+int(np.argmax(st[1:, 4])); ys = np.where(a.sum(1) > 3)[0]
        if len(ys) < 20: return D
        y0 = ys[0]; mx = 0; cx = fx
        for y in range(y0, min(119, y0+70)):
            xs = np.where(a[y])[0]; wd = len(xs)
            if wd > mx: mx = wd; cx = xs.mean()/160
            elif y-y0 > 14 and wd < mx*.86: break
            if mx > 66: mx = 40; break
        mx = min(max(mx, 14), 62)
        if m.get("foco") and 0 < m["foco"][1]*120-y0:                                       # el foco del índice cae en la nariz: corrige tamaño y centro
            d = m["foco"][1]*120-y0; mx = min(max(mx, .95*d), 1.35*d); return (.3*cx+.7*m["foco"][0], m["foco"][1]-.1*mx/120, mx/160, h/w)
        return (cx, (y0+mx*.66)/120, mx/160, h/w)
    return cache(("cab", m["src"], m.get("in", .4)), mk)
def persona(R, m, t, hw, trat=None, sil=None, borde=0, bcol="#ffffff", bn=False, fijo=False):
    """Persona recortada con la cabeza de ancho hw px: devuelve BGRA y el punto de la cabeza dentro del recorte."""
    cx, cy, cw, _ = cabeza(R, m); T0 = m.get("in", .4)+(0 if fijo or m.get("fijo") else t)
    def mk():
        im = R.source(m["src"]).frame(T0); h, w = im.shape[:2]; z = hw/(cw*w); L = (max(4, int(w*z)), max(4, int(h*z))); ip = cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR; c = cv2.resize(im, L, interpolation=ip)
        if m.get("mate"): a = cv2.resize(cv2.LUT(R.source(m["mate"]).frame(T0)[..., 0], np.clip((np.arange(256)-90)*255/90, 0, 255).astype(np.uint8)), L, interpolation=ip)
        else:
            yy, xx = np.mgrid[0:L[1], 0:L[0]].astype(np.float32); a = (np.clip(1.6-1.6*(((xx/L[0]-cx)/.3)**2+((yy/L[1]-cy-.2)/.55)**2), 0, 1)*255).astype(np.uint8)
        if m.get("look") and not bn: c = PE.grade(c, m["look"])
        if bn: c = trama(c) if bn == "trama" else cv2.convertScaleAbs(trata(c, "bn"), alpha=1.2, beta=-14)
        if trat: c = trata(c, trat)
        if sil: c = np.full_like(c, hx(sil))
        if borde:
            b = max(1, int(borde)); e = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*b+1, 2*b+1))); A = a[..., None]/255.; c = (c*A+np.array(hx(bcol))*(1-A)).astype(np.uint8); a = e
        return np.dstack([c, a])
    r = cache(("per", m["src"], T0, int(hw), str(trat), sil, borde, bn), mk) if (fijo or m.get("fijo")) else mk(); return r, (cx*r.shape[1], cy*r.shape[0])
def pon_persona(R, f, m, t, x, y, hw, al=1., sombra=False, piso=False, funde=False, **q):
    r, (hx_, hy_) = persona(R, m, t, hw, **q)
    if funde: r = r.copy(); u = r.shape[0]//3; r[-u:, :, 3] = (r[-u:, :, 3]*np.linspace(1, 0, u, dtype=np.float32)[:, None]).astype(np.uint8)      # el busto se desvanece abajo
    if piso: y = min(max(y, f.shape[0]+2-(r.shape[0]-hy_)), y+f.shape[0]*.08); r = cuerpo(r, f.shape[0]+2-(y+r.shape[0]-hy_))      # el corte del cuerpo nunca queda a la vista
    if sombra: s_ = np.dstack([np.zeros_like(r[..., :3]), cv2.blur(r[..., 3], (max(3, int(hw*.18)),)*2)]); PE.blit(f, s_, x-hx_+r.shape[1]/2+hw*.04, y-hy_+r.shape[0]/2+hw*.03, .5*al)
    PE.blit(f, r, x-hx_+r.shape[1]/2, y-hy_+r.shape[0]/2, al); return f
def gente(M): return [m for m in M if m and m.get("mate")] or [m for m in M if m]
def suelta(R, m):
    """¿El recorte flota limpio? (el cuerpo no llega a los lados del clip)"""
    def mk(): a = R.source(m["mate"]).frame(m.get("in", .4)+.5)[..., 0] > 128; return max(a[:, :6].mean(), a[:, -6:].mean()) < .2
    return cache(("suelta", m["src"]), mk) if m.get("mate") else False
def libres(R, M): G = gente(M); return sorted(G, key=lambda m: not suelta(R, m))
def cuerpo(r, n):
    """Prolonga hacia abajo la ropa del recorte n px (cada vez más oscura) para que el corte del clip no se vea."""
    n = int(n)
    if n < 2: return r
    b = cv2.copyMakeBorder(r, 0, n, 0, 0, cv2.BORDER_REPLICATE); h, w = r.shape[:2]; u = max(2, int(h*.3)); t = r[h-max(2, h//12):h, :, :3].mean(0, keepdims=True); t = cv2.GaussianBlur(t.astype(np.float32), (0, 0), max(1, w*.1), borderType=cv2.BORDER_REPLICATE)*np.concatenate([np.linspace(1, .75, u), np.linspace(.75, .25, n)]).astype(np.float32)[:, None, None]
    k = np.concatenate([np.linspace(0, 1, u)**1.4, np.ones(n)]).astype(np.float32)[:, None, None]; b[h-u:, :, :3] = np.clip(b[h-u:, :, :3]*(1-k)+t*k, 0, 255); return b
def grupo(R, M, W, H, n=None, sem=0):
    """Foto de grupo armada con personas propias: dos filas sobre pared gris. Devuelve imagen, y por persona su mate y su cabeza."""
    G = [m for m in gente(M) if suelta(R, m)] or gente(M)
    def mk():
        g = G[:max(3, min(len(G), 11))]; V = H > W; at = min(6, max(2, len(g)//2+1)) if not V else 3; N = max(len(g), 2*at-1) if not V else 9; r = random.Random(sem); f = papel(R, W, H, "#8d8f93", .35, False); U = min(W, H); hw = (W/(at+.7))*(.47 if not V else .52); D = []
        yy = np.linspace(1.08, .72, H, dtype=np.float32)[:, None, None]; f = np.clip(f*yy, 0, 255).astype(np.uint8); fila = [(b, 0) for b in range(at)]+[(b, 1) for b in range(N-at)] if not V else [(b, a) for a in range(3) for b in range(3)]
        for q, (b, fl) in enumerate(fila):
            m = {**g[q % len(g)], "fijo": True, "in": g[q % len(g)].get("in", .4)+(1.1 if q >= len(g) else 0)}; tot = (at if not fl else N-at) if not V else 3; x = W*((b+.5+(.25 if V and fl == 1 else 0)-(.1 if V else 0))/tot*(.96 if not fl else .8)+(.02 if not fl else .1)); y = H*((.27, .56)[fl] if not V else (.24, .43, .64)[fl])+r.uniform(-.025, .025)*H; h = hw*(1.08 if fl else .95)*r.uniform(.95, 1.05)
            pz, (px_, py_) = persona(R, m, 0, h, fijo=True); 
            n_ = pz.shape[0]; pz = cuerpo(pz, h*1.9); m_ = pz.shape[0]-n_; pz[n_:, :, 3] = (pz[n_:, :, 3]*np.linspace(1, 0, m_, dtype=np.float32)[:, None]).astype(np.uint8)
            if q >= len(g): pz = pz[:, ::-1]; px_ = pz.shape[1]-px_
            al = np.zeros((H, W, 3), np.uint8); PE.blit(f, np.dstack([np.zeros_like(pz[..., :3]), cv2.blur(pz[..., 3], (int(h*.3)|1,)*2)]), x-px_+pz.shape[1]/2, y-py_+pz.shape[0]/2, .45)
            PE.blit(f, pz, x-px_+pz.shape[1]/2, y-py_+pz.shape[0]/2); PE.blit(al, np.dstack([np.full_like(pz[..., :3], 255), pz[..., 3]]), x-px_+pz.shape[1]/2, y-py_+pz.shape[0]/2)
            for d in D: d["mate"] = cv2.multiply(d["mate"], 255-al[..., 0], scale=1/255)
            D.append({"mate": al[..., 0].copy(), "x": x, "y": y, "hw": h})
        im = cv2.addWeighted(f, .9, cv2.GaussianBlur(f, (0, 0), U*.004), .1, 0); return im, D
    return cache(("grupo", tuple(m["src"] for m in G), W, H, sem), mk)

# ───────── objetos dibujados ─────────
class Dib:
    """Pizarra de 1000×1000 (o w×h) con antialias por sobremuestreo; colores hex."""
    def __init__(s, w=1000, h=1000): s.im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def poli(s, P, c, l=None, a=0): s.d.polygon([tuple(p) for p in P], fill=c); a and s.d.line([tuple(p) for p in P]+[tuple(P[0])], fill=l, width=a, joint="curve"); return s
    def circ(s, x, y, r, c=None, l=None, a=0, ry=None): ry = ry or r; s.d.ellipse((x-r, y-ry, x+r, y+ry), fill=c, outline=l, width=a); return s
    def rec(s, x0, y0, x1, y1, c=None, r=0, l=None, a=0): s.d.rounded_rectangle((x0, y0, x1, y1), r, fill=c, outline=l, width=a); return s
    def lin(s, P, c, a=10):
        s.d.line([tuple(p) for p in P], fill=c, width=a, joint="curve")
        for p in (P[0], P[-1]): s.d.ellipse((p[0]-a/2, p[1]-a/2, p[0]+a/2, p[1]+a/2), fill=c)
        return s
    def arco(s, x, y, r, a0, a1, c, a=10, ry=None): ry = ry or r; s.d.arc((x-r, y-ry, x+r, y+ry), a0, a1, fill=c, width=a); return s
    def txt(s, x, y, t, px, c, est="negra"): f = letra(est, px)[0]; s.d.text((x, y), t, font=f, fill=c, anchor="mm"); return s
    def fin(s, luz=True):
        a = np.asarray(s.im).copy(); a = np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]])
        if luz: h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); a[..., :3] = np.clip(a[..., :3]*(1.1-.26*(xx/w*.5+yy/h*.5))[..., None], 0, 255)
        return a
def mano(d, c, l=None, a=0, ang=-90, x=500, y=560, e=1., dedos=(1, 1, 1, 1, 1)):
    """Mano plana: palma redonda y dedos cápsula; dedos=(pulgar, índice, medio, anular, meñique) extendidos 1 o doblados .4."""
    u = math.radians(ang); R2 = lambda p: (x+e*(p[0]*math.cos(u)-p[1]*math.sin(u)), y+e*(p[0]*math.sin(u)+p[1]*math.cos(u))); F = [((-20, -150), (150, -250), 62), ((130, -95), (400, -120), 54), ((145, -20), (430, -25), 56), ((135, 55), (395, 65), 53), ((105, 125), (320, 150), 46)]
    for ps in ((1, l, a), (0, c, 0)) if l else ((0, c, 0),):
        q, co, ex = ps; w = lambda v: int(e*(2*v+2*ex)); d.lin([R2((-520, 10)), R2((-60, 0))], co, w(105)); pp = [R2((-120, -120)), R2((90, -125)), R2((150, 0)), R2((100, 150)), R2((-120, 125))]; d.lin(pp+[pp[0]], co, w(38)); d.poli(pp, co)
        for (A, B, g), z in zip(F, dedos): d.lin([R2(A), R2((A[0]+(B[0]-A[0])*z, A[1]+(B[1]-A[1])*z))], co, w(g))
    return d
def _obj(n, c=None, c2=None):
    d = Dib(); K = "#17171a"
    if n.startswith("foco"):
        v = int(n[4:] or 1); vid = c or ("#f2d58a", "#e9e4d2", "#d98b2b", "#cfe0e6", "#f4c542")[v % 5]; 
        if v % 4 == 1: d.circ(500, 380, 300, vid, "#6b5a34", 14); d.poli([(330, 610), (670, 610), (620, 740), (380, 740)], vid)
        elif v % 4 == 2: d.poli([(500, 40), (700, 260), (710, 480), (600, 740), (400, 740), (290, 480), (300, 260)], vid, "#6b5a34", 14)
        elif v % 4 == 3: d.rec(350, 60, 650, 750, vid, 150, "#6b5a34", 14)
        else: d.circ(500, 420, 330, vid, "#6b5a34", 14, 330); d.circ(500, 420, 250, None, "#8a7443", 6); d.circ(500, 420, 150, None, "#8a7443", 6, 330)
        for a in range(5): d.lin([(430+a*35, 650-(a % 2)*250), (430+(a+1)*35 if a < 4 else 570, 650-((a+1) % 2)*250)], "#b8501f", 12)
        d.lin([(430, 640), (450, 760)], "#4a4030", 10); d.lin([(570, 640), (550, 760)], "#4a4030", 10); d.rec(385, 735, 615, 900, "#b08a3c", 24, K, 8)
        for a in range(4): d.lin([(380, 770+a*36), (620, 755+a*36)], "#6e5421", 12)
        d.circ(500, 915, 60, "#3a3126", None, 0, 34); d.arco(420, 300, 150, 150, 230, "#fffdf2", 26)
    elif n == "tele":
        d.rec(40, 180, 960, 900, "#5b3d28", 50, "#24170f", 16); d.rec(85, 225, 735, 855, "#1c1713", 90); d.rec(765, 225, 920, 855, "#2e2119", 24)
        d.circ(842, 330, 58, "#c8b89a", K, 10); d.lin([(842, 330), (870, 290)], K, 10); d.circ(842, 480, 48, "#c8b89a", K, 10)
        for a in range(8): d.lin([(790, 580+a*30), (895, 580+a*30)], "#0f0b08", 10)
        d.lin([(470, 180), (300, 20)], "#8f8f92", 12); d.lin([(520, 180), (700, 30)], "#8f8f92", 12); d.lin([(180, 900), (150, 980)], "#24170f", 36); d.lin([(820, 900), (850, 980)], "#24170f", 36)
    elif n in ("celular", "celularblanco"):
        d.rec(270, 20, 730, 980, "#d9dadd" if n != "celular" else "#141417", 80, "#8d8f96" if n != "celular" else "#3a3a40", 12); d.rec(300, 60, 700, 940, c or ("#f3f3f5" if n != "celular" else "#6fd0ea"), 54); d.rec(430, 75, 570, 105, "#1b1b1e", 15)
        if n == "celular" or c2: d.rec(330, 180, 670, 560, "#ffffff", 20); d.rec(330, 590, 560, 620, "#ffffff", 12); d.rec(330, 645, 640, 675, "#ffffff", 12); d.circ(500, 370, 90, c2 or "#e2453a")
    elif n == "globo":
        d.circ(500, 500, 440, "#1f5fa8", "#0d2748", 10); r = random.Random(4)
        for x, y, z in ((330, 300, 150), (400, 560, 110), (650, 380, 140), (690, 620, 90), (520, 200, 90)): d.poli([(x+z*r.uniform(.6, 1.15)*math.cos(q*.5), y+z*r.uniform(.6, 1.15)*math.sin(q*.5)) for q in range(12)], "#5d9a4a")
        for a in range(3): d.arco(500, 340+a*160, 420-abs(a-1)*60, 10, 170, "#a9cbe8", 5, 60)
        for a in (150, 300): d.circ(500, 500, a, None, "#a9cbe8", 5, 440)
    elif n == "engrane":
        P = []
        for a in range(48): q = 2*math.pi*a/48; z = 450 if a % 4 in (0, 1) else 360; P.append((500+z*math.cos(q), 500+z*math.sin(q)))
        d.poli(P, c or "#8f959c", K, 10); d.circ(500, 500, 150, "#2b2e33", K, 10)
    elif n == "candado":
        co = c or "#e4575a"; ab = c2 == "abierto"; d.arco(500+(150 if ab else 0), 380, 190, 180, 360, co, 80, 260); d.lin([(350 if not ab else 500, 380), (350 if not ab else 500, 520)], co, 80); ab or d.lin([(650, 380), (650, 520)], co, 80); d.rec(230, 480, 770, 930, co, 70); d.circ(500, 660, 56, "#ffffff"); d.lin([(500, 670), (500, 790)], "#ffffff", 44)
    elif n == "campana": co = c or "#ffffff"; d.poli([(500, 90), (690, 230), (740, 640), (850, 760), (150, 760), (260, 640), (310, 230)], co); d.circ(500, 130, 60, co); d.circ(500, 820, 85, co)
    elif n == "papa":
        d.poli([(500+(400+30*math.sin(a*3))*math.cos(a), 520+(290+25*math.cos(a*2))*math.sin(a)) for a in np.linspace(0, 6.28, 60)], c or "#c99a56", "#7a5526", 14)
        for x, y in ((330, 430), (520, 350), (660, 520), (430, 640), (600, 680), (740, 430)): d.circ(x, y, 26, "#8d6430", None, 0, 12)
    elif n == "flor":
        d.lin([(500, 560), (480, 960)], "#3f7d43", 26)
        for a in range(6): q = a*math.pi/3; d.circ(500+190*math.cos(q), 400+190*math.sin(q), 135, c or "#a884e0", "#5b3f92", 10)
        d.circ(500, 400, 105, "#f3c844", "#9a7411", 10); d.circ(360, 780, 95, "#3f7d43", None, 0, 45)
    elif n == "plato": d.circ(500, 520, 430, "#f3f1ec", "#9c988d", 14, 400); d.circ(500, 520, 290, "#ffffff", "#c9c5ba", 10, 270); d.poli([(500+190*math.cos(a), 520+130*math.sin(a)) for a in np.linspace(0, 6.28, 40)], "#d9a75c", "#8c6129", 12); d.circ(560, 470, 40, "#6fae52")
    elif n == "carpeta": co = c or "#2fb1ea"; d.poli([(80, 250), (380, 250), (440, 330), (920, 330), (920, 880), (80, 880)], c2 or "#1c7fc4"); d.rec(180, 180, 800, 700, "#fbfbfb", 14, "#c9c9c9", 6); d.rec(240, 120, 860, 660, "#f4f4f4", 14, "#c9c9c9", 6); [d.lin([(300, 200+a*50), (780-(a % 3)*90, 200+a*50)], "#b9b9bd", 12) for a in range(5)]; d.poli([(40, 420), (960, 420), (900, 900), (100, 900)], co)
    elif n == "computadora":
        d.rec(130, 90, 870, 760, "#d8d2c2", 50, "#a49d8c", 12); d.rec(200, 160, 800, 620, "#f7f7f4", 24, "#55524a", 14); d.rec(240, 760, 760, 830, "#bdb6a5", 10); d.rec(90, 830, 910, 940, "#d8d2c2", 24, "#a49d8c", 10); d.lin([(640, 700), (800, 700)], "#8b8474", 14); d.circ(190, 700, 16, "#4fae5a")
    elif n == "estallido": r = random.Random(7); d.poli([(500+(470 if a % 2 else 260)*r.uniform(.85, 1.08)*math.cos(a*math.pi/14), 500+(470 if a % 2 else 260)*r.uniform(.85, 1.08)*math.sin(a*math.pi/14)) for a in range(28)], c or "#ef5b62")
    elif n == "edificio":
        d.poli([(90, 330), (520, 210), (520, 930), (90, 880)], "#dcd3c2"); d.poli([(520, 210), (900, 350), (900, 870), (520, 930)], "#b5a992"); d.poli([(60, 330), (520, 170), (940, 350), (520, 235)], "#8d8170")
        for a in range(5):
            for b in range(5): x = 125+b*78; y = 385+a*100-b*20; d.poli([(x, y), (x+44, y-12), (x+44, y+52), (x, y+62)], "#4b5563")
            for b in range(4): x = 560+b*85; y = 300+a*115+b*28; d.poli([(x, y), (x+48, y+15), (x+48, y+78), (x, y+66)], "#39424e")
    elif n == "caseta": d.poli([(160, 400), (500, 200), (840, 400)], "#a8443c"); d.rec(220, 400, 780, 900, "#e7dfcf", 6, "#8c8372", 8); d.rec(420, 580, 580, 900, "#5a4632"); d.rec(270, 500, 380, 640, "#4b6273"); d.rec(620, 500, 730, 640, "#4b6273")
    elif n == "arbol": d.lin([(500, 560), (500, 950)], "#6b4b2e", 60); [d.circ(x, y, z, k) for x, y, z, k in ((500, 330, 240, "#4f8a4c"), (340, 450, 170, "#447a43"), (660, 450, 180, "#5b9a56"), (500, 520, 170, "#4f8a4c"))]
    elif n == "semaforo": d.lin([(500, 330), (500, 980)], "#4d5157", 34); d.rec(390, 40, 610, 560, "#24272b", 50); [d.circ(500, 140+a*160, 62, k) for a, k in enumerate(("#e5443f", "#5b4c1c", "#1e4a2b"))]
    elif n == "carreta":
        d.rec(150, 380, 760, 610, c or "#c7923e", 20, "#6d4b1b", 12); [d.circ(x, 700, 130, None, "#5b3d1c", 28) for x in (290, 640)]; [d.lin([(x-120*math.cos(a), 700-120*math.sin(a)), (x+120*math.cos(a), 700+120*math.sin(a))], "#5b3d1c", 12) for x in (290, 640) for a in (0, .8, 1.6, 2.4)]; d.lin([(760, 500), (960, 560)], "#5b3d1c", 24); [d.circ(230+a*75, 370, 60, "#c99a56", "#7a5526", 8, 45) for a in range(7)]
    elif n == "corona": d.poli([(120, 780), (90, 300), (320, 520), (500, 180), (680, 520), (910, 300), (880, 780)], c or "#f2c23a", "#8d6a10", 14); [d.circ(x, y, 44, "#e2453a") for x, y in ((90, 290), (500, 170), (910, 290))]; d.rec(120, 780, 880, 880, c or "#f2c23a", 16, "#8d6a10", 14)
    elif n == "reja": [d.lin([(120+a*190, 140), (120+a*190, 900)], c or "#e9e9ec", 60) for a in range(5)]; [d.lin([(60, y), (940, y)], c or "#e9e9ec", 50) for y in (250, 800)]
    elif n == "copo":
        for a in range(6):
            q = a*math.pi/3; P = lambda z, o=0: (500+z*math.cos(q+o), 500+z*math.sin(q+o)); d.lin([P(0), P(440)], c or "#74b0b1", 40)
            for z in (190, 310): d.lin([P(z), P(z+110, .32)], c or "#74b0b1", 32); d.lin([P(z), P(z+110, -.32)], c or "#74b0b1", 32)
    elif n == "vaso": d.poli([(250, 140), (750, 140), (680, 900), (320, 900)], "#cfe6ea", "#3c7f86", 20); d.poli([(275, 330), (725, 330), (675, 880), (325, 880)], "#8fc7cc"); [d.poli([(x, y), (x+150, y-30), (x+170, y+120), (x+20, y+150)], "#eefafb", "#3c7f86", 12) for x, y in ((320, 380), (500, 470), (360, 610))]
    elif n == "sierra": d.poli([(60, 420), (760, 330), (760, 560)]+[(760-a*35, 575+(38 if a % 2 else 0)-a*4) for a in range(20)], "#c3cad0", "#4b5258", 12); d.rec(740, 290, 950, 640, "#8a5a2f", 60, "#4a2e15", 14); d.rec(800, 390, 890, 540, "#00000000" if False else "#e9dfd0", 30)
    elif n == "barco": d.poli([(90, 640), (910, 640), (780, 860), (220, 860)], c or "#17171a"); d.lin([(500, 640), (500, 90)], c or "#17171a", 22); d.poli([(520, 130), (820, 560), (520, 560)], "#74b0b1"); d.poli([(480, 180), (230, 560), (480, 560)], "#a9d2d3"); [d.arco(140+a*180, 900, 90, 180, 360, "#74b0b1", 16, 40) for a in range(5)]
    elif n == "casete": d.rec(60, 200, 940, 800, c or "#e8e4da", 40, K, 14); d.rec(120, 260, 880, 560, "#e2453a", 20); d.rec(270, 340, 730, 500, "#26262a", 70); [d.circ(x, 420, 58, "#f4f4f4", K, 10) for x in (360, 640)]; d.poli([(260, 800), (310, 640), (690, 640), (740, 800)], "#bdb8aa", K, 10)
    elif n == "cd": d.circ(500, 500, 450, "#dfe3ea", "#8a909c", 10); [d.arco(500, 500, 430-a*40, 200+a*8, 260+a*8, k, 40) for a, k in enumerate(("#f3c6d8", "#c8e6f5", "#d9f2cf", "#f7eec0"))]; d.circ(500, 500, 130, "#b9bfca", "#8a909c", 8); d.circ(500, 500, 55, "#30333a")
    elif n == "descarga": co = c or "#ffffff"; d.lin([(500, 120), (500, 620)], co, 110); d.poli([(240, 470), (760, 470), (500, 760)], co); d.lin([(170, 700), (170, 880), (830, 880), (830, 700)], co, 90)
    elif n == "vinilo": d.circ(500, 500, 470, "#111113", "#2a2a2e", 8); [d.circ(500, 500, z, None, "#26262b", 4) for z in range(200, 460, 22)]; d.arco(500, 500, 400, 200, 235, "#3d3d45", 90); d.arco(500, 500, 400, 20, 55, "#3d3d45", 90); d.circ(500, 500, 165, c or "#e2453a", "#7d1b14", 8); d.circ(500, 500, 24, "#f4f1e9"); d.txt(500, 420, "LADO A", 40, "#ffffff")
    elif n == "brazo": d.circ(780, 180, 120, "#c9ccd2", "#6c7078", 14); d.lin([(780, 180), (700, 620), (520, 800)], "#dfe2e8", 40); d.poli([(560, 740), (450, 880), (400, 840), (500, 700)], "#2a2a2e")
    elif n == "corazon": d.poli([(500+27*16*math.sin(a)**3, 460-27*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0, 6.28, 80)], c or "#e0262b")
    elif n == "nota": co = c or K; d.circ(300, 780, 130, co, None, 0, 100); d.circ(720, 700, 130, co, None, 0, 100); d.lin([(410, 780), (410, 230)], co, 44); d.lin([(830, 700), (830, 150)], co, 44); d.lin([(410, 230), (830, 150)], co, 110)
    elif n == "bocina": co = c or "#a02c8a"; d.rec(180, 20, 820, 980, co, 20, "#120a14", 16); [d.circ(500, y, z, "#120a14", c2 or "#e58ad4", 14) or d.circ(500, y, z*.45, c2 or "#e58ad4") for y, z in ((250, 150), (670, 240))]
    elif n == "moneda": d.circ(500, 500, 430, "#d9a62c", "#7a5a10", 18); d.circ(500, 500, 340, None, "#7a5a10", 10); d.txt(500, 500, "$", 480, "#7a5a10")
    elif n == "tornillo": d.poli([(260, 180), (740, 180), (820, 300), (740, 420), (260, 420), (180, 300)], "#9aa1aa", "#3b3f45", 14); d.rec(400, 420, 600, 900, "#b9bfc6", 10, "#3b3f45", 12); [d.lin([(395, 480+a*70), (605, 520+a*70)], "#3b3f45", 16) for a in range(6)]
    elif n == "microfono": d.rec(360, 60, 640, 560, "#26262a", 140); [d.lin([(370, 150+a*60), (630, 150+a*60)], "#4a4a52", 12) for a in range(6)]; d.arco(500, 430, 240, 0, 180, "#26262a", 30, 260); d.lin([(500, 690), (500, 930)], "#26262a", 30)
    elif n == "impresora": d.rec(280, 100, 720, 400, "#ffffff", 10, "#777777", 10); d.rec(120, 340, 880, 740, c or "#8b98a8", 50); d.rec(260, 620, 740, 930, "#fdfdfd", 8, "#777777", 10); d.circ(780, 440, 26, "#58d06a")
    elif n == "lavadora": d.rec(170, 60, 830, 940, c or "#e8eaee", 40, "#8a8f98", 14); d.circ(500, 570, 240, "#5a93b8", "#6b7078", 40); d.arco(500, 590, 160, 20, 160, "#d6edf7", 30, 60); d.circ(290, 170, 40, "#6b7078"); d.rec(560, 130, 760, 210, "#39424e", 12)
    elif n == "alerta": d.poli([(500, 90), (950, 880), (50, 880)], c or "#ff3b3b"); d.lin([(500, 370), (500, 620)], "#160406", 80); d.circ(500, 750, 46, "#160406")
    elif n == "llama": [d.poli([(500+s_*a, b) for a, b in ((0, 60), (150, 330), (240, 560), (170, 800), (0, 900))]+[(500-s_*a, b) for a, b in ((0, 900), (190, 780), (230, 520), (90, 380))], k) for s_, k in ((1, "#f08a1c"), (.62, "#ffd24a"), (.3, "#fff7d8"))]
    elif n == "manoseñala": mano(d, c or "#c9c9cb", K, 14, ang=float(c2 or 140), e=.95, dedos=(.55, 1.05, .3, .28, .25))
    elif n == "manoplana": mano(d, c or "#f0b80c", None, 0, ang=float(c2 or 0), e=1.0)
    elif n == "manotrazo":
        co = c or "#c4160f"; mano(d, "#00000000", None); u = 0
        for A, B, g in (((-20, -150), (150, -250), 62), ((130, -95), (400, -120), 54), ((145, -20), (430, -25), 56), ((135, 55), (395, 65), 53), ((105, 125), (320, 150), 46)):
            for z in (0, .45, .8, 1.): d.circ(500+A[0]+(B[0]-A[0])*z, 560+A[1]+(B[1]-A[1])*z, g*(1.1-.2*z), None, co, 6)
            d.lin([(500+A[0], 560+A[1]), (500+B[0], 560+B[1])], co, 5)
        d.circ(500, 560, 190, None, co, 6); d.circ(500, 560, 120, None, co, 5); d.lin([(0, 480), (420, 440)], co, 6); d.lin([(0, 660), (430, 700)], co, 6); d.circ(300, 570, 120, None, co, 5)
    elif n == "manocelular":
        co = c or "#c4160f"; [d.lin([(200, 420+a*120), (330, 440+a*120)], co, 95) for a in range(4)]; d.lin([(720, 1000), (820, 700), (740, 480)], co, 190); d.rec(280, 60, 740, 900, "#121214", 60); d.rec(310, 120, 710, 840, "#49b9ea", 10); d.rec(350, 200, 670, 470, "#ffffff", 16); d.rec(350, 520, 670, 740, "#ffffff", 16); d.circ(420, 270, 36, "#e2453a"); d.rec(480, 250, 640, 285, "#9bd8f0", 10); d.lin([(700, 700), (560, 640)], co, 90)
    elif n == "sombrero": d.poli([(300, 90), (700, 60), (760, 470), (240, 470)], c or K); d.circ(500, 480, 430, c or K, None, 0, 90)
    elif n == "marco3barras": [d.poli([(120+a*250, 700), (240+a*250, 700), (400+a*250, 300), (280+a*250, 300)], c or "#f5f5f5") for a in range(3)]
    elif n == "reloj":
        d.circ(500, 130, 70, None, K, 26); d.rec(460, 180, 540, 240, K); d.circ(500, 580, 370, "#dcdad4", K, 34); d.circ(500, 580, 300, None, K, 6); [d.lin([(500+z*math.cos(a*math.pi/6), 580+z*math.sin(a*math.pi/6)) for z in (240, 290)], K, 18) for a in range(12)]; d.lin([(500, 580), (500, 370)], K, 20); d.lin([(500, 580), (640, 650)], K, 26); d.circ(500, 580, 26, K); [d.circ(180+a*22, 500+b*22, 7, K) for a in range(12) for b in range(18) if (180+a*22-500)**2+(500+b*22-580)**2 < 350**2 and a < 7]
    elif n == "matraz": d.poli([(420, 80), (580, 80), (580, 380), (860, 880), (140, 880), (420, 380)], "#dfeef0", "#2f4a50", 18); d.poli([(330, 560), (670, 560), (830, 870), (170, 870)], c or "#58c7a2"); [d.circ(x, y, z, "#ffffff") for x, y, z in ((430, 700, 30), (560, 640, 22), (600, 780, 36))]
    else: d.circ(500, 500, 420, c or "#c4160f")
    return d.fin()
def objeto(n, h, c=None, c2=None):
    """Objeto dibujado por código, del alto pedido en px (se dibuja a 1000 px y se reduce)."""
    h = max(6, int(h)); im = cache(("obj", n, c, c2), lambda: _obj(n, c, c2))
    return cache(("objh", n, c, c2, h), lambda: cv2.resize(im, (h, h), interpolation=cv2.INTER_AREA if h < 1000 else cv2.INTER_LINEAR))

# ───────── capas: la mesa de trabajo ─────────
def cielo(W, H, g=0):
    def mk():
        r = np.random.default_rng(11); a = np.zeros((H, W*2), np.float32)
        for z, p in ((W//3, 1.), (W//7, .5), (W//16, .25)): a += cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//z+4, W*2//z+4)).astype(np.float32), (0, 0), .9), (W*2, H), interpolation=cv2.INTER_CUBIC)*p
        a = np.clip((a-.28)*1.25, 0, 1)[..., None]; y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; c = np.array([205, 92, 22], np.float32)*(1-y)+np.array([232, 150, 60], np.float32)*y; return np.clip(c*(1-a*.8)+np.array([250, 240, 228])*a*.8, 0, 255).astype(np.uint8)
    im = cache(("cielo", W, H), mk); o = int(g*W*.0006) % W; return im[:, o:o+W].copy()
def curva(im, a):
    """Lámina de pantalla cilíndrica: bordes superior e inferior curvos. a = fracción del ancho."""
    h, w = im.shape[:2]; d = int(abs(a)*w)+1; im = im if im.shape[2] == 4 else np.dstack([im, np.full((h, w), 255, np.uint8)])
    def mk(): x = np.linspace(-1, 1, w, dtype=np.float32); o = d*(1-x*x) if a > 0 else d*x*x; yy, xx = np.mgrid[0:h+d, 0:w].astype(np.float32); return xx, yy-o[None]
    mx, my = cache(("curva", w, h, d, a > 0), mk); return cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
def redondea(im, r):
    h, w = im.shape[:2]; r = int(min(r, h/2, w/2))
    def mk(): a = np.zeros((h*2, w*2), np.uint8); q = 2*r; cv2.rectangle(a, (q, 0), (2*w-q, 2*h), 255, -1); cv2.rectangle(a, (0, q), (2*w, 2*h-q), 255, -1); [cv2.circle(a, c, q, 255, -1) for c in ((q, q), (2*w-q, q), (q, 2*h-q), (2*w-q, 2*h-q))]; return cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    return np.dstack([im[..., :3], cache(("red", w, h, r), mk)])
def ventana90(R, im, w, tit="REPRODUCTOR"):
    """Ventana de reproductor de los 90 con el video dentro."""
    w = int(w); u = w/100; h = int(im.shape[0]+u*24)
    def mk():
        f = np.full((h, w, 3), (192, 196, 198), np.uint8); cv2.rectangle(f, (0, 0), (w-1, h-1), (60, 60, 60), max(1, int(u*.5))); cv2.line(f, (2, 2), (w-3, 2), (255, 255, 255), max(1, int(u*.6))); cv2.line(f, (2, 2), (2, h-3), (255, 255, 255), max(1, int(u*.6)))
        cv2.rectangle(f, (int(u*1.5), int(u*1.5)), (int(w-u*1.5), int(u*8)), (128, 30, 10), -1); r = TX(tit, u*4.2, "pixel"); PE.blit(f, r, u*3, u*4.8, 1, 1, "l")
        for b in range(3): x = w-u*(7+6*b); cv2.rectangle(f, (int(x-u*2.2), int(u*2.4)), (int(x+u*2.4), int(u*7)), (200, 204, 206), -1); cv2.rectangle(f, (int(x-u*2.2), int(u*2.4)), (int(x+u*2.4), int(u*7)), (40, 40, 40), 1)
        y = h-u*13; cv2.line(f, (int(u*4), int(y)), (int(w-u*4), int(y)), (90, 90, 90), max(1, int(u*.8))); cv2.rectangle(f, (int(w*.34), int(y-u*2)), (int(w*.34+u*2.6), int(y+u*2)), (230, 230, 230), -1); cv2.rectangle(f, (int(w*.34), int(y-u*2)), (int(w*.34+u*2.6), int(y+u*2)), (40, 40, 40), 1)
        for b in range(6): x = u*(5+8*b); cv2.rectangle(f, (int(x), int(h-u*9)), (int(x+u*6.5), int(h-u*2.5)), (206, 208, 210), -1); cv2.rectangle(f, (int(x), int(h-u*9)), (int(x+u*6.5), int(h-u*2.5)), (70, 70, 70), 1); cv2.fillPoly(f, [np.int32([(x+u*2.2, h-u*7.6), (x+u*4.8, h-u*5.8), (x+u*2.2, h-u*4)])], (30, 30, 30))
        return f
    f = cache(("v90", w, h, tit), mk).copy(); x = (w-im.shape[1])//2; y = int(u*9); f[y:y+im.shape[0], x:x+im.shape[1]] = im[:h-y]; return np.dstack([f, np.full((h, w), 255, np.uint8)])
def pinta_texto(R, f, l, tl, vida, e, L, X, x, y, esc, al, rz):
    """Una capa de texto: se arma por corte, palabra, letra o tecleo; con extrusión, borde, halo, diferencia o arco."""
    t = str(l.get("txt") if l.get("txt") is not None else X[l.get("i", 0)] if l.get("i", 0) < len(X) else ""); 
    if not t: return
    if l.get("may"): t = t.upper()
    U = L.U; est = l.get("est", "sans"); q = L.k() if "px"+L.suf not in l else 1; px = U*L.g(l, "px", .1)*q; mw = L.g(l, "w", .9 if L.V else .8)*L.W; R_ = t.split("\n"); lg = max(mide(r, 200, est) for r in R_)/200
    if L.V and not L.igual and "\n" not in t and len(t.split()) > 2 and lg*px > mw*1.25: ws = t.split(); b = len(ws)//2+len(ws) % 2; R_ = [" ".join(ws[:b]), " ".join(ws[b:])]; lg = max(mide(r, 200, est) for r in R_)/200      # renglón largo en vertical: dos
    px = min(px, mw/max(.01, lg)); px = max(7, int(px)); kw = {k: l[k] for k in ("ex", "borde", "halo", "hcol", "hueco", "sombra", "bandas") if k in l}; col = l.get("col", "#ffffff"); apa = l.get("apa", "palabra"); an = L.g(l, "an", "c"); lh = px*l.get("lh", .98)
    n = sum(len(r) if apa in ("letra", "teclea") else len(r.split()) for r in R_); dt = l.get("dt", min(vida*.62, n*(.055 if apa in ("letra", "teclea") else .2))); vis = n if apa in ("corte", "golpe") else (tl+.02)/max(.01, dt)*n if dt > 0 else n
    wx = max(mide(r, px, est) for r in R_)*esc; m0 = L.W*.04                                  # el texto que cabe nunca se corta en la orilla
    if not l.get("sale") and wx < L.W-2*m0 and not rz: xi_ = x-wx/2 if an == "c" else x if an == "l" else x-wx; x += max(0, m0-xi_)-max(0, xi_+wx-(L.W-m0))
    if l.get("arco"):
        r = TX(t, px, est, col, **kw); h, w = r.shape[:2]; a = l["arco"]; d = int(abs(a)*w)+1; r = curva(r, a); an2 = int(w*.5); PE.blit(f, r, x, y, al, esc); return
    y0 = y-(len(R_)-1)*lh/2*esc; c = 0
    if l.get("caja"):
        w = max(mide(r, px, est) for r in R_)*esc; b = px*.22*esc; xx = x-w/2 if an == "c" else x if an == "l" else x-w; cv2.rectangle(f, (int(xx-b), int(y0-px*.56*esc)), (int(xx-b+(w+2*b)*min(1, e)), int(y0+(len(R_)-1)*lh*esc+px*.5*esc)), hx(l["caja"]), -1)
    if rz:                                                    # texto girado: se compone aparte y se gira completo
        w = int(max(mide(r, px, est) for r in R_)+px); Z = np.zeros((int(lh*len(R_)+px), w, 4), np.uint8)
        for q_, r in enumerate(R_):
            s_ = TX(r, px, est, col, **kw); yy = int(px*.5+lh*q_+lh/2-s_.shape[0]/2); xx = (w-s_.shape[1])//2; y1, y2 = max(0, yy), min(Z.shape[0], yy+s_.shape[0]); x1, x2 = max(0, xx), min(w, xx+s_.shape[1]); d = Z[y1:y2, x1:x2]; o = s_[y1-yy:y2-yy, x1-xx:x2-xx]; m = o[..., 3:4] > d[..., 3:4]; Z[y1:y2, x1:x2] = np.where(m, o, d)
        PE.blit(f, rota(Z, rz), x, y, al, esc); return
    for q_, r in enumerate(R_):
        if l.get("just"): z = mw/max(1, mide(r, px, est)); 
        w = mide(r, px, est); xi = x-w/2*esc if an == "c" else x if an == "l" else x-w*esc; yy = y0+q_*lh*esc
        P = list(r) if apa in ("letra", "teclea") else r.split(); ox = 0; esp = mide("a b", px, est)-mide("ab", px, est); fo, tr, sx = letra(est, px)
        if l.get("sep"): esp += px*l["sep"]; w += px*l["sep"]*(len(P)-1); xi = x-w/2*esc if an == "c" else xi
        if apa in ("corte", "golpe") and not l.get("dif"): PE.blit(f, TX(r, px, est, col, **kw), x if an == "c" else xi+w/2*esc, yy, al, esc); continue
        for b, z in enumerate(P):
            v = vis-c; c += 1; ww = mide(z, px, est)
            if v > 0 and z.strip():
                fr = cl(v*(1.6 if apa == "letra" else 2.6)) if apa != "teclea" else 1; s_ = TX(z, px, est, col, **kw); cx = xi+(ox+ww/2)*esc; cy = yy+(1-fr)*px*.16*(1 if apa == "palabra" else 2)*esc
                if l.get("dif"): dif(f, s_ if esc == 1 else cv2.resize(s_, None, fx=esc, fy=esc), cx, cy)
                else: PE.blit(f, s_, cx, cy, al*(.35+.65*fr if apa == "palabra" else fr), esc)
            ox += ww+(tr*px*sx if apa in ("letra", "teclea") else esp)
            if apa == "teclea" and l.get("cur", True) and 0 < v <= 1 and int(tl*8) % 2 == 0: cv2.rectangle(f, (int(xi+ox*esc+px*.06), int(yy-px*.36)), (int(xi+ox*esc+px*.1), int(yy+px*.3)), hx(col), -1)
def pinta(R, f, s, i, C, L=None):
    """Dibuja la lista de capas sobre el cuadro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = L or Lz(R, p); L.ajusta(C); T_ = g/R.fps; D = n/R.fps; j = s.get("j", 0)
    for b, l in enumerate(C or []):
        de, a = l.get("de", 0), l.get("a", 99)
        if a < 0: a = D+a
        if T_ < de-1e-3 or T_ >= a or ("js" in l and j not in l["js"]) or l.get("solo", L.suf) != L.suf: continue
        tl, vida = T_-de, min(a, D)-de; gl = tl*R.fps; u = tl/max(.05, vida); en = l.get("en", 7); e = expo((gl+1)/en); ent = l.get("ent", "corte"); t = l.get("t", "texto"); x, y = L.xy(l); al = l.get("al", 1.); esc = 1.; rz = 0.
        if "s" in l: esc = l["s"][0]+(l["s"][1]-l["s"][0])*(out(u) if l.get("cur_s") == "out" else u)
        if "rz" in l: z = l["rz"] if isinstance(l["rz"], list) else [l["rz"], l["rz"]]; rz = z[0]+(z[1]-z[0])*u
        if "dx" in l: x += l["dx"]*W*(u-.5)
        if "dy" in l: y += l["dy"]*H*(u-.5)
        z = 1-e
        if ent == "abajo": y += z*H*.5
        elif ent == "arriba": y -= z*H*.5
        elif ent == "izq": x -= z*W*.6
        elif ent == "der": x += z*W*.6
        elif ent == "sube": y += z*H*.06; al *= e
        elif ent == "golpe": esc *= 1+.3*z
        elif ent == "crece": esc *= max(.02, e)
        elif ent == "gira": rz += z*70*(1 if b % 2 else -1); esc *= .3+.7*e; x += (x-W/2)*z*1.3; y += (y-H/2)*z*1.3
        elif ent == "caida": y -= z*H*.25; rz += z*14*(1 if b % 2 else -1); esc *= 1+.25*z; al *= min(1, e*1.5)
        elif ent == "fundido": al *= e
        if l.get("sal") and T_ > a-l.get("ens", 6)/R.fps:
            z = (T_-(a-l.get("ens", 6)/R.fps))*R.fps/l.get("ens", 6); 
            if l["sal"] == "expulsa": x += (x-W/2)*z*z*2.2; y += (y-H/2)*z*z*2.2; esc *= 1+z*.5
            elif l["sal"] == "sube": y -= z*z*H
            elif l["sal"] == "baja": y += z*z*H
            elif l["sal"] == "atraviesa": esc *= 1+z**3*l.get("zoom", 9)
            else: al *= 1-z
        if l.get("tiembla"): r = rnd("t", b, int(g/l["tiembla"])); x += r.uniform(-1, 1)*U*.004; y += r.uniform(-1, 1)*U*.004; rz += r.uniform(-1, 1)*.8
        kf = L.k(True)
        if t == "texto": pinta_texto(R, f, l, tl, vida, e, L, X, x, y, esc, al, rz)
        elif t == "foto":
            w = L.g(l, "w", .5)*(W if L.igual or L.propio(l, "w") else L.NW*kf); w = min(w, W*L.g(l, "wm", 3 if L.igual else .92)); h = min(w*L.g(l, "ar", .56), H*1.05); m = elige(M, (l.get("m", 0)+(j if l.get("cambia") else 0)+(int(gl/l["cada"]) if l.get("cada") else 0)))
            if l.get("mapa") and p.get("mapa"): m = elige(M, p["mapa"][min(j, len(p["mapa"])-1)][0])
            z = l.get("z", [1.02, 1.08]); im = foto(R, m, tl if not l.get("fija") else 0, w, h, z[0]+(z[1]-z[0])*u) if "grupo" not in l else encaja(imagen_grupo(R, s, i, l["grupo"], *((720, 1280) if h > w else (1280, 720)))[0], int(w), int(h), z[0]+(z[1]-z[0])*u); im = trata(im, l.get("trat")); im = desenfoca(im, U*l["blur"]) if l.get("blur") else im 
            if l.get("textura"): im = textura(im, l["textura"])
            if l.get("marco") == "v90": c = ventana90(R, im, w*1.06, l.get("tit", "REPRODUCTOR"))
            elif l.get("marco") == "tele":
                c = objeto("tele", w*1.5).copy(); k0 = c.shape[0]/1000; sc = cv2.resize(im, (int(650*k0), int(630*k0))); sc = redondea(sc, 90*k0); sc[..., :3] = cv2.convertScaleAbs(sc[..., :3], alpha=1.05, beta=6); y0, x0 = int(225*k0), int(85*k0); A = sc[..., 3:4]/255.; z_ = c[y0:y0+sc.shape[0], x0:x0+sc.shape[1]]; z_[..., :3] = (z_[..., :3]*(1-A)+sc[..., :3]*A).astype(np.uint8)
            elif l.get("curva"): bo = int(U*l.get("borde", 0)); im = cv2.copyMakeBorder(im, bo, bo, bo, bo, cv2.BORDER_CONSTANT, value=hx(l.get("bcol", "#74b0b1"))) if bo else im; c = curva(im, l["curva"])
            elif l.get("radio"): c = redondea(im, l["radio"]*U)
            elif l.get("plana"): c = im
            else: c = tarjeta(im, int(U*l.get("borde", 0)*(1 if L.igual else kf)), hx(l.get("bcol", "#f5f5f5")), rz=rz, sombra=l.get("sombra", True)); rz = 0
            if l.get("halo"): PE.blit(f, np.dstack([np.full(c.shape[:2]+(3,), hx(l["halo"]), np.uint8), cv2.blur(np.full(c.shape[:2], 170, np.uint8) if c.shape[2] == 3 else c[..., 3], (int(U*.05),)*2)]), x, y, .5*al, esc*1.05)
            if ent == "borroso" and e < .97: c = c.copy(); c[..., :3] = desenfoca(c[..., :3].copy(), (1-e)*U*.05)
            if ent == "vertical" and gl < 1.5: c = np.ascontiguousarray(PE.dir_blur(c[..., :3].copy(), h*.35, 90))
            if c.shape[2] == 3: c = np.dstack([c, np.full(c.shape[:2], 255, np.uint8)])
            PE.blit(f, rota(c, rz), x, y, al, esc)
        elif t == "persona":
            G_ = libres(R, M) if l.get("libre", True) else gente(M); m = G_[l.get("m", 0) % len(G_)]; f = pon_persona(R, f, m, tl, x, y, U*L.g(l, "hw", .3)*esc*(1 if L.igual or L.propio(l, "hw") else kf if not L.V else 1), al, sombra=l.get("sombra", False), piso=l.get("piso", False), funde=l.get("funde", False), trat=l.get("trat"), sil=l.get("sil"), borde=l.get("borde", 0)*U, bcol=l.get("bcol", "#ffffff"), bn=l.get("bn", False), fijo=l.get("fija", False))
        elif t == "objeto":
            c = l.get("obj", "foco1"); c = c[int(gl/l["cada"]) % len(c)] if isinstance(c, list) and l.get("cada") else c[j % len(c)] if isinstance(c, list) else c; c = objeto(c, U*L.g(l, "h", .5)*(kf if not L.propio(l, "h") else 1), l.get("col"), l.get("col2"))
            if l.get("bn"): c = np.dstack([trata(c[..., :3], "bn"), c[..., 3]])
            if l.get("contorno"): a_ = c[..., 3]; b_ = max(1, int(U*l["contorno"])); a2 = cv2.dilate(cv2.copyMakeBorder(a_, b_, b_, b_, b_, cv2.BORDER_CONSTANT, value=0), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*b_+1,)*2)); c = cv2.copyMakeBorder(c, b_, b_, b_, b_, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); A = c[..., 3:4]/255.; c = np.dstack([(c[..., :3]*A+255*(1-A)).astype(np.uint8), a2])
            if l.get("espejo"): c = c[:, ::-1]
            if l.get("sombra", True) and esc > .3: PE.blit(f, np.dstack([np.zeros_like(c[..., :3]), cv2.blur(rota(c, rz)[..., 3], (max(3, c.shape[0]//14),)*2)]) if abs(rz) < .15 else np.dstack([np.zeros_like(rota(c, rz)[..., :3]), cv2.blur(rota(c, rz)[..., 3], (max(3, c.shape[0]//14),)*2)]), x+U*.008, y+U*.014, .33*al, esc)
            PE.blit(f, rota(c, rz), x, y, al, esc)
        elif t in ("circulo", "rect", "linea", "ovalo", "esquinas", "marco"): figura(f, l, t, x, y, L, U, W, H, e*esc if t in ("circulo", "rect") else e, al, rz, gl, u)
        elif t == "cintillo": cintillo(f, l, X, W, H, U, V, g, e)
        elif t == "red": red(f, l, W, H, U, V, g, R, e)
        elif t == "extra": f = EXTRAS[l["n"]](R, f, {**l, "_M": M} if l["n"] == "panelpc" else l, gl, u, L, X, e)
    return f
def encaja(im, w, h, z=1.):
    a, b = im.shape[:2]; k = max(w/b, h/a)*z; return cv2.warpAffine(im, np.float32([[k, 0, w/2-b*k/2], [0, k, h/2-a*k/2]]), (w, h), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
def figura(f, l, t, x, y, L, U, W, H, e, al, rz, gl, u):
    kf = 1 if L.igual else L.k(True); c = hx(l.get("col", "#ffffff")); th = max(1, int(U*l.get("gr", .006)))
    if t == "circulo": cv2.circle(f, (int(x), int(y)), int(U*L.g(l, "r", .3)*kf*e), c, -1 if not l.get("hueco") else th, cv2.LINE_AA)
    elif t == "rect":
        w, h = U*L.g(l, "w", .5)*kf*e, U*L.g(l, "h", .5)*kf*e; 
        if l.get("lleno"): w, h = L.g(l, "w", 1)*W, L.g(l, "h", .3)*H*(e if l.get("crece") else 1)
        P = cv2.boxPoints(((float(x), float(y)), (float(w), float(h)), float(-rz))).astype(np.int32); o = f if al >= 1 else f.copy(); cv2.fillPoly(o, [P], c, cv2.LINE_AA) if not l.get("hueco") else cv2.polylines(o, [P], True, c, th, cv2.LINE_AA)
        if al < 1: cv2.addWeighted(o, al, f, 1-al, 0, f)
    elif t == "ovalo":
        P = np.array([[x+U*L.g(l, "w", .3)*kf*math.cos(a)*(1+.03*math.sin(3*a)), y+U*L.g(l, "h", .15)*kf*math.sin(a+.12)] for a in np.linspace(-2.4, -2.4+6.6*min(1, (gl+1)/9), 60)], np.int32); cv2.polylines(f, [P], False, c, th, cv2.LINE_AA)
    elif t == "linea":
        P = np.float32([L.xy(l, a, b) for a, b in L.g(l, "pts")]); 
        if len(P) == 3: P = np.float32([(1-v)**2*P[0]+2*v*(1-v)*P[1]+v*v*P[2] for v in np.linspace(0, 1, 40)])
        z = max(2, int(len(P)*min(1, (gl+1)/l.get("en", 9)))); cv2.polylines(f, [P[:z].astype(np.int32)], False, c, th, cv2.LINE_AA)
    elif t in ("esquinas", "marco"):
        w, h = U*L.g(l, "w", .4)*kf/2*(1.35-.35*e), U*L.g(l, "h", .4)*kf/2*(1.35-.35*e); a = math.radians(rz)
        r = lambda p: (int(x+p[0]*math.cos(a)-p[1]*math.sin(a)), int(y+p[0]*math.sin(a)+p[1]*math.cos(a)))
        if t == "marco": cv2.polylines(f, [np.int32([r(p) for p in ((-w, -h), (w, -h), (w, h), (-w, h))])], True, c, th, cv2.LINE_AA)
        else:
            for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): cv2.line(f, r((sx*w, sy*h)), r((sx*w*.72, sy*h)), c, th, cv2.LINE_AA); cv2.line(f, r((sx*w, sy*h)), r((sx*w, sy*h*.72)), c, th, cv2.LINE_AA)
def cintillo(f, l, X, W, H, U, V, g, e):
    """Cintillo inferior de noticiero con texto propio y banda que corre."""
    y = int(H*(l.get("yv", .7) if V else l.get("y", .8))); h = int(U*.085); x1 = int(W*min(1, e*1.05)); cv2.rectangle(f, (0, y), (x1, y+h), hx(l.get("col", "#1c3fae")), -1); cv2.rectangle(f, (0, y), (x1, y+max(2, h//14)), (240, 240, 240), -1); cv2.rectangle(f, (0, y+h), (x1, y+int(h*1.62)), hx(l.get("col2", "#0d1c56")), -1)
    cv2.rectangle(f, (0, y+max(2, h//14)), (int(U*.2), y+h), hx(l.get("ac", "#d8161c")), -1); PE.blit(f, TX(l.get("sello", "AHORA"), h*.5, "negra"), U*.1, y+h*.52)
    r = TX(l.get("txt", "NOTICIA EN VIVO"), h*.62, "negra"); mw = W-U*.26; PE.blit(f, r, U*.23, y+h*.53, e, min(1, mw/r.shape[1]), "l"); r = TX((l.get("corre", "Archivo · Historia de la ciencia · ")+"   ")*8, h*.36, "sans"); PE.blit(f, r, -(g*U*.004) % (r.shape[1]/8)-r.shape[1]/8, y+h*1.32, .95, 1, "l")
def red(f, l, W, H, U, V, g, R, e):
    """Red de líneas, vértices y microetiquetas que tiembla y se engancha a la escena."""
    r = random.Random(l.get("sem", 3)); N = l.get("n", 14); c = hx(l.get("col", "#dfeef5")); P = [(W*r.uniform(.1, .92)+math.sin(g*.05+a)*U*.01, H*r.uniform(.14, .86)+math.cos(g*.045+a*2)*U*.01) for a in range(N)]; vis = int(N*min(1, (g+2)/12))
    o = f.copy()
    for a in range(vis):
        for b in sorted(range(N), key=lambda b: (P[a][0]-P[b][0])**2+(P[a][1]-P[b][1])**2)[1:3]: cv2.line(o, tuple(map(int, P[a])), tuple(map(int, P[b])), c, max(1, U//700), cv2.LINE_AA)
        x, y = map(int, P[a]); cv2.rectangle(o, (x-U//160, y-U//160), (x+U//160, y+U//160), c, 1, cv2.LINE_AA); PE.blit(o, TX(f"{l.get('et', 'NODO')} {a*37 % 97:02d} · {r.random():.3f}", U*.016, "maquina", l.get("col", "#dfeef5")), x+U*.014, y-U*.012, .9, 1, "l")
    cv2.addWeighted(o, .8*e, f, 1-.8*e, 0, f)
def fondo_capas(R, s, i, p, L):
    """Fondo de la escena: toma según el mapa (con cámara medida), papel, cielo, color pleno o la misma toma muy borrosa."""
    W, H, U, V, g, n, q, M, X, _ = base(R, s, i); j = s.get("j", 0); mp = p.get("mapa") or []; e = mp[min(j, len(mp)-1)] if mp else [j if not p.get("una") else 0, "", None]; F = (p.get("fondos") or {}).get(str(j)) or p.get("fondo") or "toma"; tr = e[1]
    if F == "toma" or F == "borroso":
        m = elige(M, e[0]); t = (g-(e[2] if len(e) > 2 and e[2] is not None else g-i))/R.fps; c = p.get("cam")
        if c:
            ez = {"out": out, "expo": expo, "io": io}.get(c.get("ease"), lambda v: v)(q); z, dx, dy, rz = [(lambda v: v if not isinstance(v, list) else v[0]+(v[1]-v[0])*ez)(c.get(a, d)) for a, d in (("s", 1.04), ("x", 0), ("y", 0), ("rz", 0))]
        else: z, dx, dy, rz = camara(s, i)
        if p.get("zonas") and j < len(p["zonas"]): m = {**m, "foco": [p["zonas"][j][1], p["zonas"][j][2]]}; z *= p["zonas"][j][0]      # detalles de la MISMA toma por corte
        ldo = p.get("lado"); ox = {"izq": .17, "der": -.17}.get(ldo, 0)*(0 if V else 1)
        if p.get("cabeza"): f = toma_cabeza(R, m, t, W, H, *( (p["cabeza"][3:] if L.suf == "v" and len(p["cabeza"]) > 3 else p["cabeza"][:3]) ), z)
        else: f = toma(R, m, t, W, H, z*(1.06 if ox else 1), ox+dx, dy, rz)
        lk = (p.get("looks") or [])[j:j+1]; f = PE.grade(f, lk[0]) if lk and lk[0] else f
        if F == "borroso": f = cv2.convertScaleAbs(desenfoca(trata(f, "bn") if p.get("bn", True) else f, U*p.get("desenfoque", .035)), alpha=.7)
        if p.get("luces"): f = cv2.convertScaleAbs(f, alpha=p["luces"][j % len(p["luces"])])
        if p.get("luz"): f = cv2.convertScaleAbs(f, alpha=p["luz"] if not isinstance(p["luz"], list) else p["luz"][0]+(p["luz"][1]-p["luz"][0])*q)
        d = p.get("duos") or {}; d = d.get(str(j), p.get("duo") if isinstance(p.get("duo"), list) and p.get("tinta") else None)
        if d: f = trata(f, d)
        if p.get("trat"): f = trata(f, p["trat"])
        if p.get("trama"): f = PE.grade(trama(f), {"stops": [(b/2, c_) for b, c_ in enumerate((d or ["#17170f", "#8d8a66", "#ece4c0"])[:3])], "mix": 1})
        if ldo and p.get("sombra_lado", True): f = lado_oscuro(f, ldo, V)
        if p.get("barras") and not V: b = int(H*.085); f[:b] = 0; f[H-b:] = 0
        if p.get("ar43") and not V: b = int((W-H*1.36)/2); f[:, :b] = 0; f[:, W-b:] = 0
    elif F == "cielo": f = cielo(W, H, g)
    elif F == "blanco": f = papel(R, W, H, "#f6f5f6", .2, False)
    elif F == "hueso": f = papel(R, W, H, "#d2d0c3", .26)
    elif F == "negro": f = cache(("negro", W, H), lambda: papel(R, W, H, "#0b0b0d", .6, False)).copy()
    else: f = papel(R, W, H, F, .1, False) if str(F).startswith("#") else fondo(R, F, None, 0, W, H)
    return f, tr
def lado_oscuro(f, ldo, V):
    H, W = f.shape[:2]
    def mk():
        if V: a = np.linspace(0, 1, H, dtype=np.float32)[:, None]; a = np.broadcast_to(1-.72*np.clip((a-.42)/.3, 0, 1)*np.clip((1.05-a)/.2, .4, 1), (H, W))
        else: x = np.linspace(0, 1, W, dtype=np.float32); x = 1-x if ldo == "izq" else x; a = np.broadcast_to((1-.7*np.clip((x-.45)/.4, 0, 1))[None], (H, W))
        return cv2.merge([(a*255).astype(np.uint8)]*3)
    return cv2.multiply(f, cache(("lado", W, H, ldo), mk), scale=1/255)
def toma_cabeza(R, m, t, W, H, x, y, hw, z=1., suelto=False):
    """Toma encuadrada por la cabeza: su centro cae en (x, y) y mide hw del lado corto. Así las caras coinciden al cortar."""
    im = R.source(m["src"]).frame(m.get("in", .4)+(0 if m.get("fijo") else t)); h, w = im.shape[:2]; cx, cy, cw, _ = cabeza(R, m); k = max(hw*min(W, H)/(cw*w), max(W/w, H/h)*1.0)*z; ox, oy = x*W-cx*w*k, y*H-cy*h*k
    if not suelto and k*w >= W: ox = min(0, max(W-w*k, ox))
    if not suelto and k*h >= H: oy = min(0, max(H-h*k, oy))
    f = cv2.warpAffine(im, np.float32([[k, 0, ox], [0, k, oy]]), (W, H), flags=cv2.INTER_LINEAR if k > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101); return PE.grade(f, m["look"]) if m.get("look") else f
def acaba(f, p, tr):
    f = textura(f, p.get("tex")); return trata(f, tr)
@escena
def capas(R, s, i, k):
    """Mesa de capas: fondo + lista de textos, fotos, personas, objetos y figuras con entrada, salida y movimiento propios."""
    p = s.get("p") or {}; L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); return acaba(pinta(R, f, s, i, p.get("capas"), L), p, tr)
SHOTS = {"mmb_capas": capas}

# ───────── foto de grupo: mosaico y foco ─────────
def fin(R, f, s, i, tr=None):
    p = s.get("p") or {}; mp = p.get("mapa") or []; j = s.get("j", 0); return acaba(pinta(R, f, s, i, p.get("capas")), p, tr if tr is not None else mp[min(j, len(mp)-1)][1] if mp else "")
def zoom_en(f, W, H, x, y, z, cx=.5, cy=.5):
    ox, oy = min(0, max(W-W*z, cx*W-x*z)), min(0, max(H-H*z, cy*H-y*z)); return cv2.warpAffine(f, np.float32([[z, 0, ox], [0, z, oy]]), (W, H), flags=cv2.INTER_LINEAR), (ox, oy)
def imagen_grupo(R, s, i, k, W, H):
    """La foto base del mosaico: grupo de personas recortadas (p.grupo = semilla) o una toma."""
    M = s.get("tomas"); p = s.get("p") or {}; g = k if k is not None else p.get("grupo", 0)
    G = [m for m in gente(M) if suelta(R, m)] or gente(M); r = G[g*3 % len(G):]+G[:g*3 % len(G)]; im, D = grupo(R, r, W, H, sem=g); tono = [None, ["#120806", "#7a3b22", "#ecd2a6"]][g % 2]
    return (PE.grade(im, {"stops": [(0, tono[0]), (.5, tono[1]), (1, tono[2])], "mix": .55}) if tono else im), D
@escena
def mosaico(R, s, i, k):
    """Cuadro partido en celdas 3×3 (líneas negras finas). p.modo: enfoca (de pixelado a nítido con destello por celda), reemplaza (cada
    celda se vuelve la de otra foto, de derecha a izquierda), paneles (panel blanco translúcido que se apaga en 3 cuadros)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); md = p.get("modo", "enfoca"); c, r = p.get("rej", [3, 3]); T_ = g/R.fps
    if p.get("grupo") is None: f = toma_cabeza(R, gente(M)[0] if p.get("persona_") else elige(M, 0), T_, W, H, .5, .36, .3, 1.02+.05*q); f2 = f
    else: f, _ = imagen_grupo(R, s, i, p["grupo"], W, H); f2 = imagen_grupo(R, s, i, p["grupo"]+1, W, H)[0] if md == "reemplaza" else f
    z = 1.11-.11*(1-out(q)) if md == "enfoca" else 1.12-.1*q; z = max(1, z); zf = lambda x: x if z == 1 else cv2.warpAffine(x, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)); f = zf(f); f2 = zf(f2) if f2 is not f else f; a0 = p.get("t0", 0)*R.fps; du = p.get("du", n/R.fps*.75)*R.fps
    N = c*r; o = sorted(range(N), key=lambda b: (((b % c)-(c-1)/2)**2*.6+((b//c)-(r-1))**2*.2 if md == "enfoca" else -(b % c)*2 if md == "reemplaza" else (b//c)*-.6+(b % c)*.4)+rnd("mo", b).random()*1.3)
    P = cv2.convertScaleAbs(cv2.resize(cv2.resize(f, (max(2, W//(U//34)), max(2, H//(U//34))), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST), alpha=1.18, beta=22) if md == "enfoca" else None; R_ = np.empty_like(f)
    for w, b in enumerate(o):
        x0, x1, y0, y1 = (b % c)*W//c, (b % c+1)*W//c, (b//c)*H//r, (b//c+1)*H//r; t = g-a0-w*du/N; S = np.s_[y0:y1, x0:x1]
        if md == "enfoca": R_[S] = P[S] if t < 0 else (cv2.convertScaleAbs(P[S], alpha=1.6, beta=70) if t < 1 else cv2.addWeighted(255-f[S], .5, np.full_like(f[S], (255, 240, 190)), .6, 0) if t < 2 else f[S])
        elif md == "reemplaza": R_[S] = f[S] if t < 0 else (np.full_like(f[S], 250) if t < 1 else cv2.addWeighted(f2[S], .5, np.full_like(f[S], (255, 235, 150)), .5, 0) if t < 2 else f2[S])
        else:
            a = 1. if t < -2 else .82 if t < 0 else max(0, .82-.28*t); R_[S] = cv2.addWeighted(f[S], 1-a if t >= -2 else .02, np.full_like(f[S], (236, 240, 240) if t >= -2 else (8, 8, 8)), a if t >= -2 else 1, 0)
    if p.get("lineas", True) and T_ < p.get("lin_fin", 99):
        for b in range(1, c): cv2.line(R_, (b*W//c, 0), (b*W//c, H), (18, 18, 20), max(1, U//500))
        for b in range(1, r): cv2.line(R_, (0, b*H//r), (W, b*H//r), (18, 18, 20), max(1, U//500))
    if md == "enfoca" and q < .9: d = orilla(R_, U*.02); R_ = d
    return fin(R, R_, s, i)
def orilla(f, s):
    """Desenfoque sólo en las orillas laterales, como lente angular."""
    H, W = f.shape[:2]; B = desenfoca(f, s)
    def mk(): x = np.abs(np.linspace(-1, 1, W, dtype=np.float32)); return cv2.merge([(np.broadcast_to(np.clip((x-.62)/.38, 0, 1)[None], (H, W))*255).astype(np.uint8)]*3)
    A = cache(("orilla", W, H), mk); return cv2.add(cv2.multiply(f, 255-A, scale=1/255), cv2.multiply(B, A, scale=1/255))
@escena
def foco(R, s, i, k):
    """Foto de grupo con foco: zoom a p.quien; en 10 cuadros el resto se va a gris azulado y la persona queda en color.
    p.destellos: segundos en que su silueta se sobreexpone 2 cuadros; p.detras: capas de texto entre el grupo y esa persona."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); im, D = imagen_grupo(R, s, i, p.get("grupo", 0), W, H); Q = [D[b % len(D)] for b in p.get("quien", [1])]; j = s.get("j", 0)
    def mk():
        a = np.zeros((H, W), np.uint8)
        for d in Q: a = cv2.max(a, d["mate"])
        b = cv2.addWeighted(trata(im, "bn"), .62, np.full_like(im, (72, 62, 58)), .22, 0); c = PE.grade(cv2.convertScaleAbs(im, alpha=1.12, beta=4), {"stops": [(0, "#160a05"), (.5, "#9a6238"), (1, "#ffe7c2")], "mix": .22}); return a, b, c
    a, b, c = cache(("foco", W, H, str(p.get("quien")), p.get("grupo", 0), M[0]["src"]), mk); t0 = p.get("t0", .25)*R.fps; e = cl((g-t0)/10); f = cv2.addWeighted(im, 1-e, b, e, 0)
    for l in p.get("detras") or []: f = pinta(R, f, s, i, [l]) if l.get("fijo") else f
    x, y = np.mean([d["x"] for d in Q]), np.mean([d["y"] for d in Q]); z = (p.get("z", 1.7)*(.82 if V else 1)); z = 1+(z-1)*(io(cl((g+2)/(R.fps*.8))) if not p.get("ya") else 1)+.05*q
    F, o = zoom_en(f, W, H, x, y+D[0]["hw"]*.4, z, p.get("cx", .5), p.get("cy", .42)); A, _ = zoom_en(a, W, H, x, y+D[0]["hw"]*.4, z, p.get("cx", .5), p.get("cy", .42)); C, _ = zoom_en(c, W, H, x, y+D[0]["hw"]*.4, z, p.get("cx", .5), p.get("cy", .42))
    if p.get("blur", True): F = desenfoca(F, U*.0035*e)
    F = pinta(R, F, s, i, p.get("detras")); d = min([g/R.fps-v for v in p.get("destellos", []) if g/R.fps >= v-1e-3] or [9])*R.fps
    if d < 2.5: C = cv2.convertScaleAbs(C, alpha=3.2, beta=60) if d < 1.5 else cv2.convertScaleAbs(255-C, alpha=1.6)
    return fin(R, mezcla(F, C, A), s, i)

# ───────── lienzo continuo ─────────
@escena
def lienzo(R, s, i, k):
    """Videos pegados borde con borde en un lienzo más grande que el cuadro: la cámara no corta, viaja con látigo de ~6 cuadros.
    p.celdas: [columna, renglón] por video; p.paradas: [segundo, celda, zoom]; p.trats: tratamiento por video."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); C = p.get("celdas", [[0, 0], [1, 0], [0, 1], [1, 1]]); P = p.get("paradas") or [[b*n/R.fps/len(C), b, 1.] for b in range(len(C))]; T_ = g/R.fps; F = p.get("fr", 7)
    def cam(t):
        a = max([b for b in range(len(P)) if P[b][0] <= t+1e-4] or [0]); c = C[P[a][1]]; d = P[a][3] if len(P[a]) > 3 else [0, 0]; fin_ = P[a+1][0] if a+1 < len(P) else n/R.fps; u = cl((t-P[a][0])/max(.1, fin_-P[a][0])); A = np.array([c[0]+d[0]*(u-.5), c[1]+d[1]*(u-.5), P[a][2]+.03*u])
        if a and (t-P[a][0])*R.fps < F: c0 = C[P[a-1][1]]; d0 = P[a-1][3] if len(P[a-1]) > 3 else [0, 0]; e = io(((t-P[a][0])*R.fps+1)/(F+1)); A = np.array([c0[0]+d0[0]*.5, c0[1]+d0[1]*.5, P[a-1][2]+.03])*(1-e)+A*e
        return A
    x, y, z = cam(T_); x0, y0, _ = cam(max(0, T_-1/R.fps)); f = np.zeros((H, W, 3), np.uint8)
    for b, (cx, cy) in enumerate(C):
        X0, Y0 = W/2+(cx-x-.5)*W*z, H/2+(cy-y-.5)*H*z
        if X0 >= W or Y0 >= H or X0+W*z <= 0 or Y0+H*z <= 0: continue
        w, h = int(W*z)+1, int(H*z)+1; tr = (p.get("trats") or [])[b:b+1]; tr = tr[0] if tr else ""
        if isinstance(tr, str) and tr.startswith("lamina"): im = cache(("lamina", w, h), lambda: lamina(w, h))
        else: im = trata(foto(R, elige(M, b), T_, w, h, 1.02), tr)
        PE.blit(f, im if im.shape[2] == 4 else np.dstack([im, np.full((h, w), 255, np.uint8)]), X0+w/2, Y0+h/2)
        for l in (p.get("en_celda") or {}).get(str(b), []):                              # texto pintado sobre la celda: viaja con ella
            if T_ < l.get("de", 0): continue
            L = Lz(R, p); lx, ly = L.xy(l); pinta_texto(R, f, {**l, "sale": True}, T_-l.get("de", 0), l.get("vida", 2.), expo((T_-l.get("de", 0))*R.fps/7), L, X, X0+lx*z, Y0+ly*z, z, l.get("al", 1.), 0)
    v = math.hypot((x-x0)*W, (y-y0)*H)*z
    if v > U*.03: f = PE.dir_blur(f, min(v*.8, U*.5), math.degrees(math.atan2((y-y0)*H, (x-x0)*W)))
    return fin(R, f, s, i)
def lamina(w, h):
    """Cortina metálica café de láminas horizontales."""
    y = np.arange(h, dtype=np.float32); P = max(8, h/26); a = .55+.45*np.sin(y/P*2*math.pi)**2*np.where((y/P) % 1 < .5, 1, .62); r = np.random.default_rng(2); n = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (h//4, w//30+1)).astype(np.float32), (0, 0), 1), (w, h))*.12; f = np.float32([34, 52, 84])*(a[:, None]*np.linspace(1.05, .8, w, dtype=np.float32)[None]+n)[..., None]; return np.clip(f, 0, 255).astype(np.uint8)

# ───────── ojos y caras alineadas ─────────
@escena
def tira_ojos(R, s, i, k):
    """Tiras horizontales en blanco y negro con sólo los ojos: entran cruzadas; p.tachado pinta dos equis rojas de pincel en las pupilas.
    p.tiras: [{m, y, w}]; sobre papel o sobre la toma oscurecida (p.fondo)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); G = gente(M); al = 1-.16*q if p.get("aleja", True) else 1
    for b, t in enumerate(p.get("tiras", [{"m": 0, "y": .4}, {"m": 1, "y": .6}])):
        m = G[t.get("m", b) % len(G)]; w = min(W*.86, U*t.get("w", .76)*(1 if L.igual else .9 if V else .95))*al; h = w*t.get("ar", .2); w, h = int(w), int(h); x, y = L.xy(t); e = expo((g+1-t.get("de", 0)*R.fps)/12); d = -1 if b % 2 == 0 else 1
        if g < t.get("de", 0)*R.fps: continue
        y = H/2+(y-H/2)*al; hw = .56; im = toma_cabeza(R, {**m, "look": None}, g/R.fps, w, h, .5, .7, hw*w/min(w, h)); g_ = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); lo, hi_ = np.percentile(g_[::4, ::4], (3, 97)); im = cv2.merge([cv2.convertScaleAbs(cv2.subtract(g_, float(lo)), alpha=235/max(30, hi_-lo))]*3); bo = max(2, int(U*t.get("borde", .006)))
        x += d*(1-e)*W*(.9 if p.get("cruza", True) else 0); o = U*.012
        if t.get("sombra", True): cv2.fillPoly(f, [np.int32([(x-w/2+o*d, y-h/2+o), (x+w/2+o*d, y-h/2+o), (x+w/2+o*d, y+h/2+o), (x-w/2+o*d, y+h/2+o)])], hx(p.get("color", "#74b0b1")))
        im = cv2.copyMakeBorder(im, bo, bo, bo, bo, cv2.BORDER_CONSTANT, value=hx(t.get("bcol", "#ffffff"))); PE.blit(f, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), x, y)
        if False and p.get("tachado"):      # prohibido: nada de equis ni rayas sobre la toma
            for c, sg in enumerate((-1, 1)):
                a = (g-p.get("t_tacha", .3)*R.fps-c*4)/5
                if a > 0:
                    X0, Y0, z = x+sg*w*.125, y+h*.02, h*.36
                    for u, (dx, dy) in enumerate(((1, 1), (1, -1))):
                        v = cl(a*1.6-u*.8)
                        if v > 0:
                            for w_ in range(5): of = (w_-2)*h*.028; cv2.line(f, (int(X0-dx*z+of), int(Y0-dy*z-of*.6)), (int(X0-dx*z+2*dx*z*v+of*.6), int(Y0-dy*z+2*dy*z*v-of)), hx(p.get("rojo", "#e0262b")), max(2, int(h*.055)), cv2.LINE_AA)
    return fin(R, f, s, i, tr)
@escena
def marco_cara(R, s, i, k):
    """Ráfaga con la cara siempre en el mismo punto y un marco cuadrado blanco que gira sin parar a través de los cortes; afuera, desenfoque de lente.
    p.g0/p.g1: ángulo inicial y final; p.fija: el marco se endereza y se queda."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); m = elige(gente(M) if p.get("solo_gente", True) else M, j+p.get("m0", 0)); x, y = p.get("cara_v", [.5, .4]) if V else p.get("cara", [.5, .42]); hw = p.get("hw", .24)*(1.15 if V else 1); e = expo((g+1)/12) if p.get("fija") else 0
    f0 = toma_cabeza(R, m, g/R.fps, W, H, x, y, hw, 1+.05*q, bool(p.get("fija"))); a = p.get("g0", 0)+(p.get("g1", 180)-p.get("g0", 0))*(q if not p.get("fija") else e); f = orilla(f0, U*.018)
    if p.get("duo"): f = PE.grade(f, {"stops": [(0, "#050a06"), (.5, p["duo"]), (1, "#eef5ec")], "mix": .55}); f0 = PE.grade(f0, {"stops": [(0, "#050a06"), (.5, p["duo"]), (1, "#eef5ec")], "mix": .3})
    z = hw*U*p.get("lado_", 1.28); P = cv2.boxPoints(((float(x*W), float(y*H+hw*U*.12)), (float(z*2), float(z*2)), float(a))); A = np.zeros((H, W), np.uint8); cv2.fillPoly(A, [P.astype(np.int32)], 255, cv2.LINE_AA)
    B = desenfoca(f, U*(.004+.02*e)) if p.get("fija") else f; f = mezcla(cv2.convertScaleAbs(B, alpha=.94), f0, A); o = f.copy(); cv2.polylines(o, [P.astype(np.int32)], True, (250, 250, 250), max(2, int(U*.009)), cv2.LINE_AA); f = cv2.addWeighted(o, .85, f, .15, 0); return fin(R, f, s, i)

# ───────── cilindro de texto ─────────
@escena
def cilindro(R, s, i, k):
    """Texto enrollado en un cilindro que sube: p.modo lista (renglones verdes que avanzan a saltos y frenan en p.elige, con barra que crece) o frase
    (palabras enormes que ruedan sobre una imagen de ojo de pez)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); md = p.get("modo", "lista"); col = p.get("color", "#12e08a"); T_ = g/R.fps
    if md == "lista":
        f = np.zeros((H, W, 3), np.uint8); f[:] = (7, 8, 6); N = len(X); el = p.get("elige", 2); z = p.get("frena", .45); sc = el-(3.2*(1-out(T_/z)) if T_ < z else 0); st = .27; Rr = H*.62; px0 = U*.115
        for a in range(-6, 7):
            b = round(sc)+a; th = (b-sc)*st
            if abs(th) > 1.45: continue
            t = X[b % N]; y = H*.5+Rr*math.sin(th); co = math.cos(th); r = TX(t, px0, "negra", "#ffffff"); r2 = TX(p.get("sub_", ["puerto de Boston", "bodega 2", "cubierta baja", "clase única"])[b % 4].upper(), px0*.4, "negra", col); mar = W*.1 if V else W*.28
            for w_, dy in ((r, -.16), (r2, .42)):
                h = max(2, int(w_.shape[0]*co)); w_ = cv2.resize(w_, (int(w_.shape[1]*(.88+.12*co)), h)); yy = y+dy*px0*co
                if b == el and w_.shape[1] and dy < 0:
                    e = cl((T_-.12)/.5); cv2.rectangle(f, (int(mar-px0*.12), int(yy-px0*.5*co)), (int(mar-px0*.12+(w_.shape[1]+px0*.2)*e), int(yy+px0*.5*co)), (250, 250, 250), -1); c = TX(t, px0, "negra", "#0d0f0e"); c = cv2.resize(c, (w_.shape[1], h)); u = int(c.shape[1]*e); PE.blit(f, w_[:, u:], mar+u, yy, co, 1, "l"); u and PE.blit(f, c[:, :u], mar, yy, 1, 1, "l")
                else: PE.blit(f, w_, mar, yy, .25+.75*co, 1, "l")
            cv2.line(f, (int(mar-px0*.12), int(y+px0*.8*co)), (int(W-mar*.6), int(y+px0*.8*co)), (40, 60, 30), 1); PE.blit(f, TX(str(b % N+1), px0*.5, "sans", col), mar-px0*.75, y, co)
        a = p.get("aleja", 99)
        if T_ >= a:                                                                          # la hoja se va: queda como lámina curva sobre blanco
            e = out((T_-a)/.45); w = int(W*(1-.22*e)*(1 if V else .55)); h = int(w*1.25); im = cv2.resize(f[int(H*.5-W*.62):int(H*.5+W*.62)] if V else f[:, int(W*.2):int(W*.8)], (w, h)); f = papel(R, W, H, "#f6f5f6", .2, False); PE.blit(f, curva(im, .05), W/2, H*(.5+.06*e))
        return fin(R, f, s, i)
    m = elige(M, p.get("m", 0)); f = trata(toma(R, m, T_, W, H, 1.05), "bn"); f = pez(cv2.convertScaleAbs(f, alpha=.75), 1); ws = " ".join(X[p.get("i0", 0):]).split(); N = len(ws); v = T_/(n/R.fps)*(N+.4); st = .5
    for b, w_ in enumerate(ws):
        th = (b-min(v, N-1)*1.)*st+.12
        if b > v or abs(th) > 1.35: continue
        px = U*(.2 if b < N-1 else .3); r = TX(w_, px, "negra"); r = r if r.shape[1] < W*.8 else TX(w_, px*W*.8/r.shape[1], "negra"); co = math.cos(th); r = cv2.resize(r, (r.shape[1], max(3, int(r.shape[0]*co)))); PE.blit(f, curva(r, -.05*math.sin(th)-.02), W/2, H*.5+H*.42*math.sin(th), (.2+.8*co)*cl((v-b)*3))
    return fin(R, f, s, i)
def pez(f, k=1.):
    """Ojo de pez sobre negro: la imagen se vuelve una esfera alta."""
    H, W = f.shape[:2]
    def mk():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = (xx-W/2)/(W*.56), (yy-H/2)/(H*.52); r = np.sqrt(u*u+v*v); z = np.where(r < 1, np.arcsin(np.clip(r, 0, .999))/(np.maximum(r, 1e-4)*math.pi/2), 1); return (u*z*W/2+W/2).astype(np.float32), (v*z*H/2+H/2).astype(np.float32), cv2.merge([(np.clip((1-r)*7, 0, 1)*255).astype(np.uint8)]*3)
    a, b, m = cache(("pez", W, H), mk); return cv2.multiply(cv2.remap(f, a, b, cv2.INTER_LINEAR), m, scale=1/255)

# ───────── mapa ilustrado con carretera ─────────
@escena
def camino(R, s, i, k):
    """Mapa de recortes sobre papel blanco: un camino oscuro con raya punteada serpentea entre edificios, cada uno con su ficha negra y un candado.
    p.paradas: [segundo, x, y, zoom]; p.abre: los candados pasan a verde uno tras otro; la cámara viaja con látigo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); CW, CH = int(U*4.6), int(U*2.5); T_ = g/R.fps; ab = p.get("abre"); F = p.get("fichas") or [[X[0] if X else "CAMPO", X[1:4]]]
    E_ = [(.17, .42, "caseta"), (.44, .4, "edificio"), (.72, .33, "caseta"), (.9, .62, "edificio")]; vv = np.linspace(0, 1, 160); rx = (-.05+1.1*vv)*CW; ry = (.62+.17*np.sin(vv*13.5+.6)*np.abs(np.sin(vv*2.7+.25))**.6-.12*vv)*CH
    def mk():
        f = papel(R, CW, CH, "#f3f2f3", .1, False); P = np.stack([rx, ry], 1).astype(np.int32); cv2.polylines(f, [P+[0, int(U*.02)]], False, (205, 203, 206), int(U*.15), cv2.LINE_AA); cv2.polylines(f, [P], False, (74, 52, 52), int(U*.135), cv2.LINE_AA); cv2.polylines(f, [P], False, (98, 72, 72), int(U*.115), cv2.LINE_AA)
        for a in range(0, 158, 4): cv2.line(f, tuple(map(int, P[a])), tuple(map(int, P[a+2])), (235, 238, 240), max(2, int(U*.008)), cv2.LINE_AA)
        for x, y, o, h in ((.3, .83, "arbol", .34), (.6, .2, "arbol", .3), (.56, .86, "arbol", .3), (.05, .25, "arbol", .3), (.82, .16, "semaforo", .34), (.33, .28, "semaforo", .3), (.64, .72, "reja", .2), (.27, .6, "carreta", .24), (.78, .62, "carreta", .24)): pega_s(f, objeto(o, U*h), x*CW, y*CH, U)
        for b, (x, y, o) in enumerate(E_):
            pega_s(f, objeto(o, U*.62), x*CW, y*CH, U); a = F[b % len(F)]; w, h = int(U*.5), int(U*.2); c = np.full((h, w, 3), (34, 31, 32), np.uint8); c = redondea(c, U*.018).copy(); cv2.circle(c, (int(h*.45), int(h*.5)), int(h*.3), (240, 242, 243, 255), -1, cv2.LINE_AA); PE.blit(c3 := c[..., :3].copy(), objeto("papa", h*.5), h*.45, h*.5); PE.blit(c3, TX(a[0], h*.2, "sans"), h*.85, h*.24, 1, min(1, (w-h*.95)/TX(a[0], h*.2, "sans").shape[1]), "l")
            for z, t in enumerate(a[1][:3]): PE.blit(c3, TX(t, h*.135, "fina", "#e8e8ea"), h*.85, h*(.47+.19*z), 1, 1, "l")
            c = np.dstack([c3, c[..., 3]]); pega_s(f, rota(c, 3), (x+.055)*CW, (y+.075)*CH, U)
        return f
    B = cache(("camino", W, H, str(F)), mk); P = p.get("paradas") or [[0, .1, .6, .9], [.9, .46, .46, 1.]]; Fr = 8
    def cam(t):
        a = max([b for b in range(len(P)) if P[b][0] <= t+1e-4] or [0]); fi = P[a+1][0] if a+1 < len(P) else n/R.fps; u = cl((t-P[a][0])/max(.1, fi-P[a][0])); A = np.array([P[a][1]+.012*u, P[a][2], P[a][3]*(1+.05*u)]); e = expo((t-P[a][0])*R.fps/Fr) if a else 1
        return A*e+np.array(P[a-1][1:4])*(1-e) if a else A
    x, y, z = cam(T_); x0, y0, z0 = cam(max(0, T_-1/R.fps)); z *= .72 if V else 1; f = cv2.warpAffine(B, np.float32([[z, 0, W/2-x*CW*z], [0, z, H/2-y*CH*z]]), (W, H), flags=cv2.INTER_LINEAR if z > .7 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    for b, (ex, ey, o) in enumerate(E_):
        t0 = (p.get("cae", 1.6)+b*.12) if ab is None else -1; e = expo((T_-t0)*R.fps/8)
        if T_ < t0: continue
        op = ab is not None and T_ > ab+b*.28; X0, Y0 = W/2+((ex+.075)*CW-x*CW)*z, H/2+((ey-.09)*CH-y*CH)*z-(1-e)*U*.5; pop = 1+.35*math.exp(-max(0, (T_-(ab or 0)-b*.28))*9) if op else 1
        if -U < X0 < W+U and -U < Y0 < H+U: PE.blit(f, rota(objeto("candado", U*.2*z*pop, "#58b56a" if op else "#e4575a", "abierto" if op else None), -6), X0, Y0, e)
    v = math.hypot((x-x0)*CW, (y-y0)*CH)*z
    if v > U*.035: f = PE.dir_blur(f, min(v*.7, U*.4), math.degrees(math.atan2((y-y0)*CH, (x-x0)*CW)))
    return fin(R, f, s, i)
def pega_s(f, c, x, y, U): PE.blit(f, np.dstack([np.zeros_like(c[..., :3]), cv2.blur(c[..., 3], (max(3, int(U*.03)),)*2)]), x+U*.008, y+U*.016, .3); PE.blit(f, c, x, y)

_C2 = {}
# ───────── lista de interfaz ─────────
@escena
def lista(R, s, i, k):
    """Lista vertical oscura de interfaz propia: p.modo solicitudes (foto redonda, renglón y botón; el central nítido y los demás borrosos) o
    ranking (números e íconos: baja a toda velocidad y frena en el 1). p.ficha: perfil o ficha de tienda vista muy de cerca."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); md = p.get("modo", "solicitudes"); T_ = g/R.fps; f = papel(R, W, H, "#17171a" if md != "solicitudes" else "#070708", .4, False); G = gente(M); X = X or ["…"]; AZ = p.get("azul", "#1f8fe0")
    if md == "ficha":
        z = 1.05+.06*q; w = U*(.62 if not V else .5); cx, cy = (W*.12, H*.42) if not V else (W*.5, H*.27); r = U*(.34 if not V else .24)*z; e = expo((g+2)/9)
        if p.get("obj"): PE.blit(f, redondea(cv2.resize(np.full((8, 8, 3), hx(p.get("ocol", "#f1efe8")), np.uint8), (int(r*1.7),)*2), r*.3), cx+r*.25, cy, e); PE.blit(f, objeto(p["obj"], r*1.4), cx+r*.25, cy, e)
        else: im = toma_cabeza(R, G[0], T_, int(r*2), int(r*2), .5, .42, .42); PE.blit(f, redondea(im, r), cx, cy, e)
        x = W*.38 if not V else W*.1; y = H*.2 if not V else H*.47
        for b, t in enumerate(X[:4]):
            ee = expo((g-b*3+2)/8); px = U*((.105, .062, .058, .058)[b]); bt = p.get("boton") == b
            if bt: w_ = mide(t, px, "sans")+px*1.8; c = AZ if T_ < p.get("t_clic", 99) else "#3aa35a"; pz = np.full((int(px*1.7), int(w_), 3), hx(c), np.uint8); PE.blit(f, redondea(pz, px*.85), x+w_/2, y+px*.2, ee); PE.blit(f, TX(t, px, "sans"), x+w_/2, y+px*.2, ee)
            else: PE.blit(f, TX(t, px, "fina" if b else "sans", ("#ffffff", "#e9e9ec", "#a99cf0", "#c9c9cf")[b]), x, y, ee, min(1, (W*.96-x)/max(1, mide(t, px, "fina" if b else "sans"))), "l")
            y += U*(.17 if b == 0 else .13)
        for b in range(5 if p.get("estrellas") else 0): P_ = np.int32([(x+U*(.03+.055*b)+U*(.024 if a % 2 == 0 else .01)*math.sin(a*math.pi/5), y+U*.03-U*(.024 if a % 2 == 0 else .01)*math.cos(a*math.pi/5)) for a in range(10)]); cv2.fillPoly(f, [P_], (235, 235, 238), cv2.LINE_AA)
        f = PE.tilt_dof(f, 1.2, "y", .45, .4); return fin(R, f, s, i)
    N = p.get("n", 14); h = U*(.21 if md == "solicitudes" else .15)*(1.05 if not V else .95); x0, x1 = (W*.1, W*.93) if not V else (W*.05, W*.95); d = n/R.fps
    if md == "ranking": sc = (N-1)*(1-out(T_/(d*.62)))+0; esc = 1.25-.2*out(cl((T_-d*.5)/(d*.4)))
    else: sc = out(T_/d*1.1)*(N-5)+.0; esc = 1
    vel = abs((sc-((N-1)*(1-out((T_-1/R.fps)/(d*.62))) if md == "ranking" else out((T_-1/R.fps)/d*1.1)*(N-5))))*h; cy0 = H*(.5 if md == "solicitudes" else .52)
    for b in range(-1, N+3):
        y = cy0+(b-sc)*h*esc
        if y < -h or y > H+h: continue
        ce = abs(y-H*.5) < h*.52; foc = md == "ranking" or not p.get("foco", True) or ce; al = 1 if foc else .4; t = X[b % len(X)]; kk = ("fila", md, b, foc, W, H, tuple(X)); pr = _C2.get(kk); fila = np.zeros((int(h), int(x1-x0), 3), np.uint8)
        if pr is not None: PE.blit(f, pr, W/2, y, al, esc); continue
        fila[:] = f[0, 0] if md == "solicitudes" else (28, 25, 25); r = h*.36
        if md == "ranking":
            if b < 0: PE.blit(fila, TX(p.get("titulo", "Los más buscados"), h*.42, "sans"), h*.2, h*.5, 1, 1, "l")
            else:
                ic = p.get("iconos", ["papa", "plato", "arbol", "flor", "carreta", "corona"]); pz = redondea(np.full((int(r*1.9),)*2+(3,), hx("#f1efe8"), np.uint8), r*.4); PE.blit(fila, pz, h*.6, h*.5); PE.blit(fila, objeto(ic[b % len(ic)], r*1.5), h*.6, h*.5); PE.blit(fila, TX(str(b+1), h*.3, "sans"), h*1.25, h*.5); PE.blit(fila, TX(t.split(". ")[-1] if b < len(X) else ("Avena", "Centeno", "Lenteja", "Haba", "Nabo")[b % 5], h*.3, "sans"), h*1.65, h*.38, 1, 1, "l"); PE.blit(fila, TX("alimento · Francia", h*.18, "fina", "#8f8f98"), h*1.65, h*.68, 1, 1, "l"); pz = redondea(np.full((int(h*.36), int(h*.85), 3), hx("#35353b"), np.uint8), h*.18); PE.blit(fila, pz, fila.shape[1]-h*.6, h*.5); PE.blit(fila, TX("Ver", h*.2, "sans", AZ), fila.shape[1]-h*.6, h*.5); cv2.line(fila, (int(h*1.2), int(h)-1), (fila.shape[1], int(h)-1), (52, 50, 50), 1)
        else:
            m = G[b % len(G)]; im = cache(("av", m["src"], int(r)), lambda: redondea(toma_cabeza(R, {**m, "fijo": True}, 0, int(r*2), int(r*2), .5, .45, .5), r)); PE.blit(fila, im, h*.5, h*.5); PE.blit(fila, TX(t, h*.25, "sans"), h*1.05, h*.36, 1, min(1, (fila.shape[1]-h*2.9)/max(1, mide(t, h*.25, "sans"))), "l"); PE.blit(fila, TX(p.get("sub_", "quiere entrar al campo") + f" · {b*3 % 9+1} h", h*.19, "fina", "#a0a0a8"), h*1.05, h*.64, 1, min(1, (fila.shape[1]-h*2.9)/max(1, mide("quiere entrar al campo · 9 h", h*.19, "fina"))), "l")
            pz = redondea(np.full((int(h*.42), int(h*1.25), 3), hx(AZ), np.uint8), h*.08); PE.blit(fila, pz, fila.shape[1]-h*.95, h*.5); PE.blit(fila, TX(p.get("boton_", "Dejar pasar"), h*.19, "sans"), fila.shape[1]-h*.95, h*.5); PE.blit(fila, TX("×", h*.36, "fina", "#8f8f98"), fila.shape[1]-h*.16, h*.48)
        if not foc: fila = desenfoca(fila, h*.05)
        len(_C2) > 80 and _C2.clear(); _C2[kk] = np.dstack([fila, np.full(fila.shape[:2], 255, np.uint8)]); PE.blit(f, _C2[kk], W/2, y, al, esc)
    if vel > U*.03: f = PE.dir_blur(f, min(vel*.9, U*.3), 90)
    return fin(R, f, s, i)
SHOTS.update({"mmb_mosaico": mosaico, "mmb_foco_grupo": foco, "mmb_lienzo": lienzo, "mmb_tira_ojos": tira_ojos, "mmb_marco_cara": marco_cara, "mmb_cilindro": cilindro, "mmb_camino": camino, "mmb_lista": lista})

# ───────── ilustraciones animadas a doses ─────────
def limpio(W, H, c): return np.full((H, W, 3), hx(c), np.uint8)
def monito(f, x, y, h, c, pose=0, g=0, cab="#111111"):
    """Figura plana de cápsulas: 0 carga con los brazos arriba, 1 victoria, 2 corre, 3 de pie."""
    c = hx(c); t = max(2, int(h*.1)); P = lambda a, b: (int(x+a*h), int(y+b*h)); v = .03*math.sin(g*1.3+x); L = lambda *q: [cv2.line(f, P(*q[a]), P(*q[a+1]), c, t, cv2.LINE_AA) for a in range(len(q)-1)]
    cv2.line(f, P(0, -.52), P(0+v, -.2), c, int(t*1.9), cv2.LINE_AA)
    if pose == 0: L((-.05, -.5), (-.24, -.62), (-.2, -.86)); L((.05, -.5), (.24, -.62), (.2, -.86)); L((v, -.22), (-.14+v, -.1), (-.1, .06)); L((v, -.22), (.16, -.12), (.12, .06))
    elif pose == 1: L((-.05, -.52), (-.2, -.72), (-.3, -1.)); L((.05, -.52), (.2, -.72), (.3, -1.)); L((0, -.22), (-.1, .12)); L((0, -.22), (.1, .12))
    elif pose == 2: a = .16*math.sin(g*.9); L((0, -.5), (-.16+a, -.34)); L((0, -.5), (.18-a, -.36)); L((0, -.22), (a, -.05), (a-.05, .1)); L((0, -.22), (-a, -.05), (-a-.06, .1))
    else: L((-.07, -.52), (-.12, -.2)); L((.07, -.52), (.12, -.2)); L((-.03, -.22), (-.05, .12)); L((.03, -.22), (.06, .12))
    cv2.circle(f, P(0, -.68), int(h*.095), hx(cab) if cab else c, -1, cv2.LINE_AA)
@escena
def piramide(R, s, i, k):
    """Pirámide ilustrada: pisos de figuras planas que cargan el peso, a doses; la cámara sube hasta la de la punta. En los cortes marcados franja negativa."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); T_ = g/R.fps; h = g//2; C = p.get("colores", ["#0e5470", "#e8dfd0", "#d0547a", "#e0a47e", "#15151a"]); z0 = p.get("intro", .68)
    if T_ < z0 and not p.get("sin_intro"):                                                    # triángulo de papeles con el grabado adentro
        f = PE.grade(toma(R, elige(M, 0), T_, W, H, 1.1), {"stops": [(0, "#20281f"), (.5, "#7f8a6c"), (1, "#e6e6cf")], "mix": .9}); A = np.zeros((H, W), np.uint8); cv2.fillPoly(A, [np.int32([(W/2, H*(.08 if not V else .25)), (W/2+U*.62, H*(.92 if not V else .72)), (W/2-U*.62, H*(.92 if not V else .72))])], 255, cv2.LINE_AA); g_ = toma_cabeza(R, gente(M)[0], 0, W, H, .5, .55, .3); g_ = PE.grade(trama(g_), {"stops": [(0, "#1a2018"), (1, "#e9e8d2")], "mix": 1}); return fin(R, mezcla(f, g_, A), s, i)
    K = p.get("cam", [[z0, .5, 1.], [z0+.55, .62, 2.1], [z0+1.1, .19, 1.9]]); a = max([b for b in range(len(K)) if K[b][0] <= T_] or [0]); e = expo((T_-K[a][0])*R.fps/8) if a else 1; c = np.array(K[a][1:])*e+np.array(K[max(0, a-1)][1:])*(1-e); f = limpio(W, H, C[0]); f = np.clip(f+(np.random.default_rng(h % 3).normal(0, 3, (H//2, W//2)).repeat(2, 0).repeat(2, 1)[:H, :W, None] if H % 2 == 0 and W % 2 == 0 else 0), 0, 255).astype(np.uint8)
    S = min(H*.86, W*.98)*c[1]; X0 = W/2; Y0 = H*.5-c[0]*S+S*0; P = lambda x, y: (int(X0+x*S), int(Y0+y*S)); cv2.fillPoly(f, [np.int32([P(0, 0), P(.62, 1), P(-.62, 1)])], hx(C[1]), cv2.LINE_AA); cv2.fillPoly(f, [np.int32([P(0, 0), P(.62*.3, .3), P(-.62*.3, .3)])], hx(C[4]), cv2.LINE_AA)
    for a in range(16): u = -math.pi*(a+.5)/16; cv2.line(f, P(.2*math.cos(u), .16+.2*math.sin(u)), P((.26+.02*(h % 2))*math.cos(u), .16+(.26+.02*(h % 2))*math.sin(u)), (20, 16, 14), max(2, int(S*.005)), cv2.LINE_AA)
    monito(f, X0, Y0+.27*S, .26*S, C[3], 1, h, C[4])
    for r_ in range(4):
        y = .3+.175*(r_+1); N = 3+r_*2-(r_ > 1); w = .62*(y-.02)*2
        for b in range(N): monito(f, X0+(-w/2+w*(b+.5)/N)*S*.92, Y0+(y-.012)*S, .185*S, [C[0], C[2], C[4], C[3], C[0]][(b*2+r_) % 5], 0, h+b, None if (b+r_) % 3 else C[4])
        cv2.line(f, P(-.62*y, y), P(.62*y, y), hx(C[3]), max(2, int(S*.008)), cv2.LINE_AA)
    if p.get("franja") and T_ > p["franja"]: u = cl((T_-p["franja"])/.2); x0, x1 = int(W*(1-u)*.9), int(W*(1-u)*.9+W*.3); f[:, x0:x1] = 255-f[:, x0:x1]
    return fin(R, f, s, i)
@escena
def laberinto(R, s, i, k):
    """Laberinto neón propio: un jabón que corre entre burbujas perseguido por gérmenes de picos; salto de escala ×2 en cada corte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.zeros((H, W, 3), np.uint8); z = [1, 1.9, 2.4][min(2, s.get("j", 0))]; c = U*.115*z; col = hx(p.get("color", "#2b3bff")); r = random.Random(9); nx, ny = int(W/c)+3, int(H/c)+3; ox, oy = W/2-(nx//2)*c, H/2-(ny//2)*c
    for y in range(ny):
        for x in range(nx):
            v = random.Random(x*31+y*17+5).random(); a, b = ox+x*c, oy+y*c
            if y % 2 == 0 and v < .72 and y != ny//2: cv2.line(f, (int(a+c*.16), int(b)), (int(a+c*.84), int(b)), col, max(3, int(c*.16)), cv2.LINE_AA); cv2.line(f, (int(a+c*.16), int(b)), (int(a+c*.84), int(b)), (0, 0, 0), max(1, int(c*.08)), cv2.LINE_AA)
            elif y % 2 == 1 and v < .3 and y != ny//2: cv2.line(f, (int(a), int(b-c*.7)), (int(a), int(b+c*.7)), col, max(3, int(c*.16)), cv2.LINE_AA); cv2.line(f, (int(a), int(b-c*.7)), (int(a), int(b+c*.7)), (0, 0, 0), max(1, int(c*.08)), cv2.LINE_AA)
    Y = H/2; px = W*(.3+.42*q) if n else W/2; f[int(Y-c*.62):int(Y+c*.62)] = 0
    for b in range(24): x = ox+b*c*.8; x > px and cv2.circle(f, (int(x), int(Y)), max(2, int(c*.06)), (170, 200, 245), -1, cv2.LINE_AA)
    w, h = c*.42, c*.29; y = Y-abs(math.sin(g*.45))*c*.08; cv2.rectangle(f, (int(px-w+h*.5), int(y-h)), (int(px+w-h*.5), int(y+h)), (245, 236, 226), -1); cv2.rectangle(f, (int(px-w), int(y-h*.5)), (int(px+w), int(y+h*.5)), (245, 236, 226), -1)
    for a in (-1, 1):
        for b in (-1, 1): cv2.circle(f, (int(px+a*(w-h*.5)), int(y+b*h*.5)), int(h*.5), (245, 236, 226), -1, cv2.LINE_AA)
    cv2.ellipse(f, (int(px), int(y)), (int(w*.62), int(h*.52)), 0, 0, 360, (214, 190, 160), max(2, int(c*.03)), cv2.LINE_AA)
    for b in range(3): cv2.circle(f, (int(px-w*(1.25+.3*b)), int(y-c*(.12+.13*b)-c*.05*math.sin(g*.3+b))), max(2, int(c*(.085-.02*b))), (255, 236, 200), max(1, int(c*.022)), cv2.LINE_AA)
    for b, co in enumerate(("#a6e34a", "#ff7a59", "#c08bff", "#4fd0c0")):
        x = px-c*(1.6+.95*b)*(1-.4*max(0, q-.6)/.4*(b == 0)); w = c*.26; y = Y+math.sin(g*.5+b)*c*.05
        for d in range(9): u = d*math.tau/9+g*.05*(1 if b % 2 else -1); cv2.line(f, (int(x), int(y)), (int(x+math.cos(u)*w*1.5), int(y+math.sin(u)*w*1.5)), hx(co), max(2, int(c*.055)), cv2.LINE_AA); cv2.circle(f, (int(x+math.cos(u)*w*1.5), int(y+math.sin(u)*w*1.5)), max(2, int(c*.05)), hx(co), -1, cv2.LINE_AA)
        cv2.circle(f, (int(x), int(y)), int(w), hx(co), -1, cv2.LINE_AA)
        for d in (-1, 1): cv2.circle(f, (int(x+d*w*.36), int(y-w*.05)), max(2, int(w*.14)), (30, 24, 24), -1, cv2.LINE_AA); cv2.line(f, (int(x+d*w*.6), int(y-w*.5)), (int(x+d*w*.15), int(y-w*.3)), (30, 24, 24), max(1, int(w*.12)), cv2.LINE_AA)
    return fin(R, cv2.addWeighted(f, 1, desenfoca(f, U*.012), .55, 0), s, i)
@escena
def silueta_lluvia(R, s, i, k):
    """Figura de espaldas bajo la lluvia frente a anuncios, en tinta plana azul/negro/amarillo; al segundo corte los anuncios quedan lisos y la figura se deshace en cuadros."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); c1, c2 = (p.get("duo") or ["#0d3d46", "#e6bf2a"])[:2]; dos = s.get("j", 0) >= 1; f = limpio(W, H, c1 if not dos else c2); r = random.Random(6); N = 4 if V else 6
    for b in range(N):
        x0 = W*(b+.1)/N; x1 = W*(b+.88)/N; y1 = H*r.uniform(.5, .62); co = [c2, "#1f8a9c", "#f1e6b0", "#2aa7b5"][b % 4]
        cv2.rectangle(f, (int(x0), int(H*.06)), (int(x1), int(y1)), hx(co if not dos else "#f4d24a"), -1); cv2.rectangle(f, (int(x0), int(H*.06)), (int(x1), int(y1)), (20, 16, 10), max(2, U//160))
        if not dos: PE.blit(f, rota(TX(["AGUA", "JABÓN", "CLORO", "MANOS", "SALA 1", "1847"][b], (x1-x0)*.3, "cond", "#101418"), 0), (x0+x1)/2, (H*.06+y1)/2, .9); cv2.circle(f, (int((x0+x1)/2), int(H*.16)), int((x1-x0)*.2), hx("#101418" if b % 2 else "#e9e2c4"), -1, cv2.LINE_AA)
    cv2.rectangle(f, (0, int(H*.72)), (W, H), hx("#071c22" if not dos else "#c99f16"), -1)
    for b in range(60 if not dos else 24): x, y = r.random()*W, ((r.random()+g*.09) % 1)*H; cv2.line(f, (int(x), int(y)), (int(x-U*.012), int(y+U*.06)), hx("#9fd3dc" if not dos else "#fff2b8"), 1, cv2.LINE_AA)
    A = np.zeros((H, W, 3), np.uint8); h = U*(.62 if V else .72); x, y = W/2, H*(.62 if V else .66); cv2.fillPoly(A, [np.int32([(x-h*.16, y-h*.36), (x+h*.16, y-h*.36), (x+h*.2, y+h*.12), (x-h*.2, y+h*.12)])], (255,)*3, cv2.LINE_AA); cv2.circle(A, (int(x), int(y-h*.5)), int(h*.1), (255,)*3, -1, cv2.LINE_AA); [cv2.line(A, (int(x+d*h*.08), int(y+h*.1)), (int(x+d*h*.1), int(y+h*.5)), (255,)*3, int(h*.12), cv2.LINE_AA) for d in (-1, 1)]; [cv2.line(A, (int(x+d*h*.17), int(y-h*.3)), (int(x+d*h*.22), int(y+h*.06)), (255,)*3, int(h*.08), cv2.LINE_AA) for d in (-1, 1)]; cv2.ellipse(A, (int(x), int(y-h*.56)), (int(h*.19), int(h*.035)), 0, 0, 360, (255,)*3, -1); cv2.rectangle(A, (int(x-h*.1), int(y-h*.68)), (int(x+h*.1), int(y-h*.56)), (255,)*3, -1); A = A[..., 0]
    if dos:
        d = max(3, U//46); B = cv2.resize(A, (W//d, H//d)); nz = np.random.default_rng(g//2).random(B.shape); B = np.where(nz < .35+.55*i/max(1, s["dur"]), 0, B).astype(np.uint8); A = cv2.min(A, cv2.resize(B, (W, H), interpolation=cv2.INTER_NEAREST)) if i > 2 else A
    f = mezcla(f, limpio(W, H, "#0a0f12"), A); return fin(R, f, s, i)
@escena
def silueta_sombrero(R, s, i, k):
    """Silueta plana con sombrero y lentes redondos blancos que ladea la cabeza a doses; las manos entran recortadas."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); h = g//3; f = papel(R, W, H, p.get("fondo", "#e08a1e"), .3, False); N = np.zeros((H, W, 4), np.uint8); x, y, z = W/2, H*(.46 if V else .52), U*(.94 if V else .8); K = (18, 16, 16, 255); E = lambda a, b, c, d, co=K: cv2.ellipse(N, (int(x+a*z), int(y+b*z)), (int(c*z), int(d*z)), 0, 0, 360, co, -1, cv2.LINE_AA)
    E(0, 0, .27, .34); E(0, -.27, .5, .085); cv2.fillPoly(N, [np.int32([(x-.24*z, y-.28*z), (x-.2*z, y-.62*z), (x+.0*z, y-.55*z), (x+.2*z, y-.62*z), (x+.25*z, y-.28*z)])], K, cv2.LINE_AA); cv2.fillPoly(N, [np.int32([(x-.15*z, y+.2*z), (x+.15*z, y+.2*z), (x+.6*z, y+.62*z), (x+.7*z, y+1.6*z), (x-.7*z, y+1.6*z), (x-.6*z, y+.62*z)])], K, cv2.LINE_AA)
    d = (.0, .02, .035, .02, 0, -.02)[h % 6]; [E(sg*.125+d, -.05, .1, .1, (245, 248, 250, 255)) for sg in (-1, 1)]; cv2.line(N, (int(x+(-.03+d)*z), int(y-.06*z)), (int(x+(.03+d)*z), int(y-.06*z)), (245, 248, 250, 255), max(2, int(z*.018)))
    c = rota(N, (0, 1.2, 2.4, 1.2, 0, -1.2)[h % 6]); PE.blit(f, c, W/2, H/2); m = objeto("manoplana", U*.62, p.get("col_mano", "#f0b14a"), "-58"); PE.blit(f, m, W*(.5 if V else .5)-U*.1, H*(.86 if V else .92)+(1-expo((g+1)/9))*U*.4+(h % 2)*U*.006); return fin(R, f, s, i)
@escena
def perfiles_pixel(R, s, i, k):
    """Perfil pixelado que habla contra un cielo degradado: el lado y la paleta se invierten en cada corte; boca a 6 cuadros por segundo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); d = max(4, U//60); w, h = W//d+1, H//d+1; inv = j % 2; a, b = (p.get("duo") or ["#ef8f4c", "#7fb0e6"])[:2]; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; cie = np.array(hx("#7fb4ea"), np.float32)*(1-yy)+np.array(hx("#c98fb8"), np.float32)*yy; pie = np.array(hx("#ef9a52"), np.float32)*(1-yy)+np.array(hx("#d9688e"), np.float32)*yy; f = np.broadcast_to(cie, (h, w, 3)).copy()
    ab = [0, .05, .09, .04][(g//max(1, int(R.fps/6))) % 4]; pts = [(0, -.1), (.42, -.1), (.46, .12), (.62, .22), (.74, .3), (.68, .36), (.5, .385), (.47, .43), (.58, .47-ab*.4), (.6, .5-ab*.4), (.46, .515-ab*.2), (.4, .53), (.46, .545+ab), (.6, .565+ab), (.57, .61+ab), (.47, .65+ab), (.55, .73+ab), (.52, .82+ab), (.3, .92), (.22, 1.1), (0, 1.1)]; zx = min(1, h*.62/w)
    P = np.int32([(x*w*zx, y*h) for x, y in pts]); A = np.zeros((h, w), np.uint8); cv2.fillPoly(A, [P], 255); f = np.where(A[..., None] > 0, np.broadcast_to(pie, (h, w, 3)), f); D = cv2.morphologyEx(A, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); f[D > 0] = f[D > 0]*.35; f = f.astype(np.uint8); cv2.rectangle(f, (int(.44*w*zx), int(h*(.513-ab*.2))), (int(.56*w*zx), int(h*(.533-ab*.2))), (250, 250, 250), -1); cv2.ellipse(f, (int(.6*w*zx), int(.33*h)), (max(1, int(w*.03)), max(1, int(h*.008))), 0, 0, 360, (40, 40, 110), -1)
    if inv: f = f[:, ::-1]
    f = cv2.resize(f, (w*d, h*d), interpolation=cv2.INTER_NEAREST)[:H, :W]; f = np.ascontiguousarray(f); 
    for x in range(0, W, d): f[:, x] = f[:, x]//5*4
    return fin(R, f, s, i)
@escena
def quema(R, s, i, k):
    """Tarjeta de color donde se quema un hueco: el centro se abre como papel que arde y deja una hoja clara de orilla chamuscada."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); T_ = g/R.fps-p.get("t0", 0); f = papel(R, W, H, p.get("fondo", "#c4160f"), .3, False); w, h = W//2, H//2
    def mk(): r = np.random.default_rng(8); a = sum(cv2.resize(r.normal(0, 1, (h//z+2, w//z+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)*v for z, v in ((60, .5), (22, .3), (8, .14))); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rx, ry = (.33*w, .215*h) if V else (.24*w, .34*h); d = (np.abs((xx-w/2)/rx)**3.2+np.abs((yy-h/2)/ry)**3.2)**(1/3.2); return d+a*.055
    D = cache(("quema", W, H), mk); e = 1.02*out(T_/p.get("du", .8)); D = cv2.resize(D, (W, H)); hu = (np.clip((e-D)*26, 0, 1)*255).astype(np.uint8); br = np.clip(1-np.abs(D-e-.012)*22, 0, 1); f = mezcla(f, papel(R, W, H, "#e6e2d5", .12, False), hu); viva = max(.0, 1-T_/1.4)
    f = np.clip(f*(1-.75*br[..., None]*(1-viva*.6))+br[..., None]*viva*np.array([40, 150, 255], np.float32), 0, 255).astype(np.uint8); return fin(R, f, s, i)
@escena
def rollo(R, s, i, k):
    """Rollo de papel dibujado a línea que gira sin fin; en cada hoja va una publicación distinta."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); z = U*(.6 if V else .52); x, y = W/2-z*.1, H*(.42 if V else .5); lw = max(3, int(z*.016)); K = hx("#7a2a1c"); w, h = int(z*.62), int(z*.62); av = g*z*.022; hoja = np.full((h, w, 3), (232, 240, 242), np.uint8)
    for b in range(-1, 3):
        yy = int(((b*z*.46+av) % (z*1.38))-z*.4); r = int(av//(z*.46))-b; co = ["#f3a3b0", "#f2d66a", "#9fd0ea", "#b9dfa4"][(r+b) % 4 if r+b >= 0 else 0]; cv2.rectangle(hoja, (int(w*.14), yy), (int(w*.86), yy+int(z*.3)), hx(co), -1); cv2.circle(hoja, (int(w*.5), yy+int(z*.15)), int(z*.06), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(hoja, (int(w*.2), yy+int(z*.36)), int(z*.018), K, lw//2, cv2.LINE_AA); cv2.line(hoja, (int(w*.3), yy+int(z*.36)), (int(w*.62), yy+int(z*.36)), K, lw//2, cv2.LINE_AA); cv2.line(hoja, (0, yy-int(z*.05)), (w, yy-int(z*.05)), K, 1, cv2.LINE_AA)
    PE.blit(f, np.dstack([hoja, np.full((h, w), 255, np.uint8)]), x, y+z*.12); cv2.rectangle(f, (int(x-w/2), int(y+z*.12-h/2)), (int(x+w/2), int(y+z*.12+h/2)), K, lw)
    ry = z*.24; cv2.rectangle(f, (int(x-w/2), int(y-z*.42)), (int(x+w/2), int(y-z*.42+2*ry)), (226, 234, 238), -1); cv2.ellipse(f, (int(x+w/2), int(y-z*.42+ry)), (int(z*.1), int(ry)), 0, 0, 360, (226, 234, 238), -1, cv2.LINE_AA); cv2.ellipse(f, (int(x+w/2), int(y-z*.42+ry)), (int(z*.1), int(ry)), 0, 0, 360, K, lw, cv2.LINE_AA); cv2.ellipse(f, (int(x+w/2), int(y-z*.42+ry)), (int(z*.035), int(ry*.36)), 0, 0, 360, hx("#c98f73"), -1, cv2.LINE_AA)
    cv2.line(f, (int(x-w/2), int(y-z*.42)), (int(x+w/2), int(y-z*.42)), K, lw, cv2.LINE_AA); cv2.line(f, (int(x-w/2), int(y-z*.42)), (int(x-w/2), int(y)), K, lw, cv2.LINE_AA)
    for a in range(3): u = g*.12+a*2.1; cv2.ellipse(f, (int(x+w/2), int(y-z*.42+ry)), (int(z*.1*(.5+.15*a)), int(ry*(.5+.15*a))), 0, math.degrees(u) % 360, math.degrees(u) % 360+70, K, max(1, lw//2), cv2.LINE_AA)
    return fin(R, f, s, i, tr)
@escena
def dedo(R, s, i, k):
    """Celular ilustrado con contorno grueso en una mano gris: el pulgar desliza y en cada corte la pantalla trae otro dibujo abstracto."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); f = papel(R, W, H, "#8f9092", .5, False); h = H*(.86 if V else .96); w = h*.52 if not V else W*.74; x, y = W/2, H*.5; K = (18, 16, 16); GR = (196, 196, 200); lw = max(4, int(U*.012)); u = i/max(1, s["dur"]-1); e = io(u)
    for a in range(4): Y = y-h*.12+a*h*.13; cv2.line(f, (int(x-w*.6), int(Y)), (int(x-w*.42), int(Y+h*.01)), K, int(w*.2), cv2.LINE_AA); cv2.line(f, (int(x-w*.6), int(Y)), (int(x-w*.42), int(Y+h*.01)), GR, int(w*.2)-2*lw, cv2.LINE_AA)
    cv2.rectangle(f, (int(x-w/2), int(y-h/2)), (int(x+w/2), int(y+h/2)), K, -1); sw, sh = int(w*.86), int(h*.8); S = np.zeros((sh*2, sw, 3), np.uint8); pal = ["#1f8a7e", "#cfe03a", "#4fd0bd", "#155a63", "#a8c92c"]
    for b, y0 in ((j, sh), (j+1, 0)):
        r = random.Random(b*7+1); Z = np.full((sh, sw, 3), hx(pal[b % 5]), np.uint8)
        for a in range(5):
            P = [(r.uniform(-.2, 1.2)*sw, r.uniform(-.1, 1.1)*sh) for _ in range(3)]; t = r.random(); cv2.fillPoly(Z, [np.int32(P)], hx(pal[(b+a+1) % 5]), cv2.LINE_AA) if t < .6 else cv2.circle(Z, tuple(map(int, P[0])), int(sw*r.uniform(.15, .4)), hx(pal[(b+a+1) % 5]), -1, cv2.LINE_AA); cv2.polylines(Z, [np.int32(P)], True, K, lw//2+1, cv2.LINE_AA) if t < .6 else cv2.circle(Z, tuple(map(int, P[0])), int(sw*r.uniform(.15, .4)), K, lw//2+1, cv2.LINE_AA)
        [cv2.line(Z, (int(sw*r.random()), int(sh*r.random())), (int(sw*r.random()), int(sh*r.random())), K, lw//2+1, cv2.LINE_AA) for _ in range(4)]; S[y0:y0+sh] = Z
    o = int(sh*(1-e)); f[int(y-sh/2):int(y-sh/2)+sh, int(x-sw/2):int(x-sw/2)+sw] = S[o:o+sh]
    a = (x+w*.62, y+h*.42); b = (x+w*.42, y+h*(.26-.16*e)); c = (x+w*(.2+.04*e), y+h*(.2-.24*e))
    for co, z in ((K, w*.27), (GR, w*.27-2*lw)): cv2.line(f, tuple(map(int, a)), tuple(map(int, b)), co, int(z*1.25), cv2.LINE_AA); cv2.line(f, tuple(map(int, b)), tuple(map(int, c)), co, int(z), cv2.LINE_AA)
    cv2.ellipse(f, (int(c[0]-w*.02), int(c[1]-w*.02)), (int(w*.07), int(w*.045)), -50, 0, 360, (225, 225, 228), -1, cv2.LINE_AA); cv2.ellipse(f, (int(c[0]-w*.02), int(c[1]-w*.02)), (int(w*.07), int(w*.045)), -50, 0, 360, K, lw//2, cv2.LINE_AA); return fin(R, f, s, i)

# ───────── espacios y mecanismos ─────────
@escena
def caida(R, s, i, k):
    """Caída en gris: espacio de rectángulos desenfocados a varias profundidades; una figurita cae girando, con líneas finas y coordenadas que la siguen."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = limpio(W, H, "#949394"); r = random.Random(4); col = p.get("color", "#6b4fae"); T_ = g/R.fps
    for z in (0, 1, 2):
        c = f.copy()
        for b in range(5): w, h = U*r.uniform(.1, .5)*(1+z*.5), U*r.uniform(.08, .5)*(1+z*.4); x, y = W*r.uniform(-.05, 1.05), (H*r.uniform(-.3, 1.4)-g*U*.004*(1+z)) % (H*1.5)-H*.2; v = r.choice((66, 100, 128, 176, 190)); cv2.rectangle(c, (int(x-w/2), int(y-h/2)), (int(x+w/2), int(y+h/2)), (v, v-1, v), -1)
        f = cv2.addWeighted(desenfoca(c, U*(.008+.012*z)), .62, f, .38, 0)
    x, y = W*(.52-.03*q), H*((.22 if not V else .3)+.3*q); an = g*9; h = U*(.13-.03*q); m = np.zeros((int(h*3), int(h*3), 3), np.uint8); monito(m, h*1.5, h*1.75, h*1.6, "#ffffff", 2, g*2, "#ffffff"); c = np.dstack([np.full_like(m, 26), m[..., 0]]); o = f.copy(); pt = np.int32([(W*(.52+.13*math.sin(v*4)), H*(.1+v*.7)) for v in np.linspace(0, q+.05, 30)])
    for a in range(0, len(pt)-1, 2): cv2.line(o, tuple(map(int, pt[a])), tuple(map(int, pt[a+1])), hx(col), max(1, U//500), cv2.LINE_AA)
    cv2.line(o, (0, int(y)), (W, int(y)), hx(col), 1); cv2.line(o, (int(x), 0), (int(x), H), hx(col), 1); cv2.rectangle(o, (int(x-h), int(y-h)), (int(x+h), int(y+h)), hx(col), max(1, U//500), cv2.LINE_AA); f = cv2.addWeighted(o, .8, f, .2, 0); PE.blit(f, rota(c, an), x, y); PE.blit(f, TX(f"x:{int(x)} y:{int(y)}", U*.024, "maquina", col), x+h*1.15, y-h*.8, 1, 1, "l"); PE.blit(f, TX(f"v:{9.8*T_:.1f} m/s", U*.024, "maquina", col), x+h*1.15, y-h*.5, 1, 1, "l"); return fin(R, f, s, i)
@escena
def rastreo(R, s, i, k):
    """Flor que cae y se deshoja sobre azul saturado: cuadros de rastreo cian con equis siguen cada pétalo y lo muestran con contorno duro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); d = p.get("duo") or ["#0a3f63", "#b3202f"]; f = papel(R, W, H, d[0], .55, False); C = hx(p.get("color", "#39c6e6")); cx, cy = W*(.5 if V else .56), H*(.36+.2*q); z = U*.2; o = np.zeros((H, W, 3), np.uint8); A = np.zeros((H, W), np.uint8); r = random.Random(5); B = []
    tallo = np.int32([(cx+z*.2*math.sin(v*2)+v*z*2.2, cy-v*z*1.7) for v in np.linspace(0, 1, 20)]); cv2.polylines(o, [tallo], False, (40, 92, 70), int(z*.13), cv2.LINE_AA); cv2.polylines(A, [tallo], False, 255, int(z*.13), cv2.LINE_AA)
    for a in ((.45, 60), (.75, -40)): px, py = tallo[int(a[0]*19)]; cv2.ellipse(o, (int(px+z*.4), int(py+z*.1)), (int(z*.55), int(z*.24)), a[1], 0, 360, (52, 120, 88), -1, cv2.LINE_AA); cv2.ellipse(A, (int(px+z*.4), int(py+z*.1)), (int(z*.55), int(z*.24)), a[1], 0, 360, 255, -1, cv2.LINE_AA)
    for a in range(11):
        t = max(0, q*1.25-a*.085); u = a*.62+.3; su = t > 0 and a % 2 == 0; x = cx+math.cos(u)*z*.42+(math.sin(t*7+a)*z*.7 if su else 0)-(t*z*1.1*(1 if a % 4 else -1) if su else 0); y = cy+math.sin(u)*z*.42+(t*t*H*.9 if su else 0); an = math.degrees(u)+(t*220 if su else 0); co = tuple(int(v*(.65+.07*(a % 6))) for v in hx(d[1])); cv2.ellipse(o, (int(x), int(y)), (int(z*.5), int(z*.33)), an, 0, 360, co, -1, cv2.LINE_AA); cv2.ellipse(o, (int(x), int(y)), (int(z*.36), int(z*.12)), an, 0, 360, tuple(min(255, int(v*1.4)+18) for v in co), -1, cv2.LINE_AA); cv2.ellipse(A, (int(x), int(y)), (int(z*.5), int(z*.33)), an, 0, 360, 255, -1, cv2.LINE_AA); su and B.append((x, y, z*.62)) or (a in (1, 5) and B.append((x, y, z*.62)))
    f = mezcla(f, cv2.convertScaleAbs(cv2.GaussianBlur(o, (0, 0), 1.2), alpha=1.25), A)
    for x, y, w in B:
        x0, y0, x1, y1 = [int(v) for v in (max(0, x-w), max(0, y-w*.7), min(W, x+w), min(H, y+w*.7))]
        if x1-x0 > 8 and y1-y0 > 8: e = cv2.Canny(f[y0:y1, x0:x1], 40, 120); f[y0:y1, x0:x1][e > 0] = C; cv2.rectangle(f, (x0, y0), (x1, y1), C, max(1, U//420), cv2.LINE_AA); cv2.line(f, (x0, y0), (x1, y1), C, 1, cv2.LINE_AA); cv2.line(f, (x0, y1), (x1, y0), C, 1, cv2.LINE_AA); PE.blit(f, TX(f"pétalo {int(x) % 97:02d}", U*.02, "maquina", p.get("color", "#39c6e6")), x0, y0-U*.014, 1, 1, "l")
    return fin(R, f, s, i)
@escena
def falla_cinta(R, s, i, k):
    """Falla de cinta en rojo-naranja: barridos quemados de 1 cuadro, una línea quebrada roja sobre negro y brasas que se apagan. El modo sale de lo que duró cada corte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); du = s["dur"]; r = np.random.default_rng(j*13+i//2+3); md = (p.get("modos") or {}).get(str(j)) or ("brasas" if du > 12 else "linea" if du >= 4 else ("barrido", "negro", "bandas", "quemado")[j % 4])
    if md == "negro": f = np.zeros((H, W, 3), np.uint8); f[:] = (4, 3, 12)
    elif md == "brasas":
        f = np.zeros((H//8, W//8, 3), np.float32); yy, xx = np.mgrid[0:H//8, 0:W//8].astype(np.float32)
        for a in range(5): x, y, z = W/8*(.1+.22*a+.01*g), H/8*(.75+.12*math.sin(a*2)), min(W, H)/8*(.24+.06*(a % 3)); f += np.exp(-((xx-x)**2+(yy-y)**2)/(z*z))[..., None]*np.float32([14, 26, 150])*(1-.65*i/du)*(.8+.2*math.sin(g*.7+a))
        f = cv2.resize(np.clip(f, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    elif md == "linea":
        f = np.zeros((H, W, 3), np.uint8); f[:] = (6, 4, 16); P = [(x*W/26, H*(.42-.2*math.sin(x*.55)+r.uniform(-.05, .05)*1)) for x in range(27)]; P = np.int32([(x, y-(.12*H if 6 < a < 9 else 0)+(.2*H if 15 < a < 18 else 0)) for a, (x, y) in enumerate(P)]); c = np.zeros_like(f); cv2.polylines(c, [P], False, (40, 60, 255), int(U*.012), cv2.LINE_AA); f = cv2.add(cv2.add(f, cv2.convertScaleAbs(desenfoca(c, U*.03), alpha=1.6)), c); [cv2.rectangle(f, (int(W*x), int(H*.8)), (int(W*(x+.16)), H), (50, 60, 190), -1) for x in (.12, .45, .74)]; f = np.roll(f, int(r.integers(-9, 9)), 1)
    else:
        a = r.random((max(6, H//(U//60)), 6)).astype(np.float32); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR if md != "bandas" else cv2.INTER_NEAREST); b = cv2.resize(r.random((1, W//max(3, U//110))).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); v = np.clip(a*(1.25 if md == "quemado" else .95)+(b*.35 if md == "bandas" else 0)+(.35 if md == "quemado" else 0), 0, 1); f = PE.grade(cv2.merge([(v*255).astype(np.uint8)]*3), {"stops": [(0, "#120203"), (.35, "#a30f10"), (.6, "#ff5a22"), (.8, "#ffc27a"), (1, "#fff3e4")], "mix": 1}); f = PE.dir_blur(f, W*.12, 0)
    return fin(R, f, s, i, "")
@escena
def tunel(R, s, i, k):
    """Vuelo por un túnel de engranes de alambre cian sobre negro; hojas y fotos sueltas dan tumbos, una fuga de luz rosada cruza y al final una foto se endereza."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.zeros((H, W, 3), np.uint8); f[:] = (26, 18, 9); cx, cy = W/2, H/2; r = random.Random(3); o = np.zeros_like(f); ro = math.radians(150*q); Z = []
    for a in range(16): z = ((a/16*5-g*.075) % 5)+.18; Z.append((z, a))
    for z, a in sorted(Z, reverse=True):
        u = a*2.4+ro; d = U*.62; x, y = cx+math.cos(u)*d/z*.9, cy+math.sin(u)*d/z*.9; R0 = U*(.3+.12*(a % 3))/z; L = min(1, 1.5/(z+.4)); co = tuple(int(v*L) for v in hx(("#3fb5b8", "#7fe3e2", "#2a8c96")[a % 3]))
        if R0 > U*2.2 or not (-R0 < x < W+R0 and -R0 < y < H+R0): continue
        t = max(1, int(R0*.035)); sq = .45+.5*abs(math.cos(a+g*.02)); rot = a*40+g*3; cv2.ellipse(o, (int(x), int(y)), (int(R0), int(R0*sq)), rot % 360, 0, 360, co, t, cv2.LINE_AA); cv2.ellipse(o, (int(x), int(y)), (int(R0*.72), int(R0*.72*sq)), rot % 360, 0, 360, co, max(1, t//2), cv2.LINE_AA); cv2.ellipse(o, (int(x), int(y)), (int(R0*.2), int(R0*.2*sq)), rot % 360, 0, 360, co, max(1, t//2), cv2.LINE_AA)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); PT = lambda e, v: (int(x+R0*e*math.cos(v)*ca-R0*e*sq*math.sin(v)*sa), int(y+R0*e*math.cos(v)*sa+R0*e*sq*math.sin(v)*ca))
        for b in range(12): v = b*math.pi/6+g*.05; cv2.line(o, PT(.2, v), PT(.72, v), co, max(1, t//2), cv2.LINE_AA); cv2.line(o, PT(1, v), PT(1.13, v+.04), co, t*2, cv2.LINE_AA)
    f = cv2.add(f, o); f = cv2.add(f, desenfoca(o, U*.012)); f = PE.zoom_blur(f, .1, 5)
    for a in range(5):                                                                    # papeles y fotos que dan tumbos
        z = ((a/5*3-g*.09) % 3)+.35; u = a*1.9+ro*1.3; x, y = cx+math.cos(u)*U*.34/z, cy+math.sin(u)*U*.3/z; w = U*.2/z
        if w > U*.9: continue
        im = foto(R, elige(M, a), 0, 160, 110) if a % 2 else np.full((110, 80, 3), 232, np.uint8); im = cv2.resize(im, (max(6, int(w*(.35+.6*abs(math.cos(g*.13+a))))), max(6, int(w*.7)))); c = rota(np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), g*7+a*50); c[..., :3] = cv2.blur(c[..., :3], (max(1, int(w*.08)),)*2); PE.blit(f, c, x, y, .85)
    e = max(0, 1-abs(q-.52)/.3)
    if e: 
        def mk(): yy, xx = np.mgrid[0:H//8, 0:W//8].astype(np.float32); d = ((xx-W/16)/(W/16))**2+((yy-H/14)/(H/16))**2; return cv2.resize(np.clip(np.exp(-d*2.4)[..., None]*np.float32([245, 175, 235]), 0, 255).astype(np.uint8), (W, H))
        f = cv2.add(f, cv2.convertScaleAbs(cache(("fuga", W, H), mk), alpha=.95*e))
    if q > .7 and p.get("foto_final", True): e = expo((q-.7)/.3); w = W*(.2+.62*e) if not V else W*(.3+.6*e); im = trata(foto(R, elige(M, p.get("mf", 0)), g/R.fps, w, w*.6), "bn"); PE.blit(f, tarjeta(im, 0, rz=(1-e)*-70+10), W/2, H/2, min(1, e*1.6))
    return fin(R, f, s, i)
@escena
def explota(R, s, i, k):
    """La palabra se deshace en letras blancas luminosas y chispas que orbitan y salen volando hacia la cámara, sobre la toma."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); f = cv2.convertScaleAbs(f, alpha=.8); a0 = p.get("t0", .35); o = np.zeros_like(f); T_ = g/R.fps; t = "".join(X).replace(" ", "")*2; r = random.Random(2); e = max(0, (T_-a0)/(n/R.fps-a0)); cy = H*p.get("cy", .6)
    if e <= 0: return fin(R, f, s, i, tr)
    for b in range(110): u = r.uniform(0, 6.28)+e*3*r.uniform(.4, 1.4); d = U*(.05+e**1.3*r.uniform(.15, 1.1)); x, y = W/2+math.cos(u)*d, cy+math.sin(u)*d*.7; cv2.circle(o, (int(x), int(y)), max(1, int(U*r.uniform(.001, .006)*(1+2*e))), (255, 250, 240), -1, cv2.LINE_AA)
    f = cv2.add(cv2.add(f, desenfoca(o, U*.012)), o)
    for b, c in enumerate(t[:34]):
        u = b*2.399+e*2.6; z = r.uniform(.5, 1.6); d = U*(.04+.62*e**1.4*z); px = U*.09*z*(1+2.6*e*e*z); x, y = W/2+math.cos(u)*d, cy+math.sin(u)*d*.75; im = TX(c, U*.12, "negra", "#ffffff", halo=.03); PE.blit(f, rota(im, math.degrees(u)*e*1.4+b*20*e), x, y, max(.2, 1-.5*e*z), px/(U*.12))
    return fin(R, f, s, i, tr)
@escena
def neon(R, s, i, k):
    """Palabra de neón blanco traslúcido curvada como lente sobre la toma; entra estirada fuera de cuadro y se encoge."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); t = X[0] if X else ""; px = int(U*p.get("px", .24)); r = TX(t, px, "fina" if not p.get("est") else p["est"], "#eef6ff", halo=.07, hcol="#bfe0ff"); mw = W*.86
    if r.shape[1]*.93 > mw: px = int(px*mw/(r.shape[1]*.93)); r = TX(t, px, p.get("est", "fina"), "#eef6ff", halo=.07, hcol="#bfe0ff")
    r = curva(r, .07); e = expo((g+1)/5); z = 1+2.2*(1-e)-.05*q; h = r.copy(); h[..., 3] = cv2.convertScaleAbs(h[..., 3], alpha=.82); G_ = np.zeros_like(f); PE.blit(G_, h, W/2, H*.5, 1, z); f = cv2.add(cv2.convertScaleAbs(f, alpha=.88), cv2.convertScaleAbs(desenfoca(G_, U*.022), alpha=.8)); PE.blit(f, h, W/2, H*.5, 1, z)
    if e < .8: f = PE.dir_blur(f, U*.12*(1-e), 0)
    return fin(R, f, s, i, tr)
SHOTS.update({"mmb_piramide": piramide, "mmb_laberinto": laberinto, "mmb_silueta_lluvia": silueta_lluvia, "mmb_silueta_sombrero": silueta_sombrero, "mmb_perfiles_pixel": perfiles_pixel, "mmb_quema": quema, "mmb_rollo": rollo, "mmb_dedo": dedo, "mmb_caida": caida, "mmb_rastreo": rastreo, "mmb_falla_cinta": falla_cinta, "mmb_tunel": tunel, "mmb_explota": explota, "mmb_neon": neon})

# ───────── retículas de retratos, placas y coincidencias ─────────
@escena
def retratos(R, s, i, k):
    """Retícula de retratos con el mismo encuadre sobre negro. p.modo: recorre (la cámara la barre de derecha a izquierda), centro (empuja a la celda
    central, única en color; las vecinas se apagan y desenfocan), fija; p.cambia: celdas que saltan a detalles; p.mitad: sólo ocupa un lado."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = papel(R, W, H, "#0c0c0f", .5, False); G = gente(M); md = p.get("modo", "recorre"); c, r = (5, 3) if not V else (3, 5); cw, ch = (W*.222, H*.345) if not V else (W*.345, H*.17); q2 = g/max(1, n); z = 1.; x0 = 0.; e = 0
    if md == "recorre":
        x0 = W*(p.get("x0", .62)-p.get("vel", 1.15)*q2); c = c+3 if not V else c+2
        if p.get("saltos") and not V:                                                      # [segundo, x inicial, x final]: deriva y brinca con látigo
            Z = p["saltos"]; a = max(b for b in range(len(Z)) if Z[b][0] <= g/R.fps); f1 = Z[a+1][0] if a+1 < len(Z) else n/R.fps; u = cl((g/R.fps-Z[a][0])/(f1-Z[a][0])); x0 = W*(Z[a][1]+(Z[a][2]-Z[a][1])*u)
            if a: e_ = expo((g/R.fps-Z[a][0])*R.fps/9); x0 = W*Z[a-1][2]*(1-e_)+x0*e_
    if md == "centro": e = io(cl((g/R.fps-p.get("t0", .9))/.7)); z = 1+.55*e*(1 if not V else .7)
    if md == "borrosa": x0 = W*.5*(1-2*q2)
    if V and md == "recorre": r = 4
    R0 = random.Random(7); aj = (g/R.fps*(p.get("cambio_s") or 0))
    for a in range(c*r):
        x, y = a % c, a//c; cx, cy = W/2+((x-(c-1)/2)*cw+x0)*z, H*(.57 if V and md == "recorre" else .5)+((y-(r-1)/2)*ch)*z; w, h = cw*z*.965, ch*z*.955; hue = p.get("huecos", md == "recorre") and random.Random(a*5+1).random() < .22
        if hue or cx+w/2 < 0 or cx-w/2 > W or cy+h/2 < 0 or cy-h/2 > H: continue
        ce = x == c//2 and y == r//2; det = p.get("cambia") and not ce and abs(x-c//2) <= 1 and y == r//2 or p.get("cambia") and ce
        if p.get("vuelven") is not None and g < 2+(a*7 % (c*r))*p["vuelven"]: continue
        if det: im = placa(R, int(w), int(h), a+g//5, .5)
        else:
            m = G[(a*3+a//c) % len(G)] if not ce else G[0]; im = toma_cabeza(R, {**m, "in": m.get("in", .4)*(1-.3*(a % 3))}, 0, int(w), int(h), .5, .42, .42); im = cv2.convertScaleAbs(im, alpha=1. if md != "centro" or ce else 1-.62*e)
            if md == "centro" and not ce: im = desenfoca(cv2.addWeighted(im, 1-.7*e, trata(im, "bn"), .7*e, 0), U*.008*e)
            elif p.get("azul", True) and not ce: im = PE.grade(im, {"stops": [(0, "#05070f"), (.5, "#44556f"), (1, "#e6e3df")], "mix": .45})
        PE.blit(f, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), cx, cy)
    if md == "borrosa": f = PE.dir_blur(f, U*.12, 0)
    return fin(R, f, s, i)
def placa(R, w, h, n, z=1.):
    """Esquina de una placa grabada con número grande sobre fieltro negro: gira y cambia de esquina con n."""
    def mk():
        r = random.Random(n*17+3); f = np.full((h, w, 3), (20, 18, 18), np.uint8); g = np.random.default_rng(n).normal(0, 5, (h//2+1, w//2+1)).astype(np.float32); f = np.clip(f+cv2.resize(g, (w, h))[..., None], 0, 255).astype(np.uint8); S = min(w, h*1.6)*.8; a = r.choice(((0, 0), (1, 0), (0, 1), (1, 1))); col = np.array(((150, 188, 200), (120, 170, 196), (176, 190, 188))[n % 3], np.float32); x0, y0 = int(w*(.3 if not a[0] else -.5)), int(h*(.26 if not a[1] else -.62)); x1, y1 = x0+int(w*1.2), y0+int(h*1.32)
        P = np.full((y1-y0, x1-x0, 3), 1, np.float32)*col*np.linspace(1.08, .82, x1-x0, dtype=np.float32)[None, :, None]; P += np.random.default_rng(n+5).normal(0, 6, (y1-y0, 1)).astype(np.float32)[..., None]; P = np.clip(P, 0, 255).astype(np.uint8); K = (44, 52, 50); t = max(1, int(S*.006)); hh, ww = P.shape[:2]
        for b in (.03, .045, .09): cv2.rectangle(P, (int(S*b), int(S*b)), (int(ww-S*b), int(hh-S*b)), K, t, cv2.LINE_AA)
        for b in range(0, ww, max(4, int(S*.022))): cv2.line(P, (b, int(S*.05)), (b+int(S*.02), int(S*.085)), K, 1, cv2.LINE_AA); cv2.line(P, (b, int(hh-S*.05)), (b+int(S*.02), int(hh-S*.085)), K, 1, cv2.LINE_AA)
        t_ = ("82", "207", "206", "Pb", "4.55", "238", "235", "1953")[n % 8]; px = int(S*.3); q = TX(t_, px, "serifb", "#2b3330"); X_ = S*.14+q.shape[1]/2 if not a[0] else ww-S*.14-q.shape[1]/2; Y_ = S*.27 if not a[1] else hh-S*.27; PE.blit(P, q, X_, Y_)
        for b in range(5): y = Y_+(S*(.2+.055*b) if not a[1] else -S*(.2+.055*b)); cv2.line(P, (int(X_-S*.12), int(y)), (int(X_+S*.34 if not a[0] else X_+S*.12), int(y)), K, max(1, t//2), cv2.LINE_AA)
        PE.blit(P, TX(("PLOMO", "MUESTRA", "ISÓTOPO", "PESO ATÓMICO")[n % 4]+f"  {n*7919 % 99999:05d}", S*.055, "serifb", "#2b3330"), X_, Y_-S*.16 if not a[1] else Y_+S*.15); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1); s_ = np.zeros((h, w), np.uint8); cv2.rectangle(s_, (x0+t*3, y0+t*4), (x1+t*3, y1+t*4), 120, -1); s_ = cv2.GaussianBlur(s_, (0, 0), max(1, S*.012)); f = (f*(1-s_[..., None]/255.)).astype(np.uint8); f[Y0:Y1, X0:X1] = P[Y0-y0:Y1-y0, X0-x0:X1-x0]; return f
    return cache(("placa", w, h, n), mk)
@escena
def placas(R, s, i, k):
    """Ráfaga de esquinas de placas grabadas: el número brinca de esquina a esquina en cada corte de 2–6 cuadros."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = placa(R, W, H, s.get("j", 0)+p.get("j0", 0)); z = 1.03+.02*i/max(1, s["dur"]); return fin(R, cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H)), s, i)
CIRC = ["volante", "faro", "llanta", "medidor", "tapon", "helice", "rueda", "diatomea", "huracan", "planeta", "soldadura", "celula", "polen", "iris", "nucleo"]
@escena
def circulos(R, s, i, k):
    """Coincidencia circular: en cada corte otro objeto redondo, siempre en el mismo centro y del mismo tamaño. p.lista elige cuáles."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); T_ = (p.get("lista") or CIRC[:7]); t = T_[j % len(T_)]; Rr = int(U*p.get("r", .4)*(1+.05*i/max(1, s["dur"]))); f = redondo(W, H, U, Rr, t, i, g); f = pantalla_grano(f); return fin(R, f, s, i)
def pantalla_grano(f): H, W = f.shape[:2]; return cv2.addWeighted(f, .94, desenfoca(f, min(H, W)*.012), .12, 0)
def redondo(W, H, U, R0, t, i, g):
    c = (W//2, H//2); r = random.Random(t); yy, xx = np.mgrid[0:H//4, 0:W//4].astype(np.float32); d = np.sqrt((xx-W/8)**2+(yy-H/8)**2)/(R0/4); an = np.arctan2(yy-H/8, xx-W/8)
    def bg(a, b): v = np.clip(d/2.6, 0, 1)[..., None]; return cv2.resize(np.clip(np.float32(hx(a))*(1-v)+np.float32(hx(b))*v, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    C = lambda z, co, w=-1: cv2.circle(f, c, max(1, int(R0*z)), hx(co), w if w < 0 else max(1, int(R0*w)), cv2.LINE_AA); PT = lambda z, a: (int(c[0]+R0*z*math.cos(a)), int(c[1]+R0*z*math.sin(a))); LN = lambda a, z0, z1, co, w: cv2.line(f, PT(z0, a), PT(z1, a), hx(co), max(1, int(R0*w)), cv2.LINE_AA)
    if t == "volante": f = bg("#5b4a3a", "#120d0a"); C(1, "#1a1614", .13); C(1, "#4a423c", .03); [LN(a, .16, .95, "#c9ccd1", .09) for a in (.3, math.pi-.3, math.pi/2)]; C(.24, "#2a2523"); C(.2, "#b23028"); C(.2, "#e0d6c4", .02)
    elif t == "faro": f = bg("#4a6e8e", "#0f2030"); C(1.03, "#dfe4e8", .1); C(.95, "#f6efd0"); [LN(a*math.pi/16, .1, .94, "#d8cfa6", .012) for a in range(32)]; C(.4, "#fffbe6"); C(.16, "#ffffff")
    elif t in ("llanta", "rueda"): f = bg("#6d6a66", "#1d1b1a"); C(1.08, "#141414"); C(.98, "#26262a", .06); C(.66, "#e9e6dd" if t == "llanta" else "#a63a2e"); C(.6, "#a8adb3"); [LN(a*2*math.pi/10+.1*i, .14, .58, "#5a6068", .05) for a in range(10)]; C(.16, "#d6dade"); [cv2.circle(f, PT(.3, a*2*math.pi/5+.1*i), int(R0*.035), (60, 60, 64), -1, cv2.LINE_AA) for a in range(5)]
    elif t == "medidor":
        f = bg("#2a2a2e", "#08080a"); C(1.03, "#c9ccd1", .07); C(.98, "#f2eee0"); [LN(math.radians(135+a*9), .84 if a % 5 else .76, .93, "#1b1b1e", .014 if a % 5 else .028) for a in range(31)]; [PE.blit(f, TX(str(a*20), R0*.13, "sans", "#1b1b1e"), *PT(.6, math.radians(135+a*45))) for a in range(7)]; LN(math.radians(150+30*i), 0, .78, "#d8161c", .03); C(.09, "#1b1b1e"); PE.blit(f, TX("PLOMO", R0*.1, "sans", "#1b1b1e"), c[0], c[1]+R0*.36)
    elif t == "tapon": f = bg("#8a2620", "#2c0c0a"); C(1.02, "#d9dde1"); C(.92, "#a8adb3", .03); [LN(a*math.pi/20, .92, 1.03, "#7f858c", .03) for a in range(40)]; C(.6, "#c4c9ce"); cv2.rectangle(f, (int(c[0]-R0*.75), int(c[1]-R0*.12)), (int(c[0]+R0*.75), int(c[1]+R0*.12)), (240, 242, 244), -1); PE.blit(f, TX("GASOLINA", R0*.17, "sans", "#2a2a2e"), c[0], c[1])
    elif t == "helice": f = bg("#a9c3d6", "#44637c"); [cv2.ellipse(f, PT(.5, a*2*math.pi/3+i*.5), (int(R0*.52), int(R0*.13)), math.degrees(a*2*math.pi/3+i*.5), 0, 360, (50, 46, 44), -1, cv2.LINE_AA) for a in range(3)]; C(.2, "#b23028"); C(.1, "#e6e2da"); C(1.0, "#ffffff", .008)
    elif t == "diatomea": f = bg("#12456e", "#03101f"); [cv2.line(f, (r.randrange(W), r.randrange(H)), (r.randrange(W), r.randrange(H)), hx(r.choice(("#4a9ad6", "#c98a3a", "#2a6aa0"))), max(1, int(R0*r.uniform(.01, .05))), cv2.LINE_AA) for _ in range(26)]; f = cv2.convertScaleAbs(desenfoca(f, U*.004), alpha=.8); C(.98, "#05182c"); C(1, "#7fd0ff", .035); C(.82, "#3f92cc", .015); [LN(a*math.pi/24, .4, .8, "#2f7ab0", .008) for a in range(48)]; C(.36, "#e8b36a", .04); C(.2, "#f6e2b8")
    elif t == "huracan": v = np.sin(an*3+np.log(d+.05)*7+.1*i)*.5+.5; v = v*np.clip(1.4-d*.45, 0, 1)*np.clip(d*5-.35, 0, 1); f = cv2.resize(np.clip(np.float32([96, 62, 26])+v[..., None]*np.float32([150, 178, 205]), 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    elif t == "planeta": f = np.zeros((H, W, 3), np.uint8); f[:] = (12, 8, 6); PE.blit(f, objeto("globo", R0*2.25), *c); 
    elif t == "soldadura": f = bg("#1f6a46", "#0a2c1c"); [cv2.line(f, (x, 0), (x+r.randint(-60, 60), H), (90, 150, 84), max(1, U//240), cv2.LINE_AA) for x in range(0, W, U//18)]; [cv2.circle(f, (x, y), U//70, (170, 200, 205), -1, cv2.LINE_AA) for x in range(U//20, W, U//9) for y in range(U//20, H, U//9)]; C(1, "#0e3a26"); C(1, "#c8ced2", .16); C(.62, "#e9edf0"); C(.4, "#8b949b"); C(.2, "#10151a")
    elif t in ("celula", "nucleo"): f = bg("#c9dcb0" if t == "celula" else "#7fa8dc", "#7ea35a" if t == "celula" else "#2f5a9c"); [cv2.circle(f, (r.randrange(W), r.randrange(H)), int(R0*r.uniform(.03, .16)), hx(r.choice(("#a8c684", "#5e8a3f", "#dbe8c8") if t == "celula" else ("#a9c6ee", "#4d7fc4", "#dce9fa"))), max(1, U//200), cv2.LINE_AA) for _ in range(70)]; C(1, "#e9f2da" if t == "celula" else "#cfe0f6"); C(1, "#41602b" if t == "celula" else "#24457c", .04); [cv2.circle(f, PT(r.uniform(.1, .8), r.uniform(0, 6.28)), int(R0*r.uniform(.04, .11)), hx("#4f8a35" if t == "celula" else "#5b86c4"), -1, cv2.LINE_AA) for _ in range(26)]; C(.3, "#b04a3a" if t == "celula" else "#223c70"); C(.12, "#7a2a22" if t == "celula" else "#101f40")
    elif t == "polen": f = bg("#b9a9c4", "#7a6a94"); [cv2.circle(f, (r.randrange(W), r.randrange(H)), int(R0*r.uniform(.02, .09)), hx(r.choice(("#8f7fa6", "#d6c8dc", "#5e4a6e"))), max(1, U//240), cv2.LINE_AA) for _ in range(90)]; [LN(a*math.pi/14, .8, 1.08, "#6e4a1e", .06) for a in range(28)]; C(.92, "#c08a3c"); [cv2.circle(f, PT(z, a*6.283/max(1, int(z*20))+z), int(R0*.075), hx("#7a5220"), max(1, int(R0*.015)), cv2.LINE_AA) for z in (.2, .42, .64, .82) for a in range(int(z*20))]
    else: f = bg("#7c4a1e", "#1a0d06"); C(1, "#3c6a4a"); [LN(a*math.pi/50, .36, .98, r.choice(("#7fae6a", "#4c8558", "#a8c47a", "#2f5c40")), .02) for a in range(100)]; C(.38, "#050505"); cv2.circle(f, PT(.3, -2.2), int(R0*.09), (250, 250, 250), -1, cv2.LINE_AA); C(1, "#1b2a1c", .05)
    return f
ARCOS = ["amanecer", "iris", "lineas", "esfera", "puntos", "oruga"]
@escena
def arcos(R, s, i, k):
    """Coincidencia de curva: borde de planeta con sol, iris, gráfica de líneas, esfera sobre papel, mapa de puntos y tallo; el arco siempre a la misma altura."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); t = (p.get("lista") or ARCOS)[s.get("j", 0) % 6]; Rr = W*(.95 if not V else 1.3); cy = H*.44+Rr; f = np.zeros((H, W, 3), np.uint8); c = (W//2+int(U*.02*q), int(cy)); u = i/max(1, s["dur"]); C = lambda z, co, w=-1: cv2.circle(f, c, int(Rr*z), hx(co), w, cv2.LINE_AA)
    if t == "amanecer":
        C(1.004, "#3f6df0", max(2, U//90)); f = cv2.add(desenfoca(f, U*.012), desenfoca(f, U*.03)); C(1., "#ffffff", max(1, U//300)); C(.996, "#020308"); x, y = int(W*(.2+.1*u)), int(cy-math.sqrt(max(1, Rr**2-(W*(.2+.1*u)-c[0])**2))); o = np.zeros_like(f); cv2.circle(o, (x, y), int(U*.035), (150, 210, 255), -1, cv2.LINE_AA); [cv2.line(o, (x, y), (int(x+math.cos(a)*U*(.05+.05*(b % 2))), int(y+math.sin(a)*U*(.05+.05*(b % 2)))), (70, 80, 235), max(1, U//400), cv2.LINE_AA) for b, a in enumerate(np.linspace(0, 6.28, 17))]; f = cv2.add(cv2.add(f, desenfoca(o, U*.03)), cv2.add(o, desenfoca(o, U*.008)))
    elif t == "iris":
        f[:] = hx("#0b2f22"); r = random.Random(1); [cv2.line(f, (int(c[0]+Rr*1.0*math.sin(a)), int(cy-Rr*1.0*math.cos(a))), (int(c[0]+Rr*1.8*math.sin(a+r.uniform(-.02, .02))), int(cy-Rr*1.8*math.cos(a))), hx(r.choice(("#2f8a5c", "#9ed08a", "#1c5c44", "#d7e08a"))), max(1, U//110), cv2.LINE_AA) for a in np.linspace(-.9, .9, 170)]; f = desenfoca(f, U*.004); C(1.012, "#e9dc4a", max(3, U//40)); C(1., "#5a1c08"); C(.95, "#280a04"); cv2.circle(f, (int(W*.3), int(H*.3)), int(U*.05), (250, 250, 250), -1, cv2.LINE_AA); f = desenfoca(f, U*.003)
    elif t == "lineas": f[:] = hx("#ddd6da"); [C(1-a*.017, "#5a4a6e", max(1, U//360)) for a in range(17)]; cv2.line(f, (0, int(H*.44)), (W, int(H*.44)), hx("#2f9ac4"), max(1, U//240)); cv2.line(f, (int(W*.36), 0), (int(W*.36), H), hx("#2f9ac4"), max(1, U//240)); [PE.blit(f, TX(f"{1912+a} · {a*7919 % 9973:04d}", U*.026, "maquina", "#7a5a2a"), W*(.9 if not V else .82), a*U*.045) for a in range(int(H/U/.045)+1)]
    elif t == "esfera": f[:] = hx("#e9d48e"); C(1.008, "#b8922c", max(3, U//60)); C(1., "#1a1512"); cv2.line(f, (int(W*.35), 0), (int(W*.35), int(H*.45)), hx("#3a2c14"), max(1, U//400)); [cv2.circle(f, (int(W*x), int(H*.4)), int(U*.012), hx("#1a1512"), -1, cv2.LINE_AA) for x in (.44, .465)]
    elif t == "puntos":
        f[:] = hx("#efe3b8"); r = random.Random(3); P = [(c[0]+Rr*z*math.sin(a), cy-Rr*z*math.cos(a)) for a, z in ((r.uniform(-.55, .55), 1-abs(r.gauss(0, .05))) for _ in range(150))]; [cv2.circle(f, tuple(map(int, a)), max(1, int(U*r.uniform(.002, .006))), hx("#2a2015"), -1, cv2.LINE_AA) for a in P]; [cv2.line(f, tuple(map(int, P[a])), tuple(map(int, P[a+1])), hx("#8a6a3a"), 1, cv2.LINE_AA) for a in range(0, 40)]; C(1, "#5a4422", max(1, U//400)); [PE.blit(f, rota(TX(str(z), U*.04, "maquina", "#2a2015"), 90), W*x, H*y) for z, x, y in ((1912, .54, .2), (6400, .6, .55), (2500, .82, .7))]
    else: f[:] = hx("#26361f"); f = cv2.add(f, papel(R, W, H, "#0e160b", .1, False)); C(1.003, "#e9e4d6", max(3, U//50)); C(1., "#8f8878"); C(.985, "#3d382e"); P = np.int32([(W*(.52+.24*v)+U*.03*u, H*.445-abs(math.sin(v*math.pi))**.8*U*.15) for v in np.linspace(0, 1, 40)]); cv2.polylines(f, [P], False, hx("#7fbf3a"), int(U*.05), cv2.LINE_AA); cv2.polylines(f, [P-[0, int(U*.012)]], False, hx("#b9e36a"), int(U*.012), cv2.LINE_AA); f = PE.tilt_dof(f, .8, "y", .45, .4)
    return fin(R, f, s, i)

# ───────── documentos ─────────
@escena
def pagina(R, s, i, k):
    """Página de artículo limpia y propia: sello, titular, resaltador que recorre la frase clave, cuerpo de texto y foto. p.modo: normal, sube (entra desde abajo),
    desenrolla (doblez de página sobre la toma lavada), estira (salida en perspectiva magenta), caja (bloque que invierte una palabra)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); md = (p.get("modos") or {}).get(str(j)) or p.get("modo", "normal"); PW = int(U*1.35 if not V else W*.9); est = p.get("est", "sans"); T_ = g/R.fps
    def mk():
        f = np.full((int(PW*(1.35 if not V else 2.6 if p.get("tenue") else 1.6)), PW, 3), hx(p.get("papel", "#f7f7f8")), np.uint8); m = int(PW*.07); y = PW*.075; PE.blit(f, TX(p.get("sello", "GACETA CIENTÍFICA"), PW*.026, "sans", p.get("col_sello", "#2f5fd0")), m, y, 1, 1, "l"); y += PW*.075; px = PW*p.get("px", .068); B = []; Z = [] if p.get("tenue") else X or ["Titular"]; px = min([px]+[px*(PW*.86)/max(1, mide(t, int(px), est)) for t in Z])
        for t in Z: B.append((m, y, mide(t, int(px), est), px, t)); PE.blit(f, TX(t, px, est, "#1b1b20"), m, y, 1, 1, "l"); y += px*1.16
        if p.get("tenue"): y = PW*.05
        y += PW*.01; w_ = TX(p.get("tag", "Historia"), PW*.02, "sans"); cv2.rectangle(f, (m, int(y)), (int(m+PW*.12), int(y+PW*.036)), hx(p.get("col_tag", "#c8286e")), -1); PE.blit(f, w_, m+PW*.06, y+PW*.018); PE.blit(f, TX(p.get("firma", "Por la redacción · archivo"), PW*.021, "fina", "#55555c"), m+PW*.14, y+PW*.018, 1, 1, "l"); y += PW*.07; r = random.Random(3); im = None
        if p.get("foto", True) and M and M[0]: h = int(PW*.46); im = foto(R, elige(M, p.get("mf", 0)), 0, PW-2*m, h); f[int(y):int(y)+h, m:m+im.shape[1]] = im; y += h+PW*.05
        while y < f.shape[0]-m:
            x = m
            while x < PW-m-PW*.04: w = PW*r.uniform(.02, .09); cv2.rectangle(f, (int(x), int(y)), (int(min(PW-m, x+w)), int(y+PW*.0075)), (168, 166, 165) if not p.get("tenue") else (214, 212, 212), -1); x += w+PW*.011
            y += PW*.03
        return f, B
    P, B = cache(("pagina", W, H, tuple(X), est, M[0]["src"] if M and M[0] else 0, p.get("sello")), mk); P = P.copy(); rs = p.get("resalta")
    if rs is not None:                                                                       # [renglón, desde, hasta] en fracción del renglón
        rs = rs if isinstance(rs[0], list) else [rs]; tot = len(rs); e = cl((T_-p.get("t_res", .5))/p.get("du_res", .8))*tot; c = hx(p.get("color", "#d40000"))
        for b, (r_, a, z) in enumerate(rs):
            u = cl(e-b); x, y, w, px, t = B[r_ % len(B)]
            if u > 0:
                x0, x1 = int(x+w*a-px*.06), int(x+w*(a+(z-a)*u)+px*.06); S = np.s_[int(y-px*.5):int(y+px*.52), x0:x1]
                if md == "caja" or p.get("invierte"): P[S] = 255-P[S]
                else: P[S] = cv2.multiply(P[S], np.full_like(P[S], c), scale=1/255)
    f = papel(R, W, H, p.get("fondo_", "#e9e9eb"), .16, False); z = p.get("z", [1., 1.06]); zz = z[0]+(z[1]-z[0])*q; dy = 0.; yb = p.get("y", .5)
    if md == "sube": dy = (1-expo((g+1)/16))*H*.6
    if md == "chica": zz = .62
    cy = H*yb+(P.shape[0]*zz*.5-H*yb*.86 if p.get("arriba", True) else 0)+dy-p.get("desliza", 0)*q*H; A = np.dstack([P, np.full(P.shape[:2], 255, np.uint8)])
    if md == "desenrolla":
        f = cv2.addWeighted(toma(R, elige(M, 1), g/R.fps, W, H, 1.05), .35, np.full((H, W, 3), 246, np.uint8), .65, 0); u = min(1, (i+2)/6); h = int(A.shape[0]*u); A = A[:h].copy(); b = max(4, int(h*.12)); sh = np.linspace(1, .55, b, dtype=np.float32)[:, None, None]; A[-b:, :, :3] = (A[-b:, :, :3]*sh).astype(np.uint8); A = curva(A, -.03); zz = .6; cy = H*.12+A.shape[0]*zz/2
    PE.blit(f, np.dstack([np.zeros_like(A[..., :3]), cv2.blur(A[..., 3], (int(U*.05),)*2)]), W/2+U*.008, cy+U*.016, .3, zz); PE.blit(f, A, W/2, cy, 1, zz)
    if md == "estira":
        u = (i+1)/max(1, s["dur"]); Q = np.float32([[-W*.1, -H*.3], [W*1.1, -H*.3], [W*(.8-.1*u), H*1.02], [W*(.2+.1*u), H*1.02]]); B_ = cv2.warpPerspective(f, cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), Q), (W, H), borderValue=(190, 186, 192)); f = PE.dir_blur(cv2.addWeighted(B_, .55, np.full_like(B_, (222, 120, 236)), .45, 0), H*.14, 90)
    if p.get("dof", True) and md == "normal": f = PE.tilt_dof(f, .7, "y", yb*.8, .5)
    if p.get("rayas"): f[::max(3, H//240)] = cv2.convertScaleAbs(f[::max(3, H//240)], alpha=.93)
    return fin(R, f, s, i)
@escena
def papel_maquina(R, s, i, k):
    """Papel verdoso con renglones enormes de máquina cortados por los bordes: arriba y abajo desenfocados; en los del centro se teclean las palabras que faltan."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = papel(R, W, H, "#c2cbb4", .3); N = len(X); px = int(min(U*(.135 if not V else .1), *(W*.93*100/mide(t, 100, "maquina") for t in X[1:-1]))); lh = px*1.75; ce = (N-1)/2; y0 = H/2-ce*lh; B = f.copy(); T_ = g/R.fps; x0 = -px*.6-q*px*.4; tot = sum(len(t) for t in X[1:-1]) or 1; c = 0; v = T_/(n/R.fps*.8)*tot
    for a in (-1, 0, N-1, N): t = (X[a % N]+" "+X[(a+1) % N])*2; PE.blit(B, TX(t[(a % 3)*2:], px, "maquina", "#30342c"), x0-px*(a % 2), y0+a*lh, .8, 1, "l")
    f = desenfoca(B, U*.009)
    for a in range(1, N-1):
        r = X[a]; w = mide(r, px, "maquina"); xi = min(W*.06, W/2-w/2); k0 = c+len(r)*.0; fi = r.split(" "); ox = 0
        for b, t in enumerate(fi):
            ww = mide(t+" ", px, "maquina"); falta = b % 2 == 1 or b >= len(fi)-1; vis = t if not falta else t[:max(0, int(v-c))]; c += len(t) if falta else 0
            if vis: PE.blit(f, TX(vis, px, "maquina", "#15170f" if falta else "#23261d"), xi+ox-q*px*.4, y0+a*lh, 1, 1, "l")
            ox += ww
    return fin(R, f, s, i)

# ───────── gráficas y otros ─────────
@escena
def grafica_sube(R, s, i, k):
    """p.modo vertical: titular con miniatura y curva verde que va de plana a vertical con eje de meses en mono; p.modo area: área amarilla que cae, filmada de lado en pantalla azul con cintillo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); md = p.get("modo", "vertical"); e = io(cl(q*1.15)); x0, x1 = (W*.2, W*.82) if not V else (W*.1, W*.9); y1 = H*(.86 if not V else .68); hh = H*(.55 if not V else .3); N = 90; v = np.linspace(0, 1, N)
    if md == "vertical":
        f = papel(R, W, H, "#e6e6e9", .22, False); y = y1-hh*(.04+.96*v**6.5); K = max(2, int(N*e)); P = np.int32(np.stack([x0+(x1-x0)*v, y], 1))[:K]; cv2.line(f, (int(x0), int(y1+U*.03)), (int(x1), int(y1+U*.03)), (90, 90, 94), 1); G_ = np.zeros_like(f); co = hx(p.get("color", "#1f9d57")); cv2.polylines(f, [P+[0, int(U*.01)]], False, (200, 214, 200), int(U*.012), cv2.LINE_AA); cv2.polylines(f, [P], False, co, int(U*.0085), cv2.LINE_AA); cv2.circle(f, tuple(map(int, P[-1])), int(U*.013), co, -1, cv2.LINE_AA)
        for a, m in enumerate("1923 1926 1929 1932 1935 1938 1941 1944 1947 1950".split()): PE.blit(f, TX(m, U*.022, "maquina", "#4a4a50"), x0+(x1-x0)*(a+.3)/9.7, y1+U*.06); cv2.line(f, (int(x0+(x1-x0)*(a+.3)/9.7), int(y1+U*.022)), (int(x0+(x1-x0)*(a+.3)/9.7), int(y1+U*.038)), (90, 90, 94), 1)
        w = U*.2; yt = H*(.13 if not V else .2); PE.blit(f, tarjeta(foto(R, elige(M, 0), g/R.fps, w, w*.6), 0), x0+w/2, yt); T0 = p.get("titular", ["Más autos cada año,", "más plomo en el aire"]); [PE.blit(f, TX(t, U*(.052 if not V else .044), "serif", "#1b1b20"), x0+w*1.12, yt-U*.028+a*U*.056, 1, 1, "l") for a, t in enumerate(T0)]
    else:
        f = papel(R, W, H, "#0a1f4a", .4, False); G0 = U//11; [cv2.line(f, (x, 0), (x, H), (150, 92, 36), 1) for x in range(0, W, G0)]; [cv2.line(f, (0, y), (W, y), (150, 92, 36), 1) for y in range(0, H, G0)]; r = np.random.default_rng(5); y = .25+.6*(1/(1+np.exp((v-.42)*-9)))+cv2.GaussianBlur(r.normal(0, .09, (1, N)).astype(np.float32), (0, 0), 1.2)[0]; y = H*(.08 if not V else .22)+np.clip(y, .05, .98)*(H*.74 if not V else H*.42); K = max(3, int(N*cl(q*1.6+.3))); X_ = v*W*1.02; P = np.int32(np.stack([X_, y], 1))[:K]; yb = int(H*(.86 if not V else .68)); cv2.fillPoly(f, [np.vstack([P, [[P[-1][0], yb], [0, yb]]]).astype(np.int32)], hx(p.get("color", "#e3c62a"))); cv2.polylines(f, [P], False, (220, 250, 255), int(U*.008), cv2.LINE_AA); cv2.rectangle(f, (0, yb), (W, int(yb+U*.03)), (30, 20, 10), -1)
        [PE.blit(f, TX(str(80-a*20), U*.045, "sans", "#cfe0ff"), U*.06, H*(.12 if not V else .25)+a*(H*.17 if not V else H*.1)) for a in range(4)]; f = PE.warp(f, PE.quad(W, H, W, H, 1.12+.05*q, 0, 0, -1.5, 4, -16), W, H, cv2.BORDER_REPLICATE); f[::3] = cv2.convertScaleAbs(f[::3], alpha=.86); f = cv2.addWeighted(f, 1, desenfoca(f, U*.02), .3, 0)
    return fin(R, f, s, i)
@escena
def ano_corre(R, s, i, k):
    """Cifra condensada con halo que mide dos veces el ancho y se recorre de derecha a izquierda; etiqueta chica fija al centro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.zeros((H, W, 3), np.uint8); f[:] = (6, 5, 5); t = X[0]; px = U*(1.15 if V else .95); r = cache(("ano", t, W, H), lambda: TX(t, px, "alta", p.get("color", "#74b0b1"), halo=.03)); z = max(1., W*(1.9 if V else 1.25)/r.shape[1]); w = r.shape[1]*z; a = q**1.6*.25+q*.75; x = W*.78-(w-W*.05)*a*.66; PE.blit(f, r, x-W*.0+w/2-W*.35, H/2, 1, z); f = cv2.add(f, cv2.convertScaleAbs(desenfoca(f, U*.03), alpha=.35))
    if len(X) > 1: px = U*.05; w = mide(X[1], px, "sans"); cv2.rectangle(f, (int(W/2-w/2-px*.25), int(H/2-px*.62)), (int(W/2+w/2+px*.25), int(H/2+px*.6)), (250, 250, 250), -1); PE.blit(f, TX(X[1], px, "sans", "#111113"), W/2, H/2)
    return fin(R, f, s, i)
@escena
def contornos(R, s, i, k):
    """La misma palabra condensada en contorno se repite hacia abajo, una fila por golpe; una fila se rellena y el relleno salta. La persona se mueve detrás con aberración."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); L = Lz(R, p); f, tr = fondo_capas(R, s, i, p, L); f = cv2.convertScaleAbs(trata(f, "bn"), alpha=.75); f = PE.dir_blur(f, U*.02*(1+math.sin(g*.5)), 90); d = int(U*.012); b, v, r = cv2.split(f); f = cv2.merge([np.roll(b, -d, 1), v, np.roll(r, d, 1)]); N = 4; vis = min(N, 1+int(q*N*1.25)); col = p.get("color", "#74b0b1"); px = 200; w = mide(X[0], px, "alta"); px = min(px*W*(.88 if V else .5)/w, H*.24)
    for a in range(vis): ll = (g//4) % N == a and q > .45; PE.blit(f, TX(X[0], px, "alta", col, hueco=not ll, halo=.02 if ll else 0), W/2, H*(.17+.21*a) if V else H*(.14+.24*a))
    return fin(R, f, s, i, tr)
@escena
def teles(R, s, i, k):
    """Pirámide de seis teles viejas (1+2+3) en un campo nevado azul, cada una con su video; cae nieve y la cámara se acerca."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = nevado(R, W, H, .5); z = (1 if V else .78)*(1+.16*q); w = U*.4*z; yb = H*(.74 if V else .8)
    for fl, m in ((2, 3), (1, 2), (0, 1)):
        for b in range(m):
            x = W/2+(b-(m-1)/2)*w*.86; y = yb-(2-fl)*w*.66; a = fl*(fl+1)//2+b; o = cache(("telep", int(w)), lambda: objeto("tele", w)).copy(); k0 = w/1000; im = cv2.resize(foto(R, elige(M, a), g/R.fps, 200, 190), (int(650*k0), int(630*k0))); im = redondea(cv2.convertScaleAbs(im, alpha=1.1, beta=10), 80*k0); PE.blit(o_ := o[..., :3].copy(), im, 410*k0, 540*k0); PE.blit(f, np.dstack([o_, o[..., 3]]), x, y); cv2.ellipse(f, (int(x), int(y-w*.31)), (int(w*.4), int(w*.035)), 0, 180, 360, (246, 240, 232), -1, cv2.LINE_AA)
    nieve(f, g, U); return fin(R, f, s, i)
def nevado(R, W, H, hz=.55, noche=False):
    def mk():
        a, b, c, d = [np.float32(hx(v)) for v in (("#5f86a0", "#b9d2dd", "#dbe8ee", "#8fb0c4") if not noche else ("#0e2036", "#33506e", "#5d7a96", "#1b3048"))]; y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; f = np.where(y < hz, a+(b-a)*(y/hz), c+(d-c)*(np.maximum(y-hz, 0)/(1-hz))**.8)*np.ones((H, W, 1), np.float32); r = np.random.default_rng(2)
        for l, v in ((.05, .8), (.03, .62)):
            h = cv2.GaussianBlur(r.random((1, W)).astype(np.float32), (0, 0), W*.004)[0]; h = (h-h.min())/(np.ptp(h)+1e-6); 
            for x in range(W): f[int(H*(hz-l*h[x])):int(H*hz), x] *= v
        return cv2.GaussianBlur(np.clip(f+cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3)[..., None]*8, 0, 255).astype(np.uint8), (0, 0), 1.2)
    return cache(("nevado", W, H, hz, noche), mk).copy()
def nieve(f, g, U):
    H, W = f.shape[:2]; r = random.Random(1)
    for a in range(110): z = r.uniform(.3, 1.6); x, y = (r.random()*W+g*U*.0012*z+math.sin(g*.05+a)*U*.01) % W, (r.random()*H+g*U*.0045*z) % H; cv2.circle(f, (int(x), int(y)), max(1, int(U*.0035*z)), (252, 248, 244), -1, cv2.LINE_AA)
@escena
def ajedrez(R, s, i, k):
    """Tablero cenital ilustrado con edificios y cubos de hielo, postales en las orillas; la cámara baja y una pieza-premio aterriza encima."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); col = p.get("color", "#2f8f95"); S = int(U*1.7)
    def mk():
        f = papel(R, S, S, col, .25, False); d = S*.56/8; x0 = y0 = S*.22; cv2.rectangle(f, (int(x0-d*.6), int(y0-d*.6)), (int(x0+d*8.6), int(y0+d*8.6)), hx("#174e55"), -1); cv2.rectangle(f, (int(x0-d*.45), int(y0-d*.45)), (int(x0+d*8.45), int(y0+d*8.45)), hx("#bfe0e0"), 2, cv2.LINE_AA)
        for a in range(64): cv2.rectangle(f, (int(x0+a % 8*d), int(y0+a//8*d)), (int(x0+(a % 8+1)*d), int(y0+(a//8+1)*d)), hx("#d8eceb" if (a % 8+a//8) % 2 else "#3d9aa0"), -1)
        for a in range(8):
            for r_, o in ((0, "edificio"), (1, "cubo"), (6, "cubo"), (7, "barco")):
                x, y = x0+(a+.5)*d, y0+(r_+.5)*d
                if o == "cubo": z = d*.27; cv2.fillPoly(f, [np.int32([(x-z, y-z*.6), (x, y-z*1.1), (x+z, y-z*.6), (x+z, y+z*.6), (x, y+z*1.1), (x-z, y+z*.6)])], hx("#f2fbfb"), cv2.LINE_AA); cv2.polylines(f, [np.int32([(x-z, y-z*.6), (x, y-z*.1), (x+z, y-z*.6)])], False, hx("#5fa9ae"), 2, cv2.LINE_AA); cv2.line(f, (int(x), int(y-z*.1)), (int(x), int(y+z*1.1)), hx("#5fa9ae"), 2, cv2.LINE_AA)
                else: pega_s(f, objeto(o, d*.92), x, y, U*.4)
        for a, (x, y, rz) in enumerate(((.08, .12, -14), (.1, .5, 9), (.07, .86, -6), (.92, .14, 12), (.93, .52, -8), (.9, .87, 7), (.5, .07, 4), (.5, .95, -3))): PE.blit(f, tarjeta(PE.grade(foto(R, elige(M, a), 0, S*.17, S*.12), {"stops": [(0, "#08282c"), (.5, "#4f9ca0"), (1, "#f0f7f5")], "mix": .6}), int(U*.01), rz=rz), x*S, y*S)
        return f
    B = cache(("ajedrez", S, col), mk); z = (.95 if V else .8)*(1+.33*q)*max(W, H)/S*(1 if V else 1.25); f = cv2.warpAffine(B, cv2.getRotationMatrix2D((S/2, S*.5), -4+6*q, z)+np.float32([[0, 0, W/2-S/2], [0, 0, H/2-S*.5]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); a = p.get("premio", 2.2)*R.fps; e = expo((g-a)/10)
    if g > a: h = U*.62*(1.5-.5*e); PE.blit(f, np.dstack([np.zeros((int(h),)*2+(3,), np.uint8), cv2.blur(objeto(p.get("obj", "vaso"), h)[..., 3], (int(U*.08),)*2)]), W/2+U*.03, H/2+U*.05, .5*e); PE.blit(f, objeto(p.get("obj", "vaso"), h), W/2, H/2, min(1, e*2))
    return fin(R, f, s, i)
@escena
def llanura(R, s, i, k):
    """Cierre: llanura nevada azul de noche con neblina; tres barras de hielo luminosas caen en diagonal y se acomodan en el símbolo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = nevado(R, W, H, .62, True)
    if i == 0 and s.get("j", 0) == 0: return np.full((H, W, 3), 252, np.uint8)
    o = np.zeros_like(f); e = expo((g-4)/(R.fps*.7)); z = U*(.15-.03*q)
    for b in range(3):
        d = (1-e)*U*(1.1+.25*b); x, y = W/2+(b-1)*z*.52-d, H*(.5 if V else .46)-d*.9; a = math.radians(38); l = z*(.62+.16*b)/2*(1+2.2*(1-e)); P0, P1 = (int(x-math.cos(a)*l), int(y-math.sin(a)*l)), (int(x+math.cos(a)*l), int(y+math.sin(a)*l)); cv2.line(o, P0, P1, hx("#eaf8ff"), max(3, int(z*.2)), cv2.LINE_AA); cv2.line(o, P0, P1, hx("#6f9fc0"), max(1, int(z*.12)), cv2.LINE_AA)
    f = cv2.add(cv2.add(f, desenfoca(o, U*.03)), cv2.convertScaleAbs(o, alpha=.9)); nieve(f, g, U); return fin(R, f, s, i)

# ───────── capas especiales («extra») ─────────
def x_reproductor(R, f, l, gl, u, L, X, e):
    """Tarjeta de reproductor de música propia: portada inventada, avance y controles."""
    U = L.U; w = int(U*.44*(1 if L.igual else .85)); h = int(w*1.5); x, y = L.xy(l); c = np.full((h, w, 3), hx(l.get("col", "#c4161c")), np.uint8); a = int(w*.6); cx = (w-a)//2; P = np.zeros((a, a, 3), np.uint8); r = random.Random(l.get("sem", 1)); P[:] = hx(l.get("col2", "#f2c23a"))
    for b in range(5): cv2.circle(P, (int(a*r.random()), int(a*r.random())), int(a*r.uniform(.12, .4)), hx(r.choice(l.get("pal", ["#16323c", "#e8593a", "#f6efe0", "#2f8f95"]))), -1, cv2.LINE_AA)
    c[int(w*.2):int(w*.2)+a, cx:cx+a] = P; y0 = int(w*.92); PE.blit(c, TX(l.get("disco", "Lado A"), w*.075, "sans"), w*.12, y0, 1, 1, "l"); PE.blit(c, TX(l.get("artista", "Orquesta de barrio"), w*.05, "fina", "#f4dcdc"), w*.12, y0+w*.09, 1, 1, "l"); yb = int(y0+w*.2); cv2.line(c, (int(w*.12), yb), (int(w*.88), yb), (150, 150, 160), max(2, w//110), cv2.LINE_AA); cv2.line(c, (int(w*.12), yb), (int(w*(.2+.4*u)), yb), (255, 255, 255), max(2, w//110), cv2.LINE_AA); cv2.circle(c, (int(w*(.2+.4*u)), yb), max(3, w//55), (255, 255, 255), -1, cv2.LINE_AA)
    yc = int(yb+w*.19); cv2.circle(c, (w//2, yc), int(w*.075), (255, 255, 255), -1, cv2.LINE_AA); [cv2.rectangle(c, (int(w*(.5+s_*.02)-w*.009), int(yc-w*.03)), (int(w*(.5+s_*.02)+w*.009), int(yc+w*.03)), hx(l.get("col", "#c4161c")), -1) for s_ in (-1, 1)]; [cv2.fillPoly(c, [np.int32([(w*(.5+s_*.2), yc-w*.03), (w*(.5+s_*.26), yc), (w*(.5+s_*.2), yc+w*.03)])], (255, 255, 255), cv2.LINE_AA) for s_ in (-1, 1)]
    c = redondea(c, w*.05); PE.blit(f, np.dstack([np.zeros_like(c[..., :3]), cv2.blur(c[..., 3], (int(w*.12),)*2)]), x, y+w*.04, .4); PE.blit(f, c, x, y, 1, .94+.06*e); return f
def x_flecha(R, f, l, gl, u, L, X, e):
    """Flecha curva a mano que se dibuja y termina en punta."""
    P = np.float32([L.xy(l, a, b) for a, b in L.g(l, "pts")]); C = np.float32([(1-v)**2*P[0]+2*v*(1-v)*P[1]+v*v*P[2] for v in np.linspace(0, 1, 30)]); z = max(2, int(30*min(1, (gl+1)/8))); t = max(2, int(L.U*.007)); c = hx(l.get("col", "#ffffff")); cv2.polylines(f, [C[:z].astype(np.int32)], False, c, t, cv2.LINE_AA)
    if z == 30 and l.get("punta", True): d = C[-1]-C[-6]; a = math.atan2(d[1], d[0]); [cv2.line(f, tuple(map(int, C[-1])), (int(C[-1][0]-math.cos(a+q)*L.U*.035), int(C[-1][1]-math.sin(a+q)*L.U*.035)), c, t, cv2.LINE_AA) for q in (-.5, .5)]
    return f
def x_escalera(R, f, l, gl, u, L, X, e):
    """Escalera vertical de tinta que atraviesa el cuadro y sube con la cámara."""
    x, _ = L.xy(l); w = L.U*.09; dy = (gl*L.U*.004) % (L.U*.08); K = hx(l.get("col", "#3a2f22")); t = max(3, int(L.U*.008)); [cv2.line(f, (int(x+s_*w/2), 0), (int(x+s_*w/2), L.H), K, t, cv2.LINE_AA) for s_ in (-1, 1)]; y = -L.U*.1+dy
    while y < L.H: cv2.line(f, (int(x-w/2), int(y)), (int(x+w/2), int(y)), K, t, cv2.LINE_AA); y += L.U*.08
    return f
def x_garabatos(R, f, l, gl, u, L, X, e):
    """Cables y micrófonos en garabato de tinta alrededor de la figura."""
    r = random.Random(3); U = L.U; H, W = f.shape[:2]; yb = H*(.78 if L.V else .92)
    for a in range(10): x = W/2+(a-4.5)*U*(.1 if L.V else .16); h = U*r.uniform(.12, .3); cv2.line(f, (int(x), int(yb)), (int(x+U*r.uniform(-.03, .03)), int(yb-h)), (24, 22, 22), max(2, U//260), cv2.LINE_AA); PE.blit(f, rota(objeto("microfono", U*.1), r.uniform(-40, 40)), x, yb-h); P = np.int32([(x+math.sin(v*7+a)*U*.07*v+(v*U*r.uniform(-.1, .1)), yb+v*U*.16) for v in np.linspace(0, 1, 26)]); cv2.polylines(f, [P], False, (24, 22, 22), max(1, U//330), cv2.LINE_AA)
    return f
def x_pasto(R, f, l, gl, u, L, X, e):
    """Pasto verde a cuadro completo con hojas."""
    H, W = f.shape[:2]
    def mk():
        r = np.random.default_rng(1); n = cv2.resize(r.normal(0, 1, (H//2, W//4)).astype(np.float32), (W, H)); n = cv2.blur(n, (1, max(3, H//70))); g = np.clip(np.float32([44, 142, 74])*(1+.5*n[..., None]*1.6)*np.linspace(1.15, .75, H, dtype=np.float32)[:, None, None], 0, 255).astype(np.uint8); return g
    f[:] = cache(("pasto", W, H), mk); return f
def x_trama(R, f, l, gl, u, L, X, e):
    """Trama de puntos de imprenta sobre todo el fondo."""
    H, W = f.shape[:2]; d = max(4, L.U//70)
    def mk(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return cv2.merge([((.86+.14*(np.cos(xx*2*math.pi/d)*np.cos(yy*2*math.pi/d) < .45))*255).astype(np.uint8)]*3)
    f[:] = cv2.multiply(f, cache(("tramap", W, H), mk), scale=1/255); return f
def x_ventanas(R, f, l, gl, u, L, X, e):
    """Fachada de noche con ventanas encendidas que se apagan una por una hasta quedar en negro."""
    H, W = f.shape[:2]; c, r = (9, 6) if not L.V else (5, 11); on = 1-cl(u*1.35-.05); f[:] = (20, 14, 12); R0 = random.Random(2)
    for a in range(c*r):
        v = R0.random(); x, y = (a % c+.5)*W/c, (a//c+.5)*H/r; w, h = W/c*.3, H/r*.34; en = v < on; k0 = hx("#ffcf7a" if a % 3 else "#ffe7b4") if en else (32, 24, 20); cv2.rectangle(f, (int(x-w), int(y-h)), (int(x+w), int(y+h)), tuple(int(q*(.55+.45*R0.random())) for q in k0) if en else k0, -1); cv2.line(f, (int(x), int(y-h)), (int(x), int(y+h)), (16, 12, 10), max(2, L.U//200)); cv2.line(f, (int(x-w), int(y)), (int(x+w), int(y)), (16, 12, 10), max(2, L.U//200))
    f[:] = cv2.convertScaleAbs(cv2.addWeighted(f, .75, desenfoca(f, L.U*.025), .5, 0), alpha=.85); return f
def x_cortina(R, f, l, gl, u, L, X, e):
    """Escenario: cortina roja con pliegues y piso en zigzag blanco y negro, con paralaje."""
    H, W = f.shape[:2]; hz = int(H*.66); x = np.arange(W, dtype=np.float32); v = .55+.45*np.sin((x+gl*.6)*2*math.pi/(L.U*.11)); f[:hz] = (np.float32(hx("#a3131a"))*v[None, :, None]).astype(np.uint8); f[hz:] = (236, 240, 242); P = L.U*.13; yy = hz; b = 0
    while yy < H:
        h = L.U*(.03+.022*b); pt = [(a*P-P-gl*.8 % P, yy+(h if a % 2 else 0)) for a in range(int(W/P)+4)]; cv2.fillPoly(f, [np.int32(pt+[(a, y+h*.9) for a, y in pt[::-1]])], (22, 20, 20), cv2.LINE_AA); yy += h*1.9; b += 1
    return f
def x_calcomania(R, f, l, gl, u, L, X, e):
    """Texto de varios renglones con borde claro grueso que sigue su forma; se pega con rebote."""
    t = "\n".join(X); z = 1+.35*math.exp(-gl*.35)*math.cos(gl*.8) if gl > 0 else 1.35; x, y = L.xy(l); q = L.k(); base_ = {"px": l.get("px", .12), "est": l.get("est", "gorda"), "lh": .98, "apa": "corte", "w": .8}
    pinta_texto(R, f, {**base_, "txt": t, "col": l.get("bcol", "#f1ece0"), "borde": [l.get("bcol", "#f1ece0"), .26]}, 1, 2, 1, L, X, x, y, z, 1, 0); pinta_texto(R, f, {**base_, "txt": t, "col": l.get("col", "#c4160f")}, 1, 2, 1, L, X, x, y, z, 1, 0); return f
def x_muneco(R, f, l, gl, u, L, X, e):
    """Muñeco de plastilina propio que lima un foco: ojos saltones que miran a los lados, a doses."""
    U = L.U*(1 if L.V else .8); H, W = f.shape[:2]; h = int(gl)//2; x, y = W/2, H*(.52 if L.V else .56)-(1-e)*H*.4; ca = (0, 6, 10, 6, 0, -6)[h//4 % 6]; ex = (0, 0, 1, 1, -1, -1, 0)[h//6 % 7]*U*.012; E = lambda a, b, c, d, co, an=0: cv2.ellipse(f, (int(x+a*U), int(y+b*U)), (int(c*U), int(d*U)), an, 0, 360, hx(co), -1, cv2.LINE_AA); v = math.sin(h*1.4)*U*.03
    E(0, .36, .3, .035, "#a9a698"); cv2.fillPoly(f, [np.int32([(x-U*.17, y+U*.02), (x+U*.17, y+U*.02), (x+U*.24, y+U*.36), (x-U*.24, y+U*.36)])], hx("#3f7f8c"), cv2.LINE_AA); cv2.fillPoly(f, [np.int32([(x-U*.05, y+U*.02), (x+U*.05, y+U*.02), (x, y+U*.12)])], hx("#f1ece0"), cv2.LINE_AA); E(0, -.13, .155, .19, "#e3a987"); E(-.16, -.12, .035, .05, "#d5967a"); E(.16, -.12, .035, .05, "#d5967a"); E(0, -.3, .16, .06, "#4a2f1e"); [E(a, -.33+.02*abs(a)*10, .03, .06, "#4a2f1e", a*200) for a in (-.1, -.04, .03, .09)]
    for a in (-1, 1): E(a*.062, -.16, .062, .07, "#fbfaf5"); cv2.circle(f, (int(x+a*.062*U+ex), int(y-.155*U)), int(U*.02), (24, 20, 18), -1, cv2.LINE_AA); cv2.line(f, (int(x+a*.03*U), int(y-(.255+.01*(h//9 % 2))*U)), (int(x+a*.105*U), int(y-.265*U)), hx("#4a2f1e"), max(3, int(U*.014)), cv2.LINE_AA)
    E(0, -.075, .028, .036, "#d5967a"); cv2.ellipse(f, (int(x), int(y-.01*U)), (int(U*.05), int(U*.018)), 0, 10, 170, hx("#7a2f22"), max(3, int(U*.01)), cv2.LINE_AA); cv2.rectangle(f, (int(x-U*.46), int(y+U*.33)), (int(x+U*.46), int(y+U*.375)), hx("#8a5a2f"), -1); [cv2.line(f, (int(x+a*U*.4), int(y+U*.37)), (int(x+a*U*.42), int(y+U*.62)), hx("#6b4422"), int(U*.035), cv2.LINE_AA) for a in (-1, 1)]
    PE.blit(f, rota(objeto("foco1", U*.24), 12+ca*.3), x-U*.02, y+U*.22); [cv2.line(f, (int(x+a*U*.19), int(y+U*.1)), (int(x+a*U*.27), int(y+U*.27)), hx("#3f7f8c"), int(U*.07), cv2.LINE_AA) for a in (-1, 1)]; cv2.line(f, (int(x-U*.27), int(y+U*.27)), (int(x-U*.09), int(y+U*.26)), hx("#e3a987"), int(U*.05), cv2.LINE_AA); cv2.line(f, (int(x+U*.27), int(y+U*.27)), (int(x+U*.12+v), int(y+U*.2)), hx("#e3a987"), int(U*.05), cv2.LINE_AA); cv2.line(f, (int(x+U*.2+v), int(y+U*.12)), (int(x+U*.04+v), int(y+U*.24)), hx("#9aa1aa"), int(U*.022), cv2.LINE_AA)
    return f
def x_capsula(R, f, l, gl, u, L, X, e):
    """Dedos enormes que sostienen una cápsula mitad roja, mitad transparente, con una figurita atrapada que se mueve."""
    U = L.U; H, W = f.shape[:2]; z = (1.08-.12*u)*(1 if L.V else .72); an = 18; h, w = int(U*1.25*z), int(U*.42*z); c = np.zeros((h, w, 4), np.uint8); C = redondea(np.zeros((h, w, 3), np.uint8), w/2); c[..., 3] = C[..., 3]; c[:h//2, :, :3] = (226, 214, 200); c[h//2:, :, :3] = hx("#d31f1a"); c[:, int(w*.14):int(w*.24), :3] = cv2.addWeighted(c[:, int(w*.14):int(w*.24), :3], .5, np.full_like(c[:, int(w*.14):int(w*.24), :3], 255), .5, 0); c[:, int(w*.82):, :3] = (c[:, int(w*.82):, :3]*.8).astype(np.uint8); t = c[..., :3].copy(); monito(t, w/2, h*.5, h*.36, "#5d86a8", 1 if int(gl)//6 % 2 else 0, int(gl)//2, "#5d86a8"); c[:h//2, :, :3] = t[:h//2]; cv2.line(c, (0, h//2), (w, h//2), (60, 30, 120, 255), max(3, h//140))
    x, y = W/2, H/2; dedo_ = lambda a, b, ang: (cv2.ellipse(f, (int(a), int(b)), (int(U*.62*z), int(U*.3*z)), ang, 0, 360, hx("#d99a72"), -1, cv2.LINE_AA), cv2.ellipse(f, (int(a), int(b)), (int(U*.62*z), int(U*.3*z)), ang, 0, 360, hx("#b06f4c"), max(3, U//140), cv2.LINE_AA)); dedo_(x-U*.32*z, y-U*.82*z, 12); c = rota(c, an); PE.blit(f, c, x, y); dedo_(x+U*.28*z, y+U*.84*z, 10)
    for a in range(6): cv2.ellipse(f, (int(x+U*.18*z), int(y+U*.8*z)), (int(U*(.06+.05*a)*z), int(U*(.03+.028*a)*z)), 10, 190, 330, hx("#b06f4c"), max(1, U//360), cv2.LINE_AA)
    return f
def x_llama(R, f, l, gl, u, L, X, e):
    """Cerillo con llama viva que se apaga a los l.fin segundos y deja humo."""
    U = L.U; x, y = L.xy(l); t = gl/R.fps; v = max(0, 1-max(0, t-l.get("apaga", .9))/.2); cv2.line(f, (int(x), int(y+U*.12)), (int(x+U*.015), int(y+U*.42)), hx("#b98a52"), max(4, int(U*.02)), cv2.LINE_AA); cv2.circle(f, (int(x), int(y+U*.12)), int(U*.018), (24, 18, 30), -1, cv2.LINE_AA)
    if v > 0: G_ = np.zeros_like(f); c = objeto("llama", U*.34*(1+.07*math.sin(gl*1.7))); c = cv2.resize(c, (max(4, int(c.shape[1]*(.55+.06*math.sin(gl*2.3)))), c.shape[0])); PE.blit(G_, c, x+math.sin(gl*.9)*U*.006, y-U*.02, v); f[:] = cv2.add(f, cv2.convertScaleAbs(desenfoca(G_, U*.05), alpha=.8)); PE.blit(f, c, x+math.sin(gl*.9)*U*.006, y-U*.02, v)
    else:
        o = f.copy(); [cv2.circle(o, (int(x+math.sin(a*.7+gl*.12)*U*.04*(a/14)), int(y+U*.08-a*U*.035-(gl % 10)*U*.002)), int(U*(.008+.004*a)), (120, 118, 118), -1, cv2.LINE_AA) for a in range(15)]; f[:] = cv2.addWeighted(desenfoca(o, U*.014), .5, f, .5, 0)
    return f
def x_madera(R, f, l, gl, u, L, X, e):
    """Mesa de madera oscura con luz lateral."""
    H, W = f.shape[:2]
    def mk(): r = np.random.default_rng(6); n = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//3, 14)).astype(np.float32), (0, 0), 1), (W, H), interpolation=cv2.INTER_CUBIC)+.6*cv2.resize(r.normal(0, 1, (H, W//60+2)).astype(np.float32), (W, H)); x = np.linspace(1.35, .5, W, dtype=np.float32)[None]; return np.clip(np.float32([22, 40, 66])*((1+.16*n)*x)[..., None], 0, 255).astype(np.uint8)
    f[:] = cache(("madera", W, H), mk); return f
def x_cuernos(R, f, l, gl, u, L, X, e):
    """Cuernos rojos dibujados que crecen sobre la cabeza (l.x, l.y = centro de la cabeza; l.hw su ancho)."""
    x, y = L.xy(l); w = L.U*L.g(l, "hw", .3)*(1 if L.igual or L.propio(l, "hw") else L.k()); c = out(gl/9)
    for s_ in (-1, 1): 
        P = [(x+s_*w*(.3+.3*math.sin(v*1.9)), y-w*(.52+.62*v*c)) for v in np.linspace(0, 1, 16)]
        for a in range(15): cv2.line(f, tuple(map(int, P[a])), tuple(map(int, P[a+1])), hx("#7d0f12"), max(2, int(w*.2*(1-a/15.5)+4)), cv2.LINE_AA)
        for a in range(15): cv2.line(f, tuple(map(int, P[a])), tuple(map(int, P[a+1])), hx("#d8262b"), max(1, int(w*.2*(1-a/15.5))), cv2.LINE_AA)
        for a in range(2, 13, 2): cv2.line(f, (int(P[a][0]-w*.06*(1-a/15)), int(P[a][1])), (int(P[a][0]+w*.05*(1-a/15)), int(P[a][1]-w*.02)), hx("#8a1216"), max(1, int(w*.018)), cv2.LINE_AA)
    return f
def x_numeros(R, f, l, gl, u, L, X, e):
    """Tablero de números verdes en pantalla de tubo."""
    U = L.U; r = random.Random(4+int(gl)//5); f[:] = (6, 12, 6); H, W = f.shape[:2]; px = U*.075
    for a in range(int(H/(px*1.05))+1): PE.blit(f, TX(f"{r.choice(('SALA 1','SALA 2','PARTO','FIEBRE','ALTAS','1846','1847'))}  {r.randint(10, 999):>4}  {r.random()*20:5.2f}  {r.randint(1000, 9999)}  {r.random()*18:5.1f}  {r.randint(100, 999)}", px, "pixel", "#9be04a"), W*.02, a*px*1.05+px*.4, .75, 1, "l")
    f[:] = cv2.add(cv2.addWeighted(f, .8, desenfoca(f, U*.012), .7, 0), 0); f[::4] //= 2; return f
def x_reloj(R, f, l, gl, u, L, X, e):
    """Reloj de bolsillo en trama negra que estalla en pedazos en seis poses."""
    U = L.U; ps = int(min(5, u*7)); z = int(U*.34); c = objeto("reloj", z); x, y = L.xy(l); N = 5; r = random.Random(3)
    for a in range(N):
        for b in range(N):
            q = c[a*z//N:(a+1)*z//N, b*z//N:(b+1)*z//N]; d = max(0, ps-1)*U*.02; dx, dy = (b-2+r.uniform(-.6, .6))*d, (a-2+r.uniform(-.6, .6))*d+max(0, ps-2)**2*U*.006; PE.blit(f, rota(q, r.uniform(-30, 30)*max(0, ps-1)), x+(b-2)*z/N+dx, y+(a-2)*z/N+dy)
    return f
def x_muro3d(R, f, l, gl, u, L, X, e):
    """Texto pegado a una fachada: plano en perspectiva que gira con la cámara, palabra por palabra."""
    H, W = f.shape[:2]; S = L.U; pl = np.zeros((int(S), int(S*1.2), 3), np.uint8); n = len(X); v = u*n*1.25; y = S*.16; m = np.zeros_like(pl)
    for a, t in enumerate(X):
        if a <= v: PE.blit(pl, TX(t, S*.2, "negra", l.get("col", "#ffffff") if a != l.get("gris", 2) else "#77777c"), S*(.04+.12*(a % 2)), y, 1, 1, "l"); PE.blit(m, TX(t, S*.2, "negra", "#ffffff"), S*(.04+.12*(a % 2)), y, 1, 1, "l")
        y += S*.21
    Q = PE.quad(pl.shape[1], pl.shape[0], W, H, .78 if L.V else .9, .02, -.06, -6+4*u, 0, 34-16*u, "contain"); K = PE.cv2.BORDER_CONSTANT; return mezcla(f, PE.warp(pl, Q, W, H, K), PE.warp(m, Q, W, H, K)[..., 0])
def x_hud(R, f, l, gl, u, L, X, e):
    """Corchetes de mira, retícula fina y lecturas mono en movimiento."""
    H, W = f.shape[:2]; U = L.U; c = hx(l.get("col", "#e6f1f5")); o = f.copy(); w, h = W*(.3 if not L.V else .42)*(1.3-.3*e), H*(.3 if not L.V else .2)*(1.3-.3*e); x, y = W/2, H/2
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): cv2.line(o, (int(x+a*w), int(y+b*h)), (int(x+a*w*.82), int(y+b*h)), c, max(1, U//360), cv2.LINE_AA); cv2.line(o, (int(x+a*w), int(y+b*h)), (int(x+a*w), int(y+b*h*.74)), c, max(1, U//360), cv2.LINE_AA)
    cv2.line(o, (0, int(H*.3)), (W, int(H*.3+U*.01*math.sin(gl*.1))), c, 1, cv2.LINE_AA); [cv2.line(o, (int(W*a/24), int(H*.3)), (int(W*a/24), int(H*.3+U*(.014 if a % 4 else .03))), c, 1, cv2.LINE_AA) for a in range(25)]; r = random.Random(int(gl)//4); [PE.blit(o, TX(f"{t} {r.random()*90:05.2f}", U*.02, "maquina", l.get("col", "#e6f1f5")), W*(.06 if a % 2 else .8), H*(.36+.09*a if not L.V else .3+.06*a), .9, 1, "l") for a, t in enumerate(("ALT", "RUMBO", "PB", "PPM"))]; return cv2.addWeighted(o, .75, f, .25, 0)
def x_panelpc(R, f, l, gl, u, L, X, e):
    """Pantalla de análisis: paneles con imágenes, gráficas de línea y lecturas sobre azul casi negro."""
    H, W = f.shape[:2]; U = L.U; V = L.V; f[:] = hx(l.get("col", "#070914")); M = X if False else l["_M"]; P = [(.04, .06, .44, .42), (.52, .06, .44, .42), (.04, .54, .28, .38), (.36, .54, .28, .38), (.68, .54, .28, .38)] if not V else [(.06, .14, .88, .2), (.06, .36, .88, .2), (.06, .58, .27, .13), (.365, .58, .27, .13), (.67, .58, .27, .13)]
    for a, (x, y, w, h) in enumerate(P):
        X0, Y0, w, h = int(x*W), int(y*H), int(w*W), int(h*H)
        if a < 2: im = foto(R, elige(M, a), gl/R.fps, w, h); im = PE.grade(im, {"stops": [(0, "#04070f"), (.5, "#2c5b57" if a == 0 else "#33456b"), (1, "#d9efe4")], "mix": .7}); f[Y0:Y0+h, X0:X0+w] = im
        else: r = np.random.default_rng(a); y_ = np.cumsum(r.normal(0, 1, 60)); y_ = (y_-y_.min())/(np.ptp(y_)+.01); k = max(2, int(60*min(1, u*1.6+.2))); cv2.polylines(f, [np.int32(np.stack([X0+np.linspace(.05, .95, 60)*w, Y0+h*(.9-.75*y_)], 1))[:k]], False, hx(("#e9eef2", "#58c7a2", "#e9b44a")[a-2]), max(1, U//360), cv2.LINE_AA)
        cv2.rectangle(f, (X0, Y0), (X0+w, Y0+h), (96, 82, 70), 1); PE.blit(f, TX(("VISTA A", "VISTA B", "PLOMO", "AIRE", "SANGRE")[a], U*.02, "maquina", "#b9c8d4"), X0+U*.01, Y0+h+U*.02, 1, 1, "l")
    return f
EXTRAS = {"madera": x_madera, "cuernos": x_cuernos, "numeros": x_numeros, "reloj": x_reloj, "muro3d": x_muro3d, "hud": x_hud, "panelpc": x_panelpc, "reproductor": x_reproductor, "flecha": x_flecha, "escalera": x_escalera, "garabatos": x_garabatos, "pasto": x_pasto, "trama": x_trama, "ventanas": x_ventanas, "cortina": x_cortina, "calcomania": x_calcomania, "muneco": x_muneco, "capsula": x_capsula, "llama": x_llama}
SHOTS.update({"mmb_retratos": retratos, "mmb_placas": placas, "mmb_circulos": circulos, "mmb_arcos": arcos, "mmb_pagina": pagina, "mmb_papel_maquina": papel_maquina, "mmb_grafica_sube": grafica_sube, "mmb_ano_corre": ano_corre, "mmb_contornos": contornos, "mmb_teles": teles, "mmb_ajedrez": ajedrez, "mmb_llanura": llanura})

# ───────── transiciones ─────────
def t_neg(A, B, i, n, p, seed): return 255-A
def t_solar(A, B, i, n, p, seed): _trae(); return trata(A, "solar" if i == 0 else "blanco")
def t_antes(A, B, i, n, p, seed): _trae(); return trata(A, p.get("trat", ""))
def t_hoja(A, B, i, n, p, seed):
    """La toma A se va hacia arriba como hoja de carrusel con borde curvo y deja ver B."""
    _trae(); q = io((i+1)/(n+1)); H, W = B.shape[:2]; d = p.get("dir", -1); f = B.copy(); a = curva(cv2.resize(A, (W, H)), .05); PE.blit(f, a, W/2, H/2+d*q*H*1.1); return f
def t_parpado(A, B, i, n, p, seed):
    """Párpado: 1 cuadro negro y la imagen baja desde el borde superior con bisel difuso."""
    H, W = B.shape[:2]
    if i == 0: return (B*.04).astype(np.uint8)
    e = (i+1)/(n+1); x = np.linspace(-1, 1, W, dtype=np.float32); y = np.arange(H, dtype=np.float32)[:, None]; b = H*(1-e)*.5+x[None]**2*H*.03; m = np.clip((y-b)/(H*.05), 0, 1); return (B*m[..., None]).astype(np.uint8)
TRANS = {"mmb_neg": t_neg, "mmb_solar": t_solar, "mmb_antes": t_antes, "mmb_hoja": t_hoja, "mmb_parpado": t_parpado}
