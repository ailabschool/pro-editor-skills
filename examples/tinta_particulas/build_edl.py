#!/usr/bin/env python3
"""Genera edl.json (reconstrucción del reel DdwyJtRKnIk, 18 fps, 323 cuadros = 17.9 s).
   python3 build_edl.py            -> edl.json        (blanco y negro + carmesí, como el original)
   python3 build_edl.py --ailab    -> edl_ailab.json  (naranja #ff7a1a, Montserrat + serif cursiva, CTA final)
   python3 build_edl.py --formato 9:16 [--ailab] -> edl_916.json / edl_ailab_916.json (1080x1920)
Los tiempos son los del original (cuadros a 18 fps): 0–205 y 284–400.
En 9:16 el plugin dibuja cada escena en su lienzo 16:9 y muestra una «vista»: las escenas de foto cubren el cuadro (se ve
la franja x 0.342–0.658 del lienzo; LX() pasa una x del cuadro vertical a x del lienzo) y las de bloque quedan en banda.
Aquí solo se cambia lo que quedaría fuera de esa franja o demasiado grande: F(horizontal, vertical).
"""
import json, sys

AILAB = "--ailab" in sys.argv
V = "--formato" in sys.argv and sys.argv[sys.argv.index("--formato") + 1] == "9:16"
def F(h, v):                       # valor en 16:9 / en 9:16
    return v if V else h
def LX(x):                         # x del cuadro vertical (0–1) -> x del lienzo 16:9 que cubre el cuadro
    return round(0.5 + (x - 0.5) * 0.3164, 4)
def VISTA(**kw):                   # vista de la escena, solo en vertical
    return {"vista": kw} if V else {}
ROJO = "#ff7a1a" if AILAB else "#ae1935"        # garabato de tiza
ROJO_FINO = "#ff7a1a" if AILAB else "#873e4f"   # trazo fino sobre la foto
ACENTO = "#ff7a1a" if AILAB else "#f80007"      # palabra roja
CRUZ = "#ff7a1a" if AILAB else "#c36c60"
SANS_B = "ExtraBold" if AILAB else "sans_b"     # Montserrat en la versión AI Lab School
SANS = "Medium" if AILAB else "sans"
S = "src/"

shots = []

# 1 · cuadros 0–41: foto B/N de grano duro, enjambre en vórtice, trazo fino carmesí, texto gris que se escribe
shots.append({"scene": "tp_enjambre", "dur": 42, "src": S + "cielo.jpg",
              "camara": {"s": [1.0, 1.15], "x": F([0.10, 0.06], [0.02, 0.0]), "y": [0.03, 0.06]},
              "contraste": 1.7, "pivote": 205, "grano": 0.75,
              "enjambre": {"n": 2300, "emisor": [0.495, 0.40], "centro": F([[0.44, 0.30], [0.32, 0.38]], [[LX(0.42), 0.27], [LX(0.36), 0.31]]), "r": F(0.2, 0.085), "giro": 0.085, "cierra": 0.28},
              "garabato": {"tipo": "seis", "estilo": "linea", "color": ROJO_FINO, "grosor": F(0.0065, 0.004), "r": F(0.115, 0.05), "start": 8, "frames": 26,
                           "tiembla_desde": 35, "vueltas": 1.3},
              "textos": [{"text": "le pregunté a la máquina", "x": F(0.52, 0.07), "y": F(0.46, 0.66), "size": 0.105, "font": SANS, "color": "#2b2b2b",
                          "alpha": 0.55, "blur": 0.0025, "start": 24, "cps": 1.5}]})

# 2 · cuadros 42–88: blanco, fantasma punteado, tres brochazos de tinta seca que crecen y revelan un rostro, texto a máquina
shots.append({"scene": "tp_tinta", "dur": 47, "fantasma": S + "cielo.jpg", "revela": S + "rostro_cerca.jpg",
              "revela_mascara": [0.46, 0.58, 0.19, 0.40], "umbral_mancha": 98, "revela_ganancia": 8.0,
              "trazos": [{"pts": [[LX(x), y] for x, y in p], "w": w, "start": a, "frames": n} for p, w, a, n in (
                             ([[0.62, -0.03], [0.30, 0.15], [0.12, 0.40], [0.10, 0.70], [0.18, 1.03]], 0.052, 9, 18),
                             ([[0.98, -0.03], [0.72, 0.12], [0.52, 0.30], [0.42, 0.45], [0.40, 0.58]], 0.05, 6, 20),
                             ([[1.08, 0.06], [0.92, 0.13], [0.82, 0.26]], 0.045, 12, 8))] if V else [
                         {"pts": [[0.50, -0.03], [0.33, 0.12], [0.22, 0.40], [0.20, 0.70], [0.24, 1.03]], "w": 0.09, "start": 9, "frames": 18},
                         {"pts": [[0.69, -0.03], [0.52, 0.10], [0.41, 0.30], [0.37, 0.56], [0.39, 0.80]], "w": 0.085, "start": 6, "frames": 20},
                         {"pts": [[0.86, -0.03], [0.74, 0.06], [0.67, 0.20]], "w": 0.075, "start": 12, "frames": 8}],
              "textos": [{"text": "NO SUPE QUÉ PEDIR", "x": F(0.60, 0.46), "y": F(0.50, 0.70), "size": F(0.043, 0.05), "font": SANS, "start": 9, "cps": 1.0, "cursor": True}]})

# 3 · cuadros 89–134: 4 cuadros de fundido líquido; la foto oscura se derrite hacia una silueta rellena de nubes;
#     texto blanco que ondula y se asienta; negativo en los cuadros 120 y 122
acc = [None] * 46
acc[31] = acc[33] = "invert_pure"
shots.append({"scene": "tp_disolucion", "dur": 46, "a": S + "abadia.jpg", "b": S + "cielo.jpg", "relleno": S + "monje.jpg", "ganancia": 1.0, "contraste": 1.3, "nivel": -40, "fondo_b": 0.75,
              "frames": 24, "px": 150, "tin": {"type": "tp_liquido", "frames": 4, "px": 90}, "accent": acc,
              "textos": [{"text": "la respuesta ya existía", "x": 0.5, "y": 0.5, "size": 0.05, "font": "sans_m" if not AILAB else "SemiBold",
                          "start": 4, "frames": 22}]})

# 4 · cuadros 135–172: bloque collage sobre blanco (un elemento nuevo cada 2–8 cuadros); 171 teñido de rojo, 172 blanco
it = [
    {"t": "txt", "text": "CADA", "font": SANS_B, "size": 0.103, "x": 0.322, "y": 0.395, "start": 0},
    {"t": "txt", "text": "prompt", "font": "script", "size": 0.074, "x": 0.505, "y": 0.385, "rot": 6, "start": 0},
    {"t": "txt", "text": "es un", "font": "serif", "size": 0.040, "x": 0.432, "y": 0.548, "start": 0},
    {"t": "txt", "text": "ECO", "font": SANS_B, "size": 0.103, "x": 0.522, "y": 0.523, "start": 0},
    {"t": "img", "src": S + "ventana.jpg", "x": 0.395, "y": 0.612, "w": 0.100, "h": 0.095, "start": 2},
    {"t": "linea", "de": [0.02, 0.44], "a": [0.30, 0.425], "frames": 7, "start": 2},
    {"t": "img", "src": S + "monje.jpg", "x": 0.350, "y": 0.325, "w": 0.100, "h": 0.088, "start": 9},
    {"t": "linea", "de": [0.42, 0.43], "a": [0.86, 0.47], "frames": 9, "start": 9},
    {"t": "txt", "text": "de un", "font": "mano", "size": 0.030, "x": 0.575, "y": 0.632, "start": 11},
    {"t": "txt", "text": "ECO", "font": SANS_B, "size": 0.103, "x": 0.522, "y": 0.658, "start": 14},
    {"t": "img", "src": S + "mar.jpg", "x": 0.690, "y": 0.490, "w": 0.105, "h": 0.100, "start": 14, "sesgo": 3},
    {"t": "img", "src": S + "rostro.jpg", "x": 0.185, "y": 0.485, "w": 0.105, "h": 0.100, "start": 22},
    {"t": "linea", "de": [0.90, 0.80], "a": [0.60, 0.78], "frames": 6, "start": 24},
    {"t": "txt", "text": "de un", "font": "mano", "size": 0.030, "x": 0.575, "y": 0.767, "start": 30},
    {"t": "linea", "de": [0.10, 0.60], "a": [0.26, 0.62], "frames": 5, "start": 33},
    {"t": "txt", "text": "ECO", "font": SANS_B, "size": 0.103, "x": 0.522, "y": 0.793, "start": 35},
]
shots.append({"scene": "tp_collage", "dur": 38, "items": it, "bloque": {"s": [1.0, 1.05], "cx": 0.5, "cy": 0.6, "x": F([0.075, 0.0], [0.03, 0.0])},
              **VISTA(a=0.72, cx=0.535),
              "acento": ACENTO, "tinta_color": ROJO, "tinta_out": True,
              "encima": [{"text": "TUYO", "font": SANS, "size": 0.105, "x": 0.635, "y": 0.60, "rot": 12, "start": 35}]})

# 5 · cuadros 173–174: golpe rojo (pintura teñida), 2 cuadros
stops = [[0, "#1a0508"], [0.5, ROJO], [1, "#ffb0a8"]] if not AILAB else [[0, "#1a0a02"], [0.5, "#ff7a1a"], [1, "#ffd9b8"]]
shots.append({"src": S + "abadia.jpg", "dur": 2, "look": {"stops": stops}, "cam": {"s": [1.3, 1.32]}})

# 6 · cuadros 175–180: papeles arrugados (1 + 1 + 2 + 2 cuadros), negro / blanco / negro / negro
h1 = [{"src": S + "ventana.jpg", "x": 0.60, "y": 0.63, "w": 0.15, "rot": 3}, {"src": S + "rostro.jpg", "x": 0.70, "y": 0.70, "w": 0.19, "rot": -2}]
PV = VISTA(cx=0.62)
shots.append({"scene": "tp_papel", "dur": 1, "fondo": "#000000", "hojas": h1, "seed": 1, **PV,
              "rejilla": {"text": "ECO", "x": 0.66, "y": 0.02, "cols": 3, "rows": 5, "size": 0.085, "color": ACENTO, "font": SANS}})
shots.append({"scene": "tp_papel", "dur": 1, "fondo": "#fdf9fc", "hojas": h1, "seed": 1, **PV})
shots.append({"scene": "tp_papel", "dur": 2, "fondo": "#000000", "seed": 2, **VISTA(cx=0.53),
              "hojas": [{"src": S + "monje.jpg", "x": 0.49, "y": 0.52, "w": 0.24, "rot": -1}, {"src": S + "rostro.jpg", "x": 0.61, "y": 0.66, "w": 0.085, "rot": 8}]})
shots.append({"scene": "tp_papel", "dur": 2, "fondo": "#000000", "seed": 3, **VISTA(cx=0.49),
              "hojas": [{"src": S + "mar.jpg", "x": 0.385, "y": 0.50, "w": 0.21, "rot": -3}, {"src": S + "ventana.jpg", "x": 0.585, "y": 0.40, "w": 0.15, "rot": 5},
                        {"src": S + "abadia.jpg", "x": 0.52, "y": 0.72, "w": 0.19, "rot": 2}, {"src": S + "rostro.jpg", "x": 0.49, "y": 0.50, "w": 0.125, "rot": 0, "margen": 0.05}]})

# 7 · cuadros 181–197: negro; garabato de tiza que se dibuja solo en 17 cuadros
shots.append({"scene": "tp_garabato", "dur": 17, "color": "#000000", **VISTA(cx=0.56),
              "garabato": {"tipo": "lazo", "color": ROJO, "cx": 0.56, "cy": 0.62, "r": 0.22, "grosor": 0.03, "frames": 17, "vueltas": 2.0, "n": 520}})

# 8 · cuadros 198–205: cuatro golpes de 2 cuadros, cada foto con una espiral de tiza encima
for j, (src, bn) in enumerate([("ventana.jpg", True), ("abadia.jpg", True), ("rostro.jpg", True), ("monje.jpg", False)]):
    shots.append({"scene": "tp_garabato", "dur": 2, "src": S + src, "bn": bn, "grano": 0.3,
                  "garabato": {"tipo": "espiral", "color": ROJO, "cx": 0.5 + F(0.04, 0.012) * (j - 1.5), "cy": 0.45, "r": F(0.26, 0.105), "grosor": F(0.032, 0.02), "frames": 1,
                               "vueltas": 2.6, "rot": 200 + 70 * j, "seed": j, "n": 520}})

# 9 · cuadros 284–313 del original: forma roja recortada que tiembla detrás del sujeto + texto serif a máquina
shots.append({"scene": "tp_cruz", "dur": 30, "src": S + "ventana.jpg", "zoom": [1.0, 1.05],
              "cruz": {"cx": 0.50, "cy": 0.30, "w": 0.21, "h": 0.50, "barra": 0.058, "color": CRUZ},
              "frente": [0.485, 0.80, 0.085, 0.36],
              "textos": [{"text": "nadie", "x": 0.085, "y": 0.50, "size": 0.034, "font": "serif", "color": "#ffffff", "start": 0, "cps": 0.8},
                         {"text": "nace sabiendo", "x": 0.74, "y": 0.50, "size": 0.034, "font": "serif", "color": "#ffffff", "start": 5, "cps": 0.8}]})

# 10 · cuadros 314–400: frase serif gigante con tira de miniaturas → se dobla → anillo que gira → jirones → puntos
shots.append({"scene": "tp_texto_curvo", "dur": 87, "text": "aprender es volver a empezar", "font": "serif", "size": 0.40, "y": [0.70, 0.5],
              "minis": [S + "cielo.jpg", S + "mar.jpg", S + "rostro.jpg", S + "monje.jpg"],
              "cps": 0.5, "dobla": [18, 56], "gira_desde": 52, "giro": 13, "onda_desde": 73, "fin": [81, 85], "radio": 0.47})

if AILAB:   # cierre: comentar y seguir (mismo bloque collage, naranja)
    cta = [
        {"t": "txt", "text": "COMENTA", "font": SANS_B, "size": 0.105, "x": 0.27, "y": 0.33, "start": 0},
        {"t": "txt", "text": "“eco”", "font": "serif_i", "size": 0.105, "x": 0.59, "y": 0.325, "color": "acento", "start": 4},
        {"t": "txt", "text": "y te mando la guía", "font": "serif_i", "size": 0.044, "x": 0.275, "y": 0.475, "start": 9},
        {"t": "img", "src": S + "cielo.jpg", "x": 0.60, "y": 0.50, "w": 0.105, "h": 0.10, "start": 9, "sesgo": 3, "bn": True},
        {"t": "txt", "text": "SÍGUENOS", "font": SANS_B, "size": 0.105, "x": 0.27, "y": 0.55, "start": 16},
        {"t": "txt", "text": "@ailabschool", "font": "Medium", "size": 0.036, "x": 0.275, "y": 0.70, "start": 22},
        {"t": "linea", "de": [0.05, 0.80], "a": [0.50, 0.77], "frames": 8, "start": 16, "color": "#ff7a1a"},
    ]
    shots.append({"scene": "tp_collage", "dur": 54, "items": cta, "bloque": {"s": [1.0, 1.04], "cx": 0.5, "cy": 0.5}, "acento": ACENTO,
                  **VISTA(a=0.66, cx=0.51)})

edl = {"w": F(1920, 1080), "h": F(1080, 1920), "fps": 18,
       "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
       "shots": shots}
out = ("edl_ailab" if AILAB else "edl") + F("", "_916") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros")
