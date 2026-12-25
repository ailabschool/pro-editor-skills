"""Piezas de marca y mecanismos reutilizables sobre motor.py: la tira del año, video dentro de la letra, halo de luz y logo."""
from motor import *
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']; DM = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def _dia(mes): return sum(DM[:mes])
def tira(c, mes, de=None, marcas=(), px=22., n=9, foto=None, num=None, y=1010, anio='2026'):
    """La tira del año: 365 rayitas. La cámara corre de un mes a otro y frena donde toca; las marcas naranjas son lo que ya se contó."""
    c.f = negro(); a, b = _dia(de if de is not None else max(0, mes-1)), _dia(mes); e = ioexpo((c.i+1.5)/n); e0 = ioexpo((c.i+.5)/n); x = lerp(a, b, e)+max(0, c.i-n)*.035; v = (e-e0)*(b-a)*px
    if foto: c.ventana(foto[0], 700, 560, 560, 620, t=(n-3)/FPS, modo='y', dur=.3, **foto[1])
    capa = np.zeros((H, W), np.uint8); nar = np.zeros((H, W), np.uint8); X0 = 250
    for d in range(max(0, int(x-X0/px)-2), min(365, int(x+(W-X0)/px)+3)):
        X = X0+(d-x)*px; ini = d in [_dia(m) for m in range(12)]; h = 150 if ini else 74 if d % 7 == 3 else 46; cv2.line(capa, (int(X), int(y-h)), (int(X), y), 255 if ini else 150 if d % 7 == 3 else 96, 4 if ini else 2)
        if d in marcas: cv2.line(nar, (int(X), int(y-210)), (int(X), y+26), 255, 7)
        if ini:
            m = [_dia(q) for q in range(12)].index(d); t, p, asc = letra(MESES[m][:3], 30, 600, False, 0); X_ = int(X-p+4); 
            if -80 < X_ < W-10 and m != mes: q = capa[y+34:y+34+t.shape[0], max(0, X_):X_+t.shape[1]]; s = t[:, max(0, -X_):][:, :q.shape[1]]; q[:] = np.maximum(q, (s*.6).astype(np.uint8))
    cv2.line(capa, (0, y), (W, y), 130, 2)
    if abs(v) > 6: capa = arrastre(capa, abs(v)*1.1); nar = arrastre(nar, abs(v)*1.1); capa = cv2.convertScaleAbs(capa, alpha=min(6, 1+abs(v)/60))
    tinta(c.f, capa, 0, 0, HUE); tinta(c.f, nar, 0, 0, NAR)
    if c.i >= n-4:
        g = c.i-(n-4); q = expo((g+1)/7); cv2.line(c.f, (X0, int(y-250*q)), (X0, y+40), hx(NAR), 6, cv2.LINE_AA); P_ = min(232, 930/max(1, largo(MESES[mes], 1000, 300, False, -.065))*1000); c.gigante(MESES[mes], 76, y+210, P_, est='300', al='l', t=(n-4)/FPS, dur=.4, tr=-.065); c.micro(86, y+350, [anio+'   '+(num or '')], px=36, est='mono', col='#b3afb7', t=(n-2)/FPS, vel=120)
    if abs(v) > 6: c.f = canales(c.f, min(14, abs(v)*.05))
def letra_video(c, txt, x, y, px, clips, cada=4, est='900', tr=-.07, t=0., fondo=None):
    """La palabra es la ventana: el metraje corre dentro de las letras y cambia cada pocos cuadros."""
    if c.t < t: return
    w, it, _ = estilo(est); m, p, asc = letra(txt, px, w, it, tr); g = int((c.t-t)*FPS+.01); n, i, look = clips[min(len(clips)-1, g//cada)] if g//cada < len(clips) else clips[-1]
    e = expo((g+1)/9); s = 1+(1-e)*.35; X, Y, z = c.P(x, y); s *= z; M = np.float32([[s, 0, X-m.shape[1]/2*s], [0, s, Y-(p+asc-px*.36)*s]]); k = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
    im = etalona(encuadra(fuente(ruta(n))(i+g/FPS), W, H, 1.02, foco(n)), look); c.f = mezcla(c.f, im, k)
def halo(f, x, y, r, col=NAR, a=1.):
    """Luz suave aditiva."""
    R = int(r*3); m = cache(('halo', R), lambda: (lambda yy, xx: np.clip(1-np.hypot(xx-R, yy-R)/R, 0, 1)**2.6)(*np.mgrid[0:2*R, 0:2*R].astype(np.float32))); X0, Y0 = int(x-R), int(y-R); a0, b0, a1, b1 = max(0, X0), max(0, Y0), min(W, X0+2*R), min(H, Y0+2*R)
    if a1 <= a0 or b1 <= b0: return
    q = f[b0:b1, a0:a1].astype(np.float32); q += (m[b0-Y0:b1-Y0, a0-X0:a1-X0]*a)[..., None]*np.array(hx(col), np.float32); f[b0:b1, a0:a1] = np.clip(q, 0, 255).astype(np.uint8)
def logo(c, png, x, y, w, t=0., a=1.):
    """Tu logo en PNG con transparencia, w = ancho en pantalla."""
    if c.t < t: return
    im = cache(('logo', png), lambda: cv2.imread(ruta(png), cv2.IMREAD_UNCHANGED)); e = expo((c.t-t+1/FPS)/.5)
    k = w/im.shape[1]*(.9+.1*e); r = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pega(c.f, r, x-r.shape[1]/2, y-r.shape[0]/2, a*cl(e*1.4))
