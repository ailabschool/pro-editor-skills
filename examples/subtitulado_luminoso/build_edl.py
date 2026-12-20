"""Reconstrucción (15.4 s, 1080x1920, 30 fps) de la capa gráfica del reel DgiUvTtNNJ- con material de dominio público.
Tramos del original que se rehacen con sus tiempos exactos (cuadros del original → cuadros de este EDL):
  T1  0–137   → 0–137    destello de entrada, pastel 80/20 que se barre, guías en codo, etiquetas, subtítulo con acentos
  T2a 175–215 → 138–178  plano medio con rótulo de nombre (barra que crece + mono que se decodifica)
  T2b 216–277 → 179–240  destello, tarjeta-documento que se llena de renglones, palabra con caja roja que barre
  T3  387–434 → 241–288  logo luminoso genérico, frase repartida a todo el ancho, palabra clave roja neón
  T4  577–749 → 289–461  tarjeta de video con borde que se dibuja + palabra roja delante, frase alta, palabra clave
                          en dos tiempos, pastel con porcentajes animados y palabra roja en el subtítulo
Uso:  python3 build_edl.py   →  edl.json + palabras.json      (python3 build_edl.py ailab → versión AI Lab School)
      python3 build_edl.py --formato 16:9   →  edl_169.json (1920x1080, misma capa reacomodada; ver a_169)
"""
import json, os, sys

FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))

# ---- texto propio (español) con tiempos de voz inventados en los cuadros medidos del original
# (palabra, cuadro, marcas)   marcas: i = serif cursiva, r = roja en el subtítulo
FRASES = [
    {"y": 0.654, "fin": 96,  "pal": [("Lo", 0, ""), ("ideal", 5, ""), ("es", 10, ""), ("aprender", 15, "i")]},
    {"y": 0.654, "fin": 113, "pal": [("para", 96, ""), ("no", 100, ""), ("quedarte", 104, "")]},
    {"y": 0.654, "fin": 138, "pal": [("usando", 113, ""), ("IA.", 123, "i")]},
    {"y": 0.663, "fin": 179, "pal": [("cuando", 142, ""), ("la", 149, ""), ("IA", 156, ""), ("recién", 163, ""), ("salió", 170, "")]},
    {"y": 0.654, "fin": 241, "pal": [("ya", 186, ""), ("podías", 192, ""), ("usarla", 198, ""), ("para", 204, ""), ("escribir", 210, ""), ("todo", 216, "")]},
    {"y": 0.374, "fin": 289, "modo": "repartida", "mundo": True,
     "pal": [("hoy", 245, ""), ("todos", 252, ""), ("ya", 258, ""), ("usan", 265, "")]},
    {"y": 0.654, "fin": 343, "salida": 3, "pal": [("a", 292, ""), ("tragar", 296, "")]},
    {"y": 0.443, "fin": 380, "mundo": True, "px": 0.034, "pal": [("La", 346, ""), ("cantidad", 352, ""), ("de", 358, ""), ("IA", 365, "r")]},
    {"y": 0.392, "fin": 431, "modo": "abierta", "mundo": True, "salida": 2,
     "pal": [("que", 380, ""), ("ya", 384, ""), ("usamos", 390, ""), ("en", 395, ""), ("el", 400, "")]},
    {"y": 0.654, "fin": 462, "pal": [("se", 435, ""), ("vuelve", 445, ""), ("menor", 454, "r")]},
]

def capa(preset=None):
    palabras, frases, cursiva, rojas = [], [], [], []
    for fr in FRASES:
        i0 = len(palabras)
        for k, (w, f, m) in enumerate(fr["pal"]):
            nxt = fr["pal"][k + 1][1] if k + 1 < len(fr["pal"]) else fr["fin"]
            palabras.append({"w": w, "s": round(f / FPS, 3), "e": round(min(nxt, f + 12) / FPS, 3)})
            if "i" in m: cursiva.append(len(palabras) - 1)
            if "r" in m: rojas.append(len(palabras) - 1)
        sp = {"desde": i0, "hasta": len(palabras) - 1, "y": fr["y"], "fin": fr["fin"]}
        for k in ("modo", "mundo", "salida", "px"):
            if k in fr: sp[k] = fr[k]
        frases.append(sp)
    json.dump(palabras, open(os.path.join(AQUI, "palabras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    el = [
        # T1 · pastel 80/20 (humano en rojo) con guías en codo
        {"tipo": "pastel", "f0": 22, "f1": 138, "x": 0.519, "y": 0.3035, "r": 0.0885, "aparece": 12,
         "rojo": [[0, 0], [6, 0], [26, 80, "out"]],
         "etiquetas": [{"de": "rojo", "texto": "80%", "f": 13, "dx": 0.38, "dy": 0.27},
                       {"de": "blanco", "texto": "20%", "f": 33, "entrada": 6, "dx": -0.39, "dy": -0.44}]},
        {"tipo": "guia", "f0": 30, "f1": 138, "dibujo": 14, "puntos": [[0.680, 0.2985], [0.7630, 0.2985], [0.7630, 0.1680]],
         "texto": "humano", "f_texto": 44, "entrada_texto": 18, "tx": 0.762, "ty": 0.1570},
        {"tipo": "guia", "f0": 62, "f1": 138, "dibujo": 12, "puntos": [[0.3850, 0.2475], [0.2690, 0.2475], [0.2690, 0.3760]],
         "texto": "IA", "f_texto": 73, "entrada_texto": 4, "tx": 0.268, "ty": 0.4045},
        # T2a · rótulo de nombre (persona inventada)
        {"tipo": "rotulo", "f0": 140, "f1": 179, "nombre": "VALERIA ORTEGA", "cargo": "Fundadora y directora, Nodo IA",
         "x": 0.2028, "y0": 0.4625, "y1": 0.588, "tx": 0.2565, "deco": 13},
        # T2b · tarjeta-documento + palabra con caja roja
        {"tipo": "documento", "f0": 182, "f1": 241, "x": 0.483, "y": 0.1205, "w": 0.474, "h": 0.345, "lineas": 10,
         "f_lineas": 184, "cada": 3.2, "cortas": [3], "entrada": 2, "seed": 3},
        {"tipo": "resaltado", "texto": "guiones", "f0": 216, "f1": 241, "x": 0.484, "y": 0.421, "alto": 0.060, "barrido": 11},
        # T3 · logo genérico, frase repartida, palabra clave neón delante
        {"tipo": "logo", "f0": 242, "f1": 279, "texto": "Lumo", "x": 0.50, "y": 0.300, "w": 0.80, "h": 0.105, "entrada": 4},
        {"tipo": "documento", "estilo": "texto", "f0": 279, "f1": 289, "x": 0.5, "y": 0.235, "w": 0.80, "h": 0.17,
         "lineas": 9, "interlineado": 0.017, "margen_sup": 0.02, "f_lineas": 260, "cada": 0.5, "entrada": 10,
         "opacidad": 0.45, "fundido": [0.7, 1.05], "rayado": 0.05, "z": -2},
        {"tipo": "clave", "texto": "chatbots", "f0": 271, "f1": 289, "x": 0.495, "y": 0.414, "alto": 0.098, "salida": 1, "z": 2},
        # T4 · tarjeta de video con borde que se dibuja + palabra roja delante
        {"tipo": "imagen", "src": "src/computers.mp4", "in": 0.5, "f0": 292, "f1": 343, "x": 0.492, "y": 0.150,
         "w": 0.600, "h": 0.34, "fundido": [0.48, 1.0], "entrada": 2, "borde_dur": 10, "salida": 4},
        {"tipo": "clave", "texto": "relleno", "f0": 320, "f1": 343, "x": 0.50, "y": 0.418, "alto": 0.074, "salida": 4, "z": 2},
        {"tipo": "clave", "palabras": [[405, "proceso"], [410, "creativo"]], "f0": 405, "f1": 431, "x": 0.5, "y": 0.430,
         "alto": 0.074, "espacio": -0.02, "salida": 2},
        {"tipo": "pastel", "f0": 435, "f1": 462, "x": 0.52, "y": 0.290, "r": 0.094, "aparece": 6,
         "rojo": [[0, 51], [26, 61.4, "lin"], [60, 75, "lin"]],
         "etiquetas": [{"de": "blanco", "texto": "{v}%\nIA", "f": 0, "entrada": 3, "dx": -0.47, "dy": -0.28, "px": 0.0250, "esc": [1, 0.8]},
                       {"de": "rojo", "texto": "Humano\n{v}%", "f": 0, "entrada": 3, "dx": 0.45, "dy": 0.40, "px": 0.0235, "esc": [0.85, 1]}]},
    ]
    g = {"type": "sl_capa", "start": 0, "dur": 462, "palabras": "palabras.json", "frases": frases,
         "cursiva": cursiva, "rojas": rojas, "elementos": el,
         # el "mundo" (todo menos subtítulo bajo y rótulo) se aleja con el fondo en los planos generales
         "zoom": [{"f0": 0, "f1": 138, "s": [1.38, 1.0]}, {"f0": 179, "f1": 241, "s": [1.15, 1.0]},
                  {"f0": 241, "f1": 289, "s": [1.148, 1.018]}, {"f0": 289, "f1": 462, "s": [1.12, 1.0]}]}
    if preset:
        g["preset"] = preset
    return g

def edl(preset=None):
    et = {"type": "sl_etalon", "pre": True}
    plato = lambda src, dur, s0, s1, inn=0.0, extra=None: dict({"scene": "sl_plato", "src": src, "in": inn, "dur": dur,
        "cam": {"s": [s0, s1], "ease": "out", "auto_blur": False}, "post": [dict(et)]}, **(extra or {}))
    shots = [
        plato("src/banquero.mp4", 138, 1.38, 1.0, 0.0, {"post": [dict(et), {"type": "sl_destello", "start": 0,
              "curva": [1.0, 1.0, 0.70, 0.24, 0.15, 0.13, 0.07, 0.04]}]}),
        {"src": "src/joven.mp4", "in": 1.0, "dur": 41, "fit": "cover", "look": "none",
         "cam": {"s": [1.10, 1.12], "x": [0.02, 0.02], "y": [0.04, 0.04]},
         "post": [dict(et, lateral=0.30, abajo=[0.62, 0.92], ganancia=0.82, saturacion=0.55),
                  {"type": "sl_destello", "start": 39, "curva": [0.045, 0.37]}]},
        plato("src/escribe.mp4", 62, 1.15, 1.0, 0.0, {"post": [dict(et), {"type": "sl_destello", "start": 0, "curva": [0.95, 0.90, 0.25, 0.08]}]}),
        plato("src/banquero.mp4", 48, 1.148, 1.018, 4.0),
        plato("src/escribe.mp4", 173, 1.25, 1.0, 1.0),
    ]
    for s in shots:
        if "scene" not in s:
            s["post"][0]["pre"] = True
    return {"w": 1080, "h": 1920, "fps": FPS,
            "finish": {"vignette": 0, "grain": 0.02, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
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
    for s in e["shots"]:
        if s.get("scene") == "sl_plato":
            s["mat"] = {"x": 0.68, "w": 0.44, "y": 0.47}
            s["piso"] = {"y": 0.66}
        else:
            s["post"][0]["abajo"] = [0.80, 1.0]
    g = e["gfx"][0]
    g["escala"] = K
    for sp in g["frases"]:
        if sp.get("mundo"):               # frases altas: viven en la zona de gráficos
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
    e = edl(a.preset)
    out = "edl.json"
    if a.formato == "16:9":
        e, out = a_169(e), "edl_169.json"
    json.dump(e, open(os.path.join(AQUI, out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, "listo,", sum(s["dur"] for s in e["shots"]), "cuadros")
