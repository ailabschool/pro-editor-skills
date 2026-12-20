#!/usr/bin/env bash
# Une video mudo + audio, normaliza a -14 LUFS integrados / -1 dBTP (loudnorm en dos pasadas)
# y entrega H.264 sin metadatos, al tamaño del video mudo (1080x1920 o 1920x1080).
#   bash mezcla.sh video_mudo.mp4 audio.wav final.mp4 [voz.wav]
# Si se pasa voz.wav, la música se baja por la voz (sidechain, -10 dB aprox.) antes de normalizar.
set -euo pipefail
V="$1"; A="$2"; OUT="$3"; VOZ="${4:-}"
TMP="$(mktemp -d)"
if [ -n "$VOZ" ]; then
  ffmpeg -v error -y -i "$A" -i "$VOZ" -filter_complex \
   "[1:a]aresample=48000,asplit=2[v1][v2];[0:a][v1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[m];[m][v2]amix=inputs=2:normalize=0[a]" \
   -map "[a]" -ar 48000 "$TMP/pre.wav"
  A="$TMP/pre.wav"
fi
J=$(ffmpeg -hide_banner -i "$A" -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g() { echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
# loudnorm + limitador de seguridad (el códec AAC sube picos ~0.5 dB; el limitador deja margen)
ffmpeg -v error -y -i "$A" -af "$LN,aresample=192000,alimiter=limit=0.78:attack=2:release=60:level=0,aresample=48000" "$TMP/norm.wav"
# segunda medición: si el limitador bajó el integrado, compensa con ganancia lineal
IM=$(ffmpeg -hide_banner -nostats -i "$TMP/norm.wav" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14-($IM),2))")
ffmpeg -v error -y -i "$TMP/norm.wav" -af "volume=${G}dB,aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=0,aresample=48000" "$TMP/final.wav"
ffmpeg -v error -y -i "$V" -i "$TMP/final.wav" -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -shortest \
  -map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact \
  "$TMP/enc.mp4"
# remux final: quita la etiqueta «encoder» de las pistas y el SEI de x264 (firma del codificador)
ffmpeg -v error -y -i "$TMP/enc.mp4" -map 0 -c copy -bsf:v filter_units=remove_types=6 \
  -map_metadata -1 -map_metadata:s -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact \
  -movflags +faststart "$OUT"
rm -rf "$TMP"
echo "$OUT"
