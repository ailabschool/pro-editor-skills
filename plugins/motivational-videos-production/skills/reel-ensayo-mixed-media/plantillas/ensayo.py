#!/usr/bin/env python3
"""Motor del formato «ensayo mixed media»: voz en off + texto palabra por palabra que cambia de layout en
cada frase + insertos de imagen (tarjeta inclinada, recorte circular, sticker, tarjeta-estampilla, columna,
pop-art) + scanlines VHS. Python + Pillow + numpy + ffmpeg.

Uso:
  python ensayo.py proyecto.json -o mudo.mp4            # render (sin audio)
  python ensayo.py proyecto.json --cuadro 7.9 -o p.png  # un cuadro suelto para revisar
  python ensayo.py proyecto.json --escala 0.5 ...       # previa más rápida
  python ensayo.py proyecto.json --marcas marcas.json   # sólo escribe tiempos de claves y escenas (para el sonido)
  python ensayo.py proyecto.json --formato 16:9 ...     # cambia el formato del lienzo sin tocar el JSON
  python ensayo.py proyecto.json --hoja hoja.jpg        # un cuadro por escena (el momento en que ya se leyó todo)

Los insertos y los fondos pueden ser foto o video (.mp4, .mov, .webm): el clip corre mientras dura la escena, desde el
segundo que diga "desde". Una escena puede traer "h": {…} y "v": {…} con lo que cambia en horizontal y en vertical.

Formatos ("lienzo": {"formato"} o --formato): 4:3_en_9:16 (1080x1920, escenario 4:3 con barras arriba y abajo),
9:16 (1080x1920 nativo), 4:3 (1440x1080), 16:9 (1920x1080 nativo: los layouts horizontales a todo el cuadro) y
4:3_en_16:9 (1920x1080 con el escenario 4:3 centrado y barras a los lados).

El esquema del JSON está en ../referencias/esquema.md. Todas las rutas son relativas al proyecto.
Ideas tomadas del motor de reel-texto-es-la-imagen (alineado con words.json, maqueta fija con la frase
completa), reescritas aquí para que esta skill no dependa de aquella.
"""
import argparse, glob, json, math, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(AQUI, "..", "assets", "fonts")
ALIAS = {
    "base": "BricolageGrotesque-Bold.ttf",          # texto chico y mediano
    "clave": "BarlowCondensed-ExtraBold.ttf",       # palabra clave
    "clave_it": "BarlowCondensed-ExtraBoldItalic.ttf",
    "impacto": "Anton-Regular.ttf",                  # números y remates enormes
    "script": "PlayfairDisplay-SemiBoldItalic.ttf",  # nombre de producto en lámina de marca
    "serif": "CormorantGaramond-Medium.ttf",         # serif de libro para el escalonado (F2-03)
    "serif_it": "CormorantGaramond-MediumItalic.ttf",
    "gotica": "UnifrakturMaguntia-Book.ttf",          # palabra clave del preset vertical (F9-02/03)
    "mono": "CourierPrime-Regular.ttf",               # subtítulo máquina de escribir
}
PALETA = {"negro": "#080808", "blanco": "#F7F8FB", "amarillo": "#F5D157", "rojo": "#D22024", "rojo_claro": "#FA4244",
          "papel": "#F8F8F8", "crema": "#E8E0B0", "azul": "#0848E8", "azul_vhs": "#1828D8", "rojo_papel": "#E82828",
          "mostaza": "#D9A21B", "verde": "#2E6B4A", "regla": "#4A4230", "dorado": "#C9A24A", "tinta": "#141414",
          "crema_txt": "#F8F8D8"}


# ---------------------------------------------------------------- utilidades
def col(c, pal):
    if c is None:
        return None
    if isinstance(c, (list, tuple)):
        return tuple(c)
    c = pal.get(c, c)
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + ((int(c[6:8], 16),) if len(c) == 8 else (255,))


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(ch for ch in w if unicodedata.category(ch) != "Mn"))


def ease_out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


class Fuentes:
    def __init__(self, extra, base_dir):
        self.rutas = {k: os.path.join(FONTS, v) for k, v in ALIAS.items()}
        for k, v in (extra or {}).items():
            self.rutas[k] = os.path.join(base_dir, v)
        self.cache = {}

    def get(self, alias, px):
        px = max(6, int(px))
        k = (alias, px)
        if k not in self.cache:
            ruta = self.rutas.get(alias, alias)
            self.cache[k] = ImageFont.truetype(ruta, px)
        return self.cache[k]


VIDEO = (".mp4", ".mov", ".m4v", ".webm")


class Videos:
    """Lee cada clip en orden con ffmpeg, ya escalado y recortado; no guarda más que el último cuadro (poca memoria)."""

    def __init__(self, fps, look):
        self.fps = fps; self.look = look; self.ab = {}

    def cuadro(self, ruta, w, h, foco, zoom, t, look=None, vel=1.0, borrar=None):
        k = (ruta, w, h, tuple(foco), zoom, look, vel)
        n = int(round(t * self.fps))
        a = self.ab.get(k)
        if a is None or n < a["n"] or n > a["n"] + 45:
            if a:
                a["p"].kill(); a["p"].wait()
            if len(self.ab) > 3:                         # solo quedan abiertos los clips que se están usando
                v = min(self.ab, key=lambda q: self.ab[q]["uso"]); self.ab[v]["p"].kill(); self.ab[v]["p"].wait(); del self.ab[v]
            W2, H2 = int(math.ceil(w * zoom / 2) * 2), int(math.ceil(h * zoom / 2) * 2)
            vf = ("delogo=" + ":".join(map(str, borrar)) + "," if borrar else "") + (f"setpts=PTS/{vel}," if vel != 1 else "") + (f"fps={self.fps},scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=bicubic,"
                  + (f"{look or self.look}," if (look or self.look) else "") + f"format=rgba,crop={w}:{h}:(iw-{w})*{foco[0]}:(ih-{h})*{foco[1]}")
            pr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "fatal", "-threads", "1", "-ss", f"{n / self.fps * vel:.4f}", "-i", ruta, "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE, bufsize=w * h * 4)
            a = self.ab[k] = {"p": pr, "n": n - 1, "im": None}
        a["uso"] = self.reloj = getattr(self, "reloj", 0) + 1
        while a["n"] < n:
            b = a["p"].stdout.read(w * h * 4)
            if len(b) < w * h * 4:                       # se acabó el clip: se queda en su último cuadro
                a["n"] = n; break
            a["im"] = b; a["n"] += 1
        if a["im"] is None:
            raise SystemExit(f"no pude leer {ruta} en el segundo {t:.2f}")
        return Image.frombytes("RGBA", (w, h), a["im"])


class Imagenes:
    estricto = True

    def __init__(self, base, fps=30, look=None):
        self.base = base; self.cache = {}; self.V = Videos(fps, look); self.t = 0.0; self.e = {}

    def lista(self, spec):
        if spec is None:
            return []
        if isinstance(spec, str):
            p = os.path.join(self.base, spec)
            if any(ch in spec for ch in "*?["):
                return sorted(glob.glob(p)) or [p.replace("*", "1").replace("?", "1")]
            return [p]
        out = []
        for s in spec:
            out += self.lista(s)
        return out

    def abrir(self, ruta):
        if ruta not in self.cache:
            if os.path.exists(ruta):
                self.cache[ruta] = Image.open(ruta).convert("RGBA")
            else:   # marcador visible para maquetar antes de tener el material
                if self.estricto:
                    raise SystemExit(f"Falta el material {os.path.relpath(ruta, self.base)}.\n  Tráelo con: python3 {os.path.relpath(os.path.join(AQUI, '..', 'scripts', 'material.py'))} {os.path.relpath(self.base)}\n"
                                     "  o pon ahí un clip o una foto tuya con ese nombre. Para maquetar sin material: --borrador")
                print(f"  ! falta {os.path.relpath(ruta, self.base)}: uso un marcador", file=sys.stderr)
                h = sum(os.path.basename(ruta).encode()) * 37 % 360
                im = Image.new("RGBA", (900, 1100), (0, 0, 0, 255))
                a = np.linspace(0, 1, 1100)[:, None, None]
                c1 = np.array(ImageOps.colorize(Image.new("L", (1, 1), 90), (40, 40, 60), (200, 120, 90)).getpixel((0, 0)), np.float32)
                g = (np.roll(np.array([70, 110, 160], np.float32), h % 3)[None, None, :] * (1 - a) + c1[None, None, :] * a)
                im = Image.fromarray(np.repeat(g, 900, 1).astype(np.uint8), "RGB").convert("RGBA")
                d = ImageDraw.Draw(im)
                d.line([(0, 0), (900, 1100)], fill=(255, 255, 255, 120), width=6); d.line([(900, 0), (0, 1100)], fill=(255, 255, 255, 120), width=6)
                d.text((450, 550), os.path.basename(ruta), font=ImageFont.truetype(os.path.join(FONTS, ALIAS["base"]), 54), fill=(255, 255, 255, 255), anchor="mm")
                self.cache[ruta] = im
        return self.cache[ruta]

    def cubrir(self, ruta, w, h, foco=(0.5, 0.5), zoom=1.0, filtro=None):
        if ruta.lower().endswith(VIDEO) and os.path.exists(ruta):
            e = self.e; d = e.get("desde", 0); n = os.path.splitext(os.path.basename(ruta))[0]
            d = d.get(n, 0) if isinstance(d, dict) else d
            f = e.get("foco_de", {}).get(n, foco)
            return filtrar(self.V.cuadro(ruta, w, h, f, e.get("acercar", 1.0), d + self.t * e.get("vel", 1.0), e.get("look"), 1.0, e.get("borrar", {}).get(n)), filtro)
        zoom *= self.e.get("acercar", 1.0)
        k = (ruta, w, h, tuple(foco), round(zoom, 3), json.dumps(filtro, sort_keys=True))
        if k in self.cache:
            return self.cache[k]
        im = self.abrir(ruta)
        s = max(w / im.width, h / im.height) * zoom
        nw, nh = max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))
        r = im.resize((nw, nh), Image.LANCZOS)
        x = int((nw - w) * foco[0]); y = int((nh - h) * foco[1])
        r = filtrar(r.crop((x, y, x + w, y + h)), filtro)
        if len(self.cache) > 400:
            self.cache.clear()
        self.cache[k] = r
        return r

    def contener(self, ruta, w, h, filtro=None):
        k = ("c", ruta, w, h, json.dumps(filtro, sort_keys=True))
        if k not in self.cache:
            im = self.abrir(ruta).copy(); im.thumbnail((w, h), Image.LANCZOS)
            self.cache[k] = filtrar(im, filtro)
        return self.cache[k]


def filtrar(im, f):
    if not f:
        return im
    a = im.getchannel("A")
    rgb = im.convert("RGB")
    if f.get("bn"):
        rgb = ImageOps.grayscale(rgb).convert("RGB")
    if f.get("contraste"):
        from PIL import ImageEnhance
        rgb = ImageEnhance.Contrast(rgb).enhance(f["contraste"])
    if f.get("posterizar"):
        rgb = ImageOps.posterize(rgb, int(f["posterizar"]))
    if f.get("duotono"):
        c1, c2 = f["duotono"]
        rgb = ImageOps.colorize(ImageOps.grayscale(rgb), c1, c2)
    if f.get("tinte"):
        t = Image.new("RGB", rgb.size, f["tinte"])
        rgb = Image.blend(rgb, ImageChops.multiply(rgb, t), f.get("tinte_fuerza", 0.6))
    out = rgb.convert("RGBA"); out.putalpha(a)
    return out


def popart(im, fase):
    """Posteriza a 4 tonos y les asigna una paleta pop que rota con `fase` (entero)."""
    pals = [["#14102A", "#E8217A", "#F7E43A", "#2AD1E6"], ["#101A2A", "#F7E43A", "#2AD16A", "#E8217A"],
            ["#1A1010", "#2AD1E6", "#E8217A", "#F79A1A"], ["#0E1A12", "#F79A1A", "#7A3AF0", "#F7E43A"]]
    p = pals[fase % len(pals)]
    g = np.asarray(ImageOps.grayscale(im.convert("RGB")), np.float32)
    q = np.clip((g / 256 * 4).astype(int), 0, 3)
    lut = np.array([col(c, {})[:3] for c in p], np.uint8)
    out = Image.fromarray(lut[q], "RGB").convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


# ---------------------------------------------------------------- texto
ESTILOS = {  # {g}palabra = serif de libro en minúscula (mezcla serif + grotesca del escalonado), {s} = grotesca
    "g": {"fuente": "serif", "mayus": False, "escala": 1.25},
    "gi": {"fuente": "serif_it", "mayus": False, "escala": 1.25},
    "s": {"fuente": "base", "mayus": True, "escala": 1.0},
    "c": {"fuente": "clave", "mayus": True, "escala": 1.3},
}

def parse_texto(txt):
    """'A B / C *CLAVE DOS* | D' -> grupos[lineas[tokens{w, clave, acento}]].  | separa grupos, / renglones.
    *…* = palabra(s) clave; _…_ = acento (mismo tamaño, color de acento e itálica)."""
    grupos = []
    for g in (txt or "").split("|"):
        lineas = []; modo = None          # una clave puede seguir en el renglón siguiente (*ESTRE- / LLAS*)
        for ln in g.split("/"):
            toks = []
            for w in ln.split():
                estilo = None
                mm = re.match(r"^\{(\w+)\}(.*)$", w)
                if mm:
                    estilo, w = mm.group(1), mm.group(2)
                if modo is None and w.startswith("*"):
                    modo = "clave"; w = w[1:]
                elif modo is None and w.startswith("_"):
                    modo = "acento"; w = w[1:]
                cierre = (modo == "clave" and w.endswith("*")) or (modo == "acento" and w.endswith("_"))
                if cierre:
                    w = w[:-1]
                toks.append({"w": w, "clave": modo == "clave", "acento": modo == "acento", "estilo": estilo})
                if cierre:
                    modo = None
            if toks:
                lineas.append(toks)
        if lineas:
            grupos.append(lineas)
    return grupos


class Maqueta:
    """Mide y coloca un grupo de renglones una sola vez; luego dibuja sólo las palabras ya aparecidas."""

    def __init__(self, lineas, F, est, S):
        self.lineas = lineas; self.F = F; self.est = est; self.S = S
        self.items = []
        y = 0; ancho = 0
        for ln in lineas:
            fila = []; x = 0; asc_max = 0; desc_max = 0
            for tk in ln:
                st = self.estilo(tk)
                f = F.get(st["fuente"], st["tam"] * S)
                txt = tk["w"].upper() if st["mayus"] else tk["w"]
                bb = f.getbbox(txt, anchor="ls")
                asc, desc = -bb[1], bb[3]
                w = f.getlength(txt)
                fila.append({"tk": tk, "st": st, "f": f, "txt": txt, "x": x, "w": w, "asc": asc, "desc": desc})
                x += w + st["tam"] * S * est.get("espacio", 0.24)
                asc_max = max(asc_max, asc); desc_max = max(desc_max, desc)
            x -= fila[-1]["st"]["tam"] * S * est.get("espacio", 0.24)
            base = y + asc_max
            for it in fila:
                it["y"] = base
            self.items.append({"fila": fila, "w": x, "top": y, "base": base})
            y = base + desc_max + est.get("interlineado", 0.22) * S * est["tam"]
            ancho = max(ancho, x)
        self.w = ancho; self.h = y - est.get("interlineado", 0.22) * S * est["tam"]

    def estilo(self, tk):
        e = self.est
        if tk["clave"]:
            c = e["clave"]
            return {"fuente": c.get("fuente", "clave"), "tam": c.get("tam", 0.16), "color": c.get("color", "amarillo"), "mayus": c.get("mayus", c.get("fuente") not in ("gotica", "serif", "serif_it", "script"))}
        if tk["acento"]:
            a = e.get("acento", {})
            return {"fuente": a.get("fuente", "clave_it"), "tam": a.get("tam", e["tam"] * 1.05), "color": a.get("color", "rojo"), "mayus": True}
        d = {"fuente": e.get("fuente", "base"), "tam": e["tam"], "color": e.get("color", "blanco"), "mayus": e.get("mayus", True)}
        if tk.get("estilo"):
            est = dict(ESTILOS.get(tk["estilo"], {})); est.update(e.get("estilos", {}).get(tk["estilo"], {}))
            if "escala" in est:
                d["tam"] = e["tam"] * est.pop("escala")
            d.update(est)
        return d

    def colocar(self, x, y, alinear="izq", vertical="arriba"):
        """(x, y) = punto de anclaje en px del escenario."""
        y0 = y - (self.h if vertical == "abajo" else self.h / 2 if vertical == "centro" else 0)
        for ln in self.items:
            dx = {"izq": 0, "der": -ln["w"], "centro": -ln["w"] / 2}.get(alinear, 0)
            bx = x + dx
            if alinear == "escalon":   # cada renglón se corre a la derecha (F2-03); el bloque queda centrado en x
                k = self.items.index(ln)
                paso = self.est.get("paso_escalon", 0.05) * self.S
                bx = x - (self.w + paso * (len(self.items) - 1)) / 2 + k * paso
            for it in ln["fila"]:
                it["X"] = bx + it["x"]; it["Y"] = y0 + it["y"]
        self.x0 = x - (self.w if alinear == "der" else self.w / 2 if alinear == "centro" else 0); self.y0 = y0
        return self

    def tokens(self):
        for ln in self.items:
            for it in ln["fila"]:
                yield it

    def caja_claves(self):
        cs = [it for it in self.tokens() if it["tk"]["clave"]]
        if not cs:
            return None
        return (min(i["X"] for i in cs), min(i["Y"] - i["asc"] for i in cs), max(i["X"] + i["w"] for i in cs), max(i["Y"] + i["desc"] for i in cs))


def letra_tinta(it, c, fuerza, S):
    """La palabra como salida de imprenta: orilla un poco comida, esquinas suaves y motas dentro de la letra."""
    k = (tuple(c), fuerza)
    if it.get("_tk") != k:
        x0, y0, x1, y1 = it["f"].getbbox(it["txt"], anchor="ls"); m = max(4, int(S * 0.006)); w, h = int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m
        a = Image.new("L", (w, h), 0); ImageDraw.Draw(a).text((m - x0, m - y0), it["txt"], font=it["f"], fill=255, anchor="ls")
        rng = np.random.default_rng(sum(it["txt"].encode()) * 7 + w)
        def ruido(paso):
            n = rng.normal(0, 1, (int(h / paso) + 3, int(w / paso) + 3)).astype(np.float32)
            return np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
        b = np.asarray(a.filter(ImageFilter.GaussianBlur(S * 0.0021)), np.float32) / 255
        b = np.clip((b + fuerza * (0.10 * ruido(S * 0.006) + 0.05 * ruido(S * 0.0025)) - 0.5) * 4.5 + 0.5, 0, 1)      # orilla irregular
        mota = np.clip((ruido(S * 0.0028) + 0.5 * ruido(S * 0.02) - 1.75) * 1.4, 0, 1)                                    # poros sin tinta
        b *= 1 - np.clip(fuerza * 0.6 * mota, 0, 0.75)
        im = Image.new("RGBA", (w, h), tuple(c[:3]) + (0,)); im.putalpha(Image.fromarray((b * 255).astype(np.uint8))); it["_t"] = (im, x0 - m, y0 - m); it["_tk"] = k
    return it["_t"]


def dibujar_texto(img, maq, t, pal, sombra=False):
    d = ImageDraw.Draw(img)
    cic = maq.est["clave"].get("ciclo")   # {"variantes": [alias…], "paso": 0.27, "vueltas": 1}
    for it in maq.tokens():
        if t < it.get("t", 0):
            continue
        c = col(it["st"]["color"], pal)
        if cic and it["tk"]["clave"]:
            vs = cic["variantes"]; k = int((t - it["t"]) / cic.get("paso", 0.27))
            alias = vs[k % len(vs)] if k < len(vs) * cic.get("vueltas", 1) else vs[cic.get("parar_en", -1)]
            f = maq.F.get(alias, it["st"]["tam"] * maq.S * (1.15 if "serif" in alias else 1.0))
            txt = it["txt"] if "serif" not in alias else it["tk"]["w"].lower()
            d.text((it["X"] + it["w"] / 2, it["Y"]), txt, font=f, fill=c, anchor="ms")
            continue
        if sombra:
            d.text((it["X"] + 3, it["Y"] + 4), it["txt"], font=it["f"], fill=(0, 0, 0, 140), anchor="ls")
        if maq.est.get("tinta"):
            im, dx, dy = letra_tinta(it, c, maq.est["tinta"], maq.S); img.alpha_composite(im, (max(0, int(it["X"] + dx)), max(0, int(it["Y"] + dy)))); continue
        d.text((it["X"], it["Y"]), it["txt"], font=it["f"], fill=c, anchor="ls")


def chispa(img, cx, cy, r, color=(255, 255, 255, 255)):
    d = ImageDraw.Draw(img)
    k = 0.22
    pts = [(cx, cy - r), (cx + r * k, cy - r * k), (cx + r, cy), (cx + r * k, cy + r * k), (cx, cy + r), (cx - r * k, cy + r * k), (cx - r, cy), (cx - r * k, cy - r * k)]
    d.polygon(pts, fill=color)


def estallido(img, cx, cy, r, puntas=12, color=(226, 35, 26, 255), semilla=1):
    rng = np.random.default_rng(semilla)
    pts = []
    for i in range(puntas * 2):
        a = math.pi * i / puntas
        rr = r * (1 if i % 2 == 0 else 0.48) * rng.uniform(0.85, 1.15)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    ImageDraw.Draw(img).polygon(pts, fill=color)


# ---------------------------------------------------------------- fondos y efectos
def textura_papel(w, h, color, semilla=1, fuerza=10):
    rng = np.random.default_rng(semilla)
    base = np.array(color[:3], np.float32)[None, None, :]
    n = rng.normal(0, 1, (h // 4 + 1, w // 4 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n + 3) * 40).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 40 - 3
    fino = rng.normal(0, 1, (h, w)).astype(np.float32) * 0.5
    a = base + (n * fuerza * 0.5 + fino * fuerza * 0.4)[:, :, None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


def capa_scanlines(w, h, periodo, grosor, opacidad, color=(255, 255, 255)):
    a = np.zeros((h * 2, w), np.uint8)
    p = max(3, periodo)
    for y in range(0, h * 2, p):
        for k in range(grosor):
            if y + k < h * 2:
                a[y + k, :] = int(255 * opacidad * (1 - abs(k - grosor / 2) / (grosor / 2 + 1)))
    im = Image.new("RGBA", (w, h * 2), color + (0,))
    im.putalpha(Image.fromarray(a))
    return im


def bandas_vhs(img, t, pal):
    w, h = img.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k in range(3):
        y = int(((t * (0.15 + 0.07 * k) + k * 0.31) % 1.0) * h)
        d.rectangle([0, y, w, y + int(h * 0.05)], fill=(255, 255, 255, 22))
    d.rectangle([0, int(h * 0.9), w, int(h * 0.9) + 2], fill=(255, 255, 255, 60))
    img.alpha_composite(ov)


def iris(img, fondo_prev, t_rel, dur, aro):
    """Abre la escena con un círculo que crece desde el centro."""
    if t_rel >= dur:
        return img
    w, h = img.size
    r = (0.42 + 0.58 * ease_out(t_rel / dur)) * math.hypot(w, h) / 2   # ya abierto en el cuadro 0: sirve de miniatura
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=255)
    out = Image.composite(img, fondo_prev, m)
    ImageDraw.Draw(out).ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], outline=aro, width=max(3, w // 200))
    return out


def barrido(img, t_rel, dur, color):
    """Un paralelogramo de color cruza el escenario; a mitad de camino tapa todo y descubre la escena nueva."""
    if t_rel >= dur:
        return img
    w, h = img.size
    x = -w * 0.3 + (w * 1.6) * ease_out(t_rel / dur)
    sk = h * 0.25
    d = ImageDraw.Draw(img)
    d.polygon([(x - w * 0.5, 0), (x + sk, 0), (x, h), (x - w * 0.5 - sk, h)], fill=color)
    return img


# ---------------------------------------------------------------- insertos
def tarjeta(img, im_src, cx, cy, w, h, giro, respaldo, borde=None, sombra=True):
    w, h = int(w), int(h)
    lien = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    if respaldo:
        r = Image.new("RGBA", (w, h), respaldo).rotate(giro * -0.5 + 3, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(r, (int(cx - r.width / 2 + w * 0.05), int(cy - r.height / 2 + h * 0.035)))
    c = Image.new("RGBA", (w, h), (240, 238, 232, 255))
    m = int(min(w, h) * 0.035)
    c.paste(im_src.resize((w - 2 * m, h - 2 * m), Image.LANCZOS) if im_src.size != (w - 2 * m, h - 2 * m) else im_src, (m, m))
    if borde:
        ImageDraw.Draw(c).rectangle([0, 0, w - 1, h - 1], outline=borde, width=max(3, m // 2))
    r = c.rotate(giro, expand=True, resample=Image.BICUBIC)
    if sombra:
        s = Image.new("RGBA", r.size, (0, 0, 0, 0)); s.putalpha(r.getchannel("A").point(lambda v: v * 0.45))
        s = s.filter(ImageFilter.GaussianBlur(10))
        img.alpha_composite(s, (int(cx - r.width / 2 + 8), int(cy - r.height / 2 + 12)))
    img.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def circulo(img, im_src, cx, cy, d, aro, ancho_aro):
    d = int(d)
    m = Image.new("L", (d * 2, d * 2), 0)
    ImageDraw.Draw(m).ellipse([0, 0, d * 2 - 1, d * 2 - 1], fill=255)
    m = m.resize((d, d), Image.LANCZOS)
    c = im_src.copy(); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    img.alpha_composite(c, (int(cx - d / 2), int(cy - d / 2)))
    if aro:
        ImageDraw.Draw(img).ellipse([cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2], outline=aro, width=ancho_aro)


_rayos = {}


def rayos(w, h, color):
    """Bloque de color con rayos tenues desde abajo y grano de papel."""
    k = (w, h, tuple(color))
    if k not in _rayos:
        im = textura_papel(w, h, color, 5, 8); ov = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); R = w + h
        for i in range(0, 48, 2):
            a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48
            d.polygon([(w / 2, h * 0.62), (w / 2 + R * math.cos(a), h * 0.62 + R * math.sin(a)), (w / 2 + R * math.cos(b), h * 0.62 + R * math.sin(b))], fill=(255, 240, 200, 22))
        im.alpha_composite(ov); _rayos[k] = im
    return _rayos[k]


def mascara_rasgada(w, h, semilla, margen=0.06):
    rng = np.random.default_rng(semilla)
    pts = []
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        rx = 0.5 - margen * rng.uniform(0.2, 1.4); ry = 0.5 - margen * rng.uniform(0.2, 1.4)
        ca, sa = math.cos(a), math.sin(a)
        k = 1 / max(abs(ca), abs(sa))  # cuadrado con borde irregular
        pts.append((w * (0.5 + rx * ca * k), h * (0.5 + ry * sa * k)))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def sticker(img, im_src, cx, cy, w, h, semilla, borde_px, giro=0):
    w, h = int(w), int(h)
    m = mascara_rasgada(w, h, semilla)
    grande = m.filter(ImageFilter.MaxFilter(borde_px * 2 + 1)) if borde_px > 0 else m
    lien = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    blanco = Image.new("RGBA", (w, h), (250, 248, 240, 255)); blanco.putalpha(grande)
    lien.alpha_composite(blanco)
    c = im_src.resize((w, h), Image.LANCZOS); c.putalpha(ImageChops.multiply(c.getchannel("A"), m))
    lien.alpha_composite(c)
    r = lien.rotate(giro, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def estampilla(img, im_src, x, y, w, h, color, diente):
    w, h = int(w), int(h)
    c = Image.new("RGBA", (w, h), color)
    d = ImageDraw.Draw(c)
    # dientes: círculos transparentes en el borde
    m = Image.new("L", (w, h), 255); dm = ImageDraw.Draw(m)
    paso = diente * 2.2
    for xx in np.arange(paso / 2, w, paso):
        dm.ellipse([xx - diente / 2, -diente / 2, xx + diente / 2, diente / 2], fill=0)
        dm.ellipse([xx - diente / 2, h - diente / 2, xx + diente / 2, h + diente / 2], fill=0)
    for yy in np.arange(paso / 2, h, paso):
        dm.ellipse([-diente / 2, yy - diente / 2, diente / 2, yy + diente / 2], fill=0)
        dm.ellipse([w - diente / 2, yy - diente / 2, w + diente / 2, yy + diente / 2], fill=0)
    mg = int(diente * 1.3)
    c.paste(im_src.resize((w - 2 * mg, h - 2 * mg), Image.LANCZOS), (mg, mg))
    c.putalpha(m)
    img.alpha_composite(c, (int(x), int(y)))


# ---------------------------------------------------------------- motor
class Motor:
    def __init__(self, proy, base, escala=1.0, formato=None):
        self.P = proy; self.base = base
        L = proy["lienzo"]
        self.fps = L.get("fps", 30)
        self.formato = L.get("formato", "4:3_en_9:16")
        if formato:  # --formato manda sobre el JSON (y sobre su w/h, que eran del formato anterior)
            self.formato = formato; L = {k: v for k, v in L.items() if k not in ("w", "h")}
        W, H = L.get("w", 1080), L.get("h", 1920)
        if self.formato == "4:3":
            W, H = L.get("w", 1440), L.get("h", 1080)
        if self.formato in ("16:9", "4:3_en_16:9"):
            W, H = L.get("w", 1920), L.get("h", 1080)
        self.W, self.H = int(W * escala), int(H * escala)
        if self.formato == "4:3_en_9:16":
            sw = self.W; sh = int(round(sw * 3 / 4 / 2)) * 2
            self.stage = (0, (self.H - sh) // 2, sw, sh)
        elif self.formato == "4:3_en_16:9":  # escenario 4:3 a todo el alto, barras a los lados
            sh = self.H; sw = int(round(sh * 4 / 3 / 2)) * 2
            self.stage = ((self.W - sw) // 2, 0, sw, sh)
        else:
            self.stage = (0, 0, self.W, self.H)
        self.SW, self.SH = self.stage[2], self.stage[3]
        self.S = min(self.SW, self.SH)
        self.vertical = self.SH > self.SW * 1.2
        self.pal = dict(PALETA); self.pal.update(proy.get("paleta", {}))
        self.F = Fuentes(proy.get("fuentes"), base)
        self.I = Imagenes(base, self.fps, proy.get("look_video"))
        self.dur = L.get("dur")
        v = proy.get("vhs", {})
        self.vhs = {"scanlines": v.get("scanlines", 0.16), "periodo": v.get("periodo", 0.021), "grosor": v.get("grosor", 0.0032),
                    "jitter": v.get("jitter", 0.04), "grano": v.get("grano", 0.02), "deriva": v.get("deriva", 1.0)}
        self.scan = capa_scanlines(self.SW, self.SH, int(self.vhs["periodo"] * self.SH), max(2, int(self.vhs["grosor"] * self.SH)), self.vhs["scanlines"])
        self.escenas = []
        for e in proy["escenas"]:            # "h"/"v": lo que cambia en cada formato
            q = {k: v for k, v in e.items() if k not in ("h", "v")}; q.update(e.get("v" if self.vertical else "h", {})); self.escenas.append(q)
        self.words = self.cargar_words()
        self.preparar()

    # ---- palabras y tiempos
    def cargar_words(self):
        w = self.P.get("words")
        if not w:
            return []
        d = json.load(open(os.path.join(self.base, w)))
        return [{"n": norm(x.get("w", x.get("word", ""))), "s": x.get("start", x.get("s")), "e": x.get("end", x.get("e"))} for x in d["words"]]

    def preparar(self):
        """Alinea cada palabra en pantalla con words.json y, si una escena no trae inicio/fin, los calcula:
        la escena empieza `pre` s antes de su primera palabra y termina donde empieza la siguiente."""
        ptr = 0
        adelanto = self.P.get("adelanto", 0.0)
        pre = self.P.get("pre_escena", 0.08)
        for i, e in enumerate(self.escenas):
            e["_i"] = i
            e["_grupos"] = parse_texto(e.get("texto", ""))
            e["_toks"] = [tk for g in e["_grupos"] for ln in g for tk in ln]
            for tk in e["_toks"]:
                tk["t"] = None
            if self.words and not e.get("sin_voz"):
                for tk in e["_toks"]:
                    n = norm(tk["w"])
                    for k in range(ptr, min(ptr + 5, len(self.words))):
                        wn = self.words[k]["n"]
                        if wn == n or (n and len(wn) > 2 and (wn.startswith(n) or n.startswith(wn))):
                            tk["t"] = self.words[k]["s"] - adelanto; ptr = k + 1; break
        # tiempos de escena
        for i, e in enumerate(self.escenas):
            if "inicio" not in e:
                ts = [tk["t"] for tk in e["_toks"] if tk["t"] is not None]
                if i == 0:
                    e["inicio"] = 0.0
                elif ts:
                    e["inicio"] = round(max(self.escenas[i - 1]["inicio"] + 0.2, min(ts) - pre), 3)
                else:   # escena sin voz (tarjeta final): arranca `cola` s después de la última palabra de la anterior
                    prev = self.escenas[i - 1]
                    tp = [tk["t"] for tk in prev["_toks"] if tk["t"] is not None]
                    e["inicio"] = prev.get("fin") or (round(max(tp) + e.get("cola", 0.7), 3) if tp else prev["inicio"] + 1.0)
        for i, e in enumerate(self.escenas):
            if "fin" not in e:
                if i + 1 < len(self.escenas):
                    e["fin"] = self.escenas[i + 1]["inicio"]
                else:
                    e["fin"] = e["inicio"] + e.get("dur", 3.0)
            if i + 1 < len(self.escenas) and "inicio" in self.escenas[i + 1] and e.get("sin_voz") and e.get("dur"):
                pass
        if self.P["lienzo"].get("dur") in (None, "auto"):
            self.dur = self.escenas[-1]["fin"]
        for e in self.escenas:
            toks = e["_toks"]
            if self.words and not e.get("sin_voz"):
                for j, tk in enumerate(toks):
                    if tk["t"] is None:
                        prev = next((toks[q]["t"] for q in range(j - 1, -1, -1) if toks[q]["t"] is not None), e["inicio"])
                        nxt = next((toks[q]["t"] for q in range(j + 1, len(toks)) if toks[q]["t"] is not None), e["fin"] - 0.3)
                        tk["t"] = prev + (nxt - prev) * 0.5
                    tk["t"] = max(e["inicio"], tk["t"])
            else:
                a = e.get("aparicion", {})
                if a.get("modo") == "todo" or e.get("sin_voz"):
                    for tk in toks:
                        tk["t"] = e["inicio"] + a.get("desde", 0)
                else:
                    t0 = e["inicio"] + a.get("desde", 0.08)
                    paso = a.get("intervalo", max(0.12, (e["fin"] - 0.35 - t0) / max(1, len(toks))))
                    for j, tk in enumerate(toks):
                        tk["t"] = t0 + j * paso
            e["_t_clave"] = min([tk["t"] for tk in toks if tk["clave"]], default=None)

    def marcas(self):
        return {"dur": self.dur, "escenas": [{"inicio": e["inicio"], "fin": e["fin"], "layout": e.get("layout"), "entrada": e.get("entrada", "corte")} for e in self.escenas],
                "claves": [round(e["_t_clave"], 3) for e in self.escenas if e["_t_clave"] is not None],
                "palabras": [round(tk["t"], 3) for e in self.escenas for g in e["_grupos"] for ln in g for tk in ln]}

    # ---- estilos
    def est(self, e, tam=0.085, color=None, clave=None, **kw):
        oscuro = self.es_oscuro(e)
        c = e.get("color_texto") or color or ("blanco" if oscuro else "tinta")
        cl = {"tam": 0.16, "color": "amarillo" if oscuro else "rojo", "fuente": e.get("fuente_clave", "clave" if oscuro else "clave_it")}
        cl.update(clave or {})
        fc = self.P.get("fuente_clave")        # una sola familia en toda la pieza: "base" va más ancha, así que baja de tamaño
        if fc and "fuente" not in (clave or {}):
            cl["fuente"] = fc; cl["tam"] *= 0.76 if fc == "base" else 1
        cl.update(e.get("clave", {}))
        d = {"tam": e.get("tam_texto", tam), "color": c, "clave": cl, "acento": {"color": "rojo_claro" if oscuro else "rojo", "tam": e.get("tam_texto", tam) * 1.1, "fuente": fc or "clave_it"}}
        d["tinta"] = self.P.get("tinta", 0)
        d.update(kw)
        return d

    def es_oscuro(self, e):
        f = e.get("fondo", {"tipo": "color", "color": "negro"})
        if f.get("tipo") == "imagen":
            return True
        c = col(f.get("color", "negro"), self.pal)
        return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) < 140

    def maq(self, e, gi, est):
        g = e["_grupos"]
        if gi >= len(g):
            return None
        key = (gi, json.dumps(est, sort_keys=True))
        cache = e.setdefault("_mcache", {})
        if key not in cache:
            m = Maqueta(g[gi], self.F, est, self.S * (self.P.get("escala_texto", {}).get("v" if self.vertical else "h", 1.0)))
            for it in m.tokens():
                it["t"] = it["tk"]["t"]
            cache[key] = m
        return cache[key]

    # ---- fondos
    def fondo(self, e, t):
        f = e.get("fondo", {"tipo": "color", "color": "negro"})
        W, H = self.SW, self.SH
        if f.get("tipo") == "papel":
            k = ("papel", e["_i"])
            if k not in self.I.cache:
                self.I.cache[k] = textura_papel(W, H, col(f.get("color", "papel"), self.pal), f.get("semilla", e["_i"] + 1), f.get("fuerza", 9))
            return self.I.cache[k].copy()
        if f.get("tipo") == "imagen":
            srcs = self.I.lista(f["src"])
            r = srcs[int((t - e["inicio"]) / f.get("intervalo", 99)) % len(srcs)]
            z = 1 + (f.get("zoom", 1.06) - 1) * (t - e["inicio"]) / max(0.1, e["fin"] - e["inicio"])
            im = self.I.cubrir(r, W, H, f.get("foco", (0.5, 0.5)), z, f.get("filtro")).copy()
            o = f.get("oscurecer", 0)
            if o:                            # sombra pareja + esquinas donde cae el texto, para que la letra se lea sin contorno
                k = ("sombra", o, W, H)
                if k not in self.I.cache:
                    x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
                    s = np.maximum(np.clip(1 - np.hypot(x, y) / 0.95, 0, 1), np.clip(1 - np.hypot(1 - x, 1 - y) / 0.95, 0, 1))
                    m = Image.new("RGBA", (W, H), (6, 6, 8, 0)); m.putalpha(Image.fromarray((255 * np.clip(o * 0.35 + s * o * 1.1, 0, 0.92)).astype(np.uint8))); self.I.cache[k] = m
                im.alpha_composite(self.I.cache[k])
            return im
        return Image.new("RGBA", (W, H), col(f.get("color", "negro"), self.pal))

    def secuencia(self, spec, t, t0, intervalo):
        srcs = self.I.lista(spec)
        if not srcs:
            return None
        return srcs[int(max(0, t - t0) / max(1 / self.fps, intervalo)) % len(srcs)]

    def reglas(self, img, ys):
        d = ImageDraw.Draw(img)
        for y in ys:
            d.line([(0, int(y * self.SH)), (self.SW, int(y * self.SH))], fill=col("regla", self.pal), width=max(1, self.SH // 540))

    # ---- adornos de la clave
    def adornos(self, img, e, m, t):
        if m is None or e["_t_clave"] is None or t < e["_t_clave"]:
            return
        bb = m.caja_claves()
        if not bb:
            return
        cl = m.est["clave"]
        c = col(cl.get("color"), self.pal)
        dt = t - e["_t_clave"]
        if e.get("ovalo"):
            x0, y0, x1, y1 = bb
            px, py = (x1 - x0) * 0.09, (y1 - y0) * 0.32
            ang = 360 * ease_out(dt / 0.25)
            ImageDraw.Draw(img).arc([x0 - px, y0 - py, x1 + px, y1 + py], -200, -200 + ang, fill=c, width=max(2, int(self.S * 0.004)))
        if e.get("corchetes"):
            x0, y0, x1, y1 = bb
            f = self.F.get(cl.get("fuente", "clave"), cl["tam"] * self.S * 1.12)
            d = ImageDraw.Draw(img)
            d.text((x0 - self.S * 0.012, y1), "[", font=f, fill=c, anchor="rs")
            d.text((x1 + self.S * 0.012, y1), "]", font=f, fill=c, anchor="ls")
        if e.get("chispa", True) and dt < 0.3:
            s = math.sin(math.pi * dt / 0.3)
            x0, y0, x1, y1 = bb
            chispa(img, x0 - self.S * 0.012, y0 + (y1 - y0) * 0.25, self.S * 0.022 * s)

    # ---- layouts
    def render_escena(self, e, t):
        W, H, S, V = self.SW, self.SH, self.S, self.vertical
        self.I.e = e; self.I.t = max(0.0, t - e["inicio"])
        img = self.fondo(e, t)
        lay = e.get("layout", "diagonal")
        tr = t - e["inicio"]
        ims = e.get("imagenes")
        inter = e.get("intervalo", 0.15)
        pal = self.pal
        mA = mB = None

        if lay == "diagonal":
            if e.get("reglas", True):
                self.reglas(img, [0.36, 0.80] if not V else [0.30, 0.78])
            mA = self.maq(e, 0, self.est(e, 0.085))
            mB = self.maq(e, 1, self.est(e, 0.085))
            if mA: mA.colocar(W * (0.045 if not V else 0.07), H * (0.10 if not V else 0.13))
            if mB: mB.colocar(W * (0.90 if e.get("corchetes") or e.get("ovalo") else 0.955 if not V else 0.93), H * (0.76 if not V else 0.72), "der", "abajo")

        elif lay == "pleno":        # la toma sola, sin texto: un respiro entre tarjetas
            pass

        elif lay == "centrado":
            mA = self.maq(e, 0, self.est(e, e.get("tam_texto", 0.10)))
            mB = self.maq(e, 1, self.est(e, 0.10))
            hA = mA.h if mA else 0; hB = mB.h if mB else 0
            y = H / 2 - (hA + hB + (S * 0.03 if mB else 0)) / 2
            if mA: mA.colocar(W / 2, y, "centro")
            if mB: mB.colocar(W / 2, y + hA + S * 0.03, "centro")
            if e.get("parentesis"):
                f = self.F.get("base", S * 0.32)
                d = ImageDraw.Draw(img)
                d.text((W * (0.10 if not V else 0.06), H / 2), "(", font=f, fill=col("blanco", pal), anchor="lm")
                d.text((W * (0.90 if not V else 0.94), H / 2), ")", font=f, fill=col("blanco", pal), anchor="rm")

        elif lay == "escalonado":   # F2-03: bloque chico centrado en escalera, serif + grotesca, crema sobre negro
            est = self.est(e, e.get("tam_texto", 0.075), e.get("color_texto", "crema_txt"), {"tam": 0.13, "color": e.get("color_texto", "crema_txt")},
                           interlineado=e.get("interlineado", 0.12), paso_escalon=e.get("paso_escalon", 0.06))
            mA = self.maq(e, 0, est); mB = self.maq(e, 1, est)
            hA = mA.h if mA else 0
            if mA: mA.colocar(W / 2, H * e.get("y", 0.44) - hA / 2, "escalon")
            if mB: mB.colocar(W / 2, H * e.get("y", 0.44) + hA / 2 + S * 0.04, "centro")

        elif lay == "voz_vertical":   # F9-02/03: plano a pantalla completa que cambia ~1 s, subtítulo chico centrado, clave gótica gigante
            d = ImageDraw.Draw(img)
            if e.get("vineta", 0.5):
                vg = Image.new("L", (W // 8, H // 8), 0)
                ImageDraw.Draw(vg).ellipse([-W // 16, -H // 20, W // 8 + W // 16, H // 8 + H // 20], fill=255)
                vg = vg.filter(ImageFilter.GaussianBlur(W // 40)).resize((W, H))
                img = Image.composite(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vg.point(lambda v: int(255 - (255 - v) * e.get("vineta", 0.5))))
            est = self.est(e, e.get("tam_texto", 0.036), e.get("color_texto", "#EDE6D2"), {"tam": 0.30, "fuente": "gotica", "color": e.get("color_clave", "#EDE6D2")}, fuente=e.get("fuente_sub", "mono"), mayus=False, espacio=0.5)
            mA = self.maq(e, 0, est)
            mB = self.maq(e, 1, est)
            if mA: mA.colocar(W / 2, H * e.get("y_sub", 0.80), "centro")
            if mB: mB.colocar(W / 2, H * 0.48, "centro", "centro")

        elif lay == "papel":
            tinta = e.get("color_texto", "tinta")
            mA = self.maq(e, 0, self.est(e, 0.055, tinta, {"tam": 0.15}))
            mB = self.maq(e, 1, self.est(e, 0.055, tinta, {"tam": 0.15}))
            if not V:
                if mA: mA.colocar(W * 0.06, H * 0.5, "izq", "centro")
                if mB: mB.colocar(W * (0.90 if e.get("ovalo") else 0.95), H * 0.5, "der", "centro")
                if mA and mB and mB.items[0]["fila"][0].get("t", 0) <= t:
                    yl = mA.y0 + mA.items[-1]["base"] - mA.items[-1]["top"] - S * 0.012 if len(mA.items) else H / 2
                    x0 = mA.x0 + mA.w + S * 0.02; x1 = mB.x0 - S * 0.02
                    ImageDraw.Draw(img).line([(x0, yl), (x0 + (x1 - x0) * ease_out((t - mB.items[0]["fila"][0]["t"]) / 0.2), yl)], fill=col("rojo", pal), width=max(2, int(S * 0.003)))
            else:
                if mA: mA.colocar(W / 2, H * 0.36, "centro", "abajo")
                if mB: mB.colocar(W / 2, H * 0.60, "centro", "arriba")
                if mA and mB and mB.items[0]["fila"][0].get("t", 0) <= t:
                    ImageDraw.Draw(img).line([(W / 2, H * 0.38), (W / 2, H * 0.38 + (H * 0.2) * ease_out((t - mB.items[0]["fila"][0]["t"]) / 0.2))], fill=col("rojo", pal), width=max(2, int(S * 0.003)))

        elif lay == "media":
            r = self.secuencia(ims, t, e["inicio"], inter)
            panel = col(e.get("panel", "azul"), pal)
            k = ease_out(tr / 0.22)
            if not V:
                iw = int(W * e.get("ancho_imagen", 0.42))
                if r:
                    if e.get("contener"):
                        bg = Image.new("RGBA", (iw, H), col(e.get("color_bloque", "verde"), pal)); img.alpha_composite(bg, (0, 0))
                        pim = self.I.contener(r, int(iw * 0.8), int(H * 0.8), e.get("filtro")); img.alpha_composite(pim, ((iw - pim.width) // 2, (H - pim.height) // 2))
                    else:
                        img.alpha_composite(self.I.cubrir(r, iw, H, e.get("foco", (0.5, 0.3)), 1 + 0.04 * tr, e.get("filtro")), (0, 0))
                sk = H * 0.18; xs = iw
                ImageDraw.Draw(img).polygon([(xs - 4, 0), (xs + W * 0.035, 0), (xs + W * 0.035 - sk, H), (xs - 4 - sk, H)], fill=panel)
                if k < 1:  # el panel barre de izquierda a derecha y deja la imagen
                    x = -W * 0.2 + (iw + W * 0.25) * k
                    ImageDraw.Draw(img).polygon([(0, 0), (x + sk, 0), (x, H), (0, H)], fill=panel)
                mA = self.maq(e, 0, self.est(e, 0.07)); mB = self.maq(e, 1, self.est(e, 0.07))
                tx = iw + W * 0.07
                if mA: mA.colocar(tx, H * 0.30)
                if mB: mB.colocar(tx, (mA.y0 + mA.h + S * 0.02) if mA else H * 0.4)
            else:
                ih = int(H * e.get("alto_imagen", 0.54))
                if r:
                    if e.get("contener"):
                        img.alpha_composite(Image.new("RGBA", (W, ih), col(e.get("color_bloque", "verde"), pal)), (0, 0))
                        pim = self.I.contener(r, int(W * 0.8), int(ih * 0.85), e.get("filtro")); img.alpha_composite(pim, ((W - pim.width) // 2, (ih - pim.height) // 2))
                    else:
                        img.alpha_composite(self.I.cubrir(r, W, ih, e.get("foco", (0.5, 0.3)), 1 + 0.04 * tr, e.get("filtro")), (0, 0))
                sk = W * 0.10
                ImageDraw.Draw(img).polygon([(0, ih - 4), (W, ih - 4 - sk), (W, ih + H * 0.02 - sk), (0, ih + H * 0.02)], fill=panel)
                if k < 1:
                    y = -H * 0.1 + (ih + H * 0.12) * k
                    ImageDraw.Draw(img).polygon([(0, 0), (W, 0), (W, y - sk), (0, y)], fill=panel)
                mA = self.maq(e, 0, self.est(e, 0.085)); mB = self.maq(e, 1, self.est(e, 0.085))
                if mA: mA.colocar(W * 0.07, ih + H * 0.06)
                if mB: mB.colocar(W * 0.07, (mA.y0 + mA.h + S * 0.02) if mA else ih + H * 0.08)

        elif lay == "tarjeta":
            r = self.secuencia(ims, t, e["inicio"], inter)
            giro = e.get("giro", -6)
            if not V:
                cw, ch = H * 0.66, H * 0.62; cx, cy = W * 0.49, H * 0.56
            else:
                cw, ch = W * 0.66, H * 0.36; cx, cy = W * 0.5, H * 0.52
            if r:
                src = self.I.cubrir(r, int(cw * 0.93), int(ch * 0.93), e.get("foco", (0.5, 0.3)), 1 + 0.03 * tr, e.get("filtro"))
                pop = ease_out(tr / 0.18)
                tarjeta(img, src, cx, cy + (1 - pop) * H * 0.05, cw, ch, giro, col(e.get("respaldo", "amarillo"), pal))
            mA = self.maq(e, 0, self.est(e, 0.06, clave={"tam": 0.14})); mB = self.maq(e, 1, self.est(e, 0.07))
            if not V:
                if mA: mA.colocar(W * 0.035, H * 0.06)
                if mB: mB.colocar(W * 0.96, H * 0.80, "der", "abajo")
            else:
                if mA: mA.colocar(W * 0.06, H * 0.08)
                if mB: mB.colocar(W * 0.94, H * 0.93, "der", "abajo")

        elif lay == "circulo":
            r = self.secuencia(ims, t, e["inicio"], inter)
            lado = e.get("lado", "izq")
            if not V:
                d = H * 0.80; cx = W * (0.36 if lado == "izq" else 0.64); cy = H * 0.48
            else:
                d = W * 0.78; cx = W * 0.5; cy = H * 0.34
            if r:
                circulo(img, self.I.cubrir(r, int(d), int(d), e.get("foco", (0.5, 0.4)), 1.0, e.get("filtro")), cx, cy, d, col("dorado", pal), max(2, int(S * 0.004)))
            m = self.maq(e, 0, self.est(e, 0.07, clave={"tam": 0.12}))
            mA = m
            if m:
                if not V:
                    if lado == "izq": m.colocar(W * 0.62, H * 0.86, "izq", "abajo")
                    else: m.colocar(W * 0.045, H * 0.14)
                else:
                    m.colocar(W * 0.08, H * 0.64)
            if not V:
                self.reglas(img, [0.10]) if e.get("reglas") else None

        elif lay == "columna":
            srcs = self.I.lista(ims)
            dpi = (H * 0.15) if not V else (W * 0.20)
            cx = W * (0.53 if not V else 0.80)
            vel = e.get("velocidad", 0.12) * H
            off = (tr * vel) % (dpi * 1.15)
            n = int(H / (dpi * 1.15)) + 3
            for i in range(n):
                y = H + dpi - i * dpi * 1.15 - off - (1 - ease_out(tr / 0.4)) * H * 0.4 * 0
                if srcs:
                    src = srcs[(i + int(tr * 4) * (i % 5 == 2)) % len(srcs)]
                    circulo(img, self.I.cubrir(src, int(dpi), int(dpi)), cx, y, dpi, (20, 20, 20, 255), max(2, int(dpi * 0.04)))
                else:
                    ImageDraw.Draw(img).ellipse([cx - dpi / 2, y - dpi / 2, cx + dpi / 2, y + dpi / 2], fill=(20, 20, 20, 255))
            mA = self.maq(e, 0, self.est(e, 0.085)); mB = self.maq(e, 1, self.est(e, 0.07, clave={"tam": 0.22, "fuente": "impacto", "color": "blanco"}))
            if mA: mA.colocar(W * 0.035, H * 0.05)
            if mB: mB.colocar(W * 0.965, H * 0.95, "der", "abajo")

        elif lay == "sticker":
            r = self.secuencia(ims, t, e["inicio"], inter)
            if not V:
                sw_, sh_ = W * 0.46, H * 0.92; cx, cy = W * 0.74, H * 0.5
            else:
                sw_, sh_ = W * 0.86, H * 0.45; cx, cy = W * 0.5, H * 0.29
            if r:
                pop = ease_out(tr / 0.15)
                src = self.I.cubrir(r, int(sw_), int(sh_), e.get("foco", (0.5, 0.5)), 1.0, e.get("filtro"))
                sticker(img, src, cx, cy, sw_ * (0.9 + 0.1 * pop), sh_ * (0.9 + 0.1 * pop), e["_i"] + 3, max(4, int(S * 0.012)), e.get("giro", 0))
            mA = self.maq(e, 0, self.est(e, 0.07, clave={"tam": 0.15}))
            mB = self.maq(e, 1, self.est(e, 0.07, clave={"tam": 0.15}))
            if not V:
                if mA: mA.colocar(W * 0.05, H * 0.10)
                if mB: mB.colocar(W * 0.05, H * 0.84, "izq", "abajo")
            else:
                if mA: mA.colocar(W * 0.07, H * 0.58)
                if mB: mB.colocar(W * 0.07, H * 0.92, "izq", "abajo")
            if mB and e["_t_clave"] is not None and t >= e["_t_clave"]:
                bb = mB.caja_claves()
                if bb:
                    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
                    estallido(tmp, bb[0] + (bb[2] - bb[0]) * 0.15, (bb[1] + bb[3]) / 2, (bb[3] - bb[1]) * 0.75 * ease_out((t - e["_t_clave"]) / 0.12), 12, col(e.get("color_estallido", "rojo"), pal), e["_i"])
                    img.alpha_composite(tmp)

        elif lay == "estampilla":
            r = self.secuencia(ims, t, e["inicio"], e.get("intervalo", 0.14))
            lado = e.get("lado", "der")
            colb = col(e.get("color_borde", "azul"), pal)
            if not V:
                cw, ch = W * 0.30, H * 0.92; x = W * (0.62 if lado == "der" else 0.08); y = H * 0.04
                ccx = x if lado == "der" else x + cw; ccy = H * 0.52
            else:
                cw, ch = W * 0.76, H * 0.46; x = W * 0.12; y = H * 0.05
                ccx = W * 0.5; ccy = y + ch
            if r:
                estampilla(img, self.I.cubrir(r, int(cw), int(ch), e.get("foco", (0.5, 0.5)), 1.0, e.get("filtro")), x, y, cw, ch, colb, max(6, int(S * 0.016)))
            m = self.maq(e, 0, self.est(e, 0.08, clave={"tam": 0.11}))
            mA = m
            if m:
                if not V:
                    if lado == "der": m.colocar(W * 0.06, H * 0.52, "izq", "centro")
                    else: m.colocar(W * 0.95, H * 0.52, "der", "centro")
                else:
                    m.colocar(W / 2, H * 0.66, "centro", "arriba")
            dot = e.get("circulo_conector")
            if dot:
                dd = S * 0.11
                dl = ImageDraw.Draw(img)
                if m:
                    if not V:
                        lx = (m.x0 + m.w + S * 0.02) if lado == "der" else (m.x0 - S * 0.02)
                        dl.line([(lx, ccy), (ccx, ccy)], fill=col("blanco", pal), width=max(2, int(S * 0.003)))
                    else:
                        dl.line([(ccx, ccy), (ccx, m.y0 - S * 0.02)], fill=col("blanco", pal), width=max(2, int(S * 0.003)))
                circulo(img, self.I.cubrir(self.I.lista(dot)[0], int(dd), int(dd)), ccx, ccy, dd, col("blanco", pal), max(2, int(S * 0.004)))

        elif lay == "vhs_pop":
            bandas_vhs(img, t, pal)
            r = self.secuencia(e.get("imagen_pop", ims), t, e["inicio"], 99)
            r2 = self.secuencia(ims, t, e["inicio"], inter)
            if not V:
                q = H * 0.36; qx, qy = W * 0.14, H * 0.24; cx2, cy2 = qx + q + q * 0.25, qy + q / 2
            else:
                q = W * 0.48; qx, qy = W * 0.08, H * 0.18; cx2, cy2 = qx + q + q * 0.32, qy + q / 2
            if r:
                fase = int(tr / e.get("intervalo_pop", 0.12))
                pim = popart(self.I.cubrir(r, int(q), int(q)), fase)
                img.alpha_composite(pim, (int(qx), int(qy)))
            if r2:
                circulo(img, self.I.cubrir(r2, int(q * 0.8), int(q * 0.8)), cx2, cy2, q * 0.8, None, 0)
            mA = self.maq(e, 0, self.est(e, 0.075)); mB = self.maq(e, 1, self.est(e, 0.075))
            if not V:
                if mA: mA.colocar(cx2 + q * 0.62, cy2, "izq", "centro")
                if mB: mB.colocar(qx, H * 0.84, "izq", "abajo")
            else:
                if mA: mA.colocar(W * 0.08, H * 0.48)
                if mB: mB.colocar(W * 0.08, H * 0.88, "izq", "abajo")

        elif lay == "revelacion":
            r = self.secuencia(ims, t, e["inicio"], inter)
            bloque = col(e.get("color_bloque", "mostaza"), pal)
            if not V:
                iw = int(W * 0.58)
                if r and e.get("contener"):
                    img.alpha_composite(Image.new("RGBA", (iw, H), col(e.get("color_imagen", "crema"), pal)), (0, 0))
                    pim = self.I.contener(r, int(iw * 0.8), int(H * 0.86 * (1 + 0.04 * tr)), e.get("filtro"))
                    img.alpha_composite(pim, ((iw - pim.width) // 2, int(H * 0.94 - pim.height)))
                elif r: img.alpha_composite(self.I.cubrir(r, iw, H, e.get("foco", (0.5, 0.5)), 1 + 0.05 * tr, e.get("filtro")), (0, 0))
                img.alpha_composite(rayos(W - iw, H, bloque), (iw, 0))
                mA = self.maq(e, 0, self.est(e, 0.10, "blanco"));
                if mA: mA.colocar(iw + W * 0.04, H * 0.5, "izq", "centro")
            else:
                ih = int(H * 0.56)
                if r and e.get("contener"):
                    img.alpha_composite(Image.new("RGBA", (W, ih), col(e.get("color_imagen", "crema"), pal)), (0, 0))
                    pim = self.I.contener(r, int(W * 0.7), int(ih * 0.9), e.get("filtro"))
                    img.alpha_composite(pim, ((W - pim.width) // 2, ih - pim.height - int(ih * 0.03)))
                elif r: img.alpha_composite(self.I.cubrir(r, W, ih, e.get("foco", (0.5, 0.5)), 1 + 0.05 * tr, e.get("filtro")), (0, 0))
                img.alpha_composite(rayos(W, H - ih, bloque), (0, ih))
                mA = self.maq(e, 0, self.est(e, 0.10, "blanco"))
                if mA: mA.colocar(W * 0.07, ih + (H - ih) / 2, "izq", "centro")

        elif lay == "lamina":
            r = self.secuencia(ims, t, e["inicio"], inter)
            if r:
                img.alpha_composite(self.I.cubrir(r, W, H, e.get("foco", (0.5, 0.5)), 1 + 0.05 * tr, e.get("filtro")), (0, 0))
            et = e.get("etiqueta")
            d = ImageDraw.Draw(img)
            y = H * 0.42
            if et:
                f = self.F.get("base", S * 0.04)
                tw = f.getlength(et.upper())
                d.rectangle([W / 2 - tw / 2 - S * 0.02, y - S * 0.035, W / 2 + tw / 2 + S * 0.02, y + S * 0.035], fill=col(e.get("color_etiqueta", "crema"), pal))
                d.text((W / 2, y), et.upper(), font=f, fill=col("verde", pal), anchor="mm")
            ti = e.get("titulo")
            if ti and tr > 0.25:
                f = self.F.get("script", S * 0.15)
                d.text((W / 2 + 3, y + S * 0.16 + 4), ti, font=f, fill=(0, 0, 0, 120), anchor="mm")
                d.text((W / 2, y + S * 0.16), ti, font=f, fill=col("blanco", pal), anchor="mm")
            mA = self.maq(e, 0, self.est(e, 0.05))
            if mA: mA.colocar(W / 2, H * 0.2, "centro")

        elif lay == "final":
            k = ease_out(tr / e.get("fundido", 0.4))
            d = ImageDraw.Draw(img)
            logo = e.get("logo")
            y = H * 0.47
            if logo and logo.lower().endswith((".png", ".jpg", ".webp")):
                lim = self.I.contener(os.path.join(self.base, logo), int(W * e.get("ancho_logo", 0.42)), int(H * 0.3)).copy()
                lim.putalpha(lim.getchannel("A").point(lambda v: int(v * k)))
                img.alpha_composite(lim, (int(W / 2 - lim.width / 2), int(y - lim.height)))
            elif logo:
                f = self.F.get("base", S * 0.06)
                d.text((W / 2, y), logo, font=f, fill=col("blanco", pal)[:3] + (int(255 * k),), anchor="ms")
            if e.get("eslogan"):
                f = self.F.get("base", S * 0.028)
                d.text((W / 2, y + S * 0.06), e["eslogan"], font=f, fill=col("blanco", pal)[:3] + (int(235 * k),), anchor="ms")
        else:
            raise SystemExit(f"layout desconocido: {lay}")

        for m in (mA, mB):
            if m:
                dibujar_texto(img, m, t, pal, sombra=lay in ("lamina",))
        self.adornos(img, e, mB if (mB and mB.caja_claves()) else mA, t)
        return img

    # ---- cuadro completo
    def escena_en(self, t):
        for e in self.escenas:
            if e["inicio"] <= t < e["fin"]:
                return e
        return self.escenas[-1]

    def cuadro(self, n):
        t = n / self.fps
        e = self.escena_en(t)
        st = self.render_escena(e, t)
        tr = t - e["inicio"]
        emp = e.get("empuje", self.P.get("empuje", 0.0)) * tr     # la tarjeta entera crece despacio: nada se queda quieto
        if emp > 0:
            bx, by = self.SW * emp / (1 + emp) / 2, self.SH * emp / (1 + emp) / 2
            st = st.resize(st.size, Image.BILINEAR, box=(bx, by, self.SW - bx, self.SH - by))
        ent = e.get("entrada", "corte")
        i = e["_i"]
        if ent == "iris":
            prev = self.render_escena(self.escenas[i - 1], e["inicio"] - 1e-3) if i > 0 else Image.new("RGBA", st.size, col(e.get("color_iris", "negro"), self.pal))
            st = iris(st, prev, tr, e.get("dur_entrada", 0.3), col("dorado", self.pal))
        elif ent == "barrido":
            st = barrido(st, tr, e.get("dur_entrada", 0.22), col(e.get("color_barrido", "azul"), self.pal))
        elif ent == "fundido":
            k = ease_out(tr / e.get("dur_entrada", 0.3))
            st = Image.blend(Image.new("RGBA", st.size, (0, 0, 0, 255)), st, k)
        elif ent == "destello" and tr < e.get("dur_entrada", 2 / self.fps):
            st = Image.new("RGBA", st.size, (255, 255, 255, 255))
        elif ent == "negro" and tr < e.get("dur_entrada", 2 / self.fps):
            st = Image.new("RGBA", st.size, col("negro", self.pal))
        # VHS: scanlines con deriva + grano + jitter
        video = str(e.get("fondo", {}).get("src", "")).lower().find(".mp4") > 0   # sobre una toma a cuadro lleno no van líneas: ensucian la cara
        if self.vhs["scanlines"] > 0 and not e.get("sin_vhs") and not video:
            off = int((n * self.vhs["deriva"]) % max(3, int(self.vhs["periodo"] * self.SH)))
            st.alpha_composite(self.scan.crop((0, off, self.SW, off + self.SH)))
        a = np.array(st.convert("RGB")).astype(np.int16)
        if self.vhs["grano"] > 0:
            if not hasattr(self, "_granos"):
                self._granos = []
                for k in range(8):               # ocho texturas en ciclo: se ve igual que sortear cada cuadro y cuesta una fracción
                    g = np.random.default_rng(k).normal(0, 255 * self.vhs["grano"], (self.SH // 2 + 1, self.SW // 2 + 1)).astype(np.int16)
                    self._granos.append(np.repeat(np.repeat(np.repeat(g, 2, 0), 2, 1)[:self.SH, :self.SW, None], 3, 2))
            a += self._granos[(n * 5) % 8]
        rng = np.random.default_rng(n * 7 + 1)
        if rng.random() < self.vhs["jitter"]:
            y0 = int(rng.uniform(0, self.SH * 0.8)); y1 = y0 + int(self.SH * rng.uniform(0.03, 0.12))
            a[y0:y1] = np.roll(a[y0:y1], int(rng.choice([-1, 1]) * self.S * 0.006), axis=1)
        st = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB")
        out = Image.new("RGB", (self.W, self.H), col(self.P.get("barras", {}).get("color", "negro"), self.pal)[:3])
        out.paste(st, self.stage[:2])
        if self.formato == "4:3_en_9:16":
            self.barras(out)
        return out

    def barras(self, out):
        b = self.P.get("barras", {})
        d = ImageDraw.Draw(out)
        y0 = self.stage[1]; y1 = self.stage[1] + self.SH
        for clave, y in (("arriba", y0 * 0.62), ("abajo", y1 + (self.H - y1) * 0.38)):
            txt = b.get(clave)
            if txt:
                f = self.F.get("base", self.W * 0.042)
                d.text((self.W / 2, y), txt.upper(), font=f, fill=col(b.get("color_texto", "blanco"), self.pal), anchor="mm")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto"); ap.add_argument("-o", "--out")
    ap.add_argument("--cuadro", type=float); ap.add_argument("--escala", type=float, default=1.0)
    ap.add_argument("--hoja", help="un cuadro por escena en una sola imagen"); ap.add_argument("--borrador", action="store_true", help="dibuja marcadores donde falte material")
    ap.add_argument("--marcas"); ap.add_argument("--desde", type=float, default=0); ap.add_argument("--hasta", type=float)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--formato", default=None, choices=["4:3_en_9:16", "9:16", "4:3", "16:9", "4:3_en_16:9"],
                    help="formato del lienzo (por defecto el del proyecto)")
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.proyecto))
    P = json.load(open(a.proyecto)); Imagenes.estricto = not a.borrador
    M = Motor(P, base, a.escala, a.formato)
    if a.marcas:
        json.dump(M.marcas(), open(a.marcas, "w"), indent=1); print(a.marcas)
        if not a.out:
            return
    if a.hoja:
        M.vhs["jitter"] = 0; L = []
        for e in M.escenas:
            im = M.cuadro(int((e["fin"] - 0.07) * M.fps)); w = 420 if M.W > M.H else 236
            im = im.resize((w, round(M.H * w / M.W)), Image.LANCZOS); ImageDraw.Draw(im).text((4, 2), f"{e['fin']:.1f}", fill=(255, 220, 60)); L.append(im)
        c = 5 if M.W > M.H else 10; w, h = L[0].size; o = Image.new("RGB", (c * w, -(-len(L) // c) * h))
        for i, im in enumerate(L):
            o.paste(im, (i % c * w, i // c * h))
        o.save(a.hoja, quality=88); print(a.hoja); return
    if a.cuadro is not None:
        M.cuadro(int(round(a.cuadro * M.fps))).save(a.out); print(a.out); return
    n0 = int(a.desde * M.fps); n1 = int((a.hasta or M.dur) * M.fps)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-threads", "2", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(M.cuadro(n).tobytes())
        if n % 150 == 0:
            print(f"  {n / M.fps:5.1f} s", file=sys.stderr)
    p.stdin.close(); p.wait()
    print(a.out)


if __name__ == "__main__":
    main()
