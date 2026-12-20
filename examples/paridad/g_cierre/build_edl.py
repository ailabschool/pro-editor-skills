"""Genera edl.json del grupo g_cierre: tramo 60.375-75.708 s del original (cuadros 1449-1816, 368 f).
Cuadro local 0 = cuadro 1449 del original. Duraciones = las del original (seg5.md)."""
import json, os
S = "/home/claude/demo/src/"
HERE = os.path.dirname(os.path.abspath(__file__))

def look(*stops, mix=1.0, gamma=1.0):
    return {"stops": [[a, b] for a, b in stops], "mix": mix, "gamma": gamma}

AMBER_W = look((0, "#090308"), (.45, "#574838"), (.8, "#b4ac97"), (1, "#ffd890"), mix=1, gamma=1.9)      # cohete abierto
AMBER_C = look((0, "#0a0402"), (.4, "#4f3a30"), (.7, "#c07a3a"), (.9, "#e8d0a8"), (1, "#fff1d8"), mix=1, gamma=1.5)      # motor
ORANGE = look((0, "#100602"), (.4, "#664929"), (.75, "#d88a30"), (1, "#ffe0b0"), mix=1, gamma=1.5)       # nubes naranjas
CROWD = look((0, "#081620"), (.35, "#21404f"), (.6, "#3f7d9a"), (.8, "#629c8f"), (1, "#f0c060"), mix=1, gamma=.85)          # multitud teal/amarillo
DESAT = look((0, "#0a0b0d"), (.45, "#303337"), (.8, "#8a8e92"), (1, "#d8dadc"), mix=1)          # multitud desaturada
CAR = look((0, "#040808"), (.4, "#1b2e2c"), (.75, "#6fb0a0"), (1, "#d8e8e0"), mix=1, gamma=.8)           # auto teal oscuro
COMPASS = look((0, "#2a2018"), (.35, "#5b4c44"), (.7, "#898476"), (1, "#c8b8a5"), mix=1, gamma=.8)  # papel crema
OFFICE = look((0, "#03060a"), (.5, "#323b39"), (.85, "#8a9690"), (1, "#d8e0dc"), mix=1)
WARM = look((0, "#050302"), (.4, "#3a2618"), (.75, "#9b6d54"), (1, "#f0b080"), mix=1)
LAV = look((0, "#2a2830"), (.4, "#6b686d"), (.7, "#8f8c98"), (1, "#ece8ee"), mix=1)
TEALSKY = look((0, "#013c51"), (.45, "#1c6981"), (.75, "#879496"), (1, "#e0e4e2"), mix=1)
SIL = look((0, "#030305"), (.5, "#121e23"), (1, "#4a6a70"), mix=1)

shots = [
    # 1. insertos abstractos 1 + 2 f
    {"scene": "inserto_abstracto", "variant": "rosa", "dur": 1},
    {"scene": "inserto_abstracto", "variant": "moteado", "dur": 2},
    # 2. estación de anillo B/N, ojo de pez, viñeta ovalada: paneo D->I con giro, luego más cerca girando
    {"scene": "anillo_archivo", "dur": 12, "cx": [.66, .05], "cy": [.5, .46], "R": [.78, .8], "roll": [4, 14], "tilt": .42, "ghost": 1.0, "mblur": 14, "ease": "in"},
    {"scene": "anillo_archivo", "dur": 16, "cx": [.62, .6], "cy": [.5, .5], "R": [.62, .64], "roll": [6, -6], "tilt": .62, "ghost": 1.0},
    # inserto rojo con barrido diagonal 2 f
    {"scene": "inserto_abstracto", "variant": "rojo", "dur": 2},
    # 3. trío de cohetes 8/8/9 en ámbar + lanzamiento nocturno 14 f
    {"src": S + "clip_01_rocket.mp4", "in": 0.4, "dur": 8, "look": AMBER_W, "cam": {"s": [1.12, 1.15], "y": [.02, .03]}},
    {"src": S + "clip_01_rocket.mp4", "in": 1.6, "dur": 8, "look": AMBER_C, "cam": {"s": [2.6, 2.7], "x": [.05, .05], "y": [.2, .22]}},
    {"src": S + "clip_01_rocket.mp4", "in": 4.2, "dur": 9, "look": ORANGE, "cam": {"s": [1.9, 1.95], "x": [.02, .02], "y": [.1, .16]}},
    {"scene": "lanzamiento_nocturno", "dur": 14},
    # 4. multitud: retícula 8x4 desde negro (5 f) y cambio por losetas (3 f) a la versión con cajas rojas
    {"src": S + "clip_11_crowd.mp4", "in": 1.0, "dur": 6, "look": CROWD, "cam": {"s": [1.35, 1.37], "rz": [0, .6]},
     "tin": {"type": "tiles", "mode": "black", "frames": 5, "seams": .45}},
    {"src": S + "clip_11_crowd.mp4", "in": 1.25, "dur": 17, "look": DESAT, "cam": {"s": [1.37, 1.41], "rz": [.6, 2.3]},
     "tin": {"type": "tiles", "mode": "swap", "frames": 3},
     "gfx": [{"type": "cajas_deteccion", "n": 85, "alpha": .45}]},
    # 5. tarjeta negra (la frase crece 1 -> 1.62 en captions)
    {"src": "black", "color": "#010306", "dur": 26},
    # 6. blanco 1 f + negativo 1 f + auto con estelas 12 f
    {"src": S + "clip_05_factory.mp4", "in": 2.0, "dur": 14, "look": CAR, "accent": ["white", "invert"],
     "cam": {"s": [1.5, 1.62], "x": [.06, -.06], "ease": "out"}, "fx": {"mblur": [.05, .02], "dof": {"strength": 1.2, "axis": "y", "focus": .55, "width": .2}}},
    # disolvencia con desenfoque 4 f + fantasma 4 f -> compás con empuje 1.0 -> 1.35
    {"src": S + "still_04_blueprint.jpg", "dur": 20, "look": COMPASS, "cam": {"s": [2.2, 2.97], "x": [.42, .44], "y": [.1, .12], "rz": [0, -1.5]},
     "fx": {"dof": {"strength": 2.6, "axis": "x", "focus": .45, "width": .22}},
     "tin": {"type": "blurfade_fantasma", "frames": 8, "mix": 4}},
    # ojo macro con rampa de exposición (L 26 -> 46)
    {"scene": "iris_macro", "dur": 12, "push": [1.0, 1.05], "post": [{"type": "rampa_luz", "a": .7, "b": 1.25}]},
    # oficina con dolly y rampa de luz (L 7 -> 56) + 2 f sobreexpuestos
    {"src": S + "clip_06_office.mp4", "in": 3.0, "dur": 12, "look": OFFICE, "cam": {"s": [1.05, 1.16]},
     "fx": {"gain": [.15, 1.0], "blowout": 2}},
    # 7. ventana poligonal sobre persona trabajando (luz cálida)
    {"src": S + "clip_07_printing.mp4", "in": 2.0, "dur": 23, "look": WARM, "cam": {"s": [1.25, 1.3], "x": [.08, .07]},
     "fx": {"matte": [[.47, .0], [1.0, .0], [1.0, .62], [.6, .72], [.47, .93], [.39, .7], [.44, .5]]}},
    # 8. barrido de 1 f -> HUD de vigilancia con subcortes 4,2,4,2,3
    {"scene": "hud_cctv", "src": S + "clip_04_city_night.mp4", "in": .3, "dur": 16, "cuts": [1, 4, 2, 4, 2, 3],
     "tin": {"type": "streak", "frames": 1, "px": 150}},
    # 9. tablero de datos 29 f
    {"scene": "tablero_datos", "dur": 29, "pip_a": S + "clip_04_city_night.mp4", "pip_b": S + "clip_12_horses.mp4"},
    # 10. cohete con vapor gris lavanda 13 f
    {"src": S + "clip_01_rocket.mp4", "in": 2.6, "dur": 13, "look": LAV, "cam": {"s": [3.0, 3.08], "x": [.0, .0], "y": [.1, .12]}},
    # cohete sobre la costa, plano largo 41 f (CTA); atenuación de 16 % en los últimos 8 f
    {"src": S + "clip_01_rocket.mp4", "in": 5.5, "dur": 41, "look": TEALSKY, "cam": {"s": [1.3, 1.36], "y": [.02, .06]},
     "post": [{"type": "rampa_luz", "a": 1.0, "b": .84, "from": 33, "to": 40}]},
    # cúmulo de motores (baja L 52 -> 22) — la marca entra encima cruzando el corte
    {"scene": "cumulo_motores", "dur": 27, "gain": [1.0, .42]},
    # silueta de cohete sobre teal oscuro (baja L 28 -> 4)
    {"src": S + "clip_01_rocket.mp4", "in": 7.2, "dur": 14, "look": SIL, "cam": {"s": [1.6, 1.6], "y": [.05, .05]},
     "fx": {"gain": [.7, .1]}},
    # marca sobre negro 26 f (13 sostenida + 13 de fundido, en el gfx global)
    {"src": "black", "color": "#030303", "dur": 26, "clean": True},
]

# subtítulos: cuadros del original - 1449
W = lambda f, w, **k: dict({"f": f, "w": w}, **k)
captions = [
    W(0, "no", new=True), W(0, "tienen"), W(4, "a nadie"),
    W(15, "construyendo", new=True), W(23, "lo suyo"),
    W(32, "Ellos", new=True), W(37, "lanzan"), W(41, "el"), W(43, "producto"),
    W(57, "y", new=True), W(59, "esperan"), W(64, "que el"), W(69, "mercado"),
    W(79, "lo", new=True), W(87, "resuelva"), W(89, "solo"),
    W(96, "y", new=True, grow=[1.0, 1.62]), W(98, "nunca"), W(104, "lo"), W(111, "hace"),
    {"f": 121, "clear": True},
    W(122, "Nosotros", new=True), W(129, "creamos"), W(136, "toda"), W(139, "la"),
    W(147, "operación", new=True), W(159, "narrativa"),
    W(173, "para", new=True), W(176, "empresas"), W(187, "que ya"),
    W(193, "entendieron", new=True), W(203, "que"), W(207, "solo"),
    W(209, "el", new=True), W(213, "producto"), W(223, "solo"),
    W(237, "nunca", new=True), W(245, "iba"), W(253, "a"),
    W(259, "ser", new=True), W(261, "suficiente"),
    W(277, "Enlace", new=True), W(281, "en la"), W(283, "bio"),
    {"f": 300, "clear": True},
]
# corregir frase repetida "solo": la tercera frase usa "eso"
captions[32]["w"] = "eso"

edl = {"w": 1920, "h": 1080, "fps": 24,
       "finish": {"vignette": .5, "grain": .04, "bloom": .25, "soft": .5, "ca": .0022, "cap": .84},
       "caption_style": {"size": .064, "weight": "SemiBold", "color": "#ecf5fa", "tracking": -0.03, "x": .5, "y": .505},
       "shots": shots, "captions": captions,
       "gfx": [{"type": "logo_cierre", "start": 300, "dur": 68, "fly": 11, "fade_start": 55, "fade": 13, "text_at": 11}]}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
json.dump(edl, open(os.path.join(HERE, nombre(FMT)), "w"), ensure_ascii=False, indent=1)
print("planos:", len(shots), "cuadros:", sum(s["dur"] for s in shots))
