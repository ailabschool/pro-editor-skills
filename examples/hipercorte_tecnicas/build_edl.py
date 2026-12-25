#!/usr/bin/env python3
"""«33 horas» — seis fragmentos de un mismo documental de hipercorte, uno por técnica.

  python3 build_edl.py                                  -> los doce EDL (seis piezas en 16:9 y 9:16)
  python3 build_edl.py --cual camara --formato 9:16     -> solo edl_camara_916.json

La historia es real: el 27 de diciembre de 2023 la boya 46006 de NOAA midió olas de 12.34 m en medio del Pacífico; 33 horas después
esa marejada pasó por la boya 46232, frente a la frontera de Tijuana y San Diego. Los datos, la carta y el satélite son de NOAA; las
tomas de mar y de surfistas son ilustrativas (ver CREDITS.md).

Para usar tu contenido: cambia src, textos e "ini"; deja duraciones, curvas y tamaños, que salen del reel medido."""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ARG = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
V = lambda n: f"src/{n}.mp4"
J = lambda n: f"src/{n}.jpg"

# ------------------------------------------------------------------ color: un tinte por plano, el mismo acabado para todos
PETROLEO = {"stops": [[0, "#010408"], [.25, "#07242f"], [.52, "#22647b"], [.78, "#8fb4ae"], [1, "#efe5cc"]], "mix": .86}
TINTA = {"stops": [[0, "#000207"], [.32, "#061a30"], [.66, "#245a80"], [.88, "#8fb0bd"], [1, "#dfe8e4"]], "mix": .92}
COBRE = {"stops": [[0, "#060303"], [.28, "#3a170f"], [.58, "#a0512c"], [.82, "#e0a47a"], [1, "#f6e1cc"]], "mix": .88}
HUESO = {"stops": [[0, "#08090a"], [.35, "#45453f"], [.7, "#aea58f"], [1, "#efe7d4"]], "mix": .88}
FOSFORO = {"stops": [[0, "#010504"], [.36, "#0a2f2e"], [.7, "#4d8f83"], [1, "#dcebd9"]], "mix": .97}
GRANATE = {"stops": [[0, "#12040a"], [.3, "#5a1224"], [.6, "#bf642b"], [.85, "#efc079"], [1, "#fbe9bd"]], "mix": .95}
PIEL = {"stops": [[0, "#020407"], [.36, "#17262f"], [.72, "#8c9790"], [1, "#f2e9d6"]], "mix": .46}
CARTA = {"stops": [[0, "#010508"], [.3, "#082029"], [.6, "#1d4c5a"], [.86, "#4f8186"], [1, "#7fa79f"]], "mix": .94}
HOJA = {"stops": [[0, "#04090c"], [.3, "#182b32"], [.62, "#565f58"], [.88, "#918c78"], [1, "#a8a188"]], "mix": .95}
AMBAR = "#ffb057"

# ------------------------------------------------------------------ datos reales (ver CREDITS.md)
RUTA = [[.192, .2651], [.2406, .2902], [.2887, .3161], [.3361, .3428], [.383, .3702], [.4292, .3983], [.4748, .4271], [.5198, .4565], [.5642, .4864],
        [.608, .517], [.6512, .548], [.6938, .5795], [.7358, .6115], [.7773, .6439], [.8181, .6767], [.8585, .7098], [.8982, .7433]]   # círculo máximo 46006 -> 46232


class Pieza:
    def __init__(self, vert):
        self.v, self.S, self.C, self.G = vert, [], [], []

    def hv(self, h, v):
        return v if self.v else h

    def at(self):
        return sum(s["dur"] for s in self.S)

    def shot(self, **k):
        if "ini" in k:
            k["in"] = k.pop("ini")
        if not k.get("clean") and k.pop("lente", True):
            antes = [z for z in k.get("post", []) if z["type"] in ("ht_franjas", "ht_sombra", "ht_apoyo")]      # la óptica va encima de tintas y sombras
            k["post"] = antes + [{"type": "ht_lente", "pre": True}] + [z for z in k.get("post", []) if z not in antes]
        self.S.append(k)
        return self.at() - k["dur"]

    def cap(self, f, palabras, pasos=(), **k):
        t = f
        for n, w in enumerate(palabras):
            if n:
                t += pasos[n - 1]
            d = {"f": t, "w": w}
            if n == 0:
                d["new"] = True
                d.update(k)
            self.C.append(d)

    def calla(self, f):
        self.C.append({"f": f, "clear": True})

    def edl(self):
        hv = self.hv
        return {"w": hv(1920, 1080), "h": hv(1080, 1920), "fps": 24,
                "finish": {"vignette": .44, "grain": .04, "bloom": .2, "soft": .45, "ca": .0022, "cap": .92, "contrast": 1.12, "saturation": 1.02},
                "caption_style": {"size": hv(.0625, .0355), "weight": "Inter-Medium", "color": "#ffffff", "tracking": -.035, "shadow": 0,
                                  "x": .5, "y": hv(.505, .5), "max_w": hv(.9, .84)},
                "shots": self.S, "captions": self.C, "gfx": self.G}


def quieta(s0, s1, x=0, y=0, **k):
    """El video real casi no se mueve: 1.00 -> 1.03."""
    return {"s": [s0, s1], "x": [x, x], "y": [y, y], **k}


# ================================================================== 1. cámara virtual y tarjetas
def camara(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    # la carta, a ras de papel: llega rápido, asienta sobre el punto y sigue derivando
    a = shot(scene="ht_documento", src=J("carta_boya"), dur=42, look_doc=CARTA,
             claves=[{"f": 0, "c": [.27, .74], "a": hv(.30, .22), "rx": hv(56, 44), "ry": -9, "rz": -17, "en": hv([.04, -.10], [0, -.06])},
                     {"f": 16, "c": [.5, .5], "a": hv(.43, .30), "rx": hv(54, 42), "ry": -3, "rz": -11, "en": hv([-.02, -.13], [-.04, -.075]), "ease": "inout"},
                     {"f": 42, "c": [.503, .498], "a": hv(.36, .25), "rx": hv(49, 38), "ry": 2, "rz": -6, "en": hv([0, -.15], [-.02, -.085]), "ease": "linear"}],
             pulsos=[{"p": [.5001, .5005], "f": 13}], luz={"r": .74, "min": .03, "en": [0, hv(-.06, -.04)]}, desenfoque=44,
             post=[{"type": "ht_apoyo", "pre": True, "y": hv(.505, .5), "w": hv(.36, .8), "h": hv(.24, .12), "luz": .55}],
             notas=[{"p": [.5001, .5005], "f": 18, "t": ["BOYA 46006", "40.76 N  137.38 O"], "d": hv([.12, -.10], [.10, -.13])}])
    cap(a + 1, ["27 de", "diciembre"], [6])
    cap(a + 21, ["aquí"])
    # látigo a la hoja de datos: gira, baja por los renglones
    a = shot(scene="ht_documento", src=J("boya"), dur=20, look_doc=HOJA,
             claves=[{"f": 0, "c": [.05, .18], "a": hv(.62, .5), "rx": hv(46, 36), "ry": -40, "rz": 16},
                     {"f": 7, "c": [.33, .30], "a": hv(.44, .34), "rx": hv(46, 36), "ry": -14, "rz": -7, "en": [0, hv(-.20, -.15)], "ease": "out"},
                     {"f": 20, "c": [.32, .40], "a": hv(.40, .30), "rx": hv(44, 34), "ry": -9, "rz": -6, "en": [0, hv(-.22, -.16)], "ease": "linear"}],
             luz={"r": .72, "min": .03, "en": [0, hv(-.16, -.12)]}, desenfoque=70)
    cap(a, ["una boya", "midió"], [9])
    # salto de escala: el renglón
    a = shot(scene="ht_documento", src=J("boya"), dur=20, look_doc=HOJA,
             claves=[{"f": 0, "c": [.285, .600], "a": hv(.235, .16), "rx": 38, "ry": -6, "rz": -5},
                     {"f": 20, "c": [.313, .5955], "a": hv(.150, .105), "rx": 30, "ry": 0, "rz": -3, "ease": "in"}],
             resalta={"caja": [.055, .5835, .47, .6065], "f": 1, "resto": .26}, luz={"r": .8, "min": .04}, desenfoque=60)
    P.calla(a)
    # lo que decía el renglón
    a = shot(src=V("muralla"), dur=24, ini=2.0, look=PETROLEO, accent=["white", "invert"], cam=quieta(1.02, 1.05, hv(-.01, -.12)))
    cap(a + 1, ["doce", "metros"], [7])
    # tarjetas en el espacio: entran giradas, asientan y la cámara empuja a la tormenta
    a = shot(scene="ht_tarjetas", dur=38, fondo={"src": V("negra"), "in": .5, "look": TINTA, "luz": .42, "px": 34},
             tarjetas=[{"src": V("fuerte"), "in": .3, "look": PETROLEO, "p": hv([-.36, -.17, 1.10], [-.20, -.60, 1.10]), "w": hv(.58, .92), "r": [0, 9, -3]},
                       {"src": V("gorro"), "in": .5, "look": PIEL, "p": hv([.40, .23, 1.30], [.20, .62, 1.22]), "w": hv(.58, .92), "r": [0, -11, 2], "foco": [.45, .5], "zoom": 1.12},
                       {"src": V("tormenta"), "look": FOSFORO, "p": hv([.09, -.02, 1.0], [.03, .0, 1.0]), "w": hv(.50, .86), "r": [0, -4, 0]}],
             claves=[{"f": 0, "p": hv([-.24, .12, -.34], [-.12, .24, -.30]), "rz": -14, "z": 1.40},
                     {"f": 9, "p": [0, 0, 0], "rz": -6, "z": 1.12, "ease": "out"},
                     {"f": 19, "p": [.012, -.003, .03], "rz": -5.4, "z": 1.02, "ease": "linear"},
                     {"f": 38, "p": hv([.09, -.02, .485], [.03, 0, .52]), "rz": 0, "z": .52, "ease": "inout"}])
    cap(a + 1, ["y no", "había", "nadie"], [5, 6])
    a = shot(src=V("tormenta"), dur=16, ini=38 / 24, look=FOSFORO, cam=quieta(1.04, 1.09))
    cap(a, ["para", "verlo"], [5])
    # la ruta: la cámara persigue la luz por el círculo máximo hasta la frontera
    a = shot(scene="ht_documento", src=J("carta_ruta"), dur=54, look_doc=CARTA,
             claves=[{"f": 0, "c": [.17, .27], "a": hv(.34, .24), "rx": hv(52, 40), "ry": 12, "rz": 20, "en": [0, hv(-.10, -.06)]},
                     {"f": 30, "c": [.52, .46], "a": hv(.42, .28), "rx": hv(56, 44), "ry": 6, "rz": 24, "en": [0, hv(-.13, -.08)], "ease": "inout"},
                     {"f": 46, "c": [.86, .71], "a": hv(.24, .17), "rx": hv(46, 36), "ry": 0, "rz": 12, "en": [0, hv(-.10, -.06)], "ease": "inout"},
                     {"f": 54, "c": [.899, .742], "a": hv(.035, .026), "rx": 30, "ry": 0, "rz": 0, "en": [0, 0], "ease": "in"}],
             ruta={"p": RUTA, "f": [2, 47], "color": AMBAR, "grosor": 5, "ease": "inout"}, pulsos=[{"p": RUTA[0], "f": 0, "r": .02}, {"p": RUTA[-1], "f": 45, "r": .03}],
             luz={"r": .85, "min": .03}, desenfoque=44)
    cap(a + 2, ["Pero", "la ola"], [6])
    cap(a + 24, ["ya", "venía"], [6])
    P.calla(a + 48)
    shot(src="black", dur=2, color="#010306")
    # ventana que se llena por losetas en orden de lectura: el documental encuentra a su personaje
    a = shot(src=V("rostro"), dur=26, ini=.5, look=PIEL, cam=quieta(1.0, 1.03, hv(-.12, -.05)),
             window=hv({"ar": 1.333, "h": .84, "grid": [4, 3], "feather": 0}, {"ar": .8, "h": .6, "grid": [3, 4]}),
             tin={"type": "tiles", "mode": "read", "frames": 10, "cols": hv(4, 3), "rows": hv(3, 4)})
    cap(a + 1, ["33 horas", "después"], [9])
    # pantalla partida: él se cierra el traje, ella se levanta
    a = shot(split=[{"src": V("cierre"), "in": 1.6, "look": PIEL, "cam": quieta(1.0, 1.03, hv(-.04, 0))},
                    {"src": V("muralla"), "in": 3.0, "look": PETROLEO, "cam": quieta(1.15, 1.2, hv(-.35, -.1))}], gap=.0025, dur=20)
    cap(a, ["alguien"])
    # tarjeta con esquinas: el plano se encoge y dentro cambia el contenido
    a = shot(scene="ht_encoge", dur=24, ancho=hv(.5, .8), ar=hv(1.6, .95), desde=1,
             tomas=[{"src": V("cera"), "in": .6, "look": PIEL, "foco": hv([.5, .5], [.52, .5])}, {"src": V("cera_macro"), "in": .5, "look": PIEL, "f": 13}, {"src": V("traje"), "in": 1.0, "look": PIEL, "foco": [.42, .4], "f": 18}])
    cap(a + 1, ["la estaba"])
    a = shot(src=V("camina"), dur=26, ini=1.9, look=PIEL, cam=quieta(1.0, 1.03, hv(0, -.33)))
    cap(a, ["esperando"])
    return P.edl()


# la toma del tubo tiene plantas abajo: se bajan de luz, sin llegar a negro
SOMBRA = [{"type": "ht_sombra", "pre": True, "y": 1.0, "suave": .22, "min": .4}]


# ================================================================== 2. look duotono por plano
def horizonte(y, s, en=.40):
    """Encuadre que pone el horizonte de la toma (y, fracción de su alto) siempre a la misma altura del cuadro."""
    return {"s": [s, s * 1.012], "x": [0, 0], "y": [round(en - (.5 + (y - .5) * s), 4)] * 2}


def duotono(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    # una sola ola partida en franjas de tiempo: cada franja lleva la tinta de su hora. Al final, las cinco de la mañana llenan el cuadro
    a = shot(src=V("tubo"), dur=36, ini=1.4, look="none", cam={"s": [hv(1.5, 1.42)] * 2, "x": [hv(0, -.10)] * 2, "y": [hv(.10, .125)] * 2},
             post=[{"type": "ht_franjas", "pre": True, "looks": [TINTA, COBRE, PETROLEO, HUESO, FOSFORO], "luces": [1.25, 1.0, 1.0, .92, 1.0],
                    "claves": [{"f": 0, "w": [1, 1, 1, 1, 1]}, {"f": 12, "w": [1.25, 1, 1, .95, .8]}, {"f": 25, "w": [1.6, 1, .95, .85, .6]}, {"f": 34, "w": [1, 0, 0, 0, 0], "ease": "in"}]},
                   {"type": "ht_sombra", "pre": True, "y": 1.0, "suave": .22, "min": .4}])
    cap(a, ["El mar", "no tiene", "color"], [10, 8])
    a = shot(src=V("noche"), dur=15, ini=.4, look=TINTA, cam=horizonte(.37, 1.09), fx={"gain": [1.9, 2.5]})
    cap(a, ["a las", "cinco,"], [4])
    a = shot(src=V("negra"), dur=12, ini=1.0, look=TINTA, cam=quieta(1.0, 1.03))
    cap(a, ["tinta"])
    a = shot(src=V("roca"), dur=15, ini=1.0, look=COBRE, cam={**horizonte(.525, 1.3), "x": [hv(-.02, -.575)] * 2}, fx={"inv_head": 1})
    cap(a, ["a las", "seis,"], [4])
    a = shot(src=V("sol"), dur=12, ini=1.0, look=COBRE, cam=horizonte(.47, 1.2), fx={"blowout": 2})
    cap(a, ["cobre"])
    a = shot(src=V("muralla"), dur=14, ini=3.2, look=PETROLEO, cam=horizonte(.32, 1.27))
    cap(a, ["a las", "nueve,"], [4])
    a = shot(src=V("ola_c"), dur=12, ini=2.0, look=PETROLEO, cam=quieta(1.36, 1.39, hv(-.02, -.065), -.03), fx={"gain": .84})
    cap(a, ["petróleo"])
    # la hora más clara: única vez que el texto pasa a negro
    claro = dict(type="title", size=hv(.0625, .0355), weight="Inter-Medium", tracking=-.035, color="#15120d", y=hv(.505, .5), over_finish=True)
    a = shot(src=V("ola_a"), dur=13, ini=4.0, look=HUESO, cam=quieta(hv(1.4, 1.2), hv(1.43, 1.23), hv(-.158, .114), hv(0, .06)), tin={"type": "tiles", "mode": "swap", "frames": 3})
    P.calla(a)
    P.G.append({**claro, "text": "al mediodía,", "start": a, "dur": 13, "y": hv(.505, .335)})
    a = shot(src=V("rema"), dur=12, ini=.4, look=HUESO, cam=quieta(hv(1.3, 1.25), hv(1.33, 1.28), hv(.058, .178)))
    P.G.append({**claro, "text": "hueso", "start": a, "dur": 12})
    a = shot(src=V("fuerte"), dur=13, ini=.6, look=FOSFORO, cam=quieta(1.05, 1.08), fx={"inv_head": 1})
    cap(a, ["con", "tormenta,"], [4])
    a = shot(src=V("tormenta"), dur=14, ini=1.0, look=FOSFORO, cam=quieta(1.05, 1.12))
    cap(a, ["verde"])
    # material a 12 cuadros por segundo con el tinte alternando en cada paso
    a = shot(src=V("ola_b"), dur=12, ini=2.0, look=PETROLEO, hold=2, fx={"flicker": [COBRE, PETROLEO, HUESO]}, cam=quieta(1.18, 1.22, hv(-.06, -.3), .06))
    P.calla(a)
    a = shot(src=V("mira"), dur=20, ini=.6, look=PIEL, accent=["white", "invert"], cam=quieta(1.5, 1.52, hv(-.045, -.142), .25))
    cap(a + 1, ["El color", "se lo", "pone"], [6, 5])
    a = shot(src=V("contraluz"), dur=36, ini=3.6, look=GRANATE, cam=quieta(1.04, 1.10, hv(0, .02), .02), tout={"type": "fadeout", "frames": 8, "to": .8})
    cap(a, ["la luz"])
    return P.edl()


# ================================================================== 3. contador, tablero, datos y marca
# altura significante de la ola en la boya 46232, hora por hora, del 28 dic 2023 12:56 al 29 dic 06:56 UTC
FRONTERA = [1.97, 2.04, 2.02, 1.92, 1.93, 1.86, 1.88, 2.11, 2.51, 2.63, 3.36, 4.01, 3.78, 3.70, 3.95, 4.54, 3.78, 3.46, 3.61]


def contador(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    TUBO = lambda h, v, k: {"s": [hv(h, v), hv(h, v) * k], "x": [hv(0, -.10)] * 2, "y": [hv(.10, .125)] * 2}
    # la cifra corre por encima de un corte y frena en seco
    a = shot(src=V("muralla"), dur=15, ini=2.6, look=PETROLEO, cam=quieta(1.04, 1.06, 0, .02), fx={"gain": .8})
    shot(src=V("negra"), dur=19, ini=.8, look=PETROLEO, cam=quieta(1.0, 1.03), fx={"gain": .82})
    P.G.append({"type": "contador_relieve", "start": a, "dur": 34, "de": 0, "a": 12.3, "cuadros": 23, "lineal": True, "formato": "{:.1f}", "sufijo": "metros", "sufijo_en": 21,
                "alto": hv(.27, .26), "x": hv(.47, .42), "y": hv(.49, .46)})
    # tablero: la tarjeta avanza de tres en tres horas hasta completar 33
    a = shot(src="black", dur=26, accent=["invert"], lente=False,
             gfx=[{"type": "ht_tablero", "per": [1.5] * 10 + [2, 9], "valores": [["27", "18"], ["27", "21"], ["28", "00"], ["28", "03"], ["28", "06"], ["28", "09"], ["28", "12"], ["28", "15"], ["28", "18"], ["28", "21"], ["29", "00"], ["29", "03"]]},
                  {"type": "ht_mono", "lineas": ["DICIEMBRE 2023"], "x": hv(.066, .10), "y": hv(.10, .43), "size": .019, "alfa": .5},
                  {"type": "ht_mono", "lineas": ["HORA UTC"], "x": hv(.934, .90), "y": hv(.10, .43), "size": .019, "alfa": .5, "lado": "r"}])
    cap(a + 1, ["33 horas", "después"], [9])
    # rastreo de verdad: cada caja sigue a una persona
    a = shot(scene="ht_rastreo", src=V("cenital"), dur=38, ini=2.6, look_toma=PETROLEO, cam=quieta(1.0, 1.03, hv(0, -.98)), fx={"gain": 1.5}, objetos=GENTE, une=1, color="#ff9a4d", relleno=.16, tin={"type": "tiles", "mode": "black", "frames": 5})
    cap(a + 3, ["¿quién", "la vio", "venir?"], [8, 7], y=hv(.80, .755))
    # la serie de la boya, parada en el horizonte
    a = shot(src=V("noche"), dur=38, ini=.3, look=TINTA, cam=horizonte(.37, 1.09, .47), fx={"gain": 1.35},
             gfx=[{"type": "ht_horizonte", "valores": FRONTERA, "y": .47, "alto": hv(.30, .17), "x0": hv(.12, .08), "x1": hv(.88, .92), "entra": 22, "marca": "4.5 m"},
                  {"type": "ht_mono", "lineas": ["BOYA 46232, FRENTE A TIJUANA", "ALTURA DE OLA, HORA POR HORA"], "x": hv(.12, .08), "y": hv(.085, .145), "size": .018, "alfa": .55, "start": 3}])
    cap(a + 3, ["y el mar", "subió"], [8], y=hv(.70, .60))
    # una palabra que cruza el corte, con banda de luz
    a = shot(src=V("gorro"), dur=14, ini=1.4, look=TINTA, cam=quieta(hv(1.35, 1.2), hv(1.38, 1.23), hv(-.03, -.10), hv(.13, .06)), fx={"gain": .62}, accent=["white"])
    P.calla(a)
    shot(src=V("tubo"), dur=18, ini=2.4, look=PETROLEO, cam=TUBO(1.5, 1.42, 1.03), fx={"gain": .8}, post=SOMBRA)
    P.G.append({"type": "title", "text": "energía", "size": hv(.150, .066), "weight": "Inter-SemiBold", "tracking": -.045, "y": hv(.53, .5), "start": a, "dur": 32, "over_finish": True})
    P.G.append({"type": "band", "y0": .37, "y1": .37, "thick": hv(.09, .05), "alpha": .30, "color": "#a8a498", "start": a + 14, "dur": 18})
    # la marca del documental se arma con puntos
    shot(src="black", dur=40, clean=True, tout={"type": "fadeout", "frames": 10, "to": 1.0},
         gfx=[{"type": "wordbuild", "text": "33 horas", "size": hv(.26, .24), "weight": "Inter-SemiBold", "tracking": -.04, "pitch": .024, "color": "#c8641a", "fill": "#dcdad4", "outline": "#8b8d94", "dur": 60}])
    return P.edl()


# personas de la toma cenital: posición en el primer cuadro (fracción de la toma) y tamaño de su caja (fracción del lado corto)
GENTE = [{"p": [.336, .668], "n": "01", "f": 3, "b": [.30, .15]}, {"p": [.827, .478], "n": "02", "f": 6, "b": [.19, .19]},
         {"p": [.801, .124], "n": "03", "f": 8, "b": [.24, .12]}, {"p": [.932, .616], "n": "04", "f": 10, "b": [.21, .14]}]


# ================================================================== 4. transiciones de impacto
def transiciones(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    TUBO = lambda h, v, k: {"s": [hv(h, v), hv(h, v) * k], "x": [hv(0, -.10)] * 2, "y": [hv(.10, .125)] * 2}
    a = shot(src=V("rema"), dur=17, ini=.3, look=PETROLEO, cam=quieta(hv(1.5, 1.35), hv(1.56, 1.41), hv(.02, .05), hv(-.05, -.02)), fx={"inv_tail": 1})
    cap(a, ["Rema"])
    a = shot(src=V("cenital"), dur=13, ini=.3, look=PETROLEO, cam=quieta(hv(1.5, 1.35), hv(1.55, 1.4), hv(.25, .85), hv(-.12, -.12)), fx={"inv_head": 1, "gain": 1.6}, tout={"type": "tiles_in", "frames": 5, "color": "#8f8d86"})
    cap(a, ["rema"])
    a = shot(src=V("muralla"), dur=20, ini=2.2, look=PETROLEO, cam=quieta(1.05, 1.09, hv(-.02, -.55), .02), tin={"type": "tiles", "mode": "cream", "frames": 5, "alpha": .55, "open0": .3, "color": "#8f8d86"})
    cap(a + 1, ["ya", "viene"], [5])
    a = shot(src=V("gorro"), dur=15, ini=2.0, look=PIEL, accent=["white", "invert"], cam=quieta(hv(1.3, 1.2), hv(1.33, 1.23), hv(-.03, -.12), hv(.12, .06)))
    cap(a + 1, ["no lo", "pienses"], [5])
    # zambullida: casi quieta y luego acelera hacia el labio de la ola
    a = shot(src=V("muralla"), dur=20, ini=3.9, look=PETROLEO, cam={"s": [1.06, 6.5], "x": hv([-.01, -1.5], [-.5, -3.4]), "y": [.0, -.2], "rz": [0, 16], "ease": "in_expo"})
    P.calla(a)
    shot(src=V("negra"), dur=12, ini=2.2, look=PETROLEO, cam={"s": [3.4, 1.05], "rz": [10, 0], "ease": "out_expo"}, tout={"type": "ink", "frames": 4})
    # ráfaga: doce tomas de un cuadro, todas con la misma tinta
    a = shot(burst=[V(n) for n in ("ola_a", "tubo", "noche", "cenital", "ola_b", "contraluz", "sol", "cierre", "ola_gris", "rostro", "ola_c", "fuerte")], dur=12, look=PETROLEO, cam=quieta(1.06, 1.06))
    a = shot(src=V("tubo"), dur=34, ini=2.6, look=PETROLEO, accent=["white"], cam=TUBO(1.52, 1.44, 1.05), post=SOMBRA, tout={"type": "ink", "frames": 5})
    cap(a + 1, ["ahora"])
    P.calla(a + 27)
    shot(src="black", dur=2, color="#010306")
    a = shot(src=V("salto"), dur=17, ini=1.42, look=COBRE, cam=quieta(1.0, 1.03, hv(0, .0)), tin={"type": "blurfade", "frames": 4})
    a = shot(src=V("contraluz"), dur=15, ini=1.0, look=GRANATE, cam=quieta(1.04, 1.07), tout={"type": "pixel"})
    a = shot(src=V("camina"), dur=30, ini=1.6, look=PIEL, cam=quieta(1.0, 1.03, hv(0, -.33)), tin={"type": "streak", "frames": 1, "px": hv(150, 100)})
    cap(a + 2, ["y", "otra vez"], [5])
    return P.edl()


# ================================================================== 5. subtítulo acumulativo
def acumulativo(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    a = shot(src=V("negra"), dur=23, ini=.6, look=PETROLEO, cam=quieta(1.0, 1.03))
    cap(a + 1, ["Lo que", "viaja"], [7])
    a = shot(src=V("ola_gris"), dur=20, ini=.8, look=PETROLEO, cam=quieta(hv(1.5, 1.35), hv(1.53, 1.38), hv(-.24, -.17), hv(0, -.17)))
    cap(a, ["hasta", "la playa"], [6])
    a = shot(src=V("gorro"), dur=30, ini=.6, look=PIEL, cam=quieta(hv(1.18, 1.12), hv(1.22, 1.16), hv(-.04, -.14), .05))
    cap(a + 3, ["no es", "el agua"], [8])
    a = shot(src=V("cenital"), dur=19, ini=.6, look=PETROLEO, fx={"gain": 1.6}, accent=["white", "invert"], cam=quieta(hv(1.0, 1.15), hv(1.03, 1.18), hv(0, .55), hv(0, -.07)))
    cap(a + 1, ["El agua", "se queda"], [8])
    a = shot(src=V("roca"), dur=22, ini=2.2, look=PIEL, cam=quieta(1.3, 1.33, hv(-.08, -.56), hv(-.05, -.05)))
    cap(a, ["donde", "está"], [6])
    a = shot(src=V("tormenta"), dur=22, ini=.6, look=FOSFORO, cam=quieta(1.04, 1.12), fx={"inv_head": 1})
    cap(a, ["Lo que", "llega"], [7])
    a = shot(src=V("rostro"), dur=25, ini=2.4, look=PIEL, cam=quieta(hv(1.4, 1.0), hv(1.42, 1.03), hv(.20, .38), hv(.10, 0)))
    cap(a + 1, ["es el", "viento"], [7])
    # la única línea que crece, sobre negro
    a = shot(src="black", color="#010306", dur=27)
    cap(a + 1, ["de hace", "dos", "días"], [8, 6], grow=[1, hv(1.62, 1.4)])
    P.calla(a + 27)
    a = shot(src=V("camina"), dur=26, ini=1.8, look=PIEL, accent=["white", "invert"], cam=quieta(1.0, 1.03, hv(0, -.33)))
    cap(a + 1, ["Y tú", "le dices"], [9])
    a = shot(src=V("muralla"), dur=42, ini=2.95, look=PETROLEO, cam=quieta(1.03, 1.09, hv(-.01, -.55), .015), tout={"type": "fadeout", "frames": 10, "to": 1.0})
    cap(a, ["ola"])
    P.calla(a + 32)
    return P.edl()


# ================================================================== 6. escenas del catálogo, con material propio
def catalogo(vert):
    P = Pieza(vert); hv, shot, cap = P.hv, P.shot, P.cap
    APER = dict(src=V("gorro"), foco=[.52, .42], zoom=1.35, dentro=PIEL, corre=hv(.17, 0), detras=J("carta_costa"), detras_luz=.34, campo_luz=1.05,
                campo=["12.34 m", "17.39 s", "242°", "46006", "40.76 N", "137.38 O", "990.6 hPa", "25.2 m/s", "27 12 2023", "18:40", "46232", "1 996 km", "4.54 m", "32.52 N"])
    shot(scene="ap_tarjeta", dur=42, desde=13, titulo=["Las", "33 horas", "de una ola"], titulo_escala=hv(1.0, 1.05), ini=.3, **APER)
    a = shot(scene="ap_zambullida", dur=20, punto=[.60, .33], ini=.3 + 42 / 24, **APER)
    P.G.append({"type": "contador_relieve", "start": a + 8, "dur": 12 + 26, "de": 0, "a": 33, "cuadros": 26, "persp": 12, "sufijo": "horas", "sufijo_en": 27, "alto": hv(.28, .32), "x": hv(.46, .42)})
    shot(scene="panal", src=V("tormenta"), look_toma=PETROLEO, dur=26, luz=.85, reticula=.42, color="#9fc6c8", cam=quieta(1.08, 1.2))
    a = shot(scene="muro_tarjetas", dur=26, seed=7, look="none", fx={"gain": [1.0, .5]}, accent=["white", "invert"],
             srcs=[[V("rostro"), 1.0, PIEL], [V("ola_a"), 4.0, PETROLEO], [V("contraluz"), 3.0, COBRE], [V("negra"), 1.0, TINTA], [V("cierre"), 2.0, PIEL], [V("muralla"), 3.0, PETROLEO], [V("cera_macro"), 1.0, HUESO],
                   [V("tormenta"), 1.0, FOSFORO], [V("roca"), 1.0, COBRE], [V("mira"), 1.0, PIEL], [V("cenital"), 3.0, PETROLEO], [V("sol"), 1.0, COBRE]])
    cap(a + 1, ["de todas", "las olas"], [6])
    # siluetas de tres tintas
    a = shot(src=V("contraluz"), dur=17, ini=2.6, look=GRANATE, cam=quieta(1.04, 1.07))
    cap(a, ["esta"])
    # match cut de círculos: doce imágenes, la misma abertura
    O = [("tormenta", .40, .52, .30, .8), ("sol", .62, .42, .30, 1.0), ("contraluz", .43, .22, .26, 4.0), ("negra", .5, .40, .36, 1.0), ("ola_c", .52, .36, .28, 2.0), ("rostro", .74, .30, .36, 1.0),
         ("tubo", .42, .56, .26, 2.0), ("cierre", .5, .62, .34, 1.0), ("roca", .64, .46, .26, 1.0), ("cera_macro", .5, .45, .40, 1.0), ("cenital", .3, .55, .28, 1.0), ("mira", .53, .26, .26, 1.0)]
    LK = [FOSFORO, COBRE, GRANATE, TINTA, PETROLEO, PIEL, PETROLEO, PIEL, COBRE, HUESO, PETROLEO, PIEL]
    a = shot(scene="ocular_propio", dur=30, diam=[hv(1.6, 1.5), hv(.70, .80)], giro=8, discos=[{"src": V(n), "c": [x, y], "r": r, "in": t, "look": l} for (n, x, y, r, t), l in zip(O, LK)])
    cap(a + 1, ["tenía", "a alguien"], [13], y=hv(.915, .755))
    a = shot(scene="ht_encoge", dur=26, ancho=hv(.5, .8), ar=hv(1.6, .95), desde=1, tomas=[{"src": V("traje"), "in": .4, "look": PIEL, "foco": [.45, .45]}, {"src": V("cera"), "in": .8, "look": PIEL, "f": 14}])
    cap(a, ["esperándola"])
    a = shot(src=V("camina"), dur=24, ini=1.8, look=PIEL, cam=quieta(1.0, 1.03, hv(0, -.33)), fx={"gain": [1.0, .55]})
    P.calla(a)
    # la marca se arma con puntos; el relleno los cubre y, ya limpia, se sostiene y funde
    nombre = {"type": "title", "text": "33 horas", "size": hv(.26, .24 * 1080 / 1920), "weight": "Inter-SemiBold", "tracking": -.04, "color": "#dcdad4", "max_w": .88}
    shot(src="black", dur=22, clean=True,
         gfx=[{"type": "wordbuild", "text": "33 horas", "size": hv(.26, .24), "weight": "Inter-SemiBold", "tracking": -.04, "pitch": .024, "color": "#c8641a", "fill": "#dcdad4", "outline": "#8b8d94", "dur": 60},
              {**nombre, "start": 14, "dur": 8, "fade_in": 8}])
    shot(src="black", dur=18, clean=True, tout={"type": "fadeout", "frames": 8, "to": 1.0}, gfx=[{**nombre, "start": 0, "dur": 18}])
    return P.edl()


PIEZAS = {"camara": camara, "duotono": duotono, "contador": contador, "transiciones": transiciones, "acumulativo": acumulativo, "catalogo": catalogo}

if __name__ == "__main__":
    for n in ([ARG("--cual")] if "--cual" in sys.argv else PIEZAS):
        for f in ([ARG("--formato")] if "--formato" in sys.argv else ["16:9", "9:16"]):
            assert f in ("16:9", "9:16"), "--formato 16:9 | 9:16"
            e = PIEZAS[n](f == "9:16")
            p = os.path.join(AQUI, f"edl_{n}_{'916' if f == '9:16' else '169'}.json")
            json.dump(e, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(os.path.basename(p), len(e["shots"]), "planos,", sum(s["dur"] for s in e["shots"]), "cuadros,", round(sum(s["dur"] for s in e["shots"]) / 24, 1), "s")
