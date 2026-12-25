"""hacer_mate.py entrada.mp4 salida.mp4: silueta de la persona aunque la luz sea roja y azul.
MediaPipe confunde la piel azul con el fondo; por eso se le pregunta por tres versiones de la misma toma (aclarada y con luz
de piel) y a dos modelos, y el óvalo de la cara se suma siempre. Después se cierran muescas y se suaviza en el tiempo."""
import os, sys, subprocess
import cv2, numpy as np
cv2.setNumThreads(1)
B = "https://storage.googleapis.com/mediapipe-models/"
URL = {"selfie_multiclass_256x256.tflite": B + "image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite",
       "selfie_segmenter.tflite": B + "image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite",
       "face_landmarker.task": B + "face_landmarker/face_landmarker/float16/latest/face_landmarker.task"}
D = os.environ.get("SA_MODELOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models")
OVALO = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
_M = {}
LIMITA = ("c_oido", "c_mira", "c_cerca", "c_cerca2")                             # tomas donde el grafiti se confunde con ella

def modelos():
    if not _M:
        from mediapipe.tasks.python import vision, BaseOptions
        for n, u in URL.items():
            if not os.path.exists(os.path.join(D, n)):
                import urllib.request
                os.makedirs(D, exist_ok=True); urllib.request.urlretrieve(u, os.path.join(D, n))
        o = lambda n: BaseOptions(model_asset_path=os.path.join(D, n))
        for n in ("selfie_multiclass_256x256.tflite", "selfie_segmenter.tflite"):
            _M[n[:12]] = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=o(n), output_confidence_masks=True))
        _M["cara"] = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=o("face_landmarker.task"), num_faces=1, min_face_detection_confidence=.3))
    return _M

def versiones(f):
    g = lambda im, e: cv2.LUT(im, (255 * (np.arange(256) / 255) ** e).astype(np.uint8))
    mx = f.max(axis=2); piel = cv2.merge([cv2.convertScaleAbs(mx, alpha=.62), cv2.convertScaleAbs(mx, alpha=.75), mx])     # como si la luz fuera cálida y pareja
    return [g(f, .5), g(piel, .7), g(piel, .5)]

_CARA = [None]                                                                   # último óvalo visto: sirve cuando la cara se pierde un cuadro

def mate(f, limita=False):
    import mediapipe as mp
    M = modelos(); H0, W0 = f.shape[:2]; k0 = 512 / max(H0, W0); f = cv2.resize(f, None, fx=k0, fy=k0, interpolation=cv2.INTER_AREA); h, w = f.shape[:2]; acc = np.zeros((h, w), np.float32); ov = np.zeros((h, w), np.uint8); hay = False
    for n, v in enumerate(versiones(f)):
        im = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(v, cv2.COLOR_BGR2RGB)))
        a = 1 - np.squeeze(M["selfie_multi"].segment(im).confidence_masks[0].numpy_view()); b = np.squeeze(M["selfie_segme"].segment(im).confidence_masks[-1].numpy_view())
        acc += cv2.resize(np.maximum(a, b), (w, h)) / 3
        if not hay:
            r = M["cara"].detect(im).face_landmarks
            if r:
                p = np.float32([[r[0][q].x * w, r[0][q].y * h] for q in OVALO]); c = p.mean(0); arriba = p[0] - p[18]
                p = np.concatenate([(p - c) * 1.06 + c, (p[:9] - c) * 1.1 + c + arriba * .16, (p[-8:] - c) * 1.1 + c + arriba * .16])            # frente y fleco
                cv2.fillPoly(ov, [cv2.convexHull(p.astype(np.int32))], 255); hay = True
    if hay:
        _CARA[0] = ov
    elif limita and _CARA[0] is not None and _CARA[0].shape == ov.shape:
        ov = _CARA[0]; hay = True
    b = np.maximum((acc > .42).astype(np.uint8) * 255, ov)
    if hay and limita:                                                                     # solo cuenta lo que cabe en un cuerpo colgado de esa cara
        x, y, a, l = cv2.boundingRect(ov); cx, cy = x + a / 2, y + l / 2; piso = y + l * 1.15
        env = np.zeros((h, w), np.uint8); cv2.ellipse(env, (int(cx), int(cy - l * .02)), (int(a * .80), int(l * .68)), 0, 0, 360, 255, -1)
        cv2.fillPoly(env, [np.int32([[cx - a * .9, y + l * .7], [cx + a * .9, y + l * .7], [cx + a * 2.5, piso + l * .5], [cx + a * 2.9, h + 9], [cx - a * 2.9, h + 9], [cx - a * 2.5, piso + l * .5]])], 255)
        nuc = ov.copy(); cv2.ellipse(nuc, (int(cx), int(cy - l * .06)), (int(a * .64), int(l * .57)), 0, 0, 360, 255, -1)      # pelo, cuello y pecho: siempre
        cv2.fillPoly(nuc, [np.int32([[cx - a * .5, y + l * .8], [cx + a * .5, y + l * .8], [cx + a * .75, piso + l * .35], [cx + a * 1.15, h + 9], [cx - a * 1.15, h + 9], [cx - a * .95, piso + l * .35]])], 255)
        b = np.maximum(np.minimum(b, env), nuc); az, ve, ro = [q.astype(np.int16) for q in cv2.split(cv2.GaussianBlur(f, (0, 0), 1.5))]
        pared = ((ro > 78) & (az < ro * .55)).astype(np.uint8) * 255; pared = cv2.morphologyEx(pared, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); pared[ov > 0] = 0
        b[pared > 0] = 0                                                       # ella está en luz azul; lo rojo encendido es la pared
    k = int(min(w, h) * .06) | 1
    b = cv2.morphologyEx(cv2.copyMakeBorder(b, k, k, k, k, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))[k:-k, k:-k].copy()
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k // 3 | 1, k // 3 | 1)))
    hu = cv2.bitwise_not(b); n, lab, st, _ = cv2.connectedComponentsWithStats(hu, 8)
    for q in range(1, n):
        if st[q, cv2.CC_STAT_AREA] < .06 * w * h:
            b[lab == q] = 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, 8)
    if n > 2:
        b = np.where(lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
    b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 2.5), (W0, H0), interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(np.clip((b.astype(np.int16) - 90) * 3.4, 0, 255).astype(np.uint8), (0, 0), 1)

def main(src, out):
    c = cv2.VideoCapture(src); W, H, fps = int(c.get(3)), int(c.get(4)), c.get(5) or 24; k = min(1, 960 / max(W, H)); w, h = int(W * k / 2) * 2, int(H * k / 2) * 2; L = []; i = 0
    limita = os.path.basename(src).split(".")[0] in LIMITA
    while True:
        ok, f = c.read()
        if not ok:
            break
        if i % 2 == 0:                                                         # el montaje va a doses: un mate cada 2 cuadros basta
            L.append(mate(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA), limita))
        i += 1
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for j in range(i):
        q = j // 2; v = np.stack([L[max(0, min(len(L) - 1, q + d))] for d in (-1, 0, 1)])
        ff.stdin.write(cv2.GaussianBlur(np.median(v, axis=0).astype(np.uint8), (0, 0), 1.2).tobytes())                                    # mediana de tres: quita parpadeos
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    main(*sys.argv[1:3])
