"""Ejemplo «transiciones generales por código»: 11 planos de paisaje y, entre cada par, una de las 10 transiciones
del plugin tg_transiciones, con su nombre en pantalla. 30 fps, 14.3 s.

    python3 build_edl.py [--formato 16:9|9:16]     →  edl.json / edl_169.json (16:9) y edl_916.json (9:16)
    python3 ../../kit/proedit.py edl.json salida.mp4

Para usar una transición en tu video solo copia el «tin» al plano que llega. Material: NPS, dominio público (CREDITS.md).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = ["nubes_atardecer", "canon_aereo_desert_view", "rio_rapido_pinos", "risco_redwall_cielo", "canon_cielo_bruma",
         "acantilado_excursionistas", "rio_vuelo_canon", "risco_redwall_sol", "rio_rapido_detalle", "nubes_atardecer", "canon_aereo_desert_view"]
TRANS = [  # (tin, nombre en pantalla)
    ({"type": "tg_iris", "frames": 5, "color": "#f2c230"}, "iris de color"),
    ({"type": "tg_fuga", "frames": 12, "color": "#ff5fa2"}, "fuga de luz"),
    ({"type": "tg_quemado", "frames": 8, "negativo": 2}, "quemado + negativo"),
    ({"type": "tg_rasgado", "frames": 18}, "papel rasgado"),
    ({"type": "tg_mancha", "frames": 20, "desde": "abajo"}, "mancha orgánica"),
    ({"type": "tg_garabatos", "frames": 10}, "garabatos"),
    ({"type": "tg_persiana", "frames": 12}, "persiana de líneas"),
    ({"type": "tg_radial", "frames": 8}, "explosión radial"),
    ({"type": "tg_tapa", "frames": 12}, "tapa de lente"),
    ({"type": "tg_temblor", "frames": 14}, "temblor de pantalla"),
]

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    shots, caps, f = [], [], 0
    for n, c in enumerate(CLIPS):
        dur = 39
        s = {"src": "src/%s.mp4" % c, "dur": dur, "in": 0.3 if n < 9 else 2.2, "look": "none", "clean": True,
             "cam": {"s": [1.0, 1.05], "x": [0, 0], "y": [0, 0], "ease": "linear"}}
        if n:
            s["tin"] = dict(TRANS[n - 1][0])
            caps.append({"f": f, "w": TRANS[n - 1][1], "new": True})
        shots.append(s)
        f += dur
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0.1, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": caps, "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16"))
