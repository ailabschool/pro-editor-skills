"""Reconstrucción completa del reel DfFjNVpIR1A (11 s, 60 fps): texto enorme DETRÁS de la persona.
Tiempos en cuadros a 60 fps, medidos cuadro a cuadro en el original. Uso:
    python3 build_edl.py            -> edl.json          (reconstrucción fiel)
    python3 build_edl.py ailab      -> edl_ailab.json    (Versión AI Lab School, vertical 1080x1920)
    python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, sys
SRC = "src/conferencista_grand_design_1720.mp4"
NEUTRO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}   # el texto llega a rojo/blanco puros
ROJO = "#ff0000"

def fiel():
    frases = [
        # 1) didona condensada, sin subtítulo. Entra en el cuadro 35, relevada en el 78.
        {"texto": "NO ES MAGIA", "fuente": "didona", "tracking": .05, "start": 35, "dur": 43, "caja": [.103, .069, .872, .584],
         "color": ROJO, "estados": "auto"},
        # 2) didona + subtítulo caligráfico (aparece 53 cuadros después). 78 → 234.
        {"texto": "ES DISCIPLINA", "fuente": "didona", "tracking": .05, "start": 78, "dur": 156, "caja": [.092, .092, .916, .58],
         "color": ROJO, "estados": "relevo",
         "sub": {"texto": "un prompt cada mañana", "estilo": "caligrafica", "x": .066, "y": .636, "alto": .1,
                 "start": 53, "estados": "sub"}},
        # 3) sans negrita extendida + subtítulo sans fino en mayúsculas. 234 → 317.
        {"texto": "A DIARIO", "fuente": "sans", "start": 234, "dur": 83, "caja": [.044, .19, .933, .494],
         "color": ROJO, "estados": "golpe",
         "sub": {"texto": "AUNQUE NADIE MIRE.", "estilo": "sans", "x": .056, "y": .582, "alto": .058,
                 "start": 38, "estados": [[4, "in", .4, .004], [3, "in", 1, 0], [3, "off", 0, 0], [0, "in", 1, 0]]}},
        # hueco sin texto: 317 → 380 (63 cuadros = 1.05 s)
        # 4) didona + caligráfica. 380 → 535.
        {"texto": "LA IA PREMIA", "fuente": "didona", "tracking": .05, "start": 380, "dur": 155, "caja": [.055, .078, .904, .599],
         "color": ROJO, "estados": "tras_hueco",
         "sub": {"texto": "al que no se rinde", "estilo": "caligrafica", "x": .061, "y": .667, "alto": .1,
                 "start": 37, "estados": "sub_suave"}},
    ]
    plano = {"scene": "tb_plano", "dur": 537, "src": SRC, "in": 0.0,
             "plate_cam": {"s": 1.0, "x": .15, "y": .09},
             "etalonaje": {"exposicion": .86, "vineta": .4},
             "mascara": {"modelo": "multiclase", "suaviza": .0025, "contrae": .001},
             "frases": frases,
             "marca": {"texto": "AI LAB SCHOOL ©", "x": .5, "y": .902, "alto": .012, "tracking": .3, "opacidad": 1}}
    cierre = {"scene": "tb_cierre", "dur": 121, "clean": True,
              "lineas": [{"texto": "AI LAB™", "fuente": "ExtraBold", "x": .5, "y": .517, "alto": .048, "start": 1, "cada": 1.6}]}
    return {"w": 1920, "h": 1080, "fps": 60, "finish": NEUTRO, "shots": [plano, cierre]}

def ailab():
    """Versión AI Lab School: vertical, Montserrat Black + naranja, título solo en el gancho, CTA de comentar y seguir."""
    N = "#ff7a1a"
    frases = [
        {"texto": "NO ES", "fuente": "black", "start": 20, "dur": 70, "caja": [.06, .06, .94, .30], "ajuste": "ancho",
         "color": N, "estados": "auto"},
        {"texto": "MAGIA", "fuente": "black", "start": 90, "dur": 150, "caja": [.06, .06, .94, .30], "ajuste": "ancho",
         "color": N, "estados": "relevo",
         "sub": {"texto": "es práctica", "estilo": "caligrafica", "x": .56, "y": .25, "alto": .05, "start": 50}},
    ]
    plano = {"scene": "tb_plano", "dur": 420, "src": SRC, "in": 0.0, "plate_cam": {"s": 1.0, "x": -.05, "y": -.015},
             "mascara": {"modelo": "multiclase", "suaviza": .0025, "contrae": .001}, "frases": frases}
    cierre = {"scene": "tb_cierre", "dur": 150, "clean": True, "lineas": [
        {"texto": "COMENTA «IA»", "fuente": "black", "x": .5, "y": .47, "alto": .03, "color": N, "start": 1, "cada": 2.6},
        {"texto": "y síguenos: AI Lab School", "fuente": "SemiBold", "x": .5, "y": .52, "alto": .014, "start": 40, "cada": 1.5}]}
    return {"w": 1080, "h": 1920, "fps": 60, "finish": NEUTRO, "shots": [plano, cierre]}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ailab":
        json.dump(ailab(), open("edl_ailab.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("edl_ailab.json")
    else:
        json.dump(fiel(), open("edl.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("edl.json")
