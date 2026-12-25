"""Genera los EDL del ejemplo «siluetas y tipografía experimental» (30 fps, 16:9 y 9:16).

  python3 ../../kit/material.py .         -> baja y corta las tomas filmadas (una sola vez)
  python3 build_edl.py                    -> edl*.json (principal), edl_ailab*.json (marca) y edl_b*.json (bocetos), en los dos formatos
  python3 build_edl.py --formato 16:9     -> solo los horizontales      (--formato 9:16: solo los verticales)
  python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8

Texto propio: el hierro de la sangre se formó en estrellas. Cada fila es un plano; `h(a, b)` = valor en 16:9 y en 9:16.
La regla del estilo: gente filmada a contraluz, tres etalonajes (brasa, noche y plata) y una palabra por golpe que se
rellena con el negativo de lo que tiene detrás, sin color. El único negativo a color es el de «TU».
"""
import json, os, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--formato", choices=["16:9", "9:16"])
a = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
FIN = {"vignette": .18, "grain": .05, "bloom": .22, "soft": .3, "ca": .0016, "cap": 1.0}
FIN_CLARO = dict(FIN, bloom=0, vignette=.12, grain=.04)
PULSO = 16                                       # cuadros por golpe (112.5 por minuto): todos los planos son múltiplos de 2


def montar(V, marca):
    h = lambda x, y: y if V else x
    W, H = (1080, 1920) if V else (1920, 1080)
    HUESO, PAPEL, TINTA = "#f4f1ea", "#e7e1d6", "#0b0b0d"
    FRASE = {"font": "bold", "color": "#f4f1ea", "wipe": 6}                  # frase chica: recta y en hueso, como las palabras
    # tres etalonajes y nada más. En la versión de marca, la noche también es brasa
    BRASA = {"stops": [[0, "#030101"], [.2, "#1d0803"], [.52, "#a23d0b"], [.8, "#f6a850"], [1, "#fff1da"]]}
    NOCHE = BRASA if marca else {"stops": [[0, "#010307"], [.2, "#061129"], [.55, "#1c4684"], [.85, "#a3c4ea"], [1, "#f3f8fd"]]}
    MANOS = {"stops": [[0, "#fbf8f2"], [.24, "#efeae0"], [.46, "#1a1a1d"], [.6, "#050506"], [1, "#030304"]]}      # sombra sobre pared clara, en negativo
    PLATA = {"stops": [[0, "#030303"], [.5, "#7b7976"], [1, "#fbf8f2"]]}

    def toma(src, ini=0.0, s=(1.0, 1.06), de=(.5, .5), en=(.5, .5), fuente=(1920, 1080), **k):
        """Foto o video con cámara. El punto `de` de la toma (0-1) cae en el punto `en` del cuadro y ahí se queda mientras
        la escala crece; nunca asoma la orilla."""
        s = (s, s) if isinstance(s, (int, float)) else s
        base = max(W / fuente[0], H / fuente[1])
        xs, ys = [], []
        for e in s:
            for (F, C, eje, out) in ((fuente[0], W, 0, xs), (fuente[1], H, 1, ys)):
                r = F * base * e / C                                       # cuántas veces cabe el cuadro en la toma
                v = (en[eje] - .5) - (de[eje] - .5) * r
                lim = max((r - 1) / 2, 0)
                out.append(round(min(max(v, -lim), lim), 4))
        return dict({"type": "foto", "src": "src/" + src, "in": round(ini, 3), "s": list(s), "x": xs, "y": ys}, **k)

    def palabra(dur, text=None, fit=0, bg="#000000", **k):
        """Un plano. Con texto, la letra es hueso y se oscurece donde el fondo brilla (negativo sin color)."""
        d = {"scene": "sx_palabra", "dur": dur, "look": "none", "bg": bg}
        if text:
            d.update(text=text, fit=h(*fit) if isinstance(fit, tuple) else fit, maxh=h(.42, .27))
            if not any(c in k for c in ("fg", "fg_neg", "fg_diff", "outline")):
                d.update(fg_neg=1.15, neg_sat=0, neg_tono=HUESO)
        if marca:
            d["font"] = "mont"
        if k.get("inv"):
            d["inv_sat"] = 0                                                # el destello en negativo también va sin color
        d.update(k)
        return d

    # la persona del sol, recortada de su propia toma: el cielo es claro y ella es negra
    SOL = {"corte": 62, "gana": 9, "llena": True, "quita": [[0, .9, .45, 1]]}

    def persona(ini, alto, x, fill=TINTA, dur=None, **k):
        return dict({"matte": "src/hombre_sol.mp4", "in": round(ini, 3), "clave": SOL, "fino": True, "vaiven": 0, "h": list(alto) if isinstance(alto, tuple) else alto,
                     "x": x, "ancla": [.8, 1.0], "y_bottom": 1.0, "sigue": "der", "fill": fill}, **k)

    P = []
    # 1 · portada: seis imágenes en 40 cuadros, sin letra
    humo = lambda ini, s, look, **k: toma("hombre_humo.mp4", ini, s, de=(h(.74, .69), .5), en=h((.6, .5), (.5, .5)), look=look, **k)
    P.append(palabra(12, bg=humo(1.0, h((1.12, 1.17), (1.0, 1.05)), BRASA, contraste=1.5, pivote=26)))
    P.append(palabra(4, bg=humo(1.4, h(1.17, 1.05), {"stops": [[0, PAPEL], [.5, "#8a857c"], [1, TINTA]]}, contraste=1.5, pivote=26), finish=FIN_CLARO))
    P.append(palabra(6, bg=toma("manos.mp4", .6, (1.0, 1.05), look=MANOS)))
    P.append(palabra(4, bg=toma("chispas_centro.mp4", .2, h(1.0, 1.0), look=BRASA, contraste=1.2)))
    P.append(palabra(6, bg=toma("pecho_cerca.mp4", .3, (1.0, 1.05), de=h((.5, .5), (.45, .5)), contraste=1.25, pivote=70, sat=.56)))
    P.append(palabra(8, bg=toma("foco_brazos.mp4", 1.2, (1.0, 1.06), de=(.5, .5), look=NOCHE, contraste=1.7, pivote=10)))

    # 2 · una palabra por golpe
    sol = lambda ini, s, **k: toma("hombre_sol.mp4", ini, s, de=h((.5, .5), (.485, .5)), look=BRASA, **k)
    P.append(palabra(20, "TU", (.38, .72), sol(3.4, h((1.0, 1.05), (1.0, 1.04)), contraste=1.15, pivote=14), fg_neg=1.5, neg_sat=.56, inv=[18, 19], inv_sat=0))
    P.append(palabra(20, "SANGRE", (.8, .86), toma("pecho_cerca.mp4", 1.0, (1.02, 1.12), de=h((.5, .5), (.42, .5)), contraste=1.5, pivote=100, sat=.58), fg=HUESO, post=[{"type": "sx_rgb", "start": 0, "dur": 2, "px": 14}]))
    P.append(palabra(16, "TIENE", (.72, .9), toma("manos_cruce.mp4", .6, (1.0, 1.06), look=MANOS), fg_diff=True))
    P.append(palabra(32, "HIERRO", (.78, .84), [toma("chispas_alto.mp4", .2, (1.0, 1.05), look=BRASA, contraste=1.25),
                                                    toma("chispas_centro.mp4", 1.0, (1.1, 1.2), look=BRASA, contraste=1.15) if not V else toma("chispas_alto.mp4", 1.4, (1.3, 1.4), look=BRASA, contraste=1.25)], bg_hold=16, inv=[14, 15], neg_piso=.34))

    # 3 · la misma persona levanta la cara en tres planos seguidos; solo cambian los colores
    t = lambda n: 1.5 + n / 30.0                                           # segundo de la toma: corre de un plano al siguiente
    x = h(.7, .66)
    alto = h((1.0, 1.03), (.86, .88))
    P.append(palabra(24, "NACIÓ", (.84, .92), PAPEL, fg_diff=True, y=h(.47, .47), maxh=h(.42, .24), slide={"from": [-.6], "frames": 12, "drift": .0005}, sil=persona(t(0), alto, x, front=False), finish=FIN_CLARO,
                     deco=[{"type": "punteadas", "fill": TINTA, "ys": h([.075, .925], [.13, .87])}]))
    P.append(palabra(16, bg={"type": "radial", "c0": "#4a1a07", "c1": "#0d0302", "cx": .5, "cy": .45, "r": .75}, sil=persona(t(24), alto[1], x, {"type": "grad_sil", "stops": [[0, "#dd9a45"], [.6, "#cf7f2c"], [1, "#eebb70"]]})))
    # la palabra cabe dentro de la cabeza: ahí ya asoma el cielo del plano que sigue
    P.append(palabra(24, "DENTRO", (.215, .43), PAPEL, fg=HUESO, x=h(.628, .485), y=h(.31, .465), slide={"from": [0], "frames": 1, "drift": -.0011}, sil=persona(t(40), (alto[1], round(alto[1] * 1.03, 3)), x, front=False), finish=FIN_CLARO))

    # 4 · de estrellas
    P.append(palabra(8, "DE", (.255, .52), toma("foco_cerca.mp4", 1.0, (1.0, 1.04), de=(.5, .5), look=PLATA, contraste=1.8, pivote=10), fg_diff=True, inv=[6, 7]))
    P.append(palabra(36, h("ESTRELLAS", ["ESTRE", "LLAS"]), (.82, .84), gap=.1, maxh=h(.42, .22),
                     bg=[toma("noche_azul.mp4", .5, (1.05, 1.1), look=NOCHE, contraste=2.6, pivote=18), toma("sol_superficie.mp4", .3, (1.0, 1.06), fuente=(1280, 720), look=BRASA, contraste=.82),
                         toma("via_lactea.mp4", 1.0, (1.1, 1.16), look=NOCHE, contraste=1.9, pivote=30)], bg_hold=12, inv=[12, 24]))

    # 5 · figuras luminosas: el mismo bailarín en otros momentos de su toma
    ROJO = {"canal": "r", "corte": 120, "gana": 3}
    def baila(ini, xx, yy, alto, rot, spin, dy=0, caja=(.36, .28, .66, .9)):
        return {"mate": "src/bailarin_rojo.mp4", "in": ini, "speed": .7, "clave": ROJO, "caja": list(caja), "x": xx, "y": yy, "h": alto, "rot": rot, "spin": spin, "dy": dy}
    figs = [baila(1.0, h(.5, .5), h(.52, .47), h(.52, .5), 8, .15, -.0006), baila(3.0, h(.17, .2), h(.3, .24), h(.3, .24), -52, .4), baila(5.2, h(.84, .82), h(.27, .21), h(.26, .2), 70, -.45),
            baila(6.0, h(.26, .22), h(.8, .74), h(.24, .19), 128, .35), baila(2.0, h(.77, .8), h(.76, .7), h(.32, .24), -24, -.3)]
    luz = {"x": .5, "y": h(.16, .2), "r": h(.5, .6), "c0": "#c8440c"}
    P.append({"scene": "sx_figuras", "dur": 28, "look": "none", "mode": "glow", "figs": figs, "light": luz, "color": "#ffe9b8", "glow": "#f29a34"})
    P.append({"scene": "sx_figuras", "dur": 12, "look": "none", "mode": "tinta", "figs": [dict(f, **{"in": f["in"] + .65}) for f in figs], "blur": 1.6, "spot": [.5, h(.16, .2), .05, .8], "finish": FIN_CLARO})

    # 6 · que ya murieron
    cae = lambda ini, s, **k: toma("cae.mp4", ini, s, de=(.5, .74), en=(.5, h(.72, .66)), look=PLATA, contraste=1.5, pivote=8, **k)
    P.append(palabra(24, bg=cae(.3, h((1.0, 1.06), (1.0, 1.05)), speed=2.0), label={"text": "que ya", "size": h(.06, .066), "x": .5, "y": h(.3, .34), "color": HUESO, "type_frames": 8}))
    P.append(palabra(44, h("MURIERON", ["MURIE", "RON"]), (.84, .84), gap=.1, y=h(.4, .36), maxh=h(.42, .22), bg=cae(3.0, h((1.25, 1.34), (1.1, 1.16))), fx={"gain": [1.0, .55]}, inv=[0, 1]))

    # 7 · respiro: la frase chica cruza cuatro planos
    P.append(palabra(36, bg=toma("brazos_luz.mp4", .5, (1.0, 1.06), look=NOCHE, contraste=2.1, pivote=14), deco=[dict(toma("chispas_lluvia.mp4", .5, 1.0, look=BRASA), type="luz", alpha=.8)]))
    P.append(palabra(16, bg=toma("corredora.mp4", .4, h((1.4, 1.46), (1.1, 1.15)), de=(.57, .42), look=NOCHE, contraste=1.15, pivote=52)))
    P.append(palabra(16, bg=toma("via_lactea.mp4", 3.0, (1.25, 1.32), look=NOCHE, contraste=1.9, pivote=30)))
    P.append(palabra(20, bg=toma("foco_brazos.mp4", 2.0, (1.0, 1.05), look=BRASA, contraste=1.7, pivote=10)))

    # 8 · hoy laten en ti
    pared = toma("perfil_neon.mp4", .4, (1.0, 1.05), de=h((.5, .5), (.62, .5)), look=NOCHE, contraste=1.1, pivote=20)
    # en 16:9 la palabra está en la pared de luz y ella pasa por delante; en vertical ella llena el cuadro y la palabra va encima
    P.append(palabra(16, "HOY", (.66, .9), pared, fg=HUESO, y=h(.5, .6), **({} if V else {"contraluz": 46})))
    late = [[0, 1.0], [4, 1.1], [9, 1.0], [12, 1.05], [16, 1.0], [20, 1.1], [25, 1.0], [28, 1.05], [32, 1.0]]
    P.append(palabra(40, "LATEN", (.78, .86), toma("pecho_abre.mp4", .85, (1.0, 1.08), de=h((.5, .5), (.46, .5)), contraste=1.45, pivote=80, sat=.58), fg=HUESO, pulso=late))
    P.append(palabra(8, "EN", (.27, .52), toma("corredora.mp4", 1.6, (1.12, 1.16), de=(.58, .45), look=PLATA, contraste=1.35, pivote=50), fg_diff=True))
    P.append(palabra(20, "TI", (.3, .6), sol(4.0, h((1.06, 1.1), (1.04, 1.08)), contraste=1.15, pivote=14), fg=HUESO, inv=[18, 19]))
    P.append(palabra(88, bg="#020203", sil=persona(2.0, h((1.04, 1.12), (.88, .94)), h((.66, .64), (.64, .62)), toma("via_lactea.mp4", 0, (1.0, 1.14), look=NOCHE, contraste=2.5, pivote=24), speed=.75, glow="#ff8a3a" if marca else "#5b8be0", glow_r=50, glow_k=.6), tout={"type": "fadeout", "frames": 26}))

    n = [p["dur"] for p in P]
    ini = lambda k: sum(n[:k])
    tot = sum(n)
    iRes = next(k for k, p in enumerate(P) if p.get("bg") and isinstance(p["bg"], dict) and p["bg"].get("src") == "src/brazos_luz.mp4")
    iFin = len(P) - 1
    gfx = [{"type": "sx_hud", "start": 0, "dur": tot - 30, "tl": ["AI LAB SCHOOL", "TIJUANA · 2026"] if marca else ["POLVO DE ESTRELLAS", "Fe · 26"],
            "tr": ["APRENDE IA", "HACIENDO"] if marca else ["SILUETAS", "TOMA 3"], "logo": False, "bc": [], "size": h(.0205, .022)},
           dict(FRASE, type="sx_frase", start=ini(iRes) + 6, dur=sum(n[iRes:iRes + 4]) - 6, text="y todo lo que soltaron cruzó el espacio", y=h(.865, .7), size=h(.042, .05), sombra=.7, sombra_r=8),
           dict(FRASE, type="sx_frase", start=ini(iFin) + 16, dur=50, text="llevas el cielo por dentro", x=.17, y=h(.5, .27), size=h(.042, .05))]
    return {"w": W, "h": H, "fps": 30, "finish": FIN, "shots": P, "captions": [], "gfx": gfx}


def boceto(V):
    """Segundo ejemplo, dibujado por código salvo las figuras: boceto técnico, cuadrícula con farol y cono de luz."""
    h = lambda x, y: y if V else x
    FINB = {"vignette": 0, "grain": .035, "bloom": .3, "soft": .3, "ca": .0016, "cap": 1.0}
    CLARO = dict(FINB, bloom=0)
    astro = lambda x, y, alto, rot=0, n=1, **k: dict({"mate": "src/astronauta_%d.png" % n, "x": x, "y": y, "h": alto, "rot": rot}, **k)
    B = lambda dur, kind, style, **k: dict({"scene": "sx_boceto", "dur": dur, "look": "none", "kind": kind, "style": style}, **k)
    cae = [astro(.5, h(.5, .46), h(.5, .42), 160, 2, spin=1.2)]
    P = [B(12, "pendulo", "lapiz", finish=CLARO), B(5, "pendulo", "plano"), B(8, "dispositivo", "plano"),
         {"scene": "sx_figuras", "dur": 14, "look": "none", "mode": "tinta", "figs": cae, "smear": 110, "finish": CLARO},
         {"scene": "sx_figuras", "dur": 14, "look": "none", "mode": "blanca", "figs": cae, "smear": 110},
         {"scene": "sx_cuadricula", "dur": 24, "look": "none", "mode": "noche"}, {"scene": "sx_cuadricula", "dur": 8, "look": "none", "mode": "dia", "finish": CLARO},
         {"scene": "sx_cono", "dur": 40, "look": "none", "text": "observa", "type_frames": 12, "mate": "src/astronauta_1.png", "h": h(.42, .36), "rot": 25, "spin": -.5, "inv": [30, 31, 32]},
         B(9, "calculadora", "papel", finish=CLARO)]
    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 30, "finish": FINB, "shots": P, "captions": [],
            "gfx": [{"type": "sx_hud", "start": 0, "dur": sum(p["dur"] for p in P), "tl": ["CUADERNO", "PRUEBA 02 · 2026"], "tr": ["BOCETOS", "TOMA 1"], "bc": [], "size": h(.0215, .024)}]}


for F in ([a.formato] if a.formato else ["16:9", "9:16"]):
    V = F == "9:16"
    for pre, e in (("edl", montar(V, False)), ("edl_ailab", montar(V, True)), ("edl_b", boceto(V))):
        n = pre + ("_916" if F == "9:16" else "") + ".json"
        json.dump(e, open(os.path.join(HERE, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        t = sum(p["dur"] for p in e["shots"])
        print(n, F, len(e["shots"]), "planos,", t, "cuadros =", round(t / 30, 1), "s")
