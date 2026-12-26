"""Ejemplo «monocromo con un acento» (24 fps, 16:9 y 9:16): «Otra vez». Un jugador, una cancha y un balón que se enciende.

  python3 build_edl.py                                   -> edl.json (16:9) y edl_916.json (9:16)
  python3 ../../kit/material.py .                        -> baja los clips de Mixkit y calcula los mates
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8 --escala 0.4

Todo es negro o blanco puros; lo único con color es el balón. La cancha, el polvo y el macro del cuero se dibujan por código.
`v(h, v)` = valor en 16:9 y en 9:16.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))

# balón en la toma aérea: [segundo, x, y, radio] en fracción de la toma
AEREO = [[t, round(x / 640, 4), round(y / 360, 4), .0145] for t, x, y in (
    (.10, 313, 231), (.35, 315, 235), (.60, 319, 229), (.85, 320, 215), (1.10, 335, 203), (1.35, 362, 177), (1.60, 406, 141),
    (1.85, 435, 114), (2.10, 463, 82), (2.35, 486, 48), (2.60, 496, 25))]

# cámaras sobre la cancha: posición y punto de mira en metros
PISO = {
    "circulo": dict(de=[1.1, .55, -3.4], mira=[-.5, 0, 0], fov=56, gira=-6),
    "grano": dict(de=[.10, .20, -2.35], mira=[.3, 0, -1.3], fov=52, gira=12),
    "disco": dict(de=[0, 8.2, -.2], mira=[0, 0, 0], fov=68, forma="disco", radio=5.2),
    "rampa": dict(de=[3.2, 1.1, -5.5], mira=[0, 2.2, 10], fov=70, forma="rampa", sube_en=1.5, curva=6.5),
    "cruce": dict(de=[2.9, .34, 6.6], mira=[2.2, 0, 8.6], fov=62, gira=9),
    "banda": dict(de=[7.9, .30, -3.6], mira=[6.9, 0, 0], fov=60, gira=-7),
    "lazo": dict(de=[-5, 1.6, -7], mira=[1, 2.4, 9], fov=74, forma="rampa", sube_en=-1, curva=8, gira=-12),
    "zona": dict(de=[-1.6, 1.3, 5.2], mira=[.3, 0, 10.2], fov=60, gira=-5),
    "pared": dict(de=[0, 2.0, 1.0], mira=[0, 7.4, 13], fov=64, forma="rampa", sube_en=3.0, curva=6.0, gira=10),
}


def montar(V):
    v = lambda a, b: b if V else a
    s = []

    def pon(scene, dur, **k):
        s.append(dict({"scene": scene, "dur": dur, "look": "none"}, **k))

    def fig(clip, dur, **k):
        if clip == "dribla":
            k["apaga"] = [[.79, .885, 46]]                             # la calceta trae un logotipo: esa franja se queda negra
            k.update(liso=.10, letras=[0, 0, 1, 1], rueda=5)             # y el balón, letras: se alisa y se le dibujan costuras que ruedan
        pon("mo_figura", dur, src="src/%s.mp4" % clip, mate="src/%s_mate.mp4" % clip, **k)

    # 1 · macro del cuero, sin color; negativo de 2 cuadros
    pon("mo_cuero", 11, luz=200, giro=60, empuje=.10, accent=["none"] * 9 + ["invert"] * 2)
    # 2 · ráfaga de cancha: 3 cuadros por vista, el primero nítido y dos con empuje
    for n, (c, raya) in enumerate((("circulo", None), ("grano", .86), ("disco", None), ("rampa", .12), ("cruce", None), ("banda", .93), ("lazo", None), ("zona", .07), ("pared", None))):
        k = {"raya": raya} if raya else {}
        pon("mo_cancha", 3, cancha=PISO[c], empuje=.46, borroso=.15, **k)
    # 3 · el polvo arma al jugador; llega en rojo pleno y se apaga a negro
    alto = v([1.02, 1.06], [.66, .69])
    lugar = dict(foco=[.545, .5], en=v([.44, .505], [.52, .48]))
    pon("mo_puntos", 14, src="src/dribla.mp4", mate="src/dribla_mate.mp4", **{"in": .45}, rojo=1.0, alto=alto, **lugar)
    fig("dribla", 48, **{"in": .45}, speed=1.0, fondo="blanco", alto=alto, **lugar, tinta=[[0, 1], [3, .9], [11, 0]],
        rojo=[[32, 0], [35, 1]], recuadro=[8, 42], recuadro_inv=[27, 31])
    # 4 · se deshace; en negro solo queda el balón
    pon("mo_puntos", 6, src="src/dribla.mp4", mate="src/dribla_mate.mp4", **{"in": 2.5}, fondo="negro", sale=True, rojo=1.0, alto=alto, **lugar)
    cerca = dict(alto=v([1.36, 1.41], [.86, .90]), foco=[.53, v(.62, .66)], en=v([.56, .52], [.50, .47]))
    fig("dribla", 21, **{"in": 4.35}, fondo="negro", persona=0, rojo=1, **cerca, recuadro=[5, 17])
    # 5 · se enciende todo: el mismo balón y el cuerpo; saltos dentro del plano
    fig("dribla", 33, trozos=[[5.23, 7], [1.0, 5], [4.6, 5], [.62, 5], [2.1, 6], [4.35, 5]], fondo="blanco", rojo=1, **cerca)
    # 6 · golpes en rojo
    pon("mo_cuero", 3, rojo=1.0, luz=150, costura=[.40, -22], semilla=1)
    fig("cruza", 3, **{"in": .05}, fondo="negro", tinta=1, alto=v([1.5, 1.55], [1.0, 1.04]), foco=[.62, .62], en=[.5, .52])
    pon("mo_cuero", 2, luz=120, costura=[.52, 40], semilla=2, poro=70, accent=["invert", "invert"])
    # 7 · la mano al aro: lugar real casi negro, balón que alumbra
    fig("aro", 24, trozos=[[1.28, 24, 1.15]], fondo="toma", lugar=.9, barrido=.20, rojo=1, halo=.85, liso=.055, letras=[.36, 0, 1, .36], niveles=[.08, .72, 1.1, .5],
        alto=v([1.22, 1.42], [1.30, 1.46]), foco=v([.40, .42], [.40, .42]), en=[.5, .47], tiembla=5, **v({}, {"mueve_x": [[0, .42], [15, -.10], [23, -.68]]}))
    pon("mo_cuero", 3, rojo=1.0, luz=210, costura=[.58, 62], semilla=3, poro=80)
    fig("alza", 4, **{"in": .35}, fondo="blanco", rojo=0, alto=v([1.35, 1.40], [1.0, 1.03]), foco=[.50, .60], en=v([.5, .52], [.5, .63]), accent=["invert"] * 4)
    # 8 · el salto, entero y chico, sobre la cancha que se vuelve pared
    salto = dict(niveles=[.10, .95, 1.35, .6], alto=v([1.22, 1.26], [.80, .83]), foco=[.375, .60], en=v([.36, .56], [.45, .50]))
    pon("mo_puntos", 7, src="src/salto.mp4", mate="src/salto_mate.mp4", **{"in": 1.25}, **salto)
    pared = dict(piso=1.0, de=[0, 1.5, -9.0], mira=[v(-2.6, -.4), 2.6, 4], fov=v(58, 50), forma="rampa", sube_en=0, curva=6.4, gira=v(7, 5))
    fig("salto", 17, **{"in": 1.25}, fondo={"cancha": pared}, rojo=1, **salto)
    fig("salto", 8, **{"in": 1.95}, fondo="blanco", rojo=1, niveles=[.08, 1.15, 1.35, .5], alto=v([2.7, 2.78], [1.9, 1.95]), foco=[.375, .44], en=v([.56, .50], [.50, .47]))
    fig("salto", 17, **{"in": 2.25}, fondo={"cancha": pared}, rojo=1, **salto)
    fig("salto", 9, **{"in": 2.95}, fondo={"cancha": pared, "vacio": "negro"}, rojo=1, halo=.5, tin={"type": "mo_latigo", "frames": 3}, **salto)
    fig("salto", 4, **{"in": 3.35}, fondo={"cancha": pared}, rojo=0, **salto, accent=["invert"] * 4)
    # 9 · compás abierto sobre el disco
    fig("cruza", 34, trozos=[[.0, 15, .5], [.95, 19, .45]], fondo={"cancha": dict(piso=.9, de=[v(-1.6, 0), 2.6, -8.6], mira=[v(-1.6, 0), 1.5, 0], fov=v(50, 58), forma="disco", radio=6.2, centro=[0, 0], gira=v(5, 4))},
        rojo=1, alto=v([1.06, 1.12], [.80, .84]), foco=[.62, .62], en=v([.64, .56], [.50, .50]), tin={"type": "mo_latigo", "frames": 3, "dir": -1})
    # 10 · desde arriba: sombras largas y el balón que se escapa
    cen = dict(de=[v(1.2, .2), 15.5, -.2], mira=[v(1.2, .2), 0, 0], fov=v(52, 40), forma="disco", radio=v(12, 9), gira=v(24, 70))
    pon("mo_cenital", 40, src="src/aerea.mp4", placa="src/aerea_vacia.mp4", trozos=[[.55, 17, 1.0], [1.62, 23, .8]], fondo={"cancha": dict(cen, piso=1.7)}, balon=AEREO,
        recuadro=[8, 40], alto=v([1.25, 1.32], [.72, .77]), foco=[.60, .40], en=v([.52, .52], [.50, .48]), gira=v(0, 62), gira_mas=v(4, 5), tin={"type": "mo_latigo", "frames": 3, "eje": "y"})
    # 11 · retrato: luz de un lado, el balón abajo; dos palabras y la imagen se corre
    fig("retrato", 56, pesos=[.55, .25, .20], **{"in": .5}, speed=.8, fondo="estudio", rojo=1, niveles=[.04, .37, .95, .8], luz=v([.42, .38, 1.35], [.42, .44, 1.4]), halo=.25, liso=.03, funde=[[.565, .668, .045, .055]],
        alto=v([1.06, 1.16], [.94, 1.0]), foco=[.45, .52], en=v([.50, .56], [.55, .565]), estira=10, estira_hasta=v(.50, .44), tin={"type": "mo_latigo", "frames": 3},
        accent=["none"] * 20 + ["invert"] * 3,
        gfx=[{"type": "mo_frase", "t": v("OTRA VEZ", "OTRA\nVEZ"), "start": 20, "dur": 26, "x": .5, "y": v(.62, .645), "size": v(.40, .32), "tinta": "#e2231a", "fuente": "LibreCaslonText-var",
              "entra": 1, "sombra": 0, "tracking": -.02}])

    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0, "grain": .035, "bloom": .05, "soft": .1, "ca": .0006, "cap": 1.0, "scanlines": 0}, "shots": s}


for nombre, V in (("edl.json", False), ("edl_916.json", True)):
    e = montar(V)
    json.dump(e, open(os.path.join(HERE, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(x["dur"] for x in e["shots"])
    print(nombre, len(e["shots"]), "planos,", n, "cuadros =", round(n / 24, 1), "s")
