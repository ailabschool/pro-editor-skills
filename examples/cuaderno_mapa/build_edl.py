"""Reconstrucción COMPLETA del reel «cuaderno + mapa mental dibujado» (referencia DeRmDLWoYI6: 342 cuadros a 30 fps, 11.4 s).

  0-68    gancho: escritorio con mano; frase serif MUY espaciada, una palabra por corte (9-6-6-12-5-5-23 cuadros),
          metida entre capas (detrás del lápiz y de lo que está cerca; delante del resto).
  69-180  mapa mental: 17 "fotos" fijas de la misma hoja, cada una con una palabra más y otro encuadre
          (6-6-9-6-5-7-7-5-9-6-6-6-9-6-6-8-5 cuadros); desde la 12.ª aparecen tachados y al final garabatos.
  181-220 dibujo a lápiz en cámara rápida (vista rasante).
  221-239 macro de ojo cerrado que se abre en el cuadro 10 del plano.
  240-341 cuaderno cenital: la hoja se hace bola (22 cuadros), sale lanzada y revela el dibujo; palabra final de color
          51-71 del plano (21 cuadros, corte seco); 30 cuadros de dibujo solo.

Textos propios (aprender IA). Uso:
  python3 build_edl.py [--ailab] [--traza] && python3 ../../kit/proedit.py edl.json out.mp4
  --ailab  versión AI Lab School: Montserrat en el gancho, palabra final naranja #ff7a1a, lápiz naranja, CTA al final.
  --formato 9:16  escribe edl_916.json / edl_ailab_916.json / edl_traza_916.json (1080x1920). Sin esto (o 16:9): el nativo.
  --traza  variante: en cada foto del mapa la línea y la palabra nuevas se dibujan solas (el original corta en seco).
"""
import json, os, sys, random

AILAB = "--ailab" in sys.argv
TRAZA = "--traza" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
V916 = FORMATO == "9:16"
random.seed(5)

CALIDO = {"stops": [[0, "#030104"], [.22, "#2a0f0a"], [.5, "#a9532a"], [.78, "#e59a68"], [1, "#f7dcc6"]], "mix": 1, "gamma": 1.05}
PIEL = {"stops": [[0, "#050203"], [.3, "#3a170e"], [.62, "#c8683c"], [1, "#f3b48e"]], "mix": 1, "gamma": 1.0}

texto = {"alto": .186, "tracking": .40, "y": .473, "x": .497, "ancho_max": .847, "fuente": "PlayfairDisplay-var.ttf"}
if AILAB:
    texto.update(fuente="Montserrat-ExtraBold.ttf", tracking=.22, alto=.15)
if V916:      # vertical: la palabra se ajusta a 0.86 del ancho; con menos espaciado las palabras largas no quedan chicas
    texto.update(tracking=.14 if AILAB else .24, ancho_max=.86, x=.5, y=.44)

shots = []
# ---------------------------------------------------------------- gancho (0-68)
shots.append({
    "scene": "cm_gancho", "dur": 69, "look": "none", "placa": {"src": "src/mano_escribe_1947.mp4", "in": 0.4, "speed": 1.0, "cam": {"s": [1.0, 1.0], "x": [.0, .0], "y": [.1, .1]}},
    "cadencia": 1, "tinte": CALIDO,
    "luz": {"ang": -150, "lo": .62, "hi": 1.2, "vig": .5},
    "palabras": [[3, "¿QUÉ"], [12, "VAS A"], [18, "APRENDER"], [24, "DE IA"], [36, "ESTE"], [41, "AÑO"], [46, "EN SERIO?"]],
    "texto": texto,
    # la mano que escribe (lo más cercano a cámara) queda DELANTE del texto: banda de brillo dentro de una zona
    "frente": {"tipo": "luma", "lo": .16, "hi": .60, "zona": [[.06, .62], [.30, .53], [.47, .57], [.52, 1.0], [.0, 1.0]],
               "limpia": .012, "suave": .0035},
    "lapiz": {"x": .70, "y": .40, "largo": .30, "grosor": .026, "vel": 10.6, "color": "#ff7a1a" if AILAB else "#8f5fe8"},
})

# ---------------------------------------------------------------- mapa mental (69-180)
N = [("Prompts", .50, .47), ("Agentes", .22, .30), ("Automatizar", .47, .21), ("Imágenes", .71, .34), ("Video", .88, .57),
     ("Voz", .86, .18), ("Código", .63, .10), ("Datos", .38, .08), ("Hojas de\ncálculo", .16, .55), ("Chatbots", .17, .80),
     ("Música", .36, .67), ("Presentar", .63, .88), ("Investigar", .74, .66), ("Marketing", .33, .43), ("Ventas", .57, .64),
     ("Diseño", .34, .91), ("Clases", .47, .78)]
L = [(0, 1, .28), (1, 2, -.25), (2, 3, .3), (3, 4, -.22), (3, 5, .26), (5, 6, -.3), (6, 7, .22), (1, 8, -.3), (8, 9, .25),
     (9, 10, -.28), (10, 11, .3), (4, 12, .24), (0, 13, -.3), (12, 14, .26), (9, 15, -.2), (14, 16, .3)]
mapa = {"fuente": "ShadowsIntoLight.ttf", "size": .027, "grosor": .0021, "papel": "#e3b09a", "negrita": 1, "mesa": "#2b1c18", "op": .94,
        "nodos": [{"t": t, "x": x, "y": y} for t, x, y in N],
        "lineas": [{"de": a, "a": b, "curva": c} for a, b, c in L]}
DUR = [6, 6, 9, 6, 5, 7, 7, 5, 9, 6, 6, 6, 9, 6, 6, 8, 5]
TACH = {11: [2], 12: [2, 3], 13: [2, 3, 12], 14: [0, 2, 3, 12], 15: [0, 2, 3, 5, 12, 13], 16: [2, 4, 12]}
GARAB = {15: [], 16: [0, 3, 5, 13, 14, 10]}
ANCHO = [.35, .35, .37, .35, .38, .36, .35, .35, .37, .36, .38, .40, .38, .42, .46, .50, .64]
for j, d in enumerate(DUR):
    t, x, y = N[j]
    cam = {"x": x + random.uniform(-.035, .035), "y": y + random.uniform(-.03, .03), "ancho": ANCHO[j], "rz": random.uniform(-7, 7)}
    if j == 16:
        cam.update(x=.5, y=.52, rz=-4)
    sh = {"scene": "cm_hoja", "dur": d, "look": "none", "hasta": j + 1, "tachadas": TACH.get(j, []), "garabatos": GARAB.get(j, []),
          "vista": cam, "luz": {"ang": random.choice([-150, -135, -120, -160]), "lo": random.uniform(.42, .56),
                              "hi": random.uniform(1.12, 1.2), "vig": .22}}
    if TRAZA:
        sh["traza"] = [0, d - 2]
    shots.append(sh)

# ---------------------------------------------------------------- dibujo en cámara rápida (181-220)
shots.append({"scene": "cm_dibujo", "dur": 40, "look": "none", "avance": [.5, .8], "seed": 3,
              "luz": {"ang": 150, "lo": .6, "hi": 1.12, "vig": .5}})

# ---------------------------------------------------------------- ojo (221-239)
shots.append({"scene": "cm_ojo", "dur": 19, "look": "none", "placa": {"src": "src/ojo_met_435797.jpg", "cam": {"s": [1.0, 1.0], "x": [0, 0], "y": [0, 0]}}, "tinte": PIEL,
              "ojo": {"cx": .565, "cy": .585, "rx": .225, "ry": .115, "textura": .3, "piel": "#b9682f", "pestana": "#1c0d0a"},
              "abre": 10, "abre_n": 2, "sombra_izq": .30, "luz": {"ang": -20, "lo": .7, "hi": 1.1, "vig": .45}})

# ---------------------------------------------------------------- hoja arrugada que revela el dibujo (240-341)
FIN = "#ff7a1a" if AILAB else "#fdcd0a"
gfx = [{"type": "cm_palabra", "t": "CRITERIO", "start": 51, "dur": 21, "alto": .187, "tracking": .30, "x": .5, "y": .476,
        "ancho_max": .62, "color": FIN, "fuente": "Montserrat-ExtraBold.ttf" if AILAB else "PlayfairDisplay-var.ttf",
        "over_finish": True}]
if V916:
    gfx[0].update(ancho_max=.86, tracking=.14, alto=.13)
if AILAB:
    gfx.append({"type": "cm_palabra", "t": "COMENTA «MAPA» Y SÍGUENOS", "start": 74, "dur": 28, "alto": .034, "tracking": .12,
                "x": .5, "y": .9, "ancho_max": .8, "color": "#ffffff", "fuente": "Montserrat-Bold.ttf", "over_finish": True})
    if V916:  # CTA dentro del área segura de Reels
        gfx[1].update(y=.73, alto=.03, ancho_max=.84, tracking=.08)
shots.append({"scene": "cm_arrugado", "dur": 102, "look": "none", "dibujo": "src/retrato_cma_1916_351.jpg",
              "hasta": 17, "tachadas": TACH[16], "garabatos": GARAB[16], "arruga": [0, 22], "sale": [24, 48],
              "mesa": "#d9966a", "papel": "#cf9d8d", "dib_fuerza": 1.0, "luz": {"ang": 170, "lo": .55, "hi": 1.12, "vig": .55}, "gfx": gfx})

edl = {"w": 1080 if V916 else 1920, "h": 1920 if V916 else 1080, "fps": 30,
       "finish": {"vignette": .35, "grain": .03, "bloom": .12, "soft": .35, "ca": 0, "cap": 1.0, "contrast": 1.06, "saturation": 1.08},
       "cm_mapa": mapa, "shots": shots}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), ("edl_ailab" if AILAB else ("edl_traza" if TRAZA else "edl")) + ("_916" if V916 else "") + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros")
