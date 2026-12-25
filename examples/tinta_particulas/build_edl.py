#!/usr/bin/env python3
"""«De mi abuelo recuerdo el sombrero» — ejemplo de tinta-particulas-tipografia. 18 fps, 25 s, blanco y negro + un rojo.

   python3 build_edl.py                            -> edl.json            (1920×1080)
   python3 build_edl.py --formato 9:16             -> edl_916.json        (1080×1920, compuesto aparte)
   python3 build_edl.py --ailab [--formato 9:16]   -> edl_ailab(.json / _916.json): naranja #ff7a1a, Montserrat y cierre de comentar

Las tomas son de un mismo rodaje de Mixkit y no vienen en el repo: python3 ../../kit/material.py .
Para hacer la tuya cambia TEXTO, las tomas y sus encuadres. Los tiempos (cuadros a 18 fps) y los tamaños de letra están medidos en el
reel de referencia: déjalos.
"""
import json, sys

AILAB = "--ailab" in sys.argv
V = "--formato" in sys.argv and sys.argv[sys.argv.index("--formato") + 1] == "9:16"
W, H = (1080, 1920) if V else (1920, 1080)
def F(h, v):                                   # un valor para 16:9 y otro para 9:16
    return v if V else h

# ------------------------------------------------------------------ lo que cambia de una pieza a otra
TEXTO = dict(
    quien="de mi abuelo", que="RECUERDO EL|SOMBRERO", pierde="la cara|se me fue",
    cada="CADA", noche="noche", la="la", verbo="DIBUJO", eco="y la borro", reja="BORRO",
    color="esta es la tarde|que me queda.", izq="en casa", der="lo cuentan|distinto",
    anillo="recordar es volver a dibujar", vuelta="de tanto|dibujarlo", final="YA SE PARECE|A MÍ")

S = "src/"
ROJO = "#ff7a1a" if AILAB else "#ae1935"        # tiza
FINO = "#b9561c" if AILAB else "#7a2236"        # trazo fino sobre la toma
ACENTO = "#ff7a1a" if AILAB else "#f80007"      # palabra en rejilla
RECORTE = "#e2752f" if AILAB else "#c36c60"     # haz de luz recortado
SB = "ExtraBold" if AILAB else "sans_b"
SA = "Medium" if AILAB else "sans"
KB = .92 if AILAB else 1.0                      # Montserrat es más ancha: se baja un poco

# ------------------------------------------------------------------ piezas que se repiten
PLACA = {"src": S + "vaquero_acomoda.mp4", "in": 4.62}                  # la misma toma cuando él ya salió: de ahí sale el cielo limpio
SIN_PINO = [[0, 0, .20, .74]]
NUBES = dict(placa=PLACA, borra=SIN_PINO, recorte_cielo=[.245, 0, .80, .385], tono_cielo=[.785, .19, .035])                     # pedazo limpio de cielo, se agranda
CIELO = dict(placa=PLACA, borra=SIN_PINO, borra_placa=[[0, 0, .23, .80], [.80, 0, 1, 1], [.55, .40, 1, 1]])
SUELO = F([[-.25, .965], [.10, .950], [.30, .972], [.55, .985], [.80, .975], [1.25, .968]], [[-.25, .955], [.15, .945], [.45, .965], [.70, .972], [1.25, .960]])   # horizonte negro, abajo

# por dónde andan los ojos en cada toma [segundo, x, y], medido con MediaPipe: la cara se queda bajo el sombrero aunque la persona se mueva
OJOS_EL = [[0, .425, .393], [.42, .438, .384], [.63, .440, .373], [.88, .465, .370], [1.08, .487, .372], [1.29, .500, .381], [1.5, .492, .387], [1.75, .465, .389], [1.96, .453, .390], [2.4, .458, .382], [3.05, .456, .381]]
OJOS_ELLA = [[.79, .372, .297], [1.08, .331, .298], [1.25, .311, .303], [1.38, .300, .312], [1.54, .288, .321], [1.67, .281, .322], [1.83, .273, .320], [2.0, .270, .317], [2.13, .269, .312], [2.29, .271, .3125], [2.42, .277, .306], [2.58, .290, .296], [2.75, .307, .286]]

def sombrero(cx, cy, w, grueso, desde=0, alto=1.0):
    """Cuatro brochazos que dibujan un sombrero. (cx, cy): centro del ala; w: su ancho en fracción del cuadro; alto: el de la copa."""
    k = w * W / float(H)
    P = lambda L: [[round(cx + a * w, 4), round(cy + (b * alto if b < -.21 else b) * k, 4)] for a, b in L]
    return [
        {"pts": P([(-.53, -.175), (-.45, -.045), (-.27, .045), (0, .078), (.27, .040), (.44, -.055), (.54, -.20)]), "w": grueso, "start": desde, "frames": 17, "punta": .8, "cerdas": 190},
        {"pts": P([(-.285, .005), (-.278, -.15), (-.245, -.30), (-.175, -.385), (-.085, -.375), (-.015, -.315)]), "w": round(grueso * .96, 4), "start": desde + 4, "frames": 16, "punta": .7},
        {"pts": P([(-.045, -.300), (.05, -.375), (.145, -.392), (.222, -.315), (.262, -.16), (.282, -.015)]), "w": round(grueso * .92, 4), "start": desde + 9, "frames": 14, "punta": .85},
        {"pts": P([(-.215, -.055), (0, -.012), (.225, -.065)]), "w": round(grueso * .40, 4), "start": desde + 14, "frames": 8, "punta": .95, "nucleo": .3}]

ALA = F((.355, .372, .545, .115), (.50, .268, .82, .115))               # dónde y de qué tamaño va el sombrero dibujado
CARA = F((.355, .585), (.50, .388))                                     # ahí caen los ojos, los del abuelo y los de ella

shots = []

# 1 · 0–41 · él, de espaldas y a contraluz, se acomoda el sombrero; de la copa sale la bandada
shots.append({"scene": "tp_enjambre", "dur": 42, **NUBES,
    "toma": {"src": S + "vaquero_acomoda.mp4", "mate": S + "vaquero_acomoda_mate.mp4", "in": .02,
             "enc": F({"w": .84, "ax": .70, "ay": 1.0, "x": .685, "y": 1.03}, {"w": 1.62, "ax": .69, "ay": 1.0, "x": .57, "y": 1.0})},
    "camara": {"s": [1.0, 1.14], "px": F(.56, .5), "py": .95}, "cerros": [{"linea": SUELO, "copas": F(.022, .012), "prof": .6}],
    "enjambre": {"n": F(1900, 1350), "emisor": F([[.66, .33], [.69, .30]], [[.55, .60], [.60, .55]]), "boca": .09, "centro": F([[.45, .27], [.36, .29]], [[.50, .225], [.46, .215]]),
                 "r": F(.26, .28), "cierra": .26, "seed": 3, "previo": 84, "tam": .0056, "desorden": 1.5, "despeja": F([.03, .66, .38, .79, 16], [.05, .445, .75, .515, 16])},
    "trazo": {"start": 8, "frames": 26, "tiembla": 35, "r": F(.185, .20), "grosor": .0058, "color": FINO},
    "textos": [{"text": TEXTO["quien"], "x": F(.052, .085), "y": F(.72, .480), "size": F(.100, .112), "font": SA, "color": "#171417", "alpha": .86, "blur": .0014, "start": 16, "cps": 1.0}]})

# 2 · 42–88 · todo se vuelve arena; cuatro brochazos dibujan el sombrero y la tinta trae la cara
shots.append({"scene": "tp_tinta", "dur": 47, "trazos": sombrero(*ALA, desde=6, alto=F(.74, 1.0)), "arena": {"hacia": CARA, "boca": F(.17, .20)},
    "camara": {"s": [1.0, 1.035], "px": CARA[0], "py": CARA[1]},
    "rostro": {"src": S + "rostro.mp4", "in": .2, "speed": .8, "sigue": OJOS_EL, "enc": {"w": F(.375, .63), "x": CARA[0], "y": CARA[1]},
               "ovalo": F([.357, .80, .150, .455], [.50, .490, .258, .204]), "niveles": [10, 205], "n0": .28, "n1": .55, "det": .45, "sg": F(.08, .075),
               "start": 12, "frames": 20, "desde": [ALA[0], ALA[1] + .03]},
    "textos": [{"text": TEXTO["que"] if not V else TEXTO["que"].replace("|", " "), "x": F(.668, .5), "y": F(.475, .785), "ancla": F("l", "c"), "size": F(.057, .056) * KB, "inter": 1.16, "font": SA, "start": 11, "cps": 1.0, "cursor": True}]})

# 3 · 89–132 · la cara se derrite dentro de él; en 118 y 120, negativo de un cuadro
neg = [None] * 44
neg[29] = neg[31] = "invert_pure"
shots.append({"scene": "tp_disolucion", "dur": 44, "tin": {"type": "tp_liquido", "frames": 4}, "accent": neg,
    "figura": {"src": S + "vaquero_acomoda.mp4", "mate": S + "vaquero_acomoda_mate.mp4", "in": 1.75, "speed": .22,
               "enc": F({"w": 1.72, "ax": .705, "ay": .30, "x": .50, "y": .335}, {"w": 3.0, "ax": .705, "ay": .30, "x": .50, "y": .40})},
    "fondo": dict(PLACA, enc={"w": F(1.3, 3.4), "ax": .5, "ay": .25, "x": .5, "y": .3}),
    "cara": {"src": S + "rostro.mp4", "in": 2.0, "speed": .8, "enc": F({"w": .30, "ax": .503, "ay": .398, "x": .505, "y": .43}, {"w": .72, "ax": .503, "ay": .398, "x": .50, "y": .45}),
             "ovalo": F([.505, .47, .105, .33], [.50, .475, .25, .18]), "dur": 17, "espera": 13},
    "hueco": F([.505, .43, .078, .155], [.50, .445, .20, .098]), "hueco_desde": 21, "hueco_en": 10, "camara": {"s": [1.0, 1.07], "py": .45},
    "textos": [{"text": TEXTO["pierde"], "x": F(.558, .56), "y": F(.455, .462), "ancla": "c", "size": F(.058, .075) * KB, "inter": 1.05, "font": "SemiBold" if AILAB else "sans_m", "start": 4, "frames": 21}]})

# 4 · 133–170 · bloque collage: un elemento nuevo cada 2–8 cuadros, con tomas chicas vivas
def toma(src, t, x, y, ax=.5, ay=.5, z=1.0, start=0, sesgo=3):
    return {"t": "toma", "src": S + src, "in": t, "x": x, "y": y, "w": F(.104, .262), "h": F(.104, .083), "ax": ax, "ay": ay, "z": z, "start": start, "sesgo": sesgo}
gr, mn = F(.1117, .142) * KB, F(.058, .074)
bloque = [
    {"t": "txt", "text": TEXTO["cada"], "font": SB, "size": gr, "x": F(.300, .130), "y": F(.435, .372), "start": 0},
    {"t": "txt", "text": TEXTO["noche"], "font": "pluma", "size": F(.108, .138), "x": F(.505, .545), "y": F(.418, .358), "rot": -3, "start": 0},
    {"t": "txt", "text": TEXTO["la"], "font": "serif", "size": F(.066, .088), "x": F(.452, .300), "y": F(.518, .432), "start": 0},
    {"t": "txt", "text": TEXTO["verbo"], "font": SB, "size": gr, "x": F(.500, .395), "y": F(.553, .455), "start": 0},
    toma("album.mp4", .6, F(.375, .105), F(.545, .478), .62, .40, 1.5, 2),
    {"t": "linea", "de": [.02, F(.40, .30)], "a": [.28, F(.385, .29)], "frames": 7, "start": 2},
    toma("cafe.mp4", .4, F(.338, .165), F(.222, .218), .42, .42, 1.25, 9),
    {"t": "linea", "de": [F(.42, .40), F(.40, .335)], "a": [F(.90, .96), F(.44, .35)], "frames": 9, "start": 9},
    {"t": "txt", "text": TEXTO["eco"], "font": "mano", "size": mn, "x": F(.560, .490), "y": F(.603, .488), "start": 11},
    {"t": "txt", "text": TEXTO["verbo"], "font": SB, "size": gr, "x": F(.500, .395), "y": F(.695, .552), "start": 14},
    toma("camino.mp4", .3, F(.742, .640), F(.466, .218), .68, .62, 1.9, 14),
    toma("sien.mp4", .3, F(.183, .105), F(.352, .578), .55, .40, 1.15, 22),
    {"t": "linea", "de": [.95, F(.80, .66)], "a": [F(.60, .55), F(.77, .645)], "frames": 6, "start": 24},
    {"t": "txt", "text": TEXTO["eco"], "font": "mano", "size": mn, "x": F(.560, .490), "y": F(.745, .585), "start": 28},
    {"t": "linea", "de": [.06, F(.60, .52)], "a": [F(.28, .36), F(.625, .53)], "frames": 5, "start": 31},
    {"t": "txt", "text": TEXTO["verbo"], "font": SB, "size": gr, "x": F(.500, .395), "y": F(.837, .649), "start": 33}]
MARCO = {"s": [1.0, 1.05], "cx": .5, "cy": F(.55, .45), "x": F([.05, 0], [.015, 0])}
shots.append({"scene": "tp_collage", "dur": 38, "items": bloque, "bloque": MARCO, "tinta_out": True, "tinta_color": ROJO, "acento": ACENTO})

# 5 · 171–172 · golpe de color: óleo filmado, dos cuadros; en el primero todavía se ve la sombra del bloque
oleo = [[0, "#1a0a02"], [.35, "#7a3208"], [.66, "#e0661a"], [.9, "#ff9a55"], [1, "#ffe0c4"]] if AILAB else [[0, "#180a10"], [.33, "#6d1020"], [.64, "#c11f2e"], [.88, "#e8604f"], [1, "#f6c3b4"]]
golpe = {"scene": "tp_collage", "dur": 1, "bloque": MARCO, "bloque_dur": 38, "fondo": {"src": S + "oleo.mp4", "in": .1, "enc": {"ax": .4, "ay": .62, "z": F(1.25, 1.1)}}, "fondo_stops": oleo, "fondo_mix": .82}
shots.append({**golpe, "items": bloque, "sigue": 37, "apaga": .62})
shots.append({**golpe, "items": [], "fondo": dict(golpe["fondo"], **{"in": .15})})

# 6 · 173–178 · hojas arrugadas: los intentos (1 + 1 + 2 + 2 cuadros), negro / blanco / negro / negro
ros = dict(src=S + "rostro.mp4", ax=.5, ay=.44, z=1.0)
def hoja(x, y, w, rot, **kw):
    return dict(x=x, y=y, w=w, rot=rot, **kw)
a = [hoja(F(.615, .36), F(.50, .40), F(.40, .56), -3, src=S + "vaquero_acomoda.mp4", **{"in": 2.1}, ax=.70, ay=.32, z=1.9, modo="foto", ar=1.2, margen=.07, seed=4),
     hoja(F(.765, .62), F(.62, .56), F(.48, .66), 4, **ros, **{"in": .4}, tacha=2, tacha_en=[.5, .44], ar=1.08, margen=.10, seed=5)]
reja = {"text": TEXTO["reja"], "x": F(.655, .30), "y": F(.095, .115), "cols": 2, "rows": 5, "size": F(.085, .105), "color": ACENTO, "font": SA}
shots.append({"scene": "tp_papel", "dur": 1, "fondo": "#000000", "hojas": a, "rejilla": reja})
shots.append({"scene": "tp_papel", "dur": 1, "fondo": "#fdf9fc", "hojas": a})
shots.append({"scene": "tp_papel", "dur": 2, "fondo": "#000000", "hojas": [
    hoja(F(.47, .50), F(.50, .45), F(.66, .84), -2, **ros, **{"in": 1.2}, ar=1.12, margen=.08, seed=6),
    hoja(F(.60, .68), F(.70, .60), F(.25, .34), 7, src=S + "camino.mp4", **{"in": .5}, ax=.68, ay=.62, z=2.4, modo="foto", ar=1.15, margen=.08, seed=7)]})
shots.append({"scene": "tp_papel", "dur": 2, "fondo": "#000000", "hojas": [
    hoja(F(.355, .30), F(.46, .34), F(.46, .58), -5, **ros, **{"in": 2.0}, tacha=3, tacha_en=[.48, .42], ar=1.1, margen=.09, seed=8),
    hoja(F(.63, .70), F(.42, .40), F(.42, .54), 4, src=S + "sien.mp4", **{"in": .5}, ax=.55, ay=.42, z=1.25, ar=1.05, margen=.09, seed=9),
    hoja(F(.525, .44), F(.70, .60), F(.44, .58), 1, src=S + "vaquero_saluda.mp4", **{"in": .5}, ax=.68, ay=.34, z=1.9, modo="foto", ar=.92, margen=.07, seed=10),
    hoja(F(.50, .55), F(.40, .46), F(.27, .36), -2, **ros, **{"in": 2.8}, tacha=1, tacha_en=[.5, .42], ar=1.1, margen=.05, seed=11)]})

# 7 · 179–195 · negro: la tiza lo dibuja de un solo trazo (es el borde real del plano 9)
TARDE = {"src": S + "vaquero_saluda.mp4", "in": .50, "enc": F({"w": 1.0, "ax": .5, "ay": .5, "x": .5, "y": .5}, {"w": 1.95, "ax": .67, "ay": 1.0, "x": .52, "y": .97})}
BORDE = {"mate": S + "vaquero_saluda_mate.mp4", "in": .50, "enc": TARDE["enc"], "color": ROJO, "grosor": F(.034, .040)}
shots.append({"scene": "tp_tiza", "dur": 17, "trazo": dict(BORDE, frames=17)})

# 8 · 196–201 · tres tomas de dos cuadros con el mismo trazo encima
for src, t, ax, ay, z in (("ella.mp4", .12, .44, .36, F(1.7, 1.15)), ("broche.mp4", 1.0, .45, .5, F(1.1, 1.0)), ("sien.mp4", .8, .56, .42, F(1.15, 1.0))):
    shots.append({"scene": "tp_tiza", "dur": 2, "toma": {"src": S + src, "in": t, "enc": {"ax": ax, "ay": ay, "z": z}}, "trazo": dict(BORDE, frames=1)})

# 9 · 202–241 · la tarde, a color: el trazo cae justo sobre él y se va
shots.append({"scene": "tp_enjambre", "dur": 40, "modo": "color", "toma": TARDE, **({} if not V else dict(CIELO, borra=[], lejos=.8)),
    "camara": {"s": [1.0, 1.09], "px": F(.66, .5), "py": F(.42, .6)}, "contorno": dict(BORDE, dur=6),
    "enjambre": {"n": F(1500, 1300), "emisor": F([.62, .16], [.52, .42]), "boca": .10, "centro": F([[.40, .20], [.33, .23]], [[.48, .24], [.42, .25]]), "r": F(.25, .27), "cierra": .2, "seed": 9, "previo": 40,
                 "tam": .0040, "color": "#17151a"},
    "etalona": {"stops": [[0, "#08070a"], [.32, "#413c3b"], [.62, "#8c857e"], [.86, "#cbbfae"], [1, "#efe3d0"]], "mix": .46, "gamma": 1.42},
    "textos": [{"text": TEXTO["color"], "x": F(.655, .36), "y": F(.735, .800), "size": F(.074, .088), "font": "serif_i", "color": "#ffffff", "start": 5, "cps": 1.3, "inter": 1.06, "detras": False}]})

# 10 · 242–267 · respiro: la fogata, sin nada encima
FUEGO = {"stops": [[0, "#050406"], [.30, "#2a2022"], [.62, "#8f5a3a"], [.86, "#e8a469"], [1, "#fff0d8"]], "mix": .42, "gamma": 1.05}
shots.append(F({"src": S + "fogata.mp4", "in": .75, "dur": 26, "cam": {"s": [1.0, 1.05], "x": 0, "y": 0}, "look": FUEGO},
               {"scene": "tp_tiza", "dur": 26, "bn": False, "toma": {"src": S + "fogata.mp4", "in": .75, "enc": {"w": 2.18, "ax": .305, "ay": 1.0, "x": .5, "y": .90}},
                "orilla": "negro", "funde": {"arriba": [.215, .33], "abajo": [.10, .22]}, "camara": {"s": [1.0, 1.05], "py": .6}, "look": FUEGO}))

# 11 · 268–297 · la cocina: el haz de luz, recortado en rojo, tiembla detrás de ella
shots.append({"scene": "tp_recorte", "dur": 30, "toma": {"src": S + "cocina.mp4", "in": .10, "enc": F({"w": 1.06, "ax": .5, "ay": .5, "x": .5, "y": .5}, {"ax": .485, "ay": .5, "z": 1.0})}, "mate": S + "cocina_mate.mp4",
    "forma": {"pts": [[[.600, -.04], [.700, -.04], [.300, 1.05], [.060, 1.05]], [[.625, -.04], [.728, -.04], [.310, 1.05], [.050, 1.05]]], "color": RECORTE, "cada": 2,
              "rejas": {"largo": [.5], "ancho": [.22, .47, .74], "grueso": .13, "grueso2": .030}},
    "camara": {"s": [1.0, 1.05]},
    "textos": [{"text": TEXTO["izq"], "x": F(.100, .10), "y": F(.50, .118), "size": F(.060, .082), "font": "serif_g", "color": "#ffffff", "start": 0, "cps": .8},
               {"text": TEXTO["der"], "x": F(.705, .10), "y": F(.50, .183), "size": F(.060, .082), "font": "serif_g", "color": "#ffffff", "start": 7, "cps": 1.2, "inter": 1.04}]})

# 12 · 298–375 · la frase entra recta con los planos anteriores montados encima, se dobla y se cierra en anillo
shots.append({"scene": "tp_texto_curvo", "dur": 78, "text": TEXTO["anillo"], "font": "serif_g", "size": F(.40, .33), "y": F([.715, .5], [.56, .455]), "x0": F(.26, .10),
    "minis": [4, 16, 30, 50, 62, 80, 96, 108, 125, 210, 225, 255, 285], "mini": F(.125, .110), "cps": .58, "dobla": [18, 52], "gira_desde": 48, "giro": 13, "onda_desde": 65, "fin": [73, 76], "radio": F(.47, .44)})

# 13 · 376–405 · otra vez él, con la cámara vencida: se va; el anillo de polvo ya era la bandada
shots.append({"scene": "tp_enjambre", "dur": 30, **NUBES, "cielo_flip": True,
    "toma": {"src": S + "vaquero_acomoda.mp4", "mate": S + "vaquero_acomoda_mate.mp4", "in": 2.72,
             "enc": F({"w": .90, "ax": .745, "ay": 1.0, "x": .64, "y": 1.10}, {"w": 1.95, "ax": .745, "ay": 1.0, "x": .55, "y": 1.02})},
    "camara": {"s": [1.20, 1.08], "rz": [-13, -8], "px": .5, "py": .5, "ease": "out"},
    "enjambre": {"n": F(1500, 1200), "emisor": F([.62, .36], [.55, .48]), "boca": .09, "centro": F([[.48, .42], [.38, .29]], [[.50, .455], [.44, .30]]), "r": F(.37, .37), "cierra": .32, "seed": 12, "previo": 44, "giro": .10, "tam": .0058, "despeja": F([.04, .60, .34, .90, 7], [.05, .56, .60, .75, 7])},
    "trazo": {"start": 3, "frames": 20, "tiembla": 24, "r": F(.15, .17), "grosor": .0058, "color": FINO},
    "textos": [{"text": TEXTO["vuelta"], "x": F(.07, .09), "y": F(.76, .67), "size": F(.112, .128), "font": SA, "color": "#141114", "alpha": .90, "rot": -10, "pers": .16, "start": 7, "cps": 1.35, "inter": 1.0, "detras": False}]})

# 14 · 406–449 · los mismos brochazos, otra cara
shots.append({"scene": "tp_tinta", "dur": 44, "seed": 0, "arena": {"hacia": CARA, "boca": F(.17, .20)}, "camara": {"s": [1.0, 1.035], "px": CARA[0], "py": CARA[1]}, "trazos": sombrero(*ALA, desde=4, alto=F(.74, 1.0)),
    "rostro": {"src": S + "ella.mp4", "mate": S + "ella_mate.mp4", "in": 1.55, "speed": .60, "sigue": OJOS_ELLA, "enc": {"w": F(2.12, 3.65), "x": CARA[0], "y": CARA[1]}, "ovalo": F([.357, .90, .185, .47], [.50, .52, .33, .22]), "niveles": [8, 176], "n0": .27, "n1": .52,
               "det": .40, "sg": F(.08, .075), "start": 8, "frames": 18, "desde": [ALA[0], ALA[1] + .03]},
    "textos": [{"text": TEXTO["final"] if not V else TEXTO["final"].replace("|", " "), "x": F(.668, .5), "y": F(.475, .785), "ancla": F("l", "c"), "size": F(.057, .062) * KB, "inter": 1.16, "font": SA, "start": 14, "cps": .9, "cursor": True}]})

if AILAB:                                       # cierre: comentar y seguir, con el mismo bloque
    cta = [{"t": "txt", "text": "COMENTA", "font": "ExtraBold", "size": F(.100, .128), "x": F(.270, .105), "y": F(.40, .36), "start": 0},
           {"t": "txt", "text": "“trazo”", "font": "serif_i", "size": F(.118, .150), "x": F(.585, .115), "y": F(.40, .432), "color": "acento", "start": 4},
           {"t": "txt", "text": "y te mando la guía", "font": "serif_i", "size": F(.056, .080), "x": F(.275, .110), "y": F(.475, .482), "start": 9},
           toma("album.mp4", .6, F(.600, .640), F(.500, .398), .62, .40, 1.5, 9),
           {"t": "txt", "text": "SÍGUENOS", "font": "ExtraBold", "size": F(.100, .128), "x": F(.270, .105), "y": F(.625, .575), "start": 16},
           {"t": "txt", "text": "@ailabschool", "font": "Medium", "size": F(.040, .060), "x": F(.275, .110), "y": F(.690, .612), "start": 22},
           {"t": "linea", "de": [.05, F(.80, .68)], "a": [.50, F(.77, .665)], "frames": 8, "start": 16, "color": "#ff7a1a"}]
    shots.append({"scene": "tp_collage", "dur": 54, "items": cta, "bloque": {"s": [1.0, 1.04]}, "acento": ACENTO})

edl = {"w": W, "h": H, "fps": 18, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots}
out = ("edl_ailab" if AILAB else "edl") + F("", "_916") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n = sum(s["dur"] for s in shots)
print(out, n, "cuadros", round(n / 18.0, 1), "s")
