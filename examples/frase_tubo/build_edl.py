"""Genera los EDL del ejemplo «frase en tubo CRT» (30 fps, 16:9 y 9:16).

  python3 ../../kit/material.py examples/frase_tubo     (baja la única toma)
  python3 build_edl.py                                   -> edl.json (16:9) y edl_916.json
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4

Guion propio: la voz de la aplicación que no te deja dormir.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, FIN = 30, 492


def fr(f, *renglones, **k):
    """renglón = "PALABRA@cuadro PALABRA@cuadro" (cuadro relativo a la frase; «_» une dos palabras; «+» la pega a la anterior)."""
    t = [[[p.split("@")[0].replace("_", " "), int(p.split("@")[1]) if "@" in p else 0] for p in r.split()] for r in renglones]
    return dict({"f": f, "t": t}, **k)


# tartamudeos de entrada: [escala, dx, dy, fina, tracking] por cuadro
GRITO = [[2.3, -.26, .02, 1, 0.0], [.50, .24, .27, 1, .10], [1.06, 0, 0, 0, .03]]
ABRE = [[1, 0, 0, 1, .16], [1, -.05, 0, 0, .06]]
CAE = [[.62, -.16, .26, 1, .02], [1.5, .22, -.03, 0, -.03]]

FRASES = [
    fr(3, "OYE.", ancho=.72, ancho_h=.56, brinco=[[1, 0, 0, 1, .02]], golpes=[14], ensancha=.04),
    fr(34, "NO@0", "CIERRES.@8", tam="ajusta", pesos="nf", brinco=GRITO, ancho=.70, ancho_h=.44),
    fr(70, "LLEVAS@0", "3:@8 +12@26", "HORAS@38", tam="ajusta", pesos="fnn", brinco=ABRE, golpes=[27], ancho=.68, ancho_h=.38, alto_h=.62),
    fr(130, "DIJISTE", brinco=CAE, rebanadas=[9]),
    fr(150, "CINCO@0", "MINUTOS.@9", tam="ajusta", pesos="nf", brinco=GRITO, ancho_h=.60),
    fr(184, "YO@0 NO@5 TE@9 OBLIGO.@14", brinco=ABRE, rebanadas=[15]),
    fr(222, "SOLO@0 TE@5", "PONGO@9 EL@14", "SIGUIENTE.@19", brinco=[[1, 0, 0, 1, .04]], ancho=.76, ancho_h=.50),
    fr(290, "Y@0 EL@3 SIGUIENTE.@7", golpes=[16], brinco=CAE[:1]),
    fr(318, "AFUERA@0 YA@8", brinco=GRITO, ancho=.80, ancho_h=.62),
    fr(338, "AMANECIÓ", brinco=ABRE, ensancha=0),
    fr(407, "¿UNO@0", "MÁS?@9", tam="ajusta", pesos="fn", brinco=CAE, ancho=.72, ancho_h=.42, golpes=[18]),
    fr(441, "SABÍA@0", "QUE@11 SÍ.@17", tam=[1, .92], ancho=.78, brinco=GRITO, ensancha=.05, rebanadas=[18], ancho_h=.52),
]
for a, b in zip(FRASES, FRASES[1:]):
    a["fin"] = b["f"]
FRASES[-1]["fin"] = FIN
# silencios: el tubo se queda negro un momento antes de cambiar de idea
FRASES[6]["fin"] = 284
FRASES[9]["fin"] = 396
FRASES[10]["fin"] = 435

GAGS = [{"tipo": "anzuelo", "f": 250, "n": 34, "palabra": "SIGUIENTE.", "donde": .5},
        {"tipo": "sol", "f": 350, "n": 46, "palabra": "AMANECIÓ", "src": "src/sol.jpg", "espera": .48}]
FONDOS = [{"f": 441, "n": 51, "src": "src/cama.mp4", "in": .6, "luz": .20, "entra": 16, "gamma": 1.4, "foco": [.40, .45], "foco_v": [.36, .5], "zoom": 1.06}]

plano = {"scene": "tc_tubo", "dur": FIN, "frases": FRASES, "gags": GAGS, "fondos": FONDOS, "estatica": [[0, 6], [124, 4], [396, 4]],
         "parpadeos": [58, 176, 311, 430], "apaga": 479, "look": "none"}
for nombre, formato in (("edl.json", "16:9"), ("edl_916.json", "9:16")):
    edl = {"formato": formato, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [plano]}
    json.dump(edl, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, separators=(",", ":"))
    print(nombre, FIN / FPS, "s")
