"""comic-edit · EDL del loop cenital (9:16, 30 fps, 302 cuadros = 3 ciclos de 100 + 2).
Uso: python3 build_edl_cenital.py [--ailab]  ->  edl_cenital.json | edl_cenital_ailab.json"""
import json, sys
AILAB = "--ailab" in sys.argv
shot = {"scene": "ce_cenital", "dur": 302, "ciclo": 100, "paletas": "ailab" if AILAB else "comic",
        "palabras": ["APRENDE", "CON IA"] if AILAB else ["INTELIGENCIA", "ARTIFICIAL"],
        "fnt": "Black" if AILAB else "Anton", "textura_fps": 12, "arrugas": .8, "pasos": 2}
edl = {"w": 1080, "h": 1920, "fps": 30,
       "finish": {"vignette": 0, "grain": .02, "bloom": 0, "soft": .25, "ca": 0, "cap": 1.0},
       "shots": [shot], "captions": [], "gfx": []}
out = "edl_cenital_ailab.json" if AILAB else "edl_cenital.json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
print(out, shot["dur"], "cuadros")
