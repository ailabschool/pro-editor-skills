#!/usr/bin/env python3
"""Render del efecto «just start»: plano fijo + palabra en ranura que cambia en el
pulso + clic + respiro + remate centrado, con sonido completo. Variante opcional:
silueta negra sobre color sólido con transición de ventanas rectangulares.

Uso:
  python3 render.py config.json            # render final
  python3 render.py config.json --preview  # mitad de tamaño (540x960 o 960x540), sin loudnorm de 2 pasadas
  python3 render.py config.json --hoja hoja.jpg   # un cuadro por cada estado del texto, sin renderizar
  python3 render.py config.json --formato 16:9   # horizontal 1920x1080 (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO)

Formato: "formato": {"w", "h"} del JSON o --formato (que manda). El tamaño del texto es una fracción del
lado corto (tam_rel_ancho; en vertical el lado corto es el ancho), así la letra mide lo mismo en ambos.

"vertical": {...} y "horizontal": {...} en el JSON pisan lo demás solo en ese formato (encuadre, letra, zoom).
"formato": {"estabilizar": true} clava la toma si la cámara deriva un poco (mide el corrimiento contra el primer cuadro).

Todo se controla desde el JSON (ver plantillas/config_ejemplo.json).
"""
import argparse, json, os, subprocess, sys, tempfile, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import musica  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("config")
ap.add_argument("--preview", action="store_true")
ap.add_argument("--formato", default=None, help="9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO; por defecto el del JSON")
ap.add_argument("--salida", default=None, help="ruta del MP4 (por defecto la del JSON)")
ap.add_argument("--hoja", default=None, help="guarda una hoja con un cuadro por estado y termina")
ap.add_argument("--sin-audio", action="store_true")
args = ap.parse_args()
cfg = json.load(open(args.config))
FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
_f = cfg.get("formato", {}); _w, _h = (FORMATOS.get(args.formato) or tuple(int(v) for v in args.formato.lower().split("x"))) if args.formato else (_f.get("w", 1080), _f.get("h", 1920))
for _k, _v in cfg.get("horizontal" if _w > _h else "vertical", {}).items():
    cfg[_k] = {**cfg.get(_k, {}), **_v} if isinstance(_v, dict) else _v
base_dir = os.path.dirname(os.path.abspath(args.config))
P = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base_dir, p))

F = cfg.get("formato", {})
W, H, FPS = F.get("w", 1080), F.get("h", 1920), F.get("fps", 30)
if args.formato:
    W, H = FORMATOS.get(args.formato) or tuple(int(v) for v in args.formato.lower().split("x"))
if args.preview:
    W, H = W // 2, H // 2
TX = cfg["texto"]; RT = cfg.get("ritmo", {}); LK = cfg.get("look", {}); SI = cfg.get("silueta", {})
AU = cfg.get("audio", {})


def hex2bgr(h):
    h = h.lstrip("#"); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return np.array([b, g, r], np.float32)


# ---------------- línea de tiempo ----------------
bpm = RT.get("bpm", 70); b = 60.0 / bpm
n = len(TX["variables"])
t1 = RT.get("primer_cambio", round(0.875 * b, 3))         # la 1.ª palabra dura un poco menos que un pulso
cambios = [t1 + i * b for i in range(n - 1)]              # tiempos en que cambia la palabra
drop = cambios[-1] if cambios else t1                     # la última palabra de la lista = caída
fin_lista = drop + RT.get("ultima_palabra_pulsos", 1.0) * b
remate = drop + RT.get("remate_pulsos_tras_caida", 1.75) * b
fin_remate = remate + RT.get("dur_remate_pulsos", 3.25) * b
dur_total = RT.get("duracion_total", fin_remate + RT.get("cola_s", 4.8))
respiro = (cambios[-2] if len(cambios) >= 2 else 0.0, drop)
tl = dict(b=b, cambios=cambios, drop=drop, respiro=respiro, remate=remate)

# transición a silueta (opcional)
modo = LK.get("modo", "natural")                          # natural | silueta
trans = None
if modo == "silueta":
    en = SI.get("cambiar_en", "remate")                   # remate | caida | inicio | segundos (número)
    t_sw = {"remate": remate, "caida": drop, "inicio": 0.0}.get(en, en if isinstance(en, (int, float)) else remate)
    s16 = b / 4
    golpes = [t_sw - 3 * s16, t_sw - 2 * s16, t_sw - s16] if t_sw > 0 else []
    ventanas = SI.get("ventanas", [
        {"x0": 0.41, "y0": 0.00, "x1": 0.59, "y1": 1.00, "negativo": False},
        {"x0": 0.15, "y0": 0.53, "x1": 0.85, "y1": 1.00, "negativo": True},
        {"x0": 0.32, "y0": 0.06, "x1": 0.86, "y1": 0.61, "negativo": False}])
    trans = dict(t=t_sw, golpes=golpes, ventanas=ventanas, direccion=SI.get("direccion", "a_silueta"))

print(f"[tl] pulso={b:.3f}s cambios={[round(c,3) for c in cambios]} caida={drop:.3f} remate={remate:.3f}-{fin_remate:.3f} total={dur_total:.2f}")
if trans:
    print(f"[tl] silueta en {trans['t']:.3f}s, golpes {[round(g,3) for g in trans['golpes']]}")

# ---------------- entrada ----------------
src = P(cfg["entrada"])
if not os.path.exists(src):
    raise SystemExit(f"Falta {src}. Si es el ejemplo de la skill, bájalo con: python3 scripts/bajar_material.py")
es_img = os.path.splitext(src)[1].lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff")
off = cfg.get("inicio_clip", 0.0)
encuadre = F.get("encuadre", "llenar")                     # llenar | banda
cx = F.get("centro_x", 0.5)                               # número, o [al abrir, en el remate] para seguir a quien se mueve


reloj = [0.0]
desp = [0.0, 0.0]                                             # corrimiento de la cámara respecto al primer cuadro (px del clip)
_ref = None


def medir_deriva(img):
    """Cuánto se corrió la toma: el recorte con más contraste del primer cuadro se busca en el actual."""
    global _ref
    e = 960 / img.shape[1]; g = cv2.cvtColor(cv2.resize(img, None, fx=e, fy=e, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    if _ref is None:
        a, b_, c, d = F.get("zona_fija", [0.2, 0.25, 0.8, 0.95]); m = [int(a * w), int(b_ * h), int(c * w), int(d * h)]
        _ref = (g[m[1]:m[3], m[0]:m[2]].copy(), m, e); return
    t, m, e = _ref; R = 90; x0, y0 = max(0, m[0] - R), max(0, m[1] - R)
    z = g[y0:min(h, m[3] + R), x0:min(w, m[2] + R)]; q = cv2.matchTemplate(z, t, cv2.TM_CCOEFF_NORMED); _, _, _, (px, py) = cv2.minMaxLoc(q)
    def sub(a, i):                                           # afina por debajo del pixel con una parábola
        if 0 < i < len(a) - 1:
            l, c, r_ = a[i - 1], a[i], a[i + 1]; k = l - 2 * c + r_; return 0.5 * (l - r_) / k if k else 0
        return 0
    dx = px + sub(q[py], px) + x0 - m[0]; dy = py + sub(q[:, px], py) + y0 - m[1]
    k = 0.5 if (desp[0] or desp[1]) else 1.0                  # suaviza para que no tiemble
    desp[0] += (-dx / e - desp[0]) * k; desp[1] += (-dy / e - desp[1]) * k


def ajustar(img):
    h, w = img.shape[:2]
    if encuadre == "banda":
        asp = F.get("banda_aspecto", 4 / 3)
        bw, bh = W, int(round(W / asp))
        s = max(bw / w, bh / h); r = cv2.resize(img, (int(w * s + 0.5), int(h * s + 0.5)), interpolation=cv2.INTER_AREA)
        x0 = int((r.shape[1] - bw) * (cx[0] if isinstance(cx, list) else cx)); y0 = (r.shape[0] - bh) // 2
        canvas = np.empty((H, W, 3), np.uint8); canvas[:] = hex2bgr(F.get("fondo_banda", "#000000")).astype(np.uint8)
        yb = (H - bh) // 2; canvas[yb:yb + bh] = r[y0:y0 + bh, x0:x0 + bw]
        return canvas
    s = max(W / w, H / h) * F.get("zoom", 1.0)
    c = cx if not isinstance(cx, list) else cx[0] + (cx[1] - cx[0]) * (lambda q: q * q * (3 - 2 * q))(min(1.0, reloj[0] / max(0.1, remate)))
    x0 = (w * s - W) * c - desp[0] * s; y0 = (h * s - H) * F.get("centro_y", 0.5) - desp[1] * s
    x0 = min(max(x0, 0), w * s - W); y0 = min(max(y0, 0), h * s - H)
    M = np.float32([[s, 0, -x0], [0, s, -y0]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def borrar_marcas(img, k):
    """"borrar" en el JSON: quita letras o logotipos claros sobre tela oscura (una marca ajena en la ropa). Cada tramo es una lista
    [cuadro, x0, y0, x1, y1] en px de la toma; la caja viaja entre claves y ahí se quitan los trazos claros más angostos que "trazo"."""
    for tr in cfg.get("borrar", []):
        c = np.array(tr["cuadros"], np.float64)
        if not c[0, 0] <= k <= c[-1, 0]:
            continue
        x0, y0, x1, y1 = (int(np.interp(k, c[:, 0], c[:, j])) for j in (1, 2, 3, 4)); d = tr.get("trazo", 45); h, w = img.shape[:2]
        X0, Y0, X1, Y1 = max(0, x0 - d), max(0, y0 - d), min(w, x1 + d), min(h, y1 + d); z = img[Y0:Y1, X0:X1]
        if z.size == 0:
            continue
        lim = cv2.morphologyEx(z, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)))
        lim = cv2.GaussianBlur(lim, (0, 0), d / 10)
        hsv = cv2.cvtColor(z, cv2.COLOR_BGR2HSV); m = ((z.max(2).astype(int) - lim.max(2) > 7) & (hsv[..., 1] < tr.get("sat_max", 34)) & (hsv[..., 2] < tr.get("luz_max", 200))).astype(np.uint8)
        m = cv2.dilate(m, np.ones((7, 7), np.uint8)).astype(np.float32)
        caja = np.zeros(m.shape, np.float32); caja[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = 1
        a = (cv2.GaussianBlur(m, (0, 0), 2.5) * cv2.GaussianBlur(caja, (0, 0), 3))[..., None]
        img = img.copy(); img[Y0:Y1, X0:X1] = (z * (1 - a) + lim * a).astype(np.uint8)
    return img


class Fuente:
    def __init__(self):
        if es_img:
            self.img = cv2.imread(src); self.cap = None
        else:
            self.cap = cv2.VideoCapture(src); self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.cap.set(cv2.CAP_PROP_POS_MSEC, off * 1000); self.last = None; self.pos = off
    def frame(self, t):
        if es_img:
            z = 1 + LK.get("empuje_imagen", 0.03) * t / dur_total   # empuje lento opcional
            h, w = self.img.shape[:2]; cw, ch = int(w / z), int(h / z)
            return ajustar(self.img[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw])
        target = off + t
        while self.last is None or self.pos + 1 / self.fps <= target + 1e-6:
            ok, f = self.cap.read()
            if not ok:
                break                                       # si se acaba el clip, congela el último cuadro
            if F.get("estabilizar"):
                medir_deriva(f)
            if cfg.get("borrar"):
                f = borrar_marcas(f, int(self.cap.get(cv2.CAP_PROP_POS_FRAMES)) - 1)
            self.last = f; self.pos = self.cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        return ajustar(self.last)


# ---------------- look ----------------
def grade(img):
    g = LK.get("grade", "tarde")
    if g == "ninguno":
        return img.astype(np.float32)
    x = img.astype(np.float32) / 255
    lum = (0.114 * x[..., 0] + 0.587 * x[..., 1] + 0.299 * x[..., 2])[..., None]
    x = x * LK.get("exposicion", 1.0)
    c = LK.get("contraste", 1.12)
    x = np.clip((x - 0.5) * c + 0.5, 0, 1)
    sat = LK.get("saturacion", 1.08)
    x = lum + (x - lum) * sat
    sombra = np.array(LK.get("tinte_sombras_bgr", [0.10, 0.03, -0.02]), np.float32)   # azul en negros
    alta = np.array(LK.get("tinte_altas_bgr", [-0.05, 0.0, 0.04]), np.float32)        # ámbar en altas
    vg = LK.get("vineta_natural", 0)
    if vg:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = x * (1 - vg * np.clip(((xx / W - 0.5) * 1.5) ** 2 + ((yy / H - 0.5) * 1.35) ** 2, 0, 1))[..., None]
    x = x + (1 - lum) ** 2 * sombra + lum ** 2 * alta
    return np.clip(x, 0, 1) * 255


def look_silueta(img_graded, mask):
    """mask float 0..1 (1 = sujeto). Fondo teñido de un solo color, sujeto negro."""
    col = hex2bgr(LK.get("color", "#D0000A"))
    x = img_graded / 255
    lum = 0.114 * x[..., 0] + 0.587 * x[..., 1] + 0.299 * x[..., 2]
    gam = LK.get("silueta_gamma", 0.8)
    l2 = np.clip((lum - lum.min()) / max(1e-3, np.percentile(lum, 99.5) - lum.min()), 0, 1) ** gam
    oscuro = col * LK.get("silueta_oscuro", 0.16)
    bg = oscuro[None, None] * (1 - l2[..., None]) + col[None, None] * l2[..., None]
    # viñeta
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - LK.get("vineta", 0.35) * (((xx / W - 0.5) * 1.6) ** 2 + ((yy / H - 0.5) * 1.2) ** 2)
    bg *= np.clip(v, 0, 1)[..., None]
    return bg * (1 - mask[..., None])


# ---------------- máscaras ----------------
mask_dir = None
if trans:
    mask_dir = P(SI.get("carpeta_mascaras", "mascaras_cache"))
    os.makedirs(mask_dir, exist_ok=True)


def refinar(m, frame_bgr):
    """Endurece la máscara, rellena huecos y suma los píxeles oscuros pegados al sujeto
    (caras o gorras que el modelo deja grises)."""
    lo, hi = SI.get("endurecer", [0.25, 0.6])
    m = np.clip((m - lo) / max(1e-3, hi - lo), 0, 1)
    k = max(3, int(0.008 * W) | 1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    thr = SI.get("rellenar_oscuro", 80)
    if thr:
        g = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        cerca = cv2.dilate((m > 0.5).astype(np.uint8), np.ones((3 * k, 3 * k), np.uint8))
        m = np.maximum(m, ((g < thr) & (cerca > 0)).astype(np.float32))
    return cv2.GaussianBlur(m, (0, 0), SI.get("pluma_px", 1.2))


def mascara(i, frame_bgr):
    return refinar(mascara_cruda(i, frame_bgr), frame_bgr)


def mascara_cruda(i, frame_bgr):
    """Busca la máscara del cuadro i en la carpeta; si falta, la calcula con el método
    configurado (rembg | fondo_fijo | umbral) y la guarda."""
    import hashlib                                              # el caché distingue tamaño, encuadre y ajustes: la máscara de un formato no sirve en otro
    clave = hashlib.md5(json.dumps([frame_bgr.shape[:2], SI, F, cfg.get("clip")], sort_keys=True, default=str).encode()).hexdigest()[:8]
    path = os.path.join(mask_dir, f"{clave}_m{i:05d}.png")
    propia = os.path.join(mask_dir, f"m{i:05d}.png")            # máscaras hechas aparte: valen si tienen la misma proporción
    if os.path.exists(propia):
        mh, mw = cv2.imread(propia, cv2.IMREAD_GRAYSCALE).shape
        if abs(mw / mh - W / H) < 0.02:
            path = propia
    if os.path.exists(path):
        m = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if m.shape != (H, W):
            m = cv2.resize(m, (W, H))
        return m.astype(np.float32) / 255
    metodo = SI.get("metodo", "rembg")
    if metodo == "rembg":
        from rembg import new_session, remove
        global _sess
        if "_sess" not in globals():
            _sess = new_session(SI.get("modelo_rembg", "u2netp"))
        sm = cv2.resize(frame_bgr, (W * 512 // max(W, H), H * 512 // max(W, H)))
        rgba = np.array(remove(Image.fromarray(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB)), session=_sess, only_mask=True))
        m = cv2.resize(rgba, (W, H), interpolation=cv2.INTER_LINEAR)
    elif metodo == "umbral":                                   # sujeto más oscuro que el fondo
        g = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        _, m = cv2.threshold(g, SI.get("umbral", 70), 255, cv2.THRESH_BINARY_INV)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    else:                                                      # fondo_fijo: diferencia contra la mediana del plano
        global _fondo
        if "_fondo" not in globals():
            fu = Fuente(); muestras = [fu.frame(t) for t in np.linspace(0, dur_total - 0.05, 25)]
            _fondo = np.median(np.stack(muestras), 0).astype(np.float32)
        d = np.abs(frame_bgr.astype(np.float32) - _fondo).max(2)
        g = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        m = ((d > SI.get("umbral_dif", 45)) & (g < SI.get("max_luz_sujeto", 90))).astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    cv2.imwrite(path, m)
    return m.astype(np.float32) / 255


# ---------------- texto ----------------
_FUENTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fuentes")
def font(path, size):
    """Fuente por ruta o por nombre de archivo de assets/fuentes. Nunca se sustituye por otra en silencio."""
    for c in (path, os.path.join(_FUENTES, os.path.basename(path))):
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    raise SystemExit(f"No encuentro la fuente {path}. Copia la skill completa (carpeta assets/fuentes) o pon en el JSON la ruta de un .ttf que exista.")


tam = int(TX.get("tam_rel_ancho", 0.05) * min(W, H))          # fracción del lado corto (= ancho en vertical)
fb = font(TX.get("fuente_bold", "InterDisplay-Bold.otf"), tam)
fr = font(TX.get("fuente_regular", "InterDisplay-Regular.otf"), tam)
color_txt = tuple(int(v) for v in hex2bgr(TX.get("color", "#FFFFFF"))[::-1])
y_base = int(TX.get("y_base", 0.51) * H)
esp = fr.getlength(" ")
orden = TX.get("orden", "fija_primero")                       # fija_primero | fija_despues
fija = TX["fija"]
wf = fb.getlength(fija)
wmax = max(fr.getlength(v) for v in TX["variables"])
if TX.get("x_ancla") is None:                                 # centra la combinación más larga
    x_anc = (W - (wf + esp + wmax)) / 2 + (0 if orden == "fija_primero" else wmax + esp)
else:
    x_anc = TX["x_ancla"] * W
margen = 0.06 * W
if orden == "fija_primero":
    x_anc = min(max(x_anc, margen), W - margen - (wf + esp + wmax))
else:
    x_anc = min(max(x_anc, margen + wmax + esp), W - margen - wf)


def capa_texto(partes):
    """partes: lista de (texto, fuente, x). Devuelve RGBA numpy."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, f, x in partes:
        d.text((x, y_base), t, font=f, fill=color_txt + (255,), anchor="ls")
    return np.array(im)


cache_txt = {}


def texto_en(t):
    """devuelve (clave, alpha) del texto visible en t."""
    if t < fin_lista:
        k = sum(1 for c in cambios if t >= c)
        fade = RT.get("fundido_salida_cuadros", 2) / FPS
        a = 1.0 if t < fin_lista - fade else max(0.0, (fin_lista - t) / fade)
        return ("v", k), a
    if remate <= t < fin_remate:
        return ("r",), 1.0
    return None, 0


def construir(clave):
    if clave in cache_txt:
        return cache_txt[clave]
    if clave[0] == "v":
        v = TX["variables"][clave[1]]
        if orden == "fija_primero":
            partes = [(fija, fb, x_anc), (v, fr, x_anc + wf + esp)]
        else:
            partes = [(v, fr, x_anc - esp - fr.getlength(v)), (fija, fb, x_anc)]
    else:
        r = TX["remate"]                                       # [palabra en negrita, resto en regular]
        r = [r] if isinstance(r, str) else r
        r1, r2 = r[0], " ".join(r[1:])
        w1 = fb.getlength(r1); w2 = fr.getlength(r2) if r2 else 0
        x0 = x_anc if TX.get("x_remate") == "ancla" else (W - (w1 + (esp + w2 if r2 else 0))) / 2   # centrado, o donde estaba la palabra fija
        partes = [(r1, fb, x0)] + ([(r2, fr, x0 + w1 + esp)] if r2 else [])
    arr = capa_texto(partes)
    cache_txt[clave] = (arr[..., :3][..., ::-1].astype(np.float32), arr[..., 3:].astype(np.float32) / 255)
    return cache_txt[clave]


# ---------------- grano ----------------
rng = np.random.default_rng(11)
gr = LK.get("grano", 0.03)
granos = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) * gr * 255 for _ in range(6)]


# ---------------- audio ----------------
tmp = tempfile.mkdtemp(prefix="jstart_")
wav = os.path.join(tmp, "mezcla.wav")
if AU.get("musica", "generada") == "generada":
    st, sr = (np.zeros((48000, 2), np.float32), 48000) if (args.hoja or args.sin_audio) else musica.generar(tl, dur_total, silueta_golpes=(trans["golpes"] if trans else None), semilla=AU.get("semilla", 3))
    musica.guardar_wav(wav, st, sr)
else:
    # pista propia: se recorta y se le agregan los clics; la estructura (adelgazada/caída) se logra con filtros
    pista = P(AU["musica"]); ini = AU.get("inicio_pista", 0.0)
    flt = (f"[0:a]atrim={ini}:{ini + dur_total},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
           f"highpass=f=300:enable='lt(t,{respiro[0]})',lowpass=f=3000:enable='lt(t,{respiro[0]})',"
           f"volume=0.08:enable='between(t,{respiro[0]},{drop})'[m]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pista, "-filter_complex", flt, "-map", "[m]", wav], check=True)
    import wave
    with wave.open(wav) as w_:
        x = np.frombuffer(w_.readframes(w_.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32767
    for c in cambios:
        i = int((c - 1 / 30) * 48000); cl = musica.clic(); x[i:i + len(cl)] += cl[:, None]
    musica.guardar_wav(wav, x, 48000)

wav_norm = os.path.join(tmp, "norm.wav")
ln = "loudnorm=I=-14:TP=-1.5:LRA=11"   # -1.5 deja margen al AAC para quedar <= -1 dBTP
if not (args.preview or args.hoja or args.sin_audio):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ln += (f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
           f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
# limitador con sobremuestreo 4x: el AAC sube ~0.5-1 dB los picos verdaderos; así el MP4 queda <= -1 dBTP
lim = "aresample=192000,alimiter=limit=0.75:attack=0.5:release=60:level=disabled,aresample=48000"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", ln + "," + lim, wav_norm], check=True)

# ---------------- video ----------------
salida = os.path.abspath(args.salida) if args.salida else P(cfg.get("salida", "prueba.mp4"))
if args.preview:
    salida = salida.replace(".mp4", "_preview.mp4")
os.makedirs(os.path.dirname(salida), exist_ok=True)
con_a = not args.sin_audio
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       *(["-i", wav_norm, "-map", "0:v", "-map", "1:a"] if con_a else []), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(cfg.get("crf", 20)), "-pix_fmt", "yuv420p",
       *(["-c:a", "aac", "-b:a", "192k", "-shortest"] if con_a else []), "-movflags", "+faststart",
       "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact", salida]
pr = None if args.hoja else subprocess.Popen(cmd, stdin=subprocess.PIPE)
fu = Fuente()
N = int(round(dur_total * FPS))


def ventana_activa(t):
    """devuelve (índice de ventana o None, estado_global) en la transición."""
    if not trans:
        return None, "natural"
    a_sil = trans["direccion"] == "a_silueta"
    if t >= trans["t"]:
        return None, "silueta" if a_sil else "natural"
    for k, g in enumerate(trans["golpes"]):
        g_fin = trans["golpes"][k + 1] if k + 1 < len(trans["golpes"]) else trans["t"]
        if g <= t < g_fin:
            return k, "natural" if a_sil else "silueta"
    return None, "natural" if a_sil else "silueta"


estados = sorted({int(FPS * x) for x in [0.1] + [c + 0.3 for c in cambios] + ([(g + 0.05) for g in trans["golpes"]] if trans else []) + [fin_lista + 0.3 if not trans else remate - 0.7, remate + 0.5, fin_remate - 0.2, dur_total - 0.3]})
muestras = []
for i in (estados if args.hoja else range(N)):
    t = i / FPS
    reloj[0] = t
    raw = fu.frame(t)
    base = grade(raw)
    k, estado = ventana_activa(t)
    necesita_sil = trans is not None and (estado == "silueta" or k is not None)
    if necesita_sil:
        m = mascara(i, raw)
        sil = look_silueta(base, m)
        otro = sil if estado == "natural" else base         # lo que se ve dentro de la ventana
        img = base if estado == "natural" else sil
        if k is not None:
            v = trans["ventanas"][k % len(trans["ventanas"])]
            x0, y0, x1, y1 = int(v["x0"] * W), int(v["y0"] * H), int(v["x1"] * W), int(v["y1"] * H)
            img = img.copy()
            dentro = otro[y0:y1, x0:x1]
            if v.get("negativo") == "gris":                       # negativo sin color: el azul del cielo no se vuelve naranja ni turquesa
                dentro = np.repeat(base[y0:y1, x0:x1].mean(2, keepdims=True), 3, 2)
            img[y0:y1, x0:x1] = (255 - dentro) if v.get("negativo") else dentro
    else:
        img = base
    img = img + granos[i % len(granos)][..., None]
    clave, a = texto_en(t)
    if TX.get("velo") and t < fin_remate:                    # sombra ancha y suave detrás del texto (no es caja ni contorno)
        if "_velo" not in globals():
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; _velo = 1 - TX["velo"] * np.exp(-((yy - (y_base - tam * 0.35) / H) / 0.085) ** 2)
        img = img * _velo
    if clave is not None and a > 0:
        rgb, al = construir(clave)
        al = al * a
        img = img * (1 - al) + rgb * al
    if args.hoja:
        q = np.clip(img, 0, 255).astype(np.uint8).copy(); q = cv2.resize(q, (480, round(480 * H / W)) if W > H else (270, round(270 * H / W)), interpolation=cv2.INTER_AREA)
        cv2.putText(q, f"{t:.1f}s", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA); muestras.append(q); continue
    pr.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    if i % 60 == 0:
        print(f"  cuadro {i}/{N}", flush=True)
if args.hoja:
    c_ = 4 if W > H else 7; muestras += [np.zeros_like(muestras[0])] * (-len(muestras) % c_)
    cv2.imwrite(args.hoja, np.concatenate([np.concatenate(muestras[k:k + c_], 1) for k in range(0, len(muestras), c_)], 0), [1, 88]); print("hoja:", args.hoja); sys.exit()
pr.stdin.close(); pr.wait()
json.dump(dict(pulso=b, cambios=cambios, caida=drop, fin_lista=fin_lista, remate=remate, fin_remate=fin_remate, total=dur_total,
               silueta=trans), open(salida.replace(".mp4", "_tiempos.json"), "w"), indent=1, ensure_ascii=False)
import shutil; shutil.rmtree(tmp, ignore_errors=True)
print("listo:", salida)
