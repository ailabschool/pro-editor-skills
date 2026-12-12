#!/bin/sh
# Rehace solo el audio (musica + voz, -14 LUFS, pico <= -1 dBTP) y la entrega sin metadatos,
# usando <salida>_mudo.mp4 y <salida>_plan.json guardados por un render con --conservar-mudo.
# Uso: sh mezcla.sh proyecto.json
DIR="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$DIR/plantillas/montaje.py" "$1" --solo-mezcla
