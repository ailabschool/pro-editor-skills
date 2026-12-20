"""Ejemplo «frase apilada con tipografías mezcladas» (estilo del reel DS5JwJEjAAD, rehecho completo: 8.43 s).

Genera:
  edl.json        reconstrucción fiel (720×1280 → 1080×1920, 30 fps): tiempos, posiciones y tamaños medidos
                  cuadro a cuadro; texto propio en español.
  edl_ailab.json  versión AI Lab School 9:16 (Montserrat, naranja/negro/blanco, bloque más grande, CTA al final).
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
# Cuadros del original (30 fps): bloque 1 = 0-65, bloque 2 = 66-112, bloque 3 = 113-163, bloque 4 = 164-252.
# Entradas: 5 22 37 51 | 66 78 90 103 | 113 123 133 143 153 | 164 172 181 (+ ciclo 190 198 207 215 223 230 239 246)
def edl_fiel():
    b1 = (fila(200, 599, [("Procura", "serif", 24, 5, 0)]) +
          fila(262, 649, [("siempre", "sans", 38, 22, 0)]) +
          fila(378, 695, [("ser", "serif", 31, 37, 0), ("el", "serif", 31, 51, 12)]))
    b2 = (fila(228, 616, [("\"quiero", "sans", 29, 0, 0)]) +
          fila(252, 653, [("entender", "serif", 24, 12, 0), ("la", "serif", 24, 24, 23)]) +
          fila(392, 693, [("IA\"", "sans", 31, 37, 0)]))
    b3 = (fila(199, 610, [("en", "sans", 25, 0, 0), ("una", "sans", 25, 10, 18)]) +
          fila(190, 655, [("oficina", "serif", 34, 20, 0), ("llena", "serif", 34, 30, 12)]) +
          fila(468, 698, [("de:", "sans", 28, 40, 0)]))
    # bloque 4: la última palabra entra enorme en sans (9 cuadros) y luego cicla 8 tipografías ajustadas a ~80 px
    # de ancho, centradas en x = 359 y con el tope de la x en y ≈ 655; la comilla de cierre no se mueve.
    ciclo = [{"font": "sans"},
             {"font": "mano", "s": 0.98, "dy": 2 / RH}, {"font": "gorda", "s": 1.04, "dy": -1 / RH},
             {"font": "brocha", "s": 1.01, "dy": -1 / RH}, {"font": "fina", "s": 0.96, "dy": -2 / RH},
             {"font": "cooper", "s": 1.0, "dy": 2 / RH}, {"font": "mano2", "s": 0.91, "dy": 2 / RH},
             {"font": "estrecha", "s": 0.81, "dy": -1 / RH}, {"font": "italica", "s": 0.95, "dy": 0}]
    b4 = (fila(298, 586, [("\"eso", "sans", 35, 0, 0)]) +
          fila(304, 638, [("no", "sans", 43, 8, 0)]) +
          [{"w": "sé", "font": "sans", "f": 17, "x": 299 / RW, "y": 704 / RH, "xh": 62 / RH, "first_big": True,
            "cycle": ciclo, "cycle_frames": [9, 8, 9, 8, 8, 7, 9, 7, 7], "fit_w": 80 / RW, "cx": 359 / RW, "top": 655 / RH,
            "max_xh": 0.05},
           {"w": "\"", "font": "sans", "f": 17, "x": 406 / RW, "top": 645 / RH, "xh": 47 / RH}])
    shots = [plano(66, b1), plano(47, b2), plano(51, b3), plano(89, b4)]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": [], "gfx": []}

# ============================================================================ versión AI Lab School (9:16)
# Reglas de marca: solo Montserrat, negro / blanco / naranja #ff7a1a, bloque 1.9× más grande para leerse en móvil,
# título solo en el gancho (el primer bloque ES el gancho), sin zooms, cierre con CTA de comentar y seguir.
NARANJA, BLANCO = "#ff7a1a", "#ffffff"

def bloque(rows, frames, scale=1.9, cy=0.47):
    ws = fa.fa_layout(rows, cx=0.5, cy=cy, W=W, H=H, scale=scale)
    return fa.fa_tiempos(ws, frames)

def edl_ailab():
    L, B, K = "m_med", "m_black", "m_semi_it"       # ligera / fuerte / cursiva
    b1 = bloque([{"dx": 0.0,  "words": [{"w": "Procura", "font": L, "xh": 0.019}]},
                 {"dx": 0.06, "words": [{"w": "siempre", "font": B, "xh": 0.030, "color": NARANJA}]},
                 {"right": True, "words": [{"w": "ser", "font": L, "xh": 0.024}, {"w": "el", "font": L, "xh": 0.024}]}],
                [5, 22, 37, 51])
    b2 = bloque([{"dx": 0.0,  "words": [{"w": "\"quiero", "font": B, "xh": 0.023}]},
                 {"dx": 0.03, "words": [{"w": "entender", "font": K, "xh": 0.019}, {"w": "la", "font": K, "xh": 0.019, "gap": 0.9}]},
                 {"right": True, "words": [{"w": "IA\"", "font": B, "xh": 0.026, "color": NARANJA}]}],
                [0, 12, 24, 37])
    b3 = bloque([{"dx": 0.012, "words": [{"w": "en", "font": B, "xh": 0.0195}, {"w": "una", "font": B, "xh": 0.0195, "gap": 0.7}]},
                 {"dx": 0.0,  "words": [{"w": "oficina", "font": L, "xh": 0.0266}, {"w": "llena", "font": L, "xh": 0.0266}]},
                 {"right": True, "words": [{"w": "de:", "font": B, "xh": 0.022}]}],
                [0, 10, 20, 30, 40])
    b4 = bloque([{"dx": 0.0,   "words": [{"w": "\"eso", "font": B, "xh": 0.027}]},
                 {"dx": 0.008, "words": [{"w": "no", "font": B, "xh": 0.034}]},
                 {"dx": 0.03,  "words": [{"w": "sé", "font": B, "xh": 0.034}, {"w": "\"", "font": B, "xh": 0.034, "gap": 0.25}]}],
                [0, 8, 17, 17])
    tu, com = b4[2], b4[3]
    tw = fa.word_w("sé", B, tu["xh"] * H) / W
    tu.update({"cycle": fa.CICLO_AILAB, "cycle_frames": 8, "fit_w": tw, "cx": tu["x"] + tw / 2,
               "top": tu["y"] - tu["xh"], "max_xh": 0.09,
               "cycle_colors": [BLANCO, NARANJA, BLANCO, NARANJA, BLANCO, NARANJA, BLANCO, BLANCO, NARANJA]})
    com["top"] = com.pop("y") - com["xh"] * 1.42
    # cierre: CTA de comentar y seguir (mismo armado palabra por palabra)
    b5 = bloque([{"dx": 0.0,  "words": [{"w": "Comenta", "font": L, "xh": 0.019}]},
                 {"dx": 0.05, "words": [{"w": "\"APRENDO\"", "font": B, "xh": 0.028, "color": NARANJA}]},
                 {"right": True, "words": [{"w": "y", "font": K, "xh": 0.021}, {"w": "síguenos", "font": K, "xh": 0.021}]}],
                [0, 10, 24, 30])
    marca = {"w": "AI LAB SCHOOL", "font": "m_bold", "f": 44, "x": 0.5, "y": 0.9, "xh": 0.0085, "tracking": 0.18, "color": BLANCO}
    marca["x"] = 0.5 - fa.word_w(marca["w"], "m_bold", marca["xh"] * H, 0.18) / W / 2
    b5.append(marca)
    kw = {"color": BLANCO}
    shots = [plano(66, b1, **kw), plano(47, b2, **kw), plano(51, b3, **kw), plano(89, b4, **kw), plano(75, b5, **kw)]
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
