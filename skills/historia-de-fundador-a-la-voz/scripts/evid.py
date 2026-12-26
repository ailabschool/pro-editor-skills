"""evid.py · evidencia sobre una placa fotografiada (la usan 'sellos', 'estado' y 'turno' cuando llevan placa).
Todo se compone UNA vez en un lienzo grande en coordenadas de la mesa (foto + hoja con su sombra y su luz) y la cámara solo lo recorre.
Unidades: la placa mide 1×1; la hoja se da en anchos de cuadro."""
import cv2, glob, math, os, numpy as np
from filme import cl, sua, expo, P as B
R_ = math.radians
def ruta(i):
    """la elegida; si todavía no existe, la primera cruda"""
    for p in (f'{B}/gen/{i}.png', f'{B}/gen/crudo/{i}__1.png', *sorted(glob.glob(f'{B}/gen/crudo/{i}__*.png'))):
        if os.path.exists(p): return p
    raise FileNotFoundError(f'evidencia: no encuentro la placa «{i}» en gen/ ni en gen/crudo/')
def placa(i, margen=None):
    """BGR cuadrada sin el marco redondeado de la ventanilla (las crudas se recortan 3.2 % por lado; las elegidas ya vienen recortadas)"""
    p = ruta(i); im = cv2.imread(p); h, w = im.shape[:2]; m = (.032 if '/crudo/' in p else .004) if margen is None else margen; a, b = int(w*m), int(h*m); return im[b:h-b, a:w-a]
def ruido(h, w, sig, sem):
    k = max(1, int(sig/2)); a = np.random.default_rng(sem).normal(0, 1, (h//k+3, w//k+3)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), max(.6, sig/k)); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
def lee(im):
    """qué hay en la placa: máscara de objetos (0..1), luz de la mesa y dónde está la lámpara"""
    n = 256; p = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32); L = cv2.GaussianBlur(p.mean(2), (0, 0), 1.4); g = np.hypot(cv2.Sobel(L, 5, 1, 0, ksize=3), cv2.Sobel(L, 5, 0, 1, ksize=3))/8/(cv2.GaussianBlur(L, (0, 0), 6)+14)
    o = (g > .075).astype(np.uint8); o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (13, 13))); k, lab, st, _ = cv2.connectedComponentsWithStats(o); o = np.isin(lab, [j for j in range(1, k) if st[j, 4] > 60]).astype(np.uint8); o = cv2.dilate(o, np.ones((5, 5), np.uint8)).astype(np.float32)
    # luz de la mesa: promedio ancho sin contar los objetos; la lámpara es el centro de lo más claro
    w = (1-o*.93); S = cv2.GaussianBlur(p*w[..., None], (0, 0), n*.05)/np.maximum(cv2.GaussianBlur(w, (0, 0), n*.05), .05)[..., None]; l = S.mean(2); y, x = np.mgrid[0:n, 0:n]/n; q = np.clip(l-np.percentile(l, 95), 0, None)**1.0; q = q/max(q.sum(), 1e-6)
    lx, ly = float((q*x).sum()), float((q*y).sum()); c = (S*q[..., None]).sum((0, 1)); som = S[l < np.percentile(l, 45)].mean(0)
    q_ = cv2.dilate((p.max(2) > 205).astype(np.float32), np.ones((9, 9), np.uint8)); return {'obj': o, 'quema': q_, 'luz': l, 'lamp': (lx, ly), 'calido': c/max(c.max(), 1), 'frio': som/max(som.max(), 1)}
def encuadra(info, w0, h0, pw, ph):
    """mueve la ventana (w0×h0, en placas) para que la hoja pw×ph caiga en mesa libre, cerca de la luz y con objetos asomando en las orillas"""
    n = 256; o = cv2.integral(info['obj']); l = cv2.integral(info['luz'].astype(np.float32)/max(1, info['luz'].max())); qm = cv2.integral(info['quema']); mejor = None
    def s(I, cx, cy, w, h): a, b, c, d = [int(np.clip(v*n, 0, n)) for v in (cx-w/2, cy-h/2, cx+w/2, cy+h/2)]; return (I[d, c]-I[b, c]-I[d, a]+I[b, a])/max(1, (c-a)*(d-b))
    for cx in np.linspace(w0/2, 1-w0/2, 17 if w0 < .97 else 1):
        for cy in np.linspace(h0/2, 1-h0/2, 17 if h0 < .97 else 1):
            k = 6*s(o, cx, cy, pw*1.10, ph*1.06)-.9*s(l, cx, cy, pw, ph)-1.2*min(.12, s(o, cx, cy, w0, h0))-.5*s(l, cx, cy, w0, h0)+.10*abs(cx-.5)+14*s(qm, cx, cy, w0, h0)       # la lámpara misma, fuera de cuadro
            if mejor is None or k < mejor[0]: mejor = (k, float(cx), float(cy))
    return mejor[1:]
class Mesa:
    """lienzo de la mesa con la hoja puesta. W,H = cuadro; ancho = ancho de la hoja en fracción del ancho del cuadro al arrancar; zmax = cuánto se acerca la cámara (define la resolución)"""
    def __init__(o, W, H, pid, tex, ancho, giro=-4., zmax=1.2, enc=None, hoja=(.5, .5), lampara=None, w0=None, relieve=None, exp=1., amb=.30, fuerza=1., sombra=1., alto_l=.50, calidez=.38):
        im = placa(pid); P = im.shape[0]; inf = lee(im); o.inf = inf; V = H > W; w0 = w0 or (.95*W/H if V else .95); h0 = w0*H/W; th, tw = tex.shape[:2]; asp = th/tw; pw = ancho*w0; ph = pw*asp; o.enc = enc or encuadra(inf, w0, h0, pw, min(ph, h0*.98))
        o.W, o.H, o.w0, o.zmax = W, H, w0, zmax; m = .05; K = o.K = W/w0*zmax                       # K = píxeles de lienzo por placa
        o.x0, o.y0 = o.enc[0]-w0/2-m*w0, o.enc[1]-h0/2-m*w0; cw, ch = int((w0*(1+2*m))*K), int((h0+2*m*w0)*K); o.cw, o.ch = cw, ch
        A = np.float32([[K/P, 0, -o.x0*K], [0, K/P, -o.y0*K]]); src = im if K/P < 1.25 else cv2.GaussianBlur(im, (0, 0), .8); C = cv2.warpAffine(src, A, (cw, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        # ── hoja ── u,v en anchos de hoja; centro en el cuadro inicial (hoja = fracción del cuadro)
        o.pc = (o.enc[0]+(hoja[0]-.5)*w0, o.enc[1]+(hoja[1]-.5)*h0); w = o.w = pw*K; X0, Y0 = (o.pc[0]-o.x0)*K, (o.pc[1]-o.y0)*K; o.X0, o.Y0, o.asp, o.giro = X0, Y0, asp, giro; co, si = math.cos(R_(giro)), math.sin(R_(giro)); o.co, o.si = co, si
        lx, ly = lampara or inf['lamp']; o.lamp = (lx, ly); d = np.float32([(lx-o.pc[0]), (ly-o.pc[1])])/pw; dn = float(np.hypot(*d)); l2 = d/max(dn, 1e-3)
        rx, ry = (.5*(abs(co)+asp*abs(si))+.17)*w, (.5*(abs(si)+asp*abs(co))+.17)*w; a0, b0, a1, b1 = max(0, int(X0-rx)), max(0, int(Y0-ry)), min(cw, int(X0+rx)), min(ch, int(Y0+ry)); o.caja = (a0, b0, a1, b1); y, x = np.mgrid[b0:b1, a0:a1].astype(np.float32); dx, dy = (x-X0)/w, (y-Y0)/w
        aH = lambda dx, dy: (dx*co+dy*si+.5, -dx*si+dy*co+asp/2); u, v = aH(dx, dy); rel = relieve or (lambda u, v: 0*u); D = 2.6; z = rel(np.clip(u, -.06, 1.06), np.clip(v, -.06, asp+.06)).astype(np.float32); k = z/D; uu, vv = aH(dx*(1-k), dy*(1-k))     # lo levantado queda más cerca de la cámara: la orilla se curva sola
        mx, my = uu*tw-.5, vv*tw-.5; pap = cv2.remap(tex, mx, my, cv2.INTER_AREA if tw > w*1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ond = lambda s_: .0011*cv2.GaussianBlur(np.random.default_rng(s_).normal(0, 1, 460).astype(np.float32)[None], (0, 0), 22)[0, 30:430]*3; o1, o2, o3, o4 = [ond(z_) for z_ in (1, 2, 3, 4)]; iu, iv = np.clip(uu*399, 0, 399).astype(np.int16), np.clip(vv/asp*399, 0, 399).astype(np.int16)
        sd = np.minimum(np.minimum(uu-o1[iv], 1-uu-o2[iv]), np.minimum(vv-o3[iu], asp-vv-o4[iu])); rc = .004; al = np.clip(sd*w/1.5+.5, 0, 1)
        # sombra: la hoja tapa la luz de la lámpara; donde se levanta, la sombra se separa
        zs = z*1.15+.0025
        def tapa(kk, gr): q = 4; U, V_ = aH((dx+l2[0]*(zs*kk+gr))[::q, ::q], (dy+l2[1]*(zs*kk+gr))[::q, ::q]); return np.clip(np.minimum(np.minimum(U, 1-U), np.minimum(V_, asp-V_))*w/q+.5, 0, 1).astype(np.float32)
        t1, t2, t3 = tapa(1., .002), tapa(1.6, .012), tapa(1., .02); e = w/4; s1 = cv2.GaussianBlur(t1, (0, 0), max(.5, .0035*e)); s2 = cv2.GaussianBlur(t2, (0, 0), .016*e); s3 = cv2.GaussianBlur(t3, (0, 0), .055*e); so = 1-(1-.62*s1)*(1-.50*s2)*(1-.34*s3); so = cv2.resize(so, (a1-a0, b1-b0), interpolation=cv2.INTER_LINEAR)*sombra
        # luz: lámpara puntual (posición leída de la placa) + ambiente frío; el relieve la recibe rasante
        gx, gy = cv2.Sobel(z, 5, 1, 0, ksize=3)/8*w, cv2.Sobel(z, 5, 0, 1, ksize=3)/8*w; gx, gy = cv2.GaussianBlur(gx, (0, 0), 1.2), cv2.GaussianBlur(gy, (0, 0), 1.2); hl = alto_l/pw; vx, vy = d[0]-dx, d[1]-dy; vz = hl; nn = np.sqrt(vx*vx+vy*vy+vz*vz); lam = np.clip((-gx*vx*fuerza-gy*vy*fuerza+vz)/nn, 0, None)*(hl*hl/(nn*nn)); lam = lam/max(1e-6, float(np.percentile(lam[al > .9], 97)))
        lam = lam*(1+.03*cv2.resize(ruido(64, 64, 14, 5), (a1-a0, b1-b0), interpolation=cv2.INTER_CUBIC)); wc = inf['calido']/inf['calido'].max(); fr = inf['frio']/inf['frio'].max(); wc = (1-calidez)*np.float32([.84, .95, 1.])+calidez*np.maximum(wc, .30).astype(np.float32); wc /= wc.max(); fr = .75*np.float32([.94, 1., .90])+.25*fr.astype(np.float32); E = (lam[..., None]*(1-amb)*wc+amb*fr)*exp
        rim = np.exp(-np.clip(sd*w, 0, None)/(1.1*max(1, w/900))); nu = np.where(uu < .5, np.float32(-1), np.float32(1)); nv = np.where(vv < asp/2, np.float32(-1), np.float32(1)); ex = np.minimum(uu, 1-uu) < np.minimum(vv, asp-vv); eu, ev = np.where(ex, nu, np.float32(0)), np.where(ex, np.float32(0), nv); ox, oy = eu*co-ev*si, eu*si+ev*co; E = E*(1+.30*rim*(ox*l2[0]+oy*l2[1]))[..., None]     # canto del papel: claro del lado de la lámpara, oscuro del otro
        del lam, nn, vx, vy, gx, gy, x, y, u, v, k, z, zs, mx, my, iu, iv, nu, nv, ex, eu, ev, ox, oy, rim, sd, uu, vv, dx, dy
        Z = C[b0:b1, a0:a1].astype(np.float32); Z = Z*(1-so[..., None]*np.float32([.94, .98, 1.])); lit = pap.astype(np.float32)*E; lit = np.where(lit > 205, 205+(1-np.exp(-(lit-205)/38))*38, lit); a = al[..., None]; C[b0:b1, a0:a1] = np.clip(Z*(1-a)+lit*a, 0, 255).astype(np.uint8); o.al = (al*255).astype(np.uint8)
        nit = .55*zmax; q_ = C[b0:b1, a0:a1]; q_[:] = cv2.GaussianBlur(q_, (0, 0), nit)               # la hoja queda con la misma definición que la foto
        o.C = C; o.N = [C, cv2.resize(C, (cw//2, ch//2), interpolation=cv2.INTER_AREA)]
    def punto(o, u, v):
        """de la hoja (u en anchos de hoja, v igual) al lienzo"""
        du, dv = (u-.5)*o.w, (v-o.asp/2)*o.w; return o.X0+du*o.co-dv*o.si, o.Y0+du*o.si+dv*o.co
    def niveles(o, C, caja=None, base=None):
        """vuelve a sacar el nivel chico; si solo cambió una caja, únicamente ahí"""
        if caja is None: return [C, cv2.resize(C, (o.cw//2, o.ch//2), interpolation=cv2.INTER_AREA)]
        a, b, c, d = caja; a, b = a//2*2, b//2*2; c, d = min(o.cw//2*2, (c+1)//2*2), min(o.ch//2*2, (d+1)//2*2); n = base.copy(); n[b//2:d//2, a//2:c//2] = cv2.resize(C[b:d, a:c], ((c-a)//2, (d-b)//2), interpolation=cv2.INTER_AREA); return [C, n]
    def matriz(o, cx, cy, z, rot=0., cab=0., lad=0., sx=.5, sy=.5):
        """cx,cy: punto del lienzo que cae en (sx,sy) del cuadro; z = 1 es el encuadre inicial; cab/lad: inclinación en grados (perspectiva)"""
        W, H = o.W, o.H; f = z/o.zmax; c, s = math.cos(R_(rot))*f, math.sin(R_(rot))*f; A = np.float64([[c, -s, 0], [s, c, 0], [0, 0, 1]])@np.float64([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]]); D = 2.4*max(W, H); Pp = np.float64([[1, 0, 0], [0, 1, 0], [math.tan(R_(lad))/D, math.tan(R_(cab))/D, 1]]); T = np.float64([[1, 0, W*sx], [0, 1, H*sy], [0, 0, 1]]); return T@Pp@A
    def camara(o, N, **p):
        W, H = o.W, o.H; f = p['z']/o.zmax; M = o.matriz(**p)
        fl = dict(flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); t = cl((.98-f)/.44); a = cv2.warpPerspective(N[0], M, (W, H), **fl) if t < 1 else None
        if t > 0: M2 = M@np.float64([[2, 0, .5], [0, 2, .5], [0, 0, 1]]); b = cv2.warpPerspective(N[1], M2, (W, H), **fl); a = b if a is None else cv2.addWeighted(a, 1-t, b, t, 0)
        return a
def foco(s, f, clave, fx, fy, kx, ky, tope, nit=.10):
    """profundidad de campo: nítido en (fx,fy) del cuadro; pierde foco hacia afuera con pesos kx,ky; tope en fracción de U"""
    W, H, U = s.W, s.H, s.U; q = 4; y, x = np.mgrid[0:H//q+1, 0:W//q+1].astype(np.float32)*q; r = np.sqrt(((x-fx*W)/U*kx)**2+((y-fy*H)/U*ky)**2); w = np.clip((r-nit)/.55, 0, 1); w = w*w*(3-2*w)
    p = cv2.resize(f, (W//2, H//2), interpolation=cv2.INTER_AREA); b1 = cv2.resize(cv2.GaussianBlur(p, (0, 0), tope*U*.38/2), (W, H), interpolation=cv2.INTER_LINEAR); p4 = cv2.resize(p, (W//4, H//4), interpolation=cv2.INTER_AREA); b2 = cv2.resize(cv2.GaussianBlur(p4, (0, 0), tope*U/4), (W, H), interpolation=cv2.INTER_LINEAR)
    w = cv2.resize(w, (W, H), interpolation=cv2.INTER_LINEAR); a = np.clip(w*2, 0, 1); b = np.clip(w*2-1, 0, 1); f = cv2.blendLinear(f, b1, 1-a, a); return cv2.blendLinear(f, b2, 1-b, b)
def barrido(f, M0, M1, U, obt=.5):
    """desenfoque de movimiento con obturador a 180°: arrastra el cuadro por la trayectoria real de la cámara (M0 → M1, un cuadro) en 2^k muestras con k pasadas"""
    H, W = f.shape[:2]; R = M1@np.linalg.inv(M0); R /= R[2, 2]; P = np.float64([[0, 0, 1], [W, 0, 1], [W, H, 1], [0, H, 1], [W/2, H/2, 1]]).T; Q = R@P; v = float(np.hypot(*((Q[:2]/Q[2])-P[:2])).max())*obt
    if v < .0016*U: return f
    k = min(5, max(1, math.ceil(math.log2(v/(.0016*U))))); I = np.eye(3)
    for i in range(1, k+1): f = cv2.addWeighted(f, .5, cv2.warpPerspective(f, I+(R-I)*obt/2**i, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, 0)
    return f
def asienta(t, a=.42):
    """resorte sin rebote: 0 → 1, arranca con el golpe y se frena solo"""
    return 0. if t <= 0 else 1-(1+a*t)*math.exp(-a*t)
def pulso(g, am=1.):
    """respiración de mano: tres senos que no se repiten"""
    return am*(.6*math.sin(g*.083+.4)+.3*math.sin(g*.147+1.9)+.1*math.sin(g*.31)), am*(.6*math.sin(g*.071+2.2)+.3*math.sin(g*.129+.3)+.1*math.sin(g*.27+1))
# ── un papelito en la mano ──
def recorte(i, margen=None):
    """fracción que placa() quita por lado: para cuadrar el mapa de profundidad con la foto"""
    return (.032 if '/crudo/' in ruta(i) else .004) if margen is None else margen
def papelito(im):
    """encuentra el papel claro que sostiene la mano: esquinas (sup-izq, sup-der, inf-der, inf-izq en px) y máscara suave SIN el dedo que lo tapa"""
    P = im.shape[0]; n = 900; k = P/n; p = cv2.GaussianBlur(cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA), (0, 0), 1.2).astype(np.float32); L = p.mean(2); lab = cv2.cvtColor((p/255), cv2.COLOR_BGR2LAB); mejor = None; gr = np.hypot(cv2.Sobel(L, 5, 1, 0), cv2.Sobel(L, 5, 0, 1))/8; gr = cv2.dilate(gr, np.ones((3, 3), np.uint8))
    for q in (99.5, 99, 98.4, 97.5, 96, 94, 91, 87):        # sube la vara hasta que aparece una mancha compacta, lisa y casi rectangular
        m = (L > np.percentile(L, q)*.80).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); c, lb, st, ce = cv2.connectedComponentsWithStats(m)
        for j in range(1, c):
            a = st[j, 4]
            if not .003*n*n < a < .16*n*n: continue
            M = (lb == j).astype(np.uint8); ct = max(cv2.findContours(M, 0, 2)[0], key=cv2.contourArea); (cx, cy), (w, h), _ = cv2.minAreaRect(ct); lis = float(L[lb == j].std()/L[lb == j].mean()); q_ = ct[:, 0]; filo = float(np.median(gr[q_[:, 1], q_[:, 0]])/L[lb == j].mean())
            if q_.min() < 6 or q_.max() > n-7: continue
            no = 3*a/max(1, w*h)+4*min(.12, filo)-1.2*lis-.7*math.hypot(cx/n-.5, cy/n-.45)+.10*math.log(a/(.003*n*n))
            if min(w, h) > .03*n and (mejor is None or no > mejor[0]): mejor = (no, M, ct)
    if mejor is None: raise ValueError('turno: no encuentro el papelito en la foto; pasa q["esquinas"] (4 puntos 0..1)')
    _, M, ct = mejor; dt = cv2.distanceTransform(M, 2, 5); _, r0, _, (sx, sy) = cv2.minMaxLoc(dt); nu = np.zeros((n, n), np.uint8); cv2.circle(nu, (sx, sy), max(3, int(r0*.8)), 1, -1); lb2 = cv2.GaussianBlur(lab, (0, 0), 2.); med = np.median(lb2[nu > 0], 0); sg = np.std(lb2[nu > 0], 0); D = np.sqrt((((lb2-med)/np.maximum(np.float32([13, 2.5, 2.7]), 3*sg.astype(np.float32)))**2).sum(2))       # color del papel tomado en su centro: la piel se separa por tono, no por brillo
    caj = cv2.dilate(M, np.ones((9, 9), np.uint8)); m = ((D < 1.) & (caj > 0)).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); c, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1+int(np.argmax(st[1:, 4]))).astype(np.uint8)
    ct = max(cv2.findContours(m, 0, 1)[0], key=cv2.contourArea)[:, 0].astype(np.float32); R = cv2.boxPoints(cv2.minAreaRect(ct.reshape(-1, 1, 2))); s = R.sum(1); R = np.roll(R, -int(np.argmin(s)), 0)
    if float((R[1]-R[0])[0]*(R[2]-R[1])[1]-(R[1]-R[0])[1]*(R[2]-R[1])[0]) < 0: R = R[[0, 3, 2, 1]]
    ln = []; tam = min(np.linalg.norm(R[1]-R[0]), np.linalg.norm(R[2]-R[1]))
    for j in range(4):                                      # cada lado: recta robusta con los puntos pegados a ese lado (el dedo queda fuera por recorte)
        a, b = R[j], R[(j+1) % 4]; d = (b-a)/np.linalg.norm(b-a); nn = np.float32([d[1], -d[0]]); t = (ct-a)@d/np.linalg.norm(b-a); e = (ct-a)@nn; Q = ct[(np.abs(e) < .14*tam) & (t > .06) & (t < .94)]
        for tol in (.06, .03, .015):
            vx, vy, x0, y0 = cv2.fitLine(Q, cv2.DIST_HUBER, 0, .01, .01).ravel(); r = np.abs((Q[:, 0]-x0)*vy-(Q[:, 1]-y0)*vx); Q2 = Q[r < max(1.2, tol*tam)]; Q = Q2 if len(Q2) > 12 else Q
        ln.append(np.cross([x0, y0, 1], [x0+vx, y0+vy, 1]))
    E = [np.cross(ln[j-1], ln[j]) for j in range(4)]; E = np.float32([z[:2]/z[2] for z in E]); cu = cv2.fillConvexPoly(np.zeros((n, n), np.uint8), np.int32(np.round(E)), 1); som = ((np.abs(lb2[..., 1]-med[1]) < 4.2) & (np.abs(lb2[..., 2]-med[2]) < 5) & (lb2[..., 0] > .60*med[0]) & (cu > 0) & (cv2.dilate(m, np.ones((41, 41), np.uint8)) > 0)).astype(np.uint8); m = cv2.morphologyEx(np.maximum(m, som), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); E = E*k; m = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (P, P), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6*k); return E, np.clip((m-.5)*1.6+.5, 0, 1)
def capas(i, im, margen=None, corte=None):
    """separa la mano del fondo con el mapa de profundidad: (alfa, fondo con el hueco relleno). Si no hay mapa, None: la foto se mueve entera"""
    try: import profundidad; d = profundidad.mapa(i)
    except Exception as e: print('turno: sin mapa de profundidad, sin paralaje ·', e); return None
    m = recorte(i, margen); h, w = d.shape; a, b = int(w*m), int(h*m); P = im.shape[0]; d = cv2.resize(d[b:h-b, a:w-a], (P, P), interpolation=cv2.INTER_LINEAR); t = corte or float(cv2.threshold((np.clip(d, 0, .5)*510).astype(np.uint8), 0, 255, cv2.THRESH_OTSU)[0])/510; al = np.clip((d-t*.75)/(t*.5), 0, 1).astype(np.float32); al = cv2.GaussianBlur(al, (0, 0), 1.3)
    n = 480; w_ = 1-cv2.dilate(cv2.resize(al, (n, n), interpolation=cv2.INTER_AREA), np.ones((9, 9), np.uint8)); w_ = np.clip(w_, 0, 1); p = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32); f = p*w_[..., None]; W_ = w_.copy()
    for s in (4, 9, 20, 44, 90): g = cv2.GaussianBlur(p*w_[..., None], (0, 0), s); q = cv2.GaussianBlur(w_, (0, 0), s); k = np.clip(q*6, 0, 1)*(1-W_); f += (g/np.maximum(q, 1e-3)[..., None])*k[..., None]; W_ += k
    g = cv2.GaussianBlur(p*w_[..., None], (0, 0), 140)/np.maximum(cv2.GaussianBlur(w_, (0, 0), 140), 1e-4)[..., None]; f += g*(1-W_)[..., None]; A = cv2.dilate(al, np.ones((13, 13), np.uint8)); A = cv2.GaussianBlur(A, (0, 0), 5)[..., None]; F = cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.5), (P, P), interpolation=cv2.INTER_CUBIC); return al, np.clip(im*(1-A)+F*A, 0, 255).astype(np.uint8)
