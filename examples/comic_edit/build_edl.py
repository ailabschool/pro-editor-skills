"""comic-edit · EDL del montaje estilo cómic (16:9, 24 fps, 615 cuadros = 25.6 s).
Cada tramo respeta los tiempos medidos en el reel de referencia (ver references/DduRKPCy5Bd/analisis.md).
Uso: python3 build_edl.py [--ailab]  ->  edl.json | edl_ailab.json
     python3 build_edl.py [--ailab] --formato 9:16  ->  edl_916.json | edl_ailab_916.json (1080x1920, recompuesto: ver VERTICAL)
Todo el texto es propio (IA / aprendizaje). Personas: «Using the Bank» (1947, dominio público)."""
import json, sys
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
V916 = FORMATO == "9:16"
ROJO = "#ff7a1a" if AILAB else "#e5322a"
AMAR = "#ffffff" if AILAB else "#f6a31c"
FNT_T = "Black" if AILAB else "Anton"           # título condensado (Montserrat Black en la versión AI Lab School)
FNT_R = "ExtraBold" if AILAB else "Bangers"     # rótulo de las cajas
CAB = "AI LAB SCHOOL" if AILAB else "LA GACETA IA"

def caja(txt, x, y, f, rz=-6, px=.05, fill=None):
    return {"txt": txt, "x": x, "y": y, "f": f, "rz": rz, "px": px, "fill": fill or AMAR, "fnt": FNT_R}

shots = []
# 1 · apertura: dos planos de periódico (24 + 26 cuadros), luz cálida que crece
shots.append({"scene": "ce_periodicos", "dur": 24, "luz": [.0, .75],
              "paginas": [{"cabecera": CAB, "titular": "LA IA YA ESTÁ AQUÍ", "foto": "src/crowd.mp4",
                           "x": .62, "y": .64, "s": 1.15, "ds": .30, "rz": -6, "drz": -7, "rx": 24, "ry": -10, "dx": -.07, "dy": -.05}]})
shots.append({"scene": "ce_periodicos", "dur": 26, "luz": [.5, 1.1],
              "paginas": [{"cabecera": CAB, "titular": "¿Y TÚ YA LA USAS?", "foto": "src/factory.mp4", "seed": 3,
                           "x": .46, "y": .70, "s": 1.4, "ds": .30, "rz": 7, "drz": 8, "rx": 20, "ry": 8, "dx": .08, "dy": -.06}]})
# 2 · emblema que se enciende sobre negro (36)
shots.append({"scene": "ce_emblema", "dur": 36, "enciende": [0, 24], "color": "#ff7a1a" if AILAB else "#36718a",
              "tin": {"type": "fade", "frames": 3}})
# 3 · página de cómic (72): viñeta enmarcada 0–20, látigo 21–26, viñetas inclinadas con cajas 27–72
shots.append({"scene": "ce_pagina", "dur": 72, "papel": "#fdf6c7", "cada": 2,
  "vinetas": [
    {"rect": [.06, .08, .40, .62], "src": "src/joven.mp4", "matte": "src/joven_matte.mp4", "fondo": "#1d4fd0", "osc": .25,
     "contorno": [ROJO], "desfase": [-.02, .0], "sujeto": ["#2a0a10", "#ffd9c2"], "cx": .45, "cy": .4, "zoom": 1.05, "borde": .010, "irregular": .0},
    {"rect": [.50, .06, .74, .60], "src": "src/mujer.mp4", "matte": "src/mujer_matte.mp4", "fondo": "bn", "celda": 13,
     "contorno": [ROJO], "sujeto": ["#200812", "#ffe2d0"], "cx": .30, "cy": .45, "zoom": 1.25},
    {"rect": [.76, .04, .98, .56], "src": "src/camisa.mp4", "fondo": "bn", "celda": 13, "cx": .4},
    {"rect": [.46, .64, .80, .97], "src": "src/mayor.mp4", "matte": "src/mayor_matte.mp4", "fondo": "bn", "celda": 13,
     "contorno": ["#1d6fe8"], "sujeto": ["#1a0a10", "#ffe2d0"], "cx": .5, "cy": .5, "zoom": 1.2},
    {"rect": [.06, .68, .42, .97], "src": "src/computers.mp4", "fondo": "#f2c21a", "celda": 13},
  ],
  "cajas": [caja("APRENDE CON IA", .615, .49, 33, -8, .034), caja("SIN ESCRIBIR CÓDIGO", .66, .72, 57, 5, .034),
            caja("PASO A PASO", .86, .40, 44, -4, .034)],
  "camara": [{"f": 0, "cx": .23, "cy": .35, "s": 1.45, "rz": 0, "rx": 0},
          {"f": 12, "cx": .23, "cy": .37, "s": 1.22, "rz": -1, "rx": 0, "ease": "out"},
          {"f": 20, "cx": .27, "cy": .44, "s": 1.08, "rz": -2, "rx": 0, "ease": "linear"},
          {"f": 27, "cx": .60, "cy": .34, "s": 2.5, "rz": 7, "rx": 14, "ease": "inout"},
          {"f": 54, "cx": .66, "cy": .42, "s": 3.0, "rz": 12, "rx": 14, "ease": "linear"},
          {"f": 60, "cx": .64, "cy": .80, "s": 2.5, "rz": -7, "rx": 12, "ease": "inout"},
          {"f": 71, "cx": .68, "cy": .84, "s": 2.8, "rz": -11, "rx": 12, "ease": "linear"}]})
# 4 · página que gira y aterriza sobre rojo (36)
shots.append({"scene": "ce_tarjeta_gira", "dur": 36, "fondo": ROJO, "cabecera": CAB, "titular": "APRENDE HOY", "foto": "src/computers.mp4",
              "llega": 26, "cam": {"s": [1.0, 1.06]}})
# 5 · letras gigantes con video dentro (72), animadas a doses
shots.append({"scene": "ce_tipo_video", "dur": 72, "fondo": ROJO, "cada": 2, "cam": {"s": [1.0, 1.10], "rz": [0, -2.5]}, "rayos": {"f": 34, "cx": .72, "cy": .5},
  "bloques": [
    {"lineas": ["LA IA", "NO TE", "ESPERA"], "fnt": FNT_T, "src": "src/factory.mp4", "tinte": ["#050505", "#d8c0a0"], "ancho": .25,
     "claves": [{"f": 2, "x": .73, "y": 1.25, "s": 1}, {"f": 12, "x": .73, "y": .52, "s": 1, "ease": "out"},
                {"f": 28, "x": .77, "y": .30, "s": 1.08, "ry": -10, "ease": "linear"},
                {"f": 36, "x": .32, "y": .46, "s": .95, "rz": 12, "ry": 150, "a": .75, "ease": "inout"},
                {"f": 64, "x": .26, "y": .50, "s": 1.0, "rz": 17, "ry": 158, "a": .75, "ease": "linear"},
                {"f": 71, "x": .10, "y": .52, "s": .9, "rz": 16, "ry": 160, "a": .6, "ease": "inout"}]},
    {"lineas": ["APRENDE", "A USARLA", "HOY"], "fnt": FNT_T, "src": "src/crowd.mp4", "tinte": ["#3a0c10", "#f4efe6"], "ancho": .27,
     "claves": [{"f": 30, "x": 1.2, "y": .75, "s": 1, "rz": 30, "ry": -60}, {"f": 38, "x": .50, "y": .55, "s": 1, "rz": 14, "ry": -32, "ease": "out"},
                {"f": 62, "x": .42, "y": .58, "s": 1.12, "rz": 19, "ry": -26, "ease": "linear"},
                {"f": 70, "x": .22, "y": .60, "s": .95, "rz": 22, "ry": 140, "a": .7, "ease": "inout"}]},
    {"lineas": ["Y TOMA", "LA", "VENTAJA"], "fnt": FNT_T, "src": "src/rocket.mp4", "tinte": ["#0c1a55", "#9cc4ff"], "ancho": .27,
     "claves": [{"f": 62, "x": 1.2, "y": .9, "s": 1, "rz": -30, "ry": -60}, {"f": 71, "x": .52, "y": .55, "s": 1.05, "rz": -18, "ry": -34, "ease": "out"}]},
  ]})
# 6 · visor que se abre (36)
shots.append({"scene": "ce_visor", "dur": 36, "fondo": ROJO, "abre": [2, 28], "escala": [.55, 1.0], "rayos": {"f": 18}})
# 7 · láser que barre de vertical a horizontal (36)
shots.append({"scene": "ce_laser", "dur": 36, "fondo": ROJO,
              "lineas": [{"pivote": [.34, 1.0], "ang": [-80, -4], "f": [0, 34], "ease": "inout"},
                         {"pivote": [.5, .62], "ang": [-2, 1], "f": [30, 35]}]})
# 8 · palabra entre láseres que termina quemada en blanco (36)
shots.append({"scene": "ce_palabra_luz", "dur": 36, "fondo": ROJO, "txt": "IMPARABLE", "fnt": "Black", "quema": 27, "pausa": [19, 27],
              "color": "#ffffff" if AILAB else "#4fb0b5", "borde": "#111111" if AILAB else "#3b3fd0"})
# 9 · tres retratos con tinte plano y etiqueta (25 + 24 + 24)
shots.append({"scene": "ce_retrato", "dur": 25, "src": "src/joven2.mp4", "matte": "src/joven2_matte.mp4", "tinte": "#b0100a" if not AILAB else ROJO, "osc": .08, "cam": {"s": [1.0, 1.07]},
              "sombra": "#111111" if AILAB else "#2a2ad8", "desfase": [-.03, -.01], "cx": .42, "cy": .40, "zoom": 1.25, "pixel": [11, 14],
              "etiqueta": {"txt": "DIEGO, CONTADOR", "x": .70, "y": .48, "fill": AMAR, "fnt": FNT_R, "f": 5}, "entra": 6, "sale": 4})
shots.append({"scene": "ce_retrato", "dur": 24, "src": "src/mujer.mp4", "matte": "src/mujer_matte.mp4", "tinte": "#111111" if AILAB else "#1414d8",
              "sombra": ROJO if AILAB else "#d070e8", "cx": .30, "cy": .40, "zoom": 1.35, "flip": True, "osc": .16, "cam": {"s": [1.0, 1.07]},
              "etiqueta": {"txt": "ANA, MAESTRA", "x": .30, "y": .50, "fill": "#ffffff" if AILAB else "#d060e0", "fnt": FNT_R, "f": 5}, "entra": 6, "sale": 5})
shots.append({"scene": "ce_retrato", "dur": 24, "src": "src/mayor.mp4", "matte": "src/mayor_matte.mp4", "bn": True, "sombra": ROJO,
              "desfase": [.03, -.012], "cx": .5, "cy": .42, "zoom": 1.3, "in": .2, "cam": {"s": [1.0, 1.10], "x": [0, -.02]},
              "etiqueta": {"txt": "DON LUIS, DUEÑO", "x": .30, "y": .36, "fill": ROJO, "fnt": FNT_R, "f": 5}, "entra": 6, "sale": 4})
# 10 · glitch verde/amarillo con aspas y etiqueta que se descifra (49)
shots.append({"scene": "ce_glitch", "dur": 49, "src": "src/mayor.mp4", "matte": "src/mayor_matte.mp4", "in": 1.2, "zoom": 1.3, "cy": .40,
              "papel": ROJO if AILAB else "#12c416", "tinta": "#140802" if AILAB else "#041a06",
              "aspas": {"f": 12, "color": "#ffffff" if AILAB else "#f7e215", "borde": "#111111" if AILAB else "#e8201a"},
              "etiqueta": {"txt": "TU COMPETENCIA", "f_descifra": 24, "dur": 12, "fill": "#ffffff" if AILAB else "#f7e215", "fnt": FNT_R, "y": .25},
              "fallas": [[10, 16], [29, 32], [44, 49]]})
# 11 · mosaico en vitral (36)
shots.append({"scene": "ce_mosaico", "dur": 36, "srcs": ["src/joven.mp4", "src/crowd.mp4", "src/mujer.mp4", "src/factory.mp4", "src/mayor.mp4",
                                                         "src/rocket.mp4", "src/camisa.mp4", "src/computers.mp4", "src/joven2.mp4"],
              "tintes": [["#1a0a08", "#ffd9b8"], ["#08142a", "#bfe0ff"], ["#220a1a", "#ffd0e0"], ["#101010", "#f2f2f2"]],
              "fuga": "#ff7a1a" if AILAB else "#2f6cf0", "giro": [7, -8], "escala": [1.08, .82]})
# 12 · título con degradado detrás de la persona (37)
shots.append({"scene": "ce_titulo_detras", "dur": 37, "src": "src/mayor.mp4", "matte": "src/mayor_matte.mp4", "in": .1, "txt": "IMPARABLE", "fnt": FNT_T,
              "alto": .27, "y": .40, "cx": .5, "cy": .5, "zoom": 1.0, "cam": {"s": [1.0, 1.09]}, "sujeto": ["#14060c", "#ffe6d6"],
              "fondo": ["#000000", "#1a0a00"] if AILAB else ["#0a0626", "#1b1170"],
              "degradado": ["#ffb070", "#ff7a1a"] if AILAB else ["#b9a4ff", "#5a3fd0"], "piso": "#ffffff" if AILAB else "#f4eaff",
              "cambia": {"f": 28, "fondo": [ROJO, "#ffd0a0"] if AILAB else ["#e01828", "#c9a0ff"], "degradado": ["#ffffff", "#ffe0c8"] if AILAB else ["#ff9ab8", "#ffd0e8"]}})
# 13 · cierre: logotipo en tarjeta sobre collage de periódicos (36)
shots.append({"scene": "ce_cierre", "dur": 36, "titulo": "AI LAB SCHOOL" if AILAB else "COMIC EDIT", "fnt": "Black" if AILAB else "Bangers",
              "sub": "COMENTA «CÓMIC» Y SÍGUENOS" if AILAB else "EDICIÓN POR CÓDIGO", "cabecera": CAB,
              "color": ROJO, "sombra": "#111111" if AILAB else "#2440c8",
              "fotos": ["src/crowd.mp4", "src/factory.mp4", "src/computers.mp4"], "luz": .38, "tin": {"type": "flash", "frames": 3}})

def vertical(shots):
    """9:16: el plugin ya mide cajas, títulos, periódicos y viñetas contra el ancho; aquí se recoloca lo que en 16:9
    vive a un costado (todo hacia el centro) y se agranda lo que tiene sitio de sobra a lo alto."""
    al_centro = lambda x, k=.45: round(.5 + (x - .5) * k, 3)
    for s in shots:
        e = s["scene"]
        if e == "ce_periodicos":                       # la página entera, centrada
            for pg in s["paginas"]:
                pg.update(x=al_centro(pg["x"], .3), y=.56, s=pg["s"] * .68, ds=pg["ds"] * .5, dx=pg["dx"] * .5)
        elif e == "ce_pagina":                         # la cámara sigue a la caja de texto de cada viñeta
            c1, c2, c3 = s["cajas"]
            c3.update(x=.615, y=.24, f=44)             # la tercera caja baja a la misma viñeta (en 16:9 va en la de al lado)
            k = s["camara"]
            k[3].update(cx=c1["x"] - .005, cy=.37, s=2.3); k[4].update(cx=c1["x"] + .01, cy=.40, s=2.6)
            k[5].update(cx=c2["x"], cy=.78, s=1.95); k[6].update(cx=c2["x"] + .01, cy=.80, s=2.1)
        elif e == "ce_tipo_video":                     # bloques de letras al doble de ancho y en columna
            for b in s["bloques"]:
                b["ancho"] = round(b["ancho"] * 2.1, 3)
                for c in b["claves"]:
                    if 0 <= c["x"] <= 1:
                        c["x"] = al_centro(c["x"], .5)
            s["rayos"]["cx"] = .6
        elif e == "ce_retrato":                        # etiqueta centrada bajo la cara, dentro del área segura
            s["etiqueta"].update(x=al_centro(s["etiqueta"]["x"], .25), y=.62, px=.07)
        elif e == "ce_glitch":
            s["etiqueta"].update(y=.30, px=.085)
        elif e == "ce_titulo_detras":
            s.update(alto=.24, y=.36)
    return shots

if V916:
    shots = vertical(shots)
edl = {"w": 1080 if V916 else 1920, "h": 1920 if V916 else 1080, "fps": 24,
       "finish": {"vignette": .18, "grain": .03, "bloom": .22, "soft": .45, "ca": .0016, "cap": 1.0, "contrast": 1.06, "saturation": 1.0},
       "shots": shots, "captions": [], "gfx": []}
if AILAB:   # título en pantalla solo en el gancho
    edl["gfx"] = [{"type": "title", "text": "LA IA YA ESTÁ AQUÍ", "start": 4, "dur": 44, "x": .5, "y": .86, "size": .085, "weight": "Black",
                   "color": "#ffffff", "shadow": .04, "fade_in": 3, "fade_out": 4, "over_finish": True}]
    if V916:
        edl["gfx"][0].update(size=.042, y=.74)
out = ("edl_ailab" if AILAB else "edl") + ("_916" if V916 else "") + ".json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros")
