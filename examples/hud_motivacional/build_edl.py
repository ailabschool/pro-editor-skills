"""«Lo que la cámara no graba», 25 s a 24 fps: una peleadora entre neones, un marco de cámara y ocho palabras rojas.
La idea manda sobre el adorno: DENTRO del marco van las palabras de lo que la cámara graba; AFUERA, las de lo que no.
    python3 build_edl.py                    -> edl.json      (16:9)
    python3 build_edl.py --formato 9:16     -> edl_916.json  (9:16, recompuesto: marco de pie y palabras arriba y abajo)
    python3 build_edl.py ailab [--formato 16:9]  -> edl_ailab.json / edl_ailab_169.json  (corte de 11 s, naranja y cierre con llamado)
    python3 ../../kit/proedit.py edl.json salida.mp4
Para tu video cambia los clips, sus segundos de entrada y las palabras. Lo demás son las medidas del estilo."""
import json, sys

ROJO, MARCO = "#ff1f1f", "#c93311"
# un solo etalonaje para clips de luces distintas: negros cerrados, morado hacia acero, rojo vivo
LOOK = {"stops": [[0, "#010103"], [.22, "#0a0e22"], [.5, "#3d2c4e"], [.78, "#e07a62"], [1, "#fff0e4"]], "mix": .30, "gamma": .98}
ALBA = {"stops": [[0, "#04060a"], [.30, "#0c4452"], [.58, "#b8653a"], [.82, "#f7a452"], [1, "#ffe6b8"]], "mix": .62, "gamma": 1.12}
FIN = {"vignette": .30, "grain": .026, "bloom": .16, "soft": .12, "ca": .0008, "cap": 1.0, "contrast": 1.20, "pivot": .30, "saturation": 1.04}

def toma(src, dur, ini=0.0, s=(1.0, 1.05), x=0, y=0, **k):
    """Plano filmado a cuadro completo con un empuje leve."""
    return dict({"src": f"src/{src}.mp4", "in": ini, "dur": dur, "look": LOOK, "cam": {"s": list(s), "x": x, "y": y, "ease": "out" if isinstance(x, list) else "linear"}}, **k)

def pal(*ps, **k):
    return dict({"type": "hm_palabras", "start": 0, "dur": 400, "palabras": list(ps)}, **k)

BLANCO = {"color": "#ffffff"}                              # sobre piel, top rojo o silueta encendida el rojo no se lee: ahí la palabra va en blanco

def pieza(v=False):
    F = lambda h, vv: vv if v else h
    X = lambda x: x if not v else x
    fr = {"src": "src/p_frente.mp4", "look": LOOK, "speed": .62, "s": F(1.04, 1.0), "x": F(.5, .52), "y": F(.5, .5)}
    fr_p = {k: fr[k] for k in ("src", "speed", "s", "x", "y")}
    S = []
    # 1 · gancho: ella de frente bajo el neón; su silueta se enciende, se llena de otra toma o de rojo plano (golpes de 1 a 3 cuadros)
    S.append({"scene": "hm_silueta", "dur": 35, "fondo": fr, "persona": dict(fr_p, matte="src/p_frente_mate.mp4", cover=True), "persona_look": LOOK,
              "eventos": [[11, 12, "blanco"], [12, 13, "negro"], [13, 16, "clip", {"src": "src/p_venda.mp4", "s": 1.1, "in": .3, "gain": 1.25}],
                          [19, 20, "negro"], [20, 21, "blanco"], [21, 24, "color", "#e63026"], [24, 27, "clip", {"src": "src/p_golpe2.mp4", "s": 1.0, "gain": 1.2}],
                          [27, 28, "blanco"], [29, 30, "negro"], [30, 33, "color", "#e63026"], [33, 36, "clip", {"src": "src/p_herida.mp4", "s": F(1.0, 1.1), "in": .2}]],
              "gfx": [pal(F({"t": "lo que la cámara", "x": .185, "y": .60, "size": .036, "fijo": True}, {"t": "lo que la cámara", "x": .5, "y": .655, "size": .026, "fijo": True}),
                          F({"t": "no graba", "x": .835, "y": .60, "size": .036, "in": 12}, {"t": "no graba", "x": .5, "y": .705, "size": .026, "in": 12}), **F({}, BLANCO))]})
    # 2 · ráfaga: manos, venda, herida, sudor. Cada corte es otra imagen
    S += [toma("p_venda", 10, .15, (1.0, 1.06), F(0, .1)), toma("p_guante", 6, .55, (1.05, 1.08)), toma("p_herida", 10, .25, (1.0, 1.05), F(0, .25)),
          toma("p_sudor", 7, F(.35, 0), (1.0, 1.03)), toma("p_golpe1", 5, .3, (1.05, 1.1)), dict(toma("p_golpe2", 5, .15, (1.02, 1.08)), accent=["white"]),
          toma("p_perfil", 13, 1.6, (1.0, 1.04), F(0, .1))]
    # 3 · el marco: adentro lo que se graba, afuera lo que no
    if not v:
        P = [("fuerza", .345, .405, .032, 0, 15, [.27, .25, .062], 80, "s"), ("enfoque", .660, .345, .030, 0, 15, [.70, .34, .070], 80, "s"),
             ("técnica", .335, .690, .033, 0, 15, [.24, .70, .064], 80, "s"), ("ritmo", .690, .600, .031, 0, 15, [.60, .68, .052], 80, "s"),
             ("miedo", .098, .300, .050, 44, None, [-.10, -.04, .26], 34, "out"), ("sueño", .905, .420, .050, 60, None, [1.10, -.02, .28], 36, "out"),
             ("dudas", .100, .690, .050, 76, None, [-.12, 1.02, .26], 34, "out"), ("otra vez", .902, .800, .046, 92, None, [1.12, 1.04, .22], 34, "out")]
    else:
        P = [("fuerza", .25, .345, .019, 0, 15, [.25, .30, .034], 80, "s"), ("enfoque", .75, .325, .018, 0, 15, [.74, .36, .036], 80, "s"),
             ("técnica", .25, .575, .019, 0, 15, [.24, .62, .034], 80, "s"), ("ritmo", .77, .545, .018, 0, 15, [.66, .60, .030], 80, "s"),
             ("miedo", .24, .158, .031, 44, None, [-.2, .02, .13], 34, "out"), ("sueño", .76, .158, .031, 60, None, [1.2, .02, .14], 36, "out"),
             ("dudas", .24, .755, .031, 76, None, [-.2, 1.0, .13], 34, "out"), ("otra vez", .74, .755, .029, 92, None, [1.2, .98, .12], 34, "out")]
    palabras = [{"t": t, "x": x, "y": y, "size": z, "in": n, "desde": d, "viaje": vj, "curva": c, **({"sale": sa} if sa else {})} for t, x, y, z, n, sa, d, vj, c in P]
    S.append({"scene": "hm_hud", "dur": 142, "interior": {"src": "src/p_sentada.mp4", "look": LOOK, "speed": .95, "in": .2, "s": F([1.0, 1.10], [1.0, 1.08]), "frames": 150, "x": F(.5, .56), "y": .47, "gain": 1.34},
              "ancho": F([.7676, .6213], [.92, .84]), "ancho_intro": F(.80, .96), "aspecto": F(1.78, 1.16), "centro": F([.501, .495], [.5, .457]), "tau": 29, "intro": 15,
              **({"etq_size": .0125} if v else {}), "intro_patron": [0, .35, .8, .85, .6, .75, .45, .5, .95, .8, .55, .7, .8, .55, .2], "intro_lente": [4, 5, 10],
              "color_marco": MARCO, "color": ROJO, "font": "bold", "palabras": palabras,
              "destellos": [[121, 4, 3], [123, 5, 2], [125, 6, 3], [127, 7, 3]],
              "etiquetas": {"tc": [5, 40, 12, 0], "rec": 27, "clip": "TOMA 38", "tarjeta": ["12", "min"], "formato": "4K · 24", "vivo": F("Vista en vivo:", "En vivo:")},
              "zoom": 13, "zoom_foco": F([.5, .24], [.5, .28])})
    # 4 · respiro: levanta la mirada. Sin texto
    S.append(toma("p_mirada", 38, .3, (1.0, 1.05), F(0, .1), tin={"type": "zoom", "frames": 4, "amt": .4}))
    # 5 · el rostro se rompe en franjas y se vuelve a armar
    S.append({"scene": "hm_rebanadas", "dur": 64, "base": {"src": "src/p_rostro.mp4", "in": .5, "speed": .55, "look": dict(LOOK, gamma=1.32), "s": F(1.0, 1.0), "x": F(.5, .56), "y": .5}, "foco": F([.56, .46], [.45, .42]),
              "desfase": 11, "tin": {"type": "hm_losetas", "frames": 11, "cols": 3, "rows": 3}})
    # 6 · túnel: las mil repeticiones, en fotos del mismo rodaje
    lento = dict(fr_p, speed=.10, **{"in": .42})
    S.append({"scene": "hm_tunel", "dur": 68, "base": F(dict(fr, speed=.10, **{"in": .42}), None),
              "persona": F(dict(lento, matte="src/p_frente_mate.mp4", cover=True), dict(src="src/p_frente.mp4", matte="src/p_frente_mate.mp4", speed=.10, h=.60, x=.5, y=.70, **{"in": .42})), "persona_look": LOOK,
              "tarjetas": [f"src/t_{k:02d}.jpg" for k in range(1, 15)], "destello": 1, "arranque": 20, "bn_desde": 50, "oscuro": .80, "capas": 5, "borde": 0,
              **F(dict(cols=9, filas=5, paso_x=.78, paso_y=.9, alto=.50, brillo=.55), dict(cols=7, filas=9, paso_x=1.0, paso_y=.55, alto=.28, brillo=.58, hueco=.20, cy=.46)),
              "gfx": [pal(*F([{"t": "mil veces", "x": .5, "y": .86, "size": .040, "in": 26, "out": 50}], [{"t": "mil veces", "x": .5, "y": .75, "size": .028, "in": 26, "out": 50}]), **BLANCO)]})
    # 7 · golpes a cámara
    S += [dict(toma("p_golpe3", 7, .1, (1.0, 1.1)), accent=["white"]), toma("p_reja", 9, .3, (1.0, 1.06), F(0, -.1)), toma("p_puno", 7, .35, (1.0, 1.06)),
          dict(toma("p_golpe1", 6, .85, (1.05, 1.12)), accent=["invert"]), toma("p_calienta", 9, 1.55, (1.0, 1.05), F(0, .1)), toma("p_golpe4", 6, .3, (1.05, 1.1))]
    # 8 · blanco y negro: la cámara busca los ojos
    S.append({"scene": "hm_cara_codigo", "dur": 30, "base": {"src": "src/p_mirada.mp4", "in": 1.9, "speed": .8, "s": F(1.0, 1.0), "x": F(.5, .47), "y": .5},
              "caja": F({"x": [.56, .543], "y": [.446, .29], "w": .13, "h": .185}, {"x": [.80, .66], "y": [.446, .29], "w": .36, "h": .13}), "contraste": 1.3, "suave": .001})
    # 9 · se apaga la cámara
    S.append({"scene": "hm_hud", "dur": 30, "interior": {"src": "src/p_perfil.mp4", "look": LOOK, "in": 1.9, "s": 1.0, "x": F(.5, .60), "y": .5, "gain": 1.25},
              "ancho": F([.64, .6213], [.86, .84]), "aspecto": F(1.78, 1.16), "centro": F([.501, .495], [.5, .457]), "tau": 20, "intro": 0, **({"etq_size": .0125} if v else {}),
              "color_marco": MARCO, "color": ROJO, "palabras": [], "apaga": 9,
              "etiquetas": {"tc": [5, 52, 58, 0], "rec": 771, "clip": "TOMA 39", "tarjeta": ["0", "min"], "formato": "4K · 24", "vivo": F("Vista en vivo:", "En vivo:")}})
    S.append({"src": "black", "color": "#000000", "dur": 9, "clean": True})
    # 10 · nadie graba: de espaldas, todavía en el ring
    es = {"src": "src/p_espalda.mp4", "in": .3, "speed": .9, "s": F(1.05, 1.0), "x": F(.5, .50), "y": .5}
    S.append({"scene": "hm_silueta", "dur": 30, "fondo": dict(es, look=LOOK), "persona": dict(es, matte="src/p_espalda_mate.mp4", cover=True), "persona_look": LOOK, "tono": .40})
    # 11 · amanece. Termina de estirar, sale corriendo de cuadro y queda el cielo
    S.append(toma("p_amanece", 63, .05, (1.0, 1.03), F(0, [-.25, -.95]), look=ALBA, finish=dict(FIN, grain=.045, contrast=1.08), gfx=[pal(F({"t": "y sigue", "x": .20, "y": .235, "size": .052, "in": 22}, {"t": "y sigue", "x": .5, "y": .235, "size": .036, "in": 32}))]))
    return S

def edl(v=False, ailab=False):
    s = pieza(v)
    if ailab:                                                   # corte corto: gancho, ráfaga, marco y cierre
        N = "#ff7a1a"
        s = json.loads(json.dumps(s[:9]).replace(ROJO, N).replace("#e63026", N).replace(MARCO, N))
        for p in s:
            for g in p.get("gfx", []):
                if g["type"] == "hm_palabras":
                    g.update(color=g.get("color", N), font="black")
            if p.get("scene") == "hm_hud":
                p.pop("zoom"); p.update(apaga=9, font="black")
        s.append({"src": "black", "color": "#000000", "dur": 72, "clean": True, "gfx": [
            {"type": "hm_palabras", "start": 0, "dur": 72, "color": N, "font": "black", "palabras": [{"t": "comenta «IA»", "x": .5, "y": .47, "size": .034 if v else .06, "in": 4}]},
            {"type": "title", "text": "y síguenos: AI Lab School", "x": .5, "y": .53 if v else .57, "size": .018 if v else .032, "weight": "SemiBold", "start": 14, "dur": 58}]})
    return {"w": 1080 if v else 1920, "h": 1920 if v else 1080, "fps": 24, "finish": FIN, "shots": s}

if __name__ == "__main__":
    f = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    if "ailab" in sys.argv:
        v = f != "16:9"; out = "edl_ailab.json" if v else "edl_ailab_169.json"; e = edl(v, True)
    else:
        v = f == "9:16"; out = "edl_916.json" if v else "edl.json"; e = edl(v)
    json.dump(e, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(out, sum(s["dur"] for s in e["shots"]) / 24)
