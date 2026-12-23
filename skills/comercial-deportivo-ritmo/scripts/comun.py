"""Utilidades comunes: color, fuentes, lectura de clips, análisis de movimiento, máscaras."""
import os, json, glob, subprocess, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
CACHE = os.environ.get("CDR_CACHE", "/tmp/cdr_cache")
os.makedirs(CACHE, exist_ok=True)

_F = os.path.join(SKILL, "assets", "fuentes")      # las fuentes van dentro de la skill: el texto sale igual en cualquier máquina
FUENTES = {
    "titulo": [os.path.join(_F, "Anton-Regular.ttf")],
    "texto": [os.path.join(_F, "Inter-Medium.otf")],
    "texto_bold": [os.path.join(_F, "Inter-Bold.otf")],
}


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    """'16:9' | '9:16' | '1:1' | '4:5' | '1920x1080' -> (ancho, alto)."""
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x"); return int(a), int(b)


def unidad(W, H):
    """Base de los tamaños de texto: en vertical es el alto (como siempre); en horizontal o cuadrado,
    el lado corto x 16/9, para que una letra mida lo mismo respecto al lado corto en los dos formatos."""
    return H if H > W else min(W, H) * 16 / 9


def fuente(tipo, px):
    for p in FUENTES.get(tipo, []) + ([tipo] if os.path.exists(str(tipo)) else []):
        if os.path.exists(p):
            return ImageFont.truetype(p, int(px))
    raise SystemExit(f"No encuentro la fuente «{tipo}». Copia la skill completa (carpeta assets/fuentes) o pasa la ruta de un .ttf que exista; "
                     "no se sustituye por otra para que el texto no cambie de tamaño.")


def hex2bgr(h):
    h = h.lstrip("#")
    return np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32)


def hex2rgb(h):
    b = hex2bgr(h); return (int(b[2]), int(b[1]), int(b[0]))


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    return {"fps": fps, "n": n, "dur": n / fps if fps else 0, "w": w, "h": h}


def leer_tramo(path, t_in, dur_src, max_w=1280):
    """Lee los cuadros de [t_in, t_in+dur_src] (con margen) en memoria. Devuelve (frames, fps)."""
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t_in) * 1000)
    out = []
    need = int(np.ceil(dur_src * fps)) + 3
    for _ in range(need):
        ok, f = cap.read()
        if not ok:
            break
        if f.shape[1] > max_w:
            f = cv2.resize(f, (max_w, int(f.shape[0] * max_w / f.shape[1])), interpolation=cv2.INTER_AREA)
        out.append(f)
    cap.release()
    if not out:
        raise RuntimeError(f"no pude leer {path} en {t_in}s")
    return out, fps


def movimiento(path, paso=0.25):
    """Análisis de movimiento por clip (con caché): energía, dirección media y centroide x del movimiento."""
    key = hashlib.md5((os.path.abspath(path) + str(os.path.getmtime(path)) + str(paso) + "v2").encode()).hexdigest()[:12]
    cj = os.path.join(CACHE, f"mov_{key}.json")
    if os.path.exists(cj):
        return json.load(open(cj))
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    step = max(1, int(round(fps * paso)))
    prev = None; i = 0; rows = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % step == 0:
            g = cv2.cvtColor(cv2.resize(f, (160, int(160 * f.shape[0] / f.shape[1]))), cv2.COLOR_BGR2GRAY)
            if prev is not None:
                fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 2, 9, 2, 5, 1.1, 0)
                mag = np.linalg.norm(fl, axis=2)
                # quitar movimiento global de cámara (mediana)
                med = np.median(fl.reshape(-1, 2), axis=0)
                loc = np.linalg.norm(fl - med, axis=2)
                wsum = loc.sum() + 1e-6
                cx = float((loc.sum(0) * np.arange(loc.shape[1])).sum() / wsum / loc.shape[1])
                cy = float((loc.sum(1) * np.arange(loc.shape[0])).sum() / wsum / loc.shape[0])
                dx, dy = float(fl[..., 0].mean()), float(fl[..., 1].mean())
                lx = float(((fl - med)[..., 0] * loc).sum() / wsum); ly = float(((fl - med)[..., 1] * loc).sum() / wsum)
                rows.append({"t": round(i / fps, 3), "energia": round(float(loc.mean()), 3), "cam": [round(dx, 2), round(dy, 2)],
                             "dir": [round(lx, 2), round(ly, 2)], "cx": round(cx, 3), "cy": round(cy, 3), "luma": round(float(g.mean()), 1)})
                corte = float(np.abs(g.astype(np.float32) - prev.astype(np.float32)).mean()) > 28 or \
                    float(np.corrcoef(g.ravel(), prev.ravel())[0, 1]) < 0.35
                rows[-1]["corte"] = bool(corte)
            prev = g
        i += 1
    cap.release()
    res = {"fps": fps, "dur": i / fps, "paso": paso, "filas": rows}
    json.dump(res, open(cj, "w"))
    return res


def fila_en(mov, t):
    fs = mov["filas"]
    if not fs:
        return {"energia": 0, "dir": [0, 0], "cx": 0.5, "cy": 0.5, "cam": [0, 0], "luma": 100}
    return min(fs, key=lambda r: abs(r["t"] - t))


_SEG = None


def mascara_persona(img_bgr):
    """Máscara 0..1 de personas con MediaPipe (selfie_multiclass). Si no hay modelo, usa respaldo por contraste."""
    global _SEG
    modelo = os.environ.get("CDR_MODELO_SEG", os.path.join(CACHE, "selfie_multiclass.tflite"))
    try:
        if _SEG is None:
            if not os.path.exists(modelo):
                raise FileNotFoundError(modelo)
            from mediapipe.tasks.python import vision, BaseOptions
            _SEG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=modelo), output_confidence_masks=True))
        import mediapipe as mp
        rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        r = _SEG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        m = 1.0 - r.confidence_masks[0].numpy_view()[..., 0]
        m = np.clip((m - 0.35) / 0.4, 0, 1).astype(np.float32)
        return cv2.GaussianBlur(m, (0, 0), 1.5)
    except Exception:
        # respaldo: lo que se separa del fondo desenfocado (funciona con fondos oscuros/lisos)
        g = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        bg = cv2.GaussianBlur(g, (0, 0), 25)
        m = np.clip((np.abs(g - bg) - 12) / 30, 0, 1)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        return cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32)


def texto_rgba(texto, tipo, alto_px, color="#FFFFFF", ancho_max=None, tracking=0.0, sombra=False):
    """Renderiza una línea (o varias con \\n) a RGBA numpy. alto_px = alto de mayúscula aprox."""
    f = fuente(tipo, alto_px * 1.35)
    lineas = texto.split("\n")
    def medir(fnt):
        ws = []
        for ln in lineas:
            w = sum(fnt.getlength(ch) for ch in ln) + tracking * fnt.size * max(0, len(ln) - 1)
            ws.append(w)
        return ws
    ws = medir(f)
    if ancho_max and max(ws) > ancho_max:
        f = fuente(tipo, f.size * ancho_max / max(ws)); ws = medir(f)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.0)
    W = int(max(ws)) + 20; H = lh * len(lineas) + 20
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rgb = hex2rgb(color)
    for k, ln in enumerate(lineas):
        x = (W - ws[k]) / 2; y = 10 + k * lh
        for ch in ln:
            if sombra:
                d.text((x + 3, y + 3), ch, font=f, fill=(0, 0, 0, 160))
            d.text((x, y), ch, font=f, fill=rgb + (255,))
            x += f.getlength(ch) + tracking * f.size
    a = np.array(im)
    ys, xs = np.where(a[..., 3] > 0)
    if len(ys):
        a = a[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    return a


def pegar_rgba(dst, rgba, cx, cy, alpha=1.0):
    """Pega RGBA (RGB) centrado en (cx,cy) sobre dst BGR float32 0..255."""
    h, w = rgba.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return dst
    sub = rgba[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    a = (sub[..., 3:4] / 255.0) * alpha
    dst[Y0:Y1, X0:X1] = dst[Y0:Y1, X0:X1] * (1 - a) + sub[..., [2, 1, 0]] * a
    return dst
