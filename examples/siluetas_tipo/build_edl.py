"""Genera los EDL del ejemplo «siluetas y tipografía experimental» (30 fps, 16:9 y 9:16).

  python3 build_edl.py                   -> edl*.json (principal), edl_ailab*.json (marca) y edl_b*.json (bocetos), en los dos formatos
  python3 build_edl.py --formato 16:9    -> solo los horizontales      (--formato 9:16: solo los verticales)
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8

Texto propio: el hierro de la sangre se formó en estrellas. Cada fila es un plano; `h(a, b)` = valor en 16:9 y en 9:16.
La regla del estilo: la palabra se rellena con el NEGATIVO de lo que tiene detrás ("fg_neg").
"""
import json, os, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--formato", choices=["16:9", "9:16"])
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
FIN = {"vignette": 0, "grain": .035, "bloom": .3, "soft": .3, "ca": .0016, "cap": 1.0}
FIN_CLARO = dict(FIN, bloom=0)


def montar(V, marca):
    h = lambda x, y: y if V else x
    CREMA = "#ffffff" if marca else "#efe4cb"
    AZUL = "#0b0b0b" if marca else "#0a16a8"
    ROJO = "#ff7a1a" if marca else "#e0241c"
    AMAR = "#ff7a1a" if marca else "#f0c81e"
    # en la versión de marca todas las tomas pasan por una rampa negro → naranja → blanco
    LOOK = {"stops": [[0, "#0a0502"], [.35, "#7a2f06"], [.68, "#ff7a1a"], [1, "#fff1e2"]]} if marca else None
    toma = lambda src, s=(1.04, 1.14), **k: dict({"type": "foto", "src": "src/" + src, "s": list(s)}, **(dict(k, look=LOOK, sat=None) if marca else k))
    PERFIL = "src/perfil.png"

    def palabra(dur, text, fit, bg, **k):
        fit = h(fit[0], fit[1]) if isinstance(fit, tuple) else fit
        d = {"scene": "sx_palabra", "dur": dur, "look": "none", "bg": bg}
        if text:
            d.update(text=text, fit=fit, maxh=h(.46, .3))
            if "fg" not in k and "outline" not in k:
                d["fg_neg"] = 1.7
        if marca:
            d["font"] = "mont"
        d.update(k)
        return d

    def perfil(alto=(1.0, 1.05), x=(.5, .5), fill="#050505", **k):
        """Perfil con el pelo flotando, con cámara propia. El mate mide 1899×1300: el ancla es el pecho."""
        return dict({"matte": PERFIL, "fino": True, "h": [round(v * h(1, .8), 3) for v in alto], "x": list(x), "ancla": [.62, 1.0], "y_bottom": 1.0, "fill": fill}, **k)

    brazos = lambda ab, fill="#ffffff": {"type": "figs", "fill": fill, "glow": fill, "glow_r": 34, "blur": 1.2, "figs": [
        {"mate": "src/brazo.png", "x": h(.115, .17), "y": h(.42, .36), "h": h(.42, .27), "rot": h(-14, -42), "dx": ab},
        {"mate": "src/brazo.png", "x": h(.885, .83), "y": h(.6, .66), "h": h(.42, .27), "rot": h(166, 138), "dx": -ab}]}
    astro = lambda x, y, alto, rot=0, n=1, **k: dict({"mate": "src/astronauta_%d.png" % n, "x": x, "y": y, "h": alto, "rot": rot}, **k)
    P = []

    # 1 · portada: perfil con una nebulosa adentro. Cambia tres veces sin moverse de lugar
    neb = toma("cangrejo.jpg", (h(1.0, 1.0), h(1.12, 1.1)), contraste=1.05, sat=1.5)
    P.append(palabra(9, None, 0, CREMA, sil=perfil((1.0, 1.02), h((.47, .47), (.6, .6)), neb), finish=FIN_CLARO))
    P.append(palabra(5, None, 0, "#000000", sil=perfil((1.02, 1.03), h((.47, .47), (.6, .6)), "#ffffff", glow="#ffffff", glow_r=40)))
    P.append(palabra(8, None, 0, toma("sol_arco.mp4", (1.0, 1.06), contraste=1.25), sil=perfil((1.03, 1.08), h((.47, .47), (.6, .6)))))
    # 2 · palabra por golpe; la letra es el negativo del plano
    P.append(palabra(11, "TU", (.38, .72), toma("sol_superficie.mp4", (1.05, 1.16), contraste=1.2), inv=[9, 10]))
    P.append(palabra(20, "SANGRE", (.86, .92), toma("globulos.jpg", (1.0, 1.2), contraste=1.3, x=[0, .02]), inv=[9, 10], post=[{"type": "sx_rgb", "start": 0, "dur": 2, "px": 16}]))
    P.append(palabra(18, "TIENE", (.72, .9), "#000000", deco_back=[brazos(.0035)], inv=[13, 14]))
    P.append(palabra(24, "HIERRO", (.86, .92), toma("hierro.jpg", (1.1, 1.36), contraste=1.9), post=[{"type": "sx_rgb", "start": 11, "dur": 3, "px": 18}]))
    # 3 · dos renglones alargados que se deslizan detrás de la silueta roja
    P.append(palabra(40, h(["NACIÓ DENTRO"], ["NACIÓ", "DENTRO"]), (.93, .95), AZUL, fg="#f4f1ea", gap=.1, maxh=h(.34, .2), y=h(.27, .32), slide={"from": h([.7], [.7, -.9]), "frames": 13, "drift": .0006},
                     sil=perfil((.72, .78), h((.56, .56), (.62, .62)), {"type": "grad_sil", "stops": [[0, "#7a0f12"], [.45, ROJO], [1, "#ff9a5a"]]}),
                     deco=[{"type": "punteadas", "fill": "#ffffff", "ys": h([.075, .925], [.13, .87])}]))
    P.append(palabra(8, "DE", (.34, .7), toma("anillo.jpg", (h(1.5, 1.2), h(1.7, 1.4)), x=.1, y=.02), inv=[6, 7]))
    P.append(palabra(30, h("ESTRELLAS", ["ESTRE", "LLAS"]), (.95, .9), gap=.1,
                     bg= [toma("orion.jpg", (1.0, 1.08), contraste=.8), toma("casiopea.jpg", (1.0, 1.08), contraste=1.25), toma("cangrejo.jpg", (1.1, 1.25), contraste=.62)],
                     neg_sat=.35, bg_hold=11, inv=[11, 22]))
    # 4 · figuras luminosas y su negativo
    figs = [astro(h(.5, .5), h(.5, .46), h(.42, .4), 10, 1, dy=-.0006), astro(h(.16, .2), h(.3, .25), h(.2, .17), -38, 2, spin=.35), astro(h(.84, .82), h(.26, .22), h(.17, .15), 60, 1, spin=-.4),
            astro(h(.27, .24), h(.78, .72), h(.15, .13), 120, 1, spin=.3), astro(h(.76, .78), h(.76, .7), h(.22, .18), 24, 2, spin=-.25)]
    luz = {"x": .5, "y": h(.2, .24), "r": h(.5, .6), "c0": "#ff5a10"}
    P.append({"scene": "sx_figuras", "dur": 26, "look": "none", "mode": "glow", "figs": figs, "light": luz, "color": "#fff0c0", "glow": "#ff9a28"})
    P.append({"scene": "sx_figuras", "dur": 9, "look": "none", "mode": "tinta", "figs": figs, "spot": [.5, h(.2, .24), .05, .9], "finish": FIN_CLARO})
    P.append(palabra(13, ["QUE", "YA"], (.44, .74), "#000000", gap=.12, maxh=h(.36, .22), fg="#ffffff", deco_back=[{"type": "figs", "fill": "#ffffff", "glow": "#ffffff", "blur": 1.5, "figs": [astro(h(.8, .8), h(.35, .2), h(.55, .26), 30, 2, spin=.5), astro(h(.2, .2), h(.68, .78), h(.5, .24), -140, 1, spin=-.5)]}], inv=[6, 7, 8, 9, 10, 11, 12]))
    # 5 · la explosión
    P.append(palabra(2, None, 0, "#ffffff", finish=FIN_CLARO))
    P.append(palabra(44, h("MURIERON", ["MURIE", "RON"]), (.95, .9), gap=.1, bg=dict(toma("supernova.mp4", (h(1.0, 1.5), h(1.35, 2.1)), contraste=1.7), **{"in": .5, "speed": 2.2}), inv=[30, 31], post=[{"type": "sx_rgb", "start": 0, "dur": 3, "px": 22}]))
    # 6 · respiro: galaxia, alguien cruza y la frase chica
    P.append(palabra(78, None, 0, toma("galaxia.jpg", (h(1.05, 1.0), h(1.22, 1.16)), rz=[0, 5], contraste=1.25),
                     deco=[{"type": "figs", "fill": "#04060c", "glow": "#cfe0ff", "glow_r": 16, "blur": .8, "figs": [astro(h(.24, .24), h(.36, .36), h(.27, .17), 0, 1, dx=.0042, dy=.0016, spin=.7)]}]))
    # 7 · vuelta a la persona
    P.append(palabra(12, "HOY", (.5, .84), CREMA, fg="#0a0a0a", finish=FIN_CLARO, sil=perfil((.8, .84), h((.52, .52), (.62, .62)), neb, front=False)))
    late = [[0, 1.0], [4, 1.13], [9, 1.0], [12, 1.08], [17, 1.0], [24, 1.0], [28, 1.13], [33, 1.0]]
    P.append(palabra(34, "LATEN", (.8, .86), [toma("globulos.jpg", (1.1, 1.3), contraste=1.35), toma("sol_destello.mp4", (1.0, 1.1), contraste=1.2)], bg_hold=17, pulso=late, inv=[16, 17]))
    P.append(palabra(9, "EN", (.36, .7), toma("eclipse.jpg", (h(1.5, 1.1), h(1.62, 1.2)), contraste=1.2)))
    P.append(palabra(13, "TI", (.3, .6), toma("sol_orilla.mp4", (1.05, 1.12), contraste=1.2), inv=[11, 12]))
    P.append(palabra(82, None, 0, "#000000", sil=perfil((1.0, 1.1), h((.48, .48), (.6, .6)), toma("orion.jpg", (1.0, 1.2), contraste=.95, sat=1.35, rz=[0, 6]), glow="#ff8a3a" if marca else "#3a5cff", glow_r=60, glow_k=.55,
                                                          eco={"n": 4, "dx": h(-.035, -.03), "s": .05, "alpha": .5, "linea": True, "fill": "#ff7a1a" if marca else "#6f8cff"}), tout={"type": "fadeout", "frames": 26}))
    n = [p["dur"] for p in P]
    ini = lambda k: sum(n[:k])
    tot = sum(n)
    iGal, iFin = 15, len(P) - 1
    gfx = [{"type": "sx_hud", "start": 0, "dur": tot - 20, "tl": ["AI LAB SCHOOL", "TIJUANA · 2026"] if marca else ["POLVO DE ESTRELLAS", "PRUEBA 01 · 2026"],
            "tr": ["APRENDE IA", "HACIENDO"] if marca else ["SILUETAS", "TOMA 3"], "logo": not marca, "bc": [], "size": h(.0215, .024)},
           {"type": "sx_frase", "start": ini(iGal) + 8, "dur": n[iGal] - 8, "text": "y todo lo que soltaron cruzó el espacio", "y": h(.86, .7), "size": h(.05, .056), "color": AMAR, "wipe": 6},
           {"type": "sx_frase", "start": ini(iFin) + 14, "dur": 48, "text": "llevas el cielo por dentro", "y": h(.88, .74), "size": h(.05, .056), "color": AMAR, "wipe": 6}]
    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 30, "finish": FIN, "shots": P, "captions": [], "gfx": gfx}


def boceto(V):
    """Segundo ejemplo, dibujado por código salvo las figuras: boceto técnico, cuadrícula con farol y cono de luz."""
    h = lambda x, y: y if V else x
    astro = lambda x, y, alto, rot=0, n=1, **k: dict({"mate": "src/astronauta_%d.png" % n, "x": x, "y": y, "h": alto, "rot": rot}, **k)
    B = lambda dur, kind, style, **k: dict({"scene": "sx_boceto", "dur": dur, "look": "none", "kind": kind, "style": style}, **k)
    cae = [astro(.5, h(.5, .46), h(.5, .42), 160, 2, spin=1.2)]
    P = [B(12, "pendulo", "lapiz", finish=FIN_CLARO), B(5, "pendulo", "plano"), B(8, "dispositivo", "plano"),
         {"scene": "sx_figuras", "dur": 14, "look": "none", "mode": "tinta", "figs": cae, "smear": 110, "finish": FIN_CLARO},
         {"scene": "sx_figuras", "dur": 14, "look": "none", "mode": "blanca", "figs": cae, "smear": 110},
         {"scene": "sx_cuadricula", "dur": 24, "look": "none", "mode": "noche"}, {"scene": "sx_cuadricula", "dur": 8, "look": "none", "mode": "dia", "finish": FIN_CLARO},
         {"scene": "sx_cono", "dur": 40, "look": "none", "text": "observa", "type_frames": 12, "mate": "src/astronauta_1.png", "h": h(.42, .36), "rot": 25, "spin": -.5, "inv": [30, 31, 32]},
         B(9, "calculadora", "papel", finish=FIN_CLARO)]
    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 30, "finish": FIN, "shots": P, "captions": [],
            "gfx": [{"type": "sx_hud", "start": 0, "dur": sum(p["dur"] for p in P), "tl": ["CUADERNO", "PRUEBA 02 · 2026"], "tr": ["BOCETOS", "TOMA 1"], "bc": [], "size": h(.0215, .024)}]}


for F in ([a.formato] if a.formato else ["16:9", "9:16"]):
    V = F == "9:16"
    for pre, e in (("edl", montar(V, False)), ("edl_ailab", montar(V, True)), ("edl_b", boceto(V))):
        n = pre + ("_916" if F == "9:16" else "") + ".json"
        json.dump(e, open(os.path.join(HERE, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = sum(p["dur"] for p in e["shots"])
        print(n, F, len(e["shots"]), "planos,", t, "cuadros =", round(t / 30, 1), "s")
