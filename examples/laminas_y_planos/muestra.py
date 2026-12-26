"""«Las llaves»: 16.5 s que alternan planos calculados y láminas para contar una sola idea. Sin voz ni clips.

    python3 muestra.py hoja hoja.jpg     una hoja de cuadros
    python3 muestra.py                   llaves/llaves.mp4, con sonido
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
import pulso
os.makedirs("llaves", exist_ok=True); v = Term("llaves", musica=pulso.haz("llaves/cama.wav", 16.5, bpm=112.5, raiz=43, modo="menor", caidas=[4.27], arpegio=1.1, calla=[(3.73, 4.27), (12.27, 12.8)]))
w = lambda s, t, d=.15, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
v.toma(0, 1.07, 900001, [(w("contrataste un agente", -.1, .1, nar="agente"), .30, 100)], titulo="data center servers", inn=.5, gan=.9, zoom=(1.0, 1.25))
v.toma(1.07, 1.87, 900022, [(w("y lo dejaste entrar", .0, .1, nar="entrar"), .30, 108)], titulo="code", inn=1., gan=.55, zoom=(1.15, 1.0))
v.escena(1.87, 4.27, trazo2.llavero, 1.35, [(w("le diste todas las llaves", .05, .12, nar="todas"), .212, 92)], tin="canal", n=9)
v.clip(4.27, 900041, .5, "none", titulo="circuit", zoom=(1.0, 1.2), tin="matrizn")
v.escena(5.07, 7.47, trazo2.candados, [("solo lee", "datos reales", .25), ("copia aparte", "con otra llave", .8), ("pide permiso", "antes de borrar", 1.35)], [(w("ponle tres candados", .05, nar="tres"), .212, 104)])
v.clip(7.47, 900061, 1., "none", titulo="", zoom=(1.0, 1.35), tin="glitch")
v.escena(8.27, 10.4, trazo2.dos_caminos, "revisar", "saltar", [(w("el atajo se paga", .05, nar="atajo"), .212, 108)], .05, .75, meta="listo", tin="cinta")
v.clip(10.4, 900051, .5, "none", titulo="", zoom=(1.0, 1.25), tin="canal")
v.escena(11.2, 12.8, trazo2.rayos, [(w("todo se dobla hacia ahí", .05, .13, nar="ahí"), .212, 92)], 0., .9, alto=400, tin="glitch")
v.hoyo(12.8, 16.5, [(w("lo que cae", .35, .2), .13, 108), (w("no vuelve", 1.5, .3, nar="vuelve"), .80, 124)], zoom=(1.25, 2.3), incl=9., tin="matrizn")
v.suena(("riser", 1.87, -2, {"dur": .8}), ("sub", 0), ("monedas", 1.95, -2), ("candado", 3.22, 2), ("monedas", 3.3, 2), ("brillo", 3.75, 1), ("hit", 4.27), ("robot", 4.35, -2, {"dur": .7}), ("candado", 5.32, 2), ("candado", 5.87, 2), ("candado", 6.42, 3), ("hit", 6.42, -3),
        ("whoosh_l", 7.95), ("lapiz", 8.4, 2, {"dur": 1.0}), ("swish", 9.05, 1), ("mal", 9.6), ("energia", 10.4, 4, {"dur": .8}), ("swish", 11.3), ("swish", 11.7, -2), ("riser", 12.27, 0, {"dur": .9}), ("hit", 12.8, 2), ("sub", 14.3, 2), ("tambor", 14.6, 2))
v.fin(16.5); v.main()
