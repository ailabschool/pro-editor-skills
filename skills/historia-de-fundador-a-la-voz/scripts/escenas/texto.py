"""texto.py · tipografía: capas 'sub', 'big', 'lados', 'recre' y 'chica' (esta la usa 'fuente' de coord.py).
Familia única: Inter variable (tamaño óptico 14 para lo chico, 32 para el bloque). Montserrat solo queda en el cierre de marca (objetos.py).
Todo está medido en la referencia (cuadros 1276x718; «x» = altura de la x). Resumen: x del subtítulo 2.9–3.0 % del alto, trazo/x .25–.28,
interlínea del bloque 1.51 x, hueco entre palabras .45–.51 x. El subtítulo aparece ENTERO en un solo cuadro; el bloque nace con opacidad + desenfoque + una subida corta.

MARCAS dentro de cualquier palabra (en 'w', 'r' o 'lados'):  *palabra* naranja de marca (UNA por bloque) · _palabra_ cursiva · ~palabra~ atenuada

sub    línea mínima centrada; cada palabra nace completa en su sitio final y las futuras no se ven.
       w · k  cuadro de entrada de cada palabra desde s · kf  cuadro ABSOLUTO de cada palabra (si viene, manda sobre k)
       y (.5 = centro de la x) · px (em / lado corto: .055 en 16:9, .060 en 9:16) · ancho (fracción máxima del renglón) · osc (gris oscuro sobre blanco)
       + corre=1  la línea se recentra con cada palabra (tarjetas negras de la referencia; apagado por omisión)
big    bloque apretado a un lado. r: renglones 'texto' o ('texto', escala). El renglón mayor manda; los chicos se encajan en los huecos de sus letras.
       lado 'd'|'i'|'c' · yh / yv centro del bloque · ph (em/alto, .118) · pv (em/ancho, .125) · paso (cuadros entre palabras, 5) · k / kf como en sub · osc, col, detras
       + rv renglones para vertical · detras='h' detrás de la persona solo en 16:9 · ladov · xa / xav orilla del bloque (fracción del ancho) · inter (.775 em)
       + ent 'suave' (13 cuadros) | 'rapida' (6). Sin decirlo: el renglón grande entra rápido y los demás suave, como en la referencia
       + ancla [x|None, …] por renglón chico · zoom (.05 en los centrados) · peso · '|' suelto abre un hueco (campo hueco, .9 em)
       FANTASMA: si en la MISMA toma llega otro 'big', el anterior se apaga solo en 4 cuadros y deja 2 limpios antes del nuevo. sale=0 lo impide; sale=n lo fuerza al final de la capa.
lados  dos palabras que flanquean una ventana (en vertical, arriba y abajo). Entran completas en un cuadro.
       lados, pxh, pxv, xx, yy (centros; si faltan, se pegan a la ventana), cla (blanco), vw / vh tamaño de la ventana, entra (2,7) o kf [a, b]
recre  etiqueta «RECREACIÓN»: abajo a la izquierda en 16:9; arriba a la izquierda en 9:16. s, e, t · + px, op (.45), osc, x, y (fracción del cuadro)
chica  una línea suelta y discreta: t, px, peso, tr, op, alin 'i'|'c'|'d', x, y (línea base), osc, de. Si al nacer hay fondo claro detrás, pasa sola a gris oscuro (osc=0 lo impide)
Todos: brillo=0..2 multiplica el resplandor claro · halo=0..2 multiplica la sombra difusa (sola aparece únicamente si hay luz detrás)."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import filme
from filme import cl

BLANCO, GRIS, NEGRO, NARANJA = (246, 249, 250), (46, 44, 46), (20, 18, 20), (0, 138, 255)          # BGR: blanco apenas cálido
PESO, PESO_SUB, TR, TR_SUB = 660, 680, -.037, -.042                           # peso y tracking (em)
OP, OP_SUB = 32, 14                                                           # tamaño óptico
AIRE, AIRE_SUB, INTER = .195, .190, .775                                      # hueco entre palabras (em, de tinta a tinta, más parte del margen de las letras) e interlineado (em)
XG, XS = .515, .546                                                           # altura de la x en em (óptico 32 y 14)
# (opacidad, caída, desenfoque) por cuadro, ajustadas por mínimos cuadrados contra la referencia. La caída va en em del renglón MAYOR del bloque; el desenfoque, en em de la palabra.
SUAVE = [(.29, .190, .072), (.63, .105, .040), (.71, .080, .029), (.78, .058, .021), (.84, .046, .018), (.88, .035, .014), (.90, .025, .011), (.93, .018, .009), (.95, .013, .007), (.97, .009, .005), (.98, .006, .003), (.99, .003, 0), (1, 0, 0)]
RAPIDA = [(.28, .150, .052), (.80, .046, .018), (.91, .024, .012), (.96, .009, .006), (.99, .003, 0), (1, 0, 0)]
SECO = [(1, 0, 0)]                                                            # subtítulo: completo desde su primer cuadro
FANTASMA = (.80, .60, .39, .19)                                               # salida del bloque: 4 cuadros sin moverse
SS = 3                                                                        # sobremuestreo del rasterizado
SUAV = .50                                                                    # suavidad del filo (sigma en px a 1080)


@lru_cache(None)
def _f(px, peso, it, op):
    f = ImageFont.truetype(f'{filme.B}/fonts/{"Inter-Italic-var" if it else "Inter-var"}.ttf', px); f.set_variation_by_axes([op, peso]); return f

@lru_cache(None)
def _ancho(c, peso, it, op): return _f(1000, peso, it, op).getlength(c)/1000

@lru_cache(None)
def _margen(c, peso, der, op):
    im = Image.new('L', (900, 900)); ImageDraw.Draw(im).text((200, 600), c, font=_f(400, peso, False, op), fill=255, anchor='ls'); x = np.where(np.array(im).max(0) > 90)[0]
    return ((200+_ancho(c, peso, False, op)*400-x[-1]-1) if der else x[0]-200)/400

@lru_cache(512)
def _pal(tx, px, peso, tr, it, op):
    """una palabra rasterizada: alfa u8, x del origen, línea base, y su tinta (izq, der) respecto al origen"""
    f = _f(px*SS, peso, it, op); x = 0.; P = []
    for i, c in enumerate(tx):
        if i: x += _ancho(tx[i-1]+c, peso, it, op)-_ancho(tx[i-1], peso, it, op)-_ancho(c, peso, it, op)+tr      # kerning de la fuente + tracking
        P.append(x); x += _ancho(c, peso, it, op)
    m = int(px*.30)+2; w, h = int(px*x)+2*m+2, int(px*1.32)+2*m; b = m+int(px*.98); im = Image.new('L', (w*SS, h*SS)); d = ImageDraw.Draw(im)
    for c, a in zip(tx, P): d.text(((m+a*px)*SS, b*SS), c, font=f, fill=255, anchor='ls')
    al = cv2.resize(np.array(im), (w, h), interpolation=cv2.INTER_AREA); q = np.where(al.max(0) > 90)[0]
    return al, m, b, int(q[0])-m, int(q[-1])+1-m

def _marca(w):
    e = {'ac': '*' in w, 'it': len(w) > 2 and w[0] == '_', 'at': '~' in w}
    return (w.replace('*', '').replace('~', '').strip('_') if e['it'] else w.replace('*', '').replace('~', '')), e

def _linea(tx, px, peso, tr, aire, hueco=.9, op=OP):
    """palabras de un renglón con su x (de tinta a tinta) y el ancho de tinta total"""
    L = []; X = fin = 0.; ant = None
    for w in (tx.split() if isinstance(tx, str) else tx):
        if w == '|': X += px*hueco; continue
        t, e = _marca(w); s = _pal(t, px, peso, tr, e['it'], op)
        if ant: X += px*(aire+.75*(_margen(ant[-1], peso, 1, op)+_margen(t[0], peso, 0, op)))                  # palo contra palo pide más aire que curva contra curva
        L.append({'s': s, 'x': X-s[3], 'px': px, 'e': e}); X += s[4]-s[3]; fin = X; ant = t
    return L, fin

def _perfil(L, w, desc):
    """por columna: primera y última fila con tinta respecto a la línea base"""
    w = int(w)+2; T, B = np.full(w, 9e3), np.full(w, -9e3)
    for p in L:
        al, m, b, i0, i1 = p['s']; k = al[:, m+i0:m+i1] > 90; hay = k.any(0); a = k.argmax(0)-b; z = k.shape[0]-1-k[::-1].argmax(0)-b; x = max(0, int(p['x']+i0)); n = min(k.shape[1], w-x)
        T[x:x+n] = np.where(hay[:n], np.minimum(T[x:x+n], a[:n]), T[x:x+n]); B[x:x+n] = np.where(hay[:n], np.maximum(B[x:x+n], z[:n]), B[x:x+n])
    c = max(1, int(desc)); K = np.ones((1, 2*c+1), np.uint8); T = cv2.erode(np.pad(T, c, constant_values=9e3).astype(np.float32)[None], K)[0]; B = cv2.dilate(np.pad(B, c, constant_values=-9e3).astype(np.float32)[None], K)[0]
    return T, B, c

def _bloque(R, px, peso, lad, ancla, inter, hue=.9):
    """coloca los renglones: el mayor manda, los iguales se alinean a su lado y los chicos se encajan en los huecos de las letras"""
    Z = [(r, 1.) if isinstance(r, str) else (r[0], float(r[1])) for r in R]; E = [max(9, int(round(px*e))) for _, e in Z]; N = len(Z)
    Ls = [_linea(t, e, peso+(20 if e < .5*max(E) else 0), TR if e >= .5*max(E) else TR_SUB, AIRE if e >= .5*max(E) else AIRE_SUB, hue, OP if e >= .5*max(E) else 20) for (t, _), e in zip(Z, E)]; m = int(np.argmax(E)); W0 = Ls[m][1]
    pos = [None]*N; pos[m] = (0., 0.)                                         # (x de la tinta izquierda, línea base)
    alin = lambda w: {'d': W0-w, 'i': 0., 'c': (W0-w)/2}[lad]
    for sg, orden in ((-1, range(m-1, -1, -1)), (1, range(m+1, N))):
        for i in orden:
            j = i-sg; ea, eb = E[i], E[j]; big = max(ea, eb); igual = min(ea, eb)/big > .74; puestos = [k for k in range(N) if pos[k] is not None]
            Ti, Bi, ci = _perfil(Ls[i][0], Ls[i][1], big*(.015 if igual else .055)); hueco = big*(.012 if igual else .16); Q = []
            for k in puestos:
                T, B, c = _perfil(Ls[k][0], Ls[k][1], 1); Q.append((pos[k][0]-c, pos[k][1]+T, pos[k][1]+B))
            def base(x):
                """línea base más pegada que no toca nada de lo ya puesto"""
                v = []
                for x0, T, B in Q:
                    d = int(round(x-ci-x0)); a0, a1 = max(0, d), min(len(T), d+len(Ti))
                    if a1 > a0: v.append((B[a0:a1]+hueco-Ti[a0-d:a1-d]).max() if sg > 0 else -(T[a0:a1]-hueco-Bi[a0-d:a1-d]).min())
                v = [z for z in v if z > -5e3]; b = sg*max(v) if v else pos[j][1]
                if igual: return b
                return max(b, pos[j][1]+.56*ea) if sg > 0 else min(b, pos[j][1]-.54*eb)      # un renglón chico nunca se hunde en el hueco entre palabras del grande
            w = Ls[i][1]
            if igual:
                x = alin(w) if ancla is None or ancla[i] is None else ancla[i]*(W0-w); b = base(x); lim = pos[j][1]+sg*inter*(ea+eb)/2; b = max(b, lim) if sg > 0 else min(b, lim)
            else:
                if ancla is not None and ancla[i] is not None: x = ancla[i]*(W0-w)
                else:
                    x0, x1 = min(0, W0-w), max(0, W0-w); pre = x0+(x1-x0)*({'d': .34, 'i': .10, 'c': .22}[lad] if sg < 0 else {'d': .84, 'i': .66, 'c': .78}[lad])
                    # casi tan ancho como el mayor: se alinea; más corto: busca el hueco donde entra más pegado
                    x = alin(w) if w > .80*W0 else min(np.linspace(x0, x1, 49), key=lambda x: abs(base(x))+.16*abs(x-pre))
                b = base(x)
            pos[i] = (float(x), float(b))
    if N > 2 and max(E) == min(E):                                            # interlínea pareja: manda el par que más aire pide (acentos y colas)
        paso = max(pos[i+1][1]-pos[i][1] for i in range(N-1)); pos = [(x, (i-m)*paso) for i, (x, _) in enumerate(pos)]
    P = []; n = 0
    for (L, w), (x, b) in zip(Ls, pos):
        for p in L: P.append({**p, 'X': p['x']+x, 'Y': b, 'n': n}); n += 1
    x0 = min(p['X']+p['s'][3] for p in P); x1 = max(p['X']+p['s'][4] for p in P); fil = [np.where(p['s'][0].max(1) > 90)[0] for p in P]
    y0 = min(p['Y']+q[0]-p['s'][2] for p, q in zip(P, fil)); y1 = max(p['Y']+q[-1]+1-p['s'][2] for p, q in zip(P, fil)); return P, x0, y0, x1, y1

def _alfa(s, p, bl):
    """alfa de la palabra ya desenfocada (se guarda: las curvas son discretas)"""
    bl = (bl*bl+(SUAV*s.U/1080)**2)**.5
    k = ('txbl', p['id'], round(bl, 1)); return s.memo(k, lambda: cv2.GaussianBlur(p['s'][0], (0, 0), max(.3, round(bl, 1))))

def _paso(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

def _activo(s):
    """el plano que se está dibujando ({} si no hay). claro=1 en el plano: texto negro sin resplandor; _vent: tamaño de la ventana que flanquea 'lados'"""
    G, i = getattr(s, 'G', None), getattr(s, 'act', None); return G['S'][i] if G and i is not None else {}

def _pinta(s, f, x, P, vis, esc=1., cen=(0, 0)):
    """vis: [(palabra, opacidad, dx, dy, desenfoque)]. Primero la luz (sombra difusa donde hay claro, resplandor donde hay oscuro) y luego la tinta."""
    if not vis: return
    H, W = f.shape[:2]; cla = bool(_activo(s).get('claro')); osc = x['osc'] if x.get('osc') is not None else cla; det = x.get('detras'); mate = s.mate if det and s.mate is not None and not (det == 'h' and s.V) else None; G = []
    for p, op, dx, dy, bl in vis:
        al = _alfa(s, p, bl); X = cen[0]+(p['X']+dx-cen[0])*esc-p['s'][1]*esc; Y = cen[1]+(p['Y']+dy-cen[1])*esc-p['s'][2]*esc; G.append((p, op, al, X, Y))
    if x.get('osc') is None and not x.get('col') and not det and x.get('auto', 1):        # v5b: el color del texto lo decide la luz que tiene detrás (con histéresis, para que no parpadee)
        bx0 = max(0, int(min(p['X'] for p in P))); bx1 = min(W, int(max(p['X']+p['s'][4] for p in P))); by0 = max(0, int(min(p['Y']-p['px']*.75 for p in P))); by1 = min(H, int(max(p['Y']+p['px']*.2 for p in P)))
        if bx1-bx0 > 4 and by1-by0 > 4:
            z_ = cv2.cvtColor(cv2.resize(f[by0:by1, bx0:bx1], (32, 12), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)/255; lm = float(.6*z_.mean()+.4*np.percentile(z_, 75))
            E_ = s.__dict__.setdefault('_txauto', {}); k_ = (P[0]['id'][0], getattr(s, 'act', None)); fl_ = _activo(s).get('tr') in ('flash', 'quema', 'sol', 'neg3', 'parp', 'neg') and getattr(s, 'actg', 9) < 4      # durante un destello no se decide nada
            if k_ in E_: osc = E_[k_]                                             # un solo color por plano
            else:
                osc = lm > (.56 if cla else .63)
                if fl_: osc = bool(cla)
                else: E_[k_] = osc
    if not osc and (x.get('halo', 1) or x.get('brillo', 1)):
        em = max(p['px'] for p in P); D = 4 if em > 90 else 2; mg = int(em*.8)+8; bx0 = max(0, int(min(X for *_, X, Y in G))-mg)//D*D; by0 = max(0, int(min(Y for *_, X, Y in G))-mg)//D*D
        bx1 = min(W, int(max(X+al.shape[1]*esc for _, _, al, X, _ in G))+mg); by1 = min(H, int(max(Y+al.shape[0]*esc for _, _, al, _, Y in G))+mg); w4, h4 = (bx1-bx0)//D, (by1-by0)//D
        if w4 > 2 and h4 > 2:
            roi = f[by0:by0+h4*D, bx0:bx0+w4*D]; q = np.zeros((h4, w4), np.float32); g = lambda im, sg: cv2.GaussianBlur(im, (0, 0), max(.3, sg*em/D))
            for p, op, al, X, Y in G:
                pe = s.memo(('tx4', p['id'], D), lambda: cv2.resize(p['s'][0], None, fx=1/D, fy=1/D, interpolation=cv2.INTER_AREA)); M = np.float32([[esc, 0, (X-bx0)/D], [0, esc, (Y-by0)/D]])
                q = np.maximum(q, cv2.warpAffine(pe, M, (w4, h4)).astype(np.float32)*(op*(.42 if p['e']['at'] else 1)/255))
            z = cv2.cvtColor(cv2.resize(roi, (w4, h4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)/255; lum = g(z, .35); des = np.sqrt(np.maximum(0, g(z*z, .35)-lum*lum)); lum = lum+.6*des      # luz que hay detrás, más un poco si está revuelto
            up = lambda a: cv2.resize(a, (w4*D, h4*D), interpolation=cv2.INTER_LINEAR); no = 1-mate[by0:by0+h4*D, bx0:bx0+w4*D] if mate is not None else 1
            c = _paso(lum, .20, .85)*x.get('halo', 1); o = q
            if c.max() > .01:                                                   # sombra: pegada (sigma .075 em, corrida .03 em) + una muy ancha; nada sobre oscuro
                o = cv2.warpAffine(q, np.float32([[1, 0, .02*em/D], [0, 1, .035*em/D]]), (w4, h4)); a = 1-(1-np.clip(g(o, .075)*SOM[0]*c, 0, .8))*(1-np.clip(g(o, .30)*SOM[1]*c, 0, .6))*(1-np.clip(g(q, .55)*3.2, 0, 1)*.46*_paso(lum, .30, .58)*(x.get('halo', 1) > 0)); a = up(a.astype(np.float32))*no
                roi[:] = np.rint(roi*(1-a[..., None])).astype(np.uint8)
            b = x.get('brillo', 1)*(1-_paso(lum, .25, .75))
            if b.max() > .01:                                                   # resplandor: casi nada al centro del cuadro y claro hacia las orillas, como el lente de la referencia
                yy, xx = np.mgrid[0:h4, 0:w4].astype(np.float32); r = np.sqrt((((bx0+xx*D)/W-.5)*2)**2+(((by0+yy*D)/H-.5)*2)**2) if not s.V else np.sqrt((((bx0+xx*D)/W-.5)*1.4)**2+(((by0+yy*D)/H-.5)*2)**2)
                a = up(((BRI[0]+BRI[1]*_paso(r, .60, 1.10))*g(q, .115)+BRI[2]*g(q, .24))*b)*no; a = a[..., None]
                roi[:] = np.clip(np.rint(roi+(np.float32(BLANCO)-roi)*np.clip(a, 0, 1)), 0, 255).astype(np.uint8)
    ca = .50*s.U/1080                                                         # orilla cromática de lente, medio pixel
    for p, op, al, X, Y in G:
        x0, y0 = int(np.floor(X))-1, int(np.floor(Y))-1; w, h = int(al.shape[1]*esc)+4, int(al.shape[0]*esc)+4; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
        if a1 <= a0 or b1 <= b0: continue
        def capa(): return cv2.merge([cv2.warpAffine(al, np.float32([[esc, 0, X-x0+d], [0, esc, Y-y0]]), (w, h), flags=cv2.INTER_LINEAR) for d in (-ca, 0, ca)])
        A = s.memo(('txfin', p['id'], round(X, 2), round(Y, 2)), capa) if op >= 1 and esc == 1 and not x.get('corre') else capa()
        A = A[b0-y0:b1-y0, a0-x0:a1-x0].astype(np.float32)*(op*(.42 if p['e']['at'] else 1)/255)
        if mate is not None: A *= 1-mate[b0:b1, a0:a1, None]
        col = np.float32(NARANJA if p['e']['ac'] else x['col'] if x.get('col') else (NEGRO if cla else GRIS) if osc else BLANCO)
        if not osc and not p['e']['ac'] and not x.get('t'): col = col*np.clip(s.vi[(b0+b1)//2, a0:a1, None], .6, 1)**2         # la viñeta de la toma también toca la letra (referencia: 246 al centro, 227 en la orilla)
        r = f[b0:b1, a0:a1]; r[:] = np.rint(r*(1-A)+col*A).astype(np.uint8)

SOM, BRI = (.55, .30), (.06, .32, .012)                                       # fuerza de la sombra (pegada, ancha) y del resplandor (centro, extra de orilla, velo ancho)

def _entra(C, a, em, dom=None): op, dy, bl = C[min(int(a), len(C)-1)]; return op, dy*(dom or em), bl*em
def _llave(s, x): return ('tx', x.get('tipo'), s.W, s.H, repr(sorted((k, v) for k, v in x.items() if k not in ('s', 'e', '_', 'k', 'kf'))))
def _ids(P, k):
    for i, p in enumerate(P): p['id'] = (k, i)
    return P

def _tiempos(x, n, paso):
    """cuadro de entrada de cada palabra relativo a s: manda kf (absoluto), luego k, luego paso. Si faltan palabras en la lista, siguen al paso."""
    K = [int(round(a))-x['s'] for a in x['kf']] if x.get('kf') is not None else list(x['k']) if x.get('k') is not None else []
    while len(K) < n: K.append(K[-1]+paso if K else 0)
    return K

def _sale(s, x, F):
    """opacidad de salida: por sale=n, o sola cuando en la misma toma llega otro bloque"""
    n = x.get('sale')
    if n: return cl((x['e']-F)/(n+1))
    if n == 0 or not (x.get('r') and getattr(s, 'G', None)): return 1.
    def fin():
        S = [q['s'] for q in s.G['S']]; v = [y['s']+min(_tiempos(y, 1, 0)) for y in s.G['X'] if y is not x and y.get('r') and y['s'] > x['s'] and y['s'] <= x['e']+8]
        return min((a for a in v if not any(x['s'] < c <= a and c > x['e']-1 for c in S)), default=None)
    a = s.memo(('txfan', id(x), x['s'], x['e']), fin)
    if a is None: return 1.
    z = min(x['e'], a-2)-F                                                    # cuadros que le quedan
    return 0. if z <= 0 else FANTASMA[4-z] if z <= 4 else 1.

def _reparte(R, px, peso, anc):
    """renglones iguales que no caben en vertical: se parten parejos en vez de encogerse"""
    w = [z for r in R for z in r.split()]; return [' '.join(r) for r in _parte(w, anc, px, peso, TR, AIRE, OP)]

def big(s, f, x, F):
    so = _sale(s, x, F)
    if so <= 0: return
    lad = x.get('ladov', x.get('lado', 'd')) if s.V else x.get('lado', 'd'); K = _llave(s, x)
    def arma():
        R = x['rv'] if s.V and x.get('rv') else x['r']; pe = x.get('peso', PESO); px = s.W*x.get('pv', .125) if s.V else s.H*x.get('ph', .118); y = s.H*(x.get('yv', .5) if s.V else x.get('yh', .5)); ya, yb = (.135*s.H, .755*s.H) if s.V else (.06*s.H, .94*s.H)
        if s.V and not x.get('rv') and all(isinstance(r, str) and '|' not in r for r in R) and max(_linea(r, int(px), pe, TR, AIRE)[1] for r in R) > .86*s.W/.82: R = _reparte(R, int(px), pe, .86*s.W)
        for _ in range(4):
            P, x0, y0, x1, y1 = _bloque(R, px, pe, lad, x.get('ancla'), x.get('inter', INTER), x.get('hueco', .9)); em = max(p['px'] for p in P); k = min(.858*s.W/(x1-x0), (yb-ya-.19*em)/(y1-y0))
            if k >= 1: break
            px *= k*.995
        o = x.get('xav') if s.V else x.get('xa'); ox = {'d': (o or .90)*s.W-x1, 'i': (o or .10)*s.W-x0, 'c': (o or .5)*s.W-(x0+x1)/2}[lad]; ox = min(max(ox, .07*s.W-x0), .93*s.W-x1); oy = min(max(y-(y0+y1)/2, ya-y0), yb-.19*em-y1)      # deja sitio abajo para la entrada
        for p in P: p['X'] += ox; p['Y'] = round(p['Y']+oy)
        return _ids(P, K), ((x0+x1)/2+ox, (y0+y1)/2+oy)
    P, cen = s.memo(K, arma); g = F-x['s']; dom = max(p['px'] for p in P); mez = min(p['px'] for p in P) < .75*dom; ks = _tiempos(x, len(P), x.get('paso', 5)) if x.get('k') is not None or x.get('kf') is not None else [x.get('paso', 5)*i for i in range(len(P))]; V = []
    for p in P:
        a = g-ks[p['n']]
        if a >= 0: C = {'suave': SUAVE, 'rapida': RAPIDA}[x.get('ent') or ('rapida' if mez and p['px'] > .75*dom else 'suave')]; op, dy, bl = _entra(C, a, p['px'], dom); V.append((p, op*so, 0, dy, bl))
    z = x.get('zoom', .05 if lad == 'c' else 0); a = g-min(ks); e = 1+z*.80**a if z and 0 <= a < 28 else 1.; _pinta(s, f, x, P, V, e, cen)

FLOJAS = set('a al con de del e el en es ha la las lo los ni no o por que se si sin su sus te tu un una y ya'.split())

def _parte(w, anc, px, peso, tr=None, aire=None, op=OP_SUB):
    """los menos renglones posibles, parejos; el último nunca es una sola palabra de una o dos letras y se evita cerrar renglón en artículo o preposición"""
    n = len(w); tr = TR_SUB if tr is None else tr; aire = AIRE_SUB if aire is None else aire; t = lru_cache(None)(lambda i, j: _linea(w[i:j], px, peso, tr, aire, op=op)[1]); let = lambda z: sum(c.isalnum() for c in z)
    def pena(i, j): return (3*anc if j == n and j-i == 1 and i > 0 and let(w[i]) <= 2 else 0)+(.10*anc if j < n and w[j-1].strip('*~_').lower() in FLOJAS else 0)
    for R in range(1, n+1):
        if R == 1:
            if t(0, n) <= anc: return [w]
            continue
        @lru_cache(None)
        def mejor(i, r):
            """(renglón más ancho + penas, cortes)"""
            if r == 1: return (t(i, n), pena(i, n), (n,)) if t(i, n) <= anc else (9e9, 0, (n,))
            return min(((max(t(i, j), q[0]), pena(i, j)+q[1], (j,)+q[2]) for j in range(i+1, n-r+2) if t(i, j) <= anc for q in [mejor(j, r-1)]), key=lambda z: z[0]+z[1], default=(9e9, 0, (n,)))
        c, _, J = mejor(0, R)
        if c < 9e9: return [w[i:j] for i, j in zip((0,)+J[:-1], J)]
    return [[z] for z in w]

def _zona(s, P, px):
    """en vertical nada sale del 13–76 % del alto (ahí tapa la interfaz de la red)"""
    if not s.V: return
    d = max(p['Y'] for p in P)+px*.22-.76*s.H; u = .13*s.H-(min(p['Y'] for p in P)-px*.76); m = -max(0, int(np.ceil(d))) or max(0, int(np.ceil(u)))
    for p in P: p['Y'] += m

def sub(s, f, x, F):
    if x.get('lados'): return lados(s, f, x, F)
    K = _llave(s, x)
    def arma():
        px = int(round(s.U*(x.get('px') or (.060 if s.V else .055)))); pe = x.get('peso', PESO_SUB); pe = pe if isinstance(pe, int) else PESO_SUB
        while max(_linea([w], px, pe, TR_SUB, 0, op=OP_SUB)[1] for w in x['w']) > .86*s.W: px = int(px*.96)
        ren = _parte(list(x['w']), s.W*x.get('ancho', .80 if s.V else .62), px, pe); sep = px*.96; y = s.H*x.get('y', .5)+px*XS/2-(len(ren)-1)*sep/2; P = []
        for r in ren:
            L, w = _linea(r, px, pe, TR_SUB, AIRE_SUB, op=OP_SUB)
            for p in L: P.append({**p, 'X': p['x']+s.W*x.get('x', .5)-w/2, 'Y': round(y), 'n': len(P)})
            y += sep
        _zona(s, P, px)
        for p in P: p['uno'] = len(ren) == 1
        return _ids(P, K)
    P = s.memo(K, arma); ks = _tiempos(x, len(P), 5); g = F-x['s']; so = _sale(s, x, F); vis = [p for p in P if g >= ks[p['n']]]; dx = 0
    if x.get('corre') and vis and P[0]['uno']:
        # la línea está centrada con lo que ya se dijo; cada palabra nueva la empuja y se asienta deslizándose
        q = vis[-1]; a = g-ks[q['n']]; dx = s.W/2-(vis[0]['X']+vis[0]['s'][3]+q['X']+q['s'][4])/2+(q['px']*.70*.84**a if q['n'] else q['px']*.35*.80**a)
    _pinta(s, f, x, P, [(p, so, dx, 0, 0) for p in vis])

def lados(s, f, x, F):
    K = _llave(s, x); y_ = {**x, 'osc': 0 if x.get('cla') else 1}; vw, vh = _activo(s).get('_vent', (.36, .28))
    def arma():
        px = int(s.U*(x.get('pxv', .072) if s.V else x.get('pxh', .055))); P = []; pe = x.get('peso', PESO_SUB); pe = pe if isinstance(pe, int) else PESO_SUB
        for j, w in enumerate(x['lados']):
            if not w: continue
            lim = .86*s.W if s.V else (.5-x.get('vw', vw)/2-.030-.04)*s.W if not x.get('xx') else 2*min(x['xx'][j], 1-x['xx'][j])*s.W*.90; q = px
            while _linea(w, q, pe, TR_SUB, AIRE_SUB, op=OP_SUB)[1] > lim: q = int(q*.96)
            L, an = _linea(w, q, pe, TR_SUB, AIRE_SUB, op=OP_SUB)
            if s.V: X = s.W/2-an/2; Y = s.H*x['yy'][j]+q*XS/2 if x.get('yy') else s.H*.5+(-1, 1)[j]*(s.H*x.get('vh', vh)/2+q*.62)+(0, q*.70)[j]; Y = min(max(Y, .13*s.H+.76*q), .76*s.H-.22*q)
            else: X = s.W*x['xx'][j]-an/2 if x.get('xx') else s.W*(.5+(-1, 1)[j]*(x.get('vw', vw)/2+.030))-(an, 0)[j]; Y = s.H*.5+q*XS/2
            for p in L: P.append({**p, 'X': p['x']+X, 'Y': round(Y), 'n': len(P), 'j': j})
        return _ids(P, K)
    P = s.memo(K, arma); g = F-x['s']; so = _sale(s, x, F); ent = _tiempos(x, 2, 5) if x.get('kf') is not None else x.get('entra', (2, 7))
    _pinta(s, f, y_, P, [(p, so, 0, 0, 0) for p in P if g >= ent[p['j']]])

def chica(s, f, x, F):
    """una línea suelta y discreta (créditos y etiquetas); entra y se queda, sin moverse"""
    a = F-x['s']-x.get('de', 0)
    if a < 0: return
    K = _llave(s, x)
    def arma():
        px = max(10, int(round(s.U*x.get('px', .020)))); pe, tr, al = x.get('peso', 500), x.get('tr', -.005), x.get('alin', 'c'); M = lambda q: _linea(x['t'], q, pe, tr, .20+.9*max(0, tr), op=OP_SUB)
        while M(px)[1] > .86*s.W: px -= 1
        L, w = M(px); X = s.W*x.get('x', .5)-{'i': 0, 'c': w/2, 'd': w}[al]; return _ids([{**p, 'X': p['x']+X, 'Y': round(s.H*x.get('y', .9)), 'n': i} for i, p in enumerate(L)], K)
    P = s.memo(K, arma); op = x.get('op', .8)
    def luz():
        """se decide una vez por capa (para que no parpadee): sobre claro la línea va en gris oscuro"""
        q = P[0]['px']; r = f[max(0, P[0]['Y']-q):P[0]['Y']+q//3, max(0, int(P[0]['X'])):int(P[-1]['X']+P[-1]['s'][4])]; return float(cv2.cvtColor(r, cv2.COLOR_BGR2GRAY).mean())/255 if r.size else 0.
    if x.get('osc') is None and not x.get('col'): x = {**x, 'auto': 1}; op = max(op, .82)
    op *= cl((a+1)/x.get('dur', 5))*_sale(s, x, F); _pinta(s, f, {'brillo': .5, 'halo': 2, **x}, P, [(p, op, 0, 0, 0) for p in P])

def recre(s, f, x, F):
    """«RECREACIÓN»: tiene que estar, no tiene que mandar"""
    d = dict(px=.0205, x=.070, y=.1465) if s.V else dict(px=.0165, x=.036, y=.947)
    chica(s, f, {**d, 'peso': 560, 'tr': .13, 'op': .85, 'halo': 3.5, 'alin': 'i', **{k: v for k, v in x.items() if k != 't'}, 't': (x.get('t') or 'RECREACIÓN').upper()}, F)

TEXTOS = {'sub': sub, 'big': big, 'lados': lados, 'chica': chica, 'recre': recre}
