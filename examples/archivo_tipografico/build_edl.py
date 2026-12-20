"""Genera los EDL del ejemplo «documental de archivo tipográfico» (30 fps).

  python3 build_edl.py            -> edl.json       (18.3 s: tramos 0–8.1, 36.9–43.6 y 62.0–65.5 s de DfhzVs8q9NH)
                                     edl_tv.json    (11.4 s: TV, perfil, documento, esquinas y palabra-logo de DgLsl-oOTR_)
                                     edl_ailab.json (mismo montaje con la marca AI Lab School: naranja #ff7a1a + Montserrat)
  python3 build_edl.py --formato 9:16  -> edl_916.json, edl_tv_916.json, edl_ailab_916.json (1080×1920; no toca los 16:9)
  python3 ../../kit/proedit.py edl.json out.mp4      |  --still N out.png
Texto propio (mini-historia de la IA). Material: ver CREDITS.md.
"""
import json, os, copy, argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("--formato", choices=["16:9", "9:16"], default="16:9")
FORMATO = _ap.parse_args().formato
HERE = os.path.dirname(os.path.abspath(__file__))
FIN = {"vignette": .42, "grain": .045, "bloom": .3, "soft": 1.0, "ca": .0028, "cap": 1.0}
P = lambda src, dur, **k: dict({"scene": "da_plano", "src": "src/" + src, "dur": dur, "look": "none"}, **k)
FIN_CLARO = dict(FIN, bloom=0)       # planos de fondo claro (crema, blanco, documento): sin bloom, o el crema se quema a blanco
CREMA = {"src": "black", "color": "#f6e7db", "look": "none", "clean": True}

# ------------------------------------------------------------------ EDL principal (ref. DfhzVs8q9NH)
shots = [
    # tramo A: apertura dorada, 0–95 (ref 0.00–3.17 s)
    P("sage_0640.mp4", 12, virado="oro", zoom=[1.25, 1.3], barrido=[[0, 0], [8, 0], [11, 160]]),
    P("sage_0330.mp4", 15, virado="oro", zoom=[1.1, 1.16], barrido=[[0, 110], [3, 0]]),
    P("sage_radar.mp4", 14, virado="color", sat=.9, zoom=[1.15, 1.3], destello=[4, 7], **{"in": 1}),
    P("sage_0150.mp4", 15, virado="color", sat=.75, zoom=[1.3, 1.36], desenfoque=1.6),
    P("sage_0520.mp4", 16, virado="color", sat=.8, zoom=[1.2, 1.26], desenfoque=1.2),
    P("manos_cheque.mp4", 23, virado="bn", zoom=[1.5, 1.56], desenfoque=1.4),
    # tramo B: recorte sobre rojo + palabra gigante detrás, 95–243 (ref 3.17–8.11 s)
    {"scene": "da_recorte", "src": "src/conferencista.mp4", "in": 2, "dur": 69, "look": "none", "fondo": "rojo", "virado": "sujeto_rojo",
     "grano_sujeto": .22, "alto": [[0, 1.0], [34, 1.0], [37, 1.55], [68, 1.6]], "cx": [[0, .455], [34, .455], [37, .43]],
     "cy": [[0, 1.5], [4, 1.0], [10, .57], [34, .55], [37, .72]], "desenfoque": [[33, 0], [35, 16], [40, 0]],
     "textos": [{"t": "pregunta", "e": "serif_titulo", "size": .33, "x": .5, "y": .2, "start": 37, "ent": "desenfoque", "detras": True, "brillo": .7},
                {"t": "loca", "e": "serif_titulo", "size": .5, "x": .5, "y": .66, "start": 50, "ent": "desenfoque", "detras": True, "brillo": .7}]},
    P("oficina.mp4", 21, virado="bn", zoom=[1.0, 1.03], alto_contraste=1.2),
    P("oficina.mp4", 26, virado=[[3, "bn"], [22, "rojo"]], zoom=[2.3, 2.36], x=-.5, y=.12, **{"in": 3}),
    P("sage_0330.mp4", 27, virado="rojo", zoom=[1.0, 1.05], **{"in": 1.5}),
    dict(CREMA, dur=5),
    # tramo C: número que se completa, foto quemada, exterior y letrero, 243–444 (ref 36.87–43.58 s)
    P("exterior_lago.mp4", 44, virado="color", sat=.7, zoom=[1.0, 1.03], desenfoque=1.0),
    P("multitud.mp4", 67, virado="bn", alto_contraste=1.7, zoom=[1.15, 1.2], desenfoque=1.6),
    P("exterior_edificio.mp4", 38, virado="bn", alto_contraste=1.3, zoom=[1.0, 1.04], desenfoque=1.0),
    {"scene": "da_letrero", "dur": 52, "look": "none", "lineas": ["CÓMPUTO", "LABORATORIO"], "sub": "PROYECTO DE VERANO · INVESTIGACIÓN",
     "zoom": [1.0, 1.07]},
    # tramo D: frase cursiva compuesta sobre crema + plano lavado, 444–550 (ref 62.00–65.53 s)
    {"scene": "da_recorte", "src": "src/conferencista.mp4", "in": 9, "dur": 66, "look": "none", "fondo": "crema", "virado": "bn", "finish": FIN_CLARO,
     "alto": [1.12, 1.15], "cx": .47, "cy": .6, "negro": "#1b1718",
     "textos": [{"t": "todo eso", "e": "serif", "size": .034, "x": .205, "y": .42, "color": "#a07e78", "brillo": 0},
                {"t": "viene", "e": "serif_cursiva", "size": .17, "x": .275, "y": .5, "start": 5, "ent": "desenfoque", "detras": True, "color": "#75606a", "brillo": 0},
                {"t": "de una", "e": "serif", "size": .034, "x": .47, "y": .565, "start": 18, "color": "#5a4a50", "brillo": 0},
                {"t": "sola", "e": "serif_cursiva", "size": .17, "x": .625, "y": .5, "start": 23, "ent": "desenfoque", "detras": True, "color": "#75606a", "brillo": 0},
                {"t": "idea", "e": "serif_cursiva", "size": .17, "x": .765, "y": .5, "start": 30, "ent": "desenfoque", "detras": True, "color": "#75606a", "brillo": 0}]},
    dict(CREMA, dur=2),
    P("oficina.mp4", 38, virado="gris_lavado", zoom=[2.2, 2.25], x=.42, y=.1, desenfoque=1.3, **{"in": 5}),
]
S = lambda f, t, e="sans", size=.038, **k: dict({"f": f, "t": t, "e": e, "size": size}, **k)
palabras = [
    # A (0–95): tamaños que bajan, peso que cambia, rojo cursivo, serif con preposición pequeña encima
    S(0, "Toda", "sans_negra", .135), S(9, "la IA", "sans", .1), S(22, "de hoy", "sans", .06),
    S(29, "nació", "roja", .062), S(40, "nació aquí", "roja", .062), S(52, "en"),
    {"f": 56, "partes": [{"t": "en", "e": "sans", "size": .034, "dx": -.022, "dy": -.036}, {"t": "papel", "e": "serif", "size": .105}]},
    S(72, "existe"), S(85, "porque"),
    # B (95–243): fila que se suma, luego palabras sueltas mientras el plano se tiñe de rojo
    S(95, "un"), S(102, "tipo", "sans_cursiva", .058, brillo=.9), S(117, "hizo", x=.135), S(122, "una", mas=True), S(127, "sola", x=.775, mas=True),
    {"f": 130, "fin": True},
    S(164, "si"), S(167, "las"), S(170, "máquinas"), S(185, "piensan", "sans_cursiva", .058, brillo=.9), S(195, "nadie", "serif", .1),
    S(205, "sabía"), S(211, "la", "sans_cursiva", .058, brillo=.9), S(218, "respuesta", "sans_cursiva", .058, brillo=.9), {"f": 238, "fin": True},
    # C (243–444)
    S(287, "diez", "roja", .062), S(292, "de los"), S(301, "mejores", "roja", .062), S(310, "científicos", "roja", .062), S(325, "pasaron"),
    S(332, "un"), S(337, "verano", "sans_cursiva", .058, brillo=.9), S(354, "y"), S(357, "fundaron"), S(367, "un"),
    S(370, "nuevo", "sans_cursiva", .058, brillo=.9), S(375, "campo", "sans_cursiva", .058, brillo=.9), {"f": 392, "fin": True},
    # D (512–550): rojo fino pequeño + serif roja que entra con fundido
    S(512, "que", "roja_fina", .034, x=.262, y=.515, brillo=0), S(517, "que nadie", "roja_fina", .034, x=.262, y=.515, brillo=0),
    S(534, "entendía", "serif_roja", .095, x=.385, y=.512, mas=True, ent="fundido", brillo=0),
]
gfx = [{"type": "da_palabras", "start": 0, "dur": 550, "items": palabras},
       {"type": "da_numero", "start": 255, "dur": 32, "text": "1956", "inicial": 2, "pasos": [0, 12, 17], "size": .215, "y": .5}]
edl = {"w": 1920, "h": 1080, "fps": 30, "finish": FIN, "shots": shots, "captions": [], "gfx": gfx}

# ------------------------------------------------------------------ EDL TV / documento (ref. DgLsl-oOTR_)
G = dict(brillo=1.0, size=.04)
tv_shots = [
    {"scene": "da_tv", "src": "src/conferencista.mp4", "in": 4, "dur": 62, "look": "none", "encendido": True, "escala": [1.0, 1.02], "zoom": 1.5, "virado": "tv_calido"},
    {"scene": "da_tv", "src": "src/oficina.mp4", "in": 1, "dur": 69, "look": "none", "escala": [1.5, 1.56], "cy": .45, "zoom": 1.2, "virado": "tv_calido"},
    {"scene": "da_recorte", "src": "src/conferencista.mp4", "in": 12, "dur": 49, "look": "none", "fondo": "blanco", "virado": "bn", "finish": FIN_CLARO,
     "alto": [2.0, 2.05], "cx": .13, "cy": .9, "blanco": "#fffaf2", "negro": "#1b1718",
     "textos": [{"t": "Así empezó", "e": "sans", "size": .046, "x": .68, "y": .47, "color": "#8c6c58", "brillo": 0, "ent": "fundido"}]},
    {"scene": "da_documento", "dur": 84, "look": "none", "finish": FIN_CLARO, "corte": 40, "resalta": [38, 73], "entrada": 12,
     "sobre": "CUADERNOS DE CÓMPUTO", "titulo": "¿PUEDEN PENSAR LAS MÁQUINAS?"},
    dict(P("conferencista.mp4", 40, virado="color", sat=.85, zoom=[1.7, 1.76], x=-.1, y=.2, desenfoque=.8, **{"in": 6}),
         gfx=[{"type": "da_esquinas", "textos": ["ARCHIVO PÚBLICO", "ROLLO 03", "1956", "AI LAB"]}]),
    dict(P("cohete.mp4", 37, virado="color", sat=.8, zoom=[1.0, 1.05], desenfoque=1.0),
         gfx=[{"type": "da_logo", "text": "FUTURO", "size": .13, "y": .5, "linea": True}]),
]
tv_pal = [S(5, "nos", x=.135, **{"brillo": 1.0, "size": .04}), S(10, "prometieron", x=.3, mas=True, **G), S(14, "máquinas", x=.5, mas=True, **G),
          S(27, "que", x=.69, mas=True, **G), S(38, "piensan", x=.855, mas=True, **G),
          S(60, "y", x=.135, **G), S(65, "solo", x=.385, mas=True, **G), S(69, "tenemos", x=.75, mas=True, **G), S(100, "preguntas", "serif", .06),
          {"f": 131, "fin": True}]
edl_tv = {"w": 1920, "h": 1080, "fps": 30, "finish": dict(FIN, soft=.8), "shots": tv_shots, "captions": [],
          "gfx": [{"type": "da_palabras", "start": 0, "dur": 131, "items": tv_pal}]}

# ------------------------------------------------------------------ versión AI Lab School
ailab = copy.deepcopy(edl)
ailab["da_estilo"] = {"acento": "#ff7a1a", "sans": "Montserrat"}
for s in ailab["shots"]:                                 # el rojo de marca pasa a naranja: fondo y virado
    if s.get("fondo") == "rojo":
        s["fondo"] = "#ff7a1a"; s["virado"] = [[0, "#2a1204"], [.5, "#b84a08"], [1, "#ffb060"]]
    if s.get("virado") == "rojo":
        s["virado"] = [[0, "#140802"], [.5, "#b44e0a"], [1, "#ff7a1a"]]
    if isinstance(s.get("virado"), list) and s["virado"] and s["virado"][-1][1] == "rojo":
        s["virado"] = [[3, "bn"], [22, "naranja"]]

# ------------------------------------------------------------------ versión vertical 9:16 (1080×1920)
# En vertical el plugin mide los tamaños contra el lado corto (1080), así que "size" vale lo mismo que en 16:9; aquí solo
# se sube la letra chica (×1.55: se lee en celular), se apilan las frases que iban a lo ancho y se sube el texto que iba al lado.
def vertical(e):
    e = copy.deepcopy(e)
    e["w"], e["h"] = 1080, 1920
    for g in e["gfx"]:
        if g["type"] == "da_numero":
            g["size"] = .3
        for it in g.get("items", []):
            for p in [it] + it.get("partes", []):
                if "size" in p:
                    p["size"] = round(p["size"] * 1.55, 4)
                for d in ("dx", "dy"):
                    if d in p:
                        p[d] = round(p[d] * 1.55, 4)
    return e

def vertical_principal(e):
    e = vertical(e)
    rojo, crema = [s for s in e["shots"] if s.get("scene") == "da_recorte"]
    rojo["alto_v"] = .75                                  # sujeto más grande: las palabras gigantes quedan detrás de la cabeza
    rojo["textos"][0].update(y=.3)
    rojo["textos"][1].update(y=.62)
    col = [("todo eso", .055, .165), ("viene", .2, .225), ("de una", .055, .297), ("sola", .2, .357), ("idea", .2, .45)]
    for t, (_, size, y) in zip(crema["textos"], col):     # la frase que cruzaba el cuadro pasa a columna centrada
        t.update(x=.5, y=y, size=size)
    for it in e["gfx"][0]["items"]:                       # cierre: «que nadie» encima de «entendía», al centro
        if it.get("t") in ("que", "que nadie"):
            it.update(x=.5, y=.462, size=.06)
        if it.get("t") == "entendía":
            it.update(x=.5, y=.515)
    return e

def vertical_tv(e):
    e = vertical(e)
    e["shots"][2]["textos"][0].update(x=.5, y=.24, size=.062)     # «Así empezó» arriba, sobre el perfil
    pos = {"nos": (.3, .665), "prometieron": (.6, .665), "máquinas": (.27, .705), "que": (.52, .705), "piensan": (.72, .705),
           "y": (.22, .7), "solo": (.4, .7), "tenemos": (.69, .7), "preguntas": (.5, .7)}
    for it in e["gfx"][0]["items"]:                       # la fila que cruzaba el televisor baja al mueble, en dos renglones
        if it.get("t") in pos:
            it["x"], it["y"] = pos[it["t"]]
    return e

salidas = (("edl.json", edl), ("edl_tv.json", edl_tv), ("edl_ailab.json", ailab))
if FORMATO == "9:16":
    salidas = (("edl_916.json", vertical_principal(edl)), ("edl_tv_916.json", vertical_tv(edl_tv)), ("edl_ailab_916.json", vertical_principal(ailab)))
for name, e in salidas:
    json.dump(e, open(os.path.join(HERE, name), "w"), ensure_ascii=False, indent=1)
    print(name, sum(s["dur"] for s in e["shots"]), "cuadros")
