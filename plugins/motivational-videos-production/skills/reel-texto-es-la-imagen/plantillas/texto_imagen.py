#!/usr/bin/env python3
"""Motor del formato «el texto es la imagen».

Renderiza un reel vertical (9:16) u horizontal (16:9) a partir de un proyecto JSON (ver ejemplos/ y referencias/esquema.md):
escenas con fondo (color, textura generada, imagen o video), capas de texto que entran palabra por
palabra (tiempos uniformes, a tempo, o leídos de un words.json de la locución), palabra clave con
fuente que cambia, collage 3x3, díptico tipo libreta, patrón de texto repetido, tarjetas y crawl.

Uso:
  python texto_imagen.py proyecto.json -o salida_sin_audio.mp4 [--escala 0.5] [--desde 0 --hasta 5]
  python texto_imagen.py proyecto.json --cuadro 3.2 -o cuadro.png      # un solo cuadro para revisar
  python texto_imagen.py proyecto.json -o h.mp4 --formato 16:9          # horizontal 1920x1080 (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO)

Formato: "lienzo": {"w", "h"} o {"formato": "16:9"} o --formato (que manda). En horizontal `tam` y los demás tamaños
(radio, lomo, hueco, pies) son fracción del lado corto del marco, así la letra mide lo mismo que en vertical; el marco
«banda» conserva su proporción y crece hasta llenar el cuadro. Una escena o una capa puede traer
"horizontal": {"caja": [...], "tam": ..., ...}: valores que sustituyen a los suyos solo en lienzo apaisado.

Solo dibuja la imagen (sin audio). La mezcla y la entrega van en scripts/mezcla.py.
"""
import argparse, json, math, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES_DIR = os.path.normpath(os.path.join(AQUI, "..", "assets", "fonts"))

# Alias de fuentes incluidos (todas OFL, ver assets/CREDITOS.md). El proyecto puede añadir o pisar alias.
FUENTES_BASE = {
    "serif_bold": "PlayfairDisplay-Bold.ttf",        # serif editorial en mayúsculas (pared de color)
    "serif": "PlayfairDisplay-Regular.ttf",
    "serif_it": "PlayfairDisplay-Italic.ttf",
    "garamond": "CormorantGaramond-Medium.ttf",      # serif fina de libro (papel, escalonada)
    "garamond_it": "CormorantGaramond-MediumItalic.ttf",
    "display": "DMSerifDisplay-Regular.ttf",         # serif de alto contraste (pregunta de cine)
    "display_it": "DMSerifDisplay-Italic.ttf",
    "condensada": "Anton-Regular.ttf",                # grotesca condensada para palabra por palabra
    "sans_black": "ArchivoBlack-Regular.ttf",         # grotesca negra (escalonada, palabra clave)
    "sans": "Inter-Medium.ttf",                        # sans limpia (segunda frase, pies de foto)
    "gotica": "UnifrakturMaguntia-Book.ttf",          # blackletter para el cambio de fuente
    "mano": "Caveat-Medium.ttf",                      # manuscrita para el cambio de fuente
}


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
BASE_ESCENA = None   # base de los tamaños de la escena que se dibuja; None = ancho del marco (lienzo vertical)


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


def lado_base(W):
    """Lado contra el que se miden tam, radio, lomo, hueco…: el ancho del marco en vertical; en horizontal, su lado corto."""
    return BASE_ESCENA or W


# ----------------------------------------------------------------------------- utilidades
def hex2rgb(h, a=255):
    if isinstance(h, (list, tuple)):
        return tuple(h) if len(h) == 4 else tuple(h) + (a,)
    h = h.lstrip("#")
    if len(h) == 8:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", w)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerp(a, b, x):
    return a + (b - a) * x


class Fuentes:
    def __init__(self, extra, base_dir):
        self.mapa = dict(FUENTES_BASE)
        self.mapa.update(extra or {})
        self.base_dir = base_dir
        self.cache = {}

    def ruta(self, alias):
        f = self.mapa.get(alias, alias)
        for d in (self.base_dir, FUENTES_DIR, ""):
            p = os.path.join(d, f) if d else f
            if os.path.exists(p):
                return p
        raise FileNotFoundError(f"Fuente no encontrada: {alias} -> {f}")

    def get(self, alias, px):
        k = (alias, int(px))
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(self.ruta(alias), max(4, int(px)))
        return self.cache[k]


# ----------------------------------------------------------------------------- texturas generadas
def _ruido(h, w, escala, rng):
    sh, sw = max(2, h // escala), max(2, w // escala)
    n = rng.random((sh, sw)).astype(np.float32)
    return np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def textura(clase, color, w, h, semilla=1):
    """Fondos de papel generados por código (sin derechos)."""
    rng = np.random.default_rng(semilla)
    base = np.array(hex2rgb(color)[:3], np.float32)
    if clase == "papel":            # papel liso con fibra fina
        n = 0.6 * _ruido(h, w, 3, rng) + 0.4 * _ruido(h, w, 40, rng)
        shade = 1 + (n - 0.5) * 0.06
    elif clase == "rayado":         # papel con líneas verticales finas (como el fondo claro de F2-01)
        n = _ruido(h, w, 3, rng)
        lines = 1 - 0.035 * (np.sin(np.arange(w) * 2 * np.pi / 5.0) > 0.6)
        shade = (1 + (n - 0.5) * 0.04) * lines[None, :]
    elif clase == "acuarela":       # manchas de acuarela de varias octavas
        n = 0.5 * _ruido(h, w, 220, rng) + 0.3 * _ruido(h, w, 90, rng) + 0.2 * _ruido(h, w, 30, rng)
        e = np.abs(np.gradient(_ruido(h, w, 120, rng))[0]) * 40
        shade = 0.78 + n * 0.45 - np.clip(e, 0, 0.12)
    elif clase == "doblado":        # papel doblado en cuatro (pliegues en cruz)
        n = _ruido(h, w, 3, rng)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        fold = np.exp(-((xx - w / 2) ** 2) / (2 * (w * 0.004) ** 2)) * 0.08 + np.exp(-((yy - h / 2) ** 2) / (2 * (h * 0.003) ** 2)) * 0.08
        side = np.where(xx < w / 2, 0.015, -0.01) + np.where(yy < h / 2, 0.01, -0.012)
        shade = 1 + (n - 0.5) * 0.05 - fold + side
    elif clase == "arrugado":       # papel arrugado: pliegues rectos aleatorios (cada pliegue = escalón de luz)
        small = 4
        hh, ww = h // small, w // small
        ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32)
        acc = np.zeros((hh, ww), np.float32)
        for _ in range(26):
            px, py = rng.random() * ww, rng.random() * hh
            ang = rng.random() * np.pi
            nx, ny = np.cos(ang), np.sin(ang)
            dist = (xs - px) * nx + (ys - py) * ny
            acc += np.tanh(dist / rng.uniform(0.6, 2.5)) * rng.uniform(0.03, 0.08)
            acc -= np.exp(-np.abs(dist) / 1.2) * rng.uniform(0.0, 0.05)   # arista oscura del pliegue
        import cv2
        low = cv2.GaussianBlur(acc, (0, 0), ww / 6)
        acc = acc - low                                   # quita el degradado global, deja las facetas
        acc = acc / (np.abs(acc).max() + 1e-6)
        acc = np.array(Image.fromarray(((acc + 1) * 127.5).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255 - 0.5
        n = _ruido(h, w, 3, rng)
        shade = 1.0 + acc * 0.32 + (n - 0.5) * 0.04
    else:
        shade = np.ones((h, w), np.float32)
    img = np.clip(base[None, None, :] * shade[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGB")


def cubrir(img, w, h, zoom=1.0, foco=(0.5, 0.5)):
    """Escala tipo object-fit: cover, con zoom y punto focal."""
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    nw, nh = max(w, int(iw * s + 0.5)), max(h, int(ih * s + 0.5))
    im = img.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * foco[0]); y = int((nh - h) * foco[1])
    return im.crop((x, y, x + w, y + h))


def contener(img, w, h):
    iw, ih = img.size
    s = min(w / iw, h / ih)
    return img.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)


def esquinas(img, r):
    if r <= 0:
        return img
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.size[0] - 1, img.size[1] - 1], r, fill=255)
    out = img.convert("RGBA")
    out.putalpha(ImageChops.multiply(out.getchannel("A"), m))
    return out


# ----------------------------------------------------------------------------- tiempos por palabra
def leer_words(ruta):
    d = json.load(open(ruta))
    ws = d["words"] if isinstance(d, dict) else d
    return [{"w": x.get("w") or x.get("word", ""), "start": float(x["start"]), "end": float(x.get("end", x["start"]))} for x in ws]


class Alineador:
    """Empareja, en orden, las palabras del texto en pantalla con las de words.json (formato words@1).
    Tolera palabras que la transcripción partió, juntó o equivocó: busca hacia adelante hasta 4 palabras
    y, si no encuentra, interpola entre vecinas."""

    def __init__(self, words):
        self.w = words
        self.i = 0

    def tiempos(self, tokens):
        res = []
        for tok in tokens:
            n = norm(tok)
            hit = None
            for j in range(self.i, min(self.i + 5, len(self.w))):
                wn = norm(self.w[j]["w"])
                if n and (wn == n or (len(n) > 3 and (wn.startswith(n) or n.startswith(wn)) and wn)):
                    hit = j
                    break
            if hit is None:
                res.append(None)
            else:
                res.append(self.w[hit]["start"])
                self.i = hit + 1
        # interpolar huecos
        known = [(k, t) for k, t in enumerate(res) if t is not None]
        if not known:
            return None
        for k, t in enumerate(res):
            if t is None:
                prev = [x for x in known if x[0] < k]
                nxt = [x for x in known if x[0] > k]
                if prev and nxt:
                    (a, ta), (b, tb) = prev[-1], nxt[0]
                    res[k] = ta + (tb - ta) * (k - a) / (b - a)
                elif prev:
                    res[k] = prev[-1][1] + 0.25 * (k - prev[-1][0])
                else:
                    res[k] = max(0.0, nxt[0][1] - 0.25 * (nxt[0][0] - k))
        return res


# ----------------------------------------------------------------------------- capa de texto
TOKEN_RE = re.compile(r"^(\{(?P<est>[^}]+)\})?(?P<clave>\*)?(?P<txt>.+?)(?P<clave2>\*)?$")


def tokenizar(texto):
    """Palabras separadas por espacio. "/" o salto de línea = corte de renglón forzado.
    {alias}palabra = palabra con estilo del diccionario "estilos". *palabra* = palabra clave."""
    out = []
    for linea in re.split(r"\s*(?:\n|\s/\s|^/\s|\s/$)\s*", texto.strip()):
        for p in linea.split():
            if p == "/":
                continue
            m = TOKEN_RE.match(p)
            out.append({"txt": m.group("txt"), "estilo": m.group("est"), "clave": bool(m.group("clave") or m.group("clave2")), "br": False})
        if out:
            out[-1]["br"] = True
    return out


class CapaTexto:
    def __init__(self, cfg, ctx, escena_ini, escena_fin, W, H):
        self.c = cfg
        self.ctx = ctx
        self.W, self.H = W, H
        self.B = ctx.get("base") or W   # base de tamaños (= ancho del marco en vertical)
        self.ini, self.fin = escena_ini, escena_fin
        self.toks = tokenizar(cfg["texto"])
        self.mayus = cfg.get("mayus", False)
        base = {"fuente": cfg.get("fuente", "serif_bold"), "tam": cfg.get("tam", 0.08), "color": cfg.get("color", "#FFFFFF"),
                "contorno": cfg.get("contorno"), "hueco": cfg.get("hueco", False), "mayus": self.mayus}
        estilos = cfg.get("estilos", {})
        lin_est = cfg.get("estilos_linea")  # lista de alias por renglón (escalonada)
        # estilo por renglón
        li = 0
        for t in self.toks:
            st = dict(base)
            if lin_est:
                st.update(estilos.get(lin_est[li % len(lin_est)], {}))
            if t["estilo"]:
                st.update(estilos.get(t["estilo"], {}))
            t["st"] = st
            t["linea"] = li
            if t["br"]:
                li += 1
        self.tiempos = self._tiempos()
        self._layout()

    # --- tiempos
    def _tiempos(self):
        a = self.c.get("aparicion", {"tipo": "palabra", "modo": "uniforme", "intervalo": 0.3})
        n = len(self.toks)
        desde = self.ini + a.get("desde", 0.0)
        tipo = a.get("tipo", "palabra")
        if tipo == "todo":
            return [desde] * n
        modo = a.get("modo", "uniforme")
        if modo == "lista":
            return [self.ini + x for x in a["tiempos"]]
        if modo == "beat":
            iv = 60.0 / a["bpm"] / a.get("subdivision", 2)
            return [desde + i * iv * a.get("cada", 1) for i in range(n)]
        if modo == "words":
            al = self.ctx.get("alineador")
            if al is not None:
                ts = al.tiempos([t["txt"] for t in self.toks])
                if ts:
                    off = a.get("adelanto", 0.0)   # segundos antes de que suene la palabra (0 a 0.08 va bien)
                    return [max(self.ini, x - off) for x in ts]
            print("aviso: sin words.json, uso intervalo uniforme", file=sys.stderr)
        iv = a.get("intervalo", 0.3)
        return [desde + i * iv for i in range(n)]

    # --- medidas
    def _font(self, st):
        return self.ctx["fuentes"].get(st["fuente"], st["tam"] * self.B)

    def _txt(self, t):
        s = t["txt"]
        return s.upper() if t["st"].get("mayus") else s

    def _layout(self):
        c = self.c
        bx, by, bw, bh = [c.get("caja", [0.1, 0.1, 0.8, 0.8])[i] * (self.W if i % 2 == 0 else self.H) for i in range(4)]
        modo = c.get("modo", "lineas")
        il = c.get("interlineado", 1.05)
        esp = c.get("espacio", 0.28)  # espacio entre palabras en fracción del tamaño
        for t in self.toks:
            f = self._font(t["st"])
            t["f"] = f
            t["wpx"] = f.getlength(self._txt(t))
            asc, desc = f.getmetrics()
            t["asc"], t["desc"] = asc, desc
            t["sp"] = t["st"]["tam"] * self.B * esp
        # renglones: cortes forzados + ajuste por ancho
        lineas, cur, cw = [], [], 0
        for t in self.toks:
            add = t["wpx"] + (cur and cur[-1]["sp"] or 0)
            if modo in ("lineas", "justificado", "crawl") and cur and cw + add > bw:
                lineas.append(cur); cur, cw = [], 0
                add = t["wpx"]
            cur.append(t); cw += add
            if t["br"]:
                lineas.append(cur); cur, cw = [], 0
        if cur:
            lineas.append(cur)
        self.lineas = lineas
        if modo == "disperso":
            self._layout_disperso(bx, by, bw, bh)
            return
        # alturas de renglón (sobre la cifra de altura de mayúsculas: interlineado apretado)
        alt = []
        for ln in lineas:
            px = max(t["st"]["tam"] * self.B for t in ln)
            alt.append(px * il)
        total_h = sum(alt)
        va = c.get("vertical", "arriba")
        y = by if va == "arriba" else (by + (bh - total_h) / 2 if va == "centro" else by + bh - total_h)
        self.alto_total = total_h
        al = c.get("alinear", "izq")
        paso = c.get("paso_escalon", 0.0) * self.B  # escalonada: desplazamiento por renglón
        for k, ln in enumerate(lineas):
            widths = [t["wpx"] for t in ln]
            gaps = [ln[i]["sp"] for i in range(len(ln) - 1)]
            lw = sum(widths) + sum(gaps)
            ultima = k == len(lineas) - 1
            if (modo == "justificado" or al == "justificar") and len(ln) > 1 and not ultima:
                extra = (bw - lw) / (len(ln) - 1)
                gaps = [g + extra for g in gaps]
                lw = bw
            if modo == "escalonado":
                x = bx + k * paso
            elif al == "centro":
                x = bx + (bw - lw) / 2
            elif al == "der":
                x = bx + bw - lw
            else:
                x = bx
            base_y = y + alt[k] * 0.82
            for i, t in enumerate(ln):
                t["x"], t["base"] = x, base_y
                x += t["wpx"] + (gaps[i] if i < len(gaps) else 0)
            y += alt[k]
        if modo == "escalonado" and c.get("centrar_bloque", True):
            xs = [t["x"] for t in self.toks]; xe = [t["x"] + t["wpx"] for t in self.toks]
            dx = bx + (bw - (max(xe) - min(xs))) / 2 - min(xs)
            for t in self.toks:
                t["x"] += dx

    def _layout_disperso(self, bx, by, bw, bh):
        pos = self.c.get("posiciones")
        rng = np.random.default_rng(self.c.get("semilla", 3))
        n = len(self.toks)
        for i, t in enumerate(self.toks):
            if pos and i < len(pos):
                fx, fy = pos[i]
            else:  # anillo alrededor del centro de la caja, con jitter
                a = -math.pi / 2 - 1.2 + i * (2 * math.pi / max(n, 1)) + rng.uniform(-0.2, 0.2)
                r = 0.42 + rng.uniform(-0.05, 0.05)
                fx, fy = 0.5 + r * math.cos(a), 0.5 + r * 0.8 * math.sin(a)
            cx, cy = bx + fx * bw, by + fy * bh
            t["x"] = cx - t["wpx"] / 2
            t["base"] = cy + t["asc"] * 0.35

    # --- dibujo
    def dibujar(self, lienzo, t_abs):
        c = self.c
        ent = c.get("entrada_palabra", {"tipo": "corte"})
        dur = ent.get("dur", 0.12)
        dy_crawl = 0
        if c.get("modo") == "crawl":
            cr = c.get("crawl", {})
            p = (t_abs - self.ini) / max(0.01, (self.fin - self.ini))
            y0, y1 = cr.get("desde", 0.9) * self.H, cr.get("hasta", -0.6) * self.H
            dy_crawl = lerp(y0, y1, p) - self.toks[0]["base"] + self.toks[0]["asc"]
        capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        color_override = c.get("_color_actual")
        hay_halo = c.get("halo", 0)
        for t, ti in zip(self.toks, self.tiempos):
            if t_abs < ti:
                continue
            k = (t_abs - ti) / dur if dur > 0 else 1
            alpha, dy = 1.0, 0.0
            if ent["tipo"] == "fundido":
                alpha = ease_out(k)
            elif ent["tipo"] == "subir":
                alpha = ease_out(k); dy = (1 - ease_out(k)) * ent.get("px", 0.02) * self.H
            elif ent["tipo"] == "escala":
                alpha = ease_out(k)
            st = dict(t["st"])
            txt = self._txt(t)
            f = t["f"]
            x, base = t["x"], t["base"] + dy + dy_crawl
            if t["clave"] and c.get("clave"):
                cl = c["clave"]
                vars_ = cl["variantes"]
                idx = int(max(0, t_abs - ti - cl.get("espera", 0.0)) / cl.get("ciclo", 0.25))
                if cl.get("parar_en") is not None and idx >= len(vars_) * cl.get("vueltas", 99):
                    idx = cl["parar_en"]
                v = vars_[idx % len(vars_)] if (t_abs - ti) >= cl.get("espera", 0.0) else {}
                st.update(v)
                if v.get("mayus") is not None:
                    txt = t["txt"].upper() if v["mayus"] else t["txt"].lower()
                f = self.ctx["fuentes"].get(st["fuente"], st["tam"] * self.B)
                nw = f.getlength(txt)
                x = t["x"] + (t["wpx"] - nw) / 2 if cl.get("anclar", "centro") == "centro" else t["x"]
            col = hex2rgb(color_override or st["color"])
            col = col[:3] + (int(col[3] * alpha),)
            asc = f.getmetrics()[0]
            y = base - asc
            cont = st.get("contorno")
            if st.get("hueco"):
                sw = max(1, int(st["tam"] * self.B * 0.035))
                m1 = Image.new("L", lienzo.size, 0); m2 = Image.new("L", lienzo.size, 0)
                ImageDraw.Draw(m1).text((x, y), txt, font=f, fill=255, stroke_width=sw, stroke_fill=255)
                ImageDraw.Draw(m2).text((x, y), txt, font=f, fill=255)
                m = ImageChops.subtract(m1, m2).point(lambda v: int(v * alpha))
                capa.paste(Image.new("RGBA", lienzo.size, col[:3] + (255,)), (0, 0), m)
            elif cont:
                sw = max(1, int(cont.get("px", 4)))
                d.text((x, y), txt, font=f, fill=col, stroke_width=sw, stroke_fill=hex2rgb(cont.get("color", "#000"))[:3] + (int(255 * alpha),))
            else:
                d.text((x, y), txt, font=f, fill=col)
        if c.get("sombra"):
            s = c["sombra"]
            sh = capa.getchannel("A").filter(ImageFilter.GaussianBlur(s.get("blur", 6)))
            sombra = Image.new("RGBA", lienzo.size, hex2rgb(s.get("color", "#000000"))[:3] + (0,))
            sombra.putalpha(sh.point(lambda v: int(v * s.get("opacidad", 0.5))))
            lienzo.alpha_composite(sombra, (int(s.get("dx", 0)), int(s.get("dy", 4))))
        if hay_halo:
            glow = capa.filter(ImageFilter.GaussianBlur(hay_halo))
            lienzo.alpha_composite(glow)
        lienzo.alpha_composite(capa)

    def palabras_visibles(self, t_abs):
        return sum(1 for ti in self.tiempos if t_abs >= ti)


# ----------------------------------------------------------------------------- otras capas
class Medios:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.cache = {}
        self.videos = {}

    def ruta(self, p):
        return p if os.path.isabs(p) else os.path.join(self.base_dir, p)

    def imagen(self, src):
        if src not in self.cache:
            self.cache[src] = Image.open(self.ruta(src)).convert("RGB")
        return self.cache[src]

    def video(self, src, t):
        import cv2
        if src not in self.videos:
            cap = cv2.VideoCapture(self.ruta(src))
            self.videos[src] = [cap, cap.get(cv2.CAP_PROP_FPS) or 30, -1, None, int(cap.get(cv2.CAP_PROP_FRAME_COUNT))]
        v = self.videos[src]
        cap, fps = v[0], v[1]
        want = int(t * fps) % max(1, v[4])
        if want < v[2]:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0); v[2] = -1
        while v[2] < want:
            ok, fr = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0); v[2] = -1; continue
            v[2] += 1; v[3] = fr
        return Image.fromarray(v[3][:, :, ::-1])


def pintar_fondo(spec, W, H, t_local, dur, medios, cache):
    tipo = spec.get("tipo", "color")
    key = json.dumps(spec, sort_keys=True) + f"{W}x{H}"
    if tipo == "color":
        if key not in cache:
            cache[key] = Image.new("RGB", (W, H), hex2rgb(spec["color"])[:3])
        return cache[key]
    if tipo == "textura":
        if key not in cache:
            cache[key] = textura(spec.get("clase", "papel"), spec.get("color", "#F3EDE2"), W, H, spec.get("semilla", 1))
        return cache[key]
    if tipo in ("imagen", "video"):
        src = medios.imagen(spec["src"]) if tipo == "imagen" else medios.video(spec["src"], t_local + spec.get("inicio_clip", 0))
        kb = spec.get("kenburns")
        foco = tuple(spec.get("foco", [0.5, 0.5]))
        if not kb and tipo == "imagen":
            if key not in cache:
                cache[key] = filtro(cubrir(src, W, H, 1.0, foco), spec)
            return cache[key]
        z = lerp(kb[0], kb[1], ease_out(t_local / max(0.01, dur)) if spec.get("suave", True) else t_local / max(0.01, dur)) if kb else 1.0
        return filtro(cubrir(src, W, H, z, foco), spec)
    raise ValueError(tipo)


def filtro(img, spec):
    f = spec.get("filtro")
    if not f:
        return img
    a = np.asarray(img).astype(np.float32)
    if f.get("invertir"):
        a = 255 - a
    if f.get("bn"):
        g = a.mean(2, keepdims=True); a = np.repeat(g, 3, 2)
    if f.get("tinte"):
        tc = np.array(hex2rgb(f["tinte"])[:3], np.float32)
        g = a.mean(2, keepdims=True) / 255
        a = lerp(a, g * tc, f.get("tinte_fuerza", 0.6))
    if "brillo" in f:
        a = a * f["brillo"]
    if "contraste" in f:
        a = (a - 128) * f["contraste"] + 128
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def caja_px(c, W, H):
    return [int(c[0] * W), int(c[1] * H), int(c[2] * W), int(c[3] * H)]


def capa_imagen(lienzo, cfg, t, ini, fin, medios, cache, W, H):
    x, y, w, h = caja_px(cfg["caja"], W, H)
    if cfg.get("secuencia"):
        seq = cfg["secuencia"]; iv = cfg.get("intervalo", 0.15)
        k = int((t - ini + cfg.get("desfase", 0)) / iv) % len(seq)
        spec = dict(cfg, tipo="imagen", src=seq[k])
    else:
        spec = dict(cfg, tipo=cfg.get("tipo_src", "imagen"))
    spec.pop("caja", None)
    img = pintar_fondo(spec, w, h, t - ini, fin - ini, medios, cache).convert("RGBA")
    img = esquinas(img, int(cfg.get("radio", 0) * lado_base(W)))
    if cfg.get("sombra"):
        sh = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x + 6, y + 14, x + w + 6, y + h + 14], fill=(0, 0, 0, 110))
        lienzo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    lienzo.alpha_composite(img, (x, y))


def capa_patron(lienzo, cfg, fuentes, W, H):
    """Frase repetida en renglones (arriba y abajo del díptico)."""
    x, y, w, h = caja_px(cfg["caja"], W, H)
    f = fuentes.get(cfg.get("fuente", "sans"), cfg.get("tam", 0.016) * lado_base(W))
    txt = cfg["texto"].upper() if cfg.get("mayus", True) else cfg["texto"]
    col = hex2rgb(cfg.get("color", "#2A2A2A"))
    d = ImageDraw.Draw(lienzo)
    lh = cfg.get("tam", 0.016) * lado_base(W) * cfg.get("interlineado", 1.25)
    n = int(h // lh)
    tw = f.getlength(txt)
    for i in range(n):
        ty = y + i * lh
        d.text((x + (w - tw) / 2, ty), txt, font=f, fill=col)


def capa_libreta(lienzo, cfg, t, ini, fin, medios, cache, W, H):
    """Díptico tipo libreta de espiral: dos páginas con secuencias de imágenes que se alternan."""
    x, y, w, h = caja_px(cfg["caja"], W, H)
    gap = int(cfg.get("lomo", 0.035) * lado_base(W))
    pw = (w - gap) // 2
    iv = cfg.get("intervalo", 0.13)
    for lado, seq, des in (("izq", cfg["izq"], 0.0), ("der", cfg["der"], cfg.get("desfase", iv / 2))):
        k = int((t - ini + des) / iv) % len(seq)
        img = filtro(cubrir(medios.imagen(seq[k]), pw, h), cfg)
        px = x if lado == "izq" else x + pw + gap
        lienzo.paste(img, (px, y))
    # lomo y espiral
    d = ImageDraw.Draw(lienzo)
    d.rectangle([x + pw, y, x + pw + gap, y + h], fill=hex2rgb(cfg.get("color_lomo", "#EDEBE6")))
    n = cfg.get("anillos", 9)
    cx = x + pw + gap / 2
    lw = max(2, int(lado_base(W) * 0.0035))
    for i in range(n):
        cy = y + h * (i + 0.5) / n
        # agujeros en el borde de cada página y aro metálico que los une por encima del lomo
        hr = max(2, gap * 0.12)
        for hx in (x + pw - gap * 0.35, x + pw + gap + gap * 0.35):
            d.ellipse([hx - hr, cy - hr, hx + hr, cy + hr], fill=(35, 35, 35, 255))
        x0, x1 = x + pw - gap * 0.35, x + pw + gap + gap * 0.35
        d.arc([x0, cy - gap * 0.45, x1, cy + gap * 0.25], 180, 360, fill=(70, 70, 72, 255), width=lw)
        d.arc([x0 + 1, cy - gap * 0.45 + 2, x1 - 1, cy + gap * 0.25], 200, 250, fill=(200, 200, 205, 255), width=max(1, lw // 2))


def capa_rejilla(lienzo, cfg, t, ini, fin, medios, cache, fuentes, W, H):
    """Collage 3x3: las celdas aparecen una a una alrededor de un centro negro con la frase."""
    x, y, w, h = caja_px(cfg.get("caja", [0, 0, 1, 1]), W, H)
    cols, rows = cfg.get("columnas", 3), cfg.get("filas", 3)
    g = int(cfg.get("hueco", 0.004) * lado_base(W))
    cw, ch = (w - g * (cols - 1)) // cols, (h - g * (rows - 1)) // rows
    celdas = cfg["celdas"]
    orden = cfg.get("orden", [6, 3, 0, 1, 2, 5, 8, 7])  # índices 0..8 en lectura; 4 = centro
    iv = cfg.get("intervalo", 1.1)
    desde = cfg.get("desde", 0.6)
    d = ImageDraw.Draw(lienzo)
    for k, cel in enumerate(celdas):
        ti = ini + cel.get("t", desde + k * iv)
        if t < ti:
            continue
        pos = orden[k % len(orden)]
        cx, cy = x + (pos % cols) * (cw + g), y + (pos // cols) * (ch + g)
        spec = {"tipo": cel.get("tipo", "imagen"), "src": cel["src"], "kenburns": cel.get("kenburns", [1.0, 1.08]), "filtro": cfg.get("filtro")}
        img = pintar_fondo(spec, cw, ch, t - ti, 4.0, medios, cache)
        a = ease_out((t - ti) / cfg.get("fundido", 0.15)) if cfg.get("fundido", 0) else 1
        if a < 1:
            base = lienzo.crop((cx, cy, cx + cw, cy + ch)).convert("RGB")
            img = Image.blend(base, img, a)
        lienzo.paste(img, (cx, cy))
        if cel.get("pie") and cfg.get("velo", 0):  # sombra suave abajo de la celda para que el pie se lea sobre pinturas claras
            vl = Image.linear_gradient("L").resize((cw, int(ch * 0.62))).point(lambda v, k=cfg["velo"]: int(v * k * a))
            lienzo.paste(Image.new("RGB", vl.size, (0, 0, 0)), (cx, cy + ch - vl.size[1]), vl)
        if cel.get("pie"):
            f = fuentes.get(cfg.get("fuente_pie", "sans"), cfg.get("tam_pie", 0.026) * lado_base(W))
            lines = cel["pie"].split("/")
            ly = cy + ch * cfg.get("pie_y", 0.62)
            for ln in lines:
                ln = ln.strip()
                d.text((cx + ch * 0.06 if cfg.get("pie_alinear", "izq") == "izq" else cx + (cw - f.getlength(ln)) / 2, ly), ln,
                       font=f, fill=hex2rgb(cfg.get("color_pie", "#FFFFFF")), stroke_width=1, stroke_fill=(0, 0, 0, 90))
                ly += cfg.get("tam_pie", 0.026) * lado_base(W) * 1.1


def capa_pila(lienzo, cfg, t, ini, fin, medios, cache, W, H):
    """Pila de fotos que caen una sobre otra (rotación aleatoria leve, golpe de escala y sombra)."""
    x, y, w, h = caja_px(cfg["caja"], W, H)
    rng = np.random.default_rng(cfg.get("semilla", 11))
    iv = cfg.get("intervalo", 0.35)
    desde = cfg.get("desde", 0.0)
    rot = cfg.get("rotacion", 7)
    for k, src in enumerate(cfg["fotos"]):
        a = rng.uniform(-rot, rot); dx = rng.uniform(-0.05, 0.05) * w; dy = rng.uniform(-0.04, 0.04) * h
        ti = ini + desde + k * iv
        if t < ti:
            continue
        p = ease_out((t - ti) / cfg.get("caida", 0.14))
        sc = lerp(cfg.get("escala_inicial", 1.12), 1.0, p)
        img = filtro(cubrir(medios.imagen(src), int(w * sc), int(h * sc)), cfg).convert("RGBA")
        borde = int(cfg.get("borde", 0.0) * lado_base(W))
        if borde:
            b = Image.new("RGBA", (img.width + 2 * borde, img.height + 2 * borde), hex2rgb(cfg.get("color_borde", "#FFFFFF")))
            b.paste(img, (borde, borde)); img = b
        img = img.rotate(a, resample=Image.BICUBIC, expand=True)
        if p < 1:
            img.putalpha(img.getchannel("A").point(lambda v: int(v * min(1, p * 2))))
        cx, cy = x + w / 2 + dx, y + h / 2 + dy
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(img.getchannel("A").point(lambda v: int(v * 0.35)))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        lienzo.alpha_composite(sh, (int(cx - img.width / 2 + 6), int(cy - img.height / 2 + 12)))
        lienzo.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def capa_rect(lienzo, cfg, t, ini, fin, medios, cache, W, H):
    x, y, w, h = caja_px(cfg["caja"], W, H)
    spec = cfg.get("fondo", {"tipo": "color", "color": "#000000"})
    img = pintar_fondo(spec, w, h, t - ini, fin - ini, medios, cache).convert("RGBA")
    img = esquinas(img, int(cfg.get("radio", 0) * lado_base(W)))
    if cfg.get("opacidad", 1) < 1:
        img.putalpha(img.getchannel("A").point(lambda v: int(v * cfg["opacidad"])))
    if cfg.get("sombra", True):
        sh = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x + 4, y + 12, x + w + 4, y + h + 12], fill=(0, 0, 0, 90))
        lienzo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    lienzo.alpha_composite(img, (x, y))


# ----------------------------------------------------------------------------- acabado
class Acabado:
    def __init__(self, cfg, W, H, fps):
        self.c = cfg or {}
        self.W, self.H = W, H
        rng = np.random.default_rng(7)
        g = self.c.get("grano", 0)
        self.granos = []
        if g:
            for _ in range(6):
                n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
                n = np.array(Image.fromarray(np.clip(n * 40 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) - 128
                self.granos.append(n[..., None] * g * 2.2)
        v = self.c.get("vineta", 0)
        self.vin = None
        if v:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
            self.vin = (1 - v * np.clip(r - 0.25, 0, 1) ** 1.6 * 1.8)[..., None]
        self.fps = fps

    def aplicar(self, img, n):
        if not self.granos and self.vin is None and not self.c.get("parpadeo") and not self.c.get("desenfoque"):
            return img
        if self.c.get("desenfoque"):
            img = img.filter(ImageFilter.GaussianBlur(self.c["desenfoque"]))
        a = np.asarray(img).astype(np.float32)
        if self.vin is not None:
            a *= self.vin
        if self.granos:
            a += self.granos[n % len(self.granos)]
        if self.c.get("parpadeo"):
            a *= 1 + self.c["parpadeo"] * math.sin(n * 2.3) * math.sin(n * 0.71)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ----------------------------------------------------------------------------- render
class Proyecto:
    def __init__(self, ruta, escala=1.0, formato=None):
        self.ruta = ruta
        self.base_dir = os.path.dirname(os.path.abspath(ruta))
        self.p = json.load(open(ruta))
        L = self.p["lienzo"]
        if formato or L.get("formato"):  # --formato o "lienzo": {"formato": "16:9"} mandan sobre w/h
            L["w"], L["h"] = tam_formato(formato or L["formato"])
        self.CW, self.CH = int(L.get("w", 1080) * escala) // 2 * 2, int(L.get("h", 1920) * escala) // 2 * 2
        self.horiz = self.CW > self.CH
        self.fps = L.get("fps", 30)
        self.dur = L["dur"]
        # "horizontal": {...} en el marco global, en una escena o en una capa = valores solo para lienzo apaisado
        for d in [self.p.get("marco", {})] + [x for e in self.p["escenas"] for x in [e, e.get("marco", {})] + e.get("capas", [])]:
            extra = d.pop("horizontal", None)
            if self.horiz and extra:
                d.update(extra)
        self.marco_global = self.p.get("marco", {"tipo": "completo"})
        self.fuentes = Fuentes(self.p.get("fuentes"), self.base_dir)
        self.medios = Medios(self.base_dir)
        self.cache = {}
        ctx = {"fuentes": self.fuentes, "alineador": None}
        wj = self.p.get("words")
        if wj:
            rp = wj if os.path.isabs(wj) else os.path.join(self.base_dir, wj)
            if os.path.exists(rp):
                ctx["alineador"] = Alineador(leer_words(rp))
            else:
                print(f"aviso: no existe {rp}", file=sys.stderr)
        self.ctx = ctx
        self.escenas = []
        self.acabados = {}
        for e in self.p["escenas"]:
            e["_marco"] = self.calc_marco(e.get("marco", self.marco_global))
            W, H = e["_marco"][2], e["_marco"][3]
            e["_base"] = None
            if self.horiz:  # la banda conserva su proporción (se mide contra su ancho); lo demás, contra el lado corto
                e["_base"] = W if e.get("marco", self.marco_global).get("tipo") == "banda" else min(W, H)
            ctx["base"] = e["_base"]
            capas = []
            for c in e.get("capas", []):
                if c["tipo"] == "texto":
                    capas.append(("texto", CapaTexto(c, ctx, e["inicio"], e["fin"], W, H)))
                else:
                    capas.append((c["tipo"], c))
            ac = json.dumps(e.get("acabado", self.p.get("acabado", {})), sort_keys=True) + f"{W}x{H}"
            if ac not in self.acabados:
                self.acabados[ac] = Acabado(e.get("acabado", self.p.get("acabado")), W, H, self.fps)
            e["_acabado"] = self.acabados[ac]
            self.escenas.append((e, capas))
        self.color_lienzo = hex2rgb(L.get("fondo", "#000000"))[:3]

    def calc_marco(self, m):
        """completo = toda la pantalla; banda = franja horizontal centrada sobre negro; caja = rectángulo libre."""
        if m.get("tipo") == "banda":
            alto = m.get("alto", 0.317)
            bh = int(alto * self.CH) // 2 * 2
            if self.horiz:  # misma proporción que en 9:16 (ancho / alto·16/9), tan grande como quepa y centrada
                r = 9 / (16 * alto)
                bh = min(self.CH, int(self.CW / r)) // 2 * 2
                bw = min(self.CW, int(bh * r)) // 2 * 2
                return ((self.CW - bw) // 2, (self.CH - bh) // 2, bw, bh)
            return (0, int(m.get("y", (1 - alto) / 2) * self.CH), self.CW, bh)
        if m.get("tipo") == "caja":
            bx, by, bw, bh = m["caja"]
            return (int(bx * self.CW), int(by * self.CH), int(bw * self.CW) // 2 * 2, int(bh * self.CH) // 2 * 2)
        return (0, 0, self.CW, self.CH)

    def escena_en(self, t):
        for e, capas in self.escenas:
            if e["inicio"] <= t < e["fin"]:
                return e, capas
        return None, None

    def cuadro(self, n):
        t = n / self.fps
        canvas = Image.new("RGB", (self.CW, self.CH), self.color_lienzo)
        e, capas = self.escena_en(t)
        if e is None:
            return canvas
        mx, my, W, H = e["_marco"]
        global BASE_ESCENA
        BASE_ESCENA = e["_base"]
        tl = t - e["inicio"]
        dur = e["fin"] - e["inicio"]
        # fondo; si hay varios y alternar=palabra, cambia con cada palabra nueva
        fondos = e.get("fondos") or [e.get("fondo", {"tipo": "color", "color": "#000000"})]
        idx = 0
        txt_caps = [c for k, c in capas if k == "texto"]
        alt = e.get("alternar")
        if alt == "palabra" and txt_caps:
            idx = max(0, txt_caps[0].palabras_visibles(t) - 1) % len(fondos)
        elif isinstance(alt, (int, float)):
            idx = int(tl / alt) % len(fondos)
        fspec = fondos[idx]
        lienzo = pintar_fondo(fspec, W, H, tl, dur, self.medios, self.cache).convert("RGBA").copy()
        for kind, c in capas:
            if kind == "texto":
                cols = c.c.get("color_por_fondo")
                c.c["_color_actual"] = cols[idx % len(cols)] if cols else None
                vis = c.c.get("visible")
                if vis and not (vis[0] <= tl < vis[1]):
                    continue
                c.dibujar(lienzo, t)
                continue
            vis = c.get("visible")
            if vis and not (vis[0] <= tl < vis[1]):
                continue
            if kind == "imagen":
                capa_imagen(lienzo, c, t, e["inicio"], e["fin"], self.medios, self.cache, W, H)
            elif kind == "patron":
                capa_patron(lienzo, c, self.fuentes, W, H)
            elif kind == "libreta":
                capa_libreta(lienzo, c, t, e["inicio"], e["fin"], self.medios, self.cache, W, H)
            elif kind == "rejilla":
                capa_rejilla(lienzo, c, t, e["inicio"], e["fin"], self.medios, self.cache, self.fuentes, W, H)
            elif kind == "pila":
                capa_pila(lienzo, c, t, e["inicio"], e["fin"], self.medios, self.cache, W, H)
            elif kind == "rect":
                capa_rect(lienzo, c, t, e["inicio"], e["fin"], self.medios, self.cache, W, H)
        img = e["_acabado"].aplicar(lienzo.convert("RGB"), n)
        # transición de entrada
        tr = e.get("entrada")
        if tr:
            k = tl / max(0.001, tr.get("dur", 0.2))
            if k < 1:
                if tr["tipo"] == "fundido":
                    img = Image.blend(Image.new("RGB", img.size, hex2rgb(tr.get("color", "#000000"))[:3]), img, ease_out(k))
                elif tr["tipo"] == "flash":
                    img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 1 - k)
        r = int(e.get("marco", self.marco_global).get("radio", 0) * min(self.CW, self.CH))
        if r:
            img = esquinas(img, r)
            canvas.paste(img, (mx, my), img)
        else:
            canvas.paste(img, (mx, my))
        return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--escala", type=float, default=1.0, help="0.5 para previas rápidas")
    ap.add_argument("--desde", type=float, default=0.0)
    ap.add_argument("--hasta", type=float, default=None)
    ap.add_argument("--cuadro", type=float, default=None, help="renderiza solo el cuadro en ese segundo (PNG)")
    ap.add_argument("--formato", default=None, help="9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO (por defecto el del proyecto)")
    a = ap.parse_args()
    P = Proyecto(a.proyecto, a.escala, a.formato)
    if a.cuadro is not None:
        P.cuadro(int(round(a.cuadro * P.fps))).save(a.out)
        print(a.out)
        return
    n0 = int(a.desde * P.fps)
    n1 = int((a.hasta if a.hasta is not None else P.dur) * P.fps)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{P.CW}x{P.CH}", "-r", str(P.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-an", a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        pr.stdin.write(P.cuadro(n).tobytes())
        if n % 60 == 0:
            print(f"\r{n / P.fps:6.2f}s / {n1 / P.fps:.2f}s", end="", file=sys.stderr, flush=True)
    pr.stdin.close(); pr.wait()
    print(f"\nlisto: {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
