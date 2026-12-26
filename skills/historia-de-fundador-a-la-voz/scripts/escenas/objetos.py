"""objetos.py · dos objetos de estudio sobre blanco: 'tarjeta' (la tarjeta morada) y 'turno' (el papelito de la sala de espera, cierre).
Trazador propio en NumPy/OpenCV: geometría 3D real + reflejo del estudio (mapa de luces) calculado por punto, sin imágenes prefabricadas. Todo es paramétrico."""
import cv2, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from filme import cl, sua, expo, letra, fnt, B
import evid
R_ = math.radians
_lin = lambda c: ((np.asarray(c, np.float32)/255)**2.2).astype(np.float32)          # sRGB → luz
hexa = lambda h: [int(h[i:i+2], 16) for i in (5, 3, 1)]                               # '#rrggbb' → BGR
_LUT = np.clip((np.arange(4097)/4096.)**(1/2.2)*255, 0, 255).astype(np.float32)
def _srgb(x):                                                                          # luz → sRGB 0..255 (con hombro suave en lo alto)
    x = np.minimum(x, .82+.18*(1-np.exp(-np.maximum(x-.82, 0)/.18))) if x.max() > .82 else x
    return _LUT[np.clip(x*4096, 0, 4096).astype(np.int32)]
def rot(ya, pi, ro):
    a, b, c = R_(ya), R_(pi), R_(ro); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.float32([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])@np.float32([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])@np.float32([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
# ejes: x a la derecha, y hacia abajo, z hacia la cámara
# ───────────────────────── luces del estudio: mapa en grados (u: izquierda-derecha, v: arriba-abajo), 2 px por grado ─────────────────────────
def _estudio():
    H, W = 360, 720; v, u = np.mgrid[0:H, 0:W].astype(np.float32); u = u/2-180; v = v/2-90
    def caja(cu, cv, a, b, ro=0, bl=2.):
        c, s = math.cos(R_(ro)), math.sin(R_(ro)); x = (u-cu)*c+(v-cv)*s; y = -(u-cu)*s+(v-cv)*c
        return np.clip((a-abs(x))/bl+.5, 0, 1)*np.clip((b-abs(y))/bl+.5, 0, 1)
    e = .16+.20*np.clip((-v+20)/110, 0, 1)
    e = e+1.05*caja(-52, -46, 34, 22, -8, 8)+6.5*caja(33, -6, 2.6, 62, 22, 1.5)+4.*caja(42, -6, .9, 62, 22, 1.)+1.6*caja(-96, 0, 10, 50)+2.6*caja(98, -8, 12, 54)+.5*caja(0, 74, 90, 14, 0, 10)
    pad = lambda s: cv2.GaussianBlur(np.hstack([e[:, -120:], e, e[:, :120]]).astype(np.float32), (0, 0), s)[:, 120:-120]
    return {'mate': pad(17), 'satin': pad(2.6), 'metal': pad(9), 'canto': pad(5)}
def _luz(m, u, v): return cv2.remap(m, np.mod(u*2+360, 720).astype(np.float32), np.clip(v*2+180, 0, 359).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
# ───────────────────────── tarjeta ─────────────────────────
CW, CH, CR = 85.6, 53.98, 3.6; MG = 1.0                                               # mm; MG = margen transparente alrededor
def _tex(K=20):
    """color (luz), inclinación del relieve en grados, metal y alfa; frente y reverso. K px por mm"""
    W, H = int((CW+2*MG)*K), int((CH+2*MG)*K); rng = np.random.default_rng(7); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xm, ym = xx/K-MG, yy/K-MG
    dx = np.abs(xm-CW/2)-(CW/2-CR); dy = np.abs(ym-CH/2)-(CH/2-CR); sd = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))+np.minimum(np.maximum(dx, dy), 0)-CR; al = np.clip(.5-sd*K, 0, 1)
    gx = cv2.Sobel(sd, cv2.CV_32F, 1, 0, ksize=3)*K/8; gy = cv2.Sobel(sd, cv2.CV_32F, 0, 1, ksize=3)*K/8
    t = np.clip(xm/CW*.7+ym/CH*.45-.06, 0, 1)[..., None]; col = np.float32(hexa('#9406cc'))*(1-t)+np.float32(hexa('#5a0f9f'))*t
    alt = np.zeros((H, W), np.float32); met = alt.copy(); q = lambda *a: [round(z*K) for z in a]
    lz = lambda: Image.new('L', (W, H), 0); X = lambda u: (MG+9.6+12.6*u)*K; Y = lambda v: (MG+18.6+10.8*v)*K
    P = lz(); ImageDraw.Draw(P).rounded_rectangle((X(0), Y(0), X(1), Y(1)), 1.9*K, fill=255); m = np.array(P)
    P = lz(); d = ImageDraw.Draw(P); g = max(1, round(.27*K))
    for v in (.27, .5, .73): d.line((X(0), Y(v), X(.31), Y(v)), fill=255, width=g); d.line((X(.69), Y(v), X(1), Y(v)), fill=255, width=g)
    d.rounded_rectangle((X(.31), Y(.17), X(.69), Y(.83)), 1.6*K, outline=255, width=g); d.line((X(.5), Y(0), X(.5), Y(.17)), fill=255, width=g); d.line((X(.5), Y(.83), X(.5), Y(1)), fill=255, width=g)
    f_ = lambda a, s: cv2.GaussianBlur(a, (0, 0), s*K).astype(np.float32)/255
    s_ = cv2.bitwise_and(np.array(P), m); ms, ss = f_(m, .05), f_(s_, .055); cep = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=1.2*K, sigmaY=.04*K); cep /= cep.std()
    met = ms*(1-.75*ss); chip = np.float32([140, 192, 226])*(1+.03*cep[..., None])*(1-ss[..., None]*.62); col = col*(1-ms[..., None])+chip*ms[..., None]
    ran = f_(cv2.dilate(m, np.ones((5, 5), np.uint8)), .06)-f_(m, .05); col = col*(1-.55*np.clip(ran, 0, 1)[..., None]); alt += .10*ms-.07*ss
    P = lz(); d = ImageDraw.Draw(P); ax, ay = (MG+25.4)*K, Y(.5)
    for r in (1.5, 2.85, 4.2, 5.55): d.arc((ax-r*K, ay-r*K, ax+r*K, ay+r*K), -34, 34, fill=255, width=round(.62*K))
    a = f_(np.array(P), .035)[..., None]*.82; col = col*(1-a)+np.float32([250, 228, 238])*a
    P = lz(); d = ImageDraw.Draw(P); f = fnt('Medium', round(5.1*K)); x = (MG+9.6)*K                 # número en relieve, casi todo ceros: genérico a propósito
    for gr in ('0000', '0000', '0000', '0144'):
        for c in gr: w = f.getlength(c); d.text((x+(3.6*K-w)/2, (MG+37.0)*K), c, font=f, fill=255); x += 3.6*K
        x += 2.7*K
    nu = np.array(P); a = f_(nu, .05)[..., None]*.10; col = col*(1-a)+np.float32([255, 170, 220])*a; alt += .13*f_(nu, .13)
    tx = -cv2.Sobel(alt, cv2.CV_32F, 1, 0, ksize=3)*K/8*57; ty = -cv2.Sobel(alt, cv2.CV_32F, 0, 1, ksize=3)*K/8*57
    gr = lambda: cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)
    k = 1-ms; tx += gr()*2.6*k; ty += gr()*2.6*k                                                     # micro-textura mate
    b = np.clip(1+(sd+.02)/.42, 0, 1)**1.6*52; bx, by = gx*b, gy*b                                    # canto matado: redondea la orilla y agarra luz
    rev = np.float32(hexa('#7a0ab4'))*(1-t)+np.float32(hexa('#4a0f8c'))*t; rev = np.broadcast_to(rev, col.shape).copy(); rev[(ym > 5) & (ym < 17)] = (26, 20, 22); rev[(ym > 22) & (ym < 30) & (xm > 9) & (xm < 58)] = (224, 226, 230)
    o = lambda c, tx, ty, met: np.dstack([_lin(np.clip(c, 0, 255)), tx, ty, met, al]).astype(np.float32)
    return o(col, tx+bx, ty+by, met), o(rev, gr()*2.4+bx, gr()*2.4+by, met*0)
def _cara(s, K, atras, w):
    """textura a la medida (w px de ancho de la tarjeta)"""
    T = s.memo('obj_tex', _tex)[1 if atras else 0]; e = w/(CW*20); r = lambda a: cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA); return np.dstack([r(T[..., :4]), r(T[..., 4:])]) if e < 1 else T
CONT = np.float32([(cx+(CR/CW)*math.cos(R_(a0+90*i/14)), cy+(CR/CW)*math.sin(R_(a0+90*i/14)), math.cos(R_(a0+90*i/14)), math.sin(R_(a0+90*i/14))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for cx, cy in [(sx*(.5-CR/CW), sy*(CH/CW/2-CR/CW))] for i in range(15)])
GR = .0260; DC = 3.3                                                                  # grueso del plástico (algo exagerado) y distancia de cámara, en anchos de tarjeta
def _proy(P, cx, cy, e): k = DC/(DC-P[..., 2]); return np.stack([cx+P[..., 0]*k*e, cy+P[..., 1]*k*e], -1)
def _dib_tarjeta(s, L, Rm, T, cx, cy, e, tw, esp):
    """suma a L (H×W×4 premultiplicado, luz) la tarjeta con giro Rm, posición T, tamaño e px"""
    E = s.memo('obj_est', _estudio); N = Rm[:, 2]; at = N[2]*DC-N@T < 0; Q = Rm@np.diag(np.float32([-1, 1, -1])) if at else Rm
    TX = _cara(s, 0, at, tw); h, w = TX.shape[:2]; hw, hh = .5+MG/CW, CH/CW/2+MG/CW
    # reflejo base en rejilla gruesa: varía suave en una cara plana
    gy, gx = np.mgrid[-hh:hh:14j, -hw:hw:22j].astype(np.float32); P = np.stack([gx, gy, gx*0], -1)@Q.T+T; V = np.float32([0, 0, DC])-P; V /= np.linalg.norm(V, axis=-1, keepdims=True); n = Q[:, 2]; r = 2*(V@n)[..., None]*n-V
    u = cv2.resize(np.degrees(np.arctan2(r[..., 0], r[..., 2])).astype(np.float32)*esp, (w, h)); v = cv2.resize(np.degrees(np.arcsin(np.clip(r[..., 1], -1, 1))).astype(np.float32), (w, h))
    tx, ty, me, al = (TX[..., i] for i in (3, 4, 5, 6)); ou = 2*(tx*Q[0, 0]+ty*Q[0, 1])*esp; ov = 2*(tx*Q[1, 0]+ty*Q[1, 1])
    LK = np.float32([-.42, -.62, .66]); d = np.float32([-.9, -1.7, 2.1])-P; dn = np.linalg.norm(d, axis=-1); E0 = cv2.resize((.34+.86*np.clip((d@n)/dn, 0, 1)*(2.6/dn)**1.3).astype(np.float32), (w, h)); E0 = E0-(tx*(Q[:, 0]@LK)+ty*(Q[:, 1]@LK))*-.010
    fr = .040+.30*(1-cl(float(abs(V.reshape(-1, 3).mean(0)@n))))**3
    sp = _luz(E['mate'], u+ou*.5, v+ov*.5)*(fr*1.15)+_luz(E['satin'], u+ou*.55, v+ov*.55)*(fr*.95); im = TX[..., :3]*(E0*(1-me))[..., None]+(sp*(1-me))[..., None]*np.float32([1., .955, .985])
    mt = _luz(E['metal'], u+ou, v+ov)*.38+.29; im += TX[..., :3]*(mt*me)[..., None]
    A = np.float32([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]]); pq = _proy(A@Q.T+T, cx, cy, e).astype(np.float32); H, W = L.shape[:2]
    # canto: cada tramo del contorno con su propia normal
    zf = GR/2; a = np.c_[CONT[:, :2], np.full(len(CONT), zf)]; b = a*np.float32([1, 1, -1]); nl = np.c_[CONT[:, 2:], np.zeros(len(CONT))]; Pa, Pb = _proy(a@Rm.T+T, cx, cy, e), _proy(b@Rm.T+T, cx, cy, e); Nw = nl@Rm.T; Vw = np.float32([0, 0, DC])-(a@Rm.T+T); Vw /= np.linalg.norm(Vw, axis=1, keepdims=True); rf = 2*(Nw*Vw).sum(1)[:, None]*Nw-Vw
    lu = _luz(E['canto'], (np.degrees(np.arctan2(rf[:, 0], rf[:, 2]))*esp).astype(np.float32)[None], np.degrees(np.arcsin(np.clip(rf[:, 1], -1, 1))).astype(np.float32)[None])[0]; base = _lin(hexa('#c260f5')); SS = 4
    x0, y0 = np.floor(np.minimum(Pa.min(0), Pb.min(0))-3).astype(int); x1, y1 = np.ceil(np.maximum(Pa.max(0), Pb.max(0))+3).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1-x0 < 2 or y1-y0 < 2: return
    of = np.float32([x0, y0]); C = np.zeros(((y1-y0)*2, (x1-x0)*2, 4), np.float32)
    for i in range(len(CONT)):
        j = (i+1) % len(CONT); nn = Nw[i]+Nw[j]
        if nn@(Vw[i]+Vw[j]) <= 0: continue
        dif = .92+.45*max(0, float(nn@LK)/2); c = base*dif+min(.9, (lu[i]+lu[j])/2)*.34; q = np.round((np.float32([Pa[i], Pa[j], Pb[j], Pb[i]])-of)*2*16).astype(np.int32); c = tuple(float(z) for z in c)+(1.,); cv2.fillConvexPoly(C, q, c, 8, 4); cv2.polylines(C, [q], True, c, 1, 8, 4)
    C = cv2.resize(C, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), pq-of); al = al[..., None]; F = cv2.warpPerspective(np.dstack([im*al, al]).astype(np.float32), M, (x1-x0, y1-y0), flags=cv2.INTER_LINEAR); C = C*(1-F[..., 3:])+F
    Z = L[y0:y1, x0:x1]; Z[:] = Z*(1-C[..., 3:])+C
def _sombra_tarjeta(s, Rm, T, cx, cy, e):
    """sombra sobre la pared del fondo: más cerrada donde la tarjeta queda cerca de la pared"""
    q = 6; H, W = s.H//q, s.W//q; dp = .30; P = np.c_[CONT[:, :2], np.zeros(len(CONT))]@Rm.T+T; dz = P[:, 2]+dp; o = []
    for k, lx, ly in ((1., .20, .62), (1., .10, .30)):
        p = np.stack([P[:, 0]+lx*dz, P[:, 1]+ly*dz], -1); f = DC/(DC+dp); p = np.stack([cx+p[:, 0]*f*e, cy+p[:, 1]*f*e], -1)/q; m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.round(p*16).astype(np.int32)], 1., cv2.LINE_AA, 4); o.append(m)
    a, b = o; sb = e/q; suave = cv2.GaussianBlur(a, (0, 0), sb*.085); cerca = cv2.GaussianBlur(b, (0, 0), sb*.030); amb = cv2.GaussianBlur(b, (0, 0), sb*.19)
    # qué lado está cerca de la pared
    G = Rm[2, :2]; X = (np.arange(W, dtype=np.float32)*q-cx)/e; Y = (np.arange(H, dtype=np.float32)*q-cy)/e; z = X[None]*Rm[2, 0]/max(.35, Rm[0, 0])+Y[:, None]*Rm[2, 1]+float(T[2]); w = np.clip(.42-z*2.0, 0, 1)
    return cv2.resize(np.clip(.36*suave*(1-.35*w)+.26*cerca*w+.13*amb, 0, .8), (s.W, s.H), interpolation=cv2.INTER_CUBIC)
def _pose_t(g, giro):
    sg = 1 if giro >= 0 else -1; e = expo((g+1.6)/19); a = .93*e+.07*sua((g+1)/26); d = (1-math.exp(-g/46))                              # llega y se asienta; la deriva se va frenando sin llegar a parar
    ya = -200*sg*(1-a)+(giro-sg*19)*a+sg*30*d; pi = 15-15*d*.62+15*(1-a); ro = sg*(-9+8.5*d-20*(1-a)); return rot(ya, pi, ro), np.float32([0, .008*math.sin(g*.085)+.10*(1-a), -1.9*(1-a)])
def tarjeta(s, q, g, n):
    """esc: ancho relativo a s.U (escv en vertical) · y/yv: centro · x · giro: grados del reposo (signo = de qué lado llega) · crece: empuje lento"""
    esc = q.get('escv', q.get('esc', .62)) if s.V else q.get('esc', .62); e = s.U*esc*(1+q.get('crece', .07)*(1-math.exp(-g/40))); cx, cy = s.W*q.get('x', .5), s.H*(q.get('yv', q.get('y', .47)) if s.V else q.get('y', .47)); giro = q.get('giro', 26); sg = 1 if giro >= 0 else -1
    f = s.fondo(q); K = 7 if g < 3 else 5 if g < 6 else 3 if g < 10 else 1; tw = int(e*(1.12 if K == 1 else .62)); L = np.zeros((s.H, s.W, 4), np.float32)
    for k in range(K):
        t = g+(k/K-.5*(K-1)/K)*.62 if K > 1 else g; Rm, T = _pose_t(t, giro)
        if K == 1: _dib_tarjeta(s, L, Rm, T, cx, cy, e, tw, sg)
        else: l = np.zeros_like(L); _dib_tarjeta(s, l, Rm, T, cx, cy, e, tw, sg); L += l/K
    Rm, T = _pose_t(g, giro); m = np.abs(CONT[:, :2]).max()*e; so = _sombra_tarjeta(s, Rm, T, cx, cy, e)
    y0, y1, x0, x1 = max(0, int(cy-e*.62)), min(s.H, int(cy+e*.62)), max(0, int(cx-e*.72)), min(s.W, int(cx+e*.72)); Z = L[y0:y1, x0:x1]
    # profundidad de campo: enfocado cerca del chip; el lado lejano y el que viene hacia cámara se ablandan
    X = (np.arange(x0, x1, dtype=np.float32)-cx)/e; Y = (np.arange(y0, y1, dtype=np.float32)-cy)/e; z = X[None]*Rm[2, 0]/max(.35, abs(Rm[0, 0]))+Y[:, None]*Rm[2, 1]; w = np.clip((np.abs(z-.04*1)-.055)*7.5, 0, 1)[..., None]; bl = cv2.GaussianBlur(Z, (0, 0), max(.6, e*.0042)); Z = Z*(1-w)+bl*w
    ll = 1-expo((g+1)/11)
    if ll > .02: Z = cv2.GaussianBlur(Z, (0, 0), .4+e*.016*ll)                       # entra fuera de foco, como el cuaderno de la referencia
    f = f.astype(np.float32); so = so[..., None]; f *= 1-so*np.float32([.84, 1., .93]); a = Z[..., 3:]; c = _srgb(Z[..., :3]/np.maximum(a, 1e-3)); f[y0:y1, x0:x1] = f[y0:y1, x0:x1]*(1-a)+c*a
    return np.clip(f, 0, 255).astype(np.uint8)
# ───────────────────────── turno de papel ─────────────────────────
PL = 1.64; PK = 16                                                                    # largo (el ancho es 1 = 62 mm) y puntos térmicos por centésima
def _tf(n, px):
    """letra de impresora térmica (solo para el objeto impreso; todo lo demás es Montserrat)"""
    if n == 'mono': return ImageFont.truetype(B+'/escenas/img/DejaVuSansMono-Bold.ttf', px)
    f = ImageFont.truetype(B+'/escenas/img/Roboto-var.ttf', px); f.set_variation_by_axes([800, 75]); return f
def _tex_turno(numero, W=1860):
    """frente impreso (tinta térmica a 8 puntos por mm), papel, alfa con orillas arrancadas y ranuras. Devuelve frente y reverso en luz + alfa"""
    H = int(W*PL); rng = np.random.default_rng(11); w, h = 496, int(496*PL); I = Image.new('L', (w, h), 0); d = ImageDraw.Draw(I)
    def c(txt, f, y, x=None): d.text((w/2 if x is None else x, y), txt, font=f, fill=255, anchor='mm')
    c('SU TURNO', _tf('cond', 66), 92); d.line((40, 140, w-40, 140), fill=255, width=3); dg = ''.join(z for z in numero if z.isdigit()); antes = str(max(0, int(dg or 1)-1))
    px = 236; f = _tf('cond', px)
    while f.getlength(numero) > w-100: px -= 4; f = _tf('cond', px)
    c(numero, f, 268); d.line((40, 392, w-40, 392), fill=255, width=3); m = _tf('mono', 25)
    c('PERSONAS ANTES DE USTED', m, 428); c(antes, _tf('cond', 78), 488); c('ESPERE A SER LLAMADO', m, 552)
    yp = 640; m2 = _tf('mono', 22); d.text((40, yp+44), 'TALÓN', font=m2, fill=255); d.text((40, yp+72), numero, font=_tf('cond', 60), fill=255); x = 250                 # talón con barras de adorno
    while x < w-46: b = int(rng.integers(2, 7)); d.rectangle((x, yp+44, x+b-1, yp+128), fill=255); x += b+int(rng.integers(3, 8))
    i = np.array(I); i = (i > 118).astype(np.float32); i *= (rng.random((h, w)) > .012); den = .86+.14*np.clip(1+cv2.resize(rng.normal(0, .5, (h//10, 3)).astype(np.float32), (w, h)), 0, 1.2); i *= den*(1-.10*(rng.random((h, 1)) > .93)); i[:, [87, 88, 331]] *= .55                       # puntos muertos del cabezal
    i = cv2.GaussianBlur(cv2.resize(i.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST), (0, 0), W/496*.42)
    fib = sum(cv2.resize(rng.normal(0, a, (H//k, W//k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) for k, a in ((2, .010), (5, .008), (60, .006)))
    o = []
    al = np.ones((H, W), np.float32); X = np.arange(W, dtype=np.float32); K = W/62.                                         # px por mm
    per = 1.9*K; di = lambda s0: (.55*K*np.abs(((X+s0)/per % 1)*2-1)+.16*K*np.interp(X, np.linspace(0, W, 90), np.random.default_rng(int(s0)+3).normal(0, 1, 90)))
    Y = np.arange(H, dtype=np.float32)[:, None]; al *= np.clip(Y-(.5*K+di(0))[None], 0, 1)*np.clip((H-.5*K-di(9))[None]-Y, 0, 1); al[:, :2] = 0; al[:, -2:] = 0
    yh = yp/h*H; ra = np.clip((.27*K-np.abs(Y-yh))/2+.5, 0, 1)*np.clip((.62*K-np.abs(((X/(2.1*K)) % 1)*2.1*K-1.05*K))/2+.5, 0, 1)[None]; al *= 1-ra
    bor = cv2.GaussianBlur(ra, (0, 0), .35*K); marca = np.clip(1-np.abs(Y-yh-.5*K)/(.5*K), 0, 1)*.05
    pap = np.float32([.795, .807, .813])
    frente = (pap*(1+fib-marca-.10*bor)[..., None])*(1-i[..., None]*np.float32([.83, .86, .87])); rev = pap*(1+fib*1.25-.10*bor[:, ::-1])[..., None]*(1-.022*cv2.GaussianBlur(i, (0, 0), 5)[:, ::-1, None])
    for c_, a_ in ((frente, al), (rev, al[:, ::-1])): o.append(np.dstack([c_, a_]).astype(np.float32))
    return o
def _malla(rz, cur, N=56):
    """perfil del papel: rizo a lo largo. Devuelve por renglón y(local), z(local) y ángulo"""
    v = np.linspace(0, 1, N+1); ab = np.clip((v-.60)/.40, 0, 1); ar = np.clip((.24-v)/.24, 0, 1)
    k = rz*(1.55*ab**1.2+.55*ar)+cur*np.sin(v*math.pi)                                                # curvatura
    th = np.cumsum(k)/N*PL; th -= np.interp(.42, v, th); y = np.cumsum(np.cos(th))/N*PL; z = np.cumsum(np.sin(th))/N*PL; y -= np.interp(.5, v, y); return y.astype(np.float32), (z-z.min()).astype(np.float32), th.astype(np.float32)
def _papel(s, TX, prof, Rm, T, cx, cy, e, D, ga=1.):
    """proyecta el papel curvo por tiras; devuelve color en luz premultiplicado (H×W×4) y el recorte (x0,y0,x1,y1)"""
    H, W = s.H, s.W; y, z, th = prof; N = len(y)-1; f = e*D; pr = lambda P: np.stack([cx+P[..., 0]*f/np.maximum(.12, D-P[..., 2]), cy+P[..., 1]*f/np.maximum(.12, D-P[..., 2])], -1).astype(np.float32)
    izq = np.stack([y*0-.5, y, z], -1)@Rm.T+T; der = np.stack([y*0+.5, y, z], -1)@Rm.T+T; nl = np.stack([y*0, -np.sin(th), np.cos(th)], -1)@Rm.T; vi = np.float32([0, 0, D])-(izq+der)/2; at = (nl*vi).sum(1) < 0
    a, b = pr(izq), pr(der); to = np.vstack([a, b]); x0, y0 = np.maximum(0, np.floor(to.min(0))-2).astype(int); x1, y1 = min(W, int(np.ceil(to[:, 0].max()))+2), min(H, int(np.ceil(to[:, 1].max()))+2)
    if x1-x0 < 4 or y1-y0 < 4: return None
    h, w = y1-y0, x1-x0; tw, tl = TX[0].shape[1], TX[0].shape[0]; mx = np.full((h, w), -50, np.float32); my = mx.copy(); sh = np.zeros((h, w), np.float32); cara = np.zeros((h, w), np.uint8); of = np.float32([x0, y0])
    LK = np.float32([-.46, -.55, .70]); luz = np.where(at, -1, 1)[:, None]*nl@LK; tr = .50+.56*np.clip(luz, 0, 1)+.10*np.clip(-luz, 0, 1); tr = tr*np.clip(1+.10*(izq[:, 2]+der[:, 2])/2, .8, 1.15)
    for i in np.argsort((izq[:-1, 2]+der[:-1, 2])):
        q = np.float32([a[i], b[i], b[i+1], a[i+1]])-of; ar = abs(cv2.contourArea(q))
        if ar < 1: continue
        ex = 6/max(8., float(np.linalg.norm(q[1]-q[0]))); q2 = np.float32([q[0]-(q[1]-q[0])*ex, q[1]+(q[1]-q[0])*ex, q[2]+(q[2]-q[3])*ex, q[3]-(q[2]-q[3])*ex])
        if i == 0: q2[0] -= (q[3]-q[0])*.25; q2[1] -= (q[2]-q[1])*.25
        if i == N-1: q2[3] += (q[3]-q[0])*.25; q2[2] += (q[2]-q[1])*.25
        X0, Y0 = np.maximum(0, np.floor(q2.min(0))-1).astype(int); X1, Y1 = min(w, int(np.ceil(q2[:, 0].max()))+2), min(h, int(np.ceil(q2[:, 1].max()))+2)
        if X1 <= X0 or Y1 <= Y0: continue
        M = cv2.getPerspectiveTransform(q-np.float32([X0, Y0]), np.float32([[0, i], [1, i], [1, i+1], [0, i+1]])); m = np.zeros((Y1-Y0, X1-X0), np.uint8); cv2.fillPoly(m, [np.round((q2-np.float32([X0, Y0]))*16).astype(np.int32)], 1, 8, 4); yy, xx = np.nonzero(m)
        if not len(yy): continue
        den = M[2, 0]*xx+M[2, 1]*yy+M[2, 2]; u = (M[0, 0]*xx+M[0, 1]*yy+M[0, 2])/den; v = (M[1, 0]*xx+M[1, 1]*yy+M[1, 2])/den; yy, xx = yy+Y0, xx+X0
        mx[yy, xx] = u*tw-.5; my[yy, xx] = v/N*tl-.5; t = np.clip(v-i, 0, 1); sh[yy, xx] = tr[i]*(1-t)+tr[i+1]*t; cara[yy, xx] = 1+int(at[i])
    es = tw/max(1., float(np.linalg.norm(b[N//2]-a[N//2]))); o = np.zeros((h, w, 4), np.float32)
    for k in (0, 1):
        if not (cara == k+1).any(): continue
        T_ = TX[k]
        if es > 1.25: n = s.memo(('obj_niv', id(T_), round(math.log2(es)*2)), lambda: cv2.resize(T_, None, fx=1.05/2**(round(math.log2(es)*2)/2), fy=1.05/2**(round(math.log2(es)*2)/2), interpolation=cv2.INTER_AREA))
        else: n = T_
        r = n.shape[1]/tw; c = cv2.remap(n, (mx+.5)*r-.5, (my+.5)*r-.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); c[..., 3] *= cara == k+1; o += c*np.dstack([c[..., 3]]*3+[np.ones((h, w), np.float32)])
    r2 = ((np.arange(x0, x1, dtype=np.float32)-W*.46)/max(W, H)*1.6)[None]**2+((np.arange(y0, y1, dtype=np.float32)-H*.42)/max(W, H)*1.6)[:, None]**2
    o[..., :3] *= (sh*(ga*(1-.34*np.clip(r2, 0, 1.6)**.8)))[..., None]; return o, (x0, y0, x1, y1), (a, b)
def _sombra_papel(s, prof, Rl, T, Rw, cx, cy, e, D):
    """sombra sobre la mesa: contacto cerrado donde toca, ancha y suelta donde el papel se levanta"""
    q = 4; H, W = s.H//q, s.W//q; y, z, th = prof; N = len(y)-1; f = e*D
    pi_, pd = (np.stack([y*0+sx, y, z], -1)@Rl.T+T for sx in (-.5, .5)); to = np.ones((H, W), np.float32); alt = np.clip((pi_[:, 2]+pd[:, 2])/2, 0, None); cor = [0, .03, .07, .13, .22, .36, .6, 1.1, 9]
    for j in range(len(cor)-1):
        idx = [i for i in range(N) if cor[j] <= (alt[i]+alt[i+1])/2 < cor[j+1]]
        if not idx: continue
        hm = float(np.mean(alt[idx])); m = np.zeros((H, W), np.float32)
        for i in idx:
            P = np.float32([pi_[i], pd[i], pd[i+1], pi_[i+1]]); P = np.c_[P[:, 0]+.42*P[:, 2]+.006, P[:, 1]+.62*P[:, 2]+.010, P[:, 2]*0]@Rw.T; k = f/(D-P[:, 2]); cv2.fillPoly(m, [np.round(np.stack([cx+P[:, 0]*k, cy+P[:, 1]*k], -1)/q*16).astype(np.int32)], 1., 8, 4)
        sg = max(.7, e/q*(.011+.30*hm)); m = cv2.GaussianBlur(m, (0, 0), min(sg, e/q*.30)); am = cv2.GaussianBlur(m, (0, 0), e/q*.07); to *= 1-np.clip(m*(.46/(1+3.2*hm))+am*.10/(1+hm*2), 0, .8)
    return cv2.resize(1-to, (s.W, s.H), interpolation=cv2.INTER_LINEAR)
def _bloque(s, q):
    """partes de la invitación en coordenadas del cuadro final: (alfa, color, x, y, cuadro de entrada contado desde `entra`)"""
    V, U, W, H = s.V, s.U, s.W, s.H; osc, nar = np.float32([31, 28, 29]), np.float32([0, 138, 255]); P = []; tx = q.get('pregunta', '¿Qué *fila* te tiene harto?'); cta = q.get('cta', 'Coméntala y síguenos.')
    a, b, c = (tx.split('*')+['', ''])[:3] if tx.count('*') >= 2 else (tx, '', ''); a, b, c = a.strip(), b.strip(), c.strip(); an = W*(.72 if V else .62)
    def lin(txt, px, peso, col, tr=-.045, tope=an):
        l = letra(txt, int(px), peso, (255, 255, 255), tr)
        if l[2] > tope: l = letra(txt, int(px*tope/l[2]), peso, (255, 255, 255), tr); px = px*tope/l[2] if l[2] > tope else px
        return l[0], col, l[2]
    pq, pg = U*(.112 if V else .088), U*(.41 if V else .29); R = []
    kf = q.get('filas', (2, 5, 9))
    if b: R = [(lin(a, pq, 'Bold', osc), kf[0], pq), (lin(b, pg, 'ExtraBold', nar, -.022), kf[1], pg), (lin(c, pq, 'Bold', osc), kf[2], pq)]
    else:                                                                                              # sin palabra marcada: dos renglones parejos
        w = a.split(); m = (len(w)+1)//2; pg = U*(.12 if V else .115); R = [(lin(' '.join(w[:m]), pg, 'ExtraBold', osc), 2, pg), (lin(' '.join(w[m:]), pg, 'ExtraBold', osc), 6, pg)]
    R = [r for r in R if r[0][2] > 1]; y0 = H*(.365 if V else .385); al = [r[2]*(.80 if b else 1.0) for r in R]; tot = sum(al); y = y0-tot/2
    for i, ((im, col, w), k, px) in enumerate(R): y_ = y+px*(.80 if b else 1.)/2+(px*.10 if b and i == 2 else -px*.30 if b and i == 0 else 0); P.append((im, col, W/2, y_, k)); y += px*(.80 if b else 1.)
    px = U*(.062 if V else .047)
    while 1:
        L = [letra(z, int(px), 'SemiBold', (255, 255, 255), -.03) for z in cta.split()]; esp = px*.25
        if sum(l[2] for l in L)+esp*(len(L)-1) <= (.70 if V else .80)*W or px < 20: break
        px *= .96
    x = W/2-(sum(l[2] for l in L)+esp*(len(L)-1))/2; yc = H*(.592 if V else .700)
    for i, l in enumerate(L): P.append((l[0], osc, x+l[2]/2, yc, q.get('cta_en', 18)+q.get('cta_paso', 3)*i)); x += l[2]+esp
    lo = cv2.imread(B+'/escenas/img/logo-color.png', -1); lw = int(U*(.40 if V else .285)); lo = cv2.resize(lo, (lw, int(lw*lo.shape[0]/lo.shape[1])), interpolation=cv2.INTER_AREA); P.append((lo[..., 3], lo[..., :3].astype(np.float32), W/2, H*(.697 if V else .855), q.get('logo', 36))); return P
def _letrero(s, q, k):
    """capa de la invitación en el cuadro k: color y alfa (uint8)"""
    P = s.memo(('obj_blq', q.get('pregunta'), q.get('cta'), q.get('logo'), q.get('filas'), q.get('cta_en'), q.get('cta_paso')), lambda: _bloque(s, q)); fin = max(p[4] for p in P)+7; kk = min(k, fin); cl_ = ('obj_let', id(q)); g0 = s.cache.get(cl_)
    if g0 and g0[0] == kk: return g0[1]
    C = np.zeros((s.H, s.W, 3), np.uint8); A = np.zeros((s.H, s.W), np.uint8)
    for im, col, x, y, ki in P:
        u = (kk-ki+1)/5
        if u <= 0: continue
        e = expo(u) if u < 1 else 1.; m = 24 if e < 1 else 0; im_ = cv2.copyMakeBorder(im, m, m, m, m, cv2.BORDER_CONSTANT) if m else im
        if e < 1: im_ = cv2.GaussianBlur(im_, (0, 0), .3+im.shape[0]*.07*(1-e))
        h, w = im_.shape; X, Y = int(round(x-w/2)), int(round(y-h/2+s.U*.012*(1-e))); x0, y0, x1, y1 = max(0, X), max(0, Y), min(s.W, X+w), min(s.H, Y+h); a = im_[y0-Y:y1-Y, x0-X:x1-X].astype(np.float32)*min(1., e*1.02)
        c = np.broadcast_to(col, (h, w, 3)) if col.ndim == 1 else cv2.copyMakeBorder(col, m, m, m, m, cv2.BORDER_REPLICATE); u_ = np.clip(a, 0, 255)[..., None]/255; C[y0:y1, x0:x1] = C[y0:y1, x0:x1]*(1-u_)+c[y0-Y:y1-Y, x0-X:x1-X]*u_; A[y0:y1, x0:x1] = A[y0:y1, x0:x1]*(1-u_[..., 0])+255*u_[..., 0]
    s.cache[cl_] = (kk, (C, A)); return C, A
def _pose_p(s, g, en, q):
    V = s.V; a = expo((g+1.4)/20)*.95+.05*sua(g/24); k = g-en; c = 0.
    if k > -1: t = cl((k+1)/17); t = t**1.25; c = 1-(1-t)**3
    e0 = s.U*q.get('esc', .53 if V else .385)*(1+.05*g/36); e1 = max(s.W*1.13, s.H*1.10/PL)*(1+.030*(1-math.exp(-max(0, k-8)/50))); e = e0*(e1/e0)**c; D = 3.3*(2.1/3.3)**c
    psi = 180*sua((k+1.5)/9.5) if k > -1.5 else 0.; b = 1-a; Rw = rot(0, 25*(1-c)-2.5*math.sin(min(g, en)/40), 0)@rot(0, 0, -8*(1-c)+.05*min(g, en)*(1-c))
    Rp = rot(24*b+psi, -34*b-7*math.sin(R_(psi)), -26*b-5*math.sin(R_(psi))); Tp = np.float32([-.26*b, -.62*b, 1.35*b+.62*math.sin(R_(psi))]); cx, cy = s.W/2, s.H*(.495 if V else .5)*(1-c)+s.H*.5*c
    return Rw, Rp, Tp, _malla((.98+.75*b)*(1-c)**1.5, .55*b), cx, cy, e, D, psi, c
def _papel_borde(s, P):
    Rw, Rp, Tp, (y, z, th), cx, cy, e, D, psi, c = P; Rm, T = Rw@Rp, Rw@Tp; pr = lambda P: np.stack([cx+P[..., 0]*e*D/np.maximum(.12, D-P[..., 2]), cy+P[..., 1]*e*D/np.maximum(.12, D-P[..., 2])], -1).astype(np.float32)
    return 0, 0, (pr(np.stack([y*0-.5, y, z], -1)@Rm.T+T), pr(np.stack([y*0+.5, y, z], -1)@Rm.T+T))
# ───────────────────────── v4: el turno en la mano (foto) y entrada al papel ─────────────────────────
def _imp_turno(numero, asp, libre, W=1500):
    """lo que imprime la térmica, a la proporción del papelito de la foto. libre(u0,v0,u1,v1) → fracción visible (el dedo tapa una esquina). Devuelve densidad 0..1"""
    w = 520; h = int(round(w/asp)); I = Image.new('L', (w, h), 0); d = ImageDraw.Draw(I); rng = np.random.default_rng(11); antes = str(max(0, int(''.join(z for z in numero if z.isdigit()) or 1)-1)); ap = asp > 1.15
    def cabe(tx, n, px, an):
        f = _tf(n, px)
        while f.getlength(tx) > an and px > 10: px -= 1; f = _tf(n, px)
        return f, px
    m = int(w*.075); y = .115*h
    f, _ = cabe('SU TURNO', 'cond', int(h*(.125 if ap else .075)), w*.5); d.text((m, y), 'SU TURNO', font=f, fill=255, anchor='lm'); f2, _ = cabe('BANCO EXEMPLO S.A.', 'mono', int(h*(.058 if ap else .034)), w*.40); d.text((w-m, y), 'BANCO EXEMPLO S.A.', font=f2, fill=255, anchor='rm'); y1 = (.205 if ap else .17)*h; d.line((m, y1, w-m, y1), fill=255, width=2)
    al = .50 if ap else .36; f, px = cabe(numero, 'cond', int(h*al*1.28), w-2*m-8); d.text((w/2, y1+h*al*.52), numero, font=f, fill=255, anchor='mm'); y2 = y1+h*al*1.03
    iz = libre(.05, y2/h, .70, .97) >= libre(.30, y2/h, .95, .97)-.02; d.line((m, y2, w*.66, y2) if iz else (w*.34, y2, w-m, y2), fill=255, width=2)        # el renglón chico va del lado que no tapa el pulgar
    f, p = cabe('personas antes de usted:', 'mono', int(h*(.066 if ap else .04)), w*.52); f3, _ = cabe(antes, 'cond', int(h*(.17 if ap else .11)), w*.3); xa = m if iz else w-m; an = 'l' if iz else 'r'; d.text((xa, y2+h*.075), 'personas antes de usted:', font=f, fill=255, anchor=an+'m'); d.text((xa, y2+h*.19), antes, font=f3, fill=255, anchor=an+'m')
    i = (np.array(I) > 118).astype(np.float32); i *= rng.random((h, w)) > .012; i *= (.88+.12*np.clip(1+cv2.resize(rng.normal(0, .6, (h//10+1, 3)).astype(np.float32), (w, h)), 0, 1.2)); i[:, [87, 88, 331]] *= .6
    H = int(W/asp); i = cv2.GaussianBlur(cv2.resize(i.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST), (0, 0), W/w*.45); x = np.arange(W, dtype=np.float32)[None]; yy = np.arange(H, dtype=np.float32)[:, None]; r = W*.0032; pa = W*.0165; ho = np.hypot((yy % pa)-pa/2, x-W*.041); return np.maximum(i, np.clip((r-ho)/2+.5, 0, 1)*.9)          # troquel: puntitos perforados junto al talón
class _Mano:
    """foto de la mano con el turno ya impreso; pinta(z, ...) la entrega con paralaje entre mano y fondo"""
    def __init__(o, s, q):
        pid = q['mano']; im = evid.placa(pid); P = o.P = im.shape[0]; o.W, o.H = s.W, s.H; E, mk = evid.papelito(im)
        if q.get('esquinas') is not None: E = np.float32(q['esquinas'])*P
        o.E = E; la, lb = (np.linalg.norm(E[1]-E[0])+np.linalg.norm(E[2]-E[3]))/2, (np.linalg.norm(E[3]-E[0])+np.linalg.norm(E[2]-E[1]))/2; asp = float(la/lb); o.ang = math.degrees(math.atan2(*(E[1]-E[0])[::-1])); o.la = float(la); o.lb = float(lb)
        g = q.get('exp', 1.42); x_ = np.arange(256)/255.; y_ = x_*g; y_ = np.where(y_ > .6, .6+.4*(1-np.exp(-(y_-.6)/.4)), y_); y_ = y_*(x_/(x_+.018)); im = cv2.LUT(im, np.clip(y_*255, 0, 255).astype(np.uint8)) if g != 1 else im            # abre un poco la toma: el papel tiene que leerse
        cp = evid.capas(pid, im, corte=q.get('corte')); al, fo = cp if cp else (np.ones((P, P), np.float32), im)
        # lienzo fino alrededor del papel: la foto ampliada + la impresión nueva
        w0 = o.w0 = max(la/P/(q.get('papelv', .64) if s.V else q.get('papel', .33)), .12); w0 = o.w0 = min(w0, .97, .97*s.W/s.H if s.V else .97); c = o.c = E.mean(0)/P; h0 = w0*s.H/s.W; o.h0 = h0; sy = q.get('altov', .40) if s.V else q.get('alto', .47); o.v0 = (float(np.clip(c[0], w0/2, 1-w0/2)), float(np.clip(c[1]+(.5-sy)*h0, h0/2, 1-h0/2)))
        K = o.K = max(1., min(3., s.W/w0/P*1.35)); m = .06; x0, y0 = max(0, o.v0[0]-w0*(.5+m)), max(0, o.v0[1]-h0*(.5+m)); x1, y1 = min(1, o.v0[0]+w0*(.5+m)), min(1, o.v0[1]+h0*(.5+m)); a, b, c_, d = [int(v*P) for v in (x0, y0, x1, y1)]; o.o = (a, b); t = lambda z, f=cv2.INTER_CUBIC: cv2.resize(z[b:d, a:c_], None, fx=K, fy=K, interpolation=f)
        C = cv2.GaussianBlur(t(im), (0, 0), .45*K).astype(np.float32); M = np.clip(t(mk, 1), 0, 1); hh, ww = M.shape; Ek = (E-np.float32([a, b]))*K
        lib = cv2.warpPerspective(mk, cv2.getPerspectiveTransform(E, np.float32([[0, 0], [300, 0], [300, 200], [0, 200]])), (300, 200)); ver = lambda u0, v0, u1, v1: float(lib[int(v0*200):max(int(v0*200)+1, int(v1*200)), int(u0*300):int(u1*300)].mean())
        T = _imp_turno(q.get('numero', 'A 144'), asp, ver); th, tw = T.shape; Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), np.float32(Ek)); es = tw/(la*K); I = cv2.warpPerspective(cv2.GaussianBlur(T, (0, 0), max(.3, .42*es)), Mp, (ww, hh), flags=cv2.INTER_LINEAR); I = cv2.GaussianBlur(I, (0, 0), q.get('foco', .62)*K)         # misma suavidad que la orilla del papel en la foto
        rg = np.random.default_rng(5); fib = cv2.GaussianBlur(rg.normal(0, 1, (hh, ww)).astype(np.float32), (0, 0), 1.3); fib = fib/fib.std()*.013+evid.ruido(hh, ww, 9, 6)*.012+evid.ruido(hh, ww, 60, 7)*.012
        sv = cv2.GaussianBlur(cv2.warpPerspective(np.ones((th, tw), np.float32), Mp, (ww, hh)), (0, 0), 1.2*K); a_ = I*M*np.clip(sv*1.0, 0, 1); C = C*(1+(fib*M)[..., None])*(1-a_[..., None]*np.float32([.78, .82, .84])*q.get('tinta', 1.)); o.F = np.clip(C, 0, 255).astype(np.uint8); o.A = np.clip(t(al, 1)*255, 0, 255).astype(np.uint8); o.B = fo; o.par = cp is not None; o.F2 = cv2.resize(o.F, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        # punto al que entra la cámara: papel libre de dedo, y cuánto hay que acercarse para que llene el cuadro
        uv = q.get('entra_en', (.43, .44)); H_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), np.float32(E)); p = H_@np.float64([uv[0], uv[1], 1]); o.t = (float(p[0]/p[2]/P), float(p[1]/p[2]/P)); o.zf = 1.12*max(w0*P/(la*.66), h0*P/(lb*.62))
    def mat(o, z, cx, cy, rot, sx=.5, sy=.5):
        """de la placa (0..1) al cuadro"""
        f = o.W/o.w0*z; c, s_ = math.cos(R_(rot))*f, math.sin(R_(rot))*f; return np.float64([[c, -s_, o.W*sx-c*cx+s_*cy], [s_, c, o.H*sy-s_*cx-c*cy], [0, 0, 1]])
    def pinta(o, M, Mb):
        P, K = o.P, o.K; W, H = o.W, o.H; Mf = M@np.float64([[1/(P*K), 0, o.o[0]/P], [0, 1/(P*K), o.o[1]/P], [0, 0, 1]]); N = Mb@np.diag([1/P, 1/P, 1.])
        f = cv2.warpPerspective(o.F, Mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if not o.par: return f
        b = cv2.warpPerspective(o.B, N, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); a = cv2.warpPerspective(o.A, Mf, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        a = a.astype(np.float32)/255; return cv2.blendLinear(f, b, a, 1-a)
def _tarjeta_cierre(s, q):
    """el dorso blanco donde vive la pregunta (el mismo papel del cierre de siempre), ya de frente y sin letras"""
    TX = s.memo(('obj_turno', q.get('numero', 'A 144')), lambda: _tex_turno(q.get('numero', 'A 144'))); en = 0; Rw, Rp, Tp, pf, cx, cy, e, D, psi, c = _pose_p(s, 60, en, {}); f = s.fondo({}).astype(np.float32); r = _papel(s, TX, pf, Rw@Rp, Rw@Tp, cx, cy, e, D, 1.10); o, (x0, y0, x1, y1), _ = r; al = o[..., 3:]; f[y0:y1, x0:x1] = f[y0:y1, x0:x1]*(1-al)+_srgb(o[..., :3]/np.maximum(al, 1e-3))*al; return np.clip(f, 0, 255).astype(np.uint8)
def _turno_mano(s, q, g, n):
    """primero la foto; en `entra` la cámara se mete al papel y ese blanco se vuelve la tarjeta de cierre"""
    en = q.get('entra', 36); dur = q.get('dura_entra', 16); o = s.memo(('evid_mano', q['mano'], s.W, s.H, str([q.get(k) for k in ('numero', 'esquinas', 'exp', 'papel', 'papelv', 'alto', 'altov', 'foco', 'tinta', 'corte', 'entra_en')])), lambda: _Mano(s, q)); U = s.U
    def pose(t):
        e = 1-math.exp(-(t+1)/22); z = 1+.055*e; bx, by = evid.pulso(t, .0030*o.w0); k = cl((t-en+1)/dur); w = k**1.75*(1-.16*k)/.84; lz = w*math.log(o.zf); zt = z*math.exp(lz); q_ = (1-1/math.exp(lz))/(1-1/o.zf); cx = o.v0[0]+(o.t[0]-o.v0[0])*q_; cy = o.v0[1]+(o.t[1]-o.v0[1])*q_; r = .35*evid.pulso(t+50)[0]*(1-k)-o.ang*q.get('endereza', .8)*sua(k)
        mx, my = evid.pulso(t+17, .0016*o.w0); M = o.mat(zt, cx+(bx+mx)*(1-k), cy+(by+my)*(1-k), r); zb = z**.45*math.exp(lz*.42); Mb = o.mat(max(1.0, zb), o.v0[0]+(cx-o.v0[0])*.35+bx*.45, o.v0[1]+(cy-o.v0[1])*.35+by*.45, r*.5); return M, Mb, k
    k0 = g-en; m = sua((k0+1-dur*.58)/(dur*.50)) if k0 >= 0 else 0.; q['optica'] = max(0., 1-m) if m < .98 else False; q['luz_papel'] = m
    if m < 1:
        M, Mb, k = pose(g); f = o.pinta(M, Mb); M1 = pose(g+1)[0] if k < 1 else M; T = np.diag([1., 1., 1.]); f = evid.barrido(f, M@T, M1@T, U)
        if k > 0: f = cv2.convertScaleAbs(f, alpha=1+1.15*k**2.2, beta=14*k**3)                          # la exposición se abre conforme el papel llena el cuadro
        if k == 0: f = cv2.multiply(f, s.vi3, scale=1/255)
        if m <= 0: return f
    c = s.memo(('evid_cierre', q.get('numero')), lambda: _tarjeta_cierre(s, q)); kk = k0-q.get('letras', 13); d = 1-.055*(1-expo((kk+2)/16))+q.get('crece', .022)*(1-math.exp(-max(0, kk-8)/q.get('crece_t', 50))); c = c.copy()
    if kk >= 1:
        C, A = _letrero(s, q, kk); Mx = np.float32([[d, 0, s.W/2*(1-d)], [0, d, s.H/2*(1-d)]]); C, A = cv2.warpAffine(C, Mx, (s.W, s.H)), cv2.warpAffine(A, Mx, (s.W, s.H)); a = A.astype(np.float32)/255*.96; ys, xs = np.nonzero(A.max(1))[0], np.nonzero(A.max(0))[0]
        if len(ys): Y0, Y1, X0, X1 = ys[0], ys[-1]+1, xs[0], xs[-1]+1; c[Y0:Y1, X0:X1] = cv2.blendLinear(np.ascontiguousarray(C[Y0:Y1, X0:X1]), np.ascontiguousarray(c[Y0:Y1, X0:X1]), np.ascontiguousarray(a[Y0:Y1, X0:X1]), np.ascontiguousarray(1-a[Y0:Y1, X0:X1]))
    return c if m >= 1 else cv2.addWeighted(f, 1-m, c, m, 0)
def turno(s, q, g, n):
    """numero · pregunta (la palabra entre *asteriscos* va grande y naranja) · cta · entra (cuadro en que la cámara entra) · logo (cuadros después de `entra`) · mano: id de la foto (arranca en la mano y entra al papel)"""
    if q.get('mano'): return _turno_mano(s, q, g, n)
    en = q.get('entra', 36); num = q.get('numero', 'A 144'); TX = s.memo(('obj_turno', num), lambda: _tex_turno(num)); k = g-en; f0 = s.fondo(q).astype(np.float32); K = 7 if g < 4 else 4 if g < 9 else 7 if 0 <= k < 7 else 6 if 7 <= k < 10 else 4 if 10 <= k < 14 else 1; ac = None; pa = None
    for j in range(K):
        t = g+(j/K-.5*(K-1)/K)*.6 if K > 1 else g; Rw, Rp, Tp, pf, cx, cy, e, D, psi, c = _pose_p(s, t, en, q); Rm, T = Rw@Rp, Rw@Tp; f = f0.copy() if K > 1 else f0
        if c < .8: so = _sombra_papel(s, pf, Rp, Tp, Rw, cx, cy, e, D)*(1-c); f *= 1-so[..., None]*np.float32([.94, .98, 1.])
        r = _papel(s, TX, pf, Rm, T, cx, cy, e, D, 1+.10*c)
        if r:
            o, (x0, y0, x1, y1), (a, b) = r; bl = (1-expo((g+1)/12))*.016*e; paso = 0.
            if K > 1:
                _, _, (a_, b_) = _papel_borde(s, _pose_p(s, t+.6/K, en, q)); paso = float(np.median(np.abs(np.vstack([a_-a, b_-b])).max(1)))*(.42 if k < 7 else .26)
            bl = min(max(bl, paso), s.U*.03 if g < 9 else s.U*.011)
            if bl > .6: o = cv2.GaussianBlur(o, (0, 0), bl)
            elif c < .5 and K == 1:                                                                  # el extremo lejano y el rizo, un poco fuera de foco
                w = np.clip((np.abs(np.arange(y0, y1, dtype=np.float32)-cy)/e-.42)*3.2, 0, 1)[:, None, None]; o = o*(1-w)+cv2.GaussianBlur(o, (0, 0), max(.5, e*.0042))*w
            al = o[..., 3:]; f[y0:y1, x0:x1] = f[y0:y1, x0:x1]*(1-al)+_srgb(o[..., :3]/np.maximum(al, 1e-3))*al
            if psi > 90 and k >= 1:
                C, A = _letrero(s, q, k); eF = max(s.W*1.13, s.H*1.10/PL); L = np.float32([[-.42, -.42], [.42, -.42], [.42, .42], [-.42, .42]]); P3 = np.c_[-L[:, 0], L[:, 1], np.full(4, float(np.interp(.5, np.linspace(0, 1, len(pf[1])), pf[1])))]@Rm.T+T; z = np.maximum(.12, D-P3[:, 2]); pn = np.stack([cx+P3[:, 0]*e*D/z, cy+P3[:, 1]*e*D/z], -1).astype(np.float32); M = cv2.getPerspectiveTransform(L*eF+np.float32([s.W/2, s.H/2]), pn)
                C, A = cv2.warpPerspective(C, M, (s.W, s.H)), cv2.warpPerspective(A, M, (s.W, s.H))
                if paso > .8: sb = min(paso, s.U*.008)*.8; A = cv2.GaussianBlur(A, (0, 0), sb); C = cv2.GaussianBlur(C, (0, 0), sb)
                ys, xs = np.nonzero(A.max(1))[0], np.nonzero(A.max(0))[0]
                if len(ys): Y0, Y1, X0, X1 = ys[0], ys[-1]+1, xs[0], xs[-1]+1; w = A[Y0:Y1, X0:X1, None].astype(np.float32)/255*.96; f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1]*(1-w)+C[Y0:Y1, X0:X1].astype(np.float32)*.96
        if K == 1: ac = f
        else: ac = f/K if ac is None else ac+f/K
    return np.clip(ac, 0, 255).astype(np.uint8)
ESCENAS = {'tarjeta': tarjeta, 'turno': turno}
