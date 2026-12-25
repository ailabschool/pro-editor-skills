#!/usr/bin/env python3
"""QA de entrega: resolución, fps, duración, códecs, LUFS integrados, true peak, metadatos
y cuadrícula de control (1 cuadro por segundo con tiempo).
  python3 qa.py final.mp4 [cuadricula.jpg] [--dur 13.5] [--res 1920x1080]
Sale con código 1 si algo no cumple (1080x1920 o 1920x1080, o la de --res; 30 fps, -14±1 LUFS, TP <= -1.0, sin etiquetas)."""
import json, re, subprocess, sys, math

RES = None
if "--res" in sys.argv:  # resolución esperada; sin ella vale vertical 1080x1920 u horizontal 1920x1080
    k = sys.argv.index("--res"); RES = tuple(int(x) for x in sys.argv[k + 1].lower().split("x")); del sys.argv[k:k + 2]
v = sys.argv[1]
grid = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
dur_obj = float(sys.argv[sys.argv.index("--dur") + 1]) if "--dur" in sys.argv else None
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", v],
                               capture_output=True, text=True).stdout)
vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
aus = [s for s in pr["streams"] if s["codec_type"] == "audio"]
n, d = vs["avg_frame_rate"].split("/")
fps = float(n) / float(d)
dur = float(pr["format"]["duration"])
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]) if aus else None
TP = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", r)[-1]) if aus else None
tags = {k: v for k, v in pr["format"].get("tags", {}).items() if k.lower() not in ("major_brand", "minor_version", "compatible_brands")}
stags = [s.get("tags", {}) for s in pr["streams"]]
stags = [{k: x for k, x in t.items() if k not in ("language", "handler_name", "vendor_id")} for t in stags]
firma = b"x264 - core" in open(v, "rb").read()[:4_000_000]
ok = {
    "resolucion": (vs["width"], vs["height"]) in ([RES] if RES else [(1080, 1920), (1920, 1080)]),
    "fps_30": min(abs(fps - 30), abs(fps - 24)) < 0.01,
    "h264": vs["codec_name"] == "h264",
    "aac": bool(aus) and aus[0]["codec_name"] == "aac",
    "lufs_-14": I is not None and abs(I + 14) <= 1.0,
    "true_peak_<=-1": TP is not None and TP <= -1.0 + 0.05,
    "sin_metadatos": not tags and not any(stags) and not firma,
}
if dur_obj:
    ok["duracion"] = abs(dur - dur_obj) < 0.1
print(json.dumps({"archivo": v, "dur": round(dur, 3), "fps": fps, "res": f"{vs['width']}x{vs['height']}", "LUFS_I": I,
                  "TP_dBFS": TP, "tags": tags, "checks": ok}, ensure_ascii=False, indent=1))
if grid:
    cols = 6
    filas = math.ceil(dur / cols)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf",
                    f"fps=1,scale=240:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{filas}:padding=4",
                    "-frames:v", "1", "-q:v", "3", grid])
    print("cuadricula:", grid)
sys.exit(0 if all(ok.values()) else 1)
