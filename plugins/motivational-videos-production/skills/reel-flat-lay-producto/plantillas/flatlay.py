#!/usr/bin/env python3
"""Plantilla «flat lay de producto»: compone por código objetos recortados (PNG con alfa)
sobre color sólido, con sombras creíbles, entradas por stop-motion/deslizamiento/caída,
texto secuencial, logotipo ancla y transición de mosaico de celdas.

Uso:
  python3 flatlay.py escena.json                 # render completo -> video mudo + eventos.json
  python3 flatlay.py escena.json --preview 0.33  # 1/3 de resolución para iterar rápido
  python3 flatlay.py escena.json --frame 4.2     # un cuadro suelto a PNG (revisión)
  python3 flatlay.py escena.json --hoja hoja.jpg [--cada 0.7]   # hoja de cuadros (repítela con --formato 16:9)
  python3 flatlay.py escena.json --salida ruta.mp4
  python3 flatlay.py escena.json --formato 16:9  # horizontal 1920x1080 (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO)

Formato: "salida": {"ancho", "alto"} o "salida": {"formato": "16:9"} o --formato (que manda). Los anchos de
objeto y de logo son fracción del lado corto y los textos se miden igual en los dos formatos. En horizontal
la disposición se transpone (lo de arriba pasa a la izquierda: x<->y), cada objeto se limita al 62 % del
alto y el mosaico pasa de 8x14 a 14x8. Un objeto o texto puede fijar lo suyo con "horizontal": {"x", "y", ...}.

Todo se controla desde el JSON (ver escena_ejemplo.json y SKILL.md). Las rutas del JSON
son relativas a la carpeta del propio JSON.
"""
import json, math, os, random, subprocess, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


# ----------------------------------------------------------------- utilidades
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


def unidad(W, H):
    """Base de tamaños de texto y sombras: el alto en vertical; en horizontal, lado corto x 16/9."""
    return H if H > W else min(W, H) * 16 / 9


def ease_out_back(p, s=1.4):
    p -= 1
    return p * p * ((s + 1) * p + s) + 1


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def fuente(nombre, px):
    cands = [nombre, os.path.join(FUENTES, nombre), os.path.join(FUENTES, nombre + ".ttf")]
    for c in cands:
        if c and os.path.isfile(c):
            return ImageFont.truetype(c, px)
    try:  # nombre de familia instalada
        p = subprocess.run(["fc-match", "-f", "%{file}", nombre], capture_output=True, text=True).stdout
        if p and os.path.isfile(p):
            return ImageFont.truetype(p, px)
    except Exception:
        pass
    return ImageFont.truetype(os.path.join(FUENTES, "InstrumentSerif-Regular.ttf"), px)


# ----------------------------------------------------------------- fondo
def hacer_fondo(cfg, W, H, seed=7):
    """Color sólido + viñeta + ruido/textura. Devuelve RGB uint8 (H,W,3)."""
    rng = np.random.default_rng(seed)
    base = np.array(hex2rgb(cfg.get("color", "#851622")), np.float32)
    img = np.ones((H, W, 3), np.float32) * base
    tex = cfg.get("textura", "papel")
    if tex == "papel":  # fibra fina + manchas grandes muy suaves
        fino = rng.normal(0, 1, (H, W)).astype(np.float32)
        grueso = np.array(Image.fromarray((rng.random((H // 40 + 2, W // 40 + 2)) * 255).astype(np.uint8))
                          .resize((W, H), Image.BICUBIC), np.float32) / 255 - 0.5
        img *= (1 + cfg.get("ruido", 0.025) * fino[..., None] + 0.04 * grueso[..., None])
    elif tex == "tela":  # trama ortogonal + arrugas suaves
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        trama = 0.5 * np.sin(x * 1.9) * np.sin(y * 1.9)
        arr = np.array(Image.fromarray((rng.random((H // 160 + 2, W // 160 + 2)) * 255).astype(np.uint8))
                       .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W / 40)), np.float32) / 255 - 0.5
        img *= (1 + 0.02 * trama[..., None] + 0.22 * arr[..., None] + cfg.get("ruido", 0.02) * rng.normal(0, 1, (H, W, 1)))
    elif cfg.get("ruido", 0) > 0:
        img *= (1 + cfg["ruido"] * rng.normal(0, 1, (H, W, 1)))
    ll = cfg.get("luz_lateral", 0)      # ventana arriba a la izquierda: la tela se apaga hacia la esquina contraria
    if ll > 0:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        img *= (1 + ll * (0.5 - 0.5 * (x / W + y / H)) * 2)[..., None]
    v = cfg.get("vineta", 0.12)
    if v > 0:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        img *= (1 - v * np.clip(r, 0, 1) ** 1.8)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------- objetos
class Sprites:
    """Carga PNG con alfa, escala/rota con caché y fabrica sus sombras."""

    def __init__(self, base_dir, catalogo, W, alto_max=None):
        self.W = W            # base de los anchos: lado corto del cuadro (= ancho en vertical)
        self.alto_max = alto_max  # tope de alto en px (solo en horizontal)
        self.src = {}
        for k, v in catalogo.items():
            ruta = v if isinstance(v, str) else v["png"]
            im = Image.open(os.path.join(base_dir, ruta)).convert("RGBA")
            bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
            self.src[k] = im.crop(bb) if bb else im
        self.cache = {}

    def get(self, oid, ancho_frac, rot, tope=None):
        tope = tope * self.alto_max / 0.62 if tope and self.alto_max else self.alto_max   # "alto_max" del objeto: para uno acostado, que sí cabe más largo
        key = (oid, round(ancho_frac * self.W), round(rot * 2) / 2, tope)
        if key not in self.cache:
            im = self.src[oid]
            w = max(2, key[1])
            h = max(2, round(im.height * w / im.width))
            if tope and h > tope:  # objeto alto en cuadro apaisado: se encoge entero
                w, h = max(2, round(w * tope / h)), int(tope)
            im = im.resize((w, h), Image.LANCZOS)
            if key[2]:
                im = im.rotate(key[2], resample=Image.BICUBIC, expand=True)
            self.cache[key] = im
            if len(self.cache) > 400:
                self.cache.pop(next(iter(self.cache)))
        return self.cache[key]


def sombra(alpha, blur, opac, color):
    """alpha: L. Devuelve RGBA de sombra con margen = 3*blur."""
    m = int(blur * 3) + 2
    a = Image.new("L", (alpha.width + 2 * m, alpha.height + 2 * m), 0)
    a.paste(alpha, (m, m))
    if blur > 0:
        a = a.filter(ImageFilter.GaussianBlur(blur))
    a = a.point(lambda v: int(v * opac))
    s = Image.new("RGBA", a.size, color + (0,))
    s.putalpha(a)
    return s, m


def pegar_objeto(canvas, spr, cx, cy, luz, bg_rgb, elev=1.0, opac=1.0, H=1920):
    """Pega sprite centrado en (cx,cy) px con sombra de caída + sombra de contacto.
    elev>1 = objeto levantado (sombra más lejos y difusa)."""
    ang = math.radians(luz.get("angulo", 135))  # dirección hacia donde cae la sombra (grados, 0 = derecha, 90 = abajo)
    dist = luz.get("distancia", 0.012) * H * elev
    dx, dy = math.cos(ang) * dist, math.sin(ang) * dist
    col = tuple(int(c * luz.get("tono", 0.25)) for c in bg_rgb)  # sombra = fondo oscurecido (más creíble que negro)
    alpha = spr.getchannel("A")
    if opac < 1:
        alpha = alpha.point(lambda v: int(v * opac))
    # sombra de caída (suave)
    s, m = sombra(alpha, luz.get("blur", 0.012) * H * (0.6 + 0.4 * elev), luz.get("opacidad", 0.45) * opac / elev ** 0.5, col)
    canvas.alpha_composite(s, (int(cx - spr.width / 2 - m + dx), int(cy - spr.height / 2 - m + dy)))
    # sombra de contacto (dura y cercana) — se desvanece si el objeto está levantado
    co = luz.get("contacto", 0.55) * opac * clamp(2 - elev, 0, 1)
    if co > 0.01:
        s2, m2 = sombra(alpha, luz.get("blur_contacto", 0.003) * H, co, col)
        canvas.alpha_composite(s2, (int(cx - spr.width / 2 - m2 + dx * 0.25), int(cy - spr.height / 2 - m2 + dy * 0.25)))
    o = spr if opac >= 1 else Image.merge("RGBA", (*spr.split()[:3], alpha))
    canvas.alpha_composite(o, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


def estado_objeto(o, t, cfg, W, H, frame_anim):
    """Devuelve (x, y, rot, escala, elev, opac) o None si no se ve."""
    t_in = o.get("entra", 0.0)
    t_out = o.get("sale", 1e9)
    if t < t_in or t >= t_out:
        return None
    x, y, rot = o.get("x", 0.5) * W, o.get("y", 0.5) * H, o.get("rot", 0.0)
    esc, elev, opac = 1.0, 1.0, 1.0
    if o.get("giro"):                    # deriva lenta de rotación (grados por segundo): el objeto nunca queda congelado
        rot += o["giro"] * (t - t_in)
    modo = o.get("entrada", "pop")
    dur = o.get("dur_entrada", {"pop": 0, "deslizar": 0.45, "caer": 0.3, "girar": 0.4}.get(modo, 0.3))
    p = 1.0 if dur <= 0 else clamp((t - t_in) / dur)
    if t_out < 1e8 and o.get("dur_salida") and t > t_out - o["dur_salida"]:   # sale resbalando, acelerando
        q = clamp((t - t_out + o["dur_salida"]) / o["dur_salida"]) ** 2.2
        ox, oy = {"izquierda": (-1, 0), "derecha": (1, 0), "arriba": (0, -1), "abajo": (0, 1)}[o.get("hacia", "derecha")]
        x += ox * q * W * 1.1; y += oy * q * H * 1.1
    if cfg.get("stopmotion", True) and dur > 0:  # cuantiza la animación a fps de stop-motion (12 por defecto)
        fa = cfg.get("fps_animacion", 12)
        p = clamp(math.floor((t - t_in) * fa) / max(1, dur * fa))
    if modo == "deslizar" and p < 1:
        d = o.get("desde", "izquierda")
        e = ease_out_back(p, 1.1) if o.get("rebote", True) else ease_out_cubic(p)
        off = {"izquierda": (-1, 0), "derecha": (1, 0), "arriba": (0, -1), "abajo": (0, 1)}[d]
        # distancia justa para empezar fuera de cuadro (no más: con stop-motion cada paso debe verse)
        media = o.get("ancho", 0.3) * min(W, H) * 0.75
        dist = {"izquierda": x + media, "derecha": W - x + media, "arriba": y + media * 1.6, "abajo": H - y + media * 1.6}[d]
        x += off[0] * dist * (1 - e)
        y += off[1] * dist * (1 - e)
        rot += o.get("rot_entrada", 6) * (1 - e) * (1 if off[0] + off[1] > 0 else -1)
    elif modo == "caer" and p < 1:
        e = ease_out_cubic(p)
        esc = 1 + 0.10 * (1 - e)
        elev = 1 + 1.6 * (1 - e)
        opac = clamp(p * 3)
    elif modo == "girar" and p < 1:
        e = ease_out_back(p)
        rot += 25 * (1 - e)
        esc = 0.85 + 0.15 * e
    # «hervor» de stop-motion: micro-desplazamientos que cambian cada 1/12 s
    j = cfg.get("hervor_px", 1.5)
    if j > 0 and cfg.get("stopmotion", True):
        r = random.Random(zlib.crc32(f"{o['id']}|{o.get('x')}|{o.get('y')}|{frame_anim}".encode()))
        x += r.uniform(-j, j) * min(W, H) / 1080
        y += r.uniform(-j, j) * min(W, H) / 1080
        rot += r.uniform(-0.25, 0.25)
    return x, y, rot, esc, elev, opac


# ----------------------------------------------------------------- texto
def dibujar_texto(canvas, tx, W, H):
    U = unidad(W, H)
    f = fuente(tx.get("fuente", "InstrumentSerif-Regular.ttf"), int(tx.get("tam", 0.034) * U))
    d = ImageDraw.Draw(canvas)
    lineas = []
    maxw = tx.get("ancho_max", 0.8) * W
    for parrafo in tx["texto"].split("\n"):
        actual = ""
        for palabra in parrafo.split():
            prueba = (actual + " " + palabra).strip()
            if d.textlength(prueba, font=f) <= maxw or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        lineas.append(actual)
    asc, desc = f.getmetrics()
    lh = (asc + desc) * tx.get("interlineado", 1.05)
    y0 = tx.get("y", 0.5) * H - lh * len(lineas) / 2
    col = hex2rgb(tx.get("color", "#FFFFFF"))
    alfa = int(255 * tx.get("_opac", 1.0))
    capa = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    tr = tx.get("tracking", 0.0) * f.size
    for i, ln in enumerate(lineas):
        if tr:
            ancho = sum(dc.textlength(ch, font=f) for ch in ln) + tr * (len(ln) - 1)
        else:
            ancho = dc.textlength(ln, font=f)
        al = tx.get("alinear", "centro")
        x = {"centro": tx.get("x", 0.5) * W - ancho / 2, "izquierda": tx.get("x", 0.1) * W,
             "derecha": tx.get("x", 0.9) * W - ancho}[al]
        y = y0 + i * lh
        if tr:
            for ch in ln:
                dc.text((x, y), ch, font=f, fill=col + (alfa,))
                x += dc.textlength(ch, font=f) + tr
        else:
            dc.text((x, y), ln, font=f, fill=col + (alfa,))
    so = tx.get("sombra", 0.35)
    if so > 0:  # sombra difusa para legibilidad sobre fondos claros
        a = capa.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, U * 0.002)))
        sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * so)))
        canvas.alpha_composite(sh, (0, int(U * 0.0012)))
    canvas.alpha_composite(capa)


# ----------------------------------------------------------------- mosaico
def mascara_mosaico(W, H, cols, filas, p, seed=3, sesgo=(0.0, 0.0)):
    """Máscara L (255 = imagen nueva) con celdas activadas según progreso p (0..1),
    orden aleatorio con sesgo hacia una esquina (sesgo = (sx, sy) en -1..1)."""
    rng = random.Random(seed)
    celdas = [(c, f) for f in range(filas) for c in range(cols)]
    def prioridad(cf):
        c, f = cf
        u, v = c / max(1, cols - 1) * 2 - 1, f / max(1, filas - 1) * 2 - 1
        return rng.random() + 0.6 * (-(u * sesgo[0] + v * sesgo[1]))
    orden = sorted(celdas, key=prioridad)
    n = int(round(p * len(orden)))
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    cw, ch = W / cols, H / filas
    for c, f in orden[:n]:
        d.rectangle([int(c * cw), int(f * ch), int((c + 1) * cw) - 1, int((f + 1) * ch) - 1], fill=255)
    return m


def dibujar_reticula(canvas, cols, filas, color=(0, 0, 0), alfa=0.35, grosor=2):
    W, H = canvas.size
    capa = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    a = int(255 * alfa)
    for c in range(1, cols):
        x = int(c * W / cols)
        d.line([(x, 0), (x, H)], fill=color + (a,), width=grosor)
    for f in range(1, filas):
        y = int(f * H / filas)
        d.line([(0, y), (W, y)], fill=color + (a,), width=grosor)
    canvas.alpha_composite(capa)


# ----------------------------------------------------------------- render
class Render:
    def __init__(self, ruta_json, escala=1.0, formato=None):
        self.base = os.path.dirname(os.path.abspath(ruta_json))
        self.cfg = json.load(open(ruta_json))
        s = self.cfg["salida"]
        if formato or s.get("formato"):  # --formato o "salida": {"formato": "16:9"} mandan sobre ancho/alto
            s["ancho"], s["alto"] = tam_formato(formato or s["formato"])
        self.W, self.H = int(s.get("ancho", 1080) * escala) // 2 * 2, int(s.get("alto", 1920) * escala) // 2 * 2
        self.fps = s.get("fps", 30)
        self.dur = s["duracion"]
        self.ritmo = self.cfg.get("ritmo", {})
        bpm = self.ritmo.get("bpm", 0)
        self.tb = 60.0 / bpm if bpm else None
        self.off = self.ritmo.get("desfase", 0.0)
        self.horiz = self.W > self.H * 1.2
        self.corto = min(self.W, self.H)
        self.U = unidad(self.W, self.H)
        self.spr = Sprites(self.base, self.cfg.get("objetos", {}), self.corto, 0.62 * self.H if self.horiz else None)
        self.fondos = {}
        self.escenas = self.cfg["escenas"]
        self._adaptar_formato()
        self._resolver_tiempos()

    def _adaptar_formato(self):
        """Horizontal: aplica "horizontal": {...} de cada objeto/texto; a los objetos colocados a mano que no lo
        traen les transpone la posición (x<->y): lo que rodeaba al texto arriba y abajo lo rodea a los lados."""
        tr = self.cfg["salida"].get("transponer", True)
        txs = self.cfg.get("textos", []) + ([self.cfg["logo"]] if self.cfg.get("logo") else [])
        for e in self.escenas:
            txs += e.get("textos", [])
            for o in e.get("objetos", []) + [it for it in e.get("secuencia", []) if isinstance(it, dict)]:
                extra = o.pop("horizontal", None)
                if not self.horiz:
                    continue
                if extra:
                    o.update(extra)
                elif tr and "x" in o and "y" in o:
                    o["x"], o["y"] = o["y"], o["x"]
        for tx in txs:
            extra = tx.pop("horizontal", None)
            if self.horiz and extra:
                tx.update(extra)

    def _reticula(self, tr):
        """Columnas y filas del mosaico con celdas casi cuadradas; en horizontal `columnas` cuenta el lado corto."""
        cols = tr.get("columnas", 9)
        if "filas" in tr:
            return cols, tr["filas"]
        if self.horiz:
            return round(cols * self.W / self.H), cols
        return cols, round(cols * self.H / self.W)

    def T(self, v):
        """Acepta segundos (número) o tiempos de compás («b12» = tiempo 12)."""
        if isinstance(v, str) and v.startswith("b"):
            if not self.tb:
                raise ValueError("Usa ritmo.bpm para tiempos en compás")
            return self.off + float(v[1:]) * self.tb
        return float(v)

    def _resolver_tiempos(self):
        for e in self.escenas:
            e["inicio"], e["fin"] = self.T(e["inicio"]), self.T(e["fin"])
            # modo «uno_por_tiempo»: genera la lista de objetos que se reemplazan en cada golpe
            if e.get("modo") == "uno_por_tiempo":
                sec = e["secuencia"]
                paso = self.T(e.get("paso", "b1")) - (self.off if isinstance(e.get("paso", "b1"), str) else 0)
                t = e["inicio"]
                objs = []
                for it in sec:
                    it = dict(it) if isinstance(it, dict) else {"id": it}
                    n = it.pop("tiempos", 1)
                    d = paso * n
                    it.setdefault("x", 0.5); it.setdefault("y", e.get("y_objeto", 0.48))
                    it["entra"], it["sale"] = t, min(t + d, e["fin"])
                    it.setdefault("entrada", "pop")
                    objs.append(it)
                    t += d
                e["objetos"] = objs
            for o in e.get("objetos", []):
                o["entra"] = self.T(o.get("entra", e["inicio"]))
                if "sale" in o:
                    o["sale"] = self.T(o["sale"])
        for tx in self.cfg.get("textos", []):
            tx["inicio"], tx["fin"] = self.T(tx["inicio"]), self.T(tx["fin"])
        lg = self.cfg.get("logo")
        if lg:
            lg["inicio"], lg["fin"] = self.T(lg.get("inicio", 0)), self.T(lg.get("fin", 1e9))

    def fondo(self, e):
        f = dict(self.cfg.get("fondo", {}))
        f.update(e.get("fondo", {}))
        k = json.dumps(f, sort_keys=True)
        if k not in self.fondos:
            self.fondos[k] = (Image.fromarray(hacer_fondo(f, self.W, self.H)).convert("RGBA"), hex2rgb(f.get("color", "#851622")))
        return self.fondos[k]

    def escena_en(self, e, t, frame_anim):
        bg, bgc = self.fondo(e)
        ck = None
        luz = dict(self.cfg.get("luz", {}))
        luz.update(e.get("luz", {}))
        ani = dict(self.ritmo)
        ani.update(e.get("animacion", {}))
        vis = []
        for o in e.get("objetos", []):
            st = estado_objeto(o, t, ani, self.W, self.H, frame_anim)
            if st:
                vis.append((o.get("z", 0), o, st))
        vis.sort(key=lambda v: v[0])
        ck = repr((e["inicio"], [(o["id"], [round(z, 2) for z in st]) for _, o, st in vis]))   # si nada se movió, reutiliza el cuadro
        if getattr(self, "_ult", (None,))[0] == ck:
            return self._ult[1].copy()
        c = bg.copy()
        for _, o, (x, y, rot, esc, elev, opac) in vis:
            ancho = o.get("ancho", 0.3) * esc
            spr = self.spr.get(o["id"], ancho, rot, o.get("alto_max"))
            pegar_objeto(c, spr, x, y, luz, bgc, elev, opac, self.U)
        self._ult = (ck, c.copy())
        if e.get("textos"):
            self._ult = (None,)
        for tx in e.get("textos", []):  # textos propios de la escena (p. ej. tarjeta final)
            dibujar_texto(c, tx, self.W, self.H)
        return c

    def cuadro(self, t):
        fa = self.ritmo.get("fps_animacion", 12)
        frame_anim = int(t * fa)
        actual = None
        for i, e in enumerate(self.escenas):
            if e["inicio"] <= t < e["fin"]:
                actual = i
        if actual is None:
            actual = len(self.escenas) - 1
        e = self.escenas[actual]
        img = self.escena_en(e, t, frame_anim)
        tr = e.get("transicion", {"tipo": "corte"})
        if tr.get("tipo") == "mosaico" and actual > 0:
            d = tr.get("dur", 1.0)
            p = (t - e["inicio"]) / d
            if p < 1:
                prev = self.escenas[actual - 1]
                pasos = max(1, int(d * tr.get("pasos_por_s", 7.5)))
                pq = math.floor(p * pasos) / pasos  # avanza a saltos (cada 4 cuadros a 7.5 pasos/s)
                vieja = self.escena_en(prev, prev["fin"] - 1e-3, frame_anim)
                cols, filas = self._reticula(tr)
                m = mascara_mosaico(self.W, self.H, cols, filas, pq, tr.get("semilla", 3), tuple(tr.get("sesgo", (0.6, -0.4))))
                img = Image.composite(img, vieja, m)
            if tr.get("reticula", True) and p < 1 + tr.get("reticula_extra", 0.3):
                cols, filas = self._reticula(tr)
                dibujar_reticula(img, cols, filas, alfa=tr.get("reticula_alfa", 0.3),
                                 grosor=max(1, int(self.corto / 700)))
        em = e.get("empuje")            # empuje de cámara muy lento sobre toda la escena
        if em:
            z = em[0] + (em[1] - em[0]) * clamp((t - e["inicio"]) / max(1e-6, e["fin"] - e["inicio"]))
            w, h = self.W / z, self.H / z; x0, y0 = (self.W - w) / 2, (self.H - h) / 2
            img = img.transform((self.W, self.H), Image.AFFINE, (1 / z, 0, x0, 0, 1 / z, y0), resample=Image.BICUBIC)
        # textos globales (secuenciales)
        for tx in self.cfg.get("textos", []):
            if tx["inicio"] <= t < tx["fin"]:
                tx2 = dict(tx)
                fd = tx.get("fundido", 0.0)  # 0 = corte seco (como la referencia)
                if fd > 0:
                    tx2["_opac"] = clamp(min((t - tx["inicio"]) / fd, (tx["fin"] - t) / fd))
                dibujar_texto(img, tx2, self.W, self.H)
        lg = self.cfg.get("logo")
        if lg and lg.get("inicio", 0) <= t < lg.get("fin", 1e9):
            if "png" in lg:
                im = Image.open(os.path.join(self.base, lg["png"])).convert("RGBA")
                w = int(lg.get("ancho", 0.08) * self.corto)
                im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
                img.alpha_composite(im, (int(lg.get("x", 0.5) * self.W - w / 2), int(lg.get("y", 0.91) * self.H - im.height / 2)))
            else:
                dibujar_texto(img, {"texto": lg["texto"], "y": lg.get("y", 0.91), "tam": lg.get("tam", 0.022),
                                    "fuente": lg.get("fuente", "Oswald.ttf"), "color": lg.get("color", "#FFFFFF"),
                                    "tracking": lg.get("tracking", 0.25), "sombra": 0}, self.W, self.H)
        return img.convert("RGB")

    def eventos(self):
        """Lista de eventos para el diseño sonoro (entradas, salidas, transiciones, textos)."""
        ev = []
        for e in self.escenas:
            tr = e.get("transicion", {})
            if tr.get("tipo") == "mosaico":
                ev.append({"t": e["inicio"], "tipo": "mosaico", "dur": tr.get("dur", 1.0)})
            elif e is not self.escenas[0]:
                ev.append({"t": e["inicio"], "tipo": "corte"})
            for o in e.get("objetos", []):
                ev.append({"t": o["entra"], "tipo": "entrada_" + o.get("entrada", "pop"), "id": o["id"]})
        for tx in self.cfg.get("textos", []):
            ev.append({"t": tx["inicio"], "tipo": "texto"})
        return sorted(ev, key=lambda x: x["t"])

    def render(self, salida):
        n = int(round(self.dur * self.fps))
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}",
               "-r", str(self.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(self.cfg["salida"].get("crf", 18)),
               "-pix_fmt", "yuv420p", salida]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(self.cuadro(i / self.fps).tobytes())
            if i % 60 == 0:
                print(f"  cuadro {i}/{n}", flush=True)
        p.stdin.close()
        p.wait()
        json.dump(self.eventos(), open(os.path.splitext(salida)[0] + "_eventos.json", "w"), indent=1)


if __name__ == "__main__":
    ruta = sys.argv[1]
    esc = 1.0
    if "--preview" in sys.argv:
        esc = float(sys.argv[sys.argv.index("--preview") + 1])
    fmt = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    r = Render(ruta, esc, fmt)
    if "--frame" in sys.argv:
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        out = os.path.join(r.base, f"cuadro_{t:05.2f}.png")
        r.cuadro(t).save(out)
        print(out)
    elif "--hoja" in sys.argv:
        paso = float(sys.argv[sys.argv.index("--cada") + 1]) if "--cada" in sys.argv else 0.7
        L, t = [], paso / 2
        while t < r.dur:
            q = r.cuadro(t); q.thumbnail((420, 420) if r.horiz else (250, 445)); ImageDraw.Draw(q).text((4, 3), f"{t:.1f}s", fill=(255, 255, 0)); L.append(np.asarray(q)); t += paso
        c = 5 if r.horiz else 8; L += [np.zeros_like(L[0])] * (-len(L) % c)
        Image.fromarray(np.vstack([np.hstack(L[k:k + c]) for k in range(0, len(L), c)])).save(sys.argv[sys.argv.index("--hoja") + 1], quality=88)
    else:
        out = os.path.abspath(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else os.path.join(r.base, r.cfg["salida"].get("video_mudo", "video_mudo.mp4"))
        r.render(out)
        print(out)
