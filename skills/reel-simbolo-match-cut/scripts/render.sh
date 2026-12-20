#!/usr/bin/env bash
# Render completo: hoja de alineación -> video mudo -> música+efectos -> mezcla -> QA.
#   bash render.sh carpeta/proyecto.json [estilo_musica=pad] [raiz_midi=50]
#   FORMATO=16:9 bash render.sh …   # horizontal 1920x1080 sin tocar el JSON (por defecto, el formato del JSON)
set -euo pipefail
J="$(realpath "$1")"; EST="${2:-pad}"; RAIZ="${3:-50}"
P="$(dirname "$J")"; S="$(dirname "$(realpath "$0")")"
BPM=$(python3 -c "import json;print(json.load(open('$J')).get('ritmo',{}).get('bpm',90))")
nice -n 10 python3 "$S/../plantillas/simbolo.py" "$J" --preview 0.5 --hoja ${FORMATO:+--formato "$FORMATO"}
nice -n 10 python3 "$S/../plantillas/simbolo.py" "$J" ${FORMATO:+--formato "$FORMATO"}
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P/video_mudo.mp4")
python3 "$S/musica.py" --bpm "$BPM" --dur "$DUR" --estilo "$EST" --raiz "$RAIZ" --modo menor --eventos "$P/video_mudo_eventos.json" --salida "$P/audio.wav"
bash "$S/mezcla.sh" "$P/video_mudo.mp4" "$P/audio.wav" "$P/final.mp4"
python3 "$S/qa.py" "$P/final.mp4" "$P/cuadricula.jpg" --dur "$DUR"
