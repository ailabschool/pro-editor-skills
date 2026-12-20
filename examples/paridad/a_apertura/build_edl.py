"""Genera edl.json del grupo a_apertura (0.000–4.167 s del original, cuadros 0–99).
Duraciones en cuadros = las del original: 48 + 24 + 27 + 1 (blanco) = 100."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
edl = {
    "w": 1920, "h": 1080, "fps": 24,
    # cap=1: cada escena topa su material (0.86-0.92) y deja el título en blanco puro, como el original
    "finish": {"vignette": 0.62, "grain": 0.035, "bloom": 0.3, "soft": 0.45, "ca": 0.0022, "cap": 1.0, "scanlines": 0},
    "shots": [
        {"scene": "ap_tarjeta", "dur": 48, "look": "none"},
        {"scene": "ap_zambullida", "dur": 24, "look": "none"},
        {"scene": "ap_reticula", "dur": 27, "look": "none"},
        {"src": "black", "color": "#ffffff", "dur": 1, "clean": True},
    ],
    "captions": [],
}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
json.dump(edl, open(os.path.join(HERE, nombre(FMT)), "w"), indent=1, ensure_ascii=False)
print(nombre(FMT), sum(s["dur"] for s in edl["shots"]), "cuadros")
