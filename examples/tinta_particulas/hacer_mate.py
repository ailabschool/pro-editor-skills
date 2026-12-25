#!/usr/bin/env python3
"""Silueta de la persona de un clip, como video gris (blanco = persona). La usa kit/material.py; también a mano:
     python3 hacer_mate.py src/persona.mp4 src/persona_mate.mp4
Dos caminos:
  1. Sin claves: MediaPipe (modelo multiclase) con las sombras levantadas, para que vea a quien está a contraluz.
  2. Con claves en siluetas.json (rotoscopia): si el clip viene ahí, junta los polígonos de cada clave, los interpola y
     GrabCut ajusta la orilla en una franja angosta. Es el camino para un saco negro contra un cerro negro, donde el
     modelo se come el torso. Las claves van en fracciones del cuadro: {"clip": {"partes": {"torso": {"12": [[x,y],…]}}}}.
     "ajusta": false deja el polígono tal cual (fondo revuelto). "derecha" agrega lo que la persona ocupa fuera del cuadro.
En los dos casos rellena huecos, quita manchas sueltas y suaviza el temblor entre cuadros."""
import json, os, sys, subprocess, urllib.request
import cv2, numpy as np

URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"
AQUI = os.path.dirname(os.path.abspath(__file__))


def modelo():
    p = os.path.join(AQUI, "..", "..", "models", "selfie_multiclass_256x256.tflite")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        print("  bajando el modelo de recorte de persona (16 MB, una sola vez)…")
        urllib.request.urlretrieve(URL, p)
    return p


def _salida(out, W, H, fps):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)


def _entre(claves, k):
    """Polígono de una parte en el cuadro k, interpolado entre sus dos claves vecinas."""
    ks = sorted(int(i) for i in claves)
    k = min(max(k, ks[0]), ks[-1])
    a, b = max(i for i in ks if i <= k), min(i for i in ks if i >= k)
    pa, pb = np.float32(claves[str(a)]), np.float32(claves[str(b)])
    return pa if a == b else pa + (pb - pa) * ((k - a) / (b - a))


def _pinta(partes, k, w, h, ancho=None):
    """Las partes de la clave k como mancha blanca. ancho: lienzo más ancho que el cuadro (lo que sigue a la derecha)."""
    p = np.zeros((h, ancho or w), np.uint8)
    for v in partes.values():
        if k >= min(int(i) for i in v):                                                  # si no, la parte aún no entra a cuadro
            cv2.fillPoly(p, [np.int32(np.round(_entre(v, k) * (w, h) * 16))], 255, cv2.LINE_8, 4)
    return p


def _roto(f, c, k, W, H, w=640):
    """Polígonos de la clave + GrabCut solo en la franja de la orilla (luz levantada, su promedio y su textura)."""
    if not c.get("ajusta", True):                                                        # fondo revuelto: el polígono manda
        return _pinta(c["partes"], k, W, H)
    luz = cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    h = int(round(w * H / W))
    p = _pinta(c["partes"], k, w, h)
    if not p.any():
        return np.zeros((H, W), np.uint8)
    g = np.uint8(255 * (cv2.resize(luz, (w, h), interpolation=cv2.INTER_AREA) / 255.0) ** .38)
    gf = g.astype(np.float32)
    media = cv2.GaussianBlur(gf, (0, 0), 2)
    textura = np.sqrt(np.maximum(cv2.GaussianBlur(gf * gf, (0, 0), 2) - media * media, 0))
    im = cv2.merge([g, np.uint8(np.clip(textura * 5, 0, 255)), np.uint8(np.clip(media, 0, 255))])
    q = np.full((h, w), cv2.GC_BGD, np.uint8)
    q[cv2.dilate(p, np.ones((9, 9), np.uint8)) > 127] = cv2.GC_PR_BGD
    q[p > 127] = cv2.GC_PR_FGD
    q[cv2.erode(p, np.ones((15, 15), np.uint8), borderType=cv2.BORDER_REPLICATE) > 127] = cv2.GC_FGD
    q[g > 185] = cv2.GC_BGD                                                              # cielo: nunca es él
    cv2.grabCut(im, q, None, np.zeros((1, 65)), np.zeros((1, 65)), 2, cv2.GC_INIT_WITH_MASK)
    m = cv2.medianBlur(np.uint8(255 * ((q == 1) | (q == 3))), 5)
    m = np.uint8(255 * (cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC) > 127))
    m[luz > 105] = 0
    cs, jer = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)                  # tapa poros y quita motas
    for c, j in zip(cs, jer[0] if jer is not None else []):
        a = cv2.contourArea(c)
        if (j[3] >= 0 and a < .0006 * W * H) or (j[3] < 0 and a < .004 * W * H):
            cv2.drawContours(m, [c], -1, 255 if j[3] >= 0 else 0, -1)
    return m


def _sigue(m, c, n, W, H, base):
    """Lo que la persona ocupa fuera del cuadro, a la derecha (el plano va a girar y se vería el corte): hasta la clave `copia` son los
    polígonos; de ahí en adelante, la silueta de ese cuadro (la última completa) movida con ella."""
    d = c["derecha"]
    N = int(round(W * d["ext"] / 2)) * 2
    q = _pinta({a: v for a, v in c["partes"].items() if a != "cabeza"}, n, W, H, N)
    q[:, :W] = cv2.max(q[:, :W], m) if n <= d["copia"] else m
    if n <= d["copia"]:
        base[0] = cv2.max(q, _pinta(c["partes"], n, W, H, N) & np.uint8(255 * (np.arange(N) > W))[None]) if n == d["copia"] else None
        return q
    t = np.float64(d["mueve"])
    dx, dy = np.interp(n, t[:, 0], t[:, 1]) * W, np.interp(n, t[:, 0], t[:, 2]) * H
    b = cv2.warpAffine(base[0], np.float32([[1, 0, dx], [0, 1, dy]]), (N, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    q[:, W - 3:] = b[:, W - 3:]
    return q


def main(src, out, ancho=1280):
    p = os.path.join(AQUI, "siluetas.json")
    claves = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    nombre = os.path.splitext(os.path.basename(src))[0]
    if nombre in claves:
        cap = cv2.VideoCapture(src)
        W, H = ancho, int(round(ancho * cap.get(4) / cap.get(3) / 2)) * 2
        c = claves[nombre]
        N = int(round(W * c["derecha"]["ext"] / 2)) * 2 if c.get("derecha") else W
        ff = _salida(out, N, H, cap.get(cv2.CAP_PROP_FPS) or 24)
        prev, n, base = None, 0, [None]
        while True:
            ok, f = cap.read()
            if not ok:
                break
            m = _roto(f, c, n, W, H)
            m = _sigue(m, c, n, W, H, base) if N > W else m
            m = cv2.GaussianBlur(m, (0, 0), 1.3).astype(np.float32)
            m = m if prev is None else .8 * m + .2 * prev
            prev = m
            ff.stdin.write(np.uint8(np.clip((m - 51) * 1.67, 0, 255)).tobytes())
            n += 1
        ff.stdin.close(); ff.wait()
        print("  mate a mano:", os.path.basename(out), n, "cuadros")
        return
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=modelo()), output_confidence_masks=True))
    cap = cv2.VideoCapture(src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    w, h = int(cap.get(3)), int(cap.get(4))
    W, H = ancho, int(round(ancho * h / w / 2)) * 2
    ff = _salida(out, W, H, fps)
    lut = (255 * (np.arange(256) / 255.0) ** .45).astype(np.uint8)          # sombras levantadas solo para el modelo
    prev, n = None, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        luz = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.LUT(f, lut)
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))))
        m = cv2.resize(1 - np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32), (W, H))
        m = m if prev is None else .7 * m + .3 * prev
        prev = m
        b = (m > .42).astype(np.uint8) * 255
        b = cv2.copyMakeBorder(b, 0, 40, 0, 0, cv2.BORDER_CONSTANT, value=255)          # la persona sigue por abajo del cuadro
        cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)            # rellena huecos (sacos oscuros)
        r_ = np.zeros_like(b)
        cv2.drawContours(r_, [c for c in cs if cv2.contourArea(c) > .012 * W * H], -1, 255, -1)
        huecos = cv2.bitwise_and(r_, (cv2.copyMakeBorder(m, 0, 40, 0, 0, cv2.BORDER_CONSTANT, value=1) < .06).astype(np.uint8) * 255)
        huecos = cv2.morphologyEx(huecos, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        claro = cv2.copyMakeBorder((luz > 105).astype(np.uint8) * 255, 0, 40, 0, 0, cv2.BORDER_CONSTANT, value=0)
        r_[(huecos > 0) & (claro > 0)] = 0                                               # hueco de verdad: se ve el fondo claro
        m2 = cv2.GaussianBlur(r_[:H], (0, 0), 1.3)
        ff.stdin.write(m2.tobytes())
        n += 1
    ff.stdin.close(); ff.wait(); seg.close()
    print("  mate:", os.path.basename(out), n, "cuadros")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
