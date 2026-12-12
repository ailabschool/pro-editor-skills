#!/usr/bin/env python3
"""Une video + audio, normaliza a -14 LUFS con techo -1.5 dBTP (el AAC sube ~0.5 dB: queda <= -1 dBTP) en dos pasadas y entrega sin metadatos.

Uso: python3 mezclar.py video.mp4 audio.wav final.mp4 [--copiar-video]
"""
import sys, json, subprocess, re, argparse
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("audio"); ap.add_argument("salida")
ap.add_argument("--copiar-video", action="store_true", help="no recomprimir el video (ya viene en H.264 crf 20)")
A = ap.parse_args()
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", A.audio, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
      f"alimiter=limit=0.79:attack=1:release=60:level=false,aresample=48000")  # limitador a -2 dBFS: los SFX de golpe no pasan de -1 dBTP tras el AAC
v = ["-c:v", "copy"] if A.copiar_video else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
cmd = ["ffmpeg", "-v", "error", "-y", "-i", A.video, "-i", A.audio, "-map", "0:v:0", "-map", "1:a:0", *v,
       "-af", ln, "-c:a", "aac", "-b:a", "192k", "-shortest",
       "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
       "-movflags", "+faststart", A.salida]
subprocess.run(cmd, check=True)
print("final:", A.salida)
