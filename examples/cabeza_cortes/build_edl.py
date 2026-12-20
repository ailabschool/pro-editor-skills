"""Reconstrucción de «cabeza parlante con cortes de apoyo» (ref. DbDyLzSRqMI) — 4 tramos con sus tiempos exactos:
A 16.417–33.333 s · B 40.958–47.75 s · C 53.875–55.042 s · D 72.875–73.417 + 73.958–74.458 s  (622 cuadros, 24 fps, 1440×1080).
Material de dominio público en src/ (ver CREDITS.md); textos propios en español.
Uso: python3 build_edl.py && python3 ../../kit/proedit.py edl.json out.mp4   (o --still N out.png)
     python3 build_edl.py --formato 16:9  -> edl_169.json (1920×1080)   |   --formato 9:16 -> edl_916.json (1080×1920)
En 9:16 cambian las posiciones (F(nativo, vertical)): lo que iba lado a lado se apila y el texto queda en el área segura."""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["4:3", "16:9", "9:16"], default="4:3")
FMT = _ap.parse_args().formato
WH = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"4:3": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
V = FMT == "9:16"

def F(nat, v):
    """Valor según formato: nativo/16:9 o vertical."""
    return v if V else nat

BLANCO, OSCURO, ROJO = "#ffffff", "#141414", "#dc2d21"
SUB = 0.084          # tamaño del subtítulo (fracción del alto): «l» = 0.052 H, x-height 0.035 H medidas
Y_CAB = 0.718        # alto del subtítulo sobre la persona (centro)
HEAD = "src/conferencista_grand_design.mp4"

def T(t, at=0, until=None, x=.5, y=Y_CAB, size=SUB, color=BLANCO, kind="black", **kw):
    d = {"t": t, "at": at, "x": x, "y": y, "size": size, "color": color, "kind": kind}
    if until is not None:
        d["until"] = until
    if color != BLANCO:
        d.setdefault("shadow", 0)
    d.update(kw)
    return d

def texto(*items, **kw):
    g = {"type": "cc_texto", "start": 0, "items": list(items)}
    g.update(kw)
    return g

def sec(*words, y=Y_CAB, x=.5, size=SUB, color=BLANCO, end=None):
    """Subtítulo que se reemplaza: words = [(texto, cuadro), ...]; cada uno dura hasta el siguiente."""
    out = []
    for j, (w, f) in enumerate(words):
        nx = words[j + 1][1] if j + 1 < len(words) else end
        out.append(T(w, f, nx, x=x, y=y, size=size, color=color))
    return out

def head(dur, t_in, s=1.0, gfx=(), **kw):
    d = {"scene": "cc_cabeza", "src": HEAD, "in": t_in, "s": s, "dur": dur, "look": "none", "gfx": list(gfx)}
    d.update(kw)
    return d

def img(src, dur, cam, gfx=(), **kw):
    d = {"src": src, "dur": dur, "cam": cam, "look": "none", "gfx": list(gfx)}
    d.update(kw)
    return d

shots = []
# ---------------- TRAMO A (16.417 – 33.333 s)
shots.append({"scene": "cc_negativo_numero", "dur": 31, "img": "src/pintura_cielo_tiepolo.jpg", "crop": [.05, .08, .95, .92],
              "numero": "1956", "at": 6, "size": .56, "y": .53, "tracking": -0.07, "kind": "black",
              "planeta": "src/tierra_nasa_as08.jpg", "planeta_crop": [.50, .22, .78, .52], "planeta_x": .66, "planeta_h": .5,
              "look": "none", "gfx": [texto(T("El año es", 0, None, y=F(.235, .35), size=.082), T("y", 26, None, y=F(.80, .70)))]})
shots.append({"scene": "cc_papel", "dur": 15, "look": "none",
              "capas": [{"img": "src/grabado_retrato_pirckheimer.jpg", "crop": [.08, .03, .58, .68], "box": F([.44, .5, .37, None], [.5, .45, .5, None]), "sombra": 0}],
              "gfx": [texto(T("este señor", 0, None, x=F(.30, .5), y=F(.69, .72))),
                      {"type": "cc_flecha", "start": 7, "x": F(.17, .07), "y": F(.53, .5), "size": F(.085, .12)}]})
shots.append({"scene": "cc_papel", "dur": 30, "look": "none",
              "capas": [{"img": "src/grabado_retrato_pirckheimer.jpg", "crop": [.06, .07, .60, .52], "box": F([.29, .53, .62, None], [.5, .32, .6, None]),
                         "sombra": 0, "mezcla": "multiplicar"}],
              "gfx": [texto(T("bautiza", 0, None, x=F(.60, .2), y=F(.37, .585), color=OSCURO, anchor="l"),
                            T("la", 8, None, x=F(.59, .19), y=F(.465, .64), color=OSCURO, anchor="l"),
                            T("inteligencia", 12, None, x=F(.60, .2), y=F(.56, .695), color=ROJO, anchor="l"),
                            T("artificial.", 22, None, x=F(.62, .22), y=F(.655, .75), color=OSCURO, anchor="l"))]})
shots.append({"scene": "cc_papel", "dur": 29, "look": "none", "papel": "#e4e2e3",
              "capas": [{"img": "src/grabado_imprenta_nova_reperta.jpg", "box": F([.70, .62, 2.3, None], [.9, .6, 3.2, None]), "sombra": 0, "mezcla": "multiplicar",
                         "pasos": F([[4, [.42, .40, 1.7, None]], [8, [.5, .5, 1.04, None]]], [[4, [.3, .42, 2.2, None]], [8, [.5, .5, 1.3, None]]])}],
              "gfx": [texto(T("Una idea", 10, None, x=F(.78, .5), y=F(.22, .2), color=OSCURO))]})
shots.append(img("src/grabado_taller_nova_reperta.jpg", 12, {"s": [1.55, 1.6], "x": [.12, .12], "y": [.05, .05]},
                 [texto(T("aprender,", 0, None, x=F(.44, .5), y=F(.37, .4)))]))
shots.append(img("src/imprenta_making_books.mp4", 16, {"s": [1.05, 1.08]}, [texto(T("máquinas", 0, None, y=.60))], **{"in": 0.4}))
shots.append(img("src/pintura_segadores_bruegel.jpg", 14, {"s": [1.0, 1.02]}, [texto(T("que piensan", 0, None, x=F(.37, .5), y=.40))]))
shots.append(img("src/pintura_segadores_bruegel.jpg", 20, {"s": [2.1, 2.14], "x": [.22, .22], "y": [-.42, -.42]},
                 [texto(T("como nosotros", 0, None, x=F(.55, .5), y=.40))]))
shots.append(head(3, 0.5, 1.18, [texto(T("a una escala", 1, None))]))                              # empuje seco de 3 cuadros
shots.append(head(47, 0.5 + 3 / 24, 1.0, [texto(*sec(("a una escala", 0), ("que el mundo", 12), ("nunca había", 22), ("visto", 30), ("antes.", 36)))]))
shots.append(img("src/grabado_taller_nova_reperta.jpg", 25, {"s": [1.04, 1.08]},
                 [texto(T("En", 0, None, x=F(.34, .27), y=.365), T("70", 11, None, x=F(.58, .57), y=.37, size=.19), T("años,", 19, None, x=F(.57, .56), y=F(.445, .455)))]))
X100, Y100, YALU = F(.19, .22), F(.645, .60), F(.68, .635)
ZONA = F([.05, .27, .77, .95], [.06, .40, .80, .93])
shots.append(head(46, 3.0, 1.0, [texto(T("100", 0, None, x=X100, y=Y100, size=.053), T("alumnos", 20, None, x=X100, y=YALU, size=.053),
                                       T("se volvieron", 34, None)),
                                {"type": "cc_libros", "start": 12, "modo": "monton", "n": 7, "cada": 3, "zona": ZONA, "size": .07}]))
shots.append(head(27, 3.0 + 46 / 24, 1.0, [texto(T("100", 0, None, x=X100, y=Y100, size=.053), T("alumnos", 0, None, x=X100, y=YALU, size=.053),
                                                 T("se volvieron", 0, None), T("2.000.000", 0, None, x=F(.955, .93), y=F(.49, .42), size=F(.135, .12), rot=90)),
                                           {"type": "cc_libros", "start": 0, "modo": "monton", "n": 7, "cada": 0, "zona": ZONA, "size": .07},
                                           {"type": "cc_libros", "start": 4, "modo": "chorro", "n": 30, "cada": 1, "zona": [.80, .99, 0, .95],
                                            "size": .075, "vel": .018, "seed": 5}]))
shots.append(head(6, 9.0, 1.0, [texto(T("aprendiendo", 0, None))]))
shots.append({"scene": "cc_papel", "dur": 40, "look": "none",
              "capas": [{"img": "src/mapa_urbano_monte.jpg", "crop": [.30, .14, .70, .62], "box": [.5, .5, .50, .9], "borde": "rasgado", "sombra": .45}],
              "pines": [{"x": x, "y": y, "at": a} for (x, y, a) in [(.47, .40, 17), (.55, .52, 18), (.40, .58, 19), (.60, .36, 19), (.52, .30, 20),
                                                                     (.36, .44, 21), (.63, .60, 21), (.45, .68, 22), (.57, .73, 23), (.33, .30, 23),
                                                                     (.67, .44, 24), (.42, .80, 25), (.61, .82, 26), (.50, .62, 27)]],
              "gfx": [texto(*sec(("aprendiendo", 0), ("y enseñando", 3), ("en todo", 17), ("el mundo.", 25), y=.51))]})
paginas = [("src/periodico_1770_a.jpg", [.27, .52, .32, .93], 1), ("src/manuscrito_hoja_1.jpg", [.50, .50, .34, .93], 5),
           ("src/periodico_1770_b.jpg", [.64, .48, .33, .9], 9), ("src/manuscrito_hoja_2.jpg", [.44, .53, .40, .86], 17),
           ("src/manuscrito_hoja_3.jpg", [.68, .5, .35, .9], 21), ("src/periodico_1770_a.jpg", [.36, .5, .33, .92], 25),
           ("src/manuscrito_hoja_1.jpg", [.56, .51, .30, .9], 29), ("src/manuscrito_hoja_2.jpg", [.47, .5, .36, .84], 34)]
shots.append({"scene": "cc_papel", "dur": 45, "look": "none",
              "capas": [{"img": p, "box": b, "at": a, "sombra": .4} for p, b, a in paginas],
              "gfx": [texto(*sec(("Pero eso", 0), ("también", 9), ("creó", 17), ("un gran", 25), ("problema...", 33), y=.51))]})
# ---------------- TRAMO B (40.958 – 47.75 s)
shots.append({"scene": "cc_articulo", "dur": 18, "look": "none", "img": "src/grabado_retrato_erasmo.jpg", "crop": [.45, .02, .95, .45],
              "cam_s": [1.12, 1.15], "cam_x": [-.10, -.11], "cam_y": [.06, .055], "foco": [.66, .45], "dof": .8,
              "gfx": [{"type": "cc_flecha", "start": 0, "x": F(.58, .06), "y": F(.52, .40), "size": F(.065, .11)},
                      texto(T("este señor", 0, None, x=F(.52, .5), y=F(.60, .70), size=.09, color="#111111"),
                            T("propuso", 7, None, x=F(.51, .5), y=F(.675, .757), size=.09, color="#111111"))]})
shots.append(dict({"scene": "cc_papel", "dur": 26, "look": "none", "cam_s": [1.0, 1.04],
                   "capas": [{"img": "src/grabado_retrato_erasmo.jpg", "crop": [.40, .02, .92, .33], "box": [.5, .5, 1.0, 1.0], "sombra": 0}]},
                  gfx=
                 [texto(T("que", 3, None, x=F(.14, .25), y=F(.25, .22), size=.075), T("era", 3, None, x=F(.14, .25), y=F(.32, .275), size=.075),
                        T("hora", 11, None, x=F(.14, .25), y=F(.395, .33), size=.075), T("de", 19, None, x=F(.14, .25), y=F(.47, .385), size=.075),
                        T("aprender", 23, None, x=F(.14, .25), y=F(.545, .44), size=.075))]))
shots.append({"scene": "cc_articulo", "dur": 49, "look": "none", "modo": "resaltado", "img": "src/pintura_musicos_caravaggio.jpg",
              "crop": [.0, .0, 1, .6], "frase": "aprender de los datos", "hl_at": 3, "hl_fin": 44,
              "cam_s": [1.55, 1.58], "cam_x": [.16, .155], "cam_y": [.16, .16], "foco": [.42, .5], "dof": .55})
shots.append(head(70, 10.0, 1.0, [{"type": "cc_telefono", "start": 0, "dur": 9, "frames": 9, "x": [.72, 1.3], "y": .62, "h": .64,
                                   "rz": -14, "video": "src/multitud_achievement.mp4"},
                                  texto(*sec(("o", 2), ("como dicen", 8), ("los ingenieros,", 20), end=48),
                                        T("el", 48, None, x=F(.27, .5), y=F(.52, .46), size=F(.17, .15), kind="script", shadow=.03),
                                        T("Aprendizaje", 56, None, x=F(.60, .5), y=F(.52, .56), size=F(.17, .15), kind="script", shadow=.03))]))
# ---------------- TRAMO C (53.875 – 55.042 s)
shots.append({"scene": "cc_chat", "dur": 28, "look": "none", "escribe": "Hola a los dos", "cps": .6,
              "gfx": [texto(T("están", 1, None, x=F(.40, .20), y=F(.27, .185), size=.09, color="#111111", anchor="l"),
                            T("cambiando...", 7, None, x=F(.47, .26), y=F(.35, .245), size=.09, color="#111111", anchor="l"))]})
# ---------------- TRAMO D (72.875 – 73.417 s y 73.958 – 74.458 s)
shots.append({"scene": "cc_alambre", "dur": 13, "look": "none", "rz": 28,
              "gfx": [texto(*sec(("hechas por", 0), ("personas", 3)))]})
shots.append(img("src/pintura_musicos_caravaggio.jpg", 12, {"s": [.99, .99], "rz": [-8, -8], "x": [.02, .02]},
                 [texto(T("de esfuerzo,", 0, None))]))

# texto detrás de la persona (máscara MediaPipe): una palabra lateral que el cuerpo tapa
shots[11]["gfx"][0]["items"].append(T("¡mira!", 34, None, x=F(.80, .76), y=.40, size=.075, detras=True))

if FMT == "16:9":
    # los planos de papel se componen en 4:3 (las capas miden alto × 4/3): sus x se cierran hacia el centro para que
    # imagen, texto y flecha conserven la distancia medida; el resto de planos llena el ancho tal cual.
    PX = lambda x: round(.5 + (x - .5) * .75, 4)
    for sh in shots:
        if sh.get("scene") != "cc_papel":
            continue
        for c in sh.get("capas", []):
            if not (c["box"][2] >= .98 and (c["box"][3] or 0) >= .98):
                c["box"] = [PX(c["box"][0])] + list(c["box"][1:])
                c["pasos"] = [[f, [PX(b[0])] + list(b[1:])] for f, b in c.get("pasos", [])]
                if not c["pasos"]:
                    del c["pasos"]
        for g in sh.get("gfx", []):
            if g["type"] == "cc_texto":
                for it in g["items"]:
                    it["x"] = PX(it.get("x", .5))
            elif g["type"] == "cc_flecha":
                g["x"], g["size"] = PX(g["x"]), round(g["size"] * .75, 4)

if FMT != "4:3":      # "adapta": los gráficos cc_* miden y se acomodan para el formato (sin la clave no cambian nada)
    for sh in shots:
        for g in sh.get("gfx", []):
            g["adapta"] = True

edl = {"w": WH[0], "h": WH[1], "fps": 24,
       "finish": {"vignette": .18, "grain": .018, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0, "saturation": .74, "contrast": 1.06, "pivot": 110},
       "shots": shots, "captions": [], "gfx": []}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w"), ensure_ascii=False, indent=1)
print(OUT, "cuadros:", sum(s["dur"] for s in shots), "planos:", len(shots))
