"""Ejemplo «frase apilada con tipografías mezcladas» (estilo del reel DS5JwJEjAAD, rehecho completo: 8.43 s).

Genera:
  edl.json        reconstrucción fiel (720×1280 → 1080×1920, 30 fps): los mismos golpes, tamaños y acomodo medidos
                  cuadro a cuadro, con una frase propia (otra idea y otra construcción que la del reel).
  edl_ailab.json  versión AI Lab School 9:16: otra frase propia, mismo tamaño y mismas letras, una palabra naranja por
                  frase y cierre de un renglón.
      python3 build_edl.py --formato 16:9  →  edl_169.json y edl_ailab_169.json (1920×1080, mismo bloque centrado)
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 200 prueba.png
No usa material externo (todo es tipografía); fuentes y licencias en CREDITS.md.
"""
import json, os, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fa", os.path.join(HERE, "..", "..", "kit", "fx", "fa_frase_apilada.py"))
fa = importlib.util.module_from_spec(spec); spec.loader.exec_module(fa)

W, H, FPS = 1080, 1920, 30
CREMA = "#fcf2db"          # el original mide #f7f0d8 (BGR 216, 240, 247) ya decodificado; con #fcf2db el MP4 del motor cae en ese valor
RW, RH = 720.0, 1280.0     # el original; las medidas de abajo están en sus píxeles

def fila(x, base, palabras):
    """Un renglón con medidas del original: x = borde izq. de la tinta (px), base = línea base (px).
    palabras = [(texto, fuente, alto_x_px, cuadro, hueco_px_antes)]. Las siguientes fluyen a la derecha."""
    out, cur = [], x
    for n, (t, font, xh, f, gap) in enumerate(palabras):
        cur += gap
        out.append({"w": t, "font": font, "f": f, "x": round(cur / RW, 5), "y": round(base / RH, 5), "xh": round(xh / RH, 5)})
        cur += fa.word_w(t, font, xh * H / RH) * RW / W
    return out

def plano(dur, words, **kw):
    s = {"scene": "fa_frase", "dur": dur, "bg": "#000000", "color": CREMA, "look": "none", "clean": True, "soft": 0.45, "words": words}
    s.update(kw)
    return s

# ============================================================================ reconstrucción fiel
# Frase propia: «Primero copias a todos. Luego te sale mal. Y un martes cualquiera aparece al fin tu voz.»
# La palabra que cicla ES el tema: «voz» se prueba nueve letras hasta quedarse con una.
# Mismos golpes que el reel (30 fps): bloque 1 = 0-65, bloque 2 = 66-112, bloque 3 = 113-163, bloque 4 = 164-252.
# Entradas: 5 22 37 51 | 66 78 90 103 | 113 123 133 143 153 | 164 172 181 (+ ciclo 190 198 207 215 223 230 239 246)
def misma_base(ciclo, palabra, ancho, tope, base, max_xh):
    """El punto final no se mueve mientras la palabra cicla, así que las variantes comparten LÍNEA BASE (no el tope de la
    x): se calcula el «dy» de cada una con el mismo ajuste de ancho que hace el plugin. Medidas en px de 720×1280."""
    for v in ciclo[1:]:
        xh = min(100.0 * ancho * v.get("s", 1.0) / fa.word_w(palabra, v["font"], 100.0), max_xh)
        v["dy"] = round((base - tope - xh) / RH, 5)
    return ciclo

def edl_fiel():
    b1 = (fila(182, 598, [("Primero", "serif", 24, 5, 0)]) +
          fila(244, 648, [("copias", "sans", 38, 22, 0)]) +
          fila(368, 697, [("a", "serif", 28, 37, 0), ("todos", "serif", 28, 51, 12)]))
    b2 = (fila(248, 609, [("Luego", "sans", 29, 0, 0)]) +
          fila(300, 656, [("te", "serif", 26, 12, 0), ("sale", "serif", 26, 24, 13)]) +
          fila(388, 699, [("mal", "sans", 31, 37, 0)]))
    # en este bloque hay letras altas (la «l») debajo de un renglón corrido: se abre 0.6 % del alto para que no se toquen
    b3 = (fila(206, 590, [("Y", "sans", 25, 0, 0), ("un", "sans", 25, 10, 13), ("martes", "sans", 25, 20, 13)]) +
          fila(198, 659, [("cualquiera", "serif", 36, 30, 0)]) +
          fila(368, 706, [("aparece", "sans", 26, 40, 0)]))
    # bloque 4: la última palabra entra enorme en sans (9 cuadros) y luego cicla 8 tipografías ajustadas al mismo ancho,
    # centradas en el mismo punto y sobre la misma línea base; el punto final no se mueve.
    ciclo = [{"font": "sans"},
             {"font": "mano", "s": 0.98}, {"font": "gorda", "s": 1.04}, {"font": "brocha", "s": 1.0}, {"font": "fina", "s": 0.96},
             {"font": "cooper", "s": 1.0}, {"font": "mano2", "s": 0.9}, {"font": "estrecha", "s": 0.8}, {"font": "italica", "s": 0.95}]
    ANCHO, TOPE, BASE = 118, 662, 704
    misma_base(ciclo, "voz", ANCHO, TOPE, BASE, 0.05 * RH)
    b4 = (fila(278, 579, [("al fin", "sans", 35, 0, 0)]) +
          fila(280, 637, [("tu", "sans", 43, 8, 0)]) +
          [{"w": "voz", "font": "sans", "f": 17, "x": 274 / RW, "y": BASE / RH, "xh": 62 / RH, "first_big": True,
            "cycle": ciclo, "cycle_frames": [9, 8, 9, 8, 8, 7, 9, 7, 7], "fit_w": ANCHO / RW, "cx": 361 / RW, "top": TOPE / RH,
            "max_xh": 0.05},
           {"w": ".", "font": "sans", "f": 26, "x": 427 / RW, "y": BASE / RH, "xh": 47 / RH}])
    shots = [plano(66, b1), plano(47, b2), plano(51, b3), plano(89, b4)]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": [], "gfx": []}

# ============================================================================ versión AI Lab School (9:16)
# El mismo estilo con otra frase propia: «Veinte versiones en segundos: eso lo hace la IA. / Elegir cuál vale la pena es
# cosa tuya.» Mismo tamaño y mismas dos familias que la base; la marca se nota solo en UNA palabra naranja por frase
# (#e07a2a, apagado para que conviva con la crema) y en el cierre, que es un solo renglón chico.
NARANJA = "#e07a2a"

def tine(fila_, *cuales):
    for n in cuales: fila_[n]["color"] = NARANJA
    return fila_

def edl_ailab():
    b1 = (fila(196, 598, [("Veinte", "serif", 24, 5, 0)]) +
          fila(218, 648, [("versiones", "sans", 36, 22, 0)]) +
          fila(252, 699, [("en", "serif", 26, 37, 0), ("segundos", "serif", 26, 51, 12)]))
    b2 = (fila(256, 606, [("eso", "sans", 29, 0, 0)]) +
          fila(292, 657, [("lo", "serif", 26, 10, 0), ("hace", "serif", 26, 19, 13)]) +
          tine(fila(358, 703, [("la", "sans", 31, 28, 0), ("IA", "sans", 31, 37, 14)]), 1))
    b3 = (fila(216, 581, [("Elegir", "sans", 25, 0, 0)]) +
          fila(220, 656, [("cuál", "serif", 36, 10, 0), ("vale", "serif", 36, 20, 16)]) +
          fila(352, 706, [("la", "sans", 26, 30, 0), ("pena", "sans", 26, 40, 13)]))
    # «tuya» pasa por nueve versiones y se queda con una: 4 letras x 0.055 del ancho = 158 px
    ciclo = [{"font": "sans"}, {"font": "mano", "s": 0.86}, {"font": "gorda", "s": 1.0}, {"font": "brocha", "s": 1.0}, {"font": "fina", "s": 0.98},
             {"font": "cooper", "s": 0.98}, {"font": "mano2", "s": 0.92}, {"font": "estrecha", "s": 0.8}, {"font": "italica", "s": 0.95}]
    ANCHO, TOPE, BASE = 158, 665, 707
    misma_base(ciclo, "tuya", ANCHO, TOPE, BASE, 0.05 * RH)
    b4 = (fila(280, 581, [("es", "sans", 35, 0, 0)]) +
          fila(280, 637, [("cosa", "sans", 43, 8, 0)]) +
          [{"w": "tuya", "font": "sans", "f": 17, "x": 262 / RW, "y": BASE / RH, "xh": 53 / RH, "first_big": True, "color": NARANJA,
            "cycle": ciclo, "cycle_frames": [9, 8, 9, 8, 8, 7, 9, 7, 7], "fit_w": ANCHO / RW, "cx": 358 / RW, "top": TOPE / RH, "max_xh": 0.05},
           {"w": ".", "font": "sans", "f": 26, "x": 444 / RW, "y": BASE / RH, "xh": 47 / RH}])
    # cierre: un renglón serif chico, palabra por palabra, y la marca abajo
    b5 = tine(fila(147, 638, [("Comenta", "serif", 14, 0, 0), ("“APRENDO”", "serif", 14, 10, 9), ("y", "serif", 14, 24, 9), ("síguenos", "serif", 14, 30, 9)]), 1)
    marca = {"w": "AI LAB SCHOOL", "font": "sans", "f": 44, "x": 0.5, "y": 0.9, "xh": 0.0072, "tracking": 0.2}
    marca["x"] = 0.5 - fa.word_w(marca["w"], "sans", marca["xh"] * H, 0.2) / W / 2
    b5.append(marca)
    shots = [plano(66, b1), plano(47, b2), plano(51, b3), plano(89, b4), plano(75, b5)]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": [], "gfx": []}

def a_169(e, marca_y=None):
    """16:9: mismas medidas. El plugin dibuja el bloque sobre un lienzo 9:16 virtual centrado de 1350×2400 px
    (lado corto × 1.25), así que x / y / xh no cambian; solo se recoloca lo que vive lejos del bloque (la marca)."""
    e["w"], e["h"] = 1920, 1080
    if marca_y is not None:                 # y real deseada -> y del lienzo virtual
        hv = 1080 * 1.25 * 16 / 9
        for wd in e["shots"][-1]["words"]:
            if wd["w"] == "AI LAB SCHOOL":
                wd["y"] = round(0.5 + (marca_y - 0.5) * 1080 / hv, 5)
    return e

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", default="9:16", choices=["9:16", "16:9"])
    h = ap.parse_args().formato == "16:9"
    for name, e in ((("edl_169.json", a_169(edl_fiel())), ("edl_ailab_169.json", a_169(edl_ailab(), 0.90))) if h else
                    (("edl.json", edl_fiel()), ("edl_ailab.json", edl_ailab()))):
        json.dump(e, open(os.path.join(HERE, name), "w"), ensure_ascii=False, indent=1)
        print(name, sum(s["dur"] for s in e["shots"]), "cuadros", round(sum(s["dur"] for s in e["shots"]) / FPS, 2), "s")
