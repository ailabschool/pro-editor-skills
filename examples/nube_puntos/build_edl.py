"""Genera los EDL del ejemplo «toma en nube de puntos» (24 fps, 16:9 y 9:16).

  python3 build_edl.py            -> edl.json (16:9) y edl_916.json

Idea propia, sin texto: tres pasadas de moto en el desierto, reconstruidas como relieve; la cámara vuela alrededor.
Material: tres tomas filmadas de Mixkit (ver CREDITS.md). Tráelas con `python3 ../../kit/material.py .`
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

FRIO = {"stops": [[0, "#000000"], [.35, "#3a302d"], [.55, "#7b8287"], [.70, "#cfdedd"], [1, "#f2f6f0"]], "mix": .62}
OCASO = {"stops": [[0, "#000000"], [.35, "#30333e"], [.52, "#63646e"], [.66, "#d3a88c"], [.80, "#f8cfa9"], [1, "#ffe6cb"]], "mix": .72}


def plano(src, **k):
    return dict({"scene": "np_relieve", "src": "src/%s.mp4" % src, "relleno": "renglon", "aspecto": 2.0, "curva": 1.9, "ladrillo": True, "nitido": True, "junta": .50, "luz_suj": 1.1, "columnas": .30, "umbral_col": 34, "rollo": .55, "ondas": .10,
                 "grumo": .025, "celda": 8.5, "dist": 2.6}, **k)


SHOTS = [
    # 1 · la moto viene de lejos y se echa encima; la cámara entra por la izquierda, baja y se va por la derecha
    plano("lejos", dur=102, speed=.98, horizonte=.50, piso=1.55, luz=1.05, look=FRIO, despega=78, desnivel=.10,
          sigue=[[0, .22, .28, .34, .60], [1, .25, .26, .36, .60], [2, .27, .20, .42, .62], [2.5, .26, .18, .44, .64], [3, .29, .12, .48, .66],
                 [3.5, .30, .07, .54, .68], [4, .32, -.02, .62, .74], [4.5, .38, -.02, .80, .84]],
          foco_v=[.36, .5], foco_v_fin=[.48, .5], aspecto_v=1.12,
          ancho=.60, rodea=[[0, -30, 15, .82, .40, .47, -3], [34, -15, 8, .84, .56, .51, 0], [70, 9, 4, .98, .57, .53, 1], [101, 28, 9, 1.16, .44, .54, 3]],
          ancho_v=.74, rodea_v=[[0, -25, 14, .98, .46, .42, -2.5], [34, -12, 9, 1.0, .52, .44, 0], [70, 8, 6, 1.06, .52, .46, 1], [101, 21, 10, 1.12, .48, .46, 2.5]]),
    # 2 · pasada lateral a distancia; el relieve se corre de lado a lado
    plano("lateral", dur=100, speed=.78, horizonte=.387, horizonte_v=.40, piso=1.45, luz=1.35, look=OCASO, umbral_col=95,
          sigue=[[0, .34, .24, .70, .78], [1, .30, .23, .69, .83], [2, .23, .20, .69, .90], [2.5, .24, .18, .72, .95], [3, .27, .16, .80, .99], [3.5, .30, .16, .89, 1]],
          foco_v=[.53, .5], foco_v_fin=[.57, .5], aspecto_v=1.52,
          ancho=.66, rodea=[[0, 26, 4, 1.08, .56, .53, 2.5], [40, 7, 8, .84, .42, .50, 0], [72, -13, 12, .72, .48, .46, -1.5], [99, -28, 15, .62, .62, .43, -3]],
          ancho_v=.88, rodea_v=[[0, 20, 7, 1.06, .53, .45, 2], [40, 6, 10, 1.0, .48, .44, 0], [72, -10, 12, .94, .50, .41, -1.5], [99, -20, 14, .84, .58, .39, -3]]),
    # 3 · levanta la rueda; la cámara cruza a ras de piso y se aleja
    plano("rueda", dur=100, speed=1.0, horizonte=.507, horizonte_v=.505, aspecto=2.3, piso=1.7, luz=1.25, look=OCASO, umbral_col=95,
          sigue=[[0, .57, .29, .94, .84], [.5, .55, .30, .94, .84], [1, .49, .26, .90, .86], [1.5, .43, .26, .85, .89], [2, .35, .26, .80, .88],
                 [2.5, .29, .25, .73, .88], [3, .27, .25, .73, .88], [3.5, .26, .26, .74, .86], [4.2, .25, .24, .74, .83]],
          foco_v=[.72, .5], foco_v_fin=[.49, .5], aspecto_v=1.30,
          ancho=.66, rodea=[[0, -28, 4, .98, .38, .50, -2.5], [36, -7, 5, .92, .46, .49, .5], [68, 14, 8, .80, .56, .49, 1.5], [99, 30, 16, .60, .44, .46, 3.5]],
          ancho_v=.82, rodea_v=[[0, -21, 5, 1.08, .47, .45, -2], [36, -6, 6, 1.06, .51, .45, .5], [68, 12, 10, .98, .53, .43, 1.5], [99, 24, 15, .88, .49, .41, 3]]),
]


def montar(V):
    return {"formato": "9:16" if V else "16:9", "fps": FPS,
            "finish": {"vignette": 0, "grain": .022, "bloom": .10, "soft": .12, "ca": .001, "cap": .92, "saturation": .98, "scanlines": 0},
            "shots": SHOTS, "gfx": []}


for nombre, V in (("edl.json", False), ("edl_916.json", True)):
    with open(os.path.join(HERE, nombre), "w", encoding="utf-8") as f:
        json.dump(montar(V), f, ensure_ascii=False, indent=1)
print("edl.json y edl_916.json")
