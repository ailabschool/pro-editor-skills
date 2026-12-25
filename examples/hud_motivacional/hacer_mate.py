"""hacer_mate.py <clip> <salida.mp4>: mate en gris de la persona, con contorno firme y estable (MediaPipe multiclase, el mismo recorte de
kit/fx/tb_texto_detras.py). Lo llama kit/material.py; necesita `pip install mediapipe`."""
import sys, os, json, subprocess, cv2
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "kit"))
import proedit as PE
import importlib.util
sp = importlib.util.spec_from_file_location("tb", os.path.join(AQUI, "..", "..", "kit", "fx", "tb_texto_detras.py"))
TB = importlib.util.module_from_spec(sp); TB.PE = PE; sp.loader.exec_module(TB); TB.PE = PE

def main(src, out):
    S = PE.Source(src, 24)
    R = type("R", (), {"base": os.path.dirname(os.path.abspath(src)), "fps": 24})()
    w, h = 960, 540
    s = {"src": os.path.basename(src), "mascara": {"modelo": "multiclase", "sombras": .7, "limpia": True, "tiempo": True, "contorno": .003,
                                                   "umbral": .5, "rampa": .14, "suaviza": .001}}
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", "24", "-i", "-", "-c:v", "libx264",
                          "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(S.n):
        p.stdin.write(cv2.resize(TB.mascara_estable(R, S, s, i), (w, h), interpolation=cv2.INTER_AREA).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
