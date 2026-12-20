"""Reconstrucción del efecto de texto del reel DgqYwEnh0Mt (0–15.33 s, 460 cuadros a 30 fps): UNA palabra en
mayúsculas al centro que cambia con cada palabra de la voz y parece ir detrás del sujeto (fusión diferencia al 83.5 %).
v2 (dic 2026): estilo «original» medido de nuevo — Overused Grotesk Black, degradado del reel, bisel y textura lisa,
acentos que bajan el bloque 14 px.

Los tiempos de cada palabra son los del original (cuadro de entrada y salida medidos uno por uno); el texto es propio.
Los cortes de plano caen en los mismos cuadros que en el original (68, 239, 290, 331) y el texto los cruza.

Uso:
    python3 build_edl.py            -> palabras.json + edl.json        (fiel, 1920x1080)
    python3 build_edl.py ailab      -> palabras_ailab.json + edl_ailab.json   (Versión AI Lab School, 1080x1920)
    python3 build_edl.py --formato 9:16         -> edl_916.json        (fiel en vertical, 1080x1920)
    python3 build_edl.py ailab --formato 16:9   -> edl_ailab_169.json  (AI Lab School en horizontal, 1920x1080)
    python3 ../../kit/proedit.py edl.json salida.mp4
El plugin elige solo el tamaño y la altura de la palabra según el formato; aquí solo cambia el encuadre de los planos.
"""
import json, sys

FPS = 30
# (palabra propia, cuadro de entrada, cuadro de salida) — cuadros 1..N del original, ambos incluidos
GUION = [
    ("Tu", 1, 6), ("mejor", 8, 21), ("resultado", 22, 40), ("hoy", 41, 44), ("nace", 45, 51), ("y", 57, 57),
    ("crece", 58, 65), ("en", 66, 69), ("silencio,", 70, 89), ("practicando", 90, 107), ("lo", 108, 111),
    ("básico", 112, 124), ("diariamente.", 125, 143),
    # pausa de 23 cuadros sin texto (144–166), igual que el original
    ("La", 167, 171), ("técnica", 172, 189), ("verdadera", 190, 206), ("aparece", 207, 219), ("luego", 220, 231),
    ("y", 232, 236), ("exige", 237, 248), ("un", 249, 251), ("esfuerzo", 252, 264), ("de", 265, 268),
    ("semanas", 269, 276), ("enteras,", 282, 296), ("midiendo", 297, 310), ("lo", 311, 315),
    ("logrado.", 316, 329), ("Tu", 339, 342), ("equipo", 343, 352), ("lo", 353, 357), ("percibirá,", 358, 377),
    ("transformando", 387, 411), ("rápido", 412, 424), ("sus", 425, 431), ("propios", 432, 446),
    ("límites.", 447, 459),
]

def palabras(guion=GUION):
    """Formato de entrada: lista de {"w","s","e"} en segundos, como las palabras de faster-whisper."""
    return [{"w": w, "s": round((a - 1) / FPS, 3), "e": round(b / FPS, 3)} for w, a, b in guion]

NEUTRO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}
# gimnasio en penumbra: negros azulados, medios gris azul, luces frías (medido en el original: sombras ≈ #04050a)
NOCHE = {"stops": [[0, "#030409"], [.25, "#0c0f17"], [.5, "#363d4d"], [.75, "#7f889e"], [1, "#d5d9e6"]], "gamma": 1.0}
MASK = {"umbral": .5, "rampa": .3}

def planos():
    # cortes en los cuadros 68, 239, 290, 331 (base 0), como el original; sujeto claro al centro, a la altura de la palabra
    return [
        {"scene": "pd_plano", "src": "src/banquero.mp4", "in": 0.4, "dur": 68, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.12, 1.15], "x": [0, -.01], "y": [.02, .02]}},
        {"scene": "pd_plano", "src": "src/joven.mp4", "in": 0.2, "dur": 171, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.10, 1.14], "x": [.04, .03], "y": [.03, .03]}},
        {"scene": "pd_plano", "src": "src/mujer.mp4", "in": 0.3, "dur": 51, "fondo": .3, "sujeto": 1.25, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.15, 1.17], "x": [.06, .06], "y": [-.02, -.02]}},
        {"scene": "pd_plano", "src": "src/mayor.mp4", "in": 0.5, "dur": 41, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.2, 1.22], "x": [.05, .05], "y": [.04, .04]}},
        {"scene": "pd_plano", "src": "src/joven.mp4", "in": 6.4, "dur": 129, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.12, 1.16], "x": [.04, .04], "y": [.03, .03]}},
    ]

CAM_V = {"s": [1.0, 1.0], "x": [0, 0], "y": [0, 0]}      # vertical: el recorte ya acerca; sujeto al centro, sin zoom

def otro_formato(e, formato):
    """Pasa un EDL al otro formato: cambia el cuadro y el encuadre de los planos (la palabra la ajusta el plugin)."""
    if formato == "9:16" and e["w"] > e["h"]:
        e["w"], e["h"] = 1080, 1920
        for s in e["shots"]:
            s["cam"] = dict(CAM_V)
    elif formato == "16:9" and e["h"] > e["w"]:
        e["w"], e["h"] = 1920, 1080
        for s, o in zip(e["shots"], planos()):
            s["cam"] = o["cam"]
    return e

def fiel():
    json.dump(palabras(), open("palabras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    sh = planos()
    total = sum(s["dur"] for s in sh)
    return {"w": 1920, "h": 1080, "fps": FPS, "finish": NEUTRO, "shots": sh,
            "gfx": [{"type": "pd_palabra", "start": 0, "dur": total, "palabras_json": "palabras.json",
                     "estilo": "original"}]}

def ailab():
    """Versión AI Lab School: Montserrat Black blanca, palabra clave naranja #ff7a1a, DETRÁS del sujeto (máscara de la
    persona más cercana), alimentada por el palabras.json de la voz. Vertical 1080x1920."""
    json.dump(palabras(), open("palabras_ailab.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    sh = planos()
    for s in sh:                       # mismo material, encuadre vertical centrado en el sujeto, sin zoom repetido
        s["cam"] = {"s": [1.0, 1.0], "x": [0, 0], "y": [0, 0]}
        s["fondo"] = .45
        s["look"] = {"stops": [[0, "#050505"], [.5, "#3d3a38"], [1, "#efeae4"]], "gamma": 1.0}
    total = sum(s["dur"] for s in sh)
    return {"w": 1080, "h": 1920, "fps": FPS, "finish": NEUTRO, "shots": sh,
            "gfx": [{"type": "pd_palabra", "start": 0, "dur": total, "palabras_json": "palabras_ailab.json",
                     "estilo": "ailab", "claves": ["técnica", "esfuerzo", "límites"],
                     "mascara": {"umbral": .5, "rampa": .25, "suaviza": .003}}]}

if __name__ == "__main__":
    formato = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    if formato not in (None, "16:9", "9:16"):
        raise SystemExit("--formato 16:9 | 9:16")
    if len(sys.argv) > 1 and sys.argv[1] == "ailab":
        e, out = ailab(), "edl_ailab.json"
        if formato == "16:9":
            e, out = otro_formato(e, formato), "edl_ailab_169.json"
    else:
        e, out = fiel(), "edl.json"
        if formato == "9:16":
            e, out = otro_formato(e, formato), "edl_916.json"
    json.dump(e, open(out, "w"), indent=1)
    print(out)
