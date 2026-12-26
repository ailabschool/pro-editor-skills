"""Ejemplo mínimo del modo terminal, sin voz ni clips de nadie: 12 s con consola, muro de monitores, código que llena una palabra, tele con un plano propio y base que se borra.

    python3 demo.py hoja hoja.jpg     una hoja de cuadros (dibuja las escenas y no renderiza el video)
    python3 demo.py                   demo_terminal/demo_terminal.mp4, con sonido
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
v = Term("demo_terminal")
w = lambda s, t, d=.16, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
saldo = lambda k: ("saldo", dict(fin=[73596, 12961, 30000, 8000, 22000][k % 5], seed=k, t0=0, d=1.6, quiebra=1.4 if k in (3, 7) else None))
v.consola(0, 2.6, [("$", "ls respaldos", .1), (">", "ayer.zip  hoy.zip", .7), ("$", "agente --limpia", 1.0), ("!", "SIN PERMISO", 1.7), ("B", "¿SEGURO?", 2.0, (NA_, "anton", .12))], [(w("y le dio que sí", .3, nar="sí"), .14, 100)])
v.muro(2.6, 5.0, [saldo(k) for k in range(12)], [(w("doce tiendas a la vez", .3, nar="doce"), .11, 96)], cam=[(0, 1.5, 2., 2.2), (1.2, 1.5, 2., 1.)], tin="canal")
v.codigo(5.0, 7.0, ["BORRAR"], .1, [(w("una sola palabra", .3), .22, 100)], tin="matriz", ancho_=.84)
v.borrado(7.0, 9.6, .3, 1.7, [(w("nueve segundos", .2, nar="nueve"), .12, 112)])
v.tele(9.6, 12.0, [(900061, 0)], [(w("esto es una recreación", .5), .135, 88)], enc=0., osd="PLAY", vcr="PLAY 0417", apaga=2.1, tin="apaga")
v.fin(12.0); v.main()
