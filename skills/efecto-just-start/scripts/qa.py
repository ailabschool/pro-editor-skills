#!/usr/bin/env python3
"""QA del render: duración, resolución, fps, LUFS integrados y pico verdadero,
metadatos, cuadrícula de control y (opcional) comparación lado a lado con una
referencia en los mismos instantes.

Uso:
  python3 qa.py video.mp4 --grid cuadricula.jpg [--ref referencia.mp4 --cmp comparacion.jpg]
                [--tiempos 0.3,1.2,2.0,2.9,3.8,4.5,5.5,9.0]
"""
import argparse, json, subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--grid")
ap.add_argument("--ref")
ap.add_argument("--cmp")
ap.add_argument("--tiempos", default="0.3,1.2,2.0,2.9,3.8,4.5,5.5,9.0")
a = ap.parse_args()


def sh(c):
    return subprocess.run(c, capture_output=True, text=True)


pr = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags:stream=codec_type,width,height,r_frame_rate,codec_name,sample_rate",
                    "-of", "json", a.video]).stdout)
print("formato:", json.dumps(pr, ensure_ascii=False))
r = sh(["ffmpeg", "-nostats", "-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
lines = [l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:", "LRA:"))]
print("audio:", " | ".join(lines[-3:]))
tags = {k: v for k, v in pr.get("format", {}).get("tags", {}).items() if k not in ("major_brand", "minor_version", "compatible_brands")}
print("metadatos de formato:", tags if tags else "ninguno (ok)")

tiempos = [float(x) for x in a.tiempos.split(",")]
font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fuentes", "InterDisplay-Bold.otf"), 22)


def cuadro(v, t, w):
    f = tempfile.mktemp(suffix=".png")
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", f"scale={w}:-2", f])
    im = Image.open(f).convert("RGB"); os.remove(f)
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 92, 30), fill=(0, 0, 0)); d.text((5, 3), f"{t:.2f}s", font=font, fill=(255, 230, 0))
    return im


if a.grid:
    dur = float(pr["format"]["duration"])
    ts = [dur * (k + 0.5) / 12 for k in range(12)]
    ims = [cuadro(a.video, t, 270) for t in ts]
    w, h = ims[0].size
    G = Image.new("RGB", (w * 6, h * 2))
    for k, im in enumerate(ims):
        G.paste(im, ((k % 6) * w, (k // 6) * h))
    G.save(a.grid, quality=88); print("cuadrícula:", a.grid)

if a.ref and a.cmp:
    top = [cuadro(a.ref, t, 360) for t in tiempos]
    bot = [cuadro(a.video, t, 360) for t in tiempos]
    th, bh = max(i.size[1] for i in top), max(i.size[1] for i in bot)
    C = Image.new("RGB", (360 * len(tiempos), th + bh), (20, 20, 20))
    for k, (u, d) in enumerate(zip(top, bot)):
        C.paste(u, (k * 360, 0)); C.paste(d, (k * 360, th))
    C.save(a.cmp, quality=88); print("comparación:", a.cmp)
