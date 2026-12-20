"""Reconstrucción de los primeros 7.75 s (186 cuadros) del reel DfTSYM_NBV7 con material CC0/PD (ver CREDITS.md).
Técnica 1: ráfaga de match cuts por cara + texto serif fijo a ambos lados (cuadros 5–42).
Técnica 2: ráfaga de tarjetas que se acomodan sobre la cabeza parlante (43–123) y collage sobre negro (124–185).
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json out.mp4   (o --still 30 s.png)
      python3 build_edl.py --formato 16:9   -> edl_169.json (1920x1080): tarjeta de la cara más chica con el texto a los
      lados, pila repartida a lo ancho con "auto" y collage negro recompuesto en horizontal (ver HZ más abajo).
"""
import json, os, sys, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["9:16", "16:9"], default="9:16")
_ap.add_argument("--auto", action="store_true")
HZ = _ap.parse_args().formato == "16:9"
HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = "src/cabeza_sound_tests.mp4"
RETR = sorted(f"src/{f}" for f in os.listdir(os.path.join(HERE, "src")) if f.startswith("retrato_"))
TA = sorted(f"src/{f}" for f in os.listdir(os.path.join(HERE, "src")) if f.startswith("tarjeta_a"))
TB = sorted(f"src/{f}" for f in os.listdir(os.path.join(HERE, "src")) if f.startswith("tarjeta_b"))
TURNER = "src/pintura_incendio_cma122351.jpg"
LOOK_CABEZA = {"stops": [[0, "#15110e"], [0.5, "#8a7d6c"], [1, "#efe7da"]], "mix": 1, "gamma": 1.0}

# ---- técnica 1: duración de cada imagen (cuadros) medida en el reel (5–42) y cuadros fantasma 50/50
ORDEN = [5, 1, 7, 8, 3, 4, 11, 6, 9, 13, 0, 12, 2, 10, 14]   # alterna claras y oscuras: cada corte debe "saltar"
DURS = [3, 2, 3, 2, 3, 2, 3, 2, 2, 3, 2, 3, 2, 1, 5]
FANTASMA = [2, 7, 12, 17, 22, 28, 29, 32, 33, 34]
# palabras: (texto, cuadro absoluto, columna 0=izq/1=der, línea) — entran en seco, posiciones fijas
PALABRAS = [("Con", 0, 0, 0), ("IA", 5, 1, 0), ("puedes", 14, 0, 1), ("ser", 23, 1, 1), ("mil", 25, 0, 2), ("personas", 32, 1, 2)]

# ---- técnica 2a: pila sobre la cabeza parlante. Rectángulos medidos cuadro a cuadro (x, y, w, h en fracción),
# una tarjeta nueva cada 2 cuadros (12/s), corte seco, sin borde ni sombra; 8 chicas y luego 8 grandes que las tapan.
PILA = [(0, .000, .520, .245, .195), (2, .063, .697, .274, .205), (4, .281, .535, .259, .188), (6, .296, .829, .272, .171),
        (8, .424, .615, .244, .236), (10, .659, .524, .230, .170), (12, .722, .624, .278, .188), (14, .609, .760, .272, .194),
        (16, .024, .752, .346, .248), (18, .094, .539, .296, .249), (20, .374, .751, .339, .249), (22, .456, .501, .326, .276),
        (24, .657, .678, .343, .299), (26, .581, .499, .419, .281), (28, .322, .683, .356, .298), (30, .000, .507, .456, .245)]
# ---- técnica 2b: collage sobre negro = 6 recortes de UNA pintura; z = orden de capas (las de f=2 entran DETRÁS)
NEGRO = [  # f, x, y, w, h, z, recorte [cx, cy, zoom]
    (0, .324, .395, .352, .225, 3, [.50, .42, 2.0]),
    (1, .620, .592, .307, .141, 4, [.62, .78, 3.2]),
    (2, .096, .266, .300, .215, 1, [.22, .62, 2.6]),
    (2, .126, .705, .717, .215, 0, [.45, .60, 1.25]),
    (4, .180, .180, .663, .120, 5, [.50, .28, 1.5]),
    (4, .644, .026, .258, .182, 6, [.70, .40, 3.6]),
]
# palabras del collage negro: entran a los cuadros medidos 0, 5, 14, 25, 33, 39, 46 (≈3 palabras/s), espacio ancho
PARRAFO = [[("Porque", 0), ("querer", 5), ("aprender", 14)],
           [("todo", 25), ("a la vez", 29), ("también", 33)],
           [("puede", 39), ("frenarte", 46)]]

FIN_CABEZA = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}   # la cabeza va limpia, sin grano
shots = [
    {"src": HEAD, "dur": 5, "in": 0.4, "finish": FIN_CABEZA, "cam": {"s": [1.2, 1.2], "x": [-0.098, -0.098], "y": [-0.098, -0.098]}, "look": LOOK_CABEZA},
    {"scene": "tc_rafaga_caras", "dur": 38, "imgs": [RETR[n] for n in ORDEN], "durs": DURS, "fantasma": FANTASMA,
     "looks": [None, "bw", None, None, None, None, "bw"],   # en el reel las imágenes 2 y 7 son fotos en blanco y negro
     "ojos": [0.5, 0.30] if HZ else [0.49, 0.288], "alto_cara": 0.155, "enderezar": 0.0, "fondo": {"giro": 20, "zoom": 0.12},
     "fondo_inicial": {"src": HEAD, "in": 0.6}, "grano": 0.05, "nitidez": 0.6, "look": "none",
     "ventana": {"ancho": 0.82, "arriba": 0.16, "abajo": 0.48}},
    {"src": HEAD, "dur": 81, "in": 1.8, "finish": FIN_CABEZA, "cam": {"s": [1.0, 1.0]}, "look": LOOK_CABEZA,
     "gfx": [{"type": "tc_tarjetas", "start": 0, "tarjetas": [
         {"src": (TA + TB)[n], "f": f, "x": x, "y": y, "w": w, "h": h, "z": n, "look": "bw" if n < 8 else None}
         for n, (f, x, y, w, h) in enumerate(PILA)]}]},
    {"src": "black", "dur": 62, "look": "none",
     "gfx": [{"type": "tc_tarjetas", "start": 0, "tarjetas": [
         {"src": TURNER, "f": f, "x": x, "y": y, "w": w, "h": h, "z": z, "recorte": rc} for (f, x, y, w, h, z, rc) in NEGRO]},
             {"type": "tc_palabras", "modo": "parrafo", "start": 0, "lineas": PARRAFO, "x": 0.12, "y0": 0.648,
              "paso": 0.037, "size": 0.036, "espacio": 0.40, "over_finish": True}]},
]
if HZ:
    # pila: 20 tarjetas verticales repartidas en la franja de abajo, sin tapar la cara (fracciones del cuadro 16:9)
    shots[2]["gfx"] = [{"type": "tc_tarjetas", "start": 0, "auto": {
        "srcs": TA + TB, "n": 20, "cada": 2, "inicio": 0, "zona": [0.0, 0.46, 1.0, 1.0], "evitar": [0.36, 0.0, 0.64, 0.56],
        "tam": [[0.125, 0.30], [0.19, 0.44]], "fases": 2, "semilla": 7, "looks": ["bw"] * 8}}]
    # collage negro: los mismos 6 recortes y el mismo orden, acomodados a lo ancho; el párrafo va en el hueco de la izquierda
    NEGRO_H = [(.40, .30, .20, .40), (.62, .58, .17, .25), (.16, .10, .17, .38), (.22, .72, .40, .25), (.30, .08, .37, .21), (.72, .06, .145, .32)]
    g_ = shots[3]["gfx"]
    g_[0]["base"] = "cuadro"
    for c, (x, y, w, h) in zip(g_[0]["tarjetas"], NEGRO_H):
        c.update(x=x, y=y, w=w, h=h)
    g_[1].update(x=0.07, y0=0.555)
elif "--auto" in sys.argv:   # variante: el plugin reparte solo las 16 tarjetas (sin tapar la cara) con el mismo ritmo
    shots[2]["gfx"] = [{"type": "tc_tarjetas", "start": 0, "auto": {
        "srcs": TA + TB, "n": 16, "cada": 2, "inicio": 0, "zona": [0.0, 0.5, 1.0, 1.0], "evitar": [0.40, 0.12, 0.82, 0.50],
        "tam": [[0.26, 0.19], [0.37, 0.27]], "fases": 2, "semilla": 7, "looks": ["bw"] * 8}}]
gfx = [
    {"type": "tc_palabras", "modo": "columnas", "start": 0, "dur": 39, "over_finish": True,
     "palabras": [{"w": w, "f": f, "col": c, "lin": l} for (w, f, c, l) in PALABRAS],
     "x_izq": 0.215 if HZ else 0.124, "x_der": 0.785 if HZ else 0.870, "y0": 0.47 if HZ else 0.480, "paso": 0.0585, "size": 0.064},
    {"type": "tc_subtitulo", "start": 39, "dur": 85, "over_finish": True, "x": 0.2 if HZ else 0.26, "y0": 0.30 if HZ else 0.418, "paso": 0.03 if HZ else 0.0234, "size": 0.03 if HZ else 0.023,
     "frases": [{"t": "y aprender cosas que\nnunca imaginaste", "f": 0, "hasta": 35},
                {"t": "sin empezar de cero", "f": 35, "hasta": 55},
                {"t": "aunque hoy no sepas\nnada de código", "f": 55}]},
]
OUT = "edl_169.json" if HZ else "edl.json"
edl = {"w": 1920 if HZ else 1080, "h": 1080 if HZ else 1920, "fps": 24,
       "finish": {"vignette": 0, "grain": 0.03, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
       "shots": shots, "captions": [], "gfx": gfx}
json.dump(edl, open(os.path.join(HERE, OUT), "w"), ensure_ascii=False, indent=1)
print(OUT + ":", sum(s["dur"] for s in shots), "cuadros")
