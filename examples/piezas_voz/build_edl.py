"""«El arrepentimiento»: lo que queda debajo de un cuadro. Pregunta, capítulo, definición, cita y lista con dos pieles. 24 fps.

    python3 build_edl.py                     # escribe edl.json / edl_169.json y edl_916.json
    python3 build_edl.py --formato 9:16      # solo ese formato
    python3 ../../kit/material.py .          # antes: baja y corta las tomas (una vez)

La pregunta del principio se contesta al final. Todo pasa en la misma tarde y en el mismo estudio; la definición es la única página clara.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

# un solo revelado: vino en las sombras, ocre en medio, papel viejo en las luces; la cinta azul del lienzo se apaga
ESTUDIO = {"stops": [[0, "#080304"], [.26, "#2b1915"], [.54, "#8d6a4d"], [.8, "#dcc198"], [1, "#fdf1dc"]], "gamma": .90, "mix": .46}
AZUL = {"tono": "azul", "cuanto": .7}                          # la cinta del lienzo: se apaga solo ese color
ACABADO = {"grain": .036, "vignette": .36, "bloom": .20, "soft": .4, "ca": .001, "cap": .98, "contrast": 1.10, "pivot": 78, "saturation": 1.0}
NOCHE = {"como": "montaje-documental-archivo-tipografico", "alinea": "l", "lugar": "izq", "finish": ACABADO}
PAGINA = {"como": "tinta-particulas-tipografia", "finish": dict(ACABADO, vignette=.12, bloom=0, contrast=1.04)}


def edl(formato="16:9"):
    V = formato == "9:16"
    W, H = (1080, 1920) if V else (1920, 1080)
    de = lambda h, v: v if V else h                            # cada formato lleva su toma, su encuadre y su lugar

    def toma(clip, en, s=(1.0, 1.05), x=0, y=0, **k):
        """x, y: a dónde se recorre la imagen (fracción del cuadro). Los clips que terminan en _v se filmaron en vertical."""
        c = lambda q: list(q) if isinstance(q, (list, tuple)) else [q, q]
        return dict({"src": f"src/{clip}.mp4", "in": en, "look": ESTUDIO, "apaga": AZUL, "cam": {"s": list(s), "x": c(x), "y": c(y)}}, **k)
    def plano(clip, dur, en, **k):
        d = toma(clip, en, **k); d.pop("apaga")
        return dict(d, dur=dur, post=[dict(AZUL, type="bl_apaga", pre=True)])
    pieza = lambda z, dur, **k: dict(scene="bl_" + z, dur=dur, clean=True, acabado=True, **k)      # sin "piel", usa la de todo el EDL ("piel_edl")

    shots = [
        # ---- gancho
        plano("pera", 14, .6, s=(1.02, 1.07), x=de(0, .20)),
        plano("cara", 14, .8, s=(1.04, 1.08), x=de(0, .22)),
        plano(de("pincel", "mano_v"), 10, 1.0, s=(1.10, 1.15), x=de(-.04, 0)),
        pieza("pregunta", 58, texto="¿Cuántos cuadros hay|debajo de *este*?", lugar=de("izq", "abajo-izq"), toma=toma("cuadro", .4, s=(1.02, 1.08), x=de(-.02, -.46), luz=.86)),
        # ---- capítulo
        pieza("capitulo", 48, numero=1, de=3, etiqueta="Parte", titulo="Lo que quedó|*debajo*", lugar=de("izq", "abajo-izq"), toma=toma(de("taller", "bodegon_v"), .4, s=(1.0, 1.05), luz=.76)),
        # ---- la única página clara
        pieza("definicion", 84, piel=PAGINA, palabra="arrepentimiento", clase="sustantivo masculino, en pintura", texto="corrección del pintor que, con los años, *vuelve a asomarse*.",
              lugar=de("izq", "abajo-izq"), toma=toma("cara", 2.2, s=(1.34, 1.40), x=de(.15, -.10), y=de(.05, .03))),
        # ---- respiro
        plano(de("paleta", "paleta_v"), 10, .8, s=(1.05, 1.10)),
        plano("contrapicado", 10, .8, s=(1.04, 1.08), x=de(0, .40)),
        plano(de("pincel", "mano_v"), 9, 3.0, s=(1.35, 1.42), x=de(-.10, .02), y=.03),
        # ---- la frase de todos
        pieza("cita", 76, texto="Echando a perder|se *aprende*.", autor="Refrán popular", comillas=False, lugar=de("izq", "abajo-izq"),
              toma=toma(de("ventana", "lado_v"), .4, s=(1.03, 1.09), x=de(-.01, 0), luz=.72)),
        # ---- tres puntos, tres cortes
        pieza("lista", 90, titulo="Pintar es", golpes=[7, 32, 57], lugar=de("izq", "abajo-izq"), puntos=[
            dict(texto="mirar,", toma=toma("cara", 4.0, s=(1.20, 1.25), x=de(.08, .06), luz=.66)),
            dict(texto="borrar", toma=toma(de("retoque", "mano_v"), de(.8, 2.0), s=de((1.12, 1.18), (1.22, 1.30)), x=de(.02, 0), luz=.84)),
            dict(texto="y *volver a mirar*.", toma=toma("mira", 1.0, s=(1.04, 1.10), x=de(-.02, .62), luz=.84))]),
        # ---- la respuesta
        pieza("pregunta", 84, texto="¿Cuántos cuadros hay|debajo de *este*?", respuesta="Los que hicieron *falta*.", cuando=36, lugar=de("izq", "abajo-izq"), lugar_respuesta=de("izq", "abajo-izq"),
              toma=toma(de("estudio", "caballete_v"), 1.0, s=(1.03, 1.07), luz=.84), toma_respuesta=toma("cuadro", 4.2, s=(1.22, 1.34), x=de(-.06, -.52), y=.02, luz=.95)),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": ACABADO, "piel_edl": NOCHE, "shots": shots}


def guarda(nombre, e):
    """Un plano por renglón: el EDL se puede leer y corregir a mano."""
    j = lambda v: json.dumps(v, ensure_ascii=False)
    with open(os.path.join(HERE, nombre), "w", encoding="utf-8") as fh:
        fh.write("{\n" + "".join(f" {j(k)}: {j(v)},\n" for k, v in e.items() if k != "shots") + ' "shots": [\n  ' + ",\n  ".join(map(j, e["shots"])) + "\n ]\n}\n")


if __name__ == "__main__":
    fs = [sys.argv[sys.argv.index("--formato") + 1]] if "--formato" in sys.argv else ["16:9", "9:16"]
    for f in fs:
        e = edl(f)
        for n in (["edl_169.json", "edl.json"] if f == "16:9" else ["edl_916.json"]):
            guarda(n, e)
        print(f, sum(s["dur"] for s in e["shots"]), "cuadros,", round(sum(s["dur"] for s in e["shots"]) / 24, 1), "s")
