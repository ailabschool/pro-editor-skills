"""Persona que cuenta algo sentada, con tomas que se apilan sobre ella -> edl.json (9:16) / edl_169.json (16:9)
Pieza: «El intento uno». Todos ellos lo hicieron mal primero.
Uso:  python3 build_edl.py                     # vertical 1080×1920 -> edl.json
      python3 build_edl.py --formato 16:9      # horizontal 1920×1080 -> edl_169.json
      python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 12
24 cuadros por segundo. Las tarjetas son clips que siguen corriendo ("vivo"), no fotos.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["9:16", "16:9"], default="9:16")
HZ = _ap.parse_args().formato == "16:9"
V = not HZ
W, H = (1920, 1080) if HZ else (1080, 1920)
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))

# ------------------------------------------------------------------ un solo revelado para tomas de muchos rodajes
CREMA = "#f6efe4"
OFICIO = {"stops": [[0, "#040202"], [.22, "#180e0b"], [.52, "#7b4f38"], [.8, "#dcae84"], [1, "#fff2df"]], "gamma": .86, "mix": .5}
BN = {"stops": [[0, "#030303"], [.35, "#2d2b2a"], [.72, "#aea9a3"], [1, "#f5f1ea"]], "gamma": .85, "mix": 1}
PERSONA = {"stops": [[0, "#070605"], [.22, "#29231f"], [.5, "#85776b"], [.78, "#d8cdbf"], [1, "#fffaf1"]], "gamma": .92, "mix": .34}
TINTA = "#12100e"
FIN = {"vignette": .18, "grain": .04, "bloom": .10, "soft": .3, "ca": .0006, "cap": 1.0, "contrast": 1.06, "pivot": 90, "saturation": 1.0}

S = []
def persona(clip, dur, en, v, h, **k):
    """La persona, en su sala y con luz de día. v y h = (u, v, escala) del punto de la toma al que mira cada formato."""
    u, y, z = v if V else h
    rw = 1.0 if clip.endswith("_v") else 3.1605 if V else 1.0
    lim = lambda c, r: round(max(-(r * z - 1) / 2, min((r * z - 1) / 2, c)), 4)
    p = {"src": f"src/{clip}.mp4", "in": en, "dur": dur, "look": PERSONA, "fx": {"gain": 1.30},
         "cam": {"s": [z, z * 1.012], "x": [lim((.5 - u) * rw * z, rw)] * 2, "y": [lim((.5 - y) * z, 1)] * 2}, "gfx": [], **k}
    S.append(p)
    return p

def tarjeta(clip, f, rect, en=0, look=OFICIO, rec=(.5, .5, 1.0), **k):
    """rect = (x, y, w, h) en fracción del cuadro · en = segundo en que entra el clip · rec = (u, v, zoom) a qué punto de la toma mira."""
    return {"src": f"src/{clip}.mp4", "vivo": True, "f": f, "x": rect[0], "y": rect[1], "w": rect[2], "h": rect[3], "in": en,
            "recorte": list(rec), "look": look, "empuje": .035, **k}
def pila(tarjetas, **k):
    return {"type": "tc_tarjetas", "base": "cuadro", "tarjetas": [dict(t, z=t.get("z", n)) for n, t in enumerate(tarjetas)], **k}
def junto(*frases, x, y, **k):
    """Texto chico y negro junto a la cabeza, sobre la pared clara. 0.0235 del alto: la medida del reel."""
    return {"type": "tc_subtitulo", "color": TINTA, "x": x, "y0": y, "size": .0235 if V else .028, "paso": .0245 if V else .029,
            "frases": [{"t": t, "f": a, "hasta": b} for t, a, b in frases], **k}
def parrafo(lineas, x, y, size=.040, paso=.043, **k):
    return {"type": "tc_palabras", "modo": "parrafo", "x": x, "y0": y, "size": size, "paso": paso, "espacio": .32, "color": CREMA,
            "lineas": [[list(w) for w in l] for l in lineas], **k}

# ================================================================== 1 · gancho: la persona y 15 oficios con la cara en el mismo sitio
persona("sofa_a", 5, 2.35, (.52, .5, 1.0), (.415, .47, 1.20))
ROSTROS = [("boxeador", .3), ("pintora", .6), ("arco", 1.1), ("violinista", 3.6), ("bartender", 5.2 - .4), ("esquina", .4), ("violin", .5), ("vendas_cara", .2),
           ("boxeadora", .5), ("bailarina", .4), ("cuerdas", 1.7), ("examen", .6), ("rincon", .6), ("cansado", 1.0), ("golpe", .9)]
S.append({"scene": "tc_rafaga_caras", "dur": 38, "imgs": [{"src": f"src/{c}.mp4", "t": t, **({"tapa": [.19, .76, .14, .19]} if c == "golpe" else {})} for c, t in ROSTROS],
          "durs": [3, 2, 3, 2, 3, 2, 3, 2, 2, 3, 2, 3, 2, 1, 5], "fantasma": [2, 7, 12, 17, 22, 28, 32],
          "looks": [OFICIO, OFICIO, BN, OFICIO, OFICIO, BN, OFICIO, OFICIO, BN, OFICIO, OFICIO, BN, OFICIO, OFICIO, OFICIO],
          "ojos": [.50, .285] if V else [.5, .31], "alto_cara": .19, "enderezar": .35, "fondo": {"giro": 16, "zoom": .12},
          "fondo_inicial": {"src": "src/sofa_a.mp4", "in": 2.55}, "grano": .02, "nitidez": .5, "look": "none",
          "ventana": {"ancho": .90, "arriba": .235, "abajo": .50} if V else {"ancho": .98, "arriba": .24, "abajo": .50}})

# ================================================================== 2 · la pila: 8 en blanco y negro y 8 a color que las tapan
C2 = persona("sofa_a", 74, 3.4, (.53, .5, 1.0), (.415, .47, 1.20))
PILA = [("guitarra", .5, (.35, .5, 1.0)), ("piano", .3, (.5, .5, 1)), ("dedos", 1.0, (.5, .55, 1)), ("vendas", 1.0, (.5, .4, 1.1)), ("taller", .5, (.75, .5, 1.2)),
        ("lienzo", .3, (.45, .55, 1)), ("patineta", .9, (.45, .5, 1.1)), ("examen", 2.0, (.42, .45, 1)),
        ("rincon", .3, (.5, .45, 1)), ("puntas", .4, (.5, .55, 1)), ("bartender", .8, (.58, .4, 1.1)), ("violinista", .5, (.5, .4, 1)), ("acuarela", .4, (.5, .5, 1)),
        ("baile", 1.0, (.45, .5, 1.2)), ("cuerdas", .3, (.5, .4, 1)), ("lienzo", 2.0, (.6, .5, 1.2))]
if V:                                                    # rectángulos medidos en el reel
    R = [(.000, .520, .245, .195), (.063, .697, .274, .205), (.281, .535, .259, .188), (.296, .829, .272, .171), (.424, .615, .244, .236), (.659, .524, .230, .170),
         (.722, .624, .278, .188), (.609, .760, .272, .194), (.024, .752, .346, .248), (.094, .539, .296, .249), (.374, .751, .339, .249), (.456, .501, .326, .276),
         (.657, .678, .343, .299), (.581, .499, .419, .281), (.322, .683, .356, .298), (.000, .507, .456, .245)]
else:                                                    # apaisado: a lo ancho, sin tocar la cara
    R = [(.02, .50, .13, .28), (.17, .66, .14, .30), (.31, .60, .12, .27), (.58, .56, .13, .30), (.72, .68, .14, .28), (.86, .52, .13, .29), (.45, .70, .13, .27), (.06, .74, .13, .25),
         (.00, .58, .19, .42), (.60, .60, .19, .40), (.17, .52, .16, .36), (.80, .46, .20, .38), (.32, .63, .18, .37), (.76, .70, .18, .30), (.48, .66, .17, .34), (.13, .74, .20, .26)]
C2["gfx"] = [pila([tarjeta(c, n * 2, R[n], en, BN if n < 8 else OFICIO, rec) for n, (c, en, rec) in enumerate(PILA)]),
             junto(("Eso no sale\nen los videos.", 4, 34), ("Nadie sube\nel intento uno.", 34, 74), x=.800 if V else .838, y=.150 if V else .16)]

# ================================================================== 3 · sobre negro: una sola toma partida en seis ventanas que corren a la vez
negro = lambda dur, gfx: S.append({"src": "black", "color": "#030202", "dur": dur, "look": "none", "gfx": gfx})
VENT = [(0, (.324, .395, .352, .225), 3, (.60, .56, 2.0)), (1, (.620, .592, .307, .165), 4, (.47, .66, 2.8)), (2, (.096, .266, .300, .215), 1, (.86, .55, 1.6)),
        (2, (.126, .742, .717, .195), 0, (.42, .55, 1.05)), (4, (.180, .160, .663, .120), 5, (.45, .22, 1.3)), (4, (.644, .034, .258, .182), 6, (.215, .33, 2.6))]
if HZ:
    VENT = [(0, (.40, .30, .20, .40), 3, (.60, .56, 1.9)), (1, (.62, .58, .17, .25), 4, (.47, .66, 2.6)), (2, (.16, .10, .17, .38), 1, (.86, .55, 1.6)),
            (2, (.22, .70, .40, .25), 0, (.42, .55, 1.05)), (4, (.30, .08, .37, .21), 5, (.45, .22, 1.3)), (4, (.72, .06, .145, .32), 6, (.215, .33, 2.5))]
negro(58, [pila([tarjeta("estudio", f, r, .3, OFICIO, rec, z=z, sincro=True, luz=1.35) for f, r, z, rec in VENT]),
           parrafo([[("Subimos", 0), ("el", 6), ("día", 9)], [("en", 17), ("que", 20), ("por", 24), ("fin", 28)], [("salió.", 36)]],
                   .12 if V else .065, .656 if V else .56, .038 if V else .044, .038 if V else .045)])

# ================================================================== 4 · dos tarjetas lentas
C4 = persona("sofa_v" if V else "sofa_b", 58, .8 if V else .3, (.5, .5, 1.0), (.5, .5, 1.0))
C4["gfx"] = [pila([tarjeta("examen", 10, (.055, .555, .50, .195) if V else (.565, .43, .20, .34), 1.0, BN, (.45, .5, 1.05)),
                   tarjeta("giro", 32, (.40, .705, .545, .205) if V else (.715, .53, .235, .40), .4, OFICIO, (.52, .4, 1.05), luz=1.15)]),
             junto(("Comparas\ntu día uno", 6, 30), ("con su\ndía mil.", 30, 58), x=.810 if V else .70, y=.150 if V else .16)]

# ================================================================== 5 · lámina carmesí en zigzag
if V:
    Z = [((.505, .115, .455, .300), (.115, .250)), ((.105, .385, .455, .330), (.600, .535)), ((.505, .640, .455, .300), (.115, .770))]
else:
    Z = [((.055, .09, .25, .56), (.055, .755)), ((.375, .33, .25, .58), (.375, .148)), ((.695, .09, .25, .56), (.695, .755))]
S.append({"scene": "tc_muro", "dur": 86, "gfx": [
    pila([tarjeta("harina", 0, Z[0][0], .2, OFICIO, (.5, .55, 1.0), luz=1.22), tarjeta("acorde", 27, Z[1][0], .3, BN, (.60, .5, 1.05), luz=1.7),
          tarjeta("golpe", 54, Z[2][0], .1, OFICIO, (.445, .29, 1.72))]),
    parrafo([[("el", 3), ("pan", 6)], [("que", 11), ("no", 14)], [("subió", 17)]], *Z[0][1], .046, .049),
    parrafo([[("el", 30), ("acorde", 33)], [("que", 38)], [("zumbó", 42)]], *Z[1][1], .046, .049),
    parrafo([[("el", 56), ("golpe", 59)], [("que", 64), ("no", 67)], [("viste", 70)]], *Z[2][1], .046, .049)]})

# ================================================================== 6 · a cuadro completo, una palabra por golpe
def lleno(clip, en, u, y, s, w, dur=8, luz=1.1):
    x = (.5 - u) * (3.1605 if V else 1) * s
    m = ((3.1605 if V else 1) * s - 1) / 2
    S.append({"src": f"src/{clip}.mp4", "in": en, "dur": dur, "look": OFICIO, "fx": {"gain": luz}, "cam": {"s": [s, s * 1.05], "x": [max(-m, min(m, x))] * 2, "y": [(.5 - y) * s if s > 1 else 0] * 2},
              "gfx": [{"type": "tc_subtitulo", "color": "#ffffff", "x": .5, "y0": .505, "size": .034 if V else .040, "paso": .03, "peso": "Inter-SemiBold",
                       "frases": [{"t": w, "f": 0}]}]})
lleno("puntas", .5, .50, .5, 1.02, "otra")
lleno("boxeadora", 1.3, .45, .5, 1.02, "vez")
lleno("acuarela", .9, .45, .5, 1.02, "otra")
lleno("patineta", .5, .47 if V else .38, .5, 1.02 if V else 1.18, "vez", 9, .62)

# ================================================================== 7 · cartel: palabra gigante sobre una toma, en carmesí
T = (.15, .235, .70, .50) if V else (.31, .09, .38, .82)
S.append({"scene": "tc_muro", "dur": 52, "gfx": [
    pila([tarjeta("vendas", 0, T, .2, OFICIO, (.5, .5, 1.0), luz=1.1)]),
    {"type": "tc_subtitulo", "color": CREMA, "x": .5, "y0": .575 if V else .66, "size": .026 if V else .030, "peso": "Inter-SemiBold", "frases": [{"t": "Primero van", "f": 4}]},
    {"type": "tc_palabras", "modo": "cartel", "palabras": [["CIEN", 9, 22], ["INTENTOS", 22, 36], ["MALOS.", 36, 60]], "x": .5, "y0": .680 if V else .84,
     "ancho": .62 if V else .72, "alto_max": .085, "color": CREMA}]})

# ================================================================== 8 · sobre negro, cursiva que desborda la tarjeta
B = (.16, .285, .68, .3825) if V else (.30, .08, .40, .62)
negro(54, [pila([tarjeta("baile", 0, B, 1.6, OFICIO, (.44, .5, 1.12), luz=1.15)]),
           parrafo([[("Empezar", 4), ("mal", 10)], [("también", 19), ("es", 25), ("empezar.", 29)]], .115 if V else .285, .648 if V else .70, .056 if V else .060, .054 if V else .062, cursiva=True)])

# ================================================================== 9 · la persona, limpia: un corte más cerca para el remate
C9 = persona("sofa_a", 22, .5, (.53, .5, 1.0), (.415, .47, 1.20))
C9["gfx"] = [junto(("Hoy te toca", 4, 22), x=.800 if V else .838, y=.160 if V else .17)]
C10 = persona("sofa_b", 38, 4.8, (.495, .5, 1.0), (.5, .5, 1.0), tout={"type": "fadeout", "frames": 8, "to": 1.0})
C10["gfx"] = [junto(("el número\nuno." if V else "el número uno.", 0, 38), x=.845 if V else .70, y=.150 if V else .17)]

# el texto del gancho cruza el corte: nace sobre la persona y no se mueve mientras cambian las caras
PAL = [("Todos", 0, 0, 0), ("ellos", 5, 1, 0), ("lo", 13, 0, 1), ("hicieron", 16, 0, 2), ("mal", 24, 1, 1), ("primero", 32, 1, 2)]
edl = {"w": W, "h": H, "fps": 24, "finish": FIN, "shots": S, "gfx": [
    {"type": "tc_palabras", "modo": "columnas", "start": 0, "dur": 43, "over_finish": True, "palabras": [{"w": w, "f": f, "col": c, "lin": l} for w, f, c, l in PAL],
     "x_izq": .10 if V else .20, "x_der": .90 if V else .80, "y0": .520 if V else .50, "paso": .0585, "size": .064, "sombra": .05}]}
out = "edl_169.json" if HZ else "edl.json"
json.dump(edl, open(os.path.join(HERE, out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out + ":", sum(s["dur"] for s in S), "cuadros,", len(S), "planos,", round(sum(s["dur"] for s in S) / 24, 1), "s")
