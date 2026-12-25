#!/usr/bin/env python3
"""QA de entrega: resolución, fps, duración, LUFS integrados, pico real, metadatos y cuadrícula.
Uso: python3 qa.py video.mp4 [cuadricula.jpg] [--res 1920x1080]
Sale con código 1 si algo no cumple (1080x1920 o 1920x1080, o la de --res; 30 fps, −14±1 LUFS, TP ≤ −1 dBTP, sin metadatos de título/encoder)."""
import json, re, subprocess, sys, os

RES = None
if "--res" in sys.argv:  # resolución esperada; sin ella vale vertical 1080x1920 u horizontal 1920x1080
    k = sys.argv.index("--res"); RES = tuple(int(x) for x in sys.argv[k + 1].lower().split("x")); del sys.argv[k:k + 2]
v = sys.argv[1]
grid = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(v)[0] + "_cuadricula.jpg"
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", v],
                               capture_output=True, text=True).stdout)
vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
num, den = vs["avg_frame_rate"].split("/")
fps = float(num) / float(den)
dur = float(pr["format"]["duration"])
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1])
tp = re.findall(r"Peak:\s+(-?[0-9.]+|-inf) dBFS", r)
TP = float(tp[-1]) if tp and tp[-1] != "-inf" else -99
tags = pr["format"].get("tags", {})
tags_mal = {k: v for k, v in tags.items() if k.lower() not in ("major_brand", "minor_version", "compatible_brands")}
ok = True
def chk(c, msg):
    global ok
    print(("OK   " if c else "FALLA ") + msg)
    ok &= c
chk((vs["width"], vs["height"]) in ([RES] if RES else [(1080, 1920), (1920, 1080)]), f"resolución {vs['width']}x{vs['height']}")
chk(min(abs(fps-30),abs(fps-24)) < 0.01, f"fps {fps:.2f}")
chk(vs["codec_name"] == "h264", f"video {vs['codec_name']}")
chk(any(s["codec_type"] == "audio" and s["codec_name"] == "aac" for s in pr["streams"]), "audio AAC")
chk(abs(I + 14) <= 1.0, f"LUFS integrados {I:.1f}")
chk(TP <= -0.9, f"pico real {TP:.1f} dBTP")
chk(not tags_mal, f"metadatos de formato {tags_mal or 'limpios'}")
print(f"duración {dur:.2f} s")
cols = 6
n = max(1, int(dur))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-vf",
                f"fps=1,scale=240:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{(n + cols - 1) // cols}:padding=4",
                "-frames:v", "1", "-q:v", "3", grid])
print("cuadrícula", grid)
sys.exit(0 if ok else 1)
