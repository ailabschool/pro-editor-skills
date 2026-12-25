"""Texto cinematográfico (reel DgNl2dyTFm7): «La mayor migración animal», 18 s (432 cuadros, 24 fps, 1080x1920).
Los primeros 247 cuadros usan la tipografía y los tiempos medidos en el original; después, cortinilla de serie (casete) y
subtítulo pequeño. El material es del mar profundo, moderno y a color (NOAA y NASA; ver CREDITS.md).

Uso:  python3 build_edl.py            -> edl.json        (9:16, amarillo neón)
      python3 build_edl.py --ailab    -> edl_ailab.json  (Versión AI Lab School: Montserrat + naranja #ff7a1a)
      python3 build_edl.py --formato 16:9 [--ailab] -> edl_169.json / edl_ailab_169.json (1920x1080: otro encuadre por plano)
      python3 ../../kit/proedit.py edl.json --still 80 still.png
      python3 ../../kit/proedit.py edl.json out.mp4
"""
import json, sys

# ------------------------------------------------------------------ ayudas para escribir el texto
def linea(estilo, texto, cuadros, **kw):
    """'la *mayor*' + [20, 24] -> una línea; *palabra* = acento (negrita cursiva). Un cuadro por palabra."""
    ws = texto.split()
    if isinstance(cuadros, int):
        cuadros = [cuadros] * len(ws)
    assert len(ws) == len(cuadros), (texto, cuadros)
    d = {"e": estilo, "p": [[w, f] for w, f in zip(ws, cuadros)]}; d.update(kw); return d

def golpe(palabra, f, fin):                      # una palabra GRANDE por golpe, al centro
    return {"t": "golpe", "fin": fin, "lineas": [linea("golpe", palabra, [f])]}

def golpes(palabras, cuadros, fin):              # serie de golpes: cada palabra sustituye a la anterior
    cs = list(cuadros) + [fin]
    return [golpe(w, cs[i], cs[i + 1]) for i, w in enumerate(palabras.split())]

def bloque(fin, *lineas, **kw):                  # bloque compuesto: serif chica + palabras grandes apiladas
    d = {"t": "bloque", "fin": fin, "lineas": list(lineas)}; d.update(kw); return d

def frase(texto, cuadros, fin, **kw):            # subtítulo neón: "renglón uno / renglón dos", una lista de cuadros
    out, k = [], 0
    for r in texto.split("/"):
        n = len(r.split()); out.append(linea("serif", r, list(cuadros[k:k + n]))); k += n
    d = {"t": "frase", "fin": fin, "lineas": out}; d.update(kw); return d

def sub(texto, f, fin):                          # subtítulo pequeño del resto del video: frase completa de golpe
    return {"t": "sub", "fin": fin, "lineas": [linea("sub", texto, f)]}

# ------------------------------------------------------------------ texto (cuadros medidos en el original)
PIEZAS = []
PIEZAS += golpes("ESTA ES", [0, 16], 20)                                   # el primer cuadro ya trae el golpe: sirve de miniatura
PIEZAS += [bloque(87,                                                      # el bloque se queda 15 c completo mientras el fondo corta
                  linea("serif", "la *mayor*", [20, 24]),
                  linea("grande", "MIGRACIÓN", [38]),
                  linea("grande", "ANIMAL", [50]),
                  linea("serif", "del *planeta* *entero*", [59, 66, 72]))]
PIEZAS += golpes("CADA NOCHE", [92, 95], 103)                              # 5 c sin texto (87-91) · 3 c · 8 c
PIEZAS += [frase("sube desde / lo *profundo*", [103, 108, 110, 114], 121, esc=1.16)]
PIEZAS += [frase("cuando por *fin* / *oscurece* allá arriba / en la *superficie*", [121, 123, 126, 133, 141, 143, 147, 156, 161], 175)]
PIEZAS += golpes("Y SI NO LA VISTE", [175, 177, 181, 184, 190], 200)       # 2 · 4 · 3 · 6 · 10 cuadros
PIEZAS += [frase("es porque *pasa* / *mientras* tú *duermes*", [200, 203, 208, 220, 231, 231], 247)]
SUBS = [("Este es el episodio uno", 258, 312), ("Calamares, peces y kril", 321, 340),
        ("suben a comer a oscuras", 340, 366), ("y bajan antes del amanecer", 366, 396), ("Comenta MAR y síguenos", 396, 432)]
PIEZAS += [sub(*s) for s in SUBS]
TOTAL = 432

# ------------------------------------------------------------------ fondo: un sujeto claro por plano, con volumen y luz propia
VERT = True                                       # lo cambia edl(formato)
def enc(cx, cy, s0, s1=None, v=None):
    """Cámara que deja el punto (cx, cy) de la toma al centro del cuadro. s0→s1 = escala en 16:9; v = (cx, cy, s0, s1) en 9:16.
    En vertical una toma 16:9 ya se recorta 3.16 veces: casi siempre basta la escala 1.0 y elegir bien cx."""
    s1 = s1 or s0
    if VERT and v:
        cx, cy, s0, s1 = (list(v) + [None])[:4] if len(v) == 3 else v
        s1 = s1 or s0
    W, H = (1080, 1920) if VERT else (1920, 1080)
    def xy(s):
        w, h = s * max(W, H * 16 / 9), s * max(H, W * 9 / 16)
        lx, ly = (w - W) / 2, (h - H) / 2                                 # sin salirse de la toma
        return max(-lx, min(lx, (.5 - cx) * w)) / W, max(-ly, min(ly, (.5 - cy) * h)) / H
    a, b = xy(s0), xy(s1)
    return {"s": [s0, s1], "x": [a[0], b[0]], "y": [a[1], b[1]]}

def pl(src, t, dur, cam, look="none", **kw):
    d = {"src": f"src/{src}.mp4", "in": t, "dur": dur, "look": look, "cam": cam}; d.update(kw); return d
def foto(src, dur, **kw):                         # foto fija con cámara 2.5D (plugin fv_foto_viva)
    d = {"scene": "foto_viva", "src": f"src/{src}.jpg", "dur": dur, "look": "none"}; d.update(kw); return d

# color: cada toma conserva el suyo; el mapa solo hunde las sombras y empuja un tono
PROF = {"stops": [[0, "#01030a"], [.35, "#0b2f5c"], [.7, "#d2433a"], [1, "#ffe2c4"]], "mix": .16}
VERDE = {"stops": [[0, "#01070a"], [.4, "#0f6a5c"], [.75, "#7fe0b0"], [1, "#f2ffd8"]], "mix": .62, "gamma": .82}
ROSA = {"stops": [[0, "#05020f"], [.4, "#4a1d7a"], [.75, "#ff6fa8"], [1, "#fff0e0"]], "mix": .45}
BRASA = {"stops": [[0, "#0a0203"], [.4, "#8a1a18"], [.75, "#ff8a3c"], [1, "#fff0c8"]], "mix": .5}

def planos(ailab=False):
    v = VERT
    roja = pl("medusa_roja", .1, 16, enc(.45, .52, 1.12, 1.18, (.44, .53, 1.0, 1.05)), PROF)
    rayos = pl("medusa_rayos", .3, 12, enc(.57, .34, 1.12, 1.16, (.57, .4, 1.05, 1.09)))
    if ailab:                                     # el golpe naranja no lee sobre rojo: primero la medusa azul y luego la roja
        roja, rayos = dict(rayos, dur=16), dict(roja, dur=12)
    return [
        roja,                                                                                                # 0-15   ESTA
        pl("calamar_macro", .3, 4, enc(.5, .5, 1.0, v=(.62, .5, 1.0))),                                      # 16-19  ES
        pl("calamar_ojo", .1, 18, enc(.44, .5, 1.1, 1.15, (.42, .5, 1.0, 1.04)), PROF),                      # 20-37  la mayor
        rayos,                                                                                               # 38-49  MIGRACIÓN
        pl("cardumen", .0, 16, enc(.5, .5, 1.0, 1.03, (.4, .5, 1.0, 1.03)), VERDE),                          # 50-65  ANIMAL / del
        pl("pulpo_dumbo", .2, 3, enc(.6, .4, 1.1, v=(.68, .4, 1.0))), pl("medusa_rosa", .4, 3, enc(.6, .6, 1.3, v=(.72, .6, 1.1)), ROSA),   # 66-86: 7 planos de 3 cuadros
        pl("calamar_rojo", .5, 3, enc(.5, .4, 1.4, v=(.52, .4, 1.1)), BRASA), pl("pulpo_brazo", .3, 3, enc(.7, .5, 1.0, v=(.2, .55, 1.0)), ROSA),
        pl("sifonoforo", .4, 3, enc(.52, .6, 1.2, v=(.53, .62, 1.0)), ROSA, fx={"gain": 1.35}), pl("calamar_cabeza", .4, 3, enc(.7, .5, 1.1, v=(.8, .55, 1.0))),
        pl("medusa_grande", .4, 3, enc(.36, .4, 1.15, v=(.38, .4, 1.0)), BRASA),
        foto("aurora", 16, s=[1.05, 1.16], x=[.5, .54] if not v else [.38, .46], y=.42 if not v else .5, amp=.05, mov=[-.03, 0],          # 87-102 CADA / NOCHE
             flujo={"dir": [.5, -1], "amp": .02, "vel": .9, "zona": "todo"}),
        pl("calamar_nada", .1, 18, enc(.44, .52, 1.3, 1.36, (.44, .52, 1.08, 1.13)), PROF),                  # 103-120 sube desde lo profundo
        foto("atardecer", 26, s=[1.16, 1.28] if not v else [1.75, 1.9], x=.5 if not v else [.62, .6], y=.75, amp=.05, mov=[.02, .0], respira=.06),           # 121-146 cuando por fin
        pl("cardumen_abierto", .1, 14, enc(.45, .55, 1.0, 1.04, (.45, .5, 1.0, 1.04)), VERDE, fx={"gain": 1.25}),   # 147-160 en la
        pl("medusa_grande", .9, 14, enc(.38, .42, 1.1, 1.14, (.38, .42, 1.0, 1.04)), BRASA),                 # 161-174 superficie
        pl("calamar_cabeza", .2, 12, enc(.72, .5, 1.05, 1.1, (.82, .55, 1.0, 1.05))),                        # 175-186 Y SI NO LA
        pl("medusa_rayos", 1.2, 2, enc(.57, .34, 1.5, v=(.57, .36, 1.5))), pl("calamar_macro", .8, 2, enc(.5, .5, 1.0, v=(.6, .5, 1.0))),      # 187-199 alternancia bajo VISTE
        pl("medusa_rayos", 1.4, 2, enc(.57, .34, 1.7, v=(.57, .36, 1.7))), pl("calamar_macro", 1.0, 2, enc(.5, .5, 1.0, v=(.6, .5, 1.0))),
        pl("medusa_rayos", 1.6, 5, enc(.57, .34, 1.9, 2.0, (.57, .36, 1.9, 2.0))),
        pl("medusa_rosa", .3, 20, enc(.64, .55, 1.35, 1.42, (.73, .58, 1.0, 1.05)), ROSA),                   # 200-219 es porque pasa
        foto("costa_noche", 28, s=[1.1, 1.24], x=.5 if not v else [.44, .5], y=.55 if not v else .5, amp=.06, mov=[.03, -.02], respira=.05),   # 220-247 mientras tú duermes
        {"scene": "pc_objeto3d", "dur": 64, "etiqueta": "EPISODIO 01", "sub": "lo que vive a oscuras", "serie": "MAR ADENTRO", "titulo": "Vida sin luz",
         "fondo": "#14093a", "color": "#5a2bd6", "paleta": ["#ff5fa8", "#d9ccff", "#3a7bff", "#ffd23c"], "acento": "#ff8cc4", "clean": True,           # 248-311 cortinilla de serie
         "tin": {"type": "tg_fuga", "frames": 12, "color": "#ff5fb0", "color2": "#ffd0f0"}},
        pl("cardumen", .1, 15, enc(.5, .5, 1.12, 1.16, (.55, .5, 1.1, 1.14)), VERDE,                         # 312-326 calamares…
           tin={"type": "tg_fuga", "frames": 10, "color": "#ff5fb0", "color2": "#ffd0f0"}),
        pl("calamar_violeta", .5, 13, enc(.4, .5, 1.05, 1.12, (.36, .5, 1.0, 1.05))),                        # 327-339
        pl("calamar_naranja", .5, 26, enc(.46, .3, 1.7, 1.8, (.45, .3, 1.25, 1.32))),                        # 340-365
        pl("medusa_baja", .1, 12, enc(.3, .5, 1.05, 1.08, (.21, .5, 1.0, 1.04))),                            # 366-377
        foto("amanecer", 18, s=[1.25, 1.36] if not v else [1.12, 1.2], x=.64 if not v else [.82, .8], y=.72, amp=.05, mov=[.02, 0], respira=.05),    # 378-395 y bajan antes del amanecer
        pl("medusa_sombra", .1, 36, enc(.47, .45, 1.1, 1.18, (.5, .47, 1.0, 1.06)), BRASA, fx={"gain": 1.35}, tout={"type": "fadeout", "frames": 8, "to": 1.0}),       # 396-431
    ]

# ------------------------------------------------------------------ Versión AI Lab School
AILAB = {"golpe":  {"fuente": "mont_black", "color": "#ff7a1a", "glow_color": "#ff7a1a", "alto": 0.058, "track": -0.01},
         "grande": {"fuente": "mont_black", "color": "#ffffff", "glow_color": "#ffb070", "alto": 0.050, "track": -0.01},
         "serif":  {"fuente": "mont_semi", "acento": "serif_it", "color": "#ffffff", "color_acento": "#ff7a1a", "glow_color": "#ff7a1a",
                    "alto": 0.0275, "esc_acento": 1.08, "track": -0.01},
         "sub":    {"fuente": "mont_semi", "acento": "serif_it", "color": "#ffffff", "alto": 0.0175, "track": -0.01}}

FORMATOS = {"9:16": (1080, 1920, ""), "16:9": (1920, 1080, "_169")}      # nativo 9:16

def edl(ailab=False, formato="9:16"):
    global VERT
    VERT = formato == "9:16"
    SHOTS = planos(ailab)
    assert sum(s["dur"] for s in SHOTS) == TOTAL, sum(s["dur"] for s in SHOTS)
    for p in PIEZAS:                              # en la cortinilla el subtítulo baja para no tocar el título del casete
        if p["t"] == "sub" and p["fin"] == 312:
            p["y"] = .745 if VERT else .9
    g = {"type": "ct_texto", "start": 0, "dur": TOTAL, "piezas": PIEZAS, "over_finish": True}
    if ailab:
        g["estilos"] = AILAB
    w, h, _ = FORMATOS[formato]
    return {"w": w, "h": h, "fps": 24,
            "finish": {"vignette": 0.38, "grain": 0.02, "bloom": 0.22, "soft": 0.12, "ca": 0.0012, "cap": 0.96, "contrast": 1.14, "saturation": 1.12, "pivot": 70},
            "shots": SHOTS, "gfx": [g]}

if __name__ == "__main__":
    ail = "--ailab" in sys.argv
    fto = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
    out = ("edl_ailab" if ail else "edl") + FORMATOS[fto][2] + ".json"
    json.dump(edl(ail, fto), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, "listo:", TOTAL, "cuadros")
