#!/usr/bin/env python3
"""Genera edl.json (reconstrucción completa de De6cEBiI2rx: 392 cuadros, franja 16:9 sobre negro en 1080x1920)
y edl_ailab.json (versión 9:16 a cuadro completo de AI Lab School).

    python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4
    python3 build_edl.py --formato 16:9     ->  edl_169.json y edl_ailab_169.json (1920x1080, a cuadro completo)

Todos los tiempos (cuadro local "f" de cada paso) y los rectángulos (fracción de la franja) están medidos cuadro por
cuadro en el original; ver references/De6cEBiI2rx/analisis.md. El material es de dominio público (CREDITS.md) con un
look de celdas planas hecho por código: no se usa ni se imita la animación del reel."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FRANJA = {"ar": 1080 / 608, "cy": 0.5, "fondo": "#000000"}


def T(stops, niveles=5, **k):
    d = {"stops": stops, "niveles": niveles}
    d.update(k)
    return d


# paletas por código (colores tomados de cada plano del original)
P_MORADO = T([[0, "#140a18"], [.28, "#4a1c44"], [.5, "#7a5aa8"], [.72, "#35c3ea"], [.88, "#f3cba6"], [1, "#fff4e0"]], 6)
P_ARENA = T([[0, "#1c0e08"], [.3, "#6e3a1c"], [.6, "#d9a86a"], [.85, "#f7e3b8"], [1, "#ffffff"]], 5)
P_ACERO = T([[0, "#05070c"], [.4, "#1c2a3c"], [.7, "#3d6aa0"], [1, "#c8d8e8"]], 5)
P_AZUL = T([[0, "#05103a"], [.35, "#1e56c8"], [.7, "#5ab4f5"], [1, "#b8ecff"]], 5, linea="#3a1a8c")
P_CAFE = T([[0, "#1a0c0c"], [.4, "#5a2d28"], [.7, "#7a443c"], [1, "#f0b8a0"]], 5)
P_SOMBRA = T([[0, "#000000"], [.5, "#1c0f1e"], [.8, "#4a3a5e"], [1, "#8a7aa8"]], 5, linea="#000000")
P_ROSA = T([[0, "#2a2c2a"], [.4, "#6e6e6a"], [.7, "#f2c4cc"], [1, "#fff0f0"]], 5)
P_DUO = T([[0, "#141c3c"], [.4, "#2c4a8c"], [.62, "#f08a5a"], [1, "#f8e8a0"]], 4, linea="#f2603a")
P_BAR = T([[0, "#0a0830"], [.5, "#2038e0"], [.8, "#30c8ff"], [1, "#e0f8ff"]], 5, linea="")
P_LILA = T([[0, "#2a0a1e"], [.35, "#c8485a"], [.6, "#f0a0a8"], [.8, "#b8a0e0"], [1, "#fff8e0"]], 6)
P_MIEL = T([[0, "#1a0c08"], [.35, "#6a3a20"], [.65, "#e8c870"], [1, "#fff8d8"]], 5)
P_OCASO = T([[0, "#5a3210"], [.3, "#b8782a"], [.55, "#f0c050"], [.8, "#fff3a8"], [1, "#fffde8"]], 6, linea="")
P_NOCHE = T([[0, "#020a30"], [.4, "#0c3c98"], [.7, "#2c8cf0"], [1, "#90dcff"]], 5, linea="#c040f0")
P_CORAL = T([[0, "#3a0c1c"], [.4, "#e84868"], [.7, "#f8a890"], [1, "#fff0c0"]], 5)


def estrobo(f0, n, base=None, primero_a=True):
    """n cuadros alternando A (paso vacío) y B (base, por defecto {"b": True}) desde f0."""
    base = base or {"b": True}
    out = []
    for j in range(n):
        es_a = (j % 2 == 0) == primero_a
        out.append({"f": f0 + j, **({} if es_a else base)})
    return out


def referencia():
    S = []

    # ---- 1) 0–49: ventana única que salta (vertical der., vertical izq., media sup., media inf., tiras) + estrobo
    S.append({"scene": "rr_revelado", "dur": 50, "franja": FRANJA,
              "a": {"src": "src/joven2.mp4", "in": 0.3, "cam": {"s": [1.5, 1.52], "y": [.17, .17]}, "toon": P_MORADO},
              "b": {"src": "src/mayor.mp4", "in": 0.2, "cam": {"s": [1.45, 1.47], "x": [.03, .03], "y": [.2, .2]}, "toon": P_ARENA,
                    "inset": [.022, .13, .967, 1.0], "grano": .09},
              "pasos": [{"f": 7, "rects": [[.52, .115, .746, .895]]},
                        {"f": 13, "rects": [[.256, .115, .504, .895]], "za": {"s": 1.18, "x": .02}},
                        {"f": 17, "rects": [[.252, .105, .761, .618]], "dx": [.04, 0]},
                        {"f": 23, "rects": [[.243, .487, .752, .979]], "za": {"s": 1.28, "y": .07}},
                        {"f": 28, "za": {"s": 1.28, "y": .07}},
                        {"f": 30, "rects": [[.027, .347, .969, .637]]},
                        {"f": 34, "za": {"s": 1.12}},
                        {"f": 35, "rects": [[.030, .623, .972, .947]], "za": {"s": 1.12}},
                        {"f": 38},
                        {"f": 40, "b": True}] + estrobo(45, 5)})

    # ---- 2) 50–96: plano oscuro con contornos rojos; el mismo plano «encendido» se asoma por ventanas chicas
    neon = {"fondo": "#02030a", "borde": "#ff2a3a", "borde2": "#19c8b8"}
    ban = {"src": "src/banquero.mp4", "in": 0.5, "cam": {"s": [1.0, 1.0]}}
    S.append({"scene": "rr_revelado", "dur": 47, "franja": FRANJA,
              "a": {**ban, "neon": neon},
              "b": {**ban, "toon": P_ACERO, "inset": [.051, .051, .949, .949], "grano": .10},
              "alts": {"destello": {**ban, "toon": P_BAR, "gan": 1.5},
                       "rojo": {**ban, "neon": {**neon, "grosor": 5, "borde2": "#ff2a3a", "mezcla2": 1.0}}},
              "pasos": [{"f": 9, "rects": [[.535, .196, .687, .446]]},
                        {"f": 13, "rects": [[.343, .401, .687, .651]]},
                        {"f": 17, "rects": [[.326, .661, .687, .911]]},
                        {"f": 21, "rects": [[.286, .196, .687, .924]]},
                        {"f": 29, "b": True},
                        {"f": 32, "alt": "destello"},
                        {"f": 34, "b": True},
                        {"f": 36, "alt": "rojo"},
                        {"f": 37, "b": True}]})

    # ---- 3) 97–144: ACUMULA. Una ventana que suma bloques cada 3 cuadros hasta cubrir; B queda al 97 %
    c0 = [.326, .628, .683, .987]; c1 = [.326, .02, .683, .987]; c2 = [.683, .02, .984, .52]
    c3 = [.326, .016, .984, .987]; c4 = [.017, .45, .326, .987]
    S.append({"scene": "rr_revelado", "dur": 48, "franja": FRANJA,
              "a": {"src": "src/mujer.mp4", "in": 0.2, "cam": {"s": [1.7, 1.72], "y": [.28, .28]}, "toon": P_AZUL},
              "b": {"src": "src/joven.mp4", "in": 0.3, "cam": {"s": [1.6, 1.66], "y": [.08, .08]}, "toon": P_CAFE,
                    "inset": [.016, .018, .984, .987], "grano": .09},
              "pasos": [{"f": 8, "rects": [c0]}, {"f": 14, "rects": [c1]}, {"f": 17, "rects": [c1, c2]},
                        {"f": 20, "rects": [c3]}, {"f": 23, "rects": [c3, c4]}, {"f": 26, "b": True}]})

    # ---- 4) 145–195: plano en sombra que se enciende; tira, cuadritos 2x2, apagón, estrobo de 12 con falla digital
    g = 2.3
    S.append({"scene": "rr_revelado", "dur": 51, "franja": FRANJA,
              "a": {"src": "src/camisa.mp4", "in": 0.2, "cam": {"s": [1.25, 1.27], "x": [.12, .12], "y": [.14, .14]}, "toon": P_SOMBRA},
              "b": {"src": "src/escribe.mp4", "in": 0.4, "cam": {"s": [1.2, 1.24]}, "toon": P_ROSA, "grano": .10},
              "pasos": [{"f": 9, "rects": [{"r": [.045, .107, .908, .431], "de": [.1, .14, .9, .44]}], "dx": [.012, 0]},
                        {"f": 17, "rects": [[.305, .37, .51, .68]], "gan": 1.25},
                        {"f": 19, "rects": [[.51, .37, .72, .68]], "gan": 1.3},
                        {"f": 23, "rects": [[.51, .07, .72, .38]], "gan": 1.5},
                        {"f": 24, "rects": [[.30, .07, .51, .38]], "gan": 1.7},
                        {"f": 26, "rects": [[.30, .07, .77, .72]], "gan": 1.8},
                        {"f": 27, "gan": 2.0}, {"f": 30, "gan": g},
                        {"f": 33, "b": True}]
                       + [dict(p, gan=g) for p in estrobo(39, 8)]
                       + [dict(p, gan=g, glitch=True) for p in estrobo(47, 4)]})

    # ---- 5) 196–229: luna (por código). Columna que aparece, se apaga, vuelve más alta; media pantalla; casi completo
    S.append({"scene": "rr_revelado", "dur": 34, "franja": FRANJA,
              "a": {"gen": "luna"}, "b": {"gen": "noche", "grano": .12},
              "pasos": [{"f": 2, "rects": [[.40, .349, .593, .967]]}, {"f": 4},
                        {"f": 6, "rects": [[.40, .026, .593, .184]]}, {"f": 8},
                        {"f": 9, "rects": [[.40, .026, .593, .957]]}, {"f": 14},
                        {"f": 18, "rects": [[.50, .051, .949, .949]]},
                        {"f": 23, "b": True}, {"f": 30}]})

    # ---- 6) 230–243: ventana 4:3 sobre gris #222 (dos planos por corte) + inserto de 1 cuadro
    caja = {"ar": 4 / 3, "fondo": "#222222", "x": .5}
    S.append({"scene": "rr_revelado", "dur": 6, "franja": FRANJA,
              "a": {"src": "src/mayor.mp4", "in": 1.6, "cam": {"s": [1.2, 1.2]}, "toon": P_DUO, "caja": caja, "grano": .08}})
    S.append({"scene": "rr_revelado", "dur": 7, "franja": FRANJA,
              "a": {"src": "src/joven2.mp4", "in": 1.8, "cam": {"s": [1.5, 1.5], "y": [.03, .03]}, "toon": P_DUO, "caja": caja, "grano": .08}})
    S.append({"scene": "rr_revelado", "dur": 1, "franja": FRANJA,
              "a": {"src": "src/radar.mp4", "in": 0.5, "cam": {"s": [1.0, 1.0]}, "toon": P_BAR}})

    # ---- 7) 244–292: primer plano con HUD; retrato chico, se alarga, salta al centro, crece en L, apagón, 84 %, estrobo
    u0 = [.185, .17, .665, .57]
    S.append({"scene": "rr_revelado", "dur": 49, "franja": FRANJA,
              "a": {"src": "src/mujer.mp4", "in": 1.4, "cam": {"s": [1.9, 1.93], "x": [.0, .0], "y": [.3, .3]}, "toon": P_LILA,
                    "hud": {"box": [0, .03, .37, .97], "color": "#ff3b4a", "alpha": .42, "turquesa": [9, 23, 35, 48]}},
              "b": {"src": "src/banquero.mp4", "in": 4.0, "cam": {"s": [1.35, 1.38], "x": [-.06, -.06]}, "toon": P_MIEL,
                    "inset": [.081, .082, .919, .918], "grano": .10},
              "pasos": [{"f": 3, "rects": [{"r": [.72, .20, .93, .57], "de": [.42, .05, .72, .58]}]},
                        {"f": 7, "rects": [{"r": [.72, .20, .93, .92], "de": [.42, .0, .72, 1.0]}]},
                        {"f": 10, "rects": [{"r": [.41, .17, .665, .57], "de": [.46, .1, .68, .445]}]},
                        {"f": 14, "rects": [{"r": u0, "de": [.33, .1, .74, .445]}]},
                        {"f": 18, "rects": [{"r": u0, "de": [.33, .1, .74, .445]}, {"r": [.43, .57, .675, .92], "de": [.54, .445, .75, .745]}]},
                        {"f": 19, "rects": [{"r": u0, "de": [.33, .1, .74, .445]}, {"r": [.185, .57, .43, .92], "de": [.33, .445, .54, .745]}]},
                        {"f": 22, "rects": [{"r": [.185, .17, .665, .92], "de": [.33, .1, .74, .745]}]},
                        {"f": 26},
                        {"f": 30, "b": True}] + estrobo(34, 5) + [{"f": 39, "b": True}, {"f": 41}]})

    # ---- 8) 293–344: CAJAS. El mismo plano lavado y con grano en cajitas que parpadean, se multiplican y cierran en tira
    top = [[0, .355, .133, .461], [.144, .336, .278, .43], [.357, .354, .487, .449], [.581, .336, .709, .431], [.837, .336, .961, .421],
           [.276, .474, .333, .531], [.513, .434, .57, .495], [.785, .428, .837, .474], [.933, .419, 1, .507]]
    bot = [[0, .46, .274, .645], [.243, .474, .415, .664], [.496, .5, .67, .666], [.756, .513, .933, .696]]
    tira = [[.014, .336, .985, .724]]
    can = {"src": "src/canon.mp4", "in": 0.3, "cam": {"s": [1.0, 1.03]}}
    S.append({"scene": "rr_revelado", "dur": 52, "franja": FRANJA,
              "a": {**can, "toon": P_OCASO},
              "b": {**can, "toon": P_OCASO, "lavado": {"sat": .2, "sube": 78, "gan": .72}, "inset": [0, 0, 1, 1], "grano": .30},
              "pasos": [{"f": 3, "rects": top}, {"f": 4}, {"f": 5, "rects": top}, {"f": 6}, {"f": 7, "rects": top}, {"f": 9},
                        {"f": 14, "rects": top}, {"f": 19, "rects": top + bot[:1]}, {"f": 22, "rects": top + bot[:2]},
                        {"f": 25, "rects": top + bot[:3]}, {"f": 28, "rects": top + bot},
                        {"f": 31, "rects": tira}, {"f": 33}, {"f": 34, "rects": tira}, {"f": 35}, {"f": 36, "rects": tira},
                        {"f": 38}, {"f": 44, "rects": tira}]})

    # ---- 9) 345–391: TIRAS reencuadradas que suben y bajan, luego recuadro GIRADO 33.5° que crece y parpadea
    de_t = lambda v: [.1, v, .9, v + .39]
    rot = lambda c: [{"c": c, "w": .55, "h": .86, "rz": 33.5, "de": [.18, 0, .82, 1]}]
    z1, z2 = {"s": 1.35, "x": -.06, "y": .1}, {"s": 1.6, "x": -.1, "y": .16}
    S.append({"scene": "rr_revelado", "dur": 47, "franja": FRANJA,
              "a": {"src": "src/tierra.mp4", "in": 0.0, "speed": .9, "cam": {"s": [1.05, 1.12], "x": [.03, -.03]}, "toon": P_NOCHE},
              "b": {"src": "src/cohete.mp4", "in": 0.0, "speed": .9, "cam": {"s": [1.0, 1.05]}, "toon": P_CORAL, "grano": .10},
              "pasos": [{"f": 4, "rects": [{"r": [.355, .35, .925, .63], "de": de_t(.2)}]},
                        {"f": 8, "rects": [{"r": [.34, .60, .91, .87], "de": de_t(.42)}], "dx": [.05, 0], "za": z1},
                        {"f": 13, "rects": [{"r": [.125, .25, .70, .53], "de": de_t(.1)}], "za": z2},
                        {"f": 17, "rects": [{"r": [.15, .44, .72, .72], "de": de_t(.3)}], "za": z2},
                        {"f": 21, "rects": rot([.805, .82]), "za": z2},
                        {"f": 25, "rects": rot([.605, .60]), "za": z2},
                        {"f": 28, "za": z2},
                        {"f": 34, "rects": rot([.655, .62]), "za": z2}, {"f": 36, "za": z2},
                        {"f": 38, "rects": rot([.605, .60]), "za": z2}, {"f": 40, "za": z2},
                        {"f": 41, "rects": rot([.605, .60]), "za": z2}, {"f": 42, "za": z2},
                        {"f": 43, "rects": rot([.605, .60]), "za": z2}, {"f": 44, "za": z2},
                        {"f": 45, "rects": rot([.605, .60]), "za": z2}, {"f": 46, "za": z2}]})

    return {"w": 1080, "h": 1920, "fps": 24,
            "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": S, "captions": [], "gfx": []}


def ailab():
    """Versión AI Lab School: 9:16 a cuadro completo, naranja #ff7a1a / negro / blanco, Montserrat.
    Título solo en el gancho; sin zooms repetidos (cada plano un solo movimiento lento); CTA de comentar y seguir."""
    NAR = T([[0, "#050505"], [.4, "#3a1a06"], [.7, "#ff7a1a"], [1, "#fff3e6"]], 5, linea="#000000")
    BN = T([[0, "#050505"], [.45, "#3a3a3a"], [.75, "#bdbdbd"], [1, "#ffffff"]], 5, linea="#000000")
    OSC = {"fondo": "#050505", "borde": "#ff7a1a", "borde2": "#ffffff", "alto": "#2a2a2a", "mezcla2": .9}
    cam = lambda a, b, **k: {"s": [a, b], **k}
    S = []
    # gancho (0–2.6 s): contorno naranja sobre negro -> el mismo plano encendido por ventanas; título solo aquí
    ban = {"src": "src/banquero.mp4", "in": 0.5, "cam": cam(1.0, 1.03)}
    S.append({"scene": "rr_revelado", "dur": 62, "a": {**ban, "neon": OSC},
              "b": {**ban, "toon": NAR, "inset": [.04, .04, .96, .96], "grano": .08},
              "pasos": [{"f": 12, "rects": [[.52, .30, .92, .46]]}, {"f": 16, "rects": [[.10, .42, .62, .58]]},
                        {"f": 20, "rects": [[.10, .60, .62, .76]]}, {"f": 24, "rects": [[.10, .24, .92, .78]]},
                        {"f": 32, "b": True}] + estrobo(44, 4) + [{"f": 48, "b": True}],
              "gfx": [{"type": "title", "text": "LA IA NO TE", "x": .5, "y": .80, "size": .05, "weight": "Black", "start": 0, "dur": 62, "over_finish": True},
                      {"type": "title", "text": "REEMPLAZA", "x": .5, "y": .855, "size": .062, "weight": "Black", "color": "#ff7a1a", "start": 6, "dur": 56, "over_finish": True}]})
    # acumula
    S.append({"scene": "rr_revelado", "dur": 48,
              "a": {"src": "src/mujer.mp4", "in": 0.2, "cam": cam(1.25, 1.28), "toon": BN},
              "b": {"src": "src/joven.mp4", "in": 0.3, "cam": cam(1.2, 1.24), "toon": NAR, "inset": [.02, .012, .98, .988], "grano": .08},
              "pasos": {"auto": "acumula", "inicio": 8, "cuadros": 26, "paso": 3, "estrobo": 4, "semilla": 4}})
    # cajas que se multiplican (mismo plano, lavado)
    can = {"src": "src/canon.mp4", "in": 0.3, "cam": cam(1.0, 1.03)}
    S.append({"scene": "rr_revelado", "dur": 52, "a": {**can, "toon": NAR},
              "b": {**can, "toon": BN, "lavado": {"sat": 0, "sube": 60, "gan": .8}, "inset": [0, 0, 1, 1], "grano": .25},
              "pasos": {"auto": "cajas", "inicio": 3, "cuadros": 40, "paso": 3, "estrobo": 4, "semilla": 2}})
    # tiras + recuadro girado
    S.append({"scene": "rr_revelado", "dur": 47,
              "a": {"src": "src/tierra.mp4", "speed": .9, "cam": cam(1.05, 1.1), "toon": BN},
              "b": {"src": "src/cohete.mp4", "speed": .9, "cam": cam(1.0, 1.04), "toon": NAR, "grano": .08},
              "pasos": {"auto": "tiras", "inicio": 4, "cuadros": 34, "paso": 4, "estrobo": 6, "semilla": 3}})
    # cierre: tarjeta negra con CTA (entra por la transición rr_rectangulos)
    S.append({"src": "black", "color": "#050505", "dur": 60, "clean": True,
              "tin": {"type": "rr_rectangulos", "frames": 16, "patron": "acumula", "paso": 3, "estrobo": 4, "grano": 0, "inset": [0, 0, 1, 1]},
              "gfx": [{"type": "title", "text": "COMENTA «IA»", "x": .5, "y": .46, "size": .05, "weight": "Black", "color": "#ff7a1a", "start": 16, "dur": 44},
                      {"type": "title", "text": "y sigue a AI Lab School", "x": .5, "y": .52, "size": .026, "weight": "SemiBold", "start": 16, "dur": 44}]})
    return {"w": 1080, "h": 1920, "fps": 24,
            "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": S, "captions": [], "gfx": []}


def a_169(e, ailab_=False):
    """16:9 (1920x1080). La franja 16:9 de la referencia llena el cuadro (el plugin la ajusta sola), así que pasos y
    rectángulos no cambian. En la versión de marca los títulos (tamaño = fracción del alto) suben ×1.6 para medir lo
    mismo respecto al lado corto, y sus renglones se separan en consecuencia."""
    e["w"], e["h"] = 1920, 1080
    if ailab_:
        y169 = {"LA IA NO TE": .775, "REEMPLAZA": .885, "COMENTA «IA»": .455, "y sigue a AI Lab School": .56}
        for s in e["shots"]:
            for g in s.get("gfx", []):
                if g.get("type") == "title":
                    g["size"] = round(g["size"] * 1.6, 4)
                    g["y"] = y169.get(g["text"], g["y"])
    return e


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", default="9:16", choices=["9:16", "16:9"])
    h = ap.parse_args().formato == "16:9"
    for name, fn in (("edl.json", referencia), ("edl_ailab.json", ailab)):
        e = fn()
        if h:
            e, name = a_169(e, fn is ailab), name.replace(".json", "_169.json")
        json.dump(e, open(os.path.join(HERE, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, sum(s["dur"] for s in e["shots"]), "cuadros")
