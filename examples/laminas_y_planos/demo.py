"""Ejemplo mínimo de láminas técnicas y planos propios: 10 s. Una lámina hecha aquí mismo, dos de trazo2 y dos planos calculados (servidores y agujero negro).

    python3 demo.py hoja hoja.jpg     una hoja de cuadros
    python3 demo.py                   demo_laminas/demo_laminas.mp4, con sonido
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
import trazo
from trazo import P, HU, NA, GR, W, H
w = lambda s, t, d=.16, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
def balanza(dur, filas=(), t_cae=1.):
    """una lámina nueva son diez líneas: dibuja en función de t y pásala a lamina()"""
    def dib(z, t):
        cx, cy, a = W / 2, 860, .22 * trazo.S(t, t_cae, .6); xs = [(cx + g * 330 * math.cos(a), cy + g * 330 * math.sin(a)) for g in (-1, 1)]
        z.l([(cx, cy), (cx, 1330)], P(t, 0, .4), HU, 4); z.l([(cx - 150, 1330), (cx + 150, 1330)], P(t, .2, .3), HU, 4); z.l(xs, P(t, .2, .5), HU, 4)
        for (x, y), r, c in zip(xs, (60, 105), (HU, NA)): z.l([(x, y), (x, y + 150)], P(t, .4, .3), GR, 2.5); z.arc(x, y + 150 + r, r, p=P(t, .5, .4), th=4, col=c)
        z.llama(xs[1][0], xs[1][1] + 255, 700, 1450, "lo que pesa", t_cae + .4, NA, 38)
    return trazo.lamina("balanza", dur, "balanza · lámina de ejemplo", dib, [t_cae, 2], filas)
v = Term("demo_laminas")
v.clip(0, 900001, 0.5, "none", titulo="data center servers")
v.escena(1.2, 3.6, balanza, [(w("no todo pesa igual", .2, nar="pesa"), .212, 100)], tin="canal")
v.escena(3.6, 6.0, trazo2.candados, [("solo puede leer", "datos reales", .3), ("viven en otro lado", "respaldos · otra llave", .8), ("pide permiso", "para borrar", 1.3)], [(w("tres candados", .1, nar="tres"), .212, 110)])
v.hoyo(6.0, 8.0, [(w("calculado rayo por rayo", .2, nar="rayo"), .13, 92)], zoom=(1.9, 2.4), tin="matrizn")
v.escena(8.0, 10.0, trazo2.rayos, [(w("así se dobla la luz", .1, nar="luz"), .212, 100)], .05, 1.)
v.fin(10.0); v.main()
