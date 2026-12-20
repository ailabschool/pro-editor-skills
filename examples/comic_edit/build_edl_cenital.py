"""comic-edit · EDL del loop cenital (9:16, 30 fps, 302 cuadros = 3 ciclos de 100 + 2).
Uso: python3 build_edl_cenital.py [--ailab]  ->  edl_cenital.json | edl_cenital_ailab.json
     python3 build_edl_cenital.py [--ailab] --formato 16:9  ->  edl_cenital_169.json | edl_cenital_ailab_169.json (1920x1080:
     el plugin mide la focal contra el alto, así el héroe entra completo y el piso y el texto curvo se abren a los lados)"""
import json, sys
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
H169 = FORMATO == "16:9"
shot = {"scene": "ce_cenital", "dur": 302, "ciclo": 100, "paletas": "ailab" if AILAB else "comic",
        "palabras": ["APRENDE", "CON IA"] if AILAB else ["INTELIGENCIA", "ARTIFICIAL"],
        "fnt": "Black" if AILAB else "Anton", "textura_fps": 12, "arrugas": .8, "pasos": 2}
edl = {"w": 1920 if H169 else 1080, "h": 1080 if H169 else 1920, "fps": 30,
       "finish": {"vignette": 0, "grain": .02, "bloom": 0, "soft": .25, "ca": 0, "cap": 1.0},
       "shots": [shot], "captions": [], "gfx": []}
out = ("edl_cenital_ailab" if AILAB else "edl_cenital") + ("_169" if H169 else "") + ".json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
print(out, shot["dur"], "cuadros")
