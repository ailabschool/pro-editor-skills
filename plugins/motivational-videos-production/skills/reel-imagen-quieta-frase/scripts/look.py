"""Look de película por código (numpy + OpenCV). Todo trabaja en float32 RGB 0..1.

Uso directo:  python3 look.py entrada.mp4 salida.mp4 --look super8   (ver grade_video.py)
Desde render.py:  L = Look(params, W, H, fps, seed); frame = L.apply(frame, i)
"""
import numpy as np, cv2

# ---------- presets de gradación + textura (editables) ----------
LOOKS = {
  # neutro casi limpio: celular bien expuesto (F1-04, F1-08)
  "limpio":   dict(sat=1.0, contraste=1.0, lift=0.0, gamma=1.0, gain=1.0, temp=0.0,
                   sombras=None, altas=None, grano=0.012, grano_px=1.0, halacion=0.0,
                   vineta=0.10, flicker=0.0, weave=0.0, polvo=0.0, desenfoque=0.0),
  # luz dorada de tarde (F1-06, F1-15/16): cálido, negros levantados, grano fino
  "dorado":   dict(sat=0.88, contraste=1.06, lift=0.035, gamma=0.98, gain=1.0, temp=0.08,
                   sombras=(0.12,0.20,0.24), altas=(1.0,0.86,0.62), grano=0.030, grano_px=1.2,
                   halacion=0.10, vineta=0.22, flicker=0.0, weave=0.0, polvo=0.0, desenfoque=0.0),
  # luz moteada / komorebi doméstico (F1-04, F1-05): crema, sombras frías suaves
  "moteado":  dict(sat=0.92, contraste=1.04, lift=0.02, gamma=1.0, gain=1.0, temp=0.04,
                   sombras=(0.30,0.34,0.40), altas=(1.0,0.93,0.80), grano=0.018, grano_px=1.0,
                   halacion=0.05, vineta=0.15, flicker=0.0, weave=0.0, polvo=0.0, desenfoque=0.0),
  # Super 8 casero (F1-01, F1-07): grano grueso, halación roja, flicker, weave, polvo
  "super8":   dict(sat=0.80, contraste=1.12, lift=0.05, gamma=0.95, gain=0.97, temp=0.10,
                   sombras=(0.16,0.13,0.10), altas=(1.0,0.88,0.70), grano=0.065, grano_px=1.8,
                   halacion=0.28, vineta=0.38, flicker=0.035, weave=1.6, polvo=1.2, desenfoque=0.6),
  # 16 mm: entre dorado y super8 (grano medio, poco polvo)
  "16mm":     dict(sat=0.86, contraste=1.08, lift=0.04, gamma=0.97, gain=1.0, temp=0.05,
                   sombras=(0.14,0.17,0.20), altas=(1.0,0.90,0.74), grano=0.045, grano_px=1.4,
                   halacion=0.18, vineta=0.28, flicker=0.015, weave=0.8, polvo=0.4, desenfoque=0.3),
  # penumbra: tomas filmadas de noche o con una sola luz; negros de verdad, altas tibias, grano fino
  "penumbra": dict(sat=0.80, contraste=1.10, lift=0.012, gamma=0.96, gain=1.0, temp=0.03,
                   sombras=(0.10,0.17,0.19), altas=(1.0,0.87,0.68), grano=0.028, grano_px=1.3,
                   halacion=0.12, vineta=0.34, flicker=0.0, weave=0.0, polvo=0.0, desenfoque=0.0),
  # sepia/oliva de proyector (F1-07)
  "sepia":    dict(sat=0.62, contraste=1.05, lift=0.06, gamma=0.95, gain=0.96, temp=0.12,
                   sombras=(0.17,0.15,0.08), altas=(0.98,0.88,0.66), grano=0.040, grano_px=1.4,
                   halacion=0.10, vineta=0.45, flicker=0.02, weave=0.6, polvo=0.5, desenfoque=0.3),
  # azul nocturno / película expirada (F1-12): azules profundos, naranja quemado
  "noche-azul": dict(sat=1.05, contraste=1.10, lift=0.03, gamma=1.0, gain=1.0, temp=-0.06,
                   sombras=(0.04,0.12,0.38), altas=(1.0,0.72,0.45), grano=0.070, grano_px=2.0,
                   halacion=0.22, vineta=0.30, flicker=0.02, weave=0.8, polvo=0.8, desenfoque=0.4),
  # turquesa-naranja saturado (F1-14)
  "turquesa": dict(sat=1.25, contraste=1.15, lift=0.0, gamma=1.0, gain=1.0, temp=0.03,
                   sombras=(0.05,0.22,0.26), altas=(1.0,0.82,0.58), grano=0.015, grano_px=1.0,
                   halacion=0.05, vineta=0.25, flicker=0.0, weave=0.0, polvo=0.0, desenfoque=0.0),
  # digicam (F1-03): sobreexpuesto, ruido de color, halación blanca
  "digicam":  dict(sat=1.08, contraste=0.96, lift=0.03, gamma=0.92, gain=1.06, temp=0.0,
                   sombras=None, altas=None, grano=0.025, grano_px=1.0, croma=0.04,
                   halacion=0.20, halacion_color=(1.0,1.0,0.95), vineta=0.12, flicker=0.0,
                   weave=0.0, polvo=0.0, desenfoque=0.0),
}

def _lum(x): return x[...,0]*0.2126 + x[...,1]*0.7152 + x[...,2]*0.0722

class Look:
    def __init__(self, p, W, H, fps=30, seed=7):
        base = dict(LOOKS["limpio"]);  base.update(LOOKS.get(p, {}) if isinstance(p, str) else {**LOOKS.get((p or {}).get("base"), {}), **(p or {})})
        self.p, self.W, self.H, self.fps = base, W, H, fps
        self.rng = np.random.default_rng(seed)
        # banco de grano: 16 cuadros a media resolución, desenfocados según tamaño
        g = []
        hw, hh = max(64, W//2), max(64, H//2)
        for _ in range(16):
            n = self.rng.standard_normal((hh, hw)).astype(np.float32)
            s = max(0.01, base["grano_px"]*0.5)
            n = cv2.GaussianBlur(n, (0, 0), s); n /= (n.std()+1e-6)
            g.append(cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR))
        self.grain = g
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
        self.vig = (1 - base["vineta"]*np.clip(r-0.35, 0, 1)**1.6).astype(np.float32)[..., None]
        self.flick = 0.0; self.wx = 0.0; self.wy = 0.0

    def apply(self, f, i):
        p = self.p
        # gradación primaria
        f = np.clip(f*p["gain"], 0, 1)
        f = p["lift"] + (1-p["lift"])*f
        if p["gamma"] != 1.0: f = np.power(np.clip(f, 0, 1), 1/p["gamma"])
        if p["contraste"] != 1.0: f = np.clip((f-0.5)*p["contraste"]+0.5, 0, 1)
        if p["temp"]:
            f[...,0] *= 1+p["temp"]; f[...,2] *= 1-p["temp"]
        L = _lum(f)[..., None]
        if p["sat"] != 1.0: f = L + (f-L)*p["sat"]
        if p.get("sombras") is not None:      # split-toning
            sh = np.array(p["sombras"], np.float32); hi = np.array(p["altas"], np.float32)
            w = np.clip(L, 0, 1)
            tint = sh*(1-w) + hi*w
            f = f*0.75 + (f*tint*1.6)*0.25
        # halación: altas luces desenfocadas y teñidas
        if p["halacion"] > 0:
            hl = np.clip(_lum(f)-0.72, 0, 1)
            k = max(3, int(self.W*0.025))
            hl = cv2.GaussianBlur(hl, (0, 0), k)[..., None]
            col = np.array(p.get("halacion_color", (1.0, 0.35, 0.15)), np.float32)
            f = f + hl*col*p["halacion"]*2.2
        if p["desenfoque"] > 0: f = cv2.GaussianBlur(f, (0, 0), p["desenfoque"])
        # flicker suavizado
        if p["flicker"] > 0:
            self.flick = 0.6*self.flick + 0.4*self.rng.normal(0, p["flicker"])
            f = f*(1+self.flick)
        f = f*self.vig
        # grano dependiente de luminancia (más fuerte en medios tonos)
        if p["grano"] > 0:
            g = self.grain[self.rng.integers(len(self.grain))]
            if self.rng.random() < 0.5: g = g[::-1, ::-1]
            L = np.clip(_lum(f), 0, 1)
            amp = p["grano"]*(0.35 + 0.65*(1-np.abs(2*L-1)))
            f = f + (g*amp)[..., None]
            if p.get("croma"):
                f = f + self.rng.normal(0, p["croma"], (self.H//4, self.W//4, 3)).astype(np.float32).repeat(4,0).repeat(4,1)[:self.H,:self.W]
        # polvo y pelos (super8/16)
        if p["polvo"] > 0:
            n = self.rng.poisson(p["polvo"])
            for _ in range(n):
                x, y = int(self.rng.integers(self.W)), int(self.rng.integers(self.H))
                rr = int(self.rng.integers(1, 4)); c = float(self.rng.choice([0.05, 0.95]))
                cv2.circle(f, (x, y), rr, (c, c, c), -1, lineType=cv2.LINE_AA)
            if self.rng.random() < 0.05*p["polvo"]:
                x = int(self.rng.integers(self.W)); y = int(self.rng.integers(self.H))
                pts = np.array([[x+int(12*np.sin(t/7)), y+t] for t in range(0, 90, 6)], np.int32)
                cv2.polylines(f, [pts], False, (0.08, 0.08, 0.08), 1, cv2.LINE_AA)
        # gate weave: deriva aleatoria de 1–2 px
        if p["weave"] > 0:
            self.wx = 0.8*self.wx + self.rng.normal(0, p["weave"]*0.5)
            self.wy = 0.8*self.wy + self.rng.normal(0, p["weave"]*0.5)
            M = np.float32([[1, 0, self.wx], [0, 1, self.wy]])
            f = cv2.warpAffine(f, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        return np.clip(f, 0, 1)

def ffmpeg_look(nombre):
    """Receta equivalente solo con filtros de ffmpeg (más rápida, menos fina) para metraje real."""
    R = {
      "limpio":  "eq=saturation=1.0,noise=alls=4:allf=t,vignette=PI/6",
      "dorado":  "curves=r='0/0.04 0.5/0.55 1/1':g='0/0.04 0.5/0.5 1/0.96':b='0/0.06 0.5/0.45 1/0.86',eq=saturation=0.88,noise=alls=9:allf=t,vignette=PI/5",
      "moteado": "curves=r='0/0.02 0.5/0.52 1/1':b='0/0.05 0.5/0.48 1/0.92',eq=saturation=0.92,noise=alls=6:allf=t,vignette=PI/6",
      "super8":  "curves=r='0/0.07 0.5/0.56 1/0.98':g='0/0.06 0.5/0.5 1/0.93':b='0/0.05 0.5/0.42 1/0.82',eq=saturation=0.8:contrast=1.1,gblur=sigma=0.8,noise=alls=22:allf=t+u,vignette=PI/4,format=yuv420p",
      "16mm":    "curves=r='0/0.05 0.5/0.54 1/1':b='0/0.06 0.5/0.46 1/0.88',eq=saturation=0.86:contrast=1.06,noise=alls=15:allf=t,vignette=PI/5",
      "sepia":   "colorchannelmixer=.50:.42:.12:0:.40:.42:.10:0:.28:.32:.16,eq=contrast=1.05,noise=alls=12:allf=t,vignette=PI/3.5",
      "noche-azul": "curves=b='0/0.12 0.5/0.55 1/0.9':r='0/0 0.5/0.48 1/1',eq=saturation=1.05:contrast=1.1,noise=alls=24:allf=t,vignette=PI/5",
      "turquesa": "eq=saturation=1.25:contrast=1.15,hue=h=-4,vignette=PI/5",
      "digicam": "eq=gamma=1.08:saturation=1.08,noise=c0s=6:c1s=10:c2s=10:allf=t",
    }
    return R.get(nombre, R["limpio"])
