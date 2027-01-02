"""compo.py · escenas de COMPOSICIÓN: 'blanco', 'paneles', 'mosaico', 'collage', 'partida', 'letras' y 'rafaga'.
Todas reciben ids de gen/ (los mismos de la escena 'foto') y valen para 16:9 y 9:16. Comunes a todas (y por omisión):
  enc / encs   (x,y) centro del recorte, 0..1; None = cx,cy del manifiesto · encsv, zsv, imgsv… la variante con «v» manda solo en vertical
  zs           zoom base por foto (≥1)      tinte  None | 'gris' | 'morado'      exp 1 · rev, luzo, satk: el revelado de 'foto'
  ini          cuadro en que empieza a armarse (0)      claro  1 = texto negro sin resplandor (lo pone sola la escena de fondo claro; claro=0 lo impide)
El tamaño y el orden pseudoaleatorio salen de `sem` y de la lista de fotos: dos renders dan lo mismo."""
import cv2, os, math, zlib, collections, numpy as np
import filme, tintes, profundidad as prof
from filme import cl, expo

_foto = lambda n: filme.ESCENAS['foto'].__globals__[n]                        # funciones de foto.py (se piden al usarlas: este archivo se carga antes)
_txt = lambda n: filme.TEXTOS['sub'].__globals__[n]                           # y de texto.py
_vv = lambda s, q, k, d=None: q.get(k+'v', q.get(k, d)) if s.V else q.get(k, d)      # parámetro con variante vertical
AVISOS = set()
def _avisa(t):
    if t not in AVISOS: AVISOS.add(t); print('[compo] '+t, flush=True)

# ── memoria: lo de cada plano se guarda con s.memo y se suelta cuando ya pasaron dos planos ─────────────────────
def _memo(s, q, k, fn):
    D = s.__dict__.setdefault('_compo', collections.OrderedDict()); c = id(q)
    if c not in D:
        D[c] = q
        while len(D) > 2:
            v, _ = D.popitem(False)
            for z in [z for z in s.cache if isinstance(z, tuple) and z[:2] == ('compo', v)]: s.cache.pop(z)
    D.move_to_end(c); return s.memo(('compo', c)+k, fn)
_CRU = collections.OrderedDict()
def _cruda(i):
    """la imagen entera, sin el marco de ventanilla de las crudas; guarda las 3 últimas"""
    p = prof.ruta(i); k = (p, os.path.getmtime(p))
    if k not in _CRU:
        im = prof.lee(p); b = _foto('_orilla')(p, im.shape[1]); _CRU[k] = im[b:im.shape[0]-b, b:im.shape[1]-b]
        while len(_CRU) > 3: _CRU.popitem(False)
    _CRU.move_to_end(k); return _CRU[k]
_QI = {}
def _revela(s, q, i, im):
    """el mismo revelado que la escena 'foto', calculado con esta foto, y el tinte. Se hace una vez, al cargar."""
    d = {k: q[k] for k in ('rev', 'luzo', 'satk', 'fuerza') if k in q}; qi = _QI.setdefault((id(s), i, repr(sorted(d.items())), im.shape), d)      # dict propio que nunca se suelta: revela() guarda por id
    r = filme.ESCENAS['foto'].__globals__.get('revela')
    if r: im = r(s, im, qi)
    if q.get('tinte'): im = tintes.tinta(s, im, q['tinte'], None, qi)
    return im if q.get('exp', 1) == 1 else cv2.convertScaleAbs(im, alpha=q['exp'])

# ── una foto encuadrada con su propia cámara ───────────────────────────────────────────────────────────────────
def _camino(mov, n, w, h, z=None, frena=2.2, dx=.022, dy=.035):
    """(zoom, x, y) por cuadro. mov: empuje | retro | deriva | sube | baja | quieto (se suman con +)"""
    M = set(str(mov).replace(' ', '').split('+')); t = np.arange(n)/max(1, n-1); u = _foto('_asienta')(t, min(frena, 1.2)); u = .35+.65*u if n <= 8 else u; a, b = z or (1., 1.07); b = a+(b-a)*1.4; Z = np.ones(n); X = np.zeros(n); Y = np.zeros(n)
    if 'empuje' in M: Z = a+(b-a)*u
    elif 'retro' in M: Z = max(a, b)-(max(a, b)-min(a, b))*u
    if 'deriva' in M: X = (u-.5)*dx*2*w
    if 'sube' in M: Y = (u-.5)*abs(dy)*h
    if 'baja' in M: Y = -(u-.5)*abs(dy)*h
    return np.stack([Z, X, Y], 1)
def _tiro(s, q, k, i, w, h, enc, zb, cam, revela=True):
    """prepara la foto i para una ventana w×h y todo el camino `cam`: recorta lo que se va a ver y la deja a la medida"""
    def arma():
        im = _cruda(i); ih, iw = im.shape[:2]; m = _foto('_manif')(i); cx, cy = enc or (m.get('cx', .5), m.get('cy', .5)); a = w/h; fw, fh = (iw, iw/a) if iw/a <= ih else (ih*a, ih); z = max(1., zb)
        while True:                                                             # se cierra lo justo para que la cámara nunca vea la orilla
            k0 = w/(fw/z); L, R = ((w/2+cam[:, 1])/cam[:, 0]).max()/k0, ((w/2-cam[:, 1])/cam[:, 0]).max()/k0; T, A = ((h/2+cam[:, 2])/cam[:, 0]).max()/k0, ((h/2-cam[:, 2])/cam[:, 0]).max()/k0
            if (L+R <= iw+.01 and T+A <= ih+.01) or z > 3: break
            z *= 1.004
        X, Y = min(max(cx*iw, L), iw-R), min(max(cy*ih, T), ih-A); x0, y0 = max(0, int(X-L)-3), max(0, int(Y-T)-3); x1, y1 = min(iw, int(X+R)+4), min(ih, int(Y+A)+4)
        amp = k0*cam[:, 0].max(); r = min(1., k0*min(cam[:, 0].max(), cam[:, 0].min()*1.2)); c = im[y0:y1, x0:x1]
        if r < .97: c = cv2.resize(c, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
        else: r = 1.; c = c.copy()
        if amp > 1.2: c = cv2.addWeighted(c, 1.55, cv2.GaussianBlur(c, (0, 0), 1.3), -.55, 0)
        if amp > 1.75: _avisa(f'{i} {w}×{h}: ampliación {amp:.2f}×, va a verse blanda; baja el zoom')
        return {'im': _revela(s, q, i, c) if revela else c, 'cx': (X-x0)*r, 'cy': (Y-y0)*r, 'e': k0/r, 'caja': (x0, y0, x1, y1, r), 'cam': cam, 't': (w, h)}
    return _memo(s, q, ('tiro',)+k+(i, w, h), arma)
def _mat(T, g, w=None, h=None):
    z, x, y = T['cam'][min(max(g, 0), len(T['cam'])-1)]; w, h = w or T['t'][0], h or T['t'][1]; e = T['e']*z; return np.float32([[e, 0, w/2+x-(T['cx']-.5)*e-.5], [0, e, h/2+y-(T['cy']-.5)*e-.5]])
def _mira(T, g): return cv2.warpAffine(T['im'], _mat(T, g), T['t'], flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def _lista(s, q, k, n, d=None):
    v = _vv(s, q, k); v = list(v) if v is not None else []; return [(v[j] if j < len(v) and v[j] is not None else (d[j % len(d)] if isinstance(d, list) else d)) for j in range(n)]
def _apagada(im, k, luz=.20):
    """k 0..1: se va a gris oscuro"""
    if k <= 0: return im
    g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im, 1-k, g, k*luz, 6*k)
def _vin(s, f, v=.32): return cv2.multiply(f, s.memo(('foto_vin', v), lambda: cv2.convertScaleAbs(s.vi3, alpha=v, beta=255*(1-v))), scale=1/255) if v else f      # la misma viñeta de 'foto'
def _sem(q, *a): return zlib.crc32(repr((q.get('sem', 0),)+a).encode()) % 99991

# ── una impresión (foto suelta) pegada sobre el fondo ──────────────────────────────────────────────────────────
def _carta(s, im, borde=0):
    if borde: im = cv2.copyMakeBorder(im, borde, borde, borde, borde, cv2.BORDER_CONSTANT, value=(242, 246, 247))
    h, w = im.shape[:2]; a = cv2.copyMakeBorder(np.full((h, w), 255, np.uint8), 3, 3, 3, 3, cv2.BORDER_CONSTANT); return {'im': cv2.copyMakeBorder(im, 3, 3, 3, 3, cv2.BORDER_REPLICATE), 'a': a, 'w': w, 'h': h}
def _sombra(s, w, h, sg):
    """alfa de sombra a 1/4 de tamaño, con margen"""
    sg = max(1., round(sg*2)/2); m = int(sg*3/4)+3; return s.memo(('compo_som', w, h, sg), lambda: cv2.GaussianBlur(cv2.copyMakeBorder(np.full((max(1, h//4), max(1, w//4)), 255, np.uint8), m, m, m, m, cv2.BORDER_CONSTANT), (0, 0), sg/4))
def _afin(w, h, cx, cy, e, rot): M = cv2.getRotationMatrix2D(((w-1)/2, (h-1)/2), rot, e); M[0, 2] += cx-(w-1)/2; M[1, 2] += cy-(h-1)/2; return M
def _roi(M, w, h, W, H):
    p = np.float64([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]])@M.T; x0, y0 = np.floor(p.min(0)).astype(int)-1; x1, y1 = np.ceil(p.max(0)).astype(int)+2; return max(0, x0), max(0, y0), min(W, x1), min(H, y1)
def _pega(s, f, c, cx, cy, e=1., rot=0., op=1., som=.34, alto=0., bl=0.):
    """alto: qué tan levantada está del papel (0 = apoyada): aleja, ablanda y aclara la sombra"""
    H, W = f.shape[:2]; U = s.U; ks = som*op*(1-.45*cl(alto*3)); 
    for sg, dx, dy, k in ((U*(.0042+.03*alto), U*(.0010+.03*alto), U*(.0028+.06*alto), ks*.75), (U*(.021+.05*alto), U*(.004+.05*alto), U*(.016+.14*alto), ks)):       # contacto + caída
        if k <= .01: continue
        S = _sombra(s, c['w'], c['h'], sg); h, w = S.shape; M = _afin(w, h, cx+dx, cy+dy, e*4, rot); x0, y0, x1, y1 = _roi(M, w, h, W, H)
        if x1-x0 < 2 or y1-y0 < 2: continue
        M[:, 2] -= (x0, y0); a = cv2.warpAffine(S, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); a = cv2.convertScaleAbs(a, alpha=-k, beta=255); r = f[y0:y1, x0:x1]; r[:] = cv2.multiply(r, cv2.merge([a]*3), scale=1/255)
    h, w = c['a'].shape; M = _afin(w, h, cx, cy, e, rot); x0, y0, x1, y1 = _roi(M, w, h, W, H); b = int(bl*3)+1 if bl > .4 else 0; x0, y0, x1, y1 = max(0, x0-b), max(0, y0-b), min(W, x1+b), min(H, y1+b)
    if x1-x0 < 2 or y1-y0 < 2: return
    M[:, 2] -= (x0, y0); t = (x1-x0, y1-y0); a = cv2.warpAffine(c['a'], M, t, flags=cv2.INTER_LINEAR); i = cv2.warpAffine(c['im'], M, t, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if b: a = cv2.GaussianBlur(a, (0, 0), bl); i = cv2.GaussianBlur(i, (0, 0), bl)
    r = f[y0:y1, x0:x1]; k = a.astype(np.float32)*(op/255); r[:] = cv2.blendLinear(i, r.copy(), k, 1-k)

# ── fondos ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _papel(s):
    """papel de estudio: blanco con caída radial muy suave a gris claro y grano fino"""
    def arma():
        W, H, D = s.W, s.H, max(s.W, s.H); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x-W*.5)/D, (y-H*.45)/D)*1.7; b = 252-25*np.clip(r, 0, 1.15)**1.9
        g = cv2.GaussianBlur(np.random.default_rng(11).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7*s.U/1080+.05); b += g*(1.5/g.std()); return np.clip(np.dstack([b-.4, b, b+.4])+.5, 0, 255).astype(np.uint8)
    return s.memo('compo_papel', arma)
def _mesa(s):
    """mesa clara: tablero cálido con fibra tenue y luz de ventana de lado. Lleva margen para la cámara."""
    def arma():
        W, H = int(s.W*1.12), int(s.H*1.12); r = np.random.default_rng(23); n = lambda sx, sy: (lambda a: a/a.std())(cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H//2, W//2)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy, borderType=cv2.BORDER_REFLECT), (W, H), interpolation=cv2.INTER_CUBIC))
        fib = n(46, .9)*1.7+n(90, 3)*1.5+n(1.1, .8)*1.1; man = n(150, 90)*2.2; y, x = np.mgrid[0:H, 0:W].astype(np.float32); D = max(W, H); luz = 10-46*np.clip(np.hypot((x-W*.22)/D, (y-H*.12)/D), 0, 1.2)**1.3
        b = 226+luz+man; return np.clip(np.dstack([b*.925+fib*.95, b*.978+fib*.82, b+fib*.7]), 0, 255).astype(np.uint8)
    return s.memo('compo_mesa', arma)

# ── 1 · blanco ─────────────────────────────────────────────────────────────────────────────────────────────────
def _recortado(s, q, i, alto):
    """(BGR, alfa) del protagonista de la foto, recortado a su caja, a `alto` px. Usa el mate de foto.py (gen/mate; si falta, lo calcula una vez)"""
    im = _cruda(i); a = _foto('mate')(i); b = _foto('_orilla')(prof.ruta(i), a.shape[1]); a = a[b:a.shape[0]-b, b:a.shape[1]-b]; H, W = a.shape; ys, xs = np.where(a > 40); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
    m = np.ones((H, W), np.float32); f = .10*(y1-y0)                             # si el cuerpo se sale de la foto, esa orilla se desvanece en vez de cortarse
    if y1 > H-4: m *= np.clip((y1-np.arange(H, dtype=np.float32))/f, 0, 1)[:, None]
    if x0 < 4: m *= np.clip((np.arange(W, dtype=np.float32)-x0)/f, 0, 1)[None]
    if x1 > W-4: m *= np.clip((x1-np.arange(W, dtype=np.float32))/f, 0, 1)[None]
    m = m*m*(3-2*m); a = cv2.GaussianBlur((cv2.erode(a, np.ones((3, 3), np.uint8))*m).astype(np.uint8), (0, 0), 1.2); p = 6; x0, y0, x1, y1 = max(0, x0-p), max(0, y0-p), min(W, x1+p), min(H, y1+p); e = min(1.6, alto/(y1-y0)); r = lambda z: cv2.resize(z, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
    return _revela(s, q, i, r(im[y0:y1, x0:x1])), r(a[y0:y1, x0:x1])
def blanco(s, q, g, n):
    """Tarjeta clara de respiro. Sola: el subtítulo normal sale negro y sin resplandor.
    fotos=[id…]  alto=.38 (del cuadro) · asp ancho/alto (según cuántas) · paso=6 · modo 'fila' (una junto a otra; en vertical, apiladas) | 'cambia' (cada una releva a la anterior)
                 encs, zs · yf centro (.5; .46 en vertical con varias) · las palabras a los lados van con la capa 'lados' (se pega sola a la foto)
    obj=id       objeto recortado al centro: altoo=.74 · xo=.5 · yo=.52 · obj_modo 'mate' | 'foto' (rectángulo con orilla difuminada)"""
    q.setdefault('claro', 1); q['_papel'] = 1; W, H, U = s.W, s.H, s.U; f = _papel(s).copy(); I = _vv(s, q, 'fotos'); ini = q.get('ini', 0)
    def pop(t):                                                                 # escala 1.08→1 y 4 cuadros de desenfoque
        return 1+.08*(1-expo((t+1)/8)), U*.011*max(0, 1-t/4)**1.3, cl((t+1.4)/2.4)
    if I:
        I = [I] if isinstance(I, str) else list(I); K = len(I); cam = q.get('modo', 'fila') == 'cambia'; m = 1 if cam else K; sep = U*.026; al = _vv(s, q, 'alto', .38)*H; asp = _vv(s, q, 'asp') or ((.80 if m == 1 else 1.3) if s.V else {1: 1.5, 2: 1.12, 3: .84}.get(m, .72))
        if s.V: al = min(al, ((.60 if m == 1 else .48)*H-(m-1)*sep)/m, .78*W/asp)
        else: al = min(al, (.86*W-(m-1)*sep)/m/asp)
        w, h = int(al*asp)//2*2, int(al)//2*2; E, Z = _lista(s, q, 'encs', K), _lista(s, q, 'zs', K, 1.); paso = q.get('paso', 6); yf = _vv(s, q, 'yf', .46 if s.V and m > 1 else .5)*H
        q['_vent'] = (w/W, (m*h+(m-1)*sep)/H+abs(yf/H-.5)*2) if s.V else ((m*w+(m-1)*sep)/W, h/H)      # la capa 'lados' lee de aquí a qué distancia ponerse
        for j, i in enumerate(I):
            t = g-ini-j*paso
            if t < 0 or (cam and j+1 < K and t >= paso): continue
            nj = max(2, (paso if cam and j+1 < K else n-ini-j*paso)); T = _tiro(s, q, ('b', j), i, int(w*1.03), int(h*1.03), E[j], Z[j], _camino('empuje', nj, w, h, (1., 1.06))); e, bl, op = pop(t); d = 0 if cam else (j-(K-1)/2); c = _carta(s, _mira(T, t))
            _pega(s, f, c, W/2+(0 if s.V else d*(w+sep)), yf+(d*(h+sep) if s.V else 0), e/1.03*(1+.012*t/max(1, n)), 0, op, .30, .10*(e-1), bl)
    if q.get('obj'):
        t = g-ini; i = q['obj']; al = _vv(s, q, 'altoo', .56 if s.V else .74)*H
        def arma():
            if q.get('obj_modo', 'mate') == 'mate': im, a = _recortado(s, q, i, al*1.04)
            else:
                asp = _vv(s, q, 'asp') or (.8 if s.V else 1.3); w, h = int(al*asp), int(al); T = _tiro(s, q, ('o',), i, w, h, q.get('enc'), q.get('zb', 1.), _camino('quieto', 2, w, h)); im = _mira(T, 0); m = int(h*.02); a = np.zeros((h, w), np.uint8); a[2*m:-2*m, 2*m:-2*m] = 255; a = cv2.GaussianBlur(a, (0, 0), m*.8)
            if im.shape[1] > .86*W: k = .86*W/im.shape[1]; im, a = (cv2.resize(z, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for z in (im, a))
            h, w = a.shape; m = int(U*.09); so = cv2.resize(cv2.copyMakeBorder(a, m, m, m, m, cv2.BORDER_CONSTANT), None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); p = 3
            return {'im': cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_REPLICATE), 'a': cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_CONSTANT), 'w': w, 'h': h}, cv2.GaussianBlur(so, (0, 0), U*.022/4)
        if t >= 0:
            c, so = _memo(s, q, ('obj',), arma); e, bl, op = pop(t); e *= 1/1.04*(1+q.get('crece', .035)*_foto('_asienta')(np.float64(t/max(1, n-1-ini)), 1.6)); cx, cy = q.get('xo', .5)*W, _vv(s, q, 'yo', .47 if s.V else .52)*H
            M = _afin(so.shape[1], so.shape[0], cx+U*.012, cy+U*.026, e*4, 0); a = cv2.warpAffine(so, M, (W, H), flags=cv2.INTER_LINEAR); f = cv2.multiply(f, cv2.merge([cv2.convertScaleAbs(a, alpha=-.30*op, beta=255)]*3), scale=1/255); _pega(s, f, c, cx, cy, e, 0, op, 0, 0, bl)
    return f

# ── 2 · paneles ────────────────────────────────────────────────────────────────────────────────────────────────
def _franjas(s, K, sep, diag, cortes=None):
    """polígonos de las franjas (px) y su caja: verticales en 16:9, horizontales en 9:16; diag = grados de inclinación del corte"""
    W, H = s.W, s.H; L, A = (H, W) if s.V else (W, H); d = math.tan(math.radians(diag))*A/2; C = [0.]+[(c*L) for c in (cortes or [j/K for j in range(1, K)])]+[float(L)]; P = []; m = sep/2/math.cos(math.radians(diag))
    for j in range(K):
        a0 = a1 = -1. if j == 0 else 0; b0 = b1 = L+1. if j == K-1 else 0
        if j: a0, a1 = C[j]+d+m, C[j]-d+m
        if j < K-1: b0, b1 = C[j+1]+d-m, C[j+1]-d-m
        p = np.float32([(a0, 0), (b0, 0), (b1, A), (a1, A)]); p = p[:, ::-1] if s.V else p; x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int); P.append((p, (max(0, x0), max(0, y0), min(W, x1), min(H, y1))))
    return P
def _mascara(p, caja, dy=0):
    x0, y0, x1, y1 = caja; m = np.zeros((y1-y0, x1-x0), np.uint8); cv2.fillPoly(m, [np.round((p-[x0, y0]+[0, dy])*16).astype(np.int32)], 255, cv2.LINE_AA, 4); return m
def paneles(s, q, g, n):
    """N franjas con una foto cada una. imgs · encs · zs · paso=5 · sep=6 (px a 1080) · z=(1,1.07) empuje común · mov 'empuje' | 'retro' | …
    diag=0 (1 = 12°, u otros grados) · apaga=k con queda=0 (índice o lista) · dura_apaga=5 · vin=.32"""
    I = list(_vv(s, q, 'imgs')); K = len(I); W, H = s.W, s.H; sep = q.get('sep', 6)*s.U/1080; di = q.get('diag', 0); di = 12 if di is True or di == 1 else di; P = _memo(s, q, ('pol',), lambda: _franjas(s, K, sep, di)); f = np.zeros((H, W, 3), np.uint8); ini = q.get('ini', 0); paso = q.get('paso', 5)
    E, Z = _lista(s, q, 'encs', K), _lista(s, q, 'zs', K, 1.); Q = q.get('queda', 0); Q = {Q} if isinstance(Q, int) else set(Q); ka = q.get('apaga')
    for j, i in enumerate(I):
        t = g-ini-j*paso
        if t < 0: continue
        p, (x0, y0, x1, y1) = P[j]; w, h = x1-x0, y1-y0; T = _tiro(s, q, ('p', j), i, w, h, E[j], Z[j], _camino(q.get('mov', 'empuje'), n, w, h, q.get('z', (1., 1.07)), q.get('frena', 1.7)))      # todas comparten el reloj del plano: el empuje es uno solo
        im = _mira(T, g); dy = int(round(.04*H*(1-expo((t+1)/9))))
        if ka is not None and j not in Q: im = _apagada(im, cl((g-ka+1)/q.get('dura_apaga', 5)))
        if t < 2: im = cv2.convertScaleAbs(im, alpha=(.45, .8)[t])
        if dy:
            k = np.zeros_like(im); k[dy:] = im[:h-dy]; im = k                     # sube a su sitio dentro de su propia franja
        m = _memo(s, q, ('mas', j), lambda: cv2.merge([_mascara(p, P[j][1])]*3)); r = f[y0:y1, x0:x1]; r[:] = cv2.add(r, cv2.multiply(im, m, scale=1/255))
    return _vin(s, f, q.get('vin', .32))

# ── 3 · mosaico ────────────────────────────────────────────────────────────────────────────────────────────────
def _reparte(K, C, F, r):
    """qué foto va en cada celda: barajas completas, sin repetir junto a la vecina de la izquierda ni la de arriba"""
    o = []; mazo = []
    for k in range(C*F):
        if len(mazo) < K: mazo += [int(a) for a in r.permutation(K)]
        no = {o[k-1] if k % C else -1, o[k-C] if k >= C else -1, o[k-C-1] if k >= C and k % C else -1, o[k-C+1] if k >= C and k % C < C-1 else -1}; j = next((a for a, x in enumerate(mazo) if x not in no), None)
        if j is None: j = next((a for a, x in enumerate(mazo) if x != (o[k-1] if k % C else -1)), 0)
        o.append(mazo.pop(j))
    return o
def mosaico(s, q, g, n):
    """Rejilla que se llena celda por celda. imgs · cols=6 filas=4 (colsv=4 filasv=6) · llena=30 cuadros · sep=4 · fondo 'negro' | 'blanco'
    apaga=k (cuadro en que empieza la cascada) · queda=[índices de celda, fila por fila] · dura_apaga=16 · resto=.10 luz de las apagadas · tinte
    luz=1 con luz_en=k: desde el cuadro k todo baja a esa luz en 8 cuadros, para que una cifra encima se lea
    acento=0 (1 = las que quedan recuperan su color al apagarse el resto) · cam=(1.07,1.0) la cámara se aleja mientras se llena"""
    W, H, U = s.W, s.H, s.U; C, F = (q.get('colsv', 4), q.get('filasv', 6)) if s.V else (q.get('cols', 6), q.get('filas', 4)); I = list(_vv(s, q, 'imgs')); N = C*F; bla = q.get('fondo', 'negro') == 'blanco'; sep = max(0, round(q.get('sep', 4)*U/1080)); Q = q.get('queda', []); Q = {Q} if isinstance(Q, int) else {int(a) % N for a in Q}
    if bla: q.setdefault('claro', 1); q['_papel'] = 1
    def arma():
        r = np.random.default_rng(_sem(q, C, F, tuple(I))); rep = _reparte(len(I), C, F, r); X = [round(W*c/C) for c in range(C+1)]; Y = [round(H*c/F) for c in range(F+1)]; az = [(r.uniform(1.0, 1.75), r.uniform(-.10, .10), r.uniform(-.08, .08)) for _ in range(N)]; T = [None]*N; cr = {}
        for j in sorted(range(N), key=lambda j: rep[j]):                          # agrupadas por foto: cada archivo se abre una vez
            i = I[rep[j]]; c, f_ = j % C, j//C; x0, x1, y0, y1 = X[c]+sep//2, X[c+1]-(sep-sep//2), Y[f_]+sep//2, Y[f_+1]-(sep-sep//2); w, h = x1-x0, y1-y0; z, dx, dy = az[j]; m = _foto('_manif')(i); e = _lista(s, q, 'encs', len(I))[rep[j]] or (m.get('cx', .5), m.get('cy', .5))
            im = _cruda(i); ih, iw = im.shape[:2]; a = w/h; fw, fh = (iw, iw/a) if iw/a <= ih else (ih*a, ih); z = z if rep.count(rep[j]) > 1 or z < 1.4 else 1.3; fw, fh = fw/z, fh/z; cx, cy = min(max((e[0]+dx)*iw, fw/2), iw-fw/2), min(max((e[1]+dy)*ih, fh/2), ih-fh/2)
            t = cv2.resize(im[int(cy-fh/2):int(cy+fh/2), int(cx-fw/2):int(cx+fw/2)], (w, h), interpolation=cv2.INTER_AREA); t = cv2.addWeighted(t, 1.25, cv2.GaussianBlur(t, (0, 0), 1), -.25, 0); T[j] = {'im': _revela(s, q, i, t), 'col': _revela(s, {k: v for k, v in q.items() if k != 'tinte'}, i, t) if q.get('acento') and j in Q else None, 'c': (x0, y0, x1, y1)}
        return T, r.permutation(N), r.permutation(N)
    T, o1, o2 = _memo(s, q, ('mos',), arma); f = np.full((H, W, 3), 246, np.uint8) if bla else np.zeros((H, W, 3), np.uint8); ini, lle = q.get('ini', 0), max(1, q.get('llena', 30)); ka = q.get('apaga'); da = max(1, q.get('dura_apaga', 16)); rk = [k for k in o2 if k not in Q]; ord2 = {int(k): a for a, k in enumerate(rk)}
    for a, j in enumerate(o1):
        t = g-ini-int(a*lle/N); c = T[j]; x0, y0, x1, y1 = c['c']
        if t < 0: continue
        im = c['im']
        if ka is not None and g >= ka:
            if j in ord2:
                k = cl((g-ka-ord2[j]*da/max(1, len(rk))+1)/4)
                im = cv2.addWeighted(_apagada(im, k, q.get('resto', .10)), 1, im, 0, 0) if not bla else cv2.addWeighted(im, 1-.86*k, np.full_like(im, 246), .86*k, 0)
            elif c['col'] is not None: k = cl((g-ka+1)/8); im = cv2.addWeighted(c['col'], k, im, 1-k, 0)
        if t < 4:
            e = 1+.16*(1-(t+1)/5)**2; im = s.cam(im, e)
            if t < 2: im = cv2.convertScaleAbs(im, alpha=(1.55, 1.2)[t], beta=(34, 10)[t])      # nace con un golpe de luz
        f[y0:y1, x0:x1] = im
    z0, z1 = q.get('cam', (1.07, 1.0)); u = float(_foto('_asienta')(np.float64(g/max(1, n-1)), 2.0)); z = z0+(z1-z0)*u
    if abs(z-1) > .0005: f = cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if q.get('luz', 1) < 1:
        k = cl((g-q.get('luz_en', 0)+1)/8) if q.get('luz_en') is not None else 1.; f = cv2.addWeighted(f, 1-(1-q['luz'])*k, f, 0, 246*(1-q['luz'])*k if bla else 0)
    return f if bla else _vin(s, f, q.get('vin', .5))

# ── 4 · collage ────────────────────────────────────────────────────────────────────────────────────────────────
# (x, y del centro en fracción del cuadro; ancho en fracción del ANCHO del cuadro; proporción; giro°), en el orden en que caen
PILA = {False: {3: [(.29, .43, .36, 1.5, -3.5), (.70, .40, .34, 1.5, 3.), (.51, .62, .235, .80, -2.)],
                4: [(.27, .32, .33, 1.5, -3.), (.72, .31, .33, 1.5, 3.5), (.66, .72, .31, 1.5, -2.5), (.34, .67, .215, .80, 4.)],
                5: [(.22, .30, .31, 1.5, -3.), (.78, .29, .31, 1.5, 3.), (.24, .74, .30, 1.5, 2.5), (.77, .73, .31, 1.5, -4.), (.50, .50, .235, .80, 2.)],
                6: [(.20, .28, .29, 1.5, -3.5), (.80, .27, .29, 1.5, 2.5), (.50, .22, .27, 1.5, 2.), (.21, .75, .28, 1.5, 3.), (.79, .74, .29, 1.5, -3.), (.50, .66, .215, .80, -2.)],
                7: [(.17, .27, .28, 1.5, -3.), (.83, .26, .28, 1.5, 3.), (.50, .20, .26, 1.5, 2.), (.16, .76, .27, 1.5, 4.), (.84, .75, .28, 1.5, -2.5), (.37, .66, .19, .80, -4.), (.63, .64, .19, .80, 2.5)]},
        True: {3: [(.43, .27, .72, 1.25, -3.5), (.58, .74, .72, 1.25, 3.), (.37, .505, .47, .85, -2.)],
               4: [(.37, .24, .64, 1.25, -3.), (.66, .43, .62, 1.25, 3.5), (.62, .75, .64, 1.25, -2.5), (.31, .62, .46, .80, 3.)],
               5: [(.33, .20, .60, 1.25, -3.), (.68, .35, .60, 1.25, 3.), (.32, .53, .60, 1.25, 2.), (.67, .81, .62, 1.25, -3.5), (.61, .60, .44, .80, 2.5)],
               6: [(.31, .17, .58, 1.25, -3.), (.71, .29, .56, 1.25, 3.), (.30, .44, .58, 1.25, 2.), (.70, .57, .58, 1.25, -2.5), (.31, .72, .44, .80, 3.5), (.70, .83, .58, 1.25, -2.)],
               7: [(.30, .15, .56, 1.25, -3.), (.72, .25, .54, 1.25, 3.), (.29, .37, .54, 1.25, 2.), (.71, .48, .56, 1.25, -2.5), (.28, .61, .42, .80, 3.5), (.72, .74, .56, 1.25, 2.5), (.33, .86, .54, 1.25, -3.)]}}
RUEDA = {False: [(.17, .23, .27, 1.5, -4.), (.83, .77, .28, 1.5, -3.), (.82, .22, .27, 1.5, 3.5), (.18, .79, .26, 1.5, 3.), (.50, .115, .235, 1.5, 2.), (.50, .895, .24, 1.5, -2.5), (.985, .50, .14, .8, 4.)],      # deja libre el centro para el texto
         True: [(.30, .15, .54, 1.25, -4.), (.72, .80, .54, 1.25, -3.), (.77, .285, .50, 1.25, 3.), (.27, .715, .50, 1.25, 3.5), (.80, .06, .40, 1.25, 4.), (.30, .91, .50, 1.25, 2.), (.03, .385, .30, .8, -3.)]}
CAE_E = (1.34, 1.17, 1.055, 1., 1.009, 1.011, 1.006, 1.002, 1.); CAE_R = (6., 3.2, 1.2, 0., -.45, -.4, -.18, -.05, 0.); CAE_O = (.5, .95, 1.); CAE_B = (.007, .0035, .001)      # caída de 4 cuadros y un rebote apenas visible
def collage(s, q, g, n):
    """Impresiones que caen una a una. imgs (3–7) · fondo 'blanco' | 'mesa' | 'negro' · paso=7 · forma 'pila' | 'rueda' (deja libre el centro para el subtítulo)
    encs · zs · giros=[°…] · esc=1 tamaño · borde=.012 · z=(1,1.05) y dx=.012 deriva de la cámara · pos=[(x,y,ancho,proporción,giro)…] acomodo a mano (posv en vertical)
    Texto: con 'rueda' sobre fondo claro sale negro; con 'pila' sale blanco porque cae sobre las fotos"""
    W, H, U = s.W, s.H, s.U; I = list(_vv(s, q, 'imgs')); K = len(I); fo = q.get('fondo', 'blanco'); rue = q.get('forma', 'pila') == 'rueda'; q.setdefault('claro', int(rue and fo != 'negro')); q['_papel'] = int(fo != 'negro'); L = _vv(s, q, 'pos') or (RUEDA[s.V] if rue else PILA[s.V][min(7, max(3, K))]); E, Z = _lista(s, q, 'encs', K), _lista(s, q, 'zs', K, 1.); R = q.get('giros') or [None]*K
    t = g/max(1, n-1); u = float(_foto('_asienta')(np.float64(t), 1.2)); z0, z1 = q.get('z', (1., 1.05)); z = z0+(z1-z0)*u; tx = (u-.5)*q.get('dx', .012)*W; ty = (u-.5)*q.get('dy', 0)*H; pr = lambda x, y: (W/2+(x-W/2)*z+tx, H/2+(y-H/2)*z+ty)
    if fo == 'negro': f = np.zeros((H, W, 3), np.uint8)
    else:
        b = _mesa(s) if fo == 'mesa' else None
        if b is None: f = _papel(s).copy()
        else: h_, w_ = b.shape[:2]; f = cv2.warpAffine(b, np.float32([[z, 0, W/2+tx-w_/2*z], [0, z, H/2+ty-h_/2*z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    for j, i in enumerate(I[:len(L)]):
        k = g-q.get('ini', 0)-j*q.get('paso', 7)
        if k < 0: continue
        x, y, w, asp, ro = L[j]; ro = ro if R[j] is None else R[j]; w = w*W*q.get('esc', 1. if rue or s.V else 1.12); h = w/asp; bo = max(2, round(q.get('borde', .012)*U)); w, h = int(w)-2*bo, int(h)-2*bo; T = _tiro(s, q, ('c', j), i, w, h, E[j], Z[j], _camino('quieto', 2, w, h)); c = _memo(s, q, ('carta', j), lambda: _carta(s, _mira(T, 0), bo))
        e = CAE_E[min(k, 8)]; sg = 1 if ro >= 0 else -1; alt = max(0, e-1)*.45 if k < 3 else 0; X, Y = pr(x*W, y*H-(U*.10*(e-1) if k < 3 else 0)); _pega(s, f, c, X, Y, e*z, ro+sg*CAE_R[min(k, 8)], CAE_O[min(k, 2)], .40 if fo != 'negro' else .5, alt, U*CAE_B[k] if k < 3 else 0)
    return f

# ── 5 · partida ────────────────────────────────────────────────────────────────────────────────────────────────
def partida(s, q, g, n):
    """Pantalla partida en 2 o 3 (en vertical se apila). imgs · encs · zs · mov 'empuje' o lista por lado: empuje | retro | deriva | sube | baja | quieto
    z=(1,1.07) · corte=.5 dónde se parte (o lista) · sep=6 · linea 'negra' | 'blanca' (la raya entra blanca en 6 cuadros; la negra se enfría después) · apaga=k con queda=0"""
    I = list(_vv(s, q, 'imgs')); K = len(I); W, H, U = s.W, s.H, s.U; sep = max(2, round(q.get('sep', 6)*U/1080)); co = _vv(s, q, 'corte'); co = [co] if isinstance(co, (int, float)) else co; co = co or [j/K for j in range(1, K)]; L = H if s.V else W; C = [0]+[round(c*L) for c in co]+[L]; E, Z = _lista(s, q, 'encs', K), _lista(s, q, 'zs', K, 1.); M = q.get('mov', 'empuje'); M = [M]*K if isinstance(M, str) else list(M); f = np.zeros((H, W, 3), np.uint8); ka = q.get('apaga'); Q = q.get('queda', 0); Q = {Q} if isinstance(Q, int) else set(Q)
    for j, i in enumerate(I):
        a, b = C[j], C[j+1]; w, h = (W, b-a) if s.V else (b-a, H); T = _tiro(s, q, ('m', j), i, w, h, E[j], Z[j], _camino(M[j % len(M)], n, w, h, q.get('z', (1., 1.07)), q.get('frena', 1.9), dx=.022*(-1 if j % 2 else 1))); im = _mira(T, g)
        if ka is not None and j not in Q: im = _apagada(im, cl((g-ka+1)/5))
        if s.V: f[a:b] = im
        else: f[:, a:b] = im
    f = _vin(s, f, q.get('vin', .32)); u = cl((g-q.get('ini', 0)+1)/6); u = 1-(1-u)**1.6
    if u > 0:
        k = 1 if q.get('linea', 'negra') == 'blanca' else cl((12-(g-q.get('ini', 0)))/6); v = int(246*k); r = sep-sep//2
        for c in C[1:-1]:
            if s.V: f[c-sep//2:c+r, :int(W*u)] = v
            else: f[:int(H*u), c-sep//2:c+r] = v
    return f

# ── 6 · letras ─────────────────────────────────────────────────────────────────────────────────────────────────
CAP = .727                                                                    # altura de la mayúscula de Inter (em)
def _letrero(s, q):
    """alfa del letrero completo, ya a su tamaño. Un renglón: `alto` del cuadro o lo que quepa a lo ancho. Lista: renglones justificados al mismo ancho"""
    W, H = s.W, s.H; R = _vv(s, q, 'texto'); R = [r.replace(' ', ' \u2009') for r in (R.split('\n') if isinstance(R, str) else R)]; tope = _vv(s, q, 'alto', .27 if s.V else .46)*H; anc = _vv(s, q, 'ancho', .80 if s.V else .90)*W; pe = q.get('peso', 800); P = []; X = []; J = []
    for r in R:
        def t(px, r=r): return _txt('_pal')(r, max(8, int(px)), pe, q.get('trk', -.04), False, 32)
        w1 = (lambda z: z[4]-z[3])(t(200))/200; px = min(tope/CAP, anc/w1); al = t(px)[0]; ys, xs = np.where(al > 40); x_ = np.cumsum([0]+[_txt('_ancho')(k, pe, False, 32)+q.get('trk', -.04) for k in r]); P.append(al[ys.min():ys.max()+1, xs.min():xs.max()+1]); X.append([(k, a/x_[-1], b/x_[-1]) for k, a, b in zip(r, x_, x_[1:]) if k.strip()])
    sep = int(q.get('inter', .11)*min(p.shape[0] for p in P)); w = max(p.shape[1] for p in P); h = sum(p.shape[0] for p in P)+sep*(len(P)-1); m = 8; A = np.zeros((h+2*m, w+2*m), np.uint8); y = m
    for p, l in zip(P, X):
        x = m+{'i': 0, 'c': (w-p.shape[1])//2, 'd': w-p.shape[1]}[q.get('lado', 'c')]; A[y:y+p.shape[0], x:x+p.shape[1]] = p; J += [(k, (x+a*p.shape[1])/A.shape[1], (x+b*p.shape[1])/A.shape[1], y/A.shape[0], (y+p.shape[0])/A.shape[0]) for k, a, b in l]; y += p.shape[0]+sep
    return A, J
def _frente(s, q, i, T):
    """alfa de lo que tapa a las letras (el sujeto y lo que tiene delante), en el recorte de trabajo de T. None si no hay mapa de profundidad"""
    p = prof.ruta(i); o = f'{prof.B}/gen/prof/{i}.png'
    if not os.path.exists(o): _avisa(f'letras: «{i}» no tiene gen/prof; el texto va delante'); return None
    im = _cruda(i); ih, iw = im.shape[:2]; d = prof.lee(o, cv2.IMREAD_UNCHANGED).astype(np.float32)/65535; b = _foto('_orilla')(p, iw)
    if b: k = d.shape[1]/(iw+2*b); b = round(b*k); d = d[b:-b, b:-b]
    c = _vv(s, q, 'prof')
    if c is None:                                                               # corte automático: la silueta que queda justo detrás del sujeto
        m = _foto('_manif')(i); cx, cy = _vv(s, q, 'enc') or (m.get('cx', .5), m.get('cy', .5)); sx, sy = q.get('suj') or m.get('suj') or (min(max(cx, .3), .7), min(max(cy, .35), .75)); df = _foto('_prof_en')(d, sx, sy); c = max([t for t in _foto('_umbrales')(d, df) if t < df-.05] or [max(.10, df-.16)])
    x0, y0, x1, y1, r = T['caja']; t = (T['im'].shape[1], T['im'].shape[0]); M = np.float32([[d.shape[1]/iw/r, 0, x0*d.shape[1]/iw], [0, d.shape[0]/ih/r, y0*d.shape[0]/ih]]); D = cv2.warpAffine(d, M, t, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); bl = q.get('borde_prof', .035); a = np.clip((D-(c-bl))/(2*bl), 0, 1)
    if not q.get('finos', 1):                                                   # quita lo delgado (postes, marcos) y deja los cuerpos
        e = cv2.resize(a, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); u = t[0]/4; m = cv2.dilate(cv2.morphologyEx(e, cv2.MORPH_OPEN, _foto('_el')(u*.013)), _foto('_el')(u*.010)); a = np.minimum(a, np.clip(cv2.resize(m, t, interpolation=cv2.INTER_LINEAR)*1.5, 0, 1))
    gu = cv2.resize(prof.abre(im[y0:y1, x0:x1]), t, interpolation=cv2.INTER_AREA); gu = cv2.cvtColor(gu, cv2.COLOR_BGR2GRAY).astype(np.float32)/255; R = max(4, round(t[0]*.006)); a = cv2.ximgproc.guidedFilter(gu, a.astype(np.float32), R, 4e-4); a = np.clip((a-.22)/.60, 0, 1); a = a*a*(3-2*a)       # el borde se pega al contorno de la foto
    k = f'{prof.B}/gen/mate/{i}.png'
    if os.path.exists(k) and os.path.getmtime(k) >= os.path.getmtime(p):          # si hay mate fino del protagonista, manda en su contorno
        m = cv2.imread(k, 0)
        if m is not None and m.shape == (ih, iw): a = np.maximum(a, cv2.resize(m[y0:y1, x0:x1], t, interpolation=cv2.INTER_AREA).astype(np.float32)/255)
    return cv2.GaussianBlur((a*255).astype(np.uint8), (0, 0), .8)
def _legible(q, L, a0, a, i):
    """avisa si el sujeto se come una letra casi entera (se revisa una vez, con las letras ya en su sitio). L: caja de cada letra en fracción del letrero"""
    h, w = a.shape
    for c, x0, x1, y0, y1 in L:
        v = (slice(int(y0*h), int(y1*h)+1), slice(int(x0*w), int(x1*w)+1)); z = float(a0[v].sum()); r = float(a[v].sum())/max(z, 1)
        if z and r < (.25 if q.get('corta') else .45): _avisa(f"letras: en «{i}» la letra «{c}» queda tapada al {100*(1-r):.0f} %: mueve x/y, prueba finos=0 o sube prof")
def letras(s, q, g, n):
    """Palabra o cifra gigante DETRÁS del sujeto. img · texto ('143' o ['143','millones']; textov en vertical) · alto=.46 (altov=.27) altura de letra / cuadro · ancho=.90 (.80) tope a lo ancho
    x=.5 (xv=.45) y=.40 centro del letrero · color (BGR) · op=1 · ini=0 cuadro en que entran · peso=800 · tr=-.04 · enc, zb, mov, z=(1,1.07)
    prof=None (0..1 mueve a mano qué cuenta como «delante»; más alto = tapa menos) · finos=1 (0 = postes y marcos delgados no tapan, solo los cuerpos) · corta=0 (1 = la mitad de abajo queda tras el horizonte; hor = altura del corte 0..1) · mate=1 deja en s.mate lo que tapa"""
    W, H, U = s.W, s.H, s.U; i = _vv(s, q, 'img'); T = _tiro(s, q, ('l',), i, W, H, _vv(s, q, 'enc'), _vv(s, q, 'zb', 1.), _camino(q.get('mov', 'empuje'), n, W, H, q.get('z', (1., 1.07)), q.get('frena', 2.0))); f = _vin(s, _mira(T, g), q.get('vin', .32)); t = g-q.get('ini', 0); F = _memo(s, q, ('fr',), lambda: (_frente(s, q, i, T),))[0]
    fr = None if F is None else cv2.warpAffine(F, _mat(T, g), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if _vv(s, q, 'delante'): fr = None                                           # v5b: el letrero va por delante de todo
    if q.get('mate') and fr is not None: s.mate = fr.astype(np.float32)/255
    if t < 0: return f
    A, J = _memo(s, q, ('tx',), lambda: _letrero(s, q)); h, w = A.shape; z = 1+(T['cam'][min(g, n-1)][0]/T['cam'][0][0]-1)*.45; e = (1+.12*(1-expo((t+1)/5)))*z if t < 5 else z; cx, cy = _vv(s, q, 'x', .45 if s.V else .5)*W, _vv(s, q, 'y', .40)*H      # las letras avanzan menos que el sujeto: paralaje
    M = _afin(w, h, W/2+(cx-W/2)*z, H/2+(cy-H/2)*z, e, 0); x0, y0, x1, y1 = _roi(M, w, h, W, H)
    if x1-x0 < 2 or y1-y0 < 2: return f
    M[:, 2] -= (x0, y0); a = cv2.warpAffine(A, M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); op = q.get('op', 1. if fr is not None or q.get('corta') else .82)*(.5, .85, 1.)[min(t, 2)]; col = np.float32(q.get('color', (246, 249, 250))); som = None
    if q.get('corta'):
        hy = H/2+((_vv(s, q, 'hor') or cy/H)*H-H/2)*T['cam'][min(g, n-1)][0]/T['cam'][0][0]; a = cv2.multiply(a, np.repeat((np.clip((hy-np.arange(y0, y1, dtype=np.float32))/(U*.004)+.5, 0, 1)*255).astype(np.uint8)[:, None], x1-x0, 1), scale=1/255)
    if fr is not None:
        r = fr[y0:y1, x0:x1]; a0 = a; a = cv2.multiply(a, 255-r, scale=1/255); _memo(s, q, ('leg', t < 5), lambda: None if t < 5 else _legible(q, J, a0, a, i)); som = cv2.resize(cv2.GaussianBlur(cv2.resize(fr, (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), U*.022/8), (W, H), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1]      # sombra suave del sujeto sobre las letras
    r = f[y0:y1, x0:x1]; k = a.astype(np.float32)*(op/255); c = np.empty_like(r); c[:] = np.clip(col, 0, 255)
    if som is not None: c = cv2.multiply(c, cv2.merge([cv2.convertScaleAbs(som, alpha=-.34, beta=255)]*3), scale=1/255)
    r[:] = cv2.blendLinear(c, r.copy(), k, 1-k); d = (.85, .5, .28, .14, .06)[t] if t < 5 and q.get('destello', 1) else 0
    if d:                                                                       # destello: halo ancho de las propias letras y un respiro de luz en la toma
        m = np.zeros((H//8, W//8), np.uint8); v = cv2.resize(a, (max(1, (x1-x0)//8), max(1, (y1-y0)//8)), interpolation=cv2.INTER_AREA); yy, xx = y0//8, x0//8; v = v[:H//8-yy, :W//8-xx]; m[yy:yy+v.shape[0], xx:xx+v.shape[1]] = v; m = cv2.resize(cv2.GaussianBlur(m, (0, 0), U*.035/8), (W, H), interpolation=cv2.INTER_LINEAR); f = cv2.add(cv2.convertScaleAbs(f, alpha=1+.22*d), cv2.merge([cv2.convertScaleAbs(m, alpha=.62*d*float(b)/255) for b in col]))
    return f

# ── 7 · ráfaga ─────────────────────────────────────────────────────────────────────────────────────────────────
SALTOS = [1., 1.38, 1.06, 1.55, 1., 1.28, 1.08, 1.46]
def rafaga(s, q, g, n):
    """Varios planos muy cortos dentro de uno solo del guion. imgs (se pueden repetir) · dur=[cuadros…] o partes iguales (la última toma lo que sobre) · encs · zs (def. alterna 1.0 y 1.25–1.55)
    micro=.045 empuje de cada corte, con frenado · sentido 'dentro' | 'alterna' | 'fuera'"""
    I = list(_vv(s, q, 'imgs')); D = q.get('dur')
    if D: C = [0]+[int(x) for x in np.cumsum(D)]; C = [c for c in C if c < n][:len(D)]
    else: C = [round(n*j/len(I)) for j in range(len(I))]
    j = max(k for k, c in enumerate(C) if c <= g); a = C[j]; b = C[j+1] if j+1 < len(C) else n; K = len(C); mi = q.get('micro', .045); se = q.get('sentido', 'dentro'); re = se == 'fuera' or (se == 'alterna' and j % 2); i = I[j % len(I)]; E, Z = _lista(s, q, 'encs', K), _lista(s, q, 'zs', K, SALTOS)
    T = _tiro(s, q, ('r', j), i, s.W, s.H, E[j], Z[j], _camino('retro' if re else 'empuje', max(2, b-a), s.W, s.H, (1., 1+mi), 3.)); return _vin(s, _mira(T, g-a), q.get('vin', .32))

ESCENAS = {'blanco': blanco, 'paneles': paneles, 'mosaico': mosaico, 'collage': collage, 'partida': partida, 'letras': letras, 'rafaga': rafaga}
filme.OPTICA |= {'letras', 'rafaga'}                                           # una sola toma a cuadro completo: llevan óptica de lente. Las de varias fotos y los fondos claros van limpios (q['optica'] manda)
