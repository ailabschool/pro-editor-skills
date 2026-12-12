#!/usr/bin/env python3
"""(TP -1.5 en loudnorm: el AAC sube ~0.5 dB el pico; así la entrega queda <= -1 dBTP.)
Une video sin audio + música (+ voz opcional con ducking), normaliza a -14 LUFS / -1 dBTP en dos
pasadas y entrega MP4 H.264/AAC sin metadatos.

Uso:
  python mezcla.py video.mp4 musica.wav -o final.mp4 [--voz voz.wav] [--musica_db -16] [--crf 20]
Con voz: la música baja sola cuando habla (sidechaincompress) y queda ~-16 dB bajo la voz.
"""
import argparse, json, os, re, subprocess

META = ["-bsf:v", "filter_units=remove_types=6", "-metadata:s:v:0", "encoder=", "-metadata:s:a:0", "encoder=", "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("musica"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--voz"); ap.add_argument("--musica_db", type=float, default=-16)
    ap.add_argument("--crf", type=int, default=20)
    a = ap.parse_args()
    ins = ["-i", a.video, "-i", a.musica] + (["-i", a.voz] if a.voz else [])
    if a.voz:
        pre = (f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={a.musica_db + 16}dB[m];"
               "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=120[v];"
               "[v]asplit[v1][v2];[m][v2]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[md];"
               "[md][v1]amix=inputs=2:normalize=0:duration=first[mix]")
    else:
        pre = "[1:a]aformat=sample_rates=48000:channel_layouts=stereo[mix]"
    D = dur(a.video)

    def medir(cadena):
        r = run(["ffmpeg", "-hide_banner", "-y"] + ins + ["-filter_complex", cadena + ";[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]",
                                                          "-map", "[o]", "-t", D, "-f", "null", "-"])
        return json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)[-1])

    # pasada 0: si la relación pico/sonoridad es mayor de 12 dB, loudnorm no puede ser lineal: se limita antes
    m = medir(pre)
    plr = float(m["input_tp"]) - float(m["input_i"])
    if plr > 12:
        g = plr - 12
        lim = 10 ** (float(m["input_tp"]) / 20)
        pre = pre.replace("[mix]", "[pre]") + f";[pre]volume={g:.2f}dB,alimiter=limit={min(1, lim):.4f}:attack=1:release=60:level=disabled[mix]"
        m = medir(pre)
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          "aresample=192000,alimiter=limit=0.79:attack=0.5:release=40:level=disabled,aresample=48000")  # limitador con sobremuestreo x4 = pico verdadero
    tmp = a.out + ".tmp.mp4"
    run(["ffmpeg", "-hide_banner", "-y"] + ins + ["-filter_complex", pre + f";[mix]{ln}[o]", "-map", "0:v", "-map", "[o]",
                                                  "-c:v", "libx264", "-preset", "veryfast", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
                                                  "-r", "30", "-c:a", "aac", "-b:a", "192k", "-t", D] + META + [tmp])
    # remux final: quita la etiqueta encoder del flujo y el SEI de x264 (ffmpeg la escribe aun con bitexact)
    run(["ffmpeg", "-hide_banner", "-y", "-i", tmp, "-map", "0", "-c", "copy", "-movflags", "+faststart"] + META + [a.out])
    os.remove(tmp)
    print(a.out)


def dur(v):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                          capture_output=True, text=True).stdout.strip()


if __name__ == "__main__":
    main()
