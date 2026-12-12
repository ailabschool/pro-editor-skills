#!/usr/bin/env bash
# Baja un video de referencia y prepara hojas de contacto densas para los analistas.
# Uso: re_prepare.sh <url-o-archivo> <id> [carpeta-de-trabajo]
set -euo pipefail
SRC="$1"; ID="$2"; WORK="${3:-./re/$ID}"
mkdir -p "$WORK/sheets" "$WORK/analysis" "$WORK/zoom"
if [[ "$SRC" == http* ]]; then
  python3 -m pip install -q --break-system-packages yt-dlp 2>/dev/null || true
  yt-dlp -q -o "$WORK/ref.%(ext)s" --merge-output-format mp4 "$SRC"
else
  cp "$SRC" "$WORK/ref.mp4"
fi
V="$WORK/ref.mp4"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of default=nw=1 "$V" | tee "$WORK/probe.txt"
# 12 cuadros por segundo, 30 por hoja (2.5 s), con el tiempo quemado. Vertical: 10 columnas x 3 filas.
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$V")
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$V")
if [ "$H" -gt "$W" ]; then SC="scale=-2:480"; TILE="10x3"; else SC="scale=480:-2"; TILE="6x5"; fi
ffmpeg -v error -y -i "$V" -vf "fps=12,$SC,drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=$TILE:padding=3" -q:v 3 "$WORK/sheets/s_%02d.jpg"
# Cortes por detección de escena (guía rápida; los analistas confirman cuadro a cuadro)
ffmpeg -v error -i "$V" -vf "select='gt(scene,0.30)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$WORK/cuts.txt" || true
echo "hojas: $(ls "$WORK/sheets" | wc -l)  cortes detectados: $(wc -l < "$WORK/cuts.txt")"
