"""EDL del tramo c_dinero_tierra (orig. 9.583-16.125 s, cuadros 230-386, 157 cuadros).
Ejecuta antes gen_assets.py. Duraciones = las del original en cuadros."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
S = "/home/claude/demo/src/"
A = "assets/"
shots = [
    # (1) humo + corrida de billetes
    {"scene": "humo", "dur": 11, "inv_head": 2, "push": 1.005},                                       # L0-10
    {"src": A + "billete_letras.png", "dur": 6, "look": {"stops": [[0, "#0b1716"], [.5, "#2e4a48"], [1, "#8fa8a0"]], "mix": 1},
     "cam": {"s": [1.45, 1.5], "x": [-.07, .055], "y": [.06, -.05], "rz": [0, 6]}, "fx": {"mblur": .012, "mblur_ang": -40}},   # L11-16
    {"src": A + "billete_ojo.png", "dur": 8, "look": {"stops": [[0, "#141311"], [.5, "#4b4a46"], [1, "#a39a90"]], "mix": 1},
     "cam": {"s": [1.35, 1.46], "x": [.12, .10], "y": [.12, .12]}},                                                      # L17-24
    {"src": A + "fajo.png", "dur": 7, "look": {"stops": [[0, "#000000"], [.6, "#3d4a48"], [1, "#a1a69e"]], "mix": 1},
     "cam": {"s": [1.05, 1.06], "x": [.02, -.02]}},                                                     # L25-31
    {"src": A + "boveda.png", "dur": 6, "look": "none", "cam": {"s": [1.05, 1.07], "x": [0, .01]}},  # L32-37
    # (2) retícula 8x4 -> estrellas -> zambullida
    {"scene": "tierra", "dur": 32, "quieto": 19, "d0": 150, "blend_last": S + "clip_12_horses.mp4",
     "tin": {"type": "tiles", "mode": "cream", "frames": 7, "open0": .19}},                             # L38-69
    # (3) ráfaga
    {"scene": "rafaga", "dur": 16, "iris": 0, "invert": [13, 14, 15],
     "srcs": [S + "clip_04_city_night.mp4", S + "clip_05_factory.mp4", S + "still_06_map.jpg", S + "clip_10_ocean.mp4",
              S + "clip_02_earth.mp4", S + "clip_07_printing.mp4", S + "still_04_blueprint.jpg", S + "clip_12_horses.mp4",
              S + "clip_09_computers.mp4", S + "clip_01_rocket.mp4", S + "clip_11_crowd.mp4", S + "still_03_moon_earthrise.jpg",
              S + "clip_03_clouds.mp4", S + "clip_08_bank.mp4", S + "still_05_newspaper.jpg", S + "clip_06_office.mp4"],
     "tags": ["Ciudad-noche-trafico-1941", "Linea-de-montaje-acero", "Mapa-antiguo-costas", "Oleaje-cubierta-buque",
              "Vista-orbital-amanecer", "Imprenta-tipos-moviles", "Plano-cohete-etapas", "Rodeo-polvo-caballos",
              "Consola-radar-operadores", "Despegue-columna-humo", "Multitud-feria-industrial", "Salida-de-tierra-lunar",
              "Huracan-desde-estacion", "Ventanilla-banco-cajero", "Periodico-colonial-pagina", "Oficina-archivo-maquinas"]},  # L70-85
    # (4) mano con gis + tinta a negro + 2 negros
    {"scene": "tiza", "dur": 11, "tout": {"type": "ink", "frames": 5}},                                # L86-96
    {"src": "black", "color": "#000000", "dur": 2, "clean": True},                                    # L97-98
    # (5) fórmulas
    {"scene": "formulas", "dur": 13, "seq": [
        ["\\frac{\\pi}{4}", 2, .585, .44, 34], ["e^{i\\pi}", 3, .60, .45, 34], ["\\frac{x}{n}", 2, .57, .55, 36],
        ["\\zeta(s)=\\sum\\, n^{-s}", 2, .56, .56, 30],
        ["\\frac{1}{\\zeta(2)}\\left(1+\\sum_{n=1}^{\\infty}\\frac{\\mu(n)}{n^{2}}\\right)\\int_0^\\infty e^{-x^2}dx", 2, .50, .55, 30],
        ["\\Gamma(1/2)^2\\,/\\,2\\sqrt{\\pi}", 2, .53, .56, 34]]},                                     # L99-111
    # (6) silueta + pizarrón largo (+ aula y manuscrito que cierran el tramo)
    {"src": A + "silueta.png", "dur": 5, "look": "none", "cam": {"s": [1.0, 1.0]}},                    # L112-116
    {"src": A + "pizarron.png", "dur": 12, "look": "none", "cam": {"s": [1.0, 1.036]}},                # L117-128
    {"src": A + "aula.png", "dur": 10, "look": {"stops": [[0, "#010105"], [.6, "#8a948a"], [1, "#afb4ac"]], "mix": 1},
     "cam": {"s": [1.0, 0.994]}, "post": [{"type": "flicker", "amp": .08, "seed": 3}]},                # L129-138
    {"src": A + "manuscrito.png", "dur": 18, "look": {"stops": [[0, "#2a2822"], [.5, "#5a584d"], [1, "#8a8476"]], "mix": 1},
     "cam": {"s": [1.0, 1.0]}, "post": [{"type": "flicker", "amp": .09, "seed": 5}]},                  # L139-156
]
W = [(0, "por el", True), (2, "mismo", False), (10, "un", True), (20, "premio", False), (28, "millonario", False),
     (38, "Pero", True), (40, "el", False), (44, "mundo", False), (58, "solo", True), (64, "notó", False),
     (76, "uno", True), (78, "de", False), (82, "ellos", False), (86, "Porque", True), (94, "descifrar", False),
     (106, "las", False), (110, "matemáticas", False), (122, "nunca", True), (130, "iba", False), (138, "a", False),
     (142, "ser", True), (144, "del todo", False), (148, "suficiente", False)]
caps = [{"f": f, "w": w, **({"new": True} if n else {})} for f, w, n in W]
edl = {"w": 1920, "h": 1080, "fps": 24, "shots": shots, "captions": caps}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
json.dump(edl, open(os.path.join(HERE, nombre(FMT)), "w"), indent=1, ensure_ascii=False)
print(sum(s["dur"] for s in shots), "cuadros")
