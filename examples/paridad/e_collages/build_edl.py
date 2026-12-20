"""EDL del grupo e_collages: tramo 30.000–45.958 s (cuadros 720–1102) de la referencia DgseSddIpQy.
Duraciones en cuadros = las del original (SINTESIS.md, planos 60 (cola) a 75 (hasta f1102)).
Cuadro local N de este EDL = cuadro absoluto 720 + N."""
import json, os
S = "/home/claude/demo/src/"
HERE = os.path.dirname(os.path.abspath(__file__))

M70 = {"scene": "muro_duotono", "dur": 53, "seed": 21, "glitch": [[38, 42]], "look": "none"}
M71 = {"scene": "muro_duotono", "dur": 14, "seed": 34, "i0": 53, "bg_s": .652, "dark": .82, "glitch": [[4, 10]], "look": "none"}

shots = [
    # 60 (cola, f720–724): presentador en escenario negro (material de archivo de relleno)
    {"src": S + "clip_09_computers.mp4", "in": 2.0, "dur": 5, "look": "night", "cam": {"s": [1.02, 1.025]}},
    # 61 (f725, 33 f): escenario abierto con figura pequeña -> multitud de archivo, fija
    {"src": S + "clip_11_crowd.mp4", "in": 1.0, "dur": 33, "look": "night", "cam": {"s": [1.0, 1.01]}},
    # destello blanco 1 f (f758)
    {"src": "black", "dur": 1, "accent": ["white"]},
    # 62 (f759, 25 f): MURO 3D DE TARJETAS
    {"scene": "muro_tarjetas", "dur": 25, "seed": 7, "look": "none"},
    # 63 (f784, 16 f): mano con teléfono
    {"scene": "telefono_mano", "dur": 16, "look": "none"},
    # 64 (f800, 14 f): teléfono macro
    {"scene": "telefono_macro", "dur": 14, "seed": 5, "scroll": 5, "focus": [.42, .55], "look": "none"},
    # destello blanco 1 f (f814)
    {"src": "black", "dur": 1, "accent": ["white"]},
    # 65 (f815, 16 f): segunda toma del teléfono, 1 f negativo del entrante, scroll + alejamiento 0.973
    {"scene": "telefono_macro", "dur": 16, "seed": 9, "scroll": 9, "s0": 1.0, "s1": .973, "focus": [.55, .5],
     "look": "none", "tin": {"type": "invert", "frames": 1}},
    # 66 (f831, 34 f): taller clave baja (relleno)
    {"src": S + "clip_05_factory.mp4", "in": 1.0, "dur": 34, "look": "night", "fx": {"gain": [.7, .7]}, "cam": {"s": [1.0, 1.02]}},
    # 67 (f865, 11 f): llega desenfocado 4 f
    {"src": S + "clip_07_printing.mp4", "in": 2.0, "dur": 11, "look": "cream", "tin": {"type": "blurfade", "frames": 4}},
    # 68 (f876, 20 f): taller con laptop (relleno)
    {"src": S + "clip_06_office.mp4", "in": 3.0, "dur": 20, "look": "teal", "cam": {"s": [1.0, 1.013]}},
    # blanco + negativo del SALIENTE (f896–897)
    {"src": S + "clip_06_office.mp4", "in": 3.85, "dur": 2, "look": "teal", "cam": {"s": [1.013, 1.014]}, "accent": ["white", "invert"]},
    # 69 (f898, 48 f): entrevista (relleno)
    {"src": S + "clip_08_bank.mp4", "in": 1.0, "dur": 48, "look": "night", "cam": {"s": [1.0, 1.03]}},
    # 70 (f946, 53 f): MURO DUOTONO + CABEZAS
    M70,
    # 71 (f999, 14 f): mismo collage, el fondo se corta solo
    M71,
    # f1013–1015: negativo -> gris -> negro
    {"scene": "neg_gris_negro", "dur": 3, "prev": M71, "prev_i": 13, "look": "none"},
    # 72 (f1016, 24 f): TRÍPTICO
    {"scene": "triptico", "dur": 24, "name": "Modelo 5.5", "look": "none"},
    # 73 (f1040, 16 f): TARJETA CABALLO + HUD
    {"scene": "caballo_hud", "dur": 16, "in": 1.5, "look": "none"},
    # 74 (f1056, 19 f): SILUETAS + pixelado tartamudo en los últimos 5 f (f1070–1074)
    {"scene": "siluetas", "dur": 19, "in": 3.0, "look": "none", "tout": {"type": "pixel"}},
    # 75 (f1075, 28 f hasta f1102): manos (relleno), la luz sube
    {"src": S + "clip_09_computers.mp4", "in": 5.0, "dur": 28, "look": {"stops": [[0, "#020308"], [.5, "#1a2c3f"], [1, "#aa8e58"]], "mix": 1},
     "fx": {"gain": [.75, 1.2]}},
]
assert sum(s["dur"] for s in shots) == 383, sum(s["dur"] for s in shots)

def C(f, w, new=False, y=None):
    d = {"f": f - 720, "w": w}
    if new: d["new"] = True
    if y is not None: d["y"] = y
    return d

caps = [C(720, "dos", True), C(724, "años"), C(733, "persiguiendo", True), C(741, "a"), C(745, "todos"),
        C(759, "generar", True), C(765, "imágenes"), C(784, "voz", True), C(799, "todo", True), C(806, "lo"), C(810, "que"),
        C(813, "pudiera"), C(815, "volverse", True), C(826, "viral"), C(831, "AI LAB", True), C(840, "trabajaba"), C(850, "callado"),
        C(866, "construyendo", True), C(880, "otra"), C(886, "cosa"), C(897, "No", True), C(905, "el"), C(910, "modelo"),
        C(925, "La", True), C(930, "historia"), C(938, "alrededor"),
        C(946, "Y", True), C(948, "mientras"), C(956, "todos"), C(968, "discuten"), C(980, "sobre", True), C(985, "qué"), C(990, "modelo"),
        C(999, "es", True), C(1003, "más listo"), C(1014, "cada", True, .62), C(1027, "uno"), C(1029, "de"), C(1032, "ellos"),
        C(1036, "va", True, .62), C(1039, "hacia"), C(1050, "el", True), C(1052, "mismo"), C(1066, "lugar"), C(1073, "Y", True),
        C(1075, "Y cuando", True)]

edl = {"w": 1920, "h": 1080, "fps": 24,
       "finish": {"vignette": 0.5, "grain": 0.035, "bloom": 0.25, "soft": 0.5, "ca": 0.0022, "cap": 0.84},
       "caption_style": {"size": 0.064, "weight": "SemiBold", "color": "#ecf5fa", "tracking": -0.03, "x": 0.5, "y": 0.505},
       "shots": shots, "captions": caps}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
json.dump(edl, open(os.path.join(HERE, nombre(FMT)), "w"), indent=1, ensure_ascii=False)
print("ok", sum(s["dur"] for s in shots))
