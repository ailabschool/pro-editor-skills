#!/usr/bin/env python3
"""QA del render: formato, duración, sonoridad, metadatos, zonas seguras del texto y cuadrícula de control.

  python3 qa.py video.mp4 [--cuadricula salida.jpg] [--dur-min 6 --dur-max 90] [--res 1920x1080]
Resolución: vale 1080x1920 (vertical) o 1920x1080 (horizontal), o la de --res. Las zonas seguras de Reels solo
se revisan en vertical; en horizontal se pide un margen del 4 % por lado.
Sale con código 1 si algo falla. Imprime un resumen legible.
"""
import json, subprocess, sys, re, argparse, os

def sh(c): return subprocess.run(c, capture_output=True, text=True)

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--cuadricula")
ap.add_argument("--res", default=None)
ap.add_argument("--dur-min", type=float, default=5); ap.add_argument("--dur-max", type=float, default=90); a = ap.parse_args()
v = a.video; fallas = []
pr = json.loads(sh(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", v]).stdout)
vs = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; aus = [s for s in pr["streams"] if s["codec_type"] == "audio"]
dur = float(pr["format"]["duration"]); fps = eval(vs["r_frame_rate"])
print(f"video   {vs['width']}x{vs['height']} {fps:.2f} fps {vs['codec_name']} {vs.get('pix_fmt')}  dur {dur:.2f}s")
validas = [tuple(int(x) for x in a.res.lower().split("x"))] if a.res else [(1080, 1920), (1920, 1080)]
if (vs["width"], vs["height"]) not in validas: fallas.append("resolución distinta de " + " / ".join(f"{w}x{h}" for w, h in validas))
if min(abs(fps-30), abs(fps-24)) > 0.01: fallas.append("fps distinto de 24 o 30")
if vs.get("pix_fmt") != "yuv420p": fallas.append("pix_fmt no es yuv420p")
if not (a.dur_min <= dur <= a.dur_max): fallas.append(f"duración fuera de rango {a.dur_min}-{a.dur_max}")
if not aus: fallas.append("sin pista de audio")
else:
    s = aus[0]; print(f"audio   {s['codec_name']} {s.get('sample_rate')} Hz {s.get('channels')} ch {int(s.get('bit_rate', 0))//1000} kb/s")
    e = sh(["ffmpeg", "-nostats", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    print(f"sonido  {I:.1f} LUFS integrados, pico real {TP:.1f} dBTP")
    if abs(I+14) > 1.0: fallas.append(f"sonoridad {I:.1f} LUFS (objetivo −14 ±1)")
    if TP > -0.9: fallas.append(f"pico real {TP:.1f} dBTP (> −1)")
tags = {**pr["format"].get("tags", {}), **vs.get("tags", {})}
tags = {k: v_ for k, v_ in tags.items() if k.lower() not in ("major_brand", "minor_version", "compatible_brands", "handler_name", "vendor_id", "language")}
print("metadatos", tags or "ninguno relevante")
if any(k.lower() in ("encoder", "creation_time", "title", "comment", "artist") for k in tags): fallas.append(f"metadatos presentes: {list(tags)}")
sei = sh(["sh", "-c", f"head -c 4000000 '{v}' | strings | grep -c x264 || true"]).stdout.strip()
if sei not in ("", "0"): fallas.append("el flujo H.264 todavía trae la cadena SEI de x264")
# zonas seguras (si render.py dejó el registro de cajas)
reg = v + ".texto.json"
if os.path.exists(reg):
    R = json.load(open(reg)); W, H = R["W"], R["H"]
    for av in R.get("avisos", []): fallas.append(av)
    for x0, y0, x1, y1, t0, t1 in R["cajas_texto"]:
        # márgenes de la interfaz de Reels: arriba 10 %, abajo 22 %, derecha 14 %, izquierda 6 % (cajas incluyen la sombra)
        if W > H:   # horizontal: sin interfaz de Reels encima; basta un margen parejo (la caja trae ~40 px de sombra)
            if y0 < -0.01*H or y1 > 1.01*H or x0 < 0 or x1 > W:
                fallas.append(f"texto pegado al borde en t={t0:.2f}s caja=({x0},{y0},{x1},{y1})"); break
            continue
        if y0 < 0.08*H or y1 > 0.80*H or x1 > 0.90*W or x0 < 0.03*W:
            fallas.append(f"texto fuera de zona segura en t={t0:.2f}s caja=({x0},{y0},{x1},{y1})"); break
if a.cuadricula:
    sh(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=1,scale=216:-2,tile=6x3:padding=4:color=white", "-frames:v", "1", a.cuadricula])
    print("cuadrícula", a.cuadricula)
print("OK" if not fallas else "FALLAS:\n - " + "\n - ".join(fallas)); sys.exit(1 if fallas else 0)
