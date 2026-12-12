#!/usr/bin/env python3
"""Regenera sólo el audio de un render ya hecho (sin volver a calcular el video):
lee <salida>_tiempos.json, genera la música, normaliza (-14 LUFS, <= -1 dBTP) y remultiplexa.
Uso: python3 remezclar_audio.py video.mp4 [--semilla 3]"""
import sys, os, json, subprocess, tempfile, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import musica
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--semilla", type=int, default=3); a = ap.parse_args()
tj = json.load(open(a.video.replace(".mp4", "_tiempos.json")))
tl = dict(b=tj["pulso"], cambios=tj["cambios"], drop=tj["caida"], remate=tj["remate"],
          respiro=(tj["cambios"][-2] if len(tj["cambios"]) >= 2 else 0.0, tj["caida"]))
g = tj["silueta"]["golpes"] if tj.get("silueta") else None
st, sr = musica.generar(tl, tj["total"], silueta_golpes=g, semilla=a.semilla)
d = tempfile.mkdtemp(); w = os.path.join(d, "m.wav"); musica.guardar_wav(w, st, sr)
ln = "loudnorm=I=-14:TP=-1.5:LRA=11"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
ln += (f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
       f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
lim = "aresample=192000,alimiter=limit=0.75:attack=0.5:release=60:level=disabled,aresample=48000"
n = os.path.join(d, "n.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-af", ln + "," + lim, n], check=True)
out = os.path.join(d, "o.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", n, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact",
                "-flags:v", "+bitexact", "-flags:a", "+bitexact", out], check=True)
os.replace(out, a.video); print("audio regenerado:", a.video)
