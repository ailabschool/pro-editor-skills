"""Ejemplo «Se quedó quieto»: por qué el portero casi siempre se lanza en un penal. 24 fps, 21 s.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json (y el catálogo en los dos formatos)

Los datos van encima de la jugada y solo cuando la frase los pide. Las cifras son de Bar-Eli y otros (2007); ver CREDITS.md.
Las tomas son de Mixkit y no vienen en el repo: python3 ../../kit/material.py . las baja y las corta.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda n: "src/%s.mp4" % n
ACENTO = "#ff6a2b"
def look(mix=.30, gamma=1.0):
    return {"stops": [[0, "#040506"], [.28, "#1a2226"], [.62, "#8b8c80"], [1, "#f4eddc"]], "mix": mix, "gamma": gamma}
TONO = {"type": "hd_tono", "pre": True, "verde": .52, "luz_verde": .74, "azul": .70}      # el pasto deja de competir con las líneas

# pistas: [segundo de la toma, centro x, centro y, ancho, alto], en fracción de la toma
BALON_PISO = [[0, .475, .597, .226, .515], [3.3, .475, .597, .226, .515]]
BALON_CORRE = [[0, .564, .722, .137, .298], [.4, .555, .727, .137, .296], [.8, .545, .73, .135, .297], [1.2, .523, .73, .134, .297], [1.4, .508, .73, .132, .296], [1.6, .486, .742, .134, .297], [1.68, .478, .742, .134, .297]]
VUELO = [[.26, .146, .470, .016, .030], [.30, .148, .452, .018, .034], [.34, .148, .426, .021, .040], [.39, .153, .402, .024, .046], [.43, .158, .372, .028, .054], [.47, .164, .336, .034, .064], [.51, .173, .294, .040, .076], [.55, .185, .236, .048, .090], [.59, .202, .160, .056, .105], [.64, .222, .070, .062, .115]]
PORTERO = [[0, .752, .560, .135, .52], [.25, .740, .545, .165, .55], [.50, .715, .535, .190, .59], [.65, .715, .510, .185, .65], [.80, .728, .500, .175, .68], [1.0, .735, .505, .170, .69], [1.4, .74, .52, .17, .70]]

VUELA = {"claves": VUELO, "nombre": "BALÓN", "estela": .5, "principal": True, "entra": 0, "dura": .02}
PARADO = {"claves": PORTERO, "nombre": "PORTERO", "dato": "sin moverse", "arriba": True, "principal": False, "entra": 4, "guias": False}

def edl(formato="16:9"):
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    LX = 3.1605                                               # en vertical la toma mide 3.16 anchos de cuadro
    cen = lambda c, s=1.0: (.5 - c) * LX * s                  # corrimiento que pone el punto c de la toma al centro

    def frase(t, x=None, y=None, an=None, **k):
        g = dict({"type": "hd_frase", "texto": t, "start": 0, "alto": e(.038, .047)}, **k)
        g["x"], g["y"], g["an"] = x if x is not None else e(.07, .5), y if y is not None else e(.84, .70), an or e("l", "c")
        g.setdefault("ancho", e(.6, .82))
        return g

    def toma(src, dur, ini=0.0, s=(1.0, 1.0), x=0.0, y=0.0, mix=.30, post=None, **k):
        d = {"src": C(src), "dur": dur, "in": ini, "look": look(mix), "cam": {"s": list(s), "x": x if isinstance(x, list) else [x, x], "y": y if isinstance(y, list) else [y, y], "ease": k.pop("ease", "linear"), "auto_blur": False},
             "post": post if post is not None else [TONO]}
        d.update(k)
        return d
    G = lambda t, **k: dict({"type": t, "start": 0}, **k)
    # portería y ángulo vistos desde arriba, a escala: 7.32 m de ancho y 11 m de distancia
    bx, by, my, mx = e((.475, .600, .10, .0973), (.5, .600, .212, .2295))
    p1, p2 = [bx - mx, my], [bx + mx, my]
    # portería de frente, tres zonas iguales
    x0, x1, y0, y1 = e((.20, .80, .20, .5556), (.085, .915, .30, .4556))
    zona = lambda q: [[x0 + (x1 - x0) * q / 3, y0], [x0 + (x1 - x0) * (q + 1) / 3, y0], [x0 + (x1 - x0) * (q + 1) / 3, y1], [x0 + (x1 - x0) * q / 3, y1]]
    shots = [
        # 1. el balón en el punto
        toma("balon", 44, .1, e((1.0, 1.05), (1.0, 1.04)), x=e(0, cen(.475)), gfx=[G("hd_vigilancia", pistas=[{"claves": BALON_PISO, "nombre": "BALÓN", "dato": "11.00 m", "entra": -8, "arriba": v}]), frase(e("Once metros.|Un penal.", "Once metros. Un penal."), tiempos=[-3, -3, 14, 17], y=e(.80, .80), sombra=.9, franja=.34)]),
        # 2. la carrera
        toma("carrera", 40, .02, e((1.03, 1.0), (1.0, 1.0)), x=e(0, [cen(.50), cen(.47)]), gfx=[G("hd_rastreo", auto=5, separa=e(.17, .24), traza=16, recortes=0), frase("Él ya decidió a dónde.", y=e(.86, .150), cada=4)]),
        # 3. el vuelo, desde la red
        *([toma("red", 46, .22, speed=.52, gfx=[G("hd_vigilancia", pistas=[VUELA, PARADO]), frase("El portero no se lanza.", y=.90, start=6, dur=40, cada=4)])] if not v else
          [toma("red", 19, .22, x=[cen(.22), cen(.27)], speed=.52, gfx=[G("hd_vigilancia", pistas=[VUELA])]),      # en vertical no caben los dos: primero el balón, luego él
           toma("red", 31, .60, x=cen(.72), speed=.40, gfx=[G("hd_vigilancia", pistas=[dict(PARADO, entra=0)]), frase("El portero no se lanza.", y=.80, cada=3)])]),
        # 4. gol: umbral y lápiz de luz
        toma("red", 16, 1.02, (1.06, 1.12), x=e(-.10, cen(.735)), y=e(.02, 0), speed=.35, post=[{"type": "hd_umbral", "pre": True, "umbral": .26, "luz": .92}],
             gfx=[G("hd_neon", forma="circulo", x=e(.655, .5), y=e(.50, .45), ancho=e(.25, .72), alto=e(.80, 1.06), color="#ffb27a", traza=6), G("hd_neon", forma="texto", texto="gol", start=2, x=e(.24, .5), y=e(.46, .79), ancho=e(.22, .5), alto=e(.22, .24), color="#ffb27a", traza=5)]),
        # 5. todos preguntan lo mismo
        {"scene": "hd_titulares", "dur": 33, "cada": 3, "sub": "¿Por qué no se *lanzó?*", "look": "none", "fotos": [C("red"), C("carrera")], "medios": ["El Balón", "Tiempo Extra", "La Cancha", "Tercer Tiempo"], "fecha": "EDICIÓN DEL LUNES",
         "titulares": ["El portero que miró pasar el balón", "Quieto en el peor momento", "La afición pide explicaciones", "Un penal, cero reacción", "Se quedó parado", "Nadie entiende al guardameta", "El gol que pudo evitar", "¿En qué estaba pensando?", "Ni un paso", "Once metros y una estatua", "La noche del portero inmóvil"]},
        # 6. el dato, sobre su cara
        toma("cara", 60, .02, e((1.62, 1.68), (1.62, 1.68)), x=e(-.19, [cen(.475, 1.62), cen(.475, 1.68)]), y=e(.31, .31), speed=.31, mix=.42, post=[{"type": "hd_tono", "pre": True, "azul": .35, "luz_azul": .55, "luz": .92}],
             gfx=[G("hd_cintillo", cifra=94, sufijo=" %", texto="de las veces, el portero sí se lanza.", seccion="286 penales de las mejores ligas y torneos", fecha=e("Bar-Eli y otros, 2007", ""), y=e(.745, .672))]),
        # 7. por qué: la geometría sale del balón
        toma("balon", 68, .5, (1.0, 1.03), x=e(0, cen(.475)), post=[dict(TONO, luz=.55, entra=10)], cam_=0,
             gfx=[G("hd_diagrama", trazos=[
                 {"punto": [bx, by], "en_cuadro": 0}, {"linea": [p1, p2], "topes": True, "en_cuadro": 5, "dura": 10}, {"texto": "7.32 m", "en": e([bx + mx + .045, my], [bx, my - .024]), "en_cuadro": 12},
                 {"linea": [[bx, by], [bx, my]], "guiones": True, "tenue": True, "en_cuadro": 12, "dura": 10}, {"texto": "11 m", "en": [bx + e(.024, .055), (by + my) / 2 - .06], "en_cuadro": 19},
                 {"linea": [[bx, by], p1], "en_cuadro": 22, "dura": 10}, {"linea": [[bx, by], p2], "en_cuadro": 22, "dura": 10},
                 {"arco": [bx, by, e(.13, .20), -108.4, -71.6], "acento": True, "cota": "36.8°", "lado": "arriba", "en_cuadro": 32, "dura": 8}, {"zona": [[bx, by], p1, p2], "acento": True, "luz": .13, "en_cuadro": 34}]),
                  frase(e("Tiene que elegir|*antes de ver* a dónde va.", "Tiene que elegir *antes|de ver* a dónde va."), y=e(.83, .80), cada=4, start=10)]),
        # 8. dónde ataja
        toma("carrera", 82, .0, (1.15, 1.2), x=e(-.05, cen(.62, 1.15)), speed=.3, post=[{"type": "hd_tono", "pre": True, "verde": .4, "desenfoque": .022, "luz": .60, "entra": 1}],
             gfx=[G("hd_diagrama", trazos=[
                 {"linea": [[x0, y1], [x0, y0], [x1, y0], [x1, y1]], "en_cuadro": 0, "dura": 14}, {"linea": [[x0 - .05, y1], [x1 + .05, y1]], "tenue": True, "en_cuadro": 4, "dura": 12},
                 {"linea": [zona(1)[0], zona(1)[3]], "guiones": True, "tenue": True, "en_cuadro": 10}, {"linea": [zona(1)[1], zona(1)[2]], "guiones": True, "tenue": True, "en_cuadro": 12},
                 {"texto": "13 %", "en": np_(zona(0)), "en_cuadro": 18, "alto": 1.7}, {"texto": "14 %", "en": np_(zona(2)), "en_cuadro": 24, "alto": 1.7},
                 {"zona": zona(1), "acento": True, "luz": .30, "en_cuadro": 40}, {"texto": "33 %", "en": np_(zona(1)), "en_cuadro": 42, "alto": 2.5},
                 {"texto": "a su derecha", "en": [np_(zona(0))[0], y1 + e(.055, .026)], "en_cuadro": 18}, {"texto": "a su izquierda", "en": [np_(zona(2))[0], y1 + e(.055, .026)], "en_cuadro": 24}, {"texto": "quieto", "en": [np_(zona(1))[0], y1 + e(.055, .026)], "acento": True, "en_cuadro": 42}], alto=e(.027, .031)),
                  frase("Si se lanza, ataja uno de cada siete.", .5, e(.80, .62), "c", start=12, dur=28, cada=2), frase("Si se queda, *uno de cada tres.*", .5, e(.80, .62), "c", start=42, dur=40, cada=3)]),
        # 9. la jugada otra vez, con el otro ángulo
        toma("red", 50, .0, (1.0, 1.0), x=e(0, [cen(.62), cen(.70)]), speed=.45, gfx=[G("hd_vigilancia", pistas=[{"claves": PORTERO, "nombre": e("PORTERO", ""), "principal": True, "entra": 0, "guias": False}]),
             G("hd_testigo", src=C("carrera"), velocidad=.45, **{"in": 1.55}, foco=[.55, .62], zoom=1.15, x=e(.235, .5), y=e(.34, .665), ancho=e(.30, .62), rotulo="el mismo tiro, desde el balón", look=look(.30), tono={"verde": .52, "luz_verde": .74}, start=5), frase(e("Quedarse quieto|era lo mejor.", "Quedarse quieto era lo mejor."), y=e(.83, .125), start=9, cada=3)]),
        # 10. pero
        toma("camina", 66, .1, e((1.0, 1.05), (1.0, 1.04)), x=e(0, cen(.80)), speed=.75, gfx=[frase(e("Pero un gol duele más|*si no te moviste.*", "Pero un gol duele más|*si no te moviste.*"), tiempos=[2, 5, 8, 11, 14, 24, 27, 30, 33], y=e(.80, .72))], tout={"type": "fadeout", "frames": 10}),
    ]
    for s in shots:
        s.pop("cam_", None)
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .20, "grain": .040, "bloom": .14, "soft": .18, "ca": .0008, "cap": .985, "contrast": 1.18, "pivot": 18}, "shots": shots, "captions": [], "gfx": []}

def np_(z):
    """centro de una zona"""
    return [sum(p[0] for p in z) / 4, sum(p[1] for p in z) / 4]

def catalogo(formato="16:9"):
    """Lo que no cabe en la historia: figuras de siempre, puntos seguidos solos, otras tramas y las demás formas a mano."""
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    cen = lambda c, s=1.0: (.5 - c) * 3.1605 * s
    base = lambda src, dur, ini, x, post, gfx, **k: dict({"src": C(src), "dur": dur, "in": ini, "look": look(.30), "cam": {"s": [1.0, 1.04], "x": [x, x], "y": [0, 0], "ease": "linear"}, "post": post, "gfx": gfx}, **k)
    G = lambda t, **k: dict({"type": t, "start": 0}, **k)
    um = lambda trama: [{"type": "hd_umbral", "pre": True, "trama": trama}]
    shots = [
        base("balon", 60, .4, e(0, cen(.475)), [dict(TONO, luz=.50)], [G("hd_diagrama", x=e(.48, .5), y=.59, radio=e(.30, .41), figuras=["circulo", "ejes", "triangulo", "angulo", "espiral", "formula"], formulas=["Ø = 22 cm", "p = 0.8 bar", "m = 430 g"], cada=5)]),
        base("carrera", 40, 1.0, e(0, cen(.48)), [TONO], [G("hd_vigilancia", auto=5, separa=.2, sigue=True, caja=.085)], speed=.45),
        base("red", 48, .9, e(0, cen(.735)), um("lineas"), [G("hd_neon", forma="marco", x=e(.735, .5), y=e(.51, .50), ancho=e(.21, .66), alto=e(.76, 1.30)), G("hd_neon", forma="flecha", x=e(.50, .30), y=e(.40, .20), ancho=e(.18, .40), alto=.22, start=14)], speed=.3),
        base("cara", 48, .1, 0, um("puntos"), [G("hd_neon", forma="flecha", x=e(.66, .5), y=e(.36, .80), ancho=e(.20, .5), alto=.22, espejo=True)], speed=.3, cam={"s": [1.90, 1.95], "x": [e(-.20, cen(.475, 1.90)), e(-.20, cen(.475, 1.95))], "y": [.45, .45], "ease": "linear"}),
        base("balon", 48, 1.0, e(0, cen(.475)), um("grano"), [G("hd_neon", forma="corona", x=e(.475, .5), y=e(.235, .235), ancho=e(.14, .40), alto=e(.16, .20)), G("hd_neon", forma="subrayado", x=e(.475, .5), y=e(.90, .80), ancho=e(.34, .8), start=14)]),
        base("camina", 54, .1, e(0, cen(.80)), [TONO], [G("hd_cintillo", texto="«Me quedé porque creí que iba al centro».", seccion="Lo que no dijo nadie", y=e(.74, .64))], speed=.8),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .20, "grain": .040, "bloom": .14, "soft": .18, "ca": .0008, "cap": .985, "contrast": 1.18, "pivot": 18}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, x):
        json.dump(x, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
