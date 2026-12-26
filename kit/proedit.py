#!/usr/bin/env python3
"""proedit — motor de edición por código para el estilo "documental de hipercorte".

Lee un EDL en JSON (planos, transiciones, subtítulo acumulativo, gráficos) y escribe un MP4.
Todo es determinista: el mismo EDL da el mismo video.

Uso:
  python3 proedit.py edl.json salida.mp4                 # render completo
  python3 proedit.py edl.json --still 37 cuadro.png      # un cuadro (QA rápido)
  python3 proedit.py edl.json --sheet hoja.jpg --every 6 # hoja de contacto
  python3 proedit.py edl.json salida.mp4 --range 0:120   # solo un tramo
  python3 proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4   # vista previa: mismo encuadre, 4 a 6 veces más rápido
  python3 proedit.py edl.json previa.mp4 --escala 0.4                    # video chico para revisar el ritmo

Requisitos: python3, opencv-python, numpy, pillow, ffmpeg en el PATH.
"""
import shutil
import cv2, numpy as np, json, sys, os, math, random, subprocess, argparse, functools, tempfile, atexit, zlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
# Fuentes que antes se tomaban del sistema (DejaVu, Liberation, Inter Display): van en kit/fonts/sis para que el
# texto salga igual en cualquier máquina. Nunca se sustituye una fuente en silencio.
FONTS_SIS = os.path.join(FONTS, "sis")
_SIS_DIRS = ("/usr/share/fonts", "/usr/local/share/fonts", "/Library/Fonts", "/System/Library/Fonts",
             os.path.expanduser("~/Library/Fonts"), os.path.expanduser("~/.fonts"), "C:/Windows/Fonts")
_sis = {}
def fsis(nombre):
    """Ruta de una fuente «de sistema» por nombre de archivo: primero la copia de kit/fonts/sis, luego el sistema."""
    if nombre not in _sis:
        p = os.path.join(FONTS_SIS, nombre)
        if not os.path.exists(p):
            p = next((os.path.join(r, nombre) for d in _SIS_DIRS if os.path.isdir(d)
                      for r, _, fs in os.walk(d) if nombre in fs), None)
        if p is None:
            raise SystemExit(f"falta la fuente {nombre}: cópiala a {FONTS_SIS} (viene en el repo, carpeta kit/fonts/sis). "
                             "No se sustituye por otra para que el texto no cambie de tamaño ni de forma.")
        _sis[nombre] = p
    return _sis[nombre]

# ----------------------------------------------------------------------------- material
# Los ejemplos de hipercorte nombran su material con la ruta de la máquina donde se hicieron (MEDIA_ORIG). En
# cualquier otra se busca, en este orden: la carpeta de PROEDIT_MEDIA y examples/demo-hipercorte/src (junto al kit).
MEDIA_ORIG = "/home/claude/demo/src"
MEDIA_REPO = os.path.join(os.path.dirname(HERE), "examples", "demo-hipercorte", "src")
def media(path):
    if isinstance(path, str) and path.startswith(MEDIA_ORIG) and not os.path.exists(path):
        for m in (os.environ.get("PROEDIT_MEDIA"), MEDIA_REPO):
            if m and os.path.exists(m.rstrip("/\\") + path[len(MEDIA_ORIG):]):
                return m.rstrip("/\\") + path[len(MEDIA_ORIG):]
        m = os.environ.get("PROEDIT_MEDIA") or MEDIA_REPO
        return m.rstrip("/\\") + path[len(MEDIA_ORIG):]
    return path

def hash_estable(x):
    """Entero de 32 bits que no cambia entre corridas (hash() de Python sí cambia con cada proceso)."""
    import zlib
    return zlib.crc32(repr(x).encode("utf-8")) & 0xffffffff

_imread = cv2.imread
def _imread_media(p, *a, **k):
    return _imread(media(p), *a, **k)
cv2.imread = _imread_media          # los plugins que leen imágenes directo también se reescriben

# ----------------------------------------------------------------------------- velocidad
# El mismo dibujo con menos trabajo. Estas versiones sustituyen a las de NumPy y OpenCV en el motor y en todos los plugins:
#   np.full / np.full_like con un color   se copia un renglón en vez de repartir el color pixel por pixel (idéntico, 30 veces más rápido)
#   cv2.warpPerspective sin perspectiva   es un warpAffine (idéntico, 2 a 6 veces más rápido)
#   cv2.GaussianBlur de sigma grande      se desenfoca una copia reducida y se vuelve a subir (≤ 1 nivel de 255 en 99.9 % de los pixeles)
# PROEDIT_EXACTO=1 en el entorno las apaga, por si quieres comparar.
EXACTO = os.environ.get("PROEDIT_EXACTO") == "1"
_full0, _full_like0, _gauss0, _warpP0 = np.full, np.full_like, cv2.GaussianBlur, cv2.warpPerspective

def _full(shape, fill_value, dtype=None, order="C", **k):
    if k or order != "C" or not isinstance(shape, (tuple, list)) or len(shape) != 3 or np.ndim(fill_value) != 1:
        return _full0(shape, fill_value, dtype, order, **k)
    fila = _full0((1,) + tuple(shape[1:]), fill_value, dtype)
    a = np.empty(shape, fila.dtype)
    a[:] = fila
    return a

def _full_like(a, fill_value, dtype=None, order="K", subok=True, shape=None, **k):
    if k or shape is not None or type(a) is not np.ndarray or a.ndim != 3 or np.ndim(fill_value) != 1:
        return _full_like0(a, fill_value, dtype, order, subok, shape, **k)
    return _full(a.shape, fill_value, a.dtype if dtype is None else dtype)

def _warp_persp(src, M, dsize, dst=None, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0):
    m = np.asarray(M, np.float64)
    if m.shape == (3, 3) and m[2, 2] and dsize:
        n = max(src.shape[0], src.shape[1], *dsize)
        if (abs(m[2, 0]) + abs(m[2, 1])) * n * n < .01 * abs(m[2, 2]):          # la perspectiva mueve menos de 0.01 px
            return cv2.warpAffine(src, m[:2] / m[2, 2], dsize, dst, flags, borderMode, borderValue)
    return _warpP0(src, M, dsize, dst, flags, borderMode, borderValue)

_REDUCE = (32, 24, 16, 12, 8, 6, 4, 3, 2)
@functools.lru_cache(4096)
def _plan_gauss(n, k, s, flot):
    """Un eje de n px, núcleo k (0 = automático) y sigma s -> (px de la copia reducida, núcleo y sigma que le tocan)."""
    if s <= 0:
        s = .3 * ((k - 1) * .5 - 1) + .8
    if k <= 0:
        k = int(round(s * (4 if flot else 3) * 2 + 1)) | 1
    q = next((q for q in _REDUCE if q * (3.2 if flot else 2.5) <= s and n // q >= 16), 1)
    if q == 1:
        return n, k, s, k
    g = cv2.getGaussianKernel(k, s).ravel()
    var = float((g * (np.arange(k) - (k - 1) / 2.0) ** 2).sum())
    n2 = max(1, int(round(n / q)))
    r = n / float(n2)                                          # reducir y volver a subir ya desenfocan (r² - 1) / 4: se descuenta
    s2 = math.sqrt(max(var - (r * r - 1) / 4, .05)) / r
    return n2, int(math.ceil(s2 * 3.5)) * 2 + 1, s2, k

_BORDES_G = {cv2.BORDER_REFLECT_101: cv2.BORDER_REFLECT, cv2.BORDER_REFLECT: cv2.BORDER_REFLECT, cv2.BORDER_REPLICATE: cv2.BORDER_REPLICATE}
def _gauss(src, ksize, sigmaX=0, dst=None, sigmaY=0, borderType=cv2.BORDER_DEFAULT, **k):
    if dst is None and not k and type(src) is np.ndarray and src.ndim in (2, 3) and src.size > 60000 and borderType in _BORDES_G \
            and (src.dtype == np.uint8 or src.dtype == np.float32) and (src.ndim == 2 or src.shape[2] <= 4):
        h, w = src.shape[:2]
        kx, ky = ksize if ksize is not None else (0, 0)
        flot = src.dtype != np.uint8
        w2, kx2, sx2, kx = _plan_gauss(w, int(kx), float(sigmaX), flot)
        h2, ky2, sy2, ky = _plan_gauss(h, int(ky), float(sigmaY if sigmaY > 0 else sigmaX), flot)
        if (w2 < w or h2 < h) and h * w * (kx + ky) > 1e7:                  # lo chico sale más barato directo
            im = cv2.resize(src, (w2, h2), interpolation=cv2.INTER_AREA)
            im = _gauss0(im, (kx2, ky2), sx2, sigmaY=sy2, borderType=_BORDES_G[borderType])
            return cv2.resize(im, (w, h), interpolation=cv2.INTER_LINEAR)
    return _gauss0(src, ksize, sigmaX, dst, sigmaY, borderType, **k)

if not EXACTO:
    np.full, np.full_like, cv2.GaussianBlur, cv2.warpPerspective = _full, _full_like, _gauss, _warp_persp

def mezcla(a, b, m):
    """a donde m = 0, b donde m = 255: m es una máscara uint8 de uno o tres canales. 3 veces más rápido que en flotante."""
    m3 = m if m.ndim == 3 else cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(b, m3, scale=1 / 255))

def promedio(imgs):
    """Promedio de una serie de imágenes uint8 (generador o lista) por pares: sin acumular en flotante y con log2(n) en memoria."""
    pila = []
    for im in imgs:
        w = 1
        while pila and pila[-1][0] == w:
            im = cv2.addWeighted(pila.pop()[1], .5, im, .5, 0)
            w *= 2
        pila.append((w, im))
    w, im = pila.pop()
    while pila:
        w0, a = pila.pop()
        im = cv2.addWeighted(a, w0 / (w0 + w), im, w / (w0 + w), 0)
        w += w0
    return im

# ----------------------------------------------------------------------------- formato (16:9, 9:16, 1:1, 4:5)
# Todo el motor y los plugins deben componer bien en horizontal y en vertical. Reglas:
#   - tamaños de texto en fracción del lado corto (corto(W, H)) o ajustados al ancho con fit_w;
#   - posiciones dentro de area_segura(W, H) (en vertical deja libre la interfaz de la app);
#   - la composición se decide con fmt(W, H): "h" horizontal, "v" vertical, "c" casi cuadrado.
FORMATOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "4:3": (1440, 1080)}

def fmt(W, H):
    r = W / float(H)
    return "h" if r >= 1.2 else ("v" if r <= 0.85 else "c")

def corto(W, H):
    return min(W, H)

def area_segura(W, H, texto=True):
    """(x0, y0, x1, y1) en fracción del cuadro donde el texto se lee sin que lo tape nada.
    En vertical evita la franja de arriba (cuenta, buscador) y la de abajo (pie, botones) de Reels/TikTok/Shorts."""
    f = fmt(W, H)
    if f == "v":
        return (0.07, 0.13, 0.93, 0.76) if texto else (0.04, 0.06, 0.96, 0.9)
    if f == "c":
        return (0.06, 0.07, 0.94, 0.84)
    return (0.055, 0.08, 0.945, 0.9)

def fit_w(rgba, maxw, maxh=None):
    """Reduce una imagen (texto RGBA, tarjeta) si pasa de maxw (y maxh) px; nunca la agranda."""
    h, w = rgba.shape[:2]
    k = min(1.0, maxw / float(max(w, 1)), (maxh / float(max(h, 1))) if maxh else 1.0)
    if k >= 0.999:
        return rgba
    return cv2.resize(rgba, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA)

# ----------------------------------------------------------------------------- plugins
# Cada archivo kit/fx/*.py puede definir:
#   GFX    = {"nombre": fn(frame, g, lf, W, H, seed, R)}        -> dibuja sobre frame (in place)
#   SHOTS  = {"nombre": fn(R, s, i, k) -> frame BGR uint8}       -> escena completa generada ("scene": "nombre")
#   TRANS  = {"nombre": fn(A, B, i, n, p, seed) -> frame}        -> transición de entrada (tin.type)
#   POST   = {"nombre": fn(frame, p, i, s, R) -> frame}          -> efecto por plano ("post": [{"type": ...}])
# El módulo recibe PE = este módulo (helpers: grade, text_rgba, blit, zoom_blur, rot_blur, dir_blur, quad, warp, EASE...).
PLUGIN_GFX, PLUGIN_SHOTS, PLUGIN_TRANS, PLUGIN_POST = {}, {}, {}, {}
_plugins_loaded = False
def load_plugins():
    global _plugins_loaded
    if _plugins_loaded:
        return
    _plugins_loaded = True
    import importlib.util, glob
    for p in sorted(glob.glob(os.path.join(HERE, "fx", "*.py"))):
        if os.path.basename(p).startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location("proedit_fx_" + os.path.basename(p)[:-3], p)
        m = importlib.util.module_from_spec(spec)
        m.PE = sys.modules[__name__]
        spec.loader.exec_module(m)
        for attr, reg in (("GFX", PLUGIN_GFX), ("SHOTS", PLUGIN_SHOTS), ("TRANS", PLUGIN_TRANS), ("POST", PLUGIN_POST)):
            reg.update(getattr(m, attr, {}))

# ----------------------------------------------------------------------------- utilidades
def hex2bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

EASE = {
    "linear": lambda t: t,
    "in": lambda t: t * t * t,
    "out": lambda t: 1 - (1 - t) ** 3,
    "inout": lambda t: 4 * t * t * t if t < .5 else 1 - (-2 * t + 2) ** 3 / 2,
    "out_expo": lambda t: 1 if t >= 1 else 1 - 2 ** (-10 * t),
    "in_expo": lambda t: 0 if t <= 0 else 2 ** (10 * t - 10),
}

def lerp(a, b, t):
    return a + (b - a) * t

def kf(v, p):
    """valor fijo o [desde, hasta] interpolado con p (0..1)."""
    if isinstance(v, (list, tuple)):
        return lerp(v[0], v[1], p)
    return v

# ----------------------------------------------------------------------------- looks (grade)
# Cada look es un mapa de degradado sobre la luminancia + cuánta mezcla con el color original.
LOOKS = {
    # azul petróleo nocturno: el look base de la referencia
    "teal":   {"stops": [(0, "#04070b"), (0.35, "#0e3a4d"), (0.7, "#3f93ad"), (1, "#d6ecef")], "mix": 0.85, "gamma": 1.05},
    # crema papel: documentos, billetes, nubes claras
    "cream":  {"stops": [(0, "#0a0b0a"), (0.4, "#5b574c"), (0.75, "#bdb6a3"), (1, "#f0ead9")], "mix": 0.9, "gamma": 0.95},
    # casi negro azulado para entrevistas
    "night":  {"stops": [(0, "#020305"), (0.45, "#18242c"), (0.8, "#7b8a8c"), (1, "#e4e6df")], "mix": 0.7, "gamma": 1.15},
    # ámbar / fuego
    "amber":  {"stops": [(0, "#070403"), (0.4, "#7a3a12"), (0.75, "#e39a3c"), (1, "#fff0cf")], "mix": 0.8, "gamma": 1.0},
    # verde fósforo (pantallas, datos)
    "green":  {"stops": [(0, "#020604"), (0.5, "#1c7a55"), (1, "#c9f5dc")], "mix": 0.85, "gamma": 1.0},
    # marca AI Lab School: negro → naranja → blanco
    "ailab":  {"stops": [(0, "#050505"), (0.45, "#8a3a06"), (0.75, "#ff7a1a"), (1, "#fff3e6")], "mix": 0.85, "gamma": 1.0},
    # siluetas: mapa de 3 paradas granate -> naranja -> crema (usar con fx.soft para formas planas)
    "maroon": {"stops": [(0, "#550c27"), (0.5, "#935428"), (1, "#d8c49a")], "mix": 1.0, "gamma": 1.0},
    # muro de capturas en duotono azul petróleo
    "tealwall": {"stops": [(0, "#010206"), (0.25, "#032527"), (0.5, "#296b6a"), (0.75, "#4f968e"), (1, "#b1afa0")], "mix": 1.0, "gamma": 1.0},
    # cohetes / fuego a hora dorada
    "rocket": {"stops": [(0, "#090308"), (0.4, "#574838"), (0.75, "#b4ac97"), (1, "#ffd890")], "mix": 0.55, "gamma": 1.0},
    # archivo en blanco y negro de alto contraste (usar con fx.barrel)
    "bw":     {"stops": [(0, "#000005"), (0.3, "#0f1014"), (0.55, "#878784"), (1, "#d0d0cc")], "mix": 1.0, "gamma": 0.9},
    # papel sepia (manuscritos fuera de la tarjeta-pantalla)
    "sepia":  {"stops": [(0, "#0c0a08"), (0.5, "#797366"), (1, "#d9cfb8")], "mix": 0.9, "gamma": 1.0},
    "none":   None,
}

def build_lut(stops, gamma=1.0):
    xs = np.linspace(0, 1, 256) ** gamma
    pos = [s[0] for s in stops]
    cols = np.array([hex2bgr(s[1]) for s in stops], np.float32)
    lut = np.zeros((256, 1, 3), np.uint8)
    for c in range(3):
        lut[:, 0, c] = np.clip(np.interp(xs, pos, cols[:, c]), 0, 255)
    return lut

_lut_cache = {}
def grade(img, look):
    """look: nombre de LOOKS, o dict {"stops":[[pos,"#hex"],...],"mix":..,"gamma":..},
    o {"poster":{"thr":0.5,"soft":0.04,"lo":"#..","hi":"#.."}} para siluetas de dos tintas."""
    if look is None or look == "none":
        return img
    spec = LOOKS[look] if isinstance(look, str) else look
    if spec is None:
        return img
    key = json.dumps(spec, sort_keys=True)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if "poster" in spec:
        p = spec["poster"]
        if key not in _lut_cache:
            xs = np.linspace(0, 1, 256)
            a = np.clip((xs - p.get("thr", .5)) / max(p.get("soft", .04), 1e-3) + .5, 0, 1)
            lo, hi = np.array(hex2bgr(p["lo"]), np.float32), np.array(hex2bgr(p["hi"]), np.float32)
            lut = (lo[None] * (1 - a[:, None]) + hi[None] * a[:, None]).astype(np.uint8).reshape(256, 1, 3)
            _lut_cache[key] = lut
        return cv2.LUT(cv2.merge([gray, gray, gray]), _lut_cache[key])
    if key not in _lut_cache:
        _lut_cache[key] = build_lut(spec["stops"], spec.get("gamma", 1.0))
    toned = cv2.LUT(cv2.merge([gray, gray, gray]), _lut_cache[key])
    mix = spec.get("mix", 1.0)
    return toned if mix >= 1 else cv2.addWeighted(toned, mix, img, 1 - mix, 0)

# ----------------------------------------------------------------------------- fuentes de imagen
_EXT_MEDIA = (".mp4", ".mov", ".webm", ".mkv", ".avi", ".jpg", ".jpeg", ".png", ".webp", ".bmp", ".wav", ".mp3", ".m4a")
def _falta(path):
    """Mensaje para un archivo de material que no está: dice cómo conseguirlo en vez de solo fallar."""
    d = os.path.dirname(os.path.abspath(path))
    ej = next((x for x in (d, os.path.dirname(d), os.path.dirname(os.path.dirname(d))) if os.path.exists(os.path.join(x, "material.json"))), None)
    msg = f"Falta el archivo de material: {path}\n"
    if not os.path.exists(path) and ej:
        msg += (f"  Este ejemplo no trae ese archivo dentro del paquete. Tráelo con:\n      python3 {os.path.join(HERE, 'material.py')} {ej}\n"
                "  (necesita internet y ffmpeg), o pon ahí un clip tuyo con ese mismo nombre. Detalles en su CREDITS.md.")
    elif not os.path.exists(path):
        msg += "  Revisa la ruta en tu EDL: las rutas relativas se resuelven desde la carpeta donde está el .json."
    else:
        msg += "  El archivo existe pero no se pudo leer: puede estar dañado o en un formato que tu OpenCV no abre (prueba convertirlo a mp4 H.264)."
    return msg

def faltantes(edl, base):
    """Lista de archivos de material que el EDL nombra y no existen (para avisar de todos antes de renderizar)."""
    out = []
    def rec(o):
        if isinstance(o, dict):
            if o.get("scene") == "bl_anidado" and isinstance(o.get("edl"), str):     # bloque de otra skill: también se revisa su material
                p = os.path.normpath(o["edl"] if os.path.isabs(o["edl"]) else os.path.join(base, o["edl"]))
                if not os.path.exists(p):
                    out.append(p)
                else:
                    with open(p, encoding="utf-8") as fh:
                        out.extend(x for x in faltantes(json.load(fh), os.path.dirname(p)) if x not in out)
            for k, v in o.items():
                if not (k == "archivo" and str(o.get("scene", "")).startswith("is_")):     # ahí es un nombre que se lee en pantalla
                    rec(v)
        elif isinstance(o, list):
            for v in o: rec(v)
        elif isinstance(o, str) and o.lower().endswith(_EXT_MEDIA) and len(o) < 300 and "\n" not in o:
            p = media(o)
            p = p if os.path.isabs(p) else os.path.join(base, p)
            if not os.path.exists(p) and p not in out:
                out.append(p)
    rec(edl)
    return out

class Previa:
    """Cuadros ya leídos de un clip, en chico y en disco, para las vistas previas. Ahí 9 de cada 10 segundos se iban en volver
    a decodificar el mismo clip; así la segunda vista ya no lo abre. Se reconoce el clip por su contenido, no por su ruta.
    Vive en la carpeta temporal del sistema (borrarla no rompe nada) y el render final nunca la usa."""
    DIR, TOPE = os.path.join(tempfile.gettempdir(), "proedit_previa"), 1500      # MB en total
    escribio = False
    def __init__(self, path):
        with open(path, "rb") as f:
            n = os.path.getsize(path)
            h = zlib.crc32(f.read(65536), n & 0xffffffff)
            f.seek(max(n - 65536, 0))
            h = zlib.crc32(f.read(65536), h)
        self.d = os.path.join(self.DIR, f"{h:08x}_{n}")
        os.makedirs(self.d, exist_ok=True)
        try:
            with open(os.path.join(self.d, "clip.json")) as f:
                self.meta = json.load(f)
            os.utime(self.d)
        except (OSError, ValueError):
            self.meta = None
        self.hay = {f[:-4] for f in os.listdir(self.d) if f.endswith(".jpg")}

    def _pon(self, nombre, datos):
        tmp = os.path.join(self.d, f"{nombre}.{os.getpid()}")
        with open(tmp, "wb") as f:
            f.write(datos)
        os.replace(tmp, os.path.join(self.d, nombre))            # de golpe: otro render puede estar leyendo la misma carpeta
        if not Previa.escribio:
            Previa.escribio = True
            atexit.register(Previa.limpia)

    def guarda_meta(self, **m):
        self.meta = m
        self._pon("clip.json", json.dumps(m).encode())

    def lee(self, idx):
        f = cv2.imread(os.path.join(self.d, f"{idx}.jpg")) if str(idx) in self.hay else None
        # se devuelve del tamaño del clip para que ninguna escena cambie de encuadre
        return None if f is None else cv2.resize(f, (self.meta["w"], self.meta["h"]), interpolation=cv2.INTER_LINEAR)

    def guarda(self, idx, f):
        if str(idx) not in self.hay:
            k = max(1, int(round(max(f.shape[:2]) / 960)))
            ch = cv2.resize(f, (f.shape[1] // k, f.shape[0] // k), interpolation=cv2.INTER_AREA) if k > 1 else f
            self._pon(f"{idx}.jpg", cv2.imencode(".jpg", ch, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tobytes())
            self.hay.add(str(idx))

    @classmethod
    def limpia(cls):
        """Al terminar, borra los clips que llevan más tiempo sin usarse si la carpeta pasa del tope."""
        try:
            L = [(d.stat().st_mtime, sum(f.stat().st_size for f in os.scandir(d.path)), d.path) for d in os.scandir(cls.DIR) if d.is_dir()]
            tot = sum(x[1] for x in L)
            for _, n, d in sorted(L):
                if tot <= cls.TOPE * 1e6:
                    break
                shutil.rmtree(d, ignore_errors=True)
                tot -= n
        except OSError:
            pass

MEM_VIDEO, MEM_FOTO = 400, 500      # topes de memoria en MB para videos abiertos y fotos cargadas
class Source:
    """Foto o video. Un video se lee siempre hacia adelante. Si dos planos piden el mismo clip en momentos distintos (una
    disolvencia, una pantalla partida), cada uno usa su propia cabeza de lectura en vez de saltar de ida y vuelta: casi todo
    el material trae un solo cuadro clave, así que cada salto hacia atrás obliga a decodificar desde el principio."""
    CABEZAS = 3
    previa = None
    def __init__(self, path, fps, previa=False):
        path = media(path)
        self.path, self.fps = path, fps
        ext = os.path.splitext(path)[1].lower()
        self.is_img = ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
        self.heads = []
        if self.is_img:
            im = cv2.imread(path, cv2.IMREAD_COLOR)
            if im is None:
                raise SystemExit(_falta(path))
            m = max(im.shape[:2])
            if m > 3200:
                k = 3200 / m
                im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            self.img = im
        else:
            if previa and os.path.exists(path):
                try:
                    self.previa = Previa(path)
                except OSError:                                  # sin permiso o sin espacio: se lee el clip y ya
                    pass
            m = self.previa and self.previa.meta
            if not m:
                cap = self.abre()["cap"]
                m = {"fps": cap.get(cv2.CAP_PROP_FPS) or 24, "n": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                     "w": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), "h": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}
                if self.previa:
                    self._en_disco(self.previa.guarda_meta, **m)
            self.sfps, self.n = m["fps"], m["n"]
            self.mb = max(m["w"] * m["h"] * 15e-6, 2)            # memoria por cabeza
            self.vista = (-1, None)

    def abre(self):
        cap = cv2.VideoCapture(self.path)
        if not cap.isOpened():
            raise SystemExit(_falta(self.path))
        self.heads.append({"cap": cap, "cur": -1, "last": None})
        return self.heads[-1]

    def _en_disco(self, fn, *a, **k):
        try:
            fn(*a, **k)
        except OSError:
            self.previa = None

    def _cabeza(self, k):
        if not self.heads:
            raise AttributeError(k)                              # una foto no tiene cabeza de lectura
        return self.heads[-1][k]

    @property
    def cap(self):
        return self._cabeza("cap")

    @property
    def cur(self):
        return self._cabeza("cur")

    @property
    def last(self):
        return self._cabeza("last")

    def pesa(self):
        """Memoria aproximada en MB."""
        return self.img.nbytes / 1e6 if self.is_img else self.mb * len(self.heads)

    def cierra(self, dejar=0):
        """Suelta las cabezas menos usadas (la última de la lista es la más reciente)."""
        while len(self.heads) > dejar:
            self.heads.pop(0)["cap"].release()

    def frame(self, t):
        if self.is_img:
            return self.img
        idx = int(round(max(t, 0) * self.sfps))
        if self.n > 0:
            idx = min(idx, self.n - 1)
        if self.previa:
            if self.vista[0] != idx:
                self.vista = (idx, self.previa.lee(idx))
            if self.vista[1] is not None:
                return self.vista[1]
        lejos = 250 if self.n <= 300 else 48                     # en un clip corto, avanzar nunca cuesta más que saltar
        h = max((x for x in self.heads if x["cur"] == idx and x["last"] is not None or x["cur"] < idx <= x["cur"] + lejos),
                key=lambda x: x["cur"], default=None)
        if h is None:
            h = self.abre() if not self.heads or len(self.heads) < self.CABEZAS and self.heads[-1]["cur"] >= 0 else self.heads[0]
            if h["cur"] >= 0 or idx > lejos:
                h["cap"].set(cv2.CAP_PROP_POS_FRAMES, idx)
                h["cur"] = idx - 1
        self.heads.remove(h)
        self.heads.append(h)
        if h["cur"] == idx and h["last"] is not None:
            return h["last"]
        desde = idx - (24 if h["cur"] >= 0 else 0)               # en vista previa también se guardan los de en medio
        while h["cur"] < idx and h["cap"].grab():
            h["cur"] += 1
            # los que se saltan no se convierten a color, salvo al final del archivo: puede traer menos cuadros de los anunciados
            if h["cur"] == idx or h["cur"] > self.n - 5 or self.previa and h["cur"] > desde:
                ok, f = h["cap"].retrieve()
                if ok:
                    h["last"] = f
                    if self.previa:
                        self._en_disco(self.previa.guarda, h["cur"], f)
        if h["last"] is None:
            h["last"] = np.zeros((1080, 1920, 3), np.uint8)
        return h["last"]

# ----------------------------------------------------------------------------- cámara
def quad(sw, sh, W, H, s=1.0, x=0.0, y=0.0, rz=0.0, rx=0.0, ry=0.0, fit="cover", box=None):
    """Esquinas destino de la fuente tras escala, giro 3D (grados) y proyección."""
    bw, bh = box if box else (W, H)
    base = (max if fit == "cover" else min)(bw / sw, bh / sh) * s
    pts = np.array([[-sw / 2, -sh / 2, 0], [sw / 2, -sh / 2, 0], [sw / 2, sh / 2, 0], [-sw / 2, sh / 2, 0]], np.float64) * base
    a, b, c = math.radians(rx), math.radians(ry), math.radians(rz)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    p = pts @ (Ry @ Rx @ Rz).T
    f = 1.6 * max(W, H)
    k = f / (f + p[:, 2])
    out = np.stack([p[:, 0] * k + W / 2 + x * W, p[:, 1] * k + H / 2 + y * H], 1)
    return out.astype(np.float32)

def warp(src, dst_quad, W, H, border=cv2.BORDER_REFLECT_101):
    sh, sw = src.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), dst_quad)
    return cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)

def zoom_blur(img, amt, n=7, cx=.5, cy=.5):
    """Desenfoque radial: promedio de copias escaladas desde el centro. amt 0.05..0.5"""
    if amt <= 0.003:
        return img
    H, W = img.shape[:2]
    def copia(i):
        s = 1 + amt * i / (n - 1)
        M = np.float32([[s, 0, (1 - s) * W * cx], [0, s, (1 - s) * H * cy]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) if i else img
    return promedio(copia(i) for i in range(n))

_barrel = {}
def barrel(img, k):
    """Distorsión de barril (ojo de pez) k~0.15 + viñeta ovalada: look de archivo de ciencia ficción."""
    H, W = img.shape[:2]
    if (k, W, H) not in _barrel:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        x = (xx - W / 2) / (W / 2); y = (yy - H / 2) / (H / 2)
        r2 = x * x + y * y
        fct = (1 + k * r2) / (1 + k)
        ov = np.clip(1.25 - ((x / .78) ** 2 + (y / .98) ** 2) ** 1.5, 0, 1)
        _barrel[(k, W, H)] = ((x * fct + 1) * W / 2, (y * fct + 1) * H / 2, cv2.merge([(ov * 255).astype(np.uint8)] * 3))
    mx, my, ov = _barrel[(k, W, H)]
    return cv2.multiply(cv2.remap(img, mx, my, cv2.INTER_LINEAR), ov, scale=1 / 255)

def rot_blur(img, deg, n=8):
    """Desenfoque rotacional (giro de logotipo/símbolo): promedio de copias giradas."""
    if abs(deg) < .5:
        return img
    H, W = img.shape[:2]
    def copia(j):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), deg * j / (n - 1), 1)
        return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT_101) if j else img
    return promedio(copia(j) for j in range(n))

def dir_blur(img, px, ang=0.0):
    """Desenfoque en línea de px pixeles; ang en grados (0 = horizontal, 90 = vertical)."""
    px = int(px)
    if px < 2:
        return img
    if not EXACTO:
        a = ang % 180
        if min(a, 180 - a) < .05:                             # horizontal o vertical: es un filtro de caja
            return cv2.blur(img, (px, 1), borderType=cv2.BORDER_REFLECT_101)
        if abs(a - 90) < .05:
            return cv2.blur(img, (1, px), borderType=cv2.BORDER_REFLECT_101)
        if px > 11 and min(img.shape[:2]) > px:                # inclinado: se sesga hasta que la línea queda recta, caja y de regreso
            H, W = img.shape[:2]
            t, p = math.radians(a), px // 2 + 3
            c, sn = math.cos(t), math.sin(t)
            t0 = math.radians(ang)                             # con largo par la línea no queda al centro
            dx, dy = (0.0, 0.0) if px % 2 else (.5 * math.sin(t0) - .5, .5 * math.cos(t0) - .5)
            P = cv2.copyMakeBorder(img, p, p, p, p, cv2.BORDER_REFLECT_101)
            n, inv = max(1, int(round(px * max(abs(c), abs(sn))))), cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
            if abs(c) >= abs(sn):
                T, w2 = sn / c, W + 2 * p
                o = max(0.0, -T * w2)
                S = cv2.warpAffine(P, np.float64([[1, 0, 0], [-T, 1, -o]]), (w2, H + 2 * p + int(abs(T) * w2) + 2), flags=inv)
                S = cv2.blur(S, (n, 1))
                dx -= 0 if n % 2 else -.5                      # la caja par tampoco queda al centro
                return cv2.warpAffine(S, np.float64([[1, 0, p + dx], [T, 1, o + p + dy + T * (p + dx)]]), (W, H), flags=inv)
            T, h2 = c / sn, H + 2 * p
            o = max(0.0, -T * h2)
            S = cv2.warpAffine(P, np.float64([[1, -T, -o], [0, 1, 0]]), (W + 2 * p + int(abs(T) * h2) + 2, h2), flags=inv)
            S = cv2.blur(S, (1, n))
            dy -= 0 if n % 2 else -.5
            return cv2.warpAffine(S, np.float64([[1, T, o + p + dx + T * (p + dy)], [0, 1, p + dy]]), (W, H), flags=inv)
    k = np.zeros((px, px), np.float32)
    cv2.line(k, (0, px // 2), (px - 1, px // 2), 1.0, 1)
    M = cv2.getRotationMatrix2D((px / 2 - .5, px / 2 - .5), ang, 1)
    k = cv2.warpAffine(k, M, (px, px))
    k /= max(k.sum(), 1e-6)
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT_101)

def tilt_dof(img, strength, axis="y", focus=.5, width=.25):
    """Foco selectivo falso: nítido en una franja, borroso fuera (documentos inclinados, macros)."""
    if strength <= 0:
        return img
    H, W = img.shape[:2]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    k = int(6 * strength) * 2 + 1
    bl = cv2.resize(cv2.GaussianBlur(small, (k, k), 0), (W, H), interpolation=cv2.INTER_LINEAR)
    return mezcla(img, bl, _franja(W, H, axis, focus, width))

@functools.lru_cache(4)
def _franja(W, H, axis, focus, width):
    n = H if axis == "y" else W
    d = np.abs(np.linspace(0, 1, n) - focus)
    m = (np.clip((d - width / 2) / max(width, 1e-3), 0, 1) * 255 + .5).astype(np.uint8)
    return cv2.resize(cv2.merge([m[:, None]] * 3) if axis == "y" else cv2.merge([m[None, :]] * 3), (W, H), interpolation=cv2.INTER_NEAREST)

# ----------------------------------------------------------------------------- texto
_font_cache, _text_cache = {}, {}
def font(weight, px):
    key = (weight, px)
    if key not in _font_cache:
        # weight puede ser un peso de Montserrat ("Medium") o la ruta a cualquier .ttf/.otf (p. ej. Inter para el subtítulo)
        w = str(weight)
        if w.startswith("Inter"):       # "Inter-Medium", "Inter-SemiBold"...: Inter variable (OFL), la más parecida al subtítulo del original
            f = ImageFont.truetype(os.path.join(FONTS, "Inter-var.ttf"), px)
            wt = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700, "ExtraBold": 800, "Black": 900}.get(w.split("-")[-1], 500)
            f.set_variation_by_axes([32 if px >= 32 else 14, wt])
            _font_cache[key] = f
            return f
        p = w if w.lower().endswith((".ttf", ".otf")) else os.path.join(FONTS, f"Montserrat-{w}.ttf")
        if p.startswith("fonts/"): p = os.path.join(FONTS, p[6:])
        _font_cache[key] = ImageFont.truetype(p, px)
    return _font_cache[key]

_mono = {}
def mono_font(px):
    if px not in _mono:
        _mono[px] = ImageFont.truetype(fsis("DejaVuSansMono.ttf"), px)
    return _mono[px]

def text_rgba(text, px, weight="Medium", color="#ffffff", tracking=-0.02, shadow=0.0, glow=0.0, glow_color=None):
    """Devuelve BGRA uint8 del texto con tracking (en em), sombra suave y/o brillo."""
    key = (text, px, weight, color, tracking, shadow, glow, glow_color)
    if key in _text_cache:
        _text_cache[key] = res = _text_cache.pop(key)            # al final de la fila: es el usado más recientemente
        return res
    f = font(weight, px)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += f.getlength(ch) + tr
    w = int(x - tr) + 4
    asc, desc = f.getmetrics()
    pad = int(max(shadow, glow) * px * 3) + 4
    im = Image.new("L", (w + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    # el color solo depende de la cobertura de la letra (va por tabla); el alfa suma letra, sombra y brillo
    u = np.linspace(0, 1, 256, dtype=np.float32)[:, None]
    fondo = np.array(hex2bgr(glow_color or color) if glow > 0 else (0, 0, 0), np.float32)
    lut = np.clip(fondo * (1 - u) + np.array(hex2bgr(color), np.float32) * u, 0, 255).astype(np.uint8).reshape(256, 1, 3)
    m = np.asarray(im)
    a = m.astype(np.float32) / 255
    al = np.zeros_like(a)
    if shadow > 0:
        al = np.asarray(im.filter(ImageFilter.GaussianBlur(shadow * px)), np.float32) * (.75 / 255)
    if glow > 0:
        al = np.maximum(al, np.minimum(np.asarray(im.filter(ImageFilter.GaussianBlur(glow * px)), np.float32) * (1.4 / 255), 1) * 0.8)
    al = ((al * (1 - a) + a) * 255).astype(np.uint8)
    res = cv2.merge([*cv2.split(cv2.LUT(cv2.merge([m, m, m]), lut)), al])
    _guarda(_text_cache, key, res, 160)
    return res

def _guarda(cache, key, val, mb):
    """Guarda una imagen en una caché y suelta las que llevan más tiempo sin usarse cuando entre todas pasan de mb megas."""
    cache[key] = val
    tot = sum(v.nbytes for v in cache.values())
    for k in list(cache):
        if tot <= mb * 1e6 or k == key:
            break
        tot -= cache.pop(k).nbytes

def blit(dst, rgba, cx, cy, alpha=1.0, scale=1.0, anchor="c", add=False):
    """Pega BGRA sobre dst centrado en (cx, cy) (o anclado a la izquierda con anchor='l')."""
    if alpha <= 0:
        return
    if scale != 1.0:
        rgba = cv2.resize(rgba, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR if scale > 1 else cv2.INTER_AREA)
    h, w = rgba.shape[:2]
    x0 = int(round(cx - w / 2)) if anchor == "c" else int(round(cx))
    y0 = int(round(cy - h / 2))
    H, W = dst.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    x0c, y0c = max(0, x0), max(0, y0)
    if x1 <= x0c or y1 <= y0c:
        return
    src = rgba[sy0:sy0 + (y1 - y0c), sx0:sx0 + (x1 - x0c)]
    if alpha <= 1 and src.dtype == np.uint8 and dst.dtype == np.uint8 and dst.ndim == 3 and dst.shape[2] == 3:      # en enteros: 4 veces más rápido
        a = src[..., 3]
        a = cv2.convertScaleAbs(a, alpha=alpha) if alpha < 1 else a
        a, roi = cv2.merge([a, a, a]), dst[y0c:y1, x0c:x1]
        col = cv2.multiply(cv2.cvtColor(src, cv2.COLOR_BGRA2BGR), a, scale=1 / 255)
        dst[y0c:y1, x0c:x1] = cv2.add(roi if add else cv2.multiply(roi, cv2.bitwise_not(a), scale=1 / 255), col)
        return
    a = (src[..., 3:4].astype(np.float32) / 255) * alpha
    roi = dst[y0c:y1, x0c:x1].astype(np.float32)
    if add:
        roi = roi + src[..., :3].astype(np.float32) * a
    else:
        roi = roi * (1 - a) + src[..., :3].astype(np.float32) * a
    dst[y0c:y1, x0c:x1] = np.clip(roi, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- transiciones
_tile_order = {}
def _tiles(cols, rows, seed, center_first=True):
    key = (cols, rows, seed, center_first)
    if key not in _tile_order:
        rnd = random.Random(seed)
        items = []
        for r in range(rows):
            for c in range(cols):
                d = math.hypot((c + .5) / cols - .5, ((r + .5) / rows - .5) * .6)
                items.append(((d * 1.2 if center_first else 0) + rnd.random(), r, c))
        items.sort()
        _tile_order[key] = [(r, c) for _, r, c in items]
    return _tile_order[key]

def grid_fmt(cols, rows, W, H, fijo=False):
    """Retícula pensada para horizontal (8 x 4): en vertical se voltea (4 x 8) para que las losetas sigan
    casi cuadradas. "fijo": true en la transición la deja como está."""
    if not fijo and fmt(W, H) == "v" and cols > rows:
        return rows, cols
    return cols, rows

def draw_seams(f, p):
    H, W = f.shape[:2]
    cols, rows = grid_fmt(p.get("cols", 8), p.get("rows", 4), W, H, p.get("fijo"))
    ov = f.copy()
    for c in range(1, cols):
        cv2.line(ov, (int(c * W / cols), 0), (int(c * W / cols), H), (0, 0, 0), 2)
    for r in range(1, rows):
        cv2.line(ov, (0, int(r * H / rows)), (W, int(r * H / rows)), (0, 0, 0), 2)
    cv2.addWeighted(ov, p.get("seams", .35), f, 1 - p.get("seams", .35), 0, f)

def tr_tiles(A, B, i, n, p, seed):
    """Retícula de losetas (medida en la referencia: 8 x 4, costuras de 2 px, 5-6 cuadros).
    mode "cream": losetas planas color crema tapan B y se abren al azar empezando por el centro;
                  cada loseta vive 100% -> 40% (1 cuadro) -> fuera; en el cuadro 1 todas bajan a 62%.
    mode "black": B aparece por losetas sobre negro, de golpe (conteo 6/25/25/28/32 de 32).
    mode "swap":  A se cambia por B loseta a loseta (centro primero), 3 cuadros."""
    H, W = B.shape[:2]
    cols, rows = grid_fmt(p.get("cols", 8), p.get("rows", 4), W, H, p.get("fijo"))
    mode = p.get("mode", "cream")
    order = _tiles(cols, rows, seed, True)
    N = len(order)
    tw, th = W / cols, H / rows
    q = (i + 1) / n
    if mode == "black":
        cnt = round(N * (1 - (1 - min(q * 1.0, 1)) ** 3)) if i > 0 else round(N * .19)
        out = np.zeros_like(B)
        for (r, c) in order[:cnt]:
            x0, x1, y0, y1 = int(c * tw), int((c + 1) * tw), int(r * th), int((r + 1) * th)
            out[y0:y1, x0:x1] = B[y0:y1, x0:x1]
        draw_seams(out, {"cols": cols, "rows": rows, "seams": .5})
        return out
    if mode == "swap":
        cnt = round(N * q ** 1.5)
        out = A.copy()
        for (r, c) in order[:cnt]:
            x0, x1, y0, y1 = int(c * tw), int((c + 1) * tw), int(r * th), int((r + 1) * th)
            out[y0:y1, x0:x1] = B[y0:y1, x0:x1]
        return out
    col = np.array(hex2bgr(p.get("color", "#b7b6af")), np.float32)
    out = B.astype(np.float32)
    gap = p.get("line", 2)
    open0 = int(N * p.get("open0", .19))
    for rank, (r, c) in enumerate(order):
        if rank < open0:
            continue
        t_off = 1 + (rank - open0) / max(N - open0, 1) * (n - 2)     # cuadro en que cae a 40 %
        if i < int(t_off):
            a = p.get("alpha", 1.0) if i != 1 else .62 * p.get("alpha", 1.0)
        elif i == int(t_off):
            a = .4
        else:
            continue
        x0, x1, y0, y1 = int(c * tw) + gap // 2, int((c + 1) * tw) - gap // 2, int(r * th) + gap // 2, int((r + 1) * th) - gap // 2
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + col * a
    return out.astype(np.uint8)

_ink = {}
def tr_ink(f, q, seed):
    """Disolvencia de tinta a negro: manchas orgánicas (ruido de baja frecuencia umbralizado) crecen en ~4 cuadros."""
    H, W = f.shape[:2]
    seed = (seed, W, H)          # la mancha depende del tamaño: sin esto truena al renderizar dos formatos en un proceso
    if seed not in _ink:
        rng = np.random.default_rng(seed[0])
        n = rng.random((H // 90 + 2, W // 90 + 2)).astype(np.float32)
        n = cv2.GaussianBlur(cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 12)
        n = (n - n.min()) / (n.max() - n.min())
        _ink[seed] = n
    m = np.clip((_ink[seed] - q * 1.15 + .08) / .06, 0, 1)
    return cv2.multiply(f, cv2.merge([cv2.convertScaleAbs(m, alpha=255)] * 3), scale=1 / 255)

def tr_blurfade(A, B, i, n, p):
    """Disolvencia con desenfoque: A se emborrona (20->60 px) mientras B entra; queda un fantasma de A al 30 %."""
    q = (i + 1) / (n + 1)
    H, W = A.shape[:2]
    sm = cv2.GaussianBlur(cv2.resize(A, (W // 4, H // 4)), (0, 0), 5 + 10 * q)
    Ab = dir_blur(cv2.resize(sm, (W, H)), 60 * q + 4, 0)
    qq = q * q * (3 - 2 * q)
    return cv2.addWeighted(Ab, 1 - qq, B, qq, 0)

def tr_streak(A, B, i, n, p):
    """Barrido de 1 cuadro: B embarrado en horizontal (~150 px) con A encima al 50 %."""
    Bs = dir_blur(B, p.get("px", 150), 0)
    return cv2.addWeighted(A, .45, Bs, .75, 0)

def tr_glitch(A, B, i, n, p, seed):
    """Bloques: rectángulos de una retícula muestran B (o A desplazado) de forma desordenada."""
    H, W = B.shape[:2]
    cols, rows = grid_fmt(p.get("cols", 10), p.get("rows", 6), W, H, p.get("fijo"))
    rnd = random.Random(seed * 131 + i)
    q = (i + 1) / (n + 1)
    out = A.copy()
    tw, th = W // cols + 1, H // rows + 1
    for r in range(rows):
        for c in range(cols):
            if rnd.random() < q:
                x0, y0 = c * tw, r * th
                x1, y1 = min(W, x0 + tw), min(H, y0 + th)
                if rnd.random() < p.get("shift", .25):
                    dx = rnd.randint(-tw, tw)
                    xs0 = int(np.clip(x0 + dx, 0, W - (x1 - x0)))
                    out[y0:y1, x0:x1] = B[y0:y1, xs0:xs0 + (x1 - x0)]
                else:
                    out[y0:y1, x0:x1] = B[y0:y1, x0:x1]
    return out

def tr_flash(A, B, i, n, p):
    """Destello: 'full' cuadros de blanco puro y luego B sobreexpuesto que se asienta."""
    full = p.get("full", 1)
    col = hex2bgr(p.get("color", "#ffffff"))
    if i < full:
        return np.full_like(B, col)
    q = (i - full + 1) / max(n - full, 1)
    return cv2.addWeighted(B, 1, np.full_like(B, col), max(0.0, (1 - q)) * .8, 0)

def tr_dip(A, B, i, n, p):
    q = (i + 1) / (n + 1)
    return cv2.convertScaleAbs(A, alpha=1 - q * 2) if q < .5 else cv2.convertScaleAbs(B, alpha=(q - .5) * 2)

def tr_fade(A, B, i, n, p):
    q = (i + 1) / (n + 1)
    return cv2.addWeighted(A, 1 - q, B, q, 0)

def rgb_split(img, px):
    px = int(round(px))
    if px == 0:
        return img
    b, g, r = cv2.split(img)
    return cv2.merge([np.roll(b, px, 1), g, np.roll(r, -px, 1)])

# ----------------------------------------------------------------------------- gráficos
def gfx_draw(frame, g, lf, W, H, seed=0, R=None):
    """lf: cuadro local dentro del elemento (0 = primer cuadro visible)."""
    t = g["type"]
    if t in PLUGIN_GFX:
        return PLUGIN_GFX[t](frame, g, lf, W, H, seed, R)
    dur = g.get("dur", 24)
    p = clamp(lf / max(dur - 1, 1))
    fin = clamp((lf + 1) / max(g.get("fade_in", 2), 1))
    fout = clamp((dur - lf) / max(g.get("fade_out", 1), 1))
    al = fin * fout * g.get("opacity", 1.0)
    cx, cy = g.get("x", .5) * W, g.get("y", .5) * H
    hz = fmt(W, H) == "h"
    U = corto(W, H)                       # los gráficos se miden sobre el lado corto (= el alto en horizontal)
    if t == "title":
        # "size" es fracción del alto (en vertical usa la mitad). Si el texto no cabe en el ancho se reduce
        # ("fit": false lo deja salirse); "max_w" es el ancho máximo en fracción del cuadro.
        px = int(g.get("size", .12 if hz else .12 * U / H) * H)
        rg = text_rgba(g["text"], px, g.get("weight", "Black"), g.get("color", "#ffffff"), g.get("tracking", -0.03),
                       g.get("shadow", 0), g.get("glow", 0), g.get("glow_color"))
        sc = lerp(g.get("scale", [1, 1])[0], g.get("scale", [1, 1])[1], EASE[g.get("ease", "out")](p))
        if g.get("fit", True):
            scm = max(g.get("scale", [1, 1]))
            room = g.get("max_w", .94) * W if g.get("anchor", "c") == "c" else W * (.5 + g.get("max_w", .94) / 2) - cx
            if rg.shape[1] * scm > room > 8:
                sc *= room / (rg.shape[1] * scm)
        blit(frame, rg, cx + g.get("drift", 0) * W * p, cy, al, sc, anchor=g.get("anchor", "c"))
    elif t == "scramble":
        # marca que se "decodifica": glifos al azar se fijan de izquierda a derecha en 3 cuadros, con fantasmas
        # horizontales; empuje 1.1 -> 1.03 por cuadro y golpe a 0.656x en el cuadro 6
        txt = g["text"]
        rnd = random.Random(seed * 7 + lf)
        lock = int(len(txt) * clamp((lf + 1) / 4))
        shown = "".join(ch if n_ < lock else (rnd.choice("AXRNTK\\/HP") if n_ < lock + 2 else "") for n_, ch in enumerate(txt))
        px = int(g.get("size", .12) * U)
        sc = [1.5, 1.66, 1.74, 1.8, 1.85, 1.9][lf] / 1.9 * 1.52 if lf < 6 else 1.0 + .004 * (lf - 6)
        rg = text_rgba(shown or txt[0], px, g.get("weight", "Bold"), g.get("color", "#0a141b"), g.get("tracking", .04))
        wfull = text_rgba(txt, px, g.get("weight", "Bold"), "#000000", g.get("tracking", .04)).shape[1]
        if not hz and wfull * 1.52 > .92 * W:          # vertical: la palabra entera cabe aun en el empuje
            sc *= .92 * W / (wfull * 1.52)
        x0 = cx - wfull * sc / 2
        if lf < 3:
            for off, a_ in ((-30, .3), (-15, .5)):
                blit(frame, rg, x0 + off, cy, a_ * al, sc, anchor="l")
        fr = text_rgba(shown or txt[0], px, g.get("weight", "Bold"), "#2aa9c9", g.get("tracking", .04))
        blit(frame, fr, x0 - 7, cy, .8 * al, sc, anchor="l")      # franja cian de 6-8 px a la izquierda
        blit(frame, rg, x0, cy, al, sc, anchor="l")
    elif t == "counter":
        # número grande que cuenta: values = [[cuadro, valor], ...] se queda en el último valor alcanzado
        if "to" in g:      # conteo lineal (referencia: +4.6 por cuadro), frena en seco y sostiene
            v = int(round(min(g.get("from", 0) + g.get("step", 4.64) * lf, g["to"])))
        else:
            v = g["values"][0][1]
            for f0, val in g["values"]:
                if lf >= f0:
                    v = val
        txt = f"{g.get('prefix', '')}{v}{g.get('suffix', '')}"
        px = int(g.get("size", .36) * U)          # dígitos ~27 % del alto (del lado corto en vertical)
        rg = text_rgba(txt, px, g.get("weight", "SemiBold"), g.get("color", "#d0d0d4"), g.get("tracking", -0.05), .03)
        if not hz:
            rg = fit_w(rg, .8 * W)
        blit(frame, rg, cx, cy, al * g.get("alpha", .92))
        if g.get("label") and lf >= g.get("label_at", 0):
            lb = text_rgba(g["label"], int(.064 * U), "SemiBold", "#ecf5fa", -0.04)
            if hz or cx + rg.shape[1] / 2 - px * .06 + lb.shape[1] <= .96 * W:
                blit(frame, lb, cx + rg.shape[1] / 2 - px * .06, cy + px * .2, al, anchor="l")
            else:                                 # vertical: si no cabe a la derecha, la etiqueta va debajo
                blit(frame, lb, cx, cy + rg.shape[0] * .42 + lb.shape[0] * .5, al)
    elif t == "bigtype":
        # tipografía gigante que se sale del cuadro, desenfocada y con deriva lateral
        px = int(g.get("size", .9) * U)
        rg = text_rgba(g["text"], px, g.get("weight", "Black"), g.get("color", "#9fb4b8"), g.get("tracking", -0.02))
        if g.get("blur", 0) > 0:
            k = int(g["blur"] * px) * 2 + 1
            rg = cv2.GaussianBlur(rg, (k, k), 0)
        blit(frame, rg, cx + g.get("drift", -.08) * W * p, cy, al * g.get("alpha", .7))
    elif t == "bars":
        # barras que crecen desde la base. values 0..1
        vals = g["values"]
        x0, x1, yb, hmax = g.get("x0", .3) * W, g.get("x1", .7) * W, g.get("base", .8) * H, g.get("height", .5) * H
        bw = (x1 - x0) / len(vals)
        cols_ = g.get("colors") or [g.get("color", "#ff7a1a")]
        gapk = g.get("gap", .12)
        ov = frame.copy()
        for k, v in enumerate(vals):
            q = 1.0 if g.get("static") else EASE["out"](clamp(p * g.get("speed", 2.2) - k * g.get("stagger", .08)))
            h = v * hmax * q
            cv2.rectangle(ov, (int(x0 + k * bw + bw * gapk), int(yb - h)), (int(x0 + (k + 1) * bw - bw * gapk), int(yb)), hex2bgr(cols_[k % len(cols_)]), -1, cv2.LINE_AA)
        if g.get("scanlines", 0):
            ys = (np.sin(np.arange(H) * 2 * math.pi / 6.5) * g["scanlines"] * 255).astype(np.int16)
            y0b = int(yb - hmax)
            reg = ov[y0b:int(yb), int(x0):int(x1)].astype(np.int16) + ys[y0b:int(yb), None, None]
            ov[y0b:int(yb), int(x0):int(x1)] = np.clip(reg, 0, 255).astype(np.uint8)
        if g.get("split", 0):
            ov = rgb_split(ov, g["split"])
        cv2.addWeighted(ov, al * g.get("alpha", .92), frame, 1 - al * g.get("alpha", .92), 0, frame)
    elif t == "hud":
        # marco con esquinas y cruz: señala un objeto
        w, h = g.get("w", .2) * W, g.get("h", .25) * H
        q = EASE["out"](clamp(p * 3))
        w, h = w * lerp(1.25, 1, q), h * lerp(1.25, 1, q)
        col = hex2bgr(g.get("color", "#e8eef0"))
        ov = frame.copy()
        x0, y0, x1, y1 = int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2)
        cv2.rectangle(ov, (x0, y0), (x1, y1), col, 1, cv2.LINE_AA)
        L = int(min(w, h) * .12)
        for (px_, py_, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)):
            cv2.line(ov, (px_, py_), (px_ + sx * L, py_), col, 3, cv2.LINE_AA)
            cv2.line(ov, (px_, py_), (px_, py_ + sy * L), col, 3, cv2.LINE_AA)
        cv2.addWeighted(ov, al * .9, frame, 1 - al * .9, 0, frame)
    elif t == "corners":
        # cuatro cuadritos gris claro en las esquinas de una tarjeta (plano encogido a ~0.47)
        w, h = g.get("w", .47) * W, g.get("h", .47) * H
        sz = int(.025 * U)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x_, y_ = int(cx + sx * (w / 2 + sz * .5)), int(cy + sy * (h / 2 + sz * .5))
            cv2.rectangle(frame, (x_ - sz // 2, y_ - sz // 2), (x_ + sz // 2, y_ + sz // 2), (200, 200, 200), -1)
    elif t == "grid":
        cols, rows = grid_fmt(g.get("cols", 8), g.get("rows", 5), W, H, g.get("fijo"))
        col = hex2bgr(g.get("color", "#ffffff"))
        ov = frame.copy()
        for c in range(1, cols):
            cv2.line(ov, (int(c * W / cols), 0), (int(c * W / cols), H), col, 1)
        for r in range(1, rows):
            cv2.line(ov, (0, int(r * H / rows)), (W, int(r * H / rows)), col, 1)
        a = al * g.get("alpha", .25)
        cv2.addWeighted(ov, a, frame, 1 - a, 0, frame)
    elif t == "dotmatrix":
        # palabra construida con puntos que se encienden al azar
        px = int(g.get("size", .2) * U)
        rg = text_rgba(g["text"], px, g.get("weight", "Bold"), "#ffffff", g.get("tracking", 0.02))
        if not hz:
            rg = fit_w(rg, .9 * W)
        mask = rg[..., 3]
        step = max(int(g.get("pitch", .012) * U), 4)
        rad = max(int(step * .32), 1)
        col = hex2bgr(g.get("color", "#ff7a1a"))
        rnd = random.Random(seed + 7)
        ox, oy = cx - mask.shape[1] / 2, cy - mask.shape[0] / 2
        build = clamp(p * g.get("speed", 1.6))
        ov = frame.copy()
        for yy in range(step // 2, mask.shape[0], step):
            for xx in range(step // 2, mask.shape[1], step):
                r_ = rnd.random()
                if mask[yy, xx] > 110 and r_ < build:
                    cv2.circle(ov, (int(ox + xx), int(oy + yy)), rad, col, -1, cv2.LINE_AA)
        cv2.addWeighted(ov, al, frame, 1 - al, 0, frame)
    elif t == "flip":
        # tablero de fechas gigante: dos paneles, valores que cambian cada 1-2 cuadros con barrido vertical y fantasma
        vals = g["values"]
        per = g.get("per", 1.2)
        idx = min(int(lf / per), len(vals) - 1)
        changed = idx != min(int((lf - 1) / per), len(vals) - 1) if lf > 0 else True
        frame[:] = (frame * .15).astype(np.uint8)
        px = int(g.get("size", .78) * U)
        layer = np.zeros_like(frame)
        for side, txt in enumerate(vals[idx]):
            rg = text_rgba(txt, px, "Black", g.get("color", "#666d6e"), -0.04)
            if hz:
                sc = min(1.0, (W * .46) / rg.shape[1])
                px_, py_ = W * (.245 if side == 0 else .755), H * .5
            else:                                 # vertical: los dos paneles se apilan (uno arriba, otro abajo)
                sc = min(1.0, (W * .88) / rg.shape[1], (H * .42) / rg.shape[0])
                px_, py_ = W * .5, H * (.27 if side == 0 else .73)
            blit(layer, rg, px_, py_, 1, sc)
            if idx > 0:
                gh = text_rgba(vals[idx - 1][side], px, "Black", g.get("color", "#666d6e"), -0.04)
                blit(layer, gh, px_, py_ - U * .06, .3, sc)
        if changed:
            layer = dir_blur(layer, 70, 90)
        cv2.add(frame, layer, frame)
        if hz:
            cv2.line(frame, (W // 2, 0), (W // 2, H), (0, 0, 0), 6)
        else:
            cv2.line(frame, (0, H // 2), (W, H // 2), (0, 0, 0), 6)
    elif t == "wordbuild":
        # marca: puntos naranjas -> contornos finos -> relleno blanco de izquierda a derecha -> barrido lateral al salir
        px = int(g.get("size", .3) * U)
        rg = text_rgba(g["text"], px, g.get("weight", "Bold"), "#ffffff", g.get("tracking", -0.02))
        if not hz:
            rg = fit_w(rg, .88 * W)
        mask = rg[..., 3]
        mh, mw = mask.shape
        ox, oy = int(cx - mw / 2), int(cy - mh / 2)
        layer = np.zeros_like(frame)
        def put(m, col, a=1.0):
            x0_, y0_ = max(ox, 0), max(oy, 0)
            x1_, y1_ = min(ox + mw, W), min(oy + mh, H)
            mm = m[y0_ - oy:y1_ - oy, x0_ - ox:x1_ - ox].astype(np.float32)[..., None] / 255 * a
            reg = layer[y0_:y1_, x0_:x1_].astype(np.float32)
            layer[y0_:y1_, x0_:x1_] = (reg * (1 - mm) + np.array(hex2bgr(col), np.float32) * mm).astype(np.uint8)
        xs = np.arange(mw)[None, :] / mw
        q_out = clamp((lf - 5) / 5)      # contornos cuadros 5-10
        q_fill = clamp((lf - 11) / 3)    # relleno cuadros 11-14
        if q_out > 0:
            edge = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
            put((edge * (xs < q_out * 1.05)).astype(np.uint8), g.get("outline", "#9a9aa8"))
        if q_fill > 0:
            put((mask * (xs < q_fill * 1.05)).astype(np.uint8), g.get("fill", "#c3c2c1"))
        rnd = random.Random(seed + 11)
        step = max(int(g.get("pitch", .028) * U), 6)
        build = clamp((lf + 1) / 4)
        dc = hex2bgr(g.get("color", "#b05506"))
        for yy in range(step // 2, mh, step):
            for xx in range(step // 2, mw, step):
                r_ = rnd.random()
                if mask[yy, xx] > 110 and r_ < build * .55:
                    cv2.circle(layer, (ox + xx, oy + yy), max(int(step * .25), 2), dc, -1, cv2.LINE_AA)
        left = dur - lf
        if left <= 2:
            layer = dir_blur(layer, 150, 0)
            layer = np.roll(layer, 60 * (3 - left), 1)
        cv2.add(frame, layer, frame)
    elif t == "boxes":
        # cajas de detección sobre multitudes: ~70 rectángulos rojos al 45 % + líneas de red
        rnd = random.Random(seed + 3)
        ov = frame.copy()
        col = hex2bgr(g.get("color", "#c84040"))
        pts = []
        for _ in range(g.get("n", 70)):
            w_, h_ = rnd.randint(15, 130), rnd.randint(15, 130)
            x_, y_ = rnd.randint(0, W - w_), rnd.randint(0, H - h_)
            cv2.rectangle(ov, (x_, y_), (x_ + w_, y_ + h_), col, -1)
            pts.append((x_ + w_ // 2, y_ + h_ // 2))
        cv2.addWeighted(ov, .45 * al, frame, 1 - .45 * al, 0, frame)
        for a_, b_ in zip(pts[::3], pts[1::3]):
            cv2.line(frame, a_, b_, (230, 230, 230), 1, cv2.LINE_AA)
    elif t == "telemetry":
        # texto mono tenue tipo HUD; los números cambian en cada subcorte (cada 'tick' cuadros)
        rnd = random.Random(seed + lf // g.get("tick", 3))
        fnt = mono_font(int(g.get("size", .016) * (H if hz else U * 1.3)))
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im, "RGBA")
        a_ = int(255 * g.get("alpha", .32) * al)
        lines = g.get("lines") or ["{p}%  00:00:{s:02d}  {f}fps  1.0x", "person conf:0.{c} [{a},{b},{a2},{b2}] {w}x{h}"]
        for n_, ln in enumerate(lines):
            txt = ln.format(p=round(rnd.uniform(8, 12), 1), s=8 + lf // 12, f=round(rnd.uniform(6.4, 6.8), 1), c=rnd.randint(500, 900),
                            a=rnd.randint(100, 400), b=rnd.randint(900, 1600), a2=rnd.randint(300, 500), b2=rnd.randint(1500, 1800),
                            w=rnd.randint(180, 260), h=rnd.randint(200, 260))
            tx_ = int(g.get("x", .04) * W)
            if not hz:                            # vertical: el renglón no se sale por la derecha
                tx_ = max(int(.04 * W), min(tx_, int(.96 * W - d.textlength(txt, font=fnt))))
            d.text((tx_, int(g.get("y", .06) * H) + n_ * int(.026 * (H if hz else U * 1.3))), txt, font=fnt, fill=(200, 215, 220, a_))
        frame[:] = np.asarray(im)
    elif t == "textfield":
        # campo de palabras / fórmulas flotando en 3 capas con paralaje (fondo generado)
        rnd = random.Random(seed + 5)
        words = g["words"]
        for layer_ in range(3):
            for n_ in range(g.get("n", 10)):
                wtxt = words[rnd.randrange(len(words))]
                bx, by = rnd.random(), rnd.random()
                depth = .5 + layer_ * .5
                px = int(U * .035 * depth * rnd.uniform(.8, 1.6))
                rg = text_rgba(wtxt, px, "Regular", g.get("color", "#3a5a6a"), 0)
                kb = int(px * .08 * (2 - layer_)) * 2 + 1
                if kb > 1:
                    rg = cv2.GaussianBlur(rg, (kb, kb), 0)
                grow = 1 + p * .25 * depth
                x_ = W / 2 + (bx - .5) * W * 1.2 * grow
                y_ = H / 2 + (by - .5) * H * 1.2 * grow
                blit(frame, rg, x_, y_, al * g.get("alpha", .38), grow)
    elif t == "image":
        # PNG con alfa (logotipo, recorte): aparece con fundido y escala
        im = cv2.imread(g["src"] if os.path.isabs(g["src"]) else os.path.join(R.base, g["src"]), cv2.IMREAD_UNCHANGED)
        if im.shape[2] == 3:
            im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
        sc = g.get("h", .17) * U / im.shape[0]
        if not hz:                                # vertical: el logotipo no pasa de 0.86 del ancho
            sc = min(sc, .86 * W / (im.shape[1] * max(g.get("scale", [1, 1]))))
        sc *= lerp(g.get("scale", [1, 1])[0], g.get("scale", [1, 1])[1], EASE["out"](p))
        blit(frame, im, cx, cy, al, sc)
    elif t == "sting":
        # cierre: tres barras a 45 grados entran por su propio eje desde tres esquinas (11 cuadros, ease-out expo),
        # estiradas por la velocidad; quedan como marca. Sustituye por 'image' si hay logotipo real.
        col = hex2bgr(g.get("color", "#f9f9f9"))
        th = int(.06 * U)
        e = EASE["out_expo"](clamp((lf + 1) / g.get("frames", 11)))
        v = 1 - e
        ov = frame.copy()
        # piezas: [dx, dy (posición final relativa al centro, en alturas de cuadro), sentido x, sentido y, largo]
        for (fx_, fy_, dx_, dy_, ln) in g.get("pieces", ((0, -.045, -1, -1, .16), (0, .045, -1, 1, .16))):
            L = ln * U * (1 + 2 * v)
            px_, py_ = cx + fx_ * U + dx_ * v * W * .6, cy + fy_ * U + dy_ * v * W * .6
            ux, uy = (.7071, .7071) if dx_ * dy_ > 0 else (.7071, -.7071)
            nx, ny = -uy, ux
            pts = np.array([[px_ - ux * L / 2 - nx * th / 2, py_ - uy * L / 2 - ny * th / 2], [px_ + ux * L / 2 - nx * th / 2, py_ + uy * L / 2 - ny * th / 2],
                            [px_ + ux * L / 2 + nx * th / 2, py_ + uy * L / 2 + ny * th / 2], [px_ - ux * L / 2 + nx * th / 2, py_ - uy * L / 2 + ny * th / 2]], np.int32)
            cv2.fillConvexPoly(ov, pts, col, cv2.LINE_AA)
        a_ = (.6 + .4 * e) * al
        cv2.addWeighted(ov, a_, frame, 1 - a_, 0, frame)
    elif t == "band":
        # banda horizontal de luz que barre (efecto escáner sobre un título)
        y = lerp(g.get("y0", .2), g.get("y1", .8), p) * H
        hh = int(g.get("thick", .12) * H)
        band = np.zeros((H, 1), np.float32)
        ys = np.arange(H)
        band[:, 0] = np.exp(-((ys - y) / max(hh, 1)) ** 2)
        col = np.array(hex2bgr(g.get("color", "#cfe9ee")), np.float32)
        frame[:] = np.clip(frame + band[:, :, None] * col[None, None] * al * g.get("alpha", .6), 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- acabado
@functools.lru_cache(2)
def _grano(W, H):
    """Ocho placas de grano, iguales para todos los acabados del mismo tamaño (se calculan y se guardan una sola vez)."""
    rng, out = np.random.default_rng(3), []
    for _ in range(8):
        n = rng.normal(128, 40, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
        out.append(cv2.merge([n, n, n]))
    return out

@functools.lru_cache(4)
def _vineta(W, H, v):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.414
    m = 1 - v * np.clip((d - .35) / .65, 0, 1) ** 1.6
    return cv2.merge([(m * 255).astype(np.uint8)] * 3)

class Finish:
    def __init__(self, W, H, spec):
        self.W, self.H, self.s = W, H, spec
        self.grain = _grano(W, H) if spec.get("grain", .035) > 0 else []
        v = spec.get("vignette", .5)
        self.vig = _vineta(W, H, v) if v > 0 else None
        self.scan = None
        if spec.get("scanlines", 0) > 0:
            s = np.ones((H, W), np.float32)
            s[::3] = 1 - spec["scanlines"]
            self.scan = cv2.merge([(s * 255).astype(np.uint8)] * 3)

    def apply(self, f, g):
        s = self.s
        bl = s.get("bloom", .25)
        if bl > 0:
            small = cv2.resize(f, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA)
            small = cv2.subtract(small, (150, 150, 150, 0))
            if small.any():                      # sin altas luces no hay nada que sumar
                small = cv2.GaussianBlur(small, (0, 0), 9)
                f = cv2.addWeighted(f, 1, cv2.resize(small, (self.W, self.H)), bl * 2.2, 0)
        sf = s.get("soft", .5) * 2
        if sf > 0:
            f = cv2.addWeighted(f, .65, cv2.GaussianBlur(f, (5, 5) if .6 < sf <= 1.05 else (0, 0), sf), .35, 0)     # a 1 px, las colas del 7x7 no suman ni un nivel
        ca = s.get("ca", .0022)      # aberración radial: rojo hacia fuera, azul hacia dentro (2-4 px en bordes)
        if ca:
            W, H = self.W, self.H
            Mr = np.float32([[1 + ca, 0, -ca * W / 2], [0, 1 + ca, -ca * H / 2]])
            Mb = np.float32([[1 - ca, 0, ca * W / 2], [0, 1 - ca, ca * H / 2]])
            rojo = cv2.warpAffine(f, Mr, (W, H), borderMode=cv2.BORDER_REFLECT_101)      # a tres canales es más rápido que a uno
            out = cv2.warpAffine(f, Mb, (W, H), borderMode=cv2.BORDER_REFLECT_101)
            cv2.mixChannels([f, rojo], [out], [1, 1, 5, 2])
            f = out
        ct = s.get("contrast", 1.0)   # contraste alrededor del gris medio (HyperFrames midió que faltaba ~20-30 %)
        if ct != 1.0:
            f = cv2.convertScaleAbs(f, alpha=ct, beta=-(ct - 1) * s.get("pivot", 90))
        sat = s.get("saturation", 1.0)
        if sat != 1.0:
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
            hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=sat)
            f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        cap = min(s.get("cap", .84), 1)       # altas luces topadas: solo subtítulo y destellos llegan a blanco
        if self.vig is not None:
            f = cv2.multiply(f, self.vig, scale=cap / 255)
        elif cap < 1:
            f = cv2.convertScaleAbs(f, alpha=cap)
        if self.scan is not None:
            f = cv2.multiply(f, self.scan, scale=1 / 255)
        if self.grain:
            ga = s.get("grain", .035)
            f = cv2.addWeighted(f, 1, self.grain[g % len(self.grain)], ga, -128 * ga)
        return f

# ----------------------------------------------------------------------------- render
ESCALA = 1.0        # vista previa: main() la cambia con --escala; vale también para los EDL anidados
class Render:
    def __init__(self, edl, base):
        load_plugins()
        if "formato" in edl and not ("w" in edl and "h" in edl):     # "formato": "16:9" | "9:16" | "1:1" | "4:5"
            edl["w"], edl["h"] = FORMATOS[edl["formato"]]
        if ESCALA != 1:                          # mismo encuadre con menos pixeles: todo se mide en fracción del cuadro
            edl = dict(edl, **{k: max(2, int(round(edl.get(k, v) * ESCALA / 2)) * 2) for k, v in (("w", 1920), ("h", 1080))})
        self.e = edl
        self.W, self.H, self.fps = edl.get("w", 1920), edl.get("h", 1080), edl.get("fps", 24)
        self.base = base
        self.src, self._nsrc, self._pesa = {}, 0, {}
        self.shots = edl["shots"]
        st = 0
        for s in self.shots:
            s["_start"] = st
            st += s["dur"]
        self.total = st
        self.fin = Finish(self.W, self.H, edl.get("finish", {}))
        self._fins = {}
        self.cap_style = {"size": .064, "weight": "SemiBold", "color": "#ecf5fa", "tracking": -0.04, "shadow": .03,
                          "x": .5, "y": .505}
        if fmt(self.W, self.H) != "h":           # sin tamaño propio, el subtítulo mide lo mismo sobre el lado corto
            self.cap_style["size"] = .064 * corto(self.W, self.H) / self.H
        self.cap_style.update(edl.get("caption_style", {}))
        # subtítulo: lista de {"f": cuadro, "w": "palabra", "new": true para empezar línea}
        self.caps = sorted(edl.get("captions", []), key=lambda c: c["f"])

    def source(self, path):
        path = media(path)
        if path not in self.src:
            p = path if os.path.isabs(path) else os.path.join(self.base, path)
            self.src[path] = Source(p, self.fps, previa=not EXACTO and min(self.W, self.H) <= 540 and max(self.W, self.H) < 1000)
        else:
            self.src[path] = self.src.pop(path)              # al final: es la usada más recientemente
        s = self.src[path]
        if len(self.src) != self._nsrc or s.pesa() != self._pesa.get(path):
            self._aligera(path)
        return s

    def _aligera(self, path):
        """Cada video abierto cuesta unos 30 MB en 1080p, y cada foto hasta 20: al pasar del tope se sueltan los más viejos."""
        for img, tope in ((False, MEM_VIDEO), (True, MEM_FOTO)):
            L = [k for k, v in self.src.items() if v.is_img == img]
            tot = sum(self.src[k].pesa() for k in L)
            for k in L:
                if tot <= tope or k == path:
                    break
                tot -= self.src[k].pesa()
                self.src.pop(k).cierra()
        self._nsrc, self._pesa = len(self.src), {k: v.pesa() for k, v in self.src.items()}

    def plate(self, spec, i, dur, extra_s=1.0, W=None, H=None, box=None):
        """Dibuja una fuente con su cámara. spec: src, in, speed, cam{s,x,y,rz,rx,ry,ease}, fit, flip."""
        W, H = W or self.W, H or self.H
        if spec.get("src") in (None, "black"):
            return np.full((H, W, 3), hex2bgr(spec.get("color", "#000000")), np.uint8)
        srcf = self.source(spec["src"]).frame(spec.get("in", 0) + i / self.fps * spec.get("speed", 1.0))
        if spec.get("flip"):
            srcf = cv2.flip(srcf, 1)
        cam = spec.get("cam", {})
        p = EASE[cam.get("ease", "linear")](clamp(i / max(dur - 1, 1)))
        sh, sw = srcf.shape[:2]
        q = quad(sw, sh, W, H, kf(cam.get("s", [1.0, 1.06]), p) * extra_s, kf(cam.get("x", 0), p), kf(cam.get("y", 0), p),
                 kf(cam.get("rz", 0), p), kf(cam.get("rx", 0), p), kf(cam.get("ry", 0), p), spec.get("fit", "cover"), box)
        small = isinstance(cam.get("s"), list) and min(cam["s"]) < 1 or isinstance(cam.get("s"), (int, float)) and cam["s"] < 1
        return warp(srcf, q, W, H, cv2.BORDER_CONSTANT if small or spec.get("fit") == "contain" else cv2.BORDER_REFLECT_101)

    def shot(self, k, i):
        s = self.shots[k]
        dur = s["dur"]
        W, H = self.W, self.H
        if s.get("step") and not s.get("scene"):                 # cadencia escalonada (~18 fps): se repite 1 de cada N cuadros
            i = i - i // s["step"]
        if s.get("hold") and not s.get("scene"):                 # impresión a pasos: cada imagen dura N cuadros (2 = 12 fps)
            i = i // s["hold"] * s["hold"]
        if s.get("burst"):                # ráfaga: un clip distinto por cuadro
            b = s["burst"]
            sp = dict(s); sp.pop("burst"); sp["src"] = b[min(i // s.get("burst_hold", 1), len(b) - 1)]
            sp.setdefault("in", 1.0)
            f = grade(self.plate(sp, i, dur), s.get("look", "teal"))
            if s.get("tags"):
                tg = s["tags"][min(i, len(s["tags"]) - 1)]
                im = Image.fromarray(f); d = ImageDraw.Draw(im, "RGBA")
                ut = H if fmt(W, H) == "h" else corto(W, H) * 1.25
                fnt = mono_font(int(.024 * ut)); tw = d.textlength("\\ " + tg + " \\", font=fnt)
                d.text((W / 2 - tw / 2, H * .5 - .012 * ut), "\\ " + tg + " \\", font=fnt, fill=(225, 230, 232, 150))
                f = np.asarray(im).copy()
            if s.get("fx", {}).get("iris"):
                r_ = kf(s["fx"]["iris"], EASE["out"](clamp(i / max(dur - 1, 1)))) * corto(W, H)
                m = np.zeros((H, W), np.uint8)
                cv2.circle(m, (W // 2, H // 2), int(r_), 255, -1, cv2.LINE_AA)
                f = cv2.bitwise_and(f, cv2.merge([m, m, m]))
                cv2.circle(f, (W // 2, H // 2), int(r_), (40, 44, 46), max(int(corto(W, H) * .012), 2), cv2.LINE_AA)
            return f
        p = clamp(i / max(dur - 1, 1))
        extra, zb = 1.0, 0.0
        cam = s.get("cam", {})
        if isinstance(cam.get("s"), list) and cam.get("auto_blur", True) and dur > 1:
            # desenfoque radial proporcional a la escala por cuadro (empujes exponenciales)
            e_ = EASE[cam.get("ease", "linear")]
            s0 = kf(cam["s"], e_(clamp((i - 1) / (dur - 1)))); s1 = kf(cam["s"], e_(p))
            ratio = s1 / max(s0, 1e-6)
            if ratio > 1.03 or ratio < .97:
                zb = min(abs(ratio - 1) * 1.1, .5)
        tin, tout = s.get("tin", {}), s.get("tout", {})
        if tin.get("type") == "zoom" and i < tin.get("frames", 4):
            q = 1 - (i + 1) / (tin["frames"] + 1)
            extra *= 1 + tin.get("amt", .7) * q ** 2
            zb = max(zb, tin.get("blur", .35) * q)
        if tout.get("type") == "zoom" and i >= dur - tout.get("frames", 4):
            q = (i - (dur - tout["frames"]) + 1) / tout["frames"]
            extra *= 1 + tout.get("amt", .9) * q ** 3
            zb = max(zb, tout.get("blur", .4) * q)
        if s.get("scene"):
            if s["scene"] not in PLUGIN_SHOTS:
                raise SystemExit(f"escena desconocida: {s['scene']} (¿falta kit/fx/*.py?)")
            f = PLUGIN_SHOTS[s["scene"]](self, s, i, k)
            if s.get("cam"):                    # cámara del motor también sobre escenas generadas
                cam = s["cam"]; pc = EASE[cam.get("ease", "linear")](p)
                q = quad(W, H, W, H, kf(cam.get("s", 1), pc) * extra, kf(cam.get("x", 0), pc), kf(cam.get("y", 0), pc),
                         kf(cam.get("rz", 0), pc), kf(cam.get("rx", 0), pc), kf(cam.get("ry", 0), pc))
                f = warp(f, q, W, H)
            f = grade(f, s.get("look", "none"))
            fx_ = s.get("fx", {})
            if fx_.get("dof"):
                d = fx_["dof"]; f = tilt_dof(f, d.get("strength", 1), d.get("axis", "y"), d.get("focus", .5), d.get("width", .3))
            if fx_.get("gain") is not None:
                f = cv2.convertScaleAbs(f, alpha=kf(fx_["gain"], p))
            if fx_.get("blowout") and i >= dur - fx_["blowout"]:
                f = cv2.addWeighted(f, .45, np.full_like(f, 255), .55, 0)
            if fx_.get("matte"):
                m = np.zeros((H, W), np.uint8)
                pts = (np.array(fx_["matte"], np.float32) * [W, H]).astype(np.int32)
                cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
                f = cv2.bitwise_and(f, cv2.merge([m, m, m]))
        elif s.get("wall"):
            # muro de tarjetas en 3 profundidades con retroceso de cámara (1 -> 0.22, casi todo en 8 cuadros)
            w = s["wall"]
            rnd = random.Random(k)
            z = lerp(w.get("s", [1, .22])[0], w.get("s", [1, .22])[1], EASE["inout"](clamp(i / max(w.get("frames", 16), 1))))
            f = np.full((H, W, 3), hex2bgr("#0b0a0c"), np.uint8)
            cards = []
            for n_ in range(w.get("n", 25)):
                cards.append((rnd.uniform(.6, 1.6), rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2), rnd.uniform(.5, 1.0), w["srcs"][n_ % len(w["srcs"])]))
            cards[0] = (1.0, 0, 0, 1.0, w["srcs"][0])
            for depth, bx, by, size, src in sorted(cards, key=lambda c_: c_[0]):
                im = self.source(src).frame(1.0 + i / self.fps)
                sc = z ** (1 / depth) if depth != 1 else z
                uw, uh = W * .43, H * .43
                if fmt(W, H) != "h":              # vertical: tarjetas de 0.7 W y filas a la altura de una tarjeta
                    uw = W * .7; uh = uw * im.shape[0] / im.shape[1] * 1.04
                cw = int(uw * size * sc); ch = int(cw * im.shape[0] / im.shape[1])
                if cw < 8: continue
                cx_, cy_ = int(W / 2 + bx * uw * sc), int(H / 2 + by * uh * sc)
                x0_, y0_ = cx_ - cw // 2, cy_ - ch // 2
                x1_, y1_ = min(x0_ + cw, W), min(y0_ + ch, H)
                if x1_ <= max(x0_, 0) or y1_ <= max(y0_, 0): continue
                t_ = grade(cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA), s.get("look", "none"))
                if abs(depth - 1) > .25:
                    t_ = cv2.GaussianBlur(t_, (0, 0), 2 + 6 * abs(depth - 1))
                f[max(y0_, 0):y1_, max(x0_, 0):x1_] = t_[max(-y0_, 0):max(-y0_, 0) + y1_ - max(y0_, 0), max(-x0_, 0):max(-x0_, 0) + x1_ - max(x0_, 0)]
            if 0 < i < w.get("frames", 16):
                zb = .25 * math.sin(math.pi * i / w.get("frames", 16))
        elif s.get("split"):
            # pantalla partida: N columnas, cada una con su fuente
            # en vertical las partes se apilan en filas ("split_dir": "cols" | "rows" lo fuerza)
            n = len(s["split"])
            gap = int(s.get("gap", .004) * W)
            f = np.zeros((H, W, 3), np.uint8)
            rows_ = s.get("split_dir", "rows" if fmt(W, H) == "v" else "cols") == "rows"
            cw = ((H if rows_ else W) - gap * (n - 1)) // n
            for j, sp in enumerate(s["split"]):
                pl = self.plate(sp, i, dur, extra, W if rows_ else cw, cw if rows_ else H)
                pl = grade(pl, sp.get("look", s.get("look", "teal")))
                if rows_:
                    f[j * (cw + gap): j * (cw + gap) + cw] = pl
                else:
                    f[:, j * (cw + gap): j * (cw + gap) + cw] = pl
        else:
            f = self.plate(s, i, dur, extra)
            fx = s.get("fx", {})
            if fx.get("dof"):
                d = fx["dof"]
                f = tilt_dof(f, d.get("strength", 1), d.get("axis", "y"), d.get("focus", .5), d.get("width", .3))
            if fx.get("mblur"):
                f = dir_blur(f, kf(fx["mblur"], p) * W, fx.get("mblur_ang", 0))
            zb = max(zb, kf(fx.get("zblur", 0), p))
            if fx.get("barrel"):
                f = barrel(f, fx["barrel"])
            if fx.get("rblur"):
                f = rot_blur(f, kf(fx["rblur"], p))
            lk = s.get("look", "none" if s.get("src") in (None, "black") else "teal")
            if fx.get("flicker"):             # parpadeo de duotono: cambia de look en cada paso
                lk = fx["flicker"][random.Random(k * 977 + i // max(s.get("hold", 2), 1)).randrange(len(fx["flicker"]))]
            f = grade(f, lk)
            if fx.get("vsmear"):              # barrido vertical de luces (3-5 cuadros): [inicio, fin]
                a_, b_ = fx["vsmear"]
                if a_ <= i < b_:
                    env = math.sin(math.pi * (i - a_ + .5) / (b_ - a_))
                    hi = cv2.threshold(f, 130, 255, cv2.THRESH_TOZERO)[1]
                    f = cv2.max(f, dir_blur(hi, int(300 * env) + 2, 90))
            if fx.get("iris"):                # ocular: círculo que se cierra sobre el material (corte por coincidencia de círculos)
                r_ = kf(fx["iris"], EASE["out"](p)) * corto(W, H)
                m = np.zeros((H, W), np.uint8)
                cv2.circle(m, (W // 2, H // 2), int(r_), 255, -1, cv2.LINE_AA)
                f = cv2.bitwise_and(f, cv2.merge([m, m, m]))
                cv2.circle(f, (W // 2, H // 2), int(r_), (40, 44, 46), max(int(corto(W, H) * .012), 2), cv2.LINE_AA)
            if fx.get("gain") is not None:          # rampa de exposición dentro del plano
                f = cv2.convertScaleAbs(f, alpha=kf(fx["gain"], p))
            if fx.get("blowout") and i >= dur - fx["blowout"]:   # cola sobreexpuesta antes de cortar a oscuro
                f = cv2.addWeighted(f, .45, np.full_like(f, 255), .55, 0)
            if fx.get("matte"):                     # ventana poligonal: fuera queda negro
                m = np.zeros((H, W), np.uint8)
                pts = (np.array(fx["matte"], np.float32) * [W, H]).astype(np.int32)
                pts[:, 0] += int(4 * math.sin(i * .7))
                cv2.fillPoly(m, [pts], 255, cv2.LINE_AA)
                f = cv2.bitwise_and(f, cv2.merge([m, m, m]))
            if fx.get("inv_tail") and i >= dur - fx["inv_tail"] or fx.get("inv_head") and i < fx["inv_head"]:
                f = cv2.bitwise_not(f)              # negativo solo del material (el subtítulo queda blanco)
            if fx.get("invert"):
                iv = fx["invert"]
                if iv is True or (isinstance(iv, list) and iv[0] <= i < iv[1]):
                    f = cv2.bitwise_not(f)
            if fx.get("mirror"):
                # caleidoscopio simple: espejo horizontal (y vertical si "quad")
                half = f[:, : W // 2]
                f = np.concatenate([half, cv2.flip(half, 1)], 1)
                if fx["mirror"] == "quad":
                    top = f[: H // 2]
                    f = np.concatenate([top, cv2.flip(top, 0)], 0)
        if s.get("fx", {}).get("scan"):        # líneas de barrido (periodo 5 px, ~8 %)
            f[::5] = cv2.convertScaleAbs(f[::5], alpha=1 - s["fx"]["scan"])
        if s.get("scene"):                      # negativos también en escenas de plugin
            fx_ = s.get("fx", {})
            if fx_.get("inv_tail") and i >= dur - fx_["inv_tail"] or fx_.get("inv_head") and i < fx_["inv_head"] or fx_.get("invert") is True:
                f = cv2.bitwise_not(f)
        f = zoom_blur(f, zb)
        # tarjetas (imagen dentro de imagen)
        for c in s.get("cards", []):
            self.card(f, c, i, dur)
        if tin.get("type") == "rgb" and i < tin.get("frames", 4):
            f = rgb_split(f, tin.get("px", 14) * (1 - i / tin["frames"]))
        if tin.get("type") == "invert" and i < tin.get("frames", 2):
            f = cv2.bitwise_not(f)
        return f

    def card(self, f, c, i, dur):
        """Tarjeta flotante: captura/recorte con borde y sombra, entra con escala y deriva."""
        W, H = self.W, self.H
        st = c.get("start", 0)
        if i < st:
            return
        li = i - st
        p = clamp(li / max(dur - st - 1, 1))
        ein = EASE["out"](clamp((li + 1) / c.get("in_frames", 5)))
        srcf = self.source(c["src"]).frame(c.get("in", 0) + li / self.fps)
        if c.get("look"):
            srcf = grade(srcf, c["look"])
        sh, sw = srcf.shape[:2]
        bw = c.get("w", .35) * W
        sc = bw / sw * lerp(c.get("pop", 1.15), 1, ein) * kf(c.get("s", [1, 1.04]), p)
        q = quad(sw, sh, W, H, 1.0, kf(c.get("x", 0), p), kf(c.get("y", 0), p), kf(c.get("rz", 0), p),
                 kf(c.get("rx", 0), p), kf(c.get("ry", 0), p), "cover", (sw * sc, sh * sc))
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), q)
        img = cv2.warpPerspective(srcf, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        mask = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(mask, q.astype(np.int32), 255, cv2.LINE_AA)
        if c.get("shadow", .5) > 0:
            shd = cv2.GaussianBlur(cv2.resize(mask, (W // 4, H // 4)), (0, 0), 8)
            shd = cv2.resize(shd, (W, H))
            Ms = np.float32([[1, 0, 0], [0, 1, H * .02]])
            shd = cv2.warpAffine(shd, Ms, (W, H))
            dark = cv2.merge([255 - cv2.convertScaleAbs(shd, alpha=c.get("shadow", .5) * ein)] * 3)
            f[:] = cv2.multiply(f, dark, scale=1 / 255)
        f[:] = mezcla(f, img, cv2.convertScaleAbs(mask, alpha=ein))
        if c.get("border", 1):
            cv2.polylines(f, [q.astype(np.int32)], True, hex2bgr(c.get("border_color", "#cfd6d8")), c.get("border", 1), cv2.LINE_AA)

    def caption(self, f, g):
        """Subtítulo acumulativo: la frase completa se maqueta centrada y cada palabra aparece
        de golpe en su posición final (sin fundido). 'new' abre frase; 'clear' la borra.
        Una frase puede llevar "grow": [1.0, 1.62] para crecer entera (línea de énfasis)."""
        cs = self.cap_style
        if not hasattr(self, "_phr"):
            self._phr, cur = [], None
            for c in self.caps:
                if c.get("clear"):
                    if cur: cur["end"] = c["f"] + c.get("fade_out", 0); cur["fade_from"] = c["f"] if c.get("fade_out") else None
                    cur = None
                    continue
                if c.get("new") or cur is None:
                    if cur and cur["end"] is None: cur["end"] = c["f"]
                    cur = {"words": [], "end": None, "big": c.get("big"), "grow": c.get("grow"), "y": c.get("y"), "x": c.get("x")}
                    self._phr.append(cur)
                cur["words"].append((c["f"], c["w"]))
        ph = None
        for p_ in self._phr:
            if p_["words"][0][0] <= g and (p_["end"] is None or g < p_["end"]):
                ph = p_
        if ph is None:
            return
        W, H = self.W, self.H
        px = int((ph["big"] or cs["size"]) * H)
        shown = [w for (fw, w) in ph["words"] if fw <= g]
        full = " ".join(w for _, w in ph["words"])
        part = " ".join(shown)
        rg_full = text_rgba(full, px, cs["weight"], cs["color"], cs["tracking"], cs["shadow"])
        rg = text_rgba(part, px, cs["weight"], cs["color"], cs["tracking"], cs["shadow"])
        sc = 1.0
        gmax = ph["grow"][1] if ph["grow"] else 1.0
        maxw = cs.get("max_w", 0.9) * W
        if rg_full.shape[1] * gmax > maxw and len(ph["words"]) > 1 and cs.get("wrap", True):
            return self._caption_wrap(f, g, ph, px, maxw / gmax)
        if ph["grow"]:
            f0, f1 = ph["words"][0][0], ph["words"][-1][0]
            t = clamp((g - f0) / max(f1 - f0 + 5, 1))
            sc = lerp(ph["grow"][0], ph["grow"][1], t ** 2.6 if t < .8 else .8 ** 2.6 + (1 - .8 ** 2.6) * EASE["out"]((t - .8) / .2))
        cx, cy = (ph["x"] or cs["x"]) * W, (ph["y"] or cs["y"]) * H
        x0 = cx if cs.get("anchor") == "l" else cx - rg_full.shape[1] * sc / 2
        if cs.get("auto") and self._fondo_claro(f, cx, cy, rg_full.shape[1] / 2, px / 2):      # sobre blanco, el subtítulo pasa a negro
            rg = text_rgba(part, px, cs["weight"], "#17171a", cs["tracking"], 0)
        a_ = 1.0
        if ph.get("fade_from") is not None and g >= ph["fade_from"]:
            a_ = 1 - (g - ph["fade_from"] + 1) / max(ph["end"] - ph["fade_from"], 1)
        blit(f, rg, x0, cy, a_, sc, anchor="l")

    @staticmethod
    def _fondo_claro(f, cx, cy, mw, mh):
        z = f[int(max(cy - mh, 0)):int(cy + mh) + 1, int(max(cx - mw, 0)):int(cx + mw) + 1]
        return z.size > 0 and z[::4, ::4].mean() > 168

    def _caption_wrap(self, f, g, ph, px, maxw):
        """Frase más ancha que el cuadro (pasa al llevar un EDL horizontal a vertical): renglones centrados,
        cada palabra en su lugar final. Una sola palabra que no cabe se reduce."""
        cs = self.cap_style
        W, H = self.W, self.H
        neg = cs.get("auto") and self._fondo_claro(f, (ph["x"] or cs["x"]) * W, (ph["y"] or cs["y"]) * H, maxw / 2, px)
        tx = lambda t, p=px: text_rgba(t, p, cs["weight"], "#17171a" if neg else cs["color"], cs["tracking"], 0 if neg else cs["shadow"])
        ws = [w for _, w in ph["words"]]
        k = min(1.0, maxw / max(tx(w).shape[1] for w in ws))
        px = max(8, int(px * k))
        lines, cur = [], []
        for j, w in enumerate(ws):
            if cur and tx(" ".join(ws[i] for i in cur + [j]), px).shape[1] > maxw:
                lines.append(cur)
                cur = []
            cur.append(j)
        lines.append(cur)
        sc = 1.0
        if ph["grow"]:
            f0, f1 = ph["words"][0][0], ph["words"][-1][0]
            t = clamp((g - f0) / max(f1 - f0 + 5, 1))
            sc = lerp(ph["grow"][0], ph["grow"][1], t)
        cx, cy = (ph["x"] or cs["x"]) * W, (ph["y"] or cs["y"]) * H
        lh = px * 1.18 * sc
        a_ = 1.0
        if ph.get("fade_from") is not None and g >= ph["fade_from"]:
            a_ = 1 - (g - ph["fade_from"] + 1) / max(ph["end"] - ph["fade_from"], 1)
        for n, ln in enumerate(lines):
            shown = [ws[i] for i in ln if ph["words"][i][0] <= g]
            if not shown:
                continue
            full = tx(" ".join(ws[i] for i in ln), px)
            y = cy + (n - (len(lines) - 1) / 2.0) * lh
            blit(f, tx(" ".join(shown), px), cx - full.shape[1] * sc / 2, y, a_, sc, anchor="l")

    def _capas(self, k, i, f):
        """El plano con sus gráficos y efectos puestos, para transiciones con "capas". Pasado su final, sigue lo que estaba en pantalla."""
        s = self.shots[k]
        f = np.ascontiguousarray(f).copy()
        dentro = lambda d: d.get("start", 0) <= i < d.get("start", 0) + d.get("dur", 10 ** 6) or i >= s["dur"] <= d.get("start", 0) + d.get("dur", 10 ** 6)
        for antes in (True, False):
            for pp in s.get("post", []):
                if bool(pp.get("pre")) == antes and dentro(pp):
                    f = PLUGIN_POST[pp["type"]](f, pp, i, s, self)
            for gx in s.get("gfx", []) if antes else []:
                gx.setdefault("dur", s["dur"] - gx.get("start", 0))
                if dentro(gx) and not gx.get("over_finish"):
                    f = np.ascontiguousarray(f)
                    gfx_draw(f, gx, i - gx.get("start", 0), self.W, self.H, k, self)
        return f

    def frame(self, g):
        k = 0
        for j, s in enumerate(self.shots):
            if s["_start"] <= g:
                k = j
        s = self.shots[k]
        i = g - s["_start"] + s.get("skip", 0)      # "skip": N salta los primeros N cuadros del plano (al empalmar tramos)
        f = self.shot(k, i)
        tin = s.get("tin", {})
        n = tin.get("frames", 0)
        ty = tin.get("type")
        needA = ("glitch", "dip", "fade", "blurfade", "streak")
        capas = False
        if k > 0 and i < n and ty in PLUGIN_TRANS:
            A = self.shot(k - 1, self.shots[k - 1]["dur"] + i)
            capas = tin.get("capas", ty.startswith("co_"))   # la transición actúa sobre los dos planos ya con su letra y sus efectos
            if capas:
                A, f = self._capas(k - 1, self.shots[k - 1]["dur"] + i, A), self._capas(k, i, f)
            f = PLUGIN_TRANS[ty](A, f, i, n, tin, k)
            ty = "_done"
        if k > 0 and i < n and ty in ("tiles", "glitch", "flash", "dip", "fade", "blurfade", "streak"):
            A = self.shot(k - 1, self.shots[k - 1]["dur"] + i) if ty in needA or tin.get("mode") == "swap" else f
            if ty == "tiles" and tin.get("mode") == "read":
                pass
            elif ty == "tiles":
                f = tr_tiles(A, f, i, n, tin, k)
            elif ty == "glitch":
                f = tr_glitch(A, f, i, n, tin, k)
            elif ty == "flash":
                f = tr_flash(A, f, i, n, tin)
            elif ty == "dip":
                f = tr_dip(A, f, i, n, tin)
            elif ty == "blurfade":
                f = tr_blurfade(A, f, i, n, tin)
            elif ty == "streak":
                f = tr_streak(A, f, i, n, tin)
            else:
                f = tr_fade(A, f, i, n, tin)
        elif ty == "tiles" and i < n and tin.get("mode") != "read":
            f = tr_tiles(f, f, i, n, tin, k)
        f = np.ascontiguousarray(f)
        if ty == "tiles" and tin.get("mode") == "read":
            pass
        elif ty == "tiles" and tin.get("seams") and i >= n:
            draw_seams(f, tin)
        # entintado final hacia negro (tout ink / fade)
        tout = s.get("tout", {})
        if tout.get("type") in ("ink", "fadeout") and i >= s["dur"] - tout.get("frames", 4):
            q = (i - (s["dur"] - tout["frames"]) + 1) / tout["frames"]
            f = tr_ink(f, q, k) if tout["type"] == "ink" else cv2.convertScaleAbs(f, alpha=1 - q * tout.get("to", 1.0))
        if tout.get("type") == "tiles_in" and i >= s["dur"] - tout.get("frames", 5):
            # losetas que tapan el plano saliente hasta ~85 % (4, 14, 20, 27 de 32) y se sostienen; el corte ocurre debajo
            j = i - (s["dur"] - tout.get("frames", 5))
            cnt = [4, 14, 20, 27, 27, 27, 27][min(j, 6)]
            tc_, tr_ = grid_fmt(8, 4, self.W, self.H, tout.get("fijo"))
            order = _tiles(tc_, tr_, k + 1, False)
            col = hex2bgr(tout.get("color", "#bbb9b3"))
            for (r_, c_) in order[:cnt]:
                cv2.rectangle(f, (int(c_ * self.W / tc_) + 1, int(r_ * self.H / tr_) + 1), (int((c_ + 1) * self.W / tc_) - 1, int((r_ + 1) * self.H / tr_) - 1), col, -1)
        if tout.get("type") == "pixel" and i >= s["dur"] - 5:
            # tartamudeo pixelado (4 cuadros + 1 limpio): mosaico 128 px -> negativo -> 50 % negativo -> mosaico 16 px
            j = i - (s["dur"] - 5)
            H_, W_ = f.shape[:2]
            if j in (0, 3):
                b_ = 128 if j == 0 else 16
                f = cv2.resize(cv2.resize(f, (max(W_ // b_, 1), max(H_ // b_, 1)), interpolation=cv2.INTER_AREA), (W_, H_), interpolation=cv2.INTER_NEAREST)
            elif j == 1:
                f = cv2.GaussianBlur(cv2.bitwise_not(f), (0, 0), 3)
            elif j == 2:
                f = cv2.GaussianBlur(cv2.addWeighted(f, .5, cv2.bitwise_not(f), .5, 0), (0, 0), 3)
        win = s.get("window")            # ventana 4:3 (u otra) sobre negro con bordes difuminados
        if win:
            ww = int(self.H * win.get("h", 1.0) * win.get("ar", 4 / 3)); hh = int(self.H * win.get("h", 1.0))
            if ww > self.W:                     # no cabe a lo ancho (vertical): misma proporción, 0.94 del ancho
                ww = int(self.W * .94); hh = int(ww / win.get("ar", 4 / 3))
            x0w, y0w = (self.W - ww) // 2, (self.H - hh) // 2
            m = np.zeros((self.H, self.W), np.uint8); m[y0w:y0w + hh, x0w:x0w + ww] = 255
            if win.get("feather", 0):
                m = cv2.GaussianBlur(m, (0, 0), win["feather"])
            if ty == "tiles" and tin.get("mode") == "read" and i < n:
                cols, rows = tin.get("cols", 4), tin.get("rows", 3)
                cnt = min(int(round((i + 1) * cols * rows / n)), cols * rows)
                m2 = np.zeros_like(m)
                for t_ in range(cnt):
                    r_, c_ = divmod(t_, cols)
                    m2[y0w + r_ * hh // rows:y0w + (r_ + 1) * hh // rows, x0w + c_ * ww // cols:x0w + (c_ + 1) * ww // cols] = 255
                m = m2
            f = cv2.multiply(f, cv2.merge([m, m, m]), scale=1 / 255)
            if win.get("grid"):
                cols, rows = win["grid"]
                ov = f.copy()
                for c_ in range(cols + 1):
                    cv2.line(ov, (x0w + c_ * ww // cols, y0w), (x0w + c_ * ww // cols, y0w + hh), (255, 255, 255), 1)
                for r_ in range(rows + 1):
                    cv2.line(ov, (x0w, y0w + r_ * hh // rows), (x0w + ww, y0w + r_ * hh // rows), (255, 255, 255), 1)
                cv2.addWeighted(ov, .45, f, .55, 0, f)
        if ty == "slide" and i < n:      # entrada deslizada con ease-out (~170 px en 8 cuadros)
            off = int(tin.get("px", 170) * (1 - EASE["out"]((i + 1) / n)))
            f = np.roll(f, off, 1); f[:, :off] = 0
        for pp in [] if capas else s.get("post", []):            # POST con "pre": true corre antes de los gráficos (no atenúa logos)
            if pp.get("pre") and pp.get("start", 0) <= i < pp.get("start", 0) + pp.get("dur", 10 ** 6):
                f = PLUGIN_POST[pp["type"]](f, pp, i, s, self)
        over = []                               # gráficos con "over_finish": se dibujan después del acabado (blanco puro)
        for gx in s.get("gfx", []):
            st = gx.get("start", 0)
            gx.setdefault("dur", s["dur"] - st)
            if st <= i < st + gx["dur"]:
                if gx.get("over_finish"):
                    over.append((gx, i - st, k))
                elif not capas:
                    gfx_draw(f, gx, i - st, self.W, self.H, k, self)
        for gx in self.e.get("gfx", []):
            if gx["start"] <= g < gx["start"] + gx.get("dur", 24):
                if gx.get("over_finish"):
                    over.append((gx, g - gx["start"], 99))
                else:
                    gfx_draw(f, gx, g - gx["start"], self.W, self.H, 99, self)
        for pp in [] if capas else s.get("post", []):
            if not pp.get("pre") and pp.get("start", 0) <= i < pp.get("start", 0) + pp.get("dur", 10 ** 6):
                f = PLUGIN_POST[pp["type"]](f, pp, i, s, self)
        if not s.get("clean"):
            fin = self.fin
            if s.get("finish"):                 # acabado propio del plano (útil al unir EDLs)
                key = json.dumps(s["finish"], sort_keys=True)
                if key not in self._fins:
                    self._fins[key] = Finish(self.W, self.H, s["finish"])
                fin = self._fins[key]
            f = fin.apply(f, g)
        for gx, lf_, kk in over:
            gfx_draw(f, gx, lf_, self.W, self.H, kk, self)
        # acentos de 1 cuadro. "white": blanco puro sin subtítulo; "invert": negativo total (subtítulo incluido)
        acc = s.get("accent")           # p. ej. ["white", "invert"] = cuadro 0 blanco, cuadro 1 negativo
        if acc and i < len(acc) and acc[i] == "white":
            return np.full_like(f, 253)
        if acc and i < len(acc) and acc[i] in ("grey", "black"):
            f = np.full_like(f, hex2bgr("#cbc7c8" if acc[i] == "grey" else "#03070b"))
        self.caption(f, g)
        if acc and i < len(acc) and acc[i] == "invert":
            f = cv2.convertScaleAbs(cv2.bitwise_not(f), alpha=.85, beta=40)   # negativo levantado, subtítulo incluido
        elif acc and i < len(acc) and acc[i] == "invert_pure":
            f = cv2.bitwise_not(f)                                             # negativo puro 255 - x
        return f

def hoja(R, cuadros, ancho=None):
    """Hoja de contacto: un cuadro por celda con su número y su segundo. En vertical caben más columnas."""
    alto = fmt(R.W, R.H) == "v"
    w = ancho or (240 if alto else 480)
    h, cols, celdas = int(w * R.H / R.W), 10 if alto else 6, []
    for g in cuadros:
        t = cv2.resize(R.frame(g), (w, h), interpolation=cv2.INTER_AREA)
        for col, gr in (((0, 0, 0), 4), ((0, 255, 255), 1)):
            cv2.putText(t, f"{g}  {g / R.fps:.1f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .5, col, gr, cv2.LINE_AA)
        celdas.append(t)
    cols = min(cols, max(len(celdas), 1))
    celdas += [np.zeros_like(celdas[0])] * (-len(celdas) % cols)
    return np.concatenate([np.concatenate(celdas[r:r + cols], 1) for r in range(0, len(celdas), cols)], 0)

def main():
    global ESCALA
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--still", nargs=2, metavar=("CUADRO", "PNG"), action="append", help="un cuadro; se puede repetir")
    ap.add_argument("--sheet", metavar="JPG", help="hoja de contacto")
    ap.add_argument("--every", type=int, default=6, help="un cuadro de cada N en --sheet")
    ap.add_argument("--range", help="solo del cuadro A al B: A:B")
    ap.add_argument("--escala", type=float, default=1.0, help="vista previa: 0.4 dibuja todo al 40 %% del tamaño, con el mismo encuadre")
    ap.add_argument("--crf", default="16")
    ap.add_argument("--preset", help="preset de x264 (medium; veryfast con --escala)")
    a = ap.parse_args()
    edl = json.load(open(a.edl, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.edl))
    f = faltantes(edl, base)
    if f:                                   # todos de una vez, antes de gastar tiempo de render
        raise SystemExit("No puedo renderizar: faltan %d archivo(s) de material.\n" % len(f) + _falta(f[0])
                         + ("\n  También faltan: " + ", ".join(os.path.basename(x) for x in f[1:]) if len(f) > 1 else ""))
    if not (a.still or a.sheet) and not shutil.which("ffmpeg"):
        raise SystemExit("Falta ffmpeg en el PATH (lo uso para escribir el MP4). Instálalo desde https://ffmpeg.org/download.html "
                         "o con tu gestor de paquetes y vuelve a correr esto. Con --still o --sheet no hace falta.")
    if not (a.still or a.sheet or a.out):
        raise SystemExit("Dime qué hago: salida.mp4, --still CUADRO imagen.png o --sheet hoja.jpg.")
    ESCALA = min(max(a.escala, .1), 1.0)
    R = Render(edl, base)
    if a.still:
        for g, png in a.still:
            cv2.imwrite(png, R.frame(int(g)))
        return
    g0, g1 = 0, R.total
    if a.range:
        x, y = a.range.split(":")
        g0, g1 = int(x), min(int(y), R.total)
    if a.sheet:
        cv2.imwrite(a.sheet, hoja(R, range(g0, g1, a.every)), [cv2.IMWRITE_JPEG_QUALITY, 82])
        return
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{R.W}x{R.H}", "-r", str(R.fps),
           "-i", "-", "-sws_flags", "accurate_rnd+full_chroma_int", "-c:v", "libx264", "-preset", a.preset or ("medium" if ESCALA == 1 else "veryfast"),
           "-crf", a.crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        import fcntl
        fcntl.fcntl(pr.stdin, 1031, 1 << 20)        # F_SETPIPE_SZ (Linux): tubo de 1 MB, 16 veces menos idas y vueltas con ffmpeg
    except Exception:
        pass
    for g in range(g0, g1):
        pr.stdin.write(memoryview(np.ascontiguousarray(R.frame(g))).cast("B"))
        if g % 48 == 0:
            print(f"cuadro {g}/{g1}", flush=True)
    pr.stdin.close()
    if pr.wait():
        raise SystemExit("ffmpeg terminó con error: revisa el mensaje de arriba.")
    print("listo:", a.out)

if __name__ == "__main__":
    main()
