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
    ORO = "#ff7a1a" if marca else "#f2cc52"
    AZUL = "#101010" if marca else "#0a35c4"
    ROJO = "#ff7a1a" if marca else "#c9191a"
    TROJO = "#ff7a1a" if marca else "#cf1f20"
    CREMA = "#ffffff" if marca else "#eadfb4"
    VERDE = "#ff7a1a" if marca else "#12633f"
    AMBAR = "#ff7a1a" if marca else "#d98a1e"
    NEGRO = "#000000"
    G = {"h": [0.419, 0.835], "v": [0.004, 0.995]}

    def tarjeta(dur, bg, items, tex="vhs", guides=None, **k):
        s = {"scene": "re_card", "dur": dur, "bg": bg, "tex": tex, "ajusta": False, "items": items, "clean": True, "look": "none",
             "face": "Montserrat-ExtraBold" if marca else "Sora", "push": round(min(.045, .07 * FPS / dur), 4)}
        if guides:
            s["guides"] = guides
        s.update(k)
        return s

    def T(x, y, size, *lineas, al="l", gap=.3, color="#ffffff", **k):
        """Bloque: cada línea es [(palabra, cuadro), ...] o un dict con size/color/italic propios."""
        out = []
        for ln in lineas:
            d = dict(ln) if isinstance(ln, dict) else {"words": ln}
            d["words"] = [[w[0], w[1]] + ([w[2]] if len(w) > 2 else []) for w in d["words"]]
            out.append(d)
        return dict({"type": "block", "x": x, "y": y, "align": al, "size": size, "gap": gap, "color": color, "lines": out}, **k)

    D = lambda at, x, y, size=.05, **k: dict({"type": "sparkle", "at": at, "x": x, "y": y, "size": size, "dur": 10}, **k)
    s = []

    # 1 · gancho: racimo recortado que manda en el cuadro + frase en tres golpes. El cuadro 0 ya sirve de miniatura
    s.append(tarjeta(48, AZUL, [
        {"type": "cutout", "at": 0, "src": "src/racimo.jpg", "mate": "src/racimo_mate.png", "x": h(.745, .54), "y": h(.5, .65), "size": h(.74, .33),
         "every": 5, "wob": 5, "crece": .05, "star": {"r": h(.5, .27), "color": ORO, "gira": .05}},
        T(h(.05, .09), h(.15, .15), h(.1, .056), [("TU", 0), ("CAFÉ", 0)], [("FUE", 8), ("UNA", 12)], gap=.4),
        T(h(.05, .09), h(.54, .325), h(.175, .11), [("FRUTA", 18)], color=ORO),
        D(18, h(.44, .9), h(.5, .28), h(.07, .035)), D(26, h(.06, .1), h(.8, .42), h(.05, .03)),
    ], tex="paint", guides={"h": [h(.45, .272)], "v": []}, guide_color="#8fa0ff" if not marca else ORO))

    # 2 · negro: esquinas opuestas y tachón
    s.append(tarjeta(42, NEGRO, [
        T(h(.05, .08), h(.13, .17), h(.13, .078), [("NO", 0), ("ES", 4)], [("UN", 9)]),
        T(h(.95, .93), h(.6, .5), h(.235, .118), [("GRANO", 13)], al="r", color=ORO),
        {"type": "tacha", "at": 23, "dur": 5, "x0": h(.41, .08), "y0": h(.75, .575), "x1": h(.965, .95), "y1": h(.69, .545), "w": h(.026, .011), "color": TROJO if not marca else "#ffffff"},
        D(13, h(.4, .1), h(.57, .47), h(.06, .03)),
    ], guides=G))

    # 3 · blanco: dos pares unidos por una línea
    f3 = h(.088, .05)
    s.append(tarjeta(52, "#ffffff", [
        T(h(.07, .09), h(.27, .27), f3, [("POR", 0), ("FUERA", 3)], color="#111111", grain=0),
        {"type": "link", "at": 8, "dur": 8, "x0": h(.5, .09), "y0": h(.315, .355), "x1": h(.61, .9), "color": TROJO, "w": h(.005, .003)},
        T(h(.635, .9), h(.27, .385), f3, [("CEREZA", 14)], al=h("l", "r"), color=TROJO, italic=True, grain=0),
        T(h(.07, .09), h(.58, .52), f3, [("POR", 24), ("DENTRO", 27)], color="#111111", grain=0),
        {"type": "link", "at": 32, "dur": 8, "x0": h(.545, .09), "y0": h(.625, .605), "x1": h(.61, .9), "color": TROJO, "w": h(.005, .003)},
        T(h(.635, .9), h(.58, .635), f3, [("SEMILLA", 38)], al=h("l", "r"), color=TROJO, italic=True, grain=0),
    ], tex="none", grain=False, tinta=.9))

    # 4 · rojo: foto pop con sombra desfasada que sube y cambia
    s.append(tarjeta(50, ROJO, [
        {"type": "pop_image", "at": 1, "srcs": ["src/cereza.jpg", "src/rama.jpg", "src/cerezas_manta.jpg", "src/cereza.jpg"], "every": 9, "swap_from": 11,
         "x": h(.71, .5), "y": h(.43, .548), "w": h(.45, .84), "h": h(.63, .285), "rz": -4, "rise": 9, "rise_from": .6, "impresa": .8,
         "shadow": {"color": ORO if not marca else "#111111", "dx": h(.03, .016), "dy": h(-.02, -.012), "rz": 4}},
        T(h(.05, .08), h(.12, .15), h(.115, .066), [("SE", 0)], [("CORTA", 3)], [("CUANDO", 9)], color="#fbf3e2", gap=.32),
        T(h(.045, .92), h(.74, .712), h(.17, .088), [("MADURA", 17)], al=h("l", "r"), color=ORO if not marca else "#111111", italic=True),
        D(17, h(.64, .1), h(.76, .68), h(.06, .03)),
    ], tex="paper", guides={"h": [h(.075, .135), h(.93, .8)], "v": []}, guide_color="#f0a030" if not marca else "#ffffff"))

    # 5 · media pantalla de foto + panel con rayos donde se apilan las palabras
    s.append(tarjeta(48, NEGRO, [
        {"type": "panel", "at": 2, "x0": h(.4, 0), "x1": 1, "y0": h(0, .42), "y1": 1, "color": AMBAR, "modo": "rayos", "cy": h(.5, .64), "cx": h(.76, .5)},
        {"type": "toma", "at": 0, "src": "src/patio.jpg", "x0": 0, "x1": h(.5, 1), "y0": 0, "y1": h(1, .47), "diag": h(-.07, 0), "diag_y": h(0, -.03), "lado": h("d", "a"),
         "zoom": [1.0, 1.16], "pan": [.25, .1], "foco": [.3, .4], "filo": ORO if not marca else "#ffffff", "impresa": .5},
        T(h(.745, .5), h(.2, .52), h(.12, .064), [("SE", 4), ("SECA", 7)], [("AL", 13)], al="c", color="#1b0f05", gap=.36, grain=.1),
        T(h(.74, .5), h(.54, .69), h(.25, .13), [("SOL", 17)], al="c", color="#ffffff", grain=.15),
        D(17, h(.93, .86), h(.52, .67), h(.06, .03)),
    ], guides=None))

    # 6 · negro: círculo de granos que se tuestan; la palabra cambia con el tono
    tono = lambda t, i, j, c, sz: dict(T(h(.955, .92), h(.62, .69), sz, [(t, i)], al="r", color=c, italic=True), hasta=j)
    s.append(tarjeta(66, NEGRO, [
        {"type": "circle", "at": 0, "x": h(.25, .5), "y": h(.5, .47), "r": h(.43, .205), "srcs": ["src/grano_1.jpg", "src/grano_2.jpg", "src/grano_3.jpg", "src/grano_4.jpg"],
         "every": 14, "swap_from": 10, "spin": False, "gira": .55, "ring": ORO},
        T(h(.955, .08), h(.14, .135), h(.1, .056), [("EL", 0), ("FUEGO", 3)], [("LO", 8), ("CAMBIA", 11)], al=h("r", "l"), gap=.34),
        tono("CRUDO", 14, 24, "#d9cf8a" if not marca else "#ffffff", h(.14, .085)), tono("CLARO", 24, 38, "#d99a4e" if not marca else "#ffd0a8", h(.14, .085)),
        tono("MEDIO", 38, 52, "#b8622a" if not marca else "#ff9a50", h(.14, .085)), tono("OSCURO", 52, 99, TROJO, h(.14, .085)),
        D(24, h(.93, .9), h(.6, .64), h(.045, .025)), D(38, h(.56, .1), h(.82, .75), h(.045, .025)), D(52, h(.94, .92), h(.6, .64), h(.06, .03)),
    ], guides=G))

    # 7 · crema: taza vista desde arriba, óvalo a mano
    s.append(tarjeta(46, CREMA, [
        {"type": "cutout", "at": 0, "src": "src/taza_arriba.jpg", "mate": "src/taza_arriba_mate.png", "x": h(.77, .52), "y": h(.52, .515), "size": h(.86, .36),
         "every": 4, "wob": 14, "edge": .0, "sombra": .45, "sube": 7, "crece": .08},
        T(h(.055, .08), h(.17, .15), h(.105, .062), [("AGUA", 0)], [("CALIENTE", 5)], color="#141414", grain=0, gap=.36),
        {"type": "link", "at": 11, "dur": 5, "x0": h(.055, .08), "y0": h(.485, .315), "x1": h(.47, .92), "color": TROJO, "w": h(.006, .003)},
        T(h(.09, .5), h(.61, .71), h(.15, .066), {"words": [("Y", 15), ("LISTO", 19)], "oval": {"dur": 7, "at": 21, "w": h(.0055, .003)}}, al=h("l", "c"), color=TROJO, grain=.1),
    ], tex="paper", guides={"h": [.012, .988], "v": [.008, .992]}, guide_color=TROJO, tin={"type": "re_iris", "frames": 6, "color": ROJO, "x": h(.77, .52), "y": h(.52, .515), "r": .26}))

    # 8 · panel diagonal: la taza sube y cambia de variante; palabra enorme detrás
    tz = [["src/%s.jpg" % n, "src/%s_mate.png" % n] for n in ("jarro", "taza_barro", "taza_verde", "taza_blanca")]
    det = [dict(T(h(.965, .5), h(.07, .465), h(.135 if t == "BLANCA" else .17, .1), [(t, i)], al=h("r", "c"), color="#2aa06a" if not marca else "#ffd2ad", grain=.1), hasta=j)
           for t, i, j in (("BARRO", 0, 19), ("AZUL", 19, 31), ("VERDE", 31, 43), ("BLANCA", 43, 99))]
    s.append(tarjeta(56, NEGRO, [
        {"type": "panel", "at": 0, "x0": h(.4, 0), "x1": 1, "y0": h(0, .39), "y1": 1, "diag": h(.12, 0), "diag_y": h(0, .06), "lado": h("i", "r"), "color": VERDE, "modo": "liso", "filo": ORO},
        *det,
        {"type": "cutout", "at": 0, "srcs": tz, "cambia": 12, "cambia_desde": 7, "ciclo": False, "x": h(.735, .5), "y": h(.62, .69), "size": h(.74, .33),
         "every": 4, "wob": 4, "sube": 8, "giro": -7, "crece": .05},
        T(h(.045, .08), h(.17, .14), h(.09, .058), [("¿EN", 3), ("CUÁL", 7)], [("SABE", 12)], gap=.36),
        T(h(.045, .08), h(.56, .298), h(.145, .076), [("MEJOR?", 17)], color=ORO),
    ]))

    # 9 · foto en marco de puntos que cambia rápido + línea a la calcomanía
    s.append(tarjeta(46, NEGRO, [
        {"type": "dots_image", "at": 0, "x0": h(.43, .07), "x1": h(.97, .93), "y0": h(.05, .14), "y1": h(.95, .47), "every": 7, "swap_from": 4, "stop": True,
         "color": "#1f3fd6" if not marca else ORO, "dot": "#9db2ff" if not marca else "#111111", "b": h(.02, .011),
         "srcs": ["src/seco.jpg", "src/tostador.jpg", "src/barista.jpg", "src/espuma.jpg", "src/taza_manos.jpg", "src/manos.jpg"]},
        T(h(.045, .08), h(.17, .515), h(.082, .056), [("¿CUÁNTAS", 0)], color="#ffffff"),
        T(h(.045, .08), h(.4, .6), h(.15, .108), [("MANOS", 6)], color=ORO),
        T(h(.045, .08), h(.66, .715), h(.066, .045), [("HUBO", 14), ("ANTES?", 18)], color="#ffffff"),
        {"type": "sticker", "at": 22, "x": h(.43, .9), "y": h(.86, .15), "r": h(.085, .045), "color": "#d7261e" if not marca else "#111111"},
    ], guides={"h": [h(.34, .578)], "v": []}))

    # 10 · negro: esquinas opuestas con corchetes
    s.append(tarjeta(52, NEGRO, [
        T(h(.05, .08), h(.14, .17), h(.095, .056), [("LA", 0), ("PRÓXIMA", 3)], [("TAZA", 9)], gap=.36),
        T(h(.94, .92), h(.47, .405), h(.085, .05), [("MÍRALA", 17)], al="r"),
        T(h(.925, .5), h(.65, .51), h(.155, .1), *([{"words": [("DOS", 24), ("VECES", 29)], "brackets": {"pad": .3}}] if not V else [[("DOS", 24)], [("VECES", 29)]]), al=h("r", "c"), color=ORO, gap=.34),
        *([{"type": "brackets", "at": 29, "x0": .075, "x1": .955, "y0": .488, "y1": .768, "color": ORO, "w": .01, "arm": .022}] if V else []),
        D(24, h(.33, .14), h(.58, .47), h(.06, .032)), D(33, h(.95, .93), h(.9, .79), h(.05, .028)),
    ], guides=G))

    # 11 · cierre: palabra enorme detrás del jarro, sobre azul
    s.append(tarjeta(54, AZUL, [
        T(.5, h(.09, .25), h(.36, .155), [("SALUD", 4)], al="c", color=ORO),
        {"type": "cutout", "at": 0, "src": "src/jarro.jpg", "mate": "src/jarro_mate.png", "x": h(.5, .5), "y": h(.7, .53), "size": h(.62, .33), "every": 6, "wob": 4, "sube": 9, "crece": .05},
        T(h(.05, .5), h(.86, .175), h(.055, .036), [("CON", 12), ("CAFÉ", 15)], al=h("l", "c")),
        {"type": "block", "x": h(.95, .5), "y": h(.87, .745), "align": h("r", "c"), "size": h(.034, .021), "color": "#ffffff",
         "lines": [[["AI LAB SCHOOL" if marca else "TU MARCA AQUÍ", 24]]]},
        D(4, h(.12, .12), h(.18, .29), h(.07, .035)), D(14, h(.9, .88), h(.62, .46), h(.06, .03)),
    ], tex="paint", guides={"h": [h(.8, .73)], "v": []}, guide_color="#8fa0ff" if not marca else ORO))

    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "scanlines": 0}, "shots": s}


for F in ([a.formato] if a.formato else ["16:9", "9:16"]):
    for marca, pre in ((False, "edl"), (True, "edl_ailab")):
        e = montar(F == "9:16", marca)
        n = pre + ("_916" if F == "9:16" else "_169") + ".json"
        json.dump(e, open(os.path.join(HERE, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = sum(x["dur"] for x in e["shots"])
        print(n, F, len(e["shots"]), "tarjetas,", t, "cuadros =", round(t / FPS, 1), "s")
