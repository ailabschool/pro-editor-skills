"""Genera edl.json: reconstrucción de 22 s del estilo "tipografía cinética de video-ensayo" (ref. DgrNN8aPHGM).
Texto propio en español; las cifras son inventadas, solo de ejemplo.
  python3 build_edl.py            -> edl.json        (paridad con el original: Inter/Archivo, blanco)
  python3 build_edl.py --ailab    -> edl_ailab.json  (Versión AI Lab School: Montserrat, naranja #ff7a1a, cierre con CTA)
  python3 build_edl.py --formato 9:16 [--ailab]  -> edl_916.json / edl_ailab_916.json  (vertical 1080×1920)
Cada tramo anota entre corchetes los cuadros del original que reproduce."""
import json, sys
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
F = "SemiBold" if AILAB else "Inter-Medium"          # texto chico
FB = "Black" if AILAB else "Inter-SemiBold"          # cifras y palabras gigantes
FX = "ExtraBold" if AILAB else "Archivo-125-800"     # dígitos anchos
AC = "#ff7a1a" if AILAB else "#f6f5f0"               # color de cifras / resaltados
TRK = -0.03 if AILAB else -0.055
NEG = "#07080b"
CALIDO = {"stops": [[0, "#120b07"], [.5, "#a8643a"], [1, "#ffe6c4"]], "mix": .7}
BILLETE = {"stops": [[0, "#050606"], [.6, "#474943"], [1, "#a3a195"]], "mix": 1}
shots, gfx = [], []
def T():
    return sum(s["dur"] for s in shots)
def fila(words, **k):
    d = {"type": "kt_fila", "words": words, "font": F, "tracking": TRK}
    d.update(k)
    return d

# 1 · frase de periódico con palabra resaltada [39–70]
shots.append({"scene": "kt_resalte", "dur": 31, "clean": True, "cada": 2, "flips": [1, 3, 9, 14, 16, 22, 29], "caja_f": 9, "caja_vel": .55,
              "caja": AC if AILAB else "#0b0b0d", "etiqueta": {"t": "sumó"},
              "variantes": [dict(v) for _ in range(3) for v in (
                  {"antes": "estima", "clave": "53 millones", "despues": "de copias", "linea2": "en ingresos", "font": "Inter-Medium"},
                  {"antes": "llegó a", "clave": "53 millones", "despues": "unidades", "linea2": "y ya es un récord histórico", "font": "Inter-SemiBold"},
                  {"antes": "alcanzó", "clave": "53 millones", "despues": "en ventas", "linea2": "abiertos. Sin embargo, el", "font": "Inter-Medium"},
                  {"antes": "y suma", "clave": "53 millones", "despues": "", "linea2": "en una semana", "font": "Inter-SemiBold"},
                  {"antes": "El modelo", "clave": "53 millones", "despues": "de descargas", "linea2": "domina la industria", "font": "PTSerif-Regular"},
                  {"antes": "estima", "clave": "53 millones", "despues": "en un fin", "linea2": "están en laptops", "font": "PTSerif-Bold"})]})

# 2 · fila centrada sobre negro, tamaños mezclados + 1 cuadro en negativo [70–79]
shots.append({"scene": "kt_negro", "dur": 9, "clean": True, "accent": [""] * 8 + ["invert_pure"],
              "gfx": [fila([{"w": "sumó"}, {"w": "53 millones", "big": 2.0, "font": FB, "tracking": -0.065, "color": AC}, {"w": "descargas"}],
                           modo="centro", size=.06, gap=.036)]})

# 3 · caja de imagen que crece + persona recortada con contorno + palabra gigante detrás [79–121]
shots.append({"scene": "kt_detras", "dur": 42, "clean": True, "src": "src/conferencista.mp4", "matte": "src/conferencista_matte.mp4",
              "in": 1.0, "cam": {"s": [1.0, 1.2], "x": [.03, -.03]}, "fondo": "bn", "borde": "#ffc21a", "sujeto_f": 11, "sujeto_look": CALIDO,
              "caja": [[9, .47, .47, .53, .53], [11, .43, .25, .57, .62], [17, .37, .2, .63, .76], [19, .12, .1, .92, .95],
                       [21, .21, .52, .83, .92], [29, .08, .55, .92, .92], [41, .08, .55, .92, .92]],
              "textos": [{"t": "siete", "f": 21, "x": .05, "y": .3, "cap": .2, "font": FB, "color": AC},
                         {"t": "días", "f": 29, "x": .56, "y": .2, "cap": .2, "font": FB, "color": AC}],
              "accent": ["", "invert_pure"] + [""] * 39 + ["invert_pure"],
              "gfx": [fila([{"w": "en", "f": 0}, {"w": "sus", "f": 5}, {"w": "primeros", "f": 9}], modo="centro", size=.06, gap=.03)]})

# 4 · cifra gigante sobre metraje que corta cada 3–5 cuadros [121–180]
t0 = T()
DURS = [3, 2, 3, 2, 3, 3, 2, 3, 2, 2, 3, 2, 5, 3, 3, 4, 3, 2, 3, 2, 3, 1]      # cortes medidos del fondo
for j, d in enumerate(DURS):
    shots.append({"src": ["src/manos_cheque.mp4", "src/oficina.mp4"][j % 2], "in": (j * 1.37) % 6.5, "dur": d, "look": BILLETE,
                  "cam": {"s": [1.5, 1.56]}, "clean": True, "fx": {"dof": {"strength": .5}}})
gfx.append({"type": "kt_cifra", "start": t0, "dur": 59, "cap": .30, "y": .5, "ancho": .935, "color": AC,
            "parts": [{"t": "4", "f": 6, "font": FX}, {"t": ".", "f": 16, "font": FX}, {"t": "7", "f": 22, "font": FX},
                      {"t": " millones", "f": 30, "font": FB, "stretch": True}],
            "arriba": {"t": "Son", "f": 1, "font": F, "color": "#f6f5f0"}, "abajo": {"t": "de consultas.", "f": 43, "font": F, "color": "#f6f5f0"},
            "zoom": [50, 1.14, 9]})

# 5 · cuadrícula de iconos en cascada + palabra estirada + gráfica verde que se dibuja y cae en rojo [226–286]
PTS = [[0, .84], [.05, .72], [.1, .7], [.15, .47], [.2, .5], [.24, .3], [.29, .24], [.33, .1], [.37, .32], [.41, .2],
       [.45, .28], [.49, .26], [.53, .62], [.57, 1.0]]
shots.append({"scene": "kt_negro", "dur": 49, "clean": True,
              "gfx": [{"type": "kt_iconos", "cols": 6, "rows": 3, "box": [.13, .08, .87, .9], "paso": 1, "dispersa": 26, "abre": .5, "deriva": .14, "fuera": 34, "fuera_paso": 1.4},
                      {"type": "kt_cifra", "start": 20, "dur": 22, "cap": .15, "parts": [{"t": "por completo", "f": 0, "font": FB, "stretch": True}]},
                      {"type": "kt_grafica", "start": 30, "frames": 17, "pts": PTS, "caida": 12}],
              "post": [{"type": "kt_glitch", "start": 22, "dur": 27, "fuerza": 1.0}]})
shots.append({"src": "src/cohete.mp4", "in": 2.0, "dur": 11, "clean": True, "cam": {"s": [1.25, 1.3], "x": [.2, .2]},
              "look": {"stops": [[0, "#020203"], [.62, "#3b2a21"], [1, "#ffd39a"]], "mix": .85},
              "gfx": [{"type": "kt_grafica", "frames": 1, "pts": PTS, "caida": 12},
                      fila([{"w": "contrarreloj", "f": 0, "color": "#8fc1e6"}], modo="centro", x=.74, size=.085)],
              "post": [{"type": "kt_glitch", "start": 0, "dur": 3, "fuerza": 1.0}]})

# 6 · texto tipo terminal + sprite de puntos con estela de colores + segundo sprite con estela cálida [286–366]
shots.append({"scene": "kt_negro", "dur": 80, "clean": True,
              "gfx": [{"type": "kt_codigo", "dur": 28, "cursor": [24, 28],
                       "words": [{"w": "todo", "f": 0}, {"w": "por culpa", "f": 8}, {"w": "de", "f": 12}, {"w": "[un]", "f": 18, "color": AC if AILAB else "#35d07f"}]},
                      {"type": "kt_estela", "start": 30, "size": .21, "y": .5, "xk": [[0, .27], [9, .27], [10, .40]], "estela_f": 10, "dx": .027},
                      {"type": "kt_estela", "start": 58, "size": .21, "y": .5, "modo": "solido", "borde": "#ffc21a",
                       "xk": [[0, 1.06], [4, .80], [12, .68], [20, .64]], "estela_f": 12, "dx": .022,
                       "colores": ["#f6f5f0", "#ffc21a", "#ff8a1a", "#e8301a"]}],
              "post": [{"type": "kt_glitch", "start": 30, "dur": 50, "fuerza": .7, "inv": [9, 10, 13, 14, 46, 47, 48, 49], "barras": 2, "bloques": 5}]})

# 7 · fila en cuartos sobre metraje [392–412] y fecha gigante detrás de la persona con trama y contorno [412–442]
shots.append({"src": "src/consola.mp4", "in": 0.5, "dur": 20, "look": "none", "clean": True, "cam": {"s": [1.0, 1.3], "x": [-.04, .05]},
              "gfx": [fila([{"w": "El", "f": 0}, {"w": "día", "f": 6}, {"w": "uno", "f": 14}], modo="cuartos", size=.066)]})
shots.append({"scene": "kt_detras", "dur": 30, "clean": True, "src": "src/conferencista.mp4", "matte": "src/conferencista_matte.mp4",
              "in": 4.0, "cam": {"s": [1.0, 1.12], "x": [.02, -.02]}, "fondo": "trama", "borde": "#ffe21a", "sujeto_look": CALIDO,
              "textos": [{"t": "Marzo", "f": 0, "x": .0, "y": .16, "cap": .21, "font": FB, "mosaico": False},
                         {"t": "12", "f": 14, "x": .78, "y": .16, "cap": .21, "font": FB, "color": AC}],
              "accent": [""] * 26 + ["invert_pure", "", "invert_pure", ""]})

# 8 · logotipo genérico que se arma sobre papel [680–700]
shots.append({"scene": "kt_negro", "dur": 20, "clean": True, "color": "#efede8", "vineta": .25, "accent": [""] * 16 + ["invert_pure", "invert_pure"],
              "gfx": [{"type": "kt_logo", "t": "A1", "sub": "L A B  D E  E J E M P L O", "frames": 20, "cap": .075, "crece": .5,
                       "datos": [{"k": "Modelos", "v": "12", "lado": -1, "f": 8}, {"k": "Usuarios", "v": "53 M", "lado": 1, "f": 11}]}]})

# 9 · panel de video + fila inferior justificada + cifra gigante con palabras chicas debajo [974–1046]
OFI = {"src": "src/oficina.mp4", "in": 0.5, "cam": {"s": [1.05, 1.2], "x": [-.02, .03]}, "look": {"stops": [[0, "#0a0605"], [.5, "#9a5a34"], [1, "#ffd9b0"]], "mix": .55},
       "etq_izq": "Versión laptop", "ins": [[58, 2.5], [69, 4.0], [80, 5.5], [91, 6.2], [97, 6.8], [102, 7.4]]}
shots.append({"scene": "kt_paneles", "dur": 72, "clean": True, "paneles": [dict(OFI, f=-40)],
              "gfx": [fila([{"w": "era", "f": 0, "dim": .6}, {"w": "una", "f": 2}, {"w": "presentación", "f": 8}, {"w": "rota", "f": 16, "dim": .75}],
                           modo="justificado", y=.915, size=.06, dur=32),
                      fila([{"w": "arrastrándose", "f": 0, "dim": .6}, {"w": "a", "f": 10}, {"w": "solo", "f": 12, "dim": .75}],
                           modo="justificado", y=.915, size=.06, start=32),
                      {"type": "kt_cifra", "start": 50, "cap": .41, "y": .5, "x": .537, "ancho": .86, "gap": .03, "color": AC,
                       "parts": [{"t": "2", "f": 0, "font": FB}, {"t": "TPS", "f": 8, "font": FB}]},
                      {"type": "kt_bajo", "start": 50, "y": .707, "size": .058, "font": F,
                       "words": [{"w": "dos", "x": .108, "f": 0}, {"w": "tokens", "x": .34, "f": 6}, {"w": "por", "x": .52, "f": 14}, {"w": "segundo", "x": .715, "f": 18}]}]})

# 10 · tres paneles lado a lado: el tercero entra deslizándose; etiquetas HUD; cifra dentro del panel [1164–1200]
shots.append({"scene": "kt_paneles", "dur": 36, "clean": True,
              "paneles": [dict(OFI, f=-200, bn=.6, etq_der="2 TPS", ins=[]),
                          {"src": "src/manos_cheque.mp4", "in": 2.0, "f": -100, "etq_izq": "Versión nube", "etq_der": {"t": "40 TPS", "f": 112, "teclea": True}, "bn": .9},
                          {"src": "src/consola.mp4", "in": 3.0, "f": 0}],
              "gfx": [fila([{"w": "ya", "f": 0, "dim": .6}, {"w": "superaba", "f": 12}, {"w": "a todos", "f": 32}], modo="justificado", y=.915, size=.06),
                      {"type": "kt_cifra", "start": 24, "cap": .2, "x": .816, "y": .47, "ancho": .25, "color": AC, "parts": [{"t": "30", "f": 0, "font": FB}]},
                      {"type": "kt_bajo", "start": 26, "y": .625, "size": .03, "font": F, "words": [{"w": "tokens", "x": .73, "f": 0}, {"w": "por", "x": .80, "f": 4}, {"w": "segundo", "x": .84, "f": 6}]}]})

# 11 · texto circular que gira alrededor de un punto [1260–1282]
shots.append({"scene": "kt_circular", "dur": 22, "clean": True, "vel": 1.3, "rx": 24, "ry": -22, "escala": [[0, 2.1], [21, 1.45, "linear"]], "y": .47, "font": F, "icono_color": "#ff7a1a" if AILAB else "#d05ad6",
              "anillos": [{"t": "esperar", "r": .44, "size": .27, "ang": 66, "font": FB, "color": AC},
                          {"t": "a", "r": .40, "size": .2, "ang": 335}, {"t": "usuarios", "r": .36, "size": .12, "ang": 255},
                          {"t": "PC", "r": .2, "size": .09, "ang": 185}, {"t": "querían", "r": .13, "size": .05, "ang": 70}]})

# 12 · titular de noticia girado en perspectiva que se acerca, con una palabra en caja [1282–1323]
shots.append({"scene": "kt_titular", "dur": 41, "clean": True, "src": "src/tierra.mp4", "in": 4.0, "font": "ExtraBold" if AILAB else "Archivo-62-800",
              "kicker": "N O T I C I A S", "pie": "E J E M P L O   |   V Í A :  A R C H I V O",
              "lineas": ["MODELO ABIERTO", [{"t": "LLEGA "}, {"t": "A LAPTOPS", "caja": AC if AILAB else "#0b0b0d", "color": "#f6f5f0" if not AILAB else "#0b0b0d"}, {"t": " EN 2027"}]],
              "cam_k": [[0, 2.3, 0, .5, -3, 8, 0], [7, .64, 0, 0, 4, -10, 0, "out_expo"], [10, .62, 0, 0, 0, 0, 0, "linear"],
                        [19, 2.0, .1, .5, 2, -8, 0, "in"], [31, 2.2, -.05, .5, -4, 5, 0, "linear"], [40, 2.5, -.2, .45, -7, 10, 0, "in"]]})

# 13 · fila de cuatro sobre metraje [1326–1344] y palabra gigante con el video dentro de las letras [1344–1360]
shots.append({"src": "src/cohete.mp4", "in": 0.5, "dur": 18, "clean": True, "cam": {"s": [1.0, 1.22], "y": [.03, -.03]},
              "look": {"stops": [[0, "#05070c"], [.6, "#4a5a78"], [1, "#e8d6c8"]], "mix": .55, "gamma": 1.25},
              "gfx": [fila([{"w": "podían", "f": 0}, {"w": "cobrar", "f": 2}, {"w": "dos", "f": 6}, {"w": "veces.", "f": 8}], modo="cuartos", size=.05, sombra=.6)]})
shots.append({"scene": "kt_texto_video", "dur": 16, "clean": True, "src": "src/cohete.mp4", "in": 1.3, "t": "PERO NO", "font": "Black" if AILAB else "Archivo-62-900",
              "accent": [""] * 14 + ["invert_pure"]})

if AILAB:   # cierre: CTA de comentar y seguir (el título en pantalla va solo en el gancho)
    shots.append({"scene": "kt_negro", "dur": 60, "clean": True,
                  "gfx": [{"type": "kt_logo", "t": "AI", "sub": "L A B   S C H O O L", "color": "#f6f5f0", "color_sub": "#ff7a1a", "frames": 60, "cap": .11, "crece": .12, "y": .36},
                          {"type": "kt_barra", "start": 8, "frames": 30, "y": .58, "w": .16, "color": "#ff7a1a", "color2": "#ffb46b"},
                          fila([{"w": "Comenta", "f": 14}, {"w": "AGENTE", "f": 20, "color": "#ff7a1a", "font": "Black"}, {"w": "y", "f": 30}, {"w": "síguenos", "f": 34}],
                               modo="centro", y=.72, size=.07, gap=.022)]})

edl = {"w": 1920, "h": 1080, "fps": 24, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
       "shots": shots, "gfx": gfx}
def vertical(edl):
    """Ajustes de composición para 9:16. El plugin ya mide los tamaños contra el lado corto (1080), reparte en renglones
    las filas que no caben y apila los paneles; aquí solo se recoloca lo que en 16:9 iba lado a lado."""
    edl["w"], edl["h"] = 1080, 1920
    det = [s for s in edl["shots"] if s.get("scene") == "kt_detras"]
    det[0]["textos"][0].update(x=.06, y=.27, cap=.2)          # «siete» arriba y «días» debajo, detrás de la persona
    det[0]["textos"][1].update(x=.36, y=.42, cap=.2)
    det[0]["caja"] = [[9, .44, .47, .56, .53], [11, .36, .3, .64, .6], [17, .25, .22, .75, .7], [19, .06, .14, .94, .86],
                      [21, .1, .5, .9, .84], [29, .05, .52, .95, .86], [41, .05, .52, .95, .86]]
    det[1]["textos"][0].update(x=.05, y=.2, cap=.2)           # «Marzo» arriba, «12» debajo a la derecha
    det[1]["textos"][1].update(x=.6, y=.36, cap=.2)
    pan = [s for s in edl["shots"] if s.get("scene") == "kt_paneles"]
    for s in pan:                                             # paneles apilados en y 0.10–0.68: la fila baja a 0.745
        for g in s["gfx"]:
            if g["type"] == "kt_fila":
                g.update(y=.745, size=.066)
    g1 = {g["type"]: g for g in pan[0]["gfx"] if g["type"] != "kt_fila"}
    g1["kt_cifra"].update(x=.5, y=.37, ancho=.8)              # cifra centrada en el panel único y sus palabras debajo
    g1["kt_bajo"].update(y=.5, size=.05, words=[dict(w, x=x) for w, x in zip(g1["kt_bajo"]["words"], (.11, .29, .53, .68))])
    g2 = {g["type"]: g for g in pan[1]["gfx"] if g["type"] != "kt_fila"}
    g2["kt_cifra"].update(x=.5, y=.575, ancho=.3)             # «30» dentro del tercer panel (el de abajo)
    g2["kt_bajo"].update(y=.645, size=.034, words=[dict(w, x=x) for w, x in zip(g2["kt_bajo"]["words"], (.345, .47, .54))])
    for s in edl["shots"]:
        for g in s.get("gfx", []):
            if g["type"] == "kt_fila" and s.get("scene") != "kt_paneles":
                g["size"] = round(g.get("size", .062) * 1.3, 4)   # filas sueltas: letra 1.3× para leerse en celular
            if g["type"] == "kt_logo":
                g["cap"] = round(g.get("cap", .11) * 1.4, 3)
            if g["type"] == "kt_fila" and g.get("x", .5) > .6:
                g.update(x=.5, y=.69)                         # la palabra que iba a la derecha de la gráfica baja al centro
            if g["type"] == "kt_grafica":                     # la gráfica ocupa la franja central, no todo el alto
                g["pts"] = [[x, .2 + y * .42] for x, y in g["pts"]]
            if g["type"] == "kt_iconos":
                g.update(cols=4, rows=5, celda=1.25)                # retícula 6×3 -> 4×5, celdas con la misma proporción
        if s.get("scene") == "kt_circular":
            s.update(escala=[[0, 1.7], [21, 1.2, "linear"]], y=.45)
        if s.get("scene") == "kt_titular":                    # la tarjeta llena el ancho: escalas a 0.8 de las de 16:9
            s["cam_k"] = [[k[0], round(.56 + (k[1] - .62) * .29, 3), k[2], round(k[3] * .15, 3)] + k[4:] for k in s["cam_k"]]
            s.update(escala_v=1, y_v=1)                       # lejos 0.56 del ancho, cerca 0.96–1.1 (el titular se lee entero)
    return edl

out = "edl_ailab.json" if AILAB else "edl.json"
if FORMATO == "9:16":
    edl, out = vertical(edl), out.replace(".json", "_916.json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T(), "cuadros =", round(T() / 24, 2), "s")
