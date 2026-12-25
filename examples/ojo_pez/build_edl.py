"""«El miedo dobla la calle»: siete planos dentro de una lente que se abomba cuando la voz lo pide, con el texto en arco
sobre su borde (técnica del reel Dehjq7QqHeo). El texto, las tomas y el montaje son propios.

El dato: Stefanucci, Proffitt, Clore y Parekh, «Skating down a steeper slope: Fear influences the perception of
geographical slant», Perception, 2008. En lo alto de una bajada de 7 grados, unos participantes se pararon en una patineta
y otros en una caja; quienes sintieron miedo en la patineta la juzgaron más empinada.

  python3 ../../kit/material.py .                  # baja y corta las tomas (solo la primera vez)
  python3 build_edl.py --formato 16:9              -> edl_169.json
  python3 build_edl.py --formato 9:16              -> edl_916.json
  python3 build_edl.py                             -> edl.json           (4:3, la proporción del reel)
  python3 build_edl.py --ailab                     -> edl_vertical.json  (9:16 AI Lab School: Montserrat y naranja)
  python3 build_edl.py --ailab --formato 16:9      -> edl_ailab_169.json
  python3 build_edl.py --todos                     -> los cinco

Para tu video cambia los textos (w = palabra, f = cuadro en que entra; K blanca, C clave de color) y las tomas.
"""
import json, os, sys

FPS = 30
K = lambda w, f, **k: dict(w=w, f=f, **k)
C = lambda w, f, **k: dict(w=w, f=f, clave=True, **k)

# luz de cada toma: todas terminan en la misma tarde oscura (el cielo claro baja, el sujeto se queda)
OSCURA = [[0, 0], [30, 24], [70, 80], [120, 138], [190, 200], [255, 236]]         # la toma ya venía en sombra
MEDIA = [[0, 0], [50, 26], [120, 92], [190, 158], [255, 212]]
CLARA = [[0, 0], [60, 28], [130, 88], [200, 140], [255, 178]]           # cielo grande y claro

def edl(formato, ailab=False):
    V, H4 = formato == "9:16", formato == "4:3"
    w, h = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[formato]
    e = lambda a, b, c=None: b if V else (c if (H4 and c is not None) else a)      # (16:9, 9:16[, 4:3])
    cx, cy = .5, e(.54, .47)
    sh = []
    def lente(dur, src, ini, foco, curva, **k):
        # speed 1.25: tomas de 24 cuadros en un video de 30, un cuadro por cuadro, sin repetir ninguno
        base = dict(scene="fe_lente", look="none", estilo="ailab" if ailab else "original", dur=dur, src=f"src/{src}.mp4", speed=1.25,
                    foco=foco, curva=curva, tibio=.35, satura=.92, ambiente=.13, cx=cx, cy=cy, rejilla=.10, asienta=0, textos=[])
        base["in"] = ini
        base.update(k)
        sh.append(base)
    # medidas de la lente (en lados cortos del cuadro)
    TA, TB = e((1.36, .80), (.92, 1.16), (1.12, .84))                     # tarjeta
    DA, DB = e((.98, .80), (.90, 1.06), (.92, .80))                       # disco
    GA, GB = e((1.06, .815), (.88, 1.11), (.98, .815))                      # disco crecido
    PX = e(.088, .088)
    tarjeta = dict(ancho=TA, alto=TB, forma=14, fuerza=.16, vineta=.25, pluma=.010)
    disco = dict(ancho=DA, alto=DB, forma=2.0, fuerza=1.1, vineta=.62, pluma=.035, aro=.95, aro_ang=-58)
    arco = lambda pal, **k: dict(dict(tipo="arco", brillo=.5, lado="arriba", radio=1.045, centro=-90, px=PX, sombra=.35, palabras=pal), **k)

    # 1 · gancho: vienen hacia ti y la lente crece. La frase cruza el corte del cuadro 50
    crece = lambda a, b, n: [[0, a], [n, b, "out"]]
    g = [K("El", -8), K("miedo", -8), C("dobla", 7), K("la", 15), K("calle.", 20)]
    lente(50, "jauria", .05, [.66, .50], OSCURA, **dict(disco, ancho=[[0, DA * .90], [49, DA * 1.0, "lin"]], alto=[[0, DB * .90], [49, DB, "lin"]],
          fuerza=[[0, .9], [49, 1.15, "lin"]]), textos=[arco(g)])
    lente(34, "jauria", 2.55, [.68, .50], OSCURA, **dict(disco, ancho=[[0, DA], [33, GA * .97, "out"]], alto=[[0, DB], [33, GB * .97, "out"]],
          fuerza=[[0, 1.15], [33, 1.5]], ca=[[0, 0], [33, .022]]), textos=[arco([dict(x, f=x["f"] - 50) for x in g])])

    # 2 · el experimento: tarjeta casi plana, texto apilado
    lente(78, "grupo", .05, e([.52, .5], [[[0, .40], [30, .60, "lin"], [58, .72, "out"]], .5]), MEDIA, entrada="glitch", **tarjeta,
          textos=[dict(tipo="apilado", x=e(.19, .13, .14), y=e(.33, .64), px=e(.070, .078), inter=.98, sombra=.75,
                       palabras=[K("A unos", 6, l=0, dx=0), K("los subieron", 14, l=1, dx=.5), K("a una", 26, l=2, dx=0), C("patineta.", 32, l=2, dx=2.75)])])
    lente(62, "bajada", .05, e([.5, .5], [.55, .5]), CLARA, **tarjeta,
          textos=[dict(tipo="linea", x=cx, y=e(.235, .185), px=e(.070, .070), sombra=.75, palabras=[K("Frente a una bajada", 6)]),
                  dict(tipo="linea", x=cx, y=e(.345, .24), px=e(.110, .115), sombra=.75, palabras=[K("de", 20), C("7 grados.", 25)])])

    # 3 · la idea: la misma calle se abomba y se estira mientras la voz dice «más empinada»
    T0, T1 = 44, 64
    lente(134, "bosque", 0, [.50, .5], MEDIA, entrada="glitch",
          ancho=[[0, TA], [T0, TA], [T1, DA], [104, DA * 1.0], [134, DA * .94, "lin"]], alto=[[0, TB], [T0, TB], [T1, DB], [104, DB * 1.02], [134, DB * 1.08, "lin"]],
          forma=[[0, 14], [T0, 14], [T0 + 10, 4, "in"], [T1, 2.0, "out"]], fuerza=[[0, .16], [T0, .16], [T1, 1.1], [134, 1.55]],
          vineta=[[0, .25], [T0, .25], [T1, .62]], pluma=[[0, .010], [T0, .010], [T1, .035]], aro=[[0, 0], [T0 + 8, 0], [T1, .95]], aro_ang=-58,
          ca=[[0, 0], [T1, 0], [134, .024]],
          textos=[dict(tipo="linea", x=cx, y=cy + e(.20, .17), px=e(.066, .064), sombra=.8, sale=T0 + 6, palabras=[K("Quien tuvo", 6), C("miedo", 16)]),
                  arco([K("la", 60), K("vio", 64), C("más", 74), C("empinada.", 80)]),
                  dict(tipo="linea", x=cx, y=e(.972, .845), px=.024, color="#a39c93", brillo=0, tracking=0, palabras=[K("Stefanucci y otros · Perception, 2008", 70)])])

    # 4 · vuelve a ser plana: la calle vacía
    lente(68, "calle", 0, [.55, .6], OSCURA,
          ancho=[[0, DA], [4, DA], [22, TA]], alto=[[0, DB], [4, DB], [22, TB]], forma=[[0, 2.0], [4, 2.0], [12, 4, "in"], [22, 14, "out"]],
          fuerza=[[0, 1.1], [4, 1.1], [22, .10]], vineta=[[0, .62], [22, .25]], pluma=[[0, .035], [22, .010]], aro=[[0, .95], [12, 0]], aro_ang=-58,
          textos=[dict(tipo="linea", x=cx, y=cy + e(.10, .06), px=e(.080, .074), sombra=.8, palabras=[K("La calle era", 5), C("la misma.", 18)])])

    # 5 · tres golpes dentro de la misma lente; el arco no se mueve
    f5 = [K("El", 0), K("miedo", 3), K("cambia", 9), K("lo", 16), K("que", 19), C("ves.", 25)]
    D5 = e(DA, .84), e(DB, .98)                                      # en vertical, aire a los lados de la frase larga
    T5 = [(22, "curva", .55, [.62, .5], CLARA), (16, "espalda", .10, [.50, .5], MEDIA), (38, "ultimo", .10, [.62, .5], OSCURA)]
    n = 0; tot = sum(x[0] for x in T5)
    lin = lambda a, b, m: round(a + (b - a) * m / tot, 4)
    for d, s, ini, fo, cu in T5:
        lente(d, s, ini, fo, cu, **dict(disco, ancho=[[0, lin(D5[0], GA, n)], [d, lin(D5[0], GA, n + d), "lin"]], alto=[[0, lin(D5[1], GB, n)], [d, lin(D5[1], GB, n + d), "lin"]],
              fuerza=[[0, lin(1.0, 1.6, n)], [d, lin(1.0, 1.6, n + d), "lin"]], ca=[[0, lin(0, .028, n)], [d, lin(0, .028, n + d), "lin"]], entrada="glitch" if n == 0 else None),
              textos=[arco([dict(x, f=x["f"] - n) for x in f5], px=e(PX, .072))])
        n += d

    # 6 · cierre: la pregunta arriba, la salida abajo, y la lente se cierra como un ojo
    Z = 116
    lente(128, "abierto", .10, e([.60, .55], [.60, .55]), CLARA,
          **dict(disco, ancho=[[0, DA], [Z, DA * 1.05, "lin"], [127, .02, "in"]], alto=[[0, DB], [Z - 4, DB * 1.05, "lin"], [125, .012, "in"]],
                 fuerza=[[0, 1.2], [Z, .9, "lin"]], aro=[[0, .95], [Z, .95], [127, 0]], asienta=10),
          textos=[arco([K("¿Se", 4), K("ve", 8), C("imposible?", 13)], sale=Z),
                  dict(tipo="linea", x=cx, y=cy - e(.155, .085), px=e(.076, .074), sombra=.9, sale=Z,
                       palabras=[K("Míralo", 44), K("otra vez.", 52)])])
    return {"w": w, "h": h, "fps": FPS, "finish": {"vignette": 0, "grain": .016, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": sh}

NOMBRE = {("4:3", 0): "edl", ("16:9", 0): "edl_169", ("9:16", 0): "edl_916", ("9:16", 1): "edl_vertical", ("16:9", 1): "edl_ailab_169"}

if __name__ == "__main__":
    a = sys.argv[1:]
    ail = "--ailab" in a or "--vertical" in a
    fm = a[a.index("--formato") + 1] if "--formato" in a else ("9:16" if ail else "4:3")
    pedidos = list(NOMBRE) if "--todos" in a else [(fm, int(ail))]
    for q in pedidos:
        if q not in NOMBRE:
            raise SystemExit("--formato 4:3 | 16:9 | 9:16  (con --ailab: 9:16 | 16:9)")
        d = edl(q[0], bool(q[1]))
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), NOMBRE[q] + ".json")
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(NOMBRE[q] + ".json", sum(x["dur"] for x in d["shots"]), "cuadros")
