"""coord.py · escenas del coordinador: rejilla de arranque, panel diagonal que se llena y palabras repartidas en celdas.
Medido en la referencia: la rejilla 3×3 revela la imagen celda por celda desde blanco con un cuadro «posterizado»;
el panel en Y se llena de un polígono cada ~12 cuadros sobre negro, con filo oscuro entre piezas."""
import cv2, math, numpy as np
from filme import cl, expo, sua, letra, pon


def _par(x): return max(2, int(x)//2*2)


def _celdas(s, C, R):
    W, H = s.W, s.H
    return [(W*c//C, H*r//R, W*(c+1)//C, H*(r+1)//R) for r in range(R) for c in range(C)]


def _poster(im, k):
    """revelado por umbral: lo oscuro aparece primero, saturado, sobre blanco (k 0..1). Si la toma es oscura, nace del negativo."""
    if im.mean() < 90:
        n = cv2.cvtColor(cv2.cvtColor(255-im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); return cv2.addWeighted(n, 1-k, im, k, 0)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = (g < 40+150*k).astype(np.uint8)*255
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.add(hsv[..., 1], 90); hsv[..., 2] = cv2.add(hsv[..., 2], 40)
    viv = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR); bl = np.full_like(im, 246); a = m[..., None].astype(np.uint16)
    return ((viv*a+bl*(255-a))//255).astype(np.uint8)


def rejilla(s, q, g, n):
    """Arranque: C×R celdas que se revelan de una en una desde blanco con un cuadro «posterizado».
    q['base']: UNA toma a cuadro completo partida en celdas (como la referencia). Sin 'base', cada celda lleva su toma de q['m'].
    q['orden']: orden de revelado (índices). q['a0']=1, q['paso']=2 cuadros entre celdas.
    q['parp']: [(cuadro, celda, toma_idx)] una celda ya revelada salta 2–3 cuadros a otra toma de q['m'] (con 'base')."""
    C, R = q.get('crv', q.get('cr', (3, 3))) if s.V else q.get('cr', (3, 3)); Z = _celdas(s, C, R); N = C*R; M = q.get('m', [])
    orden = q.get('orden') or list(np.random.default_rng(q.get('sem', 7)).permutation(N))
    a0, paso = q.get('a0', 1), q.get('paso', 2); f = s.fondo({'bg': 'b'}); base = None
    if q.get('base'):
        c = q['base']; base = s.cam(s.look(c, s.clip(c, 'b', s.W, s.H)(g), 'b'), 1.04+.05*g/max(1, n))
    salto = {}
    for a, k, j in q.get('parp', []):
        if 0 <= g-a < q.get('dur_parp', 3): salto[k] = (j, g-a)
    for i, k in enumerate(orden[:N]):
        a = a0+int(i*paso); x0, y0, x1, y1 = Z[k]
        if g < a: continue
        w, h = _par(x1-x0), _par(y1-y0); t = g-a
        if base is not None:
            im = base[y0:y0+h, x0:x0+w]
            if k in salto and M:
                c = M[salto[k][0] % len(M)]; im = s.look(c, s.clip(c, ('p', k, salto[k][0]), w, h)(salto[k][1]), ('p', k))
                if salto[k][1] == 0: im = _poster(im, .7)
        else:
            c = M[k % len(M)]; im = s.cam(s.look(c, s.clip(c, k, w, h)(t), k), 1.06-.05*cl(t/max(1, n-a)))
        if t < 3: im = _poster(im, (t+1)/3.5)
        f[y0:y0+h, x0:x0+w] = im
    lin = max(1, round(s.U/540)); col = (58, 58, 60); k = cl(1-(g-q.get('sin_lineas', 10**6))/5)
    if k > 0:
        o = f.copy()
        for c in range(1, C): cv2.line(o, (s.W*c//C, 0), (s.W*c//C, s.H), col, lin)
        for r in range(1, R): cv2.line(o, (0, s.H*r//R), (s.W, s.H*r//R), col, lin)
        f = o if k >= 1 else cv2.addWeighted(o, k, f, 1-k, 0)
    return f


def _poligonos(s, K, forma):
    """polígonos del panel en coordenadas 0..1 y dirección de entrada de cada uno"""
    if forma == 'y' and K == 3:
        if s.V: return [([(0, 0), (1, 0), (1, .30), (0, .42)], (0, -1)), ([(0, .42), (1, .30), (1, .70), (0, .58)], (1, 0)), ([(0, .58), (1, .70), (1, 1), (0, 1)], (0, 1))]
        return [([(0, 0), (.50, 0), (.50, .56), (0, 1)], (-1, 0)), ([(.50, 0), (1, 0), (1, 1), (.50, .56)], (1, 0)), ([(0, 1), (.50, .56), (1, 1)], (0, 1))]
    P = []; k = .09                                  # tiras inclinadas
    for j in range(K):
        a, b = j/K, (j+1)/K
        if s.V: P.append(([(0, a+(k if j else 0)), (1, a-(k if j else 0)), (1, b-(k if j < K-1 else 0)), (0, b+(k if j < K-1 else 0))], (1 if j % 2 else -1, 0)))
        else: P.append(([(a+(k if j else 0), 0), (b+(k if j < K-1 else 0), 0), (b-(k if j < K-1 else 0), 1), (a-(k if j else 0), 1)], (0, 1 if j % 2 else -1)))
    return P


def panel(s, q, g, n):
    """Piezas diagonales sobre negro que entran de una en una. q['m']: tomas. q['forma']='tiras'|'y' (la Y pide 3). q['paso']=5 cuadros entre piezas."""
    W, H = s.W, s.H; M = q['m']; K = len(M); P = _poligonos(s, K, q.get('forma', 'tiras')); paso = q.get('paso', 5); f = np.zeros((H, W, 3), np.uint8)
    f[:] = (9, 9, 9); filo = max(3, s.U//170)
    for j, (c, (pol, d)) in enumerate(zip(M, P)):
        t = g-j*paso
        if t < 0: continue
        e = expo((t+1)/8); pts = np.float32([(x*W, y*H) for x, y in pol]); dx, dy = d[0]*W*.5*(1-e), d[1]*H*.5*(1-e)
        x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int); w, h = _par(x1-x0), _par(y1-y0)
        im = s.cam(s.look(c, s.clip(c, j, w, h)(t), j), 1.06+.05*t/max(1, n)); im = cv2.multiply(im, np.full_like(im, 255), scale=(.55+.45*cl((t+1)/4))/255)
        ox, oy = int(x0+dx), int(y0+dy); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(pts+[dx, dy])], 255, cv2.LINE_AA)
        a0, b0, a1, b1 = max(0, ox), max(0, oy), min(W, ox+w), min(H, oy+h)
        if a1 <= a0 or b1 <= b0: continue
        lienzo = np.zeros((H, W, 3), np.uint8); lienzo[b0:b1, a0:a1] = im[b0-oy:b1-oy, a0-ox:a1-ox]; cv2.copyTo(lienzo, m, f)
        cv2.polylines(f, [np.int32(pts+[dx, dy])], True, (9, 9, 9), filo, cv2.LINE_AA)
    return cv2.multiply(f, s.vi3, scale=1/255)


def celdas(s, f, x, F):
    """Capa de texto: una palabra por celda de la rejilla (como «This / might / be» de la referencia), con la tipografía de texto.py.
    x['w'] palabras, x['celdas'] índice de celda de cada una (fila mayor), x['k'] cuadro de entrada de cada una, x['cr']=(3,3)."""
    import types, filme
    C, R = x.get('crv', x.get('cr', (3, 3))) if s.V else x.get('cr', (3, 3)); Z = _celdas(s, C, R)
    for j, (w, c, k) in enumerate(zip(x['w'], x['celdas'], x['k'])):
        if F-x['s'] < k: continue
        x0, y0, x1, y1 = Z[c]; v = f[y0:y1, x0:x1]
        pr = types.SimpleNamespace(W=x1-x0, H=y1-y0, U=s.U, V=False, memo=s.memo, cache=s.cache, mate=None, vi=s.vi[y0:y1, x0:x1])
        filme.TEXTOS['sub'](pr, v, {'s': x['s']+k, 'e': x['e'], 'w': [w], 'k': [0], 'px': x.get('px', .066 if s.V else .056), 'y': .5, 'celda': (c, j)}, F)


ESCENAS = {'rejilla': rejilla, 'panel': panel}
TEXTOS = {'celdas': celdas}


def fuente(s, f, x, F):
    """Crédito chico de un dato, abajo y discreto (Inter, por la capa 'chica' de texto.py). x['t'] = texto. Campos: de, px, op, osc, yv, yh (centro del renglón), sombra."""
    import filme
    px = x.get('px', .026 if s.V else .021); y = (x.get('yv', .735) if s.V else x.get('yh', .925))+px*.36*s.U/s.H
    d = {'tipo': 'fuente', 's': x['s'], 'e': x['e'], 't': x['t'], 'de': x.get('de', 6), 'px': px, 'op': x.get('op', .72 if not x.get('osc') else .85), 'osc': x.get('osc'), 'peso': 500, 'tr': 0, 'x': x.get('xv' if s.V else 'xh', .5), 'y': y, 'halo': 4*x.get('sombra', .5)}
    filme.TEXTOS['chica'](s, f, d, F)


TEXTOS['fuente'] = fuente


def fila_morada(s, q, g, n):
    """La misma fila, ahora teñida de morado (duotono): «la fila ahora era para entrar». Envuelve la escena 'fila' de otro agente."""
    import filme
    im = filme.ESCENAS['fila'](s, {**q, 'modo': q.get('modo', 'gris')}, g, n)
    def lut():
        x = np.linspace(0, 1, 256); a, b, c = np.float32([10, 0, 12]), np.float32([196, 10, 142]), np.float32([255, 236, 250])     # BGR: sombra casi negra, medio (#8a05be), luz casi blanca
        t = x[:, None]; o = np.where(t < .5, a+(b-a)*(t/.5), b+(c-b)*((t-.5)/.5)); return np.clip(o, 0, 255).astype(np.uint8)
    L = s.memo('lut_morado2', lut); gr = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); gr = cv2.convertScaleAbs(gr, alpha=1.45, beta=-38)
    duo = L[gr]; k = cl((g-q.get('ini', 2))/q.get('dura', 9)); k = k*k*(3-2*k)
    return im if k <= 0 else cv2.addWeighted(duo, k*q.get('fuerza', .86), im, 1-k*q.get('fuerza', .86), 0)


ESCENAS['fila_morada'] = fila_morada
