"""Ejemplo «ojo de pez con texto curvo» (ref. Dehjq7QqHeo). Genera edl.json (4:3, 1440×1080, 30 fps, 624 cuadros = 20.8 s).

  python3 build_edl.py                 # original: Inter Bold + amarillo        -> edl.json
  python3 build_edl.py --vertical      # 9:16 AI Lab School (Montserrat, naranja) -> edl_vertical.json
  python3 build_edl.py --formato 16:9  # original en 16:9 -> edl_169.json   ·   --formato 9:16 -> edl_916.json
  python3 build_edl.py --vertical --formato 16:9   # AI Lab School en 16:9 -> edl_ailab_169.json   (--formato 4:3 = nativo)
  python3 build_edl.py --previa        # lo mismo a media resolución (revisión rápida) -> edl_previa.json
  python3 ../../kit/proedit.py edl.json salida.mp4      |      --still 160 cuadro.png

Tramos (cuadros del original entre paréntesis): gancho cómic (0–52) · silueta y rayos (67–138) · título en el disco
(138–201) · «3 formas» y guardar (201–297) · ficha 2 + tarjeta que se abomba (445–566) · ficha 3 + disco que crece
(566–677) · cabeza con arcos (677–727) · pantalla con subtítulo de una palabra (727–787).
Los tiempos de cada palabra son los medidos; el texto es propio (aprender IA).
"""
import json, math, os, sys
AILAB = "--vertical" in sys.argv or "--ailab" in sys.argv      # marca: Montserrat + naranja y cierre de comentar/seguir
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
assert FORMATO in (None, "4:3", "16:9", "9:16"), "--formato 4:3 | 16:9 | 9:16"
if FORMATO is None:
    FORMATO = "9:16" if AILAB else "4:3"                      # nativos: original 4:3, AI Lab School 9:16
V = FORMATO == "9:16"                                          # composición vertical (no depende de la marca)
W, H = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FORMATO]
if "--previa" in sys.argv:          # media resolución para revisar rápido (todo se mide en fracciones)
    W, H = W // 2, H // 2
U = min(W, H)
H169 = FORMATO == "16:9"
X = lambda x: .5 + (x - .5) * .75 if H169 else x      # en 16:9 lo que rodea al disco conserva su distancia al centro (en U)
EST = "ailab" if AILAB else "original"
K = lambda w, f, **k: dict(w=w, f=f, **k)          # palabra
C = lambda w, f, **k: dict(w=w, f=f, clave=True, **k)   # palabra clave (color de acento)

shots = []
def add(**k):
    k.setdefault("look", "none"); k.setdefault("estilo", EST)
    shots.append(k)

# ---------------------------------------------------------------- 1 · gancho cómic (52 cuadros)
tar = [("src/factory.mp4", 0, .17, .20, -9), ("src/rocket.mp4", 0, .84, .19, 7),
       ("src/computers.mp4", 0, .15, .74, 6), ("src/crowd.mp4", 0, .85, .76, -5)]
if V:
    tar = [(a, b, x, .16 + (y - .2) * 1.05 if y < .5 else .60 + (y - .74), r) for a, b, x, y, r in tar]
add(scene="fe_comic", dur=52, fondo="bn", llamas=3, centro=[.5, .46], sale_latigo=4,
    figura=dict(src="src/banquero.mp4", matte="src/banquero_matte.mp4", modo="recorte", x=.5, base=1.0,
                alto=.60 if V else .93, recorta=[.10, .06, .80, .90]),
    tarjetas=[dict(src=a, **{"in": b}, x=x, y=y, w=.46 if not V else .40, rot=r, f=3) for a, b, x, y, r in tar],
    camara=dict(zoom=[[3, 1.0], [29, 1.07, "lin"], [32, 1.42, "out"], [51, 1.46, "lin"]]),
    textos=[dict(tipo="linea", x=.27, y=.60 if not V else .50, px=.11, sombra=.8, palabras=[C("Ya", 4)]),
            dict(tipo="linea", x=.72, y=.52 if not V else .44, px=.09, sombra=.8, palabras=[C("usas", 6)]),
            dict(tipo="linea", x=.24, y=.40 if not V else .36, px=.085, sombra=.8, palabras=[C("la IA", 10)]),
            dict(tipo="linea", x=.74 if not V else .66, y=.30 if not V else .30, px=.075, sombra=.8, palabras=[C("diario,", 22)]),
            dict(tipo="linea", x=.5, y=.74 if not V else .64, px=.15, sombra=.9, brillo=.9, palabras=[K("PERO", 30)])])

# ---------------------------------------------------------------- 2 · silueta sobre negro → rayos (71 cuadros)
sx = .30 if not V else .5
tar2 = [("src/computers.mp4", 1, .66, .30, -6), ("src/factory.mp4", 2, .90, .26, 9), ("src/crowd.mp4", 1, .86, .52, 4),
        ("src/rocket.mp4", 1, .66, .62, -4), ("src/factory.mp4", 0, .84, .82, 7)]
if V:
    tar2 = [(a, b, .5 + (x - .78) * 1.5, .06 + (y - .26) * .34, r) for a, b, x, y, r in tar2[:4]]
add(scene="fe_comic", dur=71, fondo=[[0, "negro"], [18, "rayos"]], centro=[sx + .02, .46], flash=[[15, "negativo"]],
    figura=dict(src="src/banquero.mp4", matte="src/banquero_matte.mp4", modo="silueta", color="#f7b21e" if not AILAB else "#141414", x=sx, base=1.0,
                alto=.86 if not V else .56, recorta=[.17, .06, .74, .74], **{"in": 1.5}),
    tarjetas=[dict(src=a, **{"in": b}, x=x, y=y, w=.34 if not V else .30, rot=r, f=19, cambia=20 if n == 0 else 0)
              for n, (a, b, x, y, r) in enumerate(tar2)],
    textos=[dict(tipo="arco", lado="arriba", cx=sx - .012, cy=.44 if not V else .615, rx=.23 * U / W, ry=.23 * U / H, centro=-84,
                 px=.075, sombra=.7, entra="blur", palabras=[K("tus", 3), K("ideas", 7)]),
            dict(tipo="apilado", x=sx - .13 * U / W, y=.80 if not V else .86, px=.068, inter=1.0, sombra=.85,
                 palabras=[K("van", 23, l=0, dx=0), K("delante", 31, l=-.32, dx=1.75), K("de", 35, l=.42, dx=4.3), K("tus", 43, l=1.1, dx=3.5),
                           K("prompts", 45, l=1.8, dx=3.7), K("todavía.", 55, l=2.5, dx=4.9)])])

# ---------------------------------------------------------------- 3 · título dentro del disco (63 cuadros)
add(scene="fe_lente", dur=63, src="src/joven.mp4", foco=[.42, .46], zoom=1.0, cx=.49 if not V else .5, cy=.46 if not V else .42,
    ancho=.72 if not V else .86, alto=.65 if not V else .78, forma=2.0, fuerza=1.0, vineta=.6, pluma=.05, aro=.9, aro_ang=-58, asienta=10,
    textos=[dict(tipo="arco", lado="arriba", radio=1.02, centro=-93, px=.088,
                 palabras=[K("Así", 0), K("se", 6), C("aprende", 12), K("IA", 16)]),
            dict(tipo="arco", lado="abajo", radio=.78, centro=97, px=.055, sombra=.5,
                 palabras=[K("El", 22), C("método", 30), K("lupa", 42)])])

# ---------------------------------------------------------------- 4 · «hay 3 formas» + guardar (96 cuadros)
ROT, ZOOM = 38, 1.45
ficha = dict(x=.52 if not V else .5, y=.44, paso=.27, lado=.15)
t2 = (ficha["x"] * W, ficha["y"] * H)                       # ficha 2 en px
def gira(x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c - y * s, x * s + y * c
# la cámara final deja la ficha 2 en (0.27, 0.52) de la pantalla, como en el original
p2 = (.27, .52) if not V else (.20, .36)
dx, dy = gira((p2[0] - .5) * W, (p2[1] - .5) * H, ROT)
cam1 = ((t2[0] - dx / ZOOM) / W, (t2[1] - dy / ZOOM) / H)
def mundo(sx_, sy_):
    """Punto del mundo que cae en (sx_, sy_) de la pantalla tras el látigo."""
    ax, ay = gira((sx_ - .5) * W, (sy_ - .5) * H, ROT)
    return cam1[0] + ax / ZOOM / W, cam1[1] + ay / ZOOM / H
g1, g2, g3 = (mundo(.60, .35), mundo(.59, .535), mundo(.585, .73)) if not V else (mundo(.64, .58), mundo(.64, .68), mundo(.64, .78))
add(scene="fe_tres", dur=96, n=3, fichas=dict(f=[1, 3, 5], **ficha),
    flecha=dict(a=2, f=[41, 55], desde="abajo"),
    camara=dict(x=[[0, .5], [62, .5 + .01], [69, cam1[0], "out"], [95, cam1[0] + .004, "lin"]],
                y=[[0, .5], [62, .5], [69, cam1[1], "out"], [95, cam1[1], "lin"]],
                rot=[[0, 0], [62, 4, "lin"], [69, ROT, "out"], [95, ROT + 1.5, "lin"]],
                zoom=[[0, 1.0], [62, 1.04, "lin"], [69, ZOOM, "out"], [95, ZOOM * 1.02, "lin"]]),
    icono=dict(tipo="guardar", x=g2[0], y=g2[1], alto=.14, f=69, rot=ROT),
    textos=[dict(tipo="linea", x=ficha["x"], y=.27 if not V else .34, px=.068 if not V else .06, entra="cae", color="#f5d92e" if not AILAB else "#ff7a1a",
                 palabras=[K("Y", 3), K("hay", 5), K("3", 7), K("formas", 9), K("claras", 11)]),
            dict(tipo="apilado", x=.13 if not V else .10, y=.66 if not V else .545, px=.05, inter=1.0,
                 **({"sale": 64} if V else {}),
                 palabras=[K("de", 33, l=0, dx=0), C("usarla", 37, l=.6, dx=0), K("en", 45, l=.95, dx=2.85), C("tu", 49, l=.05, dx=3.3),
                           C("día.", 53, l=.6, dx=4.0)]),
            dict(tipo="linea", x=g1[0], y=g1[1], rot=ROT, px=(.066 if not V else .054) / ZOOM, palabras=[K("Guarda", 69), K("este", 71), K("video", 73)]),
            dict(tipo="linea", x=g3[0], y=g3[1], rot=ROT, px=.058 / ZOOM, palabras=[K("para", 81), K("después.", 83)])])

# ---------------------------------------------------------------- 5 · ficha 2 → tarjeta que se abomba (29 + 92 cuadros)
def fichas_plano(n, dur, f1):
    add(scene="fe_tres", dur=dur, n=3, activa=n, fichas=dict(f="desliza", x=.5 + (.02 if not V else 0), y=.5, paso=.27, lado=.15),
        flecha=dict(a=n, f=[1 if n == 2 else 8, f1], desde="arriba"), semilla=7 + n,
        camara=dict(zoom=[[0, 1.12], [dur, 1.2, "lin"]], x=[[0, .5 + (n - 2) * .27 * U / W * .8], [dur, .5 + (n - 2) * .27 * U / W]]))
fichas_plano(2, 29, 15)
cxl = .46 if not V else .5
cyl = (.50 if H169 else .48) if not V else .42          # en 16:9 baja un poco: el arco de arriba no toca el borde
A0, B0 = (1.12, .86) if not V else (.94, .72)
A1, B1 = (.88, .68 if H169 else .72) if not V else (.84, .70)
add(scene="fe_lente", dur=92, src="src/joven.mp4", foco=[.42, .50], zoom=1.0, **{"in": 2.0}, cx=cxl, cy=cyl, entrada="glitch_blanco",
    ancho=[[0, A0], [36, A0], [56, A1]], alto=[[0, B0], [36, B0], [56, B1]],
    forma=[[0, 14], [36, 14], [46, 4, "in"], [56, 2.3, "out"]], fuerza=[[0, .16], [36, .16], [56, 1.0]],
    vineta=[[0, .12], [36, .12], [56, .5]], pluma=[[0, .012], [36, .012], [56, .05]], aro=[[0, 0], [44, 0], [58, .35]], asienta=14,
    textos=[dict(tipo="linea", x=cxl - .02, y=cyl - .005, px=.055 if not V else .05, sombra=.45,
                 palabras=[K("Pon", 4), K("tu", 6), K("duda", 8), C("al centro", 10)]),
            dict(tipo="arco", lado="arriba", radio=1.09, centro=-80, px=.082, desde=40,
                 palabras=[K("y", 46), C("deja", 48), K("que", 50), K("la IA", 52), K("la", 56), K("rodee.", 58)])])

# ---------------------------------------------------------------- 6 · ficha 3 → disco que crece (26 + 85 cuadros)
fichas_plano(3, 26, 18)
add(scene="fe_lente", dur=85, src="src/joven.mp4", foco=[.42, .50], **{"in": 5.2}, cx=.5, cy=[[0, .46], [83, .485]] if not V else .42,
    entrada="glitch", asienta=0, zoom=[[0, 1.0], [83, 1.12]],
    ancho=[[0, .86], [28, .87, "lin"], [58, 1.02], [83, 1.05, "lin"]] if not V else [[0, .78], [28, .80, "lin"], [58, .95], [83, .98, "lin"]],
    alto=[[0, .85], [28, .86, "lin"], [58, .95], [83, .97, "lin"]] if not V else [[0, .78], [28, .80, "lin"], [58, .95], [83, .98, "lin"]],
    forma=2.0, fuerza=[[0, 1.0], [28, 1.05], [83, 1.4]], vineta=.7, pluma=.04, aro=1.0, aro_ang=-62, ca=[[0, 0], [28, .004], [70, .03]],
    textos=[dict(tipo="apilado", x=(X(.19) if not V else .14), y=(.74 if not V else .50), px=.058, inter=.8,
                 palabras=[K("Deja", 2, l=0, dx=.25), K("que", 4, l=1, dx=0), C("la práctica", 10, l=2, dx=.35), K("crezca", 24, l=1, dx=2.15)]),
            dict(tipo="apilado", x=(X(.60) if not V else .58), y=(.42 if not V else .33), px=.058, inter=.8,
                 palabras=[K("si", 34, l=0, dx=.9), K("la", 40, l=1, dx=.2), C("curiosidad", 46, l=2, dx=0), K("aprieta.", 64, l=3, dx=2.3)])])

# ---------------------------------------------------------------- 7 · a cámara con arcos alrededor (50 cuadros)
ac = dict(cx=.455 if not V else .5, cy=.80, rx=.30 if not V else .46, ry=.40 if not V else .26)
A_IZQ, A_DER = (-127, -50) if not V else (-142, -38)
add(scene="fe_cabeza", dur=50, src="src/joven.mp4", foco=[.40, .44], zoom=1.22, latigo=4, tinte="#4f6cf0", tinte_mix=.55, ganancia=1.55, levanta=14, **{"in": 7.0},
    textos=[dict(tipo="arco", lado="arriba", centro=A_IZQ, px=.046, **ac, palabras=[K("Misma", 3), C("herramienta", 7)]),
            dict(tipo="arco", lado="arriba", centro=A_DER, px=.046, **ac, palabras=[K("otro", 35), C("resultado", 39)])])

# ---------------------------------------------------------------- 8 · pantalla con subtítulo de una palabra (60 cuadros)
add(scene="fe_pantalla", dur=60, busca="editor de video", busca_f=4, cps_f=2.6,
    camara=dict(x=[[0, .70], [34, .68, "lin"], [46, .40, "inout"], [59, .38, "lin"]], y=[[0, .29], [34, .29], [46, .37, "inout"], [59, .37]],
                zoom=[[0, 3.2 if not V else 1.35], [34, 3.1 if not V else 1.3, "lin"], [46, 1.7 if not V else 1.0, "inout"], [59, 1.75 if not V else 1.02, "lin"]],
                giro=[[0, 0], [34, 0], [46, .25], [59, .3]]),
    sub_y=.66 if not V else .60, sub_px=.05,
    subtitulo=[K("Una", 0), K("forma", 8), K("de", 13), K("hacerlo", 18), K("es", 23), K("pedirle", 28), K("a", 33),
               C("la IA", 43), K("un", 53)])

if AILAB:   # cierre AI Lab School: comentar y seguir (sin título en pantalla fuera del gancho)
    add(scene="fe_cabeza", dur=66, src="src/joven.mp4", foco=[.40, .44], zoom=1.22, latigo=4, tinte="#1a1a1a", tinte_mix=.35, **{"in": 3.0},
        sub_y=.60 if V else .66, sub_px=.075,
        subtitulo=[K("Comenta", 2), C("«IA»", 12), K("y", 26), K("síguenos", 30), K("en", 42), C("AI Lab School", 46, px=.06)])

edl = {"w": W, "h": H, "fps": 30,
       "finish": {"vignette": 0, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
       "shots": shots}
nom = "edl_vertical" if AILAB else "edl"                       # nombres de siempre para los nativos
if FORMATO != ("9:16" if AILAB else "4:3"):
    nom = ("edl_ailab" if AILAB else "edl") + {"16:9": "_169", "9:16": "_916", "4:3": "_43"}[FORMATO]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), nom + ("_previa" if "--previa" in sys.argv else "") + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros")
