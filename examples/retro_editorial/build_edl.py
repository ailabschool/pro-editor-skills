"""Genera los EDL del ejemplo «motion tipografía retro editorial» (30 fps, 16:9 y 9:16).

  python3 build_edl.py                       -> edl_169.json y edl_916.json (paleta de la referencia) + edl_ailab_169/916.json
  python3 build_edl.py --formato 16:9        -> solo los horizontales      (--formato 9:16: solo los verticales)
  python3 ../../kit/proedit.py edl_169.json --still 80 out.png

Texto propio: el viaje del café, de la fruta a la taza. Cada tarjeta es una idea; `h(a, b)` = valor en 16:9 y en 9:16.
Con "ajusta": false las medidas se toman tal cual: x en fracción del ancho; y, tamaño de letra (alto de mayúscula) y piezas en
fracción del alto.
"""
import json, os, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--formato", choices=["16:9", "9:16"])
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def montar(V, marca):
    h = lambda a, b: b if V else a
    ORO = "#ff7a1a" if marca else "#f0c04a"
    OCRE, OCRE2 = ("#ff7a1a", "#c9500a") if marca else ("#bd7418", "#776a2e")
    ROJO = "#101010" if marca else "#c62a22"
    TROJO = "#ff7a1a" if marca else "#b8221f"
    CREMA = "#ffffff" if marca else "#e6dcae"
    VERDE = "#1c1c1c" if marca else "#2f6b52"
    AMBAR = "#ff7a1a" if marca else "#c97f0c"
    HILO = "#ffffff" if marca else "#a08a4e"
    NEGRO = "#000000"
    G = {"h": [h(.418, .43), h(.846, .79)], "v": []}
    CH, CL = h(.062, .0355), h(.118, .068)          # las dos medidas de letra: apoyo y clave (alto de mayúscula entre alto del cuadro)
    X = h(.055, .085)                               # margen izquierdo; el derecho es 1 − X

    def tarjeta(dur, bg, items, tex="vhs", guides=None, **k):
        s = {"scene": "re_card", "dur": dur, "bg": bg, "tex": tex, "ajusta": False, "items": items, "clean": True, "look": "none",
             "face": "Montserrat-ExtraBold" if marca else "Sora", "push": .016, "guide_color": HILO}
        if not marca:
            s.update(ancho=1.13, plata=.5)
        if guides:
            s["guides"] = guides
        s.update(k)
        return s

    def T(x, y, size, *lineas, al="l", gap=.36, color="#ffffff", **k):
        """Bloque: cada línea es [(palabra, cuadro), ...] o un dict con size/color/italic propios."""
        out = []
        for ln in lineas:
            d = dict(ln) if isinstance(ln, dict) else {"words": ln}
            d["words"] = [[w[0], w[1]] + ([w[2]] if len(w) > 2 else []) for w in d["words"]]
            out.append(d)
        return dict({"type": "block", "x": x, "y": y, "align": al, "size": size, "gap": gap, "color": color, "lines": out}, **k)

    def linea(at, x0, y0, x1, y1=None, color=TROJO, dur=7):
        return {"type": "link", "at": at, "dur": dur, "x0": x0, "y0": y0, "x1": x1, "y1": y1 if y1 is not None else y0, "color": color, "w": h(.0032, .0019)}

    s = []

    # 1 · gancho: lámina despintada de orilla en picos con el racimo; la frase, en el negro. El cuadro 0 ya sirve de miniatura
    s.append(tarjeta(48, NEGRO, [
        {"type": "panel", "at": 0, "x0": h(.47, 0), "x1": 1, "y0": h(0, .46), "y1": 1, "lado": h("i", "r"), "color": OCRE, "color2": OCRE2, "modo": "oxido",
         "zig": h(.115, .12), "picos": h(4, 3), "doblez": .03},
        {"type": "cutout", "at": 0, "src": "src/racimo.jpg", "mate": "src/racimo_mate.png", "x": h(.765, .52), "y": h(.52, .735), "size": h(.6, .3),
         "every": 6, "wob": 4, "crece": .05, "edge": 0, "sombra": .55, "star": {"r": h(.41, .235), "color": "#a81f1c" if not marca else "#101010", "gira": .04}},
        T(X, h(.215, .165), CH, [("TU", 0), ("CAFÉ", 0)], [("FUE", 8), ("UNA", 12)]),
        T(X, h(.555, .315), CL, [("FRUTA", 18)], color=ORO),
    ], guides={"h": [h(.418, .272)], "v": []}))

    # 2 · negro: esquinas opuestas y tachón
    s.append(tarjeta(42, NEGRO, [
        T(X, h(.215, .2), CH, [("NO", 0), ("ES", 4)], [("UN", 9)]),
        T(1 - X, h(.63, .57), CL, [("GRANO", 13)], al="r", color=ORO),
        {"type": "tacha", "at": 23, "dur": 5, "x0": h(.512, .125), "y0": h(.712, .617), "x1": h(.965, .95), "y1": h(.676, .595), "w": h(.013, .0068), "color": TROJO if not marca else "#ffffff"},
    ], guides=G))

    # 3 · blanco: dos pares chicos al centro, unidos por una línea
    f3 = h(.05, .023)
    s.append(tarjeta(52, "#ffffff", [
        T(h(.2, X), h(.415, .4), f3, [("POR", 0), ("FUERA", 3)], color="#111111", grain=0),
        linea(8, h(.475, .505), h(.44, .4115), h(.565, .625)),
        T(h(.585, 1 - X), h(.415, .4), f3, [("CEREZA", 14)], al=h("l", "r"), color=TROJO, italic=True, grain=0),
        T(h(.2, X), h(.52, .455), f3, [("POR", 24), ("DENTRO", 27)], color="#111111", grain=0),
        linea(32, h(.525, .558), h(.545, .4665), h(.565, .592)),
        T(h(.585, 1 - X), h(.52, .455), f3, [("SEMILLA", 38)], al=h("l", "r"), color=TROJO, italic=True, grain=0),
    ], tex="none", grain=False, tinta=.9, push=.03))

    # 4 · rojo rociado: retrato impreso con una hoja gris detrás, que sube y cambia
    s.append(tarjeta(50, ROJO, [
        {"type": "pop_image", "at": 1, "srcs": ["src/cereza.jpg", "src/rama.jpg", "src/cerezas_manta.jpg", "src/cereza.jpg"], "every": 9, "swap_from": 11,
         "x": h(.755, .5), "y": h(.505, .605), "w": h(.3, .66), "h": h(.67, .36), "rz": -1.5, "rise": 9, "rise_from": .6, "impresa": .85, "border": 3, "border_color": "#e9e2cf",
         "shadow": {"color": "#b9b7ae" if not marca else OCRE, "dx": h(.012, .007), "dy": h(.008, .004), "rz": 5}},
        T(X, h(.215, .15), CH, [("SE", 0), ("CORTA", 3)], [("CUANDO", 9)], color="#ffffff"),
        T(X, h(.565, .285), h(.1, .058), [("MADURA.", 17)], color="#ffffff", italic=True),
    ], tex="aerosol", guides={"h": [h(.418, .252), h(.905, .845)], "v": []}, guide_color="#dd8a3a"))

    # 5 · media pantalla de foto + panel ámbar con rayos apenas visibles
    s.append(tarjeta(48, NEGRO, [
        {"type": "panel", "at": 0, "x0": h(.5, 0), "x1": 1, "y0": h(0, .5), "y1": 1, "color": AMBAR, "modo": "rayos", "contraste": .28, "cy": h(.5, .67), "cx": h(.785, .5)},
        {"type": "toma", "at": 0, "src": "src/patio.jpg", "x0": 0, "x1": h(.575, 1), "y0": 0, "y1": h(1, .52), "lado": h("d", "a"),
         "zoom": [1.0, 1.14], "pan": [.25, .1], "foco": [.3, .4], "filo": "#ffffff" if marca else "#e8c98a", "impresa": .5},
        T(h(.7875, .5), h(.29, .6), h(.07, .04), [("SE", 4), ("SECA", 7)], [("AL", 13)], {"words": [("SOL.", 17)], "size": h(.135, .078)}, al="c", color="#ffffff", gap=.42, grain=.12),
    ], guides=None))

    # 6 · negro: círculo de granos que se tuestan; la palabra cambia con el tono
    tono = lambda t, i, j, c: dict(T(h(.575, X), h(.565, .703), h(.1, .058), [(t, i)], color=c, italic=True), hasta=j)
    s.append(tarjeta(66, NEGRO, [
        {"type": "circle", "at": 0, "x": h(.3, .5), "y": h(.5, .365), "r": h(.355, .2), "srcs": ["src/grano_1.jpg", "src/grano_2.jpg", "src/grano_3.jpg", "src/grano_4.jpg"],
         "every": 14, "swap_from": 10, "spin": False, "gira": .55, "ring": ORO},
        T(h(.575, X), h(.275, .59), CH, [("EL", 0), ("FUEGO", 3)] if not V else [("EL", 0), ("FUEGO", 3), ("LO", 8)], [("LO", 8), ("CAMBIA", 11)] if not V else [("CAMBIA", 11)]),
        tono("CRUDO", 14, 24, "#cfc48a" if not marca else "#ffffff"), tono("CLARO", 24, 38, "#cf9550" if not marca else "#ffd0a8"),
        tono("MEDIO", 38, 52, "#a9602f" if not marca else "#ff9a50"), tono("OSCURO", 52, 99, "#8c3a26" if not marca else ORO),
    ], guides=h({"h": [.049, .951], "v": [.53]}, {"h": [], "v": []})))

    # 7 · crema rociada + media pantalla FILMADA: el agua que cae
    s.append(tarjeta(46, CREMA, [
        {"type": "toma", "at": 0, "src": "src/vertido.mp4", "in": .1, "x0": h(.47, 0), "x1": 1, "y0": h(0, .45), "y1": 1, "lado": h("i", "r"), "diag": h(.05, 0), "diag_y": h(0, .03),
         "zoom": [1.0, 1.08], "foco": [h(.36, .3), .5], "filo": "#e9e2cf"},
        T(X, h(.215, .17), CH, [("AGUA", 0)], [("CALIENTE", 5)], color=TROJO, grain=0),
        linea(11, X, h(.418, .272), h(.36, .6), dur=5),
        T(h(.08, .115), h(.575, .335), h(.088, .056), {"words": [("Y", 15), ("LISTO", 19)], "oval": {"dur": 7, "at": 21, "w": h(.0038, .0022)}}, color=TROJO, grain=.1),
    ], tex="aerosol", tin={"type": "re_iris", "frames": 6, "color": ROJO, "x": h(.7, .5), "y": h(.5, .7), "r": .24}))

    # 8 · panel verde en diagonal con el mismo objeto impreso en grande; la taza cambia de variante
    tz = [["src/%s.jpg" % n, "src/%s_mate.png" % n] for n in ("jarro", "taza_barro", "taza_verde", "taza_blanca")]
    P = {"x0": h(.5, 0), "x1": 1, "y0": h(0, .46), "y1": 1, "diag": h(.09, 0), "diag_y": h(0, .05), "lado": h("i", "r")}
    det = [dict(T(X, h(.815, .385), h(.036, .021), [(t, i)], color=HILO if not marca else "#ffffff", grain=0), hasta=j)
           for t, i, j in (("BARRO", 0, 19), ("AZUL", 19, 31), ("VERDE", 31, 43), ("BLANCA", 43, 99))]
    s.append(tarjeta(56, NEGRO, [
        dict({"type": "panel", "at": 0, "color": VERDE, "modo": "aerosol", "filo": "#e9e2cf"}, **P),
        {"type": "cutout", "at": 0, "srcs": tz, "cambia": 12, "cambia_desde": 7, "ciclo": False, "x": h(.765, .5), "y": h(.53, .725), "size": h(.5, .25),
         "every": 5, "wob": 3, "sube": 8, "giro": -5, "crece": .05, "edge": 0, "sombra": .5, "fantasma": {"x": h(.86, .6), "y": h(.5, .73), "escala": 2.15, "alfa": .42, "region": P}},
        T(X, h(.215, .15), CH, [("¿EN", 3), ("CUÁL", 7)], [("SABE", 12)], gap=.5),
        T(X, h(.52, .275), CL, [("MEJOR?", 17)], color=ORO),
        *det,
    ], guides={"h": [h(.418, .258)], "v": []}))

    # 9 · foto en marco de puntos que cambia rápido, unida al texto por una línea
    s.append(tarjeta(46, NEGRO, [
        {"type": "dots_image", "at": 0, "x0": h(.52, X), "x1": h(.945, 1 - X), "y0": h(.12, .155), "y1": h(.88, .475), "every": 7, "swap_from": 4, "stop": True,
         "color": "#a5281f" if not marca else ORO, "dot": "#f0c04a" if not marca else "#111111", "b": h(.016, .009),
         "srcs": ["src/seco.jpg", "src/tostador.jpg", "src/barista.jpg", "src/espuma.jpg", "src/taza_manos.jpg", "src/manos.jpg"]},
        T(X, h(.245, .53), CH, [("¿CUÁNTAS", 0)]),
        T(X, h(.385, .59), CL, [("MANOS", 6)], color=ORO),
        T(X, h(.58, .683), CH, [("HUBO", 14)], [("ANTES?", 18)]) if not V else T(X, .683, CH, [("HUBO", 14), ("ANTES?", 18)]),
        *([linea(22, .315, .69, .52, color=HILO)] if not V else []),
    ]))

    # 10 · negro + media pantalla FILMADA: el chorro en la taza; la frase se apila del lado libre y cierra entre corchetes
    s.append(tarjeta(52, NEGRO, [
        {"type": "toma", "at": 0, "src": "src/chorro.mp4", "in": .1, "luz": 1.4, "x0": h(.575, 0), "x1": 1, "y0": h(0, .47), "y1": 1, "lado": h("i", "r"),
         "zoom": [1.0, 1.07], "foco": [.5, h(.5, .52)], "filo": "#a08a4e" if not marca else "#ff7a1a"},
        T(X, h(.215, .15), CH, [("LA", 0), ("PRÓXIMA", 3)], [("TAZA", 9)]),
        T(X, h(.52, .275), CH, [("MÍRALA", 17)]),
        T(h(.082, .5), h(.665, .36), h(.078, .046), {"words": [("DOS", 24), ("VECES", 29)], "brackets": {"pad": .32}}, al=h("l", "c"), color=ORO, gap=.34),
    ], guides={"h": [h(.418, .252)], "v": []}))

    # 11 · cierre: el gancho en espejo, con otro objeto
    s.append(tarjeta(54, NEGRO, [
        {"type": "panel", "at": 0, "x0": 0, "x1": h(.53, 1), "y0": 0, "y1": h(1, .55), "lado": h("d", "a"), "color": "#a8261f" if not marca else OCRE, "color2": "#7c2a1c" if not marca else OCRE2, "modo": "oxido",
         "zig": h(.115, .12), "picos": h(4, 3), "doblez": .03},
        {"type": "cutout", "at": 0, "src": "src/jarro.jpg", "mate": "src/jarro_mate.png", "x": h(.235, .5), "y": h(.53, .285), "size": h(.52, .26), "every": 6, "wob": 4, "sube": 9, "crece": .05,
         "edge": 0, "sombra": .5, "star": {"r": h(.4, .225), "color": "#d9962a" if not marca else "#101010", "gira": .04}},
        T(1 - X, h(.3, .61), CL, [("SALUD", 4)], al="r", color=ORO),
        T(1 - X, h(.485, .71), CH, [("CON", 12), ("CAFÉ.", 15)], al="r"),
        *([{"type": "block", "x": 1 - X, "y": h(.8, .775), "align": "r", "size": h(.026, .0155), "color": "#ffffff", "grain": 0,      # aquí va tu nombre, en chico
            "lines": [[["AI LAB SCHOOL", 24]]]}] if marca else []),
    ], guides={"h": [h(.735, .757)] if marca else [], "v": []}))

    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "scanlines": 0}, "shots": s}


for F in ([a.formato] if a.formato else ["16:9", "9:16"]):
    for marca, pre in ((False, "edl"), (True, "edl_ailab")):
        e = montar(F == "9:16", marca)
        n = pre + ("_916" if F == "9:16" else "_169") + ".json"
        json.dump(e, open(os.path.join(HERE, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = sum(x["dur"] for x in e["shots"])
        print(n, F, len(e["shots"]), "tarjetas,", t, "cuadros =", round(t / FPS, 1), "s")
