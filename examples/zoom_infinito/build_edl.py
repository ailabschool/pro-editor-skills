"""Reconstrucción completa (23 s, 690 cuadros, 1440×1080, 29.97 fps) del reel Dg3i1LDR2KE: «zoom infinito» de 5 niveles,
látigo, mosaico que se aleja y regresa, ícono que sube, grabación de pantalla de un chat (dibujada por código), destello,
texto en pilas a los lados, palabra gigante entre comillas y cierre. Texto propio sobre aprender IA; las tomas
son la serie de un fotógrafo en la selva (Mixkit; las baja kit/material.py, ver CREDITS.md).

Uso:  python3 build_edl.py            → edl.json        (réplica 4:3 con los tiempos del reel)
      python3 build_edl.py --ailab    → edl_ailab.json  (9:16 AI Lab School: Montserrat, naranja/negro/blanco, CTA)
      python3 build_edl.py --formato 16:9          → edl_169.json        (réplica en 1920×1080)
      python3 build_edl.py --formato 9:16          → edl_916.json        (réplica en 1080×1920)
      python3 build_edl.py --ailab --formato 16:9  → edl_ailab_169.json  (AI Lab School en 1920×1080; --formato 4:3 = nativo)
      python3 ../../kit/proedit.py edl.json out.mp4      (o --still 30 s.png)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else ("9:16" if AILAB else "4:3")
assert FORMATO in ("4:3", "16:9", "9:16"), "--formato 4:3 | 16:9 | 9:16"
VERT, ANCHO = FORMATO == "9:16", FORMATO == "16:9"            # la composición depende del formato, no de la marca
W, H = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FORMATO]
FPS = 29.97
NARANJA = "#ff7a1a"
# Una sola persona en todo el video (el mismo rodaje): el plano principal cambia de toma por sección.
#        toma: (archivo, segundo de entrada, cuadro del video en que empieza esa sección, centro horizontal)
TOMAS = {"rostro": ("src/foto_rostro.mp4", 0.15, 0, 0.55), "gira": ("src/foto_gira.mp4", 0.0, 86, 0.54),
         "perfil": ("src/foto_perfil.mp4", 0.3, 263, 0.56), "cierre": ("src/foto_rostro.mp4", 0.05, 588, 0.55)}
# Las tomas del mirador traen un cielo mucho más azul que el bosque: se les baja saturación y luz para que sea la misma película.
CIELO = [0.55, 0.84]
def celda(n, cx=0.5):
    return {"src": "src/c_%s.mp4" % n, "cx": cx, **({"tono": CIELO} if n in ("mirador", "ladera", "contrapicado", "cielo", "sendero") else {})}
CELDAS = [celda("mirador", .62), celda("caida"), celda("lentes", .30), celda("tronco", .55), celda("cielo", .42), celda("sendero", .42),
          celda("contrapicado"), celda("roca", .62), celda("helecho", .38), celda("botas", .42), celda("ladera", .62), celda("orilla", .5),
          celda("sombra", .58)]

# ---- tipografía: réplica = grotesca Medium apretada (Inter); AI Lab = Montserrat
F_TXT = "ExtraBold" if AILAB else "Inter-SemiBold"
F_SUB = "SemiBold" if AILAB else "Inter-Medium"
F_FIN = "Black" if AILAB else "Inter-Bold"
TR = -0.035 if AILAB else -0.055
def A(h, v):            # valor para 4:3 y 16:9 / valor para 9:16
    return v if VERT else h
def AW(h, v):           # anchos de texto (fracción del ancho): en 16:9 conservan los px del 4:3
    return v if VERT else (round(h * 0.75, 4) if ANCHO else h)
def AX(x):              # posiciones x pegadas a algo centrado: en 16:9 conservan su distancia al centro
    return round(0.5 + (x - 0.5) * 0.75, 4) if ANCHO else x
def hero(f, toma, **k):  # dentro de una sección el plano principal sigue corriendo: no se reinicia en cada corte
    src, ini, f0, cx = TOMAS[toma]
    return {"src": src, "in": round(ini + (f - f0) / FPS, 4), "cx": cx, "cy": 0.47, **k}
def T(**k):
    return {"fuente": F_TXT, "tracking": TR, **k}

# ---------------------------------------------------------------- 1 · ZOOM INFINITO (0–107)
# Cada nivel: `f` = primer cuadro en que el nivel anterior ya se ve encogido (cada 24 cuadros = 0.8 s) y `caja` =
# [cx, cy, escala] donde queda el anterior. Medido: (.25,.24,.149) (.26,.74,.16) (.84,.20,.16) (.80,.70,.16).
niveles = [
    {**hero(0, "rostro"), "zoom": [1.0, 1.0] if VERT else [1.28, 1.08], "zoom_f": [0, 13],
     "textos": [T(lineas=[[["así", 2], ["se", 4, {"dy": 0.07}], ["aprende", 6, {"dy": 0.10}]]], x=0.5, y=0.665, ancho=0.80, sombra=0.5) if VERT else
                T(lineas=[[["así", 2], ["se", 4]], [["aprende", 6]]], ancla="l", x=0.055, y=0.66, ancho=AW(0.30, 0), sombra=0.4)]},
    {"src": "src/cima.mp4", "tono": CIELO, "cx": A(0.46, 0.41), "f": 14, "caja": [0.2497, 0.2393, 0.1492],
     "textos": [T(lineas=[[["un paso", 16]], [["dentro", 20]], [["de otro", 22]]], ancla="l", x=A(0.125, 0.07), y=A(0.50, 0.60),
                  ancho=AW(0.30, 0.42), interlinea=0.80)]},
    {"src": "src/cascada.mp4", "cx": 0.45, "f": 38, "caja": [0.26, 0.74, 0.16],
     "textos": [{"fuente": "InstrumentSerif-Italic.ttf", "tracking": -0.02, "x": A(0.80, 0.66), "y": A(0.46, 0.40),
                 "ancho": AW(0.30, 0.52), "interlinea": 0.74, "sombra": 0.2,
                 "degradado": [[0, NARANJA], [1, "#ffb36b"]] if AILAB else [[0, "#d9b53a"], [0.3, "#6fa94a"], [0.62, "#dcae3c"], [1, "#d8743a"]],
                 "desliza": {"de": [0.22, 0.0], "f": 44, "frames": 7},
                 **({"lineas": [[["PRÁCTICA", 44, {"fuente": "Black", "tracking": -0.03}]], [["infinita", 44]]]} if AILAB else
                    {"lineas": [[["práctica", 44]], [["infinita", 44, {"fuente": "PlayfairDisplay-var.ttf", "tracking": -0.04}]]]})}]},
    {"src": "src/poza.mp4", "f": 62, "caja": [0.84, 0.20, 0.16],
     "textos": [T(lineas=[[["sin", 72], ["prisa", 68]]], x=0.5, y=0.50, ancho=AW(0.72, 0.86), espacio=A(1.5, 0.9))]},
    {**hero(0, "gira"), "zoom": [1.02, 1.02] if not VERT else [1.0, 1.0], "f": 86, "caja": [0.80, 0.70, 0.16],
     "textos": [T(lineas=[[["todos", 86], ["los", 86], ["días", 86]]], x=0.5, y=0.505, ancho=AW(0.445, 0.74))]},
]
zoom = {"scene": "zi_zoom_infinito", "dur": 108, "look": "none", "niveles": niveles, "paso_fps": 12}

# ---------------------------------------------------------------- 2 · LÁTIGO + CABEZA con palabra chica (108–137)
SUB = dict(una=True, fuente=F_SUB, tracking=-0.03, x=0.5, y=0.5, size=A(0.044, 0.026), sombra=0.45)
cabeza1 = {"scene": "zi_cabeza", "dur": 30, "look": "none", **hero(108, "gira"), "zoom": A([1.12, 1.0], [1.0, 1.0]),
           "tin": {"type": "zi_latigo", "frames": 3},
           "textos": [dict(SUB, lineas=[[["primero", 3], ["elige", 8], ["un", 12], ["tema", 16], ["y", 22], ["junta", 24]]])]}

# ---------------------------------------------------------------- 3 · MOSAICO (138–262)
# Curva por defecto = la medida (ZI_MOSAICO_S / ZI_MOSAICO_ROT, 116 cuadros a 15 fps); los 9 cuadros de más son la pausa
# final a pantalla completa con el título ya puesto.
mosaico = {"scene": "zi_mosaico", "dur": 125, "curva_dur": 116, "look": "none", "centro": hero(138, "gira", zoom=[1.0, 1.02]),
           "celdas": CELDAS, "cols": 7, "rows": 7, "separacion": 0.03, "radio": 0.035, "paso_fps": 15, "fondo": "#050505",
           "textos": [dict(SUB, hasta=100, lineas=[[["tus", 0], ["ejemplos", 5], ["entre", 12], ["más", 30], ["mejor", 36],
                                                    ["cada", 60], ["uno", 66], ["suma", 74], ["", 92]]]),
                      T(lineas=[[["un paso", 104], ["a la", 106], ["vez", 108]]], x=0.5, y=0.505, ancho=AW(0.757, 0.86))]}
if AILAB:
    mosaico["textos"].pop()                         # regla de marca: título grande solo en el gancho

# ---------------------------------------------------------------- 4 · LÁTIGO + CABEZA con ícono que sube (263–362)
YI = A(0.80, 0.755)                    # ícono y palabra chica van en el pecho: nunca sobre la cara
ICO1 = {"f": 13, "sube": 22, "x": 0.5, "y": YI, "lado": A(0.175, 0.105), "color": NARANJA if AILAB else "#5b4bdb",
        "glifo": "destello", "cursor": [13, 62], "mueve": [77, A(AX(0.462), 0.43), 5]}
ICO2 = {"f": 79, "pop": 4, "x": A(AX(0.548), 0.59), "y": YI, "lado": A(0.168, 0.10), "color": "#151515" if AILAB else "#12123a",
        "glifo": "Ed", "tinta": "#ffffff" if AILAB else "#9aa0ff", "gira": -7}
cabeza2 = {"scene": "zi_cabeza", "dur": 100, "look": "none", **hero(263, "perfil"), "zoom": A([1.12, 1.02], [1.0, 1.0]),
           "tin": {"type": "zi_latigo", "frames": 3},
           "textos": [dict(SUB, y=YI, hasta=30, sale=[19, 9], lineas=[[["lo", 3], ["que", 7], ["necesitas", 9], ["es", 15]]]),
                      dict(SUB, ancla="l", x=A(0.05, 0.06), size=A(0.030, 0.022), lineas=[[["cuando", 98]]])],
           "iconos": [ICO2, ICO1]}

# ---------------------------------------------------------------- 5 · GRABACIÓN DE PANTALLA dibujada (363–587)
PAL = [["cuando", 0], ["tengas", 5], ["tus", 9], ["clips", 15], ["abre", 35], ["tu", 40], ["asistente", 50], ["arrastra", 55],
       ["todos", 60], ["los", 70], ["clips", 75], ["o", 80], ["fotos", 82], ["y", 90], ["escribe", 95], ["lo", 100], ["que", 105],
       ["quieres", 107], ["con", 119], ["detalle", 131], ["déjalo", 143], ["trabajar", 155], ["un", 159], ["rato", 167],
       ["y", 175], ["listo", 179], ["este", 203], ["es el", 215], ["resultado", 219]]
pantalla = {"scene": "zi_pantalla", "dur": 225, "look": "none", "tin": {"type": "zi_bloques", "frames": 5},
            "lienzo": 1.75, "ui": A(1.35, 1.0), "finish": {"vignette": 0, "grain": 0.006, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "acento": NARANJA if AILAB else "#7a5cff", "saludo": "Buenas tardes, Ana", "modelo": "Lumen 2",
            "miniaturas": CELDAS[:9], "adjuntos": CELDAS[:A(7, 5)],
            "archivos": ["clip-0%d-%s" % (n + 1, t) for n, t in enumerate(["mirador", "cascada", "lentes", "tronco", "cielo", "sendero", "roca"][:A(7, 5)])],
            "pasos_txt": ["Importando los %d clips al proyecto" % A(7, 5), "Armando una composición por toma",
                          "Anidando cada plano dentro del siguiente", "Exportando el resultado"],
            "caja_chat": A([0.27, 0.06, 0.95, 0.88], [0.10, 0.20, 0.93, 0.78]),
            "caja_explorador": A([0.02, 0.2, 0.5, 0.56], [0.03, 0.30, 0.90, 0.50]),
            "camara": A([[0, 1.0, 0.5, 0.5], [45, 1.0, 0.5, 0.5], [58, 1.45, 0.33, 0.43], [88, 1.45, 0.36, 0.43], [100, 1.40, 0.61, 0.42],
                         [128, 1.40, 0.61, 0.42], [140, 1.0, 0.5, 0.5], [224, 1.0, 0.5, 0.5]],
                        [[0, 1.0, 0.5, 0.5], [45, 1.0, 0.5, 0.5], [58, 1.3, 0.36, 0.42], [88, 1.3, 0.40, 0.42], [100, 1.2, 0.52, 0.42],
                         [128, 1.2, 0.52, 0.42], [140, 1.0, 0.5, 0.5], [224, 1.0, 0.5, 0.5]]),
            "vista": {"caja": A([0.24, 0.22, 0.81, 0.79], [0.16, 0.30, 0.62, 0.74]), "niveles": niveles, "f0": 0},
            "textos": [dict(SUB, ancla="l", x=A(0.03, 0.04), y=A(0.5, 0.86), size=A(0.030, 0.024), lineas=[PAL])]}

# Verde del reel medido en la palabra ya compuesta: (49,170,50) → ocre (231,191,24) en la mitad → verde. Aquí va un paso más
# apagado porque el acabado final sube saturación y contraste.
VERDE = [[0, "#4b9440"], [0.30, "#4f9a41"], [0.42, "#a89a3c"], [0.52, "#cf9d35"], [0.62, "#93993d"], [0.73, "#469043"], [1, "#4a9244"]]
# ---------------------------------------------------------------- 6 · DESTELLO + pilas de texto + palabra gigante (588–683)
PILA = dict(fuente=F_TXT, tracking=TR, interlinea=0.80, sale=[23, 6], sombra=0.35)
cta = {"scene": "zi_cabeza", "dur": 96, "look": "none", **hero(588, "cierre"), "zoom": A([1.34, 1.02], [1.0, 1.0]), "zoom_k": 3.0,
       "tin": {"type": "zi_destello", "frames": 5, "corte": 2, "color": "#ffd9b0" if AILAB else "#d8f0a0"},
       "textos": [dict(PILA, ancla="l", x=A(0.069, 0.06), y=A(0.533, 0.60), ancho=AW(0.158, 0.30),
                       lineas=[[["y si", 2]], [["tú", 4]], [["también", 6]]]),
                  dict(PILA, ancla="r", x=A(0.926, 0.94), y=A(0.533, 0.60), ancho=AW(0.150, 0.30),
                       lineas=[[["quieres", 10]], [["aprender", 14]], [["IA", 16]]])],
       "gigante": {"t": "clase", "f": 45, "frames": 4, "ancho": AW(0.474, 0.80), "y": A(0.76, 0.70), "rugoso": 1.0,
                   **({"fuente": "Black", "tracking": -0.04, "degradado": [[0, NARANJA], [0.5, "#ffb04d"], [1, NARANJA]]} if AILAB else {}),
                   **({} if AILAB else {"degradado": VERDE}),
                   "encima": {"t": "comenta", "f": 29, "size": A(0.036, 0.022), "y": A(0.648, 0.622),
                              **({"fuente": "Montserrat-Bold.ttf"} if AILAB else {})}}}

# ---------------------------------------------------------------- 7 · CIERRE: corte a encuadre cerrado + palabra enorme (684–689)
cierre = {"scene": "zi_cabeza", "dur": 6, "look": "none", **hero(684, "cierre"), "zoom": A([1.24, 1.24], [1.0, 1.0]),
          "textos": [dict(fuente=F_FIN, tracking=-0.05, x=0.5, y=0.505, ancho=AW(0.557, 0.84), sombra=0.5, color="#ffffff",
                          lineas=[[["síguenos" if AILAB else "listo", 0]]])]}
if AILAB:
    cierre["dur"] = 30                              # el CTA de seguir se queda 1 s

for sh in (zoom, cabeza1, mosaico, cabeza2, cta, cierre):
    sh["expo"] = [1.02, 1.0]
edl = {"w": W, "h": H, "fps": FPS,
       "finish": {"vignette": 0.22, "grain": 0.018, "bloom": 0.18, "soft": 0.15, "ca": 0, "cap": 1.0, "contrast": 1.08, "saturation": 1.12},
       "shots": [zoom, cabeza1, mosaico, cabeza2, pantalla, cta, cierre]}
nom = "edl_ailab" if AILAB else "edl"
if FORMATO != ("9:16" if AILAB else "4:3"):                 # formato distinto al nativo de la variante
    nom += {"16:9": "_169", "9:16": "_916", "4:3": "_43"}[FORMATO]
out = os.path.join(HERE, nom + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("escrito", out, "· cuadros:", sum(s["dur"] for s in edl["shots"]))
