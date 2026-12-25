#!/usr/bin/env python3
"""Recorta a la persona (o un objeto) de una FOTO con borde fino y escribe el mate en PNG (blanco = lo que va adelante).

  python3 kit/mate_foto.py foto.jpg src/foto_mate.png
  python3 kit/mate_foto.py foto.jpg src/foto_mate.png --mas "420,300 460,520 480,700" --menos "900,100 980,640"
  python3 kit/mate_foto.py foto.jpg src/foto_mate.png --zona 200,80,1400,1900 --ver /tmp/revision.jpg
  python3 kit/mate_foto.py taza.jpg src/taza_mate.png --objeto 300,120,1500,1180      # un objeto dentro de esa caja; no usa MediaPipe

MediaPipe da una primera silueta (la foto completa y ventanas más cerradas, para que salgan pelo y manos), GrabCut la
corrige con el color real y un filtro guiado afina el borde. Donde falle, dale trazos en pixeles de la foto:
--mas (esto sí es persona) y --menos (esto es fondo); puedes repetirlos y empezar por @grueso
("@40 420,300 460,520"). --poli agrega una zona completa (una mesa, el piso). `--ver` guarda la foto con el recorte sobre rojo.
Necesita MediaPipe y opencv-contrib-python (si falta contrib, usa un borde suavizado simple). Para video: kit/preparar.py --mate.
"""
import os, sys, argparse
import numpy as np, cv2

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)


def silueta(im, zona=None):
    """Probabilidad 0–1 de «persona» juntando la foto completa y ventanas de 60 % que se traslapan."""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    multi = os.path.join(os.path.dirname(KIT), "models", "selfie_multiclass_256x256.tflite")
    if os.path.exists(multi):
        ruta, clases = multi, True
    else:
        import preparar
        ruta, clases = preparar.modelo(), False
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=ruta), output_confidence_masks=True))
    def corre(x):
        r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(x, cv2.COLOR_BGR2RGB))))
        c = np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32)
        return 1 - c if clases else c
    H, W = im.shape[:2]
    x0, y0, x1, y1 = zona or (0, 0, W, H)
    sub = im[y0:y1, x0:x1]
    h, w = sub.shape[:2]
    p = corre(sub)
    acc, peso = p * 1.5, np.full((h, w), 1.5, np.float32)
    ch, cw = int(h * .6), int(w * .6)
    for a in (0, (h - ch) // 2, h - ch):
        for b in (0, (w - cw) // 2, w - cw):
            v = np.outer(np.hanning(ch + 2)[1:-1], np.hanning(cw + 2)[1:-1]).astype(np.float32) + .02
            q = corre(sub[a:a + ch, b:b + cw])
            acc[a:a + ch, b:b + cw] += q * v
            peso[a:a + ch, b:b + cw] += v
    seg.close()
    out = np.zeros((H, W), np.float32)
    out[y0:y1, x0:x1] = acc / peso
    return out


def trazos(m, lista, valor, k, grueso):
    for t in lista or []:
        g = grueso
        if t.startswith("@"):                                           # "@40 x,y x,y": ese trazo con 40 px de grueso
            t = t.split(None, 1); g, t = max(2, int(float(t[0][1:]) * k)), t[1]
        pts = np.array([[float(v) * k for v in q.split(",")] for q in t.split()], np.int32)
        if len(pts) == 1:
            cv2.circle(m, tuple(int(v) for v in pts[0]), g, valor, -1)
        else:
            cv2.polylines(m, [pts], False, valor, g)


def mate(im, mas=None, menos=None, zona=None, grueso=10, borde=6, lado=1100, poli=None, objeto=None):
    H, W = im.shape[:2]
    k = min(1.0, lado / max(H, W))
    s = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if objeto:                                                          # caja: todo lo de afuera es fondo seguro
        m = np.full(s.shape[:2], cv2.GC_BGD, np.uint8)
        x0, y0, x1, y1 = [int(v * k) for v in objeto]
        m[y0:y1, x0:x1] = cv2.GC_PR_FGD
    else:
        ps = cv2.resize(silueta(im, zona), (s.shape[1], s.shape[0]))
        m = np.where(ps > .5, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
        e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
        m[cv2.erode((ps > .85).astype(np.uint8), e) > 0] = cv2.GC_FGD
        m[cv2.dilate((ps > .12).astype(np.uint8), e, iterations=2) == 0] = cv2.GC_BGD
    trazos(m, mas, cv2.GC_FGD, k, max(2, int(grueso * k)))
    trazos(m, menos, cv2.GC_BGD, k, max(2, int(grueso * k)))
    cv2.grabCut(s, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    b = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    n, et, st, _ = cv2.connectedComponentsWithStats(b)                 # fuera los islotes de fondo que se colaron
    if n > 1:
        gr = st[1:, cv2.CC_STAT_AREA].max()
        for j in range(1, n):
            if st[j, cv2.CC_STAT_AREA] < gr * .012:
                b[et == j] = 0
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    for t in poli or []:                                               # zona entera que va adelante (una mesa, el piso)
        cv2.fillPoly(b, [np.array([[float(v) * k for v in q.split(",")] for q in t.split()], np.int32)], 1)
    a = cv2.resize(b.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    if hasattr(cv2, "ximgproc"):
        a = cv2.ximgproc.guidedFilter(im, a, borde, 40.0)
    else:
        a = cv2.GaussianBlur(a, (0, 0), 1.4)
    return (np.clip((a - .12) / .76, 0, 1) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("foto"); ap.add_argument("mate")
    ap.add_argument("--mas", action="append"); ap.add_argument("--menos", action="append")
    ap.add_argument("--poli", action="append", help="polígono que también va adelante: \"0,1000 900,950 900,1500 0,1500\"")
    ap.add_argument("--zona", help="x0,y0,x1,y1 en pixeles: busca a la persona solo ahí")
    ap.add_argument("--objeto", help="x0,y0,x1,y1 en pixeles: recorta el objeto que está en esa caja (sin MediaPipe)")
    ap.add_argument("--grueso", type=int, default=10, help="grosor de los trazos (px de la foto)")
    ap.add_argument("--borde", type=int, default=6, help="radio del afinado del borde (px)")
    ap.add_argument("--ver")
    a = ap.parse_args()
    im = cv2.imread(a.foto)
    if im is None:
        raise SystemExit("no pude leer " + a.foto)
    z = tuple(int(float(v)) for v in a.zona.split(",")) if a.zona else None
    o = tuple(int(float(v)) for v in a.objeto.split(",")) if a.objeto else None
    m = mate(im, a.mas, a.menos, z, a.grueso, a.borde, poli=a.poli, objeto=o)
    cv2.imwrite(a.mate, m)
    print(f"{a.mate}: {'el objeto' if o else 'la persona'} ocupa {m.mean() / 2.55:.0f} % de la foto")
    if a.ver:
        al = m[..., None] / 255.0
        cv2.imwrite(a.ver, (im * al + np.array([12, 7, 234]) * (1 - al)).astype(np.uint8))


if __name__ == "__main__":
    main()
