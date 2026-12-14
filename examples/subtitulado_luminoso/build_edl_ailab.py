"""Versión AI Lab School (7 s, vertical) alimentada por un palabras.json de faster-whisper ({w,s,e} en segundos).
Montserrat SemiBold blanca con resplandor, acentos en Montserrat ExtraBold Italic, palabra clave naranja #ff7a1a neón,
pastel blanco/naranja, rótulo con barra naranja. Título en pantalla solo en el gancho; un solo alejamiento; CTA de
comentar y seguir.
Uso:  python3 build_edl_ailab.py          → edl_ailab.json (1080x1920)
      python3 build_edl_ailab.py 169      → edl_ailab_169.json (1920x1080, misma capa reacomodada)
Con tu voz: cambia palabras_ailab.json por la salida de faster-whisper (word_timestamps=True) y ajusta los índices
de "cursiva" / "rojas" y los cuadros de los elementos.
"""
import json, os, sys
FPS = 30
AQUI = os.path.dirname(os.path.abspath(__file__))

# lo que devolvería faster-whisper (texto propio; tiempos inventados de voz)
PALABRAS = [("La", .10, .28), ("IA", .30, .52), ("no", .55, .68), ("te", .70, .83), ("reemplaza:", .85, 1.35),
            ("tú", 1.50, 1.66), ("pones", 1.70, 1.92), ("el", 1.95, 2.06), ("criterio,", 2.10, 2.60),
            ("ella", 2.70, 2.88), ("pone", 2.90, 3.08), ("la", 3.10, 3.22), ("velocidad.", 3.25, 3.80),
            ("Comenta", 3.95, 4.35), ("IA", 4.40, 4.62), ("y", 4.65, 4.76), ("síguenos", 4.80, 5.35),
            ("para", 5.50, 5.68), ("aprender", 5.70, 6.05), ("más.", 6.10, 6.70)]

def edl(v169=False):
    json.dump([{"w": w, "s": s, "e": e} for w, s, e in PALABRAS], open(os.path.join(AQUI, "palabras_ailab.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=0)
    W, H = (1920, 1080) if v169 else (1080, 1920)
    sub_y = 0.80 if v169 else 0.654
    # frases por índice de palabra (corte en la puntuación); sin "frases" el plugin corta solo cada 4 palabras
    frases = [{"desde": 0, "hasta": 4, "y": sub_y}, {"desde": 5, "hasta": 8, "y": sub_y}, {"desde": 9, "hasta": 12, "y": sub_y},
              {"desde": 13, "hasta": 16, "y": sub_y + (0.0 if v169 else 0.009)}, {"desde": 17, "hasta": 19, "y": sub_y + (0.0 if v169 else 0.009), "fin": 210}]
    if v169:   # en 16:9 los gráficos van a la izquierda/arriba y el texto un poco mayor (tamaños = fracción del alto)
        pie = {"x": 0.30, "y": 0.36, "r": 0.15}
        guia1 = [[0.3797, 0.36], [0.46, 0.36], [0.46, 0.17]]; t1 = (0.46, 0.145)
        guia2 = [[0.2203, 0.30], [0.16, 0.30], [0.16, 0.55]]; t2 = (0.16, 0.615)
        clave = {"x": 0.5, "y": 0.40, "alto": 0.20}
        est = {"sub_px": 0.042}
        pxl, pxg = 0.042, 0.048
        rot = {"x": 0.06, "y0": 0.50, "y1": 0.70, "tx": 0.075, "y_nombre": 0.585, "y_cargo": 0.645, "px_nombre": 0.044, "px_cargo": 0.028}
    else:
        pie = {"x": 0.50, "y": 0.27, "r": 0.090}
        guia1 = [[0.6670, 0.27], [0.76, 0.27], [0.76, 0.15]]; t1 = (0.76, 0.137)
        guia2 = [[0.3330, 0.24], [0.24, 0.24], [0.24, 0.36]]; t2 = (0.24, 0.392)
        clave = {"x": 0.5, "y": 0.30, "alto": 0.13}
        est = {}
        pxl, pxg = 0.0257, 0.0289
        rot = {"x": 0.2028, "y0": 0.4625, "y1": 0.588, "tx": 0.2565}
    el = [
        # gancho: el único "título" del video es la palabra clave naranja
        dict({"tipo": "clave", "palabras": [[3, "La"], [9, "IA"]], "f0": 3, "f1": 44, "salida": 5}, **clave),
        dict({"tipo": "pastel", "f0": 46, "f1": 105, "aparece": 10, "rojo": [[0, 0], [6, 0], [26, 70, "out"]],
              "etiquetas": [{"de": "rojo", "texto": "70%", "f": 12, "dx": 0.36, "dy": 0.30, "px": pxl},
                            {"de": "blanco", "texto": "30%", "f": 30, "dx": -0.40, "dy": -0.40, "px": pxl}]}, **pie),
        {"tipo": "guia", "f0": 52, "f1": 105, "dibujo": 12, "puntos": guia1, "texto": "tú", "px": pxg, "f_texto": 64, "tx": t1[0], "ty": t1[1]},
        {"tipo": "guia", "f0": 80, "f1": 105, "dibujo": 10, "puntos": guia2, "texto": "IA", "px": pxg, "f_texto": 90, "tx": t2[0], "ty": t2[1]},
        dict({"tipo": "rotulo", "f0": 112, "f1": 210, "nombre": "AI LAB SCHOOL", "cargo": "Cursos de IA para profesionales"}, **rot),
    ]
    capa = {"type": "sl_capa", "start": 0, "dur": 210, "preset": "ailab", "estilo": est, "palabras": "palabras_ailab.json",
            "frases": frases, "cursiva": [8, 12], "rojas": [14], "elementos": el,
            "zoom": [{"f0": 0, "f1": 105, "s": [1.06, 1.0]}]}          # un solo alejamiento, sin zooms repetidos
    et = {"type": "sl_etalon", "pre": True}
    shots = [{"scene": "sl_plato", "src": "src/banquero.mp4", "in": 2.0, "dur": 105, "cam": {"s": [1.06, 1.0], "ease": "out", "auto_blur": False},
              "post": [dict(et), {"type": "sl_destello", "start": 0, "curva": [1.0, 0.85, 0.45, 0.18, 0.06]},
                       {"type": "sl_destello", "start": 103, "curva": [0.045, 0.37]}]},
             {"src": "src/joven.mp4", "in": 3.0, "dur": 105, "fit": "cover", "look": "none", "cam": {"s": [1.10, 1.10], "y": [0.04, 0.04]},
              "post": [dict(et, lateral=0.30, abajo=[0.62, 0.92], ganancia=0.82, saturacion=0.55),
                       {"type": "sl_destello", "start": 0, "curva": [0.95, 0.90, 0.25, 0.08]}]}]
    if v169:
        shots[0]["mat"] = {"w": 0.42, "y": 0.60}
        shots[0]["piso"] = {"y": 0.74}
        shots[0]["post"][0]["abajo"] = [0.78, 1.0]
        shots[1]["post"][0]["abajo"] = [0.80, 1.0]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0.02, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "gfx": [capa]}

if __name__ == "__main__":
    v = len(sys.argv) > 1 and sys.argv[1] == "169"
    out = "edl_ailab_169.json" if v else "edl_ailab.json"
    json.dump(edl(v), open(os.path.join(AQUI, out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, "listo")
