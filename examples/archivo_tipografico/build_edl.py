"""Genera los EDL del ejemplo «documental de archivo tipográfico» (30 fps, 16:9 y 9:16).

  python3 build_edl.py                  -> los dos formatos: edl.json y edl_916.json (principal), edl_tv*.json y edl_ailab*.json
  python3 build_edl.py --formato 16:9   -> solo los horizontales      --formato 9:16 -> solo los verticales
  python3 ../../kit/proedit.py edl.json out.mp4      |  --still N out.png  |  --sheet hoja.jpg --every 12

Texto propio: «Computadora» fue primero un puesto de trabajo. Los datos salen de las fichas de la NASA (ver CREDITS.md).
Para tu video: cambia ESCENAS (material y virado) y PALABRAS (texto y cuadro). Los tamaños son la receta, no los muevas a ojo:
la letra normal mide 7 a 8 % del alto; grandes, solo «persona» y «computadoras».
"""
import json, os, copy, argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("--formato", choices=["16:9", "9:16"])
FORMATOS = [_ap.parse_args().formato] if _ap.parse_args().formato else ["16:9", "9:16"]
HERE = os.path.dirname(os.path.abspath(__file__))
FIN = {"vignette": .32, "grain": .045, "bloom": .36, "soft": 1.0, "ca": .0028, "cap": 1.0}
FIN_CLARO = dict(FIN, bloom=0, vignette=.08)      # fondo claro: sin bloom ni viñeta, o el crema se quema o se ensucia
FIN_ROJO = dict(FIN, vignette=.5, grain=.085)       # fondo liso: grano y sombra en las orillas para que no se vea plano
ROJO = "#c8201c"                                   # un paso más apagado que el rojo puro
CREMA = {"src": "black", "color": "#f6e7db", "look": "none", "clean": True}


def montar(V):
    """V = True en vertical. Devuelve el EDL principal."""
    h = lambda a, b: b if V else a                 # valor horizontal / vertical
    P = lambda src, dur, **k: dict({"scene": "da_plano", "src": "src/" + src, "dur": dur, "look": "none"}, **k)
    luz = lambda a=-.2, b=1.2, f=.35, **k: dict({"x": [a, b], "fuerza": f, "color": "#ffeccb"}, **k)
    escenas = [
        # --- gancho: cinco macros modernos en oro, 63 cuadros
        P("placa_foco.mp4", 14, virado="oro", zoom=h([1.12, 1.2], [1.05, 1.12]), alto_contraste=1.35, luz=luz(.1, .9, h(.3, .12))),
        P("chip.jpg", 12, virado="oro", zoom=h([1.0, 1.1], [1.25, 1.35]), alto_contraste=1.45, pivote=150, desenfoque=[[0, 9], [6, 0]], luz=luz(0, .9, .3)),
        P("oblea.jpg", 12, virado="color", sat=.85, zoom=h([1.0, 1.05], [1.0, 1.05]), x=h(0, -.12), alto_contraste=1.25, luz=luz(.3, .8, .3)),
        P("placa_mano.mp4", 16, virado="oro", zoom=h([1.1, 1.16], [1.0, 1.05]), alto_contraste=1.25, barrido=[[0, 90], [3, 0]]),
        P("racks.mp4", 9, virado="oro", zoom=h([1.2, 1.26], [1.0, 1.05]), alto_contraste=1.3, barrido=[[0, 0], [5, 0], [8, 170]]),
        # --- la vuelta: recorte sobre rojo, palabra gigante detrás de las cintas, 80 cuadros
        {"scene": "da_recorte", "src": "src/heroina.jpg", "mate": "src/heroina_mate.png", "dur": 80, "look": "none", "fondo": ROJO, "finish": FIN_ROJO,
         "virado": [[0, "#1c0304"], [0.3, "#74100a"], [0.62, "#f2531f"], [1, "#ffd2a4"]], "contraste": 1.45, "pivote": 105, "grano_sujeto": .2, "alto_v": h(.62, .62),
         "alto": h([[0, 1.05], [18, 1.08], [22, 1.62], [79, 1.7]], [[0, 1.05], [18, 1.08], [22, 1.42], [79, 1.5]]),
         "cx": h([[0, .53], [18, .53], [22, .525]], [[0, .55], [18, .55], [22, .6]]),
         "cy": h([[0, 1.6], [4, 1.05], [10, .68], [18, .66], [22, .93], [79, .935]], [[0, 1.6], [4, 1.1], [10, .72], [18, .7], [22, .47], [79, .475]]),
         "desenfoque": [[17, 0], [20, 14], [25, 0]], "giro": [[22, -.6], [79, .8]],
         "textos": [{"t": "una", "e": "romana", "size": h(.17, .17), "x": h(.12, .2), "y": h(.1, .2), "start": 21, "ent": "desenfoque", "detras": True, "brillo": .6},
                    {"t": "persona", "e": "romana", "size": h(.6, .345), "x": .5, "y": h(.36, .32), "start": 31, "ent": "desenfoque", "detras": True, "brillo": .8}]},
        dict(CREMA, dur=3),
        # --- qué hacía: foto en capas y película de archivo, con virado que cambia por plano
        P("regla.jpg", 26, mate="src/regla_mate.png", virado="bn", alto_contraste=1.55, pivote=118, zoom=h([1.0, 1.05], [1.0, 1.05]), x=h(-.02, -.62), y=h(.08, 0), paralaje=[0, .07], fondo_borroso=1.5),
        P("teclas_manos.mp4", 16, virado="gris_lavado", alto_contraste=1.4, zoom=h([1.0, 1.05], [1.0, 1.05]), y=h(.02, 0), **{"in": .5}),
        P("microscopio.jpg", 20, virado="oro", alto_contraste=1.3, zoom=h([1.22, 1.3], [1.0, 1.06]), x=h(.0, .28), y=h(.09, 0), luz=luz(1.1, .1, .3)),
        P("manometro.jpg", 22, virado="menta", alto_contraste=1.35, zoom=h([1.0, 1.06], [1.0, 1.05]), x=h(0, .33), y=0),
        P("motor_color.mp4", 18, virado="color", sat=.8, alto_contraste=1.25, zoom=h([1.0, 1.05], [1.0, 1.05]), x=h(0, .5), y=h(.03, 0), **{"in": .5}),
        P("manos_motor.mp4", 14, virado="color", sat=.8, alto_contraste=1.25, zoom=h([1.0, 1.04], [1.0, 1.04]), x=h(0, .12), **{"in": .7}),
        P("despega.mp4", 16, virado="sepia", alto_contraste=1.35, zoom=h([1.0, 1.04], [1.0, 1.04]), **{"in": .3}),
        P("nubes.mp4", 26, virado="gris_lavado", alto_contraste=1.05, zoom=h([1.1, 1.0], [1.05, 1.0]), x=h(0, -.1), **{"in": h(.2, 3.3)}),
        dict(CREMA, dur=3),
        # --- el dato y el remate
        P("oficina.jpg", 60, virado="gris_lavado", alto_contraste=1.35, zoom=h([1.0, 1.09], [1.0, 1.08]), x=h(0, .2), y=h(-.05, 0), desenfoque=[[0, 5], [6, .8]]),
        P("grupo.jpg", 74, mate="src/grupo_mate.png", virado="bn", alto_contraste=1.6, pivote=128, zoom=h([1.0, 1.05], [1.02, 1.07]),
          x=h(0, .13), y=h(.135, .0), paralaje=[0, .045], fondo_borroso=2.2,
          textos=[{"t": "y a todas", "e": "sans", "size": h(.046, .052), "x": h(.29, .36), "y": h(.075, .118), "start": 4, "end": 14},
                  {"t": "y a todas", "e": "sans", "size": h(.046, .052), "x": h(.29, .36), "y": h(.075, .118), "start": 14},
                  {"t": "les decían", "e": "sans_cursiva", "size": h(.06, .07), "x": h(.29, .36), "y": h(.138, .146), "start": 14},
                  {"t": "computadoras", "e": "roja_gigante", "size": h(.26, .158), "x": .5, "y": h(.305, .203), "start": 26, "ent": "fundido", "detras": True, "brillo": .3}]),
        P("operadora_1.mp4", 24, virado="color", sat=.9, alto_contraste=1.25, zoom=h([1.0, 1.05], [1.0, 1.05]), x=h(0, .12), y=h(.02, 0), **{"in": .3}),
        P("operadora_2.mp4", 26, virado="color", sat=.9, alto_contraste=1.25, zoom=h([1.0, 1.05], [1.0, 1.05]), x=h(0, .22), y=h(.02, 0), **{"in": .2}),
        P("racks.mp4", 26, virado=[[2, "color"], [18, "rojo"]], alto_contraste=1.2, zoom=h([1.1, 1.16], [1.0, 1.05]), **{"in": 1.2}),
        dict(CREMA, dur=2),
        {"scene": "da_recorte", "src": "src/mira.jpg", "mate": "src/mira_mate.png", "dur": 62, "look": "none", "fondo": "crema", "virado": "bn",
         "contraste": 1.2, "finish": FIN_CLARO, "alto": h([1.62, 1.68], [1.55, 1.6]), "cx": h([.65, .645], [.66, .655]), "cy": h(.76, .4), "negro": "#1b1718",
         "textos": [{"t": "el nombre", "e": "romana", "size": h(.052, .066), "x": h(.2, .27), "y": h(.36, .165), "color": "#8d6a62", "brillo": 0},
                    {"t": "cambió", "e": "serif_cursiva", "size": h(.2, .23), "x": h(.283, .42), "y": h(.47, .218), "start": 6, "ent": "desenfoque", "detras": True, "color": "#5d4650", "brillo": 0},
                    {"t": "de", "e": "romana", "size": h(.052, .066), "x": h(.735, .24), "y": h(.36, .285), "start": 20, "color": "#8d6a62", "brillo": 0},
                    {"t": "dueño", "e": "serif_cursiva", "size": h(.2, .23), "x": h(.815, .56), "y": h(.47, .315), "start": 25, "ent": "desenfoque", "detras": True, "color": "#b3261c", "brillo": 0}]},
        P("pasillo.jpg", 50, virado="color", sat=.85, zoom=h([1.0, 1.25], [1.0, 1.22]), y=h([-.35, -.42], [-.02, -.04]), alto_contraste=1.7, pivote=8),
    ]
    k = h(1.0, 1.35)                               # en celular la letra chica sube 35 %
    S = lambda f, t, e="sans", size=.05, **q: dict({"f": f, "t": t, "e": e, "size": round(size * k, 4), "sombra": 1.0}, **q)
    C = lambda f, t, **q: S(f, t, "sans_cursiva", .072, brillo=.6, **q)                 # énfasis
    def dos(f, chica, grande, e="romana", size=.108, **q):
        """Conector chico arriba de la palabra: entre los dos queda aire aunque la palabra lleve acento."""
        alto = .34 * size + .016 + .37 * .042
        return dict({"f": f, "sombra": 1.0, "partes": [{"t": chica, "e": "sans", "size": round(.042 * k, 4), "dx": -.03 * k, "dy": round(-alto * k, 4)},
                                        {"t": grande, "e": e, "size": round(size * k, 4)}]}, **q)
    n = [x["dur"] for x in escenas]                # el cuadro donde empieza cada bloque sale de las duraciones: nada se desfasa
    ini = lambda src: sum(n[:next(j for j, x in enumerate(escenas) if x.get("src") == "src/" + src)])
    rojo, ofi, grupo, maq = ini("heroina.jpg"), ini("oficina.jpg"), ini("grupo.jpg"), ini("operadora_1.mp4")
    fin = ini("pasillo.jpg")
    palabras = [
        S(0, "Computadora", "sans_negra", h(.1, .092)), S(14, "no era"), dos(26, "una", "máquina", size=.125),
        S(rojo, "Era", y=h(.5, .4)), C(rojo + 9, "Era", y=h(.3, .4)), {"f": rojo + 20, "fin": True},
        C(ini("regla.jpg") + 2, "calculaba", y=h(.8, .62), mancha=.45), S(ini("teclas_manos.mp4") + 1, "a mano", "romana", .115, mancha=.35, y=h(.5, .62)),
        S(ini("microscopio.jpg") + 1, "punto"), C(ini("microscopio.jpg") + 10, "por punto", mancha=.45),
        dos(ini("manometro.jpg") + 1, "la", "presión", y=h(.8, .64), mancha=.45), C(ini("manometro.jpg") + 13, "del aire", y=h(.8, .64), mancha=.45),
        S(ini("motor_color.mp4") + 1, "en cada", y=h(.5, .66)), C(ini("motor_color.mp4") + 9, "prueba", y=h(.5, .66)),
        dos(ini("despega.mp4") + 2, "de", "vuelo", y=h(.83, .66)), {"f": ini("nubes.mp4") + 12, "fin": True},
        S(ofi + 26, "mujeres", "roja", .072, y=h(.69, .575)), S(ofi + 39, "en una sola", y=h(.69, .575)), S(ofi + 48, "oficina", "romana", .108, y=h(.69, .575)),
        {"f": grupo, "fin": True},
        S(maq + 3, "Luego"), C(maq + 11, "llegó"), dos(maq + 25, "la", "máquina", size=.125),
        S(maq + 51, "y se quedó"), dos(maq + 60, "con su", "nombre"), {"f": maq + 75, "fin": True},
        C(fin + 3, "El criterio"), S(fin + 15, "sigue siendo"), S(fin + 24, "tuyo.", "romana", h(.15, .15), ent="desenfoque", brillo=.7),
    ]
    tot = sum(n)
    gfx = [{"type": "da_numero", "start": ofi + 4, "dur": 56, "text": "35", "inicial": 1, "pasos": [0, 9], "e": "romana", "size": h(.36, .46), "y": h(.47, .43), "brillo": .6},
           {"type": "da_palabras", "start": 0, "dur": tot, "items": palabras},
           {"type": "da_palabras", "start": ofi + 4, "dur": 56, "items": [S(0, "unas", y=h(.3, .32))]}]
    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 30, "finish": FIN, "shots": escenas, "captions": [], "gfx": gfx}


def tv(V):
    """Segundo ejemplo: televisor, documento que se resalta, letrero, etiquetas de esquina y palabra-logo."""
    h = lambda a, b: b if V else a
    G = dict(brillo=1.0, size=h(.075, .085))
    S = lambda f, t, x, y=h(.5, .7), e="sans", **k: dict({"f": f, "t": t, "e": e, "x": x, "y": y}, **dict(G, **k))
    escenas = [
        {"scene": "da_tv", "src": "src/consola.jpg", "dur": 62, "look": "none", "encendido": True, "escala": h([1.6, 1.7], [1.35, 1.42]), "cy": h(.5, .44), "zoom": 1.05, "virado": "tv_calido"},
        {"scene": "da_documento", "dur": 84, "look": "none", "finish": FIN_CLARO, "corte": 40, "resalta": [38, 73], "entrada": 12,
         "sobre": "CUADERNO DE CÁLCULO", "titulo": "¿QUIÉN HIZO ESTAS CUENTAS?",
         "parrafos": ["LECTURA", "Cada tubo de mercurio marca la presión en un punto del ala. Una persona lee el tubo y anota la cifra.",
                      "CÁLCULO", "Con regla y calculadora mecánica, la cifra se vuelve un punto en la gráfica. Luego sigue el tubo de al lado."] * 3},
        {"scene": "da_letrero", "dur": 48, "look": "none", "lineas": ["CÁLCULO", "SEGUNDO PISO"], "sub": "TÚNEL DE VIENTO · TURNO DE NOCHE", "zoom": [1.0, 1.08]},
        {"scene": "da_plano", "src": "src/telelector.jpg", "dur": 46, "look": "none", "virado": "sepia", "alto_contraste": 1.25, "zoom": h([1.0, 1.06], [1.0, 1.05]), "x": h(0, -.2),
         "gfx": [{"type": "da_esquinas", "textos": ["ARCHIVO PÚBLICO", "ROLLO 03", "1952", "CÁLCULO"], "size": .032}]},
        {"scene": "da_plano", "src": "src/avion.mp4", "in": 1, "dur": 44, "look": "none", "virado": "naranja", "alto_contraste": 1.5, "zoom": [1.0, 1.06],
         "gfx": [{"type": "da_logo", "text": "VUELA", "size": h(.28, .2), "y": h(.66, .6), "linea": True}]},
    ]
    fila = [S(6, "antes", h(.1, .28), h(.8, .7)), S(14, "de volar", h(.3, .66), h(.8, .7), mas=True), S(26, "alguien", h(.69, .3), h(.8, .755), mas=True, e="sans_cursiva"),
            S(38, "calculó", h(.89, .69), h(.8, .755), mas=True, e="roja"), {"f": 62, "fin": True}]
    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 30, "finish": dict(FIN, soft=.8), "shots": escenas, "captions": [],
            "gfx": [{"type": "da_palabras", "start": 0, "dur": 62, "items": fila}]}


def marca(e, acento="#ff7a1a"):
    """Misma pieza con color y letra de marca: el rojo pasa a `acento` y la sans a Montserrat."""
    e = copy.deepcopy(e)
    e["da_estilo"] = {"acento": acento, "sans": "Montserrat"}
    for s in e["shots"]:
        if s.get("fondo") == ROJO:
            s["fondo"] = acento
            s["virado"] = [[0, "#2a1204"], [.5, "#8a3606"], [1, "#ffc890"]]
        v = s.get("virado")
        if v == "rojo":
            s["virado"] = "naranja"
        elif isinstance(v, list) and v and v[-1][1] == "rojo":
            s["virado"] = v[:-1] + [[v[-1][0], "naranja"]]
        for t in s.get("textos", []):
            if t.get("color") == "#b3261c":
                t["color"] = acento
            if t.get("e") == "roja_gigante":           # Montserrat es más ancha que Inter
                t["size"] = round(t["size"] * .84, 4)
    return e


for F in FORMATOS:
    V, suf = F == "9:16", "_916" if F == "9:16" else ""
    base = montar(V)
    for nombre, e in (("edl", base), ("edl_tv", tv(V)), ("edl_ailab", marca(base))):
        json.dump(e, open(os.path.join(HERE, nombre + suf + ".json"), "w"), ensure_ascii=False, indent=1)
        print(nombre + suf + ".json", F, sum(s["dur"] for s in e["shots"]), "cuadros")
