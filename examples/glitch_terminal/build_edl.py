"""Reconstrucción de 15 s del reel DfHtML4IP_9 (glitch onírico con terminal) -> edl.json y edl_ailab.json.
Los eventos (cuándo hay imagen y con qué brillo) se midieron cuadro a cuadro en el original, que va a 60 fps;
aquí se quedan en cuadros@60 y la escena gt_escena los convierte al fps del EDL (30 por defecto).
Uso: python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4      (still: --still 12 out.png)
     python3 build_edl.py --formato 16:9   -> edl_169.json y edl_ailab_169.json (la franja llena el cuadro 1920x1080)
     (--formato 9:16 o sin argumento: el nativo 1080x1920, franja apaisada sobre negro)"""
import json, os, sys, zlib, random
D = os.path.dirname(os.path.abspath(__file__))
FPS = 30
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
WH = {"16:9": (1920, 1080), "9:16": (1080, 1920)}[FORMATO]
SUF = "_169" if FORMATO == "16:9" else ""          # el nativo conserva sus nombres

# Tramos del original (cuadros@60) y, por tramo, los destellos: (inicio, fin, brillo medio 0-255, saturación media)
TRAMOS_REF = [(0, 492), (1984, 2128), (1444, 1572), (2464, 2610)]
EVENTOS = [
  [(4, 8, 125, 17), (8, 12, 89, 3), (19, 25, 80, 3), (25, 27, 89, 13), (34, 38, 84, 13), (38, 41, 82, 11), (41, 42, 187, 14), (49, 53, 95, 15), (53, 55, 193, 16), (55, 57, 62, 16), (64, 66, 130, 16), (66, 68, 53, 16), (68, 71, 72, 4), (71, 72, 177, 5), (79, 83, 78, 5), (83, 86, 169, 5), (86, 87, 84, 4), (94, 98, 152, 4), (98, 101, 61, 7), (101, 102, 183, 5), (109, 113, 103, 5), (113, 116, 165, 5), (116, 117, 89, 5), (124, 128, 138, 5), (128, 131, 108, 6), (131, 132, 150, 4), (139, 143, 116, 4), (143, 146, 145, 4), (146, 147, 109, 4), (154, 158, 141, 2), (158, 161, 110, 9), (161, 162, 146, 5), (169, 173, 109, 6), (173, 176, 164, 6), (176, 177, 89, 6), (184, 188, 145, 6), (188, 191, 50, 2), (191, 192, 205, 1), (199, 203, 89, 1), (203, 206, 195, 1), (206, 207, 57, 1), (214, 218, 161, 1), (218, 221, 82, 7), (221, 222, 184, 7), (229, 233, 94, 7), (233, 236, 192, 7), (236, 237, 63, 7), (244, 248, 160, 7), (248, 251, 98, 5), (251, 252, 164, 4), (259, 263, 107, 4), (263, 266, 163, 4), (266, 267, 92, 4), (274, 278, 140, 7), (278, 282, 98, 7), (289, 293, 106, 8), (293, 296, 170, 8), (296, 297, 89, 8), (304, 306, 125, 6), (306, 308, 124, 7), (308, 312, 66, 3), (319, 323, 67, 3), (323, 326, 175, 3), (326, 327, 77, 3), (334, 338, 144, 3), (338, 341, 92, 4), (341, 342, 163, 6), (349, 353, 106, 8), (353, 356, 168, 7), (356, 357, 84, 8), (364, 369, 58, 7), (369, 372, 87, 4), (379, 387, 87, 3), (394, 398, 51, 3), (398, 402, 109, 41), (409, 417, 137, 46), (424, 429, 107, 40), (429, 432, 119, 8), (439, 447, 121, 5), (454, 459, 107, 4), (459, 476, 140, 2), (476, 485, 184, 2), (485, 492, 75, 1)],
  [(0, 9, 92, 7), (9, 49, 186, 7), (49, 53, 79, 3), (53, 64, 57, 2), (64, 66, 83, 3), (66, 75, 41, 1), (75, 90, 56, 2), (90, 94, 76, 3), (94, 98, 50, 2), (105, 113, 55, 2), (120, 125, 58, 2), (125, 143, 104, 8)],
  [(0, 4, 177, 3), (4, 16, 243, 0), (21, 36, 233, 0), (36, 53, 52, 2), (55, 56, 97, 4), (59, 63, 192, 3), (63, 68, 181, 1), (81, 83, 244, 0), (89, 90, 225, 0), (95, 96, 14, 0), (124, 128, 24, 0)],
  [(0, 8, 108, 4), (13, 23, 106, 7), (30, 33, 113, 6), (33, 44, 206, 1), (44, 53, 66, 2), (60, 68, 69, 3), (75, 83, 68, 3), (84, 85, 139, 4), (86, 87, 139, 4), (88, 89, 125, 5), (90, 94, 127, 12), (94, 98, 93, 7), (98, 101, 36, 3), (103, 104, 45, 2), (105, 113, 94, 3), (113, 119, 31, 3), (120, 124, 102, 3), (124, 129, 160, 12), (130, 131, 108, 13), (132, 134, 66, 13), (135, 144, 129, 5), (144, 146, 65, 5)],
]

# Brillo medio de cada foto (para llevar cada destello al brillo medido)
MEDIAS = {'cactus': 109, 'canon_abierto': 92, 'canon_risco': 103, 'cielo_tormenta': 131, 'cueva_domos': 95,
          'cueva_estalagmitas': 86, 'montana_lago': 105, 'montana_rio': 75, 'niebla_bosque': 108, 'niebla_pinos': 164,
          'niebla_valle': 144, 'nubes_cumbre': 124, 'nubes_ladera': 109, 'nubes_lago': 102, 'roca_domo': 142,
          'ruinas_torre': 119, 'volcan_pluma': 140}
ORDEN = ['ruinas_torre', 'volcan_pluma', 'niebla_bosque', 'cueva_domos', 'cueva_domos', 'montana_rio', 'nubes_cumbre',
         'cielo_tormenta', 'niebla_valle', 'cactus', 'canon_risco', 'nubes_ladera', 'cueva_estalagmitas', 'niebla_pinos',
         'montana_lago', 'roca_domo', 'nubes_lago', 'canon_abierto']

# Texto propio: «registro» de una IA que aprende. Los renglones con * llevan el acento (solo en la versión AI Lab School).
LINEAS = """registro 0412 :: sesión de aprendizaje
*> cargar memoria(ayer) ... ok

def aprender(mundo, dudas):
    for señal in mundo.escuchar():
        patrón = comparar(señal, recuerdos)
        if patrón is None:
            dudas.append(señal)
            continue
        error = predecir(patrón) - señal
        pesos -= 0.0017 * gradiente(error)
    return pesos

*> pérdida = 2.3817  época 001
> pérdida = 1.9042  época 002
> pérdida = 1.2210  época 003
ajustando atención[12] * 0.25

nota: el bosque no es un conjunto de
árboles; es lo que pasa entre ellos
umbral = media(ruido) + 3 * desviación
if señal > umbral: guardar(señal)

*> pregunta sin respuesta :: 041
    ¿qué queda de una nube cuando
    se termina de medir?
reintento 3 de 5 ... esperando

class Recuerdo:
    peso: float = 0.08
    forma = (1024, 768, 3)
    def olvidar(self, t):
        return self.peso * exp(-t / 86400)

> muestras vistas = 1 204 388
*> ejemplos que entendí = 311
tasa = 0.00026 ; subir con paciencia

mapa[x, y] = ruido(x * 0.013, y * 0.9)
contorno = borde(mapa) > 0.42
for gota in contorno.derretir():
    gota.y += gravedad * dt

*> error: confundí montaña con ola
corrección aplicada :: capa 7
> pérdida = 0.8841  época 004
> pérdida = 0.6120  época 005

soñar(semilla=7319, pasos=40)
    volcán -> pluma -> nube -> cueva
    cueva -> eco -> palabra -> nadie
guardar punto de control ... ok

*> lo que aprendí hoy:
    medir no es entender
    repetir no es saber
    equivocarse sí cuenta
fin de sesión :: 03:59:58
""".split("\n")

def _r(*k):
    return random.Random(zlib.crc32(repr(k).encode()))

def expo(src, brillo, neg=False):
    """Ganancia y piso para que la foto quede con el brillo medio medido en el original."""
    m = MEDIAS[src]
    m = 255 - m if neg else m
    piso = 0.30 * brillo
    return {"gan": round(max(0.12, (brillo * 1.02 - piso) / m), 2), "piso": int(piso), "gamma": 1.0}

def eventos(tramo, lista, ini, extra=None):
    """Traduce la lista medida a eventos de gt_escena. Regla del original: dentro de un destello de 8 cuadros
    hay 4 cuadros con una exposición, 3 con otra (negativo, quemada o moshada) y 1 de regreso."""
    out, n_img, sub, prev_b = [], ini, 0, -99
    for j, (a, b, lum, sat) in enumerate(lista):
        r = _r("ev", tramo, j)
        if a != prev_b:                       # destello nuevo
            sub = 0
            if r.random() < 0.8:
                n_img += 1
        else:
            sub += 1
        prev_b = b
        src = ORDEN[n_img % len(ORDEN)]
        e = {"a": a, "b": b, "src": "src/%s.jpg" % src}
        if lum >= 222:
            e = {"a": a, "b": b, "tipo": "blanco", "nivel": min(250, lum + 4)}
        else:
            neg = (sub == 1 and r.random() < 0.45) or (sub == 0 and r.random() < 0.12)
            if neg:
                e["neg"] = True
            e["expo"] = expo(src, lum, neg)
            if sub == 1 and not neg:          # segunda mitad: moshada con la foto que sigue o con barrido
                if r.random() < 0.6:
                    e["mosh"] = {"src": "src/%s.jpg" % ORDEN[(n_img + 1) % len(ORDEN)], "amp": r.choice([220, 380, 520])}
                else:
                    e["barrido"] = round(r.uniform(0.2, 0.5), 2)
            if sat >= 30:
                e["tinte"] = 0.9; e["color"] = ["#ffd9ea", 0.22]
            elif sat >= 12:
                e["tinte"] = 0.4
            elif sat >= 6:
                e["tinte"] = 0.15
            e["ab"] = r.choice([6, 8, 8, 10, 14])
            if r.random() < 0.6:
                e["bloques"] = [r.randint(2, 9), r.choice([40, 90, 160])]
            e["halo"] = round(0.3 + lum / 300, 2)
            e["lineas"] = r.choice([0, 0, 2, 5])
            if lum > 170:
                e["vineta"] = 0.3
        if extra and j in extra:
            e.update(extra[j])
            for k_ in [k_ for k_, v in e.items() if v is None]:
                del e[k_]
            if e.get("src") and "expo" not in extra[j] and "umbral" not in e:   # la foto cambió: recalcula la exposición
                e["expo"] = expo(os.path.basename(e["src"])[:-4], lum, e.get("neg", False))
        out.append(e)
    return out

# Retoques a mano donde el original hace algo especial (ver references/DfHtML4IP_9/escenas.md)
EXTRA_B = {   # sostenido de 1.6 s sin negro: barrido vertical, negativo desenfocado, umbral, destello de lente
    0: {"src": "src/niebla_bosque.jpg", "barrido": 0.7, "color": ["#2a1a5a", 0.25], "neg": None, "mosh": None},
    1: {"src": "src/nubes_cumbre.jpg", "barrido": 0.55, "neg": None, "mosh": None, "tinte": 0.15, "vineta": 0.25,
        "expo": {"gan": 1.5, "piso": 75, "gamma": 1.0}, "bloques": None},
    3: {"src": "src/cueva_estalagmitas.jpg", "neg": None},
    5: {"src": "src/cactus.jpg", "umbral": 150, "expo": {"gan": 1, "piso": 0, "gamma": 1}, "neg": None, "mosh": None,
        "barrido": None, "halo": 0, "ab": 0, "vineta": 0, "bloques": None},
    6: {"src": "src/cactus.jpg", "neg": None, "mosh": None, "barrido": None},
    9: {"tipo": "destello", "x": 0.5, "y": 0.44, "bruma": 38},
    10: {"tipo": "destello", "x": 0.5, "y": 0.44, "bruma": 45},
    11: {"src": "src/cielo_tormenta.jpg", "neg": None, "halo": 0.9},
}
EXTRA_C = {0: {"src": "src/nubes_lago.jpg"}, 3: {"src": "src/cueva_domos.jpg", "neg": None}}
CONT = {"tipo": "contorno", "src": "src/niebla_valle.jpg", "neg": None, "halo": 0.2, "lleno": 0.3, "resplandor": 0.7,
        "mosh": None, "barrido": None, "bloques": None, "tinte": None, "seed": 3}
EXTRA_D = {   # contorno arcoíris: aparece, se derrite y termina en manchas de color sobre negro
    14: dict(CONT, derrite=[0, 0.05]), 15: dict(CONT, derrite=[0.05, 0.12]), 16: dict(CONT, derrite=[0.12, 0.3]),
    17: dict(CONT, derrite=[0.3, 0.55], barrido=0.5, sat=0.35),
    18: dict(CONT, derrite=[0.55, 0.6], sat=0.4), 19: dict(CONT, derrite=[0.6, 0.65], sat=0.4),
    20: dict(CONT, derrite=[0.65, 0.95], barrido=0.6, sat=0.5),
    21: {"tipo": "contorno", "src": None, "derrite": [0.95, 1.0], "sat": 0.75, "lleno": 1.0, "resplandor": 0.15, "seed": 3, "rx": 0.11, "x": 0.5,
         "expo": None, "neg": None, "mosh": None, "barrido": None},
}

def plano(tramo, ini, extra=None, **mas):
    a, b = TRAMOS_REF[tramo]
    s = {"scene": "gt_escena", "dur": int(round((b - a) * FPS / 60.0)), "clean": True, "look": "none", "t0": a,
         "semilla": 11 + tramo, "eventos": eventos(tramo, EVENTOS[tramo], ini, extra), "lineas": LINEAS,
         "texto": {"fuente": "sans"}, "etiquetas": {}, "plataforma": {}}
    s.update(mas)
    return s

def edl(shots):
    return {"w": WH[0], "h": WH[1], "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
            "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    # 1) paridad con el original: 4 tramos (0–8.2 s, 24.07–26.2 s, 33.07–35.45 s, 41.07–43.5 s) = 15.2 s
    shots = [plano(0, -1), plano(2, 7, EXTRA_C), plano(1, 3, EXTRA_B), plano(3, 9, EXTRA_D)]   # en orden cronológico del original
    json.dump(edl(shots), open(os.path.join(D, "edl%s.json" % SUF), "w"), ensure_ascii=False, indent=1)
    # 2) Versión AI Lab School: acento naranja en el texto y la plataforma, cierre en Montserrat con CTA
    N = "#ff7a1a"
    ail = dict(texto={"fuente": "mono", "acento": N, "px": 0.0062}, plataforma={"tintes": [N, "#ffffff", N]})
    a = plano(0, -1, **ail); a["dur"] = 150; a["eventos"] = [e for e in a["eventos"] if e["b"] <= 300]
    d = plano(3, 9, EXTRA_D, **ail)
    cierre = {"scene": "gt_cierre", "dur": 96, "clean": True, "look": "none", "entra": 0.1, "escalon": 0.45, "y": 0.26,
              "plataforma": {"tintes": [N], "modo": "linea"},
              "lineas": [["¿Qué aprendiste hoy?", "ExtraBold", 0.062, "#ffffff"],
                         ["Coméntalo aquí abajo", "SemiBold", 0.044, N],
                         ["y síguenos para más IA", "SemiBold", 0.044, "#ffffff"],
                         ["AI LAB SCHOOL", "Medium", 0.026, "#9a9a9a"]]}
    json.dump(edl([a, d, cierre]), open(os.path.join(D, "edl_ailab%s.json" % SUF), "w"), ensure_ascii=False, indent=1)
    print("edl%s.json:" % SUF, sum(s["dur"] for s in shots), "cuadros a", FPS, "fps ·", "edl_ailab%s.json:" % SUF, a["dur"] + d["dur"] + cierre["dur"])
