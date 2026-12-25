#!/usr/bin/env python3
"""Calca la silueta de la persona de una toma y la guarda como contornos (JSON chico), para llenarla de palabras.

  python3 scripts/silueta.py mi_toma.mp4 mi_silueta.json [--cada 4] [--modelo selfie_segmenter.tflite] [--ver revision.jpg]

La toma ideal: una persona a contraluz (ventana, cielo), casi quieta, con la cámara quieta o acercándose despacio.
Necesita `pip install mediapipe`; el modelo (250 KB) se baja la primera vez. El ejemplo de la skill ya trae su silueta
calcada (plantillas/silueta_ventana.json): esto solo hace falta para una toma tuya. Revisa siempre la hoja --ver.
"""
import json, os, sys, urllib.request
import cv2, numpy as np
URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"


def main():
    a = sys.argv[1:]; op = lambda k, d: a[a.index(k) + 1] if k in a else d
    if len(a) < 2 or a[0].startswith("-"):
        raise SystemExit(__doc__)
    src, out = a[0], a[1]; cada = int(op("--cada", 4)); mod = op("--modelo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "selfie_segmenter.tflite"))
    if not os.path.exists(mod):
        print("bajando el modelo (una sola vez)…"); urllib.request.urlretrieve(URL, mod)
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=mod), output_confidence_masks=True))
    v = cv2.VideoCapture(src); n = int(v.get(7)); fps = v.get(5); claves, ver, k = [], [], 0
    while True:
        ok, f = v.read()
        if not ok:
            break
        if k % cada == 0 or k == n - 1:
            g = cv2.resize(f, (960, round(960 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA); h, w = g.shape[:2]
            r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(g, cv2.COLOR_BGR2RGB)))
            m = cv2.resize(np.squeeze(r.confidence_masks[-1].numpy_view()), (w, h)); L = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY)
            gc = np.where(m > .5, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)                      # afina la orilla con la imagen
            gc[cv2.erode((m > .8).astype(np.uint8), np.ones((13, 13))) > 0] = cv2.GC_FGD; gc[cv2.dilate((m > .3).astype(np.uint8), np.ones((17, 17))) == 0] = cv2.GC_BGD
            gc[(L > 120) & (gc != cv2.GC_FGD)] = cv2.GC_BGD                                          # a contraluz: lo claro no es persona
            cv2.grabCut(g, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 2, cv2.GC_INIT_WITH_MASK)
            b = np.isin(gc, (1, 3)).astype(np.uint8); b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
            c = max(cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, 1.0, True)[:, 0]
            claves.append({"k": k, "p": [[round(float(x) / w, 4), round(float(y) / h, 4)] for x, y in c]})
            if len(claves) % max(1, n // cada // 8) == 1:
                q = g.copy(); cv2.polylines(q, [c], True, (0, 255, 255), 2); ver.append(cv2.resize(q, (480, round(480 * h / w))))
        k += 1
    seg.close()
    json.dump({"fps": fps, "n": k, "claves": claves}, open(out, "w"), separators=(",", ":")); print(out, len(claves), "siluetas", os.path.getsize(out) // 1024, "KB")
    if "--ver" in a:
        ver += [ver[0] * 0] * (-len(ver) % 4); cv2.imwrite(op("--ver", "ver.jpg"), np.vstack([np.hstack(ver[i:i + 4]) for i in range(0, len(ver), 4)]))


if __name__ == "__main__":
    main()
