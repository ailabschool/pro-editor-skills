"""Genera edl.json (16:9) y edl_916.json (9:16) de «rotoscopia_garabato» (24 fps, 12 dibujos por segundo, 12.5 s).

  python3 build_edl.py
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 2 --escala 0.4

La noche que toca la banda, contada por catorce mundos de dibujo que se turnan cada uno o dos dibujos. Cada mundo es una
toma con su tinta, su fondo y su garabato; al volver, sigue donde se quedó. No lleva texto.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
TIZA, ROJO, AZUL, TINTA = "#dfe3dd", "#d3122e", "#1d1f8e", "#1a1a1a"
C = lambda n: f"src/{n}.mp4"
CATRINA, CATRIN = "src/calavera_sombrero.png", "src/calavera_chistera.png"

MUNDOS = {
    # ---- oscuros
    "luna": {"src": C("voz"), "in": .2, "vel": 1.6, "tinta": "cian", "niveles": [8, 125], "foco": [.60, .55], "zoom": 1.0, "foco_v": [.63, .5], "zoom_v": 1.0,
             "disco": {"c": [.56, .53], "r": .55, "c_v": [.5, .45], "r_v": .60, "fuera": {"src": C("escena"), "tinta": "azul", "niveles": [20, 200]}},
             "dibujos": [{"t": "aro", "c": [.56, .53], "r": .555, "c_v": [.5, .45], "r_v": .61, "vueltas": 3},
                         {"t": "ondas", "o": [.44, .47], "o_v": [.36, .42], "ang": 185, "abre": 34, "n": 4, "solo": [1], "de": 2}]},
    "melena": {"src": C("melena"), "vel": 1.5, "tinta": "hueso", "niveles": [12, 120], "foco": [.10, .5], "zoom": 1.15, "foco_v": [.31, .5],
               "disco": {"c": [.42, .5], "r": .53, "c_v": [.5, .47], "r_v": .56, "fuera": "#1a1910"},
               "dibujos": [{"t": "aro", "c": [.42, .5], "r": .53, "c_v": [.5, .47], "r_v": .56, "vueltas": 2}, {"t": "rayones", "n": 6, "solo": [0, 2], "de": 3},
                           {"t": "estallido", "o": [.76, .42], "o_v": [.8, .72], "r": .05, "largo": .34, "solo": [1], "de": 3}]},
    "banda": {"src": C("banda"), "vel": 1.5, "tinta": "azul", "niveles": [20, 165], "zoom": 1.05, "foco_v": [.52, .5],
              "dibujos": [{"t": "rayones", "n": 10}]},
    "ensayo": {"src": C("banda"), "in": 3.0, "vel": 1.5, "tinta": "noche", "niveles": [36, 190], "zoom": 1.35, "foco": [.6, .45], "foco_v": [.64, .45], "zoom_v": 1.1,
               "dibujos": [{"t": "rayones", "n": 6, "grosor": .013}, {"t": "cable", "y": .78, "solo": [1], "de": 2}]},
    "salto": {"src": C("salto"), "placa": [0, 9], "umbral": 36, "in": 1.0, "vel": 1.7, "tinta": "calle", "niveles": [16, 165], "zoom": 1.12, "foco": [.52, .5], "foco_v": [.52, .5], "zoom_v": 1.0,
              "fondo": {"src": C("platillo"), "tinta": "rojo", "niveles": [60, 175], "borroso": .02},
              "dibujos": [{"t": "rafagas", "n": 18, "ang": -34, "ang_v": -62}]},
    "foco": {"src": C("foco"), "vel": 2.0, "tinta": "noche", "niveles": [14, 95], "zoom": 1.35, "foco": [.40, .60], "foco_v": [.27, .55], "zoom_v": 1.15,
             "dibujos": [{"t": "rafagas", "n": 10, "ang": 12, "ang_v": 60}, {"t": "rayones", "n": 3}]},
    # ---- medios, de color
    "catrina": {"src": C("escena"), "in": .2, "vel": 1.6, "tinta": "magenta", "niveles": [10, 125], "zoom": 1.32, "foco": [.60, .30], "foco_v": [.60, .45], "zoom_v": 1.2,
                "figuras": [{"src": CATRINA, "x": .20, "y": .56, "h": 1.02, "espejo": True, "x_v": .27, "y_v": .70, "h_v": .50}],
                "fotos": [{"src": C("baquetas"), "x": .89, "y": .2, "w": .15, "h": .27, "tinta": "cian", "giro": 4}],
                "fotos_v": [{"src": C("baquetas"), "x": .2, "y": .2, "w": .26, "h": .15, "tinta": "cian", "giro": -4}],
                "dibujos": [{"t": "confeti", "n": 170}, {"t": "corona", "solo": [1, 2]}]},
    "chistera": {"src": C("guitarra"), "vel": 1.6, "tinta": "morada", "niveles": [30, 180], "zoom": 1.9, "foco": [.46, .62], "foco_v": [.42, .60], "zoom_v": 1.35,
                 "figuras": [{"src": CATRIN, "x": .83, "y": .55, "h": .95, "espejo": True, "x_v": .74, "y_v": .30, "h_v": .42, "mapa": [[0, "#1b0f2e"], [.45, "#c2246e"], [1, "#ff9cc4"]]}],
                 "dibujos": [{"t": "marco_mano", "pasadas": 2}, {"t": "cable", "y": .86, "y_v": .80}]},
    "rayos": {"src": C("sombra"), "vel": 1.6, "tinta": "rosa", "niveles": [2, 70], "zoom": 1.0, "foco": [.5, .5], "foco_v": [.52, .5], "fondo": "rayos",
              "dibujos": [{"t": "cerco", "d": .012, "grosor": .012}, {"t": "estallido", "o": [.80, .3], "o_v": [.8, .4], "r": .05, "largo": .16}]},
    "lumbre": {"src": C("cuerdas"), "vel": 1.5, "tinta": "rojo", "niveles": [24, 135], "zoom": 1.0, "foco": [.4, .5], "foco_v": [.42, .5],
               "dibujos": [{"t": "rayones", "n": 5, "color": TIZA}, {"t": "estallido", "o": [.40, .46], "o_v": [.45, .48], "r": .15, "largo": .34}]},
    # ---- claros
    "quemada": {"src": C("canta"), "in": 1.2, "vel": 1.4, "tinta": "quemada", "niveles": [10, 128], "zoom": 1.1, "foco": [.40, .5], "foco_v": [.38, .5], "zoom_v": 1.0,
                "fotos": [{"src": C("melena"), "x": .82, "y": .27, "w": .25, "h": .42, "tinta": "rojo", "giro": 3, "foco": [.4, .5]},
                          {"src": C("platillo"), "x": .83, "y": .78, "w": .24, "h": .30, "tinta": "magenta", "giro": -3},
                          {"src": C("voz"), "x": .10, "y": .22, "w": .15, "h": .30, "tinta": "rosa", "giro": -5, "foco": [.7, .5], "desde": 2}],
                "fotos_v": [{"src": C("melena"), "x": .73, "y": .50, "w": .44, "h": .19, "tinta": "rojo", "giro": 3, "foco": [.4, .5]},
                            {"src": C("platillo"), "x": .28, "y": .78, "w": .46, "h": .16, "tinta": "magenta", "giro": -3},
                            {"src": C("voz"), "x": .82, "y": .72, "w": .27, "h": .15, "tinta": "rosa", "giro": 5, "foco": [.7, .5], "desde": 2}],
                "dibujos": [{"t": "rayones", "n": 5, "alfa": .75}]},
    "boca": {"src": C("salto"), "placa": [0, 9], "umbral": 30, "in": 4.0, "vel": 1.7, "tinta": "cruda", "niveles": [20, 200], "zoom": 1.0, "foco": [.55, .5], "foco_v": [.52, .5], "fondo": "papel",
             "dibujos": [{"t": "boca", "color": ROJO, "grosor": .0095}, {"t": "cerco", "color": TINTA, "d": .02, "grosor": .009, "solo": [1], "de": 2}]},
    "manos": {"src": C("escena"), "in": 3.4, "vel": 1.6, "tinta": "cruda", "niveles": [14, 150], "zoom": 1.45, "foco": [.68, .42], "foco_v": [.64, .45], "zoom_v": 1.1, "fondo": "papel",
              "dibujos": [{"t": "manos", "color": ROJO, "n": 17, "grosor": .0095}, {"t": "halo", "color": AZUL, "d": [.035, .085], "grosor": .008}]},
    "grito": {"src": C("voz"), "in": .8, "vel": 1.6, "tinta": "cruda", "niveles": [10, 150], "foco": [.7, .5], "foco_v": [.66, .5], "zoom": 1.0, "fondo": "papel",
              "dibujos": [{"t": "ondas", "color": ROJO, "o": [.55, .45], "o_v": [.40, .45], "ang": 190, "abre": 58, "n": 8, "grosor": .011}, {"t": "llamas", "color": AZUL, "alto": .16, "grosor": .009}]},
    "borron": {"src": C("escena"), "in": 5.4, "vel": 1.6, "tinta": "quemada", "niveles": [6, 95], "zoom": 1.7, "foco": [.48, .4], "foco_v": [.54, .45], "zoom_v": 1.2, "barrido": .06, "barrido_ang": 14,
               "dibujos": [{"t": "rayones", "n": 4}, {"t": "marco_mano", "margen": .09}]},
}

# Cada renglón es un segundo (12 dibujos). El orden está buscado para que todo el cuadro cambie unas 10 veces por segundo
# sin pasar de 3 destellos: compruébalo con kit/destellos.py cada vez que lo muevas.
ORDEN = """
 luna luna chistera foco borron quemada quemada grito grito luna catrina catrina
 lumbre boca chistera chistera rayos grito melena melena salto salto salto catrina
 boca boca quemada manos manos ensayo foco lumbre banda banda quemada quemada
 borron salto salto manos manos catrina catrina lumbre chistera quemada quemada boca
 banda salto salto salto melena catrina catrina rayos banda manos manos boca
 boca borron catrina lumbre rayos rayos boca banda banda salto salto ensayo
 ensayo grito foco foco melena luna chistera chistera quemada manos rayos borron
 borron luna ensayo ensayo quemada quemada banda melena melena lumbre lumbre catrina
 luna quemada quemada grito grito ensayo melena chistera quemada borron rayos rayos
 banda grito catrina melena foco foco manos ensayo luna luna salto salto
 chistera borron boca boca boca manos manos banda banda salto salto melena
 luna luna catrina lumbre rayos rayos chistera borron lumbre catrina foco luna
""".split()


def montar(formato):
    n = len(ORDEN)
    return {"formato": formato, "fps": 24, "finish": {"vignette": 0, "grain": 0.0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": [{"scene": "gb_mundos", "dur": n * 2, "cada": 2, "look": "none", "clean": True, "mundos": MUNDOS, "orden": " ".join(ORDEN)}]}


if __name__ == "__main__":
    for f, n in (("16:9", "edl.json"), ("9:16", "edl_916.json")):
        with open(os.path.join(AQUI, n), "w", encoding="utf-8") as h:
            json.dump(montar(f), h, ensure_ascii=False, indent=1)
    print(len(ORDEN), "dibujos,", len(MUNDOS), "mundos,", len(ORDEN) / 12, "s")
