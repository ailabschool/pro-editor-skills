#!/usr/bin/env python3
"""Genera los objetos 3D de mmc_escenas con campos de distancia (numpy, sin archivos de terceros).
Uso: python3 kit/recursos/mm/mmc_objetos.py [nombre …]"""
import numpy as np, cv2, os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "..", "fonts")
L = lambda v: np.sqrt((v*v).sum(-1))
def caja(p, b, r=.02, c=(0, 0, 0)): q = np.abs(p-np.float32(c))-np.float32(b)+r; return L(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def cil(p, r, h, eje=1, c=(0, 0, 0), e=.015):
    p = p-np.float32(c); o = [a for a in (0, 1, 2) if a != eje]; d = np.stack([np.hypot(p[..., o[0]], p[..., o[1]])-r+e, np.abs(p[..., eje])-h+e], -1); return np.minimum(d.max(-1), 0)+L(np.maximum(d, 0))-e
def esf(p, r, c=(0, 0, 0)): return L(p-np.float32(c))-r
def toro(p, R, r, eje=1, c=(0, 0, 0)): p = p-np.float32(c); o = [a for a in (0, 1, 2) if a != eje]; return np.hypot(np.hypot(p[..., o[0]], p[..., o[1]])-R, p[..., eje])-r
def cap(p, a, b, r): a, b = np.float32(a), np.float32(b); pa, ba = p-a, b-a; h = np.clip((pa*ba).sum(-1)/(ba*ba).sum(), 0, 1); return L(pa-h[..., None]*ba)-r
def cono(p, r1, r2, h, eje=1, c=(0, 0, 0)):
    p = p-np.float32(c); o = [a for a in (0, 1, 2) if a != eje]; y = p[..., eje]; rr = np.hypot(p[..., o[0]], p[..., o[1]]); t = np.clip((y+h)/(2*h), 0, 1); return np.maximum((rr-(r1+(r2-r1)*t))*.85, np.abs(y)-h)
def su(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def extr(mask, s, h):
    """Extruye una máscara (y hacia abajo) de lado 2s y medio grosor h en z."""
    d = (cv2.distanceTransform(255-mask, cv2.DIST_L2, 5)-cv2.distanceTransform(mask, cv2.DIST_L2, 5)).astype(np.float32)*2*s/mask.shape[0]; N = mask.shape[0]
    def f(p, e=.02):
        u = np.clip((p[..., 0]/s+1)/2*N, 0, N-1.01).astype(np.float32); v = np.clip((-p[..., 1]/s+1)/2*N, 0, N-1.01).astype(np.float32); a, b = u.astype(np.int32), v.astype(np.int32); fu, fv = u-a, v-b; q = (d[b, a]*(1-fu)+d[b, a+1]*fu)*(1-fv)+(d[b+1, a]*(1-fu)+d[b+1, a+1]*fu)*fv; fuera = np.maximum(np.abs(p[..., :2])-s, 0); q = q+L(fuera); w = np.stack([q+e, np.abs(p[..., 2])-h+e], -1); return (np.minimum(w.max(-1), 0)+L(np.maximum(w, 0))-e)*.9
    return f
def poli(P, N=512): m = np.zeros((N, N), np.uint8); cv2.fillPoly(m, [(np.float32(P)*N).astype(np.int32)], 255); return m
def suave(P, n=8):
    P = np.float32(P); K = len(P); o = []
    for a in range(K):
        p0, p1, p2, p3 = P[a-1], P[a], P[(a+1) % K], P[(a+2) % K]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return np.array(o)
def glifo(t, fu, N=512): im = Image.new("L", (N, N), 0); f = ImageFont.truetype(os.path.join(FD, fu), int(N*.9)); b = f.getbbox(t); ImageDraw.Draw(im).text((N/2-(b[0]+b[2])/2, N/2-(b[1]+b[3])/2), t, font=f, fill=255); return np.array(im)
def rot(ax, ay, az=0):
    ax, ay, az = map(math.radians, (ax, ay, az)); X = np.float32([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]]); Y = np.float32([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]]); Z = np.float32([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]]); return Z@X@Y
def rinde(campo, N=520, M=None, zoom=1.15, brillo=1., amb=.32, pasos=70, SS=1.5):
    """campo(p) → (distancia, color[…,3] BGR 0–255, brillo especular 0–1). Cámara ortográfica suave con softbox arriba-izquierda y contraluz."""
    n = int(N*SS); M = np.eye(3, dtype=np.float32) if M is None else M; y, x = np.mgrid[1:-1:n*1j, -1:1:n*1j].astype(np.float32); o = np.stack([x*zoom, y*zoom, np.full_like(x, 3)], -1).reshape(-1, 3); d = np.stack([x*.10, y*.10, np.full_like(x, -1)], -1).reshape(-1, 3); d /= L(d)[:, None]; o = o-d*0
    t = np.zeros(len(o), np.float32); act = np.arange(len(o)); hit = np.zeros(len(o), bool); mn = np.full(len(o), 9., np.float32)
    for _ in range(pasos):
        p = (o[act]+d[act]*t[act][:, None])@M; q = campo(p)[0].astype(np.float32); mn[act] = np.minimum(mn[act], q); t[act] += q; h = q < .0015; hit[act[h]] = True; act = act[~h & (t[act] < 6)]
        if not len(act): break
    I = np.where(hit)[0]; P = o[I]+d[I]*t[I][:, None]; e = .003; g = np.stack([campo((P+np.float32(v)*e)@M)[0]-campo((P-np.float32(v)*e)@M)[0] for v in np.eye(3)], -1); g /= L(g)[:, None]+1e-6; _, col, esp = campo(P@M)
    ao = np.ones(len(I), np.float32)
    for a in (.04, .1, .2): ao -= np.clip(a-campo((P+g*a)@M)[0], 0, a)*(1.1/a)*.22
    l1 = np.float32([-.5, .75, .55]); l1 /= np.linalg.norm(l1); l2 = np.float32([.85, .15, -.25]); l2 /= np.linalg.norm(l2); r = d[I]-2*(d[I]*g).sum(-1)[:, None]*g; dif = np.clip((g*l1).sum(-1), 0, 1)
    sb = np.clip(1-np.abs(r[:, 0]+.55)*3.2, 0, 1)*np.clip((r[:, 1]+.25)*3, 0, 1); sb2 = np.clip(1-np.abs(r[:, 0]-.72)*5, 0, 1)*np.clip((r[:, 1]+.5)*2, 0, 1)*.7; fr = np.clip(1+(d[I]*g).sum(-1), 0, 1)**3; ri = np.clip((g*l2).sum(-1), 0, 1)**2*.5
    lum = (amb+.85*dif+ri)*np.clip(ao, .15, 1); c = col*lum[:, None]*brillo+((sb+sb2)*(.25+.75*fr+.35)*esp*210+fr*esp*70)[:, None]; im = np.zeros((n*n, 4), np.float32); im[I, :3] = np.clip(c, 0, 255); im[I, 3] = 255; im = im.reshape(n, n, 4)
    a = im[..., 3:]/255; q = cv2.resize(im[..., :3]*a, (N, N), interpolation=cv2.INTER_AREA); a = cv2.resize(a[..., 0], (N, N), interpolation=cv2.INTER_AREA)[..., None]; return np.dstack([np.clip(q/np.maximum(a, 1e-3), 0, 255), a*255]).astype(np.uint8)
def une(*c):
    """[(dist, bgr, esp), …] → el más cercano."""
    D = np.stack([a[0] for a in c], -1); k = D.argmin(-1); C = np.float32([a[1] for a in c]); E = np.float32([a[2] for a in c]); return D.min(-1), C[k], E[k]
NE, PA, ME, OR = (26, 24, 24), (205, 214, 220), (150, 152, 156), (70, 150, 200)
def libro(p):
    pag = caja(p, (.58, .80, .13), .01, (.03, 0, 0)); ta = np.minimum(np.minimum(caja(p, (.64, .86, .022), .015, (.02, 0, .155)), caja(p, (.64, .86, .022), .015, (.02, 0, -.155))), np.maximum(cil(p, .175, .86, 1, (-.60, 0, 0)), p[..., 0]+.55)); lis = np.minimum(caja(p, (.38, .012, .03), .005, (.06, .42, .162)), caja(p, (.38, .012, .03), .005, (.06, .3, .162))); return une((pag, PA, .1), (ta, NE, 1), (lis, OR, .8))
def reloj_arena(p):
    q = np.abs(p[..., 1]); s = np.stack([p[..., 0], q, p[..., 2]], -1); b = np.minimum(cil(s, .52, .05, 1, (0, .9, 0)), cil(s, .44, .035, 1, (0, .8, 0))); r = np.hypot(p[..., 0], p[..., 2]); per = .055+.36*np.clip(q/.72, 0, 1)**1.1*np.clip((.82-q)*9, 0, 1)**.35; vi = np.maximum((r-per)*.7, q-.78); co = 9.
    for a in range(4): u = math.pi/4+a*math.pi/2; co = np.minimum(co, cil(p, .035, .86, 1, (.44*math.cos(u), 0, .44*math.sin(u)))); co = np.minimum(co, esf(s, .058, (.44*math.cos(u), .3, .44*math.sin(u))))
    return une((b, NE, 1), (vi, (58, 54, 52), 1), (co, NE, 1))
def megafono(p):
    r = np.hypot(p[..., 1], p[..., 2]); x = p[..., 0]; per = .13+.42*np.clip((x+.35)/1.1, 0, 1)**1.7; cu = np.maximum(np.abs(r-per)*.7-.02, np.abs(x-.2)-.55); at = cil(p, .2, .14, 0, (-.42, 0, 0)); bo = cil(p, .15, .05, 0, (-.62, 0, 0)); ar = toro(p, .565, .03, 0, (.75, 0, 0)); m = np.minimum(cap(p, (-.32, -.2, 0), (-.42, -.66, 0), .065), cap(p, (.1, -.24, 0), (-.18, -.4, 0), .035)); return une((np.minimum(cu, at), NE, 1), (ar, ME, 1), (np.minimum(bo, m), NE, 1))
def hielo(p):
    q = p*1; on = .012*np.sin(9*p[..., 0]+2)*np.sin(8*p[..., 1])*np.sin(7*p[..., 2]+1); b = caja(q, (.5, .62, .36), .09, (0, -.12, 0))+on; as_ = np.maximum(toro(p, .24, .035, 2, (0, .62, 0)), -(p[..., 1]-.5)); ga = np.minimum(cap(p, (-.24, .62, 0), (-.56, .2, 0), .035), cap(p, (.24, .62, 0), (.56, .2, 0), .035)); return une((b, (232, 230, 228), .9), (np.minimum(as_, ga), (120, 120, 122), 1))
_R = None
def tipo(p, giro=0):
    global _R
    if _R is None: _R = extr(glifo("R", "PTSerif-Bold.ttf")[:, ::-1], .36, .07)
    cu = caja(p, (.36, .62, .36), .02, (0, -.18, 0)); mu = caja(p, (.40, .035, .05), .015, (0, -.5, .36)); s = np.stack([p[..., 0], -p[..., 2], p[..., 1]-.5], -1); return une((np.maximum(cu, -mu), ME, .9), (_R(s), (176, 178, 182), 1))
def punzon(p):
    global _R
    if _R is None: tipo(np.zeros((1, 3), np.float32))
    y = p[..., 1]; w = .26-.1*np.clip((y-.3)/.5, 0, 1); cu = np.maximum(np.maximum(np.abs(p[..., 0]), np.abs(p[..., 2]))-w, np.abs(y)-.85)*.8; s = np.stack([p[..., 0], -p[..., 2], y-.88], -1)*2.2; return une((cu, (92, 94, 98), .9), (_R(s)/2.2, (120, 122, 128), 1))
def matriz(p):
    global _R
    if _R is None: tipo(np.zeros((1, 3), np.float32))
    s = np.stack([-p[..., 0], p[..., 1]-.18, p[..., 2]-.2], -1)*1.3; return une((np.maximum(caja(p, (.36, .82, .17), .02), -_R(s)/1.3), (78, 132, 176), 1), (caja(p, (.3, .02, .19), .01, (0, -.45, 0)), (50, 90, 130), .7))
_P = {}
def _pz(n, P): _P.setdefault(n, extr(poli(suave(P)), .95, .16)); return _P[n]
AFR = [(.30, .12), (.45, .10), (.62, .15), (.72, .22), (.78, .36), (.90, .40), (.84, .50), (.74, .60), (.72, .74), (.62, .88), (.52, .92), (.46, .80), (.44, .64), (.40, .52), (.26, .50), (.14, .42), (.14, .28)]
SUR = [(.36, .08), (.50, .10), (.62, .20), (.74, .30), (.84, .38), (.80, .50), (.70, .58), (.62, .68), (.54, .78), (.48, .92), (.42, .94), (.40, .78), (.38, .60), (.26, .44), (.22, .30), (.28, .16)]
def africa(p): return une((_pz("a", AFR)(p, .05), (238, 240, 242), .5),)
def sudamerica(p): return une((_pz("s", SUR)(p, .05), (238, 240, 242), .5),)
def satelite(p):
    cu = caja(p, (.17, .2, .17), .02); pa = np.minimum(caja(p, (.32, .17, .012), .005, (.58, 0, 0)), caja(p, (.32, .17, .012), .005, (-.58, 0, 0))); br = np.minimum(cap(p, (-.9, 0, 0), (.9, 0, 0), .014), cap(p, (0, -.2, 0), (0, -.42, .1), .014)); r = np.hypot(p[..., 0], p[..., 1]+.42); pl = np.maximum(np.abs(p[..., 2]-.05-r*r*1.4)*.6-.012, r-.23); an = np.minimum(np.minimum(cil(p, .035, .1, 1, (.1, .28, 0)), cil(p, .035, .1, 1, (-.1, .28, 0))), cil(p, .06, .06, 2, (0, .05, .2))); li = 9.
    for a in range(-1, 2):
        for sg in (-1, 1): li = np.minimum(li, caja(p, (.006, .172, .018), .002, (sg*.58+a*.16, 0, 0)))
    li = np.minimum(li, np.minimum(caja(p, (.32, .006, .018), .002, (.58, 0, 0)), caja(p, (.32, .006, .018), .002, (-.58, 0, 0)))); return une((cu, (120, 150, 175), .8), (pa, (92, 54, 34), 1), (np.minimum(br, li), (170, 172, 176), 1), (pl, (205, 206, 210), .4), (an, (90, 92, 98), .9))
def maqueta(p):
    b = caja(p, (.92, .05, .42), .02, (0, -.82, 0)); ca = cil(p, .27, .2, 1, (-.55, -.56, 0)); ca = su(ca, esf(p, .26, (-.55, -.36, 0)), .04); ci = cil(p, .13, .26, 1, (-.55, .02, 0)); po = np.minimum(caja(p, (.055, .62, .1), .01, (.05, -.2, 0)), caja(p, (.12, .06, .16), .01, (.05, -.74, 0))); a = math.radians(9); q = np.stack([(p[..., 0]-.05)*math.cos(a)+(p[..., 1]-.46)*math.sin(a), -(p[..., 0]-.05)*math.sin(a)+(p[..., 1]-.46)*math.cos(a), p[..., 2]], -1); vi = caja(q, (.72, .055, .06), .015); va = np.minimum(np.minimum(cil(p, .018, .2, 1, (-.55, .3, 0)), cil(p, .018, .5, 1, (.66, .04, 0))), cil(p, .09, .12, 1, (.66, -.62, 0))); ej = cil(p, .05, .14, 2, (.05, .46, 0)); ar = np.minimum(np.maximum(toro(q, .16, .035, 2, (-.62, 0, 0)), q[..., 0]+.62), np.maximum(toro(q, .16, .035, 2, (.62, 0, 0)), .62-q[..., 0])); return une((b, (34, 40, 52), .7), (ca, (52, 92, 140), 1), (np.minimum(ci, va), (120, 124, 130), 1), (np.minimum(po, vi), (44, 58, 82), .6), (np.minimum(ej, ar), (90, 94, 100), 1))
OBJ = {"libro": (libro, rot(14, -34, 3), 1.25), "reloj_arena": (reloj_arena, rot(10, 20), 1.12), "megafono": (megafono, rot(8, -32, 8), 1.05), "tipo": (tipo, rot(32, -32), 1.05), "punzon": (punzon, rot(30, -30), 1.12), "matriz": (matriz, rot(12, -30), 1.05), "africa": (africa, rot(14, -26, 8), 1.1), "sudamerica": (sudamerica, rot(-10, 24, -8), 1.1), "satelite": (satelite, rot(24, -28, 8), .98), "maqueta": (maqueta, rot(12, -26), 1.08)}
if __name__ == "__main__":
    for n in sys.argv[1:] or [*OBJ, "hielo"]:
        if n == "hielo": im = np.hstack([rinde(hielo, 300, rot(14+10*math.sin(2*math.pi*k/20), -36+72*(.5-.5*math.cos(2*math.pi*k/20)), 9*math.sin(2*math.pi*k/20)), 1.12, 1., .4, 50, 1.25) for k in range(20)])
        else: f, M, z = OBJ[n]; im = rinde(f, 560, M, z, amb=.5 if n in ("africa", "sudamerica") else .32)
        cv2.imwrite(os.path.join(HERE, f"mmc_{n}.png"), im); print(n, im.shape)
