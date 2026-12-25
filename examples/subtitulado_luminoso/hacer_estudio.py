#!/usr/bin/env python3
"""Arma las capas del estudio (carpeta src/) a partir de dos fotos de licencia Unsplash. Ya vienen hechas: solo hace falta
correrlo si quieres cambiarlas por TUS fotos.

  pip install mediapipe opencv-python numpy
  python3 hacer_estudio.py [carpeta_con_mesa.jpg_y_persona.jpg]     (sin carpeta, baja las del ejemplo)

Salen: persona.webp (medio cuerpo recortado), micro.webp (micrófono con su brazo), izquierda.webp y derecha.webp (dos personas
sentadas, de perfil y casi en silueta, con silla y piernas) y mesa.webp (mesa larga con dos micrófonos). Todas con transparencia;
la escena sl_estudio las ilumina, las mueve por capas y les pone fondo, piso y sombra en cualquier formato."""
import os, sys, urllib.request
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "src")
FOTOS = {"mesa.jpg": "https://images.unsplash.com/photo-1573497491208-6b1acb260507?w=3000&q=90&fm=jpg",       # Christina @ wocintechchat.com
         "persona.jpg": "https://images.unsplash.com/photo-1593697909683-bccb1b9e68a4?w=3000&q=90&fm=jpg"}    # Soundtrap
MODELO = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"


def mascara(im):
    import mediapipe as mp
    from mediapipe.tasks import python as T
    from mediapipe.tasks.python import vision as V
    ruta = os.path.join(AQUI, "..", "..", "models", "selfie_multiclass_256x256.tflite")
    if not os.path.exists(ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        urllib.request.urlretrieve(MODELO, ruta)
    s = V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(base_options=T.BaseOptions(model_asset_path=ruta), output_confidence_masks=True))
    r = s.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
    h, w = im.shape[:2]
    m = 1 - cv2.resize(r.confidence_masks[0].numpy_view().squeeze(), (w, h), interpolation=cv2.INTER_CUBIC)
    return np.clip(m, 0, 1).astype(np.float32)


def suave(m, a, b):
    t = np.clip((m - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def guarda(nombre, bgr, a, alto, q=90):
    im = np.dstack([np.clip(bgr, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8)
    k = alto / im.shape[0]
    im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, nombre), im, [cv2.IMWRITE_WEBP_QUALITY, q])
    print(nombre, im.shape, os.path.getsize(os.path.join(OUT, nombre)) // 1024, "KB")


def limpia_borde(bgr, a):
    """Quita del borde el color del fondo original: hacia afuera se repite el color de la persona."""
    dentro = (a > .92).astype(np.float32)
    k = 1 / 4
    c = cv2.resize(bgr * dentro[..., None], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    p = cv2.resize(dentro, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    c, p = cv2.GaussianBlur(c, (0, 0), 6), cv2.GaussianBlur(p, (0, 0), 6)
    rel = cv2.resize(c / (p[..., None] + 1e-3), (bgr.shape[1], bgr.shape[0]))
    m = suave(a, .3, .98)[..., None]
    return bgr * m + rel * (1 - m)


def luz_de_arriba(a, fuerza, sigma):
    """Contraluz: el borde que mira hacia arriba recibe luz."""
    b = cv2.GaussianBlur(a, (0, 0), sigma)
    return np.clip(cv2.Sobel(b, cv2.CV_32F, 0, 1, ksize=3) * sigma * 1.6, 0, 1) * a * fuerza


def persona(im):
    m = mascara(im)
    h, w = m.shape
    m[:, :int(.60 * w)] *= (np.arange(int(.60 * w)) > .585 * w)      # fuera el resto que el modelo confunde junto al micrófono
    a = suave(cv2.GaussianBlur(m, (0, 0), 2), .42, .84)
    f = limpia_borde(im.astype(np.float32), a)
    x0, x1 = int(.575 * w), w
    guarda("persona.webp", f[:, x0:x1], a[:, x0:x1], 1700)
    # micrófono: contorno a mano sobre la foto (coordenadas de la foto de 3000 px) + brazo dibujado
    EX = 1500                                                          # el lienzo crece a la izquierda: el brazo sale del cuadro también en 16:9
    im = cv2.copyMakeBorder(im, 0, 0, int(EX * w / 3000), 0, cv2.BORDER_REPLICATE)
    k = w / 3000
    w = im.shape[1]
    P = lambda pts: np.int32([[EX + 1000 + x / .8, 500 + y / .8] for x, y in pts])
    cuerpo = P([(68, 296), (90, 285), (283, 199), (300, 188), (333, 181), (520, 108), (548, 104), (575, 120), (592, 150), (606, 205), (603, 226), (585, 243), (420, 312),
                (386, 333), (375, 345), (370, 416), (318, 418), (303, 368), (124, 429)])
    am = np.zeros((h, w), np.uint8)
    cv2.fillPoly(am, [np.int32(cuerpo * k)], 255, cv2.LINE_AA)
    lienzo = im.astype(np.float32).copy()
    bz, ab = np.zeros_like(lienzo), np.zeros((h, w), np.uint8)
    p0, p1, p2 = [np.array(P([q])[0]) * k for q in ((343, 440), (150, 560), (-2100, 470))]

    def tubo(a_, b_, g, luz):
        cv2.line(ab, tuple(np.int32(a_)), tuple(np.int32(b_)), 255, int(g * k), cv2.LINE_AA)
        cv2.line(bz, tuple(np.int32(a_)), tuple(np.int32(b_)), (20, 19, 18), int(g * k), cv2.LINE_AA)
        n = np.array([-(b_ - a_)[1], (b_ - a_)[0]]) / (np.linalg.norm(b_ - a_) + 1e-6)
        n = n if n[1] < 0 else -n
        cv2.line(bz, tuple(np.int32(a_ + n * g * k * .28)), tuple(np.int32(b_ + n * g * k * .28)), (luz, luz, luz), max(int(g * k * .16), 1), cv2.LINE_AA)
    tubo(np.array(P([(343, 400)])[0]) * k, p0, 46, 60)
    tubo(p0, p1, 40, 62); tubo(p1, p2, 44, 66)
    for p in (p0, p1):
        cv2.circle(ab, tuple(np.int32(p)), int(38 * k), 255, -1, cv2.LINE_AA); cv2.circle(bz, tuple(np.int32(p)), int(38 * k), (26, 25, 24), -1, cv2.LINE_AA)
        cv2.circle(bz, tuple(np.int32(p)), int(22 * k), (58, 57, 56), max(int(5 * k), 1), cv2.LINE_AA)
    bz = cv2.GaussianBlur(bz, (0, 0), 3 * k)
    am_, ab_ = cv2.GaussianBlur(am.astype(np.float32) / 255, (0, 0), 1.2), cv2.GaussianBlur(ab.astype(np.float32) / 255, (0, 0), 1.6)
    col = lienzo * am_[..., None] + bz * (1 - am_[..., None])
    a = np.maximum(am_, ab_)
    y0, y1, x0, x1 = int(560 * k), int(1330 * k), int(20 * k), int((EX + 1790) * k)
    guarda("micro.webp", col[y0:y1, x0:x1], a[y0:y1, x0:x1], 700)


def mesa(im):
    im = cv2.flip(im, 1)
    m = mascara(im)
    h, w = m.shape
    H = int(h * 1.26)                                                  # la foto corta las piernas: se dibuja lo que falta
    a = np.zeros((H, w), np.float32); a[:h] = suave(cv2.GaussianBlur(m, (0, 0), 3), .35, .75)
    f = np.zeros((H, w, 3), np.float32); f[:h] = limpia_borde(im.astype(np.float32), a[:h])
    g = f.mean(2, keepdims=True)
    f = (g + (f - g) * .75) * .50                                      # clave baja: color apagado, casi silueta
    X = lambda v: int(v * w)
    Y = lambda v: int(v * h)
    osc = (17, 15, 14)

    def fig(nombre, corte, silla, piernas):
        A = a.copy(); A[:, corte[1]:] = 0; A[:, :corte[0]] = 0
        F = f.copy()
        extra, ce = np.zeros((H, w), np.uint8), np.zeros((H, w, 3), np.uint8)
        for pts in piernas:                                            # pantorrillas y zapatos: polígonos con las esquinas suavizadas
            q = np.int32([(X(x), Y(y)) for x, y in pts])
            cv2.fillPoly(extra, [q], 255, cv2.LINE_AA); cv2.polylines(extra, [q], True, 255, 26, cv2.LINE_AA)
            cv2.fillPoly(ce, [q], (25, 22, 21), cv2.LINE_AA); cv2.polylines(ce, [q], True, (25, 22, 21), 26, cv2.LINE_AA)
        for pts, gr in silla:
            q = np.int32([(X(x), Y(y)) for x, y in pts])
            cv2.polylines(extra, [q], False, 255, gr, cv2.LINE_AA); cv2.polylines(ce, [q], False, osc, gr, cv2.LINE_AA)
        e = cv2.GaussianBlur(extra.astype(np.float32) / 255, (0, 0), 3)
        T = np.maximum(A, e)
        baja = np.clip((np.arange(H, dtype=np.float32) / h - .76) / .10, 0, 1)[:, None]      # de la rodilla para abajo, sombra
        A2 = A * (1 - baja)
        F = F * A2[..., None] + np.maximum(ce, 14).astype(np.float32) * (1 - A2[..., None])
        F = F + luz_de_arriba(T, 1, 7)[..., None] * np.float32([92, 88, 84]) + luz_de_arriba(A, 1, 20)[..., None] * np.float32([46, 44, 42])
        xs = np.where(T.max(0) > .05)[0]
        guarda(nombre, F[:, xs[0]:xs[-1] + 1], T[:, xs[0]:xs[-1] + 1], 760, 92)
    # izquierda (mira a la derecha)
    fig("izquierda.webp", (0, X(.475)),
        [([(.075, .47), (.062, .60), (.085, .845), (.30, .862)], 34), ([(.085, .84), (.045, 1.235)], 17), ([(.27, .86), (.315, 1.235)], 17), ([(.12, .85), (.105, 1.235)], 12)],
        [[(.30, .70), (.425, .735), (.445, .775), (.432, .90), (.405, 1.15), (.372, 1.15), (.375, .95), (.355, .84)],          # pierna cercana
         [(.365, 1.165), (.405, 1.15), (.455, 1.195), (.468, 1.218), (.366, 1.218)],
         [(.28, .80), (.375, .82), (.372, .95), (.345, 1.15), (.314, 1.15), (.315, .96)],
         [(.306, 1.165), (.347, 1.15), (.394, 1.195), (.405, 1.218), (.306, 1.218)]])
    # derecha (mira a la izquierda)
    fig("derecha.webp", (X(.545), w),
        [([(.955, .58), (.965, .70), (.935, .915), (.70, .925)], 34), ([(.935, .91), (.975, 1.235)], 17), ([(.73, .92), (.69, 1.235)], 17), ([(.90, .92), (.91, 1.235)], 12)],
        [[(.70, .80), (.60, .80), (.567, .845), (.578, .95), (.612, 1.15), (.645, 1.15), (.642, .98), (.67, .90)],
         [(.652, 1.165), (.612, 1.15), (.560, 1.195), (.548, 1.218), (.652, 1.218)],
         [(.74, .86), (.655, .87), (.655, .97), (.678, 1.15), (.71, 1.15), (.705, .98)],
         [(.717, 1.165), (.676, 1.15), (.628, 1.195), (.617, 1.218), (.717, 1.218)]])


def mesa_larga():
    """Mesa de 2400 px con canto claro, patas de placa y dos brazos con micrófono."""
    W, H = 2400, 900
    c, a = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8)

    def caja(x0, y0, x1, y1, v):
        cv2.rectangle(c, (x0, y0), (x1, y1), v, -1); cv2.rectangle(a, (x0, y0), (x1, y1), 255, -1)
    caja(0, 300, W, 334, (20, 19, 19)); caja(0, 296, W, 303, (104, 100, 97)); caja(20, 334, W - 20, 350, (9, 9, 9))
    for x in (70, W - 170):
        caja(x, 350, x + 100, H - 6, (13, 12, 12)); caja(x + (92 if x < W / 2 else 0), 350, x + (100 if x < W / 2 else 8), H - 6, (40, 39, 38))
    for s in (1, -1):                                                  # brazo: base, codo, cápsula
        q = lambda x, y: (x if s == 1 else W - x, y)
        for p, r, g in ((q(560, 300), q(520, 200), 14), (q(520, 200), q(330, 236), 13), (q(330, 236), q(262, 176), 13)):
            cv2.line(c, p, r, (22, 21, 20), g, cv2.LINE_AA); cv2.line(a, p, r, 255, g, cv2.LINE_AA)
            cv2.line(c, (p[0], p[1] - 4), (r[0], r[1] - 4), (74, 72, 70), 3, cv2.LINE_AA)
        cv2.line(c, q(290, 196), q(206, 118), (18, 17, 17), 46, cv2.LINE_AA); cv2.line(a, q(290, 196), q(206, 118), 255, 46, cv2.LINE_AA)
        cv2.line(c, q(272, 164), q(204, 100), (86, 84, 82), 5, cv2.LINE_AA)
        xa, xb = sorted((q(636, 0)[0], q(676, 0)[0]))
        caja(xa, 250, xb, 298, (92, 90, 88))                                                        # vaso
    guarda("mesa.webp", cv2.GaussianBlur(c, (0, 0), 1.2).astype(np.float32), cv2.GaussianBlur(a.astype(np.float32) / 255, (0, 0), 1.2), 560, 92)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    F = {}
    for n, u in FOTOS.items():
        if len(sys.argv) > 1:
            F[n] = cv2.imread(os.path.join(sys.argv[1], n))
        else:
            F[n] = cv2.imdecode(np.frombuffer(urllib.request.urlopen(u, timeout=90).read(), np.uint8), cv2.IMREAD_COLOR)
    persona(F["persona.jpg"]); mesa(F["mesa.jpg"]); mesa_larga()
