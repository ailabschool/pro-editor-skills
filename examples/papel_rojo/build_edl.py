"""«El imprevisto»: pieza de 23 s en el estilo «papel rojo y negro» (medidas de la referencia Dgfh5SEx-fc, 1440x1080 a 30 fps).
La tinta roja es el plan (líneas, reloj, tabla) y la negra es el imprevisto: un gato de papel que lo pisa, tira la taza y al
final se duerme en la única casilla que quedó libre. Historia, textos y personaje propios; no usa material externo.

  python3 build_edl.py [--ailab] [--formato 4:3|16:9|9:16] && python3 ../../kit/proedit.py edl_916.json out.mp4
  4:3 es el nativo (edl.json); 16:9 -> edl_169.json; 9:16 -> edl_916.json (con --ailab: edl_ailab, _169, _916, naranja #ff7a1a).
Unidades: x = fracción del ancho del lienzo 4:3; y y tamaños = fracción de su alto. En 9:16 varias escenas se rehacen (V).
"""
import json, os, sys

AILAB = "--ailab" in sys.argv
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "4:3"
DIM = {"4:3": (1440, 1080, ""), "16:9": (1920, 1080, "_169"), "9:16": (1080, 1920, "_916")}[FMT]
V, H = FMT == "9:16", FMT == "16:9"
def LZ(k, y=None):                                 # lienzo agrandado solo en vertical (el dibujo llena el ancho)
    return {"lienzo": dict({"s": k}, **({"y": y} if y else {}))} if V else {}
ROJO = "#f26a10" if AILAB else "#8f0d14"          # tinta de trazos y textos
PLENO = "#f26a10" if AILAB else "#9e1513"         # fondo pleno
TINTA = "#141212"                                 # negro de recortes y títulos
G = .0155                                         # con la orilla de tinta corrida se ve de 1.8 % del alto (el reel mide 1.6 a 1.9 %)

def shot(dur, capas, fondo="papel", **kw):
    d = {"scene": "pr_escena", "dur": dur, "look": "none", "fondo": PLENO if fondo == "rojo" else fondo, "capas": capas,
         "tinta": ROJO}
    if fondo == "rojo":
        d["luz"] = {"fuerza": .16, "arruga": .025, "u0": .42}; d["grano"] = .4
    if fondo == "papel":
        d["salpica"] = 60 if V else 46
    d.update(kw)
    return d

def M(t, x, y, f0, f1=None, ancho=None, **kw):       # letra a mano (marcador) en stop-motion
    d = {"tipo": "mano", "t": t, "x": x, "y": y, "f0": f0, "size": .2}
    if f1 is not None: d["f1"] = f1
    if ancho: d["ancho"] = ancho
    d.update(kw)
    return d

def E(t, x, y, f0, size=.034, **kw):                # etiqueta chica, también a mano: junto al plumón una sans se ve a computadora
    d = {"tipo": "etiqueta", "t": t, "x": x, "y": y, "f0": f0, "size": size * 1.5, "color": ROJO, "tracking": .02, "font": "mano"}
    d.update(kw)
    return d

def TR(forma, f0=0, f1=0, **kw):
    d = {"tipo": "trazo", "forma": forma, "f0": f0, "f1": f1, "color": ROJO, "op": .95, "grosor": G, "temblor": .0045}
    d.update(kw)
    return d

def GATO(poses, **kw):
    P = []
    for p in poses:                                  # (repeticiones, {pose})
        P += [p[1]] * p[0]
    d = {"tipo": "gato", "paso": 2, "poses": P, "acento": "#ffffff" if AILAB else "#e8982a", "color": TINTA}
    d.update(kw)
    return d

def T(t, x, y, f0, **kw):                            # subtítulo que se escribe palabra por palabra
    d = {"tipo": "tecleo", "t": t, "x": x, "y": y, "f0": f0, "size": .088 if V else .072, "cada": 5, "color": TINTA, "font": "mano", "tracking": .01}
    d.update(kw)
    return d

shots = []
# 1 · 0-80  «TENÍAS UN PLAN PERFECTO.» en stop-motion; detrás del papel se apoya una pata
z = 1.0 if not V else 1.12
shots.append(shot(80, [
    {"tipo": "sombra_pata", "f0": 44, "x": .5, "y": .5, "s": .98 if V else .92, "entra": 3},
    M("TENÍAS", .5, .47, 0, 13, ancho=.64, pasos_in=0), M("UN", .5, .47, 13, 20, ancho=.24, pasos_in=1),
    M("PLAN", .5, .47, 20, 33, ancho=.52), M("PERFECTO.", .5, .47, 33, 76, ancho=.80, pasos_out=2)],
    luz={"arruga": .24, "fuerza": .24, "u0": .5, "nivel": 1.04}, **LZ(z)))
# 2 · macro: la línea roja se está trazando
shots.append(shot(20, [TR("reloj", previos=1, tiempos=[[-1, -1]] * 6 + [[-1, -1]] * 6 + [[-30, 22]], s=2.1, x=.30, y=.82, grosor=.030, temblor=.008)],
                  luz={"ang": 60, "u0": .32, "fuerza": .34}))
# 3 · retícula y columna: un renglón cada 6-8 cuadros
RET_V = [[[-.10, -1.1], [-.10, 1.35]], [[-.7, .56], [.7, .56]], [[-.7, -.3], [-.10, -.3]], [[-.4, -.3], [-.4, .56]],
         [[-.7, .1], [-.4, .1]], [[.3, .56], [.3, 1.35]], [[-.4, .25], [-.10, .25]], [[-.25, .25], [-.25, .56]]]
RET_H = [[[-.64, -.6], [-.64, .6]], [[.02, -.6], [.02, .6]], [[-.95, .07], [.02, .07]], [[-.26, .07], [-.26, .6]],
         [[-.26, .26], [.02, .26]], [[-.95, .42], [.95, .42]], [[-.14, .07], [-.14, .26]], [[-.95, -.22], [-.64, -.22]]]
col = [["CADA", 14], ["COSA", 21], ["EN SU", 29], ["LUGAR.", 37]]
shots.append(shot(66, [
    TR("poli", pts=RET_V if V else RET_H, previos=5, tiempos=[[0, 22], [18, 34], [30, 44]], s=1.0),
    {"tipo": "columna", "lines": [{"t": t, "f": f} for t, f in col], "x": .47 if V else .56, "y": .02 if V else .14,
     "pitch": .150 if V else .132, "size": .205 if V else .178, "color": ROJO, "op": .95, "font": "mano", "tracking": .01}],
    luz={"ang": 38, "u0": .34, "fuerza": .34}))
ESC_V = [[[-.55, .75], [-.55, .5], [-.33, .5], [-.33, .25], [-.11, .25], [-.11, 0], [.11, 0], [.11, -.25], [.33, -.25], [.33, -.5], [.56, -.5]],
         [[.45, -.5], [.45, -.98]], [[.45, -.98], [.68, -.88], [.45, -.77]]]          # en vertical los escalones suben más
# 4 · el reloj y 5 · la meta: dos diagramas completos con su etiqueta
shots.append(shot(22, [TR("reloj", previos=99, s=.96 if V else .66), E("SEIS", .15 if not V else .5, .5 if not V else -.14, 0, size=.05 if V else .034),
                       E("EN PUNTO", .87 if not V else .5, .5 if not V else 1.13, 5, size=.05 if V else .034)], luz={"u0": .44, "ang": 30, "fuerza": .3}, **LZ(1.12)))
shots.append(shot(24, [TR("poli" if V else "escalera", 0, 12, previos=1, s=.78 if V else .72, x=.45 if V else .44, y=.62 if V else .54, **(dict(pts=ESC_V) if V else {})), E("META", .80 if V else .975, -.24 if V else .225, 9, size=.05 if V else .034)],
                  luz={"u0": .42, "ang": 55, "fuerza": .3}, **LZ(1.02)))
# 6 · la semana en una tabla… y cae la pata
dias = ["LUNES", "MARTES", "JUEVES", "CORRER", "ESTUDIAR", "AHORRAR", "DORMIR", "DORMIR", "DORMIR"]
tf = [4, 7, 10, 18, 23, 28, 36, 39, 42]
tab = dict(s=1.02, ar=.92) if V else dict(s=.62, ar=1.72)
cx, cy = (.92 * 1.02 * .75 / 3, 1.02 / 3) if V else (1.72 * .62 * .75 / 3, .62 / 3)
cae = [(1, {"dy": -1.0, "s": 1.25}), (1, {"dy": -.35, "s": 1.12}), (1, {"dy": .02, "estira": .93}), (1, {"dy": .0, "estira": 1.03}), (13, {}), (1, {"dy": -.05, "rot": 2}), (9, {"rot": 2})]
shots.append(shot(100, [TR("tabla", previos=5, tiempos=[[0, 9], [8, 18], [16, 26], [24, 32]], **tab)] +
                  [E(t, .5 + (n % 3 - 1) * cx, .5 + (n // 3 - 1) * cy, f, size=.041 if V else .034) for n, (t, f) in enumerate(zip(dias, tf))] +
                  [GATO([(k, dict(p, forma="pata")) for k, p in cae], x=.53, y=.56, s=.92 if V else .8, f0=62)],
                  luz={"u0": .46, "ang": 48, "fuerza": .3}, negativo=[66], **LZ(1.0)))
# 7 · rojo pleno: entra el gato llenando el cuadro, se asienta, parpadea; título a todo lo ancho
g0 = [(1, dict(s=3.2, dy=.72, ojos="platos")), (1, dict(s=2.6, dy=.52, ojos="platos")), (1, dict(s=2.0, dy=.30, ojos="platos")),
      (1, dict(s=1.45, dy=.12, ojos="platos", estira=1.08)), (1, dict(s=1.08, dy=.02, estira=.9)), (1, dict(estira=.95)), (1, dict(estira=1.03)),
      (4, dict(cola=.0)), (1, dict(ojos="linea")), (1, dict(ojos="linea", cola=.3)), (3, dict(cola=.7)), (4, dict(cola=1.0, cab=[0, 0, 9], ojos="platos")),
      (3, dict(cola=.6, cab=[.01, .01, 16], ojos="platos")), (2, dict(cola=.1, cab=[.01, 0, 8])), (3, dict(cola=-.3, mira=[-1, .2])),
      (3, dict(cola=-.6, mira=[-1, .2])), (1, dict(cola=-.4, ojos="linea")), (4, dict(cola=.0, ojos="desden")), (12, dict(cola=.5, ojos="desden"))]
tit7 = ([M("EL", .5, -.35, 34, ancho=.22, pasos_in=1, engrosa=.02, color="#0c0505"), M("IMPREVISTO", .5, -.12, 40, ancho=.92, pasos_in=1, engrosa=.02, color="#0c0505")] if V else
        [M("EL", -.03 if H else .11, .125, 34, ancho=.145 if H else .115, pasos_in=1, engrosa=.02, color="#0c0505"), M("IMPREVISTO", .60, .125, 40, ancho=1.0 if H else .76, size=.1, pasos_in=1, engrosa=.02, color="#0c0505")])
shots.append(shot(96, tit7 + [GATO(g0, x=.44 if V else .47, y=.64 if V else .625, s=1.0 if V else .63)], fondo="rojo", negativo=[2]))
# 8 · la mesa: empuja la taza mirando a cámara
bx, by = (.40, .60) if V else (.40, .67)                                    # orilla de la mesa
L = lambda d=0, r=0: [round(bx + .10 + d, 3), r]
tz = .24 if V else .19
sy = by - tz * .5
sg = .86 if V else .60
g1 = [(6, dict(cola=.0)), (4, dict(cola=.4, mira=[-1, .4])), (2, dict(cola=.6, mira=[-1, .5], pata=[-.30, .12])), (4, dict(cola=.7, mira=[-1, .5], pata=[-.40, .16])),
      (4, dict(cola=.4, pata=[-.40, .16], ojos="abiertos")), (2, dict(cola=.2, pata=[-.40, .16], ojos="desden")), (1, dict(cola=.2, pata=[-.47, .16], ojos="desden")),
      (3, dict(cola=.3, pata=[-.51, .16], ojos="desden")), (2, dict(cola=.4, pata=[-.56, .16], ojos="desden")), (1, dict(cola=.5, pata=[-.66, .15], ojos="desden")),
      (4, dict(cola=.6, pata=[-.66, .15], mira=[-1, 1])), (2, dict(cola=.7, pata=[-.40, .2], mira=[-1, 1])), (3, dict(cola=.8, mira=[-1, 1])), (1, dict(ojos="linea")), (20, dict(cola=.2, ojos="desden"))]
gx = .72 if V else .74
# la taza sigue la punta de la pata: x = gx + pata*s*(3/4) - radio
px = lambda q: round(gx - q * sg * .75 - tz * .33, 3)
f_ = [[0, px(.40)], [44, px(.40)], [45, px(.47)], [46, px(.47)], [47, px(.51)], [52, px(.51)], [53, px(.56)], [56, px(.56)], [58, px(.66)], [66, px(.80)]]
fin = 2.2 if V else 1.35
shots.append(shot(104, [
    {"tipo": "taza", "s": tz, "x": f_, "y": [[0, sy], [57, sy], [59, sy + .02], [62, sy + .16], [65, sy + .42], [68, fin]], "rot": [[0, 0], [55, 0], [57, -10], [61, -48], [68, -130]], "color": ROJO, "f1": 70},
    {"tipo": "trazo", "forma": "poli", "pts": [[[0, 0], [1.6, .0]], [[.07, 0], [.07, 1.6]]], "previos": 99, "s": 1.0, "x": bx, "y": by, "grosor": .016, "temblor": .003, "color": TINTA},
    GATO(g1, x=gx, y=by - sg * .485, s=sg),
    *([T("NO AVISA.", .54, .92, 8, anchor="l", f1=70, size=.115), T("Y NO PIDE", .54, .92, 74, anchor="l", size=.115), T("PERDÓN.", .54, 1.07, 89, anchor="l", size=.115)] if V else
      [T("NO AVISA.", -.03 if H else .06, .13, 8, anchor="l", f1=70, size=.085 if H else .072), T("Y NO PIDE PERDÓN.", -.03 if H else .06, .13, 74, anchor="l", size=.085 if H else .072)])], fondo="blanco", grano=.45, luz={"fuerza": .16, "arruga": .05, "u0": .4}))
# 9 · huellas que se multiplican
shots.append(shot(44, [{"tipo": "huellas", "serie": [[0, 2], [11, 3], [20, 4], [28, 6]] if V else [[0, 3], [11, 5], [20, 7], [28, 9]], "hueco": .5, "hueco_alto": .075, "color": "#1a0708"},
                       T("Y RARA VEZ VIENE SOLO.", .5, .5, 3, cada=6, color="#0c0505", size=.092 if V else .084)], fondo="rojo"))
# 10 · tiras de papel: la misma frase con dos palabras cambiadas
pw = "#b3a39f"
P1, P2, C1, C2 = (((.5, .25, .62), (.5, .93, .88), (.5, -.08, .50), (.5, .60, .50)) if V else
                  ((.725, .375, .31), (.70, .60, .42), (.385, .375, .24), (.305, .60, .25)))       # x, y, ancho; en vertical se apila
def MM(t, p, **kw): return M(t, p[0], p[1], 0, ancho=p[2], pasos_in=0, **kw)
def CI(t, p, k=1.0, **kw): return dict({"tipo": "cinta", "t": t, "x": p[0], "y": p[1], "size": .2, "ancho": p[2] * k}, **kw)
shots.append(shot(88, [
    {"tipo": "sombra_pata", "f0": 62, "x": .22, "y": .80 if not V else 1.0, "s": .5 if not V else .8, "op": .35, "blur": .03},
    MM("PLAN", P1), MM("HUECOS.", P2), CI("MAL", C1, .84, f0=4, f1=42), CI("TAPA", C2, f0=10, f1=45),
    CI("BUEN", C1, f0=48, color=ROJO, papel=pw), CI("DEJA", C2, f0=56, color=ROJO, papel=pw)],
    luz={"fuerza": .32, "nivel": .97, "arruga": .2, "u0": .24, "periodo": 90, "deriva": .06}))
# 11 · la tabla nueva: una casilla libre y alguien dormido en ella
t2 = dict(s=1.12, ar=.80, cols=2, rows=3, y=.42) if V else dict(s=.62, ar=1.80, cols=3, rows=2, y=.40)
c2x, c2y = (.80 * 1.12 * .75 / 2, 1.12 / 3) if V else (1.80 * .62 * .75 / 3, .31)
def cel(i, j):
    return (.5 + (i - .5) * c2x, .42 + (j - 1) * c2y) if V else (.5 + (i - 1) * c2x, .40 + (j - .5) * c2y)
pon = [("CORRER", 0, 0), ("ESTUDIAR", 1, 0), ("AHORRAR", 0, 1), ("DORMIR", 0, 2), ("LEER", 1, 2)] if V else [("CORRER", 0, 0), ("ESTUDIAR", 1, 0), ("AHORRAR", 2, 0), ("DORMIR", 0, 1), ("LEER", 2, 1)]
gxf, gyf = cel(1, 1)
Z = dict(forma="duerme")
res = [(1, dict(s=1.5, dy=-.3)), (1, dict(s=1.2, dy=-.08)), (1, dict(estira=.85)), (1, dict(estira=1.05)), (6, dict(ojos="linea"))] + [(9, dict(ojos="dormido", estira=1.0)), (9, dict(ojos="dormido", estira=1.035))] * 4
shots.append(shot(112, [TR("tabla", previos=6, tiempos=[[0, 10], [8, 18]], **t2)] +
                  [E(t, *cel(i, j), 6 + 4 * n, size=.05 if V else .036) for n, (t, i, j) in enumerate(pon)] +
                  [GATO([(k, dict(p, **Z)) for k, p in res], x=gxf, y=gyf + .03, s=.42 if V else .335, f0=34),
                   M("Deja un hueco.", .5, 1.14 if V else .845, 56, ancho=.72 if V else .50, font="mano", pasos_in=2, engrosa=.02),
                   TR("poli", 68, 82, pts=[[[-.36, .0], [-.05, -.012], [.36, .004]]], s=1.0 if V else .85, x=.5, y=1.27 if V else .945, grosor=.013, color=TINTA)],
                  luz={"u0": .5, "ang": 48, "fuerza": .26}, seed=402, **LZ(1.0)))

edl = {"w": DIM[0], "h": DIM[1], "fps": 30,
       "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0},
       "shots": shots, "captions": []}
out = ("edl_ailab" if AILAB else "edl") + DIM[2] + ".json"
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), out), "w"), ensure_ascii=False, indent=1)
print(out, "cuadros:", sum(s["dur"] for s in shots))
