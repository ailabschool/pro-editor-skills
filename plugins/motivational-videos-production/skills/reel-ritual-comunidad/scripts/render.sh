#!/usr/bin/env bash
# Render completo de un episodio (figura de palabras): video por código + audio generado (o tu pista) + loudnorm a −14 LUFS / −1 dBTP
# + entrega sin metadatos.
# (si sólo cambió el audio: VIDEO_LISTO=/ruta/v.mp4 render.sh … reutiliza el video sin volver a dibujarlo)
# Uso: render.sh episodio.json salida.mp4 [escala=1.0] [audio_propio.wav]
# Formato: el del episodio ("W"/"H" o "formato": "16:9"); FORMATO=16:9 render.sh … lo cambia sin tocar el JSON.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
ESC="$1"; OUT="$2"; ESCALA="${3:-1.0}"; AUDIO="${4:-}"
TMP="$(mktemp -d)"
echo "[1/4] video…"
if [ -n "${VIDEO_LISTO:-}" ]; then cp "$VIDEO_LISTO" "$TMP/v.mp4"; else  # VIDEO_LISTO=v.mp4 reutiliza un video ya renderizado
nice -n 10 python3 "$AQUI/../plantillas/figura_palabras.py" "$ESC" "$TMP/v.mp4" --escala "$ESCALA" ${FORMATO:+--formato "$FORMATO"}
fi
echo "[2/4] audio…"
if [ -z "$AUDIO" ]; then
  python3 "$AQUI/musica.py" "$ESC" "$TMP/a.wav"
  AUDIO="$TMP/a.wav"
fi
RES=$(python3 -c "
import json,sys
e=json.load(open(sys.argv[1])); F={'9:16':(1080,1920),'16:9':(1920,1080),'1:1':(1080,1080),'4:5':(1080,1350)}
f=sys.argv[2] or e.get('formato')
w,h=(F.get(f) or tuple(int(v) for v in f.lower().split('x'))) if f else (e.get('W',1080),e.get('H',1920))
print(f'{w}:{h}')" "$ESC" "${FORMATO:-}")
FPS=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('fps',30))" "$ESC")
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
  -vf "scale=$RES:flags=lanczos,fps=$FPS,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -movflags +faststart \
  -map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact \
  "$OUT"
rm -rf "$TMP"
python3 "$AQUI/qa.py" "$OUT" --res "${RES/:/x}"
