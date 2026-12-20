"""Diario cinematográfico con letra manuscrita (referencia DXFPWGTkXUW) -> edl.json
Uso:  python3 build_edl.py            # reconstrucción (rojo #f3380b, 687 cuadros a 30 fps = 22.9 s)
      python3 build_edl.py --ailab    # versión AI Lab School (naranja #ff7a1a, título solo en el gancho, CTA)
      python3 build_edl.py --formato 16:9 [--ailab]   # horizontal 1920×1080 -> edl_169.json / edl_ailab_169.json
      python3 ../../kit/proedit.py edl.json --still 80 prueba.png
Tiempos: cada tramo copia los cuadros exactos del original (ver TRAMOS)."""
import json, sys

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
ROJO_TXT = "#ff7a1a" if AILAB else "#f3380b"

# Etalonajes monocromos (LUT sobre luminancia). Sombras negras, medios rojo-naranja, altas ámbar.
ROJO = {"stops": [[0, "#030000"], [.22, "#2a0400"], [.5, "#8a1602"], [.78, "#cf3a0a"], [1, "#f08a45"]], "gamma": 1.25}
ROJO_OSC = {"stops": [[0, "#020000"], [.3, "#1c0200"], [.6, "#5c0d02"], [.85, "#a8300f"], [1, "#e8d3bf"]], "gamma": 1.5}
AMBAR = {"stops": [[0, "#060200"], [.3, "#3a1300"], [.55, "#8a4203"], [.8, "#c98016"], [1, "#f2bc4c"]], "gamma": 1.2}
FRIO = {"stops": [[0, "#04060a"], [.35, "#252c38"], [.7, "#8b8f96"], [1, "#e4e1da"]], "gamma": 1.1}
CALIDO = {"stops": [[0, "#050202"], [.35, "#3a1d14"], [.7, "#b58a6c"], [1, "#fbe9d2"]], "gamma": 1.2}
if AILAB:   # misma receta, tono corrido al naranja de marca
    ROJO = {"stops": [[0, "#030100"], [.22, "#2c0b00"], [.5, "#8f3204"], [.78, "#e0620f"], [1, "#ff9a4a"]], "gamma": 1.25}

FIN = {"vignette": .55, "grain": .05, "bloom": .18, "soft": .45, "ca": .0012, "cap": 1.0, "contrast": 1.0, "saturation": .8}
FONDO = ["#c4500c", "#7a2a04"] if AILAB else ["#a42606", "#6c1202"]
HALO = {"type": "jw_halacion", "fuerza": .3, "pre": True}

# Tramos del original (cuadros a 29.97 fps) que se rehacen, en orden. La comparación usa estos mismos tramos.
TRAMOS = [(0, 150), (150, 229), (348, 455), (455, 584), (751, 875), (944, 993), (1167, 1216)]

S = []
def plano(**k):
    k.setdefault("post", [dict(HALO)])
    S.append(k)
    return k

HOJA_AMBAR = dict(papel="#d9952e", tinta="#3a1c04", renglon=.034, fuente="rapida", por=7, cuadricula=False, fringe=0)
HOJA_PIEL = dict(papel="#c08a5e", tinta="#1e0c06", renglon=.085, fuente="mano", por=3, fringe=4)

# ------------------------------------------------------------------ tramo 1: gancho (orig. 0-150)
plano(src="src/mano_escribe.mp4", **{"in": .4}, dur=8, look=ROJO_OSC, cam={"s": [1.5, 2.2], "rz": [-18, -10]}, fx={"zblur": [.05, .22]})
plano(scene="jw_hojas", dur=8, **dict(HOJA_AMBAR, renglon=.2, fuente="mano", por=2, semilla=4), zoom=[1.6, 1.75], giro=[-24, -20],
      foco=1.6, foco_ancho=.12, look=AMBAR, fx={"gain": [1.25, 1.25]})
plano(src="black", color="#0b0706", dur=2, post=[])
plano(scene="jw_hojas", dur=6, **dict(HOJA_AMBAR, semilla=2), zoom=[1.0, 1.02], foco=.2, fx={"gain": [.85, .7]},
      gfx=[{"type": "jw_garabatos", "start": 3, "gordo": True, "n": 4, "grosor": 3, "opacity": 1, "region": [.3, .25, .7, .75], "seed": 7}])
cu = plano(scene="jw_cuaderno", dur=126, zoom=[1.0, 1.10], destello=2, fondo=FONDO, gfx=[
    {"type": "jw_garabatos", "start": 0, "dur": 4, "gordo": True, "n": 4, "grosor": 3, "opacity": .9, "region": [.25, .2, .75, .8], "seed": 3},
    {"type": "jw_garabatos", "start": 4, "dur": 26, "n": 3, "grosor": 1, "opacity": .75, "region": [.1, .3, .85, .62], "seed": 5},
    # letra manuscrita: empieza en el cuadro 53 del original, completa en ~80, sale 96-102
    {"type": "jw_manuscrita", "texto": "este es mi diario", "fuente": "mano", "alto": .054, "grosor": 1, "x": .5, "y": .338,
     "inicio": 0, "start": 29, "dur": 49, "vel": 22, "garabato": 2, "fade_out": 6},
    # subtítulo blanco que se acumula con el borde izquierdo fijo: 112, 122, 130, 137 -> corte en 148
    {"type": "jw_palabra", "modo": "acumula", "start": 88, "dur": 36, "color": "#ffffff", "cap": .024, "y": .666, "halo": .2,
     "palabras": [[0, "LO"], [10, "ESCRIBO"], [18, "CADA"], [25, "DÍA"]]},
])
if AILAB:   # título solo en el gancho
    cu["gfx"].append({"type": "title", "text": "TU DIARIO DE IA", "weight": "ExtraBold", "size": .034, "color": "#ffffff",
                      "x": .5, "y": .2, "start": 6, "dur": 80, "fade_in": 4, "fade_out": 6})

# ------------------------------------------------------------------ tramo 2: palabra roja por corte (orig. 150-229)
plano(src="src/alumna_clase.mp4", **{"in": .3}, dur=42, look=FRIO, cam={"s": [1.25, 1.32], "y": [.04, .04]},
      gfx=[{"type": "jw_palabra", "color": ROJO_TXT, "palabras": [[0, "DUDAS"]]}])
plano(src="src/mano_escribe.mp4", **{"in": 1.2}, speed=.6, dur=37, look=AMBAR, cam={"s": [1.5, 1.56], "x": [.06, .06]},
      fx={"dof": {"strength": 1.2, "focus": .5, "width": .3}},
      gfx=[{"type": "jw_palabra", "color": ROJO_TXT, "palabras": [[0, "PRISA"]]}])

# ------------------------------------------------------------------ tramo 3 (orig. 348-455): negro 4 f + plano, plano rojo, látigo de hojas
plano(src="black", color="#070605", dur=4, post=[], gfx=[{"type": "jw_palabra", "color": ROJO_TXT, "palabras": [[0, "IDEAS"]]}])
plano(src="src/teclas.mp4", **{"in": .3}, dur=30, look=CALIDO, cam={"s": [1.3, 1.34]},
      gfx=[{"type": "jw_palabra", "color": ROJO_TXT, "palabras": [[0, "IDEAS"]]}])
plano(src="src/manos_cheque.mp4", **{"in": 2.0}, dur=39, look=ROJO_OSC, cam={"s": [1.45, 1.5]},
      gfx=[{"type": "jw_palabra", "color": ROJO_TXT, "palabras": [[0, "GANAS"]]}])
plano(scene="jw_hojas", dur=9, **dict(HOJA_PIEL, semilla=11), zoom=[1.3, 1.3], pan_y=[-.5, .1], latigo=[150, 30], latigo_ang=90, foco=.3)
plano(scene="jw_hojas", dur=4, **dict(HOJA_PIEL, semilla=11), zoom=[1.3, 1.3], pan_y=[.1, .12], pan_x=[-.1, -.1], foco=.5)
plano(scene="jw_hojas", dur=2, **dict(HOJA_PIEL, semilla=12), zoom=[1.3, 1.3], pan_x=[-.3, .3], latigo=[120, 120], latigo_ang=0, foco=.3)
H_FIN = dict(HOJA_PIEL, semilla=13, texto=["lo que", "ya entendí", "Aprender.", "se vuelve", "mío."], renglon=.085,
             zoom=[1.28, 1.32], giro=[-3, -3], foco=.9, foco_ancho=.34, dur=19)
plano(scene="jw_hojas", **H_FIN, latigo=[40, 0], latigo_ang=0)

# ------------------------------------------------------------------ tramo 4 (orig. 455-584): columna + látigo
plano(src="src/pizarron.mp4", **{"in": .5}, speed=.5, dur=100, look=ROJO, cam={"s": [1.2, 1.26]}, gfx=[
    {"type": "jw_residuo", "hoja": H_FIN, "frames": 12},
    {"type": "jw_columna", "palabras": ["ES", "LA", "FORMA", "MÁS", "CLARA", "DE", "PENSAR"], "entradas": [33, 39, 45, 52, 62, 73, 79]},
])
plano(scene="jw_hojas", dur=6, **dict(HOJA_PIEL, papel="#b9a37c", semilla=21), zoom=[1.8, 1.8], giro=[-35, -35], pan_x=[-.3, .3],
      latigo=[160, 160], latigo_ang=35, foco=.2)
plano(src="src/mano_escribe.mp4", **{"in": 2.2}, dur=10, look=AMBAR, cam={"s": [1.7, 1.74], "x": [.08, .08]})
plano(scene="jw_hojas", dur=4, **dict(HOJA_PIEL, papel="#b8b2a8", tinta="#22262c", fuente="firma", renglon=.11, por=2, semilla=22),
      zoom=[1.5, 1.5], giro=[8, 8], latigo=[60, 0], latigo_ang=20, foco=.3)
plano(scene="jw_hojas", dur=9, **dict(HOJA_AMBAR, renglon=.3, fuente="mano", por=1, semilla=23), zoom=[2.2, 2.3], giro=[70, 74],
      foco=2.2, foco_ancho=.05, look=AMBAR, fx={"gain": [1.3, 1.3]})

# ------------------------------------------------------------------ tramo 5 (orig. 751-875): firma, barrido, número
plano(scene="jw_negro", dur=76, post=[], gfx=[
    {"type": "jw_firma", "texto": "Constancia", "alto": .105, "y": .47, "dur": 55, "acento": "#e0141c"},
    {"type": "jw_garabatos", "start": 4, "dur": 50, "n": 2, "opacity": .45, "region": [.08, .25, .9, .78], "seed": 9},
    {"type": "jw_manuscrita", "texto": "me dio voz", "modo": "reemplaza", "fuente": "mano", "alto": .05, "grosor": 1, "y": .5,
     "start": 55, "dur": 20, "vel": 30, "garabato": 2, "pausa": 2, "garabato_h": 1.2},
    {"type": "jw_garabatos", "start": 55, "dur": 20, "n": 2, "opacity": .5, "color": "#e0141c", "region": [.3, .5, .7, .8], "seed": 2},
    {"type": "jw_garabatos", "start": 75, "dur": 1, "gordo": True, "n": 2, "grosor": 2, "opacity": .9, "region": [.4, .4, .6, .5], "seed": 4},
])
plano(scene="jw_barras", dur=4, colores=["#1b222b", "#2b3440", "#0b0d10", "#39424e"], vel=90, post=[
        {"type": "jw_falla", "start": 2, "dur": 2, "sec": ["rojo", "estirado"]}],
      gfx=[{"type": "jw_manuscrita", "texto": "Claridad", "fuente": "mano", "alto": .085, "grosor": 1, "y": .52, "garabato": 0, "vel": 400, "dur": 3}])
plano(scene="jw_barras", dur=22, vel=75, semilla=8)
plano(scene="jw_velocimetro", dur=22, valor=[1, 21], rotulo="día", post=[])

# ------------------------------------------------------------------ tramo 6 (orig. 944-993): viñeta + rótulo manuscrito que cambia
plano(src="src/alumna_clase.mp4", **{"in": 2.6}, dur=49, look=FRIO, cam={"s": [1.0, 1.03]}, fx={"gain": [.8, .8]},
      post=[{"type": "jw_vineta", "pre": True, "y": .642, "rx": .36, "ry": .173}],
      gfx=[{"type": "jw_manuscrita", "texto": "Memoria", "fuente": "mano", "alto": .085, "grosor": 1, "y": .41, "garabato": 4, "vel": 50,
            "garabato_h": 1.6, "dur": 24},
           {"type": "jw_manuscrita", "texto": "esta Página.", "modo": "reemplaza", "fuente": "mano", "alto": .085, "grosor": 1, "y": .41,
            "start": 24, "dur": 23, "garabato": 4, "vel": 60, "garabato_h": 1.6},
           {"type": "jw_garabatos", "start": 47, "dur": 2, "gordo": True, "n": 1, "grosor": 2, "opacity": 1, "region": [.3, .39, .6, .43]},
           {"type": "jw_garabatos", "start": 0, "dur": 10, "n": 2, "opacity": .6, "region": [.1, .3, .85, .6], "seed": 6}])

# ------------------------------------------------------------------ tramo 7 (orig. 1167-1216): cierre manuscrito con chispas
CTA = "comenta diario\ny síguenos..." if AILAB else "lee la\ndescripción..."
plano(scene="jw_negro", dur=49, post=[], gfx=[
    {"type": "jw_chispas", "start": 0, "frames": 12, "n": 30},
    {"type": "jw_manuscrita", "texto": CTA, "fuente": "mano", "alto": .06, "x": .5, "y": .47, "start": 14, "dur": 35,
     "vel": 40, "garabato": 2, "subraya": True, "tachar": 5, "interlinea": .95},
    {"type": "jw_garabatos", "start": 36, "dur": 10, "n": 1, "opacity": .6, "region": [.25, .56, .45, .68], "seed": 12},
])

edl = {"w": 1080, "h": 1920, "fps": 30, "finish": FIN, "shots": S}
out = "edl.json"
if FORMATO == "16:9":
    # El plugin mide letra y trazos contra 1.5 × lado corto (1620 px) y rehace cuaderno, hoja y viñeta; aquí solo se separa
    # del cuaderno (que en horizontal ocupa y 0.28–0.72) la letra que iba encima y debajo de él.
    edl["w"], edl["h"], out = 1920, 1080, "edl_ailab_169.json" if AILAB else "edl_169.json"
    for g in cu["gfx"]:
        if g["type"] == "jw_manuscrita":
            g["y"] = .17
        if g["type"] == "title":                       # título del motor: fracción del alto
            g.update(size=.05, y=.075)
        if g["type"] == "jw_palabra":
            g["y"] = .86
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out + ":", sum(s["dur"] for s in S), "cuadros,", len(S), "planos", "(AI Lab School)" if AILAB else "")
