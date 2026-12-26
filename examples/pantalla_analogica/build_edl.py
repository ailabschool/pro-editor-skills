"""Ejemplo «pantalla de tubo, cinta y código»: 5 planos que enseñan todo lo del plugin ea_analogico. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = 36

def P(c, ini=.3, x=0, **k):
    d = {"src": f"src/{c}.mp4", "dur": D, "in": ini, "look": "none", "cam": {"s": [1.0, 1.06], "x": [x, x], "y": [0, 0], "ease": "linear"}}
    d.update(k); return d
osd = lambda modo, reloj=0: [{"type": "ea_osd", "start": 0, "dur": D, "modo": modo, "fecha": "01 ENE 2027", "reloj": reloj}]
T = lambda t, n, **k: dict({"type": t, "frames": n}, **k)

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    shots = [
        P("canon_aereo_desert_view", gfx=osd("PLAY", 417), post=[{"type": "ea_vhs", "fuerza": .9}]),                       # cinta con contador
        P("rio_rapido_pinos", 1., tin=T("ea_cinta", 7), post=[{"type": "ea_tubo", "fuerza": 1., "curva": .05}]),   # la cinta se desgarra → monitor de tubo
        P("joven", 1., tin=T("ea_canal", 7), post=[{"type": "ea_codigo", "color": "#40ff8c", "celda": 16, "resuelve": 20}]),   # cambio de canal → hecho de símbolos → se vuelve video
        P("acantilado_excursionistas", .3, tin=T("ea_matriz", 11, color="#ff7a1a")),                               # el código se vuelve la toma siguiente
        P("canon_aereo_desert_view", 2.5, tin=T("ea_apaga", 9), gfx=osd("REC"), post=[{"type": "ea_vhs", "fuerza": .7}, {"type": "ea_tubo", "fuerza": .8, "curva": .04}]),   # se apaga el tubo → «lo grabaron»
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .15, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    esc = lambda n, e: json.dump(e, open(os.path.join(HERE, n), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"): esc("edl.json", edl("16:9")); esc("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"): esc("edl_916.json", edl("9:16"))
