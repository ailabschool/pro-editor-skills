"""EDL de paridad del grupo f_match_cuts: tramo 45.958-60.375 s del original (cuadros 1103-1448, 346 f).
Cuadro local 0 = cuadro 1103 del original. Duraciones = las del original en cuadros (SINTESIS.md, sec. 3)."""
import json, os

S = "/home/claude/demo/src/"
def V(n): return S + f"clip_{n}.mp4"

shots = []
def shot(**k):
    shots.append(k); return k

# 0  (45.958) último cuadro de las manos, en negativo (negativo a caballo del corte, 1 f saliente)
shot(src=V("09_computers"), dur=1, **{"in": 3.0}, look="teal", cam={"s": [1.1, 1.1]}, fx={"invert": True})
# 1  (46.000) brazos robóticos de fábrica, 10 f, 1 f negativo entrante
shot(src=V("05_factory"), dur=10, **{"in": 2.0}, look={"stops": [[0, "#000d1b"], [.45, "#08516e"], [.8, "#337388"], [1, "#b8d0d4"]], "mix": .95},
     cam={"s": [1.08, 1.09]}, fx={"inv_head": 1, "dof": {"strength": .8}, "gain": [1.45, 1.45]})
# 11 (46.417) skyline nocturno con bokeh, 17 f, deriva; 1 f negativo saliente
shot(src=V("04_city_night"), dur=17, **{"in": 1.0}, look={"stops": [[0, "#00060e"], [.5, "#020b16"], [.85, "#1a4b60"], [1, "#9ac8d8"]], "mix": 1},
     cam={"s": [1.12, 1.14], "x": [.01, -.01]}, fx={"inv_tail": 1})
# 28 (47.125) chip en dedos a 12 fps, 21 f; 4 f negativo entrante; rejilla 8x4 entra en los últimos 5 f (47.792)
shot(scene="fm_chip_hand", dur=21, hold=2, post=[{"type": "fm_inv", "end": 4}], tout={"type": "tiles_in", "frames": 5})
# 49 (48.000) pantalla partida, 19 f; la rejilla sale aquí (5 f)
shot(scene="fm_split", dur=19, tin={"type": "tiles", "mode": "cream", "frames": 5, "color": "#bbb9b3", "open0": .3},
     a={"src": V("06_office"), "in": 4.0, "cam": {"s": [1.5, 1.5], "x": [.05, .05]}, "look": "night"},
     b={"src": V("09_computers"), "in": 6.0, "cam": {"s": [1.4, 1.4]}, "look": "teal"})
# 68 (48.792) billete que gira con desenfoque extremo, 21 f
shot(scene="fm_spin_bill", dur=21)
# 89 (49.667) billetes contándose a 12 fps con parpadeo de duotono, 32 f
shot(scene="fm_bills_count", dur=32, hold=2)
# 121 (51.000) maniquí, 18 f, punch-in +13 % en el f 11
shot(scene="fm_mannequin", dur=18, punch=11)
# 139 (51.750) robot naranja, 11 f (título entra en el corte)
shot(scene="fm_robot", dur=11, tone="orange")
# 150 (52.208) robot cian con banda de luz, 9 f (el título sigue)
shot(scene="fm_robot", dur=9, tone="cyan")
# 159 (52.583) entrevista abierta, 25 f
shot(src=V("06_office"), dur=25, **{"in": 8.0}, look={"stops": [[0, "#040509"], [.4, "#06131a"], [.75, "#845f44"], [1, "#d8b090"]], "mix": .85},
     cam={"s": [1.05, 1.05]})
# 184 (53.625) misma entrevista cerrada (~1.9x), 1.029 en 11 f; rejilla entra a los 13 f (54.167)
shot(src=V("06_office"), dur=19, **{"in": 9.04}, look={"stops": [[0, "#040509"], [.4, "#05131a"], [.75, "#9b725e"], [1, "#e0b898"]], "mix": .85},
     cam={"s": [1.9, 1.955], "ease": "out"}, tout={"type": "tiles_in", "frames": 6})
# 203 (54.417) dos personas frente a acuario, 4:3 con barras negras, 16 f; la rejilla sale aquí
shot(src=V("10_ocean"), dur=16, **{"in": 3.0}, look={"stops": [[0, "#010002"], [.45, "#001423"], [.8, "#0a3544"], [1, "#6a9aa8"]], "mix": 1},
     cam={"s": [1.0, 1.0]}, window={"ar": 1.31, "h": 1.0, "feather": 0},
     tin={"type": "tiles", "mode": "cream", "frames": 5, "color": "#bbb9b3", "open0": .3})
# 219 (55.083) sala de conciertos 4:3, 8 f
shot(src=V("11_crowd"), dur=8, **{"in": 2.0}, look={"stops": [[0, "#04060a"], [.45, "#2c211d"], [.8, "#9d7f5f"], [1, "#f0d8b0"]], "mix": .9},
     cam={"s": [1.0, 1.0]}, window={"ar": 1.31, "h": 1.0, "feather": 0})
# 227 (55.417) tabla cepillada con virutas (cámara lenta), 22 f
shot(src=V("07_printing"), dur=22, **{"in": 2.0}, speed=.5, look={"stops": [[0, "#0d1216"], [.45, "#3a3a34"], [.75, "#6f5c4a"], [1, "#d8c8a8"]], "mix": .9},
     cam={"s": [1.15, 1.15]}, fx={"dof": {"strength": 1.0, "focus": .55}})
# 249 (56.333) OCULAR: 12 imágenes circulares de 1 f + luna 10 f (6 quieta + 4 baja y se apaga)
shot(scene="fm_ocular", dur=22)
# 271 (57.250) cielo teal con luna creciente, 16 f; entra con el barrido del borde del ocular (2 f)
shot(scene="fm_moonsky", dur=16, tin={"type": "fm_edge_sweep", "frames": 1})
# 287 (57.917) blanco 1 f
shot(src="black", color="#fcfcfd", dur=1, accent=["white"])
# 288 (57.958) oficinas de noche que se encogen a tarjeta, 18 f; 1 f negativo del entrante (subtítulo incluido)
shot(scene="fm_card", content="plate", src=V("04_city_night"), **{"in": 6.0}, dur=18, shrink_at=10, smear=[[4, 8], [15, 18]],
     cam={"s": [1.25, 1.25]}, look={"stops": [[0, "#010000"], [.5, "#3a2a20"], [.8, "#846c59"], [1, "#e8b080"]], "mix": 1}, accent=["invert"])
# 306 (58.708) chip cuadrado dentro de la tarjeta, 5 f
shot(scene="fm_card", content="chip", dur=5)
# 311 (58.917) remolino de 2 f
shot(scene="fm_swirl", dur=2)
# 313 (59.000) nubes de tormenta con sol y HUD, 9 f
shot(scene="fm_clouds_sun", src=V("03_clouds"), **{"in": 2.0}, dur=9, cam={"s": [1.1, 1.12], "x": [0, -.01]})
# 322 (59.375) barras verdes + auto, 7 f
shot(scene="fm_bars3d", plane="a", dur=7)
# 329 (59.667) barras verdes detrás de azotea, 17 f
shot(scene="fm_bars3d", plane="b", dur=17)

# ---------------------------------------------------------------- subtítulo (cuadros locales = original - 1103)
def C(f, w, new=False):
    d = {"f": f, "w": w}
    if new: d["new"] = True
    return d
caps = [C(0, "la", True), C(0, "tecnología"), C(14, "deja"),
        C(24, "de", True), C(29, "ser"), C(32, "ventaja"),
        C(49, "Dos", True), C(55, "empresas"), C(68, "gastando"),
        C(80, "cientos", True), C(93, "de"), C(98, "miles"),
        C(109, "de", True), C(113, "millones"),
        C(123, "para", True), C(129, "construir"),
        {"f": 139, "clear": True},
        C(159, "Y", True), C(164, "una"), C(168, "de"), C(169, "ellas"),
        C(176, "ya", True), C(185, "sabe"), C(194, "que"),
        C(197, "lo", True), C(201, "más"), C(209, "valioso"), C(220, "que"),
        C(226, "van", True), C(232, "a"), C(239, "construir"),
        C(248, "no", True), C(251, "es"), C(254, "el"), C(257, "modelo"),
        C(267, "Es", True), C(270, "la"), C(275, "historia"),
        C(289, "Y", True), C(291, "casi"), C(297, "todas"),
        C(307, "en", True), C(312, "tecnología"), C(319, "y"), C(322, "finanzas")]

edl = {"w": 1920, "h": 1080, "fps": 24,
       "finish": {"vignette": .5, "grain": .035, "bloom": .25, "soft": .5, "ca": .0022, "cap": .84},
       "caption_style": {"size": .064, "weight": "Medium", "color": "#ffffff", "tracking": -0.02, "shadow": 0, "x": .5, "y": .505},
       "shots": shots, "captions": caps,
       # título grande de 1 palabra: entra en el corte del robot naranja (139), cruza el corte (150) y sale en el siguiente (159)
       "gfx": [{"type": "fm_bigword", "text": "inteligencia", "start": 139, "dur": 20}]}
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), nombre(FMT))
json.dump(edl, open(out, "w"), indent=1, ensure_ascii=False)
print(out, sum(s["dur"] for s in shots), "cuadros")
