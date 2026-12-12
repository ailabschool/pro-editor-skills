#!/usr/bin/env python3
"""QA del comercial: formato, LUFS/pico, metadatos, cortes reales vs. timeline (cuadro a cuadro, robusto a
destellos), duración por plano, y cuadrícula de control.

Uso: python3 qa.py final.mp4 [--timeline timeline.json] [--grid cuadricula.jpg] [--hoja hoja_cortes.jpg]
"""
import argparse, json, subprocess, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import fuente

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--timeline"); ap.add_argument("--grid"); ap.add_argument("--hoja")
A = ap.parse_args()
sh = lambda c: subprocess.run(c, capture_output=True, text=True)
pr = json.loads(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags:stream=codec_type,width,height,r_frame_rate,codec_name,sample_rate:stream_tags",
                    "-of", "json", A.video]).stdout)
print("formato:", [(s.get("codec_name"), s.get("width"), s.get("height"), s.get("r_frame_rate"), s.get("sample_rate")) for s in pr["streams"]],
      "dur", pr["format"]["duration"])
r = sh(["ffmpeg", "-nostats", "-i", A.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
lines = [l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "Peak:", "LRA:"))]
print("audio:", " | ".join(lines[-3:]), "(meta: I -14 LUFS ±1, pico <= -1 dBTP)")
tags = {k: v for k, v in pr["format"].get("tags", {}).items() if k not in ("major_brand", "minor_version", "compatible_brands")}
print("metadatos:", tags or "ninguno (ok)")

# --- cortes reales: diferencia estructural + similitud con el cuadro +3 (un destello vuelve a la misma imagen)
cap = cv2.VideoCapture(A.video); fps = cap.get(cv2.CAP_PROP_FPS); G = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (48, 48), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    G.append((g - g.mean()) / (g.std() + 5))
D = [0] + [float(np.abs(G[i] - G[i - 1]).mean()) for i in range(1, len(G))]
sim = lambda i, j: float((G[i] * G[j]).mean())
cortes = [i / fps for i in range(1, len(G) - 3) if D[i] > 0.6 and D[i] >= D[i - 1] and D[i] >= D[i + 1] and sim(i - 1, i + 3) < 0.5]
ds = np.diff([0] + cortes + [len(G) / fps])
print(f"cortes detectados: {len(cortes)} | planos {len(ds)} | media {ds.mean():.2f} s | min {ds.min():.2f} s | max {ds.max():.2f} s")
if A.timeline:
    T = json.load(open(A.timeline))
    tl = [p["t0"] for p in T["planos"][1:]]
    ok = sum(1 for t in tl if any(abs(t - c) <= 1.5 / fps for c in cortes))
    print(f"cortes del timeline encontrados a ±1 cuadro: {ok}/{len(tl)} (los que faltan suelen ser cortes entre planos parecidos o negro→negro)")
    g = np.array(T["golpes"]); off = [min(g - c, key=abs) for c in cortes]
    near = [o for o in off if abs(o) < 0.05]
    sub = np.sort(np.concatenate([g[:-1] + (g[1:] - g[:-1]) * q for q in (0, 0.25, 0.5, 0.75)]))
    near4 = [c for c in cortes if np.min(np.abs(sub - c)) < 0.05]
    print(f"cortes sobre golpe (±50 ms): {len(near)}/{len(cortes)} | sobre golpe o subdivisión 1/2-1/4: {len(near4)}/{len(cortes)}")

def cuadro(t, w):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    im = Image.fromarray(cv2.cvtColor(cv2.resize(f, (w, int(f.shape[0] * w / f.shape[1]))), cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 86, 24), fill=(0, 0, 0)); d.text((4, 3), f"{t:.2f}s", font=fuente("texto_bold", 15), fill=(255, 230, 0))
    return im

dur = float(pr["format"]["duration"])
if A.grid:
    ts = [dur * (k + 0.5) / 12 for k in range(12)]; ims = [cuadro(t, 270) for t in ts]; w, h = ims[0].size
    Gd = Image.new("RGB", (w * 6, h * 2))
    for k, im in enumerate(ims): Gd.paste(im, ((k % 6) * w, (k // 6) * h))
    Gd.save(A.grid, quality=88); print("cuadrícula:", A.grid)
if A.hoja:  # un cuadro por plano detectado
    b = [0] + cortes + [dur]; ims = [cuadro((b[i] + b[i + 1]) / 2, 150) for i in range(len(b) - 1)]
    w, h = ims[0].size; c = 10; rws = (len(ims) + c - 1) // c; S = Image.new("RGB", (w * c, h * rws))
    for k, im in enumerate(ims): S.paste(im, ((k % c) * w, (k // c) * h))
    S.save(A.hoja, quality=85); print("hoja de planos:", A.hoja)
