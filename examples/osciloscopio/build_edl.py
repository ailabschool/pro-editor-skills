"""Genera los EDL del ejemplo «osciloscopio con mensaje» (30 fps, 14 s, una sola toma): edl.json (16:9) y edl_916.json (9:16).

  python3 ../../kit/material.py .      -> baja las dos tomas filmadas (el aparato y el librero)
  python3 build_edl.py
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 15 --escala 0.4

Guion propio: el recado de una mamá que avisa por osciloscopio. Punto → casa → colonia de casitas → olla → A CENAR → punto.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, FIN = 30, 420
# ---- esquinas medidas en la toma (640 × 480): frente del aparato y vidrio, en orden ↖ ↗ ↘ ↙
PANEL = [[38, 53], [610, 36], [575, 230], [78, 340]]
VIDRIO = [[94, 106], [328, 96], [319, 250], [103, 289]]

CASA = [[(-.62, .62), (-.62, -.02), (-.82, -.02), (0, -.74), (.34, -.44), (.34, -.66), (.52, -.66), (.52, -.28), (.82, -.02), (.62, -.02), (.62, .62), (.16, .62),
         (.16, .16), (-.16, .16), (-.16, .62), (-.62, .62)]]
OLLA = [[(-.62, -.02), (-.56, .52), (-.40, .66), (.40, .66), (.56, .52), (.62, -.02), (-.62, -.02)], [(-.62, .10), (-.84, .10), (-.84, .28), (-.60, .28)], [(.62, .10), (.84, .10), (.84, .28), (.60, .28)],
        [(-.34, -.18), (-.44, -.34), (-.26, -.50), (-.38, -.72)], [(0, -.18), (-.10, -.34), (.08, -.50), (-.04, -.72)], [(.34, -.18), (.24, -.34), (.42, -.50), (.30, -.72)]]

casa = dict(tipo="trazo", trazos=CASA)
olla = dict(tipo="trazo", trazos=OLLA)
FIGURAS = [
    {"f": 0, "tipo": "punto", "vaga": .34, "luz": 1.5},
    dict(casa, f=24, vel=.62, luz=1.5),                                   # la cabeza caliente recorre la casa, dos vueltas
    dict(casa, f=100, vel=1.5, luz=1.25),
    dict(casa, f=134, vel=15, deforma=.035),                              # ya se sostiene sola… y se le mete ruido
    dict(casa, f=184, vel=15, deforma=.16),
    dict(casa, f=212, vel=1.7, mosaico=[4, 3], baila=.16, luz=2.0),      # la colonia: doce casitas que bailan
    dict(olla, f=280, vel=1.3, luz=1.3),
    dict(olla, f=306, vel=15, deforma=.03),
    {"f": 344, "tipo": "texto", "t": ["A", "CENAR"], "ancho": 1.70, "alto": .62, "vel": 15, "deforma": .012, "luz": 1.15},
    {"f": 402, "tipo": "punto", "vaga": .05, "luz": 1.5},
]
APARATOS = [
    {"in": 9.6, "x": 0, "y": 0, "techo": .05, "cola": .085, "vidrio": .42},
    {"in": 7.6, "x": -.018, "y": .565, "esc": 1.035, "cola": .16, "memoria": .10, "vidrio": .75, "tarde": .03, "mesa": .34, "luz": .78},
]
TOMA = {
    "scene": "os_rack", "dur": FIN, "dur_total": FIN / FPS, "look": "none", "clean": True, "src": "src/aparato.mp4", "panel": PANEL, "vidrio": VIDRIO,
    "aparatos": APARATOS, "figuras": FIGURAS,
    "leds": [[.045, 1.045, "#35ff5a"], [.62, .82, "#5cff3a", 2.2], [.70, .82, "#5cff3a", 2.2], [.86, .665, "#7dff3a", 2.0]],
    "exposicion": 1.35, "derrame": 2.4,
    "cables": [{"p": [[.60, .455], [.64, .74], [.86, .62], [1.10, .98]], "g": .0105}, {"p": [[.93, .40], [.985, .47], [.97, .62], [1.06, .80]], "g": .009}],
    "cuarto": {"src": "src/librero.mp4", "in": .2, "largo": 6.6, "vel": .35, "esc": 1.3, "esc_v": 1.15, "foco": [.40, .45], "foco_v": [.33, .5], "borroso": .0085,
               "lampara": [.86, .16, .34], "lampara_v": [.98, .28, .30], "luz": .62},
    "encuadre": {"x": .60, "y": .515, "ancho": .375, "gira": -.07, "pica": .05, "rz": .4},
    "encuadre_v": {"x": .49, "y": .55, "ancho": .79, "gira": -.07, "pica": .05, "rz": .4},
    "deriva": [[0, 0, 0, 1], [.28, -.012, .012, 1.03], [.52, .015, -.008, 1.07], [.7, .0, .03, 1.05], [1, .01, .0, 1.10]],
    "desenfoques": [{"t": .15, "px": 6, "dura": .4}, {"t": 4.62, "px": 5, "dura": .2}, {"t": 9.5, "px": 6, "dura": .22}],
    "letrero": {"t": ["Así avisaba mi mamá", "que ya estaba la cena"], "size": .043, "pos": [.075, .5], "size_v": .042, "pos_v": [.5, .188]},
}


def main():
    for f, n in (("16:9", "edl.json"), ("9:16", "edl_916.json")):
        e = {"formato": f, "fps": FPS, "finish": {"vignette": .15, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [TOMA]}
        with open(os.path.join(HERE, n), "w", encoding="utf-8") as h:
            json.dump(e, h, ensure_ascii=False, indent=1)
    print("listo:", FIN / FPS, "s")


if __name__ == "__main__":
    main()
