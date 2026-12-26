"""Todas las escenas del modo terminal, una tras otra, 2.6 s cada una (sin material de nadie). kit/piezas.py lo corta para el README.
    python3 muestrario.py hoja hoja.jpg   ·   python3 muestrario.py   → muestrario_terminal/muestrario_terminal.mp4"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
v = Term("muestrario_terminal"); D = 2.6
w = lambda s, t, d=.16, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
saldo = lambda k: ("saldo", dict(fin=[73596, 12961, 30000, 8000, 22000][k % 5], seed=k, t0=0, d=1.6, quiebra=1.4 if k in (3, 7) else None))
E = [
    lambda a, b: v.consola(a, b, [("$", "ls respaldos", .1), (">", "ayer.zip  hoy.zip", .7), ("$", "agente --limpia", 1.0), ("!", "SIN PERMISO", 1.7)], [(w("y le dio que sí", .3, nar="sí"), .14, 100)]),
    lambda a, b: v.dialogo(a, b, [("tú", w("borra lo viejo", .1), HU), ("agente", w("¿también los respaldos?", .9, nar=""), VF)], [(w("te está preguntando", .3), .14, 96)]),
    lambda a, b: v.codigo(a, b, ["BORRAR"], .1, [(w("una sola palabra", .3), .22, 100)], ancho_=.84),
    lambda a, b: v.tele(a, b, [(("codigo", 4), 0)], [(w("mira esto", .4), .135, 100)], enc=0., osd="PLAY", vcr="PLAY 0417", apaga=2.2),
    lambda a, b: v.muro(a, b, [saldo(k) for k in range(12)], [(w("doce tiendas a la vez", .3, nar="doce"), .11, 96)], cam=[(0, 1.5, 2., 2.2), (1.3, 1.5, 2., 1.)]),
    lambda a, b: v.alertas(a, b, [("Permiso", "leer archivos", .1), ("Permiso", "mandar correos", .5), ("Permiso", "borrar la base", .9)], [(w("sí, sí, sí", .3), .12, 100)]),
    lambda a, b: v.podio(a, b, [("modelo a", 91, .2), ("modelo b", 88, .6), ("modelo c", 64, 1.)], [(w("ejemplo de tabla", .2), .12, 92)], fmt="{:.0f} %"),
    lambda a, b: v.borrado(a, b, .3, 1.7, [(w("nueve segundos", .2, nar="nueve"), .12, 112)]),
    lambda a, b: v.expediente(a, b, ["se pidió limpiar la carpeta", "el agente encontró la base", "nadie revisó el permiso"], 1.2, [(w("lo que no dijo", .2), .12, 100)]),
    lambda a, b: v.casete(a, b, "MARTES", "3:40 a. m.", .2, [(w("quedó grabado", .3), .13, 100)]),
]
for i, f in enumerate(E): f(round(i * D, 2), round((i + 1) * D, 2))
v.fin(len(E) * D); v.main()
