"""Ejemplo «Seis cortes»: el arranque de una serie documental sobre la silla del barbero. 24 fps, 22.4 s.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json

Cada pieza del plugin pc_portadas_cierres sale donde la frase la pide: la trama abre, la capa del barbero lleva al título que se
corta, «todo el barrio» es un muro de pantallas, los tres cortes que no se olvidan son un tríptico, «entras siendo uno» es un
match cut, el diario trae la noticia de que ahí no se cuenta nada y seis tiras arman el cartel.
Las tomas son de Mixkit y no vienen en el repo: python3 ../../kit/material.py . las baja y las corta.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda n: "src/%s.mp4" % n
CREMA, OXIDO = "#efe6d4", "#7c2a20"
# un solo etalonaje para cinco rodajes distintos: sombra fría, piel cálida, color contenido
def look(mix=.42, gamma=1.0):
    return {"stops": [[0, "#050506"], [.30, "#231f1f"], [.62, "#8f775f"], [1, "#f3e5cc"]], "mix": mix, "gamma": gamma}

DIARIO = ("Nadie del barrio lo niega: en esa silla se ha pedido perdón, se ha pedido trabajo y se ha pedido fiado. Lo raro es que nunca se sabe de quién. "
          "El barbero contesta siempre lo mismo, sin dejar de cortar. Dice que las manos oyen mejor que los oídos y que lo que oyen se barre al final del día con todo lo demás. "
          "Los clientes entran con prisa y salen despacio. Unos hablan del jefe, otros del hijo que ya no llama, y hay quien no dice nada y también se va más ligero. "
          "Preguntamos qué fue lo más difícil que ha escuchado. Apagó la máquina, sacudió la capa y miró la puerta. El siguiente ya se estaba sentando. "
          "Así que esta nota termina donde empezó: con una silla vacía, un espejo enfrente y alguien que está a punto de contar algo que usted no va a leer aquí. "
          "Si quiere saberlo, dice, hay que venir a sentarse. Son veinte minutos. La plática no se cobra.")

def edl(formato="16:9"):
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h                        # valor según formato

    def toma(src, dur, ini=0.0, s=(1.04, 1.0), x=0.0, y=0.0, mix=.42, **k):
        d = {"src": C(src), "dur": dur, "in": ini, "look": look(mix), "cam": {"s": list(s), "x": x if isinstance(x, list) else [x, x], "y": y if isinstance(y, list) else [y, y], "ease": "linear"}}
        d.update(k)
        return d

    def frase(t, x=None, y=None, an=None, **k):
        g = dict({"type": "pc_frase", "texto": t, "start": 0}, **k)
        if x is not None: g["x"] = x
        if y is not None: g["y"] = y
        if an: g["an"] = an
        return g

    muro = [C("m%02d" % q) for q in range(1, 22)]
    shots = [
        # 1. la trama de imprenta se vuelve toma
        {"scene": "pc_apertura", "dur": 36, "src": C("navaja"), "in": .1, "aclara": 11, "foco": e([.5, .5], [.605, .5]), "zoom": [1.06, 1.0], "look": look(.40), "hueco": e([.86, .155, .34, .20, .0], [.5, .70, .74, .13, .86]),
         "gfx": [frase("Cada quince días", e(.945, .5), e(.155, .70), e("r", "c"), tiempos=[-3, -3, -3])]},
        toma("filo", 28, 0.0, (1.03, 1.07), x=e(0, .42), gfx=[frase("le entregas el cuello", e(.53, .5), e(.5, .70), e("l", "c"), ancho=e(.40, .8), tiempos=[0, 0, 7, 7])]) if not v else
        toma("cuello_v", 28, 0.1, (1.05, 1.0), gfx=[frase("le entregas el cuello", tiempos=[0, 0, 7, 7], y=.70)]),
        toma("mirada", 28, 1.0, (1.0, 1.05), gfx=[frase("a un *desconocido.*", .40, .20, "l", tiempos=[0, 0, 6])]) if not v else
        toma("barbero_v", 28, 0.1, (1.0, 1.05), gfx=[frase("a un *desconocido.*", tiempos=[0, 0, 6], y=.70)]),
        toma("tijera", 7, .4, (1.0, 1.03), x=e(0, .30)),
        toma("maquina", 7, .5, (1.0, 1.03), x=e(0, .10)),
        toma("espuma", 7, 1.4, (1.0, 1.03), x=e(0, .35), mix=.55, fx={"gain": .80}),
        # 2. la capa tapa el cuadro: corte escondido hacia el título
        toma("capa", 26, .06, (1.0, 1.0), x=e(0, -.42), fx={"gain": 1.38}),
        toma("silla", 58, .2, (1.10, 1.02), x=e(.05, .62), y=e(-.01, 0), tin={"type": "dip", "frames": 1}, fx={"gain": [.70, 1.12]},
             gfx=[{"type": "pc_titulo", "texto": "SEIS CORTES", "corta": "CORTES", "sub": "una serie documental", "start": 2, "dur": 56, "corta_en": 22, "y": e(.5, .45)}]),
        # 3. «todo el barrio»
        {"scene": "pc_muro", "dur": 42, "srcs": muro, "palabra": "Por esta silla|pasa todo el barrio.", "palabra_en": 7, "look": look(.62)},
        # 4. tres cortes que no se olvidan
        {"scene": "pc_triptico", "dur": 74, "src": C("cliente"), "in": .2, "lados": [[C("joven"), .1], [C("dormido"), .3]], "inicio": 27, "aleja": 17, "look": look(.58),
         "focos": e([[.46, .5], [.54, .5], [.80, .45]], [[.5, .42], [.55, .5], [.72, .42]]), "rotulos": ["el primero", "el de la boda", "el del adiós"], "rotulos_en": [44, 52, 60], "looks": [None, None, look(.88, .70)],
         "gfx": [frase("Hay cortes que no se olvidan:", e(.07, .5), e(.80, .70), e("l", "c"), dur=27, cada=2)]},
        # 5. match cut: mismo sitio, otra persona
        {"scene": "pc_matchcut", "dur": 60, "corte": 27, "respiro": 5, "src": C("toalla"), "in": .10, "src2": C("espuma"), "in2": .2, "zoom": e(1.36, 1.25), "foco": e([.465, .42], [.436, .4815]), "giro": e(4, 0),
         "zoom2": e(1.0, 1.0), "foco2": e([.5, .5], [.46, .5]), "rotulo": "Entras siendo *uno.*", "rotulo2": "Sales siendo *otro.*", "rotulo_en": 3, "look": look(.58)},
        # 6. el diario que no cuenta nada
        {"scene": "pc_hoja", "dur": 58, "src": C("espuma"), "in": 1.7, "look_base": look(.58), "src2": C("rasura"), "in2": .2, "cabecera": "El Diario del Barrio", "fecha": "EDICIÓN DE LA TARDE", "seccion": "OFICIOS",
         "titulo": e("Lo que se dice en la silla|no sale en el periódico", "Lo que se dice|en la silla no sale|en el periódico"), "texto": DIARIO, "pie_foto": "La silla, un jueves a media tarde.", "look": "none", "clean": False},
        # 7. seis tiras, un cartel
        {"scene": "pc_cartel", "dur": 58, "tiras": 6, "src": C("rasura"), "in": .3, "foco": [.56, .42], "zoom": 1.0, "titulo": "SEIS CORTES", "corta": "CORTES", "arriba": "SEIS HISTORIAS, UNA SILLA", "pie": "UNA SERIE DOCUMENTAL",
         "pared": [C("silla"), 1.0], "cada": 2, "cae": 8, "look": "none"},
        {"scene": "pc_cierre", "dur": 48, "src": C("silla"), "in": 1.9, "zoom": e(1.22, 1.0), "foco": e([.60, .42], [.56, .5]), "toma_luz": .58, "toma_luz_fin": .36, "marca": "SEIS CORTES", "corta": "CORTES", "lema": "Siéntate. Te toca.", "look": look(.45)},
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .16, "grain": .036, "bloom": .14, "soft": .22, "ca": .0008, "cap": .985, "contrast": 1.15, "pivot": 16}, "shots": shots, "captions": [], "gfx": []}

def catalogo(formato="16:9"):
    """Las piezas que no caben en la historia, con el mismo mundo: capítulos, láminas, producto y dato suelto de «Seis cortes»."""
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    shots = [
        {"scene": "pc_apertura", "dur": 48, "src": C(e("filo", "cuello_v")), "in": .1, "velocidad": .8, "aclara": 12, "zoom": [1.05, 1.0], "look": look(.42), "hueco": e([.74, .5, .44, .5, .8], [.5, .86, .95, .22, .8]),
         "lineas": ["LA PRIMERA", "VEZ"], "alto": e(.056, .060), "x": e(.735, .5), "y": e(.5, .835), "inicio": 4, "cada": 3},
        {"scene": "pc_objeto3d", "dur": 66, "cara": C("cliente"), "in": .6, "aspecto": e(.66, .66), "ancho": e(.62, .66), "grosor": .10, "satelites": 0, "fuente": "bodoni", "serie": "CAPÍTULO DOS", "titulo": "El corte|de la boda",
         "color": "#5a3b29", "fondo": "#0a0807", "giro": [-46, 14], "look": look(.50)},
        {"scene": "pc_revelado", "dur": 84, "arriba": "HECHAS A MANO", "titulo": "SEIS|NAVAJAS", "sub": "una para cada corte", "pie": "LATA DE COLECCIÓN", "palabras": ["acero al carbono", "cacha de olivo", "filo de barbero", "estuche de lata"], "look": "none"},
        {"scene": "pc_cartel", "dur": 72, "marca": "SEIS CORTES", "pie": "LÁMINA 3", "imagenes": [[C("tijera"), .2], [C("maquina"), .3], [C("espuma"), .6], [C("rasura"), .4]], "focos": e([[.42, .5], [.5, .5], [.42, .45], [.60, .45]], [[.55, .5], [.5, .5], [.50, .45], [.62, .45]]),
         "titulo": e("Cuatro manos, *una* silla", "Cuatro manos,|*una* silla"), "look": "none"},
        {"scene": "pc_diagonal", "dur": 96, "cada": 32, "variantes": [
            {"src": C("tijera"), "in": .1, "titulo": "Tijera", "detalle": "la que no perdona", "foco": e([.42, .5], [.5, .5])},
            {"src": C("maquina"), "in": .1, "titulo": "Máquina", "detalle": "del uno al cuatro", "foco": e([.45, .5], [.5, .5])},
            {"src": C("filo"), "in": .2, "titulo": "Navaja", "detalle": "la que pide confianza", "foco": e([.40, .5], [.5, .5])}], "look": look(.45)},
        {"scene": "pc_tarjeta", "dur": 60, "cada": 20, "src": C("silla"), "in": .5, "foco": [.5, .45], "linea": "Su próxima cita:", "palabras": ["MAÑANA", "EL JUEVES", "HOY"], "pie": "SEIS CORTES", "look": "none"},
        {"scene": "pc_zigzag", "dur": 84, "cada": 16, "items": [
            {"src": C("toalla"), "titulo": "1. Vapor", "texto": "La toalla abre el poro y cierra la boca.", "foco": e([.5, .45], [.45, .45]), "zoom": e(1.0, 1.25)},
            {"src": C("espuma"), "in": .6, "titulo": "2. Espuma", "texto": "Se bate a mano, en el sentido del reloj.", "foco": e([.45, .45], [.45, .45])},
            {"src": C("rasura"), "in": .3, "titulo": "3. Filo", "texto": "Una pasada a favor. La otra, con permiso.", "foco": e([.60, .45], [.62, .45])}], "look": look(.55)},
        {"scene": "pc_partida", "dur": 72, "rota": 12, "srcs": [[C("navaja"), .4], [C("maquina"), .3], [C("mirada"), 1.2], [C("tijera"), .3], [C("espuma"), 1.0], [C("joven"), .6]], "focos": e([[.62, .5], [.5, .5], [.66, .5], [.45, .5], [.45, .5], [.42, .5]], [[.55, .5]] * 6),
         "texto": e("No venimos por el corte.|Venimos por los *veinte*|*minutos* de plática.", "No venimos por el corte.|Venimos por los *veinte* *minutos*|de plática."), "cada": 5, "look": look(.48)},
        {"scene": "pc_emblemas", "dur": 90, "cada": 30, "src": C("silla"), "in": .4, "foco": e([.5, .5], [.62, .5]), "formas": ["navaja", "tijera", "peine"], "rotulos": ["cortar", "igualar", "*acomodar*"], "look": look(.40)},
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .16, "grain": .036, "bloom": .14, "soft": .22, "ca": .0008, "cap": .985, "contrast": 1.15, "pivot": 16}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, x):
        json.dump(x, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
