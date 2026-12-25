"""Pantallas para grabar en cinta: lo que se monta ANTES de pasar el máster por la skill vhs-filtros-analogicos.

SHOTS["vh_toma"]     toma con encuadre por formato: src, in, speed, foco [x,y], en [x,y], zoom [a,b], gana [a,b], paso (cámara de seguridad: 1 imagen cada N cuadros)
SHOTS["vh_noticia"]  conductora sobre croma verde + fondo: src (croma), in, foco, en, zoom, fondo {las claves de vh_toma}, desenfoque
SHOTS["vh_par"]      dos tomas a la vez (el retrato y la cara): a, b {claves de vh_toma}, filete
GFX["vh_osd"]        letra de cámara o videograbadora: lineas [[texto, x, y, "i"|"c"|"d"]…], alto, reloj {"desde":"19:02:11","x","y"} que avanza
GFX["vh_cintillo"]   cintillo de noticiero: arriba, titulo, y, color; rec (punto de grabación)
Todo en 16:9 y 9:16; los tamaños son fracción del lado corto."""
import os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")
_F = {}

def _fuente(n, px):
    k = (n, int(px))
    if k not in _F:
        b = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
        _F[k] = ImageFont.truetype(os.path.join(b, "sis", "DejaVuSansMono.ttf") if n == "mono" else os.path.join(b, f"Montserrat-{n}.ttf"), int(px))
    return _F[k]

def _texto(frame, t, x, y, px, n="mono", color=(236, 240, 236), ancla="i", sombra=True, trazo=0):
    f = _fuente(n, px); w = int(f.getlength(t)) + 8 + 2 * trazo; h = int(px * 1.4)
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).text((4 + trazo, 2), t, font=f, fill=255, stroke_width=trazo)
    a = np.asarray(im); x0 = int(x - (0 if ancla == "i" else w / 2 if ancla == "c" else w)); y0 = int(y); H, W = frame.shape[:2]
    for dx, dy, c, k in (((max(2, px // 14), max(2, px // 14), (10, 10, 10), .8),) if sombra else ()) + ((0, 0, color, 1.0),):
        xa, ya = x0 + int(dx), y0 + int(dy); x1, y1, x2, y2 = max(xa, 0), max(ya, 0), min(xa + w, W), min(ya + h, H)
        if x2 <= x1 or y2 <= y1:
            continue
        m = a[y1 - ya:y2 - ya, x1 - xa:x2 - xa, None].astype(np.float32) / 255 * k; r = frame[y1:y2, x1:x2]
        r[:] = (r * (1 - m) + np.float32(c) * m).astype(np.uint8)

def _mat(e, w, h, W, H, p):
    z = e.get("zoom", [1, 1]); z = (z[0] + (z[1] - z[0]) * p) * max(W / w, H / h); fx, fy = e.get("foco", [.5, .5]); ex, ey = e.get("en", [.5, .5])
    return np.float32([[z, 0, min(0, max(W - w * z, ex * W - fx * w * z))], [0, z, min(0, max(H - h * z, ey * H - fy * h * z))]]), z

def toma(R, s, i, k):
    p = i / max(s["dur"] - 1, 1); n = max(1, int(s.get("paso", 1))); im = R.source(s["src"]).frame(s.get("in", 0) + (i // n * n) / R.fps * s.get("speed", 1.0))
    h, w = im.shape[:2]; M, z = _mat(s, w, h, R.W, R.H, p)
    f = cv2.warpAffine(im, M, (R.W, R.H), flags=cv2.INTER_AREA if z < .6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.convertScaleAbs(f, alpha=s["gana"][0], beta=s["gana"][1]) if s.get("gana") else f

def noticia(R, s, i, k):
    b = toma(R, dict(s["fondo"], dur=s["dur"]), i, k); q = s.get("desenfoque", .006)
    if q:
        b = cv2.GaussianBlur(b, (0, 0), q * R.W)
    im = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps); h, w = im.shape[:2]; f = im.astype(np.float32)
    g = f[..., 1] - np.maximum(f[..., 0], f[..., 2]); a = np.clip(1 - (g - 18) / 60, 0, 1); a = cv2.GaussianBlur(a, (0, 0), 1.0)
    f[..., 1] = np.minimum(f[..., 1], np.maximum(f[..., 0], f[..., 2]) * 1.02)                      # quita el derrame verde
    M, z = _mat(s, w, h, R.W, R.H, i / max(s["dur"] - 1, 1)); S = (R.W, R.H)
    f = cv2.warpAffine(f, M, S, flags=cv2.INTER_AREA); a = cv2.warpAffine(a, M, S, flags=cv2.INTER_AREA)[..., None]
    return np.clip(b * (1 - a) + f * a, 0, 255).astype(np.uint8)

class _Medio:                                              # un renderizador de media altura para apilar dos tomas
    def __init__(self, R, W, H):
        self.W, self.H, self.fps, self.source = W, H, R.fps, R.source

def par(R, s, i, k):
    """Dos tomas a la vez: apiladas en vertical, lado a lado en horizontal. a, b: claves de vh_toma · filete (fracción del lado corto)."""
    V = R.H > R.W; g = int(s.get("filete", .008) * min(R.W, R.H)); f = np.zeros((R.H, R.W, 3), np.uint8)
    w, h = (R.W, (R.H - g) // 2) if V else ((R.W - g) // 2, R.H); m = _Medio(R, w, h)
    for n, q in enumerate((s["a"], s["b"])):
        x, y = (0, n * (R.H - h)) if V else (n * (R.W - w), 0); f[y:y + h, x:x + w] = toma(m, dict(q, dur=s["dur"]), i, k)
    return f

def osd(frame, g, lf, W, H, seed, R):
    U = min(W, H); px = int(g.get("alto", .045) * U)
    for t, x, y, *a in g.get("lineas", []):
        _texto(frame, t, x * W, y * H, px, ancla=a[0] if a else "i", trazo=max(1, px // 28))
    if g.get("reloj"):
        q = g["reloj"]; hh, mm, ss = map(int, q["desde"].split(":")); t = hh * 3600 + mm * 60 + ss + int(lf / R.fps * q.get("rapidez", 1))
        _texto(frame, f"{t // 3600 % 24:02d}:{t // 60 % 60:02d}:{t % 60:02d}", q["x"] * W, q["y"] * H, px, ancla=q.get("ancla", "i"), trazo=max(1, px // 28))
    if g.get("rec") and int(lf / R.fps * 2) % 2 == 0:
        cv2.circle(frame, (int(g["rec"][0] * W), int(g["rec"][1] * H)), max(4, px // 3), (40, 40, 205), -1, cv2.LINE_AA)

def cintillo(frame, g, lf, W, H, seed, R):
    U = min(W, H); px = int(g.get("alto", .062) * U); y = int(g.get("y", .76) * H); m = int(g.get("margen", .07) * W); c = PE.hex2bgr(g.get("color", "#1d3f7a"))
    e = 1 - (1 - min(1, (lf + 1) / 6)) ** 3; x2 = int(m + (W - 2 * m) * e); L = g["titulo"] if isinstance(g["titulo"], list) else [g["titulo"]]
    hh = int(px * (.7 + 1.22 * len(L))); f1 = int(px * .95)
    r = frame[y:y + hh, m:x2]; r[:] = (r * .08 + np.float32((232, 236, 238)) * .92).astype(np.uint8)
    r = frame[y - f1:y, m:min(x2, m + int(_fuente("ExtraBold", px * .56).getlength(g.get("arriba", "")) + px * 1.1))]; r[:] = c
    if e > .9:
        _texto(frame, g.get("arriba", ""), m + px * .5, y - f1 + px * .1, int(px * .56), "ExtraBold", (240, 240, 240), sombra=False)
        for n, t in enumerate(L):
            _texto(frame, t, m + px * .5, y + px * (.22 + 1.22 * n), px, "ExtraBold", (34, 28, 26), sombra=False)

SHOTS = {"vh_toma": toma, "vh_noticia": noticia, "vh_par": par}
GFX = {"vh_osd": osd, "vh_cintillo": cintillo}
TRANS, POST = {}, {}
