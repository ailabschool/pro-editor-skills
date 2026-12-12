#!/bin/sh
# Descarga el segmentador de personas de MediaPipe (Apache 2.0) para silueta blanca y título detrás del sujeto.
# Requiere: pip install mediapipe. Sin modelo, render.py usa un respaldo por contraste (sirve con fondos oscuros).
mkdir -p "${CDR_CACHE:-/tmp/cdr_cache}"
curl -L -o "${CDR_CACHE:-/tmp/cdr_cache}/selfie_multiclass.tflite" \
  https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
