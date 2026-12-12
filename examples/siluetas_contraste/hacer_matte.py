"""Hornea la máscara de persona (MediaPipe selfie_segmenter) de un clip: python3 hacer_matte.py src/conferencista.mp4 src/conferencista_matte.mp4
Necesita mediapipe y el modelo (variable SA_MODELOS = carpeta con selfie_segmenter.tflite)."""
import sys, os, subprocess, importlib.util, numpy as np, cv2
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "fx", "sa_siluetas_contraste.py")
sp = importlib.util.spec_from_file_location("sa", p); sa = importlib.util.module_from_spec(sp); sp.loader.exec_module(sa)
cap = cv2.VideoCapture(sys.argv[1])
w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                       "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
prev = None
while True:
    ok, f = cap.read()
    if not ok: break
    m = sa.sa_matte(f)
    prev = m if prev is None else cv2.addWeighted(m, .7, prev, .3, 0)      # suavizado temporal
    ff.stdin.write(prev.tobytes())
ff.stdin.close(); ff.wait(); print("listo", sys.argv[2])
