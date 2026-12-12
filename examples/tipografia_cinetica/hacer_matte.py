"""Genera el mate (silueta blanca sobre negro) de una persona con MediaPipe selfie_segmenter.
Uso: python3 hacer_matte.py src/persona.mp4 src/persona_matte.mp4 [modelo.tflite] [segundos]
El mate se guarda como video gris del mismo tamaño y cuadros que el original; kt_detras lo lee con "matte"."""
import sys, os, subprocess, cv2, numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
src, out = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("KT_MODELO", "selfie_segmenter.tflite")
secs = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=model), output_confidence_masks=True))
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS) or 24
w, h = int(cap.get(3)), int(cap.get(4))
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(fps),
                       "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
n, prev = 0, None
while n < secs * fps:
    ok, f = cap.read()
    if not ok:
        break
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))))
    m = (np.clip(np.squeeze(res.confidence_masks[-1].numpy_view()), 0, 1) * 255).astype(np.uint8)
    m = cv2.resize(m, (w, h))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    if prev is not None:                      # suaviza el temblor entre cuadros
        m = cv2.addWeighted(m, .65, prev, .35, 0)
    prev = m
    pr.stdin.write(m.tobytes()); n += 1
pr.stdin.close(); pr.wait()
print("mate:", out, n, "cuadros")
