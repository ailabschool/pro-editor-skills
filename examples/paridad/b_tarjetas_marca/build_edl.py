#!/usr/bin/env python3
"""EDL del grupo b_tarjetas_marca: tramo 4.167–9.667 s del original (cuadros 100–230).
Cuadro local 0 = cuadro 100 del original. Duraciones = las del original (SINTESIS.md, planos 4–9)."""
import json, os
O = 100  # desfase: cuadro original -> local
shots = [
    {"scene": "bt_tarjetas", "dur": 40, "step": 4},                       # f100–139
    {"scene": "bt_codigo", "dur": 17, "step": 4},                          # f140–156 (sigue el empuje: corte por coincidencia)
    {"scene": "bt_flap", "dur": 20, "accent": ["invert"]},                 # f157–176 (1 f negativo total, subtítulo incluido)
    {"scene": "bt_marca_puntos", "dur": 17},                               # f177–193 (sale con barrido 2 f)
    {"scene": "bt_simbolo", "dur": 21, "xfade_out": True},                                    # f194–214
    {"scene": "bt_fluido", "dur": 16, "xfade_in": True, "inv_tail": 1},  # f215–230
]
W = lambda f, w, new=False: dict({"f": f - O, "w": w}, **({"new": True} if new else {}))
captions = [
    W(100, "Este", True), W(106, "año"), W(114, "AI LAB"),
    W(130, "lo", True), W(138, "resolvió"),
    W(142, "y", True), W(146, "en los"), W(150, "mismos"),
    W(158, "doce", True), W(166, "meses"),
    {"f": 177 - O, "clear": True},
    W(194, "resolvió", True), W(202, "el flujo"), W(214, "turbulento"),
    W(224, "por", True), W(226, "el"),
]
edl = {"w": 1920, "h": 1080, "fps": 24,
       "finish": {"vignette": 0.5, "grain": 0.035, "bloom": 0.25, "soft": 0.5, "ca": 0.0022, "cap": 0.84},
       "caption_style": {"size": 0.064, "weight": "Medium", "color": "#ecf5fa", "tracking": -0.03, "x": 0.5, "y": 0.505},
       "shots": shots, "captions": captions}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre(FMT))
json.dump(edl, open(out, "w"), indent=1, ensure_ascii=False)
print("ok", out, sum(s["dur"] for s in shots), "cuadros")
