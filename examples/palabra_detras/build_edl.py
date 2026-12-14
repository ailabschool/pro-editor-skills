"""Reconstrucción del efecto de texto del reel DgqYwEnh0Mt (0–15.33 s, 460 cuadros a 30 fps): UNA palabra en
mayúsculas al centro que cambia con cada palabra de la voz y parece ir detrás del sujeto (fusión diferencia al 86 %).

Los tiempos de cada palabra son los del original (cuadro de entrada y salida medidos uno por uno); el texto es propio.
Los cortes de plano caen en los mismos cuadros que en el original (68, 239, 290, 331) y el texto los cruza.

Uso:
    python3 build_edl.py            -> palabras.json + edl.json        (fiel, 1920x1080)
    python3 build_edl.py ailab      -> palabras_ailab.json + edl_ailab.json   (Versión AI Lab School, 1080x1920)
    python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, sys

FPS = 30
# (palabra propia, cuadro de entrada, cuadro de salida) — cuadros 1..N del original, ambos incluidos
GUION = [
    ("el", 1, 6), ("paso", 8, 21), ("definitivo", 22, 40), ("que", 41, 44), ("nadie", 45, 51), ("te", 57, 57),
    ("dice", 58, 65), ("es", 66, 69), ("construir", 70, 89), ("agentes", 90, 107), ("con", 108, 111),
    ("criterio", 112, 124), ("profesional.", 125, 143),
    # pausa de 23 cuadros sin texto (144–166), igual que el original
    ("El", 167, 171), ("alumno", 172, 189), ("invierte", 190, 206), ("tiempo", 207, 219), ("diario", 220, 231),
    ("a", 232, 236), ("practicar", 237, 248), ("de", 249, 251), ("verdad", 252, 264), ("con", 265, 268),
    ("agentes,", 269, 276), ("mejorando", 282, 296), ("mediante", 297, 310), ("la", 311, 315),
    ("repetición.", 316, 329), ("Su", 339, 342), ("criterio", 343, 352), ("se", 353, 357), ("fortalece,", 358, 377),
    ("multiplicando", 387, 411), ("todos", 412, 424), ("sus", 425, 431), ("resultados", 432, 446),
    ("profesionales.", 447, 459),
]

def palabras(guion=GUION):
    """Formato de entrada: lista de {"w","s","e"} en segundos, como las palabras de faster-whisper."""
    return [{"w": w, "s": round((a - 1) / FPS, 3), "e": round(b / FPS, 3)} for w, a, b in guion]

NEUTRO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}
# gimnasio en penumbra: negros azulados, medios gris azul, luces frías (medido en el original: sombras ≈ #04050a)
NOCHE = {"stops": [[0, "#030409"], [.25, "#0c0f17"], [.5, "#363d4d"], [.75, "#7f889e"], [1, "#d5d9e6"]], "gamma": 1.0}
MASK = {"umbral": .5, "rampa": .3}

def planos():
    # cortes en los cuadros 68, 239, 290, 331 (base 0), como el original
    return [
        {"scene": "pd_plano", "src": "src/banquero.mp4", "in": 0.4, "dur": 68, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.12, 1.15], "x": [0, -.01], "y": [.02, .02]}},
        {"scene": "pd_plano", "src": "src/joven.mp4", "in": 0.2, "dur": 171, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.10, 1.14], "x": [.04, .03], "y": [.03, .03]}},
        {"scene": "pd_plano", "src": "src/escribe.mp4", "in": 0.5, "dur": 51, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.15, 1.15], "x": [0, 0], "y": [.04, .04]}},
        {"scene": "pd_plano", "src": "src/banquero.mp4", "in": 4.6, "dur": 41, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.2, 1.22], "x": [0, 0], "y": [.03, .03]}},
        {"scene": "pd_plano", "src": "src/joven.mp4", "in": 6.4, "dur": 129, "fondo": .3, "sujeto": 1.2, "look": NOCHE, "mascara": MASK,
         "cam": {"s": [1.12, 1.16], "x": [.04, .04], "y": [.03, .03]}},
    ]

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
                     "estilo": "ailab", "claves": ["agentes", "criterio", "IA"],
                     "mascara": {"umbral": .5, "rampa": .25, "suaviza": .003}}]}

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ailab":
        json.dump(ailab(), open("edl_ailab.json", "w"), indent=1)
        print("edl_ailab.json")
    else:
        json.dump(fiel(), open("edl.json", "w"), indent=1)
        print("edl.json")
