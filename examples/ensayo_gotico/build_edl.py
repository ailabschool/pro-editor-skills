"""Ejemplo ensayo_gotico: reconstrucción de 24 s (721 cuadros a 30 fps) del reel DgXVKKvx6mW con material de dominio
público y texto propio. Ocho tramos con los tiempos exactos del original (cuadros de la referencia):
  A 0–135 · B 480–524 · C 524–768 · D 868–913 · E 1420–1432 · F 1818–1900 · G 2091–2134 · H 2134–2250
Uso:  python3 build_edl.py            -> edl.json        (reconstrucción: crema + gótica roja, mono amarillo)
      python3 build_edl.py --ailab    -> edl_ailab.json  (Versión AI Lab School: Montserrat, naranja, CTA)
      python3 build_edl.py --formato 16:9           -> edl_169.json        (1920×1080; el plugin recompone solo)
      python3 build_edl.py --ailab --formato 16:9   -> edl_ailab_169.json
Render: python3 ../../kit/proedit.py edl.json salida.mp4      Still: ... edl.json --still 40 f.png
"""
import json, sys

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"      # nativo: 9:16
assert FORMATO in ("9:16", "16:9"), "--formato 9:16 | 16:9"
HORIZ = FORMATO == "16:9"
CREMA = "#ffffff" if AILAB else "#c4bcb1"
ROJO = "#ff7a1a" if AILAB else "#a30d08"
SANS = "black" if AILAB else "sans"               # Montserrat Black | Bebas Neue
SANS2 = "black" if AILAB else "anton"             # la pesada de los renglones 1 y 3 del gancho
SUB = dict(font="semibold", color="#ffffff", size=.0245) if AILAB else dict(font="mono", color="#e6dba3", size=.0266)
SELLO_COLOR = "#ff7a1a" if AILAB else "#f4f4f0"

# looks (paradas sobre la luminancia): sombras verde-azul frías, altas luces cálidas
FRIO = {"stops": [[0, "#040706"], [.3, "#14261f"], [.62, "#4a6a5c"], [.86, "#c4b68a"], [1, "#f6e4b0"]], "mix": .8, "gamma": .9}
NOCHE = {"stops": [[0, "#010405"], [.25, "#071a1f"], [.55, "#1d4a48"], [.8, "#c98f3a"], [1, "#ffe7a8"]], "mix": .8, "gamma": 1.25}
VERDE = {"stops": [[0, "#020a03"], [.4, "#1c4a1c"], [.75, "#8fae3a"], [1, "#e8f0a0"]], "mix": .95, "gamma": 1.1}
AZUL = {"stops": [[0, "#02070c"], [.4, "#0b3a50"], [.75, "#4fb0c8"], [1, "#f0f6ee"]], "mix": .95, "gamma": 1.0}
MONO = {"stops": [[0, "#050505"], [.5, "#6e6e6e"], [1, "#eeeeee"]], "mix": 1, "gamma": 1.1}
MONO_OSC = {"stops": [[0, "#000000"], [.6, "#3a3a3a"], [1, "#e8e8e8"]], "mix": 1, "gamma": 1.5}
CALIDO = {"stops": [[0, "#0a0403"], [.45, "#6a3a1c"], [.8, "#d8a060"], [1, "#fff0d0"]], "mix": .9, "gamma": 1.0}
OJO = [CALIDO, {"stops": [[0, "#0a0604"], [.5, "#8a6a20"], [1, "#f4e6c0"]], "mix": .9},
       {"stops": [[0, "#04080c"], [.5, "#4a6a84"], [1, "#e6eef2"]], "mix": .9}, MONO,
       {"stops": [[0, "#04080c"], [.5, "#2f6f7a"], [1, "#e0f0ee"]], "mix": .9},
       {"stops": [[0, "#06060a"], [.5, "#6a7a8a"], [1, "#f2f2f2"]], "mix": .9}]
CIELO = {"stops": [[0, "#080e0c"], [.3, "#274a48"], [.6, "#9aa890"], [.85, "#f4dca0"], [1, "#fff4d4"]], "mix": .9, "gamma": .8}
TEAL1 = {"stops": [[0, "#021010"], [.35, "#0c3a38"], [.7, "#4f8a80"], [1, "#d8e6d0"]], "mix": 1, "gamma": 1.0}
TEAL2 = {"stops": [[0, "#010a06"], [.4, "#0f3a24"], [.75, "#4a8a5a"], [1, "#cfe0b0"]], "mix": 1, "gamma": 1.1}
TEAL3 = {"stops": [[0, "#020c10"], [.4, "#123c44"], [.7, "#6a9a94"], [1, "#e6e2c4"]], "mix": 1, "gamma": .9}

shots, gfx = [], []
T = [0]
SEG = []                                           # (inicio propio, inicio ref, fin ref) para pasar de cuadro ref a propio


def tramo(a, b):
    SEG.append((T[0], a, b))


def m(ref):                                        # cuadro de la referencia -> cuadro de la reconstrucción
    for t0, a, b in SEG:
        if a <= ref <= b:
            return t0 + ref - a
    raise ValueError(ref)


def add(dur, **s):
    s["dur"] = dur
    shots.append(s)
    T[0] += dur
    return s


def V(name, dur, look=FRIO, **k):
    k.setdefault("cam", {"s": [1.0, 1.05]})
    return add(dur, src="src/" + name, look=look, **k)


def sub(text, a, b):
    """Frase del subtítulo entre los cuadros de referencia a y b (entra y sale por corte)."""
    gfx.append(dict(type="eg_sub", text=text, start=m(a), dur=b - a, over_finish=True, **SUB))


def S(t, f=None, **k):                             # segmento sans
    d = dict(t=t, **k)
    d.setdefault("font", SANS)
    if f is not None:
        d["f"] = f
    return d


def G(t, f=None, **k):                             # segmento en gótica (rojo)
    d = dict(t=t, font="got", **k)
    if f is not None:
        d["f"] = f
    return d


def titular(a, b, rows, **k):
    if AILAB:                                      # Montserrat no se estira: escala uniforme, y naranja/blanco puros
        rows = [{kk: v for kk, v in r.items() if kk != "h"} for r in rows]
        k["over_finish"] = True
        k["rugoso"] = 0
    gfx.append(dict(type="eg_titular", start=m(a), dur=b - a, rows=rows, color=CREMA, rojo=ROJO, **k))


# ───────────── Tramo A (ref 0–135): titular de apertura palabra por palabra + dos frases de subtítulo
tramo(0, 135)
V("nubes_atardecer.mp4", 62, FRIO, cam={"s": [1.25, 1.32], "rz": [90, 90]}, fx={"gain": 1.45})
V("niebla_bosque.jpg", 43, FRIO, cam={"s": [1.0, 1.04]}, fx={"gain": 1.3})
V("niebla_bosque.jpg", 8, VERDE, cam={"s": [1.04, 1.045]})                       # golpe verde-amarillo de 8 cuadros
V("feria_fuentes.mp4", 22, AZUL, cam={"s": [1.1, 1.14]}, fx={"gain": 1.2})
# renglones a x 0.139–0.862; los sans de alto fijo 0.092; entradas en los cuadros 0, 17, 23, 40 y 54 (medido)
titular(0, 62, [
    {"f": 0, "h": .092, "segs": [S("“NO LE TEMES AL", font=SANS2)]},
    {"f": 17, "segs": [G("Cambio")]},
    {"f": 23, "h": .092, "segs": [S("LE TEMES A", font=SANS2)]},
    {"f": 40, "h": .092, "segs": [S("EMPEZAR DE")]},
    {"f": 54, "segs": [G("cero", s=.78), S(".”", s=.30, va="base")], "sp": .03},
], x0=.139, x1=.862, y=.13, gap=.0125)
if not AILAB:
    sub("Tranquilo.", 75, 92)
    sub("Nadie empezó sabiendo.", 98, 135)
else:
    sub("Nadie empezó sabiendo.", 75, 135)

# ───────────── Tramo B (ref 480–524): plano + fuga de 15 cuadros + ráfaga de ojos con palabra gótica blanca curva
tramo(480, 524)
V("feria_torre.mp4", 14, AZUL, fx={"gain": 2.2})
add(15, scene="eg_fuga", clean=True, cuadros=["negro", "rojo", "naranja", "ambar", "negro", "negro", "hielo", "hielo",
                                             "hielo", "hielo", "rosa", "rosa", "miel", "miel", "miel"])
for j, d in enumerate([3, 2, 3, 2, 3, 2]):
    V("ojo.jpg", d, OJO[j], cam={"s": [1.25 + .2 * (j % 3)] * 2, "x": [(-.03, .04, 0)[j % 3]] * 2}, flip=bool(j % 2))
sub("Si da miedo, entonces", 480, 506)
gfx.append(dict(type="eg_palabra", text="Mira", font="got", w=.56, x=.5, y=.80, rz=-9, arco=.10,
                color="#ff7a1a" if AILAB else "#ecebe6", start=m(509), dur=15))

# ───────────── Tramo C (ref 524–768): cuatro bloques de titular sobre un solo plano, ráfaga, rayas, VHS, estática
tramo(524, 768)
V("feria_globo.mp4", 215, NOCHE, cam={"s": [1.15, 1.3]}, fx={"gain": 1.5})
if not AILAB:
    titular(534, 608, [
        {"f": 0, "segs": [S("“SI", s=.34, va="top"), G("Nadie")], "sp": .05},
        {"f": 12, "segs": [S("NACE SABIENDO")]},
        {"f": 38, "segs": [S("USAR", s=.42), G("esto", s=.95)], "sp": .06},
        {"f": 54, "segs": [S("TAN BIEN,")]},
    ], x0=.059, x1=.939, y=.125, gap=.012)
    titular(608, 658, [
        {"f": 0, "segs": [S("ENTONCES")]},
        {"f": 8, "segs": [S("NO ES")], "h": .146},
        {"f": 18, "segs": [G("talento"), S(".", s=.5)], "sp": .03},
    ], x0=.059, x1=.939, y=.219, gap=.016)
    titular(658, 696, [
        {"f": 0, "segs": [S("Y SI NO ES")]},
        {"f": 18, "segs": [S("TALENTO,")]},
    ], x0=.059, x1=.939, y=.30, gap=.012)
    titular(696, 739, [
        {"f": 0, "segs": [S("ENTONCES")]},
        {"f": 6, "segs": [S("SOLO SON")], "h": .146},
        {"f": 18, "segs": [G("horas", s=1.0), S(".”", s=.36)], "sp": .03},
    ], x0=.059, x1=.939, y=.219, gap=.016)
else:   # AI Lab School: título solo en el gancho; aquí el mismo ritmo va en el subtítulo
    for t, a, b in [("Si nadie nace sabiendo", 534, 572), ("usar esto tan bien,", 572, 608), ("entonces no es talento.", 608, 658),
                    ("Y si no es talento,", 658, 696), ("entonces solo son horas.", 696, 739)]:
        sub(t, a, b)
for n, lk in [("monje.jpg", MONO_OSC), ("abadia.jpg", CALIDO), ("ventana.jpg", MONO), ("cueva_domos.jpg", MONO_OSC),
              ("cielo_tormenta.jpg", MONO)]:
    V(n, 2, lk, cam={"s": [1.3, 1.3]})                                           # ráfaga: 5 planos de 2 cuadros
add(7, scene="eg_fuga", clean=True, cuadros=["rayas", "rayas", "rayas", "ambar", "rayas", "rayas", "rayas"])
add(9, scene="eg_vhs", clean=True, text="BUSCANDO SEÑAL")
add(3, scene="eg_fuga", clean=True, cuadros=["negro"], post=[{"type": "eg_estatica", "mezcla": .8}])

# ───────────── Tramo D (ref 868–913): cielo con derrame de píxeles que crece
tramo(868, 913)
V("canon_cielo_bruma.mp4", 45, CIELO, cam={"s": [1.05, 1.1]}, fx={"gain": 1.5},
  post=[{"type": "eg_derrame", "start": 8, "crece": 34, "y0": .50, "pre": True}])
sub("La herramienta no quita", 868, 895)
sub("lo que ya sabes hacer.", 895, 913)

# ───────────── Tramo E (ref 1420–1432): quemado de película y nota manuscrita de 3 cuadros
tramo(1420, 1432)
V("mar.jpg", 5, CALIDO, cam={"s": [1.2, 1.22]}, fx={"gain": 2.2})
add(4, scene="eg_fuga", clean=True, cuadros=["rojo", "blanco", "ambar", "rojo"])
add(3, scene="eg_nota")
sub("solo cambia la forma.", 1420, 1429)

# ───────────── Tramo F (ref 1818–1900): foto con esquinas redondeadas sobre negro
tramo(1818, 1900)
add(82, scene="eg_foto", caja=[.093, .283, .906, .705], img="src/oceano.mp4", look_img=TEAL1, cam_img={"s": [1.0, 1.06]}, finish={"vignette": 0, "grain": .02, "bloom": .1, "cap": 1})
sub("vas a verlo distinto", 1818, 1846)
sub("cuando lo intentes.", 1860, 1890)

# ───────────── Tramo G (ref 2091–2134): blanco y negro + palabra serif sola
tramo(2091, 2134)
V("cielo_tormenta.jpg", 15, MONO_OSC, cam={"s": [1.3, 1.36]})
V("roca_domo.jpg", 14, MONO_OSC, cam={"s": [1.05, 1.07]}, fx={"gain": .55})
V("exterior_bosque.mp4", 14, MONO, cam={"s": [1.6, 1.7], "x": [-.05, .05]}, fx={"mblur": .03})
gfx.append(dict(type="eg_palabra", text="MIEDO.", font="bold" if AILAB else "serif", w=.47, x=.5, y=.374,
                color="#ffffff", start=m(2106), dur=14, over_finish=True))

# ───────────── Tramo H (ref 2134–2250): sello fijo cuyo texto gira sobre 15 planos de 7–8 cuadros; barridos rojos
tramo(2134, 2250)
ROJOS = {2: dict(forma="franja", pos=[.5, .5], ancho=.07, umbral=0), 5: dict(forma="zigzag", pos=[.45, .55], ancho=.20),
         8: dict(forma="disco", pos=[.5, .5], ancho=.26, cy=.10, umbral=0), 11: dict(forma="banda", pos=[.3, .7], ang=40, ancho=.34),
         13: dict(forma="banda", pos=[.6, .4], ang=-40, ancho=.30)}
SEL = [("ruinas_torre.jpg", TEAL1, 1.5), ("feria_ciudad.mp4", TEAL2, 1.2), ("canon_risco.jpg", TEAL3, 1.7),
       ("feria_radial.mp4", TEAL2, 1.1), ("nubes_ladera.jpg", TEAL1, 1.4), ("rio_vuelo_canon.mp4", TEAL3, 1.1),
       ("cueva_domos.jpg", TEAL2, 1.6), ("feria_rueda.mp4", TEAL1, 1.15), ("montana_rio.jpg", TEAL1, 1.5),
       ("abadia.jpg", TEAL2, 1.3), ("nubes_lago.jpg", TEAL3, 1.6), ("roca_domo.jpg", TEAL1, 1.25),
       ("feria_torre.mp4", TEAL2, 1.1), ("niebla_valle.jpg", TEAL1, 1.5), ("ruinas_torre.jpg", TEAL3, 2.2)]
CORTES = [2134, 2139, 2147, 2154, 2162, 2169, 2176, 2184, 2191, 2199, 2206, 2213, 2221, 2228, 2236, 2243, 2250]
for j in range(len(CORTES) - 1):
    n, lk, sc = SEL[j % len(SEL)]
    extra = {}
    if j in ROJOS:
        extra["post"] = [dict(type="eg_rojo", pre=True, color="#ff7a1a" if AILAB else "#f00800", **ROJOS[j])]
    V(n, CORTES[j + 1] - CORTES[j], lk, cam={"s": [sc, sc * 1.015], "x": [(-.04, .03, 0)[j % 3]] * 2}, **extra)
gfx.append(dict(type="eg_sello", start=m(2134), dur=116, x=.5, y=.4266, r=.355, vel=-.25,
                text="AI LAB SCHOOL · APRENDE IA · " if AILAB else "HECHO A MANO · APRENDIDO CON IA · ",
                centro="IA", marca="subrayado", color=SELLO_COLOR, over_finish=True))
if not AILAB:
    sub("El mundo ya cambió", 2151, 2169)
    sub("muchas veces antes", 2169, 2198)
    sub("y cada vez", 2198, 2233)
    sub("alguien aprendió.", 2233, 2250)
else:   # CTA: comentar y seguir
    sub("El mundo ya cambió antes.", 2151, 2190)
    gfx.append(dict(type="eg_sub", text="Comenta «IA» y síguenos", start=m(2190), dur=60, over_finish=True,
                    font="bold", color="#ffffff", size=.030, y=.88 if HORIZ else .80))

edl = {"w": 1920 if HORIZ else 1080, "h": 1080 if HORIZ else 1920, "fps": 30,
       "finish": {"vignette": .35, "grain": .06, "bloom": .25, "soft": .5, "ca": .0012, "cap": 1.0, "contrast": 1.22,
                  "pivot": 70, "saturation": .85 if AILAB else .6},
       "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_169" if HORIZ else "") + ".json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
print(out, T[0], "cuadros", round(T[0] / 30, 2), "s")
