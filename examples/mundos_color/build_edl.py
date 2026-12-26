"""Ejemplo «mundos de color» (24 fps, 16:9 y 9:16): «Agarrarse». Tres personas, tres mundos, un mismo gesto. Sin texto.

  python3 build_edl.py                -> edl.json (16:9) y edl_916.json (9:16)
  python3 ../../kit/material.py .     -> baja los clips de Mixkit
  python3 ../../kit/igualar_color.py --edl edl.json --hoja antes_despues.jpg

Desierto naranja: quien maneja, sombrero. Ciudad cian: quien va en moto, casco. Montaña azul: quien escala, playera blanca.
Cada mundo vuelve varias veces y a otra escala; se pasa de uno a otro por un gesto igual (la mano que agarra, la nuca al
centro, la cara de lado) o por la dirección en la que iba el movimiento. `v(h, v)` = valor en 16:9 y en 9:16.
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
# letreros que se funden con su alrededor: [segundo, x, y, medio ancho, medio alto] en fracción de la toma
CASCO = [[.42, .468, .402, .10, .085], [.62, .545, .375, .10, .085], [.83, .608, .445, .10, .085], [1.04, .555, .425, .10, .085], [1.25, .529, .407, .10, .085],
         [1.46, .608, .42, .10, .085], [1.67, .608, .50, .10, .085], [1.88, .571, .515, .10, .085], [2.08, .50, .50, .10, .085]]
LADO = [[0.83, 0.510, 0.163, .046, .062], [0.92, 0.508, 0.200, .046, .062], [1.0, 0.496, 0.231, .046, .062], [1.08, 0.508, 0.213, .046, .062], [1.17, 0.512, 0.219, .046, .062], [1.25, 0.504, 0.246, .046, .062], [1.33, 0.498, 0.246, .046, .062], [1.42, 0.496, 0.209, .046, .062], [1.5, 0.510, 0.219, .046, .062], [1.58, 0.512, 0.241, .046, .062]]
FRENTE = [[1.0, .600, .648, .034, .030], [1.67, .573, .646, .034, .030], [3.08, .518, .642, .034, .030]]
PIE = [[.50, .5604, .632, .034, .042], [.80, .574, .581, .034, .042], [1.10, .5885, .538, .034, .042], [1.40, .6026, .5176, .034, .042]]
MUNDO = {"d": "desierto", "c": "ciudad", "m": "montana"}


def montar(V):
    v = lambda a, b: b if V else a
    s = []

    def t(clip, seg, dur, foco=(.5, .5), zoom=(1.02, 1.08), **k):
        if clip in ("d_jeep", "d_lejos"):
            k["alisa"] = 5                                              # tomas de anochecer muy comprimidas: sin cuadritos al abrirles la luz
        s.append(dict({"scene": "mu_toma", "src": "src/%s.mp4" % clip, "mundo": MUNDO[clip[0]], "in": seg, "dur": dur,
                       "foco": list(foco), "zoom": list(zoom), "look": "none"}, **k))

    latigo = lambda d=1: {"type": "mo_latigo", "frames": 5, "dir": d}
    # 1 · quien maneja: nuca, manos, y la mano pasa de mundo en mundo
    t("d_nuca", 5.4, 36, v((.46, .50), (.30, .50)), (1.02, 1.10))
    t("d_volante", .5, 15, v((.62, .50), (.66, .50)), (1.10, 1.16))
    t("c_guantes", .5, 13, v((.55, .50), (.62, .50)), (1.06, 1.14))
    t("m_mano", 2.0, 17, v((.50, .54), (.46, .50)), (1.04, 1.10))
    t("m_cielo", .6, 22, v((.52, .50), (.40, .50)), (1.0, 1.06))
    # 2 · la nuca al centro: casco, sombrero, casco
    t("c_nuca", 1.0, 24, v((.50, .52), (.50, .50)), (1.0, 1.10))
    t("d_nuca", 1.9, 13, v((.45, .46), (.30, .50)), (1.16, 1.20))
    t("c_nuca2", .9, 11, v((.55, .50), (.56, .50)), (1.10, 1.16))
    # 3 · la cara de lado
    t("c_casco", .5, 17, v((.55, .50), (.58, .50)), (1.02, 1.08), borra=CASCO)
    t("d_nuca", 6.95, 17, v((.58, .46), (.74, .50)), (1.12, 1.18))
    t("m_mano", 4.3, 17, v((.48, .48), (.46, .50)), (1.06, 1.10))
    # 4 · todo va hacia el mismo lado
    t("d_jeep", 1.2, 27, v((.46, .56), (.42, .56)), v((1.10, 1.22), (1.0, 1.08)), foco_fin=v((.54, .56), (.50, .56)), tin=latigo())
    t("c_lado", .85, 16, v((.52, .50), (.44, .50)), (1.04, 1.12), borra=LADO)
    t("d_lejos", 1.0, 20, v((.42, .56), (.40, .56)), v((1.30, 1.40), (1.12, 1.20)), foco_fin=v((.46, .56), (.46, .56)), borra=FRENTE)
    t("m_cuerda", .5, 24, v((.50, .50), (.36, .50)), (1.02, 1.08), tin=latigo(-1), borra=PIE)
    # 5 · ráfaga de manos: cinco cuadros por mundo
    for clip, seg, f, fv in (("c_puno", .8, (.45, .5), (.42, .5)), ("d_volante", 2.6, (.6, .5), (.72, .5)), ("m_perfil", 1.0, (.55, .45), (.48, .5)),
                             ("c_guantes", 1.3, (.62, .5), (.68, .5)), ("d_volante", 4.2, (.62, .5), (.66, .5)), ("m_mano", 1.4, (.62, .6), (.66, .5)), ("c_casco", 1.7, (.55, .5), (.56, .5))):
        t(clip, seg, 5, v(f, fv), (1.18, 1.24), **({"borra": CASCO} if clip == "c_casco" else {}))
    # 6 · tres nucas, tres mundos; y luego lo lejos que está cada quien
    t("d_nuca", 3.0, 17, v((.44, .46), (.30, .50)), (1.10, 1.14))
    t("c_nuca", 3.4, 14, v((.50, .50), (.50, .50)), (1.12, 1.18))
    t("m_nuca", .5, 18, v((.56, .44), (.44, .50)), (1.10, 1.16))
    t("d_lejos", 12.4, 26, v((.42, .56), (.42, .56)), v((1.06, 1.0), (1.04, 1.0)))
    t("m_lejos", 1.0, 44, v((.55, .45), (.76, .50)), v((1.30, 1.06), (1.20, 1.0)), tout={"type": "fadeout", "frames": 6})

    W, H = (1080, 1920) if V else (1920, 1080)
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .30, "grain": .05, "bloom": .10, "soft": .2, "ca": .0010, "cap": .96, "scanlines": 0}, "shots": s}


for nombre, V in (("edl.json", False), ("edl_916.json", True)):
    e = montar(V)
    json.dump(e, open(os.path.join(HERE, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(x["dur"] for x in e["shots"])
    print(nombre, len(e["shots"]), "planos,", n, "cuadros =", round(n / 24, 1), "s")
