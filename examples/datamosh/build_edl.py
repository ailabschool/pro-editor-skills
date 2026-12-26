"""Genera los EDL del ejemplo «datamosh por macrobloques» (30 fps, 16:9 y 9:16).

  python3 build_edl.py            -> edl.json (16:9) y edl_916.json

Idea propia, sin texto: una cosa redonda al centro que no deja de volverse otra (ojo, girasol, hongo, reloj, luna, túnel…)
y al final regresa al ojo. Un solo plano sin cuadro clave: cada golpe rompe la imagen anterior en lugar de cortarla.
Material: quince tomas filmadas de Mixkit (ver CREDITS.md). Tráelas con `python3 ../../kit/material.py .`
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30

# c = dónde está el centro del motivo en la toma (para que todos caigan en el mismo punto), z = cuánto se acerca
TOMAS = {
    "ojo": dict(c=[.50, .47], z=1.25, dur=1.9, **{"in": 2.0}), "girasol": dict(c=[.60, .50], z=1.15, dur=3.6),
    "hongo": dict(c=[.50, .56], z=1.05, dur=1.6), "reloj": dict(c=[.34, .33], z=1.5, dur=3.6),
    "luna": dict(c=[.385, .69], c_fin=[.60, .42], z=2.3, dur=1.2), "tunel": dict(c=[.42, .60], z=1.35, dur=3.4),
    "onda": dict(c=[.50, .55], z=1.3, dur=3.6), "bosque": dict(c=[.55, .45], z=1.1, dur=3.6),
    "fibra": dict(c=[.68, .45], z=1.15, dur=3.6), "cara": dict(c=[.52, .52], z=1.1, dur=3.6),
    "mirada": dict(c=[.55, .5], z=1.1, dur=3.0), "corteza": dict(c=[.5, .5], z=1.0, dur=2.6),
    "tinta": dict(c=[.5, .4], z=1.0, dur=3.6), "fuego": dict(c=[.5, .5], z=1.0, dur=2.6),
    "tarantula": dict(c=[.50, .50], z=1.3, dur=3.6),
}
# en 9:16 estos no caben a lo ancho: se abren y lo que falta arriba y abajo se completa en espejo
ABIERTO = {"ojo": .70, "girasol": .52, "hongo": .60, "tunel": .72, "luna": 1.35, "cara": .85, "fibra": .75}
# [cuadros que dura, toma, modo, referencia equivocada, cuánto se queda sin reponer]; "*" = aquí puede subir la luz de golpe
G = [
    # 0.0 · el ojo, pálido y picado (respira: 3 cambios por segundo)
    (4, "ojo", "resta", "corteza", .5), (12, "ojo", "claro", "corteza", .16, "*"), (3, "ojo", "canal", "girasol", .3),
    (4, "ojo", "resta", "fibra", .3), (16, "ojo", "claro", "onda", .2, "*"), (3, "girasol", "canal", "ojo", .4),
    # 1.4 · se prende el girasol
    (8, "girasol", "canal", "bosque", .35), (24, "girasol", "toma", "tinta", .14, "*"), (3, "girasol", "pliega", "ojo", .3),
    # 2.6 · corteza y hongo, ocre
    (4, "corteza", "canal", "onda", .5), (3, "corteza", "resta", "tarantula", .5), (3, "bosque", "canal", "corteza", .5),
    (3, "hongo", "resta", "tinta", .4), (3, "hongo", "canal", "corteza", .4), (15, "hongo", "ocre", "corteza", .22),
]


def rafaga(tomas, modos, malas, n, cada=(1, 2, 1, 1, 2), pica=.4):
    """Golpes de 1 o 2 cuadros, de luz parecida: lo que cambia es el dibujo y el color."""
    return [(cada[i % len(cada)], tomas[i % len(tomas)], modos[i % len(modos)], malas[i % len(malas)], pica) for i in range(n)]


G += rafaga(["bosque", "fuego", "bosque", "hongo"], ["canal", "resta", "pliega", "canal"], ["tinta", "corteza", "fibra", "luna"], 12)
G += [(3, "cara", "canal", "tinta", .3), (13, "cara", "toma", "tinta", .24, "*")]
G += rafaga(["cara", "tinta", "reloj"], ["canal", "resta", "canal"], ["corteza", "ojo", "bosque"], 8)
# 4.9 · el reloj, disco gris sobre negro
G += [(9, "reloj", "resta", "corteza", .34), (3, "reloj", "canal", "luna", .3), (12, "reloj", "toma", "corteza", .3, "*")]
G += rafaga(["reloj", "tarantula", "corteza"], ["resta", "canal"], ["fibra", "luna", "ojo"], 6)
# 6.0 · tarántula, ocre y azul
G += [(8, "tarantula", "toma", "onda", .3), (2, "tarantula", "canal", "corteza", .4), (3, "tarantula", "resta", "ojo", .4),
      (10, "tarantula", "negativo", "bosque", .34)]
G += rafaga(["corteza", "fibra", "bosque"], ["canal", "resta", "canal"], ["tarantula", "tinta", "luna"], 7)
# 7.2 · la luna y la fibra
G += [(11, "luna", "toma", "corteza", .4), (3, "luna", "canal", "bosque", .4), (12, "fibra", "canal", "luna", .35)]
G += rafaga(["mirada", "tinta", "mirada", "bosque"], ["canal", "canal", "resta"], ["tinta", "corteza", "fuego"], 9, (2, 1, 2, 1))
G += [(12, "mirada", "toma", "tinta", .30), (3, "mirada", "canal", "fuego", .4), (9, "mirada", "resta", "corteza", .4)]
# 9.4 · vuelve el ojo
G += rafaga(["ojo", "onda", "ojo", "girasol"], ["resta", "canal", "canal"], ["fuego", "tinta", "corteza"], 6)
G += [(14, "ojo", "claro", "fuego", .24, "*"), (2, "onda", "canal", "ojo", .4), (3, "hongo", "resta", "tinta", .4), (3, "ojo", "canal", "hongo", .4), (9, "hongo", "claro", "ojo", .3, "*")]
G += rafaga(["cara", "corteza", "tinta"], ["canal", "resta"], ["bosque", "onda", "reloj"], 7)
# 11.3 · el túnel abre y el ojo se queda adentro
G += [(5, "tunel", "canal", "tinta", .3), (2, "luna", "resta", "tunel", .4), (30, "tunel", "toma", "fibra", .16, "*")]
G += rafaga(["fuego", "tunel", "fibra"], ["canal", "resta", "canal"], ["bosque", "ojo", "corteza"], 6, (2, 2, 1))
G += [(3, "girasol", "resta", "fuego", .4), (3, "ojo", "canal", "fuego", .3), (20, "ojo", "resta", "luna", .16)]


def montar(V):
    t, golpes, luz = 0, [], []
    for g in G:
        golpes.append([t, *g[1:5]])
        if len(g) > 5:
            luz.append(t)
        t += g[0]
    tomas = {}
    for n, k in TOMAS.items():
        k = dict(k)
        k.setdefault("in", 0)
        z = k.pop("z")
        tomas[n] = dict(src="src/%s.mp4" % n, zoom=z, zoom_v=ABIERTO.get(n, round(max(z * .8, 1), 2)), **k)
    return {"formato": "9:16" if V else "16:9", "fps": FPS,
            "finish": {"vignette": .12, "grain": .03, "bloom": .10, "soft": 0, "ca": .001, "cap": .95, "scanlines": 0},
            "shots": [{"scene": "dm_ruptura", "dur": t, "look": "none", "tomas": tomas, "golpes": golpes, "luz": luz}], "gfx": []}


for nombre, V in (("edl.json", False), ("edl_916.json", True)):
    e = montar(V)
    with open(os.path.join(HERE, nombre), "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=1)
print("edl.json y edl_916.json ·", e["shots"][0]["dur"] / FPS, "s ·", len(G), "golpes")
