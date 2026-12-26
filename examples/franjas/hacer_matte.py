"""Siluetas (mates) de las cinco tomas en las que el sujeto entra antes que su fondo.

  python3 hacer_matte.py src/fr_cara.mp4 src/fr_cara_mate.mp4

Tres caminos según la toma: «color» (yegua clara contra cielo azul: se quita el azul), «oscuro» (ropa o caballo oscuro contra
campo claro: se queda lo oscuro cerca del sujeto) y «persona» (segmentador de MediaPipe). Los tres terminan con filtro guiado."""
import os, sys, subprocess
import numpy as np, cv2

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# modo, umbral de luz (0–255) y zona de trabajo [x0, y0, x1, y1] en fracción del cuadro
TOMAS = {"fr_sale": ("persona_oscura", 84, (0.36, 0.20, 0.66, 1.0)),
         "fr_cara": ("persona", 0, (0.30, 0.10, 1.0, 1.0)),
         "fr_yegua": ("color", 0, (0, 0, 1, 1)),
         "fr_vaquero": ("oscuro", 74, (0, 0.10, 1, 0.94)),
         "fr_cuesta": ("persona_oscura", 62, (0.34, 0.24, 0.62, 1.0))}


def _modelo():
    for d in (os.environ.get("SA_MODELOS", ""), os.path.join(RAIZ, "models")):
        p = os.path.join(d, "selfie_segmenter.tflite")
        if d and os.path.exists(p):
            return p
    sys.path.insert(0, os.path.join(RAIZ, "kit"))
    import material
    return material.modelo()


def segmentador():
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    s = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=_modelo()), output_confidence_masks=True))

    def corre(bgr):
        r = s.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(bgr[:, :, ::-1])))
        return np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32)
    return corre


def rampa(x, a, b):
    return np.clip((x - a) / (b - a), 0, 1).astype(np.float32)


def main(ent, sal):
    nombre = os.path.splitext(os.path.basename(ent))[0]
    modo, umbral, z = TOMAS[nombre]
    cap = cv2.VideoCapture(ent)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = 960, 540
    seg = segmentador() if "persona" in modo else None
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", sal], stdin=subprocess.PIPE)
    x0, y0, x1, y1 = int(z[0] * W), int(z[1] * H), int(z[2] * W), int(z[3] * H)
    previa = None
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        gris = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if modo == "color":                       # cielo = azul y verde por encima del rojo
            b, g, r = [f[..., k].astype(np.float32) for k in range(3)]
            m = 1 - rampa((b + g) / 2 - r, -3, 15)
            n, et, st, _ = cv2.connectedComponentsWithStats((m < .5).astype(np.uint8))      # tapa los huecos chicos del cuerpo
            for k in range(1, n):
                if st[k][4] < .012 * W * H and st[k][0] > .45 * W and st[k][1] + st[k][3] < .68 * H:
                    m[et == k] = 1
            y = int(.70 * H)                      # abajo el pasto desenfocado se toma entero, sin agujeros
            m[y:] = np.maximum(m[y:], cv2.GaussianBlur(cv2.morphologyEx((m[y:] > .4).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8)).astype(np.float32), (0, 0), 4))
        else:
            m = np.zeros((H, W), np.float32)
            if seg:
                p = cv2.resize(seg(f[y0:y1, x0:x1]), (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
                if modo == "persona_oscura":      # el segmentador dice dónde; lo oscuro da la orilla (piernas y botas)
                    cerca = cv2.dilate((p > .35).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32)
                    tibio = np.maximum(f[..., 2].astype(np.float32) - f[..., 0], 0)        # el pasto tira a naranja, la ropa no
                    osc = 1 - rampa(cv2.GaussianBlur(gris + 1.6 * tibio, (0, 0), .8)[y0:y1, x0:x1], umbral, umbral + 22)
                    p = np.maximum(rampa(p, .72, .95), osc * cerca)
                m[y0:y1, x0:x1] = p
            else:
                osc = 1 - rampa(cv2.GaussianBlur(gris, (0, 0), 1.0).astype(np.float32), umbral, umbral + 22)
                m[y0:y1, x0:x1] = osc[y0:y1, x0:x1]
            bn = (m > .5).astype(np.uint8)
            bn = cv2.morphologyEx(bn, cv2.MORPH_CLOSE, np.ones((9, 9) if modo == "oscuro" else (4, 4), np.uint8))
            n, et, st, _ = cv2.connectedComponentsWithStats(bn)      # fuera las piedras y matas sueltas
            minimo = .012 * W * H if modo == "oscuro" else .25 * max([s[4] for s in st[1:]] or [0])
            bueno = np.isin(et, [k for k in range(1, n) if st[k][4] >= max(60, minimo)]).astype(np.uint8)
            m = np.maximum(m, bueno * .98) * cv2.GaussianBlur(cv2.dilate(bueno, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1)
        try:
            m = cv2.ximgproc.guidedFilter(f, m.astype(np.float32), 6, 60)
        except AttributeError:
            m = cv2.GaussianBlur(m, (0, 0), 1.2)
        m = rampa(m, .12, .88)
        if previa is not None:                    # calma el temblor de la orilla
            m = m * .75 + previa * .25
        previa = m
        ff.stdin.write((m * 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg no pudo escribir el mate")
    sys.stdout.flush()
    os._exit(0)                                   # MediaPipe se queja al cerrarse; aquí ya está todo escrito


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
