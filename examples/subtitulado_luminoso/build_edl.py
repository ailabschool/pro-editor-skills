"""«Taller abierto»: clip de podcast de 18 s (540 cuadros, 1080x1920, 30 fps) con la capa gráfica medida en el reel DgiUvTtNNJ-.
El estudio está armado por capas con fotos nítidas de hoy (escena sl_estudio; ver hacer_estudio.py y CREDITS.md). Tramos:
    0–137  general   pastel 80/20 que se barre, guías en codo, etiquetas, subtítulo con acentos
  138–178  medio     rótulo del programa (barra que crece + mono que se decodifica)
  179–240  general   destello, tarjeta-documento que se llena de renglones, palabra con caja roja
  241–302  general   frase repartida, palabra clave neón y fichas de iconos detrás
  303–452  general   tarjeta con foto + palabra roja, frase abierta + clave en dos tiempos, pastel que cuenta
  453–497  medio     remate: frase en cursiva al doble de tamaño que crece despacio
  498–539  negro     quemado de película y marca del programa
La voz es fuera de cuadro: las personas de las fotos escuchan, no «dicen» el texto.
Uso:  python3 build_edl.py   →  edl.json + palabras.json      (python3 build_edl.py ailab → versión AI Lab School)
      python3 build_edl.py --formato 16:9   →  edl_169.json (1920x1080, misma capa reacomodada; ver a_169)
"""
import json, os, sys
from estudio import general, medio

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))
TOTAL = 540

# ---- texto propio (español) con tiempos de voz sobre los cuadros medidos del original
# (palabra, cuadro, marcas)   marcas: i = serif cursiva, r = roja en el subtítulo
FRASES = [
    {"y": 0.654, "fin": 96,  "pal": [("Lo", -6, ""), ("ideal", -5, ""), ("es", 1, ""), ("practicar", 7, "i")]},
    {"y": 0.654, "fin": 113, "pal": [("cuatro", 96, ""), ("veces", 100, ""), ("más", 104, "")]},
    {"y": 0.654, "fin": 138, "pal": [("que", 113, ""), ("leer.", 121, "i")]},
    {"y": 0.663, "fin": 179, "pal": [("Cuando", 142, ""), ("abras", 148, ""), ("un", 154, ""), ("chat", 159, ""), ("nuevo,", 166, "")]},
    {"y": 0.654, "fin": 210, "pal": [("no", 184, ""), ("le", 187, ""), ("pidas", 191, ""), ("la", 196, ""), ("respuesta:", 200, "i")]},
    {"y": 0.654, "fin": 241, "pal": [("pídele", 210, "")]},
    {"y": 0.374, "fin": 303, "modo": "repartida", "mundo": True,
     "pal": [("que", 245, ""), ("te", 251, ""), ("ponga", 257, ""), ("un", 263, "")]},
    {"y": 0.654, "fin": 333, "pal": [("Y", 306, ""), ("luego", 310, ""), ("anota", 316, "")]},
    {"y": 0.654, "fin": 361, "salida": 3, "pal": [("tus", 333, "")]},
    {"y": 0.392, "fin": 411, "modo": "abierta", "mundo": True, "salida": 2,
     "pal": [("Lo", 363, ""), ("que", 367, ""), ("falles", 373, ""), ("hoy", 380, "")]},
    {"y": 0.654, "fin": 453, "pal": [("hasta", 415, ""), ("que", 420, ""), ("hacer", 425, "r"), ("pese", 432, ""), ("más.", 438, "")]},
    {"y": 0.640, "fin": 498, "px": 0.047, "crece": [0.97, 1.05], "pal": [("Aprende", 457, "i"), ("haciendo.", 464, "i")]},
    {"y": 0.695, "fin": 498, "px": 0.025, "pal": [("No", 476, ""), ("mirando.", 481, "")]},
    {"y": 0.488, "fin": 540, "salida": 8, "px": 0.030, "marca": 1, "pal": [("TALLER", 505, ""), ("ABIERTO", 505, "")]},
    {"y": 0.530, "fin": 540, "salida": 8, "px": 0.0165, "marca": 1, "pal": [("Comenta", 510, ""), ("EXAMEN", 510, "r"), ("y", 510, ""), ("síguenos", 510, "")]},
]

def capa(preset=None):
    palabras, frases, cursiva, rojas = [], [], [], []
    for fr in FRASES:
        i0 = len(palabras)
        for k, (w, f, m) in enumerate(fr["pal"]):
            nxt = fr["pal"][k + 1][1] if k + 1 < len(fr["pal"]) else fr["fin"]
            palabras.append({"w": w, "s": round(f / FPS, 3), "e": round(max(min(nxt, f + 12), f + 3) / FPS, 3)})
            if "i" in m: cursiva.append(len(palabras) - 1)
            if "r" in m: rojas.append(len(palabras) - 1)
        sp = {"desde": i0, "hasta": len(palabras) - 1, "y": fr["y"], "fin": fr["fin"]}
        for k in ("modo", "mundo", "salida", "px", "crece", "marca"):
            if k in fr: sp[k] = fr[k]
        frases.append(sp)
    json.dump(palabras, open(os.path.join(AQUI, "palabras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    el = [
        # T1 · pastel 80/20 (hacer en rojo) con guías en codo. Arranca ya visible: el primer cuadro sirve de miniatura
        {"tipo": "pastel", "f0": -6, "f1": 138, "x": 0.519, "y": 0.3035, "r": 0.0885, "aparece": 5,
         "rojo": [[0, 34], [6, 34], [32, 80, "out"]],
         "etiquetas": [{"de": "rojo", "texto": "80%", "f": 26, "dx": 0.38, "dy": 0.27},
                       {"de": "blanco", "texto": "20%", "f": 40, "entrada": 6, "dx": -0.39, "dy": -0.44}]},
        {"tipo": "guia", "f0": 22, "f1": 138, "dibujo": 14, "puntos": [[0.680, 0.2985], [0.7630, 0.2985], [0.7630, 0.1680]],
         "texto": "hacer", "f_texto": 34, "entrada_texto": 14, "tx": 0.762, "ty": 0.1570},
        {"tipo": "guia", "f0": 56, "f1": 138, "dibujo": 12, "puntos": [[0.3850, 0.2475], [0.2690, 0.2475], [0.2690, 0.3760]],
         "texto": "leer", "f_texto": 67, "entrada_texto": 4, "tx": 0.268, "ty": 0.4045},
        # T2a · rótulo del programa
        {"tipo": "rotulo", "f0": 140, "f1": 179, "nombre": "TALLER ABIERTO", "cargo": "Plática completa en el perfil",
         "x": 0.1028, "y0": 0.4625, "y1": 0.588, "tx": 0.1565, "deco": 13},
        # T2b · tarjeta-documento + palabra con caja roja
        {"tipo": "documento", "f0": 182, "f1": 241, "x": 0.483, "y": 0.1205, "w": 0.474, "h": 0.345, "lineas": 10,
         "f_lineas": 184, "cada": 2.6, "cortas": [3], "entrada": 2, "seed": 3},
        {"tipo": "resaltado", "texto": "preguntas", "f0": 214, "f1": 241, "x": 0.484, "y": 0.421, "alto": 0.056, "barrido": 11},
        # T3 · fichas de iconos detrás de la palabra clave neón
        {"tipo": "fichas", "lista": ["duda", "lista", "palomita"], "f0": 266, "f1": 303, "x": 0.5, "y": 0.268, "alto": 0.098, "separa": 0.265, "z": -1},
        {"tipo": "clave", "texto": "examen", "f0": 270, "f1": 303, "x": 0.495, "y": 0.442, "alto": 0.104, "salida": 2, "z": 2},
        # T4 · tarjeta con foto y borde que se dibuja + palabra roja delante
        {"tipo": "imagen", "src": "src/manos.jpg", "f0": 306, "f1": 361, "x": 0.492, "y": 0.140,
         "w": 0.640, "h": 0.34, "fundido": [0.62, 1.0], "entrada": 2, "borde_dur": 10, "salida": 4},
        {"tipo": "clave", "texto": "errores", "f0": 335, "f1": 361, "x": 0.50, "y": 0.418, "alto": 0.090, "salida": 4, "z": 2},
        {"tipo": "clave", "palabras": [[388, "mañana"], [395, "sale"]], "f0": 388, "f1": 411, "x": 0.5, "y": 0.446,
         "alto": 0.074, "espacio": 0.12, "salida": 2},
        {"tipo": "pastel", "f0": 413, "f1": 453, "x": 0.52, "y": 0.290, "r": 0.094, "aparece": 6,
         "rojo": [[0, 50], [40, 80, "inout"]],
         "etiquetas": [{"de": "blanco", "texto": "{v}%\nleer", "f": 0, "entrada": 3, "dx": -0.46, "dy": -0.30, "px": 0.0250, "esc": [1, 0.8]},
                       {"de": "rojo", "texto": "hacer\n{v}%", "f": 0, "entrada": 3, "dx": 0.45, "dy": 0.34, "px": 0.0235, "esc": [0.85, 1]}]},
    ]
    g = {"type": "sl_capa", "start": 0, "dur": TOTAL, "palabras": "palabras.json", "frases": frases,
         "cursiva": cursiva, "rojas": rojas, "elementos": el,
         # el "mundo" (todo menos subtítulo bajo y rótulo) se aleja con el fondo en los planos generales
         "zoom": [{"f0": 0, "f1": 138, "s": [1.20, 1.0], "cy": 0.4}, {"f0": 179, "f1": 241, "s": [1.12, 1.0]},
                  {"f0": 241, "f1": 303, "s": [1.12, 1.0]}, {"f0": 303, "f1": 453, "s": [1.10, 1.0]}]}
    if preset:
        g["preset"] = preset
    return g

def edl(preset=None, v169=False):
    D = lambda ini, curva: {"type": "sl_destello", "start": ini, "curva": curva}
    corte = [0.95, 0.90, 0.25, 0.08]
    shots = [
        general(138, [1.26, 1.0], v169, post=[D(136, [0.045, 0.37])]),
        medio(41, [1.0, 1.035], v169, post=[D(0, [0.90, 0.35, 0.10]), D(39, [0.045, 0.37])]),
        general(62, [1.15, 1.0], v169, fase=200, post=[D(0, corte)]),
        general(62, [1.12, 1.0], v169, fase=260),
        general(150, [1.18, 1.0], v169, fase=330, post=[D(148, [0.045, 0.37])]),
        medio(45, [1.0, 1.05], v169, cerca=True, fase=90, post=[D(0, corte)]),
        {"src": "black", "color": "#050505", "dur": 42, "tin": {"type": "tg_quemado", "frames": 7, "negativo": 0}},
    ]
    assert sum(s["dur"] for s in shots) == TOTAL
    return {"w": 1080, "h": 1920, "fps": FPS,
            "finish": {"vignette": 0, "grain": 0.022, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "gfx": [capa(preset)]}

# ---- 16:9: la misma capa reacomodada. El material va a la derecha y la zona de gráficos (que en vertical vive en el
# tercio de arriba) a la izquierda; el subtítulo baja a y 0.86 y el rótulo queda abajo a la izquierda.
# En horizontal el plugin dibuja con unidad de tamaño = alto·1.6 ("escala"), así que px/alto/r no se tocan.
K = 1.6                                   # escala de tamaños en 16:9
GX, GY = 0.27, 0.40                       # centro de la zona de gráficos en 16:9 (en vertical es x 0.5, y 0.30)
FX = 1080 * (K * 1080 / 1920) / 1920      # 1 de ancho vertical → fracción del ancho horizontal (0.506)
X = lambda x: round(GX + (x - 0.5) * FX, 4)
Y = lambda y: round(GY + (y - 0.30) * K, 4)

def a_169(e):
    e["w"], e["h"] = 1920, 1080
    g = e["gfx"][0]
    for z in g["zoom"]:
        z["cx"], z["cy"] = GX, GY
    g["escala"] = K
    for sp in g["frases"]:
        if sp.get("marca"):               # cierre: centrado
            sp["y"] = {0.488: 0.475, 0.530: 0.560}[sp["y"]]
        elif sp.get("px") == 0.047:       # remate: del lado libre, abajo a la izquierda
            sp["x"], sp["y"] = 0.27, 0.66
        elif sp.get("px") == 0.025:
            sp["x"], sp["y"] = 0.27, 0.755
        elif sp.get("mundo"):             # frases altas: viven en la zona de gráficos
            sp["y"] = Y(sp["y"]); sp["x"] = GX
            if sp.get("modo") == "repartida":
                sp["x0"], sp["x1"] = X(0.12), X(0.88)
        else:
            sp["y"] = 0.86
    for el in g["elementos"]:
        if el["tipo"] == "rotulo":        # posición por defecto del plugin en horizontal (abajo-izquierda)
            for k in ("x", "y0", "y1", "tx"):
                el.pop(k, None)
            continue
        el["x"] = X(el["x"]) if "x" in el else el.get("x")
        if el.get("x") is None: el.pop("x")
        if "y" in el: el["y"] = Y(el["y"])
        if "separa" in el: el["separa"] = round(el["separa"] * FX, 4)
        if "w" in el: el["w"] = round(el["w"] * FX, 4)
        if "h" in el: el["h"] = round(el["h"] * K, 4)
        if "puntos" in el:
            el["puntos"] = [[X(a), Y(b)] for a, b in el["puntos"]]
            el["tx"], el["ty"] = X(el["tx"]), Y(el["ty"])
    return e

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("preset", nargs="?", choices=["ailab"])
    ap.add_argument("--formato", default="9:16", choices=["9:16", "16:9"])
    a = ap.parse_args()
    e = edl(a.preset, a.formato == "16:9")
    out = "edl.json"
    if a.formato == "16:9":
        e, out = a_169(e), "edl_169.json"
    json.dump(e, open(os.path.join(AQUI, out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, "listo,", sum(s["dur"] for s in e["shots"]), "cuadros")
