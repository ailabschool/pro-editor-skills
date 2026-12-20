"""Reconstrucción del estilo «papel rojo y negro» (referencia Dgfh5SEx-fc, 1440x1080 a 30 fps) en 5 tramos con sus tiempos:
  A  0.00-14.97 s (cuadros 0-449): palabras de marcador en stop-motion, sombra de mano tras el papel, macros de trazo rojo,
     retícula que se dibuja + columna apilada, desfile vertical de palabras, recorte sobre rojo pleno, plumón en macro,
     tres diagramas con etiqueta chica, tabla 3x3 que se llena de palabras y la misma tabla en tiza sobre negro.
  B 25.17-28.37 s (755-851): personaje recortado que entra en stop-motion sobre rojo pleno + título a todo lo ancho.
  C 37.53-39.03 s (1126-1171): fondo blanco con patrón de iconos y frase chica en negrita.
  D 17.97-20.87 s (539-626): palabras de marcador + palabras sobre tiras de papel que se cambian en stop-motion.
  E (libre, 1.5 s): palabra a mano gigante con aberración cromática y subrayado que se traza.
Textos propios (aprender IA). Uso: python3 build_edl.py [--ailab] && python3 ../../kit/proedit.py edl.json out.mp4
  --ailab: versión AI Lab School (naranja #ff7a1a en vez de rojo, título solo en el gancho).
  --formato 4:3|16:9|9:16: 4:3 es el nativo (edl.json); 16:9 -> edl_169.json; 9:16 -> edl_916.json (con --ailab: edl_ailab_169/916).
     El plugin maqueta cada escena en un lienzo 4:3 dentro del cuadro (16:9: centrado a todo el alto; 9:16: a todo el ancho,
     centrado en el área segura). En 9:16 además se agranda el lienzo o el dibujo por escena y se rehacen dos composiciones (V).
"""
import json, os, sys

AILAB = "--ailab" in sys.argv
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "4:3"
DIM = {"4:3": (1440, 1080, ""), "16:9": (1920, 1080, "_169"), "9:16": (1080, 1920, "_916")}[FMT]
V = FMT == "9:16"
def LZ(k):                                         # lienzo agrandado solo en vertical (el dibujo llena el ancho)
    return {"lienzo": {"s": k}} if V else {}
ROJO = "#ff7a1a" if AILAB else "#8f0d14"          # tinta de trazos y textos
PLENO = "#ff7a1a" if AILAB else "#9e1513"         # fondo pleno
NEGRO = "#0e1112"
OP = .97 if AILAB else .93

def shot(dur, capas, fondo="papel", **kw):
    d = {"scene": "pr_escena", "dur": dur, "look": "none", "fondo": PLENO if fondo == "rojo" else fondo, "capas": capas,
         "borde": not AILAB}
    if fondo == "rojo":
        d["luz"] = {"fuerza": .16, "arruga": .025, "u0": .42}
        d["grano"] = .35
    d.update(kw)
    return d

def M(t, x, y, f0, f1=None, ancho=None, **kw):       # letra a mano (marcador) en stop-motion
    d = {"tipo": "mano", "t": t, "x": x, "y": y, "f0": f0, "size": .2}
    if f1 is not None: d["f1"] = f1
    if ancho: d["ancho"] = ancho
    d.update(kw)
    return d

def E(t, x, y, f0, size=.03, **kw):                 # etiqueta sans chica
    d = {"tipo": "etiqueta", "t": t, "x": x, "y": y, "f0": f0, "size": size, "color": ROJO, "tracking": 0.0}
    d.update(kw)
    return d

def TR(forma, f0=0, f1=0, **kw):
    d = {"tipo": "trazo", "forma": forma, "f0": f0, "f1": f1, "color": ROJO, "op": OP}
    d.update(kw)
    return d

shots = []
# ================================================================ A (0-449)
# A1 0-108: una palabra a la vez, 4-5 pasos de 12 fps cada una (fragmentos -> entera -> fragmentos); en el cuadro 46
# aparece la sombra de una mano detrás del papel; la última palabra se borra en 3 pasos y entran dos palabras rojas chicas.
shots.append(shot(108, [
    {"tipo": "sombra_mano", "f0": 46, "x": .5, "y": .56, "s": .95, "entra": 2},
    M("DICEN", .5, .47, 2, 12, ancho=.62), M("QUE", .5, .47, 12, 22, ancho=.34), M("LA IA", .5, .47, 22, 30, ancho=.42),
    M("NO", .5, .47, 30, 37, ancho=.22, pasos_in=1), M("TIENE", .5, .47, 37, 42, ancho=.5, pasos_in=0),
    M("REGLAS", .19, .47, 42, 48, ancho=.56, anchor="l", pasos_out=0),
    M("REGLAS...", .19, .47, 48, 75, ancho=.70, anchor="l", pasos_in=0, pasos_out=3),
    M("PERO", .20 if V else .135, .49, 84, ancho=.105, color=ROJO, pasos_in=2),
    M("SÍ TIENE.", .775 if V else .80, .49, 93, ancho=.15, color=ROJO, pasos_in=2)],
    luz={"arruga": .13, "fuerza": .22, "u0": .5}, **LZ(1.1)))
# A2 108-130: macro fijo de un diagrama rojo (solo se mueve la luz)
shots.append(shot(22, [TR("rueda", previos=99, s=2.5, x=.02, y=.18, grosor=.034, temblor=.008)], luz={"ang": 20, "u0": .34}))
# A3 130-151: macro de una línea que se está trazando
shots.append(shot(21, [TR("reticula", previos=7, tiempos=[[-30, 60]], s=2.7, x=1.25, y=-.2, grosor=.04, temblor=.01)],
                  luz={"ang": 60, "u0": .3}))
# A4 151-229: retícula; dos rayas cortas se trazan (0-24 y 38-50); la columna entra un renglón cada 5-10 cuadros
col = [["LA IA", 29], ["TIENE", 39], ["TODA", 44], ["CLASE", 49], ["DE", 56], ["LEYES.", 59]]
# En vertical la retícula se redibuja para el cuadro alto (líneas a sangre arriba y abajo) y la columna crece a su derecha.
RET_V = [[[-.08, -1.1], [-.08, 1.35]], [[-.7, .56], [.7, .56]], [[-.7, -.3], [-.08, -.3]], [[-.4, -.3], [-.4, .56]],
         [[-.7, .1], [-.4, .1]], [[.3, .56], [.3, 1.35]], [[-.4, .25], [-.08, .25]], [[-.24, .25], [-.24, .56]]]
shots.append(shot(78, [
    TR("poli", pts=RET_V, previos=6, tiempos=[[0, 24], [38, 50]], s=1.0, grosor=.036, temblor=.006) if V else
    TR("reticula", previos=6, tiempos=[[0, 24], [38, 50]], s=1.0, grosor=.036, temblor=.006),
    {"tipo": "columna", "lines": [{"t": t, "f": f} for t, f in col], "x": .475 if V else .565, "y": -.02 if V else .115,
     "pitch": .172 if V else .145, "size": .182 if V else .157,
     "color": ROJO, "op": .9}], luz={"ang": 38, "u0": .30, "fuerza": .42}))
# A5 229-251: tres rótulos de marcador desfilan hacia arriba con barrido vertical y frenan en el tercero
off = [[0, .92], [3, .50], [6, .18], [9, .04], [11, 0]]
vb = [[0, .06], [6, .035], [10, .01], [11, 0]]
shots.append(shot(22, [M("PASO %d" % (n + 1), .5, [[f, .47 + (n - 2) * .46 + o] for f, o in off], 0, ancho=.8, pasos_in=0,
                         vblur=vb) for n in range(3)], luz={"fuerza": .12, "nivel": 1.08}))
# A6 251-259: recorte sobre rojo pleno, 4 poses de 2 cuadros
shots.append(shot(8, [{"tipo": "personaje", "x": .5, "y": .52, "s": .8 if V else .62, "paso": 2, "poses": [
    {"ojos": "sorpresa", "boca": 1, "rot": -4}, {"ojos": "enojo", "rot": 3, "s": .97},
    {"ojos": "feliz", "rot": -6, "dy": .01}, {"ojos": "feliz", "rot": -6, "dy": .01}]}], fondo="rojo"))
# A7 259-283: macro del plumón sobre el dibujo (sustituto generado del plano filmado)
shots.append(shot(24, [TR("red", previos=99, s=1.5, x=.42, y=.86, grosor=.013, desenfoque=.004, punta=False),
                       {"tipo": "plumon", "x": .5, "y": .76}], luz={"fuerza": .5, "u0": .1, "ang": -60}, color="#8d9c9a"))
# A8 283-306, A9 306-330, A10 330-362: tres diagramas completos con su etiqueta chica
shots.append(shot(23, [TR("aurea", previos=99, s=.6, grosor=.016), E("PROPORCIÓN ÁUREA", .615, .5, 3)], luz={"u0": .42}, **LZ(1.1)))
shots.append(shot(24, [TR("rueda", previos=99, s=.88, grosor=.016), E("DATOS", .47, .478, 3), E("+ PRÁCTICA", .47, .522, 9)],
                  luz={"u0": .40, "ang": 30}, **LZ(1.25)))
shots.append(shot(32, [TR("robot", previos=99, s=.66, y=.5, grosor=.016), E("PRO-", .105, .5, 0), E("CESO", .865, .5, 0)],
                  luz={"u0": .44, "ang": 55}))
# A11 362-438: tabla 3x3; se cierra la esquina (0-33) y cada celda recibe su palabra
celdas = [["O SEA", 9], ["SE", 12], ["LLAMA", 15], ["LITERAL", 16], ["INGENIERÍA", 28], ["DE", 33], ["PROMPTS", 40], ["Y", 55],
          ["PUNTO.", 63]]
tab = dict(s=.6, ar=1.72, grosor=.016)
shots.append(shot(76, [TR("tabla", previos=6, tiempos=[[0, 14], [14, 33]], **tab)] +
                  [E(t, .5 + (n % 3 - 1) * .24, .5 + (n // 3 - 1) * .2, f, size=.038) for n, (t, f) in enumerate(celdas)],
                  luz={"u0": .46, "ang": 48}, **LZ(1.06)))
# A12 438-449: la misma tabla en tiza blanca sobre negro, sube de brillo en 5 pasos
shots.append(shot(11, [TR("tabla", previos=99, tiza=True, **tab)], fondo="negro", grano=.25, **LZ(1.06)))

# ================================================================ B (755-851)
# entra enorme desde arriba (3 pasos), un cuadro en negativo, se asienta, parpadea, guiña y entra el título por palabras
def P(**k): return k
man0 = [[-.95, .0, -15], [.95, .0, 15]]
manb = [[-.62, .45, 75], [.62, .45, -75]]
poses = [P(s=2.7, dy=-.42, manos=man0), P(s=2.3, dy=-.36, manos=man0), P(s=1.9, dy=-.25, manos=man0),
         P(s=1.5, dy=-.1, manos=[[-.9, .12, -20], [.9, .12, 20]]), P(s=1.25, dy=-.03, manos=[[-.8, .3, 40], [.8, .3, -40]]),
         P(s=1.08, manos=manb), P(s=1.0, manos=manb), P(s=.97, manos=manb),
         P(s=.95, ojos="linea", manos=[[-.6, .2, 0], [.6, .2, 0]]), P(s=.95, ojos="linea", manos=[[-.6, .28, 10], [.6, .2, 0]]),
         P(s=.95, ojos="linea", manos=manb), P(s=1.0, manos=manb), P(s=1.0, manos=manb),
         P(s=1.05, rot=14, ojos="guino", manos=[[-.75, .1, -20], [.7, .38, -30]]),
         P(s=1.08, rot=16, ojos="guino", manos=[[-.75, .1, -20], [.78, .40, -30]]),
         P(s=1.08, rot=15, ojos="guino", manos=[[-.75, .12, -20], [.76, .42, -30]]),
         P(s=1.04, rot=8, ojos="guino", manos=[[-.7, .3, 20], [.7, .4, -40]]),
         P(s=1.0, manos=manb), P(s=1.0, manos=manb), P(s=1.0, manos=manb), P(s=1.0, manos=manb), P(s=1.0, manos=manb),
         P(s=1.0, manos=manb), P(s=.98, manos=manb), P(s=.98, manos=manb),
         P(s=.9, rot=-18, dy=.03, ojos="sorpresa", manos=[[-.8, .25, 30], [.8, .25, -30]]),
         P(s=.9, rot=-22, dy=.03, ojos="sorpresa", manos=[[-.8, .3, 30], [.8, .2, -30]]),
         P(s=.72, dy=.07, manos=[[-.7, .2, 0], [.75, -.05, 0]]), P(s=.84, rot=20, dy=.06, ojos="sorpresa", manos=[[-.8, .3, 40], [.8, .0, 0]])]
titulo = [] if AILAB else [
    {"tipo": "etiqueta", "t": "EL APRENDIZ", "muestra": 2, "x": .02, "y": .075, "f0": 52, "f1": 57, "size": .15, "ancho": .96,
     "color": "#1c0608", "font": "ExtraBold", "tracking": -.05},
    {"tipo": "etiqueta", "t": "EL APRENDIZ", "x": .5, "y": .075, "f0": 57, "size": .15, "ancho": .96, "color": "#1c0608",
     "font": "ExtraBold", "tracking": -.05, "entra": 3}]
# el recorte cambia cada 1-3 cuadros (media 1.8): paso de 2 cuadros; se añaden reposos y un segundo parpadeo
poses = poses[:17] + [P(s=1.0, manos=manb)] * 5 + [P(s=1.0, ojos="linea", manos=manb)] * 2 + [P(s=1.0, manos=manb)] * 2 + poses[17:]
shots.append(shot(96, [{"tipo": "personaje", "x": .5, "y": .64 if V else .56, "s": .66 if V else .46, "paso": 2, "poses": poses,
                        "acento": "#ffffff" if AILAB else "#f2a21b"}] + titulo, fondo="rojo", negativo=[2]))   # el título entra en 52 («EL») y 57 (completo)

# ================================================================ C (1126-1171)
if V:                                             # vertical: la frase en dos renglones y el hueco del patrón más alto
    shots.append(shot(45, [{"tipo": "patron", "cols": 8, "rows": 8, "hueco_alto": .15}] +
                      [E(t, .5, y, 0, size=.05, ancho=.86, color="#141414", font="ExtraBold", tracking=-.03)
                       for t, y in (("A VECES ES DEMASIADO", .44), ("PARA UNA SOLA PERSONA", .56))], fondo="blanco", grano=.3))
else:
  shots.append(shot(45, [{"tipo": "patron", "cols": 8, "rows": 8},
                       E("A VECES ES DEMASIADO PARA UNA SOLA PERSONA", .5, .5, 0, size=.05, ancho=.9, color="#141414",
                         font="ExtraBold", tracking=-.03)], fondo="blanco", grano=.3))

# ================================================================ D (539-626)
# dos rótulos de marcador a la derecha; a la izquierda, palabras sobre tiras de papel que se quitan (36-45) y se cambian (48, 61)
shots.append(shot(87, [
    {"tipo": "sombra_mano", "f0": 0, "x": .38, "y": .75, "s": .7, "op": .3, "blur": .05},
    M("LA IA", .745, .375, 0, ancho=.27, pasos_in=0), M("REGLAS", .755, .615, 0, ancho=.40, pasos_in=0),
    {"tipo": "cinta", "t": "BUENA", "x": .41, "y": .375, "f0": -9, "f1": 40, "size": .2, "ancho": .27},
    {"tipo": "cinta", "t": "ROMPE", "x": .27, "y": .615, "f0": -9, "f1": 43, "size": .2, "ancho": .42},
    {"tipo": "cinta", "t": "MALA", "x": .43, "y": .375, "f0": 46, "size": .2, "ancho": .2, "color": ROJO, "papel": "#b3a3a3"},
    {"tipo": "cinta", "t": "NO CONOCE LAS", "x": .34, "y": .60, "f0": 59, "size": .2, "ancho": .2, "color": ROJO,
     "papel": "#b3a3a3"}], luz={"fuerza": .3, "nivel": .9, "arruga": .11, "u0": .2, "periodo": 60, "deriva": .08}))

# ================================================================ E (libre)
shots.append(shot(45, [
    M("fácil", .5, .40, 0, ancho=1.02, font="mano", ca=.008, pasos_in=2),
    TR("poli", 8, 22, pts=[[[-.72, .22], [-.2, .2], [.1, .23]]], s=1.0, grosor=.035, color=NEGRO, op=.97)],
    luz={"u0": .5, "fuerza": .3}))

edl = {"w": DIM[0], "h": DIM[1], "fps": 30,
       "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0},
       "shots": shots, "captions": []}
out = ("edl_ailab" if AILAB else "edl") + DIM[2] + ".json"
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), out), "w"), ensure_ascii=False, indent=1)
print(out, "cuadros:", sum(s["dur"] for s in shots))
