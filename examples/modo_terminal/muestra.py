"""«El respaldo que nadie probó»: 17 s con ocho escenas de terminal y una idea completa. Sin voz ni clips; todo lo que pasa es inventado.

    python3 muestra.py hoja hoja.jpg     una hoja de cuadros
    python3 muestra.py                   respaldo/respaldo.mp4, con sonido
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
import pulso
os.makedirs("respaldo", exist_ok=True); v = Term("respaldo", musica=pulso.haz("respaldo/cama.wav", 17, bpm=120, raiz=41, modo="tenso", caidas=[4.5], arpegio=.8, calla=[(4.0, 4.5), (11.0, 11.5)]))
w = lambda s, t, d=.15, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
saldo = lambda k: ("saldo", dict(fin=[73596, 12961, 30000, 8000, 22000][k % 5], seed=k, t0=0, d=1.2, quiebra=None))
v.tele(0, 2.5, [(900001, 0), (900003, 1.25)], [(w("3:12 de la mañana", -.1, nar="3:12"), .135, 104)], enc=None, osd="REC", vcr="REC 0312", entra=1.5)
v.consola(2.5, 4.5, [("$", "restaura ayer.zip", .05), ("=", "leyendo", .65, (.6, 41)), ("B", "VACÍO", 1.3, (NA_, "anton", .13))], [(w("había respaldo", .1, nar="respaldo"), .14, 112)], tin="canal", titulo="servidor: ~/respaldos", cps=40, sz=66)
v.muro(4.5, 6.75, [saldo(k) for k in range(12)], [(w("doce tiendas a oscuras", .15, nar="oscuras"), .11, 100)], cam=[(0, 1.5, 2., 1.75), (.9, 1.5, 2., 1.)], eventos=[(1.0, [0, 4, 8, 10], "apaga"), (1.25, [2, 3, 7, 11], "apaga"), (1.5, [1, 5, 6, 9], "apaga")], tin="apaga")
v.alertas(6.75, 9.0, [("caja 04", "sin conexión", .1), ("ventas", "no responde", .4), ("pagos", "en espera", .7)], [(w("y nadie sabe qué hacer", .15, .13, nar="nadie"), .14, 92)], final=("servidor", "¿Y LA COPIA?", "nunca se probó", 1.2), tin="glitch")
v.borrado(9.0, 11.5, .25, 1.75, [(w("cada segundo cuesta", .1, nar="cuesta"), .12, 104)], tin="canal")
v.codigo(11.5, 13.25, ["PRUEBA"], .05, [(w("un respaldo se", .15), .23, 108)], t_lleno=.8, tin="matriz", ancho_=.88)
v.consola(13.25, 15.25, [("$", "restaura --prueba", .05), ("=", "copia", .55, (.7, 100)), (">", "40,360 filas", 1.3), ("B", "ABRIÓ", 1.45, (VF, "anton", .12))], [(w("cada viernes diez minutos", .05, .13, nar="viernes"), .14, 80)], titulo="servidor: ~/respaldos", cps=40, sz=66, tin="matriz")
v.tele(15.25, 17, [(900002, 0)], [(w("y duermes", .15, nar="duermes"), .135, 120)], enc=None, osd="PLAY", vcr="06:30", apaga=1.35, tin="cinta")
v.fin(17); v.main()
