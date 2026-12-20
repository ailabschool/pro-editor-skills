"""Reconstrucción del estilo «motion tipografía retro editorial» (referencia Dgkd_jJS0pW).
12 tarjetas con los tiempos exactos del original (30 fps, 4:3). Cada tarjeta anota el tramo del original.

  python3 build_edl.py            -> edl.json (paleta del original: dorado sobre negro/azul/rojo/crema/blanco)
  python3 build_edl.py --ailab    -> edl_ailab.json (Versión AI Lab School: Montserrat, naranja, CTA)
  python3 build_edl.py --formato 4:3|16:9|9:16 [--ailab]  -> edl.json (4:3, nativo) · edl_169.json · edl_916.json (y edl_ailab_169/916)
  python3 ../../kit/proedit.py edl.json --still 80 out.png
En 16:9 el EDL es el mismo (el plugin conserva la proporción de las fotos). En 9:16 el plugin lleva x, y al área segura y
mide el texto sobre el lado corto; aquí solo se retocan las piezas que dependían de la distancia entre dos textos: V(4:3, 9:16).
"""
import json, sys

AILAB = "--ailab" in sys.argv
GOLD = "#ff7a1a" if AILAB else "#f2cc52"
BLUE = "#0b0b0b" if AILAB else "#0938c8"       # tarjeta azul rey (en AI Lab: negro)
BLUE2 = "#ff7a1a" if AILAB else "#1f29d6"      # azul del tramo final (en AI Lab: naranja)
RED = "#ff7a1a" if AILAB else "#d11d1a"
CREAM = "#ffffff" if AILAB else "#e9e0b1"
REDTXT = "#ff7a1a" if AILAB else "#d02022"
SHADOW = "#ff7a1a" if AILAB else "#dda23c"
FACE = "Montserrat-ExtraBold" if AILAB else "Fredoka"
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "4:3"
W, H, SUF = {"4:3": (1440, 1080, ""), "16:9": (1920, 1080, "_169"), "9:16": (1080, 1920, "_916")}[FMT]
FPS = 30
def V(a, b):                                      # valor en 4:3 y 16:9 / valor en 9:16
    return b if FMT == "9:16" else a
G_BLACK = {"h": [0.419, 0.835], "v": [0.003, 0.993]}          # guías doradas medidas sobre negro

def card(ref, dur, bg, items, tex="vhs", guides=None, **kw):
    s = {"scene": "re_card", "dur": dur, "bg": bg, "tex": tex, "items": items, "clean": True, "look": "none", "face": FACE, "_ref": ref}
    if guides:
        s["guides"] = guides
    s.update(kw)
    if "push" not in kw:                 # empuje lento: ~5.5 % en toda la tarjeta (medido 5.7-6 %), tope 3 %/s
        s["push"] = round(min(0.03, 0.055 * FPS / dur), 4)
    return s

def w(*pairs, **st):
    """palabras: w(("APRENDER", 2), ("IA", 11))"""
    return [[t, at] + ([st] if st else []) for t, at in pairs]

shots = []

# 0 · destello de 1 cuadro (original f0): fondo dorado + disco azul
shots.append(card("0-0", 1, "#e19839" if not AILAB else "#ff7a1a", [{"type": "disc", "at": 0, "x": 0.5, "y": 0.5, "r": 0.39, "color": "#0f37c2" if not AILAB else "#0b0b0b"}],
                  tex="paper", push=0))

# 1 · azul pintado, bloque centrado entre paréntesis (original f1-30)
shots.append(card("1-30", 30, "#0a2ab0" if not AILAB else "#0b0b0b", [
    {"type": "parens", "at": 0, "x0": 0.115, "x1": 0.885, "y": V(0.5, 0.41), "h": 0.065},
    {"type": "block", "x": V(0.55, 0.5), "y": 0.27, "align": "c", "size": V(0.088, 0.066), "gap": 0.36, "color": "#ffffff", "lines": [
        w(("NO", 0)), w(("CREO", 4)), w(("EN LA", 12), ("IDEA", 16)), w(("DE", 23))]},
    {"type": "sparkle", "at": 7, "x": V(0.335, 0.2), "y": 0.39, "size": 0.035, "dur": 9},
], tex="paint" if not AILAB else "vhs", push=0.03))

# 2 · negro: bloque chico arriba-izquierda + etiqueta y palabra dorada grande abajo-derecha (original f31-94)
shots.append(card("31-94", 64, "#000000", [
    {"type": "block", "x": 0.048, "y": 0.151, "align": "l", "size": 0.061, "gap": 0.27, "lines": [w(("APRENDER", 2)), w(("IA", 11))]},
    {"type": "block", "x": 0.917, "y": 0.50, "align": "r", "lines": [
        {"words": w(("CON", 23), ("SOLO", 32)), "size": 0.045, "gap": 0.42},
        {"words": w(("UN", 43)), "size": 0.113, "gap": 0.16, "color": GOLD},
        {"words": w(("CURSO.", 48)), "size": 0.113, "color": GOLD}]},
    {"type": "sparkle", "at": 43, "x": 0.80, "y": 0.60, "size": 0.035},
    {"type": "sparkle", "at": 52, "x": 0.935, "y": 0.80, "size": 0.028},
], guides=G_BLACK))

# 3 · blanco: dos pares de palabras; la segunda de cada par en rojo cursiva; línea que une el segundo par (f95-150)
shots.append(card("95-150", 56, "#ffffff", [
    {"type": "block", "x": V(0.222, 0.15), "y": V(0.437, 0.44), "align": "l", "size": 0.037, "color": "#000000", "grain": 0, "lines": [
        [["TEORÍA", 3], ["PRÁCTICA", 18, {"color": REDTXT, "italic": True}]]]},
    {"type": "block", "x": V(0.222, 0.15), "y": 0.4895, "align": "l", "size": 0.037, "color": "#000000", "grain": 0, "lines": [[["LENTO", 31]]]},
    {"type": "link", "at": 32, "dur": 11, "x0": V(0.355, 0.33), "y0": V(0.509, 0.5035), "x1": V(0.475, 0.47), "color": REDTXT},
    {"type": "block", "x": V(0.485, 0.485), "y": 0.4895, "align": "l", "size": 0.037, "color": REDTXT, "italic": True, "grain": 0, "lines": [[["RÁPIDO", 43]]]},
], tex="none", grain=False))

# 4 · negro: tres líneas arriba-izquierda + palabra dorada con óvalo a mano y segunda palabra (f151-222)
shots.append(card("151-222", 72, "#000000", [
    {"type": "block", "x": 0.05, "y": 0.196, "align": "l", "size": 0.043, "gap": 0.42, "lines": [
        w(("PORQUE", 2)), w(("NADIE", 15), ("APRENDE", 23)), w(("DE UNA", 35))]},
    {"type": "block", "x": 0.925, "y": 0.588, "align": "r", "size": 0.082, "gap": 0.42, "color": GOLD, "lines": [
        {"words": w(("SOLA", 38)), "dx": -0.012, "oval": {"dur": 6}}, w(("MANERA", 46))]},
    {"type": "sparkle", "at": 47, "x": 0.555, "y": 0.70, "size": 0.03},
], guides=G_BLACK))

# 5 · negro: imagen pop a la izquierda con paralelogramo de color detrás; etiqueta + palabra dorada (f223-256)
shots.append(card("223-256", 34, "#000000", [
    {"type": "pop_image", "at": 0, "src": "src/retrato_bouts.jpg", "x": 0.225, "y": 0.53, "w": 0.45, "h": 0.98, "rz": -1.5, "rise": 7, "rise_from": 0.9,
     "shadow": {"color": "#3d4ee6" if not AILAB else "#ff7a1a", "dx": 0.035, "dy": -0.03, "rz": 5, "sx": 1.04}},
    {"type": "block", "x": 0.535, "y": 0.445, "align": "l", "lines": [
        {"words": w(("PUEDES", 1), ("LEER", 5), ("UN", 10)), "size": 0.027, "gap": 0.55},
        {"words": w(("CLÁSICO", 19)), "size": 0.07, "color": GOLD}]},
], guides={"h": [0.006], "v": []}))

# 6 · azul rey: etiqueta mínima + palabra dorada; foto con sombra dorada desfasada que sube y cambia de foto (f290-338)
shots.append(card("290-338", 49, BLUE, [
    {"type": "pop_image", "at": 1, "srcs": ["src/grabado_erasmo.jpg", "src/retrato_tintoretto.jpg", "src/grabado_pirckheimer.jpg", "src/grabado_taller.jpg"],
     "every": 5, "swap_from": 9, "x": 0.495, "y": 0.585, "w": 0.40, "h": 0.57, "rz": -4, "rise": 9, "rise_from": 0.48, "look": "bw" if AILAB else None,
     "shadow": {"color": SHADOW, "dx": 0.022, "dy": -0.012, "rz": 3}},
    {"type": "block", "x": 0.036, "y": 0.188, "align": "l", "lines": [
        {"words": w(("SER", 0)), "size": 0.02, "gap": 0.5, "color": GOLD},
        {"words": w(("EXPERTO", 11)), "size": 0.078, "color": GOLD}]},
    {"type": "block", "x": 0.93, "y": 0.445, "align": "r", "size": 0.047, "gap": 0.3, "color": GOLD, "lines": [
        w(("Y", 25)), w(("AÚN", 29)), w(("ASÍ", 34)), w(("SER", 39))]},
], guides={"h": [0.30, 0.91], "v": []}))

# 7 · negro: recorte circular que cambia cada 3 cuadros + dos líneas doradas abajo-derecha (f368-397)
shots.append(card("368-397", 30, "#000000", [
    {"type": "circle", "at": 0, "x": 0.30, "y": 0.44, "r": 0.385, "every": 3, "stop": False,
     "srcs": ["src/grabado_imprenta.jpg", "src/mapa_monte.jpg", "src/pintura_musicos.jpg", "src/manuscrito_1.jpg", "src/pintura_segadores.jpg", "src/grabado_taller.jpg",
              "src/retrato_tintoretto.jpg", "src/pintura_cielo.jpg", "src/grabado_erasmo.jpg", "src/manuscrito_2.jpg"]},
    {"type": "block", "x": 0.955, "y": 0.765, "align": "r", "size": 0.062, "gap": 0.3, "color": GOLD, "lines": [
        {"words": w(("ETERNO", 4)), "dx": -0.07}, w(("APRENDIZ", 8))]},
], guides={"h": [], "v": [0.003, 0.73, 0.993]}))

# 8 · rojo: bloque blanco grande arriba-izquierda, columna de iconos, número en cursiva y dos líneas (f437-489)
shots.append(card("437-489", 53, RED, [
    {"type": "icons", "at": 3, "x": V(0.50, 0.5), "r": 0.047, "pitch": 0.093},
    {"type": "block", "x": 0.04, "y": 0.085, "align": "l", "size": V(0.08, 0.058), "gap": 0.36, "color": "#f4efe6", "lines": [
        w(("PUEDES", 1)), w(("PROBAR", 5)), w(("MÁS", 9), ("DE", 12))]},
    {"type": "block", "x": 0.955, "y": 0.64, "align": "r", "color": "#ffffff", "lines": [
        {"words": w(("100", 18)), "size": 0.115, "gap": 0.2, "italic": True},
        {"words": w(("COSAS", 22)), "size": 0.045, "gap": 0.35},
        {"words": w(("DISTINTAS", 28)), "size": 0.045}]},
], tex="paper", guides={"h": [0.345, 0.80], "v": []}, guide_color="#f0a030"))

# 9 · crema: texto rojo chico a la izquierda, línea y palabra roja grande dentro de un óvalo (f544-589)
shots.append(card("544-589", 46, CREAM, [
    {"type": "block", "x": 0.052, "y": V(0.425, 0.30), "align": "l", "size": 0.036, "gap": 0.42, "color": REDTXT, "grain": 0, "lines": [
        w(("ESA", 2), ("ES", 8)), w(("LA", 12), ("GRACIA", 15)), w(("DE", 18), ("SER", 21))]},
    {"type": "link", "at": 25, "dur": 2, "x0": V(0.285, 0.36), "y0": V(0.497, 0.345), "x1": V(0.497, 0.94), "color": REDTXT},
    {"type": "block", "x": 0.94, "y": V(0.438, 0.47), "align": "r", "size": 0.118, "color": REDTXT, "grain": 0.1, "lines": [
        {"words": w(("CURIOSO", 26)), "oval": {"dur": 4}}]},
], tex="paper", guides={"h": [0.003, 0.997], "v": [0.003, 0.997]}, guide_color=REDTXT))

# 10 · negro: ilustración recortada con borde blanco sobre papel dentado + texto dorado/blanco + remate con estrella (f718-763)
shots.append(card("718-763", 46, "#000000", [
    {"type": "cutout", "at": 0, "art": "bulb", "x": 0.76, "y": 0.52, "size": 0.74, "every": 6, "paper": {"x0": 0.46, "color": "#c98a2b"},
     "star": {"r": 0.37, "color": "#d7261e" if not AILAB else "#0b0b0b"}},
    {"type": "block", "x": 0.07, "y": 0.145, "align": "l", "size": 0.052, "gap": 0.3, "color": GOLD, "lines": [w(("UNOS", 3)), w(("DÍAS", 6))]},
    {"type": "block", "x": 0.07, "y": 0.445, "align": "l", "size": V(0.052, 0.044), "gap": 0.3, "color": "#ffffff", "lines": [w(("QUIERES", 12)), w(("UNA", 18))]},
    {"type": "sparkle", "at": 23, "x": 0.045, "y": V(0.69, 0.665), "size": 0.085, "dur": 60, "color": "#d7261e" if not AILAB else "#ffffff"},
    {"type": "block", "x": 0.065, "y": 0.63, "align": "l", "size": V(0.105, 0.082), "color": GOLD, "lines": [w(("¡IDEA!", 23))]},
], guides=None))

# 11 · negro: foto con marco de puntos que cambia cada 3 cuadros; texto dorado; línea hasta una calcomanía (f764-799)
shots.append(card("764-799", 36, "#000000", [
    {"type": "dots_image", "at": 0, "swap_from": 1, "x0": 0.47, "y0": 0.02, "x1": 0.975, "y1": 0.975, "every": 3, "stop": False,
     "color": "#1f3fd6" if not AILAB else "#ff7a1a", "dot": "#7f9bff" if not AILAB else "#0b0b0b",
     "srcs": ["src/pintura_musicos.jpg", "src/pintura_cielo.jpg", "src/manuscrito_2.jpg", "src/pintura_segadores.jpg", "src/grabado_imprenta.jpg", "src/mapa_monte.jpg"]},
    {"type": "block", "x": V(0.085, 0.05), "y": 0.375, "align": "l", "size": V(0.066, 0.054), "gap": 0.36, "color": GOLD, "lines": [w(("OTROS", 1)), w(("DÍAS", 4)), w(("CALMA", 10))]},
    {"type": "link", "at": 5, "dur": 18, "x0": V(0.265, 0.33), "y0": V(0.505, 0.47), "x1": 0.70, "y1": 0.52, "color": "#d8d8d8"},
    {"type": "sticker", "at": 1, "x": 0.725, "y": 0.525, "r": 0.085, "color": "#f08a1c"},
]))

# 12 · azul: tarjeta pop por código que cambia de paleta cada 3 cuadros; recorte circular que sale de detrás (f1135-1179)
shots.append(card("1135-1179", 45, BLUE2, [
    {"type": "block", "x": 0.425, "y": V(0.425, 0.45), "align": "l", "size": V(0.05, 0.03), "gap": 0.36, "color": "#ffffff", "lines": [w(("PORQUE", 4)), w(("TÚ", 10))]},
    {"type": "circle", "at": 19, "x": 0.49, "y": 0.49, "r": 0.2, "every": 3, "stop": False, "slide": 4, "slide_dx": 0.12, "ring": None,
     "srcs": ["src/mapa_monte.jpg", "src/pintura_cielo.jpg", "src/grabado_taller.jpg", "src/pintura_musicos.jpg"]},
    {"type": "pop_tile", "at": 0, "x": 0.29, "y": 0.49, "size": 0.40, "every": 3},
    {"type": "block", "x": 0.215, "y": 0.745, "align": "l", "size": 0.058, "color": "#ffffff", "lines": [w(("Y", 22), ("TU", 27), ("RITMO", 36))]},
], guides={"h": [0.21, 0.865], "v": []}, guide_color="#8fa0ff" if not AILAB else "#ffffff", line_color="#1418a0" if not AILAB else "#d9620f"))

# 13 · negro: tres líneas arriba-izquierda; abajo-derecha dos líneas blancas y palabra dorada entre corchetes (f1180-1264)
shots.append(card("1180-1264", 85, "#000000", [
    {"type": "block", "x": 0.047, "y": 0.205, "align": "l", "size": 0.05, "gap": 0.42, "lines": [
        w(("LOS DOS", 2)), w(("NO ESTÁN", 19)), w(("HECHOS", 31), ("PARA", 37))]},
    {"type": "block", "x": 0.93, "y": 0.505, "align": "r", "lines": [
        {"words": w(("CABER", 43)), "size": 0.047, "gap": 0.45, "color": "#ffffff"},
        {"words": w(("EN LA", 49)), "size": 0.047, "gap": 0.55, "color": "#ffffff", "dx": -0.02},
        {"words": w(("CAJA", 54)), "size": 0.105, "color": GOLD, "dx": -0.035, "brackets": {}}]},
    {"type": "block", "x": V(0.955, 0.965), "y": V(0.676, 0.6156), "align": "r", "size": 0.105, "color": GOLD, "lines": [w((".", 54))]},
    {"type": "block", "x": V(0.592, 0.36), "y": V(0.735, 0.685), "align": "r", "size": 0.04, "color": "#ffffff", "lines": [w(("¡EH!", 59))]},
    {"type": "sparkle", "at": 43, "x": 0.865, "y": 0.50, "size": 0.022},
    {"type": "sparkle", "at": 62, "x": 0.965, "y": 0.81, "size": 0.03},
], guides=G_BLACK))

# 14 · cierre negro liso con marca pequeña centrada (f1265-1339; el original lo sostiene hasta f1394)
brand = {"type": "brand", "at": 0, "x": 0.5, "y": 0.53, "name": "TU MARCA", "tag": "#APRENDE HACIENDO", "fade": 10}
if AILAB:
    brand = {"type": "brand", "at": 0, "x": 0.5, "y": 0.36, "name": "AI LAB SCHOOL", "tag": "#APRENDE IA HACIENDO", "fade": 10, "color": "#ffffff",
             "cta": [["COMENTA «RITMO»", 0.05, "#ff7a1a"], ["Y SÍGUENOS PARA MÁS", 0.032, "#ffffff"]]}
shots.append(card("1265-1339", 75, "#000000", [brand], tex="none", push=0, grain=False))

edl = {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "scanlines": 0}, "shots": shots}
out = ("edl_ailab" if AILAB else "edl") + SUF + ".json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
tot = sum(s["dur"] for s in shots)
print(out, len(shots), "tarjetas,", tot, "cuadros =", round(tot / FPS, 2), "s")
