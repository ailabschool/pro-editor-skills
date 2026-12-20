"""Reconstrucción de 24.6 s (591 cuadros, 16:9, 24 fps) del reel DfnpMzdP3nC con material de dominio público (ver CREDITS.md)
y gráficos por código. Texto propio: mini-historia de alguien que aprendió IA desde cero.
Tramos del original que se rehacen, con sus tiempos exactos (cuadros del original → cuadros aquí):
  A 0–51      palabras gigantes + tiras de plano azul          0–51
  B 129–160   flecha + nombre sobre foto a pantalla            52–83
  C 161–212   dos fotos en marco sobre negro con texto         84–135
  D 244–275   palabras enormes detrás del sujeto               136–167
  E 276–293   barra de carga retro                             168–185
  F 442–513   bloque que funde de gris a blanco (entrevista)   186–257
  G 540–584   foto que entra deslizando + flecha + número      258–302
  H 610–645 / 678–699 / 701–716  sitio web a pantalla y en ventanas   303–376
  I 765–821   bloque palabra por palabra sobre dos planos      377–433
  J 1004–1075 logotipo + cifra que se completa                 434–505
  K 1188–1201 botón + cursor                                   506–519
  L 1202–1272 cierre negro                                     520–590
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json out.mp4   (o --still 150 s.png)
      python3 build_edl.py --ailab && python3 ../../kit/proedit.py edl_ailab.json out_ailab.mp4   (versión AI Lab School)
      python3 build_edl.py --formato 9:16 [--ailab]  -> edl_916.json / edl_ailab_916.json (1080x1920). Los tamaños (em) no cambian:
      el plugin los mide contra el lado corto. Aquí solo cambian las posiciones (F(horizontal, vertical)): marcos apaisados
      arriba (0.84 x 0.42), bloques debajo del marco en x 0.08, flechas, ventanas de sitio y logotipo bajo la cifra.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
V = FMT == "9:16"
def F(h, v):                                           # valor para 16:9 / para 9:16
    return v if V else h
MARCO = [0.08, 0.15, 0.84, 0.42]                       # marco de foto en vertical

# ---- estilo
PESO = "ExtraBold" if AILAB else "Inter-Bold"          # Montserrat ExtraBold apretada / Inter Bold
TR = -0.06 if AILAB else -0.075                     # palabras gigantes
TRB = TR + 0.015                                       # bloques y etiquetas
ACENTO = "#ff7a1a" if AILAB else "#ffffff"              # etiquetas y palabras clave
K = 0.9 if AILAB else 1.0                               # Montserrat es más ancha: 10 % menos de cuerpo
LIMPIO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}
FOTO = {"stops": [[0, "#140d08"], [0.5, "#9a7350"], [1, "#f6e6c8"]], "mix": 1, "gamma": 1.0}      # foto vieja cálida
ENTREV = {"stops": [[0, "#07050b"], [0.55, "#33263a"], [1, "#b9a59c"]], "mix": 1, "gamma": 1.25}  # entrevista oscura violeta
NOCHE = {"stops": [[0, "#04060b"], [0.6, "#1a2334"], [1, "#56637c"]], "mix": 1, "gamma": 1.2}     # pantalla de noche

def base(**kw):
    d = {"look": "none", "finish": LIMPIO, "clean": True}
    d.update(kw)
    return d

shots = []
# ---- A: destellos (2 cuadros c/u) + palabras gigantes. Cada estado dura 2–10 cuadros; la tira azul salta de lugar en cada uno.
shots.append(base(scene="bt_palabra_gigante", dur=52, peso=PESO, tracking=TR,
    destellos=[{"f": 0, "estilo": "blanco", "zoom": 1.2}, {"f": 2, "estilo": "sepia", "zoom": 2.4},
               {"f": 5, "estilo": "sepia", "zoom": 3.0, "seed": 9}, {"f": 6, "estilo": "cian", "zoom": 1.8}, {"f": 8, "estilo": "negro"}],
    estados=[
        {"f": 9,  "texto": "El",   "alto": 0.48 * K, "x": 0.60, "y": 0.30, "tiras": [[0.0, 0.31]]},
        {"f": 11, "texto": "El",   "alto": 0.48 * K, "x": 0.27, "y": 0.52, "tiras": [[0.0, 0.31]]},
        {"f": 13, "texto": "año",  "alto": 0.48 * K, "x": 0.22, "y": 0.50, "tiras": [[0.0, 0.31]]},
        {"f": 16, "texto": "año",  "alto": 0.48 * K, "x": 0.22, "y": 0.50, "tiras": [[0.72, 0.28]]},
        {"f": 19, "texto": "es",   "alto": 0.48 * K, "x": 0.40, "y": 0.50, "tiras": [[0.0, 0.30]]},
        {"f": 22, "texto": "es",   "alto": 0.48 * K, "x": 0.40, "y": 0.50, "tiras": [[0.925, 0.07]]},
        {"f": 24, "texto": "2",    "alto": 0.55 * K, "x": 0.20, "y": 0.50, "tiras": [[0.555, 0.07]]},
        {"f": 28, "texto": "20",   "alto": 0.55 * K, "x": 0.20, "y": 0.50, "tiras": [[0.555, 0.07]]},
        {"f": 32, "texto": "20",   "alto": 0.55 * K, "x": 0.20, "y": 0.50, "tiras": [[0.76, 0.07]]},
        {"f": 36, "texto": "20",   "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.318, 0.012]]},
        {"f": 38, "texto": "202",  "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.318, 0.012]]},
        {"f": 40, "texto": "202",  "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.60, 0.07]]},
        {"f": 42, "texto": "2023", "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.115, 0.35, 0.86, 0.14]]},
        {"f": 44, "texto": "2023", "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.73, 0.07]]},
        {"f": 48, "texto": "2023", "alto": 0.667 * K, "x": 0.075, "y": 0.516, "tiras": [[0.72, 0.28]]},
        {"f": 49, "texto": "2023", "alto": 0.667 * K, "x": 0.075, "y": 0.516, "lleno": True},
    ]))
# ---- B: foto a pantalla, lados desenfocados, flecha + nombre que aparecen con el corte
shots.append(base(scene="bt_foto", dur=32, src="src/alumna_clase.mp4", **{"in": 2.2}, pantalla=True, look_foto=FOTO,
    recorte=[0.5, 0.40, 1.0], empuje=[1.0, 1.02], foco={"x": 0.50, "w": 0.24, "blur": 12},
    gfx=[{"type": "bt_flecha", "start": 0, "dur": 32, "de": F([0.25, 0.46], [0.30, 0.50]), "a": F([0.385, 0.27], [0.45, 0.40]), "comba": 0.30, "trazo": 2,
          "etiqueta": "Sofía, 17", "size": 0.092 * K, "et_x": 0.13, "et_y": F(0.565, 0.56), "peso": PESO, "tracking": TRB, "et_color": ACENTO}]))
# ---- C: dos fotos en marco sobre negro (corte seco, estáticas), bloque de 3 y 2 renglones encima
shots.append(base(scene="bt_foto", dur=30, src="src/calculadora.mp4", **{"in": 1.0}, speed=0.25, look_foto=FOTO,
    caja=F([0.183, 0.126, 0.629, 0.748], MARCO), rz=-0.5, recorte=[0.5, 0.5, 1.0],
    gfx=[{"type": "bt_bloque", "start": 0, "dur": 30, "modo": "palabras", "ritmo": 0, "lineas": ["Cuando por fin", "se sentó frente", "a una pantalla"],
          "x": F(0.21, 0.08), "y": F(0.507, 0.635), "size": 0.092 * K, "paso": 0.082, "peso": PESO, "tracking": TRB}]))
shots.append(base(scene="bt_foto", dur=22, src="src/mano_escribe.mp4", **{"in": 0.5}, speed=0.25, look_foto=FOTO,
    caja=F([0.183, 0.074, 0.627, 0.845], MARCO), rz=0.6, recorte=[0.5, 0.5, 1.0],
    gfx=[{"type": "bt_bloque", "start": 0, "dur": 22, "modo": "palabras", "ritmo": 0, "lineas": ["solo tenía", "una libreta…"],
          "x": F(0.235, 0.08), "y": F(0.312, 0.635), "size": 0.092 * K, "paso": 0.082, "peso": PESO, "tracking": TRB}]))
# ---- D: texto enorme detrás del sujeto (entra en seco en los cuadros 4, 8 y 16)
shots.append(base(scene="bt_detras", dur=32, src="src/maestro_calculadora.mp4", **{"in": 1.0}, look_foto=FOTO, recorte=[0.5, 0.5, 1.0],
    caja=F([0.081, 0.0, 0.917, 1.0], [0.0, 0.0, 1.0, 1.0]), size=0.368 * K, paso=0.275, x=F(0.135, 0.07), y0=F(0.354, 0.30), peso=PESO, tracking=TR,
    lineas=[{"f": 4, "texto": "con"}, {"f": 8, "texto": "cero"}, {"f": 16, "texto": "miedo."}]))
# ---- E: barra de carga retro (18 cuadros: 0 → 87 %)
shots.append(base(scene="bt_carga", dur=18, texto="CARGANDO", **({"color": "#ff7a1a"} if AILAB else {})))
# ---- F: entrevista oscura + bloque que funde en 16 cuadros (se lee gris → blanco)
shots.append({"src": "src/entrevista_conferencista.mp4", "in": 2.0, "dur": 72, "look": ENTREV, "finish": LIMPIO,
    "cam": {"s": [1.12, 1.15], "x": [0.04, 0.04], "y": [0.03, 0.03]},
    "gfx": [{"type": "bt_bloque", "start": 0, "dur": 72, "modo": "fade", "cuadros": 16,
             "lineas": ["Yo no sabía", "ni qué era un prompt.", "Solo quería entender…"],
             "x": 0.081, "y": F(0.612, 0.60), "size": 0.112 * K, "paso": 0.100, "peso": PESO, "tracking": TRB,
             **({"resalta": {"prompt": ACENTO}} if AILAB else {})}]})
# ---- G: foto que entra deslizando desde la izquierda (24 cuadros, lineal, 55 px/cuadro) + flecha y número en el cuadro 19
shots.append(base(scene="bt_foto", dur=45, src="src/pizarron.mp4", **{"in": 0.3}, speed=0.25, look_foto=FOTO,
    caja=F([0.20, 0.059, 0.59, 0.878], MARCO), rz=1.0, recorte=[0.5, 0.5, 1.0],
    entra={"tipo": "desliza", "dx": F(-0.692, -0.95), "cuadros": 24, "curva": "linear"},
    gfx=[{"type": "bt_flecha", "start": 19, "dur": 26, "de": F([0.33, 0.745], [0.30, 0.665]), "a": F([0.494, 0.555], [0.47, 0.545]), "comba": 0.30, "trazo": 2,
          "etiqueta": "6", "circulo": True, "size": 0.092 * K, "et_x": F(0.292, 0.25), "et_y": F(0.835, 0.725), "peso": PESO, "tracking": TRB, "et_color": ACENTO}]))
# ---- H: sitio web antiguo a pantalla (desplazamiento lento) y luego dos ventanas sobre negro por corte seco
shots.append(base(scene="bt_sitio", dur=36, estilo="tienda", titulo="mis apuntes", seed=4, scroll=0.0011, y_ini=0.0))
shots.append(base(scene="bt_sitio", dur=22, estilo="portal", titulo="foro de dudas", seed=7, caja=F([0.27, 0.03, 0.45, 0.94], [0.12, 0.16, 0.76, 0.56]), acento="#b0202a", alto_pagina=1.0))
shots.append(base(scene="bt_sitio", dur=16, estilo="panel", titulo="mi primer agente", seed=9, caja=F([0.14, 0.03, 0.72, 0.94], [0.06, 0.20, 0.88, 0.44]), acento="#2a6f8f", alto_pagina=1.0))
# ---- I: dos planos oscuros; el bloque (global) cruza el corte y suma una palabra cada 5–7 cuadros
shots.append({"src": "src/teclas.mp4", "in": 0.2, "dur": 32, "look": NOCHE, "finish": LIMPIO, "cam": {"s": [1.05, 1.08]}, "fx": {"gain": [0.75, 0.75]}})
shots.append({"src": "src/mano_escribe.mp4", "in": 1.5, "dur": 25, "look": NOCHE, "finish": LIMPIO, "cam": {"s": [1.2, 1.24]}, "fx": {"gain": [0.75, 0.75]}})
# ---- J: logotipo genérico sobre blanco + cifra que se completa palabra por palabra (texto negro)
shots.append(base(scene="bt_logo", dur=72, color="#ff7a1a" if AILAB else "#3a8f5a", forma="chispa", x=0.5, y=F(0.5, 0.54), alto=F(0.80, 0.72),
    gfx=[{"type": "bt_bloque", "start": 0, "dur": 72, "modo": "palabras", "cuadros_palabra": [3, 8, 23, 25, 31, 38, 47],
          "lineas": ["Y hoy,", "ya enseñó a", "+300 personas"], "x": 0.085, "y": F(0.278, 0.185), "size": 0.115 * K, "paso": 0.102,
          "color": "#0b0b0b", "peso": PESO, "tracking": TRB}]))
# ---- K: botón + cursor (flecha → mano en el cuadro 2; llega en 10 cuadros; clic)
shots.append(base(scene="bt_boton", dur=14, texto="Crea tu agente", color="#ff7a1a" if AILAB else "#57a639",
    cursor={"puntos": F([[0, 0.41, 0.24], [10, 0.47, 0.47]], [[0, 0.32, 0.30], [10, 0.50, 0.455]]), "mano_desde": 2, "clic": 10, "alto": 0.13}))
# ---- L: cierre negro, texto pequeño centrado, cambia por corte en el cuadro 46
if AILAB:
    textos = [{"f": 0, "texto": "¿Quieres aprender IA desde cero?"}, {"f": 46, "texto": "Comenta APRENDER y síguenos", "color": "#ff7a1a"}]
else:
    textos = [{"f": 0, "texto": "¿Quieres aprender IA desde cero?"}, {"f": 46, "texto": "empieza hoy, a tu ritmo"}]
shots.append(base(scene="bt_cierre", dur=71, textos=textos, peso="SemiBold" if AILAB else "Inter-SemiBold"))

I0 = sum(s["dur"] for s in shots[:11])          # cuadro global donde empieza el tramo I
gfx = [{"type": "bt_bloque", "start": I0, "dur": 57, "modo": "palabras", "cuadros_palabra": [3, 8, 15, 20, 26, 33, 35, 45],
        "lineas": ["Sofía", "decidió", "ya no esperar", "y aprender solo."], "x": F(0.157, 0.08), "y": F(0.355, 0.36), "size": 0.100 * K, "paso": 0.091,
        "peso": PESO, "tracking": TRB, **({"resalta": {"aprender": ACENTO}} if AILAB else {})}]

edl = {"w": F(1920, 1080), "h": F(1080, 1920), "fps": 24, "finish": LIMPIO, "shots": shots, "gfx": gfx, "captions": []}
SALIDA = ("edl_ailab" if AILAB else "edl") + F("", "_916") + ".json"
json.dump(edl, open(os.path.join(HERE, SALIDA), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(SALIDA + ":", sum(s["dur"] for s in shots), "cuadros;", "versión AI Lab School" if AILAB else "reconstrucción")
