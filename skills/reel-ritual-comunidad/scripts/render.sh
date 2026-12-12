#!/usr/bin/env bash
# Render completo de un episodio (figura de palabras): video por código + audio generado (o tu pista) + loudnorm a −14 LUFS / −1 dBTP
# + entrega sin metadatos.
# (si sólo cambió el audio: VIDEO_LISTO=/ruta/v.mp4 render.sh … reutiliza el video sin volver a dibujarlo)
# Uso: render.sh episodio.json salida.mp4 [escala=1.0] [audio_propio.wav]
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
ESC="$1"; OUT="$2"; ESCALA="${3:-1.0}"; AUDIO="${4:-}"
TMP="$(mktemp -d)"
echo "[1/4] video…"
if [ -n "${VIDEO_LISTO:-}" ]; then cp "$VIDEO_LISTO" "$TMP/v.mp4"; else  # VIDEO_LISTO=v.mp4 reutiliza un video ya renderizado
nice -n 10 python3 "$AQUI/../plantillas/figura_palabras.py" "$ESC" "$TMP/v.mp4" --escala "$ESCALA"
fi
echo "[2/4] audio…"
if [ -z "$AUDIO" ]; then
  python3 "$AQUI/musica.py" "$ESC" "$TMP/a.wav"
  AUDIO="$TMP/a.wav"
fi
DUR=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['duracion'])" "$ESC")
echo "[3/4] loudnorm (2 pasadas)…"
J=$(ffmpeg -hide_banner -i "$AUDIO" -t "$DUR" -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'])")
MTP=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_tp'])")
MLRA=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_lra'])")
MTH=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_thresh'])")
OFF=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['target_offset'])")
echo "[4/4] mux + sin metadatos…"
ffmpeg -y -hide_banner -loglevel error -i "$TMP/v.mp4" -i "$AUDIO" -t "$DUR" \
  -map 0:v:0 -map 1:a:0 \
  -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true,aresample=48000" \
  -vf "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -movflags +faststart \
  -map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact \
  "$OUT"
rm -rf "$TMP"
python3 "$AQUI/qa.py" "$OUT"
