"""Genera el EDL de «Dieciséis amaneceres»: 26 s de tipografía cinética de video-ensayo (estilo medido en DgrNN8aPHGM).
Datos reales con fuente en CREDITS.md (NASA y ESA); todo el material es de la NASA, a color y en alta.
  python3 build_edl.py                        -> edl.json         (16:9)
  python3 build_edl.py --formato 9:16         -> edl_916.json     (vertical 1080×1920)
  python3 build_edl.py --ailab [--formato …]  -> edl_ailab(_916).json  (Montserrat, naranja, cierre con llamado)
Cada tramo dice qué composición del reel reproduce y con qué piezas; para tu video cambia textos, clips y cuadros."""
import json, sys
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
V = FORMATO == "9:16"
F = "SemiBold" if AILAB else "Inter-Medium"          # texto chico
FB = "Black" if AILAB else "Inter-SemiBold"          # cifras y palabras gigantes
FX = "ExtraBold" if AILAB else "Archivo-125-800"     # dígitos anchos
AMB = "#ff7a1a" if AILAB else "#ffb21a"              # único acento: el sol
AZUL = "#3f8cff"                                     # la noche, solo en la gráfica y la estela
BLA, NEG = "#f6f5f0", "#07080b"
TRK = -0.03 if AILAB else -0.055
FRIO = {"stops": [[0, "#04060a"], [.55, "#26323f"], [1, "#a9b4bc"]], "mix": .62}
HONDO = {"stops": [[0, "#030406"], [.6, "#3a4450"], [1, "#c9ccca"]], "mix": .45, "gamma": 1.25}
MATE = {"stops": [[0, "#030303"], [.6, "#57402c"], [1, "#d9c3a8"]], "mix": .2, "gamma": 1.3}
shots, gfx = [], []
def T():
    return sum(s["dur"] for s in shots)
def e(h, v):
    """Valor para 16:9 o para 9:16: cada composición se diseña dos veces."""
    return v if V else h
def fila(words, **k):
    d = {"type": "kt_fila", "words": words, "font": F, "tracking": TRK}
    d.update(k)
    if V and not k.get("fija"):                      # en celular la letra chica va 1.3× más grande
        d["size"] = round(d.get("size", .062) * 1.3, 4)
    d.pop("fija", None)
    return d

# 1 · GANCHO: la cifra sale por detrás del horizonte mientras amanece [reel: título sobre atardecer, 0–1.6 s]
shots.append({"scene": "kt_detras", "dur": 46, "clean": True, "src": "src/amanece.mp4", "matte": "src/horizonte_m.png", "in": .5, "speed": 1.75,
              "cam": {"s": e([1.03, 1.1], [1.0, 1.06]), "y": e(.04, .02), "x": e(0, .06)}, "fondo": "color", "cam_fondo": None,
              "textos": [{"t": "16", "f": -9, "x": e(.335, .17), "y": e(.262, .335), "cap": e(.40, .46), "font": FB, "color": BLA, "sube": [e(.3, .16), 30], "halo": .45}],
              "accent": [""] * 45 + ["invert_pure"],
              "gfx": [fila([{"w": "amaneceres", "f": -3, "font": FB, "tracking": -.05}], modo="centro", y=e(.70, .60), size=e(.13, .105), sombra=.55),
                      fila([{"w": "cada", "f": 12}, {"w": "día", "f": 18}], modo="centro", y=e(.835, .672), size=e(.08, .06), gap=.018, sombra=.7)]})

# 2 · frase de periódico con la clave resaltada y fondo que salta de papel a negro [1.6–2.9 s]
shots.append({"scene": "kt_resalte", "dur": 31, "clean": True, "cada": 2, "flips": [1, 3, 9, 14, 16, 22, 29], "caja_f": 7, "caja_vel": .6,
              "caja": AMB if AILAB else "#0b0b0d", "etiqueta": {"t": "cada"},
              "variantes": [dict(v) for _ in range(3) for v in (
                  {"antes": "rodea la Tierra", "clave": "90 minutos", "despues": "sin parar", "linea2": "a unos 400 kilómetros de altura", "font": "Inter-Medium"},
                  {"antes": "una vuelta en", "clave": "90 minutos", "despues": "y otra más", "linea2": "de día, de noche y de día", "font": "Inter-SemiBold"},
                  {"antes": "tarda solo", "clave": "90 minutos", "despues": "en volver", "linea2": "al mismo lado del planeta", "font": "Inter-Medium"},
                  {"antes": "da la vuelta en", "clave": "90 minutos", "despues": "completa", "linea2": "lo que dura una película", "font": "Inter-SemiBold"},
                  {"antes": "cada órbita dura", "clave": "90 minutos", "despues": "más o menos", "linea2": "y vuelve a empezar", "font": "PTSerif-Regular"},
                  {"antes": "cuenta otros", "clave": "90 minutos", "despues": "de vuelo", "linea2": "sobre mares y desiertos", "font": "PTSerif-Bold"})]})

# 3 · fila de tamaños mezclados sobre negro, con 1 cuadro en negativo [2.9–3.3 s]
shots.append({"scene": "kt_negro", "dur": 12, "clean": True, "accent": [""] * 11 + ["invert_pure"],
              "gfx": [fila([{"w": "cada"}, {"w": "90 minutos", "big": e(2.0, 2.2), "font": FB, "tracking": -0.065, "color": AMB}, {"w": "una vuelta"}],
                           modo="centro", size=.06, gap=.036, interlinea=1.75)]})

# 4 · persona recortada con contorno, ventana que crece y palabras gigantes detrás [3.3–5 s]
CAJA = e([[9, .40, .40, .60, .60], [11, .36, .24, .64, .66], [17, .30, .16, .70, .80], [20, .10, .10, .90, .94], [23, .05, .08, .95, .94], [47, .05, .08, .95, .94]],
         [[9, .36, .42, .64, .56], [11, .28, .34, .72, .62], [17, .2, .24, .8, .72], [20, .08, .15, .92, .86], [23, .05, .13, .95, .88], [47, .05, .13, .95, .88]])
shots.append({"scene": "kt_detras", "dur": 48, "clean": True, "src": "src/astronauta.jpg", "matte": "src/astronauta_m.png",
              "cam": {"s": [1.0, 1.04]}, "cam_sujeto": {"s": e([.80, .86], [.76, .82]), "x": e([.028, .036], [-.02, .0]), "y": e([-.125, -.173], [.125, .095])},
              "fondo_src": "src/nubes.mp4", "fondo_in": .4, "cam_fondo": {"s": [1.3, 1.08], "y": e(0, 0)}, "fondo": "bn", "borde": AMB, "sujeto_f": 5,
              "caja": CAJA,
              "textos": [{"t": "otra", "f": 21, "x": e(.05, .08), "y": e(.34, .235), "cap": e(.17 if AILAB else .198, .27), "font": FB},
                         {"t": "vez", "f": 28, "x": e(.695 if AILAB else .70, .47), "y": e(.34, .37), "cap": e(.17 if AILAB else .198, .27), "font": FB}],
              "accent": ["", "invert_pure"] + [""] * 45 + ["invert_pure"],
              "gfx": [fila([{"w": "y", "f": 0}, {"w": "el Sol", "f": 4}, {"w": "sale", "f": 10}], modo="centro", y=e(.84, .74), size=.07, gap=.03, sombra=.8)]})

# 5 · cifra gigante sobre metraje que corta cada 3–5 cuadros [5–7.5 s]
t0 = T()
DURS = [3, 3, 3, 2, 3, 3, 2, 3, 2, 3, 3, 2, 5, 3, 3, 4, 3, 2, 3, 2, 3, 1]      # cortes medidos del fondo
# primero la Tierra que cambia y, cuando la frase ya está completa, solo la aurora: una imagen limpia detrás de tres tamaños de letra
CL = [("nubes", 0, 1.35), ("costa", .5, 1.5), ("desierto", .2, 1.35), ("sol", .4, 1.35), ("nubes", 1.4, 1.5), ("costa", 1.6, 1.3), ("desierto", 1.8, 1.5)]
for j, d in enumerate(DURS):
    n, a, z = CL[j] if j < len(CL) else ("aurora", [.3, 1.6, 2.7][(j - 7) % 3] + (j - 7) * .03, [1.3, 1.5, 1.15][(j - 7) % 3])
    shots.append({"src": f"src/{n}.mp4", "in": round(a, 2), "dur": d, "look": FRIO,
                  "cam": {"s": [z, z + .05]}, "clean": True, "fx": {"dof": {"strength": .4}, "gain": .85}})
gfx.append({"type": "kt_cifra", "start": t0, "dur": T() - t0, "cap": e(.24, .21), "y": e(.5, .44), "ancho": e(.66, .74), "color": BLA,
            "parts": [{"t": "1", "f": 4, "font": FX, "color": AMB}, {"t": "6", "f": 10, "font": FX, "color": AMB}, {"t": " vueltas", "f": 20, "font": FB, "stretch": True}],
            "arriba": {"t": "Son", "f": 1, "font": F, "color": BLA, "cap": e(.036, .034)}, "abajo": {"t": "en 24 horas.", "f": 36, "font": F, "color": BLA, "cap": e(.036, .034)}, "zoom": [50, 1.12, 9]})

# 6 · dieciséis fotos reales en cascada, que se abren; luego la línea día/noche [9.4–12 s: portadas y gráfica]
import math
N_ONDA = 120                                         # muchos puntos: con pocos la curva se ve quebrada
ONDA = [[round(k / N_ONDA, 4), round(e(.30, .33) - e(.13, .10) * math.sin(2 * math.pi * 2 * k / N_ONDA), 4)] for k in range(N_ONDA + 1)]
TR = [[0, AMB], [30, AZUL], [60, AMB], [90, AZUL]]     # arriba del eje es día; abajo, noche
shots.append({"scene": "kt_negro", "dur": 52, "clean": True,
              "gfx": [{"type": "kt_iconos", "srcs": [f"src/am_{k:02d}.jpg" for k in range(1, 17)], "cols": 4, "rows": 4, "box": e([.17, .06, .83, .94], [.06, .16, .94, .76]),
                       "celda": 1.28, "paso": 1.5, "dispersa": 38, "abre": .5, "deriva": .1, "fuera": 46, "fuera_paso": 2.2},
                      {"type": "kt_cifra", "start": 33, "dur": 19, "cap": e(.17, .15), "y": e(.5, .46), "ancho": .88, "parts": [{"t": "uno tras otro", "f": 0, "font": FB, "stretch": True}]}],
              "post": [{"type": "kt_glitch", "start": 36, "dur": 16, "fuerza": .8}]})
shots.append({"src": "src/sol.mp4", "in": .2, "dur": 36, "clean": True, "look": HONDO, "cam": {"s": e([1.12, 1.22], [1.05, 1.14]), "x": e([-.02, .02], [.17, .14])},
              "gfx": [{"type": "kt_grafica", "frames": 28, "pts": ONDA, "tramos": TR, "grosor": .006},
                      *([{"type": "kt_bajo", "y": .575, "size": .056, "font": FB, "color": c, "words": ws} for c, ws in (      # en vertical, cada palabra bajo su curva
                          (AMB, [{"w": "día", "x": .07, "f": 3}, {"w": "día", "x": .57, "f": 18}]), ("#8fbcff", [{"w": "noche", "x": .295, "f": 11}, {"w": "noche", "x": .79, "f": 26}]))] if V else
                      [fila([{"w": "día", "f": 3, "color": AMB, "font": FB}, {"w": "noche", "f": 11, "color": "#8fbcff", "font": FB}, {"w": "día", "f": 18, "color": AMB, "font": FB},
                            {"w": "noche", "f": 26, "color": "#8fbcff", "font": FB}], modo="cuartos", y=.60, size=.06, sombra=.8)])],
              "post": [{"type": "kt_glitch", "start": 0, "dur": 3, "fuerza": 1.0}]})

# 7 · pregunta de terminal, sol de puntos que persigue a otro y respuesta que se descifra [12–16 s y 37–38 s]
shots.append({"scene": "kt_negro", "dur": 64, "clean": True,
              "gfx": [{"type": "kt_codigo", "dur": 26, "cursor": [22, 26], "words": [{"w": "¿y qué", "f": 0}, {"w": "hora", "f": 6}, {"w": "es", "f": 10}, {"w": "[allá]?", "f": 15, "color": AMB}]},
                      {"type": "kt_estela", "start": 28, "dur": 36, "figura": "sol", "size": .23, "y": e(.42, .40), "xk": [[0, .14], [9, .14], [10, .26]], "estela_f": 10, "dx": .03,
                       "colores": [BLA, "#ffd98a", "#ffb21a", "#ff7a1a", "#d8431f", "#7a2a6a", "#26368f"]},
                      {"type": "kt_estela", "start": 40, "dur": 24, "figura": "sol", "size": .23, "y": e(.42, .40), "modo": "solido", "borde": AZUL,
                       "xk": [[0, 1.06], [4, .84], [12, .74], [20, .70]], "estela_f": 10, "dx": .022, "colores": ["#dfeaff", "#8fbcff", AZUL, "#1e4fa8"]},
                      {"type": "kt_descifra", "start": 38, "dur": 26, "t": "HORA UNIVERSAL|PARA TODOS", "y": e(.70, .58), "size": e(.046, .062), "frames": 16, "cursor": AMB}],
              "post": [{"type": "kt_glitch", "start": 28, "dur": 36, "fuerza": .6, "inv": [10, 11, 34, 35], "barras": 2, "bloques": 4}]})
if V:                                                # en vertical los dos soles van uno bajo el otro
    g = shots[-1]["gfx"]
    g[1].update(y=.33, xk=[[0, .3], [9, .3], [10, .36]]); g[2].update(y=.45)

# 8 · fila en cuartos sobre metraje y fecha gigante detrás de la estación [16–18.4 s]
shots.append({"src": "src/noche.mp4", "in": .3, "dur": 24, "look": "none", "clean": True, "cam": {"s": [1.02, 1.16], "x": e([-.03, .03], [-.05, .02])},
              "gfx": [fila([{"w": "Siempre", "f": 0}, {"w": "hay", "f": 6}, {"w": "alguien", "f": 12}], modo="cuartos", y=e(.5, .66), size=.07, sombra=.9)]})
shots.append({"scene": "kt_detras", "dur": 38, "clean": True, "src": "src/estacion_foto.jpg", "matte": "src/estacion_m.png",
              "cam": {"s": [1.0, 1.05]}, "cam_sujeto": {"s": e([.62, .67], [.52, .57]), "x": e([.05, .04], [.02, .0]), "y": e([.27, .25], [.095, .085]), "rz": e([0, 2.4], [-6, -3])},
              "fondo_src": "src/aurora.mp4", "fondo_in": 1.6, "cam_fondo": {"s": [1.35, 1.15], "y": e(.05, .1)}, "fondo": "color", "borde": AMB, "borde_k": .5,
              "textos": [{"t": "desde", "f": 0, "x": e(.045, .06), "y": e(.17, .185), "cap": e(.13, .13), "font": FB, "mosaico": False},
                         {"t": "2000", "f": 10, "x": e(.045, .06), "y": e(.46, .325), "cap": e(.38 if AILAB else .42, .40), "font": FB, "color": BLA}],
              "accent": [""] * 34 + ["invert_pure", "", "invert_pure", ""]})

# 9 · ficha sobre papel: siglas que se arman con dos datos [8.6–9.4 s]
shots.append({"scene": "kt_negro", "dur": 28, "clean": True, "color": "#efede8", "vineta": .25, "accent": [""] * 25 + ["invert_pure", "invert_pure", ""],
              "gfx": [{"type": "kt_logo", "t": "ISS", "sub": "E S T A C I Ó N  E S P A C I A L", "frames": 28, "cap": e(.2, .19), "crece": .35,
                       "datos": [{"k": "Países", "v": "15", "lado": -1, "f": 7}, {"k": "De punta a punta", "v": "109 m", "lado": 1, "f": 10}]}]})

# 10 · panel de video, fila justificada y cifra gigante con palabras chicas debajo [39–45 s]
yp = e(.915, .745)
shots.append({"scene": "kt_paneles", "dur": 72, "clean": True,
              "paneles": [{"src": "src/desierto.mp4", "in": .1, "f": -40, "cam": {"s": e([1.02, 1.12], [1.0, 1.08])}, "look": MATE, "etq_izq": "De día", "etq_der": "400 km de altura",
                           "ins": [[62, .3], [74, 1.2], [86, 2.0], [92, .8], [98, 2.8], [104, 1.6], [110, 3.2]]}],
              "gfx": [fila([{"w": "abajo", "f": 0, "dim": .6}, {"w": "todo", "f": 3}, {"w": "parece", "f": 8}, {"w": "quieto", "f": 14, "dim": .75}], modo="justificado", y=yp, size=e(.06, .066), dur=30, fija=1),
                      fila([{"w": "arriba", "f": 0, "dim": .6}, {"w": "van", "f": 5}, {"w": "a", "f": 9, "dim": .75}], modo="justificado", y=yp, size=e(.06, .066), start=30, fija=1),
                      {"type": "kt_cifra", "start": 42, "cap": e(.41, .34), "y": e(.45, .37), "x": e(.5, .5), "ancho": e(.84, .8), "gap": .03, "color": BLA,
                       "parts": [{"t": "8", "f": 0, "font": FB, "color": AMB}, {"t": "km/s", "f": 7, "font": FB}]},
                      {"type": "kt_bajo", "start": 42, "y": e(.73, .49), "size": e(.058, .05), "font": F,
                       "words": [{"w": w, "x": x, "f": f} for w, x, f in zip(("ocho", "kilómetros", "por", "segundo"), e((.13, .36, .62, .75), (.11, .27, .55, .67)), (3, 9, 15, 19))]}]})

# 11 · tres paneles: el tercero entra deslizándose, con su cifra [45–51 s]
shots.append({"scene": "kt_paneles", "dur": 44, "clean": True,
              "paneles": [{"src": "src/desierto.mp4", "in": 1.6, "f": -200, "etq_izq": "De día", "bn": .8, "cam": {"s": [1.1, 1.16]}},
                          {"src": "src/costa.mp4", "in": 1.5, "f": -100, "etq_izq": "De noche", "cam": {"s": [1.15, 1.22]}},
                          {"src": "src/amanece.mp4", "in": 2.6, "f": 0, "etq_izq": {"t": "Amanece", "f": 5, "teclea": True}, "cam": {"s": [1.05, 1.1], "y": .04}}],
              "gfx": [fila([{"w": "todo", "f": 0, "dim": .6}, {"w": "en la misma", "f": 8}, {"w": "vuelta", "f": 20}], modo="justificado", y=yp, size=e(.06, .066), fija=1),
                      {"type": "kt_cifra", "start": 24, "cap": e(.2, .16), "x": e(.816, .5), "y": e(.57, .60), "ancho": .25, "color": BLA, "parts": [{"t": "90", "f": 0, "font": FB}]},
                      {"type": "kt_bajo", "start": 26, "y": e(.725, .661), "size": e(.036, .036), "font": F, "words": [{"w": "minutos", "x": e(.775, .43), "f": 0}]}]})

# 12 · texto en órbita alrededor de un punto [52–53.4 s]
shots.append({"scene": "kt_circular", "dur": 26, "clean": True, "vel": 1.5, "rx": 24, "ry": -22, "escala": e([[0, 1.7], [25, 1.12, "linear"]], [[0, 1.6], [25, 1.05, "linear"]]), "y": e(.47, .45),
              "font": F, "icono_color": AMB, "fondo": "#0c1220",
              "anillos": [{"t": "amanece", "r": .44, "size": .25, "ang": 60, "font": FB, "color": AMB}, {"t": "anochece", "r": .44, "size": .2, "ang": 235, "font": FB},
                          {"t": "otra", "r": .27, "size": .11, "ang": 330}, {"t": "vez", "r": .27, "size": .11, "ang": 20}, {"t": "y otra", "r": .16, "size": .07, "ang": 170}]})

# 13 · portada de papel que gira y se acerca, con una palabra en caja [53.4–55 s]
CK = [[0, 2.3, 0, .5, -3, 8, 0], [7, .64, 0, 0, 4, -10, 0, "out_expo"], [12, .62, 0, 0, 0, 0, 0, "linear"], [21, 2.0, .1, .5, 2, -8, 0, "in"], [33, 2.2, -.05, .5, -4, 5, 0, "linear"], [42, 2.5, -.2, .45, -7, 10, 0, "in"]]
s = {"scene": "kt_titular", "dur": 43, "clean": True, "src": "src/am_03.jpg", "font": "ExtraBold" if AILAB else "Archivo-62-800", "acento": 1,
     "kicker": "B I T Á C O R A  D E  Ó R B I T A", "pie": "D A T O :  N A S A", "fondo": "#0c1220",
     "lineas": ["HOY EL SOL SALE", [{"t": "DIECISÉIS", "caja": AMB if AILAB else "#0b0b0d", "color": "#0b0b0d" if AILAB else BLA}, {"t": " VECES"}]], "cam_k": CK}
if V:                                                # la tarjeta llena el ancho: 0.56 lejos, 0.96–1.1 cerca
    s["cam_k"] = [[k[0], round(.56 + (k[1] - .62) * .29, 3), k[2], round(k[3] * .15, 3)] + k[4:] for k in CK]
    s.update(escala_v=1, y_v=1)
shots.append(s)

# 14 · fila de cuatro sobre alguien que saluda, palabra con el amanecer dentro y cierre en calma [55–61 s]
shots.append({"src": "src/saludo.mp4", "in": .2, "dur": 34, "clean": True, "look": "none", "cam": {"s": e([1.0, 1.1], [1.0, 1.08]), "x": e(0, [.02, .0])},
              "gfx": [fila([{"w": w, "f": f, "caja": NEG} for w, f in (("¿Y tú,", 0), ("cuántos", 6), ("viste", 12), ("hoy?", 17))], modo=e("cuartos", "centro"), y=e(.80, .68), size=.07, gap=.02)]})
shots.append({"scene": "kt_texto_video", "dur": 24, "clean": True, "src": "src/amanece.mp4", "in": 2.2, "speed": 1.8, "t": "NINGUNO", "font": "Black" if AILAB else "Archivo-62-900",
              "cam": {"s": [1.0, 1.04], "y": e(.02, .0)}, "ancho": .92, "alto": .62, "pixel": e(10, 6), "estira_v": 1.6, "accent": [""] * 23 + ["invert_pure"]})
shots.append({"scene": "kt_negro", "dur": 40, "clean": True,
              "gfx": [fila([{"w": "mañana", "f": 0}, {"w": "sale", "f": 6}, {"w": "otro.", "f": 12, "color": AMB}], modo=e("cuartos", "centro"), y=e(.5, .45), size=e(.075, .09), gap=.022, halo=.8)]})
if AILAB:                                            # cierre: comentar y seguir (el título en pantalla va solo en el gancho)
    shots.append({"scene": "kt_negro", "dur": 60, "clean": True,
                  "gfx": [{"type": "kt_logo", "t": "AI", "sub": "L A B   S C H O O L", "color": BLA, "color_sub": AMB, "frames": 60, "cap": e(.11, .154), "crece": .12, "y": .36},
                          {"type": "kt_barra", "start": 8, "frames": 30, "y": .58, "w": .16, "color": AMB, "color2": "#ffb46b"},
                          fila([{"w": "Comenta", "f": 14}, {"w": "ÓRBITA", "f": 20, "color": AMB, "font": "Black"}, {"w": "y", "f": 30}, {"w": "síguenos", "f": 34}], modo="centro", y=e(.72, .68), size=.07, gap=.022)]})
shots[0].pop("cam_fondo")
edl = {"w": e(1920, 1080), "h": e(1080, 1920), "fps": 24, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_916" if V else "") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T(), "cuadros =", round(T() / 24, 2), "s")
