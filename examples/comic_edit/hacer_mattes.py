"""Genera los mattes de persona (src/<clip>_matte.mp4) con MediaPipe selfie_segmenter (API tasks).
Uso: python3 hacer_mattes.py [clip.mp4 ...]   (sin argumentos: todos los clips de PERSONAS)
Modelo: variable CE_MODELOS o ../../models/selfie_segmenter.tflite (Google, Apache-2.0). Solo hace falta
correrlo cuando cambias el material: los mattes del ejemplo ya vienen en src/."""
import os, sys, subprocess
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
PERSONAS = ["joven.mp4", "mayor.mp4", "mujer.mp4", "camisa.mp4", "joven2.mp4"]
URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

def modelo():
    for d in (os.environ.get("CE_MODELOS"), os.path.join(HERE, "..", "..", "models")):
        if d and os.path.exists(os.path.join(d, "selfie_segmenter.tflite")):
            return os.path.join(d, "selfie_segmenter.tflite")
    d = os.path.join(HERE, "..", "..", "models"); os.makedirs(d, exist_ok=True)
    import urllib.request
    urllib.request.urlretrieve(URL, os.path.join(d, "selfie_segmenter.tflite"))
    return os.path.join(d, "selfie_segmenter.tflite")

def main():
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=modelo()), output_confidence_masks=True))
    for name in (sys.argv[1:] or PERSONAS):
        src = os.path.join(HERE, "src", name)
        cap = cv2.VideoCapture(src)
        W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(5) or 24
        out = os.path.join(HERE, "src", name[:-4] + "_matte.mp4")
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(fps),
                               "-i", "-", "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        prev = None
        while True:
            ok, f = cap.read()
            if not ok:
                break
            res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))))
            m = np.squeeze(res.confidence_masks[-1].numpy_view())
            m = cv2.resize((np.clip(m, 0, 1) * 255).astype(np.uint8), (W, H))
            m = cv2.GaussianBlur(m, (0, 0), 1.5)
            if prev is not None:                       # suaviza el temblor entre cuadros
                m = cv2.addWeighted(m, .65, prev, .35, 0)
            prev = m
            ff.stdin.write(m.tobytes())
        ff.stdin.close(); ff.wait(); print("matte:", out)

if __name__ == "__main__":
    main()
