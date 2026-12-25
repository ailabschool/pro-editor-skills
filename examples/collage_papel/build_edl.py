#!/usr/bin/env python3
"""«Rompí la taza» — ejemplo de montaje-collage-papel. 24 fps, 25 s, dos amigas, una taza de barro y mucho papel.

   python3 build_edl.py                    -> edl.json      (1080×1080, la proporción del reel medido)
   python3 build_edl.py --formato 16:9     -> edl_169.json  (1920×1080, compuesto aparte)
   python3 build_edl.py --formato 9:16     -> edl_916.json  (1080×1920, compuesto aparte)

Las tomas son de un mismo rodaje de Mixkit y no vienen en el repo: python3 ../../kit/material.py .
Coordenadas en fracción del cuadro completo; tamaños de letra, del lado corto. F(16:9, 9:16, 1:1) guarda cada composición.
"""
import argparse, json, os
_a = argparse.ArgumentParser(); _a.add_argument("--formato", choices=["1:1", "16:9", "9:16"], default="1:1")
FMT = _a.parse_args().formato
W, H = {"1:1": (1080, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"1:1": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
def F(h, v, c):
    return {"16:9": h, "9:16": v, "1:1": c}[FMT]

S = "src/"
TORNO, MIRA, MANOS, JUNTAS, BARRO, RISA, JUEGO, PERFIL, SELFI = (S + n + ".mp4" for n in
    ("torno_dos", "ella_mira", "cuatro_manos", "foto_juntas", "barro", "risa", "juego", "perfil", "selfi"))
NEGRO, BLANCO, AMARILLO, ROSA = "#111111", "#ffffff", "#d6cb4c", "#d5527b"
GRANDE, MED, CHICO = .145, F(.076, .080, .076), F(.062, .068, .062)      # medidos en el reel, sobre el lado corto
CY = F(.5, .475, .49)

# tamaños de marco: ancho y alto en fracción del cuadro
BASE = F((.62, .76), (.90, .43), (.90, .72))
ANCHO = F((.72, .62), (.90, .30), (.87, .50))
CUADRO = F((.43, .765), (.80, .45), (.714, .765))
ALTO = F((.245, .775), (.55, .55), (.446, .79))

def T(t, x, y, f0=0, f1=10 ** 5, size=GRANDE, color=BLANCO, font="sans", **kw):
    d = {"tipo": "texto", "t": t, "x": x, "y": y, "f0": f0, "f1": f1, "size": size, "color": color, "font": font}
    if font == "sans" and color == BLANCO:
        d["shadow"] = .045
    return dict(d, **kw)
def M(src, t, wh, x=.5, y=None, **kw):
    d = {"tipo": "marco", "src": src, "in": t, "x": x, "y": CY if y is None else y, "w": wh[0], "h": wh[1]}
    return dict(d, **kw)
shots = []
def plano(dur, *capas, **kw):
    shots.append(dict({"scene": "cp_collage", "dur": dur, "look": "none", "fondo": "papel", "lienzo": max(W, H) / float(min(W, H)), "centro_y": .5, "capas": list(capas)}, **kw))

# 1 · gancho: una foto distinta cada 2 cuadros, el marco se encoge
fotos = [[BARRO, .3], [JUNTAS, 1.0], [MANOS, 2.6], [RISA, .6], [SELFI, 2.0], [BARRO, 2.0], [JUNTAS, 4.2], [TORNO, 2.2], [RISA, 3.6], [MIRA, 2.0], [MANOS, 1.0], [BARRO, 3.0], [BARRO, 3.0]]
plano(26, dict(M(BARRO, 0, BASE, s=[1, .66]), srcs=fotos, cada=2),
      T("rompí", .5, CY, 0, 8), T("LA TAZA", .5, CY, 8, 18, size=F(.205, .17, .17), font="fino", grosor=3), T("que me hizo", .5, CY, 18, 26, size=MED))
# 2 · papel solo
plano(18, T("mi mejor amiga", .5, CY, size=F(.13, .125, .125), color=NEGRO))
# 3 · título a mano sobre video con falla
plano(46, M(JUNTAS, .8, BASE, glitch=True),
      T("¿Y CÓMO", .5, F(.31, .375, .29), size=F(.24, .23, .22), color=NEGRO, font="marcador", grosor=3),
      T("SE LO", F(.40, .36, .40), F(.51, .475, .49), size=F(.20, .19, .18), color=NEGRO, font="marcador", grosor=3),
      T("DIGO?", F(.55, .56, .56), F(.70, .580, .70), size=F(.27, .26, .25), color=NEGRO, font="marcador", grosor=3))
# 4 · ella en el torno: frase chica que se queda; un aro de plumón la señala
plano(40, M(TORNO, .2, ANCHO, y=CY, s=[.94, 1]),
      T("la hizo en su", .5, CY, 0, 16, size=CHICO), T("primera clase", .5, CY, 16, 40, size=CHICO))
# 5 · fieltro: la taza se dibuja, se agrieta y se abre
tz = dict(tipo="taza", x=F(.5, .47, .47), y=F(.52, .475, .50), h=F(.60, .52, .46), dibuja=12)
plano(66, dict(tz, grieta=46, rompe=52),
      T("chueca", F(.205, .5, .17), F(.43, .215, .16), 14, 46, size=F(.085, .095, .075)),
      T("pesada", F(.845, .5, .79), F(.62, .735, .86), 25, 46, size=F(.085, .095, .075)),
      T("y se me cayó", .5, F(.51, .475, .49), 54, 66, size=F(.13, .125, .115)), fondo="fieltro", panel=F([.06, .06, .94, .94], [.045, .075, .955, .885], [.031, .05, .954, .949]))
# 6 · la foto se parte igual que la taza
G = [[0, 0, .49, .49], [.51, 0, 1, .49], [.51, .51, 1, 1], [0, .51, .49, 1]]
plano(34, M(BARRO, .4, CUADRO, push=[1.05, 1.12], hueco=14, celdas=[dict(r=G[0], f0=0, f1=12), dict(r=G[1], f0=0, f1=24), dict(r=G[2], f0=0), dict(r=G[3], f0=12, f1=24), dict(r=G[0], f0=24)]),
      T("en", F(.392, .30, .32), F(.70, .59, .69), 0, 12, size=F(.10, .11, .095), color=NEGRO), T("mil", F(.392, .30, .32), F(.31, .365, .30), 12, 24, size=F(.10, .11, .095), color=NEGRO),
      T("pedazos", F(.608, .70, .68), F(.31, .365, .30), 24, 34, size=F(.088, .092, .080), color=NEGRO))
# 7 · lista que se acumula junto a un marco vertical
LX = F(.535, .5, .535)
def li(t, k, f0):
    return T(t, F(LX, .10 + .045 * k, LX), F(.355 + .105 * k + (.05 if k == 3 else 0), .785 + .038 * k, .33 + .075 * k + (.04 if k == 3 else 0)), f0, size=F(.076, .066, .048), color=NEGRO, anchor="l")
plano(74, M(PERFIL, 0, ALTO, x=F(.36, .5, .27), y=F(.5, .465, .5), speed=.3),
      T("había aguantado", F(.535, .10, .535), F(.225, .125, .22), 3, size=F(.076, .078, .048), color=NEGRO, anchor="l"),
      li("cinco mudanzas", 0, 15), li("dos gatos", 1, 27), li("un temblor", 2, 38), li("y no me aguantó a mí", 3, 52))
# 8 · la foto de las dos: arrancan a la amiga
plano(48, M(JUNTAS, 1.0, BASE, speed=0, arranca={"f0": 14, "x": F([.500, .765], [.500, .765], [.500, .780]), "dur": 8, "en": 20, "sale": [.10, .95], "rot": -13}),
      T("pensé que", F(.335, .30, .26), CY, 0, 16, size=MED), T("se iba\na enojar", F(.335, .275, .26), CY, 16, 48, size=MED))
# 9 · papel que se rasga y deja ver la risa
plano(44, T("y", .5, F(.42, .43, .42), 0, 10, size=GRANDE, color=NEGRO), dict(tipo="rasga", f0=0, f1=34, espera=6, x=.5),
      *F([T("SOLTÓ LA RISA", .5, .80, 26, 44, size=.26, font="fino", grosor=4, sombra_mano=True)],
         [T("SOLTÓ", .5, .715, 26, 44, size=.26, font="fino", grosor=4, sombra_mano=True), T("LA RISA", .5, .825, 26, 44, size=.26, font="fino", grosor=4, sombra_mano=True)],
         [T("SOLTÓ LA RISA", .5, .80, 26, 44, size=.15, font="fino", grosor=4, sombra_mano=True)]), fondo=F(RISA, SELFI, RISA), **{"in": F(.05, 2.4, .05)})
# (la palabra «y» va sobre la hoja, por eso se repite después de rasgarla)
shots[-1]["capas"] = [shots[-1]["capas"][1], shots[-1]["capas"][0]] + shots[-1]["capas"][2:]
# 10 · acercamiento por saltos
plano(10, M(RISA, 2.9, CUADRO)); plano(9, M(RISA, 3.4, ANCHO, zoom=1.25, cx=.42))
# 11 · dos marcos: fuimos juntas
wx = F((.245, .775), (.445, .44), (.402, .712)); xl, xr = F((.372, .628), (.262, .738), (.291, .709))
plano(20, M(JUEGO, .1, wx, x=xl, cy=.35), M(PERFIL, 1.4, wx, x=xr, cy=.3), T("fuimos", xl, CY, 0, 20, size=F(.070, .075, .066)), T("al taller", xr, CY, 6, 20, size=F(.070, .075, .066)))
plano(20, M(JUEGO, 1.7, wx, x=xl, cy=.35), M(SELFI, 1.2, wx, x=xr, cy=.35), T("a hacer", xl, CY, 0, 20, size=F(.070, .075, .066)), T("otra", xr, CY, 6, 20, size=F(.070, .075, .066)))
# 12 · a sangre, letra a mano enorme
plano(44, M(MANOS, .5, (1, 1), y=.5, push=[1.0, 1.04]),
      T("A CUATRO", .5, F(.26, .185, .22), 4, size=F(.27, .27, .25), font="fino", grosor=4), T("MANOS", .5, F(.75, .32, .80), 14, size=F(.30, .33, .30), font="fino", grosor=4))
# 13 · fieltro: la nueva, con café
plano(58, dict(tz, color="#c9787f", esmalte="#f3efe6", cafe=[20, 38], dibuja=9),
      T("quedó", F(.205, .5, .17), F(.43, .165, .16), 9, size=F(.085, .095, .075)),
      T("igual de chueca", F(.815, .5, .69), F(.81, .775, .88), 20, size=F(.066, .080, .062)), fondo="fieltro", panel=F([.06, .06, .94, .94], [.045, .075, .955, .885], [.031, .05, .954, .949]))
# 14 · palabras alrededor del marco y frase apilada ×3
pa = F([(.275, .30, "c"), (.725, .42, "c"), (.275, .60, "c"), (.725, .72, "c")], [(.13, .125, "l"), (.60, .155, "l"), (.13, .800, "l"), (.56, .830, "l")], [(.14, .26, "c"), (.86, .40, "c"), (.14, .58, "c"), (.86, .72, "c")])
pals = [("pero", 0), ("esta", 7), ("no se", 14), ("guarda", 21)]
sz = F(.075, .085, .066)
plano(70, M(SELFI, 0, ALTO, y=F(.5, .465, .5), f1=34), M(JUNTAS, 3.2, BASE, f0=34),
      *[T(t, p[0], p[1], f, 34, size=sz, color=NEGRO, anchor=p[2]) for (t, f), p in zip(pals, pa)],
      dict(tipo="apilado", t="las tazas son para usarse", x=F(.492, .486, .49), y=F(.60, .545, .60), size=F(.072, .072, .062), color=BLANCO, shadow=.05, n=3, cada=4, dx=F(.008, .014, .010), dy=F(.066, .037, .058), f0=36))

edl = {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0}, "shots": shots, "captions": []}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n = sum(s["dur"] for s in shots); print(OUT, n, "cuadros", round(n / 24.0, 1), "s")
