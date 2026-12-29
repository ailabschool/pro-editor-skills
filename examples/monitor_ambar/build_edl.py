"""Genera los EDL del ejemplo «monitor de fósforo ámbar» a puro código (escena fo_monitor, 24 cuadros/s): 16:9, 9:16 y 4:3.

  python3 dibujos.py            (solo si quieres volver a dibujar las figuras de src/)
  python3 build_edl.py          -> edl.json (16:9), edl_916.json y edl_43.json
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4

No usa video: las figuras son dibujos hechos por código (`dibujos.py`) y todo lo demás (letra, barras, monitor, óptica)
lo genera la escena. Posiciones en fracción de la pantalla del monitor (0 a 1); `alto` es el alto de la figura respecto
al alto de la pantalla. La clave `v` cambia valores solo en vertical.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, FIN = 24, 600

TEXTOS = [
    # título tecleado junto al emblema
    {"f": 0, "fin": 96, "t": ["AI LAB", "'27"], "tam": "g", "sep": 8, "x": .07, "y": .3, "sale": "disuelve",
     "v": {"y": .1, "x": .08}},
    {"f": 102, "fin": 198, "t": ["PRODUCIDO SIN", "CÁMARA"], "tam": "c", "x": .05, "y": .07, "sale": "disuelve"},
    {"f": 214, "fin": 300, "t": ["HECHO", "CON", "PURO", "CÓDIGO"], "tam": "g", "x": .54, "y": .2,
     "v": {"x": .08, "y": .08}},
    {"f": 430, "fin": 500, "t": ["PARA", "CONTAR", "IDEAS"], "tam": "c", "x": .95, "y": .07, "alinea": "d", "cpc": 1.0},
    {"f": 508, "fin": 556, "t": ["UNA REJILLA DE 200 POR 132,", "UN COLOR Y PACIENCIA"], "tam": "c", "x": .05, "y": .06,
     "v": {"t": ["UNA REJILLA DE", "200 POR 132,", "UN SOLO COLOR"]}},
]

FIGURAS = [
    # 1. emblema que aparece barrido a chispazos, con el título a su izquierda
    {"src": "src/emblema.png", "f": 8, "fin": 96, "x": .72, "y": .52, "alto": .84, "entra": "chispas", "n_entra": 7,
     "v": {"x": .5, "y": .62, "alto": .4}},
    # 2. ciudad en puro contorno que sube y vuelve a bajar
    {"src": "src/ciudad.png", "modo": "contorno", "f": 96, "fin": 200, "x": .5, "y": .66, "alto": .7,
     "entra": "sube", "n_entra": 15, "sale": "baja", "n_sale": 10, "late": 0, "v": {"alto": .3, "y": .6}},
    # 3. máquina que alterna dos poses, a la izquierda; el texto grande se teclea a la derecha
    {"src": "src/maquina_a.png", "poses": ["src/maquina_a.png", "src/maquina_b.png"], "cada": 13, "f": 200, "fin": 300,
     "x": .27, "y": .6, "alto": .74, "entra": "chispas", "n_entra": 6, "v": {"x": .5, "y": .78, "alto": .32}},
    # 4. después del destello: rostro muy de cerca, con acercamiento lento
    {"src": "src/rostro.png", "f": 318, "fin": 400, "mov": [[318, .5, .58, 1.25], [400, .5, .6, 1.5]], "suave": "lin",
     "v": {"mov": [[318, .5, .5, .56], [400, .5, .5, .66]]}},
    # 5. lámina de proporciones en líneas: aparece girada, se endereza y la cámara se acerca y la manda a la izquierda
    {"src": "src/proporcion.png", "modo": "lineas", "f": 400, "fin": 500, "entra": "chispas", "n_entra": 5, "flota": .004,
     "mov": [[402, .56, .5, .86, 22], [413, .5, .5, .86, 0], [420, .5, .5, .86, 0], [446, .16, .78, 2.0, 0]],
     "v": {"mov": [[402, .5, .5, .5, 22], [413, .5, .5, .5, 0], [420, .5, .5, .5, 0], [446, .22, .7, 1.05, 0]]}},
    # 6. busto que sube con peso para cerrar
    {"src": "src/busto.png", "f": 500, "fin": 562, "x": .5, "y": .6, "alto": .86, "entra": "sube", "n_entra": 18,
     "v": {"alto": .5, "y": .58}},
]

ADORNOS = [
    {"tipo": "anillos", "f": 14, "fin": 96, "x": .72, "y": .54, "r": .12, "v": {"x": .5, "y": .64, "r": .06}},
    {"tipo": "arcos", "f": 330, "fin": 398, "x": .5, "y": 1.0, "r": .98, "v": {"r": .5, "y": .8}},
    {"tipo": "mira", "f": 450, "fin": 500, "x": .44, "y": .8, "mov": [[450, .44, .8], [500, .3, .8]]},
]

plano = {"scene": "fo_monitor", "dur": FIN, "textos": TEXTOS, "figuras": FIGURAS, "adornos": ADORNOS,
         "fallas": [[197, 3], [397, 3]], "destellos": [[300, 20, 6], [556, 6, 0]], "apaga": 562, "n_apaga": 26, "apaga_en": [.5, .5],
         "camara": [1.0, 1.04], "look": "none"}
for nombre, formato in (("edl.json", "16:9"), ("edl_916.json", "9:16"), ("edl_43.json", "4:3")):
    edl = {"formato": formato, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [plano]}
    json.dump(edl, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, separators=(",", ":"))
    print(nombre, FIN / FPS, "s")
