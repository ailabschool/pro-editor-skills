"""Placas generadas por código (sin material de terceros). Cada generador es una clase con
__init__(w, h, seed, **params) y frame(t) -> float32 RGB 0..1 de (h, w, 3).
Se calculan a la resolución que pida render.py (normalmente la mitad) y luego se escalan.

  moteado     luz de sol filtrada por hojas sobre una pared (komorebi doméstico)
  contraluz   copa de árbol oscura contra cielo con sol en estrella
  agua        superficie de agua oscura con oleaje fino y destellos
  atardecer   cielo de atardecer sobre mar con silueta humana y reflejo
  noche       azul nocturno con estrellas, colina y silueta
  bruma       capas de montañas con niebla que se desplaza (paralaje)
  negro       tarjeta negra (para frases de apertura/cierre)
"""
import numpy as np, cv2

def _noise(h, w, scale, rng):
    # scale = tamaño de celda en px (más grande = manchas más grandes)
    s = max(2, int(min(h, w)/scale))
    n = rng.random((s, int(s*w/h)+2)).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)

def _fbm(h, w, rng, octaves=((6,1.0),(14,0.5),(30,0.25))):
    out = np.zeros((h, w), np.float32)
    for sc, a in octaves: out += a*_noise(h, w, sc, rng)
    out -= out.min(); out /= out.max()+1e-6
    return out

def _hex(c): c = c.lstrip("#"); return np.array([int(c[i:i+2], 16)/255 for i in (0,2,4)], np.float32)

class Moteado:
    """Luz de ventana proyectada en pared, recortada por follaje que se mece."""
    def __init__(self, w, h, seed=1, pared="#EDE4D3", luz="#FFD8A0", sombra="#A69C92", viento=1.0, densidad=0.5,
                 ventana=(0.2, 0.22, 0.6, 0.7), inclinacion=0.18, **k):
        self.w, self.h, self.viento, self.dens = w, h, viento, densidad
        rng = np.random.default_rng(seed)
        self.pared, self.luz, self.sombra = _hex(pared), _hex(luz), _hex(sombra)
        tex = _fbm(h, w, rng, ((80,1),(200,0.5)))
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        self.tex = ((0.93 + 0.07*tex) * (0.9 + 0.1*(1-yy)))[..., None]       # yeso + caída de luz
        # follaje: manchas grandes y blandas (pocas octavas), más grande que el cuadro para desplazarlo
        self.L1 = _fbm(int(h*1.3), int(w*1.3), rng, ((w/7,1),(w/18,0.55),(w/40,0.35),(w/90,0.2)))
        self.L2 = _fbm(int(h*1.3), int(w*1.3), rng, ((w/12,1),(w/28,0.4)))
        # máscara de ventana inclinada (paralelogramo de luz)
        x0, y0, ww, hh = ventana
        xs = xx - inclinacion*(yy - y0)
        win = ((xs > x0) & (xs < x0+ww) & (yy > y0) & (yy < y0+hh)).astype(np.float32)
        self.win = cv2.GaussianBlur(win, (0, 0), max(2, w/60))
    def frame(self, t):
        h, w, v = self.h, self.w, self.viento
        ox1 = int(0.15*w + 0.025*w*(np.sin(t*0.8*v)+0.5*np.sin(t*2.1*v+1))); oy1 = int(0.15*h + 0.012*h*np.sin(t*0.6*v+2))
        ox2 = int(0.15*w + 0.04*w*np.sin(t*1.3*v+0.5)); oy2 = int(0.15*h + 0.02*h*np.sin(t*1.0*v))
        a = self.L1[oy1:oy1+h, ox1:ox1+w]*0.65 + self.L2[oy2:oy2+h, ox2:ox2+w]*0.35
        m = np.clip((a - self.dens)*9 + 0.5, 0, 1)
        m = cv2.GaussianBlur(m, (0, 0), max(0.8, w/320))
        m = (m*self.win)[..., None]
        base = self.pared*self.tex
        shade = base*(self.sombra/np.maximum(self.pared, 1e-3))*0.85
        img = shade*(1-m) + np.minimum(base*self.luz*1.25, 1.0)*m
        return np.clip(img, 0, 1)

class Contraluz:
    """Copa de árbol vista desde abajo: follaje oscuro en bordes y arriba, cielo claro y sol con estrella."""
    def __init__(self, w, h, seed=2, cielo="#9FC3E0", sol=(0.62, 0.34), **k):
        self.w, self.h = w, h; rng = np.random.default_rng(seed)
        self.cielo = _hex(cielo); self.sol = sol
        self.F = _fbm(int(h*1.2), int(w*1.2), rng, ((w/5,1),(w/14,0.6),(w/35,0.4),(w/80,0.25)))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = xx/w, yy/h
        self.dens = (0.30 + 0.22*np.clip(1-v*1.4, 0, 1) + 0.18*(np.abs(u-0.5)*2)**2).astype(np.float32)  # más hojas arriba y a los lados
        self.d = np.sqrt(((u-sol[0])*(w/h))**2 + (v-sol[1])**2)
        ang = np.arctan2(v-sol[1], (u-sol[0])*(w/h))
        self.rays = ((0.5+0.5*np.cos(ang*8))**12).astype(np.float32)
    def frame(self, t):
        h, w = self.h, self.w
        ox = int(0.08*w + 0.015*w*np.sin(t*0.7)); oy = int(0.08*h + 0.01*h*np.sin(t*0.5+1))
        a = self.F[oy:oy+h, ox:ox+w]
        hojas = np.clip((a - (1-self.dens))*10, 0, 1)
        hojas = cv2.GaussianBlur(hojas, (0, 0), 0.8)
        glow = np.exp(-self.d*9)*0.45; core = np.exp(-self.d*50)*1.4; star = self.rays*np.exp(-self.d*5)*0.35
        sky = self.cielo[None, None, :]*np.ones((h, w, 1), np.float32)
        light = sky*(0.8 + 0.2*np.exp(-self.d*2))[..., None] + (glow+core+star)[..., None]*np.array([1.0, 0.93, 0.78], np.float32)
        # hojas: verde muy oscuro; las que están cerca del sol se iluminan por transluminiscencia
        leaf = np.array([0.04, 0.07, 0.03], np.float32) + (np.exp(-self.d*5)[..., None])*np.array([0.25, 0.32, 0.06], np.float32)
        img = light*(1-hojas[..., None]) + leaf*hojas[..., None]
        return np.clip(img, 0, 1)

class Agua:
    def __init__(self, w, h, seed=3, color="#3F4A55", brillo="#C9D3DC", velocidad=1.0, **k):
        self.w, self.h, self.v = w, h, velocidad; rng = np.random.default_rng(seed)
        self.c, self.b = _hex(color), _hex(brillo)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        persp = 0.35 + 0.65*(yy/h)                              # olas más grandes abajo
        self.X, self.Y, self.P = xx, yy, persp
        def rip(ry, rx):   # ondas alargadas en horizontal: pocas columnas, muchas filas
            n = rng.random((ry, rx)).astype(np.float32); return cv2.resize(n, (int(w*1.2), int(h*1.2)), interpolation=cv2.INTER_CUBIC)
        R = rip(max(8, h//5), max(4, w//28))*1.0 + rip(max(8, h//10), max(3, w//60))*0.6 + rip(max(8, h//2), max(6, w//10))*0.35
        R -= R.min(); self.R = R/R.max()
        self.waves = [(rng.uniform(-0.4,0.4), rng.uniform(0.6,1.0), rng.uniform(0.05,0.16), rng.uniform(0.6,1.6), rng.uniform(0,6)) for _ in range(9)]
    def frame(self, t):
        z = np.zeros((self.h, self.w), np.float32)
        for dx, dy, k, sp, ph in self.waves:
            z += np.sin((self.X*dx + self.Y*dy/self.P)*k*(600/self.h) - t*sp*self.v + ph)
        z /= len(self.waves)
        o = int(t*8*self.v) % int(self.h*0.2)
        z = z*0.35 + (self.R[o:o+self.h, :self.w]-0.5)*2.6
        gy = np.gradient(z, axis=0)*(self.h/600)
        spec = np.clip(gy*4-0.5, 0, 1)**1.5
        img = self.c*(0.55+0.45*np.clip(0.5+0.5*z[...,None],0,1.2)) + spec[...,None]*self.b*0.75
        return np.clip(img, 0, 1)

class Atardecer:
    def __init__(self, w, h, seed=4, alto="#3B2A55", medio="#E0683A", bajo="#FFC07A", horizonte=0.6, silueta=True, sol_x=0.6, **k):
        self.w, self.h, self.hz, self.sil = w, h, horizonte, silueta
        self.a, self.m, self.b = _hex(alto), _hex(medio), _hex(bajo); self.sx = sol_x
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); self.yy, self.xx = yy/h, xx/w
        rng = np.random.default_rng(seed)
        self.N = cv2.resize(_fbm(h, max(16,int(w*0.4)), rng, ((h/90,1),(h/220,0.6))), (int(w*3), h), interpolation=cv2.INTER_CUBIC)
        self.mask = None
        if silueta:
            S = 4; mh, mw = h*S, w*S; m = np.zeros((mh, mw), np.uint8); s = mh/1920
            cx = int(mw*0.34); base = int(mh*(horizonte+0.2))
            def P(x, y): return [int(cx + x*s), int(base - y*s)]
            body = np.array([P(-10,0),P(-24,0),P(-26,150),P(-36,170),P(-50,300),P(-44,350),P(-30,368),P(-12,372),
                             P(12,372),P(30,368),P(44,350),P(50,300),P(36,170),P(26,150),P(24,0),P(10,0),P(2,140),P(-2,140)], np.int32)
            cv2.fillPoly(m, [body], 255)
            cv2.ellipse(m, tuple(P(0,402)), (int(24*s), int(29*s)), 0, 0, 360, 255, -1, cv2.LINE_AA)
            cv2.rectangle(m, (int(cx-12*s), int(base-382*s)), (int(cx+12*s), int(base-360*s)), 255, -1)
            # orilla irregular
            xs = np.arange(mw); ridge = (base + (6*np.sin(xs/mw*9) + 4*np.sin(xs/mw*23))*s).astype(np.int32)
            for x in range(0, mw, 2): m[ridge[x]:, x:x+2] = 255
            self.mask = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    def frame(self, t):
        y, x, hz = self.yy, self.xx, self.hz
        s = np.clip(y/hz, 0, 1)[..., None]
        sky = np.where(s < 0.6, self.a + (self.m-self.a)*(s/0.6), self.m + (self.b-self.m)*((s-0.6)/0.4))
        sy = hz - 0.03 + 0.003*np.sin(t*0.3)
        d = np.sqrt(((x-self.sx)*self.w/self.h)**2 + (y-sy)**2)
        sun = np.exp(-d*10)[...,None]*np.array([1,0.72,0.42],np.float32)*0.7 + np.clip((0.04-d)*200, 0, 1)[...,None]*np.array([1,0.92,0.78],np.float32)
        img = sky + sun
        depth = np.clip((y-hz)/(1-hz), 0, 1)
        off = int(t*12) % int(self.w*1.5)
        n = self.N[:, off:off+self.w]
        shimmer = np.clip((n - 0.55)*6, 0, 1)
        streak = np.exp(-np.abs(x-self.sx)*(9-5*depth)/(0.6+depth))*shimmer
        seacol = self.a*0.5 + self.m*(0.35*(1-depth[...,None])) + streak[...,None]*np.array([1,0.78,0.48],np.float32)*1.1
        img = np.where((y > hz)[...,None], seacol, img)
        if self.mask is not None: img = img*(1-self.mask[...,None]*0.97)
        return np.clip(img, 0, 1)

class Noche:
    def __init__(self, w, h, seed=5, cielo="#0E2A6B", colina="#05070D", silueta=True, **k):
        self.w, self.h = w, h; rng = np.random.default_rng(seed)
        self.c = _hex(cielo); self.k = _hex(colina)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); self.yy = yy/h
        n = int(w*h/2500); self.st = (rng.integers(0,w,n), rng.integers(0,int(h*0.7),n), rng.random(n), rng.random(n)*6)
        ridge = (0.70 + 0.04*np.sin(xx[0]/w*5+1) + 0.02*np.sin(xx[0]/w*13)).astype(np.float32)
        self.m = (yy/h > ridge[None,:]).astype(np.float32)
        if silueta:
            m = (self.m*255).astype(np.uint8); s = h/1920
            for cx, hh in ((int(w*0.44), 300), (int(w*0.56), 285)):
                top = int(h*(0.70 + 0.04*np.sin(cx/w*5+1) + 0.02*np.sin(cx/w*13)))
                cv2.ellipse(m, (cx, top-int(hh*s)), (int(22*s), int(27*s)), 0, 0, 360, 255, -1)
                cv2.fillPoly(m, [np.array([[cx-int(38*s), top-int((hh-35)*s)], [cx+int(38*s), top-int((hh-35)*s)], [cx+int(26*s), top+5], [cx-int(26*s), top+5]], np.int32)], 255)
            self.m = cv2.GaussianBlur(m.astype(np.float32)/255, (0,0), 1.0)
    def frame(self, t):
        sky = self.c*(0.55 + 0.6*self.yy[...,None])
        img = sky.copy()
        xs, ys, b, ph = self.st
        tw = (0.55+0.45*np.sin(t*2+ph))*b
        img[ys, xs] = np.clip(img[ys, xs] + tw[:,None]*0.9, 0, 1)
        img = img*(1-self.m[...,None]) + self.k*self.m[...,None]
        return np.clip(img, 0, 1)

class Bruma:
    def __init__(self, w, h, seed=6, colores=("#C9CED3","#8E98A3","#5E6A76","#323C47"), **k):
        self.w, self.h = w, h; rng = np.random.default_rng(seed)
        self.cols = [_hex(c) for c in colores]
        xx = np.arange(int(w*1.4), dtype=np.float32)
        self.ridges = []
        for i in range(len(colores)-1):
            r = 0.38 + i*0.13 + 0.05*np.sin(xx/w*(2+i)*3.1+rng.uniform(0,6)) + 0.02*np.sin(xx/w*(9+i*3)+rng.uniform(0,6)) + 0.012*np.sin(xx/w*(31+i*7)+rng.uniform(0,6)) + 0.006*(cv2.resize(rng.random((1, max(4, int(w/18)))).astype(np.float32), (len(xx), 1), interpolation=cv2.INTER_CUBIC)[0]-0.5)*4
            self.ridges.append(r.astype(np.float32))
        self.fog = _fbm(h, int(w*1.6), rng, ((4,1),(9,0.5)))
        self.yy = np.linspace(0,1,h,dtype=np.float32)[:,None]
    def frame(self, t):
        h, w = self.h, self.w
        img = np.repeat(np.repeat(self.cols[0][None,None,:], h, 0), w, 1).copy()
        for i, r in enumerate(self.ridges):
            off = int(t*(4+i*6)) % int(w*0.4)
            m = (self.yy > r[off:off+w][None,:]).astype(np.float32)
            img = img*(1-m[...,None]) + self.cols[i+1]*m[...,None]
            fo = int(t*(10+i*8)) % int(w*0.6)
            fog = self.fog[:, fo:fo+w]
            img = img*(1-fog[...,None]*0.18) + self.cols[0]*fog[...,None]*0.18
        return np.clip(img, 0, 1)

class Negro:
    def __init__(self, w, h, **k): self.f = np.zeros((h, w, 3), np.float32)
    def frame(self, t): return self.f

GENERADORES = dict(moteado=Moteado, contraluz=Contraluz, agua=Agua, atardecer=Atardecer, noche=Noche, bruma=Bruma, negro=Negro)
