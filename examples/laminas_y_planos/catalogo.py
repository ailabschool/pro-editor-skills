"""Lámina con las láminas técnicas y doce planos propios, cada uno con su nombre o su número: python3 catalogo.py catalogo.jpg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
import escena, propios, trazo2 as T
from cine import NA
w = lambda s, nar="": [([(x, .05 * j) + (({"col": NA},) if x in nar.split() else ()) for j, x in enumerate(s.split())], .212, 100)]
E = [("rayos", .95, lambda: T.rayos(2.2, w("así se dobla la luz", "luz"), 0., 1., alto=400)), ("elo", .97, lambda: T.elo(3.4, w("ganarle al fuerte", "fuerte"))), ("pista", .95, lambda: T.pista(2.4, w("misma pista", "misma"), et=[("mismo coche", .4), ("distinto piloto", .8)])),
     ("margen", .97, lambda: T.margen(2.6, 500, [("material", 180, .3), ("envío", 90, .7), ("comisión", 70, 1.1)], w("lo que queda", "queda"), 1.6)), ("candados", .97, lambda: T.candados(2.2, [("solo lee", "datos reales", .2), ("copia aparte", "con otra llave", .6), ("pide permiso", "antes de borrar", 1.)], w("tres candados", "tres"))),
     ("medida", .97, lambda: T.medida(2.8, w("mide y se tuerce", "tuerce"))), ("llavero", .97, lambda: T.llavero(2.8, .9, w("solo una llave", "una"))), ("dos_caminos", .97, lambda: T.dos_caminos(2.4, "largo", "atajo", w("la misma meta", "misma"), .1, .8, meta="meta")), ("expendedora", .97, lambda: T.expendedora(2.4, w("y sigue vendiendo", "sigue"), [.3, .7, 1.2], .5))]
P_ = [900001, 900003, 900022, 900031, 900041, 900051, 900061, 900071, 900081, 900091, 900092, 900101]
if __name__ == "__main__": escena.lamina_rotulada(E + [(str(k), propios.L[k][2](20, 1.2)) for k in P_], sys.argv[1] if len(sys.argv) > 1 else "catalogo.jpg", 7, 300)
