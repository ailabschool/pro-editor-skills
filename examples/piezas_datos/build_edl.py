"""«Primero se va el agua»: los números de una seta en el sartén. Cifra, comparación, barras y línea de tiempo con una sola piel. 24 fps.

    python3 build_edl.py                     # escribe edl.json / edl_169.json, edl_916.json y los dos catálogos
    python3 build_edl.py --formato 9:16      # solo ese formato
    python3 ../../kit/material.py .          # antes: baja y corta las tomas (una vez)

Cada cifra entra encima de la toma de lo que cuenta: la imagen se ve nítida unos cuadros, sale de foco y le cede el cuadro al número.
Las fuentes de cada dato están en CREDITS.md.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

# un solo revelado para toda la cocina: sombras café, papel en las luces. La tabla azul era lo más vivo del cuadro: se apaga solo ese color
COCINA = {"stops": [[0, "#050302"], [.24, "#20150e"], [.52, "#84644a"], [.8, "#dcc09b"], [1, "#fdf4e4"]], "gamma": .88, "mix": .54}
AZUL = {"tono": "azul", "cuanto": .5}
ACABADO = {"grain": .032, "vignette": .34, "bloom": .22, "soft": .35, "ca": .001, "cap": .98, "contrast": 1.16, "pivot": 92, "saturation": 1.0}
PIEL = {"como": "zoom-infinito-mosaico", "acento": "#e8b35c", "enfasis": {"tipo": "color", "color": "#ffe3b0", "fuente": "InstrumentSerif-Italic", "escala": 1.12, "tracking": -.02},
        "color_dato": "#e8b35c", "finish": ACABADO}


def edl(formato="16:9"):
    V = formato == "9:16"
    W, H = (1080, 1920) if V else (1920, 1080)
    de = lambda h, v: v if V else h                            # cada formato lleva su encuadre, su lugar y su medida

    def toma(clip, en, s=(1.0, 1.05), x=0, y=0, **k):
        """x, y: a dónde se recorre la imagen (fracción del cuadro). En vertical, x elige qué franja de la toma apaisada se ve."""
        c = lambda q: list(q) if isinstance(q, (list, tuple)) else [q, q]
        return {"src": f"src/{clip}.mp4", "in": en, "look": COCINA, "apaga": AZUL, "cam": {"s": list(s), "x": c(x), "y": c(y)}, **k}
    def plano(clip, dur, en, **k):
        d = toma(clip, en, **k); d.pop("apaga")
        return dict(d, dur=dur, post=[dict(AZUL, type="bl_apaga", pre=True)])
    pieza = lambda z, dur, **k: dict(scene="bl_" + z, dur=dur, clean=True, acabado=True, **k)      # la piel va una vez, en "piel_edl"

    shots = [
        # ---- gancho: el sartén y la pregunta desde el primer cuadro; luego, de dónde salió
        pieza("pregunta", 58, texto="¿por qué no|*se doran*?", espera=0, lugar=de("abajo-izq", "abajo-izq"), toma=toma("sarten_setas", 2.6, s=(1.50, 1.38), x=de(.08, .26), y=.02, luz=.78, desde=6)),
        plano("corte_setas", 12, 1.5, s=(1.12, 1.18), x=de(-.03, .10), y=-.05),
        plano("vierte_setas", 14, .9, s=(1.10, 1.16), x=de(.05, .62)),
        plano("sarten_setas", 9, 6.2, s=(1.02, 1.06), x=de(0, .16)),
        # ---- la cifra
        pieza("dato", 68, valor=89, sufijo=" %", texto="de una seta cruda|es *agua*", forma="pila", lugar=de("izq", "arriba-izq"), fuente="USDA, FoodData Central",
              toma=toma("corte_setas", 2.9, s=(1.04, 1.10), x=de(-.05, .06), luz=.66)),
        plano("mantequilla", 9, 1.0, s=(1.30, 1.36), x=de(.0, .10)),
        plano("estufa", 10, .6, s=(1.06, 1.10), x=de(0, -.62)),
        plano("sarten_setas", 9, 8.6, s=(1.9, 1.98), x=de(.16, .42), y=.04),
        # ---- frente a frente: las dos tomas
        pieza("comparacion", 82, a=dict(valor=100, sufijo=" °C", texto="el agua hierve: se *cuecen*", toma=toma("sarten_setas", .6, s=(1.15, 1.22), x=.02)),
              b=dict(valor=140, sufijo=" °C", texto="ya sin agua: se *doran*", toma=toma("dorado", 1.2, s=(1.18, 1.26), x=0)), cuando=.34),
        # ---- cuatro ingredientes, cuatro cortes
        pieza("barras", 90, titulo="cuánta *agua* llevan", de=100, fuente="USDA, FoodData Central", golpes=[7, 25, 42, 59], lugar=de("abajo-izq", "abajo-izq"), ancho=.50, items=[
            dict(texto="Lechuga orejona", valor=95, sufijo=" %", toma=toma("lechuga", .5, s=(1.05, 1.10), x=de(-.06, .22), luz=.62)),
            dict(texto="Cebolla", valor=89, sufijo=" %", toma=toma("cebolla", 1.0, s=(1.34, 1.40), x=de(-.13, -.46), y=-.16, luz=.68)),
            dict(texto="Seta", valor=89, sufijo=" %", clave=True, toma=toma("corte_setas", 4.4, s=(1.20, 1.26), x=de(-.05, .05), luz=.62)),
            dict(texto="Ajo", valor=59, sufijo=" %", toma=toma("ajo", 1.2, s=(1.05, 1.10), x=de(-.05, -.25), luz=.62))]),
        # ---- quién lo explicó
        pieza("linea", 96, golpes=[4, 35, 66], altura=.66, hitos=[
            dict(cuando="1912", texto="Maillard describe *por qué* algo se dora", toma=toma("hogaza", .8, s=(1.08, 1.14), x=de(-.04, -.10), luz=.64)),
            dict(cuando="1953", texto="Hodge ordena la reacción, paso por paso", toma=toma("dorado", 6.2, s=(1.10, 1.16), x=de(0, .05), luz=.64)),
            dict(cuando="hoy", texto="tú, frente al *sartén*", toma=toma("estufa", 2.4, s=(1.04, 1.09), x=de(0, -.62), luz=.70))]),
        # ---- cierre
        plano("dorado", 12, 1.7, s=(1.30, 1.38), x=de(0, -.12)),
        pieza("cierre", 56, texto="primero se va el agua.|luego llega el *sabor*.", toma=toma("sarten_setas", 9.0, s=(1.10, 1.02), x=de(.02, .16), luz=.62), lugar=de("centro", "centro")),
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
