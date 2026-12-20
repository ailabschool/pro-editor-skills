#!/usr/bin/env python3
"""Control de calidad de la entrega: resolución, fps, duración, códecs, loudness, pico verdadero,
metadatos y cuadrícula de control (un cuadro cada --cada segundos con tiempo).

Uso:  python qa.py final.mp4 [--cuadricula cuadricula.jpg] [--cada 1.0] [--words words.json]
Con --words imprime, palabra por palabra, el tiempo de la voz para cotejarlo a ojo con la cuadrícula.
"""
import argparse, json, re, subprocess, sys


def sh(c):
    return subprocess.run(c, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--cuadricula"); ap.add_argument("--cada", type=float, default=1.0)
    ap.add_argument("--words"); ap.add_argument("--res", default="1080x1920", help="resolución esperada (1440x1080 para 4:3 nativo; 1920x1080 para 16:9 y 4:3_en_16:9)")
    a = ap.parse_args()
    pr = json.loads(sh(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", a.video]).stdout)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    d = float(pr["format"]["duration"])
    ok = True
    print(f"video: {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} fps, {d:.2f} s")
    if f"{v['width']}x{v['height']}" != a.res:
        print(f"  ! no es {a.res}"); ok = False
    if v["r_frame_rate"] not in ("30/1", "30000/1001"):
        print("  ! fps distinto de 30"); ok = False
    if au:
        print(f"audio: {au[0]['codec_name']} {au[0].get('sample_rate')} Hz {au[0].get('bit_rate', '?')} b/s")
        r = sh(["ffmpeg", "-hide_banner", "-i", a.video, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
        I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
        print(f"loudness: {I:.1f} LUFS integrados, pico verdadero {TP:.1f} dBTP")
        if abs(I + 14) > 1.0:
            print("  ! loudness fuera de -14 ±1"); ok = False
        if TP > -0.9:
            print("  ! pico verdadero > -1 dBTP"); ok = False
    else:
        print("  ! sin audio"); ok = False
    tags = {k: x for k, x in pr["format"].get("tags", {}).items() if k.lower() not in ("major_brand", "minor_version", "compatible_brands")}
    for s in pr["streams"]:
        for k in s.get("tags", {}):
            if k.lower() not in ("language", "handler_name", "vendor_id"):
                tags[k] = s["tags"][k]
    print("metadatos:", tags or "ninguno")
    if any(k.lower() in ("encoder", "creation_time", "comment", "title") for k in tags):
        print("  ! quedan metadatos (encoder/creation_time/…)"); ok = False
    if a.cuadricula:
        n = int(d / a.cada) + 1
        cols = 6
        rows = (n + cols - 1) // cols
        sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf",
            f"fps=1/{a.cada},scale=240:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{rows}:padding=4",
            "-frames:v", "1", "-q:v", "3", a.cuadricula])
        print("cuadrícula:", a.cuadricula)
    if a.words:
        ws = json.load(open(a.words))["words"]
        print("voz:", " ".join(f"{w['w']}@{w['start']:.2f}" for w in ws))
    print("OK" if ok else "REVISAR")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
