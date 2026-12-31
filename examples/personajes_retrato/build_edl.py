#!/usr/bin/env python3
"""Ejemplo de las piezas de retrato de personaje: Johnnie Gray, el maquinista de «La General» (1926, dominio público).
  python3 build_edl.py                    # escribe edl_916.json y edl_169.json
  python3 build_edl.py --formato 9:16     # solo uno
Cambia textos, clips y cuadros (`en`). Los tamaños salen solos del formato."""
import argparse, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
S = "src/%s.mp4"


def v(n, en=0.0, foco=(.5, .42), zoom=1.0):
    return {"src": S % n, "in": en, "foco": list(foco), "zoom": zoom}


def planos(vert):
    return [
        {"scene": "pj_marco", "dur": 114, "srcs": [v("retrato", 0, (.5, .62), 1.55), v("novia", .3, (.5, .4), 1.1), v("biela", .1, (.27, .45), 1.15)], "cambia": 34,
         "lados": [{"lado": "arriba", "t": "TENÍA DOS AMORES", "en": 0}, {"lado": "derecha", "t": "SU LOCOMOTORA", "en": 20},
                   {"lado": "abajo", "t": "Y UNA MUJER", "en": 40}, {"lado": "izquierda", "t": "PERDIÓ A LAS DOS", "en": 62, "acento": True}],
         "remate": {"t": "sin entender por qué.", "en": 80}},
        {"scene": "pj_corrido", "dur": 94, "filas": [
            {"t": "SE FORMA", "en": 0, "src": dict(v("fila"), speed=.38), "x": .76}, {"t": "DA SU NOMBRE", "en": 12},
            {"t": "DICE SU OFICIO", "en": 24, "src": dict(v("empleado", 0, (.5, .4), 1.1), speed=.75), "x": .22}, {"t": "LO RECHAZAN", "en": 38},
            {"t": "Y NADIE", "en": 52, "src": v("rechazado", 0, (.78, .45), 1.5), "x": .70}, {"t": "LE DICE POR QUÉ", "en": 62, "acento": True}]},
        {"scene": "pj_cargos", "dur": 118, "src": v("retrato", 0, (.5, .575), 3.4), "rotulo": "acusado",
         "lista": ["Cobarde", "No se formó", "Ni lo intentó", "Prefiere a su locomotora", "Le mintió a la novia", "Avergüenza a la familia",
                   "No sonríe nunca", "Ni en su propia foto", "Buen maquinista,|eso sí"], "marca": [8]},
        {"src": S % "biela2", "in": 0, "speed": .75, "dur": 50, "cam": {"s": [1.02, 1.07]}, "look": "none", "fx": {"gain": .74},
         "gfx": [{"type": "te_lista", "start": 4, "dur": 46, "lineas": ["No discute.", "No explica.", "Se sienta."], "tiempos": [0, 10, 20], "alto": .062, "over_finish": True, "y": .70 if vert else .42}]},
        {"src": S % "tren", "in": 0, "dur": 78, "foco": [.52, .4], "cam": {"s": [1.0, 1.06]}, "look": "none", "fx": {"gain": .74},
         "gfx": [{"type": "te_escalera", "start": 6, "dur": 72, "niveles": ["Y un día", "le roban", "EL TREN"], "fuentes": ["media", "cursiva", "condensada"], "tamanos": [.062, .11, .30],
                  "acento": "#d9152c", "tiempos": [0, 4, 8, 20, 26, 38, 40], "over_finish": True, "y": .56 if vert else .40}]},
        {"src": S % "via", "in": .2, "dur": 54, "cam": {"s": [1.0, 1.05]}, "look": "none"},
        {"scene": "pj_escalera", "dur": 112, "items": [
            {"src": v("corre", 0, (.45, .5), 1.15), "t": "CORRE", "en": 0, "t_en": 4}, {"src": v("armon", .4, (.5, .45), 1.3), "t": "EN LO QUE|ENCUENTRE", "en": 20, "t_en": 24},
            {"src": v("canon", 0, (.42, .5)), "t": "Y ROBA|OTRO TREN", "en": 44, "t_en": 48, "voz": "acento"}, {"src": v("solo", .2, (.6, .4), 1.25), "t": "él solo.", "en": 72, "t_en": 78, "voz": "suave", "escala": 1.3}]},
        {"scene": "pj_muro", "dur": 92, "palabra": "INSISTE", "alterna": .45, "ventanas": [
            {"src": v("durmiente", .5, (.5, .55), 1.2), "en": 8, "x": .40 if vert else .24, "y": .20 if vert else .30},
            {"src": v("cabina", .2, (.5, .5), 1.1), "en": 22, "x": .60 if vert else .74, "y": .37 if vert else .38},
            {"src": v("canon2", 0, (.45, .4), 1.05), "en": 36, "x": .42 if vert else .46, "y": .54 if vert else .60}],
         "pie": {"t": "Un hombre contra un tren completo", "en": 50}},
        {"scene": "pj_franjas", "dur": 156, "items": [
            {"src": v("durmiente", 1.2, (.5, .60), 1.15), "t": "Quita los troncos,", "en": 0}, {"src": v("cabina", .6, (.6, .33), 1.0), "t": "acomoda la leña,", "en": 26},
            {"src": v("lena", .4, (.5, .06), 1.0), "t": "alimenta la caldera", "en": 50}, {"src": dict(v("ejercito", 0, (.42, .42), 1.05), speed=.6), "t": "y no ve el ejército de atrás.", "en": 76, "cada": 5, "acento": True}]},
        {"scene": "pj_casillas", "dur": 104, "titulo": "VALIENTE", "items": [
            {"src": v("mesa", 0, (.42, .4), 1.3)}, {"src": v("ojo", 0, (.33, .5), 1.6), "antes": "sin que", "t": "nadie", "en": 34},
            {"src": v("rayo", 0, (.35, .55), 1.5), "antes": "se lo", "t": "pidiera", "en": 54, "acento": True}, {"src": v("pareja", 0, (.55, .45), 1.2)}]},
        {"scene": "pj_firma", "dur": 92, "src": v("biela2", 1.75, (.62, .55), 1.0), "y": .30, "silencio": 30, "frase": ["yo", "soy", "ese."], "tiempos": [30, 36, 42]},
        {"scene": "pj_posdata", "dur": 124, "ah": "Ah,", "teclea": "antes de que|se me olvide…", "cambio": 46, "red": "Tu canal", "cuenta": ["NOMBRE DE", "LA SERIE"],
         "enlace": "tucanal.com/laserie", "promesa": "MÁS|PERSONAJES", "miniaturas": [v("corre", 1.2, (.5, .5), 1.2), v("novia", .6, (.5, .4), 1.2), v("canon", .6, (.4, .4))]},
    ]


def edl(fmt):
    vert = fmt == "9:16"
    P = planos(vert)
    for p in P:
        if p.get("scene"):
            p["clean"] = True               # papel y negro planos: sin el acabado de película
    w, h = (1080, 1920) if vert else (1920, 1080)
    return {"w": w, "h": h, "fps": 24, "shots": P}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", choices=["9:16", "16:9"])
    a = ap.parse_args()
    for f, n in (("9:16", "edl_916.json"), ("16:9", "edl_169.json")):
        if a.formato in (None, f):
            json.dump(edl(f), open(os.path.join(AQUI, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(n)
