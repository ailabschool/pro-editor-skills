"""«El libro que nadie pidió»: un video de siete bloques con partes de tres skills. 24 fps.

    python3 build_edl.py                     # escribe montaje.json, los bloques y edl.json / edl_169.json y edl_916.json
    python3 build_edl.py --formato 9:16      # solo ese formato
    python3 ../../kit/material.py .          # antes: baja y corta las tomas (una vez)

1. `bloques/gancho_*.json`  (24 cuadros/s): ráfaga con el subtítulo al centro de `montaje-documental-hipercorte`.
2. `bloques/zoom_*.json`    (30 cuadros/s): cada plano se encoge dentro del siguiente, de `zoom-infinito-mosaico`.
3. `montaje.json`: el plan. `kit/bloques.py` lo vuelve EDL, escoge las uniones y avisa si algo no embona.
Los planes `montaje_papel.json`, `montaje_oscuro.json` y `montaje_curva.json` son otros tres montajes con partes de otras skills.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "kit"); sys.path.insert(0, KIT)
SUF = {"16:9": "169", "9:16": "916"}

# un solo revelado para las tres skills: madera en las sombras, papel en las luces
LIBROS = {"stops": [[0, "#060302"], [.25, "#251810"], [.53, "#876849"], [.8, "#dcc299"], [1, "#fdf3df"]], "gamma": .90, "mix": .44}
ACABADO = {"grain": .032, "vignette": .36, "bloom": .22, "soft": .35, "ca": .001, "cap": .98, "contrast": 1.16, "pivot": 88, "saturation": 1.0}
ARENA = {"como": "zoom-infinito-mosaico", "acento": "#e8b86a", "finish": ACABADO}
SERIF = {"como": "montaje-documental-archivo-tipografico", "alinea": "l", "lugar": "izq", "finish": ACABADO}


def toma(clip, en, s=(1.0, 1.05), x=0, y=0, v=None, **k):
    """v: a dónde se recorre la imagen en vertical (de una toma apaisada solo se ve una franja)."""
    d = {"src": f"src/{clip}.mp4", "in": en, "look": LIBROS, "cam": {"s": list(s), "x": [x, x], "y": [y, y]}, **k}
    if v is not None:
        d["9:16"] = {"cam": {"s": list(s), "x": [v, v], "y": [y, y]}}
    return d


# ----------------------------------------------------------------------------- bloque 1: ráfaga con subtítulo al centro
def gancho(V):
    W, H = (1080, 1920) if V else (1920, 1080)
    p = lambda clip, dur, en, s, h, v, **k: dict({"src": f"../src/{clip}.mp4", "in": en, "dur": dur, "look": LIBROS, "cam": {"s": list(s), "x": [v if V else h] * 2, "y": [0, 0]}}, **k)
    return {"w": W, "h": H, "fps": 24, "finish": ACABADO,
            "caption_style": {"size": .041 if V else .070, "weight": "Inter-SemiBold", "color": "#ffffff", "tracking": -.04, "shadow": .10, "x": .5, "y": .46 if V else .505, "max_w": .8},
            "shots": [p("dedos", 12, .3, (1.04, 1.12), 0, -.50), p("pila", 8, .4, (1.10, 1.15), -.04, -.12), p("espalda", 10, .6, (1.06, 1.12), 0, .10),
                      p("dedos", 6, 2.2, (1.50, 1.62), .06, .20, fx={"mblur": .012}), p("pasillo", 12, 1.6, (1.18, 1.26), .02, .10, tin={"type": "streak", "frames": 1, "px": 170}),
                      p("sala", 20, .8, (1.0, 1.06), 0, -.10)],
            "captions": [{"f": 3, "w": "hay", "new": True}, {"f": 9, "w": "libros"}, {"f": 21, "w": "que", "new": True}, {"f": 25, "w": "nadie"}, {"f": 37, "w": "ha pedido", "new": True}]}


# ----------------------------------------------------------------------------- bloque 2: zoom infinito
def zoom(V):
    W, H = (1080, 1920) if V else (1920, 1080)
    de = lambda h, v: v if V else h
    sans = {"fuente": "Inter-Medium", "tracking": -.05, "sombra": .30}
    serif = {"fuente": "InstrumentSerif-Italic.ttf", "tracking": -.02, "sombra": .30}
    return {"w": W, "h": H, "fps": 30, "finish": ACABADO, "shots": [{
        "scene": "zi_zoom_infinito", "dur": 96, "look": LIBROS, "paso_fps": 15, "niveles": [
            {"src": "../src/pasillo.mp4", "in": 4.4, "cx": de(.5, .56), "cy": .5, "zoom": [1.22, 1.06], "zoom_f": [0, 15],
             "textos": [dict(sans, lineas=[[["hasta", 3], ["que", 7]]], x=.5, y=de(.5, .46), ancho=de(.17, .36))]},
            {"src": "../src/toma_libro.mp4", "in": .2, "cx": de(.5, .52), "cy": .5, "f": 18, "caja": de([.225, .74, .17], [.27, .70, .20]), "queda": False,
             "textos": [dict(sans, lineas=[[["alguien", 26]]], x=de(.235, .5), y=de(.40, .30), ancho=de(.17, .40))]},
            {"src": "../src/toma_libro.mp4", "in": 7.6, "cx": de(.5, .70), "cy": .5, "f": 52, "caja": de([.72, .60, .17], [.55, .62, .20]), "queda": False,
             "textos": [dict(serif, lineas=[[["lo", 60], ["abre", 64]]], x=de(.72, .5), y=de(.20, .27), ancho=de(.18, .46))]}]}]}


# ----------------------------------------------------------------------------- el plan
def montaje():
    return {"_que_es": "Plan del video. Cámbialo y corre build_edl.py, o úsalo directo: python3 ../../kit/bloques.py montaje.json --formato 9:16",
            "piel": ARENA["como"], "fps": 24, "bloques": [
        {"nombre": "gancho en hipercorte", "edl": "bloques/gancho_169.json", "skill": "montaje-documental-hipercorte"},
        {"nombre": "la cifra", "pieza": "dato", "piel": ARENA, "dur": 76, "valor": 39.8, "decimales": 1, "sufijo": " %", "texto": "de los libros nuevos|*no salió* en seis años", "forma": "pila",
         "fuente": "Kent y otros, Universidad de Pittsburgh, 1979", "lugar": "izq", "9:16": {"lugar": "arriba-izq"}, "toma": toma("sala", 2.0, (1.06, 1.12), .02, v=.10, luz=.80)},
        {"nombre": "zoom infinito", "edl": "bloques/zoom_169.json", "skill": "zoom-infinito-mosaico"},
        {"nombre": "la pregunta", "pieza": "pregunta", "piel": ARENA, "dur": 56, "texto": "¿y si el tuyo|*sigue ahí*?", "lugar": "der", "9:16": {"lugar": "abajo-izq"}, "toma": toma("rostro", .4, (1.03, 1.09), -.10, v=.10, luz=.66)},
        {"puente": "porque", "piel": ARENA, "forma": "disolver", "dur": 20},
        {"nombre": "la cita", "pieza": "cita", "piel": SERIF, "dur": 100, "texto": "El que lee mucho y anda mucho, *ve mucho* y sabe mucho.", "autor": "Miguel de Cervantes", "cargo": "Don Quijote, II, 25",
         "lugar": "izq", "9:16": {"lugar": "abajo-izq"}, "toma": toma("pagina", 2.6, (1.10, 1.18), 0, v=-.20, luz=.50)},
        {"nombre": "el cierre", "pieza": "cierre", "piel": ARENA, "dur": 62, "texto": "ábrelo *tú*.", "lugar": "izq", "9:16": {"lugar": "abajo-izq"}, "toma": toma("lee", .6, (1.03, 1.09), .02, v=-.62, luz=.66)}]}


def escribe(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    import bloques as B
    fs = [sys.argv[sys.argv.index("--formato") + 1]] if "--formato" in sys.argv else ["16:9", "9:16"]
    m = montaje(); escribe(os.path.join(HERE, "montaje.json"), m)
    for f in fs:                                               # primero los bloques: el ensamblador busca solo al hermano de cada formato
        escribe(os.path.join(HERE, "bloques", f"gancho_{SUF[f]}.json"), gancho(f == "9:16")); escribe(os.path.join(HERE, "bloques", f"zoom_{SUF[f]}.json"), zoom(f == "9:16"))
    for f in fs:
        edl, avisos, planos, med = B.arma(m, HERE, HERE, f, "--rapido" not in sys.argv)
        for n in (["edl_169.json", "edl.json"] if f == "16:9" else ["edl_916.json"]):
            escribe(os.path.join(HERE, n), edl)
        print(f); B.informe(planos, avisos, edl["fps"], med)
