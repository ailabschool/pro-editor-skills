"""«Aquí no te haces fuerte»: un hombre entrena solo, de noche, y UNA palabra a la vez pasa por detrás de su cuerpo.

La técnica es la del reel DgqYwEnh0Mt (una palabra en mayúsculas al centro, que cambia en seco con la voz y se funde por
diferencia con lo que tiene debajo); el texto, las tomas y el montaje son propios. Aquí la palabra queda detrás de
verdad: la escena `pd_toma` recorta a la persona y `pd_palabra` usa ese recorte.

Uso:
    python3 ../../kit/material.py .              -> baja y corta las tomas de material.json (solo la primera vez)
    python3 build_edl.py --formato 16:9          -> palabras.json + edl.json          (1920x1080)
    python3 build_edl.py --formato 9:16          -> palabras.json + edl_916.json      (1080x1920)
    python3 build_edl.py ailab --formato 9:16    -> palabras_ailab.json + edl_ailab.json       (Montserrat, clave en naranja)
    python3 build_edl.py ailab --formato 16:9    -> palabras_ailab.json + edl_ailab_169.json
    python3 build_edl.py                         -> los cuatro
    python3 ../../kit/proedit.py edl.json salida.mp4

Para tu video cambia tres cosas: GUION (lo que dice la voz, o tu propio palabras.json), qué toma va en cada plano y su
encuadre en los dos formatos. Lo demás son medidas del reel.
"""
import json, sys

FPS = 24

# ---------------------------------------------------------------- la voz: (palabra, cuadro en que entra, cuadro en que sale)
GUION = [
    ("Aquí", 0, 10), ("no", 10, 15), ("te", 15, 18), ("haces", 18, 27), ("fuerte.", 27, 42),
    ("Aquí", 45, 54), ("te", 54, 57), ("rompes.", 57, 74),
    ("El", 83, 86), ("esfuerzo", 86, 107), ("abre", 107, 114), ("grietas", 114, 125), ("microscópicas", 125, 150),
    ("en", 150, 153), ("el", 153, 156), ("músculo.", 156, 171),
    ("Mientras", 180, 189), ("cargas,", 189, 201), ("no", 205, 209), ("crece", 209, 218), ("nada.", 218, 230),
    ("El", 240, 243), ("gimnasio", 243, 258), ("solo", 258, 265), ("hace", 265, 272), ("la", 272, 275), ("pregunta.", 275, 291),
    ("La", 302, 305), ("respuesta", 305, 319), ("llega", 319, 326), ("después.", 326, 342),
    ("Cuando", 354, 361), ("sueltas.", 361, 375),
    ("Cuando", 386, 393), ("paras.", 393, 407),
    ("Cuando", 424, 432), ("apagas", 432, 443), ("la", 443, 446), ("luz.", 446, 472),
]

def palabras():
    """La misma forma que da faster-whisper: lista de {"w", "s", "e"} en segundos."""
    return [{"w": w, "s": round(a / FPS, 4), "e": round(b / FPS, 4)} for w, a, b in GUION]

# ---------------------------------------------------------------- el montaje
# Cada plano: cuadros (o (16:9, 9:16) si el corte cae en otro lado), toma 16:9 y toma 9:16. Una toma es (archivo, segundo de entrada, encuadre[, luz del fondo]).
# Encuadre = (escala inicial, escala final, x inicial, x final, y): la persona se corre a un lado para que la palabra,
# que siempre va al centro, asome completa por el otro. Los cortes caen 3 o 4 cuadros DESPUÉS de que cambia la palabra:
# la voz va adelante y la misma palabra se ve detrás de dos planos distintos (en el reel, 15 de 19 cortes la cruzan).
def cae(f0):                                    # la barra baja sin saltos aunque la interrumpa el parpadeo
    return round(.50 + (f0 - 48) / FPS, 4)

CAE_H, CAE_V = (1.40, 1.40, -.19, -.19, 0), (1.26, 1.26, -.22, -.22, .12)
CERCA_H, CERCA_V = (1.15, 1.15, 0, 0, 0), (1.0, 1.0, 0, 0, 0)
PLANOS = [
    (31, ("cuerda", .46, (1.26, 1.31, .11, .13, 0)),       ("v_cuerda", .18, (1.52, 1.56, .255, .27, .06))),    # aquí no te haces
    (17, ("alza", .42, (1.20, 1.20, .06, .06, .03)),       ("v_alza", .35, (1.18, 1.21, -.08, -.08, 0), .55)),      # fuerte
    (12, ("cae", cae(48), CAE_H, .45),                          ("cae", cae(48), CAE_V, .5)),                           # aquí te
    # rompes: parpadeo entre dos tomas (1 o 2 cuadros cada una) mientras la palabra se queda quieta
    (2,  ("cae", cae(60), CAE_H, .45),                          ("cae", cae(60), CAE_V, .5)),
    (1,  ("cuerda_cerca", .26, CERCA_H),                   ("cuerda_cerca", .26, CERCA_V)),
    (2,  ("cae", cae(63), CAE_H, .45),                          ("cae", cae(63), CAE_V, .5)),
    (2,  ("cuerda_cerca", .32, CERCA_H),                   ("cuerda_cerca", .32, CERCA_V)),
    (1,  ("cae", cae(67), CAE_H, .45),                          ("cae", cae(67), CAE_V, .5)),
    (2,  ("cuerda_cerca", .44, CERCA_H),                   ("cuerda_cerca", .44, CERCA_V)),
    (18, ("cae", cae(70), (1.40, 1.44, -.19, -.22, 0), .45), ("cae", cae(70), (1.26, 1.29, -.22, -.42, .12), .5)),     # respira
    (22, ("barra", .28, (1.60, 1.62, .295, .30, .19)),      ("v_barra", .30, (1.06, 1.09, -.028, -.028, 0), .55)),      # el esfuerzo
    (19, ("sudor", .30, (1.28, 1.30, .13, .13, .02)),      ("sudor", .30, (1.0, 1.02, .28, .28, 0))),          # abre grietas
    (31, ("sube", .32, (1.32, 1.32, -.155, -.155, 0)),       ("v_sube", .38, (1.24, 1.24, .12, .12, 0))),              # microscópicas en el
    (24, ("empuja", .30, (1.14, 1.16, .03, .03, 0)),       ("empuja", .30, (1.0, 1.0, -.05, -.05, 0))),          # músculo
    (24, ("lejos", .32, (1.55, 1.60, .08, .08, 0), .75),   ("lejos", .32, (1.25, 1.28, .10, .10, 0), .6)),         # mientras cargas
    (8,  ("bici", .20, (1.10, 1.10, 0, 0, 0)),             ("bici", .20, (1.05, 1.05, -.06, -.06, 0))),          # no crece
    (5,  ("sudor2", .30, (1.45, 1.45, .22, .22, .04)),         ("sudor2", .30, (1.10, 1.10, .50, .50, 0))),            # inserto relámpago
    (16, ("bici", .78, (1.10, 1.10, 0, 0, 0)),             ("bici", .78, (1.05, 1.05, -.06, -.06, 0))),          # nada
    (40, ("ancho", .30, (1.04, 1.09, 0, 0, 0)),            ("ancho", .30, (1.05, 1.09, -.02, -.02, 0))),       # el gimnasio solo hace la
    (23, ("mira", .76, (1.60, 1.66, -.295, -.31, .08)),    ("v_mira", .60, (1.18, 1.22, 0, 0, .085))),             # pregunta
    (50, ("respira", .20, (1.40, 1.43, .19, .20, .17)),    ("v_estira", .30, (1.16, 1.20, -.205, -.205, 0))),          # la respuesta llega después
    ((41, 28), ("suelta", .12, (1.16, 1.20, .07, .08, 0)), ("v_suelta", .55, (1.38, 1.42, 0, 0, .18), .55)),           # cuando sueltas
    ((17, 30), ("hinca", .45, (1.30, 1.30, .14, .14, 0)),  ("hinca", 0, (1.0, 1.0, .33, .33, 0))),           # paras
    (64, ("final", .22, (1.18, 1.24, .08, .09, 0)),        ("final", .22, (1.26, 1.32, -.20, -.14, .13))),        # cuando apagas la luz
    (8,  None, None),                                                                                           # negro
]

# ---------------------------------------------------------------- las lámparas del final: el gimnasio se apaga por partes con «LUZ»
# (cuadro del plano, zona de la toma: x0, y0, x1, y1), de izquierda a derecha. Sin zona = todo: queda la palabra sola y luego negro.
APAGA = [(40, (0, 0, .30, 1)), (44, (.30, 0, .60, 1)), (48, (.60, 0, 1, 1)), (53, None)]

NEUTRO = {"vignette": .28, "grain": .022, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}      # grano muy leve: une tomas y letra

def planos(formato):
    v = formato == "9:16"
    out = []
    for dur, h_, v_ in PLANOS:
        t = v_ if v else h_
        dur = dur[v] if isinstance(dur, tuple) else dur
        if t is None:
            out.append({"src": "black", "dur": dur, "color": "#000000"})
            continue
        a, ini, (s0, s1, x0, x1, y), *fondo = t
        p = {"scene": "pd_toma", "src": f"src/{a}.mp4", "in": ini, "dur": dur,
             "encuadre": {"s": [s0, s1], "x": [x0, x1], "y": y}}
        if fondo:                                                # el techo claro y la pared se bajan para que la letra no se pierda
            p["luz"] = {"fondo": fondo[0]}
        if a == "final":
            p["apaga"] = [{"desde": d, "zona": list(z)} if z else {"desde": d} for d, z in APAGA]
        out.append(p)
    return out

def edl(formato, estilo="original"):
    w, h = (1080, 1920) if formato == "9:16" else (1920, 1080)
    nombre = "palabras.json" if estilo == "original" else "palabras_ailab.json"
    json.dump(palabras(), open(nombre, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    sh = planos(formato)
    total = sum(s["dur"] for s in sh)
    g = {"type": "pd_palabra", "start": 0, "dur": total, "palabras_json": nombre, "estilo": estilo, "detras": "persona"}
    if estilo == "original":                    # la del reel: gris metálica, por diferencia, y a través del cuerpo queda un eco
        g.update({"fantasma": .24, "sombra": .5, "tinte": .3, "textura": .2,       # gris parejo y lisa…
                  "texturas": {"grietas": 1.5, "microscópicas": 1.5}})             # …menos donde las grietas dicen algo
    else:                                       # Versión AI Lab School: Montserrat blanca, la palabra que carga la idea en naranja
        g.update({"claves": ["rompes", "pregunta", "luz"], "max_tapado": 1.0, "fantasma": .22, "sombra": .45,
                  "y": .45 if formato == "9:16" else .483, "alto": .052 if formato == "9:16" else .108})    # misma altura: sirve el mismo encuadre
    return {"w": w, "h": h, "fps": FPS, "finish": NEUTRO, "shots": sh, "gfx": [g]}

SALIDA = {("original", "16:9"): "edl.json", ("original", "9:16"): "edl_916.json",
          ("ailab", "9:16"): "edl_ailab.json", ("ailab", "16:9"): "edl_ailab_169.json"}

if __name__ == "__main__":
    a = sys.argv[1:]
    formato = a[a.index("--formato") + 1] if "--formato" in a else None
    if formato not in (None, "16:9", "9:16"):
        raise SystemExit("--formato 16:9 | 9:16")
    for (est, fm), nombre in SALIDA.items():
        if (formato and fm != formato) or (a and est != ("ailab" if "ailab" in a else "original")):
            continue
        json.dump(edl(fm, est), open(nombre, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(nombre)
