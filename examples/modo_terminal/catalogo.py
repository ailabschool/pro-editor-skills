"""Lámina con las escenas del modo terminal, cada una con su nombre: python3 catalogo.py catalogo.jpg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
import cine, escena, monitor as M, propios
from cine import NA, HU
from monitor import VF
w = lambda s, nar="": [([(x, .05 * j) + (({"col": NA},) if x in nar.split() else ()) for j, x in enumerate(s.split())], .14, 100)]
def plano(k):
    p = f"{cine.ROOT}/mk/{k}.mp4"
    if not os.path.exists(p): propios.haz(k, propios.L[k][2])
    return p
saldo = lambda k: ("saldo", dict(fin=[73596, 12961, 30000, 8000][k % 4], seed=k, t0=0, d=1., quiebra=1. if k in (3, 7) else None))
E = [("consola", .95, lambda: M.consola(2.6, [("$", "ls respaldos", .05), (">", "ayer.zip  hoy.zip", .5), ("$", "agente --limpia", .8), ("!", "SIN PERMISO", 1.4), ("B", "¿SEGURO?", 1.8, (NA, "anton", .12))], w("y le dio que sí", "sí"))),
     ("dialogo", .95, lambda: M.dialogo(2.4, [("tú", [("¿lo", .1), ("borraste?", .2)], HU), ("agente", [("sí,", .6), ("todo", .8, NA)], VF)])),
     ("codigo", .97, lambda: M.palabra_codigo(1.8, ["BORRAR"], .05, w("una sola palabra"), t_lleno=.7)), ("tele", .6, lambda: M.tele(2, [(("clip", plano(900061), 1., None, 1.), 0)], w("mira *esto*".replace("*", ""), "esto"), enc=None, osd="PLAY", vcr="PLAY 0417")),
     ("muro", .95, lambda: M.muro(2.2, [saldo(k) for k in range(12)], w("doce a la vez", "doce"))), ("alertas", .97, lambda: M.alertas(2, [("caja 04", "sin conexión", .1), ("ventas", "no responde", .3)], w("pide permiso", "permiso"), final=("alto", "¿BORRAR?", "pedir permiso", .8))),
     ("podio", .97, lambda: M.podio(2.4, [("azul", 940, .1), ("verde", 720, .3), ("tuyo", 510, .5)], w("quién va ganando", "ganando"), titulo="ejemplo")), ("borrado", .55, lambda: M.borrado(2.4, .2, 1.8, filas=w("nueve segundos", "nueve"))),
     ("expediente", .95, lambda: M.expediente(2.4, ["09:14 llegó el pedido", "09:15 lo leyó el agente", "09:16 pidió la llave", "09:16 nadie contestó", "09:17 siguió adelante"], .8, w("lo que no dijo", "no"), sello=("BORRADO", 1.6))), ("casete", .30, lambda: M.casete(2.2, "PRUEBA 3", "lado b", 1.0, w("quedó grabado", "grabado")))]
if __name__ == "__main__": escena.lamina_rotulada(E, sys.argv[1] if len(sys.argv) > 1 else "catalogo.jpg", 5, 340)
