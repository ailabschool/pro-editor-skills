"""Ejemplo palabra_gotica: reconstrucción de 23.3 s (700 cuadros a 30 fps) del reel DfuhFHFRuPM con material de
dominio público y texto propio. Cinco tramos con los tiempos exactos del original (cuadros de la referencia):
  A 0–264 · B 438–570 · C 760–866 · D 1400–1517 · E 2065–2146
Uso:  python3 build_edl.py            -> edl.json        (reconstrucción: gótica blanca, Inter Bold)
      python3 build_edl.py --ailab    -> edl_ailab.json  (Versión AI Lab School: palabra naranja, Montserrat, CTA)
      python3 build_edl.py [--ailab] --formato 16:9  -> edl_169.json / edl_ailab_169.json (1920x1080)
      (--formato 9:16 o sin argumento: el nativo 1080x1920)
Render: python3 ../../kit/proedit.py edl.json salida.mp4      Still: ... edl.json --still 430 f.png
"""
import json, sys, os

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
H169 = FORMATO == "16:9"                         # apaisado: el plugin ya escala subtítulo, libro, CRT y líder; aquí solo el cierre
KEY = "#ff7a1a" if AILAB else "#ffffff"          # color de la palabra clave
SUBW = "SemiBold" if AILAB else "Inter-Bold"     # Montserrat SemiBold | Inter Bold
NEGRO = "#151311"                                # el negro de las tarjetas de texto no es 0: #151311 / #1a1714

# looks por plano (paradas sobre la luminancia). Mezcla < 1 deja pasar algo del color original.
AZUL = {"stops": [[0, "#010308"], [.4, "#0a2140"], [.75, "#2f6f9a"], [1, "#cfe6ee"]], "mix": .9, "gamma": 1.1}
NEON = {"stops": [[0, "#06041a"], [.35, "#1b2a6e"], [.65, "#2f8fb4"], [1, "#e8d9ff"]], "mix": .9, "gamma": 1.0}
VERDE = {"stops": [[0, "#010501"], [.35, "#0f5a14"], [.7, "#37c23a"], [1, "#c8ffb0"]], "mix": 1, "gamma": 1.25}
AMBAR = {"stops": [[0, "#050302"], [.45, "#5a2c0c"], [.8, "#c98a3c"], [1, "#ffe9c4"]], "mix": .9, "gamma": 1.35}
TEAL_OSC = {"stops": [[0, "#020606"], [.5, "#17302f"], [1, "#6f8f88"]], "mix": .95, "gamma": 1.3}
GRIS = {"stops": [[0, "#15171b"], [.5, "#6c6e74"], [1, "#c8c8cc"]], "mix": .9, "gamma": .9}
CALIDO = {"stops": [[0, "#0a0605"], [.5, "#6e5a4c"], [1, "#e9dccb"]], "mix": .8, "gamma": 1.0}
BOSQUE = {"stops": [[0, "#010302"], [.5, "#0c1d17"], [1, "#3c5a4a"]], "mix": 1, "gamma": 1.5}
MAR = {"stops": [[0, "#03080c"], [.5, "#22363e"], [1, "#8ea5aa"]], "mix": .9, "gamma": 1.15}
MONO = {"stops": [[0, "#000000"], [.5, "#7d7d7d"], [1, "#f2f2f2"]], "mix": 1, "gamma": 1.0}

shots, gfx = [], []
T = [0]
def add(dur, **s):
    s["dur"] = dur
    if s.get("scene") == "mg_fuga":
        s.setdefault("clean", True)          # las fugas llevan su propio grano y deben llegar a blanco parejo
    shots.append(s)
    T[0] += dur
    return s

def gotica(text, start, dur, w, y=.5, color=None, **k):
    gfx.append(dict(type="mg_gotica", text=text, start=start, dur=dur, w=w, y=y, color=color or KEY, over_finish=True, **k))

def sub(text, start, end, **k):
    gfx.append(dict(type="mg_sub", text=text, start=start, dur=end - start, weight=SUBW, size=.0285 if AILAB else .0305, over_finish=True, **k))

def V(name, dur, look, **k):
    k.setdefault("cam", {"s": [1.0, 1.05]})
    return add(dur, src="src/" + name, look=look, **k)

# ───────────── Tramo A (ref 0–264): apertura con destellos, pregunta gótica, visión nocturna, palabra repetida, fuga
V("tierra_orbita.mp4", 73, NEON, cam={"s": [1.0, 1.14]}, fx={"gain": .9},
  post=[{"type": "mg_marco", "on": [[0, 9], [25, 27], [44, 45], [55, 61]]}])
add(29, src="black", color=NEGRO)
gotica("¿a qué le temes?", 73, 29, .855)
V("mar_barco.mp4", 27, VERDE, fx={"gain": 1.15})
add(9, scene="mg_fuga", cuadros=["negro"], lider={"fill": False, "color": "#e07a1e"})
V("multitud.mp4", 22, CALIDO, fx={"gain": .55})
V("oficina.mp4", 18, AMBAR)
V("banco.mp4", 3, CALIDO)
V("fabrica.mp4", 20, CALIDO, fx={"gain": 1.25})
V("computadoras.mp4", 23, TEAL_OSC)
V("huracan.mp4", 34, GRIS, fx={"gain": .6})
add(6, scene="mg_fuga", cuadros=["azul_naranja", "negro_naranja", "negro_naranja", "azul", "quemado", "blanco"])
for a in (138, 201):                       # la palabra gótica se repite cada 63 cuadros (2.1 s) y dura 22–23
    gotica("Sin miedo", a, 22 if a == 138 else 23, .644)
sub("Dime, tú que apenas empiezas", 9, 73)
sub("¿A la IA?", 102, 131)
sub("¿Al cambio?", 161, 201)

# ───────────── Tramo B (ref 438–570 → 264–396): cortes de 12 cuadros, barras de falla, umbral con grano
B = T[0]
add(7, scene="mg_fuga", cuadros=["negro", "negro", "azul"])
add(2, scene="mg_fuga", cuadros=["blanco"])
V("imprenta.mp4", 12, CALIDO, fx={"gain": .8})
V("cohete.mp4", 12, GRIS, fx={"gain": .62})
V("canon_aereo.mp4", 12, GRIS, post=[{"type": "mg_barras", "y0": .89, "on": [[0, 6]], "pre": True},
                                       {"type": "mg_barras", "y0": .80, "on": [[6, 12]], "pre": True}])
MAG = ["#e818d0", "#ffffff", "#1a30c8", "#7a1ae8", "#c020e0", "#0a1a60", "#18c8e8"]
V("canon_aereo.mp4", 10, GRIS, **{"in": .4}, post=[
    {"type": "mg_barras", "y0": .80, "blanco": .93, "on": [[0, 3]], "pre": True, "paleta": MAG},
    {"type": "mg_barras", "y0": .45, "on": [[3, 10]], "pre": True, "paleta": MAG}])
V("risco_sol.mp4", 11, AMBAR, post=[{"type": "mg_barras", "y0": 1.0, "rgb": 26, "on": [[0, 1]], "pre": True}])
V("rio_pinos.mp4", 13, BOSQUE, fx={"gain": 1.6})
V("caballos.mp4", 35, MONO, post=[{"type": "mg_umbral", "thr": 172, "grano": 1.1, "contraste": 1.3, "pre": True}])
add(18, src="src/grabado_retrato_pirckheimer.jpg", look=MONO, hold=3, cam={"s": [1.9, 2.3], "x": [.0, -.06], "y": [.12, .2]},
    post=[{"type": "mg_umbral", "thr": 100, "grano": 1.1, "cada": 3, "neg": True, "pre": True}])
sub("Dicen que la máquina viene por tu trabajo.", B, B + 21)
sub("Siempre hay alguien vendiéndote miedo, y ese negocio va muy bien", B + 21, B + 132)

# ───────────── Tramo C (ref 760–866 → 396–502): parpadeo, CRT, PALABRA GIGANTE, fuga magenta a blanco, caleidoscopio
C = T[0]
add(45, src="src/pintura_mar_friedrich.jpg", look=MAR, cam={"s": [1.25, 1.32], "y": [.05, .05]}, fx={"gain": 1.25},
    post=[{"type": "mg_parpadeo", "pre": True, "dur": 20,
           "patron": [[3, 1], [5, .3], [2, 1], [4, .3], [3, 1], [3, .3]]}])
add(5, scene="mg_crt", text="IA")
V("rio_pinos.mp4", 30, BOSQUE, **{"in": .4}, fx={"gain": .65})
gotica("aprende.", C + 50, 30, .79, y=.667)
add(13, scene="mg_fuga", cuadros=["magenta_alto", "magenta_pie", "magenta"] + ["blanco"] * 8 + ["magenta_bajo", "magenta_fin"])
add(8, scene="mg_fuga", cuadros=["negro_magenta"])
add(5, src="src/grabado_taller_nova_reperta.jpg", look=MONO, cam={"s": [1.5, 1.6]}, fx={"mirror": "quad"},
    post=[{"type": "mg_umbral", "thr": 120, "grano": .5, "suave": 9, "contraste": 2.2, "pre": True}])
sub("Tal vez sí. Pero ¿qué te toca hacer a ti hoy?", C, C + 45)
sub("No te dieron miedo: te dieron manos y cabeza.", C + 91, C + 106)

# ───────────── Tramo D (ref 1400–1517 → 502–619): libro a 10 páginas/s con la frase resaltada, frase gótica
D = T[0]
add(8, scene="mg_fuga", cuadros=["negro"])
add(64, scene="mg_libro", frase="No tengas miedo", paso=3, fase=2, color="#ff9a3a" if AILAB else "#e8f23c")
V("canon_bruma.mp4", 45, MONO, fx={"gain": 1.25})
gotica("no tengas miedo.", D + 72, 45, .894, color="#ffffff")
sub("abre el cuaderno y escribe tu primera pregunta.", D, D + 72)

# ───────────── Tramo E (ref 2065–2146 → 619–700): cierre, frase entera en gótica sobre negro
E = T[0]
add(81, src="black", color="#1a1714")
if AILAB:
    if H169:                                     # tres renglones arriba (alto máximo 0.56) y el CTA debajo
        gotica(["Hoy aprendo", "Mañana practico", "Después enseño"], E, 81, .78, y=.41, leading=1.08, color="#ffffff", maxh=.56)
        sub("Comenta «IA» y síguenos para más", E + 12, E + 81, y=.83)
    else:
        gotica(["Hoy aprendo", "Mañana practico", "Después enseño"], E, 81, .78, y=.44, leading=1.08, color="#ffffff")
        sub("Comenta «IA» y síguenos para más", E + 12, E + 81, y=.66)       # CTA: comentar y seguir
elif H169:
    gotica(["Hoy aprendo", "Mañana practico", "Después enseño", "sin miedo"], E, 81, .78, y=.5, leading=1.08, maxh=.84)
else:
    gotica(["Hoy aprendo", "Mañana practico", "Después enseño", "sin miedo"], E, 81, .78, y=.498, leading=1.08)

edl = {"w": 1920 if H169 else 1080, "h": 1080 if H169 else 1920, "fps": 30,
       "finish": {"vignette": .22, "grain": .06, "bloom": .12, "soft": .35, "ca": 0, "cap": 1.0},
       "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_169" if H169 else "") + ".json"
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T[0], "cuadros", round(T[0] / 30, 2), "s")
