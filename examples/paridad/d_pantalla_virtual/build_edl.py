#!/usr/bin/env python3
"""EDL del grupo d_pantalla_virtual: tramo 16.125-30.000 s del original (cuadros 387-719, 333 f).
Duraciones = las del original en cuadros (segmentos/seg2.md). Uso: python3 build_edl.py > edl.json   ·   python3 build_edl.py --formato 9:16 > edl_916.json"""
import json, os
S = "/home/claude/demo/src/"
T0 = 387
def F(t): return int(round(t * 24)) - T0

TEAL = {"stops": [[0, "#03070c"], [.3, "#0e1b26"], [.62, "#3d7e97"], [1, "#d4d6d2"]], "mix": .9}
def warm(sh, mid, hi): return {"stops": [[0, sh], [.55, mid], [1, hi]], "mix": 1, "gamma": 1.05}
OV = {"type": "ovalo", "edge": .45}

shots = [
 # 38 podio (18 f): blanco + negativo; telón con marca gigante recortada arriba
 {"src": S + "clip_03_clouds.mp4", "in": 2.0, "dur": 18, "look": TEAL, "cam": {"s": [2.6, 2.6], "y": [-.55, -.55], "x": [.1, .1]},
  "accent": ["white", "invert"],
  "gfx": [{"type": "marca_fondo", "text": "AI LAB SCHOOL", "size": .26, "y": .07},
          {"type": "image_none", "start": 99}],
  "post": [{"type": "pintura", "start": 17, "phase": 0}]},
 # 39 grupo detrás del podio (14 f): estallido de pintura sigue 3 f
 {"src": S + "clip_11_crowd.mp4", "in": 4.0, "dur": 14, "look": TEAL, "cam": {"s": [1.05, 1.05], "y": [.12, .12]},
  "gfx": [{"type": "marca_fondo", "text": "AI LAB SCHOOL", "size": .14, "y": .17}],
  "post": [{"type": "pintura", "start": 0, "phase": 1}]},
 # 40 tarjeta de marca que se decodifica (12 f)
 {"scene": "tarjeta_marca", "dur": 12, "text": "AI LAB\\SCHOOL"},
 # 41 entrevista cálida (25 f), entra por máscara del glifo
 {"src": S + "clip_06_office.mp4", "in": 6.0, "dur": 25, "look": warm("#0b1624", "#845f44", "#d8c8b0"),
  "cam": {"s": [2.6, 2.62], "x": [-.62, -.62], "y": [.22, .22]}, "fx": {"dof": {"strength": .8, "axis": "x", "focus": .62, "width": .4}},
  "tin": {"type": "glifo_mascara", "frames": 2, "cx": .62, "cy": .49}, "post": [OV]},
 # 42-47 cámara virtual sobre la página web (86 f, cortes internos)
 {"scene": "pantalla_virtual", "dur": 86, "accent": ["invert"]},
 # negro 1 f
 {"src": "black", "color": "#09060a", "dur": 1, "clean": True},
 # 48 ventana 4:3 por losetas (25 f)
 {"scene": "ventana_losetas", "dur": 25, "src": S + "clip_07_printing.mp4", "in": 1.0, "crop": [.0, .05, .55, .78],
  "inner_look": warm("#090609", "#5a2e1c", "#d7b2a0")},
 # 49-55 bloque 4:3 a altura completa con bordes difuminados
 {"src": S + "clip_06_office.mp4", "in": 1.0, "dur": 12, "look": warm("#000005", "#3d3f41", "#b9b4b2"), "cam": {"s": [1.05, 1.05]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22}, "post": [{"type": "deslizar"}]},
 {"src": S + "clip_06_office.mp4", "in": 4.0, "dur": 13, "look": warm("#000005", "#5a4436", "#c8b49c"), "cam": {"s": [2.4, 2.4], "x": [.55, .55], "y": [.15, .15]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22}},
 {"src": S + "clip_10_ocean.mp4", "in": 3.0, "dur": 10, "look": warm("#000005", "#0c1e44", "#6c6e6d"), "cam": {"s": [3.0, 3.0], "x": [.3, .3]},
  "fx": {"dof": {"strength": 2.5, "focus": .5, "width": .05}}, "window": {"ar": 1.35, "h": 1.0, "feather": 22}},
 {"src": S + "clip_09_computers.mp4", "in": 2.0, "dur": 13, "look": warm("#000006", "#4a3236", "#9a9093"), "cam": {"s": [1.6, 1.627], "rz": [0, 2.6]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22}},
 {"src": S + "clip_07_printing.mp4", "in": 4.0, "dur": 9, "look": warm("#000006", "#2e3c44", "#c4c6c4"), "cam": {"s": [1.05, 1.05]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22},
  "gfx": [{"type": "rotulo_43", "name": "Ana Ruiz", "x": .135, "y": .83}]},
 {"src": S + "clip_07_printing.mp4", "in": 5.0, "dur": 7, "look": warm("#000005", "#3e3c46", "#cfc7c4"), "cam": {"s": [2.6, 2.54], "x": [.45, .45], "y": [.35, .35]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22}},
 {"src": S + "clip_07_printing.mp4", "in": 4.4, "dur": 9, "look": warm("#000005", "#4a5050", "#c4c6c4"), "cam": {"s": [1.05, 1.05]},
  "window": {"ar": 1.35, "h": 1.0, "feather": 22}},
 # 56-58 ajedrez con HUD (vuelve 16:9)
 {"scene": "ajedrez", "mode": "peones", "dur": 5, "gfx": [{"type": "hud_ajedrez", "arcs": 1, "every": 3, "scan_y": .61}]},
 {"scene": "ajedrez", "mode": "macro", "dur": 17, "gfx": [{"type": "hud_ajedrez", "arcs": 2, "every": 3, "scan_y": .63}]},
 {"scene": "ajedrez", "mode": "rey", "dur": 16},
 # 59 escenario con nombre en pantalla (26 f): blanco + negativo
 {"src": S + "clip_11_crowd.mp4", "in": 8.0, "dur": 26, "look": {"stops": [[0, "#01040a"], [.4, "#0d1c28"], [.8, "#6f7a80"], [1, "#b5ada6"]], "mix": 1},
  "cam": {"s": [1.1, 1.1], "y": [.22, .22]}, "accent": ["white", "invert"],
  "gfx": [{"type": "nombre_pantalla", "text": "Equipo AI LAB", "x": .58, "y": .2, "size": .075}]},
 # 60 presentador en escenario negro (15 f del tramo)
 {"src": S + "clip_07_printing.mp4", "in": 2.0, "dur": 15, "look": warm("#05070e", "#2a2422", "#b09080"),
  "cam": {"s": [2.2, 2.2], "x": [.62, .62], "y": [.35, .35]}, "post": [{"type": "ovalo", "edge": .15, "rx": .45, "ry": .6}]},
]
# limpiar marcador de prueba
shots[0]["gfx"] = shots[0]["gfx"][:1]

C = [("Cuando", 16.167, 1), ("AI LAB", 16.333), ("abrió", 16.833), ("puertas", 17.000),
     ("no", 17.458, 1, .41), ("mostraron", 17.583), ("un", 17.833),
     ("demo", 18.083, 1), ("de", 18.167), ("producto", 18.667),
     ("y", 19.000, 1), ("lanzaron", 19.167), ("catorce", 19.583), ("minutos", 20.167),
     ("de", 20.417, 1), ("cine", 20.667), ("rodado", 21.000),
     ("en", 22.458, 1), ("4:3", 22.750),
     ("que", 23.500, 1), ("te", 23.667), ("hace", 23.917),
     ("irte", 24.000, 1), ("pensando", 24.250), ("así", 24.500),
     ("son", 25.000, 1), ("los", 25.167), ("únicos", 25.417),
     ("adultos", 25.750, 1), ("en", 26.167), ("la", 26.250), ("sala", 26.417),
     ("Y", 26.750, 1), ("nada", 27.000), ("de", 27.167), ("eso", 27.250),
     ("es", 27.667, 1), ("un", 27.750), ("accidente", 27.917),
     ("Mientras", 28.333, 1), ("otros", 28.583), ("gastaron", 29.250),
     ("los", 29.500, 1), ("últimos", 29.583), ("dos", 29.917)]
caps = []
for c in C:
    d = {"f": F(c[1]), "w": c[0]}
    if len(c) > 2: d["new"] = True
    if len(c) > 3: d["y"] = c[3]
    caps.append(d)

edl = {"w": 1920, "h": 1080, "fps": 24,
       "finish": {"vignette": .5, "grain": .035, "bloom": .2, "soft": .45, "ca": .0022, "cap": .9},
       "caption_style": {"size": .061, "weight": "Medium", "color": "#ffffff", "tracking": -0.02, "shadow": 0, "y": .505},
       "shots": shots, "captions": caps}
assert sum(s["dur"] for s in shots) == 333, sum(s["dur"] for s in shots)
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _formato import formato_arg, adaptar, nombre
FMT = formato_arg()          # --formato 16:9 (nativo, edl.json) | 9:16 (edl_916.json)
edl = adaptar(edl, FMT)
print(json.dumps(edl, ensure_ascii=False, indent=1))
