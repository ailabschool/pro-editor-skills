#!/usr/bin/env python3
"""hacer_matte.py clip.mp4 mate.mp4 : recorta a la persona Y al balón, cuadro a cuadro, para sacarlos del lugar donde se filmó.

La salida es gris y mide el doble de alto que la mitad del clip: arriba la persona, abajo el balón (así caben dos mates en un video).
Persona: red U2Net entrenada con personas (u2net_human_seg.onnx, 176 MB, licencia Apache 2.0; se baja sola la primera vez) sobre una
caja que sigue al cuerpo, para que brazos y tenis salgan enteros. Si el fondo es verde (croma) no usa la red: lo quita por color.
Balón: naranja saturado, lo más redondo; se ajusta un círculo y se suaviza entre cuadros.
Necesita: pip install onnxruntime"""
import json, os, sys, subprocess, urllib.request
import cv2, numpy as np

URL = "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx"
src, out = sys.argv[1], sys.argv[2]
d = os.environ.get("SA_MODELOS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models")
_red = None


def red(b):
    global _red
    if _red is None:
        import onnxruntime as ort
        mod = os.path.join(d, "u2net_human_seg.onnx")
        if not os.path.exists(mod):
            os.makedirs(d, exist_ok=True)
            print("bajando el modelo (176 MB, una sola vez)…", flush=True)
            urllib.request.urlretrieve(URL, mod + ".tmp")
            os.replace(mod + ".tmp", mod)
        o = ort.SessionOptions()
        o.add_session_config_entry("session.intra_op.allow_spinning", "0")      # no acapara la máquina mientras espera
        _red = ort.InferenceSession(mod, o, providers=["CPUExecutionProvider"])
    x = cv2.cvtColor(cv2.resize(b, (320, 320), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)
    x = (x / max(x.max(), 1) - [.485, .456, .406]) / [.229, .224, .225]
    y = _red.run(None, {_red.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
    return cv2.resize(np.clip(y, 0, 1), (b.shape[1], b.shape[0]), interpolation=cv2.INTER_CUBIC)


def parecido(f):
    """Qué tanto es cuero naranja cada pixel (0..1): tono de naranja a rojo y saturación por encima de la piel."""
    h, s, v = cv2.split(cv2.cvtColor(cv2.GaussianBlur(f, (0, 0), 1.0), cv2.COLOR_BGR2HSV))
    x = np.arange(256, dtype=np.float32)
    d = np.minimum(np.abs(x - 6), np.abs(x - 186))
    m = cv2.LUT(h, np.clip((13 - d) / 5, 0, 1)) * cv2.LUT(s, np.clip((x - 80) / 70, 0, 1)) * cv2.LUT(v, np.clip((x - 20) / 22, 0, 1))
    return m.astype(np.float32)


def balones(F):
    """[(x, y, r) o None] por cuadro: un disco del tamaño del balón que se busca por correlación (aguanta dedos encima) y el mejor
    camino por todo el clip (programación dinámica: cerca del cuadro anterior y con buen parecido)."""
    k = .5
    P = [cv2.resize(parecido(f), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for f in F]
    rs = []                                                   # radio: el de las manchas más redondas del clip
    for p in P[::2]:
        for q in cv2.findContours((p > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
            (x, y), r = cv2.minEnclosingCircle(q)
            if r > 6 and cv2.contourArea(q) > .74 * np.pi * r * r:
                rs.append(r)
    if not rs:
        return [None] * len(F)
    r = float(np.median(rs))
    n = int(np.ceil(r * 1.5)) * 2 + 1
    yy, xx = np.mgrid[0:n, 0:n] - n // 2
    d = np.hypot(xx, yy)
    disco, aro = (d <= r).astype(np.float32), ((d > r * 1.12) & (d <= r * 1.45)).astype(np.float32)
    nucleo = disco / disco.sum() - .75 * aro / aro.sum()
    C = []
    for p in P:                                               # hasta 5 candidatos por cuadro
        m = cv2.filter2D(p, cv2.CV_32F, nucleo, borderType=cv2.BORDER_CONSTANT)
        L = []
        for _ in range(5):
            _, v, _, (x, y) = cv2.minMaxLoc(m)
            if v < .16:
                break
            L.append((x, y, v))
            cv2.circle(m, (x, y), int(r * .8), -1.0, -1)
        C.append(L + [(None, None, .20)])                     # «no se ve» también es un estado
    costo, de = [np.array([-c[2] for c in C[0]])], []
    for a, b in zip(C, C[1:]):
        t = np.zeros((len(b), len(a)))
        for i, q in enumerate(b):
            for j, w in enumerate(a):
                t[i, j] = .22 if (q[0] is None) != (w[0] is None) else 0 if q[0] is None else .012 * max(0, np.hypot(q[0] - w[0], q[1] - w[1]) / r * 10 - 6)
        z = t + costo[-1][None]
        de.append(z.argmin(1))
        costo.append(z.min(1) - np.array([q[2] for q in b]))
    j, cam = int(costo[-1].argmin()), []
    for i in range(len(C) - 1, -1, -1):
        cam.append(C[i][j])
        j = de[i - 1][j] if i else 0
    cam = cam[::-1]
    out = [None if q[0] is None else (q[0] / k, q[1] / k, r / k) for q in cam]
    for i in range(1, len(out) - 1):                          # suaviza el centro
        if out[i - 1] and out[i] and out[i + 1]:
            out[i] = tuple(.25 * out[i - 1][j] + .5 * out[i][j] + .25 * out[i + 1][j] for j in range(3))
    return out


c = cv2.VideoCapture(src)
fps = c.get(cv2.CAP_PROP_FPS)
W, H = int(c.get(3)) // 4 * 2, int(c.get(4)) // 4 * 2
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{2 * H}", "-r", str(fps), "-i", "-",
                      "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
F = []
while True:
    ok, f = c.read()
    if not ok:
        break
    F.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
verde = np.mean([(f[2:12, 2:12].reshape(-1, 3).mean(0) * [-1, 1, -1]).sum() for f in F[::20]]) > 20
def afina(f, q, busca):
    """Mueve el círculo (x, y, r) hasta que su orilla cae en el borde más marcado."""
    g = cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32)
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    a = np.linspace(0, 2 * np.pi, 56, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    mejor, nota = q, -1
    for r in q[2] * np.array([.92, 1.0, 1.08]):
        for dy in range(-busca, busca + 1, 2):
            for dx in range(-busca, busca + 1, 2):
                x, y = q[0] + dx + r * ca, q[1] + dy + r * sa
                ok = (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
                if ok.sum() < 20:
                    continue
                xi, yi = x[ok].astype(int), y[ok].astype(int)
                e = np.minimum(np.abs(gx[yi, xi] * ca[ok] + gy[yi, xi] * sa[ok]), 90)
                n = e.mean() - .10 * np.hypot(dx, dy)
                if n > nota:
                    mejor, nota = (q[0] + dx, q[1] + dy, r), n
    return mejor


kj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "balon_claves.json")
claves = json.load(open(kj, encoding="utf-8")).get(os.path.basename(src)) if os.path.exists(kj) else None
if claves:
    C = [None] * len(F)
    for T in claves:                                          # un tramo de claves a ojo
        q = np.array(T, np.float32)
        for i in range(int(q[0, 0]), min(int(q[-1, 0]) + 1, len(F))):
            C[i] = afina(F[i], (np.interp(i, q[:, 0], q[:, 1]) * W, np.interp(i, q[:, 0], q[:, 2]) * H, np.interp(i, q[:, 0], q[:, 3]) * W), 12 if len(F) < 80 else 6)
    D = list(C)
    for i in range(1, len(C) - 1):
        if C[i - 1] and C[i] and C[i + 1]:
            D[i] = tuple(float(np.median([C[i - 1][j], C[i][j], C[i + 1][j]])) if j == 2 else .2 * C[i - 1][j] + .6 * C[i][j] + .2 * C[i + 1][j] for j in range(3))
    C = D
else:
    C = balones(F)
idx = [i for i, q in enumerate(C) if q]                      # huecos cortos se interpolan; los largos quedan sin balón
for a, b in zip(idx, idx[1:]):
    for i in range(a + 1, b):
        if b - a <= 4:
            q = (i - a) / (b - a)
            C[i] = tuple(C[a][j] * (1 - q) + C[b][j] * q for j in range(3))
viejo = os.environ.get("MATE_VIEJO")                         # mate ya hecho: conserva la persona y solo rehace el balón
viejo = cv2.VideoCapture(viejo) if viejo else None
caja, prev = None, None
for i, f in enumerate(F):
    if viejo is not None:
        m = viejo.read()[1][:H, :, 0].astype(np.float32) / 255
        prev = None
    elif verde:
        fb, fg, fr = [f[..., j].astype(np.float32) for j in range(3)]
        m = np.clip(1.25 - (fg - np.maximum(fr, fb)) / 60.0, 0, 1)
    else:
        if caja is None:
            x0, y0, x1, y1 = 0, 0, W, H
        else:                                                # caja del cuerpo del cuadro anterior con aire
            x0, y0, x1, y1 = caja
        m = np.zeros((H, W), np.float32)
        m[y0:y1, x0:x1] = red(f[y0:y1, x0:x1])
        duro = (m > .5).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(duro, 8)
        if n > 1:
            k = 1 + int(np.argmax(st[1:, 4]))
            x, y, w, h = st[k][:4]
            if caja is None:                                 # segunda pasada, ya con la caja
                e = int(.16 * max(w, h))
                x0, y0, x1, y1 = max(0, x - e), max(0, y - e), min(W, x + w + e), min(H, y + h + e)
                m[:] = 0
                m[y0:y1, x0:x1] = red(f[y0:y1, x0:x1])
            e = int(.16 * max(w, h))
            caja = [max(0, x - e), max(0, y - e), min(W, x + w + e), min(H, y + h + e)]
            cerca = cv2.dilate((lab == k).astype(np.uint8), np.ones((25, 25), np.uint8))
            m *= cerca                                       # fuera manchas sueltas
        m = np.clip((m - .30) / .45, 0, 1)
    if prev is not None:
        m = np.where(np.abs(m - prev) < .25, m * .7 + prev * .3, m)
    prev = m
    q = np.zeros((H, W), np.uint8)
    if C[i]:
        cv2.circle(q, (int(C[i][0] * 16), int(C[i][1] * 16)), int(C[i][2] * 16.0), 255, -1, cv2.LINE_AA, 4)
    p.stdin.write(np.vstack([(m * 255).astype(np.uint8), q]).tobytes())
p.stdin.close()
p.wait()
print(os.path.basename(src), len(F), "cuadros,", sum(b is not None for b in C), "con balón", "(croma)" if verde else "")
