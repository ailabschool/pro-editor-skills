"""Genera los EDL del ejemplo «monitor de fósforo ámbar» (escena fo_cine, 24 cuadros/s): 16:9, 9:16 y 4:3.

  python3 build_edl.py          -> edl.json (16:9), edl_916.json y edl_43.json
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 16 --escala 0.4

«Cinco verbos»: la pantalla llena el cuadro. Enciende, muestra cinco tarjetas (una figura filmada, una palabra grande y
un rótulo tecleado) y se queda con la última palabra quemada en el fósforo. Posiciones de 0 a 1 dentro de la pantalla;
la clave `v` cambia valores solo en vertical. La cámara nunca se sale del vidrio: `dist` chica = macro.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, FIN = 24, 664


def rot(n, extra):
    return [{"t": "%02d / 05" % n, "x": .08, "y": .11, "f": 10, "v": {"y": .08, "x": .09}},
            {"t": extra, "x": .08, "y": .86, "f": 26, "v": {"y": .9, "x": .09}}]


def pal(t, x, y, alto, f, **k):
    v = {"x": .09, "y": .74, "alto": alto * .5, "alinea": "i"}
    return dict({"t": t, "x": x, "y": y, "alto": alto, "f": f, "v": v}, **k)


FV = {"x": .5, "y": .42, "alto": .6}                           # en vertical la figura va arriba y la palabra abajo

TARJETAS = [
    {"f": 22, "entra": "enciende", "n_entra": 16,
     "figura": {"src": "src/retrato_13.mp4", "mate": "src/retrato_13_matte.mp4", "x": .68, "y": .56, "alto": 1.2, "deriva": [-.02, 0, .05], "v": FV},
     "palabras": [pal("DUDAR", .08, .58, .2, 34)], "rotulos": rot(1, "ARCHIVO 1948")},
    {"f": 150, "entra": "barrido", "n_entra": 24,
     "figura": {"src": "src/espacio_02.mp4", "x": .32, "y": .5, "alto": 1.3, "gamma": .8, "deriva": [.02, 0, .05], "v": dict(FV, alto=.56)},
     "palabras": [pal("MIRAR", .92, .6, .2, 30, alinea="d")], "rotulos": rot(2, "ORBITA BAJA")},
    {"f": 262, "entra": "rueda", "n_entra": 15,
     "figura": {"src": "src/retrato_09.mp4", "mate": "src/retrato_09_matte.mp4", "x": .68, "y": .58, "alto": 1.16, "deriva": [-.02, 0, .05], "v": FV},
     "palabras": [pal("ESCUCHAR", .08, .62, .16, 22)], "rotulos": rot(3, "ARCHIVO 1947")},
    {"f": 372, "entra": "barrido", "n_entra": 20,
     "figura": {"src": "src/deporte_03.mp4", "in": 1.6, "x": .58, "y": .5, "alto": 1.4, "gamma": 1.2, "deriva": [0, 0, .12], "v": dict(FV, alto=.46, y=.4, ovalo=[.5, .5, .5, .52, .5])},
     "palabras": [pal("LANZARSE", .08, .64, .16, 24)], "rotulos": rot(4, "BAJO EL AGUA")},
    {"f": 468, "entra": "rueda", "n_entra": 15,
     "figura": {"src": "src/calle_noche_02.mp4", "x": .5, "y": .46, "alto": 1.3, "nitidez": 1.6, "gamma": 1.3, "deriva": [0, 0, .08], "v": dict(FV, alto=.5, ovalo=[.5, .5, .52, .54, .5])},
     "palabras": [pal("UBICARSE", .92, .62, .16, 22, alinea="d")], "rotulos": rot(5, "CIUDAD DE NOCHE")},
    {"f": 556, "entra": "barrido", "n_entra": 18,
     "palabras": [{"t": "APRENDER", "x": .1, "y": .3, "alto": .24, "f": 14, "n_entra": 16, "v": {"x": .09, "y": .4, "alto": .085}}],
     "rotulos": [{"t": "AI LAB SCHOOL", "x": .1, "y": .64, "f": 34, "escala": 2, "v": {"x": .09, "y": .53, "escala": 1}},
                 {"t": "CINCO VERBOS, UNA MAQUINA", "x": .1, "y": .78, "f": 52, "v": {"t": ["CINCO VERBOS,", "UNA MAQUINA"], "x": .09, "y": .58}}]},
]
for a, b in zip(TARJETAS, TARJETAS[1:]):
    a["fin"] = b["f"]
TARJETAS[-1]["fin"] = FIN

# de → a: la cámara nunca está quieta y nunca enseña la orilla. `apertura` abre el foco selectivo; `foco` desenfoca todo.
F = {"mx": 0, "my": 0, "giro": 0, "altura": 0, "apertura": .2, "foco": 0}
CAMARAS = [
    {"f": 0, "de": dict(F, dist=1.5), "a": {"dist": 1.44}},                                    # enciende, de frente
    {"f": 74, "de": dict(F, dist=.9, giro=17, altura=3, mx=.2, my=.03, apertura=.8), "a": {"giro": 10, "mx": .15}},     # se acerca al rostro
    {"f": 112, "de": dict(F, dist=1.5, giro=-2), "a": {"dist": 1.42, "giro": 0}},              # se lee la palabra
    {"f": 150, "de": dict(F, dist=.86, giro=18, altura=2, mx=-.24, apertura=.85), "a": {"giro": 9, "mx": -.12}},        # rasante durante el barrido
    {"f": 208, "de": dict(F, dist=1.5, giro=2), "a": {"dist": 1.42}},
    {"f": 262, "de": dict(F, dist=1.5), "a": {"dist": 1.46}},                                  # la rueda se ve entera
    {"f": 306, "de": dict(F, dist=.92, giro=-16, altura=6, mx=.18, my=.04, apertura=.8), "a": {"giro": -9, "altura": 3}},
    {"f": 372, "de": dict(F, dist=1.5, foco=1.7), "a": {"dist": 1.4, "foco": 0}, "suave": "sale"},        # entra desenfocada y enfoca
    {"f": 426, "de": dict(F, dist=.88, giro=16, altura=-5, mx=-.06, my=-.04, apertura=.85), "a": {"giro": 8, "mx": .08}},
    {"f": 468, "de": dict(F, dist=1.5, giro=1), "a": {"dist": 1.44}},
    {"f": 512, "de": dict(F, dist=.84, giro=-9, altura=4, mx=-.2, my=-.03, apertura=.75), "a": {"giro": 9, "mx": .2}},   # travelling sobre las luces
    {"f": 556, "de": dict(F, dist=1.36, giro=-1), "a": {"dist": 1.5, "giro": 0}, "suave": "io"},          # se aleja lo que el vidrio permite
]

plano = {"scene": "fo_cine", "dur": FIN, "tarjetas": TARJETAS, "camaras": CAMARAS, "quema": 618, "n_quema": 46, "look": "none"}
for nombre, formato in (("edl.json", "16:9"), ("edl_916.json", "9:16"), ("edl_43.json", "4:3")):
    edl = {"formato": formato, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [plano]}
    json.dump(edl, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, separators=(",", ":"))
    print(nombre, FIN / FPS, "s")
