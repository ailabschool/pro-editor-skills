#!/usr/bin/env python3
"""«Un parpadeo»: portal en el iris con un ojo filmado en macro. Escribe los EDL de los dos formatos.

    python3 build_edl.py                    # edl.json (16:9) y edl_ailab.json
    python3 build_edl.py --formato 9:16     # edl_916.json y edl_ailab_916.json

La pupila es la ventana. Primera zambullida: todo lo que has visto, en ráfaga, y todo rima con el iris (anillos, chispas,
rayos). El ojo parpadea de verdad. Segunda zambullida: una sola cosa, la salida de un túnel. La luz es el párpado que se abre y
el último cuadro es el primero: se repite sin corte. Radios y cadencia medidos en el reel (references/DfSJ2P5hE-3/analisis.md)."""
import argparse, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
F = 1 / 24.0

# ---- la toma del ojo: centro de la pupila medido en el clip [segundo, x, y]
PUPILA = [[round(c * F, 3), x, y] for c, x, y in (
    (0, .499, .474), (27, .498, .474), (36, .496, .481), (42, .492, .486), (48, .491, .484), (57, .492, .485), (60, .479, .483), (66, .477, .480),
    (69, .489, .476), (76, .488, .475), (81, .488, .474), (90, .492, .476), (96, .496, .483), (105, .492, .488), (111, .485, .490), (120, .476, .496))]
# ---- qué cuadro del clip se ve en cada cuadro de la pieza (el parpadeo es el filmado, a su velocidad)
RELOJ = [[f, round(c * F, 3)] for f, c in ((0, 36), (24, 57), (60, 62), (134, 68), (164, 72), (171, 79), (192, 100), (262, 111), (285, 6), (315, 36), (327, 47))]
RELOJ.insert(8, [284.99, round(111 * F, 3)])
VEN, LLENO, DUR = [[25, 166], [194, 256]], [[61, 134], [256, 285]], 315


def radios(r0):
    """Radio de la ventana en lados cortos: respira, empuja +0.0235 por cuadro, corta en 0.77, regresa −0.0195 y frena."""
    R = [[0, r0], [24, r0 * 1.03], [32, r0 * 1.10], [60, .77], [61, .77], [134, .82]]
    R += [[164, r0 * 1.32], [167, r0 * 1.1], [170, r0], [193, r0 * 1.02], [214, r0 * 1.35], [236, .40], [255, .78], [285, r0 * 1.10], [314, r0]]
    return [[f, round(r, 4)] for f, r in R]


# ---- etalonaje: dos tintas sacadas del propio iris (oro y negro) y una plata fría
ORO = {"stops": [[0, "#050302"], [.3, "#4a230a"], [.6, "#c47d22"], [.85, "#f2cf85"], [1, "#fff6e0"]], "mix": .9}
PLATA = {"stops": [[0, "#030405"], [.4, "#3b4146"], [.75, "#a9aeb0"], [1, "#f6f5f1"]], "mix": 1}
VERDE = {"stops": [[0, "#020504"], [.35, "#143f3c"], [.7, "#7dbcae"], [1, "#f1fbf4"]], "mix": .6}


def tn(negro=.04, blanco=.95, gamma=1.2, sat=1.0, **luz):
    return {"negro": negro, "blanco": blanco, "gamma": gamma, "sat": sat, **({"luz": luz} if luz else {})}


def toma(n, seg, cam=None, t=None, vel=1.0):
    return {"gen": "toma", "src": f"src/{n}.mp4", "in": seg, "speed": vel, "cam": cam or {"s": 1.0}, "tono": t or tn()}


def z(t, k):
    c = dict(t["cam"]); m = k
    c["s"] = round(c["s"] * m, 3); c["x"] = round(c.get("x", 0) * m, 3); c["y"] = round(c.get("y", 0) * m, 3)
    return dict(t, cam=c)


def motivo(f, t, *estados):
    """Un motivo de la ráfaga: el clip corre y cada 2 o 3 cuadros cambia de tinta, de signo o de tamaño.
    estado = (cuadros, look, "pos"|"neg", escala)"""
    out = []
    for n, look, var, k in estados:
        out.append([f, dict(z(t, k), desde=f if not out else out[0][0], look=look, var=var)]); f += n
    return out


def pieza(v):
    c = lambda s=1.0, x=0, y=0: {"s": s, "x": x, "y": y}
    # encuadres: el centro de cada motivo cae en la pupila
    gota = toma("gota", .55, c(1.5, .02, -.10) if not v else c(1.0, .06, 0), tn(.10, .92, 1.9, 1, x=.5, y=.5, r=.25, hasta=.95, caida=.85, orilla="#0a0a0a"))
    luces = toma("luces", .1, c(1.3, -.13, 0) if not v else c(1.0, -.42, 0), tn(.03, .8, .95, 1))
    chispa = toma("chispa", 0, c(1.7, -.12, .34) if not v else c(1.5, -.34, .24), tn(.02, .85, .8, 1))
    fuego = toma("fuego", .2, c(1.05), tn(.05, .85, 1.1, 1))
    ola = toma("ola", .3, c(1.1), tn(.10, .95, 1.5, 1))
    gente = toma("gente", .1, c(1.25, 0, -.08) if not v else c(1.1, 0, -.04), tn(.10, .9, 1.7, 1))
    mano = toma("mano", .3, c(1.3, .05, .10) if not v else c(1.0, .55, 0), tn(.02, .55, .8, 1))
    publico = toma("publico", .1, c(1.6, 0, -.24) if not v else c(1.35, 0, -.13), tn(.04, .85, 1.0, 1))
    jinete = toma("jinete", .3, c(1.5, .0, -.02) if not v else c(1.2, .0, .0), tn(.05, .75, 1.3, 1))
    danza = toma("danza", .3, c(1.25, -.08, 0) if not v else c(1.0, -.25, 0), tn(.10, .8, 1.5, 1))
    P, N = "pos", "neg"
    C = [[25, {"gen": "blanco"}], [26, {"gen": "negro"}], [27, {"gen": "blanco"}]]
    # ventana chica: aquí sí van positivo y negativo cada 2 cuadros (ocupa menos de la cuarta parte)
    C += motivo(28, luces, (2, PLATA, P, 1), (2, PLATA, N, 1), (2, ORO, P, 1))
    C += motivo(34, gota, (2, PLATA, P, 1), (2, PLATA, N, 1), (2, PLATA, P, 1.2))
    C += motivo(40, chispa, (2, ORO, P, 1), (2, PLATA, N, 1), (2, ORO, P, 1.25))
    C += motivo(46, publico, (3, ORO, P, 1), (2, PLATA, P, 1.15), (3, ORO, P, 1.3))
    C += motivo(54, luces, (3, ORO, P, 1), (7, PLATA, P, 1))
    # a cuadro completo: cambia de tinta y de tamaño; un negativo por segundo, no más
    C += motivo(61, luces, (2, PLATA, P, 1), (3, ORO, P, 1.25))
    C += motivo(66, fuego, (3, ORO, P, 1), (2, PLATA, P, 1.15), (3, ORO, P, 1.3))
    C += motivo(74, mano, (3, PLATA, P, 1), (2, ORO, P, 1.1), (3, PLATA, P, 1.25))
    C += motivo(82, gente, (3, PLATA, P, 1), (2, PLATA, N, 1), (3, ORO, P, 1.2))
    C += motivo(90, chispa, (3, ORO, P, 1), (2, PLATA, P, 1.2), (3, ORO, P, 1.4))
    C += motivo(98, danza, (3, ORO, P, 1), (2, PLATA, P, 1.1), (4, ORO, P, 1.25))
    C += motivo(107, ola, (3, PLATA, P, 1), (2, ORO, P, 1.1), (3, PLATA, P, 1.25))
    C += motivo(115, publico, (2, ORO, P, 1), (3, ORO, P, 1.25))
    C += motivo(120, jinete, (3, ORO, P, 1), (2, PLATA, P, 1.12), (4, ORO, P, 1.3))
    C += motivo(129, gota, (3, PLATA, P, 1), (4, PLATA, P, 1.15))
    # regreso: dos imágenes que se turnan mientras la ventana se cierra
    for j, f in enumerate(range(136, 160, 6)):
        C += motivo(f, (luces, gota)[j % 2], (2, (ORO, PLATA)[j % 2], P, 1), (2, PLATA, N if j > 1 else P, 1), (2, (ORO, PLATA)[j % 2], P, 1))
    C += motivo(160, chispa, (2, ORO, P, 1), (4, PLATA, P, 1))
    # segunda zambullida: un solo plano, sin cortes
    tun = toma("tunel", 0.0, c(1.24, .0, -.115) if not v else c(1.16, .0, -.075), tn(.03, .92, 1.1, 1), 1.56)
    C += [[194, dict(tun, desde=194, look=VERDE)]]

    r0 = .108 if not v else .192
    ojo = {"src": "src/ojo.mp4", "reloj": RELOJ, "pupila": PUPILA, "r_clip": .096, "r_pantalla": r0, "cx": .495, "cy": .48,
           "tono": tn(.05, 1.0, 1.75, .92, x=.495, y=.48, r=.34 if not v else .5, hasta=1.05 if not v else 1.25, caida=.88, orilla="#1c0c08"),
           "look": {"stops": [[0, "#040202"], [.35, "#5a3018"], [.7, "#a87a4c"], [1, "#7d7166"]], "mix": .3}}
    return {"scene": "ip_portal", "dur": DUR, "look": "none", "ojo": ojo, "radio": radios(r0), "ventana": VEN, "lleno": LLENO,
            "contenido": C, "dentado": .003, "escala_contenido": .5, "r_lleno": .77}


def armar(v, marca=False):
    p = pieza(v)
    if marca:
        NAR = {"stops": [[0, "#050302"], [.3, "#58240b"], [.6, "#e86d1a"], [.86, "#ffbe88"], [1, "#fff2e6"]], "mix": 1}
        for _, it in p["contenido"]:
            if it.get("look") in (ORO, VERDE):
                it["look"] = NAR
        x, tam = (.08, .031) if v else (.055, .054)
        t = lambda txt, y, a, d, col="#ffffff", w="SemiBold": {"type": "title", "text": txt, "x": x, "y": y, "anchor": "l", "size": tam, "weight": w, "color": col,
                                                                 "tracking": -.03, "start": a, "dur": d, "shadow": .3, "over_finish": True}
        y = (.712, .752) if v else (.835, .905)
        p["gfx"] = [t("Todo compite por tu mirada.", y[1], 0, 25), t("Elige", y[0], 172, 30), t("una sola cosa.", y[1], 178, 24, "#ff7a1a", "Bold")]
    return {"w": 1080 if v else 1920, "h": 1920 if v else 1080, "fps": 24,
            "finish": {"vignette": 0, "grain": .035, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [p], "captions": [], "gfx": []}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", default="16:9", choices=["16:9", "9:16"])
    v = ap.parse_args().formato == "9:16"
    for n, marca in (("edl", False), ("edl_ailab", True)):
        n += "_916.json" if v else ".json"
        json.dump(armar(v, marca), open(os.path.join(AQUI, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(n, DUR, "cuadros")
