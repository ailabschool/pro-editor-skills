"""Render del EDL con color exacto: igual que `proedit.py edl.json out.mp4`, pero con
-sws_flags accurate_rnd+full_chroma_int. Sin esas banderas, la conversión bgr24 → yuv420p de ffmpeg mete un
tinte verde de +3 en los grises (HyperFrames lo mide como saturación ×2 en un video casi gris).
Uso: python3 render.py edl.json salida.mp4 [--crf 20] [--range a:b]"""
import sys, os, json, subprocess, argparse
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit")
sys.path.insert(0, KIT)
import proedit as PE

ap = argparse.ArgumentParser()
ap.add_argument("edl"); ap.add_argument("out")
ap.add_argument("--crf", default="20"); ap.add_argument("--range")
a = ap.parse_args()
edl = json.load(open(a.edl, encoding="utf-8"))
R = PE.Render(edl, os.path.dirname(os.path.abspath(a.edl)))
g0, g1 = (map(int, a.range.split(":")) if a.range else (0, R.total))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{R.W}x{R.H}", "-r", str(R.fps), "-i", "-",
       "-sws_flags", "accurate_rnd+full_chroma_int", "-c:v", "libx264", "-preset", "medium", "-crf", a.crf,
       "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for g in range(g0, g1):
    p.stdin.write(R.frame(g).tobytes())
    if g % 60 == 0:
        print(f"cuadro {g}/{g1}", flush=True)
p.stdin.close(); p.wait()
print("listo:", a.out)
