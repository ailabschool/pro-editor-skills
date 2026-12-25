#!/usr/bin/env python3
"""«Las dos»: revelado por rectángulos con tomas filmadas. Escribe los EDL de los dos formatos.

    python3 build_edl.py                      # edl.json (9:16) y edl_ailab.json
    python3 build_edl.py --formato 16:9       # edl_169.json y edl_ailab_169.json

Una bailarina y una motociclista son dos versiones de la misma persona. En cada pareja las dos comparten encuadre (cara
sobre casco, espalda sobre espalda, manos sobre manos) y la segunda se asoma por ventanas de borde duro colocadas sobre
lo que importa: un ojo, la visera, el puño. Tiempos, duración de cada estado, apagones y tamaños salen de medir el reel
(references/De6cEBiI2rx/analisis.md). El material se baja con `python3 ../../kit/material.py .` (ver CREDITS.md)."""
import argparse, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ etalonaje: una sola intención para todo el material
# Cada look empuja el color del clip hacia una tinta con negros de verdad; "mix" deja vivir el color filmado.
AZUL = {"stops": [[0, "#02040c"], [.3, "#0b2c5a"], [.6, "#3a86c4"], [.85, "#a8dcf0"], [1, "#f2fbff"]], "mix": .5}
AZUL_LLENO = {**AZUL, "mix": .88}                       # el casco magenta llevado a la noche azul
ROSA_VIEJO = {"stops": [[0, "#0c0408"], [.3, "#4a1d31"], [.6, "#a96a77"], [.85, "#dcb9b6"], [1, "#f5ebe5"]], "mix": .62}
VINO = {"stops": [[0, "#1f0a15"], [.3, "#5b2a3e"], [.7, "#d3a0a4"], [1, "#fbeee8"]], "mix": 1}   # las cajas: el mismo cuarto, en negativo
NEON = {"stops": [[0, "#05030a"], [.3, "#3a0c34"], [.58, "#a8325a"], [.85, "#f0a49a"], [1, "#fff0e6"]], "mix": .38}
CORAL = {"stops": [[0, "#0b0405"], [.32, "#5c181b"], [.62, "#c4523d"], [.85, "#e8a07c"], [1, "#fbe3cc"]], "mix": .55}
VIOLA = {"stops": [[0, "#07040f"], [.3, "#352154"], [.6, "#8b74b4"], [.85, "#d9cfe6"], [1, "#f6f1f6"]], "mix": .45}
ROSA = {"stops": [[0, "#0d0408"], [.3, "#5a1c38"], [.6, "#c4687e"], [.85, "#eebfc0"], [1, "#fbeeea"]], "mix": .45}
PERLA = {"stops": [[0, "#07080c"], [.3, "#43383f"], [.6, "#a8948f"], [.85, "#ddd2ca"], [1, "#f6f0e8"]], "mix": .5}
LUNA = {"stops": [[0, "#01030b"], [.4, "#3f6391"], [.8, "#d5e4f2"], [1, "#ffffff"]], "mix": .92}


# ------------------------------------------------------------------ marcas que se borran en la toma: [segundo del clip, x, y]
LOGO = {"w": .105, "h": .052, "g": .008, "rz": 9}
NUCA = {"w": .055, "h": .050, "g": .014}
TAPAS = {
    "casco_azul": {**LOGO, "p": [[-0.05, 0.478, 0.358], [0.08, 0.473, 0.403], [0.2, 0.517, 0.347], [0.33, 0.597, 0.378], [0.45, 0.598, 0.433], [0.58, 0.58, 0.386],
                    [0.7, 0.536, 0.422], [0.83, 0.52, 0.397], [0.95, 0.547, 0.408], [1.08, 0.603, 0.4], [1.2, 0.627, 0.419], [1.33, 0.588, 0.489],
                    [1.45, 0.566, 0.497], [1.58, 0.566, 0.517], [1.7, 0.567, 0.475], [1.83, 0.556, 0.394], [1.95, 0.567, 0.408], [2.08, 0.6, 0.394],
                    [2.2, 0.605, 0.406], [2.33, 0.662, 0.339], [2.45, 0.716, 0.317], [2.58, 0.692, 0.292], [2.7, 0.642, 0.225], [2.83, 0.653, 0.231],
                    [2.83, 0.653, 0.231]]},
    "casco_rosa": {**LOGO, "p": [[-0.03, 0.536, 0.144], [0.1, 0.528, 0.156], [0.22, 0.525, 0.192], [0.35, 0.489, 0.144], [0.47, 0.505, 0.15], [0.6, 0.531, 0.208],
                    [0.72, 0.556, 0.211], [0.85, 0.539, 0.228], [0.97, 0.537, 0.261], [1.1, 0.552, 0.256], [1.22, 0.562, 0.328], [1.35, 0.572, 0.3],
                    [1.47, 0.606, 0.342], [1.6, 0.605, 0.325], [1.72, 0.57, 0.322], [1.85, 0.566, 0.336], [1.97, 0.6, 0.331], [2.1, 0.641, 0.403],
                    [2.22, 0.662, 0.394], [2.35, 0.664, 0.383], [2.47, 0.628, 0.389], [2.6, 0.591, 0.264], [2.72, 0.548, 0.175], [2.85, 0.498, 0.058],
                    [2.89, 0.487, 0]]},
    "ciudad": {**NUCA, "p": [[-0.03, 0.519, 0.442], [0.09, 0.505, 0.444], [0.22, 0.498, 0.444], [0.34, 0.498, 0.419], [0.47, 0.492, 0.4], [0.59, 0.486, 0.419],
                    [0.72, 0.491, 0.458], [0.84, 0.508, 0.458], [0.97, 0.522, 0.408], [1.09, 0.52, 0.364], [1.22, 0.516, 0.364], [1.34, 0.514, 0.372],
                    [1.47, 0.523, 0.381], [1.59, 0.533, 0.389], [1.72, 0.531, 0.403], [1.84, 0.508, 0.417], [1.97, 0.487, 0.411], [2.09, 0.486, 0.417],
                    [2.22, 0.495, 0.447], [2.34, 0.509, 0.458], [2.47, 0.52, 0.439], [2.47, 0.52, 0.439]]},
    "calavera": {**NUCA, "p": [[-0.04, 0.473, 0.303], [0.09, 0.466, 0.344], [0.21, 0.455, 0.358], [0.34, 0.458, 0.322], [0.46, 0.472, 0.294], [0.59, 0.494, 0.297],
                    [0.71, 0.502, 0.292], [0.84, 0.495, 0.267], [0.96, 0.489, 0.247], [1.09, 0.486, 0.272], [1.21, 0.481, 0.3], [1.34, 0.472, 0.297],
                    [1.46, 0.455, 0.283], [1.59, 0.441, 0.3], [1.71, 0.431, 0.331], [1.84, 0.434, 0.331], [1.96, 0.458, 0.331], [2.09, 0.483, 0.35],
                    [2.22, 0.495, 0.397], [2.3, 0.495, 0.406]]},
}


def tono(negro=.04, blanco=.96, gamma=1.0, sat=1.0, luz=None, halo=None):
    """luz = (x, y, radio, color de la orilla, caída); halo = (fuerza, umbral, color)."""
    t = {"negro": negro, "blanco": blanco, "gamma": gamma, "sat": sat}
    if luz:
        t["luz"] = dict(zip(("x", "y", "r", "orilla", "caida"), luz), hasta=1.0)
    if halo:
        t["halo"] = dict(zip(("k", "umbral", "color"), halo))
    return t


def cam(s, x=0.0, y=0.0, empuje=.03):
    """Un solo empuje lento por toma: nunca se queda quieta y nunca se nota."""
    return {"s": [s, round(s * (1 + empuje), 4)], "x": x, "y": y}


def toma(n, desde, vel, camara, tn, look, **k):
    t = {"tapa": [TAPAS[n]]} if n in TAPAS else {}
    return {"src": f"src/{n}.mp4", "in": desde, "speed": vel, "cam": camara, "tono": tn, "look": look, **t, **k}


STD = [.051, .051, .949, .949]          # B «casi completa»: 89.8 % del cuadro, A asoma como marco
G = .10                                 # grano de las ventanas; la toma de abajo va limpia


def P(f, *rects, **k):
    """Un estado: desde el cuadro f se ven estas ventanas (ninguna = apagón)."""
    return {"f": f, **({"rects": [list(r) if isinstance(r, tuple) else r for r in rects]} if rects else {}), **k}


def B(f, **k):
    return {"f": f, "b": True, **k}


def golpe(f, n=5, **k):
    """A/B alternadas a 1 cuadro. Nunca más de 5 cuadros seguidos (ver «Destellos» en el SKILL.md)."""
    return [{"f": f + j, **({"b": True} if j % 2 else {}), **k} for j in range(n)]


def de(r, u):
    """Ventana reencuadrada: en r se ve el recorte u de B."""
    return {"r": list(r), "de": list(u)}


def inst(r, t, u):
    """Ventana a otro instante: en r se ve el recorte u de B, congelada en el segundo t."""
    return {"r": [round(q, 4) for q in r], "t": round(t, 3), "de": list(u)}


GIRO_VIVO = tono(.22, .82, 1.35, .68, (.5, .42, .2, "#1a0812", .97))
GIRO_NOCHE = tono(.28, .64, 1.0, .3)


def escenas_h():
    S = []
    par = lambda dur, a, b, pasos, **k: S.append({"scene": "rr_revelado", "dur": dur, "a": a, "b": b, "pasos": pasos, **k})

    # 1 · «salta» — cara / casco. Un ojo, el otro, los dos, la boca, la tira de la mirada.
    par(52, toma("cara", .95, .62, cam(1.02), tono(.05, .97, 1.25, 1.1, (.46, .52, .36, "#3a2a66", .9)), VIOLA),
        toma("casco_azul", .7, .85, cam(1.12, -.01, -.05), tono(.03, .9, .95, .95, None, (.35, 190, "#3f9dff")), AZUL, inset=STD, grano=G),
        [P(7, (.46, .16, .665, .88)), P(13, (.245, .16, .455, .88), za={"s": 1.12, "x": .01}), P(17, (.245, .10, .665, .60), dx=[.04, 0]),
         P(23, (.235, .56, .655, .975), za={"s": 1.2, "y": .05}), P(28, za={"s": 1.2, "y": .05}), P(30, (.027, .40, .969, .665)), P(34, za={"s": 1.1}),
         P(35, (.03, .665, .972, .925), za={"s": 1.1}), P(38), B(40)] + golpe(47))

    # 2 · «acumula» — espalda / espalda. Primero la calavera roja; luego ella entera; luego la ciudad.
    c0, c1, c2 = (.326, .628, .683, .987), (.326, .02, .683, .987), (.683, .02, .984, .52)
    c3, c4 = (.326, .016, .984, .987), (.017, .45, .326, .987)
    par(48, toma("espalda", .2, .5, cam(1.06, -.03), tono(.04, .97, 1.25, .84, (.5, .4, .3, "#4a0c16", .92)), CORAL),
        toma("ciudad", .3, .95, cam(1.12, 0, -.02), tono(.02, .9, .95, .95, None, (.3, 200, "#5fd0ff")), AZUL, respeta="rojo", inset=[.016, .018, .984, .987], grano=G),
        [P(8, c0), P(14, c1), P(17, c1, c2), P(20, c3), P(23, c3, c4), B(26)])

    # 3 · «L» — manos / guante. Ventana chica reencuadrada que se alarga, salta, se ensancha y dobla en L.
    par(48, toma("manos", .5, .8, cam(1.1, 0, .02), tono(.08, .97, 1.45, 1.05, (.5, .5, .34, "#4a1a34", .9)), ROSA),
        toma("guante", .3, .95, cam(1.28, .1, .0), tono(.01, .82, .9, 1.0, None, (.35, 190, "#ff5a8a")), NEON, inset=[.081, .082, .919, .918], grano=G),
        [P(4, de((.56, .16, .765, .54), (.10, .42, .33, .84))), P(8, de((.56, .16, .765, .92), (.10, .10, .33, .95))),
         P(11, (.30, .20, .54, .60)), P(15, (.13, .20, .54, .60)), P(19, (.13, .20, .54, .60), (.30, .60, .54, .92)),
         P(23, (.13, .20, .54, .918)), P(27), B(30)] + golpe(36) + [P(41)])

    # 4 · «se enciende» — el casco a oscuras gana luz mientras la cara aparece por pedazos.
    g = 1.9
    par(46, toma("casco_rosa", .5, .85, cam(1.12, .05, -.02), tono(.10, 1.0, 1.7, .95), NEON),
        toma("blanca", .75, .8, cam(1.06, 0, 0), tono(.05, .97, 1.35, .95, (.47, .45, .34, "#3a3038", .92)), PERLA, flip=True, inset=STD, grano=G),
        [P(8, de((.045, .107, .908, .431), (.12, .22, .88, .505)), dx=[.012, 0]), P(16, (.385, .56, .55, .85), gan=1.2), P(18, (.55, .56, .715, .85), gan=1.3),
         P(22, (.55, .27, .715, .56), gan=1.4), P(23, (.385, .27, .55, .56), gan=1.55), P(25, (.33, .09, .75, .88), gan=1.65), P(27, gan=1.75), P(30, gan=g), B(33)]
        + golpe(40, 5, gan=g) + [B(45)])

    # 5 · «se prende por ventanas» — la silueta y la misma bailarina, encendida, haciendo el mismo gesto.
    par(50, toma("disco", .1, .85, cam(1.0, .06), tono(.04, .98, 1.1, 1, None, (.55, 200, "#2f6fd8")), LUNA),
        toma("roja", .1, .75, cam(1.06, -.02), tono(.04, .93, 1.0, .85, (.46, .42, .34, "#5a0e18", .9)), CORAL, inset=STD, grano=G),
        [P(9, (.315, .31, .535, .50)), P(13, (.30, .20, .55, .64)), P(17, (.50, .60, .93, .92)), P(21, (.07, .42, .33, .80)), P(25, (.27, .06, .62, .94)),
         B(29), P(32), B(34), P(36), B(37)])

    # 6 · insertos 4:3 sobre gris y uno de un cuadro
    caja = {"ar": 4 / 3, "fondo": "#1c1c1e"}
    S.append({"scene": "rr_revelado", "dur": 6, "a": toma("tablero", .2, 1, cam(1.25, .12, .12, 0), tono(.02, .92, 1, .9), AZUL, caja=caja, grano=.06)})
    S.append({"scene": "rr_revelado", "dur": 7, "a": toma("v_cara", 1.2, .8, cam(1.0, 0, .18, 0), tono(.05, .92, 1.1, 1.0), VIOLA, caja=caja, grano=.06)})
    S.append({"scene": "rr_revelado", "dur": 1, "a": toma("lado", 1.6, 1, cam(1.1), tono(.02, .85, .9, 1), NEON)})

    # 7 · «cajas» — el giro en vivo y, en cajas, otros instantes del mismo giro (cronofotografía). Las de abajo son los
    #     pedazos de la tira: entran por las orillas y se cierran al centro.
    chica = [inst((x, .10, x + .09, .36), t, (.39, .02, .59, .60)) for x, t in ((.03, .15), (.14, .40), (.25, .65), (.66, .90), (.77, 1.15), (.88, 1.40))]
    tira = [inst((.014 + .1944 * j, .43, .2084 + .1944 * j, .90), .15 + .28 * j, (.33, .0, .67, .82)) for j in range(5)]
    par(50, toma("giro", .2, 1, cam(1.05), GIRO_VIVO, ROSA_VIEJO), toma("giro", .2, 1, cam(1.05), GIRO_NOCHE, VINO, negativo=True, inset=[0, 0, 1, 1], grano=.14),
        [P(3, *chica), P(4), P(5, *chica), P(7), P(12, *chica), P(17, *chica, tira[0]), P(20, *chica, tira[0], tira[4]), P(23, *chica, tira[0], tira[4], tira[1]),
         P(26, *chica, tira[0], tira[4], tira[1], tira[3]), P(30, *tira), P(33), P(35, *tira), P(37), P(42, *tira)])

    # 8 · «columna» — el cuerpo de una, el casco de la otra: aparece, se apaga, vuelve.
    par(34, toma("violeta", .9, .9, cam(1.08, .03, .02), tono(.03, .85, 1.1, .95), VIOLA),
        toma("lado", .3, 1.0, cam(1.12, .02, -.02), tono(.02, .86, .92, 1.0, None, (.3, 190, "#ff5a8a")), NEON, inset=STD, grano=.12),
        [P(2, (.33, .34, .53, .96)), P(4), P(6, (.33, .055, .53, .33)), P(8), P(9, (.33, .055, .53, .96)), P(14), P(17, (.53, .051, .949, .949)), B(22), P(30)])

    # 9 · «tiras y giro» — la calle; la mirada en tiras que suben y bajan; el recuadro girado; el golpe.
    rot = lambda x, y: {"c": [x, y], "w": .55, "h": .86, "rz": 33.5, "de": [.16, .06, .80, 1]}
    z1, z2 = {"s": 1.2, "y": .05}, {"s": 1.35, "x": .02, "y": .08}
    par(46, toma("calavera", .2, .95, cam(1.11, .05), tono(.02, .9, .95, .95, None, (.3, 200, "#5fd0ff")), AZUL, respeta="rojo"),
        toma("cara", 1.0, .6, cam(1.02), tono(.05, .97, 1.25, 1.1, (.46, .52, .36, "#3a2a66", .9)), VIOLA, inset=STD, grano=G),
        [P(4, de((.355, .35, .925, .63), (.18, .38, .78, .675))), P(8, de((.34, .60, .91, .87), (.10, .55, .70, .834)), dx=[.05, 0], za=z1),
         P(13, de((.125, .25, .70, .53), (.27, .40, .60, .56)), za=z2), P(17, de((.15, .44, .72, .72), (.24, .70, .66, .906)), za=z2),
         P(21, rot(.805, .82), za=z2), P(25, rot(.605, .60), za=z2), P(28, za=z2)]
        + [dict(p, za=z2, **({"rects": [rot(.605, .60)]} if j % 2 else {})) for j, p in enumerate([{"f": 34 + j} for j in range(5)])]
        + [P(39, rot(.52, .52), za=z2)])

    # 10 · «no son dos» — la mirada de una en la visera de la otra
    par(32, toma("casco_azul", 1.0, .7, cam(1.12, 0, -.05, .05), tono(.03, .9, .95, .95, None, (.35, 190, "#3f9dff")), AZUL),
        toma("blanca", 1.5, .7, cam(1.06), tono(.05, .97, 1.35, .95), PERLA, flip=True, grano=.08),
        [P(5, de((.32, .40, .66, .62), (.33, .36, .75, .63)))])
    return S


def escenas_v():
    """9:16: las mismas diez ideas, compuestas de nuevo. Caras más cerca, ventanas más altas que anchas, tiras de lado a lado."""
    S = []
    par = lambda dur, a, b, pasos, **k: S.append({"scene": "rr_revelado", "dur": dur, "a": a, "b": b, "pasos": pasos, **k})
    STV = [.055, .035, .945, .965]

    # 1 · «salta» — cara / casco
    par(52, toma("v_cara", .2, .8, cam(1.07, 0, .03), tono(.05, .92, 1.2, 1.0, (.5, .42, .75, "#241a4a", .8)), VIOLA),
        toma("casco_rosa", .4, .85, cam(1.04, .25, -.015), tono(.02, .86, 1.0, 1.0, None, (.3, 190, "#ff5a8a")), NEON, inset=STV, grano=G),
        [P(7, (.52, .20, .93, .66)), P(13, (.07, .20, .50, .66), za={"s": 1.1}), P(17, (.07, .16, .93, .50), dx=[.05, 0]), P(23, (.07, .50, .93, .82), za={"s": 1.18, "y": .02}),
         P(28, za={"s": 1.18, "y": .02}), P(30, (0, .30, 1, .47)), P(34, za={"s": 1.1}), P(35, (0, .56, 1, .73), za={"s": 1.1}), P(38), B(40)] + golpe(47))

    # 2 · «acumula» — espalda / espalda
    c0, c1, c2 = (.18, .70, .82, .975), (.18, .025, .82, .975), (.82, .025, .97, .55)
    c3, c4 = (.18, .025, .97, .975), (.03, .45, .18, .975)
    par(48, toma("espalda", .2, .5, cam(1.0, -.18), tono(.04, .97, 1.2, .86, (.5, .4, .5, "#4a0c16", .92)), CORAL),
        toma("ciudad", .3, .95, cam(1.0, -.02), tono(.02, .9, .95, .95, None, (.3, 200, "#5fd0ff")), AZUL, respeta="rojo", inset=[.03, .018, .97, .982], grano=G),
        [P(8, c0), P(14, c1), P(17, c1, c2), P(20, c3), P(23, c3, c4), B(26)])

    # 3 · «L» — mano / guante
    par(48, toma("v_mano", .3, .8, cam(1.0), tono(.08, .97, 1.35, 1.05, (.5, .5, .55, "#4a1a34", .9)), ROSA),
        toma("guante", .3, .95, cam(1.0, .62), tono(.01, .82, .9, 1.0, None, (.35, 190, "#ff5a8a")), NEON, inset=[.081, .05, .919, .95], grano=G),
        [P(4, de((.52, .14, .93, .36), (.30, .45, .71, .67))), P(8, de((.52, .14, .93, .58), (.30, .34, .71, .78))), P(11, (.14, .42, .60, .66)), P(15, (.14, .42, .86, .66)), P(19, (.14, .42, .86, .66), (.42, .66, .86, .90)),
         P(23, (.14, .42, .86, .90)), P(27), B(30)] + golpe(36) + [P(41)])

    # 4 · «se enciende» — casco a oscuras / rostro
    g = 1.9
    par(46, toma("casco_rosa", 1.0, .7, cam(1.04, .22, -.015), tono(.08, .95, 1.5, .8), AZUL_LLENO),
        toma("blanca", .75, .8, cam(1.0, -.10, 0), tono(.05, .97, 1.35, .95, (.5, .42, .6, "#3a3038", .92)), PERLA, flip=True, inset=STV, grano=G),
        [P(8, de((.06, .13, .94, .30), (.08, .33, .92, .492)), dx=[.02, 0]), P(16, (.10, .52, .50, .74), gan=1.2), P(18, (.50, .52, .90, .74), gan=1.3),
         P(22, (.50, .28, .90, .50), gan=1.4), P(23, (.10, .28, .50, .50), gan=1.55), P(25, (.10, .20, .90, .76), gan=1.65), P(27, gan=1.75), P(30, gan=g), B(33), P(41, gan=g),
         B(42), P(43, gan=g)])

    # 5 · «se prende por ventanas» — silueta / la misma, encendida
    par(50, toma("v_disco2", .4, .85, cam(1.0), tono(.04, .98, 1.1, 1, None, (.55, 200, "#2f6fd8")), LUNA),
        toma("roja", .5, .7, {"s": [1.0, 1.03], "x": [.30, .02], "y": 0}, tono(.04, .93, 1.0, .85, (.5, .42, .5, "#5a0e18", .9)), CORAL, inset=STV, grano=G),
        [P(9, (.24, .11, .80, .25)), P(13, (.16, .46, .84, .90)), P(17, (.16, .06, .84, .46)), P(21), P(23, (.16, .06, .84, .90)),
         B(29), P(32), B(34), P(36), B(37)])

    # 6 · insertos: en vertical van a cuadro lleno (la ventana 4:3 dejaría medio cuadro en gris)
    S.append({"scene": "rr_revelado", "dur": 6, "a": toma("tablero", .2, 1, cam(1.45, .46, .19, 0), tono(.02, .92, 1, .9), AZUL, grano=.06)})
    S.append({"scene": "rr_revelado", "dur": 7, "a": toma("v_busto", 1.0, .8, cam(1.3, -.03, .13, 0), tono(.08, .95, 1.3, 1.0), VIOLA, grano=.06)})
    S.append({"scene": "rr_revelado", "dur": 1, "a": toma("lado", 1.6, 1, cam(1.0, .2), tono(.02, .85, .9, 1), NEON)})

    # 7 · «cajas» — el giro y sus instantes, en dos columnas que se cierran en tira
    chica = [inst((x, y, x + .20, y + .155), t, (.24, .02, .76, .53)) for x, y, t in ((.03, .13, .15), (.03, .305, .40), (.03, .48, .65), (.77, .13, .90), (.77, .305, 1.15), (.77, .48, 1.40))]
    tira = [inst((.02 + .32 * j, .53, .34 + .32 * j, .85), .2 + .42 * j, (.08, .0, .92, .84)) for j in range(3)]
    par(50, toma("giro", .2, 1, cam(1.0), GIRO_VIVO, ROSA_VIEJO), toma("giro", .2, 1, cam(1.0), GIRO_NOCHE, VINO, negativo=True, inset=[0, 0, 1, 1], grano=.14),
        [P(3, *chica), P(4), P(5, *chica), P(7), P(12, *chica), P(17, *chica[:2], *chica[3:5], tira[0]), P(21, *chica[:2], *chica[3:5], tira[0], tira[2]), P(26, *tira),
         P(30), P(32, *tira), P(34), P(39, *tira)])

    # 8 · «columna» — el cuerpo de una, el casco de la otra
    par(34, toma("violeta", .9, .9, cam(1.05, .22, .02), tono(.03, .72, .95, 1.0), VIOLA),
        toma("lado", .3, 1.0, cam(1.0, .30, 0), tono(.02, .86, .92, 1.0, None, (.3, 190, "#ff5a8a")), NEON, inset=STV, grano=.12),
        [P(2, (.24, .36, .76, .95)), P(4), P(6, (.24, .05, .76, .34)), P(8), P(9, (.24, .05, .76, .95)), P(14), P(17, (.50, .035, .945, .965)), B(22), P(30)])

    # 9 · «tiras y giro»
    rot = lambda x, y: {"c": [x, y], "w": .90, "h": .50, "rz": 33.5, "de": [.05, .16, .95, .66]}
    z1, z2 = {"s": 1.12, "y": .02}, {"s": 1.22, "y": .03}
    par(46, toma("calavera", .2, .95, cam(1.0, .10), tono(.02, .9, .95, .95, None, (.3, 200, "#5fd0ff")), AZUL, respeta="rojo"),
        toma("v_cara", .9, .8, cam(1.07, 0, .03), tono(.05, .92, 1.2, 1.0, (.5, .42, .75, "#241a4a", .8)), VIOLA, inset=STV, grano=G),
        [P(4, de((.10, .30, 1, .45), (.05, .31, .95, .46))), P(8, de((0, .56, .90, .71), (.05, .60, .95, .75)), dx=[.06, 0], za=z1),
         P(13, de((0, .20, .90, .35), (.05, .33, .95, .48)), za=z2), P(17, de((.10, .44, 1, .59), (.05, .49, .95, .64)), za=z2),
         P(21, rot(.80, .74), za=z2), P(25, rot(.55, .54), za=z2), P(28, za=z2)]
        + [dict(p, za=z2, **({"rects": [rot(.55, .54)]} if j % 2 else {})) for j, p in enumerate([{"f": 34 + j} for j in range(5)])]
        + [P(39, rot(.50, .48), za=z2)])

    # 10 · «no son dos» — la mirada de una en la visera de la otra
    par(32, toma("casco_rosa", 1.5, .6, cam(1.04, .16, -.015, .05), tono(.03, .72, .9, .8, None, (.3, 200, "#3f9dff")), AZUL_LLENO),
        toma("blanca", 1.5, .7, cam(1.0, -.13), tono(.05, .97, 1.35, .95), PERLA, flip=True, grano=.08),
        [P(5, de((.10, .30, .90, .44), (.185, .435, .985, .575)))])
    return S


# ------------------------------------------------------------------ versión de marca (AI Lab School)
PLATA = {"stops": [[0, "#040404"], [.4, "#474441"], [.75, "#b5b0aa"], [1, "#f4f0ea"]], "mix": 1}
NARANJA = {"stops": [[0, "#050302"], [.3, "#58240b"], [.6, "#e86d1a"], [.86, "#ffbe88"], [1, "#fff2e6"]], "mix": 1}


def ailab(v):
    """La misma idea en dos tintas: una en plata, la otra en naranja. Texto solo en el gancho, en la pregunta y en el cierre."""
    T_ = escenas_v() if v else escenas_h()
    S = []
    for i, a, b in ((0, PLATA, NARANJA), (1, PLATA, NARANJA), (4, PLATA, NARANJA), (10, NARANJA, PLATA), (11, NARANJA, PLATA)):   # 5, 6 y 7 son los insertos
        s = T_[i]
        for lado, look in (("a", a), ("b", b)):
            pl = s[lado]
            pl["look"] = look
            pl.pop("respeta", None)
            if "halo" in pl["tono"]:
                pl["tono"]["halo"]["color"] = "#ff8a3c" if look is NARANJA else "#ffffff"
        S.append(s)
    x, tam = (.08, .031) if v else (.055, .054)
    y = (.712, .752) if v else (.835, .905)
    t = lambda txt, y, start, dur, color="#ffffff", weight="SemiBold", size=tam, **k: {
        "type": "title", "text": txt, "x": x, "y": y, "anchor": "l", "size": size, "weight": weight, "color": color, "tracking": -.03,
        "start": start, "dur": dur, "shadow": .25, "over_finish": True, **k}
    S[0]["gfx"] = [t("Hay una versión tuya", y[0], 0, 52), t("que ya trabaja con IA.", y[1], 14, 38, "#ff7a1a", "Bold")]
    S[-1]["gfx"] = [t("¿Cuál maneja hoy?", y[1], 9, 23, weight="Bold")]
    c = lambda txt, y, size, color, weight: {"type": "title", "text": txt, "x": .5, "y": y, "size": size, "weight": weight, "color": color, "tracking": -.03, "start": 12, "dur": 34}
    S.append({"src": "black", "color": "#050505", "dur": 46, "clean": True,
              "tin": {"type": "rr_rectangulos", "frames": 14, "patron": "acumula", "paso": 3, "estrobo": 0, "grano": 0, "inset": [0, 0, 1, 1]},
              "gfx": [c("Comenta «IA»", .47 if v else .46, .036 if v else .075, "#ff7a1a", "Bold"), c("y sigue a AI Lab School", .515 if v else .55, .021 if v else .042, "#f4f0ea", "Medium")]})
    return S


def armar(v, marca=False):
    return {"w": 1080 if v else 1920, "h": 1920 if v else 1080, "fps": 24,
            "finish": {"vignette": 0, "grain": .02, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": ailab(v) if marca else escenas_v() if v else escenas_h(), "captions": [], "gfx": []}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", default="9:16", choices=["9:16", "16:9"])
    v = ap.parse_args().formato == "9:16"
    for n, marca in (("edl", False), ("edl_ailab", True)):
        n += ".json" if v else "_169.json"
        e = armar(v, marca)
        json.dump(e, open(os.path.join(AQUI, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(n, sum(s["dur"] for s in e["shots"]), "cuadros")
