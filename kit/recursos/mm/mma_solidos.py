#!/usr/bin/env python3
"""Genera los objetos con volumen que usan las escenas mma (porcelana con luz difusa) por trazado de campos de distancia.
Todo está modelado aquí, sin material ajeno.  python3 kit/recursos/mm/mma_solidos.py [nombre…]"""
import numpy as np, cv2, os, sys, math
D = os.path.dirname(os.path.abspath(__file__)); N = 460
L = lambda p: np.sqrt((p*p).sum(-1))
def caja(p, c, b, r=.03): q = np.abs(p-np.float32(c))-np.float32(b)+r; return L(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
def cil(p, c, r, h, e=.02, eje=1):
    q = p-np.float32(c); o = [a for a in (0, 1, 2) if a != eje]; d = np.stack([np.sqrt(q[..., o[0]]**2+q[..., o[1]]**2)-r+e, np.abs(q[..., eje])-h+e], -1); return L(np.maximum(d, 0))+np.minimum(d.max(-1), 0)-e
def cono(p, y0, y1, r0, r1): t = np.clip((p[..., 1]-y0)/(y1-y0), 0, 1); r = r0+(r1-r0)*t**.6; return np.maximum(np.sqrt(p[..., 0]**2+p[..., 2]**2)-r, np.maximum(y0-p[..., 1], p[..., 1]-y1))*.75
def esf(p, c, r): return L(p-np.float32(c))-r
def elip(p, c, r): q = p-np.float32(c); r = np.float32(r); k = L(q/r); return (k-1)*r.min()
def toro(p, c, R, r): q = p-np.float32(c); a = np.sqrt(q[..., 0]**2+q[..., 2]**2)-R; return np.sqrt(a*a+q[..., 1]**2)-r
def caps(p, a, b, r): a, b = np.float32(a), np.float32(b); q = p-a; v = b-a; h = np.clip((q*v).sum(-1)/(v*v).sum(), 0, 1); return L(q-h[..., None]*v)-r
def u(*d):
    r = d[0]
    for x in d[1:]: r = np.minimum(r, x)
    return r
def base(p): return u(cil(p, (0, -.86, 0), .44, .09, .05), toro(p, (0, -.72, 0), .34, .06), cono(p, -.75, .25, .34, .17))
def torre(p):
    c = u(base(p), toro(p, (0, .27, 0), .2, .05), np.maximum(cil(p, (0, .5, 0), .29, .2, .03), -cil(p, (0, .66, 0), .18, .16, .01))); k = np.minimum(caja(p, (0, .66, 0), (.07, .1, .5), .01), caja(p, (0, .66, 0), (.5, .1, .07), .01)); return np.maximum(c, -k)
def rey(p): return u(base(p), toro(p, (0, .27, 0), .2, .05), toro(p, (0, .36, 0), .15, .04), elip(p, (0, .5, 0), (.21, .17, .21)), cil(p, (0, .64, 0), .18, .03, .02), esf(p, (0, .7, 0), .07), caja(p, (0, .86, 0), (.035, .13, .035), .01), caja(p, (0, .88, 0), (.1, .035, .035), .01))
def planeador(p):
    d = u(caja(p, (0, .28, 0), (1.05, .018, .3), .015), caja(p, (0, -.18, 0), (1.05, .018, .3), .015), caja(p, (0, -.02, .72), (.42, .014, .13), .01), caja(p, (0, .04, -.74), (.02, .26, .14), .01))
    for x in (-.95, -.48, -.16, .16, .48, .95):
        for z in (-.22, .22): d = np.minimum(d, caps(p, (x, -.18, z), (x, .28, z), .016))
    for x in (-.16, .16): d = u(d, caps(p, (x, -.2, .2), (x, -.02, .72), .014), caps(p, (x, .28, -.2), (x, .1, -.72), .012), caps(p, (x, -.18, -.2), (x, -.02, -.72), .012), caps(p, (x, -.36, -.45), (x, -.36, .6), .018), caps(p, (x, -.36, 0), (x, -.2, 0), .012))
    return d
def timon(p):
    d = u(caja(p, (-.16, .1, 0), (.02, .62, .3), .02), caja(p, (.16, .1, 0), (.02, .62, .3), .02), cil(p, (0, -.78, 0), .3, .06, .04), caps(p, (0, -.8, 0), (0, -.45, 0), .035))
    for y in (-.45, .1, .62): d = np.minimum(d, caps(p, (-.17, y, 0), (.17, y, 0), .03))
    return d
def tunel(p):
    d = np.maximum(caja(p, (0, 0, 0), (.42, .42, .95), .03), -caja(p, (0, 0, 0), (.35, .35, 1.2), .01)); d = np.maximum(d, -caja(p, (.4, 0, .1), (.2, .22, .42), .02)); d = u(d, np.maximum(caja(p, (0, 0, .98), (.56, .56, .07), .04), -caja(p, (0, 0, .98), (.38, .38, .2), .01)), caja(p, (0, -.62, .6), (.32, .22, .05), .02), caja(p, (0, -.62, -.6), (.32, .22, .05), .02), caja(p, (0, .02, .1), (.24, .012, .11), .01), caps(p, (0, -.4, .1), (0, .02, .1), .016))
    return d
def vaina(p):
    x = p[..., 0]; y = p[..., 1]-.16*x*x; q = np.stack([x, y, p[..., 2]], -1); v = np.maximum(elip(q, (0, 0, 0), (1.02, .27, .25)), -elip(q, (0, .1, .24), (.84, .15, .3))); d = [v, caps(p, (-1, .15, 0), (-1.16, .3, 0), .025)]
    for b, r in zip(np.linspace(-.6, .6, 6), (.11, .14, .16, .16, .14, .11)): d.append(esf(q, (b, .04, .12), r))
    return u(*d)
def bidon(p): return u(caja(p, (0, -.12, 0), (.52, .62, .24), .08), caja(p, (0, .56, 0), (.36, .05, .07), .03), caps(p, (-.3, .45, 0), (-.3, .56, 0), .05), caps(p, (.12, .45, 0), (.12, .56, 0), .05), cil(p, (.38, .56, 0), .09, .1, .02), np.maximum(caps(p, (-.36, -.55, .2), (.36, .3, .2), .04), -99+p[..., 2]*0), caps(p, (.36, -.55, .2), (-.36, .3, .2), .04))
def frasco(p): return u(cil(p, (0, -.25, 0), .42, .55, .1), cil(p, (0, .4, 0), .24, .12, .03), cil(p, (0, .6, 0), .32, .13, .04))
def notas(p):
    d = caja(p, (0, -.12, 0), (.62, .16, .62), .012); q = p.copy(); y = q[..., 1]-.1-.5*np.clip(q[..., 2]*-1+.1, 0, 2)**2*.35; h = caja(np.stack([q[..., 0], y, q[..., 2]], -1), (0, 0, 0), (.62, .014, .62), .005)*.7; return u(d, h)
def placa(p): return u(np.maximum(cil(p, (0, 0, 0), .85, .12, .03), -cil(p, (0, .1, 0), .78, .14, .02)), elip(p, (-.3, -.02, .2), (.2, .08, .2)), elip(p, (.3, -.02, -.1), (.28, .1, .26)), elip(p, (-.1, -.02, -.4), (.13, .07, .13)), elip(p, (.2, -.02, .45), (.1, .06, .1)))
def silla(p): return u(caja(p, (0, -.1, 0), (.5, .1, .45), .08), caja(p, (0, .35, -.45), (.52, .45, .08), .07), caja(p, (-.55, .1, 0), (.07, .08, .4), .05), caja(p, (.55, .1, 0), (.07, .08, .4), .05))
OBJ = {"torre": (torre, 14, 20, 1.02), "rey": (rey, 12, 20, 1.02), "planeador": (planeador, 24, 34, 1.2), "timon": (timon, 14, 38, 1.05), "tunel": (tunel, 18, 48, 1.3), "vaina": (vaina, 18, 14, 1.25), "bidon": (bidon, 16, 32, .95), "frasco": (frasco, 16, 20, 1.), "notas": (notas, 34, 32, 1.05), "placa": (placa, 48, 12, 1.05)}
def render(n):
    fn, el, az, z = OBJ[n]; e, a = math.radians(el), math.radians(az); y, x = np.mgrid[N:0:-1, 0:N].astype(np.float32); x = (x/N*2-1)*z*1.08; y = (y/N*2-1)*z*1.08
    fwd = -np.float32([math.cos(e)*math.sin(a), math.sin(e), math.cos(e)*math.cos(a)]); der = np.float32([math.cos(a), 0, -math.sin(a)]); arr = np.cross(der, fwd); o = der*x[..., None]+arr*y[..., None]-fwd*3; t = np.zeros((N, N), np.float32); vivo = np.ones((N, N), bool); mn = np.full((N, N), 9, np.float32)
    for _ in range(70):
        d = fn(o[vivo]+fwd*t[vivo][:, None]); mn[vivo] = np.minimum(mn[vivo], d); t[vivo] += d*.9; w = np.zeros_like(vivo); w[vivo] = (d > .0015) & (t[vivo] < 6.5); vivo = w
        if not vivo.any(): break
    hit = t < 6; p = (o+fwd*t[..., None])[hit]; h = .004; nr = np.stack([fn(p+np.float32(v)*h)-fn(p-np.float32(v)*h) for v in np.eye(3)], -1); nr /= np.maximum(L(nr)[:, None], 1e-6)
    ao = np.clip(1-sum((.08*k-fn(p+nr*.08*k))/2**k for k in (1, 2, 3))*3.2, .15, 1); lk = der*-.55+arr*.65-fwd*.55; lk /= L(lk); lr = der*.8+arr*.3+fwd*.35; lr /= L(lr); s = np.ones(len(p), np.float32); q = np.full(len(p), .16, np.float32)
    for _ in range(18): d = fn(p+nr*.03+lk*q[:, None]); s = np.minimum(s, np.clip(5*d/q+.25, 0, 1)); q += np.clip(d, .02, .2)
    k = .3*ao+.92*np.clip((nr@lk), 0, 1)*(.25+.75*s)+.3*np.clip(nr@lr, 0, 1)**2+.3*(1-np.clip(-(nr@fwd), 0, 1))**3*ao; ref = np.clip(nr@((lk-fwd)/L(lk-fwd)), 0, 1)**40*.25*s
    im = np.zeros((N, N, 4), np.float32); im[hit, :3] = np.clip((k+ref)*235, 0, 255)[:, None]; im[..., 3] = np.clip(1-mn/(z*2.16/N), 0, 1)*255; im[~hit, :3] = 90
    c = im[..., :3].astype(np.float32)
    for _ in range(6): c = cv2.bilateralFilter(c, 11, 55, 6)          # quita las vetas del paso de marcha sin comerse los filos
    im[..., :3] = c; cv2.imwrite(os.path.join(D, f"mma_{n}.png"), im.astype(np.uint8)); print(n)
if __name__ == "__main__":
    for n in sys.argv[1:] or OBJ: render(n)
