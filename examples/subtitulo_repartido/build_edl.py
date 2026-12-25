"""Dos piezas filmadas para las dos skills de subtítulo repartido (reels DdNV-5dRAqI y Df_HqhsOl46).

  «La pared»  subtitulo-repartido-en-pantalla: dos personas escalan. Cada frase es un bloque compuesto que cae en el
              hueco que deja la toma (el cielo, la piedra, la sombra).
              edl_169.json  edl_916.json  edl_11.json  (edl.json = edl_916.json)
  «Ruido»     subtitulo-palabra-cambia-tipografia: un motociclista en un lago seco. La palabra «ruido» cambia de letra
              cada 2 cuadros mientras hay motor; cuando lo apaga, se queda quieta.
              edl_ciclo_169.json  edl_ciclo_916.json  y la versión AI Lab School: edl_ailab_169.json  edl_ailab_916.json

Uso:  python3 build_edl.py                          (todos)
      python3 build_edl.py --formato 16:9           (o 9:16, 1:1)
      python3 ../../kit/proedit.py edl_169.json --still 40 prueba.png
Material: python3 ../../kit/material.py .  (clips de Mixkit; ver CREDITS.md). Texto propio.
"""
import json, os, re, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
FORMATOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}

# ------------------------------------------------------------------------------------------------ voz
def silabas(w):
    """Sílabas aproximadas de una palabra en español (para repartir el tiempo de la frase entre sus palabras)."""
    w = re.sub(r"[^a-záéíóúüñ]", "", w.lower())
    w = re.sub(r"[aáeéoó][iuy]|[iu][aáeéoóiu]", "a", w)      # diptongos
    return max(1, len(re.findall(r"[aeiouáéíóúü]", w)))

def voz(frases, vel=5.6):
    """[(segundo en que empieza, "frase"), ...] -> [{w, s, e}], a `vel` sílabas por segundo. "·" es una pausa de 0.25 s."""
    out = []
    for t, fr in frases:
        for w in fr.split():
            if w == "·":
                t += 0.25
                continue
            d = (silabas(w) + 0.35) / (vel + 0.9)
            out.append({"w": w, "s": round(t, 2), "e": round(t + d, 2)})
            t += d
    return out

# ------------------------------------------------------------------------------------------------ cámara y color
def mira(W, H, u, v=0.5, s=1.0):
    """Encuadra el punto (u, v) de la toma (0–1) al centro del cuadro, con acercamiento s, sin enseñar nunca la orilla.
    u, v y s pueden ser [desde, hasta] para seguir a alguien que cruza."""
    U, V, S = (list(a) if isinstance(a, (list, tuple)) else [a, a] for a in (u, v, s))
    xs, ys = [], []
    for u_, v_, s_ in zip(U, V, S):
        k = max(W / 16.0, H / 9.0) * s_
        bw, bh = 16 * k, 9 * k
        mx, my = max(0.0, (bw - W) / 2), max(0.0, (bh - H) / 2)
        xs.append(round(min(mx, max(-mx, (0.5 - u_) * bw)) / W, 4))
        ys.append(round(min(my, max(-my, (0.5 - v_) * bh)) / H, 4))
    return {"s": S, "x": xs, "y": ys, "auto_blur": False}

def pelicula(colores, W, H, **k):
    """Etalonaje medido en los reels: sombras verde-cian, medios dorados y altas crema que no llegan a blanco. "tono"
    junta los colores sueltos de cada toma en esa gama: es lo que hace que clips de días distintos parezcan un rodaje."""
    p = {"type": "pv_pelicula", "shadows": colores[0], "mids": colores[1], "highs": colores[2], "sat": 0.92, "tono": 0.25,
         "soft": 0.6 if W >= H else 0.35, "halation": 0.16, "bloom": 0.08, "grain": 0.005, "vignette": 0.12, "gamma": 1.08}
    p.update(k)
    return p

# sombras, medios y altas por familia de luz
PIEDRA, SOMBRA, CIELO = ("#1d2310", "#937f42", "#e0ca92"), ("#0b1a12", "#66673f", "#dcc894"), ("#0c211c", "#74855e", "#e5d6a6")
TIERRA, SAL, CONTRALUZ = ("#2c2614", "#94763c", "#dcc084"), ("#2b2b19", "#c4b587", "#eee2c0"), ("#07120d", "#5d5c3e", "#f2dca0")
NEGRO = "#0b0d0c"        # texto sobre fondo claro (sin sombra); sobre lo demás, blanco

def frases(pieza):
    """[(segundo, frase)] con cada frase colgada del plano que la dice: el corte cae siempre en su primera palabra."""
    out, t = [], 0
    for a in pieza["planos"]:
        for cuando, fr in a.get("dice", []):
            out.append((round(t / FPS + cuando, 3), fr))
        t += a["dur"]
    return out

def arma(pieza, W, H, sub):
    f = "v" if H > W else ("c" if H == W else "h")
    shots = []
    for a in pieza["planos"]:
        if f != "h" and a.get("vertical"):            # a veces la toma que sirve en vertical es otra
            a = dict(a, **a["vertical"])
        enc = a.get(f, a["v"] if f == "c" else a["h"])
        shots.append({"src": "src/%s.mp4" % a["src"], "dur": a["dur"], "in": a["en"], "speed": a.get("vel", 1.0), "look": "none",
                      "clean": True, "cam": mira(W, H, *enc), "post": [pelicula(a["color"], W, H, **a.get("ajuste", {}))]})
    g = {"type": "sr_subtitulo", "over_finish": True, "start": 0, "dur": sum(s["dur"] for s in shots), "palabras": pieza["voz"],
         "xh": 0.056, "font": "sans_xb", "tracking": -0.07, "color": "#ffffff", "shadow": [0.011, 0.18], "cola": 96,
         "acomodos": [dict(x) for x in pieza["acomodos"][f]]}
    g.update(sub)
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
            "shots": shots, "gfx": [g]}

# ------------------------------------------------------------------------------------------------ pieza 1: «La pared»
# src = clip, en = segundo de entrada, dur = cuadros, dice = [(segundo dentro del plano, frase)],
# h / v = encuadre (u, v, acercamiento) en 16:9 y 9:16; un [desde, hasta] acompaña a quien se mueve.
# marcas que trae la toma (arnés y zapato): se difuminan siguiendo su camino [cuadro, u, v], en fracción del clip
M_PIE = [{"camino": [[0, .501, .453], [6, .516, .468], [12, .511, .471], [18, .501, .471], [23, .492, .478]], "tam": [.036, .045]},
         {"camino": [[0, .377, .769], [6, .369, .773], [12, .360, .775], [18, .351, .774], [23, .343, .775]], "tam": [.017, .040], "fuerza": .3},
         {"camino": [[0, .386, .803], [6, .378, .807], [12, .369, .809], [18, .360, .808], [23, .352, .809]], "tam": [.017, .040], "fuerza": .3},
         {"camino": [[0, .440, .948], [6, .430, .950], [12, .421, .950], [18, .411, .950], [23, .404, .951]], "tam": [.026, .046], "fuerza": .3}]
M_CIELO = [{"camino": [[0, .315, .421], [12, .317, .442], [24, .323, .456], [30, .314, .476], [36, .303, .503], [43, .311, .525]],
            "tam": [.022, .055]}]
M_BORDE = [{"camino": [[0, .434, .515], [12, .428, .514], [24, .422, .515], [30, .424, .513], [42, .410, .500], [45, .403, .485]],
            "tam": [.024, .032]}]
PARED = {
    "voz": "palabras.json",
    "planos": [
        {"src": "pared", "en": 0.9, "dur": 66, "dice": [(0, "todo se ve más alto"), (1.42, "desde abajo")],
         "h": (.5, .5, 1.0), "v": ([.755, .715], .5, 1.0), "c": (.66, .5, 1.0), "color": PIEDRA, "ajuste": {"tono": .35}},
        {"src": "mira", "en": 0.8, "dur": 36, "dice": [(0, "desde el suelo")],
         "h": (.5, .5, 1.0), "v": (.37, .5, 1.0), "c": (.46, .5, 1.0), "color": SOMBRA, "ajuste": {"tono": .2, "sat": 1.05}},
        {"src": "arriba", "en": 0.1, "dur": 58, "dice": [(0, "la pared no te cabe en los ojos")],
         "h": (.5, .5, 1.0), "v": ([.65, .525], .5, 1.0), "c": ([.42, .30], .5, 1.0), "color": CIELO, "ajuste": {"azules": .72, "sat": .67}},
        {"src": "borde", "en": 0.5, "dur": 46, "dice": [(0, "pero nadie sube una pared")],
         "h": (.5, .5, 1.0), "v": (.35, .5, 1.0), "c": (.30, .5, 1.0), "color": CIELO, "ajuste": {"azules": .72, "sat": .67, "tapa": M_BORDE}},
        {"src": "mano", "en": 0.5, "dur": 30, "dice": [(0, "subes una mano")],
         "h": (.5, .5, 1.0), "v": (.60, .5, 1.0), "c": (.46, .5, 1.0), "color": ("#08140d", "#6b5f38", "#dcca98"),
         "ajuste": {"tono": .22, "sat": 1.0}},
        {"src": "pie", "en": 0.5, "dur": 24, "dice": [(0, "luego un pie")],
         "h": (.40, .72, 2.0), "v": (.438, .72, 1.55), "c": (.46, .72, 1.8), "color": PIEDRA, "ajuste": {"tono": .35, "tapa": M_PIE}},
        {"src": "grieta", "en": 0.7, "dur": 36, "dice": [(0, "luego la otra mano")],
         "h": (.5, .5, 1.0), "v": (.60, .5, 1.0), "c": (.60, .5, 1.0), "color": PIEDRA, "ajuste": {"tono": .3}},
        {"src": "descenso", "en": 0.2, "dur": 90, "dice": [(0, "y cuando volteas · ya no ves a qué le tenías miedo")],
         "h": (.5, .5, 1.0), "v": (.47, .5, 1.0), "c": (.47, .5, 1.0), "color": ("#08150f", "#63633f", "#e6d29a"),
         "ajuste": {"tono": .2, "sat": 1.05},
         "vertical": {"src": "cuelga", "en": 0.0, "color": PIEDRA, "ajuste": {"tono": .35}}},
        {"src": "cuerda", "en": 0.4, "dur": 40, "dice": [(0, "tampoco subiste solo")],
         "h": (.62, .5, 1.12), "v": (.80, .5, 1.0), "c": (.72, .5, 1.0), "color": ("#20261a", "#8b7841", "#d2bd88"),
         "ajuste": {"tono": .35}},
        {"src": "cielo", "en": 0.1, "dur": 44, "dice": [(0, "alguien tenía la cuerda")],
         "h": (.5, .5, 1.0), "v": (.32, .5, 1.0), "c": (.40, .5, 1.0), "color": CIELO, "ajuste": {"azules": .72, "sat": .67, "tapa": M_CIELO}},
        {"src": "vereda", "en": 0.95, "dur": 34, "dice": [(0, "y entre dos")],
         "h": (.5, .5, 1.0), "v": ([.50, .53], .5, 1.0), "c": (.52, .5, 1.0), "color": ("#080f0b", "#504c34", "#f0d99c"),
         "ajuste": {"tono": .15, "sat": 1.05}},
        {"src": "arbol", "en": 1.4, "dur": 62, "dice": [(0, "la pared mide la mitad")],
         "h": (.5, .5, 1.0), "v": (.50, .5, 1.0), "c": (.56, .5, 1.0), "color": ("#08120f", "#3f4c3c", "#dccfa0"),
         "ajuste": {"tono": .2, "sat": 1.1}},
    ],
    # una composición por frase; la notación (*tamaño, >, |x, ^) está en kit/fx/sr_subtitulo_repartido.py: lee_acomodo()
    "acomodos": {
        "h": [
            {"t": "todo*1.1 > se*.55 ve*.95 |.31 más*.62 > alto*1.6", "en": [.07, .13], "queda": 1},
            {"t": "desde*.75 > abajo*1.35", "en": [.485, .66]},
            {"t": "desde*.72 el*.5 |.10 suelo*1.45", "en": [.68, .42]},
            {"t": "la*.6 pared*1.75 |-.05 no*.62 te*.45 cabe*1.1 |.10 en*.5 los*.5 ojos*1.35", "en": [.065, .50]},
            {"t": "pero*.62 |.02 nadie*1.45 |.16 sube*.8 |.05 una*.5 pared*.95", "en": [.065, .12]},
            {"t": "subes*.85 > una*.5 > mano*1.5", "en": [.46, .11]},
            {"t": "luego*.62 un*.5 |.05 pie*1.7", "en": [.66, .56]},
            {"t": "luego*.62 ^la*.42 |.08 otra*1.0 |.13 mano*1.4", "en": [.665, .36]},
            {"t": "y*.5 cuando*.75 |.05 volteas*1.35 |-.02 ya*.55 no*.55 ves*1.0 |.10 a*.5 qué*.62 le*.5 |.0 tenías*.8 |.07 miedo*1.5", "en": [.61, .13]},
            {"t": "tampoco*.8 |.04 subiste*.62 > solo*1.5", "en": [.07, .60]},
            {"t": "alguien*1.0 |.03 tenía*.7 |.05 la*.5 cuerda*1.35", "en": [.63, .50]},
            {"t": "y*.55 entre*.8 |.12 dos*1.6", "en": [.565, .13], "color": NEGRO},
            {"t": "la*.5 pared*.9 |.16 mide*.72 ^la*.45 |.06 mitad*1.35", "en": [.70, .16]},
        ],
        "v": [
            {"t": "todo*1.1 > se*.55 ve*.95 |.14 más*.62 > alto*1.6", "en": [.13, .33], "queda": 1},
            {"t": "desde*.75 |.07 abajo*1.35", "en": [.10, .635]},
            {"t": "desde*.72 el*.5 |.10 suelo*1.45", "en": [.42, .61]},
            {"t": "la*.6 pared*1.6 |.02 no*.62 te*.45 cabe*1.1 |.045 en*.5 los*.5 ojos*1.35", "en": [.08, .14]},
            {"t": "pero*.62 |.02 nadie*1.45 |.16 sube*.8 |.05 una*.5 pared*.95", "en": [.08, .40]},
            {"t": "subes*.85 > una*.5 > mano*1.5", "en": [.10, .17]},
            {"t": "luego*.62 un*.5 |.05 pie*1.7", "en": [.64, .505]},
            {"t": "luego*.62 ^la*.42 |.07 otra*1.0 |.13 mano*1.4", "en": [.42, .60]},
            {"t": "y*.5 cuando*.72 volteas*1.3 |.03 ya*.55 no*.55 ves*1.0 ^a*.5 ^qué*.6 ^le*.5 |.10 tenías*.8 miedo*1.4", "en": [.10, .595]},
            {"t": "tampoco*.8 |.04 subiste*.62 > solo*1.5", "en": [.12, .20]},
            {"t": "alguien*1.0 |.03 tenía*.7 |.0 la*.5 cuerda*1.25", "en": [.09, .59]},
            {"t": "y*.55 entre*.8 |.12 dos*1.6", "en": [.10, .14], "color": NEGRO},
            {"t": "la*.5 pared*.9 |.16 mide*.72 ^la*.45 |.06 mitad*1.4", "en": [.24, .20]},
        ],
        "c": [
            {"t": "todo*1.1 > se*.55 ve*.95 |.31 más*.62 > alto*1.6", "en": [.06, .33], "queda": 1},
            {"t": "desde*.75 > abajo*1.35", "en": [.24, .66]},
            {"t": "desde*.72 el*.5 |.10 suelo*1.45", "en": [.47, .55]},
            {"t": "la*.6 pared*1.7 |-.03 no*.62 te*.45 cabe*1.1 |.10 en*.5 los*.5 ojos*1.35", "en": [.24, .28]},
            {"t": "pero*.62 |.02 nadie*1.45 |.16 sube*.8 |.05 una*.5 pared*.95", "en": [.07, .10]},
            {"t": "subes*.85 > una*.5 > mano*1.4", "en": [.235, .09]},
            {"t": "luego*.62 un*.5 |.05 pie*1.7", "en": [.60, .52]},
            {"t": "luego*.62 ^la*.42 |.08 otra*1.0 |.13 mano*1.4", "en": [.43, .55]},
            {"t": "y*.5 cuando*.72 volteas*1.3 |.03 ya*.55 no*.55 ves*1.0 ^a*.5 ^qué*.6 ^le*.5 |.10 tenías*.8 miedo*1.4", "en": [.08, .54]},
            {"t": "tampoco*.8 |.04 subiste*.62 > solo*1.5", "en": [.08, .14]},
            {"t": "alguien*1.0 |.03 tenía*.7 |.0 la*.5 cuerda*1.25", "en": [.08, .60]},
            {"t": "y*.55 entre*.8 |.12 dos*1.6", "en": [.535, .11], "color": NEGRO},
            {"t": "la*.5 pared*.9 |.16 mide*.72 ^la*.45 |.06 mitad*1.35", "en": [.52, .13]},
        ]},
}

# ------------------------------------------------------------------------------------------------ pieza 2: «Ruido»
# «ruido» cambia de letra cada 2 cuadros mientras el motor suena; al final cicla y se queda quieta: ese es el remate.
# marcas que trae la toma (casco y moto): se difuminan siguiendo su camino, en fracción del clip
CASCO = [[.362, .165, .09, .10], [.505, .70, .13, .15], [.67, .52, .13, .17], [.313, .592, .04, .045]]
MOTO = [{"camino": [[0, .398, .478], [8, .380, .489], [16, .373, .504], [24, .380, .514], [35, .393, .525]], "tam": [.036, .022]},
        {"camino": [[0, .523, .657], [8, .509, .670], [16, .503, .688], [24, .510, .699], [35, .523, .713]], "tam": [.030, .045]},
        {"camino": [[0, .640, .573], [8, .632, .581], [16, .630, .594], [24, .635, .605], [35, .645, .618]], "tam": [.036, .040]}]
RUIDO = {
    "voz": "palabras_ciclo.json",
    "sub": {"cicla": ["ruido"], "cycle_frames": 2, "simbolos": "≋✱✕∿♪"},
    "planos": [
        {"src": "llano", "en": 0.5, "dur": 72, "dice": [(0, "hay un ruido que te calla la cabeza")],
         "h": (.5, .5, 1.0), "v": ([.47, .52], .5, 1.0), "color": TIERRA, "ajuste": {"tono": .3, "sat": .9}},
        {"src": "ojos", "en": 0.0, "dur": 31, "dice": [(0, "te pones el casco")],
         "h": (.35, .365, 2.0), "v": (.385, .37, 1.35), "color": ("#08130d", "#77734c", "#e6d4a2"),
         "ajuste": {"azules": .6, "tono": .2, "sat": 1.0, "tapa": CASCO}},
        {"src": "arranque", "en": 1.0, "dur": 42, "dice": [(0, "y se acaban las llamadas")],
         "h": (.5, .5, 1.0), "v": (.39, .5, 1.0), "color": CONTRALUZ, "ajuste": {"azules": .6, "tono": .15, "sat": 1.0}},
        {"src": "horizonte", "en": 0.2, "dur": 62, "dice": [(0, "no vas a ningún lado"), (1.55, "nomás vas")],
         "h": (.5, .5, 1.0), "v": ([.18, .50], .5, 1.0), "color": ("#14221a", "#87835a", "#e0d0a2"),
         "ajuste": {"azules": .5, "tono": .2, "sat": .8}},
        {"src": "rueda", "en": 0.5, "dur": 48, "dice": [(0, "primero se te cae el lunes")],
         "h": (.5, .5, 1.0), "v": (.30, .5, 1.0), "color": ("#101c16", "#68765c", "#d8cba2"),
         "ajuste": {"azules": .3, "tono": .2, "sat": .75}},
        {"src": "blanco", "en": 0.5, "dur": 28, "dice": [(0, "luego la renta")],
         "h": (.5, .5, 1.0), "v": ([.47, .50], .5, 1.0), "color": SAL, "ajuste": {"tono": .2, "sat": .95}},
        {"src": "sombra", "en": 0.4, "dur": 58, "dice": [(0, "luego eso que dijiste hace diez años")],
         "h": (.5, .5, 1.0), "v": ([.36, .46], .5, 1.0), "color": ("#2a2614", "#8a703e", "#cfb57c"),
         "ajuste": {"azules": .5, "tono": .3, "sat": .85}},
        {"src": "polvo", "en": 1.0, "dur": 50, "dice": [(0, "el polvo se queda con todo")],
         "h": (.5, .5, 1.0), "v": (.25, .5, 1.0), "color": CONTRALUZ, "ajuste": {"azules": .6, "tono": .15, "sat": 1.0},
         "vertical": {"en": 1.75}},
        {"src": "llega", "en": 2.4, "dur": 36, "dice": [(0, "apagas el motor")],
         "h": (.5, .5, 1.0), "v": (.50, .5, 1.0), "color": ("#10190e", "#8a7a4a", "#e2d09c"),
         "ajuste": {"azules": .6, "tono": .15, "sat": 1.0, "tapa": MOTO}},
        {"src": "casco", "en": 1.24, "dur": 30, "vel": -1.0, "dice": [(0, "y el ruido de adentro")],      # al revés: se lo quita
         "h": (.5, .5, 1.0), "v": (.585, .5, 1.0), "color": ("#07120d", "#6e6b48", "#ecd9a6"),
         "ajuste": {"azules": .6, "tono": .18, "sat": 1.0}},
        {"src": "vacio", "en": 0.4, "dur": 62, "dice": [(0.42, "ya no arranca")],
         "h": (.5, .5, 1.0), "v": (.55, .5, 1.0), "color": CONTRALUZ, "ajuste": {"azules": .6, "tono": .15, "sat": 1.0}},
    ],
    "acomodos": {
        "h": [
            {"t": "hay*.7 un*.5 |.05 ruido*1.6 |.10 que*.5 te*.5 calla*1.05 |.02 la*.5 cabeza*1.2", "en": [.60, .47]},
            {"t": "te*.5 pones*.8 |.05 el*.5 casco*1.4", "en": [.075, .52], "color": NEGRO},
            {"t": "y*.5 se*.55 acaban*.85 |.08 las*.5 llamadas*1.1", "en": [.585, .52]},
            {"t": "no*.7 vas*.95 a*.5 |.06 ningún*.75 lado*1.35", "en": [.07, .14], "queda": 1},
            {"t": "nomás*.75 > vas*1.6", "en": [.60, .62], "color": NEGRO},
            {"t": "primero*.75 |.05 se*.5 te*.5 cae*1.0 |.12 el*.5 lunes*1.5", "en": [.60, .12]},
            {"t": "luego*.7 > la*.5 renta*1.5", "en": [.07, .14], "color": NEGRO},
            {"t": "luego*.62 eso*1.1 |.04 que*.5 dijiste*1.0 |.10 hace*.6 diez*.85 |.05 años*1.45", "en": [.60, .30]},
            {"t": "el*.5 polvo*1.3 |.06 se*.5 queda*.8 |.14 con*.55 todo*1.4", "en": [.52, .13]},
            {"t": "apagas*.85 |.05 el*.5 motor*1.35", "en": [.07, .14]},
            {"t": "y*.5 el*.5 ruido*1.6 |.06 de*.5 adentro*.95", "en": [.205, .115], "queda": 1, "cicla_dur": 46,
             "colores": [[0, NEGRO], [30, "#ffffff"]]},
            {"t": "ya*.62 no*.62 |.05 arranca*1.3", "en": [.66, .64]},
        ],
        "v": [
            {"t": "hay*.7 un*.5 |.05 ruido*1.6 |.10 que*.5 te*.5 calla*1.05 |.02 la*.5 cabeza*1.2", "en": [.30, .535]},
            {"t": "te*.45 pones*.7 |.0 el*.45 casco*1.02", "en": [.075, .57], "color": NEGRO},
            {"t": "y*.5 se*.55 acaban*.85 |.08 las*.5 llamadas*1.25", "en": [.09, .635]},
            {"t": "no*.7 vas*.95 a*.5 |.06 ningún*.75 lado*1.35", "en": [.10, .15], "queda": 1},
            {"t": "nomás*.75 > vas*1.6", "en": [.36, .60], "color": NEGRO},
            {"t": "primero*.75 |.05 se*.5 te*.5 cae*1.0 |.12 el*.5 lunes*1.5", "en": [.30, .15]},
            {"t": "luego*.7 > la*.5 renta*1.5", "en": [.10, .17], "color": NEGRO},
            {"t": "luego*.62 eso*1.1 |.04 que*.5 dijiste*1.0 |.10 hace*.6 diez*.85 |.05 años*1.45", "en": [.10, .55]},
            {"t": "el*.5 polvo*1.3 |.06 se*.5 queda*.8 |.14 con*.55 todo*1.4", "en": [.30, .14]},
            {"t": "apagas*.8 |.0 el*.45 motor*1.08", "en": [.08, .145]},
            {"t": "y*.45 el*.45 |.0 ruido*1.3 |.02 de*.45 adentro*.78", "en": [.08, .14], "queda": 1, "cicla_dur": 46,
             "colores": [[0, NEGRO], [30, "#ffffff"]]},
            {"t": "ya*.62 no*.62 |.05 arranca*1.3", "en": [.36, .605]},
        ]},
}

# ------------------------------------------------------------------------------------------------ salida
AILAB = {"font": "Montserrat-ExtraBold.ttf", "tracking": -0.05, "xh": 0.050, "color_cicla": "#ff7a1a",
         "ciclo": ["Montserrat-Black.ttf", "fina", "consola", "Montserrat-BlackItalic.ttf", "blanda", "rotulo"]}

def guarda(nombre, e):
    json.dump(e, open(os.path.join(HERE, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nombre, e["w"], "x", e["h"], round(sum(s["dur"] for s in e["shots"]) / FPS, 1), "s")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", choices=list(FORMATOS))
    a = ap.parse_args()
    for p in (PARED, RUIDO):
        json.dump(voz(frases(p)), open(os.path.join(HERE, p["voz"]), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for fmt, (W, H) in FORMATOS.items():
        if a.formato and fmt != a.formato:
            continue
        tag = {"16:9": "169", "9:16": "916", "1:1": "11"}[fmt]
        guarda("edl_%s.json" % tag, arma(PARED, W, H, {}))
        if fmt != "1:1":
            guarda("edl_ciclo_%s.json" % tag, arma(RUIDO, W, H, RUIDO["sub"]))
            guarda("edl_ailab_%s.json" % tag, arma(RUIDO, W, H, dict(RUIDO["sub"], **AILAB)))
        if fmt == "9:16":
            guarda("edl.json", arma(PARED, W, H, {}))
