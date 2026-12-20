#!/usr/bin/env bash
# Render completo de un proyecto de flat lay: video mudo -> música+efectos -> mezcla -> QA.
#   bash render.sh carpeta_proyecto/escena.json [estilo_musica] [raiz_midi]
#   FORMATO=16:9 bash render.sh …   # horizontal 1920x1080 sin tocar el JSON (por defecto, el formato del JSON)
set -euo pipefail
J="$(realpath "$1")"; EST="${2:-pluck}"; RAIZ="${3:-57}"
P="$(dirname "$J")"; S="$(dirname "$(realpath "$0")")"
BPM=$(python3 -c "import json;print(json.load(open('$J')).get('ritmo',{}).get('bpm',100))")
DUR=$(python3 -c "import json;print(json.load(open('$J'))['salida']['duracion'])")
nice -n 10 python3 "$S/../plantillas/flatlay.py" "$J" ${FORMATO:+--formato "$FORMATO"}
python3 "$S/musica.py" --bpm "$BPM" --dur "$DUR" --estilo "$EST" --raiz "$RAIZ" --eventos "$P/video_mudo_eventos.json" --salida "$P/audio.wav"
bash "$S/mezcla.sh" "$P/video_mudo.mp4" "$P/audio.wav" "$P/final.mp4"
python3 "$S/qa.py" "$P/final.mp4" "$P/cuadricula.jpg" --dur "$DUR"
