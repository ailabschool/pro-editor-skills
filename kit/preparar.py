#!/usr/bin/env python3
"""Deja tu propio material listo para el motor: mismo formato, ritmo constante, encuadre en la persona y, si hace falta, su mate.

  python3 kit/preparar.py mi_toma.mov -o src/ --formato 9:16               # recorta a vertical centrado en la cara
  python3 kit/preparar.py mi_toma.mov -o src/ --formato 16:9 --seg 5-17    # solo del segundo 5 al 17
  python3 kit/preparar.py mi_toma.mov -o src/ --formato 9:16 --mate        # además escribe mi_toma_matte.mp4 (persona en blanco)
  python3 kit/preparar.py fotos/*.jpg clips/*.mp4 -o src/ --formato 9:16   # varios a la vez
  python3 kit/preparar.py mi_toma.mov --ver                                # solo dice cómo viene y qué problemas tiene

El motor espera clips sin sorpresas: H.264, yuv420p, cuadros por segundo constantes, sin rotación escondida en los
metadatos y sin audio. Un video de celular casi nunca viene así (ritmo variable, girado, 4K HEVC), y esa es la causa
más común de cortes desfasados, imagen de lado o planos estirados. Los originales no se tocan: escribe copias.
"""
import os, sys, json, glob, argparse, subprocess, shutil
import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
MODELOS = os.path.join(os.path.dirname(KIT), "models")
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"
TAM = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
IMG = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".heic")


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True).stdout or "{}")
    v = next((s for s in j.get("streams", []) if s["codec_type"] == "video"), None)
    if v is None:
        return None
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd: rot = int(round(float(sd["rotation"])))
    rot = int(v.get("tags", {}).get("rotate", rot) or rot)
    W, H = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270): W, H = H, W                          # así se ve realmente
    f = lambda s: (lambda a, b: a / b if b else 0.0)(*[float(x) for x in s.split("/")])
    return dict(W=W, H=H, rot=rot, fps=f(v.get("avg_frame_rate", "0/1")), rfps=f(v.get("r_frame_rate", "0/1")), codec=v.get("codec_name"),
                pix=v.get("pix_fmt"), dur=float(j.get("format", {}).get("duration", 0) or 0), audio=any(s["codec_type"] == "audio" for s in j["streams"]))


CARA_URL = "https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite"

def _modelo(nombre, url):
    p = os.path.join(MODELOS, nombre)
    if not os.path.exists(p):
        import urllib.request
        os.makedirs(MODELOS, exist_ok=True)
        print(f"    bajando {nombre} (una sola vez)…")
        urllib.request.urlretrieve(url, p)
    return p

def centro_persona(leer, n=9):
    """Centro de la cara (0-1). Primero el detector de caras de MediaPipe; si la persona está lejos, el centro de su
    silueta (cabeza = parte alta). Devuelve None si no hay MediaPipe o no se ve a nadie: entonces se encuadra al centro."""
    try:
        import mediapipe as mp, cv2
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        cara = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
            base_options=mpp.BaseOptions(model_asset_path=_modelo("blaze_face_short_range.tflite", CARA_URL)), min_detection_confidence=0.5))
        seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpp.BaseOptions(model_asset_path=_modelo("selfie_segmenter.tflite", SEG_URL)), output_confidence_masks=True))
    except Exception as x:
        print(f"    (sin MediaPipe no puedo buscar a la persona: {type(x).__name__}; encuadro al centro. `pip install mediapipe` para encuadrar en la cara)")
        return None
    cs, sil = [], []
    for k in range(n):
        f = leer((k + 0.5) / n)
        if f is None: continue
        im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
        d = cara.detect(im).detections
        if d:
            b = max(d, key=lambda x: x.bounding_box.width * x.bounding_box.height).bounding_box
            cs.append(((b.origin_x + b.width / 2) / f.shape[1], (b.origin_y + b.height / 2) / f.shape[0]))
        m = np.squeeze(seg.segment(im).confidence_masks[0].numpy_view()) > 0.5
        if 0.02 < m.mean() < 0.9:
            ys, xs = np.where(m)
            y0, y1 = np.percentile(ys, 2), np.percentile(ys, 98)
            cab = xs[ys < y0 + (y1 - y0) * 0.25]                      # la cabeza: el cuarto de arriba de la silueta
            sil.append((float(np.median(cab if len(cab) else xs)) / f.shape[1], float(y0 + (y1 - y0) * 0.12) / f.shape[0]))
    cara.close(); seg.close()
    usar = cs if len(cs) >= max(1, n // 3) else sil if len(sil) >= max(1, n // 3) else None
    if not usar:
        return None
    return float(np.median([c[0] for c in usar])), float(np.median([c[1] for c in usar]))


def recorte(W, H, tw, th, centro):
    """Rectángulo (x, y, w, h) de la fuente con la proporción del destino, lo más grande posible y centrado en la persona."""
    rel = tw / th
    if W / H > rel: w, h = int(round(H * rel)), H
    else:           w, h = W, int(round(W / rel))
    cx, cy = (centro[0] * W, centro[1] * H) if centro else (W / 2, H / 2)
    if centro and h < H:
        cy += h * 0.12                                             # deja la cara en el tercio superior, no al centro
    x = int(min(max(cx - w / 2, 0), W - w)); y = int(min(max(cy - h / 2, 0), H - h))
    return x - x % 2, y - y % 2, w - w % 2, h - h % 2


def modelo():
    return _modelo("selfie_segmenter.tflite", SEG_URL)


def mate(video, salida, fps):
    try:
        import mediapipe as mp
    except ImportError:
        raise SystemExit("--mate necesita MediaPipe: pip install mediapipe")
    import cv2
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=mpp.BaseOptions(model_asset_path=modelo()), output_confidence_masks=True))
    cap = cv2.VideoCapture(video); W, H = int(cap.get(3)), int(cap.get(4))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", salida], stdin=subprocess.PIPE)
    prev, n, cub = None, 0, []
    while True:
        ok, f = cap.read()
        if not ok: break
        m = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(f, cv2.COLOR_BGR2RGB))).confidence_masks[0].numpy_view()
        m = np.squeeze(m).astype(np.float32)
        m = m if prev is None else 0.65 * m + 0.35 * prev          # suaviza el parpadeo entre cuadros
        prev = m
        u = cv2.GaussianBlur((np.clip((m - 0.35) / 0.3, 0, 1) * 255).astype(np.uint8), (0, 0), max(1.0, W / 900))
        ff.stdin.write(u.tobytes()); n += 1; cub.append(float((u > 128).mean()))
    ff.stdin.close(); ff.wait(); cap.release()
    seg.close()
    return n, float(np.mean(cub)) if cub else 0.0


def uno(p, a):
    import cv2
    nombre = os.path.splitext(os.path.basename(p))[0]
    es_img = p.lower().endswith(IMG)
    if es_img:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        W, H = im.size; info = dict(W=W, H=H, rot=0, fps=0, dur=0)
        print(f"{os.path.basename(p)}: foto {W}×{H}")
    else:
        info = probe(p)
        if info is None:
            print(f"{os.path.basename(p)}: no es un video ni una foto que pueda leer; lo salto"); return False
        W, H = info["W"], info["H"]
        prob = []
        if info["rot"]: prob.append(f"girado {info['rot']}° en los metadatos")
        if info["rfps"] and abs(info["rfps"] - info["fps"]) > 0.5: prob.append(f"ritmo variable (~{info['fps']:.2f} cuadros/s)")
        if info["codec"] != "h264": prob.append(f"códec {info['codec']}")
        if info["pix"] != "yuv420p": prob.append(f"color {info['pix']}")
        print(f"{os.path.basename(p)}: {W}×{H}, {info['fps']:.2f} cuadros/s, {info['dur']:.1f} s" + (f"  [{'; '.join(prob)}]" if prob else "  [ya viene limpio]"))
    if a.ver:
        return True
    tw, th = TAM.get(a.formato, (W - W % 2, H - H % 2))
    centro = None
    if not a.centro:
        if es_img:
            arr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
            centro = centro_persona(lambda q: arr, 1) if a.formato != "original" else None
        elif a.formato != "original":
            t0, t1 = a.rango if a.rango else (0, info["dur"])
            def leer(q):
                r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0 + (t1 - t0) * q:.2f}", "-i", p, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
                return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None
            centro = centro_persona(leer)
    else:
        centro = a.centro
    x, y, w, h = recorte(W, H, tw, th, centro)
    esc = tw / w
    os.makedirs(a.salida, exist_ok=True)
    if es_img:
        out = os.path.join(a.salida, nombre + ".jpg")
        from PIL import Image
        im.crop((x, y, x + w, y + h)).resize((tw, th), Image.LANCZOS).save(out, quality=93)
    else:
        out = os.path.join(a.salida, nombre + ".mp4")
        cmd = ["ffmpeg", "-y", "-v", "error"] + (["-ss", f"{a.rango[0]}", "-t", f"{a.rango[1] - a.rango[0]}"] if a.rango else []) + ["-i", p]
        cmd += ["-vf", f"crop={w}:{h}:{x}:{y},scale={tw}:{th}:flags=lanczos,fps={a.fps:g}", "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    q = probe(out) if not es_img else None
    print(f"    → {os.path.relpath(out)}  {tw}×{th}" + (f", {q['fps']:g} cuadros/s, {q['dur']:.2f} s ({int(round(q['dur'] * q['fps']))} cuadros)" if q else "")
          + (f"; encuadre en la persona ({centro[0]:.2f}, {centro[1]:.2f})" if centro and not a.centro else "; encuadre al centro (no vi a una persona clara)" if a.formato != "original" and not a.centro else ""))
    if esc > 1.35:
        print(f"    ojo: se agrandó {esc:.1f}× para llenar el formato; se verá blando. Graba más cerca o usa una fuente de más resolución.")
    if a.mate and not es_img:
        m = os.path.join(a.salida, nombre + "_matte.mp4")
        n, cub = mate(out, m, a.fps)
        print(f"    → {os.path.relpath(m)}  mate de {n} cuadros; la persona ocupa {cub * 100:.0f} % del cuadro"
              + ("  (ojo: casi no hay persona; revisa el mate)" if cub < 0.03 else "  (ojo: casi todo es «persona»; fondo confuso)" if cub > 0.85 else ""))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entradas", nargs="+"); ap.add_argument("-o", "--salida", default="src")
    ap.add_argument("--formato", choices=list(TAM) + ["original"], default="original")
    ap.add_argument("--fps", type=float, default=30.0); ap.add_argument("--seg", help="tramo en segundos: 5-17")
    ap.add_argument("--centro", help="centro del recorte a mano, 0-1: 0.5,0.4"); ap.add_argument("--mate", action="store_true")
    ap.add_argument("--ver", action="store_true")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        raise SystemExit("Falta ffmpeg en el PATH.")
    a.rango = tuple(float(x) for x in a.seg.split("-")) if a.seg else None
    a.centro = tuple(float(x) for x in a.centro.split(",")) if a.centro else None
    fs = [f for e in a.entradas for f in (sorted(glob.glob(e)) or [e])]
    falt = [f for f in fs if not os.path.exists(f)]
    if falt:
        raise SystemExit("No encuentro: " + ", ".join(falt))
    hechos = sum(bool(uno(f, a)) for f in fs)
    print(f"{hechos} de {len(fs)} archivo(s) " + ("revisados" if a.ver else f"listos en {a.salida}/"))


if __name__ == "__main__":
    main()
