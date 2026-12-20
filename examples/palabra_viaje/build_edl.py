"""Ejemplo «palabra centrada sobre B-roll de viaje» (estilo de los reels DdNV-5dRAqI y Df_HqhsOl46).

Genera dos EDL con los tiempos EXACTOS del original (cortes y cambios de palabra medidos cuadro a cuadro):
  edl_DdNV.json  gancho blanco con palabra que cicla tipografías (0-3.33 s) + 10.2 s de palabra centrada
  edl_Df_H.json  gancho negro sobre cielo claro (0-4.21 s) + 10.2 s de palabra centrada
  edl.json       = edl_DdNV.json
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 200 prueba.png
      python3 build_edl.py --formato 16:9  -> edl_169.json y edl_Df_H_169.json (1920x1080)
      python3 build_edl.py --formato 9:16  -> edl_916.json y edl_Df_H_916.json (1080x1920)
      (mismas medidas: el plugin las lee sobre un cuadrado de lado corto; "ancla" lo coloca)
Material: src/ (NPS, dominio público; ver CREDITS.md). Textos propios en español.
"""
import json, os, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

def pelicula(sh, mi, hi, sat=1.1, shake=0, **kw):
    """sh/mi/hi = color medido del original en sombras (p2), medios (p50) y altas (p98) de ese plano."""
    p = {"type": "pv_pelicula", "shadows": sh, "mids": mi, "highs": hi, "sat": sat, "soft": 0.6, "halation": 0.16, "bloom": 0.1,
         "grain": 0.012, "vignette": 0.14, "shake": shake}
    p.update(kw)
    return p

def shot(src, dur, post, cam_s=(1.0, 1.0), cam_x=(0, 0), cam_y=(0, 0), inn=0.0, gfx=None, speed=1.0):
    s = {"src": src, "dur": dur, "in": inn, "speed": speed, "look": "none", "clean": True,
         "cam": {"s": list(cam_s), "x": list(cam_x), "y": list(cam_y), "ease": "linear"}, "post": [post]}
    if gfx:
        s["gfx"] = gfx
    return s

def palabras(eventos, texto, inicio):
    ws = texto.split()
    assert len(ws) >= len(eventos), (len(ws), len(eventos))
    return [[f - inicio, w] for f, w in zip(eventos, ws)]

# ============================================================================ DdNV (blanco)
# gancho: x = borde izquierdo de la tinta, y = línea base, xh = alto de x (fracción del cuadro), f = cuadro de entrada
NOTA_DDNV = [
    {"w": "nadie",     "f": 2,  "x": 0.094, "y": 0.212, "xh": 0.055},
    {"w": "nace",      "f": 12, "x": "+0.008", "y": 0.279, "xh": 0.083},
    {"w": "sabiendo",  "f": 16, "x": 0.370, "y": 0.357, "xh": 0.070},
    {"w": "usar",      "f": 23, "x": 0.740, "y": 0.449, "xh": 0.032},
    {"w": "la",        "f": 26, "x": 0.787, "y": 0.519, "xh": 0.042},
    {"w": "IA",        "f": 30, "x": 0.523, "y": 0.602, "xh": 0.072, "cycle": True},   # cicla 6 tipografías, 2 cuadros c/u
    {"w": "todos",     "f": 43, "x": 0.528, "y": 0.653, "xh": 0.032},
    {"w": "empezamos", "f": 49, "x": 0.463, "y": 0.722, "xh": 0.046},
    {"w": "así",       "f": 55, "x": 0.407, "y": 0.796, "xh": 0.058},
]
EV_DDNV = [80, 85, 89, 96, 99, 106, 112, 137, 145, 150, 156, 159, 164, 168, 171, 179, 182, 185, 190, 194, 198, 202,
           222, 232, 237, 240, 248, 251, 255, 264, 275, 281, 286, 290, 306, 316, 321]
TXT_DDNV = ("alguien está aprendiendo justo ahora lo que tú sigues dejando para el lunes y no es más listo que tú "
            "solo empezó antes con una pregunta torpe un error y otra pregunta así se aprende de verdad")

def edl_ddnv():
    shots = [
        shot("src/acantilado_excursionistas.mp4", 80,
             pelicula("#191f03", "#b18f3f", "#eed088", sat=0.92),
             gfx=[{"type": "pv_nota", "over_finish": True, "color": "#ffffff", "font": "sans_xb", "tracking": -0.065,
                   "shadow": [0.011, 0.25], "cycle_frames": 2, "words": NOTA_DDNV}]),
        shot("src/rio_vuelo_canon.mp4", 57,
             pelicula("#0f1303", "#c0873d", "#eedcb7", sat=0.92, shake=14, mblur=0.8),
             cam_s=(1.08, 1.12)),
        shot("src/rio_rapido_pinos.mp4", 85,
             pelicula("#193208", "#756942", "#daddb9", sat=0.88)),
        shot("src/canon_aereo_desert_view.mp4", 84,
             pelicula("#426027", "#b3c382", "#e8e6c2", sat=0.85, shake=3,
                      leak={"start": 20, "dur": 40, "color": "#ffb060", "x": 0.95, "y": 0.1, "amt": 0.55})),
        shot("src/risco_redwall_sol.mp4", 18,
             pelicula("#00362c", "#979d65", "#c3d3ad", sat=0.85)),
    ]
    total = sum(s["dur"] for s in shots)
    return {"w": 1080, "h": 1080, "fps": FPS, "shots": shots, "captions": [],
            "gfx": [{"type": "pv_palabra", "over_finish": True, "start": 80, "dur": total - 80,
                     "words": palabras(EV_DDNV, TXT_DDNV, 80), "xh": 0.058, "y": 0.502, "font": "sans_xb",
                     "tracking": -0.065, "color": "#ffffff", "shadow": [0.011, 0.25], "max_w": 0.86}]}

# ============================================================================ Df_H (negro sobre cielo)
NOTA_DFH = [   # "+0.018" = pegada a la palabra anterior (hueco medido 0.015-0.02)
    {"w": "llevas",   "f": 0,  "x": 0.097,    "y": 0.120, "xh": 0.040},
    {"w": "un",       "f": 5,  "x": "+0.02",  "y": 0.086, "xh": 0.017},   # superíndice (arriba del renglón)
    {"w": "año",      "f": 6,  "x": "+0.018", "y": 0.120, "xh": 0.050},
    {"w": "diciendo", "f": 16, "x": "+0.015", "y": 0.120, "xh": 0.037},
    {"w": "mañana",   "f": 26, "x": 0.083,    "y": 0.222, "xh": 0.065},
    {"w": "empiezo",  "f": 37, "x": "+0.02",  "y": 0.222, "xh": 0.037},
    {"w": "con",      "f": 41, "x": "+0.02",  "y": 0.180, "xh": 0.023},   # superíndice
    {"w": "la",       "f": 44, "x": 0.060,    "y": 0.306, "xh": 0.042},
    {"w": "IA,",      "f": 51, "x": "+0.015", "y": 0.306, "xh": 0.042},
    {"w": "pero",     "f": 56, "x": "+0.015", "y": 0.306, "xh": 0.042},
    {"w": "nunca",    "f": 69, "x": "+0.012", "y": 0.287, "xh": 0.018},   # superíndices
    {"w": "es",       "f": 70, "x": "+0.01",  "y": 0.287, "xh": 0.018},
    {"w": "hoy.",     "f": 72, "x": 0.130,    "y": 0.420, "xh": 0.062},
]
EV_DFH = [102, 105, 118, 126, 130, 156, 159, 166, 182, 190, 205, 209, 217, 220, 241, 244, 252, 260, 267, 280, 287,
          290, 299, 306, 309, 334, 336]
TXT_DFH = ("no necesitas ser programador para usar la inteligencia artificial necesitas quince minutos al día "
           "curiosidad y ganas de equivocarte sin miedo porque cada intento te enseña algo")

def edl_dfh():
    shots = [
        shot("src/canon_cielo_bruma.mp4", 101,
             pelicula("#020908", "#568489", "#bfd4c5", sat=0.95, gamma=1.18),
             gfx=[{"type": "pv_nota", "over_finish": True, "color": "#0b0d0c", "font": "sans_bk", "tracking": -0.075,
                   "shadow": [0, 0], "words": NOTA_DFH}], speed=0.3),   # plano casi fijo (el original es de tripié)
        shot("src/risco_redwall_cielo.mp4", 108,
             pelicula("#09271e", "#7c7d46", "#d9d0b7", sat=0.86, gamma=1.18, shake=4, mblur=0.7),
             cam_s=(1.06, 1.06)),
        shot("src/nubes_atardecer.mp4", 125,
             pelicula("#07100b", "#4f5144", "#8d8774", sat=0.86, gamma=1.18, shake=3, mblur=0.7),
             cam_s=(1.06, 1.06)),
        shot("src/rio_rapido_detalle.mp4", 12,
             pelicula("#000c0a", "#3f4a41", "#949280", sat=0.86, gamma=1.18)),
    ]
    total = sum(s["dur"] for s in shots)
    return {"w": 1080, "h": 1080, "fps": FPS, "shots": shots, "captions": [],
            "gfx": [{"type": "pv_palabra", "over_finish": True, "start": 102, "dur": total - 102,
                     "words": palabras(EV_DFH, TXT_DFH, 102), "xh": 0.051, "y": 0.509, "font": "sans_xb",
                     "tracking": -0.06, "color": "#ffffff", "shadow": [0.011, 0.12], "max_w": 0.86}]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--formato", choices=["1:1", "16:9", "9:16"], default="1:1")
    fmt = ap.parse_args().formato
    a, b = edl_ddnv(), edl_dfh()
    if fmt == "1:1":
        salidas = (("edl_DdNV.json", a), ("edl_Df_H.json", b), ("edl.json", a))
    else:
        suf = fmt.replace(":", "")
        for e in (a, b):
            e["w"], e["h"] = (1920, 1080) if fmt == "16:9" else (1080, 1920)
        if fmt == "16:9":        # el gancho de Df_H va arriba a la izquierda (cielo), no centrado
            b["shots"][0]["gfx"][0]["ancla"] = [.12, .42]
        else:                    # en 9:16 sube para quedar sobre el cielo (sin salir del área segura)
            b["shots"][0]["gfx"][0]["ancla"] = [.5, .2]
        salidas = ((f"edl_{suf}.json", a), (f"edl_Df_H_{suf}.json", b))
    for name, e in salidas:
        json.dump(e, open(os.path.join(HERE, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(" | ".join(f"{n} {sum(s['dur'] for s in e['shots'])} cuadros" for n, e in salidas[:2]))
