#!/bin/sh
# Render completo con prioridad baja (maquinas compartidas) y QA al final.
# Uso: sh render.sh proyecto.json [--previa]
DIR="$(cd "$(dirname "$0")/.." && pwd)"
nice -n 10 python3 "$DIR/plantillas/montaje.py" "$@" --conservar-mudo || exit 1
SAL=$(python3 -c "import json,os,sys;c=json.load(open(sys.argv[1]));s=c.get('salida','salida.mp4');p=s if os.path.isabs(s) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])),s);print(p.replace('.mp4','_previa.mp4') if '--previa' in sys.argv else p)" "$@")
python3 "$DIR/scripts/qa.py" "$SAL" --plan "${SAL%.mp4}_plan.json" --hoja "${SAL%.mp4}_cuadricula.jpg"
