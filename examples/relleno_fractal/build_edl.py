"""Reconstrucción de las 6 escenas del reel DdRkI5hMu64 (relleno fractal en máscara) -> edl.json.
Duraciones y patrón prendido/apagado medidos cuadro a cuadro (references/DdRkI5hMu64/analisis.md).
Uso: python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4
     python3 build_edl.py --formato 16:9   -> edl_169.json (1920x1080)
     python3 build_edl.py --formato 9:16   -> edl_916.json (1080x1920; sujetos recolocados, ver V más abajo)"""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["3:2", "16:9", "9:16"], default="3:2")
FMT = _ap.parse_args().formato
V = FMT == "9:16"
D = os.path.dirname(os.path.abspath(__file__))
S = "src/"   # clip de dominio público (ver CREDITS.md)
CICLO = ["S", "C", "G", "P", "Z", "K", "R", "W", "L"]

def seq(txt):
    """'C G P K - - Z' -> lista de estilos por cuadro ('-' = apagado)."""
    return txt.split()

HALO = seq("S C G P Z K R W L - S C G P - C G P - - - C G P - - -")                    # cuadros 80-106
CAMPO = seq("C G P K - - Z K R W L - - S C G P - - - - Z K R W L - - - - S C G P - - - - - - - "
            "Z K R W L - - - - - - - - C G P - - - - - - - - - - - R W L " + "- " * 13)  # cuadros 108-191
assert len(HALO) == 27 and len(CAMPO) == 84, (len(HALO), len(CAMPO))

REL = {"pluma": 1.0, "escala": 1.12, "modo": "reemplazar", "cuadros": 1}

def rel(**k):
    d = dict(REL); d.update(k); return d

shots = [
    # 1 OJO (0-18): ojo macro generado por código (no hay material PD útil); párpado cerrado 0-2, medio 3, abierto 4
    {"scene": "rf_escena", "dur": 19, "fx": {"gain": .6, "dof": {"strength": 0.6, "axis": "x", "focus": 0.5 if V else 0.45, "width": 0.55}}, "fondo": {"tipo": "ojo", "cx": .45, "cy": .47 if V else .53, "r_iris": .105, "pupila": .34,
                                                "aperturas": [0, 0, 0, .45, 1]},
     "relleno": rel(fase=2, escala=1.0, pluma=1.0, limbo={"k": .5, "px": 14}),
     "cam": {"s": [1.0, 1.025], "x": [0, -.004], "y": [0, 0]}, "look": "none",
     "finish": {"contrast": 1.9, "saturation": 1.12, "pivot": 60, "vignette": .7, "grain": .025, "bloom": .1, "soft": .6, "ca": 0, "cap": .95}},
    # 2 PERFIL (19-37): silueta de perfil sobre blanco, relleno siempre prendido
    {"scene": "rf_escena", "dur": 19, "fondo": {"tipo": "blanco", "color": "#fcfafd"},
     "sujeto": {"src": "src/silueta_perfil_met430048.png", "flip": True, **({"x": [.22, .225], "y": .68, "s": 1.5} if V else {"x": [.33, .335], "y": .7, "s": 1.18}), "render": "negro"},
     "mascara": {"modo": "umbral", "thr": 110, "inv": True, "mayor": 1},
     "relleno": rel(fase=7, pluma=2.5, borde={"color": "#fcfafd", "k": .45, "px": 8}), "look": "none",
     "finish": {"vignette": 0, "grain": .015, "bloom": 0, "soft": .3, "ca": 0, "cap": 1}},
    # 3 CUARTO (38-55): persona sentada en un cuarto en penumbra rosada; relleno siempre prendido
    {"scene": "rf_escena", "dur": 18, "src": S + "clip_06_office.mp4", "in": 1.0,
     "plate_cam": {"s": [1.5, 1.5], "x": [-1.06, -1.06], "y": [.1, .1]} if V else {"s": [2.4, 2.4], "x": [-.8, -.8], "y": [.32, .32]},
     "mascara": {"modo": "persona", "mayor": 1},
     "relleno": rel(fase=0), "look": "none",
     "look_base": {"stops": [[0, "#120407"], [.45, "#5e2f3c"], [.8, "#b98a8a"], [1, "#f1d6cc"]], "mix": 1, "gamma": 1.0},
     "fx": {"dof": {"strength": .6, "axis": "x", "focus": .62, "width": .35}},
     "finish": {"vignette": .5, "grain": .02, "bloom": .15, "soft": .7, "ca": 0, "cap": .92}},
    # 4 MANOS (56-79): siluetas de mano señalando dibujadas desde 21 puntos (pose tipo MediaPipe), una abajo-izq. y otra arriba-der.
    {"scene": "rf_escena", "dur": 24, "fondo": {"tipo": "estrellas", "cx": .5, "cy": .47},
     "sujeto": {"proc": "mano", "copias": [{"x": .12, "y": .7, "s": .3, "rz": -35, "brazo": 3.5},
                                           {"x": .86, "y": .24, "s": .22, "rz": 205, "flip": True, "brazo": 3.5}] if V else
                                          [{"x": .07, "y": .82, "s": .21, "rz": -25, "brazo": 3.5},
                                           {"x": .84, "y": .2, "s": .15, "rz": 195, "flip": True, "brazo": 3.5}]},
     "relleno": rel(fase=0), "look": "none",
     "finish": {"vignette": .3, "grain": .02, "bloom": .2, "soft": .5, "ca": 0, "cap": .95}},
    # 5 HALO (80-106): silueta negra a contraluz de un halo cian-lavanda; patrón prendido/apagado medido
    {"scene": "rf_escena", "dur": 27, "fondo": {"tipo": "halo", "cx": .49, "cy": .5, "r": .44 if V else .36},
     "sujeto": {"src": S + "clip_06_office.mp4", "in": 7.0, **({"x": .47, "y": .76, "s": 1.35} if V else {"x": .47, "y": .8, "s": .78}), "render": "negro"},
     "mascara": {"modo": "multiclase", "clases": [1, 2, 3, 4], "mayor": 1},
     "relleno": rel(secuencia=HALO), "look": "none",
     "finish": {"vignette": .4, "grain": .02, "bloom": .2, "soft": .5, "ca": 0, "cap": .95}},
    # destello de 1 cuadro (107): el plano del campo INVERTIDO (cielo salmón, suelo casi blanco) + estallido de luz en el horizonte
    {"scene": "rf_escena", "dur": 1, "fondo": {"tipo": "campo", "horizonte": .68, "invierte": True,
                                               "destello": {"cx": .52, "cy": .66, "r": .1, "k": 1.0}},
     "sujeto": {"proc": "caminante", "x": .53, "y": .985, "s": .6 if V else .37}, "relleno": rel(secuencia=["-"]), "look": "none", "clean": True},
    # 6 CAMPO (108-191): caminante de espaldas generado (ciclo de paso, camisa clara + pantalón oscuro) que se aleja despacio
    {"scene": "rf_escena", "dur": 84, "fondo": {"tipo": "campo", "horizonte": .68},
     "sujeto": {"proc": "caminante", "x": .53, "x_fin": .545, "y": .985, "y_fin": .95, "s": .6 if V else .37, "s_fin": .52 if V else .32, "periodo": 26},
     "relleno": rel(secuencia=CAMPO), "look": "none",
     "finish": {"vignette": .35, "grain": .03, "bloom": .1, "soft": .5, "ca": 0, "cap": .95}},
]
WH = {"3:2": (1620, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"3:2": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
edl = {"w": WH[0], "h": WH[1], "fps": 24,
       "finish": {"vignette": .4, "grain": .02, "bloom": .1, "soft": .5, "ca": 0, "cap": .95}, "shots": shots}
json.dump(edl, open(os.path.join(D, OUT), "w"), indent=1, ensure_ascii=False)
print(OUT + ":", sum(s["dur"] for s in shots), "cuadros")
