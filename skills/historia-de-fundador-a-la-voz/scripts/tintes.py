"""tintes.py · tintes compartidos por la escena 'foto' y por 'full' (stock): 'gris', 'uno' (todo gris menos el mate), 'morado' (duotono). `de`, `ini`, `dura` los animan."""
import cv2, numpy as np
suave = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1))
def gris(im):
    x = np.linspace(0, 1, 256); y = np.clip(x**.90*1.16-.012, 0, 1); y = y+.085*np.sin((y-.5)*2*np.pi)*(y*(1-y)*4)**.5; return cv2.cvtColor(cv2.LUT(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), np.clip(y*255, 0, 255).astype(np.uint8)), cv2.COLOR_GRAY2BGR)
def lut_morado():      # el mismo de coord.fila_morada
    x = np.linspace(0, 1, 256); a, b, c = np.float32([10, 0, 12]), np.float32([196, 10, 142]), np.float32([255, 236, 250]); t = x[:, None]; o = np.where(t < .5, a+(b-a)*(t/.5), b+(c-b)*((t-.5)/.5)); return np.clip(o, 0, 255).astype(np.uint8)
def tinta(s, im, t, ma, q):
    if t is None: return im
    if t == 'gris': return gris(im)
    if t == 'uno':
        g = gris(im)
        if ma is None: return g
        a = ma.astype(np.float32)/255; return cv2.blendLinear(cv2.convertScaleAbs(im, alpha=q.get('luz_uno', 1.12), beta=2), cv2.convertScaleAbs(g, alpha=.88), a, 1-a)
    if t == 'morado':
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = s.memo(('tinte_mor', id(q)), lambda: float(np.clip(58/max(8., np.percentile(g, 60)), .8, 2.1)))       # las tomas de cine son más oscuras que el stock: se abre antes del LUT, una vez por plano
        k = q.get('fuerza', .92); return cv2.addWeighted(s.memo('lut_morado2', lut_morado)[cv2.convertScaleAbs(g, alpha=1.25*m, beta=-14)], k, im, 1-k, 0)
    raise ValueError(f'tinte desconocido «{t}»')
def aplica(s, im, q, g, ma=None):
    t, de = q.get('tinte'), q.get('de')
    if t is None and de is None: return im
    k = 1. if not q.get('dura') else float(suave((g+1-q.get('ini', 0))/q['dura']))
    if k >= 1: return tinta(s, im, t, ma, q)
    if k <= 0: return tinta(s, im, de, ma, q)
    return cv2.addWeighted(tinta(s, im, t, ma, q), k, tinta(s, im, de, ma, q), 1-k, 0)
