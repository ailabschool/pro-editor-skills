"""trans.py · transiciones de entrada de cada plano. q['tr'] = nombre. `ant` = último cuadro limpio (con su texto) del plano que sale.
Medidas tomadas de las referencias."""
import cv2, numpy as np
from filme import expo

def _barrido(f, k, vertical=False):
    H, W = f.shape[:2]; b = int(max(W, H)*.16*k) | 1; ker = np.full((1, b), 1/b, np.float32)
    f = np.roll(f, int(W*.30*k), 1) if not vertical else np.roll(f, int(H*.30*k), 0)
    return cv2.filter2D(f, -1, ker.T if vertical else ker, borderType=cv2.BORDER_REFLECT)

def _solar(f, k):
    """sobreexposición con orillas cian y roja"""
    a = cv2.convertScaleAbs(f, alpha=1+1.6*k, beta=70*k); d = int(f.shape[1]*.006*k)+1
    a[..., 2] = np.roll(a[..., 2], d, 1); a[..., 0] = np.roll(a[..., 0], -d, 1)
    return a

def _quema(f, k):
    """quemada: contraste anclado en negro y color saturado; la figura se sigue reconociendo (no es un velo blanco)"""
    a = cv2.convertScaleAbs(f, alpha=1+2.2*k, beta=-10*k); hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1+1.0*k)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

def aplica(s, f, q, g, ant=None):
    tr = q.get('tr'); n = q['n']
    if tr == 'flash' and g < 4:
        k = (.92, .60, .28, .10)[g]; f = cv2.addWeighted(cv2.convertScaleAbs(f, alpha=1+k), 1-k*.7, np.full_like(f, 255), k*.7, 0)
    elif tr == 'quema' and g < 3: f = _quema(f, (1., .62, .28)[g])
    elif tr == 'neg' and g < 2: f = 255-f
    elif tr == 'neg3' and g < 3:
        # firma: 1 cuadro del plano saliente en negativo (con su texto) → 1 normal del entrante → 1 casi negro → sigue
        if g == 0: f = 255-(ant if ant is not None else f)
        elif g == 2: f = cv2.convertScaleAbs(f, alpha=.16)
    elif tr == 'sol' and g < 3: f = _solar(f, (1., .6, .25)[g])
    elif tr == 'parp' and g < 4 and ant is not None:
        # parpadeo alterno saliente/entrante de 1 cuadro ×4 para entrar a tarjetas
        if g % 2 == 1: f = ant
    elif tr in ('lat', 'latv') and g < 6: f = _barrido(f, 1-expo((g+1)/6), tr == 'latv')
    elif tr == 'zoom' and g < 6:
        k = 1-expo((g+1)/6); a = f.astype(np.float32)
        for z in (1, 2, 3): a += s.cam(f, 1+.10*k*z)
        f = (a/4).astype(np.uint8)
    elif tr == 'desenf' and g < 5:
        k = 1-expo((g+1)/5); f = cv2.GaussianBlur(f, (0, 0), 1+s.U*.03*k)
    if q.get('sq') and n-g <= 3: f = cv2.convertScaleAbs(f, alpha=1+.5*(4-(n-g)), beta=18*(4-(n-g)))     # se quema antes del corte
    if q.get('qm') and n-g <= 1: f = _quema(f, .85)                                                    # el plano que sale también se quema en su último cuadro
    if q.get('inv') and n-g <= 1: f = 255-f                                                              # las tarjetas se invierten en su último cuadro
    return f
