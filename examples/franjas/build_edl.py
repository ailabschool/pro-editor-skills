"""Ejemplo «franjas que arman la toma»: se salió la yegua y hay que ir por ella (30 fps, 12.6 s, sin una palabra).

  python3 build_edl.py          -> edl.json (16:9) y edl_916.json (9:16)
Dos temperaturas: trigo dorado y cielo azul frío. Todo cambia a cortes secos: primero la figura, luego el lugar por piezas."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def T(n, mate=False, **k):
    d = {"src": f"src/fr_{n}.mp4"}
    if mate:
        d["mate"] = f"src/fr_{n}_mate.mp4"
    d.update(k)
    return d


SALE = T("sale", True, expo=1.4, cont=.25, calor=.25, sat=1.0, dorar=1.0, c=[.5, .55], c_v=[.52, .5], zoom=1.04,
         cielo=T("pico", expo=1.75, cont=.2, calor=.22, sat=.5, c=[.50, .66], c_v=[.42, .60], zoom=1.75, zoom_v=1.3, hasta=.46))
CARA = T("cara", True, expo=1.25, cont=.2, calor=.10, sat=.80, c=[.5, .5], c_v=[.70, .5], zoom=1.02,
         fondo=T("sierra", expo=1.25, calor=-.25, sat=.85, dorar=.3, c=[.45, .30], c_v=[.4, .3], zoom=1.5, desenfoque=.006))
YEGUA = T("yegua", True, expo=1.15, cont=.1, calor=.05, sat=.85, c=[.5, .5], c_v=[.53, .5], zoom=1.03)
VAQ = T("vaquero", True, expo=1.2, cont=.4, calor=.35, sat=1.05, dorar=.3, c=[.48, .46], c_v=[.42, .5], zoom=1.10)
CUE = T("cuesta", True, expo=1.2, cont=.3, calor=0, sat=1.05, dorar=.5, c=[.5, .52], c_v=[.49, .5], zoom=1.12)
MAN = T("manada", expo=1.0, cont=.35, calor=.38, sat=1.0, c=[.42, .5], c_v=[.36, .5], zoom=1.25)
MANO = T("mano", expo=1.65, cont=.25, calor=.38, sat=1.15, dorar=.6, c=[.25, .60], c_v=[.25, .62], zoom=1.95, zoom_v=1.4)
PICO = T("pico", expo=1.15, cont=.25, calor=-.10, sat=.9, c=[.5, .42], c_v=[.42, .45], zoom=1.25, zoom_v=1.15)
BOTA = T("bota", expo=1.1, cont=.1, calor=.20, sat=.95, dorar=.8, c=[.5, .5], c_v=[.55, .5], zoom=1.03)
POT = T("potro", expo=1.0, cont=.2, calor=.08, sat=1.0, dorar=.9, c=[.62, .58], c_v=[.36, .58], zoom=1.28, zoom_v=1.1)
SOL = T("sol", vel=.8, expo=1.1, cont=.45, calor=.10, sat=1.0, dorar=.5, c=[.46, .55], c_v=[.5, .5], sigue_v=[.46, .31], zoom=1.08)

shots, previa = [], None


def plano(dur, toma, **k):
    global previa
    s = {"scene": "fr_corte", "dur": dur, "look": "none", "a": toma}
    if previa and k.get("todo", 0):
        s["de"] = dict(previa[0], dur=previa[1])
    s.update(k)
    shots.append(s)
    previa = (toma, dur)


CUADRO, CUADRO_V = [.07, .07, .92, .93], [.07, .13, .93, .82]
# 1 · ella sola en negro; el campo llega en cuatro franjas, se cierran los huecos y salta a pantalla completa
plano(52, SALE, sujeto=0, marco=CUADRO, marco_v=CUADRO_V, todo=38,
      piezas=[{"en": 4, "cada": 6, "n": 4, "n_v": 3, "eje": "v", "caja": CUADRO, "caja_v": CUADRO_V, "escala": True, "cierra": 32}])
# 2 · su cara entra antes que la sierra
plano(29, CARA, sujeto=0, todo=7)
# 3 · la yegua: sobre la cara, una banda de cielo y luego todo
plano(33, YEGUA, sujeto=0, todo=13, piezas=[{"en": 7, "caja": [.18, .16, .80, .66], "caja_v": [.06, .22, .94, .62]}])
# 4 · el vaquero
plano(33, VAQ, sujeto=0, todo=13, piezas=[{"en": 7, "caja": [0, .20, 1, .74], "caja_v": [0, .24, 1, .70]}])
# 5 · el que sube la cuesta: su lugar llega en bandas, de abajo hacia arriba
plano(46, CUE, sujeto=0, todo=33,
      piezas=[{"en": 2, "cada": 5, "n": 4, "eje": "h", "orden": [3, 2, 1, 0], "caja": [.08, .04, .91, .90], "caja_v": [.06, .10, .94, .84], "cierra": 27}])
# 6 · la manada
plano(20, MAN, todo=5, piezas=[{"en": 0, "caja": [0, .30, 1, .82], "caja_v": [0, .30, 1, .74]}])
# 7 · detalle: la mano en la espiga
plano(23, MANO)
# 8 · la sierra fría, en una ventana que crece a saltos sobre el oro
plano(35, PICO, todo=15, piezas=[{"en": 0, "fin": 5, "escala": True, "caja": [.24, .26, .70, .72], "caja_v": [.18, .30, .82, .60]},
                               {"en": 5, "escala": True, "caja": [.15, .14, .84, .83], "caja_v": [.08, .18, .92, .80]}])
# 9 · detalle: la bota
plano(21, BOTA)
# 10 · el potro viene de regreso, en franjas
plano(46, POT, todo=33, piezas=[{"en": 0, "cada": 6, "n": 4, "n_v": 3, "eje": "v", "escala": True, "caja": [.08, .05, .92, .89], "caja_v": [.07, .12, .93, .82], "cierra": 27}])
# 11 · contra el sol
plano(42, SOL, todo=7, piezas=[{"en": 0, "escala": True, "caja": [.07, .13, .79, .85], "caja_v": [.10, .16, .90, .78]}])

for nombre, W, H in (("edl.json", 1920, 1080), ("edl_916.json", 1080, 1920)):
    json.dump({"w": W, "h": H, "fps": 30, "finish": {"vignette": .10, "grain": .03, "bloom": .10, "soft": .12, "ca": .0008, "cap": .98}, "shots": shots},
              open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
n = sum(s["dur"] for s in shots)
print(n, "cuadros", round(n / 30, 2), "s")
