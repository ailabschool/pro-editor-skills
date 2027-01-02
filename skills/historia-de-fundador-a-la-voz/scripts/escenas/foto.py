"""foto.py · cámara virtual sobre fotogramas fijos. Escena 'foto' (parámetros en el docstring de `foto`).
Idea: 1) la trayectoria COMPLETA del plano se calcula una vez (trayecto) y es la que se mide; 2) la imagen se separa en 2–4 capas por SILUETA
(donde la profundidad salta), cada una con su campo de profundidad suave y el fondo rellenado detrás; 3) cada cuadro remuestrea las capas de
lejos a cerca con una cámara estenopeica (desplazamiento y escala según profundidad)."""
import cv2, math, os, json, zlib, collections, numpy as np
import filme, tintes, profundidad as prof
B = filme.P; suave = tintes.suave; AVISOS = set()
VIVO = dict(zk=1.45, vel=.042, frena=1.15, mano=1.7)      # la foto sigue moviéndose hasta el corte (empuje casi parejo + deriva constante)
PAR = {'expertos_mesa': .4, 'telefono_morado': 0}       # imágenes que aguantan menos paralaje (aquí, una coronilla clara contra pared clara; pulgares contra la pantalla encendida → 2D con curva)
def avisa(t):
    if t not in AVISOS: AVISOS.add(t); print('[foto] '+t, flush=True)

# ── ruido y curvas ─────────────────────────────────────────────────────────────────────────────────────────────
def _ruido(sem, n, sig):
    """serie gaussiana suave, sin periodo, desviación 1"""
    m = int(sig*4)+4; r = np.random.default_rng(sem).normal(0, 1, n+2*m); k = np.arange(-m+2, m-1); w = np.exp(-(k/sig)**2/2); w /= np.sqrt((w**2).sum()); return np.convolve(r, w, 'same')[m:m+n]
def _asienta(t, k):
    """0→1: arranca con velocidad y frena; k = cuánto frena (1 ≈ casi parejo, 3.4 ≈ se clava)"""
    return (1-np.exp(-k*t))/(1-np.exp(-k))
def _golpe(n, en, m):
    """0→1 en m cuadros: pico de velocidad al segundo cuadro y frenada; después 1"""
    t = (np.arange(m)+.5)/m; v = t**.9*(1-t)**2.1; u = np.concatenate([[0], np.cumsum(v)/v.sum()]); return np.interp(np.arange(n)-en, np.arange(m+1), u)

# ── imagen y encuadre ──────────────────────────────────────────────────────────────────────────────────────────
def _manif(i):
    p = B+'/gen/manifest.json'
    if not os.path.exists(p): return {}
    try: m = json.load(open(p))
    except Exception: return {}
    if isinstance(m, dict) and isinstance(m.get('imagenes'), (list, dict)): m = m['imagenes']
    if isinstance(m, list): m = {x.get('id'): x for x in m if isinstance(x, dict)}
    x = m.get(i, {}); return x if isinstance(x, dict) else {}
def _orilla(p, w): return round(.032*w) if '/crudo/' in p else 0      # lo crudo trae marco de ventanilla: se recorta
def _lee(i):
    p = prof.ruta(i); im = prof.lee(p); d = prof.mapa(i); h, w = im.shape[:2]; b = _orilla(p, w); d = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR); return im[b:h-b, b:w-b], d[b:h-b, b:w-b], p
def _prof_en(d, x, y, r=.05):
    h, w = d.shape; a = d[max(0, int((y-r)*h)):int((y+r)*h)+1, max(0, int((x-r)*w)):int((x+r)*w)+1]; return float(np.median(a)) if a.size else .4

# ── trayectoria ────────────────────────────────────────────────────────────────────────────────────────────────
Tray = collections.namedtuple('Tray', 'z T P K th fo piv')
def trayecto(s, q, n, piv):
    """arreglos por cuadro: z zoom, T desplazamiento del plano de foco (px), P paralaje (px por unidad de profundidad), K escala extra por profundidad, th giro°, fo foco 0..1"""
    W, H, U = s.W, s.H, s.U; M = set(str(q.get('mov', 'empuje')).replace(' ', '').split('+')); t = np.arange(n)/max(1, n-1); corto = n <= 8
    par = q.get('par', 0 if str(q['img']).startswith('placa_') else PAR.get(q['img'], 1)); sem = q.get('sem', zlib.crc32(f"{q['img']}|{q.get('s', 0)}".encode()) % 99991)
    z = np.ones(n); T = np.zeros((n, 2)); k = q.get('frena', VIVO['frena']); zk = q.get('zk', VIVO['zk'])
    def frac(k): u = _asienta(t, k); return .45+.55*u if corto else u
    if 'empuje' in M: a, b = q.get('z', (1.0, 1.09)); b = a+(b-a)*zk; z = a+(b-a)*frac(k)
    elif 'retro' in M: a, b = q.get('z', (1.0, 1.09)); a, b = max(a, b), min(a, b); a = b+(a-b)*zk; z = a+(b-a)*frac(k)
    elif 'golpe' in M: a, b = q.get('z', (1.0, 1.20)); m = int(np.clip(q.get('dura_golpe', 7), 4, 12)); z = a+(b-a)*(_golpe(n, q.get('en', 0), m)*.50+.50*t)*1.15
    elif q.get('z'): z = np.full(n, float(np.max(q['z'])))
    if 'deriva' in M: u = frac(q.get('frena_d', 1.3))-.5; T += u[:, None]*np.float64([q.get('dx', .022)*W, q.get('dy', 0)*H])
    if 'sube' in M: T[:, 1] += (frac(q.get('frena_d', 1.7))-.5)*abs(q.get('dy', .035))*H           # la cámara sube: la imagen baja
    if 'baja' in M: T[:, 1] -= (frac(q.get('frena_d', 1.7))-.5)*abs(q.get('dy', .035))*H
    ve = q.get('vel', VIVO['vel'])
    if ve and 'deriva' not in M and n > 5: T[:, 0] += (1 if sem % 2 else -1)*ve*W*(np.arange(n)-(n-1)/2)/24      # deriva constante hasta el corte
    P = T*1.2; mano = q.get('mano', 1)*VIVO['mano']; th = np.zeros(n)
    if mano:                                                                                       # cámara en mano: ruido lento, sin periodo
        R = np.stack([_ruido(sem+j, n, 14)*.70+_ruido(sem+7+j, n, 5)*.30 for j in range(2)], 1); R *= min(1, 2.0/max(np.abs(R).max(), 1e-6))*.00115*mano*U*(1.15 if s.V else 1)
        T = T+R; P = P+R*1.3; th = np.clip(_ruido(sem+20, n, 21), -2, 2)*.045*mano; z = z*(1+np.clip(_ruido(sem+31, n, 26), -2, 2)*.0006*mano)
    ven = q.get('ventanilla', 1) if q.get('vida', 1) else 0
    if ven: T = T+np.stack([_ruido(sem+40+j, n, .9) for j in range(2)], 1)*.13*ven*U/1080
    K = .9*(z/((z.max()+z.min())/2)-1); fo = np.ones(n)
    if 'foco' in M or q.get('foco'): fo = suave((np.arange(n)+1-q.get('foco_ini', 0))/max(1, q.get('foco_dura', 11)))**.8; z = z*(1+.010*(1-fo))      # el lente «respira» al enfocar
    alc = float(np.hypot(*np.ptp(P, 0)))+float(np.ptp(K))*float(np.hypot(W, H))*.5+1e-6; g = min(1, .038*W/alc)*par             # tope: lo cercano ≤ 2.5 % del ancho más que el fondo
    return Tray(z, T, P*g, K*g, th, fo, piv)
def _muestra(tr, g, ox, oy, e, k0):
    """de pantalla (px desde el centro) a imagen (px de la fuente desde el centro del encuadre). k0 = px de pantalla por px de fuente a zoom 1"""
    a = np.deg2rad(tr.th[g]); c, sn = np.cos(a), np.sin(a); x = ox-tr.piv[0]-tr.T[g, 0]-tr.P[g, 0]*e; y = oy-tr.piv[1]-tr.T[g, 1]-tr.P[g, 1]*e; z = tr.z[g]*(1+tr.K[g]*e)
    return ((c*x-sn*y)/z+tr.piv[0])/k0, ((sn*x+c*y)/z+tr.piv[1])/k0

# ── capas ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _llena(im, m):
    """push-pull: rellena donde m=0 con lo que hay alrededor (im float32 HxWxC, m float32 0..1)"""
    h, w = m.shape[:2]; x = im*m[..., None]
    if min(h, w) <= 4 or m.min() > .999: return x/np.maximum(m[..., None], 1e-4)
    t = ((w+1)//2, (h+1)//2); a = cv2.resize(x, t, interpolation=cv2.INTER_AREA); b = cv2.resize(m, t, interpolation=cv2.INTER_AREA); a = a[..., None] if a.ndim == 2 else a
    r = _llena(a/np.maximum(b, 1e-4)[..., None], np.minimum(1, b*4)); r = cv2.resize(r, (w, h), interpolation=cv2.INTER_LINEAR); r = r[..., None] if r.ndim == 2 else r; return x+r*(1-m[..., None])
def _umbrales(d, df=None):
    """cortes de profundidad que caen sobre siluetas (salto grande a lo largo del contorno), no a media superficie"""
    x = cv2.resize(d, (512, 512*d.shape[0]//d.shape[1]), interpolation=cv2.INTER_AREA); e = np.ones((5, 5), np.uint8); g = cv2.dilate(x, e)-cv2.erode(x, e); R = []
    for t in np.arange(.08, .93, .02):
        m = (x > t).astype(np.uint8); c = (cv2.dilate(m, np.ones((3, 3), np.uint8))-m) > 0
        if c.sum() > 150 and .008 < m.mean() < .985: f = g[c]; R.append((float(f.mean()*(f > .10).mean()*min(1, c.sum()/500)), t, cv2.dilate((c & (g > .07)).astype(np.uint8), np.ones((9, 9), np.uint8)), c & (g > .07)))
    R.sort(key=lambda x: -x[0]); o = []
    for v, t, z, c in R:                                                                             # un corte por silueta: si repite el contorno de otro ya elegido, sobra
        if df is not None and abs(t-df) < .075: continue                                              # nunca partir al protagonista en dos (cabeza y torso)
        if v > .085 and len(o) < 3 and all(abs(t-a) > .10 and (zz[c] > 0).mean() < .55 for a, zz in o): o.append((t, z))
    return sorted(t for t, z in o)
def _difu(a, sg): return cv2.GaussianBlur(a, (0, 0), sg)
def _el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*int(r)+1,)*2)
def capas(im, d, alc, df=None):
    """→ lista de lejos a cerca: {'im' BGR premultiplicado, 'a' alfa|None, 'd' campo de profundidad a 1/8, 'm' profundidad media, 'c' caja}"""
    h, w = d.shape; u = max(w, h)/2048; Q = _umbrales(d, df); L = []; esc = 8; t8 = (max(8, w//esc), max(8, h//esc)); uno = np.ones((3, 3), np.uint8); hf = (w//2, h//2)
    f = im.astype(np.float32); fh = cv2.resize(f, hf, interpolation=cv2.INTER_AREA); v_ = np.ones((2*round(5*u)+1,)*2, np.uint8); mx, mn = cv2.dilate(d, v_), cv2.erode(d, v_); gr = mx-mn; d = np.where(gr > .07, np.where(d > mn+.42*gr, mx, mn), d)       # en la silueta cada píxel es del lado cercano o del lejano: nada de laderas
    q4 = lambda a: cv2.resize(a, (w//4, h//4), interpolation=cv2.INTER_AREA); am = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR)
    if Q:                                                                                           # ancho del borde: 0 = filo nítido, 1 = borde ya desenfocado por el lente
        lum = _difu(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), 1.0*u+.2); gl = cv2.magnitude(cv2.Sobel(lum, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(lum, cv2.CV_32F, 0, 1, scale=.125)); l4 = q4(lum)
        con = cv2.dilate(l4, _el(6*u+1))-cv2.erode(l4, _el(6*u+1)); pico = cv2.dilate(q4(cv2.dilate(gl, np.ones((5, 5), np.uint8))), _el(3*u+1)); an4 = np.clip((con/np.maximum(pico, .6)-9*u)/(16*u), 0, 1).astype(np.float32); pe4 = np.clip((con-6)/30, 0, 1).astype(np.float32)
    X = []; med = lambda a: cv2.resize(a.astype(np.uint8), hf, interpolation=cv2.INTER_NEAREST).astype(np.float32); re_ = lambda m, s_: am(_difu(_llena(fh, med(m)), s_))
    f4 = cv2.resize(im, (w//4, h//4), interpolation=cv2.INTER_AREA); hp = f-_difu(f, 1.2); gn = np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32); gn = _difu(gn, .7)*2.4*float(np.clip(np.median(np.abs(hp))*1.48, .3, 4))
    def fondo_(m):                                                                                   # relleno del fondo: continúa las líneas (Telea a 1/4) y lleva grano
        k = (cv2.resize(m.astype(np.uint8), (w//4, h//4), interpolation=cv2.INTER_NEAREST) == 0).astype(np.uint8); x = cv2.inpaint(f4, k, 5, cv2.INPAINT_TELEA); x = np.where(k[..., None] > 0, cv2.GaussianBlur(x, (0, 0), 1.3), x); return cv2.resize(x, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)+gn[..., None]
    for c_ in Q:                                                                                     # cada corte: alfa del frente (A), su color (col), fondo reconstruido (re) y dónde usarlo (kb)
        F = (d > c_).astype(np.uint8); bo = ((cv2.dilate(F, uno)-F) & (gr > .07)).astype(np.uint8); z4 = (q4(bo*255) > 0).astype(np.uint8); bf = (q4(bo*255).astype(np.float32)/255)*pe4; sg = max(6., 26*u); anc = am(suave((_difu(bf*an4, sg)/np.maximum(_difu(bf, sg), 1e-5)-.24)/.2).astype(np.float32)); cerca = np.clip(am(_difu(cv2.dilate(z4, _el((alc*1.8+44*u)/4)).astype(np.float32), 2.5)), 0, 1)
        hue = cv2.dilate(F, _el(11*u+1)); m0 = 1-cv2.dilate(hue, _el(3)); m1 = zo = None; re = fondo_(m0); kb = _difu(hue.astype(np.float32), 1.6*u+.3)*cerca; a = suave((d-(c_-.03))/.06).astype(np.float32); A = _difu(a, 1.1*u)
        nu = cv2.erode(F, _el(1.6*u)); kf = (1-_difu(nu.astype(np.float32), .8*u))*(gr > .07)*(1-anc); col = f*(1-kf[..., None])+re_(nu, .6)*kf[..., None]       # filo nítido: el color del frente se estira hacia afuera para no arrastrar orla del fondo
        z8 = cv2.dilate(bo, _el(6.5*u+1)).astype(np.float32); zs = _difu(z8, 1.2*u)*(1-anc); F6 = re_(cv2.erode(F, _el(7*u+1)), 1.0); Dv = F6-re; q2 = (Dv*Dv).sum(2); av = np.clip(((_difu(f, .8*u)-re)*Dv).sum(2)/np.maximum(q2, 1), 0, 1); av = _difu(suave((av-.22)/.60).astype(np.float32), .6*u); co = suave((q2-120)/900)*zs       # filo nítido: la profundidad cae unos px afuera; el color dice dónde está de verdad
        A = A*(1-co)+av*co; k = ((1-suave((av-.70)/.28))*co)[..., None]; col = col*(1-k)+F6*k; del z8, F6, Dv
        if (anc[bo > 0] > .5).mean() > .02:                                                         # filo borroso: se despega por color. I = αF+(1-α)B, con F y B extendidos desde fuera de la zona borrosa
            zo = np.clip(am(_difu(cv2.dilate(z4, _el(56*u/4)).astype(np.float32), 2.5)), 0, 1)*anc; R4 = lambda m, r_, op: cv2.resize(op(cv2.resize(m, (w//4, h//4), interpolation=cv2.INTER_NEAREST), _el(r_/4)), (w, h), interpolation=cv2.INTER_NEAREST)
            m1 = 1-R4(F, 40*u, cv2.dilate); Bg = _difu(fondo_(m1), 2.5); Fg = re_(R4(F, 26*u, cv2.erode), 2.5); D = Fg-Bg; q2 = (D*D).sum(2); ac = _difu(np.clip(((_difu(f, 2*u)-Bg)*D).sum(2)/np.maximum(q2, 1), 0, 1).astype(np.float32), 4*u); ac = suave((ac-.04)/.92).astype(np.float32); co = suave((q2-60)/500); ac = ac*co+_difu(a, 9*u)*(1-co); ac = np.maximum(ac, _difu(R4(F, 14*u, cv2.erode).astype(np.float32), 5*u))       # bien adentro del contorno siempre es opaco, diga lo que diga el color
            A = A*(1-zo)+ac*zo; kb = kb*(1-zo)+np.maximum(_difu(R4(F, 36*u, cv2.dilate).astype(np.float32), 4*u), hue)*cerca*zo; re = re*(1-zo[..., None])+(Bg+gn[..., None])*zo[..., None]; k = ((1-suave((ac-.75)/.25))*zo)[..., None]; col = col*(1-k)+Fg*k
        X.append((np.clip(A, 0, 1).astype(np.float32), col, re, kb[..., None].astype(np.float32), m0, m1, zo))
    for j in range(len(Q)+1):
        lo = Q[j-1] if j else -1; hi = Q[j] if j < len(Q) else 9; col = X[j-1][1] if j else f
        A = X[j-1][0] if j else None
        if j < len(Q):
            _, _, re, kb, m0, m1, zo = X[j]; col = col*(1-kb)+re*kb
            if j:                                                                                    # el alfa de esta capa sigue detrás del frente con lo que tenga al lado: si ahí no hay nada suyo, queda vacío
                ah = cv2.resize(A, hf, interpolation=cv2.INTER_AREA)[..., None]; al = lambda m: am(_llena(ah, med(m))[..., 0]); fi = al(m0); fi = fi if m1 is None else fi*(1-zo)+al(m1)*zo; A = A*(1-kb[..., 0])+suave((fi-.2)/.6)*kb[..., 0]
        ok = ((d > lo) & (d <= hi) & (gr < .10)).astype(np.float32); ok8 = cv2.resize(ok, t8, interpolation=cv2.INTER_AREA); dd = cv2.resize(np.clip(d, max(lo, 0), min(hi, 1))*ok, t8, interpolation=cv2.INTER_AREA); ok8[ok8 < .05] = 0
        dd = np.where(ok8 > 0, dd/np.maximum(ok8, 1e-3), 0).astype(np.float32); m = float((dd*ok8).sum()/ok8.sum()) if ok8.sum() > 1 else float(np.clip((max(lo, 0)+min(hi, 1))/2, 0, 1)); dd = _difu(_llena(dd[..., None], np.minimum(1, ok8*2).astype(np.float32))[..., 0], (22 if j else 30)*u/esc)
        if j == 0: L.append({'im': np.clip(col+.5, 0, 255).astype(np.uint8), 'a': None, 'd': dd, 'm': m, 'c': (0, 0, w, h)}); continue
        A = A.astype(np.float32); ys, xs = np.where(A[::4, ::4] > .004); c = (0, 0, w, h) if not len(xs) else (max(0, xs.min()*4-8), max(0, ys.min()*4-8), min(w, xs.max()*4+12), min(h, ys.max()*4+12))
        L.append({'im': np.clip(col*A[..., None]+.5, 0, 255).astype(np.uint8), 'a': (A*255+.5).astype(np.uint8), 'd': dd, 'm': m, 'c': c})
    return L, Q

# ── lente ──────────────────────────────────────────────────────────────────────────────────────────────────────
def _disco(r): n = int(np.ceil(r))+1; y, x = np.mgrid[-n:n+1, -n:n+1]; k = np.clip(r+.5-np.hypot(x, y), 0, 1).astype(np.float32); return k/k.sum()
def bokeh(im, r, luces=True):
    """desenfoque de lente (disco): los tubos y focos crecen como discos, no como niebla. r en px"""
    if r < .5: return im
    h, w = im.shape[:2]
    if r < 5: return cv2.GaussianBlur(im, (0, 0), r*.55)
    e = 4 if r >= 9 else 2; p = cv2.resize(im, (w//e, h//e), interpolation=cv2.INTER_AREA).astype(np.float32)
    if luces: p = cv2.pow(np.maximum(cv2.filter2D(cv2.pow(p/255, 2.4), -1, _disco(r/e), borderType=cv2.BORDER_REFLECT), 0), 1/2.4)*255
    else: p = cv2.filter2D(p, -1, _disco(r/e), borderType=cv2.BORDER_REFLECT)
    return np.clip(cv2.resize(cv2.GaussianBlur(p, (0, 0), .8), (w, h), interpolation=cv2.INTER_CUBIC), 0, 255).astype(np.uint8)
def _enfoca(c, f0, A):
    """una capa vista con el foco en la profundidad f0. A = radio (px de fuente) por unidad de profundidad"""
    d = c['d']; r = np.abs(d-f0)*A; v = r if c['a'] is None else r[cv2.resize(c['a'], d.shape[::-1], interpolation=cv2.INTER_AREA) > 60]; R = float(np.percentile(v, 92)) if v.size else 0.
    if R < .6: return c['im'], c['a']
    b = bokeh(c['im'], R, c['a'] is None); a = None if c['a'] is None else bokeh(c['a'], R, False); k = np.clip(r/R, 0, 1).astype(np.float32); h, w = c['im'].shape[:2]
    if k.min() < .75: k = cv2.resize(k, (w, h), interpolation=cv2.INTER_LINEAR); b = cv2.blendLinear(b, c['im'], k, 1-k); a = None if a is None else cv2.blendLinear(a, c['a'], k, 1-k)
    return b, a

# ── vida ───────────────────────────────────────────────────────────────────────────────────────────────────────
def _prepara_vida(s, q, n, tr):
    sem = zlib.crc32(f"v{q['img']}{q.get('s', 0)}".encode()) % 99991; r = np.random.default_rng(sem); v = {}; W, H, U = s.W, s.H, s.U; P = []; u = U/1080
    for j in range(int(q.get('polvo', 1)*64)):
        d = r.uniform(.15, 1.3); a = (.8+2.6*r.random()**2.2)*u*(1+1.8*max(0, d-.7)); x = r.uniform(-.05, 1.05)*W+np.cumsum(r.normal(.10, .22)*u+_ruido(sem+j, n, 20)*.10*u); y = r.uniform(-.05, 1.05)*H+np.cumsum(r.normal(-.03, .16)*u+_ruido(sem+500+j, n, 20)*.10*u)
        k = _disco(a); k = cv2.copyMakeBorder(k/k.max(), 2, 2, 2, 2, cv2.BORDER_CONSTANT); k = cv2.GaussianBlur(k, (0, 0), .6+.15*a); P.append((x+tr.T[:, 0]+tr.P[:, 0]*d*1.6, y+tr.T[:, 1]+tr.P[:, 1]*d*1.6, k, r.uniform(16, 46)*(.6 if a > 3*u else 1), .72+.14*np.clip(_ruido(sem+900+j, n, 9), -2, 2)))
    v['P'] = P; h, w = int(H/12*1.5), int(W/12*1.5); b = lambda sg, k: cv2.GaussianBlur(np.random.default_rng(sem+k).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sg, borderType=cv2.BORDER_REFLECT); x = b(min(h, w)*.13, 1); y = b(min(h, w)*.05, 2); v['B'] = np.clip(.5+.23*(x/x.std()+.45*y/y.std()), 0, 1)
    f = _ruido(sem+77, n, 2.2)*.6+_ruido(sem+78, n, 11)*.5; ca = np.convolve((np.random.default_rng(sem+79).random(n) < .035).astype(float), [.8, 1, .35], 'full')[:n]; v['F'] = np.clip(f/2.0, -1, .8)*.022-ca*.034; return v
def vida(s, q, f, g, v, k):
    W, H = s.W, s.H; p = cv2.resize(f, (W//12, H//12), interpolation=cv2.INTER_AREA).astype(np.float32); luz = cv2.GaussianBlur(p, (0, 0), min(W, H)/12*.11, borderType=cv2.BORDER_REPLICATE)
    if q.get('bruma', 1):
        h, w = H//12, W//12; t = cv2.warpAffine(v['B'], np.float32([[1, 0, -w*.05-g*.055], [0, 1, -h*.2-g*.012]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        a = (.012+.062*t*k*q.get('bruma', 1))[..., None]; x = (luz*.75+luz.mean((0, 1))*.45+10)*a*2.1; f = cv2.add(f, np.clip(cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC), 0, 40).astype(np.uint8))
    if q.get('polvo', 1):
        L = luz.mean(2)/255
        for x, y, kn, am, va in v['P']:
            X, Y = x[g], y[g]; ix, iy = int(np.floor(X)), int(np.floor(Y)); r = kn.shape[0]//2
            if ix-r-1 < 0 or iy-r-1 < 0 or ix+r+2 >= W or iy+r+2 >= H: continue
            l = min(1., L[min(iy//12, L.shape[0]-1), min(ix//12, L.shape[1]-1)]*2.6+.05); c = cv2.warpAffine(kn, np.float32([[1, 0, X-ix], [0, 1, Y-iy]]), kn.shape[::-1], flags=cv2.INTER_LINEAR)*am*va[g]*l*k*1.15
            z = f[iy-r:iy+r+1, ix-r:ix+r+1]; z[:] = np.clip(z+c[..., None]*np.float32([.92, 1., 1.]), 0, 255).astype(np.uint8)
    if q.get('tubo'): f = cv2.convertScaleAbs(f, alpha=1+float(v['F'][g])*q['tubo']*k)
    return f

# ── la escena ──────────────────────────────────────────────────────────────────────────────────────────────────
def _plano(s, q, n):
    """todo lo que no cambia entre cuadros"""
    V = s.V; W, H = s.W, s.H; i = q['img']; im, d, ruta = _lee(i); h, w = im.shape[:2]; m = _manif(i); as_ = W/H
    cx, cy = q.get('encv', (m.get('cx', .5), .5)) if V else q.get('enc', (.5, m.get('cy', .5))); zb = max(1., q.get('zbv', q.get('zb', 1.)) if V else q.get('zb', 1.)); fw, fh = (w, w/as_) if w/as_ <= h else (h*as_, h)       # encuadre completo a zoom 1
    sx, sy = q.get('suj') or m.get('suj') or (min(max(cx, .3), .7), min(max(cy, .35), .75)); df = _prof_en(d, sx, sy)
    ex = np.array([-1, 0, 1, -1, 1, -1, 0, 1])*W/2; ey = np.array([-1, -1, -1, 0, 0, 1, 1, 1])*H/2; dmin, dmax = float(d.min())-df, float(d.max())-df; pv = q.get('piv'); piv = np.float64([(pv[0]-.5)*W, (pv[1]-.5)*H]) if pv else np.zeros(2); tr = trayecto(s, q, n, piv)
    while True:                                                                                     # el encuadre se cierra lo justo para que la cámara nunca vea la orilla
        bw, bh = fw/zb, fh/zb; X, Y = min(max(cx*w, bw/2), w-bw/2), min(max(cy*h, bh/2), h-bh/2); k0 = W/bw; R = [_muestra(tr, g, ex, ey, e, k0) for g in range(n) for e in (dmin, dmax)]
        x0, x1 = min(a.min() for a, b in R), max(a.max() for a, b in R); y0, y1 = min(b.min() for a, b in R), max(b.max() for a, b in R)
        if x1-x0 <= w-3 and y1-y0 <= h-3: X = min(max(X, 1.5-x0), w-1.5-x1); Y = min(max(Y, 1.5-y0), h-1.5-y1); break
        zb *= 1.004
        if zb > 2: avisa(f'{i}: el movimiento no cabe en la imagen'); break
    amp = k0*float(tr.z.max())
    if amp > 1.35: avisa(f'{i} {"9:16" if V else "16:9"}: ampliación {amp:.2f}× (> 1.35): va a verse blanda; baja z o zb')
    a0, b0, a1, b1 = max(0, int(X+x0-6)), max(0, int(Y+y0-6)), min(w, int(X+x1+8)), min(h, int(Y+y1+8)); r = min(1., amp*1.15) if amp < .8 else 1.      # recorte de trabajo
    cor = lambda a: (a[b0:b1, a0:a1] if r == 1 else cv2.resize(a[b0:b1, a0:a1], None, fx=r, fy=r, interpolation=cv2.INTER_AREA)).copy()
    alc = float(np.abs(tr.P).max()*.7+np.abs(tr.K).max()*max(W, H)*.35)/k0*r; par = float(np.abs(tr.P).max()+np.abs(tr.K).max()*1000) > .3; hay = par or bool(q.get('dof')) or isinstance(q.get('foco'), (tuple, list)); clave = (ruta, os.path.getmtime(ruta), a0, b0, a1, b1, r, W, hay, round(alc/6))
    C = s.__dict__.setdefault('_foto_capas', collections.OrderedDict())
    if clave not in C:
        x, y = cor(im), cor(d).astype(np.float32); C[clave] = capas(x, y, alc, df) if hay else ([{'im': x, 'a': None, 'd': cv2.resize(y, (max(8, x.shape[1]//8), max(8, x.shape[0]//8)), interpolation=cv2.INTER_AREA), 'm': df, 'c': (0, 0, x.shape[1], x.shape[0])}], [])
        while len(C) > 3: C.popitem(False)
    C.move_to_end(clave); L, Q = C[clave]; o = dict(L=L, Q=Q, df=df, ox=(X-a0)*r, oy=(Y-b0)*r, k0=k0/r, amp=amp, zb=zb)
    if par:                                                                                         # goma: cuánto se estira el campo dentro de una misma capa; si pasa, baja el paralaje, y si ni así, 2D
        est = 0.
        for c in L:
            g_ = np.hypot(cv2.Sobel(c['d'], cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(c['d'], cv2.CV_32F, 0, 1, scale=.125))/8; g_ = g_ if c['a'] is None else g_[cv2.resize(c['a'], g_.shape[::-1], interpolation=cv2.INTER_AREA) > 40]
            if g_.size: est = max(est, float(np.percentile(g_, 99.7))*alc)
        o['goma'] = est
        if est > .22:
            f_ = .22/est; f_ = 0 if f_ < .3 else f_; avisa(f'{i}: paralaje con estirón {est:.2f}; '+(f'bajado a {f_:.2f}' if f_ else 'se queda en 2D con curva')); tr = tr._replace(P=tr.P*f_, K=tr.K*f_)
    o['tr'] = tr; o['v'] = _prepara_vida(s, q, n, tr) if q.get('vida', 1) else None
    gx, gy = np.meshgrid((np.arange(-1, W//8+2)+.5)*8-W/2, (np.arange(-1, H//8+2)+.5)*8-H/2); o['gx'], o['gy'] = gx.astype(np.float32), gy.astype(np.float32)
    if 'uno' in (q.get('tinte'), q.get('de')) or q.get('mate'):                                     # mate del protagonista: tinte 'uno' y texto detrás
        ma = mate(i); b = _orilla(ruta, ma.shape[1]); o['ma'] = cor(ma[b:ma.shape[0]-b, b:ma.shape[1]-b]); o['mj'] = int(np.argmin([abs(c['m']-df) for c in L]))
    return o
def _mapas(o, c, g):
    """mapas de remuestreo de una capa (se calculan a 1/8 y se amplían: el campo es suave)"""
    tr, k0 = o['tr'], o['k0']; dd = c['d']; h, w = c['im'].shape[:2]; e = c['m']-o['df']
    if abs(tr.P[g]).max() > .02 or abs(tr.K[g]) > 2e-5:
        for _ in range(2): x, y = _muestra(tr, g, o['gx'], o['gy'], e, k0); e = cv2.remap(dd, ((x+o['ox'])*dd.shape[1]/w-.5).astype(np.float32), ((y+o['oy'])*dd.shape[0]/h-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)-o['df']
    x, y = _muestra(tr, g, o['gx'], o['gy'], e, k0); return (x+o['ox']-.5).astype(np.float32), (y+o['oy']-.5).astype(np.float32)
def _amplia(m, W, H): a = cv2.resize(m, (m.shape[1]*8, m.shape[0]*8), interpolation=cv2.INTER_LINEAR); return a[8:8+H, 8:8+W]
def _compone(s, o, g, L):
    W, H = s.W, s.H; f = None; ma = mt = None                       # ma: solo el protagonista visible (tinte) · mt: él y todo lo que tiene delante (texto detrás)
    for j, c in enumerate(L):
        x, y = _mapas(o, c, g); a0, b0, a1, b1 = 0, 0, W, H
        if c['a'] is not None:                                                                       # solo la caja donde vive la capa
            ys, xs = np.where((x > c['c'][0]-6) & (x < c['c'][2]+6) & (y > c['c'][1]-6) & (y < c['c'][3]+6))
            if not len(xs): continue
            a0, a1 = max(0, (int(xs.min())-2)*8), min(W, (int(xs.max())+2)*8); b0, b1 = max(0, (int(ys.min())-2)*8), min(H, (int(ys.max())+2)*8)
            if a1 <= a0 or b1 <= b0: continue
        v = (slice(b0//8, (b1+7)//8+2), slice(a0//8, (a1+7)//8+2)); X, Y = cv2.convertMaps(_amplia(x[v], a1-a0, b1-b0), _amplia(y[v], a1-a0, b1-b0), cv2.CV_16SC2); t = cv2.remap(c['im'], X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if c['a'] is None: f = t
        else:
            A = 255-cv2.remap(c['a'], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); z = f[b0:b1, a0:a1]; z[:] = cv2.add(cv2.multiply(z, cv2.merge([A]*3), scale=1/255), t)
            if ma is not None: z = ma[b0:b1, a0:a1]; z[:] = cv2.add(cv2.multiply(z, A, scale=1/255), cv2.multiply(cv2.remap(o['ma'], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 255-A, scale=1/255)); z = mt[b0:b1, a0:a1]; z[:] = cv2.max(z, 255-A)
        if 'ma' in o and j == o['mj']: ma = np.zeros((H, W), np.uint8); ma[b0:b1, a0:a1] = cv2.remap(o['ma'], X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); mt = ma.copy()
    return f, ma, mt
def _barrido(s, f, tr, g, n):
    """desenfoque de movimiento con obturador de 200°, solo si el cuadro se mueve de verdad (golpes, derivas rápidas)"""
    if n < 2: return f
    a, b = (g-1, g) if g else (0, 1); W, H = s.W, s.H; dz = tr.z[b]/tr.z[a]-1; dT = tr.T[b]-tr.T[a]; v = abs(dz)*np.hypot(W, H)/2+np.hypot(*dT)
    if v < 7: return f
    for k in (1, 2, 4):                                                                              # 8 muestras en 3 pasadas
        o = .56/8*k; z = 1+dz*o; cx, cy = W/2+tr.piv[0], H/2+tr.piv[1]; f = cv2.addWeighted(f, .5, cv2.warpAffine(f, np.float32([[z, 0, cx*(1-z)+dT[0]*o], [0, z, cy*(1-z)+dT[1]*o]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, 0)
    return f
def _plan(s, q, n):
    P = s.__dict__.setdefault('_foto_plan', collections.OrderedDict()); k = (id(q), n)
    if k not in P:
        P[k] = _plano(s, q, n)
        while len(P) > 3: P.popitem(False)
    P.move_to_end(k); return P[k]
def _prof_nom(o, x):
    if isinstance(x, (int, float)): return float(x)
    return {'fondo': min(c['m'] for c in o['L']), 'sujeto': o['df'], 'frente': max(float(c['d'].max()) for c in o['L'])}[x]
def foto(s, q, g, n):
    """{'e':'foto','img':id,'mov':'empuje+deriva', ...}
    ENCUADRE  enc/encv=(x,y) centro 0..1 · zb/zbv zoom base ≥1 · suj=(x,y) dónde está el protagonista (fija el plano que no se mueve) · piv=(x,y) punto de pantalla al que empuja
    MOV       empuje|retro z=(1,1.09) frena=2.6 · deriva dx=.022 dy=0 frena_d=1.3 · sube|baja dy=.035 · golpe z=(1,1.2) en=0 dura_golpe=7 · foco (foco_ini=0 foco_dura=11 foco_max=.017) o foco=('fondo','sujeto') · quieto
    CAPAS     par=1 (0 = 2D; las placa_* nacen en 0) · dof=0..1 desenfoca lo que no está a la altura del sujeto (dof_en='sujeto'|'fondo'|'frente'|0..1)
    MANO/VIDA mano=1 · vida=1 (0 apaga todo) · polvo=1 · bruma=1 · tubo=0 · ventanilla=1
    COLOR     tinte=None|'gris'|'uno'|'morado' · de=(tinte de salida) ini=0 dura=0 (0 = ya puesto) · exp=1 · vin=.45
    TEXTO     mate=1 deja en s.mate al protagonista y lo que tenga delante, con la cámara de este cuadro"""
    s.mate = None; o = _plan(s, q, n); g = min(g, n-1); tr = o['tr']; L = o['L']; fo = float(tr.fo[g]); pf = q.get('foco') if isinstance(q.get('foco'), (tuple, list)) else None; A = q.get('foco_max', .017)*s.U/o['k0']
    if pf or q.get('dof'):
        if pf: a, b = (_prof_nom(o, x) for x in pf); en = a+(b-a)*fo; am = max(A*2.2*(1-fo if pf[1] == 'sujeto' else 1), q.get('dof', 0)*A*1.6)       # al llegar al sujeto la foto queda como se tomó
        else: en = _prof_nom(o, q.get('dof_en', 'sujeto')); am = q['dof']*A*1.6
        k = (round(en, 4), round(am, 2))
        if o.get('dk') != k:
            o['dk'] = k; o['dL'] = []
            for c in L: i_, a_ = _enfoca(c, en, am); R = 0 if i_ is c['im'] else int(am)+8; o['dL'].append({**c, 'im': i_, 'a': a_, 'c': (c['c'][0]-R, c['c'][1]-R, c['c'][2]+R, c['c'][3]+R)})
        L = o['dL']
    f, ma, mt = _compone(s, o, g, L); f = _barrido(s, f, tr, g, n)
    if not pf and fo < .995: f = bokeh(f, A*o['k0']*(1-fo))
    f = revela(s, f, q)
    f = tintes.aplica(s, f, q, g, ma)
    if q.get('exp', 1) != 1: f = cv2.convertScaleAbs(f, alpha=q['exp'])
    if o['v'] is not None: f = vida(s, q, f, g, o['v'], q.get('vida', 1))
    vn = q.get('vin', .42)
    if vn: f = cv2.multiply(f, s.memo(('foto_vin', vn), lambda: cv2.convertScaleAbs(s.vi3, alpha=vn, beta=255*(1-vn))), scale=1/255)
    if q.get('mate') and mt is not None: h_ = cv2.morphologyEx(cv2.resize(mt, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA), cv2.MORPH_CLOSE, _el(5*s.U/1080), borderType=cv2.BORDER_REPLICATE); s.mate = cv2.max(mt, cv2.resize(cv2.erode(h_, _el(1)), (s.W, s.H), interpolation=cv2.INTER_LINEAR)).astype(np.float32)/255       # cierra el hilo entre el protagonista y quien lo tapa
    return f

# ── mate del protagonista ──────────────────────────────────────────────────────────────────────────────────────
def mate(i, fuerza=False):
    """gen/mate/<id>.png del tamaño de la imagen (255 = protagonista). GrabCut sembrado con la profundidad + refinado guiado. Se rehace si la imagen cambia."""
    p = prof.ruta(i); o = f'{B}/gen/mate/{i}.png'; im = prof.lee(p); H, W = im.shape[:2]
    if not fuerza and os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(p):
        a = cv2.imread(o, 0)
        if a is not None and a.shape == (H, W): return a
    d = cv2.resize(prof.mapa(i), (W, H)); m = _manif(i); sx, sy = m.get('suj') or (.5, .55); df = _prof_en(d, sx, sy, .04); Q = [0]+_umbrales(d, df)+[1.01]; lo = max([t for t in Q if t < df-.02] or [0]); hi = min(t for t in Q if t > df+.02)
    w = 640; h = round(H*w/W); ab = prof.abre(im); x = cv2.resize(ab, (w, h), interpolation=cv2.INTER_AREA); dd = cv2.resize(d, (w, h), interpolation=cv2.INTER_AREA); k = _el; s_ = cv2.morphologyEx(((dd > lo) & (dd < hi)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((23, 23), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(s_); l = lab[int(sy*h), int(sx*w)] or 1+int(np.argmax(st[1:, 4])); s_ = (lab == l).astype(np.uint8); nu = cv2.erode(s_, k(5)) > 0
    M = np.full((h, w), cv2.GC_BGD, np.uint8); M[cv2.dilate(s_, k(7)) > 0] = cv2.GC_PR_BGD; M[s_ > 0] = cv2.GC_PR_FGD; M[nu] = cv2.GC_FGD; M[(dd >= hi) & ~nu] = cv2.GC_BGD; gu = f'{B}/gen/mate/{i}_guia.json'
    if os.path.exists(gu):                                                                           # guía a mano (coordenadas 0..1): 'mas' es del protagonista, 'menos' no; solo vale si la foto sigue siendo la misma
        gu = json.load(open(gu)); mi = cv2.cvtColor(cv2.resize(ab, (16, 16), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(float).ravel()
        if np.corrcoef(mi, np.float64(gu['firma']))[0, 1] > .985: [cv2.fillPoly(M, [np.int32(np.float64(c)*[w, h])], v) for z, v in (('mas', cv2.GC_FGD), ('menos', cv2.GC_BGD)) for c in gu[z]]
        else: avisa(f'mate {i}: la foto cambió, la guía a mano ya no aplica')
    cv2.grabCut(x, M, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK); a = np.isin(M, (1, 3)).astype(np.uint8); a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_OPEN, k(2)), cv2.MORPH_CLOSE, k(3))
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1+int(np.argmax(st[1:, 4]))).astype(np.float32); a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(ab, cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    a = cv2.ximgproc.guidedFilter(g, np.clip(a, 0, 1).astype(np.float32), 9, 2e-4); a = (np.clip((a-.18)/.64, 0, 1)*255).astype(np.uint8); os.makedirs(B+'/gen/mate', exist_ok=True); t = o[:-4]+f'.{os.getpid()}.png'; cv2.imwrite(t, a); os.replace(t, o); return a

ESCENAS = {'foto': foto}


def revela(s, f, q):
    """v5 · revelado más abierto: sube medios hacia una media `luzo` (def. 92), quita verde de las sombras, calienta un poco y baja saturación.
    rev=0 lo apaga. La curva se calcula con el primer cuadro del plano y se queda fija."""
    if q.get('rev', 1) == 0: return f
    def lut():
        p = cv2.resize(f, (s.W//8, s.H//8), interpolation=cv2.INTER_AREA); m = max(8., float(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY).mean()))
        ga = float(np.clip(math.log(q.get('luzo', 80)/255)/math.log(m/255), .58, 1.0)); x = np.arange(256, dtype=np.float32)/255
        y = x**ga; y = y*(1-.04)+.04*x                                   # medios arriba, negros casi en su sitio
        sm = np.clip(1-x/.45, 0, 1)                                      # peso de sombras
        b = y-.012*sm; gch = y-.030*sm; r = y+.010*sm+.012*np.sin(np.pi*x)   # menos verde abajo, piel algo más cálida
        return np.clip(np.stack([b, gch, r], 1)*255+.5, 0, 255).astype(np.uint8).reshape(256, 1, 3)
    L = s.memo(('revela', id(q)), lut); f = cv2.LUT(f, L); k = q.get('satk', .78)
    if k != 1: f = cv2.addWeighted(f, k, cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 1-k, 0)
    return f
