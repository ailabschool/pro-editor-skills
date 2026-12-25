"""Texto en pantalla para la familia «imagen quieta + frase». Pillow → capas RGBA cacheadas.

Modos (campo "modo" de cada bloque en proyecto["texto"]):
  fija        una frase toda la duración (o t0–t1). Lo más común de la familia.
  secuencial  bloques que se reemplazan (pregunta partida, definición, cierre).
  renglones   dos tiempos: el primer renglón ya está en el cuadro 0; el que le da la vuelta entra debajo y se quedan los dos.
  palabra     una sola palabra en pantalla a la vez (voz palabra a palabra).
  cinetico    las palabras se van sumando en su lugar hasta completar la frase.
  subtitulos  frases cortas abajo, opcional caja translúcida (voz/entrevista).
  orbita      palabras que aparecen alrededor de un punto (el sujeto).
  tecleo      letra por letra con una barra diagonal como cursor.
Tiempos por palabra: "tiempos": "auto" (reparte por longitud) o lista [[palabra, ini, fin], …]
(se puede sacar de transcribir con faster-whisper, ver SKILL.md).
"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")
ALIAS = {  # nombre corto → archivo
  "serif": "EBGaramond-Regular.ttf", "serif-italica": "EBGaramond-Italic.ttf",
  "cormorant": "CormorantGaramond-Medium.ttf", "cormorant-italica": "CormorantGaramond-MediumItalic.ttf",
  "display": "DMSerifDisplay-Regular.ttf", "playfair": "PlayfairDisplay-SemiBold.ttf",
  "sans": "Inter-Regular.otf", "sans-negrita": "Inter-SemiBold.otf",
  "manuscrita": "Caveat-Medium.ttf", "redondeada": "Gaegu-Regular.ttf", "casual": "ComicNeue-Bold.ttf",
  "maquina": "CourierPrime-Regular.ttf", "pixel": "VT323-Regular.ttf", "gotica": "UnifrakturMaguntia-Book.ttf",
}

def fuente(nombre, px):
    f = ALIAS.get(nombre, nombre)
    for p in (os.path.join(FUENTES, f), f):
        if os.path.exists(p): return ImageFont.truetype(p, px)
    raise FileNotFoundError(f"fuente no encontrada: {nombre}")

def hexrgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

DEF = dict(fuente="serif", tam=0.022, color="#F4F1EA", opacidad=1.0, tracking=0, interlineado=1.25,
           sombra=0.35, sombra_px=6, caja=0.0, caja_color="#000000", caja_pad=(10, 18), mayus=False,
           ancho_max=0.78, x=0.5, y=0.5, fade_in=0.35, fade_out=0.35, rot=0.0, ancla="centro")

def _wrap(draw, txt, font, maxw, tracking):
    out = []
    for par in txt.split("\n"):
        line = ""
        for w in par.split(" "):
            cand = (line + " " + w).strip()
            if _tw(draw, cand, font, tracking) <= maxw or not line: line = cand
            else: out.append(line); line = w
        out.append(line)
    return out

def _tw(draw, s, font, tracking):
    if not s: return 0
    return draw.textlength(s, font=font) + tracking*(len(s)-1)

def unidad(W, H):
    """Base del tamaño de letra: el alto en vertical; en lienzo horizontal, el lado corto × 16/9."""
    return H if H > W else min(W, H)*16/9

def capa(txt, st, W, H):
    """Devuelve (rgba uint8 HxW? no: recorte), x0, y0. Recorte para componer rápido."""
    st = {**DEF, **st}
    if st["mayus"]: txt = txt.upper()
    px = max(8, int(st["tam"]*unidad(W, H))); font = fuente(st["fuente"], px)
    tmp = ImageDraw.Draw(Image.new("L", (8, 8)))
    lines = _wrap(tmp, txt, font, st["ancho_max"]*W, st["tracking"])
    lh = int(px*st["interlineado"]); asc, desc = font.getmetrics()
    tw = int(max(_tw(tmp, l, font, st["tracking"]) for l in lines)) + 4
    th = lh*(len(lines)-1) + asc + desc
    pad = st["sombra_px"]*3 + max(st["caja_pad"]) + 6
    im = Image.new("RGBA", (tw+2*pad, th+2*pad), (0, 0, 0, 0))
    txtL = Image.new("L", im.size, 0); d = ImageDraw.Draw(txtL)
    for i, l in enumerate(lines):
        lw = _tw(d, l, font, st["tracking"]); x = pad + (tw-lw)/2; y = pad + i*lh
        if st["tracking"]:
            for ch in l:
                d.text((x, y), ch, font=font, fill=255); x += d.textlength(ch, font=font) + st["tracking"]
        else: d.text((x, y), l, font=font, fill=255)
    if st["caja"] > 0:
        bb = txtL.getbbox() or (0, 0, 1, 1); py, pxx = st["caja_pad"]
        box = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(box).rounded_rectangle((bb[0]-pxx, bb[1]-py, bb[2]+pxx, bb[3]+py), radius=4, fill=hexrgb(st["caja_color"]) + (int(255*st["caja"]),))
        im = Image.alpha_composite(im, box)
    if st["sombra"] > 0:
        sh = txtL.filter(ImageFilter.GaussianBlur(st["sombra_px"]))
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v*st["sombra"])))
        im = Image.alpha_composite(im, shadow)
    col = Image.new("RGBA", im.size, hexrgb(st["color"]) + (255,)); col.putalpha(txtL)
    im = Image.alpha_composite(im, col)
    if st["rot"]: im = im.rotate(st["rot"], resample=Image.BICUBIC, expand=True)
    a = np.asarray(im).astype(np.float32)/255
    cx, cy = st["x"]*W, st["y"]*H
    x0 = int(cx - a.shape[1]/2); y0 = int(cy - a.shape[0]/2)
    if st["ancla"] == "izquierda": x0 = int(cx - pad)
    if W > H:   # lienzo horizontal: el texto que caería fuera (iba en las barras del vertical) se mete al cuadro
        m = pad - int(0.03*H)
        y0 = min(max(y0, -m), H - a.shape[0] + m); x0 = min(max(x0, -m), W - a.shape[1] + m)
    return a, x0, y0

def componer(f, a, x0, y0, alpha):
    if alpha <= 0.001: return f
    H, W = f.shape[:2]; h, w = a.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
    if xa >= xb or ya >= yb: return f
    sub = a[ya-y0:yb-y0, xa-x0:xb-x0]
    al = sub[..., 3:4]*alpha
    f[ya:yb, xa:xb] = f[ya:yb, xa:xb]*(1-al) + sub[..., :3]*al
    return f

def _env(t, t0, t1, fi, fo):
    if t < t0 or t >= t1: return 0.0
    a = 1.0
    if fi > 0: a = min(a, (t-t0)/fi)
    if fo > 0: a = min(a, (t1-t)/fo)
    return max(0.0, min(1.0, a))

def tiempos_auto(palabras, t0, t1):
    pesos = np.array([len(p)+2 for p in palabras], float); pesos /= pesos.sum()
    out, t = [], t0
    for p, w in zip(palabras, pesos):
        d = w*(t1-t0); out.append([p, t, t+d]); t += d
    return out

class Texto:
    """Prepara todos los bloques y los compone por cuadro."""
    def __init__(self, bloques, W, H, area):
        self.W, self.H, self.items = W, H, []   # item: (capa, x0, y0, t0, t1, fi, fo)
        ax, ay, aw, ah = area                   # área de imagen (para posiciones relativas)
        for b in bloques:
            st = {**DEF, **b.get("estilo", {})}
            rel = b.get("relativo_a", "area")
            def P(x, y):
                if rel == "area": return (ax + x*aw)/W, (ay + y*ah)/H
                return x, y
            m = b.get("modo", "fija"); t0, t1 = b.get("t0", 0), b.get("t1", 1e9)
            if m in ("fija", "secuencial"):
                for blk in ([b] if m == "fija" else b["bloques"]):
                    s = {**st, **blk.get("estilo", {})}; s["x"], s["y"] = P(blk.get("x", st["x"]), blk.get("y", st["y"]))
                    a, x0, y0 = capa(blk["texto"], s, W, H)
                    self.items.append((a, x0, y0, blk.get("t0", t0), blk.get("t1", t1), s["fade_in"], s["fade_out"]))
            elif m == "renglones":
                lh = st["tam"]*st["interlineado"]*unidad(W, H)
                x, y = P(st["x"], st["y"]); y_px = y*H
                for k, rg in enumerate(b["renglones"]):
                    s = {**st, **rg.get("estilo", {})}; s["x"] = x; s["y"] = (y_px + lh*(k + rg.get("aire", 0)))/H
                    if rg.get("texto"):
                        a, x0, y0 = capa(rg["texto"], s, W, H)
                        r0 = rg.get("t0", t0); self.items.append((a, x0, y0, r0, rg.get("t1", t1), 0.0 if r0 <= t0 and k == 0 else s["fade_in"], s["fade_out"]))
            elif m == "palabra":
                pals = b["texto"].split()
                tt = b["tiempos"] if isinstance(b.get("tiempos"), list) else tiempos_auto(pals, t0, t1)
                s = dict(st); s["x"], s["y"] = P(st["x"], st["y"])
                for p, a0, a1 in tt:
                    a, x0, y0 = capa(p, s, W, H)
                    self.items.append((a, x0, y0, a0, a1, min(0.1, s["fade_in"]), min(0.1, s["fade_out"])))
            elif m == "cinetico":
                # cada frase en su lugar; las palabras se suman. bloques: [{texto, t0, t1, x, y}]
                for fr in b["frases"]:
                    s = {**st, **fr.get("estilo", {})}
                    pals = fr["texto"].split(); tt = fr.get("tiempos") or tiempos_auto(pals, fr["t0"], fr["t0"] + (fr["t1"]-fr["t0"])*0.7)
                    fnt = fuente(s["fuente"], int(s["tam"]*unidad(W, H))); dr = ImageDraw.Draw(Image.new("L", (8, 8)))
                    lines = _wrap(dr, fr["texto"], fnt, s["ancho_max"]*W, s["tracking"])
                    cx, cy = P(fr.get("x", s["x"]), fr.get("y", s["y"])); lh = s["tam"]*s["interlineado"]*unidad(W, H)/H
                    k = 0
                    for li, line in enumerate(lines):
                        lw = _tw(dr, line, fnt, s["tracking"]); x = cx*W - lw/2
                        for wd in line.split(" "):
                            ww = _tw(dr, wd, fnt, s["tracking"]); s2 = dict(s)
                            s2["x"] = (x + ww/2)/W; s2["y"] = cy + (li - (len(lines)-1)/2)*lh
                            s2["rot"] = s.get("rot_aleatoria", 0)*np.sin(k*2.7)
                            a, x0, y0 = capa(wd, s2, W, H)
                            self.items.append((a, x0, y0, tt[k][1], fr["t1"], 0.0, s["fade_out"]))
                            x += ww + dr.textlength(" ", font=fnt); k += 1
            elif m == "subtitulos":
                s = dict(st); s["x"], s["y"] = P(st["x"], st.get("y", 0.86))
                for fr in b["frases"]:
                    a, x0, y0 = capa(fr["texto"], s, W, H)
                    self.items.append((a, x0, y0, fr["t0"], fr["t1"], 0.06, 0.06))
            elif m == "orbita":
                cx, cy = b.get("centro", (0.5, 0.5)); r = b.get("radio", 0.28)
                pals = b["texto"].split(); tt = b["tiempos"] if isinstance(b.get("tiempos"), list) else tiempos_auto(pals, t0, t0+(t1-t0)*0.6)
                angs = b.get("angulos") or [(-90 + i*360/len(pals)) for i in range(len(pals))]
                for (p, a0, a1), ang in zip(tt, angs):
                    s = dict(st); x = cx + r*np.cos(np.radians(ang))*(ah/aw)*0.9; y = cy + r*np.sin(np.radians(ang))
                    s["x"], s["y"] = P(x, y); a, x0, y0 = capa(p, s, W, H)
                    self.items.append((a, x0, y0, a0, t1, s["fade_in"], s["fade_out"]))
            elif m == "tecleo":
                s = dict(st); s["x"], s["y"] = P(st["x"], st["y"]); txt = b["texto"]
                cps = b.get("letras_por_seg", 15); n = len(txt)
                for i in range(1, n+1):
                    a0 = t0 + (i-1)/cps; a1 = t0 + i/cps if i < n else t1
                    vis = txt[:i] + (" \\" if (i < n and b.get("barra", True)) else "")
                    a, x0, y0 = capa(vis, s, W, H)
                    self.items.append((a, x0, y0, a0, a1, 0.0, s["fade_out"] if i == n else 0.0))
        self.cajas = [(x0, y0, x0+a.shape[1], y0+a.shape[0], t0, t1) for a, x0, y0, t0, t1, _, _ in self.items]
    def aplicar(self, f, t):
        for a, x0, y0, t0, t1, fi, fo in self.items:
            if t0 <= t < t1: f = componer(f, a, x0, y0, _env(t, t0, t1, fi, fo))
        return f
