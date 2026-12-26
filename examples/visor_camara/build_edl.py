"""Ejemplo «visor de videocámara»: «NO BORRAR» (25 fps, sin narración ni subtítulo).

  python3 ../../kit/material.py .   -> baja y corta los clips a src/
  python3 build_edl.py              -> edl.json (16:9) y edl_916.json (9:16)

La idea: alguien compra una cámara de cinta en el tianguis; en la cinta, que dice NO BORRAR, sale siempre el mismo gato negro,
el del volante de «se busca». La cámara pregunta si se borra. La placa (src/vc_plata.png) y los papeles se arman por código.
"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))

PLACA = {"src": "src/vc_plata.png", "vidrio": [[212, 430], [736, 430], [736, 824], [212, 824]]}
shots, g = [], 0


def clip(n, **k):
    return dict({"src": f"src/vc_{n}.mp4"}, **k)


VERT = {"volante": {"c_v": [.31, .72], "zoom_v": 1.6}, "cinta": {"c_v": [.315, .5], "zoom_v": 1.02}, "precios": {"c_v": [.40, .45], "zoom_v": 1.05}}


def papel(n, **k):
    k = dict(VERT[n], **k)
    k["luz"] = round(k.get("luz", .34) * 1.22, 3)
    return dict({"src": f"src/papel_{n}.jpg", "zoom": 1.2, "sat": 1.0, "desenfoque": .0007, "tono": [1.06, 1.0, .97]}, **k)


def P(dur, fondo, pantalla, cam=None, **k):
    global g
    s = {"scene": "vc_cinta", "dur": dur, "placa": PLACA, "fondo": fondo,
         "pantalla": dict({"osd": "STBY", "reloj": 444, "resta": "38min", "zoom": 1.3, "empuja": 0}, **pantalla), "look": "none"}
    if cam:
        s["camara"] = cam
    s.update(k)
    shots.append(s)
    g += dur


def C(x=.545, y=.46, alto=.30, giro=0.0, **k):
    return dict({"x": x, "y": y, "alto": alto, "giro": giro}, **k)


# lo que se ve en la pantallita
GATO = clip("gato_cama", c=[.55, .45], c_v=[.55, .45], zoom=1.5, tinte="fria", ganancia=1.0)
OJO = clip("ojo", c=[.62, .42], zoom=1.0)
SOMB = clip("sombrero", c=[.5, .45], zoom=1.7, tinte="calida")
CARI = clip("caricia", c=[.45, .45], zoom=1.2, tinte="fria")
HOTEL = clip("hotel", c=[.55, .40], zoom=1.5, tinte="natural", ganancia=1.4)
AZUL = {"modo": "azul", "sin_datos": True}
NEGRO = {"modo": "negro"}
MENU = {"titulo": "¿BORRAR CINTA?", "opciones": ["SÍ", "NO"]}
BASURA = clip("basura", c=[.35, .5], zoom=1.35, luz=.50)
TIANG = clip("tianguis", c=[.42, .72], zoom=1.7, luz=.55)
AVISO = {"titulo": "AVISO", "lineas": ["Esta cinta ya fue grabada encima.", "Lo que falta no se puede recuperar.", "", "Si el que sale es suyo,", "venga por él."],
         "lineas_v": ["Esta cinta ya fue", "grabada encima.", "Lo que falta no se", "puede recuperar.", "", "Si el que sale es suyo,", "venga por él."]}

# 1 · la cinta corre: planos de 2 a 7 cuadros, el flash pega cada cuatro o cinco
P(7, dict(BASURA, latigo=[.5, -.2]), clip("basura", c=[.35, .5], zoom=2.0, tinte="fria"), C(.545, .60))
P(3, TIANG, SOMB, C(.60, .57))
P(6, dict(BASURA, latigo=[.6, -.1], **{"in": .6}), clip("basura", c=[.5, .5], zoom=2.2, tinte="fria"), C(.545, .60), golpes=[[0, 3, 3.4]])
P(5, clip("camion", c=[.45, .5], zoom=1.25, luz=.55), clip("camion", c=[.5, .5], zoom=1.9, osd="REC"), C(.55, .62), golpes=[[0, 2, 2.6]])
P(4, dict(BASURA, latigo=[-.5, .2], c=[.7, .5]), GATO, C(.54, .60))
P(4, papel("precios", c=[.38, .45], luz=.62), AZUL, C(.60, .60, .32), golpes=[[0, 3, 2.7]])
P(6, clip("hotel", c=[.45, .5], c_v=[.27, .5], zoom=1.15, luz=.85), dict(HOTEL, osd="REC"), C(.60, .60))
P(5, papel("volante", c=[.36, .52], luz=.32), GATO, C(.52, .62), golpes=[[0, 2, 4.2]])
P(6, papel("volante", c=[.34, .48], luz=.26), dict(NEGRO, menu=MENU), C(.545, .58))
P(6, clip("bola", c=[.55, .5], zoom=1.1, luz=.6), clip("bola", c=[.6, .5], zoom=1.6), C(.555, .55), golpes=[[2, 4, 3.2]])
P(7, papel("cinta", c=[.40, .50], luz=.30), dict(NEGRO, osd="REC"), C(.60, .62, y_v=.70), golpes=[[4, 7, 3.0]])
P(5, clip("sombrero", c=[.4, .5], zoom=1.2, luz=.26, tono=[.95, 1, 1.05]), SOMB, C(.55, .60))
P(4, papel("precios", c=[.55, .55], luz=.60, giro=-20), AZUL, C(.62, .62, .28), golpes=[[0, 4, 2.2]])
P(5, clip("letrero", c=[.5, .5], zoom=1.1, luz=.50), clip("camion", c=[.6, .5], zoom=2.0), C(.60, .58))
# 2 · el negativo y los bloques
P(10, dict(BASURA, latigo=[.45, -.12], **{"in": 1.2}), clip("basura", c=[.4, .5], zoom=2.0, tinte="fria"), C(.545, .60), negativo=True, bloques=5)
P(13, clip("pez", c=[.6, .5], zoom=1.2, luz=.40, tono=[1.25, .95, .7]), clip("pez", c=[.72, .5], zoom=1.5, tinte="fria"), C(.545, .58), bloques=11)
# 3 · se quema y sale lo que dice la etiqueta
P(28, clip("caricia", c=[.35, .5], zoom=1.1, luz=.20), dict(CARI, osd="REC", reloj=451), C(.60, .42, .34),
  quema={"de": 0, "a": 6, "tope": 1.0, "baja": 3}, titulo={"t": "NO BORRAR", "de": 7, "a": 25}, golpes=[[16, 18, 4.5], [20, 22, 4.5]])
P(3, clip("caricia", c=[.4, .5], zoom=1.15, luz=.20, **{"in": 1.5}), dict(CARI, osd="REC", reloj=451, **{"in": 1.5}), C(.605, .44, .34))
# 4 · se acaba la pila
P(5, papel("volante", c=[.45, .6], luz=.30, giro=12), GATO, C(.545, .55), bateria={"de": 2, "u": .0115, "barras": 4})
P(5, papel("precios", c=[.3, .3], luz=.28, giro=30), AZUL, C(.60, .50), bateria={"barras": 3}, ventanas={"por_cuadro": 2, "aviso": AVISO})
P(12, papel("cinta"), AZUL, aviso=dict(AVISO, de=0), bateria={"de": 5, "barras": 2, "cada": 5, "y": .86, "y_v": .79})
P(6, papel("cinta", c=[.36, .45], luz=.24), dict(NEGRO), C(.545, .60, y_v=.70), bateria={"barras": 1, "cada": 9, "aplasta": [.55, .55, .4, .4, .3, .2], "y": .5, "y_v": .64}, golpes=[[0, 2, 2.4]])
# 5 · respira: planos de medio segundo
P(11, clip("camion", c=[.40, .5], zoom=1.3, luz=.62, **{"in": 1}), clip("camion", c=[.5, .55], zoom=1.8, **{"in": 1}), C(.55, .60), golpes=[[6, 8, 2.6]])
P(9, papel("volante", c=[.40, .5], luz=.52, giro=-14, latigo=[-.35, .1]), GATO, C(.66, .50, .46, 9), parte={"x": .42, "corre": -.006, "y": .36, "corre_v": 0})
P(6, dict(BASURA, latigo=[.6, -.2], **{"in": 1.8}), clip("basura", c=[.35, .5], zoom=2.0, tinte="fria"), C(.545, .60))
P(10, clip("sombrero", c=[.4, .5], zoom=1.25, luz=.20, tono=[.95, 1, 1.05], **{"in": 1}), dict(SOMB, **{"in": 1}), C(.55, .60), golpes=[[0, 2, 3.4]])
P(12, clip("hotel", c=[.42, .5], c_v=[.27, .5], zoom=1.05, luz=.9, **{"in": 1}), dict(NEGRO, cambios=[dict(HOTEL, en=3, modo="video")]), C(.57, .56), golpes=[[3, 5, 3.4]])
P(6, clip("estante", c=[.4, .5], zoom=1.3, luz=.20), NEGRO, C(.55, .60))
P(8, clip("blanco", c=[.45, .5], zoom=1.6, luz=.30), clip("blanco", c=[.66, .40], zoom=1.9, tinte="fria", osd="REC"), C(.56, .56), golpes=[[0, 2, 2.8]])
P(20, papel("precios", c=[.45, .5], luz=.26, tono=[.95, .97, 1.08]), dict(NEGRO, cambios=[dict(GATO, en=2, modo="video")]), C(.55, .56), aplasta={"de": 9})
# 6 · visión nocturna: los ojos
N1 = dict(OJO, modo="noche", osd="REC", reloj=1181, ganancia=1.7, levanta=34)
N2 = dict(GATO, modo="noche", osd="REC", reloj=1186, ganancia=1.25, levanta=60, zoom=1.45)
P(15, clip("gato_cama", c=[.40, .5], zoom=1.2, luz=.15), N1, C(.565, .47, .35), golpes=[[0, 2, 3.0]])
P(4, papel("volante", c=[.32, .45], luz=.24, giro=8), dict(CARI, modo="noche", osd="REC", reloj=1190, ganancia=1.2), C(.60, .48, .36, 2))
P(18, clip("gato_cama", c=[.45, .5], zoom=1.35, luz=.13, **{"in": 1}), dict(N2, **{"in": 1}), C(.565, .48, .36))
# 7 · la cámara pregunta
P(24, papel("cinta", c=[.36, .47], luz=.30), dict(GATO, tinte="vieja", sin_datos=True, menu=dict(MENU, elige=[[0, 0], [10, 1], [15, 0], [19, 1]])), C(.60, .54, .44, y_v=.69), golpes=[[0, 2, 2.4]])
P(5, papel("cinta", c=[.36, .47], luz=.30), AZUL, C(.60, .54, .44, y_v=.69))
P(26, papel("volante", c=[.35, .50], luz=.27), dict(OJO, osd="REC", reloj=1201, tinte="natural", ganancia=1.25, empuja=.10, **{"in": .1}), C(.60, .54, .40), golpes=[[0, 2, 2.6]])

for nombre, W, H in (("edl.json", 1920, 1080), ("edl_916.json", 1080, 1920)):
    L = copy.deepcopy(shots)
    edl = {"w": W, "h": H, "fps": 25, "finish": {"vignette": .22, "grain": .05, "bloom": .10, "soft": .25, "ca": .0012, "cap": 1.0}, "shots": L}
    json.dump(edl, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
print(len(shots), "planos ·", g, "cuadros ·", round(g / 25, 2), "s")
