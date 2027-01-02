"""Caja de herramientas para montar cuadro a cuadro: cada bloque es un módulo con `cuadro(n)` (n = número GLOBAL de cuadro).

    from cuadro import *
    E = Escena(__file__, 1080, 1920, 24, palabras="palabras.json", tomas="tomas")
    def cuadro(n): fr = encuadra(E.clip("rostro").en((n - A) / 24), E.w, E.h, zoom=zoom20(n, A, B)); …; return acabado(fr, n)
    SFX = [(A, "whoosh", .5)]

Todo sale del número de cuadro: nada se acumula entre llamadas, así un tramo se puede rehacer solo. Imágenes en BGR uint8."""
import functools, glob, json, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
LETRAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
PESO = {"black": "Montserrat-Black.ttf", "extra": "Montserrat-ExtraBold.ttf", "bold": "Montserrat-Bold.ttf", "semi": "Montserrat-SemiBold.ttf", "medium": "Montserrat-Medium.ttf"}
CREMA, NARANJA, NEGRO = (222, 238, 247), (26, 104, 255), (16, 11, 9)

# ---------- curvas
def tope(t): return max(0., min(1., t))
def rango(n, a, b): return tope((n - a) / max(1e-6, b - a))
def mezcla(a, b, k): return a + (b - a) * k
def sale(t): return 1 - (1 - tope(t)) ** 3                                    # llega rápido y asienta
def acelera(t): return tope(t) ** 3                                           # para irse
def suave(t): t = tope(t); return t * t * (3 - 2 * t)
def asienta(t, pasa=.06): t = tope(t); return 1 - (1 - t) ** 3 * (1 - t * pasa * 30)   # se pasa un poco y regresa
def zoom20(n, a, b, cuanto=.20, dentro=True):
    """empuje continuo de una toma que vive en [a,b): 1.00 → 1.20 sin golpes. Multiplica con él el zoom de tu encuadre."""
    u = (n - a) / max(1, b - 1 - a); k = .6 * suave(u) + .4 * tope(u); return 1 + cuanto * (k if dentro else 1 - k)

# ---------- material
class Toma:
    def __init__(s, p):
        if not os.path.exists(p): raise FileNotFoundError(p)
        s.c = cv2.VideoCapture(p); s.fps = s.c.get(cv2.CAP_PROP_FPS) or 24; s.n = int(s.c.get(cv2.CAP_PROP_FRAME_COUNT)); s.i = -1; s.f = None; s.mem = {}
    def en(s, t):
        """cuadro que corresponde al segundo t del archivo; se queda en el último si te pasas"""
        k = max(0, min(s.n - 1, int(round(t * s.fps))))
        if k in s.mem: return s.mem[k]
        if k <= s.i or k > s.i + 40: s.c.set(cv2.CAP_PROP_POS_FRAMES, k); s.i = k - 1
        while s.i < k:
            ok, f = s.c.read()
            if not ok: break
            s.f = f; s.i += 1
        if len(s.mem) > 12: s.mem.pop(next(iter(s.mem)))
        s.mem[k] = s.f; return s.f

class Escena:
    """medidas, tiempos de la voz y material de un video"""
    def __init__(s, modulo, w=1080, h=1920, fps=24, palabras=None, tomas="tomas"):
        if os.environ.get("CUADRO"): w, h, fps = (int(x) for x in os.environ["CUADRO"].split(","))      # lo pone une_modulos.py: el mismo módulo sale en 9:16 y en 16:9
        s.dir = os.path.dirname(os.path.abspath(modulo)); s.w, s.h, s.fps = w, h, fps; s.t = os.path.join(s.dir, tomas); s.P = json.load(open(os.path.join(s.dir, palabras), encoding="utf-8")) if palabras else []; s._c = {}
    def clip(s, nombre):
        if nombre not in s._c: s._c[nombre] = Toma(os.path.join(s.t, nombre + ".mp4"))
        return s._c[nombre]
    def foto(s, nombre): return cv2.imread(sorted(glob.glob(os.path.join(s.t, nombre + ".*")))[0])
    def dice(s, palabra, desde=0.):
        """cuadro global en que se DICE la primera palabra que empieza así, a partir del segundo `desde`"""
        for x in s.P:
            if x["s"] >= desde - .01 and x["w"].lower().strip("«».,:;¡!¿?").startswith(palabra.lower()): return int(round(x["s"] * s.fps))
        raise KeyError(f"la voz no dice «{palabra}» después del segundo {desde}")

def encuadra(im, w, h, cx=.5, cy=.5, zoom=1., rot=0.):
    """llena w×h con la toma; cx, cy = punto de la toma que queda al centro. Subpíxel: el empuje no tiembla."""
    ih, iw = im.shape[:2]; s = max(w / iw, h / ih) * zoom; px = min(max(cx * iw, w / 2 / s), iw - w / 2 / s); py = min(max(cy * ih, h / 2 / s), ih - h / 2 / s)
    M = cv2.getRotationMatrix2D((px, py), rot, s); M[0, 2] += w / 2 - px; M[1, 2] += h / 2 - py
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)

# ---------- letra
@functools.lru_cache(400)
def letra(txt, px, peso="black", aire=-.02):
    """máscara 0..1 del texto, recortada a la tinta. `aire` en em."""
    fo = ImageFont.truetype(os.path.join(LETRAS, PESO.get(peso, peso)), px); x = px; X = []
    for c in txt: X.append(x); x += fo.getlength(c) + aire * px
    im = Image.new("L", (int(x + px), int(px * 2.4)), 0); d = ImageDraw.Draw(im)
    for c, a in zip(txt, X): d.text((a, px * .5), c, font=fo, fill=255)
    a = np.array(im); ys, xs = np.where(a > 8); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32) / 255
def letra_ancho(txt, ancho, peso="black", aire=-.02): return letra(txt, max(8, int(200 * ancho / letra(txt, 200, peso, aire).shape[1])), peso, aire)

def pega(fr, a, x, y, col=CREMA, al=1., esc=1., rot=0., delante=None):
    """pone la máscara `a` centrada en (x, y). `delante` (h×w, 0..1): donde vale 1 el texto queda DETRÁS de la figura."""
    h, w = a.shape; H, W = fr.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, esc); c, s = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(w * c + h * s) + 3, int(w * s + h * c) + 3
    x0, y0 = int(np.floor(x - nw / 2)), int(np.floor(y - nh / 2)); M[0, 2] += x - x0 - w / 2; M[1, 2] += y - y0 - h / 2; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + nw), min(H, y0 + nh)
    if X1 <= X0 or Y1 <= Y0 or al <= 0: return fr
    M[0, 2] -= X0 - x0; M[1, 2] -= Y0 - y0; m = cv2.warpAffine(a, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR) * al
    if delante is not None: m = m * (1 - delante[Y0:Y1, X0:X1])
    m = m[..., None]; z = fr[Y0:Y1, X0:X1].astype(np.float32); fr[Y0:Y1, X0:X1] = np.clip(z * (1 - m) + np.array(col, np.float32) * m, 0, 255).astype(np.uint8); return fr

def sube(fr, a, n, f0, x, y, col=CREMA, dur=6, **k):
    """la palabra sube desde atrás de una orilla invisible y asienta; f0 = cuadro en que se dice"""
    if n < f0: return fr
    u = asienta((n - f0 + 1) / dur, .04); h = a.shape[0]; d = (1 - u) * h * 1.05; b = a.copy(); v = np.zeros_like(a); q = int(round(d))
    if q >= h: return fr
    if q >= 0: v[q:] = b[:h - q]
    else: v = b
    return pega(fr, v, x, y + min(0, d), col, **k)

def estela(f, n, pasos=5, abre=.6):
    """desenfoque de movimiento de verdad: promedia la escena f(n) en varios instantes del mismo cuadro"""
    return (sum(f(n + abre * (i / pasos - .5)).astype(np.float32) for i in range(pasos)) / pasos).astype(np.uint8)

def sombra(fr, y0, y1, f=.6):
    """oscurece una banda con caída suave para que se lea el texto, sin recuadro"""
    y = np.arange(fr.shape[0], dtype=np.float32); k = 1 - f * np.clip(1.35 - np.abs(y - (y0 + y1) / 2) / max(abs(y1 - y0) / 2, 1), 0, 1); return (fr.astype(np.float32) * k[:, None, None]).astype(np.uint8)

@functools.lru_cache(2)
def _grano(w, h): r = np.random.default_rng(5); return [cv2.resize(r.normal(0, 1, (h // 2, w // 2)).astype(np.float32), (w, h))[..., None] for _ in range(6)]
def acabado(fr, n, grano=3.): return np.clip(fr.astype(np.float32) + _grano(fr.shape[1], fr.shape[0])[int(n * 5) % 6] * grano, 0, 255).astype(np.uint8)
