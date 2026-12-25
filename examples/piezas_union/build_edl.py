"""«La misma nota»: tres violines antes de la toma. Rótulo, ficha, puentes, tarjeta y cierre con una sola piel. 24 fps.

    python3 build_edl.py                     # escribe edl.json / edl_169.json y edl_916.json
    python3 build_edl.py --formato 9:16      # solo ese formato
    python3 ../../kit/material.py .          # antes: baja y corta las tomas (una vez)

Las piezas de unión no cuentan nada por su cuenta: dicen dónde estamos, dan un dato sin tapar la toma, pasan de una idea a otra y cierran.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

# un solo revelado: azul en las sombras, barniz en los medios, luz de foco en las altas
SALA = {"stops": [[0, "#02050b"], [.24, "#101a2b"], [.52, "#7a5d47"], [.8, "#dfbd90"], [1, "#fff3df"]], "gamma": .92, "mix": .34}
ACABADO = {"grain": .032, "vignette": .36, "bloom": .24, "soft": .35, "ca": .001, "cap": .98, "contrast": 1.12, "pivot": 84, "saturation": 1.04}
PIEL = {"como": "kinetic-typography-video-ensayo", "alinea": "l", "lugar": "izq", "acento": "#e7b271", "apagado": "#c3cbd2", "finish": ACABADO,
        "fondo": {"tipo": "estudio", "color": "#05080f", "luces": ["#16263c"], "x": .30, "y": .30, "rx": .55, "ry": .7, "fuerza": .85}}


def edl(formato="16:9"):
    V = formato == "9:16"
    W, H = (1080, 1920) if V else (1920, 1080)
    de = lambda h, v: v if V else h                            # cada formato lleva su toma, su encuadre y su lugar

    def toma(clip, en, s=(1.0, 1.05), x=0, y=0, **k):
        """x, y: a dónde se recorre la imagen (fracción del cuadro). Los clips que terminan en _v se filmaron en vertical."""
        c = lambda q: list(q) if isinstance(q, (list, tuple)) else [q, q]
        return dict({"src": f"src/{clip}.mp4", "in": en, "look": SALA, "cam": {"s": list(s), "x": c(x), "y": c(y)}}, **k)
    plano = lambda clip, dur, en, **k: dict(toma(clip, en, **k), dur=dur)
    pieza = lambda z, dur, **k: dict(scene="bl_" + z, dur=dur, clean=True, acabado=True, **k)      # la piel va una vez, en "piel_edl"
    puente = lambda dur, **k: dict(scene="bl_puente", dur=dur, clean=True, **k)

    shots = [
        # ---- la pregunta, desde el primer cuadro, mientras el estuche se abre
        pieza("pregunta", 50, texto="¿Cuándo empieza|la *música*?", espera=0, lugar=de("abajo-izq", "abajo-izq"), toma=toma("estuche", .5, s=(1.02, 1.08), x=de(-.02, -.55), luz=.84, desde=8)),
        plano("resina", 13, .5, s=(1.06, 1.10), x=de(0, -.62)),
        plano("silueta", 13, 2.4, s=(1.04, 1.08), x=de(.02, .55)),
        # ---- dónde estamos: rótulo de lugar y hora, sin placa
        plano(de("trio", "duo_v"), 62, .5, s=(1.0, 1.05), gfx=[
            {"type": "bl_rotulo", "start": 7, "dur": 50, "nombre": "Sala de grabación", "cargo": "11:40 de la noche, antes de la toma", "lado": "izq", "over_finish": True}]),
        puente(20, forma="disolver", texto="primero"),
        # ---- el dato en su esquina, con la mano tocando las cuerdas
        plano("mano", 68, .5, s=(1.02, 1.08), x=de(-.01, -.30), gfx=[
            {"type": "bl_ficha", "start": 8, "dur": 56, "valor": 440, "sufijo": " Hz", "texto": "el *la* con el que todos afinan", "esquina": de("ad", "bi"), "over_finish": True}]),
        plano("cara", 13, .6, s=(1.02, 1.06), x=de(0, .16)),
        plano("ella", 12, 1.0, s=(1.03, 1.07), x=de(0, -.16)),
        plano("volutas", 12, 1.2, s=(1.02, 1.07), x=de(0, .50)),
        # ---- la foto con su pie
        pieza("tarjeta", 44, toma=toma("sala", 1.6, s=(1.10, 1.14), x=de(0, -.55), luz=.40, luz_inicio=.40, desenfoque=.018), imagen=toma("partitura", .4, s=(1.42, 1.52), x=de(.02, .02), y=0), titulo="La misma *partitura*", pie="Un compás antes, nadie habla.", marco="ninguno", lado="der"),
        puente(22, forma="luz", texto="juntos"),
        # ---- la toma
        plano("perfil", 30, .8, s=(1.0, 1.04), x=de(0, -.30)),
        plano("cuerpo", 13, .6, s=(1.04, 1.08), x=de(0, -.12)),
        plano("sala", 26, .4, s=(1.0, 1.05), x=de(0, -.55)),
        # ---- cierre
        pieza("cierre", 72, texto="Cuando todos|*escuchan*.", lugar=de("der", "abajo-izq"), toma=toma("espalda", .8, s=(1.02, 1.08), x=de(-.03, .28), luz=de(.84, .98))),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": ACABADO, "piel_edl": PIEL, "shots": shots}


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
