#!/usr/bin/env python3
"""Aplica el look de película a metraje real (tus clips) antes o en vez de render.py.

  python3 grade_video.py entrada.mp4 salida.mp4 --look super8 [--rapido] [--marco 5:4]
--rapido usa solo filtros de ffmpeg (look.ffmpeg_look); sin él, pasa cuadro a cuadro por look.Look
(grano dependiente de luminancia, halación, weave, polvo). Conserva el audio original.
"""
import argparse, subprocess, sys, os, json, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from look import Look, ffmpeg_look
ap = argparse.ArgumentParser(); ap.add_argument("entrada"); ap.add_argument("salida"); ap.add_argument("--look", default="16mm")
ap.add_argument("--rapido", action="store_true"); a = ap.parse_args()
if a.rapido:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.entrada, "-vf", ffmpeg_look(a.look), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", a.salida], check=True); sys.exit()
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", a.entrada], capture_output=True, text=True).stdout)["streams"][0]
W, H = pr["width"], pr["height"]; fps = pr["r_frame_rate"]
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.entrada, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-", "-i", a.entrada,
                        "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", a.salida], stdin=subprocess.PIPE)
L = Look(a.look, W, H); i = 0
while True:
    b = dec.stdout.read(W*H*3)
    if len(b) < W*H*3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)/255
    enc.stdin.write((L.apply(f, i)*255+0.5).astype(np.uint8).tobytes()); i += 1
enc.stdin.close(); enc.wait(); print("listo", a.salida, i, "cuadros")
